// Atmosphere S2 — watercolor cloud sky tests (plan §2.5, S2 done bar).
// Node only: imports the pure module web/cloud_sky.js and checks the atlas
// layout + painted bounds (with a recording 2D context), tier caps, per-variant
// layouts, cloudCover mapping and the virga/bird rules. Also reads
// web/visual_atmosphere.js as text for the one-pool / prepass-exclusion hooks.
//
// Run: node tests/js/atmosphere_clouds_test.mjs

import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';
import {
  ATLAS_SIZE, COLS, ROWS, CELL_W, CELL_H, BLEED, CELL_BAND, CLOUD_CELL_NAMES, CLOUD_CELLS,
  CLOUD_LAYOUTS, CLOUD_SLOTS, CLOUD_TIER_CAP, Q0_ALPHA_CAP, VARIANT_COVER, CONGESTUS_SPEC,
  ROAD_VIEW_AZ, ROAD_BANK_AZ, OPEN_RIGHT_AZ, MOON_AZ, VIRGA, BIRDS, PRESENCE_MIN,
  cellByName, paintCloudAtlas, paintCloudCell, slotPresence, cloudPlan, smoothstep,
} from '../../web/cloud_sky.js';

let checks = 0;
const fails = [];
function ok(cond, msg) {
  checks += 1;
  if (!cond) fails.push(msg);
}
const near = (a, b, eps = 1e-6) => Math.abs(a - b) <= eps;
const fin = (v) => typeof v === 'number' && Number.isFinite(v);
const VARIANTS = ['clearDawn', 'mistyMorning', 'gathering', 'storm', 'goldenDusk', 'moonlitNight'];

// ---------------------------------------------------------------- atlas ----
ok(ATLAS_SIZE === 1024, 'atlas is 1024x1024');
ok(COLS === 4 && ROWS === 2, 'atlas is 4x2 cells');
ok(CELL_W === 256 && CELL_H === 512, 'cell is 256x512');
ok(BLEED === 8, 'bleed is 8 px');
ok(CLOUD_CELL_NAMES.length === 8, 'eight cells in the atlas');
ok(JSON.stringify(CLOUD_CELL_NAMES) === JSON.stringify([
  'stratocumulus', 'cumulusHumilis', 'cumulusCongestus', 'cumulusNimbus',
  'altostratus', 'cirrus', 'virga', 'wash',
]), 'six cloud shapes + virga + soft wash');
ok(CLOUD_CELLS.length === 8, 'CLOUD_CELLS has 8 entries');
const seen = new Set();
for (const c of CLOUD_CELLS) {
  ok(!seen.has(c.name), `unique cell ${c.name}`);
  seen.add(c.name);
  ok(c.x >= 0 && c.y >= 0 && c.x + c.w <= ATLAS_SIZE && c.y + c.h <= ATLAS_SIZE, `${c.name} inside atlas`);
  ok(near(c.w, 256) && near(c.h, 512), `${c.name} cell w/h`);
  ok(c.art.x1 - c.art.x0 === 240 && c.art.y1 - c.art.y0 === 496, `${c.name} art box is 240x496`);
  ok(near(c.uv.u1 - c.uv.u0, 0.25) && near(c.uv.v1 - c.uv.v0, 0.5), `${c.name} uv rect is one cell`);
  ok(c.bleedUv.px === BLEED, `${c.name} bleed px`);
  // bleedUv grows uv by 8 px on every side, clamped to the atlas edge
  const wantU0 = Math.max(0, c.uv.u0 - BLEED / ATLAS_SIZE);
  const wantU1 = Math.min(1, c.uv.u1 + BLEED / ATLAS_SIZE);
  const wantV0 = Math.max(0, c.uv.v0 - BLEED / ATLAS_SIZE);
  const wantV1 = Math.min(1, c.uv.v1 + BLEED / ATLAS_SIZE);
  ok(near(c.bleedUv.u0, wantU0) && near(c.bleedUv.u1, wantU1), `${c.name} bleedUv u`);
  ok(near(c.bleedUv.v0, wantV0) && near(c.bleedUv.v1, wantV1), `${c.name} bleedUv v`);
  ok(c.art.x0 === c.x + BLEED && c.art.y0 === c.y + BLEED, `${c.name} art inset top/left by bleed`);
  ok(c.art.x1 === c.x + c.w - BLEED && c.art.y1 === c.y + c.h - BLEED, `${c.name} art inset bottom/right by bleed`);
  ok(c.bleedUv.u1 >= c.uv.u1 && c.bleedUv.v1 >= c.uv.v1 && c.bleedUv.u0 <= c.uv.u0 && c.bleedUv.v0 <= c.uv.v0, `${c.name} bleedUv covers uv`);
  // painted band: a horizontal strip of the art box, centred, grown by the 8 px
  // bleed; the quad aspect (240 / band.h) equals the cell's painted aspect.
  ok(c.band.h === CELL_BAND[c.name] && c.band.y1 - c.band.y0 === c.band.h, `${c.name} band height`);
  ok(c.band.y0 >= c.art.y0 && c.band.y1 <= c.art.y1, `${c.name} band inside art box`);
  ok(Math.abs((c.band.y0 + c.band.y1) / 2 - (c.y + c.h / 2)) <= 1, `${c.name} band centred in cell`);
  ok(near(c.aspect, 240 / c.band.h), `${c.name} aspect = 240 / band.h`);
  ok(near(c.quadUv.u0, (c.x + BLEED) / ATLAS_SIZE) && near(c.quadUv.u1, (c.x + c.w - BLEED) / ATLAS_SIZE), `${c.name} quadUv u spans the art width`);
  ok(near(c.quadUv.v1, 1 - Math.max(c.y, c.band.y0 - BLEED) / ATLAS_SIZE) && near(c.quadUv.v0, 1 - Math.min(c.y + c.h, c.band.y1 + BLEED) / ATLAS_SIZE), `${c.name} quadUv v spans the band + bleed`);
  ok(c.quadUv.u0 >= c.bleedUv.u0 - 1e-9 && c.quadUv.u1 <= c.bleedUv.u1 + 1e-9 && c.quadUv.v0 >= c.bleedUv.v0 - 1e-9 && c.quadUv.v1 <= c.bleedUv.v1 + 1e-9, `${c.name} quadUv inside cell bleed`);
}
ok(cellByName('cirrus').index === 5 && cellByName('nope') === null, 'cellByName lookup');

