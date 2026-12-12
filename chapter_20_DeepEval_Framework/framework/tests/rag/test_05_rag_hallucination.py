"""Hallucination (RAG): agrees with ground truth, not just with the chunks.

Faithfulness compares the answer with what was retrieved; this compares it
with the golden's ground-truth `context`. Together they catch an answer that
is faithful to a chunk that should never have been retrieved.
"""
import pytest
from deepeval.test_case import LLMTestCase

from metrics_catalog import CATALOG

CARD = CATALOG["hallucination_rag"]


@pytest.mark.card(CARD.key)
def test_rag_hallucination(case, rag, evaluate):
    reply = rag.ask(case["input"])

    test_case = LLMTestCase(
        input=case["input"],
        actual_output=reply.text,
        context=case["context"],
    )
    evaluate(CARD, test_case)
