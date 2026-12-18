# Mixed-arrival context-budget A/B
32 offered requests, repeated AB/BA, same Qwen3 8B Base Q4_K_M and shared FIFO, 2 GPU slots, 4 admission cap, 1.5 s arrivals. Design uses identical synthetic answer evidence in full 2,048 or oracle-selected 512 document tokens; short remains 256. This measures context reduction after locating the right evidence, not retrieval accuracy.

Full to scoped: completed 12/16 to 16/16, rejects 4 to 0. Timing SLO 0/16 to 16/16; median successful document first-token 9.595 to 0.751 s. **The preregistered leading-code format was 0 in both arms**, so correct-and-timely goodput was zero. Model wrote prose before the code. A separately labeled exploratory semantic check found the sole expected code in 12/12 and 16/16 completed responses. That does not replace preregistered scoring. Small synthetic single-device experiment; no production inference.

Use `python -B verify.py` to check the frozen normalized logs, fixture token lengths, and timing and format thresholds. This archive does not rerun inference.

