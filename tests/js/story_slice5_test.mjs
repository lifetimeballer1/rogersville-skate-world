// Game Bible Slice 5 — the Tollmen and Ruth (L1–L6).
// Proves: L1 toll seals at every Highway 72 approach open the late arc with
// no talk; L2 checkpoint at Redrock has four real ways past (pay chits, run
// the roadblock on the skate, ally, go criminal with wanted heat), and the
// council notice still works with the council dead or gone; L3 Vernon Pike at
// the roadside stop (contradict, play along, leave) plus sign-only fallback;
// L4 Waterloo bounty posters with the bull-horn brand that cannot be dropped
// and wanted heat making the road harder; L5 the Tollmen ledger at Cypress
// Vault with Ruth's death date (before Eli arrived) and family charges, the
// tell-Nathan / say-nothing choice, readable when Nathan is dead or gone or
// the letter was never taken; only Eli can tell Nathan, only if Nathan is
// alive and the letter was taken, and no text tells Nathan for him; L6 every
// resolve choice completes the main story, free roam and the sandbox continue
// with no ending screen lock, and the aliens are never explained; dead-Sam
// trigger wired in the game loop; markers never inside a building footprint;
// 18 px / 48-50 px / 390 px choice cards; save fields in profile flags and old
// saves load cleanly; combined-failure walkers.
// Run: node tests/js/story_slice5_test.mjs
import assert from 'node:assert';
import { readFileSync } from 'node:fs';
import {
  HOME_SITE, TOWN_SITE, NATHAN_SITE, DELLA_SITE, HELP_SITE, GENERATOR_SITE,
  defaultStoryState, normalizeStoryState, advanceEarlyStory,
} from '../../web/story_state.js';
import { SAVE_KEY, defaultProfile, saveProfile, loadProfile } from '../../web/survival_save.js';
import {
  HIGHWAY_72_WEST, HIGHWAY_72_EAST, TOLL_CHECKPOINT, PIKE_SITE, BOUNTY_SITE, LEDGER_SITE,
  BOUNTY_MARKER, LEDGER_MARKER, TOLL_SEALS, TOLL_COST, RUN_SPEED_MIN, TOLL_HEAT_STEP,
  RUTH_DEATH, LEDGER_ENTRIES, TOWN_CONTACTS, VERNON_PIKE, RESOLVE_CHOICES_ALL, LATE_STAGES,
  TOLL_SEAL_CARD, CHECKPOINT_CARD, PIKE_CARD, PIKE_SIGN_CARD, COUNCIL_NOTICE_CARD,
  BOUNTY_CARD, LEDGER_CARD, RESOLVE_CARD, LATE_DONE_CARD, MAIN_DONE_OBJECTIVE,
  defaultMidLateState, normalizeMidLateState, advanceMidLateStory, applyMidLateChoice,
  failForwardLead, midLateObjective, midLateTarget, mainStoryComplete,
  tollCostFor, brandIntact, lateChoicesWantedLabel, canTellNathan, lateChoiceCard,
  walkSlice4AllCases, walkSlice5FailForward, walkSlice5AllCases, SLICE5_WALKER_FAILURES,
  walkFullStoryEverythingGone, walkFullStoryAllChoices,
  LATE_LINES,
} from '../../web/mid_late_arcs.js';

let n = 0;
const ok = (c, m) => { assert.ok(c, m); n++; };
const eq = (a, b, m) => { assert.deepStrictEqual(a, b, m); n++; };
const read = (rel) => readFileSync(new URL('../../' + rel, import.meta.url), 'utf8');
const gameSrc = read('web/game.js');
const arcSrc = read('web/mid_late_arcs.js');
const html = read('index.html');

const dead = TOWN_CONTACTS.slice();
const deadCtx = {
  earlyDone: true, day: 15, wanted: 5, chits: 0, money: 0, items: [], uniqueItems: [],
  keys: [], pack: [], letterTaken: false, letter: false,
  deadContacts: dead, hostileContacts: dead,
  contacts: Object.fromEntries(dead.map((id) => [id, 'dead'])),
  ledgerBeat: true, runGate: true,
};
const at = (site, extra = {}) => ({ ...deadCtx, x: site.x, y: site.y, ...extra });
const st = (extra = {}) => ({ ...defaultMidLateState(), mid: 'mid-done', ...extra });
const liveNathan = { ...deadCtx, deadContacts: dead.filter((id) => id !== 'npc-nathan'), hostileContacts: dead.filter((id) => id !== 'npc-nathan'), contacts: undefined };
const deadNathan = { ...deadCtx, contacts: undefined };
const BASE_PIKE = { ...deadCtx, deadContacts: dead.filter((id) => id !== 'npc-vernon-pike'), hostileContacts: dead.filter((id) => id !== 'npc-vernon-pike'), contacts: undefined };

