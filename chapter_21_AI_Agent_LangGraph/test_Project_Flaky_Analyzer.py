"""Flaky Test Analyzer: run a Playwright framework N times, triage, build a dashboard.

    uv run --locked python test_Project_Flaky_Analyzer.py                 # 3 builds
    uv run --locked python test_Project_Flaky_Analyzer.py --builds 5
    uv run --locked python test_Project_Flaky_Analyzer.py --analyze-only  # reuse saved builds

It uses only the ideas from examples 01 to 05:
    01, 02  a StateGraph whose nodes run one after another
    03      nodes that do real work, streamed as "updates"
    04      conditional edges, with route_by_status reused here
    05      a subprocess runs Playwright, then the graph reads its JSON report

Every build runs the same code, so a test whose result changes between builds is flaky.
"""

import argparse
import json
import os
import re
import shutil
import subprocess
from datetime import datetime
from html import escape
from pathlib import Path
from typing import Literal, TypedDict

from langgraph.graph import END, START, StateGraph

from test_04_Conditonal_Edges import State as TestState
from test_04_Conditonal_Edges import route_by_status

CHAPTER = Path(__file__).resolve().parent
FRAMEWORK = CHAPTER / "AdvancePlaywrightFramework3x"
REPORTS = CHAPTER / "flaky_reports"
DASHBOARD = REPORTS / "flaky_dashboard.html"

# The TTACart UI tests. Two things are left out on purpose:
#   e2e-checkout-eslint-error.spec.ts has test.only, which would hide every other test.
#   "AI-generated customer" needs an LLM key, so it would fail on most machines.
DEFAULT_TESTS = [
    "src/tests/login.spec.ts",
    "src/tests/e2e/e2e-checkout.spec.ts",
    "src/tests/e2e/e2e-checkout-with-visualStep.spec.ts",
    "src/tests/e2e/e2e-checkout_validFixture.spec.ts",
    "src/tests/e2e/e2e_login-error-user.spec.ts",
    "src/tests/aiTests/e2e-checkout-failure.spec.ts",
    "src/tests/aiTests/e2e-checkout-flaky.spec.ts",
    "src/tests/flakyDemo/ttacart-flaky.spec.ts",
    "--grep-invert=AI-generated customer",
]

# Playwright's word for each test outcome -> ours.
STATUS = {"expected": "passed", "unexpected": "failed", "flaky": "flaky", "skipped": "skipped"}


# ---------- Reading a Playwright JSON report ----------

def first_error(test: dict) -> str:
    """The first error of a test, without terminal colour codes."""
    for result in test["results"]:
        for error in result.get("errors", []):
            return re.sub(r"\x1b\[[0-9;]*m", "", error.get("message", "")).strip()
    return ""


def collect_tests(suite: dict, parents: tuple = ()) -> list[dict]:
    """Suites nest (file > describe > describe), so walk them all."""
    rows = []
    for spec in suite.get("specs", []):
        for test in spec["tests"]:
            rows.append({
                # Several files share a test title, so the id needs the file too.
                "id": " > ".join([spec["file"], *parents, spec["title"], test["projectName"]]),
                "test_name": spec["title"],
                "file": spec["file"],
                "status": STATUS[test["status"]],
                "duration_ms": sum(r["duration"] for r in test["results"]),
                "error": first_error(test),
            })
    for child in suite.get("suites", []):
        rows += collect_tests(child, (*parents, child["title"]))
    return rows


def summarise(report: dict, number: int) -> dict:
    """Turn one Playwright report into our small build_N.json."""
    tests = [row for file in report["suites"] for row in collect_tests(file)]
    if not tests:
        errors = [e.get("message", "") for e in report.get("errors", [])]
        raise SystemExit(f"Build {number} ran no tests.\n" + "\n".join(errors))
    statuses = [t["status"] for t in tests]
    return {
        "build": number,
        "started_at": report["stats"]["startTime"],
        "duration_s": round(report["stats"]["duration"] / 1000, 1),
        "summary": {s: statuses.count(s) for s in STATUS.values()},
        "tests": tests,
    }


# ---------- Graph 1: triage ONE test (example 04's router) ----------

class TriageState(TestState, total=False):
    history: list[str]  # this test's status in each build, oldest first


