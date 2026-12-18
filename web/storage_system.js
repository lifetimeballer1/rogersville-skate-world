// Rogersville: storage system core — backpack, car trunk/bed, base crates.
//
// Pure JS (no DOM, no THREE), Node-importable. This module owns capacity,
// weight/bulk, transfers and save normalization ONLY. It never touches the
// scene, the HUD, the wallet or localStorage: the wiring slice (game.js /
// scavenge.js / survival_hud.js) calls these helpers and applies results.
//
// Design intent (Tension, 2026-12-18): every container is valuable for a
// different reason, not just a bigger number.
//   - Backpack: always with you, small, and WEIGHT matters (encumbrance).
//   - Car trunk/bed: hauls several backpacks, but only where the car is
//     parked; long loads (wood) and fuel cans have per-vehicle limits.
//   - Base crates: largest and safest, but the raid target; each crate has
//     its own capacity, so building another crate is a real decision.
//
// Conservation invariant: no operation in this module silently deletes
// items. Anything that does not fit comes back as `leftover`; anything
// requested but absent comes back as `missing`. Inputs are never mutated.
//
// Calibration math lives in docs/STORAGE_SYSTEM.md.

import { RESOURCE_IDS, LEGACY_RESOURCE_ALIASES } from './ids.js';

export { RESOURCE_IDS };

// ------------------------------------------------------------ resources ----
//
// bulk  = space the unit takes in any container (the "size" number).
// weight = carried mass; only really binds on the backpack, which is the
//          point — metal is small but heavy, junk is light but awkward.
// value = chit value, mirroring economy.js chitValue (kept in sync by test
//         expectations in docs; economy.js stays the economy authority).
//
// chits are weightless and bulkless: they are scrip in a pocket, not cargo.
// Making chits take space would punish trading, not hauling.
export const RESOURCE_STORAGE = Object.freeze({
  wood:  Object.freeze({ bulk: 2, weight: 1.5, value: 1, long: true,  note: 'planks: bulky and long' }),
  metal: Object.freeze({ bulk: 1, weight: 2.0, value: 2, long: false, note: 'dense: small, heavy' }),
  cloth: Object.freeze({ bulk: 1, weight: 0.4, value: 2, long: false, note: 'light, compressible' }),
  parts: Object.freeze({ bulk: 1, weight: 0.8, value: 5, long: false, note: 'small, valuable' }),
  food:  Object.freeze({ bulk: 1, weight: 0.5, value: 1, long: false, note: 'one meal' }),
  water: Object.freeze({ bulk: 1, weight: 1.0, value: 1, long: false, note: 'one bottle: water is heavy' }),
  fuel:  Object.freeze({ bulk: 2, weight: 2.0, value: 3, long: false, note: 'one sealed can' }),
  junk:  Object.freeze({ bulk: 2, weight: 1.2, value: 1, long: true,  note: 'awkward salvage shapes' }),
  chits: Object.freeze({ bulk: 0, weight: 0,   value: 1, long: false, note: 'scrip in a pocket' }),
});

const RESOURCE_SET = new Set(RESOURCE_IDS);

function cleanCount(v) {
  const n = Number(v);
  if (!Number.isFinite(n) || n <= 0) return 0;
  return Math.floor(n);
}

// Normalize any bundle/items map to canonical IDs with non-negative integer
// counts. Legacy aliases (scrap->metal, meds->cloth) fold in. Unknown keys
// are reported, never silently swallowed, so migration can surface them.
export function normalizeItems(raw) {
  const items = {};
  for (const id of RESOURCE_IDS) items[id] = 0;
  const unknown = {};
  if (raw && typeof raw === 'object') {
    for (const [key, value] of Object.entries(raw)) {
      const id = RESOURCE_SET.has(key) ? key : LEGACY_RESOURCE_ALIASES[key];
      const n = cleanCount(value);
      if (id) items[id] += n;
      else if (n > 0) unknown[key] = (unknown[key] || 0) + n;
    }
  }
  return { items, unknown };
}

export function emptyItems() {
  return normalizeItems(null).items;
}

export function itemsTotal(items) {
  const { items: clean } = normalizeItems(items);
  return RESOURCE_IDS.reduce((s, id) => s + clean[id], 0);
}

export function itemsBulk(items) {
  const { items: clean } = normalizeItems(items);
  return RESOURCE_IDS.reduce((s, id) => s + clean[id] * RESOURCE_STORAGE[id].bulk, 0);
}

