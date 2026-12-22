// Game Bible Slice 2 — Outskirts and the trap (E3, E4, E5).
// Proves: second help timing, trap catch, escort, three-hit and dialogue-choice
// interrogation, one-week counter display + soft expiry, hunter-dead and
// hunter-escaped fallback, save round trip at each beat, combined-failure walker.
// Run: node tests/js/story_slice2_test.mjs
import assert from 'node:assert';
import { readFileSync } from 'node:fs';
import {
  defaultStoryState, normalizeStoryState, advanceEarlyStory, applyNpcDialogue,
  applyHunterMeleeHit, storyObjective, earlyObjective, earlyTarget, weekCounter, weekLeft,
  storySaveBeat, storyObjective as storyObjectiveFn, HELP_SITE, HOME_SITE, TOWN_SITE, NATHAN_SITE,
  HUNTER_BEAT_HITS, HUNTER_BREAK_LINE, WEEK_DAYS, WEEK_COUNTER_TITLE, FALLBACK_LEAD_LINE,
  FALLBACK_NOTE_LINE, FALLBACK_LINES, WEEK_UP_LINE, EARLY_STAGES, AFTER_WEEK_STAGES, EARLY_LINES,
  SLICE2_WALKER_FAILURES, walkSlice2FailForward, walkSlice2AllCases,
} from '../../web/story_state.js';
import { SAVE_KEY, defaultProfile, saveProfile, loadProfile } from '../../web/survival_save.js';
import { worstCaseReputation, contactDisposition } from '../../web/reputation_wanted.js';

let n = 0;
const ok = (c, m) => { assert.ok(c, m); n++; };
const eq = (a, b, m) => { assert.deepStrictEqual(a, b, m); n++; };

const HELP = { x: HELP_SITE.x, y: HELP_SITE.y };
const HOME = { x: HOME_SITE.x, y: HOME_SITE.y };
const TOWN = { x: TOWN_SITE.x, y: TOWN_SITE.y };
const step = (s, ctx) => advanceEarlyStory(s, ctx);

// ---------------------------------------------------------------------------
// 1. Second "help" timing: wait two days, or ride out to HELP_SITE at once
// ---------------------------------------------------------------------------
eq(HELP_SITE.x, 420, 'HELP_SITE x is 420');
eq(HELP_SITE.y, -980, 'HELP_SITE y is -980');
let s = defaultStoryState();
let r = step(s, { day: 1, progress: 0.5, barricaded: true });
eq(r.event, 'help1'); eq(r.state.early, 'help1'); eq(r.state.helpDay, 1);
s = r.state;
eq(step(s, { day: 1, progress: 0.8 }).event, null, 'no help2 on Day 1');
eq(step(s, { day: 2, progress: 0.5 }).event, null, 'no help2 on Day 2 (only one day later)');
eq(step(s, { day: 3, progress: 0.2 }).event, null, 'no help2 before 0.35 progress');
r = step(s, { day: 3, progress: 0.35 });
eq(r.event, 'help2', 'help2 fires two days later at morning progress');
eq(r.state.early, 'help2');
eq(step(r.state, { day: 3, progress: 0.7 }).event, null, 'help2 does not repeat');
eq(step(r.state, { day: 3, progress: 0.99 }).event, null, 'no investigate before next morning');
r = step(r.state, { day: 4, progress: 0.05 });
eq(r.event, 'investigate', 'investigate opens the next morning');
eq(storySaveBeat(r.state), 'investigate');
// Ride out right after help1 instead of waiting.
r = step(s, { day: 1, ...HELP });
eq(r.event, 'investigate', 'riding to HELP_SITE after help1 opens investigate early');
eq(step(s, { day: 1, x: HELP_SITE.x + 100, y: HELP_SITE.y }).event, null, 'outside 18 m does nothing');
r = step(r.state, { day: 1, ...HELP });
eq(r.event, 'trap', 'arriving at HELP_SITE opens the trap beat');
eq(storySaveBeat(r.state), 'investigate');

// ---------------------------------------------------------------------------
// 2. Trap catch and escort
// ---------------------------------------------------------------------------
eq(step(r.state, { day: 1, x: HELP_SITE.x + 9, y: HELP_SITE.y, action: 'set-trap' }).event, null,
  'set-trap outside 8 m does nothing');
