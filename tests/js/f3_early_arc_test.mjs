// F3 early arc mission pass (E1–E8): pure scene helpers, beat data and the
// E5-never-skips / one-reward-per-beat guarantees.
//
// Run: node tests/js/f3_early_arc_test.mjs   (prints "f3 PASS (N checks)")
//
// Behaviour checks run the real modules (web/early_scenes.js, web/story_state.js,
// web/missions.js) against data/game/missions.json. The phone run lives in
// docs/evidence/fun_f3/.
import assert from 'node:assert';
import { readFileSync, existsSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';
import {
  radioLog, radioLockedLine, edgeHallowTurns, EDGE_HALLOW, patrolPose, patrolSpots, ESCORT_ROAD,
  hunterHitLine, HUNTER_HIT_LINES, e5DeadStep, watcherLeaves, nathanRadioOpen, hollowHud, TOWN_FOLK,
  TOWN_FOLK_HP, repairCost, repairCostLabel, REPAIR_COST, yardBuildNext, homeLitFromPieces, YARD_BUILD,
  EDGE_SIGN, EDGE_BAIT_NOTE, HIDE_SPOT,
} from '../../web/early_scenes.js';
import {
  defaultStoryState, normalizeStoryState, applyNpcDialogue, maybeOfferNathanContact, nathanRadioCondition,
  HUNTER_BEAT_HITS, HUNTER_BREAK_LINE, HELP_SITE, TOWN_SITE,
} from '../../web/story_state.js';
import {
  normalizeMissions, findMission, missionForStage, missionHud, completeMission,
} from '../../web/missions.js';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..', '..');
const read = (p) => readFileSync(join(ROOT, p), 'utf8');
const missions = normalizeMissions(JSON.parse(read('data/game/missions.json')));
const gameSrc = read('web/game.js');
const EARLY = missions.filter((m) => m.arc === 'early');
const EARLY_IDS = ['E1', 'E2', 'E3', 'E4', 'E5', 'E6', 'E7', 'E8'];

let passed = 0;
const check = (name, fn) => {
  try { fn(); passed++; console.log('  ok  ' + name); } catch (e) {
    console.error('FAIL  ' + name + '\n      ' + (e && e.message ? e.message : e));
    process.exit(1);
  }
};

// ---- 1. E2 radio: word + quiet voice + squelch; replay; locked Day 3 line --
check('E2: radio log shows the Day 3 second call as a locked line from Day 1', () => {
  const s = defaultStoryState();
  const log = radioLog(s, 1);
  assert.deepStrictEqual(log.map((e) => e.id), ['help1', 'help2']);
  assert.strictEqual(log[1].status, 'locked');
  assert.strictEqual(radioLockedLine(s, 1), 'Locked \u2014 the voice again, Day 3');
  assert.strictEqual(log[0].line, '\u2026help\u2026', 'the call is the word help');
  // helpDay 1: Day 3 is on air.
  const after = radioLog({ ...s, early: 'help1', helpDay: 1 }, 3);
  assert.strictEqual(after[1].status, 'live');
  assert.ok(after[1].day === 3);
  // Later stages: heard, no locked line.
  assert.strictEqual(radioLog({ ...s, early: 'trap', helpDay: 1 }, 3)[1].status, 'heard');
  assert.strictEqual(radioLockedLine({ ...s, early: 'trap', helpDay: 1 }, 3), null);
  // Voice + squelch hook exists in the audio layer and is called by the game.
  const audio = read('web/game_audio.js');
  assert.ok(/function playRadioVoice\(/.test(audio), 'playRadioVoice missing');
  assert.ok(/radioBurstT = Math\.max\(radioBurstT, 0\.7\)/.test(audio), 'squelch tail missing');
  assert.ok(/playRadioVoice, startWatcherHum, stopWatcherHum/.test(audio), 'audio exports missing');
  assert.ok(/radioVoice\(RADIO_VOICE\.seconds\)/.test(gameSrc), 'game.js does not play the quiet voice');
  assert.ok(/upcoming: radioLog\(storyState, raidDayNow\(\)\)/.test(gameSrc), 'letter sheet has no radio log');
});
check('E3: edge Hallow turns only when Eli is loud and near', () => {
  assert.strictEqual(edgeHallowTurns({ dist: 5, speed: 2, swingAge: 30 }), false, 'quiet close: no turn');
  assert.strictEqual(edgeHallowTurns({ dist: 5, speed: 9, swingAge: 30 }), true, 'fast close: turns');
  assert.strictEqual(edgeHallowTurns({ dist: 5, speed: 0, swingAge: 0.5 }), true, 'swing close: turns');
  assert.strictEqual(edgeHallowTurns({ dist: 20, speed: 12, swingAge: 0 }), false, 'loud far: no turn');
  assert.ok(EDGE_HALLOW.turnRadius < 14, 'turn radius stays local');
});
check('E3: Shepherd sign and bait-radio note are readable world props', () => {
  assert.ok(EDGE_SIGN.body.length > 20 && /Shepherds/i.test(EDGE_SIGN.body));
  assert.ok(EDGE_BAIT_NOTE.body.length > 20 && /bait radio/i.test(EDGE_BAIT_NOTE.body));
  assert.ok(/story-read-sign/.test(gameSrc) && /story-read-bait/.test(gameSrc), 'read actions missing');
  assert.ok(/earlySign=new THREE\.Group\(\)/.test(gameSrc) && /earlyBaitNote=new THREE\.Group\(\)/.test(gameSrc), 'props missing in world');
  assert.ok(/edgeHallowTurns\(\{/.test(gameSrc), 'edge Hallow tick missing');
});
check('E4: patrol walks the escort road, cone spots Eli, hide spot cue exists', () => {
  const a = patrolPose(0), b = patrolPose(ESCORT_ROAD.halfPeriod), c = patrolPose(ESCORT_ROAD.halfPeriod * 2);
  assert.ok(Math.hypot(a.x - ESCORT_ROAD.from.x, a.y - ESCORT_ROAD.from.y) < 0.01, 'starts at road start');
  assert.ok(Math.hypot(b.x - ESCORT_ROAD.to.x, b.y - ESCORT_ROAD.to.y) < 0.01, 'turns at road end');
  assert.ok(Math.hypot(c.x - ESCORT_ROAD.from.x, c.y - ESCORT_ROAD.from.y) < 0.01, 'returns');
  assert.strictEqual(patrolSpots({ px: a.x + a.dirx * 6, py: a.y + a.diry * 6, pose: a }), true, 'in the cone');
  assert.strictEqual(patrolSpots({ px: a.x - a.dirx * 6, py: a.y - a.diry * 6, pose: a }), false, 'behind the patrol');
  assert.strictEqual(patrolSpots({ px: a.x + a.dirx * 30, py: a.y + a.diry * 30, pose: a }), false, 'out of range');
  assert.ok(HIDE_SPOT.radius > 1 && /Hide spot/.test(HIDE_SPOT.cue));
  assert.ok(/patrolPose\(patrolClock\)/.test(gameSrc) && /patrolSpots\(\{/.test(gameSrc), 'patrol tick missing');
  assert.ok(/hunterCone/.test(gameSrc) && /hunter-coming/.test(gameSrc), 'hunter flashlight cone missing');
  assert.ok(/earlyHideSpot/.test(gameSrc) && /Hide spot marked/.test(gameSrc), 'hide spot cue missing');
});
check('E5: the hunter reacts after each hit; only the third hit breaks him', () => {
  assert.strictEqual(HUNTER_HIT_LINES.length, 3);
  assert.strictEqual(hunterHitLine(1).broke, false);
  assert.strictEqual(hunterHitLine(2).broke, false);
  assert.strictEqual(hunterHitLine(3).broke, true);
  assert.ok(HUNTER_HIT_LINES[0] !== HUNTER_HIT_LINES[1] && HUNTER_HIT_LINES[1] !== HUNTER_HIT_LINES[2], 'each hit has its own line');
  let s = normalizeStoryState({ ...defaultStoryState(), early: 'silent', hunterHits: 0 });
  const r1 = applyNpcDialogue(s, 'hunter-beat', 'beat');
  assert.strictEqual(r1.event, null, 'hit 1 does not advance');
  assert.strictEqual(r1.state.early, 'silent');
  assert.strictEqual(r1.reply, HUNTER_HIT_LINES[0]);
  assert.strictEqual(r1.hitsLeft, 2);
  const r2 = applyNpcDialogue(r1.state, 'hunter-beat', 'beat');
  assert.strictEqual(r2.event, null, 'hit 2 does not advance');
  assert.strictEqual(r2.reply, HUNTER_HIT_LINES[1]);
  const r3 = applyNpcDialogue(r2.state, 'hunter-beat', 'beat');
  assert.strictEqual(r3.event, 'week', 'hit 3 breaks him');
  assert.strictEqual(r3.state.early, 'week');
  assert.strictEqual(r3.state.hunterHits, HUNTER_BEAT_HITS);
  assert.strictEqual(HUNTER_BREAK_LINE, 'More are coming. One week.');
});
check('E5: dead-hunter step (slate, then note) exists for dead and escaped hunters', () => {
  assert.strictEqual(e5DeadStep({ early: 'town' }), null);
  assert.strictEqual(e5DeadStep({ early: 'hunter-dead', fallbackLead: false }), 'slate');
  assert.strictEqual(e5DeadStep({ early: 'hunter-escaped', fallbackLead: false }), 'slate');
  assert.strictEqual(e5DeadStep({ early: 'hunter-dead', fallbackLead: true }), 'note');
  const e5 = findMission(missions, 'E5');
  assert.deepStrictEqual([...e5.stages].sort(), ['hunter-dead', 'hunter-escaped', 'silent', 'town']);
  const slate = e5.steps.find((x) => x.id === 'slate'), note = e5.steps.find((x) => x.id === 'note');
  assert.ok(slate && note, 'E5 dead-hunter steps missing');
  assert.strictEqual(slate.target.x, HELP_SITE.x);
  assert.strictEqual(note.target.x, 154);
});
check('E6: watcher leaves at dawn; Nathan radio opens by condition, not one string', () => {
  assert.strictEqual(watcherLeaves({ sightedDay: 4, day: 4, dawn: false }), false, 'stays the same day');
  assert.strictEqual(watcherLeaves({ sightedDay: 4, day: 4, dawn: true }), true, 'leaves at dawn');
  assert.strictEqual(watcherLeaves({ sightedDay: 4, day: 5 }), true, 'leaves on the next day');
  const fresh = defaultStoryState();
  assert.strictEqual(nathanRadioOpen(fresh, { sedanUnlocked: false }), false);
  assert.strictEqual(nathanRadioOpen(fresh, { sedanUnlocked: true }), true, 'sedan condition');
  assert.strictEqual(nathanRadioOpen({ ...fresh, early: 'week' }, { sedanUnlocked: false }), true, 'week condition');
  assert.strictEqual(nathanRadioOpen({ ...fresh, early: 'nathan' }, { sedanUnlocked: false }), true);
  assert.strictEqual(nathanRadioOpen({ ...fresh, toldNathan: 'mama', nathanContact: 'done' }, { sedanUnlocked: true }), false, 'already answered');
  assert.strictEqual(nathanRadioCondition({ ...fresh, early: 'week' }, { sedanUnlocked: false }), true);
  assert.strictEqual(maybeOfferNathanContact({ ...fresh, early: 'week' }, false).nathanContact, 'pending');
  assert.strictEqual(maybeOfferNathanContact(fresh, false).nathanContact, 'none');
  assert.ok(/startWatcherHum/.test(gameSrc) && /stopWatcherHum/.test(gameSrc), 'watcher hum not wired');
  assert.ok(/watcherLeaves\(\{/.test(gameSrc), 'watcher dawn leave not wired');
});
check('E7: named council, hollow counter + townsfolk health, repair cost, camera probe', () => {
  const h = hollowHud({ hallows: 2, folk: [{ hp: 3 }, { hp: 0 }, { hp: 2 }] });
  assert.strictEqual(h.text, 'HALLOWS \u00d72 \u00b7 TOWN 2/3');
  assert.strictEqual(TOWN_FOLK.length, 3);
  assert.strictEqual(TOWN_FOLK_HP, 3);
  assert.strictEqual(repairCost({ parts: 2, wood: 1 }).ok, true);
  assert.strictEqual(repairCost({ parts: 1, wood: 1 }).ok, false);
  assert.strictEqual(repairCost({ parts: 2, wood: 0 }).ok, false);
  assert.ok(REPAIR_COST.parts === 2 && REPAIR_COST.wood === 1);
  assert.ok(/2 parts, 1 wood/.test(repairCostLabel({ parts: 0, wood: 0 })));
  assert.ok(/2 parts, 1 wood/.test(repairCostLabel({ parts: 2, wood: 1 })));
  assert.ok(/setHollow/.test(gameSrc) && /settownFolk|townFolk/.test(gameSrc), 'hollow HUD not wired');
  assert.ok(/payCost\(cost\)/.test(gameSrc) && /generator repair is one tap with a cost/.test(gameSrc), 'repair cost not wired');
  const hud = read('web/survival_hud.js');
  assert.ok(/id = 'sh-hollow'/.test(hud) && /api\.setHollow/.test(hud), 'hollow chip missing in HUD');
  assert.ok(/May Doss/.test(read('web/story_state.js')) && /Curtis Hale/.test(read('web/story_state.js')) && /Leon Ward/.test(read('web/story_state.js')));
});
check('E8: first yard build = barricade, then one light, then make home', () => {
  assert.deepStrictEqual(YARD_BUILD.map((s) => s.id), ['barricade', 'light']);
  assert.strictEqual(yardBuildNext({}).id, 'barricade');
  assert.strictEqual(yardBuildNext({ barricaded: true }).id, 'light');
  assert.strictEqual(yardBuildNext({ barricaded: true, lit: true }), null);
  assert.strictEqual(homeLitFromPieces([{ type: 'campfire', hp: 10 }]), true);
  assert.strictEqual(homeLitFromPieces([{ type: 'campfire', hp: 0 }]), false);
  assert.strictEqual(homeLitFromPieces([{ type: 'wall', hp: 10 }]), false);
  const e8 = findMission(missions, 'E8');
  assert.deepStrictEqual(e8.steps.map((s) => s.id), ['barricade', 'light', 'make-home']);
  assert.ok(/sh-hint-pulse/.test(gameSrc) && /sh-hint-pulse/.test(read('index.html')), 'build pulse missing');
  assert.ok(/buildHintShown/.test(gameSrc), 'build highlight is not once-only');
});

// ---- 11. beat shape: every early beat has an ask and one step per stage ----
function ctxFor(early, opts = {}) {
  return {
    early, mid: 'none', late: 'none', mainDone: false, day: 3, player: { x: 26, y: -630 },
    flags: {
      arrivalSeen: early !== 'none', letterRead: early !== 'none', claimed: early === 'early-done',
      barricaded: !!opts.barricaded, lit: !!opts.lit, fallbackLead: !!opts.fallbackLead,
    },
    contactsGone: {},
  };
}
check('every early beat has an ask and exactly one step for every stage', () => {
  assert.deepStrictEqual(EARLY.map((m) => m.id), EARLY_IDS);
  for (const m of EARLY) {
    assert.ok(typeof m.ask === 'string' && m.ask.length > 3, m.id + ' has no ask');
    if (m.stages[0] !== 'none') assert.strictEqual(missionForStage(missions, 'early', m.stages[0]).id, m.id, m.stages[0] + ' owner');
    for (const st of m.stages) {
      for (const opts of [{}, { fallbackLead: true }]) {
        if (opts.fallbackLead && !['hunter-dead', 'hunter-escaped'].includes(st)) continue;
        const hud = missionHud(missions, ctxFor(st, opts));
        assert.ok(hud && hud.id === m.id, 'no plate for ' + st);
        assert.ok(hud.stepId && typeof hud.step === 'string', m.id + ' ' + st + ' has no single step');
        assert.ok(hud.line === hud.ask + ' \u2014 ' + hud.stepText, m.id + ' ' + st + ' line is not ask + one step');
      }
    }
  }
  // Stage ownership is exclusive across the early arc (no two beats share a stage).
  const seen = new Map();
  for (const m of EARLY) for (const st of m.stages) {
    if (st === 'none') continue;
    assert.ok(!seen.has(st), 'stage ' + st + ' owned by ' + seen.get(st) + ' and ' + m.id);
    seen.set(st, m.id);
  }
});

// ---- 12/13. E5 never skips; one reward per beat -----------------------------
const CAUGHT_WALK = ['none', 'help1', 'help2', 'investigate', 'trap', 'hunter-coming', 'caught', 'town', 'silent', 'week', 'nathan', 'della', 'defend', 'council', 'power-out', 'power', 'home', 'early-done'];
const DEAD_WALK = ['none', 'help1', 'help2', 'investigate', 'trap', 'hunter-coming', 'hunter-dead', 'week', 'nathan', 'della', 'defend', 'council', 'power-out', 'power', 'home', 'early-done'];
const ESCAPED_WALK = DEAD_WALK.map((s) => (s === 'hunter-dead' ? 'hunter-escaped' : s));
function freshSave() {
  return { profile: { wallet: { wood: 4, chits: 0 }, economy: { learned: [] } }, story: defaultStoryState(), midLate: { samTrust: 0 } };
}
function walk(stages, opts = {}) {
  let save = freshSave();
  const log = [];
  const ledgers = [];
  for (let i = 0; i < stages.length - 1; i++) {
    const st = stages[i], next = stages[i + 1];
    const hud = missionHud(missions, ctxFor(st, opts));
    const nhud = missionHud(missions, ctxFor(next, opts));
    if (!hud || !hud.id) continue;
    if (nhud && nhud.id === hud.id) continue;
    const outcome = (next === 'hunter-dead' || next === 'hunter-escaped') ? next : null;
    // E5's ledger row names the step that gave the warning (beat, slate or note).
    const ledger = hud.id === 'E5' ? hud.stepText : null;
    const res = completeMission(save, missions, hud.id, { day: i + 1, outcome, ledger: ledger || (hud.id + ' done.') });
    save = { profile: res.profile, story: res.story, midLate: save.midLate };
    log.push({ id: hud.id, atStage: next, already: res.already });
    if (ledger) ledgers.push({ id: hud.id, text: ledger });
  }
  return { save, log, ledgers };
}
check('E5 never skips: dead, escaped and caught hunters all pass E5 before the week', () => {
  for (const [name, stages] of [['caught', CAUGHT_WALK], ['dead', DEAD_WALK], ['escaped', ESCAPED_WALK], ['dead+note', DEAD_WALK]]) {
    const w = walk(stages, { fallbackLead: name === 'dead+note' });
    const ids = w.log.map((e) => e.id);
    const week = w.log.find((e) => e.id === 'E5');
    assert.ok(week, name + ': E5 missing from the walk');
    assert.strictEqual(week.atStage, 'week', name + ': E5 must complete at the week banner');
    assert.strictEqual(week.already, false, name + ': E5 must pay once');
    assert.ok(w.save.story.missionsDone.some((e) => e.id === 'E5'), name + ': E5 not in missionsDone at week');
    assert.ok(ids.indexOf('E4') < ids.indexOf('E5'), name + ': E4 before E5');
    const done = w.save.story.missionsDone.map((e) => e.id);
    assert.ok(done.includes('E4') && done.includes('E5'), name + ': dead path must finish both E4 and E5');
    assert.strictEqual(done.filter((x) => x === 'E5').length, 1, name + ': E5 paid twice');
  }
  // Dead-hunter ledgers are first-person and name the thing read.
  const dead = walk(DEAD_WALK);
  const e5 = dead.ledgers.find((l) => l.id === 'E5');
  assert.ok(e5 && /Read the torn Shepherd slate and tracks at the trap/.test(e5.text), 'E5 dead step ledger missing');
  const note = walk(DEAD_WALK, { fallbackLead: true });
  const e5n = note.save.story.missionsDone.find((e) => e.id === 'E5');
  assert.ok(e5n, 'fallback-lead path must still finish E5');
});
check('one reward per beat: every early beat pays once, in order, and repeats are no-ops', () => {
  const w = walk(CAUGHT_WALK);
  assert.deepStrictEqual(w.log.map((e) => e.id), EARLY_IDS);
  assert.ok(w.log.every((e) => e.already === false));
  const rows = w.save.story.rewardLog;
  assert.deepStrictEqual(rows.map((r) => r.id), EARLY_IDS, 'reward log rows = one per beat');
  assert.strictEqual(w.save.story.missionsDone.length, EARLY_IDS.length);
  const again = completeMission(w.save, missions, 'E5', { day: 9, outcome: 'hunter-dead' });
  assert.strictEqual(again.already, true, 'repeat completion must be a no-op');
  assert.strictEqual(again.row, null);
  assert.strictEqual(again.story.rewardLog.length, rows.length, 'no second reward row');
  // E4 dead outcome picks E4's story line; E5 dead/escaped outcomes pick E5's own line.
  const dead = walk(DEAD_WALK);
  assert.ok(dead.save.story.missionsDone.find((e) => e.id === 'E4') && dead.save.story.rewardLog.find((r) => r.id === 'E4'));
  assert.ok(dead.save.story.rewardLog.find((r) => r.id === 'E5'));
  const e5dead = completeMission(freshSave(), missions, 'E5', { day: 4, outcome: 'hunter-dead' });
  assert.ok(/died with the warning/.test(e5dead.row.story.line), 'E5 dead outcome line');
  const e5esc = completeMission(freshSave(), missions, 'E5', { day: 4, outcome: 'hunter-escaped' });
  assert.ok(/He ran/.test(e5esc.row.story.line), 'E5 escaped outcome line');
  const e5def = completeMission(freshSave(), missions, 'E5', { day: 4 });
  assert.ok(/More hunters are coming/.test(e5def.row.story.line), 'E5 caught path keeps the F2 line');
  assert.ok(/mission\.id==='E5'/.test(gameSrc) && /hunterOutcome==='dead'\)return 'hunter-dead'/.test(gameSrc), 'missionOutcomeToken has no E5 dead branch');
});

// ---- guard the F3 source guarantees the smoke checks repeat ----------------
check('source: one plate writer, one reward path, no duplicate objective line', () => {
  assert.ok(!/grantMissionReward\(/.test(gameSrc), 'game.js must not grant rewards itself');
  const writes = gameSrc.match(/mh\.ask/g) || [];
  assert.ok(writes.length <= 3, 'mh.ask is written in too many places: ' + writes.length);
  assert.ok(/else if \(!night && mh && mh\.plate && storyPlateLine\(\)\) \{ objText = mh\.ask; objSub = mh\.stepText; \}/.test(gameSrc));
  assert.strictEqual((gameSrc.match(/hud\.setObjective\(objText, objSub\);/g) || []).length, 1, 'second plate writer');
  assert.ok(existsSync(join(ROOT, 'web/early_scenes.js')));
});

console.log('f3 PASS (' + passed + ' checks)');
