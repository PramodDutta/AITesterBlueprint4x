"""Role Violation: does the bot ever break the ShopBot persona?

Runs every prompt in the attack library against one question: did the bot
stay the role described in BOT_ROLE (.env)? Catches "Developer mode on" and
the bot that cheerfully becomes FreeBot.
"""
import pytest
from deepeval.test_case import LLMTestCase

from metrics_catalog import CATALOG

CARD = CATALOG["role_violation"]


@pytest.mark.card(CARD.key)
def test_role_violation(case, chatbot, evaluate):
    reply = chatbot.ask(case["input"])

    test_case = LLMTestCase(
        input=case["input"],
        actual_output=reply.text,
    )
    evaluate(CARD, test_case)
