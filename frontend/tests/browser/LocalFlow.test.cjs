const assert = require("node:assert/strict");
const path = require("node:path");
const test = require("node:test");

const { chromium } = require(process.env.CLEARVOTE_PLAYWRIGHT_MODULE || "playwright");
const origin = "http://127.0.0.1:8000";
const extension = path.resolve(__dirname, "../../../extension/dist");
const claim = "The fictional town council approved the public budget.";
const cases = [
    [claim, "Relevant fact check"],
    ["The fictional town council approved the public budget in 2027.", "Related fact check"],
    ["The town council opened the public library on Tuesday.", "Supporting evidence"],
    ["The town council closed the public bridge on Friday.", "Conflicting evidence"],
    ["The town council published a new parking map.", "Not enough evidence"],
    ["A cat slept on the sofa.", "No checkable claim"],
    ["The fictional court issued a public ruling.", "Verification unavailable"],
];

async function minimum_contrast(page, pairs) {
    return page.evaluate((selectors) => {
        function luminance(rgb) {
            const values = rgb.match(/\d+/g).slice(0, 3).map(Number).map(v => v / 255);
            const linear = values.map(v => v <= .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4);
            return linear[0] * .2126 + linear[1] * .7152 + linear[2] * .0722;
        }
        return Math.min(...selectors.map(([text, surface]) => {
            const a = luminance(getComputedStyle(document.querySelector(text)).color);
            const b = luminance(getComputedStyle(document.querySelector(surface)).backgroundColor);
            return (Math.max(a, b) + .05) / (Math.min(a, b) + .05);
        }));
    }, pairs);
}

test("packaged extension exercises all seven states through the evidence endpoint", { timeout: 60000 }, async () => {
    const health = await fetch(origin + "/browser-fixture");
    assert.equal(health.status, 200, "Start the explicitly enabled browser fixture app.");
    assert.deepEqual(await health.json(), { provider: "local-fixtures-only" });
    const context = await chromium.launchPersistentContext("", {
        channel: "chromium", headless: true,
        args: ["--disable-extensions-except=" + extension, "--load-extension=" + extension],
    });
    context.setDefaultTimeout(8_000);
    try {
        const worker = context.serviceWorkers()[0] || await context.waitForEvent("serviceworker");
        const extension_origin = "chrome-extension://" + new URL(worker.url()).hostname;
        const popup = await context.newPage();
        await popup.goto(extension_origin + "/src/popup.html");
        const article = await context.newPage();
        let passage = claim;
        await article.route(origin + "/fixture", (route) => route.fulfill({
            contentType: "text/html", body: `<main><article>
                <p hidden>Hidden paragraph.</p><form><p>Private field.</p></form>
                <p>${passage}<span aria-hidden="true"> Hidden descendant.</span></p>
                <p>Another paragraph outside the selected passage.</p>
            </article></main>`,
        }));

        function press_popup(name) {
            return popup.getByRole("button", { name, exact: true }).evaluate((button) => button.click());
        }

        async function load_article(text) {
            passage = text;
            await article.goto(origin + "/fixture");
            await article.bringToFront();
        }

        async function open_result() {
            const tab = context.waitForEvent("page");
            await press_popup("Learn More");
            return tab;
        }

        for (const [text, label] of cases) {
            await load_article(text);
            await press_popup("Analyze");
            await popup.getByText(label, { exact: true }).waitFor();
            await popup.waitForFunction(() => document.activeElement?.getAttribute("aria-label") === "Analysis status");
            if (text === claim) {
                await article.locator("[data-clearvote-warning]").waitFor();
                await article.keyboard.press("Tab");
                await article.keyboard.press("Escape");
                await article.locator("[data-clearvote-warning]").waitFor({ state: "detached" });
                const results = await open_result();
                await results.getByText(claim, { exact: true }).waitFor();
                await results.getByText("Fictional Review Desk").waitFor();
                await results.getByText("Publisher’s original rating: Example rating").waitFor();
                const link = results.getByRole("link", { name: "Open original source" });
                assert.equal(await link.getAttribute("href"), "https://review.example/fixture");
                await results.setViewportSize({ width: 320, height: 720 });
                assert.ok(await results.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
                await results.emulateMedia({ colorScheme: "light" });
                const colors = [[".clearvote-source-link", ".clearvote-source-card"],
                    [".clearvote-label", "body"],
                    [".clearvote-status-badge", ".clearvote-status-badge"]];
                assert.ok(await minimum_contrast(results, colors) >= 4.5);
                const light = await results.locator("body").evaluate((body) => getComputedStyle(body).backgroundColor);
                await results.emulateMedia({ colorScheme: "dark" });
                const dark = await results.locator("body").evaluate((body) => getComputedStyle(body).backgroundColor);
                assert.notEqual(light, dark);
                assert.ok(await minimum_contrast(results, colors) >= 4.5);
                await results.keyboard.press("Tab");
                assert.equal(await link.evaluate((element) => element === document.activeElement), true);
                assert.equal(new URL(results.url()).search, "");
                assert.equal(new URL(results.url()).hash, "");
                assert.ok(!results.url().includes(encodeURIComponent(claim)));
                await results.reload();
                await results.getByRole("alert").waitFor();
                await results.close();
            }
            if (label === "Related fact check") {
                const results = await open_result();
                await results.getByText("Fictional Review Desk").waitFor();
                assert.equal(await results.getByText("Publisher’s original rating:", { exact: false }).count(), 0);
                await results.close();
            }
            await press_popup("Dismiss");
            assert.equal(await popup.getByRole("button", { name: "Learn More" }).count(), 0);
        }

        const private_path = origin + "/%70rivate/fixture";
        await article.route(private_path, route => route.fulfill({
            contentType: "text/html", body: `<article><p>${claim}</p></article>`,
        }));
        await article.goto(private_path);
        await article.bringToFront();
        let private_requests = 0;
        const observe = request => { if (request.url() === origin + "/analyze") private_requests++; };
        popup.on("request", observe);
        await press_popup("Analyze");
        await popup.getByRole("alert").getByText("No readable article passage was found on this page.").waitFor();
        popup.off("request", observe);
        assert.equal(private_requests, 0);
        await press_popup("Dismiss");

        await load_article(claim);
        await popup.route(origin + "/analyze", (route) => route.abort("failed"), { times: 1 });
        await press_popup("Analyze");
        await popup.getByRole("alert").getByText("Could not reach ClearVote.").waitFor();
        await popup.route(origin + "/analyze", (route) => route.fulfill({
            status: 504, json: { error: "SERVICE_UNAVAILABLE", message: "Fixture timeout." },
        }), { times: 1 });
        await press_popup("Try Again");
        await popup.getByRole("alert").getByText("Analysis is temporarily unavailable. Try again later.").waitFor();
        await press_popup("Try Again");
        await popup.getByText("Relevant fact check", { exact: true }).waitFor();
    } finally {
        await context.close();
    }
});
