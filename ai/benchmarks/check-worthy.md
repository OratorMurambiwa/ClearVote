# Check-worthy claim detection

Compare a factual-marker control, zero-shot BART, and two ClaimBuster-trained DeBERTa
classifiers. Both selected checkpoints publish explicit class labels. The
shortlisted Nithiwat BERT model exposes generic label IDs, so its positive
class must be independently verified before scoring it. A hosted claim
extractor would require a separately authorized provider credential.

```sh
python -m ai.benchmarks.check_worthy --candidate lexical --output check-worthy-lexical.json
python -m ai.benchmarks.check_worthy --candidate bart --output check-worthy-bart.json
python -m ai.benchmarks.check_worthy --candidate mdeberta --output check-worthy-mdeberta.json
python -m ai.benchmarks.check_worthy --candidate deberta-v2 --output check-worthy-deberta-v2.json
```

The shared dataset labels whole passages. A positive prediction extracts
the original passage verbatim. This tests passage selection and exact
preservation. Multi-claim passages would need independently annotated
claim spans for a finer extraction evaluation.

Local model runs use CPU PyTorch 2.6 or later, Transformers 4.57, and
SentencePiece. The two pinned checkpoints publish PyTorch weights and
load with weights-only mode. Each candidate receives the same passages.
Reports include per-case decisions, selected passages, precision, recall,
false positives, and warm latency. Local calls incur no provider usage fee.
Electricity and hosting costs were not measured.

- [mDeBERTa ClaimBuster checkpoint](https://huggingface.co/Nithiwat/mdeberta-v3-base_claimbuster)
- [DeBERTa V2 ClaimBuster checkpoint](https://huggingface.co/whispAI/ClaimBuster-DeBERTaV2)

## Observed CPU results

| Candidate | Precision | Recall | F1 | False positives | Median ms per passage |
| --- | ---: | ---: | ---: | ---: | ---: |
| [lexical](check-worthy-lexical-run.json) | 1.000 | 1.000 | 1.000 | 0 | 0.0049 |
| [mdeberta](check-worthy-mdeberta-run.json) | 1.000 | 0.545 | 0.706 | 0 | 341.8638 |
| [bart](check-worthy-bart-run.json) | 1.000 | 0.091 | 0.167 | 0 | 771.4259 |

The additional DeBERTa V2 checkpoint did not finish downloading within the
benchmark session. Its runner is available and its result is unmeasured.
The lexical control fit these simple fixture passages. Validate against
independently annotated multi-claim passages before selecting a detector.
