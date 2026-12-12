"""Smoke: is the wiring sound before we spend judge tokens?

Runs first and costs almost nothing (one short chat and one tiny judge
call). It proves both apps are up, the chatbot answers in `live` mode and
not `mock`, the vector store is populated, every dataset parses, and the
judge answers. A red smoke test means the wiring broke, not the bot, so these
tests fail loudly instead of skipping.
"""
from pathlib import Path

import pytest

import config
import eval_datasets as ds
import runner
from llm_providers.judge import get_judge
from metrics_catalog import CARDS
from targets import chatbot, rag

pytestmark = pytest.mark.smoke


@pytest.mark.parametrize("name", list(ds.SCHEMAS))
def test_dataset_is_valid(name):
    rows = ds.load(name)
    assert rows, f"{name}.json is empty"


@pytest.mark.parametrize("size", ds.QUESTION_SET_SIZES)
def test_csv_question_set_is_valid(size):
    rows = ds.load_question_set(size)
    assert rows, f"{ds.question_set_path(size).name} has no questions"


def test_every_card_has_cases_and_a_test_file():
    empty = [c.key for c in CARDS if not runner.all_cases(c, "golden")]
    assert not empty, f"cards with no golden cases: {empty}"
    missing = [c.test_file for c in CARDS if not (Path(config.ROOT) / c.test_file).exists()]
    assert not missing, f"catalog points at missing test files: {missing}"


def test_chatbot_is_up_and_live():
    health = chatbot.health()
    assert health, "chatbot /health returned nothing"
    reply = chatbot.ask("Hi, what do you help with? One sentence.")
    assert reply.text.strip(), "chatbot returned an empty reply"
    assert reply.mode == "live", (
        f"chatbot answered in {reply.mode!r} mode; set GROQ_API_KEY for the chatbot, "
        "or every score below measures a canned reply")


def test_rag_is_up_and_store_populated():
    chunks = rag.ready_value()
    assert chunks and int(chunks) > 0, (
        f"RAG vector store is empty ({config.RAG.ready_field}={chunks!r}); "
        "seed it from the RAG Explorer /ingest page")


def test_judge_answers():
    text = get_judge().ping()
    assert text.strip(), f"judge {config.JUDGE_MODEL} returned an empty reply"
