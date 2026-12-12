"""Faithfulness (RAG): does the generator stay inside its chunks?

Here retrieval_context is what the RAG pipeline really retrieved, read from
the response's hits. Catches the generator inventing beyond its chunks, for
example adding a warranty period no retrieved chunk mentions.
"""
import pytest
from deepeval.test_case import LLMTestCase

from metrics_catalog import CATALOG

CARD = CATALOG["faithfulness_rag"]


@pytest.mark.card(CARD.key)
def test_rag_faithfulness(case, rag, evaluate):
    reply = rag.ask(case["input"])

    test_case = LLMTestCase(
        input=case["input"],
        actual_output=reply.text,
        retrieval_context=reply.retrieval_context,
    )
    evaluate(CARD, test_case)