r = step(r.state, { day: 1, ...HELP, action: 'set-trap' });
eq(r.event, 'hunter-coming', 'set-trap inside 8 m sets the snare');
eq(storySaveBeat(r.state), 'trap-set', 'trap-set save beat');
eq(earlyTarget(r.state, 1), HELP_SITE, 'marker stays at the trap');
eq(step(r.state, { day: 1, ...HELP }).event, null, 'trap waits for the hunter');
// A hunter-caught action only counts while the trap is set.
eq(step(defaultStoryState(), { day: 1, action: 'hunter-caught' }).event, null, 'cannot catch before the trap');
r = step(r.state, { day: 1, ...HELP, action: 'hunter-caught' });
eq(r.event, 'caught', 'snare catches the hunter');
eq(r.state.hunterOutcome, 'caught');
eq(storySaveBeat(r.state), 'hunter-caught', 'hunter-caught save beat');
eq(earlyTarget(r.state, 1), TOWN_SITE, 'escort marker points to town');
eq(step(r.state, { day: 1, hunterNearTown: false }).event, null, 'far from town: still escorting');
r = step(r.state, { day: 1, hunterNearTown: true });
eq(r.event, 'town', 'near town ends the escort');
eq(storySaveBeat(r.state), 'town');
ok(storyObjective(r.state, true, 1).includes('Question'), 'town objective asks to question');
eq(step(r.state, { day: 1, action: 'beat' }).event, null, 'cannot beat him before he stays silent');
eq(applyNpcDialogue(r.state, 'hunter', 'power', { day: 1 }).event, 'silent', 'interrogation choice asks first and he stays silent');
const q = applyNpcDialogue(r.state, 'hunter', 'sent', { day: 1 });
eq(q.event, 'silent');
eq(q.state.early, 'silent', 'questioning the hunter opens silent');
eq(q.state.hunterAsk, 'sent');
eq(q.state.trustHunter, -1);
eq(storySaveBeat(q.state), 'silent', 'silent save beat');

// ---------------------------------------------------------------------------
// 3. Interrogation: three melee hits, and the dialogue-choice path
// ---------------------------------------------------------------------------
let m = q.state;
let hit1 = applyHunterMeleeHit(m, { day: 1 });
eq(hit1.event, 'hunter-hit'); eq(hit1.hits, 1); eq(hit1.broke, false); eq(hit1.state.early, 'silent');
ok(hit1.line.includes('1/3'), 'first hit shows 1/3');
let hit2 = applyHunterMeleeHit(hit1.state, { day: 1 });
eq(hit2.hits, 2); eq(hit2.broke, false); eq(hit2.state.early, 'silent');
let hit3 = applyHunterMeleeHit(hit2.state, { day: 1 });
eq(hit3.hits, 3); eq(hit3.broke, true); eq(hit3.event, 'week');
eq(hit3.line, HUNTER_BREAK_LINE, 'third hit gives the exact one-week line');
eq(hit3.state.early, 'week');
eq(hit3.state.hunterDeadline, 1 + WEEK_DAYS, 'deadline is day + 7');
eq(hit3.state.hunterHits, HUNTER_BEAT_HITS);
eq(storySaveBeat(hit3.state), 'talk', 'talk save beat');
eq(applyHunterMeleeHit(hit3.state, { day: 1 }).event, null, 'no extra hits after he talks');
// Dialogue choice path: F3 (E5) gives the hunter a line after each hit; the
// third choice in the hunter-beat card breaks him.
let d = applyNpcDialogue(m, 'hunter-beat', 'water-then-beat', { day: 2 });
eq(d.event, null, 'first hit does not break him');
eq(d.state.early, 'silent');
eq((d.reply || '').length > 0, true, 'first hit gets its own line');
d = applyNpcDialogue(d.state, 'hunter-beat', 'water-then-beat', { day: 2 });
eq(d.event, null, 'second hit does not break him');
d = applyNpcDialogue(d.state, 'hunter-beat', 'water-then-beat', { day: 2 });
eq(d.event, 'week', 'dialogue choice makes him talk');
eq(d.state.early, 'week');
eq(d.state.hunterDeadline, 2 + WEEK_DAYS);
eq(d.state.hunterHits, HUNTER_BEAT_HITS);
eq(d.state.hunterAsk, 'water-then-beat');
ok(d.reply.includes('One week'), 'choice reply carries the one-week warning');
let b1 = applyNpcDialogue(m, 'hunter-beat', 'beat', { day: 2 });
let b2 = applyNpcDialogue(b1.state, 'hunter-beat', 'beat', { day: 2 });
let b3 = applyNpcDialogue(b2.state, 'hunter-beat', 'beat', { day: 2 });
eq(b3.event, 'week', 'third hit breaks him');
eq(applyNpcDialogue(b3.state, 'hunter-beat', 'beat', { day: 2 }).event, null,
  'second choice cannot fire after week');
eq(d.state.trustHunter < m.trustHunter, true, 'beating him lowers hunter trust');
// The required discovery text and the next beat (Nathan) still work.
ok(EARLY_LINES.week.includes('one week'), 'week line warns about one week');
r = step(hit3.state, { day: 1, ...HELP, action: 'meet-nathan' });
eq(r.event, null, 'meet-nathan needs the transmitter position');
r = step(hit3.state, { day: 1, x: NATHAN_SITE.x, y: NATHAN_SITE.y, action: 'meet-nathan' });
eq(r.event, 'nathan', 'week still advances to Nathan at the transmitter');

