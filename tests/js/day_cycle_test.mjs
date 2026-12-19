// Day length + death cost (slice 5). Run: node tests/js/day_cycle_test.mjs
import assert from 'node:assert';
import {
  DAY_TABLE, TRAVEL, NIGHT_AT, DUSK_AT, SLEEP_FROM_AT, NIGHT_EVENT_AT,
  dayLengthFor, dayBudget, progressPhaseWord,
  resolveDeath, deathRecap, sanitizeDeathRespawn, deathRespawnRecord,
} from '../../web/day_cycle.js';

let n = 0; const ok = (c, m) => { assert.ok(c, m); n++; };
const eq = (a, b, m) => { assert.deepStrictEqual(a, b, m); n++; };

// ---- the explicit table -----------------------------------------------------
eq(DAY_TABLE.map((r) => [r.day, r.cycleSeconds]),
  [[1, 360], [2, 420], [3, 480], [4, 540], [5, 600]], 'day table 360..600');
eq([1, 2, 3, 4, 5, 6, 12, 99].map(dayLengthFor),
  [360, 420, 480, 540, 600, 600, 600, 600], 'day 5+ holds, never shrinks');
for (let d = 1; d < 30; d++) {
  ok(dayLengthFor(d + 1) >= dayLengthFor(d), `day ${d + 1} no shorter than day ${d}`);
}
eq([0, -3, NaN, 'x', undefined].map(dayLengthFor),
  [360, 360, 360, 360, 360], 'corrupt day -> day 1 length');

// ---- travel justification ---------------------------------------------------
const b1 = dayBudget(1); const b2 = dayBudget(2); const b3 = dayBudget(3);
const b5 = dayBudget(5); const b9 = dayBudget(9);
eq(b1.spawnTo1205SkateSeconds, 14, '1295->1205 is 14 s on the board');
eq(b5.stripCarOneWaySeconds, 154, 'Strip one way ~154 s driving');
eq(b5.stripCarRoundTripSeconds, 307, 'Strip round trip ~307 s driving');
eq(b5.stripBikeOneWaySeconds, 310, 'Strip one way ~310 s by bike');
// The old Day 5+ cycle (120 s) was shorter than the one-way drive; the new
// daylight alone must cover a round trip plus real looting time.
ok(120 < b5.stripCarOneWaySeconds, 'old 120 s cycle < one-way drive (the bug)');
ok(b5.daylightSeconds - b5.stripCarRoundTripSeconds >= 120,
  'day 5+ daylight = round trip + >=120 s of stops');
ok(b3.daylightSeconds > b3.stripCarRoundTripSeconds,
  'day 3 first real expedition fits before dusk');
ok(b2.daylightSeconds - b2.stripCarRoundTripSeconds < 30,
  'day 2 town run leaves almost no loot time (town is later)');
ok(b2.stripBikeOneWaySeconds >= b2.daylightSeconds - 10,
  'bike to the Strip arrives around dusk on day 2');
ok(b1.daylightSeconds >= 2 * 1000 / TRAVEL.skateMps,
  'day 1 daylight covers a 1 km skate round trip for the parts hunt');
// Night stays sane and grows with the day instead of blinking by.
eq([b1.nightSeconds, b2.nightSeconds, b3.nightSeconds, dayBudget(4).nightSeconds, b5.nightSeconds],
  [72, 84, 96, 108, 120], 'night 72 s -> 120 s');
eq(b9, { ...b5, day: 9 }, 'day 9 budget = day 5 budget');
for (const d of [1, 2, 3, 4, 5, 8]) {
  const b = dayBudget(d);
  ok(b.nightSeconds / b.cycleSeconds === 0.2, `day ${d} night is 20% of cycle`);
  ok(b.daylightSeconds < b.nightAtSeconds, `day ${d} dusk before nightfall`);
}

