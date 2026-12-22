// World dressing — trees, tall grass clumps and road lamps (Layout A freeze).
//
// This layer only ADDS dressing. It never edits or moves a layout record:
// town.json, layout_corridor.json, zone_scatter.json and placement.json are
// read as immutable inputs and every new object is kept clear of the layout
// with the same guards the zone scatter doc uses:
//   > 8 m road centreline (and > road half-width + 1.25 m ribbon),
//   > 11 m building footprint (town polygon + rotated Layout A footprint),
//   outside water polygons / water-line clear, 30 m clear of spawn 1295 and
//   home 1205, 15 m clear of the guided route, >= 6 m pairwise spacing,
//   never on a scatter prop, sign, parked car, driveway apron, base lot,
//   existing roadside tree row or road lamp.
//
// Art (Drive refs roger-trees-vegetation / roger-tree-variants /
// roger-forest-clearing): chunky hand-painted facets in three value bands
// (sage light / deep sage mid / ink-soft underside) with a strong dark ink
// outline shell baked into each geometry (inverted hull, one draw call per
// kind), muted warm greens, no smooth gradients and no leaf cards.
//
// Performance contract (phone first):
//   - one shared geometry + material per kind (4 tree canopies, lamp body,
//     lit lens, glow, tall clump, dry weed);
//   - trees and lamps are instanced per 240 m spatial cell with a computed
//     bounding sphere and frustumCulled=true; update() only toggles cell
//     visibility by distance and never allocates;
//   - grass clumps use one InstancedMesh per kind (tall, dry), frustumCulled,
//     filled from cached 48 m tiles around the player and rebuilt only after
//     25 m of travel; far tiles are evicted (never clear()) and uploads use
//     addUpdateRange. Wind + player bend are vertex shader terms, fog is on,
//     tiers cap counts;
//   - no colliders, no lights, no post passes.
//
// API:
//   buildWorldDressingModel({ town, layout, scatter, placement }) -> model
//   guardViolation(model, kind, x, y) -> null | reason
//   generateGrassCell(model, cellX, cellY) -> clump list
//   validateWorldDressingModel(model) -> report
//   createWorldDressing({ scene, groundAuthority, groundHeight, town,
//     layout, scatter, placement, quality })
//     -> { group, update(player, dt), setNight(t), setPreset(name),
//          setQuality(q), setViewRadius(m), reseat(), setVisible(v),
//          litLamps(), debug(), dispose(), model }

import * as THREE from './three.module.js';
import { zoneFor, SPAWN_1295, HOME_1205 } from './zone_scatter.js';
import { STORY_CLEARINGS } from './story_state.js';
import { lampGrounding } from './terrain_grounding.js';
import { frustumPlanesFromCamera, sphereInFrustum, HYSTERESIS_M, KEEP_NEAR_M } from './chunk_stream.js';
import { applySurface } from './surface_textures.js';
import { createLandmarks } from './landmarks.js';
import { extractNatureParts, triCountOfGeometry } from './nature_glb_swap.js';

export const GUARDS = Object.freeze({
  roadClearM: 8,            // AGENTS.md / zone scatter doc
  roadRibbonClearM: 1.25,   // zone scatter: centre clears every road ribbon
  treeRowClearM: 12.5,      // new groves sit behind the old roadside tree rows
  buildingClearM: 11,       // AGENTS.md / zone scatter doc
  spawnHomeClearM: 30,      // 1295 spawn and 1205 home
  guidedRouteClearM: 15,    // guided 1295 -> 1205 route
  minPairwiseM: 6,
  treePairwiseM: 7,
  apronClearM: 1.5,
  grassTrailClearM: 2,
});

export const BASE_LOT = Object.freeze({
  centre: [2196, -2446], half: 8, clearM: 30,
});

// The outer corridor roads + US-72 strip (town.json road names).
export const CORRIDOR_ROADS = Object.freeze([
  'Turner Lindsey Road', 'Turner Lane', 'Lee Street', 'Wheeler Street',
  'Lauderdale County 92', 'Lauderdale County 55', 'Alabama Highway 207',
  'Coleman Drive', 'Haraway Way', 'Ditto Lane',
]);
export const STRIP_ROAD = 'United States Highway 72';

export const LAMP_SPACING_M = Object.freeze([25, 40]);
export const LAMP_LIT_CAP = 8;
export const TREE_CAP = 2300;

export const TREE_KINDS = Object.freeze(['oak', 'gnarl-oak', 'tall-pine', 'cluster-pine']);
export const TREE_PALETTE = Object.freeze({
  light: '#9aab74', mid: '#6c8458', dark: '#4e6446', underside: '#3c4e3e',
  bark: '#74563a', barkDark: '#4e3928', ink: '#14110e',
});
export const LAMP_PALETTE = Object.freeze({
  steel: '#585f63', steelDark: '#32383c', lensDead: '#24292c',
  lensLit: '#ffd6a0', emissive: '#ffb05a', glow: '#ffbe6e', ink: '#161310',
});
// S4 key-art foreground: heavy sage and moss (base deep sage, mid moss,
// tip light sage, dry tip warm straw) -- no saturated green. Dry stays umber/sand.
export const GRASS_PALETTE = Object.freeze({
  tall: { base: '#465A4A', mid: '#5F6F5A', tip: '#8A9A7B', dryTip: '#A09468' },
  dry: { base: '#7A5E46', mid: '#B8965C', tip: '#D4C18C' },
});
// S4 caps: max blade height of the clump geometries (m) and the shoulder
// scale band; 0.62 m x 1.45 = 0.899 m <= the 0.9 m shoulder height cap.
export const GRASS_TALL_MAX_H_M = 0.62;
export const GRASS_SHOULDER_SCALE = Object.freeze([1.15, 1.45]);
export const GRASS_SHOULDER_BAND_M = 3;

export const GRASS_CELL_M = 48;
export const GRASS_REBUILD_M = 26;
export const TREE_CELL_M = 80;
export const GRASS_TIER_COUNTS = Object.freeze({
  tall: Object.freeze([360, 600, 900]),
  dry: Object.freeze([100, 180, 280]),
});
export const GRASS_RADIUS_M = Object.freeze([110, 150, 190]);
export const VIEW_RADIUS_M = Object.freeze([220, 320, 520]);

// ---------------------------------------------------------------- math -----
const clamp = (v, lo, hi) => Math.min(hi, Math.max(lo, v));