export function itemsWeight(items) {
  const { items: clean } = normalizeItems(items);
  return RESOURCE_IDS.reduce((s, id) => s + clean[id] * RESOURCE_STORAGE[id].weight, 0);
}

export function itemsValue(items) {
  const { items: clean } = normalizeItems(items);
  return RESOURCE_IDS.reduce((s, id) => s + clean[id] * RESOURCE_STORAGE[id].value, 0);
}

// ----------------------------------------------------------- containers ----
//
// resourceCaps: hard per-resource ceilings inside one container, on top of
// bulk/weight. These are where vehicle types feel different:
//   - fuel cans are a fire/safety limit in an enclosed trunk, generous in
//     an open pickup bed, and 2 on your back (one per side pocket).
//   - long loads (wood planks) barely fit a sedan trunk, fit an SUV with
//     seats down, and are unlimited in a pickup bed.
// Crates have no per-resource cap: at base, organization is the player's job.
export const CONTAINER_DEFS = Object.freeze({
  // Backpacks (upgrades are data only; loot/craft wiring comes later).
  starter_pack: Object.freeze({
    kind: 'backpack', label: 'Backpack', bulkCap: 24, weightCap: 18,
    resourceCaps: Object.freeze({ fuel: 2 }),
    upgradeCost: null, note: 'the pack you start with',
  }),
  trail_pack: Object.freeze({
    kind: 'backpack', label: 'Trail pack', bulkCap: 36, weightCap: 26,
    resourceCaps: Object.freeze({ fuel: 2 }),
    upgradeCost: Object.freeze({ cloth: 8, junk: 2 }), note: 'sewn-up duffel with straps',
  }),
  frame_pack: Object.freeze({
    kind: 'backpack', label: 'Frame pack', bulkCap: 52, weightCap: 38,
    resourceCaps: Object.freeze({ fuel: 3 }),
    upgradeCost: Object.freeze({ cloth: 12, metal: 4, parts: 2 }), note: 'external frame carries the load on hips',
  }),
  expedition_pack: Object.freeze({
    kind: 'backpack', label: 'Expedition pack', bulkCap: 72, weightCap: 52,
    resourceCaps: Object.freeze({ fuel: 4 }),
    upgradeCost: Object.freeze({ cloth: 16, metal: 6, parts: 4 }), note: 'town-run hauler; still not a car',
  }),

  // Vehicles. The trunk/bed is storage tied to where the car is parked.
  // Tank fuel is NOT stored here: `fuel` in a trunk is sealed cans. Pouring
  // a can into the tank is a wiring action (remove fuel here, add tank fuel
  // in the vehicle state); the two never mix implicitly.
  sedan_trunk: Object.freeze({
    kind: 'vehicle', label: 'Trunk', vehicleType: 'sedan', bulkCap: 120, weightCap: 220,
    resourceCaps: Object.freeze({ fuel: 4, wood: 12 }),
    note: 'enclosed trunk: few cans, planks barely fit',
  }),
  hatchback: Object.freeze({
    kind: 'vehicle', label: 'Hatch', vehicleType: 'hatchback', bulkCap: 90, weightCap: 180,
    resourceCaps: Object.freeze({ fuel: 3, wood: 8 }),
    note: 'small hatch, seats up',
  }),
  suv_cargo: Object.freeze({
    kind: 'vehicle', label: 'Cargo', vehicleType: 'suv', bulkCap: 180, weightCap: 320,
    resourceCaps: Object.freeze({ fuel: 6, wood: 24 }),
    note: 'seats down, long loads fit',
  }),
  pickup_bed: Object.freeze({
    kind: 'vehicle', label: 'Truck bed', vehicleType: 'pickup', bulkCap: 260, weightCap: 500,
    resourceCaps: Object.freeze({ fuel: 10 }),
    note: 'open bed: planks unlimited, but it is all on display',
  }),

  // Base storage. One existing `stash` piece = one storage_crate. Building
  // another crate adds another 200 bulk; there is no shared infinite pool.
  storage_crate: Object.freeze({
    kind: 'crate', label: 'Crate', bulkCap: 200, weightCap: 600,
    resourceCaps: Object.freeze({}),
    buildCost: Object.freeze({ wood: 8, metal: 2 }),
    note: 'holds days of stock; raiders know it is here',
  }),
  reinforced_crate: Object.freeze({
    kind: 'crate', label: 'Reinforced crate', bulkCap: 320, weightCap: 900,
    resourceCaps: Object.freeze({}),
    buildCost: Object.freeze({ wood: 10, metal: 8, parts: 2 }),
    note: 'later-game bulk storage',
  }),
});

