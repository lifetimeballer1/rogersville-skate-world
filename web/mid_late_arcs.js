// Game Bible mid/late story arcs (slice 3, 2026-12-20).
// Canon: Story Bible 09–11. Mid: Sam sneaks to Eli, hides at 1205, Shepherds
// search. Late: Tollmen on Highway 72, Vernon Pike, Waterloo prison bounty.
// Pure logic/data: no DOM, no three.js, no storage. Adapters at the bottom
// plug into story_state / game.js after the vertical-slice PR merges.
//
// Fail-forward (Bible hard rule): every major milestone stays finishable via
// notes, radios, roadside seals and bounty posters even if every town contact
// is dead or hostile, the player has 0 chits, and no unique items.

import {
  HOME_SITE, TOWN_SITE, NATHAN_SITE, DELLA_SITE, HELP_SITE, GENERATOR_SITE,
  defaultStoryState, normalizeStoryState, advanceEarlyStory,
} from './story_state.js';

export { HOME_SITE, TOWN_SITE, NATHAN_SITE, DELLA_SITE };

// Scene-frame sites. Highway 72 approaches reuse known strip / Redrock coords.
export const GLIMPSE_SITE = Object.freeze({ x: 420, y: -980 }); // outskirts, same help-signal country
// Slice 4 — Sam and the Shepherds (M1–M6). Sam stays an independent world
// figure: visible at every mid stage he is present for, never player-controlled.
export const SAM_RIDGE_SITE = GLIMPSE_SITE;
// 1205 gate: east of the house and steps, 5 m from the porch door. Never
// inside the house footprint (body 147..153, carport 147..153, steps to 154.2).
export const SAM_GATE = Object.freeze({ x: 157.5, y: -678 });
export const SAM_DOOR_SITE = Object.freeze({ x: 154.8, y: -683 }); // outside the 1205 steps
export const SAM_YARD_SITE = Object.freeze({ x: 156.5, y: -681.5 });
export const SAM_HOUSE_FOOTPRINT = Object.freeze({ x0: 147, x1: 154.2, y0: -691, y1: -679 });
export const SHEPHERD_COUNT = 3;
// Road shoulder on Turner Lindsey Road, then the walk to the 1205 gate.
export const SHEPHERD_APPROACH = Object.freeze([
  Object.freeze({ x: 157.5, y: -671.6 }),
  Object.freeze({ x: 159.2, y: -671.8 }),
  Object.freeze({ x: 161.0, y: -672.4 }),
]);
export const SHEPHERD_GATE_SLOTS = Object.freeze([
  Object.freeze({ x: 156.9, y: -677.1 }),
  Object.freeze({ x: 158.1, y: -677.5 }),
  Object.freeze({ x: 158.7, y: -679.0 }),
]);

function buildTrackPoints(from, to, n) {
  const pts = [];
  for (let i = 0; i <= n; i++) {
    const t = i / n;
    pts.push(Object.freeze({
      x: Math.round((from.x + (to.x - from.x) * t) * 10) / 10,
      y: Math.round((from.y + (to.y - from.y) * t + Math.sin(t * Math.PI) * 12) * 10) / 10,
    }));
  }
  return Object.freeze(pts);
}
// Tracks run from the ridge to the 1205 gate (M1).
export const SAM_TRACKS = buildTrackPoints(SAM_RIDGE_SITE, SAM_GATE, 24);

// M2: real placed pieces from data/game/base_pieces.json on the 1205 lot
// (origin 146,-691, 2 m grid). Fences run in the north ditch beside Turner
// Lindsey Road; torches use campfire pieces (the base set has no torch type).
export const SAM_DEFENSE_PLAN = Object.freeze({
  fencePiece: 'fence',
  torchPiece: 'campfire',
  fences: Object.freeze([
    Object.freeze({ cell: [0, 7], rot: 0 }),
    Object.freeze({ cell: [1, 7], rot: 0 }),
    Object.freeze({ cell: [2, 7], rot: 0 }),
    Object.freeze({ cell: [4, 7], rot: 0 }),
    Object.freeze({ cell: [5, 7], rot: 0 }),
    Object.freeze({ cell: [6, 7], rot: 0 }),
  ]),
  torches: Object.freeze([
    Object.freeze({ cell: [0, 6], rot: 0 }),
    Object.freeze({ cell: [7, 6], rot: 0 }),
    Object.freeze({ cell: [3, 7], rot: 0 }),
    Object.freeze({ cell: [7, 7], rot: 0 }),
  ]),
});

// M4–M6 clues, using only the existing world set: coat tag, tool marks on one
// post, bull-horn drawing in Sam's coat, Shepherd boot prints.
export const SAM_CLUES = Object.freeze({
  coatTag: 'SAMUEL THADBERRY',
  coatTagLine: 'Coat tag stitched inside Sam\u2019s coat: SAMUEL THADBERRY.',
  toolMarksLine: 'Two sets of tool marks on one post. Eli\u2019s cuts and Sam\u2019s, side by side.',
  hornDrawingLine: 'A bull-horn drawing, points down, folded in Sam\u2019s coat.',
  bootPrintsLine: 'Shepherd boot prints stop at the 1205 gate. The coat tag still says SAMUEL THADBERRY.',
});

export const SHEPHERD_SEARCH_LINE = 'Three Shepherds at the 1205 gate. They want the boy back \u2014 \u201cbest since baby.\u201d';
export const SAM_DOOR_LINE = 'Sam at the 1205 door: \u201cThey will come. Hide me, hand me over, or send me off.\u201d';
export const SHEPHERD_SEARCH_CARD = Object.freeze({
  title: 'SHEPHERDS AT THE 1205 GATE',
  line: 'They want the boy. \u201cBest since baby.\u201d',
  body: 'Three Shepherds at the 1205 gate ask for the boy they raised. Keep Sam hidden, hand him over, or send him off. The story goes on.',
  objective: 'Settle Sam at the 1205 gate',
});
export const HIGHWAY_72_WEST = Object.freeze({ x: -224, y: -1718 });
export const HIGHWAY_72_EAST = Object.freeze({ x: 2232, y: -2482 });
// F8: every story site sits outside every hazard radius (data/game/pois.json).
// Redrock Fuel edge: outside the fire (r 9) and toxin (r 7) radii at 2255,-2680.
export const TOLL_CHECKPOINT = Object.freeze({ x: 2276, y: -2690 }); // Redrock Fuel edge / US-72
export const PIKE_SITE = Object.freeze({ x: 2190, y: -2666 }); // Strip storefront edge, outside the fire (r 10) and noise (r 12) radii
export const RELAY_SITE = Object.freeze({ x: 1075, y: -1103 }); // First Light edge, outside the cold radius (r 14)
// Town Hall board edge: outside the ledger fire radius (r 8) and the footprint.
export const BOUNTY_SITE = Object.freeze({ x: 2306, y: -2589 }); // town hall board
export const LEDGER_SITE = Object.freeze({ x: 2362, y: -2532 }); // Cypress Vault edge, outside the electric radius (r 6)
// Slice 5 marker pads: clear ground outside every building footprint. The
// town hall board and vault sites sit inside footprints, so markers and Use
// pads use these nearby clear points (each within 16 m of its site).
export const BOUNTY_MARKER = Object.freeze({ x: 2306, y: -2589 });
export const LEDGER_MARKER = Object.freeze({ x: 2361, y: -2531 });
// L1: the same toll seal is painted at every Highway 72 approach.
export const TOLL_SEALS = Object.freeze([
  Object.freeze({ id: 'seal-west', site: HIGHWAY_72_WEST, label: 'Highway 72 west approach' }),
  Object.freeze({ id: 'seal-east', site: HIGHWAY_72_EAST, label: 'Highway 72 east approach' }),
  Object.freeze({ id: 'seal-strip', site: TOLL_CHECKPOINT, label: 'US-72 strip at Redrock' }),
]);
// L2: the roadblock run is a real skate action, not a dice roll.
export const RUN_SPEED_MIN = 4.5; // m/s on the board through the gap
export const TOLL_HEAT_STEP = 2; // wanted >= 4 raises the toll by this much
// L5: Ruth's death date is before Eli arrived. The Tollmen charged families
// for deliveries to the dead.
export const RUTH_DEATH = Object.freeze({ name: 'Ruth Bell', date: '3 October', beforeEli: true });
export const LEDGER_ENTRIES = Object.freeze([
  Object.freeze({ family: 'Bell', name: 'Ruth Bell', date: '3 October', charge: 6, note: 'letter to the dead' }),
  Object.freeze({ family: 'Tate', name: 'Ada Tate', date: '12 September', charge: 4, note: 'parcel to the dead' }),
  Object.freeze({ family: 'Mercer', name: 'Roy Mercer', date: '28 September', charge: 5, note: 'letter to the dead' }),
]);

export const TOLL_SEAL_CARD = Object.freeze({
  title: 'HIGHWAY 72 · TOLL SEAL',
  line: 'Same toll seal at every 72 approach.',
  body: 'The same toll seal is painted at every Highway 72 approach. No conversation is needed. The Tollmen are here.',
  objective: 'Skate Highway 72 — read the toll seals',
});
export const CHECKPOINT_CARD = Object.freeze({
  title: 'REDROCK TOLL CHECKPOINT',
  line: 'Tollmen hold the US-72 strip.',
  body: 'The Tollmen hold the road. Pick how to pass.',
});
export const PIKE_CARD = Object.freeze({
  title: 'VERNON PIKE · ROADSIDE STOP',
  line: '“I let you go. Remember?”',
  body: 'Vernon Pike remembers Eli escaped Waterloo and stayed free. He claims he released him. Contradict him, play along, or leave.',
});
export const PIKE_SIGN_CARD = Object.freeze({
  title: 'NEW TOLL SIGNS · US-72',
  line: 'THE COURIER WAS RELEASED. TOLLMEN HOLD THE HIGHWAY.',
  body: 'New toll signs on every road name the occupation and the claim. No conversation is needed to know the story.',
});
export const COUNCIL_NOTICE_CARD = Object.freeze({
  title: 'TOWN HALL BOARD · COUNCIL NOTICE',
  line: 'The council asks Eli about the seals.',
  body: 'A notice nailed to the Town Hall board asks the Waterloo courier about the toll seals. It stays up whether the council is alive, dead or gone.',
  objective: 'Read the council notice about the seals',
});
export const BOUNTY_CARD = Object.freeze({
  title: 'WATERLOO BOUNTY POSTER',
  line: 'Bull horns down. The brand on Eli\u2019s back.',
  body: 'Waterloo prison bounty posters carry the bull-horn mark. Wanted heat makes the road harder. The brand is on Eli\u2019s back and cannot be dropped.',
  objective: 'Read the Waterloo bounty posters — the brand is the mark',
});
export const LEDGER_CARD = Object.freeze({
  title: 'CYPRESS VAULT · TOLLMEN LEDGER',
  line: 'Ruth Bell died 3 October — before Eli arrived.',
  prompt: 'Ledger: Ruth Bell died 3 October, before Eli came. Families were charged for letters to the dead: Bell 6, Tate 4, Mercer 5.',
  body: 'The ledger records Ruth\u2019s death date before Eli arrived, and charges to families for deliveries to the dead.',
});
export const RESOLVE_CARD = Object.freeze({
  title: 'THE ROAD · RESOLVE',
  line: 'The ledger is out.',
  prompt: 'The ledger is out. Pike, the families, a cut, or the road. Eli picks.',
  body: 'Confront Pike, tell the families, take a cut or leave the road. The main story completes and free roam continues.',
});
export const LATE_DONE_CARD = Object.freeze({
  title: 'MAIN STORY COMPLETE · FREE ROAM',
  line: 'The road is yours.',
  body: 'The Tollmen beat is settled. Free roam and the whole sandbox continue. No ending screen locks the save.',
  objective: 'Main story complete — free roam continues',
});
export const MAIN_DONE_OBJECTIVE = LATE_DONE_CARD.objective;

