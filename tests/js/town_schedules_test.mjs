// Living town schedules: time, weather, raid, reputation, PACK_CLIPS.
// Run: node tests/js/town_schedules_test.mjs
import assert from 'node:assert';
import { readFileSync } from 'node:fs';
import { PACK_CLIPS } from '../../web/anim_manifest.js';
import {
  SCHEDULE_NPCS, SCHEDULE_CLIPS, TIME_SLOTS, WEATHER_KINDS, SCHEDULE_SITES,
  timeSlotFor, normalizeWeather, npcSchedule, allSchedules, ambientChatter,
  scheduleClipNames, assertScheduleClipsInPack, adapterScheduleCtx,
  createTownSchedules, NATHAN_SITE,
} from '../../web/town_schedules.js';

let n = 0;
const ok = (c, m) => { assert.ok(c, m); n++; };
const eq = (a, b, m) => { assert.deepStrictEqual(a, b, m); n++; };

eq(SCHEDULE_NPCS, [
  'npc-nathan', 'npc-della', 'npc-may-doss', 'npc-curtis-hale',
  'npc-leon-ward', 'npc-red-hollis',
]);
for (const clip of [
  'RepairTech', 'BartendWipe', 'CheckLedger', 'GuardIdle', 'PatrolLookout',
  'TalkGesture', 'ListenNod', 'SitIdleTalk', 'Rest', 'UseRadio',
]) {
  ok(SCHEDULE_CLIPS.includes(clip), 'schedule clip ' + clip);
  ok(PACK_CLIPS.includes(clip), 'PACK_CLIPS has ' + clip);
}

const packCheck = assertScheduleClipsInPack();
eq(packCheck.ok, true);
eq(packCheck.missing, []);
for (const name of scheduleClipNames()) {
  ok(PACK_CLIPS.includes(name), 'emitted clip in PACK_CLIPS: ' + name);
}

eq(timeSlotFor(0), 'dawn');
eq(timeSlotFor(0.17), 'dawn');
eq(timeSlotFor(0.18), 'day');
eq(timeSlotFor(0.5), 'golden');
eq(timeSlotFor(0.75), 'dusk');
eq(timeSlotFor(0.8), 'night');
eq(timeSlotFor(1), 'night');
eq(timeSlotFor('x'), 'dawn');
eq(normalizeWeather('STORM'), 'storm');
eq(normalizeWeather('hail'), 'clear');

const src = readFileSync(new URL('../../web/town_schedules.js', import.meta.url), 'utf8');
ok(src.includes('PACK_CLIPS'), 'reads anim_manifest PACK_CLIPS');
ok(!src.includes('three.module'), 'no three.js');

// Every awake NPC × time × weather produces a PACK_CLIPS name and chatter
for (const npc of SCHEDULE_NPCS) {
  for (const progress of [0.05, 0.3, 0.6, 0.77]) {
    for (const weather of WEATHER_KINDS) {
      const row = npcSchedule(npc, { progress, weather, raid: false, wanted: 0 });
      ok(row.available, npc + ' available');
      ok(PACK_CLIPS.includes(row.clip), npc + ' clip ' + row.clip + ' in pack');
      ok(SCHEDULE_CLIPS.includes(row.clip), npc + ' clip allowed');
      ok(row.chatter && row.chatter.length > 8, npc + ' chatter');
      ok(row.site && Number.isFinite(row.site.x) && Number.isFinite(row.site.y), npc + ' site');
      eq(row.time, timeSlotFor(progress));
    }
  }
}

// Role clips in daytime clear weather
eq(npcSchedule('npc-nathan', { progress: 0.3, weather: 'clear' }).clip, 'RepairTech');
eq(npcSchedule('npc-della', { progress: 0.3, weather: 'clear' }).clip, 'BartendWipe');
eq(npcSchedule('npc-may-doss', { progress: 0.3, weather: 'clear' }).clip, 'CheckLedger');
eq(npcSchedule('npc-curtis-hale', { progress: 0.3, weather: 'clear' }).clip, 'PatrolLookout');
eq(npcSchedule('npc-leon-ward', { progress: 0.3, weather: 'clear' }).clip, 'RepairTech');
eq(npcSchedule('npc-red-hollis', { progress: 0.05, weather: 'clear' }).clip, 'UseRadio');
eq(npcSchedule('npc-della', { progress: 0.77, weather: 'clear' }).clip, 'SitIdleTalk');
eq(npcSchedule('npc-nathan', { progress: 0.9, weather: 'clear' }).available, false, 'Nathan sleeps at night');
eq(npcSchedule('npc-curtis-hale', { progress: 0.9, weather: 'clear' }).clip, 'GuardIdle');
eq(npcSchedule('npc-may-doss', { progress: 0.6, weather: 'clear' }).clip, 'TalkGesture');
eq(npcSchedule('npc-may-doss', { progress: 0.77, weather: 'clear' }).clip, 'ListenNod');

