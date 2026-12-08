const assert = require("node:assert/strict");
const test = require("node:test");
const path = require("node:path");
const fs = require("node:fs");

const { chromium } = require(process.env.CLEARVOTE_PLAYWRIGHT_MODULE || "playwright");
const origin = "http://127.0.0.1:5173";

test("landing, static demonstration, privacy and mobile navigation", { timeout: 45000 }, async () => {
    const browser = await chromium.launch({ channel: "chromium", headless: true });
    try {
        const page = await browser.newPage({ viewport: { width: 1440, height: 1000 },
            colorScheme: "light", reducedMotion: "reduce" });
        const requests = [];
        page.on("request", (request) => requests.push(request.url()));
        await page.goto(origin);
        await page.getByRole("heading", { level: 1 }).getByText("Verify confidently.").waitFor();
        await page.evaluate(() => document.fonts.ready);
        assert.ok(await page.getByRole("button", { name: "Add to Chrome" }).first().isDisabled());
        assert.equal(await page.getByRole("link", { name: "Add to Chrome" }).count(), 0);
        const screenshot_dir = process.env.CLEARVOTE_SCREENSHOTS;
        if (screenshot_dir) {
            fs.mkdirSync(screenshot_dir, { recursive: true });
            await page.screenshot({ path: path.join(screenshot_dir, "clearvote-desktop.png"), fullPage: true });
        }
        const choices = page.getByRole("radio");
        assert.equal(await choices.count(), 5);
        for (let index = 0; index < 5; index++) {
            await choices.nth(index).check();
            const label = await choices.nth(index).evaluate((input) => input.labels[0].textContent.trim());
            assert.equal(await page.getByRole("status").getByText(label, { exact: true }).count(), 1);
        }
        const question = page.getByText("How accurate is ClearVote?", { exact: true });
        await question.focus();
        await page.keyboard.press("Enter");
        assert.ok(await page.getByText(/Independent evaluation is ongoing/).isVisible());
        const theme = page.getByRole("button", { name: "Dark mode" });
        await theme.click();
        assert.equal(await theme.getAttribute("aria-pressed"), "true");
        assert.equal(await page.locator("html").getAttribute("data-theme"), "dark");
        await page.getByRole("link", { name: "Privacy Policy" }).click();
        await page.getByRole("heading", { name: "ClearVote Privacy Policy" }).waitFor();
        assert.equal(await page.title(), "ClearVote Privacy Policy (Draft)");
        assert.equal(await page.locator("html").getAttribute("data-theme"), "dark");
        assert.ok(requests.every((url) => url.startsWith(origin + "/")));
        assert.ok(requests.every((url) => !url.includes("/analyze")));
        await theme.click();
        for (const width of [768, 390, 320]) {
            await page.setViewportSize({ width, height: 844 });
            await page.goto(origin);
            assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
            if (width < 700) {
                const menu = page.getByRole("button", { name: "Open navigation" });
                await menu.click();
                assert.ok(await page.getByRole("navigation", { name: "Main" }).isVisible());
                await page.keyboard.press("Escape");
                assert.equal(await menu.getAttribute("aria-expanded"), "false");
                assert.equal(await menu.evaluate((button) => document.activeElement === button), true);
                await menu.click();
                await page.getByRole("navigation", { name: "Main" }).getByText("Features").click();
                await page.waitForURL("**/#features");
                assert.equal(await menu.getAttribute("aria-expanded"), "false");
            }
            if (width === 390 && screenshot_dir) {
                await page.goto(origin);
                await page.evaluate(() => document.fonts.ready);
                await page.screenshot({ path: path.join(screenshot_dir, "clearvote-mobile.png"), fullPage: true });
            }
        }
    } finally {
        await browser.close();
    }
});
