"""Run many Jira test cases, one by one, with the Playwright + LangChain agent.

Same agent and system prompt as 13_FullE2E_FETCH_JIRA_TASK_MD_File_QA_LangChain.py,
but the task list comes from several Jira tickets (keys, browse URLs or a JQL query)
entered in a small React page, and the results are rolled up into one report.

Run:
    python 14_MULTIPLE_TC_ExecutorFrom_JIRA_PW_LC.py
    open http://localhost:8014

Needs in .env: DEEPSEEK_API, JIRA_URL, JIRA_EMAIL, JIRA_API_TOKEN
"""
import asyncio
import json
import os
import re
import threading
import time
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_deepseek import ChatDeepSeek

import playwright_tools
from jira_client import JiraError, resolve_input, ticket_to_markdown
from playwright_tools import PLAYWRIGHT_TOOLS

HERE = Path(__file__).parent
os.chdir(HERE)  # take_screenshot writes to ./screenshots, keep it next to this file
load_dotenv(HERE / ".env")

PORT = int(os.getenv("EXECUTOR_PORT", "8014"))
FRONTEND = HERE / "14_frontend" / "index.html"
SCREENSHOTS = HERE / "screenshots"
REPORTS = HERE / "reports"
TASKS_DIR = HERE / "jira_tasks"

llm = ChatDeepSeek(
    model=os.getenv("DEEPSEEK_MODEL", "deepseek-chat"),
    api_key=os.getenv("DEEPSEEK_API"),
    temperature=0,
)

SYSTEM_PROMPT = """
You are an end-to-end automation testing agent that controls a real browser
using Playwright.

Rules:
1. Always call launch_browser FIRST, before any other action.
2. Call snapshot_page whenever you land on a new page. It returns every role and
   name on that page, so you never have to guess a selector.
3. Prefer click_by_role and type_by_label over raw CSS. This app also exposes
   stable [data-test="..."] attributes if you need a CSS selector.
4. Verify as you go with assert_visible and assert_text_contains. Do not assume
   a step worked because the previous tool call returned no error.
5. Never invent a value you were not given, and never report a price you did not
   actually read off the page.
6. Before closing, call get_console_errors and take_screenshot.
7. Report every step, every assertion with its PASS/FAIL, and one final verdict:
   TEST PASSED or TEST FAILED."""

agent = create_agent(model=llm, tools=PLAYWRIGHT_TOOLS, system_prompt=SYSTEM_PROMPT)

# ---------------------------------------------------------------------------
# Run state, shared between the HTTP threads and the runner thread
# ---------------------------------------------------------------------------
_lock = threading.Lock()
_state = {
    "status": "idle",          # idle | running | done | stopped | error
    "message": "",
    "started_at": None,
    "finished_at": None,
    "results": [],             # one entry per ticket, see _new_result()
    "report_md": None,
    "report_json": None,
}
_stop_requested = threading.Event()

# One event loop for the life of the server, every run is scheduled onto it
_loop = asyncio.new_event_loop()
threading.Thread(target=_loop.run_forever, daemon=True).start()


def _snapshot() -> dict:
    with _lock:
        return json.loads(json.dumps(_state))


def _update(**kw):
    with _lock:
        _state.update(kw)


def _new_result(ticket: dict) -> dict:
    return {
        "key": ticket["key"],
        "summary": ticket["summary"],
        "url": ticket["url"],
        "status": "queued",    # queued | running | PASSED | FAILED | UNKNOWN | ERROR | SKIPPED
        "steps": [],
        "final_text": "",
        "screenshot": None,
        "duration_s": None,
        "error": None,
    }


def _verdict(text: str) -> str:
    """Use the LAST verdict the agent wrote, in case it quotes the rule earlier."""
    hits = re.findall(r"TEST (PASSED|FAILED)", text.upper())
    return hits[-1] if hits else "UNKNOWN"


