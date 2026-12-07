# Evidence-verification benchmark

Three checkpoints ran with pinned revisions and cached safetensors on the same
public and authored fixtures. The benchmark feeds the evidence as the premise
and the claim as the hypothesis. It uses an unchanged 0.80 probability threshold.
Strong entailment and strong contradiction across the evidence set count as
conflicting. If neither clears the threshold, the result is insufficient.
These are preliminary inference comparisons, not deployed verification.

```sh
python -m ai.benchmarks.verification --candidate deberta --output verification-deberta.json
python -m ai.benchmarks.verification --candidate roberta --output verification-roberta.json
python -m ai.benchmarks.verification --candidate bart --output verification-bart.json
```

Use CPU PyTorch, Transformers, SentencePiece, and psutil. Candidate revisions
are pinned in the runner and recorded in the reports. The [fixture notes](../evaluation/verification/README.md)
document provenance, splits, and the annotation protocol.

| Candidate | Civic dev macro F1 | Civic holdout macro F1 | Holdout false confident | Holdout correct abstentions | Holdout median latency | Holdout process RSS |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [BART MNLI](verification-bart-run.json) | 0.617 | 0.742 | 3/12 | 1/3 | 377 ms | 1,835 MiB |
| [DeBERTa v3 small NLI](verification-deberta-run.json) | 0.550 | 0.450 | 5/12 | 0/3 | 144 ms | 733 MiB |
| [RoBERTa large MNLI](verification-roberta-run.json) | 0.600 | 0.575 | 4/12 | 0/3 | 288 ms | 1,631 MiB |

The raw reports contain per-label precision, recall, F1, confusion matrices,
abstention counts, evidence-pair probabilities, and incorrect case IDs. RSS is
a post-inference process snapshot. The separate SNLI sample achieved 11/12
correct with BART, 10/12 with DeBERTa, and 8/12 with RoBERTa. SNLI only has
three relation labels and its results are kept separate from civic evidence.
It was part of training for at least the small DeBERTa checkpoint.

## Failures and release implications

- All three models called the stale development tax-rate record a refutation,
  although it covers a different year.
- On the holdout unrelated-school case, all three incorrectly returned
  refuted from a record about crossing guards.
- None preserved the conflicting Friday committee-quorum reports.
- BART gave the strongest measured civic F1 and still produced three false
  confident verdicts. DeBERTa was faster and smaller with worse civic quality.

Use freshness, scope, and source independence checks before NLI, and default
to explicit uncertainty when those checks are missing. Treat NLI as an
advisory stance signal until independently labeled holdout data shows a
substantially lower false confident rate. Do not release model-only warnings.

- [BART MNLI checkpoint](https://huggingface.co/facebook/bart-large-mnli)
- [DeBERTa small NLI checkpoint](https://huggingface.co/cross-encoder/nli-deberta-v3-small)
- [RoBERTa large MNLI checkpoint](https://huggingface.co/FacebookAI/roberta-large-mnli)