def read_history(state: TriageState) -> dict:
    results = set(state["history"])
    if results == {"passed"}:
        return {"status": "passed"}
    if results == {"failed"}:
        return {"status": "failed"}
    return {"status": "flaky"}  # mixed across builds, or passed on a retry


def log_pass(state: TriageState) -> dict:
    return {"action": "No action. Passed in every build."}


def file_bug(state: TriageState) -> dict:
    return {"action": "File a bug. Failed in every build."}


def quarantine(state: TriageState) -> dict:
    return {"action": "Quarantine it, then fix the cause of the flakiness."}


triage_builder = StateGraph(TriageState)
triage_builder.add_node("read_history", read_history)
triage_builder.add_node("log_pass", log_pass)
triage_builder.add_node("file_bug", file_bug)
triage_builder.add_node("quarantine", quarantine)
triage_builder.add_edge(START, "read_history")
triage_builder.add_conditional_edges(
    "read_history", route_by_status, ["log_pass", "file_bug", "quarantine"]
)
for leaf in ("log_pass", "file_bug", "quarantine"):
    triage_builder.add_edge(leaf, END)
triage_app = triage_builder.compile()


# ---------- Graph 2: the agent ----------

class AgentState(TypedDict, total=False):
    framework: str
    playwright_args: list[str]
    analyze_only: bool
    builds: list[dict]
    tests: list[dict]
    counts: dict
    dashboard: str


def npx() -> str:
    path = shutil.which("npx")
    if not path:
        raise SystemExit("Node.js is not installed. Get it from https://nodejs.org")
    return path


def attach_framework(state: AgentState) -> dict:
    """Check the framework and install what it needs on the first run."""
    if state["analyze_only"]:
        return {}
    framework = Path(state["framework"])
    if not (framework / "package.json").exists():
        raise SystemExit(f"No Playwright framework found at {framework}")
    playwright = npx()
    if not (framework / "node_modules").exists():
        # --ignore-scripts: the framework's "prepare" script would change the
        # git hooks of the repository it sits in.
        install = "ci" if (framework / "package-lock.json").exists() else "install"
        subprocess.run([shutil.which("npm"), install, "--ignore-scripts"], cwd=framework, check=True)
    subprocess.run([playwright, "playwright", "install", "chromium"], cwd=framework, check=True)

    # Never mix an older run's builds into this one.
    REPORTS.mkdir(exist_ok=True)
    for old in REPORTS.glob("build_*.json"):
        old.unlink()
    return {"framework": str(framework)}


def run_or_analyze(state: AgentState) -> Literal["run", "analyze"]:
    return "analyze" if state["analyze_only"] else "run"


def make_run_build(number: int):
    """One node per build, so each build is a visible step in the graph."""

    def run_build(state: AgentState) -> dict:
        raw = REPORTS / "playwright_raw.json"
        raw.unlink(missing_ok=True)
        print(f"\n===== Build {number} =====", flush=True)
        run = subprocess.run(
            [npx(), "playwright", "test", *state["playwright_args"],
             "--retries=0", "--workers=4", "--reporter=list,json"],
            cwd=state["framework"],
            # The framework runs headless when CI is set.
            env={**os.environ, "CI": "1", "PLAYWRIGHT_JSON_OUTPUT_FILE": str(raw)},
        )
        # Exit code 1 only means some tests failed. No report means a real crash.
        if not raw.exists():
            raise SystemExit(f"Build {number} wrote no report (exit code {run.returncode}).")
        build = summarise(json.loads(raw.read_text(encoding="utf-8")), number)
        raw.unlink()
        for test in build["tests"]:
            # Keep this computer's folder names out of the saved reports.
            test["error"] = test["error"].replace(state["framework"] + os.sep, "")
        (REPORTS / f"build_{number}.json").write_text(json.dumps(build, indent=2), encoding="utf-8")
        return {}

    return run_build


def read_builds(state: AgentState) -> dict:
    """Read build_1.json, build_2.json, build_3.json... back from disk."""
    files = REPORTS.glob("build_*.json")
    builds = [json.loads(f.read_text(encoding="utf-8")) for f in files]
    if not builds:
        raise SystemExit(f"No build_*.json files in {REPORTS}. Run without --analyze-only first.")
    return {"builds": sorted(builds, key=lambda b: b["build"])}


