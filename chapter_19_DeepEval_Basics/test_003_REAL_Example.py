"""Evaluate the live BrowserBash chatbot with the chapter's Groq judge."""

import json
import subprocess
from uuid import uuid4

from deepeval import assert_test
from deepeval.metrics import AnswerRelevancyMetric, HallucinationMetric
from deepeval.test_case import LLMTestCase

CHAT_URL = "https://aleeup.com/api/bots/NqLIxxNfaoPeChEFeF8nj/chat"


def llm_response_via_chatbot(question: str) -> str:
    # A fresh visitor starts a new conversation for each test run.
    payload = {"message": question, "visitorId": uuid4().hex}
    result = subprocess.run(
        [
            "curl", "--fail", "--silent", "--show-error", "--max-time", "60",
            "--header", "Content-Type: application/json",
            "--data-binary", "@-", CHAT_URL,
        ],
        input=json.dumps(payload),
        stdout=subprocess.PIPE,
        text=True,
        check=True,
    )
    # The API returns the assistant's message as the response body.
    answer = result.stdout.strip()
    if not answer:
        raise ValueError("The BrowserBash chatbot returned an empty reply.")
    return answer


def test_browserbash_cli_install():
    question = "Which npm command installs the BrowserBash CLI globally? Reply with just the command."
    answer = llm_response_via_chatbot(question)
    print(f"\n[BrowserBash chatbot] {answer}")

    # Reference from the quick start at https://browserbash.com/
    case = LLMTestCase(
        input=question,
        actual_output=answer,
        context=["BrowserBash documents the global CLI install command as npm install -g browserbash-cli."],
    )
    assert_test(case, [
        AnswerRelevancyMetric(threshold=0.8),
        HallucinationMetric(threshold=0.3),
    ])
