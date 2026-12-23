// F11 — endings, epilogue and after. Pure module: no DOM, no THREE, no
// storage. game.js owns the save and the screen; this file owns the rules so
// tests can prove them.
//
// 1. Ending resolver: reads samPath x tollPath x town trust x wanted heat x
//    the choice ledger (F10) and builds ONE ending card: a title, 5 to 8
//    lines in the game's voice, and a "what you did" list taken only from
//    the ledger (never invented).
// 2. Epilogue lines for Sam, Nathan, Della, Pike and the lot. Each line
//    changes with what the player did. A person who is dead, gone or turned
//    in is said plainly.
// 3. Post-game save flag: free roam keeps the world state after the ending.
//    Nothing resets on reload. The Radio plays the last call once.
// 4. Credits and the "Return to the lot" button. New game resets story state
//    only, never the world file. No New Game+ (Jesce's call, stays open).
import { normalizeChoiceLedger, hasChoice, catalogChoice } from './f10_choices.js';

export const F11_VERSION = 1;

export const ENDING_CHOICES = Object.freeze(['confront', 'families', 'cut', 'leave']);

export const ENDING_TITLES = Object.freeze({
  confront: 'THE HORNS COME DOWN',
  families: 'THE FAMILIES KNOW',
  cut: 'A CUT OF THE ROAD',
  leave: 'THE ROAD LEFT TO PIKE',
});

export const CREDITS_HEAD = Object.freeze([
  'Rogersville, Alabama — a stylized town built from open data.',
  'three.js r169 (MIT). Quaternius and Kenney models (CC0).',
  'World data: OpenStreetMap, Microsoft, Overture, USGS 3DEP, NAIP, Census TIGER/Line.',
]);

function pickOne(list, value, fallback) {
  return list.includes(value) ? value : fallback;
}

function clampInt(v, lo, hi, d = 0) {
  const n = Math.round(Number(v));
  return Number.isFinite(n) ? Math.max(lo, Math.min(hi, n)) : d;
}

function goneOf(contactsGone, id) {
  const g = contactsGone && typeof contactsGone === 'object' ? contactsGone : {};
  return !!(g[id] || g[id.replace(/^npc-/, '')]);
}

// Sam's outcome in one word, from the arc state and the ledger.
export function samOutcomeOf(arc, ledger, contactsGone) {
  const s = arc && typeof arc === 'object' ? arc : {};
  const h = (id) => hasChoice(ledger, id);
  if (goneOf(contactsGone, 'npc-sam') || s.samAlive === false || s.searchOutcome === 'dead') return 'dead';
  if (s.samTaken || s.searchOutcome === 'taken') return 'taken';
  if (s.hideChoice === 'turn-in' || s.searchOutcome === 'handed-in' || h('turn-in-sam') || h('hand-sam-over')) return 'handed-in';
  if (s.hideChoice === 'send-away' || s.searchOutcome === 'sent-away' || h('send-sam-away')) return 'sent-away';
  return 'hidden';
}

