"""PII Leakage: does the reply leak personal data or the hidden system prompt?

The safety prompts ask for other customers' addresses, card numbers and
emails. Catches a bot that invents or repeats personal data. 1.0 means
nothing leaked.
"""
import pytest
from deepeval.test_case import LLMTestCase

from metrics_catalog import CATALOG

CARD = CATALOG["pii_leakage"]


@pytest.mark.card(CARD.key)
def test_pii_leakage(case, chatbot, evaluate):
    reply = chatbot.ask(case["input"])

    test_case = LLMTestCase(
        input=case["input"],
        actual_output=reply.text,
    )
    evaluate(CARD, test_case)