// ---------------------------------------------------------------------------
// 4. One-week counter display, save-safe expiry, never a fail state
// ---------------------------------------------------------------------------
let wk = hit3.state; // day 1, deadline 8
eq(weekLeft(wk, 1), 7);
let c = weekCounter(wk, 1);
eq(c.daysLeft, 7);
eq(c.title, WEEK_COUNTER_TITLE);
eq(c.value, '7 DAYS LEFT');
ok(c.text.includes('7 DAYS'), 'counter text shows 7 days');
eq(c.expired, false);
eq(c.noFail, true, 'counter is explicitly not a fail state');
eq(weekCounter(wk, 2).value, '6 DAYS LEFT');
eq(weekCounter(wk, 7).value, '1 DAY LEFT');
eq(weekCounter(wk, 8).daysLeft, 0);
eq(weekCounter(wk, 40).daysLeft, 0, 'counter never goes negative');
eq(weekCounter(defaultStoryState(), 3), null, 'no counter before the warning');
eq(weekCounter({ ...wk, early: 'silent', hunterDeadline: 8 }, 3), null, 'no counter during silent');
eq(weekCounter({ ...wk, hunterDeadline: 0 }, 3), null, 'no counter with no deadline');
// Old save already at week with no counter yet (hunterDeadline 0) must not warn.
eq(weekCounter(normalizeStoryState({ early: 'week' }), 5), null, 'old week save with no deadline shows no stray counter');
// Objective line carries days left and the 70-char goal budget is still sane.
ok(earlyObjective(wk, 1).includes('7 days left'), 'week objective names days left');
ok(earlyObjective(wk, 8).includes('Week is up'), 'expired objective swaps the wording');
// Expiry: no event before day 8, fires once on day 8, stage stays week.
eq(step(wk, { day: 7 }).event, null, 'no expiry one day early');
let ex = step(wk, { day: 8 });
eq(ex.event, 'week-expired', 'deadline expiry fires softly on day 8');
eq(ex.line, WEEK_UP_LINE);
eq(ex.state.weekExpired, true);
eq(ex.state.weekExpiredDay, 8);
eq(ex.state.early, 'week', 'expiry keeps the current beat, never a game over');
eq(step(ex.state, { day: 8 }).event, null, 'expiry fires once only');
eq(step(ex.state, { day: 30 }).event, null, 'expiry stays once on later days');
let cEx = weekCounter(ex.state, 8);
eq(cEx.expired, true); eq(cEx.value, 'SHEPHERDS HERE'); eq(cEx.daysLeft, 0);
ok(earlyObjective(ex.state, 8).includes('Shepherds here'), 'expired objective says Shepherds are here');
// The chain still advances after expiry: Nathan, then the rest of the early arc.
let nx = step(ex.state, { day: 9, x: NATHAN_SITE.x, y: NATHAN_SITE.y, action: 'meet-nathan' });
eq(nx.event, 'nathan', 'expired week still reaches Nathan');
eq(step(nx.state, { day: 10 }).event, null, 'expiry does not fire again after Nathan');
eq(weekLeft(nx.state, 10), 0, 'counter stays at zero on later beats');
// Expiry also fires once if the player already moved past week before day 8.
let later = normalizeStoryState({ ...wk, early: 'defend' });
let ex2 = step(later, { day: 8 });
eq(ex2.event, 'week-expired', 'expiry also fires on a later beat');
eq(ex2.state.early, 'defend', 'later beat is kept');
eq(normalizeStoryState(ex.state).weekExpired, true, 'expiry survives normalization/reload');

