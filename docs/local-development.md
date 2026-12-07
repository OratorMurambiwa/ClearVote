# Local development

Use Python 3.11 or newer with pip, Node 24, and a recent Chrome. Run commands
from the repository root. A Python virtual environment is recommended.

```sh
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r backend/requirements-dev.txt
npm --prefix frontend ci
python -m uvicorn backend.app.main:app --reload
```

Use a second terminal to start the site or build the extension:

```sh
npm --prefix frontend run dev
npm --prefix frontend run build:extension -- --mode development
```

The site runs on port 5173 and the backend defaults to port 8000. Load
`extension/dist` unpacked. With no provider key, analyzing an eligible civic
claim returns a verification-unavailable state. Set approved keys in the
backend process only. See the [backend guide](../backend/README.md) for
the development mock flag and the [frontend modes](../frontend/README.md)
for test and production builds. Explicitly remove the mock flag before
testing the evidence path.

## Regression commands

```sh
python -m unittest discover -s backend/tests -p 'Test*.py' -v
python -m unittest discover -s ai -p 'Test*.py' -v
npm --prefix frontend run lint
npm --prefix frontend test
node --test extension/tests/*.test.cjs
npm --prefix frontend run build -- --mode testing
npm --prefix frontend run build:extension -- --mode testing
```

For browser tests, follow the [fixture walkthrough](demo.md), then also
serve the testing site using
`npm --prefix frontend run preview -- --mode testing --host 127.0.0.1 --port 5173 --strictPort`.
Run `node --test frontend/tests/browser/LocalFlow.test.cjs frontend/tests/browser/WebsiteFlow.test.cjs`.
The browser jobs use the real local HTTP route and a fixture provider. No
external search calls are expected.

## Troubleshooting

| Symptom | Check |
| --- | --- |
| Production build fails at startup | Set `CLEARVOTE_API_URL` to an absolute deployed HTTPS URL ending in `/analyze`. Use development or testing mode for loopback. |
| Popup cannot read a page | Use an article on a public HTTP(S) page. Chrome internal pages and detected private pages are intentionally skipped. Rebuild, reload the extension and refresh the page. |
| Website request blocked by the browser | Allow the website's exact origin in backend `CLEARVOTE_ALLOWED_ORIGIN` and restart the backend. Scheme and port must match. |
| Provider unavailable | Inspect `/ready` for presence flags. Verify the service's key, quota, and authorization in the provider console. Avoid logging the key or request body. |
| Analysis is busy or rate limited | Wait up to a minute and retry. The process has one analysis slot and a bounded global budget when started in production. |
| Results tab expired | Analyze the page again. The handoff is single-use and expires after 30 seconds. |
| Free service cold start | Check `/health` once and wait for it to return before opening the demo popup. |
| Fixture test hits the wrong service | Stop the existing process on port 8000. Start `backend.tests.BrowserFixture:app` with its explicit opt-in and verify `/browser-fixture` before running tests. |
