// F5: loot place tells (tier, noise ring, find hint), haul-at-risk readout,
// chit prices and the ammo reserve rule. Pure ES module: no THREE, no DOM.
// Node-importable.
//
// The find hint is computed from the real loot tables (odds x bundles), so it
// never promises an item the table cannot drop.

import { RESOURCE_IDS, RARITY_ORDER, PLACE_TYPES } from './ids.js';

// Noise tiers: risk 1 quiet, 2 loud, 3 very loud. Colours stay in the muted
// palette (sage, amber, rust) and each tier also has a text label, so colour
// is never the only signal.
export const NOISE_TIERS = Object.freeze({
  quiet: Object.freeze({ tier: 'quiet', label: 'QUIET', risk: 1, radiusM: 10, colour: '#7A8B6B', hex: 0x7a8b6b, note: 'Low noise — only a close Hallow hears.' }),
  loud: Object.freeze({ tier: 'loud', label: 'LOUD', risk: 2, radiusM: 15, colour: '#C9A46A', hex: 0xc9a46a, note: 'Loud — Hallows inside the ring turn.' }),
  veryLoud: Object.freeze({ tier: 'veryLoud', label: 'VERY LOUD', risk: 3, radiusM: 18, colour: '#B35C3E', hex: 0xb35c3e, note: 'Very loud — the whole road hears it.' }),
});
export const NOISE_ORDER = Object.freeze(['quiet', 'loud', 'veryLoud']);

export const PLACE_NAMES = Object.freeze({
  container: 'Yard container',
  house: 'House',
  store: 'Shop / store',
  shed: 'Shed / garage',
  wreck: 'Wrecked car',
});

// The carried haul: everything in the backpack. Chits sit in the wallet and
// are never carried, so they are not on this list.
export const HAUL_KEYS = Object.freeze(['wood', 'metal', 'cloth', 'parts', 'food', 'water', 'fuel', 'junk']);
export const HAUL_VALUE = Object.freeze({ wood: 1, metal: 2, cloth: 2, parts: 5, food: 1, water: 1, fuel: 3, junk: 1 });

// Chit prices for the sinks that live where the player spends.
// Pack upgrades are crafted at a workbench; the chit part is the F5 sink.
export const PACK_CHITS = Object.freeze({ trail_pack: 8, frame_pack: 14, expedition_pack: 22 });
export const AMMO_LINE = Object.freeze({ id: 'ammo', label: 'Ammo', cost: 6, rounds: 8 });

function intOr(v, fb = 0) {
  const n = Number(v);
  return Number.isFinite(n) ? Math.round(n) : fb;
}

function clamp(v, lo, hi, fb = lo) {
  const n = Number(v);
  if (!Number.isFinite(n)) return fb;
  return Math.max(lo, Math.min(hi, n));
}

// ---- loot place tier + noise ring -----------------------------------------

export function placeTier(place = {}) {
  const risk = clamp(place && place.risk, 1, 3, 1);
  const key = risk <= 1 ? 'quiet' : risk === 2 ? 'loud' : 'veryLoud';
  const t = NOISE_TIERS[key];
  const radiusM = Math.max(1, Math.round(Number(place && place.noiseRadius) || t.radiusM));
  return { ...t, risk, radiusM, text: t.label + ' · ' + radiusM + ' m' };
}

export function placeName(kind) {
  return PLACE_NAMES[kind] || PLACE_NAMES.container;
}

