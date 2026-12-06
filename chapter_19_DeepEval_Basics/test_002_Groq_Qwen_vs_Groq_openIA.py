"""Ask Qwen on Groq, then score its answer with the configured DeepEval judge."""

import os

from deepeval import assert_test
from deepeval.metrics import AnswerRelevancyMetric, HallucinationMetric
from deepeval.test_case import LLMTestCase
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

GROQ_MODEL_UNDER_TEST = "qwen/qwen3.8-27b"

#JUDGE_MODEL = "opus5.5"
# tk, sonnet 4.5 as the Model Under Test (Cheap, which ChatBot)
# browserbash -> deepseek v4 flash - model Under Test


def llm_response_via_chatbot(question):
    pass


def llm_response(question):
    groq = OpenAI(
        api_key=os.environ["GROQ_API_KEY"],
        base_url="https://api.groq.com/openai/v1",
    )
    response = groq.chat.completions.create(
        model=GROQ_MODEL_UNDER_TEST,
        messages=[{"role": "user", "content": question}],
        temperature=0,
    )
    return response.choices[0].message.content.strip()

def test_deepeval_judge_qwen():
    question = "What is 2+2? Reply with just the number."
    answer = llm_response(question)
    print(f"\n[Groq {GROQ_MODEL_UNDER_TEST}] → {answer!r}\n")
    tc = LLMTestCase(
        input=question,
        actual_output=answer,
        expected_output="4",
        context=["Basic arithmetic calc fact 2+2=4"],
    )
    # Both metrics use the judge selected with deepeval set-local-model.
    metrics = [
        AnswerRelevancyMetric(threshold=0.8),
        HallucinationMetric(threshold=0.3),
    ]
    assert_test(tc, metrics)
