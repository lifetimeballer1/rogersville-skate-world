// Open-world crime, wanted heat and faction standing (slice 3, 2026-12-20).
// Bible: robbery, killing important characters, wanted status, joining
// criminals and a villainous path are allowed. Consequences stand. A dead or
// hostile quest contact never soft-locks the main story — fallback routing
// sends the player to notes, radios, roadside seals and bounty posters.
// Pure logic: no DOM, no three.js, no storage.

export const WANTED_MIN = 0;
export const WANTED_MAX = 5;

export const FACTION_IDS = Object.freeze(['rogersville', 'relay', 'shepherds', 'tollmen']);

export const IMPORTANT_NPCS = Object.freeze([
  'npc-nathan',
  'npc-della',
  'npc-may-doss',
  'npc-curtis-hale',
  'npc-leon-ward',
  'npc-red-hollis',
  'npc-sam',
  'npc-vernon-pike',
  'npc-hunter',
]);

export const CRIME_KINDS = Object.freeze(['robbery', 'assault', 'kill', 'trespass', 'toll-run']);

export const QUEST_CONTACTS = Object.freeze({
  postage: 'npc-nathan',
  transmitter: 'npc-nathan',
  lastStop: 'npc-della',
  pantry: 'npc-may-doss',
  patrol: 'npc-curtis-hale',
  pumps: 'npc-leon-ward',
  relay: 'npc-red-hollis',
  sam: 'npc-sam',
  pike: 'npc-vernon-pike',
  council: 'npc-may-doss',
});

export const FALLBACK_ROUTES = Object.freeze({
  postage: Object.freeze({
    contact: 'npc-nathan',
    alive: 'Talk to Nathan at the transmitter.',
    fallback: 'Ruth\'s letter and the transmitter tone still point the way.',
    via: 'note',
  }),
  transmitter: Object.freeze({
    contact: 'npc-nathan',
    alive: 'Nathan can walk Eli through the transmitter.',
    fallback: 'The transmitter panel is labeled. Repair notes sit in the cabinet.',
    via: 'note',
  }),
  lastStop: Object.freeze({
    contact: 'npc-della',
    alive: 'Della at the Last Stop.',
    fallback: 'The Last Stop chalkboard still lists the job.',
    via: 'note',
  }),
  pantry: Object.freeze({
    contact: 'npc-may-doss',
    alive: 'May Doss at the pantry.',
    fallback: 'The pantry ledger is open on the counter.',
    via: 'note',
  }),
  patrol: Object.freeze({
    contact: 'npc-curtis-hale',
    alive: 'Curtis Hale on patrol.',
    fallback: 'Patrol chalk on the mailboxes still marks the route.',
    via: 'roadside',
  }),
  pumps: Object.freeze({
    contact: 'npc-leon-ward',
    alive: 'Leon Ward at the pumps.',
    fallback: 'Pump log and a painted arrow to the valves.',
    via: 'note',
  }),
  relay: Object.freeze({
    contact: 'npc-red-hollis',
    alive: 'Red Hollis on the Relay net.',
    fallback: 'Relay spike holds the last unanswered call.',
    via: 'radio',
  }),
  sam: Object.freeze({
    contact: 'npc-sam',
    alive: 'Sam at 1205.',
    fallback: 'Sam\'s note under the 1205 door, or Shepherd radio traffic.',
    via: 'note',
  }),
  pike: Object.freeze({
    contact: 'npc-vernon-pike',
    alive: 'Vernon Pike at the Strip roadside.',
    fallback: 'Toll signs and Pike\'s posted claim reveal the occupation.',
    via: 'roadside',
  }),
  council: Object.freeze({
    contact: 'npc-may-doss',
    alive: 'The council at Town Hall.',
    fallback: 'The council notice stays nailed to the hall door.',
    via: 'note',
  }),
  seals: Object.freeze({
    contact: null,
    alive: 'Skate Highway 72 and read the toll seals.',
    fallback: 'Skate Highway 72 and read the toll seals.',
    via: 'roadside',
  }),
  bounty: Object.freeze({
    contact: 'npc-red-hollis',
    alive: 'Red can name the Waterloo bounty.',
    fallback: 'Bounty posters on the 72 posts show the bull-horn brand.',
    via: 'roadside',
  }),
});

const STANDING_MIN = -10;
const STANDING_MAX = 10;
const HOSTILE_AT = -6;

function clampInt(v, min, max) {
  const n = Math.round(Number(v));
  return Number.isFinite(n) ? Math.max(min, Math.min(max, n)) : 0;
}