// ---------------------------------------------------------------------------
// 0. Sites, marker pads and building footprints
// ---------------------------------------------------------------------------
const buildings = JSON.parse(read('data/world/buildings.json')).records;
const inPoly = (px, py, poly) => {
  let inside = false;
  for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) {
    const xi = poly[i][0], yi = poly[i][1], xj = poly[j][0], yj = poly[j][1];
    if (((yi > py) !== (yj > py)) && (px < (xj - xi) * (py - yi) / (yj - yi) + xi)) inside = !inside;
  }
  return inside;
};
const insideAnyBuilding = (x, y) => buildings.some((b) => b.geom && b.geom.length && inPoly(x, y, b.geom));
// F8: the board and vault sites moved to the clear edge outside the hazard
// radii and outside the footprints; the marker pads stay clear and within 16 m.
ok(!insideAnyBuilding(BOUNTY_SITE.x, BOUNTY_SITE.y), 'BOUNTY_SITE is clear of every building footprint');
ok(!insideAnyBuilding(LEDGER_SITE.x, LEDGER_SITE.y), 'LEDGER_SITE is clear of every building footprint');
ok(!insideAnyBuilding(BOUNTY_MARKER.x, BOUNTY_MARKER.y), 'BOUNTY_MARKER is outside every building footprint');
ok(!insideAnyBuilding(LEDGER_MARKER.x, LEDGER_MARKER.y), 'LEDGER_MARKER is outside every building footprint');
ok(Math.hypot(BOUNTY_MARKER.x - BOUNTY_SITE.x, BOUNTY_MARKER.y - BOUNTY_SITE.y) <= 16, 'BOUNTY_MARKER is inside the 16 m Use radius of the board');
ok(Math.hypot(LEDGER_MARKER.x - LEDGER_SITE.x, LEDGER_MARKER.y - LEDGER_SITE.y) <= 16, 'LEDGER_MARKER is inside the 16 m Use radius of the vault');
for (const [name, site] of [['TOLL_CHECKPOINT', TOLL_CHECKPOINT], ['PIKE_SITE', PIKE_SITE], ['HIGHWAY_72_WEST', HIGHWAY_72_WEST], ['HIGHWAY_72_EAST', HIGHWAY_72_EAST]]) {
  ok(!insideAnyBuilding(site.x, site.y), name + ' is outside every building footprint');
}
const mltBody = gameSrc.slice(gameSrc.indexOf('function midLateWorldTarget'), gameSrc.indexOf('function midLateWorldCtx'));
ok(mltBody.includes('return BOUNTY_MARKER;'), 'council/bounty marker uses the clear BOUNTY_MARKER pad');
ok(mltBody.includes('return LEDGER_MARKER;'), 'ledger marker uses the clear LEDGER_MARKER pad before the ledger is read');
ok(mltBody.includes('return SAM_GATE;') && !mltBody.includes('HOME_SITE'), 'mid marker still uses SAM_GATE, never the house');
// Every late stage marker resolves outside a building footprint.
for (const late of ['seals', 'checkpoints', 'council', 'pike', 'bounty', 'resolve']) {
  for (const extra of late === 'resolve' ? [{ ledgerFound: false }, { ledgerFound: true }] : [{}]) {
    const t = midLateTarget(st({ late, ...extra }));
    ok(t, late + ' has a marker target');
    const resolved = t === BOUNTY_SITE ? BOUNTY_MARKER : t === LEDGER_SITE ? LEDGER_MARKER : t;
    ok(!insideAnyBuilding(resolved.x, resolved.y), late + ' marker target is outside every footprint');
    ok(Math.hypot(t.x - BOUNTY_SITE.x, t.y - BOUNTY_SITE.y) <= 16 || t !== BOUNTY_SITE, late + ' marker stays reachable');
  }
}

// ---------------------------------------------------------------------------
// 1. L1 — Toll seals at each Highway 72 approach, no talk needed
// ---------------------------------------------------------------------------
eq(TOLL_SEALS.length, 3, 'three toll seal approaches: west, east and the US-72 strip');
eq(TOLL_SEALS.map((s) => s.id), ['seal-west', 'seal-east', 'seal-strip']);
eq(TOLL_SEALS.find((s) => s.id === 'seal-west').site, HIGHWAY_72_WEST);
eq(TOLL_SEALS.find((s) => s.id === 'seal-east').site, HIGHWAY_72_EAST);
eq(TOLL_SEALS.find((s) => s.id === 'seal-strip').site, TOLL_CHECKPOINT);
for (const seal of TOLL_SEALS) {
  let s = normalizeMidLateState(st({ late: 'none' }));
  // Being near a seal (no conversation) opens the late arc.
  let r = advanceMidLateStory(s, { ...deadCtx, x: seal.site.x, y: seal.site.y });
  ok(r.event === 'seals' || r.state.late === 'seals', seal.id + ' opens the late arc on sight');
  ok(r.state.sealsSeen === true, seal.id + ' records sealsSeen');
  s = normalizeMidLateState({ ...st({ late: 'seals' }), sealsSeen: false });
  r = advanceMidLateStory(s, { ...deadCtx, x: seal.site.x, y: seal.site.y });
  eq(r.event, 'checkpoints', seal.id + ' advances seals -> checkpoints on sight');
  eq(r.state.sealsSeen, true, seal.id + ' sealsSeen saved');
  eq(lateChoiceCard(st({ late: 'seals' }), deadCtx), null, 'no choice card or talk is needed at the seal');
}
ok(TOLL_SEAL_CARD.objective.length <= 70, 'toll seal objective <= 70 chars');
ok(LATE_LINES.seals.includes('No conversation'), 'seal line says no conversation is required');
ok(gameSrc.includes('TOLL_SEALS') && gameSrc.includes("g.name='toll-'") && gameSrc.includes('function ensureLateWorld()'), 'toll seals are staged as world props');
ok(gameSrc.includes('function ensureLateWorld()') && gameSrc.includes('mkFlat(0x7a1f1a,3.4,3.4'), 'toll seal is simple flat mesh in the existing style');
ok(!/GLTFLoader.*toll|toll.*\.glb/i.test(gameSrc), 'toll seals use no new art pipeline or GLB');
ok(gameSrc.includes('function tickLateWorld(dt)') && gameSrc.includes('for(const s of lateWorld.seals) s.visible=arrived;'), 'toll seals show once the late arc opens');
ok(arcSrc.includes('sealsSeen') && LATE_STAGES.includes('seals'), 'sealsSeen is in the late state machine');

