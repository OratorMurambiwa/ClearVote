import assert from "node:assert/strict";
import test from "node:test";

import { open_result, take_result } from "../src/extension/ExtensionBridge.ts";
import { run_popup_analysis, should_warn } from "../src/extension/PopupAnalysis.ts";
import type { AnalyzeResult } from "../src/api/AnalyzeResult.ts";

const endpoint = "https://api.example/analyze";
const mock: AnalyzeResult = {
    claim: "Example claim.",
    status: "NOT_ENOUGH_EVIDENCE",
    assessment: "Mock result for development.",
    explanation: "Example only.",
    sources: [],
};

test("analyze sends the captured passage and suppresses mock warnings", async () => {
    const state = await run_popup_analysis(endpoint, {
        capture: async () => ({ text: "Example claim.", target: { tabId: 1 } }),
        analyze: async (text, options) => {
            assert.equal(text, "Example claim.");
            assert.equal(options.endpoint, endpoint);
            return { kind: "no-evidence", result: mock };
        },
        warn: async () => assert.fail("mock warning"),
    });
    assert.equal(state.kind, "no-evidence");
});

test("shows an evidence warning on the original captured document", async () => {
    const result: AnalyzeResult = {
        ...mock, status: "CONFLICTING_EVIDENCE", assessment: "Evidence conflicts.",
        sources: [{ url: "https://example.com" }],
    };
    const target = { tabId: 1, documentIds: ["original-doc"] };
    let warned = false;
    assert.equal(should_warn({ ...result, assessment: mock.assessment }), false);
    await run_popup_analysis(endpoint, {
        capture: async () => ({ text: "Example claim.", target }),
        analyze: async () => ({ kind: "conflicting-evidence", result }),
        warn: async (where) => { assert.deepEqual(where, target); warned = true; },
    });
    assert.ok(warned);
});

test("an unreadable tab does not call the API", async () => {
    for (const capture of [
        async () => ({ text: "", target: { tabId: 1 } }),
        async () => { throw new Error("extension access error"); },
    ]) {
        const state = await run_popup_analysis(endpoint, {
            capture, analyze: async () => assert.fail("unexpected API call"),
            warn: async () => assert.fail("unexpected warning"),
        });
        assert.equal(state.kind, "error");
    }
});

test("Learn More opens a local results page with only an opaque ID", async () => {
    const id = "d56dae99-9287-4e09-95ce-cdd0af9b71cb";
    const chrome = {
        tabs: {
            query: async () => [],
            create: async ({ url }: { url: string }) => {
                assert.equal(url, "chrome-extension://fixture/src/results.html#" + id);
                assert.doesNotMatch(url, /Example|text=/);
            },
        },
        scripting: { executeScript: async () => [] },
        runtime: {
            getURL: (path: string) => "chrome-extension://fixture/" + path,
            sendMessage: async (message: unknown) => {
                if ((message as { type: string }).type === "clearvote:stash-result") return { id };
                return { result: mock };
            },
        },
    };
    await open_result(mock, chrome);
    assert.equal((await take_result("#" + id, chrome)).kind, "no-evidence");
    assert.equal((await take_result("#unexpected", chrome)).kind, "error");
});

test("related fact checks provide context without an in-page warning", () => {
    assert.equal(should_warn({
        claim: "Example",
        status: "RELATED_FACT_CHECK",
        assessment: "Related context",
        explanation: "Different scope",
        sources: [{ url: "https://example.org/review" }],
    }), false);
});
