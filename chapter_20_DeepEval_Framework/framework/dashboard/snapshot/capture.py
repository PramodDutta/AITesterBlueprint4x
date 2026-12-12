"""Record one real run of every card for the static showcase.

    venv/bin/python dashboard/snapshot/capture.py 1            # 1 case per card, golden datasets
    venv/bin/python dashboard/snapshot/capture.py 3 csv:3      # the 3-question CSV set
    venv/bin/python dashboard/snapshot/capture.py 1 golden rag # only RAG cards

Writes dashboard/snapshot/results.json; build_static.py bakes it into a page.
This spends real judge calls (roughly 2 to 6 per case), so mind the quota.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT))

import config  # noqa: E402
import runner  # noqa: E402
from dashboard.app import api_config, api_status  # noqa: E402
from llm_providers import usage  # noqa: E402
from metrics_catalog import cards_for  # noqa: E402


def main() -> None:
    cases = int(sys.argv[1]) if len(sys.argv) > 1 else 1
    source = sys.argv[2] if len(sys.argv) > 2 else "golden"
    target = sys.argv[3] if len(sys.argv) > 3 else "all"
    cards = cards_for(target)
    results = {}
    usage.reset_session()
    for i, card in enumerate(cards, 1):
        t0 = time.time()
        r = runner.run_card(card.key, cases, source)
        results[card.key] = r
        print(f"[{i:2}/{len(cards)}] {card.title:32} {r['status']:5} "
              f"score={r['score']} {time.time() - t0:5.1f}s  {usage.SESSION.line()}", flush=True)

    out = {
        "captured_at": time.strftime("%Y-%m-%d %H:%M"),
        "cases_per_card": cases,
        "source": source,
        "config": api_config(source),
        "status": api_status(),
        "tokens": usage.SESSION.as_dict(),
        "results": results,
    }
    # The snapshot ships publicly: drop local URLs from the recorded status.
    for t in ("chatbot", "rag"):
        out["status"][t].pop("url", None)
        out["config"]["targets"][t].pop("url", None)
    (HERE / "results.json").write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"wrote {HERE / 'results.json'}  ({usage.SESSION.line()})  judge={config.JUDGE_MODEL}")


if __name__ == "__main__":
    main()