// ---- progress semantics stay compatible with slice 3 ------------------------
eq([SLEEP_FROM_AT, DUSK_AT, NIGHT_AT, NIGHT_EVENT_AT], [0.62, 0.75, 0.8, 0.86],
  'sleep 0.62 / dusk 0.75 / night 0.8 / night-3 event 0.86 unchanged');
eq(b1.sleepFromSeconds, 223, 'day 1 sleep-eligible at 223 s (first five minutes)');
eq(b3.sleepFromSeconds, 298, 'day 3 sleep-eligible at 298 s');
ok(Math.round(480 * NIGHT_EVENT_AT) - b3.nightAtSeconds === 29,
  'night-3 event lands 29 s into night 3, not at dawn');
eq(['daytime', 'golden hour', 'dusk', 'night'],
  [0.1, 0.62, 0.77, 0.9].map(progressPhaseWord), 'phase words');

// ---- death keeps the clock --------------------------------------------------
const spawn = { x: 26, y: -630, h: 1.2 };
const base = { siteId: 'turner-1205-white-house', x: 154, y: -683, h: 0 };
const nightDeath = resolveDeath({
  day: 3, progress: 0.9,
  needs: { health: 0, stamina: 10, hunger: 80, thirst: 65 },
  carried: { food: 3, water: 2, parts: 1, chits: 7 },
  base, spawn,
  raid: { isRaidNight: true, alreadyResolved: false, active: true },
});
eq(nightDeath.day, 3, 'death does not advance the day');
eq(nightDeath.progress, 0.9, 'death keeps cycle progress (no dawn skip)');
eq(nightDeath.cycleSeconds, 432, 'death keeps cycle seconds');
eq(nightDeath.phaseWord, 'night', 'die at night, wake at night');
const dawnFrame = resolveDeath({ day: 2, progress: 1, carried: {}, spawn, raid: {} });
ok(dawnFrame.progress < 1 && dawnFrame.progress > 0.99,
  'death in the dawn frame does not wrap the day for free');
const bySeconds = resolveDeath({ day: 5, cycleSeconds: 300, carried: {}, spawn, raid: {} });
eq(bySeconds.progress, 0.5, 'cycleSeconds input converts to progress');

// ---- death costs the carried haul, not the stash ----------------------------
eq(nightDeath.lost, { food: 3, water: 2, parts: 1 }, 'carried haul is lost');
eq(nightDeath.lostTotal, 6, 'lost total counts units');
eq(nightDeath.keptCarried, { chits: 7 }, 'chits (pocket scrip) survive');
const protectedParts = resolveDeath({
  day: 2, progress: 0.4, carried: { parts: 1, food: 2 },
  protectedKeys: ['parts'], spawn, raid: {},
});
eq(protectedParts.lost, { food: 2 }, 'caller-protected keys are not lost');
eq(protectedParts.keptCarried, { parts: 1 }, 'protected key kept (slice 1 parts hook)');
const emptyPack = resolveDeath({ day: 1, progress: 0.3, carried: {}, spawn, raid: {} });
eq(emptyPack.lostTotal, 0, 'empty pack loses nothing');
ok(emptyPack.recap.includes('pack was empty'), 'recap says the pack was empty');
const corrupt = resolveDeath({
  day: 1, progress: 0.3, carried: { food: -2, water: 2.9, junk: 'x' }, spawn, raid: {},
});
eq(corrupt.lost, { water: 2 }, 'corrupt carried counts cleaned');
const carriedIn = { food: 2 };
resolveDeath({ day: 1, progress: 0.3, carried: carriedIn, spawn, raid: {} });
eq(carriedIn, { food: 2 }, 'resolveDeath never mutates its input');

// ---- needs are not refilled, but death cannot loop --------------------------
eq(nightDeath.needs, { health: 50, stamina: 50, hunger: 50, thirst: 50 },
  'wake at half health, needs capped at 50 (not 100/80/80)');
const starved = resolveDeath({
  day: 4, progress: 0.5, needs: { health: 0, stamina: 0, hunger: 0, thirst: 0 },
  carried: {}, spawn, raid: {},
});
eq(starved.needs, { health: 50, stamina: 50, hunger: 25, thirst: 25 },
  'starvation death wakes with a floor, not a death loop');

