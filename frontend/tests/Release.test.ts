import assert from "node:assert/strict";
import test from "node:test";
import { chrome_listing } from "../src/landing/Release.ts";

test("store installation is opt-in and restricted to official listings", () => {
    const id = "abcdefghijklmnop".repeat(2);
    const url = "https://chromewebstore.google.com/detail/clearvote/" + id;
    assert.equal(chrome_listing(undefined, url), null);
    assert.equal(chrome_listing("1"), null);
    assert.equal(chrome_listing("1", url), "https://chromewebstore.google.com/detail/" + id);
    for (const invalid of [url.replace("https:", "http:"), url + "?redirect=1",
        url.replace("google.com", "google.com.example"), url.replace("/detail/", "/other/")]) {
        assert.equal(chrome_listing("1", invalid), null);
    }
});
