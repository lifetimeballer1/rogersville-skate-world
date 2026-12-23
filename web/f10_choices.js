// F10 — choices, consequences and side missions. Pure module: no DOM, no
// THREE, no storage. game.js owns the save and the screen; this file owns the
// rules so tests can prove them.
//
// 1. Choice ledger: every choice id, its label, the day, and the two places
//    it pays off (two consequence slots of the six below). Saved in
//    profile.flags.choiceLedger, survives reload, migrates old saves from
//    the story + arc fields.
// 2. Consequence hooks (all pure functions of the ledger, read by game.js for
//    the world, the cards, the HUD text and the journal):
//      checkpoint    Redrock pass or lock (roadblock colour + pass token)
//      pike-posters  Pike posters and Pike crew presence on the Strip
//      council-tone  the council notice line and the notice board colour
//      sam-line      Sam's last line (journal + the yard)
//      wanted-heat   the law's heat after the choice
//      side-job      one side job locks or opens because of a choice
// 3. Side missions (same F2 mission shape, data in data/game/missions.json):
//    Della's "On the Way Home", three rotating chalkboard jobs, a scrap run
//    and a Relay courier run. All steps run at real sites by real Use/cards.
// 4. Combined-failure walker: all contacts dead, 0 chits, no letter, Sam
//    gone, wanted 5 — early, mid and late, every resolve choice, ending
//    reachable.
import { TOWN_CONTACTS, RESOLVE_CHOICES_ALL, HOME_SITE, GLIMPSE_SITE, TOLL_CHECKPOINT, RELAY_SITE,
  LATE_DONE_CARD } from './mid_late_arcs.js';
import { DELLA_SITE, NATHAN_SITE, HELP_SITE, TOWN_SITE } from './story_state.js';
import { ESCORT_ROAD } from './early_scenes.js';
import { walkFullStoryEverythingGone, walkFullStoryAllChoices } from './mid_late_arcs.js';

export const F10_LEDGER_VERSION = 1;

export const CONSEQUENCE_SLOTS = Object.freeze([
  'checkpoint', 'pike-posters', 'council-tone', 'sam-line', 'wanted-heat', 'side-job',
]);

