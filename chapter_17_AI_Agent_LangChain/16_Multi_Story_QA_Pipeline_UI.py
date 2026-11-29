"""Multi-story QA pipeline with a UI: the 15_E2E_QA_pipeline stages, for many stories.

    python 16_Multi_Story_QA_Pipeline_UI.py
    open http://localhost:8016

Flow in the page:
    1. Enter Jira keys (VWO-49, VWO-150) or a JQL query, click "Fetch & plan".
       Every story is FETCHED, RETRIEVED against the local RAG and PLANNED by Groq.
       The stories are planned in parallel (asyncio.gather, as in 06_Agent_Parallel_Vs_Sequential).
    2. Review each plan. Automatable cases are pre-ticked. This review IS the human gate.
    3. Click "Run selected": DeepSeek runs the ticked cases one by one in Chromium,
       then the reporter agent posts one dummy Slack message per story.

A "How it works" tab shows the pipeline diagram (16_frontend/assets/how-it-works.png,
rendered by Codex from how-it-works.brief.md). A "RAG library" tab browses and searches all 5000 existing test cases
the planner is grounded on, with the same BM25 ranking the pipeline uses.

The stage functions are imported from 15_E2E_QA_pipeline.py, not copied.
"""
import asyncio
import csv
import importlib.util
import json
import os
import re
import threading
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse
from pathlib import Path

from jira_client import ISSUE_KEY_RE, JiraError, resolve_input

HERE = Path(__file__).parent

# "15_E2E_QA_pipeline" starts with a digit, so a normal import statement can't load it
_spec = importlib.util.spec_from_file_location("qa_pipeline", HERE / "15_E2E_QA_pipeline.py")
qa = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(qa)

PORT = int(os.getenv("PIPELINE_PORT", "8016"))
FRONTEND = HERE / "16_frontend" / "index.html"
URL_RE = re.compile(r"https?://[^\s\"'<>)]+")

# One event loop for the life of the server. asyncio.run() per run would bind the
# LLM clients' HTTP connections to a loop that is closed by the next run.
_loop = asyncio.new_event_loop()
threading.Thread(target=_loop.run_forever, daemon=True).start()

_lock = threading.Lock()
_state = {"status": "idle", "message": "", "stories": [], "summary_md": None}
# status: idle | planning | planned | executing | done | error


def _snapshot() -> dict:
    with _lock:
        return json.loads(json.dumps(_state, default=str))


def _set(**kw):
    with _lock:
        _state.update(kw)


def _story(key: str) -> dict:
    with _lock:
        return next(s for s in _state["stories"] if s["key"] == key)


def _patch(key: str, **kw):
    with _lock:
        next(s for s in _state["stories"] if s["key"] == key).update(kw)


def _app_url(ticket: dict) -> str:
    """Use the first URL in the story, so a TTACart story is not run against VWO."""
    m = URL_RE.search(ticket.get("description", ""))
    return m.group(0).rstrip(".,") if m else qa.DEFAULT_URL


# ---------------------------------------------------------------------------
# Phase A: fetch + retrieve + plan, all stories in parallel
# ---------------------------------------------------------------------------
def _fetch_all(text: str) -> list[dict]:
    tokens = [t for t in re.split(r"[\s,]+", text.strip()) if t]
    if tokens and all(ISSUE_KEY_RE.search(t) for t in tokens):
        keys = list(dict.fromkeys(ISSUE_KEY_RE.search(t).group(1) for t in tokens))
        return [qa.fetch_ticket(k) for k in keys]  # 15's fetch: live Jira, fixture fallback
    return resolve_input(text)                    # JQL, live Jira only


def _plan_one(ticket: dict, use_rag: bool):
    key = ticket["key"]
    try:
        _patch(key, stage="retrieving")
        hits = qa.retrieve(ticket) if use_rag else []
        _patch(key, stage="planning", hits=hits)
        plan = qa.plan(ticket, hits, _app_url(ticket))
        cases = [c.model_dump() for c in plan.test_cases]
        for c in cases:
            c["selected"] = c["automatable"]
        _patch(key, stage="planned", plan={**plan.model_dump(), "test_cases": cases},
               _plan_obj=plan)
    except Exception as exc:
        _patch(key, stage="error", error=f"{type(exc).__name__}: {exc}")


async def _plan_all(tickets: list[dict], use_rag: bool):
    # Each plan is a blocking Groq call: run them side by side in worker threads
    await asyncio.gather(*[asyncio.to_thread(_plan_one, t, use_rag) for t in tickets])


