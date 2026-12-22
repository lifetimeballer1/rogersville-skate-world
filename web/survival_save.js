// Survival save profile v2 and one-way migration. Lead-owned.
// Only this module reads or writes rsw.survival.v2 and its .bak.
// Pure ES module: takes a localStorage-like storage object, so Node tests can
// pass a small Map-backed shim.

import { RESOURCE_IDS, LEGACY_RESOURCE_ALIASES, SAVE_KEY, SAVE_BAK_KEY, SAVE_VERSION } from './ids.js';
import { normalizeStorageWiring, serializeStorageWiring, migrateProfileStorage } from './storage_wiring.js';

export { SAVE_KEY, SAVE_BAK_KEY, SAVE_VERSION };
// Distinct from .bak: backup rotation never overwrites this key, so a raw
// corrupt or future-version main survives any number of later saves.
export const SAVE_RECOVERY_KEY = 'rsw.survival.v2.recovery';

export const LEGACY_KEYS = Object.freeze({
  base: 'rsw.base.v1',
  claim: 'rsw.base.claim.v1',
  sites: 'rsw.base.sites.v1',
  gates: 'rsw.base.gates.v1',
  stash: 'rsw.base.stash.v1',
  inventory: 'rsw.inventory.v1',
  survival: 'rsw.survival.v1',
});

const HAUL_IDS = Object.freeze(['wood', 'metal', 'cloth', 'parts', 'food', 'water', 'fuel', 'junk']);
const START_WALLET = Object.freeze({ wood: 10, metal: 2, cloth: 6, parts: 0, food: 0, water: 0, fuel: 0, junk: 0, chits: 0 });
const PIECE_BASE_HP = Object.freeze({
  floor: 40, wall: 100, door: 120, roof: 60, campfire: 60, bedroll: 40,
  stash: 80, fence: 80, gate: 120, workbench: 100, water_collector: 70, garden_plot: 50,
  barricade: 45, board_rack: 60, beacon: 60,
});
const TIER_MULT = Object.freeze([1, 1.5, 2, 2.5, 3]);

function clampInt(v, min = 0, max = Number.MAX_SAFE_INTEGER, fallback = min) {
  const n = Number(v);
  if (!Number.isFinite(n)) return fallback;
  return Math.max(min, Math.min(max, Math.round(n)));
}

function clampNum(v, min, max, fallback) {
  const n = Number(v);
  if (!Number.isFinite(n)) return fallback;
  return Math.max(min, Math.min(max, n));
}

function clampStat(v, min, max, fallback) {
  if (v === undefined || v === null || v === '') return fallback;
  return clampNum(v, min, max, fallback);
}

function safeRead(storage, key) {
  try { return storage.getItem(key); } catch (e) { return null; }
}

function safeParse(text) {
  if (typeof text !== 'string' || !text) return { ok: false, value: null };
  try {
    const value = JSON.parse(text);
    if (!value || typeof value !== 'object') return { ok: false, value: null };
    return { ok: true, value };
  } catch (e) {
    return { ok: false, value: null };
  }
}

export function makeSeed(random) {
  let n = 0;
  if (typeof random === 'function') {
    const r = Number(random());
    if (Number.isFinite(r)) n = Math.floor(Math.abs(r) * 4294967296) >>> 0;
  } else {
    try {
      if (typeof crypto !== 'undefined' && crypto.getRandomValues) {
        const buf = new Uint32Array(1);
        crypto.getRandomValues(buf);
        n = buf[0] >>> 0;
      }
    } catch (e) { n = 0; }
    if (!n) n = (Date.now() ^ 0x9e3779b9) >>> 0;
  }
  return (n >>> 0) || 0x1a2b3c4d;
}

export function normalizeStashValue(value) {
  const out = {};
  const src = value && typeof value === 'object' ? value : {};
  for (const id of RESOURCE_IDS) out[id] = clampInt(src[id], 0);
  for (const [alias, id] of Object.entries(LEGACY_RESOURCE_ALIASES)) {
    if (src[id] === undefined && src[alias] !== undefined) out[id] = clampInt(src[alias], 0);
  }
  return out;
}

