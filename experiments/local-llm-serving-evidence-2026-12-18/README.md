# Local LLM Serving: admission and prompt-length controls

Measured on one Radeon RX 6700 XT (12 GB), using the same Qwen3 8B Base Q4_K_M artifact and llama.cpp/Vulkan build (revision 5303dd9). This is **not** a production-capacity estimate, model-quality benchmark, MLPerf submission, or hardware-vendor comparison. Inputs are synthetic repeated-record token sequences.

| Experiment | Condition | Completed / offered | Meets both SLOs | TTFT p95 (successful) | E2E p95 (successful) |
| --- | --- | ---: | ---: | ---: | ---: |
| Mixed-workload burst | Unbounded within trace | 48 / 48 | 0 / 48 | 28.65 s | 29.13 s |
| Mixed-workload burst | Bounded admission | 12 / 48 | 0 / 48 | 7.30 s | 7.69 s |
| Isolated length, exploratory paired prefix | 256 tokens | 36 / 36 | 36 / 36 | 0.443 s | 0.846 s |
| Isolated length, exploratory paired prefix | 2,048 tokens | 36 / 36 | 0 / 36 | 55.38 s | 57.53 s |

Preregistered latency limits (both must pass): short first token ≤1 s and total ≤4 s; document first token ≤3 s and total ≤8 s. Latencies start at actual offered time, including client dispatch queue; the 429s are decisions at the experiment’s admission gate, not llama.cpp HTTP responses. p95 is interpolated across completed pooled requests and no confidence interval is asserted. Rejected offers stay in the SLO denominator.

**What to take from it:** (1) Bounded admission lowered latency among completed requests but rejected 36/48 offers. (2) Neither burst policy met the frozen SLO, so there was no SLO-goodput improvement. (3) Short and document arms received the same 0.4 req/s scheduled arrival rate; that rate alone did not make their service load equivalent. (4) All compared document requests eventually returned 200, yet none met both deadlines, so completion rate alone concealed overload. Per-class queue reservation and sub-saturation prompt processing were **not measured**. Do not interpret the 256/2,048 comparison as an isolated prefill-cost estimate.

## Result provenance
The fixed-load plan specified four paired blocks (96 total). The campaign time budget stopped the final document block. 84 rows persisted: 72 in three complete counterbalanced pairs plus 12 unpaired short rows retained with `paired=false`. No post-hoc threshold tuning. Final incomplete-block network activity is not included as measured or imputed records. All points below are descriptive. The admission A/B completed in full (96 rows).

```sh
python -B verify.py
```

`verify.py` checks file hashes, the measured evidence contract and recomputes reported metrics from the included normalized synthetic rows. It does not trigger inference or require GPU libraries. `protocols.json` retains the frozen source settings, model/engine hashes, workload-script digest, and source file hashes; the source files themselves are not distributed.

## Reproduction recipe for an owned local runtime
Use pinned llama.cpp build `5303dd9` and a matching Qwen3 8B Base Q4_K_M artifact (the measured local GGUF used EOS alignment and has its own SHA-256). Do not substitute model or engine silently; a different build is an independent replication. The local serving contract was one server bound to 127.0.0.1 with two slots, 3,072 context tokens per slot (server total 6,144), full Vulkan offload, two inference/batch threads, no prompt/RAM cache, and offline mode. Native `/tokenize` without special tokens constructs a repeated synthetic record truncated at 256 or 2,048 IDs; the last positions are replaced with tokenized ` Sentetik sıra NNNNN. Yanıt:`. Seed text: `Sentetik kayıt: DEMO müşteri, örnek işlem ve izinli belge. Sayıları sırayla yaz: 1, 2, 3. `. Suffixes are 2,000 + 100 × pair index + request index. The native streamed `/completion` call uses explicit token IDs, output budget 24, temperature 0, seed 42, ignore EOS and prompt cache off. Record HTTP latency from client arrival with a monotonic clock, include queueing in TTFT/E2E, and validate output count and input/cache contract. Use the counterbalanced orders and rates in the JSON; vary only the predeclared condition. This recipe is not an exact binary or one-command GPU rerun. No model weights, vendor code, server logs, tokens, private metadata or system paths are bundled.
