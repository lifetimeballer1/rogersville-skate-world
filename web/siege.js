// Rogersville: siege director for the Survival base loop.
//
// Pure ES module (no DOM, no THREE, no storage). It owns the breach-cost
// graph, Hollow/raider threat plans, heat, forecast, day rollover/decay, traps
// and report normalization. The Lead owns game.js and applies mutations; this
// module only plans, validates, updates its own slice and emits events.
//
// Data defaults mirror data/game/siege.json; callers may pass parsed data via
// opts.data. Combat scope is traps/barricades/melee; there are no guns.
//
// Events emitted through opts.onEvent(type, payload):
//   raid:forecast, raid:warn, raid:report, hollow:alert, trap:triggered,
//   heat:changed, decay:applied. (Night actors emit the live raid events.)

import { RESOURCE_IDS } from './ids.js';

export const RAID_START_DAY = 2;
export const BASE_SPAWN_RADIUS_M = 26;
export const RAID_HIT_INTERVAL = 2.5;
export const HEAT_MAX = 100;
export const HEAT_DECAY_PER_DAY = 5;
export const raidInterval = RAID_HIT_INTERVAL;
const BARRIER_TYPES = Object.freeze(['wall', 'gate', 'door', 'fence', 'window', 'barricade']);
const BARRIER_COST = Object.freeze({
  wall: { wood: 2 },
  door: { wood: 3, metal: 1 },
  fence: { wood: 4 },
  gate: { wood: 6, metal: 2 },
  barricade: { wood: 2 },
});
const BARRIER_LABEL = Object.freeze({ wall: 'Wall', gate: 'Gate', door: 'Door', fence: 'Fence', window: 'Window', barricade: 'Barricade' });
export const FINALE_RAID_DAY = 10;
export const FINALE_HIT_DAMAGE = 12;
const TIER_FACTOR = Object.freeze([1, 1.5, 2, 2.5, 3]);

export const SIEGE_DATA = Object.freeze({
  version: 1,
  raid: Object.freeze({ startDay: RAID_START_DAY, hitInterval: RAID_HIT_INTERVAL, barrierTypes: BARRIER_TYPES }),
  heat: Object.freeze({ max: HEAT_MAX, decayPerDay: HEAT_DECAY_PER_DAY, bothThreshold: 65 }),
  hollow: Object.freeze({
    baseCap: 3, capPerDay: 2, capMax: 18, spawnInterval: 4.5,
    baseSpeed: 2.6, speedPerDay: 0.12, speedCapBonus: 1.2,
    damage: 10, hitInterval: 1.2, swingRange: 2.4, alertRadius: 18,
  }),
  decay: Object.freeze({ enabled: false, fractionPerDay: 0.03, minHp: 1 }),
  traps: Object.freeze([
    Object.freeze({ type: 'snare', label: 'Snare', cost: Object.freeze({ wood: 2, cloth: 1 }), effect: 'slow', desc: 'Slows raiders for 3 s' }),
    Object.freeze({ type: 'spike', label: 'Spike Strip', cost: Object.freeze({ metal: 2, wood: 1 }), effect: 'damage', desc: 'Hurts raiders at the barrier' }),
    Object.freeze({ type: 'alarm', label: 'Tin Alarm', cost: Object.freeze({ metal: 1, cloth: 1 }), effect: 'alarm', desc: 'Wakes the base and raises alert' }),
  ]),
});

export const TRAP_DEFS = SIEGE_DATA.traps;

export function raidWaveSize(day) {
  const d = Math.max(RAID_START_DAY, Math.round(Number(day) || RAID_START_DAY));
  if (d <= 2) return 1; // first raid night: one raider
  return Math.min(4, 2 + Math.floor((d - 2) / 3));
}

export function raidHitDamage(day) {
  // Nights 2-9 climb slowly (3..5 per hit) so a kept-up house holds. Night 10
  // is the finale: the same four raiders hit much harder and breach Proper.
  const d = Math.max(RAID_START_DAY, Math.round(Number(day) || RAID_START_DAY));
  if (d >= FINALE_RAID_DAY) return FINALE_HIT_DAMAGE;
  return 3 + Math.min(3, Math.floor((d - 2) / 3));
}

