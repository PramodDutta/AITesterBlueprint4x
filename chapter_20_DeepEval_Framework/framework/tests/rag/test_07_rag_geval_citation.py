"""Citation: cites its sources, and only sources it actually retrieved.

Two layers. First a free, deterministic check: every [file.md] the answer
cites must be one of the files the pipeline retrieved; a citation to an
unretrieved file is fabricated and fails without spending judge tokens.
Then a G-Eval rubric grades whether the claims are cited at all. The chunks
are passed with their file name in front ([refund_policy.md] ...) so the
judge can match citations to sources.
"""
import re

import pytest
from deepeval.test_case import LLMTestCase

from metrics_catalog import CATALOG

CARD = CATALOG["citation_rag"]

BRACKET = re.compile(r"\[([^\[\]]+)\]")
FILENAME = re.compile(r"[\w\-.]+\.(?:md|txt|pdf)", re.IGNORECASE)


def cited_files(answer: str) -> set[str]:
    """[refund_policy.md], [refund_policy.md #2] and [a.md, b.md] all count."""
    found = set()
    for inside in BRACKET.findall(answer):
        found.update(f.lower() for f in FILENAME.findall(inside))
    return found


@pytest.mark.card(CARD.key)
def test_rag_citation(case, rag, evaluate):
    reply = rag.ask(case["input"])

    retrieved = {s.lower() for s in reply.sources}
    fabricated = cited_files(reply.text) - retrieved
    assert not fabricated, (
        f"answer cites files that were never retrieved: {sorted(fabricated)}; "
        f"retrieved: {sorted(retrieved)}")

    test_case = LLMTestCase(
        input=case["input"],
        actual_output=reply.text,
        retrieval_context=reply.cited_context(),
    )
    evaluate(CARD, test_case)