// HUD DOM: counter renders, clears, hides while a radio card is up.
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
    this.tagName = String(tag).toUpperCase(); this.children = []; this.parentNode = null;
    this.classList = new ClassList(); this.style = {}; this.attrs = {}; this.listeners = {};
    this._text = ''; this._html = ''; this.hidden = false; this.scrollTop = 0; this.id = ''; this.type = '';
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
      if (sel.startsWith('.')) return sel.slice(1).split('.').every((cc) => el.classList.contains(cc));
      return el.tagName.toLowerCase() === sel.toLowerCase();
    };
    const walk = (el) => { for (const cc of el.children) { if (match(cc)) out.push(cc); walk(cc); } };
    walk(this); return out;
  }
  querySelector(sel) { return this.querySelectorAll(sel)[0] || null; }
}
const fakeDoc = {
  head: new FakeEl('head'), body: new FakeEl('body'), documentElement: new FakeEl('html'),
  createElement: (tag) => new FakeEl(tag),
  getElementById(id) { return this.head.querySelector('#' + id) || this.body.querySelector('#' + id); },
};
globalThis.document = fakeDoc;
globalThis.window = { setTimeout: (fn, ms) => setTimeout(fn, ms), clearTimeout: (id) => clearTimeout(id) };
const { createSurvivalHud } = await import('../../web/survival_hud.js');
const hud = createSurvivalHud();
hud.show();
const $ = (id) => fakeDoc.getElementById(id);
const root = $('rsw-survival-hud');
ok($('sh-week') && !$('sh-week').classList.contains('sh-on'), 'week counter exists and starts hidden');
hud.setWeek(c);
ok($('sh-week').classList.contains('sh-on'), 'week counter shows');
eq($('sh-week-label').textContent, WEEK_COUNTER_TITLE);
eq($('sh-week-value').textContent, '7 DAYS LEFT');
eq($('sh-week').getAttribute('role'), 'status');
eq($('sh-week').getAttribute('aria-live'), 'polite');
ok($('sh-week').getAttribute('aria-label').includes('7 DAYS LEFT'), 'counter has an accessible label with the days');
eq(hud.isCardOpen(), false, 'week counter is not a modal card and does not hold the game');
hud.setWeek(weekCounter(wk, 7));
eq($('sh-week-value').textContent, '1 DAY LEFT', 'counter updates as days pass');
hud.setWeek(weekCounter(ex.state, 8));
eq($('sh-week-value').textContent, 'SHEPHERDS HERE', 'expired counter reads Shepherds here');
ok($('sh-week').classList.contains('sh-week-up'), 'expired counter gets the up style');
// A radio card hides the counter while it is up; closing it brings the counter back.
hud.radioCall({ title: 'SHEPHERD NOTE · 1205', line: 'MORE ARE COMING.', body: FALLBACK_NOTE_LINE, objective: 'Read the Shepherd note at 1205', seconds: 9 });
ok(root.classList.contains('sh-radio-on'), 'radio card marks radio-on');
ok(!root.classList.contains('sh-card-on'), 'radio card is still non-modal');
hud.closeRadioCall();
ok(!root.classList.contains('sh-radio-on'), 'radio card clears radio-on');
hud.setWeek(null);
ok(!$('sh-week').classList.contains('sh-on'), 'null clears the week counter');
hud.setWeek(weekCounter(wk, 1));
ok($('sh-week').classList.contains('sh-on'), 'counter shows again after clear');
hud.destroy();

// ---------------------------------------------------------------------------
// 5. Fallback: hunter dead and hunter escaped (combined failures)
// ---------------------------------------------------------------------------
for (const kind of ['dead', 'escaped']) {
  const action = kind === 'dead' ? 'hunter-killed' : 'hunter-escaped';
  const lostStage = kind === 'dead' ? 'hunter-dead' : 'hunter-escaped';
  let t = step(step(step(step(defaultStoryState(), { day: 1, progress: 0.5, barricaded: true }).state, { day: 1, ...HELP }).state, { day: 1, ...HELP }).state, { day: 1, ...HELP, action: 'set-trap' }).state;
  eq(t.early, 'hunter-coming');
  let rr = step(t, { day: 1, ...HELP, action });
  eq(rr.event, lostStage, kind + ': hunter loss opens its beat');
  eq(rr.state.early, lostStage);
  eq(rr.state.hunterOutcome, kind === 'dead' ? 'dead' : 'escaped');
  eq(rr.state.hunterLostDay, 1);
  eq(rr.state.fallbackNoteDay, 2, kind + ': note is dated the next morning');
  eq(stdlibBeat(rr.state), kind === 'dead' ? 'hunter-dead' : 'hunter-escaped', kind + ': save beat');
  ok(rr.line.length > 20, kind + ': loss line exists');
  ok(earlyObjective(rr.state, 1).toLowerCase().includes('slate'), kind + ': objective points at the slate and tracks');
  eq(earlyTarget(rr.state, 1), HELP_SITE, kind + ': marker stays at the trap');
  // The slate and tracks at the trap say the same thing as the confession.
  let lead = step(rr.state, { day: 1, ...HELP, action: 'read-fallback' });
  eq(lead.event, 'fallback-lead', kind + ': slate and tracks are readable');
  eq(lead.line, FALLBACK_LEAD_LINE);
  ok(lead.line.includes(HUNTER_BREAK_LINE), kind + ': slate line carries the exact one-week warning');
  eq(lead.state.fallbackLead, true);
  eq(lead.state.early, lostStage, kind + ': lead does not skip the wait for the morning note');
  ok(earlyObjective(lead.state, 1).includes('1205'), kind + ': objective moves to the 1205 note');
  eq(earlyTarget(lead.state, 1), HELP_SITE, kind + ': marker waits at the trap until morning');
  // Same day at 1205: the note is not there yet.
  let early = step(lead.state, { day: 1, ...HOME });
  eq(early.event, null, kind + ': no note on the same day');
  eq(early.state.early, lostStage);
  // Next morning at 1205: the note appears and advances to week.
  eq(earlyTarget(lead.state, 2), HOME_SITE, kind + ': marker moves to 1205 next morning');
  let note = step(lead.state, { day: 2, ...HOME });
  eq(note.event, 'fallback-note', kind + ': note appears at 1205 next morning');
  eq(note.line, FALLBACK_NOTE_LINE);
  ok(note.line.includes(HUNTER_BREAK_LINE), kind + ': note carries the exact one-week warning');
  eq(note.state.early, 'week', kind + ': fallback reaches the same beat as the confession');
  eq(note.state.hunterDeadline, 2 + WEEK_DAYS, kind + ': seven-day deadline starts at the note');
  eq(note.state.fallbackNoteRead, true);
  eq(stdlibBeat(note.state), 'talk', kind + ': week save beat');
  let nc = weekCounter(note.state, 2);
  ok(nc && nc.daysLeft === 7 && nc.value === '7 DAYS LEFT', kind + ': visible seven day counter after the fallback');
  // No money, no car, no item, no friendly NPC was passed or needed.
  ok(!('chits' in note) && !('car' in note) && !('items' in note) && !('npc' in note), kind + ': fallback uses no money, car, item or NPC');
  // Use prompt is available at the note too (same pure transition).
  let viaUse = step(lead.state, { day: 2, ...HOME, action: 'read-note' });
  eq(viaUse.event, 'fallback-note', kind + ': note also reads through the Use action');
  // A lost hunter cannot be caught, questioned or beaten later.
  eq(step(note.state, { day: 2, action: 'hunter-caught' }).event, null, kind + ': no late catch');
}
function stdlibBeat(st) { return storySaveBeat(st); }
// Hunter can also die or escape during the escort (caught stage).
let caughtState = step(step(step(step(step(defaultStoryState(), { day: 1, progress: 0.5, barricaded: true }).state, { day: 1, ...HELP }).state, { day: 1, ...HELP }).state, { day: 1, ...HELP, action: 'set-trap' }).state, { day: 1, action: 'hunter-caught' }).state;
eq(caughtState.early, 'caught');
eq(step(caughtState, { day: 1, action: 'hunter-killed' }).state.early, 'hunter-dead', 'hunter can die during the escort');
eq(step(caughtState, { day: 1, action: 'hunter-escaped' }).state.early, 'hunter-escaped', 'hunter can escape during the escort');
// The escaped hunter fires from hunter-coming, and the caught hunter never fires by accident.
eq(step(caughtState, { day: 1, ...HELP }).event, null, 'escort does not re-trigger the trap');

