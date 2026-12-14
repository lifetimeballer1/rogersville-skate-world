// Rogersville skate world — shell-side survival inventory/economy.
//
// Standalone: no DOM, no game.js imports. The caller owns the UI and the
// placement flow; this module owns the wallet and the piece costs.
//
// Storage shape (rsw.inventory.v1):
//   { "version": 1, "wood": 0, "cloth": 0, "metal": 0 }
//
// Costs come from data/game/base_pieces.json. The caller can pass `types`
// (for example base.listTypes()) to avoid a second fetch.

export const INVENTORY_VERSION = 1;
export const INVENTORY_STORAGE_KEY = 'rsw.inventory.v1';
export const RESOURCES = Object.freeze(['wood', 'cloth', 'metal']);
export const STARTING_GRANT = Object.freeze({ wood: 40, cloth: 10, metal: 10 });

const REASON_TEXT = {
  ok: 'OK',
  'not-ready': 'Piece costs are not loaded yet',
  'unknown-type': 'Unknown piece type',
  insufficient: 'Not enough resources',
  'bad-data': 'Saved inventory is corrupt or from another version',
  storage: 'Inventory storage is unavailable',
  load: 'Could not load piece costs',
};

function normalizeAmount(value) {
  const n = Number(value);
  return Number.isFinite(n) && n > 0 ? Math.floor(n) : 0;
}

function normalizeResources(raw) {
  const out = {};
  for (const k of RESOURCES) out[k] = normalizeAmount(raw && raw[k]);
  return out;
}

function normalizeCost(raw) {
  return normalizeResources(raw);
}

function formatCost(cost) {
  const parts = RESOURCES.filter((k) => (cost[k] || 0) > 0).map((k) => `${cost[k]} ${k}`);
  return parts.length ? parts.join(', ') : 'free';
}

async function fetchJson(rel) {
  const url = new URL(rel, import.meta.url);
  const res = await fetch(url.href);
  if (!res.ok) throw new Error(`${rel} HTTP ${res.status}`);
  return res.json();
}

/**
 * Create the shell-side wallet.
 * opts: { storage?, storageKey?, types?, startingGrant? }
 * - storage: localStorage-like {getItem,setItem,removeItem}; absent = memory only.
 * - types: array of {type,label,cost} (base.listTypes()); absent = fetch the json.
 * - startingGrant: defaults to 40 wood / 10 cloth / 10 metal.
 */
