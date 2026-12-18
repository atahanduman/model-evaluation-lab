# BİLGE and Qwen Base: mixed task breadth on local inference

100 fresh local completions: 25 independently authored scenario families, five per task, paired Turkish and English, two pinned 4-bit Base checkpoints. Each model saw the same 50 prompts. The prewritten normalized checks are automatic acceptance tests, not human review.

| Task | BİLGE | Qwen |
| --- | ---: | ---: |
| Reading inference | 5/10 | 7/10 |
| Summary checklist | 4/10 | 6/10 |
| Arithmetic | 0/10 | 8/10 |
| Language transformation | 7/10 | 9/10 |
| Constrained answerability | 2/10 | 5/10 |
| Total normalized | 18/50 | 35/50 |

Exact canonical matches were 7/50 and 9/50. **Protocol wording correction:** the frozen description says case-insensitive strict canonical; the frozen implementation used raw trimmed, case-sensitive exact comparison. The numbers report that actual implementation, not a silently changed metric. Checklist scoring checks required atoms but cannot establish factual precision or rule out extra claims. TR/EN variants are paired, not independent samples; small constructed cells do not establish general model rankings.

Run the public archive verifier with `python -B verify.py`. It recomputes the recorded metrics from normalized raw complete rows and frozen gold; it is not a model runner. The private runner hash remains in the protocol for provenance. No model weight or private runtime log is distributed here. BİLGE attribution: TÜBİTAK BİLGEM Bilişim Teknolojileri Enstitüsü.
