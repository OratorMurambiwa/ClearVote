# Provisional live retrieval

Tavily basic search is an opt-in comparator. The earlier retrieval benchmark
could not measure its coverage or relevance. The adapter is disabled by
default. Configure its key only in the backend process as `TAVILY_API_KEY`.
Only bounded claim text is sent. Requests use a fixed HTTPS endpoint, cannot
follow redirects, and distinguish empty results from service failures.
The router owns the overall deadline. Rate limits are surfaced without retry.
No authenticated request was made during implementation.