def start_planning(text: str, use_rag: bool) -> dict:
    with _lock:
        if _state["status"] in ("planning", "executing"):
            raise JiraError("Busy, wait for the current step to finish.")
    tickets = _fetch_all(text)
    if not tickets:
        raise JiraError("No stories found.")
    _set(status="planning", message=f"Planning {len(tickets)} story(ies) in parallel...",
         summary_md=None, stories=[{
             "key": t["key"], "summary": t["summary"], "url": t.get("url"),
             "app_url": _app_url(t), "description": t["description"], "stage": "queued",
             "error": None, "hits": [], "plan": None, "results": {}, "verdict": None,
             "report_md": None, "_ticket": t,
         } for t in tickets])

    def done(fut):
        failed = sum(s["stage"] == "error" for s in _snapshot()["stories"])
        _set(status="planned", message="Plans ready. Tick the cases to run, then Run selected."
             + (f" {failed} story(ies) failed to plan." if failed else ""))

    asyncio.run_coroutine_threadsafe(_plan_all(tickets, use_rag), _loop).add_done_callback(done)
    return public_state()


# ---------------------------------------------------------------------------
# Phase B: execute the ticked cases one by one, then report per story
# ---------------------------------------------------------------------------
async def _execute_all(selected: dict, headless: bool, max_cases: int):
    for s in [x for x in _snapshot()["stories"] if x["stage"] == "planned"]:
        key = s["key"]
        story = _story(key)
        plan = story["_plan_obj"]
        wanted = set(selected.get(key, []))
        cases = [c for c in plan.test_cases if c.id in wanted][:max_cases]
        _patch(key, stage="executing",
               results={c.id: {"status": "queued"} for c in cases})

        results = []
        for case in cases:
            with _lock:
                story["results"][case.id] = {"status": "running"}
            _set(message=f"{key}: running {case.id} {case.title}")
            # 15's execute(), one case at a time so the page sees each result land
            r = (await qa.execute(story["_ticket"], [case], story["app_url"], headless))[0]
            shot = qa.HERE / "screenshots" / r["screenshot"]
            r["screenshot"] = r["screenshot"] if shot.exists() else None
            results.append(r)
            with _lock:
                story["results"][case.id] = r

        _set(message=f"{key}: reporting to Slack (dummy)...")
        await asyncio.to_thread(qa.report, story["_ticket"], plan, results, False)
        md = qa.save_markdown(story["_ticket"], story["hits"], plan, results)
        statuses = [r["status"] for r in results]
        verdict = ("NOT RUN" if not statuses else
                   "PASSED" if all(x == "PASSED" for x in statuses) else "FAILED")
        _patch(key, stage="done", verdict=verdict, report_md=md.name)


def _write_summary() -> str:
    stories = _snapshot()["stories"]
    lines = ["# Multi-story QA pipeline run", "",
             f"Finished: {datetime.now().isoformat(timespec='seconds')}", "",
             "| Story | Verdict | Cases run | Passed | Manual left | Report |", "|---|---|---|---|---|---|"]
    for s in stories:
        res = list(s["results"].values())
        manual = sum(not c["automatable"] for c in (s["plan"] or {}).get("test_cases", []))
        lines.append(f"| [{s['key']}]({s['url']}) {s['summary']} | {s['verdict'] or s['stage']} | "
                     f"{len(res)} | {sum(r.get('status') == 'PASSED' for r in res)} | {manual} | "
                     f"{s['report_md'] or '-'} |")
    name = f"qa_pipeline_run_{datetime.now():%Y%m%d_%H%M%S}.md"
    qa.REPORTS.mkdir(exist_ok=True)
    (qa.REPORTS / name).write_text("\n".join(lines) + "\n")
    return name


def start_execute(selected: dict, headless: bool, max_cases: int) -> dict:
    with _lock:
        if _state["status"] != "planned":
            raise JiraError("Fetch & plan first, and wait for planning to finish.")
    if not any(selected.values()):
        raise JiraError("Tick at least one test case to run.")
    _set(status="executing", message="Starting the browser runs...")

    def done(fut):
        exc = fut.exception()
        if exc:
            _set(status="error", message=f"{type(exc).__name__}: {exc}")
        else:
            _set(status="done", message="Run complete.", summary_md=_write_summary())

    asyncio.run_coroutine_threadsafe(_execute_all(selected, headless, max_cases), _loop) \
        .add_done_callback(done)
    return public_state()


def public_state() -> dict:
    """State for the page: drop the private _ticket/_plan_obj fields."""
    with _lock:
        stories = [{k: v for k, v in s.items() if not k.startswith("_")} for s in _state["stories"]]
        return json.loads(json.dumps({**_state, "stories": stories}, default=str))


