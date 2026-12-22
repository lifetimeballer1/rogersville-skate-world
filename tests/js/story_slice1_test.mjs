// Game Bible Slice 1 — Arrival (E1, E2).
// Proves: arrival card at 1295, one tap opens Ruth's letter, help fires at
// 0.5 of Day 1 (under 5 minutes), never twice, replay works, reload restores
// letterRead and the help stage, old saves load cleanly.
// Run: node tests/js/story_slice1_test.mjs
import assert from 'node:assert';
import { readFileSync } from 'node:fs';
import {
  RUTH_LETTER, ARRIVAL_CARD, HELP_CARD_TITLE, HELP_CALL_LINE, HELP_OBJECTIVE_MAX,
  defaultStoryState, normalizeStoryState, shouldShowArrival, markArrivalSeen, markLetterRead,
  helpStage, helpCardFor, radioReplayFor, advanceEarlyStory, storyObjective, earlyObjective,
  EARLY_LINES, HELP_SITE,
} from '../../web/story_state.js';
import { dayLengthFor } from '../../web/day_cycle.js';
import { SAVE_KEY, defaultProfile, saveProfile, loadProfile } from '../../web/survival_save.js';

let n = 0;
const ok = (c, m) => { assert.ok(c, m); n++; };
const eq = (a, b, m) => { assert.deepStrictEqual(a, b, m); n++; };

// ---------------------------------------------------------------------------
// 1. Pure story logic: arrival card, one-tap read gate, help at 0.5, no repeat
// ---------------------------------------------------------------------------
const fresh = defaultStoryState();
eq(shouldShowArrival(fresh), true, 'fresh Survival start shows the arrival card');
ok(ARRIVAL_CARD.lines.join(' ').includes('Eli Thadberry'), 'arrival card names Eli Thadberry');
ok(ARRIVAL_CARD.lines.join(' ').includes('Ruth Bell') && ARRIVAL_CARD.lines.join(' ').includes('letter'),
  'arrival card names Ruth\'s letter');
ok(ARRIVAL_CARD.lines.join(' ').includes('crest'), 'arrival card points at the board');
ok(ARRIVAL_CARD.readLabel.length > 0 && ARRIVAL_CARD.dismissLabel.length > 0, 'arrival card has read and dismiss labels');

// Dismissing the card does not mark the letter read; it only stops the card.
const dismissed = markArrivalSeen(fresh);
eq(dismissed.arrivalSeen, true);
eq(dismissed.letterRead, false, 'dismiss without reading leaves letterRead false');
eq(shouldShowArrival(dismissed), false, 'dismissed arrival card does not reappear');
eq(shouldShowArrival(normalizeStoryState({ ...fresh, letterRead: true })), false, 'letter read hides the arrival card');

// One tap on Read marks the letter read and keeps the arrival card gone.
const read = markLetterRead(fresh);
eq(read.letterRead, true, 'one tap marks letterRead');
eq(read.arrivalSeen, true);
eq(shouldShowArrival(read), false);
ok(RUTH_LETTER.lines.length >= 5 && RUTH_LETTER.lines[0] === 'Nathan,' && RUTH_LETTER.lines.at(-1) === '— Mama',
  'letter carries the full Ruth Bell text');
ok(RUTH_LETTER.title.includes('Ruth Bell') && RUTH_LETTER.title.includes('Nathan'), 'letter title names Ruth and Nathan');

// Day length: 0.5 of Day 1 must fall inside the first five minutes.
const halfDay1Seconds = 0.5 * dayLengthFor(1);
ok(halfDay1Seconds <= 300, 'half of Day 1 falls within five minutes (' + halfDay1Seconds + ' s)');
// F1: the broken help call follows the barricade, not the clock.
eq(advanceEarlyStory(fresh, { day: 1, progress: 0.5 }).event, null, 'no help at 0.5 of Day 1 before the barricade');
eq(advanceEarlyStory(fresh, { day: 1, progress: 0.74 }).event, null, 'no help before the dusk fallback');
const first = advanceEarlyStory(fresh, { day: 1, progress: 0.3, barricaded: true });
eq(first.event, 'help1', 'help fires when the front door is barricaded');
// Fail-forward: a player who never builds still hears the call at dusk.
eq(advanceEarlyStory(fresh, { day: 1, progress: 0.75 }).event, 'help1', 'help fires at dusk if no barricade was built');
eq(first.state.early, 'help1');
eq(first.state.helpDay, 1);
eq(helpStage(first.state), 'help1');
eq(helpStage(fresh), 'none');

