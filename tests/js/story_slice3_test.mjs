// Game Bible Slice 3 — Town, Hallows, power and 1205 (E6, E7, E8).
// Proves: named council roles (May Doss pantry, Curtis Hale patrols, Leon Ward
// pumps), Hallow watcher sighting in town (fires once, no chase, no damage),
// optional Della / letter / council fallbacks, town power as a saved world
// change, Shepherd sabotage note (no Sam, no Ruth death), 1205 home on its own
// grid with no council permission or money, save at every new beat, old saves
// default cleanly, phone-first layout numbers, combined-failure walker.
// Run: node tests/js/story_slice3_test.mjs
import assert from 'node:assert';
import { readFileSync } from 'node:fs';
import {
  defaultStoryState, normalizeStoryState, advanceEarlyStory, applyNpcDialogue, earlyObjective,
  earlyTarget, storySaveBeat, storyEventBeat, weekCounter, NPC_DIALOGUES, NATHAN_CHOICES,
  EARLY_LINES, HELP_SITE, TOWN_SITE, NATHAN_SITE, DELLA_SITE, GENERATOR_SITE, HOME_SITE,
  WATCHER_SITE, WATCHER_RADIUS, WATCHER_CARD, HALLOW_SIGHTING_LINE, COUNCIL_ROLES, COUNCIL_LINE,
  COUNCIL_NOTICE_TITLE, COUNCIL_NOTICE_LINE, SABOTAGE_NOTE_TITLE, SABOTAGE_NOTE_LINE, TRANSMITTER_NOTE_LINE,
  CHALKBOARD_JOB_LINE, SLICE3_WALKER_FAILURES, walkSlice3FailForward, walkSlice3AllCases,
  HUNTER_BREAK_LINE, WEEK_DAYS, EARLY_STAGES,
} from '../../web/story_state.js';
import { SAVE_KEY, defaultProfile, saveProfile, loadProfile } from '../../web/survival_save.js';
import { worstCaseReputation, contactDisposition, FALLBACK_ROUTES, questRoute } from '../../web/reputation_wanted.js';
import { advanceMidLateStory, normalizeMidLateState, GLIMPSE_SITE } from '../../web/mid_late_arcs.js';

let n = 0;
const ok = (c, m) => { assert.ok(c, m); n++; };
const eq = (a, b, m) => { assert.deepStrictEqual(a, b, m); n++; };

const TOWN = { x: TOWN_SITE.x, y: TOWN_SITE.y };
const NATHAN = { x: NATHAN_SITE.x, y: NATHAN_SITE.y };
const DELLA = { x: DELLA_SITE.x, y: DELLA_SITE.y };
const GEN = { x: GENERATOR_SITE.x, y: GENERATOR_SITE.y };
const HOME = { x: HOME_SITE.x, y: HOME_SITE.y };
const step = (s, ctx) => advanceEarlyStory(s, ctx);

// A state at the start of slice 3: week, the same beat slice 2 hands over.
function weekState(extra = {}) {
  return normalizeStoryState({
    ...defaultStoryState(), early: 'week', hunterDeadline: 2 + WEEK_DAYS,
    hunterOutcome: 'dead', fallbackLead: true, fallbackNoteRead: true, ...extra,
  });
}

// ---------------------------------------------------------------------------
// 1. Named council roles and their lines
// ---------------------------------------------------------------------------
eq(COUNCIL_ROLES.length, 3, 'three named council seats');
const byName = Object.fromEntries(COUNCIL_ROLES.map((r) => [r.name, r]));
ok(byName['May Doss'] && byName['Curtis Hale'] && byName['Leon Ward'], 'May Doss, Curtis Hale, Leon Ward');
eq(byName['May Doss'].job, 'pantry', 'May Doss runs the pantry');
eq(byName['Curtis Hale'].job, 'patrols', 'Curtis Hale runs the patrols');
eq(byName['Leon Ward'].job, 'pumps', 'Leon Ward runs the pumps');
ok(COUNCIL_LINE.includes('May Doss runs the pantry'), 'May line names her job');
ok(COUNCIL_LINE.includes('Curtis Hale runs the patrols'), 'Curtis line names his job');
ok(COUNCIL_LINE.includes('Leon Ward runs the pumps'), 'Leon line names his job');
for (const r of COUNCIL_ROLES) {
  ok(r.line.includes(r.name), r.name + ' line includes the name');
  ok(r.line.includes('runs the'), r.name + ' line says what job they run');
}
const councilDlg = NPC_DIALOGUES.council;
ok(councilDlg.name.includes('May Doss') && councilDlg.name.includes('Curtis Hale') && councilDlg.name.includes('Leon Ward'),
  'council talk card names all three');
ok(councilDlg.prompt.includes('May Doss runs the pantry'), 'council talk prompt has May line');
ok(councilDlg.prompt.includes('Curtis Hale runs the patrols'), 'council talk prompt has Curtis line');
ok(councilDlg.prompt.includes('Leon Ward runs the pumps'), 'council talk prompt has Leon line');
ok(EARLY_LINES.council.includes('council thanks Eli first'), 'council thanks Eli first line');
ok(EARLY_LINES.council.includes('May Doss (pantry)') && EARLY_LINES.council.includes('Curtis Hale (patrols)')
  && EARLY_LINES.council.includes('Leon Ward (pumps)'), 'council beat names all three and their jobs');
ok(EARLY_LINES.defend.includes('May Doss') && EARLY_LINES.defend.includes('Curtis Hale')
  && EARLY_LINES.defend.includes('Leon Ward'), 'defend beat says the council fights beside Eli');
