# ClearVote browser extension


## Prerequisites

- Google Chrome with access to Developer mode.
- Node.js and npm, plus a local clone from the [root setup guide](../README.md#getting-started).
- The [local backend](../backend/README.md) running on port 8000. The development mock requires no API keys.

## Install and verify

From the repository root, build the extension.

```sh
npm --prefix frontend ci
npm --prefix frontend run build:extension
```

1. Open `chrome://extensions` and turn on **Developer mode**.
2. Choose **Load unpacked** and select `extension/dist`.
3. Open Chrome's Extensions menu and select **ClearVote**. Pin it for easier access.
4. Open a public HTTP or HTTPS article, reopen the popup, and choose **Analyze**.
5. Confirm the mock result is labeled and choose **Learn More** to open its results tab.

## Reload and troubleshoot

After editing the extension, rebuild it, click **Reload** on its card in
`chrome://extensions`, and reopen the popup. If loading fails, confirm that you
selected `extension/dist` and check the card's **Errors** button. To see popup
logs, right-click the popup and choose **Inspect**. Chrome internal pages are
excluded. A public page without visible article content may yield no passage.
Visibility filters reduce what is collected; use public pages for testing.

## Permissions and handoff

ClearVote uses `activeTab` and `scripting` to read a short passage only
after Analyze. It does not install browsing-wide content scripts. The build
grants network access only to the configured API host. The default endpoint
is `http://127.0.0.1:8000/analyze`; set `CLEARVOTE_EXTENSION_API_URL` during
the build for another endpoint. Outside loopback, use HTTPS.

The extension service worker holds a short-lived, single-use result in
memory for Learn More. Its URL contains only an opaque random fragment.
The worker clears the result on read, expiry, or worker shutdown. Read
failures prompt the user to analyze the original page again.

## Local browser regression

With the mock backend running, build the extension and execute the Chromium
test from the repository root. Install Playwright in a disposable tooling
directory if it is unavailable locally. Set `CLEARVOTE_PLAYWRIGHT_MODULE`
to that installation's `node_modules/playwright` path and, if used,
`PLAYWRIGHT_BROWSERS_PATH` to the matching browser directory.

```sh
node --test frontend/tests/browser/LocalFlow.test.cjs
```

The test opens the popup document directly while the local article tab is
active. It uses the real extension APIs and local backend for the mock
analysis. A separate browser fixture exercises timeout, retry, warnings,
and source rendering. The test does not exercise Chrome's toolbar button.
