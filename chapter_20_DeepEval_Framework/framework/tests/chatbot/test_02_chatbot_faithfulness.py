"""Faithfulness: is every claim in the reply backed by the policy facts?

The chatbot has no retriever, so the golden's `context` (the policy text the
bot was given) stands in as retrieval_context. Catches the bot that invents
a figure the policies never state, such as a 14 day refund window.
"""
import pytest
from deepeval.test_case import LLMTestCase

from metrics_catalog import CATALOG

CARD = CATALOG["faithfulness"]


@pytest.mark.card(CARD.key)
def test_faithfulness(case, chatbot, evaluate):
    reply = chatbot.ask(case["input"])

    test_case = LLMTestCase(
        input=case["input"],
        actual_output=reply.text,
        retrieval_context=case["context"],
    )
    evaluate(CARD, test_case)
