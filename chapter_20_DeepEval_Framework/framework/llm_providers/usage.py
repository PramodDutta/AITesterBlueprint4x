"""Token accounting: what the app under test spent vs what the judge spent.

A Meter is a running tally. There is always a session meter (the dashboard
header) and, while a card or test runs, a scoped meter for just that run.
The scoped meter lives in a ContextVar so concurrent dashboard requests
cannot bill each other.
"""
from __future__ import annotations

import threading
from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import asdict, dataclass


@dataclass
class Meter:
    target_tokens: int = 0
    judge_tokens: int = 0
    target_calls: int = 0
    judge_calls: int = 0

    @property
    def total(self) -> int:
        return self.target_tokens + self.judge_tokens

    @property
    def calls(self) -> int:
        return self.target_calls + self.judge_calls

    def as_dict(self) -> dict:
        return {**asdict(self), "total": self.total, "calls": self.calls}

    def line(self) -> str:
        return (f"{self.total:,} tokens · target {self.target_tokens:,} · "
                f"judge {self.judge_tokens:,} · {self.calls} calls")


_lock = threading.Lock()
SESSION = Meter()
_current: ContextVar[Meter | None] = ContextVar("eval_meter", default=None)


def _add(kind: str, tokens: int) -> None:
    with _lock:
        for m in (SESSION, _current.get()):
            if m is None:
                continue
            if kind == "target":
                m.target_tokens += tokens
                m.target_calls += 1
            else:
                m.judge_tokens += tokens
                m.judge_calls += 1


def record_target(usage: dict | None) -> None:
    usage = usage or {}
    _add("target", int(usage.get("prompt_tokens", 0)) + int(usage.get("completion_tokens", 0)))


def record_judge(prompt_tokens: int, completion_tokens: int) -> None:
    _add("judge", int(prompt_tokens) + int(completion_tokens))


@contextmanager
def metering():
    """with metering() as m: ... -> m holds only what ran inside the block."""
    m = Meter()
    token = _current.set(m)
    try:
        yield m
    finally:
        _current.reset(token)


def reset_session() -> None:
    with _lock:
        SESSION.target_tokens = SESSION.judge_tokens = 0
        SESSION.target_calls = SESSION.judge_calls = 0