function asIdList(v) {
  const out = [];
  const push = (x) => {
    const s = String(x || '').trim();
    if (s && !out.includes(s)) out.push(s);
  };
  if (Array.isArray(v)) v.forEach(push);
  else if (v && typeof v === 'object') Object.keys(v).forEach((k) => { if (v[k]) push(k); });
  return out;
}

function defaultFactions() {
  return { rogersville: 0, relay: 1, shepherds: -2, tollmen: -1 };
}

export function defaultReputationState() {
  return {
    v: 1,
    wanted: 0,
    factions: defaultFactions(),
    deadContacts: [],
    hostileContacts: [],
    crimes: [],
    witnesses: 0,
    bountyHunters: false,
    layLow: false,
    layLowDays: 0,
    lastCrimeDay: 0,
    cooldownUntilDay: 0,
  };
}

export function normalizeReputationState(raw) {
  const d = defaultReputationState();
  const src = raw && typeof raw === 'object' ? raw : {};
  const factions = defaultFactions();
  const srcF = src.factions && typeof src.factions === 'object' ? src.factions : {};
  for (const id of FACTION_IDS) {
    factions[id] = clampInt(srcF[id] ?? factions[id], STANDING_MIN, STANDING_MAX);
  }
  const crimes = Array.isArray(src.crimes)
    ? src.crimes.slice(-40).map((c) => ({
      kind: CRIME_KINDS.includes(c && c.kind) ? c.kind : 'robbery',
      npcId: c && c.npcId ? String(c.npcId) : null,
      witnessed: !!(c && c.witnessed),
      day: clampInt(c && c.day, 0, 999),
    }))
    : [];
  const deadContacts = asIdList(src.deadContacts);
  const hostileContacts = asIdList(src.hostileContacts).filter((id) => !deadContacts.includes(id));
  const wanted = clampInt(src.wanted, WANTED_MIN, WANTED_MAX);
  return withHostileFromStanding({
    v: 1,
    wanted,
    factions,
    deadContacts,
    hostileContacts,
    crimes,
    witnesses: clampInt(src.witnesses, 0, 99),
    bountyHunters: wanted >= 4,
    layLow: !!src.layLow,
    layLowDays: clampInt(src.layLowDays, 0, 99),
    lastCrimeDay: clampInt(src.lastCrimeDay, 0, 999),
    cooldownUntilDay: clampInt(src.cooldownUntilDay, 0, 999),
  });
}

function withHostileFromStanding(state) {
  const hostile = state.hostileContacts.slice();
  const mark = (id, on) => {
    if (state.deadContacts.includes(id)) return;
    if (on && !hostile.includes(id)) hostile.push(id);
  };
  mark('npc-nathan', state.factions.rogersville <= HOSTILE_AT);
  mark('npc-della', state.factions.rogersville <= HOSTILE_AT);
  mark('npc-may-doss', state.factions.rogersville <= HOSTILE_AT);
  mark('npc-curtis-hale', state.factions.rogersville <= HOSTILE_AT || state.wanted >= 4);
  mark('npc-leon-ward', state.factions.rogersville <= HOSTILE_AT);
  mark('npc-red-hollis', state.factions.relay <= HOSTILE_AT);
  mark('npc-sam', state.factions.shepherds >= 6);
  mark('npc-vernon-pike', state.factions.tollmen <= HOSTILE_AT);
  return { ...state, hostileContacts: hostile, bountyHunters: state.wanted >= 4 };
}

export function contactDisposition(state, npcId) {
  const s = normalizeReputationState(state);
  const id = String(npcId || '');
  if (s.deadContacts.includes(id)) return 'dead';
  if (s.hostileContacts.includes(id)) return 'hostile';
  return 'alive';
}

export function isContactAvailable(state, npcId) {
  return contactDisposition(state, npcId) === 'alive';
}

// Fail-forward: always returns a usable route for a quest lead.
export function questRoute(questId, state, ctx = {}) {
  const s = normalizeReputationState(state);
  const pack = FALLBACK_ROUTES[questId] || FALLBACK_ROUTES.seals;
  const contact = pack.contact;
  if (!contact) {
    return {
      questId,
      ok: true,
      contact: null,
      disposition: 'none',
      via: pack.via,
      text: pack.fallback,
      fallback: true,
    };
  }
  const disp = contactDisposition(s, contact);
  const blocked = disp !== 'alive';
  const forced = ctx.forceFallback || s.wanted >= 5 && contact && contact.startsWith('npc-')
    && ['npc-nathan', 'npc-della', 'npc-may-doss', 'npc-curtis-hale', 'npc-leon-ward'].includes(contact)
    && s.factions.rogersville <= HOSTILE_AT;
  if (!blocked && !forced) {
    return {
      questId,
      ok: true,
      contact,
      disposition: disp,
      via: 'contact',
      text: pack.alive,
      fallback: false,
    };
  }
  return {
    questId,
    ok: true,
    contact,
    disposition: contact ? disp : 'none',
    via: pack.via,
    text: pack.fallback,
    fallback: true,
    reason: blocked ? disp : 'wanted-hostile',
  };
}