def _build_task(ticket: dict, headless: bool) -> str:
    md = ticket_to_markdown(ticket)
    (TASKS_DIR / f"{ticket['key']}.md").write_text(md)
    return (
        md
        + f"\nName the final screenshot \"{ticket['key']}.png\"."
        + f"\nCall launch_browser with headless={str(headless).lower()}."
        + "\nReport a PASS or FAIL for every VERIFY step, then the final verdict.\n"
    )


async def _run_one(result: dict, ticket: dict, headless: bool):
    started = time.time()
    with _lock:
        result["status"] = "running"
    task = _build_task(ticket, headless)
    final_text = ""
    try:
        # astream gives each step as it happens, so the page can show live progress
        async for update in agent.astream(
            {"messages": [{"role": "user", "content": task}]},
            config={"recursion_limit": 150},
            stream_mode="updates",
        ):
            for node_update in update.values():
                for msg in (node_update or {}).get("messages", []):
                    if msg.type == "ai" and msg.tool_calls:
                        lines = [f"-> {c['name']}({c['args']})" for c in msg.tool_calls]
                    elif msg.type == "tool":
                        lines = [f"   {str(msg.content)[:500]}"]
                    elif msg.type == "ai":
                        final_text = msg.text
                        lines = []
                    else:
                        lines = []
                    with _lock:
                        result["steps"].extend(lines)
        status = _verdict(final_text)
        error = None
    except Exception as exc:  # one broken ticket must not stop the rest
        status, error = "ERROR", f"{type(exc).__name__}: {exc}"
    finally:
        # The agent may have crashed mid-test, never leave a browser open for the next ticket
        await playwright_tools.close_browser.ainvoke({})

    shot = SCREENSHOTS / f"{ticket['key']}.png"
    with _lock:
        result.update(
            status=status,
            error=error,
            final_text=final_text,
            screenshot=shot.name if shot.exists() and shot.stat().st_mtime >= started else None,
            duration_s=round(time.time() - started, 1),
        )


