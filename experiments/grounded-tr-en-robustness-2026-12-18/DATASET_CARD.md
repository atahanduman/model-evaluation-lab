---
pretty_name: Paired Base Document Robustness Confirmation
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
# Dataset card
Synthetic documents, gold values and measured plain completion responses for a 44-family Turkish-English paired robustness confirmation. Use family as the unit of analysis. No personal or company input used. Public test exposure means future training contamination is possible. See the GitHub evidence release for the scorer, hashes and limitations. No explicit license is assigned.
