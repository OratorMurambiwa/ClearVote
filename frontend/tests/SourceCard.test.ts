import assert from "node:assert/strict";
import test from "node:test";
import { createElement } from "react";
import { renderToStaticMarkup } from "react-dom/server";

import { after } from "node:test";
import { createServer } from "vite";

const vite = await createServer({ server: { middlewareMode: true, ws: false }, appType: "custom" });
after(() => vite.close());
const { default: SourceCard } = await vite.ssrLoadModule("/src/components/SourceCard.tsx");

test("renders source details, status, publication date, and a safe original link", () => {
    const html = renderToStaticMarkup(createElement(SourceCard, {
        title: "Election procedures",
        publisher: "Example Publisher",
        snippet: "Records show the vote count.",
        published_date: "2026-10-10T11:39:00Z",
        status: "Related fact check",
        url: "https://example.org/review",
    }));
    assert.match(html, /Election procedures/);
    assert.match(html, /Example Publisher/);
    assert.match(html, /<time dateTime="2026-10-10">2026-10-10<\/time>/i);
    assert.match(html, /Records show the vote count/);
    assert.match(html, /Related fact check/);
    assert.match(html, /href="https:\/\/example.org\/review"/);
    assert.match(html, /rel="noopener noreferrer"/);
});

test("handles absent optional fields and suppresses unsafe links", () => {
    for (const url of [undefined, "javascript:alert(1)", "//example.org", "https://a:b@example.org/"]) {
        const html = renderToStaticMarkup(createElement(SourceCard, {
            title: " ", publisher: null, snippet: null, url,
        }));
        assert.match(html, /Evidence source/);
        assert.match(html, /Publisher unavailable/);
        assert.doesNotMatch(html, /<a |<time|clearvote-source-summary/);
    }
});

test("supports existing summary props and escapes untrusted source text", () => {
    const html = renderToStaticMarkup(createElement(SourceCard, { summary: "<script>example</script>" }));
    assert.match(html, /&lt;script&gt;/);
    assert.doesNotMatch(html, /<script>/);
});
