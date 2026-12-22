// Night ramp + sleep for Rogersville: After the Quiet (slice 3, 2026-12-19).
//
// Tension's settled direction (2026-12-18): night one quiet, night two a
// little quiet, night three surprise them with a little creepiness; looting
// is pretty unrisky at first and every night gets a little more risky (not
// too hard), forcing upgrades — stronger doors first, then fences, turrets
// in the future (not built here). Sleeping in a bed skips the night safely;
// staying up is optional and never tested by the sleep itself.
//
// Before this slice every night was the same test from night 1: Hollow cap 5
// (3 + day*2) at 2.72 m/s for 10 dmg/1.2 s, and a raider from night 2 — so
// the Day-1 barricade had no visible payoff and there was no sleep at all.
//
// Pure module (imports cleanly in Node); game.js owns the wiring. This table
// is the single source for the ramp: game.js overrides the siege hollow plan
// and the raid wave with these numbers, so siege.js/night_raid.js defaults
// no longer decide how hard a night is.
//
// Night N is the night of day N (day progress >= SWARM_NIGHT_AT in game.js).
//   hollowCap        max Hollow alive at once (0 = truly quiet)
//   hollowSpeed      m/s (player skate cruise is far faster; all kiteable)
//   hollowDamage     hp per Hollow hit, every hollowHitInterval seconds
//   spawnInterval    seconds between Hollow spawns
//   raidCount        raiders that walk to the base (0 = no raid)
//   lootRisk         0..1 chance a night search draws one extra Hollow
//   event            scripted beat id, or null
//   defenseHint      the upgrade this night is teaching (doors, then fences)

export const NIGHT_RAMP = Object.freeze([
  // night 1 (F7 D1): one slow Hallow bumps the barricade twice and leaves.
  // No chasers, no steal, no player damage; looting stays unrisky.
  Object.freeze({ night: 1, label: 'one slow Hallow', hollowCap: 0, hollowSpeed: 0, hollowDamage: 0, hollowHitInterval: 1.2, spawnInterval: 0, raidCount: 1, lootRisk: 0, event: 'hallow-bump', defenseHint: 'barricade' }),
  // night 2: a little quiet. One slow, weak Hollow teaches the swing.
  Object.freeze({ night: 2, label: 'a little quiet', hollowCap: 1, hollowSpeed: 2.2, hollowDamage: 5, hollowHitInterval: 1.6, spawnInterval: 12, raidCount: 0, lootRisk: 0.1, event: null, defenseHint: 'barricade' }),
  // night 3: the surprise. Two Hollow, no raid yet — the scripted door beat
  // (silhouette + radio-static cue, no damage) is the scare, not a fight.
  Object.freeze({ night: 3, label: 'something at the door', hollowCap: 2, hollowSpeed: 2.45, hollowDamage: 6, hollowHitInterval: 1.5, spawnInterval: 10, raidCount: 0, lootRisk: 0.2, event: 'door-silhouette', defenseHint: 'stronger-door' }),
  // night 4: first raider. The stronger door is the answer being taught.
  Object.freeze({ night: 4, label: 'first raider', hollowCap: 4, hollowSpeed: 2.6, hollowDamage: 8, hollowHitInterval: 1.4, spawnInterval: 8, raidCount: 1, lootRisk: 0.3, event: null, defenseHint: 'stronger-door' }),
  Object.freeze({ night: 5, label: 'pressure builds', hollowCap: 6, hollowSpeed: 2.75, hollowDamage: 9, hollowHitInterval: 1.3, spawnInterval: 7, raidCount: 1, lootRisk: 0.4, event: null, defenseHint: 'fence' }),
  Object.freeze({ night: 6, label: 'pressure builds', hollowCap: 8, hollowSpeed: 2.9, hollowDamage: 10, hollowHitInterval: 1.2, spawnInterval: 6, raidCount: 2, lootRisk: 0.5, event: null, defenseHint: 'fence' }),
  Object.freeze({ night: 7, label: 'hard nights', hollowCap: 10, hollowSpeed: 3.0, hollowDamage: 10, hollowHitInterval: 1.2, spawnInterval: 5.5, raidCount: 2, lootRisk: 0.6, event: null, defenseHint: 'fence' }),
  Object.freeze({ night: 8, label: 'hard nights', hollowCap: 12, hollowSpeed: 3.1, hollowDamage: 11, hollowHitInterval: 1.2, spawnInterval: 5, raidCount: 3, lootRisk: 0.7, event: null, defenseHint: 'fence' }),
  Object.freeze({ night: 9, label: 'hard nights', hollowCap: 14, hollowSpeed: 3.2, hollowDamage: 11, hollowHitInterval: 1.2, spawnInterval: 4.5, raidCount: 3, lootRisk: 0.8, event: null, defenseHint: 'fence' }),
  // night 10+: capped here. Cap 16 stays under the old 18 phone budget and
  // speed 3.3 stays kiteable on a board; risk stops short of certain.
  Object.freeze({ night: 10, label: 'the long dark', hollowCap: 16, hollowSpeed: 3.3, hollowDamage: 12, hollowHitInterval: 1.2, spawnInterval: 4, raidCount: 4, lootRisk: 0.9, event: null, defenseHint: 'fence' }),
]);