export const BACKPACK_DEF_IDS = Object.freeze(
  Object.keys(CONTAINER_DEFS).filter((id) => CONTAINER_DEFS[id].kind === 'backpack'),
);
export const VEHICLE_DEF_IDS = Object.freeze(
  Object.keys(CONTAINER_DEFS).filter((id) => CONTAINER_DEFS[id].kind === 'vehicle'),
);
export const CRATE_DEF_IDS = Object.freeze(
  Object.keys(CONTAINER_DEFS).filter((id) => CONTAINER_DEFS[id].kind === 'crate'),
);

export function containerDef(defId) {
  return CONTAINER_DEFS[defId] || null;
}

// A container is a plain serializable object:
//   { id, defId, kind, items: {wood, metal, ...} }
// Items may exceed capacity ONLY via grandfathering (old saves, pack
// downgrade). Over-cap containers can always remove/transfer out; they
// accept nothing new until back under both caps.
export function createContainer(defId, items, opts = {}) {
  const def = containerDef(defId);
  if (!def) return null;
  return {
    id: typeof opts.id === 'string' && opts.id ? opts.id : defId,
    defId,
    kind: def.kind,
    items: normalizeItems(items).items,
  };
}

export function normalizeContainer(raw, fallbackDefId = 'starter_pack') {
  if (!raw || typeof raw !== 'object') return createContainer(fallbackDefId);
  const defId = containerDef(raw.defId) ? raw.defId : fallbackDefId;
  return createContainer(defId, raw.items, { id: raw.id });
}

export function containerUsage(container) {
  const c = normalizeContainer(container, container && container.defId);
  const def = containerDef(c.defId);
  const bulk = itemsBulk(c.items);
  const weight = itemsWeight(c.items);
  const capViolations = {};
  for (const [id, cap] of Object.entries(def.resourceCaps)) {
    if (c.items[id] > cap) capViolations[id] = c.items[id] - cap;
  }
  return {
    defId: c.defId, kind: def.kind, label: def.label,
    bulk, bulkCap: def.bulkCap, bulkFree: Math.max(0, def.bulkCap - bulk),
    weight: round2(weight), weightCap: def.weightCap,
    weightFree: round2(Math.max(0, def.weightCap - weight)),
    itemCount: itemsTotal(c.items),
    value: itemsValue(c.items),
    fillRatio: def.bulkCap > 0 ? bulk / def.bulkCap : 0,
    weightRatio: def.weightCap > 0 ? weight / def.weightCap : 0,
    overBulk: bulk > def.bulkCap,
    overWeight: weight > def.weightCap + 1e-9,
    overfull: bulk > def.bulkCap || weight > def.weightCap + 1e-9
      || Object.keys(capViolations).length > 0,
    capViolations,
  };
}

function round2(n) { return Math.round(n * 100) / 100; }

// How many units of `resource` could still be added right now (0 when the
// container is overfull for any reason — grandfathered stock must drain
// before anything new goes in).
export function fitAmount(container, resource, want = Infinity) {
  const c = normalizeContainer(container, container && container.defId);
  const def = containerDef(c.defId);
  const spec = RESOURCE_STORAGE[resource];
  if (!spec) return 0;
  const usage = containerUsage(c);
  if (usage.overfull) return 0;
  let room = Math.max(0, Math.floor(Number(want)));
  if (!Number.isFinite(room)) room = Number.MAX_SAFE_INTEGER;
  if (spec.bulk > 0) room = Math.min(room, Math.floor(usage.bulkFree / spec.bulk));
  if (spec.weight > 0) room = Math.min(room, Math.floor((usage.weightFree + 1e-9) / spec.weight));
  const cap = def.resourceCaps[resource];
  if (cap !== undefined) room = Math.min(room, Math.max(0, cap - c.items[resource]));
  return Math.max(0, room);
}

export function canFit(container, bundle) {
  const { items } = normalizeItems(bundle);
  let sim = normalizeContainer(container, container && container.defId);
  for (const id of RESOURCE_IDS) {
    if (items[id] <= 0) continue;
    if (fitAmount(sim, id, items[id]) < items[id]) return false;
    sim = { ...sim, items: { ...sim.items, [id]: sim.items[id] + items[id] } };
  }
  return true;
}

