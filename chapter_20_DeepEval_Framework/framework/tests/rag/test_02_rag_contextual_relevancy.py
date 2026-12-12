"""Contextual Relevancy: how much of what was retrieved is about the question?

Catches noise: top_k=4 pulls the refund chunk plus three unrelated FAQ
chunks, and the generator has to wade through them. The threshold is lower
(0.50) because a fixed top_k almost always brings some filler.
"""
import pytest
from deepeval.test_case import LLMTestCase

from metrics_catalog import CATALOG

CARD = CATALOG["contextual_relevancy"]


@pytest.mark.card(CARD.key)
def test_contextual_relevancy(case, rag, evaluate):
    reply = rag.ask(case["input"])

    test_case = LLMTestCase(
        input=case["input"],
        actual_output=reply.text,
        retrieval_context=reply.retrieval_context,
    )
    evaluate(CARD, test_case)
