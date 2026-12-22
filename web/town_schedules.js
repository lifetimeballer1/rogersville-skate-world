// Living town schedules for Game Bible cast (slice 3, 2026-12-20).
// Time-of-day, weather, raid and reputation pick a site, a 19-bone clip from
// web/anim_manifest.js PACK_CLIPS, and ambient chatter. Pure data/logic:
// no DOM, no three.js. game.js / character_social.js wire this later.

import { PACK_CLIPS } from './anim_manifest.js';
import {
  HOME_SITE, TOWN_SITE, NATHAN_SITE, DELLA_SITE, GENERATOR_SITE,
} from './story_state.js';

export { HOME_SITE, TOWN_SITE, NATHAN_SITE, DELLA_SITE };

export const SCHEDULE_NPCS = Object.freeze([
  'npc-nathan',
  'npc-della',
  'npc-may-doss',
  'npc-curtis-hale',
  'npc-leon-ward',
  'npc-red-hollis',
]);

// Clips this module is allowed to emit. Every name is in PACK_CLIPS.
export const SCHEDULE_CLIPS = Object.freeze([
  'RepairTech', 'BartendWipe', 'CheckLedger', 'GuardIdle', 'PatrolLookout',
  'TalkGesture', 'ListenNod', 'SitIdleTalk', 'Rest', 'UseRadio',
]);

export const TIME_SLOTS = Object.freeze(['dawn', 'day', 'golden', 'dusk', 'night']);
export const WEATHER_KINDS = Object.freeze(['clear', 'mist', 'rain', 'storm']);

export const SCHEDULE_SITES = Object.freeze({
  // Stand 2.2 m west of the landmark mast so Nathan is beside the console, not inside the post.
  nathanTx: Object.freeze({ id: 'nathan-tx', label: 'Transmitter', x: NATHAN_SITE.x - 2.2, y: NATHAN_SITE.y }),
  lastStop: Object.freeze({ id: 'last-stop', label: 'Last Stop', x: DELLA_SITE.x, y: DELLA_SITE.y }),
  pantry: Object.freeze({ id: 'pantry', label: 'Town pantry', x: TOWN_SITE.x - 8, y: TOWN_SITE.y + 10 }),
  townHall: Object.freeze({ id: 'town-hall', label: 'Town Hall', x: TOWN_SITE.x, y: TOWN_SITE.y }),
  patrolWest: Object.freeze({ id: 'patrol-west', label: 'West patrol', x: TOWN_SITE.x - 40, y: TOWN_SITE.y + 6 }),
  patrolEast: Object.freeze({ id: 'patrol-east', label: 'East patrol', x: TOWN_SITE.x + 46, y: TOWN_SITE.y - 12 }),
  pumps: Object.freeze({ id: 'pumps', label: 'Town pumps', x: GENERATOR_SITE.x, y: GENERATOR_SITE.y }),
  redrock: Object.freeze({ id: 'redrock', label: 'Redrock Fuel', x: 2255, y: -2680 }),
  relay: Object.freeze({ id: 'relay-drop', label: 'Relay drop', x: 1065, y: -1091 }),
  homeWatch: Object.freeze({ id: 'home-watch', label: 'Turner Lindsey watch', x: HOME_SITE.x + 20, y: HOME_SITE.y + 8 }),
  shelter: Object.freeze({ id: 'shelter', label: 'Town shelter', x: TOWN_SITE.x + 4, y: TOWN_SITE.y - 6 }),
});

const PACK_SET = new Set(PACK_CLIPS);

export function timeSlotFor(progress) {
  const p = Number(progress);
  const x = Number.isFinite(p) ? Math.min(1, Math.max(0, p)) : 0;
  if (x < 0.18) return 'dawn';
  if (x < 0.5) return 'day';
  if (x < 0.75) return 'golden';
  if (x < 0.8) return 'dusk';
  return 'night';
}

export function normalizeWeather(kind) {
  const k = String(kind || 'clear').toLowerCase();
  return WEATHER_KINDS.includes(k) ? k : 'clear';
}

function clampWanted(v) {
  const n = Math.round(Number(v));
  return Number.isFinite(n) ? Math.max(0, Math.min(5, n)) : 0;
}