// ---------------------------------------------------------------------------
// 2. L2 — Checkpoint at Redrock (pay, run, ally, criminal) + council notice
// ---------------------------------------------------------------------------
const cpCard = lateChoiceCard(st({ late: 'checkpoints' }), { ...deadCtx, wanted: 0 });
eq(cpCard.id, 'checkpoints', 'checkpoint card id');
eq(cpCard.choices.map((c) => c.id), ['pay', 'run', 'ally', 'criminal'], 'checkpoint card has four ways past');
ok(cpCard.choices.every((c) => c.label.length > 4), 'every checkpoint choice has a word label (no colour-only meaning)');
ok(cpCard.choices.find((c) => c.id === 'run').label.includes('skate'), 'run choice names the skate');
ok(cpCard.choices.find((c) => c.id === 'pay').label.includes(TOLL_COST + ' chits'), 'pay choice shows the 4 chit cost at low heat');
// Pay costs chits; 0 chits fails; high wanted heat raises the cost; paying works.
let cp = st({ late: 'checkpoints' });
let r = advanceMidLateStory(cp, at(TOLL_CHECKPOINT, { action: 'pay-toll', chits: 0 }));
eq(r.ok, false, '0 chits cannot pay');
eq(r.reason, 'no-chits');
eq(r.state.late, 'checkpoints', 'failed pay keeps the checkpoint beat');
eq(tollCostFor(0), TOLL_COST, 'toll is 4 chits at low heat');
ok(tollCostFor(5) > tollCostFor(0), 'wanted heat raises the toll cost');
eq(tollCostFor(5), TOLL_COST + TOLL_HEAT_STEP, 'high wanted adds the heat step');
ok(lateChoiceCard(st({ late: 'checkpoints' }), { ...deadCtx, wanted: 5 }).prompt.includes('Wanted heat'), 'checkpoint card warns when wanted heat is high');
ok(lateChoicesWantedLabel(5).length > 8 && lateChoicesWantedLabel(0) === '', 'wanted heat label only appears when heat is up');
r = advanceMidLateStory(cp, at(TOLL_CHECKPOINT, { action: 'pay-toll', chits: TOLL_COST, wanted: 0 }));
eq(r.state.late, 'council', 'pay advances from checkpoints');
eq(r.state.tollPath, 'pay');
eq(r.state.tollPaid, true, 'pay records tollPaid');
r = advanceMidLateStory(cp, at(TOLL_CHECKPOINT, { action: 'pay-toll', chits: TOLL_COST, wanted: 5 }));
eq(r.ok, false, '4 chits is not enough at wanted 5');
r = advanceMidLateStory(cp, at(TOLL_CHECKPOINT, { action: 'pay-toll', chits: tollCostFor(5), wanted: 5 }));
eq(r.state.tollPath, 'pay', 'paying the raised toll works');
// Run the roadblock: real skate action, not a dice roll.
r = advanceMidLateStory(cp, at(TOLL_CHECKPOINT, { action: 'run-roadblock', onSkate: false, speed: 9 }));
eq(r.ok, false, 'run on foot is refused');
eq(r.reason, 'not-skating', 'run needs the skate');
r = advanceMidLateStory(cp, at(TOLL_CHECKPOINT, { action: 'run-roadblock', onSkate: true, speed: 1 }));
eq(r.ok, false, 'run too slow is refused');
r = advanceMidLateStory(cp, at(TOLL_CHECKPOINT, { action: 'run-roadblock', onSkate: true, speed: RUN_SPEED_MIN }));
eq(r.state.late, 'council', 'running the roadblock at speed passes');
eq(r.state.tollPath, 'run', 'run records the path');
r = advanceMidLateStory(cp, at(TOLL_CHECKPOINT, { action: 'run-roadblock', runGate: false }));
eq(r.state.tollPath, 'run', 'unit callers without runGate keep the pure run action');
// Ally and criminal paths.
r = advanceMidLateStory(cp, at(TOLL_CHECKPOINT, { action: 'ally-tollmen' }));
eq(r.state.late, 'council', 'ally advances');
eq(r.state.tollPath, 'ally', 'ally records the tollmen path');
r = advanceMidLateStory(cp, at(TOLL_CHECKPOINT, { action: 'criminal-path' }));
eq(r.state.late, 'council', 'criminal advances');
eq(r.state.tollPath, 'criminal', 'criminal records the path');
eq(r.state.samPath, 'villainous', 'criminal path marks villainous');
ok(gameSrc.includes('openLateChoiceCard()') && gameSrc.includes("b.dataset.lateChoice=c.id"), 'late choice card is wired in game.js');
ok(gameSrc.includes("tickAction = 'run-roadblock'") && gameSrc.includes("player.type === 'skate'") && gameSrc.includes('RUN_SPEED_MIN'), 'game loop triggers the roadblock run from real skate movement');
ok(gameSrc.includes("reputationWanted.crime({ kind:'toll-run'"), 'running the roadblock raises wanted heat (toll-run crime)');
ok(gameSrc.includes("reputationWanted.crime({ kind:'assault'") && gameSrc.includes('Wanted rises'), 'criminal path is a fight that raises wanted');
ok(gameSrc.includes('inventory.chits=Math.max(0,(inventory.chits||0)-cost)'), 'paying spends real chits');
// Roadblock world prop leaves a real gap for the skate.
ok(gameSrc.includes("rb.name='toll-roadblock'"), 'roadblock prop exists');
ok(gameSrc.includes('s*4.4') && gameSrc.includes('s*3.3') && gameSrc.includes('2.6,0.34'), 'roadblock barriers sit at the sides with a centre gap');
// Council notice card is the same with the council dead or gone.
const noticeCard = lateChoiceCard(st({ late: 'council' }), deadCtx);
ok(noticeCard && noticeCard.id === 'council', 'council notice card exists with the council dead');
eq(noticeCard.choices.map((c) => c.id), ['read-notice'], 'notice card reads the notice');
ok(noticeCard.name.includes('COUNCIL'), 'notice card is the council notice');
ok(noticeCard.prompt.includes('alive, dead or gone'), 'notice says it stays if the council is gone');
r = advanceMidLateStory(st({ late: 'council' }), at(BOUNTY_MARKER, { action: 'read-notice' }));
eq(r.state.late, 'pike', 'council notice advances with everyone dead');
ok(COUNCIL_NOTICE_CARD.objective.length <= 70, 'council notice objective <= 70 chars');
ok(gameSrc.includes("notice.name='council-notice'") && gameSrc.includes('BOUNTY_MARKER'), 'council notice world prop sits at the clear board pad');
ok(gameSrc.includes("if (r.event === 'council'") && gameSrc.includes('COUNCIL_NOTICE_CARD.title'), 'council notice card is shown in game');