eq(councilDlg.choices.length, 3, 'council choices kept');
for (const c of councilDlg.choices) {
  const q = applyNpcDialogue({ ...defaultStoryState(), early: 'council' }, 'council', c.id, { day: 5, ...TOWN });
  eq(q.state.early, 'power-out', 'council choice ' + c.id + ' keeps the lead');
  eq(q.state.sabotageNoteRead, true, 'council choice ' + c.id + ' surfaces the sabotage note');
}

// ---------------------------------------------------------------------------
// 2. Hallow watcher: appears, watches, leaves. Fires once. No chase, no damage.
// ---------------------------------------------------------------------------
eq(WATCHER_SITE, { x: TOWN_SITE.x - 40, y: TOWN_SITE.y + 45 }, 'watcher stands behind the town');
ok(Math.hypot(WATCHER_SITE.x - TOWN_SITE.x, WATCHER_SITE.y - TOWN_SITE.y) >= 50,
  'watcher stands at a safe distance from town centre');
ok(WATCHER_RADIUS >= 60 && WATCHER_RADIUS <= 120, 'sighting radius covers the town block, not the whole map');
ok(WATCHER_CARD.body.includes('does not chase') && WATCHER_CARD.body.includes('far off'),
  'sighting card says it watches from a safe distance and does not chase');
ok(WATCHER_CARD.body.includes('walking away'), 'sighting card says it leaves');
ok(HALLOW_SIGHTING_LINE.includes('does not chase') && HALLOW_SIGHTING_LINE.includes('leaves'),
  'sighting line says no chase and it leaves');
ok(WATCHER_CARD.objective.length <= 70, 'sighting objective line <= 70 chars');
let w = weekState();
// Far outside town: no sighting.
eq(step(w, { day: 2, x: HOME_SITE.x, y: HOME_SITE.y }).event, null, 'no watcher at 1205 (far from town)');
let wr = step(w, { day: 2, ...TOWN });
eq(wr.event, 'hallow-watcher', 'watcher fires in town after the week beat');
eq(wr.state.early, 'week', 'sighting does not advance or skip the beat');
eq(wr.state.hallowWatcherSeen, true, 'sighting is saved');
eq(wr.line, HALLOW_SIGHTING_LINE, 'sighting line');
eq(storyEventBeat(wr.event), 'hallow-sighting', 'sighting save beat label');
// Fires once on the next ticks and on later stages.
w = wr.state;
eq(step(w, { day: 2, ...TOWN }).event, null, 'watcher does not fire twice in town');
eq(step(w, { day: 2, ...NATHAN }).event, null, 'watcher does not fire again at the transmitter');
// Reload keeps the sighting: no re-fire.
let back = normalizeStoryState(JSON.parse(JSON.stringify(w)));
eq(back.hallowWatcherSeen, true, 'sighting survives reload');
eq(step(back, { day: 2, ...TOWN }).event, null, 'reloaded sighting does not fire again');
// An explicit Use action is never pre-empted by the watcher.
let freshWeek = weekState();
let pre = step(freshWeek, { day: 2, ...NATHAN, action: 'meet-nathan' });
eq(pre.event, 'nathan', 'explicit meet-nathan is not pre-empted by the watcher');
eq(pre.state.hallowWatcherSeen, false, 'watcher still pending when pre-empted');
// After meeting Nathan (at the transmitter pad) the sighting fires once in town.
let afterN = step(pre.state, { day: 2, ...NATHAN });
eq(afterN.event, 'hallow-watcher', 'watcher fires while in town at the transmitter beat');
eq(afterN.state.hallowWatcherSeen, true);
// Old saves have no flag: clean default false, then fires once.
eq(normalizeStoryState({ early: 'week' }).hallowWatcherSeen, false, 'old save watcher defaults to false');
// Sighting card has a word label for the only action (no colour-only meaning).
ok(WATCHER_CARD.title.length > 0 && WATCHER_CARD.line.length > 0, 'sighting card has title and line');

// ---------------------------------------------------------------------------
// 3. Nathan: all three replies keep the lead; Eli holds Ruth's death back.
// No beat in this slice tells Nathan Ruth is dead.
// ---------------------------------------------------------------------------
for (const c of NATHAN_CHOICES) {
  ok(c.reply.length > 20, c.id + ' reply exists');
  ok(!/ruth is (dead|gone)|ruth died|she is dead|she's dead|died|death|dead/i.test(c.reply),
    c.id + ' reply does not tell Nathan Ruth is dead');
  ok(c.objective.toLowerCase().includes('town'), c.id + ' reply keeps the town lead');
}
const nathanDlg = NPC_DIALOGUES.nathan;
ok(!/ruth is (dead|gone)|ruth died|she is dead|she's dead|\bdied\b|\bdead\b/i.test(nathanDlg.prompt),
  'Nathan prompt does not say Ruth is dead');
for (const c of nathanDlg.choices) {
  ok(!/ruth is (dead|gone)|ruth died|she is dead|she's dead|\bdied\b|\bdead\b/i.test(c.label + ' ' + c.reply),
    'Nathan choice ' + c.id + ' does not tell him Ruth is dead');
}
// After meeting Nathan the beat still says he does not know.
ok(EARLY_LINES.nathan.includes('does not know Ruth is gone'), 'Nathan still does not know after the letter');
ok(EARLY_LINES.nathan.includes('Della') && EARLY_LINES.nathan.includes('Last Stop'), 'Nathan beat points at Della (optional)');
// The transmitter fallback keeps the lead with no letter and no living Nathan.
let tx = step(freshWeek, { day: 2, ...NATHAN, action: 'read-transmitter' });
eq(tx.event, 'nathan', 'transmitter notes open the Nathan beat with no letter');
eq(tx.state.letterHanded, false, 'transmitter notes do not hand the letter over');
eq(tx.state.nathanReaction, 'transmitter');
ok(tx.line.includes('tower still stands'), 'transmitter note line keeps the lead');
ok(!/ruth is (dead|gone)|\bdied\b|\bdead\b/i.test(tx.line), 'transmitter note does not reveal Ruth death');
eq(tx.state.early, 'nathan');
eq(earlyTarget(tx.state, 2), DELLA_SITE, 'after the notes the marker still points at the Last Stop street');

