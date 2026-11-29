"""The full QA pipeline: Jira -> RAG -> plan -> cases -> browser -> Slack.

    python 15_E2E_QA_pipeline.py VWO-49

Five stages, three of them agents, with a human gate before anything touches a
real browser:

    1. FETCH    the Jira ticket (REST v3, offline fixture fallback)
    2. RETRIEVE the most similar existing test cases from a local RAG   <- gate
    3. PLAN     a test plan grounded in BOTH the ticket and the RAG hits (Groq)
    4. EXECUTE  the automatable cases in Chromium (DeepSeek)            <- gate
    5. REPORT   a reporter agent posts the verdict over a DUMMY Slack MCP

Two models on purpose: Groq writes the plan, DeepSeek drives the browser,
because DeepSeek is markedly better at long multi-step tool discipline (see
chapter 09 vs 10). Both are cheap.

    --yes       skip both gates (CI)
    --dry-run   stop after stage 3, no browser
    --no-rag    skip retrieval, to see what grounding is actually worth
"""
import argparse
import asyncio
import csv
import json
import math
import os
import re
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path
from typing import Literal

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.tools import tool
from langchain_deepseek import ChatDeepSeek
from langchain_groq import ChatGroq
from pydantic import BaseModel, Field

import playwright_tools
from jira_client import JiraError, fetch_issue
from playwright_tools import PLAYWRIGHT_TOOLS

HERE = Path(__file__).parent
os.chdir(HERE)  # take_screenshot writes to ./screenshots, keep it next to this file
load_dotenv(HERE / ".env")

FIXTURES = HERE / "fixtures"
REPORTS = HERE / "reports"
SLACK_OUTBOX = REPORTS / "slack_outbox.jsonl"
# The RAG knowledge base: 5000 existing VWO test cases from chapter 14
RAG_CSV = HERE.parent / "chapter_14_MCP_Create_VIBE" / "data" / "vwo_5000_test_cases.csv"
DEFAULT_URL = "https://app.vwo.com/#/login"


def banner(n: int, title: str):
    print(f"\n{'=' * 70}\n STAGE {n}: {title}\n{'=' * 70}")


def gate(question: str, yes: bool):
    """Human in the loop. --yes skips it (CI)."""
    if yes:
        print(f"[gate] {question} -> auto-yes (--yes)")
        return
    if input(f"\n[gate] {question} [y/N] ").strip().lower() not in ("y", "yes"):
        print("Stopped at the gate. Nothing else was run.")
        sys.exit(0)


# ===========================================================================
# STAGE 1: FETCH
# ===========================================================================
def fetch_ticket(key: str) -> dict:
    try:
        ticket = fetch_issue(key)
        print(f"Fetched {key} live from Jira.")
    except JiraError as exc:
        fixture = FIXTURES / f"{key}.json"
        if not fixture.exists():
            raise SystemExit(f"Jira failed ({exc}) and there is no fixture at {fixture}.")
        ticket = json.loads(fixture.read_text())
        print(f"Jira failed ({exc}).\nUsing the offline fixture {fixture.name}.")
    print(f"\n{ticket['key']}: {ticket['summary']}\n{ticket['description'][:600]}...")
    return ticket


# ===========================================================================
# STAGE 2: RETRIEVE (local RAG, BM25 keyword ranking, no vector DB needed)
# ===========================================================================
STOPWORDS = set("""a an and are as at be by for from has have in is it its of on or
should that the this to with when then given user users can will able so i
want as into their they them we you your""".split())


def tokenize(text: str) -> list[str]:
    return [t for t in re.findall(r"[a-z0-9]+", text.lower()) if t not in STOPWORDS]


class BM25:
    """The classic ranking behind most search engines, in 25 lines.

    A word scores higher when it is rare across the library (idf) and frequent
    in this document (tf), with long documents damped so they don't win by size.
    """

    def __init__(self, docs: list[list[str]], k1: float = 1.5, b: float = 0.75):
        self.docs, self.k1, self.b = docs, k1, b
        self.tf = [Counter(d) for d in docs]
        self.avg_len = sum(len(d) for d in docs) / len(docs)
        df = Counter(word for d in docs for word in set(d))
        n = len(docs)
        self.idf = {w: math.log(1 + (n - f + 0.5) / (f + 0.5)) for w, f in df.items()}

    def score(self, query: list[str], i: int) -> float:
        tf, length, s = self.tf[i], len(self.docs[i]), 0.0
        for w in query:
            if w in tf:
                f = tf[w]
                s += self.idf[w] * f * (self.k1 + 1) / (
                    f + self.k1 * (1 - self.b + self.b * length / self.avg_len))
        return s

    def top(self, query: list[str], k: int) -> list[tuple[int, float]]:
        scored = ((i, self.score(query, i)) for i in range(len(self.docs)))
        return sorted(scored, key=lambda x: x[1], reverse=True)[:k]