// ------------------------------------------------- painter / bleed check ----
// Recording 2D context: records every fill and stroke with its path bounds,
// line width and colour alpha, so the test checks the watercolor method:
// one closed silhouette fill, 300..800 brush strokes, a soft wet rim on a
// gradient (2..4 px, no ink outline), underbelly hatching, and 8 px bleed.
function parseAlpha(style) {
  if (typeof style !== 'string') return null;
  const m = /rgba\([^)]*,\s*([0-9.]+)\s*\)/.exec(style);
  return m ? Number(m[1]) : null;
}
function recorder() {
  const rec = {
    ops: 0, fills: [], strokes: [], rects: [], grads: [], styles: [], alphas: 0,
    minX: Infinity, maxX: -Infinity, minY: Infinity, maxY: -Infinity,
    fillStyle: '', strokeStyle: '', lineWidth: 1, lineCap: 'butt', lineJoin: 'miter', _path: [],
    save() {}, restore() {}, clip() {}, translate() {}, rotate() {}, closePath() {},
  };
  const mark = (x0, y0, x1, y1) => {
    rec.minX = Math.min(rec.minX, x0); rec.maxX = Math.max(rec.maxX, x1);
    rec.minY = Math.min(rec.minY, y0); rec.maxY = Math.max(rec.maxY, y1);
  };
  const markPath = (pts, pad) => { for (const [x, y] of pts) mark(x - pad, y - pad, x + pad, y + pad); };
  rec.beginPath = () => { rec._path = []; };
  rec.moveTo = (x, y) => { rec._path.push([x, y]); };
  rec.lineTo = (x, y) => { rec._path.push([x, y]); };
  rec.quadraticCurveTo = (cx, cy, x, y) => { rec._path.push([cx, cy], [x, y]); };
  rec.bezierCurveTo = (c1x, c1y, c2x, c2y, x, y) => { rec._path.push([c1x, c1y], [c2x, c2y], [x, y]); };
  rec.fill = () => {
    rec.ops += 1;
    rec.fills.push({ pts: rec._path.length, alpha: parseAlpha(rec.fillStyle) });
    markPath(rec._path, 0);
  };
  rec.stroke = () => {
    rec.ops += 1;
    const grad = typeof rec.strokeStyle !== 'string';
    rec.strokes.push({ lw: rec.lineWidth, pts: rec._path.length, style: grad ? 'grad' : 'rgba', alpha: parseAlpha(rec.strokeStyle) });
    markPath(rec._path, rec.lineWidth / 2);
  };
  rec.fillRect = (x, y, w, h) => { rec.ops += 1; rec.rects.push([x, y, w, h]); mark(x, y, x + w, y + h); };
  const makeGrad = (stops) => ({
    addColorStop(t, col) { stops.push(col); rec.styles.push(col); if (String(col).includes('rgba(')) rec.alphas += 1; },
  });
  rec.createLinearGradient = (x0, y0, x1, y1) => { mark(x0, y0, x1, y1); const g = makeGrad([]); rec.grads.push(g); return g; };
  rec.createRadialGradient = (x0, y0, r0, x1, y1, r1) => {
    mark(x0 - r0, y0 - r0, x0 + r0, y0 + r0); mark(x1 - r1, y1 - r1, x1 + r1, y1 + r1);
    const g = makeGrad([]); rec.grads.push(g); return g;
  };
  Object.defineProperty(rec, 'fillStyle', {
    get() { return rec._fs || ''; },
    set(v) { rec._fs = v; if (typeof v === 'string') rec.styles.push(v); },
  });
  Object.defineProperty(rec, 'strokeStyle', {
    get() { return rec._ss || ''; },
    set(v) { rec._ss = v; if (typeof v === 'string') rec.styles.push(v); },
  });
  return rec;
}