export function normalizeWallet(value) {
  const out = {};
  const src = value && typeof value === 'object' ? value : {};
  for (const id of RESOURCE_IDS) out[id] = clampInt(src[id], 0);
  for (const [alias, id] of Object.entries(LEGACY_RESOURCE_ALIASES)) {
    if (src[id] === undefined && src[alias] !== undefined) out[id] = clampInt(src[alias], 0);
  }
  return out;
}

export function normalizeHaul(value) {
  const out = {};
  const src = value && typeof value === 'object' ? value : {};
  for (const id of HAUL_IDS) out[id] = clampInt(src[id], 0);
  return out;
}

function pieceFullHp(type, tier) {
  const base = PIECE_BASE_HP[type] || 100;
  return Math.max(1, Math.round(base * (TIER_MULT[tier - 1] || 1)));
}

export function normalizePieceV2(raw) {
  if (!raw || typeof raw !== 'object') return null;
  const type = String(raw.t || raw.type || '').trim();
  if (!type) return null;
  let x, y;
  if (Number.isFinite(Number(raw.x)) && Number.isFinite(Number(raw.y))) {
    x = Math.round(Number(raw.x));
    y = Math.round(Number(raw.y));
  } else if (Array.isArray(raw.cell) && raw.cell.length === 2) {
    x = Math.round(Number(raw.cell[0]) * 4);
    y = Math.round(Number(raw.cell[1]) * 4);
    if (!Number.isFinite(x) || !Number.isFinite(y)) return null;
  } else return null;
  const r = raw.r !== undefined ? (raw.r ? 1 : 0) : (raw.rot ? 1 : 0);
  const tier = clampInt(raw.tier, 1, 5, 1);
  const full = pieceFullHp(type, tier);
  const hp = Number.isFinite(Number(raw.hp)) ? clampNum(raw.hp, 0, full, full) : full;
  return { t: type, x, y, r, hp: Math.round(hp), tier };
}

export function normalizeBaseV2(raw, legacy = false) {
  const src = raw && typeof raw === 'object' ? raw : {};
  const isLegacy = legacy || src.version === 1 || (Array.isArray(src.pieces) && src.pieces.some((p) => p && (p.type || Array.isArray(p.cell))));
  const pieces = [];
  for (const p of Array.isArray(src.pieces) ? src.pieces : []) {
    if (pieces.length >= 64) break;
    const n = normalizePieceV2(isLegacy && p && p.type && p.cell && p.x === undefined ? p : p);
    if (!n) continue;
    // Legacy layouts had no overlap rules for duplicate cells; keep order.
    pieces.push(n);
  }
  const siteId = src.siteId ? String(src.siteId) : null;
  return {
    version: 2,
    siteId,
    wild: !!src.wild,
    pieces,
  };
}

function normalizeGateKey(k, legacy = false) {
  const parts = String(k).split('|');
  if (parts.length !== 3) return null;
  const [type, xy, rot] = parts;
  const c = String(xy).split(',');
  if (c.length !== 2) return null;
  const x = Number(c[0]), y = Number(c[1]);
  if (!Number.isFinite(x) || !Number.isFinite(y)) return null;
  const qx = legacy ? Math.round(x * 4) : Math.round(x);
  const qy = legacy ? Math.round(y * 4) : Math.round(y);
  return type + '|' + qx + ',' + qy + '|' + (Number(rot) ? 1 : 0);
}

function normalizeGates(raw, legacy = false) {
  const out = {};
  const src = raw && typeof raw === 'object' ? raw : {};
  for (const [siteId, gates] of Object.entries(src)) {
    if (!gates || typeof gates !== 'object') continue;
    const map = {};
    for (const [k, v] of Object.entries(gates)) {
      const nk = k.split('|').length === 3 ? normalizeGateKey(k, legacy) : k;
      if (nk) map[nk] = !!v;
    }
    if (Object.keys(map).length) out[String(siteId)] = map;
  }
  return out;
}

function normalizeArchives(raw) {
  const out = {};
  const src = raw && typeof raw === 'object' ? raw : {};
  for (const [siteId, layout] of Object.entries(src)) {
    const b = normalizeBaseV2(layout, layout && layout.version === 1);
    b.siteId = siteId;
    out[String(siteId)] = b;
  }
  return out;
}

