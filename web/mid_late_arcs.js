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
  HOME_SITE, TOWN_SITE, NATHAN_SITE, DELLA_SITE,
} from './story_state.js';

export { HOME_SITE, TOWN_SITE, NATHAN_SITE, DELLA_SITE };

// Scene-frame sites. Highway 72 approaches reuse known strip / Redrock coords.
export const GLIMPSE_SITE = Object.freeze({ x: 420, y: -980 }); // outskirts, same help-signal country
export const HIGHWAY_72_WEST = Object.freeze({ x: -224, y: -1718 });
export const HIGHWAY_72_EAST = Object.freeze({ x: 2232, y: -2482 });
export const TOLL_CHECKPOINT = Object.freeze({ x: 2255, y: -2680 }); // Redrock Fuel / US-72
export const PIKE_SITE = Object.freeze({ x: 2180, y: -2650 }); // Strip roadside stop
export const RELAY_SITE = Object.freeze({ x: 1065, y: -1091 }); // First Light, Red's drop
export const BOUNTY_SITE = Object.freeze({ x: 2312, y: -2568 }); // town hall board
export const LEDGER_SITE = Object.freeze({ x: 2352, y: -2518 }); // Cypress Vault ledger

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

export const TOWN_CONTACTS = Object.freeze([
  'npc-nathan', 'npc-della', 'npc-may-doss', 'npc-curtis-hale',
  'npc-leon-ward', 'npc-red-hollis', 'npc-sam', 'npc-vernon-pike',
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
    roadside: 'The coat tag and Eli\'s own face in the dark window. Kinship without a speech.',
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
  if (s.mainDone || s.late === 'late-done') return LATE_LINES['late-done'];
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
    return (table[s.mid] || lead.text) + (lead.fallback ? ' (lead holds without town contacts)' : '');
  }
  if (s.late === 'none' || s.late === 'seals') return 'Skate Highway 72 — read the toll seals';
  if (s.late === 'checkpoints') return 'Toll checkpoint at Redrock — pay, run, or choose a side';
  if (s.late === 'council') return 'Read the council notice about the seals';
  if (s.late === 'pike') return 'Vernon Pike at the Strip — contradict, play along, or leave';
  if (s.late === 'bounty') return 'Read the Waterloo bounty posters — the brand is the mark';
  if (s.late === 'resolve') return 'Finish the Tollmen beat: confront, tell families, take a cut, or leave';
  return failForwardLead(s, ctx).text;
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
  if (s.late === 'pike' || s.late === 'resolve') return PIKE_SITE;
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
    // Fail-forward: waiting at 1205 still starts the hide beat; default is hide.
    if ((action === 'read-note' || action === 'hear-radio' || action === 'see-evidence'
      || action === 'wait-home') && atHome) {
      s = bumpTrust(s, 1);
      s = observeFallback(s, ctx, 'hide');
      return goMid(s, 'defend', { hideChoice: s.hideChoice === 'unset' ? 'hide' : s.hideChoice, hideDay: s.hideDay || day });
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
    const atHome = near(ctx, HOME_SITE, 18) || ctx.anywhere;
    if (atHome && (action === 'face-shepherds' || action === 'hear-radio' || action === 'read-note'
      || action === 'see-evidence' || action === 'defend-sam' || action === 'hand-sam-over')) {
      let trust = 0;
      let path = s.samPath;
      if (action === 'defend-sam' || action === 'face-shepherds') { trust = 2; path = path === 'villainous' ? path : 'heroic'; }
      if (action === 'hand-sam-over') { trust = -3; path = 'villainous'; }
      s = bumpTrust(s, trust);
      s = observeFallback(s, ctx, 'search');
      return goMid(s, 'kinship', {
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
    const at = near(ctx, TOLL_CHECKPOINT, 22) || nearAny(ctx, [HIGHWAY_72_EAST, HIGHWAY_72_WEST], 28) || ctx.anywhere;
    if (at && action === 'pay-toll') {
      if (chitsOf(ctx) < TOLL_COST) {
        return {
          state: s,
          event: null,
          line: 'No chits for the toll. Run the roadblock, or leave — the story does not need the payment.',
          ok: false,
          reason: 'no-chits',
          message: 'No chits. Run the checkpoint or leave.',
        };
      }
      s = observeFallback(s, ctx, 'checkpoints');
      return goLate(s, 'council', { tollPath: 'pay', tollPaid: true });
    }
    if (at && (action === 'run-roadblock' || action === 'see-evidence' || action === 'hear-radio'
      || action === 'read-note')) {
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
    const at = near(ctx, PIKE_SITE, 22) || near(ctx, TOLL_CHECKPOINT, 22) || ctx.anywhere;
    if (at && (action === 'pike-contradict' || action === 'pike-play-along' || action === 'pike-leave'
      || action === 'read-note' || action === 'hear-radio' || action === 'see-evidence')) {
      let stance = 'leave';
      if (action === 'pike-contradict') stance = 'contradict';
      if (action === 'pike-play-along') stance = 'play-along';
      if (action === 'pike-leave' || action === 'read-note' || action === 'hear-radio' || action === 'see-evidence') {
        stance = s.pikeStance === 'unset' ? 'leave' : s.pikeStance;
        if (action === 'pike-leave') stance = 'leave';
      }
      // Missed encounter: signs still reveal occupation.
      if (!contactUsable(ctx, 'npc-vernon-pike')) {
        s = rememberFallback(s, 'pike:signs');
        stance = s.pikeStance === 'unset' ? 'leave' : stance;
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
    const at = near(ctx, PIKE_SITE, 22) || near(ctx, LEDGER_SITE, 16) || near(ctx, TOLL_CHECKPOINT, 22)
      || ctx.anywhere;
    const finish = (choice, extra = {}) => {
      let next = { ...s, resolveChoice: choice, late: 'late-done', mainDone: true, ...extra };
      next = { ...next, samPath: pathFromChoices(next) };
      if (choice === 'confront') next.tollPath = next.tollPath === 'unset' ? 'confront' : next.tollPath;
      return { state: next, event: 'late-done', line: LATE_LINES['late-done'] };
    };
    if (at && action === 'confront-pike') return finish('confront', { tollPath: 'confront' });
    if (at && action === 'tell-families') return finish('families');
    if (at && action === 'take-cut') return finish('cut', { tollPath: 'criminal', samPath: 'villainous' });
    if (at && (action === 'leave-pike' || action === 'read-ledger' || action === 'read-note'
      || action === 'see-evidence' || action === 'hear-radio' || action === 'see-seal')) {
      if (action === 'read-ledger' || action === 'read-note') s = { ...s, ledgerFound: true };
      s = observeFallback(s, ctx, 'resolve');
      return finish(s.resolveChoice === 'unset' ? 'leave' : s.resolveChoice, { ledgerFound: s.ledgerFound || action === 'read-ledger' });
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
  };
  const action = map[choiceId] || choiceId;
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