// Whole atlas: 8 cells painted and nothing outside the 1024x1024 canvas.
const all = recorder();
ok(paintCloudAtlas(all) === 8, 'paintCloudAtlas paints 8 cells');
ok(all.ops >= 400, 'atlas painter draws every cell');
ok(all.minX >= -0.01 && all.minY >= -0.01 && all.maxX <= ATLAS_SIZE + 0.01 && all.maxY <= ATLAS_SIZE + 0.01, 'atlas stays inside the 1024 canvas');
const BRUSH = {
  stratocumulus: 300, cumulusHumilis: 300, cumulusCongestus: 300, cumulusNimbus: 300,
  altostratus: 300, cirrus: 40, virga: 100,
};
for (let i = 0; i < CLOUD_CELLS.length; i++) {
  const cell = CLOUD_CELLS[i];
  const rec = recorder();
  const painted = paintCloudCell(rec, i);
  ok(painted === cell, `${cell.name} painted by paintCloudCell`);
  ok(rec.ops > 0, `${cell.name} has geometry`);
  ok(rec.grads.length > 0, `${cell.name} uses gradient shading`);
  // Art (every fill, stroke with its half width, rect and gradient endpoint)
  // stays inside the art box: 8 px of clear margin on every side.
  const eps = 0.01;
  ok(rec.minX >= cell.art.x0 - eps, `${cell.name} left edge keeps bleed (${rec.minX} >= ${cell.art.x0})`);
  ok(rec.maxX <= cell.art.x1 + eps, `${cell.name} right edge keeps bleed (${rec.maxX} <= ${cell.art.x1})`);
  ok(rec.minY >= cell.art.y0 - eps, `${cell.name} top edge keeps bleed (${rec.minY} >= ${cell.art.y0})`);
  ok(rec.maxY <= cell.art.y1 + eps, `${cell.name} bottom edge keeps bleed (${rec.maxY} <= ${cell.art.y1})`);
  // cream -> slate shading: at least one light and one dark stop
  const stops = rec.styles.join('|');
  const hasLight = /242,234,216|232,217,195|246,194,122/.test(stops);
  const hasDark = /91,101,102|46,56,66|128,138,140/.test(stops);
  ok(hasLight, `${cell.name} has a cream/sand/gold top`);
  if (cell.name !== 'wash') ok(hasDark, `${cell.name} has a wet slate/ink underside`);
  ok(rec.alphas > 0, `${cell.name} shades with alpha`);
  if (cell.name === 'wash') {
    ok(rec.rects.length === 1, 'wash is one soft fillRect');
    ok(rec.strokes.length === 0, 'wash has no strokes');
    continue;
  }
  // no opaque ink outline on any cloud: every string-colour stroke is translucent
  ok(rec.strokes.every(s => s.alpha === null || s.alpha < 0.7), `${cell.name} has no opaque ink outline`);
  if (cell.name === 'cirrus') {
    ok(rec.fills.length >= 10, 'cirrus: thin pulled streak slivers');
    ok(rec.fills.every(f => f.alpha === null), 'cirrus: gold-to-steel gradient slivers');
    ok(rec.strokes.length >= 40, 'cirrus: fine strokes along the streaks');
    continue;
  }
  // one closed silhouette, filled once (no circle stacks)
  ok(rec.fills.some(f => f.pts >= 14), `${cell.name}: one closed silhouette fill`);
  ok(rec.strokes.length >= BRUSH[cell.name] && rec.strokes.length <= 900, `${cell.name}: ${rec.strokes.length} strokes (want ${BRUSH[cell.name]}..800 brush + rim + hatch)`);
  // soft wet rim: a 2..4 px gradient stroke on the underside / shadow side
  ok(rec.strokes.some(s => s.style === 'grad' && s.lw >= 2 && s.lw <= 4.2), `${cell.name}: soft wet rim stroke 2..4 px`);
  // fine, sparse hatching in the underbelly shade
  const hatchN = rec.strokes.filter(s => s.lw <= 1.4 && s.alpha !== null && s.alpha <= 0.15).length;
  if (cell.name !== 'virga') ok(hatchN >= 20, `${cell.name}: underbelly hatching (${hatchN} thin strokes)`);
}

// Deterministic paint: two runs record the same strokes.
const r1 = recorder(), r2 = recorder();
paintCloudCell(r1, 2); paintCloudCell(r2, 2);
ok(JSON.stringify(r1.strokes) === JSON.stringify(r2.strokes), 'atlas paint is deterministic');

