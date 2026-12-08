const assert = require("node:assert/strict");
const path = require("node:path");
const test = require("node:test");

const { chromium } = require(process.env.CLEARVOTE_PLAYWRIGHT_MODULE || "playwright");
const origin = "http://127.0.0.1:8000";
const extension = path.resolve(__dirname, "../../../extension/dist");
const claim = "The fictional town council approved the public budget.";
const article_html = `<main><article>
    <p hidden>Hidden paragraph.</p>
    <form><p>Private field.</p></form>
    <p>${claim}<span aria-hidden="true"> Hidden descendant.</span></p>
    <p>Another paragraph outside the selected passage.</p>
    </article></main>`;

test("Chromium runs the local mock flow and the browser warning fixture", { timeout: 60_000 }, async () => {
    const health = await fetch(origin + "/health");
    assert.equal(health.status, 200, "Start the local ClearVote backend before this test.");
    const context = await chromium.launchPersistentContext("", {
        channel: "chromium",
        headless: true,
        args: ["--disable-extensions-except=" + extension, "--load-extension=" + extension],
    });
    context.setDefaultTimeout(8_000);
    try {
        const worker = context.serviceWorkers()[0] || await context.waitForEvent("serviceworker");
        const extension_origin = "chrome-extension://" + new URL(worker.url()).hostname;
        const popup = await context.newPage();
        await popup.goto(extension_origin + "/src/popup.html");
        const article = await context.newPage();
        await article.route(origin + "/fixture", (route) => route.fulfill({
            contentType: "text/html", body: article_html,
        }));
        await article.goto(origin + "/fixture");

        function press_popup(name) {
            return popup.getByRole("button", { name, exact: true }).evaluate((button) => button.click());
        }

        await article.bringToFront();
        await press_popup("Analyze");
        await popup.getByText("Mock result for development.", { exact: true }).waitFor();
        assert.equal(await article.locator("[data-clearvote-warning]").count(), 0);
        const first_tab = context.waitForEvent("page");
        await press_popup("Learn More");
        const results = await first_tab;
        await results.getByText(claim, { exact: true }).waitFor();
        await results.getByText("Mock result for development.", { exact: true }).waitFor();
        await results.getByText("No sources were returned for this analysis.").waitFor();
        assert.ok(!results.url().includes(encodeURIComponent(claim)));
        assert.equal(new URL(results.url()).search, "");
        assert.equal(new URL(results.url()).hash, "");
        await results.reload();
        await results.getByRole("alert").waitFor();
        await results.close();

        await article.bringToFront();
        await press_popup("Dismiss");
        assert.equal(await popup.getByRole("button", { name: "Learn More" }).count(), 0);
        let fixture_fails = true;
        await popup.route(origin + "/analyze", (route) => {
            assert.deepEqual(route.request().postDataJSON(), { text: claim });
            if (fixture_fails) {
                fixture_fails = false;
                return route.fulfill({ status: 504, json: { error: "SERVICE_UNAVAILABLE" } });
            }
            return route.fulfill({ json: {
                claim, status: "CONFLICTING_EVIDENCE",
                assessment: "Browser test fixture: the records disagree.",
                explanation: "The fixture supplies an example evidence source.",
                sources: [{
                    title: "Example records", publisher: "Fictional Clerk",
                    published_date: "2026-10-10", url: "https://example.org/records",
                    snippet: "Example evidence only.",
                }],
            } });
        });
        await press_popup("Analyze");
        await popup.getByRole("alert").waitFor();
        await press_popup("Try Again");
        await popup.getByText("Conflicting evidence", { exact: true }).waitFor();
        await article.locator("[data-clearvote-warning]").waitFor();
        await article.keyboard.press("Tab");
        await article.keyboard.press("Escape");
        await article.locator("[data-clearvote-warning]").waitFor({ state: "detached" });

        const second_tab = context.waitForEvent("page");
        await press_popup("Learn More");
        const evidence = await second_tab;
        const link = evidence.getByRole("link", { name: "Open original source" });
        await link.waitFor();
        assert.equal(await link.getAttribute("href"), "https://example.org/records");
        await evidence.setViewportSize({ width: 320, height: 720 });
        assert.ok(await evidence.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
        await evidence.emulateMedia({ colorScheme: "light" });
        const light = await evidence.locator("body").evaluate((body) => getComputedStyle(body).backgroundColor);
        await evidence.emulateMedia({ colorScheme: "dark" });
        const dark = await evidence.locator("body").evaluate((body) => getComputedStyle(body).backgroundColor);
        assert.notEqual(light, dark);
        await evidence.keyboard.press("Tab");
        assert.equal(await link.evaluate((element) => element === document.activeElement), true);
    } finally {
        await context.close();
    }
});