def retrieve(ticket: dict, k: int = 5) -> list[dict]:
    rows = list(csv.DictReader(RAG_CSV.open(encoding="utf-8")))
    docs = [tokenize(" ".join(r[c] for c in ("Summary", "Description", "Component",
                                             "Labels", "Steps", "Expected Result")))
            for r in rows]
    index = BM25(docs)
    query = tokenize(f"{ticket['summary']} {ticket['description']}")

    # The library is templated: the same case repeats once per device and browser.
    # Keep one row per summary so the 5 hits are 5 different ideas.
    hits, seen = [], set()
    for i, score in index.top(query, k * 50):
        r = rows[i]
        fingerprint = r["Summary"].lower()
        if fingerprint in seen:
            continue
        seen.add(fingerprint)
        hits.append({"key": r["Issue Key"], "score": round(score, 2), "summary": r["Summary"],
                     "steps": r["Steps"], "expected": r["Expected Result"]})
        if len(hits) == k:
            break

    print(f"Searched {len(rows)} existing test cases. Top {len(hits)}:")
    for h in hits:
        print(f"  {h['key']}  score {h['score']:>5}  {h['summary']}")
    return hits


# ===========================================================================
# STAGE 3: PLAN (Groq, structured output)
# ===========================================================================
class PlannedCase(BaseModel):
    id: str = Field(description="Short id such as TC-01")
    title: str
    priority: Literal["High", "Medium", "Low"]
    preconditions: list[str]
    steps: list[str] = Field(description="Concrete browser steps a tester can follow")
    expected_result: str
    automatable: bool = Field(description="True if a browser agent can run it using only "
                              "what the ticket gives (URL, test credentials); False if it "
                              "needs an SSO provider, passkey hardware or secrets not in the ticket")
    reason: str = Field(description="Why it is or is not automatable right now")
    grounded_on: list[str] = Field(description="Issue keys of the retrieved test cases this "
                                   "case reuses; empty if none")


class TestPlan(BaseModel):
    scope: str
    out_of_scope: list[str]
    risks: list[str]
    test_cases: list[PlannedCase]


PLANNER_PROMPT = """You are a senior QA lead. Write a concise, risk-based test plan
for the Jira ticket you are given.

Rules:
1. Cover every acceptance criterion in the ticket, positive and negative.
2. When existing test cases are provided, reuse their wording and coverage where it
   fits, and list their keys in grounded_on. Never cite a key you were not given.
3. Mark a case automatable when a browser agent can run it using ONLY the
   Application URL above plus what the ticket gives (test credentials written in the
   ticket count). Checking what a public page shows (buttons, labels, order, error
   text, layout) needs nothing else, so it is automatable.
   Mark it manual when it needs an SSO identity provider, passkey hardware, an
   email inbox, or credentials the ticket does not contain.
4. Steps must be concrete enough for a browser agent: what to open, what to click,
   what text to check. Do not invent URLs, credentials or text that the ticket does not give.
5. Between 4 and 8 test cases."""


def plan(ticket: dict, hits: list[dict], url: str) -> TestPlan:
    llm = ChatGroq(model=os.getenv("LLM_MODEL", "openai/gpt-oss-120b"), temperature=0)
    planner = create_agent(model=llm, system_prompt=PLANNER_PROMPT, response_format=TestPlan)

    context = "\n".join(
        f"- {h['key']}: {h['summary']}\n  Steps: {h['steps']}\n  Expected: {h['expected']}"
        for h in hits) or "(none, retrieval was skipped)"
    prompt = (f"Application URL: {url}\n\n"
              f"JIRA TICKET {ticket['key']}: {ticket['summary']}\n{ticket['description']}\n\n"
              f"EXISTING TEST CASES FROM OUR LIBRARY:\n{context}")

    result = planner.invoke({"messages": [{"role": "user", "content": prompt}]})
    test_plan: TestPlan = result["structured_response"]

    print(f"Scope: {test_plan.scope}")
    for c in test_plan.test_cases:
        auto = "AUTO  " if c.automatable else "MANUAL"
        grounded = f"  (grounded on {', '.join(c.grounded_on)})" if c.grounded_on else ""
        print(f"  [{auto}] {c.id} {c.priority:<6} {c.title}{grounded}")
    return test_plan