// ---------------------------------------------------------- layouts --------
ok(CLOUD_SLOTS === 14, '14 cloud slots per variant');
ok(CLOUD_TIER_CAP[0] === 3 && CLOUD_TIER_CAP[1] === 8 && CLOUD_TIER_CAP[2] === 14, 'tier caps 3 / 8 / 14');
ok(Q0_ALPHA_CAP === 0.55, 'Q0 alpha cap 0.55');
const validCells = new Set(CLOUD_CELL_NAMES);
for (const id of VARIANTS) {
  const lay = CLOUD_LAYOUTS[id];
  ok(Array.isArray(lay) && lay.length === 14, `${id}: 14 slot definitions`);
  ok(typeof VARIANT_COVER[id] === 'number', `${id}: has a default cover`);
  const cellsSeen = new Set();
  for (let i = 0; i < lay.length; i++) {
    const s = lay[i];
    ok(validCells.has(s.cell), `${id}[${i}] cell is in the atlas (${s.cell})`);
    cellsSeen.add(s.cell);
    for (const k of ['az', 'y', 'dist', 'w', 'h', 'alpha', 't', 'ramp']) ok(fin(s[k]), `${id}[${i}].${k} finite`);
    ok(s.az >= 0 && s.az <= 360, `${id}[${i}] az in 0..360`);
    ok(s.w > 0 && s.h > 0 && s.alpha > 0 && s.alpha <= 0.8, `${id}[${i}] size/alpha sane`);
    // every quad keeps its cell's painted aspect, so shapes are not stretched
    if (s.cell !== 'wash') ok(Math.abs(s.w / s.h - cellByName(s.cell).aspect) <= 0.03, `${id}[${i}] quad aspect matches ${s.cell} (${(s.w / s.h).toFixed(2)} vs ${cellByName(s.cell).aspect.toFixed(2)})`);
    ok(s.dist >= 500 && s.dist <= 760, `${id}[${i}] dist inside the dome (ring 540..720)`);
    ok(s.y > 0 && s.y < 520, `${id}[${i}] height inside the dome`);
    ok(s.ramp > 0, `${id}[${i}] fade ramp > 0`);
  }
  ok(cellsSeen.size >= 2, `${id}: uses more than one shape (${cellsSeen.size})`);
}
// distinct layouts (not the same 14 sprites retinted)
const sigs = new Set(VARIANTS.map(id => CLOUD_LAYOUTS[id].map(s => `${s.cell}@${Math.round(s.az)}/${Math.round(s.y)}`).join(',')));
ok(sigs.size === 6, 'six distinct layouts');

// clearDawn: 3-5 small cumulus humilis low + one cirrus streak, west bank,
// right side open.
{
  const lay = CLOUD_LAYOUTS.clearDawn;
  ok(lay.every(s => !(s.az > OPEN_RIGHT_AZ[0] && s.az < OPEN_RIGHT_AZ[1])), 'clearDawn: right side open');
  ok(lay.filter(s => s.az >= ROAD_BANK_AZ[0] && s.az <= ROAD_BANK_AZ[1]).length === 14, 'clearDawn: all slots in the road-view bank');
  const p = cloudPlan('clearDawn', VARIANT_COVER.clearDawn, 2);
  ok(p.count === 5, `clearDawn @cover 0.25: 5 clouds (got ${p.count})`);
  const vis = p.slots.filter(s => s.visible);
  ok(vis.filter(s => s.cell === 'cumulusHumilis').length === 4, 'clearDawn: 4 cumulus humilis');
  ok(vis.filter(s => s.cell === 'cirrus').length === 1, 'clearDawn: 1 cirrus streak');
  ok(vis.every(s => s.cell !== 'cumulusNimbus'), 'clearDawn: no nimbus');
  ok(vis.filter(s => s.cell === 'cumulusHumilis').every(s => s.y <= CLOUD_LAYOUTS.clearDawn[4].y - 8), 'clearDawn: humilis sit low under the cirrus streak');
  ok(p.nimbus === 0, 'clearDawn: nimbus count 0');
  const q0 = cloudPlan('clearDawn', VARIANT_COVER.clearDawn, 0);
  ok(q0.count === 3 && q0.slots.filter(s => s.visible).every(s => s.cell === 'cumulusHumilis'), 'clearDawn Q0: 3 humilis');
  ok(q0.slots.every(s => s.opacity <= Q0_ALPHA_CAP + 1e-9), 'clearDawn Q0: alpha under 0.55');
  ok(q0.birds.visible === false, 'clearDawn Q0: birds off');
  const q1 = cloudPlan('clearDawn', VARIANT_COVER.clearDawn, 1);
  ok(q1.birds.visible === true && q1.birds.opacity > 0.3, 'clearDawn Q1: birds on');
  ok(q1.count === 5, 'clearDawn Q1 keeps all 5 base shapes');
}