// Night: sleeping NPCs (indoor / Rest) are hidden and silent; night watch stays out
for (const npc of ['npc-nathan', 'npc-della', 'npc-may-doss', 'npc-leon-ward', 'npc-red-hollis']) {
  const row = npcSchedule(npc, { progress: 0.9, weather: 'clear', wanted: 0 });
  eq(row.available, false, npc + ' sleeps at night');
  eq(row.clip, null, npc + ' has no night clip');
  eq(row.chatter, null, npc + ' has no night chatter');
  eq(row.site, null, npc + ' has no night site');
}
const curtisNight = npcSchedule('npc-curtis-hale', { progress: 0.9, weather: 'clear', wanted: 0 });
eq(curtisNight.available, true, 'Curtis keeps night watch');
eq(curtisNight.clip, 'GuardIdle', 'Curtis night watch clip');
ok(curtisNight.chatter && curtisNight.chatter.length > 8, 'Curtis night watch chatter');
eq(npcSchedule('npc-curtis-hale', { progress: 0.9, weather: 'storm' }).available, false,
  'Curtis shelters indoors from the storm at night');
eq(npcSchedule('npc-leon-ward', { progress: 0.9, weather: 'rain' }).available, true,
  'Leon works the pumps in night rain');
const nightChatter = ambientChatter({ progress: 0.9, weather: 'clear' });
eq(nightChatter.length, 1, 'only the night watch chatters at night');
eq(nightChatter[0].npcId, 'npc-curtis-hale', 'night chatter is Curtis');

// Nathan dawn radio, Della dawn ledger
eq(npcSchedule('npc-nathan', { progress: 0.02 }).clip, 'UseRadio');
eq(npcSchedule('npc-della', { progress: 0.02 }).clip, 'CheckLedger');

// Weather reactivity
ok(npcSchedule('npc-curtis-hale', { progress: 0.05, weather: 'mist' }).chatter.toLowerCase().includes('mist'),
  'mist changes Curtis chatter');
eq(npcSchedule('npc-curtis-hale', { progress: 0.3, weather: 'storm' }).clip, 'GuardIdle');
eq(npcSchedule('npc-nathan', { progress: 0.3, weather: 'rain' }).clip, 'UseRadio');
eq(npcSchedule('npc-leon-ward', { progress: 0.3, weather: 'storm' }).clip, 'RepairTech');
ok(npcSchedule('npc-della', { progress: 0.3, weather: 'rain' }).indoor, 'Della stays in during rain');

// Raid overrides
for (const npc of SCHEDULE_NPCS) {
  const row = npcSchedule(npc, { progress: 0.3, weather: 'clear', raid: true });
  ok(row.raid, npc + ' raid flag');
  ok(PACK_CLIPS.includes(row.clip), npc + ' raid clip in pack');
  ok(['GuardIdle', 'UseRadio'].includes(row.clip), npc + ' raid uses GuardIdle or UseRadio');
  eq(row.mood, 'alert');
}

// Reputation / wanted reactivity
const hotCurtis = npcSchedule('npc-curtis-hale', { progress: 0.3, wanted: 5 });
eq(hotCurtis.clip, 'PatrolLookout');
eq(hotCurtis.mood, 'hostile');
ok(hotCurtis.chatter.toLowerCase().includes('courier') || hotCurtis.chatter.toLowerCase().includes('turner'),
  'max wanted Curtis hunts');
const warmDella = npcSchedule('npc-della', { progress: 0.3, wanted: 2 });
ok(warmDella.chatter.toLowerCase().includes('courier') || warmDella.mood === 'wary', 'wanted Della wary');
const coldMay = npcSchedule('npc-may-doss', { progress: 0.3, wanted: 4 });
eq(coldMay.mood, 'cold');
const hostileTown = npcSchedule('npc-curtis-hale', {
  progress: 0.3, wanted: 3, factions: { rogersville: -5 },
});
ok(hostileTown.mood === 'wary' || hostileTown.mood === 'hostile' || hostileTown.clip === 'PatrolLookout',
  'low town standing keeps Curtis watchful');

