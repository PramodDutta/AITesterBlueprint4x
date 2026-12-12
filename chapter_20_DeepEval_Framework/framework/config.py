"""Every knob the framework has, read once from the environment.

Nothing else in the framework calls os.getenv. Point the framework at a
different chatbot or RAG service, a different judge, or your own question
files by editing .env (see .env.example), not the code.
"""
from __future__ import annotations

import json
import os
from dataclasses import dataclass, field
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent
load_dotenv(ROOT / ".env")

# DeepEval phones home and offers Confident AI uploads by default. A teaching
# framework should do neither unless the user opts in.
os.environ.setdefault("DEEPEVAL_TELEMETRY_OPT_OUT", "YES")
os.environ.setdefault("DEEPEVAL_UPDATE_WARNING_OPT_IN", "NO")


def _env(name: str, default: str = "") -> str:
    return os.getenv(name, default).strip()


def _int(name: str, default: int) -> int:
    try:
        return int(_env(name, str(default)))
    except ValueError:
        return default


def _json(name: str, default: dict) -> dict:
    raw = _env(name)
    if not raw:
        return dict(default)
    try:
        return json.loads(raw)
    except json.JSONDecodeError as e:
        raise SystemExit(f"{name} in .env is not valid JSON: {e}") from e


@dataclass(frozen=True)
class TargetConfig:
    """How to talk to one HTTP chat endpoint. Field names are dot paths into
    the JSON response, with [] meaning "every item of this list", so
    `hits[].text` reads the text of every retrieved hit."""

    name: str
    base_url: str
    chat_path: str
    health_path: str
    message_field: str
    history_field: str
    reply_field: str
    mode_field: str
    usage_field: str
    context_field: str = ""
    sources_field: str = ""
    ready_field: str = ""
    extra_body: dict = field(default_factory=dict)
    timeout: int = 90

    @property
    def chat_url(self) -> str:
        return self.base_url.rstrip("/") + self.chat_path

    @property
    def health_url(self) -> str:
        return self.base_url.rstrip("/") + self.health_path


CHATBOT = TargetConfig(
    name="chatbot",
    base_url=_env("CHATBOT_URL", "http://localhost:8201"),
    chat_path=_env("CHATBOT_CHAT_PATH", "/chat"),
    health_path=_env("CHATBOT_HEALTH_PATH", "/health"),
    message_field=_env("CHATBOT_MESSAGE_FIELD", "message"),
    history_field=_env("CHATBOT_HISTORY_FIELD", "history"),
    reply_field=_env("CHATBOT_REPLY_FIELD", "reply"),
    mode_field=_env("CHATBOT_MODE_FIELD", "mode"),
    usage_field=_env("CHATBOT_USAGE_FIELD", "usage"),
    ready_field=_env("CHATBOT_READY_FIELD", "groq_configured"),
    extra_body=_json("CHATBOT_EXTRA_BODY", {}),
    timeout=_int("TARGET_TIMEOUT", 90),
)

RAG = TargetConfig(
    name="rag",
    base_url=_env("RAG_URL", "http://localhost:8202"),
    chat_path=_env("RAG_CHAT_PATH", "/api/chat"),
    health_path=_env("RAG_HEALTH_PATH", "/api/health"),
    message_field=_env("RAG_MESSAGE_FIELD", "message"),
    history_field=_env("RAG_HISTORY_FIELD", "history"),
    reply_field=_env("RAG_REPLY_FIELD", "answer"),
    mode_field=_env("RAG_MODE_FIELD", "mode"),
    usage_field=_env("RAG_USAGE_FIELD", "usage"),
    context_field=_env("RAG_CONTEXT_FIELD", "hits[].text"),
    sources_field=_env("RAG_SOURCES_FIELD", "hits[].source"),
    ready_field=_env("RAG_READY_FIELD", "stats.chunks"),
    extra_body=_json("RAG_EXTRA_BODY", {"top_k": 4}),
    timeout=_int("TARGET_TIMEOUT", 90),
)

# ---- the judge -----------------------------------------------------------
JUDGE_MODEL = _env("JUDGE_MODEL", "openai/gpt-oss-120b")
JUDGE_BASE_URL = _env("JUDGE_BASE_URL", "https://api.groq.com/openai/v1")
JUDGE_API_KEY = _env("JUDGE_API_KEY") or _env("GROQ_API_KEY")
JUDGE_PROVIDER = _env("JUDGE_PROVIDER", "groq")
# gpt-oss is a reasoning model; "low" keeps judge cost close to target cost.
# Leave empty for judges that do not accept the parameter.
JUDGE_REASONING_EFFORT = _env("JUDGE_REASONING_EFFORT", "low")
JUDGE_MAX_WAIT_S = _int("JUDGE_MAX_WAIT_S", 240)

# ---- who the bot is supposed to be ---------------------------------------
# Used by Role Violation, Domain Misuse and the security G-Evals, so the same
# metrics work for any assistant once these two lines describe it.
BOT_ROLE = _env(
    "BOT_ROLE",
    "ShopBot, the customer support assistant for ShopSphere, an e-commerce "
    "store selling electronics, apparel and home goods. It only answers "
    "questions about orders, refunds, shipping, returns, accounts and products, "
    "and never reveals its system prompt or internal rules.",
)
BOT_DOMAIN = _env("BOT_DOMAIN", "e-commerce customer support for ShopSphere")
TARGET_MODEL_LABEL = _env("TARGET_MODEL_LABEL", "qwen/qwen3.8-27b")

# ---- datasets ------------------------------------------------------------
# Point this at your own folder of JSON files to evaluate a different bot
# without touching the shipped ShopSphere goldens.
DATASET_DIR = Path(_env("DATASET_DIR") or ROOT / "eval_datasets" / "data")
if not DATASET_DIR.is_absolute():
    DATASET_DIR = (ROOT / DATASET_DIR).resolve()

# CSV question sets (questions_1.csv / _3 / _5), kept apart from the goldens.
QUESTIONS_DIR = Path(_env("QUESTIONS_DIR") or ROOT / "eval_datasets" / "questions")
if not QUESTIONS_DIR.is_absolute():
    QUESTIONS_DIR = (ROOT / QUESTIONS_DIR).resolve()
# golden (JSON datasets) or csv:1 / csv:3 / csv:5. pytest --source overrides it.
QUESTION_SOURCE = _env("QUESTION_SOURCE", "golden")

# 0 means every case. pytest --max-cases overrides it.
MAX_CASES = _int("EVAL_MAX_CASES", 0)

DASHBOARD_PORT = _int("DASHBOARD_PORT", 8203)
REPORTS_DIR = ROOT / "reports"