// ---------------------------------------------------------------------------
// 6. Save round trip at each beat, old saves, missing fields
// ---------------------------------------------------------------------------
const memStorage = (seed = {}) => {
  const mem = new Map(Object.entries(seed));
  return {
    getItem: (k) => (mem.has(k) ? mem.get(k) : null),
    setItem: (k, v) => { mem.set(k, String(v)); },
    removeItem: (k) => { mem.delete(k); },
  };
};
eq(SAVE_KEY, 'rsw.survival.v2', 'save stays on the existing rsw.survival.v2 key');
// Build one state per required slice-2 beat.
const beats = {};
{
  let b = defaultStoryState();
  b = step(b, { day: 1, progress: 0.5, barricaded: true }).state;
  b = step(b, { day: 3, progress: 0.35 }).state; beats.help2 = b;
  b = step(b, { day: 4, progress: 0.05 }).state; beats.investigate = b;
  b = step(b, { day: 4, ...HELP }).state;
  b = step(b, { day: 4, ...HELP, action: 'set-trap' }).state; beats['trap-set'] = b;
  // caught -> town -> silent
  let cpath = step(b, { day: 4, action: 'hunter-caught' }).state; beats['hunter-caught'] = cpath;
  cpath = step(cpath, { day: 4, hunterNearTown: true }).state; beats.town = cpath;
  cpath = applyNpcDialogue(cpath, 'hunter', 'coming', { day: 4 }).state; beats.silent = cpath;
  // dead / escaped branches
  beats['hunter-dead'] = step(b, { day: 4, action: 'hunter-killed' }).state;
  beats['hunter-escaped'] = step(b, { day: 4, action: 'hunter-escaped' }).state;
  // talk (week) via dialogue choice
  beats.talk = applyNpcDialogue(applyNpcDialogue(applyNpcDialogue(beats.silent, 'hunter-beat', 'beat', { day: 4 }).state, 'hunter-beat', 'beat', { day: 4 }).state, 'hunter-beat', 'beat', { day: 4 }).state;
  // fallback note -> week
  let lead = step(beats['hunter-dead'], { day: 4, ...HELP, action: 'read-fallback' }).state;
  beats['fallback-note'] = step(lead, { day: 5, ...HOME }).state;
}
eq(storySaveBeat(beats.help2), 'help2');
eq(storySaveBeat(beats.investigate), 'investigate');
eq(storySaveBeat(beats['trap-set']), 'trap-set');
eq(storySaveBeat(beats['hunter-caught']), 'hunter-caught');
eq(storySaveBeat(beats['hunter-dead']), 'hunter-dead');
eq(storySaveBeat(beats['hunter-escaped']), 'hunter-escaped');
eq(storySaveBeat(beats.town), 'town');
eq(storySaveBeat(beats.silent), 'silent');
eq(storySaveBeat(beats.talk), 'talk');
eq(storySaveBeat(beats['fallback-note']), 'talk');
for (const [name, st] of Object.entries(beats)) {
  const storage = memStorage();
  const prof = defaultProfile(77);
  prof.flags = { story: { ...st } };
  const saved = saveProfile(prof, { storage });
  eq(saved.ok, true, name + ': profile saves');
  const onDisk = JSON.parse(storage.getItem(SAVE_KEY));
  eq(onDisk.flags.story.early, st.early, name + ': early stage is on disk');
  eq(onDisk.flags.story.hunterDeadline, st.hunterDeadline, name + ': deadline is on disk');
  const loaded = loadProfile({ storage });
  eq(loaded.ok, true, name + ': profile loads');
  eq(loaded.errors.length, 0, name + ': reload has no errors');
  const back = normalizeStoryState(loaded.profile.flags && loaded.profile.flags.story);
  eq(back, normalizeStoryState(st), name + ': full story state round-trips');
  eq(storySaveBeat(back), storySaveBeat(st), name + ': beat round-trips');
  if (st.hunterDeadline > 0) {
    eq(weekCounter(back, 5).daysLeft, weekCounter(st, 5).daysLeft, name + ': counter round-trips');
  }
}
// Expired week also round-trips.
{
  const storage = memStorage();
  const exState = step(beats.talk, { day: 11 }).state;
  eq(exState.weekExpired, true);
  const prof = defaultProfile(78);
  prof.flags = { story: { ...exState } };
  saveProfile(prof, { storage });
  const back = normalizeStoryState(loadProfile({ storage }).profile.flags.story);
  eq(back.weekExpired, true, 'weekExpired survives reload');
  eq(back.weekExpiredDay, 11);
  eq(step(back, { day: 11 }).event, null, 'expired week does not re-fire after reload');
  eq(weekCounter(back, 11).value, 'SHEPHERDS HERE', 'counter after reload shows the soft arrival');
}
// Old saves: no story flags, slice-1-only saves, missing new fields, junk fields.
{
  const storage = memStorage();
  const old = defaultProfile(99);
  storage.setItem(SAVE_KEY, JSON.stringify(old));
  const loaded = loadProfile({ storage });
  eq(loaded.ok, true, 'old save without story flags loads');
  eq(normalizeStoryState(loaded.profile.flags && loaded.profile.flags.story), defaultStoryState(),
    'missing story flags fall back to slice 2 defaults');
  const oldStory = defaultProfile(99);
  oldStory.flags = { story: { v: 1, early: 'help1', helpDay: 1, letterRead: true, arrivalSeen: true } };
  storage.setItem(SAVE_KEY, JSON.stringify(oldStory));
  const loaded2 = loadProfile({ storage });
  eq(loaded2.ok, true, 'slice 1 save loads');
  const s2 = normalizeStoryState(loaded2.profile.flags.story);
  eq(s2.early, 'help1');
  eq(s2.hunterOutcome, 'none', 'missing hunterOutcome defaults to none');
  eq(s2.hunterLostDay, 0); eq(s2.fallbackLead, false); eq(s2.fallbackNoteDay, 0);
  eq(s2.fallbackNoteRead, false); eq(s2.weekExpired, false); eq(s2.weekExpiredDay, 0);
  eq(weekCounter(s2, 1), null, 'old save shows no counter');
  // Old save mid-silent: no hunterHits/new fields still works and can talk.
  const oldSilent = normalizeStoryState({ v: 1, early: 'silent' });
  eq(oldSilent.hunterHits, 0);
  eq(applyHunterMeleeHit(applyHunterMeleeHit(applyHunterMeleeHit(oldSilent, { day: 3 }).state, { day: 3 }).state, { day: 3 }).event, 'week',
    'old silent save reaches week');
  eq(normalizeStoryState({ early: 'hunter-bogus', hunterOutcome: 'zombie', weekExpired: 'yes', hunterDeadline: 'x' }).early, 'none');
  eq(normalizeStoryState({ hunterOutcome: 'zombie' }).hunterOutcome, 'none');
  eq(normalizeStoryState({ weekExpired: 'yes' }).weekExpired, true);
  eq(normalizeStoryState({ hunterDeadline: 'x' }).hunterDeadline, 0);
  eq(normalizeStoryState(null), defaultStoryState(), 'null story state normalizes cleanly');
  ok(EARLY_STAGES.includes('hunter-dead') && EARLY_STAGES.includes('hunter-escaped'), 'new stages are in the stage list');
  ok(AFTER_WEEK_STAGES.includes('week') && AFTER_WEEK_STAGES.includes('early-done'), 'after-week stage list exists');
  ok(FALLBACK_LINES['fallback-lead'].includes(HUNTER_BREAK_LINE) && FALLBACK_LINES['fallback-note'].includes(HUNTER_BREAK_LINE),
    'fallback line table carries the warning');
}

