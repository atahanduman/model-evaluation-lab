# Guarded arithmetic routing and model suggestions
32 authored Turkish/English scenario pairs (64 requests). CPU typed arithmetic is unchanged. Includes explicit supported requests, free-form requests, ambiguity and no-calculation traffic. All actions are synthetic and side-effect free.

| Observation | Guarded grammar | Naive first-two-numbers control | Qwen suggestion + same guard |
| --- | ---: | ---: | ---: |
| Correct route | 56/64 | 28/64 | 46/64 |
| Unsupported numeric outputs on non-calculation requests | 0/40 | 26/40 | 0/40 |
| Correct requested value | 16/24 | 19/24 | 16/24 |

The standalone Qwen3 8B Base label matched 37/64. It was only allowed to suggest clarification, never to execute; the hard gate remained unchanged. It requested ten unnecessary clarifications without recovering calculations. The guarded grammar deliberately missed all eight free-form calculations. Its grammar-aware, same-author synthetic cases do not show production accuracy or general model rankings. The naive control is deliberately weak. Uncertainty requires a user-facing clarification flow, not silent model arithmetic.

`python -B verify.py` verifies public raw evidence and recomputes headline metrics. This archive does not execute an LLM or claim an authenticated production integration.

