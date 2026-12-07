# Google Fact Check search adapter

Enable the Google Fact Check Tools API for the backend's Google Cloud
project. Configure a restricted API key in the backend process as
`CLEARVOTE_GOOGLE_FACT_CHECK_API_KEY`. Keep it out of frontend builds,
source control, and logs. The adapter uses Google's API-key header and
sends only a short, extracted factual claim. The provider requires the
claim query in its HTTPS request URL. Do not log those outbound URLs.

`GoogleFactCheckClient().search(claim)` returns the first page of
normalized publisher reviews. Each entry includes the reviewed claim,
the original review URL, and title, publisher, original rating, and dates
where available. The caller still needs to determine whether a returned
review applies to the exact analyzed claim. An empty list means the search
found no reviews. The adapter assigns no credibility or truth verdict.

`FactCheckError.reason` distinguishes absent configuration, authentication,
rate limits, deadlines, malformed data, and provider availability. The
transport uses a five-second timeout by default, closes each connection,
and never follows provider redirects. The adapter is synchronous. Call it
from a worker thread if integrating with an async analysis service.

Run the mock-transport tests from the repository root:

```sh
python -m unittest backend.tests.TestGoogleFactCheckClient -v
```

The adapter is independent of the mock analyze route. Provider selection
and integration into the real analysis pipeline are separate work.

- [Google Fact Check Tools claims.search](https://developers.google.com/fact-check/tools/api/reference/rest/v1alpha1/claims/search)
- [Google Claim and ClaimReview schemas](https://developers.google.com/fact-check/tools/api/reference/rest/v1alpha1/claims)
- [Google API key header](https://docs.cloud.google.com/apis/docs/system-parameters)
