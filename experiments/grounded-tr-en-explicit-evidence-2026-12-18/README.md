# Explicit evidence and abstention: matched Base completion experiment

12 fully synthetic families, each with answerable and absent variants, paired Turkish/English prompts, and identical documents/questions across two instruction arms. Two models, 96 requests per model. Comparator: native document-only instruction. Intervention: accept only the active, approved record; explicitly ignore cancelled or draft records and use the exact abstention marker if absent. Prompt order randomized with a frozen seed; same runtime, format and token cap.

- Qwen3 8B Base: unsupported absent-case values 14/24 to 0/24; correct answerable content 24/24 in both arms. Strict Turkish answerable format fell 2/12 to 0/12, while English rose 9/12 to 12/12.
- BILGE 9B Base: correct answerable content 0/24 in both arms. Valid abstentions rose 2/24 to 24/24, but false abstentions rose 4/24 to 21/24. This is an observed regression, not a model capability claim.

Code extraction and strict format are different metrics; null first-token time can represent empty output. Single local RX 6700 XT/Vulkan runtime, plain Base completion, synthetic code-extraction only. Neither a production success rate nor a public leaderboard score. The archived evidence can be re-scored with python -B verify.py and python -B -m unittest -v; neither command runs inference. No model weights, operating logs, or license grant included.
