import assert from "node:assert/strict";
import { after, test } from "node:test";
import { createElement } from "react";
import { renderToStaticMarkup } from "react-dom/server";
import { createServer } from "vite";
import { parse_result } from "../src/api/AnalyzeResult.ts";

const vite = await createServer({ server: { middlewareMode: true, ws: false }, appType: "custom" });
after(() => vite.close());
const { default: ResultsDetails } = await vite.ssrLoadModule("/src/components/ResultsDetails.tsx");

test("renders claim, assessment, explanation, and attributed evidence", () => {
    const state = parse_result({
        claim: "The council approved the budget.", status: "CONFLICTING_EVIDENCE",
        assessment: "Available records disagree.", explanation: "The records list different dates.",
        sources: [{
            title: "Council records", publisher: "City Clerk", published_date: "2026-10-10",
            snippet: "The budget vote was recorded.", url: "https://example.org/records",
        }],
    });
    const html = renderToStaticMarkup(createElement(ResultsDetails, { state }));
    for (const value of ["The council approved", "Available records disagree", "different dates",
        "Conflicting evidence", "Council records", "City Clerk", "2026-10-10", "budget vote"]) {
        assert.ok(html.includes(value), value);
    }
    assert.match(html, /href="https:\/\/example.org\/records"/);
    assert.match(html, /<main[^>]*>/);
});

test("renders mock, absent claim, and missing-handoff feedback explicitly", () => {
    const mock = renderToStaticMarkup(createElement(ResultsDetails, {
        state: parse_result({
            claim: null, status: "NOT_ENOUGH_EVIDENCE", assessment: "Mock result for development.",
            explanation: "No evidence was retrieved.", sources: [],
        }),
    }));
    assert.doesNotMatch(mock, /Analyzed claim/);
    assert.match(mock, /Mock result for development/);
    assert.match(mock, /No sources were returned/);
    const error = renderToStaticMarkup(createElement(ResultsDetails, {
        state: { kind: "error", message: "Result expired." },
    }));
    assert.match(error, /role="alert"/);
    assert.match(error, /Result expired/);
    assert.doesNotMatch(error, /Evidence sources/);
});