function contactSet(ctx, ...keys) {
  const out = new Set();
  const add = (v) => {
    if (!v) return;
    if (Array.isArray(v)) v.forEach(add);
    else if (typeof v === 'object') Object.keys(v).forEach((k) => { if (v[k]) out.add(String(k)); });
    else out.add(String(v));
  };
  for (const k of keys) add(ctx[k]);
  return out;
}

function isDead(ctx, npcId) {
  const dead = contactSet(ctx, 'deadContacts', 'dead');
  return dead.has(npcId) || dead.has(npcId.replace(/^npc-/, ''));
}

function isHostile(ctx, npcId) {
  const hostile = contactSet(ctx, 'hostileContacts', 'hostile');
  return hostile.has(npcId) || hostile.has(npcId.replace(/^npc-/, ''));
}

function slot(site, clip, chatter, extra = {}) {
  return {
    site,
    clip,
    chatter,
    available: extra.available !== false,
    indoor: !!extra.indoor,
    mood: extra.mood || 'steady',
  };
}

// Base tables: [npc][timeSlot] -> schedule slot. Weather/raid/wanted overlay later.
const BASE = Object.freeze({
  'npc-nathan': Object.freeze({
    dawn: slot(SCHEDULE_SITES.nathanTx, 'UseRadio', 'Nathan keys the transmitter before the town wakes.'),
    day: slot(SCHEDULE_SITES.nathanTx, 'RepairTech', 'Nathan has the panel open. Rogersville talking to itself again.'),
    golden: slot(SCHEDULE_SITES.nathanTx, 'UseRadio', 'Nathan reads the afternoon net. Short answers.'),
    dusk: slot(SCHEDULE_SITES.nathanTx, 'RepairTech', 'Nathan solders by the last light. Letter stays in his shirt.'),
    night: slot(SCHEDULE_SITES.shelter, 'Rest', 'Nathan sleeps in shifts beside the set.', { indoor: true }),
  }),
  'npc-della': Object.freeze({
    dawn: slot(SCHEDULE_SITES.lastStop, 'CheckLedger', 'Della counts last night\'s chits before the coffee.', { indoor: true }),
    day: slot(SCHEDULE_SITES.lastStop, 'BartendWipe', 'Della wipes the bar. Jobs stay on the chalkboard.', { indoor: true }),
    golden: slot(SCHEDULE_SITES.lastStop, 'BartendWipe', 'Supper trade. Della decides who eats.', { indoor: true }),
    dusk: slot(SCHEDULE_SITES.lastStop, 'SitIdleTalk', 'Card games after supper. Della listens more than she talks.', { indoor: true }),
    night: slot(SCHEDULE_SITES.lastStop, 'Rest', 'Last Stop latched. Della still hears the street.', { indoor: true }),
  }),
  'npc-may-doss': Object.freeze({
    dawn: slot(SCHEDULE_SITES.pantry, 'CheckLedger', 'May Doss opens the pantry book. Every sack has a name.'),
    day: slot(SCHEDULE_SITES.pantry, 'CheckLedger', 'May weighs flour against the council list.'),
    golden: slot(SCHEDULE_SITES.townHall, 'TalkGesture', 'May argues the pantry should reach the farms.'),
    dusk: slot(SCHEDULE_SITES.pantry, 'ListenNod', 'May hears who ate and who did not.'),
    night: slot(SCHEDULE_SITES.shelter, 'Rest', 'May locks the pantry and goes home.', { indoor: true }),
  }),
  'npc-curtis-hale': Object.freeze({
    dawn: slot(SCHEDULE_SITES.patrolWest, 'PatrolLookout', 'Curtis walks the west ditch while the mist is still honest.'),
    day: slot(SCHEDULE_SITES.patrolEast, 'PatrolLookout', 'Curtis checks the east approach and the pump road.'),
    golden: slot(SCHEDULE_SITES.townHall, 'TalkGesture', 'Curtis tells the council where the patrol actually reached.'),
    dusk: slot(SCHEDULE_SITES.patrolWest, 'GuardIdle', 'Curtis holds the last light at the west gate.'),
    night: slot(SCHEDULE_SITES.patrolEast, 'GuardIdle', 'Curtis on night watch. Town sleeps behind him.'),
  }),
  'npc-leon-ward': Object.freeze({
    dawn: slot(SCHEDULE_SITES.pumps, 'RepairTech', 'Leon primes the pumps before anyone asks for water.'),
    day: slot(SCHEDULE_SITES.pumps, 'RepairTech', 'Leon keeps the pumps going. Town drinks because he does.'),
    golden: slot(SCHEDULE_SITES.redrock, 'RepairTech', 'Leon checks Redrock cans. Fuel is a rumor with a lock.'),
    dusk: slot(SCHEDULE_SITES.pumps, 'CheckLedger', 'Leon writes the pump hours in a wet notebook.'),
    night: slot(SCHEDULE_SITES.shelter, 'Rest', 'Leon sleeps near the generator in case it coughs.', { indoor: true }),
  }),
  'npc-red-hollis': Object.freeze({
    dawn: slot(SCHEDULE_SITES.relay, 'UseRadio', 'Red Hollis opens the Relay net. Names, then routes.'),
    day: slot(SCHEDULE_SITES.relay, 'CheckLedger', 'Red marks which letters actually moved.'),
    golden: slot(SCHEDULE_SITES.lastStop, 'SitIdleTalk', 'Red takes a stool at the Last Stop and hears the town.', { indoor: true }),
    dusk: slot(SCHEDULE_SITES.relay, 'UseRadio', 'Red closes the net. Unanswered calls stay on the spike.'),
    night: slot(SCHEDULE_SITES.relay, 'Rest', 'Red sleeps by the set. Couriers knock anyway.', { indoor: true }),
  }),
});