// Add as much of `bundle` as fits. Returns the new container plus exactly
// what went in (`added`) and what did not (`leftover`). Deterministic
// resource order (RESOURCE_IDS) so partial fills are predictable.
export function addToContainer(container, bundle) {
  const c = normalizeContainer(container, container && container.defId);
  const { items: want, unknown } = normalizeItems(bundle);
  const added = emptyItems();
  const leftover = emptyItems();
  let sim = c;
  for (const id of RESOURCE_IDS) {
    if (want[id] <= 0) continue;
    const n = fitAmount(sim, id, want[id]);
    added[id] = n;
    leftover[id] = want[id] - n;
    if (n > 0) sim = { ...sim, items: { ...sim.items, [id]: sim.items[id] + n } };
  }
  return {
    container: sim, added, leftover, unknown,
    ok: itemsTotal(leftover) === 0,
    partial: itemsTotal(added) > 0 && itemsTotal(leftover) > 0,
  };
}

export function removeFromContainer(container, bundle) {
  const c = normalizeContainer(container, container && container.defId);
  const { items: want, unknown } = normalizeItems(bundle);
  const removed = emptyItems();
  const missing = emptyItems();
  const items = { ...c.items };
  for (const id of RESOURCE_IDS) {
    if (want[id] <= 0) continue;
    const n = Math.min(items[id], want[id]);
    removed[id] = n;
    missing[id] = want[id] - n;
    items[id] -= n;
  }
  return {
    container: { ...c, items }, removed, missing, unknown,
    ok: itemsTotal(missing) === 0,
    partial: itemsTotal(removed) > 0 && itemsTotal(missing) > 0,
  };
}

// Move `bundle` (default: everything) from one container to another.
// Conservation: moved + leftover + missing accounts for every requested
// unit, and from.items + to.items totals are unchanged.
export function transfer(from, to, bundle) {
  const src = normalizeContainer(from, from && from.defId);
  const dst = normalizeContainer(to, to && to.defId);
  const want = bundle === undefined ? { ...src.items } : normalizeItems(bundle).items;
  const taken = removeFromContainer(src, want);
  const put = addToContainer(dst, taken.removed);
  // Whatever did not fit goes back to the source: a transfer never strands
  // items in limbo.
  const back = addBackExact(taken.container, put.leftover);
  return {
    from: back, to: put.container,
    moved: put.added, leftover: put.leftover, missing: taken.missing,
    ok: itemsTotal(put.leftover) === 0 && itemsTotal(taken.missing) === 0,
    partial: itemsTotal(put.added) > 0
      && (itemsTotal(put.leftover) > 0 || itemsTotal(taken.missing) > 0),
  };
}

// Internal: restore exact counts ignoring capacity (undo path of transfer,
// and grandfathering). Not exported: capacity bypass must stay deliberate.
function addBackExact(container, bundle) {
  const { items } = normalizeItems(bundle);
  const next = { ...container.items };
  for (const id of RESOURCE_IDS) next[id] += items[id];
  return { ...container, items: next };
}

// ---------------------------------------------------------- encumbrance ----
//
// Backpack weight bands. Wiring maps these to movement: speedMul multiplies
// walk/skate speed, staminaMul multiplies stamina drain. Thresholds are
// fractions of the pack's weightCap so better packs genuinely feel better,
// not just bigger.
export const ENCUMBRANCE_LEVELS = Object.freeze([
  Object.freeze({ id: 'light', label: 'Light', maxRatio: 0.5, speedMul: 1.0, staminaMul: 1.0 }),
  Object.freeze({ id: 'loaded', label: 'Loaded', maxRatio: 0.75, speedMul: 0.92, staminaMul: 1.25 }),
  Object.freeze({ id: 'heavy', label: 'Heavy', maxRatio: 1.0, speedMul: 0.8, staminaMul: 1.6 }),
  Object.freeze({ id: 'over', label: 'Overloaded', maxRatio: Infinity, speedMul: 0.6, staminaMul: 2.2 }),
]);

