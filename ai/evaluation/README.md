# Shared evaluation fixtures

The development set contains 20 short passages and 17 claim/evidence pairs.
It mixes authored fixtures and source-backed U.S. civics examples. The
`origin` and `source_url` fields distinguish the two. The latter use
paraphrases of the National Archives [Electoral College FAQ](https://www.archives.gov/electoral-college/faq).
Synthetic excerpts represent neither actual public records nor provider output.
The labels are starter annotations pending independent team review.

Use the passage IDs for `political` and `check_worthy` classification.
Political content concerns public governance or elections. Check-worthy
means there is a factual assertion that can be evaluated, even if it
concerns a nonpolitical topic. Opinions, questions, and predictions are negative.

Use pair IDs for `matching` and `verification`. Relevance asks whether
the evidence addresses the same claim, including its entity and time.
Verification labels describe the relationship of the supplied evidence
to the claim. `insufficient` represents missing support for an assessment.
`conflicting` means the supplied evidence includes incompatible accounts.

## Score a candidate

Write a JSONL file with one object per ID. Use booleans for classification,
finite numeric scores for matching, and `supported`, `refuted`,
`insufficient`, or `conflicting` for verification. Higher matching scores
rank first, with ID order breaking ties. Example line for political detection:

```json
{"id":"text-01","prediction":true}
```

From the repository root, run:

```sh
python -m ai.evaluation.score political predictions.jsonl --candidate "model@version"
python -m ai.evaluation.score matching retrieval.jsonl --candidate "model@version" --k 2
python -m unittest discover -s ai -p 'Test*.py' -v
```

The scorer requires a prediction for every ID, so candidates share a
denominator. It reports accuracy, per-label precision, recall, F1 and
false positives, plus macro F1. Verification adds correct abstentions and
incorrect supported/refuted answers. Ranking reports mean reciprocal rank,
Precision@K and Recall@K across claims with relevant evidence. Precision
uses the smaller of K and the number of candidates for that claim.

Keep the raw prediction file and record model revision, configuration,
threshold, latency and cost outside the score report. Use this set for
development and smoke comparisons. Before choosing a provider, use a
separately labeled held-out set, keep examples with the same group
together, and document any external dataset version and reuse terms.