function normalizeStashMap(raw) {
  const out = {};
  const src = raw && typeof raw === 'object' ? raw : {};
  for (const [siteId, val] of Object.entries(src)) out[String(siteId)] = normalizeStashValue(val);
  return out;
}

function normalizeHearth(raw, pieces) {
  if (!raw || typeof raw !== 'object') return null;
  const siteId = raw.siteId ? String(raw.siteId) : null;
  if (!siteId) return null;
  const pieceIndex = clampInt(raw.pieceIndex, 0, Math.max(0, pieces.length - 1), 0);
  return { siteId, pieceIndex, tier: clampInt(raw.tier, 1, 5, 1) };
}

function normalizeLoot(raw) {
  const src = raw && typeof raw === 'object' ? raw : {};
  const searched = {};
  for (const [id, val] of Object.entries(src.searched && typeof src.searched === 'object' ? src.searched : {})) {
    const n = Math.max(0, Math.round(Number(val)));
    if (String(id) && Number.isFinite(n)) searched[String(id)] = n;
  }
  const discovered = Array.isArray(src.discovered) ? [...new Set(src.discovered.filter((s) => typeof s === 'string'))] : [];
  const pitySrc = src.pity && typeof src.pity === 'object' ? src.pity : {};
  const pity = {
    sinceRare: clampInt(pitySrc.sinceRare, 0),
    sinceLegendary: clampInt(pitySrc.sinceLegendary, 0),
    total: clampInt(pitySrc.total, 0),
  };
  const tilt = {};
  if (src.tilt && typeof src.tilt === 'object') {
    for (const [k, v] of Object.entries(src.tilt)) {
      if (Number.isFinite(Number(v))) tilt[String(k)] = Number(v);
    }
  }
  const bSrc = src.broadcast && typeof src.broadcast === 'object' ? src.broadcast : {};
  const broadcast = {
    day: clampInt(bSrc.day, 1, Number.MAX_SAFE_INTEGER, 1),
    placeId: typeof bSrc.placeId === 'string' ? bSrc.placeId : null,
    expiresDay: clampInt(bSrc.expiresDay, 1, Number.MAX_SAFE_INTEGER, 1),
  };
  return { version: 2, searched, discovered, pity, tilt, broadcast };
}

function normalizeSiege(raw) {
  const src = raw && typeof raw === 'object' ? raw : {};
  const traps = {};
  if (src.traps && typeof src.traps === 'object') {
    for (const [siteId, list] of Object.entries(src.traps)) {
      if (Array.isArray(list)) traps[String(siteId)] = list.filter((t) => t && typeof t === 'object').slice(0, 200).map((t) => ({ ...t }));
    }
  }
  return {
    version: 2,
    heat: clampInt(src.heat, 0, 100, 0),
    traps,
    decayDay: clampInt(src.decayDay, 1, Number.MAX_SAFE_INTEGER, 1),
    lastReport: src.lastReport && typeof src.lastReport === 'object' ? { ...src.lastReport } : null,
  };
}

function normalizeRisk(raw) {
  const src = raw && typeof raw === 'object' ? raw : {};
  const arr = (v) => (Array.isArray(v) ? [...new Set(v.filter((s) => typeof s === 'string'))] : []);
  const routeSrc = src.route && typeof src.route === 'object' ? src.route : {};
  const beaconSrc = src.beacon && typeof src.beacon === 'object' ? src.beacon : {};
  return {
    version: 2,
    discovered: arr(src.discovered),
    keys: arr(src.keys),
    route: {
      targets: arr(routeSrc.targets),
      vehicle: typeof routeSrc.vehicle === 'string' ? routeSrc.vehicle : 'skate',
    },
    beacon: {
      stage: clampInt(beaconSrc.stage, 0, 100, 0),
      powered: !!beaconSrc.powered,
      ending: typeof beaconSrc.ending === 'string' ? beaconSrc.ending : null,
    },
    factions: src.factions && typeof src.factions === 'object' ? { ...src.factions } : {},
  };
}

