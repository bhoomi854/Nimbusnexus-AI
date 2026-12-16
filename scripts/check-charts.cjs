const auth = require("./auth-helper.cjs");
// Component-only Chrome test using the validated Open-Meteo sample.
const { chromium } = require("../.local/node_modules/playwright");
const fs = require("node:fs");
(async () => {
  const lines = fs
    .readFileSync("data/processed/Bengaluru_2016-01-01_2016-01-07.csv", "utf8")
    .trim()
    .split(/\r?\n/)
    .slice(1);
  if (lines.length !== 168)
    throw Error("Collect the seven-day sample before running this test");
  const data = Array.from({ length: 7 }, (_, i) => {
    const day = lines.slice(i * 24, i * 24 + 24).map((x) => x.split(","));
    return {
      period: day[0][0].slice(0, 10),
      records: day.length,
      avg_temperature: day.reduce((a, r) => a + Number(r[1]), 0) / 24,
      total_rainfall: day.reduce((a, r) => a + Number(r[3]), 0),
    };
  });
  const browser = await chromium.launch({ channel: "chrome" });
  try {
    const page = await browser.newPage();
    await auth.enter(page);
    await page.goto("http://localhost:5173", { waitUntil: "networkidle" });
    await page.evaluate(
      async (data) => (await import("/tests/sample.jsx")).draw(data),
      data,
    );
    await page.waitForFunction(
      () =>
        [...document.querySelectorAll("#sample-test canvas")].filter(
          (c) =>
            c.width > 100 &&
            c
              .getContext("2d")
              .getImageData(0, 0, c.width, c.height)
              .data.some((v) => v > 0),
        ).length === 2,
      null,
      { timeout: 10000 },
    );
    console.log("Sample temperature and rainfall charts rendered in Chrome");
  } finally {
    await browser.close();
    auth.cleanup();
  }
})();
