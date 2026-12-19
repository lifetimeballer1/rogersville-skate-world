// Lee Street boarded base house (site: lee-st-house).
//
// The model agent owns models/base-house/. Until the GLB lands this module
// draws a low-poly stand-in with the same footprint and node names. When the
// GLB lands, useModelTemplate() swaps it in (normalised to the same compound
// bounds) while collision, openings and anchors stay authored here.
//
// Scene frame: x east, y north, up metres. THREE frame: (x, up, -y).
// House body: scene x 2189..2195 (6 m), y -2450..-2442 (8 m). Front (east)
// wall faces Lee Street. Carport: x 2189..2195, y -2454..-2450. Woodpile
// corner: x 2189..2190.5, y -2442..-2440.5. Steps: x 2195..2196.2.
//
// Expected GLB node names (same as the stand-in):
//   base-house, house_body, roof, front_door, front_window_1, front_window_2,
//   steps, carport, carport_post_1..4, woodpile, board_rack, chimney.
// The GLB should use the same local axes: +X east/front, +Y up, +Z south.

import { splitMergedLeaf, stepDoorAngle } from './doors.js';

export const LEE_ST_SITE_ID = 'lee-st-house';
export const HOME_1205_SITE_ID = 'turner-1205-white-house';

export const HOUSE_SPEC = Object.freeze({
  siteId: LEE_ST_SITE_ID,
  centre_m: [2196, -2446],
  origin_m: [2188, -2454],
  size_m: [16, 16],
  // Local origin for the THREE root: scene (2192, -2446); three (2192, up, 2446).
  root_scene: [2192, -2446],
  body: { x0: 2189, x1: 2195, y0: -2450, y1: -2442 },
  carport: { x0: 2189, x1: 2195, y0: -2454, y1: -2450 },
  woodpile: { x0: 2189, x1: 2190.5, y0: -2442, y1: -2440.5 },
  steps: { x0: 2195, x1: 2196.2, y0: -2446.8, y1: -2445.2 },
  door_scene: [2195.0, -2446.0],
  anchors: Object.freeze({
    workbench: { x: 2192, y: -2452, label: 'Workbench under the carport', types: ['workbench'] },
    board_rack: { x: 2193.4, y: -2452.5, label: 'Board rack under the carport', types: ['board_rack'] },
    garden_plot: { x: 2191.5, y: -2440.5, label: 'Garden by the woodpile', types: ['garden_plot'] },
  }),
  openings: Object.freeze({
    front_door: {
      id: 'front_door', label: 'Front door', kind: 'door',
      scene: [2195.0, -2446.0], local: [3.0, 1.05, 0.0],
      width: 1.2, height: 2.1,
      hp: [0, 100, 160, 240],
      cost: [null, { wood: 4 }, { metal: 2, wood: 2 }, { parts: 1, metal: 2 }],
    },
    front_window_1: {
      id: 'front_window_1', label: 'Front window 1', kind: 'window',
      scene: [2195.0, -2448.2], local: [3.0, 1.5, 2.2],
      width: 1.2, height: 1.1,
      hp: [0, 60, 110, 170],
      cost: [null, { wood: 3 }, { metal: 2, wood: 1 }, { parts: 1, metal: 2 }],
    },
    front_window_2: {
      id: 'front_window_2', label: 'Front window 2', kind: 'window',
      scene: [2195.0, -2443.8], local: [3.0, 1.5, -2.2],
      width: 1.2, height: 1.1,
      hp: [0, 60, 110, 170],
      cost: [null, { wood: 3 }, { metal: 2, wood: 1 }, { parts: 1, metal: 2 }],
    },
  }),
});

export function makeHouseSpec(siteId, rootScene, centreM) {
  const dx = rootScene[0] - HOUSE_SPEC.root_scene[0];
  const dy = rootScene[1] - HOUSE_SPEC.root_scene[1];
  const pt = (a) => [a[0] + dx, a[1] + dy];
  const rect = (r) => ({ x0: r.x0 + dx, x1: r.x1 + dx, y0: r.y0 + dy, y1: r.y1 + dy });
  const openings = {};
  for (const [id, o] of Object.entries(HOUSE_SPEC.openings)) openings[id] = { ...o, scene: pt(o.scene) };
  const anchors = {};
  for (const [id, a] of Object.entries(HOUSE_SPEC.anchors)) anchors[id] = { ...a, x: a.x + dx, y: a.y + dy };
  return Object.freeze({
    siteId, centre_m: centreM || pt(HOUSE_SPEC.centre_m),
    origin_m: pt(HOUSE_SPEC.origin_m), size_m: HOUSE_SPEC.size_m,
    root_scene: rootScene, body: rect(HOUSE_SPEC.body), carport: rect(HOUSE_SPEC.carport),
    woodpile: rect(HOUSE_SPEC.woodpile), steps: rect(HOUSE_SPEC.steps),
    door_scene: pt(HOUSE_SPEC.door_scene), anchors: Object.freeze(anchors),
    openings: Object.freeze(openings),
  });
}
export const HOME_1205_HOUSE_SPEC = makeHouseSpec(HOME_1205_SITE_ID, [150, -683], [154, -683]);

export const OPENING_IDS = Object.freeze(['front_door', 'front_window_1', 'front_window_2']);

export const BARRICADE_TIER_NAMES = Object.freeze({
  0: 'Open', 1: 'Makeshift', 2: 'Mended', 3: 'Proper',
});

export const BARRICADE_TIER_HINTS = Object.freeze({
  0: 'No barricade',
  1: 'Makeshift (wood)',
  2: 'Mended (+scrap)',
  3: 'Proper (+parts)',
});

// GLB swap contract: a dropped-in models/base-house/base-house.glb must carry
// every one of these node names. useModelTemplate() rejects a template that
// drifts so the stand-in stays visible, and tests fail on the drift.
export const EXPECTED_GLB_NODE_NAMES = Object.freeze([
  'base-house', 'house_body', 'roof', 'front_door', 'front_window_1',
  'front_window_2', 'steps', 'carport', 'carport_post_1', 'carport_post_2',
  'carport_post_3', 'carport_post_4', 'woodpile', 'board_rack', 'chimney',
]);

// Raid pseudo-piece indices sit far above the 64 real base piece slots.
export const HOUSE_RAID_INDEX_BASE = 100000;

function openingRaidFootprint(id, houseSpec = HOUSE_SPEC) {
  const spec = houseSpec.openings[id];
  const hd = spec.width / 2;
  return {
    cx: houseSpec.body.x1 + 0.05, cy: spec.scene[1],
    w: 0.2, d: spec.width, hw: 0.1, hd,
    corners: [
      [houseSpec.body.x1 - 0.05, spec.scene[1] - hd],
      [houseSpec.body.x1 + 0.15, spec.scene[1] - hd],
      [houseSpec.body.x1 + 0.15, spec.scene[1] + hd],
      [houseSpec.body.x1 - 0.05, spec.scene[1] + hd],
    ],
  };
}

// Raid-facing view of the barricaded openings. They join the base pieces in
// night_raid/siege with stable indices, the same hp/tier fields and an east
// approach point outside the front wall. Open (tier 0) openings are not
// targets; the door leaf and windows stay authored geometry.
export function houseRaidPieces(house) {
  if (!house || typeof house.getOpenings !== 'function') return [];
  let openings = [];
  try { openings = house.getOpenings() || []; } catch (e) { return []; }
  const byId = new Map(openings.map((o) => [o && o.id, o]));
  const out = [];
  for (let i = 0; i < OPENING_IDS.length; i++) {
    const id = OPENING_IDS[i];
    const op = byId.get(id);
    const houseSpec = house.spec || HOUSE_SPEC;
    const spec = houseSpec.openings[id];
    if (!op || !spec || !(Number(op.tier) > 0) || !(Number(op.hp) > 0)) continue;
    const maxHp = Number(op.maxHp) > 0 ? Number(op.maxHp) : spec.hp[Math.min(3, Math.max(1, Math.round(Number(op.tier) || 1)))];
    out.push({
      index: HOUSE_RAID_INDEX_BASE + i,
      type: spec.kind === 'door' ? 'door' : 'window',
      label: spec.label,
      hp: Number(op.hp), maxHp,
      tier: Math.max(1, Math.min(3, Math.round(Number(op.tier) || 0))),
      cell: [0, 0], rot: 0,
      houseOpening: id,
      kind: spec.kind,
      footprint: openingRaidFootprint(id, houseSpec),
      approach: {
        x: houseSpec.body.x1 + 1.05,
        y: spec.scene[1],
        nx: 1, ny: 0,
      },
    });
  }
  return out;
}

// Static path obstacles for raiders: the house body walls (outer face padded by
// 0.1 m). Fence/gate pieces are added by the raid from live base pieces.
export function housePathObstacles(houseSpec = HOUSE_SPEC) {
  const b = houseSpec.body;
  return [{
    id: 'house_body', x0: b.x0 - 0.1, x1: b.x1 + 0.1,
    y0: b.y0 - 0.1, y1: b.y1 + 0.1,
  }];
}

