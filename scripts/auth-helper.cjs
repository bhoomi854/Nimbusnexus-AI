const crypto = require("node:crypto");
const assert = require("node:assert/strict");
const { spawnSync } = require("node:child_process");
const path = require("node:path");
let created;
async function enter(page, check = false) {
  const email = "qa-" + crypto.randomUUID() + "@example.com";
  const pass = crypto.randomBytes(32).toString("hex");
  await page.goto("http://localhost:5173/historical");
  await page.waitForURL("**/login");
  await page.locator("input[name=email]").waitFor();
  if (check) {
    await page.screenshot({
      path: "docs/screenshots/login.png",
      fullPage: true,
    });
    await page.getByLabel("Switch theme").click();
    await page.setViewportSize({ width: 375, height: 880 });
  }
  await page.getByRole("link", { name: "Create account" }).click();
  await page.locator("input[name=name]").waitFor();
  if (check) {
    assert.ok(
      await page.evaluate(
        () => document.documentElement.scrollWidth <= innerWidth,
      ),
    );
    await page.screenshot({
      path: "docs/screenshots/signup-mobile.png",
      fullPage: true,
    });
    await page.getByLabel("Switch theme").click();
    await page.setViewportSize({ width: 1440, height: 950 });
    await page.getByLabel("Show password", { exact: true }).click();
    assert.equal(
      await page.locator("input[name=password]").getAttribute("type"),
      "text",
    );
    await page.getByLabel("Hide password", { exact: true }).click();
  }
  const fill = async () => {
    await page.locator("input[name=email]").fill(email);
    await page.locator("input[name=password]").fill(pass);
  };
  await page.locator("input[name=name]").fill("Nimbus QA");
  await fill();
  await page.locator("input[name=confirm_password]").fill(pass);
  const response = page.waitForResponse((r) =>
    r.url().endsWith("/api/auth/signup"),
  );
  await page.getByRole("button", { name: "Create account" }).click();
  const status = (await response).status();
  assert.equal(status, 201);
  created = email;
  await page.waitForURL("**/historical");
  await page.getByRole("button", { name: "User profile" }).waitFor();
  if (!check) return;
  await page.reload();
  await page.getByRole("button", { name: "User profile" }).click();
  await page.getByText("Nimbus QA", { exact: true }).waitFor();
  assert.ok(await page.getByText(email, { exact: true }).isVisible());
  await page.getByRole("button", { name: "Sign out" }).click();
  await page.waitForURL("**/login");
  await page.reload();
  await page.locator("input[name=email]").waitFor();
  await fill();
  await page.getByRole("button", { name: "Sign in" }).click();
  await page.getByRole("button", { name: "User profile" }).waitFor();
  console.log("Verified registration, profile, refresh, logout and login");
}
function cleanup() {
  if (!created) return;
  const dir = path.join(__dirname, "..", "backend");
  const result = spawnSync(
    path.join(dir, ".venv", "Scripts", "python.exe"),
    ["-m", "scripts.clean_browser_test"],
    { cwd: dir, input: created, stdio: ["pipe", "ignore", "ignore"] },
  );
  if (result.status !== 0)
    throw Error("Temporary browser account cleanup failed");
}
module.exports = { enter, cleanup };
