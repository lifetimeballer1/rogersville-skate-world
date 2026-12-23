// F2 mission framework: data shape, one plate writer, fail-forward text,
// reward grant in one call, choice ledger, journal model and reload safety.
//
// Run: node tests/js/missions_test.mjs   (prints "missions PASS (N checks)")
//
// Behaviour checks run the real web/missions.js and web/story_state.js with
// data/game/missions.json and the recipes the game ships. Nothing here mocks
// the game loop; the phone run lives in docs/evidence/fun_f2/.

import assert from 'node:assert';
import { readFileSync, existsSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';
import {
  normalizeMissions, findMission, missionForStage, activeMission, pickStep, missionHud,
  rewardRow, grantMissionReward, completeMission, choiceLedgerText, addLedger,
  rewardLineText, journalModel,
} from '../../web/missions.js';
import {
  defaultStoryState, normalizeStoryState, NATHAN_CHOICES, NPC_DIALOGUES, HELP_SITE,
} from '../../web/story_state.js';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..', '..');
const read = (p) => readFileSync(join(ROOT, p), 'utf8');
const rawMissions = JSON.parse(read('data/game/missions.json'));
const missions = normalizeMissions(rawMissions);
const recipes = JSON.parse(read('data/game/recipes.json'));
const recipeIds = new Set((Array.isArray(recipes) ? recipes : recipes.recipes || []).map((r) => r.id));

let passed = 0;
const fails = [];
function check(name, fn) {
  try { fn(); passed++; } catch (e) { fails.push(`${name}: ${e.message}`); }
}
const P = (x, y) => ({ x, y });
function ctx(early, x = 26, y = -630, extra = {}) {
  return {
    early, mid: 'none', late: 'none', mainDone: false, day: 1, player: P(x, y),
    flags: { arrivalSeen: false, letterRead: false, claimed: false, barricaded: false },
    contactsGone: {}, ...extra,
  };
}

// ---- 1. one Mission shape for early, mid and late ---------------------------
check('data: 20 main missions E1-E8, M1-M6, L1-L6 in file order, then the F10 side missions', () => {
  const mainIds = ['E1', 'E2', 'E3', 'E4', 'E5', 'E6', 'E7', 'E8', 'M1', 'M2', 'M3', 'M4', 'M5', 'M6', 'L1', 'L2', 'L3', 'L4', 'L5', 'L6'];
  assert.deepStrictEqual(missions.filter((m) => m.arc !== 'side').map((m) => m.id), mainIds);
  assert.deepStrictEqual(missions.filter((m) => m.arc === 'side').map((m) => m.id), ['S_OWH', 'S_CHALK_1', 'S_CHALK_2', 'S_CHALK_3', 'S_SCRAP', 'S_COURIER']);
  assert.strictEqual(new Set(missions.map((m) => m.id)).size, 26);
});
check('data: every mission has the shape {id, beat, ask, signal, steps[], failForward[], reward{material, capability, story}, next}', () => {
  for (const m of missions) {
    for (const k of ['id', 'beat', 'ask', 'signal']) assert.ok(typeof m[k] === 'string' && m[k].length, `${m.id}.${k} missing`);
    assert.ok(Array.isArray(m.steps) && m.steps.length >= 1, `${m.id} has no steps`);
    assert.ok(Array.isArray(m.failForward), `${m.id} has no failForward list`);
    assert.ok(m.reward && typeof m.reward === 'object', `${m.id} has no reward`);
    for (const k of ['material', 'capability', 'story']) assert.ok(m.reward[k] && typeof m.reward[k] === 'object', `${m.id}.reward.${k} missing`);
    assert.ok(m.reward.story.title && m.reward.story.line, `${m.id} reward story text missing`);
    for (const s of m.steps) assert.ok(s.ask && typeof s.ask === 'string', `${m.id} step without ask`);
    assert.strictEqual(typeof m.plate, 'boolean');
    assert.strictEqual(m.arc, m.id[0] === 'E' ? 'early' : m.id[0] === 'M' ? 'mid' : m.id[0] === 'S' ? 'side' : 'late');
  }
});
check('data: next chains run E1->E8->M1->...->M6->L1->...->L6->null and every next resolves', () => {
  const chain = ['E1', 'E2', 'E3', 'E4', 'E5', 'E6', 'E7', 'E8', 'M1', 'M2', 'M3', 'M4', 'M5', 'M6', 'L1', 'L2', 'L3', 'L4', 'L5', 'L6'];
  for (let i = 0; i < chain.length - 1; i++) {
    assert.strictEqual(findMission(missions, chain[i]).next, chain[i + 1], `${chain[i]}.next`);
  }
  assert.strictEqual(findMission(missions, 'L6').next, null, 'L6.next');
  for (const m of missions) if (m.arc === 'side') assert.strictEqual(m.next, null, `${m.id}.next`);
  for (const m of missions) if (m.next) assert.ok(findMission(missions, m.next), `${m.id}.next ${m.next} does not exist`);
});
check('data: every mission stage is owned by exactly one early/mid mission', () => {
  const seen = new Map();
  for (const m of missions) for (const st of m.stages) {
    if (m.arc === 'late' || m.arc === 'side') continue; // late stages repeat a name across arcs; side jobs have no stage
    const key = m.arc + ':' + st; // 'none' exists in each arc; add 'council' is shared by design
    if (st === 'council') continue;
    assert.ok(!seen.has(key), `stage ${st} in both ${seen.get(key)} and ${m.id}`);
    seen.set(key, m.id);
  }
});
check('data: recipe rewards name recipes the game ships; chits keep the name chits', () => {
  for (const m of missions) {
    const r = m.reward.capability.recipe;
    if (r) assert.ok(recipeIds.has(r), `${m.id} recipe ${r} not in data/game/recipes.json`);
  }
  const e2 = findMission(missions, 'E2');
  assert.ok(e2.reward.material.chits > 0, 'E2 pays chits');
  assert.deepStrictEqual(rewardRow(e2.reward).items[0], { key: 'chits', label: 'chits', count: e2.reward.material.chits });
});
check('data: E1 plate is off (guide owns the plate during arrival), all other early beats are on', () => {
  for (const m of missions.filter((x) => x.arc === 'early')) assert.strictEqual(m.plate, m.id !== 'E1', `${m.id}.plate`);
});

// ---- 2. fail-forward text names the thing, never the person -----------------
const PEOPLE = /\b(Nathan|Della|May|Curtis|Leon|Sam|Vernon|Pike|Ruth|Eli)\b/;
check('fail-forward: no entry names a person; each contact entry points at a real step contact', () => {
  for (const m of missions) {
    const contacts = new Set(m.steps.map((s) => s.contact).filter(Boolean));
    for (const f of m.failForward) {
      assert.ok(!PEOPLE.test(f.signal), `${m.id} fail-forward signal names a person: "${f.signal}"`);
      assert.ok(!PEOPLE.test(f.ask), `${m.id} fail-forward ask names a person: "${f.ask}"`);
      assert.ok(!/^(Talk to|Speak to|Ask|Find)\b/.test(f.ask), `${m.id} fail-forward ask points at a person: "${f.ask}"`);
      assert.ok(/^[A-Z0-9]/.test(f.signal), `${m.id} fail-forward signal should name a thing: "${f.signal}"`);
      if (f.contact) assert.ok(contacts.has(f.contact), `${m.id} fail-forward contact ${f.contact} has no step`);
      assert.ok(f.ask.length > 6, `${m.id} fail-forward ask too short`);
    }
  }
});
check('fail-forward: contact gone swaps the step for the note and keeps one step', () => {
  const n = findMission(missions, 'E6');
  const r = pickStep(n, 'week', ctx('week', 0, 0, { contactsGone: { 'npc-nathan': true } }));
  assert.strictEqual(r.failForward, true);
  assert.strictEqual(r.step.ask, 'Read the transmitter repair notes in the cabinet');
  assert.strictEqual(r.step.signal, 'Transmitter cabinet · repair notes');
  const d = pickStep(n, 'nathan', ctx('nathan', 0, 0, { contactsGone: { 'npc-della': true } }));
  assert.strictEqual(d.failForward, true);
  assert.strictEqual(d.entry.contact, 'npc-della');
  assert.ok(!/Della/.test(d.step.ask + ' ' + d.step.signal));
  const e6 = findMission(missions, 'E6');
  const stepIds = [...e6.steps.map((s) => s.id), ...e6.failForward.map((f) => f.contact + ':note')];
  assert.ok(stepIds.length >= 2);
});

// ---- 3. one plate writer: ask, exactly one step, true distance --------------
check('plate: every stage E1..L6 gives one ask, one step and one distance', () => {
  const cases = [
    ...missions.filter((m) => m.arc === 'early').flatMap((m) => m.stages.map((st) => ({ m, st, arc: 'early' }))),
    ...missions.filter((m) => m.arc === 'mid').flatMap((m) => m.stages.map((st) => ({ m, st, arc: 'mid' }))),
    ...missions.filter((m) => m.arc === 'late').flatMap((m) => m.stages.map((st) => ({ m, st, arc: 'late' }))),
  ];
  for (const { m, st, arc } of cases) {
    const c = ctx(arc === 'early' ? st : 'early-done', 26, -630, {
      mid: arc === 'mid' ? st : (arc === 'late' ? 'mid-done' : 'none'),
      late: arc === 'late' ? st : 'none',
      flags: { arrivalSeen: true, letterRead: true, claimed: true, barricaded: true },
    });
    const hud = missionHud(missions, c);
    assert.ok(hud, `no mission for ${arc} stage ${st}`);
    assert.strictEqual(hud.id, m.id, `${arc} stage ${st} -> ${hud.id}`);
    assert.strictEqual(hud.ask, m.ask);
    assert.ok(typeof hud.step === 'string' && hud.step.length > 0, `${m.id} has no single step string`);
    assert.ok(typeof hud.stepId === 'string' && hud.stepId.length > 0, `${m.id} has no single step id`);
    const idsForStage = m.steps.filter((s) => !s.stages || s.stages.includes(st)).map((s) => s.id);
    assert.ok(idsForStage.includes(hud.stepId.replace(/:note$/, '')), `${m.id} picked step ${hud.stepId} outside stage ${st}`);
    const dists = hud.stepText.match(/— \d+ m/g) || [];
    if (hud.target) {
      assert.strictEqual(dists.length, 1, `${m.id} stepText should carry exactly one distance: ${hud.stepText}`);
      const want = Math.round(Math.hypot(hud.target.x - 26, hud.target.y + 630));
      assert.strictEqual(hud.distanceM, want, `${m.id} distance is not the straight-line distance`);
      assert.ok(hud.stepText.endsWith(' — ' + want + ' m'));
    }
    assert.strictEqual(hud.line, hud.ask + ' — ' + hud.stepText);
  }
});
check('plate: E2 from spawn reads 527 m to the clearing (the F1 number)', () => {
  const hud = missionHud(missions, ctx('help1', 26, -630));
  assert.strictEqual(hud.id, 'E2');
  assert.strictEqual(hud.distanceM, Math.round(Math.hypot(HELP_SITE.x - 26, HELP_SITE.y + 630)));
  assert.strictEqual(hud.distanceM, 527);
  assert.ok(hud.plate);
  const atSite = missionHud(missions, ctx('help1', HELP_SITE.x, HELP_SITE.y));
  assert.strictEqual(atSite.distanceM, 0);
  assert.ok(atSite.stepText.endsWith(' — 0 m'));
});
check('plate: E1 is the arrival beat, plate off, still the journal ask', () => {
  const hud = missionHud(missions, ctx('none', 26, -630));
  assert.strictEqual(hud.id, 'E1');
  assert.strictEqual(hud.plate, false);
  assert.ok(hud.ask.length > 0);
});
check('plate: a stage with no mission returns null (never a stale beat)', () => {
  const bare = normalizeMissions({ missions: [] });
  assert.strictEqual(missionHud(bare, ctx('help1')), null);
  assert.strictEqual(activeMission(missions, ctx('bogus-stage')), null);
  const mid = missionHud(missions, ctx('early-done', 26, -630));
  assert.strictEqual(mid.id, 'M1');
  assert.ok(mid.arc === 'mid' && mid.plate);
});

// ---- 4. reward plumbing in one call -----------------------------------------
function freshSave() {
  return {
    profile: { wallet: { wood: 4, chits: 0 }, economy: { learned: [] } },
    story: defaultStoryState(),
    midLate: { samTrust: 0 },
  };
}
check('grant: completeMission pays chits, items, recipe and trust together and logs it once', () => {
  const save = freshSave();
  const e2 = findMission(missions, 'E2');
  const res = completeMission(save, missions, 'E2', { day: 2 });
  assert.strictEqual(res.already, false);
  assert.strictEqual(res.profile.wallet.chits, e2.reward.material.chits);
  assert.strictEqual(res.profile.wallet.cloth, e2.reward.material.items.cloth);
  assert.strictEqual(res.profile.wallet.junk, e2.reward.material.items.junk);
  assert.strictEqual(res.profile.wallet.wood, 4, 'older wallet stock is kept');
  assert.deepStrictEqual(res.profile.economy.learned, [e2.reward.capability.recipe]);
  assert.deepStrictEqual(res.story.missionsDone, [{ id: 'E2', day: 2 }]);
  assert.strictEqual(res.story.rewardLog.length, 1);
  assert.strictEqual(res.story.rewardLog[0].chits, e2.reward.material.chits);
  assert.strictEqual(res.row.story.title, e2.reward.story.title);
  assert.ok(res.row.items.length >= 2 && res.row.capability.length > 0);
  // A second call for the same beat is a no-op: a reload can never pay twice.
  const again = completeMission({ profile: res.profile, story: res.story, midLate: save.midLate }, missions, 'E2', { day: 3 });
  assert.strictEqual(again.already, true);
  assert.strictEqual(again.profile.wallet.chits, e2.reward.material.chits);
  assert.strictEqual(again.story.rewardLog.length, 1);
  assert.strictEqual(again.granted, null);
});
check('grant: a recipe already learned is not listed twice', () => {
  const save = freshSave();
  save.profile.economy.learned = ['field_repair'];
  const res = completeMission(save, missions, 'E2', { day: 2 });
  assert.deepStrictEqual(res.profile.economy.learned, ['field_repair']);
  assert.deepStrictEqual(res.granted.recipes, []);
});
check('grant: E5 trust lands in the story trust fields; E4 outcome picks its story line', () => {
  const e5 = completeMission(freshSave(), missions, 'E5', { day: 3 });
  const trust = e5.granted.trust;
  assert.ok(Object.keys(trust).length >= 1, 'E5 grants trust');
  for (const [who, delta] of Object.entries(trust)) {
    const field = { nathan: 'trustNathan', della: 'trustDella', council: 'trustCouncil', hunter: 'trustHunter' }[who];
    assert.strictEqual(e5.story[field], delta, `E5 ${who} trust`);
  }
  const dead = completeMission(freshSave(), missions, 'E4', { day: 3, outcome: 'hunter-dead', ledger: 'The hunter died.' });
  const esc = completeMission(freshSave(), missions, 'E4', { day: 3, outcome: 'hunter-escaped' });
  assert.notStrictEqual(dead.row.story.line, esc.row.story.line, 'E4 outcome changes the story line');
  assert.strictEqual(dead.story.ledger.length, 1);
  assert.strictEqual(dead.story.ledger[0].text, 'The hunter died.');
});
check('grant: reward lands in the profile and story, and survives a JSON reload', () => {
  let save = freshSave();
  for (const id of ['E2', 'E3']) {
    const res = completeMission(save, missions, id, { day: 2, ledger: `${id} done.` });
    save = { profile: res.profile, story: res.story, midLate: save.midLate };
  }
  // Reload: what the save writes is JSON; the normalizers must read it back.
  const reloaded = JSON.parse(JSON.stringify({ profile: save.profile, story: save.story }));
  const story = normalizeStoryState(reloaded.story);
  const wantChits = ['E2', 'E3'].reduce((n, id) => n + findMission(missions, id).reward.material.chits, 0);
  assert.strictEqual(reloaded.profile.wallet.chits, wantChits, 'wallet chits after reload');
  assert.ok(reloaded.profile.wallet.cloth > 0, 'wallet items after reload');
  assert.ok(reloaded.profile.economy.learned.includes('field_repair'), 'learned recipe after reload');
  assert.deepStrictEqual(story.missionsDone.map((e) => e.id), ['E2', 'E3']);
  assert.deepStrictEqual(story.ledger.map((e) => e.text), ['E2 done.', 'E3 done.']);
  assert.strictEqual(story.rewardLog.length, 2);
  assert.strictEqual(story.rewardLog.reduce((n, r) => n + r.chits, 0), reloaded.profile.wallet.chits);
});
check('old save: story state without F2 fields normalizes cleanly to empty lists', () => {
  const old = { ...defaultStoryState() };
  delete old.missionsDone; delete old.ledger; delete old.rewardLog;
  const s = normalizeStoryState(old);
  assert.deepStrictEqual(s.missionsDone, []);
  assert.deepStrictEqual(s.ledger, []);
  assert.deepStrictEqual(s.rewardLog, []);
  const junk = normalizeStoryState({ missionsDone: [{ id: 'E2', day: 2 }, null, { id: '' }], ledger: [{ text: '' }, { text: 'I chose.', day: 4 }], rewardLog: 'nope' });
  assert.deepStrictEqual(junk.missionsDone, [{ id: 'E2', day: 2 }]);
  assert.strictEqual(junk.ledger.length, 1);
  assert.strictEqual(junk.ledger[0].text, 'I chose.');
  assert.deepStrictEqual(junk.rewardLog, []);
});

// ---- 5. choice ledger and journal model -------------------------------------
check('ledger: every radio, NPC and hunter-beat choice has first-person words', () => {
  const all = [];
  for (const c of NATHAN_CHOICES) all.push(['nathan-radio', c]);
  for (const [npcId, d] of Object.entries(NPC_DIALOGUES)) for (const c of d.choices || []) all.push([npcId, c]);
  all.push(['hunter-beat', { id: 'beat' }]);
  assert.ok(all.length >= 10, 'found the choice tables');
  for (const [npcId, c] of all) {
    const t = choiceLedgerText(npcId, c);
    assert.ok(t.length > 6, `no ledger text for ${npcId}:${c.id}`);
    assert.ok(!/^(I chose:|I choose:)/.test(t), `${npcId}:${c.id} has no words of its own ("${t}")`);
    assert.ok(/^I |^Let |^Your /.test(t) || / I /.test(t), `${npcId}:${c.id} is not written in the player's voice: "${t}"`);
  }
});
check('ledger: addLedger appends, trims to 40 and never repeats the same line twice running', () => {
  let s = normalizeStoryState(defaultStoryState());
  s = addLedger(s, { id: 'a', beat: 'help1', text: 'I chose A.', day: 2 });
  s = addLedger(s, { id: 'a', beat: 'help1', text: 'I chose A.', day: 2 });
  assert.strictEqual(s.ledger.length, 1);
  s = addLedger(s, { id: 'b', beat: 'town', text: 'I chose B.', day: 3 });
  assert.strictEqual(s.ledger.length, 2);
  for (let i = 0; i < 45; i++) s = addLedger(s, { id: 'x' + i, beat: 'town', text: 'Line ' + i, day: 4 });
  assert.strictEqual(s.ledger.length, 40);
  assert.strictEqual(s.ledger[39].text, 'Line 44');
});
check('journal: active ask, last 3 beats only, newest choice first', () => {
  let save = freshSave();
  for (const id of ['E2', 'E3', 'E4', 'E5']) {
    const res = completeMission(save, missions, id, { day: 2, ledger: `${id} choice.` });
    save = { profile: res.profile, story: res.story, midLate: save.midLate };
  }
  const jm = journalModel(missions, { ...ctx('week', 26, -630), day: 3, story: save.story });
  assert.strictEqual(jm.active.id, 'E6');
  assert.strictEqual(jm.active.ask, findMission(missions, 'E6').ask);
  assert.ok(/ — \d+ m$/.test(jm.active.stepText), 'journal step carries the distance');
  assert.strictEqual(jm.recent.length, 3, 'only the last 3 beats');
  assert.deepStrictEqual(jm.recent.map((r) => r.id), ['E5', 'E4', 'E3']);
  assert.ok(jm.recent[0].rewardLine.includes('chits'), 'recent beat shows what it paid');
  assert.ok(jm.recent[0].title.length > 0 && jm.recent[0].storyLine.length > 0);
  assert.strictEqual(jm.ledger.length, 4);
  assert.strictEqual(jm.ledger[0].text, 'E5 choice.', 'newest choice is first');
  const empty = journalModel(missions, { ...ctx('none', 26, -630), day: 1, story: defaultStoryState() });
  assert.strictEqual(empty.active.id, 'E1');
  assert.deepStrictEqual(empty.recent, []);
  assert.deepStrictEqual(empty.ledger, []);
});
check('journal: reward line text uses chits, items, capability and recipe', () => {
  const e2 = findMission(missions, 'E2');
  const row = rewardRow(e2.reward);
  const line = rewardLineText({ chits: row.items[0].count, items: { cloth: 2 }, recipes: ['field_repair'] }, e2);
  assert.ok(/chits/.test(line) && /2 cloth/.test(line) && /field_repair/.test(line), line);
});

// ---- 6. shipped wiring guards (source, not a browser run) -------------------
const game = read('web/game.js');
const html = read('index.html');
const hudSrc = read('web/survival_hud.js');
const journalSrc = read('web/journal_ui.js');
check('wire: game.js has one plate writer path (missionHudNow -> ask + step), E1 gate kept', () => {
  assert.ok(/function storyPlateLine\(\)\{[\s\S]*?missionHudNow\(\)[\s\S]*?mh&&mh\.plate/.test(game), 'storyPlateLine must read missionHudNow and the plate gate');
  assert.ok(/else if \(!night && mh && mh\.plate && storyPlateLine\(\)\) \{ objText = mh\.ask; objSub = mh\.stepText; \}/.test(game));
  assert.ok(/hud\.setObjective\(objText, objSub\);/.test(game), 'HUD objective receives ask + step');
  assert.ok(/function storyPlateActive\(\)\{ return !!storyPlateLine\(\); \}/.test(game), 'guide hint mode still keyed off the story plate');
});
check('wire: stage change completes the mission and opens the card when nothing else is open', () => {
  assert.ok(/missionOnTransition\(prevStage, prevHud\)/.test(game));
  assert.ok(/function tickMissionCard\(\)/.test(game) && /tickMissionCard\(\);/.test(game));
  assert.ok(/survival\.hud\.isRadioCardOpen&&survival\.hud\.isRadioCardOpen\(\)/.test(game), 'radio card blocks the mission card (E1 flow)');
  assert.ok(/const gone=\(mission\.failForward\|\|\[\]\)\.filter\(f=>f\.ledger&&f\.contact&&npcGone\(f\.contact\)\)/.test(game), 'a beat finished with a gone contact records the fail-forward ledger');
  assert.ok(/completeMission\(\{profile:survivalProfile,story:storyState,midLate:midLateArcs\.getState\(\)\}/.test(game));
});
check('wire: journal button in Pause (index.html) and Map (rm-journal-btn), opened by openJournal()', () => {
  assert.ok(/id="pause"[\s\S]*?id="journal-btn"[\s\S]*?id="story-panel"/.test(html), '#journal-btn must sit in the Pause panel');
  assert.ok(/getElementById\('journal-btn'\)[\s\S]*?openJournal\(\)/.test(game));
  assert.ok(/id = 'rm-journal-btn'[\s\S]*?openJournal\(\)/.test(game));
  assert.ok(/function openJournal\(\)\{[\s\S]*?pauseGame\(\)[\s\S]*?journalUi\.open\(journalModelNow\(\)\)/.test(game));
});
check('wire: journal sheet has a scrolling body, a pinned close >= 44 px and safe-area padding', () => {
  assert.ok(/\.jr-body \{[^}]*overflow-y: auto/.test(journalSrc), 'journal body scrolls');
  assert.ok(/\.jr-close \{[^}]*min-height: (\d+)px/.test(journalSrc));
  const mh = Number(journalSrc.match(/\.jr-close \{[^}]*min-height: (\d+)px/)[1]);
  assert.ok(mh >= 44, `journal close is ${mh}px`);
  assert.ok(/env\(safe-area-inset-top/.test(journalSrc) && /env\(safe-area-inset-bottom/.test(journalSrc), 'safe areas respected');
  assert.ok(/role", 'dialog'|\broot\.setAttribute\('role', 'dialog'\)/.test(journalSrc));
});

// ---- report -----------------------------------------------------------------
if (fails.length) {
  for (const f of fails) console.error('FAIL ' + f);
  console.error(`missions FAIL (${fails.length} failed, ${passed} passed)`);
  process.exit(1);
}
console.log(`missions PASS (${passed} checks)`);
