# Six-model benchmark: normalized evidence candidate

Run python -B verify.py. Standard library only. This verifies SHA-256 manifest, counts, keys, coverage and the 18 TR/EN/pooled model aggregates using normalized labels. It also verifies repeat identity counts and speed row counts; speed rows are descriptive, not capacity results.

72 matched synthetic families (144 paired document versions; 288 inputs/model). Four Base raw completion models form one panel, two instruct chat models a separate descriptive panel. Different instruction modes and quantization preclude an overall ranking. Four models come from verified historical runs, two from a later run using identical fixtures and pinned engine; later wrapper source differences do not imply simultaneous execution. Repeated language or document variants are not independent families.

This package deliberately omits raw text, prompts, token arrays, host metadata, run logs, paths, weight files, and secrets. It reproduces reported aggregates from assigned automated labels; it does not enable independent text-level rejudgment or recreate model inference. Flexible abstention is distinct from exact format; distractor mention is not all unsupported answers. No human validation or general model capability claim. No license grant asserted by this export.