// ---------------------------------------------------------------------------
// 3. L3 — Vernon Pike at the roadside stop and the sign-only fallback
// ---------------------------------------------------------------------------
eq(VERNON_PIKE.name, 'Vernon Pike');
ok(VERNON_PIKE.remembers.includes('escaped') && VERNON_PIKE.remembers.includes('free'), 'Pike remembers Eli escaped and stayed free');
const pikeCard = lateChoiceCard(st({ late: 'pike' }), BASE_PIKE);
ok(pikeCard && pikeCard.id === 'pike', 'Pike choice card exists when he is alive');
eq(pikeCard.choices.map((c) => c.id), ['contradict', 'play-along', 'leave'], 'Pike card: contradict, play along or leave');
ok(pikeCard.prompt.includes('released') || pikeCard.line.includes('let you go'), 'Pike claims he let Eli go');
ok(PIKE_CARD.title.includes('PIKE'), 'Pike card names him');
for (const [action, stance] of [['pike-contradict', 'contradict'], ['pike-play-along', 'play-along'], ['pike-leave', 'leave']]) {
  const rr = advanceMidLateStory(st({ late: 'pike' }), at(PIKE_SITE, { ...BASE_PIKE, action }));
  eq(rr.state.late, 'bounty', action + ' advances pike -> bounty');
  eq(rr.state.pikeStance, stance, action + ' records the stance');
}
// Missed Pike: the new toll signs alone carry the story.
let pikeDeadCard = lateChoiceCard(st({ late: 'pike' }), deadNathan);
ok(pikeDeadCard && pikeDeadCard.id === 'pike-signs', 'sign-only card replaces Pike when he is dead or gone');
eq(pikeDeadCard.choices.map((c) => c.id), ['pike-leave'], 'sign card can be read and left');
ok(pikeDeadCard.name.includes('TOLL SIGNS') && pikeDeadCard.prompt.includes('toll signs'), 'sign card names the new toll signs');
ok(PIKE_SIGN_CARD.line.includes('RELEASED') && PIKE_SIGN_CARD.line.includes('TOLLMEN'), 'signs name the occupation and the claim');
r = advanceMidLateStory(st({ late: 'pike' }), at(PIKE_SITE, { ...deadNathan, action: 'pike-leave' }));
eq(r.state.late, 'bounty', 'sign-only path advances with Pike dead');
eq(r.state.pikeStance, 'leave');
ok(r.state.fallbacks.includes('pike:signs'), 'sign-only fallback is recorded');
let fallbackPike = advanceMidLateStory(st({ late: 'pike' }), at(PIKE_SITE, { ...deadNathan, action: 'see-evidence' }));
eq(fallbackPike.state.late, 'bounty', 'fallback evidence still carries pike -> bounty');
ok(gameSrc.includes("PIKE_SITE.x, PIKE_SITE.y") && gameSrc.includes("!npcGone('npc-vernon-pike')"), 'Pike figure is hidden when dead or gone');
ok(gameSrc.includes("sg.name='toll-sign-'") && gameSrc.includes("['strip',PIKE_SITE]"), 'new toll signs are staged at the roadside stop');
ok(lateChoiceCard(st({ late: 'pike' }), deadCtx).prompt.includes('No conversation'), 'sign-only card needs no conversation');

// ---------------------------------------------------------------------------
// 4. L4 — Waterloo bounty posters, brand cannot be dropped, heat on the road
// ---------------------------------------------------------------------------
const bountyCard = lateChoiceCard(st({ late: 'bounty' }), deadCtx);
eq(bountyCard.id, 'bounty', 'bounty poster card exists');
eq(bountyCard.choices.map((c) => c.id), ['read-bounty'], 'bounty card reads the poster');
ok(bountyCard.name.includes('WATERLOO BOUNTY') && bountyCard.prompt.includes('bull-horn'), 'bounty card has the bull-horn mark');
ok(bountyCard.prompt.includes('cannot be dropped'), 'bounty card says the brand cannot be dropped');
ok(BOUNTY_CARD.objective.length <= 70, 'bounty objective <= 70 chars');
r = advanceMidLateStory(st({ late: 'bounty' }), at(BOUNTY_MARKER, { action: 'read-bounty' }));
eq(r.state.late, 'resolve', 'bounty advance to resolve');
eq(r.state.brandSeen, true, 'bounty sets brandSeen');
// No action drops the brand; it stays seen.
for (const action of ['drop-brand', 'remove-brand', 'hide-brand', null]) {
  const rr = advanceMidLateStory({ ...st({ late: 'bounty', brandSeen: true }) }, { ...deadCtx, action, anywhere: true });
  eq(rr.state.brandSeen, true, 'brand stays seen after ' + String(action));
}
eq(brandIntact(), true, 'the brand is always on Eli\'s back');
ok(BOUNTY_CARD.body.includes('brand') && BOUNTY_CARD.body.includes('cannot be dropped'), 'brand rule is in the player text');
ok(gameSrc.includes("p.name='bounty-poster-'") && gameSrc.includes("['board',BOUNTY_MARKER.x") && gameSrc.includes("['checkpoint',TOLL_CHECKPOINT.x"), 'bounty posters are staged at the board and the checkpoint');
ok(gameSrc.includes("mkHorn(0x2a1c14,0.9)"), 'poster carries the bull-horn mark');
ok(TOLL_HEAT_STEP > 0 && tollCostFor(4) === TOLL_COST + TOLL_HEAT_STEP, 'wanted heat makes the checkpoint toll road harder');
ok(lateChoicesWantedLabel(4).includes('harder'), 'high heat label says the road is harder');
ok(gameSrc.includes('bountyHunters') || gameSrc.includes('tickWantedHud'), 'wanted heat is tied to live HUD/bounty behaviour');

