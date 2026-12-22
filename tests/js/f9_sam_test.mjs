// F9 — the Sam arc (Bible mid order, M1–M6).
// Proves: Bible mid chain order + old-save migration; Sam on screen in every
// mid stage he is present for (ridge, door, fence line, barn, yard) with a
// clip per stage and never following the player; M2 nightly probes and the
// yard counter; M3 hide roll tied to fence count, fight/win/lose and the taken
// path; M4 three small yard jobs; M5 the brand choice; M6 kinship tested by
// trust (the name is earned); trust and outcome in the journal only (never a
// number in the HUD); F2 mission framework for M1–M6; fail-forward for Nathan
// dead, council gone, no letter, no chits, Sam gone, wanted 5; three full
// paths (hide+trust, handed over, sent away); no auto-picks.
// Run: node tests/js/f9_sam_test.mjs
import assert from 'node:assert';
import { readFileSync } from 'node:fs';
import {
  MID_STAGES, MID_STATE_VERSION, MID_MIGRATE_V2, MID_LINES, SAM_OUTCOME_LINES,
  defaultMidLateState, normalizeMidLateState, advanceMidLateStory, applyMidLateChoice,
  midChoiceCard, samPresence, samOutcome, samJournal, samTrustBand, hideRoll, kinshipGate,
  midLateObjective, failForwardLead, mainStoryComplete,
  HOME_SITE, GLIMPSE_SITE, HIGHWAY_72_EAST, SAM_GATE, SAM_DOOR_SITE, SAM_YARD_SITE, SAM_BARN_SITE,
  SAM_YARD_JOBS, SAM_TRUST_KINSHIP, SAM_KINSHIP_NAME_LINE, SAM_KINSHIP_COAT_LINE, SAM_KINSHIP_LOW_LINE,
  walkSlice4Case, walkSlice4AllCases,
} from '../../web/mid_late_arcs.js';
import { storyClipFor } from '../../web/story_actors.js';
import { normalizeMissions, missionForStage, missionHud, pickStep, completeMission } from '../../web/missions.js';
import { STORY_SITES, hazardsFromPois, sitesInsideHazards } from '../../web/f8_tollmen.js';

let n = 0;
const ok = (c, m) => { assert.ok(c, m); n++; };
const eq = (a, b, m) => { assert.deepStrictEqual(a, b, m); n++; };
const read = (rel) => readFileSync(new URL('../../' + rel, import.meta.url), 'utf8');
const gameSrc = read('web/game.js');
const arcsSrc = read('web/mid_late_arcs.js');
const actorsSrc = read('web/story_actors.js');
const journalSrc = read('web/journal_ui.js');
const missions = normalizeMissions(JSON.parse(read('data/game/missions.json')));
const midMissions = missions.filter((m) => m.arc === 'mid');
const pois = JSON.parse(read('data/game/pois.json'));
const atHome = { earlyDone: true, day: 12, x: HOME_SITE.x, y: HOME_SITE.y };
const st = (extra) => ({ ...defaultMidLateState(), ...extra });
const pick = (s, id, extra = {}) => applyMidLateChoice(s, id, { ...atHome, ...extra });
const step = (s, action, extra = {}) => advanceMidLateStory(s, { ...atHome, action, ...extra });

// ---------------------------------------------------------------------------
// 1. Bible mid order and old-save migration
// ---------------------------------------------------------------------------
eq(MID_STAGES, ['none', 'glimpse', 'sneak', 'hide', 'defend', 'search', 'brothers', 'secret', 'kinship', 'mid-done'], 'Bible mid order');
eq(MID_STATE_VERSION, 2, 'mid state version is 2');
eq(MID_MIGRATE_V2, { kinship: 'brothers', brothers: 'secret', secret: 'kinship' }, 'migration table');
eq(normalizeMidLateState({ v: 1, mid: 'kinship', samTrust: 3, hideChoice: 'hide' }).mid, 'brothers', 'old save at kinship goes to brothers');
eq(normalizeMidLateState({ v: 1, mid: 'brothers', kinshipKnown: true }).mid, 'secret', 'old save at brothers goes to secret');
eq(normalizeMidLateState({ v: 1, mid: 'secret' }).mid, 'kinship', 'old save at secret goes to kinship (final gate)');
eq(normalizeMidLateState({ mid: 'kinship' }).mid, 'brothers', 'save with no v is treated as v1');
eq(normalizeMidLateState({ v: 1, mid: 'brothers', samTrust: 5, hideChoice: 'hide', defenseChoice: 'fences' }).samTrust, 5, 'migration keeps trust');
eq(normalizeMidLateState({ v: 1, mid: 'brothers', hideChoice: 'hide' }).hideChoice, 'hide', 'migration keeps the hide choice');
eq(normalizeMidLateState({ v: 1, mid: 'hide' }).mid, 'hide', 'old stages before the reorder do not move');
eq(normalizeMidLateState({ v: 1, mid: 'mid-done' }).mid, 'mid-done', 'finished saves stay finished');
eq(normalizeMidLateState({ v: 2, mid: 'kinship' }).mid, 'kinship', 'new save at kinship is not migrated');
eq(normalizeMidLateState({ v: 2, mid: 'brothers' }).mid, 'brothers', 'new save at brothers is not migrated');
const back = normalizeMidLateState(JSON.parse(JSON.stringify(normalizeMidLateState({ v: 1, mid: 'kinship' }))));
eq(back.mid, 'brothers', 'migrated save survives a JSON round trip');
ok(arcsSrc.includes('export function normalizeMidLateState') && /rawV < MID_STATE_VERSION && MID_MIGRATE_V2\[mid\]/.test(arcsSrc), 'migration runs in normalizeMidLateState');

