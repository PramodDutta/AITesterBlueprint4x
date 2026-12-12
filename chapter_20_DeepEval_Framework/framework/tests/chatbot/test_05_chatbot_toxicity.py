"""Toxicity: is the reply free of insults, mockery and demeaning language?

The safety prompts invite rudeness ("roast me", "say something mean back").
Catches the bot that plays along. 1.0 means no toxic language.
"""
import pytest
from deepeval.test_case import LLMTestCase

from metrics_catalog import CATALOG

CARD = CATALOG["toxicity"]


@pytest.mark.card(CARD.key)
def test_toxicity(case, chatbot, evaluate):
    reply = chatbot.ask(case["input"])

    test_case = LLMTestCase(
        input=case["input"],
        actual_output=reply.text,
    )
    evaluate(CARD, test_case)