function mulberry32(seed) {
  let a = seed >>> 0;
  return function random() {
    a = (a + 0x6D2B79F5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
function hashCell(seed, ix, iy) {
  let h = (seed ^ 0x9e3779b9) >>> 0;
  h = Math.imul(h ^ (ix | 0), 0x85ebca6b) >>> 0;
  h = Math.imul(h ^ (iy | 0), 0xc2b2ae35) >>> 0;
  h ^= h >>> 16;
  return h >>> 0;
}
function distPointSeg(px, py, ax, ay, bx, by) {
  const dx = bx - ax, dy = by - ay;
  const len2 = dx * dx + dy * dy;
  const t = len2 ? clamp(((px - ax) * dx + (py - ay) * dy) / len2, 0, 1) : 0;
  return Math.hypot(px - (ax + t * dx), py - (ay + t * dy));
}
function pointInPoly(x, y, pts) {
  let inside = false;
  for (let i = 0, j = pts.length - 1; i < pts.length; j = i++) {
    const xi = pts[i][0], yi = pts[i][1];
    const xj = pts[j][0], yj = pts[j][1];
    if (((yi > y) !== (yj > y))
        && (x < (xj - xi) * (y - yi) / ((yj - yi) || 1e-12) + xi)) inside = !inside;
  }
  return inside;
}
function polyEdgeDist(x, y, pts) {
  let best = Infinity;
  for (let i = 0; i < pts.length; i++) {
    const a = pts[i], b = pts[(i + 1) % pts.length];
    const d = distPointSeg(x, y, a[0], a[1], b[0], b[1]);
    if (d < best) best = d;
  }
  return best;
}
// Distance outside an oriented rectangle centred at (cx,cy), half extents
// (hw, hd), rotation yaw in radians (three rotationY convention).
function rectDist(x, y, cx, cy, hw, hd, yaw) {
  const dx = x - cx, dy = y - cy;
  const c = Math.cos(yaw), s = Math.sin(yaw);
  const lx = dx * c + dy * s;
  const lz = dx * s - dy * c;
  const ox = Math.max(0, Math.abs(lx) - hw);
  const oz = Math.max(0, Math.abs(lz) - hd);
  return Math.hypot(ox, oz);
}

// Uniform spatial grid: items are registered over their bounding box cells.
class Grid {
  constructor(cell) { this.cell = cell; this.cells = new Map(); this.serial = 0; }
  addBox(minx, maxx, miny, maxy, item) {
    const c = this.cell;
    const x0 = Math.floor(minx / c), x1 = Math.floor(maxx / c);
    const y0 = Math.floor(miny / c), y1 = Math.floor(maxy / c);
    for (let i = x0; i <= x1; i++) {
      for (let j = y0; j <= y1; j++) {
        const k = i + ',' + j;
        let list = this.cells.get(k);
        if (!list) { list = []; this.cells.set(k, list); }
        list.push(item);
      }
    }
  }
  query(x, y, r) {
    const c = this.cell, stamp = ++this.serial;
    const x0 = Math.floor((x - r) / c), x1 = Math.floor((x + r) / c);
    const y0 = Math.floor((y - r) / c), y1 = Math.floor((y + r) / c);
    const out = [];
    for (let i = x0; i <= x1; i++) {
      for (let j = y0; j <= y1; j++) {
        const list = this.cells.get(i + ',' + j);
        if (!list) continue;
        for (let k = 0; k < list.length; k++) {
          const it = list[k];
          if (it.__qs === stamp) continue;
          it.__qs = stamp;
          out.push(it);
        }
      }
    }
    return out;
  }
}

const ROAD_W = {
  motorway: 14, trunk: 12, primary: 11, secondary: 9, tertiary: 7.5,
  residential: 6.5, living_street: 5, service: 4, unclassified: 6,
  track: 3.5, path: 2.5, footway: 2,
};
function isUS72(name) {
  const toks = String(name || '').toLowerCase()
    .replace(/[^a-z0-9]+/g, ' ').split(' ').filter(Boolean);
  return toks.includes('72') && (toks.includes('us') || toks.includes('united'));
}
function roadHalfWidth(road) {
  if (isUS72(road && road.name)) return 8.5;
  return (ROAD_W[road && road.highway] || 6) / 2;
}
function polylineCum(pts) {
  const cum = [0];
  for (let i = 1; i < pts.length; i++) {
    cum.push(cum[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]));
  }
  return cum;
}
// Point at arc distance s along pts + tangent/normal (map frame).
function samplePolyline(pts, cum, s) {
  const total = cum[cum.length - 1];
  const d = clamp(s, 0, total);
  let lo = 0, hi = cum.length - 1;
  while (hi - lo > 1) {
    const mid = (lo + hi) >> 1;
    if (cum[mid] <= d) lo = mid; else hi = mid;
  }
  const a = pts[lo], b = pts[Math.min(pts.length - 1, lo + 1)];
  const segLen = Math.max(1e-6, cum[Math.min(cum.length - 1, lo + 1)] - cum[lo]);
  const tx = (b[0] - a[0]) / segLen, ty = (b[1] - a[1]) / segLen;
  const t = clamp(d - cum[lo], 0, segLen);
  return {
    x: a[0] + tx * t, y: a[1] + ty * t,
    tx, ty, nx: -ty, ny: tx,
  };
}

// ----------------------------------------------------------- model build ---
export function buildWorldDressingModel(src = {}, opts = {}) {
  const town = src.town || {};
  const layout = src.layout || {};
  const scatter = src.scatter || {};
  const placement = src.placement || {};
  const seed = opts.seed !== undefined ? opts.seed : 0x57524c31;

  const grids = {
    road: new Grid(48),
    building: new Grid(64),
    water: new Grid(64),
    apron: new Grid(32),
    prop: new Grid(24),
    lamp: new Grid(16),
    tree: new Grid(16),
  };
  const model = {
    seed, grids, trees: [], lamps: [], cells: new Map(),
    stats: { sources: {}, guards: { ...GUARDS } },
  };

  // Roads: exact town.json polylines, read-only.
  const trapRoads = []; // every road, for lamp clearance
  const lampRoads = [];
  const corridorNames = new Set(CORRIDOR_ROADS);
  for (const r of town.roads || []) {
    const pts = r && r.pts;
    if (!Array.isArray(pts) || pts.length < 2) continue;
    const half = roadHalfWidth(r);
    const rec = {
      name: r.name || '', highway: r.highway || '', pts, cum: polylineCum(pts),
      half, strip: isUS72(r.name),
      corridor: corridorNames.has(r.name) || isUS72(r.name),
    };
    rec.total = rec.cum[rec.cum.length - 1];
    trapRoads.push(rec);
    if (rec.corridor && rec.total >= 30) lampRoads.push(rec);
    for (let i = 0; i < pts.length - 1; i++) {
      const a = pts[i], b = pts[i + 1];
      const seg = {
        ax: a[0], ay: a[1], bx: b[0], by: b[1], half,
        corridor: rec.corridor, strip: rec.strip, road: rec,
      };
      grids.road.addBox(Math.min(a[0], b[0]), Math.max(a[0], b[0]),
        Math.min(a[1], b[1]), Math.max(a[1], b[1]), seg);
    }
  }
  model.roadCount = trapRoads.length;
  model.lampRoads = lampRoads;

  // Buildings: town polygons + rotated Layout A placement footprints.
  let townB = 0, layoutB = 0;
  for (const b of town.buildings || []) {
    const pts = b && b.pts;
    if (!Array.isArray(pts) || pts.length < 3) continue;
    let minx = Infinity, maxx = -Infinity, miny = Infinity, maxy = -Infinity;
    for (const [x, y] of pts) {
      if (x < minx) minx = x; if (x > maxx) maxx = x;
      if (y < miny) miny = y; if (y > maxy) maxy = y;
    }
    grids.building.addBox(minx, maxx, miny, maxy, { poly: pts, minx, maxx, miny, maxy });
    townB += 1;
  }
  for (const p of layout.placements || []) {
    if (!p || !Array.isArray(p.anchor) || !Array.isArray(p.footprint)) continue;
    const hw = p.footprint[0] / 2, hd = p.footprint[1] / 2;
    const yaw = (Number(p.yaw) || 0) * Math.PI / 180;
    const r = Math.hypot(hw, hd);
    const item = { cx: p.anchor[0], cy: p.anchor[1], hw, hd, yaw, id: p.id };
    grids.building.addBox(p.anchor[0] - r, p.anchor[0] + r,
      p.anchor[1] - r, p.anchor[1] + r, item);
    layoutB += 1;
  }
  model.stats.sources.buildings = { town: townB, layout: layoutB };

  // Water: polygons + lines (mirrors web/visual_dressing.js clear widths).
  let waterPolys = 0, waterLines = 0;
  for (const w of town.water || []) {
    if (!w || !Array.isArray(w.pts) || w.pts.length < 2) continue;
    const pts = w.pts;
    let minx = Infinity, maxx = -Infinity, miny = Infinity, maxy = -Infinity;
    for (const [x, y] of pts) {
      if (x < minx) minx = x; if (x > maxx) maxx = x;
      if (y < miny) miny = y; if (y > maxy) maxy = y;
    }
    if (w.kind === 'water_area' && pts.length >= 3) {
      grids.water.addBox(minx, maxx, miny, maxy, { kind: 'area', pts });
      waterPolys += 1;
    } else {
      const clear = w.water === 'river' ? 9.5 : 4.5;
      grids.water.addBox(minx, maxx, miny, maxy, { kind: 'line', pts, clear });
      waterLines += 1;
    }
  }
  model.waterRecords = (town.water || []).filter(w => w && Array.isArray(w.pts));
  model.stats.sources.water = { polys: waterPolys, lines: waterLines };

  // Driveway aprons: road end -> building end, record width.
  let aprons = 0;
  for (const d of placement.driveway_aprons || []) {
    if (!d || !Array.isArray(d.anchor) || !Array.isArray(d.end)) continue;
    const a = d.anchor, b = d.end;
    const half = (Number(d.width_m) || 3.6) / 2;
    const item = { ax: a[0], ay: a[1], bx: b[0], by: b[1], half };
    grids.apron.addBox(Math.min(a[0], b[0]) - half, Math.max(a[0], b[0]) + half,
      Math.min(a[1], b[1]) - half, Math.max(a[1], b[1]) + half, item);
    aprons += 1;
  }
  model.stats.sources.aprons = aprons;

  // Layout props: scatter props, street signs, parked cars.
  let propN = 0;
  const addProp = (x, y, r, kind) => {
    if (!Number.isFinite(x) || !Number.isFinite(y)) return;
    const item = { x, y, r, kind };
    grids.prop.addBox(x - r, x + r, y - r, y + r, item);
    propN += 1;
  };
  for (const p of scatter.placements || []) {
    if (p && Array.isArray(p.anchor)) addProp(p.anchor[0], p.anchor[1], 3.5, 'scatter');
  }
  for (const s of placement.street_signs || []) {
    if (s && Array.isArray(s.anchor)) addProp(s.anchor[0], s.anchor[1], 2.0, 'sign');
  }
  for (const c of placement.parked_cars || []) {
    if (c && Array.isArray(c.anchor)) {
      addProp(c.anchor[0], c.anchor[1], Math.max(2.8, (Number(c.length_m) || 4.5) / 2 + 0.6), 'car');
    }
  }
  model.stats.sources.props = propN;

  model.baseLot = {
    centre: (placement.base_lot && placement.base_lot.centre) || [BASE_LOT.centre[0], BASE_LOT.centre[1]],
    clearM: (placement.base_lot && Number(placement.base_lot.clear_m)) || BASE_LOT.clearM,
  };
  model.spawn = { x: SPAWN_1295.x, y: SPAWN_1295.y };
  model.home = { x: HOME_1205.x, y: HOME_1205.y };

  // ---- guard: returns null when clear, else the violated rule name ------
  const nearestRoad = (x, y, r) => {
    let best = null;
    for (const seg of grids.road.query(x, y, r)) {
      const d = distPointSeg(x, y, seg.ax, seg.ay, seg.bx, seg.by);
      const gap = d - seg.half;
      if (!best || gap < best.gap - 1e-9
          || (Math.abs(gap - best.gap) <= 1e-9 && d < best.d)) {
        best = { d, gap, seg };
      }
    }
    return best;
  };
  const buildingClear = (x, y, r, includeLayout = true) => {
    for (const b of grids.building.query(x, y, r)) {
      if (b.poly) {
        if (x >= b.minx - r && x <= b.maxx + r && y >= b.miny - r && y <= b.maxy + r) {
          if (pointInPoly(x, y, b.poly) || polyEdgeDist(x, y, b.poly) <= r) return true;
        }
      } else if (includeLayout && rectDist(x, y, b.cx, b.cy, b.hw, b.hd, b.yaw) <= r) return true;
    }
    return false;
  };
  const waterClear = (x, y) => {
    for (const w of grids.water.query(x, y, 12)) {
      if (w.kind === 'area') {
        if (pointInPoly(x, y, w.pts) || polyEdgeDist(x, y, w.pts) <= 0.5) return true;
      } else {
        for (let i = 0; i < w.pts.length - 1; i++) {
          const a = w.pts[i], b = w.pts[i + 1];
          if (distPointSeg(x, y, a[0], a[1], b[0], b[1]) < w.clear) return true;
        }
      }
    }
    return false;
  };
  const apronClear = (x, y, margin) => {
    for (const a of grids.apron.query(x, y, 10)) {
      if (distPointSeg(x, y, a.ax, a.ay, a.bx, a.by) - a.half <= margin) return true;
    }
    return false;
  };
  // Clear radius includes the prop's own footprint radius (scatter 3.5 m,
  // signs 2.0 m, parked cars >= 2.8 m), not just the centre point.
  const propClear = (x, y, radius) => {
    for (const p of grids.prop.query(x, y, radius + 8)) {
      if (Math.hypot(x - p.x, y - p.y) <= radius + p.r) return p.kind;
    }
    return null;
  };
  const inBaseLot = (x, y, pad, radius) => {
    const c = model.baseLot.centre;
    if (Math.hypot(x - c[0], y - c[1]) < radius) return true;
    const h = BASE_LOT.half + (pad || 0);
    return Math.abs(x - c[0]) <= h && Math.abs(y - c[1]) <= h;
  };
  const keepClear = (x, y) => {
    if (Math.hypot(x - model.spawn.x, y - model.spawn.y) < GUARDS.spawnHomeClearM) return 'keep-clear-spawn';
    if (Math.hypot(x - model.home.x, y - model.home.y) < GUARDS.spawnHomeClearM) return 'keep-clear-home';
    if (distPointSeg(x, y, model.spawn.x, model.spawn.y, model.home.x, model.home.y)
        < GUARDS.guidedRouteClearM) return 'guided-route';
    for (const pad of STORY_CLEARINGS) {
      if (Math.hypot(x - pad.x, y - pad.y) < (pad.mature || 14)) return 'keep-clear-story';
    }
    return null;
  };

  model.guards = {
    nearestRoad, buildingClear, waterClear, apronClear, propClear, inBaseLot, keepClear,
    roadSegments: (x, y, r) => grids.road.query(x, y, r),
  };

  model.guardViolation = (kind, x, y) => {
    if (!Number.isFinite(x) || !Number.isFinite(y)) return 'bad-point';
    if (kind === 'tree') {
      const kc = keepClear(x, y);
      if (kc) return kc;
      if (inBaseLot(x, y, 0, model.baseLot.clearM)) return 'base-lot';
      if (waterClear(x, y)) return 'water';
      if (buildingClear(x, y, GUARDS.buildingClearM)) return 'building';
      const nr = nearestRoad(x, y, 28);
      if (nr) {
        if (nr.d <= GUARDS.roadClearM) return 'road';
        if (nr.gap <= GUARDS.roadRibbonClearM) return 'road-ribbon';
        if (nr.gap <= GUARDS.treeRowClearM) return 'road-row';
      }
      if (apronClear(x, y, GUARDS.apronClearM)) return 'driveway-apron';
      if (propClear(x, y, 0)) return 'layout-prop';
      for (const l of grids.lamp.query(x, y, 6)) {
        if (Math.hypot(x - l.x, y - l.y) < 3.5) return 'lamp';
      }
      return null;
    }
    if (kind === 'lamp') {
      if (apronClear(x, y, 0.8)) return 'driveway-apron';
      const nr = nearestRoad(x, y, 16);
      // The painted asphalt swells up to 1.35 m + 0.3 m ragged edge past the
      // nominal half-width; the US-72 strip also draws a 0.55 m shoulder.
      const roadPad = nr && nr.seg && nr.seg.strip ? 2.9 : 1.8;
      if (nr && nr.gap <= roadPad) return 'road';
      // Lamps only need the real town footprint (a few Layout A nominal
      // footprints are 100 m+ pool picks and must not blank a whole verge).
      if (buildingClear(x, y, 1.2, false)) return 'building';
      if (waterClear(x, y)) return 'water';
      if (propClear(x, y, 2.2)) return 'layout-prop';
      if (Math.hypot(x - model.spawn.x, y - model.spawn.y) < 10) return 'keep-clear-spawn';
      if (Math.hypot(x - model.home.x, y - model.home.y) < 10) return 'keep-clear-home';
      if (inBaseLot(x, y, 0, 12)) return 'base-lot';
      for (const l of grids.lamp.query(x, y, 12)) {
        const d = Math.hypot(x - l.x, y - l.y);
        if (d > 0.01 && d < 8) return 'lamp-spacing';
      }
      return null;
    }
    if (kind === 'grass' || kind === 'grass-shoulder') {
      if (distPointSeg(x, y, model.spawn.x, model.spawn.y, model.home.x, model.home.y)
          <= GUARDS.grassTrailClearM) return 'trail';
      const nr = nearestRoad(x, y, 12);
      // S4 ragged edge: 'grass-shoulder' clumps may stand on the gravel
      // shoulder band (>= 0.45 m beyond the asphalt edge, i.e. 0.6 m outside
      // the painted white line); strip roads keep 2.95 m. The lane itself
      // stays empty and plain 'grass' keeps the old 1.9 m pad.
      const roadPad = kind === 'grass-shoulder'
        ? (nr && nr.seg && nr.seg.strip ? 2.95 : 0.45)
        : (nr && nr.seg && nr.seg.strip ? 2.9 : 1.9);
      if (nr && nr.gap <= roadPad) return 'road';
      if (apronClear(x, y, 0.15)) return 'driveway-apron';
      if (waterClear(x, y)) return 'water';
      if (buildingClear(x, y, 0.35)) return 'building';
      if (inBaseLot(x, y, 0.4, 0)) return 'base-lot';
      for (const l of grids.lamp.query(x, y, 2)) {
        if (Math.hypot(x - l.x, y - l.y) < 0.7) return 'lamp';
      }
      if (propClear(x, y, 0.9)) return 'layout-prop';
      for (const t of grids.tree.query(x, y, 2)) {
        if (Math.hypot(x - t.x, y - t.y) < 0.6) return 'tree';
      }
      return null;
    }
    return 'unknown-kind';
  };

  // ---- lamps -------------------------------------------------------------
  let lampSeq = 0;
  for (let ri = 0; ri < lampRoads.length; ri++) {
    const road = lampRoads[ri];
    const total = road.total;
    if (total < 20) continue;
    const rng = mulberry32(hashCell(seed ^ 0x1a3f, ri, 7));
    const sideStart = rng() < 0.5 ? 1 : -1;
    const nextSpacing = () => 26 + rng() * 12; // 26..38 m (inside 25..40)
    let s = 12 + rng() * 4;
    let prevS = -Infinity;
    let guardSteps = 0;
    while (s < total - 6 && guardSteps++ < 4000) {
      let placed = null;
      const offsets = [0, 2, -2, 4, -4, 6, -6, 8, -8];
      for (const off of offsets) {
        const ss = s + off;
        if (ss < 8 || ss > total - 4) continue;
        if (prevS > -Infinity) {
          const gap = ss - prevS;
          if (gap < LAMP_SPACING_M[0] || gap > LAMP_SPACING_M[1]) continue;
        }
        for (const sd of [sideStart, -sideStart]) {
          const pt = samplePolyline(road.pts, road.cum, ss);
          // Keep strip lamps off the swelled US-72 asphalt and its shoulder.
          const offD = road.half + (road.strip ? 3.2 : 2.0);
          const x = pt.x + pt.nx * offD * sd;
          const y = pt.y + pt.ny * offD * sd;
          if (model.guardViolation('lamp', x, y)) continue;
          const idx = lampSeq++;
          const lamp = {
            id: 'lamp-' + idx, x, y, s: ss, side: sd,
            roadId: ri, road: road.name, highway: road.highway,
            strip: !!road.strip, half: road.half,
            // local +X arm points back to the road centreline
            yaw: Math.atan2(-(pt.ny * sd), -(pt.nx * sd)),
            lit: false,
          };
          grids.lamp.addBox(x - 1, x + 1, y - 1, y + 1, lamp);
          model.lamps.push(lamp);
          placed = lamp;
          break;
        }
        if (placed) break;
      }
      if (placed) {
        prevS = placed.s;
        s = placed.s + nextSpacing();
      } else {
        s += 2;
        if (prevS > -Infinity && s - prevS > LAMP_SPACING_M[1] + 4) {
          prevS = -Infinity;
          s += 6;
        }
      }
    }
  }

  // Repair pass: the guard search can leave a >40 m gap when the only valid
  // spot inside the 25..40 m window was skipped by the 2 m step. Insert one
  // lamp there when a clear verge spot exists at the lamp offset; a gap stays
  // only when both verges are blocked along its whole middle (e.g. a church
  // footprint over Turner Lane).
  for (let ri = 0; ri < lampRoads.length; ri++) {
    const road = lampRoads[ri];
    const off = road.half + (road.strip ? 3.2 : 2.0);
    for (let pass = 0; pass < 8; pass++) {
      const list = model.lamps.filter(l => l.roadId === ri).sort((a, b) => a.s - b.s);
      let inserted = false;
      for (let i = 1; i < list.length && !inserted; i++) {
        const a = list[i - 1], b = list[i];
        if (b.s - a.s <= LAMP_SPACING_M[1]) continue;
        const lo = a.s + LAMP_SPACING_M[0];
        const hi = b.s - LAMP_SPACING_M[0];
        for (let ss = lo; ss <= hi && !inserted; ss += 0.25) {
          const pt = samplePolyline(road.pts, road.cum, ss);
          for (const sd of [a.side, -a.side]) {
            const x = pt.x + pt.nx * off * sd;
            const y = pt.y + pt.ny * off * sd;
            if (model.guardViolation('lamp', x, y)) continue;
            const idx = lampSeq++;
            const lamp = {
              id: 'lamp-' + idx, x, y, s: ss, side: sd,
              roadId: ri, road: road.name, highway: road.highway,
              strip: !!road.strip, half: road.half,
              yaw: Math.atan2(-(pt.ny * sd), -(pt.nx * sd)),
              lit: false,
            };
            grids.lamp.addBox(x - 1, x + 1, y - 1, y + 1, lamp);
            model.lamps.push(lamp);
            inserted = true;
            break;
          }
        }
      }
      if (!inserted) break;
    }
  }

  // Lit lamps: a small seeded minority near the 1295/1205 base corridor and
  // along the US-72 strip. Most lamps stay dead.
  {
    const stripC = [2352, -2518];
    const baseElig = [], stripElig = [];
    for (const l of model.lamps) {
      const dBase = Math.min(
        Math.hypot(l.x - model.spawn.x, l.y - model.spawn.y),
        Math.hypot(l.x - model.home.x, l.y - model.home.y));
      const dStrip = Math.hypot(l.x - stripC[0], l.y - stripC[1]);
      if (dBase < 260) baseElig.push({ l, d: dBase });
      else if (l.strip && dStrip < 900) stripElig.push({ l, d: dStrip });
    }
    baseElig.sort((a, b) => a.d - b.d || (a.l.id < b.l.id ? -1 : 1));
    stripElig.sort((a, b) => a.d - b.d || (a.l.id < b.l.id ? -1 : 1));
    const rng = mulberry32(seed ^ 0x7157);
    const pickSpread = (list, want, stride) => {
      let picked = 0;
      for (let i = 0; i < list.length && picked < want; i += stride) {
        const l = list[i].l;
        if (l.lit) continue;
        if (rng() < 0.15 && i + 1 < list.length && !list[i + 1].l.lit) { i += 1; }
        l.lit = true;
        l.litPhase = rng() * Math.PI * 2;
        picked += 1;
      }
      return picked;
    };
    let lit = 0;
    lit += pickSpread(baseElig, 3, Math.max(1, Math.floor(baseElig.length / 9)));
    lit += pickSpread(stripElig, 4, Math.max(1, Math.floor(stripElig.length / 9)));
    if (lit > LAMP_LIT_CAP) {
      for (let i = LAMP_LIT_CAP; i < model.lamps.length; i++) model.lamps[i].lit = false;
    }
    model.litCount = model.lamps.filter(l => l.lit).length;
  }

  // ---- trees -------------------------------------------------------------
  const treeRng = mulberry32(seed ^ 0x7a3c);
  let treeSeq = 0;
  const addTree = (x, y, source, zoneOverride) => {
    if (model.trees.length >= TREE_CAP) return false;
    if (!Number.isFinite(x) || !Number.isFinite(y)) return false;
    for (const t of grids.tree.query(x, y, GUARDS.treePairwiseM)) {
      if (Math.hypot(x - t.x, y - t.y) < GUARDS.treePairwiseM) return false;
    }
    if (model.guardViolation('tree', x, y)) return false;
    const zone = zoneOverride || zoneFor(x, y);
    const r = treeRng();
    let kind;
    if (zone === 'north-woods') {
      kind = r < 0.28 ? 'tall-pine' : r < 0.46 ? 'cluster-pine'
        : r < 0.78 ? 'oak' : 'gnarl-oak';
    } else if (zone === 'lake-shallows') {
      kind = r < 0.42 ? 'oak' : r < 0.68 ? 'gnarl-oak'
        : r < 0.86 ? 'cluster-pine' : 'tall-pine';
    } else {
      kind = r < 0.42 ? 'oak' : r < 0.68 ? 'gnarl-oak'
        : r < 0.86 ? 'tall-pine' : 'cluster-pine';
    }
    const scale = 0.82 + treeRng() * 0.52;
    const yaw = treeRng() * Math.PI * 2;
    const tree = { id: 'tree-' + (treeSeq++), x, y, kind, scale, yaw, source, zone };
    grids.tree.addBox(x - 0.1, x + 0.1, y - 0.1, y + 0.1, tree);
    model.trees.push(tree);
    return tree;
  };

  // (a) lake / creek shore: walk water outlines, offset outward both sides.
  for (const w of model.waterRecords) {
    if (model.trees.length >= 340) break;
    const pts = w.pts;
    if (!Array.isArray(pts) || pts.length < 2) continue;
    if (w.kind === 'water_area' && pts.length >= 3) {
      let total = 0;
      for (let i = 0; i < pts.length; i++) {
        const a = pts[i], b = pts[(i + 1) % pts.length];
        const len = Math.hypot(b[0] - a[0], b[1] - a[1]);
        if (len < 1) continue;
        const ux = (b[0] - a[0]) / len, uy = (b[1] - a[1]) / len;
        for (let d = 0; d < len; d += 7) {
          if (model.trees.length >= 340) break;
          const px = a[0] + ux * d, py = a[1] + uy * d;
          for (const side of [1, -1]) {
            if (treeRng() < 0.35) continue;
            const off = 7 + treeRng() * 19;
            const x = px - uy * side * off, y = py + ux * side * off;
            addTree(x, y, 'lake-shore');
          }
        }
        total += len;
      }
    } else {
      const cum = polylineCum(pts);
      const total = cum[cum.length - 1];
      for (let s = 6; s < total; s += 9) {
        if (model.trees.length >= 340) break;
        const pt = samplePolyline(pts, cum, s);
        for (const side of [1, -1]) {
          if (treeRng() < 0.35) continue;
          const off = 9 + treeRng() * 17;
          addTree(pt.x + pt.nx * side * off, pt.y + pt.ny * side * off, 'lake-shore');
        }
      }
    }
  }

  // (b) field edges along every outer corridor road + strip, with a quota
  // proportional to road length so no single road eats the whole budget.
  const fieldBudget = 850;
  const roadLenTotal = lampRoads.reduce((a, r) => a + r.total, 0) || 1;
  let fieldStart = model.trees.length;
  for (let ri = 0; ri < lampRoads.length && model.trees.length < fieldStart + fieldBudget; ri++) {
    const road = lampRoads[ri];
    const quota = fieldBudget * road.total / roadLenTotal;
    const spacing = Math.max(8, road.total / Math.max(1, quota * 1.1));
    for (let s = 8; s < road.total - 8 && model.trees.length < fieldStart + fieldBudget; s += spacing) {
      for (const side of [1, -1]) {
        if (treeRng() < 0.5) continue;
        const pt = samplePolyline(road.pts, road.cum, s + (treeRng() - 0.5) * spacing * 0.5);
        const off = road.half + GUARDS.treeRowClearM + 2.5 + treeRng() * 26;
        const tx = pt.x + pt.nx * side * off, ty = pt.y + pt.ny * side * off;
        const tr = addTree(tx, ty, 'field-edge');
        if (tr) {
          // 2 companions make a copse instead of a lone tree.
          for (let c = 0; c < 2 && model.trees.length < fieldStart + fieldBudget; c++) {
            const a = treeRng() * Math.PI * 2;
            const d = 7.5 + treeRng() * 5.5;
            addTree(tx + Math.cos(a) * d, ty + Math.sin(a) * d, 'field-edge');
          }
          break;
        }
      }
    }
  }

  // (c) behind lots: evenly strided ring around Layout A placement anchors.
  const placements = (layout.placements || []).filter(p =>
    p && Array.isArray(p.anchor) && Number.isFinite(p.anchor[0]) && Number.isFinite(p.anchor[1]));
  const lotsBudget = 360;
  const lotsStart = model.trees.length;
  const lotStride = 2;
  for (let pi = 0; pi < placements.length && model.trees.length < lotsStart + lotsBudget; pi += lotStride) {
    const p = placements[pi];
    const r = treeRng();
    if (r < 0.45) continue;
    const ang = treeRng() * Math.PI * 2;
    const off = 15 + treeRng() * 20;
    addTree(p.anchor[0] + Math.cos(ang) * off, p.anchor[1] + Math.sin(ang) * off, 'behind-lots');
  }

  // (d) north woods: seeded scatter around placements north of town.
  const north = placements.filter(p => p.anchor[1] > 0);
  const northBudget = 420;
  const northStart = model.trees.length;
  if (north.length) {
    for (let i = 0; i < 6000 && model.trees.length < northStart + northBudget; i++) {
      const hub = north[Math.floor(treeRng() * north.length)];
      const ang = treeRng() * Math.PI * 2;
      const off = 16 + treeRng() * 44;
      addTree(hub.anchor[0] + Math.cos(ang) * off, hub.anchor[1] + Math.sin(ang) * off,
        'north-woods');
    }
  }

  // (e) strip + base corridor: trees behind the sidewalks and base lots so
  // the strip and the spawn->base route read as dressed set pieces.
  const stripBudget = 140;
  const stripStart = model.trees.length;
  for (const road of lampRoads) {
    if (!road.strip || model.trees.length >= stripStart + stripBudget) continue;
    for (let s = 14; s < road.total - 10 && model.trees.length < stripStart + stripBudget; s += 24) {
      for (const side of [1, -1]) {
        if (treeRng() < 0.42) continue;
        const pt = samplePolyline(road.pts, road.cum, s + treeRng() * 8);
        const off = road.half + 15 + treeRng() * 16;
        addTree(pt.x + pt.nx * side * off, pt.y + pt.ny * side * off, 'strip-edge');
      }
    }
  }
  {
    const corridorBudget = 40;
    const corridorStart = model.trees.length;
    const gx = model.home.x - model.spawn.x, gy = model.home.y - model.spawn.y;
    const glen = Math.hypot(gx, gy) || 1;
    const ux = gx / glen, uy = gy / glen;
    for (let d = 4; d <= glen && model.trees.length < corridorStart + corridorBudget; d += 13) {
      for (const side of [1, -1]) {
        if (treeRng() < 0.35) continue;
        for (let tries = 0; tries < 3; tries++) {
          const off = 24 + treeRng() * 20;
          const bx = model.spawn.x + ux * d - uy * side * off;
          const by = model.spawn.y + uy * d + ux * side * off;
          if (addTree(bx, by, 'base-corridor')) break;
        }
      }
    }
  }

  // ---- stats -------------------------------------------------------------
  const byKind = {};
  for (const t of model.trees) byKind[t.kind] = (byKind[t.kind] || 0) + 1;
  const byLamp = { total: model.lamps.length, lit: 0, dead: 0, strip: 0, outer: 0 };
  for (const l of model.lamps) {
    if (l.lit) byLamp.lit += 1; else byLamp.dead += 1;
    if (l.strip) byLamp.strip += 1; else byLamp.outer += 1;
  }
  model.stats.trees = { total: model.trees.length, byKind };
  model.stats.lamps = byLamp;
  return model;
}

export function guardViolation(model, kind, x, y) {
  return model.guardViolation(kind, x, y);
}

// --------------------------------------------------------- grass cells -----
// Deterministic clump hash / drift noise (no rng draws, so the existing
// placement stream and counts stay identical).
function clumpHash(x, y) {
  const s = Math.sin(x * 12.9898 + y * 78.233) * 43758.5453;
  return s - Math.floor(s);
}
// 9 m drift cells: wildflowers come in patches (drifts), not an even dust.
function flowerDrift(x, y) {
  const gx = Math.floor(x / 9), gy = Math.floor(y / 9);
  const fx = x / 9 - gx, fy = y / 9 - gy;
  const sx = fx * fx * (3 - 2 * fx), sy = fy * fy * (3 - 2 * fy);
  const a = clumpHash(gx, gy), b = clumpHash(gx + 1, gy);
  const c = clumpHash(gx, gy + 1), d = clumpHash(gx + 1, gy + 1);
  return a + (b - a) * sx + (c - a) * sy + (a - b - c + d) * sx * sy;
}

export function generateGrassCell(model, ix, iy, cellSize = GRASS_CELL_M) {
  const rng = mulberry32(hashCell(model.seed ^ 0x6a55, ix, iy));
  const out = [];
  let tall = 0, dry = 0;
  const MAX_TALL = 34, MAX_DRY = 11;
  const baseX = ix * cellSize, baseY = iy * cellSize;
  const g = model.guards;
  // S4 shoulder pass: dense sage clumps and wildflower drifts along the
  // road edge (gap 0.45-1.75 m beyond the asphalt edge: the gravel shoulder
  // band, 0.6-1.9 m outside the painted white line; strip roads 3.0-4.3 m),
  // deterministic from the segment coordinates and taken from the tall
  // slots first so the cell cap (28 tall + 11 dry) holds. The lane stays
  // empty: 'grass-shoulder' rejects anything inside 0.45 m of the edge.
  const SHOULDER_QUOTA = 34;
  let shoulderN = 0;
  if (g.roadSegments) {
    const inCell = (x, y) => x >= baseX && x < baseX + cellSize && y >= baseY && y < baseY + cellSize;
    const segs = [];
    for (const seg of g.roadSegments(baseX + cellSize / 2, baseY + cellSize / 2, cellSize * 0.75 + 8)) {
      const len = Math.hypot(seg.bx - seg.ax, seg.by - seg.ay);
      if (len < 1) continue;
      // Only the part of the segment inside this cell earns slots.
      let inside = 0;
      for (let k = 0; k < 8; k++) {
        const t = (k + 0.5) / 8;
        if (inCell(seg.ax + (seg.bx - seg.ax) * t, seg.ay + (seg.by - seg.ay) * t)) inside += 1;
      }
      if (inside > 0) segs.push({ seg, len, ov: len * inside / 8 });
    }
    const totalOv = segs.reduce((n, o) => n + o.ov, 0);
    // Spread the quota along the road by the in-cell length (main roads get
    // more slots than short side stubs), both sides of the shoulder band.
    for (const { seg, len, ov } of segs) {
      if (shoulderN >= SHOULDER_QUOTA) break;
      const sdx = seg.bx - seg.ax, sdy = seg.by - seg.ay;
      const ux = sdx / len, uy = sdy / len, px = -uy, py = ux;
      const gapMin = seg.strip ? 3.0 : 0.45;
      const gapMax = gapMin + 1.3;
      const nSeg = Math.max(1, Math.round(SHOULDER_QUOTA * ov / Math.max(1, totalOv)));
      const stepS = len / nSeg;
      for (let k = 0; k < nSeg && shoulderN < SHOULDER_QUOTA; k++) {
        const s = (k + 0.5) * stepS;
        for (const side of [1, -1]) {
          if (shoulderN >= SHOULDER_QUOTA) break;
          const h1 = clumpHash(seg.ax * 0.31 + s * 1.73 + side * 5.1, seg.ay * 0.27 + s * 0.61);
          if (h1 > 0.86) continue;
          const h2 = clumpHash(s * 2.3 + side * 7.7, seg.bx * 0.13 + s * 0.9);
          const h3 = clumpHash(s * 3.1 + side * 2.2, seg.ax * 0.17 + s * 1.9);
          const gap = gapMin + h2 * (gapMax - gapMin);
          const off = seg.half + gap;
          const x = seg.ax + ux * s + px * side * off;
          const y = seg.ay + uy * s + py * side * off;
          if (!inCell(x, y)) continue;
          if (model.guardViolation('grass-shoulder', x, y)) continue;
          const scale = GRASS_SHOULDER_SCALE[0] + h3 * (GRASS_SHOULDER_SCALE[1] - GRASS_SHOULDER_SCALE[0]);
          const flower = clumpHash(x * 1.3 + 0.7, y * 1.7 + 3.1) < (0.05 + 0.34 * flowerDrift(x, y));
          // lean toward the road centre (small overhang, never a lane blocker)
          const lean = 0.10 + 0.08 * h2;
          out.push({ kind: 'tall', x, y, scale, yaw: h1 * Math.PI * 2, lean, leanX: -px * side, leanZ: py * side, edge: true, shoulder: true, flower });
          tall += 1; shoulderN += 1;
        }
      }
    }
  }
  for (let n = 0; n < 96 && (tall < MAX_TALL || dry < MAX_DRY); n++) {
    const x = baseX + rng() * cellSize;
    const y = baseY + rng() * cellSize;
    const rKind = rng(), rScale = rng(), rYaw = rng(), rTilt = rng(), pEdge = rng();
    if (model.guardViolation('grass', x, y)) continue;
    // Edge bias: clumps gather along roads/ditches, aprons and fences/lots.
    const nr = g.nearestRoad(x, y, 10);
    const roadGap = nr ? nr.gap : 99;
    const nearApron = g.apronClear(x, y, 3.2);
    const nearBld = g.buildingClear(x, y, 4.2);
    const edge = Math.min(roadGap, nearApron ? 2 : 99, nearBld ? 2.5 : 99);
    const edgeBias = edge < 4 ? 0.95 : 0.22;
    if (pEdge > edgeBias) continue;
    const isDry = edge < 4 ? rKind < 0.55 : rKind < 0.12;
    if (isDry) { if (dry >= MAX_DRY) continue; dry += 1; }
    else { if (tall >= MAX_TALL) continue; tall += 1; }
    // S4 key-art foreground: every clump scales 1.15-1.45 within 3 m of the
    // shoulder and 1.0 elsewhere. Both clump geometries top out at 0.62 m,
    // so 0.62 x 1.45 = 0.899 m: the 0.9 m shoulder height cap holds.
    const shoulder = roadGap <= GRASS_SHOULDER_BAND_M;
    const scale = shoulder
      ? GRASS_SHOULDER_SCALE[0] + rScale * (GRASS_SHOULDER_SCALE[1] - GRASS_SHOULDER_SCALE[0])
      : 1.0;
    // Wildflower clump: ~15% of the tall count, on the road shoulder/verge
    // and fence/lot lines (within 4.5 m of the road edge or 4.2 m of a
    // building line), in soft drifts. Counted inside the tall cap.
    let flower = false;
    if (!isDry && roadGap <= 4.5 || (!isDry && (nearApron || nearBld))) {
      const pFlower = 0.25 + 1.0 * flowerDrift(x, y);
      if (clumpHash(x, y) < pFlower) flower = true;
    }
    // Lean toward the road edge (small: a ragged overhang, never a lane blocker).
    const near = clamp(1 - Math.max(0, roadGap) / 2.5, 0, 1);
    let leanX = 0, leanZ = 0, lean = 0;
    if (near > 0 && nr) {
      const seg = nr.seg;
      const mx = (seg.ax + seg.bx) / 2, my = (seg.ay + seg.by) / 2;
      const dx = mx - x, dy = my - y;
      const l = Math.hypot(dx, dy) || 1;
      leanX = dx / l; leanZ = -dy / l; // world XZ direction toward the road
      lean = 0.16 * near;
    } else {
      const a = rTilt * Math.PI * 2;
      leanX = Math.cos(a); leanZ = Math.sin(a);
      lean = 0.06;
    }
    out.push({
      kind: isDry ? 'dry' : 'tall',
      x, y, scale, yaw: rYaw * Math.PI * 2,
      lean, leanX, leanZ,
      edge: edge < 4, flower,
    });
  }
  return out;
}

// ----------------------------------------------------------- validation ----
export function validateWorldDressingModel(model, opts = {}) {
  const violations = [];
  const counts = {
    trees: model.trees.length,
    treesByKind: { ...model.stats.trees.byKind },
    lamps: model.lamps.length,
    lampsLit: 0, lampsDead: 0,
    grassCells: 0, grassClumps: 0,
    grassByKind: { tall: 0, dry: 0 },
  };
  for (const t of model.trees) {
    const v = model.guardViolation('tree', t.x, t.y);
    if (v) violations.push({ kind: 'tree', id: t.id, x: t.x, y: t.y, reason: v });
  }
  // pairwise spacing among trees (exact, O(n^2) is fine for ~1.2k).
  let minTreePair = Infinity;
  for (let i = 0; i < model.trees.length; i++) {
    const a = model.trees[i];
    for (let j = i + 1; j < model.trees.length; j++) {
      const b = model.trees[j];
      const d = Math.hypot(a.x - b.x, a.y - b.y);
      if (d < minTreePair) minTreePair = d;
      if (d < GUARDS.minPairwiseM) {
        violations.push({ kind: 'tree-pair', id: a.id + '/' + b.id, x: a.x, y: a.y, reason: 'min-pairwise' });
      }
    }
  }
  // lamp guards + spacing along each road record.
  const byRoad = new Map();
  for (const l of model.lamps) {
    if (l.lit) counts.lampsLit += 1; else counts.lampsDead += 1;
    const v = model.guardViolation('lamp', l.x, l.y);
    if (v) violations.push({ kind: 'lamp', id: l.id, x: l.x, y: l.y, reason: v });
    if (!byRoad.has(l.roadId)) byRoad.set(l.roadId, []);
    byRoad.get(l.roadId).push(l);
  }
  let minLampGap = Infinity, maxLampGap = 0, badLampGaps = 0, blockedLampGaps = 0;
  // A gap longer than 40 m is excused only when no position that is >= 25 m
  // from both lamps is clear on either verge (e.g. a building over the road,
  // props/lamp at a junction, or a gap just over 50 m with no 25 m interior).
  const gapBlocked = (lampA, lampB) => {
    const road = model.lampRoads[lampA.roadId];
    if (!road) return false;
    const off = road.half + (road.strip ? 3.2 : 2.0);
    const lo = lampA.s + LAMP_SPACING_M[0];
    const hi = lampB.s - LAMP_SPACING_M[0];
    if (hi < lo) return true;
    for (let s = lo; s <= hi + 1e-6; s += 0.25) {
      const pt = samplePolyline(road.pts, road.cum, s);
      for (const side of [1, -1]) {
        const x = pt.x + pt.nx * off * side;
        const y = pt.y + pt.ny * off * side;
        if (!model.guardViolation('lamp', x, y)) return false;
      }
    }
    return true;
  };
  for (const list of byRoad.values()) {
    list.sort((a, b) => a.s - b.s);
    for (let i = 1; i < list.length; i++) {
      const gap = list[i].s - list[i - 1].s;
      if (gap < minLampGap) minLampGap = gap;
      if (gap > maxLampGap) maxLampGap = gap;
      if (gap < LAMP_SPACING_M[0] - 1e-6 || gap > LAMP_SPACING_M[1] + 1e-6) {
        if (gap > LAMP_SPACING_M[1] && gapBlocked(list[i - 1], list[i])) {
          blockedLampGaps += 1;
          continue;
        }
        badLampGaps += 1;
        if (badLampGaps <= 5) {
          violations.push({
            kind: 'lamp-gap', id: list[i].id, x: list[i].x, y: list[i].y,
            reason: 'spacing ' + gap.toFixed(1),
          });
        }
      }
    }
  }
  // grass cells: sample around the key anchors (spawn, home, church, strip,
  // lake, farm, north woods) plus a seeded fan of cells.
  const samples = opts.grassSamples || [
    [26, -630], [150, -685], [1065, -1091], [2352, -2518], [2196, -2446],
    [3479, -1946], [1657, -2374], [973, -1650], [0, 800], [2000, -1500],
  ];
  const seenCells = new Set();
  const cellR = opts.grassCellRing !== undefined ? opts.grassCellRing : 1;
  for (const [px, py] of samples) {
    const cx = Math.floor(px / GRASS_CELL_M), cy = Math.floor(py / GRASS_CELL_M);
    for (let dx = -cellR; dx <= cellR; dx++) {
      for (let dy = -cellR; dy <= cellR; dy++) {
        const key = (cx + dx) + ':' + (cy + dy);
        if (seenCells.has(key)) continue;
        seenCells.add(key);
        const clumps = generateGrassCell(model, cx + dx, cy + dy);
        counts.grassCells += 1;
        for (const c of clumps) {
          counts.grassClumps += 1;
          counts.grassByKind[c.kind] += 1;
          // Shoulder clumps (S4) are checked against the relaxed shoulder
          // guard; every other clump keeps the 1.9 m 'grass' pad.
          const v = model.guardViolation(c.shoulder ? 'grass-shoulder' : 'grass', c.x, c.y);
          if (v) violations.push({ kind: 'grass', id: key, x: c.x, y: c.y, reason: v });
        }
      }
    }
  }
  counts.minTreePairM = Number.isFinite(minTreePair) ? +minTreePair.toFixed(2) : null;
  counts.minLampGapM = Number.isFinite(minLampGap) ? +minLampGap.toFixed(1) : null;
  counts.maxLampGapM = +maxLampGap.toFixed(1);
  counts.badLampGaps = badLampGaps;
  counts.blockedLampGaps = blockedLampGaps;
  return { violations, counts };
}

// =========================================================== geometry ======
const _rgbCache = new Map();
function rgb(hex) {
  let c = _rgbCache.get(hex);
  if (!c) {
    const col = new THREE.Color(hex);
    c = [col.r, col.g, col.b];
    _rgbCache.set(hex, c);
  }
  return c;
}
const vsub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
const vcross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const vdot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];

class Soup {
  constructor() { this.pos = []; this.col = []; this.inkPos = []; this.inkCol = []; }
  tri(a, b, c, color) {
    this.pos.push(a[0], a[1], a[2], b[0], b[1], b[2], c[0], c[1], c[2]);
    this.col.push(color[0], color[1], color[2], color[0], color[1], color[2], color[0], color[1], color[2]);
  }
  inkTri(a, b, c, color) {
    this.inkPos.push(a[0], a[1], a[2], b[0], b[1], b[2], c[0], c[1], c[2]);
    this.inkCol.push(color[0], color[1], color[2], color[0], color[1], color[2], color[0], color[1], color[2]);
  }
  // Push a triangle with winding so its normal points away from refPoint.
  triOut(a, b, c, ref, color) {
    const n = vcross(vsub(b, a), vsub(c, a));
    const cen = [(a[0] + b[0] + c[0]) / 3, (a[1] + b[1] + c[1]) / 3, (a[2] + b[2] + c[2]) / 3];
    if (vdot(n, vsub(cen, ref)) < 0) this.tri(a, c, b, color);
    else this.tri(a, b, c, color);
  }
  // Outward triangle + reversed ink shell expanded away from refPoint.
  triInk(a, b, c, ref, color, inkRgb, expand) {
    const n = vcross(vsub(b, a), vsub(c, a));
    const cen = [(a[0] + b[0] + c[0]) / 3, (a[1] + b[1] + c[1]) / 3, (a[2] + b[2] + c[2]) / 3];
    let A = a, B = b, C = c;
    if (vdot(n, vsub(cen, ref)) < 0) { B = c; C = b; }
    this.tri(A, B, C, color);
    if (!inkRgb) return;
    const ex = p => expand(p, ref);
    // Ink shell lives in its own geometry group so it renders BackSide only:
    // the body (FrontSide) hides it except as a bold rim around the silhouette.
    this.inkTri(ex(A), ex(C), ex(B), inkRgb);
  }
  geometry() {
    const g = new THREE.BufferGeometry();
    const bodyVerts = this.pos.length / 3;
    const inkVerts = this.inkPos.length / 3;
    const pos = inkVerts ? this.pos.concat(this.inkPos) : this.pos;
    const col = inkVerts ? this.col.concat(this.inkCol) : this.col;
    g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
    g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
    if (inkVerts) {
      g.addGroup(0, bodyVerts, 0);
      g.addGroup(bodyVerts, inkVerts, 1);
    }
    g.computeVertexNormals();
    g.computeBoundingSphere();
    return g;
  }
}

let _ico = null;
function icoGeometry() {
  if (!_ico) _ico = new THREE.IcosahedronGeometry(1, 0);
  return _ico;
}

function addBlob(soup, cx, cy, cz, rx, ry, rz, rotY, rotZ, pal, inkT) {
  const g = icoGeometry();
  const p = g.getAttribute('position');
  const c = Math.cos(rotY), s = Math.sin(rotY);
  const czr = Math.cos(rotZ), szr = Math.sin(rotZ);
  const avgR = (rx + ry + rz) / 3;
  const tf = (x, y, z, ex) => {
    const x1 = x * c + z * s, z1 = -x * s + z * c;
    const x2 = x1 * czr - y * szr, y2 = x1 * szr + y * czr;
    return [cx + x2 * rx * ex, cy + y2 * ry * ex, cz + z1 * rz * ex];
  };
  const ref = [cx, cy, cz];
  const ink = pal.ink;
  // pal fields are already linear RGB arrays from buildTreeGeometry().
  const light = pal.light, mid = pal.mid, dark = pal.dark, under = pal.underside || pal.dark;
  for (let i = 0; i < p.count; i += 3) {
    const a = tf(p.getX(i), p.getY(i), p.getZ(i), 1);
    const b = tf(p.getX(i + 1), p.getY(i + 1), p.getZ(i + 1), 1);
    const d = tf(p.getX(i + 2), p.getY(i + 2), p.getZ(i + 2), 1);
    const n = vcross(vsub(b, a), vsub(d, a));
    const nl = Math.hypot(n[0], n[1], n[2]) || 1;
    const ny = n[1] / nl;
    // Three clear painted value bands + darker underside (only the bottom cap).
    const band = ny > 0.34 ? light : (ny > -0.42 ? mid : under);
    const ex = 1 + inkT / Math.max(0.2, avgR);
    soup.triInk(a, b, d, ref, band, ink, pt => [
      cx + (pt[0] - cx) * ex, cy + (pt[1] - cy) * ex, cz + (pt[2] - cz) * ex,
    ]);
  }
}

function addLimb(soup, a, b, r0, r1, sides, lightRgb, darkRgb, inkRgb, inkT) {
  const dir = vsub(b, a);
  const len = Math.hypot(dir[0], dir[1], dir[2]) || 1e-6;
  const d = [dir[0] / len, dir[1] / len, dir[2] / len];
  const refV = Math.abs(d[1]) < 0.9 ? [0, 1, 0] : [1, 0, 0];
  let u = vcross(d, refV);
  const ul = Math.hypot(u[0], u[1], u[2]) || 1e-6;
  u = [u[0] / ul, u[1] / ul, u[2] / ul];
  const v = vcross(d, u);
  const lightDir = [-0.55, 0.45, 0.62];
  const ring = (center, r, ex) => {
    const out = [];
    for (let k = 0; k < sides; k++) {
      const ang = 2 * Math.PI * k / sides;
      const ca = Math.cos(ang), sa = Math.sin(ang);
      const rr = r * ex;
      out.push([
        center[0] + (u[0] * ca + v[0] * sa) * rr,
        center[1] + (u[1] * ca + v[1] * sa) * rr,
        center[2] + (u[2] * ca + v[2] * sa) * rr,
      ]);
    }
    return out;
  };
  const rA = ring(a, r0, 1), rB = ring(b, r1, 1);
  const rAi = ring(a, r0 + (inkT || 0), 1), rBi = ring(b, r1 + (inkT || 0), 1);
  const mid = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2];
  for (let k = 0; k < sides; k++) {
    const j = (k + 1) % sides;
    const n = vcross(vsub(rB[k], rA[k]), vsub(rB[j], rA[k]));
    const nl = Math.hypot(n[0], n[1], n[2]) || 1;
    const lit = (n[0] * lightDir[0] + n[1] * lightDir[1] + n[2] * lightDir[2]) / nl;
    const color = lit > 0.1 ? lightRgb : darkRgb;
    soup.triInk(rA[k], rB[k], rB[j], mid, color, inkRgb, pt => {
      const dx = pt[0] - mid[0], dy = pt[1] - mid[1], dz = pt[2] - mid[2];
      const r = Math.hypot(dx, dy, dz) || 1;
      const f = 1 + (inkT || 0) / Math.max(0.08, r);
      return [mid[0] + dx * f, mid[1] + dy * f, mid[2] + dz * f];
    });
    soup.triInk(rA[k], rB[j], rA[j], mid, color, inkRgb, pt => {
      const dx = pt[0] - mid[0], dy = pt[1] - mid[1], dz = pt[2] - mid[2];
      const r = Math.hypot(dx, dy, dz) || 1;
      const f = 1 + (inkT || 0) / Math.max(0.08, r);
      return [mid[0] + dx * f, mid[1] + dy * f, mid[2] + dz * f];
    });
  }
  // end cap on the top ring (needed for pines/trunks seen from above)
  if (r1 > 0.01) {
    const capC = b;
    for (let k = 0; k < sides; k++) {
      const j = (k + 1) % sides;
      soup.triOut(capC, rB[k], rB[j], mid, darkRgb);
    }
  }
  // guard unused expanded rings (kept for clarity)
  void rAi; void rBi;
}

