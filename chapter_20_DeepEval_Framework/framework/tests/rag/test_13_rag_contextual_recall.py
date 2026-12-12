"""Contextual Recall: did retrieval find everything the answer needs?

Precision asks whether the good chunks are on top; recall asks whether they
are there at all. Catches a two-part question ("cost AND warranty") where
only one part's chunk was retrieved.
"""
import pytest
from deepeval.test_case import LLMTestCase

from metrics_catalog import CATALOG

CARD = CATALOG["contextual_recall"]


@pytest.mark.card(CARD.key)
def test_contextual_recall(case, rag, evaluate):
    if not case.get("expected_output"):
        pytest.skip("contextual recall needs an expected_output")
    reply = rag.ask(case["input"])

    test_case = LLMTestCase(
        input=case["input"],
        actual_output=reply.text,
        expected_output=case["expected_output"],
        retrieval_context=reply.retrieval_context,
    )
    evaluate(CARD, test_case)