// The catalogue: every arc choice the player can make, with the two slots it
// pays off and the line the journal keeps in the player's own words.
const C = (label, payoff, words) => Object.freeze({ label, payoff: Object.freeze(payoff), words });
export const CHOICE_CATALOG = Object.freeze({
  // Mid arc (Sam)
  'hide-sam': C('Hide Sam inside 1205', ['sam-line', 'side-job'], 'I hid Sam inside 1205.'),
  'turn-in-sam': C('Hand Sam to the Shepherds', ['sam-line', 'council-tone'], 'I handed Sam to the Shepherds.'),
  'send-sam-away': C('Send Sam away', ['sam-line', 'side-job'], 'I sent Sam away.'),
  'build-fence': C('Fences in the 1205 ditch', ['sam-line', 'side-job'], 'I put fences in the 1205 ditch.'),
  'light-torch': C('Torches by the 1205 yard', ['sam-line', 'side-job'], 'I lit torches by the 1205 yard.'),
  'skip-defense': C('Skip the defenses', ['sam-line', 'wanted-heat'], 'I skipped the 1205 defenses.'),
  'defend-sam': C('Stand at the gate for Sam', ['sam-line', 'council-tone'], 'I stood at the gate for Sam.'),
  'hand-sam-over': C('Hand Sam over at the gate', ['sam-line', 'council-tone'], 'I handed Sam over at the gate.'),
  'show-brand': C('Show Sam the brand', ['sam-line', 'side-job'], 'I showed Sam the brand and he kept it.'),
  'hide-brand': C('Keep the jacket on', ['sam-line', 'side-job'], 'I kept the jacket on.'),
  'talk-sam': C('Ask Sam for his name', ['sam-line', 'side-job'], 'Sam said his own name: Samuel Thadberry.'),
  'read-note': C('Read the coat tag', ['sam-line', 'side-job'], 'I read the coat tag: SAMUEL THADBERRY.'),
  'keep-drawing': C('Keep the drawing', ['sam-line', 'side-job'], 'I kept the drawing folded in Sam’s coat.'),
  // Late arc (Tollmen)
  'pay-toll': C('Pay the Redrock toll', ['checkpoint', 'side-job'], 'I paid the toll at Redrock.'),
  'run-roadblock': C('Run the Redrock roadblock', ['checkpoint', 'wanted-heat'], 'I ran the Redrock roadblock.'),
  'ally-tollmen': C('Ally with the Tollmen', ['checkpoint', 'pike-posters'], 'I allied with the Tollmen.'),
  'criminal-path': C('Go criminal — fight the Tollmen', ['checkpoint', 'wanted-heat'], 'I fought the Tollmen at Redrock.'),
  'pike-contradict': C('Contradict Pike', ['pike-posters', 'council-tone'], 'I told Pike: “You never let me go.”'),
  'pike-play-along': C('Play along with Pike', ['pike-posters', 'checkpoint'], 'I played along with Pike.'),
  'pike-leave': C('Leave — the signs told the story', ['pike-posters', 'side-job'], 'I left Pike at the roadside.'),
  'read-notice': C('Read the council notice', ['council-tone', 'side-job'], 'I read the council notice on the board.'),
  'read-bounty': C('Read the Waterloo bounty poster', ['pike-posters', 'wanted-heat'], 'I read the Waterloo bounty poster.'),
  'read-ledger': C('Read the Tollmen ledger', ['council-tone', 'side-job'], 'I read the Tollmen ledger at Cypress Vault.'),
  'tell-nathan': C('Tell Nathan about Ruth', ['sam-line', 'council-tone'], 'I told Nathan about Ruth.'),
  'keep-silent': C('Say nothing about Ruth', ['sam-line', 'council-tone'], 'I said nothing to Nathan about Ruth.'),
  'confront-pike': C('Confront Pike', ['pike-posters', 'council-tone'], 'I confronted Pike. The families will hear.'),
  'tell-families': C('Tell the families', ['pike-posters', 'council-tone'], 'I told the families what the Tollmen did.'),
  'take-cut': C('Take a cut', ['pike-posters', 'wanted-heat'], 'I took Pike’s cut.'),
  'leave-pike': C('Leave the road', ['pike-posters', 'checkpoint'], 'I left the road to Pike.'),
  // Side jobs
  's-owh': C('Take “On the Way Home”', ['council-tone', 'side-job'], 'I took Della’s job: On the Way Home.'),
  's-owh-move-patrol': C('Move the last patrol off the escort road', ['council-tone', 'side-job'], 'I moved the last patrol off the escort road.'),
  's-owh-leave-bed': C('Leave a bed at the bar for the child', ['council-tone', 'side-job'], 'I left a bed at the Last Stop for the child.'),
  's-chalk': C('Take tonight’s chalkboard job', ['side-job', 'council-tone'], 'I took tonight’s job off Della’s chalkboard.'),
  's-scrap': C('Take the scrap run', ['side-job', 'council-tone'], 'I took the workbench scrap run.'),
  's-courier': C('Take the Relay courier run', ['checkpoint', 'side-job'], 'I took the Relay courier run.'),
  's-courier-take': C('Take the packet from Relay', ['checkpoint', 'side-job'], 'I took the sealed packet from Relay.'),
  's-courier-pass': C('Show the checkpoint pass and ride through', ['checkpoint', 'side-job'], 'I rode the packet through Redrock on the pass.'),
  's-courier-ditch': C('Ride the ditch road around Redrock', ['checkpoint', 'side-job'], 'I rode the packet around Redrock by the ditch road.'),
});

export function catalogChoice(id) {
  return CHOICE_CATALOG[id] || null;
}

function clampDay(v) {
  const n = Math.round(Number(v));
  return Number.isFinite(n) ? Math.max(1, Math.min(9999, n)) : 1;
}

function cleanEntry(raw) {
  if (!raw || typeof raw !== 'object') return null;
  const id = String(raw.id || '').trim().slice(0, 48);
  if (!id) return null;
  const cat = CHOICE_CATALOG[id];
  const label = String(raw.label || (cat ? cat.label : '')).trim().slice(0, 120);
  const payoff = Array.isArray(raw.payoff) ? raw.payoff.filter((s) => CONSEQUENCE_SLOTS.includes(s)).slice(0, 2) : [];
  return {
    id, label, day: clampDay(raw.day),
    payoff: payoff.length === 2 ? payoff : (cat ? cat.payoff.slice() : payoff),
  };
}

export function defaultChoiceLedger() {
  return { v: F10_LEDGER_VERSION, entries: [] };
}

export function normalizeChoiceLedger(raw) {
  const src = raw && typeof raw === 'object' ? raw : {};
  const list = Array.isArray(src.entries) ? src.entries : [];
  const out = [];
  for (const e of list) {
    const c = cleanEntry(e);
    if (!c) continue;
    const i = out.findIndex((x) => x.id === c.id);
    if (i >= 0) out[i] = c; else out.push(c);
  }
  return { v: F10_LEDGER_VERSION, entries: out.slice(-64) };
}