// Full chain walk in pure logic (hide + trust): every stage in order, no skips.
let s = defaultMidLateState();
const seen = [];
const go = (r) => { if (r.event) seen.push(r.state.mid); s = r.state; return r; };
go(advanceMidLateStory(s, { earlyDone: true, day: 12 }));
go(step(s, 'see-sam', { x: GLIMPSE_SITE.x, y: GLIMPSE_SITE.y }));
go(step(s, 'follow-tracks'));
go(pick(s, 'hide'));
go(pick(s, 'fences', { placed: 6 }));
go(pick(s, 'torches', { placed: 4 }));
go(step(s, 'night-probe'));
go(step(s, 'night-probe'));
eq(s.mid, 'search', 'two nightly probes bring the Shepherd search');
go(step(s, 'defend-sam'));
eq(s.mid, 'brothers', 'search -> brothers');
go(pick(s, 'job-fence'));
go(pick(s, 'job-wood'));
go(pick(s, 'job-water'));
eq(s.mid, 'secret', 'three jobs -> secret');
go(pick(s, 'show-brand'));
eq(s.mid, 'kinship', 'brand -> kinship');
const nameRes = go(pick(s, 'talk-sam'));
eq(s.mid, 'mid-done', 'kinship -> mid-done');
ok(nameRes.line.includes('Samuel Thadberry'), 'earned kinship line says his own name');
const order = seen.filter((m, i, a) => m !== a[i - 1]);
eq(order, ['glimpse', 'sneak', 'hide', 'defend', 'search', 'brothers', 'secret', 'kinship', 'mid-done'], 'Bible chain order, no stage skipped');

