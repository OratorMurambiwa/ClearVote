const assert = require("node:assert/strict");
const test = require("node:test");

const { chromium } = require(process.env.CLEARVOTE_PLAYWRIGHT_MODULE || "playwright");

test("keyboard users can submit a public passage on the static site", { timeout: 30000 }, async () => {
    const browser = await chromium.launch({ channel: "chromium", headless: true });
    try {
        const page = await browser.newPage({ viewport: { width: 360, height: 740 } });
        await page.goto("http://127.0.0.1:5173/analysis");
        const passage = page.getByRole("textbox", { name: "Short public passage" });
        assert.equal(await passage.getAttribute("aria-describedby"), "public-help");
        await page.keyboard.press("Tab");
        assert.equal(await passage.evaluate((element) => element === element.ownerDocument.activeElement), true);
        await passage.fill("The fictional town council approved the public budget.");
        await page.keyboard.press("Tab");
        await page.keyboard.press("Enter");
        await page.getByRole("status").getByText("Relevant fact check", { exact: true }).waitFor();
        assert.equal(await page.getByRole("main").count(), 1);
        assert.equal(await page.getByRole("link", { name: "Open original source" }).getAttribute("href"),
            "https://review.example/fixture");
        assert.equal(new URL(page.url()).search, "");
        assert.equal(new URL(page.url()).hash, "");
        assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
    } finally {
        await browser.close();
    }
});
