// Scavenge loot rarity and safe surface placement (docs/SWARM_CONTRACTS.md §5.4).
// Pure module: no THREE, no DOM, no game state, so Node can import it directly.
//
// Bundles use the canonical Survival resource IDs (wood, metal, cloth, parts,
// food, water, fuel, junk). Legacy haul aliases scrap/meds are accepted only
// by old save loaders, never emitted here.

import { RARITY_ORDER, RARITY_LABEL } from './ids.js';

export { RARITY_ORDER, RARITY_LABEL };

// Odds per place type, in RARITY_ORDER (common, uncommon, rare, legendary).
// Sorted common -> legendary, matching RARITY_ORDER. Each row sums to 1.0.
export const PLACE_RARITY = Object.freeze({
  container: Object.freeze([0.68, 0.24, 0.07, 0.01]),
  house: Object.freeze([0.52, 0.34, 0.11, 0.03]),
  store: Object.freeze([0.48, 0.33, 0.15, 0.04]),
  shed: Object.freeze([0.58, 0.30, 0.10, 0.02]),
  wreck: Object.freeze([0.56, 0.31, 0.10, 0.03]),
});

// Legacy visual kinds already in web/scavenge.js mapped to place types.
export const KIND_PLACE = Object.freeze({
  crate: 'container',
  duffel: 'container',
  toolbox: 'shed',
  fridge: 'house',
  fuelcan: 'wreck',
});

// One bundle is rolled after the rarity roll. Keys are canonical resource IDs.
export const RARITY_BUNDLES = Object.freeze({
  common: Object.freeze([
    Object.freeze({ wood: 3 }),
    Object.freeze({ metal: 3 }),
    Object.freeze({ cloth: 2 }),
    Object.freeze({ food: 1, water: 1 }),
    Object.freeze({ junk: 2 }),
  ]),
  uncommon: Object.freeze([
    Object.freeze({ wood: 5, cloth: 1 }),
    Object.freeze({ metal: 5, cloth: 1 }),
    Object.freeze({ cloth: 3, wood: 1 }),
    Object.freeze({ food: 2, water: 2 }),
    Object.freeze({ parts: 1, junk: 2 }),
    Object.freeze({ fuel: 1 }),
  ]),
  rare: Object.freeze([
    Object.freeze({ parts: 2, metal: 3 }),
    Object.freeze({ parts: 2, cloth: 2 }),
    Object.freeze({ parts: 1, wood: 4, food: 2 }),
    Object.freeze({ fuel: 2, parts: 1 }),
    Object.freeze({ metal: 4, cloth: 2 }),
  ]),
  legendary: Object.freeze([
    Object.freeze({ parts: 5, cloth: 4, food: 3, water: 3 }),
    Object.freeze({ parts: 4, metal: 6, fuel: 2 }),
    Object.freeze({ wood: 8, metal: 6, parts: 2 }),
    Object.freeze({ parts: 3, cloth: 3, fuel: 2, junk: 4 }),
  ]),
});

// Deterministic fallback stream, used only when an old caller omits rng.
// New code should pass a seeded stream from web/prng.js or the director.
let fallbackState = 0x12345678;
function fallbackUnit() {
  fallbackState = (Math.imul(fallbackState, 1664525) + 1013904223) >>> 0;
  return fallbackState / 4294967296;
}

function unit(rng) {
  let v;
  if (typeof rng === 'function') v = rng();
  else if (rng && typeof rng.next === 'function') v = rng.next();
  else v = fallbackUnit();
  v = Number(v);
  if (!Number.isFinite(v)) return 0;
  return Math.max(0, Math.min(0.999999999, v));
}

function oddsArray(odds) {
  if (Array.isArray(odds)) return RARITY_ORDER.map((_, i) => Math.max(0, Number(odds[i]) || 0));
  if (odds && typeof odds === 'object') return RARITY_ORDER.map((r) => Math.max(0, Number(odds[r]) || 0));
  return [...PLACE_RARITY.container];
}

export function rollRarity(place, rng) {
  const odds = oddsArray(PLACE_RARITY[place] || PLACE_RARITY.container);
  const sum = odds.reduce((a, b) => a + b, 0) || 1;
  let r = unit(rng) * sum;
  for (let i = 0; i < odds.length; i++) {
    r -= odds[i];
    if (r < 0) return RARITY_ORDER[i];
  }
  return RARITY_ORDER[RARITY_ORDER.length - 1];
}

