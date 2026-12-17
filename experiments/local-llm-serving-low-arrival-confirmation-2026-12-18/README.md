# Local serving: matched low-arrival-rate confirmation

This independent follow-up used the same local Qwen3 8B Base Q4_K_M and llama.cpp Vulkan build as the serving slice. At a fixed 24-second interarrival (about 0.0417 requests/s), brief 256-token and 2,048-token document-shaped inputs were compared in both orders, three requests per cell, two pairs, with fresh prompt suffixes. This spacing was chosen before the run because it exceeded the 20.407-second maximum client-to-backend completion time observed for document inputs in the earlier exploratory run. This run completed in the frozen campaign budget. Every request finished before the next in the same cell and the observed gateway queue was below 0.45 ms.

| Input | Requests | Median TTFT | TTFT range | Median E2E | Both frozen goals |
|---|---:|---:|---:|---:|---:|
| 256 tokens | 6 | 425.649 ms | 419.820–438.180 ms | 817.023 ms | 6/6 |
| 2,048 tokens | 6 | 6,582.503 ms | 6,572.533–6,599.228 ms | 7,003.873 ms | 0/6 |

Short goals: TTFT ≤1 s and E2E ≤4 s. Document goals: TTFT ≤3 s and E2E ≤8 s. All 12 returned HTTP 200, with exactly 24 generated tokens. Every document request met its E2E budget and failed the first-token budget. The long first-token wait persisted without intra-cell request overlap in this small sample. This is evidence about this stack under these inputs, not a decomposition of engine prefill or any production latency guarantee. Tiny samples do not estimate tail percentiles or service capacity. The inputs are synthetic token sequences, not production documents.

Run `python -B verify.py` to verify checksums and recompute the reported statistics from recorded evidence. For the runtime launch/settings and synthetic seed format, use the accompanying serving slice; this test uses suffix 5000 + 100 × pair + index. No live application logs or model artifacts are included.