// Wanted heat makes the toll road harder: a higher toll at high heat.
export function tollCostFor(wanted) {
  const w = clampInt(wanted, 0, 5);
  return TOLL_COST + (w >= 4 ? TOLL_HEAT_STEP : w >= 2 ? 1 : 0);
}

// The brand is on Eli's back. There is no item or action that removes it.
export function brandIntact() { return true; }

export function lateChoicesWantedLabel(wanted) {
  const w = clampInt(wanted, 0, 5);
  return w >= 4 ? 'Wanted heat: the road is harder.' : w >= 2 ? 'Wanted heat: patrols watch.' : '';
}

export const SAM = Object.freeze({
  name: 'Samuel Thadberry',
  age: 12,
  raisedBy: 'Shepherds',
  birthName: 'Sam',
});

export const VERNON_PIKE = Object.freeze({
  name: 'Vernon Pike',
  faction: 'tollmen',
  remembers: 'Eli escaped and stayed free',
});

export const TOLL_COST = 4; // chits; paying is optional, never required
// F6: the toll choice label shows the price (TOLL_COST chits).
export function tollChoiceLabel(chits = null, cost = TOLL_COST) {
  const pay = 'Pay the toll — ' + cost + ' chits';
  if (chits === null || chits === undefined) return pay;
  return Number(chits) >= cost ? pay : 'Run the roadblock — toll ' + cost + ' chits';
}

export const TOWN_CONTACTS = Object.freeze([
  'npc-nathan', 'npc-della', 'npc-may-doss', 'npc-curtis-hale',
  'npc-leon-ward', 'npc-red-hollis', 'npc-sam', 'npc-vernon-pike',
  'npc-hunter',
]);

export const MID_STAGES = Object.freeze([
  'none', 'glimpse', 'sneak', 'hide', 'defend', 'search',
  'kinship', 'brothers', 'secret', 'mid-done',
]);

export const LATE_STAGES = Object.freeze([
  'none', 'seals', 'checkpoints', 'council', 'pike',
  'bounty', 'resolve', 'late-done',
]);

const HIDE_CHOICES = new Set(['unset', 'hide', 'turn-in', 'send-away']);
const DEFENSE_CHOICES = new Set(['unset', 'fences', 'torches', 'both', 'none']);
const SAM_PATHS = new Set(['unset', 'heroic', 'neutral', 'villainous']);
const TOLL_PATHS = new Set(['unset', 'pay', 'run', 'ally', 'criminal', 'confront']);
const PIKE_STANCES = new Set(['unset', 'contradict', 'play-along', 'leave']);
const RESOLVE_CHOICES = new Set(['unset', 'confront', 'families', 'cut', 'leave']);
const NATHAN_REVEAL_CHOICES = new Set(['unset', 'tell', 'silent']);
export const RESOLVE_CHOICES_ALL = Object.freeze(['confront', 'families', 'cut', 'leave']);

export const MID_LINES = Object.freeze({
  glimpse: 'A boy on the ridge, same stance as Eli. Then he is gone. He looks like family.',
  sneak: 'Tracks to 1205. Somebody small slept in the ditch and kept moving toward the house.',
  hide: 'Sam is inside 1205. Twelve, Shepherd-raised, Eli\'s brother. He asks to hide.',
  defend: 'Sam wants fences and torches. A few days of crazy defenses, then they will come.',
  search: 'Shepherds at the fence line. They want the boy back — "best since baby."',
  kinship: 'Sam says the name they gave him. Eli hears Thadberry under it. Kinship is not trust.',
  brothers: 'The brothers work the yard. Sam still keeps his own counsel. Not a companion — a person.',
  secret: 'Sam sees the bull-horn brand and keeps it. First prison secret. He does not tell the Shepherds.',
  'mid-done': 'Sam stays his own. The Shepherd search is settled. Highway 72 is about to get expensive.',
});

export const LATE_LINES = Object.freeze({
  seals: 'Same toll seal painted at every Highway 72 approach. No conversation required.',
  checkpoints: 'Tollmen checkpoints on the strip. Pay, run, or pick a side.',
  council: 'A notice on the town board: the council asks Eli about the seals. If the council is gone, the notice still asks.',
  pike: 'Vernon Pike at the roadside. He claims he released Eli. Contradict, play along, or leave — the signs already told the story.',
  bounty: 'Waterloo prison bounty posters. The bull-horn brand is the mark they hunt.',
  resolve: 'Pike, the ledger, or the road. The occupation is known. Finish it your way.',
  'late-done': 'Tollmen hold the highway or they do not. Eli still finishes the ride. Main story stays open to the end.',
});

export const FAIL_FORWARD = Object.freeze({
  glimpse: Object.freeze({
    contact: 'npc-nathan',
    primary: 'Nathan on the radio: a boy matching Eli was seen west of town.',
    note: 'A torn Shepherd slate: "the courier\'s double, west ridge."',
    radio: 'Bag radio, Shepherd band: "Find the boy. He looks like the courier."',
    roadside: 'Small footprints and a chalk moon-and-tree on a fence post.',
  }),
  sneak: Object.freeze({
    contact: 'npc-curtis-hale',
    primary: 'Curtis: tracks from the ridge run toward 1205 Turner Lindsey.',
    note: 'Patrol chalk on a mailbox: small tracks, 1205.',
    radio: 'Curtis patrol net, unattended: "Kid heading for the Turner Lindsey house."',
    roadside: 'Fresh small tracks leaving the ridge ditch toward 1205.',
  }),
  hide: Object.freeze({
    contact: 'npc-sam',
    primary: 'Sam at 1205: "They will come. Hide me or send me. I found you."',
    note: 'A note under the 1205 door: "I am inside. Do not call them."',
    radio: 'A thin voice on the bag radio: "Eli. House. Please."',
    roadside: 'The 1205 door is latched from inside. A child-sized coat on the peg.',
  }),
  defend: Object.freeze({
    contact: 'npc-sam',
    primary: 'Sam: "Fences. Torches. A few days. Then they look."',
    note: 'Sam\'s scratch-map of the yard: fence posts and torch spots.',
    radio: 'Sam on a stolen handset: "Make the yard loud if they come."',
    roadside: 'Fence posts already dragged to the 1205 ditch. Torches stacked by the step.',
  }),
  search: Object.freeze({
    contact: 'npc-curtis-hale',
    primary: 'Curtis: Shepherds on the Turner Lindsey road, asking for a boy.',
    note: 'Shepherd mark burned into the 1205 gate post.',
    radio: 'Shepherd search channel: "House with the new fences. Take the boy."',
    roadside: 'Shepherd boot prints circling 1205. Torches still smoking.',
  }),
  kinship: Object.freeze({
    contact: 'npc-sam',
    primary: 'Sam: "They said my brother died. You have his face."',
    note: 'Sam\'s birth-name stitched inside the coat: SAMUEL THADBERRY.',
    radio: 'Shepherd handler: "The Thadberry boy is at the courier\'s house."',
    roadside: 'Shepherd boot prints at the 1205 gate. The coat tag says SAMUEL THADBERRY. Kinship without a speech.',
  }),
  brothers: Object.freeze({
    contact: 'npc-sam',
    primary: 'Sam works the fence line beside Eli. He is not a follower.',
    note: 'Two sets of tool marks on the same post. Brothers, working.',
    radio: 'Sam, short: "Yard holds. I stay my own."',
    roadside: 'The yard is finished. Sam\'s bedroll is in the far room, not Eli\'s.',
  }),
  secret: Object.freeze({
    contact: 'npc-sam',
    primary: 'Sam sees the brand. "Prison. I will not tell them."',
    note: 'A drawing of bull horns, points down, folded in Sam\'s coat. He kept it.',
    radio: 'Sam, barely: "I saw your back. Secret stays."',
    roadside: 'Sam looked, nodded once, and said nothing to the empty road.',
  }),
  seals: Object.freeze({
    contact: 'npc-leon-ward',
    primary: 'Leon: "Same seal at Redrock and both 72 approaches. Tollmen."',
    note: 'A torn waybill stamped with the toll seal.',
    radio: 'Open channel: "Pay at the seal or turn around."',
    roadside: 'The same toll seal painted at every Highway 72 approach.',
  }),
  checkpoints: Object.freeze({
    contact: 'npc-della',
    primary: 'Della: "They set a table at Redrock. Pay or skate the ditch."',
    note: 'Chalkboard at the Last Stop, even if Della is gone: TOLL AT REDROCK.',
    radio: 'Checkpoint loudhailer: "Stop. Seal. Pay."',
    roadside: 'A Tollmen table and a painted seal on the US-72 asphalt.',
  }),
  council: Object.freeze({
    contact: 'npc-may-doss',
    primary: 'May Doss: "Council asks you, Eli. What do we do about the seals?"',
    note: 'Town board notice: COUNCIL ASKS THE WATERLOO COURIER ABOUT THE TOLLS.',
    radio: 'Town net, looping: "If the courier hears this, the council wants a word."',
    roadside: 'The notice is nailed to the hall door. Nobody has to be alive to read it.',
  }),
  pike: Object.freeze({
    contact: 'npc-vernon-pike',
    primary: 'Pike, public: "I released him." Eli can contradict, play along, or leave.',
    note: 'Pike\'s printed claim posted at the Strip: THE COURIER WAS RELEASED.',
    radio: 'Pike on the toll channel, same lie, same fear.',
    roadside: 'New toll signs on every road. Occupation without a required conversation.',
  }),
  bounty: Object.freeze({
    contact: 'npc-red-hollis',
    primary: 'Red: "Waterloo prison bounty. They hunt the bull-horn brand."',
    note: 'Bounty poster: bull horns down, points matching Eli\'s back.',
    radio: 'Tollmen hunter net: "Brand on the back. Bring him in."',
    roadside: 'Posters on the 72 posts. The brand is the bounty.',
  }),
  resolve: Object.freeze({
    contact: 'npc-nathan',
    primary: 'Nathan: "However you finish Pike, the town still needs the truth of the seals."',
    note: 'Tollmen ledger in the Vault: Ruth\'s date, dead-letter charges, Eli\'s escape.',
    radio: 'Any working set: the occupation is already public.',
    roadside: 'Skate the sealed road one more time. The story does not need a living witness.',
  }),
});

function clampInt(v, min, max) {
  const n = Math.round(Number(v));
  return Number.isFinite(n) ? Math.max(min, Math.min(max, n)) : 0;
}