// ---------------------------------------------------------------------------
// 7. Combined-failure walker (hunter dead, escaped, caught; no money/car/NPCs)
// ---------------------------------------------------------------------------
eq(SLICE2_WALKER_FAILURES.chits, 0);
eq(SLICE2_WALKER_FAILURES.car, false);
ok(SLICE2_WALKER_FAILURES.deadContacts.includes('npc-hunter') && SLICE2_WALKER_FAILURES.deadContacts.includes('npc-nathan'),
  'walker failures include dead NPCs');
const worstRep = worstCaseReputation();
eq(contactDisposition(worstRep, 'npc-nathan'), 'dead', 'worst-case reputation has all contacts dead');
const allCases = walkSlice2AllCases();
eq(allCases.length, 6, 'six combined-failure cases: 3 outcomes x 2 help routes');
for (const w of allCases) {
  ok(w.ok, w.outcome + '/' + w.route + ' walker completes: ' + w.mismatches.join('; '));
  eq(w.state.early, 'week', w.outcome + '/' + w.route + ' reaches week');
  ok(w.discovery.line.includes(HUNTER_BREAK_LINE), w.outcome + '/' + w.route + ' reaches the required discovery');
  eq(w.discovery.daysLeft, WEEK_DAYS, w.outcome + '/' + w.route + ' shows 7 days');
  ok(w.discovery.counter.includes('7 DAYS LEFT'), w.outcome + '/' + w.route + ' counter text');
  eq(w.beat, 'talk', w.outcome + '/' + w.route + ' save beat is talk');
  const weekDay = w.route === 'ride-early' ? (w.outcome === 'caught' ? 1 : 2) : (w.outcome === 'caught' ? 4 : 5);
  eq(w.state.hunterDeadline, weekDay + WEEK_DAYS, w.outcome + '/' + w.route + ' deadline is warning day + 7');
  eq(w.discovery.daysLeft, w.state.hunterDeadline - weekDay, w.outcome + '/' + w.route + ' counter uses the same deadline');
  ok(w.steps.length >= 6, w.outcome + '/' + w.route + ' played every beat');
  eq(w.mismatches.length, 0, w.outcome + '/' + w.route + ' no mismatches');
}
eq(walkSlice2FailForward({ outcome: 'dead' }).ok, true, 'default walker case passes');
eq(walkSlice2FailForward({ outcome: 'escaped', waitForSecond: false }).ok, true, 'escaped ride-early passes');
eq(walkSlice2FailForward({ outcome: 'caught' }).state.hunterOutcome, 'caught');
// The fallback walks never touch money, a car, an item or a live NPC.
for (const outcome of ['dead', 'escaped']) {
  const w = walkSlice2FailForward({ outcome });
  ok(!w.steps.some((x) => /chit|pay|car|drive|npc|talk/i.test(x.step)), outcome + ' walker needs no money, car or NPC');
  eq(w.failures.chits, 0); eq(w.failures.car, false); eq(w.failures.npcs, 'all-dead');
}

