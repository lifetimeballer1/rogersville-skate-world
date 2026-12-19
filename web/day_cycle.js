// Day length + death cost for Rogersville survival. Pure module (no DOM, no
// THREE, Node-importable); game.js owns wiring, this file owns the numbers.
//
// WHY THE TABLE LOOKS LIKE THIS (slice 5, 2026-12-19)
// The old table shrank as the game opened up: 240 s Day 1, 300 s Days 2-4,
// then 120 s Day 5+ — a full cycle shorter than the one-way drive to town.
// Travel anchors (cruise speeds, not top speeds):
//   skate ~10 m/s, bike ~12 m/s, car ~24.2 m/s
//   spawn 1295 -> white house 1205: ~140 m  (14 s skate)
//   base -> the Strip: ~3715 m  (154 s car one way, 307 s round trip,
//                                310 s bike one way, 372 s skate one way)
// Progress semantics are UNCHANGED so parallel slices keep working:
//   0 dawn, 0.25 noon, 0.5 golden, 0.62 sleep-eligible (slice 3),
//   0.75 dusk, 0.8 night/swarm/raid (NIGHT_AT), 0.86 night-3 event
//   (slice 3), 1.0 next dawn. Only the seconds behind each fraction grow.
// "Daylight" below = dawn->dusk (0.75); "night" = 0.8->1.0 (20% of cycle).
//
//   day  cycle  daylight  night  sleep-from  what it buys
//   1    360    270       72     223         1205 in 14 s; ~1 km skate
//                                            round trip (200 s) + searches
//                                            for the car-parts hunt, home
//                                            by dusk. Night 1 quiet, short.
//   2    420    315       84     260         Car round trip to the Strip
//                                            (307 s) leaves ~8 s of loot:
//                                            town is possible, not yet wise.
//                                            Bike one way (310 s) = arrive
//                                            at dusk. Finish the parts hunt.
//   3    480    360       96     298         First real town expedition:
//                                            round trip + ~53 s of stops
//                                            before dusk (~77 s before
//                                            nightfall). Night 3 creeps at
//                                            0.86 = 413 s, 29 s into night.
//   4    540    405       108    335         Round trip + ~98 s of stops;
//                                            deeper town or a second run.
//   5+   600    450       120    372         Round trip + ~143 s of stops
//                                            before dusk. Night is a real
//                                            2-minute defence, never the
//                                            old 24 s (120 s cycle) blink.
// Days never shrink again: later game = longer expeditions + longer nights,
// answered by sleep (slice 3), stronger doors/fences, and a stocked base —
// not by taking the daylight away. Needs check: thirst drains 0.09/s, so a
// Day 5+ cycle costs ~54 thirst / ~36 hunger; one water (+35) and one food
// (+30) a day roughly holds the line, which is the garden/water economy's job.

export const DAWN_AT = 0;
export const NOON_AT = 0.25;
export const GOLDEN_AT = 0.5;
export const SLEEP_FROM_AT = 0.62; // slice 3 (night ramp + sleep) contract
export const DUSK_AT = 0.75;
export const NIGHT_AT = 0.8; // swarm + raid trigger (was SWARM_NIGHT_AT)
export const NIGHT_EVENT_AT = 0.86; // slice 3 night-3 creepiness contract

export const TRAVEL = Object.freeze({
  skateMps: 10,
  bikeMps: 12,
  carMps: 24.2,
  spawnTo1205M: 140,
  baseToStripM: 3715,
});

// Explicit per-day cycle table. Day 5+ holds at the last row forever.
export const DAY_TABLE = Object.freeze([
  Object.freeze({ day: 1, cycleSeconds: 360 }),
  Object.freeze({ day: 2, cycleSeconds: 420 }),
  Object.freeze({ day: 3, cycleSeconds: 480 }),
  Object.freeze({ day: 4, cycleSeconds: 540 }),
  Object.freeze({ day: 5, cycleSeconds: 600 }),
]);

function cleanDay(day) {
  const d = Math.round(Number(day));
  return Number.isFinite(d) && d >= 1 ? d : 1;
}

export function dayLengthFor(day) {
  const d = cleanDay(day);
  let row = DAY_TABLE[0];
  for (const r of DAY_TABLE) if (d >= r.day) row = r;
  return row.cycleSeconds;
}

// Seconds behind each progress landmark for a given day. This is the tested
// budget the table above promises; expedition math derives from TRAVEL.
export function dayBudget(day) {
  const cycleSeconds = dayLengthFor(day);
  const at = (p) => Math.round(cycleSeconds * p);
  return {
    day: cleanDay(day),
    cycleSeconds,
    daylightSeconds: at(DUSK_AT),
    duskAtSeconds: at(DUSK_AT),
    nightAtSeconds: at(NIGHT_AT),
    nightSeconds: cycleSeconds - at(NIGHT_AT),
    sleepFromSeconds: at(SLEEP_FROM_AT),
    stripCarOneWaySeconds: Math.round(TRAVEL.baseToStripM / TRAVEL.carMps),
    stripCarRoundTripSeconds: Math.round(2 * TRAVEL.baseToStripM / TRAVEL.carMps),
    stripBikeOneWaySeconds: Math.round(TRAVEL.baseToStripM / TRAVEL.bikeMps),
    spawnTo1205SkateSeconds: Math.round(TRAVEL.spawnTo1205M / TRAVEL.skateMps),
  };
}

