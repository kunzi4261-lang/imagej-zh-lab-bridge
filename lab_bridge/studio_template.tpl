<!DOCTYPE html>
<html lang="zh-CN">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width,initial-scale=1" />
    <meta name="color-scheme" content="light" />
    <title>@@BRIDGE_TITLE@@</title>
    <style>
      * {
        box-sizing: border-box;
      }
      body {
        margin: 0;
        background: #f3f5f6;
        color: #17282e;
        font:
          14px/1.5 "Segoe UI",
          "Microsoft YaHei",
          sans-serif;
      }
      header {
        display: flex;
        align-items: center;
        justify-content: space-between;
        background: #112a31;
        color: white;
        padding: 16px max(22px, 3vw);
        border-bottom: 4px solid #51bda9;
      }
      h1 {
        font-size: 23px;
        margin: 0;
        letter-spacing: 0.03em;
      }
      header span {
        font-size: 13px;
        color: #c1dbdb;
      }
      main {
        max-width: 1680px;
        margin: auto;
        padding: 18px 2.5vw 32px;
      }
      .topbar,
      .row,
      .commands,
      .statusrow {
        display: flex;
        align-items: center;
        gap: 10px;
        flex-wrap: wrap;
      }
      .topbar {
        justify-content: space-between;
        margin-bottom: 12px;
      }
      .card,
      details.source {
        border: 1px solid #cdd8da;
        border-radius: 10px;
        background: white;
        padding: 14px 16px;
      }
      .workspace {
        display: grid;
        grid-template-columns: minmax(0, 2fr) minmax(300px, 0.92fr);
        gap: 14px;
        margin-top: 14px;
      }
      .panel {
        min-width: 0;
      }
      .card + .card {
        margin-top: 12px;
      }
      .scenehead,
      .statline {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 12px;
      }
      .scenehead {
        margin-bottom: 8px;
      }
      .scenehead h2,
      .card h2 {
        font-size: 16px;
        margin: 0;
      }
      .tag {
        display: inline-block;
        padding: 3px 9px;
        background: #e1f3ee;
        color: #075a4f;
        border-radius: 12px;
        font-weight: 600;
      }
      summary {
        font-weight: 650;
        cursor: pointer;
      }
      .sourcegrid {
        display: grid;
        grid-template-columns: repeat(4, minmax(0, 1fr));
        gap: 8px;
        margin: 12px 0;
      }
      .slot {
        display: flex;
        flex-direction: column;
        align-items: flex-start;
        gap: 5px;
        border: 1px dashed #94a9ac;
        padding: 8px;
        border-radius: 6px;
        min-width: 0;
        overflow-wrap: anywhere;
      }
      .slot small {
        color: #46616b;
      }
      .muted,
      .help {
        color: #4b646b;
        font-size: 12px;
      }
      .sourcefields {
        display: flex;
        gap: 12px;
        align-items: flex-end;
        flex-wrap: wrap;
      }
      .sourcefields label,
      .field {
        display: flex;
        flex-direction: column;
        gap: 3px;
      }
      .sourcefields input[type="number"] {
        width: 90px;
      }
      .text {
        border: 1px solid #a9bdc0;
        border-radius: 4px;
        padding: 5px 7px;
        max-width: 160px;
      }
      button,
      select {
        font: inherit;
        border: 1px solid #a0b3b8;
        border-radius: 5px;
        background: white;
        color: #142f37;
        padding: 5px 10px;
        cursor: pointer;
      }
      button:hover:enabled {
        background: #e6f0f1;
      }
      button:focus-visible,
      input:focus-visible,
      select:focus-visible,
      summary:focus-visible {
        outline: 3px solid #d28e15;
        outline-offset: 2px;
      }
      button:disabled,
      input:disabled,
      select:disabled {
        opacity: 0.5;
        cursor: default;
      }
      button.accent {
        background: #06685f;
        border-color: #06685f;
        color: white;
        font-weight: 600;
      }
      button.accent:hover:enabled {
        background: #004d45;
      }
      .commands {
        margin: 10px 0 4px;
      }
      .stagebox {
        background: #eff5f4;
        border: 1px solid #c7dcda;
        padding: 10px;
        border-radius: 7px;
      }
      .timer {
        font:
          600 15px Consolas,
          monospace;
      }
      .timer small {
        font:
          12px "Microsoft YaHei",
          sans-serif;
        color: #536a6d;
      }
      .viewer {
        width: 100%;
        position: relative;
        background: #0a1418;
        border-radius: 6px;
        overflow: hidden;
      }
      .viewer canvas {
        display: block;
        width: 100%;
        height: clamp(265px, 38vh, 535px);
        touch-action: none;
        cursor: crosshair;
      }
      .lenses {
        display: grid;
        grid-template-columns: repeat(4, minmax(0, 1fr));
        gap: 6px;
        margin-top: 8px;
      }
      .lenses figure {
        margin: 0;
        background: #0c161a;
        color: #dfedee;
        border-radius: 5px;
        overflow: hidden;
      }
      .lenses figcaption {
        font-size: 12px;
        padding: 3px 6px;
      }
      .lenses canvas {
        display: block;
        width: 100%;
        height: auto;
        aspect-ratio: 1;
      }
      .status {
        padding: 7px 12px;
        border-radius: 5px;
        background: #e9f3ef;
        color: #184c43;
        overflow-wrap: anywhere;
      }
      .status[data-error="true"] {
        background: #fbedde;
        color: #773710;
      }
      .queue {
        font-size: 15px;
        min-height: 26px;
      }
      .slider-group {
        margin: 8px 0;
        border-top: 1px solid #e3eaeb;
        padding-top: 6px;
      }
      .slider-group strong {
        font-size: 13px;
      }
      .sliders {
        display: grid;
        grid-template-columns: 1fr 1fr;
        gap: 9px;
      }
      .sliders label {
        color: #426069;
        font-size: 12px;
        display: flex;
        flex-direction: column;
      }
      input[type="range"] {
        max-width: 100%;
        width: 100%;
        accent-color: #097264;
      }
      .row p {
        margin: 0;
      }
      .key {
        font:
          12px Consolas,
          monospace;
        border: 1px solid #beced0;
        border-radius: 4px;
        padding: 0 4px;
        background: #f7fafb;
        color: #304a50;
      }
      .decision {
        flex: 1;
        min-width: 62px;
      }
      .decision[data-value="1"] {
        border-color: #138775;
      }
      .decision[data-value="2"] {
        border-color: #b18429;
      }
      .minor {
        margin: 5px 0;
      }
      .exportlinks {
        margin-top: 6px;
      }
      .exportlinks button {
        font-size: 12px;
      }
      .coord {
        font:
          12px Consolas,
          monospace;
        color: #42616b;
      }
      .readout {
        font-variant-numeric: tabular-nums;
        font-size: 13px;
      }
      .sr {
        position: absolute;
        width: 1px;
        height: 1px;
        overflow: hidden;
        clip-path: inset(100%);
      }
      @media (max-width: 950px) {
        .workspace {
          grid-template-columns: 1fr;
        }
        .sourcegrid {
          grid-template-columns: repeat(2, 1fr);
        }
      }
      @media (max-width: 560px) {
        main {
          padding: 10px;
        }
        .lenses {
          grid-template-columns: repeat(2, 1fr);
        }
        header {
          padding: 12px;
        }
        header span {
          display: none;
        }
        .sourcegrid {
          grid-template-columns: 1fr 1fr;
        }
        .card {
          padding: 10px;
        }
      }
      .reviewing .viewer canvas {
        height: clamp(200px, 32vh, 500px);
      }
      .reviewing .lenses canvas {
        height: clamp(100px, 18vh, 195px);
        object-fit: contain;
      }
      body.pixel-preview label:has(#scale-x),
      body.pixel-preview label:has(#scale-y) {
        display: none;
      }
      #mode-note {
        margin: 0 0 12px;
      }
      header h1 {
        max-width: 88ch;
      }
    </style>
  </head>
  <body>
    <header>
      <h1>@@BRIDGE_TITLE@@</h1>
      <span>PanCK 候选边界与近界 CD8 判读</span>
    </header>
    <main>
      <p class="status" id="mode-note">@@BRIDGE_NOTE@@</p>
      <div class="topbar">
        <span id="stage-label" class="tag">准备数据</span>
        <div class="timer">
          <small>边界</small> <output id="timer1">00:00.0</output>　<small>判读</small>
          <output id="timer2">00:00.0</output>
        </div>
      </div>
      <details class="source" open>
        <summary>已预载的同片图像与候选细胞</summary>
        <div class="sourcegrid" id="slots"></div>
        <div class="sourcefields">
          <label
            >视野编号<input id="sample-id" class="text" placeholder="样本编号" maxlength="120" /></label
          ><label
            >复核者<input id="reviewer" class="text" placeholder="复核代号" maxlength="80"
          /></label>
          <label
            >X 标尺 µm/px<input
              id="scale-x"
              class="text"
              type="number"
              step="any"
              min="0"
              placeholder="如 0.5" /></label
          ><label
            >Y 标尺 µm/px<input
              id="scale-y"
              class="text"
              type="number"
              step="any"
              min="0"
              placeholder="如 0.5"
          /></label>
          <label
            >标尺来源<input
              id="scale-source"
              class="text"
              placeholder="元数据 / 标尺图或记录号"
              maxlength="250" /></label
          ><label
            >叠图类型<input
              id="overlay-name"
              class="text"
              placeholder="同片 H&E / 苏木精"
              maxlength="160"
          /></label>
        </div>
        <p class="help">
          图像与像素坐标已绑定。可在开始前补点或手绘边界。刷新或关闭会丢失进度，结束后请下载 JSON。
        </p>
      </details>
      <div class="workspace">
        <section class="card panel">
          <div class="scenehead">
            <h2>视野与粗边界</h2>
            <span id="coord" class="coord">—</span>
          </div>
          <div class="viewer">
            <canvas
              id="scene"
              tabindex="0"
              width="900"
              height="460"
              aria-label="可编辑边界与候选细胞的全视野"
            ></canvas>
          </div>
          <div class="commands">
            <label
              >准备工具
              <select id="tool">
                <option value="polygon">边界顶点</option>
                <option value="point">添加候选点</option>
              </select></label
            ><label
              >新点判读
              <select id="initial-call">
                <option value="0">阴性</option>
                <option value="1">阳性</option>
                <option value="2">存疑</option>
              </select></label
            ><button id="delete-vertex">删除选中顶点</button
            ><label><input id="show-he" type="checkbox" disabled /> H&amp;E 叠加</label
            ><label
              >透明度
              <input id="he-opacity" type="range" min="0" max="100" value="35" style="width: 68px"
            /></label>
          </div>
          <p class="help minor">
            单击添加顶点，拖动顶点调整，选中后可删除。边界闭合后点击边线可插入顶点。判读时队列自动定位；按住
            Space 可瞬时查看 CD8。
          </p>
          <div class="scenehead">
            <h2>同步放大镜</h2>
            <label
              >倍率
              <input
                id="zoom"
                type="range"
                min="1"
                max="12"
                step=".25"
                value="3"
                style="width: 100px"
              />
              <output id="zoom-value">3×</output></label
            >
          </div>
          <div class="lenses" id="lenses"></div>
        </section>
        <aside>
          <section class="card">
            <div class="stagebox">
              <div class="statline">
                <strong>复核计时</strong><button id="pause" disabled>暂停</button>
              </div>
              <div class="commands">
                <button id="start1" class="accent">开始 1 · 修边界</button
                ><button id="start2" class="accent" disabled>开始 2 · 判读点位</button>
              </div>
            </div>
            <p id="queue" class="queue">加载图像后导入或绘制初始边界。</p>
            <div class="row" id="decisions">
              <button class="decision" data-value="1">1 阳性</button
              ><button class="decision" data-value="0">0 阴性</button
              ><button class="decision" data-value="2">2 存疑</button>
            </div>
            <div class="commands">
              <button id="undo">Z 撤销</button><button id="finish" disabled>结束复核</button>
            </div>
            <p class="readout" id="readout">邻近率以全部候选中的 CD8 阳性点为分母。</p>
            <div id="notice" class="status" role="status" aria-live="polite">
              请加载 PanCK、CD8 与 DAPI 三个通道。
            </div>
          </section>
          <section class="card">
            <h2>通道显示</h2>
            <div id="adjustments"></div>
            <p class="help minor">
              亮度与对比度独立作用于显示。初始窗口使用每个通道强度的 1% 和 99.5% 分位数。
            </p>
          </section>
          <section class="card">
            <h2>复核审计单</h2>
            <p class="help">刷新或关闭会丢失当前进度。结束复核后请下载 JSON，另可导出 CSV 和审计单。</p>
            <button id="export" class="accent" disabled>导出 JSON、CSV 和审计单</button>
            <div class="commands exportlinks">
              <button id="export-json" disabled>JSON</button
              ><button id="export-csv" disabled>CSV</button
              ><button id="export-html" disabled>审计单 HTML</button>
            </div>
          </section>
        </aside>
      </div>
    </main>
    <template id="bridge-preload">@@BRIDGE_JSON@@</template>
    <script>
      "use strict";
      const $ = (id) => document.getElementById(id);
      const pack = JSON.parse(document.getElementById("bridge-preload").content.textContent);
      const pxOnly = pack.pixel_size_um === null;
      const unit = pxOnly ? "px" : "µm";
      const distKey = (v) => "distance_" + v + (pxOnly ? "_px" : "_um");
      if (pxOnly) document.body.classList.add("pixel-preview");
      const roles = ["panck", "cd8", "dapi"],
        names = { panck: "PanCK 上皮", cd8: "CD8", dapi: "DAPI", he: "同片 H&E / 明场（选填）" };
      const state = {
        stage: 0,
        paused: false,
        images: {},
        sources: {},
        before: [],
        polygon: [],
        cells: [],
        queue: [],
        cursor: 0,
        events: [],
        undo: [],
        seconds: [0, 0, 0],
        running: null,
        entered: 0,
        opened: null,
        ended: null,
        center: null,
        vertex: -1,
        flash: false,
        drag: null,
      };
      const clone = (x) => JSON.parse(JSON.stringify(x));
      const now = () => new Date().toISOString();
      const fixed = (n, k = 2) => (n == null || !Number.isFinite(n) ? "—" : n.toFixed(k));
      const esc = (x) =>
        String(x ?? "").replace(
          /[&<>"']/g,
          (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c],
        );
      const flag = (msg, error = false) => {
        $("notice").textContent = msg;
        $("notice").dataset.error = String(error);
      };
      const layerCanvas = (w, h) =>
        Object.assign(document.createElement("canvas"), { width: w, height: h });
      function elapsed(stage) {
        return (
          state.seconds[stage] +
          (state.running !== null && state.stage === stage
            ? (performance.now() - state.running) / 1000
            : 0)
        );
      }
      function halt() {
        if (state.running !== null) {
          state.seconds[state.stage] = elapsed(state.stage);
          state.running = null;
        }
      }
      function event(type, detail = {}) {
        state.events.push({
          type,
          at: now(),
          stage: state.stage,
          stage_seconds: state.stage === 1 || state.stage === 2 ? elapsed(state.stage) : 0,
          ...detail,
        });
      }
      function viewSettings() {
        return {
          center_px: state.center ? [...state.center] : null,
          channels: Object.fromEntries(
            roles.map((r) => [
              r,
              {
                brightness: +$("brightness-" + r).value,
                contrast: +$("contrast-" + r).value,
                raw_window: state.images[r]?.window ?? null,
              },
            ]),
          ),
          zoom: +$("zoom").value,
          overlay_visible: $("show-he").checked,
          overlay_opacity: +$("he-opacity").value / 100,
        };
      }
      function dimensions() {
        const im = roles.map((r) => state.images[r]).find(Boolean) ?? state.images.he;
        return im ? [im.width, im.height] : null;
      }
      function insideFrame(x, y, d = dimensions()) {
        return !d || (x >= 0 && y >= 0 && x < d[0] && y < d[1]);
      }
      function timerText(sec) {
        return (
          String(Math.floor(sec / 60)).padStart(2, "0") +
          ":" +
          String(Math.floor(sec) % 60).padStart(2, "0") +
          "." +
          (Math.floor(sec * 10) % 10)
        );
      }
      function scales() {
        return pxOnly ? [1, 1] : [pack.pixel_size_um, pack.pixel_size_um];
      }
      function validScale() {
        return scales().every((s) => Number.isFinite(s) && s > 0);
      }
      function buildUi() {
        for (const role of [...roles, "he"]) {
          const box = document.createElement("div");
          box.className = "slot";
          box.id = "slot-" + role;
          box.innerHTML =
            "<strong>" +
            names[role] +
            '</strong><small id="info-' +
            role +
            '">' +
            (role === "he" ? "未提供" : "读取中…") +
            "</small>";
          $("slots").append(box);
        }
        for (const role of ["composite", "cd8", "panck", "dapi"]) {
          const fig = document.createElement("figure");
          fig.innerHTML =
            "<figcaption>" +
            (names[role] || "合成图") +
            '</figcaption><canvas id="lens-' +
            role +
            '" width="220" height="220"></canvas>';
          $("lenses").append(fig);
        }
        for (const role of roles) {
          const node = document.createElement("div");
          node.className = "slider-group";
          node.innerHTML =
            "<strong>" +
            names[role] +
            '</strong><div class="sliders">' +
            [
              ["brightness", "亮度", -100, 100, 0],
              ["contrast", "对比度", 20, 400, 100],
            ]
              .map(
                ([key, cn, min, max, val]) =>
                  "<label>" +
                  cn +
                  ' <output id="v-' +
                  key +
                  "-" +
                  role +
                  '">' +
                  val +
                  '%</output><input type="range" id="' +
                  key +
                  "-" +
                  role +
                  '" min="' +
                  min +
                  '" max="' +
                  max +
                  '" value="' +
                  val +
                  '"></label>',
              )
              .join("") +
            "</div>";
          $("adjustments").append(node);
          for (const key of ["brightness", "contrast"]) {
            const input = $(key + "-" + role);
            input.oninput = () => {
              $("v-" + key + "-" + role).textContent = input.value + "%";
              if (state.images[role]) {
                displayLayer(role);
                compose();
                draw();
              }
            };
            input.onchange = () => {
              if (state.stage === 1 || state.stage === 2)
                event("display_adjustment", { role, setting: key, value: +input.value });
            };
          }
        }
      }
      let pending = 0;
      function windowFor(data) {
        const values = [],
          step = Math.max(1, Math.floor(data.length / 80000));
        for (let i = 0; i < data.length; i += step) {
          if (Number.isFinite(data[i])) values.push(data[i]);
        }
        if (!values.length) throw Error("通道缺少有限强度值");
        values.sort((a, b) => a - b);
        let low = values[Math.floor(values.length * 0.01)],
          high = values[Math.floor(values.length * 0.995)];
        if (high <= low) {
          low = values[0];
          high = values.at(-1);
        }
        return [low, high > low ? high : low + 1];
      }
      function displayLayer(role) {
        const im = state.images[role];
        im.canvas = im.canvas || layerCanvas(im.width, im.height);
        const ctx = im.canvas.getContext("2d"),
          pix = ctx.createImageData(im.width, im.height);
        const gain = +$("contrast-" + role).value / 100,
          offset = +$("brightness-" + role).value * 2.55,
          [lo, hi] = im.window;
        const scale = (255 * gain) / (hi - lo),
          base = 127.5 * (1 - gain) + offset - lo * scale;
        im.gray = im.gray || new Uint8ClampedArray(im.data.length);
        for (let i = 0; i < im.data.length; i++) {
          const c = (im.gray[i] = Math.max(0, Math.min(255, Math.round(im.data[i] * scale + base))));
          pix.data[4 * i] = pix.data[4 * i + 1] = pix.data[4 * i + 2] = c;
          pix.data[4 * i + 3] = 255;
        }
        ctx.putImageData(pix, 0, 0);
      }
      let composite = null;
      function compose() {
        const d = dimensions();
        if (!d) return;
        if (!composite || composite.width !== d[0] || composite.height !== d[1])
          composite = layerCanvas(...d);
        const ctx = composite.getContext("2d"),
          pic = ctx.createImageData(...d),
          a = state.images.panck?.gray,
          b = state.images.cd8?.gray,
          c = state.images.dapi?.gray;
        for (let i = 0; i < d[0] * d[1]; i++) {
          pic.data[4 * i] = a?.[i] || 0;
          pic.data[4 * i + 1] = b?.[i] || 0;
          pic.data[4 * i + 2] = c?.[i] || 0;
          pic.data[4 * i + 3] = 255;
        }
        ctx.putImageData(pic, 0, 0);
      }
      function segmentDistance(p, a, b, sx, sy) {
        const dx = (b[0] - a[0]) * sx,
          dy = (b[1] - a[1]) * sy,
          px = (p[0] - a[0]) * sx,
          py = (p[1] - a[1]) * sy;
        const dot = dx * dx + dy * dy;
        const u = dot ? Math.max(0, Math.min(1, (px * dx + py * dy) / dot)) : 0;
        return Math.hypot(px - u * dx, py - u * dy);
      }
      function distance(p, poly, sx, sy) {
        let min = Infinity;
        for (let i = 0; i < poly.length; i++)
          min = Math.min(min, segmentDistance(p, poly[i], poly[(i + 1) % poly.length], sx, sy));
        return min;
      }
      function simple(poly) {
        if (poly.length < 3 || new Set(poly.map((q) => q.join(","))).size !== poly.length) return false;
        const cross = (a, b, c) => (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]);
        const touch = (a, b, c) =>
          Math.abs(cross(a, b, c)) <= 1e-9 &&
          c[0] >= Math.min(a[0], b[0]) - 1e-9 &&
          c[0] <= Math.max(a[0], b[0]) + 1e-9 &&
          c[1] >= Math.min(a[1], b[1]) - 1e-9 &&
          c[1] <= Math.max(a[1], b[1]) + 1e-9;
        let twiceArea = 0;
        for (let i = 0; i < poly.length; i++) {
          const a = poly[i],
            b = poly[(i + 1) % poly.length];
          twiceArea += a[0] * b[1] - a[1] * b[0];
          for (let j = i + 2; j < poly.length; j++) {
            if (i === 0 && j === poly.length - 1) continue;
            const c = poly[j],
              d = poly[(j + 1) % poly.length];
            if (
              (cross(a, b, c) * cross(a, b, d) < 0 && cross(c, d, a) * cross(c, d, b) < 0) ||
              touch(a, b, c) ||
              touch(a, b, d) ||
              touch(c, d, a) ||
              touch(c, d, b)
            )
              return false;
          }
        }
        return Math.abs(twiceArea) > 1e-9;
      }
      function readPolygon(text) {
        const obj = JSON.parse(text.replace(/^\uFEFF/, "")),
          raw = Array.isArray(obj) ? obj : obj.vertices;
        if (!Array.isArray(raw)) throw Error("多边形应为顶点数组");
        const p = raw.map((q) => {
          if (
            !Array.isArray(q) ||
            q.length !== 2 ||
            !q.every(Number.isFinite) ||
            q.some((v) => v < 0) ||
            !insideFrame(...q)
          )
            throw Error("多边形像素坐标超出范围或格式无效");
          return [...q];
        });
        if (p.length > 1 && p[0][0] === p.at(-1)[0] && p[0][1] === p.at(-1)[1]) p.pop();
        if (!simple(p)) throw Error("至少需要三个互异顶点，边线不能交叉");
        return p;
      }
      function current() {
        return state.queue[state.cursor] ?? null;
      }
      function totals(cells, version) {
        let positive_total = 0,
          near_positive = 0,
          uncertain = 0;
        for (const c of cells) {
          const label = version === "before" ? c.initial : c.final;
          if (label === 2) uncertain++;
          if (label !== 1) continue;
          positive_total++;
          if (c[distKey(version)] <= 20 + 1e-9) near_positive++;
        }
        return {
          near_positive,
          positive_total,
          uncertain,
          rate_pct: positive_total ? (100 * near_positive) / positive_total : null,
        };
      }
      function focusCurrent() {
        const c = current();
        if (c) state.center = [c.x, c.y];
        draw();
      }
      function validCaseId() {
        const id = $("sample-id").value.trim();
        return id.length > 0 && !/[\\/\x00-\x1f]/.test(id);
      }
      function start1() {
        if (state.stage !== 0 || pending || state.drag) return;
        if (!validCaseId()) {
          flag("请填写有效视野编号，避免空值、路径和斜杠。", true);
          return;
        }
        if (
          !roles.every((k) => state.images[k]) ||
          !validScale() ||
          !state.cells.length ||
          !simple(state.polygon)
        ) {
          flag("请加载三通道、正数 X/Y 标尺、候选点和有效初始多边形。", true);
          return;
        }
        document.querySelector("details.source").open = false;
        document.body.classList.add("reviewing");
        window.scrollTo(0, 0);
        state.before = clone(state.polygon);
        state.undo = [];
        state.stage = 1;
        state.opened = now();
        state.running = performance.now();
        state.vertex = -1;
        const [sx, sy] = scales();
        for (const c of state.cells) c[distKey("before")] = distance([c.x, c.y], state.before, sx, sy);
        event("start_stage1", { initial_vertices: clone(state.before) });
        flag("边界计时中。可拖动、增删顶点。");
        draw();
        updateUi();
      }
      function start2() {
        if (state.stage !== 1 || state.paused) return;
        if (!simple(state.polygon) || state.drag) {
          flag("请完成一个闭合且边线不交叉的有效多边形。", true);
          return;
        }
        event("end_stage1", { final_vertices: clone(state.polygon) });
        halt();
        const [sx, sy] = scales();
        for (const c of state.cells) c[distKey("after")] = distance([c.x, c.y], state.polygon, sx, sy);
        state.queue = state.cells
          .filter((c) => c[distKey("after")] <= 20 + 1e-9)
          .sort((a, b) => a[distKey("after")] - b[distKey("after")]);
        state.cursor = 0;
        state.vertex = -1;
        state.undo = [];
        state.stage = 2;
        state.running = performance.now();
        state.entered = 0;
        event("start_stage2", { queue_ids: state.queue.map((c) => c.id) });
        flag(
          state.queue.length
            ? "边界已锁定，按 1、0 或 2 完成当前点位。"
            : "20 " + unit + " 范围内无候选点，可直接结束并导出。",
        );
        focusCurrent();
        updateUi();
      }
      function pause(reason = "manual") {
        if (![1, 2].includes(state.stage)) return;
        if (!state.paused) {
          if (state.drag) cancelDrag();
          event("pause", { reason });
          halt();
          state.paused = true;
          state.flash = false;
          flag("计时已暂停。继续后可编辑。");
        } else {
          state.paused = false;
          state.running = performance.now();
          event("resume");
          flag("已继续计时。");
        }
        draw();
        updateUi();
      }
      function decide(value) {
        if (state.stage !== 2 || state.paused || !current()) return;
        const c = current(),
          seconds = elapsed(2);
        c.review_seconds = Math.max(0, seconds - state.entered);
        c.final = value;
        c.reviewed = true;
        c.decision_at = now();
        state.entered = seconds;
        event("decision", {
          id: c.id,
          initial: c.initial,
          final: value,
          active_seconds: c.review_seconds,
          display: viewSettings(),
        });
        state.cursor++;
        focusCurrent();
        updateUi();
        if (!current()) flag("队列已判读完毕，可撤销最后一次判读或结束复核。");
      }
      function undo() {
        if (state.paused || state.stage === 3) return;
        if (state.stage === 2) {
          if (!state.cursor) return;
          const c = state.queue[--state.cursor];
          event("undo_decision", { id: c.id, retracted: c.final, restored: c.initial });
          c.final = c.initial;
          c.reviewed = false;
          c.review_seconds = 0;
          delete c.decision_at;
          state.entered = elapsed(2);
          focusCurrent();
        } else {
          const entry = state.undo.pop();
          if (!entry) return;
          if (entry.cells) {
            state.cells.pop();
            event("undo_add_point", { id: entry.cells });
          } else {
            const was = clone(state.polygon);
            state.polygon = entry.polygon;
            state.vertex = -1;
            event("undo_boundary", { before: was, after: clone(state.polygon) });
          }
        }
        draw();
        updateUi();
        flag("已撤销上一步。");
      }
      function finish() {
        if (state.stage !== 2 || state.paused || current()) return;
        event("finish_stage2");
        halt();
        state.stage = 3;
        state.ended = now();
        state.flash = false;
        flag("复核完成，请先导出 JSON 再关闭页面。");
        draw();
        updateUi();
      }
      function updateUi() {
        const stage = state.stage,
          edit = stage === 0,
          active = !state.paused,
          done = stage === 3;
        $("stage-label").dataset.stage = stage;
        $("stage-label").textContent =
          ["准备数据", "阶段 1 · 边界", "阶段 2 · 近界判读", "复核完成"][stage] +
          (state.paused ? " · 已暂停" : "");
        for (const id of ["sample-id", "reviewer", "tool", "initial-call"]) $(id).disabled = !edit;
        for (const id of ["scale-x", "scale-y", "scale-source", "overlay-name"]) $(id).disabled = true;
        $("start1").disabled =
          !edit ||
          pending > 0 ||
          document.documentElement.dataset.bridgeReady !== "1" ||
          !roles.every((r) => state.images[r]) ||
          !validScale() ||
          !state.cells.length ||
          !simple(state.polygon);
        $("start2").disabled = stage !== 1 || !active || !simple(state.polygon);
        $("pause").disabled = ![1, 2].includes(stage);
        $("pause").textContent = state.paused ? "继续" : "暂停";
        $("finish").disabled = stage !== 2 || !active || !!current();
        $("delete-vertex").disabled = stage > 1 || !active || state.vertex < 0;
        $("undo").disabled =
          !active || done || (stage === 2 ? state.cursor === 0 : state.undo.length === 0);
        for (const role of roles) {
          for (const key of ["brightness", "contrast"])
            $(key + "-" + role).disabled = done || state.paused;
        }
        $("zoom").disabled = done || state.paused;
        $("show-he").disabled = !state.images.he || done || state.paused;
        $("he-opacity").disabled = !state.images.he || done || state.paused;
        for (const b of $("decisions").querySelectorAll("button"))
          b.disabled = stage !== 2 || !active || !current();
        for (const id of ["export", "export-json", "export-csv", "export-html"]) $(id).disabled = !done;
        const c = current();
        $("queue").dataset.currentId = c?.id ?? "";
        $("queue").textContent =
          stage < 2
            ? "候选 " + state.cells.length + " 点 · 边界 " + state.polygon.length + " 顶点"
            : c
              ? "第 " +
                (state.cursor + 1) +
                " / " +
                state.queue.length +
                " 点 · " +
                c.id +
                " · 初判 " +
                callName(c.initial) +
                " · 距边界 " +
                fixed(c[distKey("after")]) +
                " " +
                unit
              : "已判读 " + state.cursor + " / " + state.queue.length + " 点";
        if (stage >= 2) {
          const b = totals(state.cells, "before"),
            a = totals(state.cells, "after");
          $("readout").textContent =
            "近界阳性 / 全部阳性　复核前 " +
            b.near_positive +
            "/" +
            b.positive_total +
            " (" +
            fixed(b.rate_pct) +
            "%)　当前 " +
            a.near_positive +
            "/" +
            a.positive_total +
            " (" +
            fixed(a.rate_pct) +
            "%) · 存疑 " +
            a.uncertain +
            " 点";
        }
        $("timer1").textContent = timerText(elapsed(1));
        $("timer2").textContent = timerText(elapsed(2));
      }
      function callName(v) {
        return ["阴性", "阳性", "存疑"][v];
      }
      function edgeEdit(before, type, index) {
        state.undo.push({ polygon: before });
        event(type, { index, before, after: clone(state.polygon) });
        draw();
        updateUi();
      }
      function deleteVertex() {
        if (state.stage > 1 || state.paused || state.vertex < 0) return;
        const prev = clone(state.polygon),
          index = state.vertex;
        state.polygon.splice(index, 1);
        state.vertex = -1;
        edgeEdit(prev, "delete_vertex", index);
      }
      function sceneFrame() {
        const rect = $("scene").getBoundingClientRect(),
          d = dimensions(),
          w = rect.width,
          h = rect.height;
        if (!d || !w || !h) return null;
        const z = Math.min(w / d[0], h / d[1]);
        return { w, h, z, x: (w - z * d[0]) / 2, y: (h - z * d[1]) / 2 };
      }
      function baseLayer(ctx, role, x, y, w, h) {
        let im =
          role === "composite"
            ? state.flash
              ? state.images.cd8?.canvas
              : composite
            : state.images[role]?.canvas;
        if (im) ctx.drawImage(im, x, y, w, h);
        if (role === "composite" && !state.flash && $("show-he").checked && state.images.he) {
          ctx.save();
          ctx.globalAlpha = +$("he-opacity").value / 100;
          ctx.drawImage(state.images.he.canvas, x, y, w, h);
          ctx.restore();
        }
      }
      function strokePoly(ctx, poly, color, z, closed = true) {
        if (!poly.length) return;
        ctx.strokeStyle = color;
        ctx.lineWidth = 1.8 / z;
        ctx.beginPath();
        poly.forEach(([x, y], i) => (i ? ctx.lineTo(x, y) : ctx.moveTo(x, y)));
        if (closed && poly.length > 2) ctx.closePath();
        ctx.stroke();
      }
      function crosshair(ctx, x, y, r) {
        ctx.save();
        ctx.strokeStyle = "#0b1419";
        ctx.lineWidth = 3;
        ctx.beginPath();
        ctx.moveTo(x - r, y);
        ctx.lineTo(x - 3, y);
        ctx.moveTo(x + 3, y);
        ctx.lineTo(x + r, y);
        ctx.moveTo(x, y - r);
        ctx.lineTo(x, y - 3);
        ctx.moveTo(x, y + 3);
        ctx.lineTo(x, y + r);
        ctx.stroke();
        ctx.strokeStyle = "#fff";
        ctx.lineWidth = 1;
        ctx.stroke();
        ctx.restore();
      }
      function draw() {
        const canvas = $("scene"),
          rect = canvas.getBoundingClientRect(),
          dpr = Math.min(2, window.devicePixelRatio || 1);
        if (rect.width < 1 || rect.height < 1) return;
        const iw = Math.round(rect.width * dpr),
          ih = Math.round(rect.height * dpr);
        if (canvas.width !== iw || canvas.height !== ih) {
          canvas.width = iw;
          canvas.height = ih;
        }
        const ctx = canvas.getContext("2d"),
          f = sceneFrame(),
          d = dimensions();
        ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
        ctx.fillStyle = "#0b161b";
        ctx.fillRect(0, 0, rect.width, rect.height);
        if (!f) {
          ctx.fillStyle = "#a3b9bd";
          ctx.font = '15px "Microsoft YaHei", sans-serif';
          ctx.textAlign = "center";
          ctx.fillText("载入同片图像以查看视野", rect.width / 2, rect.height / 2);
          return;
        }
        ctx.save();
        ctx.translate(f.x, f.y);
        ctx.scale(f.z, f.z);
        ctx.beginPath();
        ctx.rect(0, 0, d[0], d[1]);
        ctx.clip();
        baseLayer(ctx, "composite", 0, 0, ...d);
        if (state.stage > 0) {
          ctx.save();
          ctx.setLineDash([5 / f.z, 4 / f.z]);
          strokePoly(ctx, state.before, "#eeeaff", f.z);
          ctx.restore();
        }
        strokePoly(ctx, state.polygon, "#5ef4cc", f.z);
        if (state.stage < 2) {
          state.polygon.forEach(([x, y], i) => {
            ctx.fillStyle = i === state.vertex ? "#ffb969" : "#beffe9";
            ctx.fillRect(x - 2.5 / f.z, y - 2.5 / f.z, 5 / f.z, 5 / f.z);
          });
        }
        const skip = Math.max(1, Math.ceil(state.cells.length / 6000));
        ctx.lineWidth = 0.8 / f.z;
        for (let i = 0; i < state.cells.length; i += skip) {
          const c = state.cells[i];
          ctx.strokeStyle = c.final === 1 ? "#ffe26d" : c.final === 2 ? "#d49be8" : "#9faeb2";
          ctx.beginPath();
          ctx.arc(c.x, c.y, 2.2 / f.z, 0, Math.PI * 2);
          ctx.stroke();
        }
        const c = current();
        if (c) {
          ctx.strokeStyle = "#fff";
          ctx.lineWidth = 1.8 / f.z;
          ctx.beginPath();
          ctx.arc(c.x, c.y, 8 / f.z, 0, 2 * Math.PI);
          ctx.stroke();
        }
        ctx.restore();
        const center = state.center || [d[0] / 2, d[1] / 2];
        crosshair(ctx, f.x + center[0] * f.z, f.y + center[1] * f.z, 12);
        $("coord").textContent = "x " + fixed(center[0], 1) + " · y " + fixed(center[1], 1) + " px";
        const zoom = +$("zoom").value;
        $("zoom-value").textContent = zoom + "×";
        for (const role of ["composite", "cd8", "panck", "dapi"]) {
          const lens = $("lens-" + role),
            v = lens.getContext("2d"),
            w = lens.width,
            h = lens.height;
          v.fillStyle = "#09151a";
          v.fillRect(0, 0, w, h);
          v.save();
          v.translate(w / 2, h / 2);
          v.scale(zoom, zoom);
          v.translate(-center[0], -center[1]);
          v.imageSmoothingEnabled = false;
          baseLayer(v, role, 0, 0, ...d);
          v.restore();
          crosshair(v, w / 2, h / 2, 14);
        }
      }
      function atPointer(e, clip = false) {
        const f = sceneFrame();
        if (!f) return null;
        const r = $("scene").getBoundingClientRect(),
          p = [(e.clientX - r.left - f.x) / f.z, (e.clientY - r.top - f.y) / f.z],
          d = dimensions();
        if (clip) return p.map((v, i) => Math.max(0, Math.min(d[i] - 1, v)));
        return insideFrame(...p) ? p : null;
      }
      function addPoint(p) {
        let n = state.cells.length + 1,
          id = "point-" + n;
        const used = new Set(state.cells.map((c) => c.id));
        while (used.has(id)) id = "point-" + ++n;
        const initial = +$("initial-call").value;
        state.cells.push({
          id,
          x: p[0],
          y: p[1],
          initial,
          final: initial,
          reviewed: false,
          review_seconds: 0,
        });
        state.undo.push({ cells: id });
        event("add_point", { id, x: p[0], y: p[1], initial });
        draw();
        updateUi();
      }
      function pointerDown(e) {
        const p = atPointer(e);
        if (!p || e.button !== 0 || state.paused) return;
        $("scene").focus();
        state.center = p;
        if (state.stage > 1) {
          draw();
          return;
        }
        if (state.stage === 0 && $("tool").value === "point") {
          addPoint(p);
          return;
        }
        const f = sceneFrame(),
          poly = state.polygon,
          index = poly.findIndex((q) => Math.hypot(q[0] - p[0], q[1] - p[1]) * f.z <= 9);
        if (index >= 0) {
          state.vertex = index;
          state.drag = { index, before: clone(poly), pointer: e.pointerId };
          $("scene").setPointerCapture(e.pointerId);
          draw();
          updateUi();
          return;
        }
        const old = clone(poly);
        let next = poly.length;
        if (poly.length >= 3) {
          let best = 8 / f.z;
          for (let i = 0; i < poly.length; i++) {
            const metric = segmentDistance(p, poly[i], poly[(i + 1) % poly.length], 1, 1);
            if (metric < best) {
              next = i + 1;
              best = metric;
            }
          }
        }
        poly.splice(next, 0, p);
        state.vertex = next;
        edgeEdit(old, "add_vertex", next);
      }
      function cancelDrag() {
        if (!state.drag) return;
        state.polygon = state.drag.before;
        state.drag = null;
        draw();
        updateUi();
      }
      function pointerUp(e) {
        const drag = state.drag;
        if (!drag || drag.pointer !== e.pointerId) return;
        state.drag = null;
        if (JSON.stringify(state.polygon) !== JSON.stringify(drag.before))
          edgeEdit(drag.before, "move_vertex", drag.index);
        else {
          draw();
          updateUi();
        }
      }
      function audit() {
        const before = totals(state.cells, "before"),
          after = totals(state.cells, "after"),
          scale = scales();
        return {
          schema_version: 2,
          measurement_mode: pxOnly ? "pixel_only" : "physical",
          kit_case_id: pack.case_id,
          case_id: $("sample-id").value.trim(),
          reviewer: $("reviewer").value.trim(),
          started_at: state.opened,
          finished_at: state.ended,
          scale: {
            x_um_per_px: pxOnly ? null : scale[0],
            y_um_per_px: pxOnly ? null : scale[1],
            source: pack.scale_source,
          },
          coordinate_convention:
            "x grows right and y down from the top left; positions in image pixels",
          sources: clone(state.sources),
          overlay: state.images.he
            ? {
                identity: $("overlay-name").value.trim() || "同片明场，未注明类型",
                prealigned_by_user: true,
              }
            : null,
          timings: {
            stage1_seconds: elapsed(1),
            stage2_seconds: elapsed(2),
            paused_time_excluded: true,
          },
          geometry: {
            before: clone(state.before),
            after: clone(state.polygon),
            changed: JSON.stringify(state.before) !== JSON.stringify(state.polygon),
            units: "px",
          },
          queue: {
            [pxOnly ? "radius_px" : "radius_um"]: 20,
            metric: "unsigned Euclidean distance to nearest polygon segment, both sides",
            ids: state.queue.map((c) => c.id),
          },
          readouts: {
            definition: "近界阳性 CD8 / 表内全部阳性 CD8，边界两侧均计，存疑不计入分母",
            before,
            after,
            delta_pp:
              before.rate_pct === null || after.rate_pct === null
                ? null
                : after.rate_pct - before.rate_pct,
          },
          cells: state.cells.map((c) => ({ ...c, changed: c.initial !== c.final })),
          display: viewSettings(),
          events: clone(state.events),
        };
      }
      function csvText(a) {
        const unit = pxOnly ? "像素" : "微米";
        const head = [
          "细胞编号",
          "质心横坐标像素",
          "质心纵坐标像素",
          "初始扣背景分数",
          "初始判读",
          "最终判读",
          "已经复核",
          "判读改变",
          "原边界距离" + unit,
          "新边界距离" + unit,
          "判读用时秒",
        ];
        const f = (n) => (Number.isFinite(n) ? n.toFixed(2) : "");
        const escape = (t) => '"' + String(t).replaceAll('"', '""') + '"';
        const safeId = (t) => (/^[\s]*[=+@-]/.test(t) ? "'" + t : t);
        const rows = a.cells.map((c) => [
          safeId(c.id),
          f(c.x),
          f(c.y),
          f(c.score),
          callName(c.initial),
          callName(c.final),
          c.reviewed ? "是" : "否",
          c.changed ? "是" : "否",
          f(c[distKey("before")]),
          f(c[distKey("after")]),
          f(c.review_seconds),
        ]);
        return "\uFEFF" + [head, ...rows].map((r) => r.map(escape).join(",")).join("\r\n") + "\r\n";
      }
      function previewAudit(a) {
        const d = dimensions(),
          scale = Math.min(1, 620 / Math.max(...d)),
          canvas = layerCanvas(
            Math.max(1, Math.round(d[0] * scale)),
            Math.max(1, Math.round(d[1] * scale)),
          ),
          ctx = canvas.getContext("2d");
        ctx.scale(scale, scale);
        baseLayer(ctx, "composite", 0, 0, ...d);
        ctx.setLineDash([6 / scale, 4 / scale]);
        strokePoly(ctx, a.geometry.before, "#ffffff", scale);
        ctx.setLineDash([]);
        strokePoly(ctx, a.geometry.after, "#5ef4cc", scale);
        return canvas.toDataURL("image/png");
      }
      function auditHtml(a) {
        const number = (n) => (Number.isFinite(n) ? fixed(n, 3) : "未定义");
        const table = (head, rows) =>
          '<div class="scroll"><table><thead><tr>' +
          head.map((h) => "<th>" + esc(h) + "</th>").join("") +
          "</tr></thead><tbody>" +
          rows
            .map((r) => "<tr>" + r.map((c) => "<td>" + esc(c) + "</td>").join("") + "</tr>")
            .join("") +
          "</tbody></table></div>";
        const measures = [
          ["复核前", a.readouts.before],
          ["复核后", a.readouts.after],
        ].map(([n, m]) => [n, m.near_positive, m.positive_total, m.uncertain, number(m.rate_pct)]);
        const cells = a.cells
          .filter((c) => c.reviewed)
          .map((c) => [
            c.id,
            number(c.x) + ", " + number(c.y),
            number(c[distKey("before")]),
            number(c[distKey("after")]),
            callName(c.initial),
            callName(c.final),
            c.changed ? "是" : "否",
            number(c.review_seconds),
          ]);
        const editEvents = a.events.filter(
          (e) =>
            ["add_vertex", "move_vertex", "delete_vertex", "undo_boundary"].includes(e.type) &&
            e.stage === 1,
        );
        const boundaries = [
          ["初始", a.geometry.before],
          ["确认", a.geometry.after],
        ].map(([k, v]) => [k, v.length, JSON.stringify(v)]);
        const sources = Object.entries(a.sources).map(([k, s]) => [
          names[k] || { cells: "细胞表", polygon: "初始边界" }[k] || k,
          s.name,
          s.bytes,
          s.sha256 || "未提供",
        ]);
        const h =
          '<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>可追溯局部复核审计单</title><style>*{box-sizing:border-box}body{font:14px/1.6 "Segoe UI","Microsoft YaHei",sans-serif;color:#203237;max-width:1100px;margin:28px auto;padding:0 20px}h1{border-bottom:3px solid #137467;padding-bottom:10px}h2{font-size:18px;margin:25px 0 6px}table{width:100%;border-collapse:collapse;font-size:12px}.scroll{overflow:auto}td,th{border:1px solid #cbd5d6;padding:5px 8px;text-align:left;overflow-wrap:anywhere}th{background:#eaf3f2}img{max-width:100%;max-height:400px}figcaption{font-size:12px}figure{margin:14px 0}p{margin:5px 0}@media print{body{margin:0;max-width:none}thead{display:table-header-group}tr{break-inside:avoid}}details.source input[type=file],label:has(#cells-file),label:has(#polygon-file),body.pixel-preview label:has(#scale-x),body.pixel-preview label:has(#scale-y){display:none}#mode-note{margin:0 0 12px}header h1{max-width:88ch}</style>';
        return (
          '<!DOCTYPE html><html lang="zh-CN"><head>' +
          h +
          "</head><body><h1>可追溯局部复核审计单</h1><p>样本 " +
          esc(a.case_id || "未填写") +
          "　复核者 " +
          esc(a.reviewer || "未填写") +
          "</p><p>开始 " +
          esc(a.started_at) +
          "　结束 " +
          esc(a.finished_at) +
          "（UTC）</p><p>" +
          esc(pack.note) +
          "</p><p>边界复核 " +
          number(a.timings.stage1_seconds) +
          " 秒　点位复核 " +
          number(a.timings.stage2_seconds) +
          " 秒（扣除暂停）。</p>" +
          "<h2>复核前后空间读数</h2><p>" +
          esc(a.readouts.definition) +
          "。近界阈值 20 " +
          unit +
          "。候选表 " +
          a.cells.length +
          " 个点，队列完成 " +
          a.queue.ids.length +
          " 点，改判 " +
          a.cells.filter((c) => c.changed).length +
          " 点。变化 " +
          number(a.readouts.delta_pp) +
          " 个百分点。</p>" +
          table(["时点", "近界阳性", "全部阳性", "存疑", "近界率 %"], measures) +
          '<figure><img alt="最终通道显示和复核前后边界" src="' +
          previewAudit(a) +
          '"><figcaption>同片图像。白色虚线为初始边界，绿色实线为确认边界。' +
          (a.overlay ? "配准叠图 " + esc(a.overlay.identity) + "。" : "") +
          "显示参数 " +
          esc(JSON.stringify(a.display)) +
          "</figcaption></figure>" +
          "<h2>点位复核清单</h2>" +
          table(
            [
              "点位 ID",
              "像素坐标 x,y",
              "原距离 " + unit,
              "新距离 " + unit,
              "初判",
              "终判",
              "改判",
              "本次判读秒数",
            ],
            cells,
          ) +
          "<h2>边界与修改记录</h2>" +
          table(["边界", "顶点数", "像素坐标序列"], boundaries) +
          table(
            ["操作", "时间 UTC", "顶点序号（从 0 起）", "操作前坐标", "操作后坐标"],
            editEvents.map((e) => [
              e.type,
              e.at,
              e.index ?? "—",
              JSON.stringify(e.before),
              JSON.stringify(e.after),
            ]),
          ) +
          "<h2>源文件</h2>" +
          table(["角色", "文件名", "字节", "SHA-256"], sources) +
          "<h2>操作时间线</h2>" +
          table(
            ["阶段", "时间 UTC", "操作", "点位 / 说明"],
            a.events.map((e) => [e.stage, e.at, e.type, e.id ?? e.reason ?? ""]),
          ) +
          "</body></html>"
        );
      }
      function download(format, a) {
        const content =
          format === "json" ? JSON.stringify(a, null, 2) : format === "csv" ? csvText(a) : auditHtml(a);
        const mime = {
            json: "application/json",
            csv: "text/csv;charset=utf-8",
            html: "text/html;charset=utf-8",
          }[format],
          blob = new Blob([content], { type: mime });
        const link = document.createElement("a"),
          url = URL.createObjectURL(blob);
        link.href = url;
        const id = (a.case_id || "review").replace(/[^\p{L}\p{N}._-]/gu, "_").slice(0, 75);
        link.download =
          "tme_" + id + "_" + a.started_at.replace(/\D/g, "").slice(0, 17) + "_audit." + format;
        document.body.append(link);
        link.click();
        link.remove();
        setTimeout(() => URL.revokeObjectURL(url), 30000);
      }
      let savedJson = false;
      window.addEventListener("beforeunload", (e) => {
        if (!savedJson && (state.stage > 0 || state.undo.length)) {
          e.preventDefault();
          e.returnValue = true;
        }
      });
      function exportFiles(formats) {
        if (state.stage !== 3) return;
        try {
          const a = audit();
          formats.forEach((format) => download(format, a));
          if (formats.includes("json")) savedJson = true;
          flag("已生成 " + formats.length + " 份审计文件。");
        } catch (e) {
          flag("导出失败。" + e.message, true);
        }
      }
      buildUi();
      $("scene").onpointerdown = pointerDown;
      $("scene").onpointermove = (e) => {
        if (state.paused) return;
        const p = atPointer(e, !!state.drag);
        if (!p) return;
        if (state.drag) {
          state.polygon[state.drag.index] = p;
          state.center = p;
          draw();
        } else if (state.stage !== 2) {
          state.center = p;
          draw();
        }
      };
      $("scene").onpointerup = pointerUp;
      $("scene").onpointercancel = cancelDrag;
      $("delete-vertex").onclick = deleteVertex;
      $("start1").onclick = start1;
      $("start2").onclick = start2;
      $("pause").onclick = () => pause();
      $("finish").onclick = finish;
      $("undo").onclick = undo;
      for (const b of $("decisions").querySelectorAll("button"))
        b.onclick = () => decide(+b.dataset.value);
      for (const id of ["show-he", "he-opacity", "zoom"]) $(id).oninput = draw;
      $("export").onclick = () => exportFiles(["json", "csv", "html"]);
      for (const f of ["json", "csv", "html"]) $("export-" + f).onclick = () => exportFiles([f]);
      function inputFocus(e) {
        return (
          e.target.isContentEditable ||
          e.target.tagName === "SELECT" ||
          e.target.tagName === "TEXTAREA" ||
          (e.target.tagName === "INPUT" && ["text", "number", "file"].includes(e.target.type))
        );
      }
      document.addEventListener("keydown", (e) => {
        if (inputFocus(e) || e.ctrlKey || e.metaKey || e.altKey || e.repeat) return;
        if (e.code === "Space" && state.stage !== 3 && !state.paused && dimensions()) {
          e.preventDefault();
          state.flash = true;
          if (state.stage) event("flash_cd8_on");
          draw();
          return;
        }
        if (state.paused) return;
        if (e.key.toLowerCase() === "z") {
          e.preventDefault();
          undo();
        } else if (state.stage === 2 && ["0", "1", "2"].includes(e.key)) {
          e.preventDefault();
          decide(+e.key);
        }
      });
      function releaseFlash() {
        if (state.flash) {
          state.flash = false;
          if (state.stage) event("flash_cd8_off");
          draw();
        }
      }
      document.addEventListener("keyup", (e) => {
        if (e.code === "Space" && state.flash) {
          e.preventDefault();
          releaseFlash();
        }
      });
      window.addEventListener("blur", releaseFlash);
      document.addEventListener("visibilitychange", () => {
        if (document.hidden && [1, 2].includes(state.stage) && !state.paused) pause("page_hidden");
      });
      document.addEventListener("dragover", (e) => e.preventDefault());
      document.addEventListener("drop", (e) => e.preventDefault());
      new ResizeObserver(draw).observe($("scene"));
      setInterval(() => {
        if (state.stage === 1 || state.stage === 2) {
          $("timer1").textContent = timerText(elapsed(1));
          $("timer2").textContent = timerText(elapsed(2));
        }
      }, 100);
      function decoded64(text) {
        const s = atob(text),
          a = new Uint8Array(s.length);
        for (let i = 0; i < s.length; i++) a[i] = s.charCodeAt(i);
        return a;
      }
      async function loadBridge() {
        pending++;
        updateUi();
        try {
          for (const role of roles) {
            const layer = pack.channels[role];
            if (!("DecompressionStream" in window))
              throw Error("请使用支持 DecompressionStream 的新版 Edge 或 Chrome 打开。");
            const raw = await new Response(
              new Blob([decoded64(layer.data)])
                .stream()
                .pipeThrough(new DecompressionStream("deflate")),
            ).arrayBuffer();
            const expected = layer.width * layer.height;
            if (raw.byteLength !== expected * { u16: 2, f32: 4, f64: 8 }[layer.format])
              throw Error("内嵌层的像素数异常");
            if (globalThis.crypto?.subtle) {
              const digest = await crypto.subtle.digest("SHA-256", raw);
              const hash = Array.from(new Uint8Array(digest), (b) =>
                b.toString(16).padStart(2, "0"),
              ).join("");
              if (hash !== layer.sha256) throw Error(names[role] + " 像素校验失败，请重新生成工作台。");
            }
            const d = new DataView(raw),
              data =
                layer.format === "u16"
                  ? new Uint16Array(expected)
                  : layer.format === "f32"
                    ? new Float32Array(expected)
                    : new Float64Array(expected);
            for (let i = 0; i < expected; i++)
              data[i] =
                layer.format === "u16"
                  ? d.getUint16(i * 2, true)
                  : layer.format === "f32"
                    ? d.getFloat32(i * 4, true)
                    : d.getFloat64(i * 8, true);
            state.images[role] = {
              width: layer.width,
              height: layer.height,
              data,
              bits: data.BYTES_PER_ELEMENT * 8,
              window: windowFor(data),
            };
            state.sources[role] = {
              name: role,
              width: layer.width,
              height: layer.height,
              bytes: raw.byteLength,
              sha256: layer.sha256,
              format: layer.format,
              original_dtype: layer.original_dtype,
              hash_basis: "未压缩内嵌平面，小端字节",
            };
            displayLayer(role);
            $("info-" + role).textContent =
              layer.width + " × " + layer.height + " · 源 " + layer.original_dtype;
          }
          if (pack.he) {
            const src = "data:image/png;base64," + pack.he.data,
              img = new Image();
            img.src = src;
            await img.decode();
            const cnv = layerCanvas(img.width, img.height);
            cnv.getContext("2d").drawImage(img, 0, 0);
            state.images.he = { width: img.width, height: img.height, canvas: cnv, bits: 8 };
            state.sources.he = {
              name: "已配准明场",
              sha256: pack.he.sha256,
              bytes: pack.he.bytes,
              format: "PNG",
            };
            $("info-he").textContent = "已载入同片叠图";
          }
          state.cells = pack.cells.map((c) => ({
            ...c,
            final: c.initial,
            reviewed: false,
            review_seconds: 0,
          }));
          state.polygon = pack.polygon.length ? readPolygon(JSON.stringify(pack.polygon)) : [];
          $("sample-id").value = pack.case_id;
          $("scale-source").value = pack.scale_source;
          if (!pxOnly) {
            $("scale-x").value = pack.pixel_size_um;
            $("scale-y").value = pack.pixel_size_um;
          }
          $("overlay-name").value = pack.he ? "配准同片明场" : "";
          const [w, h] = dimensions();
          state.center = [(w - 1) / 2, (h - 1) / 2];
          compose();
          document.documentElement.dataset.bridgeReady = "1";
          flag(
            !state.cells.length
              ? "未检出候选点，请先选择添加候选点，在图像上单击补点。"
              : state.polygon.length
                ? "视野已预载，请填写复核者并开始。"
                : "未检测到上皮巢。可手绘边界后开始，缺少边界时无法计算近界队列。",
          );
        } catch (err) {
          flag("预载失败。" + err.message, true);
        } finally {
          pending--;
          updateUi();
          draw();
        }
      }
      updateUi();
      draw();
      loadBridge();
    </script>
  </body>
</html>
