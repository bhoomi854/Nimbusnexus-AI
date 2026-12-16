const auth = require("./auth-helper.cjs");
const { chromium } = require("../.local/node_modules/playwright");
(async () => {
  const browser = await chromium.launch({ channel: "chrome" });
  try {
    const page = await browser.newPage({
      viewport: { width: 1440, height: 980 },
    });
    const errors = [];
    page.on("pageerror", (e) => errors.push(e.message));
    await auth.enter(page);
    await page.goto("http://localhost:5173/current");
    for (const i of [1, 2, 3, 4, 0]) {
      await page.getByLabel("Weather parameter").selectOption(String(i));
      const label = await page
        .locator('select[aria-label="Weather parameter"] option:checked')
        .innerText();
      const canvas = page.getByLabel(label + " by city");
      await canvas.waitFor({ timeout: 35000 });
      await canvas.hover();
      await page.waitForTimeout(300);
      if (
        !(await canvas.evaluate((c) =>
          c
            .getContext("2d")
            .getImageData(0, 0, c.width, c.height)
            .data.some((v) => v > 0),
        ))
      )
        throw Error("Empty canvas");
      console.log(label, "rendered");
    }
    await page.mouse.move(1, 1);
    await page.screenshot({
      path: "docs/screenshots/1440-1.png",
      fullPage: true,
    });
    if (errors.length) throw Error(errors.join(", "));
  } finally {
    await browser.close();
    auth.cleanup();
  }
})();