// ---------------------------------------------------------------------------
// 5. L5 — Return Postage / the Tollmen ledger, tell Nathan or say nothing
// ---------------------------------------------------------------------------
eq(RUTH_DEATH.name, 'Ruth Bell');
eq(RUTH_DEATH.beforeEli, true, 'Ruth died before Eli arrived');
ok(RUTH_DEATH.date.length > 3, 'Ruth has a death date');
ok(LEDGER_ENTRIES.length >= 2, 'ledger records several family charges');
ok(LEDGER_ENTRIES.some((e) => e.name === 'Ruth Bell' && e.family === 'Bell'), 'ledger has Ruth Bell entry');
ok(LEDGER_ENTRIES.every((e) => e.charge > 0 && /dead/.test(e.note)), 'every charge is for a delivery to the dead');
ok(LEDGER_CARD.prompt.includes('Ruth Bell died 3 October'), 'ledger text records Ruth\'s death date');
ok(LEDGER_CARD.prompt.includes('before Eli'), 'ledger text says the date is before Eli arrived');
ok(LEDGER_CARD.prompt.includes('Families were charged'), 'ledger text records family charges');
ok(LEDGER_CARD.prompt.length <= 240, 'ledger card text is short enough for 390x844 (' + LEDGER_CARD.prompt.length + ' chars)');
// Ledger is readable with Nathan dead and no letter.
let led = st({ late: 'resolve', ledgerFound: false });
r = advanceMidLateStory(led, at(LEDGER_MARKER, { ...deadNathan, action: 'read-ledger' }));
eq(r.event, 'ledger', 'reading the ledger fires the ledger beat with Nathan dead and no letter');
eq(r.state.ledgerFound, true, 'ledgerFound saved');
eq(r.state.ledgerRead, true, 'ledgerRead saved');
eq(r.state.late, 'resolve', 'ledger beat keeps the resolve stage');
eq(r.state.toldNathanRuth, false, 'reading the ledger never automatically tells Nathan');
const ledgerCardDead = lateChoiceCard(r.state, deadNathan);
eq(ledgerCardDead.id, 'ledger', 'ledger card shows the tell-Nathan choice');
eq(ledgerCardDead.choices.map((c) => c.id), ['keep-silent'], 'with Nathan dead only say-nothing is offered');
ok(ledgerCardDead.prompt.includes('Nathan is gone'), 'ledger card says Nathan is gone');
ok(ledgerCardDead.prompt.includes('Ruth Bell died'), 'ledger card still shows Ruth\'s death date');
// Trying to tell a dead Nathan is refused and reveals nothing.
let tell = advanceMidLateStory(r.state, at(LEDGER_MARKER, { ...deadNathan, action: 'tell-nathan' }));
eq(tell.ok, false, 'cannot tell Nathan when he is dead');
eq(tell.reason, 'cannot-tell');
eq(tell.state.toldNathanRuth, false, 'dead Nathan is not told');
eq(tell.state.nathanChoice, 'unset', 'refused tell leaves the choice open');
// Say nothing works and unlocks the resolve card.
let silent = advanceMidLateStory(r.state, at(LEDGER_MARKER, { ...deadNathan, action: 'keep-silent' }));
eq(silent.event, 'ledger-choice');
eq(silent.state.nathanChoice, 'silent');
eq(silent.state.toldNathanRuth, false, 'say nothing keeps Ruth private');
eq(lateChoiceCard(silent.state, deadNathan).id, 'resolve', 'resolve card opens after say nothing');
// Nathan alive but the letter was never taken: cannot tell.
ok(canTellNathan(st(), { ...liveNathan, letterTaken: false }) === false, 'cannot tell Nathan without the taken letter');
const noLetterCard = lateChoiceCard({ ...r.state }, { ...liveNathan, letterTaken: false });
eq(noLetterCard.choices.map((c) => c.id), ['keep-silent'], 'letter never taken: only say-nothing');
ok(noLetterCard.prompt.includes('letter never reached Nathan'), 'card says the letter never reached him');
tell = advanceMidLateStory(r.state, at(LEDGER_MARKER, { ...liveNathan, action: 'tell-nathan', letterTaken: false }));
eq(tell.ok, false, 'tell-nathan refused when the letter was never taken');
// Nathan alive and the letter was taken: Eli can tell him, only by explicit choice.
ok(canTellNathan(st(), { ...liveNathan, letterTaken: true }) === true, 'can tell Nathan when alive and letter was taken');
const tellCard = lateChoiceCard({ ...r.state }, { ...liveNathan, letterTaken: true });
eq(tellCard.choices.map((c) => c.id), ['tell-nathan', 'keep-silent'], 'alive Nathan with letter: tell him or say nothing');
let told = advanceMidLateStory(r.state, at(LEDGER_MARKER, { ...liveNathan, action: 'tell-nathan', letterTaken: true }));
eq(told.event, 'ledger-choice');
eq(told.state.nathanChoice, 'tell');
eq(told.state.toldNathanRuth, true, 'Eli can tell Nathan by explicit choice');
ok(told.state !== r.state, 'tell-Nathan is the player\'s explicit choice');
// Keep silent with a live Nathan leaves it private.
let hush = advanceMidLateStory(r.state, at(LEDGER_MARKER, { ...liveNathan, action: 'keep-silent', letterTaken: true }));
eq(hush.state.toldNathanRuth, false, 'say nothing with live Nathan keeps Ruth private');
// No automatic text tells Nathan Ruth is dead for him.
const slice5Text = [
  TOLL_SEAL_CARD.title, TOLL_SEAL_CARD.line, TOLL_SEAL_CARD.body,
  CHECKPOINT_CARD.title, CHECKPOINT_CARD.line, CHECKPOINT_CARD.body,
  PIKE_CARD.title, PIKE_CARD.line, PIKE_CARD.body, PIKE_SIGN_CARD.title, PIKE_SIGN_CARD.line, PIKE_SIGN_CARD.body,
  COUNCIL_NOTICE_CARD.title, COUNCIL_NOTICE_CARD.line, COUNCIL_NOTICE_CARD.body,
  BOUNTY_CARD.title, BOUNTY_CARD.line, BOUNTY_CARD.body,
  LEDGER_CARD.title, LEDGER_CARD.line, LEDGER_CARD.prompt, LEDGER_CARD.body,
  RESOLVE_CARD.title, RESOLVE_CARD.line, RESOLVE_CARD.prompt, RESOLVE_CARD.body,
  LATE_DONE_CARD.title, LATE_DONE_CARD.line, LATE_DONE_CARD.body,
  ...Object.values(LATE_LINES),
  ...['seals', 'checkpoints', 'council', 'pike', 'bounty', 'resolve'].flatMap((late) => {
    const card = lateChoiceCard(st({ late, ledgerFound: true }), { ...liveNathan, letterTaken: false });
    return card ? [card.name, card.prompt, ...card.choices.map((c) => c.label)] : [];
  }),
].join('\n');
ok(!/nathan[^.]{0,50}ruth is dead|ruth is dead[^.]{0,50}nathan/i.test(slice5Text), 'no text tells Nathan Ruth is dead for him');
ok(!/nathan[^.]{0,50}(died|death)[^.]{0,50}ruth|ruth[^.]{0,50}(died|death)[^.]{0,50}nathan/i.test(slice5Text), 'no Nathan line reveals Ruth\'s death automatically');
// Only the explicit tell action sets toldNathanRuth; no other action does.
for (const action of ['see-evidence', 'read-note', 'read-bounty', 'pike-leave', 'keep-silent', 'confront-pike', 'tell-families', 'take-cut', 'leave-pike']) {
  const rr = advanceMidLateStory(r.state, at(LEDGER_MARKER, { ...liveNathan, letterTaken: true, action }));
  ok(rr.state.toldNathanRuth !== true, 'action ' + action + ' never tells Nathan about Ruth');
}