// Expected bundle per resource for one search of this place kind, from the
// real tables (odds per rarity x the mean bundle at that rarity). Tilt and
// jackpot are not promised in the hint.
export function expectedLoot(kind, tables = {}) {
  const order = Array.isArray(tables.rarityOrder) && tables.rarityOrder.length ? tables.rarityOrder : RARITY_ORDER;
  const odds = (tables.odds && tables.odds[kind]) || {};
  const bundles = tables.bundles || {};
  const acc = {};
  for (const r of order) {
    const p = Math.max(0, Number(odds[r]) || 0);
    const list = Array.isArray(bundles[r]) ? bundles[r] : [];
    if (p <= 0 || !list.length) continue;
    for (const b of list) {
      if (!b || typeof b !== 'object') continue;
      for (const [k, v] of Object.entries(b)) {
        if (!HAUL_KEYS.includes(k)) continue;
        acc[k] = (acc[k] || 0) + (p * Math.max(0, Number(v) || 0)) / list.length;
      }
    }
  }
  const bonus = tables.kindBonuses && tables.kindBonuses[kind];
  if (bonus && typeof bonus === 'object') {
    for (const [k, v] of Object.entries(bonus)) {
      if (HAUL_KEYS.includes(k)) acc[k] = (acc[k] || 0) + Math.max(0, Number(v) || 0);
    }
  }
  const items = Object.entries(acc)
    .map(([resource, avg]) => ({ resource, avg: Math.round(avg * 100) / 100 }))
    .filter((x) => x.avg >= 0.05)
    .sort((a, b) => (b.avg - a.avg) || a.resource.localeCompare(b.resource));
  return items;
}

export function findHint(kind, tables = {}) {
  const items = expectedLoot(kind, tables);
  const top = items.slice(0, 3).map((x) => x.resource);
  return {
    kind,
    placeName: placeName(kind),
    items,
    top,
    line: top.length ? ('You might find: ' + top.join(', ')) : 'You might find: scraps',
  };
}

// One line for the prompt under the reticle: tier + noise + hint.
export function placeTell(place = {}, tables = {}) {
  const tier = placeTier(place);
  const hint = findHint((place && place.kind) || 'container', tables);
  return {
    ...tier,
    placeName: placeName((place && place.kind) || 'container'),
    hint,
    prompt: tier.label + ' ' + tier.radiusM + ' m · ' + hint.line.replace('You might find: ', 'find '),
  };
}

// ---- haul panel: carried count, at risk, banked flash ----------------------

export function haulAtRisk(input = {}) {
  const haul = input.haul && typeof input.haul === 'object' ? input.haul : {};
  let carried = 0;
  let value = 0;
  for (const k of HAUL_KEYS) {
    const n = Math.max(0, intOr(haul[k], 0));
    carried += n;
    value += n * (HAUL_VALUE[k] || 0);
  }
  const atRisk = carried;
  return {
    carried, atRisk, value,
    safe: 0,
    line: 'HAUL ' + carried + ' · AT RISK ' + atRisk,
    risk: atRisk > 0,
  };
}

export function bundleCount(bundle) {
  let n = 0;
  for (const k of HAUL_KEYS) n += Math.max(0, intOr(bundle && bundle[k], 0));
  return n;
}

export function bankedFlash(moved) {
  const amount = bundleCount(moved);
  if (!(amount > 0)) return null;
  return { amount, text: 'BANKED +' + amount };
}

// ---- chit prices where the player spends ----------------------------------

export function priceText(cost = {}) {
  return Object.entries(cost || {})
    .filter(([, v]) => Number(v) > 0)
    .map(([k, v]) => intOr(v) + ' ' + k)
    .join(' · ');
}

export function packUpgradeCost(upgrade) {
  if (!upgrade) return null;
  const chits = Math.max(0, intOr(PACK_CHITS[upgrade.defId], 0));
  const cost = { ...(upgrade.cost || {}) };
  if (chits > 0) cost.chits = chits;
  return { ...upgrade, chitCost: chits, cost, text: priceText(cost) };
}

export function ammoRow(ammo = AMMO_LINE) {
  return {
    id: ammo.id, label: 'Ammo (×' + ammo.rounds + ')', cost: ammo.cost, rounds: ammo.rounds,
    desc: ammo.rounds + ' rounds for the gun you carry. Goes to your reserve; tap Reload to fill the magazine.',
    priceLine: ammo.cost + ' chits · ' + ammo.rounds + ' rounds',
  };
}

export const HAUL_RESOURCES = Object.freeze(RESOURCE_IDS.filter((k) => k !== 'chits'));
export const HAUL_PLACE_TYPES = Object.freeze([...PLACE_TYPES]);
