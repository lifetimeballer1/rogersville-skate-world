// Randomized interior loot containers. Reuses existing prop kinds
// (fridge, crate, toolbox, cupboard-as-crate, shelf-as-toolbox).
// Custom interiors can supply their own slots later via opts.slots.

import { hash32, makeRng } from './prng.js';
import {
  ARCHETYPE_SLOTS, archetypeForKind, interiorAnchorSlots, pickSeparatedSlots,
  interiorPoint,
} from './interior_slots.js';
import { polyCentroid, pointInPoly } from './building_entry.js';

export const CONTAINER_VERBS = Object.freeze({
  fridge: 'Open Refrigerator',
  crate: 'Search Crate',
  cupboard: 'Check Cupboard',
  shelf: 'Search Shelf',
  toolbox: 'Search Toolbox',
});

export const CONTAINER_VISUAL = Object.freeze({
  fridge: 'fridge',
  crate: 'crate',
  cupboard: 'crate',
  shelf: 'toolbox',
  toolbox: 'toolbox',
});

export const THEME_TABLES = Object.freeze({
  fridge: Object.freeze([
    Object.freeze({ food: 2, water: 1 }),
    Object.freeze({ food: 1, water: 2 }),
    Object.freeze({ food: 2 }),
    Object.freeze({ water: 2 }),
  ]),
  cupboard: Object.freeze([
    Object.freeze({ food: 1, cloth: 1 }),
    Object.freeze({ cloth: 2, junk: 1 }),
    Object.freeze({ food: 1, water: 1 }),
    Object.freeze({ wood: 2, cloth: 1 }),
  ]),
  crate: Object.freeze([
    Object.freeze({ wood: 3, metal: 1 }),
    Object.freeze({ parts: 1, metal: 2 }),
    Object.freeze({ wood: 2, junk: 2 }),
    Object.freeze({ metal: 3 }),
  ]),
  toolbox: Object.freeze([
    Object.freeze({ parts: 1, metal: 2 }),
    Object.freeze({ parts: 2 }),
    Object.freeze({ metal: 2, junk: 1 }),
  ]),
  shelf: Object.freeze([
    Object.freeze({ food: 1, cloth: 1, junk: 1 }),
    Object.freeze({ cloth: 2 }),
    Object.freeze({ parts: 1, junk: 2 }),
  ]),
});

function rngFrom(seedParts) {
  return makeRng(hash32(...seedParts));
}

export function containerCountFor(kind, area, rng) {
  const arch = archetypeForKind(kind);
  const r = rng.next();
  if (arch === 'shed') return area < 40 ? 1 : (r < 0.45 ? 2 : 3);
  if (arch === 'store') return r < 0.3 ? 3 : 4;
  if (area < 36) return 2;
  return r < 0.4 ? 2 : 3;
}

export function planBuildingContainers(opts = {}) {
  const pts = opts.pts;
  const kind = opts.kind || 'house';
  const buildingIndex = Number(opts.buildingIndex) || 0;
  const seed = opts.seed || 0;
  const placeId = opts.placeId || ('bldg:' + buildingIndex);
  const rng = rngFrom(['containers', seed, buildingIndex, placeId, kind]);
  const slots = Array.isArray(opts.slots) && opts.slots.length
    ? opts.slots
    : interiorAnchorSlots(pts, opts.approach);
  const bb = pts && pts.length ? pts : null;
  let area = 48;
  if (bb) {
    const c = polyCentroid(pts);
    if (c) {
      let minx = Infinity, maxx = -Infinity, miny = Infinity, maxy = -Infinity;
      for (const p of pts) {
        if (p[0] < minx) minx = p[0];
        if (p[0] > maxx) maxx = p[0];
        if (p[1] < miny) miny = p[1];
        if (p[1] > maxy) maxy = p[1];
      }
      area = Math.max(8, (maxx - minx) * (maxy - miny));
    }
  }
  const count = Math.min(slots.length, containerCountFor(kind, area, rng));
  const picked = pickSeparatedSlots(slots, Math.max(1, count), rng);
  const pool = ARCHETYPE_SLOTS[archetypeForKind(kind)] || ARCHETYPE_SLOTS.house;
  const mix = pool.slice();
  for (let i = mix.length - 1; i > 0; i--) {
    const j = rng.int(i + 1);
    [mix[i], mix[j]] = [mix[j], mix[i]];
  }
  return picked.map((slot, i) => {
    const container = mix[i % mix.length];
    const id = i === 0 ? placeId : (placeId + ':c' + i);
    let x = Math.round(slot.x * 100) / 100;
    let y = Math.round(slot.y * 100) / 100;
    if (pts && !pointInPoly(x, y, pts)) {
      const inside = interiorPoint(pts);
      if (inside) {
        x = Math.round(inside.x * 100) / 100;
        y = Math.round(inside.y * 100) / 100;
      }
    }
    return {
      id,
      buildingIndex,
      kind: kind === 'store' || kind === 'shed' ? kind : 'house',
      container,
      visualKind: CONTAINER_VISUAL[container] || 'crate',
      lootTheme: container,
      label: CONTAINER_VERBS[container] || 'Search',
      x, y,
      slotId: slot.id,
      access: 'interior',
      searched: false,
    };
  });
}

export function layoutsDiffer(a, b) {
  const aa = Array.isArray(a) ? a : [];
  const bb = Array.isArray(b) ? b : [];
  if (aa.length !== bb.length) return true;
  const key = (c) => [c.container, c.x, c.y].join(':');
  const sa = aa.map(key).sort().join('|');
  const sb = bb.map(key).sort().join('|');
  return sa !== sb;
}

export function rollThemedLoot(theme, rng) {
  const table = THEME_TABLES[theme] || THEME_TABLES.crate;
  const next = typeof rng === 'function' ? rng
    : (rng && typeof rng.next === 'function') ? () => rng.next()
    : () => 0.5;
  const bundle = { ...table[Math.min(table.length - 1, Math.floor(next() * table.length))] };
  return bundle;
}

export function lockpickDropChance(place, early) {
  if (!place) return 0;
  if (place.guaranteeLockpick) return 1;
  const theme = place.lootTheme || place.container;
  if (theme === 'toolbox' || theme === 'crate') return early ? 0.55 : 0.22;
  if (place.kind === 'shed') return 0.28;
  if (place.kind === 'wreck') return 0.18;
  if (place.kind === 'house' && (theme === 'cupboard' || !theme)) return early ? 0.35 : 0.12;
  return 0.08;
}

export function maybeLockpick(place, rng, early) {
  const next = typeof rng === 'function' ? rng
    : (rng && typeof rng.next === 'function') ? () => rng.next()
    : () => 0.5;
  return next() < lockpickDropChance(place, early) ? 1 : 0;
}

export function markSearched(container) {
  if (!container) return container;
  container.searched = true;
  container.empty = true;
  return container;
}

export function doorwayBlocked(containers, door, clearM = 1.2) {
  if (!door) return false;
  for (const c of Array.isArray(containers) ? containers : []) {
    if (Math.hypot(c.x - door.x, c.y - door.y) < clearM) return true;
    if (door.inside && Math.hypot(c.x - door.inside.x, c.y - door.inside.y) < clearM) return true;
  }
  return false;
}