// Record one choice (pure). The same id again updates the day/label.
export function recordChoice(ledger, id, opts = {}) {
  const base = normalizeChoiceLedger(ledger);
  const cat = CHOICE_CATALOG[id] || null;
  const entry = cleanEntry({
    id, label: opts.label || (cat ? cat.label : ''), day: opts.day,
    payoff: opts.payoff || (cat ? cat.payoff : []),
  });
  if (!entry) return base;
  const rest = base.entries.filter((e) => e.id !== entry.id);
  return { v: F10_LEDGER_VERSION, entries: [...rest, entry].slice(-64) };
}

export function hasChoice(ledger, id) {
  return normalizeChoiceLedger(ledger).entries.some((e) => e.id === id);
}

const ARC_CHOICE_FIELDS = Object.freeze({
  hideChoice: { hide: 'hide-sam', 'turn-in': 'turn-in-sam', 'send-away': 'send-sam-away' },
  defenseChoice: { fences: 'build-fence', torches: 'light-torch', both: 'build-fence', 'skip-defense': 'skip-defense' },
  brandChoice: { show: 'show-brand', hide: 'hide-brand', drawing: 'keep-drawing' },
  tollPath: { pay: 'pay-toll', run: 'run-roadblock', ally: 'ally-tollmen', criminal: 'criminal-path', confront: 'confront-pike' },
  pikeStance: { contradict: 'pike-contradict', 'play-along': 'pike-play-along', leave: 'pike-leave' },
  nathanChoice: { tell: 'tell-nathan', silent: 'keep-silent' },
  resolveChoice: { confront: 'confront-pike', families: 'tell-families', cut: 'take-cut', leave: 'leave-pike' },
  // resolveChoice values in the arc state are confront | families | cut | leave
});

// Old saves (no choice ledger): rebuild it from the arc state and the story
// ledger so every consequence hook reads the same words after a reload.
export function migrateChoiceLedger(raw, story, arc, day = 1) {
  const src = raw && typeof raw === 'object' && Array.isArray(raw.entries) ? normalizeChoiceLedger(raw) : null;
  if (src && src.entries.length) return src;
  let out = src || defaultChoiceLedger();
  const s = arc && typeof arc === 'object' ? arc : {};
  const d = clampDay(day);
  for (const [field, map] of Object.entries(ARC_CHOICE_FIELDS)) {
    const id = map[s[field]];
    if (id) out = recordChoice(out, id, { day: d });
  }
  const jobs = Array.isArray(s.yardJobs) ? s.yardJobs : [];
  if (jobs.length === 3) out = recordChoice(out, 'build-fence', { day: d, label: 'Three small jobs in the 1205 yard' });
  if (s.samNameEarned) out = recordChoice(out, 'talk-sam', { day: d });
  else if (s.kinshipKnown) out = recordChoice(out, 'read-note', { day: d });
  if (s.searchOutcome === 'handed-in') out = recordChoice(out, 'hand-sam-over', { day: d });
  return out;
}

// ---- consequence hooks (pure, one per slot) ------------------------------

const CHECKPOINT = Object.freeze({
  toll: { mode: 'toll', label: 'Redrock toll — 4 chits, or run it', line: 'The Redrock barriers stand at the toll setting. Two posts, a board, a painted seal.', colour: '#b5502a' },
  pass: { mode: 'pass', label: 'Checkpoint pass — the Tollmen wave Eli through', line: 'The Redrock barriers are open. The Tollmen raise a hand and wave Eli through.', colour: '#7A8B6B' },
  watched: { mode: 'watched', label: 'Redrock watches — Eli ran the roadblock', line: 'The Redrock posts are painted dark. The Tollmen know the skate that ran the gap.', colour: '#7a1f1a' },
  locked: { mode: 'locked', label: 'Checkpoint locked — the Tollmen hold Redrock against Eli', line: 'The Redrock gap is shut. The Tollmen hold the boards across the road.', colour: '#7a1f1a' },
});

export function checkpointState(ledger) {
  const h = (id) => hasChoice(ledger, id);
  if (h('criminal-path')) return { ...CHECKPOINT.locked };
  if (h('ally-tollmen')) return { ...CHECKPOINT.pass, passToken: true };
  if (h('pay-toll')) return { ...CHECKPOINT.pass, passToken: true };
  if (h('run-roadblock')) return { ...CHECKPOINT.watched };
  return { ...CHECKPOINT.toll };
}