// Radio call card content + one objective line of 70 characters or less.
const card = helpCardFor(first.state, first.event);
ok(card, 'help card exists after the call');
eq(card.title, HELP_CARD_TITLE);
eq(card.line, HELP_CALL_LINE);
ok(card.body.includes('Outskirts'), 'card body says outskirts');
ok(card.objective.length <= HELP_OBJECTIVE_MAX, 'help objective is ' + card.objective.length + ' chars (<= 70)');
ok(card.objective.includes('outskirts'), 'help objective names the outskirts');
eq(helpCardFor(fresh), null, 'no help card before the call');
eq(radioReplayFor(fresh), null, 'nothing to replay before the call');
// The HUD objective line (storyObjective + distance) speaks before the sedan runs.
const obj1 = storyObjective(first.state, false, 1);
ok(obj1 && obj1.includes('outskirts'), 'help1 objective shows before the sedan runs');
ok((obj1 + ' — 1234 m').length <= HELP_OBJECTIVE_MAX, 'help1 objective + distance stays <= 70 chars');
const help2state = advanceEarlyStory({ ...first.state, helpDay: 1 }, { day: 3, progress: 0.4 });
eq(help2state.event, 'help2');
const obj2 = storyObjective(help2state.state, false, 3);
ok(obj2 && obj2.includes('outskirts'), 'help2 objective shows before the sedan runs');
ok((obj2 + ' — 1234 m').length <= HELP_OBJECTIVE_MAX, 'help2 objective + distance stays <= 70 chars');

// Help never fires twice (same day, later progress, reloaded state).
eq(advanceEarlyStory(first.state, { day: 1, progress: 0.7 }).event, null, 'help1 does not fire twice in Day 1');
eq(advanceEarlyStory(first.state, { day: 1, progress: 1 }).event, null, 'help1 does not fire twice at day end');
const reloadedHelp = normalizeStoryState(JSON.parse(JSON.stringify(first.state)));
eq(advanceEarlyStory(reloadedHelp, { day: 1, progress: 0.9 }).event, null, 'reloaded help stage does not re-fire help1');
eq(reloadedHelp.early, 'help1');
eq(reloadedHelp.helpDay, 1);

// Replay: the first "help" call stays available from Radio after it aired.
const replay = radioReplayFor(first.state);
ok(replay && replay.line === HELP_CALL_LINE, 'radio replay keeps the broken help line');
ok(replay.body.includes('Outskirts') && replay.objective.length <= HELP_OBJECTIVE_MAX, 'radio replay has body + short objective');
eq(radioReplayFor({ ...first.state, early: 'help2' }).line, HELP_CALL_LINE, 'replay works during help2');
eq(radioReplayFor({ ...first.state, early: 'trap' }).body, EARLY_LINES.help1, 'replay stays the first call later in the chain');
eq(helpCardFor({ ...first.state, early: 'trap' }, 'help1').body, EARLY_LINES.help1, 'help card replay uses the first call');
// Riding to the outskirts still works as before (E2 -> E3 lead unchanged).
eq(advanceEarlyStory(first.state, { day: 1, x: HELP_SITE.x, y: HELP_SITE.y }).event, 'investigate');

// ---------------------------------------------------------------------------
// 2. Persist in rsw.survival.v2: reload restores letterRead and help stage
// ---------------------------------------------------------------------------
const memStorage = (seed = {}) => {
  const m = new Map(Object.entries(seed));
  return {
    getItem: (k) => (m.has(k) ? m.get(k) : null),
    setItem: (k, v) => { m.set(k, String(v)); },
    removeItem: (k) => { m.delete(k); },
  };
};
eq(SAVE_KEY, 'rsw.survival.v2', 'save key is the existing rsw.survival.v2 key (job text typo rws)');