export function allQuestRoutes(state, ctx = {}) {
  const ids = Object.keys(FALLBACK_ROUTES);
  return ids.map((id) => questRoute(id, state, ctx));
}

function bumpFaction(state, faction, delta) {
  if (!FACTION_IDS.includes(faction)) return state;
  const factions = { ...state.factions };
  factions[faction] = clampInt(factions[faction] + delta, STANDING_MIN, STANDING_MAX);
  return { ...state, factions };
}

function addWanted(state, n) {
  return { ...state, wanted: clampInt(state.wanted + n, WANTED_MIN, WANTED_MAX) };
}

function recordCrime(state, crime) {
  return { ...state, crimes: state.crimes.concat(crime).slice(-40) };
}

export function commitCrime(state, crime = {}, ctx = {}) {
  let s = normalizeReputationState(state);
  const kind = CRIME_KINDS.includes(crime.kind) ? crime.kind : null;
  if (!kind) {
    return { ok: false, reason: 'bad-crime', message: 'Unknown crime.', state: s };
  }
  const day = Math.max(1, Math.round(Number(ctx.day ?? crime.day)) || 1);
  const witnessed = crime.witnessed !== false && ctx.witnessed !== false;
  const npcId = crime.npcId ? String(crime.npcId) : null;
  const important = npcId && IMPORTANT_NPCS.includes(npcId);

  if (npcId && s.deadContacts.includes(npcId) && kind === 'kill') {
    return { ok: false, reason: 'already-dead', message: 'Already gone.', state: s };
  }

  let heat = 0;
  if (kind === 'robbery') heat = witnessed ? 1 : 0;
  if (kind === 'assault') heat = witnessed ? 2 : 1;
  if (kind === 'kill') heat = important ? (witnessed ? 3 : 2) : (witnessed ? 2 : 1);
  if (kind === 'trespass') heat = witnessed ? 1 : 0;
  if (kind === 'toll-run') heat = 1;

  if (witnessed) s = { ...s, witnesses: s.witnesses + Math.max(1, clampInt(ctx.witnesses, 0, 8) || 1) };
  // Witness escalation: a second witnessed crime the same day jumps extra heat.
  const sameDayWitnessed = s.crimes.filter((c) => c.day === day && c.witnessed).length;
  if (witnessed && sameDayWitnessed >= 1) heat += 1;

  s = addWanted(s, heat);
  s = recordCrime(s, { kind, npcId, witnessed: !!witnessed, day });
  s = { ...s, lastCrimeDay: day, cooldownUntilDay: day + (s.wanted >= 4 ? 3 : 2), layLow: false, layLowDays: 0 };

  if (kind === 'robbery' || kind === 'assault' || kind === 'trespass') {
    s = bumpFaction(s, crime.faction || 'rogersville', kind === 'assault' ? -2 : -1);
  }
  if (kind === 'toll-run') s = bumpFaction(s, 'tollmen', -2);
  if (kind === 'kill' && npcId) {
    if (!s.deadContacts.includes(npcId)) s = { ...s, deadContacts: s.deadContacts.concat(npcId) };
    s = { ...s, hostileContacts: s.hostileContacts.filter((id) => id !== npcId) };
    if (npcId === 'npc-red-hollis') s = bumpFaction(s, 'relay', -6);
    else if (npcId === 'npc-sam') s = bumpFaction(s, 'shepherds', 1);
    else if (npcId === 'npc-vernon-pike') s = bumpFaction(s, 'tollmen', -4);
    else s = bumpFaction(s, 'rogersville', important ? -5 : -2);
  }
  if (kind === 'assault' && important) s = bumpFaction(s, 'rogersville', -2);

  s = withHostileFromStanding(s);
  const route = npcId && QUEST_CONTACTS
    ? questRoute(Object.keys(QUEST_CONTACTS).find((k) => QUEST_CONTACTS[k] === npcId) || 'seals', s)
    : null;

  return {
    ok: true,
    state: s,
    heat,
    wanted: s.wanted,
    bountyHunters: s.bountyHunters,
    route,
    message: s.wanted >= 4 ? 'Bounty hunters will ride.' : (witnessed ? 'Someone saw that.' : 'No witness. Heat still moves.'),
  };
}

export function markHostile(state, npcId) {
  let s = normalizeReputationState(state);
  const id = String(npcId || '');
  if (!id) return { ok: false, reason: 'bad-npc', message: 'No contact.', state: s };
  if (s.deadContacts.includes(id)) return { ok: true, state: s };
  if (!s.hostileContacts.includes(id)) s = { ...s, hostileContacts: s.hostileContacts.concat(id) };
  return { ok: true, state: s };
}