export function nightProfile(day) {
  const d = Math.max(1, Math.round(Number(day)) || 1);
  const row = NIGHT_RAMP[Math.min(d, NIGHT_RAMP.length) - 1];
  return { ...row, night: d };
}

export function isQuietNight(day) {
  const p = nightProfile(day);
  return p.hollowCap === 0 && p.raidCount === 0;
}

export function isRaidNightRamp(day) {
  return nightProfile(day).raidCount > 0;
}

// A night search draws one extra Hollow with probability lootRisk. The roll
// is injected (seeded in game.js) so this stays deterministic and testable.
// Daytime searching is never risky; night 1 is never risky at any hour.
export function lootSearchAttracts(day, dayProgress, roll) {
  const p = nightProfile(day);
  if (p.lootRisk <= 0) return false;
  if (!(Number(dayProgress) >= 0.8)) return false;
  const r = Number(roll);
  return Number.isFinite(r) && r >= 0 && r < p.lootRisk;
}

// ---- sleep ---------------------------------------------------------------
// Sleep is offered from golden hour (progress 0.62, when the light turns)
// beside an intact bed/bedroll. It always succeeds and always lands at dawn:
// no raid damage, no Hollow test, whatever the night. The cost is the hours
// themselves (no night looting/crafting) plus normal overnight needs drain.
export const SLEEP_FROM_PROGRESS = 0.62;
export const SLEEP_BED_RADIUS_M = 3.2;

export function canSleep({ dayProgress, nearBed } = {}) {
  return !!nearBed && Number(dayProgress) >= SLEEP_FROM_PROGRESS;
}

// Needs drained by sleeping through `seconds` at the normal rates, so sleep
// is safe but not free food/water. Rates mirror hazard_needs NEED_RATES;
// passed in so the two modules cannot drift silently in game.js.
export function sleepNeedsDrain(seconds, rates) {
  const s = Math.max(0, Number(seconds) || 0);
  const hunger = Math.max(0, Number(rates && rates.hunger) || 0);
  const thirst = Math.max(0, Number(rates && rates.thirst) || 0);
  return { hunger: hunger * s, thirst: thirst * s };
}

