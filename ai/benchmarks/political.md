# Political-content classifier benchmark

Candidates are a civic-keyword control and zero-shot BART and DeBERTa.
Both models use the same two hypotheses and compare their entailment logits.
The runner evaluates every shared passage and records precision, recall, F1,
false positives, raw decisions, model revision, and warmed latency.

```sh
python -m ai.benchmarks.political --candidate lexical --output lexical.json
python -m ai.benchmarks.political --candidate bart --output bart.json
python -m ai.benchmarks.political --candidate deberta --output deberta.json
```

Model runs require CPU PyTorch, Transformers 4.57, SentencePiece, and
download access or cached weights. Download and model initialization are
outside the timed section. This small development dataset includes
authored fixtures and may inform a follow-up evaluation with held-out,
independently labeled material.

- [BART MNLI model card](https://huggingface.co/facebook/bart-large-mnli)
- [DeBERTa zero-shot model card](https://huggingface.co/MoritzLaurer/deberta-v3-base-zeroshot-v1.1-all-33)

## Observed CPU results

| Candidate | Precision | Recall | F1 | False positives | Median ms per passage |
| --- | ---: | ---: | ---: | ---: | ---: |
| [lexical](political-lexical-run.json) | 0.917 | 0.917 | 0.917 | 1 | 0.003 |
| [bart](political-bart-run.json) | 0.909 | 0.833 | 0.870 | 1 | 1007.118 |
| [deberta](political-deberta-run.json) | 1.000 | 0.583 | 0.737 | 0 | 307.838 |

The scores describe 20 development passages. Keep the lexical control in
the next comparison and include ambiguous nonpolitical uses of election
terms. Use an independently labeled test set before selecting a model.