export function adjustFaction(state, faction, delta) {
  let s = normalizeReputationState(state);
  if (!FACTION_IDS.includes(faction)) {
    return { ok: false, reason: 'bad-faction', message: 'Unknown faction.', state: s };
  }
  s = bumpFaction(s, faction, Number(delta) || 0);
  s = withHostileFromStanding(s);
  return { ok: true, state: s, standing: s.factions[faction] };
}

// Lay low / cooldown: wanted decays if the player stays quiet.
export function tickReputation(state, ctx = {}) {
  let s = normalizeReputationState(state);
  const day = Math.max(1, Math.round(Number(ctx.day)) || 1);
  const layingLow = !!ctx.layLow || !!ctx.hidden || s.layLow;
  if (ctx.layLow || ctx.hidden) s = { ...s, layLow: true };

  if (layingLow) {
    s = { ...s, layLowDays: s.layLowDays + 1 };
    const cooled = day >= s.cooldownUntilDay || s.layLowDays >= 1;
    if (cooled && s.wanted > 0 && day > s.lastCrimeDay) {
      const drop = s.layLowDays >= 2 || day >= s.cooldownUntilDay ? 1 : 0;
      if (drop) {
        s = { ...s, wanted: clampInt(s.wanted - drop, WANTED_MIN, WANTED_MAX), layLowDays: 0 };
      }
    }
  } else if (s.wanted > 0 && day >= s.cooldownUntilDay && day > s.lastCrimeDay) {
    // Slow public cooldown even without hiding, one star after the window.
    s = { ...s, wanted: clampInt(s.wanted - 1, WANTED_MIN, WANTED_MAX) };
  }

  s = withHostileFromStanding(s);
  s = { ...s, bountyHunters: s.wanted >= 4 };
  return { ok: true, state: s, wanted: s.wanted, bountyHunters: s.bountyHunters };
}

export function setLayLow(state, on) {
  const s = normalizeReputationState(state);
  return { ...s, layLow: !!on, layLowDays: on ? s.layLowDays : 0 };
}

export function bountyHunterActive(state) {
  return normalizeReputationState(state).wanted >= 4;
}

// Worst-case snapshot: every important NPC dead, max wanted, town hostile.
export function worstCaseReputation() {
  let s = defaultReputationState();
  s = { ...s, wanted: 5, factions: { rogersville: -10, relay: -10, shepherds: -10, tollmen: -10 } };
  s = { ...s, deadContacts: IMPORTANT_NPCS.slice(), bountyHunters: true };
  return normalizeReputationState(s);
}

export function failForwardOpen(state) {
  const routes = allQuestRoutes(state, { forceFallback: true });
  return routes.every((r) => r.ok && r.text && r.text.length > 8);
}

// --- adapters ---

export function adapterFromStoryState(storyState) {
  const story = storyState && typeof storyState === 'object' ? storyState : {};
  const s = defaultReputationState();
  s.wanted = clampInt(story.wanted, WANTED_MIN, WANTED_MAX);
  return normalizeReputationState(s);
}

export function mergeWantedIntoStory(storyState, reputation) {
  const story = storyState && typeof storyState === 'object' ? { ...storyState } : {};
  const s = normalizeReputationState(reputation);
  story.wanted = s.wanted;
  return story;
}

export function adapterCrimeContext(reputation) {
  const s = normalizeReputationState(reputation);
  return {
    wanted: s.wanted,
    factions: { ...s.factions },
    deadContacts: s.deadContacts.slice(),
    hostileContacts: s.hostileContacts.slice(),
    bountyHunters: s.bountyHunters,
  };
}

export function createReputationWanted(initial) {
  let state = withHostileFromStanding(normalizeReputationState(initial));
  return {
    getState: () => normalizeReputationState(state),
    load: (raw) => { state = withHostileFromStanding(normalizeReputationState(raw)); return state; },
    crime: (crime, ctx) => {
      const r = commitCrime(state, crime, ctx);
      state = r.state;
      return r;
    },
    tick: (ctx) => {
      const r = tickReputation(state, ctx);
      state = r.state;
      return r;
    },
    faction: (id, delta) => {
      const r = adjustFaction(state, id, delta);
      state = r.state;
      return r;
    },
    hostile: (npcId) => {
      const r = markHostile(state, npcId);
      state = r.state;
      return r;
    },
    route: (questId, ctx) => questRoute(questId, state, ctx),
    disposition: (npcId) => contactDisposition(state, npcId),
    available: (npcId) => isContactAvailable(state, npcId),
  };
}