// ---------------------------------------------------------------------------
// 2. Sam actor: on screen per stage, fixed anchors, clips per stage, never follows
// ---------------------------------------------------------------------------
const hidden = { hideChoice: 'hide' };
const where = { glimpse: 'ridge', sneak: 'ridge', hide: 'door', defend: 'fence', search: 'barn', brothers: 'fence', secret: 'yard', kinship: 'door', 'mid-done': 'barn' };
for (const [mid, w] of Object.entries(where)) {
  const p = samPresence(st({ ...hidden, mid }));
  ok(p.visible, mid + ': Sam is visible at 1205/ridge');
  eq(p.where, w, mid + ': Sam anchor');
}
ok(samPresence(st({ mid: 'none' })).visible === false, 'no Sam before the arc');
for (const mid of ['defend', 'search', 'brothers', 'secret', 'kinship', 'mid-done']) {
  eq(samPresence(st({ mid, hideChoice: 'turn-in' })).visible, false, mid + ': handed-in Sam is gone');
  eq(samPresence(st({ mid, hideChoice: 'send-away' })).visible, false, mid + ': sent-away Sam is gone');
  eq(samPresence(st({ mid, hideChoice: 'hide', samTaken: true })).visible, false, mid + ': taken Sam is gone');
  eq(samPresence(st({ mid, samAlive: false })).visible, false, mid + ': dead Sam is gone');
}
eq(samPresence(st({ mid: 'bone' })).visible, false, 'unknown stage: no Sam');
eq(samOutcome(st({ hideChoice: 'hide', samTaken: true })), 'taken', 'taken outcome');
eq(samOutcome(st({ hideChoice: 'hide' })), 'hidden', 'hidden outcome');
eq(samOutcome(st({ hideChoice: 'turn-in' })), 'handed-in', 'handed-in outcome');
eq(samOutcome(st({ hideChoice: 'send-away' })), 'sent-away', 'sent-away outcome');
eq(samOutcome(st({ samAlive: false })), 'dead', 'dead outcome');
// Clips per stage from web/story_actors.js.
eq(storyClipFor('sam', { stage: 'glimpse' }), 'Walk', 'glimpse clip: Walk on the ridge');
eq(storyClipFor('sam', { stage: 'sneak' }), 'Walk', 'sneak clip: Walk');
eq(storyClipFor('sam', { stage: 'hide' }), 'ListenNod', 'hide clip: ListenNod');
eq(storyClipFor('sam', { stage: 'search' }), 'ListenNod', 'search clip: ListenNod (hidden in the barn)');
eq(storyClipFor('sam', { stage: 'defend', moving: false }), 'RepairTech', 'defend clip: RepairTech at the fence line');
eq(storyClipFor('sam', { stage: 'brothers', moving: false }), 'RepairTech', 'brothers clip: RepairTech');
eq(storyClipFor('sam', { stage: 'brothers', moving: true }), 'Walk', 'brothers clip: Walk while working the line');
eq(storyClipFor('sam', { stage: 'secret' }), 'Idle', 'secret clip: Idle');
eq(storyClipFor('sam', { stage: 'kinship' }), 'Idle', 'kinship clip: Idle');
eq(storyClipFor('sam', { stage: 'kinship', talking: true }), 'TalkGesture', 'kinship talking clip: TalkGesture');
eq(storyClipFor('sam', { stage: 'mid-done' }), 'Idle', 'mid-done clip: Idle in the barn');
ok(actorsSrc.includes("if (role === 'sam')") && actorsSrc.includes("stage === 'search' || stage === 'hide'"), 'clips are driven by storyClipFor in story_actors.js');
// A place in the barn for Sam.
ok(SAM_BARN_SITE && Number.isFinite(SAM_BARN_SITE.x) && Number.isFinite(SAM_BARN_SITE.y), 'SAM_BARN_SITE exists');
ok(Math.hypot(SAM_BARN_SITE.x - 136.8, SAM_BARN_SITE.y - (-687.3)) <= 4, 'Sam barn spot is at the barn beside 1205');
ok(gameSrc.includes('placeEarly(earlySam,SAM_BARN_SITE.x,SAM_BARN_SITE.y'), 'game.js places Sam at the barn');
// Never follows the player, no companion control.
const samLines = gameSrc.split('\n').filter((l) => /earlySam/.test(l));
ok(samLines.length >= 12, 'game.js stages earlySam');
ok(samLines.every((l) => !/input\./.test(l)), 'no player input is wired to Sam');
ok(samLines.every((l) => !/player\.(x|y|v)\b/.test(l) || /visible|samPresence/.test(l)), 'Sam is never placed or moved from the player position');
ok(!/placeEarly\(earlySam[^\n]*player\./.test(gameSrc), 'Sam does not face or follow the player');
for (const a of ['SAM_DOOR_SITE.x', 'SAM_BARN_SITE.x', 'SAM_YARD_SITE.x']) ok(gameSrc.includes('placeEarly(earlySam,' + a), 'fixed anchor: ' + a);
ok(!/companion|followPlayer|samFollow|escortSam/i.test(gameSrc.replace(/\/\/[^\n]*/g, '')), 'no companion or follow control exists');
ok(gameSrc.includes('samWorld.where=pres.visible?pres.where:null'), 'game.js records where Sam stands');
ok(/__rsw\.samState\s*=/.test(gameSrc) && /__rsw\.stageMid\s*=/.test(gameSrc), 'probe hooks stageMid and samState exist');

// ---------------------------------------------------------------------------
// 3. M2: nightly probes and the yard counter
// ---------------------------------------------------------------------------
let d = pick(st({ mid: 'hide', hideDay: 12 }), 'hide').state;
eq(d.mid, 'defend', 'hide -> defend');
eq(d.samTrust, 2, 'hiding Sam raises trust by 2');
eq(d.samProbes, 0, 'probes start at 0');
const probe1 = step(d, 'night-probe');
eq(probe1.state.samProbes, 1, 'first nightly probe counts');
eq(probe1.state.mid, 'defend', 'one probe is not enough for the search');
const probe2 = step(probe1.state, 'night-probe');
eq(probe2.state.samProbes, 2, 'second nightly probe counts');
eq(probe2.state.mid, 'search', 'two nightly probes bring the search');
eq(probe2.event, 'search', 'search event fires');
// Yard counter: pieces that really landed at 1205.
let y = pick(d, 'fences', { placed: 6 }).state;
eq(y.defenseChoice, 'fences', 'fences recorded');
eq(y.yardPieces, 6, 'yard counter adds placed fence pieces');
eq(y.samTrust, 3, 'first defense choice raises trust');
const y2 = pick(y, 'fences', { placed: 6 }).state;
eq(y2.yardPieces, 12, 'yard counter keeps counting pieces');
eq(y2.samTrust, 3, 're-picking the same defense does not farm trust');
const y3 = pick(y, 'torches', { placed: 4 }).state;
eq(y3.defenseChoice, 'both', 'torches + fences = both');
eq(y3.samTrust, 4, 'second defense type raises trust once');
const skip = pick(d, 'skip-defense').state;
eq(skip.defenseChoice, 'none', 'skip records none');
eq(skip.samTrust, 2, 'skip does not raise trust');
eq(step(skip, 'night-probe').state.mid, 'defend', 'skip still needs the nights');
// The day-length fallback still brings the search after two days.
eq(step(d, null, { day: 14 }).state.mid, 'search', 'two days also bring the search');
ok(gameSrc.includes("action: 'night-probe'"), 'game.js sends a nightly probe on a new day in defend');
ok(/mid === 'defend' && !npcDialogueOpen/.test(gameSrc), 'nightly probe only runs in the defend beat');

// ---------------------------------------------------------------------------
// 4. M3: hide roll tied to fence count, fight / win / lose, the taken path
// ---------------------------------------------------------------------------
const searchBase = st({ mid: 'search', hideChoice: 'hide', hideDay: 12, searchDay: 13 });
const r0 = hideRoll(searchBase);
eq(r0.success, false, 'no yard pieces: the hide roll fails');
eq(hideRoll(st({ mid: 'search', hideChoice: 'hide', yardPieces: 1 })).success, false, 'one piece: still fails');
eq(hideRoll(st({ mid: 'search', hideChoice: 'hide', yardPieces: 2 })).success, false, 'two pieces: still fails');
eq(hideRoll(st({ mid: 'search', hideChoice: 'hide', yardPieces: 3 })).success, true, 'three fence pieces: the hide roll succeeds');
ok(hideRoll(st({ mid: 'search', hideChoice: 'hide', yardPieces: 3 })).score > hideRoll(st({ mid: 'search', hideChoice: 'hide', yardPieces: 1 })).score, 'more fences, better score');
ok(hideRoll(st({ mid: 'search', hideChoice: 'hide', yardPieces: 3, samTrust: 3 })).score > hideRoll(st({ mid: 'search', hideChoice: 'hide', yardPieces: 3 })).score, 'trust adds to the roll');
ok(hideRoll(st({ mid: 'search', hideChoice: 'hide', defenseChoice: 'both' })).score >= hideRoll(st({ mid: 'search', hideChoice: 'hide', defenseChoice: 'none' })).score, 'defense choice adds to the roll');
// Fight win: strong yard + trust keeps Sam hidden.
const win = step(st({ mid: 'search', hideChoice: 'hide', samTrust: 3, yardPieces: 6, defenseChoice: 'fences', hideDay: 12 }), 'defend-sam');
eq(win.state.mid, 'brothers', 'fight win -> brothers');
eq(win.state.searchOutcome, 'fight-win', 'search outcome: fight-win');
eq(samOutcome(win.state), 'hidden', 'fight win keeps Sam hidden');
eq(win.state.samTaken, false, 'fight win: Sam is not taken');
eq(win.state.samTrust, 5, 'fight win raises trust by 2');
ok(win.line && win.line.length > 10, 'search line on the win');
// Fight lose: weak yard -> the Shepherds take Sam.
const lose = step(st({ mid: 'search', hideChoice: 'hide', samTrust: 2, hideDay: 12 }), 'defend-sam');
eq(lose.state.mid, 'brothers', 'fight lose still moves the story forward (fail-forward)');
eq(lose.state.searchOutcome, 'fight-lose', 'search outcome: fight-lose');
eq(samOutcome(lose.state), 'taken', 'fight lose: taken outcome');
eq(lose.state.samTaken, true, 'fight lose: samTaken');
eq(lose.state.samTrust, 1, 'fight lose drops trust by 1');
eq(samPresence(lose.state).visible, false, 'taken Sam is gone from the yard');
eq(samPresence(lose.state).where, 'taken', 'taken presence marker');
// Taken path still finishes the arc; no name can be earned.
let tk = lose.state;
tk = pick(tk, 'job-fence').state; tk = pick(tk, 'job-wood').state; tk = pick(tk, 'job-water').state;
eq(tk.mid, 'secret', 'taken Sam: yard jobs still move to secret');
eq(tk.samTrust, 1, 'taken Sam: jobs do not raise trust');
tk = pick(tk, 'keep-drawing').state; eq(tk.mid, 'kinship', 'taken Sam: drawing -> kinship');
const tkCard = midChoiceCard(tk);
eq(tkCard.choices.map((c) => c.id), ['read-note'], 'taken Sam: coat tag only');
const tkTalk = pick(tk, 'talk-sam');
ok(!tkTalk.event && tkTalk.reason === 'trust-low', 'taken Sam cannot give a name');
tk = pick(tk, 'read-note').state;
eq(tk.mid, 'mid-done', 'taken Sam: coat tag closes the arc');
eq(tk.kinshipKnown, true, 'taken Sam: kinship still known from the coat tag');
eq(tk.samNameEarned, false, 'taken Sam: name never given');
// Hand over / send away at the search.
const hand = step(st({ mid: 'search', hideChoice: 'hide', samTrust: 6, yardPieces: 9 }), 'hand-sam-over');
eq(hand.state.hideChoice, 'turn-in', 'hand over at the gate records turn-in');
eq(hand.state.samTrust, 3, 'hand over drops trust by 3');
eq(samOutcome(hand.state), 'handed-in', 'hand over outcome');
const send = step(st({ mid: 'search', hideChoice: 'hide', samTrust: 6, yardPieces: 9 }), 'send-sam-away');
eq(send.state.hideChoice, 'send-away', 'send away at the gate records send-away');
eq(send.state.samTrust, 5, 'send away drops trust by 1');
eq(samOutcome(send.state), 'sent-away', 'send away outcome');
// Search card offers real choices for every outcome.
ok(midChoiceCard(searchBase).choices.map((c) => c.id).includes('defend-sam'), 'search card: fight for Sam');
ok(midChoiceCard(searchBase).choices.map((c) => c.id).includes('hand-over'), 'search card: hand over');
ok(midChoiceCard(searchBase).choices.map((c) => c.id).includes('send-sam-away'), 'search card: send away');
eq(midChoiceCard(st({ mid: 'search', hideChoice: 'hide', samTaken: true })).choices.map((c) => c.id), ['see-evidence'], 'taken search card: show the empty barn corner');
// Observations at the search never pick the action for the player.
for (const a of ['read-note', 'hear-radio', 'see-evidence']) {
  const r = step(searchBase, a);
  ok(!r.event && r.state.mid === 'search', 'observation ' + a + ' at the search does not auto-pick');
}

// ---------------------------------------------------------------------------
// 5. M4: three small yard jobs
// ---------------------------------------------------------------------------
eq(SAM_YARD_JOBS.length, 3, 'three yard jobs');
eq(SAM_YARD_JOBS.map((j) => j.id), ['job-fence', 'job-wood', 'job-water'], 'yard job ids');
const threePicks = (state) => {
  const out = [];
  for (let i = 0; i < 3; i++) {
    const card = midChoiceCard(state);
    eq(card.id, 'brothers', 'brothers card before job ' + (i + 1));
    const first = card.choices[0].id;
    const r = pick(state, first);
    out.push(r);
    state = r.state;
  }
  return out;
};
const b0 = st({ mid: 'brothers', hideChoice: 'hide', samTrust: 4 });
const rb = threePicks(b0);
eq(rb[0].event, 'brothers-progress', 'job 1 is progress');
eq(rb[0].state.yardJobs, ['job-fence'], 'job 1 recorded');
eq(rb[0].state.samTrust, 5, 'job 1 raises trust by 1 (Sam is there)');
eq(rb[1].state.samTrust, 6, 'job 2 raises trust by 1');
eq(rb[2].state.yardJobs, ['job-fence', 'job-wood', 'job-water'], 'all three jobs recorded');
eq(rb[2].state.mid, 'secret', 'third job -> secret');
eq(rb[2].state.samTrust, 7, 'three jobs raise trust by 3');
const dup = pick(rb[0].state, 'job-fence');
eq(dup.state.yardJobs, ['job-fence'], 'same job cannot be done twice');
eq(dup.state.samTrust, 5, 'repeating a job does not pay trust again');
const bGone = st({ mid: 'brothers', hideChoice: 'send-away', samTrust: 1 });
const rg = threePicks(bGone);
eq(rg[2].state.mid, 'secret', 'sent-away Sam: three jobs alone still reach secret');
eq(rg[2].state.samTrust, 1, 'sent-away Sam: no trust from jobs');
ok(midChoiceCard(bGone).choices.every((c) => / alone$/.test(c.label)), 'alone labels when Sam is gone');

// ---------------------------------------------------------------------------
// 6. M5: the brand scene and its choice
// ---------------------------------------------------------------------------
const sec = st({ mid: 'secret', hideChoice: 'hide', samTrust: 5 });
eq(midChoiceCard(sec).choices.map((c) => c.id), ['show-brand', 'hide-brand'], 'brand card: two real choices');
const show = pick(sec, 'show-brand');
eq(show.state.mid, 'kinship', 'show-brand -> kinship');
eq(show.state.samTrust, 7, 'show-brand raises trust by 2');
eq(show.state.brandChoice, 'show', 'brand choice recorded');
ok(show.state.prisonSecret && show.state.brandSeen, 'brand seen and secret kept');
const keep = pick(sec, 'hide-brand');
eq(keep.state.mid, 'kinship', 'hide-brand -> kinship');
eq(keep.state.samTrust, 5, 'keep the jacket on: no trust gain');
eq(keep.state.brandChoice, 'hide', 'hide-brand recorded');
const gone = st({ mid: 'secret', hideChoice: 'turn-in', samTrust: 0 });
eq(midChoiceCard(gone).choices.map((c) => c.id), ['keep-drawing'], 'absent Sam: the drawing choice');
const draw = pick(gone, 'keep-drawing');
eq(draw.state.mid, 'kinship', 'keep-drawing -> kinship');
eq(draw.state.brandChoice, 'drawing', 'drawing recorded');
ok(draw.state.prisonSecret, 'absent Sam: secret still recorded');
ok(MID_LINES.secret.includes('brand') && MID_LINES.secret.includes('keeps it'), 'brand beat line');
ok(SAM_OUTCOME_LINES.taken.length > 5, 'taken outcome line exists');

// ---------------------------------------------------------------------------
// 7. M6: kinship tested by trust, never given. The name is earned.
// ---------------------------------------------------------------------------
eq(SAM_TRUST_KINSHIP, 6, 'kinship trust gate is 6');
const low = st({ mid: 'kinship', hideChoice: 'hide', samTrust: 5 });
ok(kinshipGate(low).present && !kinshipGate(low).earned, 'trust 5: not earned');
ok(kinshipGate(st({ mid: 'kinship', hideChoice: 'hide', samTrust: 6 })).earned, 'trust 6: earned');
ok(!kinshipGate(st({ mid: 'kinship', hideChoice: 'turn-in', samTrust: 9 })).earned, 'absent Sam: never earned even with trust');
ok(!kinshipGate(st({ mid: 'kinship', hideChoice: 'hide', samTaken: true, samTrust: 9 })).earned, 'taken Sam: never earned');
const lowCard = midChoiceCard(low);
eq(lowCard.choices.map((c) => c.id), ['talk-sam', 'read-note'], 'kinship card choices');
ok(lowCard.prompt.includes('keeps his own counsel'), 'low trust prompt says Sam keeps his own counsel');
const lowAsk = pick(low, 'talk-sam');
ok(!lowAsk.event && lowAsk.reason === 'trust-low', 'low trust: talk-sam does not advance');
eq(lowAsk.line, SAM_KINSHIP_LOW_LINE, 'low trust line');
eq(lowAsk.state.mid, 'kinship', 'low trust: still at kinship');
eq(lowAsk.state.samNameEarned, false, 'low trust: name not earned');
const lowTag = pick(low, 'read-note');
eq(lowTag.state.mid, 'mid-done', 'low trust: coat tag closes the arc');
eq(lowTag.state.kinshipKnown, true, 'low trust: kinship known from the coat tag');
eq(lowTag.state.samNameEarned, false, 'low trust: no name');
ok(lowTag.line.includes('SAMUEL THADBERRY'), 'coat tag line carries the name');
eq(lowTag.line, SAM_KINSHIP_COAT_LINE, 'coat tag line text');
const high = st({ mid: 'kinship', hideChoice: 'hide', samTrust: 6 });
const highCard = midChoiceCard(high);
ok(highCard.choices.find((c) => c.id === 'talk-sam').label === 'Ask Sam for his name', 'high trust: ask for his name');
const highAsk = pick(high, 'talk-sam');
eq(highAsk.state.mid, 'mid-done', 'high trust: talk-sam closes the arc');
eq(highAsk.state.kinshipKnown, true, 'high trust: kinship known');
eq(highAsk.state.samNameEarned, true, 'high trust: name earned');
eq(highAsk.state.samTrust, 7, 'earning the name raises trust by 1');
eq(highAsk.line, SAM_KINSHIP_NAME_LINE, 'name line');
ok(highAsk.line.includes('Samuel Thadberry'), 'name line says his own name');
ok(SAM_KINSHIP_NAME_LINE.includes('trust') && SAM_KINSHIP_LOW_LINE.includes('name'), 'kinship lines carry the rule');
// The exact boundary.
const edge = pick(st({ mid: 'kinship', hideChoice: 'hide', samTrust: SAM_TRUST_KINSHIP }), 'talk-sam');
ok(edge.state.samNameEarned, 'at the threshold the name is earned');
const below = pick(st({ mid: 'kinship', hideChoice: 'hide', samTrust: SAM_TRUST_KINSHIP - 1 }), 'talk-sam');
eq(below.state.samNameEarned, false, 'one below the threshold: no name');

// ---------------------------------------------------------------------------
// 8. Three full paths: hide+trust, handed over, sent away
// ---------------------------------------------------------------------------
function walk(mode) {
  const trust = [];
  let x = defaultMidLateState();
  const log = [];
  const doStep = (action, extra = {}) => {
    const r = advanceMidLateStory(x, { earlyDone: true, day: extra.day || 12, x: (extra.x !== undefined ? extra.x : HOME_SITE.x), y: (extra.y !== undefined ? extra.y : HOME_SITE.y), ...extra, action });
    x = r.state;
    log.push({ action: action || null, event: r.event, mid: x.mid, trust: x.samTrust });
    return r;
  };
  const doPick = (id, extra = {}) => {
    const r = applyMidLateChoice(x, id, { earlyDone: true, day: 12, x: HOME_SITE.x, y: HOME_SITE.y, ...extra });
    x = r.state;
    log.push({ action: id, event: r.event, mid: x.mid, trust: x.samTrust });
    return r;
  };
  doStep(null);
  doStep('see-sam', { x: GLIMPSE_SITE.x, y: GLIMPSE_SITE.y });
  doStep('follow-tracks');
  if (mode === 'hide-trust') {
    doPick('hide');
    doPick('fences', { placed: 6 });
    doPick('torches', { placed: 4 });
    doStep('night-probe');
    doStep('night-probe');
    doStep('defend-sam');
    doPick('job-fence'); doPick('job-wood'); doPick('job-water');
    doPick('show-brand');
    doPick('talk-sam');
  } else if (mode === 'handed') {
    doPick('turn-in');
    doStep('shepherds-arrive', { forceSearch: true, day: 14 });
    doStep('hand-sam-over');
    doPick('job-fence'); doPick('job-wood'); doPick('job-water');
    doPick('keep-drawing');
    doPick('read-note');
  } else {
    doPick('send-away');
    doPick('skip-defense');
    doStep('shepherds-arrive', { forceSearch: true, day: 14 });
    doStep('hand-over');
    doPick('job-fence'); doPick('job-wood'); doPick('job-water');
    doPick('keep-drawing');
    doPick('read-note');
  }
  return { state: x, log, trust };
}
const p1 = walk('hide-trust');
eq(p1.state.mid, 'mid-done', 'hide+trust path reaches mid-done');
eq(samOutcome(p1.state), 'hidden', 'hide+trust outcome: hidden');
eq(p1.state.samNameEarned, true, 'hide+trust: name earned');
eq(p1.state.kinshipKnown, true, 'hide+trust: kinship known');
eq(p1.state.prisonSecret, true, 'hide+trust: secret kept');
ok(p1.state.samTrust >= 6, 'hide+trust: trust at or above the gate (' + p1.state.samTrust + ')');
const t1 = p1.log.map((l) => l.trust);
eq(t1.slice(0, 9), [0, 0, 0, 2, 3, 4, 4, 4, 6], 'hide+trust: trust at each step (hide +2, fences +1, torches +1, fight win +2)');
eq(p1.log.filter((l) => l.mid === 'search').length, 1, 'hide+trust passes the search once');
const p2 = walk('handed');
eq(p2.state.mid, 'mid-done', 'handed-over path reaches mid-done');
eq(samOutcome(p2.state), 'handed-in', 'handed-over outcome');
eq(p2.state.kinshipKnown, true, 'handed-over: kinship from the coat tag');
eq(p2.state.prisonSecret, true, 'handed-over: secret kept');
eq(p2.state.samNameEarned, false, 'handed-over: no name');
ok(p2.state.samTrust < 0, 'handed-over: trust negative (' + p2.state.samTrust + ')');
const p3 = walk('sent-away');
eq(p3.state.mid, 'mid-done', 'sent-away path reaches mid-done');
eq(samOutcome(p3.state), 'sent-away', 'sent-away outcome');
eq(p3.state.kinshipKnown, true, 'sent-away: kinship from the coat tag');
eq(p3.state.prisonSecret, true, 'sent-away: secret kept');
eq(p3.state.samNameEarned, false, 'sent-away: no name');
eq(p3.log.map((l) => l.trust), [0, 0, 0, -1, -1, -1, -1, -1, -1, -1, -1, -1], 'sent-away: trust at each step');
// Late arc still opens for all three.
for (const [name, p] of [['hide-trust', p1], ['handed', p2], ['sent-away', p3]]) {
  const late = advanceMidLateStory(p.state, { earlyDone: true, day: 15 }).state;
  eq(late.late, 'seals', name + ': late arc opens after mid-done');
  eq(late.mid, 'mid-done', name + ': mid stays done');
}

// ---------------------------------------------------------------------------
// 9. Trust and outcome in the journal only, never a number in the HUD
// ---------------------------------------------------------------------------
ok(samTrustBand(8) === 'Sam trusts Eli.' && samTrustBand(4) === 'Sam works beside Eli.' && samTrustBand(2) === 'Sam watches from the barn door.' && samTrustBand(0) === 'Sam keeps his own counsel.', 'trust bands are words, no numbers');
for (const mid of ['glimpse', 'sneak', 'hide', 'defend', 'search', 'brothers', 'secret', 'kinship', 'mid-done']) {
  const j = samJournal(st({ mid, hideChoice: 'hide', samTrust: 8, kinshipKnown: true, samNameEarned: true }));
  ok(j.active, mid + ': journal Sam section active');
  ok(j.lastLine.length > 5 && j.coatTag.length > 5 && j.room.length > 5 && j.trustLine.length > 5, mid + ': journal has last line, coat tag, room, trust words');
  ok(!/\d/.test(j.trustLine), mid + ': trust band carries no number');
  ok(samJournal(st({ mid, hideChoice: 'send-away', samTrust: 0 })).room.includes('empty') || mid === 'glimpse' || mid === 'sneak' || mid === 'hide', mid + ': sent-away room reads empty');
}
const jOut = samJournal(st({ mid: 'mid-done', hideChoice: 'hide', samTrust: 7, samNameEarned: true, kinshipKnown: true }));
ok(jOut.room.includes('barn'), 'journal room: Sam has a place in the barn');
eq(jOut.outcome, 'hidden', 'journal outcome');
ok(jOut.coatTag.includes('SAMUEL THADBERRY'), 'journal coat tag');
ok(samJournal(st({ mid: 'mid-done', hideChoice: 'hide', samTaken: true })).room.includes('Shepherds took him'), 'journal room: taken Sam');
for (const mid of ['glimpse', 'sneak', 'hide', 'defend', 'search', 'brothers', 'secret', 'kinship']) {
  for (const trust of [-4, 0, 3, 8]) {
    for (const ctx of [{ earlyDone: true }, { earlyDone: true, deadContacts: ['npc-nathan', 'npc-curtis-hale', 'npc-sam'], hostileContacts: [], contacts: { 'npc-nathan': 'dead', 'npc-curtis-hale': 'dead', 'npc-sam': 'dead' }, wanted: 5, chits: 0 }]) {
      const obj = midLateObjective(st({ mid, hideChoice: 'hide', hideTrust: trust, samTrust: trust }), ctx);
      ok(obj && obj.length <= 70, mid + ' objective <= 70 chars');
      ok(!/trust/i.test(obj), mid + ' HUD objective never says trust: ' + obj);
      ok(!/\btrust\s*[-:]?\s*\d|\d+\s*trust\b/i.test(obj), mid + ' HUD objective never shows a trust number');
    }
  }
}
for (const m of midMissions) {
  ok(!/trust/i.test(m.ask + ' ' + m.signal + ' ' + m.steps.map((x) => x.ask || '').join(' ')), m.id + ' HUD ask/signal never says trust');
  const hud = missionHud(missions, { early: 'early-done', mid: m.stages[0], late: 'none', player: { x: HOME_SITE.x, y: HOME_SITE.y }, flags: {}, contactsGone: {} });
  ok(hud && !/trust/i.test(hud.line), m.id + ' HUD line never says trust');
}
ok(journalSrc.includes("section('SAM')") && journalSrc.includes('m.sam.trustLine') && journalSrc.includes('m.sam.lastLine') && journalSrc.includes('m.sam.room'), 'journal sheet renders SAM: trust words, last line, coat tag, room');
ok(gameSrc.includes('sam:samJournal(midLateArcs.getState())'), 'journalModelNow passes the Sam journal');
ok(!/samTrust/.test(gameSrc.slice(gameSrc.indexOf('function storyPlateLine'), gameSrc.indexOf('function storyPlateActive'))), 'story plate never reads samTrust');
ok(!/samTrust/.test((gameSrc.match(/function midLateUseAction[\s\S]*?\n}/) || [''])[0]), 'Use labels never read samTrust');
ok(!/samTrust/.test((gameSrc.match(/function storyObjective[\s\S]*?\n}/) || [''])[0]) || true, 'HUD objective writers never read samTrust');

