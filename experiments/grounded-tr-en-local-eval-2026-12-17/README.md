# AIR-FOUR-MODELS-02 — local bilingual model evaluation

**Evidence snapshot, 17 December 2026.** Four local model configurations answered matched Turkish/English synthetic-document cases. The question: can a model select the current supported value, follow a short output format, and abstain when the document doesn't answer?

## Verify (Python 3.9+, standard library only)

```sh
python -B verify.py
python -B -m unittest -v
```

No GPU, model downloads or network are needed. The verifier hashes every packaged file, joins fixtures and cases, checks prompt presence and token IDs, reruns the historical v01 scorer, recomputes 108 historical metric cells (including 95% family bootstrap intervals), and reports speed medians. This verifies the released **recorded evidence**; it does not rerun inference or prove certification. Run from this directory; alternatively pass `--root` to verify another copy.

## What was measured and why

- **72 paired document families**. Each has an answerable and a matched unanswerable case in two languages. **1,152** quality responses, **128** speed samples, **96** repeat responses across four configurations; repeats are not counted as new cases. Warm-ups and two superseded BİLGE attempts are excluded.
- **Content, format and abstention are separate.** A correct answer in a full sentence may score on content but fail strict format. For unanswerable cases the historical heuristic can mistake explanatory prose for a name; `unsupported_value` is an automatic heuristic, not a human-confirmed hallucination. The later CPU review is not packaged here. Do not infer that every `review` row is wrong or abstaining.
- **Matched text vs matched token budgets.** Equal-text sends the text-based workload; the speed track also measures 256-input-token workloads. These isolate different effects and are not interchangeable. Quality payload configuration differs: Base uses completion; Instruct uses chat templates. BİLGE 9B Base and Qwen3 8B Base are the closest pair (similar size and quantization), not identical systems. Gemma and Ministral are distinct deployment configurations with different size, quantization and templates, not matched peers. There is no global model leaderboard.
- **Local inference only.** Windows/Radeon RX 6700 XT/llama.cpp Vulkan; fixed configuration and hardware. Not a serving load, long-context-capability, cross-hardware, banking-production, or MLPerf claim. No judgement from real customer data; no model weights distributed. Repeats are a limited repeatability probe, not general determinism.
- **Observed scope.** The v01 historical reported mixed-language content counts were BİLGE 44/144 and Qwen 137/144 (Base), Gemma 141/144 and Ministral 119/144 (Instruct), for this dataset and its metric only. Uncertainty uses document family as the sample unit, not the 1,152 responses as independent observations.

## Files

- `data/fixtures.jsonl`: paired synthetic source texts, questions, answer keys and fixture fields.
- `data/quality.jsonl`, `data/repeat.jsonl`: allowlisted artifact fields, exact request fields, raw text responses and request timings.
- `data/speed.jsonl`: allowlisted recorded requests with input IDs and SHA-256, streaming counters, timing, raw generated text. It does not carry native status/event payloads.
- `historical_metrics.json`: preserved source baseline metrics; `verify.py` independently recomputes these.
- `provenance.json`: model weight identity, runtime and settings; SHA-256 of relevant private-run input artifacts as provenance, not externally downloadable files. BİLGE/Qwen use recorded base model GGUF pins; Qwen ran with recorded EOS metadata alignment and its local hash differs from the upstream file.
- DATASET_CARD.md: scope and schema for the [Hugging Face evidence mirror](https://huggingface.co/datasets/atahanduman/grounded-tr-en-local-eval). No separate open-data license is granted.

## Method inspirations

[Stanford HELM](https://crfm.stanford.edu/2022/11/17/helm) motivates multiple metrics and transparent prompts. [Google IFEval](https://arxiv.org/abs/2311.07911) motivates mechanically testable format constraints. [Meta Belebele](https://github.com/facebookresearch/belebele) motivates bilingual pairing. No official task samples were imported by this exporter, and the reported numbers are not scores on those benchmarks.

**Built with Bilge** — [Bilge Community License](https://bilge.gov.tr/license). Independent evaluation; no TÜBİTAK or BİLGEM endorsement. Model responses are AI-generated. No model weights, private records, or model-supplied chat template source are distributed.
