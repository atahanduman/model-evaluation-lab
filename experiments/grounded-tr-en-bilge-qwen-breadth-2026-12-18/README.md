# BİLGE and Qwen: paired synthetic breadth pilot
144 fresh local responses: 18 topic families, each in Turkish and English, with Q&A and completion-native prompt variants. Six strata (direct, latest revision, missing evidence, conflicting evidence, paraphrase, competing field), three families each. Models: BİLGE 9B Base and Qwen3 8B Base, both Q4_K_M, same selected inputs and device. Results are specific to this synthetic prompt/runner, not language or model capability rankings.

| Metric | BİLGE | Qwen |
| --- | ---: | ---: |
| Content success / all requests | 9/72 | 60/72 |
| Code extracted / answerable | 0/48 | 37/48 |
| Legitimate abstention | 9/24 | 23/24 |
| Exact format and correct | 0/72 | 51/72 |

BİLGE returned literal `0` in 36/72 and blank output in 10/72; no well-formed target code anywhere in its raw output. Individual stop causes were not captured. Qwen had five readable but Markdown-wrapped false abstentions on answerable inputs; the preregistered scorer records these separately as unparsed, not correct. The two prompt variants are reported separately. Do not count paired languages/prompts as independent families. Token/latency are descriptive; exclude missing timings transparently and do not claim matched-token speed. No model weights, internal paths, private logs or user records in this release.

`python -B verify.py` checks fixture and raw hashes and recomputes results from frozen content and scoring rules. The archive does not launch a model. BİLGE model attribution: TÜBİTAK BİLGEM Bilişim Teknolojileri Enstitüsü; existing model terms are not modified by this release.