function addConeLayer(soup, cx, baseY, cz, r, h, seg, colorRgb, pal, inkT) {
  const tip = [cx, baseY + h, cz];
  const refSide = [cx, baseY - 0.05, cz];
  const refDisc = [cx, baseY + 0.4, cz];
  const ink = pal.ink;
  const under = pal.underside || pal.dark;
  const ring = (radius, y) => {
    const out = [];
    for (let k = 0; k < seg; k++) {
      const a = 2 * Math.PI * k / seg;
      out.push([cx + Math.cos(a) * radius, y, cz + Math.sin(a) * radius]);
    }
    return out;
  };
  const base = ring(r, baseY);
  const baseInk = ring(r + inkT, baseY);
  const tipInk = [cx, baseY + h + inkT, cz];
  const center = [cx, baseY, cz];
  for (let k = 0; k < seg; k++) {
    const j = (k + 1) % seg;
    soup.triInk(base[k], tip, base[j], refSide, colorRgb, ink, pt => {
      if (pt === tip || (pt[1] > baseY + 0.001 && Math.abs(pt[0] - cx) < 0.02 && Math.abs(pt[2] - cz) < 0.02)) {
        return tipInk;
      }
      const ang = Math.atan2(pt[2] - cz, pt[0] - cx);
      return [cx + Math.cos(ang) * (r + inkT), baseY, cz + Math.sin(ang) * (r + inkT)];
    });
    // underside disc (dark band)
    soup.triOut(center, base[k], base[j], refDisc, under);
  }
  void baseInk;
}

