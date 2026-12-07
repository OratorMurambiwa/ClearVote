# ClearVote browser extension

Start the [backend](../backend/README.md) on port 8000. From the repository root:

```sh
npm --prefix frontend ci
npm --prefix frontend run build:extension -- --mode development
```

In Chrome, open `chrome://extensions`, turn on **Developer mode**, choose
**Load unpacked**, and select `extension/dist`. Open a public article, open
ClearVote, and choose **Analyze**. **Learn More** opens the extension's
detailed results tab. Reload the extension after rebuilding and refresh
the article to verify the current build.

Use `--mode testing` for isolated browser tests with a fixture backend.
Development and testing default to `http://127.0.0.1:8000/analyze` and can
display a clearly labeled mock result. A production build requires
`CLEARVOTE_API_URL` set to the deployed HTTPS `/analyze` URL and rejects
development mock results. Set the variable in the process environment or
in the frontend's local Vite environment files.

The extension uses `activeTab` and `scripting` to read a short passage on
user action. Its generated manifest grants only the selected API scheme
and hostname. Chrome host patterns do not constrain ports or individual
paths. The client sends requests to the exact configured endpoint.
Learn More transfers the result through one-use extension worker memory.
The results URL contains only a temporary random fragment.

For debugging, inspect the popup's Developer Tools and the extension
card's **Errors** panel. Use a public fixture page and keep captured text out of logs.