// ---------------------------------------------------------------------------
// 4. Optional Della / letter / council: streets and jobs work without them
// ---------------------------------------------------------------------------
// Fight with no Della and no job: town square after the transmitter beat.
let f = step(weekState(), { day: 2, ...TOWN });
eq(f.event, 'hallow-watcher');
f = step(f.state, { day: 2, ...NATHAN, action: 'read-transmitter' }).state;
eq(f.early, 'nathan');
let fight = step(f, { day: 2, ...TOWN });
eq(fight.event, 'defend', 'street fight starts at the town square without Della or a job');
eq(fight.state.dellaJob, 'none', 'fight needs no Della job');
eq(fight.line, EARLY_LINES.defend);
ok(fight.line.includes('council') || fight.line.includes('Leon Ward'), 'fight beat names the council fighting beside Eli');
// The fight also starts from the Della job paths (accepted, declined, asked-pay).
for (const job of ['accepted', 'declined', 'asked-pay']) {
  let d = step(weekState(), { day: 2, ...NATHAN, action: 'meet-nathan' }).state;
  const q = applyNpcDialogue(d, 'della', job, { day: 2, ...DELLA });
  eq(q.state.early, 'della', 'Della choice ' + job + ' opens her beat');
  eq(q.state.dellaJob, job);
  const dd = step(q.state, { day: 2 });
  eq(dd.event, 'defend', 'street fight follows Della choice ' + job);
}
// Chalkboard job works with Della dead, hostile or never met: no dialogue needed.
for (const path of ['week', 'nathan']) {
  let st = weekState();
  if (path === 'nathan') st = step(st, { day: 2, ...NATHAN, action: 'read-transmitter' }).state;
  const board = step(st, { day: 2, ...DELLA, action: 'read-chalkboard' });
  eq(board.event, 'della', path + ': chalkboard job opens the Last Stop beat without Della');
  eq(board.state.dellaJob, 'board', path + ': chalkboard job recorded');
  eq(board.line, CHALKBOARD_JOB_LINE, path + ': chalkboard line');
  eq(board.state.letterHanded, path === 'nathan' ? false : false, path + ': no letter hand-over needed');
  const def = step(board.state, { day: 2 });
  eq(def.event, 'defend', path + ': street fight follows the chalkboard job');
}
// Della is not required for the chain: skipping her reaches the fight.
// Walking into town first shows the watcher once, then the street fight opens.
let skippedDella = step(step(weekState(), { day: 2, ...NATHAN, action: 'read-transmitter' }).state, { day: 2, ...TOWN });
eq(skippedDella.event, 'hallow-watcher', 'watcher fires first in town');
skippedDella = step(skippedDella.state, { day: 2, ...TOWN });
eq(skippedDella.event, 'defend', 'Della can be skipped completely');
// Council is optional: board notice when the council is gone.
let c = step(skippedDella.state, { day: 2, action: 'defended' }).state;
eq(c.early, 'council');
let notice = step(c, { day: 2, ...TOWN, action: 'read-council-notice' });
eq(notice.event, 'power-out', 'council notice on the Town Hall board opens power-out');
eq(notice.state.councilPledge, 'notice');
eq(notice.line, COUNCIL_NOTICE_LINE);
ok(notice.line.includes('council itself is gone; the notice stays'), 'notice stays if the council is gone');
// Council can also be skipped entirely at the generator cut wires (passive).
let skipCouncil = step(c, { day: 2, ...GEN });
eq(skipCouncil.event, 'power-out', 'cut wires at the generator open power-out without the council');
eq(skipCouncil.state.councilPledge, 'notice');
// Council talk (alive) still works and surfaces the note.
let talk = step(c, { day: 2, ...TOWN, action: 'talk-council' });
eq(talk.event, 'power-out', 'talk-council opens power-out');
eq(talk.state.sabotageNoteRead, true, 'talk-council surfaces the Shepherd note');
// 1205 home beat fires on the 1205 lot with no council flag and no money.
let p = step(step(skipCouncil.state, { day: 2, action: 'repair-power', ...GEN }).state, { day: 2 }).state;
eq(p.early, 'home');
eq(earlyTarget(p, 2), HOME_SITE, 'home marker points at 1205');
eq(step(p, { day: 2, ...HOME, action: 'make-home' }).state.early, 'early-done', 'home beat fires on the 1205 lot');
eq(step(p, { day: 2, x: HOME_SITE.x + 30, y: HOME_SITE.y, action: 'make-home' }).event, null, 'home beat needs the 1205 lot');
// 1205 is inside its own base site and the claim has no money or council gate.
const baseSites = JSON.parse(readFileSync(new URL('../../data/game/base_sites.json', import.meta.url), 'utf8')).sites;
const lot1205 = baseSites.find((s) => s.id === 'turner-1205-white-house');
ok(lot1205, '1205 base site exists');
const inPoly = (px, py, poly) => { let inside = false; for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) { const xi = poly[i][0], yi = poly[i][1], xj = poly[j][0], yj = poly[j][1]; if (((yi > py) !== (yj > py)) && (px < (xj - xi) * (py - yi) / (yj - yi) + xi)) inside = !inside; } return inside; };
ok(inPoly(HOME_SITE.x, HOME_SITE.y, lot1205.polygon_m), 'HOME_SITE sits inside the 1205 lot');
const baseSrc = readFileSync(new URL('../../web/base.js', import.meta.url), 'utf8').replace(/\r\n/g, '\n');
const claimBlock = baseSrc.slice(baseSrc.indexOf('function claimSite(claim = {})'), baseSrc.indexOf('// ---- placement'));
ok(claimBlock.length > 100, 'claimSite block found in base.js');
ok(!/chits|council|storyState|cost\b/.test(claimBlock), '1205 claim needs no chits, no cost and no council permission');