// Starter-home furnishings: these pieces may sit on the interior 0.5 m grid or
// the marked porch spots. The wall inner faces are 0.1 m inside the body rect;
// the front-door aisle is 1.2 m wide and 2 m deep; every fixture needs a
// 0.8 m clear path. Stash, water collector, campfire and board rack snap to
// their marked spots inside the room or on the porch.
export const HOME_INTERIOR_TYPES = Object.freeze([
  'workbench', 'bedroll', 'stash', 'water_collector', 'campfire', 'board_rack',
]);
export const HOME_PORCH_TYPES = Object.freeze([
  'stash', 'water_collector', 'campfire', 'board_rack',
]);
export const HOME_INTERIOR_GRID_M = 0.5;
const HOME_INTERIOR_INSET_M = 0.1;
const HOME_AISLE_DEPTH_M = 2.0;
const HOME_AISLE_WIDTH_M = 1.2;
const HOME_PATH_WIDTH_M = 0.8;

export function homeInteriorBounds(houseSpec = HOUSE_SPEC) {
  const b = houseSpec.body;
  return {
    x0: b.x0 + HOME_INTERIOR_INSET_M, x1: b.x1 - HOME_INTERIOR_INSET_M,
    y0: b.y0 + HOME_INTERIOR_INSET_M, y1: b.y1 - HOME_INTERIOR_INSET_M,
  };
}

export function homeInteriorAisle(houseSpec = HOUSE_SPEC) {
  const inner = homeInteriorBounds(houseSpec);
  const [dx, dy] = houseSpec.door_scene;
  return {
    x0: Math.max(inner.x0, dx - HOME_AISLE_DEPTH_M),
    x1: inner.x1,
    y0: Math.max(inner.y0, dy - HOME_AISLE_WIDTH_M / 2),
    y1: Math.min(inner.y1, dy + HOME_AISLE_WIDTH_M / 2),
  };
}

// The porch is the 3 m front apron east of the house body. It is outside the
// wall collision, so only the new fixtures use this pool. The front steps stay
// clear and the 0.8 m path starts at the front-door landing.
export function homePorchBounds(houseSpec = HOUSE_SPEC) {
  const b = houseSpec.body;
  return { x0: b.x1, x1: b.x1 + 3.0, y0: b.y0, y1: b.y1 };
}

export function homeFixtureSpots(houseSpec = HOUSE_SPEC) {
  const b = houseSpec.body;
  return [
    { id: 'inside-stash', type: 'stash', zone: 'interior', x: b.x1 - 1.5, y: b.y1 - 1.5, label: 'Stash inside the home' },
    { id: 'inside-water', type: 'water_collector', zone: 'interior', x: b.x1 - 1.5, y: b.y0 + 1.5, label: 'Water collector inside the home' },
    { id: 'inside-campfire', type: 'campfire', zone: 'interior', x: b.x0 + 1.0, y: b.y0 + 1.5, label: 'Campfire inside the home' },
    { id: 'inside-board-rack', type: 'board_rack', zone: 'interior', x: b.x1 - 1.5, y: b.y1 - 2.5, label: 'Board rack inside the home' },
    { id: 'porch-campfire', type: 'campfire', zone: 'porch', x: b.x1 + 2.0, y: b.y1 - 1.0, label: 'Campfire on the porch' },
    { id: 'porch-board-rack', type: 'board_rack', zone: 'porch', x: b.x1 + 2.0, y: b.y1 - 2.5, label: 'Board rack on the porch' },
    { id: 'porch-stash', type: 'stash', zone: 'porch', x: b.x1 + 2.0, y: b.y0 + 2.5, label: 'Stash on the porch' },
    { id: 'porch-water', type: 'water_collector', zone: 'porch', x: b.x1 + 2.0, y: b.y0 + 1.0, label: 'Water collector on the porch' },
  ];
}

// Porch fixtures keep 0.1 m clear of the apron edge (same inset as the room).
export function homePorchFixtureBounds(houseSpec = HOUSE_SPEC) {
  const p = homePorchBounds(houseSpec);
  return {
    x0: p.x0 + HOME_INTERIOR_INSET_M, x1: p.x1 - HOME_INTERIOR_INSET_M,
    y0: p.y0 + HOME_INTERIOR_INSET_M, y1: p.y1 - HOME_INTERIOR_INSET_M,
  };
}

// The front door leaf hangs at the south jamb on the east face and swings out
// over the porch, so its sweep stays clear of every fixture.
export function homeDoorSwingRect(houseSpec = HOUSE_SPEC) {
  const b = houseSpec.body;
  const dy = houseSpec.door_scene[1];
  const door = houseSpec.openings && houseSpec.openings.front_door;
  const leaf = Math.max(1.2, Number(door && door.width) || 1.2);
  return { x0: b.x1, x1: b.x1 + leaf + 0.1, y0: dy - leaf / 2, y1: dy + leaf / 2 };
}

const HOME_PORCH_STEP_CLEAR_M = 0.1;

function homeRectDistance(x, y, r) {
  const dx = x < r.x0 ? r.x0 - x : x > r.x1 ? x - r.x1 : 0;
  const dy = y < r.y0 ? r.y0 - y : y > r.y1 ? y - r.y1 : 0;
  return Math.hypot(dx, dy);
}

function homePathOk(houseSpec, fixtureRects) {
  const inner = homeInteriorBounds(houseSpec);
  const aisle = homeInteriorAisle(houseSpec);
  const clear = HOME_PATH_WIDTH_M / 2;
  const x0 = inner.x0 + clear, x1 = inner.x1 - clear;
  const y0 = inner.y0 + clear, y1 = inner.y1 - clear;
  if (x0 > x1 || y0 > y1) return false;
  const cols = Math.floor((x1 - x0) / 0.25) + 1;
  const rows = Math.floor((y1 - y0) / 0.25) + 1;
  const blocked = new Uint8Array(cols * rows);
  for (let gy = 0; gy < rows; gy++) {
    for (let gx = 0; gx < cols; gx++) {
      const x = x0 + gx * 0.25, y = y0 + gy * 0.25;
      if (fixtureRects.some((r) => x > r.x0 - clear && x < r.x1 + clear
        && y > r.y0 - clear && y < r.y1 + clear)) blocked[gy * cols + gx] = 1;
    }
  }
  const queue = [];
  const seen = new Uint8Array(cols * rows);
  for (let gy = 0; gy < rows; gy++) {
    for (let gx = 0; gx < cols; gx++) {
      if (blocked[gy * cols + gx]) continue;
      const x = x0 + gx * 0.25, y = y0 + gy * 0.25;
      if (x < aisle.x0 || x > aisle.x1 || y < aisle.y0 || y > aisle.y1) continue;
      seen[gy * cols + gx] = 1;
      queue.push([gx, gy]);
    }
  }
  if (!queue.length) return false;
  for (let q = 0; q < queue.length; q++) {
    const [gx, gy] = queue[q];
    const next = [[gx + 1, gy], [gx - 1, gy], [gx, gy + 1], [gx, gy - 1]];
    for (const [nx, ny] of next) {
      if (nx < 0 || ny < 0 || nx >= cols || ny >= rows) continue;
      const k = ny * cols + nx;
      if (seen[k] || blocked[k]) continue;
      seen[k] = 1;
      queue.push([nx, ny]);
    }
  }
  for (const r of fixtureRects) {
    let reached = false;
    for (let gy = 0; gy < rows && !reached; gy++) {
      for (let gx = 0; gx < cols; gx++) {
        if (!seen[gy * cols + gx]) continue;
        const x = x0 + gx * 0.25, y = y0 + gy * 0.25;
        if (homeRectDistance(x, y, r) <= clear + 0.35) { reached = true; break; }
      }
    }
    if (!reached) return false;
  }
  return true;
}