{
  const storage = memStorage();
  const prof = defaultProfile(1234);
  prof.flags = { story: { ...markLetterRead(first.state) } };
  const saved = saveProfile(prof, { storage });
  eq(saved.ok, true, 'profile saves to the existing rsw.survival.v2 key');
  const onDisk = JSON.parse(storage.getItem(SAVE_KEY));
  eq(onDisk.flags.story.letterRead, true, 'letterRead is stored in the v2 save');
  eq(onDisk.flags.story.early, 'help1', 'help stage is stored in the v2 save');
  const loaded = loadProfile({ storage });
  eq(loaded.ok, true);
  eq(loaded.errors.length, 0, 'reload has no errors');
  const story = normalizeStoryState(loaded.profile.flags.story);
  eq(story.letterRead, true, 'reload restores letterRead');
  eq(story.arrivalSeen, true, 'reload remembers the arrival card was handled');
  eq(story.early, 'help1', 'reload restores the help stage');
  eq(story.helpDay, 1);
  eq(shouldShowArrival(story), false, 'reload after reading does not show the arrival card again');
  eq(advanceEarlyStory(story, { day: 1, progress: 0.8 }).event, null, 'help does not fire again after reload');
  ok(radioReplayFor(story), 'replay is still available after reload');
}

// Old saves: no story flags, no new fields, junk fields -> safe defaults, never an error.
{
  const storage = memStorage();
  const old = defaultProfile(99); // fresh v2 profile with flags: {} (no story key)
  storage.setItem(SAVE_KEY, JSON.stringify(old));
  const loaded = loadProfile({ storage });
  eq(loaded.ok, true, 'old save without story flags loads');
  eq(loaded.errors.length, 0, 'old save without story flags has no errors');
  const story = normalizeStoryState(loaded.profile.flags && loaded.profile.flags.story);
  eq(story, defaultStoryState(), 'missing story flags fall back to defaults');
  eq(story.letterRead, false);
  eq(story.arrivalSeen, false);
  eq(story.early, 'none');
  eq(shouldShowArrival(story), true, 'old fresh save still gets the arrival card');

  // Old story state written before Slice 1: help stage only, no letterRead/arrivalSeen.
  const oldStory = defaultProfile(99);
  oldStory.flags = { story: { v: 1, early: 'help1', helpDay: 1 } };
  storage.setItem(SAVE_KEY, JSON.stringify(oldStory));
  const loaded2 = loadProfile({ storage });
  eq(loaded2.ok, true, 'old story save loads');
  const s2 = normalizeStoryState(loaded2.profile.flags.story);
  eq(s2.letterRead, false, 'missing letterRead defaults to false');
  eq(s2.arrivalSeen, false, 'missing arrivalSeen defaults to false');
  eq(s2.early, 'help1', 'existing help stage is kept');
  eq(s2.helpDay, 1);
  eq(shouldShowArrival(s2), false, 'old save mid-help does not replay the arrival card');
  eq(advanceEarlyStory(s2, { day: 1, progress: 0.9 }).event, null, 'old save mid-help does not re-fire help1');

  // Missing flags object entirely, junk story object, and null letterRead.
  const noFlags = defaultProfile(7); delete noFlags.flags;
  storage.setItem(SAVE_KEY, JSON.stringify(noFlags));
  const loaded3 = loadProfile({ storage });
  eq(loaded3.ok, true, 'save without flags loads');
  eq(normalizeStoryState(loaded3.profile.flags && loaded3.profile.flags.story), defaultStoryState());
  eq(normalizeStoryState({ letterRead: 'yes', arrivalSeen: 3, early: 'nonsense' }).early, 'none');
  eq(normalizeStoryState({ letterRead: 'yes' }).letterRead, true);
  eq(normalizeStoryState({ early: 'help1' }).letterRead, false);
}

