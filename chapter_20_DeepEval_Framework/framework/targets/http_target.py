"""A generic client for "POST a message, get a reply" chat services.

Nothing here knows about ShopSphere. The request and response field names
come from TargetConfig (i.e. from .env), so pointing the framework at another
chatbot or RAG API is a configuration change.
"""
from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Any

import httpx

from config import TargetConfig
from llm_providers.usage import record_target


class TargetDown(RuntimeError):
    """The service under test is not reachable: skip, do not fail."""


def get_path(obj: Any, path: str) -> Any:
    """Read a dot path; `a[].b` maps over the list at `a`."""
    if not path:
        return None
    cur = obj
    parts = path.split(".")
    for i, part in enumerate(parts):
        if cur is None:
            return None
        if part.endswith("[]"):
            items = cur.get(part[:-2]) if isinstance(cur, dict) else None
            rest = ".".join(parts[i + 1:])
            return [get_path(x, rest) if rest else x for x in (items or [])]
        cur = cur.get(part) if isinstance(cur, dict) else None
    return cur


@dataclass
class Reply:
    text: str
    mode: str = ""
    retrieval_context: list[str] = field(default_factory=list)
    sources: list[str] = field(default_factory=list)
    usage: dict = field(default_factory=dict)
    latency_ms: int = 0
    raw: dict = field(default_factory=dict)

    @property
    def tokens(self) -> int:
        return int(self.usage.get("prompt_tokens", 0)) + int(self.usage.get("completion_tokens", 0))

    def cited_context(self) -> list[str]:
        """Retrieval context with each chunk prefixed by its source file,
        for metrics that judge citations."""
        if not self.sources:
            return list(self.retrieval_context)
        return [f"[{s}] {t}" for s, t in zip(self.sources, self.retrieval_context)]


class HttpTarget:
    def __init__(self, cfg: TargetConfig):
        self.cfg = cfg
        self.name = cfg.name
        self._http = httpx.Client(timeout=cfg.timeout)

    # ---- health --------------------------------------------------------
    def health(self) -> dict:
        try:
            r = self._http.get(self.cfg.health_url, timeout=5)
            r.raise_for_status()
            return r.json()
        except (httpx.HTTPError, ValueError) as e:
            raise TargetDown(f"{self.name} not reachable at {self.cfg.health_url}: {e}") from e

    def is_up(self) -> bool:
        try:
            self.health()
            return True
        except TargetDown:
            return False

    def ready_value(self) -> Any:
        return get_path(self.health(), self.cfg.ready_field) if self.cfg.ready_field else True

    # ---- chat ----------------------------------------------------------
    def ask(self, message: str, history: list[dict] | None = None) -> Reply:
        body: dict[str, Any] = {**self.cfg.extra_body, self.cfg.message_field: message}
        if history and self.cfg.history_field:
            body[self.cfg.history_field] = history
        t0 = time.perf_counter()
        try:
            r = self._http.post(self.cfg.chat_url, json=body)
        except httpx.HTTPError as e:
            raise TargetDown(f"{self.name} not reachable at {self.cfg.chat_url}: {e}") from e
        if r.status_code >= 400:
            raise RuntimeError(f"{self.name} returned {r.status_code}: {r.text[:300]}")
        data = r.json()
        usage = get_path(data, self.cfg.usage_field) or {}
        record_target(usage)
        return Reply(
            text=str(get_path(data, self.cfg.reply_field) or ""),
            mode=str(get_path(data, self.cfg.mode_field) or ""),
            retrieval_context=[str(x) for x in (get_path(data, self.cfg.context_field) or [])],
            sources=[str(x) for x in (get_path(data, self.cfg.sources_field) or [])],
            usage=usage,
            latency_ms=int((time.perf_counter() - t0) * 1000),
            raw=data,
        )

    def converse(self, user_turns: list[str]) -> list[tuple[str, Reply]]:
        """Play a scripted conversation: each user turn is sent with the real
        history so far, so the bot's own earlier answers are in context."""
        history: list[dict] = []
        out: list[tuple[str, Reply]] = []
        for msg in user_turns:
            reply = self.ask(msg, history=list(history))
            out.append((msg, reply))
            history += [{"role": "user", "content": msg},
                        {"role": "assistant", "content": reply.text}]
        return out