function pickEnum(v, set, fallback) {
  return set.has(v) ? v : fallback;
}

function asList(v) {
  if (Array.isArray(v)) return v.map(String);
  if (v && typeof v === 'object') return Object.keys(v).filter((k) => v[k]);
  return [];
}

function contactStatus(ctx, id) {
  const dead = new Set(asList(ctx.deadContacts).concat(asList(ctx.dead)));
  const hostile = new Set(asList(ctx.hostileContacts).concat(asList(ctx.hostile)));
  if (dead.has(id) || dead.has(id.replace(/^npc-/, ''))) return 'dead';
  if (hostile.has(id) || hostile.has(id.replace(/^npc-/, ''))) return 'hostile';
  const map = ctx.contacts && typeof ctx.contacts === 'object' ? ctx.contacts : null;
  if (map) {
    const raw = map[id] || map[id.replace(/^npc-/, '')];
    if (raw === 'dead' || raw === 'hostile' || raw === 'alive') return raw;
  }
  return 'alive';
}

function contactUsable(ctx, id) {
  return contactStatus(ctx, id) === 'alive';
}

function near(ctx, site, r) {
  return Number.isFinite(ctx.x) && Number.isFinite(ctx.y)
    && Math.hypot(ctx.x - site.x, ctx.y - site.y) <= r;
}

function nearAny(ctx, sites, r) {
  return sites.some((s) => near(ctx, s, r));
}

function dayOf(ctx) {
  return Math.max(1, Math.round(Number(ctx.day)) || 1);
}

function chitsOf(ctx) {
  const n = Math.round(Number(ctx.chits ?? ctx.money ?? 0));
  return Number.isFinite(n) ? Math.max(0, n) : 0;
}

export function defaultMidLateState() {
  return {
    v: 1,
    mid: 'none',
    late: 'none',
    samTrust: 0,
    samPath: 'unset',
    hideChoice: 'unset',
    defenseChoice: 'unset',
    shepherdEscalation: 0,
    kinshipKnown: false,
    prisonSecret: false,
    hideDay: 0,
    searchDay: 0,
    tollPath: 'unset',
    pikeStance: 'unset',
    resolveChoice: 'unset',
    tollPaid: false,
    brandSeen: false,
    ledgerFound: false,
    ledgerRead: false,
    nathanChoice: 'unset',
    toldNathanRuth: false,
    sealsSeen: false,
    samAlive: true,
    mainDone: false,
    fallbacks: [],
  };
}

export function normalizeMidLateState(raw) {
  const d = defaultMidLateState();
  const src = raw && typeof raw === 'object' ? raw : {};
  const fallbacks = Array.isArray(src.fallbacks)
    ? src.fallbacks.map(String).slice(0, 32)
    : [];
  return {
    v: 1,
    mid: MID_STAGES.includes(src.mid) ? src.mid : d.mid,
    late: LATE_STAGES.includes(src.late) ? src.late : d.late,
    samTrust: clampInt(src.samTrust, -10, 10),
    samPath: pickEnum(src.samPath, SAM_PATHS, d.samPath),
    hideChoice: pickEnum(src.hideChoice, HIDE_CHOICES, d.hideChoice),
    defenseChoice: pickEnum(src.defenseChoice, DEFENSE_CHOICES, d.defenseChoice),
    shepherdEscalation: clampInt(src.shepherdEscalation, 0, 5),
    kinshipKnown: !!src.kinshipKnown,
    prisonSecret: !!src.prisonSecret,
    hideDay: clampInt(src.hideDay, 0, 999),
    searchDay: clampInt(src.searchDay, 0, 999),
    tollPath: pickEnum(src.tollPath, TOLL_PATHS, d.tollPath),
    pikeStance: pickEnum(src.pikeStance, PIKE_STANCES, d.pikeStance),
    resolveChoice: pickEnum(src.resolveChoice, RESOLVE_CHOICES, d.resolveChoice),
    tollPaid: !!src.tollPaid,
    brandSeen: !!src.brandSeen,
    ledgerFound: !!src.ledgerFound,
    ledgerRead: !!src.ledgerRead,
    nathanChoice: pickEnum(src.nathanChoice, NATHAN_REVEAL_CHOICES, d.nathanChoice),
    toldNathanRuth: !!src.toldNathanRuth,
    sealsSeen: !!src.sealsSeen,
    samAlive: src.samAlive !== false,
    mainDone: !!src.mainDone,
    fallbacks,
  };
}

function rememberFallback(state, key) {
  if (state.fallbacks.includes(key)) return state;
  return { ...state, fallbacks: state.fallbacks.concat(key).slice(-32) };
}

function bumpTrust(state, delta) {
  return { ...state, samTrust: clampInt(state.samTrust + delta, -10, 10) };
}

function goMid(state, mid, extra = {}) {
  return { state: { ...state, mid, ...extra }, event: mid, line: MID_LINES[mid] || null };
}

function goLate(state, late, extra = {}) {
  return { state: { ...state, late, ...extra }, event: late, line: LATE_LINES[late] || null };
}

function pathFromChoices(state) {
  if (state.hideChoice === 'turn-in' || state.tollPath === 'ally' || state.tollPath === 'criminal') {
    return 'villainous';
  }
  if (state.hideChoice === 'hide' && (state.defenseChoice === 'both' || state.defenseChoice === 'fences')
    && (state.tollPath === 'confront' || state.tollPath === 'run')) {
    return 'heroic';
  }
  if (state.hideChoice !== 'unset' || state.tollPath !== 'unset') return 'neutral';
  return state.samPath;
}

// Always returns a lead. Prefers a living contact, then note, radio, roadside.
export function failForwardLead(state, ctx = {}) {
  const s = normalizeMidLateState(state);
  const key = s.mid !== 'mid-done' && s.mid !== 'none'
    ? s.mid
    : (s.late !== 'none' && s.late !== 'late-done' ? s.late : (s.mid === 'none' ? 'glimpse' : 'resolve'));
  const pack = FAIL_FORWARD[key] || FAIL_FORWARD.resolve;
  const usable = pack.contact && contactUsable(ctx, pack.contact);
  if (usable) {
    return {
      milestone: key,
      via: 'contact',
      contact: pack.contact,
      text: pack.primary,
      fallback: false,
    };
  }
  const via = ctx.prefer === 'radio' ? 'radio'
    : ctx.prefer === 'note' ? 'note'
      : 'roadside';
  return {
    milestone: key,
    via,
    contact: pack.contact,
    text: pack[via] || pack.roadside,
    fallback: true,
    note: pack.note,
    radio: pack.radio,
    roadside: pack.roadside,
  };
}

export function midLateObjective(state, ctx = {}) {
  const s = normalizeMidLateState(state);
  if (s.mainDone || s.late === 'late-done') return MAIN_DONE_OBJECTIVE;
  if (!ctx.earlyDone && s.mid === 'none') return null;
  if (s.mid === 'none') return 'Watch the ridge — someone small is keeping Eli\'s pace';
  if (s.mid !== 'mid-done') {
    const lead = failForwardLead(s, ctx);
    const table = {
      glimpse: 'Find the boy who looks like Eli',
      sneak: 'Follow the small tracks toward 1205',
      hide: 'Decide how Sam hides at 1205',
      defend: 'Hold 1205 a few days — fences, torches, or neither',
      search: 'Shepherds searching 1205 — settle the boy',
      kinship: 'Learn who Sam is — talk, note, or radio',
      brothers: 'Work the yard. Sam stays his own person',
      secret: 'The brand. Sam can keep the prison secret',
    };
    return (table[s.mid] || lead.text) + (lead.fallback ? ' · lead holds' : '');
  }
  if (s.late === 'none' || s.late === 'seals') return 'Skate Highway 72 — read the toll seals';
  if (s.late === 'checkpoints') return 'Toll checkpoint at Redrock — pay ' + TOLL_COST + ' chits, run, or choose a side';
  if (s.late === 'council') return 'Read the council notice about the seals';
  if (s.late === 'pike') return 'Vernon Pike at the Strip — contradict, play along, or leave';
  if (s.late === 'bounty') return 'Read the Waterloo bounty posters — the brand is the mark';
  if (s.late === 'resolve') {
    if (!s.ledgerFound) return 'Read the Tollmen ledger at Cypress Vault';
    if (s.nathanChoice === 'unset') return 'Tell Nathan about Ruth, or say nothing';
    return 'Finish: confront Pike, tell families, take a cut, or leave';
  }
  return failForwardLead(s, ctx).text;
}

// Slice 4: Sam outcome, world staging and cards. Derived from saved state so
// old saves keep working with no new field.
export function samOutcome(state) {
  const s = normalizeMidLateState(state);
  if (!s.samAlive) return 'dead';
  if (s.hideChoice === 'turn-in') return 'handed-in';
  if (s.hideChoice === 'send-away') return 'sent-away';
  if (s.hideChoice === 'hide') return 'hidden';
  return 'unset';
}

// Where Sam is in the world for the current state. Sam is visible and
// independent: ridge at glimpse, door at hide, yard while he stays at 1205.
// Handed-in, sent-away and dead Sam are gone; clues stay in the yard.
export function samPresence(state) {
  const s = normalizeMidLateState(state);
  if (s.mid === 'none') return { visible: false, where: 'none', clip: 'Idle' };
  if (s.mid === 'glimpse') return { visible: true, where: 'ridge', clip: 'Walk' };
  if (s.mid === 'sneak') return { visible: false, where: 'tracks', clip: 'Walk' };
  const outcome = samOutcome(s);
  if (outcome === 'dead') return { visible: false, where: 'boot-prints', clip: 'Idle' };
  if (outcome === 'handed-in') return { visible: false, where: 'handed-in', clip: 'Idle' };
  if (outcome === 'sent-away') return { visible: false, where: 'sent-away', clip: 'Idle' };
  if (s.mid === 'hide') return { visible: true, where: 'door', clip: 'TalkGesture' };
  if (s.mid === 'search') {
    return outcome === 'hidden'
      ? { visible: true, where: 'yard', clip: 'ListenNod' }
      : { visible: false, where: 'none', clip: 'Idle' };
  }
  if (s.mid === 'mid-done') return { visible: outcome === 'hidden', where: 'yard', clip: 'PatrolLookout' };
  return { visible: true, where: 'yard', clip: s.mid === 'brothers' ? 'Walk' : 'TalkGesture' };
}

// Shepherd search world event: three Shepherd rigs at the 1205 gate.
export function shepherdSearch(state) {
  const s = normalizeMidLateState(state);
  const active = s.mid === 'search';
  return {
    active,
    gate: SAM_GATE,
    count: SHEPHERD_COUNT,
    slots: SHEPHERD_GATE_SLOTS,
    approach: SHEPHERD_APPROACH,
    line: SHEPHERD_SEARCH_LINE,
  };
}