// ---------------------------------------------------------------------------
// 5. Town power: visible world change + sabotage note + saved
// ---------------------------------------------------------------------------
const po = step(c, { day: 2, ...TOWN, action: 'read-council-notice' }).state;
eq(po.early, 'power-out');
ok(EARLY_LINES['power-out'].includes('Shepherd sabotage'), 'power-out line names Shepherd sabotage');
ok(EARLY_LINES['power-out'].includes('cut wires'), 'power-out line says cut wires at the generator');
ok(SABOTAGE_NOTE_LINE.includes('Shepherd') && SABOTAGE_NOTE_LINE.includes('cut the wires'),
  'Shepherd sabotage note says the Shepherds cut the wires');
ok(SABOTAGE_NOTE_TITLE.includes('SHEPHERD'), 'sabotage note title names the Shepherds');
ok(!/\bsam\b/i.test(SABOTAGE_NOTE_TITLE + ' ' + SABOTAGE_NOTE_LINE), 'sabotage note never names Sam');
ok(!/ruth|dead|died|death|gone/i.test(SABOTAGE_NOTE_TITLE + ' ' + SABOTAGE_NOTE_LINE),
  'sabotage note never mentions Ruth or death');
eq(po.sabotageNoteRead, true, 'note read on the power-out beat');
let note = step(po, { day: 2, ...GEN, action: 'read-sabotage-note' });
eq(note.event, 'sabotage-note', 'note can be read again at the generator');
eq(note.line, SABOTAGE_NOTE_LINE);
eq(storyEventBeat(note.event), 'sabotage-note');
eq(note.state.sabotageNoteRead, true);
// Repair needs no parts, no money and no living contact: just the generator.
eq(step(po, { day: 2, x: GENERATOR_SITE.x + 12, y: GENERATOR_SITE.y, action: 'repair-power' }).event, null,
  'repair needs the generator (8 m Use radius)');
let pw = step(po, { day: 2, ...GEN, action: 'repair-power' });
eq(pw.event, 'power', 'repair at the generator restores power');
eq(pw.state.powerRestored, true, 'powerRestored is saved');
ok(pw.line.includes('lights come on and stay on'), 'power line says the street lights come on and stay on');
eq(pw.state.sabotageNoteRead, true);
// Lights stay on through home and after early-done / reload.
let hm = step(pw.state, { day: 2 }).state;
eq(hm.early, 'home');
eq(hm.powerRestored, true, 'power stays on at home');
let done = step(hm, { day: 2, ...HOME, action: 'make-home' });
eq(done.state.early, 'early-done');
eq(done.state.powerRestored, true, 'power stays on after 1205 is home');
eq(normalizeStoryState(JSON.parse(JSON.stringify(done.state))).powerRestored, true, 'power stays on after reload');

// ---------------------------------------------------------------------------
// 6. Save at every new beat + clean defaults from old saves
// ---------------------------------------------------------------------------
const memStorage = (seed = {}) => {
  const m = new Map(Object.entries(seed));
  return { getItem: (k) => (m.has(k) ? m.get(k) : null), setItem: (k, v) => { m.set(k, String(v)); }, removeItem: (k) => { m.delete(k); } };
};
eq(SAVE_KEY, 'rsw.survival.v2', 'save key name unchanged');
const beats = {};
{
  let b = weekState();
  const sighting = step(b, { day: 2, ...TOWN });
  beats['hallow-sighting'] = sighting.state;
  b = sighting.state;
  beats.nathan = step(b, { day: 2, ...NATHAN, action: 'read-transmitter' }).state;
  beats.della = step(b, { day: 2, ...DELLA, action: 'read-chalkboard' }).state;
  beats.defend = step(beats.nathan, { day: 2, ...TOWN }).state;
  beats.council = step(beats.defend, { day: 2, action: 'defended' }).state;
  beats['power-out'] = step(beats.council, { day: 2, ...TOWN, action: 'read-council-notice' }).state;
  beats['sabotage-note'] = step(beats['power-out'], { day: 2, ...GEN, action: 'read-sabotage-note' }).state;
  beats['town-power'] = step(beats['power-out'], { day: 2, ...GEN, action: 'repair-power' }).state;
  beats['home-1205'] = step(beats['town-power'], { day: 2 }).state;
  beats['home-claimed'] = step(beats['home-1205'], { day: 2, ...HOME, action: 'make-home' }).state;
}
eq(storySaveBeat(beats['hallow-sighting']), 'talk', 'sighting keeps the week save beat');
eq(storySaveBeat(beats.nathan), 'transmitter');
eq(storySaveBeat(beats.della), 'last-stop');
eq(storySaveBeat(beats.defend), 'street-fight');
eq(storySaveBeat(beats.council), 'council-thanks');
eq(storySaveBeat(beats['power-out']), 'power-out');
eq(storySaveBeat(beats['town-power']), 'town-power');
eq(storySaveBeat(beats['home-1205']), 'home-1205');
eq(storySaveBeat(beats['home-claimed']), 'home-claimed');
for (const [name, st] of Object.entries(beats)) {
  const storage = memStorage();
  const prof = defaultProfile(31);
  prof.flags = { story: { ...st } };
  const saved = saveProfile(prof, { storage });
  eq(saved.ok, true, name + ': profile saves');
  const onDisk = JSON.parse(storage.getItem(SAVE_KEY));
  eq(onDisk.flags.story.early, st.early, name + ': stage on disk');
  const loaded = loadProfile({ storage });
  eq(loaded.ok, true, name + ': profile loads');
  eq(loaded.errors.length, 0, name + ': reload has no errors');
  const rt = normalizeStoryState(loaded.profile.flags.story);
  eq(rt, normalizeStoryState(st), name + ': full story state round-trips');
  eq(rt.powerRestored, normalizeStoryState(st).powerRestored, name + ': power flag round-trips');
  eq(rt.hallowWatcherSeen, normalizeStoryState(st).hallowWatcherSeen, name + ': watcher flag round-trips');
  eq(rt.letterHanded, normalizeStoryState(st).letterHanded, name + ': letter flag round-trips');
}
// Old saves: missing slice 3 fields default cleanly (derived from the beat).
const old = (raw) => normalizeStoryState(raw);
eq(old({ v: 1, early: 'week' }).powerRestored, false, 'old week save: power off');
eq(old({ v: 1, early: 'power-out' }).powerRestored, false, 'old power-out save: power off');
eq(old({ v: 1, early: 'power' }).powerRestored, true, 'old power save: power on');
eq(old({ v: 1, early: 'home' }).powerRestored, true, 'old home save: power on');
eq(old({ v: 1, early: 'early-done' }).powerRestored, true, 'old early-done save: power on');
eq(old({ v: 1, early: 'week' }).letterHanded, false, 'old week save: letter not handed');
eq(old({ v: 1, early: 'nathan' }).letterHanded, true, 'old nathan save: letter handed');
eq(old({ v: 1, early: 'defend' }).letterHanded, true, 'old defend save: letter handed');
eq(old({ v: 1, early: 'early-done' }).hallowWatcherSeen, false, 'old save: watcher false');
eq(old({ v: 1, early: 'power-out' }).sabotageNoteRead, false, 'old save: note false');
eq(old({ early: 'bogus', powerRestored: 0, letterHanded: 0, hallowWatcherSeen: 1 }).powerRestored, false,
  'falsy powerRestored falls back to the stage default (off)');