// ---- respawn: base if claimed, else 1295 ------------------------------------
eq(nightDeath.respawn.kind, 'base', 'claimed base is the respawn');
eq([nightDeath.respawn.x, nightDeath.respawn.y], [154, -683], 'respawn at base site');
eq(emptyPack.respawn.kind, 'spawn', 'no base yet -> back at 1295');
eq([emptyPack.respawn.x, emptyPack.respawn.y], [26, -630], '1295 coordinates kept');

// ---- tonight's raid resolves at most once -----------------------------------
const raidCase = (progress, raid) => resolveDeath({
  day: 4, progress, carried: {}, base, spawn, raid,
}).raidAction;
eq(raidCase(0.9, { isRaidNight: true, alreadyResolved: true, active: false }),
  'already-resolved', 'resolved raid never re-resolves on death');
eq(raidCase(0.9, { isRaidNight: true, alreadyResolved: true, active: true }),
  'already-resolved', 'already-resolved wins even if actors linger');
eq(raidCase(0.9, { isRaidNight: true, alreadyResolved: false, active: true }),
  'resolve-active', 'active raid ends once at death');
eq(raidCase(0.85, { isRaidNight: true, alreadyResolved: false, active: false }),
  'resolve-nightfall', 'past nightfall, unresolved raid resolves once');
eq(raidCase(0.77, { isRaidNight: true, alreadyResolved: false, active: false }),
  'pending-tonight', 'dusk death does not pre-resolve or dodge the raid');
eq(raidCase(0.4, { isRaidNight: true, alreadyResolved: false, active: false }),
  'pending-tonight', 'daytime death: raid still comes tonight');
eq(raidCase(0.9, { isRaidNight: false, alreadyResolved: false, active: false }),
  'none', 'quiet night stays quiet');
ok(resolveDeath({ day: 4, progress: 0.9, carried: {}, spawn,
  raid: { isRaidNight: true, alreadyResolved: true } }).raidResolvedTonight,
  'already-resolved marks tonight settled');
ok(!nightDeath.raidResolvedTonight,
  'resolve-active is not settled until the caller resolves it');

// ---- recap teaches ----------------------------------------------------------
ok(nightDeath.recap.includes('3 food') && nightDeath.recap.includes('2 water'),
  'recap names the lost haul');
ok(nightDeath.recap.includes('same day, still night'), 'recap says the clock kept');
ok(nightDeath.recap.includes('Stash the haul at home before dark'),
  'recap teaches the stash lesson');
ok(deathRecap(resolveDeath({ day: 4, progress: 0.4, carried: {}, spawn,
  raid: { isRaidNight: true } })).includes('still coming'),
  'recap warns the raid is still coming after a daytime death');

// ---- persisted pending respawn ----------------------------------------------
const record = deathRespawnRecord(nightDeath);
eq(record.day, 3, 'record keeps the day');
eq(record.progress, 0.9, 'record keeps progress across the death screen');
eq(record.cycleSeconds, 432, 'record keeps cycle seconds');
eq(sanitizeDeathRespawn(record, 3), record, 'record round-trips sanitize');
eq(sanitizeDeathRespawn(record, 4), null, 'stale record from another day dropped');
eq(sanitizeDeathRespawn(null, 1), null, 'null record -> null');
eq(sanitizeDeathRespawn({ day: 1, progress: 'x', respawn: spawn }, 1), null,
  'corrupt progress -> null');
eq(sanitizeDeathRespawn({ day: 1, progress: 0.5, respawn: {} }, 1), null,
  'missing respawn point -> null');
const clamped = sanitizeDeathRespawn(
  { day: 2, progress: 5, needs: { health: 999 }, respawn: spawn }, 2);
ok(clamped.progress <= 0.999 && clamped.needs.health === 100,
  'persisted values clamped, never a free dawn');

console.log(`PASS day_cycle (${n} checks)`);
