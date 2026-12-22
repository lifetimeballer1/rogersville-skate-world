// Risk map: 15 POIs, risk tiers, hazards, locks/keys, discovery, vehicle rings,
// route planning, faction hooks and the Beacon endgame. Lead-owned wiring lives
// in web/game.js; this module is pure and imports cleanly in Node.
//
// Key representation: held keys are `key_<poiId>` strings stored in
// risk.keys. `grantKey` also accepts a bare POI id and normalises it.
// Locks are `none`, `key` or `vehicle`; no tool locks. Keys are reusable.
// `cleared` state is session-only (the v2 risk slice carries discovered, keys,
// route, beacon, factions). Hazard `effects.health` is a negative delta for
// the Lead to apply; `effects.items` is always an object (empty today).
// All action errors return {ok:false, reason, message}; the HUD/UI shows
// `message`. Malformed or missing data emits `error:hud` and leaves the map
// empty instead of throwing.
//
// Beacon stages (advanceBeacon accepts the id or 0..2 index):
//   0 survey: discovered first_light + north_gate, no cost
//   1 relay:  discovered stones + wallet metal 4, parts 2
//   2 power:  discovered ledger + wallet fuel 2, cloth 2; lights the Beacon
//             ending = ctx.ending ('signal'|'homestead') or 'homestead' when
//             ctx.hearth/hasHearth/homestead is true, else 'signal'.
// advanceBeacon/powerBeacon return `cost`; the Lead deducts it from wallet.
// `poisInRing`/`ringFor` measure from `from` when given, else {x:0,y:0}.
// Lock vehicle strings match game vehicle types (pickup, atv, ...).
//
// Header API (required by docs/SWARM_CONTRACTS.md §5.5):
//   POI_IDS, POI_RISK_LABELS, VEHICLE_RINGS, normalizePois(data),
//   createRiskMap({ data, seed?, onEvent? })

import { POI_IDS, RESOURCE_IDS } from './ids.js';

export { POI_IDS };

export const POI_RISK_LABELS = Object.freeze({
  1: 'Low', 2: 'Guarded', 3: 'Risky', 4: 'Dangerous', 5: 'Deadly',
});

// Reach in metres for one full tank/charge from a start point. Tuned for the
// Rogersville map so a skate reaches the strip and town, an ebike/ATV reaches
// the lake and LeeMid, and a truck reaches the far north and west sites.
export const VEHICLE_RINGS = Object.freeze({
  skate: 700,
  longboard: 700,
  bicycle: 1000,
  ebike: 1500,
  atv: 1800,
  taxi: 2600,
  car: 2800,
  suv: 3000,
  pickup: 3200,
});

export const VEHICLE_SPEEDS = Object.freeze({
  skate: 8, longboard: 8, bicycle: 7, ebike: 11, atv: 12,
  taxi: 13, car: 14, suv: 13, pickup: 14,
});

export const DEFAULT_VEHICLE_RING_M = 1200;
export const DEFAULT_VEHICLE_SPEED = 8;
export const ROUTE_ORIGIN = Object.freeze({ x: 0, y: 0 });

export const HAZARD_TYPES = Object.freeze([
  'fire', 'smoke', 'collapse', 'flood', 'electric', 'cold', 'toxin', 'noise',
]);

export const FACTION_RANGE = Object.freeze({ min: -100, max: 100 });

const BEACON_STAGES = Object.freeze([
  {
    id: 'survey', label: 'Survey the relays',
    keys: ['first_light', 'north_gate'], cost: {},
  },
  {
    id: 'relay', label: 'Build the relay at the Standing Stones',
    keys: ['stones'], cost: { metal: 4, parts: 2 },
  },
  {
    id: 'power', label: 'Light the Beacon',
    keys: ['ledger'], cost: { fuel: 2, cloth: 2 },
  },
]);

const HAZARD_HEALTH = {
  fire: 10, smoke: 6, collapse: 14, flood: 8,
  electric: 10, cold: 5, toxin: 7, noise: 0,
};

