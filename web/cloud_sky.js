// Watercolor cloud sky (plan slice S2): atlas layout, per-variant cloud
// layouts, cloudCover mapping and a canvas-2D atlas painter.
//
// Pure module: no THREE, no DOM. `visual_atmosphere.js` builds the one
// CanvasTexture from `paintCloudAtlas(ctx)` and one instanced quad pool from
// `cloudPlan(variant, cover, tier)`. `tests/js/atmosphere_clouds_test.mjs`
// checks the same numbers in Node.
//
// Atlas: 1024x1024 canvas, 4x2 cells of 256x512 px (art box 240x496, 8 px bleed).
//   row 0: stratocumulus, cumulusHumilis, cumulusCongestus, cumulusNimbus
//   row 1: altostratus, cirrus, virga, wash
// Watercolor cells: one closed silhouette filled once, cream -> warm -> wet
// slate value bands, 300..800 brush strokes, a soft wet rim on the underside
// and shadow side, and fine hatching in the underbelly. No visible circles.
// Every cell keeps its art 8 px inside the cell edge (BLEED), and the UV rect
// handed to the pool is grown by that 8 px bleed ring, so linear filtering
// never reaches a hard cell edge.
//
// One pool, one material, one draw call: 14 cloud quads max on Q2, 8 on Q1,
// 3 on Q0 phone. `cloudCover` (0..1, from variantLook: clock row + weather
// state) fades slots in smoothly through a threshold + ramp per slot; nothing
// pops. Layouts differ per variant: west bank with right side open for
// clearDawn and gathering, full cover for storm, blanket for mistyMorning,
// warm cirrus streaks for goldenDusk, patches around the moon for
// moonlitNight. Virga hangs under the gathering congestus bank only. Birds
// (5 flecks, one Points draw) fly for clearDawn and goldenDusk only, Q1/Q2.

const clamp01 = v => Math.min(1, Math.max(0, Number.isFinite(Number(v)) ? Number(v) : 0));

export const ATLAS_SIZE = 1024;
export const COLS = 4;
export const ROWS = 2;
export const CELL_W = ATLAS_SIZE / COLS;   // 256
export const CELL_H = ATLAS_SIZE / ROWS;   // 512
export const BLEED = 8;                    // px of clear margin inside every cell
export const CLOUD_CELL_NAMES = Object.freeze([
  'stratocumulus', 'cumulusHumilis', 'cumulusCongestus', 'cumulusNimbus',
  'altostratus', 'cirrus', 'virga', 'wash',
]);

const cellIndex = (name) => CLOUD_CELL_NAMES.indexOf(name);

// Painted band height (px) inside the 240x496 art box per cell. Each sprite
// samples only its band (grown by the 8 px bleed), so the quad aspect equals
// the painted shape's own aspect (240 / bandH) and the shape keeps its true
// proportions on screen whatever the quad is sized to.
export const CELL_BAND = Object.freeze({
  stratocumulus: 112, cumulusHumilis: 150, cumulusCongestus: 400, cumulusNimbus: 150,
  altostratus: 90, cirrus: 90, virga: 440, wash: 496,
});

// Cell metadata + UV rects. uv is the exact cell in Three UV space (v up,
// canvas row 0 is the top); bleedUv grows that rect by BLEED px on all sides,
// clamped to the atlas.
export const CLOUD_CELLS = Object.freeze(CLOUD_CELL_NAMES.map((name, index) => {
  const col = index % COLS;
  const row = Math.floor(index / COLS);
  const x = col * CELL_W;
  const y = row * CELL_H;
  const u0 = x / ATLAS_SIZE, u1 = (x + CELL_W) / ATLAS_SIZE;
  const v1 = 1 - y / ATLAS_SIZE, v0 = 1 - (y + CELL_H) / ATLAS_SIZE;
  const bx0 = Math.max(0, x - BLEED), bx1 = Math.min(ATLAS_SIZE, x + CELL_W + BLEED);
  const by0 = Math.max(0, y - BLEED), by1 = Math.min(ATLAS_SIZE, y + CELL_H + BLEED);
  const bandH = CELL_BAND[name];
  const bandY0 = y + Math.round((CELL_H - bandH) / 2);
  const bandY1 = bandY0 + bandH;
  const qx0 = x + BLEED, qx1 = x + CELL_W - BLEED;
  const qy0 = Math.max(y, bandY0 - BLEED), qy1 = Math.min(y + CELL_H, bandY1 + BLEED);
  const aspect = (CELL_W - 2 * BLEED) / bandH;
  return Object.freeze({
    index, name, col, row, x, y, w: CELL_W, h: CELL_H,
    band: Object.freeze({ y0: bandY0, y1: bandY1, h: bandH }),
    aspect,
    quadUv: Object.freeze({
      u0: qx0 / ATLAS_SIZE, v0: 1 - qy1 / ATLAS_SIZE,
      u1: qx1 / ATLAS_SIZE, v1: 1 - qy0 / ATLAS_SIZE,
    }),
    // art box: cell rect inset by BLEED on every side
    art: Object.freeze({ x0: x + BLEED, y0: y + BLEED, x1: x + CELL_W - BLEED, y1: y + CELL_H - BLEED }),
    uv: Object.freeze({ u0, v0, u1, v1 }),
    bleedUv: Object.freeze({
      u0: bx0 / ATLAS_SIZE, v0: 1 - by1 / ATLAS_SIZE,
      u1: bx1 / ATLAS_SIZE, v1: 1 - by0 / ATLAS_SIZE,
      px: BLEED,
    }),
  });
}));

export function cellByName(name) {
  const i = cellIndex(name);
  return i < 0 ? null : CLOUD_CELLS[i];
}