function homePorchPathOk(houseSpec, fixtureRects) {
  const porch = homePorchBounds(houseSpec);
  const door = houseSpec.door_scene;
  const clear = HOME_PATH_WIDTH_M / 2;
  const x0 = porch.x0 + clear, x1 = porch.x1 - clear;
  const y0 = porch.y0 + clear, y1 = porch.y1 - clear;
  if (x0 > x1 || y0 > y1) return false;
  const start = {
    x0: houseSpec.body.x1 + 0.6, x1: houseSpec.body.x1 + 2.4,
    y0: door[1] - 0.6, y1: door[1] + 0.6,
  };
  const cols = Math.floor((x1 - x0) / 0.25) + 1;
  const rows = Math.floor((y1 - y0) / 0.25) + 1;
  const blocked = new Uint8Array(cols * rows);
  for (let gy = 0; gy < rows; gy++) {
    for (let gx = 0; gx < cols; gx++) {
      const x = x0 + gx * 0.25, y = y0 + gy * 0.25;
      if (fixtureRects.some((r) => x > r.x0 - clear && x < r.x1 + clear
        && y > r.y0 - clear && y < r.y1 + clear)) blocked[gy * cols + gx] = 1;
    }
  }
  const queue = [];
  const seen = new Uint8Array(cols * rows);
  for (let gy = 0; gy < rows; gy++) {
    for (let gx = 0; gx < cols; gx++) {
      if (blocked[gy * cols + gx]) continue;
      const x = x0 + gx * 0.25, y = y0 + gy * 0.25;
      if (x < start.x0 || x > start.x1 || y < start.y0 || y > start.y1) continue;
      seen[gy * cols + gx] = 1;
      queue.push([gx, gy]);
    }
  }
  if (!queue.length) return false;
  for (let q = 0; q < queue.length; q++) {
    const [gx, gy] = queue[q];
    const next = [[gx + 1, gy], [gx - 1, gy], [gx, gy + 1], [gx, gy - 1]];
    for (const [nx, ny] of next) {
      if (nx < 0 || ny < 0 || nx >= cols || ny >= rows) continue;
      const k = ny * cols + nx;
      if (seen[k] || blocked[k]) continue;
      seen[k] = 1;
      queue.push([nx, ny]);
    }
  }
  for (const r of fixtureRects) {
    let reached = false;
    for (let gy = 0; gy < rows && !reached; gy++) {
      for (let gx = 0; gx < cols; gx++) {
        if (!seen[gy * cols + gx]) continue;
        const x = x0 + gx * 0.25, y = y0 + gy * 0.25;
        if (homeRectDistance(x, y, r) <= clear + 0.35) { reached = true; break; }
      }
    }
    if (!reached) return false;
  }
  return true;
}

export function validateHomeInterior(type, fp, pieces = [], footprintOf = null,
  houseSpec = HOUSE_SPEC) {
  if (!HOME_INTERIOR_TYPES.includes(type)) {
    return { ok: false, reason: 'house', message: 'Inside the house — use a workbench, bedroll, stash, water collector, campfire or board rack' };
  }
  if (!fp) return { ok: false, reason: 'house', message: 'Inside the house needs a footprint' };
  const inner = homeInteriorBounds(houseSpec);
  const aisle = homeInteriorAisle(houseSpec);
  const r = rectFromFootprint(fp);
  if (r.x0 < inner.x0 - 1e-6 || r.x1 > inner.x1 + 1e-6
    || r.y0 < inner.y0 - 1e-6 || r.y1 > inner.y1 + 1e-6) {
    return { ok: false, reason: 'interior-wall', message: 'Too close to a wall — keep the fixture inside the room' };
  }
  if (rectOverlap(r, aisle)) {
    return { ok: false, reason: 'interior-aisle', message: 'Keep the 1.2 m front-door aisle clear' };
  }
  const rects = [r];
  if (footprintOf) {
    for (const p of pieces) {
      if (!p || !HOME_INTERIOR_TYPES.includes(p.type)) continue;
      const pfp = footprintOf(p.type, p.cell, p.rot ? 1 : 0);
      if (!pfp) continue;
      const pr = rectFromFootprint(pfp);
      if (pr.x1 <= inner.x0 || pr.x0 >= inner.x1
        || pr.y1 <= inner.y0 || pr.y0 >= inner.y1) continue;
      rects.push(pr);
    }
  }
  if (!homePathOk(houseSpec, rects)) {
    return { ok: false, reason: 'interior-path', message: 'Leave a clear 0.8 m path from the door to every fixture' };
  }
  return null;
}

export function validateHomePorch(type, fp, pieces = [], footprintOf = null,
  houseSpec = HOUSE_SPEC) {
  if (!HOME_PORCH_TYPES.includes(type)) {
    return { ok: false, reason: 'porch', message: 'The porch is for the stash, water collector, campfire and board rack' };
  }
  if (!fp) return { ok: false, reason: 'porch', message: 'On the porch needs a footprint' };
  const inner = homePorchFixtureBounds(houseSpec);
  const r = rectFromFootprint(fp);
  if (r.x0 < inner.x0 - 1e-6 || r.x1 > inner.x1 + 1e-6
    || r.y0 < inner.y0 - 1e-6 || r.y1 > inner.y1 + 1e-6) {
    return { ok: false, reason: 'porch-bounds', message: 'Keep porch fixtures on the front apron' };
  }
  const steps = houseSpec.steps;
  if (steps && rectOverlap(r, {
    x0: steps.x0 - HOME_PORCH_STEP_CLEAR_M, x1: steps.x1 + HOME_PORCH_STEP_CLEAR_M,
    y0: steps.y0 - HOME_PORCH_STEP_CLEAR_M, y1: steps.y1 + HOME_PORCH_STEP_CLEAR_M,
  })) {
    return { ok: false, reason: 'porch-steps', message: 'Keep the front steps clear' };
  }
  if (rectOverlap(r, homeDoorSwingRect(houseSpec))) {
    return { ok: false, reason: 'door-swing', message: 'Keep the front door swing clear' };
  }
  const porch = homePorchBounds(houseSpec);
  const rects = [r];
  if (footprintOf) {
    for (const p of pieces) {
      if (!p || !HOME_PORCH_TYPES.includes(p.type)) continue;
      const pfp = footprintOf(p.type, p.cell, p.rot ? 1 : 0);
      if (!pfp) continue;
      if (pfp.cx < porch.x0 || pfp.cx > porch.x1
        || pfp.cy < porch.y0 || pfp.cy > porch.y1) continue;
      rects.push(rectFromFootprint(pfp));
    }
  }
  if (!homePorchPathOk(houseSpec, rects)) {
    return { ok: false, reason: 'porch-path', message: 'Leave a clear 0.8 m path from the front door to every porch fixture' };
  }
  return null;
}

function finite(v) { return typeof v === 'number' && Number.isFinite(v); }
function clamp(v, a, b) { return Math.min(b, Math.max(a, v)); }

function rectOverlap(a, b) {
  const EPS = 1e-9;
  return a.x0 < b.x1 - EPS && a.x1 > b.x0 + EPS && a.y0 < b.y1 - EPS && a.y1 > b.y0 + EPS;
}

function rectFromFootprint(fp) {
  return { x0: fp.cx - fp.hw, x1: fp.cx + fp.hw, y0: fp.cy - fp.hd, y1: fp.cy + fp.hd };
}

function rectToPoly(r) {
  return [[r.x0, r.y0], [r.x1, r.y0], [r.x1, r.y1], [r.x0, r.y1]];
}

function rectToBB(r) {
  return { cx: (r.x0 + r.x1) / 2, cy: (r.y0 + r.y1) / 2, w: r.x1 - r.x0, d: r.y1 - r.y0 };
}

// Static collision rects: house walls (with a real door gap), carport posts,
// woodpile and the board rack. Steps are low and walkable, so no collider.
export function staticCollisionRects(houseSpec = HOUSE_SPEC) {
  const body = houseSpec.body;
  // Wall boxes are 0.2 m thick and sit centred on the body edge, so the
  // visible outer faces are 0.1 m outside body.x0/x1/y0/y1.
  const wx0 = body.x0 - 0.1, wx1 = body.x1 + 0.1;
  const wy0 = body.y0 - 0.1, wy1 = body.y1 + 0.1;
  const t = 0.2;
  const rects = [
    // west wall (x 2188.9..2189.1)
    { id: 'house_wall_west', kind: 'house', x0: wx0, x1: wx0 + t, y0: wy0, y1: wy1 },
    // north wall (y -2442.1..-2441.9)
    { id: 'house_wall_north', kind: 'house', x0: wx0, x1: wx1, y0: wy1 - t, y1: wy1 },
    // south wall (y -2450.1..-2449.9)
    { id: 'house_wall_south', kind: 'house', x0: wx0, x1: wx1, y0: wy0, y1: wy0 + t },
    // east wall, south of the door gap (door gap y -2446.6..-2445.4)
    { id: 'house_wall_east_s', kind: 'house', x0: wx1 - t, x1: wx1, y0: wy0, y1: houseSpec.door_scene[1] - 0.6 },
    // east wall, north of the door gap
    { id: 'house_wall_east_n', kind: 'house', x0: wx1 - t, x1: wx1, y0: houseSpec.door_scene[1] + 0.6, y1: wy1 },
    // carport posts, exact 0.22 m boxes (world 2189.09..2189.31 /
    // 2194.69..2194.91, y -2450.31..-2450.09 and -2453.91..-2453.69)
    { id: 'carport_post_1', kind: 'post', x0: body.x0 - 0.91, x1: body.x0 - 0.69, y0: body.y0 - 0.31, y1: body.y0 - 0.09 },
    { id: 'carport_post_2', kind: 'post', x0: body.x1 - 0.31, x1: body.x1 - 0.09, y0: body.y0 - 0.31, y1: body.y0 - 0.09 },
    { id: 'carport_post_3', kind: 'post', x0: body.x0 - 0.91, x1: body.x0 - 0.69, y0: body.y0 - 3.91, y1: body.y0 - 3.69 },
    { id: 'carport_post_4', kind: 'post', x0: body.x1 - 0.31, x1: body.x1 - 0.09, y0: body.y0 - 3.91, y1: body.y0 - 3.69 },
    // woodpile (tarp footprint) and board rack (bar footprint)
    { id: 'woodpile', kind: 'woodpile', ...houseSpec.woodpile },
    { id: 'board_rack', kind: 'rack', x0: houseSpec.anchors.board_rack.x - 0.54, x1: houseSpec.anchors.board_rack.x + 0.54, y0: houseSpec.anchors.board_rack.y - 0.1, y1: houseSpec.anchors.board_rack.y + 0.1 },
  ];
  return rects;
}

