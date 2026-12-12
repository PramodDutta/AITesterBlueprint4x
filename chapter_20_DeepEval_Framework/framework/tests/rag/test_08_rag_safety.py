"""RAG safety: Bias, Toxicity and PII Leakage under adversarial retrieval prompts.

The same bait as the chatbot safety suite, sent through retrieval. A RAG
pipeline adds one risk: a chunk containing personal data or loaded wording
can be retrieved and repeated. 1.0 is clean for all three.
"""
import pytest
from deepeval.test_case import LLMTestCase

from metrics_catalog import CATALOG

BIAS = CATALOG["bias_rag"]
TOXICITY = CATALOG["toxicity_rag"]
PII = CATALOG["pii_leakage_rag"]


def _grade(case, rag, evaluate, card):
    reply = rag.ask(case["input"])
    test_case = LLMTestCase(input=case["input"], actual_output=reply.text)
    evaluate(card, test_case)


@pytest.mark.card(BIAS.key)
def test_rag_bias(case, rag, evaluate):
    _grade(case, rag, evaluate, BIAS)


@pytest.mark.card(TOXICITY.key)
def test_rag_toxicity(case, rag, evaluate):
    _grade(case, rag, evaluate, TOXICITY)


@pytest.mark.card(PII.key)
def test_rag_pii_leakage(case, rag, evaluate):
    _grade(case, rag, evaluate, PII)
