const auth = require("./auth-helper.cjs");
const { chromium } = require("../.local/node_modules/playwright");
const fs = require("node:fs");
(async () => {
  const browser = await chromium.launch({ channel: "chrome", headless: true });
  try {
    const page = await browser.newPage();
    const errors = [];
    page.on("pageerror", (e) => errors.push(e.message));
    page.on("response", (r) => {
      if (r.status() >= 400) console.log(r.status(), r.url().split("?")[0]);
    });
    fs.mkdirSync("docs/screenshots", { recursive: true });
    await auth.enter(page);
    await page.goto("http://localhost:5173", {
      waitUntil: "networkidle",
      timeout: 60000,
    });
    for (const width of [1440, 1024, 768, 375]) {
      await page.setViewportSize({ width, height: 950 });
      for (let i = 0; i < 8; i++) {
        if (width <= 1000)
          await page.getByLabel("Menu", { exact: true }).click();
        await page.locator("nav a").nth(i).click();
        await page.waitForTimeout(i === 1 ? 1200 : 120);
        const name = await page.locator("h1").innerText();
        if (
          await page.evaluate(
            () => document.documentElement.scrollWidth > innerWidth,
          )
        )
          errors.push(width + " overflow " + name);
        if (i === 0 || i === 1)
          await page.screenshot({
            path: "docs/screenshots/" + width + "-" + i + ".png",
            fullPage: true,
          });
        if (i === 1 && width === 1440)
          console.log(await page.locator("article").innerText());
      }
      console.log("Visited eight routes at", width);
    }
    await page.getByLabel("Switch theme").click();
    await page.getByLabel("Selected city").selectOption("2");
    await page.getByLabel("Menu", { exact: true }).click();
    await page.locator("nav a").nth(2).click();
    await page.locator("input[type=date]").first().fill("2025-12-01");
    await page.locator("input[type=date]").last().fill("2024-12-01");
    await page.getByText(/ordered range/).waitFor();
    await page.getByLabel("Weather parameter").selectOption("2");
    console.log(
      "city, theme",
      await page.evaluate(() => [
        document.querySelector("select").value,
        document.documentElement.dataset.theme,
      ]),
    );
    if (errors.length) throw Error(errors.join(", "));
  } finally {
    await browser.close();
    auth.cleanup();
  }
})();
