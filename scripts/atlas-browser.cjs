const auth = require("./auth-helper.cjs");
const { chromium } = require("../.local/node_modules/playwright");
const assert = require("node:assert/strict");
const fs = require("node:fs");

(async () => {
  const browser = await chromium.launch({ channel: "chrome" });
  try {
    const page = await browser.newPage({
      viewport: { width: 1440, height: 1000 },
    });
    page.setDefaultTimeout(65000);
    await auth.enter(page, true);
    const errors = [];
    page.on("pageerror", (e) => errors.push(e.message));
    page.on("response", (r) => {
      if (r.status() >= 400)
        errors.push([new URL(r.url()).pathname, r.status()]);
    });
    await page.goto("http://localhost:5173/");
    await page
      .locator("select[aria-label='Selected city'] option")
      .nth(2)
      .waitFor({ state: "attached" });
    await page.locator("input[type=date]").nth(1).fill("2016-01-07");
    const checks = [
      "canvas >> nth=2",
      "canvas",
      "tbody tr >> nth=24",
      "tbody tr >> nth=2",
      "canvas >> nth=1",
      "tbody tr >> nth=0",
      "a:has-text('hourly CSV')",
      "section.about",
    ];
    for (let i = 0; i < 8; i++) {
      if (i) await page.locator("nav a").nth(i).click();
      const target = await page.locator("nav a").nth(i).getAttribute("title");
      await page
        .getByRole("heading", { level: 1, name: target, exact: true })
        .waitFor();
      await page.locator(checks[i]).waitFor();
      if (i === 3) await page.locator("canvas").waitFor();
      if (i === 5)
        await page.getByText("Academic indicators", { exact: false }).waitFor();
      await page.waitForLoadState("networkidle");
      const title = await page.locator("h1").innerText();
      assert.equal(await page.locator("[role=alert]").count(), 0, title);
      assert.ok(
        await page.evaluate(
          () => document.documentElement.scrollWidth <= innerWidth,
        ),
      );
      console.log(
        title,
        await page.locator("canvas").count(),
        "charts",
        await page.locator("tbody tr").count(),
        "rows",
      );
      if (i === 2) {
        await page.getByRole("button", { name: "Next", exact: true }).click();
        await page.getByText("Page 2", { exact: false }).waitFor();
        await page.getByLabel("Aggregation").selectOption("monthly");
        await page.locator("canvas").waitFor();
      }
      if (i === 3) {
        await page.getByLabel("Weather parameter").selectOption("2");
        await page.locator("canvas").waitFor();
      }
      if (i === 6) {
        const [download] = await Promise.all([
          page.waitForEvent("download"),
          page.locator("a").filter({ hasText: "hourly CSV" }).first().click(),
        ]);
        const csv = fs
          .readFileSync(await download.path(), "utf8")
          .trim()
          .split(/\r?\n/);
        assert.equal(csv.length, 169);
        assert.ok(csv[1].includes("Bengaluru"));
        console.log("Verified browser CSV", csv.length - 1, "rows");
      }
    }
    assert.deepEqual(errors, []);
  } finally {
    await browser.close();
    auth.cleanup();
  }
})();