// ------------------------------------------------------------- painter -----
// Hand-painted watercolor method, in this order for every cloud cell:
//   1. one closed silhouette path, filled once (no circle seams),
//   2. value bands top to bottom (cream top, warm mid, wet slate underbelly)
//      as one soft vertical gradient,
//   3. 300..800 short semi-transparent brush strokes along the form,
//   4. a soft wet rim (dark, 2..4 px) on the underside and shadow side only,
//   5. fine sparse hatching in the underbelly shade.
// Deterministic PRNG so the atlas pixels are identical on every load.
function mulberry32(seed) {
  let a = seed >>> 0;
  return function rng() {
    a = (a + 0x6D2B79F5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

const CREAM = '242,234,216';   // #F2EAD8 paper highlight
const SAND = '232,217,195';    // #E8D9C3 warm sand mid
const GOLD = '246,194,122';    // #F6C27A lit rim
const BURNT = '166,90,58';     // #A65A3A burnt umber
const MID = '176,180,176';     // warm grey between sand and steel
const STEEL = '128,138,140';   // wet grey mid
const SLATE = '91,101,102';    // #5B6566 slate underside
const INK = '46,56,66';        // deep wet underside

const rgba = (c, a) => `rgba(${c},${Math.max(0, Math.min(1, a)).toFixed(3)})`;

function pointInPoly(x, y, pts) {
  let inside = false;
  for (let i = 0, j = pts.length - 1; i < pts.length; j = i++) {
    const xi = pts[i][0], yi = pts[i][1], xj = pts[j][0], yj = pts[j][1];
    if (((yi > y) !== (yj > y)) && (x < (xj - xi) * (y - yi) / (yj - yi) + xi)) inside = !inside;
  }
  return inside;
}
function bez(p0, p1, p2, p3, n) {
  const out = [];
  for (let i = 0; i <= n; i++) {
    const t = i / n, u = 1 - t;
    out.push([
      u * u * u * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t * t * t * p3[0],
      u * u * u * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t * t * t * p3[1],
    ]);
  }
  return out;
}

// One closed cloud silhouette: flat base (left -> right), rounded side up to
// the shoulder, a crown of small cauliflower bumps (right -> left) only on the
// top edge, and the other side back down to the base. With waistW < halfW the
// sides flare from the base, pull into a narrow waist, then bulge out to the
// shoulder (the congestus tower).
function heapOutline(rng, o) {
  const { cx, baseY, halfW, waistW, shoulderW, shoulderY, crownTop, bumps } = o;
  const pts = [];
  const N = 12;
  for (let i = 0; i <= N; i++) {
    const t = i / N;
    pts.push([cx - halfW + 2 * halfW * t, baseY + Math.sin(Math.PI * t) * 2.5]);
  }
  const side = (sgn) => {
    if (waistW >= halfW * 0.94) {
      // plain rounded heap: convex side bulging to the shoulder
      const dy = baseY - shoulderY;
      return bez([cx + sgn * halfW, baseY], [cx + sgn * (halfW + 7), baseY - dy * 0.40], [cx + sgn * (halfW - 2), baseY - dy * 0.78], [cx + sgn * shoulderW, shoulderY], 16);
    }
    // tower (S3 fix): straight sides through a gentle waist, no S-wave. The
    // half-width runs linearly from base to shoulder with one smooth inward
    // pinch, so the tower reads as one solid column, not a curtain.
    const pinch = Math.max(0, (halfW + shoulderW) / 2 - waistW + Math.max(0, halfW - shoulderW) * 0.35);
    const dy = baseY - shoulderY;
    const sidePts = [];
    const M = 22;
    for (let i = 0; i <= M; i++) {
      const t = i / M;
      const w = halfW + (shoulderW - halfW) * t - pinch * Math.sin(Math.PI * t);
      sidePts.push([cx + sgn * w, baseY - dy * t]);
    }
    return sidePts;
  };
  const right = side(1);
  pts.push(...right.slice(1));
  // crown: lobes across [cx + shoulderW .. cx - shoulderW], right to left.
  // S3 fix: each lobe is a low, broad dome (height ~ 0.5 rx, smooth power) so
  // two or three lobes read as one soft crown cap, not long fingers.
  const span = 2 * shoulderW;
  const wts = [];
  let wtot = 0;
  for (let k = 0; k < bumps; k++) { const w = 0.72 + 0.56 * rng(); wts.push(w); wtot += w; }
  let acc = 0;
  for (let k = 0; k < bumps; k++) {
    const t0 = acc / wtot, t1 = (acc + wts[k]) / wtot;
    acc += wts[k];
    const xr = cx + shoulderW - span * t0;
    const xl = cx + shoulderW - span * t1;
    const xc = (xr + xl) / 2, rx = Math.abs(xr - xl) / 2;
    const valley = crownTop + rx * (0.46 + 0.22 * rng());
    const peak = crownTop + (rng() - 0.5) * 3;
    const h = Math.max(4, valley - peak);
    const M = 10;
    for (let i = 1; i <= M; i++) {
      const a = Math.PI * i / M;
      pts.push([xc + rx * Math.cos(a), valley - h * Math.pow(Math.sin(a), 0.82)]);
    }
  }
  const left = side(-1).slice().reverse();
  pts.push(...left.slice(1, left.length - 1));
  // one continuous rim: right shoulder -> right base -> base (right to left)
  // -> left base -> left shoulder. (The old ...left.slice(0, 3) jumped from
  // the left base back up to the left shoulder, and wetRim stroked that jump
  // as a thin straight vertical line through every heap cell.)
  // (left[] runs shoulder -> base, so it is reversed here: base -> shoulder)
  const rim = [...right.slice().reverse(), ...pts.slice(1, N + 1).reverse(), ...left.slice().reverse()];
  return { pts, rim, crownLine: shoulderY, shoulderY };
}

// Dark wall silhouette: near-vertical full-width sides, flat base, and a torn
// ragged top edge: sharp irregular teeth of uneven width and height (some deep
// tears, some shallow nicks), not round lobes.
function wallOutline(rng, xl, xr, baseY, topY, depth, teeth) {
  const pts = [];
  const N = 12;
  for (let i = 0; i <= N; i++) {
    const t = i / N;
    pts.push([xl + (xr - xl) * t, baseY + Math.sin(Math.PI * t) * 2]);
  }
  const shoulderY = topY + depth + 20;
  const right = bez([xr, baseY], [xr, baseY - (baseY - shoulderY) * 0.4], [xr - 2, baseY - (baseY - shoulderY) * 0.75], [xr - 4, shoulderY], 10);
  pts.push(...right.slice(1));
  // torn top: walk right to left with uneven tooth widths and heights
  let x = xr - 4;
  const xEnd = xl + 4;
  const topStart = pts.length;
  const avg = (x - xEnd) / teeth;
  while (x > xEnd + avg * 0.5) {
    const w = Math.min(avg * (0.55 + 1.0 * rng()), x - xEnd);
    const deep = rng() < 0.32;
    const v1 = topY + depth * (deep ? 0.55 + 0.4 * rng() : 0.28 + 0.3 * rng());
    const p1 = topY + depth * (deep ? 0.02 + 0.12 * rng() : 0.12 + 0.2 * rng());
    const v2 = topY + depth * (0.34 + 0.36 * rng());
    const p2 = topY + depth * (0.10 + 0.28 * rng());
    pts.push([x - w * 0.12, v1]);
    pts.push([x - w * 0.42, p1]);
    pts.push([x - w * 0.56, v2]);
    pts.push([x - w * 0.84, p2]);
    x -= w;
  }
  const topEnd = pts.length;
  pts.push([xEnd, shoulderY]);
  const left = bez([xl + 4, shoulderY], [xl + 2, baseY - (baseY - shoulderY) * 0.75], [xl, baseY - (baseY - shoulderY) * 0.4], [xl, baseY], 10);
  pts.push(...left.slice(1, left.length - 1));
  const topContour = pts.slice(topStart, topEnd).sort((a, b) => a[0] - b[0]);
  // continuous rim: right shoulder -> right base -> base -> left base -> left
  // shoulder (no jump from the base up to the left shoulder)
  return { pts, rim: [...right.slice().reverse(), ...pts.slice(1, N + 1).reverse(), ...left.slice().reverse()], topContour, shoulderY, topY };
}

function fillPoly(g, pts, style) {
  g.beginPath();
  g.moveTo(pts[0][0], pts[0][1]);
  for (let i = 1; i < pts.length; i++) g.lineTo(pts[i][0], pts[i][1]);
  g.closePath();
  g.fillStyle = style;
  g.fill();
}
function strokeLine(g, pts, style, lw, cap = 'round') {
  g.beginPath();
  g.moveTo(pts[0][0], pts[0][1]);
  for (let i = 1; i < pts.length; i++) g.lineTo(pts[i][0], pts[i][1]);
  g.strokeStyle = style;
  g.lineWidth = lw;
  g.lineCap = cap;
  g.lineJoin = 'round';
  g.stroke();
}

// Value bands: one vertical gradient over the shape height.
function bandFill(g, pts, topY, botY, stops) {
  const gx = pts[0][0];
  const grad = g.createLinearGradient(gx, topY, gx, botY);
  for (const [t, col, a] of stops) grad.addColorStop(t, rgba(col, a));
  fillPoly(g, pts, grad);
}

// Brush texture: short semi-transparent strokes inside the silhouette, colour
// by depth band (cream top, sand mid, slate underbelly), angle following the
// crown curve near the top and flattening into the belly.
function brushTexture(g, rng, pts, o) {
  const { x0, x1, topY, botY, cx, halfW, count, dark, palette, angleK = 0.95, len = [12, 34], width = [2, 6], alpha = [0.06, 0.17] } = o;
  let placed = 0, guard = 0;
  while (placed < count && guard < count * 16) {
    guard += 1;
    const x = x0 + rng() * (x1 - x0);
    const y = topY + rng() * (botY - topY);
    if (!pointInPoly(x, y, pts)) continue;
    placed += 1;
    const depth = (y - topY) / Math.max(1, botY - topY);
    const pal = dark
      ? (depth < 0.3 ? palette.lit : depth < 0.66 ? palette.mid : palette.dark)
      : (depth < 0.3 ? palette.lit : depth < 0.64 ? palette.mid : palette.dark);
    const col = pal[Math.floor(rng() * pal.length)];
    const a = alpha[0] + rng() * (alpha[1] - alpha[0]);
    const L = len[0] + rng() * (len[1] - len[0]);
    const w = width[0] + rng() * (width[1] - width[0]);
    const domeRaw = -(x - cx) / Math.max(1, halfW) * angleK * (1 - depth) * (1 - depth);
    const dome = Math.max(-0.6, Math.min(0.6, domeRaw)); // never steeper than ~34 deg: no vertical threads
    const ang = dome + (rng() - 0.5) * 0.34;
    const dx = Math.cos(ang) * L, dy = Math.sin(ang) * L;
    const ax0 = x - dx * 0.5, ay0 = y - dy * 0.5, ax1 = x + dx * 0.5, ay1 = y + dy * 0.5;
    if (ax0 < x0 || ax1 < x0 || ax1 > x1 || ax0 > x1 || ay0 < topY || ay1 < topY || ay1 > botY || ay0 > botY) continue;
    const bend = (rng() - 0.5) * L * 0.34;
    const mx = Math.min(x1, Math.max(x0, x + dx * 0.5 - Math.sin(ang) * bend));
    const my = Math.min(botY, Math.max(topY, y + dy * 0.5 + Math.cos(ang) * bend));
    g.beginPath();
    g.moveTo(x - dx * 0.5, y - dy * 0.5);
    g.quadraticCurveTo(mx, my, x + dx * 0.5, y + dy * 0.5);
    g.strokeStyle = rgba(col, a);
    g.lineWidth = w;
    g.lineCap = 'round';
    g.stroke();
  }
}

// Soft wet rim: a darker gradient stroke on the underside and shadow side only
// (2..4 px), fading to nothing up the shoulder. No ink outline on the crown.
function wetRim(g, rim, topFadeY, baseY, col, strength = 1) {
  const gx = rim[Math.floor(rim.length / 2)][0];
  const grad = g.createLinearGradient(gx, topFadeY, gx, baseY);
  grad.addColorStop(0.00, rgba(col, 0));
  grad.addColorStop(0.45, rgba(col, 0.16 * strength));
  grad.addColorStop(1.00, rgba(col, 0.52 * strength));
  strokeLine(g, rim, grad, 3.4, 'round');
  const grad2 = g.createLinearGradient(gx, topFadeY, gx, baseY);
  grad2.addColorStop(0.00, rgba(col, 0));
  grad2.addColorStop(0.55, rgba(col, 0.10 * strength));
  grad2.addColorStop(1.00, rgba(col, 0.32 * strength));
  strokeLine(g, rim, grad2, 1.7, 'round');
}

// Fine, sparse hatching in the underbelly shade only.
function hatch(g, rng, pts, x0, x1, y0, y1, count, col = INK) {
  let placed = 0, guard = 0;
  while (placed < count && guard < count * 8) {
    guard += 1;
    const x = x0 + rng() * (x1 - x0);
    const y = y0 + rng() * (y1 - y0);
    if (!pointInPoly(x, y, pts)) continue;
    placed += 1;
    const L = 12 + rng() * 18;
    const ang = -0.34 + rng() * 0.2;
    const ex = x + Math.cos(ang) * L, ey = y + Math.sin(ang) * L;
    if (ex < x0 || ex > x1 || ey < y0 || ey > y1) continue;
    g.beginPath();
    g.moveTo(x, y);
    g.lineTo(x + Math.cos(ang) * L, y + Math.sin(ang) * L);
    g.strokeStyle = rgba(col, 0.06 + rng() * 0.08);
    g.lineWidth = 0.7 + rng() * 0.6;
    g.stroke();
  }
}

// Smooth deterministic 2D value noise (0..1) for the cloud-edge fringes.
function valueNoise2(x, y) {
  const ix = Math.floor(x), iy = Math.floor(y), fx = x - ix, fy = y - iy;
  const h = (i, j) => {
    let n = (Math.imul(i, 374761393) + Math.imul(j, 668265263)) | 0;
    n = Math.imul(n ^ (n >>> 13), 1274126177) | 0;
    return ((n ^ (n >>> 16)) >>> 0) / 4294967296;
  };
  const u = fx * fx * (3 - 2 * fx), v = fy * fy * (3 - 2 * fy);
  const a = h(ix, iy), b = h(ix + 1, iy), c = h(ix, iy + 1), d = h(ix + 1, iy + 1);
  return a + (b - a) * u + (c - a) * v + (a - b - c + d) * u * v;
}

// Erase the lower part of a painted cell so the ceiling's underside does not
// end in a straight cut across open sky. Smooth = one soft gradient wipe;
// ragged = a soft bottom fade plus 2D value-noise radial blobs (no columns,
// so no stripe can show: the alpha is blended across x and y).
// Every rect is clamped to [x0, x1] and [topLimit, topLimit + fh + 8] so the
// 8 px cell bleed is kept.
function eraseBottom(g, x0, x1, baseY, fh, rng) {
  if (!(fh > 0)) return;
  const top = baseY - fh;
  g.save();
  g.globalCompositeOperation = 'destination-out';
  // 1. smooth bottom fade: alpha 0 at baseY
  const fadeTop = baseY - fh * 0.85;
  const fg = g.createLinearGradient(x0, fadeTop, x0, baseY);
  fg.addColorStop(0, 'rgba(0,0,0,0)');
  fg.addColorStop(0.55, 'rgba(0,0,0,0.45)');
  fg.addColorStop(1, 'rgba(0,0,0,1)');
  g.fillStyle = fg;
  g.fillRect(x0, fadeTop, x1 - x0, baseY - fadeTop + 4);
  if (rng) {
    // 2. value-noise blob wipe: soft radial bites of uneven depth and width,
    //    placed from 2D noise so adjacent columns never step in alpha.
    const seeds = mulberry32(0x51A7 + Math.round(x0) * 31 + Math.round(baseY) * 7);
    const n = 22;
    for (let j = 0; j < n; j++) {
      const u = (j + 0.5 + (seeds() - 0.5) * 0.9) / n;
      const px = x0 + (x1 - x0) * u;
      const nz = valueNoise2(u * 6.3 + 3.1, j * 0.41 + 1.7);
      const r = fh * (0.30 + 0.42 * nz);
      // keep the whole blob inside [x0, x1] x [top, baseY + 4]: the cell bleed
      // holds and the wipe never reaches above the taper top (no holes above it)
      const rr = Math.min(r, px - x0, x1 - px);
      if (rr < 3 || 2 * rr > fh + 4) continue;
      const py = Math.min(Math.max(baseY - fh * (0.30 + 0.34 * valueNoise2(u * 5.1 + 9.2, 4.4)), top + rr), baseY + 4 - rr);
      const rx0 = Math.max(x0, px - rr), rx1 = Math.min(x1, px + rr);
      const ry0 = Math.max(top, py - rr), ry1 = Math.min(baseY + 4, py + rr);
      if (rx1 - rx0 < 1 || ry1 - ry0 < 1) continue;
      const rg = g.createRadialGradient(px, py, 0, px, py, rr);
      rg.addColorStop(0, 'rgba(0,0,0,0.80)');
      rg.addColorStop(0.45, 'rgba(0,0,0,0.48)');
      rg.addColorStop(1, 'rgba(0,0,0,0)');
      g.fillStyle = rg;
      g.fillRect(rx0, ry0, rx1 - rx0, ry1 - ry0);
    }
    // 3. small fluffy scallops along the top of the wipe: the alpha edge of
    //    the fade is bumpy (radius 5..11 px), never a straight line
    const n2 = 60;
    for (let j = 0; j < n2; j++) {
      const u = (j + 0.5 + (seeds() - 0.5) * 0.9) / n2;
      const px = x0 + (x1 - x0) * u;
      if (px - x0 < 12 || x1 - px < 12) continue; // no clamped flat-ended blobs
      const rr = Math.max(3, fh * (0.05 + 0.075 * valueNoise2(u * 11.1 + 2.3, j * 0.53)));
      const py = top + rr + fh * 0.18 * valueNoise2(u * 6.7 + 5.5, 7.1);
      if (py + rr > baseY + 4) continue;
      const rx0 = Math.max(x0, px - rr), rx1 = Math.min(x1, px + rr);
      const ry0 = Math.max(top, py - rr), ry1 = Math.min(baseY + 4, py + rr);
      if (rx1 - rx0 < 1 || ry1 - ry0 < 1) continue;
      const rg = g.createRadialGradient(px, py, 0, px, py, rr);
      rg.addColorStop(0, 'rgba(0,0,0,0.72)');
      rg.addColorStop(0.6, 'rgba(0,0,0,0.36)');
      rg.addColorStop(1, 'rgba(0,0,0,0)');
      g.fillStyle = rg;
      g.fillRect(rx0, ry0, rx1 - rx0, ry1 - ry0);
    }
  }
  g.restore();
}

// triangle wave in [-1, 1], period 2*PI: used as the cloud-edge crimp instead
// of a sine, because a sine's inflection point is locally straight (a 10 px
// chord can sit within 0.5 px of it); a triangle wave corners every half
// wavelength, so no 8 px stretch of outline stays collinear
function triEdge(p) {
  const u = p / (Math.PI * 2);
  const f = u - Math.floor(u);
  return 4 * Math.abs(f - 0.5) - 1;
}

function clipToPoly(g, pts) {
  g.beginPath();
  g.moveTo(pts[0][0], pts[0][1]);
  for (let i = 1; i < pts.length; i++) g.lineTo(pts[i][0], pts[i][1]);
  g.closePath();
  g.clip();
}

// Paint one watercolor heap cell: silhouette, bands, strokes, wet rim, hatch.
function paintHeap(g, cell, rng, o) {
  const { x0, y0, x1, y1 } = cell.art;
  const cx = o.cx !== undefined ? o.cx : x0 + 120;
  const shape = heapOutline(rng, {
    cx, baseY: o.baseY, halfW: o.halfW, waistW: o.waistW, shoulderW: o.shoulderW,
    shoulderY: o.shoulderY, crownTop: o.crownTop, bumps: o.bumps,
  });
  const { pts, rim } = shape;
  const span = Math.max(1, o.baseY - o.crownTop);
  // 1 + 2: one fill, value bands top to bottom.
  bandFill(g, pts, o.crownTop, o.baseY, o.bands);
  // everything after the fill is clipped to the silhouette: no stroke can
  // leak outside the shape and float in open sky as a loose thread.
  g.save();
  clipToPoly(g, pts);
  // broad soft washes to melt the bands together
  const washCols = o.washCols || [CREAM, SAND, MID, STEEL, SLATE];
  for (let i = 0; i < 5; i++) {
    const wy = o.crownTop + span * (0.14 + i * 0.18);
    // stay inside the silhouette at this height (the waist of a tower is narrow)
    let lo = cx - o.halfW, hi = cx + o.halfW;
    const band = Math.max(5, span * 0.07);
    let hit = false;
    for (const [px, py] of pts) if (Math.abs(py - wy) <= band) { if (!hit) { lo = hi = px; hit = true; } else { lo = Math.min(lo, px); hi = Math.max(hi, px); } }
    if (!hit || hi - lo < 16) continue;
    const hw = (hi - lo) / 2 * 0.78, mid = (lo + hi) / 2;
    strokeLine(g, [[mid - hw, wy + 3], [mid, wy - 2], [mid + hw, wy + 3]], rgba(washCols[Math.min(4, i)], 0.10), Math.min(Math.max(8, span * 0.09), (hi - lo) * 0.34), 'round');
  }
  // 3: brush texture along the form.
  brushTexture(g, rng, pts, {
    x0: cx - o.halfW, x1: cx + o.halfW, topY: o.crownTop, botY: o.baseY, cx,
    halfW: o.halfW, count: o.strokes, dark: !!o.dark, palette: o.palette, len: o.len, width: o.width, alpha: o.alpha,
  });
  // 4: wet rim on the underside and shadow side.
  wetRim(g, rim, o.shoulderY - (o.baseY - o.shoulderY) * 0.1, o.baseY, o.rimCol || INK, o.rimStrength || 1);
  // 5: sparse hatching in the underbelly.
  const underTop = o.baseY - span * 0.32;
  hatch(g, rng, pts, x0 + 6, x1 - 6, underTop, o.baseY - 3, o.hatch || 50, o.hatchCol || INK);
  // optional: taper the base into the haze (S3 gathering seat: the congestus
  // base dissolves instead of ending in a hard flat cut in open sky).
  g.restore();
  if (o.fadeBase) eraseBottom(g, o.cx - o.halfW, o.cx + o.halfW, o.baseY, span * o.fadeBase, rng);
  // optional: ragged lower fringe (ceiling bands: no straight horizontal cut;
  // the underside trails off into the horizon haze).
  if (o.raggedBase) eraseBottom(g, o.cx - o.halfW, o.cx + o.halfW, o.baseY, span * o.raggedBase, o.rng || rng);
  return shape;
}

const PAL_LIGHT = { lit: [CREAM, SAND], mid: [SAND, MID, CREAM], dark: [STEEL, SLATE, MID] };
const PAL_DARK = { lit: [STEEL, '150,158,160'], mid: [SLATE, STEEL], dark: [INK, SLATE, '36,44,54'] };
const PAL_ALTO = { lit: [SAND, MID], mid: [MID, STEEL, SAND], dark: [STEEL, SLATE] };

const BANDS_LIGHT = [[0, CREAM, 1], [0.26, SAND, 1], [0.52, MID, 1], [0.76, STEEL, 1], [0.93, SLATE, 1], [1, SLATE, 1]];
const BANDS_DARK = [[0, STEEL, 1], [0.22, SLATE, 1], [0.52, SLATE, 1], [0.78, INK, 1], [1, INK, 1]];
const BANDS_ALTO = [[0, SAND, 1], [0.30, MID, 1], [0.62, STEEL, 1], [0.86, SLATE, 1], [1, SLATE, 1]];

// Each painter draws inside the cell's art box [x0..x1] x [y0..y1] only
// (240 x 496 px, 8 px clear margin all round).
// Each painter draws inside its cell's band: a horizontal strip of the art box
// whose height matches the sprite's quad aspect (cell.aspect = 240 / band.h),
// so the painted shape keeps its true proportions on screen. The band is
// centred in the 240x496 art box, which keeps the 8 px bleed all round.
// ------------------------------------------------- hand-built congestus ----
// One tall bright congestus tower (sheet panel 03: "One tall bright congestus
// tower bank west with virga hanging to the horizon and blue gaps to the
// right"). Built as one closed silhouette, not from the generic heap:
//   * crown = 3 broad rounded lobes, crown width >= 1.4x the narrowest shaft;
//   * sides = one smooth curve with cloud lumps + fine value-noise jitter, so
//     no silhouette run is straight for more than ~15% of the cell height;
//   * body = filled opaque (alpha 1), every brush stroke clipped to the shape
//     so nothing leaks outside and no hole can open;
//   * value = bright cream on the top and left, grey-blue shade on the right;
//   * base = 17 % smooth taper into the haze (alpha falls to 0 at the base).
// Geometry is exported so the test can check the crown/shaft ratio.
export const CONGESTUS_SPEC = Object.freeze({
  crownW: 84, baseW: 60, waistW: 45, pinch: 25,
  crownTop: 10, shoulderY: 50, baseInset: 8, fadeBase: 0.17,
});

function paintCongestus(g, c, rng) {
  const { x0 } = c.art;
  const cx = x0 + 120;
  const T = c.band.y0, B = c.band.y1;
  const sp = CONGESTUS_SPEC;
  const { crownW, baseW, waistW, pinch } = sp;
  const crownTop = T + sp.crownTop;
  const shoulderY = T + sp.shoulderY;
  const baseY = B - sp.baseInset;
  const valleyY = shoulderY - 14;
  // side half-width: smooth curve from the base in to a narrow waist and out
  // to the shoulder, plus one slow cloud lump. The crisp cloud-edge crimp is
  // a triangle wave displaced along the *outward normal* of the flank (so the
  // two components can never cancel and leave a straight stretch): ~10 px and
  // ~23 px waves, +-2.6 / +-1.2 px, with a small value-noise phase jitter.
  const L = baseY - shoulderY;
  const sideBase = (t) => baseW + (crownW - baseW) * Math.pow(t, 0.72) - pinch * Math.sin(Math.PI * t)
    + 2.4 * Math.sin(t * Math.PI * 5 + 0.3) * Math.sin(Math.PI * Math.min(1, t * 1.12));
  const sideEdge = (sgn, t, phase) => {
    const W = baseW + (crownW - baseW) * Math.pow(t, 0.72) - pinch * Math.sin(Math.PI * t)
      + 2.4 * Math.sin(t * Math.PI * 5 + phase) * Math.sin(Math.PI * Math.min(1, t * 1.12));
    const dW = (baseW + (crownW - baseW) * Math.pow(Math.min(1, t + 0.004), 0.72) - pinch * Math.sin(Math.PI * (t + 0.004))
      - (baseW + (crownW - baseW) * Math.pow(Math.max(0, t - 0.004), 0.72) - pinch * Math.sin(Math.PI * (t - 0.004)))) / 0.008;
    const nl = Math.hypot(L, dW);
    const nx = sgn * L / nl, ny = dW / nl;
    const env = Math.min(1, t * 12, Math.max(0.02, (1 - t) * 16 - 0.14) + 0.02);
    const n1 = valueNoise2(t * 23 + phase * 4.1, sgn * 3.7 + 1.9) - 0.5;
    const D = (2.2 * triEdge(t * 346 / 23 * Math.PI * 2 + phase * 3.1 + n1 * 1.2)
             + 1.4 * triEdge(t * 346 / 61 * Math.PI * 2 + phase * 1.7)) * env;
    return [cx + sgn * W + nx * D, baseY - L * t + ny * D];
  };
  const right = [];
  const MR = 220;
  for (let i = 0; i <= MR; i++) right.push(sideEdge(1, i / MR, 0.7));
  const left = [];
  for (let i = 0; i <= MR; i++) left.push(sideEdge(-1, i / MR, 2.3));
  // crown: 3 broad rounded lobes, right to left, valleys shallow
  const pts = [];
  // bottom hem: soft wavy base (inside the 17 % taper, so it dissolves)
  const NB = 52;
  for (let i = 0; i <= NB; i++) {
    const t = i / NB;
    const u = t * 2 - 1;
    const hem = 1.9 * triEdge(t * 120 / 10 * Math.PI * 2 + 0.9) + 1.2 * triEdge(t * 120 / 24 * Math.PI * 2 + 2.3);
    pts.push([cx - baseW + 2 * baseW * t, baseY - 4 - 2.2 * Math.sin(t * Math.PI * 2.2 + 0.5) - 2.6 * u * u + hem]);
  }
  pts.push(...right.slice(1));
  // shoulder corners: a quarter-round shoulder from the crown end down to the
  // flank top (radius ~8 x 14 px), scalloped along its outward normal, so the
  // shoulder reads rounded and is never a straight vertical connector
  const RX = 8, RY = shoulderY - valleyY;
  const corner = (sgn, phase) => {
    const NQ = 22, out = [];
    const arcLen = (Math.PI / 2) * Math.hypot(RX, RY);
    for (let i = 1; i < NQ; i++) {
      const th = (Math.PI / 2) * i / NQ;
      const bx = cx + sgn * (crownW - RX + RX * Math.sin(th)), by = valleyY + RY * (1 - Math.cos(th));
      // outward normal of the quarter ellipse
      const nx = sgn * Math.sin(th) / RX, ny = -Math.cos(th) / RY;
      const nl = Math.hypot(nx, ny) || 1;
      const D = 1.6 * triEdge(arcLen * i / NQ / 10 * Math.PI * 2 + phase) + 1.0 * triEdge(arcLen * i / NQ / 24 * Math.PI * 2 + phase * 1.7);
      out.push([bx + nx / nl * D, by + ny / nl * D]);
    }
    return out;
  };
  pts.push(...corner(1, 0.4));
  const wts = [1.05, 0.9, 1.0];
  let xr = cx + crownW - RX;
  const xlEnd = cx - crownW + RX;
  const span = xr - xlEnd;
  const wsum = wts.reduce((a, b) => a + b, 0);
  const valleys = [0, 1, 2].map(() => valleyY + (rng() - 0.5) * 2.5);
  const peaks = [0, 1, 2].map(() => crownTop + (rng() - 0.5) * 3);
  for (let k = 0; k < 3; k++) {
    const w = span * wts[k] / wsum;
    const xl = Math.max(xlEnd + w * (2 - k - 1), xr - w);
    const inset = 4.5;
    const xc = (xr + xl) / 2, rx = Math.max(6, (xr - xl) / 2 - inset);
    const valley = valleys[k];
    const peak = peaks[k];
    const h = Math.max(8, valley - peak);
    const ML = 48;
    for (let i = 1; i <= ML; i++) {
      const a = Math.PI * i / ML;
      // fine fluffy edge noise along the crown so no lobe arc runs straight
      const bx = xc + rx * Math.cos(a), by = valley - h * Math.pow(Math.sin(a), 0.90);
      // outward normal of the lobe ellipse at this parameter
      const gx = (bx - xc) / (rx * rx), gy = (by - valley) / (h * h);
      const gl = Math.hypot(gx, gy) || 1;
      const D = (2.0 * triEdge(a / Math.PI * 86 / 23 * Math.PI * 2 + k * 2.1) + 1.4 * triEdge(a / Math.PI * 86 / 61 * Math.PI * 2 + k * 1.3)) * (0.85 + 0.15 * Math.sin(a));
      pts.push([bx - gx / gl * D, by - gy / gl * D]);
    }
    // valley junction: slanted, slightly ragged dip into the next lobe
    if (k < 2) {
      // shallow rounded U floor between two lobes (dip = valley + 3.5 px)
      const v2 = valleys[k + 1];
      pts.push([xl + 3.2 + (rng() - 0.5) * 0.8, valley + 1.5]);
      pts.push([xl + 1.4, valley + 3.6 + (rng() - 0.5) * 0.8]);
      pts.push([xl - 1.4, v2 + 3.6 + (rng() - 0.5) * 0.8]);
      pts.push([xl - 3.2 - (rng() - 0.5) * 0.8, v2 + 1.5]);
    }
    xr = xl;
  }
  pts.push(...corner(-1, 1.9).reverse());
  pts.push(...left.slice().reverse().slice(1, left.length - 0));

  // final cloud-edge crimp: resample the closed outline every ~2.6 px and
  // alternate +-1.9 px along the outward normal (deterministic, growing and
  // shrinking a little with k). This is what guarantees that no 8 px stretch
  // of the alpha edge is collinear: every 5 px the edge turns back.
  const shape = [];
  {
    let carry = 0;
    const n = pts.length, STEP = 2.6;
    for (let i = 0; i < n; i++) {
      const a = pts[i], b = pts[(i + 1) % n];
      const dx = b[0] - a[0], dy = b[1] - a[1], L = Math.hypot(dx, dy);
      if (L < 1e-6) continue;
      const nx = -dy / L, ny = dx / L; // outward normal (polygon runs bottom-left -> right -> top -> left)
      let d = carry;
      while (d < L) {
        const f = d / L, k = shape.length;
        const A = 1.9 * (0.72 + 0.28 * Math.abs(Math.sin(k * 0.29 + 0.7)));
        const sg = (k % 2) ? 1 : -1;
        shape.push([a[0] + dx * f + nx * A * sg, a[1] + dy * f + ny * A * sg]);
        d += STEP;
      }
      carry = d - L;
    }
  }
  const spanY = baseY - crownTop;
  // 1. body: one opaque fill (alpha 1 inside), bright top -> cool base
  const BANDS_CONG = [
    [0.00, CREAM, 1], [0.26, '244,232,210', 1], [0.52, '214,208,196', 1],
    [0.76, '160,170,176', 1], [0.94, '128,144,156', 1], [1.00, '116,132,146', 1],
  ];
  bandFill(g, shape, crownTop, baseY, BANDS_CONG);
  // 2. shade and light, clipped to the silhouette: grey-blue right, cream left
  g.save();
  clipToPoly(g, shape);
  const shade = g.createLinearGradient(cx - 8, shoulderY, cx + crownW, shoulderY);
  shade.addColorStop(0.00, 'rgba(120,138,154,0)');
  shade.addColorStop(0.45, 'rgba(120,138,154,0.26)');
  shade.addColorStop(1.00, 'rgba(104,126,146,0.74)');
  g.fillStyle = shade;
  g.fillRect(cx - crownW, crownTop - 4, crownW * 2, baseY - crownTop + 8);
  const lit = g.createLinearGradient(cx - crownW, shoulderY, cx - 4, shoulderY);
  lit.addColorStop(0.00, 'rgba(248,240,222,0.42)');
  lit.addColorStop(0.55, 'rgba(248,240,222,0.16)');
  lit.addColorStop(1.00, 'rgba(248,240,222,0)');
  g.fillStyle = lit;
  g.fillRect(cx - crownW, crownTop - 4, crownW * 2, baseY - crownTop + 8);
  // 3. brush strokes, clipped: warm on the lit left/top, cool on the right
  const warm = [CREAM, SAND, '248,236,214'];
  const cool = [MID, STEEL, '142,154,162'];
  let placed = 0, guard = 0;
  while (placed < 520 && guard < 520 * 12) {
    guard += 1;
    const x = cx - crownW + 4 + rng() * (crownW * 2 - 8);
    const y = crownTop + 4 + rng() * (baseY - crownTop - 10);
    if (!pointInPoly(x, y, shape)) continue;
    placed += 1;
    const sx = (x - cx) / crownW;       // -1 left .. +1 right
    const depth = (y - crownTop) / spanY; // 0 top .. 1 base
    const coolMix = Math.max(0, Math.min(1, sx * 0.8 + 0.1)) * 0.7 + depth * 0.5;
    const pal = rng() < coolMix * 0.75 ? cool : warm;
    const col = pal[Math.floor(rng() * pal.length)];
    const a = 0.05 + rng() * 0.11;
    const L = 12 + rng() * 18;
    const ang = (rng() - 0.5) * 0.36 - sx * 0.22 * (1 - depth);
    const dx = Math.cos(ang) * L, dy = Math.sin(ang) * L;
    g.beginPath();
    g.moveTo(x - dx * 0.5, y - dy * 0.5);
    g.quadraticCurveTo(x + dx * 0.1, y + dy * 0.1 - 1.5, x + dx * 0.5, y + dy * 0.5);
    g.strokeStyle = rgba(col, a);
    g.lineWidth = 2.2 + rng() * 3.2;
    g.lineCap = 'round';
    g.stroke();
  }
  // 4. fine hatching in the shaded lower right
  let hplaced = 0, hguard = 0;
  while (hplaced < 56 && hguard < 400) {
    hguard += 1;
    const x = cx - 10 + rng() * (crownW - 14), y = crownTop + spanY * (0.58 + rng() * 0.34);
    if (!pointInPoly(x, y, shape)) continue;
    hplaced += 1;
    const L = 10 + rng() * 14, ang = -0.28 + rng() * 0.2;
    g.beginPath();
    g.moveTo(x, y);
    g.lineTo(x + Math.cos(ang) * L, y + Math.sin(ang) * L);
    g.strokeStyle = rgba(INK, 0.05 + rng() * 0.06);
    g.lineWidth = 0.7 + rng() * 0.5;
    g.stroke();
  }
  // 5. soft wet rim on the shaded right flank only (2..4 px, no ink outline)
  const rimPts = right.slice(2);
  const rg = g.createLinearGradient(cx, shoulderY, cx, baseY);
  rg.addColorStop(0.00, rgba('96,114,130', 0));
  rg.addColorStop(0.40, rgba('96,114,130', 0.18));
  rg.addColorStop(1.00, rgba('84,102,120', 0.44));
  strokeLine(g, rimPts, rg, 3.0, 'round');
  g.restore();
  // 6. base taper into the haze: 17 % smooth wipe + soft noise blobs, alpha 1
  //    everywhere above it (no hole, no destination-out in the body)
  eraseBottom(g, cx - crownW, cx + crownW, baseY, spanY * sp.fadeBase, rng);
  return shape;
}

const PAINTERS = {
  stratocumulus(g, c, rng) {
    const { x0, x1 } = c.art;
    const T = c.band.y0, B = c.band.y1;
    // Low flat heap, soft cream top, slate base.
    paintHeap(g, c, rng, {
      cx: x0 + 120, baseY: B - 4, halfW: 114, waistW: 112, shoulderW: 88, shoulderY: T + 22, crownTop: T + 4, bumps: 4,
      bands: BANDS_LIGHT, palette: PAL_LIGHT, strokes: 560, len: [10, 30], width: [2, 6], alpha: [0.06, 0.16], hatch: 60,
      raggedBase: 0.34, rng,
    });
  },
  cumulusHumilis(g, c, rng) {
    const { x0, x1 } = c.art;
    const T = c.band.y0, B = c.band.y1;
    // Low clouds share the dawn bank. Feather the side walls as well
    // as the base so neighbouring puffs blend across open sky.
    paintHeap(g, c, rng, {
      cx: x0 + 120, baseY: B - 15, halfW: 112, waistW: 108, shoulderW: 48, shoulderY: T + 86, crownTop: T + 46, bumps: 3,
      bands: BANDS_LIGHT, palette: PAL_LIGHT, strokes: 480, len: [10, 28], width: [2, 6], alpha: [0.06, 0.17], hatch: 52,
      fadeBase: 0.82,
    });
    g.save();
    g.globalCompositeOperation = 'destination-out';
    const fade = g.createLinearGradient(x0, T, x1, T);
    fade.addColorStop(0.04, 'rgba(0,0,0,1)');
    fade.addColorStop(0.46, 'rgba(0,0,0,0.30)');
    fade.addColorStop(0.96, 'rgba(0,0,0,1)');
    g.fillStyle = fade;
    g.fillRect(x0, T, x1 - x0, B - T);
    g.restore();
  },
  cumulusCongestus(g, c, rng) {
    paintCongestus(g, c, rng);
  },
  cumulusNimbus(g, c, rng) {
    const { x0, x1 } = c.art;
    const cx = x0 + 120;
    const xl = x0 + 6, xr = x1 - 6;
    const T = c.band.y0, B = c.band.y1;
    const topY = T + 10, baseY = B - 4, depth = 38;
    const shape = wallOutline(rng, xl, xr, baseY, topY, depth, 7);
    const { pts, rim, topContour } = shape;
    // 1 + 2: dark wall, one fill, bands steel -> slate -> ink.
    bandFill(g, pts, topY - 2, baseY, BANDS_DARK);
    for (let i = 0; i < 5; i++) {
      const wy = topY + 16 + (baseY - topY - 16) * (0.14 + i * 0.18);
      strokeLine(g, [[xl + 14, wy + 2], [cx, wy - 2], [xr - 14, wy + 2]], rgba([SLATE, SLATE, INK, INK, '36,44,54'][i], 0.12), Math.max(8, (baseY - topY) * 0.14), 'round');
    }
    // 3: brush strokes, dark palette, mostly flat along the wall.
    brushTexture(g, rng, pts, {
      x0: xl, x1: xr, topY: topY + 14, botY: baseY, cx, halfW: 114, count: 680, dark: true, palette: PAL_DARK,
      angleK: 0.30, len: [12, 36], width: [2.5, 6.5], alpha: [0.06, 0.16],
    });
    // pale wet strip along the very top edge: the torn top catches light
    strokeLine(g, topContour, rgba(STEEL, 0.50), 4.6, 'round');
    strokeLine(g, topContour.map(([x, y]) => [x, y + 1.2]), rgba(CREAM, 0.42), 2.8, 'round');
    for (let i = 0; i < 14; i++) {
      const t = (i + rng() * 0.6) / 14;
      const k = Math.floor(t * (topContour.length - 1));
      const [px, py] = topContour[k];
      g.beginPath();
      g.moveTo(px, py + 5 + rng() * 3);
      g.quadraticCurveTo(px + 6, py + 8 + rng() * 3, px + 12 + rng() * 12, py + 7 + rng() * 4);
      g.strokeStyle = rgba(rng() < 0.5 ? CREAM : '200,204,200', 0.10 + rng() * 0.10);
      g.lineWidth = 2 + rng() * 2;
      g.lineCap = 'round';
      g.stroke();
    }
    // 4: wet rim on the underside and shadow side only.
    wetRim(g, rim, topY + depth + 12, baseY, INK, 0.9);
    // near-black flat rain base: a low soft strip along the bottom edge
    strokeLine(g, [[xl + 8, baseY - 4], [cx, baseY - 2], [xr - 8, baseY - 4]], rgba('24,30,38', 0.58), 8, 'round');
    // S3 fix: the rain base dissolves downward into the haze; lower grey
    // bands in the storm layout overlap it, so no straight cut shows.
    eraseBottom(g, xl - 4, xr + 4, baseY, (baseY - topY) * 0.16, rng);
    // 5: hatching in the underbelly.
    hatch(g, rng, pts, xl + 4, xr - 4, baseY - (baseY - topY) * 0.34, baseY - 3, 70, '24,30,38');
  },
  altostratus(g, c, rng) {
    const { x0, x1 } = c.art;
    const cx = x0 + 120;
    const xl = x0 + 4, xr = x1 - 4;
    const T = c.band.y0, B = c.band.y1;
    const topY = T + 4, botY = B - 4;
    // Wide grey ceiling band with soft tapered ends: a long flat lens.
    const pts = [];
    const N = 30;
    for (let i = 0; i <= N; i++) {
      const t = i / N;
      const env = Math.pow(Math.sin(Math.PI * t), 0.15);
      pts.push([xl + (xr - xl) * t, topY + (1 - env) * (botY - topY) * 0.5 + Math.sin(t * 11 + 1) * 1.5]);
    }
    for (let i = N; i >= 0; i--) {
      const t = i / N;
      const env = Math.pow(Math.sin(Math.PI * t), 0.15);
      pts.push([xl + (xr - xl) * t, botY - (1 - env) * (botY - topY) * 0.5 + Math.sin(t * 9 + 2) * 1.5]);
    }
    bandFill(g, pts, topY, botY, BANDS_ALTO);
    for (let i = 0; i < 4; i++) {
      const wy = topY + (botY - topY) * (0.2 + i * 0.2);
      strokeLine(g, [[xl + 24, wy + 1], [cx, wy - 2], [xr - 24, wy + 1]], rgba([SAND, MID, STEEL, SLATE][i], 0.10), 10, 'round');
    }
    g.save();
    clipToPoly(g, pts);
    // 380 soft horizontal strokes; long thin strokes feather the ends.
    brushTexture(g, rng, pts, {
      x0: xl, x1: xr, topY, botY, cx, halfW: 116, count: 380, dark: false, palette: PAL_ALTO,
      angleK: 0.04, len: [20, 62], width: [2.5, 7], alpha: [0.05, 0.13],
    });
    // soft darker underside only (no crown outline)
    const under = pts.slice(N - 8, N + 8);
    const grad = g.createLinearGradient(cx, botY - 26, cx, botY);
    grad.addColorStop(0, rgba(SLATE, 0));
    grad.addColorStop(1, rgba(SLATE, 0.36));
    strokeLine(g, under, grad, 2.8, 'round');
    hatch(g, rng, pts, xl + 20, xr - 20, botY - 24, botY - 3, 34, SLATE);
    g.restore();
    // ragged lower fringe: the sheet trails off into the haze
    eraseBottom(g, xl, xr, botY, (botY - topY) * 0.30, rng);
  },
  cirrus(g, c, rng) {
    const { x0 } = c.art;
    const T = c.band.y0, B = c.band.y1;
    // Thin pulled streaks: long tapered slivers, gold on the lit upper half and
    // cool steel on the lower half, with fine strokes along each streak.
    const streaks = 5;
    for (let k = 0; k < streaks; k++) {
      const t = (k + 0.5) / streaks;
      const cy = T + 8 + t * (B - T - 16) + (rng() - 0.5) * 4;
      const long = 150 + rng() * 50;
      const sx = x0 + 14 + rng() * Math.max(4, 240 - long - 28);
      const rise = -4 - rng() * 6;
      const wmax = 6 + rng() * 5;
      const top = [], bot = [];
      const M = 16;
      for (let i = 0; i <= M; i++) {
        const u = i / M;
        const x = sx + u * long;
        const yc = cy + u * rise + Math.sin(u * Math.PI * 1.1 + k) * 2.5;
        const w = wmax * Math.pow(Math.sin(Math.PI * u), 0.8);
        top.push([x, yc - w * 0.55]);
        bot.push([x, yc + w * 0.55]);
      }
      const sliver = [...top, ...bot.reverse()];
      const midY = cy + rise * 0.5;
      const grad = g.createLinearGradient(sx + long * 0.5, midY - wmax, sx + long * 0.5, midY + wmax + 6);
      grad.addColorStop(0.00, rgba(GOLD, 0.60));
      grad.addColorStop(0.42, rgba(CREAM, 0.56));
      grad.addColorStop(0.72, rgba(SAND, 0.44));
      grad.addColorStop(1.00, rgba(STEEL, 0.32));
      fillPoly(g, sliver, grad);
      // lower shaded sliver: the cool underside of the same pulled streak
      const under = [...top.map(([x, y]) => [x + long * 0.06, y + wmax * 0.72]), ...bot.map(([x, y]) => [x - long * 0.04, y + wmax * 0.5]).reverse()];
      const ugrad = g.createLinearGradient(sx + long * 0.5, midY + wmax * 0.3, sx + long * 0.5, midY + wmax * 1.7);
      ugrad.addColorStop(0.00, rgba(SAND, 0.42));
      ugrad.addColorStop(0.55, rgba(STEEL, 0.36));
      ugrad.addColorStop(1.00, rgba(STEEL, 0.08));
      fillPoly(g, under, ugrad);
      // fine strokes along the streak
      for (let j = 0; j < 8; j++) {
        const off = (j - 3.5) * 1.6;
        const line = top.map(([x, y]) => [x + (rng() - 0.5) * 2, y + off + 2.5 + (rng() - 0.5) * 2]);
        strokeLine(g, line.slice(1, M - 1), rgba(j < 4 ? GOLD : BURNT, 0.09 + rng() * 0.09), 1.8 + rng() * 1.6, 'round');
      }
    }
  },
  virga(g, c, rng) {
    const { x0 } = c.art;
    const cx = x0 + 120;
    const T = c.band.y0, B = c.band.y1;
    // Small cloud hem on top: a compact heap with a flat base.
    const shape = heapOutline(rng, { cx, baseY: T + 100, halfW: 82, waistW: 80, shoulderW: 62, shoulderY: T + 30, crownTop: T + 4, bumps: 4 });
    const { pts, rim } = shape;
    bandFill(g, pts, T + 2, T + 100, BANDS_LIGHT);
    brushTexture(g, rng, pts, { x0: cx - 82, x1: cx + 82, topY: T + 2, botY: T + 100, cx, halfW: 82, count: 140, dark: false, palette: PAL_LIGHT, len: [10, 26], width: [2, 5.5], alpha: [0.06, 0.16] });
    wetRim(g, rim, T + 56, T + 100, INK, 1);
    // Curtain of soft grey streaks hanging from the hem: scattered strands of
    // uneven drop and sway, dense at the hem and fading down the cell.
    const curtainTop = T + 100;
    const strands = 30;
    for (let b = 0; b < strands; b++) {
      const sx = cx - 74 + (b + rng()) / strands * 148;
      const edge = 1 - Math.pow(Math.abs(sx - cx) / 78, 2);
      const drop = Math.min(B - 4 - curtainTop, (170 + rng() * 150) * (0.55 + 0.45 * edge));
      const sway = (rng() - 0.5) * 34 + (sx - cx) * 0.12;
      // soft veil under the strand
      g.beginPath();
      g.moveTo(sx, curtainTop);
      g.quadraticCurveTo(sx + sway * 0.6, curtainTop + drop * 0.5, sx + sway, curtainTop + drop);
      g.strokeStyle = rgba(STEEL, 0.09 + rng() * 0.06);
      g.lineWidth = 10 + rng() * 6;
      g.lineCap = 'round';
      g.stroke();
      const grad = g.createLinearGradient(sx, curtainTop, sx + sway, curtainTop + drop);
      grad.addColorStop(0.0, rgba(SLATE, 0.58 + rng() * 0.10));
      grad.addColorStop(0.45, rgba(STEEL, 0.42));
      grad.addColorStop(1.0, rgba(STEEL, 0.06));
      g.beginPath();
      g.moveTo(sx, curtainTop + rng() * 4);
      g.quadraticCurveTo(sx + sway * 0.6, curtainTop + drop * 0.5, sx + sway, curtainTop + drop);
      g.strokeStyle = grad;
      g.lineWidth = 2.4 + rng() * 2.6;
      g.lineCap = 'round';
      g.stroke();
      if (b % 3 === 0) {
        g.beginPath();
        g.moveTo(sx + 1.5, curtainTop + 8);
        g.quadraticCurveTo(sx + sway * 0.6 + 1.5, curtainTop + drop * 0.45, sx + sway + 1, curtainTop + drop * 0.8);
        g.strokeStyle = rgba(INK, 0.20);
        g.lineWidth = 1.4;
        g.stroke();
      }
    }
  },
  wash(g, c, rng) {
    const { x0, y0, x1, y1 } = c.art;
    const cx = (x0 + x1) / 2;
    const cy = (y0 + y1) / 2;
    const grad = g.createRadialGradient(cx, cy, 0, cx, cy, 112);
    grad.addColorStop(0.00, `rgba(${CREAM},0.55)`);
    grad.addColorStop(0.55, `rgba(${SAND},0.28)`);
    grad.addColorStop(1.00, `rgba(${SAND},0)`);
    g.fillStyle = grad;
    g.fillRect(x0, y0, x1 - x0, y1 - y0);
  },
};

// Paint one cell (index 0..7) inside its art box. Exported so the Node test
// can hand it a recording 2D context and check the pixel bounds per cell.
export function paintCloudCell(g, index) {
  const cell = CLOUD_CELLS[index];
  const fn = cell && PAINTERS[cell.name];
  if (!fn) return null;
  g.save();
  fn(g, cell, mulberry32(0xC10D5 + cell.index * 97));
  g.restore();
  return cell;
}

// Paint the whole 1024x1024 atlas on any canvas-2D context (browser or mock).
// Returns the number of cells painted (8).
export function paintCloudAtlas(g) {
  if (!g) throw new Error('paintCloudAtlas needs a 2D context');
  g.save();
  if (typeof g.clearRect === 'function') g.clearRect(0, 0, ATLAS_SIZE, ATLAS_SIZE);
  for (let i = 0; i < CLOUD_CELLS.length; i++) paintCloudCell(g, i);
  g.restore();
  return CLOUD_CELLS.length;
}

// -------------------------------------------------------------- layouts ----
// Slots are sorted by draw order: the first slots are the variant's signature
// shapes (they are the ones a Q0 phone keeps with its 3-cloud cap).
//
// az: azimuth in degrees, world frame: 0 = +x (east), 90 = +z (south),
//     180 = -x (west), 225 = moon (north-west, 38 deg up).
//     The S1 road view at the photo spot (26.1, -629.6; heading 90) faces
//     az 24 and the portrait frame shows az ~5..43, so the cloud bank sits
//     at ROAD_BANK_AZ az 3..45 (left and centre of the road view) and the
//     right side az 49..150 stays open for clearDawn and gathering. Golden
//     Dusk and Moonlit Night centre their slots on the same road view.
// t, ramp: cloudCover threshold and fade ramp (smoothstep). t < 0 = always on.
export const ROAD_VIEW_AZ = 24;
export const ROAD_BANK_AZ = Object.freeze([3, 45]);
export const OPEN_RIGHT_AZ = Object.freeze([49, 150]);
export const MOON_AZ = 225;

const S = (cell, az, y, dist, w, h, alpha, t, ramp = 0.15) => Object.freeze({
  cell, az, y, dist, w, h, alpha, t, ramp,
});

// 01 Clear Dawn: 4 small cumulus humilis low + 1 high cirrus streak on a road-view
// bank (az 3..45); the right side (az 49..150) stays open. More low clouds
// fade in only as cover rises.
const LAYOUT_CLEAR_DAWN = Object.freeze([
  S('cumulusHumilis', 18, 210, 580, 108, 68, 0.66, -0.5, 0.5),
  S('cumulusHumilis', 27, 221, 620, 118, 74, 0.66, -0.5, 0.5),
  S('cumulusHumilis', 35, 211, 590, 100, 62, 0.62, -0.5, 0.5),
  S('cumulusHumilis', 42, 217, 610, 110, 69, 0.62, -0.5, 0.5),
  S('cirrus', 23, 285, 700, 200, 75, 0.52, -0.5, 0.5),
  S('altostratus', 17, 249, 680, 230, 86, 0.36, 0.30, 0.15),
  S('cumulusHumilis', 9, 205, 570, 96, 60, 0.62, 0.35, 0.15),
  S('altostratus', 39, 253, 690, 240, 90, 0.36, 0.42, 0.15),
  S('cumulusHumilis', 44, 208, 590, 104, 65, 0.60, 0.50, 0.15),
  S('altostratus', 29, 235, 650, 220, 82, 0.38, 0.58, 0.14),
  S('cumulusHumilis', 5, 220, 600, 108, 68, 0.60, 0.66, 0.14),
  S('altostratus', 33, 265, 690, 230, 86, 0.36, 0.74, 0.14),
  S('stratocumulus', 23, 230, 640, 210, 98, 0.50, 0.82, 0.10),
  S('stratocumulus', 11, 235, 660, 220, 103, 0.50, 0.90, 0.08),
]);

// 02 Misty Morning: a stepped overcast ceiling that recedes to the horizon in
// three overlapping tiers, so the eye reads depth instead of one grey plank:
//   near tier (dist 540..560, y 220..232): top of the frame, bottom ~15 deg;
//   mid tier (dist 650..660, y 176..182): ~10..20 deg, under the near tier;
//   far tier (dist 740..750, y 116..122): low wide bands that fade into the
//   horizon haze; three soft alto sheets weave between the tiers; two strato
//   wrap the blanket round the back. Every cell's lower edge is a ragged
//   fade (raggedBase) so no straight horizontal cut crosses open sky.
const LAYOUT_MISTY_MORNING = Object.freeze([
  S('stratocumulus', 12, 232, 540, 320, 149, 0.44, -0.5, 0.5),
  S('stratocumulus', 27, 226, 550, 300, 140, 0.44, -0.5, 0.5),
  S('stratocumulus', 40, 220, 560, 296, 138, 0.42, -0.5, 0.5),
  S('stratocumulus', 6, 180, 650, 280, 131, 0.40, 0.02, 0.12),
  S('stratocumulus', 21, 176, 660, 274, 128, 0.40, 0.04, 0.12),
  S('stratocumulus', 35, 182, 650, 274, 128, 0.40, 0.06, 0.12),
  S('stratocumulus', 10, 122, 750, 320, 149, 0.46, 0.08, 0.12),
  S('stratocumulus', 24, 116, 740, 330, 154, 0.48, 0.10, 0.12),
  S('stratocumulus', 38, 121, 750, 310, 145, 0.46, 0.12, 0.12),
  S('altostratus', 16, 205, 690, 300, 112, 0.38, 0.15, 0.12),
  S('altostratus', 30, 200, 700, 290, 109, 0.38, 0.17, 0.12),
  S('altostratus', 44, 208, 690, 290, 109, 0.36, 0.19, 0.12),
  S('stratocumulus', 180, 120, 740, 320, 149, 0.42, 0.21, 0.12),
  S('stratocumulus', 265, 124, 750, 320, 149, 0.42, 0.23, 0.12),
]);

// 03 Gathering Rain Clouds: sheet panel 03 wants one tall bright congestus
// tower with virga under it and open sky to the right. At the variant cover
// (0.75) the sky holds only the hero tower (az 21) plus the virga card under
// it; every other slot waits past 0.80, so no second quad floats beside the
// tower. The one lower alto band arrives at cover 0.80, the first nimbus at
// 0.88.
const LAYOUT_GATHERING = Object.freeze([
  S('cumulusCongestus', 21, 190, 590, 120, 200, 0.80, -0.5, 0.5),
  S('altostratus', 36, 228, 690, 250, 94, 0.44, 0.80, 0.12),
  S('altostratus', 9, 236, 670, 230, 86, 0.36, 0.82, 0.12),
  S('altostratus', 43, 243, 660, 230, 86, 0.36, 0.83, 0.12),
  S('cumulusHumilis', 25, 205, 580, 110, 69, 0.60, 0.84, 0.12),
  S('cumulusHumilis', 17, 200, 560, 100, 62, 0.60, 0.85, 0.12),
  S('altostratus', 5, 235, 650, 220, 82, 0.36, 0.86, 0.10),
  S('cumulusNimbus', 23, 226, 610, 300, 188, 0.64, 0.88, 0.08),
  S('cumulusNimbus', 37, 224, 620, 290, 181, 0.64, 0.90, 0.08),
  S('stratocumulus', 11, 225, 600, 220, 103, 0.46, 0.90, 0.08),
  S('wash', 29, 265, 700, 340, 190, 0.24, 0.93, 0.07),
  S('stratocumulus', 13, 232, 620, 220, 103, 0.44, 0.95, 0.05),
  S('altostratus', 30, 250, 680, 230, 86, 0.34, 0.96, 0.04),
  S('wash', 22, 255, 700, 330, 180, 0.22, 0.97, 0.03),
]);

// 04 Storm: full cover all the way round. The 5 nimbus slots overlap edge to
// edge across the road view (az 355..44) as one dark wall; their rain base
// dissolves into the haze. S3 fix: low wide strato bands sit under the nimbus
// base (dist 735..745, y 112..122) across the lane and to both sides, so the
// ceiling steps down into the fog instead of cutting off in open sky; the
// first 7 slots at cover 0.5 are the 5 nimbus + the two lead low bands.
const LAYOUT_STORM = Object.freeze([
  S('cumulusNimbus', 355, 200, 550, 300, 188, 0.78, 0.020, 0.12),
  S('cumulusNimbus', 8, 196, 545, 310, 194, 0.80, 0.088, 0.12),
  S('cumulusNimbus', 20, 193, 540, 310, 194, 0.80, 0.156, 0.12),
  S('stratocumulus', 8, 118, 740, 322, 150, 0.62, 0.224, 0.12),
  S('cumulusNimbus', 32, 195, 545, 310, 194, 0.80, 0.292, 0.12),
  S('stratocumulus', 30, 112, 735, 330, 154, 0.62, 0.360, 0.12),
  S('cumulusNimbus', 44, 199, 548, 300, 188, 0.78, 0.428, 0.12),
  S('stratocumulus', 19, 122, 745, 310, 145, 0.60, 0.496, 0.12),
  S('stratocumulus', 43, 116, 740, 322, 150, 0.58, 0.520, 0.12),
  S('altostratus', 160, 240, 720, 300, 112, 0.46, 0.580, 0.12),
  S('stratocumulus', 280, 150, 740, 310, 145, 0.55, 0.630, 0.12),
  S('stratocumulus', 100, 135, 735, 300, 140, 0.58, 0.690, 0.12),
  S('altostratus', 220, 210, 730, 300, 112, 0.44, 0.740, 0.12),
  S('wash', 24, 255, 700, 360, 200, 0.26, 0.780, 0.08),
]);

// 05 Golden Dusk: warm high cirrus streaks and alto sheets over the low west
// sun; only a few low humilis at high cover. No nimbus.
const LAYOUT_GOLDEN_DUSK = Object.freeze([
  S('cirrus', 37, 290, 700, 200, 75, 0.72, -0.5, 0.5),
  S('cirrus', 51, 283, 710, 210, 79, 0.70, -0.5, 0.5),
  S('altostratus', 41, 254, 680, 250, 94, 0.46, 0.05, 0.15),
  S('cirrus', 25, 285, 700, 190, 71, 0.66, 0.15, 0.20),
  S('altostratus', 55, 263, 680, 240, 90, 0.44, 0.24, 0.20),
  S('altostratus', 29, 241, 670, 240, 90, 0.42, 0.45, 0.15),
  S('altostratus', 59, 248, 670, 230, 86, 0.42, 0.53, 0.15),
  S('cirrus', 15, 278, 705, 190, 71, 0.62, 0.60, 0.15),
  S('altostratus', 21, 260, 665, 230, 86, 0.40, 0.66, 0.14),
  S('altostratus', 63, 255, 680, 230, 86, 0.40, 0.72, 0.14),
  S('cumulusHumilis', 45, 210, 600, 110, 69, 0.60, 0.78, 0.14),
  S('cumulusHumilis', 33, 207, 610, 110, 69, 0.60, 0.84, 0.14),
  S('cumulusHumilis', 55, 214, 590, 100, 62, 0.56, 0.90, 0.10),
  S('wash', 43, 245, 700, 340, 190, 0.24, 0.95, 0.05),
]);

// 06 Moonlit Night: pale lit stratocumulus patches gathered toward the moon
// direction (az 225, elevation ~18-24 deg, in the upper chase frame band;
// the moon sits higher at 38 deg el), with thin alto, wash and one wisp. No nimbus.
const LAYOUT_MOONLIT_NIGHT = Object.freeze([
  S('stratocumulus', 35, 246, 660, 200, 93, 0.62, 0.020, 0.12),
  S('stratocumulus', 26, 230, 640, 185, 86, 0.58, 0.082, 0.12),
  S('stratocumulus', 44, 232, 640, 185, 86, 0.58, 0.144, 0.12),
  S('altostratus', 30, 268, 690, 230, 86, 0.42, 0.206, 0.12),
  S('stratocumulus', 39, 254, 670, 190, 89, 0.56, 0.268, 0.12),
  S('wash', 35, 250, 700, 300, 170, 0.24, 0.330, 0.12),
  S('stratocumulus', 21, 250, 670, 180, 84, 0.50, 0.392, 0.12),
  S('stratocumulus', 49, 248, 665, 180, 84, 0.50, 0.454, 0.12),
  S('altostratus', 42, 262, 640, 220, 82, 0.40, 0.516, 0.12),
  S('stratocumulus', 46, 216, 630, 170, 79, 0.48, 0.578, 0.12),
  S('stratocumulus', 22, 218, 630, 170, 79, 0.48, 0.640, 0.12),
  S('wash', 28, 272, 710, 300, 170, 0.22, 0.702, 0.12),
  S('altostratus', 46, 276, 700, 220, 82, 0.36, 0.764, 0.12),
  S('cirrus', 35, 284, 720, 190, 71, 0.42, 0.826, 0.12),
]);

export const CLOUD_LAYOUTS = Object.freeze({
  clearDawn: LAYOUT_CLEAR_DAWN,
  mistyMorning: LAYOUT_MISTY_MORNING,
  gathering: LAYOUT_GATHERING,
  storm: LAYOUT_STORM,
  goldenDusk: LAYOUT_GOLDEN_DUSK,
  moonlitNight: LAYOUT_MOONLIT_NIGHT,
});

// The cloudCover each variant row carries (variantLook output when forced).
export const VARIANT_COVER = Object.freeze({
  clearDawn: 0.25, mistyMorning: 0.45, gathering: 0.75,
  storm: 1.0, goldenDusk: 0.30, moonlitNight: 0.35,
});

export const CLOUD_SLOTS = 14;
export const CLOUD_TIER_CAP = Object.freeze({ 0: 3, 1: 8, 2: 14 });
export const Q0_ALPHA_CAP = 0.55;
export const PRESENCE_MIN = 0.02;

// Virga card: under the hero gathering congestus tower (az 21), gathering only, cover >= 0.35,
// Q1/Q2 only (the Q0 phone keeps its 3-cloud cap).
export const VIRGA = Object.freeze({
  cell: 'virga', az: 21, y: 56, dist: 595, w: 60, h: 108,
  alpha: 0.62, minCover: 0.35, minTier: 1,
});

// Birds: one Points draw of 5 flecks on a slow circle; clearDawn + goldenDusk
// only, Q1/Q2 only, and they fade out when cover goes overcast.
export const BIRDS = Object.freeze({
  count: 5, variants: Object.freeze(['clearDawn', 'goldenDusk']),
  minTier: 1, radius: 90, height: 70, speed: 0.035, alpha: 0.62,
  fadeFrom: 0.35, fadeSpan: 0.25,
});

export function smoothstep(a, b, x) {
  const t = clamp01((x - a) / ((b - a) || 1e-6));
  return t * t * (3 - 2 * t);
}

// Smooth 0..1 presence of one slot at a cloudCover value.
export function slotPresence(slot, cover) {
  const c = clamp01(cover);
  const t = Number.isFinite(slot.t) ? slot.t : 0;
  const r = Math.max(1e-4, Number.isFinite(slot.ramp) ? slot.ramp : 0.15);
  return smoothstep(t, t + r, c);
}

// Full cloud picture for one frame. Reuses `out` when given (no allocation in
// the frame loop). Returns:
//   { variant, cover, tier, cap, slots[14] {.., presence, visible, opacity},
//     count, nimbus, virga {visible, opacity, ...}, birds {visible, opacity} }
export function cloudPlan(variantId, cover, tier, out = {}) {
  const id = CLOUD_LAYOUTS[variantId] ? variantId : 'clearDawn';
  const layout = CLOUD_LAYOUTS[id];
  const tierRaw = Math.round(Number(tier));
  const tierN = Number.isFinite(tierRaw) ? Math.max(0, Math.min(2, tierRaw)) : 2;
  const cap = CLOUD_TIER_CAP[tierN];
  const c = clamp01(cover);
  out.variant = id;
  out.cover = c;
  out.tier = tierN;
  out.cap = cap;
  if (!Array.isArray(out.slots)) out.slots = [];
  let count = 0, nimbus = 0, visible = 0;
  for (let i = 0; i < CLOUD_SLOTS; i++) {
    const s = layout[i];
    const presence = slotPresence(s, c);
    const slot = out.slots[i] || (out.slots[i] = {});
    slot.index = i;
    slot.cell = s.cell;
    slot.az = s.az;
    slot.y = s.y;
    slot.dist = s.dist;
    slot.w = s.w;
    slot.h = s.h;
    slot.alpha = s.alpha;
    slot.t = s.t;
    slot.presence = presence;
    // Visible while there is any presence and the tier cap is not reached.
    slot.visible = presence > PRESENCE_MIN && visible < cap;
    if (slot.visible) {
      visible += 1;
      count += 1;
      if (s.cell === 'cumulusNimbus') nimbus += 1;
    }
    let opacity = s.alpha * presence;
    if (tierN === 0) opacity = Math.min(opacity, Q0_ALPHA_CAP);
    slot.opacity = slot.visible ? clamp01(opacity) : 0;
  }
  out.slots.length = CLOUD_SLOTS;
  out.count = count;
  out.nimbus = nimbus;

  // Virga: gathering only, Q1/Q2, once the congestus bank is in.
  if (!out.virga) out.virga = {};
  const v = out.virga;
  const vOn = id === 'gathering' && tierN >= VIRGA.minTier && c >= VIRGA.minCover;
  v.cell = VIRGA.cell;
  v.az = VIRGA.az; v.y = VIRGA.y; v.dist = VIRGA.dist; v.w = VIRGA.w; v.h = VIRGA.h;
  v.visible = vOn;
  v.opacity = vOn ? clamp01(VIRGA.alpha * smoothstep(VIRGA.minCover, VIRGA.minCover + 0.15, c)) : 0;

  // Birds: clearDawn + goldenDusk, Q1/Q2, fading out as cover goes overcast.
  if (!out.birds) out.birds = {};
  const b = out.birds;
  b.count = BIRDS.count;
  b.radius = BIRDS.radius;
  b.height = BIRDS.height;
  const bAllowed = tierN >= BIRDS.minTier && BIRDS.variants.includes(id);
  const bOpacity = bAllowed ? clamp01((1 - (c - BIRDS.fadeFrom) / BIRDS.fadeSpan) * BIRDS.alpha) : 0;
  b.opacity = bOpacity;
  b.visible = bOpacity > 0.01;
  return out;
}