def triage(state: AgentState) -> dict:
    """Line up each test's results across the builds, then route it."""
    tests: dict[str, dict] = {}
    for build in state["builds"]:
        for row in build["tests"]:
            test = tests.setdefault(row["id"], {
                "test_name": row["test_name"], "file": row["file"], "results": {}, "error": "",
            })
            test["results"][build["build"]] = row["status"]
            test["error"] = test["error"] or row["error"]

    for test in tests.values():
        history = [s for s in test["results"].values() if s != "skipped"]
        if history:
            out = triage_app.invoke({"test_name": test["test_name"], "history": history})
            test.update(verdict=out["status"], action=out["action"])
        else:
            test.update(verdict="skipped", action="Skipped in every build.")

    verdicts = [t["verdict"] for t in tests.values()]
    counts = {v: verdicts.count(v) for v in ("passed", "failed", "flaky", "skipped")}
    order = ["flaky", "failed", "passed", "skipped"]
    rows = sorted(tests.values(), key=lambda t: (order.index(t["verdict"]), t["file"]))
    return {"tests": rows, "counts": counts}


def build_dashboard(state: AgentState) -> dict:
    DASHBOARD.write_text(render_html(state), encoding="utf-8")
    return {"dashboard": str(DASHBOARD)}


def build_agent(number_of_builds: int):
    builder = StateGraph(AgentState)
    builder.add_node("attach_framework", attach_framework)
    builder.add_node("read_builds", read_builds)
    builder.add_node("triage", triage)
    builder.add_node("build_dashboard", build_dashboard)

    builder.add_edge(START, "attach_framework")
    builder.add_conditional_edges(
        "attach_framework", run_or_analyze, {"run": "run_build_1", "analyze": "read_builds"}
    )
    for n in range(1, number_of_builds + 1):
        builder.add_node(f"run_build_{n}", make_run_build(n))
        following = f"run_build_{n + 1}" if n < number_of_builds else "read_builds"
        builder.add_edge(f"run_build_{n}", following)
    builder.add_edge("read_builds", "triage")
    builder.add_edge("triage", "build_dashboard")
    builder.add_edge("build_dashboard", END)
    return builder.compile()


# ---------- The HTML dashboard ----------

ICONS = {"passed": "✓", "failed": "✕", "flaky": "⇄", "skipped": "–"}
VERDICTS = {"passed": "Stable pass", "failed": "Real failure", "flaky": "Flaky", "skipped": "Skipped"}


def build_totals(build: dict, tests: list[dict]) -> dict:
    """Split one build's results by what the triage decided about each test."""
    totals = {"passed": 0, "flaky": 0, "failed": 0}
    for test in tests:
        result = test["results"].get(build["build"])
        if result == "passed":
            totals["passed"] += 1
        elif result in ("failed", "flaky"):
            totals[test["verdict"]] += 1
    return totals


def trend_chart(title: str, colour: str, values: list[int], labels: list[str]) -> str:
    """One small line chart as inline SVG. The y axis always starts at 0."""
    width, height, left, right, top, bottom = 320, 170, 34, 290, 34, 136
    highest = max(*values, 1)
    step = (right - left) / max(len(values) - 1, 1)
    points = [
        (left + i * step if len(values) > 1 else (left + right) / 2,
         bottom - value / highest * (bottom - top))
        for i, value in enumerate(values)
    ]
    line = " ".join(f"{x:.1f},{y:.1f}" for x, y in points)
    marks = "".join(
        f'<g><title>{escape(label)}: {value}</title>'
        f'<circle cx="{x:.1f}" cy="{y:.1f}" r="16" fill="transparent"/>'
        f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5" fill="var(--{colour})" class="dot"/>'
        f'<text x="{x:.1f}" y="{y - 12:.1f}" class="value">{value}</text>'
        f'<text x="{x:.1f}" y="{height - 12}" class="tick">{escape(label)}</text></g>'
        for (x, y), value, label in zip(points, values, labels)
    )
    summary = ", ".join(f"{label}: {value}" for label, value in zip(labels, values))
    return (
        f'<figure><figcaption>{escape(title)}</figcaption>'
        f'<svg viewBox="0 0 {width} {height}" role="img" aria-label="{escape(title)}. {escape(summary)}">'
        f'<line x1="{left - 20}" x2="{right + 20}" y1="{bottom}" y2="{bottom}" class="axis"/>'
        f'<polyline points="{line}" fill="none" stroke="var(--{colour})" stroke-width="2"/>'
        f'{marks}</svg></figure>'
    )


