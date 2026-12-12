# Build prompt: a RAG pipeline that shows every stage

This is the prompt that produces an app like Subsystem B, the RAG Explorer.
Paste it into Claude Code (or any coding agent) in an empty folder. Swap the
corpus for your own documents; keep the **API contract** section as
written, because the DeepEval framework in [`../framework`](../framework/)
reads the retrieved chunks and their sources from it.

Before you start: install [Ollama](https://ollama.com) and run
`ollama pull nomic-embed-text`. Embeddings stay local; only the final answer
uses Groq.

![What the prompt builds](../assets/diagrams/02_rag_explorer_pipeline.webp)

## The prompt

```text
Build "RAG Explorer": a locally runnable retrieval-augmented generation app
whose point is to expose every stage of the pipeline, so retrieval can be
audited and evaluated with DeepEval instead of hiding behind the chat reply.

Pipeline
ingest -> chunk -> embed (nomic-embed-text via Ollama) -> store (ChromaDB)
-> retrieve -> answer (Groq)

Stack and layout
- FastAPI + Jinja2 templates + one static CSS file, port 8202.
- requirements.txt pins fastapi, uvicorn[standard], pydantic, jinja2,
  python-multipart, chromadb, ollama, groq, pypdf.
- rag/ingest.py: load .md/.txt (and .pdf via pypdf, one string per file with
  the page count in metadata); chunk with chunk_size 500 characters and 60
  overlap, preferring to cut at a sentence end or newline in the last 80
  characters of each window; every chunk keeps source file name and index.
- rag/embed.py: Ollama client (OLLAMA_HOST, default http://localhost:11434),
  model from EMBED_MODEL (default nomic-embed-text); embed_texts and
  embed_query.
- rag/store.py: persistent ChromaDB in ./chroma_db, collection from
  CHROMA_COLLECTION (default ecommerce_kb), cosine space. Methods: add_chunks,
  search(embedding, top_k) returning hits with id, source, score (1 -
  distance), text and metadata; reset; stats (chunk count per source);
  list_chunks(source).
- rag/chat.py: retrieve top_k hits, build a context block where each chunk
  is labelled "[source #index]", and call Groq (model from RAG_MODEL, default
  llama-3.3-70b-versatile, temperature 0.2, max_tokens 500) with a system
  prompt that says: answer ONLY from the retrieved context; if the answer is
  not there, say "I don't have that information in my knowledge base, please
  contact support@<store>.com"; stay under 150 words; quote exact figures and
  never invent numbers, SKUs or timeframes; cite sources inline like
  [refund_policy.md].
- data/ecommerce/: a small bundled corpus of 5 markdown files for a
  fictional store: refund_policy.md, shipping_policy.md, return_policy.md,
  product_catalog.md, faq.md. Make them rich enough to stress-test retrieval:
  tables, exact prices, date ranges, exceptions and overlapping topics (for
  example return windows mentioned in both the return and refund policies).
- data/uploads/ for user uploads; gitignore its contents and chroma_db/.
- .env.sample with GROQ_API_KEY and RAG_MODEL placeholders (never real keys).

Pages (server-rendered, one shared base template with a nav bar)
- /        pipeline dashboard: a stage diagram, store stats, embed model, and
           whether Groq is configured
- /ingest  seed the bundled corpus, upload a PDF/MD/TXT, reset the store,
           browse every chunk grouped by source
- /search  pure retrieval: query -> ranked hits with scores and text, no LLM
- /chat    full RAG chat, with the retrieved chunks, sources and scores shown
           in a panel under each answer

API contract (keep exactly; an evaluation harness depends on it)
- GET  /api/health -> {"status": "ok", "stats": {"chunks": int,
       "sources": {file: count}, "collection": str},
       "embed": {"model", "host"}, "groq_configured": bool}
- POST /api/ingest/seed?reset=true|false
- POST /api/ingest/upload (multipart "file", optional "reset")
- POST /api/ingest/reset
- POST /api/search {"query": str, "top_k": int=4} -> {"query", "hits": [...]}
- POST /api/chat {"message": str, "top_k": int=4, "history": [...] | null}
  -> {"answer": str, "sources": [str], "retrieval_context": [str],
      "hits": [{"id", "source", "score", "text"}], "mode": "live" | "mock",
      "model": str,
      "usage": {"prompt_tokens": int, "completion_tokens": int} | null}
- GET  /api/chunks?source=...   and   GET /api/stats
- hits must be in rank order: contextual precision is scored on that order.
- usage is echoed from the Groq completion so a harness can bill generation
  separately from the judge's tokens.
- Mock mode: with no GROQ_API_KEY, /api/chat still retrieves and returns the
  hits, with an answer starting "[mock mode" and mode "mock".
- CORS open to all origins.

Deliverables
- Working code and a README.md: the pipeline line above, port 8202, the
  Ollama prerequisite, run commands, the pages table, the API table and a
  list of the bundled corpus files.
- Run it with `uvicorn app:app --reload --port 8202 --env-file .env`, seed
  the corpus with POST /api/ingest/seed, and confirm /api/health shows a
  non-zero chunk count and /api/chat returns hits with sources.
```

## After it is built

1. `curl localhost:8202/api/health` shows `"chunks"` above zero. If it is
   zero, seed the store: `curl -X POST localhost:8202/api/ingest/seed`.
2. A `/api/chat` call returns `hits` with `source` and `text`. The framework
   reads `hits[].text` as the retrieval context and `hits[].source` for the
   citation check.
3. The defaults in [`framework/.env.example`](../framework/.env.example)
   match this contract (`RAG_URL`, `RAG_CONTEXT_FIELD=hits[].text`, ...).
4. If you swapped the corpus, rewrite `framework/eval_datasets/data/rag_goldens.json`
   (or a CSV question set) so each question's `context` and
   `expected_sources` point at your files.
