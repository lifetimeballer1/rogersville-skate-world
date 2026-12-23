// F11 — endings, epilogue and after.
// Proves: the ending resolver reads samPath x tollPath x town trust x wanted
// heat x the choice ledger and builds ONE ending card (title, 5-8 lines,
// "what you did" from the ledger, never invented); four divergent endings;
// epilogue lines for Sam, Nathan, Della, Pike and the lot change with what
// the player did and say dead/gone/turned-in plainly; the post-game flag
// saves, reloads and keeps the world state; the Radio plays the last call
// once; credits + "Return to the lot"; new game resets story state only;
// the four failure states (no chits, Nathan dead, council gone, Sam gone)
// each still land on an ending card; the ending cards fit 390x844 with
// buttons >= 50 px and no inner scroll; no anywhere:true, no New Game+.
// Run: node tests/js/f11_endings_test.mjs
import assert from 'node:assert';
import { readFileSync } from 'node:fs';
import {
  F11_VERSION, ENDING_CHOICES, ENDING_TITLES, CREDITS_HEAD, FAILURE_STATES,
  endingInputs, endingKey, samOutcomeOf, whatYouDidList, resolveEnding, epilogueLines,
  endingCardModel, epilogueCardModel, creditsCardModel, creditsLines,
  defaultPostGame, normalizePostGame, beginPostGame, shouldPlayLastCall, markLastCallPlayed, markReturnedToLot,
  failureInputs, endingFromFailure,
} from '../../web/f11_endings.js';
import {
  defaultChoiceLedger, normalizeChoiceLedger, recordChoice, CHOICE_CATALOG, catalogChoice,
  checkpointState, pikePosters, councilTone,
} from '../../web/f10_choices.js';
import { defaultMidLateState, normalizeMidLateState, walkFullStoryEverythingGone, RESOLVE_CHOICES_ALL } from '../../web/mid_late_arcs.js';
import { defaultProfile, normalizeProfile } from '../../web/survival_save.js';
import { defaultStoryState } from '../../web/story_state.js';

let n = 0;
const ok = (c, m) => { assert.ok(c, m); n++; };
const eq = (a, b, m) => { assert.deepStrictEqual(a, b, m); n++; };
const read = (rel) => readFileSync(new URL('../../' + rel, import.meta.url), 'utf8');
const gameSrc = read('web/game.js');
const hudSrc = read('web/survival_hud.js');
const html = read('index.html');
const f11Src = read('web/f11_endings.js');

const led = (...ids) => ids.reduce((l, id) => recordChoice(l, id, { day: 12 }), defaultChoiceLedger());
const FULL_LEDGER = led('hide-sam', 'build-fence', 'show-brand', 'talk-sam', 'read-notice', 'pay-toll', 'read-bounty', 'read-ledger', 'tell-nathan', 'tell-families', 's-owh', 's-owh-move-patrol');
const arcFor = (extra = {}) => ({ ...defaultMidLateState(), mid: 'mid-done', late: 'late-done', mainDone: true, ledgerFound: true, nathanChoice: 'tell', ...extra });

