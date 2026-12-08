import assert from "node:assert/strict";
import test from "node:test";
import { resolve_build_environment } from "../BuildEnvironment.ts";
import { analyze_text } from "../src/api/AnalyzeClient.ts";

test("separates local development and testing from explicit production configuration", () => {
    for (const mode of ["development", "testing"]) {
        assert.deepEqual(resolve_build_environment(mode), {
            endpoint: "http://127.0.0.1:8000/analyze", host_permission: "http://127.0.0.1/*", allow_mock: true,
        });
    }
    assert.deepEqual(resolve_build_environment("production", "https://api.example/analyze"), {
        endpoint: "https://api.example/analyze", host_permission: "https://api.example/*", allow_mock: false,
    });
});

test("rejects unsafe and missing deployment configuration without reflecting values", () => {
    for (const value of [undefined, "https://localhost/analyze", "http://api.example/analyze",
        "https://identity:sensitive@api.example/analyze", "https://api.example/analyze?token=sensitive",
        "https://api.example/analyze#", "https://api.example/", "https://*.example/analyze", "invalid"]) {
        assert.throws(() => resolve_build_environment("production", value), (error: Error) => !error.message.includes("sensitive"));
    }
    assert.throws(() => resolve_build_environment("custom"));
});

test("the production client fails closed when an upstream returns mock analysis", async () => {
    const fixture = {
        claim: null, status: "NOT_ENOUGH_EVIDENCE", assessment: "Mock result for development.",
        explanation: "Fixture only.", sources: [],
    };
    const options = { endpoint: "https://api.example/analyze", fetcher: async () => Response.json(fixture) };
    assert.equal((await analyze_text("Example.", options)).kind, "error");
    assert.equal((await analyze_text("Example.", { ...options, allow_mock: true })).kind, "no-evidence");
});
