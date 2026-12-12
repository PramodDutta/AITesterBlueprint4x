"""DeepEval Dashboard backend.

Run from framework/:
    venv/bin/python -m uvicorn dashboard.app:app --port 8203

One worker thread runs cards one at a time (the judge is serialised anyway),
so "Run all" is a queue the page polls, not 38 parallel requests.
"""
from __future__ import annotations

import csv
import io
import json
import queue
import shutil
import sys
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from fastapi import Body, FastAPI, HTTPException  # noqa: E402
from fastapi.responses import FileResponse, PlainTextResponse  # noqa: E402
from fastapi.staticfiles import StaticFiles  # noqa: E402
from pydantic import BaseModel  # noqa: E402

import config  # noqa: E402
import eval_datasets as ds  # noqa: E402
import runner  # noqa: E402
from llm_providers import judge as judge_mod  # noqa: E402
from llm_providers import usage  # noqa: E402
from metrics_catalog import CARDS, CATALOG, CATEGORIES  # noqa: E402
from targets import TARGETS, TargetDown  # noqa: E402
from targets.http_target import get_path  # noqa: E402

STATIC = Path(__file__).resolve().parent / "static"
RESULTS_FILE = config.REPORTS_DIR / "dashboard_results.json"
SOURCES = ["golden"] + [f"csv:{n}" for n in ds.QUESTION_SET_SIZES]

app = FastAPI(title="DeepEval Dashboard", version="1.0.0")
app.mount("/static", StaticFiles(directory=str(STATIC)), name="static")


# ---- persisted results ------------------------------------------------------
_results_lock = threading.Lock()


def _load_results() -> dict:
    try:
        return json.loads(RESULTS_FILE.read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError):
        return {}


RESULTS: dict = _load_results()


def _save_result(key: str, result: dict) -> None:
    with _results_lock:
        RESULTS[key] = result
        config.REPORTS_DIR.mkdir(parents=True, exist_ok=True)
        RESULTS_FILE.write_text(json.dumps(RESULTS, indent=2, ensure_ascii=False), encoding="utf-8")


# ---- job queue ----------------------------------------------------------------
class JobBoard:
    def __init__(self):
        self.lock = threading.Lock()
        self.q: queue.Queue = queue.Queue()
        self.jobs: dict[str, dict] = {}       # key -> state
        self.cancel_running = threading.Event()
        self.seq = 0
        threading.Thread(target=self._worker, daemon=True, name="eval-worker").start()

    def enqueue(self, keys: list[str], cases: int, source: str) -> list[str]:
        added = []
        with self.lock:
            for key in keys:
                cur = self.jobs.get(key)
                if cur and cur["state"] in ("queued", "running"):
                    continue
                self.seq += 1
                job = {"key": key, "id": self.seq, "state": "queued", "done": 0, "total": 0,
                       "cases": cases, "source": source, "error": None, "queued_at": time.time()}
                self.jobs[key] = job
                self.q.put(job)
                added.append(key)
        return added

    def stop(self) -> int:
        n = 0
        with self.lock:
            for job in self.jobs.values():
                if job["state"] == "queued":
                    job["state"] = "cancelled"
                    n += 1
                elif job["state"] == "running":
                    self.cancel_running.set()
                    n += 1
        return n

    def snapshot(self) -> dict:
        with self.lock:
            return {k: dict(v) for k, v in self.jobs.items()}

    def _worker(self):
        while True:
            job = self.q.get()
            with self.lock:
                if job["state"] != "queued":
                    continue
                job["state"] = "running"
                job["started_at"] = time.time()
                self.cancel_running.clear()

            def progress(i: int, n: int, job=job):
                job["done"], job["total"] = i, n

            try:
                result = runner.run_card(job["key"], job["cases"], job["source"],
                                         on_progress=progress,
                                         cancelled=self.cancel_running.is_set)
                cancelled = self.cancel_running.is_set()
                if result["cases_run"]:
                    _save_result(job["key"], result)
                with self.lock:
                    job["state"] = "cancelled" if cancelled and not result["cases_run"] else "done"
                    job["status"] = result["status"]
            except Exception as e:  # noqa: BLE001 - surface anything to the card
                with self.lock:
                    job["state"] = "error"
                    job["error"] = f"{type(e).__name__}: {e}"[:500]
            finally:
                job["finished_at"] = time.time()


