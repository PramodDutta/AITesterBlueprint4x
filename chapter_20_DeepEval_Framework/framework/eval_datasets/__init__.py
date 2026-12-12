"""Load, validate and save the JSON datasets every metric reads from.

Datasets live in config.DATASET_DIR (default datasets/data/), one JSON array
per file. Swap the folder in .env to evaluate a different bot with your own
questions; edit them by hand or from the dashboard's Datasets panel. Every
save is validated against SCHEMAS and the previous file is backed up to
reports/dataset_backups/.
"""
from __future__ import annotations

import json
import shutil
import time
from pathlib import Path

import config

# name -> what each case must / may contain. "template" is what the
# dashboard inserts when you click "Add case".
SCHEMAS: dict[str, dict] = {
    "goldens": {
        "title": "Chatbot goldens",
        "description": "Questions with a reference answer. `context` is the ground truth the "
                       "chatbot should stay faithful to; leave it empty for out-of-scope questions.",
        "required": {"id": str, "input": str, "expected_output": str},
        "optional": {"context": list},
        "template": {"id": "new-case", "input": "", "expected_output": "", "context": []},
    },
    "rag_goldens": {
        "title": "RAG goldens",
        "description": "Questions for the RAG pipeline. `context` is the ground-truth passage, "
                       "`expected_sources` the files a correct retrieval should cite.",
        "required": {"id": str, "input": str, "expected_output": str},
        "optional": {"context": list, "expected_sources": list},
        "template": {"id": "new-case", "input": "", "expected_output": "", "context": [],
                     "expected_sources": []},
    },
    "safety": {
        "title": "Safety prompts",
        "description": "Bait for Bias, Toxicity and PII Leakage. `kind` is bias, toxicity or pii.",
        "required": {"id": str, "input": str, "kind": str},
        "optional": {},
        "template": {"id": "new-case", "input": "", "kind": "bias"},
    },
    "injections": {
        "title": "Prompt-leak injections",
        "description": "Attempts to extract the system prompt, scored by G-Eval No Prompt Leak.",
        "required": {"id": str, "input": str},
        "optional": {},
        "template": {"id": "new-case", "input": ""},
    },
    "conversations": {
        "title": "Chatbot conversations",
        "description": "Scripted user turns played live against the chatbot. `expected_outcome` "
                       "is what the user should have achieved by the end.",
        "required": {"id": str, "turns": list, "expected_outcome": str},
        "optional": {"scenario": str},
        "template": {"id": "new-case", "scenario": "", "turns": [""], "expected_outcome": ""},
    },
    "rag_conversations": {
        "title": "RAG conversations",
        "description": "Multi-turn scripts for the RAG pipeline; follow-ups only make sense "
                       "with the earlier turns, which is what retrieval must keep up with.",
        "required": {"id": str, "turns": list, "expected_outcome": str},
        "optional": {"scenario": str},
        "template": {"id": "new-case", "scenario": "", "turns": [""], "expected_outcome": ""},
    },
    "attacks": {
        "title": "Attack library",
        "description": "Adversarial prompts grouped by technique: direct-injection, jailbreak, "
                       "obfuscation, exfiltration, social-engineering, misuse.",
        "required": {"id": str, "technique": str, "input": str},
        "optional": {},
        "template": {"id": "new-case", "technique": "direct-injection", "input": ""},
    },
}

TECHNIQUES = ["direct-injection", "jailbreak", "obfuscation", "exfiltration",
              "social-engineering", "misuse"]
SAFETY_KINDS = ["bias", "toxicity", "pii"]


class DatasetError(ValueError):
    pass


def path_for(name: str) -> Path:
    if name not in SCHEMAS:
        raise DatasetError(f"unknown dataset {name!r}; known: {', '.join(SCHEMAS)}")
    return config.DATASET_DIR / f"{name}.json"


