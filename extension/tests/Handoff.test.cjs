const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const test = require("node:test");

const runtime = {
    id: "extension-id",
    getURL(file) { return "chrome-extension://extension-id/" + file; },
};
const popup = { id: runtime.id, url: runtime.getURL("src/popup.html") };
const results = { id: runtime.id, url: runtime.getURL("src/results.html") };

test("the extension uses only on-demand webpage permissions", () => {
    const manifest = JSON.parse(fs.readFileSync(path.join(__dirname, "../manifest.json"), "utf8"));
    assert.deepEqual(manifest.permissions, ["activeTab", "scripting"]);
    assert.equal(manifest.content_scripts.length, 0);
    assert.ok(fs.existsSync(path.join(__dirname, "..", manifest.action.default_popup)));
    assert.ok(fs.existsSync(path.join(__dirname, "..", manifest.background.service_worker)));
});

test("the results handoff is restricted to extension pages and consumed once", async () => {
    const { create_result_handoff, handle_result_message } = await import("../src/ResultHandoff.mjs");
    const handoff = create_result_handoff({ schedule() {} });
    const result = { claim: "Example passage" };
    const { id } = handle_result_message(runtime, handoff, { type: "clearvote:stash-result", result }, popup);
    assert.match(id, /^[a-f0-9-]{36}$/);
    const request = { type: "clearvote:take-result", id };
    assert.equal(handle_result_message(runtime, handoff, request, { ...popup, url: "https://example.org/" }), undefined);
    assert.equal(handle_result_message(runtime, handoff, request, popup), undefined);
    assert.deepEqual(handle_result_message(runtime, handoff, request, results), { result });
    assert.deepEqual(handle_result_message(runtime, handoff, request, results), { result: null });
});

test("the handoff expires and can be discarded", async () => {
    const { create_result_handoff } = await import("../src/ResultHandoff.mjs");
    let now = 0;
    const scheduled = [];
    const handoff = create_result_handoff({ now: () => now, schedule: (fn) => scheduled.push(fn) });
    const id = handoff.create({ claim: "Example" });
    now += 30001;
    assert.equal(handoff.take(id), null);
    const discarded = handoff.create({});
    handoff.discard(discarded);
    assert.equal(handoff.take(discarded), null);
    const cleared = handoff.create({});
    scheduled.at(-1)();
    assert.equal(handoff.take(cleared), null);
});