const PIKE = Object.freeze({
  quiet: { mode: 'quiet', posters: false, crew: 0, label: 'No Pike posters yet', line: 'The Strip roadside stop is quiet. No posters, no crew.' },
  power: { mode: 'power', posters: true, crew: 3, label: 'Pike keeps the Strip — posters and a crew of three', line: 'Pike posters are on the posts and three of his crew stand at the roadside stop.' },
  paid: { mode: 'paid', posters: true, crew: 2, label: 'Pike paid — posters and a crew of two', line: 'Pike posters are on the posts and two paid men stand at the roadside stop.' },
  stay: { mode: 'stay', posters: true, crew: 1, label: 'Pike stays — posters and one man at the stop', line: 'Pike posters are on the posts and one man stands at the roadside stop.' },
  exposed: { mode: 'exposed', posters: true, crew: 0, label: 'Pike exposed — posters with no crew', line: 'Pike posters are on the posts with the word EXPOSED across the horns. No crew stands at the stop.' },
});

export function pikePosters(ledger) {
  const h = (id) => hasChoice(ledger, id);
  if (h('confront-pike') || h('tell-families')) return { ...PIKE.exposed };
  if (h('take-cut')) return { ...PIKE.paid };
  if (h('leave-pike')) return { ...PIKE.stay };
  if (h('ally-tollmen') || h('pike-play-along')) return { ...PIKE.power };
  if (h('criminal-path')) return { ...PIKE.paid };
  if (h('pike-contradict')) return { ...PIKE.stay };
  return { ...PIKE.quiet };
}

export function pikeCrew(ledger) {
  const p = pikePosters(ledger);
  return { count: p.crew, visible: p.crew > 0, label: p.crew ? p.crew + ' Pike crew at the roadside stop' : 'No Pike crew on the Strip' };
}

const COUNCIL = Object.freeze({
  neutral: { tone: 'neutral', label: 'The council keeps its tone', line: 'The council notice reads: “The Tollmen hold Redrock. Stay off the road at dusk.”', colour: '#b5502a' },
  warm: { tone: 'warm', label: 'The council stands with Eli and the families', line: 'The council notice reads: “The families know. Redrock will answer for it.”', colour: '#7A8B6B' },
  cold: { tone: 'cold', label: 'The council is cold to Eli', line: 'The council notice reads: “Eli ran the Redrock toll. The council does not vouch for him.”', colour: '#7a1f1a' },
});

export function councilTone(ledger) {
  const h = (id) => hasChoice(ledger, id);
  if (h('tell-families') || h('confront-pike')) return { ...COUNCIL.warm };
  if (h('criminal-path') || h('run-roadblock') || h('ally-tollmen')) return { ...COUNCIL.cold };
  if (h('s-owh') || h('s-owh-move-patrol') || h('s-owh-leave-bed')) return { ...COUNCIL.warm, label: 'The council thanks Eli for the escort road', line: 'The council notice reads: “The escort road is clear. The Last Stop kept a child warm.”' };
  return { ...COUNCIL.neutral };
}

// Sam's last line. The arc state has the full line (samJournal in
// mid_late_arcs.js); the ledger names the choice that set it.
export function samLastLine(ledger, arcState) {
  const h = (id) => hasChoice(ledger, id);
  const s = arcState && typeof arcState === 'object' ? arcState : {};
  if (s.samNameEarned || h('talk-sam')) return { line: 'Sam: “Samuel Thadberry.” He said his own name.', source: 'name' };
  if (h('turn-in-sam') || h('hand-sam-over')) return { line: 'Sam goes with the Shepherds. He does not look at Eli.', source: 'handed-over' };
  if (h('send-sam-away')) return { line: 'Sam says he can find his own way. He does not look back.', source: 'sent-away' };
  if (h('read-note')) return { line: 'Coat tag inside Sam’s coat: SAMUEL THADBERRY.', source: 'coat-tag' };
  if (h('hide-sam')) return { line: 'Sam: “I stay my own. I am not a follower.”', source: 'hidden' };
  return { line: 'Sam has not spoken a last line yet.', source: 'none' };
}

export function wantedHeat(ledger, wanted = 0) {
  const h = (id) => hasChoice(ledger, id);
  const w = Math.max(0, Math.min(5, Math.round(Number(wanted) || 0)));
  const came = h('criminal-path') ? 'criminal-path' : h('run-roadblock') ? 'run-roadblock' : h('take-cut') ? 'take-cut' : null;
  const label = w >= 4 ? 'Wanted heat: hunters ride the roads'
    : w >= 1 ? 'Wanted heat: the law is looking'
      : came ? 'Wanted heat: quiet for now, but on the record' : 'Wanted heat: quiet';
  return { level: w, came, label, hot: w > 0 };
}

export function sideJobEffects(ledger) {
  const h = (id) => hasChoice(ledger, id);
  const courierOpen = h('pay-toll') || h('ally-tollmen') || h('confront-pike') || h('tell-families') || h('s-owh');
  const noteLocked = h('criminal-path') || h('run-roadblock');
  const passToken = h('pay-toll') || h('ally-tollmen');
  const label = noteLocked ? 'Deliver a note: LOCKED — the Tollmen watch the road'
    : courierOpen ? 'Relay courier run: OPEN — Eli has a way past Redrock'
      : 'Relay courier run: closed until Eli has a way past Redrock';
  return { courierOpen, noteLocked, passToken, label };
}

