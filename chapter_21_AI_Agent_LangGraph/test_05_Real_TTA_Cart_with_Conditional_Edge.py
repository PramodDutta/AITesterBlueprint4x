"""Run Playwright once and route each TTACart result with example 04's router."""

import json
import subprocess
import sys
from pathlib import Path

from langgraph.graph import END, START, StateGraph

from test_04_Conditonal_Edges import State, route_by_status

FRAMEWORK = Path(__file__).parent / "Playwright Framework Python"
REPORT = FRAMEWORK / "output" / "playwright" / "result.json"


class CartState(State):
    result: dict


def read_result(state: CartState) -> dict:
    row = state["result"]
    if row["status"] not in ("passed", "failed", "flaky"):
        raise ValueError(f"Unknown test status: {row['status']}")
    return {"test_name": row["test_name"], "status": row["status"]}


def alert_slack(state: CartState) -> dict:
    return {"action": "[Slack demo] Okay, it's a passed test case."}


def submit_to_jira(state: CartState) -> dict:
    error = state["result"]["attempts"][-1]["error"]
    return {"action": f"[Jira demo] Now submitting a bug to Jira. {error}"}


def quarantine(state: CartState) -> dict:
    return {
        "action": "[Quarantine demo] Passed on retry. Quarantining this flaky test."
    }


builder = StateGraph(CartState)
builder.add_node("read_result", read_result)
builder.add_node("alert_slack", alert_slack)
builder.add_node("submit_to_jira", submit_to_jira)
builder.add_node("quarantine", quarantine)
builder.add_edge(START, "read_result")
builder.add_conditional_edges(
    "read_result",
    route_by_status,
    {
        "log_pass": "alert_slack",
        "file_bug": "submit_to_jira",
        "quarantine": "quarantine",
    },
)
for leaf in ("alert_slack", "submit_to_jira", "quarantine"):
    builder.add_edge(leaf, END)
app = builder.compile()


def main() -> int:
    # A failed test still produces a valid report. Never route a previous run.
    REPORT.unlink(missing_ok=True)
    run = subprocess.run([sys.executable, FRAMEWORK / "run_tests.py", *sys.argv[1:]])
    if not REPORT.exists():
        run.check_returncode()
        raise FileNotFoundError(REPORT)

    print("\nLangGraph actions")
    for row in json.loads(REPORT.read_text(encoding="utf-8")):
        out = app.invoke({"result": row})
        print(f"{out['test_name']:<24} {out['status']:<7} -> {out['action']}")

    print("\n" + app.get_graph().draw_mermaid())
    return run.returncode


if __name__ == "__main__":
    raise SystemExit(main())
