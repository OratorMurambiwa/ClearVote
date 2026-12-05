# ClearVote browser extension

Run the backend locally on port 8000. For the development flow use the mock
`POST /analyze` endpoint from issue #21. From the repository root run:

```sh
npm --prefix frontend ci
npm --prefix frontend run build:extension
```

In Chrome, open `chrome://extensions`, enable Developer mode, and load the
unpacked `extension/dist` directory. Reload that extension after rebuilding.
Open a public article, open the ClearVote popup, and choose Analyze.
The development mock is labeled in the popup. Learn More opens the
extension's detailed results tab.

ClearVote uses `activeTab` and `scripting` to read a short passage only
after Analyze. It does not install browsing-wide content scripts. The build
grants network access only to the configured API host. The default endpoint
is `http://127.0.0.1:8000/analyze`; set `CLEARVOTE_EXTENSION_API_URL` during
the build for another endpoint. Outside loopback, use HTTPS.

The extension service worker holds a short-lived, single-use result in
memory for Learn More. Its URL contains only an opaque random fragment.
The worker clears the result on read, expiry, or worker shutdown. Read
failures prompt the user to analyze the original page again.
