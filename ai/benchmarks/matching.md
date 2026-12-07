# Claim-to-evidence matching benchmark

The benchmark ranks the same shared candidate pairs with MiniLM, E5,
and BGE and includes token Jaccard as a control. It applies the published
query and passage prompts and pooling strategy for each model. Scores
measure relevance, so a relevant passage can support or refute a claim.

```sh
python -m ai.benchmarks.matching --candidate lexical --output lexical.json
python -m ai.benchmarks.matching --candidate minilm --output minilm.json
python -m ai.benchmarks.matching --candidate e5 --output e5.json
python -m ai.benchmarks.matching --candidate bge --output bge.json
```

Model runs require CPU PyTorch, Transformers 4.57, and psutil. The
runner records checkpoint revision, precision and recall at 1 and 3,
mean reciprocal rank, per-pair scores, and precision and recall at
four score cutoffs. It measures warmed wall and CPU time for the
whole fixture batch, plus parameter bytes and process resident memory
before model loading and after inference. The resident readings are
point samples rather than peak memory. Test chosen cutoffs on an
independent evaluation set before deploying them.

- [MiniLM model card](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2)
- [E5 model card](https://huggingface.co/intfloat/e5-small-v2)
- [BGE model card](https://huggingface.co/BAAI/bge-small-en-v1.5)

## Observed CPU results

| Candidate | Precision@1 | MRR | Warm batch ms | Cutoff with highest pair F1 | Pair F1 | Parameters MiB |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [lexical](matching-lexical-run.json) | 0.625 | 0.812 | 0.80 | 0.35 | 0.500 | n/a |
| [minilm](matching-minilm-run.json) | 0.750 | 0.875 | 407.71 | 0.55 | 0.778 | 86.6 |
| [e5](matching-e5-run.json) | 0.875 | 0.938 | 434.25 | 0.35 | 0.692 | 127.3 |
| [bge](matching-bge-run.json) | 0.750 | 0.875 | 450.22 | 0.55 | 0.750 | 127.3 |

E5 gave the best first-rank relevance on these eight claims. MiniLM was the
smallest neural model measured. Advance E5 and MiniLM to held-out evaluation.
The cutoff column summarizes this development fixture and is not a deployment threshold.