// One dialogue card per Sam beat. Every choice maps to an existing action in
// applyMidLateChoice / advanceMidLateStory. No player control of Sam.
export function midChoiceCard(state) {
  const s = normalizeMidLateState(state);
  const outcome = samOutcome(s);
  if (s.mid === 'hide' && outcome === 'dead') {
    return {
      id: 'hide-dead',
      name: '1205 doorstep — boot prints',
      prompt: 'Shepherd boot prints stop at the 1205 gate. A coat tag lies on the step: SAMUEL THADBERRY. Sam is gone.',
      choices: [{ id: 'see-evidence', label: 'Read the boot prints and coat tag' }],
    };
  }
  if (s.mid === 'hide') {
    return {
      id: 'hide',
      name: 'Sam — 1205 doorstep',
      prompt: 'Sam, twelve, stands at the 1205 door. He asks to hide. \u201cThey will come. Hide me, hand me over, or send me off. I found you.\u201d',
      choices: [
        { id: 'hide', label: 'Hide Sam inside 1205' },
        { id: 'turn-in', label: 'Hand Sam to the Shepherds' },
        { id: 'send-away', label: 'Send Sam away' },
      ],
    };
  }
  if (s.mid === 'defend' && outcome === 'hidden') {
    return {
      id: 'defend',
      name: 'Sam — 1205 yard',
      prompt: 'Sam: \u201cFences in the ditch. Torches by the yard. A few days of crazy defenses, then they look.\u201d',
      choices: [
        { id: 'fences', label: 'Place fence pieces in the 1205 ditch' },
        { id: 'torches', label: 'Place torch pieces by the yard' },
        { id: 'skip-defense', label: 'Skip the defenses' },
      ],
    };
  }
  if (s.mid === 'search') {
    const choices = [];
    if (outcome === 'dead') {
      choices.push({ id: 'see-evidence', label: 'Show the boot prints and the coat tag' });
    } else {
      if (outcome !== 'handed-in') {
        choices.push({ id: 'defend-sam', label: 'Stand at the gate — keep Sam hidden' });
        choices.push({ id: 'send-sam-away', label: 'Send Sam away with them watching' });
      }
      choices.push({ id: 'hand-over', label: outcome === 'handed-in' ? 'Close the gate on the Shepherds' : 'Hand Sam over at the gate' });
    }
    return {
      id: 'search',
      name: 'Shepherds at the 1205 gate',
      prompt: outcome === 'dead'
        ? 'Three Shepherds at the gate. Shepherd boot prints stop at the 1205 ditch. A coat tag reads SAMUEL THADBERRY. Sam is gone.'
        : 'Three Shepherds at the gate. \u201cWe raised that boy. Best since baby. Give him back.\u201d',
      choices,
    };
  }
  if (s.mid === 'kinship' && outcome === 'hidden') {
    return {
      id: 'kinship',
      name: 'Sam — the yard',
      prompt: 'Sam: \u201cThey said my brother died. You have his face.\u201d Kinship is not trust.',
      choices: [
        { id: 'talk-sam', label: 'Ask Sam for the name they gave him' },
        { id: 'read-note', label: 'Read the coat tag' },
      ],
    };
  }
  if (s.mid === 'brothers' && outcome === 'hidden') {
    return {
      id: 'brothers',
      name: 'Sam — the fence line',
      prompt: 'Sam works the fence line beside Eli. Two sets of tool marks on one post. He stays his own person.',
      choices: [{ id: 'work-together', label: 'Work the yard with Sam' }],
    };
  }
  if (s.mid === 'secret') {
    const fallback = outcome === 'dead' || outcome === 'handed-in' || outcome === 'sent-away';
    return {
      id: 'secret',
      name: fallback ? 'Sam\u2019s coat — the drawing' : 'Sam — the brand',
      prompt: fallback
        ? 'A bull-horn drawing, points down, is still folded in Sam\u2019s coat. The secret stays.'
        : 'Sam sees the bull-horn brand on Eli\u2019s back. \u201cPrison. I will not tell them.\u201d',
      choices: [{ id: 'sam-keeps-secret', label: fallback ? 'Keep the drawing' : 'Sam keeps the prison secret' }],
    };
  }
  return null;
}

// L5: only Eli can tell Nathan, and only when Nathan is alive and the letter
// was taken. No automatic text reveals Ruth to Nathan; only Eli's choice can.
export function canTellNathan(state, ctx = {}) {
  const letterTaken = !!(ctx.letterTaken || ctx.letterHanded);
  if (!letterTaken) return false;
  return contactUsable(ctx, 'npc-nathan');
}

// One card per late beat. Every choice maps to an action in
// applyMidLateChoice / advanceMidLateStory. No player control is taken.
export function lateChoiceCard(state, ctx = {}) {
  const s = normalizeMidLateState(state);
  if (s.mainDone || s.late === 'late-done') return null;
  const wanted = clampInt(ctx.wanted, 0, 5);
  if (s.late === 'none' || s.late === 'seals') return null; // seal auto-opens, no talk
  if (s.late === 'checkpoints') {
    const cost = tollCostFor(wanted);
    const heat = lateChoicesWantedLabel(wanted);
    return {
      id: 'checkpoints',
      name: CHECKPOINT_CARD.title,
      prompt: CHECKPOINT_CARD.body + (heat ? ' ' + heat : ''),
      line: CHECKPOINT_CARD.line,
      choices: [
        { id: 'pay', label: 'Pay the toll (' + cost + ' chits)' },
        { id: 'run', label: 'Run the roadblock on the skate' },
        { id: 'ally', label: 'Ally with the Tollmen' },
        { id: 'criminal', label: 'Go criminal \u2014 fight the Tollmen' },
      ],
    };
  }
  if (s.late === 'council') {
    return {
      id: 'council',
      name: COUNCIL_NOTICE_CARD.title,
      prompt: COUNCIL_NOTICE_CARD.body,
      line: COUNCIL_NOTICE_CARD.line,
      choices: [{ id: 'read-notice', label: 'Read the council notice' }],
    };
  }
  if (s.late === 'pike') {
    const alive = contactUsable(ctx, 'npc-vernon-pike');
    if (alive) {
      return {
        id: 'pike',
        name: PIKE_CARD.title,
        prompt: PIKE_CARD.body,
        line: PIKE_CARD.line,
        choices: [
          { id: 'contradict', label: 'Contradict him: \u201cYou never let me go.\u201d' },
          { id: 'play-along', label: 'Play along: \u201cYou let me go.\u201d' },
          { id: 'leave', label: 'Leave \u2014 the signs told the story' },
        ],
      };
    }
    return {
      id: 'pike-signs',
      name: PIKE_SIGN_CARD.title,
      prompt: PIKE_SIGN_CARD.body,
      line: PIKE_SIGN_CARD.line,
      choices: [{ id: 'pike-leave', label: 'Read the toll signs and move on' }],
    };
  }
  if (s.late === 'bounty') {
    return {
      id: 'bounty',
      name: BOUNTY_CARD.title,
      prompt: BOUNTY_CARD.body,
      line: BOUNTY_CARD.line,
      choices: [{ id: 'read-bounty', label: 'Read the bounty poster' }],
    };
  }
  if (s.late === 'resolve') {
    if (!s.ledgerFound) {
      return {
        id: 'ledger-open',
        name: LEDGER_CARD.title,
        prompt: LEDGER_CARD.prompt,
        line: LEDGER_CARD.line,
        choices: [{ id: 'read-ledger', label: 'Read the Tollmen ledger' }],
      };
    }
    if (s.nathanChoice === 'unset') {
      const canTell = canTellNathan(s, ctx);
      const nathanAlive = contactUsable(ctx, 'npc-nathan');
      const note = canTell ? '' : (nathanAlive ? ' The letter never reached Nathan.' : ' Nathan is gone.');
      const choices = canTell
        ? [{ id: 'tell-nathan', label: 'Tell Nathan about Ruth' }, { id: 'keep-silent', label: 'Say nothing' }]
        : [{ id: 'keep-silent', label: 'Say nothing' }];
      return {
        id: 'ledger',
        name: LEDGER_CARD.title,
        prompt: LEDGER_CARD.prompt + note,
        line: LEDGER_CARD.line,
        choices,
      };
    }
    return {
      id: 'resolve',
      name: RESOLVE_CARD.title,
      prompt: RESOLVE_CARD.prompt,
      line: RESOLVE_CARD.line,
      choices: [
        { id: 'confront', label: 'Confront Pike' },
        { id: 'families', label: 'Tell the families' },
        { id: 'cut', label: 'Take a cut' },
        { id: 'leave', label: 'Leave the road' },
      ],
    };
  }
  return null;
}

export function midLateTarget(state) {
  const s = normalizeMidLateState(state);
  if (s.mid === 'glimpse' || s.mid === 'none') return GLIMPSE_SITE;
  if (s.mid === 'sneak' || s.mid === 'hide' || s.mid === 'defend'
    || s.mid === 'search' || s.mid === 'kinship' || s.mid === 'brothers'
    || s.mid === 'secret') return HOME_SITE;
  if (s.late === 'seals' || s.late === 'none') return HIGHWAY_72_EAST;
  if (s.late === 'checkpoints') return TOLL_CHECKPOINT;
  if (s.late === 'council' || s.late === 'bounty') return BOUNTY_SITE;
  if (s.late === 'resolve') return s.ledgerFound ? PIKE_SITE : LEDGER_SITE;
  if (s.late === 'pike') return PIKE_SITE;
  return null;
}

function observeFallback(state, ctx, milestone) {
  const lead = failForwardLead({ ...state, mid: state.mid, late: state.late }, ctx);
  if (!lead.fallback) return state;
  return rememberFallback(state, milestone + ':' + lead.via);
}