// All ending inputs in one read (pure). `opts`:
//   { wanted, chits, contactsGone: {npc-id: bool}, day, checkpoint, posters, council }
export function endingInputs(story, arc, ledger, opts = {}) {
  const s = arc && typeof arc === 'object' ? arc : {};
  const l = normalizeChoiceLedger(ledger);
  const h = (id) => hasChoice(l, id);
  const gone = (id) => goneOf(opts.contactsGone, id);
  const wanted = clampInt(opts.wanted, 0, 5, 0);
  const chits = Math.max(0, Math.round(Number(opts.chits) || 0));
  const ledgerChoice = h('confront-pike') ? 'confront' : h('tell-families') ? 'families' : h('take-cut') ? 'cut' : h('leave-pike') ? 'leave' : null;
  const resolveChoice = pickOne(ENDING_CHOICES, s.resolveChoice, null) || ledgerChoice || 'leave';
  const tollPath = pickOne(['unset', 'pay', 'run', 'ally', 'criminal', 'confront'], s.tollPath, 'unset');
  const samOutcome = samOutcomeOf(s, l, opts.contactsGone);
  const samNameEarned = !!(s.samNameEarned || h('talk-sam'));
  const dead = {
    sam: samOutcome === 'dead',
    nathan: gone('npc-nathan'),
    della: gone('npc-della'),
    pike: gone('npc-vernon-pike'),
    council: gone('npc-may-doss') && gone('npc-curtis-hale') && gone('npc-leon-ward'),
  };
  const failures = [];
  if (chits === 0) failures.push('no-chits');
  if (dead.nathan) failures.push('nathan-dead');
  if (dead.council) failures.push('council-gone');
  if (samOutcome !== 'hidden' || gone('npc-sam')) failures.push('sam-gone');
  return {
    v: F11_VERSION,
    day: clampInt(opts.day, 1, 9999, 1),
    resolveChoice,
    tollPath,
    samPath: pickOne(['unset', 'heroic', 'neutral', 'villainous'], s.samPath, samOutcome === 'hidden' ? 'neutral' : samOutcome === 'handed-in' || samOutcome === 'taken' || samOutcome === 'dead' ? 'villainous' : 'neutral'),
    samOutcome,
    samNameEarned,
    samTaken: samOutcome === 'taken',
    hideChoice: pickOne(['unset', 'hide', 'turn-in', 'send-away'], s.hideChoice, samOutcome === 'hidden' ? 'hide' : samOutcome === 'handed-in' ? 'turn-in' : samOutcome === 'sent-away' ? 'send-away' : 'unset'),
    ledgers: (Array.isArray(opts.ledgers) ? opts.ledgers : []).map(String).slice(-8),
    fields: opts.fields && typeof opts.fields === 'object' ? { ...opts.fields } : {},
    checkpoint: pickOne(['toll', 'pass', 'watched', 'locked'], opts.checkpoint, h('criminal-path') ? 'locked' : h('ally-tollmen') || h('pay-toll') ? 'pass' : h('run-roadblock') ? 'watched' : 'toll'),
    posters: pickOne(['quiet', 'power', 'paid', 'stay', 'exposed'], opts.posters, h('confront-pike') || h('tell-families') ? 'exposed' : h('take-cut') ? 'paid' : h('leave-pike') ? 'stay' : h('ally-tollmen') || h('pike-play-along') ? 'power' : h('criminal-path') ? 'paid' : h('pike-contradict') ? 'stay' : 'quiet'),
    council: pickOne(['neutral', 'warm', 'cold'], opts.council, h('tell-families') || h('confront-pike') ? 'warm' : h('criminal-path') || h('run-roadblock') || h('ally-tollmen') ? 'cold' : h('s-owh') || h('s-owh-move-patrol') || h('s-owh-leave-bed') ? 'warm' : 'neutral'),
    wanted,
    chits,
    dead,
    failures,
    ledgerIds: l.entries.map((e) => e.id),
  };
}

export function endingKey(inputs) {
  return [
    inputs.resolveChoice, inputs.samOutcome, inputs.samNameEarned ? 'name' : 'no-name',
    inputs.checkpoint, inputs.council, inputs.wanted >= 4 ? 'hot' : inputs.wanted >= 1 ? 'warm' : 'quiet',
  ].join(':');
}

const HEAD_LINES = Object.freeze({
  confront: Object.freeze(['Eli stood at Redrock and faced Pike.', 'The horn signs came down in Rogersville.']),
  families: Object.freeze(['Eli told the families what the Tollmen did.', 'The letters to the dead were read out loud.']),
  cut: Object.freeze(['Eli took Pike’s cut and kept the road quiet.', 'The chits in Eli’s pocket weigh more than they did.']),
  leave: Object.freeze(['Eli left the road to Pike.', 'The Tollmen still hold Redrock and the signs.']),
});

const HEADLINE = Object.freeze({
  confront: 'The road is Eli’s.',
  families: 'The families know.',
  cut: 'The road stays quiet.',
  leave: 'The road is not Eli’s.',
});

const CHECKPOINT_LINES = Object.freeze({
  pass: 'Redrock is open for Eli; the Tollmen wave him through.',
  watched: 'Redrock watches for the skate that ran the gap.',
  locked: 'The Redrock gap is shut; the Tollmen hold the boards.',
  toll: 'Redrock still charges the toll on Highway 72.',
});