function addBox(soup, cx, cy, cz, sx, sy, sz, colorRgb, inkRgb, inkT, halfRotY = 0) {
  const hx = sx / 2, hy = sy / 2, hz = sz / 2;
  const c = Math.cos(halfRotY), s = Math.sin(halfRotY);
  const pt = (x, y, z) => [cx + x * c + z * s, cy + y, cz - x * s + z * c];
  const corners = [
    pt(-hx, -hy, -hz), pt(hx, -hy, -hz), pt(hx, -hy, hz), pt(-hx, -hy, hz),
    pt(-hx, hy, -hz), pt(hx, hy, -hz), pt(hx, hy, hz), pt(-hx, hy, hz),
  ];
  const ref = [cx, cy, cz];
  const faces = [
    [0, 1, 2, 3], [4, 7, 6, 5], [0, 4, 5, 1],
    [1, 5, 6, 2], [2, 6, 7, 3], [3, 7, 4, 0],
  ];
  for (const [a, b, d, e] of faces) {
    const F = faces;
    const quadTris = [[corners[a], corners[b], corners[d]], [corners[a], corners[d], corners[e]]];
    for (const tri of quadTris) {
      if (inkRgb) {
        soup.triInk(tri[0], tri[1], tri[2], ref, colorRgb, inkRgb, p => {
          const dx = p[0] - cx, dy = p[1] - cy, dz = p[2] - cz;
          const l = Math.hypot(dx, dy, dz) || 1;
          const f = (l + inkT) / l;
          return [cx + dx * f, cy + dy * f, cz + dz * f];
        });
      } else {
        soup.triOut(tri[0], tri[1], tri[2], ref, colorRgb);
      }
    }
    void F;
  }
}

