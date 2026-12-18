---
pretty_name: Explicit Evidence and Abstention - TR/EN Code Extraction
language: [tr, en]
tags: [synthetic, evaluation]
configs:
- config_name: fixtures
  data_files:
  - split: test
    path: fixtures.jsonl
- config_name: evidence
  data_files:
  - split: test
    path: evidence.jsonl
---
12 synthetic families, 96 prompt fixtures, 192 measured responses. Use family and language to pair native and explicit instruction arms. Rewards and risks differ by model: Qwen reduced unsupported values while keeping correct content; BILGE false abstentions rose from 4/24 to 21/24 in answerable cases. Small, code-only Base-completion experiment, not deployment rates. No license declared by this evidence pack.