// ---------------------------------------------------------------------------
// 1. Ending inputs: reads all five inputs (samPath x tollPath x town trust x
//    wanted heat x ledger)
// ---------------------------------------------------------------------------
const baseIn = endingInputs(defaultStoryState(), arcFor({ resolveChoice: 'confront', hideChoice: 'hide', samNameEarned: true }), FULL_LEDGER, { wanted: 0, chits: 5, day: 18, contactsGone: {} });
eq(baseIn.resolveChoice, 'confront', 'inputs read the resolve choice');
eq(baseIn.checkpoint, 'pass', 'tollPath x ledger -> checkpoint pass (pay-toll)');
eq(baseIn.posters, 'exposed', 'ledger -> Pike exposed (tell-families)');
eq(baseIn.council, 'warm', 'ledger -> council warm');
eq(baseIn.wanted, 0, 'wanted heat read');
eq(baseIn.samOutcome, 'hidden', 'samPath read: hidden');
eq(baseIn.samNameEarned, true, 'Sam name earned read');
eq(baseIn.day, 18, 'day read');
eq(baseIn.failures, [], 'no failure states on a clean run');
// Each of the five inputs changes the ending key or the epilogue.
const e0 = resolveEnding(baseIn, FULL_LEDGER);
const keyOf = (o = {}) => resolveEnding(endingInputs(defaultStoryState(), arcFor({ resolveChoice: 'confront', hideChoice: 'hide', samNameEarned: true, ...(o.arc || {}) }), o.ledger || FULL_LEDGER, { wanted: 0, chits: 5, day: 18, contactsGone: {}, ...(o.opts || {}) }), o.ledger || FULL_LEDGER);
ok(keyOf({ arc: { samPath: 'villainous' } }).epilogue.sam !== e0.epilogue.sam || keyOf({ arc: { samPath: 'villainous' } }).key !== e0.key, 'samPath changes the ending');
ok(keyOf({ opts: { posters: 'power' } }).epilogue.pike !== e0.epilogue.pike, 'tollPath / Pike posters change the ending');
ok(keyOf({ opts: { council: 'cold' } }).epilogue.lot !== e0.epilogue.lot, 'town trust (council tone) changes the ending');
ok(keyOf({ opts: { wanted: 5 } }).key !== e0.key && keyOf({ opts: { wanted: 5 } }).lines.some((l) => /Wanted heat follows/.test(l)), 'wanted heat changes the ending');
ok(keyOf({ ledger: led('hide-sam', 'talk-sam') }).lines.length >= 5 && keyOf({ ledger: led('hide-sam', 'talk-sam') }).whatYouDid.length === 2, 'the ledger changes the ending');
// Derived only from the ledger when no explicit option is passed.
const lOnly = endingInputs(defaultStoryState(), arcFor({ resolveChoice: 'unset', hideChoice: 'unset', samPath: 'unset' }), led('hide-sam', 'turn-in-sam', 'criminal-path', 'take-cut', 'confront-pike'), { wanted: 3, day: 20, contactsGone: {} });
eq(lOnly.resolveChoice, 'confront', 'ledger supplies the resolve choice when the arc has none');
eq(lOnly.checkpoint, 'locked', 'criminal-path -> checkpoint locked');
eq(lOnly.posters, 'exposed', 'confront-pike -> Pike exposed');
eq(lOnly.samOutcome, 'handed-in', 'turn-in-sam -> Sam handed in');
const samGoneIn = endingInputs(defaultStoryState(), arcFor({ searchOutcome: 'taken', hideChoice: 'hide' }), FULL_LEDGER, { wanted: 0, day: 20, contactsGone: {} });
eq(samGoneIn.samOutcome, 'taken', 'taken Sam read from the arc');
eq(samOutcomeOf({ samAlive: false }, null, {}), 'dead', 'dead Sam read');
eq(samOutcomeOf({ hideChoice: 'send-away' }, null, {}), 'sent-away', 'sent-away Sam read');

// ---------------------------------------------------------------------------
// 2. One ending card: title, 5-8 lines, what you did from the ledger only
// ---------------------------------------------------------------------------
ok(e0.lines.length >= 5 && e0.lines.length <= 8, 'ending has 5 to 8 lines: ' + e0.lines.length);
ok(e0.lines.every((l) => typeof l === 'string' && l.length > 8 && l.length <= 72), 'every ending line is a short readable sentence (<= 72 chars): ' + Math.max(...e0.lines.map((l) => l.length)));
ok(typeof e0.title === 'string' && e0.title.length >= 8 && e0.title === e0.title.toUpperCase(), 'ending has an upper-case title');
eq(Object.keys(ENDING_TITLES), ENDING_CHOICES, 'one title per resolve choice');
eq(e0.whatYouDid.map((w) => w.id), FULL_LEDGER.entries.map((e) => e.id), '"what you did" ids equal the ledger entries in order');
for (const w of e0.whatYouDid) eq(w.words, CHOICE_CATALOG[w.id].words, 'what-you-did line is the ledger entry words: ' + w.id);
ok(e0.whatYouDid.every((w) => FULL_LEDGER.entries.some((e) => e.id === w.id)), 'no invented "what you did" item');
eq(whatYouDidList(defaultChoiceLedger()), [], 'an empty ledger gives an empty list (nothing invented)');
const unknownLedger = normalizeChoiceLedger({ v: 1, entries: [{ id: 'custom-1', label: 'A choice of my own', day: 3 }] });
eq(whatYouDidList(unknownLedger), [{ id: 'custom-1', words: 'A choice of my own' }], 'an unknown ledger id falls back to its own label');
const card = endingCardModel(e0);
eq(card.title, e0.title, 'ending card title is the ending title');
eq(card.dismissLabel, 'What came next', 'ending card button');
ok(card.body.includes('WHAT YOU DID') && card.body.includes('· ' + CHOICE_CATALOG['tell-families'].words), 'ending card body carries the what-you-did list');
ok(card.body.includes('· I told the families what the Tollmen did.'), 'ending card list uses the ledger words');
eq(card.objective, 'Main story complete — free roam continues', 'ending card objective');
eq(card.lines, e0.lines, 'ending card keeps the 5-8 lines');
ok(card.body.split('\n').length >= 7, 'ending card body has lines and the list');