function clamp(v, min, max, fallback) {
  const n = Number(v);
  if (!Number.isFinite(n)) return fallback;
  return Math.max(min, Math.min(max, n));
}

function toInt(v, min, max, fallback) {
  return Math.round(clamp(v, min, max, fallback));
}

function round2(n) { return Math.round(n * 100) / 100; }

function titleCase(id) {
  return String(id || '').split(/[_-]+/).filter(Boolean)
    .map((w) => w.charAt(0).toUpperCase() + w.slice(1)).join(' ');
}

function clonePoi(poi, extra = {}) {
  return {
    ...poi,
    hazards: poi.hazards.map((h) => ({ ...h })),
    lock: { ...poi.lock },
    lootTags: [...poi.lootTags],
    ...extra,
  };
}

function normLock(raw, poiId) {
  const src = raw && typeof raw === 'object' ? raw : {};
  const type = src.type === 'key' || src.type === 'vehicle' ? src.type : 'none';
  if (type === 'key') {
    let keyId = typeof src.keyId === 'string' && src.keyId ? src.keyId : 'key_' + poiId;
    if (!keyId.startsWith('key_')) keyId = 'key_' + keyId;
    return { type: 'key', keyId, vehicle: null };
  }
  if (type === 'vehicle') {
    const vehicle = typeof src.vehicle === 'string' && src.vehicle ? src.vehicle.toLowerCase() : 'pickup';
    return { type: 'vehicle', keyId: null, vehicle };
  }
  return { type: 'none', keyId: null, vehicle: null };
}

function normHazards(raw, poiId) {
  if (!Array.isArray(raw)) return [];
  const out = [];
  const seen = new Set();
  raw.forEach((h, idx) => {
    if (!h || typeof h !== 'object') return;
    let id = typeof h.id === 'string' && h.id ? h.id : 'h_' + poiId + '_' + (idx + 1);
    if (seen.has(id)) id = id + '_' + (idx + 1);
    seen.add(id);
    const type = typeof h.type === 'string' && HAZARD_TYPES.includes(h.type) ? h.type : 'smoke';
    out.push({
      id,
      type,
      radius: toInt(h.radius, 1, 60, 8),
      severity: toInt(h.severity, 1, 3, 1),
    });
  });
  return out;
}

// Tolerant normaliser: returns only valid POI records with safe defaults.
// Accepts the data file object ({version, pois}) or a bare array.
export function normalizePois(data) {
  const raw = Array.isArray(data) ? data : (data && Array.isArray(data.pois) ? data.pois : []);
  const out = [];
  const seen = new Set();
  for (const r of raw) {
    if (!r || typeof r !== 'object') continue;
    const id = typeof r.id === 'string' ? r.id.trim() : '';
    if (!id || seen.has(id)) continue;
    const x = Number(r.x), y = Number(r.y);
    if (!Number.isFinite(x) || !Number.isFinite(y)) continue;
    seen.add(id);
    const lock = normLock(r.lock, id);
    out.push({
      id,
      name: typeof r.name === 'string' && r.name.trim() ? r.name.trim().slice(0, 60) : titleCase(id),
      kind: typeof r.kind === 'string' && r.kind.trim() ? r.kind.trim().slice(0, 40) : 'place',
      x: round2(x),
      y: round2(y),
      radius: toInt(r.radius, 5, 150, 25),
      risk: toInt(r.risk, 1, 5, 1),
      hazards: normHazards(r.hazards, id),
      lock,
      lootTags: Array.isArray(r.lootTags)
        ? [...new Set(r.lootTags.filter((t) => typeof t === 'string' && t).map((t) => t.slice(0, 24)))].slice(0, 8)
        : ['container'],
      faction: typeof r.faction === 'string' && r.faction ? r.faction.slice(0, 32) : 'drifters',
      beacon: !!r.beacon,
    });
  }
  return out;
}

