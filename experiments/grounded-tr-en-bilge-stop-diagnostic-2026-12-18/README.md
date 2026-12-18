# BİLGE and Qwen Base: copy, numeric extraction and newline-stop ablation

64 fresh responses: 8 synthetic families (4 literal copy, 4 numeric field extraction) × two languages × two newline stop settings × two pinned Q4_K_M Base models. Same prompt per matched stop setting. BİLGE correctly extracted 0/16 literal codes and 0/16 numeric fields. Removing newline stopping recovered none. Qwen content 32/32; exact whole output 24/32. Qwen literal code exact 8/8 with newline stop vs 0/8 without, although its code content was correct in both.

Observed server-provided stop labels: BİLGE 18 eos, 8 limit, 6 word; Qwen 16 eos, 8 limit, 8 word. No blanks in this diagnostic; these labels do not establish why responses were blank in an earlier, different experiment. This does not diagnose all BİLGE capabilities, training quality, preprocessing or deployment. Family count is eight, not 64 independent observations.

Recompute receipts and metrics with `python -B verify.py`. All fixtures synthetic; no weights included. BİLGE attribution: TÜBİTAK BİLGEM Bilişim Teknolojileri Enstitüsü.
