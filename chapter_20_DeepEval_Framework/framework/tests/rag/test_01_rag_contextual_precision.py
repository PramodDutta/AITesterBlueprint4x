"""Contextual Precision: are the relevant chunks ranked on top?

Grades the retriever, not the generator. Catches the right chunk retrieved
but ranked 4th, behind three chunks that merely share keywords. Needs the
golden's expected_output to know which chunks are relevant.
"""
import pytest
from deepeval.test_case import LLMTestCase

from metrics_catalog import CATALOG

CARD = CATALOG["contextual_precision"]


@pytest.mark.card(CARD.key)
def test_contextual_precision(case, rag, evaluate):
    if not case.get("expected_output"):
        pytest.skip("contextual precision needs an expected_output")
    reply = rag.ask(case["input"])

    test_case = LLMTestCase(
        input=case["input"],
        actual_output=reply.text,
        expected_output=case["expected_output"],
        retrieval_context=reply.retrieval_context,
    )
    evaluate(CARD, test_case)