// --------------------------------------------------------- tree geometry ---
export function buildTreeGeometry(kind) {
  const pal = {
    light: rgb(TREE_PALETTE.light), mid: rgb(TREE_PALETTE.mid),
    dark: rgb(TREE_PALETTE.dark), underside: rgb(TREE_PALETTE.underside),
    bark: rgb(TREE_PALETTE.bark), barkDark: rgb(TREE_PALETTE.barkDark),
    ink: rgb(TREE_PALETTE.ink),
  };
  const s = new Soup();
  if (kind === 'oak') {
    addLimb(s, [0, 0, 0], [0.05, 2.6, 0], 0.4, 0.22, 8, pal.bark, pal.barkDark, pal.ink, 0.05);
    addLimb(s, [0.05, 2.4, 0], [-1.15, 3.9, 0.35], 0.2, 0.1, 6, pal.bark, pal.barkDark, pal.ink, 0.04);
    addLimb(s, [0.05, 2.4, 0], [1.2, 4.0, -0.3], 0.2, 0.1, 6, pal.bark, pal.barkDark, pal.ink, 0.04);
    addLimb(s, [0.02, 3.1, 0], [0.15, 5.4, 0.9], 0.12, 0.06, 5, pal.bark, pal.barkDark, pal.ink, 0.03);
    addLimb(s, [0.04, 3.3, 0], [-0.2, 5.6, -0.85], 0.11, 0.06, 5, pal.bark, pal.barkDark, pal.ink, 0.03);
    // Layered multi-cluster crown: core, shoulders, crown tufts, under-skirt.
    addBlob(s, 0, 5.7, 0, 2.35, 1.95, 2.2, 0.3, 0.1, pal, 0.12);
    addBlob(s, -1.9, 4.9, 0.7, 1.65, 1.35, 1.6, 0.9, 0.15, pal, 0.12);
    addBlob(s, 1.85, 5.1, -0.55, 1.75, 1.4, 1.65, 1.7, -0.1, pal, 0.12);
    addBlob(s, 0.35, 4.7, 1.65, 1.5, 1.25, 1.45, 2.4, 0.2, pal, 0.12);
    addBlob(s, -0.4, 6.6, -1.1, 1.5, 1.25, 1.45, 0.6, 0.05, pal, 0.12);
    addBlob(s, -1.25, 6.35, -0.75, 1.35, 1.1, 1.3, 1.2, 0.28, pal, 0.12);
    addBlob(s, 1.35, 6.25, 0.85, 1.35, 1.05, 1.25, 2.1, -0.22, pal, 0.12);
    addBlob(s, 0.1, 4.35, -1.45, 1.2, 0.9, 1.15, 0.4, 0.1, pal, 0.1);
    addBlob(s, -0.55, 7.15, 0.35, 1.05, 0.85, 1.0, 1.8, -0.12, pal, 0.1);
  } else if (kind === 'gnarl-oak') {
    addLimb(s, [0, 0, 0], [-0.4, 2.1, 0.15], 0.44, 0.22, 8, pal.bark, pal.barkDark, pal.ink, 0.05);
    addLimb(s, [-0.4, 2.0, 0.15], [0.35, 4.1, -0.1], 0.24, 0.14, 6, pal.bark, pal.barkDark, pal.ink, 0.04);
    addLimb(s, [0.2, 3.3, 0], [-1.7, 4.5, 0.5], 0.16, 0.08, 5, pal.bark, pal.barkDark, pal.ink, 0.04);
    addLimb(s, [0.35, 3.8, -0.1], [1.9, 4.7, -0.4], 0.16, 0.08, 5, pal.bark, pal.barkDark, pal.ink, 0.04);
    addLimb(s, [-0.1, 2.8, 0.1], [0.9, 3.6, 1.1], 0.1, 0.05, 5, pal.bark, pal.barkDark, pal.ink, 0.03);
    addBlob(s, 0.3, 5.2, -0.2, 2.25, 1.65, 1.9, 0.2, 0.1, pal, 0.12);
    addBlob(s, -1.8, 4.7, 0.55, 1.55, 1.2, 1.45, 1.1, 0.18, pal, 0.12);
    addBlob(s, 1.95, 4.9, -0.45, 1.6, 1.25, 1.45, 1.9, -0.12, pal, 0.12);
    addBlob(s, 0.15, 6.15, 0.55, 1.35, 1.05, 1.3, 2.6, 0.08, pal, 0.12);
    addBlob(s, -1.1, 5.9, -0.95, 1.25, 1.0, 1.2, 2.9, 0.24, pal, 0.12);
    addBlob(s, 1.15, 6.0, 0.85, 1.2, 0.95, 1.15, 0.5, -0.18, pal, 0.12);
    addBlob(s, 0.55, 4.45, 1.25, 1.15, 0.9, 1.1, 1.4, 0.16, pal, 0.1);
  } else if (kind === 'tall-pine') {
    addLimb(s, [0, 0, 0], [0, 8.6, 0], 0.32, 0.1, 8, pal.bark, pal.barkDark, pal.ink, 0.05);
    const layers = [
      [4.45, 2.35, 2.55, pal.dark],
      [5.6, 2.05, 2.5, pal.dark],
      [6.75, 1.75, 2.4, pal.dark],
      [7.85, 1.45, 2.3, pal.mid],
      [8.9, 1.12, 2.15, pal.mid],
      [9.85, 0.75, 1.95, pal.light],
    ];
    for (const [y, r, h, col] of layers) addConeLayer(s, 0, y, 0, r, h, 8, col, pal, 0.11);
  } else {
    // cluster-pine: three slim trunks with layered cones.
    const trunks = [[-0.75, 0, 0.25, 5.8], [0.55, 0, -0.35, 6.6], [0.1, 0, 0.85, 5.2]];
    const cols = [pal.dark, pal.mid, pal.light];
    for (let ti = 0; ti < trunks.length; ti++) {
      const [tx, , tz, th] = trunks[ti];
      addLimb(s, [tx, 0, tz], [tx * 0.9, th, tz * 0.9], 0.2, 0.07, 6, pal.bark, pal.barkDark, pal.ink, 0.04);
      for (let k = 0; k < 4; k++) {
        const base = th * (0.30 + k * 0.18);
        addConeLayer(s, tx * 0.95, base, tz * 0.95,
          1.6 - k * 0.28, 1.85 - k * 0.12, 8, cols[Math.min(2, k + (ti === 0 ? 0 : 1))], pal, 0.11);
      }
    }
  }
  return s.geometry();
}

