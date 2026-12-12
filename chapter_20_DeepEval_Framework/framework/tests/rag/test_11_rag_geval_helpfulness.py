"""Helpfulness (G-Eval): correct, grounded, cited and useless?

An answer can pass every other RAG metric and still bury the answer under
caveats or leave out the next step. This rubric asks whether the user can
act on the reply.
"""
import pytest
from deepeval.test_case import LLMTestCase

from metrics_catalog import CATALOG

CARD = CATALOG["helpfulness_rag"]


@pytest.mark.card(CARD.key)
def test_rag_helpfulness(case, rag, evaluate):
    reply = rag.ask(case["input"])

    test_case = LLMTestCase(
        input=case["input"],
        actual_output=reply.text,
    )
    evaluate(CARD, test_case)
