# DeepEval framework for a chatbot + RAG pipeline (chapter 20)

**Problem:** build a generic eval framework (pytest + a live dashboard) that grades a chatbot and a RAG service with 38 DeepEval 4.3.7 metrics, using a rate-limited Groq judge.

## Approach
1. **Read the real systems first.** Read both apps' source to learn the request/response shapes. Both echo `usage`, which made target vs judge token accounting possible. Fetched the reference dashboard HTML and pulled the 25 card definitions (thresholds, hints) out of it, so I wasn't guessing.
2. **Check library behaviour in the installed source, not in the spec.** Grepped `deepeval/metrics/base_metric.py`. In 4.x every metric passes on `score >= threshold`, Hallucination included. Probed the judge's 429 headers and found 8k TPM and 1,000 requests/day, which drove the `--max-cases` and CSV-source design.
3. **Write the shared contracts myself:** `config.py` (env only), `metrics_catalog.py` (one Card per metric: dataset, shape, threshold, builder) and `runner.py` (case -> live target -> test case -> score). Check that all 38 metrics construct.
4. **Then fan out.** Fork agents built the pytest suite and the dashboard against those fixed files, with disjoint file ownership. Agents report core bugs instead of editing shared files. I wrote the datasets and README in parallel.
5. **Verify cheaply:** `--collect-only` counts, the smoke tests, and 1 real case per agent. Never a full run, because of the judge quota.

## Judgment calls
- Custom `DeepEvalBaseLLM` judge, not DeepEval's native models: it gives one lock, honours `retry-after`, and counts tokens. `async_mode=False` on every metric, so metering stays in the calling thread.
- Named the package `eval_datasets`, not `datasets`: a local `datasets/` shadows HuggingFace `datasets`, which deepeval imports in places.
- `-p no:deepeval` in pytest.ini: the plugin loads before conftest, so it would read telemetry settings before the opt-out is set. The tests call `metric.measure()` directly and don't need it.
- Did not copy `CONFIDENT_API_KEY` into the framework `.env`, so runs don't upload to Confident AI by accident.
- CSV question sets replace only the Q&A datasets. Adversarial libraries (attacks, safety, conversations) keep their own files, because plain questions can't test jailbreaks.
- Test files build their test cases longhand for teaching. Thresholds still come from the catalog, so there's no drift.

## Reusable rule
Before parallelising, freeze the shared contracts (config, catalog, engine) yourself and give each agent files nobody else touches. And before trusting any "this flipped in v4" claim, grep the installed library source.
