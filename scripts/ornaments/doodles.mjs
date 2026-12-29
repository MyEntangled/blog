// Hand-drawn doodles for the MyEntangled blog (underlines, arrows, the hero plot of T_12),
// drawn once with rough.js and saved as SVG in public/ornaments/. The SVG files are committed;
// this script is only needed to redraw them:
//
//   npm install --no-save roughjs && node scripts/ornaments/doodles.mjs
import fs from "node:fs";
import path from "node:path";
import { createRequire } from "node:module";
import { fileURLToPath } from "node:url";

const require = createRequire(import.meta.url);
const rough = require(process.env.ROUGHJS || "roughjs/bundled/rough.cjs.js");
const gen = rough.generator();
const here = path.dirname(fileURLToPath(import.meta.url));
const out = process.argv[2] || path.join(here, "..", "..", "public", "ornaments");
fs.mkdirSync(out, { recursive: true });

const INK = "#33302d";
const TEAL = "#4f7174";
const MAUVE = "#875f73";
const OCHRE = "#b8863b";
const BLUE = "#456d9f";

const tidy = (d) => d.replace(/-?\d+\.\d+/g, (v) => String(Math.round(parseFloat(v) * 10) / 10));

function paths(drawable, extra = "") {
  return gen.toPaths(drawable).map((p) => {
    const fill = p.fill && p.fill !== "none" ? p.fill : "none";
    return `<path d="${tidy(p.d)}" stroke="${p.stroke}" stroke-width="${p.strokeWidth}" fill="${fill}" stroke-linecap="round" stroke-linejoin="round"${extra}/>`;
  }).join("");
}

