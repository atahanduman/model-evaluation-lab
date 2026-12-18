# Evidence map: what changed the architecture

The local test bench is one RX 6700 XT using llama.cpp/Vulkan. Inputs are synthetic. “Target met” counts all offered requests, including rejections. Evidence points to decisions, not to production claims.

| Decision | Evidence | Limit |
| --- | --- | --- |
| Start with measured model-specific extraction rather than an assumed language advantage | [144 paired breadth responses](./grounded-tr-en-bilge-qwen-breadth-2026-12-18): 0/48 vs 37/48 answerable codes, 9/24 vs 23/24 justified abstentions (BİLGE vs Qwen) | Two Base checkpoints and a fixed synthetic harness |
| Distinguish an application contract failure from a missing answer | [Stop ablation](./grounded-tr-en-bilge-stop-diagnostic-2026-12-18) and [plain continuation](./grounded-tr-en-bilge-native-continuation-2026-12-18): stopping differently did not recover BİLGE’s exact extraction; ordinary continuation still worked | Neither test proves the root cause nor general model quality |
| Authorize and validate evidence before inference | [Blind section retrieval](./grounded-tr-en-blind-section-retrieval-2026-12-18) and [registry-filter holdout](./grounded-tr-en-tagged-retrieval-holdout-2026-12-18): ranking by itself missed conflicting peers; missing tags still lost real evidence | Mock registry and constructed document families; no actual IdP tested in these studies |
| Do not mistake separate gateway queues for separately reserved hardware | [Shared native queue control](./local-llm-class-routing-2026-12-18): both arms 12/16 completed, 4 rejects, 0/16 met both timing targets | Small burst on a shared single GPU |
| Measure latency and task correctness together | [Context timing and format failure](./local-llm-mixed-context-budget-2026-12-18), then [fresh leading-code confirmation](./local-llm-mixed-context-cue-confirmation-2026-12-18): with the known relevant section and the same improved cue, correct-leading and on time 0/16 to 16/16 | The correct section was known in advance; the lead contract allows trailing text; not production performance |

All benchmark artifacts are archived independently; later experiments do not overwrite earlier results. Run the package-level verifier to audit the normalized records, the scoring rules, denominators, and their recorded limits.