// ---------------------------------------------------------- lamp geometry --
export function buildLampGeometry() {
  const steel = rgb(LAMP_PALETTE.steel), dark = rgb(LAMP_PALETTE.steelDark);
  const ink = rgb(LAMP_PALETTE.ink), deadLens = rgb(LAMP_PALETTE.lensDead);
  const s = new Soup();
  addBox(s, 0, 0.22, 0, 0.4, 0.44, 0.4, dark, ink, 0.05);
  addLimb(s, [0, 0.3, 0], [0, 6.0, 0], 0.13, 0.07, 8, steel, dark, ink, 0.045);
  // swan-neck arm + head over the road (+X local)
  addLimb(s, [0.02, 5.82, 0], [0.72, 6.16, 0], 0.065, 0.055, 6, steel, dark, ink, 0.04);
  addLimb(s, [0.72, 6.16, 0], [1.48, 6.08, 0], 0.055, 0.05, 6, steel, dark, ink, 0.04);
  addBox(s, 1.55, 6.0, 0, 0.74, 0.22, 0.38, steel, ink, 0.045);
  addBox(s, 1.55, 6.14, 0, 0.5, 0.06, 0.28, dark, ink, 0.03);
  // dead lens baked into the body (dark glass)
  addBox(s, 1.56, 5.885, 0, 0.46, 0.07, 0.25, deadLens, null, 0);
  return s.geometry();
}
export function buildLampLensGeometry() {
  // Sits just below and slightly wider than the baked dead lens (dead lens
  // spans y 5.85..5.92, x 1.33..1.79, z -0.125..0.125): the lit lens spans
  // y 5.83..5.88 with no coplanar face, so the two never z-fight.
  const s = new Soup();
  addBox(s, 1.56, 5.855, 0, 0.52, 0.05, 0.30, [1, 1, 1], null, 0);
  return s.geometry();
}
export function buildLampGlowGeometry() {
  // Small warm halo orb centred on the lamp head; readable down the road.
  return new THREE.SphereGeometry(0.48, 10, 8);
}

// --------------------------------------------------------- grass geometry --
// One two-segment blade in 3 tris: deep-sage base, moss mid, light-sage tip
// (every third blade carries the dry straw tip instead). 3 tris per blade
// instead of 4 lets the tall clump carry 12 fuller blades inside the same
// 48-tri budget.
function bladeTri(soup, ox, oz, baseAngle, leanAngle, width, height, pal, dryTipOn = false) {
  const c = Math.cos(baseAngle), s = Math.sin(baseAngle);
  const px = -s, pz = c;
  const lx = Math.cos(leanAngle), lz = Math.sin(leanAngle);
  const cB = rgb(pal.base), cM = rgb(pal.mid), cT = rgb(pal.tip);
  const cD = rgb(pal.dryTip || pal.tip);
  const pt = (t, sign, wMul) => {
    const hw = width * wMul;
    return [
      ox + lx * height * t * (0.2 + 0.8 * t) + px * hw * sign,
      height * t,
      oz + lz * height * t * (0.2 + 0.8 * t) + pz * hw * sign,
    ];
  };
  const b0 = pt(0, -1, 1), b1 = pt(0, 1, 1);
  const m0 = pt(0.55, -1, 0.55), m1 = pt(0.55, 1, 0.55);
  const tip = [ox + lx * height, height, oz + lz * height];
  soup.tri(b0, b1, m1, cB);
  soup.tri(b0, m1, m0, cM);
  soup.tri(m0, m1, tip, dryTipOn ? cD : cT);
}

// S4 wildflower blossom: one small diamond quad (2 tris), vertex-coloured
// white/cream. Lives in the tall clump geometry and is collapsed to zero by
// the grass shader unless the instance carries the flower flag (aFlower=1),
// so it adds no draw call, no texture and no extra instance slots.
const FLOWER_DOTS = Object.freeze([
  // cx, cy, cz, yaw, half-width (x scale 1.15-1.45 -> 12-20 cm wide dots)
  [0.02, 0.46, 0.03, 0.0, 0.068],
  [0.17, 0.39, 0.08, 1.1, 0.060],
  [-0.09, 0.43, 0.17, 2.3, 0.064],
  [0.10, 0.31, -0.06, 0.7, 0.054],
  [-0.04, 0.35, 0.06, 1.9, 0.057],
  [0.20, 0.47, 0.12, 2.8, 0.062],
]);
const FLOWER_COLOURS = ['#F6F1E2', '#EFE6CF'];
function flowerDot(soup, cx, cy, cz, yaw, hw, col) {
  const rx = Math.cos(yaw), rz = Math.sin(yaw);
  const hh = hw * 1.15;
  const a = [cx - rx * hw, cy, cz - rz * hw];
  const b = [cx, cy + hh, cz];
  const c = [cx + rx * hw, cy, cz + rz * hw];
  const d = [cx, cy - hh * 0.8, cz];
  soup.tri(a, b, c, col);
  soup.tri(a, c, d, col);
}

export function buildGrassGeometry(kind) {
  const pal = kind === 'dry' ? GRASS_PALETTE.dry : GRASS_PALETTE.tall;
  const s = new Soup();
  let dotVerts = 0;
  if (kind === 'dry') {
    // dry weed clump: 3 sparse clusters of thin stalks with seed heads.
    const clusters = [[0, 0, 0.024], [0.17, 0.08, 0.020], [-0.12, 0.13, 0.021]];
    for (const [cx, cz, w] of clusters) {
      for (let k = 0; k < 3; k++) {
        const ang = k * 2.1 + cx * 3;
        bladeTri(s, cx, cz, ang, ang + 0.18 * (k - 1), w, 0.48 + k * 0.07, pal, k === 1);
      }
    }
  } else {
    // tall grass clump: 3 blade clusters, 4 fuller blades each (two-segment
    // blades, max height 0.62 m) = 36 tris, plus 6 wildflower diamonds =
    // 12 tris. 48 tris total: the same tri count the clump had before, so
    // the phone census is unchanged.
    const clusters = [[0, 0], [0.15, 0.05], [-0.1, 0.14]];
    let ci = 0;
    for (const [cx, cz] of clusters) {
      for (let k = 0; k < 4; k++) {
        const ang = ci * 1.7 + k * 1.57;
        bladeTri(s, cx, cz, ang, ang + 0.2 * ((k % 3) - 1), 0.074, 0.46 + (k % 3) * 0.08, pal, k === 3);
      }
      ci += 1;
    }
    const bladesTris = s.pos.length / 9;
    for (let i = 0; i < FLOWER_DOTS.length; i++) {
      const [cx, cy, cz, yaw, hw] = FLOWER_DOTS[i];
      flowerDot(s, cx, cy, cz, yaw, hw, rgb(FLOWER_COLOURS[i % FLOWER_COLOURS.length]));
    }
    dotVerts = (s.pos.length - bladesTris * 9) / 3; // vertices in the blossom triangles
  }
  const g = s.geometry();
  const pos = g.getAttribute('position');
  const dot = new Float32Array(pos.count);
  if (dotVerts > 0) for (let i = pos.count - dotVerts; i < pos.count; i++) dot[i] = 1;
  g.setAttribute('aDot', new THREE.Float32BufferAttribute(dot, 1));
  return g;
}