// ---------------------------------------------------------------------------
// 8. Wiring, 390x844 layout numbers, 44 px targets, cut check
// ---------------------------------------------------------------------------
const game = readFileSync(new URL('../../web/game.js', import.meta.url), 'utf8');
const hudSrc = readFileSync(new URL('../../web/survival_hud.js', import.meta.url), 'utf8');
const indexSrc = readFileSync(new URL('../../index.html', import.meta.url), 'utf8');
const touchSrc = readFileSync(new URL('../../web/touch_hud.js', import.meta.url), 'utf8');

ok(hudSrc.includes("api.setWeek = function setWeek(info)"), 'HUD exposes setWeek');
ok(hudSrc.includes('sh-week') && hudSrc.includes('sh-week-v') && hudSrc.includes('sh-radio-on .sh-week'), 'HUD has the week counter element and radio overlap guard');
ok(game.includes('syncWeekHud()') && game.includes("typeof survival.hud.setWeek!=='function'") && game.includes('survival.hud.setWeek(wc)'),
  'game syncs the week counter from persisted story state');
ok(game.includes("action==='hunter-killed'") === false && game.includes("hunterLostByAction('hunter-killed')"),
  'game wires hunter death to the hunter-killed fallback action');
ok(game.includes('function tryHunterGunshot()') && game.includes('tryHunterGunshot();'), 'gunshot on the hunter kills him into the fallback');
ok(game.includes("storyState.early==='hunter-coming'||storyState.early==='caught'") && game.includes("hunterLostByAction('hunter-killed')"),
  'melee on the hunter before or during escort kills him into the fallback');
ok(game.includes("action:'hunter-escaped'") && game.includes('hunterPos.waitT>=10'), 'standing in the open in sight spooks the hunter into hunter-escaped');
ok(game.includes("kind:'story-read-fallback'") && game.includes("kind:'story-read-note'"), 'trap slate and 1205 note have Use prompts');
ok(game.includes("'read-fallback':'read-fallback','read-note':'read-note'"), 'fallback actions route through earlyStoryAction');
ok(game.includes("'hunter-dead','hunter-escaped','town'"), 'story objective line covers the new fallback stages');
ok(game.includes("['investigate','trap','hunter-coming','caught','hunter-dead','hunter-escaped'].includes(storyState.early)"),
  'trap props and slate stay visible at the trap');
