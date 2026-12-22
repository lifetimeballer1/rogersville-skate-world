import assert from 'node:assert';
import {
  NIGHT_RAMP, nightProfile, isQuietNight, isRaidNightRamp,
  lootSearchAttracts, SLEEP_FROM_PROGRESS, SLEEP_BED_RADIUS_M,
  canSleep, sleepNeedsDrain,
  NIGHT3_EVENT_AT, NIGHT3_EVENT_LINE, NIGHT3_GONE_LINE, NIGHT3_WAKE_LINE,
  createNight3Event, eveningPrompt, nightfallLine,
} from '../../web/night_ramp.js';

let checks = 0;
const ok = (cond, msg) => { checks += 1; assert.ok(cond, msg); };

// --- the ramp table, night by night (explicit numbers, not vibes) ----------
const expect = [
  // night, cap, speed, dmg, interval, spawn, raid, lootRisk
  [1, 0, 0, 0, 1.2, 0, 1, 0],
  [2, 1, 2.2, 5, 1.6, 12, 0, 0.1],
  [3, 2, 2.45, 6, 1.5, 10, 0, 0.2],
  [4, 4, 2.6, 8, 1.4, 8, 1, 0.3],
  [5, 6, 2.75, 9, 1.3, 7, 1, 0.4],
  [6, 8, 2.9, 10, 1.2, 6, 2, 0.5],
  [7, 10, 3.0, 10, 1.2, 5.5, 2, 0.6],
  [8, 12, 3.1, 11, 1.2, 5, 3, 0.7],
  [9, 14, 3.2, 11, 1.2, 4.5, 3, 0.8],
  [10, 16, 3.3, 12, 1.2, 4, 4, 0.9],
];
for (const [n, cap, speed, dmg, hitInt, spawn, raid, risk] of expect) {
  const p = nightProfile(n);
  ok(p.night === n && p.hollowCap === cap && p.hollowSpeed === speed
    && p.hollowDamage === dmg && p.hollowHitInterval === hitInt
    && p.spawnInterval === spawn && p.raidCount === raid && p.lootRisk === risk,
    `night ${n} profile numbers`);
}
ok(NIGHT_RAMP.length === 10, 'table covers nights 1-10');
ok(Object.isFrozen(NIGHT_RAMP) && NIGHT_RAMP.every(r => Object.isFrozen(r)), 'table frozen');

// F7 D1: night 1 is one slow Hallow bump scene (raid 1, no chasers); 2 a little
// quiet, 3 event no raid, first raider raid night 4.
ok(nightProfile(1).hollowCap === 0 && nightProfile(1).raidCount === 1 && nightProfile(1).event === 'hallow-bump'
  && !isQuietNight(1), 'night 1 is the one slow Hallow bump scene, no chasers');
ok(nightProfile(2).hollowCap === 1 && nightProfile(2).raidCount === 0, 'night 2 a little quiet');
ok(nightProfile(3).event === 'door-silhouette' && nightProfile(3).raidCount === 0,
  'night 3 is the scripted beat, not a raid');
ok(isRaidNightRamp(1) && !isRaidNightRamp(2) && !isRaidNightRamp(3) && isRaidNightRamp(4),
  'night 1 has the Hallow scene, nights 2-3 no raid, first raider night 4');
ok(nightProfile(1).defenseHint === 'barricade'
  && nightProfile(3).defenseHint === 'stronger-door'
  && nightProfile(4).defenseHint === 'stronger-door'
  && nightProfile(5).defenseHint === 'fence',
  'defense progression: barricade, stronger door, then fence');

// Ramp only ever nudges up (nights 2+; night 1's single Hallow scene is its own plan), and caps out.
for (let n = 3; n <= 14; n++) {
  const a = nightProfile(n - 1), b = nightProfile(n);
  ok(b.hollowCap >= a.hollowCap && b.raidCount >= a.raidCount
    && b.lootRisk >= a.lootRisk && b.hollowDamage >= a.hollowDamage,
    `night ${n} no easier than night ${n - 1}`);
}
ok(nightProfile(30).hollowCap === 16 && nightProfile(30).raidCount === 4
  && nightProfile(30).lootRisk === 0.9 && nightProfile(30).night === 30,
  'night 10+ capped, day number preserved');
ok(nightProfile(0).night === 1 && nightProfile('x').night === 1 && nightProfile(-3).night === 1,
  'bad day input floors at night 1');
ok(nightProfile(1).hollowCap < 5 && nightProfile(2).hollowSpeed < 2.72,
  'early nights gentler than the old cap5/2.72 from night 1');

