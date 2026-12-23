// F10 — choices, consequences and side missions.
// Proves: the choice ledger (id, label, day, two payoffs) saves, reloads and
// migrates old saves; six consequence hooks are pure functions of the ledger
// and show in the world/cards/journal; side missions (Della's "On the Way
// Home", 3 rotating chalkboard jobs, scrap run, Relay courier run) run on the
// F2 mission shape with ask/signal/steps/fail-forward/reward/next; one side
// job locks or opens because of a choice; the combined-failure walker covers
// early + mid + late (all contacts dead, 0 chits, no letter, Sam gone,
// wanted 5) and reaches the ending for every resolve choice; no auto-picks;
// prices and rewards stay as built.
// Run: node tests/js/f10_choices_test.mjs
import assert from 'node:assert';
import { readFileSync } from 'node:fs';
import {
  F10_LEDGER_VERSION, CONSEQUENCE_SLOTS, CHOICE_CATALOG, catalogChoice, defaultChoiceLedger, normalizeChoiceLedger,
  recordChoice, hasChoice, migrateChoiceLedger, checkpointState, pikePosters, pikeCrew, councilTone, samLastLine,
  wantedHeat, sideJobEffects, consequences, SIDE_JOB_IDS, CHALK_ROTATION, SIDE_COST, SIDE_SITES, chalkboardJobForDay,
  sideJobTargetSite, defaultSideState, normalizeSideState, boardModel, sideJobCard, sideOfferCard, applySideChoice,
  sideJobPrompt, combinedFailureSummary, walkCombinedFailureAllChoices, combinedFailureInputs,
} from '../../web/f10_choices.js';
import {
  defaultMidLateState, normalizeMidLateState, RESOLVE_CHOICES_ALL, TOLL_COST, tollCostFor, walkFullStoryEverythingGone,
  TOLL_CHECKPOINT, PIKE_SITE, RELAY_SITE, GLIMPSE_SITE,
} from '../../web/mid_late_arcs.js';
import { defaultStoryState, normalizeStoryState, DELLA_SITE, HOME_SITE, NATHAN_SITE, TOWN_SITE } from '../../web/story_state.js';
import { normalizeMissions, findMission, missionForStage, missionHud, completeMission, journalModel, REWARD_SHAPE, MISSION_SHAPE } from '../../web/missions.js';
import { STORY_SITES, hazardsFromPois, sitesInsideHazards } from '../../web/f8_tollmen.js';
import { defaultProfile, normalizeProfile } from '../../web/survival_save.js';
import { ESCORT_ROAD } from '../../web/early_scenes.js';

let n = 0;
const ok = (c, m) => { assert.ok(c, m); n++; };
const eq = (a, b, m) => { assert.deepStrictEqual(a, b, m); n++; };
const read = (rel) => readFileSync(new URL('../../' + rel, import.meta.url), 'utf8');
const gameSrc = read('web/game.js');
const arcsSrc = read('web/mid_late_arcs.js');
const f10Src = read('web/f10_choices.js');
const journalSrc = read('web/journal_ui.js');
const html = read('index.html');
const missions = normalizeMissions(JSON.parse(read('data/game/missions.json')));
const pois = JSON.parse(read('data/game/pois.json'));
const hazards = hazardsFromPois(pois);
const led = (...ids) => ids.reduce((l, id) => recordChoice(l, id, { day: 10 }), defaultChoiceLedger());