// ---------------------------------------------------------------------------
// 3. HUD cards in a minimal DOM: one tap opens the letter; replay; no hold
// ---------------------------------------------------------------------------
class ClassList {
  constructor() { this.set = new Set(); }
  add(...c) { c.forEach((x) => this.set.add(x)); }
  remove(...c) { c.forEach((x) => this.set.delete(x)); }
  toggle(c, force) {
    if (force === undefined) { if (this.set.has(c)) this.set.delete(c); else this.set.add(c); }
    else if (force) this.set.add(c); else this.set.delete(c);
    return this.set.has(c);
  }
  contains(c) { return this.set.has(c); }
}
class FakeEl {
  constructor(tag) {
    this.tagName = String(tag).toUpperCase();
    this.children = []; this.parentNode = null;
    this.classList = new ClassList();
    this.style = {}; this.attrs = {}; this.listeners = {};
    this._text = ''; this._html = ''; this.hidden = false;
    this.scrollTop = 0; this.id = ''; this.type = '';
  }
  set className(v) { this.classList = new ClassList(); String(v).split(/\s+/).filter(Boolean).forEach((c) => this.classList.add(c)); }
  get className() { return [...this.classList.set].join(' '); }
  set textContent(v) { this._text = String(v); this.children = []; }
  get textContent() { return this.children.length ? this.children.map((c) => c.textContent).join('') : this._text; }
  set innerHTML(v) { this._html = String(v); this.children = []; this._text = ''; }
  get innerHTML() { return this._html; }
  append(...nodes) { for (const node of nodes) this.appendChild(node); }
  appendChild(node) { node.parentNode = this; this.children.push(node); return node; }
  removeChild(node) { this.children = this.children.filter((c) => c !== node); node.parentNode = null; return node; }
  remove() { if (this.parentNode) this.parentNode.removeChild(this); }
  setAttribute(k, v) { this.attrs[k] = String(v); }
  getAttribute(k) { return this.attrs[k] !== undefined ? this.attrs[k] : null; }
  addEventListener(type, fn) { (this.listeners[type] || (this.listeners[type] = [])).push(fn); }
  click() { for (const fn of this.listeners.click || []) fn({ preventDefault() {}, target: this }); }
  focus() { this._focused = true; }
  getBoundingClientRect() { return { left: 0, top: 0, right: 390, bottom: 844, width: 390, height: 844 }; }
  querySelectorAll(sel) {
    const out = [];
    const match = (el) => {
      if (sel.startsWith('#')) return el.id === sel.slice(1);
      if (sel.startsWith('.')) return sel.slice(1).split('.').every((c) => el.classList.contains(c));
      return el.tagName.toLowerCase() === sel.toLowerCase();
    };
    const walk = (el) => { for (const c of el.children) { if (match(c)) out.push(c); walk(c); } };
    walk(this);
    return out;
  }
  querySelector(sel) { return this.querySelectorAll(sel)[0] || null; }
}
const fakeDoc = {
  head: new FakeEl('head'), body: new FakeEl('body'), documentElement: new FakeEl('html'),
  createElement: (tag) => new FakeEl(tag),
  getElementById(id) { return this.head.querySelector('#' + id) || this.body.querySelector('#' + id); },
};
globalThis.document = fakeDoc;
globalThis.window = {
  setTimeout: (fn, ms) => setTimeout(fn, ms),
  clearTimeout: (id) => clearTimeout(id),
};
const { createSurvivalHud } = await import('../../web/survival_hud.js');
const hud = createSurvivalHud();
hud.show();
const root = fakeDoc.getElementById('rsw-survival-hud');
const $ = (id) => fakeDoc.getElementById(id);
ok(root && root.classList.contains('sh-on'), 'survival HUD mounts');

// Arrival card: names Eli + Ruth's letter, taps hold the game, one tap reads.
let readTaps = 0, dismissTaps = 0, closeTaps = 0, replayTaps = 0;
hud.arrival({
  title: ARRIVAL_CARD.title, lines: ARRIVAL_CARD.lines,
  readLabel: ARRIVAL_CARD.readLabel, dismissLabel: ARRIVAL_CARD.dismissLabel,
  onRead: () => {
    readTaps++;
    hud.letter({
      title: RUTH_LETTER.title, lines: RUTH_LETTER.lines, call: null,
      closeLabel: 'Back to the road', onClose: () => { closeTaps++; },
    });
  },
  onDismiss: () => { dismissTaps++; },
});
ok($('sh-arrival').classList.contains('sh-on'), 'arrival card is shown');
ok(root.classList.contains('sh-card-on'), 'arrival card holds the game while open');
eq($('sh-arrival-title').textContent, ARRIVAL_CARD.title);
ok($('sh-arrival').textContent.includes('Eli Thadberry'), 'arrival card renders Eli Thadberry');
ok($('sh-arrival').textContent.includes('Ruth Bell’s letter'), 'arrival card renders Ruth\'s letter');
ok($('sh-arrival-read').textContent === ARRIVAL_CARD.readLabel, 'arrival read button label');
ok($('sh-arrival-read').classList.contains('sh-primary'), 'arrival read button is the primary target');
ok($('sh-arrival-dismiss').textContent === ARRIVAL_CARD.dismissLabel, 'arrival dismiss button label');
$('sh-arrival-read').click(); // ONE tap
eq(readTaps, 1, 'one tap on Read opens the letter');
ok($('sh-letter').classList.contains('sh-on'), 'letter sheet opens from one tap');
ok(!$('sh-arrival').classList.contains('sh-on'), 'arrival card closes when the letter opens');
eq($('sh-letter-title').textContent, RUTH_LETTER.title);
for (const line of RUTH_LETTER.lines) ok($('sh-letter-body').textContent.includes(line), 'letter line rendered: ' + line.slice(0, 18));
ok(root.classList.contains('sh-card-on'), 'letter sheet holds the game while open');
ok($('sh-letter-call').hidden === true, 'no radio replay block before the call');
$('sh-letter-close').click();
eq(closeTaps, 1, 'letter close returns to play');
ok(!$('sh-letter').classList.contains('sh-on') && !root.classList.contains('sh-card-on'), 'closing the letter releases the hold');

