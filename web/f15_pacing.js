// F15 — progression, pacing and content fill: pure data + builders.
// No DOM, no THREE. One source of truth for:
//   1. UNLOCK_TABLE — one new thing per day for the ten days (piece or recipe,
//      weapon spawn at a site, side job, night event). Every key is a real key
//      that exists in the game data (base pieces / recipes / WEAPON_DEFS /
//      side mission ids / NIGHT_KINDS + NIGHT_RAMP).
//   2. The waking summary (three lines: last night, today's ask, dark in X).
//   3. The four small discoveries along Turner Lindsey and the strip, and the
//      boss's call from F12: ONE risk-2 cache + one named landmark on the
//      spawn -> 1205 walk.
//   4. F15 state (found discoveries, taken weapon spawns) — saved in the
//      profile flags like the rest of the story.
//
// Skills used: level-design (route cache, landmark, discovery spacing),
// game-ui-ux (waking lines, journal rows), game-feel (a new thing each day).

import { NIGHT_KINDS, nightKindFor } from './f7_nights.js';
import { nightProfile } from './night_ramp.js';
import { dayLengthFor, NIGHT_AT } from './day_cycle.js';
import { BLUEPRINTS, KNOWN_FROM_START, PIECE_BLUEPRINT } from './start_route.js';
import { WEAPON_DEFS } from './weapons.js';

export const F15_VERSION = 1;

// Real keys the unlock table may name. The test checks each against the
// shipped data (data/game/base_pieces.json, data/game/recipes.json,
// WEAPON_DEFS, data/game/missions.json).
export const RECIPE_IDS = Object.freeze(['bandage', 'field_repair', 'harden', 'brace_repair', 'temper_barrier']);
export const PIECE_IDS = Object.freeze(['barricade', 'fence', 'workbench', 'water_collector', 'beacon', 'campfire', 'stash', 'bedroll']);
export const SIDE_JOB_IDS = Object.freeze(['S_OWH', 'S_CHALK_1', 'S_CHALK_2', 'S_CHALK_3', 'S_SCRAP', 'S_COURIER']);

export const PIECE_LABELS = Object.freeze({
  barricade: 'Barricade', fence: 'Fence', workbench: 'Workbench', water_collector: 'Water collector',
  beacon: 'Beacon', campfire: 'Campfire', stash: 'Stash', bedroll: 'Bedroll',
  bandage: 'Bandage', field_repair: 'Field repair', harden: 'Harden barrier',
  brace_repair: 'Brace repair', temper_barrier: 'Temper barrier',
});

// Weapon spawn sites (scene metres, same frame as START_1295 / HOME_SITE).
// All four sit clear of building footprints and POI hazard radii.
export const WEAPON_SITES = Object.freeze({
  spawn1295: Object.freeze({ id: 'spawn1295', label: '1295 Turner Lindsey', x: 26, y: -630 }),
  house1205: Object.freeze({ id: 'house1205', label: '1205 front yard', x: 150, y: -688 }),
  barn1205: Object.freeze({ id: 'barn1205', label: '1205 barn', x: 163, y: -692 }),
  yard1205: Object.freeze({ id: 'yard1205', label: '1205 back yard', x: 170, y: -690 }),
  strip: Object.freeze({ id: 'strip', label: 'US-72 strip', x: 2140, y: -2660 }),
  stripW: Object.freeze({ id: 'stripW', label: 'US-72 strip west', x: 2110, y: -2655 }),
});

export const SIDE_JOB_LABELS = Object.freeze({
  S_OWH: "Della's On the Way Home",
  S_CHALK_1: "Della's chalkboard: clear the ridge cache",
  S_CHALK_2: "Della's chalkboard: hold the 1205 door",
  S_CHALK_3: "Della's chalkboard: carry the note",
  S_SCRAP: 'Workbench scrap run',
  S_COURIER: 'Relay courier run',
});

// The side job a day opens: day 1 Della's On the Way Home, day 5 the scrap
// run, day 8 the courier run, every other day the chalkboard rotation.
export function sideJobForDay(day) {
  const d = Math.max(1, Math.round(Number(day)) || 1);
  if (d === 1) return 'S_OWH';
  if (d === 5) return 'S_SCRAP';
  if (d === 8) return 'S_COURIER';
  return 'S_CHALK_' + (((d - 1) % 3) + 1);
}