def _write_report(results: list[dict], started_at: str) -> tuple[str, str]:
    REPORTS.mkdir(exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    counts = {s: sum(r["status"] == s for r in results)
              for s in ("PASSED", "FAILED", "UNKNOWN", "ERROR", "SKIPPED")}

    lines = [
        "# Combined Jira test run",
        "",
        f"Started: {started_at}  ",
        f"Finished: {datetime.now().isoformat(timespec='seconds')}",
        "",
        f"**{counts['PASSED']} passed, {counts['FAILED']} failed, "
        f"{counts['UNKNOWN']} no verdict, {counts['ERROR']} errored, "
        f"{counts['SKIPPED']} skipped** out of {len(results)}",
        "",
        "| Ticket | Summary | Result | Time (s) |",
        "|---|---|---|---|",
    ]
    for r in results:
        lines.append(f"| [{r['key']}]({r['url']}) | {r['summary']} | {r['status']} | "
                     f"{r['duration_s'] if r['duration_s'] is not None else '-'} |")
    for r in results:
        lines += ["", f"## {r['key']}: {r['summary']}", "", f"Result: **{r['status']}**"]
        if r["error"]:
            lines += ["", f"Error: `{r['error']}`"]
        if r["screenshot"]:
            lines += ["", f"![{r['key']}](../screenshots/{r['screenshot']})"]
        if r["final_text"]:
            lines += ["", r["final_text"]]

    md_name, json_name = f"run_{stamp}.md", f"run_{stamp}.json"
    (REPORTS / md_name).write_text("\n".join(lines) + "\n")
    (REPORTS / json_name).write_text(json.dumps(
        {"started_at": started_at, "counts": counts, "results": results}, indent=2))
    return md_name, json_name


def _runner(tickets: list[dict], headless: bool):
    started_at = _snapshot()["started_at"]
    with _lock:
        results = _state["results"]

    async def run_all():
        for ticket, result in zip(tickets, results):
            if _stop_requested.is_set():
                with _lock:
                    result["status"] = "SKIPPED"
                continue
            _update(message=f"Running {ticket['key']}")
            await _run_one(result, ticket, headless)

    try:
        # Not asyncio.run(): that makes a new loop per run, but the DeepSeek client keeps
        # its HTTP connections bound to the loop of the first run, so the second run
        # fails with "Event loop is closed". One long-lived loop serves every run.
        asyncio.run_coroutine_threadsafe(run_all(), _loop).result()
        md_name, json_name = _write_report(_snapshot()["results"], started_at)
        _update(status="stopped" if _stop_requested.is_set() else "done",
                message="Run complete.", report_md=md_name, report_json=json_name,
                finished_at=datetime.now().isoformat(timespec="seconds"))
    except Exception as exc:
        _update(status="error", message=f"{type(exc).__name__}: {exc}",
                finished_at=datetime.now().isoformat(timespec="seconds"))


def start_run(text: str, headless: bool) -> dict:
    with _lock:
        if _state["status"] == "running":
            raise JiraError("A run is already in progress.")
    tickets = resolve_input(text)
    TASKS_DIR.mkdir(exist_ok=True)
    _stop_requested.clear()
    _update(status="running", message=f"Fetched {len(tickets)} ticket(s).",
            started_at=datetime.now().isoformat(timespec="seconds"), finished_at=None,
            results=[_new_result(t) for t in tickets], report_md=None, report_json=None)
    threading.Thread(target=_runner, args=(tickets, headless), daemon=True).start()
    return _snapshot()


# ---------------------------------------------------------------------------
# HTTP server (stdlib only, nothing extra to install)
# ---------------------------------------------------------------------------
class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):  # keep the terminal quiet, the page polls every second
        pass

    def _send(self, code: int, body: bytes, ctype: str):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _json(self, code: int, data):
        self._send(code, json.dumps(data).encode(), "application/json")

    def _file(self, folder: Path, name: str, ctype: str):
        path = (folder / Path(name).name)  # Path(name).name blocks ../ traversal
        if not path.is_file():
            return self._json(404, {"error": "not found"})
        self._send(200, path.read_bytes(), ctype)

    def _body(self) -> dict:
        length = int(self.headers.get("Content-Length") or 0)
        return json.loads(self.rfile.read(length) or b"{}")

    def do_GET(self):
        path = self.path.split("?")[0]
        if path in ("/", "/index.html"):
            return self._send(200, FRONTEND.read_bytes(), "text/html; charset=utf-8")
        if path == "/api/status":
            return self._json(200, _snapshot())
        if path.startswith("/screenshots/"):
            return self._file(SCREENSHOTS, path.removeprefix("/screenshots/"), "image/png")
        if path.startswith("/reports/"):
            name = path.removeprefix("/reports/")
            ctype = "application/json" if name.endswith(".json") else "text/markdown; charset=utf-8"
            return self._file(REPORTS, name, ctype)
        self._json(404, {"error": "not found"})

    def do_POST(self):
        try:
            body = self._body()
            if self.path == "/api/preview":
                tickets = resolve_input(body.get("input", ""))
                return self._json(200, {"tickets": [
                    {k: t[k] for k in ("key", "summary", "url")} for t in tickets]})
            if self.path == "/api/run":
                return self._json(200, start_run(body.get("input", ""),
                                                  bool(body.get("headless", False))))
            if self.path == "/api/stop":
                _stop_requested.set()
                _update(message="Stopping after the current ticket finishes.")
                return self._json(200, _snapshot())
            self._json(404, {"error": "not found"})
        except JiraError as exc:
            self._json(400, {"error": str(exc)})
        except json.JSONDecodeError:
            self._json(400, {"error": "Request body must be JSON."})


if __name__ == "__main__":
    server = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    print(f"Jira test executor running at http://localhost:{PORT}  (Ctrl+C to stop)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down.")