// Low town standing with zero wanted still makes the street cold
const coldTownDella = npcSchedule('npc-della', { progress: 0.3, wanted: 0, factions: { rogersville: -5 } });
eq(coldTownDella.mood, 'cold');
ok(coldTownDella.chatter.toLowerCase().includes('courier') || coldTownDella.chatter.toLowerCase().includes('cold'),
  'cold town Della chatter');
const coldTownCurtis = npcSchedule('npc-curtis-hale', { progress: 0.3, wanted: 0, factions: { rogersville: -5 } });
eq(coldTownCurtis.mood, 'wary');
ok(coldTownCurtis.chatter !== npcSchedule('npc-curtis-hale', { progress: 0.3, wanted: 0 }).chatter,
  'cold town changes Curtis chatter');
eq(npcSchedule('npc-may-doss', { progress: 0.3, wanted: 0, factions: { rogersville: -4 } }).mood, 'cold');
eq(npcSchedule('npc-della', { progress: 0.3, wanted: 0, factions: { rogersville: 0 } }).mood, 'steady');

// Dead NPCs drop out of the living town
const dead = npcSchedule('npc-nathan', { progress: 0.3, deadContacts: ['npc-nathan'] });
eq(dead.available, false);
eq(dead.clip, null);
eq(npcSchedule('npc-della', { progress: 0.3, deadContacts: ['della'] }).available, false);

// Hostile contacts drop out of the living town too
const hostile = npcSchedule('npc-della', { progress: 0.3, hostileContacts: ['npc-della'] });
eq(hostile.available, false);
eq(hostile.clip, null);
eq(hostile.chatter, null);
eq(npcSchedule('npc-nathan', { progress: 0.3, hostileContacts: ['nathan'] }).available, false);
const chatterHostile = ambientChatter({ progress: 0.3, hostileContacts: ['npc-della', 'npc-nathan'] });
eq(chatterHostile.length, 4);
ok(!chatterHostile.some((r) => r.npcId === 'npc-della' || r.npcId === 'npc-nathan'),
  'hostile contacts do not chatter');
const ctxHostile = adapterScheduleCtx(
  { progress: 0.3, weather: 'clear', raid: false, day: 6 },
  { wanted: 0, hostileContacts: ['npc-curtis-hale'] },
);
eq(npcSchedule('npc-curtis-hale', ctxHostile).available, false);

const all = allSchedules({ progress: 0.3, weather: 'clear' });
eq(Object.keys(all).sort(), SCHEDULE_NPCS.slice().sort());
const chatter = ambientChatter({ progress: 0.3 });
eq(chatter.length, 6);
const chatterDead = ambientChatter({ progress: 0.3, deadContacts: SCHEDULE_NPCS.slice() });
eq(chatterDead.length, 0);

eq(npcSchedule('npc-nobody', { progress: 0.3 }).available, false);

const ctx = adapterScheduleCtx(
  { progress: 0.8, weather: 'rain', raid: true, day: 6 },
  { wanted: 4, factions: { rogersville: -3 }, deadContacts: ['npc-leon-ward'] },
);
eq(ctx.wanted, 4);
eq(ctx.raid, true);
eq(npcSchedule('npc-leon-ward', ctx).available, false);
eq(npcSchedule('npc-curtis-hale', ctx).raid, true);

const api = createTownSchedules();
eq(api.npcs.length, 6);
eq(api.validateClips().ok, true);
ok(api.at('npc-nathan', { progress: 0.2 }).clip, 'api at');
eq(api.chatter({ progress: 0.2 }).length, 6);

ok(SCHEDULE_SITES.nathanTx.label.includes('Transmitter'), 'Nathan site');
ok(Math.abs(SCHEDULE_SITES.nathanTx.x - (NATHAN_SITE.x - 2.2)) < 1e-6, 'Nathan stands 2.2 m off the transmitter post');
ok(SCHEDULE_SITES.lastStop.label.includes('Last Stop'), 'Della site');
ok(TIME_SLOTS.length === 5, 'five time slots');

console.log(`town_schedules_test: ${n} checks passed`);