function normalizeEconomy(raw) {
  const src = raw && typeof raw === 'object' ? raw : {};
  const crafted = {};
  for (const [id, v] of Object.entries(src.crafted && typeof src.crafted === 'object' ? src.crafted : {})) {
    const n = clampInt(v, 0);
    if (String(id)) crafted[String(id)] = n;
  }
  return {
    version: 2,
    learned: Array.isArray(src.learned) ? [...new Set(src.learned.filter((s) => typeof s === 'string'))] : [],
    crafted,
    salvaged: clampInt(src.salvaged, 0),
  };
}

function normalizeSurvival(raw) {
  const src = raw && typeof raw === 'object' ? raw : {};
  return {
    objIndex: clampInt(src.objIndex, 0, 9999, 0),
    lastReport: src.lastReport && typeof src.lastReport === 'object' ? { ...src.lastReport } : null,
    cycle: clampStat(src.cycle, 0, 2000, 0),
    health: clampStat(src.health, 0, 100, 100),
    hunger: clampStat(src.hunger, 0, 100, 80),
    thirst: clampStat(src.thirst, 0, 100, 80),
    stamina: clampStat(src.stamina, 0, 100, 100),
  };
}

// Storage slice (backpack/trunk/crates): persisted via storage_wiring.
// Pre-storage profiles migrate haul -> backpack (grandfathered) and the
// per-site stash ledger -> crate banks, minus the legacy mirror amount at
// the current site so stock is never duplicated. Wallet stays base stock.
function stashPiecesBySite(base) {
  const out = {};
  const count = (pieces) => (Array.isArray(pieces) ? pieces : [])
    .filter((p) => p && p.t === 'stash' && Number(p.hp) > 0).length;
  if (base && base.siteId) out[base.siteId] = count(base.pieces);
  for (const [siteId, layout] of Object.entries((base && base.archives) || {})) {
    out[siteId] = Math.max(out[siteId] || 0, count(layout && layout.pieces));
  }
  return out;
}

export function normalizeStorageSlice(raw, profileLike) {
  const siteId = profileLike && profileLike.base && profileLike.base.siteId
    ? String(profileLike.base.siteId) : null;
  if (raw && typeof raw === 'object' && (raw.backpack || raw.vehicle || raw.cratesBySite || raw.crates)) {
    return serializeStorageWiring(normalizeStorageWiring(raw, siteId));
  }
  const base = (profileLike && profileLike.base) || {};
  return serializeStorageWiring(migrateProfileStorage({
    haul: profileLike && profileLike.haul,
    wallet: profileLike && profileLike.wallet,
    stashBySite: base.stash || {},
    stashPiecesBySite: stashPiecesBySite(base),
    currentSiteId: base.siteId || null,
  }));
}

export function defaultProfile(seed = 0x1a2b3c4d) {
  return {
    version: 2,
    seed: (Number(seed) >>> 0) || 0x1a2b3c4d,
    day: 1,
    wallet: { ...START_WALLET },
    haul: normalizeHaul({}),
    base: { version: 2, siteId: 'turner-1205-white-house', wild: false, pieces: [], archives: {}, gates: {}, stash: {}, hearth: null },
    loot: normalizeLoot({}),
    siege: normalizeSiege({}),
    risk: normalizeRisk({}),
    economy: normalizeEconomy({}),
    survival: normalizeSurvival({}),
    storage: normalizeStorageSlice(null, null),
    flags: {},
  };
}

export function normalizeProfile(raw, seedFallback) {
  const src = raw && typeof raw === 'object' ? raw : {};
  const out = defaultProfile(Number.isFinite(Number(src.seed)) ? Number(src.seed) : seedFallback);
  out.day = clampInt(src.day, 1, Number.MAX_SAFE_INTEGER, 1);
  out.wallet = normalizeWallet(src.wallet);
  out.haul = normalizeHaul(src.haul);
  const baseSrc = src.base && typeof src.base === 'object' ? src.base : {};
  const base = normalizeBaseV2(baseSrc, false);
  base.archives = normalizeArchives(baseSrc.archives);
  base.gates = normalizeGates(baseSrc.gates);
  base.stash = normalizeStashMap(baseSrc.stash);
  base.hearth = normalizeHearth(baseSrc.hearth, base.pieces);
  if (!base.siteId) base.siteId = 'turner-1205-white-house';
  out.base = base;
  out.loot = normalizeLoot(src.loot);
  out.siege = normalizeSiege(src.siege);
  out.risk = normalizeRisk(src.risk);
  out.economy = normalizeEconomy(src.economy);
  out.survival = normalizeSurvival(src.survival);
  out.storage = normalizeStorageSlice(src.storage, out);
  out.flags = src.flags && typeof src.flags === 'object' ? { ...src.flags } : {};
  return out;
}

