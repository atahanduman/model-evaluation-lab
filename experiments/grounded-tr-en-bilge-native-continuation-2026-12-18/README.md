# BİLGE and Qwen Base: plain-text continuation diagnostic

40 local responses: 10 authored families × two languages × two Q4_K_M Base models. No instruction or answer cue. Five closed natural-cloze families, three canonical number or identifier families, and two open-prose families. The open-prose outputs are present and explicitly unscored.

| Measure | BİLGE | Qwen |
| --- | ---: | ---: |
| First accepted word, natural cloze | 7/10 | 8/10 |
| First accepted atom, canonical numbers/identifiers | 0/6 | 6/6 |
| Scored total | 7/16 | 14/16 |
| Open continuations | 4 unscored | 4 unscored |

Both emitted nonblank text on all 20 prompts, including ordinary Turkish and English prose. This argues against a global decoding failure on this runtime, not proof of correct tokenizer behavior or a comprehensive model ranking. Predeclared first-atom grading can exclude an answer mentioned later. Score denominators are paired, not independent; three canonical families are deliberately small. Server stop metadata and first visible decoded fragment are not one-to-one token or generation-logit evidence.

Recompute normalized hashes and results using `python -B verify.py`. No model weights or private logs are included. BİLGE attribution: TÜBİTAK BİLGEM Bilişim Teknolojileri Enstitüsü.
