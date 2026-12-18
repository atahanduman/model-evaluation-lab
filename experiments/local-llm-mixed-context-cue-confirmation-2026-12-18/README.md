# Mixed-arrival context budget: leading-code confirmation
Fresh synthetic lead-cue smoke (4 matched pairs) then 32 new offered inference requests (AB/BA). Old cue led with expected code 0/4 and new cue 4/4, with unique intended code in all 8 completions. Different fresh keys in the mixed load run, same completion-native cue both arms, same Qwen3 8B Base Q4_K_M, 2 shared native slots and same arrival/admission policy. Long documents 2048 tokens versus known relevant 512-token suffix; short stays 256.

- Correct-leading-code and both timing targets, all arrivals: 0/16 full, 16/16 scoped.
- Completed 12/16 vs 16/16, rejected 4 vs 0 (all four full rejections were short); no timeouts or backend errors. Correct earliest code in all completed outputs; trailing text is allowed, so no strict whole-output, structured-schema or exact-output claim.
- Successful document median TTFT 10.024 to 0.747 s. Timing and correctness depend on known relevant evidence; no upstream retriever, real policy deployment or production SLO validated.
- Verified published archive: `python -B verify.py`. The archive includes frozen token fixtures and normalized results, not the GPU runner or model weights. The previous leading-format failure is a separate archived result; this run does not rescore or replace it.