// Letter with the help replay block: replay closes the sheet and plays the call.
hud.letter({
  title: RUTH_LETTER.title, lines: RUTH_LETTER.lines,
  call: { title: HELP_CARD_TITLE, line: HELP_CALL_LINE, body: EARLY_LINES.help1 },
  closeLabel: 'Back to the road', replayLabel: 'Play call again', onReplay: () => { replayTaps++; },
});
ok($('sh-letter-call').hidden === false, 'replay block shows once the help call aired');
ok($('sh-letter-call').textContent.includes(HELP_CALL_LINE), 'replay block shows the broken help line');
$('sh-letter-replay').click();
eq(replayTaps, 1, 'letter replay button replays the call');
ok(!$('sh-letter').classList.contains('sh-on'), 'letter closes for the replay');

// Non-modal radio call card: line + one objective, replay, dismiss, auto-hide, no hold.
const radioEvents = [];
const showCall = (seconds, replay = false) => hud.radioCall({
  title: HELP_CARD_TITLE, line: HELP_CALL_LINE, body: EARLY_LINES.help1,
  objective: card.objective, seconds, replay, replayLabel: 'Play call again', dismissLabel: 'Got it',
  onReplay: () => { radioEvents.push('replay'); showCall(seconds, true); },
  onDismiss: () => { radioEvents.push('dismiss'); },
});
showCall(5);
ok($('sh-radio-card').classList.contains('sh-on'), 'radio call card is shown');
ok($('sh-radio-card').textContent.includes(HELP_CALL_LINE), 'radio card shows the broken help line');
ok($('sh-radio-card').textContent.includes('OBJECTIVE: ' + card.objective), 'radio card shows one objective line');
ok(!root.classList.contains('sh-card-on'), 'radio call card does not hold the game');
ok(!$('sh-arrival').classList.contains('sh-on') && !$('sh-letter').classList.contains('sh-on'), 'radio card is not modal');
$('sh-radio-replay').click();
eq(radioEvents, ['replay'], 'radio card replay button replays the call');
ok($('sh-radio-card').classList.contains('sh-on'), 'radio card stays up on replay');
ok($('sh-radio-label').textContent.includes('REPLAY'), 'replay is labelled');
$('sh-radio-dismiss').click();
eq(radioEvents, ['replay', 'dismiss'], 'radio card dismiss button works');
ok(!$('sh-radio-card').classList.contains('sh-on'), 'radio card hides on dismiss');
showCall(0.5);
ok($('sh-radio-card').classList.contains('sh-on'), 'radio card shows again for auto-hide check');
await new Promise((r) => setTimeout(r, 650));
ok(!$('sh-radio-card').classList.contains('sh-on'), 'radio card auto-dismisses');
hud.closeCards();
hud.destroy();

// ---------------------------------------------------------------------------
// 4. Wiring + layout checks in the real source files
// ---------------------------------------------------------------------------
const game = readFileSync(new URL('../../web/game.js', import.meta.url), 'utf8');
const hudSrc = readFileSync(new URL('../../web/survival_hud.js', import.meta.url), 'utf8');
const touchSrc = readFileSync(new URL('../../web/touch_hud.js', import.meta.url), 'utf8');

