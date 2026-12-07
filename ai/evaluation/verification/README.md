# Verification fixtures and provenance

- `development.jsonl` contains 12 authored civic examples for development.
- `holdout.jsonl` contains 12 separate authored civic scenarios. None of its
  scenario groups appear in development. This is an exploratory holdout with
  labels stored in the repository. It is not a blind, independently reviewed set.
- `snli-holdout.jsonl` contains 12 rows from the official SNLI test split. Its
  results are reported separately because captions and civic evidence differ.
  Some models trained on SNLI. Treat this as a transfer sanity check, not
  proof against contamination or a blind product benchmark.

Each authored civic split has three cases per label, including outdated,
unrelated, and conflicting evidence. The SNLI slice has four examples each of
entailment, neutral, and contradiction. These map to supported, insufficient,
and refuted. SNLI does not supply conflicting multi-source cases.

SNLI is the Stanford Natural Language Inference Corpus by Samuel R. Bowman,
Gabor Angeli, Christopher Potts, and Christopher D. Manning (2015).
This slice preserves the premise and hypothesis and adapts the labels and JSON
structure. It retains original test row indices. It is distributed under
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
See the [Stanford NLP dataset card](https://huggingface.co/datasets/stanfordnlp/snli)
and [original paper](https://aclanthology.org/D15-1075/).

Use the [annotation and independent review guide](annotation.md) for new
examples. Keep gold labels out of model inputs and any hosted requests.