// ---------------------------------------------------------------------------
// 3. Four divergent endings
// ---------------------------------------------------------------------------
const endings = {};
for (const c of ENDING_CHOICES) {
  const m = c === 'confront' ? led('hide-sam', 'talk-sam', 'pay-toll', 'confront-pike') : c === 'families' ? led('hide-sam', 'turn-in-sam', 'run-roadblock', 'tell-families') : c === 'cut' ? led('send-sam-away', 'take-cut') : led('hide-sam', 'leave-pike', 'pike-leave');
  const arc = arcFor({ resolveChoice: c, hideChoice: c === 'families' ? 'turn-in' : c === 'cut' ? 'send-away' : 'hide', samPath: c === 'families' ? 'villainous' : 'heroic' });
  endings[c] = resolveEnding(endingInputs(defaultStoryState(), arc, m, { wanted: c === 'families' ? 4 : 0, chits: c === 'confront' ? 3 : 0, day: 21, contactsGone: {} }), m);
}
eq(new Set(ENDING_CHOICES.map((c) => endings[c].id)).size, 4, 'four distinct ending ids');
eq(new Set(ENDING_CHOICES.map((c) => endings[c].title)).size, 4, 'four distinct ending titles');
eq(new Set(ENDING_CHOICES.map((c) => endings[c].lines[0])).size, 4, 'four distinct opening lines');
ok(endings.confront.lines[0].includes('stood at Redrock'), 'confront ending line');
ok(endings.families.lines[0].includes('told the families'), 'families ending line');
ok(endings.cut.lines[0].includes('took Pike’s cut'), 'cut ending line');
ok(endings.leave.lines[0].includes('left the road to Pike'), 'leave ending line');
eq(endings.confront.inputs.checkpoint, 'pass', 'confront arm: checkpoint pass');
eq(endings.families.inputs.checkpoint, 'watched', 'families arm: Redrock watches');
eq(endings.families.lines.some((l) => /Wanted heat follows/.test(l)), true, 'families arm: heat line');
eq(endings.leave.inputs.posters, 'stay', 'leave arm: Pike stays on the Strip');
eq(endingKey(baseIn), 'confront:hidden:name:pass:warm:quiet', 'ending key joins the five inputs');
for (const c of ENDING_CHOICES) {
  for (const key of ['resolveChoice', 'tollPath', 'council', 'wanted', 'ledgerIds']) ok(key in endings[c].inputs, c + ' ending inputs carry ' + key);
}