// --- loot risk ---------------------------------------------------------------
ok(!lootSearchAttracts(1, 0.9, 0), 'night 1 looting unrisky even at roll 0');
ok(!lootSearchAttracts(5, 0.5, 0), 'daytime search never attracts');
ok(!lootSearchAttracts(5, 0.79, 0), 'dusk search still safe');
ok(lootSearchAttracts(5, 0.8, 0.39) && !lootSearchAttracts(5, 0.8, 0.4),
  'night 5 risk is exactly 0.4');
ok(lootSearchAttracts(10, 0.95, 0.89) && !lootSearchAttracts(10, 0.95, 0.9),
  'night 10 risk caps at 0.9, never certain');
ok(!lootSearchAttracts(10, 0.95, NaN), 'bad roll never attracts');

// --- sleep -------------------------------------------------------------------
ok(SLEEP_FROM_PROGRESS === 0.62 && SLEEP_BED_RADIUS_M === 3.2, 'sleep constants');
ok(canSleep({ dayProgress: 0.62, nearBed: true }), 'sleep from golden hour at bed');
ok(canSleep({ dayProgress: 0.99, nearBed: true }), 'sleep late at night');
ok(!canSleep({ dayProgress: 0.61, nearBed: true }), 'no sleeping away the afternoon');
ok(!canSleep({ dayProgress: 0.9, nearBed: false }), 'no bed, no sleep');
ok(!canSleep({}), 'empty input no sleep');
{
  const d = sleepNeedsDrain(48, { hunger: 0.06, thirst: 0.09 });
  ok(Math.abs(d.hunger - 2.88) < 1e-9 && Math.abs(d.thirst - 4.32) < 1e-9,
    'sleeping through a 48s night drains normal needs');
  ok(sleepNeedsDrain(-5, { hunger: 1, thirst: 1 }).hunger === 0, 'negative seconds drain nothing');
  ok(sleepNeedsDrain(10, null).thirst === 0, 'missing rates drain nothing');
}

// --- night 3 event: exactly once, awake or asleep -----------------------------
{
  const ev = createNight3Event();
  ok(ev.update(2, 0.95) === null && ev.update(4, 0.95) === null, 'event only on night 3');
  ok(ev.update(3, NIGHT3_EVENT_AT - 0.01) === null, 'not before the beat');
  ok(ev.update(3, NIGHT3_EVENT_AT) === 'fire', 'fires at the beat');
  ok(ev.update(3, 0.99) === null && ev.fired, 'fires exactly once');
  ok(ev.sleptThrough(3) === null, 'no wake line after seeing it');
}
{
  const ev = createNight3Event();
  ok(ev.sleptThrough(2) === null && ev.sleptThrough(4) === null, 'wake line only night 3');
  ok(ev.sleptThrough(3) === NIGHT3_WAKE_LINE, 'slept through: scratch marks line');
  ok(ev.update(3, 0.99) === null, 'no double fire after sleeping through');
  ev.reset();
  ok(!ev.fired && ev.update(3, 0.9) === 'fire', 'reset re-arms (new run)');
}
ok(NIGHT3_EVENT_LINE.includes('static') && NIGHT3_EVENT_LINE.includes('front door'),
  'event line is the static + silhouette cue');
ok(NIGHT3_GONE_LINE.includes('stronger door'), 'gone line teaches stronger door');
ok(NIGHT3_WAKE_LINE.includes('did not get in'), 'wake line: sleep stayed safe');

// --- evening guidance kills dead time -----------------------------------------
ok(eveningPrompt(1, 'golden', {}).includes('quiet')
  && eveningPrompt(1, 'golden', {}).includes('barricade')
  && eveningPrompt(1, 'golden', {}).includes('Place a bed'),
  'day 1 evening: quiet tonight, barricade, place a bed');
ok(eveningPrompt(1, 'golden', { hasBed: true }).includes('Sleep in your bed'),
  'with a bed the prompt offers sleep');
ok(eveningPrompt(1, 'dusk', {}).includes('slow Hallow') && eveningPrompt(1, 'dusk', {}).includes('Barricade the front door'),
  'night 1 dusk names the one action: barricade the front door');
ok(eveningPrompt(3, 'golden', { doorTier: 1 }).includes('stronger door'),
  'night 3 evening pushes stronger door');
ok(eveningPrompt(3, 'golden', { doorTier: 2 }).includes('should hold'),
  'night 3 with tier-2 door reassures');
ok(eveningPrompt(4, 'golden', {}).includes('1 raider')
  && eveningPrompt(6, 'golden', {}).includes('2 raiders')
  && eveningPrompt(6, 'golden', {}).includes('fences'),
  'raid evenings count raiders, fences after door');
ok(eveningPrompt(5, 'noon', {}) === '', 'no prompt outside evening phases');
ok(nightfallLine(1).includes('quiet') && nightfallLine(2).includes('One Hollow')
  && nightfallLine(7).includes('Night 7'), 'nightfall lines per night');

console.log(`night_ramp_test: ${checks} checks passed`);
