// Survival save recovery, legacy storage shape, piece HP and survival fields.
// Run: node tests/js/survival_save_test.mjs
import assert from 'node:assert/strict';
import {
  SAVE_KEY, SAVE_BAK_KEY, SAVE_RECOVERY_KEY, SAVE_VERSION,
  defaultProfile, normalizeProfile, loadProfile, saveProfile, clearProfile,
  normalizePieceV2, normalizeStorageSlice,
} from '../../web/survival_save.js';
import { normalizeStorageWiring } from '../../web/storage_wiring.js';

let n = 0;
const ok = (c, m) => { assert.ok(c, m); n++; };
const eq = (a, b, m) => { assert.deepStrictEqual(a, b, m); n++; };

const memStorage = (seed = {}) => {
  const m = new Map(Object.entries(seed));
  return {
    getItem: (k) => (m.has(k) ? m.get(k) : null),
    setItem: (k, v) => { m.set(k, String(v)); },
    removeItem: (k) => { m.delete(k); },
  };
};

// ---- 1. corrupt main is preserved in a recovery key across later saves -----
{
  const storage = memStorage();
  const corrupt = '{"version":2,"day":9,"flags":';
  storage.setItem(SAVE_KEY, corrupt);
  const first = loadProfile({ storage });
  eq(first.ok, false, 'corrupt main with no backup needs explicit reset');
  eq(first.needsExplicitReset, true, 'needsExplicitReset stays in the return shape');
  eq(first.source, 'fresh', 'source stays fresh');
  eq(storage.getItem(SAVE_RECOVERY_KEY), corrupt, 'raw corrupt main kept in recovery key');

  saveProfile(defaultProfile(11), { storage });
  saveProfile(defaultProfile(12), { storage });
  eq(storage.getItem(SAVE_RECOVERY_KEY), corrupt, 'recovery key survives two saves');
  ok(storage.getItem(SAVE_KEY) !== corrupt, 'main was replaced by the new profile');
  const loaded = loadProfile({ storage });
  eq(loaded.ok, true, 'new main loads after recovery');
  eq(loaded.source, 'main', 'new main is the source');
}

// Corrupt main with a valid backup restores backup and still preserves raw main.
{
  const storage = memStorage();
  const good = defaultProfile(21);
  good.day = 4;
  saveProfile(good, { storage });
  saveProfile(good, { storage }); // rotates the first good main into .bak
  const goodText = storage.getItem(SAVE_BAK_KEY);
  storage.setItem(SAVE_KEY, 'not json');
  const loaded = loadProfile({ storage });
  eq(loaded.ok, true, 'valid backup restores');
  eq(loaded.source, 'backup', 'source is backup');
  eq(loaded.profile.day, 4, 'backup profile content restored');
  eq(storage.getItem(SAVE_RECOVERY_KEY), 'not json', 'corrupt main preserved even when backup works');
  eq(storage.getItem(SAVE_BAK_KEY), goodText, 'good backup not overwritten by corrupt main');
}

// ---- 2. future-version main is preserved, not silently lost ----------------
{
  const storage = memStorage();
  const future = JSON.stringify({ version: SAVE_VERSION + 1, day: 42, flags: { future: true } });
  storage.setItem(SAVE_KEY, future);
  const loaded = loadProfile({ storage });
  eq(loaded.ok, false, 'future version with no backup needs explicit reset');
  eq(loaded.needsExplicitReset, true, 'future version flags explicit reset');
  eq(storage.getItem(SAVE_RECOVERY_KEY), future, 'future raw main preserved in recovery key');
  saveProfile(defaultProfile(31), { storage });
  saveProfile(defaultProfile(32), { storage });
  eq(storage.getItem(SAVE_RECOVERY_KEY), future, 'future raw survives later saves');
}

// saveProfile alone also preserves a corrupt main before overwriting it.
{
  const storage = memStorage();
  storage.setItem(SAVE_KEY, '{broken');
  saveProfile(defaultProfile(41), { storage });
  eq(storage.getItem(SAVE_RECOVERY_KEY), '{broken', 'saveProfile preserves corrupt main it replaces');
}

// clearProfile removes main, backup and recovery.
{
  const storage = memStorage();
  storage.setItem(SAVE_KEY, 'a');
  storage.setItem(SAVE_BAK_KEY, 'b');
  storage.setItem(SAVE_RECOVERY_KEY, 'c');
  eq(clearProfile(storage), true, 'clearProfile succeeds');
  eq(storage.getItem(SAVE_KEY), null, 'main cleared');
  eq(storage.getItem(SAVE_BAK_KEY), null, 'backup cleared');
  eq(storage.getItem(SAVE_RECOVERY_KEY), null, 'recovery cleared');
}