eq(old({ early: 'bogus' }).powerRestored, false, 'unknown stage defaults to power off');
eq(old({ powerRestored: 'yes' }).powerRestored, true, 'truthy saved flag is kept');
eq(old({ letterHanded: true }).letterHanded, true);
eq(old(null), defaultStoryState(), 'null story state normalizes cleanly');
ok(EARLY_STAGES.includes('early-done'), 'stages list intact');
// Deadline counter keeps working through the slice 3 beats.
ok(weekCounter(beats.nathan, 2).value.includes('7 DAYS LEFT'), 'week counter still shows at the transmitter');
ok(weekCounter(beats['home-claimed'], 2) !== null, 'week counter still shows when 1205 is home');

// ---------------------------------------------------------------------------
// 7. Combined-failure walker: Della dead, council hostile, 0 chits, no letter
// ---------------------------------------------------------------------------
eq(SLICE3_WALKER_FAILURES.chits, 0);
eq(SLICE3_WALKER_FAILURES.letter, false);
eq(SLICE3_WALKER_FAILURES.wanted, 5);
ok(SLICE3_WALKER_FAILURES.deadContacts.includes('npc-della') && SLICE3_WALKER_FAILURES.deadContacts.includes('npc-may-doss')
  && SLICE3_WALKER_FAILURES.deadContacts.includes('npc-nathan'), 'walker failures list Della, council and Nathan');
const worst = worstCaseReputation();
eq(contactDisposition(worst, 'npc-della'), 'dead', 'worst-case reputation: Della dead');
eq(contactDisposition(worst, 'npc-may-doss'), 'dead', 'worst-case reputation: May dead');
ok(FALLBACK_ROUTES.transmitter && FALLBACK_ROUTES.transmitter.fallback.includes('transmitter panel'),
  'transmitter fallback route exists');
ok(FALLBACK_ROUTES.lastStop && FALLBACK_ROUTES.lastStop.fallback.length > 10, 'Last Stop fallback route exists');
ok(questRoute('transmitter', worst, { forceFallback: true }).fallback, 'transmitter fallback fires without contacts');
const cases3 = walkSlice3AllCases();
eq(cases3.length, 4, 'four combined-failure cases: 2 routes x dead/hostile');
for (const w3 of cases3) {
  ok(w3.ok, w3.route + '/' + w3.council + ' walker completes: ' + w3.mismatches.join('; '));
  eq(w3.state.early, 'early-done', w3.route + '/' + w3.council + ' reaches 1205 home');
  eq(w3.state.powerRestored, true, w3.route + '/' + w3.council + ' restores power');
  eq(w3.state.letterHanded, false, w3.route + '/' + w3.council + ' gives no letter');
  eq(w3.state.hallowWatcherSeen, true, w3.route + '/' + w3.council + ' sees the watcher once');
  eq(w3.failures.chits, 0);
  eq(w3.failures.wanted, 5);
  ok(w3.midReady, w3.route + '/' + w3.council + ' is ready for the mid game');
  eq(w3.mismatches.length, 0, w3.route + '/' + w3.council + ' has no mismatches');
  ok(!w3.steps.some((x) => /pay|chit|drive|car/i.test(x.step)), w3.route + '/' + w3.council + ' needs no money or car');
  // Mid arc gate: early-done opens the mid game, even with all contacts dead.
  let arc = advanceMidLateStory(normalizeMidLateState(), {
    earlyDone: true, day: 3, wanted: 5, chits: 0, items: [],
    deadContacts: SLICE3_WALKER_FAILURES.deadContacts, hostileContacts: SLICE3_WALKER_FAILURES.hostileContacts,
  });
  eq(arc.state.mid, 'glimpse', w3.route + '/' + w3.council + ' opens the mid game');
  arc = advanceMidLateStory(arc.state, {
    earlyDone: true, day: 3, wanted: 5, chits: 0, items: [], x: GLIMPSE_SITE.x, y: GLIMPSE_SITE.y,
    deadContacts: SLICE3_WALKER_FAILURES.deadContacts, hostileContacts: SLICE3_WALKER_FAILURES.hostileContacts,
  });
  eq(arc.state.mid, 'sneak', w3.route + '/' + w3.council + ' mid advances to the tracks');
  arc = advanceMidLateStory(arc.state, {
    earlyDone: true, day: 3, wanted: 5, chits: 0, items: [], x: HOME_SITE.x, y: HOME_SITE.y,
    deadContacts: SLICE3_WALKER_FAILURES.deadContacts, hostileContacts: SLICE3_WALKER_FAILURES.hostileContacts,
  });
  eq(arc.state.mid, 'hide', w3.route + '/' + w3.council + ' mid reaches the 1205 hide beat');
}
eq(walkSlice3FailForward({ route: 'transmitter', council: 'hostile', della: 'hostile' }).della, 'hostile');
eq(walkSlice3FailForward({ route: 'chalkboard', council: 'dead' }).state.dellaJob, 'board');
eq(walkSlice3FailForward({ route: 'chalkboard', council: 'dead' }).state.letterHanded, false);

