/* Capture the real offline UI and its exported audit files, using only synthetic data. */
"use strict";
const assert = require("node:assert/strict");
const { execFileSync } = require("node:child_process");
const fs = require("node:fs");
const path = require("node:path");
const { pathToFileURL } = require("node:url");
const sharp = require("sharp");
const { run, browserTools } = require("../tests/test_studio_browser.cjs");
const root = path.resolve(__dirname, "..");
const media = path.join(root, "docs", "media");
const work = path.join(root, "out");
const python = process.env.PYTHON || "python";

function bridge(...args) {
  execFileSync(python, ["-B", "-X", "utf8", "-m", "lab_bridge", ...args], {
    cwd: root,
    stdio: "inherit",
  });
}

async function makeGif(page, frames, target) {
  const chapters = [
    ["boundary", "核对 PanCK 轮廓", "先确认边界和候选点，再开始计时", 2400],
    ["drag", "拖动顶点", "修正轮廓，按 Z 可撤销", 1950],
    ["review", "进入近界判读", "锁定边界后，按距边界的远近逐点查看", 2500],
    ["flash", "按住空格", "单独查看 CD8，松开后回到合成图", 2000],
    ["point-0", "1  阳性", "记录当前点的判读，自动定位到下一点", 1600],
    ["point-1", "0  阴性", "用下方四个放大镜同步核对", 1600],
    ["point-2", "2  存疑", "存疑点单独记录，按 Z 可回退", 1900],
    ["done", "结束复核", "已完成全部近界点，这里省略中间操作", 2300],
    ["export", "保存审计文件", "先下载 JSON，再按需导出 CSV 和 HTML", 3000],
  ];
  const width = 1088,
    pageHeight = 872;
  const rows = [];
  await page.setViewportSize({ width, height: 72 });
  await page.setContent(
    '<!doctype html><html lang="zh-CN"><meta charset=utf-8><style>body{margin:0;font:18px "Microsoft YaHei",sans-serif;background:#102a31;color:white}section{display:flex;align-items:center;gap:20px;height:68px;padding:0 28px}b{font-size:23px}span{color:#d0e1e2}em{margin-left:auto;color:#89e0cb;font:600 15px "Microsoft YaHei",sans-serif}code{color:#8be5d0;font:bold 19px Consolas,monospace}footer{height:4px;background:#35565c}i{display:block;height:4px;background:#51cfb4}</style><section><code></code><b></b><span></span><em>合成演示</em></section><footer><i></i></footer></html>',
  );
  for (const [i, [name, title, note]] of chapters.entries()) {
    await page.evaluate(
      ([title, note, step, total]) => {
        const el = (sel) => document.querySelector(sel);
        el("code").textContent =
          String(step).padStart(2, "0") +
          " / " +
          String(total).padStart(2, "0");
        el("b").textContent = title;
        el("span").textContent = note;
        el("i").style.width = (100 * step) / total + "%";
      },
      [title, note, i + 1, chapters.length],
    );
    const label = await page.screenshot();
    const frame = await sharp(path.join(frames, name + ".png"))
      .resize(width, 800)
      .extend({ top: 72, bottom: 0, left: 0, right: 0, background: "#102a31" })
      .composite([{ input: label, top: 0, left: 0 }])
      .removeAlpha()
      .png()
      .toBuffer();
    rows.push(await sharp(frame).removeAlpha().raw().toBuffer());
  }
  await sharp(Buffer.concat(rows), {
    raw: { width, height: pageHeight * rows.length, pageHeight, channels: 3 },
  })
    .gif({
      loop: 0,
      delay: chapters.map((c) => c[3]),
      effort: 7,
      dither: 0.45,
      keepDuplicateFrames: true,
    })
    .toFile(target);
  const result = await sharp(target, { animated: true }).metadata();
  assert.equal(result.pages, chapters.length);
  assert.equal(result.pageHeight, pageHeight);
}

async function main() {
  fs.mkdirSync(work, { recursive: true });
  fs.mkdirSync(media, { recursive: true });
  const dir = fs.mkdtempSync(path.join(work, "showcase-"));
  const audits = path.join(dir, "audits");
  fs.mkdirSync(audits);
  for (let i = 0; i < 4; i++) {
    const id = "DEMO-0" + (i + 1);
    const fixture = path.join(dir, id);
    bridge(
      "demo",
      "--seed",
      String(42 + i),
      "--field-id",
      id,
      "--output-dir",
      fixture,
    );
    const captures = path.join(fixture, "browser");
    await run(
      path.join(fixture, "review", "review_studio.html"),
      captures,
      id,
      i === 0,
    );
    const audit = path.join(captures, "audit.json");
    fs.copyFileSync(audit, path.join(audits, id + ".json"));
    if (process.argv.includes("--refresh-examples")) {
      fs.copyFileSync(
        audit,
        path.join(root, "examples", "simulated", id + ".json"),
      );
    }
  }
  const summary = path.join(dir, "report");
  bridge(
    "summarize",
    "--audits",
    audits,
    "--map",
    "examples/animal_group_map.csv",
    "--output-dir",
    summary,
    "--simulated",
  );
  const { chromium, executablePath } = browserTools();
  const browser = await chromium.launch({ headless: true, executablePath });
  try {
    const ctx = await browser.newContext({
      offline: true,
      viewport: { width: 1170, height: 900 },
    });
    const page = await ctx.newPage();
    await page.goto(
      pathToFileURL(path.join(summary, "动物复核总结单.html")).href,
    );
    assert.match(
      await page.locator("body").innerText(),
      /3 只动物、4 个已归档视野/,
    );
    assert.equal(await page.locator("table").first().locator("tr").count(), 7);
    const cutoff = await page.locator("h2").first().boundingBox();
    await page.screenshot({
      path: path.join(media, "summary.png"),
      clip: { x: 0, y: 0, width: 1170, height: Math.floor(cutoff.y) - 1 },
    });
    const frames = path.join(dir, "DEMO-01", "browser");
    fs.copyFileSync(
      path.join(frames, "review.png"),
      path.join(media, "review.png"),
    );
    await makeGif(page, frames, path.join(media, "review.gif"));
    console.log("Synthetic audit fixtures and results:", dir);
  } finally {
    await browser.close();
  }
}
main().catch((err) => {
  console.error(err);
  process.exitCode = 1;
});
