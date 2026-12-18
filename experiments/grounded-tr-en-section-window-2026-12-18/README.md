---
configs:
  - config_name: fixtures
    data_files:
      - split: test
        path: plan.json
  - config_name: responses
    data_files:
      - split: test
        path: raw.json
---
# Pick the relevant section or read the entire document?

Paired local comparison using Qwen3 8B Base Q4_K_M and synthetic TR/EN operations ledgers. The question names a unique section identifier. Compare 12 full sections, the first two sections regardless of the question, and the exact unique section matched by the question. Selection uses identifier matching, never the expected answer. The target was at the front or later in the document, balanced in both answerable and absent families. Naive truncation loses the evidence in half the answerable families; the gold label remains the full document's answer. No user, company or customer corpus.

## Results: actual inference, 48 requests

| Context | Answerable: correct code | Source genuinely lacks answer: correct abstention | Strict exact | Input tokens, median | TTFT, median | End-to-end, median |
|---|---:|---:|---:|---:|---:|---:|
| exact_section | 8/8 | 8/8 | 8/16 | 190 | 347.48 ms | 468.40 ms |
| first_two_sections | 4/8 | 5/8 | 6/16 | 314 | 488.42 ms | 613.46 ms |
| full | 8/8 | 4/8 | 7/16 | 1559 | 4373.94 ms | 4523.82 ms |

Per arm: eight answerable and eight genuinely missing cases, from eight underlying families translated into two languages. Code content and strict output are scored separately. A correct answer with extra prose does not get strict credit. All eight correct codes in the exact-section arm had a trailing period; they are content-correct but not exact. Reported timing is localhost end to end, excluding section selection and input preparation. No tail-latency, RAG retrieval, cross-model, production, or general statistical superiority claim. The exact-heading arm assumes trusted, unique section identifiers and an intact section. Real documents need separate tests of indexing, authorization, missing or ambiguous headings, and evidence recall.

## Reproduce

Run `python -B verify.py --test` and `python -B verify.py` to verify the package and recompute the table directly from raw replies. `plan.json` contains all 48 fully formed prompts and their order. Send each `prompt` with the `params` in `protocol.json` to an isolated llama.cpp `/completion` server; never send the `gold` field. One warmed slot, context 3072, cache disabled, temperature 0, seed 42, first newline stop, max 24 generated tokens, RX 6700 XT Vulkan. Model file SHA-256: `b73a309ec4905cb438ebe2346464146c0ee15899a796a17d80e4aabe8442d883`. Server revision: `5303dd9`. TTFT is elapsed client time until a non-whitespace streamed fragment; end-to-end is through the terminal stream record.

No model weights or private logs are included. See the stated bounds before reusing these results.
