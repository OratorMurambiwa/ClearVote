# Backend tool compatibility — issue #10

Assessment started October 29, 2026. **Partial findings; not ready to close #10.**

## Baseline and scope

Main at `ee6e2ca` includes the Python 3.11+ FastAPI and Uvicorn scaffold merged in [PR #54](https://github.com/OratorMurambiwa/ClearVote/pull/54), including `GET /health` and environment configuration. The reproducible check below imports the actual application. The production requirements are unpinned. The mock analyze endpoint, CORS and structured failures, and Google adapter are separate work in [PR #60](https://github.com/OratorMurambiwa/ClearVote/pull/60), [PR #61](https://github.com/OratorMurambiwa/ClearVote/pull/61), and [PR #68](https://github.com/OratorMurambiwa/ClearVote/pull/68).

Compatibility means the tool can be called from this backend with manageable dependencies and failure handling. Retrieval quality, model accuracy, latency, and cost comparisons belong to the dedicated benchmarking issues. Passing a fixture does not verify real credentials, quotas, provider responses, or deployment suitability.

## Findings and recommendation

| Candidate | Integration and dependencies | Evidence so far | Complexity / limitation | Recommendation |
|---|---|---|---|---|
| Google Fact Check | [PR #68](https://github.com/OratorMurambiwa/ClearVote/pull/68) uses a synchronous HTTPS client with a server-side API-key header; no Google SDK required | HTTPX shape/failure fixtures and #68 mocked adapter tests pass; authenticated call pending | Low adapter effort; nested reviews, pagination, missing fields, no match and service failures need separate handling | First fact-check integration (#30), conditional on live access |
| GDELT DOC | Async HTTPX GET; JSON article-list mode | Original request returned HTTP 429; [PR #69](https://github.com/OratorMurambiwa/ClearVote/pull/69) recorded two 429s and one transport failure | Low HTTP effort, medium query/normalization effort; endpoint availability and non-JSON errors need handling | Keep as candidate, not selected as reliable fallback yet |
| Tavily | `tavily-python`, `AsyncTavilyClient`; alternatively HTTPX REST | Installed alongside FastAPI; async search symbol imports; authenticated call pending | Low/medium; SDK adds dependencies, quotas and response fields need live checks | Compare with GDELT in #31/#32 before selecting |
| MiniLM / E5 / BGE embeddings | `sentence-transformers` plus PyTorch/Transformers | All three loaded on CPU and produced finite normalized 384-dimensional vectors; exact revisions in embedding-results.json | Medium; model downloads, token limits, batch sizes and memory per worker. E5 requires query/passage prefixes; BGE has retrieval instruction guidance | All three run on CPU. [PR #72](https://github.com/OratorMurambiwa/ClearVote/pull/72) reports E5 leading the eight-claim development ranking with precision@1 of 0.875 and MRR of 0.938; keep MiniLM as a smaller comparator |
| Political detection / NLI | Transformers/PyTorch; some DeBERTa tokenizers may need SentencePiece | [PR #71](https://github.com/OratorMurambiwa/ClearVote/pull/71) ran BART MNLI and zero-shot DeBERTa for political-content classification on CPU; the lexical control had the highest F1 on the development fixtures | Medium/high; tokenization, label mappings, truncation and model memory must be checked per checkpoint | Retain the recorded revisions and evaluate independently labeled passages before model selection |
| spaCy + rules | `spacy` and a separately installed language pipeline if required | Documentation review only | Medium; rules baseline does not establish check-worthiness | Retain as inexpensive baseline for #34 |
| BERT/mDeBERTa ClaimBuster | Need exact checkpoint IDs, licenses and supported loading code | [PR #73](https://github.com/OratorMurambiwa/ClearVote/pull/73) ran ClaimBuster mDeBERTa and BART as a zero-shot comparator | mDeBERTa had 1.000 precision and 0.545 recall on fixture passages; an additional checkpoint download did not finish | Confirm terms, labels and span-level quality before selection |
| Gemini Flash / GPT-4.1 mini / Claude Haiku | Hosted API via provider SDK or HTTP; credentials and exact model IDs required | Not executed; no credentials/budget available | Medium; structured JSON validation, evidence grounding, timeouts, quotas, privacy and model availability | Defer selection to #38; do not create all accounts now |
| Brave / Exa / NewsAPI | REST or SDK with provider credentials | Not executed; secondary candidates in existing research | More provider-specific quotas, terms and adapters | Defer unless primary candidates fail |

Keep FastAPI and separate optional model dependencies. Async HTTP clients suit additional retrieval providers; run the synchronous Google adapter in a bounded worker when integrating it into an async route. [PR #70](https://github.com/OratorMurambiwa/ClearVote/pull/70) separates unavailable providers from successful empty results. Live retrieval quality is still unmeasured.

CPU inference must not run directly in an async route's event loop. Use a bounded executor or separate inference worker and measure concurrency. Load models once per worker; additional Uvicorn workers duplicate model memory. Persist model caches on hosts that support them. A container/worker option needs comparison with hosted inference in #37/#45 before deployment is selected. Enforce finite provider timeouts, bounded retries for transient failures, response-size limits and cancellation. Provider failure must remain distinguishable from an empty result.

Normalize provider responses into the shared source contract in #41. Fact-check ratings are provider judgments; article metadata and similarity scores alone are not verification. Keep secrets and raw query URLs out of logs; provider search APIs can put queries in URLs even though the frontend sends `POST /analyze`.

## Reproduce the HTTP spike

From the repository root, create an isolated environment and install the recorded dependencies:

```bash
python3 -m venv /tmp/clearvote-compat-venv
/tmp/clearvote-compat-venv/bin/pip install -r research/compatibility/http-requirements.txt
/tmp/clearvote-compat-venv/bin/python -m research.compatibility.check_http
```

The script imports `backend.app.main:app` and checks the health response,
environment override, and OpenAPI route via ASGI. It also retains the original
mocked provider-response checks and Tavily SDK import check. The optional
`--probe-gdelt` flag sends one public query. The default skips it because
the dedicated retrieval benchmark already measured availability.

[http-results.json](http-results.json) preserves the original spike.
[http-scaffold-results.json](http-scaffold-results.json) records the actual
application run and its package versions. The locked environment is listed
in [http-requirements.txt](http-requirements.txt). Python 3.11 and the deployment
host remain unverified.

For the additional CPU embedding checks, install CPU PyTorch first, then the rest of the recorded environment:

```bash
/tmp/clearvote-compat-venv/bin/pip install torch==2.15.0+cpu --index-url https://download.pytorch.org/whl/cpu
/tmp/clearvote-compat-venv/bin/pip install -r research/compatibility/model-requirements.txt
HF_HOME=/tmp/clearvote-model-cache HF_HUB_DISABLE_PROGRESS_BARS=1 /tmp/clearvote-compat-venv/bin/python research/compatibility/check_embeddings.py
```

This downloads public models and needs disk space and outbound Hugging Face access. The script resolves and records each model revision before loading. Repeat runs resolve the then-current revision, so use the recorded revisions for a strict comparison. It checks finite normalized vectors for two synthetic texts, not retrieval quality. Timings include local conditions and are not benchmark results. Peak RSS is cumulative for the process on Linux, not isolated model memory. The combined Python environment passed `pip check`.

## Credentials: next user action

Start with Google only:

1. Sign into Google Cloud Console and select a team-owned project, or create a project approved for ClearVote.
2. In APIs & Services, enable **Fact Check Tools API**.
3. Create an API key in Credentials. Restrict it to that API; use server IP restrictions when a stable deployment IP is available. Review the console's current quotas and any billing requirements before enabling spend.
4. Store it in the backend process as `CLEARVOTE_GOOGLE_FACT_CHECK_API_KEY`, the name used by #68. Keep it out of chat, source control and extension code.
5. Tell the developer that the key is available and agree a small request limit before authenticated probes are added.

Google documents an API key for claim search. Search Console site ownership is for ClaimReview writing, which ClearVote does not need for search.

Tavily is optional next: create a team-approved account at its dashboard, obtain an API key, check the currently offered credits/limits, and store it as `TAVILY_API_KEY`. Do not enable paid usage for this assessment without a budget decision. No LLM credentials are required to continue local compatibility work.

## Remaining acceptance work

- Run authenticated Google and, if approved, Tavily probes; verify success, empty results, authorization and quota behavior without deliberately exhausting quotas.
- Verify model licenses and the label mapping for any additional ClaimBuster checkpoints.
- Validate verification-specific NLI labels and truncation separately from political classification. Reuse the existing benchmark reports and measure isolated model memory, warm/cold behavior, and concurrency on the deployment candidate.
- Check one chosen hosted LLM interface only after the team chooses a candidate and budget.
- Update this report and its recommendation, then request team review before closing #10.

## Primary sources

- [Google Fact Check setup](https://developers.google.com/fact-check/tools/api) and [claim search reference](https://developers.google.com/fact-check/tools/api/reference/rest/v1alpha1/claims/search)
- [GDELT DOC documentation](https://blog.gdeltproject.org/gdelt-doc-2-0-api-debuts/)
- [Tavily Python SDK](https://github.com/tavily-ai/tavily-python) and [onboarding](https://docs.tavily.com/)
- [Sentence Transformers installation](https://sbert.net/docs/installation.html)
- Model cards: [MiniLM](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2), [E5](https://huggingface.co/intfloat/e5-small-v2), [BGE](https://huggingface.co/BAAI/bge-small-en-v1.5), [DeBERTa NLI](https://huggingface.co/MoritzLaurer/DeBERTa-v3-base-mnli-fever-anli)
- [spaCy installation](https://spacy.io/usage)
