"""Bake results.json into one self-contained page: dashboard/snapshot/dist/index.html.

    venv/bin/python dashboard/snapshot/build_static.py [results.json]

The page is the live dashboard's own HTML, CSS and JS, with the recorded run
injected as window.SNAPSHOT. app.js sees it, makes no API calls, and swaps
every Run button for a Recorded badge. No key or local URL ships with it.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
STATIC = HERE.parent / "static"


def main() -> None:
    src = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "results.json"
    snap = json.loads(src.read_text(encoding="utf-8"))
    html = (STATIC / "index.html").read_text(encoding="utf-8")
    css = (STATIC / "style.css").read_text(encoding="utf-8")
    js = (STATIC / "app.js").read_text(encoding="utf-8")
    data = json.dumps(snap, ensure_ascii=False).replace("</", "<\\/")

    html = html.replace('<link rel="stylesheet" href="/static/style.css">', f"<style>\n{css}\n</style>")
    html = html.replace('<script src="/static/app.js"></script>',
                        f"<script>window.SNAPSHOT = {data};</script>\n<script>\n{js}\n</script>")
    html = html.replace("<title>DeepEval Dashboard</title>", "<title>DeepEval Dashboard &middot; Recorded Run</title>")
    assert "/static/" not in html, "an asset was not inlined"

    dist = HERE / "dist"
    dist.mkdir(exist_ok=True)
    (dist / "index.html").write_text(html, encoding="utf-8")
    print(f"wrote {dist / 'index.html'} ({len(html) // 1024} KB, {len(snap.get('results', {}))} recorded cards)")


if __name__ == "__main__":
    main()