function clampNumber(v, min, max, fallback) {
  const n = Number(v);
  if (!Number.isFinite(n)) return fallback;
  return Math.max(min, Math.min(max, n));
}

function clampInt(v, min, max, fallback) {
  return Math.round(clampNumber(v, min, max, fallback));
}

function copyCost(cost) {
  const out = {};
  for (const [k, v] of Object.entries(cost || {})) {
    if (Number.isFinite(Number(v)) && Number(v) > 0) out[k] = Math.round(Number(v));
  }
  return out;
}

function costText(cost) {
  const parts = Object.entries(cost || {}).filter(([, v]) => v > 0).map(([k, v]) => v + ' ' + k);
  return parts.length ? parts.join(', ') : 'none';
}

function mergeData(data) {
  const d = data && typeof data === 'object' ? data : {};
  const obj = (v) => (v && typeof v === 'object' ? v : {});
  const traps = Array.isArray(d.traps) && d.traps.length ? d.traps : null;
  return {
    raid: { ...SIEGE_DATA.raid, ...obj(d.raid) },
    heat: { ...SIEGE_DATA.heat, ...obj(d.heat) },
    hollow: { ...SIEGE_DATA.hollow, ...obj(d.hollow) },
    decay: { ...SIEGE_DATA.decay, ...obj(d.decay) },
    traps: traps || SIEGE_DATA.traps,
  };
}

function siteCentre(site) {
  const poly = (site && site.polygon_m) || [];
  if (!Array.isArray(poly) || !poly.length) return { x: 0, y: 0 };
  let x = 0, y = 0;
  for (const p of poly) { x += p[0]; y += p[1]; }
  return { x: x / poly.length, y: y / poly.length };
}

function bandDistance(fp, ux, uy) {
  const tx = Math.abs(ux) > 1e-4 ? fp.hw / Math.abs(ux) : Infinity;
  const ty = Math.abs(uy) > 1e-4 ? fp.hd / Math.abs(uy) : Infinity;
  return Math.min(tx, ty);
}

function round1(n) {
  return Number.isFinite(n) ? Math.round(n * 10) / 10 : 0;
}

function repairEstimate(piece) {
  const base = BARRIER_COST[piece && piece.type] || { wood: 2 };
  const tier = clampInt(piece && piece.tier, 1, 5, 1);
  const factor = TIER_FACTOR[tier - 1] || 1;
  const total = {};
  for (const [k, v] of Object.entries(base)) total[k] = Math.ceil(v * factor);
  // Every upgrade adds metal; this keeps the break/repair forecast rising
  // with tier while staying independent of base_tiers.js.
  if (tier > 1) total.metal = (total.metal || 0) + Math.ceil((tier - 1) * 2.5);
  const out = {};
  for (const [k, v] of Object.entries(total)) {
    const n = Math.ceil(v * 0.5);
    if (n > 0) out[k] = n;
  }
  out.metal = Math.max(out.metal || 0, 1);
  return out;
}

export function normalizeReport(raw) {
  const r = raw && typeof raw === 'object' ? raw : {};
  const day = clampInt(r.day, 1, Number.MAX_SAFE_INTEGER, 1);
  const reason = typeof r.reason === 'string' && r.reason ? r.reason.slice(0, 32) : 'raid';
  const num = (v) => {
    const n = Number(v);
    return Number.isFinite(n) ? Math.max(0, n) : 0;
  };
  const damaged = (Array.isArray(r.damaged) ? r.damaged : []).map((e) => {
    if (!e || typeof e !== 'object') return null;
    const index = Math.round(Number(e.index));
    if (!Number.isFinite(index) || index < 0) return null;
    return {
      index,
      type: String(e.type || '').slice(0, 40),
      label: String(e.label || e.type || '').slice(0, 80),
      amount: num(e.amount),
      hp: num(e.hp),
      maxHp: num(e.maxHp),
      tier: clampInt(e.tier, 1, 5, 1),
      destroyed: !!e.destroyed,
    };
  }).filter(Boolean);
  let stolen = null;
  if (r.stolen && typeof r.stolen === 'object') {
    const res = RESOURCE_IDS.includes(r.stolen.res) ? r.stolen.res : null;
    if (res) {
      stolen = { res, amount: Math.round(num(r.stolen.amount)) };
      if (r.stolen.notSaved) stolen.notSaved = true;
    }
  }
  const lines = (Array.isArray(r.lines) ? r.lines : [])
    .filter((s) => typeof s === 'string').map((s) => s.slice(0, 500)).slice(0, 50);
  return {
    ok: r.ok !== false,
    day,
    reason,
    forced: !!r.forced,
    damaged,
    stolen,
    lines,
  };
}

