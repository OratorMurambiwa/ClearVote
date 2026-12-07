# Fact-check and evidence quality

Use the same public claims as the retrieval benchmark. Review each returned
URL against the exact claim, including its jurisdiction, time, quantities,
and qualifiers. Label it direct, related, or irrelevant. A related review
cannot transfer its publisher's verdict to the submitted claim.

Record one short annotation per provider, claim, and URL. Use a verified
publication date if available. For GDELT, an index timestamp is not a
publication date. These fixture values demonstrate the expected schema:

```json
{"id":"a1","provider":"gdelt","claim_id":"text-03","url":"https://example.org/example","label":"related","published_date":null}
```

```sh
python -m ai.benchmarks.evidence_quality --retrieval retrieval-results.json --annotations annotations.jsonl --as-of 2026-12-06 --google --output evidence-quality.json
```

The optional Google collection requires the backend adapter from #30 and
`CLEARVOTE_GOOGLE_FACT_CHECK_API_KEY`. The report keeps successful empty
responses, upstream failures, and unavailable providers separate. Precision
is calculated only over explicitly judged results. Repeat with working
providers, record annotation coverage, and seek a second review before
drawing conclusions on relevance or recency.

The December 6 run had zero successful retrieval queries. The output
in [evidence-quality-run.json](evidence-quality-run.json) records
unavailable precision and recency. Google collection awaits an
authorized key. There are no evidence quality rankings from this run.
