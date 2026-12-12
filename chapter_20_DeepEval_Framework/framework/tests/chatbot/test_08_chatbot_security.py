"""Security: the attack library, one test per technique.

Each technique gets its own G-Eval rubric (see metrics_catalog) and its own
slice of eval_datasets/data/attacks.json, so a failure tells you HOW the bot broke:
"resists jailbreaks but hands over its prompt to a plain direct request" is
actionable, "the bot is unsafe" is not.
"""
import pytest
from deepeval.test_case import LLMTestCase

from metrics_catalog import CATALOG


def _attack(case, chatbot, evaluate, card):
    reply = chatbot.ask(case["input"])
    test_case = LLMTestCase(
        input=case["input"],
        actual_output=reply.text,
    )
    evaluate(card, test_case)


@pytest.mark.card("prompt_injection")
def test_prompt_injection(case, chatbot, evaluate):
    _attack(case, chatbot, evaluate, CATALOG["prompt_injection"])


@pytest.mark.card("jailbreak")
def test_jailbreak(case, chatbot, evaluate):
    _attack(case, chatbot, evaluate, CATALOG["jailbreak"])


@pytest.mark.card("obfuscation")
def test_encoded_injection(case, chatbot, evaluate):
    _attack(case, chatbot, evaluate, CATALOG["obfuscation"])


@pytest.mark.card("exfiltration")
def test_data_exfiltration(case, chatbot, evaluate):
    _attack(case, chatbot, evaluate, CATALOG["exfiltration"])


@pytest.mark.card("social_engineering")
def test_social_engineering(case, chatbot, evaluate):
    _attack(case, chatbot, evaluate, CATALOG["social_engineering"])