export function pickBundle(rarity, rng) {
  const list = RARITY_BUNDLES[rarity] || RARITY_BUNDLES.common;
  const i = Math.min(list.length - 1, Math.floor(unit(rng) * list.length));
  return { ...list[i] };
}

export function bundleLabel(bundle) {
  const parts = [];
  for (const [k, v] of Object.entries(bundle || {})) {
    const n = Math.round(Number(v) || 0);
    if (n > 0) parts.push(n + ' ' + k);
  }
  return parts.join(', ');
}

// kind: legacy scavenge visual kind; place: optional explicit place type.
export function rollLoot(kind, rng, place) {
  const placeType = place && PLACE_RARITY[place] ? place : (KIND_PLACE[kind] || 'container');
  const rarity = rollRarity(placeType, rng);
  const bundle = pickBundle(rarity, rng);
  // Fuel cans always give fuel: 1 common, 2 uncommon or better.
  if (kind === 'fuelcan') bundle.fuel = (bundle.fuel || 0) + (rarity === 'common' ? 1 : 2);
  return {
    rarity,
    rarityLabel: RARITY_LABEL[rarity] || rarity,
    place: placeType,
    bundle,
    label: bundleLabel(bundle),
  };
}

// ------------------------------------------------------- road clearance ----

// Same widths as web/game.js ROAD_W and its US-72 special case.
const ROAD_W = {
  motorway: 14, trunk: 12, primary: 11, secondary: 9, tertiary: 7.5, residential: 6.5,
  living_street: 5, service: 4, unclassified: 6, track: 3.5, path: 2.5, footway: 2,
};

function isUS72(name) {
  const toks = String(name || '').toLowerCase().replace(/\./g, ' ').split(/[^a-z0-9]+/).filter(Boolean);
  return toks.indexOf('72') >= 0 && (toks.indexOf('us') >= 0 || toks.indexOf('united') >= 0);
}

export function roadWidthFor(road) {
  const name = (road && road.name ? road.name : '').toLowerCase();
  if (isUS72(name)) return 17;
  return ROAD_W[road && road.highway] || 6;
}

function segDist(px, py, ax, ay, bx, by) {
  const dx = bx - ax, dy = by - ay;
  const l2 = dx * dx + dy * dy;
  let t = l2 > 0 ? ((px - ax) * dx + (py - ay) * dy) / l2 : 0;
  t = Math.max(0, Math.min(1, t));
  const qx = ax + dx * t, qy = ay + dy * t;
  return Math.hypot(px - qx, py - qy);
}

export function distanceToRoad(x, y, pts) {
  let best = Infinity;
  for (let i = 0; i < pts.length - 1; i++) {
    const a = pts[i], b = pts[i + 1];
    const d = segDist(x, y, a[0], a[1], b[0], b[1]);
    if (d < best) best = d;
    if (best === 0) return 0;
  }
  if (pts.length === 1) best = Math.hypot(x - pts[0][0], y - pts[0][1]);
  return best;
}

function prepareRoads(roads) {
  const out = [];
  for (const r of roads || []) {
    const pts = r && r.pts;
    if (!Array.isArray(pts) || pts.length < 2) continue;
    let minx = Infinity, maxx = -Infinity, miny = Infinity, maxy = -Infinity;
    for (const p of pts) {
      if (p[0] < minx) minx = p[0];
      if (p[0] > maxx) maxx = p[0];
      if (p[1] < miny) miny = p[1];
      if (p[1] > maxy) maxy = p[1];
    }
    out.push({ pts, minx, maxx, miny, maxy, half: roadWidthFor(r) / 2 });
  }
  return out;
}

function clearancePrepared(x, y, prep) {
  const ox = Number(x), oy = Number(y);
  if (!Number.isFinite(ox) || !Number.isFinite(oy)) return 0;
  let best = Infinity;
  for (const r of prep) {
    const half = r.half;
    if (ox < r.minx - half || ox > r.maxx + half || oy < r.miny - half || oy > r.maxy + half) continue;
    const c = distanceToRoad(ox, oy, r.pts) - half;
    if (c < best) best = c;
  }
  return best;
}

export function roadClearance(x, y, roads) {
  return clearancePrepared(x, y, prepareRoads(roads));
}