function vehicleTypeOf(vehicle) {
  if (typeof vehicle === 'string') return vehicle.trim().toLowerCase();
  if (vehicle && typeof vehicle === 'object') {
    const v = vehicle.type || vehicle.kind || vehicle.id || vehicle.name;
    if (typeof v === 'string') return v.trim().toLowerCase();
  }
  return '';
}

function distance(ax, ay, bx, by) {
  return Math.hypot(Number(ax) - Number(bx), Number(ay) - Number(by));
}

function keySetOf(source) {
  const out = new Set();
  const list = source instanceof Set ? [...source] : (Array.isArray(source) ? source : []);
  for (const k of list) {
    if (typeof k !== 'string' || !k) continue;
    out.add(k.startsWith('key_') ? k : 'key_' + k);
  }
  return out;
}

function walletOf(wallet) {
  const out = {};
  const src = wallet && typeof wallet === 'object' ? wallet : {};
  for (const id of RESOURCE_IDS) out[id] = Math.max(0, Math.round(Number(src[id]) || 0));
  return out;
}

export function createRiskMap(opts = {}) {
  const onEvent = typeof opts.onEvent === 'function' ? opts.onEvent : null;
  const pois = normalizePois(opts.data);
  const byId = new Map(pois.map((p) => [p.id, p]));

  let discovered = new Set();
  let keys = new Set();
  let cleared = new Set();
  let route = { targets: [], vehicle: 'skate' };
  let beacon = { stage: 0, powered: false, ending: null };
  let factions = {};

  function emit(type, payload = {}) {
    if (!onEvent) return;
    try { onEvent(type, { type, ...payload }); }
    catch (e) { /* a listener failure never breaks the map */ }
  }
  function fail(reason, message, extra = {}) {
    return { ok: false, reason, message: String(message || 'Risk map action failed.').slice(0, 120), ...extra };
  }
  function normalizeKeyId(keyId) {
    if (typeof keyId !== 'string' || !keyId) return null;
    let id = keyId.trim();
    if (!id.startsWith('key_')) {
      if (byId.has(id)) id = 'key_' + id;
      else return null;
    }
    const poiId = id.slice(4);
    return byId.has(poiId) ? id : null;
  }
  function hasKeyIn(keyId, override) {
    const k = normalizeKeyId(keyId);
    if (!k) return false;
    const set = override === undefined || override === null ? keys : keySetOf(override);
    return set.has(k);
  }
  function discoveredIn(id, override) {
    if (override === undefined || override === null) return discovered.has(id);
    const list = override instanceof Set ? [...override] : (Array.isArray(override) ? override : []);
    return list.includes(id) || discovered.has(id);
  }
  function comfortCost(wallet, cost) {
    const w = walletOf(wallet);
    const missing = [];
    for (const [res, amount] of Object.entries(cost || {})) {
      if ((w[res] || 0) < amount) missing.push(amount + ' ' + res);
    }
    return missing;
  }
  function keyPoiName(keyId) {
    const poiId = String(keyId || '').replace(/^key_/, '');
    const p = poiId ? byId.get(poiId) : null;
    return p ? p.name : '';
  }
  function stageMissing(def, ctx = {}) {
    const missing = [];
    for (const id of def.keys) {
      if (!discoveredIn(id, ctx.discovered)) {
        const p = byId.get(id);
        missing.push(p ? 'Unknown signal' : id);
      }
    }
    for (const m of comfortCost(ctx.wallet, def.cost)) missing.push(m);
    return missing;
  }
  function stageDoneForDisplay(def, index, ctx = {}) {
    if (beacon.stage > index || beacon.powered) return true;
    if (beacon.stage < index) return false;
    return stageMissing(def, ctx).length === 0;
  }
  function routeToCopy() {
    return { targets: [...route.targets], vehicle: route.vehicle };
  }
  function beaconCopy() {
    return { stage: beacon.stage, powered: !!beacon.powered, ending: beacon.ending || null };
  }

  if (!pois.length) {
    emit('error:hud', { reason: 'no-data', message: 'Risk map data is missing.', source: 'risk-map' });
  }

  const map = {
    list() {
      return pois.map((p) => clonePoi(p, {
        discovered: discovered.has(p.id),
        cleared: cleared.has(p.id),
        hasKey: keys.has('key_' + p.id),
      }));
    },

    get(id) {
      const p = byId.get(String(id || ''));
      return p ? clonePoi(p, {
        discovered: discovered.has(p.id),
        cleared: cleared.has(p.id),
        hasKey: keys.has('key_' + p.id),
      }) : null;
    },

    nearest(x, y, filter) {
      const px = Number(x), py = Number(y);
      if (!Number.isFinite(px) || !Number.isFinite(py)) return null;
      let best = null, bestD = Infinity;
      for (const p of pois) {
        if (typeof filter === 'function' && !filter(clonePoi(p))) continue;
        const d = distance(px, py, p.x, p.y);
        if (d < bestD) { best = p; bestD = d; }
      }
      return best ? clonePoi(best, { distanceM: round2(bestD) }) : null;
    },

    inRadius(x, y, radius, filter) {
      const px = Number(x), py = Number(y), r = Math.max(0, Number(radius) || 0);
      if (!Number.isFinite(px) || !Number.isFinite(py)) return [];
      return pois
        .map((p) => ({ p, d: distance(px, py, p.x, p.y) }))
        .filter(({ p, d }) => d <= r && (typeof filter !== 'function' || filter(clonePoi(p))))
        .sort((a, b) => a.d - b.d)
        .map(({ p, d }) => clonePoi(p, { distanceM: round2(d) }));
    },

    visibleOnMap() {
      return pois.filter((p) => discovered.has(p.id)).map((p) => clonePoi(p, { discovered: true }));
    },

    discover(id, source = 'map') {
      const p = byId.get(String(id || ''));
      if (!p) return fail('unknown-poi', 'Unknown place.');
      const src = typeof source === 'string' && source ? source.slice(0, 32) : 'map';
      if (discovered.has(p.id)) return { ok: true, poiId: p.id, newlyDiscovered: false };
      discovered.add(p.id);
      emit('poi:discovered', { poiId: p.id, source: src });
      return { ok: true, poiId: p.id, newlyDiscovered: true };
    },

    discoverNear(x, y, radius, source = 'nearby') {
      const px = Number(x), py = Number(y);
      if (!Number.isFinite(px) || !Number.isFinite(py)) return fail('bad-position', 'Player position is not available.');
      const r = Math.max(0, Number(radius) || 0);
      const found = [];
      for (const p of pois) {
        if (discovered.has(p.id)) continue;
        if (distance(px, py, p.x, p.y) > r) continue;
        const res = map.discover(p.id, source);
        if (res.ok && res.newlyDiscovered) found.push(p.id);
      }
      return { ok: true, discovered: found };
    },

    isDiscovered(id) {
      return discovered.has(String(id || ''));
    },

    checkAccess(id, ctx = {}) {
      const p = byId.get(String(id || ''));
      if (!p) return fail('unknown-poi', 'Unknown place.', { lock: null });
      const lock = { ...p.lock };
      const isDisc = discoveredIn(p.id, ctx.discovered);
      if (!isDisc) return fail('undiscovered', 'Find this place on the map first.', { lock });
      if (lock.type === 'key') {
        if (!hasKeyIn(lock.keyId, ctx.keys === undefined ? undefined : ctx.keys)) {
          const keyName = keyPoiName(lock.keyId);
          return fail('locked-key', 'Locked: needs ' + (keyName ? 'the ' + keyName + ' key' : 'the right key') + '.', { lock });
        }
      } else if (lock.type === 'vehicle') {
        const v = vehicleTypeOf(ctx.vehicle);
        if (!v) return fail('locked-vehicle', 'Locked: needs a ' + lock.vehicle + ' to enter.', { lock });
        if (v !== lock.vehicle) return fail('locked-vehicle', 'Locked: needs a ' + lock.vehicle + ' to enter.', { lock });
      }
      return { ok: true };
    },

    visit(id, ctx = {}) {
      const p = byId.get(String(id || ''));
      if (!p) return fail('unknown-poi', 'Unknown place.');
      const access = map.checkAccess(p.id, ctx);
      if (!access.ok) return access;
      emit('poi:entered', { poiId: p.id });
      const here = map.hazardsAt(p.x, p.y, { poiId: p.id });
      const out = {
        ok: true, poiId: p.id,
        poi: clonePoi(p, { discovered: true, cleared: cleared.has(p.id) }),
        hazards: here,
      };
      if (ctx && ctx.triggerHazards === true) {
        const effects = [];
        for (const h of here) {
          const r = map.resolveHazard(h.id, { poiId: p.id });
          if (r.ok) effects.push(r);
        }
        out.hazardResults = effects;
      }
      return out;
    },

    clear(id) {
      const p = byId.get(String(id || ''));
      if (!p) return fail('unknown-poi', 'Unknown place.');
      if (!discovered.has(p.id)) return fail('undiscovered', 'Find this place on the map first.');
      cleared.add(p.id);
      emit('poi:cleared', { poiId: p.id });
      return { ok: true, poiId: p.id };
    },

    keyIdFor(poiId) {
      return 'key_' + String(poiId || '');
    },

    grantKey(keyId, source = 'loot') {
      const norm = normalizeKeyId(keyId);
      if (!norm) return fail('bad-key', 'That key does not match a place.');
      const poiId = norm.slice(4);
      const src = typeof source === 'string' && source ? source.slice(0, 32) : 'loot';
      if (keys.has(norm)) return { ok: true, keyId: norm, poiId, newlyGranted: false };
      keys.add(norm);
      return { ok: true, keyId: norm, poiId, newlyGranted: true, source: src };
    },

    hasKey(keyId, keysOverride) {
      return hasKeyIn(keyId, keysOverride);
    },

    useKey(keyId) {
      const norm = normalizeKeyId(keyId);
      if (!norm) return fail('bad-key', 'That key does not match a place.');
      const poiId = norm.slice(4);
      const p = byId.get(poiId);
      if (!p || p.lock.type !== 'key' || p.lock.keyId !== norm) {
        return fail('bad-key', 'That key does not open a locked place.');
      }
      if (!keys.has(norm)) return fail('no-key', 'You do not have that key.');
      emit('key:used', { keyId: norm, poiId });
      return { ok: true, keyId: norm, poiId };
    },

    reachFor(vehicleType) {
      const v = vehicleTypeOf(vehicleType);
      if (!v) return 0;
      return VEHICLE_RINGS[v] ?? DEFAULT_VEHICLE_RING_M;
    },

    poisInRing(vehicleType, from) {
      const reach = map.reachFor(vehicleType);
      if (reach <= 0) return [];
      const ox = from && Number.isFinite(Number(from.x)) ? Number(from.x) : ROUTE_ORIGIN.x;
      const oy = from && Number.isFinite(Number(from.y)) ? Number(from.y) : ROUTE_ORIGIN.y;
      return pois
        .map((p) => ({ p, d: distance(ox, oy, p.x, p.y) }))
        .filter(({ d }) => d <= reach)
        .sort((a, b) => a.d - b.d)
        .map(({ p, d }) => clonePoi(p, { distanceM: round2(d) }));
    },

    ringFor(poi, vehicleType, from) {
      const p = typeof poi === 'string' ? byId.get(poi) : (poi && byId.get(poi.id));
      if (!p) return false;
      const reach = map.reachFor(vehicleType);
      if (reach <= 0) return false;
      const ox = from && Number.isFinite(Number(from.x)) ? Number(from.x) : ROUTE_ORIGIN.x;
      const oy = from && Number.isFinite(Number(from.y)) ? Number(from.y) : ROUTE_ORIGIN.y;
      return distance(ox, oy, p.x, p.y) <= reach;
    },

    ringInfo(poi, vehicleType, from) {
      const p = typeof poi === 'string' ? byId.get(poi) : (poi && byId.get(poi.id));
      if (!p) return null;
      const reach = map.reachFor(vehicleType);
      const ox = from && Number.isFinite(Number(from.x)) ? Number(from.x) : ROUTE_ORIGIN.x;
      const oy = from && Number.isFinite(Number(from.y)) ? Number(from.y) : ROUTE_ORIGIN.y;
      const d = distance(ox, oy, p.x, p.y);
      return { vehicle: vehicleTypeOf(vehicleType) || null, reachM: reach, distanceM: round2(d), reachable: reach > 0 && d <= reach };
    },

    planRoute(input = {}) {
      const src = input && typeof input === 'object' ? input : {};
      const targets = Array.isArray(src.targets) ? src.targets : [];
      const from = src.from && Number.isFinite(Number(src.from.x)) && Number.isFinite(Number(src.from.y))
        ? { x: Number(src.from.x), y: Number(src.from.y) }
        : { x: ROUTE_ORIGIN.x, y: ROUTE_ORIGIN.y };
      for (const id of targets) {
        if (!byId.has(String(id || ''))) return fail('unknown-poi', 'Route contains an unknown place.');
      }
      const vehicle = vehicleTypeOf(src.vehicle) || 'skate';
      const speed = VEHICLE_SPEEDS[vehicle] ?? DEFAULT_VEHICLE_SPEED;
      const keysSource = src.keys === undefined ? undefined : src.keys;
      const legs = [];
      const allWarnings = [];
      let cur = { ...from };
      let totalM = 0;
      for (const rawId of targets) {
        const p = byId.get(String(rawId));
        const d = distance(cur.x, cur.y, p.x, p.y);
        const warnings = [];
        const isDisc = discoveredIn(p.id, src.discovered);
        if (!isDisc) {
          warnings.push('Undiscovered signal: not on your map yet.');
        } else {
          if (p.risk >= 4) warnings.push((POI_RISK_LABELS[p.risk] || 'High') + ' risk (' + p.risk + '/5).');
          if (p.lock.type === 'key' && !hasKeyIn(p.lock.keyId, keysSource)) {
            const keyName = keyPoiName(p.lock.keyId);
            warnings.push('Needs ' + (keyName ? keyName + ' key' : 'a key') + '.');
          }
          if (p.lock.type === 'vehicle' && vehicle !== p.lock.vehicle) {
            warnings.push('Needs a ' + p.lock.vehicle + '.');
          }
        }
        for (const w of warnings) if (!allWarnings.includes(w)) allWarnings.push(w);
        legs.push({
          from: { x: round2(cur.x), y: round2(cur.y) },
          to: { x: p.x, y: p.y },
          poiId: p.id,
          distanceM: round2(d),
          risk: p.risk,
          warnings,
        });
        totalM += d;
        cur = { x: p.x, y: p.y };
      }
      return {
        ok: true,
        legs,
        totalM: round2(totalM),
        estSeconds: totalM > 0 ? Math.max(1, Math.round(totalM / speed)) : 0,
        warnings: allWarnings,
      };
    },

    setRoute(config = {}) {
      const src = config && typeof config === 'object' ? config : {};
      const targets = Array.isArray(src.targets) ? src.targets.map((t) => String(t || '')) : [];
      for (const id of targets) {
        if (!byId.has(id)) return fail('unknown-poi', 'Route contains an unknown place.');
      }
      const vehicle = vehicleTypeOf(src.vehicle) || 'skate';
      route = { targets: [...new Set(targets)], vehicle };
      emit('route:set', { targets: [...route.targets], vehicle: route.vehicle });
      return { ok: true, route: routeToCopy() };
    },

    getRoute() {
      return routeToCopy();
    },

    hazardsAt(x, y, ctx = {}) {
      const px = Number(x), py = Number(y);
      if (!Number.isFinite(px) || !Number.isFinite(py)) return [];
      const onlyId = ctx && ctx.poiId ? String(ctx.poiId) : null;
      const out = [];
      for (const p of pois) {
        if (onlyId && p.id !== onlyId) continue;
        const dp = distance(px, py, p.x, p.y);
        for (const h of p.hazards) {
          if (dp <= h.radius) out.push({ ...h, poiId: p.id, poiName: p.name });
        }
      }
      return out;
    },

    resolveHazard(hazardId, ctx = {}) {
      const wanted = String(hazardId || '');
      let poi = null, hazard = null;
      for (const p of pois) {
        const h = p.hazards.find((x) => x.id === wanted);
        if (h) { poi = p; hazard = h; break; }
      }
      if (!hazard || !poi) return fail('unknown-hazard', 'That hazard is not here anymore.');
      const mult = Number.isFinite(Number(ctx.severityMultiplier)) && Number(ctx.severityMultiplier) > 0
        ? Number(ctx.severityMultiplier) : 1;
      const sev = clamp(hazard.severity * mult, 1, 3, hazard.severity);
      const base = HAZARD_HEALTH[hazard.type] ?? 5;
      const effects = { items: {} };
      if (base > 0) effects.health = -Math.max(1, Math.round(base * sev));
      if (hazard.type === 'noise') effects.noise = Math.round(20 * sev);
      const label = hazard.type.charAt(0).toUpperCase() + hazard.type.slice(1);
      let message;
      if (effects.health) message = label + ' hurts you for ' + Math.abs(effects.health) + ' health.';
      else if (effects.noise) message = label + ' draws attention from ' + effects.noise + ' m away.';
      else message = label + ' washes over you.';
      emit('hazard:hit', { poiId: poi.id, hazardId: hazard.id, effect: { ...effects } });
      return { ok: true, hazardId: hazard.id, poiId: poi.id, effects, message };
    },

    factionStanding(faction) {
      if (typeof faction !== 'string' || !faction) return 0;
      return Number.isFinite(Number(factions[faction])) ? Number(factions[faction]) : 0;
    },

    adjustFaction(faction, delta) {
      if (typeof faction !== 'string' || !faction.trim()) return fail('bad-faction', 'Unknown faction.');
      const d = Number(delta);
      if (!Number.isFinite(d)) return fail('bad-faction', 'Faction change is invalid.');
      const name = faction.trim().slice(0, 32);
      const cur = map.factionStanding(name);
      const next = toInt(cur + d, FACTION_RANGE.min, FACTION_RANGE.max, cur);
      factions[name] = next;
      emit('faction:changed', { faction: name, standing: next, delta: next - cur });
      return { ok: true, faction: name, standing: next };
    },

    beaconState(ctx = {}) {
      const requirements = BEACON_STAGES.map((def, index) => {
        const ok = stageDoneForDisplay(def, index, ctx);
        const missing = ok ? [] : stageMissing(def, ctx);
        return {
          id: def.id, label: def.label, ok,
          ...(missing.length ? { detail: 'Still needed: ' + missing.join(', ') } : {}),
        };
      });
      if (beacon.powered) for (const req of requirements) { req.ok = true; delete req.detail; }
      return { ...beaconCopy(), requirements };
    },

    advanceBeacon(stageId, ctx = {}) {
      if (beacon.powered) return fail('already-powered', 'The Beacon is already lit.');
      let index = -1;
      if (typeof stageId === 'number') index = stageId;
      else if (typeof stageId === 'string') index = BEACON_STAGES.findIndex((s) => s.id === stageId);
      const def = BEACON_STAGES[index];
      if (!def) return fail('unknown-stage', 'Unknown Beacon step.');
      const curDef = BEACON_STAGES[beacon.stage];
      if (!curDef) return fail('already-powered', 'The Beacon is already lit.');
      if (index !== beacon.stage) return fail('wrong-stage', 'Next Beacon step: ' + curDef.label + '.');
      const missing = stageMissing(def, ctx);
      if (missing.length) return fail('missing', 'Still needed: ' + missing.join(', ') + '.', { missing });
      beacon.stage += 1;
      let ending = null;
      if (def.id === 'power') {
        beacon.powered = true;
        ending = (ctx && (ctx.ending === 'signal' || ctx.ending === 'homestead'))
          ? ctx.ending
          : ((ctx && (ctx.hearth || ctx.hasHearth || ctx.homestead)) ? 'homestead' : 'signal');
        beacon.ending = ending;
      }
      const cost = { ...def.cost };
      emit('beacon:progress', { stage: beacon.stage, powered: !!beacon.powered, ending });
      return {
        ok: true, stageId: def.id, stage: beacon.stage,
        powered: !!beacon.powered, ending, cost,
        message: beacon.powered ? 'The Beacon is lit.' : def.label + ' complete.',
      };
    },

    powerBeacon(ctx = {}) {
      if (beacon.powered) {
        return { ok: true, stage: beacon.stage, powered: true, ending: beacon.ending, missing: [], cost: {}, message: 'The Beacon is already lit.' };
      }
      if (beacon.stage !== BEACON_STAGES.length - 1) {
        const cur = BEACON_STAGES[beacon.stage];
        return fail('wrong-stage', 'Next Beacon step: ' + (cur ? cur.label : 'finish the earlier steps') + '.', {
          missing: [cur ? cur.label : 'finish the earlier steps'],
        });
      }
      return map.advanceBeacon('power', ctx);
    },

    serialize() {
      return {
        version: 2,
        discovered: [...discovered].filter((id) => byId.has(id)).sort(),
        keys: [...keys].filter((k) => normalizeKeyId(k)).sort(),
        route: routeToCopy(),
        beacon: beaconCopy(),
        factions: Object.fromEntries(Object.entries(factions).filter(([, v]) => Number.isFinite(v))),
      };
    },

    load(slice) {
      const src = slice && typeof slice === 'object' ? slice : {};
      discovered = new Set(Array.isArray(src.discovered)
        ? src.discovered.filter((id) => typeof id === 'string' && byId.has(id)) : []);
      keys = new Set(Array.isArray(src.keys)
        ? src.keys.map((k) => normalizeKeyId(k)).filter(Boolean) : []);
      const rSrc = src.route && typeof src.route === 'object' ? src.route : {};
      const targets = Array.isArray(rSrc.targets)
        ? [...new Set(rSrc.targets.filter((id) => typeof id === 'string' && byId.has(id)))] : [];
      route = { targets, vehicle: vehicleTypeOf(rSrc.vehicle) || 'skate' };
      const bSrc = src.beacon && typeof src.beacon === 'object' ? src.beacon : {};
      const stage = toInt(bSrc.stage, 0, BEACON_STAGES.length, 0);
      const powered = !!bSrc.powered || stage >= BEACON_STAGES.length;
      const ending = powered
        ? (bSrc.ending === 'homestead' || bSrc.ending === 'signal' ? bSrc.ending : 'signal')
        : null;
      beacon = { stage: powered ? BEACON_STAGES.length : stage, powered, ending };
      factions = {};
      if (src.factions && typeof src.factions === 'object') {
        for (const [name, value] of Object.entries(src.factions)) {
          if (!name || !Number.isFinite(Number(value))) continue;
          factions[name.slice(0, 32)] = toInt(value, FACTION_RANGE.min, FACTION_RANGE.max, 0);
        }
      }
      cleared = new Set();
      return { ok: true, loaded: { pois: pois.length, discovered: discovered.size, keys: keys.size } };
    },

    reset() {
      discovered = new Set();
      keys = new Set();
      cleared = new Set();
      route = { targets: [], vehicle: 'skate' };
      beacon = { stage: 0, powered: false, ending: null };
      factions = {};
      return { ok: true };
    },
  };
  return map;
}