// Build a v2 profile from the legacy keys. Never throws. Returns
// { profile, migrated:boolean, errors:[{reason,message}] }.
export function migrateLegacy({ storage = null, seed, random } = {}) {
  const errors = [];
  const profile = defaultProfile(Number.isFinite(Number(seed)) ? Number(seed) : makeSeed(random));
  let hadLegacy = false;
  const read = (key, label) => {
    const text = storage ? safeRead(storage, key) : null;
    if (!text) return null;
    hadLegacy = true;
    const parsed = safeParse(text);
    if (!parsed.ok) {
      errors.push({ reason: 'legacy-corrupt', message: 'Old ' + label + ' save was unreadable; skipped.' });
      return null;
    }
    return parsed.value;
  };

  const sur = read(LEGACY_KEYS.survival, 'day');
  if (sur && sur.version === 1) {
    profile.day = clampInt(sur.day, 1, Number.MAX_SAFE_INTEGER, 1);
    profile.survival.objIndex = clampInt(sur.objIndex, 0, 9999, 0);
    profile.survival.lastReport = sur.lastReport && typeof sur.lastReport === 'object' ? { ...sur.lastReport } : null;
  }

  const inv = read(LEGACY_KEYS.inventory, 'inventory');
  if (inv && inv.version === 1) {
    profile.wallet = normalizeWallet(inv);
    // normalizeWallet only reads canonical ids; legacy inventory uses wood/cloth/metal already.
  } else {
    profile.wallet = { ...START_WALLET };
  }

  const baseV1 = read(LEGACY_KEYS.base, 'base');
  const claim = read(LEGACY_KEYS.claim, 'claim');
  const sites = read(LEGACY_KEYS.sites, 'archives');
  const gates = read(LEGACY_KEYS.gates, 'gates');
  const stash = read(LEGACY_KEYS.stash, 'stash');

  if (baseV1 || claim) {
    const base = normalizeBaseV2(baseV1 || {}, true);
    base.siteId = (baseV1 && baseV1.siteId) || (claim && claim.siteId) || base.siteId || 'turner-1205-white-house';
    profile.base = { ...profile.base, ...base };
    const firstFire = base.pieces.findIndex((p) => p.t === 'campfire');
    if (firstFire >= 0) profile.base.hearth = { siteId: base.siteId, pieceIndex: firstFire, tier: base.pieces[firstFire].tier };
  }
  if (sites && typeof sites === 'object') {
    // sites v1 value: {siteId: layout}. Old layouts carry version 1.
    profile.base.archives = normalizeArchives(sites);
  }
  if (gates && typeof gates === 'object') profile.base.gates = normalizeGates(gates, true);
  if (stash && typeof stash === 'object' && stash.sites && typeof stash.sites === 'object') {
    profile.base.stash = normalizeStashMap(stash.sites);
  }

  profile.storage = normalizeStorageSlice(null, profile);
  return { profile, migrated: hadLegacy, errors };
}

function storageUnavailable() {
  return { ok: false, reason: 'storage', message: 'Saving failed: storage is unavailable' };
}

function preserveRecovery(storage, raw) {
  if (!storage || typeof raw !== 'string' || !raw) return;
  try {
    const existing = storage.getItem(SAVE_RECOVERY_KEY);
    if (!existing) storage.setItem(SAVE_RECOVERY_KEY, raw);
  } catch (e) { /* recovery is best effort; main stays intact until the next save */ }
}