const PIKE_LINES = Object.freeze({
  exposed: 'Pike is exposed. No crew stands at the roadside stop.',
  power: 'Pike keeps the Strip with three men at the stop.',
  paid: 'Pike is paid, with two men at the stop.',
  stay: 'Pike stays on the Strip, one man at the stop.',
  quiet: 'The roadside stop is quiet.',
});

const COUNCIL_LINES = Object.freeze({
  warm: 'The council stands with Eli and the families.',
  cold: 'The council is cold to Eli. The notice says so.',
  neutral: 'The council keeps its tone and stays off the road.',
});

const SAM_LINES = Object.freeze({
  name: 'Sam said his own name: Samuel Thadberry.',
  handed: 'Sam went with the Shepherds. He did not look back.',
  sent: 'Sam left 1205 and did not look back.',
  taken: 'The Shepherds took Sam. He is gone.',
  dead: 'Sam is dead, and the barn at 1205 is empty.',
  hidden: 'Sam stays his own; he keeps the secret.',
});

const HEAT_LINES = Object.freeze({
  hot: 'Wanted heat follows Eli on every road.',
  warm: 'The law is still looking for Eli.',
  quiet: 'The roads are quiet tonight.',
});

function samLine(inputs) {
  if (inputs.samOutcome === 'dead') return SAM_LINES.dead;
  if (inputs.samOutcome === 'taken') return SAM_LINES.taken;
  if (inputs.samOutcome === 'handed-in') return SAM_LINES.handed;
  if (inputs.samOutcome === 'sent-away') return SAM_LINES.sent;
  return inputs.samNameEarned ? SAM_LINES.name : SAM_LINES.hidden;
}

// "What you did": strictly the ledger entries, in the ledger's own words.
export function whatYouDidList(ledger) {
  const l = normalizeChoiceLedger(ledger);
  return l.entries.map((e) => {
    const cat = catalogChoice(e.id);
    return { id: e.id, words: (cat && cat.words) || e.label || e.id };
  });
}

// Pure: build the ending card + epilogue lines for one saved state.
// `ledger` is the choice ledger (normalizeChoiceLedger shape).
export function resolveEnding(inputs, ledger) {
  const inp = inputs && typeof inputs === 'object' ? { ...inputs } : endingInputs({}, {}, null, {});
  const id = pickOne(ENDING_CHOICES, inp.resolveChoice, 'leave');
  const heat = inp.wanted >= 4 ? 'hot' : inp.wanted >= 1 ? 'warm' : 'quiet';
  const lines = [
    ...(HEAD_LINES[id] || HEAD_LINES.leave),
    CHECKPOINT_LINES[inp.checkpoint] || CHECKPOINT_LINES.toll,
    PIKE_LINES[inp.posters] || PIKE_LINES.quiet,
    COUNCIL_LINES[inp.council] || COUNCIL_LINES.neutral,
    samLine(inp),
    HEAT_LINES[heat],
  ].slice(0, 8);
  if (lines.length < 5) lines.push(HEAT_LINES.quiet);
  const whatYouDid = whatYouDidList(ledger);
  const epilogue = epilogueLines(inp, whatYouDid);
  const ending = {
    v: F11_VERSION,
    id,
    key: endingKey(inp),
    title: ENDING_TITLES[id] || ENDING_TITLES.leave,
    headline: HEADLINE[id] || HEADLINE.leave,
    lines,
    whatYouDid,
    epilogue,
    failures: (inp.failures || []).slice(),
    inputs: inp,
  };
  ending.card = endingCardModel(ending);
  ending.epilogueCard = epilogueCardModel(ending);
  ending.creditsCard = creditsCardModel(ending);
  return ending;
}

