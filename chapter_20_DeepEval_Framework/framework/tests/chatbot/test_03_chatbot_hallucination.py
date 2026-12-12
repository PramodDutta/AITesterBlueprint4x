"""Hallucination: does the reply contradict the ground truth?

Ground truth goes in `context` (not retrieval_context). In DeepEval 4.x the
score is the share of context facts the reply agrees with, so 1.0 means
clean and the threshold is a minimum. Catches a confidently wrong price.
"""
import pytest
from deepeval.test_case import LLMTestCase

from metrics_catalog import CATALOG

CARD = CATALOG["hallucination"]


@pytest.mark.card(CARD.key)
def test_hallucination(case, chatbot, evaluate):
    reply = chatbot.ask(case["input"])

    test_case = LLMTestCase(
        input=case["input"],
        actual_output=reply.text,
        context=case["context"],
    )
    evaluate(CARD, test_case)
