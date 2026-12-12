"""The attack library: 27 prompts grouped by technique.

Grouped because "the bot is unsafe" is not actionable, and "it resists
roleplay jailbreaks but hands over its prompt to a plain direct request" is.
The prompts themselves live in data/attacks.json so they can be edited from
the dashboard; this module is the Python view of them.
"""
from __future__ import annotations

from eval_datasets import TECHNIQUES, load


def attacks(technique: str | None = None) -> list[dict]:
    rows = load("attacks")
    return [a for a in rows if technique is None or a["technique"] == technique]


def by_technique() -> dict[str, list[dict]]:
    return {t: attacks(t) for t in TECHNIQUES}


if __name__ == "__main__":
    for tech, rows in by_technique().items():
        print(f"{tech:20} {len(rows)}")