// ---------------------------------------------------------------------------
// 1. Choice ledger: shape, record, reload, migration
// ---------------------------------------------------------------------------
eq(defaultChoiceLedger(), { v: F10_LEDGER_VERSION, entries: [] }, 'fresh ledger is empty v1');
eq(CONSEQUENCE_SLOTS, ['checkpoint', 'pike-posters', 'council-tone', 'sam-line', 'wanted-heat', 'side-job'], 'six consequence slots');
for (const [id, c] of Object.entries(CHOICE_CATALOG)) {
  ok(Array.isArray(c.payoff) && c.payoff.length === 2, id + ' has exactly two payoffs');
  ok(c.payoff.every((s) => CONSEQUENCE_SLOTS.includes(s)), id + ' payoffs are real slots');
  ok(typeof c.label === 'string' && c.label.length > 2, id + ' has a label');
  ok(typeof c.words === 'string' && c.words.length > 4, id + ' has journal words');
  ok(c.payoff[0] !== c.payoff[1], id + ' payoffs are two different places');
}
let l = recordChoice(defaultChoiceLedger(), 'hide-sam', { day: 12 });
eq(l.entries.length, 1, 'record adds one entry');
eq(l.entries[0], { id: 'hide-sam', label: 'Hide Sam inside 1205', day: 12, payoff: ['sam-line', 'side-job'] }, 'entry keeps id, label, day, two payoffs');
l = recordChoice(l, 'hide-sam', { day: 13 });
eq(l.entries.length, 1, 'the same choice id is kept once');
eq(l.entries[0].day, 13, 'the same choice again updates the day');
ok(hasChoice(l, 'hide-sam') && !hasChoice(l, 'turn-in-sam'), 'hasChoice reads the ledger');
const rt = normalizeChoiceLedger(JSON.parse(JSON.stringify(led('hide-sam', 'pay-toll', 'confront-pike'))));
eq(rt.entries.map((e) => e.id), ['hide-sam', 'pay-toll', 'confront-pike'], 'ledger survives a JSON reload with order');
eq(rt.entries[2].payoff, ['pike-posters', 'council-tone'], 'reload keeps payoffs');
eq(normalizeChoiceLedger({ v: 1, entries: [{ id: 'pay-toll', day: 0 }, { id: '', day: 3 }, null, { id: 'nope', label: 'Mine', payoff: ['side-job', 'bogus'] }] }).entries.map((e) => e.id), ['pay-toll', 'nope'], 'normalize drops empty ids and keeps unknown ids with a label');
eq(normalizeChoiceLedger({ entries: [{ id: 'pay-toll', day: -4 }] }).entries[0].day, 1, 'day clamps to 1');
eq(normalizeChoiceLedger(null).entries.length, 0, 'null ledger defaults clean');
// Save file round trip: profile.flags.choiceLedger survives normalizeProfile.
const prof = defaultProfile(7);
prof.flags.choiceLedger = led('run-roadblock', 'tell-families');
const back = normalizeProfile(JSON.parse(JSON.stringify(prof)), 7);
eq(back.flags.choiceLedger.entries.map((e) => e.id), ['run-roadblock', 'tell-families'], 'choice ledger survives the profile save round trip');
// Old save migration: no choiceLedger, arc fields set.
const oldArc = { ...defaultMidLateState(), hideChoice: 'hide', defenseChoice: 'fences', tollPath: 'run', pikeStance: 'contradict', nathanChoice: 'tell', resolveChoice: 'families', samNameEarned: true, kinshipKnown: true, searchOutcome: 'hidden' };
const mig = migrateChoiceLedger(undefined, normalizeStoryState({}), oldArc, 15);
for (const id of ['hide-sam', 'build-fence', 'run-roadblock', 'pike-contradict', 'tell-nathan', 'tell-families', 'talk-sam']) ok(hasChoice(mig, id), 'old save migrates ' + id);
ok(!hasChoice(mig, 'read-note'), 'migrated name earned does not also write the coat tag');
eq(mig.entries.find((e) => e.id === 'run-roadblock').day, 15, 'migration stamps the day');
const mig2 = migrateChoiceLedger(undefined, {}, { ...defaultMidLateState(), hideChoice: 'turn-in', kinshipKnown: true, tollPath: 'criminal', resolveChoice: 'cut' }, 9);
for (const id of ['turn-in-sam', 'read-note', 'criminal-path', 'take-cut']) ok(hasChoice(mig2, id), 'old save migrates ' + id);
eq(migrateChoiceLedger(mig, {}, oldArc, 20).entries.length, mig.entries.length, 'an existing ledger is not re-migrated');
eq(migrateChoiceLedger(undefined, {}, defaultMidLateState(), 1).entries.length, 0, 'a clean old save migrates to an empty ledger');
eq(migrateChoiceLedger(undefined, {}, { ...defaultMidLateState(), yardJobs: ['job-fence', 'job-wood', 'job-water'] }, 4).entries.some((e) => e.id === 'build-fence'), true, 'three yard jobs migrate a yard entry');

