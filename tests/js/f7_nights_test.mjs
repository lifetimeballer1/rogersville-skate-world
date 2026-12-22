// F7 nights, raids and the ten days: night kinds (Hallow early, raider mid,
// Shepherd on the deadline night), dusk warning (one action), three-line dawn
// report (+ banked), day-10 homestead card (once), day lengths, barricade and
// fence raid stops, kills counted, deadline never a game over.
//
// Run: node tests/js/f7_nights_test.mjs   (prints "f7 PASS (N checks)")
import assert from 'node:assert/strict';
import { readFileSync, existsSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';
import * as THREE from '../../web/three.module.js';
import {
  NIGHT_KINDS, nightKindFor, kindWord, kindOne, nightSpawnPlan, goldenWarning, duskWarning,
  dawnReportLines, homesteadCard, HOMESTEAD_DAY, HOMESTEAD_FLAG, HOMESTEAD_TITLE, HOMESTEAD_LINES,
  SHEPHERD_NIGHT_LINE,
} from '../../web/f7_nights.js';
import { NIGHT_RAMP, nightProfile } from '../../web/night_ramp.js';
import { dayLengthFor, DAY_TABLE } from '../../web/day_cycle.js';
import { WEEK_UP_LINE, advanceEarlyStory, defaultStoryState } from '../../web/story_state.js';
import { createNightRaid } from '../../web/night_raid.js';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..', '..');
const read = (p) => readFileSync(join(ROOT, p), 'utf8');
const gameSrc = read('web/game.js');
const raidSrc = read('web/night_raid.js');
const rampSrc = read('web/night_ramp.js');
const storySrc = read('web/story_state.js');
const f7Src = read('web/f7_nights.js');

let passed = 0;
const ok = (cond, msg) => { assert.ok(cond, msg); passed += 1; };

// 1. Enemy kinds in the normal night spawns.
ok(NIGHT_KINDS.hallow && NIGHT_KINDS.raider && NIGHT_KINDS.shepherd, 'three enemy kinds exist: Hallow, raider, Shepherd');
ok(nightKindFor(1) === 'hallow' && nightKindFor(2) === 'hallow' && nightKindFor(3) === 'hallow', 'Hallow early: nights 1-3');
ok(nightKindFor(4) === 'raider' && nightKindFor(7) === 'raider' && nightKindFor(9) === 'raider', 'raider mid: nights 4-9');
ok(nightKindFor(7, { deadlineNight: 7 }) === 'shepherd', 'Shepherd on the deadline night');
ok(nightKindFor(6, { deadlineNight: 7 }) !== 'shepherd' && nightKindFor(8, { deadlineNight: 7 }) !== 'shepherd', 'Shepherd only on the deadline night');
ok(kindWord('raider') === 'Raiders' && kindOne('shepherd') === 'Shepherd' && kindWord('hallow') === 'Hallow', 'kind words');

const p1 = nightSpawnPlan(1, { ramp: nightProfile(1) });
ok(p1.kind === 'hallow' && p1.wave === 1 && p1.passive === true && p1.maxHits === 2, 'night 1 plan: one passive Hallow, two bumps');
ok(p1.hitDamage <= 4 && p1.walkSpeed < 1 && p1.interval >= 2, 'night 1 Hallow is slow and small: ' + JSON.stringify(p1));
ok(p1.hitDamage * p1.maxHits < 20, 'night 1 bumps cannot break a day-1 barricade');
const ps = nightSpawnPlan(7, { deadlineNight: 7, ramp: { raidCount: 2 } });
ok(ps.kind === 'shepherd' && ps.wave === 2 && ps.leaveIfLit === true && !ps.passive, 'deadline night plan: Shepherds, leave if the yard is lit');
const pr = nightSpawnPlan(4, { ramp: { raidCount: 1 } });
ok(pr.kind === 'raider' && pr.wave === 1 && !pr.passive && !pr.maxHits, 'night 4 plan: one raider');

// 2. Dusk warning names ONE action.
const d1 = duskWarning(1, { barricaded: false, lit: false });
ok(d1.includes('one slow Hallow') && d1.includes('Barricade the front door.') && !d1.includes('Light the yard'), 'night 1 dusk, no barricade: barricade the door');
const d1b = duskWarning(1, { barricaded: true, lit: false });
ok(d1b.includes('Light the yard: one campfire.') && !d1b.includes('Barricade the front door'), 'night 1 dusk, barricaded: light the yard');
const d1c = duskWarning(1, { barricaded: true, lit: true });
ok(d1c.includes('ready') && !d1c.includes('Barricade the front door') && !d1c.includes('Light the yard'), 'night 1 dusk, both ready: stay in or sleep');
const dsh = duskWarning(5, { barricaded: true, lit: true, deadlineNight: 5 });
ok(dsh.includes('Shepherds ride the ridge tonight') && dsh.includes('Stay in or sleep'), 'Shepherd dusk names the night and one action');
const dr = duskWarning(6, { barricaded: false, lit: true, raidCount: 2 });
ok(dr.includes('2 raiders') && dr.includes('Barricade the front door.'), 'raider dusk names the count and one action');
ok(goldenWarning(1, {}).includes('slow Hallow') && goldenWarning(1, {}).includes('Place a bed'), 'golden warning: what tonight is + bed');
ok(goldenWarning(4, { barricaded: true, lit: false, hasBed: true, raidCount: 1 }).includes('Light the yard'), 'golden raider warning names the one missing action');

// 3. Dawn report: three short lines + banked.
const r0 = dawnReportLines({ kind: 'raider', reason: 'held', damaged: [], kills: 0 });
ok(r0.length === 3, 'no banked: exactly three lines');
ok(r0[0] === 'Held: the raiders left at dawn.', 'line 1: what held — ' + r0[0]);
ok(r0[1] === 'Broke: nothing.', 'line 2: what broke — ' + r0[1]);
ok(r0[2] === 'Cost: nothing stolen.', 'line 3: what it cost — ' + r0[2]);
const r1 = dawnReportLines({ kind: 'raider', reason: 'held', damaged: [{ label: 'Fence', type: 'fence', hp: 34, maxHp: 60, amount: 6, destroyed: false }], summary: 'Damaged: Fence 34/60', kills: 0, banked: 'Banked: 12 wood · 4 metal.' });
ok(r1.length === 4 && r1[3] === 'Banked: 12 wood · 4 metal.', 'banked adds one short line');
ok(r1[1] === 'Damaged: Fence 34/60', 'line 2 names what broke');
ok(r1[2] === 'Cost: 6 hp off 1 piece, nothing stolen.', 'line 3 cost — ' + r1[2]);
const r2 = dawnReportLines({ kind: 'raider', reason: 'slain', kills: 2, damaged: [] });
ok(r2[0].includes('drove the raiders off') && r2[0].includes('2 down'), 'slain counts kills — ' + r2[0]);
const r3 = dawnReportLines({ kind: 'raider', reason: 'breach', damaged: [{ label: 'Door', type: 'door', hp: 0, maxHp: 90, amount: 20, destroyed: true }], summary: 'Damaged: Door rubble (0/90)', stolen: { res: 'wood', amount: 2 } });
ok(r3[0] === 'Held: no — the Door broke.', 'breach: held = no — ' + r3[0]);
ok(r3[2].includes('2 wood stolen'), 'breach: cost names the steal — ' + r3[2]);
const r4 = dawnReportLines({ kind: 'hallow', reason: 'held', damaged: [{ label: 'Front door', hp: 97, maxHp: 100, amount: 3 }], summary: 'Damaged: Front door 97/100' });
ok(r4[0].includes('hallow') && r4[1].includes('Front door 97/100'), 'Hallow report names the Hallow and the door');
ok(r1.every((l) => l.length <= 70), 'every line stays short (<= 70 chars)');

// 4. Homestead card at day 10, once, then free roam.
ok(HOMESTEAD_DAY === 10 && HOMESTEAD_FLAG === 'homesteadCard' && HOMESTEAD_TITLE === 'DAY 10 · HOMESTEAD', 'homestead constants');
ok(homesteadCard(9).show === false, 'no homestead card before day 10');
const hc = homesteadCard(10, { shown: false });
ok(hc.show === true && hc.title === HOMESTEAD_TITLE && hc.lines.length === 3, 'day 10 card shows once');
ok(hc.lines.join(' ').includes('Free roam continues'), 'card says free roam continues');
ok(hc.lines.join(' ').includes('story ending'), 'card says the story ending stays the story ending');
ok(homesteadCard(10, { shown: true }).show === false && homesteadCard(11, { shown: true }).show === false, 'card never repeats');
ok(homesteadCard(12, { shown: false }).show === true, 'late save still gets the card once');

// 5. Day lengths: day 1 600 s, then 660/720/780/840.
ok(DAY_TABLE.map((r) => r.cycleSeconds).join(',') === '600,660,720,780,840', 'day length table');
ok(dayLengthFor(1) === 600 && dayLengthFor(2) === 660 && dayLengthFor(3) === 720 && dayLengthFor(4) === 780 && dayLengthFor(5) === 840 && dayLengthFor(12) === 840, 'dayLengthFor 600/660/720/780/840');
ok(greatestFix(), 'docs agree with the day-length table');

function greatestFix() {
  // Stale 240/300/120 s notes are fixed in the design docs this change touches.
  const files = ['docs/design/STORY_PLOT_DIAGRAM.md', 'docs/design/FUN_CORE.md', 'docs/design/AUDIENCE_HOOKS.md', 'docs/design/BIBLE_GAMEPLAY_PLAN.md'];
  for (const f of files) {
    if (!existsSync(join(ROOT, f))) continue;
    const t = read(f);
    if (f.endsWith('STORY_PLOT_DIAGRAM.md') && /Day 1 is 240 s/.test(t)) return false;
    if (f.endsWith('FUN_CORE.md') && /dayLengthFor`: 240 s Day 1/.test(t)) return false;
    if (f.endsWith('AUDIENCE_HOOKS.md') && /with a 240 s\s+clock/.test(t)) return false;
    if (f.endsWith('BIBLE_GAMEPLAY_PLAN.md') && /clock is 240 s on Day 1/.test(t)) return false;
  }
  return true;
}

// 6. Week deadline at zero: visible Shepherd night, never a game over.
ok(WEEK_UP_LINE.includes('no game over') && WEEK_UP_LINE.includes('Shepherds'), 'week line: Shepherds, no game over');
ok(storySrc.includes("event:'week-expired'") && storySrc.includes('weekExpired:true'), 'story fires week-expired once');
ok(!/weekExpired[^\n]*finishRun|finishRun[^\n]*weekExpired/.test(gameSrc), 'deadline never calls finishRun (no game over)');
ok(SHEPHERD_NIGHT_LINE.includes('No walls fall, no game over.'), 'Shepherd night line');
ok(gameSrc.includes("if(r.event==='week-expired'){") && gameSrc.includes('SHEPHERD_NIGHT_TITLE'), 'week-expired opens a visible Shepherd night card');
{
  // A week-stage save at the deadline produces event week-expired and keeps the chain going.
  const s = { ...defaultStoryState(), early: 'week', hunterDeadline: 5, weekExpired: false };
  const r = advanceEarlyStory(s, { action: 'none', day: 5, x: 0, y: 0, barricaded: false });
  ok(r.event === 'week-expired' && r.state.weekExpired === true && r.state.early === 'week', 'deadline event fires, stage unchanged, no game over');
}

// 7. Source wiring guards.
ok(gameSrc.includes("import { nightKindFor, nightSpawnPlan, duskWarning, goldenWarning, homesteadCard, HOMESTEAD_FLAG, SHEPHERD_NIGHT_LINE, SHEPHERD_NIGHT_TITLE } from './f7_nights.js';"), 'game imports the F7 rules');
ok(gameSrc.includes("plan = { ...(plan || {}), ...nightSpawnPlan(survivalDay, { deadlineNight: deadlineNightNow(), ramp: nightProfile(survivalDay) }) };"), 'nightfall starts the night with the F7 kind plan');
ok(gameSrc.includes("const kindNow = nightKindFor(raidDayNow(), { deadlineNight: deadlineNightNow() });") && gameSrc.includes('const text = duskWarning(raidDayNow(), fctx);'), 'raid telegraph uses the F7 dusk/golden lines');
ok(gameSrc.includes('function deadlineNightNow(){') && gameSrc.includes("if(s.weekExpired&&s.weekExpiredDay) return s.weekExpiredDay;"), 'deadline night derives from weekExpiredDay / hunterDeadline');
ok(gameSrc.includes("if (kind === 'hallow') return modelPack.peek(MODEL_IDS.hollow);") && gameSrc.includes("if (kind === 'shepherd') return modelPack.peek(MODEL_IDS.storyNpcs.shepherd)"), 'raid actors use the Hollow and Shepherd models');
ok(gameSrc.includes('isYardLit: () => homeLit(),'), 'night raid knows whether the yard is lit');
ok(gameSrc.includes('if (hc.show && !buildMode) showHomesteadCard();') && gameSrc.includes('const hc = homesteadCard(survivalDay, { shown: !!(survivalProfile.flags && survivalProfile.flags[HOMESTEAD_FLAG]) });'), 'homestead card wired at dawn, once');
ok(gameSrc.includes("if (banked) dawnReport.lines.push(banked);"), 'dawn report gets the banked line');
ok(gameSrc.includes('window.__rsw.armShepherdNight') && gameSrc.includes('window.__rsw.duskWarning') && gameSrc.includes('window.__rsw.showHomestead'), 'F7 __rsw hooks present');
ok(raidSrc.includes('const reportLines = dawnReportLines({ kind: currentMode, reason: reason || \'raid\', damaged, summary, stolen, kills: killsCount });'), 'night raid builds the 3-line report');
ok(raidSrc.includes('kills: killsCount,') && raidSrc.includes('killsCount += 1;'), 'kills counted in the report');
ok(raidSrc.includes('const passive = !!(activePlan && activePlan.passive);') && raidSrc.includes('!a.passive && a.state !== \'leaving\''), 'night 1 Hallow is passive (never hunts or hits the player)');
ok(raidSrc.includes('if (maxHits > 0 && a.hitsDone >= maxHits) {'), 'maxHits bumps then the actor leaves');
ok(raidSrc.includes("if (currentMode === 'shepherd' && currentPlan && currentPlan.leaveIfLit"), 'Shepherd leaves when the yard is lit');
ok(rampSrc.includes("label: 'one slow Hallow'") && rampSrc.includes('event: \'hallow-bump\''), 'night ramp row 1 is the one slow Hallow');
ok(f7Src.includes('export function dawnReportLines') && f7Src.includes('export function duskWarning') && f7Src.includes('export function homesteadCard'), 'f7 module exports');

// 8. Raid behaviour: barricade and fence stop raiders; Hallow bumps; Shepherd leaves when lit; kills counted.
function harness({ pieces, lit = false, playerAt = { x: 60, y: 60 } }) {
  const state = { pieces: pieces.map((p) => ({ ...p })), hitsOnPlayer: 0, banners: [] };
  const raid = createNightRaid({
    THREE, scene: new THREE.Scene(),
    getPieces: () => state.pieces,
    footprintOf: (p) => ({ cx: 0, cy: 0, hw: p.type === 'fence' ? 1.0 : 0.9, hd: 0.15 }),
    maxHpOf: (p) => p.maxHp || 100,
    getSite: () => ({ id: 'site', centre_m: [0, 0], polygon_m: [[-8, -8], [8, -8], [8, 8], [-8, 8]] }),
    getClaimedSiteId: () => 'site',
    getPlayer: () => ({ ...playerAt, crouch: false }),
    isYardLit: () => lit,
    onPlayerHit: () => { state.hitsOnPlayer += 1; },
    applyDamage: (index, amount) => {
      const p = state.pieces.find((x) => x.index === index);
      if (!p) return { ok: false };
      const applied = Math.min(p.hp, amount);
      p.hp -= applied;
      return { ok: true, index, type: p.type, hp: p.hp, maxHp: p.maxHp || 100, amount: applied, destroyed: p.hp <= 0 };
    },
    onBanner: (t) => state.banners.push(t),
  });
  const run = (steps, dt = 0.1) => { for (let i = 0; i < steps && raid.isActive(); i++) raid.update(dt); };
  return { raid, state, run };
}

{
  const h = harness({ pieces: [{ index: 0, type: 'barricade', hp: 30, maxHp: 30, label: 'Barricade' }] });
  ok(h.raid.start(4, { kind: 'raider', wave: 1, hitDamage: 3, interval: 0.4 }), 'barricade raid starts');
  let stopped = false, dropped = false;
  for (let i = 0; i < 700 && h.raid.isActive(); i++) {
    h.raid.update(0.1);
    const a = h.raid.state().actors[0];
    if (a && a.state === 'attacking') {
      stopped = true;
      ok(Math.abs(a.y) > 0.15, 'raider stopped OUTSIDE the barricade (y ' + a.y + ')');
      ok(Math.abs(a.x) < 3 && Math.abs(a.y) < 3, 'raider is at the barricade, not inside');
      break;
    }
  }
  for (let i = 0; i < 40 && h.raid.isActive(); i++) h.raid.update(0.1);
  dropped = h.state.pieces[0].hp < 30;
  ok(stopped, 'raider reached the barricade and stopped');
  ok(dropped, 'barricade took hits: hp ' + h.state.pieces[0].hp);
  ok(h.state.hitsOnPlayer === 0, 'distant player was not hit');
  h.raid.atDawn();
  const rep = h.raid.getReport();
  ok(rep && rep.damaged.length === 1 && rep.damaged[0].type === 'barricade', 'report names the barricade damage');
  ok(rep.lines.length === 3 && rep.lines[1].startsWith('Damaged: Barricade'), 'barricade report is 3 lines, broke line names Barricade: ' + rep.lines[1]);
}
{
  const h = harness({ pieces: [{ index: 0, type: 'fence', hp: 24, maxHp: 24, label: 'Fence' }] });
  ok(h.raid.start(5, { kind: 'raider', wave: 1, hitDamage: 4, interval: 0.4 }), 'fence raid starts');
  let sawAttacking = false;
  for (let i = 0; i < 700 && h.raid.isActive(); i++) {
    h.raid.update(0.1);
    const a = h.raid.state().actors[0];
    if (a && a.state === 'attacking') { sawAttacking = true; ok(Math.abs(a.y) > 0.15, 'raider stopped OUTSIDE the fence (y ' + a.y + ')'); break; }
  }
  ok(sawAttacking, 'raider stopped at the fence');
  for (let i = 0; i < 30 && h.raid.isActive(); i++) h.raid.update(0.1);
  ok(h.state.pieces[0].hp < 24, 'fence took hits: hp ' + h.state.pieces[0].hp);
  h.raid.atDawn();
  const rep = h.raid.getReport();
  ok(rep.damaged[0].type === 'fence' && rep.kills === 0, 'fence report: fence damage, zero kills');
}
{
  // Night 1: one slow passive Hallow bumps the barricade twice and leaves; no dawn needed.
  const h = harness({ pieces: [{ index: 0, type: 'barricade', hp: 90, maxHp: 90, label: 'Front door' }], playerAt: { x: 0.6, y: 0.6 } });
  const plan = nightSpawnPlan(1, { ramp: nightProfile(1) });
  ok(h.raid.start(1, plan), 'night 1 Hallow scene starts');
  for (let i = 0; i < 1400 && h.raid.isActive(); i++) h.raid.update(0.1);
  ok(h.state.pieces[0].hp === 84, 'Hallow bumped the barricade twice (3 hp each): hp ' + h.state.pieces[0].hp);
  ok(h.state.hitsOnPlayer === 0, 'Hallow never hits the player, even standing next to it');
  ok(!h.raid.isActive(), 'Hallow leaves on its own before dawn');
  const rep = h.raid.getReport();
  ok(rep && rep.reason === 'held' && rep.kills === 0, 'Hallow scene saves a held report');
  ok(rep.lines.length === 3 && rep.lines[0].includes('hallow') && rep.lines[1] === 'Damaged: Front door 84/90', 'Hallow dawn report: ' + rep.lines.join(' | '));
}
{
  // Shepherd on the deadline night, lit yard: one bump, sees the firelight, rides off.
  const h = harness({ pieces: [{ index: 0, type: 'fence', hp: 60, maxHp: 60, label: 'Fence' }], lit: true });
  const plan = nightSpawnPlan(6, { deadlineNight: 6, ramp: { raidCount: 1 } });
  ok(h.raid.start(6, plan), 'Shepherd scene starts on the deadline night');
  for (let i = 0; i < 1200 && h.raid.isActive(); i++) h.raid.update(0.1);
  ok(h.state.pieces[0].hp === 60, 'lit yard: Shepherd leaves before any hit: hp ' + h.state.pieces[0].hp);
  ok(!h.raid.isActive(), 'Shepherd rides off before dawn');
  ok(h.state.banners.some((b) => /rides off/.test(b)), 'banner says the Shepherd rides off');
  const rep = h.raid.getReport();
  ok(rep && rep.reason === 'held' && rep.lines[0].toLowerCase().includes('left at dawn'), 'Shepherd report held: ' + (rep && rep.lines[0]));
}
{
  // Shepherd in an unlit yard keeps testing the fence until dawn.
  const h = harness({ pieces: [{ index: 0, type: 'fence', hp: 200, maxHp: 200, label: 'Fence' }], lit: false });
  ok(h.raid.start(12, nightSpawnPlan(12, { deadlineNight: 12, ramp: { raidCount: 1 } })), 'unlit Shepherd scene starts');
  for (let i = 0; i < 400 && h.raid.isActive(); i++) h.raid.update(0.1);
  ok(h.raid.isActive() && h.state.pieces[0].hp < 200, 'unlit yard: Shepherd keeps hitting until dawn: hp ' + h.state.pieces[0].hp);
  h.raid.atDawn();
  const rep = h.raid.getReport();
  ok(rep && rep.reason === 'held' && rep.damaged[0].type === 'fence', 'unlit Shepherd dawn report lists the fence');
}
{
  // Kills are counted in the report (player drives two raiders off).
  const h = harness({ pieces: [{ index: 0, type: 'fence', hp: 60, maxHp: 60, label: 'Fence' }], playerAt: { x: 60, y: 60 } });
  ok(h.raid.start(6, { kind: 'raider', wave: 2, hitDamage: 2, interval: 0.5 }), 'two-raider raid starts');
  for (let i = 0; i < 700 && h.raid.isActive(); i++) {
    h.raid.update(0.1);
    const actors = h.raid.listActors();
    if (actors.length) {
      const a = actors[0];
      h.raid.hurtAt({ x: a.x, y: a.y - 0.6, facing: 0, range: 2.2, arc: 0.2, damage: 999, knockback: 0, maxTargets: 1 });
    }
  }
  const rep = h.raid.getReport();
  ok(rep && rep.reason === 'slain' && rep.kills === 2, 'two kills counted: ' + (rep && rep.kills));
  ok(rep.lines.length === 3 && rep.lines[0] === 'Held: you drove the raiders off — 2 down.', 'kill report line: ' + rep.lines[0]);
  ok(h.raid.state().kills === 2, 'state exposes kills');
}

// F7 P1 fix: Shepherd rides off BEFORE any hit when the yard is lit — same rule
// for a base piece and for a house opening (one hit path, one light check).
{
  const h = harness({ pieces: [{ index: 0, type: 'barricade', hp: 30, maxHp: 30, label: 'Barricade', houseOpening: true }], lit: true });
  ok(h.raid.start(10, { kind: 'shepherd', wave: 1, hitDamage: 6, interval: 0.4, leaveIfLit: true }), 'lit Shepherd raid starts');
  for (let i = 0; i < 700 && h.raid.isActive(); i++) {
    h.raid.update(0.1);
    if (h.raid.state().actors.every((a) => a.state === 'leaving')) break;
  }
  ok(h.state.pieces[0].hp === 30, 'lit yard: the Shepherd leaves before any hit (door untouched, hp ' + h.state.pieces[0].hp + ')');
  ok(h.raid.state().actors.every((a) => a.state === 'leaving' || a.state === 'gone'), 'lit yard: every Shepherd is leaving');
  ok(h.state.banners.some((b) => /rides off/.test(b)), 'lit yard: banner says the Shepherd rides off');
}
{
  const h = harness({ pieces: [{ index: 0, type: 'barricade', hp: 30, maxHp: 30, label: 'Barricade' }], lit: false });
  ok(h.raid.start(10, { kind: 'shepherd', wave: 1, hitDamage: 6, interval: 0.4, leaveIfLit: true }), 'unlit Shepherd raid starts');
  for (let i = 0; i < 700 && h.raid.isActive(); i++) {
    h.raid.update(0.1);
    if (h.state.pieces[0].hp < 30) break;
  }
  ok(h.state.pieces[0].hp < 30, 'unlit yard: the Shepherd still hits the door (hp ' + h.state.pieces[0].hp + ')');
}
ok(gameSrc.includes("title: 'NIGHT 3 · 1205', lines: [NIGHT3_EVENT_LINE]"), 'night-3 silhouette line lands as a live HUD card');

console.log('f7 PASS (' + passed + ' checks)');