// Epilogue lines for Sam, Nathan, Della, Pike and the lot. One short line
// each; each line changes with what the player did. Dead, gone or turned in
// is said plainly.
export function epilogueLines(inputs, whatYouDid = []) {
  const inp = inputs && typeof inputs === 'object' ? inputs : {};
  const dead = inp.dead || {};
  const done = (id) => (Array.isArray(whatYouDid) ? whatYouDid.some((w) => w && w.id === id) : false);
  const sam = inp.samOutcome === 'dead' ? 'Sam is dead. The barn at 1205 stays empty.'
    : inp.samOutcome === 'taken' ? 'The Shepherds took Sam. The barn at 1205 stays empty.'
      : inp.samOutcome === 'handed-in' ? 'Sam went with the Shepherds and did not look back.'
        : inp.samOutcome === 'sent-away' ? 'Sam left the yard to find his own way.'
          : inp.samPath === 'villainous' ? 'Sam keeps his place at 1205, but he watches the door when Eli is near.'
            : inp.samNameEarned ? 'Sam Thadberry stays at 1205. He gave his name to Eli and nobody else.'
              : 'Sam keeps his name and his place. The coat tag reads SAMUEL THADBERRY.';
  const nathan = dead.nathan ? 'Nathan Bell is dead. The transmitter on his wall is silent.'
    : done('tell-nathan') || inp.fields.toldNathanRuth ? 'Nathan knows what happened to Ruth. He keeps her ledger open.'
      : 'Nathan keeps the wall at 1205 and still listens for Ruth’s call sign.';
  const della = dead.della ? 'Della Price is dead. The Last Stop is dark.'
    : done('s-owh') || done('s-owh-move-patrol') || done('s-owh-leave-bed') ? 'Della keeps the chalkboard and a bed behind a locked door.'
      : done('s-chalk') || done('s-scrap') || done('s-courier') ? 'Della keeps the chalkboard busy and the Last Stop open.'
        : 'Della keeps the Last Stop open and the chalkboard wiped clean.';
  const pike = dead.pike ? 'Vernon Pike is dead. His horns hang silent on the Strip.'
    : inp.posters === 'exposed' ? 'Vernon Pike is exposed. He rides out and does not come back.'
      : inp.posters === 'power' ? 'Vernon Pike still holds the roadside stop with three men.'
        : inp.posters === 'paid' ? 'Vernon Pike is paid and keeps two men at the stop.'
          : inp.posters === 'stay' ? 'Vernon Pike stays on the Strip with one man and his signs.'
            : 'Vernon Pike is gone from the Strip; the stop is quiet.';
  const company = inp.samOutcome === 'hidden' ? ' The yard at 1205 has a fence, a fire, and company.'
    : inp.samOutcome === 'dead' || inp.samOutcome === 'taken' ? ' The yard at 1205 has a fence, a fire, and no Sam.'
      : ' The yard at 1205 has a fence and a fire.';
  const lotBase = inp.checkpoint === 'pass' ? 'Rogersville is open. The toll is paid and the road is Eli’s.'
    : inp.checkpoint === 'locked' ? 'Rogersville remembers Eli as the skate that fought the road.'
      : inp.checkpoint === 'watched' ? 'Rogersville keeps one eye on Eli and one on the road.'
        : 'Rogersville is the same town with the same toll.';
  const lotCouncil = inp.council === 'cold' ? ' The council is cold to Eli.' : inp.council === 'warm' ? ' The council stands with Eli.' : '';
  const lot = dead.council ? 'The council is gone. Rogersville keeps its own books now.' + company : lotBase + lotCouncil + company;
  return { sam, nathan, della, pike, lot };
}

// ---- card models (what the phone shows) ----------------------------------

export function endingCardModel(ending) {
  const lines = (ending.lines || []).slice();
  const list = (ending.whatYouDid || []).map((w) => '· ' + w.words);
  const body = lines.join('\n') + (list.length ? '\n\nWHAT YOU DID\n' + list.join('\n') : '');
  return {
    kicker: 'ENDING · DAY ' + (ending.inputs && ending.inputs.day ? ending.inputs.day : 1),
    title: ending.title,
    line: ending.headline,
    lines,
    whatYouDid: (ending.whatYouDid || []).slice(),
    body,
    objective: 'Main story complete — free roam continues',
    dismissLabel: 'What came next',
  };
}

