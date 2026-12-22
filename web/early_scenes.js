// F3 early arc scene helpers (E2–E8). Pure functions only: no DOM, no THREE,
// no audio nodes, so tests and the game share one source of truth.
//
// Skills that shaped this file:
//  - level-design: the Hallow at the clearing edge only turns when the player
//    is loud; the escort road patrol has a readable cone the player can wait out.
//  - audio-design: the radio "help" is a quiet voice under a short static burst;
//    the watcher hum is a low steady tone that stops when the watcher leaves.
import { HELP_SITE, TOWN_SITE, HUNTER_BEAT_HITS, HUNTER_HIT_LINES } from './story_state.js';

// ---------------------------------------------------------------- E2 radio
export const RADIO_TITLE = 'BAG RADIO \u00b7 STATIC';
export const RADIO_VOICE = Object.freeze({ gain: 0.05, seconds: 1.6 }); // quiet: under the static, never louder
// Day 3 second call: shown from Day 1 as a locked line so the player knows it is coming.
export const RADIO_CALLS = Object.freeze([
  Object.freeze({ id: 'help1', day: 1, title: RADIO_TITLE, line: '\u2026help\u2026', label: '\u2026help\u2026 \u2014 the broken call' }),
  Object.freeze({ id: 'help2', day: 3, title: RADIO_TITLE, line: '\u2026help\u2026', label: 'The voice again' }),
]);

// Radio log for the Radio sheet (Ruth's letter panel): every call with its
// state. `heard` = aired, `live` = on air now, `locked` = not yet.
export function radioLog(state, day = 1) {
  const s = state || {};
  const early = s.early || 'none';
  const heard1 = !!s.helpDay || (early !== 'help1' && early !== 'none' && early !== 'help2');
  const helpDay = s.helpDay || (heard1 ? 1 : 0);
  const secondDay = helpDay ? helpDay + 2 : 3;
  const late = ['help2', 'investigate', 'trap', 'hunter-coming', 'caught', 'hunter-dead', 'hunter-escaped', 'town', 'silent',
    'week', 'nathan', 'della', 'defend', 'council', 'power-out', 'power', 'home', 'early-done'].includes(early);
  const day3 = (day || 1) >= secondDay;
  const out = [];
  out.push({ id: 'help1', day: 1, title: RADIO_TITLE, line: '\u2026help\u2026',
    status: heard1 ? 'heard' : 'live', label: RADIO_CALLS[0].label });
  if (early === 'help2') {
    out.push({ id: 'help2', day: secondDay, title: RADIO_TITLE, line: '\u2026help\u2026', status: 'live', label: RADIO_CALLS[1].label });
  } else if (late) {
    out.push({ id: 'help2', day: secondDay, title: RADIO_TITLE, line: '\u2026help\u2026', status: 'heard', label: RADIO_CALLS[1].label });
  } else if (day3) {
    out.push({ id: 'help2', day: secondDay, title: RADIO_TITLE, line: '\u2026help\u2026', status: 'live', label: RADIO_CALLS[1].label });
  } else {
    out.push({ id: 'help2', day: secondDay, title: RADIO_TITLE, line: '\u2026help\u2026', status: 'locked', label: RADIO_CALLS[1].label });
  }
  return out;
}

// One line for the locked Day 3 call, or null when it is not locked.
export function radioLockedLine(state, day = 1) {
  const e = radioLog(state, day).find((x) => x.id === 'help2');
  if (!e || e.status === 'heard') return null;
  if (e.status === 'live') return 'The voice again \u2014 on air now';
  return 'Locked \u2014 the voice again, Day ' + e.day;
}

// ------------------------------------------------------- E3 clearing edge
// The Hallow stands at the clearing edge and does not turn unless the player
// is loud (fast on the board or swinging a weapon nearby).
export const EDGE_HALLOW = Object.freeze({
  dx: 15, dy: 9, turnRadius: 10, loudSpeed: 6, swingNoiseSecs: 2.5, standSecs: 6,
});
export const EDGE_STAGES = Object.freeze(['help2', 'investigate', 'trap']);
export function edgeHallowTurns({ dist = 99, speed = 0, swingAge = 99 } = {}) {
  const near = dist <= EDGE_HALLOW.turnRadius;
  const loud = Math.abs(speed) > EDGE_HALLOW.loudSpeed || swingAge < EDGE_HALLOW.swingNoiseSecs;
  return near && loud;
}
export const EDGE_SIGN = Object.freeze({
  title: 'SHEPHERDS\u2019 SIGN',
  line: 'FISH THE TOWNS',
  body: 'A hand-painted board nailed to a post: \u201cTHE SHEPHERDS \u2014 we fish the towns with power and a voice. Bait the radio and they come back for it.\u201d',
});
export const EDGE_BAIT_NOTE = Object.freeze({
  title: 'BAIT RADIO \u00b7 NOTE',
  line: 'BAIT RADIO \u2014 DO NOT MOVE IT',
  body: 'A paper note taped to the bait radio: \u201cOld set, tuned to the town frequency. A voice draws them.\u201d',
});

