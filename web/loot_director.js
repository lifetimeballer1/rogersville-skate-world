// Typed loot places, seeded rolls, pity/tilt, jackpots and broadcasts.
// Pure ES module: no THREE, no DOM, no storage. Node can import it directly.
// Contract: docs/SWARM_CONTRACTS.md §5.4. Lead owns game.js wiring and saves.
//
// Odds: each place kind has 4 rarity weights (common/uncommon/rare/legendary).
// visibleOdds() shows those percentages; pity adds a bounded rare/legendary
// boost after misses and prompts/search use the same adjusted table. A
// broadcast adds its bounded bonus and is consumed by the first search there.
// needs tilt: ctx.needs = { food, water, cloth } deficits 0..1 (0..100 also
// accepted); bundle weights rise by at most tilt.cap (0.25), never rarity odds.
// jackpot doubles the rolled bundle; key drops only emit key:found for RISK-MAP.

import {
  RESOURCE_IDS, RARITY_ORDER, RARITY_LABEL, PLACE_TYPES, ACCESS_TYPES,
  LOOT_KINDS, POI_IDS,
} from './ids.js';
import { hash32, streamRng } from './prng.js';
import {
  PLACE_RARITY, RARITY_BUNDLES, bundleLabel, roadWidthFor, distanceToRoad,
} from './loot_places.js';

export {
  RARITY_ORDER, RARITY_LABEL, PLACE_TYPES, ACCESS_TYPES, bundleLabel,
};
export const ACCESS = ACCESS_TYPES;

const KEY_POOL = POI_IDS.map((id) => 'key_' + id);

function oddsObjectFor(kind) {
  const arr = PLACE_RARITY[kind] || PLACE_RARITY.container;
  const out = {};
  RARITY_ORDER.forEach((r, i) => { out[r] = arr[i]; });
  return out;
}

// Embedded fallback for data/game/loot_tables.json. Missing data never breaks
// load; Lead may pass a fetched copy as opts.tables.
export const DEFAULT_TABLES = Object.freeze({
  version: 1,
  rarityOrder: [...RARITY_ORDER],
  rarityLabels: { ...RARITY_LABEL },
  odds: {
    container: oddsObjectFor('container'),
    house: oddsObjectFor('house'),
    store: oddsObjectFor('store'),
    shed: oddsObjectFor('shed'),
    wreck: oddsObjectFor('wreck'),
  },
  bundles: JSON.parse(JSON.stringify(RARITY_BUNDLES)),
  labels: {
    container: ['Yard container', 'Roadside tote'],
    house: ['House cache', 'Porch box'],
    store: ['Store back room', 'Stock crate'],
    shed: ['Shed toolbox', 'Work shed'],
    wreck: ['Wrecked car', 'Abandoned pickup'],
  },
  respawn: { container: 'dawn', wreck: 'dawn', house: 3, store: 3, shed: 3 },
  risk: { container: 1, wreck: 1, shed: 1, house: 2, store: 3 },
  noiseRadius: { container: 10, wreck: 12, shed: 12, house: 15, store: 18 },
  kindBonuses: { wreck: { fuel: 1 } },
  buildingTypes: {
    house: ['house', 'residential', 'apartment', 'dwelling', 'duplex', 'mobile_home'],
    store: ['commercial', 'retail', 'shop', 'store', 'office', 'restaurant', 'school', 'church', 'public', 'civic', 'bank', 'library'],
    shed: ['shed', 'garage', 'outbuilding', 'barn', 'warehouse', 'industrial'],
  },
  tilt: { resources: ['food', 'water', 'cloth'], perNeed: 0.25, maxPerNeed: 0.15, cap: 0.25 },
  pity: {
    rareThreshold: 6, rareBoostPerMiss: 0.02, rareMaxBoost: 0.15,
    legendaryThreshold: 25, legendaryBoostPerMiss: 0.004, legendaryMaxBoost: 0.04,
  },
  jackpot: { chance: 0.04, multiplier: 2 },
  keys: {
    chance: { common: 0, uncommon: 0.015, rare: 0.08, legendary: 0.35 },
    pool: KEY_POOL,
  },
  broadcast: { days: 1, rareBonus: 0.06, legendaryBonus: 0.02 },
  lock: { chance: 0.08, keyPool: KEY_POOL },
  roof: { minArea: 60, heightM: 3.2, maxRoofPlaces: 6 },
  spacingM: 35,
  baseSiteMin: 6,
  baseSiteRadiusM: 200,
});

// Travel beats on the 1295 -> Strip drive (3,715 m): searchable stops
// promoted from roadside scatter props so no stretch of the drive is dead
// time. Chainages ~480..3322 m, a stop every ~400-500 m. Coordinates are
// off-asphalt (road clearance > 1.25 m, guard-tested); kinds reuse the
// existing loot models. Reserved in the planner after the site guarantee,
// displacing only surplus downtown building-adjacent places. Ids are pinned
// so searched-state survives future coordinate nudges.
export const ROUTE_STOPS = Object.freeze([
  { id: 'route-stop-01', x: 487, y: -760, kind: 'shed', visualKind: 'toolbox', label: 'Roadside toolbox' },
  { id: 'route-stop-02', x: 712.9, y: -857.2, kind: 'shed', visualKind: 'toolbox', label: 'Roadside toolbox' },
  { id: 'route-stop-03', x: 1006, y: -871, kind: 'container', visualKind: 'crate', label: 'Roadside crate' },
  { id: 'route-stop-04', x: 1100, y: -975, kind: 'container', visualKind: 'duffel', label: 'Roadside duffel' },
  { id: 'route-stop-05', x: 1122, y: -1310, kind: 'wreck', visualKind: 'fuelcan', label: 'Abandoned pickup' },
  { id: 'route-stop-06', x: 1119, y: -1606, kind: 'container', visualKind: 'crate', label: 'Roadside crate' },
  { id: 'route-stop-07', x: 1127, y: -1850, kind: 'shed', visualKind: 'toolbox', label: 'Work shed' },
  { id: 'route-stop-08', x: 1376, y: -2001, kind: 'wreck', visualKind: 'fuelcan', label: 'Fuel cache' },
  { id: 'route-stop-09', x: 1704, y: -2108, kind: 'container', visualKind: 'duffel', label: 'Roadside duffel' },
  { id: 'route-stop-10', x: 1994, y: -2266, kind: 'container', visualKind: 'duffel', label: 'Roadside duffel' },
  { id: 'route-stop-11', x: 1891, y: -2481, kind: 'container', visualKind: 'crate', label: 'Roadside crate' },
].map(Object.freeze));

function clone(value) {
  return JSON.parse(JSON.stringify(value));
}