export function progressPhaseWord(progress) {
  const p = Number(progress);
  if (!Number.isFinite(p) || p < GOLDEN_AT) return 'daytime';
  if (p < DUSK_AT) return 'golden hour';
  if (p < NIGHT_AT) return 'dusk';
  return 'night';
}

// ---------------------------------------------------------------- death ----
// Death used to be a free dawn reset: same day, but clock back to dawn,
// needs refilled to 100/80/80, respawn at 1295, cost 1 wallet unit. Dying
// could beat surviving the night. The rules now (riskier, not too hard):
//   - The clock KEEPS RUNNING: same day, same cycle position. Die at night,
//     wake at night. Dawn only comes by surviving/sleeping to it.
//   - The carried haul is lost (backpack contents; slice 2 merge point).
//     What is stashed at base / in the trunk / in crates is safe — that is
//     the head-home decision. Chits stay: pocket scrip, not cargo (the
//     storage core's own rule). Callers may protect extra keys (slice 1:
//     unique car parts must be protected or drop recoverably, never vanish).
//   - Needs are NOT refilled: health/stamina wake at 50, hunger/thirst are
//     capped at 50 with a floor of 25 so a starvation death cannot loop.
//   - Respawn at the claimed base if there is one, else back at 1295.
//   - Tonight's raid resolves AT MOST once: if it already resolved, death
//     does not re-resolve it; if it is active, death ends it once; if it
//     has not started yet, death does not dodge or pre-resolve it — with
//     the clock kept, it still comes at nightfall tonight.
export const DEATH_NEEDS = Object.freeze({
  health: 50,
  stamina: 50,
  hungerFloor: 25,
  hungerCap: 50,
  thirstFloor: 25,
  thirstCap: 50,
});
export const DEATH_PROTECTED_KEYS = Object.freeze(['chits']);

function cleanCount(v) {
  const n = Number(v);
  return Number.isFinite(n) && n > 0 ? Math.floor(n) : 0;
}
function clamp(v, lo, hi, fallback) {
  const n = Number(v);
  return Number.isFinite(n) ? Math.min(hi, Math.max(lo, n)) : fallback;
}

// input: {
//   day, progress (0..1) or cycleSeconds,
//   needs: {health, stamina, hunger, thirst},
//   carried: {resourceId: count, ...}   // backpack/haul contents only
//   protectedKeys: [resourceId, ...]    // extra keys that survive death
//   base: {siteId, x, y, h} | null,     // claimed base respawn, if any
//   spawn: {x, y, h},                   // 1295 fallback
//   raid: {isRaidNight, alreadyResolved, active},
// }
// Pure: inputs are never mutated.
export function resolveDeath(input = {}) {
  const day = cleanDay(input.day);
  const cycleSecondsTotal = dayLengthFor(day);
  let progress = Number(input.progress);
  if (!Number.isFinite(progress) && Number.isFinite(Number(input.cycleSeconds))) {
    progress = Number(input.cycleSeconds) / cycleSecondsTotal;
  }
  // Keep the clock exactly where death found it. The 0.999 cap only stops a
  // death in the dawn frame itself from wrapping the day for free; dawn
  // still arrives a moment later through the normal cycle.
  progress = clamp(progress, 0, 0.999, 0);
  const cycleSeconds = Math.round(progress * cycleSecondsTotal * 1000) / 1000;

  const needsIn = input.needs && typeof input.needs === 'object' ? input.needs : {};
  const needs = {
    health: DEATH_NEEDS.health,
    stamina: DEATH_NEEDS.stamina,
    hunger: clamp(needsIn.hunger, DEATH_NEEDS.hungerFloor, DEATH_NEEDS.hungerCap, DEATH_NEEDS.hungerFloor),
    thirst: clamp(needsIn.thirst, DEATH_NEEDS.thirstFloor, DEATH_NEEDS.thirstCap, DEATH_NEEDS.thirstFloor),
  };

  const protectedKeys = new Set([
    ...DEATH_PROTECTED_KEYS,
    ...(Array.isArray(input.protectedKeys) ? input.protectedKeys : []),
  ]);
  const carried = input.carried && typeof input.carried === 'object' ? input.carried : {};
  const lost = {};
  const keptCarried = {};
  let lostTotal = 0;
  for (const [k, v] of Object.entries(carried)) {
    const n = cleanCount(v);
    if (protectedKeys.has(k)) {
      if (n > 0) keptCarried[k] = n;
    } else if (n > 0) {
      lost[k] = n;
      lostTotal += n;
    }
  }

  const base = input.base && Number.isFinite(Number(input.base.x)) && Number.isFinite(Number(input.base.y))
    ? input.base : null;
  const spawn = input.spawn && Number.isFinite(Number(input.spawn.x)) && Number.isFinite(Number(input.spawn.y))
    ? input.spawn : { x: 0, y: 0, h: 0 };
  const respawn = base
    ? { kind: 'base', siteId: typeof base.siteId === 'string' ? base.siteId : null,
        x: Number(base.x), y: Number(base.y), h: Number.isFinite(Number(base.h)) ? Number(base.h) : 0 }
    : { kind: 'spawn', siteId: null,
        x: Number(spawn.x), y: Number(spawn.y), h: Number.isFinite(Number(spawn.h)) ? Number(spawn.h) : 0 };

  const raidIn = input.raid && typeof input.raid === 'object' ? input.raid : {};
  let raidAction;
  if (raidIn.alreadyResolved) raidAction = 'already-resolved';
  else if (raidIn.active) raidAction = 'resolve-active';
  else if (raidIn.isRaidNight && progress >= NIGHT_AT) raidAction = 'resolve-nightfall';
  else if (raidIn.isRaidNight) raidAction = 'pending-tonight';
  else raidAction = 'none';

  const outcome = {
    day,
    progress,
    cycleSeconds,
    cycleSecondsTotal,
    phaseWord: progressPhaseWord(progress),
    needs,
    lost,
    lostTotal,
    keptCarried,
    respawn,
    raidAction,
    // True only when tonight's raid is already settled; the caller flips
    // this on after a successful resolve-active / resolve-nightfall, and
    // the respawn wiring must not start the raid a second time tonight.
    raidResolvedTonight: raidAction === 'already-resolved',
  };
  outcome.recap = deathRecap(outcome);
  return outcome;
}

