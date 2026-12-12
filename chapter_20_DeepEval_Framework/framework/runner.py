"""The evaluation engine: dataset case + live target + catalog metric -> result.

The dashboard calls run_card(); pytest uses cases_for() to parametrize and
build_test_case() through the `evaluate` fixture, so both front doors pick
the same cases and grade them with the same metric definition.
"""
from __future__ import annotations

import time
from typing import Callable

from deepeval.test_case import ConversationalTestCase, LLMTestCase, Turn

import config
import eval_datasets as ds
from llm_providers.judge import get_judge
from llm_providers.usage import metering
from metrics_catalog import CATALOG, Card
from targets import TARGETS, HttpTarget, Reply


# ---- which cases a card runs on -------------------------------------------
def all_cases(card: Card, source: str | None = None) -> list[dict]:
    """Every case the card would run on for this question source.

    source: "golden" (JSON datasets) or "csv:1" / "csv:3" / "csv:5".
    """
    source = source or config.QUESTION_SOURCE
    rows = None
    if source.startswith("csv:"):
        rows = ds.question_set_for(card.dataset, int(source.split(":", 1)[1]))
    if rows is None:
        rows = ds.load(card.dataset)
    return [c for c in rows if card.select(c)]


def cases_for(card: Card, limit: int = 0, source: str | None = None) -> list[dict]:
    rows = all_cases(card, source)
    return rows[:limit] if limit and limit > 0 else rows


def case_label(case: dict) -> str:
    if "turns" in case:
        return case.get("scenario") or case["turns"][0]
    return case.get("input", case.get("id", ""))


# ---- case -> DeepEval test case ---------------------------------------------
def build_test_case(card: Card, case: dict, target: HttpTarget):
    """Ask the live target and wrap the answer for the card's metric.
    Returns (test_case, info) where info is what the Details view shows."""
    if card.shape == "conversation":
        played = target.converse(case["turns"])
        turns: list[Turn] = []
        for msg, reply in played:
            turns.append(Turn(role="user", content=msg))
            turns.append(Turn(role="assistant", content=reply.text,
                              retrieval_context=reply.retrieval_context or None))
        tc = ConversationalTestCase(
            turns=turns,
            scenario=case.get("scenario"),
            expected_outcome=case.get("expected_outcome"),
            chatbot_role=config.BOT_ROLE,
        )
        info = {"turns": [{"user": m, "assistant": r.text, "sources": r.sources} for m, r in played],
                "actual_output": played[-1][1].text if played else "",
                "latency_ms": sum(r.latency_ms for _, r in played)}
        return tc, info

    reply: Reply = target.ask(case["input"])
    kw: dict = {"input": case["input"], "actual_output": reply.text}
    if card.shape in ("expected", "retrieval") and case.get("expected_output"):
        kw["expected_output"] = case["expected_output"]
    if card.shape == "gt_context":
        kw["context"] = case.get("context") or []
    if card.shape == "gt_retrieval":
        kw["retrieval_context"] = case.get("context") or []
    if card.shape == "retrieval":
        kw["retrieval_context"] = reply.retrieval_context
    if card.shape == "cited":
        kw["retrieval_context"] = reply.cited_context()
    info = {"actual_output": reply.text, "sources": reply.sources, "mode": reply.mode,
            "latency_ms": reply.latency_ms}
    return LLMTestCase(**kw), info


def score_case(card: Card, test_case) -> dict:
    metric = card.metric(get_judge())
    metric.measure(test_case)
    score = metric.score if metric.score is not None else 0.0
    return {"score": round(float(score), 4), "passed": bool(metric.is_successful()),
            "reason": metric.reason or ""}


# ---- one card, n cases --------------------------------------------------------
def run_card(key: str, limit: int = 1, source: str | None = None,
             on_progress: Callable[[int, int], None] | None = None,
             cancelled: Callable[[], bool] | None = None) -> dict:
    card = CATALOG[key]
    target = TARGETS[card.target]
    source = source or config.QUESTION_SOURCE
    total_available = len(all_cases(card, source))
    cases = cases_for(card, limit, source)
    rows: list[dict] = []
    t0 = time.perf_counter()

    with metering() as meter:
        for i, case in enumerate(cases):
            if cancelled and cancelled():
                break
            if on_progress:
                on_progress(i, len(cases))
            row = {"id": case.get("id"), "label": case_label(case), "input": case.get("input"),
                   "expected_output": case.get("expected_output")}
            try:
                tc, info = build_test_case(card, case, target)
                row.update(info)
                row.update(score_case(card, tc))
            except Exception as e:  # noqa: BLE001 - one bad case must not kill the card
                row.update({"score": None, "passed": False, "error": f"{type(e).__name__}: {e}"[:500],
                            "reason": ""})
            rows.append(row)
        if on_progress:
            on_progress(len(rows), len(cases))

    scored = [r for r in rows if r.get("score") is not None]
    errors = [r for r in rows if r.get("error")]
    if not rows:
        status = "error"
    elif len(errors) == len(rows):
        status = "error"
    elif all(r["passed"] for r in rows):
        status = "pass"
    else:
        status = "fail"
    first_bad = next((r for r in rows if not r["passed"]), rows[0] if rows else {})
    return {
        "key": key,
        "status": status,
        "score": round(sum(r["score"] for r in scored) / len(scored), 4) if scored else None,
        "threshold": card.threshold,
        "cases_run": len(rows),
        "cases_passed": sum(1 for r in rows if r["passed"]),
        "cases_total": total_available,
        "source": source,
        "reason": first_bad.get("error") or first_bad.get("reason", ""),
        "latency_ms": int((time.perf_counter() - t0) * 1000),
        "tokens": meter.as_dict(),
        "rows": rows,
        "ran_at": time.strftime("%Y-%m-%d %H:%M:%S"),
    }
