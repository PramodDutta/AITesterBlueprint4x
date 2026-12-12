"""The judge: gpt-oss-120b on Groq, wrapped as a DeepEval custom model.

Two problems this file exists to solve:

1. Free-tier Groq rate limits. A metric suite fires judge calls back to back
   and will 429. Every call goes through one lock (so calls are serial) and a
   backoff that honours Groq's retry-after header across the 60s window.
2. Exceptions under other names. DeepEval's own tenacity retry can swallow the
   provider's RateLimitError and re-raise it as RetryError, so detection
   matches on the class name and the message, not only on isinstance.

Any OpenAI-compatible endpoint works: change JUDGE_BASE_URL, JUDGE_MODEL and
JUDGE_API_KEY in .env.
"""
from __future__ import annotations

import asyncio
import re
import threading
import time
from typing import Any

from deepeval.models import DeepEvalBaseLLM
from openai import OpenAI
from pydantic import BaseModel

import config
from llm_providers.usage import record_judge

_CALL_LOCK = threading.Lock()


def is_rate_limit(err: BaseException) -> bool:
    """True for 429s, whatever wrapper they arrive in."""
    for _ in range(5):
        if err is None:
            return False
        text = str(err).lower()
        if type(err).__name__ in ("RateLimitError", "RetryError") or "429" in text or "rate limit" in text:
            return True
        # tenacity's RetryError keeps the real exception on last_attempt.
        last = getattr(err, "last_attempt", None)
        err = last.exception() if last is not None else err.__cause__
    return False


def _retry_after(err: BaseException, attempt: int) -> float:
    resp = getattr(err, "response", None)
    headers = getattr(resp, "headers", None) or {}
    for key in ("retry-after", "x-ratelimit-reset-tokens"):
        val = headers.get(key)
        if not val:
            continue
        m = re.match(r"(?:(\d+)m)?([\d.]+)s?$", str(val))
        if m:
            return float(m.group(1) or 0) * 60 + float(m.group(2)) + 0.5
    # No header: walk across the 60s token window.
    return min(5 * 2 ** attempt, 60)


def _is_json_failure(err: BaseException) -> bool:
    """A 400 caused by structured output: Groq's json_validate_failed, or a
    judge that does not support json_schema at all."""
    if getattr(err, "status_code", None) != 400:
        return False
    text = str(err).lower()
    return any(s in text for s in ("json_validate_failed", "failed to validate json",
                                   "json_schema", "response_format"))


def _failed_generation(err: BaseException) -> str:
    """The text Groq rejected, from the error body (field failed_generation)."""
    body = getattr(err, "body", None)
    if isinstance(body, dict):
        inner = body.get("error", body)
        if isinstance(inner, dict):
            return str(inner.get("failed_generation") or "")
    return ""


def _fits(schema: type[BaseModel], text: str) -> bool:
    try:
        schema.model_validate_json(_extract_json(text))
        return True
    except Exception:  # noqa: BLE001
        return False


def _extract_json(text: str) -> str:
    text = text.strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\s*|\s*```$", "", text)
    start, end = text.find("{"), text.rfind("}")
    return text[start:end + 1] if start != -1 and end > start else text


class GroqJudge(DeepEvalBaseLLM):
    def __init__(self, model: str | None = None):
        self.model_name = model or config.JUDGE_MODEL
        if not config.JUDGE_API_KEY:
            raise RuntimeError("No judge key: set GROQ_API_KEY or JUDGE_API_KEY in framework/.env")
        super().__init__(self.model_name)

    # ---- DeepEvalBaseLLM contract ---------------------------------------
    def load_model(self) -> OpenAI:
        # max_retries=0: the backoff below is the only retry layer, so the
        # waits are visible and bounded.
        return OpenAI(api_key=config.JUDGE_API_KEY, base_url=config.JUDGE_BASE_URL,
                      max_retries=0, timeout=120)

    def get_model_name(self) -> str:
        return self.model_name

    def generate(self, prompt: str, schema: type[BaseModel] | None = None, **_: Any):
        text = self.complete(prompt, schema=schema)
        if schema is None:
            return text
        try:
            return schema.model_validate_json(_extract_json(text))
        except Exception:
            # Hand the raw text back; DeepEval's trimAndLoadJson gets a try.
            return text

    async def a_generate(self, prompt: str, schema: type[BaseModel] | None = None, **kw: Any):
        return await asyncio.to_thread(self.generate, prompt, schema, **kw)

    # ---- the actual HTTP call -------------------------------------------
    def complete(self, prompt: str, schema: type[BaseModel] | None = None,
                 max_tokens: int | None = None) -> str:
        kwargs: dict[str, Any] = {
            "model": self.model_name,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0,
        }
        if max_tokens:
            kwargs["max_tokens"] = max_tokens
        if config.JUDGE_REASONING_EFFORT:
            kwargs["reasoning_effort"] = config.JUDGE_REASONING_EFFORT
        if schema is not None:
            kwargs["response_format"] = {
                "type": "json_schema",
                "json_schema": {"name": schema.__name__, "schema": schema.model_json_schema()},
            }

        deadline = time.monotonic() + config.JUDGE_MAX_WAIT_S
        attempt = 0
        with _CALL_LOCK:
            while True:
                try:
                    resp = self.model.chat.completions.create(**kwargs)
                    break
                except Exception as err:  # noqa: BLE001 - classified below
                    if _is_json_failure(err) and "response_format" in kwargs:
                        # Groq checks the output against the schema and answers
                        # 400 json_validate_failed when the judge drifts from it.
                        # The rejected text often parses fine, so try it first.
                        salvaged = _failed_generation(err)
                        if salvaged and schema is not None and _fits(schema, salvaged):
                            return salvaged
                        # Then loosen the constraint one step at a time:
                        # json_schema -> json_object -> no response_format.
                        if kwargs["response_format"].get("type") == "json_schema":
                            kwargs["response_format"] = {"type": "json_object"}
                        else:
                            kwargs.pop("response_format")
                        continue
                    if not is_rate_limit(err):
                        raise
                    wait = _retry_after(err, attempt)
                    if time.monotonic() + wait > deadline:
                        raise
                    attempt += 1
                    time.sleep(wait)

        usage = resp.usage
        if usage:
            record_judge(usage.prompt_tokens or 0, usage.completion_tokens or 0)
        return resp.choices[0].message.content or ""

    def ping(self) -> str:
        """One tiny call for the smoke test."""
        return self.complete('Reply with the JSON {"ok": true}', max_tokens=200)


_JUDGE: GroqJudge | None = None


def get_judge() -> GroqJudge:
    global _JUDGE
    if _JUDGE is None:
        _JUDGE = GroqJudge()
    return _JUDGE


def describe() -> dict:
    return {"provider": config.JUDGE_PROVIDER, "model": config.JUDGE_MODEL,
            "configured": bool(config.JUDGE_API_KEY)}


__all__ = ["GroqJudge", "get_judge", "is_rate_limit", "describe"]
