// Interactive figures of the QSP guide. A page asks for one with a line "::widget name key=value | caption"
// (see scripts/qsp.mjs); the build then loads this file on that page only.
//   step     Chebyshev series of a step at the position a, degree d, with or without Jackson damping
//   windows  error distribution of phase estimation for a rectangular and a Kaiser window
(function () {
  const TEAL = "#4a6f72";
  const MAUVE = "#85566d";
  const OCHRE = "#9a6f2a";
  const MUTED = "#8d8c87";
  const GRID = "#e4e3de";
  const W = 640;
  const H = 300;
  const M = { l: 46, r: 16, t: 14, b: 34 };

  const el = (tag, attrs, parent) => {
    const node = document.createElement(tag);
    for (const [k, v] of Object.entries(attrs || {})) {
      if (k === "text") node.textContent = v; else node.setAttribute(k, v);
    }
    if (parent) parent.append(node);
    return node;
  };

  // A plot area with linear axes; returns functions that map data to pixels.
  function frame(xr, yr, xticks, yticks, xlabel, ylabel, fmtY) {
    const sx = (x) => M.l + ((x - xr[0]) / (xr[1] - xr[0])) * (W - M.l - M.r);
    const sy = (y) => H - M.b - ((y - yr[0]) / (yr[1] - yr[0])) * (H - M.t - M.b);
    let s = "";
    for (const x of xticks) {
      s += `<line x1="${sx(x)}" y1="${M.t}" x2="${sx(x)}" y2="${H - M.b}" stroke="${GRID}" stroke-width="1"/>`;
      s += `<text x="${sx(x)}" y="${H - M.b + 16}" text-anchor="middle">${String(x).replace("-", "−")}</text>`;
    }
    for (const y of yticks) {
      s += `<line x1="${M.l}" y1="${sy(y)}" x2="${W - M.r}" y2="${sy(y)}" stroke="${GRID}" stroke-width="1"/>`;
      s += `<text x="${M.l - 7}" y="${sy(y) + 4}" text-anchor="end">${(fmtY ? fmtY(y) : String(y)).replace("-", "−")}</text>`;
    }
    s += `<line x1="${M.l}" y1="${H - M.b}" x2="${W - M.r}" y2="${H - M.b}" stroke="${MUTED}" stroke-width="1"/>`;
    s += `<line x1="${M.l}" y1="${M.t}" x2="${M.l}" y2="${H - M.b}" stroke="${MUTED}" stroke-width="1"/>`;
    if (xlabel) s += `<text x="${(M.l + W - M.r) / 2}" y="${H - 3}" text-anchor="middle" font-style="italic">${xlabel}</text>`;
    if (ylabel) s += `<text x="12" y="${(M.t + H - M.b) / 2}" text-anchor="middle" transform="rotate(-90 12 ${(M.t + H - M.b) / 2})">${ylabel}</text>`;
    return { sx, sy, grid: s };
  }

  const pathOf = (xs, ys, sx, sy, lo, hi) => {
    let d = "";
    for (let i = 0; i < xs.length; i++) {
      const y = Math.max(lo, Math.min(hi, ys[i]));
      d += `${i ? "L" : "M"}${sx(xs[i]).toFixed(1)} ${sy(y).toFixed(1)}`;
    }
    return d;
  };

  function slider(parent, label, min, max, step, value, format) {
    const wrap = el("label", {}, parent);
    el("span", { text: label }, wrap);
    const input = el("input", { type: "range", min, max, step, value }, wrap);
    const out = el("output", { text: format(Number(value)) }, wrap);
    input.addEventListener("input", () => { out.textContent = format(Number(input.value)); });
    return input;
  }

  // ---------------------------------------------------------------- step
  function jackson(N) {
    const g = new Float64Array(N);
    const q = Math.PI / (N + 1);
    for (let k = 0; k < N; k++) g[k] = ((N - k + 1) * Math.cos(q * k) + Math.sin(q * k) / Math.tan(q)) / (N + 1);
    return g;
  }

  function stepWidget(fig) {
    const stage = fig.querySelector(".widget-stage");
    stage.textContent = "";
    const AMP = 0.9;
    const svg = el("div", {}, stage);
    const controls = el("div", { class: "widget-controls" }, stage);
    const dIn = slider(controls, "degree d", 5, 120, 1, fig.dataset.d || 40, (v) => String(v));
    const aIn = slider(controls, "position a", -0.98, 0.98, 0.01, fig.dataset.a || 0, (v) => v.toFixed(2).replace("-", "−"));
    const dampWrap = el("label", {}, controls);
    const damp = el("input", { type: "checkbox" }, dampWrap);
    damp.checked = (fig.dataset.damping || "on") !== "off";
    el("span", { text: "Jackson damping" }, dampWrap);
    const readout = el("p", { class: "widget-readout", "aria-live": "polite" }, stage);

    const n = 1500;
    const th = new Float64Array(n);
    const xs = new Float64Array(n);
    for (let i = 0; i < n; i++) { th[i] = (Math.PI * (i + 0.5)) / n; xs[i] = Math.cos(th[i]); }

    function draw() {
      const d = Number(dIn.value);
      const a = Number(aIn.value);
      const th0 = Math.acos(a);
      const g = damp.checked ? jackson(d + 1) : null;
      const c = new Float64Array(d + 1);
      c[0] = (AMP * (2 * th0 - Math.PI)) / Math.PI;
      for (let k = 1; k <= d; k++) c[k] = (4 * AMP * Math.sin(k * th0)) / (Math.PI * k);
      if (g) for (let k = 0; k <= d; k++) c[k] *= g[k];
      const ys = new Float64Array(n);
      let peak = 0;
      for (let i = 0; i < n; i++) {
        let v = 0;
        for (let k = 0; k <= d; k++) v += c[k] * Math.cos(k * th[i]);
        ys[i] = v;
        if (Math.abs(v) > peak) peak = Math.abs(v);
      }
      // transition: the stretch around the step where P lies between -0.8 AMP and 0.8 AMP
      let i0 = 0;
      while (i0 < n - 1 && th[i0] < th0) i0++;
      let up = i0;
      while (up > 0 && ys[up] < 0.8 * AMP) up--;
      let dn = i0;
      while (dn < n - 1 && ys[dn] > -0.8 * AMP) dn++;
      const wx = xs[up] - xs[dn];
      const wth = th[dn] - th[up];
      const f = frame([-1, 1], [-1.3, 1.3], [-1, -0.5, 0, 0.5, 1], [-1, -0.5, 0, 0.5, 1], "x", "");
      let s = f.grid;
      s += `<rect x="${f.sx(xs[dn])}" y="${M.t}" width="${Math.max(1, f.sx(xs[up]) - f.sx(xs[dn]))}" height="${H - M.t - M.b}" fill="${OCHRE}" opacity="0.13"/>`;
      s += `<line x1="${M.l}" y1="${f.sy(1)}" x2="${W - M.r}" y2="${f.sy(1)}" stroke="${MAUVE}" stroke-dasharray="2 4" stroke-width="1"/>`;
      s += `<line x1="${M.l}" y1="${f.sy(-1)}" x2="${W - M.r}" y2="${f.sy(-1)}" stroke="${MAUVE}" stroke-dasharray="2 4" stroke-width="1"/>`;
      s += `<path d="M${f.sx(-1)} ${f.sy(-AMP)}L${f.sx(a)} ${f.sy(-AMP)}L${f.sx(a)} ${f.sy(AMP)}L${f.sx(1)} ${f.sy(AMP)}" fill="none" stroke="${MUTED}" stroke-width="1.2" stroke-dasharray="5 4"/>`;
      s += `<path d="${pathOf(xs, ys, f.sx, f.sy, -1.3, 1.3)}" fill="none" stroke="${TEAL}" stroke-width="1.8" stroke-linejoin="round"/>`;
      svg.innerHTML = `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="A step at x = ${a.toFixed(2)} and its Chebyshev series of degree ${d}">${s}</svg>`;
      const over = peak > AMP + 1e-9 ? `largest value <b>${peak.toFixed(3)}</b> (the step has ${AMP})` : `largest value <b>${peak.toFixed(3)}</b>`;
      readout.innerHTML = `<span>width of the transition in x: <b>${wx.toFixed(4)}</b></span><span>in the angle: <b>${wth.toFixed(3)}</b> (π/d = ${(Math.PI / d).toFixed(3)})</span><span>${over}</span>`;
    }
    [dIn, aIn, damp].forEach((input) => input.addEventListener("input", draw));
    draw();
  }

  // ---------------------------------------------------------------- windows
  function besselI0(x) {
    let sum = 1;
    let term = 1;
    for (let k = 1; k < 60; k++) {
      term *= (x / (2 * k)) * (x / (2 * k));
      sum += term;
      if (term < 1e-17 * sum) break;
    }
    return sum;
  }

  function windowsWidget(fig) {
    const stage = fig.querySelector(".widget-stage");
    stage.textContent = "";
    const svg = el("div", {}, stage);
    const controls = el("div", { class: "widget-controls" }, stage);
    const nIn = slider(controls, "points N", 32, 128, 8, fig.dataset.n || 64, (v) => String(v));
    const bIn = slider(controls, "Kaiser parameter β", 0, 14, 0.5, fig.dataset.beta || 8, (v) => v.toFixed(1));
    const readout = el("p", { class: "widget-readout", "aria-live": "polite" }, stage);
    const K = 16;          // offsets shown, in units of 2π/N
    const pts = 960;

    // probability of an estimate at the offset k (in bins) for the window w with sum |w|^2 = 1
    function kernel(w) {
      const N = w.length;
      const ks = new Float64Array(pts + 1);
      const ps = new Float64Array(pts + 1);
      for (let i = 0; i <= pts; i++) {
        const k = -K + (2 * K * i) / pts;
        const phi = (2 * Math.PI * k) / N;
        let re = 0;
        let im = 0;
        for (let m = 0; m < N; m++) { re += w[m] * Math.cos(m * phi); im += w[m] * Math.sin(m * phi); }
        ks[i] = k;
        ps[i] = (re * re + im * im) / N;
      }
      return { ks, ps };
    }

    // half-width of the main lobe (first minimum) and the largest side lobe relative to its maximum, in dB
    function lobes(ks, ps) {
      const mid = pts / 2;
      let i = mid;
      while (i < pts - 1 && ps[i + 1] < ps[i]) i++;
      let side = 0;
      for (let j = i; j <= pts; j++) if (ps[j] > side) side = ps[j];
      return { half: ks[i], db: 10 * Math.log10(side / ps[mid]) };
    }

    function draw() {
      const N = Number(nIn.value);
      const beta = Number(bIn.value);
      const rect = new Float64Array(N).fill(1 / Math.sqrt(N));
      const kai = new Float64Array(N);
      let norm = 0;
      for (let m = 0; m < N; m++) {
        const t = (2 * m) / (N - 1) - 1;
        kai[m] = besselI0(beta * Math.sqrt(Math.max(0, 1 - t * t)));
        norm += kai[m] * kai[m];
      }
      for (let m = 0; m < N; m++) kai[m] /= Math.sqrt(norm);
      const r = kernel(rect);
      const k = kernel(kai);
      const lg = (ps) => Array.from(ps, (p) => Math.log10(Math.max(p, 1e-14)));
      const f = frame([-K, K], [-12, 0.3], [-16, -8, 0, 8, 16], [-12, -9, -6, -3, 0], "error of the estimate, in units of 2π/N", "probability", (y) => (y === 0 ? "1" : `10^${y}`));
      let s = f.grid.replace(/10\^(−?\d+)/g, '10<tspan baseline-shift="super" font-size="9">$1</tspan>');
      s += `<path d="${pathOf(r.ks, lg(r.ps), f.sx, f.sy, -12, 0.3)}" fill="none" stroke="${MUTED}" stroke-width="1.4" stroke-linejoin="round"/>`;
      s += `<path d="${pathOf(k.ks, lg(k.ps), f.sx, f.sy, -12, 0.3)}" fill="none" stroke="${TEAL}" stroke-width="1.8" stroke-linejoin="round"/>`;
      s += `<text x="${W - M.r - 6}" y="${M.t + 14}" text-anchor="end" style="fill:${MUTED}">rectangular window</text>`;
      s += `<text x="${W - M.r - 6}" y="${M.t + 30}" text-anchor="end" style="fill:${TEAL};font-weight:600">Kaiser window, β = ${beta.toFixed(1)}</text>`;
      svg.innerHTML = `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="Error distribution of phase estimation with ${N} points for a rectangular and a Kaiser window">${s}</svg>`;
      const lr = lobes(r.ks, r.ps);
      const lk = lobes(k.ks, k.ps);
      const side = (l) => (l.db < -135 ? "below −135 dB" : `${l.db.toFixed(0).replace("-", "−")} dB`);
      readout.innerHTML = `<span>largest side lobe: <b>${side(lr)}</b> (rectangular), <b>${side(lk)}</b> (Kaiser)</span><span>half-width of the main lobe: <b>${lr.half.toFixed(2)}</b> and <b>${lk.half.toFixed(2)}</b> bins</span>`;
    }
    [nIn, bIn].forEach((input) => input.addEventListener("input", draw));
    draw();
  }

  const WIDGETS = { step: stepWidget, windows: windowsWidget };
  document.querySelectorAll("figure.widget[data-widget]").forEach((fig) => {
    const make = WIDGETS[fig.dataset.widget];
    if (make) make(fig);
  });
})();