function normalizeTables(tables) {
  const t = tables && typeof tables === 'object' ? tables : {};
  const b = DEFAULT_TABLES;
  return {
    ...b, ...t,
    odds: { ...b.odds, ...(t.odds || {}) },
    bundles: { ...b.bundles, ...(t.bundles || {}) },
    labels: { ...b.labels, ...(t.labels || {}) },
    respawn: { ...b.respawn, ...(t.respawn || {}) },
    risk: { ...b.risk, ...(t.risk || {}) },
    noiseRadius: { ...b.noiseRadius, ...(t.noiseRadius || {}) },
    kindBonuses: { ...b.kindBonuses, ...(t.kindBonuses || {}) },
    tilt: { ...b.tilt, ...(t.tilt || {}) },
    pity: { ...b.pity, ...(t.pity || {}) },
    jackpot: { ...b.jackpot, ...(t.jackpot || {}) },
    keys: { ...b.keys, ...(t.keys || {}) },
    broadcast: { ...b.broadcast, ...(t.broadcast || {}) },
    lock: { ...b.lock, ...(t.lock || {}) },
    roof: { ...b.roof, ...(t.roof || {}) },
  };
}

function normalizeOdds(placeOrOdds, tables = DEFAULT_TABLES) {
  let raw = null;
  if (typeof placeOrOdds === 'string') {
    const table = tables.odds && tables.odds[placeOrOdds];
    if (table) raw = table;
    else if (PLACE_RARITY[placeOrOdds]) raw = PLACE_RARITY[placeOrOdds];
    else if (placeOrOdds === 'odds') raw = null;
  } else if (Array.isArray(placeOrOdds) || (placeOrOdds && typeof placeOrOdds === 'object')) {
    raw = placeOrOdds;
  }
  let arr;
  if (Array.isArray(raw)) {
    arr = RARITY_ORDER.map((_, i) => Math.max(0, Number(raw[i]) || 0));
  } else if (raw && typeof raw === 'object') {
    arr = RARITY_ORDER.map((r) => Math.max(0, Number(raw[r]) || 0));
  } else {
    arr = [...PLACE_RARITY.container];
  }
  let sum = arr.reduce((a, v) => a + v, 0);
  if (!(sum > 0)) arr = [...PLACE_RARITY.container];
  sum = arr.reduce((a, v) => a + v, 0);
  return arr.map((v) => v / sum);
}

// Percentages in tenths that sum to exactly 100.0. Uses largest-remainder so
// the display matches the odds table without rounding drift.
export function visibleOdds(placeOrOdds, tables = DEFAULT_TABLES) {
  const odds = normalizeOdds(placeOrOdds, tables);
  const exact = odds.map((v) => v * 1000);
  const tenths = exact.map((v) => Math.floor(v));
  let left = 1000 - tenths.reduce((a, v) => a + v, 0);
  const order = exact
    .map((v, i) => ({ i, frac: v - Math.floor(v) }))
    .sort((a, b) => (b.frac - a.frac) || (a.i - b.i));
  for (let k = 0; k < left && order.length; k++) tenths[order[k % order.length].i] += 1;
  return RARITY_ORDER.map((rarity, i) => ({ rarity, pct: tenths[i] / 10 }));
}

export function searchSecondsFor(flow) {
  const f = Math.max(1, Math.min(8, Number.isFinite(Number(flow)) ? Number(flow) : 1));
  return Math.max(0.22, 0.4 / (1 + 0.1 * (f - 1)));
}

function adjustOdds(base, state, tables, broadcastActive) {
  const out = base.slice();
  const p = tables.pity || {};
  const sinceRare = Math.max(0, Number(state && state.sinceRare) || 0);
  const sinceLeg = Math.max(0, Number(state && state.sinceLegendary) || 0);
  const rareBoost = sinceRare >= p.rareThreshold
    ? Math.min(Number(p.rareMaxBoost) || 0, Math.max(0, sinceRare - p.rareThreshold + 1) * (Number(p.rareBoostPerMiss) || 0))
    : 0;
  const legBoost = sinceLeg >= p.legendaryThreshold
    ? Math.min(Number(p.legendaryMaxBoost) || 0, Math.max(0, sinceLeg - p.legendaryThreshold + 1) * (Number(p.legendaryBoostPerMiss) || 0))
    : 0;
  const b = tables.broadcast || {};
  const bRare = broadcastActive ? (Number(b.rareBonus) || 0) : 0;
  const bLeg = broadcastActive ? (Number(b.legendaryBonus) || 0) : 0;
  out[2] = (out[2] || 0) + rareBoost + bRare;
  out[3] = (out[3] || 0) + legBoost + bLeg;
  let left = rareBoost + bRare + legBoost + bLeg;
  const takeCommon = Math.min(out[0], left);
  out[0] -= takeCommon;
  left -= takeCommon;
  if (left > 0) {
    const takeUncommon = Math.min(out[1], left);
    out[1] -= takeUncommon;
    left -= takeUncommon;
  }
  const sum = out.reduce((a, v) => a + Math.max(0, v), 0) || 1;
  return out.map((v) => Math.max(0, v) / sum);
}

function rollRarityFromOdds(odds, rng) {
  const total = odds.reduce((a, v) => a + v, 0) || 1;
  let r = rng.next() * total;
  for (let i = 0; i < odds.length; i++) {
    r -= odds[i];
    if (r < 0) return RARITY_ORDER[i];
  }
  for (let i = odds.length - 1; i >= 0; i--) if (odds[i] > 0) return RARITY_ORDER[i];
  return 'common';
}

function normalizeBundle(raw) {
  const out = {};
  if (!raw || typeof raw !== 'object') return out;
  for (const id of RESOURCE_IDS) {
    if (id === 'chits') continue; // loot bundles give stock resources, not currency
    const n = Math.round(Number(raw[id]));
    if (Number.isFinite(n) && n > 0) out[id] = n;
  }
  return out;
}

function needsDeficits(needs, tables) {
  const deficit = {};
  if (!needs || typeof needs !== 'object') return deficit;
  const t = tables.tilt || {};
  const resources = Array.isArray(t.resources) && t.resources.length
    ? t.resources : ['food', 'water', 'cloth'];
  for (const res of resources) {
    let d = Number(needs[res]);
    if (!Number.isFinite(d)) continue;
    if (d > 1) d /= 100; // accept a 0..100 meter too
    deficit[res] = Math.max(0, Math.min(1, d));
  }
  return deficit;
}

function pickBundleWithTilt(rarity, placeKind, needs, rng, tables) {
  const list = (tables.bundles && tables.bundles[rarity]) || RARITY_BUNDLES[rarity] || RARITY_BUNDLES.common;
  const t = tables.tilt || {};
  const cap = Math.max(0, Number(t.cap) || 0);
  const perNeed = Math.max(0, Number(t.perNeed) || 0);
  const maxPerNeed = Math.max(0, Number(t.maxPerNeed) || perNeed);
  const deficits = needsDeficits(needs, tables);
  const weights = [];
  let boostUsed = 0;
  for (const bundle of list) {
    let boost = 0;
    for (const [res, d] of Object.entries(deficits)) {
      if (d > 0 && Number(bundle[res]) > 0) boost += Math.min(maxPerNeed, d * perNeed);
    }
    boost = Math.min(cap, boost);
    boostUsed = Math.max(boostUsed, boost);
    weights.push(1 + boost);
  }
  const total = weights.reduce((a, v) => a + v, 0) || 1;
  let r = rng.next() * total;
  let idx = list.length - 1;
  for (let i = 0; i < list.length; i++) {
    r -= weights[i];
    if (r < 0) { idx = i; break; }
  }
  const bundle = normalizeBundle(list[idx]);
  const bonus = tables.kindBonuses && tables.kindBonuses[placeKind];
  if (bonus && typeof bonus === 'object') {
    for (const [res, n] of Object.entries(bonus)) {
      if (RESOURCE_IDS.includes(res) && res !== 'chits') {
        const add = Math.round(Number(n));
        if (Number.isFinite(add) && add > 0) bundle[res] = (bundle[res] || 0) + add;
      }
    }
  }
  return { bundle, boostUsed: Math.min(cap, boostUsed) };
}

