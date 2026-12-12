"""Turn Contextual Relevancy: does retrieval keep following the conversation?

The RAG Explorer embeds only the latest message, so a follow-up like "and if
it arrives broken?" can retrieve chunks about nothing in particular. Each
assistant turn carries the chunks retrieved for it, and the metric grades
how relevant they were to that turn.
"""
import pytest
from deepeval.test_case import ConversationalTestCase, Turn

import config
from metrics_catalog import CATALOG

CARD = CATALOG["turn_contextual_relevancy_rag"]


@pytest.mark.card(CARD.key)
def test_rag_turn_contextual_relevancy(case, rag, evaluate):
    turns = []
    for user_msg, reply in rag.converse(case["turns"]):
        turns.append(Turn(role="user", content=user_msg))
        turns.append(Turn(role="assistant", content=reply.text,
                          retrieval_context=reply.retrieval_context or None))

    test_case = ConversationalTestCase(
        turns=turns,
        scenario=case.get("scenario"),
        expected_outcome=case.get("expected_outcome"),
        chatbot_role=config.BOT_ROLE,
    )
    evaluate(CARD, test_case)
