# Local LLM queue classes with shared native capacity
Same 1.5-second synthetic arrival trace, two AB/BA pairs, four-request global cap and two shared native slots. Qwen3 8B Base Q4_K_M, llama.cpp Vulkan on RX 6700 XT. Shared FIFO (two workers) vs gateway class routing (one worker per class); no native reservation.

Each arm: 12/16 completed, 4/16 rejected at the gateway, zero timeouts/errors and zero arrivals jointly meeting their predeclared TTFT and end-to-end SLO. Short: 6/10 completed. Document: 6/6 completed. Successful-only p95 is descriptive at this sample size and not a measure of all-offer performance. This is not a capacity, production, or fairness claim. `protocol.json` records design, `requests.json` normalized measurements, and `result.json` summary. `python -B verify.py` verifies the archived output and computes main counts from it; it does not rerun inference.