ok(game.includes('openArrivalCard()') && game.includes('hud.arrival({'), 'game opens the arrival card through the HUD');
ok(game.includes('readLabel: ARRIVAL_CARD.readLabel') && game.includes('markLetterRead(storyState)'), 'arrival read marks letterRead');
ok(game.includes('openLetterCard') && game.includes('lines: RUTH_LETTER.lines'), 'letter sheet gets the full Ruth letter');
ok(game.includes('if(r.event===\'help1\'||r.event===\'help2\')showRadioCallCard(r.event)'), 'help event shows the radio call card');
ok(game.includes("r.event!=='help1'&&r.event!=='help2')survival.hud.toast"), 'help event skips the toast so cards do not stack');
ok(game.includes('helpObjectiveHold = card.objective') && game.includes('else if (helpObjectiveHold) objText = helpObjectiveHold'), 'help objective line holds on the HUD');
ok(game.includes('if (state.mode === \'play\' && state.survival && survival && survival.hud && survival.hud.letter)') && game.includes('openLetterCard();'), 'Radio button opens the letter sheet in Survival');
ok(game.includes('onReplay: () => replayRadioCall()') && game.includes('function replayRadioCall()'), 'Radio replay is wired');
ok(game.includes('if (state.survival && storyCardOpen())') && game.includes('zeroInput();'), 'arrival/letter cards hold the simulation');
ok(game.includes("h.classList.contains('sh-card-on')") && game.includes('sh-intro-on\') || h.classList.contains(\'sh-card-on\')'), 'guided start waits while a card is open');
ok(hudSrc.includes('sh-card-on') && hudSrc.includes('isCardOpen'), 'HUD exposes the card hold');
ok(touchSrc.includes('rsw-radio') && touchSrc.includes('openStoryPanel') && touchSrc.includes('replay the last radio call'), 'Radio button keeps its 46px target and opens the story sheet');

// Target sizes: every new card button is at least 44px tall; Radio stays 46px.
const arrivalBtnBlock = hudSrc.match(/\.sh-arrival button, #rsw-survival-hud \.sh-letter button,[\s\S]*?min-height: (\d+)px/);
ok(arrivalBtnBlock && Number(arrivalBtnBlock[1]) >= 44, 'arrival/letter buttons are at least 44px tall');
const radioBtnBlock = hudSrc.match(/\.sh-radio-card button \{[^}]*min-height: (\d+)px/);
ok(radioBtnBlock && Number(radioBtnBlock[1]) >= 44, 'radio card buttons are at least 44px tall');
const radioCss = hudSrc.match(/#rsw-survival-hud \.sh-radio-card \{\n([\s\S]*?)\n\}/);
ok(radioCss, 'radio card CSS block exists');
const radioTop = Number((radioCss[1].match(/top: calc\((\d+)px/) || [])[1]);
ok(radioTop >= 140 && radioTop <= 160, 'radio card sits under the top HUD row (top ' + radioTop + 'px)');
ok(!/bottom:/.test(radioCss[1]), 'radio card has no bottom anchor, so it never reaches the stick/Go/Ollie/Use');
// 390x844 clearance: card bottom (top + max safe-area top + max height) stays
// above the stick (top 518), Ollie (714), Use (658) and Go (770); its right
// edge stays left of the right button rail.
const safeTopMax = 59, cardH = 240, W = 390, H = 844;
const cardBottom = radioTop + safeTopMax + cardH;
const stickTop = H - 222 - 104; // index.html hud-c stick: bottom 222, height 104
const useTop = H - 194 - 46;    // radio/crouch row bottom 194, height 46
ok(cardBottom <= stickTop, 'radio card clears the stick at 390x844 (' + cardBottom + ' <= ' + stickTop + ')');
ok(cardBottom < useTop, 'radio card clears Use / radio / pause buttons');
const cardRight = 8 + Math.min(W - 84, 306);
ok(cardRight <= W - 46 - 10, 'radio card clears the right-hand button rail');
ok(touchSrc.includes('width: 46px; height: 46px') && touchSrc.includes('#rsw-radio'), 'Radio keeps a 46x46 px target');

// Arrival and letter never reuse the old pause-panel letter as the first touch.
ok(game.includes('shouldShowArrival(storyState)') && !game.includes("lines: survival.guide.stepIndex() === 0\n        ? [...INTRO_LINES"), 'fresh start shows the arrival card, not the timed intro');

console.log(`story_slice1_test: ${n} checks passed`);