// Observational + action advance. Never requires a living NPC.
export function advanceMidLateStory(state, ctx = {}) {
  let s = normalizeMidLateState(state);
  const day = dayOf(ctx);
  const action = ctx.action || null;
  const earlyDone = !!ctx.earlyDone || ctx.early === 'early-done';
  // Slice 4: a dead Sam stays dead through every later beat.
  if (ctx.samDead) s = { ...s, samAlive: false };

  if (s.mainDone) return { state: s, event: null, line: null };

  // --- mid ---
  if (s.mid === 'none' && earlyDone) {
    s = observeFallback(s, ctx, 'glimpse');
    return goMid(s, 'glimpse');
  }

  if (s.mid === 'glimpse' && (near(ctx, GLIMPSE_SITE, 22) || action === 'see-sam'
    || action === 'hear-radio' || action === 'read-note' || action === 'see-evidence')) {
    s = observeFallback(s, ctx, 'glimpse');
    return goMid(s, 'sneak');
  }

  if (s.mid === 'sneak' && (near(ctx, HOME_SITE, 18) || action === 'follow-tracks'
    || action === 'see-evidence' || action === 'read-note')) {
    s = observeFallback(s, ctx, 'sneak');
    return goMid(s, 'hide', { hideDay: day, samAlive: ctx.samAlive !== false && s.samAlive });
  }

  if (s.mid === 'hide') {
    const atHome = near(ctx, HOME_SITE, 16) || ctx.anywhere;
    if (action === 'hide-sam' && atHome) {
      s = bumpTrust(s, 2);
      s = observeFallback(s, ctx, 'hide');
      return goMid(s, 'defend', { hideChoice: 'hide', hideDay: s.hideDay || day, samPath: 'heroic' });
    }
    if (action === 'turn-in-sam' && atHome) {
      s = bumpTrust(s, -4);
      return goMid(s, 'search', {
        hideChoice: 'turn-in', hideDay: s.hideDay || day, samPath: 'villainous',
        shepherdEscalation: Math.max(s.shepherdEscalation, 2),
      });
    }
    if (action === 'send-sam-away' && atHome) {
      s = bumpTrust(s, -1);
      return goMid(s, 'defend', {
        hideChoice: 'send-away', hideDay: s.hideDay || day, samPath: 'neutral',
        defenseChoice: 'none',
      });
    }
    // Slice 4: dead-Sam path. The search still comes and still resolves.
    if ((action === 'sam-dies' || action === 'sam-killed') && atHome) {
      s = { ...s, samAlive: false };
      return goMid(s, 'search', {
        hideDay: s.hideDay || day, searchDay: day,
        shepherdEscalation: Math.max(s.shepherdEscalation, 3),
      });
    }
    // Fail-forward: waiting at 1205 still starts the hide beat; default is hide.
    if ((action === 'read-note' || action === 'hear-radio' || action === 'see-evidence'
      || action === 'wait-home') && atHome) {
      s = bumpTrust(s, s.samAlive ? 1 : 0);
      s = observeFallback(s, ctx, 'hide');
      const pick = s.samAlive ? (s.hideChoice === 'unset' ? 'hide' : s.hideChoice) : s.hideChoice;
      return goMid(s, 'defend', { hideChoice: pick, hideDay: s.hideDay || day });
    }
  }

  if (s.mid === 'defend') {
    const atHome = near(ctx, HOME_SITE, 16) || ctx.anywhere;
    if (atHome && (action === 'build-fence' || action === 'light-torch' || action === 'skip-defense'
      || action === 'see-evidence')) {
      let defense = s.defenseChoice;
      if (action === 'build-fence') defense = defense === 'torches' ? 'both' : 'fences';
      if (action === 'light-torch') defense = defense === 'fences' ? 'both' : 'torches';
      if (action === 'skip-defense' || action === 'see-evidence') defense = defense === 'unset' ? 'none' : defense;
      s = { ...s, defenseChoice: defense };
      if (defense === 'both' || defense === 'fences' || defense === 'torches') s = bumpTrust(s, 1);
    }
    // Slice 4: Sam can die while the yard is being prepared.
    if (atHome && (action === 'sam-dies' || action === 'sam-killed')) {
      s = observeFallback(s, ctx, 'defend');
      return goMid({ ...s, samAlive: false }, 'search', {
        searchDay: day,
        shepherdEscalation: Math.max(s.shepherdEscalation, 4),
        defenseChoice: s.defenseChoice === 'unset' ? 'none' : s.defenseChoice,
      });
    }
    const ready = day >= (s.hideDay || day) + 2 || action === 'shepherds-arrive' || ctx.forceSearch;
    if (ready) {
      const esc = s.defenseChoice === 'both' ? 3 : s.defenseChoice === 'none' ? 4 : 3;
      s = observeFallback(s, ctx, 'defend');
      return goMid(s, 'search', {
        searchDay: day,
        shepherdEscalation: Math.max(s.shepherdEscalation, esc),
        defenseChoice: s.defenseChoice === 'unset' ? 'none' : s.defenseChoice,
      });
    }
    if (action === 'build-fence' || action === 'light-torch' || action === 'skip-defense') {
      return { state: s, event: 'defend-progress', line: MID_LINES.defend };
    }
  }

  if (s.mid === 'search') {
    const atHome = near(ctx, HOME_SITE, 18) || near(ctx, SAM_GATE, 18) || ctx.anywhere;
    if (atHome && (action === 'face-shepherds' || action === 'hear-radio' || action === 'read-note'
      || action === 'see-evidence' || action === 'defend-sam' || action === 'hand-sam-over'
      || action === 'send-sam-away')) {
      let trust = 0;
      let path = s.samPath;
      let hideChoice = s.hideChoice;
      if (action === 'defend-sam' || action === 'face-shepherds') { trust = 2; path = path === 'villainous' ? path : 'heroic'; }
      // Slice 4: hand over or send away at the search. Consequences stand.
      if (action === 'hand-sam-over') { trust = -3; path = 'villainous'; hideChoice = 'turn-in'; }
      if (action === 'send-sam-away') { trust = -1; hideChoice = 'send-away'; if (path !== 'villainous') path = 'neutral'; }
      s = bumpTrust(s, trust);
      s = observeFallback(s, ctx, 'search');
      return goMid({ ...s, hideChoice }, 'kinship', {
        samPath: path === 'unset' ? 'neutral' : path,
        shepherdEscalation: Math.min(5, s.shepherdEscalation + 1),
      });
    }
  }

  if (s.mid === 'kinship') {
    const atHome = near(ctx, HOME_SITE, 16) || ctx.anywhere;
    if (atHome && (action === 'talk-sam' || action === 'read-note' || action === 'hear-radio'
      || action === 'see-evidence' || action === 'learn-kinship')) {
      s = bumpTrust(s, contactUsable(ctx, 'npc-sam') && s.samAlive ? 2 : 1);
      s = observeFallback(s, ctx, 'kinship');
      return goMid(s, 'brothers', { kinshipKnown: true });
    }
  }

  if (s.mid === 'brothers') {
    const atHome = near(ctx, HOME_SITE, 16) || ctx.anywhere;
    if (atHome && (action === 'work-together' || action === 'read-note' || action === 'see-evidence'
      || action === 'hear-radio')) {
      s = bumpTrust(s, 1);
      s = observeFallback(s, ctx, 'brothers');
      return goMid(s, 'secret');
    }
  }

  if (s.mid === 'secret') {
    const atHome = near(ctx, HOME_SITE, 16) || ctx.anywhere;
    if (atHome && (action === 'show-brand' || action === 'read-note' || action === 'see-evidence'
      || action === 'hear-radio' || action === 'sam-keeps-secret')) {
      s = bumpTrust(s, 2);
      s = observeFallback(s, ctx, 'secret');
      return goMid(s, 'mid-done', { prisonSecret: true, brandSeen: true, samPath: pathFromChoices(s) });
    }
  }

  // --- late (starts after mid-done; seals may be seen early) ---
  if ((s.mid === 'mid-done' || earlyDone) && s.late === 'none'
    && (nearAny(ctx, [HIGHWAY_72_EAST, HIGHWAY_72_WEST, TOLL_CHECKPOINT], 28)
      || action === 'see-seal' || action === 'see-evidence')) {
    s = observeFallback(s, ctx, 'seals');
    return goLate(s, 'seals', { sealsSeen: true });
  }

  if (s.mid === 'mid-done' && s.late === 'none') {
    // Auto-offer the seal lead once mid is done, even off-road.
    return goLate(s, 'seals');
  }

  if (s.late === 'seals' && (nearAny(ctx, [HIGHWAY_72_EAST, HIGHWAY_72_WEST, TOLL_CHECKPOINT], 28)
    || action === 'see-seal' || action === 'see-evidence' || action === 'read-note'
    || action === 'hear-radio')) {
    s = observeFallback(s, ctx, 'seals');
    return goLate(s, 'checkpoints', { sealsSeen: true });
  }

  if (s.late === 'checkpoints') {
    // F8: a real choice needs the player at the checkpoint or a 72 approach. No ctx.anywhere.
    const at = near(ctx, TOLL_CHECKPOINT, 22) || nearAny(ctx, [HIGHWAY_72_EAST, HIGHWAY_72_WEST], 28);
    const tollCost = tollCostFor(ctx.wanted);
    if (at && action === 'pay-toll') {
      if (chitsOf(ctx) < tollCost) {
        return {
          state: s,
          event: null,
          line: 'No chits for the toll. Run the roadblock, or leave — the story does not need the payment.',
          ok: false,
          reason: 'no-chits',
          message: 'No chits. Run the checkpoint or leave.',
          cost: tollCost,
        };
      }
      s = observeFallback(s, ctx, 'checkpoints');
      return goLate(s, 'council', { tollPath: 'pay', tollPaid: true });
    }
    if (at && action === 'run-roadblock') {
      // L2: running the roadblock is a real skate action, not a dice roll.
      // The game passes runGate; unit walkers drive the pure action directly.
      if (ctx.runGate && !(ctx.onSkate && (Number(ctx.speed) || 0) >= RUN_SPEED_MIN)) {
        return {
          state: s,
          event: null,
          line: 'Get on the skate and hit the gap at speed.',
          ok: false,
          reason: 'not-skating',
          message: 'Get on the skate and hit the gap at speed.',
        };
      }
      s = observeFallback(s, ctx, 'checkpoints');
      return goLate(s, 'council', { tollPath: s.tollPath === 'unset' ? 'run' : s.tollPath });
    }
    if (at && (action === 'see-evidence' || action === 'hear-radio' || action === 'read-note')) {
      s = observeFallback(s, ctx, 'checkpoints');
      return goLate(s, 'council', { tollPath: s.tollPath === 'unset' ? 'run' : s.tollPath });
    }
    if (at && action === 'ally-tollmen') {
      return goLate(s, 'council', { tollPath: 'ally', samPath: 'villainous' });
    }
    if (at && action === 'criminal-path') {
      return goLate(s, 'council', { tollPath: 'criminal', samPath: 'villainous' });
    }
  }

  if (s.late === 'council' && (near(ctx, TOWN_SITE, 20) || near(ctx, BOUNTY_SITE, 16)
    || action === 'read-notice' || action === 'read-note' || action === 'hear-radio'
    || action === 'see-evidence' || action === 'talk-council')) {
    s = observeFallback(s, ctx, 'council');
    return goLate(s, 'pike');
  }

  if (s.late === 'pike') {
    // F8: Pike's card needs the player at the stop or the checkpoint. No ctx.anywhere.
    const at = near(ctx, PIKE_SITE, 22) || near(ctx, TOLL_CHECKPOINT, 22);
    if (at && (action === 'pike-contradict' || action === 'pike-play-along' || action === 'pike-leave'
      || action === 'read-sign' || action === 'read-note' || action === 'hear-radio'
      || action === 'see-evidence')) {
      let stance = 'leave';
      if (action === 'pike-contradict') stance = 'contradict';
      if (action === 'pike-play-along') stance = 'play-along';
      if (action === 'pike-leave' || action === 'pike-contradict' || action === 'pike-play-along') {
        // Keep the player's chosen stance when Pike is there.
      } else {
        stance = s.pikeStance === 'unset' ? 'leave' : s.pikeStance;
      }
      // Missed encounter: the new toll signs still carry the story.
      if (!contactUsable(ctx, 'npc-vernon-pike')) {
        s = rememberFallback(s, 'pike:signs');
        stance = 'leave';
      }
      s = observeFallback(s, ctx, 'pike');
      return goLate(s, 'bounty', { pikeStance: stance });
    }
  }

  if (s.late === 'bounty' && (near(ctx, BOUNTY_SITE, 18) || near(ctx, TOLL_CHECKPOINT, 22)
    || nearAny(ctx, [HIGHWAY_72_EAST, HIGHWAY_72_WEST], 28)
    || action === 'read-bounty' || action === 'read-note' || action === 'see-evidence'
    || action === 'hear-radio' || action === 'brand-recognized')) {
    s = observeFallback(s, ctx, 'bounty');
    return goLate(s, 'resolve', { brandSeen: true });
  }

  if (s.late === 'resolve') {
    // F8: the ledger, the tell-Nathan scene and the resolve need the player at
    // the stop, the vault or the checkpoint. No ctx.anywhere.
    const at = near(ctx, PIKE_SITE, 22) || near(ctx, LEDGER_SITE, 18) || near(ctx, TOLL_CHECKPOINT, 22);
    const finish = (choice, extra = {}) => {
      // L5/L6 in real play (ledgerBeat): read the ledger and make the
      // tell-Nathan choice before the four resolve lines. Old callers that do
      // not pass ledgerBeat keep the slice-4 direct resolve path.
      if (ctx.ledgerBeat && !s.ledgerFound) {
        return { state: s, event: null, line: LATE_LINES.resolve, ok: false, reason: 'ledger-unread', message: 'Read the Tollmen ledger at Cypress Vault first.' };
      }
      if (ctx.ledgerBeat && s.nathanChoice === 'unset') {
        return { state: s, event: null, line: LATE_LINES.resolve, ok: false, reason: 'nathan-choice', message: 'Tell Nathan about Ruth, or say nothing.' };
      }
      let next = { ...s, resolveChoice: choice, late: 'late-done', mainDone: true, ...extra };
      next = { ...next, samPath: pathFromChoices(next) };
      if (choice === 'confront') next.tollPath = next.tollPath === 'unset' ? 'confront' : next.tollPath;
      return { state: next, event: 'late-done', line: LATE_LINES['late-done'] };
    };
    // L5: reading the Tollmen ledger records Ruth's death date (before Eli
    // arrived) and the family charges. Works even if Nathan is dead or gone,
    // or Eli never took the letter.
    if (at && (action === 'read-ledger' || (ctx.ledgerBeat && action === 'read-note'))) {
      if (ctx.ledgerBeat) {
        const led = { ...s, ledgerFound: true, ledgerRead: true };
        return { state: observeFallback(led, ctx, 'resolve'), event: 'ledger', line: LEDGER_CARD.prompt, ok: true };
      }
      s = { ...s, ledgerFound: true };
      s = observeFallback(s, ctx, 'resolve');
      return finish(s.resolveChoice === 'unset' ? 'leave' : s.resolveChoice, { ledgerFound: true });
    }
    // L5: tell Nathan or say nothing. Only Eli can tell Nathan, and only if
    // Nathan is alive and the letter was taken.
    if (at && action === 'tell-nathan' && ctx.ledgerBeat) {
      if (!s.ledgerFound) {
        return { state: s, event: null, ok: false, reason: 'ledger-unread', message: 'Read the Tollmen ledger at Cypress Vault first.' };
      }
      if (!canTellNathan(s, ctx)) {
        const nathanAlive = contactUsable(ctx, 'npc-nathan');
        const msg = nathanAlive ? 'The letter never reached Nathan.' : 'Nathan is gone.';
        return { state: s, event: null, ok: false, reason: 'cannot-tell', message: msg };
      }
      const next = { ...s, nathanChoice: 'tell', toldNathanRuth: true };
      return { state: next, event: 'ledger-choice', line: 'Eli tells Nathan about Ruth. The ledger stays in his bag.', ok: true };
    }
    if (at && action === 'keep-silent' && ctx.ledgerBeat) {
      if (!s.ledgerFound) {
        return { state: s, event: null, ok: false, reason: 'ledger-unread', message: 'Read the Tollmen ledger at Cypress Vault first.' };
      }
      const next = { ...s, nathanChoice: 'silent', toldNathanRuth: false };
      return { state: next, event: 'ledger-choice', line: 'Eli says nothing about Ruth. The ledger stays closed.', ok: true };
    }
    if (at && action === 'confront-pike') return finish('confront', { tollPath: 'confront' });
    if (at && action === 'tell-families') return finish('families');
    if (at && action === 'take-cut') return finish('cut', { tollPath: 'criminal', samPath: 'villainous' });
    if (at && action === 'leave-pike') return finish(s.resolveChoice === 'unset' ? 'leave' : s.resolveChoice, { ledgerFound: s.ledgerFound });
    if (!ctx.ledgerBeat && at && (action === 'read-note' || action === 'see-evidence'
      || action === 'hear-radio' || action === 'see-seal')) {
      s = observeFallback(s, ctx, 'resolve');
      return finish(s.resolveChoice === 'unset' ? 'leave' : s.resolveChoice, { ledgerFound: s.ledgerFound });
    }
  }

  return { state: s, event: null, line: null };
}