// All six consequence hooks in one read. `arcState` is the mid/late arc state.
export function consequences(ledger, opts = {}) {
  const l = normalizeChoiceLedger(ledger);
  const checkpoint = checkpointState(l);
  const posters = pikePosters(l);
  const crew = pikeCrew(l);
  const council = councilTone(l);
  const sam = samLastLine(l, opts.arcState);
  const heat = wantedHeat(l, opts.wanted);
  const side = sideJobEffects(l);
  return {
    checkpoint, pikePosters: posters, pikeCrew: crew, councilTone: council,
    samLine: sam, wantedHeat: heat, sideJob: side,
    rows: [
      { slot: 'checkpoint', label: 'CHECKPOINT', line: checkpoint.label, colour: checkpoint.colour },
      { slot: 'pike-posters', label: 'PIKE', line: posters.label, colour: posters.mode === 'exposed' ? '#7A8B6B' : '#b5502a' },
      { slot: 'council-tone', label: 'COUNCIL', line: council.label, colour: council.colour },
      { slot: 'sam-line', label: 'SAM', line: sam.line, colour: '#4F5E45' },
      { slot: 'wanted-heat', label: 'HEAT', line: heat.label, colour: heat.hot ? '#7a1f1a' : '#4F5E45' },
      { slot: 'side-job', label: 'SIDE JOB', line: side.label, colour: side.noteLocked ? '#7a1f1a' : '#4F5E45' },
    ],
  };
}

// ---- side missions --------------------------------------------------------

export const SIDE_JOB_IDS = Object.freeze(['S_OWH', 'S_CHALK_1', 'S_CHALK_2', 'S_CHALK_3', 'S_SCRAP', 'S_COURIER']);
export const CHALK_ROTATION = Object.freeze(['S_CHALK_1', 'S_CHALK_2', 'S_CHALK_3']);
export const SIDE_COST = Object.freeze({ S_SCRAP: { metal: 6, cloth: 4 } });

// Three rotating chalkboard jobs: the day number picks which one is up.
export function chalkboardJobForDay(day) {
  const d = clampDay(day);
  return CHALK_ROTATION[(d - 1) % CHALK_ROTATION.length];
}

export const SIDE_SITES = Object.freeze({
  board: DELLA_SITE,
  escort: Object.freeze({
    x: Math.round((ESCORT_ROAD.from.x + ESCORT_ROAD.to.x) / 2),
    y: Math.round((ESCORT_ROAD.from.y + ESCORT_ROAD.to.y) / 2),
  }),
  scrap: HOME_SITE,
  courier: RELAY_SITE,
  checkpoint: TOLL_CHECKPOINT,
  cache: GLIMPSE_SITE,
  door: HOME_SITE,
  note: NATHAN_SITE,
});

export function sideJobTargetSite(job, step = 1) {
  if (!job || job === 'none') return null;
  if (job === 'S_OWH') return SIDE_SITES.escort;
  if (job === 'S_CHALK_1') return SIDE_SITES.cache;
  if (job === 'S_CHALK_2') return SIDE_SITES.door;
  if (job === 'S_CHALK_3') return SIDE_SITES.note;
  if (job === 'S_SCRAP') return SIDE_SITES.scrap;
  if (job === 'S_COURIER') return step >= 2 ? SIDE_SITES.checkpoint : SIDE_SITES.courier;
  return null;
}

export function defaultSideState() {
  return { v: 1, job: 'none', step: 0, choice: 'unset' };
}

export function normalizeSideState(raw) {
  const src = raw && typeof raw === 'object' ? raw : {};
  return {
    v: 1,
    job: SIDE_JOB_IDS.includes(src.job) ? src.job : 'none',
    step: src.job && SIDE_JOB_IDS.includes(src.job) ? Math.max(0, Math.min(3, Math.round(Number(src.step) || 0))) : 0,
    choice: ['unset', 'move-patrol', 'leave-bed', 'pass', 'ditch'].includes(src.choice) ? src.choice : 'unset',
  };
}

// What the board at the Last Stop offers today (pure).
export function boardModel(story, ledger, day) {
  const s = normalizeSideState(story && story.side);
  const side = sideJobEffects(ledger);
  const chalk = chalkboardJobForDay(day);
  const done = new Set((story && Array.isArray(story.missionsDone) ? story.missionsDone : []).map((m) => m && m.id));
  const chalkLocked = chalk === 'S_CHALK_3' && side.noteLocked;
  return { chalk, chalkLocked, courierOpen: side.courierOpen, noteLocked: side.noteLocked, active: s };
}