// ---------------------------------------------------------------------------
// 4. Epilogue lines: Sam, Nathan, Della, Pike, the lot; change with choices;
//    dead / gone / turned in said plainly
// ---------------------------------------------------------------------------
const ep = e0.epilogue;
eq(Object.keys(ep), ['sam', 'nathan', 'della', 'pike', 'lot'], 'epilogue has Sam, Nathan, Della, Pike and the lot');
ok(Object.values(ep).every((l) => typeof l === 'string' && l.length > 20), 'every epilogue line is a full sentence');
const epFor = (arc, ledger, opts = {}) => resolveEnding(endingInputs(defaultStoryState(), arcFor({ resolveChoice: 'confront', hideChoice: 'hide', ...arc }), ledger, { wanted: 0, chits: 5, day: 18, contactsGone: {}, ...opts }), ledger).epilogue;
const epName = epFor({ samNameEarned: true }, FULL_LEDGER);
const epHand = epFor({ hideChoice: 'turn-in', samNameEarned: false }, FULL_LEDGER);
const epSent = epFor({ hideChoice: 'send-away', samNameEarned: false }, FULL_LEDGER);
const epTaken = epFor({ searchOutcome: 'taken', hideChoice: 'hide', samNameEarned: false }, FULL_LEDGER);
const epDeadSam = epFor({ samAlive: false }, FULL_LEDGER);
ok(epName.sam.includes('Thadberry') && epName.sam.includes('gave his name'), 'Sam with his name earned');
ok(epHand.sam.includes('went with the Shepherds'), 'Sam turned in is said plainly');
ok(epSent.sam.includes('left the yard'), 'Sam sent away is said plainly');
ok(epTaken.sam.includes('took Sam'), 'Sam taken is said plainly');
ok(epDeadSam.sam.includes('dead'), 'dead Sam is said plainly');
eq(new Set([epName.sam, epHand.sam, epSent.sam, epTaken.sam, epDeadSam.sam]).size, 5, 'five different Sam epilogue lines');
const epND = epFor({}, FULL_LEDGER, { contactsGone: { 'npc-nathan': true } });
ok(epND.nathan.includes('dead'), 'dead Nathan is said plainly');
ok(epName.nathan.includes('knows what happened to Ruth') && epName.nathan !== epND.nathan, 'Nathan line changes: told vs dead');
const epSilent = epFor({}, led('hide-sam', 'talk-sam', 'keep-silent'), {});
ok(epSilent.nathan !== epName.nathan, 'Nathan line changes: told vs silent');
const epDD = epFor({}, FULL_LEDGER, { contactsGone: { 'npc-della': true } });
ok(epDD.della.includes('dead'), 'dead Della is said plainly');
ok(epName.della.includes('bed behind a locked door') && epName.della !== epDD.della, 'Della line changes with On the Way Home');
ok(epFor({}, led('hide-sam'), {}).della !== epName.della, 'Della line changes without side jobs');
const epPD = epFor({}, FULL_LEDGER, { contactsGone: { 'npc-vernon-pike': true } });
ok(epPD.pike.includes('dead'), 'dead Pike is said plainly');
ok(epName.pike.includes('exposed') && epPD.pike !== epName.pike, 'Pike line changes: exposed vs dead');
ok(endings.leave.epilogue.pike.includes('stays on the Strip') && endings.leave.epilogue.pike !== epName.pike, 'Pike line changes with a choice (leave arm)');
ok(epFor({}, led('hide-sam', 'talk-sam', 'ally-tollmen', 'pike-play-along')).pike.includes('three men'), 'Pike line changes with play-along: three men at the stop');
const epCold = epFor({}, FULL_LEDGER, { council: 'cold' });
ok(epCold.lot.includes('council is cold') && epCold.lot !== epName.lot, 'lot line changes with council tone');
const epCouncilGone = epFor({}, FULL_LEDGER, { contactsGone: { 'npc-may-doss': true, 'npc-curtis-hale': true, 'npc-leon-ward': true } });
ok(epCouncilGone.lot.includes('council is gone'), 'gone council is said plainly');
ok(epFor({}, FULL_LEDGER, { checkpoint: 'locked' }).lot.includes('fought the road'), 'lot line changes with the checkpoint state');
ok(epFor({}, FULL_LEDGER, { checkpoint: 'watched' }).lot.includes('keeps one eye'), 'lot line changes with `run`');
ok(epFor({}, FULL_LEDGER, { checkpoint: 'toll' }).lot.includes('same town with the same toll'), 'lot line changes with the toll');
ok(Object.values(epName).every((l) => l.length <= 150), 'epilogue lines stay short for the phone (<= 150 chars)');
const epCard = epilogueCardModel(e0);
eq(epCard.title, 'EPILOGUE · ROGERSVILLE', 'epilogue card title');
eq(epCard.dismissLabel, 'Credits', 'epilogue card button');
for (const k of ['SAM — ', 'NATHAN — ', 'DELLA — ', 'PIKE — ', 'THE LOT — ']) ok(epCard.body.includes(k), 'epilogue card shows ' + k.trim());
eq(epCard.body.split('\n').length, 5, 'epilogue card has five lines');