// Night event key for a day: the enemy kind (NIGHT_KINDS) + the ramp's
// scripted event id (NIGHT_RAMP, may be null) + the ramp label.
export function nightEventFor(day) {
  const d = Math.max(1, Math.round(Number(day)) || 1);
  const kind = nightKindFor(d);
  const ramp = nightProfile(d);
  return {
    kind,
    event: ramp.event || null,
    label: (NIGHT_KINDS[kind] ? NIGHT_KINDS[kind].label : kind) + ' — ' + ramp.label,
    raidCount: ramp.raidCount,
  };
}

// day -> [pieceKind, pieceId, weaponId, siteId, sideJobId]
const ROWS = [
  [1, 'piece', 'barricade', 'skateboard', 'spawn1295'],
  [2, 'piece', 'fence', 'crowbar', 'barn1205'],
  [3, 'recipe', 'bandage', 'knife', 'house1205'],
  [4, 'piece', 'workbench', 'wrench', 'barn1205'],
  [5, 'recipe', 'field_repair', 'hatchet', 'barn1205'],
  [6, 'recipe', 'harden', 'hammer-claw', 'yard1205'],
  [7, 'piece', 'water_collector', 'bat', 'strip'],
  [8, 'recipe', 'temper_barrier', 'crowbar', 'stripW'],
  [9, 'recipe', 'brace_repair', 'hatchet', 'strip'],
  [10, 'piece', 'beacon', 'bat', 'barn1205'],
];

export const UNLOCK_TABLE = Object.freeze(ROWS.map(([day, pkind, pid, wid, siteId]) => {
  const site = WEAPON_SITES[siteId];
  const side = sideJobForDay(day);
  const wdef = WEAPON_DEFS[wid];
  const night = nightEventFor(day);
  return Object.freeze({
    day,
    piece: Object.freeze({
      kind: pkind, id: pid, opensOn: day,
      label: PIECE_LABELS[pid] || pid,
      blueprint: pkind === 'piece' ? (PIECE_BLUEPRINT[pid] || (BLUEPRINTS.some((b) => b.id === pid) ? pid : null)) : null,
    }),
    weapon: Object.freeze({
      id: 'w-d' + day, weapon: wid, opensOn: day,
      label: (wdef ? wdef.label : wid) + ' at ' + site.label,
      site: siteId, x: site.x, y: site.y,
    }),
    sideJob: Object.freeze({ id: side, opensOn: day, label: SIDE_JOB_LABELS[side] || side }),
    night: Object.freeze({ ...night, opensOn: day }),
    label: (PIECE_LABELS[pid] || pid) + ' · ' + (wdef ? wdef.label : wid) + ' at ' + site.label
      + ' · ' + (SIDE_JOB_LABELS[side] || side) + ' · ' + night.label,
  });
}));

export const UNLOCK_DAYS = UNLOCK_TABLE.length;

export function unlockForDay(day) {
  const d = Math.max(1, Math.min(UNLOCK_DAYS, Math.round(Number(day)) || 1));
  return UNLOCK_TABLE[d - 1];
}

// The day a real key opens (1..10), or null when the key is not in the table.
export function opensOn(kind, id) {
  for (const r of UNLOCK_TABLE) {
    if ((kind === 'piece' || kind === 'recipe') && r.piece.id === id) return r.day;
    if (kind === 'weapon' && r.weapon.weapon === id) return r.day;
    if (kind === 'weaponSpawn' && r.weapon.id === id) return r.day;
    if (kind === 'sideJob' && r.sideJob.id === id) return r.day;
  }
  return null;
}

// Unlock gate: a key is open from the dawn of the day it opens on.
export function isUnlocked(kind, id, day) {
  const on = opensOn(kind, id);
  if (on === null) return false;
  return (Math.round(Number(day)) || 1) >= on;
}

// Everything open by `day` (pieces + recipes, weapon spawns, side jobs) and
// the rows still to come.
export function unlocksUpTo(day) {
  const d = Math.round(Number(day)) || 1;
  const pieces = [], weapons = [], sideJobs = [];
  for (const r of UNLOCK_TABLE) {
    if (r.day > d) break;
    pieces.push({ day: r.day, kind: r.piece.kind, id: r.piece.id });
    weapons.push(r.weapon);
    sideJobs.push(r.sideJob);
  }
  return { pieces, weapons, sideJobs };
}

// Weapon spawns as world pickups. One per day (id 'w-d<day>'); taken once.
export const F15_WEAPON_SPAWNS = Object.freeze(UNLOCK_TABLE.map((r) => Object.freeze({
  id: r.weapon.id, day: r.day, weapon: r.weapon.weapon,
  siteId: r.weapon.site, x: r.weapon.x, y: r.weapon.y,
  label: r.weapon.label,
  prompt: 'Take the ' + ((WEAPON_DEFS[r.weapon.weapon] && WEAPON_DEFS[r.weapon.weapon].label) || r.weapon.weapon).toLowerCase(),
})));