export function applyMidLateChoice(state, choiceId, ctx = {}) {
  const map = {
    hide: 'hide-sam',
    'turn-in': 'turn-in-sam',
    'send-away': 'send-sam-away',
    fences: 'build-fence',
    torches: 'light-torch',
    'skip-defense': 'skip-defense',
    'defend-sam': 'defend-sam',
    'hand-over': 'hand-sam-over',
    pay: 'pay-toll',
    run: 'run-roadblock',
    ally: 'ally-tollmen',
    criminal: 'criminal-path',
    contradict: 'pike-contradict',
    'play-along': 'pike-play-along',
    leave: 'pike-leave',
    confront: 'confront-pike',
    families: 'tell-families',
    cut: 'take-cut',
    'read-ledger': 'read-ledger',
    'tell-nathan': 'tell-nathan',
    'keep-silent': 'keep-silent',
  };
  // The resolve card offers 'leave' ("Leave the road"); at the pike beat the
  // same word means "read the toll signs and move on" (pike-leave). Pick the
  // action by the stage so the card id always lands, and keep the old ids too.
  const before = normalizeMidLateState(state);
  const effective = choiceId === 'leave' && before.late === 'resolve' ? 'leave-pike' : choiceId;
  const action = map[effective] || effective;
  return advanceMidLateStory(state, { ...ctx, action });
}

// Worst-case walker used by tests and by adapters: all contacts gone, 0 chits,
// max wanted, no unique items. Always reaches mainDone.
export function walkFailForwardMainStory(ctx = {}) {
  const dead = TOWN_CONTACTS.slice();
  let s = defaultMidLateState();
  const base = {
    earlyDone: true,
    day: 12,
    chits: 0,
    money: 0,
    items: [],
    uniqueItems: [],
    wanted: 5,
    deadContacts: dead,
    hostileContacts: dead,
    contacts: Object.fromEntries(dead.map((id) => [id, 'dead'])),
    samAlive: ctx.samAlive !== false,
    samDead: ctx.samAlive === false,
    anywhere: true,
    ...ctx,
    deadContacts: dead,
    chits: 0,
    items: [],
    wanted: 5,
  };
  const steps = [];
  const step = (action, extra = {}) => {
    const r = advanceMidLateStory(s, { ...base, ...extra, action, day: extra.day || base.day });
    steps.push({ action, event: r.event, mid: r.state.mid, late: r.state.late, line: r.line });
    s = r.state;
    return r;
  };

  step(null); // none -> glimpse
  step('see-evidence', { x: GLIMPSE_SITE.x, y: GLIMPSE_SITE.y });
  step('follow-tracks', { x: HOME_SITE.x, y: HOME_SITE.y });
  step('read-note', { x: HOME_SITE.x, y: HOME_SITE.y });
  step('see-evidence', { x: HOME_SITE.x, y: HOME_SITE.y });
  step('shepherds-arrive', { x: HOME_SITE.x, y: HOME_SITE.y, day: 14, forceSearch: true });
  step('see-evidence', { x: HOME_SITE.x, y: HOME_SITE.y, day: 14 });
  step('read-note', { x: HOME_SITE.x, y: HOME_SITE.y, day: 14 });
  step('see-evidence', { x: HOME_SITE.x, y: HOME_SITE.y, day: 14 });
  step('read-note', { x: HOME_SITE.x, y: HOME_SITE.y, day: 14 });
  step(null, { day: 15 }); // mid-done -> seals offered
  step('see-seal', { x: HIGHWAY_72_EAST.x, y: HIGHWAY_72_EAST.y, day: 15 });
  const paid = advanceMidLateStory(s, { ...base, action: 'pay-toll', x: TOLL_CHECKPOINT.x, y: TOLL_CHECKPOINT.y, day: 15 });
  steps.push({ action: 'pay-toll', event: paid.event, mid: paid.state.mid, late: paid.state.late, line: paid.line, ok: paid.ok });
  step('run-roadblock', { x: TOLL_CHECKPOINT.x, y: TOLL_CHECKPOINT.y, day: 15 });
  step('read-notice', { x: BOUNTY_SITE.x, y: BOUNTY_SITE.y, day: 15 });
  step('see-evidence', { x: PIKE_SITE.x, y: PIKE_SITE.y, day: 15 });
  step('read-bounty', { x: BOUNTY_SITE.x, y: BOUNTY_SITE.y, day: 15 });
  step('read-ledger', { x: LEDGER_SITE.x, y: LEDGER_SITE.y, day: 15 });

  return {
    state: s,
    steps,
    complete: !!(s.mainDone && s.late === 'late-done' && s.mid === 'mid-done' && s.kinshipKnown && s.sealsSeen),
    lead: failForwardLead(s, base),
  };
}

// Slice 4 combined-failure walker. Every case starts with all town contacts
// dead (Della, the three council seats, Nathan, Sam, Pike and the hunter),
// wanted 5, 0 chits, no letter and no items, then plays the Sam arc to the
// late arc. Debug only sets the state; the route is played through the same
// advance/choice calls the game uses.
export const SLICE4_WALKER_FAILURES = Object.freeze({
  chits: 0,
  wanted: 5,
  letter: false,
  car: false,
  items: [],
  uniqueItems: [],
  deadContacts: TOWN_CONTACTS,
  hostileContacts: TOWN_CONTACTS,
});

