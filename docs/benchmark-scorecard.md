# ClearVote benchmark scorecard

**December 6, 2026. Provisional MVP recommendation.** Use an
authorized Google ClaimReview adapter for an attribution-first pilot
and render explanations deterministically. If an NLI model runs in the
pilot, use one bounded CPU worker and treat its score as advisory. Keep
live-evidence retrieval optional until a provider yields usable results
on the same independently reviewed claims. Start with a demo that
shows attributed evidence, explicit uncertainty, and unavailable states.
The benchmarks do not establish production readiness.

## Evidence and recommendations

| Stage | Finding and evidence level | Provisional decision and unresolved work |
| --- | --- | --- |
| Political-content detection | Preliminary CPU benchmark on 20 fixtures. Positive-class F1 was 0.917 for a lexical control, 0.870 for BART MNLI, and 0.737 for zero-shot DeBERTa. The two neural runs had median latency of about 1,007 ms and 308 ms per passage. [#33 results](https://github.com/OratorMurambiwa/ClearVote/pull/71) | Start with a cheap relevance gate or explicit user selection. Test ambiguous nonpolitical uses and report missed civic claims before tuning a deployment threshold. |
| Check-worthy claim detection | Preliminary CPU benchmark. The lexical control fit all 20 development passages. ClaimBuster mDeBERTa had 1.000 precision and 0.545 recall, while BART recall was 0.091. The task selected complete fixture passages. [#34 results](https://github.com/OratorMurambiwa/ClearVote/pull/73) | Keep a simple local control and compare mDeBERTa on independently labeled multi-claim spans. Do not infer personal political affiliation or run an automatic warning when extraction is uncertain. |
| Google Fact Check | Validated mocked normalization and error paths. The adapter preserved publisher ratings and distinguished empty results, credentials, quota failures, and timeouts. No authenticated live request. [#30 adapter](https://github.com/OratorMurambiwa/ClearVote/pull/68) · [Henry’s compatibility assessment](https://github.com/OratorMurambiwa/ClearVote/pull/58) | First candidate for published claim reviews. Require exact-claim equivalence before transferring a publisher’s assessment. Obtain a team-owned key and verify real response shapes and terms. |
| Live evidence retrieval | GDELT returned two HTTP 429s and one transport failure in the three-query run. Tavily credentials were unavailable. Evidence quality, recall, recency, and successful empty-result behavior remain unmeasured for live calls. [#31 availability](https://github.com/OratorMurambiwa/ClearVote/pull/69) · [#32 quality](https://github.com/OratorMurambiwa/ClearVote/pull/70) | Keep both behind an optional provider interface. Delay production selection until an authorized, low-cadence comparison yields independent, relevant sources. |
| Claim-to-evidence matching | Preliminary CPU run, 17 pairs across eight claims. E5 led at precision@1 0.875 and MRR 0.938. MiniLM and BGE gave precision@1 of 0.750. MiniLM used fewer parameter bytes. [#35 results](https://github.com/OratorMurambiwa/ClearVote/pull/72) | Carry E5 and MiniLM forward. Use embeddings for ranking followed by checks for entity, date, geography, quantities, and negation. A similar passage can still assess a different claim. |
| Evidence verification | Preliminary CPU results on 12 civic holdout cases. BART led at macro F1 0.742, with three false confident answers. RoBERTa and DeBERTa produced four and five, respectively. [#36 results](https://github.com/OratorMurambiwa/ClearVote/pull/76) | Gate source scope and freshness first. Abstain on stale or insufficient evidence and preserve credible conflicts. |
| Runtime and hosting | Measured locally at two Torch CPU threads. One-caller p95 was 139 ms for small DeBERTa and 370 ms for BART. Two callers worsened tail latency and throughput on this host. CUDA and hosted runtime were unmeasured. [#37 results](https://github.com/OratorMurambiwa/ClearVote/pull/75) | Use one cached model worker for the first pilot. Validate latency, capacity, and peak memory on the proposed target before paying for it. |
| Explanation generation | The deterministic renderer passed 19/19 local cases, including 6/6 with instructions embedded in evidence. Gemini, OpenAI, and Anthropic were unavailable without authorized credentials, so hosted quality and costs are unmeasured. [#38 results](https://github.com/OratorMurambiwa/ClearVote/pull/74) | Use templates with approved evidence IDs and fixed uncertainty language. Any future provider must fit the same validated output contract and data-sharing controls. |

## Batch 4 measured results

| Candidate | Civic holdout macro F1 | False confident | Correct abstentions | Median verification latency | Single-process memory |
| --- | ---: | ---: | ---: | ---: | ---: |
| BART MNLI | 0.742 | 3/12 | 1/3 | 377 ms | 1,835 MiB after verification |
| RoBERTa MNLI | 0.575 | 4/12 | 0/3 | 288 ms | 1,631 MiB after verification |
| DeBERTa small NLI | 0.450 | 5/12 | 0/3 | 144 ms | 733 MiB after verification |

All three models incorrectly refuted an unrelated holdout claim, and none
preserved the conflicting quorum reports. No candidate meets a convincing
bar for standalone model verdicts. Keep NLI advisory until scope gates
and blind review control false confident results. Use the official review's
wording for exact published matches and only show related evidence for
uncertain matches.

The original 20 passages and 17 pairs supported development comparisons.
Batch 4 added 12 authored civic development cases, 12 distinct authored
civic holdout cases, and 12 CC BY-SA SNLI test rows. The groups are split,
but the civic holdout has visible labels and lacks independent annotation.
The SNLI transfer sanity check uses a caption domain, and some candidate
models trained on SNLI. Use the annotation guide in [#36](https://github.com/OratorMurambiwa/ClearVote/pull/76)
for blind dual-labeling and adjudication before model or threshold selection.

In the separate runtime workload, cached initialization took about 4 seconds
per model. The one-caller throughput was 8.38 requests/s for small DeBERTa
and 3.16 for BART; at two callers it fell to 6.79 and 2.29. Sampled process
peaks were 748 and 1,846 MiB, respectively. These figures are model-only,
single-process measurements and exclude retrieval and network time.
Use a single-worker pilot, reserve memory for the other pipeline stages,
and test actual deployment capacity from [#37](https://github.com/OratorMurambiwa/ClearVote/pull/75).

## Proposed architecture

```mermaid
flowchart TD
    A["Extension: user requests an analysis"] --> B["FastAPI: validate and bound the passage"]
    B --> C["Extract a factual claim and its scope"]
    C --> D["Retrieval router: deadlines and provider outcomes"]
    D --> G["Google Fact Check: published reviews"]
    D --> H["Optional live evidence adapter"]
    G --> N["Normalize sources and remove duplicates"]
    H --> N
    N --> M["Rank candidates and check claim equivalence"]
    M --> V["Check scope, source independence and evidence stance"]
    V --> E["Render a deterministic explanation with approved IDs"]
    E --> R["Return the shared result or uncertainty state"]
    R --> L["Learn More: local, one-use handoff"]
```

Send the minimum passage to the backend via HTTPS. The retrieval provider
receives the extracted claim only when authorized. Google requires the query
in its upstream URL, so omit outbound query URLs, request bodies, evidence
snippets, and credentials from operational logs. Keep secrets out of the
extension. Treat all retrieved text as inert input. Retain no full-page
documents, private browsing history, or political-affiliation profiles.

## Proposed interfaces and implementation order

These are in-process interfaces. The public endpoint continues using the
existing [analysis contract](api-contract.md).

| Issue | Interface and data | Prerequisites and acceptance gate |
| --- | --- | --- |
| #40 Live retrieval adapter | `search(claim, deadline) -> ProviderOutcome` returns records and a typed outcome: success, empty, unavailable, rate-limited, or timeout. Preserve date type, source identity, and provenance. | Depends on the #31–#32 provider comparison and authorized access. Until selection, support offline fixtures and an explicit unavailable outcome. |
| #41 Evidence normalization | `normalize(provider_records) -> list[EvidenceSource]` with stable ID, safe original URL, publisher, date and its meaning, minimum snippet, provider provenance, and reviewer rating where present. | Use #30 samples and #40 interface in parallel. Deduplicate syndicated or dependent sources. Keep original publisher judgments separate from pipeline findings. |
| #42 Retrieval fallback | `retrieve(claim, deadline) -> RetrievalOutcome` combines normalized sources and per-provider outcomes under a total request deadline. | Depends on #30, #40, and #41. A provider failure cannot be counted as an empty result. Partial usable evidence must still pass equivalence and freshness checks. |
| #43 Analysis pipeline | `analyze(passage) -> AnalyzeResult` orchestrates claim selection, retrieval, ranking, equivalent-claim checks, stance, and safe explanation. | Depends on #42 and reviewed quality gates for matching and verification. Use fixed explanations and approved IDs. When reliable evidence disagrees, surface the conflict. When evidence is insufficient, abstain. |
| #44 Endpoint integration | Inject the pipeline into `POST /analyze` with bounded concurrency and safe structured errors. | Depends on #21, #22, and #43. Preserve response shape for the frontend. Keep the mock labeled and restricted to development. Verify deadline, cancellation, partial failure, and no private data in responses or logs. |

With an exact publisher match, expose the original attributed rating. With a
related match, offer context without transferring the rating. A stale or
unrelated result maps to `NOT_ENOUGH_EVIDENCE` when the provider worked.
A service outage maps to `VERIFICATION_UNAVAILABLE` or the documented
structured API failure. Use `NO_CHECKABLE_CLAIM` if extraction finds no
factual claim. Similarity and NLI scores never become public truth probabilities.

## Dependencies, cost, and release gates

- Keep Python, FastAPI, Uvicorn, and the existing Google adapter. Use one
  bounded async HTTP client for any new provider that supports async I/O.
  Offload the synchronous Google adapter and CPU inference from the event loop.
- Keep Torch, Transformers, and SentencePiece in optional model dependencies.
  Use published safetensors with pinned revisions. Keep psutil and profiling
  tools in the benchmark environment. Prefer a cached model per worker.
- Preserve the browser extension’s active-tab permission model and one-use
  results handoff. The review-stack implementation verified the local mock
  flow. Production endpoint security and deployed behavior still need testing.
- Allocate against the **$1,000 total fellowship budget**. A documented 4 GB
  Lightsail pilot compute scenario is $24/month or $72 for three months. This
  excludes taxes, domains, retrieval, and operations. Benchmark a Linux
  candidate with all selected models resident before making a commitment.
  [AWS Lightsail pricing](https://aws.amazon.com/lightsail/pricing/)
- Before public warnings, independently annotate new held-out claims and
  evidence with the verification guide from #36. Set precision, false-warning,
  abstention, and latency targets before accessing the blind test labels.
  Verify performance by date, topic, and source availability, and test failure
  messaging with users. Publish limits of the system’s verified scope.