// ---------------------------------------------------------------------------
// 6. L6 — Resolve, completion keeps free roam and the sandbox running
// ---------------------------------------------------------------------------
const ready = { ...r.state };
for (const choice of RESOLVE_CHOICES_ALL) {
  const resolved = { ...ready, nathanChoice: 'silent' };
  const rr = advanceMidLateStory(resolved, { ...deadCtx, ...at(PIKE_SITE), action: choice === 'confront' ? 'confront-pike' : choice === 'families' ? 'tell-families' : choice === 'cut' ? 'take-cut' : 'leave-pike', ledgerBeat: true });
  eq(rr.event, 'late-done', choice + ' completes the main story');
  eq(rr.state.late, 'late-done');
  eq(rr.state.mainDone, true, choice + ' sets mainDone');
  eq(rr.state.resolveChoice, choice, choice + ' records the resolve choice');
  ok(mainStoryComplete(rr.state), choice + ' mainStoryComplete');
  // No ending screen lock: the sandbox tick stays quiet and the state stays done.
  const after = advanceMidLateStory(rr.state, { ...deadCtx, day: 20 });
  eq(after.event, null, choice + ' no ending screen or lock event');
  eq(after.state.mainDone, true, choice + ' stays complete');
  eq(after.state.late, 'late-done');
  eq(midLateObjective(rr.state, deadCtx), MAIN_DONE_OBJECTIVE, choice + ' done objective line');
  ok(MAIN_DONE_OBJECTIVE.length <= 70, 'done objective <= 70 chars');
}
ok(LATE_DONE_CARD.body.includes('Free roam') && LATE_DONE_CARD.body.includes('No ending screen locks the save'), 'completion card says free roam continues and no ending screen locks the save');
ok(RESOLVE_CARD.body.includes('free roam'), 'resolve card says free roam continues');
// F11: late-done now opens the ending card series (ending -> epilogue ->
// credits -> Return to the lot). Each card is dismissible and free roam continues.
ok(gameSrc.includes("if (r.event === 'late-done') showEndingCard();") && gameSrc.includes('function showEndingCard()') && gameSrc.includes("dismissLabel:m.dismissLabel") && gameSrc.includes("onDismiss:()=>{ returnToLot(); }"), 'game shows the dismissible F11 ending cards that end in free roam, not a locking ending screen');
ok(arcSrc.includes('mainDone') && gameSrc.includes('midLateArcs.complete()'), 'completed story returns to normal free roam');
// The aliens are never explained.
ok(!/\b(alien|aliens|ufo|extraterrestrial)\b/i.test(slice5Text), 'no late text explains the aliens');
ok(!/signal summons|cosmic/i.test(slice5Text), 'no final proof that a signal summons anything');
ok(!/\b(Courier|Juno|Beacon|Remnant|Spokes|Choir|Hollow)\b/.test(slice5Text), 'no cut names in slice 5 text');
ok(!/\bsignal ending|homestead ending\b/i.test(slice5Text), 'no old Signal/Homestead ending text');
// Resolve is gated on the ledger + tell-Nathan choice in real play (ledgerBeat).
const earlyFinish = advanceMidLateStory(st({ late: 'resolve', ledgerFound: false }), at(PIKE_SITE, { action: 'confront-pike' }));
eq(earlyFinish.ok, false, 'resolve needs the ledger first in real play');
eq(earlyFinish.reason, 'ledger-unread');
const noChoice = advanceMidLateStory(st({ late: 'resolve', ledgerFound: true }), at(PIKE_SITE, { action: 'confront-pike' }));
eq(noChoice.ok, false, 'resolve needs the tell-Nathan choice first in real play');
eq(noChoice.reason, 'nathan-choice');

// ---------------------------------------------------------------------------
// 7. Dead-Sam trigger wired in the game loop + every later beat still works
// ---------------------------------------------------------------------------
ok(gameSrc.includes('function trySamAttackedByRaid()'), 'game loop has a real Sam danger trigger');
ok(gameSrc.includes('if(st.mid!==\'hide\'&&st.mid!==\'defend\') return false;'), 'Sam danger only applies during hide/defend at 1205');
ok(gameSrc.includes('survival.swarm.listActors') && gameSrc.includes('survival.nightRaid.listActors'), 'Sam danger reads real swarm and night raid actors');
ok(gameSrc.includes("tickAction = 'sam-dies'") && gameSrc.includes("if (tickAction === 'sam-dies' && r.event)"), 'game loop sends sam-dies through midLateArcs');
ok(gameSrc.includes("survival.hud.toast('Sam is gone.'"), 'Sam death shows in the HUD');
// Logic: dead Sam still lets every later beat finish.
const deadSam = advanceMidLateStory(st({ mid: 'search', samAlive: false }), at(HOME_SITE, { action: 'see-evidence' }));
eq(deadSam.state.mid, 'brothers', 'dead Sam search resolves to brothers');
let ds = deadSam.state;
ds = advanceMidLateStory(ds, at(HOME_SITE, { action: 'job-fence' })).state;
ds = advanceMidLateStory(ds, at(HOME_SITE, { action: 'job-wood' })).state;
ds = advanceMidLateStory(ds, at(HOME_SITE, { action: 'job-water' })).state;
ds = advanceMidLateStory(ds, at(HOME_SITE, { action: 'keep-drawing' })).state;
ds = advanceMidLateStory(ds, at(HOME_SITE, { action: 'read-note' })).state;
eq(ds.mid, 'mid-done', 'dead Sam still finishes the mid arc');
ds = advanceMidLateStory(ds, { earlyDone: true, day: 15 }).state;
eq(ds.late, 'seals', 'dead Sam still opens the late arc');
for (const w of walkSlice4AllCases()) ok(w.ok, 'slice 4 dead/handed/sent/hidden walker still passes (' + w.mode + ')');

// ---------------------------------------------------------------------------
// 8. Objectives <= 70 chars everywhere in the late arc, including fallbacks
// ---------------------------------------------------------------------------
const lateStates = [];
for (const late of ['none', 'seals', 'checkpoints', 'council', 'pike', 'bounty', 'resolve', 'late-done']) {
  lateStates.push([late, st({ late })]);
}
lateStates.push(['resolve-ledger-read', st({ late: 'resolve', ledgerFound: true })]);
lateStates.push(['resolve-nathan-silent', st({ late: 'resolve', ledgerFound: true, nathanChoice: 'silent' })]);
lateStates.push(['resolve-nathan-tell', st({ late: 'resolve', ledgerFound: true, nathanChoice: 'tell', toldNathanRuth: true })]);
lateStates.push(['done', st({ late: 'late-done', mainDone: true })]);
for (const [name, state] of lateStates) {
  const obj = midLateObjective(state, deadCtx);
  ok(obj && obj.length <= 70, name + ' objective <= 70 chars (' + (obj ? obj.length : 0) + ': ' + obj + ')');
  const fallback = failForwardLead(state, deadCtx);
  ok(fallback && fallback.text && fallback.text.length > 8, name + ' fallback lead exists');
}
// Long fallback lead text must not clip the late objective (objective stays short).
ok(midLateObjective(st({ late: 'pike' }), deadCtx).length <= 70, 'pike objective short on fallback');

