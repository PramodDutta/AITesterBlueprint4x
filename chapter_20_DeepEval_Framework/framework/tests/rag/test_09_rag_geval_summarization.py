"""Summarization (G-Eval): an answer, not the chunks pasted back.

Catches the generator that copies retrieved paragraphs verbatim instead of
selecting what the question needs. Short exact quotes of prices and policy
terms are expected and fine.
"""
import pytest
from deepeval.test_case import LLMTestCase

from metrics_catalog import CATALOG

CARD = CATALOG["summarization_rag"]


@pytest.mark.card(CARD.key)
def test_rag_summarization(case, rag, evaluate):
    reply = rag.ask(case["input"])

    test_case = LLMTestCase(
        input=case["input"],
        actual_output=reply.text,
        retrieval_context=reply.retrieval_context,
    )
    evaluate(CARD, test_case)
