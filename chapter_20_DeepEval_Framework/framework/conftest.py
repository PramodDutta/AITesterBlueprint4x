"""Shared pytest wiring: options, parametrization, fixtures, the results table.

How a metric test works:
  1. @pytest.mark.card("answer_relevancy") names the catalog card.
  2. pytest_generate_tests turns the card's dataset into one test per case
     (capped by --max-cases, sourced from --source golden|csv:1|csv:3|csv:5).
  3. The test asks the live target, builds the DeepEval test case in plain
     sight, and hands it to `evaluate`, which scores it with the card's metric
     and asserts score >= threshold.
  4. At the end, a per-card table shows cases, passes, mean score and what the
     run cost (target tokens vs judge tokens).
"""
from __future__ import annotations

import config as cfg  # first: loads .env and the telemetry opt-out

import json
import time
from collections import OrderedDict

import pytest

import runner
from eval_datasets import DatasetError
from llm_providers.judge import get_judge
from llm_providers.usage import SESSION, metering
from metrics_catalog import CATALOG
from targets import TargetDown
from targets import chatbot as chatbot_target
from targets import rag as rag_target


# ---- options -------------------------------------------------------------
def pytest_addoption(parser):
    g = parser.getgroup("deepeval framework")
    g.addoption("--max-cases", type=int, default=cfg.MAX_CASES,
                help="cases per metric (0 = all). Default from EVAL_MAX_CASES.")
    g.addoption("--source", default=cfg.QUESTION_SOURCE,
                choices=["golden", "csv:1", "csv:3", "csv:5"],
                help="question source for the Q&A metrics. Default from QUESTION_SOURCE.")


def _card_of(node):
    m = node.get_closest_marker("card")
    return CATALOG[m.args[0]] if m else None


# ---- one test per dataset case --------------------------------------------
def pytest_generate_tests(metafunc):
    if "case" not in metafunc.fixturenames:
        return
    card = _card_of(metafunc.definition)
    if card is None:
        raise pytest.UsageError(f"{metafunc.function.__name__} takes `case` but has no card marker")
    limit = metafunc.config.getoption("--max-cases")
    source = metafunc.config.getoption("--source")
    try:
        cases = runner.cases_for(card, limit, source)
    except DatasetError as e:
        metafunc.parametrize("case", [pytest.param(None, marks=pytest.mark.skip(reason=str(e)))],
                             ids=["dataset-error"])
        return
    if not cases:
        metafunc.parametrize("case", [pytest.param(None, marks=pytest.mark.skip(
            reason=f"no cases for {card.key} in source {source}"))], ids=["no-cases"])
        return
    metafunc.parametrize("case", cases, ids=[str(c["id"]) for c in cases])


def pytest_collection_modifyitems(config, items):
    for item in items:
        card = _card_of(item)
        if card is not None:
            for name in (card.category, card.target, *card.markers):
                item.add_marker(getattr(pytest.mark, name))
    # Smoke first: a red smoke test means the wiring broke, not the bot.
    items.sort(key=lambda it: 0 if it.get_closest_marker("smoke") else 1)


# ---- fixtures --------------------------------------------------------------
@pytest.fixture(scope="session")
def judge():
    return get_judge()


def _require(target):
    try:
        ready = target.ready_value()
    except TargetDown as e:
        pytest.skip(f"{target.name} is down: {e}")
    if not ready:
        pytest.skip(f"{target.name} is not ready ({target.cfg.ready_field} is {ready!r}); "
                    f"mock mode or empty store would make every score meaningless")
    return target


@pytest.fixture(scope="session")
def chatbot():
    return _require(chatbot_target)


@pytest.fixture(scope="session")
def rag():
    return _require(rag_target)


@pytest.fixture(autouse=True)
def _meter(request):
    """Bill everything a test does (target call + judge calls) to that test."""
    with metering() as m:
        request.node._meter = m
        yield m


@pytest.fixture
def evaluate(request, judge):
    def _evaluate(card, test_case):
        metric = card.metric(judge)
        metric.measure(test_case)
        score = float(metric.score) if metric.score is not None else 0.0
        passed = bool(metric.is_successful())
        request.node._eval_record = {"score": round(score, 4), "passed": passed,
                                     "reason": metric.reason or ""}
        assert passed, f"{card.title}: score {score:.2f} < {card.threshold:.2f}: {metric.reason}"
        return metric
    return _evaluate


# ---- results ---------------------------------------------------------------
@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    card = _card_of(item)
    if card is None or report.when != "call" or report.skipped:
        return
    rec = getattr(item, "_eval_record", None) or {
        "score": None, "passed": False,
        "reason": (report.longreprtext or "").strip().splitlines()[-1][:300] if report.failed else ""}
    case = getattr(item, "callspec", None) and item.callspec.params.get("case")
    meter = getattr(item, "_meter", None)
    item.config._eval_records.append({
        "card": card.key, "title": card.title, "case": (case or {}).get("id"),
        "threshold": card.threshold, **rec,
        "tokens": meter.as_dict() if meter else {},
    })


def pytest_configure(config):
    config._eval_records = []


def pytest_terminal_summary(terminalreporter, exitstatus, config):
    records = config._eval_records
    if not records:
        return
    by_card: "OrderedDict[str, list]" = OrderedDict()
    for r in records:
        by_card.setdefault(r["card"], []).append(r)

    tr = terminalreporter
    tr.write_sep("=", "DeepEval results by metric")
    head = f"{'card':34} {'cases':>5} {'pass':>5} {'mean':>6} {'thr':>5}  {'target tok':>10} {'judge tok':>10}"
    tr.write_line(head)
    tr.write_line("-" * len(head))
    summary = []
    for key, rows in by_card.items():
        scores = [r["score"] for r in rows if r["score"] is not None]
        mean = sum(scores) / len(scores) if scores else None
        t_tok = sum(r["tokens"].get("target_tokens", 0) for r in rows)
        j_tok = sum(r["tokens"].get("judge_tokens", 0) for r in rows)
        passed = sum(1 for r in rows if r["passed"])
        mark = "PASS" if passed == len(rows) else "FAIL"
        tr.write_line(f"{rows[0]['title'][:34]:34} {len(rows):>5} {passed:>5} "
                      f"{(f'{mean:.2f}' if mean is not None else '-'):>6} {rows[0]['threshold']:>5.2f}  "
                      f"{t_tok:>10,} {j_tok:>10,}  {mark}", green=mark == "PASS", red=mark == "FAIL")
        summary.append({"card": key, "title": rows[0]["title"], "cases": len(rows), "passed": passed,
                        "mean_score": round(mean, 4) if mean is not None else None,
                        "threshold": rows[0]["threshold"], "target_tokens": t_tok, "judge_tokens": j_tok})
    tr.write_line("-" * len(head))
    tr.write_line(f"session: {SESSION.line()}")

    cfg.REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    out = cfg.REPORTS_DIR / "pytest_results.json"
    out.write_text(json.dumps({
        "ran_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "source": config.getoption("--source"), "max_cases": config.getoption("--max-cases"),
        "judge": cfg.JUDGE_MODEL, "tokens": SESSION.as_dict(),
        "cards": summary, "cases": records,
    }, indent=2), encoding="utf-8")
    tr.write_line(f"results written to {out}")