export function walkSlice4Case(mode) {
  const dead = SLICE4_WALKER_FAILURES.deadContacts;
  let s = { ...defaultMidLateState() };
  const base = {
    earlyDone: true,
    day: 12,
    chits: 0,
    money: 0,
    items: [],
    uniqueItems: [],
    letter: false,
    wanted: 5,
    deadContacts: dead,
    hostileContacts: dead,
    contacts: Object.fromEntries(dead.map((id) => [id, 'dead'])),
    anywhere: true,
  };
  const steps = [];
  const step = (action, extra = {}) => {
    const r = advanceMidLateStory(s, { ...base, ...extra, action, day: extra.day || base.day });
    steps.push({ action: action || null, event: r.event, mid: r.state.mid, late: r.state.late });
    s = r.state;
    return r;
  };
  const at = (site, extra = {}) => ({ ...base, x: site.x, y: site.y, ...extra });
  const pick = (choiceId, extra = {}) => {
    const r = applyMidLateChoice(s, choiceId, { ...base, ...extra, anywhere: true });
    steps.push({ action: choiceId, event: r.event, mid: r.state.mid, late: r.state.late });
    s = r.state;
    return r;
  };
  step(null); // none -> glimpse
  step('see-evidence', { x: GLIMPSE_SITE.x, y: GLIMPSE_SITE.y }); // glimpse -> sneak
  step('follow-tracks', { x: HOME_SITE.x, y: HOME_SITE.y }); // sneak -> hide
  if (mode === 'dead') {
    step('sam-dies', { x: HOME_SITE.x, y: HOME_SITE.y }); // hide -> search, Sam dead
    step('see-evidence', { x: HOME_SITE.x, y: HOME_SITE.y, day: 12 }); // boot prints + coat tag -> kinship
  } else if (mode === 'handed') {
    pick('turn-in', { x: HOME_SITE.x, y: HOME_SITE.y }); // hide -> search, handed over
    step('hand-sam-over', { x: HOME_SITE.x, y: HOME_SITE.y }); // search -> kinship
  } else if (mode === 'sent-away') {
    pick('send-away', { x: HOME_SITE.x, y: HOME_SITE.y }); // hide -> defend, Sam gone
    pick('skip-defense', { x: HOME_SITE.x, y: HOME_SITE.y });
    step('shepherds-arrive', { x: HOME_SITE.x, y: HOME_SITE.y, day: 14, forceSearch: true }); // -> search
    step('read-note', { x: HOME_SITE.x, y: HOME_SITE.y, day: 14 }); // -> kinship
  } else {
    pick('hide', { x: HOME_SITE.x, y: HOME_SITE.y }); // hide -> defend
    pick('fences', { x: HOME_SITE.x, y: HOME_SITE.y }); // real fence pieces in the ditch
    pick('torches', { x: HOME_SITE.x, y: HOME_SITE.y }); // real campfire pieces as torches
    step('shepherds-arrive', { x: HOME_SITE.x, y: HOME_SITE.y, day: 14, forceSearch: true }); // -> search
    step('defend-sam', { x: HOME_SITE.x, y: HOME_SITE.y, day: 14 }); // -> kinship
  }
  step('read-note', { x: HOME_SITE.x, y: HOME_SITE.y, day: 14 }); // kinship -> brothers (coat tag)
  step('see-evidence', { x: HOME_SITE.x, y: HOME_SITE.y, day: 14 }); // brothers -> secret (tool marks / drawing)
  step('sam-keeps-secret', { x: HOME_SITE.x, y: HOME_SITE.y, day: 14 }); // secret -> mid-done
  const midDone = s.mid === 'mid-done';
  let lateFrom = s.late;
  let lateTo = s.late;
  let lateOpened = false;
  let lateComplete = false;
  if (midDone) {
    // Next tick after mid-done auto-offers the seals; the road confirms them.
    const offer = advanceMidLateStory(s, { ...base, day: 15 });
    steps.push({ action: null, event: offer.event, mid: offer.state.mid, late: offer.state.late });
    s = offer.state;
    lateTo = s.late;
    lateOpened = s.late === 'seals';
    if (lateOpened) {
      const sealed = advanceMidLateStory(s, { ...at(HIGHWAY_72_EAST, { day: 15 }), action: 'see-seal' });
      steps.push({ action: 'see-seal', event: sealed.event, mid: sealed.state.mid, late: sealed.state.late });
      s = sealed.state;
      lateComplete = s.late === 'checkpoints' && s.sealsSeen;
    }
  }
  const deadNpc = Object.fromEntries(dead.map((id) => [id, 'dead']));
  const expected =
    mode === 'dead' ? !s.samAlive && samOutcome(s) === 'dead'
      : mode === 'handed' ? samOutcome(s) === 'handed-in'
        : mode === 'sent-away' ? samOutcome(s) === 'sent-away'
          : samOutcome(s) === 'hidden';
  const mismatches = [];
  if (!midDone) mismatches.push('mid not done');
  if (!lateOpened) mismatches.push('late arc did not open');
  if (!lateComplete) mismatches.push('late arc did not reach checkpoints');
  if (!expected) mismatches.push('wrong Sam outcome: ' + samOutcome(s));
  if (!s.kinshipKnown) mismatches.push('kinship not known');
  if (!s.prisonSecret) mismatches.push('prison secret not kept');
  if (base.wanted !== 5) mismatches.push('wanted not 5');
  if ((base.chits || 0) !== 0) mismatches.push('chits not 0');
  if (base.letter !== false) mismatches.push('letter not lost');
  if (deadNpc['npc-della'] !== 'dead' || deadNpc['npc-may-doss'] !== 'dead'
    || deadNpc['npc-curtis-hale'] !== 'dead' || deadNpc['npc-leon-ward'] !== 'dead') mismatches.push('contacts not dead');
  const ok = mismatches.length === 0;
  return {
    mode, ok, mismatches, steps,
    lateOpened, lateComplete, lateFrom, lateTo,
    state: { ...s, outcome: samOutcome(s), late: s.late, wanted: base.wanted, chits: base.chits, letter: base.letter },
  };
}

export function walkSlice4AllCases() {
  return ['dead', 'handed', 'sent-away', 'hidden'].map((m) => walkSlice4Case(m));
}

// Slice 5 combined-failure walker. Everything is gone: all town contacts dead
// (Nathan, Della, May, Curtis, Leon, Red, Sam, Pike and the hunter), wanted 5,
// 0 chits, empty pack, no keys and no letter. Debug only sets the failures;
// every beat is played through the same advance/choice calls the game uses.
// Each resolve choice completes the main story and the sandbox still runs.
export const SLICE5_WALKER_FAILURES = Object.freeze({
  chits: 0, money: 0, wanted: 5, letter: false, letterTaken: false,
  items: Object.freeze([]), keys: Object.freeze([]), pack: Object.freeze([]),
  deadContacts: TOWN_CONTACTS, hostileContacts: TOWN_CONTACTS,
});

export function walkSlice5FailForward(opts = {}) {
  const choice = RESOLVE_CHOICES_ALL.includes(opts.resolveChoice) ? opts.resolveChoice : 'confront';
  const dead = SLICE5_WALKER_FAILURES.deadContacts;
  const base = {
    earlyDone: true, early: 'early-done', day: 15,
    chits: 0, money: 0, items: [], uniqueItems: [], keys: [], pack: [], letter: false, letterTaken: false,
    wanted: 5, deadContacts: dead, hostileContacts: dead,
    contacts: Object.fromEntries(dead.map((id) => [id, 'dead'])),
    ledgerBeat: true, runGate: true,
    anywhere: true,
  };
  const steps = [];
  const mismatches = [];
  let s = normalizeMidLateState(defaultMidLateState());
  const step = (name, action, extra = {}) => {
    const r = advanceMidLateStory(s, { ...base, ...extra, action: action || null, day: extra.day || base.day });
    steps.push({ step: name, action: action || null, event: r.event, mid: r.state.mid, late: r.state.late, ok: r.ok });
    s = r.state;
    return r;
  };
  const at = (site, extra = {}) => ({ ...base, x: site.x, y: site.y, ...extra });
  // Mid arc with dead Sam, all contacts dead, no money or items.
  step('glimpse-offer', null, { day: 12 });
  step('glimpse', 'see-evidence', { ...at(GLIMPSE_SITE), day: 12 });
  step('sneak', 'follow-tracks', { ...at(HOME_SITE), day: 12 });
  step('sam-dies', 'sam-dies', { ...at(HOME_SITE), day: 12 });
  if (s.samAlive !== false) mismatches.push('Sam not dead');
  step('kinship', 'see-evidence', { ...at(HOME_SITE), day: 12 });
  step('brothers', 'read-note', { ...at(HOME_SITE), day: 12 });
  step('secret', 'see-evidence', { ...at(HOME_SITE), day: 12 });
  step('mid-done', 'sam-keeps-secret', { ...at(HOME_SITE), day: 12 });
  if (s.mid !== 'mid-done') mismatches.push('mid not done: ' + s.mid);
  // L1: seal opens the late arc; seeing one seal is enough.
  step('seals-offer', null, { day: 15 });
  step('seal-seen', 'see-seal', { ...at(HIGHWAY_72_EAST), day: 15 });
  if (s.late !== 'checkpoints' || !s.sealsSeen) mismatches.push('seals not seen');
  // L2: pay is impossible with 0 chits; the roadblock run works on the skate.
  const pay = advanceMidLateStory(s, { ...base, ...at(TOLL_CHECKPOINT), action: 'pay-toll', day: 15 });
  steps.push({ step: 'pay-toll', action: 'pay-toll', event: pay.event, ok: pay.ok, reason: pay.reason, late: pay.state.late });
  if (pay.ok !== false || pay.reason !== 'no-chits') mismatches.push('0-chit pay should fail with no-chits');
  const slow = advanceMidLateStory(s, { ...base, ...at(TOLL_CHECKPOINT), action: 'run-roadblock', day: 15, onSkate: false, speed: 0 });
  steps.push({ step: 'run-slow', action: 'run-roadblock', event: slow.event, ok: slow.ok, reason: slow.reason });
  if (slow.ok !== false || slow.reason !== 'not-skating') mismatches.push('run on foot should fail');
  step('run-roadblock', 'run-roadblock', { ...at(TOLL_CHECKPOINT), day: 15, onSkate: true, speed: 7.5 });
  if (s.late !== 'council' || s.tollPath !== 'run') mismatches.push('checkpoint run failed: ' + s.late + '/' + s.tollPath);
  // L2 council notice stays even with the council dead.
  step('council-notice', 'read-notice', { ...at(BOUNTY_MARKER), day: 15 });
  if (s.late !== 'pike') mismatches.push('council notice did not advance: ' + s.late);
  // L3: Pike is dead; the new toll signs carry the story.
  step('pike-signs', 'pike-leave', { ...at(PIKE_SITE), day: 15 });
  if (s.late !== 'bounty' || s.pikeStance !== 'leave') mismatches.push('pike sign fallback failed: ' + s.late);
  if (!s.fallbacks.includes('pike:signs')) mismatches.push('pike sign fallback not recorded');
  // L4: Waterloo bounty poster with the bull-horn brand.
  step('bounty-poster', 'read-bounty', { ...at(BOUNTY_MARKER), day: 15 });
  if (s.late !== 'resolve' || !s.brandSeen) mismatches.push('bounty did not advance: ' + s.late);
  // L5: ledger readable with Nathan dead and no letter. Cannot tell Nathan.
  step('read-ledger', 'read-ledger', { ...at(LEDGER_MARKER), day: 15 });
  if (!s.ledgerFound || !s.ledgerRead || s.late !== 'resolve') mismatches.push('ledger not read');
  const tryTell = advanceMidLateStory(s, { ...base, ...at(LEDGER_MARKER), action: 'tell-nathan', day: 15 });
  steps.push({ step: 'try-tell-dead-nathan', action: 'tell-nathan', event: tryTell.event, ok: tryTell.ok, reason: tryTell.reason });
  if (tryTell.ok !== false || tryTell.reason !== 'cannot-tell') mismatches.push('dead Nathan should block tell-nathan');
  if (tryTell.state.toldNathanRuth) mismatches.push('Ruth revealed to dead Nathan');
  step('say-nothing', 'keep-silent', { ...at(LEDGER_MARKER), day: 15 });
  if (s.nathanChoice !== 'silent' || s.toldNathanRuth) mismatches.push('silent choice failed');
  // L6: every resolve choice completes the main story.
  const actionFor = { confront: 'confront-pike', families: 'tell-families', cut: 'take-cut', leave: 'leave-pike' };
  step('resolve-' + choice, actionFor[choice], { ...at(PIKE_SITE), day: 15 });
  if (!mainStoryComplete(s)) mismatches.push('main story did not complete');
  if (!s.mainDone || s.late !== 'late-done' || s.resolveChoice !== choice) mismatches.push('wrong resolve state');
  // The sandbox still runs after the ending: another tick is quiet and safe.
  const after = advanceMidLateStory(s, { ...base, ...at(PIKE_SITE), day: 16 });
  steps.push({ step: 'sandbox-after-done', action: null, event: after.event, late: after.state.late });
  if (after.event !== null || after.state.mainDone !== true) mismatches.push('sandbox tick after ending failed');
  if (after.state.late !== 'late-done') mismatches.push('ending state lost after sandbox tick');
  const back = normalizeMidLateState(JSON.parse(JSON.stringify(s)));
  if (!mainStoryComplete(back) || back.resolveChoice !== choice || back.ledgerFound !== true
    || back.nathanChoice !== 'silent' || back.toldNathanRuth !== false) mismatches.push('save round trip lost slice 5 state');
  if (midLateObjective(s, base) !== MAIN_DONE_OBJECTIVE) mismatches.push('done objective missing');
  const ok = mismatches.length === 0;
  return {
    ok, resolveChoice: choice, failures: SLICE5_WALKER_FAILURES, steps, mismatches,
    state: { ...s, wanted: 5, chits: 0, letter: false, pack: 0, keys: 0 },
  };
}