def test_row(test: dict, builds: list[dict]) -> str:
    cells = ""
    for build in builds:
        result = test["results"].get(build["build"], "skipped")
        cells += f'<td class="result {result}">{ICONS[result]} {result.capitalize()}</td>'
    error = ""
    if test["error"]:
        error = f'<details><summary>First error</summary><pre>{escape(test["error"])}</pre></details>'
    return (
        f'<tr><td><strong>{escape(test["test_name"])}</strong>'
        f'<span class="file">{escape(test["file"])}</span>{error}</td>{cells}'
        f'<td><span class="chip {test["verdict"]}">{ICONS[test["verdict"]]} {VERDICTS[test["verdict"]]}</span></td>'
        f'<td>{escape(test["action"])}</td></tr>'
    )


def render_html(state: AgentState) -> str:
    builds, tests, counts = state["builds"], state["tests"], state["counts"]
    names = [f"Build {b['build']}" for b in builds]
    totals = [build_totals(b, tests) for b in builds]

    if len(builds) == 1:
        note = "Only one build was read. Flaky tests show up by comparing two or more builds."
    else:
        note = (f"Compared {len(builds)} builds of the same code. A test is flaky when its result "
                "changed between builds. A flaky test can still give the same result every time by "
                "chance and land under Stable pass or Real failure. More builds make that less likely.")

    tiles = "".join(
        f'<div class="tile"><span>{label}</span><b>{value}</b></div>'
        for label, value in [
            ("Tests", len(tests)),
            (f"{ICONS['passed']} Stable pass", counts["passed"]),
            (f"{ICONS['failed']} Real failures", counts["failed"]),
            (f"{ICONS['flaky']} Flaky", counts["flaky"]),
        ]
    )
    trends = "".join(
        trend_chart(title, key, [t[key] for t in totals], names)
        for title, key in [
            ("Tests passed", "passed"), ("Flaky failures", "flaky"), ("Real failures", "failed"),
        ]
    )
    build_rows = ""
    for name, build, total in zip(names, builds, totals):
        started = datetime.fromisoformat(build["started_at"]).astimezone()
        ran = sum(total.values())
        rate = f"{total['passed'] / ran:.0%}" if ran else "n/a"
        build_rows += (
            f"<tr><td><strong>{name}</strong></td><td>{started:%d %b %Y, %H:%M:%S}</td>"
            f"<td>{build['duration_s']}s</td><td>{total['passed']}</td><td>{total['flaky']}</td>"
            f"<td>{total['failed']}</td><td>{rate}</td></tr>"
        )
    heads = "".join(f"<th>{name}</th>" for name in names)
    rows = "".join(test_row(t, builds) for t in tests)

    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Flaky Test Dashboard</title>
