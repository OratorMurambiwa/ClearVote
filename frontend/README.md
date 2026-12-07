# Frontend analysis client

Use `analyze_text` from `src/api/AnalyzeClient.ts` with the configured
`/analyze` endpoint and the smallest relevant passage. Pass `on_loading`
to display pending state and an `AbortSignal` to cancel stale requests.
The request sends the passage in the JSON body and omits browser credentials.

Render the returned state by its `kind`. Evidence-bearing results retain
the original contract status. The client distinguishes conflicting evidence,
insufficient evidence, no checkable claim, and verification unavailable.
Request failures return a safe user-facing message. Invalid response shapes
and non-HTTP(S) evidence links are rejected.

Run `npm ci`, `npm test`, `npm run lint`, and `npm run build` in this
directory with Node 24. The tests use local HTTP fixtures.