# ===========================================================================
# STAGE 4: EXECUTE (DeepSeek drives Chromium through the Playwright tools)
# ===========================================================================
EXECUTOR_PROMPT = """
You are an end-to-end automation testing agent that controls a real browser
using Playwright.

Rules:
1. Always call launch_browser FIRST, before any other action.
2. Call snapshot_page whenever you land on a new page. It returns every role and
   name on that page, so you never have to guess a selector.
3. Prefer click_by_role and type_by_label over raw CSS.
4. Verify as you go with assert_visible and assert_text_contains. Do not assume
   a step worked because the previous tool call returned no error.
5. Never invent a value you were not given. If a step needs something you do not
   have (credentials, an SSO account, a passkey), mark that step BLOCKED, do not fake it.
6. Before closing, call get_console_errors and take_screenshot.
7. Report every step with PASS/FAIL/BLOCKED, then one final verdict:
   TEST PASSED or TEST FAILED."""


def verdict(text: str) -> str:
    hits = re.findall(r"TEST (PASSED|FAILED)", text.upper())
    return hits[-1] if hits else "UNKNOWN"


async def execute(ticket: dict, cases: list[PlannedCase], url: str, headless: bool) -> list[dict]:
    llm = ChatDeepSeek(model=os.getenv("DEEPSEEK_MODEL", "deepseek-chat"),
                       api_key=os.getenv("DEEPSEEK_API"), temperature=0)
    executor = create_agent(model=llm, tools=PLAYWRIGHT_TOOLS, system_prompt=EXECUTOR_PROMPT)

    results = []
    for n, case in enumerate(cases, 1):  # one by one: the Playwright tools share ONE browser
        shot = f"{ticket['key']}_{case.id}.png"
        task = (f"Application URL: {url}\n\n"
                f"Test case {case.id}: {case.title}\n"
                f"Preconditions: {'; '.join(case.preconditions) or 'none'}\n"
                "Steps:\n" + "\n".join(f" {i}. {s}" for i, s in enumerate(case.steps, 1)) +
                f"\nExpected result: {case.expected_result}\n\n"
                f"Call launch_browser with headless={str(headless).lower()}. "
                f"Name the screenshot \"{shot}\".")
        print(f"\n[{n}/{len(cases)}] {case.id} {case.title}")
        try:
            result = await executor.ainvoke({"messages": [{"role": "user", "content": task}]},
                                            config={"recursion_limit": 100})
            for msg in result["messages"]:
                if msg.type == "ai" and msg.tool_calls:
                    for call in msg.tool_calls:
                        print(f"   -> {call['name']}({call['args']})")
            final = result["messages"][-1].text
            status, error = verdict(final), None
        except Exception as exc:  # one broken case must not stop the rest
            final, status, error = "", "ERROR", f"{type(exc).__name__}: {exc}"
        finally:
            await playwright_tools.close_browser.ainvoke({})  # never leak a browser
        print(f"   => {status}{'  ' + error if error else ''}")
        results.append({"id": case.id, "title": case.title, "status": status,
                        "error": error, "screenshot": shot, "report": final})
    return results


# ===========================================================================
# STAGE 5: REPORT (reporter agent + DUMMY Slack MCP tool)
# ===========================================================================
@tool
def slack_post_message(channel: str, text: str) -> str:
    """Post a message to a Slack channel. Use Slack mrkdwn: *bold*, bullet lines with •."""
    # DUMMY: same name and arguments as the Slack MCP server's tool, but it writes
    # to a local outbox instead of calling Slack. Swap in the real MCP tool later.
    REPORTS.mkdir(exist_ok=True)
    with SLACK_OUTBOX.open("a") as f:
        f.write(json.dumps({"ts": datetime.now().isoformat(timespec="seconds"),
                            "channel": channel, "text": text}) + "\n")
    print(f"\n----- Slack #{channel.lstrip('#')} (dummy) -----\n{text}\n" + "-" * 40)
    return f"ok: posted to {channel} (dummy outbox {SLACK_OUTBOX.name})"


REPORTER_PROMPT = """You are a QA reporter. Post ONE Slack message summarising a
pipeline run by calling slack_post_message exactly once, to channel "#qa-results".

The message must contain: the ticket key and title, the overall verdict
EXACTLY as given in the data (never work it out yourself), counts of passed/failed/other,
one bullet per executed case with its status, and the number of manual cases
left for a human. Keep it under 20 lines. Report only what the data says."""