// ---- 3. legacy/forward-compat {crates:[...]} storage shape -----------------
{
  const crate = { id: 'crate-1', defId: 'storage_crate', items: { food: 20, wood: 4 } };
  const raw = { version: 1, crates: [crate] };
  const state = normalizeStorageWiring(raw, 'home-site');
  eq(state.cratesBySite['home-site'].length, 1, 'crates shape maps to current site when siteId given');
  eq(state.cratesBySite['home-site'][0].items.food, 20, 'crate contents kept');
  ok(!state.cratesBySite.__legacy, 'no __legacy bucket when siteId given');

  const legacy = normalizeStorageWiring(raw);
  ok(legacy.cratesBySite.__legacy && legacy.cratesBySite.__legacy.length === 1,
    'direct call without siteId still keeps __legacy fallback');

  const slice = normalizeStorageSlice(raw, { base: { siteId: 'home-site' } });
  eq(slice.cratesBySite['home-site'][0].items.food, 20, 'normalizeStorageSlice keeps raw.crates');
  ok(!slice.cratesBySite.__legacy, 'normalizeStorageSlice remaps __legacy');

  const profile = normalizeProfile({
    base: { siteId: 'home-site' },
    storage: { crates: [crate] },
  }, 7);
  eq(profile.storage.cratesBySite['home-site'][0].items.food, 20,
    'normalizeProfile migrates crates shape to the current site');

  const oldSaved = normalizeStorageSlice(
    { cratesBySite: { __legacy: [crate] } }, { base: { siteId: 'home-site' } });
  eq(oldSaved.cratesBySite['home-site'][0].items.food, 20,
    'previously parked __legacy crates remap to current site');
}

// ---- 4. piece base HP matches data/game/base_pieces.json -------------------
{
  eq(normalizePieceV2({ t: 'barricade', x: 0, y: 0, tier: 1 }).hp, 45, 'barricade base HP 45');
  eq(normalizePieceV2({ t: 'board_rack', x: 0, y: 0, tier: 1 }).hp, 60, 'board_rack base HP 60');
  eq(normalizePieceV2({ t: 'beacon', x: 0, y: 0, tier: 1 }).hp, 60, 'beacon base HP 60');
  eq(normalizePieceV2({ t: 'barricade', x: 0, y: 0, tier: 2 }).hp, 68, 'tier multiplier still applies');
  eq(normalizePieceV2({ t: 'wall', x: 0, y: 0, tier: 1 }).hp, 100, 'existing piece HP unchanged');
}

// ---- 5. survival clock/needs fields normalize safely -----------------------
{
  const fresh = defaultProfile(5);
  eq(fresh.survival.cycle, 0, 'cycle defaults to 0');
  eq(fresh.survival.health, 100, 'health defaults to 100');
  eq(fresh.survival.hunger, 80, 'hunger defaults to 80');
  eq(fresh.survival.thirst, 80, 'thirst defaults to 80');
  eq(fresh.survival.stamina, 100, 'stamina defaults to 100');

  const kept = normalizeProfile({
    survival: { objIndex: 2, lastReport: { day: 3 }, cycle: 123.5, health: 42, hunger: 17, thirst: 9, stamina: 55 },
  }, 6);
  eq(kept.survival.objIndex, 2, 'objIndex preserved');
  eq(kept.survival.lastReport, { day: 3 }, 'lastReport preserved');
  eq(kept.survival.cycle, 123.5, 'cycle preserved');
  eq(kept.survival.health, 42, 'health preserved');
  eq(kept.survival.hunger, 17, 'hunger preserved');
  eq(kept.survival.thirst, 9, 'thirst preserved');
  eq(kept.survival.stamina, 55, 'stamina preserved');

  const clamped = normalizeProfile({
    survival: { cycle: 9999, health: 500, hunger: -10, thirst: 'x', stamina: null },
  }, 7);
  eq(clamped.survival.cycle, 2000, 'cycle clamps to 2000');
  eq(clamped.survival.health, 100, 'health clamps to 100');
  eq(clamped.survival.hunger, 0, 'hunger clamps to 0');
  eq(clamped.survival.thirst, 80, 'invalid thirst falls back to 80');
  eq(clamped.survival.stamina, 100, 'null stamina falls back to 100');

  const storage = memStorage();
  saveProfile(kept, { storage });
  const loaded = loadProfile({ storage });
  eq(loaded.profile.survival.cycle, 123.5, 'cycle round-trips through save');
  eq(loaded.profile.survival.health, 42, 'health round-trips through save');
  eq(loaded.profile.survival.hunger, 17, 'hunger round-trips through save');
  eq(loaded.profile.survival.thirst, 9, 'thirst round-trips through save');
  eq(loaded.profile.survival.stamina, 55, 'stamina round-trips through save');
}

console.log(`survival_save_test: ${n} checks passed`);
