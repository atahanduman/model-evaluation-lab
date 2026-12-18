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
# Can a decoding grammar fix output shape without changing what the model knows?

Tests Qwen3 8B Base Q4_K_M locally with prompt-only output instructions versus a request-level GBNF decoding grammar. Same prompt and actual input token count in every pair. The grammar allows a four-digit code or either localized no-information or conflict indicator; it has no access to the gold code. Twelve fresh synthetic accounting-neutral ledger families, four each for one active code, missing active code and conflicting active codes; versions in Turkish and English, 48 actual requests. A separate uncounted smoke case requests an incompatible word to verify grammar was honored.

| Arm | Shape-valid | Exact correct | Content correct | Valid but wrong | Unique/missing/conflict content | Median TTFT |
|---|---:|---:|---:|---:|---|---:|
| prompt_only | 24/24 | 19/24 | 19/24 | 5 | 3/8, 8/8, 8/8 | 225.36 ms |
| grammar | 24/24 | 13/24 | 13/24 | 11 | 8/8, 0/8, 5/8 | 247.69 ms |

All eight genuinely missing cases in the grammar arm returned the localized conflict marker instead of the no-information marker. Both arms nevertheless had entirely valid shapes. This is evidence against using shape as a correctness gate, not against all grammars. The grammar is strict about leading whitespace and the test does not isolate tokenization or prefix constraints. Shape-valid includes syntactically valid but false answers. The narrow content normalizer ignores a trailing period and case but does not extract answers from free text. Each arm has 24 cases; three categories of eight each. No production quality or general performance claim.

Run `python -B verify.py --test` or `python -B verify.py` to verify the frozen artifacts and recalculate scores. To replay, use the exact prompt from `plan.json` (do not send gold) and the parameters in `protocol.json` on llama.cpp's localhost `/completion` endpoint. Send the recorded language's grammar only for the grammar arm. One warmed slot, 3072 context, prompt cache disabled, RX 6700 XT Vulkan. Model file SHA-256: `b73a309ec4905cb438ebe2346464146c0ee15899a796a17d80e4aabe8442d883`.