def report(ticket: dict, test_plan: TestPlan, results: list[dict], dry_run: bool):
    llm = ChatGroq(model=os.getenv("LLM_MODEL", "openai/gpt-oss-120b"), temperature=0)
    reporter = create_agent(model=llm, tools=[slack_post_message], system_prompt=REPORTER_PROMPT)

    # The verdict is decided in code, not by the model: an LLM will happily call
    # zero executed cases "PASSED".
    statuses = [r["status"] for r in results]
    if not statuses:
        overall = "NOT RUN"
    elif all(s == "PASSED" for s in statuses):
        overall = "PASSED"
    else:
        overall = "FAILED"
    data = {
        "ticket": f"{ticket['key']}: {ticket['summary']}",
        "overall_verdict": overall,
        "url": ticket.get("url"),
        "mode": "dry run, nothing executed" if dry_run else "executed",
        "executed": [{k: r[k] for k in ("id", "title", "status", "error")} for r in results],
        "manual_cases": [c.title for c in test_plan.test_cases if not c.automatable],
    }
    reporter.invoke({"messages": [{"role": "user", "content": json.dumps(data, indent=2)}]})


def save_markdown(ticket, hits, test_plan, results) -> Path:
    REPORTS.mkdir(exist_ok=True)
    path = REPORTS / f"pipeline_{ticket['key']}_{datetime.now():%Y%m%d_%H%M%S}.md"
    out = [f"# QA pipeline: {ticket['key']}: {ticket['summary']}", "",
           f"Source: {ticket.get('url', '')}", "", "## Retrieved test cases (RAG)", ""]
    out += [f"- {h['key']} (score {h['score']}): {h['summary']}" for h in hits] or ["- skipped"]
    out += ["", "## Test plan", "", f"Scope: {test_plan.scope}", ""]
    for c in test_plan.test_cases:
        out += [f"### {c.id} {c.title} ({c.priority}, {'automatable' if c.automatable else 'manual'})",
                "", *[f"{i}. {s}" for i, s in enumerate(c.steps, 1)], "",
                f"Expected: {c.expected_result}", "", f"Why: {c.reason}", ""]
    if results:
        out += ["## Execution", "", "| Case | Result |", "|---|---|"]
        out += [f"| {r['id']} {r['title']} | {r['status']} |" for r in results]
        for r in results:
            out += ["", f"### {r['id']}: {r['status']}", "", r["error"] or r["report"]]
    path.write_text("\n".join(out) + "\n")
    return path


# ===========================================================================
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("ticket", nargs="?", default="VWO-49")
    ap.add_argument("--yes", action="store_true", help="skip both gates (CI)")
    ap.add_argument("--dry-run", action="store_true", help="stop after stage 3, no browser")
    ap.add_argument("--no-rag", action="store_true", help="skip retrieval")
    ap.add_argument("--url", default=DEFAULT_URL, help="application URL the cases run against")
    ap.add_argument("--max-cases", type=int, default=3, help="cap on cases sent to the browser")
    ap.add_argument("--headless", action="store_true")
    args = ap.parse_args()

    banner(1, "FETCH the Jira ticket")
    ticket = fetch_ticket(args.ticket)

    banner(2, "RETRIEVE similar test cases (local RAG)")
    if args.no_rag:
        hits = []
        print("Skipped (--no-rag). The plan will be grounded on the ticket only.")
    else:
        hits = retrieve(ticket)
        gate("Ground the test plan on these test cases?", args.yes)

    banner(3, "PLAN with Groq")
    test_plan = plan(ticket, hits, args.url)

    results = []
    if args.dry_run:
        print("\n--dry-run: stopping before the browser.")
    else:
        banner(4, "EXECUTE automatable cases with DeepSeek + Playwright")
        auto = [c for c in test_plan.test_cases if c.automatable][: args.max_cases]
        if not auto:
            print("The plan has no automatable cases. Nothing to run.")
        else:
            gate(f"Open a real browser and run {len(auto)} case(s) against {args.url}?", args.yes)
            results = asyncio.run(execute(ticket, auto, args.url, args.headless))

    banner(5, "REPORT to Slack (dummy MCP)")
    report(ticket, test_plan, results, args.dry_run)
    print(f"\nFull report: {save_markdown(ticket, hits, test_plan, results).relative_to(HERE)}")


if __name__ == "__main__":
    main()