export function loadProfile({ storage = null, seed, random } = {}) {
  let effectiveSeed = Number.isFinite(Number(seed)) ? Number(seed) : null;
  if (!storage) {
    return { ok: true, migrated: false, source: 'memory', profile: defaultProfile(effectiveSeed == null ? makeSeed(random) : effectiveSeed), errors: [] };
  }

  let raw = null;
  let readFailed = false;
  try { raw = storage.getItem(SAVE_KEY); } catch (e) { readFailed = true; }

  if (readFailed) {
    return {
      ok: false, migrated: false, source: 'memory', profile: defaultProfile(effectiveSeed == null ? makeSeed(random) : effectiveSeed),
      errors: [{ reason: 'storage', message: 'Could not read the save; playing without loading it.' }],
    };
  }

  if (raw) {
    const parsed = safeParse(raw);
    if (parsed.ok && parsed.value.version === SAVE_VERSION) {
      const profile = normalizeProfile(parsed.value, effectiveSeed);
      return { ok: true, migrated: false, source: 'main', profile, errors: [] };
    }
    // Corrupt or unknown/future version: keep the raw main in the recovery
    // key (never rotated by saveProfile), then try the backup.
    preserveRecovery(storage, raw);
    let bakText = null;
    try { bakText = storage.getItem(SAVE_BAK_KEY); } catch (e) { bakText = null; }
    const bak = safeParse(bakText);
    if (bak.ok && bak.value.version === SAVE_VERSION) {
      const profile = normalizeProfile(bak.value, effectiveSeed);
      return {
        ok: true, migrated: false, source: 'backup', profile,
        errors: [{ reason: 'save-corrupt', message: 'Main save was damaged; restored the last good backup.' }],
      };
    }
    // Preserve the corrupt main in .bak when the backup is empty or bad.
    if (!bak.ok) { try { storage.setItem(SAVE_BAK_KEY, raw); } catch (e) { /* keep raw in main */ } }
    return {
      ok: false, migrated: false, source: 'fresh', needsExplicitReset: true, profile: defaultProfile(effectiveSeed == null ? makeSeed(random) : effectiveSeed),
      errors: [{ reason: 'save-corrupt', message: 'Save was damaged and no backup worked; started a fresh run.' }],
    };
  }

  const legacy = migrateLegacy({ storage, seed: effectiveSeed == null ? undefined : effectiveSeed, random });
  if (legacy.migrated) {
    const saved = saveProfile(legacy.profile, { storage });
    if (!saved.ok) legacy.errors.push({ reason: 'storage', message: saved.message });
    return { ok: saved.ok, migrated: true, source: 'legacy', profile: legacy.profile, errors: legacy.errors };
  }
  return {
    ok: true, migrated: false, source: 'fresh',
    profile: defaultProfile(effectiveSeed == null ? makeSeed(random) : effectiveSeed),
    errors: legacy.errors,
  };
}

export function saveProfile(profile, { storage = null } = {}) {
  if (!storage) return { ok: true }; // in-memory only
  const normalized = normalizeProfile(profile);
  let text;
  try { text = JSON.stringify(normalized); } catch (e) {
    return { ok: false, reason: 'save-data', message: 'Saving failed: save data was invalid' };
  }
  let old = null;
  try { old = storage.getItem(SAVE_KEY); } catch (e) { old = null; }
  if (old) {
    const prev = safeParse(old);
    if (prev.ok && prev.value.version === SAVE_VERSION) {
      try { storage.setItem(SAVE_BAK_KEY, old); } catch (e) { /* backup is best effort; main write still attempted */ }
    } else {
      // Never rotate a corrupt/future main into .bak (that would overwrite
      // the last good backup); keep it in the recovery key instead.
      preserveRecovery(storage, old);
    }
  }
  try {
    storage.setItem(SAVE_KEY, text);
    return { ok: true };
  } catch (e) {
    return storageUnavailable();
  }
}

export function clearProfile(storage) {
  if (!storage) return true;
  try {
    storage.removeItem(SAVE_KEY);
    storage.removeItem(SAVE_BAK_KEY);
    storage.removeItem(SAVE_RECOVERY_KEY);
    return true;
  } catch (e) { return false; }
}
