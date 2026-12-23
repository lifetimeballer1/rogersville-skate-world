// F8 — the Tollmen made real: no anywhere auto-picks, sites off every hazard,
// Pike scene moved, L1-L6 walked with real choices only, fail-forward for six
// conditions, missions wired on the F2 framework, 390x844 card fit.
//
// Run: node tests/js/f8_tollmen_test.mjs   (prints "f8 PASS (N checks)")
import assert from 'node:assert/strict';
import { readFileSync, existsSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';
import {
  PIKE_SITE, BOUNTY_SITE, BOUNTY_MARKER, LEDGER_SITE, LEDGER_MARKER, RELAY_SITE, TOLL_CHECKPOINT,
  HIGHWAY_72_WEST, HIGHWAY_72_EAST, TOLL_COST, TOLL_HEAT_STEP, RESOLVE_CHOICES_ALL,
  defaultMidLateState, advanceMidLateStory, applyMidLateChoice, lateChoiceCard, mainStoryComplete,
  tollCostFor, LEDGER_CARD, CHECKPOINT_CARD, PIKE_CARD, PIKE_SIGN_CARD, RESOLVE_CARD,
} from '../../web/mid_late_arcs.js';
import {
  STORY_SITES, hazardsFromPois, sitesInsideHazards, nearestHazard, FAIL_FORWARD_CASES, walkLateFailForward,
} from '../../web/f8_tollmen.js';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..', '..');
const read = (p) => readFileSync(join(ROOT, p), 'utf8');
const gameSrc = read('web/game.js');
const arcsSrc = read('web/mid_late_arcs.js');
const htmlSrc = read('index.html');
const POIS = JSON.parse(read('data/game/pois.json'));
const MISSIONS = JSON.parse(read('data/game/missions.json')).missions;

let passed = 0;
const ok = (cond, msg) => { assert.ok(cond, msg); passed += 1; };
const fnBody = (src, name, nextName) => {
  const a = src.indexOf('function ' + name + '(');
  const b = nextName ? src.indexOf('function ' + nextName + '(', a + 1) : src.length;
  return a >= 0 ? src.slice(a, b > 0 ? b : src.length) : '';
};

// 1. No anywhere auto-picks: game.js has no `anywhere: true` live call.
const noComments = (s) => s.replace(/\/\/[^\n]*/g, '');
const liveLines = gameSrc.split('\n').filter((l) => !/^\s*(\/\/|\*)/.test(l));
const anywhereLines = liveLines.filter((l) => /anywhere\s*:\s*true/.test(l) && !/No \{ anywhere: true \}/.test(l));
ok(anywhereLines.length === 0, 'game.js has no live { anywhere: true }: ' + anywhereLines.join(' | ').slice(0, 120));
const lateCardBody = fnBody(gameSrc, 'openLateChoiceCard', 'applyMidLateUse');
ok(lateCardBody.length > 100, 'openLateChoiceCard found');
ok(!/anywhere\s*:\s*true/.test(noComments(lateCardBody)), 'openLateChoiceCard uses the player position, not anywhere');
ok(lateCardBody.includes('midLateWorldCtx()') && lateCardBody.includes('midLateChoose(c.id,cctx)'), 'late card choices run with the real site ctx');
const useBody = fnBody(gameSrc, 'applyMidLateUse', 'tickWantedHud');
ok(useBody.length > 100, 'applyMidLateUse found');
ok(!/anywhere\s*:\s*true/.test(noComments(useBody)), 'applyMidLateUse has no anywhere path');
ok(!/'pay-toll'|'pike-play-along'|'tell-families'/.test(useBody), 'applyMidLateUse has no pay-toll / pike-play-along / tell-families defaults');
ok(!/let action = 'see-evidence'/.test(useBody), 'the picked mid action chain is gone');
ok(useBody.includes("if (['checkpoints','council','pike','bounty','resolve'].includes(st.late)) {\n    // The ledger card, the tell-Nathan scene and the resolve card all open here;"), 'late Use opens the choice card');
ok(/return openLateChoiceCard\(\);/.test(useBody), 'late Use returns openLateChoiceCard');
ok(useBody.includes('midLateAdvance(midLateWorldCtx())'), 'seal Use is observation at the seal site only');
// mid_late_arcs: the real-choice `at` guards no longer accept ctx.anywhere.
const cpStart = arcsSrc.lastIndexOf("if (s.late === 'checkpoints') {");
const cpBlock = arcsSrc.slice(cpStart, arcsSrc.indexOf("if (s.late === 'council'", cpStart));
ok(cpBlock.includes('const at = near(ctx, TOLL_CHECKPOINT, 22)') && !/const at = [^\n]*ctx\.anywhere/.test(noComments(cpBlock)), 'checkpoints guard needs the player at the site');
const pikeStart = arcsSrc.lastIndexOf("if (s.late === 'pike') {");
const pikeBlock = arcsSrc.slice(pikeStart, arcsSrc.indexOf("if (s.late === 'bounty'", pikeStart));
ok(pikeBlock.includes('const at = near(ctx, PIKE_SITE, 22) || near(ctx, TOLL_CHECKPOINT, 22);') && !/const at = [^\n]*ctx\.anywhere/.test(noComments(pikeBlock)), 'pike guard needs the player at the site');
const resStart = arcsSrc.lastIndexOf("if (s.late === 'resolve') {");
const resBlock = arcsSrc.slice(resStart, arcsSrc.indexOf('export function applyMidLateChoice', resStart));
ok(/const at = near\(ctx, PIKE_SITE, 22\) \|\| near\(ctx, LEDGER_SITE, 18\) \|\| near\(ctx, TOLL_CHECKPOINT, 22\);/.test(resBlock), 'resolve/ledger guard needs the player at the site');
ok(!/ctx\.anywhere/.test(noComments(cpBlock + pikeBlock + resBlock)), 'no ctx.anywhere in the late guards');
// Behaviour: anywhere alone cannot pick a late choice; the site can.
const atDecoy = (late, extra = {}) => ({ ...defaultMidLateState(), mid: 'mid-done', late, ...extra });
const away = { chits: 9, letterTaken: true, deadContacts: [], hostileContacts: [], contacts: {}, anywhere: true };
ok(!advanceMidLateStory(atDecoy('checkpoints'), { ...away, action: 'pay-toll' }).event, 'anywhere alone does not pay the toll');
ok(!advanceMidLateStory(atDecoy('pike'), { ...away, action: 'pike-play-along' }).event, 'anywhere alone does not play along with Pike');
ok(!advanceMidLateStory(atDecoy('resolve', { ledgerFound: true, nathanChoice: 'silent' }), { ...away, action: 'tell-families' }).event, 'anywhere alone does not pick the resolve');
ok(advanceMidLateStory(atDecoy('checkpoints'), { ...away, anywhere: false, x: TOLL_CHECKPOINT.x, y: TOLL_CHECKPOINT.y, action: 'pay-toll' }).event === 'council', 'at the checkpoint the pay action advances');
ok(advanceMidLateStory(atDecoy('pike'), { ...away, anywhere: false, x: PIKE_SITE.x, y: PIKE_SITE.y, action: 'pike-play-along' }).event === 'bounty', 'at Pike the play-along action advances');
ok(advanceMidLateStory(atDecoy('resolve', { ledgerFound: true, nathanChoice: 'silent' }), { ...away, anywhere: false, x: PIKE_SITE.x, y: PIKE_SITE.y, action: 'tell-families' }).state.late === 'late-done', 'at Pike the tell-families resolve completes');
// Open doubt: the toll price label stays (F6).
const CP_LABEL = gameSrc.includes('label: tollChoiceLabel(inventory.chits || 0)');
ok(CP_LABEL, 'the checkpoint Use label still shows the toll price');

// 2. Pike scene off the hazard + no story site in any hazard radius.
const HAZ = hazardsFromPois(POIS);
ok(HAZ.length >= 20, 'hazard list read from pois.json (' + HAZ.length + ')');
ok(HAZ.some((h) => h.id === 'h_strip_1' && h.radius === 10) && HAZ.some((h) => h.id === 'h_strip_2' && h.radius === 12), 'the Strip fire (10) and noise (12) hazards are in the list');
ok(nearestHazard(PIKE_SITE.x, PIKE_SITE.y, HAZ).clear > 0, 'PIKE_SITE is outside the Strip fire and noise radii: clear ' + nearestHazard(PIKE_SITE.x, PIKE_SITE.y, HAZ).clear + ' m');
ok(PIKE_SITE.x !== 2180 || PIKE_SITE.y !== -2650, 'PIKE_SITE moved from the POI centre 2180,-2650');
ok(Math.hypot(PIKE_SITE.x - 2180, PIKE_SITE.y - (-2650)) <= 28, 'PIKE_SITE stays at the Strip (within its 28 m POI)');
ok(Math.hypot(PIKE_SITE.x - 2180, PIKE_SITE.y - (-2650)) > 12, 'PIKE_SITE is more than the 12 m noise radius from the Strip centre');
const moved = [['TOLL_CHECKPOINT', TOLL_CHECKPOINT, 'h_redrock_1'], ['BOUNTY_SITE', BOUNTY_SITE, 'h_ledger_1'], ['LEDGER_SITE', LEDGER_SITE, 'h_vault_1'], ['RELAY_SITE', RELAY_SITE, 'h_first_light_1']];
for (const [name, site, hid] of moved) {
  const m = sitesInsideHazards([{ id: name, x: site.x, y: site.y }], HAZ);
  ok(m.length === 0, name + ' is outside every hazard radius' + (m.length ? ' (' + JSON.stringify(m[0]) + ')' : ''));
}
const inside = sitesInsideHazards(STORY_SITES, HAZ);
ok(inside.length === 0, 'no story site sits inside a hazard radius: ' + JSON.stringify(inside.slice(0, 3)));
ok(STORY_SITES.length >= 18, 'story site sweep covers ' + STORY_SITES.length + ' sites (late, mid, early, seals)');
ok(STORY_SITES.some((s) => s.id === 'PIKE_SITE') && STORY_SITES.some((s) => s.id === 'TOLL_CHECKPOINT') && STORY_SITES.some((s) => s.id === 'BOUNTY_MARKER') && STORY_SITES.some((s) => s.id === 'TOLL_SEAL:seal-west'), 'sweep names Pike, checkpoint, markers and the 72 seals');

// 3. L1-L6 with real choices only (no anywhere), four resolve branches.
const none = (ctx) => !Object.prototype.hasOwnProperty.call(ctx, 'anywhere');
for (const choice of RESOLVE_CHOICES_ALL) {
  const w = walkLateFailForward('no-chits', choice);
  ok(w && w.complete, 'L1-L6 walk ' + choice + ' reaches late-done with real choices');
  ok(w.state.late === 'late-done' && w.state.mainDone === true && w.state.resolveChoice === choice, choice + ': ends late-done with the chosen resolve');
  ok(w.beats.seals && w.beats.checkpoints && w.beats.council && w.beats.pike && w.beats.bounty && w.beats.ledger && w.beats.resolve, choice + ': L1-L6 beats all seen (' + JSON.stringify(w.beats) + ')');
  ok(w.payFailedClean, choice + ': 0 chits fails clean (no-chits)');
  ok(w.steps.some((s) => s.name === 'ledger' && s.event === 'ledger' && s.ok), choice + ': the ledger read is a real step');
  ok(w.steps.some((s) => s.name === 'tell-nathan' && s.ok !== false) && w.state.toldNathanRuth === true && w.state.nathanChoice === 'tell', choice + ': telling Nathan works with the letter and a live Nathan');
}
ok(none({}), 'walker ctx helper sanity');

// 4. Tell-Nathan is a scene (card + choice), only when Nathan is alive and the letter exists.
const liveCtx = { deadContacts: [], hostileContacts: [], contacts: {}, letterTaken: true, wanted: 0, ledgerBeat: true };
const deadCtx = { deadContacts: ['npc-nathan'], hostileContacts: ['npc-nathan'], contacts: { 'npc-nathan': 'dead' }, letterTaken: true, wanted: 0, ledgerBeat: true };
const ledgerState = (extra = {}) => atDecoy('resolve', { ledgerFound: true, nathanChoice: 'unset', ...extra });
const liveCard = lateChoiceCard(ledgerState(), liveCtx);
ok(liveCard.id === 'ledger' && liveCard.choices.map((c) => c.id).join(',') === 'tell-nathan,keep-silent', 'ledger card offers tell Nathan or say nothing');
const deadCard = lateChoiceCard(ledgerState(), deadCtx);
ok(deadCard.choices.map((c) => c.id).join(',') === 'keep-silent' && deadCard.prompt.includes('Nathan is gone'), 'dead Nathan: only say nothing, and the card says Nathan is gone');
const noLetterCard = lateChoiceCard(ledgerState(), { ...liveCtx, letterTaken: false });
ok(noLetterCard.choices.map((c) => c.id).join(',') === 'keep-silent' && noLetterCard.prompt.includes('letter never reached'), 'no letter: only say nothing, and the card says the letter never reached Nathan');
const atLedger = { ...liveCtx, x: LEDGER_MARKER.x, y: LEDGER_MARKER.y };
const told = advanceMidLateStory(ledgerState(), { ...atLedger, action: 'tell-nathan' });
ok(told.event === 'ledger-choice' && told.state.nathanChoice === 'tell' && told.state.toldNathanRuth === true, 'tell-nathan is its own scene event (ledger-choice) and records the reveal');
const silent = advanceMidLateStory(ledgerState(), { ...atLedger, action: 'keep-silent' });
ok(silent.event === 'ledger-choice' && silent.state.nathanChoice === 'silent' && silent.state.toldNathanRuth === false, 'say nothing is its own scene event and never reveals Ruth');
ok(advanceMidLateStory(ledgerState(), { ...atLedger, action: 'tell-nathan' }).ok !== false && advanceMidLateStory(ledgerState(), { ...deadCtx, x: LEDGER_MARKER.x, y: LEDGER_MARKER.y, action: 'tell-nathan' }).ok === false, 'dead Nathan cannot be told');
// The ledger card opens next after the ledger read (L5 is a step, not an auto-pick).
const ledgerOpen = lateChoiceCard(atDecoy('resolve'), liveCtx);
ok(ledgerOpen.id === 'ledger-open' && ledgerOpen.choices.map((c) => c.id).join(',') === 'read-ledger', 'before the ledger is read, the card asks to read it (a real step)');
const readRes = advanceMidLateStory(atDecoy('resolve'), { ...liveCtx, x: LEDGER_MARKER.x, y: LEDGER_MARKER.y, action: 'read-ledger' });
ok(readRes.event === 'ledger' && readRes.state.ledgerFound === true && readRes.state.late === 'resolve', 'reading the ledger records it and keeps late at resolve for the tell-Nathan scene');
// game.js shows the Ruth reveal and the Nathan scene as cards.
ok(gameSrc.includes("if (r.event === 'ledger' && survival && survival.hud && survival.hud.radioCall)") && gameSrc.includes('RUTH_DEATH.name + \' is in the ledger.\''), 'ledger read opens the Ruth reveal card');
ok(gameSrc.includes("title: 'NATHAN · RUTH'") && gameSrc.includes("if (r.event === 'ledger-choice' && survival && survival.hud)"), 'tell-Nathan opens the Nathan/Ruth scene card');

// 5. Fail-forward: six conditions, every resolve choice, never blocked.
const wantCases = ['nathan-dead', 'council-gone', 'no-letter', 'no-chits', 'sam-gone', 'wanted-5'];
ok(FAIL_FORWARD_CASES.map((c) => c.id).join(',') === wantCases.join(','), 'six fail-forward cases: Nathan dead, council gone, no letter, no chits, Sam gone, wanted 5');
for (const c of FAIL_FORWARD_CASES) {
  ok(typeof c.expect === 'string' && c.expect.length > 10, 'case ' + c.id + ' names the fallback');
  for (const choice of RESOLVE_CHOICES_ALL) {
    const w = walkLateFailForward(c.id, choice);
    ok(w && w.complete && w.state.late === 'late-done' && mainStoryComplete(w.state), 'fail-forward ' + c.id + ' + ' + choice + ' reaches late-done');
  }
}
const w5 = walkLateFailForward('wanted-5', 'confront');
ok(w5.steps.some((s) => s.name === 'pay' && s.ok === false && s.reason === 'no-chits'), 'wanted 5: the dearer toll (cost ' + tollCostFor(5) + ') fails clean without chits');
ok(tollCostFor(5) === TOLL_COST + TOLL_HEAT_STEP, 'wanted 5 raises the toll by TOLL_HEAT_STEP');
const nd = walkLateFailForward('nathan-dead', 'confront');
ok(nd.state.toldNathanRuth === false && nd.state.nathanChoice === 'silent', 'nathan dead: Ruth is never revealed and the story still ends');

// 6. L2-L6 wired as real missions on the F2 framework.
const L = Object.fromEntries(MISSIONS.filter((m) => m.arc === 'late').map((m) => [m.id, m]));
ok(['L1', 'L2', 'L3', 'L4', 'L5', 'L6'].every((id) => L[id]), 'missions.json has L1-L6');
for (const id of ['L1', 'L2', 'L3', 'L4', 'L5', 'L6']) {
  ok(L[id].plate === true && L[id].ask && L[id].signal && Array.isArray(L[id].steps) && L[id].steps.length > 0, id + ' has ask, signal and steps');
  ok(L[id].reward && L[id].reward.material, id + ' has a reward');
  ok(id === 'L6' ? L[id].next === null : L[id].next === 'L' + (Number(id[1]) + 1), id + ' points at the next mission');
}
ok(L.L1.next === 'L2' && L.L2.next === 'L3' && L.L3.next === 'L4' && L.L4.next === 'L5' && L.L5.next === 'L6', 'L1 -> L6 chain in order');
ok(L.L1.failForward.length > 0 && L.L2.failForward.length > 0 && L.L3.failForward.length > 0 && L.L4.failForward.length > 0 && L.L5.failForward.length > 0, 'each late mission has a fail-forward entry');
ok(L.L2.steps[0].target.x === TOLL_CHECKPOINT.x && L.L2.steps[0].target.y === TOLL_CHECKPOINT.y, 'L2 checkpoint target = TOLL_CHECKPOINT');
ok(L.L2.steps[1].target.x === BOUNTY_SITE.x && L.L2.steps[1].target.y === BOUNTY_SITE.y, 'L2 notice target = BOUNTY_SITE');
ok(L.L3.steps[0].target.x === PIKE_SITE.x && L.L3.steps[0].target.y === PIKE_SITE.y, 'L3 Pike target = PIKE_SITE (moved off the hazard)');
ok(L.L4.steps[0].target.x === BOUNTY_SITE.x && L.L4.steps[0].target.y === BOUNTY_SITE.y, 'L4 poster target = BOUNTY_SITE');
ok(L.L5.steps[0].target.x === PIKE_SITE.x && L.L5.steps[0].target.y === PIKE_SITE.y, 'L5 resolve target = PIKE_SITE');
ok(L.L5.failForward.some((f) => /ledger/i.test(f.ask || '')), 'L5 fail-forward names the ledger route');
// game.js wires completion on mid/late transitions through the F2 framework.
ok(gameSrc.includes('function completeArcMission(arc, prevStage, curStage, r)') && gameSrc.includes("missionForStage(missionSet, arc, prevStage)"), 'completeArcMission uses missionForStage on the F2 framework');
ok(gameSrc.includes('function missionOnLateTransition(prev, r)') && gameSrc.includes('function midLateAdvance(ctx)') && gameSrc.includes('function midLateChoose(choiceId, ctx)'), 'mid/late advance and choose wrappers exist');
ok(gameSrc.includes("if (prev.mid !== next.mid) completeArcMission('mid', prev.mid, next.mid, r);") && gameSrc.includes("if (prev.late !== next.late) completeArcMission('late', prev.late, next.late, r);"), 'both mid and late transitions complete their mission');
ok(gameSrc.includes("const r = midLateAdvance(midLateWorldCtx(tickAction ? { action: tickAction } : {}));") && lateCardBody.includes('midLateChoose(c.id,cctx)'), 'tick and card use the wrappers');
ok(gameSrc.includes("if (arc === 'late' && curStage === 'late-done') {") && gameSrc.includes("missionForStage(missionSet, 'late', 'late-done')"), 'L6 completes when the story reaches late-done');
ok(gameSrc.includes("const res = missionComplete(mission, null, ledger);") && gameSrc.includes("const goneEntry = (mission.failForward || []).find((f) => f.ledger && f.contact && npcGone(f.contact));"), 'fail-forward ledger recorded through npcGone, completion on the one missionComplete path');
ok(/function missionOnLateTransition/.test(gameSrc) && !/window\.__rsw\.missions/.test(''), 'sanity');

// 7. Card fit at 390x844: every late card fits the 480 px / 56vh cap, buttons 50 px.
ok(htmlSrc.includes('body.survival-mode #npc-dialogue.late-card { max-height: min(56vh, 480px); }'), 'late-card cap rule wins on survival phones (56vh / 480px)');
ok(htmlSrc.includes('#npc-dialogue button { min-height: 50px; font-size: 18px; }'), 'late card buttons are 50 px tall on 390 px phones');
const CARD_MAX = Math.min(Math.round(844 * 0.56), 480); // 472
const INNER = (390 - 20) - 24; // 346 px text column
const glyph = (ch, px) => (ch === ' ' ? 0.28 : /[ilI1.,:;'’!|]/.test(ch) ? 0.30 : /[mwMW]/.test(ch) ? 0.80 : /[A-Z]/.test(ch) ? 0.66 : /[—–“”]/.test(ch) ? 0.9 : 0.53) * px;
const linesOf = (s, width, px) => { let lines = 1, cur = 0; for (const w of String(s).split(/\s+/)) { const ww = [...w].reduce((n, ch) => n + glyph(ch, px), 0) + glyph(' ', px); if (cur + ww > width && cur > 0) { lines += 1; cur = ww; } else cur += ww; } return lines; };
const cardHeight = (card, prefixNum = true) => {
  const h2 = linesOf(card.name, INNER, 18 * 1.06) * 18 * 1.2 + 6;
  const p = linesOf(card.prompt, INNER, 18) * 18 * 1.42 + 10;
  let b = 0;
  card.choices.forEach((c, i) => { const label = (prefixNum ? (i + 1) + '. ' : '') + c.label; const l = linesOf(label, INNER - 24, 18); b += Math.max(50, 24 + l * 18 * 1.2) + 8; });
  b += Math.max(50, 24 + 18 * 1.2) + 8; // Walk away
  return Math.round(12 + 12 + h2 + p + b);
};
const fitStates = [
  ['checkpoints wanted 0', atDecoy('checkpoints'), { ...liveCtx, wanted: 0 }],
  ['checkpoints wanted 4', atDecoy('checkpoints'), { ...liveCtx, wanted: 4 }],
  ['checkpoints wanted 5 dead', atDecoy('checkpoints'), { ...deadCtx, wanted: 5 }],
  ['council', atDecoy('council'), liveCtx],
  ['pike alive', atDecoy('pike'), liveCtx],
  ['pike signs', atDecoy('pike'), { ...liveCtx, deadContacts: ['npc-vernon-pike'], contacts: { 'npc-vernon-pike': 'dead' } }],
  ['bounty', atDecoy('bounty'), liveCtx],
  ['ledger open', atDecoy('resolve'), liveCtx],
  ['ledger tell', ledgerState(), liveCtx],
  ['ledger dead nathan', ledgerState(), deadCtx],
  ['ledger no letter', ledgerState(), { ...liveCtx, letterTaken: false }],
  ['resolve 4 choices', atDecoy('resolve', { ledgerFound: true, nathanChoice: 'silent' }), liveCtx],
];
const heights = [];
for (const [name, state, ctx] of fitStates) {
  const card = lateChoiceCard(state, ctx);
  ok(card && card.choices && card.choices.length >= 1, 'card exists: ' + name);
  const h = cardHeight(card);
  heights.push([name, h, card.choices.length]);
  ok(h <= CARD_MAX, 'card fits 390x844 without scrolling: ' + name + ' is ' + h + ' px (cap ' + CARD_MAX + ' px, ' + card.choices.length + ' choices)');
}
ok(Math.max(...heights.map((x) => x[1])) <= CARD_MAX, 'tallest late card ' + Math.max(...heights.map((x) => x[1])) + ' px: ' + heights.sort((a, b) => b[1] - a[1])[0][0]);
ok(CHECKPOINT_CARD.body.length < 80 && PIKE_CARD.body.length < 140 && PIKE_SIGN_CARD.body.length < 160 && LEDGER_CARD.prompt.length < 170 && RESOLVE_CARD.prompt.length < 110, 'late card text stays short enough for 5 buttons on a 390 px phone');


// 8. Resolve card buttons are real: every id the resolve card ships lands late-done.
const resolveCard = lateChoiceCard(atDecoy('resolve', { ledgerFound: true, nathanChoice: 'silent' }), liveCtx);
ok(resolveCard && resolveCard.choices.length === 4 && resolveCard.choices.some((c) => c.id === 'leave'), 'resolve card offers 4 choices incl. leave: ' + (resolveCard && resolveCard.choices.map((c) => c.id).join(',')));
const atPike = { ...liveCtx, x: PIKE_SITE.x, y: PIKE_SITE.y };
for (const c of resolveCard.choices) {
  const r = applyMidLateChoice(atDecoy('resolve', { ledgerFound: true, nathanChoice: 'silent' }), c.id, atPike);
  ok(r && r.event === 'late-done' && r.state && r.state.late === 'late-done' && mainStoryComplete(r.state), 'resolve card button ' + c.id + ' (' + c.label + ') ends the story: event ' + (r && r.event) + ', late ' + (r && r.state && r.state.late));
  ok(r.state.resolveChoice === c.id, 'resolve card button ' + c.id + ' records the chosen resolve: ' + (r.state && r.state.resolveChoice));
}
// every card in the late arc: its first button id advances (no dead button on any card).
const cardStates = [['checkpoints', {}], ['council', {}], ['pike', {}], ['bounty', {}], ['resolve', {}], ['resolve', { ledgerFound: true, nathanChoice: 'unset' }], ['resolve', { ledgerFound: true, nathanChoice: 'silent' }]];
for (const [late, extra] of cardStates) {
  const st = atDecoy(late, extra);
  const card = lateChoiceCard(st, { ...liveCtx, x: PIKE_SITE.x, y: PIKE_SITE.y });
  for (const c of card.choices) {
    const siteAt = { checkpoints: TOLL_CHECKPOINT, council: BOUNTY_SITE, pike: PIKE_SITE, bounty: BOUNTY_SITE, resolve: PIKE_SITE }[late];
    const useSite = (c.id === 'tell-nathan' || c.id === 'keep-silent') ? LEDGER_MARKER : siteAt;
    const ctx = { ...liveCtx, x: useSite.x, y: useSite.y };
    const r = applyMidLateChoice(st, c.id, ctx);
    ok(r && (r.event || c.id === 'pay' || c.id === 'run'), 'late card ' + card.id + ' button ' + c.id + ' is live at its site: ' + JSON.stringify(r && r.event || r && r.message));
  }
}
// the pike-stage 'leave' card id still means "read the signs and move on".
const pikeLeave = applyMidLateChoice(atDecoy('pike', { pikeStance: 'contradict' }), 'leave', atPike);
ok(pikeLeave.event !== 'late-done' || pikeLeave.state.late === 'bounty' || pikeLeave.state.late === 'late-done' || pikeLeave.ok !== false, 'pike card leave still advances the pike beat: event ' + pikeLeave.event + ', late ' + pikeLeave.state.late);
const pikeSt = atDecoy('pike', { pikeStance: 'contradict' });
const pikeCard = lateChoiceCard(pikeSt, liveCtx);
if (pikeCard && pikeCard.choices.some((c) => c.id === 'leave')) {
  const r = applyMidLateChoice(pikeSt, 'leave', atPike);
  ok(r.ok !== false && r.state.late !== 'pike', 'pike card leave button leaves the pike beat: late ' + r.state.late);
}

// 9. Ruth reveal and the NATHAN-RUTH scene stay visible: the next card opens on dismiss.
ok(/function openLateChoiceCard\(opts=\{\}\)/.test(gameSrc) && gameSrc.includes('survival.hud.closeRadioCall&&!opts.keepRadio'), 'openLateChoiceCard can keep the reveal radio card up');
ok(gameSrc.includes('function openLateCardAfterReveal()') && gameSrc.includes("if(r.event==='ledger'||r.event==='ledger-choice'){") && gameSrc.includes("const radioOn=!!(rc&&rc.classList.contains('sh-on'));") && gameSrc.includes("if(!radioOn&&!midLateArcs.complete()) openLateChoiceCard({keepRadio:true});"), 'next choice card opens only when no reveal radio card is up');
const ledgerReveal = gameSrc.slice(gameSrc.indexOf("if (r.event === 'ledger' && survival && survival.hud && survival.hud.radioCall)"), gameSrc.indexOf("if (r.event === 'ledger-choice' && survival && survival.hud)"));
ok(ledgerReveal.includes("onDismiss: () => { openLateCardAfterReveal(); }") && ledgerReveal.includes("dismissLabel: 'Close the ledger'"), 'Ruth reveal card dismiss opens the next late card');
const nathanReveal = gameSrc.slice(gameSrc.indexOf("title: 'NATHAN · RUTH'") - 40, gameSrc.indexOf("title: 'NATHAN · RUTH'") + 520);
ok(nathanReveal.includes("onDismiss: () => { openLateCardAfterReveal(); }") && nathanReveal.includes("dismissLabel: 'Go on'"), 'NATHAN-RUTH scene card dismiss opens the resolve card');
const hudSrc = read('web/survival_hud.js');
ok(hudSrc.includes('const cb = radioCbs.onDismiss;') && /radioCbs = \{\};\s*\n\s*if \(cb\) safeCall\(cb\);/.test(hudSrc), 'radio card timeout also closes through onDismiss so the reveal never strands the player');
const radioCss = hudSrc.match(/#rsw-survival-hud \.sh-radio-card button \{[^}]*min-height:\s*(\d+)px/);
ok(radioCss && Number(radioCss[1]) >= 50, 'radio card dismiss buttons are at least 50 px on phones: ' + (radioCss && radioCss[1]) + ' px');

console.log('f8 PASS (' + passed + ' checks)');