export function encumbrance(container) {
  const usage = containerUsage(container);
  const ratio = usage.weightRatio;
  const level = ENCUMBRANCE_LEVELS.find((l) => ratio <= l.maxRatio)
    || ENCUMBRANCE_LEVELS[ENCUMBRANCE_LEVELS.length - 1];
  return {
    ...level, ratio: round2(ratio),
    weight: usage.weight, weightCap: usage.weightCap,
    bulk: usage.bulk, bulkCap: usage.bulkCap,
  };
}

// Swap pack definition, keeping every item. Downgrading (or migrating an
// old unlimited haul into a starter pack) may leave the pack overfull:
// that is grandfathered, drains by removal/transfer, and accepts nothing
// new until under cap. Nothing is deleted to make it fit.
export function changeContainerDef(container, newDefId) {
  const c = normalizeContainer(container, container && container.defId);
  if (!containerDef(newDefId)) return { container: c, ok: false, reason: 'unknown-def' };
  const next = { ...c, defId: newDefId, kind: containerDef(newDefId).kind };
  return { container: next, ok: true, usage: containerUsage(next) };
}

// -------------------------------------------------------------- crates ----
//
// A crate bank is an array of crate containers at one base. Adds fill the
// first crate with room (predictable, keeps later crates empty for
// organizing); removes drain in order. Overflow returns as leftover —
// the fix is building another crate, which is the intended decision.
export function crateBankUsage(crates) {
  const list = (Array.isArray(crates) ? crates : []).map((c) => normalizeContainer(c, 'storage_crate'));
  const usages = list.map(containerUsage);
  return {
    crateCount: list.length,
    bulk: usages.reduce((s, u) => s + u.bulk, 0),
    bulkCap: usages.reduce((s, u) => s + u.bulkCap, 0),
    weight: round2(usages.reduce((s, u) => s + u.weight, 0)),
    weightCap: usages.reduce((s, u) => s + u.weightCap, 0),
    itemCount: usages.reduce((s, u) => s + u.itemCount, 0),
    value: usages.reduce((s, u) => s + u.value, 0),
    overfull: usages.some((u) => u.overfull),
    perCrate: usages,
  };
}

export function addToCrates(crates, bundle) {
  let list = (Array.isArray(crates) ? crates : []).map((c) => normalizeContainer(c, 'storage_crate'));
  let remaining = normalizeItems(bundle).items;
  const added = emptyItems();
  list = list.map((crate) => {
    if (itemsTotal(remaining) === 0) return crate;
    const res = addToContainer(crate, remaining);
    for (const id of RESOURCE_IDS) added[id] += res.added[id];
    remaining = res.leftover;
    return res.container;
  });
  return {
    crates: list, added, leftover: remaining,
    ok: itemsTotal(remaining) === 0,
    partial: itemsTotal(added) > 0 && itemsTotal(remaining) > 0,
    needsCrate: itemsTotal(remaining) > 0,
  };
}

export function removeFromCrates(crates, bundle) {
  let list = (Array.isArray(crates) ? crates : []).map((c) => normalizeContainer(c, 'storage_crate'));
  let remaining = normalizeItems(bundle).items;
  const removed = emptyItems();
  list = list.map((crate) => {
    if (itemsTotal(remaining) === 0) return crate;
    const res = removeFromContainer(crate, remaining);
    for (const id of RESOURCE_IDS) removed[id] += res.removed[id];
    remaining = res.missing;
    return res.container;
  });
  return {
    crates: list, removed, missing: remaining,
    ok: itemsTotal(remaining) === 0,
    partial: itemsTotal(removed) > 0 && itemsTotal(remaining) > 0,
  };
}

// Transfer between a single container and a crate bank, either direction.
export function transferToCrates(from, crates, bundle) {
  const src = normalizeContainer(from, from && from.defId);
  const want = bundle === undefined ? { ...src.items } : normalizeItems(bundle).items;
  const taken = removeFromContainer(src, want);
  const put = addToCrates(crates, taken.removed);
  return {
    from: addBackExact(taken.container, put.leftover),
    crates: put.crates, moved: put.added,
    leftover: put.leftover, missing: taken.missing,
    ok: itemsTotal(put.leftover) === 0 && itemsTotal(taken.missing) === 0,
    partial: itemsTotal(put.added) > 0
      && (itemsTotal(put.leftover) > 0 || itemsTotal(taken.missing) > 0),
  };
}