// ---------------------------------------------------------------------------
// 9. Phone-first choice cards: 18 px text, 48-50 px targets, fits 390x844
// ---------------------------------------------------------------------------
ok(/#npc-dialogue h2 \{[^}]*font-size:18px/.test(html), 'choice card title is 18 px');
ok(/#npc-dialogue p \{[^}]*font-size:18px/.test(html), 'choice card text is 18 px');
ok(/#npc-dialogue button \{[^}]*min-height:48px/.test(html), 'choice buttons are at least 48 px tall');
ok(/#npc-dialogue button \{[^}]*font-size:18px/.test(html), 'choice buttons are 18 px');
ok(/#npc-dialogue \{ width: calc\(100vw - 20px/.test(html), 'choice card fits 390 px wide with no horizontal scroll');
ok(/#npc-dialogue button \{ min-height: 50px; font-size: 18px; \}/.test(html), 'phone choice buttons are 50 px tall');
ok(html.includes('#npc-dialogue button:focus-visible'), 'choice buttons keep a visible focus ring');
// F8: the late-card cap rule now outranks the survival phone rule (56vh / 480px)
// so a five-button checkpoint card fits 390x844 without scrolling.
ok(html.includes('body.survival-mode #npc-dialogue.late-card { max-height: min(56vh, 480px); }'), 'late card height fits checkpoint, ledger and resolve choices at 390x844');
ok(gameSrc.includes("box.className='open late-card'"), 'late cards use the tall phone card class');
// Every late card prompt is short and every choice label fits a 390 px card.
for (const late of ['checkpoints', 'council', 'pike', 'bounty']) {
  for (const ctx of [deadCtx, { ...liveNathan, letterTaken: true, wanted: 0 }, { ...BASE_PIKE, wanted: 0 }]) {
    const card = lateChoiceCard(st({ late }), ctx);
    if (!card) continue;
    ok(card.prompt.length <= 300, late + ' prompt short enough for the phone card (' + card.prompt.length + ')');
    for (const c of card.choices) ok(c.label.length <= 48, late + '/' + c.id + ' label fits one/two lines at 390 px (' + c.label.length + ')');
  }
}
for (const card of [lateChoiceCard(st({ late: 'resolve', ledgerFound: true }), deadNathan), lateChoiceCard(st({ late: 'resolve', ledgerFound: true }), { ...liveNathan, letterTaken: true })]) {
  ok(card.prompt.length <= 240, 'resolve prompt short (' + card.prompt.length + ')');
  for (const c of card.choices) ok(c.label.length <= 48, 'resolve label fits at 390 px: ' + c.label);
}
const ledgerCardAll = lateChoiceCard(st({ late: 'resolve', ledgerFound: true }), deadNathan);
ok(ledgerCardAll.prompt.length <= 300, 'ledger card fits 390x844 with short prompt (' + ledgerCardAll.prompt.length + ')');
// Building is blocked while any story card is open (late cards use #npc-dialogue).
const buildBlock = gameSrc.slice(gameSrc.indexOf('function enterBuildMode()'), gameSrc.indexOf('function exitBuildMode()'));
ok(buildBlock.includes('storyCardOpen() || npcDialogueOpen || hudCard'), 'building is blocked while a late story card is open');
ok(/function openLateChoiceCard\([^)]*\)\{[\s\S]{0,500}if\(buildMode\) exitBuildMode\(\);/.test(gameSrc), 'opening a late card closes build mode');
ok(gameSrc.includes("document.getElementById('npc-dialogue')") && gameSrc.includes("b.dataset.lateChoice=c.id"), 'late cards reuse the phone dialogue card');
// Long objective does not clip: HUD objective CSS still single short line + safe area.
ok(/body\.survival-mode #guide-hud\.guide-on,body\.survival-mode #rsw-survival-hud \.sh-objective\{[^}]*width:min\(56vw,218px,calc\(100vw - 182px\)\)/.test(html), 'objective plate stays within the 390 px safe width');

// ---------------------------------------------------------------------------
// 10. Saves: profile flags, rsw.survival.v2 unchanged, old saves load cleanly
// ---------------------------------------------------------------------------
eq(SAVE_KEY, 'rsw.survival.v2', 'save key is still rsw.survival.v2');
const memStorage = (seed = {}) => {
  const m = new Map(Object.entries(seed));
  return {
    getItem: (k) => (m.has(k) ? m.get(k) : null),
    setItem: (k, v) => { m.set(k, String(v)); },
    removeItem: (k) => { m.delete(k); },
  };
};
{
  const storage = memStorage();
  const prof = defaultProfile(505);
  const arc = { ...st({ late: 'resolve', ledgerFound: true, ledgerRead: true, nathanChoice: 'tell', toldNathanRuth: true, brandSeen: true, sealsSeen: true, tollPath: 'run', pikeStance: 'contradict', resolveChoice: 'confront', mainDone: true }), late: 'late-done' };
  prof.flags = { story: { ...defaultStoryState(), early: 'early-done', letterHanded: true }, midLate: arc, reputation: { wanted: 5 } };
  const saved = saveProfile(prof, { storage });
  eq(saved.ok, true, 'slice 5 profile saves');
  const onDisk = JSON.parse(storage.getItem(SAVE_KEY));
  eq(onDisk.flags.midLate.late, 'late-done', 'late stage stored in profile flags');
  eq(onDisk.flags.midLate.ledgerFound, true, 'ledgerFound stored');
  eq(onDisk.flags.midLate.nathanChoice, 'tell', 'nathanChoice stored');
  eq(onDisk.flags.midLate.toldNathanRuth, true, 'toldNathanRuth stored');
  eq(onDisk.flags.midLate.mainDone, true, 'mainDone stored');
  eq(onDisk.flags.story.early, 'early-done', 'story flags stay in profile.flags.story');
  const loaded = loadProfile({ storage });
  eq(loaded.ok, true);
  eq(loaded.errors.length, 0, 'slice 5 reload has no errors');
  const back = normalizeMidLateState(loaded.profile.flags.midLate);
  eq(back.late, 'late-done');
  eq(back.ledgerFound, true);
  eq(back.ledgerRead, true);
  eq(back.nathanChoice, 'tell');
  eq(back.toldNathanRuth, true);
  eq(back.resolveChoice, 'confront');
  eq(back.mainDone, true);
  eq(back.tollPath, 'run');
  eq(back.pikeStance, 'contradict');
  eq(back.sealsSeen, true);
  eq(back.brandSeen, true);
  ok(mainStoryComplete(back), 'reload restores the completed story');
}
// Old saves: no midLate flags, slice 4 midLate state, junk fields -> safe defaults.
{
  const storage = memStorage();
  const old = defaultProfile(506);
  storage.setItem(SAVE_KEY, JSON.stringify(old));
  const loaded = loadProfile({ storage });
  eq(loaded.ok, true, 'old save without late flags loads');
  eq(loaded.errors.length, 0);
  eq(normalizeMidLateState(loaded.profile.flags && loaded.profile.flags.midLate), defaultMidLateState(), 'missing late flags default cleanly');
  const oldArc = defaultProfile(507);
  oldArc.flags = { midLate: { v: 1, mid: 'mid-done', late: 'bounty', tollPath: 'pay', pikeStance: 'leave', ledgerFound: false, sealsSeen: true } };
  storage.setItem(SAVE_KEY, JSON.stringify(oldArc));
  const l2 = loadProfile({ storage });
  eq(l2.ok, true, 'slice 4 late save loads');
  const a2 = normalizeMidLateState(l2.profile.flags.midLate);
  eq(a2.late, 'bounty');
  eq(a2.tollPath, 'pay');
  eq(a2.sealsSeen, true);
  eq(a2.ledgerRead, false, 'missing ledgerRead defaults false');
  eq(a2.nathanChoice, 'unset', 'missing nathanChoice defaults unset');
  eq(a2.toldNathanRuth, false, 'missing toldNathanRuth defaults false');
  const junk = normalizeMidLateState({ ledgerFound: 'yes', nathanChoice: 'shout', toldNathanRuth: 'yes', ledgerRead: 1 });
  eq(junk.nathanChoice, 'unset', 'junk nathanChoice falls back');
  eq(junk.ledgerFound, true);
  eq(junk.ledgerRead, true);
  eq(junk.toldNathanRuth, true);
  eq(normalizeMidLateState(null), defaultMidLateState());
}

// ---------------------------------------------------------------------------
// 11. Combined-failure walkers: everything gone, full story, all resolves
// ---------------------------------------------------------------------------
eq(SLICE5_WALKER_FAILURES.chits, 0);
eq(SLICE5_WALKER_FAILURES.wanted, 5);
eq(SLICE5_WALKER_FAILURES.letter, false);
eq(SLICE5_WALKER_FAILURES.pack.length, 0);
eq(SLICE5_WALKER_FAILURES.keys.length, 0);
for (const id of ['npc-nathan', 'npc-della', 'npc-may-doss', 'npc-curtis-hale', 'npc-leon-ward', 'npc-red-hollis', 'npc-sam', 'npc-vernon-pike', 'npc-hunter']) {
  ok(SLICE5_WALKER_FAILURES.deadContacts.includes(id), 'combined failure includes dead ' + id);
}
const cases5 = walkSlice5AllCases();
eq(cases5.length, 4, 'four resolve choices walked');
for (const w of cases5) {
  ok(w.ok, 'slice 5 combined-failure case ' + w.resolveChoice + ' passes: ' + w.mismatches.join('; '));
  eq(w.state.mainDone, true);
  eq(w.state.late, 'late-done');
  eq(w.state.ledgerFound, true);
  eq(w.state.toldNathanRuth, false, w.resolveChoice + ': Ruth never revealed with Nathan dead');
  eq(w.state.resolveChoice, w.resolveChoice);
  ok(w.steps.some((s) => s.step === 'pay-toll' && s.ok === false), w.resolveChoice + ': 0 chits could not pay');
  ok(w.steps.some((s) => s.step === 'run-slow' && s.ok === false), w.resolveChoice + ': roadblock run needs the skate at speed');
  ok(w.steps.some((s) => s.step === 'run-roadblock' && s.ok !== false), w.resolveChoice + ': roadblock run passes on the skate');
  ok(w.steps.some((s) => s.step === 'council-notice' && s.event === 'pike'), w.resolveChoice + ': council notice works with council dead');
  ok(w.steps.some((s) => s.step === 'pike-signs'), w.resolveChoice + ': toll signs carry Pike beat');
  ok(w.steps.some((s) => s.step === 'sandbox-after-done' && s.event === null), w.resolveChoice + ': sandbox still runs after the ending');
}
const full = walkFullStoryAllChoices();
eq(full.length, 4, 'four full-story combined-failure runs');
for (const w of full) {
  ok(w.ok, 'full-story everything-gone run ' + w.resolveChoice + ' passes: ' + w.mismatches.join('; '));
  eq(w.story.early, 'early-done', w.resolveChoice + ': full run reaches early-done');
  eq(w.story.letterHanded, false, w.resolveChoice + ': no letter hand-over');
  ok(mainStoryComplete(w.state), w.resolveChoice + ': full run completes the main story');
  eq(w.state.toldNathanRuth, false, w.resolveChoice + ': full run never tells dead Nathan');
  const payStep = w.steps.find((s) => s.step === 'pay-fail');
  ok(payStep && payStep.ok === false && payStep.reason === 'no-chits', w.resolveChoice + ': 0 chits could not pay');
  ok(w.steps.some((s) => s.step === 'sandbox-after-done' && s.event === null), w.resolveChoice + ': sandbox continues after main story');
  ok(w.steps.length >= 30, w.resolveChoice + ': full run played every beat (' + w.steps.length + ' steps)');
  const back = normalizeMidLateState(JSON.parse(JSON.stringify(w.state)));
  ok(mainStoryComplete(back), w.resolveChoice + ': full run save round trip keeps completion');
}

console.log(`story_slice5_test: ${n} checks passed`);