// ---------------------------------------------------------------------------
// 5. Credits + Return to the lot + last call once
// ---------------------------------------------------------------------------
const cr = creditsCardModel(e0);
eq(cr.title, 'CREDITS', 'credits card title');
eq(cr.dismissLabel, 'Return to the lot', 'credits button is Return to the lot');
eq(cr.newGameLabel, 'New game — story only', 'credits carries the story-only new game button');
eq(cr.body.split('\n').length, CREDITS_HEAD.length + 2, 'credits card is short: 3 source lines + day line + thanks');
ok(cr.body.includes('Day 18 of the ride ends here.'), 'credits day line uses the ending day');
ok(cr.body.includes('Thank you for playing.'), 'credits thanks line');
ok(creditsLines({ day: 3 }).some((l) => l.includes('three.js r169 (MIT)')), 'credits name three.js (MIT)');
ok(creditsLines({ day: 3 }).some((l) => /OpenStreetMap/.test(l)), 'credits name the open data sources');
ok(cr.body.split('\n').every((l) => l.length <= 92), 'credits lines fit the card width');

eq(defaultPostGame(), { v: F11_VERSION, active: false, endingId: '', title: '', day: 1, resolveChoice: 'unset', lastCallPlayed: false, returnedToLot: false }, 'fresh post-game flag');
let pg = beginPostGame(defaultPostGame(), e0, 18);
eq(pg.active, true, 'beginPostGame sets the flag');
eq(pg.endingId, e0.id, 'post-game keeps the ending id');
eq(pg.title, e0.title, 'post-game keeps the ending title');
eq(pg.resolveChoice, 'confront', 'post-game keeps the resolve choice');
eq(pg.day, 18, 'post-game keeps the day');
eq(pg.lastCallPlayed, false, 'post-game starts with the last call unplayed');
eq(shouldPlayLastCall(pg), true, 'the Radio plays the last call the first time');
pg = markLastCallPlayed(pg);
eq(shouldPlayLastCall(pg), false, 'the Radio plays the last call once');
eq(shouldPlayLastCall(markLastCallPlayed(pg)), false, 'the last call never plays twice');
eq(shouldPlayLastCall(defaultPostGame()), false, 'no last call before an ending');
const again = beginPostGame(pg, endings.families, 22);
eq(again.endingId, e0.id, 'a second beginPostGame on a post-game save keeps the first ending');
eq(beginPostGame(defaultPostGame(), endings.families, 22).endingId, 'families', 'families arm sets its own ending id');
pg = markReturnedToLot(pg);
eq(pg.returnedToLot, true, 'Return to the lot marks the post-game save');
eq(normalizePostGame(JSON.parse(JSON.stringify(pg))), pg, 'post-game flag survives a JSON reload');
eq(normalizePostGame({ active: 1, day: -3, endingId: 'x'.repeat(99), resolveChoice: 'bogus' }).resolveChoice, 'unset', 'post-game normalizes bad values');
// Profile save round trip: profile.flags.postGame survives normalizeProfile.
const prof = defaultProfile(11);
prof.flags.postGame = pg;
prof.flags.choiceLedger = FULL_LEDGER;
const back = normalizeProfile(JSON.parse(JSON.stringify(prof)), 11);
eq(back.flags.postGame, pg, 'post-game flag survives the profile save round trip');
eq(back.flags.choiceLedger.entries.length, FULL_LEDGER.entries.length, 'choice ledger survives next to it');