function weatherOverlay(npcId, base, weather, time) {
  if (weather === 'clear' || weather === 'mist') {
    if (weather === 'mist' && npcId === 'npc-curtis-hale' && (time === 'dawn' || time === 'night')) {
      return { ...base, clip: 'PatrolLookout', chatter: base.chatter + ' Mist hides the ditch.', mood: 'wary' };
    }
    return base;
  }
  // Rain / storm: indoor work, shorter patrols.
  if (npcId === 'npc-curtis-hale') {
    return slot(SCHEDULE_SITES.townHall, weather === 'storm' ? 'GuardIdle' : 'PatrolLookout',
      weather === 'storm' ? 'Curtis holds Town Hall. Storm took the long patrol.' : 'Curtis shortens the loop. Rain in the ditch.',
      { indoor: weather === 'storm', mood: 'wary' });
  }
  if (npcId === 'npc-leon-ward') {
    return slot(SCHEDULE_SITES.pumps, 'RepairTech',
      weather === 'storm' ? 'Leon fights the pumps in the storm. Water does not wait.' : 'Leon keeps the pumps turning in the rain.',
      { mood: 'busy' });
  }
  if (npcId === 'npc-nathan') {
    return slot(SCHEDULE_SITES.nathanTx, 'UseRadio',
      'Nathan stays on the set. Weather eats the far stations.', { indoor: true, mood: 'busy' });
  }
  if (npcId === 'npc-della') {
    return slot(SCHEDULE_SITES.lastStop, time === 'night' ? 'Rest' : 'BartendWipe',
      'Della keeps the Last Stop open. Wet coats, short tempers.', { indoor: true });
  }
  if (npcId === 'npc-may-doss') {
    return slot(SCHEDULE_SITES.pantry, 'CheckLedger',
      'May recounts dry goods. Rain finds every leak in the pantry roof.', { indoor: true });
  }
  if (npcId === 'npc-red-hollis') {
    return slot(SCHEDULE_SITES.relay, time === 'night' ? 'Rest' : 'UseRadio',
      'Red keeps the Relay indoors. Storm or not, letters still want moving.', { indoor: true });
  }
  return { ...base, indoor: true };
}