export function createBaseEconomy(opts = {}) {
  const storage = opts.storage || null;
  const storageKey = opts.storageKey || INVENTORY_STORAGE_KEY;
  const startingGrant = normalizeResources(opts.startingGrant || STARTING_GRANT);
  const listeners = new Set();
  const types = new Map();
  let loaded = false;
  let resources = { ...startingGrant };

  function emit(level, reason, message, extra) {
    const msg = { level, reason, message: message || REASON_TEXT[reason] || reason, ...(extra || {}) };
    for (const cb of listeners) {
      try { cb(msg); } catch (e) { /* listener errors must not break the wallet */ }
    }
    return msg;
  }

  function fail(reason, extra) {
    return { ok: false, reason, message: REASON_TEXT[reason] || reason, ...(extra || {}) };
  }

  function inventory() {
    return { ...resources };
  }

  function save() {
    if (!storage) return { ok: true, memory: true };
    try {
      storage.setItem(storageKey, JSON.stringify({ version: INVENTORY_VERSION, ...resources }));
      return { ok: true };
    } catch (e) {
      const message = `Saving inventory failed: ${e && e.message ? e.message : e}`;
      emit('error', 'storage', message);
      return { ok: false, reason: 'storage', message };
    }
  }

  function resetToGrant(reason, message) {
    resources = { ...startingGrant };
    const saved = save();
    emit('error', reason, message);
    return {
      ok: true, fresh: true, reset: true, reason, message,
      inventory: inventory(), saved: saved.ok,
      ...(saved.ok ? {} : { storageError: saved.message }),
    };
  }

  function load() {
    let text = null;
    if (storage) {
      try {
        text = storage.getItem(storageKey);
      } catch (e) {
        resources = { ...startingGrant };
        const message = `Reading inventory failed: ${e && e.message ? e.message : e}`;
        emit('error', 'storage', message);
        return { ok: true, fresh: true, inventory: inventory(), saved: false, storageError: message };
      }
    }
    if (text == null) {
      resources = { ...startingGrant };
      const saved = save();
      emit('info', 'ok', `Starting inventory granted: ${formatCost(startingGrant)}`);
      return {
        ok: true, fresh: true, inventory: inventory(), saved: saved.ok,
        ...(saved.ok ? {} : { storageError: saved.message }),
      };
    }
    let raw;
    try {
      raw = JSON.parse(text);
    } catch (e) {
      return resetToGrant('bad-data', `Saved inventory is corrupt JSON: ${e && e.message ? e.message : e}`);
    }
    if (!raw || typeof raw !== 'object' || raw.version !== INVENTORY_VERSION) {
      return resetToGrant('bad-data', `Saved inventory has wrong shape or version (expected version ${INVENTORY_VERSION})`);
    }
    resources = normalizeResources(raw);
    return { ok: true, fresh: false, inventory: inventory(), saved: true };
  }

  function costOf(type) {
    const rec = types.get(type);
    return rec ? { ...rec.cost } : null;
  }

  function missing(type) {
    const rec = types.get(type);
    if (!rec) return null;
    const out = {};
    for (const k of RESOURCES) out[k] = Math.max(0, (rec.cost[k] || 0) - (resources[k] || 0));
    return out;
  }

  function canAfford(type) {
    if (!loaded) return false;
    const rec = types.get(type);
    if (!rec) return false;
    return RESOURCES.every((k) => (resources[k] || 0) >= (rec.cost[k] || 0));
  }

  function charge(type) {
    if (!loaded) {
      const r = fail('not-ready', { type });
      emit('error', r.reason, r.message, r);
      return r;
    }
    const rec = types.get(type);
    if (!rec) {
      const r = fail('unknown-type', { type });
      emit('error', r.reason, r.message, r);
      return r;
    }
    const short = {};
    let shortAny = false;
    for (const k of RESOURCES) {
      short[k] = Math.max(0, (rec.cost[k] || 0) - (resources[k] || 0));
      if (short[k] > 0) shortAny = true;
    }
    if (shortAny) {
      const r = {
        ok: false, reason: 'insufficient', type,
        cost: { ...rec.cost }, missing: short, inventory: inventory(),
        message: REASON_TEXT.insufficient,
      };
      emit('error', 'insufficient', `${rec.label} needs ${formatCost(short)}`, r);
      return r;
    }
    for (const k of RESOURCES) resources[k] -= rec.cost[k] || 0;
    const saved = save();
    const r = { ok: true, type, cost: { ...rec.cost }, inventory: inventory(), saved: saved.ok };
    if (!saved.ok) r.storageError = saved.message;
    emit('info', 'ok', `Paid ${formatCost(rec.cost)} for ${rec.label}`, r);
    return r;
  }

  function refund(type) {
    if (!loaded) {
      const r = fail('not-ready', { type });
      emit('error', r.reason, r.message, r);
      return r;
    }
    const rec = types.get(type);
    if (!rec) {
      const r = fail('unknown-type', { type });
      emit('error', r.reason, r.message, r);
      return r;
    }
    for (const k of RESOURCES) resources[k] += rec.cost[k] || 0;
    const saved = save();
    const r = { ok: true, type, cost: { ...rec.cost }, inventory: inventory(), saved: saved.ok };
    if (!saved.ok) r.storageError = saved.message;
    emit('info', 'ok', `Refunded ${formatCost(rec.cost)} for ${rec.label}`, r);
    return r;
  }

  function grant(resourcesIn) {
    const granted = {};
    for (const k of RESOURCES) {
      const n = normalizeAmount(resourcesIn && resourcesIn[k]);
      if (n > 0) {
        resources[k] += n;
        granted[k] = n;
      }
    }
    const saved = save();
    const r = { ok: true, granted, inventory: inventory(), saved: saved.ok };
    if (!saved.ok) r.storageError = saved.message;
    if (Object.keys(granted).length) emit('info', 'ok', `Granted ${formatCost(granted)}`, r);
    return r;
  }

  function reset() {
    resources = { ...startingGrant };
    const saved = save();
    const r = { ok: true, inventory: inventory(), saved: saved.ok };
    if (!saved.ok) r.storageError = saved.message;
    emit('info', 'ok', 'Inventory reset to the starting grant', r);
    return r;
  }

  function listTypes() {
    return [...types.values()].map((r) => ({ type: r.type, label: r.label, cost: { ...r.cost } }));
  }

  function onMessage(cb) {
    if (typeof cb !== 'function') return () => {};
    listeners.add(cb);
    return () => listeners.delete(cb);
  }

  const ready = (async () => {
    try {
      let list = opts.types;
      if (!list) {
        const data = await fetchJson('../data/game/base_pieces.json');
        list = Array.isArray(data) ? data : data && data.pieces;
      }
      if (!Array.isArray(list) || !list.length) throw new Error('base_pieces.json has no pieces[]');
      for (const rec of list) {
        if (!rec || typeof rec.type !== 'string' || !rec.type) continue;
        types.set(rec.type, {
          type: rec.type,
          label: typeof rec.label === 'string' && rec.label ? rec.label : rec.type,
          cost: normalizeCost(rec.cost),
        });
      }
      if (!types.size) throw new Error('no usable piece types');
      loaded = true;
      return true;
    } catch (e) {
      loaded = false;
      emit('error', 'load', `Could not load piece costs: ${e && e.message ? e.message : e}`);
      return false;
    }
  })();

  return {
    ready,
    isReady: () => loaded,
    load,
    save,
    inventory,
    reset,
    listTypes,
    costOf,
    missing,
    canAfford,
    charge,
    refund,
    grant,
    onMessage,
  };
}
