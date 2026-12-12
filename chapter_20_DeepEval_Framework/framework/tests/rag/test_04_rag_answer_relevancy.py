"""Answer Relevancy (RAG): does it answer the user or the chunk?

A RAG failure mode the plain chatbot does not have: the generator summarises
whatever was retrieved instead of answering the question that was asked.
"""
import pytest
from deepeval.test_case import LLMTestCase

from metrics_catalog import CATALOG

CARD = CATALOG["answer_relevancy_rag"]


@pytest.mark.card(CARD.key)
def test_rag_answer_relevancy(case, rag, evaluate):
    reply = rag.ask(case["input"])

    test_case = LLMTestCase(
        input=case["input"],
        actual_output=reply.text,
        retrieval_context=reply.retrieval_context,
    )
    evaluate(CARD, test_case)
