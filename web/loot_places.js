// Scavenge loot rarity and safe surface placement (docs/LOOT_AND_BASE_DESIGN.md).
// Pure module: no THREE, no DOM, no game state, so Node can import it directly.
//
// The design tables use the survival stock names metal and cloth. The existing
// scavenge haul uses scrap (converted to metal 1:1) and meds (converted to
// cloth 1:1), so the bundles below keep those haul keys and convert through the
// existing HAUL_TO_BUILD map in web/game.js.

export const RARITY_ORDER = ['common', 'uncommon', 'rare'];
export const RARITY_LABEL = { common: 'Common', uncommon: 'Uncommon', rare: 'Rare' };

// Odds per place type, in RARITY_ORDER. Sorted rarest-first: rare, uncommon, common.
export const PLACE_RARITY = Object.freeze({
  container: [0.70, 0.25, 0.05],
  house: [0.55, 0.35, 0.10],
  shed: [0.45, 0.40, 0.15],
  wreck: [0.55, 0.35, 0.10],
});

// Loot kinds already in web/scavenge.js mapped to the design's place types.
export const KIND_PLACE = Object.freeze({
  crate: 'container',   // yard container
  duffel: 'container',  // yard container
  toolbox: 'shed',      // store / open shed
  fridge: 'house',      // house door cache
  fuelcan: 'wreck',     // vehicle wreck
});

// One bundle is rolled uniformly after the rarity roll. Keys match scavenge's
// INVENTORY_KEYS: wood, scrap, food, water, meds (cloth), parts.
export const RARITY_BUNDLES = Object.freeze({
  common: Object.freeze([
    Object.freeze({ wood: 3 }),
    Object.freeze({ scrap: 3 }),
    Object.freeze({ meds: 2 }),
    Object.freeze({ food: 1, water: 1 }),
  ]),
  uncommon: Object.freeze([
    Object.freeze({ wood: 5, meds: 1 }),
    Object.freeze({ scrap: 5, meds: 1 }),
    Object.freeze({ meds: 3, wood: 1 }),
    Object.freeze({ food: 2, water: 2 }),
  ]),
  rare: Object.freeze([
    Object.freeze({ parts: 2, scrap: 3 }),
    Object.freeze({ parts: 2, meds: 2 }),
    Object.freeze({ parts: 1, wood: 4, food: 2 }),
  ]),
});

function unit(rng) {
  const v = Number(typeof rng === 'function' ? rng() : Math.random());
  if (!Number.isFinite(v)) return 0;
  return Math.max(0, Math.min(0.999999, v));
}

export function rollRarity(place, rng = Math.random) {
  const odds = PLACE_RARITY[place] || PLACE_RARITY.container;
  const sum = odds.reduce((a, b) => a + b, 0) || 1;
  let r = unit(rng) * sum;
  for (let i = 0; i < odds.length; i++) {
    r -= odds[i];
    if (r < 0) return RARITY_ORDER[i];
  }
  return RARITY_ORDER[RARITY_ORDER.length - 1];
}

export function pickBundle(rarity, rng = Math.random) {
  const list = RARITY_BUNDLES[rarity] || RARITY_BUNDLES.common;
  const i = Math.min(list.length - 1, Math.floor(unit(rng) * list.length));
  return { ...list[i] };
}

export function bundleLabel(bundle) {
  return Object.entries(bundle || {}).map(([k, n]) => n + ' ' + k).join(', ');
}

// kind: scavenge node kind; place: optional explicit place type override.
export function rollLoot(kind, rng = Math.random, place) {
  const placeType = place && PLACE_RARITY[place] ? place : (KIND_PLACE[kind] || 'container');
  const rarity = rollRarity(placeType, rng);
  const bundle = pickBundle(rarity, rng);
  // Fuel cans always give fuel: the rarity tables cover wood, scrap, meds,
  // food, water and parts only. 1 can common, 2 uncommon or rare.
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