// ---- night 3 scripted beat ------------------------------------------------
// Once, partway into night 3: a still silhouette outside the front door and
// a burst of radio static (visual cue in game.js; no new audio). It does not
// move, chase, or damage — the barricade holds and it is gone. If the player
// slept through it, the wake line tells them something scratched in the
// night and did not get in. Either way it fires exactly once.
export const NIGHT3_EVENT_AT = 0.86;
export const NIGHT3_EVENT_LINE = 'The radio spits static. Something is standing outside the front door — still, watching. It does not knock.';
export const NIGHT3_GONE_LINE = 'Gone. Whatever it was, the barricade held. A stronger door would hold longer.';
export const NIGHT3_WAKE_LINE = 'Scratch marks on the front door. Something tried it in the night. It did not get in.';

export function createNight3Event() {
  let fired = false;
  return {
    // Returns 'fire' once when night 3 reaches the beat while awake.
    update(day, dayProgress) {
      if (fired) return null;
      if (Math.round(Number(day)) !== 3) return null;
      if (!(Number(dayProgress) >= NIGHT3_EVENT_AT)) return null;
      fired = true;
      return 'fire';
    },
    // Sleeping through night 3 still lands the beat, as a wake line.
    sleptThrough(day) {
      if (fired) return null;
      if (Math.round(Number(day)) !== 3) return null;
      fired = true;
      return NIGHT3_WAKE_LINE;
    },
    get fired() { return fired; },
    reset() { fired = false; },
  };
}

// ---- evening guidance ------------------------------------------------------
// Kills the Day-1 dead time guidance-wise: at golden hour the game says what
// tonight is and what to do about it (barricade, bed, sleep or stay up), so
// the barricade's payoff is visible before night 1 even starts.
export function eveningPrompt(day, phase, { hasBed = false, doorTier = 0 } = {}) {
  const p = nightProfile(day);
  const bedBit = hasBed ? 'Sleep in your bed to skip the night safely, or stay up.'
    : 'Place a bed inside so you can sleep through the night, or stay up.';
  if (phase === 'golden') {
    if (p.night === 1) return 'Evening. Tonight stays quiet until one slow Hallow bumps the barricade — barricade the front door so it holds. ' + bedBit;
    if (p.night === 2) return 'Evening. Tonight stays mostly quiet. Check the barricade. ' + bedBit;
    if (p.night === 3) return 'Evening. Something feels off tonight. ' + (doorTier >= 2
      ? 'Your stronger door should hold. ' : 'A stronger door barricade is the first upgrade worth making. ') + bedBit;
    if (p.raidCount > 0) return 'Evening. ' + p.raidCount + (p.raidCount === 1 ? ' raider' : ' raiders')
      + ' will test the base tonight. ' + (p.defenseHint === 'fence'
        ? 'Door first, then fences. ' : 'A stronger door is the answer. ') + bedBit;
    return 'Evening. The Hollow come after dark. ' + bedBit;
  }
  if (phase === 'dusk') {
    if (p.night === 1) return 'Night 1 — one slow Hallow will bump the barricade. Barricade the front door, then light the yard.';
    if (p.night === 2) return 'Night 2 — mostly quiet. One Hollow may shuffle by. ' + bedBit;
    if (p.night === 3) return 'Night 3. Stay near the house. ' + bedBit;
    if (p.raidCount > 0) return 'Night falls soon — ' + p.raidCount + (p.raidCount === 1 ? ' raider' : ' raiders')
      + ' coming. Get home, repair, then sleep or hold the door.';
    return 'Night falls soon — ' + p.hollowCap + ' Hollow at most. ' + bedBit;
  }
  return '';
}

export function nightfallLine(day) {
  const p = nightProfile(day);
  if (p.night === 1) return 'Night 1 — quiet night, one slow Hallow at the barricade. Stay in or sleep.';
  if (p.hollowCap === 0) return 'Night ' + p.night + ' — quiet. Sleep in your bed or stay up and craft.';
  if (p.night === 2) return 'Night 2 — mostly quiet. One Hollow out there. Tap Use to swing.';
  if (p.night === 3) return 'Night 3. The Hollow are close tonight. Stay near the house.';
  return 'Night ' + p.night + ' — the Hollow are coming. Tap Use to swing.';
}
