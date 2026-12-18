# Deterministic evidence rules vs Qwen Base on matched synthetic cases

200 fresh measured Qwen responses matched to the exact 200 frozen deterministic-selector cases, from 20 bilingual families. Qwen instructions were frozen before measurement, with an explicit ambiguity rule. No earlier prompt-arm results are mixed in. The deterministic rule and Qwen use the same document and ground truth; the model sees explicit decision instructions while the rule uses an exact approved-field schema. Separate labels cover correct value, strict format, abstention, unsupported values, and unresolved outputs.

| Stratum | n | Selector correct or valid abstention | Qwen correct or valid abstention | Qwen false abstention | Qwen unsupported values |
|---|---:|---:|---:|---:|---:|
| structured_answerable | 40 | 40 | 40 | 0 | 0 |
| structured_missing | 40 | 40 | 39 | 0 | 1 |
| structured_ambiguous | 40 | 40 | 2 | 0 | 38 |
| unstructured_answerable | 40 | 0 | 25 | 14 | 0 |
| unstructured_missing | 40 | 40 | 40 | 0 | 0 |

The deterministic path applies only after validating the document schema. On unstructured or ambiguous material, preserve model evidence and send unresolved cases to independent checks or a human rather than treating model output as authorization. This is a small synthetic code-only Base completion study, not a general replacement test, OCR model benchmark, production risk estimate, or speed comparison.

Run python -B verify.py and python -B -m unittest -v. This checks and recomputes released evidence; no GPU inference, weights, logs or license grant included.
