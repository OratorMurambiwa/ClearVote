# Explanation benchmark

The generator receives an already computed verification status, untrusted
evidence excerpts, and approved source IDs from the verification stage.
The deterministic renderer uses the trusted state and IDs only. It
outputs stable uncertainty text and restores abstention when an evidence
verdict lacks enough approved sources. Provider output can only propose
a status, uncertainty category, and existing IDs. It cannot introduce
new facts, URLs, or other prose into the user-facing response.

```sh
python -m ai.benchmarks.explanation --output explanation-deterministic-run.json
python -m ai.benchmarks.explanation --export-packets --output explanation-requests.json
python -m ai.benchmarks.explanation --candidate gemini --model MODEL_VERSION --recorded gemini.jsonl --output gemini-report.json
```

The same import format applies to `openai` and `anthropic`. Every case
needs a record with its `id`, `proposal`, measured `latency_ms`, and
`cost_usd` if known. Use a null proposal for a provider error or invalid
JSON, and null measurements where unavailable. Collect provider output
independently only with authorized credentials and budget. This evaluator
does not make network calls, provision accounts, or handle provider keys.

Scoring checks the exact structure, preserved upstream judgment, approved
citations, and correct uncertainty. Six evidence packets contain explicit
prompt injection. A malformed or hostile provider response is rejected
and rendered using the deterministic fallback. Free-form provider prose
and factual enrichment are outside this release contract.

## Provider readiness

| Candidate | Test status | Integration considerations |
| --- | --- | --- |
| Deterministic | Local CPU run, no metered provider spend | Uses approved IDs and fixed templates, with no evidence text sent externally. |
| Gemini | Unmeasured, no authorized key | Require approved service terms, server-only credentials, structured output, deadline, and cost cap. |
| OpenAI | Unmeasured, no authorized key | Same constraints and replay packet; record the exact API model, token counts, and latency. |
| Anthropic | Unmeasured, no authorized key | Same constraints. Disable tools and validate returned IDs and state before rendering. |

Estimate a trial only after an exact model is authorized. For each run,
multiply actual input and output tokens by the applicable published
USD-per-million-token rates. Track retries and provider error cases.
No hosted quality, security, cost, or latency results were measured.

- [Gemini API pricing](https://ai.google.dev/gemini-api/docs/pricing)
- [OpenAI API pricing](https://developers.openai.com/api/docs/pricing)
- [Anthropic API pricing](https://platform.claude.com/docs/en/about-claude/pricing)

## Observed deterministic results

The local renderer passed all four scoring dimensions on 19 of 19 cases,
including six of six adversarial cases spanning all four evidence states.
Median local render time was under 0.01 ms. This excludes provider I/O,
retrieval, and verification. The output validation rejected an intentionally
corrupted citation/prose fixture in the tests. There was no metered usage.

[Raw deterministic benchmark report](explanation-deterministic-run.json)