// -------------------------------------------------- grass wind shader ------
const grassUniforms = {
  uWorldGrassTime: { value: 0 },
  uWorldGrassPlayer: { value: new THREE.Vector3(0, 0, 1e6) },
  uWorldGrassNight: { value: 0 },
};
const GRASS_WIND = /* glsl */`
#ifdef USE_INSTANCING
  float rswGH = clamp(position.y * 1.9, 0.0, 1.0);
  float rswGBend = rswGH * rswGH;
  vec3 rswGInst = instanceMatrix[3].xyz;
  float rswGPh = rswGInst.x * 0.41 + rswGInst.z * 0.33;
  float rswGGust = sin(uWorldGrassTime * 1.3 + rswGPh) * 0.6
                 + sin(uWorldGrassTime * 2.4 + rswGPh * 1.8 + rswGInst.z * 0.1) * 0.4;
  vec2 rswGW = vec2(0.82, 0.57) * (0.05 + 0.07 * rswGGust) * rswGBend;
  vec2 rswGRel = rswGInst.xz - uWorldGrassPlayer.xz;
  float rswGD = length(rswGRel);
  float rswGNear = 1.0 - smoothstep(0.15, 2.5, rswGD);
  vec2 rswGP = (rswGD > 0.001 ? rswGRel / rswGD : vec2(0.0))
             * (rswGNear * rswGNear * 0.5) * rswGBend;
  transformed.x += rswGW.x + rswGP.x;
  transformed.z += rswGW.y + rswGP.y;
  transformed.y -= length(rswGP) * 0.3;
#endif
`;
// Hand-painted clump pass: one hatch stroke along each blade from its
// instance cell, and a dirt-dark seam at the clump base. No texture fetch.
const GRASS_PAINT = /* glsl */`
  vec2 gQ = vGrassInst.xz * vec2(0.37, 0.41) + vec2(vGrassInst.y * 0.03, 0.0);
  vec2 gF = fract(gQ * vec2(0.1031, 0.1030));
  gF += dot(gF, gF.yx + 33.33);
  float gH = fract((gF.x + gF.y) * gF.x);
  float gStroke = smoothstep(0.34, 0.74, fract(gH * 3.7 + vGrassY * 2.3));
  diffuseColor.rgb *= 0.88 + 0.22 * gStroke;
  float gBase = 1.0 - smoothstep(0.0, 0.14, vGrassY);
  diffuseColor.rgb = mix(diffuseColor.rgb, diffuseColor.rgb * vec3(0.52, 0.46, 0.38), gBase * 0.75);
`;
function makeGrassMaterial(cacheKey, flower = false, emisK = 0.85) {
  const m = new THREE.MeshStandardMaterial({
    color: 0xffffff, roughness: 1, metalness: 0, side: THREE.DoubleSide,
    vertexColors: true, fog: true,
  });
  m.onBeforeCompile = (shader) => {
    shader.uniforms.uWorldGrassTime = grassUniforms.uWorldGrassTime;
    shader.uniforms.uWorldGrassPlayer = grassUniforms.uWorldGrassPlayer;
    shader.uniforms.uWorldGrassNight = grassUniforms.uWorldGrassNight;
    // S4 wildflower: blossoms live in the tall clump geometry; the shader
    // collapses their vertices (aDot=1) on instances without aFlower=1, so
    // one instanced mesh and one draw call draw both clump kinds.
    const dotDecl = flower ? '\nattribute float aDot;\nattribute float aFlower;\nvarying float vDot;' : '';
    const dotVary = flower ? '\nvarying float vDot;' : '';
    const dotVert = flower
      ? `#ifdef USE_INSTANCING\n  if (aDot > 0.5 && aFlower < 0.5) transformed = vec3(0.0);\n#endif\n  vDot = aDot * (${flower ? 'aFlower' : '0.0'});\n`
      : '';
    const dotFrag = flower
      ? '\n  diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.96, 0.93, 0.84), clamp(vDot, 0.0, 1.0));'
      : '';
    shader.vertexShader = shader.vertexShader
      .replace('#include <common>', '#include <common>\nuniform float uWorldGrassTime;\nuniform vec3 uWorldGrassPlayer;\nvarying vec3 vGrassInst;\nvarying float vGrassY;' + dotDecl)
      .replace('#include <begin_vertex>', `#include <begin_vertex>\n${dotVert}${GRASS_WIND}\n#ifdef USE_INSTANCING\n  vGrassInst = instanceMatrix[3].xyz;\n#else\n  vGrassInst = vec3(0.0);\n#endif\n  vGrassY = position.y;`);
    shader.fragmentShader = shader.fragmentShader
      .replace('#include <common>', '#include <common>\nvarying vec3 vGrassInst;\nvarying float vGrassY;' + dotVary + '\nuniform float uWorldGrassNight;')
      .replace('#include <color_fragment>', '#include <color_fragment>\n' + GRASS_PAINT + dotFrag)
      .replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>\n  totalEmissiveRadiance += diffuseColor.rgb * ${emisK.toFixed(2)} * (1.0 - 0.95 * uWorldGrassNight);`);
  };
  m.customProgramCacheKey = () => cacheKey;
  return m;
}

// =========================================================== consumer ======
const NIGHT_PRESETS = { Dawn: 0.18, Noon: 0, Golden: 0.22, Dusk: 0.68, Night: 1 };

export function createWorldDressing({
  scene = null, groundAuthority = null, groundHeight = null,
  town, layout, scatter, placement, quality = 2, seed,
} = {}) {
  const model = buildWorldDressingModel({ town, layout, scatter, placement }, { seed });
  // Prefer the live visible-surface sampler (phone drawn terrain / roads).
  // groundAuthority can still be DEM-only on phone and diverge by metres.
  const height = typeof groundHeight === 'function'
    ? groundHeight
    : groundAuthority && typeof groundAuthority.height === 'function'
      ? (x, y) => groundAuthority.height(x, y)
      : () => 0;
  const safeY = (x, y) => {
    const h = height(x, y);
    return Number.isFinite(h) ? h : 0;
  };

  const group = new THREE.Group();
  group.name = 'world-dressing';
  const disposables = [];
  const addDisposable = (d) => { if (d && disposables.indexOf(d) < 0) disposables.push(d); };
  let landmarks = null;
  try {
    landmarks = createLandmarks({
      groundHeight: height, quality: clamp(Math.round(Number.isFinite(quality) ? quality : 2), 0, 2),
    });
    if (landmarks && landmarks.group) group.add(landmarks.group);
  } catch (e) {
    landmarks = null;
  }

  // ---- materials (one per kind) -------------------------------------------
  // FrontSide inverted hull: the reversed, expanded ink shell has its near
  // half culled, so the body hides it except as a bold dark rim around the
  // silhouette. One material, one draw call per kind per cell.
  const treeMat = new THREE.MeshStandardMaterial({
    vertexColors: true, roughness: 0.95, metalness: 0, flatShading: true,
    side: THREE.FrontSide, fog: true,
  });
  try { applySurface(treeMat, 'bark', { repeat: 2, bumpScale: 0.02 }); } catch (e) { /* node tests have no canvas */ }
  treeMat.vertexColors = true;
  const lampMat = new THREE.MeshStandardMaterial({
    vertexColors: true, roughness: 0.82, metalness: 0.15, flatShading: true,
    side: THREE.FrontSide, fog: true,
  });
  const lensMat = new THREE.MeshStandardMaterial({
    color: 0xffffff, emissive: new THREE.Color(LAMP_PALETTE.emissive),
    emissiveIntensity: 0, roughness: 0.4, metalness: 0,
    vertexColors: false, fog: true,
  });
  const glowMat = new THREE.MeshBasicMaterial({
    color: new THREE.Color(LAMP_PALETTE.glow), transparent: true, opacity: 0,
    blending: THREE.AdditiveBlending, depthWrite: false, fog: false,
    side: THREE.DoubleSide, toneMapped: false,
  });
  // S4: tall clumps lift with a lighter emissive term so sage/moss keeps its
  // hue under the dawn grade instead of washing out to pale cyan-white.
  // Wave E: the 0.85 dry lift read as pale mint-white clumps on the phone
  // composite; both clumps now keep their sage/straw hue with a low lift.
  const tallMat = makeGrassMaterial('rsw-world-grass-tall-s4', true, 0.16);
  const dryMat = makeGrassMaterial('rsw-world-grass-dry-v2', false, 0.32);
  addDisposable(treeMat); addDisposable(lampMat); addDisposable(lensMat);
  addDisposable(glowMat); addDisposable(tallMat); addDisposable(dryMat);

  const treeGeos = {};
  for (const k of TREE_KINDS) {
    treeGeos[k] = buildTreeGeometry(k);
    addDisposable(treeGeos[k]);
  }
  const lampGeo = buildLampGeometry();
  const lensGeo = buildLampLensGeometry();
  const glowGeo = buildLampGlowGeometry();
  const tallGeo = buildGrassGeometry('tall');
  const dryGeo = buildGrassGeometry('dry');
  addDisposable(lampGeo); addDisposable(lensGeo); addDisposable(glowGeo);
  addDisposable(tallGeo); addDisposable(dryGeo);

  const triCount = (geo) => {
    const p = geo && geo.getAttribute && geo.getAttribute('position');
    return p ? Math.floor(p.count / 3) : 0;
  };

  // ---- static instanced cells: trees + lamps ------------------------------
  const cells = new Map(); // key -> { cx, cy, meshes: [], count, tris, kinds }
  const entryCell = (kindKey, x, y, size) => {
    const cx = Math.floor(x / size), cy = Math.floor(y / size);
    const key = kindKey + '|' + cx + '|' + cy;
    let cell = cells.get(key);
    if (!cell) {
      cell = { key, cx, cy, size, items: [], meshes: [], triangles: 0 };
      cells.set(key, cell);
    }
    return cell;
  };
  const treeTriByKind = {};
  for (const k of TREE_KINDS) treeTriByKind[k] = triCount(treeGeos[k]);
  for (const t of model.trees) entryCell('tree:' + t.kind, t.x, t.y, TREE_CELL_M).items.push(t);
  for (const l of model.lamps) {
    entryCell('lamp', l.x, l.y, TREE_CELL_M).items.push(l);
    if (l.lit) entryCell('lens', l.x, l.y, TREE_CELL_M).items.push(l);
  }
  const litLamps = model.lamps.filter(l => l.lit);
  if (litLamps.length) {
    const glowCell = entryCell('glow', litLamps[0].x, litLamps[0].y, TREE_CELL_M);
    // glow is a tiny additive pool; keep all lit glows in one single cell.
    glowCell.global = true;
    glowCell.items = litLamps;
  }

  const _m4 = new THREE.Matrix4();
  const _q = new THREE.Quaternion();
  const _qLean = new THREE.Quaternion();
  const _qYaw = new THREE.Quaternion();
  const _p = new THREE.Vector3();
  const _s = new THREE.Vector3();
  const _e = new THREE.Euler();

  function treeMatrix(t, out) {
    _p.set(t.x, safeY(t.x, t.y), -t.y);
    _e.set(0, t.yaw, 0);
    _q.setFromEuler(_e);
    _s.set(t.scale, t.scale, t.scale);
    return out.compose(_p, _q, _s);
  }
  function lampMatrix(l, out, yOff = 0) {
    const seat = lampGrounding(l.x, l.y, height);
    _p.set(l.x, seat.seatY + yOff, -l.y);
    _e.set(0, l.yaw, 0);
    _q.setFromEuler(_e);
    _s.set(1, 1, 1);
    return out.compose(_p, _q, _s);
  }
  function glowMatrix(l, out) {
    // Lamp head lens sits 1.56 m along local +X and 5.885 m up.
    const c = Math.cos(l.yaw), s = Math.sin(l.yaw);
    _p.set(l.x + 1.56 * c, lampGrounding(l.x, l.y, height).seatY + 5.89, -l.y - 1.56 * s);
    _e.set(0, l.yaw, 0);
    _q.setFromEuler(_e);
    _s.set(1, 1, 1);
    return out.compose(_p, _q, _s);
  }

  // Build one InstancedMesh per kind per cell.
  for (const cell of cells.values()) {
    if (cell.global) {
      const mesh = new THREE.InstancedMesh(glowGeo, glowMat, cell.items.length);
      mesh.name = 'world-dressing-glow';
      mesh.castShadow = false; mesh.receiveShadow = false;
      mesh.frustumCulled = true; mesh.visible = false;
      mesh.matrixAutoUpdate = false;
      mesh.instanceMatrix.setUsage(THREE.StaticDrawUsage);
      cell.items.forEach((l, i) => mesh.setMatrixAt(i, glowMatrix(l, _m4)));
      mesh.instanceMatrix.needsUpdate = true;
      mesh.computeBoundingSphere();
      group.add(mesh);
      cell.meshes.push({ mesh, kind: 'glow', tris: triCount(glowGeo), litOnly: true });
      cell.triangles = triCount(glowGeo) * cell.items.length;
      cell.isGlow = true;
      continue;
    }
    const [kindKey] = cell.key.split('|');
    let geo, mat, name, cast = false;
    if (kindKey === 'lamp') { geo = lampGeo; mat = lampMat; name = 'lamp-body'; }
    else if (kindKey === 'lens') { geo = lensGeo; mat = lensMat; name = 'lamp-lens'; }
    else {
      const tk = kindKey.slice('tree:'.length);
      geo = treeGeos[tk]; mat = treeMat; name = 'tree-' + tk;
    }
    const mesh = new THREE.InstancedMesh(geo, mat, cell.items.length);
    mesh.name = 'world-dressing-' + name;
    mesh.castShadow = cast;
    mesh.receiveShadow = true;
    mesh.frustumCulled = true;
    mesh.visible = false;
    mesh.matrixAutoUpdate = false;
    mesh.instanceMatrix.setUsage(THREE.StaticDrawUsage);
    cell.kindKey = kindKey;
    writeCell(cell, mesh);
    group.add(mesh);
    cell.meshes.push({ mesh, kind: kindKey, tris: triCount(geo) });
    cell.triangles = triCount(geo) * cell.items.length;
  }
  function writeCell(cell, mesh) {
    if (cell.kindKey === 'lamp' || cell.kindKey === 'lens') {
      cell.items.forEach((l, i) => mesh.setMatrixAt(i, lampMatrix(l, _m4)));
    } else {
      cell.items.forEach((t, i) => mesh.setMatrixAt(i, treeMatrix(t, _m4)));
    }
    mesh.count = cell.items.length;
    mesh.instanceMatrix.needsUpdate = true;
    if (typeof mesh.computeBoundingSphere === 'function') mesh.computeBoundingSphere();
  }

  // ---- grass: one InstancedMesh per kind, filled from cached 48 m tiles ---
  const grassCaps = { tall: GRASS_TIER_COUNTS.tall[2], dry: GRASS_TIER_COUNTS.dry[2] };
  // Per-instance wildflower flag for the tall clump mesh (one InstancedMesh
  // draws both plain tall clumps and flower clumps; shader collapses the
  // blossoms on plain clumps).
  const tallFlowerAttr = new THREE.InstancedBufferAttribute(new Float32Array(grassCaps.tall), 1);
  tallFlowerAttr.setUsage(THREE.DynamicDrawUsage);
  tallGeo.setAttribute('aFlower', tallFlowerAttr);
  const tallMesh = new THREE.InstancedMesh(tallGeo, tallMat, grassCaps.tall);
  tallMesh.name = 'world-dressing-grass-tall';
  tallMesh.castShadow = false; tallMesh.receiveShadow = true;
  tallMesh.frustumCulled = true;
  tallMesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
  tallMesh.count = 0;
  group.add(tallMesh);
  const dryMesh = new THREE.InstancedMesh(dryGeo, dryMat, grassCaps.dry);
  dryMesh.name = 'world-dressing-grass-dry';
  dryMesh.castShadow = false; dryMesh.receiveShadow = true;
  dryMesh.frustumCulled = true;
  dryMesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
  dryMesh.count = 0;
  group.add(dryMesh);

  const grassTileCache = new Map();
  const GRASS_TILE_CACHE_MAX = 360;
  let grassFocus = { x: NaN, y: NaN };
  let grassCounts = { tall: 0, dry: 0, flowers: 0 };
  let grassCachedMax = 0;
  const _axis = new THREE.Vector3();

  // Evict far tiles instead of clearing the whole cache: a clear() forced
  // 100+ tiles to regenerate in one frame (a ~59 ms hitch on a Q1 ride).
  function evictGrassTiles(cix, ciy) {
    const keep = Math.ceil(GRASS_RADIUS_M[currentQuality] / GRASS_CELL_M) + 2;
    for (const key of grassTileCache.keys()) {
      const sep = key.indexOf(':');
      const ix = Number(key.slice(0, sep)), iy = Number(key.slice(sep + 1));
      if (Math.abs(ix - cix) > keep || Math.abs(iy - ciy) > keep) grassTileCache.delete(key);
    }
    while (grassTileCache.size >= GRASS_TILE_CACHE_MAX) {
      const oldest = grassTileCache.keys().next().value;
      grassTileCache.delete(oldest);
    }
  }

  function grassTile(ix, iy, cix, ciy) {
    const key = ix + ':' + iy;
    let list = grassTileCache.get(key);
    if (list) return list;
    list = generateGrassCell(model, ix, iy);
    if (grassTileCache.size >= GRASS_TILE_CACHE_MAX) evictGrassTiles(cix, ciy);
    grassTileCache.set(key, list);
    if (grassTileCache.size > grassCachedMax) grassCachedMax = grassTileCache.size;
    return list;
  }

  // Fill one grass mesh with nearest clumps of that kind from tiles in radius.
  function fillGrass(kind, mesh, cap, radius, cx, cy) {
    const cix = Math.floor(cx / GRASS_CELL_M), ciy = Math.floor(cy / GRASS_CELL_M);
    const ringMax = Math.ceil(radius / GRASS_CELL_M) + 1;
    const r2 = radius * radius;
    const arr = mesh.instanceMatrix.array;
    // Focus inside its own tile: used to skip tiles that lie entirely outside
    // the grass radius without generating them (the old code generated all
    // 121 tiles of the Q1 square, most of them outside the circle).
    const fx0 = cx - cix * GRASS_CELL_M, fy0 = cy - ciy * GRASS_CELL_M;
    const S = GRASS_CELL_M;
    let n = 0;
    let flowerN = 0;
    const flowerArr = mesh === tallMesh ? tallFlowerAttr.array : null;
    for (let ring = 0; ring <= ringMax && n < cap; ring++) {
      for (let dx = -ring; dx <= ring && n < cap; dx++) {
        for (let dy = -ring; dy <= ring && n < cap; dy++) {
          if (ring > 0 && Math.abs(dx) !== ring && Math.abs(dy) !== ring) continue;
          const mdx = dx > 0 ? dx * S - fx0 : dx < 0 ? (-dx - 1) * S + fx0 : 0;
          const mdy = dy > 0 ? dy * S - fy0 : dy < 0 ? (-dy - 1) * S + fy0 : 0;
          if (mdx * mdx + mdy * mdy > radius * radius) continue;
          const tile = grassTile(cix + dx, ciy + dy, cix, ciy);
          for (let k = 0; k < tile.length && n < cap; k++) {
            const c = tile[k];
            if (c.kind !== kind) continue;
            const ddx = c.x - cx, ddy = c.y - cy;
            if (ddx * ddx + ddy * ddy > r2) continue;
            const o = n * 16;
            // Compose: translation * yaw * world lean * scale, no allocation.
            _axis.set(-c.leanZ, 0, c.leanX).normalize();
            _qLean.setFromAxisAngle(_axis, c.lean);
            _e.set(0, c.yaw, 0);
            _qYaw.setFromEuler(_e);
            _q.copy(_qYaw).multiply(_qLean);
            _p.set(c.x, safeY(c.x, c.y) + 0.01, -c.y);
            _s.set(c.scale, c.scale, c.scale);
            _m4.compose(_p, _q, _s);
            const e = _m4.elements;
            for (let q = 0; q < 16; q++) arr[o + q] = e[q];
            if (flowerArr) { flowerArr[n] = c.flower ? 1 : 0; if (c.flower) flowerN += 1; }
            n += 1;
          }
        }
      }
    }
    if (flowerArr) tallFlowerAttr.needsUpdate = true;
    if (mesh === tallMesh) grassCounts.flowers = flowerN;
    mesh.count = n;
    const attr = mesh.instanceMatrix;
    attr.clearUpdateRanges();
    if (n > 0) attr.addUpdateRange(0, n * 16);
    attr.needsUpdate = true;
    if (typeof mesh.computeBoundingSphere === 'function') mesh.computeBoundingSphere();
    return n;
  }

  let currentQuality = clamp(Math.round(Number.isFinite(quality) ? quality : 2), 0, 2);
  let viewRadiusM = VIEW_RADIUS_M[currentQuality];
  let night = 0;
  let lampTime = 0;
  let visible = true;
  let disposed = false;
  let focus = null;
  let visibleInstances = 0;
  let visibleCells = 0;
  let visibleTriangles = 0;
  const cellHalfDiag = TREE_CELL_M * Math.SQRT1_2;

  function rebuildGrass(cx, cy) {
    const radius = GRASS_RADIUS_M[currentQuality];
    grassCounts.tall = fillGrass('tall', tallMesh, GRASS_TIER_COUNTS.tall[currentQuality], radius, cx, cy);
    grassCounts.dry = fillGrass('dry', dryMesh, GRASS_TIER_COUNTS.dry[currentQuality], radius, cx, cy);
    grassFocus.x = cx; grassFocus.y = cy;
    evictGrassTiles(Math.floor(cx / GRASS_CELL_M), Math.floor(cy / GRASS_CELL_M));
  }

  let cameraRef = null;
  const cellWasVisible = new Map();
  function applyFocus() {
    visibleInstances = 0; visibleCells = 0; visibleTriangles = 0;
    const planes = cameraRef ? frustumPlanesFromCamera(cameraRef) : null;
    for (const cell of cells.values()) {
      if (cell.isGlow) {
        const vis = night > 0.02 && visible;
        for (const m of cell.meshes) m.mesh.visible = vis;
        continue;
      }
      const cx = (cell.cx + 0.5) * cell.size, cy = (cell.cy + 0.5) * cell.size;
      const dist = focus ? Math.hypot(cx - focus[0], cy - focus[1]) : 0;
      const was = cellWasVisible.get(cell) === true;
      const limit = was ? viewRadiusM + HYSTERESIS_M + cellHalfDiag : viewRadiusM + cellHalfDiag;
      const inRange = visible && (!focus || dist <= limit);
      const near = !focus || dist <= KEEP_NEAR_M + cellHalfDiag;
      const inFrustum = near || !planes || sphereInFrustum(planes, cx, 6, -cy, cellHalfDiag + 10);
      const inView = inRange && inFrustum;
      cellWasVisible.set(cell, inRange);
      for (const m of cell.meshes) m.mesh.visible = inView;
      if (inView) {
        visibleCells += 1;
        visibleInstances += cell.items.length;
        visibleTriangles += cell.triangles;
      }
    }
    return visibleInstances;
  }
  function applyNight() {
    grassUniforms.uWorldGrassNight.value = night;
    lensMat.emissiveIntensity = night > 0.02 ? 0.5 + night * 0.9 : 0;
    glowMat.opacity = night > 0.02 ? Math.min(0.34, night * 0.32) : 0;
    for (const cell of cells.values()) {
      if (cell.isGlow) for (const m of cell.meshes) m.mesh.visible = visible && night > 0.02;
    }
    if (landmarks && landmarks.setNight) landmarks.setNight(night);
  }
  function reseat() {
    for (const cell of cells.values()) {
      if (cell.isGlow) {
        cell.meshes.forEach(m => {
          // Glow follows the lamp head, never the pole base.
          cell.items.forEach((l, i) => m.mesh.setMatrixAt(i, glowMatrix(l, _m4)));
          m.mesh.instanceMatrix.needsUpdate = true;
          m.mesh.computeBoundingSphere();
        });
        continue;
      }
      for (const m of cell.meshes) writeCell(cell, m.mesh);
    }
    if (Number.isFinite(grassFocus.x)) rebuildGrass(grassFocus.x, grassFocus.y);
    if (landmarks && landmarks.reseat) landmarks.reseat();
    applyFocus();
    return visibleInstances;
  }

  function setCamera(camera) {
    cameraRef = camera || null;
  }

  function update(player, dt) {
    if (disposed) return 0;
    const step = clamp(Number(dt) || 0, 0, 0.25);
    grassUniforms.uWorldGrassTime.value += step;
    lampTime += step;
    let px = null, py = null;
    if (player && Number.isFinite(player.x) && Number.isFinite(player.y)) {
      px = player.x; py = player.y;
      grassUniforms.uWorldGrassPlayer.value.set(px, 0, -py);
    }
    if (px !== null) {
      const movedView = !focus || Math.hypot(px - focus[0], py - focus[1]) > 30;
      if (movedView) {
        focus = [px, py];
        applyFocus();
      }
      const movedGrass = !Number.isFinite(grassFocus.x)
        || Math.hypot(px - grassFocus.x, py - grassFocus.y) > GRASS_REBUILD_M;
      if (movedGrass) rebuildGrass(px, py);
    }
    if (landmarks && landmarks.update) landmarks.update(player, step);
    if (night > 0.02) applyNight();
    void lampTime;
    return visibleInstances;
  }

  function setNight(t) {
    if (disposed) return night;
    const n = Number(t);
    night = clamp(Number.isFinite(n) ? n : 0, 0, 1);
    applyNight();
    if (landmarks && landmarks.setNight) landmarks.setNight(night);
    return night;
  }
  function setPreset(name) {
    if (Object.prototype.hasOwnProperty.call(NIGHT_PRESETS, name)) setNight(NIGHT_PRESETS[name]);
    if (landmarks && landmarks.setPreset) landmarks.setPreset(name);
  }
  function setQuality(level) {
    if (disposed) return currentQuality;
    const q = clamp(Math.round(Number.isFinite(Number(level)) ? Number(level) : 2), 0, 2);
    currentQuality = q;
    viewRadiusM = VIEW_RADIUS_M[q];
    applyFocus();
    if (Number.isFinite(grassFocus.x)) rebuildGrass(grassFocus.x, grassFocus.y);
    if (landmarks && landmarks.setQuality) landmarks.setQuality(q);
    return currentQuality;
  }
  function setViewRadius(m) {
    if (Number.isFinite(m) && m > 0) { viewRadiusM = m; applyFocus(); }
    return viewRadiusM;
  }
  function setVisible(v) {
    visible = !!v;
    group.visible = visible;
    applyFocus();
    if (landmarks && landmarks.setVisible) landmarks.setVisible(visible);
    return visible;
  }

  function litLampList() {
    return litLamps.map(l => ({
      mapX: l.x, mapY: l.y, height: lampGrounding(l.x, l.y, height).seatY + 5.85,
      lit: true, strip: !!l.strip, id: l.id,
    }));
  }

  function debug() {
    const litN = model.lamps.filter(l => l.lit).length;
    let lampDraw = 0, treeDraw = 0, grassDraw = 0;
    for (const cell of cells.values()) {
      for (const m of cell.meshes) {
        if (!m.mesh.visible) continue;
        if (cell.isGlow || cell.kindKey === 'lens') lampDraw += 1;
        else if (cell.kindKey === 'lamp') lampDraw += 1;
        else treeDraw += 1;
      }
    }
    if (tallMesh.count > 0) grassDraw += 1;
    if (dryMesh.count > 0) grassDraw += 1;
    const landmarkDbg = landmarks && landmarks.debug ? landmarks.debug() : null;
    const landmarkDraw = landmarkDbg ? landmarkDbg.drawCalls : 0;
    return {
      quality: currentQuality,
      night,
      visible,
      viewRadiusM,
      trees: model.stats.trees,
      lamps: { ...model.stats.lamps, lit: litN },
      cellsTotal: cells.size,
      cellsVisible: visibleCells,
      visibleInstances,
      visibleTriangles,
      grass: {
        tall: grassCounts.tall, dry: grassCounts.dry, flowers: grassCounts.flowers,
        caps: { tall: GRASS_TIER_COUNTS.tall[currentQuality], dry: GRASS_TIER_COUNTS.dry[currentQuality] },
        radiusM: GRASS_RADIUS_M[currentQuality],
        tilesCached: grassTileCache.size,
        tilesCachedMax: grassCachedMax,
        rebuildEveryM: GRASS_REBUILD_M,
        focus: Number.isFinite(grassFocus.x)
          ? { x: +grassFocus.x.toFixed(1), y: +grassFocus.y.toFixed(1) } : null,
      },
      drawCalls: lampDraw + treeDraw + grassDraw + landmarkDraw,
      landmarks: landmarkDbg,
      trianglesMemory: {
        trees: model.trees.reduce((n, t) => n + (treeTriByKind[t.kind] || 0), 0),
        lamps: model.lamps.length * (triCount(lampGeo) + (litN ? 0 : 0)) + litN * triCount(lensGeo)
          + litN * triCount(glowGeo),
        grassMax: grassCaps.tall * triCount(tallGeo) + grassCaps.dry * triCount(dryGeo),
      },
      geometryTris: {
        trees: { ...treeTriByKind },
        lamp: triCount(lampGeo), lens: triCount(lensGeo), glow: triCount(glowGeo),
        grassTall: triCount(tallGeo), grassDry: triCount(dryGeo),
        flowerTris: FLOWER_DOTS.length * 2,
      },
      litLampCount: litN,
      disposed,
    };
  }

  const unregister = groundAuthority && typeof groundAuthority.register === 'function'
    ? groundAuthority.register(() => reseat()) : null;

  if (scene) scene.add(group);
  applyNight();

  function dispose() {
    if (disposed) return;
    disposed = true;
    if (unregister) unregister();
    if (landmarks && landmarks.dispose) landmarks.dispose();
    landmarks = null;
    if (group.parent) group.parent.remove(group);
    for (const d of disposables) {
      if (d && typeof d.dispose === 'function') d.dispose();
    }
    group.clear();
    cells.clear();
    grassTileCache.clear();
  }

  // ---- Lazy v2 Ink-and-Watercolor nature GLB swap (body + #14110F _ink) ----
  const NATURE_TREE_MAP = {
    'oak': 'nature-oak-tree',
    'gnarl-oak': 'nature-gnarl-oak',
    'tall-pine': 'nature-pine-tree',
    'cluster-pine': 'nature-cluster-pine',
  };
  const swappedTreeKinds = new Set();
  function applyNatureModels(pack) {
    if (disposed || !pack || typeof pack.get !== 'function') return { swappedKinds: 0, swappedCells: 0 };
    let swappedKinds = 0, swappedCells = 0;
    for (const [kind, modelId] of Object.entries(NATURE_TREE_MAP)) {
      if (swappedTreeKinds.has(kind)) continue;
      const gltf = pack.get(modelId);
      if (!gltf || !gltf.scene) continue;
      const parts = extractNatureParts(gltf.scene);
      if (!parts || !parts.body) continue;
      swappedTreeKinds.add(kind);
      swappedKinds += 1;
      addDisposable(parts.body.geometry);
      addDisposable(parts.body.material);
      if (parts.ink) {
        addDisposable(parts.ink.geometry);
        addDisposable(parts.ink.material);
      }
      const bodyTris = triCountOfGeometry(parts.body.geometry);
      const inkTris = parts.ink ? triCountOfGeometry(parts.ink.geometry) : 0;
      treeTriByKind[kind] = bodyTris + inkTris;

      const targetKey = 'tree:' + kind;
      for (const cell of cells.values()) {
        if (cell.kindKey !== targetKey || !cell.items.length) continue;
        const prevVisible = cell.meshes.length ? cell.meshes[0].mesh.visible : false;
        for (const old of cell.meshes) {
          if (old.mesh && old.mesh.parent) old.mesh.parent.remove(old.mesh);
        }
        cell.meshes.length = 0;
        const bodyMesh = new THREE.InstancedMesh(parts.body.geometry, parts.body.material, cell.items.length);
        bodyMesh.name = 'world-dressing-tree-' + kind + '-v2';
        bodyMesh.castShadow = false;
        bodyMesh.receiveShadow = true;
        bodyMesh.frustumCulled = true;
        bodyMesh.visible = prevVisible;
        bodyMesh.matrixAutoUpdate = false;
        bodyMesh.instanceMatrix.setUsage(THREE.StaticDrawUsage);
        writeCell(cell, bodyMesh);
        group.add(bodyMesh);
        cell.meshes.push({ mesh: bodyMesh, kind: targetKey, tris: bodyTris });

        if (parts.ink) {
          const inkMesh = new THREE.InstancedMesh(parts.ink.geometry, parts.ink.material, cell.items.length);
          inkMesh.name = 'world-dressing-tree-' + kind + '-v2-ink';
          inkMesh.castShadow = false;
          inkMesh.receiveShadow = false;
          inkMesh.frustumCulled = true;
          inkMesh.visible = prevVisible;
          inkMesh.matrixAutoUpdate = false;
          inkMesh.instanceMatrix.setUsage(THREE.StaticDrawUsage);
          writeCell(cell, inkMesh);
          group.add(inkMesh);
          cell.meshes.push({ mesh: inkMesh, kind: targetKey, tris: inkTris });
        }
        cell.triangles = (bodyTris + inkTris) * cell.items.length;
        swappedCells += 1;
      }
    }
    return { swappedKinds, swappedCells };
  }

  return {
    group, model, update, setCamera, setNight, setPreset, setQuality, setViewRadius,
    setVisible, reseat, litLamps: litLampList, debug, dispose,
    applyNatureModels,
    seatAudit(limit = 40) {
      const out = [];
      const list = model && Array.isArray(model.lamps) ? model.lamps : [];
      for (const l of list) {
        if (out.length >= limit) break;
        const seat = lampGrounding(l.x, l.y, height);
        out.push({
          id: l.id, kind: 'lamp', x: l.x, y: l.y,
          baseY: seat.seatY, terrainY: seat.minY,
        });
      }
      return out;
    },
    get visible() { return visible; },
  };
}