const CHALK_LABELS = Object.freeze({
  S_CHALK_1: 'Clear a cache',
  S_CHALK_2: 'Hold a door for a night',
  S_CHALK_3: 'Deliver a note',
});
export function chalkJobLabel(id) { return CHALK_LABELS[id] || 'Chalkboard job'; }

const SIDE_NAMES = Object.freeze({
  S_OWH: 'ON THE WAY HOME',
  S_CHALK_1: 'LAST STOP · CHALKBOARD — CLEAR A CACHE',
  S_CHALK_2: 'LAST STOP · CHALKBOARD — HOLD A DOOR',
  S_CHALK_3: 'LAST STOP · CHALKBOARD — DELIVER A NOTE',
  S_SCRAP: 'WORKBENCH · SCRAP RUN',
  S_COURIER: 'RELAY · TOLL-RUN COURIER',
});

// The card for the current side job step (or the board when none is active).
// ctx: {stock:{metal,clutch...}, ledger, day}
export function sideJobCard(story, ledger, day, ctx = {}) {
  const s = normalizeSideState(story && story.side);
  const side = sideJobEffects(ledger);
  if (s.job === 'none') {
    const chalk = chalkboardJobForDay(day);
    const locked = chalk === 'S_CHALK_3' && side.noteLocked;
    return {
      id: 'board', job: 'none',
      name: 'LAST STOP · CHALKBOARD',
      prompt: 'Della’s chalkboard at the Last Stop. Tonight: ' + chalkJobLabel(chalk) + ' (pays chits and trust). '
        + 'On the Way Home: check the escort road before dusk. '
        + (locked ? 'Deliver a note is locked tonight — the Tollmen watch the road.'
          : side.courierOpen ? 'The Relay courier run is open.' : 'The Relay courier run needs a way past Redrock.'),
      choices: [
        { id: 'take-owh', label: 'Take “On the Way Home”' },
        { id: 'take-chalk', label: 'Take tonight’s chalkboard job: ' + chalkJobLabel(chalk) },
      ],
    };
  }
  if (s.job === 'S_OWH') {
    return {
      id: 'S_OWH', job: 'S_OWH',
      name: SIDE_NAMES.S_OWH,
      prompt: 'The escort road is quiet before dusk. One last patrol still rides it. A child waits at the Last Stop for the all-clear. Move the patrol, or leave a bed at the bar.',
      choices: [
        { id: 'move-patrol', label: 'Move the last patrol off the escort road' },
        { id: 'leave-bed', label: 'Leave a bed at the bar for the child' },
        { id: 'drop-job', label: 'Not tonight — drop the job' },
      ],
    };
  }
  if (s.job === 'S_CHALK_1' || s.job === 'S_CHALK_2' || s.job === 'S_CHALK_3') {
    const prompts = {
      S_CHALK_1: 'The cache is under the ridge slate. Clear it before someone else finds it.',
      S_CHALK_2: 'Hold the door at 1205 until the night is over. One tap, the night passes quiet.',
      S_CHALK_3: 'Carry Della’s note to the transmitter notes at Nathan’s wall. Quiet roads only.',
    };
    return {
      id: s.job, job: s.job, name: SIDE_NAMES[s.job], prompt: prompts[s.job],
      choices: [
        { id: 'do-job', label: 'Do the job: ' + chalkJobLabel(s.job) },
        { id: 'drop-job', label: 'Not tonight — drop the job' },
      ],
    };
  }
  if (s.job === 'S_SCRAP') {
    const metal = Math.max(0, Math.round(Number(ctx.stock && ctx.stock.metal) || 0));
    const cloth = Math.max(0, Math.round(Number(ctx.stock && ctx.stock.cloth) || 0));
    const enough = metal >= SIDE_COST.S_SCRAP.metal && cloth >= SIDE_COST.S_SCRAP.cloth;
    return {
      id: 'S_SCRAP', job: 'S_SCRAP', name: SIDE_NAMES.S_SCRAP,
      prompt: 'The workbench wants 6 metal and 4 cloth. Eli carries ' + metal + ' metal and ' + cloth + ' cloth.'
        + (enough ? '' : ' Not enough yet — the job waits.'),
      choices: enough
        ? [{ id: 'hand-in', label: 'Hand over 6 metal and 4 cloth' }, { id: 'drop-job', label: 'Not yet — keep the job open' }]
        : [{ id: 'not-yet', label: 'Not yet — keep the job open' }],
    };
  }
  if (s.job === 'S_COURIER') {
    if (s.step >= 2) {
      const open = side.courierOpen;
      return {
        id: 'S_COURIER', job: 'S_COURIER', name: SIDE_NAMES.S_COURIER,
        prompt: open
          ? 'The packet rides in Eli’s jacket. Redrock is ahead, and Eli has a way through.'
          : 'The packet rides in Eli’s jacket. Redrock is ahead, and the Tollmen hold the gap.',
        choices: open
          ? [{ id: 'ride-pass', label: 'Show the pass and ride through Redrock' }, { id: 'ride-ditch', label: 'Ride the ditch road around' }]
          : [{ id: 'ride-ditch', label: 'Ride the ditch road around Redrock' }],
      };
    }
    return {
      id: 'S_COURIER', job: 'S_COURIER', name: SIDE_NAMES.S_COURIER,
      prompt: 'A Relay contact waits at the First Light edge with a sealed packet for Waterloo. Carry it past the Redrock checkpoint.',
      choices: [
        { id: 'take-packet', label: 'Take the packet' },
        { id: 'drop-job', label: 'Not now' },
      ],
    };
  }
  return null;
}