function raidOverlay(npcId, base) {
  if (npcId === 'npc-curtis-hale') {
    return slot(SCHEDULE_SITES.townHall, 'GuardIdle', 'Curtis: raid on the street. Hold the hall.', { mood: 'alert' });
  }
  if (npcId === 'npc-nathan') {
    return slot(SCHEDULE_SITES.nathanTx, 'UseRadio', 'Nathan on the raid net: doors, lights, names.', { indoor: true, mood: 'alert' });
  }
  if (npcId === 'npc-della') {
    return slot(SCHEDULE_SITES.lastStop, 'GuardIdle', 'Della bars the Last Stop. Nobody drinks through a raid.', { indoor: true, mood: 'alert' });
  }
  if (npcId === 'npc-may-doss') {
    return slot(SCHEDULE_SITES.pantry, 'GuardIdle', 'May sits on the pantry door. Food is a target.', { indoor: true, mood: 'alert' });
  }
  if (npcId === 'npc-leon-ward') {
    return slot(SCHEDULE_SITES.pumps, 'GuardIdle', 'Leon kills the yard lights and guards the pumps.', { mood: 'alert' });
  }
  if (npcId === 'npc-red-hollis') {
    return slot(SCHEDULE_SITES.relay, 'UseRadio', 'Red warns the Relay: Rogersville is in a raid.', { indoor: true, mood: 'alert' });
  }
  return { ...base, clip: 'GuardIdle', mood: 'alert' };
}

function reputationOverlay(npcId, base, wanted, standing) {
  const town = Number(standing && standing.rogersville);
  const heat = wanted >= 3 || (Number.isFinite(town) && town <= -4);
  if (!heat && wanted <= 0) return base;
  if (wanted >= 4) {
    if (npcId === 'npc-curtis-hale') {
      return slot(SCHEDULE_SITES.homeWatch, 'PatrolLookout',
        'Curtis is hunting the courier. Turner Lindsey is on the list.', { mood: 'hostile' });
    }
    if (npcId === 'npc-nathan') {
      return slot(SCHEDULE_SITES.nathanTx, 'UseRadio',
        'Nathan keeps the set open. He does not say Eli\'s name on the air.', { indoor: true, mood: 'wary' });
    }
    if (npcId === 'npc-della') {
      return slot(SCHEDULE_SITES.lastStop, 'ListenNod',
        'Della hears the bounty talk and does not join it.', { indoor: true, mood: 'wary' });
    }
    if (npcId === 'npc-may-doss') {
      return slot(SCHEDULE_SITES.pantry, 'CheckLedger',
        'May marks the courier off the supper list until the heat drops.', { indoor: true, mood: 'cold' });
    }
    if (npcId === 'npc-leon-ward') {
      return slot(SCHEDULE_SITES.pumps, 'GuardIdle',
        'Leon watches the pump road. Wanted men steal fuel.', { mood: 'wary' });
    }
    if (npcId === 'npc-red-hollis') {
      return slot(SCHEDULE_SITES.relay, 'UseRadio',
        'Red tells the Relay the Rogersville heat is real. Routes bend.', { indoor: true, mood: 'wary' });
    }
  }
  if (wanted >= 1) {
    if (npcId === 'npc-curtis-hale') {
      return { ...base, clip: 'PatrolLookout', chatter: base.chatter + ' Curtis has Eli\'s description.', mood: 'wary' };
    }
    if (npcId === 'npc-della') {
      return { ...base, chatter: 'Della: "Keep your hands where I can see them, courier."', mood: 'wary' };
    }
    if (npcId === 'npc-nathan') {
      return { ...base, clip: base.clip === 'Rest' ? 'Rest' : 'ListenNod', chatter: 'Nathan nods. He heard about the trouble.', mood: 'wary' };
    }
  }
  if (heat && wanted < 1) {
    if (npcId === 'npc-curtis-hale') {
      return { ...base, clip: 'PatrolLookout', chatter: base.chatter + ' Curtis watches the courier. Rogersville is cold to him.', mood: 'wary' };
    }
    if (npcId === 'npc-della') {
      return { ...base, chatter: 'Della: "Town\'s cold to you, courier. Keep it short."', mood: 'cold' };
    }
    if (npcId === 'npc-nathan') {
      return { ...base, clip: base.clip === 'Rest' ? 'Rest' : 'ListenNod', chatter: 'Nathan nods. Rogersville is cold to the courier.', mood: 'wary' };
    }
    if (npcId === 'npc-may-doss') {
      return { ...base, chatter: 'May Doss marks the courier off the pantry list. Town standing is cold.', mood: 'cold' };
    }
    if (npcId === 'npc-leon-ward') {
      return { ...base, chatter: 'Leon watches the pump road. Rogersville does not trust the courier.', mood: 'wary' };
    }
    if (npcId === 'npc-red-hollis') {
      return { ...base, chatter: 'Red: "Relay hears the town. Rogersville is cold to you."', mood: 'wary' };
    }
    return { ...base, mood: 'wary' };
  }
  return base;
}