export function weaponSpawnById(id) {
  return F15_WEAPON_SPAWNS.find((s) => s.id === id) || null;
}

export function weaponSpawnsOpen(day) {
  const d = Math.round(Number(day)) || 1;
  return F15_WEAPON_SPAWNS.filter((s) => s.day <= d);
}

// ------------------------------------------------------------- discoveries --
// Four small things along Turner Lindsey and the strip. Every one is a real
// board ride from the road shoulder, clear of buildings and hazard radii, and
// pays back from the existing economy (chits / wood / cloth / food / water).
export const DISCOVERIES = Object.freeze([
  Object.freeze({
    id: 'note', kind: 'note', name: 'The Folded Note', x: 56, y: -653,
    title: 'THE FOLDED NOTE', prompt: 'Read the folded note',
    line: 'A supply list in pencil, tucked under a fence staple on Turner Lindsey: "wood, cloth, chits — lock the door, leave a light."',
    journal: 'Found the folded note pinned by Turner Lindsey: lock the door, leave a light.',
    reward: Object.freeze({ chits: 1 }), rewardLine: '+1 chit, taped to the paper.',
  }),
  Object.freeze({
    id: 'cache', kind: 'cache', name: 'The Turnaround Cache', x: 108, y: -672,
    title: 'THE TURNAROUND CACHE', prompt: 'Open the turnaround cache',
    line: 'A milk crate under the white-house drive, with a note from whoever lived here last: "Traded two boards for a dry place. Worth it. Take what is left."',
    journal: 'Found the turnaround cache by the 1205 drive: someone traded two boards for a dry place.',
    reward: Object.freeze({ wood: 2, cloth: 1 }), rewardLine: '+2 wood, +1 cloth.',
  }),
  Object.freeze({
    id: 'yard', kind: 'safe-yard', name: 'The Quiet Yard', x: 196, y: -660,
    title: 'THE QUIET YARD', prompt: 'Rest in the quiet yard',
    line: 'A fenced yard past 1205 that nobody has broken into. A crate of water and a tin left out for the next one down the road.',
    journal: 'Found the quiet yard past 1205: a fenced place nobody has broken into.',
    reward: Object.freeze({ food: 1, water: 1 }), rewardLine: '+1 food, +1 water.',
  }),
  Object.freeze({
    id: 'view', kind: 'view', name: 'The Strip Overlook', x: 2150, y: -2640,
    title: 'THE STRIP OVERLOOK', prompt: 'Look out from the strip overlook',
    line: 'From the rise above US-72 you can see the whole strip: the checkpoint, the poles, the long road west. Two chits sit on the rail, left for whoever climbs up.',
    journal: 'Climbed the rise above US-72 and saw the whole strip. Two chits on the rail.',
    reward: Object.freeze({ chits: 2 }), rewardLine: '+2 chits.',
  }),
]);

export function discoveryById(id) {
  return DISCOVERIES.find((d) => d.id === id) || null;
}

// --------------------------------------------------- route cache + landmark --
// Boss call from F12: ONE risk-2 cache on the spawn -> 1205 walk, visible from
// the road, and one landmark the player can name out loud.
export const ROUTE_CACHE = Object.freeze({
  id: 'f15-route-cache', kind: 'container', x: 88, y: -657, risk: 2, noiseRadius: 15,
  // Label without a leading "The": the loot prompt reads "Search the <label>".
  label: 'Leaning Oak cache', visualKind: 'duffel', noLock: true, respawn: 3,
});

// Named landmark prop on the walk (built in web/landmarks.js).
export const LEANING_OAK = Object.freeze({
  id: 'oak', name: 'The Leaning Oak', x: 84, y: -661, radius: 7, height: 7.5,
  walk: 'the spawn to 1205 walk',
});

// The fixed loot places added to the planner (explicit risk honoured).
export const F15_FIXED_PLACES = Object.freeze([ROUTE_CACHE]);

// The walk line the guide and the journal use so the player can name it.
export const LANDMARK_WALK_LINE = 'Follow Turner Lindsey about 140 m to 1205. Pass The Leaning Oak on your right.';

// ------------------------------------------------------------------ state ---
export function normalizeF15State(raw) {
  const r = raw && typeof raw === 'object' ? raw : {};
  const uniq = (list) => Array.from(new Set((Array.isArray(list) ? list : []).filter((x) => typeof x === 'string' && x)));
  return { v: F15_VERSION, found: uniq(r.found), weapons: uniq(r.weapons) };
}

