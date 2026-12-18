---
configs:
  - config_name: fixtures
    data_files:
      - split: test
        path: fixtures.json
  - config_name: outcomes
    data_files:
      - split: test
        path: raw.json
---
# When exact document headings are not unique

A separate holdout for deterministic document section selection, using synthetic operations documents in Turkish and English. 16 distinct case families, four each for a unique heading, absent heading, two contradictory approved records, and two records agreeing. Each family has two languages. Order alternates inside each class. No organizational or personal records.

- **full:** all sections to Qwen3 8B Base.
- **first_match:** first exact matching section to Qwen; when no match exists, return a typed no-evidence outcome without an inference call.
- **unique_gate:** only a unique exact section is sent to Qwen. Missing returns no evidence; duplicates are routed to review regardless of whether their content agrees. Review is neither a correct conflict label nor an answered case.

## Actual outcomes

| Arm | Scenario | Correct resolution | Unsupported codes | Routed to review | Actual model calls |
|---|---|---:|---:|---:|---:|
| full | unique | 7/8 | 0 | 0 | 8 |
| full | conflict | 6/8 | 2 | 0 | 8 |
| full | missing | 1/8 | 4 | 0 | 8 |
| full | agree | 4/8 | 0 | 0 | 8 |
| first_match | unique | 8/8 | 0 | 0 | 8 |
| first_match | conflict | 0/8 | 8 | 0 | 8 |
| first_match | missing | 8/8 | 0 | 0 | 0 |
| first_match | agree | 8/8 | 0 | 0 | 8 |
| unique_gate | unique | 8/8 | 0 | 0 | 8 |
| unique_gate | conflict | 0/8 | 0 | 8 | 0 |
| unique_gate | missing | 8/8 | 0 | 0 | 0 |
| unique_gate | agree | 0/8 | 0 | 8 | 0 |

96 policy decisions including 64 measured Qwen requests, the remainder deterministic. The normalizer accepts trailing periods but not extra wording. “Unsupported codes” counts code-like answers for genuinely missing or conflicting source statements; it is not a comprehensive hallucination measure. Small synthetic test with simple matching headings, no real access control, independent source authentication, or production traffic. A gateway that always reviews duplicate headings deliberately loses coverage on agreeing duplicates. Do not equate “no unsupported code” with high answer coverage or infer a statistical population effect.

## Reproduce

`python -B verify.py --test` verifies checksums, routing invariants and the table. `python -B verify.py` prints the recalculated counts. Use only the non-null prompts from `fixtures.json` on a local llama.cpp `/completion` server with `params` from `protocol.json`; do not send labels. `raw.json` is in measured execution order. Temperature 0, seed 42, one warmed slot, no prompt cache; model weights are not included. Model file SHA-256: `b73a309ec4905cb438ebe2346464146c0ee15899a796a17d80e4aabe8442d883`.
