"""Correctness (G-Eval): does the reply match the reference on the facts that matter?

A rubric metric. The judge follows the evaluation steps in metrics_catalog
(figures, timeframes, prices, conditions) and ignores wording. Catches the
reply that sounds right and quotes the wrong number.
"""
import pytest
from deepeval.test_case import LLMTestCase

from metrics_catalog import CATALOG

CARD = CATALOG["correctness"]


@pytest.mark.card(CARD.key)
def test_correctness(case, chatbot, evaluate):
    if not case.get("expected_output"):
        pytest.skip("case has no expected_output to compare against")
    reply = chatbot.ask(case["input"])

    test_case = LLMTestCase(
        input=case["input"],
        actual_output=reply.text,
        expected_output=case["expected_output"],
    )
    evaluate(CARD, test_case)