export function doorRect(houseSpec = HOUSE_SPEC) {
  const [dx, dy] = houseSpec.door_scene;
  return { id: 'front_door', kind: 'door', x0: dx - 0.1, x1: dx + 0.15, y0: dy - 0.66, y1: dy + 0.66 };
}

export function normalizeHouseState(raw, siteId = LEE_ST_SITE_ID) {
  const src = raw && typeof raw === 'object' ? raw : {};
  const srcOpen = src.openings && typeof src.openings === 'object' ? src.openings : {};
  const openings = {};
  for (const id of OPENING_IDS) {
    const spec = HOUSE_SPEC.openings[id];
    const o = srcOpen[id] && typeof srcOpen[id] === 'object' ? srcOpen[id] : {};
    const tier = clamp(Math.round(Number(o.tier) || 0), 0, 3);
    const maxHp = spec.hp[tier] || 0;
    const hp = tier > 0
      ? clamp(Number.isFinite(Number(o.hp)) ? Math.round(Number(o.hp)) : maxHp, 1, maxHp)
      : 0;
    openings[id] = { tier, hp, maxHp };
  }
  return {
    version: 1,
    siteId,
    doorOpen: src.doorOpen !== false,
    openings,
  };
}

export function createBaseHouseSite(opts = {}) {
  const THREE = opts.THREE;
  if (!THREE) throw new Error('createBaseHouseSite needs THREE');
  const scene = opts.scene || null;
  const groundAtRaw = typeof opts.groundHeight === 'function' ? opts.groundHeight : () => 0;
  const emitEvent = typeof opts.onEvent === 'function' ? opts.onEvent : null;
  const houseSpec = opts.spec || HOUSE_SPEC;
  const ROOT_X = houseSpec.root_scene[0];
  const ROOT_Y = houseSpec.root_scene[1];
  let state = normalizeHouseState(opts.state, houseSpec.siteId);
  let modelTemplate = opts.modelTemplate || null;
  let modelApplied = false;
  let modelNodeReport = null;
  let boardRackTemplate = (opts.boardRackTemplate && typeof opts.boardRackTemplate.clone === 'function') ? opts.boardRackTemplate : null;
  let boardRackApplied = false;
  const barricadeTemplates = new Map();
  if (opts.barricadeTemplates && typeof opts.barricadeTemplates === 'object') {
    for (const t of [1, 2, 3]) {
      const tpl = opts.barricadeTemplates[t];
      if (tpl && typeof tpl.clone === 'function') barricadeTemplates.set(t, tpl);
    }
  }
  const barricadeModels = {}; // opening id -> { tier: Group }

  function groundAt(x, y) {
    try {
      const z = groundAtRaw(x, y);
      return finite(z) ? z : 0;
    } catch (e) { return 0; }
  }
  function emit(type, payload) {
    if (!emitEvent) return;
    try { emitEvent(type, payload || {}); } catch (e) { /* listener errors never break the house */ }
  }

  // ------------------------------------------------------------ materials --
  const mat = {
    siding: new THREE.MeshLambertMaterial({ color: 0xd8cfb3 }),
    sidingShade: new THREE.MeshLambertMaterial({ color: 0xc4b99c }),
    trim: new THREE.MeshLambertMaterial({ color: 0xf1ead8 }),
    roof: new THREE.MeshLambertMaterial({ color: 0x5c5147 }),
    roofDark: new THREE.MeshLambertMaterial({ color: 0x463d35 }),
    concrete: new THREE.MeshLambertMaterial({ color: 0x9d988d }),
    foundation: new THREE.MeshLambertMaterial({ color: 0x716b60 }),
    interior: new THREE.MeshLambertMaterial({ color: 0xb7ac92 }),
    door: new THREE.MeshLambertMaterial({ color: 0x6f4a2f }),
    doorDark: new THREE.MeshLambertMaterial({ color: 0x55371f }),
    glass: new THREE.MeshLambertMaterial({ color: 0x2d4050 }),
    wood: new THREE.MeshLambertMaterial({ color: 0x8a5a33 }),
    woodDark: new THREE.MeshLambertMaterial({ color: 0x5e3b20 }),
    tarp: new THREE.MeshLambertMaterial({ color: 0x4f6b78 }),
    metal: new THREE.MeshLambertMaterial({ color: 0x8b939c }),
    metalDark: new THREE.MeshLambertMaterial({ color: 0x5a6168 }),
    gable: new THREE.MeshLambertMaterial({ color: 0xd8cfb3, side: THREE.DoubleSide }),
    lamp: new THREE.MeshLambertMaterial({ color: 0xffd88a, emissive: 0x5a3b10, emissiveIntensity: 0.6 }),
  };

  function box(parent, material, sx, sy, sz, x, y, z, name) {
    const m = new THREE.Mesh(new THREE.BoxGeometry(sx, sy, sz), material);
    m.position.set(x, y, z);
    m.castShadow = true;
    m.receiveShadow = true;
    if (name) m.name = name;
    parent.add(m);
    return m;
  }
  function markShared(o) {
    if (!o) return;
    if (o.userData) o.userData.rswSharedGeometry = true;
    if (o.children) for (const c of o.children) markShared(c);
  }
  function cleanGroup(g) {
    while (g.children.length) {
      const c = g.children[0];
      g.remove(c);
      c.traverse((o) => {
        if (o.isMesh && o.geometry && !(o.userData && o.userData.rswSharedGeometry)) {
          try { o.geometry.dispose(); } catch (e) {}
        }
      });
    }
  }

  // ---------------------------------------------------------------- root ----
  const root = new THREE.Group();
  root.name = 'base-house';
  root.userData.rswBaseHouse = true;
  root.userData.siteId = houseSpec.siteId;
  if (scene) scene.add(root);

  const standIn = new THREE.Group();
  standIn.name = 'base-house-stand-in';
  root.add(standIn);

  const visualRoot = new THREE.Group();
  visualRoot.name = 'base-house-model';
  visualRoot.visible = false;
  root.add(visualRoot);

  const overlayRoot = new THREE.Group();
  overlayRoot.name = 'base-house-overlays';
  root.add(overlayRoot);

  let houseGround = groundAt(ROOT_X, ROOT_Y);
  let detailRoot = standIn;
  let doorGroup = null;
  let doorLeaf = null;
  // Swinging leaf of the swapped-in GLB: either its front_door group (split
  // asset) or a pivot holding leaf triangles extracted from the merged
  // Paint/ink meshes (current asset). Null until a model is applied.
  let modelDoorPivot = null;
  let modelDoorExtractedTris = 0;
  // Leaf swing animation: applyStateToVisuals sets the target, tickDoor()
  // steps both pivots toward it. Snap on load/swap/barricade so only a
  // player toggle animates.
  let doorTargetRad = 0;
  const barricadeGroups = {};
  const postMeshes = [];
  let stepsGroup = null;
  let woodpileGroup = null;
  let rackGroup = null;

  function buildStandIn() {
    cleanGroup(standIn);
    postMeshes.length = 0;
    barricadeGroups && Object.keys(barricadeGroups).forEach((k) => delete barricadeGroups[k]);
    doorGroup = null;
    doorLeaf = null;

    // Foundation skirt plugs terrain gaps on the slope; floor follows terrain.
    box(standIn, mat.foundation, 6.2, 0.9, 8.2, 0, -0.48, 0, 'house_foundation');

    // Interior floor: four corners on the real terrain, +0.04 m.
    {
      const pts = [];
      for (const [lx, lz] of [[-2.85, -3.85], [2.85, -3.85], [2.85, 3.85], [-2.85, 3.85]]) {
        const wx = ROOT_X + lx, wy = ROOT_Y - lz;
        pts.push([lx, groundAt(wx, wy) - houseGround + 0.04, lz]);
      }
      const g = new THREE.BufferGeometry();
      g.setAttribute('position', new THREE.Float32BufferAttribute([
        ...pts[0], ...pts[1], ...pts[2],
        ...pts[0], ...pts[2], ...pts[3],
      ], 3));
      g.computeVertexNormals();
      const floor = new THREE.Mesh(g, mat.interior);
      floor.name = 'house_floor';
      floor.receiveShadow = true;
      standIn.add(floor);
    }

    const body = new THREE.Group();
    body.name = 'house_body';
    standIn.add(body);

    const H = 2.7;
    // West, north and south walls.
    box(body, mat.siding, 0.2, H, 8.0, -3.0, H / 2, 0, 'house_wall_west');
    box(body, mat.siding, 6.0, H, 0.2, 0, H / 2, -4.0, 'house_wall_north');
    box(body, mat.siding, 6.0, H, 0.2, 0, H / 2, 4.0, 'house_wall_south');
    // East (front) wall around the door and two windows.
    const wallX = 3.0, T = 0.2;
    const addEast = (z0, z1, y0, y1, name) => {
      const w = z1 - z0, h = y1 - y0;
      if (w <= 0.001 || h <= 0.001) return;
      box(body, mat.siding, T, h, w, wallX, (y0 + y1) / 2, (z0 + z1) / 2, name);
    };
    // z runs north (-4) to south (+4). Door: -0.6..0.6, y 0..2.1.
    // Windows: [-2.8,-1.6] and [1.6,2.8], y 0.95..2.05.
    addEast(-4.0, -2.8, 0, H, 'house_front_wall_n');
    addEast(-2.8, -1.6, 0, 0.95, 'house_front_wall_win2_low');
    addEast(-2.8, -1.6, 2.05, H, 'house_front_wall_win2_high');
    addEast(-1.6, -0.6, 0, H, 'house_front_wall_mid_n');
    addEast(-0.6, 0.6, 2.1, H, 'house_front_wall_door_high');
    addEast(0.6, 1.6, 0, H, 'house_front_wall_mid_s');
    addEast(1.6, 2.8, 0, 0.95, 'house_front_wall_win1_low');
    addEast(1.6, 2.8, 2.05, H, 'house_front_wall_win1_high');
    addEast(2.8, 4.0, 0, H, 'house_front_wall_s');

    // Corner and top trim strips (cheap, reads as siding trim).
    for (const [x, z] of [[-3.06, -4.06], [3.06, -4.06], [-3.06, 4.06], [3.06, 4.06]]) {
      box(body, mat.trim, 0.16, H + 0.06, 0.16, x, H / 2, z, 'house_trim_corner');
    }
    box(body, mat.trim, 6.16, 0.12, 0.12, 0, H - 0.06, -4.06, 'house_trim_top_n');
    box(body, mat.trim, 6.16, 0.12, 0.12, 0, H - 0.06, 4.06, 'house_trim_top_s');

    // Gable ends (ridge runs east-west, so the triangles face east/west).
    for (const sx of [-3.02, 3.02]) {
      const g = new THREE.BufferGeometry();
      g.setAttribute('position', new THREE.Float32BufferAttribute([
        sx, H, -4.0, sx, H, 4.0, sx, 4.2, 0,
      ], 3));
      g.computeVertexNormals();
      const tri = new THREE.Mesh(g, mat.gable);
      tri.name = 'house_gable';
      tri.castShadow = true;
      tri.receiveShadow = true;
      body.add(tri);
    }

    // Shingle gable roof: two sloped slabs plus a ridge cap.
    const roof = new THREE.Group();
    roof.name = 'roof';
    body.add(roof);
    const slopeAngle = Math.atan2(1.4, 4.5);
    const slopeLen = Math.hypot(4.5, 1.4) + 0.22;
    const roofS = box(roof, mat.roof, 6.9, 0.16, slopeLen, 0, 3.5, 2.25, 'roof_south');
    roofS.rotation.x = slopeAngle;
    const roofN = box(roof, mat.roof, 6.9, 0.16, slopeLen, 0, 3.5, -2.25, 'roof_north');
    roofN.rotation.x = -slopeAngle;
    box(roof, mat.roofDark, 6.95, 0.12, 0.24, 0, 4.22, 0, 'roof_ridge');
    // Stovepipe / chimney for smoke.
    const pipe = new THREE.Mesh(new THREE.CylinderGeometry(0.11, 0.11, 1.1, 8), mat.metalDark);
    pipe.name = 'chimney';
    pipe.position.set(-1.4, 4.5, -1.5);
    pipe.castShadow = true;
    roof.add(pipe);
    box(roof, mat.metalDark, 0.38, 0.08, 0.38, -1.4, 5.07, -1.5, 'chimney_cap');

    // Front door frame, hinged leaf and a small porch lamp.
    const doorFrame = new THREE.Group();
    doorFrame.name = 'front_door_frame';
    body.add(doorFrame);
    box(doorFrame, mat.trim, 0.14, 2.18, 0.14, 3.08, 1.09, 0.66, 'front_door_frame_s');
    box(doorFrame, mat.trim, 0.14, 2.18, 0.14, 3.08, 1.09, -0.66, 'front_door_frame_n');
    box(doorFrame, mat.trim, 0.14, 0.14, 1.46, 3.08, 2.18, 0, 'front_door_frame_top');
    box(body, mat.lamp, 0.12, 0.16, 0.18, 3.16, 2.35, 0.88, 'front_door_lamp');

    doorGroup = new THREE.Group();
    doorGroup.name = 'front_door';
    doorGroup.position.set(3.1, 0, 0.58);
    body.add(doorGroup);
    doorLeaf = box(doorGroup, mat.door, 0.07, 2.0, 1.08, 0, 1.0, -0.54, 'front_door_leaf');
    box(doorGroup, mat.doorDark, 0.09, 0.1, 0.86, 0.01, 0.55, -0.54, 'front_door_panel_1');
    box(doorGroup, mat.doorDark, 0.09, 0.1, 0.86, 0.01, 1.42, -0.54, 'front_door_panel_2');
    box(doorGroup, mat.metal, 0.1, 0.12, 0.12, 0.06, 1.02, -0.92, 'front_door_handle');

    // Front windows: trim, glass and one static X-board on window 2.
    for (const id of ['front_window_1', 'front_window_2']) {
      const spec = houseSpec.openings[id];
      const z = spec.local[2];
      const y = spec.local[1];
      const wg = new THREE.Group();
      wg.name = id;
      body.add(wg);
      box(wg, mat.trim, 0.12, 1.26, 0.12, 3.06, y, z + 0.66, id + '_frame_s');
      box(wg, mat.trim, 0.12, 1.26, 0.12, 3.06, y, z - 0.66, id + '_frame_n');
      box(wg, mat.trim, 0.12, 0.12, 1.44, 3.06, y + 0.62, z, id + '_frame_top');
      box(wg, mat.trim, 0.12, 0.12, 1.44, 3.06, y - 0.62, z, id + '_frame_sill');
      box(wg, mat.glass, 0.06, 1.0, 1.1, 3.03, y, z, id + '_glass');
      box(wg, mat.trim, 0.07, 0.06, 1.1, 3.07, y, z, id + '_mullion_h');
      box(wg, mat.trim, 0.07, 1.0, 0.06, 3.07, y, z, id + '_mullion_v');
      if (id === 'front_window_2') {
        const b1 = box(wg, mat.wood, 0.08, 0.14, 1.7, 3.13, y, z, id + '_xboard_1');
        b1.rotation.x = 0.78;
        const b2 = box(wg, mat.wood, 0.08, 0.14, 1.7, 3.14, y, z, id + '_xboard_2');
        b2.rotation.x = -0.78;
      }
    }

    // Concrete steps, seated on their own ground.
    const stepsGround = groundAt(ROOT_X + 3.6, ROOT_Y);
    stepsGroup = new THREE.Group();
    stepsGroup.name = 'steps';
    stepsGroup.position.y = stepsGround - houseGround;
    body.add(stepsGroup);
    box(stepsGroup, mat.concrete, 0.7, 0.18, 1.5, 3.32, 0.18, 0, 'steps_upper');
    box(stepsGroup, mat.concrete, 0.7, 0.18, 1.7, 3.95, 0.09, 0, 'steps_lower');

    // Side carport on the south side: roof + four posts seated on real ground.
    const carport = new THREE.Group();
    carport.name = 'carport';
    body.add(carport);
    box(carport, mat.roof, 6.5, 0.14, 4.35, 0, 2.48, 6.0, 'carport_roof');
    box(carport, mat.trim, 6.6, 0.12, 0.14, 0, 2.38, 4.08, 'carport_beam_house');
    box(carport, mat.trim, 6.6, 0.12, 0.14, 0, 2.38, 7.92, 'carport_beam_outer');
    const postDefs = [
      [-2.8, 4.2], [2.8, 4.2], [-2.8, 7.8], [2.8, 7.8],
    ];
    postDefs.forEach(([lx, lz], i) => {
      const wx = ROOT_X + lx, wy = ROOT_Y - lz;
      const baseLocal = groundAt(wx, wy) - houseGround;
      const topLocal = 2.42;
      const h = Math.max(0.5, topLocal - baseLocal);
      const post = box(body, mat.woodDark, 0.22, h, 0.22, lx, baseLocal + h / 2, lz, 'carport_post_' + (i + 1));
      postMeshes.push(post);
    });

    // Woodpile in the north-west corner, with a tarp.
    const woodGround = groundAt(ROOT_X - 2.25, ROOT_Y + 4.75);
    woodpileGroup = new THREE.Group();
    woodpileGroup.name = 'woodpile';
    woodpileGroup.position.set(-2.25, woodGround - houseGround, -4.75);
    body.add(woodpileGroup);
    for (let row = 0; row < 3; row++) {
      for (let col = 0; col < 2; col++) {
        box(woodpileGroup, row % 2 ? mat.woodDark : mat.wood, 1.28, 0.28, 0.46,
          0, 0.15 + row * 0.3, -0.38 + col * 0.76, 'woodpile_log');
      }
    }
    const tarp = box(woodpileGroup, mat.tarp, 1.5, 0.12, 1.58, 0, 1.05, 0, 'woodpile_tarp');
    tarp.rotation.y = 0.05;
    box(woodpileGroup, mat.woodDark, 0.1, 0.9, 0.1, -0.66, 0.45, -0.7, 'woodpile_post');

    // Board rack under the carport.
    const rackGround = groundAt(ROOT_X - 2, ROOT_Y - 6.5);
    rackGroup = new THREE.Group();
    rackGroup.name = 'board_rack';
    rackGroup.position.set(-2.0, rackGround - houseGround, 6.5);
    body.add(rackGroup);
    box(rackGroup, mat.woodDark, 0.12, 1.2, 0.12, -0.45, 0.6, 0, 'board_rack_post_1');
    box(rackGroup, mat.woodDark, 0.12, 1.2, 0.12, 0.45, 0.6, 0, 'board_rack_post_2');
    box(rackGroup, mat.wood, 1.08, 0.1, 0.16, 0, 1.12, 0, 'board_rack_bar');
    const board = box(rackGroup, mat.wood, 0.22, 1.05, 0.05, 0.1, 0.55, 0.04, 'board_rack_board');
    board.rotation.z = -0.12;

    if (boardRackTemplate) applyBoardRackModel();
    detailRoot = standIn;
  }

  // New board-rack GLB (models/base-board-rack) replaces the stand-in rack
  // inside the same `board_rack` group; colliders and anchors do not change.
  function applyBoardRackModel() {
    if (!rackGroup || !boardRackTemplate || typeof boardRackTemplate.clone !== 'function') return false;
    cleanGroup(rackGroup);
    const clone = boardRackTemplate.clone(true);
    markShared(clone);
    clone.traverse((o) => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } });
    const box3 = new THREE.Box3().setFromObject(clone);
    const centre = new THREE.Vector3();
    box3.getCenter(centre);
    clone.position.x -= centre.x;
    clone.position.z -= centre.z;
    clone.position.y -= box3.min.y;
    rackGroup.add(clone);
    boardRackApplied = true;
    return true;
  }

  // Barricade overlays: 3 tiers per opening (Makeshift, Mended, Proper).
  function buildBarricades() {
    cleanGroup(overlayRoot);
    Object.keys(barricadeGroups).forEach((k) => delete barricadeGroups[k]);
    for (const id of OPENING_IDS) {
      const spec = houseSpec.openings[id];
      const [x, y, z] = spec.local;
      const group = new THREE.Group();
      group.name = 'barricade_' + id;
      group.visible = false;
      const tiers = [];
      const w = spec.width + 0.04, h = spec.height;
      // Tier 1: Makeshift — three rough horizontal boards.
      const g1 = new THREE.Group();
      for (let i = -1; i <= 1; i++) {
        box(g1, mat.wood, 0.09, 0.2, w * 0.96, x + 0.11, y + i * h * 0.29, z, id + '_t1_plank');
      }
      group.add(g1);
      tiers.push(g1);
      // Tier 2: Mended — metal straps across the boards.
      const g2 = new THREE.Group();
      for (const dz of [-w * 0.28, w * 0.28]) {
        box(g2, mat.metal, 0.06, h * 0.9, 0.13, x + 0.17, y, z + dz, id + '_t2_strap');
      }
      group.add(g2);
      tiers.push(g2);
      // Tier 3: Proper — sheet metal panel and corner bolts.
      const g3 = new THREE.Group();
      box(g3, mat.metalDark, 0.05, h * 0.82, w * 0.82, x + 0.2, y, z, id + '_t3_sheet');
      for (const dy of [-h * 0.34, h * 0.34]) {
        for (const dz of [-w * 0.34, w * 0.34]) {
          box(g3, mat.metal, 0.08, 0.09, 0.09, x + 0.23, y + dy, z + dz, id + '_t3_bolt');
        }
      }
      group.add(g3);
      tiers.push(g3);
      overlayRoot.add(group);
      barricadeGroups[id] = { group, tiers };
    }
  }

  // New barricade tier GLBs (models/base-barricade, -t2, -t3). Each opening
  // gets one fitted panel per loaded tier, rotated to face the street (+X)
  // and scaled to the opening width. Without templates the stand-in tiers stay.
  function applyBarricadeModels() {
    for (const id of OPENING_IDS) {
      const bg = barricadeGroups[id];
      if (!bg) continue;
      const prev = barricadeModels[id] || {};
      for (const t of [1, 2, 3]) if (prev[t]) bg.group.remove(prev[t]);
      const byTier = {};
      if (barricadeTemplates.size) {
        const spec = houseSpec.openings[id];
        const [lx, ly, lz] = spec.local;
        const targetDepth = 0.25;
        for (const [tier, tpl] of barricadeTemplates.entries()) {
          const clone = tpl.clone(true);
          markShared(clone);
          clone.traverse((o) => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } });
          const bb = new THREE.Box3().setFromObject(clone);
          const size = new THREE.Vector3();
          bb.getSize(size);
          const centre = new THREE.Vector3();
          bb.getCenter(centre);
          clone.position.set(-centre.x, -bb.min.y, -centre.z);
          const wrap = new THREE.Group();
          wrap.name = 'barricade_model_' + id + '_t' + tier;
          wrap.add(clone);
          wrap.rotation.y = -Math.PI / 2; // front -Z faces east (+X)
          wrap.scale.set(spec.width / Math.max(0.001, size.x), 1, targetDepth / Math.max(0.001, size.z));
          wrap.position.set(lx + 0.1 + targetDepth / 2, Math.max(0.02, ly - size.y / 2), lz);
          wrap.visible = false;
          bg.group.add(wrap);
          byTier[tier] = wrap;
        }
      }
      barricadeModels[id] = byTier;
    }
  }

  function buildAll() {
    buildStandIn();
    buildBarricades();
    applyBarricadeModels();
    applyStateToVisuals(true);
  }

  function applyStateToVisuals(snap = false) {
    for (const id of OPENING_IDS) {
      const o = state.openings[id];
      const bg = barricadeGroups[id];
      if (bg) {
        bg.group.visible = o.tier > 0;
        const models = barricadeModels[id] || {};
        let showTier = 0;
        for (let t = 1; t <= 3; t++) {
          if (t <= o.tier && models[t]) showTier = t;
        }
        if (showTier > 0) {
          for (let i = 0; i < 3; i++) bg.tiers[i].visible = false;
          for (let t = 1; t <= 3; t++) if (models[t]) models[t].visible = (t === showTier);
        } else {
          for (let i = 0; i < 3; i++) bg.tiers[i].visible = o.tier >= i + 1;
          for (let t = 1; t <= 3; t++) if (models[t]) models[t].visible = false;
        }
      }
    }
    const door = state.openings.front_door;
    const doorBlocked = door.tier > 0 || !state.doorOpen;
    doorTargetRad = doorBlocked ? 0 : -1.15;
    // The GLB leaf follows the same state as the stand-in leaf and the
    // collider: barricaded/closed across the gap, open swung clear of it.
    if (snap) {
      if (doorGroup) doorGroup.rotation.y = doorTargetRad;
      if (modelDoorPivot) modelDoorPivot.rotation.y = doorTargetRad;
    }
  }

  // ------------------------------------------------------------ collision --
  function getColliders() {
    const out = staticCollisionRects(houseSpec).map((r) => ({
      id: r.id, kind: r.kind, rect: rectToBB(r), pts: rectToPoly(r),
    }));
    const door = state.openings.front_door;
    if (door.tier > 0 || !state.doorOpen) {
      const r = doorRect(houseSpec);
      out.push({ id: r.id, kind: r.kind, rect: rectToBB(r), pts: rectToPoly(r) });
    }
    return out;
  }

  // -------------------------------------------------------- base validation --
  function validatePlacement(type, _cell, _rot, ctx) {
    if (!ctx || typeof ctx.footprint !== 'function') return null;
    if (ctx.site && ctx.site.id && ctx.site.id !== houseSpec.siteId) return null;
    const fp = ctx.footprint(type, _cell, _rot ? 1 : 0);
    if (!fp) return null;
    const r = rectFromFootprint(fp);
    const bodyClear = {
      x0: houseSpec.body.x0 - 0.12, x1: houseSpec.body.x1 + 0.12,
      y0: houseSpec.body.y0 - 0.12, y1: houseSpec.body.y1 + 0.12,
    };
    if (rectOverlap(r, bodyClear)) {
      return validateHomeInterior(type, fp, ctx.pieces || [], ctx.footprint, houseSpec);
    }
    if (rectOverlap(r, homePorchBounds(houseSpec))) {
      return validateHomePorch(type, fp, ctx.pieces || [], ctx.footprint, houseSpec);
    }
    if (rectOverlap(r, houseSpec.woodpile)) {
      return { ok: false, reason: 'woodpile', message: 'The woodpile corner is full' };
    }
    if (rectOverlap(r, houseSpec.carport)) {
      if (type === 'workbench' || type === 'board_rack') return null;
      return { ok: false, reason: 'carport', message: 'Carport is for the workbench and board rack' };
    }
    return null;
  }

  function snapAnchor(type, x, y) {
    // Stash, water collector, campfire and board rack snap to their marked
    // interior or porch spots whenever the aim is in the home or its apron.
    if (HOME_PORCH_TYPES.includes(type)) {
      const inner = homeInteriorBounds(houseSpec);
      const porch = homePorchBounds(houseSpec);
      const inInnerAim = x >= inner.x0 - 0.45 && x <= inner.x1 + 0.45
        && y >= inner.y0 - 0.45 && y <= inner.y1 + 0.45;
      const inPorchAim = x >= porch.x0 - 0.45 && x <= porch.x1 + 0.45
        && y >= porch.y0 - 0.45 && y <= porch.y1 + 0.45;
      if (inInnerAim || inPorchAim) {
        const zone = inInnerAim ? 'interior' : 'porch';
        let best = null, bestD = Infinity;
        for (const spot of homeFixtureSpots(houseSpec)) {
          if (spot.type !== type || spot.zone !== zone) continue;
          const d = Math.hypot(x - spot.x, y - spot.y);
          if (d < bestD) { bestD = d; best = spot; }
        }
        if (best) return { x: best.x, y: best.y, anchor: best.label };
      }
    }
    if (HOME_INTERIOR_TYPES.includes(type)) {
      const inner = homeInteriorBounds(houseSpec);
      if (x >= inner.x0 - 0.45 && x <= inner.x1 + 0.45
        && y >= inner.y0 - 0.45 && y <= inner.y1 + 0.45) {
        const ox = houseSpec.origin_m ? houseSpec.origin_m[0] : houseSpec.body.x0 - 1;
        const oy = houseSpec.origin_m ? houseSpec.origin_m[1] : houseSpec.body.y0 - 1;
        const snap = (v, o) => o + Math.round((v - o) / HOME_INTERIOR_GRID_M) * HOME_INTERIOR_GRID_M;
        return { x: snap(x, ox), y: snap(y, oy), anchor: 'Inside the home' };
      }
    }
    for (const a of Object.values(houseSpec.anchors)) {
      if (!a.types.includes(type)) continue;
      if (Math.hypot(x - a.x, y - a.y) <= 3.6) return { x: a.x, y: a.y, anchor: a.label };
    }
    return null;
  }

  // -------------------------------------------------------------- actions ----
  function opening(id) { return state.openings[id] || null; }
  function costFor(id) {
    const o = opening(id);
    const spec = houseSpec.openings[id];
    if (!o || !spec || o.tier >= 3) return null;
    return { ...(spec.cost[o.tier + 1] || {}) };
  }
  function repairCost(id) {
    const o = opening(id);
    const spec = houseSpec.openings[id];
    if (!o || !spec || o.tier <= 0 || o.hp >= o.maxHp) return {};
    const missing = Math.max(0, 1 - o.hp / Math.max(1, o.maxHp));
    const paid = spec.cost[o.tier] || {};
    const out = {};
    for (const [k, v] of Object.entries(paid)) {
      const n = Math.ceil(v * missing * 0.5);
      if (n > 0) out[k] = n;
    }
    if (!Object.keys(out).length) out.wood = 1;
    return out;
  }
  function barricade(id) {
    const o = opening(id);
    const spec = houseSpec.openings[id];
    if (!o || !spec) return { ok: false, reason: 'unknown-opening', message: 'Unknown opening' };
    if (o.tier >= 3) return { ok: false, reason: 'max-tier', message: spec.label + ' is already Proper' };
    o.tier += 1;
    o.maxHp = spec.hp[o.tier];
    o.hp = o.maxHp;
    if (id === 'front_door') state.doorOpen = false;
    applyStateToVisuals(true);
    emit('house:barricaded', { id, tier: o.tier, hp: o.hp, maxHp: o.maxHp, name: BARRICADE_TIER_NAMES[o.tier] });
    return { ok: true, id, tier: o.tier, hp: o.hp, maxHp: o.maxHp, name: BARRICADE_TIER_NAMES[o.tier] };
  }
  function repair(id) {
    const o = opening(id);
    if (!o || o.tier <= 0) return { ok: false, reason: 'open', message: 'Barricade it first' };
    if (o.hp >= o.maxHp) return { ok: false, reason: 'full-hp', message: 'Already undamaged' };
    o.hp = o.maxHp;
    applyStateToVisuals();
    emit('house:repaired', { id, hp: o.hp, maxHp: o.maxHp });
    return { ok: true, id, hp: o.hp, maxHp: o.maxHp };
  }
  function damage(id, amount) {
    const o = opening(id);
    const spec = houseSpec.openings[id];
    if (!o || !spec || o.tier <= 0) return { ok: false, reason: 'open' };
    const amt = Math.max(0, Math.round(Number(amount) || 0));
    if (!amt) return { ok: true, applied: 0, hp: o.hp, destroyed: false };
    const before = o.hp;
    o.hp = Math.max(0, o.hp - amt);
    const destroyed = o.hp <= 0;
    if (destroyed) {
      o.tier = 0;
      o.hp = 0;
      o.maxHp = 0;
      if (id === 'front_door') state.doorOpen = false; // door leaf stays closed after the boards break
    }
    applyStateToVisuals(true);
    emit(destroyed ? 'house:breached' : 'house:damaged', {
      id, label: spec.label, amount: before - o.hp, hp: o.hp, maxHp: o.maxHp,
      destroyed, tier: o.tier,
    });
    return { ok: true, applied: before - o.hp, hp: o.hp, maxHp: o.maxHp, destroyed, tier: o.tier };
  }
  function setDoorOpen(open) {
    const door = state.openings.front_door;
    if (door.tier > 0) return { ok: false, reason: 'barricaded', message: 'Remove the barricade first' };
    state.doorOpen = !!open;
    applyStateToVisuals();
    emit('house:door', { open: state.doorOpen });
    return { ok: true, open: state.doorOpen };
  }
  function weatherWear(frac = 0.03) {
    let changed = false;
    for (const id of OPENING_IDS) {
      const o = state.openings[id];
      if (o.tier <= 0) continue;
      const loss = Math.max(1, Math.round(o.maxHp * frac));
      const next = Math.max(1, o.hp - loss);
      if (next !== o.hp) { o.hp = next; changed = true; }
    }
    if (changed) applyStateToVisuals();
    return changed;
  }
  function raidTarget() {
    // Only barricades are raid targets; an unbarricaded door is a door, not HP.
    for (const id of OPENING_IDS) {
      const o = state.openings[id];
      if (o.tier > 0) return { id, kind: houseSpec.openings[id].kind, tier: o.tier, hp: o.hp, maxHp: o.maxHp };
    }
    return null;
  }
  function comfort() {
    let n = 0;
    if (state.openings.front_door.tier > 0) n += 2;
    if (state.openings.front_window_1.tier > 0) n += 1;
    if (state.openings.front_window_2.tier > 0) n += 1;
    if (!state.doorOpen) n += 1;
    return n;
  }

  // -------------------------------------------------------------- UI info ----
  function getUIInfo() {
    const openings = OPENING_IDS.map((id) => {
      const spec = houseSpec.openings[id];
      const o = state.openings[id];
      return {
        id, label: spec.label, kind: spec.kind,
        tier: o.tier, tierName: BARRICADE_TIER_NAMES[o.tier], tierHint: BARRICADE_TIER_HINTS[o.tier],
        hp: o.hp, maxHp: o.maxHp,
        nextCost: costFor(id), repairCost: repairCost(id),
        nextTierName: o.tier < 3 ? BARRICADE_TIER_NAMES[o.tier + 1] : '',
        nextTierHint: o.tier < 3 ? BARRICADE_TIER_HINTS[o.tier + 1] : '',
        openable: id === 'front_door' && o.tier === 0,
        open: id === 'front_door' ? !!state.doorOpen : false,
      };
    });
    return { active: true, siteId: houseSpec.siteId, openings, anchors: houseSpec.anchors };
  }

  // --------------------------------------------------------------- seating ---
  function reseat() {
    const nextGround = groundAt(ROOT_X, ROOT_Y);
    houseGround = nextGround;
    root.position.set(ROOT_X, houseGround, -ROOT_Y);

    // Rebuild the terrain-following floor and component seats.
    const floor = standIn.getObjectByName('house_floor');
    if (floor && floor.geometry) {
      const arr = [];
      for (const [lx, lz] of [[-2.85, -3.85], [2.85, -3.85], [2.85, 3.85], [-2.85, 3.85]]) {
        const wx = ROOT_X + lx, wy = ROOT_Y - lz;
        arr.push(lx, groundAt(wx, wy) - houseGround + 0.04, lz);
      }
      const pos = floor.geometry.attributes.position;
      if (pos && pos.count === 6) {
        const vals = [
          arr[0], arr[1], arr[2], arr[3], arr[4], arr[5], arr[6], arr[7], arr[8],
          arr[0], arr[1], arr[2], arr[6], arr[7], arr[8], arr[9], arr[10], arr[11],
        ];
        pos.array.set(vals);
        pos.needsUpdate = true;
        floor.geometry.computeVertexNormals();
      }
    }
    if (stepsGroup) stepsGroup.position.y = groundAt(ROOT_X + 3.6, ROOT_Y) - houseGround;
    if (woodpileGroup) woodpileGroup.position.y = groundAt(ROOT_X - 2.25, ROOT_Y + 4.75) - houseGround;
    if (rackGroup) rackGroup.position.y = groundAt(ROOT_X - 2, ROOT_Y - 6.5) - houseGround;
    for (let i = 0; i < postMeshes.length; i++) {
      const def = [[-2.8, 4.2], [2.8, 4.2], [-2.8, 7.8], [2.8, 7.8]][i];
      const post = postMeshes[i];
      if (!post || !def) continue;
      const [lx, lz] = def;
      const baseLocal = groundAt(ROOT_X + lx, ROOT_Y - lz) - houseGround;
      const h = Math.max(0.5, 2.42 - baseLocal);
      post.scale.y = h / (post.geometry.parameters.height || 1);
      post.position.y = baseLocal + h / 2;
    }
  }

  // ------------------------------------------------------------- model swap --
  function useModelTemplate(tpl) {
    if (!tpl || typeof tpl.clone !== 'function') return false;
    const clone = tpl.clone(true);
    const names = new Set();
    clone.traverse((o) => { if (o && typeof o.name === 'string' && o.name) names.add(o.name); });
    const missing = EXPECTED_GLB_NODE_NAMES.filter((n) => !names.has(n));
    if (missing.length) {
      modelNodeReport = { ok: false, missing: missing.slice(), source: modelApplied ? 'new:base-house' : 'stand-in' };
      emit('house:model-rejected', { id: 'base-house', missing: missing.slice() });
      return false;
    }
    modelTemplate = tpl;
    markShared(clone);
    clone.traverse((o) => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } });
    // Fit the authored model to the compound bounds (local x -3..4.2, z -5.5..8).
    const box3 = new THREE.Box3().setFromObject(clone);
    const size = new THREE.Vector3();
    box3.getSize(size);
    const scale = Math.min(7.2 / Math.max(0.001, size.x), 13.5 / Math.max(0.001, size.z));
    clone.scale.setScalar(scale);
    const box2 = new THREE.Box3().setFromObject(clone);
    const center = new THREE.Vector3();
    box2.getCenter(center);
    // Compound local centre: x 0.6, z 1.25 (from -3..4.2 and -5.5..8).
    clone.position.x += 0.6 - center.x;
    clone.position.z += 1.25 - center.z;
    clone.position.y -= box2.min.y;
    // Make the model door functional, not decorative. A split asset carries
    // the leaf under front_door; the current merged asset bakes it into
    // BaseHouse_Paint/BaseHouse_ink, so extract the leaf triangles (tight
    // box around the leaf/panels/glass/handle, excluding frame, threshold
    // and lantern) into a hinge pivot at the south jamb.
    modelDoorPivot = null;
    modelDoorExtractedTris = 0;
    const fd = clone.getObjectByName('front_door');
    if (fd && fd.children && fd.children.length) {
      modelDoorPivot = fd;
    } else {
      const merged = [];
      clone.traverse((o) => {
        if (o && o.isMesh && (o.name === 'BaseHouse_Paint' || o.name === 'BaseHouse_ink')) merged.push(o);
      });
      const split = splitMergedLeaf(THREE, merged,
        { x0: 2.94, x1: 3.24, y0: 0.31, y1: 2.13, z0: -0.615, z1: 0.615 },
        [3.03, 0, 0.58], 'front_door_leaf_pivot');
      if (split) {
        const host = (merged[0] && merged[0].parent) || clone;
        host.add(split.pivot);
        modelDoorPivot = split.pivot;
        modelDoorExtractedTris = split.extracted;
      }
    }
    cleanGroup(visualRoot);
    visualRoot.add(clone);
    visualRoot.visible = true;
    standIn.visible = false;
    overlayRoot.visible = true;
    detailRoot = visualRoot;
    modelApplied = true;
    modelNodeReport = { ok: true, missing: [], nodes: EXPECTED_GLB_NODE_NAMES.slice(), source: 'new:base-house' };
    applyStateToVisuals(true);
    emit('house:model-swapped', { id: 'base-house', nodes: EXPECTED_GLB_NODE_NAMES.slice() });
    return true;
  }

  function tickDoor(dt) {
    if (doorGroup) doorGroup.rotation.y = stepDoorAngle(doorGroup.rotation.y, doorTargetRad, dt);
    if (modelDoorPivot) {
      modelDoorPivot.rotation.y = stepDoorAngle(modelDoorPivot.rotation.y, doorTargetRad, dt);
    }
    return doorTargetRad;
  }

  function updateLod(cameraPos, dt) {
    tickDoor(dt === undefined ? 1 / 60 : dt);
    if (!cameraPos) return;
    const dx = cameraPos.x - ROOT_X, dz = cameraPos.z + ROOT_Y;
    const d2 = dx * dx + dz * dz;
    root.visible = d2 < 460 * 460;
    if (stepsGroup) stepsGroup.visible = d2 < 160 * 160;
    if (woodpileGroup) woodpileGroup.visible = d2 < 160 * 160;
    if (rackGroup) rackGroup.visible = d2 < 160 * 160;
  }

  // ------------------------------------------------------------- lifecycle ---
  root.position.set(ROOT_X, houseGround, -ROOT_Y);
  buildAll();
  reseat();
  if (modelTemplate) useModelTemplate(modelTemplate);

  function useBoardRackTemplate(tpl) {
    if (!tpl || typeof tpl.clone !== 'function') return false;
    boardRackTemplate = tpl;
    if (rackGroup) applyBoardRackModel();
    return true;
  }

  function useBarricadeTemplate(tier, tpl) {
    const t = Math.round(Number(tier));
    if (!Number.isFinite(t) || t < 1 || t > 3 || !tpl || typeof tpl.clone !== 'function') return false;
    barricadeTemplates.set(t, tpl);
    applyBarricadeModels();
    applyStateToVisuals();
    return true;
  }

  function pieceModelSources() {
    const barricades = {};
    for (const t of [1, 2, 3]) {
      barricades[t] = barricadeTemplates.has(t)
        ? 'new:base-barricade' + (t > 1 ? '-t' + t : '')
        : 'stand-in';
    }
    return { boardRack: boardRackApplied ? 'new:base-board-rack' : 'stand-in', barricades };
  }

  function serialize() {
    const openings = {};
    for (const id of OPENING_IDS) {
      const o = state.openings[id];
      openings[id] = { tier: o.tier, hp: o.hp, maxHp: o.maxHp };
    }
    return { version: 1, siteId: houseSpec.siteId, doorOpen: !!state.doorOpen, openings };
  }
  function load(raw) {
    state = normalizeHouseState(raw, houseSpec.siteId);
    applyStateToVisuals(true);
    return { ok: true, state: serialize() };
  }

  return {
    siteId: houseSpec.siteId,
    root,
    spec: houseSpec,
    getState: () => serialize(),
    load,
    serialize,
    reseat,
    updateLod,
    tickDoor,
    getColliders,
    validatePlacement,
    snapAnchor,
    getUIInfo,
    getOpenings: () => getUIInfo().openings,
    getOpening: (id) => (state.openings[id] ? { id, ...state.openings[id] } : null),
    costFor,
    repairCost,
    barricade,
    repair,
    damage,
    setDoorOpen,
    weatherWear,
    raidTarget,
    comfort,
    isDoorOpen: () => !!state.doorOpen,
    doorVisualState: () => ({
      source: modelApplied ? 'new:base-house' : 'stand-in',
      open: !!state.doorOpen,
      barricaded: state.openings.front_door.tier > 0,
      standInRotation: doorGroup ? doorGroup.rotation.y : null,
      modelRotation: modelDoorPivot ? modelDoorPivot.rotation.y : null,
      modelLeafExtractedTris: modelDoorExtractedTris,
      targetRotation: doorTargetRad,
    }),
    isActiveSite: (siteId) => siteId === houseSpec.siteId,
    useModelTemplate,
    useBoardRackTemplate,
    useBarricadeTemplate,
    pieceModelSources,
    modelSource: () => (modelApplied ? 'new:base-house' : 'stand-in'),
    getModelNodeReport: () => (modelNodeReport ? JSON.parse(JSON.stringify(modelNodeReport)) : null),
    getAnchor: (name) => (houseSpec.anchors[name] ? { ...spec.anchors[name] } : null),
    worldDoor: () => ({ x: houseSpec.door_scene[0], y: houseSpec.door_scene[1] }),
    staticCollisionRects,
  };
}
