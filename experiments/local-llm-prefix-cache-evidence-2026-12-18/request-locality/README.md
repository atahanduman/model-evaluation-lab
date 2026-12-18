# Cache locality: matched grouped vs alternating synthetic prompts

Single tenant only. One local Qwen3 8B Base Q4_K_M server slot (llama.cpp/Vulkan 5303dd9 on RX 6700 XT), 2,048 input and 24 output tokens, 10-second fixed offered spacing, request/host cache enabled with 256 MB host cache. Each arm started a fresh server, primed A0 then B0 identically, and offered the same six matched prompts in grouped A1 A2 A3 B1 B2 B3 or alternating A1 B1 A2 B2 A3 B3 order. Two pairs reversed run order; two unrelated synthetic prefix families, distinct suffixes. Primer rows included for traceability but excluded from comparison. All 24 offers were recorded and completed, with no overlap and <1 ms offered schedule deviation.

- Grouped: **8/12** with positive cache counter (all hits 2,044 tokens); median TTFT **72.7 ms**, E2E **480.5 ms**.
- Alternating: **0/12** with positive cache counter; median TTFT **6,556.4 ms**, E2E **6,958.2 ms**.

Only this warmed entry-point behavior is observed. Do not infer that a host cache could never preserve both families; it did not under these runtime conditions. Grouping did not eliminate misses and the workload order was imposed, not produced by a live router. Treat locality-aware routing as a design hypothesis, pair it with wait/deadline limits and test mixed-arrival fairness. No tenant isolation, throughput, production or percentile claim.

Synthetic seeds: `Fictional support runbook. Service threshold fifteen minutes. Observe and record. ` and `Unrelated weather station report. Snow over mountains. Sensor calibration weekly. `; truncate repeated native token IDs so the suffix ` Entry {pair} {index}. Answer:` appends to exactly 2,048. Native streamed completion temperature 0, seed 42, 24 output tokens, ignore EOS. Verify staged rows and recompute medians with `python -B verify.py`; no model or GPU required for archive verification.