export function walkSlice5AllCases() {
  return RESOLVE_CHOICES_ALL.map((c) => walkSlice5FailForward({ resolveChoice: c }));
}

// Whole-story combined-failure walker: one run from the opening to the end of
// the main story with everything gone — all town contacts dead (Nathan,
// Della, May, Curtis, Leon, Red, Sam, Pike and the hunter), wanted 5, 0 chits,
// empty pack, no keys and no letter, then the chosen resolve choice.
export function walkFullStoryEverythingGone(opts = {}) {
  const choice = RESOLVE_CHOICES_ALL.includes(opts.resolveChoice) ? opts.resolveChoice : 'confront';
  const dead = TOWN_CONTACTS;
  const failures = SLICE5_WALKER_FAILURES;
  const steps = [];
  const mismatches = [];
  let story = normalizeStoryState(defaultStoryState());
  const pushEarly = (name, ctx) => {
    const r = advanceEarlyStory(story, { day: ctx.day === undefined ? 1 : ctx.day, ...ctx });
    steps.push({ phase: 'early', step: name, event: r.event, early: r.state.early });
    story = r.state;
    return r;
  };
  pushEarly('help1', { day: 1, progress: 0.5, barricaded: true });
  pushEarly('ride-help', { day: 1, progress: 0.6, x: HELP_SITE.x, y: HELP_SITE.y });
  pushEarly('investigate', { day: 1, x: HELP_SITE.x, y: HELP_SITE.y });
  pushEarly('set-trap', { day: 1, x: HELP_SITE.x, y: HELP_SITE.y, action: 'set-trap' });
  pushEarly('hunter-dead', { day: 1, action: 'hunter-killed' });
  pushEarly('slate', { day: 1, x: HELP_SITE.x, y: HELP_SITE.y, action: 'read-fallback' });
  pushEarly('note', { day: 2, x: HOME_SITE.x, y: HOME_SITE.y });
  if (story.early !== 'week') mismatches.push('early week not reached: ' + story.early);
  pushEarly('watcher', { day: 2, x: TOWN_SITE.x, y: TOWN_SITE.y });
  pushEarly('transmitter', { day: 2, x: NATHAN_SITE.x, y: NATHAN_SITE.y, action: 'read-transmitter' });
  if (story.letterHanded !== false) mismatches.push('letter was handed over with dead Nathan');
  pushEarly('defend', { day: 2, x: TOWN_SITE.x, y: TOWN_SITE.y });
  pushEarly('defended', { day: 2, action: 'defended' });
  pushEarly('notice', { day: 2, x: TOWN_SITE.x, y: TOWN_SITE.y, action: 'read-council-notice' });
  pushEarly('sabotage-note', { day: 2, x: GENERATOR_SITE.x, y: GENERATOR_SITE.y, action: 'read-sabotage-note' });
  pushEarly('repair', { day: 2, x: GENERATOR_SITE.x, y: GENERATOR_SITE.y, action: 'repair-power' });
  pushEarly('home', { day: 2 });
  pushEarly('make-home', { day: 2, x: HOME_SITE.x, y: HOME_SITE.y, action: 'make-home' });
  if (story.early !== 'early-done') mismatches.push('early not done: ' + story.early);
  let s = normalizeMidLateState(defaultMidLateState());
  const base = {
    earlyDone: true, early: 'early-done', day: 15,
    chits: 0, money: 0, items: [], uniqueItems: [], keys: [], pack: [], letter: false, letterTaken: false,
    wanted: 5, deadContacts: dead, hostileContacts: dead,
    contacts: Object.fromEntries(dead.map((id) => [id, 'dead'])),
    ledgerBeat: true, runGate: true, anywhere: true,
  };
  const stepM = (name, action, extra = {}) => {
    const r = advanceMidLateStory(s, { ...base, ...extra, action: action || null, day: extra.day || base.day });
    steps.push({ phase: 'mid-late', step: name, action: action || null, event: r.event, mid: r.state.mid, late: r.state.late, ok: r.ok });
    s = r.state;
    return r;
  };
  const at = (site, extra = {}) => ({ ...base, x: site.x, y: site.y, ...extra });
  stepM('glimpse', null, { day: 12 });
  stepM('sneak', 'see-evidence', { ...at(GLIMPSE_SITE), day: 12 });
  stepM('hide', 'follow-tracks', { ...at(HOME_SITE), day: 12 });
  stepM('sam-dies', 'sam-dies', { ...at(HOME_SITE), day: 12 });
  stepM('kinship', 'see-evidence', { ...at(HOME_SITE), day: 12 });
  stepM('brothers', 'read-note', { ...at(HOME_SITE), day: 12 });
  stepM('secret', 'see-evidence', { ...at(HOME_SITE), day: 12 });
  stepM('mid-done', 'sam-keeps-secret', { ...at(HOME_SITE), day: 12 });
  stepM('seals', null, { day: 15 });
  stepM('seal', 'see-seal', { ...at(HIGHWAY_72_EAST), day: 15 });
  const pay = advanceMidLateStory(s, { ...base, ...at(TOLL_CHECKPOINT), action: 'pay-toll', day: 15 });
  steps.push({ phase: 'mid-late', step: 'pay-fail', action: 'pay-toll', event: pay.event, ok: pay.ok, reason: pay.reason });
  if (pay.ok !== false || pay.reason !== 'no-chits') mismatches.push('0-chit pay should fail with no-chits');
  stepM('run', 'run-roadblock', { ...at(TOLL_CHECKPOINT), day: 15, onSkate: true, speed: 7 });
  stepM('council-notice', 'read-notice', { ...at(BOUNTY_MARKER), day: 15 });
  stepM('pike-signs', 'pike-leave', { ...at(PIKE_SITE), day: 15 });
  stepM('bounty', 'read-bounty', { ...at(BOUNTY_MARKER), day: 15 });
  stepM('ledger', 'read-ledger', { ...at(LEDGER_MARKER), day: 15 });
  stepM('silent', 'keep-silent', { ...at(LEDGER_MARKER), day: 15 });
  const actionFor = { confront: 'confront-pike', families: 'tell-families', cut: 'take-cut', leave: 'leave-pike' };
  stepM('resolve-' + choice, actionFor[choice], { ...at(PIKE_SITE), day: 15 });
  if (!mainStoryComplete(s)) mismatches.push('main story not complete');
  const after = advanceMidLateStory(s, { ...base, ...at(PIKE_SITE), day: 16 });
  steps.push({ phase: 'mid-late', step: 'sandbox-after-done', event: after.event, late: after.state.late });
  if (after.event !== null || after.state.mainDone !== true || after.state.late !== 'late-done') mismatches.push('sandbox after ending failed');
  if (s.toldNathanRuth !== false || s.nathanChoice !== 'silent') mismatches.push('Ruth revealed without Eli telling Nathan');
  const backStory = normalizeStoryState(JSON.parse(JSON.stringify(story)));
  const backArc = normalizeMidLateState(JSON.parse(JSON.stringify(s)));
  if (backStory.early !== 'early-done' || backStory.letterHanded !== false) mismatches.push('story save round trip failed');
  if (!mainStoryComplete(backArc) || backArc.resolveChoice !== choice || backArc.ledgerFound !== true
    || backArc.toldNathanRuth !== false) mismatches.push('arc save round trip failed');
  return { ok: mismatches.length === 0, resolveChoice: choice, failures, steps, mismatches, story, state: s };
}

export function walkFullStoryAllChoices() {
  return RESOLVE_CHOICES_ALL.map((c) => walkFullStoryEverythingGone({ resolveChoice: c }));
}

export function mainStoryComplete(state) {
  const s = normalizeMidLateState(state);
  return !!(s.mainDone && s.late === 'late-done' && s.mid === 'mid-done');
}

// --- adapters (do not write story_state.js; Lead wires after merge) ---

export function adapterFromStoryState(storyState, worldCtx = {}) {
  const story = storyState && typeof storyState === 'object' ? storyState : {};
  return {
    earlyDone: story.early === 'early-done' || !!worldCtx.earlyDone,
    early: story.early,
    samTrust: clampInt(story.samTrust, -10, 10),
    wanted: clampInt(story.wanted, 0, 5),
    day: worldCtx.day,
    x: worldCtx.x,
    y: worldCtx.y,
    chits: worldCtx.chits,
    items: worldCtx.items || [],
    deadContacts: worldCtx.deadContacts || [],
    hostileContacts: worldCtx.hostileContacts || [],
    contacts: worldCtx.contacts,
  };
}

export function mergeArcIntoStory(storyState, arcState) {
  const story = storyState && typeof storyState === 'object' ? { ...storyState } : {};
  const arc = normalizeMidLateState(arcState);
  story.samTrust = arc.samTrust;
  return story;
}

export function createMidLateArcs(initial) {
  let state = normalizeMidLateState(initial);
  return {
    getState: () => ({ ...state, fallbacks: state.fallbacks.slice() }),
    load: (raw) => { state = normalizeMidLateState(raw); return state; },
    advance: (ctx) => {
      const r = advanceMidLateStory(state, ctx);
      state = r.state;
      return r;
    },
    choose: (choiceId, ctx) => {
      const r = applyMidLateChoice(state, choiceId, ctx);
      state = r.state;
      return r;
    },
    objective: (ctx) => midLateObjective(state, ctx),
    target: () => midLateTarget(state),
    lead: (ctx) => failForwardLead(state, ctx),
    complete: () => mainStoryComplete(state),
  };
}