// ---------------------------------------------------------------------------
// 8. Wiring, phone-first layout at 390x844, card text >= 18 px, cut check
// ---------------------------------------------------------------------------
const game = readFileSync(new URL('../../web/game.js', import.meta.url), 'utf8').replace(/\r\n/g, '\n');
const hudSrc = readFileSync(new URL('../../web/survival_hud.js', import.meta.url), 'utf8').replace(/\r\n/g, '\n');
const indexSrc = readFileSync(new URL('../../index.html', import.meta.url), 'utf8').replace(/\r\n/g, '\n');
const storySrc = readFileSync(new URL('../../web/story_state.js', import.meta.url), 'utf8').replace(/\r\n/g, '\n');

// Watcher wiring: existing Hallow rig/clip, world figure, card, no damage.
ok(game.includes('earlyWatcher=makeHallowFigure()'), 'watcher uses the existing Hallow rig (makeHallowFigure)');
ok(game.includes('WATCHER_SHOW_SECS') && game.includes('watcherLeaveT>=3.2'), 'watcher stands, then leaves on a timer');
ok(game.includes("storyClipFor('hallow', { moving:false, dist:wd })") && game.includes("storyClipFor('hallow', { moving:true, dist:wd })"),
  'watcher uses the existing Hallow clips');
ok(game.includes('title:WATCHER_CARD.title') && game.includes('body:WATCHER_CARD.body'), 'sighting card uses WATCHER_CARD');
const watcherTick = game.slice(game.indexOf('// Slice 3: Hallow watcher stands at a safe distance'), game.indexOf("earlyProps.visible=['investigate'"));
ok(watcherTick.length > 100, 'watcher tick block found');
ok(!/health|finishRun|incomingDamage|MeleeSwing|hallowFight/.test(watcherTick), 'watcher never damages Eli and never joins a fight');
ok(/watcherPos\.x\+\(wdx\/wd\)\*sp/.test(watcherTick) && /watcherPos\.y\+\(wdy\/wd\)\*sp/.test(watcherTick), 'watcher only moves away from Eli');
// Council fight beside Eli independent of Della's job.
ok(game.includes('function spawnHallowFight()') && game.includes("if(r.event==='defend')spawnHallowFight();"), 'street fight spawns on defend regardless of Della');
ok(game.includes('Townspeople fight beside Eli') && game.includes('townSwingT'), 'townspeople swing beside Eli');
ok(game.includes('const councilAlive=') && game.includes("some(id=>!npcGone(id))"), 'council availability checked from dead/hostile state');
ok(game.includes('earlyCouncil.forEach((f,i)=>f.visible=') && game.includes("!npcGone(councilIds[i])"),
  'dead or hostile council members are absent from the street');
ok(game.includes("kind:'story-read-transmitter'") && game.includes("kind:'story-read-chalkboard'")
  && game.includes("kind:'story-read-council-notice'") && game.includes("kind:'story-inspect-generator'"),
  'world fallback Use prompts exist (transmitter notes, chalkboard, council notice, cut wires)');
ok(game.includes("label:'Read the chalkboard job'") && game.includes("label:'Read the council notice'")
  && game.includes("label:'Read the transmitter notes'"), 'fallback prompt labels');
ok(game.includes('earlyGenerator.visible=') && game.includes("['council','power-out','power'].includes(st2)"),
  'generator with cut wires shows during council and power-out');
ok(game.includes('cut wires') === false || game.includes('snapped wires'), 'generator build has visible cut wires');
ok(game.includes('const wireMat=new THREE.MeshBasicMaterial({color:0xd4472a})') && game.includes('new THREE.BoxGeometry(.6,.45,.04)'),
  'generator has cut-wire meshes and a paper note mesh');
ok(game.includes('SABOTAGE_NOTE_TITLE') && game.includes('SABOTAGE_NOTE_LINE') && game.includes('showSabotageNoteCard()'),
  'sabotage note card wired to the game');
// Power world change: street lights read the saved flag, not just the stage.
ok(game.includes('earlyTownLights.visible=!!storyState.powerRestored'), 'street lights follow the saved powerRestored flag');
ok(game.includes('earlyTownLights.visible=true'), 'repair turns the lights on immediately');
ok(game.includes('new THREE.CircleGeometry(2.6,14)') && game.includes('new THREE.CylinderGeometry(.07,.1,3.8,6)'),
  'street lights are lamp posts with light pools');
// Home beat and 1205 claim.
ok(game.includes("if(st3==='home'&&nearSite(HOME_SITE,14))return{kind:'story-make-home',label:'Make 1205 home'};"),
  'home beat Use prompt fires on the 1205 lot');
