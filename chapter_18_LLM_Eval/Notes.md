# Why LLM Eval?
Traditional QA isn't enough for LLM-powered systems. Here's what breaks  and why you need a new approach.

#### <u>Non-determinism</u>
Same prompt, different output. `<u>assertEquals</u>` breaks. You need probabilistic, score-based checks with thresholds.

#### <u>Open-ended outputs</u>
There's no single "correct" answer for "summarize this document." You measure quality along multiple axes instead.

#### <u>Hallucinations</u>
LLMs fabricate facts confidently. Fluent ≠ correct. You need faithfulness checks against a source of truth.

#### <u>Safety & bias</u>
Toxic, biased, or unsafe responses are failures. Jailbreaks and prompt injections are a new attack surface

#### Cost & latency
Quality is only one dimension. Token cost, p95 latency, and tool-call efficiency are first-class test signals.