<style>{CSS}</style></head><body><main>
<h1>Flaky Test Dashboard</h1>
<p>{note}</p>
<section class="tiles">{tiles}</section>
<h2>Trend by build</h2>
<p>Each chart has its own scale, starting at 0.</p>
<section class="charts">{trends}</section>
<h2>What happened in each build</h2>
<div class="scroll"><table class="numbers"><thead><tr><th>Build</th><th>Started</th><th>Duration</th>
<th>Passed</th><th>Flaky failures</th><th>Real failures</th><th>Pass rate</th></tr></thead>
<tbody>{build_rows}</tbody></table></div>
<h2>Every test</h2>
<div class="scroll"><table><thead><tr><th>Test</th>{heads}<th>Verdict</th><th>Next step</th></tr></thead>
<tbody>{rows}</tbody></table></div>
</main></body></html>
"""


CSS = """
:root { color-scheme: light dark; --page:#f6f6f4; --card:#fff; --ink:#191919; --muted:#5f5f5f;
  --line:#deded9; --passed:#257de0; --flaky:#f2a600; --failed:#d03b3b; --skipped:#8a8a8a; }
@media (prefers-color-scheme: dark) { :root { --page:#111; --card:#191919; --ink:#efefef;
  --muted:#a6a6a6; --line:#333; --passed:#338ced; --flaky:#d28e05; } }
* { box-sizing:border-box; }
body { margin:0; background:var(--page); color:var(--ink); font:15px/1.5 system-ui,sans-serif; }
main { max-width:1180px; margin:0 auto; padding:32px 20px 64px; }
h1 { margin:0 0 4px; font-size:28px; } h2 { margin:36px 0 4px; font-size:19px; }
p { margin:0 0 14px; color:var(--muted); max-width:75ch; }
.tiles, .charts { display:grid; gap:12px; grid-template-columns:repeat(auto-fit,minmax(200px,1fr)); }
.charts { grid-template-columns:repeat(auto-fit,minmax(280px,1fr)); }
.tile, figure, .scroll { background:var(--card); border:1px solid var(--line); border-radius:8px; }
.tile { padding:14px 16px; } .tile span { color:var(--muted); } .tile b { display:block; font-size:34px; line-height:1.2; }
figure { margin:0; padding:14px 16px 6px; } figcaption { font-weight:600; }
svg { display:block; width:100%; } .axis { stroke:var(--line); }
.dot { stroke:var(--card); stroke-width:2; }
svg text { text-anchor:middle; font-size:12px; fill:var(--muted); } svg .value { font-size:14px; font-weight:600; fill:var(--ink); }
.scroll { overflow-x:auto; } table { width:100%; border-collapse:collapse; }
th, td { padding:10px 14px; text-align:left; vertical-align:top; border-bottom:1px solid var(--line); }
th { color:var(--muted); font-size:13px; font-weight:600; white-space:nowrap; } tbody tr:last-child td { border-bottom:0; }
.numbers td { font-variant-numeric:tabular-nums; }
.file { display:block; color:var(--muted); font-size:13px; }
.result, .chip { white-space:nowrap; } .result { box-shadow:inset 3px 0 var(--line); }
.result.passed { box-shadow:inset 3px 0 var(--passed); } .result.failed { box-shadow:inset 3px 0 var(--failed); }
.result.flaky { box-shadow:inset 3px 0 var(--flaky); }
.chip { display:inline-block; padding:1px 9px; border:2px solid var(--skipped); border-radius:99px; font-size:13px; font-weight:600; }
.chip.passed { border-color:var(--passed); } .chip.flaky { border-color:var(--flaky); } .chip.failed { border-color:var(--failed); }
details { margin-top:6px; font-size:13px; } summary { cursor:pointer; color:var(--muted); }
pre { margin:6px 0 0; padding:10px; max-width:560px; overflow:auto; background:var(--page); border-radius:6px; white-space:pre-wrap; }
"""


# ---------- Command line ----------

def positive(value: str) -> int:
    number = int(value)
    if number < 1:
        raise argparse.ArgumentTypeError("must be 1 or more")
    return number


def main() -> None:
    parser = argparse.ArgumentParser(description="Find flaky tests in a Playwright framework.")
    parser.add_argument("tests", nargs="*", help="spec files to run (default: the TTACart UI tests)")
    parser.add_argument("--builds", type=positive, default=3, help="how many times to run (default: 3)")
    parser.add_argument("--analyze-only", action="store_true", help="read the saved builds, run nothing")
    parser.add_argument("--framework", type=Path, default=FRAMEWORK, help="another Playwright project")
    parser.add_argument("--headed", action="store_true", help="show the browser")
    args = parser.parse_args()

    framework = args.framework.resolve()
    playwright_args = args.tests or (DEFAULT_TESTS if framework == FRAMEWORK else [])
    if args.headed:
        playwright_args = [*playwright_args, "--headed"]

    agent = build_agent(args.builds)
    result: AgentState = {
        "framework": str(framework),
        "playwright_args": playwright_args,
        "analyze_only": args.analyze_only,
    }
    # Stream the steps, as in examples 02 and 03, so the builds run only once.
    for step in agent.stream(result, stream_mode="updates"):
        for node, update in step.items():
            result.update(update or {})
            print(f"[{node}] done", flush=True)

    print("\nBuild results")
    for build in result["builds"]:
        s = build["summary"]
        print(f"  Build {build['build']}: {s['passed']} passed, {s['failed'] + s['flaky']} failed")
    print("\nTriage")
    for test in result["tests"]:
        history = " ".join(ICONS[s] for s in test["results"].values())
        print(f"  {VERDICTS[test['verdict']]:<13} {history}  {test['test_name']}  ({test['file']})")
    c = result["counts"]
    print(f"\n{c['passed']} stable pass, {c['failed']} real failures, {c['flaky']} flaky")
    print(f"Dashboard: {Path(result['dashboard']).as_uri()}")
    print("\n" + agent.get_graph().draw_mermaid())


if __name__ == "__main__":
    main()