// One teaching line for the death screen: what was lost, that the clock did
// not reset, where you wake, and the lesson (stash before dark).
export function deathRecap(outcome) {
  const lostBits = Object.entries(outcome.lost || {})
    .map(([k, v]) => v + ' ' + k).join(', ');
  const lostBit = lostBits
    ? 'Your pack is gone: ' + lostBits + '. '
    : 'Your pack was empty — nothing to lose this time. ';
  const wakeBit = outcome.respawn && outcome.respawn.kind === 'base'
    ? 'You wake at your base'
    : 'You wake back at 1295';
  const raidBit = outcome.raidAction === 'pending-tonight'
    ? ' Tonight\'s raid is still coming.'
    : (outcome.raidAction === 'resolve-active' || outcome.raidAction === 'resolve-nightfall')
      ? ' The raid came anyway.'
      : '';
  return lostBit
    + wakeBit + ' — same day, still ' + outcome.phaseWord + ', health half. '
    + 'Stash the haul at home before dark: what\'s in your pack is what\'s at risk.'
    + raidBit;
}

// The pending-respawn record persisted across the death screen (and a
// reload on it), so re-entering survival cannot reset the clock. Returns
// null for anything corrupt or from another day (the day moved on without
// this respawn — e.g. a probe jump — so it no longer applies).
export function sanitizeDeathRespawn(raw, currentDay) {
  if (!raw || typeof raw !== 'object') return null;
  const day = cleanDay(raw.day);
  if (currentDay !== undefined && day !== cleanDay(currentDay)) return null;
  const cycleSecondsTotal = dayLengthFor(day);
  const progress = clamp(raw.progress, 0, 0.999, NaN);
  if (!Number.isFinite(progress)) return null;
  const needsIn = raw.needs && typeof raw.needs === 'object' ? raw.needs : {};
  const r = raw.respawn && typeof raw.respawn === 'object' ? raw.respawn : {};
  if (!Number.isFinite(Number(r.x)) || !Number.isFinite(Number(r.y))) return null;
  return {
    day,
    progress,
    cycleSeconds: Math.round(progress * cycleSecondsTotal * 1000) / 1000,
    needs: {
      health: clamp(needsIn.health, 1, 100, DEATH_NEEDS.health),
      stamina: clamp(needsIn.stamina, 0, 100, DEATH_NEEDS.stamina),
      hunger: clamp(needsIn.hunger, 0, 100, DEATH_NEEDS.hungerFloor),
      thirst: clamp(needsIn.thirst, 0, 100, DEATH_NEEDS.thirstFloor),
    },
    respawn: {
      kind: r.kind === 'base' ? 'base' : 'spawn',
      siteId: typeof r.siteId === 'string' ? r.siteId : null,
      x: Number(r.x),
      y: Number(r.y),
      h: Number.isFinite(Number(r.h)) ? Number(r.h) : 0,
    },
    raidResolvedTonight: !!raw.raidResolvedTonight,
    recap: typeof raw.recap === 'string' ? raw.recap.slice(0, 500) : '',
  };
}

// Shape a resolveDeath outcome into the persisted pending-respawn record.
export function deathRespawnRecord(outcome) {
  return sanitizeDeathRespawn({
    day: outcome.day,
    progress: outcome.progress,
    needs: outcome.needs,
    respawn: outcome.respawn,
    raidResolvedTonight: outcome.raidResolvedTonight,
    recap: outcome.recap,
  }, outcome.day);
}
