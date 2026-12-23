// F7 — nights, raids and the ten days: pure rules. No DOM, no THREE, no game
// state. Boss calls taken from the plan defaults (Jesce can override later):
//   D1 night 1: ONE slow Hallow that bumps the barricade and leaves. Winnable
//      by a fresh player with the day-1 yard (barricade + campfire).
//   D2 day 10: a HOMESTEAD card at dawn on day 10, then free roam continues
//      with the night table held. The story ending stays the story ending.
// Enemy kinds in the normal night spawns: Hallow early (night 1 bump scene,
// nights 2-3 Hollows), raider mid (nights 4-9), Shepherd on the deadline night.

export const HOMESTEAD_DAY = 10;
export const HOMESTEAD_FLAG = 'homesteadCard';
export const HOMESTEAD_TITLE = 'DAY 10 · HOMESTEAD';
export const HOMESTEAD_LINES = Object.freeze([
  'Ten days at 1205. The lights are on and the yard is yours.',
  'The nights keep coming at the same table — the lights stay on.',
  'Free roam continues. The story ending is still your story ending.',
]);

export const SHEPHERD_NIGHT_TITLE = 'SHEPHERDS RIDE THE RIDGE';
export const SHEPHERD_NIGHT_LINE = 'The week is up. Shepherds ride the ridge tonight — hold the fence line and the barricade. No walls fall, no game over.';

// F15: the player's wake-up window in seconds (asleep inside -> out at the
// barrier). The scripted sim in web/f15_sim.js uses the same number.
export const WAKE_WINDOW_S = 8;
export const RAIDER_HIT_DAMAGE_MID = 12;
export const RAIDER_HIT_DAMAGE_FINALE = 24;

export const NIGHT_KINDS = Object.freeze({
  hallow: Object.freeze({ kind: 'hallow', label: 'Hallow', foe: 'Hallow', when: 'early' }),
  raider: Object.freeze({ kind: 'raider', label: 'Raider', foe: 'Raiders', when: 'mid' }),
  shepherd: Object.freeze({ kind: 'shepherd', label: 'Shepherd', foe: 'Shepherds', when: 'deadline' }),
});

export function kindWord(kind) {
  return (NIGHT_KINDS[kind] || NIGHT_KINDS.raider).foe;
}

export function kindOne(kind) {
  return (NIGHT_KINDS[kind] || NIGHT_KINDS.raider).label;
}

// Which enemy kind the normal night uses. deadlineNight is the Shepherd
// arrival night (the night the week deadline reaches zero), 0 when none.
export function nightKindFor(day, { deadlineNight = 0 } = {}) {
  const d = Math.max(1, Math.round(Number(day)) || 1);
  const dn = Math.round(Number(deadlineNight) || 0);
  if (dn > 0 && d === dn) return 'shepherd';
  if (d >= 4) return 'raider';
  return 'hallow';
}

// Plan handed to nightRaid.start for a normal night.
//   hallow night 1: one slow, passive Hallow that bumps the barrier twice and
//     leaves (no player damage, win or lose is the barricade holding).
//   shepherd: the deadline night. Stops at the fence/barricade; leaves after
//     the first bump if the yard is lit; otherwise keeps on until dawn.
//   raider: the mid-game raid (nights 4+).
export function nightSpawnPlan(day, { deadlineNight = 0, ramp = null } = {}) {
  const d = Math.max(1, Math.round(Number(day)) || 1);
  const kind = nightKindFor(d, { deadlineNight });
  const rc = ramp && Number.isFinite(Number(ramp.raidCount)) ? Math.max(0, Math.round(Number(ramp.raidCount))) : 0;
  if (kind === 'hallow') {
    if (d === 1) {
      return { kind: 'hallow', label: 'Hallow', wave: 1, hitDamage: 3, interval: 2.6, maxHits: 2, passive: true, walkSpeed: 0.85 };
    }
    return { kind: 'hallow', label: 'Hallow', wave: Math.max(1, Math.min(3, rc || 1)), hitDamage: 4, interval: 2.4, maxHits: 0, passive: false };
  }
  if (kind === 'shepherd') {
    return { kind: 'shepherd', label: 'Shepherd', wave: Math.max(1, rc || 1), hitDamage: 6, interval: 2.6, maxHits: 0, leaveIfLit: true };
  }
  // F15 measured tuning (docs/design/F15_PACING_RESULTS.md): raiders hit a
  // barrier for 12 from night 4 (24 on the night-10 finale), so a bare
  // barricade (45 hp) breaks during the player's wake-up window while a fence
  // ring (80 hp a side) holds, and a T1 ring breaks on the finale while a
  // prepared yard (T2 ring, T3 barricade) holds.
  const hitDamage = d >= 10 ? 24 : 12;
  return { kind: 'raider', label: 'Raider', wave: Math.max(1, rc || 1), hitDamage, interval: 2.5 };
}