export function createSiegeDirector(opts = {}) {
  const data = mergeData(opts.data);
  const barrierTypes = new Set(Array.isArray(data.raid.barrierTypes) ? data.raid.barrierTypes : BARRIER_TYPES);
  const heatMax = clampNumber(data.heat.max, 1, 1000, HEAT_MAX);
  const heatDecay = clampNumber(data.heat.decayPerDay, 0, heatMax, HEAT_DECAY_PER_DAY);
  const bothThreshold = clampNumber(data.heat.bothThreshold, 0, heatMax, 65);
  const hollowCfg = data.hollow;
  const decayCfg = data.decay;
  const trapDefs = (Array.isArray(data.traps) && data.traps.length ? data.traps : SIEGE_DATA.traps)
    .filter((t) => t && typeof t.type === 'string' && t.type)
    .map((t) => ({
      type: t.type,
      label: String(t.label || t.type),
      cost: copyCost(t.cost),
      effect: String(t.effect || 'mark'),
      desc: String(t.desc || ''),
    }));
  const trapsByType = new Map(trapDefs.map((t) => [t.type, t]));
  const TRAP_LIMIT = 64;

  const call = (name, ...args) => {
    try { return typeof opts[name] === 'function' ? opts[name](...args) : undefined; } catch (e) { return undefined; }
  };
  const emit = (type, payload) => {
    try { if (typeof opts.onEvent === 'function') opts.onEvent(type, payload); } catch (e) { /* HUD best effort */ }
  };
  const banner = (text, secs) => {
    try { if (typeof opts.onBanner === 'function') opts.onBanner(text, secs); } catch (e) { /* best effort */ }
  };
  const resolveDay = (day) => {
    if (day !== undefined && day !== null) {
      const n = Math.round(Number(day));
      if (Number.isFinite(n) && n >= 1) return n;
    }
    const fromOpt = call('getDay');
    const n = Math.round(Number(fromOpt));
    return Number.isFinite(n) && n >= 1 ? n : 1;
  };
  const isForced = () => {
    try { return !!(typeof opts.isForced === 'function' && opts.isForced()); } catch (e) { return false; }
  };
  const isRaidNight = (day) => {
    const d = resolveDay(day);
    return isForced() || d >= RAID_START_DAY;
  };
  const piecesNow = () => {
    const raw = call('getPieces');
    const list = Array.isArray(raw) ? raw : [];
    return list.filter((p) => p && typeof p === 'object').map((p, i) => (
      Number.isInteger(p.index) && p.index >= 0 ? p : { ...p, index: i }
    ));
  };
  const maxHpOf = (piece) => {
    const v = call('maxHpOf', piece);
    if (Number.isFinite(v) && v > 0) return v;
    if (Number.isFinite(Number(piece && piece.maxHp)) && Number(piece.maxHp) > 0) return Number(piece.maxHp);
    return 100;
  };
  const labelOf = (piece) => {
    const v = call('labelOf', piece);
    if (typeof v === 'string' && v) return v;
    if (piece && typeof piece.label === 'string' && piece.label) return piece.label;
    return BARRIER_LABEL[piece && piece.type] || (piece && piece.type) || 'piece';
  };
  const footprintOf = (piece) => call('footprintOf', piece);
  const isGateOpen = (piece) => {
    try { return !!(typeof opts.isGateOpen === 'function' && opts.isGateOpen(piece)); } catch (e) { return false; }
  };

  let heatValue = clampInt(opts.heat, 0, heatMax, 0);
  let decayDayValue = clampInt(opts.decayDay, 1, Number.MAX_SAFE_INTEGER, 1);
  let traps = normalizeTraps(opts.traps);
  let lastReport = opts.lastReport ? normalizeReport(opts.lastReport) : null;
  let alertActive = false;

  function normalizeTraps(raw) {
    const out = {};
    if (!raw || typeof raw !== 'object') return out;
    for (const [siteId, list] of Object.entries(raw)) {
      if (!Array.isArray(list)) continue;
      const seen = new Set();
      const clean = [];
      for (const t of list) {
        if (!t || typeof t !== 'object') continue;
        const index = Math.round(Number(t.index));
        const type = String(t.type || '');
        if (!Number.isInteger(index) || index < 0 || !trapsByType.has(type) || seen.has(index)) continue;
        seen.add(index);
        clean.push({ index, type });
        if (clean.length >= TRAP_LIMIT) break;
      }
      if (String(siteId)) out[String(siteId)] = clean;
    }
    return out;
  }

  function barrierList(pieces, day) {
    const wave = Math.max(1, raidWaveSize(day));
    const hit = Math.max(1, raidHitDamage(day));
    const centre = siteCentre(call('getSite'));
    const list = [];
    for (const piece of pieces) {
      if (!barrierTypes.has(piece.type)) continue;
      const hp = Number(piece.hp);
      if (!Number.isFinite(hp) || hp <= 0) continue;
      const maxHp = maxHpOf(piece);
      const open = (piece.type === 'gate' || piece.type === 'door') && isGateOpen(piece);
      const fp = footprintOf(piece);
      const dist = fp ? Math.hypot(fp.cx - centre.x, fp.cy - centre.y) : Infinity;
      const seconds = open ? 0 : round1((hp / (wave * hit)) * RAID_HIT_INTERVAL);
      list.push({
        index: piece.index,
        type: piece.type,
        hp,
        maxHp,
        tier: clampInt(piece.tier, 1, 5, 1),
        open,
        weakest: false,
        secondsToBreak: seconds,
        _frac: maxHp > 0 ? hp / maxHp : 0,
        _dist: dist,
        _piece: piece,
      });
    }
    return list;
  }

  function pickWeakest(barriers) {
    let best = null;
    for (const b of barriers) {
      if (b.open) continue;
      if (!best
        || b.hp < best.hp - 1e-6
        || (Math.abs(b.hp - best.hp) <= 1e-6 && b._frac < best._frac - 1e-6)
        || (Math.abs(b.hp - best.hp) <= 1e-6 && Math.abs(b._frac - best._frac) <= 1e-6 && b._dist < best._dist)) {
        best = b;
      }
    }
    return best;
  }

  function graphFor(day) {
    const barriers = barrierList(piecesNow(), day);
    const weakest = pickWeakest(barriers);
    if (weakest) weakest.weakest = true;
    return {
      barriers: barriers.map(({ _frac, _dist, _piece, ...b }) => b),
      weakestIndex: weakest ? weakest.index : -1,
      _weakest: weakest ? weakest._piece : null,
      _weakestEntry: weakest,
    };
  }

  function breachGraph() {
    const g = graphFor(resolveDay());
    const out = { barriers: g.barriers, weakestIndex: g.weakestIndex };
    return out;
  }

  function hijackKind(day) {
    if (heatValue >= bothThreshold) return 'both';
    return day >= RAID_START_DAY || isForced() ? 'raiders' : 'hollow';
  }

  function forecast(dayArg) {
    const day = resolveDay(dayArg);
    const g = graphFor(day);
    const weakest = g._weakest;
    const weakEntry = g._weakestEntry;
    const wave = raidWaveSize(day);
    const hitDamage = raidHitDamage(day);
    const heatNow = Math.round(heatValue);
    const raidNight = isRaidNight(day);
    let breachCost = null;
    if (weakest && weakEntry && !weakEntry.open) {
      let resources = null;
      const custom = call('repairCostOf', weakest);
      if (custom && typeof custom === 'object') resources = copyCost(custom);
      if (!resources || !Object.keys(resources).length) resources = repairEstimate(weakest);
      breachCost = { resources, seconds: weakEntry.secondsToBreak };
    }
    const lines = [];
    if (raidNight) {
      lines.push('Night ' + day + ': ' + wave + ' raiders, ' + hitDamage + ' hp every ' + RAID_HIT_INTERVAL + ' s.');
    } else {
      lines.push('No raid tonight. The Hollow still come after dusk.');
    }
    if (weakest && weakEntry) {
      lines.push('Weakest barrier: ' + labelOf(weakest) + ' (' + Math.round(weakest.hp) + '/' + Math.round(weakEntry.maxHp) + ' hp).');
      if (breachCost) lines.push('Break in about ' + breachCost.seconds + ' s. Repair bill: ' + costText(breachCost.resources) + '.');
    } else {
      lines.push('No intact closed barrier: raiders can walk straight in.');
    }
    if (heatNow > 0) lines.push('Heat ' + heatNow + '/' + heatMax + ' — threat: ' + hijackKind(day) + '.');
    const out = {
      raidNight,
      day,
      wave,
      hitDamage,
      interval: RAID_HIT_INTERVAL,
      kind: hijackKind(day),
      heat: heatNow,
      nextRaidDay: raidNight ? day : RAID_START_DAY,
      weakestTarget: weakest ? { index: weakest.index, type: weakest.type, hp: weakest.hp, maxHp: weakEntry.maxHp } : null,
      breachCost,
      lines,
    };
    emit('raid:forecast', out);
    return out;
  }

  function warn(phase, dayArg) {
    if (phase !== 'golden' && phase !== 'dusk') {
      return { ok: false, reason: 'bad-phase', message: 'Unknown raid warning phase' };
    }
    const day = resolveDay(dayArg);
    const wave = raidWaveSize(day);
    const line = phase === 'golden'
      ? 'Tonight: ' + wave + ' raiders will hit your base. Get home and repair.'
      : 'Night falls soon — ' + wave + ' raiders coming. Get home and repair!';
    const payload = { phase, day, wave, line };
    emit('raid:warn', payload);
    return { ok: true, ...payload };
  }

  function hollowPlan(dayArg) {
    const day = resolveDay(dayArg);
    const h = hollowCfg;
    const baseCap = clampNumber(h.baseCap, 0, 100, 3);
    const perDay = clampNumber(h.capPerDay, 0, 100, 2);
    const capMax = clampNumber(h.capMax, 0, 200, 18);
    const baseSpeed = clampNumber(h.baseSpeed, 0, 20, 2.6);
    const perDaySpeed = clampNumber(h.speedPerDay, 0, 5, 0.12);
    const speedCap = clampNumber(h.speedCapBonus, 0, 10, 1.2);
    const alertBase = clampNumber(h.alertRadius, 0, 200, 18);
    return {
      cap: Math.min(capMax, Math.round(baseCap + day * perDay)),
      spawnInterval: clampNumber(h.spawnInterval, 0.1, 120, 4.5),
      speed: baseSpeed + Math.min(speedCap, day * perDaySpeed),
      damage: clampNumber(h.damage, 0, 1000, 10),
      hitInterval: clampNumber(h.hitInterval, 0.1, 10, 1.2),
      swingRange: clampNumber(h.swingRange, 0.5, 10, 2.4),
      alertRadius: Math.round(alertBase + heatValue * 0.06),
    };
  }

  function emitHeat(previous, source) {
    const payload = { heat: heatValue, previous, max: heatMax, source };
    emit('heat:changed', payload);
    return payload;
  }

  function setHeat(value) {
    const next = clampInt(value, 0, heatMax, 0);
    if (next === heatValue) return heatValue;
    const prev = heatValue;
    heatValue = next;
    emitHeat(prev, 'set');
    return heatValue;
  }

  function addHeat(amount) {
    const delta = Number(amount);
    if (!Number.isFinite(delta) || delta === 0) return heatValue;
    const prev = heatValue;
    heatValue = clampInt(heatValue + delta, 0, heatMax, heatValue);
    if (heatValue !== prev) emitHeat(prev, 'add');
    return heatValue;
  }

  function heat() {
    return heatValue;
  }

  function alertHollow(source = 'noise') {
    const day = resolveDay();
    const plan = hollowPlan(day);
    const payload = { day, heat: Math.round(heatValue), alertRadius: plan.alertRadius, source: String(source || 'noise').slice(0, 32) };
    alertActive = true;
    emit('hollow:alert', payload);
    return { ok: true, ...payload };
  }

  function listTrapDefs() {
    return trapDefs.map((t) => ({ ...t, cost: copyCost(t.cost) }));
  }

  function canPlaceTrap(args = {}) {
    const { siteId, index, type, pieces } = args || {};
    const def = trapsByType.get(type);
    if (!def) return { ok: false, reason: 'unknown-trap', message: 'Unknown trap type' };
    if (!siteId || typeof siteId !== 'string') return { ok: false, reason: 'site-required', message: 'Claim a base before placing a trap' };
    const idx = Number(index);
    if (!Number.isInteger(idx) || idx < 0) return { ok: false, reason: 'bad-index', message: 'Pick a piece for the trap' };
    const list = traps[siteId] || [];
    if (list.length >= TRAP_LIMIT) return { ok: false, reason: 'trap-limit', message: 'This site has too many traps' };
    if (list.some((t) => t.index === idx)) return { ok: false, reason: 'occupied', message: 'That piece already has a trap' };
    if (Array.isArray(pieces)) {
      const piece = pieces.find((p) => p && p.index === idx) || pieces[idx];
      if (!piece) return { ok: false, reason: 'piece-missing', message: 'That piece is no longer there' };
      if (!(Number(piece.hp) > 0)) return { ok: false, reason: 'rubble', message: 'Cannot trap a destroyed piece' };
    }
    return { ok: true, siteId, index: idx, type: def.type };
  }

  function addTrap(args = {}) {
    const ok = canPlaceTrap(args);
    if (!ok.ok) return ok;
    if (!traps[ok.siteId]) traps[ok.siteId] = [];
    traps[ok.siteId].push({ index: ok.index, type: ok.type });
    return { ok: true, siteId: ok.siteId, index: ok.index, type: ok.type };
  }

  function removeTrap(args = {}) {
    const { siteId, index } = args || {};
    if (!siteId || typeof siteId !== 'string') return { ok: false, reason: 'site-required', message: 'No site selected' };
    const idx = Number(index);
    if (!Number.isInteger(idx) || idx < 0) return { ok: false, reason: 'bad-index', message: 'Pick a trap to remove' };
    const list = traps[siteId] || [];
    const pos = list.findIndex((t) => t.index === idx);
    if (pos < 0) return { ok: true, siteId, index: idx, removed: false };
    list.splice(pos, 1);
    if (!list.length) delete traps[siteId];
    return { ok: true, siteId, index: idx, removed: true };
  }

  function triggerTrap(args = {}) {
    const { siteId, actor } = args || {};
    const list = (siteId && traps[siteId]) ? traps[siteId] : [];
    if (!list.length) return { triggered: [], events: [] };
    let pos = 0;
    if (actor && typeof actor === 'object') {
      const target = Number.isInteger(actor.targetIndex) ? actor.targetIndex : (Number.isInteger(actor.index) ? actor.index : null);
      if (target !== null) {
        const found = list.findIndex((t) => t.index === target);
        if (found >= 0) pos = found;
      }
    }
    const trap = list[pos];
    const def = trapsByType.get(trap.type);
    if (!def) {
      list.splice(pos, 1);
      return { triggered: [], events: [] };
    }
    list.splice(pos, 1);
    if (!list.length) delete traps[siteId];
    const effect = def.effect;
    const extra = effect === 'slow' ? { seconds: 3, speedMult: 0.5 }
      : effect === 'damage' ? { amount: 15 }
        : effect === 'alarm' ? { alertRadius: hollowPlan().alertRadius, heat: 5 } : {};
    const payload = { siteId: siteId || null, index: trap.index, trapType: trap.type, effect, ...extra, actor: actor || null };
    const event = { type: 'trap:triggered', ...payload };
    emit('trap:triggered', payload);
    if (effect === 'alarm') {
      addHeat(extra.heat || 0);
      alertHollow('trap-alarm');
    }
    return { triggered: [{ type: trap.type, index: trap.index, effect, ...extra }], events: [event] };
  }

  function makeReport(input = {}) {
    const report = normalizeReport({
      ...input,
      day: input.day === undefined ? resolveDay() : input.day,
      forced: input.forced === undefined ? isForced() : input.forced,
    });
    lastReport = report;
    emit('raid:report', { report });
    return report;
  }

  function rolloverDay(dayArg) {
    const day = resolveDay(dayArg);
    const events = [];
    const lines = [];
    const decayed = [];
    if (day > decayDayValue) {
      const prevHeat = heatValue;
      heatValue = clampInt(heatValue - heatDecay, 0, heatMax, heatValue);
      if (heatValue !== prevHeat) {
        const ev = { type: 'heat:changed', heat: heatValue, previous: prevHeat, max: heatMax, source: 'rollover' };
        events.push(ev);
        emit('heat:changed', ev);
        lines.push('Heat cooled to ' + heatValue + '/' + heatMax + '.');
      }
      if (decayCfg.enabled) {
        const frac = clampNumber(decayCfg.fractionPerDay, 0, 0.5, 0.03);
        const minHp = clampInt(decayCfg.minHp, 1, 100, 1);
        for (const piece of piecesNow()) {
          const hp = Number(piece.hp);
          if (!Number.isFinite(hp) || hp <= minHp) continue;
          const maxHp = maxHpOf(piece);
          const raw = Math.max(1, Math.round(maxHp * frac));
          const amount = Math.min(raw, Math.floor(hp - minHp));
          if (amount <= 0) continue;
          let res = null;
          if (typeof opts.applyDamage === 'function') {
            try { res = opts.applyDamage(piece.index, amount); } catch (e) { res = null; }
          }
          if (!res || res.ok === false) continue;
          const afterHp = Number.isFinite(Number(res.hp)) ? Number(res.hp) : Math.max(minHp, hp - amount);
          decayed.push({
            index: piece.index,
            type: piece.type,
            amount: Number.isFinite(Number(res.amount)) ? Number(res.amount) : amount,
            hp: afterHp,
            destroyed: !!res.destroyed,
          });
        }
        if (decayed.length) {
          const ev = { type: 'decay:applied', day, decayed };
          events.push(ev);
          emit('decay:applied', { day, decayed });
          lines.push('Decay: ' + decayed.length + ' piece' + (decayed.length === 1 ? '' : 's') + ' lost hp.');
        }
      }
      decayDayValue = day;
    }
    return { day, heat: heatValue, decayed, lines, events };
  }

  function serialize() {
    return {
      version: 2,
      heat: heatValue,
      traps: JSON.parse(JSON.stringify(traps)),
      decayDay: decayDayValue,
      lastReport: lastReport ? JSON.parse(JSON.stringify(lastReport)) : null,
    };
  }

  function load(slice) {
    const s = slice && typeof slice === 'object' ? slice : {};
    heatValue = clampInt(s.heat, 0, heatMax, 0);
    traps = normalizeTraps(s.traps);
    decayDayValue = clampInt(s.decayDay, 1, Number.MAX_SAFE_INTEGER, 1);
    lastReport = s.lastReport && typeof s.lastReport === 'object' ? normalizeReport(s.lastReport) : null;
    return { ok: true };
  }

  return {
    // constants / pure helpers
    RAID_START_DAY,
    BASE_SPAWN_RADIUS_M,
    RAID_HIT_INTERVAL,
    HEAT_MAX: heatMax,
    HEAT_DECAY_PER_DAY: heatDecay,
    raidWaveSize,
    raidHitDamage,
    raidInterval,
    isRaidNight,
    waveSize: raidWaveSize,
    forecast,
    warn,
    breachGraph,
    hollowPlan,
    setHeat,
    addHeat,
    heat,
    alertHollow,
    rolloverDay,
    listTrapDefs,
    trapDefs: listTrapDefs,
    canPlaceTrap,
    addTrap,
    removeTrap,
    triggerTrap,
    makeReport,
    normalizeReport,
    serialize,
    load,
    // small read-only extras for probes
    getLastReport: () => (lastReport ? JSON.parse(JSON.stringify(lastReport)) : null),
    getTraps: (siteId) => (siteId ? (traps[siteId] || []).map((t) => ({ ...t })) : JSON.parse(JSON.stringify(traps))),
    getDecayDay: () => decayDayValue,
    isAlert: () => alertActive,
  };
}

export default createSiegeDirector;
