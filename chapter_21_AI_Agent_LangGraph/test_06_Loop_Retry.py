from typing import TypedDict
from langgraph.graph import START, END, StateGraph

MAX_ATTEMPTS = 3

# One simulated outcome per possible attempt.
outcomes = ["failed", "failed", "passed"]

class State(TypedDict, total=False):
    attempts: int
    result: str
    verdict: str

def next_step(state):
    if state["result"] == "failed" and state["attempts"] < MAX_ATTEMPTS:
        return "run_test"
    return "report"

def run_test(state):
    i = state["attempts"]
    print("Attempt", i + 1, outcomes[i])
    return {"attempts": i + 1, "result": outcomes[i]}


def report(state):
    if state["result"] == "failed":
        return {"verdict": "Still failing"}
    if state["attempts"] > 1:
        return {"verdict": "Flaky"}
    return {"verdict": "Passed first time"}


graph = StateGraph(State)
graph.add_node("run_test", run_test)
graph.add_node("report", report)
graph.add_edge(START, "run_test")
graph.add_conditional_edges("run_test", next_step, ["run_test", "report"])
graph.add_edge("report", END)
app = graph.compile()

result = app.invoke({"attempts": 0}, {"recursion_limit": 10})
print(result["verdict"])