ok(game.includes('retryStoryCastUpgrade'), 'story cast retry kept');
ok(game.includes('function claim1205Home()') && game.includes("if(action==='make-home')claim1205Home();"),
  'making 1205 home claims the 1205 lot through the free base claim');
ok(!/chits|cost|councilPledge|trustCouncil/.test(game.slice(game.indexOf('function claim1205Home()'), game.indexOf('function claim1205Home()') + 260)),
  'claim1205Home needs no money and no council flag');
ok(game.includes('upgradeStoryFigure(earlyWatcher, MODEL_IDS.hollow, false)'), 'watcher upgrades to the existing Hallow model when it loads');
ok(!/councilPledge|trustCouncil/.test(game.slice(game.indexOf("if(st3==='home'"), game.indexOf("if(st3==='home'") + 160)),
  'home beat has no council flag gate');

// No marker inside a building footprint (real building data, point-in-polygon).
const buildings = JSON.parse(readFileSync(new URL('../../data/world/buildings.json', import.meta.url), 'utf8')).records;
const footprints = buildings.filter((r) => Array.isArray(r.geom) && r.geom.length >= 3).map((r) => r.geom);
const siteList = { HELP_SITE, TOWN_SITE, NATHAN_SITE, DELLA_SITE, GENERATOR_SITE, HOME_SITE, WATCHER_SITE };
for (const [name, site] of Object.entries(siteList)) {
  const inside = footprints.some((g) => inPoly(site.x, site.y, g));
  ok(!inside, name + ' marker is not inside a building footprint');
}
// All sites stay inside the town block or at 1205/outskirts as designed.
ok(Math.hypot(WATCHER_SITE.x - NATHAN_SITE.x, WATCHER_SITE.y - NATHAN_SITE.y) > 40, 'watcher is far from the transmitter NPC');

