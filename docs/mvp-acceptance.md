# Milestone 2 MVP acceptance audit

Audit against the [Milestone 2 definition](milestone-2.md),
[Analyze contract](api-contract.md), and [privacy research](../research/privacy-ethics.md).
PASS denotes the stated verification scope. BLOCKED means required evidence
or approval is unavailable. FAIL means an unmet release criterion was
confirmed. The current product is a local, fixture-verified MVP candidate.

## Functional and deployment

| Criterion | Status | Evidence or remaining action |
| --- | --- | --- |
| Extension package installs and loads locally | PASS | Playwright loads `extension/dist` and reads the MV3 popup and worker. Native toolbar activation and store review remain separate checks. |
| Safe bounded visible extraction | PASS | The browser fixture tests hidden/form content, bounded selected text, and a percent-encoded private path. Pattern exclusions are limited. |
| Political/check-worthy claim identification | PASS | Backend tests cover non-civic, opinion, sensitive, and factual claims. Independent quality gates are separate. |
| Structured contract and all seven result states | PASS | Backend and browser fixtures assert all seven statuses through the real endpoint, frontend, and packaged popup. |
| Warning, dismissal, Learn More and result details | PASS | Browser keyboard dismiss, one-use handoff, claim/assessment/explanation, attribution, dates, and source link checks. |
| Network failure, timeout, retry, expiry | PASS | Browser network abort and HTTP 504 fixtures, backend deadline/busy tests, and TTL/one-use extension tests. |
| Local production-shaped configuration | PASS | Pinned dependency smoke and native health/readiness checks. HTTPS-configured frontend and extension build checks. |
| Docker image build and Linux operating limits | BLOCKED | Docker is unavailable on the local host. Build and run the [deployment commands](deployment.md) on an authorized Linux runner. |
| Deployed backend and HTTPS end-to-end | BLOCKED | No authorized deployment account. The hosted URL, TLS, deployed CORS, health, and claim flow remain to be tested. |
| Authenticated provider verification | BLOCKED | No approved provider credentials. Acceptance requires a small authorized live run, separate from fixture evidence. |
| Backend, AI, frontend, extension, and browser regressions | PASS | See the commands in [local development](local-development.md) and the combined run recorded below. |
| CI includes new checks | PASS | Workflow discovers backend and AI tests, verifies both builds, and runs the installed Chromium fixture suite. Hosted execution remains a check on the PR. |
| Stacked PR conflicts and review order | PASS | See [merge rehearsal and order](merge-order.md). Human reviewers retain approval authority. |

## UX and accessibility

| Criterion | Status | Evidence or remaining action |
| --- | --- | --- |
| Keyboard, retry, focus, and warning dismissal | PASS | Browser tests verify keyboard submit, focus on popup results, retry, Escape dismissal, and source-link navigation. |
| Screen-reader labels and live status semantics | PASS | Accessible textbox name/description, main landmark, status and alert assertions. |
| Manual assistive-technology walkthrough | BLOCKED | An actual screen-reader session and native Chrome toolbar review remain to be completed. |
| Contrast, responsive results, light/dark | PASS | Automated contrast checks on representative source-link, label and badge text reach 4.5:1. Results fit at 320 px; website tested at 360 px. Full visual/accessibility certification is outside these checks. |
| Loading, error, and uncertainty language | PASS | Component/endpoint tests and browser retry show distinct loading, unavailable and unresolved states. |
| No warning from related evidence alone | PASS | Related-only results stay in popup context. Dedicated warning requires an exact attributed match or conflicting evidence with sources. |
| Public warning precision | FAIL | Earlier small civic holdout produced false-confident NLI results. Disable model-only warnings and meet independent release thresholds before a public pilot. |

## Security, privacy, and reliability

| Criterion | Status | Evidence or remaining action |
| --- | --- | --- |
| Minimal permissions and explicit user action | PASS | Generated MV3 manifest uses activeTab and scripting with one API host. Tests inspect permissions and exercise user-triggered analysis. |
| Private-page exclusions and minimization | PASS | Structural, decoded-path and credential-query checks plus backend heuristics. Automated tests cover representative examples. |
| Comprehensive sensitive-page detection | FAIL | Heuristics cannot establish whether all pages are public. Document this limit and validate a stronger pre-transmission review flow before broad release. |
| HTTPS and server-only secrets | PASS | Production configs reject HTTP and credentials in URLs; builds inject the endpoint and mock policy only. Test secret canaries are absent from artifacts. Live TLS remains blocked. |
| No analyzed passage in URLs or permanent app store | PASS | Browser handoff verifies no passage in the address. Worker memory expires and no storage permission or persistent history exists. |
| No political-affiliation profiling | PASS | Static review found no identity linkage, political profiles, or browsing-history store. |
| Untrusted text stays data | PASS | Fixed rendering, validated source links, provider timeout fixtures and prompt-injection tests. Untrusted text cannot issue tool instructions. |
| Rate and resource limits | PASS | Global rolling budget, 32 KiB body cap, ingest timeout, server concurrency limit, single analysis slot and structured overload tests. |
| Multi-instance abuse protection and usage accounting | BLOCKED | The budget is per process. A deployed proxy policy and provider quota validation are required before multi-instance public traffic. |
| Minimal logs and retention plan | PASS | Code logs only status and duration. The privacy draft defines seven-day maximum and deletion rules. |
| Actual host/provider logging and traffic retention | BLOCKED | Must verify approved hosting settings, provider terms, and deletion operations before release. |
| No fabricated citations or unsupported verdicts | PASS | Production rejects mock output, exact matches retain attribution, unresolved results abstain, and supporting/conflicting states require trusted adjudication. |
| Exact vs related and publisher attribution | PASS | Normalizer tests vary date/negation. Browser tests confirm the related result omits the original rating. |
| Independent evaluation and threshold freeze | BLOCKED | Require blind adjudication, documented holdout, and agreed false-warning / abstention thresholds before enabling new decision paths. |

## Combined verification

A disposable worktree incorporating the outstanding benchmark branches
passed 42 backend, 31 AI, 26 frontend, four extension, and two Chromium
tests. Lint and both testing and production builds passed. The production
manifest contained only the configured fixture HTTPS hostname, and a
synthetic secret canary was absent from the production artifacts.
Local documentation paths and anchors and CI YAML structure were checked.

## Follow-up issues

- [#83](https://github.com/OratorMurambiwa/ClearVote/issues/83) tracks
  local preview and redaction before sending a captured passage.
- [#84](https://github.com/OratorMurambiwa/ClearVote/issues/84) tracks
  coordinated limits and retention checks for a deployed public service.
- Authenticated provider tests, independent annotations, and warning release
  thresholds remain on the existing deployment and benchmark work.

## Ready documentation

| Deliverable | Status | Location |
| --- | --- | --- |
| Getting Started and complete local setup | PASS | [Root README](../README.md#getting-started) and [local development](local-development.md). |
| Deployment and troubleshooting | PASS | [Deployment guide](deployment.md) and [troubleshooting](local-development.md#troubleshooting). |
| Architecture and demo | PASS | [Architecture](architecture.md) and [fixture/public demo walkthrough](demo.md). |
| Privacy disclosure draft | PASS | [Disclosure draft](privacy-disclosure-draft.md), pending owner and provider approval. |
| Known limitations and final MVP checklist | PASS | FAIL and BLOCKED rows in this report. |

**Release disposition: BLOCKED.** Hosted operation, privacy signoff,
independent quality thresholds, and manual assistive-technology checks
remain open.
