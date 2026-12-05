const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const test = require("node:test");

const root = path.join(__dirname, "..");
const manifest = JSON.parse(fs.readFileSync(path.join(root, "manifest.json"), "utf8"));

test("the Chrome extension entry points exist", () => {
  assert.equal(manifest.manifest_version, 3);
  const scripts = manifest.content_scripts.flatMap(({ js }) => js);
  for (const file of [manifest.action.default_popup, ...scripts]) {
    assert.ok(fs.statSync(path.join(root, file)).isFile(), file);
  }
});
