/* Validate the extracted bundle from file:// without a local web server. */
"use strict";
const assert = require("node:assert/strict");
const path = require("node:path");
const { pathToFileURL } = require("node:url");
const { browserTools } = require("./test_studio_browser.cjs");

async function checkRelease(root) {
  const { chromium, executablePath } = browserTools();
  const browser = await chromium.launch({ headless: true, executablePath });
  try {
    const ctx = await browser.newContext({ offline: true });
    const errors = [];
    ctx.on("request", (req) => {
      if (/^https?:/i.test(req.url())) errors.push(req.url());
    });
    ctx.on("page", (page) => {
      page.on("pageerror", (e) => errors.push(e.message));
    });
    const page = await ctx.newPage();
    const url = (file) => pathToFileURL(path.join(root, file + ".html")).href;
    for (const name of [
      "README",
      "docs/guide",
      "docs/build",
      "docs/provenance",
      "CONTRIBUTING",
      "CHANGELOG",
      "START",
    ]) {
      await page.goto(url(name));
      assert(
        await page.evaluate(() =>
          Array.from(document.images).every(
            (img) => img.complete && img.naturalWidth > 0,
          ),
        ),
        name + ": broken image",
      );
      if (name === "START") await page.locator("summary").click();
      for (const width of [1320, 380]) {
        await page.setViewportSize({ width, height: 940 });
        const fits = await page.evaluate(
          () =>
            document.documentElement.scrollWidth <=
            document.documentElement.clientWidth,
        );
        assert(fits, name + ": page wider than viewport " + width);
      }
    }
    await page.setViewportSize({ width: 1360, height: 1000 });
    for (const name of ["demo/review_studio", "demo/summary"]) {
      const [popup] = await Promise.all([
        ctx.waitForEvent("page"),
        page.locator('.actions a[href="' + name + '.html"]').click(),
      ]);
      await popup.waitForLoadState();
      assert.equal(popup.url(), url(name));
      if (name.endsWith("review_studio")) {
        await popup.waitForFunction(
          () => document.documentElement.dataset.bridgeReady === "1",
        );
      } else {
        assert.match(await popup.locator("body").innerText(), /模拟/);
      }
      await popup.close();
    }
    await page.locator('nav a[href="docs/guide.html"]').click();
    await page.waitForURL(url("docs/guide"));
    await page.locator(".toc a").filter({ hasText: "常见问题" }).click();
    assert.equal(decodeURIComponent(new URL(page.url()).hash), "#常见问题");
    assert.deepEqual(errors, []);
    console.log(
      "PASS offline START, handbook navigation, both example buttons and narrow screens",
    );
  } finally {
    await browser.close();
  }
}
if (!process.argv[2]) throw Error("Pass the root of the extracted release.");
checkRelease(path.resolve(process.argv[2])).catch((err) => {
  console.error(err);
  process.exitCode = 1;
});