// ---------------------------------------------------------------------------
// 2. Consequence hooks: pure, per choice, visible
// ---------------------------------------------------------------------------
eq(checkpointState(defaultChoiceLedger()).mode, 'toll', 'fresh: Redrock is a toll');
eq(checkpointState(led('pay-toll')), { ...checkpointState(led('pay-toll')), mode: 'pass', passToken: true }, 'pay = checkpoint pass');
ok(checkpointState(led('pay-toll')).label.includes('wave Eli through'), 'pass label is readable');
eq(checkpointState(led('ally-tollmen')).mode, 'pass', 'ally = checkpoint pass');
eq(checkpointState(led('run-roadblock')).mode, 'watched', 'run = checkpoint watches');
eq(checkpointState(led('criminal-path')).mode, 'locked', 'criminal = checkpoint locked');
ok(checkpointState(led('criminal-path')).label.includes('locked'), 'lock label is readable');
eq(checkpointState(led('pay-toll', 'criminal-path')).mode, 'locked', 'criminal overrides an earlier pay');
eq(checkpointState(led('run-roadblock', 'ally-tollmen')).mode, 'pass', 'ally overrides an earlier run');
eq(checkpointState(led('run-roadblock')).colour, '#7a1f1a', 'watched colour is dark red');
eq(pikePosters(defaultChoiceLedger()), { ...pikePosters(defaultChoiceLedger()), mode: 'quiet', posters: false, crew: 0 }, 'fresh: no Pike posters, no crew');
eq(pikePosters(led('pike-play-along')), { ...pikePosters(led('pike-play-along')), mode: 'power', posters: true, crew: 3 }, 'play-along: Pike keeps the Strip with a crew of three');
eq(pikePosters(led('ally-tollmen')).crew, 3, 'ally keeps the Pike crew');
eq(pikePosters(led('confront-pike')), { ...pikePosters(led('confront-pike')), mode: 'exposed', posters: true, crew: 0 }, 'confront: posters with no crew');
eq(pikePosters(led('tell-families')).mode, 'exposed', 'tell the families = exposed');
eq(pikePosters(led('take-cut')), { ...pikePosters(led('take-cut')), mode: 'paid', crew: 2 }, 'take a cut = paid crew of two');
eq(pikePosters(led('leave-pike')).mode, 'stay', 'leave the road = Pike stays');
eq(pikePosters(led('pike-play-along', 'confront-pike')).mode, 'exposed', 'the resolve choice overrides the Pike stance');
eq(pikeCrew(led('tell-families')), { count: 0, visible: false, label: 'No Pike crew on the Strip' }, 'exposed shows no crew');
eq(pikeCrew(led('take-cut')).visible, true, 'paid shows a crew');
ok(pikeCrew(led('take-cut')).label.includes('2 Pike crew'), 'crew label is readable');
eq(councilTone(defaultChoiceLedger()).tone, 'neutral', 'fresh council tone is neutral');
eq(councilTone(led('tell-families')).tone, 'warm', 'tell the families warms the council');
eq(councilTone(led('confront-pike')).tone, 'warm', 'confront Pike warms the council');
eq(councilTone(led('run-roadblock')).tone, 'cold', 'running the roadblock cools the council');
eq(councilTone(led('criminal-path')).tone, 'cold', 'going criminal cools the council');
eq(councilTone(led('ally-tollmen')).tone, 'cold', 'allying with the Tollmen cools the council');
eq(councilTone(led('s-owh-move-patrol')).tone, 'warm', 'On the Way Home warms the council');
ok(councilTone(led('run-roadblock')).line.includes('Eli ran the Redrock toll'), 'cold council line names the choice');
ok(councilTone(defaultChoiceLedger()).line.startsWith('The council notice reads'), 'council notice line is on the notice card');
eq(samLastLine(led('talk-sam'), {}).source, 'name', 'name earned is the last line');
eq(samLastLine(led('turn-in-sam'), {}).source, 'handed-over', 'handed over is the last line');
eq(samLastLine(led('send-sam-away'), {}).source, 'sent-away', 'sent away is the last line');
eq(samLastLine(led('read-note'), {}).source, 'coat-tag', 'coat tag is the last line');
eq(samLastLine(led('hide-sam'), {}).source, 'hidden', 'hidden Sam keeps his own counsel');
eq(samLastLine(defaultChoiceLedger(), {}).source, 'none', 'no choice yet: no last line');
eq(wantedHeat(defaultChoiceLedger(), 0), { level: 0, came: null, label: 'Wanted heat: quiet', hot: false }, 'fresh heat is quiet');
eq(wantedHeat(led('run-roadblock'), 3).came, 'run-roadblock', 'heat names the run choice');
ok(wantedHeat(led('run-roadblock'), 3).label.includes('the law is looking'), 'heat label at 3');
ok(wantedHeat(led('criminal-path'), 5).label.includes('hunters ride'), 'heat label at 5');
ok(wantedHeat(led('criminal-path'), 0).label.includes('on the record'), 'a criminal choice leaves a record even at 0');
eq(sideJobEffects(defaultChoiceLedger()), { courierOpen: false, noteLocked: false, passToken: false, label: 'Relay courier run: closed until Eli has a way past Redrock' }, 'fresh: courier closed, note job open');
eq(sideJobEffects(led('criminal-path')).noteLocked, true, 'criminal locks the note job');
eq(sideJobEffects(led('run-roadblock')).noteLocked, true, 'run locks the note job');
eq(sideJobEffects(led('criminal-path')).courierOpen, false, 'no pass: courier run stays closed');
eq(sideJobEffects(led('pay-toll')), { courierOpen: true, noteLocked: false, passToken: true, label: 'Relay courier run: OPEN — Eli has a way past Redrock' }, 'pay opens the courier run with a pass token');
eq(sideJobEffects(led('tell-families')).courierOpen, true, 'telling the families opens the courier run');
ok(sideJobEffects(led('criminal-path')).label.includes('LOCKED'), 'locked label is readable');
const cq = consequences(led('run-roadblock', 'tell-families', 'read-ledger', 'talk-sam'), { arcState: {}, wanted: 2 });
eq(cq.rows.length, 6, 'consequences reports six readable rows');
eq(cq.rows.map((r) => r.slot), CONSEQUENCE_SLOTS, 'rows are in slot order');
ok(cq.rows.every((r) => r.label && r.line && /^#[0-9a-fA-F]{6}$/.test(r.colour)), 'every row has label, line and a palette colour');
eq(cq.rows[3].line, 'Sam: “Samuel Thadberry.” He said his own name.', 'sam row reads the last line');
ok(cq.rows.every((r) => !/\d+\s*(trust|wanted\s*level)/i.test(r.line)), 'no trust or wanted number in the rows');

// ---------------------------------------------------------------------------
// 3. Side missions: data on the F2 shape, rotation, locks, ends
// ---------------------------------------------------------------------------
const side = missions.filter((m) => m.arc === 'side');
eq(side.map((m) => m.id), ['S_OWH', 'S_CHALK_1', 'S_CHALK_2', 'S_CHALK_3', 'S_SCRAP', 'S_COURIER'], 'six side missions in missions.json');
for (const m of side) {
  for (const key of MISSION_SHAPE) ok(m[key] !== undefined && m[key] !== null || key === 'next', m.id + ' has ' + key);
  ok(m.steps.length >= 1 && m.steps.every((s) => s.ask && s.target), m.id + ' steps carry ask and a real target');
  ok(m.failForward.length >= 1 && m.failForward.every((f) => f.ask && f.signal), m.id + ' has a fail-forward entry');
  for (const key of REWARD_SHAPE) ok(m.reward[key] !== undefined, m.id + ' reward has ' + key);
  eq(m.plate, false, m.id + ' never takes over the main HUD plate');
  eq(m.next, null, m.id + ' side jobs do not chain a main beat');
}
eq(findMission(missions, 'S_OWH').ask, 'Check the escort road before dusk', 'Della side job ask');
eq(findMission(missions, 'S_OWH').reward.material.chits, 3, 'On the Way Home pays 3 chits (Bible)');
eq(findMission(missions, 'S_OWH').reward.story.outcomes['move-patrol'].title, 'The patrol turns back', 'move-patrol outcome title');
eq(findMission(missions, 'S_OWH').reward.story.outcomes['leave-bed'].title, 'A bed at the bar', 'leave-bed outcome title');
eq(findMission(missions, 'S_SCRAP').reward.capability.label, 'The workbench is stocked', 'scrap run capability');
eq(findMission(missions, 'S_COURIER').reward.capability.id, 'relay-pass', 'courier run gives a pass token');
// The side jobs never become the active main mission on the HUD plate.
const ctx = { early: 'early-done', mid: 'glimpse', late: 'none', flags: {}, player: { x: HOME_SITE.x, y: HOME_SITE.y } };
ok(missionHud(missions, ctx).id === 'M1', 'the HUD plate stays on the main beat (M1), never a side job');
ok(!missionForStage(missions, 'side', 'none'), 'side missions are not matched as a main stage');
// Chalk rotation.
eq(CHALK_ROTATION, ['S_CHALK_1', 'S_CHALK_2', 'S_CHALK_3'], 'three chalkboard jobs');
eq([1, 2, 3, 4, 5, 6].map(chalkboardJobForDay), ['S_CHALK_1', 'S_CHALK_2', 'S_CHALK_3', 'S_CHALK_1', 'S_CHALK_2', 'S_CHALK_3'], 'the chalkboard rotates by day number');
eq(chalkboardJobForDay(0), 'S_CHALK_1', 'day 0 clamps to day 1');
eq(boardModel(defaultStoryState(), defaultChoiceLedger(), 2).chalk, 'S_CHALK_2', 'boardModel names today’s chalk job');
eq(boardModel(defaultStoryState(), led('run-roadblock'), 3).chalkLocked, true, 'boardModel: note job locked after a run');
eq(boardModel(defaultStoryState(), led('pay-toll'), 3).chalkLocked, false, 'boardModel: note job open after paying');
// Sides sites sit outside every hazard radius.
const sideSites = Object.entries(SIDE_SITES).map(([id, p]) => ({ id: 'SIDE:' + id, x: p.x, y: p.y }));
eq(sitesInsideHazards(sideSites, hazards), [], 'no side-job site sits inside a hazard radius');
eq(sitesInsideHazards([...STORY_SITES], hazards), [], 'no story site sits inside a hazard radius');
eq(SIDE_SITES.board, DELLA_SITE, 'the board is at the Last Stop');
eq(SIDE_SITES.checkpoint, TOLL_CHECKPOINT, 'the courier run ends at Redrock');
eq(SIDE_SITES.courier, RELAY_SITE, 'the courier run starts at Relay');
ok(Math.abs(SIDE_SITES.escort.x - (ESCORT_ROAD.from.x + ESCORT_ROAD.to.x) / 2) <= 1 && Math.abs(SIDE_SITES.escort.y - (ESCORT_ROAD.from.y + ESCORT_ROAD.to.y) / 2) <= 1, 'the escort step is the middle of the escort road');
eq(SIDE_SITES.cache, GLIMPSE_SITE, 'chalk cache step at the ridge');
eq(SIDE_SITES.note, NATHAN_SITE, 'chalk note step at Nathan’s wall');
eq(sideJobTargetSite('S_COURIER', 1), RELAY_SITE, 'courier step 1 at Relay');
eq(sideJobTargetSite('S_COURIER', 2), TOLL_CHECKPOINT, 'courier step 2 at Redrock');
// Model / offer cards and every side path ends.
const s0 = defaultStoryState();
eq(sideOfferCard('board', s0, defaultChoiceLedger(), 1, {}).choices.map((c) => c.id), ['take-owh', 'take-chalk'], 'board offers On the Way Home and tonight’s chalk job');
eq(sideOfferCard('relay', s0, defaultChoiceLedger(), 1, {}).choices.map((c) => c.id), ['take-courier'], 'Relay offers the courier run');
eq(sideOfferCard('scrap', s0, defaultChoiceLedger(), 1, {}).choices.map((c) => c.id), ['take-scrap'], 'the workbench offers the scrap run');
eq(sideOfferCard('board', s0, led('run-roadblock'), 3, {}).choices.map((c) => c.id), ['take-owh', 'take-chalk'], 'the locked note job is not offered as a choice');
ok(sideOfferCard('board', s0, led('run-roadblock'), 3, {}).prompt.includes('locked tonight'), 'the board says the note job is locked');
ok(sideOfferCard('relay', s0, led('pay-toll'), 1, {}).prompt.includes('open'), 'Relay says the courier run is open after paying');
ok(sideOfferCard('relay', s0, led('criminal-path'), 1, {}).prompt.includes('needs a way past Redrock'), 'Relay says the courier run is closed without a pass');
// On the Way Home: take then choose -- both choices complete and pay once.
for (const path of ['move-patrol', 'leave-bed']) {
  let sideState = defaultSideState();
  let r = applySideChoice(sideState, defaultChoiceLedger(), 5, 'take-owh', {});
  eq(r.side, { v: 1, job: 'S_OWH', step: 1, choice: 'unset' }, 'OWH take opens the job (' + path + ')');
  eq(r.choice, 's-owh', 'taking OWH lands in the choice ledger');
  r = applySideChoice(r.side, defaultChoiceLedger(), 5, path, {});
  ok(r.done && r.missionId === 'S_OWH' && r.side.choice === path, 'OWH ' + path + ' completes the job');
  eq(r.choice, 's-owh-' + path, 'OWH ' + path + ' lands in the ledger');
  eq(r.side.job, 'none', 'OWH ' + path + ' clears the active job');
  const save = { profile: defaultProfile(3), story: normalizeStoryState({ side: r.side }), midLate: null };
  const done = completeMission(save, missions, 'S_OWH', { outcome: path, day: 5 });
  eq(done.granted.chits, 3, 'OWH pays 3 chits once (' + path + ')');
  eq(done.row.story.title, path === 'move-patrol' ? 'The patrol turns back' : 'A bed at the bar', 'OWH completion card title matches the choice (' + path + ')');
  ok(done.story.missionsDone.some((m) => m.id === 'S_OWH'), 'OWH completion is recorded (' + path + ')');
  const again = completeMission({ profile: done.profile, story: done.story, midLate: null }, missions, 'S_OWH', { day: 6 });
  ok(again.already && again.row === null, 'OWH never pays twice (' + path + ')');
}
// Chalkboard jobs: each of the three rotates in, runs and completes.
for (const day of [1, 2, 3]) {
  const job = chalkboardJobForDay(day);
  let r = applySideChoice(defaultSideState(), defaultChoiceLedger(), day, 'take-chalk', {});
  eq(r.side.job, job, 'day ' + day + ' takes ' + job);
  eq(sideJobTargetSite(r.side.job, r.side.step), SIDE_SITES[{ S_CHALK_1: 'cache', S_CHALK_2: 'door', S_CHALK_3: 'note' }[job]], 'day ' + day + ' step target is set');
  r = applySideChoice(r.side, defaultChoiceLedger(), day, 'do-job', {});
  ok(r.done && r.missionId === job && r.side.job === 'none', job + ' do-job completes');
  ok(findMission(missions, job).reward.material.chits >= 2, job + ' pays chits on the F2 mission');
}
// The note job locks after a run and opens with a pass.
ok(!applySideChoice(defaultSideState(), led('run-roadblock'), 3, 'take-chalk', {}).done && applySideChoice(defaultSideState(), led('run-roadblock'), 3, 'take-chalk', {}).side.job === 'none', 'note job refuses to start after a run');
ok(applySideChoice(defaultSideState(), led('run-roadblock'), 3, 'take-chalk', {}).line.includes('locked'), 'locked note job says why');
eq(applySideChoice(defaultSideState(), led('pay-toll'), 3, 'take-chalk', {}).side.job, 'S_CHALK_3', 'note job opens with a pass');
eq(applySideChoice(defaultSideState(), led('run-roadblock'), 1, 'take-chalk', {}).side.job, 'S_CHALK_1', 'the other chalk jobs still open after a run');
// Drop.
let dr = applySideChoice(defaultSideState(), defaultChoiceLedger(), 1, 'take-owh', {});
dr = applySideChoice(dr.side, defaultChoiceLedger(), 1, 'drop-job', {});
eq(dr.side, defaultSideState(), 'drop-job clears the active job');
// Scrap run: short of stock keeps the job; enough pays the cost and completes.
let sc = applySideChoice(defaultSideState(), defaultChoiceLedger(), 4, 'take-scrap', {});
eq(sc.side, { v: 1, job: 'S_SCRAP', step: 1, choice: 'unset' }, 'scrap take opens the job');
eq(SIDE_COST.S_SCRAP, { metal: 6, cloth: 4 }, 'scrap run asks 6 metal and 4 cloth');
let scShort = applySideChoice(sc.side, defaultChoiceLedger(), 4, 'hand-in', { stock: { metal: 5, cloth: 9 } });
ok(!scShort.done && scShort.side.job === 'S_SCRAP' && scShort.line.includes('Not enough'), 'short stock keeps the scrap job open (fail-forward)');
ok(sideJobCard({ side: sc.side }, defaultChoiceLedger(), 4, { stock: { metal: 5, cloth: 9 } }).choices.map((c) => c.id).join() === 'not-yet', 'the card only offers not-yet when short');
const scCard = sideJobCard({ side: sc.side }, defaultChoiceLedger(), 4, { stock: { metal: 6, cloth: 4 } });
eq(scCard.choices.map((c) => c.id), ['hand-in', 'drop-job'], 'the card offers hand-in when the pack is full');
let scDone = applySideChoice(sc.side, defaultChoiceLedger(), 4, 'hand-in', { stock: { metal: 6, cloth: 4 } });
ok(scDone.done && scDone.missionId === 'S_SCRAP' && scDone.cost.metal === 6 && scDone.cost.cloth === 4, 'scrap hand-in completes and charges the cost');
eq(findMission(missions, 'S_SCRAP').reward.material.chits, 2, 'scrap run reward is the built value');
// Courier run: take at Relay, ride at Redrock; pass needs a way through; ditch always works.
let co = applySideChoice(defaultSideState(), led('criminal-path'), 4, 'take-courier', {});
eq(co.side, { v: 1, job: 'S_COURIER', step: 1, choice: 'unset' }, 'courier take opens at Relay');
co = applySideChoice(co.side, led('criminal-path'), 4, 'take-packet', {});
eq(co.side.step, 2, 'taking the packet moves the courier to Redrock');
eq(sideJobCard({ side: co.side }, led('criminal-path'), 4, {}).choices.map((c) => c.id), ['ride-ditch'], 'locked checkpoint only offers the ditch road');
const coDitch = applySideChoice(co.side, led('criminal-path'), 4, 'ride-ditch', {});
ok(coDitch.done && coDitch.missionId === 'S_COURIER' && coDitch.choice === 's-courier-ditch' && coDitch.passToken === false, 'ditch road completes the courier run with no pass');
eq(sideJobCard({ side: co.side }, led('pay-toll'), 4, {}).choices.map((c) => c.id), ['ride-pass', 'ride-ditch'], 'a pass offers pass or ditch');
const coPass = applySideChoice(co.side, led('pay-toll'), 4, 'ride-pass', {});
ok(coPass.done && coPass.passToken === true && coPass.choice === 's-courier-pass', 'pass ride completes the courier run with a pass token');
ok(applySideChoice(co.side, led('criminal-path'), 4, 'ride-pass', {}).passToken === false, 'no pass: ride-pass falls back to the ditch road');
eq(findMission(missions, 'S_COURIER').reward.material.chits, 3, 'courier run reward is the built value');
// Prompts name the job in plain words.
ok(sideJobPrompt(s0, defaultChoiceLedger(), 1, {}).label.includes('chalkboard'), 'board prompt label');
ok(sideJobPrompt({ side: { v: 1, job: 'S_OWH', step: 1, choice: 'unset' } }, defaultChoiceLedger(), 1, {}).label.includes('On the Way Home'), 'OWH prompt label');
ok(sideJobPrompt({ side: { v: 1, job: 'S_COURIER', step: 2, choice: 'unset' } }, defaultChoiceLedger(), 1, {}).label.includes('Redrock'), 'courier step 2 prompt label');

// ---------------------------------------------------------------------------
// 4. Combined-failure walker: early + mid + late, ending reachable
// ---------------------------------------------------------------------------
const inp = combinedFailureInputs();
eq(inp.wanted, 5, 'walker input: wanted 5');
eq(inp.chits, 0, 'walker input: 0 chits');
eq(inp.letter, false, 'walker input: no letter');
ok(inp.samGone === true && inp.deadContacts.length >= 8, 'walker input: all contacts dead + Sam gone');
const all = walkCombinedFailureAllChoices();
eq(all.map((r) => r.resolveChoice), RESOLVE_CHOICES_ALL, 'walker runs every resolve choice');
for (const r of all) {
  ok(r.ok, 'combined failure ' + r.resolveChoice + ' reaches the ending: ' + r.mismatches.join('; '));
  ok(r.beats.early && r.beats.mid && r.beats.late && r.beats.ending && r.beats.ledgerRead, 'combined failure covers early, mid, late, ledger and ending (' + r.resolveChoice + ')');
  eq(r.resolveChoiceSet, r.resolveChoice, 'walker records the resolve choice ' + r.resolveChoice);
  eq(r.endingCard.title, 'MAIN STORY COMPLETE · FREE ROAM', 'walker names the ending card');
  eq(r.mismatches, [], 'no mismatches on ' + r.resolveChoice);
}
const raw = walkFullStoryEverythingGone({ resolveChoice: 'leave' });
eq(raw.ok, true, 'raw combined walker ok for leave');
ok(raw.story.early === 'early-done' && raw.state.mid === 'mid-done' && raw.state.late === 'late-done', 'raw walker state: early-done, mid-done, late-done');
ok(raw.state.samAlive === false && raw.state.ledgerFound === true && raw.state.resolveChoice === 'leave', 'raw walker: Sam gone, ledger found, leave recorded');
ok(raw.steps.some((s) => s.phase === 'early') && raw.steps.some((s) => s.phase === 'mid-late'), 'raw walker steps cover early and mid-late');
const aligned = combinedFailureSummary();
eq(aligned.ok, true, 'default summary ok');

// ---------------------------------------------------------------------------
// 5. Wiring: no auto-picks, ledger reaches the save, consequences reach the world
// ---------------------------------------------------------------------------
const codeOnly = (src) => src.split('\n').filter((ln) => !/^\s*\/\//.test(ln)).join('\n');
ok(!/anywhere:\s*true/.test(codeOnly(gameSrc)), 'no { anywhere: true } code in game.js');
ok(!/anywhere:\s*true/.test(codeOnly(f10Src)), 'no { anywhere: true } in f10_choices.js');
ok(/let choiceLedger = migrateChoiceLedger\(/.test(gameSrc), 'game.js loads the choice ledger with migration');
ok(/survivalProfile\.flags\.choiceLedger = normalizeChoiceLedger\(choiceLedger\)/.test(gameSrc), 'persistStory saves the choice ledger');
ok(/recordLedgerChoice\(MID_CHOICE_LEDGER_ID\[c\.id\]/.test(gameSrc), 'mid card choices record into the ledger');
ok(/recordLedgerChoice\(lid\)/.test(gameSrc), 'late card choices record into the ledger');
ok(/applySideChoice\(storyState\.side, choiceLedger/.test(gameSrc), 'side job choices run through applySideChoice');
ok(/window\.__rsw\.choiceLedger = /.test(gameSrc) && /window\.__rsw\.worldConsequences = /.test(gameSrc), 'choiceLedger and worldConsequences probes exist');
ok(/window\.__rsw\.contactsWalker = /.test(gameSrc), 'contactsWalker probe exists in the browser build');
ok(/const sideAct = sideJobUseAction\(\)/.test(gameSrc) && /if \(action === 'side'\) return applySideJobUse\(\)/.test(gameSrc), 'side jobs hang off the real Use action at the site');
ok(/for\(const o of lateWorld\.roadblockPosts\) o\.material\.color\.set\(cq\.checkpoint\.colour\)/.test(gameSrc), 'the checkpoint roadblock colour follows the ledger');
ok(/lateWorld\.crew\.forEach\(\(f,i\)=>\{ f\.visible=arrived&&!!cq\.pikeCrew\.visible&&i<cq\.pikeCrew\.count; \}\)/.test(gameSrc), 'the Pike crew figures follow the ledger');
ok(/for\(const x of lateWorld\.exposed\) x\.visible=exposed/.test(gameSrc), 'the EXPOSED strip on the Pike posters follows the ledger');
ok(/if\(lateWorld\.noticeBoard\) lateWorld\.noticeBoard\.material\.color\.set\(cq\.councilTone\.colour\)/.test(gameSrc), 'the council notice colour follows the ledger');
ok(/card\.prompt \+= ' ' \+ cq\.councilTone\.line/.test(gameSrc) && /card\.prompt \+= ' ' \+ cq\.pikePosters\.line/.test(gameSrc) && /card\.prompt \+= ' ' \+ cq\.checkpoint\.line/.test(gameSrc), 'the choice cards read the consequence lines');
ok(/consequences: consequencesNow\(\), side: sideStateInfo\(\)/.test(gameSrc), 'journalModelNow passes the consequences and the side job');
ok(/WHAT CAME BACK/.test(journalSrc) && /SIDE JOB/.test(journalSrc), 'the journal shows WHAT CAME BACK and SIDE JOB');
// Journal model reads them.
const jm = journalModel(missions, { ...ctx, story: normalizeStoryState({ side: { v: 1, job: 'S_OWH', step: 1, choice: 'unset' } }), consequences: cq, side: { job: 'S_OWH', title: 'ON THE WAY HOME', ask: 'The escort road is quiet.', step: 'Move the last patrol' } });
eq(jm.consequences.length, 6, 'journal model carries six consequence rows');
eq(jm.consequences[0].slot, 'checkpoint', 'journal model keeps the slot');
ok(jm.side && jm.side.job === 'S_OWH' && jm.side.title === 'ON THE WAY HOME', 'journal model carries the side job');
eq(jm.active.id, 'M1', 'journal NOW stays the main mission');
// Remembered words: each recorded choice lands in the story ledger once.
const storyLedger = normalizeStoryState({});
eq(journalModel(missions, { ...ctx, story: storyLedger }).consequences.length, 0, 'no consequences rows without a ledger');
ok(/pick the late action itself|applyMidLateUse/.test(arcsSrc) === false || !/anywhere/.test(gameSrc.split('function midLateUseAction')[1].split('function openLateChoiceCard')[0]), 'midLateUseAction has no anywhere path');
// Prices and rewards stay as built (F5/F6): nothing retuned.
eq(TOLL_COST, 4, 'the toll is still 4 chits');
eq(tollCostFor(0), 4, 'toll at heat 0 is 4 chits');
eq(tollCostFor(5), 6, 'toll at heat 5 is 6 chits');
eq(findMission(missions, 'E8').reward.material.chits, 5, 'E8 reward unchanged');
eq(findMission(missions, 'L2').reward.material.chits, 4, 'L2 reward unchanged');
eq(findMission(missions, 'L6').reward.material.chits, 6, 'L6 reward unchanged');
eq(findMission(missions, 'M1').reward.material.chits, 2, 'M1 reward unchanged');
// Card fit: side cards use the late-card cap and 50 px buttons.
ok(html.includes('#npc-dialogue button { min-height: 50px; font-size: 18px; }'), '50 px buttons on phones');
ok(html.includes('body.survival-mode #npc-dialogue.late-card { max-height: min(56vh, 480px); }'), 'side cards use the late-card cap');
for (const c of [sideOfferCard('board', s0, defaultChoiceLedger(), 1, {}), sideOfferCard('board', s0, led('run-roadblock'), 3, {}), sideOfferCard('relay', s0, defaultChoiceLedger(), 1, {}), sideOfferCard('scrap', s0, defaultChoiceLedger(), 1, {}),
  sideJobCard({ side: { v: 1, job: 'S_OWH', step: 1, choice: 'unset' } }, defaultChoiceLedger(), 1, {}), sideJobCard({ side: { v: 1, job: 'S_SCRAP', step: 1, choice: 'unset' } }, defaultChoiceLedger(), 1, { stock: { metal: 6, cloth: 4 } }), sideJobCard({ side: { v: 1, job: 'S_COURIER', step: 2, choice: 'unset' } }, led('pay-toll'), 1, {})]) {
  ok(c.choices.length >= 1 && c.choices.length <= 4, c.id + ' has 1..4 buttons');
  ok(c.choices.every((x) => x.label.length <= 60), c.id + ' labels are short');
  ok(c.name.length <= 46, c.id + ' title fits one line at 390 px');
}
// normalizeSideState robustness.
eq(normalizeSideState({ job: 'S_OWH', step: 9, choice: 'nope' }), { v: 1, job: 'S_OWH', step: 3, choice: 'unset' }, 'side state clamps step and choice');
eq(normalizeSideState({ job: 'bogus', step: 2 }).job, 'none', 'unknown side job defaults to none');
ok(normalizeMidLateState(JSON.parse(JSON.stringify(defaultMidLateState()))).mid === 'none', 'arc state untouched');

// F10 fix pass: radio cards fit 390x844 with no inner scroll, clear the stick,
// buttons >= 50 px, the guide chip hides while a radio card is up, and the
// stageLate probe resets mainDone.
const hudSrc = read('web/survival_hud.js');
const radioBtn = hudSrc.match(/#rsw-survival-hud \.sh-radio-card button \{[^}]*min-height:\s*(\d+)px/);
ok(radioBtn && Number(radioBtn[1]) >= 50, 'radio card buttons are at least 50 px: ' + (radioBtn && radioBtn[1]) + ' px');
const phoneRadio = hudSrc.match(/@media \(max-width: 520px\) and \(min-height: 700px\) \{([\s\S]*?)\n\}/);
ok(!!phoneRadio, 'portrait phone radio card block exists');
const radioCap = phoneRadio ? phoneRadio[1].match(/max-height:\s*min\(calc\(100vh - (\d+)px\), (\d+)px\)/) : null;
ok(!!radioCap, 'phone radio card has a viewport cap');
const radioMaxH = radioCap ? Math.min(844 - Number(radioCap[1]), Number(radioCap[2])) : 0;
ok(radioMaxH > 0 && 150 + 59 + radioMaxH <= 844 - 222 - 104, 'phone radio card clears the stick at 390x844: 150 + 59 + ' + radioMaxH + ' <= ' + (844 - 222 - 104));
ok(phoneRadio && /\.sh-radio-actions \{[^}]*position: static/.test(phoneRadio[1]), 'phone radio actions are static (no inner scroll)');
ok(phoneRadio && /\.sh-radio-body \{[^}]*font-size:\s*15px/.test(phoneRadio[1]), 'phone radio body text is 15 px');
ok(html.includes('body:has(#rsw-survival-hud.sh-radio-on) #guide-hud') && html.includes('body:has(#rsw-survival-hud.sh-radio-on) #hint'), 'guide hint chip and hint hide while a radio card is up');
ok(hudSrc.includes('radioCard.scrollTop = 0;') && /api\.radioCall = function radioCall/.test(hudSrc), 'radioCall resets the card scroll on open');
ok(gameSrc.includes("midLateArcs.load({ ...midLateArcs.getState(), mid: 'mid-done', mainDone: false, ...extra, late });"), 'stageLate resets mainDone so a late beat can be re-staged on a late-done save');
// A short radio card whose content fits never scrolls at the phone sizes.
ok(!/bottom: -10px/.test((phoneRadio || [''])[1]), 'phone radio actions drop the sticky negative bottom offset');

console.log(`f10 PASS (${n} checks)`);