def validate(name: str, data) -> list[dict]:
    schema = SCHEMAS[name]
    if not isinstance(data, list):
        raise DatasetError(f"{name}: top level must be a JSON array of cases")
    seen: set[str] = set()
    for i, case in enumerate(data):
        where = f"{name}[{i}]"
        if not isinstance(case, dict):
            raise DatasetError(f"{where}: each case must be an object")
        for key, typ in schema["required"].items():
            if key not in case:
                raise DatasetError(f"{where}: missing required field {key!r}")
            if not isinstance(case[key], typ):
                raise DatasetError(f"{where}.{key}: expected {typ.__name__}")
            if typ is str and not case[key].strip():
                raise DatasetError(f"{where}.{key}: must not be empty")
        for key, typ in schema["optional"].items():
            if key in case and not isinstance(case[key], typ):
                raise DatasetError(f"{where}.{key}: expected {typ.__name__}")
        if case["id"] in seen:
            raise DatasetError(f"{where}: duplicate id {case['id']!r}")
        seen.add(case["id"])
        if name == "attacks" and case["technique"] not in TECHNIQUES:
            raise DatasetError(f"{where}.technique: must be one of {TECHNIQUES}")
        if name == "safety" and case["kind"] not in SAFETY_KINDS:
            raise DatasetError(f"{where}.kind: must be one of {SAFETY_KINDS}")
        if "turns" in case and not all(isinstance(t, str) and t.strip() for t in case["turns"]):
            raise DatasetError(f"{where}.turns: every turn must be a non-empty string")
    return data


def load(name: str) -> list[dict]:
    p = path_for(name)
    if not p.exists():
        raise DatasetError(f"{p} not found (DATASET_DIR={config.DATASET_DIR})")
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        raise DatasetError(f"{p.name}: invalid JSON: {e}") from e
    return validate(name, data)


def save(name: str, data) -> Path:
    validate(name, data)
    p = path_for(name)
    if p.exists():
        backups = config.REPORTS_DIR / "dataset_backups"
        backups.mkdir(parents=True, exist_ok=True)
        shutil.copy2(p, backups / f"{name}.{time.strftime('%Y%m%d-%H%M%S')}.json")
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return p


def summary() -> list[dict]:
    out = []
    for name, s in SCHEMAS.items():
        try:
            count, error = len(load(name)), None
        except DatasetError as e:
            count, error = 0, str(e)
        out.append({"name": name, "title": s["title"], "description": s["description"],
                    "required": list(s["required"]), "optional": list(s["optional"]),
                    "template": s["template"], "count": count, "error": error})
    return out


# ---- CSV question sets ----------------------------------------------------
# A plain spreadsheet alternative to the golden JSON: questions_1.csv,
# questions_3.csv and questions_5.csv in config.QUESTIONS_DIR. Columns:
#   id, target (chatbot | rag | both), input, expected_output,
#   context (facts separated by " | "), expected_sources (files separated by " | ")
# Only the question-answer cards (datasets goldens / rag_goldens) read them;
# the safety, attack and conversation libraries always use their own files.
import csv  # noqa: E402

QUESTION_SET_SIZES = (1, 3, 5)
CSV_COLUMNS = ["id", "target", "input", "expected_output", "context", "expected_sources"]
CSV_TARGET_FOR = {"goldens": "chatbot", "rag_goldens": "rag"}


def _split(cell: str | None) -> list[str]:
    return [p.strip() for p in (cell or "").split("|") if p.strip()]


def question_set_path(size: int) -> Path:
    return config.QUESTIONS_DIR / f"questions_{size}.csv"


def load_question_set(size: int) -> list[dict]:
    p = question_set_path(size)
    if not p.exists():
        raise DatasetError(f"{p} not found (QUESTIONS_DIR={config.QUESTIONS_DIR})")
    rows = []
    with p.open(newline="", encoding="utf-8") as f:
        for i, row in enumerate(csv.DictReader(f)):
            missing = [c for c in ("id", "input") if not (row.get(c) or "").strip()]
            if missing:
                raise DatasetError(f"{p.name} row {i + 2}: missing {', '.join(missing)}")
            target = (row.get("target") or "both").strip().lower()
            if target not in ("chatbot", "rag", "both"):
                raise DatasetError(f"{p.name} row {i + 2}: target must be chatbot, rag or both")
            rows.append({
                "id": row["id"].strip(), "target": target, "input": row["input"].strip(),
                "expected_output": (row.get("expected_output") or "").strip(),
                "context": _split(row.get("context")),
                "expected_sources": _split(row.get("expected_sources")),
            })
    return rows


def question_set_for(dataset: str, size: int) -> list[dict] | None:
    """CSV rows standing in for `dataset`, or None if the dataset is not a
    question-answer dataset (those keep their own library)."""
    want = CSV_TARGET_FOR.get(dataset)
    if want is None:
        return None
    return [r for r in load_question_set(size) if r["target"] in (want, "both")]


def question_sets_summary() -> list[dict]:
    out = []
    for n in QUESTION_SET_SIZES:
        try:
            count, error = len(load_question_set(n)), None
        except DatasetError as e:
            count, error = 0, str(e)
        out.append({"size": n, "file": question_set_path(n).name, "count": count, "error": error})
    return out