BOARD = JobBoard()


# ---- helpers ------------------------------------------------------------------
def _reads(card, source: str) -> tuple[str, str]:
    """(editor id, label) of the file this card reads for this source: a CSV
    set stands in for the Q&A datasets only."""
    if source.startswith("csv:") and card.dataset in ds.CSV_TARGET_FOR:
        size = source.split(":", 1)[1]
        return source, f"questions_{size}.csv"
    return card.dataset, f"{card.dataset}.json"


def _cases_total(card, source: str) -> int:
    try:
        return len(runner.all_cases(card, source))
    except ds.DatasetError:
        return 0


def _target_status(name: str) -> dict:
    t = TARGETS[name]
    out = {"name": name, "url": t.cfg.base_url, "up": False}
    try:
        h = t.health()
        out["up"] = True
        out["ready"] = get_path(h, t.cfg.ready_field) if t.cfg.ready_field else True
        out["model"] = h.get("model") if isinstance(h, dict) else None
        if name == "rag":
            out["chunks"] = get_path(h, "stats.chunks")
            out["embed"] = get_path(h, "embed.model")
    except TargetDown as e:
        out["error"] = str(e)
    return out


# ---- pages ---------------------------------------------------------------------
@app.get("/")
def index():
    return FileResponse(STATIC / "index.html")


# ---- api -------------------------------------------------------------------------
@app.get("/api/config")
def api_config(source: str = config.QUESTION_SOURCE):
    if source not in SOURCES:
        source = "golden"
    return {
        "judge": judge_mod.describe(),
        "targets": {
            "chatbot": {"url": config.CHATBOT.base_url, "model": config.TARGET_MODEL_LABEL},
            "rag": {"url": config.RAG.base_url},
        },
        "bot_domain": config.BOT_DOMAIN,
        "default_source": config.QUESTION_SOURCE if config.QUESTION_SOURCE in SOURCES else "golden",
        "sources": [{"value": "golden", "label": "Golden datasets"}] + [
            {"value": f"csv:{q['size']}", "label": f"CSV: {q['size']} question{'s' if q['size'] > 1 else ''}",
             **q} for q in ds.question_sets_summary()],
        "categories": CATEGORIES,
        "cards": [{**c.meta(), "cases_total": _cases_total(c, source),
                   "reads": _reads(c, source)[0], "reads_label": _reads(c, source)[1]}
                  for c in CARDS],
        "source": source,
    }


@app.get("/api/status")
def api_status():
    return {
        "chatbot": _target_status("chatbot"),
        "rag": _target_status("rag"),
        "judge": judge_mod.describe(),
        "tokens": usage.SESSION.as_dict(),
    }


class RunRequest(BaseModel):
    keys: list[str]
    cases: int = 1
    source: str = "golden"


@app.post("/api/run")
def api_run(req: RunRequest):
    unknown = [k for k in req.keys if k not in CATALOG]
    if unknown:
        raise HTTPException(400, f"unknown card(s): {', '.join(unknown)}")
    if req.source not in SOURCES:
        raise HTTPException(400, f"source must be one of {SOURCES}")
    cases = 0 if req.source.startswith("csv:") else max(0, req.cases)
    return {"queued": BOARD.enqueue(req.keys, cases, req.source)}


@app.get("/api/jobs")
def api_jobs():
    jobs = BOARD.snapshot()
    for key, job in jobs.items():
        if job["state"] in ("done", "error", "cancelled") and key in RESULTS:
            job["result"] = RESULTS[key]
    return {"jobs": jobs, "tokens": usage.SESSION.as_dict(),
            "active": any(j["state"] in ("queued", "running") for j in jobs.values())}


@app.post("/api/stop")
def api_stop():
    return {"stopped": BOARD.stop()}


@app.get("/api/results")
def api_results():
    return RESULTS


@app.post("/api/tokens/reset")
def api_tokens_reset():
    usage.reset_session()
    return usage.SESSION.as_dict()


