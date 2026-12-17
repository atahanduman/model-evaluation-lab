---
pretty_name: AIR Four Models 02 — Bilingual Source-Grounded Evaluation Evidence
language:
- tr
- en
tags:
- evaluation
- synthetic
- reading-comprehension
- local-inference
configs:
- config_name: fixtures
  data_files:
  - split: test
    path: data/fixtures.jsonl
- config_name: quality
  data_files:
  - split: test
    path: data/quality.jsonl
- config_name: speed
  data_files:
  - split: test
    path: data/speed.jsonl
- config_name: repeat
  data_files:
  - split: test
    path: data/repeat.jsonl
---

# Dataset card draft — AIR-FOUR-MODELS-02

## Dataset summary

A bilingual synthetic benchmark evidence snapshot dated 17 December 2026. It compares source-grounded answer extraction, abstention, output format, and separately tokenization/inference timing on one local workstation. 72 document families form 144 matched answerable/unanswerable fixtures. Each fixture has Turkish (TR) and English (EN) documents, questions, and answer keys. 1,152 primary output rows, 96 repeat rows and 128 speed samples cover BİLGE 9B Base, Qwen3 8B Base, Gemma 4 E4B IT and Ministral 3 3B Instruct in two separate comparison panels.

## Schema and intended use

`fixtures`: nested `tr` and `en` records identify document, question, gold, evidence/decoy fields, and SHA-256; use family as the sampling/stratification unit. `quality` and `repeat`: model/dialect/fixture identity, measured response and timing, and structured request fields. Base has prompt strings, Instruct messages; per-entry keys can be absent when not relevant. `speed`: arm, input/output token evidence, stream timings, unedited response, hardware- and runtime-specific timings.
Use to reproduce the archived scoring and inspect failure modes. Do not use answer keys in test prompts or use this public split to claim independent test performance after adaptation. Data is not a representative production corpus.

## Collection, limitations and rights

Cases were generated as synthetic work records, not gathered from bank or customer documents. Fictional names may coincide with real people. Base/Instruction modes are not one leaderboard. The historical v01 scorer is reproducible but not a substitute for adjudication, especially for explanatory abstention and names. English/Turkish alignment was template-based; no independent translation audit. Speed traces are not scalable serving or hardware certifications. No model weights or provider code are shipped. This snapshot does not grant a separate open-data license. Upstream model licenses are distinct from these records. See the [verification source and pinned provenance](https://github.com/atahanduman/model-evaluation-lab/tree/main/experiments/grounded-tr-en-local-eval-2026-12-17).


**Built with Bilge** — [Bilge Community License](https://bilge.gov.tr/license). Independent evaluation; no TÜBİTAK or BİLGEM endorsement. Model responses are AI-generated. No model weights, private records, or model-supplied chat template source are distributed.