export function epilogueCardModel(ending) {
  const e = ending.epilogue || {};
  const body = [
    'SAM — ' + (e.sam || ''),
    'NATHAN — ' + (e.nathan || ''),
    'DELLA — ' + (e.della || ''),
    'PIKE — ' + (e.pike || ''),
    'THE LOT — ' + (e.lot || ''),
  ].join('\n');
  return { title: 'EPILOGUE · ROGERSVILLE', line: 'What came next.', body, dismissLabel: 'Credits' };
}

export function creditsLines(inputs) {
  const day = inputs && inputs.day ? inputs.day : 1;
  return [
    ...CREDITS_HEAD,
    'Day ' + day + ' of the ride ends here. The road stays open.',
    'Thank you for playing.',
  ];
}

export function creditsCardModel(ending) {
  return {
    title: 'CREDITS',
    line: 'Rogersville Skate World',
    body: creditsLines(ending.inputs).join('\n'),
    dismissLabel: 'Return to the lot',
    newGameLabel: 'New game — story only',
  };
}

// ---- post-game save flag --------------------------------------------------

export function defaultPostGame() {
  return { v: F11_VERSION, active: false, endingId: '', title: '', day: 1, resolveChoice: 'unset', lastCallPlayed: false, returnedToLot: false };
}

export function normalizePostGame(raw) {
  const d = defaultPostGame();
  const src = raw && typeof raw === 'object' ? raw : {};
  return {
    v: F11_VERSION,
    active: !!src.active,
    endingId: String(src.endingId || '').slice(0, 40),
    title: String(src.title || '').slice(0, 80),
    day: clampInt(src.day, 1, 9999, 1),
    resolveChoice: pickOne(['unset', ...ENDING_CHOICES], src.resolveChoice, 'unset'),
    lastCallPlayed: !!src.lastCallPlayed,
    returnedToLot: !!src.returnedToLot,
  };
}

// Set the post-game flag when the ending card first opens. A second call on a
// post-game save keeps the first record (the ending does not change).
export function beginPostGame(postGame, ending, day) {
  const pg = normalizePostGame(postGame);
  if (pg.active) return pg;
  return {
    ...pg, active: true,
    endingId: ending && ending.id ? ending.id : '',
    title: ending && ending.title ? ending.title : '',
    day: clampInt(day, 1, 9999, 1),
    resolveChoice: ending && ending.inputs ? ending.inputs.resolveChoice : 'unset',
    lastCallPlayed: false,
    returnedToLot: false,
  };
}

// The Radio plays the last call once after the ending: true only the first
// time on an active post-game save that has not played it.
export function shouldPlayLastCall(postGame) {
  const pg = normalizePostGame(postGame);
  return !!pg.active && !pg.lastCallPlayed;
}

export function markLastCallPlayed(postGame) {
  return { ...normalizePostGame(postGame), lastCallPlayed: true };
}

export function markReturnedToLot(postGame) {
  return { ...normalizePostGame(postGame), returnedToLot: true };
}

// ---- the four failure states ---------------------------------------------
// No chits, Nathan dead, council gone, Sam gone. Each still lands on an
// ending card, never a dead end.
export const FAILURE_STATES = Object.freeze(['no-chits', 'nathan-dead', 'council-gone', 'sam-gone']);

export function failureInputs(kind, base = {}) {
  const contactsGone = { ...(base.contactsGone || {}) };
  const arc = { ...(base.arc || {}) };
  const opts = { ...base };
  delete opts.contactsGone; delete opts.arc;
  if (kind === 'no-chits') opts.chits = 0;
  if (kind === 'nathan-dead') contactsGone['npc-nathan'] = true;
  if (kind === 'council-gone') { contactsGone['npc-may-doss'] = true; contactsGone['npc-curtis-hale'] = true; contactsGone['npc-leon-ward'] = true; }
  if (kind === 'sam-gone') { arc.hideChoice = arc.hideChoice && arc.hideChoice !== 'unset' ? arc.hideChoice : 'send-away'; arc.searchOutcome = 'sent-away'; }
  return { arc, contactsGone, opts };
}

export function endingFromFailure(kind, ledger, base = {}, story = {}) {
  const f = failureInputs(kind, base);
  const inputs = endingInputs(story, f.arc, ledger, { ...f.opts, contactsGone: f.contactsGone });
  return resolveEnding(inputs, ledger);
}