// Apply one side-job choice (pure). Returns the new side state, the mission
// that just finished (if any), the cost to pay, and the line for the card.
export function applySideChoice(side, ledger, day, choiceId, ctx = {}) {
  const s = normalizeSideState(side);
  const out = { side: s, missionId: null, choice: null, cost: null, passToken: false, done: false, line: '', words: '' };
  const take = (job, step, choice, wordsId) => {
    const words = CHOICE_CATALOG[wordsId];
    out.side = { v: 1, job, step, choice: 'unset' };
    out.choice = wordsId;
    out.words = words ? words.words : '';
    out.line = 'Job taken: ' + SIDE_NAMES[job] + '.';
    return out;
  };
  if (s.job === 'none') {
    if (choiceId === 'take-owh') return take('S_OWH', 1, 'owh', 's-owh');
    if (choiceId === 'take-courier') return take('S_COURIER', 1, 'courier', 's-courier');
    if (choiceId === 'take-scrap') return take('S_SCRAP', 1, 'scrap', 's-scrap');
    if (choiceId === 'take-chalk') {
      const chalk = chalkboardJobForDay(day);
      if (chalk === 'S_CHALK_3' && sideJobEffects(ledger).noteLocked) {
        out.line = 'The note job is locked tonight — the Tollmen watch the road.';
        return out;
      }
      return take(chalk, 1, 'chalk', 's-chalk');
    }
    return out;
  }
  if (choiceId === 'drop-job') {
    out.side = defaultSideState();
    out.line = 'Job dropped. The board keeps the offer.';
    return out;
  }
  if (s.job === 'S_OWH' && (choiceId === 'move-patrol' || choiceId === 'leave-bed')) {
    out.side = { v: 1, job: 'none', step: 0, choice: choiceId === 'move-patrol' ? 'move-patrol' : 'leave-bed' };
    out.missionId = 'S_OWH'; out.done = true; out.choice = 's-owh-' + choiceId;
    out.words = CHOICE_CATALOG[out.choice].words;
    out.line = choiceId === 'move-patrol'
      ? 'The patrol turns back. The escort road is clear before dusk.'
      : 'A bed is made at the Last Stop. The child sleeps behind a locked door.';
    return out;
  }
  if ((s.job === 'S_CHALK_1' || s.job === 'S_CHALK_2' || s.job === 'S_CHALK_3') && choiceId === 'do-job') {
    out.side = { v: 1, job: 'none', step: 0, choice: 'unset' };
    out.missionId = s.job; out.done = true; out.choice = null;
    out.line = 'Chalkboard job done: ' + chalkJobLabel(s.job) + '. Della wipes the chalk.';
    return out;
  }
  if (s.job === 'S_SCRAP' && choiceId === 'hand-in') {
    const cost = SIDE_COST.S_SCRAP;
    const metal = Math.max(0, Math.round(Number(ctx.stock && ctx.stock.metal) || 0));
    const cloth = Math.max(0, Math.round(Number(ctx.stock && ctx.stock.cloth) || 0));
    if (metal < cost.metal || cloth < cost.cloth) { out.line = 'Not enough metal or cloth yet. The job waits.'; return out; }
    out.side = { v: 1, job: 'none', step: 0, choice: 'unset' };
    out.missionId = 'S_SCRAP'; out.done = true; out.cost = { ...cost };
    out.line = 'Scrap run handed in: 6 metal and 4 cloth.';
    return out;
  }
  if (s.job === 'S_COURIER' && choiceId === 'take-packet' && s.step < 2) {
    out.side = { v: 1, job: 'S_COURIER', step: 2, choice: 'unset' };
    out.choice = 's-courier-take';
    out.words = CHOICE_CATALOG[out.choice].words;
    out.line = 'Packet taken. Carry it past the Redrock checkpoint.';
    return out;
  }
  if (s.job === 'S_COURIER' && s.step >= 2 && (choiceId === 'ride-pass' || choiceId === 'ride-ditch')) {
    const open = sideJobEffects(ledger).courierOpen;
    const ride = choiceId === 'ride-pass' && open ? 'ride-pass' : 'ride-ditch';
    out.side = { v: 1, job: 'none', step: 0, choice: ride === 'ride-pass' ? 'pass' : 'ditch' };
    out.missionId = 'S_COURIER'; out.done = true;
    out.choice = ride === 'ride-pass' ? 's-courier-pass' : 's-courier-ditch';
    out.passToken = ride === 'ride-pass';
    out.words = CHOICE_CATALOG[out.choice].words;
    out.line = ride === 'ride-pass'
      ? 'The Tollmen look at the pass and wave Eli through. The packet reaches Relay.'
      : 'Eli rides the ditch road around Redrock. The packet reaches Relay muddy but whole.';
    return out;
  }
  return out;
}

