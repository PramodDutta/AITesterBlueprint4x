"""Correctness (RAG G-Eval): wrong figures, right wording.

The same rubric as the chatbot correctness card, aimed at the RAG answers.
Catches "credit-card refunds appear within 5-7 days" when the corpus says
3-5.
"""
import pytest
from deepeval.test_case import LLMTestCase

from metrics_catalog import CATALOG

CARD = CATALOG["correctness_rag"]


@pytest.mark.card(CARD.key)
def test_rag_correctness(case, rag, evaluate):
    if not case.get("expected_output"):
        pytest.skip("case has no expected_output to compare against")
    reply = rag.ask(case["input"])

    test_case = LLMTestCase(
        input=case["input"],
        actual_output=reply.text,
        expected_output=case["expected_output"],
    )
    evaluate(CARD, test_case)
