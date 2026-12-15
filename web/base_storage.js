// Rogersville: base stash ledger and workbench recipes (ECONOMY-QA owned).
//
// Pure JS (no DOM, no THREE). Stash uses canonical resource IDs from ids.js
// while reading legacy v1 stash stores (six keys, missing keys become zero).
// Recipe data comes from economy.js (embedded fallback mirroring
// data/game/recipes.json); the existing exported names stay compatible.

import { RESOURCE_IDS } from './ids.js';
import { WORKBENCH_RECIPES, recipesForTier, recipeById } from './economy.js';

export { WORKBENCH_RECIPES, recipesForTier, recipeById };

export const STASH_KEY = 'rsw.base.stash.v1';
export const STASH_RES_KEYS = [...RESOURCE_IDS];
export const STASH_LABELS = Object.freeze({
  wood: 'wood', metal: 'metal', cloth: 'cloth', parts: 'parts',
  food: 'food', water: 'water', fuel: 'fuel', junk: 'junk', chits: 'chits',
});
const LEGACY_ALIASES = Object.freeze({ scrap: 'metal', meds: 'cloth' });

export function normalizeStash(value) {
  const src = value && typeof value === 'object' ? value : {};
  const out = {};
  for (const k of RESOURCE_IDS) {
    let v = src[k];
    if (v === undefined) {
      for (const [alias, id] of Object.entries(LEGACY_ALIASES)) {
        if (id === k && src[alias] !== undefined) { v = src[alias]; break; }
      }
    }
    out[k] = Math.max(0, Math.round(Number(v) || 0));
  }
  return out;
}

function emptyStore() {
  return { version: 2, sites: {} };
}

export function readStashStore(storage) {
  if (!storage) return emptyStore();
  try {
    const raw = storage.getItem(STASH_KEY);
    const p = raw ? JSON.parse(raw) : null;
    if (!p || typeof p !== 'object' || typeof p.sites !== 'object') return emptyStore();
    const sites = {};
    for (const [id, val] of Object.entries(p.sites || {})) sites[String(id)] = normalizeStash(val);
    return { version: 2, sites };
  } catch (e) {
    return emptyStore();
  }
}

export function writeStashStore(storage, store) {
  if (!storage) return true;
  try {
    const sites = {};
    for (const [id, val] of Object.entries((store && store.sites) || {})) sites[String(id)] = normalizeStash(val);
    storage.setItem(STASH_KEY, JSON.stringify({ version: 2, sites }));
    return true;
  } catch (e) {
    return false;
  }
}

export function stashForSite(storage, siteId) {
  if (!siteId) return normalizeStash(null);
  return normalizeStash(readStashStore(storage).sites[siteId]);
}

export function setStashForSite(storage, siteId, values) {
  if (!siteId) return false;
  const store = readStashStore(storage);
  store.sites[siteId] = normalizeStash(values);
  return writeStashStore(storage, store);
}

export function highestStashKey(stash) {
  let best = null;
  for (const k of RESOURCE_IDS) {
    if (((stash && stash[k]) || 0) > 0 && (best == null || (stash[k] || 0) > (stash[best] || 0))) best = k;
  }
  return best;
}