function save(name, vb, body, attrs = "") {
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="${vb}"${attrs}>${body}</svg>\n`;
  fs.writeFileSync(path.join(out, name), svg);
  console.log(name, svg.length, "bytes");
}

const curve = (pts, o) => gen.curve(pts, { roughness: 0.9, bowing: 0.6, ...o });
const line = (x1, y1, x2, y2, o) => gen.line(x1, y1, x2, y2, { roughness: 0.9, bowing: 0.8, ...o });

// --- squiggly underline (used as a CSS mask, so its colour comes from CSS)
{
  const pts = [];
  for (let i = 0; i <= 40; i++) {
    const x = 4 + i * 5.8;
    pts.push([x, 10 + 4.2 * Math.sin(i * 0.95) + (i % 7 === 3 ? 0.6 : 0)]);
  }
  save("underline-squiggle.svg", "0 0 240 20", paths(curve(pts, { stroke: "#000", strokeWidth: 3.2, seed: 7, roughness: 0.6 })), ' preserveAspectRatio="none"');
}


// --- curly arrow pointing right-down
{
  const body = paths(curve([[8, 14], [40, 6], [70, 18], [62, 40], [44, 34], [56, 22], [92, 30], [118, 52]], { stroke: MAUVE, strokeWidth: 2.6, seed: 5, roughness: 0.7 }))
    + paths(line(118, 52, 102, 50, { stroke: MAUVE, strokeWidth: 2.6, seed: 2 }))
    + paths(line(118, 52, 114, 37, { stroke: MAUVE, strokeWidth: 2.6, seed: 4 }));
  save("arrow-curly.svg", "0 0 128 64", body);
}

// --- sparkle (Nina's little stars)
{
  const s = "M 20 2 C 21 13 27 19 38 20 C 27 21 21 27 20 38 C 19 27 13 21 2 20 C 13 19 19 13 20 2 Z";
  save("sparkle.svg", "0 0 40 40", `<path d="${s}" fill="#e8c77d" stroke="${OCHRE}" stroke-width="1.6" stroke-linejoin="round"/>`);
}

// --- wavy section divider (a hand-drawn wavefunction)
{
  const pts = [];
  for (let i = 0; i <= 90; i++) {
    const x = 4 + i * 6.6;
    const env = Math.exp(-(((i - 45) / 26) ** 2));
    pts.push([x, 22 + 15 * env * Math.sin(i * 0.62)]);
  }
  save("divider-wave.svg", "0 0 600 44", paths(curve(pts, { stroke: "#000", strokeWidth: 2.4, seed: 21, roughness: 0.55 })), ' preserveAspectRatio="none"');
}

// --- hero sketch: T_12(x) on [-1, 1], its extrema crowding at the ends
{
  const W = 560, H = 420;
  const X0 = 64, X1 = 500, YM = 214, A = 118;  // x in [-1,1] -> [X0,X1]; y in [-1,1] -> YM -/+ A
  const n = 12;
  const px = (x) => X0 + ((x + 1) / 2) * (X1 - X0);
  const py = (y) => YM - y * A;
  const T = (x) => Math.cos(n * Math.acos(Math.max(-1, Math.min(1, x))));
  const pts = [];
  for (let k = 0; k <= 288; k++) {
    const th = Math.PI * (1 - k / 288);           // sample uniformly in the angle
    const x = Math.cos(th);
    pts.push([px(x), py(T(x))]);
  }
  let body = "";
  // axes
  body += paths(line(X0 - 30, YM, X1 + 34, YM, { stroke: INK, strokeWidth: 1.8, seed: 1, roughness: 0.7 }));
  body += paths(line(X1 + 34, YM, X1 + 22, YM - 7, { stroke: INK, strokeWidth: 1.8, seed: 2 }));
  body += paths(line(X1 + 34, YM, X1 + 22, YM + 7, { stroke: INK, strokeWidth: 1.8, seed: 3 }));
  body += paths(line(px(0), YM + A + 30, px(0), YM - A - 34, { stroke: INK, strokeWidth: 1.8, seed: 4, roughness: 0.7 }));
  body += paths(line(px(0), YM - A - 34, px(0) - 7, YM - A - 22, { stroke: INK, strokeWidth: 1.8, seed: 5 }));
  body += paths(line(px(0), YM - A - 34, px(0) + 7, YM - A - 22, { stroke: INK, strokeWidth: 1.8, seed: 6 }));
  // the bounds |P| <= 1
  for (const [y, s] of [[1, 7], [-1, 8]]) {
    body += paths(line(X0, py(y), X1, py(y), { stroke: "#9d9187", strokeWidth: 1.3, seed: s, roughness: 0.4 }), ' stroke-dasharray="6 7"');
  }
  // the curve, drawn as one path so it can be animated
  const curvePaths = gen.toPaths(curve(pts, { stroke: TEAL, strokeWidth: 3, seed: 12, roughness: 0.45, bowing: 0.2, disableMultiStroke: true }));
  body += curvePaths.map((p) => `<path class="sketch-curve" d="${tidy(p.d)}" stroke="${TEAL}" stroke-width="3" fill="none" stroke-linecap="round" stroke-linejoin="round" pathLength="1"/>`).join("");
  // extrema of T_12 at cos(pi j / n): dots on the curve and ticks on the axis
  for (let j = 0; j <= n; j++) {
    const x = Math.cos((Math.PI * j) / n);
    body += paths(gen.circle(px(x), py(T(x)), 8.5, { stroke: MAUVE, strokeWidth: 1.6, fill: "#e2c6d3", fillStyle: "solid", roughness: 0.6, seed: 30 + j }));
    body += paths(line(px(x), YM - 6, px(x), YM + 6, { stroke: MAUVE, strokeWidth: 2, seed: 50 + j, roughness: 0.4 }));
  }
  // labels (Caveat comes from the page, the SVG is inlined)
  const text = (x, y, s, size = 26, fill = INK, anchor = "middle", extra = "") =>
    `<text x="${x}" y="${y}" font-family="Caveat, 'Comic Sans MS', cursive" font-weight="600" font-size="${size}" fill="${fill}" text-anchor="${anchor}"${extra}>${s}</text>`;
  body += text(px(-1), YM + A + 36, "−1");
  body += text(px(1), YM + A + 36, "1");
  body += text(X1 + 34, YM + 30, "x", 26, INK, "middle");
  body += text(px(0) + 14, YM - A - 24, `T<tspan font-size="18" dy="6">12</tspan><tspan dy="-6">(x)</tspan>`, 26, TEAL, "start");
  // annotations
  body += text(X1 + 40, 34, "wiggles packed", 27, MAUVE, "end");
  body += text(X1 + 40, 60, "near the ends", 27, MAUVE, "end");
  const tip = [X1 + 10, 148];
  body += paths(curve([[X1 + 30, 70], [X1 + 42, 100], [X1 + 30, 130], tip], { stroke: MAUVE, strokeWidth: 2.2, seed: 70, roughness: 0.6 }));
  body += paths(line(tip[0], tip[1], tip[0] + 3, tip[1] - 12, { stroke: MAUVE, strokeWidth: 2.2, seed: 71 }));
  body += paths(line(tip[0], tip[1], tip[0] + 12, tip[1] - 5, { stroke: MAUVE, strokeWidth: 2.2, seed: 72 }));
  body += text(px(0) - 8, YM + A + 64, "spread out in the middle", 24, "#6b625b", "middle");
  save("sketch-chebyshev.svg", `0 0 ${W} ${H}`, body, ' class="sketch" role="img" aria-label="Hand-drawn plot of the Chebyshev polynomial T12 on [−1, 1]: its extrema are spread out in the middle and packed near the ends."');
}
