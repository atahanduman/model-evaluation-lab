# Static-prefix reuse on a single local inference slot

Single synthetic tenant; Qwen3 8B Base Q4_K_M on Radeon RX 6700 XT (llama.cpp/Vulkan 5303dd9), 2,048 prompt tokens, 24 output tokens. Two counterbalanced pairs (off/on, on/off), fresh process per arm, one slot and a cold primer plus two sequential similar requests per arm. Each counterpart across the two arms uses identical token IDs; probes differ only in suffix from their primer. No overlap or serving load experiment. The first cold call also includes any startup-related adjustment; cold values are controls, not a separate optimized startup benchmark.

| Mode and phase | n | Reused tokens, median | TTFT median | E2E median |
|---|---:|---:|---:|---:|
| Disabled, cold | 2 | 0 | 6,598.75 ms | 7,010.82 ms |
| Enabled, cold | 2 | 0 | 6,586.71 ms | 6,993.89 ms |
| Disabled, warm | 4 | 0 | 6,573.52 ms | 6,984.30 ms |
| Enabled, warm | 4 | 2,043 | 103.24 ms | 512.13 ms |

The cache counter is essential: all off/cold requests had zero reuse and enabled warm requests cleared the predeclared reuse threshold. This measures a deliberately favorable stable synthetic prefix. It does not establish gains for real hit-rate distributions, privacy isolation, multi-tenant reuse, production workloads or latency percentiles. In a service design, measure reuse by tenant and prefix family before enabling cache-aware routing; keep tenant boundaries explicit.

`python -B verify.py` verifies staged evidence and recomputes medians without a model. GPU replication contract: run pinned model and engine on a single 3,072-context slot per arm. With the same synthetic prefix seed as the serving slice, use suffix 8000 + 100 × pair + index, two warm indexes. Use native `/completion`, temperature 0, seed 42, no EOS, streamed 24 output tokens. Enable/disable prompt cache at server and request; server cache RAM 256 MB when on, 0 when off. Restart between arms, preserve returned cache counter, deadline/errors and all matched hashes. The dataset carries timings and hashes, not raw logs or weights.
