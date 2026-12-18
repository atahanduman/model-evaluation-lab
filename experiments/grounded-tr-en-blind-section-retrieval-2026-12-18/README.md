# Blind section retrieval in paired Turkish and English
24 authored scenario families, 48 synthetic questions, eight opaque sections per question. This CPU-only experiment measures evidence selection, not model answers, calibration, authorization, latency or general language performance.

| Method | Single source in top 3 | Both conflict sources in top 3 | Single source in top 5 | Both conflict sources in top 5 |
| --- | ---: | ---: | ---: | ---: |
| Unique token overlap | 8/16 | 0/16 | 16/16 | 11/16 |
| BM25 (k1=1.2, b=0.75) | 1/16 | 0/16 | 16/16 | 8/16 |

In 16/16 absent-evidence cases both rankers assigned a positive top score to an irrelevant section. That is **not** a model hallucination: no model was called. Eight families per stratum, each in two languages. Synthetic templates reuse wording; these scores do not establish broad algorithm or language superiority. A rank score is not an authorization, authority, or answerability decision.

Reproduce with Python 3 standard library: in a fresh copy run `python -B study.py rank` then `python -B study.py score`. The corpus and separate gold were hashed before scoring; the ranker does not load the gold content (checksums are verified). The results include separate language and paired-family readouts. The independent verifier below recomputes key counts from the frozen rankings and answer key.