// ------------------------------------------------------------ place planning

function asPoly(v) {
  if (!Array.isArray(v) || v.length < 3) return null;
  if (!Array.isArray(v[0]) || v[0].length < 2) return null;
  const out = [];
  for (const p of v) {
    const x = Number(p[0]), y = Number(p[1]);
    if (!Number.isFinite(x) || !Number.isFinite(y)) return null;
    out.push([x, y]);
  }
  return out;
}

function buildingKindHint(raw) {
  if (!raw || Array.isArray(raw) || typeof raw !== 'object') return null;
  const k = String(raw.kind || raw.building || '').toLowerCase();
  const nm = String(raw.name || '').toLowerCase();
  if (/(shed|garage|outbuilding|barn|warehouse|industrial)/.test(k) || /(shed|garage|outbuilding|barn|warehouse)/.test(nm)) return 'shed';
  if (/(house|residential|apartment|dwelling|duplex|mobile_home)/.test(k)) return 'house';
  if (/(commercial|retail|shop|store|office|restaurant|school|church|public|civic|bank|library)/.test(k)
      || /(store|market|shop|bank|hall|library|school|church|station|clinic|diner|grill|pharmacy|hardware)/.test(nm)) return 'store';
  return null;
}

function polyFromBuilding(raw) {
  if (!raw) return null;
  if (Array.isArray(raw)) return asPoly(raw);
  if (typeof raw !== 'object') return null;
  return asPoly(raw.poly) || asPoly(raw.pts) || asPoly(raw.footprint) || asPoly(raw.polygon)
    || asPoly(raw.polygon_m) || asPoly(raw.corners) || asPoly(raw.geom);
}

function bboxOf(poly) {
  let minX = Infinity, minY = Infinity, maxX = -Infinity, maxY = -Infinity;
  for (const p of poly) {
    if (p[0] < minX) minX = p[0];
    if (p[0] > maxX) maxX = p[0];
    if (p[1] < minY) minY = p[1];
    if (p[1] > maxY) maxY = p[1];
  }
  return [minX, minY, maxX, maxY];
}

function polyStats(poly) {
  let area2 = 0, cx = 0, cy = 0;
  for (let i = 0; i < poly.length; i++) {
    const a = poly[i], b = poly[(i + 1) % poly.length];
    area2 += a[0] * b[1] - b[0] * a[1];
    cx += (a[0] + b[0]) * (a[0] * b[1] - b[0] * a[1]);
    cy += (a[1] + b[1]) * (a[0] * b[1] - b[0] * a[1]);
  }
  const area = Math.abs(area2) / 2;
  if (Math.abs(area2) > 1e-9) {
    cx = cx / (3 * area2);
    cy = cy / (3 * area2);
  } else {
    cx = poly.reduce((s, p) => s + p[0], 0) / poly.length;
    cy = poly.reduce((s, p) => s + p[1], 0) / poly.length;
  }
  return { area, cx, cy, bbox: bboxOf(poly) };
}

function pointInPoly(x, y, poly) {
  let inside = false;
  for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) {
    const xi = poly[i][0], yi = poly[i][1], xj = poly[j][0], yj = poly[j][1];
    if ((yi > y) !== (yj > y) && x < ((xj - xi) * (y - yi)) / (yj - yi) + xi) inside = !inside;
  }
  return inside;
}

function normBounds(b) {
  if (!b) return null;
  let minX, minY, maxX, maxY;
  if (Array.isArray(b) && b.length === 4) {
    minX = Number(b[0]); minY = Number(b[1]); maxX = Number(b[2]); maxY = Number(b[3]);
  } else if (typeof b === 'object') {
    minX = Number(b.minX ?? b.west ?? b.x0);
    minY = Number(b.minY ?? b.south ?? b.y0);
    maxX = Number(b.maxX ?? b.east ?? b.x1);
    maxY = Number(b.maxY ?? b.north ?? b.y1);
  }
  if (![minX, minY, maxX, maxY].every(Number.isFinite)) return null;
  return { minX: Math.min(minX, maxX), maxX: Math.max(minX, maxX), minY: Math.min(minY, maxY), maxY: Math.max(minY, maxY) };
}

function normPolys(input) {
  const out = [];
  const list = Array.isArray(input) ? input
    : (input && Array.isArray(input.polygons) ? input.polygons : (input && Array.isArray(input.records) ? input.records : []));
  for (const item of list) {
    const poly = Array.isArray(item) ? asPoly(item) : asPoly(item && (item.poly || item.pts || item.polygon || item.polygon_m || item.geom));
    if (poly) out.push({ poly, bbox: bboxOf(poly) });
  }
  return out;
}

function inPolys(x, y, polys, pad = 0) {
  for (const w of polys) {
    const b = w.bbox;
    if (x < b[0] - pad || x > b[2] + pad || y < b[1] - pad || y > b[3] + pad) continue;
    if (pointInPoly(x, y, w.poly)) return true;
  }
  return false;
}

function prepRoads(roads) {
  const out = [];
  const roadList = Array.isArray(roads) ? roads : (roads && Array.isArray(roads.records) ? roads.records : []);
  for (const r of roadList) {
    const pts = r && (r.pts || r.geom);
    if (!Array.isArray(pts) || pts.length < 2) continue;
    let minx = Infinity, maxx = -Infinity, miny = Infinity, maxy = -Infinity;
    let ok = true;
    for (const p of pts) {
      if (!Array.isArray(p) || !Number.isFinite(Number(p[0])) || !Number.isFinite(Number(p[1]))) { ok = false; break; }
      const x = Number(p[0]), y = Number(p[1]);
      if (x < minx) minx = x; if (x > maxx) maxx = x;
      if (y < miny) miny = y; if (y > maxy) maxy = y;
    }
    if (!ok) continue;
    out.push({
      pts: pts.map((p) => [Number(p[0]), Number(p[1])]),
      minx, maxx, miny, maxy,
      half: roadWidthFor(r) / 2,
    });
  }
  return out;
}

function clearanceFast(x, y, prep) {
  let best = Infinity;
  for (const r of prep) {
    const half = r.half;
    if (x < r.minx - half || x > r.maxx + half || y < r.miny - half || y > r.maxy + half) continue;
    const c = distanceToRoad(x, y, r.pts) - half;
    if (c < best) best = c;
  }
  return best;
}