// ------------------------------------------------------------ E4 escort road
export const ESCORT_ROAD = Object.freeze({
  from: Object.freeze({ x: HELP_SITE.x + 130, y: HELP_SITE.y + 70 }),
  to: Object.freeze({ x: TOWN_SITE.x - 300, y: TOWN_SITE.y + 150 }),
  halfPeriod: 22, range: 14, halfAngleDeg: 22,
});
// Ping-pong pose on the road: k in [0,1] on the way out, back on the return.
export function patrolPose(sec, road = ESCORT_ROAD) {
  const span = 2 * Math.max(1, road.halfPeriod);
  const P = ((sec % span) + span) % span;
  const out = P <= road.halfPeriod;
  const k = out ? P / road.halfPeriod : 2 - P / road.halfPeriod;
  const dx = road.to.x - road.from.x, dy = road.to.y - road.from.y;
  const L = Math.hypot(dx, dy) || 1;
  const s = out ? 1 : -1;
  return { x: road.from.x + dx * k, y: road.from.y + dy * k, dirx: dx / L * s, diry: dy / L * s, out };
}
// True when the player stands inside the patrol's flashlight cone.
export function patrolSpots({ px, py, pose, range = ESCORT_ROAD.range, halfAngleDeg = ESCORT_ROAD.halfAngleDeg }) {
  if (!pose) return false;
  const dx = px - pose.x, dy = py - pose.y, d = Math.hypot(dx, dy);
  if (d > range || d < 0.001) return d <= 0.001;
  const cos = (dx * pose.dirx + dy * pose.diry) / d;
  return cos >= Math.cos(halfAngleDeg * Math.PI / 180);
}
export const HIDE_SPOT = Object.freeze({
  dx: -8, dy: -7, radius: 3.2,
  cue: 'Hide spot: stay out of his light',
});

// ------------------------------------------------------------------ E5 hunter
// The hunter speaks after each hit (3 hits). The third hit breaks him.
export const HUNTER_HITS = HUNTER_BEAT_HITS;
export { HUNTER_HIT_LINES };
export function hunterHitLine(hits) {
  const hit = Math.max(1, Math.min(HUNTER_HITS, hits | 0));
  return { hit, broke: hit >= HUNTER_HITS, line: HUNTER_HIT_LINES[hit - 1] };
}
// E5 dead-hunter step: killing or losing the hunter never skips the week beat.
export const E5_DEAD_STAGES = Object.freeze(['hunter-dead', 'hunter-escaped']);
export function e5DeadStep(state) {
  const s = state || {};
  if (!E5_DEAD_STAGES.includes(s.early)) return null;
  return s.fallbackLead ? 'note' : 'slate';
}

// ------------------------------------------------------------------ E6 watcher
// The watcher leaves at dawn: the day it was sighted is the day it watches.
export function watcherLeaves({ sightedDay = 0, day = 1, dawn = false } = {}) {
  return !!dawn || day > sightedDay;
}
export const WATCHER_HUM = Object.freeze({ hz: 55, overtoneHz: 110, gain: 0.03 });

// Nathan radio opens by condition (a state string alone never opens it).
export const NATHAN_RADIO_STAGES = Object.freeze(['week', 'nathan', 'della', 'defend', 'council', 'power-out', 'power', 'home', 'early-done']);
export function nathanRadioOpen(state, { sedanUnlocked = false } = {}) {
  const s = state || {};
  if (s.toldNathan !== 'unset' || s.nathanContact !== 'none') return false;
  return !!(sedanUnlocked || NATHAN_RADIO_STAGES.includes(s.early));
}

// ------------------------------------------------------------------ E7 town
export const COUNCIL_NAMES = Object.freeze(['May Doss', 'Curtis Hale', 'Leon Ward']);
export const TOWN_FOLK = Object.freeze([
  Object.freeze({ id: 'folk-1', name: 'Townsperson', dx: -9, dy: 7 }),
  Object.freeze({ id: 'folk-2', name: 'Townsperson', dx: 0, dy: 11 }),
  Object.freeze({ id: 'folk-3', name: 'Townsperson', dx: 9, dy: 7 }),
]);
export const TOWN_FOLK_HP = 3;
// Hollow counter + townsfolk health line for the defend beat.
export function hollowHud({ hallows = 0, folk = [] } = {}) {
  const total = folk.length || 3;
  const up = folk.filter((f) => (f.hp || 0) > 0).length;
  const hp = folk.reduce((n, f) => n + Math.max(0, f.hp || 0), 0);
  return { hallows: Math.max(0, hallows), folkUp: up, folkTotal: total, folkHp: hp,
    text: 'HALLOWS \u00d7' + Math.max(0, hallows) + ' \u00b7 TOWN ' + up + '/' + total };
}
// Generator repair is one tap with a cost: two parts and one wood.
export const REPAIR_COST = Object.freeze({ parts: 2, wood: 1 });
export function repairCost(stock = {}) {
  const have = { parts: stock.parts || 0, wood: stock.wood || 0 };
  const ok = have.parts >= REPAIR_COST.parts && have.wood >= REPAIR_COST.wood;
  return { ok, have, need: REPAIR_COST };
}
export function repairCostLabel(stock = {}) {
  const r = repairCost(stock);
  return r.ok ? 'Repair generator \u2014 2 parts, 1 wood'
    : 'Repair generator \u2014 needs 2 parts, 1 wood';
}

// ------------------------------------------------------------------ E8 yard
// First build directives in the yard: barricade first, then one light.
export const YARD_BUILD = Object.freeze([
  Object.freeze({ id: 'barricade', label: 'Barricade the front door', done: (f = {}) => !!f.barricaded }),
  Object.freeze({ id: 'light', label: 'Put a light in the yard \u2014 campfire or torch', done: (f = {}) => !!f.lit }),
]);
export function yardBuildNext(flags = {}) {
  return YARD_BUILD.find((s) => !s.done(flags)) || null;
}
// Home is "lit" when the base has a campfire piece (the base set's torch/light).
export function homeLitFromPieces(pieces = []) {
  return (pieces || []).some((p) => p && (p.hp === undefined || p.hp > 0) && (p.type === 'campfire' || p.type === 'torch' || p.type === 'light'));
}
