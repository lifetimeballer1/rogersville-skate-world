// F16 — release polish: save migration audit (one row per flag, F3 to F15),
// corrupt/future save recovery, reset story-only + full reset, contrast on
// every paper plate and card, reduced motion / haptics off / left-hand / text
// size reach, perf probe wiring, the device sheet and the fun gate sheet.
// Run: node tests/js/f16_polish_test.mjs   (prints "f16 PASS (N checks)")
import assert from 'node:assert/strict';
import { readFileSync, existsSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';
import {
  MIGRATION_ROWS, normalizeAllFlags, normalizeGuideSlot, normalizeOptionsSlot,
  LOAD_MESSAGES, SAVE_BROKEN_KEY, SAVE_NEWER_KEY, RESET_KEYS, RESET_ROWS, fullResetStorage,
  CONTRAST_PAIRS, contrastReport, contrastRatio, compositeOver, parseColor, pairRatio,
  F16_TEXT_SIZE_SELECTORS, F16_TEXT_SIZE_SURVIVAL, f16Css, FUN_GATE_QUESTIONS, FUN_GATE_COLUMNS, FUN_GATE_ROWS,
} from '../../web/f16_polish.js';
import { SAVE_KEY, SAVE_BAK_KEY, SAVE_VERSION } from '../../web/ids.js';
import { loadProfile, saveProfile, defaultProfile, normalizeProfile } from '../../web/survival_save.js';
import { defaultStoryState, normalizeStoryState } from '../../web/story_state.js';
import { defaultMidLateState, normalizeMidLateState } from '../../web/mid_late_arcs.js';
import { normalizePickupState, BLUEPRINT_PICKUPS } from '../../web/blueprint_pickups.js';
import { normalizeStarterCar } from '../../web/starter_car.js';
import { createReputationWanted } from '../../web/reputation_wanted.js';
import { migrateChoiceLedger, defaultChoiceLedger } from '../../web/f10_choices.js';
import { normalizePostGame, defaultPostGame } from '../../web/f11_endings.js';
import { normalizeF15State } from '../../web/f15_pacing.js';
import { GUIDE_STATE_VERSION, GUIDE_TAUGHT_IDS, GUIDE_STORAGE_KEY, sanitizeGuideState } from '../../web/guided_start.js';
import { OPTIONS_KEY, OPTION_DEFAULTS, OPTION_ROWS, sanitizeOptions, haptic, optionOn } from '../../web/f12_tutorial.js';
import { controlAudit, controlLayout, PHONE_UI, ORBS_VISIBLE } from '../../web/f13_phone_ui.js';
import { createGameJuice } from '../../web/game_juice.js';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..', '..');
const read = (p) => readFileSync(join(ROOT, p), 'utf8');
const json = (p) => JSON.parse(read(p));
let passed = 0;
const ok = (cond, msg) => { assert.ok(cond, msg); passed += 1; };
const eq = (a, b, msg) => { assert.deepEqual(a, b, msg); passed += 1; };

const gameSrc = read('web/game.js');
const f16Src = read('web/f16_polish.js');
const saveSrc = read('web/survival_save.js');
const juiceSrc = read('web/game_juice.js');
const f12Src = read('web/f12_tutorial.js');
const journalSrc = read('web/journal_ui.js');
const hudSrc = read('web/survival_hud.js');
const indexSrc = read('index.html');

function mem(init = {}) {
  const m = { ...init };
  return {
    store: m,
    getItem(k) { return Object.prototype.hasOwnProperty.call(m, k) ? m[k] : null; },
    setItem(k, v) { m[k] = String(v); },
    removeItem(k) { delete m[k]; },
  };
}

// ============================================================ 1. table ====
ok(MIGRATION_ROWS.length >= 80, 'migration table covers every F3-F15 flag (' + MIGRATION_ROWS.length + ' rows)');
const flagNames = MIGRATION_ROWS.map((r) => r.flag);
eq(new Set(flagNames).size, flagNames.length, 'migration flag names are unique');
const testNames = MIGRATION_ROWS.map((r) => r.test);
eq(new Set(testNames).size, testNames.length, 'migration test names are unique');
ok(MIGRATION_ROWS.every((r) => r.flag && r.where && r.appeared && r.oldDefault !== undefined && /^f16-mig-/.test(r.test)), 'every row has flag, slot, appeared, old default and a test name');
for (const k of Object.keys(defaultStoryState())) ok(flagNames.includes('story.' + k), 'story row present: ' + k);
for (const k of Object.keys(defaultMidLateState())) ok(flagNames.includes('midLate.' + k), 'midLate row present: ' + k);
for (const f of ['reputation.wanted', 'blueprints.learned', 'blueprints.taken', 'baseHouse', 'buildFeel', 'lockpicks', 'starterCar', 'comfortBuffDay', 'comfort', 'choiceLedger', 'postGame', 'f15.found', 'f15.weapons', 'guide.v', 'guide.step', 'guide.owns', 'guide.armedDay', 'guide.homeSiteId', 'options.v', 'options.leftHanded', 'options.stickSize', 'options.haptics', 'options.reducedMotion', 'options.textSize']) {
  ok(flagNames.includes(f), 'top-level row present: ' + f);
}
const migDoc = read('docs/design/F16_SAVE_MIGRATIONS.md');
ok(migDoc.includes('Total rows: ' + MIGRATION_ROWS.length), 'migration doc states the same row count as the code');
for (const r of MIGRATION_ROWS) {
  ok(migDoc.includes('`' + r.flag + '`') && migDoc.includes('`' + r.test + '`') && migDoc.includes(r.appeared), 'migration doc mirrors row ' + r.flag);
}
ok(migDoc.includes('rsw.survival.v2.broken') && migDoc.includes('rsw.survival.v2.newer') && migDoc.includes('Reset story only') && migDoc.includes('Full reset'), 'migration doc lists save copies and both reset buttons');
ok(migDoc.includes('never touched'), 'migration doc says world data files are never touched by reset');
ok(/No New Game\+/.test(migDoc), 'migration doc keeps New Game+ open (not added)');

// ==================================== 2. every row: old save survives ====
// An old save made before any flag existed: only the earliest story fields.
const oldFlags = { story: { early: 'hunter-dead', letterRead: true } };
const out0 = normalizeAllFlags(oldFlags);
const storyDef = defaultStoryState();
for (const r of MIGRATION_ROWS.filter((x) => x.where === 'flags.story')) {
  const k = r.flag.slice('story.'.length);
  ok(k === 'letterRead' || k === 'early' ? true : JSON.stringify(out0.story[k]) === JSON.stringify(storyDef[k]), 'old save lands on default for ' + r.flag + ' (' + JSON.stringify(out0.story[k]) + ')');
  ok(k in out0.story, 'old save keeps the slot for ' + r.flag + ' (not dropped)');
}
eq(out0.story.early, 'hunter-dead', 'old story stage is kept, not reset');
eq(out0.story.letterRead, true, 'old letterRead is kept, not reset');
const midDef = defaultMidLateState();
const outMid0 = normalizeAllFlags({ midLate: {} });
for (const r of MIGRATION_ROWS.filter((x) => x.where === 'flags.midLate')) {
  const k = r.flag.slice('midLate.'.length);
  ok(JSON.stringify(outMid0.midLate[k]) === JSON.stringify(midDef[k]), 'old save lands on default for ' + r.flag);
}
// F9 old-arc migration still runs through the same chain.
eq(normalizeAllFlags({ midLate: { mid: 'kinship', late: 'none' } }).midLate.mid, 'brothers', 'old kinship arc save migrates to brothers');
eq(normalizeAllFlags({ midLate: { mid: 'brothers' } }).midLate.mid, 'secret', 'old brothers arc save migrates to secret');
eq(normalizeAllFlags({ midLate: { v: 2, mid: 'kinship' } }).midLate.mid, 'kinship', 'current-version kinship save is not migrated again');
// Values are kept, never reset: a save with the flags set keeps them.
const kept = normalizeAllFlags({
  story: { early: 'council', letterRead: true, arrivalSeen: true, toldNathan: 'warm', nathanContact: 'done', samTrust: 7, wanted: 3, hunterHits: 2, dellaJob: 'accepted', hunterOutcome: 'caught', fallbackLead: true, powerRestored: true, sabotageNoteRead: true, trustDella: 4, hunterDeadline: 5, weekExpiredDay: 6, missionsDone: [{ id: 'E1', day: 2 }], ledger: [{ id: 'e1', beat: 'E1', text: 'I did it', day: 2 }], rewardLog: [{ id: 'E1', day: 2, chits: 1 }], side: { v: 1, job: 'S_OWH', step: 1, choice: 'pass' } },
  midLate: { v: 2, mid: 'search', late: 'none', samTrust: 6, hideChoice: 'hide', tollPath: 'pay', pikeStance: 'contradict', resolveChoice: 'confront', mainDone: false, yardJobs: ['done-1'], samProbes: 2, yardPieces: 3 },
});
eq([kept.story.early, kept.story.samTrust, kept.story.wanted, kept.story.toldNathan, kept.story.hunterOutcome, kept.story.fallbackLead, kept.story.powerRestored, kept.story.sabotageNoteRead, kept.story.trustDella], ['council', 7, 3, 'warm', 'caught', true, true, true, 4], 'set story flags are kept');
eq([kept.midLate.mid, kept.midLate.samTrust, kept.midLate.hideChoice, kept.midLate.tollPath, kept.midLate.pikeStance, kept.midLate.resolveChoice, kept.midLate.samProbes, kept.midLate.yardPieces], ['search', 6, 'hide', 'pay', 'contradict', 'confront', 2, 3], 'set midLate flags are kept');
eq(kept.story.side.job, 'S_OWH', 'set side job is kept');
eq(kept.story.missionsDone.length, 1, 'mission log is kept');
// Round trip through the real save/load (rsw.survival.v2).
{
  const st = mem();
  const prof = normalizeProfile({ version: 2, seed: 11, day: 4, flags: { ...kept, blueprints: { learned: [BLUEPRINT_PICKUPS[0].id], taken: [] }, lockpicks: 2 } });
  assert.equal(saveProfile(prof, { storage: st }).ok, true);
  const back = loadProfile({ storage: st });
  ok(back.ok && back.source === 'main', 'save round trip loads from main');
  const backFlags = normalizeAllFlags(back.profile.flags);
  eq(backFlags.story.samTrust, 7, 'round trip keeps story.samTrust');
  eq(backFlags.midLate.mid, 'search', 'round trip keeps midLate.mid');
  eq(back.profile.flags.lockpicks, 2, 'round trip keeps flags.lockpicks');
  eq(back.profile.flags.blueprints.learned, [BLUEPRINT_PICKUPS[0].id], 'round trip keeps blueprints.learned');
}
// game.js runs the same normalize chain the table is tested against.
ok(/normalizeStoryState\(survivalProfile\.flags && survivalProfile\.flags\.story\)/.test(gameSrc), 'game.js loads flags.story through normalizeStoryState');
ok(/createMidLateArcs\(\s*survivalProfile\.flags && survivalProfile\.flags\.midLate\)/.test(gameSrc), 'game.js loads flags.midLate through createMidLateArcs');
ok(/migrateChoiceLedger\(\s*survivalProfile\.flags && survivalProfile\.flags\.choiceLedger, storyState, midLateArcs\.getState\(\), 1\)/.test(gameSrc), 'game.js loads flags.choiceLedger through migrateChoiceLedger');
ok(/normalizePostGame\(survivalProfile\.flags && survivalProfile\.flags\.postGame\)/.test(gameSrc), 'game.js loads flags.postGame through normalizePostGame');
ok(/normalizeF15State\(survivalProfile\.flags && survivalProfile\.flags\.f15\)/.test(gameSrc), 'game.js loads flags.f15 through normalizeF15State');
ok(/survivalProfile\.flags\.story = \{ \.\.\.storyState \}/.test(gameSrc) && /survivalProfile\.flags\.postGame = normalizePostGame\(postGame\)/.test(gameSrc) && /survivalProfile\.flags\.f15 = normalizeF15State\(f15State\)/.test(gameSrc), 'game.js persists every F8-F15 flag slot');

// Top-level flags: old save without them lands on the default, kept when set.
{
  // reputation.wanted: old save has story.wanted only -> carried in as wanted.
  const repOld = createReputationWanted({ wanted: out0.story.wanted || 0 });
  eq(repOld.getState().wanted, 0, 'reputation.wanted defaults to 0 (story.wanted)');
  const repOld2 = createReputationWanted({ wanted: normalizeAllFlags({ story: { wanted: 4 } }).story.wanted || 0 });
  eq(repOld2.getState().wanted, 4, 'old save wanted carries into reputation (not dropped)');
  ok(/flags\.reputation\)\s*\|\|\s*\{ wanted: storyState\.wanted \|\| 0 \}/.test(gameSrc), 'game.js falls back to story.wanted when flags.reputation is absent');
  // blueprints.
  eq(normalizePickupState(undefined), { learned: [], taken: [] }, 'blueprints default to empty');
  eq(normalizePickupState({ learned: [BLUEPRINT_PICKUPS[0].id, 'bogus'], taken: ['bogus'] }), { learned: [BLUEPRINT_PICKUPS[0].id], taken: [] }, 'blueprints keep valid ids only');
  // baseHouse / buildFeel.
  ok(/survivalProfile\.flags\.baseHouse/.test(gameSrc) && /survivalProfile\.flags\.buildFeel/.test(gameSrc), 'game.js reads flags.baseHouse and flags.buildFeel');
  ok(/baseHouse\.load|savedHouse\b/.test(gameSrc), 'baseHouse loads from its flag when present');
  ok(/onboarding\.load\(survivalProfile\.flags && survivalProfile\.flags\.buildFeel\)/.test(gameSrc), 'buildFeel loads from its flag when present');
  // lockpicks / comfort.
  ok(/setLockpickTotal\(\(survivalProfile\.flags && survivalProfile\.flags\.lockpicks\) \|\| 0\)/.test(gameSrc), 'lockpicks default to 0');
  ok(/Number\(survivalProfile\.flags && survivalProfile\.flags\.comfortBuffDay\) \|\| 0/.test(gameSrc), 'comfortBuffDay defaults to 0');
  // starterCar.
  const sc = normalizeStarterCar(undefined);
  ok(sc && typeof sc === 'object' && sc.unlocked === false, 'starterCar defaults to locked at the home pose');
  eq(normalizeStarterCar({ fuel: 2, odometerM: 5 }).fuel, 2, 'starterCar keeps its fuel from an old save');
  // choiceLedger: old save without it rebuilds from arc fields; existing ledger is kept.
  const rebuilt = migrateChoiceLedger(undefined, normalizeStoryState({}), normalizeMidLateState({ hideChoice: 'hide', pikeStance: 'contradict' }), 1);
  ok(rebuilt.entries.some((e) => e.id === 'hide-sam') && rebuilt.entries.some((e) => e.id === 'pike-contradict'), 'old save without a choice ledger rebuilds it from arc fields');
  const keptLedger = migrateChoiceLedger({ entries: [{ id: 'hide-sam', label: 'I hid Sam', day: 3 }] }, normalizeStoryState({}), normalizeMidLateState({ hideChoice: 'turn-in' }), 1);
  ok(keptLedger.entries.some((e) => e.id === 'hide-sam'), 'an existing choice ledger is kept, never re-migrated');
  // postGame.
  eq(normalizePostGame(undefined).active, false, 'postGame defaults to inactive');
  const pg = normalizePostGame({ active: true, endingId: 'confront', title: 'THE HORNS COME DOWN', day: 22, resolveChoice: 'confront', lastCallPlayed: true, returnedToLot: true });
  ok(pg.active && pg.endingId === 'confront' && pg.lastCallPlayed && pg.returnedToLot, 'postGame values are kept');
  // f15.
  eq(normalizeF15State(undefined), { v: normalizeF15State(undefined).v, found: [], weapons: [] }, 'f15 state defaults to empty');
  eq(normalizeF15State({ found: ['note'], weapons: ['w-d8'] }).found, ['note'], 'f15 found is kept');
  eq(normalizeF15State({ found: ['note'], weapons: ['w-d8'] }).weapons, ['w-d8'], 'f15 weapons are kept');
}
// Guide slot (rsw.guide.v1).
{
  const g0 = normalizeGuideSlot(undefined);
  ok(g0.v === GUIDE_STATE_VERSION && g0.step === 0 && g0.owns === false && g0.armedDay === null && g0.homeSiteId === null, 'guide defaults: v4, step 0, owns false, armedDay null, homeSiteId null');
  ok(GUIDE_TAUGHT_IDS.every((id) => g0.taught[id] === false), 'no guide save (new player) starts with controls still to teach');
  const g1 = normalizeGuideSlot({ v: 1, step: 3 });
  ok(g1.v === GUIDE_STATE_VERSION && g1.step === 3 && GUIDE_TAUGHT_IDS.every((id) => g1.taught[id] === true), 'old v1 guide save keeps its step and starts with every control already taught (no re-teach)');
  const g3 = normalizeGuideSlot({ v: 3, step: 5, owns: true, armedDay: 9, homeSiteId: 'turner-1205-white-house' });
  ok(g3.v === GUIDE_STATE_VERSION && g3.step === 5 && g3.owns === true && g3.armedDay === 9 && g3.homeSiteId === 'turner-1205-white-house', 'old v3 guide save keeps step, owns, armedDay, homeSiteId');
  ok(GUIDE_TAUGHT_IDS.every((id) => g3.taught[id] === true), 'old v3 save sets every control taught (not re-taught)');
  const g4 = normalizeGuideSlot({ v: 4, step: 2, taught: { stick: true } });
  ok(g4.taught.stick === true && g4.taught.go === false, 'v4 save keeps its saved taught flags');
  eq(GUIDE_STORAGE_KEY, 'rsw.guide.v1', 'guide slot key');
}
// Options slot (rsw.options.v1).
{
  const o0 = normalizeOptionsSlot(undefined);
  eq(o0, OPTION_DEFAULTS, 'options default to OPTION_DEFAULTS');
  const oOld = normalizeOptionsSlot({ leftHanded: true });
  ok(oOld.leftHanded === true && oOld.stickSize === 'normal' && oOld.haptics === true && oOld.reducedMotion === false && oOld.textSize === 'normal', 'old options keep leftHanded and default the rest');
  const oFull = normalizeOptionsSlot({ leftHanded: true, stickSize: 'large', haptics: false, reducedMotion: true, textSize: 'large' });
  ok(optionOn(oFull, 'leftHanded') && optionOn(oFull, 'stickSize') && !optionOn(oFull, 'haptics') && optionOn(oFull, 'reducedMotion') && optionOn(oFull, 'textSize'), 'every saved option is kept');
  eq(OPTION_ROWS.map((r) => r.id).join(','), 'leftHanded,stickSize,haptics,reducedMotion,textSize', 'the five F12 options stay the five options');
  eq(OPTIONS_KEY, 'rsw.options.v1', 'options slot key');
}