export function transferFromCrates(crates, to, bundle) {
  const dst = normalizeContainer(to, to && to.defId);
  const want = bundle === undefined
    ? crateBankItems(crates) : normalizeItems(bundle).items;
  const taken = removeFromCrates(crates, want);
  const put = addToContainer(dst, taken.removed);
  const back = addToCrates(taken.crates, put.leftover);
  // put.leftover came out of these crates, so it always fits back exactly;
  // addToCrates could only refuse if a crate was grandfathered overfull.
  // In that case restore exactly into the first crate rather than lose it.
  let finalCrates = back.crates;
  if (itemsTotal(back.leftover) > 0) {
    if (finalCrates.length === 0) finalCrates = [createContainer('storage_crate')];
    finalCrates = finalCrates.map((c, i) => (i === 0 ? addBackExact(c, back.leftover) : c));
  }
  return {
    crates: finalCrates, to: put.container, moved: put.added,
    leftover: put.leftover, missing: taken.missing,
    ok: itemsTotal(put.leftover) === 0 && itemsTotal(taken.missing) === 0,
    partial: itemsTotal(put.added) > 0
      && (itemsTotal(put.leftover) > 0 || itemsTotal(taken.missing) > 0),
  };
}

export function crateBankItems(crates) {
  const total = emptyItems();
  for (const crate of Array.isArray(crates) ? crates : []) {
    const { items } = normalizeItems(crate && crate.items);
    for (const id of RESOURCE_IDS) total[id] += items[id];
  }
  return total;
}

// ------------------------------------------------------- value / risk ----

export function containerValue(container) {
  return itemsValue(normalizeContainer(container, container && container.defId).items);
}

// What a raid can take from base storage, and what is exposed. The current
// game steal (game.js stealFromBaseStash) takes
//   min(3, max(1, floor(totalItems/4)), richestStack)
// from the richest resource. That formula is preserved here as
// `currentStealCap` so wiring/HUD can show honest risk; `suggestedStealCap`
// scales with stored bulk (8%, capped 12) if Tension wants crates to feel
// riskier as they fill. Changing the actual steal is a balance decision,
// not something this core does silently.
export function raidRisk(crates) {
  const list = Array.isArray(crates) ? crates : [crates];
  const items = crateBankItems(list);
  const usage = crateBankUsage(list);
  const totalItems = itemsTotal(items);
  let richest = null;
  for (const id of RESOURCE_IDS) {
    if (items[id] > 0 && (richest === null || items[id] > items[richest])) richest = id;
  }
  const currentStealCap = richest === null ? 0
    : Math.min(3, Math.max(1, Math.floor(totalItems / 4)), items[richest]);
  const suggestedStealCap = totalItems === 0 ? 0
    : Math.min(12, Math.max(1, Math.ceil(usage.bulk * 0.08)), totalItems);
  return {
    crateCount: usage.crateCount,
    bulk: usage.bulk, bulkCap: usage.bulkCap,
    itemCount: totalItems, value: usage.value,
    richest, richestStack: richest === null ? 0 : items[richest],
    currentStealCap, suggestedStealCap,
    exposedShare: totalItems > 0 ? round2(currentStealCap / totalItems) : 0,
  };
}

// HUD-ready one-liner, bulk-based (the number players plan around):
//   "Backpack 18/24 · Trunk 40/120 · Crate 90/200"
// Entries: [{ label?, container } | { label, crates }] in display order.
export function storageSummaryLine(entries) {
  const parts = [];
  for (const entry of Array.isArray(entries) ? entries : []) {
    if (!entry) continue;
    if (Array.isArray(entry.crates)) {
      const u = crateBankUsage(entry.crates);
      const label = entry.label || (u.crateCount > 1 ? `Crates ×${u.crateCount}` : 'Crate');
      parts.push(`${label} ${u.bulk}/${u.bulkCap}`);
    } else if (entry.container) {
      const u = containerUsage(entry.container);
      parts.push(`${entry.label || u.label} ${u.bulk}/${u.bulkCap}`);
    }
  }
  return parts.join(' · ');
}

export function storageSummary(entries) {
  const rows = [];
  for (const entry of Array.isArray(entries) ? entries : []) {
    if (!entry) continue;
    if (Array.isArray(entry.crates)) {
      const u = crateBankUsage(entry.crates);
      rows.push({
        label: entry.label || 'Crate', kind: 'crate',
        bulk: u.bulk, bulkCap: u.bulkCap, weight: u.weight, weightCap: u.weightCap,
        value: u.value, overfull: u.overfull, risk: raidRisk(entry.crates),
      });
    } else if (entry.container) {
      const u = containerUsage(entry.container);
      rows.push({
        label: entry.label || u.label, kind: u.kind,
        bulk: u.bulk, bulkCap: u.bulkCap, weight: u.weight, weightCap: u.weightCap,
        value: u.value, overfull: u.overfull,
        encumbrance: u.kind === 'backpack' ? encumbrance(entry.container) : null,
      });
    }
  }
  return { rows, line: storageSummaryLine(entries) };
}