export function f15IsFound(state, id) {
  return !!(state && Array.isArray(state.found) && state.found.includes(id));
}

export function f15WeaponTaken(state, id) {
  return !!(state && Array.isArray(state.weapons) && state.weapons.includes(id));
}

export function markFound(state, id) {
  const s = normalizeF15State(state);
  if (!discoveryById(id) || s.found.includes(id)) return { state: s, foundNow: false };
  return { state: { ...s, found: [...s.found, id] }, foundNow: true };
}

export function markWeaponTaken(state, id) {
  const s = normalizeF15State(state);
  if (!weaponSpawnById(id) || s.weapons.includes(id)) return { state: s, takenNow: false };
  return { state: { ...s, weapons: [...s.weapons, id] }, takenNow: true };
}

// ------------------------------------------------------------------ waking --
// Minutes of daylight left until dark (NIGHT_AT) for a day progress 0..1.
export function darkInMinutes(day, day01) {
  const d = Math.max(1, Math.round(Number(day)) || 1);
  const p = Math.max(0, Math.min(1, Number(day01) || 0));
  const secondsLeft = Math.max(0, NIGHT_AT - p) * dayLengthFor(d);
  return Math.max(0, Math.round(secondsLeft / 60));
}

// "Held: the raiders left at dawn." -> "the raiders left at dawn."
export function lastNightFromLines(lines) {
  const first = Array.isArray(lines) ? String(lines[0] || '') : String(lines || '');
  const t = first.replace(/^Held:\s*/i, '').trim();
  return t || 'the night passed quietly';
}

// Waking summary: exactly three lines. Last night, today's ask, dark in X.
export function wakingSummary({ lastNight = '', todayAsk = '', darkInMin = 0 } = {}) {
  const ln = String(lastNight || 'the night passed quietly').replace(/[.\s]+$/, '');
  const ask = String(todayAsk || 'Ride, search, build.').replace(/[.\s]+$/, '');
  const mins = Math.max(0, Math.round(Number(darkInMin) || 0));
  return [
    'Last night: ' + ln + '.',
    'Today: ' + ask + '.',
    'Dark in ' + mins + ' min.',
  ];
}

// The waking card at dawn: existing dawn report lines (when any) + the three
// waking lines. Sits with the mission plate; replaces nothing on it.
export function wakingCard(day, { report = null, todayAsk = '', day01 = 0 } = {}) {
  const lines = Array.isArray(report && report.lines) ? report.lines.slice() : [];
  const lastNight = lastNightFromLines(lines);
  const darkInMin = darkInMinutes(day, day01);
  const waking = wakingSummary({ lastNight, todayAsk, darkInMin });
  return { title: 'DAY ' + (Math.round(Number(day)) || 1) + ' · DAWN REPORT', report: lines, waking, lines: lines.concat(waking), darkInMin };
}

// ------------------------------------------------------------- journal rows -
// The ten-day table as the journal shows it (same rows as UNLOCK_TABLE).
export function tenDaysJournal(day) {
  const d = Math.max(1, Math.round(Number(day)) || 1);
  return UNLOCK_TABLE.map((r) => ({
    day: r.day,
    open: r.day <= d,
    today: r.day === d,
    piece: r.piece.label,
    pieceId: r.piece.id,
    weapon: r.weapon.label,
    weaponId: r.weapon.weapon,
    sideJob: r.sideJob.label,
    sideJobId: r.sideJob.id,
    night: r.night.label,
    nightKind: r.night.kind,
    nightEvent: r.night.event,
    line: 'Day ' + r.day + ' — ' + r.piece.label + ' · ' + r.weapon.label + ' · ' + r.sideJob.label + ' · ' + r.night.label,
  }));
}

// Journal model for the F15 bits: the ten days + what was found.
export function f15JournalInfo(day, state, { landmark = true } = {}) {
  const s = normalizeF15State(state);
  const d = Math.max(1, Math.round(Number(day)) || 1);
  const found = s.found.map((id) => discoveryById(id)).filter(Boolean).map((x) => ({ id: x.id, name: x.name, journal: x.journal }));
  return {
    day: d,
    tenDays: tenDaysJournal(d),
    found,
    landmark: landmark ? { name: LEANING_OAK.name, line: 'Landmark on the walk: ' + LEANING_OAK.name + ', between 1295 and 1205 on Turner Lindsey.' } : null,
  };
}