function siteCenter(s) {
  if (!s) return null;
  if (Array.isArray(s)) return s.length >= 2 && Number.isFinite(Number(s[0])) && Number.isFinite(Number(s[1]))
    ? { x: Number(s[0]), y: Number(s[1]) } : null;
  if (Array.isArray(s.centre_m) && s.centre_m.length >= 2) return { x: Number(s.centre_m[0]), y: Number(s.centre_m[1]) };
  if (Array.isArray(s.center_m) && s.center_m.length >= 2) return { x: Number(s.center_m[0]), y: Number(s.center_m[1]) };
  if (s.center && typeof s.center === 'object') return siteCenter(s.center);
  if (Number.isFinite(Number(s.x)) && Number.isFinite(Number(s.y))) return { x: Number(s.x), y: Number(s.y) };
  const poly = asPoly(s.polygon_m) || asPoly(s.poly) || asPoly(s.pts);
  if (poly) { const st = polyStats(poly); return { x: st.cx, y: st.cy }; }
  return null;
}

function buildContext({ buildings, roads, cars, water, bounds, baseSites, seed, groundHeight, max, tables }) {
  const limit = Math.max(0, Math.min(60, Number.isFinite(Number(max)) ? Math.round(Number(max)) : 60));
  const roadPrep = prepRoads(roads);
  const waterPolys = normPolys(water);
  const box = normBounds(bounds);
  const buildingRecs = [];
  const buildingInput = Array.isArray(buildings) ? buildings : (buildings && Array.isArray(buildings.records) ? buildings.records : []);
  buildingInput.forEach((raw, index) => {
    const poly = polyFromBuilding(raw);
    if (!poly) return;
    const st = polyStats(poly);
    let height = null;
    if (raw && !Array.isArray(raw) && typeof raw === 'object') {
      const hv = raw.height ?? raw.height_m ?? raw.roofHeight;
      if (Number.isFinite(Number(hv))) height = Math.max(1, Number(hv));
      else if (Number.isFinite(Number(raw.levels)) && Number(raw.levels) > 0) height = Math.max(1, Number(raw.levels) * 2.8);
    }
    const kindHint = buildingKindHint(raw);
    buildingRecs.push({ index, raw, poly, area: st.area, cx: st.cx, cy: st.cy, bbox: st.bbox, height, kindHint });
  });
  const carPoints = [];
  for (const raw of Array.isArray(cars) ? cars : []) {
    if (!raw) continue;
    if (Array.isArray(raw) && raw.length >= 2 && Number.isFinite(Number(raw[0])) && Number.isFinite(Number(raw[1]))) {
      carPoints.push({ x: Number(raw[0]), y: Number(raw[1]) });
      continue;
    }
    if (Number.isFinite(Number(raw.x)) && Number.isFinite(Number(raw.y))) {
      carPoints.push({ x: Number(raw.x), y: Number(raw.y) });
      continue;
    }
    const poly = polyFromBuilding(raw);
    if (poly) { const st = polyStats(poly); carPoints.push({ x: st.cx, y: st.cy }); }
  }
  const sites = [];
  const siteInput = Array.isArray(baseSites) ? baseSites : (baseSites && Array.isArray(baseSites.sites) ? baseSites.sites : []);
  siteInput.forEach((raw, index) => {
    const c = siteCenter(raw);
    if (c) sites.push({ id: (raw && raw.id) ? String(raw.id) : 'site-' + index, x: c.x, y: c.y });
  });
  return { limit, roadPrep, waterPolys, box, buildingRecs, carPoints, sites, seed, groundHeight, tables };
}