# ---------------------------------------------------------------------------
# RAG library tab: browse and search every existing test case
# ---------------------------------------------------------------------------
LIB_ROWS = list(csv.DictReader(qa.RAG_CSV.open(encoding="utf-8")))
# Same BM25 and tokenizer the pipeline retrieves with, built once at startup
LIB_INDEX = qa.BM25([qa.tokenize(" ".join(r[c] for c in (
    "Summary", "Description", "Component", "Labels", "Steps", "Expected Result")))
    for r in LIB_ROWS])
LIB_COMPONENTS = sorted({r["Component"] for r in LIB_ROWS})
LIB_TYPES = sorted({r["Test Type"] for r in LIB_ROWS})
PAGE_SIZE = 25


def library(q: str, component: str, test_type: str, page: int) -> dict:
    keep = lambda r: ((not component or r["Component"] == component) and
                      (not test_type or r["Test Type"] == test_type))
    query = qa.tokenize(q)
    if ISSUE_KEY_RE.fullmatch(q.strip().upper()):  # "VWO-1271": open that one case
        matches = [(r, None) for r in LIB_ROWS if r["Issue Key"] == q.strip().upper()]
    elif query:  # ranked search, exactly what the planner would be grounded on
        ranked = [(i, sc) for i, sc in LIB_INDEX.top(query, len(LIB_ROWS)) if sc > 0]
        matches = [(LIB_ROWS[i], round(sc, 2)) for i, sc in ranked if keep(LIB_ROWS[i])]
    else:
        matches = [(r, None) for r in LIB_ROWS if keep(r)]
    start = (max(page, 1) - 1) * PAGE_SIZE
    return {
        "total_library": len(LIB_ROWS), "total": len(matches), "page": max(page, 1),
        "page_size": PAGE_SIZE, "components": LIB_COMPONENTS, "types": LIB_TYPES,
        "rows": [{"key": r["Issue Key"], "score": sc, "summary": r["Summary"],
                  "component": r["Component"], "type": r["Test Type"], "priority": r["Priority"],
                  "preconditions": r["Preconditions"], "steps": r["Steps"].split(" | "),
                  "expected": r["Expected Result"], "browser": r["Browser"], "device": r["Device"]}
                 for r, sc in matches[start:start + PAGE_SIZE]],
    }


# ---------------------------------------------------------------------------
# HTTP server (stdlib only)
# ---------------------------------------------------------------------------
class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        pass

    def _send(self, code, body: bytes, ctype):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _json(self, code, data):
        self._send(code, json.dumps(data).encode(), "application/json")

    def _file(self, folder: Path, name: str, ctype: str):
        path = folder / Path(name).name  # .name blocks ../ traversal
        if not path.is_file():
            return self._json(404, {"error": "not found"})
        self._send(200, path.read_bytes(), ctype)

    def do_GET(self):
        path = self.path.split("?")[0]
        if path in ("/", "/index.html"):
            return self._send(200, FRONTEND.read_bytes(), "text/html; charset=utf-8")
        if path == "/api/status":
            return self._json(200, public_state())
        if path == "/api/library":
            qs = {k: v[0] for k, v in parse_qs(urlparse(self.path).query).items()}
            return self._json(200, library(qs.get("q", ""), qs.get("component", ""),
                                           qs.get("type", ""), int(qs.get("page", "1") or 1)))
        if path.startswith("/screenshots/"):
            return self._file(qa.HERE / "screenshots", path.removeprefix("/screenshots/"), "image/png")
        if path.startswith("/reports/"):
            return self._file(qa.REPORTS, path.removeprefix("/reports/"), "text/markdown; charset=utf-8")
        if path.startswith("/assets/") and path.endswith(".png"):  # the "How it works" diagram
            return self._file(FRONTEND.parent / "assets", path.removeprefix("/assets/"), "image/png")
        self._json(404, {"error": "not found"})

    def do_POST(self):
        try:
            body = json.loads(self.rfile.read(int(self.headers.get("Content-Length") or 0)) or b"{}")
            if self.path == "/api/plan":
                return self._json(200, start_planning(body.get("input", ""), bool(body.get("use_rag", True))))
            if self.path == "/api/execute":
                return self._json(200, start_execute(body.get("selected", {}),
                                                     bool(body.get("headless", False)),
                                                     int(body.get("max_cases", 3))))
            self._json(404, {"error": "not found"})
        except (JiraError, SystemExit) as exc:
            self._json(400, {"error": str(exc)})
        except json.JSONDecodeError:
            self._json(400, {"error": "Request body must be JSON."})


if __name__ == "__main__":
    server = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    print(f"Multi-story QA pipeline at http://localhost:{PORT}  (Ctrl+C to stop)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down.")