// mistyMorning: flat stratocumulus blanket, no cloud shapes beyond strato/alto/wash.
{
  const cells = new Set(CLOUD_LAYOUTS.mistyMorning.map(s => s.cell));
  ok([...cells].every(c => ['stratocumulus', 'altostratus', 'wash'].includes(c)), 'mistyMorning: only strato/alto/wash');
  ok(CLOUD_LAYOUTS.mistyMorning.filter(s => s.cell === 'stratocumulus').length >= 8, 'mistyMorning: strato blanket >= 8');
  ok(CLOUD_LAYOUTS.mistyMorning.filter(s => s.az >= ROAD_VIEW_AZ - 20 && s.az <= ROAD_VIEW_AZ + 20 && s.cell === 'stratocumulus').length >= 4, 'mistyMorning: blanket crosses the road view');
  const p = cloudPlan('mistyMorning', VARIANT_COVER.mistyMorning, 2);
  ok(p.count === 14, `mistyMorning @cover 0.45: full blanket (got ${p.count})`);
  ok(p.slots.every(s => s.cell !== 'cumulusNimbus'), 'mistyMorning: no nimbus');
  ok(p.virga.visible === false, 'mistyMorning: no virga');
  ok(p.birds.visible === false, 'mistyMorning: no birds');
  const azs = CLOUD_LAYOUTS.mistyMorning.map(s => s.az);
  ok(Math.max(...azs) - Math.min(...azs) >= 200, 'mistyMorning: blanket goes all round');
  // S3 fix: a stepped ceiling, not one plank — three distance tiers that overlap
  // in the road view, plus a ragged lower edge (no straight cut).
  const mistyView = CLOUD_LAYOUTS.mistyMorning.filter(s => s.az >= ROAD_VIEW_AZ - 18 && s.az <= ROAD_VIEW_AZ + 18 && s.cell === 'stratocumulus');
  const tiers = new Set(mistyView.map(s => Math.round(s.dist / 40)));
  ok(tiers.size >= 3, `mistyMorning: ceiling has ${tiers.size} distance tiers in the road view (want >= 3)`);
  ok(mistyView.filter(s => s.dist >= 720).length >= 2 && mistyView.some(s => s.dist <= 570), 'mistyMorning: far low bands under a near tier');
  const src = readFileSync(new URL('../../web/cloud_sky.js', import.meta.url), 'utf8');
  ok(src.includes('raggedBase') && src.includes('eraseBottom') && src.includes("destination-out"), 'ceiling cells erase their lower edge (ragged fringe, no straight cut)');
  ok((src.match(/raggedBase: 0\.34/g) || []).length === 1 && (src.match(/eraseBottom\(g, xl/g) || []).length >= 2, 'strato, alto and nimbus lower edges dissolve');
}

// gathering: one hero congestus tower with virga under it, open sky to the
// right; every other slot waits past cover 0.80, so no second quad floats
// beside the tower at the variant cover.
{
  const lay = CLOUD_LAYOUTS.gathering;
  ok(lay.every(s => !(s.az > OPEN_RIGHT_AZ[0] && s.az < OPEN_RIGHT_AZ[1])), 'gathering: right side open');
  ok(lay.filter(s => s.az >= ROAD_BANK_AZ[0] && s.az <= ROAD_BANK_AZ[1]).length === 14, 'gathering: all slots in the road-view bank');
  const p = cloudPlan('gathering', VARIANT_COVER.gathering, 2);
  const vis = p.slots.filter(s => s.visible);
  ok(p.count === 1, `gathering @cover 0.75: 1 cloud, the hero tower only (got ${p.count})`);
  ok(vis.length === 1 && vis[0].cell === 'cumulusCongestus', 'gathering: the tower is the only cloud in the sky');
  ok(vis[0].az === lay[0].az, 'gathering: the tower sits on the bank az');
  ok(lay.slice(1).every(s => slotPresence(s, VARIANT_COVER.gathering) === 0), 'gathering: no second quad draws beside the tower at cover 0.75');
  ok(p.nimbus === 0, 'gathering @0.75: nimbus not yet');
  ok(p.virga.visible === true && p.virga.opacity > 0.3, 'gathering: virga card on under the tower');
  ok(p.virga.cell === 'virga' && p.virga.az === lay[0].az, 'gathering: virga under the hero congestus');
  ok(p.virga.y + p.virga.h <= lay[0].y, 'gathering: virga hem hangs below the tower centre');
  ok(p.birds.visible === false, 'gathering: no birds');
  const q0 = cloudPlan('gathering', VARIANT_COVER.gathering, 0);
  ok(q0.count === 1 && q0.slots.filter(s => s.visible).map(s => s.cell).join() === 'cumulusCongestus', 'gathering Q0: tower only');
  ok(q0.virga.visible === false, 'gathering Q0: virga off (phone keeps 3 clouds)');
  const q1 = cloudPlan('gathering', VARIANT_COVER.gathering, 1);
  ok(q1.virga.visible === true, 'gathering Q1: virga on');
  ok(q1.count === 1, 'gathering Q1: 1 cloud (tower) + virga');
  ok(cloudPlan('gathering', 0.2, 2).virga.visible === false, 'gathering: no virga before the bank gathers');
  ok(p.slots.some(s => s.cell === 'cumulusNimbus' && !s.visible), 'gathering: nimbus exists only for full cover');
  const pc = cloudPlan('gathering', 0.86, 2);
  ok(pc.count >= 2 && pc.slots.some(s => s.visible && s.cell === 'altostratus'), 'gathering @0.86: the side alto band arrives as cover builds');
}

// congestus cell (S2 final fix): hand-built tower silhouette rules.
{
  const cell = cellByName('cumulusCongestus');
  ok(CONGESTUS_SPEC.crownW / CONGESTUS_SPEC.waistW >= 1.4, `congestus: crown ${CONGESTUS_SPEC.crownW * 2} px >= 1.4x the shaft ${CONGESTUS_SPEC.waistW * 2} px`);
  ok(CONGESTUS_SPEC.fadeBase === 0.17, 'congestus: 17 % base taper kept');
  const rec = recorder();
  paintCloudCell(rec, cell.index);
  const stops = rec.styles.join('|');
  ok(/248,240,222|242,234,216|244,232,210/.test(stops), 'congestus: bright cream on the lit top/left');
  ok(/104,126,146|120,138,154|96,114,130/.test(stops), 'congestus: grey-blue shade on the right');
  ok(rec.fills.length >= 1 && rec.rects.length >= 4, 'congestus: opaque body fill + clipped light/shade rects');
  ok(rec.strokes.length >= 300 && rec.strokes.length <= 900, `congestus: ${rec.strokes.length} strokes`);
}

// storm: full cover all round, 14 at 1.0 incl 5 nimbus.
{
  const lay = CLOUD_LAYOUTS.storm;
  ok(lay.filter(s => s.cell === 'cumulusNimbus').length === 5, 'storm: 5 nimbus slots');
  const azs = lay.map(s => s.az);
  ok(Math.max(...azs) - Math.min(...azs) >= 250, 'storm: cover all the way round');
  const p1 = cloudPlan('storm', 1.0, 2);
  ok(p1.count === 14, `storm @1.0: 14 clouds (got ${p1.count})`);
  ok(p1.nimbus === 5, `storm @1.0: 5 nimbus (got ${p1.nimbus})`);
  ok(p1.slots.every(s => s.visible && s.opacity > 0.2), 'storm @1.0: every slot up and solid');
  const p0 = cloudPlan('storm', 0.0, 2);
  ok(p0.count === 0, `storm @0.0: 0 clouds (got ${p0.count})`);
  const ph = cloudPlan('storm', 0.5, 2);
  ok(ph.count === 7, `storm @0.5: 7 clouds (got ${ph.count})`);
  ok(ph.nimbus === 5, 'storm @0.5: nimbus wall already in');
  const q0 = cloudPlan('storm', 1.0, 0);
  ok(q0.count === 3 && q0.nimbus === 3, 'storm Q0: 3 nimbus');
  ok(q0.slots.every(s => s.opacity <= Q0_ALPHA_CAP + 1e-9), 'storm Q0: alpha cap 0.55');
  const q1 = cloudPlan('storm', 1.0, 1);
  ok(q1.count === 8 && q1.nimbus === 5, 'storm Q1: 8 clouds (5 nimbus)');
  // S3 fix: low wide bands under the nimbus base so the ceiling steps down to
  // the fog instead of cutting off across open sky; two of them lead at 0.5.
  const low = lay.filter(s => s.cell === 'stratocumulus' && s.dist >= 720 && s.y <= 130);
  ok(low.length >= 4, `storm: ${low.length} low strato bands under the nimbus base (want >= 4)`);
  ok(low.filter(s => s.az >= ROAD_VIEW_AZ - 20 && s.az <= ROAD_VIEW_AZ + 20).length >= 3, 'storm: low bands cross the road view');
  ok(lay.slice(0, 7).filter(s => low.includes(s)).length === 2, 'storm @0.5: 5 nimbus + 2 lead low bands = 7');
}

// goldenDusk: warm cirrus + alto streaks, no nimbus.
{
  const lay = CLOUD_LAYOUTS.goldenDusk;
  ok(lay.filter(s => s.cell === 'cirrus').length >= 3, 'goldenDusk: cirrus streaks');
  ok(lay.filter(s => s.cell === 'altostratus').length >= 5, 'goldenDusk: alto streaks');
  ok(lay.every(s => s.cell !== 'cumulusNimbus'), 'goldenDusk: no nimbus slot');
  const p = cloudPlan('goldenDusk', VARIANT_COVER.goldenDusk, 2);
  const vis = p.slots.filter(s => s.visible);
  ok(p.count === 5, `goldenDusk @cover 0.30: 5 clouds (got ${p.count})`);
  ok(vis.filter(s => s.cell === 'cirrus').length === 3, 'goldenDusk: 3 cirrus at base cover');
  ok(vis.filter(s => s.cell === 'altostratus').length === 2, 'goldenDusk: 2 alto at base cover');
  ok(vis.every(s => s.y >= 200), 'goldenDusk: streaks sit high');
  ok(vis.every(s => s.az >= ROAD_VIEW_AZ - 20 && s.az <= ROAD_VIEW_AZ + 45), 'goldenDusk: streaks across the road view');
  ok(p.birds.visible === true, 'goldenDusk: birds on');
  ok(cloudPlan('goldenDusk', 0.8, 2).birds.visible === false, 'goldenDusk: birds gone when overcast');
}

// moonlitNight: stratocumulus patches toward the moon, placed in the road
// view (az 21..49; the moon itself is at az 225, 38 deg up, off frame), no nimbus.
{
  const lay = CLOUD_LAYOUTS.moonlitNight;
  ok(lay.every(s => Math.abs(s.az - ROAD_VIEW_AZ) <= 28), 'moonlitNight: every slot within 28 deg of the road view');
  ok(lay.filter(s => s.cell === 'stratocumulus').length >= 6, 'moonlitNight: strato patches');
  ok(lay.every(s => s.cell !== 'cumulusNimbus'), 'moonlitNight: no nimbus slot');
  const p = cloudPlan('moonlitNight', VARIANT_COVER.moonlitNight, 2);
  const vis = p.slots.filter(s => s.visible);
  ok(p.count === 6, `moonlitNight @cover 0.35: 6 patches (got ${p.count})`);
  ok(vis.filter(s => s.cell === 'stratocumulus').length === 4, 'moonlitNight: 4 strato patches at base cover');
  ok(vis.every(s => s.az >= ROAD_VIEW_AZ - 8 && s.az <= ROAD_VIEW_AZ + 28), 'moonlitNight: patches cluster in the road view');
  ok(vis.every(s => s.y >= 200), 'moonlitNight: patches ride high in the upper frame band');
  ok(p.birds.visible === false, 'moonlitNight: no birds');
  const q0 = cloudPlan('moonlitNight', VARIANT_COVER.moonlitNight, 0);
  ok(q0.count === 3 && q0.slots.filter(s => s.visible).every(s => s.cell === 'stratocumulus'), 'moonlitNight Q0: 3 strato patches');
}

// ------------------------------------------- cloudCover mapping + smooth ----
// storm: count and opacity grow smoothly with cover, no jumps, no NaN.
{
  const counts = [0, 0.25, 0.5, 0.75, 1.0].map(c => cloudPlan('storm', c, 2).count);
  ok(counts[0] === 0 && counts[2] === 7 && counts[4] === 14, `storm cover 0/0.5/1 -> ${counts[0]}/${counts[2]}/${counts[4]}`);
  ok(counts.every((n, i) => i === 0 || n >= counts[i - 1]), 'storm count is monotonic in cover');
  let prev = cloudPlan('storm', 0, 2, {}).count;
  let prevOp = cloudPlan('storm', 0, 2).slots.map(s => s.opacity);
  let maxStep = 0;
  for (let c = 0.005; c <= 1.0001; c += 0.005) {
    const p = cloudPlan('storm', c, 2);
    ok(p.count >= prev, `storm count monotonic at ${c.toFixed(3)}`);
    prev = p.count;
    for (let i = 0; i < CLOUD_SLOTS; i++) {
      const s = p.slots[i];
      ok(fin(s.opacity) && s.opacity >= 0 && s.opacity <= 1, `storm opacity sane at ${c.toFixed(3)}`);
      ok(s.opacity >= prevOp[i] - 1e-9, 'opacity never drops as cover rises');
      maxStep = Math.max(maxStep, s.opacity - prevOp[i]);
    }
    prevOp = p.slots.map(s => s.opacity);
  }
  ok(maxStep <= 0.12, `no pop: biggest opacity step per 0.005 cover is ${maxStep.toFixed(3)}`);
  // slotPresence edge cases
  ok(slotPresence({ t: -0.5, ramp: 0.5 }, 0) === 1, 'always slots are on at cover 0');
  ok(slotPresence({ t: 0.5, ramp: 0.2 }, 0.5) === 0, 'threshold slot off at its threshold');
  ok(slotPresence({ t: 0.5, ramp: 0.2 }, 0.7) === 1, 'ramp slot full at threshold+ramp');
  ok(slotPresence({ t: 0.5, ramp: 0.2 }, 0.6) > 0.49 && slotPresence({ t: 0.5, ramp: 0.2 }, 0.6) < 0.51, 'smoothstep midpoint');
  ok(smoothstep(0, 1, 0.5) === 0.5, 'smoothstep helper');
}

// all variants x covers x tiers: counts, caps, finite output
const covers = [0, 0.1, 0.25, 0.45, 0.5, 0.75, 0.9, 1.0];
for (const id of VARIANTS) {
  for (const tier of [0, 1, 2]) {
    const cap = CLOUD_TIER_CAP[tier];
    let last = -1;
    for (const c of covers) {
      const p = cloudPlan(id, c, tier);
      ok(p.variant === id && near(p.cover, c) && p.tier === tier && p.cap === cap, `${id} t${tier} c${c}: plan header`);
      ok(p.count <= cap, `${id} t${tier} c${c}: count ${p.count} <= cap ${cap}`);
      ok(p.count >= last, `${id} t${tier}: count monotonic in cover`);
      last = p.count;
      ok(fin(p.count) && fin(p.nimbus) && p.count === p.nimbus + p.slots.filter(s => s.visible && s.cell !== 'cumulusNimbus').length, `${id} t${tier} c${c}: count == nimbus + others`);
      ok(p.count === p.slots.filter(s => s.visible).length, `${id} t${tier} c${c}: count == visible slots`);
      for (const s of p.slots) {
        for (const k of ['az', 'y', 'dist', 'w', 'h', 'alpha', 'presence', 'opacity']) ok(fin(s[k]), `${id} t${tier} c${c} slot${s.index}.${k} finite`);
        ok(s.opacity >= 0 && s.opacity <= 1, `${id}: opacity in 0..1`);
        ok(s.visible ? s.presence > PRESENCE_MIN : true, `${id}: visible slot has presence`);
        if (tier === 0) ok(s.opacity <= Q0_ALPHA_CAP + 1e-9, `${id} Q0: opacity <= 0.55`);
      }
      for (const k of ['opacity']) ok(fin(p.virga[k]) && fin(p.birds[k]) && fin(p.birds.opacity), `${id}: virga/birds finite`);
      ok(p.virga.visible === false || id === 'gathering', `${id}: virga only gathering`);
      ok((p.birds.visible === true) === (BIRDS.variants.includes(id) && tier >= 1 && c < 0.6), `${id} t${tier} c${c}: bird rule`);
      if (tier === 0) ok(p.birds.visible === false, `${id} Q0: birds off`);
    }
  }
  // cover 0 and 1.0 endpoints
  const z = cloudPlan(id, 0, 2), o = cloudPlan(id, 1, 2);
  ok(fin(z.count) && fin(o.count), `${id}: endpoints finite`);
  ok(o.count >= z.count, `${id}: more cover, more clouds`);
  ok(o.count === (id === 'clearDawn' ? 14 : id === 'mistyMorning' ? 14 : id === 'gathering' ? 14 : id === 'storm' ? 14 : id === 'goldenDusk' ? 14 : 14), `${id} @1.0: all 14 slots`);
  ok(cloudPlan(id, NaN, 2).cover === 0 && fin(cloudPlan(id, NaN, 2).count), `${id}: NaN cover is safe`);
  ok(cloudPlan(id, 0.5, NaN).tier === 2 && fin(cloudPlan(id, 0.5, NaN).count), `${id}: NaN tier falls back to Q2`);
  ok(cloudPlan('unknown', 0.5, 2).variant === 'clearDawn', 'unknown variant falls back safely');
  // plan object reuse: same result, no lost slots
  const re = {};
  const a = cloudPlan(id, 0.6, 2, re);
  const b = cloudPlan(id, 0.7, 2, re);
  ok(a === b && b.slots.length === 14, `${id}: plan object is reusable`);
}

// ------------------------------------------------------- source checks -----
const here = dirname(fileURLToPath(import.meta.url));
const root = join(here, '..', '..');
const atmo = readFileSync(join(root, 'web', 'visual_atmosphere.js'), 'utf8');
ok(/from '\.\/cloud_sky\.js'/.test(atmo), 'visual_atmosphere imports cloud_sky.js');
ok(/paintCloudAtlas\(/.test(atmo), 'atlas painted once from paintCloudAtlas');
ok(/cloudPlan\(/.test(atmo), 'pool filled from cloudPlan');
ok((atmo.match(/new THREE\.CanvasTexture\(/g) || []).length >= 3, 'one canvas per texture (atlas, star, glow, birds)');
ok(/InstancedBufferGeometry/.test(atmo), 'cloud pool is one instanced quad geometry');
ok(/iUv|aUv/.test(atmo), 'per-quad atlas uv attribute');
ok((atmo.match(/new THREE\.Sprite\(/g) || []).length <= 3, 'no new sprites: only moon glow + sun glow remain');
ok((atmo.match(/new THREE\.Points\(/g) || []).length === 2, 'exactly two Points draws: stars + birds');
ok(/cloudPool/.test(atmo) && /skySprites\s*=\s*\[[^\]]*cloudPool[^\]]*\]/.test(atmo.replace(/\n\s*/g, ' ')), 'cloud pool is kept out of the depth prepass');
ok(/skySprites\s*=\s*\[[^\]]*birds[^\]]*\]/.test(atmo.replace(/\n\s*/g, ' ')), 'birds are kept out of the depth prepass');
ok(/cloudAtlas/.test(atmo), 'atlas readback hook for QA evidence');
ok(/clouds:\s*cloud/.test(atmo), 'debug reports the cloud count');
const game = readFileSync(join(root, 'web', 'game.js'), 'utf8');
ok(/cloudCover/.test(game), 'game passes cloudCover');
ok(/atmosphere\.clouds/.test(game) || /clouds\(\)/.test(game), 'QA probe reports clouds');

if (fails.length) {
  console.error('atmosphere_clouds_test: ' + fails.length + ' FAILED of ' + checks);
  for (const f of fails.slice(0, 40)) console.error('  FAIL ' + f);
  process.exit(1);
}
console.log('atmosphere_clouds_test: ' + checks + ' checks passed');