function planLootPlacesInternal(opts = {}) {
  const tables = normalizeTables(opts.tables);
  const ctx = buildContext({
    buildings: opts.buildings, roads: opts.roads, cars: opts.cars, water: opts.water,
    bounds: opts.bounds, baseSites: opts.baseSites, seed: opts.seed,
    groundHeight: opts.groundHeight, max: opts.max, tables,
  });
  const seed = Number.isFinite(Number(opts.seed)) ? (Number(opts.seed) >>> 0) : 1;
  const spacing = Math.max(0, Number(tables.spacingM) || 35);
  if (ctx.limit <= 0) return [];
  const placed = [];
  const usedIds = new Set();

  function withinBounds(x, y) {
    if (!ctx.box) return true;
    return x >= ctx.box.minX && x <= ctx.box.maxX && y >= ctx.box.minY && y <= ctx.box.maxY;
  }

  function inBuilding(x, y, pad = 0.8) {
    for (const b of ctx.buildingRecs) {
      const bb = b.bbox;
      if (x < bb[0] - pad || x > bb[2] + pad || y < bb[1] - pad || y > bb[3] + pad) continue;
      if (pointInPoly(x, y, b.poly)) return true;
    }
    return false;
  }

  function validGround(x, y) {
    if (!Number.isFinite(x) || !Number.isFinite(y)) return false;
    if (!withinBounds(x, y)) return false;
    if (clearanceFast(x, y, ctx.roadPrep) <= 1.25) return false;
    if (inBuilding(x, y, 0.8)) return false;
    if (inPolys(x, y, ctx.waterPolys, 0.8)) return false;
    if (typeof ctx.groundHeight === 'function') {
      try {
        const h = [
          ctx.groundHeight(x, y), ctx.groundHeight(x + 1.1, y), ctx.groundHeight(x - 1.1, y),
          ctx.groundHeight(x, y + 1.1), ctx.groundHeight(x, y - 1.1),
        ].map(Number).filter(Number.isFinite);
        if (h.length && Math.max(...h) - Math.min(...h) > 0.9) return false;
      } catch (e) { /* missing ground data never rejects a spot */ }
    }
    return true;
  }

  function makePlace(kind, x, y, extra = {}, allowRoofFootprint = false) {
    if (!PLACE_TYPES.includes(kind) || placed.length >= ctx.limit) return null;
    if (!Number.isFinite(x) || !Number.isFinite(y)) return null;
    const rx = Math.round(x * 10) / 10;
    const ry = Math.round(y * 10) / 10;
    if (!withinBounds(rx, ry)) return null;
    if (inPolys(rx, ry, ctx.waterPolys, 0.8)) return null;
    if (!extra.access || extra.access !== 'roof') {
      if (!validGround(rx, ry)) return null;
    }
    for (const p of placed) {
      if (Math.hypot(p.x - rx, p.y - ry) < spacing) return null;
    }
    const id = extra.id ? String(extra.id)
      : kind + ':' + hash32(kind, rx.toFixed(1), ry.toFixed(1)).toString(16).padStart(8, '0');
    if (usedIds.has(id)) return null;
    const risk = Math.max(1, Math.min(3, Math.round(Number((tables.risk && tables.risk[kind]) || 1) + (extra.access === 'roof' ? 1 : 0))));
    const noiseRadius = Math.max(1, Number((tables.noiseRadius && tables.noiseRadius[kind]) || 12));
    let respawn = tables.respawn && tables.respawn[kind];
    if (respawn !== 'dawn') respawn = Math.max(1, Math.round(Number(respawn) || 3));
    let locked = null;
    if ((kind === 'store' || kind === 'house') && !extra.noLock) {
      const chance = Math.max(0, Math.min(1, Number(tables.lock && tables.lock.chance) || 0));
      const h = hash32(seed, 'lock', kind, rx.toFixed(1), ry.toFixed(1));
      if (chance > 0 && (h % 10000) / 10000 < chance) {
        const pool = (tables.lock && Array.isArray(tables.lock.keyPool) && tables.lock.keyPool.length)
          ? tables.lock.keyPool : KEY_POOL;
        const keyId = pool[hash32(seed, 'key', kind, rx.toFixed(1), ry.toFixed(1)) % pool.length];
        locked = { keyId };
      }
    }
    const place = {
      id, kind,
      x: Math.round(rx * 100) / 100,
      y: Math.round(ry * 100) / 100,
      access: extra.access === 'roof' ? 'roof' : 'ground',
      risk, noiseRadius, respawn,
      locked,
      odds: oddsObjectFor(kind),
    };
    if (Number.isFinite(Number(extra.buildingIndex))) place.buildingIndex = Number(extra.buildingIndex);
    if (extra.roofHeight !== undefined && Number.isFinite(Number(extra.roofHeight))) place.roofHeight = Math.round(Number(extra.roofHeight) * 100) / 100;
    if (extra.label) place.label = String(extra.label);
    if (extra.visualKind) place.visualKind = String(extra.visualKind);
    usedIds.add(id);
    placed.push(place);
    return place;
  }

  function countNear(site) {
    const radius = Number(tables.baseSiteRadiusM) || 200;
    let n = 0;
    for (const p of placed) if (Math.hypot(p.x - site.x, p.y - site.y) <= radius) n += 1;
    return n;
  }

  // 0. Guarantee a first loot cache within 50 m of the entrance spawn, so
  // the guided "Find a loot spot" step teaches searching immediately
  // instead of after a 242 m empty ride. Rings outward from spawn; first
  // valid ground spot wins. No lock, low risk.
  const ent = opts.entrance;
  const entPt = Array.isArray(ent) ? { x: Number(ent[0]), y: Number(ent[1]) }
    : (ent && Number.isFinite(Number(ent.x)) && Number.isFinite(Number(ent.y))
      ? { x: Number(ent.x), y: Number(ent.y) } : null);
  if (entPt && Number.isFinite(entPt.x) && Number.isFinite(entPt.y)) {
    let done = false;
    for (const rad of [14, 20, 26, 32, 38, 44, 48]) {
      if (done) break;
      for (let k = 0; k < 24 && !done; k++) {
        const ang = (k / 24) * Math.PI * 2 + (hash32(seed, 'entrance') % 360) * Math.PI / 180;
        const x = entPt.x + Math.cos(ang) * rad;
        const y = entPt.y + Math.sin(ang) * rad;
        if (makePlace('container', x, y, { noLock: true, label: 'First cache' })) done = true;
      }
    }
  }

  // 0.5 F15: fixed places with an explicit risk (the risk-2 cache on the
  // spawn -> 1205 walk). Explicit risk / noiseRadius / label are honoured;
  // the spots are validated like any ground place, no lock, no spacing claim.
  for (const fx of Array.isArray(opts.fixedPlaces) ? opts.fixedPlaces : []) {
    if (!fx || typeof fx !== 'object' || !fx.id || placed.length >= ctx.limit) continue;
    const rx = Math.round(Number(fx.x) * 10) / 10;
    const ry = Math.round(Number(fx.y) * 10) / 10;
    if (!Number.isFinite(rx) || !Number.isFinite(ry)) continue;
    if (!validGround(rx, ry)) continue;
    const id = String(fx.id);
    if (usedIds.has(id)) continue;
    const kind = PLACE_TYPES.includes(fx.kind) ? fx.kind : 'container';
    const place = {
      id, kind, x: rx, y: ry, access: 'ground',
      risk: Math.max(1, Math.min(5, Math.round(Number(fx.risk) || 1))),
      noiseRadius: Math.max(1, Number(fx.noiseRadius) || 12),
      respawn: fx.respawn === undefined ? (tables.respawn[kind] ?? 3) : fx.respawn,
      locked: null,
      odds: oddsObjectFor(kind),
      fixed: true,
    };
    if (fx.label) place.label = String(fx.label);
    if (fx.visualKind) place.visualKind = String(fx.visualKind);
    usedIds.add(id);
    placed.push(place);
  }

  // 1. Guarantee roof access places on eligible buildings first.
  const roof = tables.roof || {};
  const roofCandidates = ctx.buildingRecs
    .filter((b) => b.area >= (Number(roof.minArea) || 60))
    .sort((a, b) => (b.area - a.area) || (a.index - b.index));
  const roofLimit = Math.min(Math.max(0, Math.round(Number(roof.maxRoofPlaces) || 0)), ctx.limit);
  let roofCount = 0;
  for (const b of roofCandidates) {
    if (roofCount >= roofLimit) break;
    const kind = b.kindHint || (b.area >= 160 ? 'store' : 'house');
    const p = makePlace(kind, b.cx, b.cy, {
      access: 'roof',
      buildingIndex: b.index,
      roofHeight: b.height || Number(roof.heightM) || 3.2,
    }, true);
    if (p) roofCount += 1;
  }

  // 2. Seeded roadside/yards fallback: at least 6 places within 200 m of every
  // base site, reserving room for that minimum even at the default max 60.
  const siteMin = Math.max(1, Math.round(Number(tables.baseSiteMin) || 6));
  const fallbackKinds = ['container', 'shed', 'wreck', 'container', 'shed', 'container'];
  for (let si = 0; si < ctx.sites.length; si++) {
    const site = ctx.sites[si];
    const rng = streamRng(seed, 'site', site.id || si);
    let guard = 0;
    for (let ring = 0; ring < 28 && countNear(site) < siteMin && placed.length < ctx.limit && guard < 1200; ring++) {
      const baseR = 20 + ring * 6.6;
      const nAngles = 24;
      for (let k = 0; k < nAngles && countNear(site) < siteMin && placed.length < ctx.limit && guard < 1200; k++) {
        guard += 1;
        const angle = ((k + rng.next() * 0.45) / nAngles) * Math.PI * 2 + (hash32(seed, site.id, 'a') % 360) * Math.PI / 180;
        const radius = Math.min(198, baseR * (0.94 + rng.next() * 0.12));
        const x = site.x + Math.cos(angle) * radius;
        const y = site.y + Math.sin(angle) * radius;
        const kind = fallbackKinds[countNear(site) % fallbackKinds.length];
        makePlace(kind, x, y, { noLock: true });
      }
    }
  }

  // 2.5 Reserve route-corridor travel beats (opts.routeStops) after the
  // site guarantee, before building-adjacent fill: they displace only the
  // surplus downtown tail, every site keeps its minimum. Invalid/off-road
  // stops are skipped by makePlace's ground checks, never forced.
  for (const stop of Array.isArray(opts.routeStops) ? opts.routeStops : []) {
    if (placed.length >= ctx.limit) break;
    if (!stop) continue;
    makePlace(stop.kind || 'container', Number(stop.x), Number(stop.y),
      { noLock: true, id: stop.id, visualKind: stop.visualKind,
        label: stop.label || 'Roadside cache' });
  }

  // 3. Ground places beside buildings, one per building where possible.
  for (const b of ctx.buildingRecs) {
    if (placed.length >= ctx.limit) break;
    const kind = b.kindHint || (b.area >= 160 ? 'store' : (b.area >= 55 ? 'house' : 'shed'));
    const hw = (b.bbox[2] - b.bbox[0]) / 2;
    const hd = (b.bbox[3] - b.bbox[1]) / 2;
    const dirs = [[1, 0], [-1, 0], [0, 1], [0, -1], [0.7, 0.7], [-0.7, 0.7], [0.7, -0.7], [-0.7, -0.7]];
    let done = false;
    for (const [dx, dy] of dirs) {
      if (done || placed.length >= ctx.limit) break;
      for (const gap of [3.2, 5.5]) {
        if (done || placed.length >= ctx.limit) break;
        const x = b.cx + dx * (hw + gap);
        const y = b.cy + dy * (hd + gap);
        const p = makePlace(kind, x, y, { buildingIndex: b.index });
        if (p) done = true;
      }
    }
  }

  // 4. Vehicle wrecks.
  for (const car of ctx.carPoints) {
    if (placed.length >= ctx.limit) break;
    let done = false;
    for (const rad of [3.2, 5.0, 7.0, 9.0]) {
      for (let k = 0; k < 8 && !done && placed.length < ctx.limit; k++) {
        const a = k * Math.PI / 4 + (hash32(seed, 'car', car.x.toFixed(1), car.y.toFixed(1)) % 360) * Math.PI / 180;
        const p = makePlace('wreck', car.x + Math.cos(a) * rad, car.y + Math.sin(a) * rad, { noLock: true });
        if (p) done = true;
      }
      if (done) break;
    }
  }

  // 5. Fill leftover slots with extra seeded roadside containers/sheds.
  if (placed.length < ctx.limit && ctx.sites.length) {
    let si = 0;
    let guard = 0;
    while (placed.length < ctx.limit && guard < 2400) {
      guard += 1;
      const site = ctx.sites[si % ctx.sites.length];
      si += 1;
      const rng = streamRng(seed, 'fill', site.id, guard);
      const angle = rng.next() * Math.PI * 2;
      const radius = 28 + rng.next() * 168;
      makePlace(guard % 2 ? 'container' : 'shed', site.x + Math.cos(angle) * radius, site.y + Math.sin(angle) * radius, { noLock: true });
    }
  }

  return placed.slice().sort((a, b) => (a.id < b.id ? -1 : a.id > b.id ? 1 : 0));
}