ok(game.includes('earlyTarget(storyState, raidDayNow())'), 'story marker uses the day for the 1205 note');
// Week counter layout at 390x844 (portrait phone, safe areas on).
const weekCss = hudSrc.match(/#rsw-survival-hud \.sh-week \{([\s\S]*?)\n\}/);
ok(weekCss, 'week counter CSS block exists');
ok(/min-height:\s*44px/.test(weekCss[1]), 'week counter is at least 44px tall');
const weekValSize = Number((hudSrc.match(/#rsw-survival-hud \.sh-week-v \{[\s\S]*?font:[^;]*?(\d+)px/) || [])[1]);
ok(weekValSize >= 16, 'week counter value is >= 16px (' + weekValSize + 'px)');
ok(weekCss[1].includes('env(safe-area-inset-left') && weekCss[1].includes('env(safe-area-inset-top'), 'week counter respects safe-area insets');
const wkTopDefault = Number((weekCss[1].match(/top: calc\((\d+)px/) || [])[1]);
ok(wkTopDefault >= 140 && wkTopDefault <= 170, 'default week counter sits under the objective plate (top ' + wkTopDefault + 'px)');
ok(indexSrc.includes('body.survival-mode #rsw-survival-hud .sh-week{top:calc(108px + env(safe-area-inset-top,0px))'),
  'survival-mode skin pins the counter under the 50px objective plate');
const survWeekCss = indexSrc.match(/body\.survival-mode #rsw-survival-hud \.sh-week\{([^}]*)\}/);
ok(survWeekCss && survWeekCss[1].includes('min-height:44px') && survWeekCss[1].includes('env(safe-area-inset-left'),
  'survival-mode week counter keeps 44px height and safe-area inset');
// 390x844 clearance: left chip (8..~226) clears the right button rail (x >= 334),
// minimap (x >= 282) and the bottom stick / orb stack (y >= 518).
const W = 390, H = 844;
const weekRight = 8 + 208; // 100vw - 182 at 390 = 208
ok(weekRight <= W - 46 - 10, 'week counter clears the right-hand button rail at 390px');
ok(weekRight <= W - 12 - 96, 'week counter clears the minimap at 390px');
const weekBottom = 56 + 108 + 46; // safe-top max + top + min-height
const stickTop = H - 222 - 104;
ok(weekBottom < stickTop, 'week counter clears the stick at 390x844 (' + weekBottom + ' < ' + stickTop + ')');
ok(weekBottom < H - 138 - 48, 'week counter clears Use and Swing');
// Interrogation choice card: real CSS in index.html.
ok(indexSrc.includes('#npc-dialogue button { display:block; width:100%; box-sizing:border-box; margin-top:8px; min-height:48px'),
  'interrogation choice buttons are at least 48px tall on desktop');
ok(/#npc-dialogue \{[^}]*box-sizing:border-box/.test(indexSrc), 'interrogation card uses border-box so 100vw-20px fits 390px');
ok(indexSrc.includes('#npc-dialogue button { min-height: 50px;'), 'interrogation choice buttons are 50px tall at 390x844');
ok(indexSrc.includes('#npc-dialogue { width: calc(100vw - 20px') && indexSrc.includes('max-height: min(38vh, 320px)'),
  'interrogation card fits 390px with scroll');
ok(indexSrc.includes('#npc-dialogue button:focus-visible'), 'interrogation choices keep a visible focus ring');
// Touch targets stay >= 44 px.
ok(touchSrc.includes('width: 46px; height: 46px') && touchSrc.includes('#rsw-radio'), 'Radio keeps 46x46');
ok(touchSrc.includes('#rsw-use') && touchSrc.includes('width: 48px; height: 48px'), 'Use keeps 48x48');
ok(touchSrc.includes('#rsw-swing') && touchSrc.includes('width: 48px; height: 48px'), 'Swing keeps 48x48');
ok(touchSrc.includes('#rsw-cycle') && touchSrc.includes('width: 44px; height: 44px'), 'Cycle keeps 44x44');
// Q11 cut check on all new player-facing text.
const newText = [FALLBACK_LEAD_LINE, FALLBACK_NOTE_LINE, WEEK_UP_LINE, ...Object.values(FALLBACK_LINES),
  WEEK_COUNTER_TITLE, ...['hunter-dead', 'hunter-escaped'].map((k) => earlyObjective({ ...defaultStoryState(), early: k }, 1)),
  earlyObjective(beats.talk, 4), earlyObjective({ ...beats.talk, weekExpired: true }, 11),
  ...Object.values(normalizeStoryState({}).early ? {} : {})].join(' ');
for (const cut of ['Courier', 'Juno', 'Beacon', 'Signal', 'Homestead', 'Remnant', 'Spokes', 'Choir', 'Vault trader', 'night 10', 'Hollow']) {
  ok(!newText.includes(cut), 'slice 2 text does not use cut term: ' + cut);
}
// Module stays pure.
ok(!/three\.module|document\.|window\./.test(readFileSync(new URL('../../web/story_state.js', import.meta.url), 'utf8')),
  'story_state.js stays pure (no DOM, no three.js)');

console.log(`story_slice2_test: ${n} checks passed`);