// Evening line (golden hour): what tonight is and the one thing to prepare.
export function goldenWarning(day, { barricaded = false, lit = false, hasBed = false, deadlineNight = 0, raidCount = 0 } = {}) {
  const d = Math.max(1, Math.round(Number(day)) || 1);
  const kind = nightKindFor(d, { deadlineNight });
  const bedBit = hasBed ? 'Sleep in your bed to skip the night safely, or stay up.'
    : 'Place a bed inside so you can sleep through the night, or stay up.';
  if (kind === 'shepherd') {
    return 'Evening. Tonight is the Shepherd night: Shepherds ride the ridge. '
      + (!barricaded ? 'Barricade the front door first. ' : !lit ? 'Light the yard: one campfire. ' : 'The barricade and light are ready. ')
      + bedBit;
  }
  if (kind === 'hallow' && d === 1) {
    return 'Evening. Tonight stays quiet until one slow Hallow bumps the barricade. '
      + (!barricaded ? 'Barricade the front door first. ' : !lit ? 'Light the yard: one campfire. ' : 'The barricade holds. ')
      + bedBit;
  }
  const raiders = Math.max(1, Math.round(Number(raidCount) || 1));
  const act = !barricaded ? 'Barricade the front door first. ' : !lit ? 'Light the yard: one campfire first. ' : '';
  return 'Evening. ' + raiders + (raiders === 1 ? ' raider' : ' raiders') + ' will test the base tonight. '
    + act + 'Repair the barricade, then hold the door. ' + bedBit;
}

// Dusk line: names the ONE action the player should take now.
export function duskWarning(day, { barricaded = false, lit = false, deadlineNight = 0, raidCount = 0 } = {}) {
  const d = Math.max(1, Math.round(Number(day)) || 1);
  const kind = nightKindFor(d, { deadlineNight });
  const action = !barricaded ? 'Barricade the front door.'
    : !lit ? 'Light the yard: one campfire.'
      : 'Stay in or sleep — the yard is ready.';
  if (kind === 'shepherd') return 'Dusk — Shepherds ride the ridge tonight. ' + action;
  if (kind === 'hallow' && d === 1) return 'Dusk — one slow Hallow will bump the barricade tonight. ' + action;
  if (kind === 'hallow') return 'Dusk — ' + (lit ? 'the Hollow are close tonight. Stay in or sleep.' : 'the Hollow are close tonight. Light the yard: one campfire.');
  const raiders = Math.max(1, Math.round(Number(raidCount) || 1));
  return 'Dusk — ' + raiders + (raiders === 1 ? ' raider' : ' raiders') + ' tonight. ' + action;
}

// Dawn report: three short lines (what held, what broke, what it cost) and
// a fourth line only when something was banked.
export function dawnReportLines({ kind = 'raider', reason = 'held', damaged = [], summary = '', stolen = null, kills = 0, banked = '' } = {}) {
  const foe = kindWord(kind);
  const list = (Array.isArray(damaged) ? damaged : []).filter(Boolean);
  const n = Math.max(0, Math.round(Number(kills) || 0));
  const lost = list.find((d) => d.destroyed || (Number(d.hp) || 0) <= 0) || null;
  const broke = summary || (list.length
    ? 'Damaged: ' + list.map((d) => (d.label || d.type || 'Piece') + ' ' + Math.max(0, Math.round(Number(d.hp) || 0)) + '/' + Math.max(0, Math.round(Number(d.maxHp) || 0)) + ((d.destroyed || (Number(d.hp) || 0) <= 0) ? ' rubble' : '')).join(' · ')
    : '');
  let held;
  if (reason === 'died') held = 'Held: no — you went down before dawn.';
  else if (lost) held = 'Held: no — the ' + (lost.label || lost.type || 'yard') + ' broke.';
  else if (reason === 'slain') held = 'Held: you drove the ' + foe.toLowerCase() + ' off' + (n ? ' — ' + n + ' down.' : '.');
  else if (stolen && Number(stolen.amount) > 0) held = 'Held: no — they got inside.';
  else held = 'Held: the ' + foe.toLowerCase() + ' left at dawn' + (n ? ' — ' + n + ' down.' : '.');
  const dmg = list.reduce((s, d) => s + Math.max(0, Number(d.amount) || 0), 0);
  const costBits = [];
  if (list.length) costBits.push(dmg + ' hp off ' + list.length + (list.length === 1 ? ' piece' : ' pieces'));
  if (stolen && Number(stolen.amount) > 0) costBits.push(Number(stolen.amount) + ' ' + stolen.res + ' stolen');
  else costBits.push('nothing stolen');
  const cost = 'Cost: ' + costBits.join(', ') + '.';
  const lines = [held, list.length && broke ? broke : 'Broke: nothing.', cost];
  const b = banked ? String(banked) : '';
  if (b) lines.push(/^Banked:/.test(b) ? b : 'Banked: ' + b + '.');
  return lines;
}

// Day 10 homestead card: shown once at dawn on day 10, then free roam goes on.
export function homesteadCard(day, { shown = false } = {}) {
  const d = Math.round(Number(day)) || 0;
  if (shown || d < HOMESTEAD_DAY) return { show: false, title: HOMESTEAD_TITLE, lines: [] };
  return { show: true, title: HOMESTEAD_TITLE, lines: HOMESTEAD_LINES.slice() };
}