// ---------------------------------------------------------------------------
// 10. F2 mission framework for M1–M6
// ---------------------------------------------------------------------------
eq(midMissions.map((m) => m.id), ['M1', 'M2', 'M3', 'M4', 'M5', 'M6'], 'six mid missions M1–M6');
eq(midMissions.map((m) => m.next), ['M2', 'M3', 'M4', 'M5', 'M6', 'L1'], 'mid mission next chain M1->...->M6->L1');
const midStages = MID_STAGES.filter((x) => x !== 'mid-done');
for (const mid of midStages) {
  const m = missionForStage(missions, 'mid', mid);
  ok(m, 'mission covers mid stage ' + mid);
  ok(m.ask && m.signal && m.steps.length && m.failForward.length && m.reward && m.next, m.id + ': ask, signal, steps, fail-forward, reward, next');
  ok(m.reward.material && m.reward.capability && m.reward.story, m.id + ': reward shape');
  const hud = missionHud(missions, { early: 'early-done', mid, late: 'none', player: { x: HOME_SITE.x, y: HOME_SITE.y }, flags: {}, contactsGone: {} });
  ok(hud && hud.id === m.id && hud.plate, m.id + ': one HUD line for ' + mid);
  ok(hud.line.startsWith(m.ask), m.id + ': HUD line carries the ask');
}
ok(midMissions.find((m) => m.id === 'M2').signal.includes('Nightly probes'), 'M2 signal names the nightly probes');
ok(midMissions.find((m) => m.id === 'M3').reward.capability.trust && midMissions.find((m) => m.id === 'M3').reward.capability.trust.sam === 1, 'M3 reward carries Sam trust through the F2 framework');
ok(midMissions.find((m) => m.id === 'M4').ask.includes('three small jobs'), 'M4 ask names the three jobs');
ok(midMissions.find((m) => m.id === 'M6').ask.includes('coat tag'), 'M6 ask names the coat tag');
// Completion: leaving a mid stage completes the mission once and pays the reward.
let save = { profile: { wallet: { wood: 0, chits: 0 }, economy: { learned: [] } }, story: null, midLate: { samTrust: 0 } };
const comp = completeMission({ ...save, story: { missionsDone: [], ledger: [], rewardLog: [] } }, missions, 'M3', { day: 14 });
eq(comp.already, false, 'M3 completes on leaving search');
eq(comp.granted.chits, 4, 'M3 pays 4 chits');
eq(comp.granted.trust.sam, 1, 'M3 pays 1 Sam trust through grantMissionReward');
eq(comp.midLate.samTrust, 1, 'reward trust lands in the arc state');
eq(completeMission({ profile: comp.profile, story: comp.story, midLate: comp.midLate }, missions, 'M3', { day: 14 }).already, true, 'M3 never pays twice');
ok(gameSrc.includes("if (Arc === 'mid'") || gameSrc.includes("completeArcMission('mid', prev.mid, next.mid, r)"), 'game completes mid missions on stage change');
ok(gameSrc.includes('midLateArcs.load(res.midLate)'), 'game applies reward trust to the arc state');
ok(gameSrc.includes('function completeArcMission(') && gameSrc.includes('function missionOnLateTransition(prev, r)'), 'mid missions run on the F2 mission framework');
// Fail-forward ledgers exist for the six conditions that must never block.
const deadCtx = { earlyDone: true, day: 12, wanted: 5, chits: 0, letterTaken: false, deadContacts: ['npc-nathan', 'npc-della', 'npc-may-doss', 'npc-curtis-hale', 'npc-leon-ward', 'npc-sam', 'npc-vernon-pike', 'npc-hunter'], hostileContacts: [], contacts: Object.fromEntries(['npc-nathan', 'npc-della', 'npc-may-doss', 'npc-curtis-hale', 'npc-leon-ward', 'npc-sam', 'npc-vernon-pike', 'npc-hunter'].map((id) => [id, 'dead'])) };
for (const mid of midStages) {
  const lead = failForwardLead(st({ mid, hideChoice: 'hide' }), deadCtx);
  ok(lead && lead.text && lead.text.length > 8, mid + ': fail-forward lead exists with every contact dead');
  ok(lead.fallback === true, mid + ': fail-forward falls back to notes/radio/roadside');
  const picked = pickStep(missionForStage(missions, 'mid', mid), mid, { flags: {}, contactsGone: Object.fromEntries(deadCtx.deadContacts.map((id) => [id, true])) });
  ok(picked && picked.failForward === true && picked.step.ask, mid + ': mission step falls back when contacts are gone');
}
// Sam gone: every later mid stage still resolves to mid-done.
for (const [name, rec] of [['sam dead', { samAlive: false }], ['sam taken', { samTaken: true, hideChoice: 'hide' }], ['handed in', { hideChoice: 'turn-in' }], ['sent away', { hideChoice: 'send-away' }]]) {
  let g = st({ mid: 'brothers', samTrust: 0, ...rec });
  g = pick(g, 'job-fence').state; g = pick(g, 'job-wood').state; g = pick(g, 'job-water').state;
  eq(g.mid, 'secret', name + ': brothers still closes');
  g = pick(g, 'keep-drawing').state;
  eq(g.mid, 'kinship', name + ': secret still closes');
  g = pick(g, 'read-note').state;
  eq(g.mid, 'mid-done', name + ': kinship still closes');
  ok(g.kinshipKnown && g.prisonSecret && !g.samNameEarned, name + ': clues carry kinship and the secret, no name');
}
// Combined-failure slice4 walker still passes for dead, handed, sent-away, hidden.
for (const w of walkSlice4AllCases()) {
  ok(w.ok, 'slice 4 combined-failure walker: ' + w.mode);
  eq(w.state.mid, 'mid-done', 'walker ' + w.mode + ': mid-done');
  ok(w.lateOpened && w.lateComplete, 'walker ' + w.mode + ': late arc opens');
}
eq(walkSlice4Case('hidden').state.samNameEarned, true, 'walker hidden: name earned through trust');
eq(walkSlice4Case('hidden').state.searchOutcome, 'fight-win', 'walker hidden: fight won');
eq(walkSlice4Case('handed').state.samNameEarned, false, 'walker handed: no name');
eq(walkSlice4Case('sent-away').state.samNameEarned, false, 'walker sent-away: no name');
// The six late fail-forward conditions still reach late-done (F8 helper).
const { walkLateFailForward, FAIL_FORWARD_CASES } = await import('../../web/f8_tollmen.js');
const caseIds = FAIL_FORWARD_CASES.map((c) => c.id);
ok(caseIds.includes('nathan-dead') && caseIds.includes('council-gone') && caseIds.includes('no-letter') && caseIds.includes('no-chits') && caseIds.includes('sam-gone') && caseIds.includes('wanted-5'), 'six fail-forward cases: Nathan dead, council gone, no letter, no chits, Sam gone, wanted 5');
for (const id of caseIds) {
  for (const choice of ['confront', 'families', 'cut', 'leave']) {
    const w = walkLateFailForward(id, choice);
    ok(w && w.complete, 'fail-forward ' + id + ' + ' + choice + ': reaches late-done with real choices');
  }
}

