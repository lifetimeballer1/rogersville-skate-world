// Rogersville: base stash ledger and workbench crafting recipes.
//
// Pure JS (no DOM, no THREE). The base stash records what the player carries
// home while an intact stash stands on the lot; raiders steal from this ledger.
// The workbench unlocks one better recipe per tier.

export const STASH_KEY = 'rsw.base.stash.v1';
export const STASH_RES_KEYS = ['wood', 'metal', 'cloth', 'food', 'water', 'parts'];
export const STASH_LABELS = {
  wood: 'wood', metal: 'metal', cloth: 'cloth',
  food: 'food', water: 'water', parts: 'parts',
};

export const WORKBENCH_RECIPES = Object.freeze([
  { id: 'bandage', tier: 1, name: 'Bandage', cost: { cloth: 2 }, effect: 'heal', amount: 25, desc: 'Heal 25 health' },
  { id: 'field_repair', tier: 2, name: 'Field repair', cost: { metal: 3 }, effect: 'repair30', amount: 30, desc: 'Restore 30 HP to damaged pieces' },
  { id: 'harden', tier: 3, name: 'Harden barrier', cost: { metal: 4, cloth: 2 }, effect: 'harden', amount: 1, desc: 'Upgrade the weakest barrier one tier' },
]);

export function recipesForTier(tier) {
  const t = Math.max(1, Math.min(3, Math.round(Number(tier) || 1)));
  return WORKBENCH_RECIPES.filter((r) => r.tier <= t);
}

export function recipeById(id) {
  return WORKBENCH_RECIPES.find((r) => r.id === id) || null;
}

export function normalizeStash(value) {
  const out = {};
  for (const k of STASH_RES_KEYS) out[k] = Math.max(0, Math.round(Number(value && value[k]) || 0));
  return out;
}

function emptyStore() {
  return { version: 1, sites: {} };
}

export function readStashStore(storage) {
  if (!storage) return emptyStore();
  try {
    const raw = storage.getItem(STASH_KEY);
    const p = raw ? JSON.parse(raw) : null;
    if (!p || typeof p !== 'object' || typeof p.sites !== 'object') return emptyStore();
    const sites = {};
    for (const [id, val] of Object.entries(p.sites || {})) sites[id] = normalizeStash(val);
    return { version: 1, sites };
  } catch (e) {
    return emptyStore();
  }
}

export function writeStashStore(storage, store) {
  if (!storage) return true;
  try {
    storage.setItem(STASH_KEY, JSON.stringify(store));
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
  for (const k of STASH_RES_KEYS) {
    if ((stash[k] || 0) > 0 && (best == null || (stash[k] || 0) > (stash[best] || 0))) best = k;
  }
  return best;
}