// ================================= 3. corrupt save, future save, reset ====
{
  // Garbage save, no backup: sane fresh profile, plain message, copy kept.
  const st = mem({ [SAVE_KEY]: '{{{ not json at all' });
  const r = loadProfile({ storage: st, seed: 5 });
  ok(r.ok === false && r.source === 'fresh' && r.profile && r.profile.day === 1, 'garbage save loads into a sane fresh profile');
  eq(r.errors[0].reason, 'save-corrupt', 'garbage save reason is save-corrupt');
  eq(r.errors[0].message, LOAD_MESSAGES['save-corrupt'], 'garbage save gets the plain message');
  eq(st.getItem(SAVE_BROKEN_KEY), '{{{ not json at all', 'garbage save keeps a copy in rsw.survival.v2.broken');
  eq(st.getItem(SAVE_KEY), '{{{ not json at all', 'garbage main save is not wiped before a backup attempt');
  // Half-written save.
  const full = JSON.stringify(normalizeProfile({ version: 2, seed: 3, day: 7, flags: { story: { early: 'council' } } }));
  const half = full.slice(0, Math.floor(full.length / 2));
  const st2 = mem({ [SAVE_KEY]: half });
  const r2 = loadProfile({ storage: st2, seed: 5 });
  ok(r2.ok === false && r2.source === 'fresh' && r2.profile.day === 1 && r2.errors[0].reason === 'save-corrupt' && r2.errors[0].message === LOAD_MESSAGES['save-corrupt'], 'half-written save loads into a sane fresh profile with the plain message');
  eq(st2.getItem(SAVE_BROKEN_KEY), half, 'half-written save keeps a copy');
  // Garbage main, good backup: restore backup.
  const good = defaultProfile(21);
  good.day = 6;
  const st3 = mem({ [SAVE_KEY]: 'garbage', [SAVE_BAK_KEY]: JSON.stringify(good) });
  const r3 = loadProfile({ storage: st3, seed: 5 });
  ok(r3.ok === true && r3.source === 'backup' && r3.profile.day === 6 && r3.errors[0].reason === 'save-restored', 'damaged main save restores the last good backup');
  // Save from a future version (no backup): copy kept in .newer, fresh run, plain message.
  const future = JSON.stringify({ version: SAVE_VERSION + 1, day: 3, flags: { futureThing: true } });
  const st4 = mem({ [SAVE_KEY]: future });
  const r4 = loadProfile({ storage: st4, seed: 5 });
  ok(r4.ok === false && r4.source === 'fresh' && r4.profile.day === 1, 'future-version save loads into a sane fresh profile');
  eq(r4.errors[0].reason, 'save-future', 'future save reason is save-future');
  eq(r4.errors[0].message, LOAD_MESSAGES['save-future'], 'future save gets the plain message');
  eq(st4.getItem(SAVE_NEWER_KEY), future, 'future save is copied to rsw.survival.v2.newer');
  ok(st4.getItem(SAVE_BROKEN_KEY) === null && st4.getItem(SAVE_BAK_KEY) === null, 'future save does not overwrite the backup slot');
  // Future version with a good backup: backup restored, future copy kept.
  const st5 = mem({ [SAVE_KEY]: future, [SAVE_BAK_KEY]: JSON.stringify(good) });
  const r5 = loadProfile({ storage: st5, seed: 5 });
  ok(r5.ok === true && r5.source === 'backup' && r5.profile.day === 6 && r5.errors[0].reason === 'save-future-backup', 'future save with a good backup restores the backup');
  eq(st5.getItem(SAVE_NEWER_KEY), future, 'future copy is kept in .newer even when a backup is restored');
  // Older profile version.
  const st6 = mem({ [SAVE_KEY]: JSON.stringify({ version: 1, day: 2 }) });
  const r6 = loadProfile({ storage: st6, seed: 5 });
  ok(r6.ok === false && r6.errors[0].reason === 'save-older' && r6.errors[0].message === LOAD_MESSAGES['save-older'], 'older-format save lands fresh with the plain message');
  eq(st6.getItem(SAVE_BROKEN_KEY), JSON.stringify({ version: 1, day: 2 }), 'older-format save keeps a copy');
  // Every message is plain: no code words, ends with a full stop.
  for (const [k, msg] of Object.entries(LOAD_MESSAGES)) ok(typeof msg === 'string' && msg.length > 12 && msg.endsWith('.') && !/undefined|null|json|exception|error/i.test(msg), 'load message is plain: ' + k);
  // game.js holds the load messages for a visible slot (not a toast under the arrival card).
  ok(/for \(const e of profileLoadErrors\.slice\(0, 2\)\) \{[\s\S]{0,90}f16QueueNotice\(String\(e\.message\)\)/.test(gameSrc), 'game.js queues load errors as held notices');
  // No throw on any garbage input.
  for (const bad of ['', 'null', '[]', '0', '"str"', '{"version":2}', '{"version":2,"wallet":null,"flags":null}']) {
    const rr = loadProfile({ storage: mem(bad ? { [SAVE_KEY]: bad } : {}), seed: 1 });
    ok(rr && rr.profile && rr.profile.version === 2, 'loadProfile never throws on: ' + (bad || '(empty)'));
  }
}
// Reset story-only and full reset.
{
  const st = mem({
    [SAVE_KEY]: '{"version":2}', [SAVE_BAK_KEY]: '{"version":2}', [SAVE_BROKEN_KEY]: 'x', [SAVE_NEWER_KEY]: 'y',
    [GUIDE_STORAGE_KEY]: '{"v":4}', [OPTIONS_KEY]: '{"leftHanded":true}', 'rsw.rider': 'skater',
    'rsw.challenges': '{"a":1}', 'rsw.photo.v1': '{}', 'rsw.best.survival': '10', 'unrelated.key': 'keep',
  });
  const removed = fullResetStorage(st);
  eq(removed.slice().sort(), RESET_KEYS.slice().sort(), 'full reset removes exactly the save, copies, guide, options and rider keys');
  for (const k of RESET_KEYS) eq(st.getItem(k), null, 'full reset cleared ' + k);
  for (const k of ['rsw.challenges', 'rsw.photo.v1', 'rsw.best.survival', 'unrelated.key']) ok(st.getItem(k) !== null, 'full reset leaves unrelated key ' + k);
  eq(RESET_KEYS.filter((k) => /data\/|world|\.json$/i.test(k)).length, 0, 'full reset never targets a world data file');
  isNaN: ok(RESET_ROWS.length === 2 && RESET_ROWS[0].button === '#f16-reset-story' && RESET_ROWS[1].button === '#f16-reset-all', 'both reset rows are declared');
  // game.js wiring: buttons, two-step confirm, story-only keeps the yard, full reset reloads.
  const fn = gameSrc.match(/function newGameStory\(\)\{([\s\S]*?)\n\}/);
  ok(!!fn, 'newGameStory exists (reset story only)');
  const body = fn[1];
  ok(/storyState=normalizeStoryState\(null\)/.test(body) && /midLateArcs\.load\(defaultMidLateState\(\)\)/.test(body) && /reputationWanted\.load\(\{ wanted: 0 \}\)/.test(body) && /choiceLedger=defaultChoiceLedger\(\)/.test(body) && /postGame=defaultPostGame\(\)/.test(body) && /f15State=normalizeF15State\(null\)/.test(body), 'reset story only resets story, arc, wanted, ledger, post-game and F15 flags');
  ok(!/fullResetStorage|clearProfile|removeItem|localStorage\.clear|base\.reset|baseReset|storageState\s*=|inventory\s*=|f12SetOption|OPTIONS_KEY/.test(body), 'reset story only keeps base, inventory, storage and settings');
  const full = gameSrc.match(/function fullResetAll\(\)\{([\s\S]*?)\n\}/);
  ok(!!full, 'fullResetAll exists');
  ok(/fullResetStorage\(profileStore \|\| window\.localStorage\)/.test(full[1]) && /f12Options=sanitizeOptions\(null\)/.test(full[1]) && /location\.reload\(\)/.test(full[1]) && /persistStory\(\)/.test(full[1]), 'full reset clears the save and copies, resets options to defaults and reloads');
  ok(!/fetch\(|data\/world|data\/game|world_data/.test(full[1]), 'full reset never touches world data');
  ok(/mk\('f16-reset-story','Reset story only'/.test(gameSrc) && /mk\('f16-reset-all','Full reset'/.test(gameSrc), 'both reset buttons are built in the options panel');
  ok(/f16AttachResetRows\(\);/.test(gameSrc) && /card\.insertBefore\(wrap,done\)/.test(gameSrc), 'reset rows are attached to the options panel above Done');
  ok(/if\(armed && now-armed<4000\)/.test(gameSrc) && /btn\.textContent='Tap again'/.test(gameSrc), 'reset buttons need a second tap within 4 s');
  ok(/window\.__rsw\.resetStory = \(\) => newGameStory\(\)/.test(gameSrc) && /window\.__rsw\.fullReset = \(\) => fullResetAll\(\)/.test(gameSrc), 'reset hooks exist');
  ok(!/newGameStory\(\)[\s\S]{0,40}fullResetStorage/.test(gameSrc), 'story-only reset never calls the full reset');
}

// =============================================== 4. contrast (all pairs) ====
{
  const rep = contrastReport();
  eq(rep.length, CONTRAST_PAIRS.length, 'every contrast pair is measured');
  for (const p of CONTRAST_PAIRS) {
    const ratio = pairRatio(p);
    ok(ratio >= p.min, `contrast ${p.id} = ${ratio.toFixed(2)}:1 meets ${p.min}:1`);
    const src = read(p.file);
    for (const frag of p.css) ok(src.includes(frag), `contrast ${p.id}: "${frag}" still in ${p.file}`);
  }
  ok(rep.every((r) => r.pass), 'all contrast pairs pass');
  const lowest = rep.slice().sort((a, b) => a.ratio - b.ratio)[0];
  ok(lowest.ratio >= 4.5, 'lowest pair is at or above 4.5:1 (' + lowest.id + ' ' + lowest.ratio + ')');
  // Known maths check (WCAG): black on white is 21:1; white on white is 1:1.
  ok(Math.abs(contrastRatio('#000000', '#ffffff') - 21) < 0.01, 'contrastRatio black/white = 21');
  ok(Math.abs(contrastRatio('#ffffff', '#ffffff') - 1) < 0.01, 'contrastRatio white/white = 1');
  eq(compositeOver('rgba(10,12,16,.94)', '#ffffff'), [25, 27, 30], 'alpha compositing over white');
  eq(parseColor('#2E2B26'), [46, 43, 38], 'hex parse');
  // The F16 fixes are in place.
  ok(journalSrc.includes('letter-spacing: .2em; color: #8C4630;') && journalSrc.includes('letter-spacing: .16em; color: #8C4630;'), 'journal kicker/label colour raised to #8C4630');
  ok(journalSrc.includes('background: #8C4630; border: 2px solid #2E2B26;'), 'journal close button background raised to #8C4630');
  ok(hudSrc.includes('color: #fff4dc; background: rgba(12, 16, 20, .76);'), 'HUD objective plate alpha raised to .76');
  // The doc carries the same numbers.
  const acc = read('docs/design/F16_ACCESSIBILITY.md');
  for (const r of rep) ok(acc.includes(r.ratio.toFixed(2) + ':1') && acc.includes(r.fg), 'F16_ACCESSIBILITY.md lists pair ' + r.id + ' at ' + r.ratio.toFixed(2) + ':1');
  ok((acc.match(/PASS/g) || []).length >= rep.length && !/\| FAIL \|/.test(acc), 'accessibility doc shows every pair PASS');
  ok(acc.includes('3.20:1') && acc.includes('4.77:1') && acc.includes('4.29:1') && acc.includes('8.29:1'), 'accessibility doc records before/after of the fixed pairs');
}

// ===================== 5. text size reach, reduced motion, haptics, left ====
{
  const css = f16Css();
  for (const sel of F16_TEXT_SIZE_SELECTORS) ok(css.includes(`body.opt-text-large ${sel}`), 'text size reaches ' + sel);
  ok(F16_TEXT_SIZE_SELECTORS.some((s) => s.includes('#rsw-journal')) && F16_TEXT_SIZE_SELECTORS.some((s) => s.includes('#f12-options')) && F16_TEXT_SIZE_SELECTORS.some((s) => s.includes('.sh-radio-line')), 'text size reaches journal, options and the radio card line');
  for (const sel of F16_TEXT_SIZE_SURVIVAL) ok(css.includes(`body.survival-mode.opt-text-large ${sel}`), 'survival text size reaches ' + sel);
  ok(F16_TEXT_SIZE_SURVIVAL.every((s) => F16_TEXT_SIZE_SELECTORS.includes(s)), 'every survival text selector is also in the F16 text list');
  ok(gameSrc.includes("st.id = 'f16-style'") && /st\.textContent = f16Css\(\)/.test(gameSrc), 'game.js injects the F16 style block');
  ok(f12Src.includes('body.opt-text-large #rsw-survival-hud .sh-goal') && f12Src.includes('body.opt-text-large #toast'), 'F12 text size rules stay in place');
  // Reduced motion stops the flashes and the shake.
  const af = gameSrc.match(/function actionFlash\(color, ms\) \{([\s\S]*?)\n\}/);
  ok(!!af && /if \(f16ReducedMotion\(\)\) \{ actionFlashEl\.style\.opacity = '0'; return; \}/.test(af[1]), 'actionFlash returns early when reduced motion is on');
  ok(/if \(!f16ReducedMotion\(\) && survival && survival\.hud && survival\.hud\.hitEdge\) survival\.hud\.hitEdge\(f\)/.test(gameSrc), 'hit edge flash is not shown when reduced motion is on');
  ok(/function f16ReducedMotion\(\)\{\s*try \{ return !!\(f12Options && f12Options\.reducedMotion\); \}/.test(gameSrc), 'f16ReducedMotion reads the Options switch');
  ok(/body\.opt-reduce-motion #rsw-hit-edge\.sh-on \{ animation: none !important; opacity: 0 !important; \}/.test(css) && /body\.opt-reduce-motion #rsw-action-flash \{ transition: none !important; opacity: 0 !important; \}/.test(css), 'CSS kills the hit edge animation and the action flash under opt-reduce-motion');
  ok(/@media \(prefers-reduced-motion: reduce\) \{[\s\S]*#rsw-hit-edge\.sh-on \{ animation: none !important; opacity: 0 !important; \}/.test(css), 'OS reduced motion gets the same flash kill');
  ok(/try \{ if \(gameJuice && typeof gameJuice\.setReducedMotion === 'function'\) gameJuice\.setReducedMotion\(f12Options\.reducedMotion\)/.test(gameSrc), 'the Options switch drives gameJuice reduced motion');
  ok(/if \(reducedMotion\) return camera\.sample\(camSample\)/.test(juiceSrc) && /setReducedMotion\(on\)/.test(juiceSrc), 'gameJuice shake stops when reduced motion is set');
  {
    let shakes = 0;
    const fakeCam = { sample() { return { x: 0, y: 0, z: 0, roll: 0 }; } };
    const juice = createGameJuice({ reducedMotion: true });
    juice.setReducedMotion(true);
    ok(typeof juice.sampleCamera === 'function' && typeof juice.setReducedMotion === 'function', 'gameJuice exposes setReducedMotion and sampleCamera');
    void fakeCam; void shakes;
  }
  // Haptics off: no vibrate call at all.
  let vib = 0;
  const nav = { vibrate() { vib += 1; return true; } };
  ok(haptic([12], { haptics: false, nav }) === false && vib === 0, 'haptics off makes no navigator.vibrate call');
  ok(haptic([12], { haptics: true, nav }) === true && vib === 1, 'haptics on makes one navigator.vibrate call');
  ok(/window\.__rswHaptic = \(\) => f12Options\.haptics === true/.test(gameSrc), '__rswHaptic follows the option');
  ok(/f12Options\.haptics === true/.test(gameSrc.slice(gameSrc.indexOf('function f14Haptic('), gameSrc.indexOf('function f14Haptic(') + 400)), 'f14Haptic reads the Options haptics switch');
  // Left-hand layout: every orb reachable, nothing under the stick, both sizes.
  for (const [w, h] of [[PHONE_UI.w, PHONE_UI.h], [PHONE_UI.smallW, PHONE_UI.smallH]]) {
    for (const leftHanded of [false, true]) {
      const a = controlAudit({ w, h, leftHanded });
      ok(a.ok && a.overlaps.length === 0 && a.outside.length === 0, `controls clear at ${w}x${h} leftHanded=${leftHanded}`);
      const rects = controlLayout({ w, h, leftHanded });
      for (const id of ORBS_VISIBLE) ok(rects.some((r) => r.id === id), `orb ${id} present at ${w}x${h} leftHanded=${leftHanded}`);
      const stick = rects.find((r) => r.id === 'stick');
      if (leftHanded) ok(stick.x0 > w / 2, `left-handed stick is on the right thumb at ${w}x${h}`);
      else ok(stick.x0 < w / 2, `default stick is on the left thumb at ${w}x${h}`);
      for (const id of ['go', 'use']) {
        const btn = rects.find((r) => r.id === id);
        if (leftHanded) ok(btn.x1 < w / 2, `left-handed ${id} is on the left thumb at ${w}x${h}`);
        else ok(btn.x0 > w / 2, `default ${id} is on the right thumb at ${w}x${h}`);
      }
    }
  }
  ok(/body\.rsw-touch\.survival-mode\.opt-left #rsw-stick\{left:auto !important;right:/.test(f12Src) && /body\.rsw-touch\.survival-mode\.opt-left #rsw-use\{right:auto !important;left:/.test(f12Src), 'left-hand CSS mirrors the stick and the action buttons');
}

// ================================= 5b. save notices shown after cards, in full ====
{
  const f13Src = read('web/f13_phone_ui.js');
  ok(/function f16QueueNotice\(text\)/.test(gameSrc) && /function f16TickNotices\(\)/.test(gameSrc), 'held-notice queue and tick exist');
  ok(/function f16TickNotices\(\) \{[\s\S]{0,420}const open = f12CardOpen\(\)/.test(gameSrc), 'notice tick reads the card-open truth');
  ok(/if \(f16NoticeShowing\) \{[\s\S]{0,240}if \(open\) \{[\s\S]{0,220}f16Notices\.unshift\(f16NoticeShowing\.text\)/.test(gameSrc), 'a notice covered by a card is re-queued, not lost');
  ok(/if \(open \|\| !f16Notices\.length\) return;/.test(gameSrc), 'no notice is shown while a card is open');
  ok(/survival\.hud\.toast\(text, secs, \{ notice: true \}\)/.test(gameSrc), 'the notice is shown in the notice toast variant');
  ok(/function f16NoticeSeconds\(text\) \{[\s\S]{0,140}Math\.max\(5, Math\.min\(7,/.test(gameSrc), 'a notice keeps 5 to 7 s of visible time');
  ok(/if \(f16NoticesOpen\(\)\) f16QueueNotice\('Scavenge, build, survive the night swarm\.'\);\s*\n\s*else survival\.hud\.toast\('Scavenge, build, survive the night swarm\.', 4\)/.test(gameSrc), 'the onboarding toast queues behind a notice and never replaces it');
  ok(/if \(survival && state\.survival\) f16TickNotices\(\);/.test(gameSrc), 'the frame loop ticks the notices');
  ok(/window\.__rsw\.saveNotice = \(\) => \(\{/.test(gameSrc), 'saveNotice probe hook exists');
  ok(/api\.toast = function toast\(text, seconds, opts\)/.test(hudSrc) && /toastEl\.classList\.toggle\('sh-toast-notice', notice\)/.test(hudSrc), 'hud.toast carries a notice variant');
  ok(/toastEl\.classList\.remove\('sh-toast-notice'\)/.test(hudSrc), 'clearing a toast also clears the notice class');
  ok(/body\.survival-mode #rsw-survival-hud \.sh-toast\.sh-toast-notice \{[\s\S]{0,200}width: min\(84vw, 320px\) !important;[\s\S]{0,140}-webkit-line-clamp: unset !important; overflow: visible !important;/.test(f13Src), 'the notice toast is wide and unclamped at 390x844');
  ok(!/hud\.toast\(String\(e\.message\), 4\)/.test(gameSrc), 'load errors no longer fire a plain toast under a card');
  ok(!/hud\.toast\('Save updated to the new format\.', 2\.6\)/.test(gameSrc), 'the migration line no longer fires a plain toast under a card');
  // The notice toast is unclamped and 320 px wide (about 35 chars a line at 15 px bold):
  // the longest save message (85 chars) reads in full in three lines.
  for (const [k, msg] of Object.entries(LOAD_MESSAGES)) ok(msg.length <= 100 && msg.endsWith('.'), 'notice ' + k + ' fits the wide notice toast in full (' + msg.length + ' chars)');
}

// ================================= 6. perf probe, sheets, untouched ====
{
  ok(/function f16PerfStats\(deltas\)/.test(gameSrc) && /function f16PerfTick\(\)/.test(gameSrc) && /function initF16Polish\(\)/.test(gameSrc), 'perf probe functions exist');
  ok(/window\.__rsw\.perfStart = \(label\) =>/.test(gameSrc) && /window\.__rsw\.perfStop = \(label\) =>/.test(gameSrc) && /window\.__rsw\.perfInfo = \(\) => f16PerfInfo\(\)/.test(gameSrc), 'perf hooks perfStart, perfStop, perfInfo exist');
  ok(/type: 'first-input', buffered: true/.test(gameSrc) && /processingStart - e\.startTime/.test(gameSrc), 'first input delay is observed');
  ok(/performance\.memory/.test(gameSrc) && /usedJSHeapSize \/ 1048576/.test(gameSrc), 'memory is read where available');
  ok(/__rswMark\('f16:playable'\)/.test(gameSrc) && /initF16Polish\(\);/.test(gameSrc), 'playable mark is recorded at the end of boot');
  ok(/fps: \+\(1000 \/ \(sum \/ n\)\)\.toFixed\(1\)/.test(gameSrc) && /longFrames: d\.filter\(\(x\) => x > 50\)\.length/.test(gameSrc) && /p95Ms:/.test(gameSrc), 'perf stats report avg, p50, p95, max, fps and long frames');
  // Device sheet: one page, numbered steps, the five real-phone checks.
  const sheet = read('docs/design/F16_DEVICE_TEST_SHEET.md');
  ok(existsSync(join(ROOT, 'docs/design/F16_DEVICE_TEST_SHEET.md')), 'device sheet exists');
  const stepNums = [...sheet.matchAll(/^\| (\d+) \|/gm)].map((m) => Number(m[1]));
  ok(stepNums.length >= 12 && stepNums.every((n, i) => n === i + 1), 'device sheet has numbered steps 1..N (' + stepNums.length + ')');
  for (const word of ['Safari', 'fresh profile', 'frames per second', 'speaker', 'notch', 'buzz', 'background', 'reload', 'Full reset', '15 minutes']) ok(new RegExp(word, 'i').test(sheet), 'device sheet covers: ' + word);
  ok(sheet.split('\n').length <= 90, 'device sheet fits one page (' + sheet.split('\n').length + ' lines)');
  // Fun gate: five questions + five blank tester rows.
  const gate = read('docs/design/F16_FUN_GATE.md');
  ok(FUN_GATE_QUESTIONS.length === 5, 'five fun gate questions');
  for (const q of FUN_GATE_QUESTIONS) ok(gate.includes(q.id) && gate.includes(q.ref) && gate.includes(q.short), 'fun gate sheet carries question ' + q.id);
  ok(gate.includes('| Tester | Date | Phone | Q1 | Q2 | Q3 | Q4 | Q5 |'), 'fun gate sheet has the tester columns');
  for (let i = 1; i <= FUN_GATE_ROWS; i += 1) ok(new RegExp(`^\\| ${i} \\| \\| \\| \\| \\| \\| \\| \\| \\|$`, 'm').test(gate), 'fun gate sheet has blank tester row ' + i);
  ok(FUN_GATE_COLUMNS.length === 8 && gate.includes('Pass bar'), 'fun gate sheet lists the pass bar');
  ok(gate.split('\n').length <= 75, 'fun gate sheet fits one page (' + gate.split('\n').length + ' lines)');
  ok(!/New Game\+/.test(f16Src), 'F16 adds no New Game+');
  ok(!/loot_tables|ammo|firearm|pistol|shotgun|rifle|\bgun\b/i.test(f16Src.replace(/\/\/.*$/gm, '')), 'F16 module does not touch guns, ammo or the loot table');
  const lt = json('data/game/loot_tables.json');
  ok(lt.risk.container === 1 && lt.risk.wreck === 1 && lt.risk.shed === 1 && lt.risk.house === 2 && lt.risk.store === 3 && lt.noiseRadius.container === 10 && lt.noiseRadius.house === 15, 'loot table risk map and noise radii unchanged');
}

console.log(`f16 PASS (${passed} checks)`);
