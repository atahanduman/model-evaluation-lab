# Model Evaluation Lab

Reproducible experiments on model quality and inference performance. Each experiment documents its inputs, model revisions, settings, raw observations, verification steps, and limitations.

## 01 · Turkish model benchmarks

This first study compares BİLGE 9B Base and Qwen3 8B Base on the same AMD RX 6700 XT using llama.cpp/Vulkan. It asks two different questions: how quickly do the models respond to the same Turkish text, and how quickly do they respond when the input token count is held constant?

| Test | BİLGE median TTFT | Qwen median TTFT |
| --- | ---: | ---: |
| Same Turkish text at the 2,048-token reference point | 3.06 s | 6.62 s |
| 2,048 input tokens per model | 6.81 s | 6.59 s |

TTFT is time to first token. These are medians from one hardware and software setup, with 12 observations per model and condition at this reference point. They are not a general speed or quality ranking.

- [Experiment report and GPU replay instructions (Turkish)](experiments/turkish-model-benchmarks/README.md)
- [Source texts](experiments/turkish-model-benchmarks/data/performance/corpus.json), [exact performance inputs](experiments/turkish-model-benchmarks/data/performance/inputs.jsonl), and [raw performance results](experiments/turkish-model-benchmarks/data/performance/raw.csv)
- [Quality cases](experiments/turkish-model-benchmarks/data/quality/cases.json) and [raw quality results](experiments/turkish-model-benchmarks/data/quality/raw.csv)
- [Run manifest](experiments/turkish-model-benchmarks/manifest.json), [provenance and attribution](experiments/turkish-model-benchmarks/PROVENANCE.md), and [Hugging Face visual summary](https://huggingface.co/spaces/atahanduman/turkish-model-benchmarks)

### Verify the archived results

From the repository root, use Python 3.11+ (no GPU or model downloads required):

```sh
cd experiments/turkish-model-benchmarks
python -X utf8 -B tools/verify.py
```

The verifier checks 144 performance requests, 72 paired records, and 48 quality responses. The performance token sequences are archived exactly. The quality requests were reconstructed from saved cases; their original final token sequences were not recorded. One AMD smoke replay passed. The full GPU matrix was not rerun, and this release contains no NVIDIA measurements.

Future studies can cover other languages and tasks without combining incompatible measurements into a single leaderboard.

**[Built with Bilge](https://bilge.gov.tr/license).** Independent benchmark, not an official TÜBİTAK evaluation. No model weights are distributed.
