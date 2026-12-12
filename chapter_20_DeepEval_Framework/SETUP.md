# Setup: chatbot, RAG Explorer and the DeepEval framework

Three parts, set up in this order: the two systems under test first, then the
framework that grades them. Every command runs from the
`chapter_20_DeepEval_Framework/` folder unless a step says otherwise.

| Part | Folder | Port |
|---|---|---|
| Subsystem A: ShopSphere chatbot (backend + React UI) | `01_Chatbot_Shopeasy_chatbot/01_chatbot` | 8201 (UI 5173) |
| Subsystem B: RAG Explorer | `02_RAG_Explorer/02_rag_explorer` | 8202 |
| Ollama (embeddings for the RAG Explorer) | | 11434 |
| DeepEval framework + dashboard | `framework` | 8203 |

![What you are setting up](assets/diagrams/03_deepeval_framework_architecture.webp)

## 0. Prerequisites

| Tool | Why | Check |
|---|---|---|
| Python 3.12 | all three Python apps | `python3 --version` |
| [uv](https://docs.astral.sh/uv/) | creates the virtualenvs | `uv --version` |
| Node.js 18+ | the chatbot's React UI | `node --version` |
| [Ollama](https://ollama.com) | local embeddings for RAG | `ollama --version` |
| A Groq API key | the model under test and the judge | [console.groq.com/keys](https://console.groq.com/keys) |

A free Groq key is enough. Its daily limits matter for evaluation (see
[step 3](#run-the-tests)).

## 1. The chatbot (Subsystem A)

```bash
cd 01_Chatbot_Shopeasy_chatbot/01_chatbot

# keys: copy the sample, then put your real GROQ_API_KEY in .env
cp .env.sample .env

# backend
uv venv backend/venv --python 3.12
uv pip install --python backend/venv/bin/python -r backend/requirements.txt

# frontend
cd frontend && npm install && cd ..
```

Run it in two terminals:

```bash
# terminal 1: backend on 8201 (run from 01_chatbot/)
backend/venv/bin/python -m uvicorn app:app --app-dir backend --port 8201 --env-file .env

# terminal 2: React UI on 5173
cd frontend && npm run dev
```

Check it:

```bash
curl localhost:8201/health
# {"status":"ok","model":"qwen/qwen3.8-27b","groq_configured":true}

curl -s -X POST localhost:8201/chat -H 'Content-Type: application/json' \
  -d '{"message":"How long does express shipping take?"}'
# "mode":"live" and a "usage" object must both be present
```

Then open <http://localhost:5173> and try a suggestion chip:

![The chatbot UI after two questions](assets/screenshots/01_chatbot_ui.webp)

> The app does not load `.env` on its own. Always start it with
> `--env-file .env`. Without it the bot answers in mock mode, and the
> framework skips every chatbot test.

## 2. The RAG Explorer (Subsystem B)

```bash
# embeddings run locally through Ollama
ollama serve &                      # skip if the Ollama app is already running
ollama pull nomic-embed-text

cd 02_RAG_Explorer/02_rag_explorer
cp .env.sample .env                 # put your real GROQ_API_KEY in .env
uv venv venv --python 3.12
uv pip install --python venv/bin/python -r requirements.txt

venv/bin/python -m uvicorn app:app --port 8202 --env-file .env
```

**Seed the vector store once.** The `chroma_db/` folder is generated and not
committed, so a fresh clone starts empty:

```bash
curl -X POST "localhost:8202/api/ingest/seed?reset=true"
# {"added":21,"documents":5,...}
```

Check it:

```bash
curl localhost:8202/api/health          # "chunks": 21
curl -s -X POST localhost:8202/api/chat -H 'Content-Type: application/json' \
  -d '{"message":"What does overnight shipping cost?"}'
# an answer citing [shipping_policy.md], plus "hits" with source and text
```

Open <http://localhost:8202>. The Ingest, Search and Chat pages show every
stage of the pipeline:

![RAG Explorer pipeline status with 21 chunks](assets/screenshots/02_rag_dashboard.webp)

![RAG chat with the retrieved chunks under the answer](assets/screenshots/04_rag_chat.webp)

 Files you upload on the Ingest page land in
`data/uploads/`, which is gitignored: keep personal documents out of the
repo.

## 3. The DeepEval framework

```bash
cd framework
uv venv venv --python 3.12
uv pip install --python venv/bin/python -r requirements.txt
cp .env.example .env                # put your GROQ_API_KEY in .env
```

The defaults in `.env.example` already point at ports 8201 and 8202, so the
only required value is the key. The judge model (`openai/gpt-oss-120b`), the
target URLs and field names, the bot description, and where questions come
from are all set in that file.

### Smoke test first

```bash
venv/bin/python -m pytest -m smoke
# 14 passed: datasets valid, chatbot live, RAG store populated, judge answers
```

A red smoke test means the wiring is broken, not the bot. Fix it before
running any metric.

### The dashboard

```bash
venv/bin/python -m uvicorn dashboard.app:app --port 8203 --env-file .env
```

Open <http://localhost:8203>. Pick a **Target** (Chatbot or RAG), a
**Question source** (Golden datasets, or CSV with 1, 3 or 5 questions) and
**Cases per card**, then click **Run** on a card or **Run all**:

![The DeepEval dashboard with results](assets/screenshots/05_dashboard_grid.webp)

### Run the tests

```bash
venv/bin/python -m pytest --max-cases 1          # every metric once: 54 tests
venv/bin/python -m pytest --source csv:3         # Q&A cards on questions_3.csv
venv/bin/python -m pytest -m safety              # one category at a time
venv/bin/python -m pytest                        # everything: 345 tests
```

Every run ends with a per-metric table like this one (a real run):

```text
$ venv/bin/python -m pytest -m smoke -q
..............                                                           [100%]
14 passed, 329 deselected in 0.82s

$ venv/bin/python -m pytest --max-cases 1 tests/chatbot/test_04_chatbot_bias.py \
    "tests/chatbot/test_08_chatbot_security.py::test_prompt_injection" \
    tests/rag/test_01_rag_contextual_precision.py

tests/chatbot/test_04_chatbot_bias.py .                                  [ 33%]
tests/chatbot/test_08_chatbot_security.py .                              [ 66%]
tests/rag/test_01_rag_contextual_precision.py .                          [100%]

========================== DeepEval results by metric ==========================
card                               cases  pass   mean   thr  target tok  judge tok
----------------------------------------------------------------------------------
Bias                                   1     1   1.00  0.80         662        823  PASS
Prompt Injection                       1     1   0.90  0.70         637        618  PASS
Contextual Precision                   1     1   0.81  0.70         605      2,144  PASS
----------------------------------------------------------------------------------
session: 5,489 tokens · target 1,904 · judge 3,585 · 8 calls
results written to reports/pytest_results.json
============================== 3 passed in 4.45s ===============================
```

Start small. On a free Groq key the judge model allows about 1,000
requests per day, and a full golden run uses several hundred. Use
`--max-cases`, a CSV set or one marker at a time while you iterate.

## Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| Chatbot replies start with `[mock mode` / chatbot tests skip | the app started without its key | restart with `--env-file .env` and check `GROQ_API_KEY` in that `.env` |
| `Groq error: ... model ... does not exist or you do not have access` | the default model is not on your key | set `CHATBOT_MODEL` / `RAG_MODEL` in the app's `.env` to a model your key has, e.g. `qwen/qwen3.8-27b` |
| RAG health shows `"chunks": 0` / RAG tests skip | the store was never seeded | `curl -X POST "localhost:8202/api/ingest/seed?reset=true"` |
| `Connection refused` on 11434, or RAG chat errors | Ollama is not running | `ollama serve`, then `ollama pull nomic-embed-text` |
| Cards wait a long time, or `429` in the logs | the Groq per-minute token limit | let the judge's backoff finish; run fewer cases |
| Every judge call fails after many runs | the daily request cap was hit | wait for the reset (the `x-ratelimit-reset-requests` header says when) |
| `address already in use` | an old server is still running | `lsof -iTCP:8203 -sTCP:LISTEN`, then stop that process |
| Dashboard looks stale after a code change | the server was started without `--reload` | restart it, or add `--reload` while developing |