// Card shown at a side job site when no job is active: the board at the Last
// Stop, the Relay drop box, or the workbench note.
export function sideOfferCard(where, story, ledger, day, ctx = {}) {
  const s = normalizeSideState(story && story.side);
  if (s.job !== 'none') return sideJobCard(story, ledger, day, ctx);
  if (where === 'relay') {
    const side = sideJobEffects(ledger);
    return {
      id: 'relay', job: 'none', name: 'RELAY · FIRST LIGHT EDGE',
      prompt: 'A Relay drop box waits at the First Light edge. A sealed packet for Waterloo. '
        + (side.courierOpen ? 'The courier run is open.' : 'The courier run needs a way past Redrock.'),
      choices: [{ id: 'take-courier', label: 'Take the toll-run courier job' }],
    };
  }
  if (where === 'scrap') {
    return {
      id: 'scrap', job: 'none', name: 'WORKBENCH · 1205',
      prompt: 'The workbench note: SCRAP RUN — 6 metal and 4 cloth. The job pays a small reward.',
      choices: [{ id: 'take-scrap', label: 'Take the scrap run' }],
    };
  }
  return sideJobCard(story, ledger, day, ctx);
}

// HUD/plot prompt label for the Use button when a side job step is at hand.
export function sideJobPrompt(story, ledger, day, ctx = {}) {
  const s = normalizeSideState(story && story.side);
  const card = sideJobCard(story, ledger, day, ctx);
  if (!card) return null;
  if (s.job === 'none') return { kind: 'story-side', label: 'Read the Last Stop chalkboard', card };
  const labels = {
    S_OWH: 'On the Way Home — the escort road',
    S_CHALK_1: 'Chalkboard job — the ridge cache',
    S_CHALK_2: 'Chalkboard job — hold the door at 1205',
    S_CHALK_3: 'Chalkboard job — carry the note to Nathan’s wall',
    S_SCRAP: 'Scrap run — the 1205 workbench',
    S_COURIER: s.step >= 2 ? 'Courier run — the Redrock checkpoint' : 'Courier run — take the packet from Relay',
  };
  return { kind: 'story-side', label: labels[s.job] || 'Side job', card };
}

// ---- combined-failure walker ---------------------------------------------
// Every contact dead, 0 chits, no letter, no pack, Sam gone, wanted 5.
// Early, mid and late all walked with real choices; ending reachable.
export function combinedFailureSummary(resolveChoice = 'confront') {
  const r = walkFullStoryEverythingGone({ resolveChoice });
  const s = r.state || {};
  const story = r.story || {};
  const beats = {
    early: story.early === 'early-done',
    mid: s.mid === 'mid-done',
    late: s.late === 'late-done',
    ending: !!(s.mainDone && s.late === 'late-done' && s.mid === 'mid-done'),
    ledgerRead: s.ledgerFound === true,
  };
  const endingCard = { title: LATE_DONE_CARD.title, line: LATE_DONE_CARD.objective };
  return {
    ok: !!r.ok && beats.ending, resolveChoice, complete: beats.ending, beats, endingCard,
    mismatches: r.mismatches || [], steps: (r.steps || []).length, failures: r.failures || {},
    phases: { early: story.early, mid: s.mid, late: s.late }, resolveChoiceSet: s.resolveChoice,
  };
}

export function walkCombinedFailureAllChoices() {
  return RESOLVE_CHOICES_ALL.map((c) => combinedFailureSummary(c));
}

export function combinedFailureInputs() {
  return { deadContacts: TOWN_CONTACTS.slice(), wanted: 5, chits: 0, letter: false, pack: [], samGone: true };
}

export { walkFullStoryAllChoices };