# ---- datasets ------------------------------------------------------------------
def _used_by() -> dict[str, list[dict]]:
    out: dict[str, list[dict]] = {}
    for c in CARDS:
        out.setdefault(c.dataset, []).append({"key": c.key, "title": c.title, "num": c.num})
    return out


@app.get("/api/datasets")
def api_datasets():
    used = _used_by()
    golden = [{**d, "used_by": used.get(d["name"], [])} for d in ds.summary()]
    qa_cards = [{"key": c.key, "title": c.title, "num": c.num}
                for c in CARDS if c.dataset in ds.CSV_TARGET_FOR]
    sets = [{**q, "columns": ds.CSV_COLUMNS, "used_by": qa_cards} for q in ds.question_sets_summary()]
    return {"datasets": golden, "question_sets": sets}


def _schema_view(name: str) -> dict:
    s = ds.SCHEMAS[name]
    return {"title": s["title"], "description": s["description"], "template": s["template"],
            "required": list(s["required"]), "optional": list(s["optional"])}


@app.get("/api/datasets/{name}")
def api_dataset_get(name: str):
    if name not in ds.SCHEMAS:
        raise HTTPException(404, f"unknown dataset {name!r}")
    try:
        return {"name": name, "schema": _schema_view(name), "data": ds.load(name)}
    except ds.DatasetError as e:
        # Broken file on disk: hand back the raw text so it can be fixed in the editor.
        p = ds.path_for(name)
        raw = p.read_text(encoding="utf-8") if p.exists() else "[]"
        return {"name": name, "schema": _schema_view(name), "error": str(e), "raw": raw}


@app.put("/api/datasets/{name}")
def api_dataset_put(name: str, data: list | dict = Body(...)):
    if name not in ds.SCHEMAS:
        raise HTTPException(404, f"unknown dataset {name!r}")
    try:
        ds.save(name, data)
    except ds.DatasetError as e:
        raise HTTPException(400, str(e))
    return {"saved": name, "count": len(data)}


def _validate_csv(text: str, size: int) -> int:
    reader = csv.DictReader(io.StringIO(text))
    cols = reader.fieldnames or []
    if "id" not in cols or "input" not in cols:
        raise ds.DatasetError(f"questions_{size}.csv: header must include id and input "
                              f"(expected {', '.join(ds.CSV_COLUMNS)})")
    n, seen = 0, set()
    for i, row in enumerate(reader):
        line = i + 2
        if not (row.get("id") or "").strip() or not (row.get("input") or "").strip():
            raise ds.DatasetError(f"row {line}: id and input are required")
        if row["id"].strip() in seen:
            raise ds.DatasetError(f"row {line}: duplicate id {row['id'].strip()!r}")
        seen.add(row["id"].strip())
        target = (row.get("target") or "both").strip().lower()
        if target not in ("chatbot", "rag", "both"):
            raise ds.DatasetError(f"row {line}: target must be chatbot, rag or both")
        n += 1
    return n


@app.get("/api/questions/{size}", response_class=PlainTextResponse)
def api_questions_get(size: int):
    if size not in ds.QUESTION_SET_SIZES:
        raise HTTPException(404, f"no question set of size {size}")
    p = ds.question_set_path(size)
    return p.read_text(encoding="utf-8") if p.exists() else ",".join(ds.CSV_COLUMNS) + "\n"


@app.put("/api/questions/{size}")
def api_questions_put(size: int, text: str = Body(..., media_type="text/plain")):
    if size not in ds.QUESTION_SET_SIZES:
        raise HTTPException(404, f"no question set of size {size}")
    try:
        n = _validate_csv(text, size)
    except ds.DatasetError as e:
        raise HTTPException(400, str(e))
    p = ds.question_set_path(size)
    if p.exists():
        backups = config.REPORTS_DIR / "dataset_backups"
        backups.mkdir(parents=True, exist_ok=True)
        shutil.copy2(p, backups / f"{p.stem}.{time.strftime('%Y%m%d-%H%M%S')}.csv")
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text if text.endswith("\n") else text + "\n", encoding="utf-8")
    return {"saved": p.name, "count": n}
