---
pretty_name: Paired Deterministic Selector versus Qwen Base
language: [tr, en]
tags: [synthetic, evaluation]
configs:
- config_name: fixtures
  data_files: [{split: test, path: fixtures.jsonl}]
- config_name: evidence
  data_files: [{split: test, path: evidence.jsonl}]
---
20 bilingual synthetic families; 200 paired exact fixtures and 200 measured Qwen outputs. Keep conditions separate: structured answerable, missing and ambiguous; unstructured answerable and missing. Use family to cluster. Not representative of production, nor evidence to bypass approval or review. No license declared. See GitHub for separate answer key, selector and checksum-verified scorer.
