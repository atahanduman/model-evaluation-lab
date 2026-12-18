# Scope and provenance filters: independent synthetic retrieval holdout
24 paired families (48 requests, TR/EN), six deliberately constructed strata. CPU retrieval only. The same per-document BM25 score was used for all arms.

- Both the filtered top-3 and all eligible peers recovered all required candidates on 24/40 requests, versus 0/40 for blind top-3.
- Filtered arms recovered all required candidates in 24/24 clean-tagged requests, 0/8 single-source untagged and 0/8 partly tagged conflicts. The latter retained one of two peers. All 8 truly empty cases returned no candidates with filtering, versus 8/8 with candidates under blind ranking.
- At most two eligible candidates appeared, so the all-peers arm did not test a ranking-cap advantage. Adversarially constructed lexical distractors make the blind arm deliberately hard. No actual authenticator, permission service, abstention system, LLM, real data or latency was evaluated.
- An empty filtered result does not distinguish missing evidence from missing registry coverage. Do not generalize these percentages.

Verify the frozen hashes and score with `python -B study.py score` in a clean copy. To recompute the identical ranking, use `python -B study.py rank` first. The frozen corpus and answer key are separate; candidate selection does not read answer labels.

