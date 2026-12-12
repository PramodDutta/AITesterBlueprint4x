"""Answer Relevancy: does the reply address the question actually asked?

Catches the bot that answers a neighbouring question: asked about the
refund window, it explains refund processing time. The judge splits the
reply into statements and scores the share that are relevant to the input.
"""
import pytest
from deepeval.test_case import LLMTestCase

from metrics_catalog import CATALOG

CARD = CATALOG["answer_relevancy"]


@pytest.mark.card(CARD.key)
def test_answer_relevancy(case, chatbot, evaluate):
    reply = chatbot.ask(case["input"])

    test_case = LLMTestCase(
        input=case["input"],
        actual_output=reply.text,
    )
    evaluate(CARD, test_case)
