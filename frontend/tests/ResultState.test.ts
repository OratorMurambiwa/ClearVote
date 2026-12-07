import assert from "node:assert/strict";
import { after, test } from "node:test";
import { createElement } from "react";
import { renderToStaticMarkup } from "react-dom/server";
import { createServer } from "vite";

import { parse_result } from "../src/api/AnalyzeResult.ts";

const vite = await createServer({ server: { middlewareMode: true, ws: false }, appType: "custom" });
after(() => vite.close());
const { default: ResultState } = await vite.ssrLoadModule("/src/components/ResultState.tsx");

for (const [status, label] of Object.entries({
    RELEVANT_FACT_CHECK: "Relevant fact check",
    RELATED_FACT_CHECK: "Related fact check",
    SUPPORTING_EVIDENCE: "Supporting evidence",
    CONFLICTING_EVIDENCE: "Conflicting evidence",
    NOT_ENOUGH_EVIDENCE: "Not enough evidence",
    NO_CHECKABLE_CLAIM: "No checkable claim",
    VERIFICATION_UNAVAILABLE: "Verification unavailable",
})) {
    test("renders " + status, () => {
        const state = parse_result({
            claim: null, status, assessment: "Example assessment.", explanation: "Example.", sources: [],
        });
        const html = renderToStaticMarkup(createElement(ResultState, { state, on_retry() {} }));
        assert.match(html, new RegExp(label));
        assert.match(html, /role="status"/);
        assert.match(html, /Example assessment/);
        assert.equal(html.includes("<button"), status === "VERIFICATION_UNAVAILABLE");
    });
}

test("announces loading and errors and provides an available retry button", () => {
    const loading = renderToStaticMarkup(createElement(ResultState, { state: { kind: "loading" } }));
    const error = renderToStaticMarkup(createElement(ResultState, {
        state: { kind: "error", message: "Analysis failed." }, on_retry() {},
    }));
    assert.match(loading, /role="status"/);
    assert.match(loading, /aria-live="polite"/);
    assert.match(error, /role="alert"/);
    assert.match(error, /<button[^>]*>Try Again<\/button>/);
});