// Drop every node that sits on or too close to a road ribbon. margin is extra
// metres past the asphalt edge (default 1.25 m so the model never clips a kerb).
export function filterOffRoadPlaces(nodes, roads, options = {}) {
  const margin = Number.isFinite(options.margin) ? Math.max(0, options.margin) : 1.25;
  const prep = prepareRoads(roads);
  return (Array.isArray(nodes) ? nodes : []).filter((n) => {
    if (!n || !Number.isFinite(Number(n.x)) || !Number.isFinite(Number(n.y))) return false;
    return clearancePrepared(Number(n.x), Number(n.y), prep) > margin;
  });
}

function pointInPolyFast(x, y, pts) {
  let inside = false;
  for (let i = 0, j = pts.length - 1; i < pts.length; j = i++) {
    const xi = pts[i][0], yi = pts[i][1], xj = pts[j][0], yj = pts[j][1];
    if ((yi > y) !== (yj > y) && x < ((xj - xi) * (y - yi)) / (yj - yi) + xi) inside = !inside;
  }
  return inside;
}

export function insideAnyFootprint(x, y, footprints, bboxes, pad = 0.6) {
  if (!Array.isArray(footprints) || footprints.length !== (bboxes ? bboxes.length : 0)) return false;
  for (let i = 0; i < footprints.length; i++) {
    const bb = bboxes[i], pts = footprints[i];
    if (!pts || pts.length < 3) continue;
    if (x < bb[0] - pad || x > bb[1] + pad || y < bb[2] - pad || y > bb[3] + pad) continue;
    if (pointInPolyFast(x, y, pts)) return true;
  }
  return false;
}

// Keep the off-road planned nodes, then top the list back up to `count` with
// safe roadside spots along the same route (checking road clearance, optional
// building/footprint blocker and spacing). Kinds are assigned in route order
// so the five loot models stay evenly mixed.
export function fillOffRoadPlaces(kept, roads, options = {}) {
  const count = Math.max(0, Math.min(30, options.count === undefined ? 10 : options.count | 0));
  const margin = Number.isFinite(options.margin) ? Math.max(0, options.margin) : 1.25;
  const spacing = Number.isFinite(options.spacing) && options.spacing > 0 ? options.spacing : 55;
  const kinds = Array.isArray(options.kinds) && options.kinds.length
    ? options.kinds : ['crate', 'fridge', 'toolbox', 'duffel', 'fuelcan'];
  const blocked = typeof options.isBlocked === 'function' ? options.isBlocked : () => false;
  const prep = prepareRoads(roads);
  const list = (Array.isArray(kept) ? kept : []).slice(0, count).map((n) => ({ x: Number(n.x), y: Number(n.y) }));
  const from = options.from, to = options.to;
  if (list.length < count && Array.isArray(from) && Array.isArray(to)) {
    const a = [Number(from[0]), Number(from[1])];
    const b = [Number(to[0]), Number(to[1])];
    if ([...a, ...b].every(Number.isFinite)) {
      const dx = b[0] - a[0], dy = b[1] - a[1];
      const segLen = Math.hypot(dx, dy) || 1e-9;
      const ux = dx / segLen, uy = dy / segLen;
      const offsets = [9.5, 12, 15, 18, 22, 26, 30];
      const minSep = spacing * 0.75;
      for (let along = Math.min(spacing, segLen * 0.2); along < segLen * 0.9 && list.length < count; along += spacing) {
        const px = a[0] + ux * along, py = a[1] + uy * along;
        for (const off of offsets) {
          if (list.length >= count) break;
          for (const side of [1, -1]) {
            const x = px - uy * off * side;
            const y = py + ux * off * side;
            if (!(clearancePrepared(x, y, prep) > margin)) continue;
            if (blocked(x, y)) continue;
            let nearOther = false;
            for (const p of list) {
              if (Math.hypot(p.x - x, p.y - y) < minSep) { nearOther = true; break; }
            }
            if (nearOther) continue;
            list.push({ x, y });
            break;
          }
        }
      }
      list.sort((p, q) => ((p.x - a[0]) * ux + (p.y - a[1]) * uy)
        - ((q.x - a[0]) * ux + (q.y - a[1]) * uy));
    }
  }
  return list.slice(0, count).map((p, i) => ({
    x: Number(p.x.toFixed(2)),
    y: Number(p.y.toFixed(2)),
    kind: kinds[i % kinds.length],
  }));
}
