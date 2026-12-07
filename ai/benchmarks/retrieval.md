# Live retrieval benchmark

GDELT DOC ArtList and Tavily basic search receive the same three short,
source-backed civic claims from the shared development set. The harness records
top-five normalized links, result coverage, and wall-clock request time. It
does not fetch full articles. GDELT uses a three-month window and waits six
seconds between calls. Tavily uses its general search defaults. These search
windows and indexing scopes may affect observed coverage.

```sh
python -m ai.benchmarks.retrieval --provider gdelt --provider tavily --output retrieval-results.json
```

Set `TAVILY_API_KEY` in the benchmark environment for an authorized run.
GDELT uses a public endpoint without a configured key. Tavily basic search
consumes one API credit per call. Confirm current plan limits and dollar
pricing in the provider account before estimating cost. The harness
distinguishes provider errors from successful empty queries. Use the #32
annotation protocol to measure relevance and recency of returned evidence.

- [GDELT DOC API options](https://blog.gdeltproject.org/gdelt-doc-2-0-api-debuts/)
- [Tavily search API and credit accounting](https://docs.tavily.com/documentation/api-reference/endpoint/search)

## Observed availability

The December 6, 2026 attempt returned two HTTP 429 responses and one
transport failure from GDELT. The median failed-attempt time was 11.62 s.
Tavily was skipped because no authorized key was configured. Coverage and
relevance are unmeasured for both providers. The raw availability report is
in [retrieval-run.json](retrieval-run.json). GDELT's rate limiting warrants a
repeat with a lower request cadence before making a provider choice.

## Published limits and pricing

| Provider | Request limits | Incremental provider cost |
| --- | --- | --- |
| GDELT | Public endpoint. The observed HTTP 429 responses do not establish an account-specific quota. | No account or billing key was needed for this public probe. |
| Tavily | Published standard limits are 100 requests/minute for development keys and 1,000 for production keys. Account limits may differ. | One credit per basic search. The published pay-as-you-go rate is US $0.008 per credit, so this three-query run would use 3 credits or approximately US $0.024 on that plan. |

Pricing and limits were checked on December 6, 2026. No Tavily credits were used in this run.

- [Tavily rate limits](https://help.tavily.com/articles/3240802908-rate-limits)
- [Tavily pricing](https://www.tavily.com/pricing)