function unavailable(npcId) {
  return {
    npcId,
    available: false,
    site: null,
    clip: null,
    chatter: null,
    indoor: false,
    mood: 'gone',
    time: null,
    weather: null,
    raid: false,
    wanted: 0,
  };
}

export function npcSchedule(npcId, ctx = {}) {
  const id = String(npcId || '');
  if (!SCHEDULE_NPCS.includes(id)) {
    return { ...unavailable(id), reason: 'unknown-npc' };
  }
  if (isDead(ctx, id) || isHostile(ctx, id)) return unavailable(id);

  const time = timeSlotFor(ctx.progress ?? ctx.time ?? 0);
  const weather = normalizeWeather(ctx.weather);
  const raid = !!ctx.raid;
  const wanted = clampWanted(ctx.wanted);
  const standing = ctx.factions || ctx.standing || {};

  let row = BASE[id][time];
  if (raid) row = raidOverlay(id, row);
  else row = weatherOverlay(id, row, weather, time);
  row = reputationOverlay(id, row, wanted, standing);
  if (time === 'night' && (row.indoor || row.clip === 'Rest')) return unavailable(id);

  const clip = SCHEDULE_CLIPS.includes(row.clip) && PACK_SET.has(row.clip) ? row.clip : 'Rest';
  return {
    npcId: id,
    available: true,
    site: row.site,
    clip,
    chatter: row.chatter,
    indoor: !!row.indoor,
    mood: row.mood || 'steady',
    time,
    weather,
    raid,
    wanted,
  };
}

export function allSchedules(ctx = {}) {
  const out = {};
  for (const id of SCHEDULE_NPCS) out[id] = npcSchedule(id, ctx);
  return out;
}

export function ambientChatter(ctx = {}) {
  return SCHEDULE_NPCS
    .map((id) => npcSchedule(id, ctx))
    .filter((row) => row.available && row.chatter)
    .map((row) => ({ npcId: row.npcId, chatter: row.chatter, clip: row.clip, site: row.site }));
}

export function scheduleClipNames() {
  const names = new Set();
  for (const id of SCHEDULE_NPCS) {
    for (const time of TIME_SLOTS) names.add(BASE[id][time].clip);
  }
  for (const c of SCHEDULE_CLIPS) names.add(c);
  // Overlay clips actually used:
  names.add('GuardIdle');
  names.add('PatrolLookout');
  names.add('UseRadio');
  names.add('RepairTech');
  names.add('BartendWipe');
  names.add('CheckLedger');
  names.add('ListenNod');
  names.add('SitIdleTalk');
  names.add('Rest');
  names.add('TalkGesture');
  return [...names];
}

export function assertScheduleClipsInPack() {
  const missing = scheduleClipNames().filter((name) => !PACK_SET.has(name));
  return { ok: missing.length === 0, missing };
}

// Adapter: build a schedule context from day progress + reputation slice.
export function adapterScheduleCtx(world = {}, reputation = {}) {
  return {
    progress: world.progress ?? world.time ?? 0,
    weather: world.weather || 'clear',
    raid: !!world.raid,
    day: world.day,
    wanted: reputation.wanted ?? world.wanted ?? 0,
    factions: reputation.factions || world.factions || {},
    deadContacts: reputation.deadContacts || world.deadContacts || [],
    hostileContacts: reputation.hostileContacts || world.hostileContacts || [],
  };
}

export function createTownSchedules() {
  return {
    npcs: SCHEDULE_NPCS,
    clips: SCHEDULE_CLIPS,
    slotFor: timeSlotFor,
    at: (npcId, ctx) => npcSchedule(npcId, ctx),
    all: (ctx) => allSchedules(ctx),
    chatter: (ctx) => ambientChatter(ctx),
    validateClips: () => assertScheduleClipsInPack(),
  };
}
