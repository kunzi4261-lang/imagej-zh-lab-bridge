/* 离线浏览器回归，从真正按钮下载审计文件。模拟判读不能用于生物学估计。 */
"use strict";
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const { pathToFileURL } = require("node:url");
const { createHash } = require("node:crypto");

function browserTools() {
  let pw;
  for (const k of [process.env.PLAYWRIGHT_PATH, "playwright"].filter(Boolean)) {
    try {
      pw = require(k);
      break;
    } catch (e) {
      if (e.code !== "MODULE_NOT_FOUND") throw e;
    }
  }
  if (!pw) throw Error("本机未找到 Playwright，设置 PLAYWRIGHT_PATH");
  const executablePath = [
    process.env.CHROME_PATH,
    pw.chromium.executablePath(),
    path.join(
      process.env.ProgramFiles || "",
      "Google",
      "Chrome",
      "Application",
      "chrome.exe",
    ),
    path.join(
      process.env["ProgramFiles(x86)"] || "",
      "Microsoft",
      "Edge",
      "Application",
      "msedge.exe",
    ),
  ]
    .filter(Boolean)
    .find((f) => fs.existsSync(f));
  if (!executablePath)
    throw Error("未找到本地 Chromium/Chrome/Edge，设置 CHROME_PATH");
  return { chromium: pw.chromium, executablePath };
}
async function run(html, out, caseId, capture = false) {
  fs.mkdirSync(out, { recursive: true });
  const scratch = path.join(out, "browser_scratch");
  fs.mkdirSync(scratch, { recursive: true });
  // POSIX 下 Chromium 的套接字路径有长度限制，沿用系统临时目录。
  // 各平台的下载文件仍单独保存到测试目录。
  if (process.platform === "win32") {
    process.env.TMP = scratch;
    process.env.TEMP = scratch;
    process.env.TMPDIR = scratch;
  }
  const { chromium, executablePath } = browserTools();
  const browser = await chromium.launch({
    headless: true,
    executablePath,
    downloadsPath: scratch,
    args: [
      "--disable-background-networking",
      "--disable-extensions",
      "--disable-component-update",
      "--no-first-run",
    ],
  });
  try {
    const ctx = await browser.newContext({
      offline: true,
      acceptDownloads: true,
      viewport: { width: 1360, height: 1000 },
    });
    const page = await ctx.newPage(),
      errors = [],
      external = [];
    page.on("pageerror", (e) => errors.push(e.message));
    page.on("request", (req) => {
      if (/^https?:/i.test(req.url())) external.push(req.url());
    });
    page.on("console", (msg) => {
      if (msg.type() === "error") errors.push(msg.text());
    });
    await page.goto(pathToFileURL(html).href, {
      waitUntil: "load",
      timeout: 90000,
    });
    await page.waitForFunction(
      () => document.documentElement.dataset.bridgeReady === "1",
      null,
      { timeout: 90000 },
    );
    async function screenshot(name) {
      if (!capture) return;
      await page.evaluate(() => window.scrollTo(0, 0));
      await page.screenshot({
        path: path.join(out, name + ".png"),
        animations: "disabled",
      });
    }
    const initial = await page.evaluate(async () => {
      const layers = {};
      for (const r of roles) {
        const a = state.images[r],
          hash = await crypto.subtle.digest("SHA-256", a.data.buffer);
        const sha = [...new Uint8Array(hash)]
          .map((x) => x.toString(16).padStart(2, "0"))
          .join("");
        layers[r] = {
          hash_matches: sha === pack.channels[r].sha256,
          source_dtype: pack.channels[r].original_dtype,
          bits: a.bits,
        };
      }
      return {
        layers,
        cells: state.cells.length,
        polygon: state.polygon.length,
        valid: !state.polygon.length || simple(state.polygon),
        pixel: pxOnly,
        title: document.title,
        warning: pack.note,
        overlay: !!state.images.he,
      };
    });
    for (const layer of Object.values(initial.layers))
      assert(layer.hash_matches, "真实预载原始灰度 SHA 不同");
    assert(initial.valid && initial.cells > 0, "必须有真实细胞和可修订的起点");
    if (initial.pixel) assert.match(initial.title, /像素/);
    if (caseId) await page.locator("#sample-id").fill(caseId);
    await page.locator("#reviewer").fill("自动化模拟复核");
    if (!initial.polygon) {
      const pts = await page.evaluate(() => {
        const [w, h] = dimensions(),
          f = sceneFrame(),
          r = $("scene").getBoundingClientRect();
        return [
          [0.2, 0.2],
          [0.8, 0.2],
          [0.8, 0.8],
          [0.2, 0.8],
        ].map(([x, y]) => [
          r.left + f.x + x * w * f.z,
          r.top + f.y + y * h * f.z,
        ]);
      });
      for (const [x, y] of pts) await page.mouse.click(x, y);
    }
    const savedId = await page.locator("#sample-id").inputValue();
    await page.locator("#sample-id").fill(" ");
    await page.locator("#start1").click();
    assert.equal(await page.evaluate(() => state.stage), 0);
    await page.locator("#sample-id").fill(savedId);
    await page.locator("#start1").click();
    await screenshot("boundary");
    if (capture) {
      const [vx, vy] = await page.evaluate(() => {
        const [x, y] = state.polygon[0],
          f = sceneFrame(),
          r = $("scene").getBoundingClientRect();
        return [r.left + f.x + x * f.z, r.top + f.y + y * f.z];
      });
      const original = await page.evaluate(() => JSON.stringify(state.polygon));
      await page.mouse.move(vx, vy);
      await page.mouse.down();
      await page.mouse.move(vx - 6, vy - 10, { steps: 6 });
      await page.mouse.up();
      assert.notEqual(
        await page.evaluate(() => JSON.stringify(state.polygon)),
        original,
      );
      await screenshot("drag");
      await page.keyboard.press("z");
      assert.equal(
        await page.evaluate(() => JSON.stringify(state.polygon)),
        original,
      );
    }
    await page.locator("#pause").click();
    const stop = await page.evaluate(() => elapsed(1));
    await page.waitForTimeout(40);
    assert.equal(await page.evaluate(() => elapsed(1)), stop);
    await page.locator("#pause").click();
    await page.locator("#start2").click();
    await screenshot("review");
    const expected = await page.evaluate(() => state.queue.length);
    await page.locator("#scene").focus();
    if (expected) {
      await page.keyboard.press("2");
      await page.keyboard.press("z");
      assert.equal(await page.evaluate(() => state.cursor), 0);
      await page.keyboard.down("Space");
      assert.equal(await page.evaluate(() => state.flash), true);
      await screenshot("flash");
      await page.keyboard.up("Space");
    }
    if (capture) {
      for (let i = 0; i < Math.min(3, expected); i++) {
        await page
          .locator('#decisions button[data-value="' + [1, 0, 2][i] + '"]')
          .click();
        await screenshot("point-" + i);
      }
    }
    // 使用控件实际 click 路径遍历，避免真实全图几千点逐次自动等待浏览器动画。
    await page.evaluate(() => {
      let ix = 0;
      while (current()) {
        const c = current(),
          value = ix++ % 7 === 0 ? 1 - (c.initial === 1 ? 1 : 0) : c.initial;
        document
          .querySelector('#decisions button[data-value="' + value + '"]')
          .click();
      }
    });
    await page.locator("#finish").click();
    await screenshot("done");
    if (capture) {
      await page.locator("#export-json").scrollIntoViewIfNeeded();
      await page.screenshot({
        path: path.join(out, "export.png"),
        animations: "disabled",
      });
    }
    for (const [id, file] of [
      ["json", "audit.json"],
      ["csv", "cells.csv"],
      ["html", "audit.html"],
    ]) {
      const [d] = await Promise.all([
        page.waitForEvent("download"),
        page.locator("#export-" + id).click(),
      ]);
      await d.saveAs(path.join(out, file));
    }
    const a = JSON.parse(fs.readFileSync(path.join(out, "audit.json"), "utf8"));
    assert.equal(a.cells.length, initial.cells);
    assert.equal(a.queue.ids.length, expected);
    assert.equal(a.cells.filter((c) => c.reviewed).length, expected);
    assert(a.timings.stage1_seconds > 0 && a.timings.stage2_seconds >= 0);
    assert.equal(a.measurement_mode, initial.pixel ? "pixel_only" : "physical");
    const suffix = initial.pixel ? "px" : "um";
    for (const [version, label] of [
      ["before", "initial"],
      ["after", "final"],
    ]) {
      const positives = a.cells.filter((c) => c[label] === 1);
      assert.equal(positives.length, a.readouts[version].positive_total);
      assert.equal(
        positives.filter(
          (c) => c["distance_" + version + "_" + suffix] <= 20 + 1e-9,
        ).length,
        a.readouts[version].near_positive,
      );
    }
    if (initial.pixel) {
      assert.equal(a.scale.x_um_per_px, null);
      assert.equal(a.queue.radius_px, 20);
      assert(!("radius_um" in a.queue));
      assert(a.cells.every((c) => !("distance_after_um" in c)));
    }
    const csv = fs.readFileSync(path.join(out, "cells.csv"), "utf8").trim();
    const lines = csv.split(/\r?\n/);
    assert.equal(lines.length, a.cells.length + 1);
    assert(lines[0].includes("细胞编号") && !csv.includes("detail_json"));
    for (const row of lines.slice(1)) {
      assert(!row.includes("{"));
      assert(/,"\d+\.\d{2}","\d+\.\d{2}",/.test(row));
    }
    assert.deepEqual(errors, []);
    assert.deepEqual(external, []);
    const status = {
      ...initial,
      simulated: true,
      queue: expected,
      downloads: 3,
      external_requests: external.length,
      errors,
      csv_sha256: createHash("sha256")
        .update(fs.readFileSync(path.join(out, "cells.csv")))
        .digest("hex"),
    };
    fs.writeFileSync(
      path.join(out, "test_status.json"),
      JSON.stringify(status, null, 2),
    );
    console.log(
      JSON.stringify({
        simulated: true,
        cells: initial.cells,
        queue: expected,
        pixel_only: initial.pixel,
        downloads: 3,
        errors: errors.length,
      }),
    );
    await ctx.close();
  } finally {
    await browser.close();
  }
}
if (require.main === module) {
  const [src, dest, caseId] = process.argv.slice(2);
  if (!src || !dest) {
    console.error(
      "用法：node test_studio_browser.cjs 工作台.html 证据目录 [视野代号]",
    );
    process.exitCode = 2;
  } else
    run(
      path.resolve(src),
      path.resolve(dest),
      caseId === "--capture" ? undefined : caseId,
      process.argv.includes("--capture"),
    ).catch((e) => {
      console.error(e.message);
      process.exitCode = 1;
    });
}
module.exports = { run, browserTools };
