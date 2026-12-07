import assert from "node:assert/strict";
import test from "node:test";

import { analyze_text } from "../src/api/AnalyzeClient.ts";
import { parse_result } from "../src/api/AnalyzeResult.ts";

const endpoint = "https://api.example/analyze";
const fixture = {
    claim: "Example claim.", assessment: "Example", explanation: "Example only.", sources: [],
};

test("maps all contract statuses and preserves the result", () => {
    for (const [status, kind] of Object.entries({
        RELEVANT_FACT_CHECK: "success",
        RELATED_FACT_CHECK: "success",
        SUPPORTING_EVIDENCE: "success",
        CONFLICTING_EVIDENCE: "conflicting-evidence",
        NOT_ENOUGH_EVIDENCE: "no-evidence",
        NO_CHECKABLE_CLAIM: "no-checkable-claim",
        VERIFICATION_UNAVAILABLE: "verification-unavailable",
    })) {
        const result = { ...fixture, status, claim: status === "NO_CHECKABLE_CLAIM" ? null : fixture.claim };
        assert.deepEqual(parse_result(result), { kind, result });
    }
});

test("emits loading and posts only a bounded passage", async () => {
    const states: string[] = [];
    const result = await analyze_text("  Example   claim. ", {
        endpoint,
        on_loading: ({ kind }) => states.push(kind),
        fetcher: async (url, options) => {
            assert.equal(url, endpoint);
            assert.equal(options?.credentials, "omit");
            assert.equal(options?.redirect, "error");
            assert.equal(options?.body, '{"text":"Example claim."}');
            return Response.json({ ...fixture, status: "NOT_ENOUGH_EVIDENCE" });
        },
    });
    assert.deepEqual([...states, result.kind], ["loading", "no-evidence"]);
});

test("refuses invalid input without fetching", async () => {
    let sent = false;
    const fetcher = async () => { sent = true; return new Response(); };
    for (const text of ["   ", "a".repeat(5001)]) {
        assert.equal((await analyze_text(text, { endpoint, fetcher })).kind, "error");
    }
    assert.equal(sent, false);
});

test("rejects malformed responses and unsafe evidence links", () => {
    assert.equal(parse_result({ ...fixture, status: "constructor" }).kind, "error");
    assert.equal(parse_result({
        ...fixture, status: "SUPPORTING_EVIDENCE", sources: [{ url: "javascript:alert(1)" }],
    }).kind, "error");
});

test("maps backend errors, non-JSON responses and network failures", async () => {
    const cases = [
        async () => Response.json({ error: "SERVICE_UNAVAILABLE", message: "raw details" }, { status: 504 }),
        async () => new Response("Bad gateway", { status: 502 }),
        async () => new Response("<html>unexpected</html>"),
        async () => { throw new Error("raw details"); },
    ];
    for (const fetcher of cases) {
        const result = await analyze_text("Example", { endpoint, fetcher });
        assert.equal(result.kind, "error");
        assert.doesNotMatch(JSON.stringify(result), /raw details/);
    }
});
