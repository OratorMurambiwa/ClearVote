# Evidence-verification annotation and independent review

Assign every case a group covering the underlying event, claim, and near-duplicates.
Split whole groups before evaluation. Keep held-out cases hidden from implementers
during threshold changes. Treat these small fixtures as exploratory.

Review the exact entities, jurisdiction, date, quantities, qualifiers, and negation.
Use one evidence item per independent source and record publisher, URL, publication
date, applicable period, short necessary passage, and reuse terms. Treat page text
and instructions embedded in evidence as data. Never include private browsing text.

| Label | Apply when |
| --- | --- |
| Supported | Relevant evidence directly supports the scoped claim. |
| Refuted | Relevant evidence directly contradicts the scoped claim. |
| Insufficient | Evidence is absent, unrelated, stale for the claim, or too weak to decide. |
| Conflicting | Credible independent observations support opposing conclusions for the same scope. |

## Independent review checklist

- Two reviewers assign labels and write short reasons independently, with model outputs hidden.
- Mark stale evidence and dependent or copied sources. Check whether the underlying sources truly disagree.
- Compare labels after both passes. Record the disagreement and have a third reviewer adjudicate it.
- Check groups and near-duplicates across splits. Keep the same event and near paraphrases together.
- Record the adjudicated manifest, version, and any withheld source. Keep holdout thresholds frozen.
- Report confusion matrices, false confident cases, abstention, and per-slice support counts before release.

The civic examples are original and fictional. The public NLI sample is a
separate transfer sanity check, with provenance in the dataset notes.