export function planLootPlaces(opts = {}) {
  try { return planLootPlacesInternal(opts); }
  catch (e) { return []; }
}

// ------------------------------------------------------------- director -----

function isBroadcastActive(state, placeId, day, tables) {
  const b = state && state.broadcast;
  if (!b || !b.placeId || b.placeId !== placeId) return false;
  const expires = Number.isFinite(Number(b.expiresDay)) ? Number(b.expiresDay) : day;
  return day <= expires;
}

function respawnDaysFor(place, tables) {
  const raw = tables.respawn && tables.respawn[place.kind] !== undefined
    ? tables.respawn[place.kind] : (place.respawn !== undefined ? place.respawn : 3);
  if (raw === 'dawn') return 1;
  return Math.max(1, Math.round(Number(raw) || 3));
}

function fail(reason, message) {
  return { ok: false, reason, message };
}

export function createLootDirector(opts = {}) {
  const seed = Number.isFinite(Number(opts.seed)) ? (Number(opts.seed) >>> 0) : 1;
  const tables = normalizeTables(opts.tables);
  const onEvent = typeof opts.onEvent === 'function' ? opts.onEvent : null;
  let currentDay = Math.max(1, Math.round(Number(opts.day) || 1));

  const places = [];
  const byId = new Map();
  for (const raw of Array.isArray(opts.places) ? opts.places : []) {
    if (!raw || typeof raw !== 'object' || typeof raw.id !== 'string' || !raw.id) continue;
    if (!Number.isFinite(Number(raw.x)) || !Number.isFinite(Number(raw.y))) continue;
    const kind = PLACE_TYPES.includes(raw.kind) ? raw.kind : 'container';
    const copy = {
      ...raw,
      id: raw.id,
      kind,
      x: Number(raw.x),
      y: Number(raw.y),
      access: raw.access === 'roof' ? 'roof' : raw.access === 'interior' ? 'interior' : 'ground',
      risk: Math.max(1, Math.min(5, Math.round(Number(raw.risk) || 1))),
      noiseRadius: Math.max(1, Number(raw.noiseRadius) || 12),
      respawn: raw.respawn === undefined ? (tables.respawn[kind] ?? 3) : raw.respawn,
      locked: raw.locked && typeof raw.locked === 'object' && raw.locked.keyId ? { keyId: String(raw.locked.keyId) } : null,
      roofHeight: Number.isFinite(Number(raw.roofHeight)) ? Number(raw.roofHeight) : undefined,
    };
    if (byId.has(copy.id)) continue;
    places.push(copy);
    byId.set(copy.id, copy);
  }

  const state = {
    searched: {},
    discovered: [],
    pity: { sinceRare: 0, sinceLegendary: 0, total: 0 },
    tilt: { day: currentDay, boost: 0 },
    broadcast: { day: currentDay, placeId: null, expiresDay: currentDay },
  };

  function emit(events, type, data) {
    const payload = { ...(data || {}) };
    const ev = { type, ...payload };
    events.push(ev);
    if (onEvent) {
      try { onEvent(type, payload); } catch (e) { /* callbacks never break a search */ }
    }
    return ev;
  }

  function getPlace(id) {
    const p = byId.get(String(id));
    return p ? { ...p, locked: p.locked ? { ...p.locked } : null } : null;
  }

  function labelFor(place) {
    if (place.label) return String(place.label);
    const list = tables.labels && tables.labels[place.kind];
    if (Array.isArray(list) && list.length) {
      return String(list[hash32(place.id, 'label') % list.length]);
    }
    return place.kind;
  }

  function isPlaceEmpty(id, day) {
    const refill = state.searched[id];
    return refill !== undefined && day < Number(refill);
  }

  function baseOddsFor(place) {
    const table = tables.odds && tables.odds[place.kind];
    if (table) return normalizeOdds(table, tables);
    if (place.odds) return normalizeOdds(place.odds, tables);
    return normalizeOdds(place.kind, tables);
  }

  function adjustedFor(place, day, broadcastActive) {
    return adjustOdds(baseOddsFor(place), state.pity, tables, broadcastActive);
  }

  function markDiscovered(id) {
    if (!state.discovered.includes(id)) {
      state.discovered.push(id);
      if (state.discovered.length > 200) state.discovered = state.discovered.slice(-200);
      return true;
    }
    return false;
  }

  function listPlaces() {
    return places.map((p) => {
      const refill = state.searched[p.id];
      return {
        ...p,
        locked: p.locked ? { ...p.locked } : null,
        empty: refill !== undefined && currentDay < Number(refill),
        refillDay: refill !== undefined ? Number(refill) : null,
      };
    });
  }

  function syncPlaces(nextPlaces) {
    const keep = new Set();
    for (const raw of Array.isArray(nextPlaces) ? nextPlaces : []) {
      if (raw && typeof raw.id === 'string') keep.add(raw.id);
    }
    if (keep.size) {
      for (let i = places.length - 1; i >= 0; i--) {
        const id = places[i] && places[i].id;
        if (!id || keep.has(id)) continue;
        places.splice(i, 1);
        byId.delete(id);
      }
    }
    for (const raw of Array.isArray(nextPlaces) ? nextPlaces : []) {
      if (!raw || typeof raw.id !== 'string') continue;
      const cur = byId.get(raw.id);
      if (cur) {
        if (Number.isFinite(Number(raw.x))) cur.x = Number(raw.x);
        if (Number.isFinite(Number(raw.y))) cur.y = Number(raw.y);
        if (raw.access === 'roof' || raw.access === 'interior' || raw.access === 'ground') cur.access = raw.access;
        if (raw.label) cur.label = String(raw.label);
        if (Number.isFinite(Number(raw.buildingIndex))) cur.buildingIndex = Number(raw.buildingIndex);
        if (raw.visualKind) cur.visualKind = raw.visualKind;
        if (raw.lootTheme) cur.lootTheme = raw.lootTheme;
        if (raw.container) cur.container = raw.container;
        if (raw.guaranteeLockpick) cur.guaranteeLockpick = true;
        continue;
      }
      if (!Number.isFinite(Number(raw.x)) || !Number.isFinite(Number(raw.y))) continue;
      const kind = PLACE_TYPES.includes(raw.kind) ? raw.kind : 'container';
      const copy = {
        ...raw, id: raw.id, kind, x: Number(raw.x), y: Number(raw.y),
        access: raw.access === 'roof' ? 'roof' : raw.access === 'interior' ? 'interior' : 'ground',
        risk: Math.max(1, Math.min(5, Math.round(Number(raw.risk) || 1))),
        noiseRadius: Math.max(1, Number(raw.noiseRadius) || 12),
        respawn: raw.respawn === undefined ? (tables.respawn[kind] ?? 3) : raw.respawn,
        locked: raw.locked && raw.locked.keyId ? { keyId: String(raw.locked.keyId) } : null,
      };
      places.push(copy);
      byId.set(copy.id, copy);
    }
    return listPlaces();
  }

  function promptFor(id) {
    const p = getPlace(id);
    if (!p) return fail('unknown-place', 'That loot place is not on the map');
    markDiscovered(p.id);
    const activeB = isBroadcastActive(state, p.id, currentDay, tables);
    const oddsArr = adjustedFor(p, currentDay, activeB);
    const refill = state.searched[p.id];
    const empty = refill !== undefined && currentDay < Number(refill);
    let message = '';
    if (empty) message = 'Already searched — refills Day ' + Number(refill);
    else if (p.locked) message = 'Locked — needs ' + p.locked.keyId;
    else if (activeB) message = 'Broadcast drop — better odds';
    return {
      ok: true,
      placeId: p.id,
      label: labelFor(p),
      kind: p.kind,
      odds: visibleOdds(oddsArr, tables),
      noiseRadius: p.noiseRadius,
      access: p.access,
      locked: p.locked ? { ...p.locked } : null,
      ready: !empty && !p.locked,
      empty,
      refillDay: refill !== undefined ? Number(refill) : null,
      broadcast: activeB,
      message: message || undefined,
    };
  }

  function search(placeId, ctx = {}) {
    const events = [];
    const p = getPlace(placeId);
    if (!p) return { ...fail('unknown-place', 'That loot place is not on the map'), events };
    const day = Number.isFinite(Number(ctx.day)) ? Math.max(1, Math.round(Number(ctx.day))) : currentDay;
    currentDay = day;
    if (p.locked) {
      const keys = Array.isArray(ctx.keys) ? ctx.keys : [];
      if (!keys.includes(p.locked.keyId)) {
        return { ...fail('locked', 'Locked — needs ' + p.locked.keyId), events };
      }
    }
    const refill = state.searched[p.id];
    if (refill !== undefined && day < Number(refill)) {
      return { ...fail('empty', 'Already searched — refills Day ' + Number(refill)), events };
    }
    markDiscovered(p.id);
    const activeB = isBroadcastActive(state, p.id, day, tables);
    const oddsArr = adjustedFor(p, day, activeB);
    const searchCount = Number.isFinite(Number(ctx.searchCount))
      ? Math.max(0, Math.floor(Number(ctx.searchCount))) : state.pity.total;
    const rng = streamRng(seed, 'loot', p.id, day, searchCount);

    const rarity = rollRarityFromOdds(oddsArr, rng);
    const picked = pickBundleWithTilt(rarity, p.kind, ctx.needs, rng, tables);
    const bundle = picked.bundle;
    if (!Object.keys(bundle).length) bundle.wood = 1;

    let jackpot = false;
    const jp = tables.jackpot || {};
    const jpChance = Math.max(0, Math.min(1, Number(jp.chance) || 0));
    if (jpChance > 0 && rng.next() < jpChance) {
      jackpot = true;
      const mult = Math.max(1, Math.round(Number(jp.multiplier) || 2));
      for (const k of Object.keys(bundle)) bundle[k] = Math.max(1, Math.round(bundle[k] * mult));
    }

    let key = null;
    const keyChance = Number(tables.keys && tables.keys.chance && tables.keys.chance[rarity]) || 0;
    if (keyChance > 0 && rng.next() < keyChance) {
      const pool = (tables.keys && Array.isArray(tables.keys.pool) && tables.keys.pool.length)
        ? tables.keys.pool : KEY_POOL;
      const keyId = String(pool[rng.int(pool.length)]);
      const poiId = keyId.startsWith('key_') ? keyId.slice(4) : keyId;
      key = { keyId, poiId };
    }

    const days = respawnDaysFor(p, tables);
    const refillDay = day + days;
    state.searched[p.id] = refillDay;

    if (rarity === 'rare' || rarity === 'legendary') state.pity.sinceRare = 0;
    else state.pity.sinceRare = Math.min(100000, state.pity.sinceRare + 1);
    if (rarity === 'legendary') state.pity.sinceLegendary = 0;
    else state.pity.sinceLegendary = Math.min(100000, state.pity.sinceLegendary + 1);
    state.pity.total = Math.min(100000000, state.pity.total + 1);

    state.tilt = { day, boost: Math.max(0, Math.min(1, Number(picked.boostUsed) || 0)) };

    let broadcast = null;
    if (activeB) {
      broadcast = { day, placeId: p.id };
      state.broadcast = { day, placeId: null, expiresDay: day };
    }

    const label = (jackpot ? 'Jackpot! ' : '') + bundleLabel(bundle);
    const rarityLabel = RARITY_LABEL[rarity] || rarity;
    const oddsVisible = visibleOdds(oddsArr, tables);
    const found = {
      placeId: p.id,
      rarity,
      rarityLabel,
      bundle: { ...bundle },
      label,
      odds: oddsVisible,
      jackpot,
      key,
      broadcast,
    };
    emit(events, 'loot:searched', { placeId: p.id, day, rarity, bundle: { ...bundle }, label, jackpot });
    emit(events, 'loot:found', {
      placeId: p.id, rarity, rarityLabel, bundle: { ...bundle }, label, odds: oddsVisible, jackpot, key, broadcast,
    });
    if (jackpot) emit(events, 'loot:jackpot', { placeId: p.id, rarity, bundle: { ...bundle }, label });
    if (key) emit(events, 'key:found', { keyId: key.keyId, poiId: key.poiId });
    return { ok: true, found, refillDay, events };
  }

  function onDawn(day) {
    const events = [];
    const d = Number.isFinite(Number(day)) ? Math.max(1, Math.round(Number(day))) : Math.max(1, currentDay + 1);
    currentDay = d;
    const refilled = [];
    for (const [id, refill] of Object.entries(state.searched)) {
      if (Number(refill) <= d) {
        delete state.searched[id];
        if (byId.has(id)) refilled.push(id);
      }
    }
    refilled.sort();
    if (state.broadcast && Number(state.broadcast.expiresDay) < d) {
      state.broadcast = { day: d, placeId: null, expiresDay: d };
    }
    if (refilled.length) emit(events, 'loot:refill', { day: d, refilled });
    return { refilled, events };
  }

  function resetDay(day) {
    return onDawn(day);
  }

  function currentBroadcast(day = currentDay) {
    const d = Number.isFinite(Number(day)) ? Math.max(1, Math.round(Number(day))) : currentDay;
    if (!isBroadcastActive(state, state.broadcast && state.broadcast.placeId, d, tables)) return null;
    return {
      day: Number(state.broadcast.day) || d,
      placeId: state.broadcast.placeId,
      expiresDay: Number(state.broadcast.expiresDay) || d,
    };
  }

  function startBroadcast(day = currentDay, placeId) {
    const events = [];
    const d = Number.isFinite(Number(day)) ? Math.max(1, Math.round(Number(day))) : currentDay;
    currentDay = d;
    if (!places.length) return { ...fail('no-places', 'No loot places available for a broadcast drop'), events };
    let chosen = null;
    if (placeId !== undefined && placeId !== null) {
      chosen = byId.get(String(placeId)) || null;
      if (!chosen) return { ...fail('unknown-place', 'That loot place is not on the map'), events };
    } else {
      const rng = streamRng(seed, 'broadcast', d, state.pity.total);
      const candidates = places.filter((p) => !isPlaceEmpty(p.id, d) && !p.locked);
      const pool = candidates.length ? candidates : places;
      chosen = pool[rng.int(pool.length)];
    }
    const days = Math.max(1, Math.round(Number(tables.broadcast && tables.broadcast.days) || 1));
    const expiresDay = d + days;
    state.broadcast = { day: d, placeId: chosen.id, expiresDay };
    const broadcast = { day: d, placeId: chosen.id, expiresDay };
    emit(events, 'loot:broadcast-drop', { day: d, placeId: chosen.id, expiresDay });
    return { ok: true, broadcast, events };
  }

  function claimBroadcast(placeId, day = currentDay) {
    const d = Number.isFinite(Number(day)) ? Math.max(1, Math.round(Number(day))) : currentDay;
    const active = currentBroadcast(d);
    if (!active || active.placeId !== String(placeId)) {
      return fail('no-broadcast', 'No broadcast drop there right now');
    }
    state.broadcast = { day: d, placeId: null, expiresDay: d };
    return {
      ok: true,
      placeId: active.placeId,
      day: d,
      bonus: {
        rare: Number(tables.broadcast && tables.broadcast.rareBonus) || 0,
        legendary: Number(tables.broadcast && tables.broadcast.legendaryBonus) || 0,
      },
    };
  }

  function serialize() {
    return clone({
      version: 2,
      searched: state.searched,
      discovered: state.discovered,
      pity: state.pity,
      tilt: state.tilt,
      broadcast: state.broadcast,
    });
  }

  function load(slice) {
    if (!slice || typeof slice !== 'object') return { ok: true };
    if (slice.searched && typeof slice.searched === 'object') {
      const next = {};
      for (const [id, refill] of Object.entries(slice.searched)) {
        const n = Math.round(Number(refill));
        if (typeof id === 'string' && id && Number.isFinite(n) && n > 0) next[id] = n;
      }
      state.searched = next;
    }
    if (Array.isArray(slice.discovered)) {
      state.discovered = [...new Set(slice.discovered.filter((s) => typeof s === 'string' && s))].slice(-200);
    }
    if (slice.pity && typeof slice.pity === 'object') {
      const p = slice.pity;
      state.pity = {
        sinceRare: Math.max(0, Math.min(100000, Math.round(Number(p.sinceRare) || 0))),
        sinceLegendary: Math.max(0, Math.min(100000, Math.round(Number(p.sinceLegendary) || 0))),
        total: Math.max(0, Math.min(100000000, Math.round(Number(p.total) || 0))),
      };
    }
    if (slice.tilt && typeof slice.tilt === 'object') {
      const t = slice.tilt;
      let boost = Number(t.boost);
      if (!Number.isFinite(boost) && t.boost && typeof t.boost === 'object') {
        const vals = Object.values(t.boost).map(Number).filter(Number.isFinite);
        boost = vals.length ? Math.max(...vals) : 0;
      }
      state.tilt = {
        day: Math.max(1, Math.round(Number(t.day) || 1)),
        boost: Math.max(0, Math.min(1, Number.isFinite(boost) ? boost : 0)),
      };
    }
    if (slice.broadcast && typeof slice.broadcast === 'object') {
      const b = slice.broadcast;
      const d = Math.max(1, Math.round(Number(b.day) || 1));
      state.broadcast = {
        day: d,
        placeId: typeof b.placeId === 'string' && byId.has(b.placeId) ? b.placeId : null,
        expiresDay: Math.max(d, Math.round(Number(b.expiresDay) || d)),
      };
    }
    return { ok: true };
  }

  return {
    seed, tables,
    listPlaces, syncPlaces, getPlace, promptFor, search,
    onDawn, resetDay,
    currentBroadcast, startBroadcast, claimBroadcast,
    serialize, load,
    isPlaceEmpty: (id, day = currentDay) => isPlaceEmpty(String(id), day),
    labelFor: (id) => { const p = getPlace(id); return p ? labelFor(p) : ''; },
    setDay(day) { currentDay = Math.max(1, Math.round(Number(day) || 1)); return currentDay; },
    getDay: () => currentDay,
  };
}