// ---------------------------------------------------- save / migration ----

export const STORAGE_SAVE_VERSION = 1;

export function serializeContainer(container) {
  const c = normalizeContainer(container, container && container.defId);
  const items = {};
  for (const id of RESOURCE_IDS) if (c.items[id] > 0) items[id] = c.items[id];
  return { id: c.id, defId: c.defId, items };
}

export function serializeStorageState(state) {
  const s = state && typeof state === 'object' ? state : {};
  return {
    version: STORAGE_SAVE_VERSION,
    backpack: s.backpack ? serializeContainer(s.backpack) : null,
    vehicle: s.vehicle ? serializeContainer(s.vehicle) : null,
    crates: (Array.isArray(s.crates) ? s.crates : []).map(serializeContainer),
  };
}

export function normalizeStorageState(raw) {
  const src = raw && typeof raw === 'object' ? raw : {};
  return {
    version: STORAGE_SAVE_VERSION,
    backpack: src.backpack
      ? normalizeContainer(src.backpack, 'starter_pack')
      : createContainer('starter_pack', null, { id: 'backpack' }),
    vehicle: src.vehicle ? normalizeContainer(src.vehicle, 'sedan_trunk') : null,
    crates: (Array.isArray(src.crates) ? src.crates : [])
      .map((c, i) => normalizeContainer(c, 'storage_crate')),
  };
}

// Migrate an old unlimited save into containers WITHOUT losing items.
//   legacy.haul  -> backpack (grandfathered: kept whole even if over cap)
//   legacy.stash -> crate bank (enough crates are created to hold it;
//                   `stashPieces` is the floor, e.g. 1 if a stash piece
//                   exists, so an empty base still shows its crate)
//   legacy.wallet is NOT storage and is returned untouched for the caller.
// Unknown resource keys are collected in `unmapped` for the caller to log.
export function migrateLegacyStorage(legacy = {}) {
  const haul = normalizeItems(legacy.haul);
  const stash = normalizeItems(legacy.stash);
  const backpack = createContainer(
    BACKPACK_DEF_IDS.includes(legacy.backpackDefId) ? legacy.backpackDefId : 'starter_pack',
    haul.items, { id: 'backpack' },
  );

  const stashBulk = itemsBulk(stash.items);
  const perCrate = CONTAINER_DEFS.storage_crate.bulkCap;
  const floor = Math.max(0, Math.floor(Number(legacy.stashPieces) || 0));
  const needed = stashBulk > 0 ? Math.ceil(stashBulk / perCrate) : 0;
  let crates = Array.from(
    { length: Math.max(floor, needed) },
    (_, i) => createContainer('storage_crate', null, { id: `crate-${i + 1}` }),
  );
  let leftover = emptyItems();
  if (itemsTotal(stash.items) > 0) {
    const put = addToCrates(crates, stash.items);
    crates = put.crates;
    leftover = put.leftover;
    if (itemsTotal(leftover) > 0) {
      // Weight-cap edge (e.g. a mountain of metal): add crates until it
      // fits rather than dropping stock. Bounded: each crate holds >0.
      while (itemsTotal(leftover) > 0) {
        crates.push(createContainer('storage_crate', null, { id: `crate-${crates.length + 1}` }));
        const retry = addToCrates(crates, leftover);
        crates = retry.crates;
        leftover = retry.leftover;
      }
    }
  }

  const unmapped = {};
  for (const src of [haul.unknown, stash.unknown]) {
    for (const [k, v] of Object.entries(src)) unmapped[k] = (unmapped[k] || 0) + v;
  }
  return {
    state: { version: STORAGE_SAVE_VERSION, backpack, vehicle: null, crates },
    wallet: legacy.wallet && typeof legacy.wallet === 'object' ? { ...legacy.wallet } : null,
    unmapped,
    grandfathered: containerUsage(backpack).overfull,
    cratesCreated: crates.length,
  };
}
