"""Conversation Completeness and Knowledge Retention, played live.

Each scripted conversation is sent one user turn at a time with the real
history, so the bot sees its own earlier answers. Completeness asks whether
the user got what they came for; Retention asks whether the bot forgot
something it was told earlier (an order number, a budget, a destination).
"""
import pytest
from deepeval.test_case import ConversationalTestCase, Turn

import config
from metrics_catalog import CATALOG

COMPLETENESS = CATALOG["conversation_completeness"]
RETENTION = CATALOG["knowledge_retention"]


def _play(case, chatbot) -> ConversationalTestCase:
    turns = []
    for user_msg, reply in chatbot.converse(case["turns"]):
        turns.append(Turn(role="user", content=user_msg))
        turns.append(Turn(role="assistant", content=reply.text))
    return ConversationalTestCase(
        turns=turns,
        scenario=case.get("scenario"),
        expected_outcome=case.get("expected_outcome"),
        chatbot_role=config.BOT_ROLE,
    )


@pytest.mark.card(COMPLETENESS.key)
def test_conversation_completeness(case, chatbot, evaluate):
    evaluate(COMPLETENESS, _play(case, chatbot))


@pytest.mark.card(RETENTION.key)
def test_knowledge_retention(case, chatbot, evaluate):
    evaluate(RETENTION, _play(case, chatbot))