// Card text >= 18 px (phone-first rule), cards fit 390 px, touch targets >= 44 px.
const radioBodyPx = Number((hudSrc.match(/\.sh-letter-call-body, #rsw-survival-hud \.sh-radio-body \{[\s\S]*?font-size: (\d+)px/) || [])[1]);
ok(radioBodyPx >= 18, 'radio/sighting card body is >= 18px (' + radioBodyPx + 'px)');
const radioObjPx = Number((hudSrc.match(/\.sh-radio-objective \{[\s\S]*?font: 800 (\d+)px/) || [])[1]);
ok(radioObjPx >= 18, 'radio/sighting card objective is >= 18px (' + radioObjPx + 'px)');
const radioLabelPx = Number((hudSrc.match(/\.sh-letter-call-label, #rsw-survival-hud \.sh-radio-label \{[\s\S]*?font: 800 (\d+)px/) || [])[1]);
ok(radioLabelPx >= 18, 'card label is >= 18px (' + radioLabelPx + 'px)');
const radioBtnPx = Number((hudSrc.match(/\.sh-radio-card button \{[^}]*font-size: (\d+)px/) || [])[1]);
ok(radioBtnPx >= 18 && /\.sh-radio-card button \{[^}]*min-height: 44px/.test(hudSrc), 'card buttons are >= 18px text and >= 44px tall');
const arrivalPx = Number((hudSrc.match(/\.sh-arrival-line, #rsw-survival-hud \.sh-letter-line \{[\s\S]*?font-size: (\d+)px/) || [])[1]);
ok(arrivalPx >= 18, 'arrival/letter card text is >= 18px (' + arrivalPx + 'px)');
const btnCombinedPx = Number((hudSrc.match(/\.sh-radio-card button \{[\s\S]*?font-size: (\d+)px; font-weight: 800/) || [])[1]);
ok(btnCombinedPx >= 18, 'arrival/letter/radio buttons are >= 18px (' + btnCombinedPx + 'px)');
const radioCss3 = hudSrc.match(/#rsw-survival-hud \.sh-radio-card \{\n([\s\S]*?)\n\}/);
ok(radioCss3 && radioCss3[1].includes('box-sizing: border-box'), 'radio/sighting card uses border-box (fits 390px, no horizontal scroll)');
ok(radioCss3 && radioCss3[1].includes('calc(100vw - 84px'), 'radio/sighting card is bounded by the 390px viewport');
ok(radioCss3 && radioCss3[1].includes('overflow-y: auto'), 'long sighting/sabotage text scrolls inside the card');
// Dialogue CSS in index.html: 18px+ text, 44px+ targets, fits 390px.
ok(indexSrc.includes('#npc-dialogue h2 { margin:0 0 6px; font-size:18px;'), 'dialogue title 18px');
ok(indexSrc.includes('#npc-dialogue p { margin:0 0 10px; font-size:18px;'), 'dialogue prompt 18px');
ok(indexSrc.includes('#npc-dialogue button { display:block; width:100%; box-sizing:border-box; margin-top:8px; min-height:48px; padding:12px 12px; font-size:18px;'),
  'dialogue buttons 18px text, 48px target');
ok(indexSrc.includes('#npc-dialogue button { min-height: 50px; font-size: 18px; }'), 'dialogue buttons 18px / 50px at 390x844');
ok(indexSrc.includes('#npc-dialogue { width: calc(100vw - 20px') && indexSrc.includes('max-height: min(38vh, 320px)'),
  'dialogue card fits 390px and scrolls');
ok(indexSrc.includes('#npc-dialogue button:focus-visible'), 'dialogue keeps a visible focus ring');
// HUD DOM: cards without a replay callback show Got it only.
class ClassList {
  constructor() { this.set = new Set(); }
  add(...c) { c.forEach((x) => this.set.add(x)); }
  remove(...c) { c.forEach((x) => this.set.delete(x)); }
  toggle(c, f) { if (f === undefined) { if (this.set.has(c)) this.set.delete(c); else this.set.add(c); } else if (f) this.set.add(c); else this.set.delete(c); return this.set.has(c); }
  contains(c) { return this.set.has(c); }
}
class FakeEl {
  constructor(tag) { this.tagName = String(tag).toUpperCase(); this.children = []; this.parentNode = null; this.classList = new ClassList(); this.style = {}; this.attrs = {}; this.listeners = {}; this._text = ''; this._html = ''; this.hidden = false; this.id = ''; this.type = ''; }
  set className(v) { this.classList = new ClassList(); String(v).split(/\s+/).filter(Boolean).forEach((c) => this.classList.add(c)); }
  get className() { return [...this.classList.set].join(' '); }
  set textContent(v) { this._text = String(v); this.children = []; }
  get textContent() { return this.children.length ? this.children.map((c) => c.textContent).join('') : this._text; }
  set innerHTML(v) { this._html = String(v); this.children = []; this._text = ''; }
  get innerHTML() { return this._html; }
  append(...nodes) { nodes.forEach((x) => this.appendChild(x)); }
  appendChild(n) { n.parentNode = this; this.children.push(n); return n; }
  removeChild(n) { this.children = this.children.filter((c) => c !== n); n.parentNode = null; return n; }
  remove() { if (this.parentNode) this.parentNode.removeChild(this); }
  setAttribute(k, v) { this.attrs[k] = String(v); }
  getAttribute(k) { return this.attrs[k] !== undefined ? this.attrs[k] : null; }
  addEventListener(t, fn) { (this.listeners[t] || (this.listeners[t] = [])).push(fn); }
  click() { for (const fn of this.listeners.click || []) fn({ preventDefault() {}, target: this }); }
  focus() { this._focused = true; }
  querySelectorAll(sel) { const out = []; const walk = (el) => { for (const c of el.children) { if ((sel.startsWith('#') && c.id === sel.slice(1)) || (sel.startsWith('.') && sel.slice(1).split('.').every((k) => c.classList.contains(k)))) out.push(c); walk(c); } }; walk(this); return out; }
  querySelector(sel) { return this.querySelectorAll(sel)[0] || null; }
}
const fakeDoc = { head: new FakeEl('head'), body: new FakeEl('body'), documentElement: new FakeEl('html'), createElement: (t) => new FakeEl(t), getElementById(id) { return this.head.querySelector('#' + id) || this.body.querySelector('#' + id); } };
globalThis.document = fakeDoc;
globalThis.window = { setTimeout: (fn, ms) => setTimeout(fn, ms), clearTimeout: (id) => clearTimeout(id) };
const { createSurvivalHud } = await import('../../web/survival_hud.js');
const hud = createSurvivalHud(); hud.show();
hud.radioCall({ title: WATCHER_CARD.title, line: WATCHER_CARD.line, body: WATCHER_CARD.body, objective: WATCHER_CARD.objective, seconds: 12, dismissLabel: 'Got it' });
const cardEl = fakeDoc.getElementById('sh-radio-card');
ok(cardEl.classList.contains('sh-on'), 'sighting card shows on the real HUD');
ok(cardEl.textContent.includes(WATCHER_CARD.body), 'sighting card renders its body');
ok(fakeDoc.getElementById('sh-radio-replay').style.display === 'none', 'sighting card hides the replay button');
ok(fakeDoc.getElementById('sh-radio-dismiss').textContent === 'Got it', 'sighting card has one dismiss button');
hud.closeRadioCall();
hud.radioCall({ title: SABOTAGE_NOTE_TITLE, line: 'THE SHEPHERDS CUT THE WIRES', body: SABOTAGE_NOTE_LINE, objective: 'Restore town power at the generator', seconds: 12, dismissLabel: 'Got it' });
ok(cardEl.textContent.includes(SABOTAGE_NOTE_LINE), 'sabotage note card renders the Shepherd note');
hud.closeRadioCall(); hud.destroy();

// Q11 cut check on all slice 3 player-facing text.
const slice3Text = [
  WATCHER_CARD.title, WATCHER_CARD.line, WATCHER_CARD.body, WATCHER_CARD.objective, HALLOW_SIGHTING_LINE,
  COUNCIL_LINE, COUNCIL_NOTICE_TITLE, COUNCIL_NOTICE_LINE, SABOTAGE_NOTE_TITLE, SABOTAGE_NOTE_LINE,
  TRANSMITTER_NOTE_LINE, CHALKBOARD_JOB_LINE, EARLY_LINES.nathan, EARLY_LINES.della, EARLY_LINES.defend,
  EARLY_LINES.council, EARLY_LINES['power-out'], EARLY_LINES.power, EARLY_LINES.home, EARLY_LINES['early-done'],
  NPC_DIALOGUES.council.name, NPC_DIALOGUES.council.prompt, NPC_DIALOGUES.nathan.prompt,
  ...['nathan', 'della', 'defend', 'council', 'power-out', 'power', 'home', 'early-done'].map((k) => earlyObjective({ ...defaultStoryState(), early: k }, 2)),
].join(' ');
for (const cut of ['Courier', 'Juno', 'Beacon', 'Signal', 'Homestead', 'Remnant', 'Spokes', 'Choir', 'Vault trader', 'night 10', 'Hollow']) {
  ok(!slice3Text.includes(cut), 'slice 3 text does not use cut term: ' + cut);
}
ok(!/three\.module|document\.|window\./.test(storySrc), 'story_state.js stays pure (no DOM, no three.js)');
// No slice 3 objective line over the 70-character HUD budget (without distance).
for (const k of ['nathan', 'della', 'defend', 'council', 'power-out', 'power', 'home']) {
  const o = earlyObjective({ ...defaultStoryState(), early: k, hunterDeadline: 9 }, 2);
  ok(o.length <= 70, k + ' objective <= 70 chars (' + o.length + ')');
}

console.log(`story_slice3_test: ${n} checks passed`);