// ---------------------------------------------------------------------------
// 6. game.js wiring: ending -> epilogue -> credits -> Return to the lot;
//    last call once; save keeps the post-game flag; new game = story only
// ---------------------------------------------------------------------------
ok(/let postGame = normalizePostGame\(survivalProfile\.flags && survivalProfile\.flags\.postGame\)/.test(gameSrc), 'game.js loads the post-game flag from the save');
ok(gameSrc.includes('survivalProfile.flags.postGame = normalizePostGame(postGame);'), 'game.js persists the post-game flag');
ok(gameSrc.includes("if (r.event === 'late-done') showEndingCard();"), 'late-done opens the ending card');
ok(gameSrc.includes('function showEndingCard()') && gameSrc.includes("variant:'tall'"), 'ending card uses the tall radio card');
ok(/function showEndingCard\(\)[\s\S]*?onDismiss:\(\)=>\{ showEpilogueCard\(\); \}/.test(gameSrc), 'ending card button opens the epilogue');
ok(/function showEpilogueCard\(\)[\s\S]*?onDismiss:\(\)=>\{ showCreditsCard\(\); \}/.test(gameSrc), 'epilogue card button opens the credits');
ok(/function showCreditsCard\(\)[\s\S]*?onDismiss:\(\)=>\{ returnToLot\(\); \}/.test(gameSrc), 'credits button returns to the lot');
ok(/if\(shouldPlayLastCall\(postGame\)\)\{ postGame=markLastCallPlayed\(postGame\); try\{ radioVoice\(8\); \}/.test(gameSrc), 'the Radio plays the last call once, flagged in the save');
ok(/if\(!postGame\.active\) postGame=beginPostGame\(postGame, ending, raidDayNow\(\)\);/.test(gameSrc), 'the ending sets the post-game flag');
ok(/function returnToLot\(\)[\s\S]*?markReturnedToLot\(postGame\)/.test(gameSrc), 'returnToLot marks the post-game save');
ok(/window\.__rsw\.postGame = /.test(gameSrc) && /window\.__rsw\.ending = /.test(gameSrc) && /window\.__rsw\.returnToLot = /.test(gameSrc) && /window\.__rsw\.newGame = /.test(gameSrc), 'F11 probes exist (postGame, ending, returnToLot, newGame)');
const ng = gameSrc.match(/function newGameStory\(\)\{([\s\S]*?)\n\}/);
ok(!!ng, 'newGameStory exists');
if (ng) {
  const body = ng[1];
  ok(body.includes('normalizeStoryState(null)') && body.includes('defaultMidLateState()') && body.includes('defaultChoiceLedger()') && body.includes('defaultPostGame()'), 'new game resets story, arc, ledger and post-game flag');
  ok(!/base\.reset|baseReset|storageState\s*=|inventory\s*=|clearProfile|removeItem|localStorage\.clear/.test(body), 'new game never resets the base, inventory, storage or the world file');
  ok(body.includes("reputationWanted.load({ wanted: 0 })"), 'new game resets wanted heat');
}
const codeOnly = (src) => src.split('\n').filter((l) => !/^\s*\/\//.test(l)).join('\n');
ok(!/newGamePlus|New Game\+|NG\+/.test(codeOnly(gameSrc) + codeOnly(f11Src)), 'no New Game+ added (Jesce call, stays open)');
ok(!/anywhere:\s*true/.test(codeOnly(f11Src)) && !/anywhere:\s*true/.test(codeOnly(gameSrc)), 'no anywhere:true path in F11 or game.js');
ok(gameSrc.includes('missionCardBlocked') && /isRadioCardOpen/.test(gameSrc), 'mission completion card waits while a radio card is up');
// World state after the ending is read from the same ledger + arcs: nothing
// resets on reload because the consequences are pure functions of the ledger.
const afterReload = normalizeProfile(JSON.parse(JSON.stringify({ ...prof, flags: { ...prof.flags, postGame: beginPostGame(defaultPostGame(), endings.cut, 21), choiceLedger: led('send-sam-away', 'take-cut', 'criminal-path') } })), 11);
const rl = normalizeChoiceLedger(afterReload.flags.choiceLedger);
eq(checkpointState(rl).mode, 'locked', 'reload: checkpoint stays locked after the ending');
eq(pikePosters(rl).mode, 'paid', 'reload: Pike posters stay paid');
eq(councilTone(rl).tone, 'cold', 'reload: council stays cold');
eq(afterReload.flags.postGame.active, true, 'reload: post-game stays on');
eq(afterReload.flags.postGame.endingId, 'cut', 'reload: the ending id stays');

// ---------------------------------------------------------------------------
// 7. The four failure states still land on an ending card
// ---------------------------------------------------------------------------
eq(FAILURE_STATES, ['no-chits', 'nathan-dead', 'council-gone', 'sam-gone'], 'four failure states');
for (const kind of FAILURE_STATES) {
  const e = endingFromFailure(kind, led('hide-sam', 'talk-sam', 'tell-families'), { arc: { resolveChoice: 'confront', hideChoice: 'hide', samNameEarned: true }, wanted: 0, chits: 4, day: 19, contactsGone: {} });
  ok(!!e && !!e.title && e.lines.length >= 5 && e.lines.length <= 8, kind + ': still lands on a valid ending card');
  ok(e.card && e.card.dismissLabel === 'What came next' && e.card.body.length > 40, kind + ': ending card is complete');
  ok(e.failures.includes(kind), kind + ': the failure state is recorded on the ending');
}
const eNoChits = endingFromFailure('no-chits', led('hide-sam'), { arc: { resolveChoice: 'leave' }, chits: 0, day: 19, contactsGone: {} });
eq(eNoChits.id, 'leave', 'no chits: the leave ending still plays');
const eNathan = endingFromFailure('nathan-dead', led('hide-sam'), { arc: { resolveChoice: 'families' }, chits: 2, day: 19, contactsGone: {} });
ok(eNathan.epilogue.nathan.includes('dead'), 'Nathan dead: the epilogue says so plainly');
const eCouncil = endingFromFailure('council-gone', led('hide-sam'), { arc: { resolveChoice: 'confront' }, chits: 2, day: 19, contactsGone: {} });
ok(eCouncil.epilogue.lot.includes('council is gone'), 'council gone: the epilogue says so plainly');
const eSam = endingFromFailure('sam-gone', led('hide-sam'), { arc: { resolveChoice: 'confront', hideChoice: 'hide' }, chits: 2, day: 19, contactsGone: {} });
ok(eSam.epilogue.sam.includes('left the yard'), 'Sam gone: the epilogue says so plainly');
// The combined all-contacts-dead walker (F10) still ends with a valid ending.
for (const c of RESOLVE_CHOICES_ALL) {
  const w = walkFullStoryEverythingGone({ resolveChoice: c });
  ok(w.ok && w.state.mainDone && w.state.late === 'late-done', 'everything-gone walk (' + c + ') reaches mainDone');
  const wl = led('hide-sam', 'turn-in-sam', 'keep-silent', 'read-ledger', c === 'families' ? 'tell-families' : c === 'cut' ? 'take-cut' : c === 'leave' ? 'leave-pike' : 'confront-pike');
  const we = resolveEnding(endingInputs(w.story, w.state, wl, { wanted: 5, chits: 0, day: 30, contactsGone: { 'npc-nathan': true, 'npc-della': true, 'npc-vernon-pike': true, 'npc-may-doss': true, 'npc-curtis-hale': true, 'npc-leon-ward': true } }), wl);
  ok(we.title === ENDING_TITLES[c] && we.lines.length >= 5 && we.lines.length <= 8, 'everything-gone walk (' + c + ') still builds the ending card');
  ok(we.epilogue.nathan.includes('dead') && we.epilogue.della.includes('dead') && we.epilogue.pike.includes('dead') && we.epilogue.lot.includes('council is gone'), 'everything-gone (' + c + '): every dead contact is said plainly');
}
// Failure inputs keep the base fields they are given.
const fi = failureInputs('council-gone', { arc: { resolveChoice: 'cut' }, contactsGone: {}, chits: 1 });
eq(fi.arc.resolveChoice, 'cut', 'failure inputs keep the arc');
eq(fi.contactsGone['npc-may-doss'] + fi.contactsGone['npc-curtis-hale'] + fi.contactsGone['npc-leon-ward'], 3, 'council-gone kills all three council members');

// ---------------------------------------------------------------------------
// 8. Card fit 390x844: tall radio card, no inner scroll, buttons >= 50 px,
//    stick steps aside, guide hint hidden
// ---------------------------------------------------------------------------
const tallRule = hudSrc.match(/\.sh-radio-card\.sh-radio-tall \{([^}]*)\}/);
ok(!!tallRule, 'tall radio card rule exists');
ok(/max-height:\s*calc\(100vh - 170px - env\(safe-area-inset-top, 0px\)\)/.test(tallRule ? tallRule[1] : ''), 'tall card cap leaves 20 px at the bottom of 844');
ok(/\.sh-radio-card\.sh-radio-tall \.sh-radio-body \{[^}]*white-space:\s*pre-line/.test(hudSrc), 'tall card body shows line breaks');
ok(/\.sh-radio-card\.sh-radio-tall button \{[^}]*min-height:\s*(\d+)px/.test(hudSrc) && Number(hudSrc.match(/\.sh-radio-card\.sh-radio-tall button \{[^}]*min-height:\s*(\d+)px/)[1]) >= 50, 'tall card buttons are >= 50 px');
ok(/\.sh-radio-card button \{[^}]*min-height:\s*(\d+)px/.test(hudSrc) && Number(hudSrc.match(/\.sh-radio-card button \{[^}]*min-height:\s*(\d+)px/)[1]) >= 50, 'radio card buttons are >= 50 px');
ok(hudSrc.includes("radioCard.classList.toggle('sh-radio-tall', tall)") && hudSrc.includes("document.body.classList.toggle('ending-open', tall)"), 'radioCall toggles the tall card and the ending body class');
ok(/radioCard\.classList\.remove\('sh-radio-tall'\)/.test(hudSrc) && /document\.body\.classList\.remove\('ending-open'\)/.test(hudSrc), 'closing the radio card clears the tall card and the ending body class');
ok(html.includes('body.ending-open #rsw-touch') && html.includes('body.ending-open #use-btn'), 'the stick and Use button step aside while the ending card is up');
ok(html.includes('body:has(#rsw-survival-hud.sh-radio-on) #guide-hud'), 'the guide hint is hidden while the ending cards are up');
// F11 fix pass: nothing floats over the ending card; return to the lot lands at 1205.
ok(html.includes('body.ending-open #rsw-weapon-strip') && html.includes('body.ending-open #rsw-survival-hud .sh-needs'), 'the weapon strip and needs bars step aside while the ending card is up');
ok(html.includes('body.ending-open #toast') && html.includes('body.ending-open #raid-banner') && html.includes('body.ending-open #rsw-survival-hud .sh-toast'), 'base toast, raid banner and HUD toast cannot draw over the ending card');
ok(gameSrc.includes("if (r.line && r.event !== 'late-done')"), 'the late-done line does not float a banner or toast over the ending card');
ok(/function clearToastsForEnding\(\)\{[\s\S]*?survival\.hud\.toast\(''\)[\s\S]*?toastEl\.style\.opacity='0'[\s\S]*?raidBannerEl\.style\.display='none'/.test(gameSrc), 'clearToastsForEnding clears the HUD toast, #toast and the raid banner');
ok(/function showEndingCard\(\)\{[\s\S]*?clearToastsForEnding\(\);\s*\n\s*const m=endingCardModel\(ending\);/.test(gameSrc), 'showEndingCard clears toasts before opening the ending card');
ok(/function placePlayerAt\(x, y\) \{[\s\S]*?player\.x = Number\(x\); player\.y = Number\(y\);\s*\n\s*player\.v = 0;\s*\n\s*player\.z = groundHeight\(player\.x, player\.y\);\s*\n\s*snapChaseCamera\(\);/.test(gameSrc), 'placePlayerAt sets player x/y/z and snaps the chase camera');
ok(/function returnToLot\(\)\{[\s\S]*?placePlayerAt\(HOME_SITE\.x, HOME_SITE\.y\);/.test(gameSrc), 'returnToLot puts Eli at the 1205 lot (HOME_SITE)');
ok(!/placePlayer\(HOME_SITE\.x/.test(gameSrc), 'no caller uses the argument-less placePlayer for a site move');
// Estimated height at 390x844 (370 px card, 13.5 px body, 48 chars a line,
// 16.5 px a line; header, title, objective and the 52 px button row ~ 190 px):
const estCard = (m) => {
  const chars = 48;
  const bodyLines = m.body.split('\n').reduce((s, l) => s + Math.max(1, Math.ceil(l.length / chars)), 0);
  return Math.round(190 + bodyLines * 16.5 + ((m.lines || []).length) * 2);
};
for (const c of ENDING_CHOICES) {
  const h = estCard(endings[c].card);
  ok(h <= 844 - 170, c + ' ending card fits 390x844 without scroll (est ' + h + ' <= 674 px)');
}
ok(estCard(endingCardModel(e0)) <= 844 - 170, 'the full-ledger ending card fits 390x844 without scroll (est ' + estCard(endingCardModel(e0)) + ' px)');
ok(estCard(epilogueCardModel(e0)) <= 844 - 170, 'the epilogue card fits 390x844 without scroll (est ' + estCard(epilogueCardModel(e0)) + ' px)');
ok(estCard(creditsCardModel(e0)) <= 844 - 170, 'the credits card fits 390x844 without scroll (est ' + estCard(creditsCardModel(e0)) + ' px)');

console.log(`f11 PASS (${n} checks)`);
