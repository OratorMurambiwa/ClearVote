# ClearVote demo walkthrough

## Reproducible local fixture verification

This walkthrough uses the actual FastAPI analysis route and production
pipeline behind local fixture providers. The claims, publisher names and
review URLs in the fixture are fictional. An explicit opt-in is required,
and the fixture app rejects production or mock analysis mode. The
deployment image excludes it.

Install backend requirements and Node 24 dependencies. Build the testing
package, then start the fixture app in a separate terminal.

```sh
python -m pip install -r backend/requirements.txt
npm --prefix frontend ci
npm --prefix frontend run build:extension -- --mode testing
CLEARVOTE_BROWSER_FIXTURES=1 python -m uvicorn backend.tests.BrowserFixture:app --port 8000
```

In PowerShell, set `$env:CLEARVOTE_BROWSER_FIXTURES='1'` before starting
Uvicorn. Ensure `CLEARVOTE_ENABLE_MOCK_ANALYSIS` is unset. Install browser
tooling outside the source tree. In a POSIX shell:

```sh
tool_dir="$(mktemp -d)"
npm install --prefix "$tool_dir" playwright@1.65.2
node "$tool_dir/node_modules/playwright/cli.js" install chromium --no-shell
export CLEARVOTE_PLAYWRIGHT_MODULE="$tool_dir/node_modules/playwright"
```

On Windows use an absolute temporary directory with `npm install --prefix`
and set `$env:CLEARVOTE_PLAYWRIGHT_MODULE` to its `node_modules/playwright`
directory. Then run:

```sh
node --test frontend/tests/browser/LocalFlow.test.cjs
```

It covers all seven API result states, publication metadata and source
links, one-use results, warning dismissal, network failures, timeout
responses, retry, narrow layout, and both themes. The automation opens
the popup document while a fixture article is active. It does not click
Chrome’s native toolbar.

## Manual demo

1. For real provider mode, start the regular backend. Verify `/ready`
   reports evidence mode. Use an authorized provider key only if approved.
2. Load `extension/dist` unpacked from Chrome’s extension manager. Open
   a public page with a short article paragraph. Select **Analyze**.
3. Inspect the status and assessment. Choose **Learn More**, review
   attribution and original links, and demonstrate that reloading the
   results tab does not replay the handoff.
4. Try again after a timeout or with the provider disabled. A missing
   provider should be distinguishable from a successful empty lookup.
5. For deployed mode, use the production HTTPS build and the
   [deployment runbook](deployment.md). Record hosted results separately.

## Public claims for authorized testing

These public statements are prompts for checking retrieval behavior.
They do not guarantee a matching review or a particular application outcome.

- The Electoral College determines the winner of a U.S. presidential election.
- If no candidate wins an electoral majority, the House selects the president from the top three electoral vote recipients.
- The Senate selects the vice president in a U.S. contingent election.

The [National Archives Electoral College FAQ](https://www.archives.gov/electoral-college/faq)
provides source context. The current live provider has not been used to
verify the examples in this walkthrough.