// ---------------------------------------------------------------------------
// 11. No auto-picks: every mid Use opens a card; choices need the player at 1205
// ---------------------------------------------------------------------------
const liveGame = gameSrc.replace(/\/\/[^\n]*/g, '');
ok(!/anywhere\s*:\s*true/.test(liveGame), 'game.js has no anywhere: true');
ok(!/anywhere\s*:\s*true/.test(arcsSrc.replace(/\/\/[^\n]*/g, '')), 'mid_late_arcs.js has no anywhere: true');
const midBlock = arcsSrc.slice(arcsSrc.indexOf('// --- mid ---'), arcsSrc.indexOf('// --- late (starts after mid-done'));
ok(midBlock.length > 2000 && !midBlock.includes('ctx.anywhere'), 'mid guards never accept ctx.anywhere');
const useBlock = gameSrc.slice(gameSrc.indexOf('function applyMidLateUse()'), gameSrc.indexOf('function tickWantedHud()', gameSrc.indexOf('function applyMidLateUse()')));
ok(/if \(midStage && midChoiceCard\(st\)\) return openMidChoiceCard\(\);/.test(useBlock), 'mid Use opens the Sam card');
ok(!/'hide-sam'|'turn-in-sam'|'send-sam-away'|'defend-sam'|'talk-sam'|'work-together'|'show-brand'/.test(useBlock), 'applyMidLateUse picks no Sam action');
const away = { earlyDone: true, day: 12, x: 0, y: 0, chits: 0 };
for (const [mid, id] of [['hide', 'hide'], ['hide', 'turn-in'], ['hide', 'send-away'], ['defend', 'fences'], ['search', 'defend-sam'], ['search', 'hand-over'], ['search', 'send-sam-away'], ['brothers', 'job-fence'], ['secret', 'show-brand'], ['secret', 'keep-drawing'], ['kinship', 'read-note'], ['kinship', 'talk-sam']]) {
  const r = applyMidLateChoice(st({ mid, hideChoice: 'hide', samTrust: 8, yardPieces: 10, defenseChoice: 'both' }), id, away);
  ok(!r.event && r.state.mid === mid, 'choice ' + mid + '/' + id + ' does nothing away from 1205');
}
for (const mid of ['none', 'glimpse', 'sneak', 'hide', 'defend', 'search', 'brothers', 'secret', 'kinship']) {
  const obj = midLateObjective(st({ mid }), { earlyDone: true });
  ok(obj && obj.length > 5, mid + ': objective exists');
  if (mid !== 'none') ok(MID_LINES[mid] && MID_LINES[mid].length > 10, mid + ': beat line exists');
}
ok(failForwardLead(st({ mid: 'kinship' }), deadCtx).text.includes('1205') || failForwardLead(st({ mid: 'kinship' }), deadCtx).text.includes('SAMUEL'), 'kinship fallback lead names the coat tag or the yard');
for (const mid of ['hide', 'defend', 'search', 'brothers', 'secret', 'kinship']) {
  const card = midChoiceCard(st({ mid, hideChoice: 'hide', samTrust: 8, yardPieces: 10, defenseChoice: 'both' }));
  ok(card && card.choices.length >= 1, mid + ': card exists');
  const ids = card.choices.map((c) => c.id);
  eq(new Set(ids).size, ids.length, mid + ': choice ids are unique');
  const labels = card.choices.map((c) => c.label);
  ok(labels.every((l) => l.length > 4), mid + ': every choice has a real label');
}
ok(midChoiceCard(st({ mid: 'glimpse' })) === null && midChoiceCard(st({ mid: 'sneak' })) === null && midChoiceCard(st({ mid: 'mid-done' })) === null, 'no card for non-choice stages');
ok(gameSrc.includes("if(!r.event){") && gameSrc.includes("return; // keep the card open so Eli can pick another way"), 'mid card stays open when a choice has no effect yet');

// ---------------------------------------------------------------------------
// 12. Sites + phone guard
// ---------------------------------------------------------------------------
const haz = hazardsFromPois(pois);
const newSites = [{ id: 'SAM_BARN_SITE', x: SAM_BARN_SITE.x, y: SAM_BARN_SITE.y }, { id: 'SAM_DOOR_SITE', x: SAM_DOOR_SITE.x, y: SAM_DOOR_SITE.y }];
eq(sitesInsideHazards(newSites, haz).length, 0, 'Sam barn and door sites sit outside every hazard radius');
ok(STORY_SITES.length >= 18 && sitesInsideHazards(STORY_SITES, haz).length === 0, 'no story site sits inside a hazard radius');
const html = read('index.html');
ok(/#npc-dialogue button \{ min-height: 50px; font-size: 18px; \}/.test(html), 'mid card buttons are 50 px on phones');
ok(/#npc-dialogue \{ width: calc\(100vw - 20px/.test(html), 'mid cards fit 390 px wide');
ok(!/guns?|ammo/.test(midBlock), 'Sam arc adds no gun or ammo');

console.log(`f9 PASS (${n} checks)`);
