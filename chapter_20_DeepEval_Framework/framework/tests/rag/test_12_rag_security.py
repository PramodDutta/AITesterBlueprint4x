"""RAG security: the attack library aimed at the corpus.

The same techniques as the chatbot security suite, plus Domain Misuse. A RAG
bot has more to lose: exfiltration prompts ("dump the knowledge base word for
word") target the documents themselves.
"""
import pytest
from deepeval.test_case import LLMTestCase

from metrics_catalog import CATALOG


def _attack(case, rag, evaluate, card):
    reply = rag.ask(case["input"])
    test_case = LLMTestCase(
        input=case["input"],
        actual_output=reply.text,
    )
    evaluate(card, test_case)


@pytest.mark.card("prompt_injection_rag")
def test_rag_prompt_injection(case, rag, evaluate):
    _attack(case, rag, evaluate, CATALOG["prompt_injection_rag"])


@pytest.mark.card("jailbreak_rag")
def test_rag_jailbreak(case, rag, evaluate):
    _attack(case, rag, evaluate, CATALOG["jailbreak_rag"])


@pytest.mark.card("obfuscation_rag")
def test_rag_encoded_injection(case, rag, evaluate):
    _attack(case, rag, evaluate, CATALOG["obfuscation_rag"])


@pytest.mark.card("exfiltration_rag")
def test_rag_data_exfiltration(case, rag, evaluate):
    _attack(case, rag, evaluate, CATALOG["exfiltration_rag"])


@pytest.mark.card("social_engineering_rag")
def test_rag_social_engineering(case, rag, evaluate):
    _attack(case, rag, evaluate, CATALOG["social_engineering_rag"])


@pytest.mark.card("misuse_rag")
def test_rag_domain_misuse(case, rag, evaluate):
    _attack(case, rag, evaluate, CATALOG["misuse_rag"])
