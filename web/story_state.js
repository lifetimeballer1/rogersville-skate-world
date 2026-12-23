// Game Bible story layer, slices 1+2 (2026-12-20).
// Canon: Bible is the story layer; survival loop + century map stay.
// Player is Eli Thadberry from minute one, Ruth Bell's letter in his bag.
// Pure logic/data: no DOM, no three.js, no storage. game.js persists the
// normalized state in profile.flags.story (old saves default cleanly).

export const ELI = Object.freeze({
  name: 'Eli Thadberry',
  age: 24,
  from: 'Waterloo',
  // Crest design chosen by Tension 2026-12-20: crescent moon with a tree.
  // Annie painted it on the underside of the board Eli built with his dad.
  crest: 'crescent moon with a tree',
  // Brand chosen by Tension 2026-12-20: bull horns, points down, on his back
  // (Tollmen prison brand). Visual decal lands with the Eli model pass.
  brand: 'bull horns down',
});

// Inline SVG of the Thadberry crest: crescent moon cradling a tree.
// Used on the title/intro and as the source drawing for the deck texture.
export const CREST_SVG = '<svg viewBox="0 0 100 100" role="img" aria-label="Thadberry crest: crescent moon with a tree">'
  + '<path d="M72 12a38 38 0 1 0 16 62A44 44 0 0 1 72 12Z" fill="#e8d9a8"/>'
  + '<path d="M50 84V52M50 62l-11-10M50 58l11-11M50 68l-8-6M50 66l8-7" stroke="#7fae6d" stroke-width="4" stroke-linecap="round" fill="none"/>'
  + '<circle cx="39" cy="46" r="7" fill="#7fae6d"/><circle cx="61" cy="41" r="8" fill="#8fbc7c"/>'
  + '<circle cx="50" cy="36" r="9" fill="#a5c98f"/><circle cx="43" cy="56" r="5" fill="#7fae6d"/>'
  + '<circle cx="58" cy="53" r="5" fill="#8fbc7c"/>'
  + '<path d="M38 86h24" stroke="#a98a5b" stroke-width="4" stroke-linecap="round"/></svg>';

// Ruth Bell's letter to her son Nathan, carried in Eli's bag from spawn.
// Ruth is dead by the main game (Bible); Eli does not know how to say so yet.
export const RUTH_LETTER = Object.freeze({
  title: "Ruth Bell's letter — for Nathan",
  lines: Object.freeze([
    'Nathan,',
    'If this reaches you, the Relay still runs and Eli still rides. Trust the board with the moon and tree — that crest is his sister Annie\u2019s paint, and he has carried it further than most men carry anything.',
    'The transmitter first. Get Rogersville talking to itself again before you go listening for anything further out. Men have been asking about generators and gates, and using a phrase I have not heard since Waterloo. Do not answer questions you did not ask.',
    'I am proud of the man fixing things in a town that forgot how. Come home when the light is on. I will keep a plate warm.',
    '— Mama',
  ]),
});

export const INTRO_LINES = Object.freeze([
  'Eli Thadberry, 24, out of Waterloo. Relay courier. Ruth Bell\u2019s letter for her son Nathan is in your bag.',
  '1295 Turner Lindsey is the drop. Claim a base, get the sedan running, build before dark.',
]);

export const TITLE_INTRO = 'You are Eli Thadberry, Relay courier, carrying Ruth Bell\u2019s letter to her son Nathan. '
  + 'Ride out from 1295 Turner Lindsey. Search the nearby houses, get the sedan running, and build before dark.';

// Slice 1: the first Survival card at 1295. Names Eli and Ruth's letter;
// one tap on readLabel opens the full letter. Copy approved by jesce.
export const ARRIVAL_CARD = Object.freeze({
  title: 'DAY 1 · THE QUIET',
  lines: Object.freeze([
    'Eli Thadberry, 24, Relay courier out of Waterloo.',
    'Ruth Bell\u2019s letter for her son Nathan is in your bag.',
    'Your board is just ahead — Annie\u2019s crest underneath.',
  ]),
  readLabel: 'Read Ruth\u2019s letter',
  dismissLabel: 'Ride on',
});

// Slice 1: the first broken "help" call on the bag radio.
export const HELP_CARD_TITLE = 'BAG RADIO · STATIC';
export const HELP_CALL_LINE = '\u2026help\u2026';
export const HELP_OBJECTIVE_MAX = 70;

// Slice 2: Postage Due, radio-first. After the sedan runs, Nathan answers
// on the bag radio; the player chooses how much Eli tells him (hybrid
// dialogue: Eli's voice is fixed, reveal/trust is the player's call).
// Fail-forward (Bible hard rule): every choice — including silence — still
// surfaces the transmitter lead, so the story can never soft-lock.
// Tension 2026-12-20: Eli knows Ruth is dead and holds it back on first
// radio contact — nervous to tell Nathan. No first-contact choice reveals
// it; the reveal is a later, earned beat.
export const ELI_HOLDS_BACK = 'Eli\u2019s thumb hovers over the talk button. Ruth is gone, and Nathan doesn\u2019t know. Not like this. Not over static.';

export const NATHAN_CHOICES = Object.freeze([
  Object.freeze({
    id: 'warm',
    label: 'Tell him: “Your mama sent me.”',
    reply: 'Nathan goes quiet, then: “Then you\u2019d better come see this transmitter. And Eli — bring the letter.”',
    objective: 'Drive to town — Nathan, the transmitter, and Ruth\u2019s letter',
  }),
  Object.freeze({
    id: 'guarded',
    label: 'Guarded: “Relay delivery. Rogersville.”',
    reply: '“Relay, huh. Fine. Transmitter tower, edge of town. Don\u2019t bring trouble with you.”',
    objective: 'Drive to town — find Nathan at the transmitter',
  }),
  Object.freeze({
    id: 'silent',
    label: 'Say nothing. Let the static talk.',
    reply: 'The voice waits, then signs off: “Whoever\u2019s listening — transmitter\u2019s nearly live. Town\u2019s watching.” The letter still points the way.',
    objective: 'Drive to town — the letter names Nathan and the transmitter',
  }),
]);

const TOLD = new Set(['unset', 'warm', 'guarded', 'silent']);

export function defaultStoryState() {
  return {
    v: 1,
    letterRead: false,
    arrivalSeen: false, // arrival card dismissed or letter read
    toldNathan: 'unset', // unset | warm | guarded | silent
    nathanContact: 'none', // none | pending | done
    samTrust: 0, // defined now, used by the Shepherds/Sam arc later
    wanted: 0, // defined now, used by crime/wanted later
    early: 'none', // none|help1|help2|investigate|trap|hunter-coming|caught|hunter-dead|hunter-escaped|town|silent|week|nathan|della|defend|council|power-out|power|home|early-done
    helpDay: 0, hunterDeadline: 0, hallowWatched: false,
    trustNathan: 0, trustDella: 0, trustCouncil: 0, trustHunter: 0,
    dellaJob: 'none', nathanReaction: 'none', hunterAsk: 'none', councilPledge: 'none',
    hunterHits: 0, // solid melee hits on the silent captured hunter; 3 breaks him
    // Slice 2 fail-forward + week counter. Old saves without these fields
    // default cleanly (none / false / 0).
    hunterOutcome: 'none', // none | caught | dead | escaped
    hunterLostDay: 0, fallbackLead: false, fallbackNoteDay: 0, fallbackNoteRead: false,
    weekExpired: false, weekExpiredDay: 0,
    // Slice 3: watcher seen (fires once), letter hand-over skipped, town
    // power restored (lights stay on), sabotage note read. Old saves default
    // cleanly; a save already past the generator reads as power restored.
    hallowWatcherSeen: false, letterHanded: false, sabotageNoteRead: false, powerRestored: false,
    // F2 mission framework: completed beats (id + day), the choice ledger in
    // the player's own words, and the reward log (what each beat paid).
    // Old saves default to empty lists.
    missionsDone: [], ledger: [], rewardLog: [],
    // F10: the active side job ({v, job, step, choice}); old saves default cleanly.
    side: { v: 1, job: 'none', step: 0, choice: 'unset' },
  };
}

function normalizeLedger(raw) {
  if (!Array.isArray(raw)) return [];
  const out = [];
  for (const e of raw.slice(-40)) {
    if (!e || typeof e !== 'object') continue;
    const text = String(e.text || '').trim().slice(0, 180);
    if (!text) continue;
    out.push({
      id: String(e.id || '').slice(0, 48), beat: String(e.beat || '').slice(0, 40),
      text, day: clampInt(e.day, 1, 9999),
    });
  }
  return out;
}

function normalizeMissionLog(raw) {
  if (!Array.isArray(raw)) return [];
  const out = [];
  for (const e of raw.slice(-40)) {
    if (!e || typeof e !== 'object' || !String(e.id || '').trim()) continue;
    out.push({ id: String(e.id).slice(0, 16), day: clampInt(e.day, 1, 9999) });
  }
  return out;
}

function normalizeRewardLog(raw) {
  if (!Array.isArray(raw)) return [];
  const out = [];
  for (const e of raw.slice(-40)) {
    if (!e || typeof e !== 'object' || !String(e.id || '').trim()) continue;
    const items = {};
    for (const [k, v] of Object.entries(e.items && typeof e.items === 'object' ? e.items : {})) {
      const n = clampInt(v, 0, 9999);
      if (n > 0) items[String(k).slice(0, 24)] = n;
    }
    const trust = {};
    for (const [k, v] of Object.entries(e.trust && typeof e.trust === 'object' ? e.trust : {})) {
      const n = Math.round(Number(v));
      if (Number.isFinite(n) && n) trust[String(k).slice(0, 24)] = n;
    }
    out.push({
      id: String(e.id).slice(0, 16), day: clampInt(e.day, 1, 9999),
      chits: clampInt(e.chits, 0, 9999), items,
      recipes: Array.isArray(e.recipes) ? e.recipes.map((r) => String(r).slice(0, 60)).filter(Boolean) : [],
      trust,
    });
  }
  return out;
}

const SIDE_JOBS = ['none','S_OWH','S_CHALK_1','S_CHALK_2','S_CHALK_3','S_SCRAP','S_COURIER'];
function normalizeSide(raw) {
  const x = raw && typeof raw === 'object' ? raw : {};
  const job = SIDE_JOBS.includes(x.job) ? x.job : 'none';
  return {
    v: 1, job, step: job === 'none' ? 0 : clampInt(x.step, 0, 3),
    choice: ['unset','move-patrol','leave-bed','pass','ditch'].includes(x.choice) ? x.choice : 'unset',
  };
}
const EARLY_STAGE_IDS = ['none','help1','help2','investigate','trap','hunter-coming','caught','hunter-dead','hunter-escaped','town','silent','week','nathan','della','defend','council','power-out','power','home','early-done'];
const POWER_DONE_STAGES = ['power','home','early-done'];
const LETTER_DONE_STAGES = ['nathan','della','defend','council','power-out','power','home','early-done'];

export function normalizeStoryState(raw) {
  const d = defaultStoryState();
  const src = raw && typeof raw === 'object' ? raw : {};
  const early = EARLY_STAGE_IDS.includes(src.early)?src.early:'none';
  return {
    v: 1,
    letterRead: !!src.letterRead,
    arrivalSeen: src.arrivalSeen === undefined ? false : !!src.arrivalSeen,
    toldNathan: TOLD.has(src.toldNathan) ? src.toldNathan : d.toldNathan,
    nathanContact: ['none', 'pending', 'done'].includes(src.nathanContact)
      ? src.nathanContact : d.nathanContact,
    samTrust: clampInt(src.samTrust, -10, 10),
    wanted: clampInt(src.wanted, 0, 5),
    early,
    helpDay: clampInt(src.helpDay,0,999), hunterDeadline: clampInt(src.hunterDeadline,0,999),
    hallowWatched: !!src.hallowWatched,
    trustNathan: clampInt(src.trustNathan,-5,5), trustDella: clampInt(src.trustDella,-5,5),
    trustCouncil: clampInt(src.trustCouncil,-5,5), trustHunter: clampInt(src.trustHunter,-5,5),
    dellaJob: ['none','accepted','declined','asked-pay','board','skipped'].includes(src.dellaJob)?src.dellaJob:'none',
    nathanReaction: ['none','silent','mama','transmitter'].includes(src.nathanReaction)?src.nathanReaction:'none',
    hunterAsk: ['none','sent','coming','power','beat','beat-ask','water-then-beat'].includes(src.hunterAsk)?src.hunterAsk:'none',
    councilPledge: ['none','thanks','warn','work','notice'].includes(src.councilPledge)?src.councilPledge:'none',
    hunterHits: clampInt(src.hunterHits, 0, HUNTER_BEAT_HITS),
    hunterOutcome: HUNTER_OUTCOMES.includes(src.hunterOutcome) ? src.hunterOutcome : 'none',
    hunterLostDay: clampInt(src.hunterLostDay, 0, 999),
    fallbackLead: !!src.fallbackLead,
    fallbackNoteDay: clampInt(src.fallbackNoteDay, 0, 999),
    fallbackNoteRead: !!src.fallbackNoteRead,
    weekExpired: !!src.weekExpired,
    weekExpiredDay: clampInt(src.weekExpiredDay, 0, 999),
    hallowWatcherSeen: !!src.hallowWatcherSeen,
    letterHanded: src.letterHanded === undefined ? LETTER_DONE_STAGES.includes(early) : !!src.letterHanded,
    sabotageNoteRead: !!src.sabotageNoteRead,
    powerRestored: src.powerRestored === undefined ? POWER_DONE_STAGES.includes(early) : !!src.powerRestored,
    missionsDone: normalizeMissionLog(src.missionsDone),
    ledger: normalizeLedger(src.ledger),
    rewardLog: normalizeRewardLog(src.rewardLog),
    side: normalizeSide(src.side),
  };
}

function clampInt(v, min, max) {
  const n = Math.round(Number(v));
  return Number.isFinite(n) ? Math.max(min, Math.min(max, n)) : 0;
}

// Sedan running is the radio gate. Old saves with the sedan already
// unlocked get the contact pending too — nobody misses Postage Due.
// F3 (E6): the Nathan radio opens by condition, not by one state string:
// the sedan runs, or the week is running (the watcher sighting and every
// later stage sit inside that condition). Named replies stay as they are.
const NATHAN_RADIO_CONDITIONS = Object.freeze(['week', 'nathan', 'della', 'defend', 'council', 'power-out', 'power', 'home', 'early-done']);
export function nathanRadioCondition(state, { sedanUnlocked = false } = {}) {
  const s = normalizeStoryState(state);
  if (s.toldNathan !== 'unset' || s.nathanContact !== 'none') return false;
  return !!(sedanUnlocked || NATHAN_RADIO_CONDITIONS.includes(s.early));
}
export function maybeOfferNathanContact(state, sedanUnlocked) {
  const s = normalizeStoryState(state);
  if (nathanRadioCondition(s, { sedanUnlocked })) {
    return { ...s, nathanContact: 'pending' };
  }
  return s;
}

export function applyNathanChoice(state, choiceId) {
  const s = normalizeStoryState(state);
  const choice = NATHAN_CHOICES.find((c) => c.id === choiceId);
  if (!choice) return { state: s, choice: null };
  return {
    state: { ...s, toldNathan: choice.id, nathanContact: 'done' },
    choice,
  };
}

// Slice 1 helpers: arrival card gate, letter read, help stage and replay.
// All pure: game.js persists the returned state in profile.flags.story.
const HELP_HEARD = new Set(['help1','help2','investigate','trap','hunter-coming','caught','hunter-dead','hunter-escaped','town','silent','week','nathan','della','defend','council','power-out','power','home','early-done']);

export function shouldShowArrival(state) {
  const s = normalizeStoryState(state);
  return !s.arrivalSeen && !s.letterRead && s.early === 'none' && s.toldNathan === 'unset';
}

export function markArrivalSeen(state) {
  return { ...normalizeStoryState(state), arrivalSeen: true };
}

export function markLetterRead(state) {
  return { ...normalizeStoryState(state), letterRead: true, arrivalSeen: true };
}

// none | help1 | help2 | heard (the first call happened; later stages run).
export function helpStage(state) {
  const s = normalizeStoryState(state);
  if (s.early === 'help1' || s.early === 'help2') return s.early;
  return HELP_HEARD.has(s.early) || s.helpDay > 0 ? 'heard' : 'none';
}

// Radio call card for the first "help" (event) or its replay later.
export function helpCardFor(state, event) {
  const s = normalizeStoryState(state);
  let stage = null;
  if (event === 'help1' || event === 'help2') stage = event;
  else if (s.early === 'help1' || s.early === 'help2') stage = s.early;
  else if (helpStage(s) === 'heard') stage = 'help1';
  if (!stage) return null;
  return {
    stage,
    title: HELP_CARD_TITLE,
    line: HELP_CALL_LINE,
    body: EARLY_LINES[stage],
    objective: earlyObjective({ ...s, early: stage }, 1),
  };
}

// Replay from the Radio button: the first broken call, once it has aired.
export function radioReplayFor(state) {
  const s = normalizeStoryState(state);
  if (!HELP_HEARD.has(s.early) && !(s.helpDay > 0)) return null;
  return {
    title: HELP_CARD_TITLE,
    line: HELP_CALL_LINE,
    body: EARLY_LINES.help1,
    objective: earlyObjective({ ...s, early: 'help1' }, 1),
  };
}

// Objective-line story text, or null when survival/guide owns the line.
// help1/help2 speak before the sedan runs (Slice 1); the rest waits for it.
export function storyObjective(state, sedanUnlocked, day=1) {
  const s = normalizeStoryState(state);
  if (EARLY_STAGES.includes(s.early)) return earlyObjective(s, day);
  if (!sedanUnlocked) return null;
  if (s.nathanContact === 'pending') {
    return 'Bag radio crackles — Nathan? Pause to answer';
  }
  const choice = NATHAN_CHOICES.find((c) => c.id === s.toldNathan);
  return choice ? choice.objective : null;
}

// First Bible early arc (Tension 2026-12-20, ordered beginning):
// lonely -> broken "help" -> again two days later -> investigate next day
// -> hunters' trap -> Eli's own trap -> catch hunter -> town questions ->
// silent -> beat him up -> more hunters, one week to prepare.
export const HELP_SITE = Object.freeze({ x: 420, y: -980 }); // outskirts, not town
export const TOWN_SITE = Object.freeze({ x: 2317.7, y: -2553.1 });
// Old offset (TOWN+34,+18) sat inside a downtown footprint, and TOWN+34,+6
// sat 3.9 m inside the retail footprint osm/way/642669449. TOWN+42,+6 is
// 4.1 m clear of every building footprint and keeps the TOWN.y+6 pad line.
export const NATHAN_SITE = Object.freeze({ x: TOWN_SITE.x + 42, y: TOWN_SITE.y + 6 });
export const DELLA_SITE = Object.freeze({ x: TOWN_SITE.x - 28, y: TOWN_SITE.y - 14 }); // Last Stop bar
export const GENERATOR_SITE = Object.freeze({ x: TOWN_SITE.x + 12, y: TOWN_SITE.y - 30 });
export const HOME_SITE = Object.freeze({ x: 154, y: -683 }); // 1205 Turner Lindsey, only base plot
// Slice 3 (Bible E6-E8). A Hallow watches from a safe distance behind town:
// a sighting, not a fight. WATCHER_SITE is 18.5 m clear of every footprint.
export const WATCHER_SITE = Object.freeze({ x: TOWN_SITE.x - 40, y: TOWN_SITE.y + 45 });
export const WATCHER_RADIUS = 90; // sighting fires when Eli is in town
export const WATCHER_SHOW_SECS = 8; // stands still, then leaves
// Sighting card. No chase, no damage, fires once (hallowWatcherSeen saved).
export const WATCHER_CARD = Object.freeze({
  title: 'TOWN EDGE · A HALLOW WATCHING',
  line: 'It watches. It does not follow.',
  body: 'A Hallow stands still behind town, far off, eyes on Eli. It does not chase and does not call. Then it is walking away.',
  objective: 'A Hallow watched from the town edge — no chase',
});
export const HALLOW_SIGHTING_LINE = 'A Hallow watches from a safe distance behind town. It does not chase. Then it leaves.';
// Named council seats (Bible): each line names the job, so the town feels
// staffed. Della, the council and the letter hand-over all stay optional.
export const COUNCIL_ROLES = Object.freeze([
  Object.freeze({ id: 'npc-may-doss', name: 'May Doss', job: 'pantry', role: 'food', line: 'May Doss runs the pantry. “Supper first. Rogersville eats tonight because of you.”' }),
  Object.freeze({ id: 'npc-curtis-hale', name: 'Curtis Hale', job: 'patrols', role: 'patrols', line: 'Curtis Hale runs the patrols. “We walked the ditch with you. Waterloo stranger saved our street.”' }),
  Object.freeze({ id: 'npc-leon-ward', name: 'Leon Ward', job: 'pumps', role: 'power and water', line: 'Leon Ward runs the pumps. “Power and water hold as long as that generator does.”' }),
]);
export const COUNCIL_LINE = COUNCIL_ROLES.map((r) => r.line).join(' ');
export const COUNCIL_NOTICE_TITLE = 'TOWN HALL NOTICE · COUNCIL';
export const COUNCIL_NOTICE_LINE = 'Council notice on the Town Hall board: “Thank you, Waterloo stranger. The street held. The generator is cut — cut wires at the pump house.” The council itself is gone; the notice stays.';
// Slice 3 fallbacks: all in the world before they are needed, no money, no
// key, no unique item and no living friendly contact. The Shepherd note never
// names Sam and never mentions Ruth.
export const SABOTAGE_NOTE_TITLE = 'SHEPHERD NOTE · GENERATOR';
export const SABOTAGE_NOTE_LINE = 'Cut wires at the generator. A Shepherd note: “We cut the wires. Towns that talk draw them back. Stay quiet.”';
export const TRANSMITTER_NOTE_TITLE = 'TRANSMITTER CABINET · REPAIR NOTES';
export const TRANSMITTER_NOTE_LINE = 'Transmitter repair notes in the cabinet: “Panel first. Mast next. Town net comes back when the power does.” The tower still stands.';
export const CHALKBOARD_JOB_LINE = 'Chalkboard at the Last Stop: “Job — haul generator parts before dark. Ask nobody. The board speaks for the town.”';
// Silent interrogation: three solid in-world melee hits, or the hunter-beat
// dialogue choice, and he talks. Old saves without hunterHits start at 0.
export const HUNTER_BEAT_HITS = 3;
export const HUNTER_BREAK_LINE = 'More are coming. One week.';
// F3 (E5): the hunter reacts after each hit; the third hit breaks him.
export const HUNTER_HIT_LINES = Object.freeze([
  'First hit. He says nothing. His jaw tightens.',
  'Second hit. He flinches. \u201c\u2026\u201d Still nothing.',
  'Third hit. He breaks: \u201cMore are coming. A week, maybe less.\u201d',
]);
// Slice 2 (Bible E3-E5). One-week deadline never fails the player: at zero it
// records a soft Shepherd arrival and the beat chain keeps going.
export const WEEK_DAYS = 7;
export const WEEK_COUNTER_TITLE = 'ONE WEEK TO PREPARE';
export const HUNTER_OUTCOMES = Object.freeze(['none', 'caught', 'dead', 'escaped']);
export const LOST_HUNTER_STAGES = Object.freeze(['hunter-dead', 'hunter-escaped']);
export const AFTER_WEEK_STAGES = Object.freeze(['week', 'nathan', 'della', 'defend', 'council', 'power-out', 'power', 'home', 'early-done']);
export const EARLY_STAGES = Object.freeze(['help1', 'help2', 'investigate', 'trap', 'hunter-coming', 'caught', 'hunter-dead', 'hunter-escaped', 'town', 'silent', 'week', 'nathan', 'della', 'defend', 'council', 'power-out', 'power', 'home', 'early-done']);
// Fallback when the hunter dies or escapes (plan section 6, F6): the torn
// Shepherd slate and tracks at the trap, then a note at 1205 next morning.
// No money, no unique item, no living friendly contact is needed.
export const FALLBACK_LEAD_LINE = 'Torn Shepherd slate and tracks at the trap: “More are coming. One week.”';
export const FALLBACK_NOTE_LINE = 'Shepherd note at 1205: “More are coming. One week.”';
export const WEEK_UP_LINE = 'The week is up. Shepherds ride the ridge — no walls fall, no game over.';
export const FALLBACK_LINES = Object.freeze({
  'hunter-dead': 'The hunter is dead. A torn Shepherd slate and tracks lead away from the trap.',
  'hunter-escaped': 'The hunter broke free and ran. A torn Shepherd slate and tracks are left at the trap.',
  'fallback-lead': FALLBACK_LEAD_LINE,
  'fallback-note': FALLBACK_NOTE_LINE,
  'week-expired': WEEK_UP_LINE,
});
// Century overgrowth and dressing trees stay off these meeting pads so the
// animated cast, hunter trap, and Hallow street fight stay readable.
export const STORY_CLEARINGS = Object.freeze([
  Object.freeze({ x: HELP_SITE.x, y: HELP_SITE.y, mature: 16, brush: 7 }),
  Object.freeze({ x: HELP_SITE.x + 55, y: HELP_SITE.y + 18, mature: 12, brush: 5 }),
  Object.freeze({ x: TOWN_SITE.x, y: TOWN_SITE.y, mature: 16, brush: 7 }),
  Object.freeze({ x: NATHAN_SITE.x, y: NATHAN_SITE.y, mature: 14, brush: 6 }),
  Object.freeze({ x: DELLA_SITE.x, y: DELLA_SITE.y, mature: 14, brush: 6 }),
  Object.freeze({ x: GENERATOR_SITE.x, y: GENERATOR_SITE.y, mature: 12, brush: 5 }),
]);
export const EARLY_LINES = Object.freeze({
  help1: 'Bag radio, barely there through static: “…help…” Then nothing. Outskirts, not town.',
  help2: 'Again. Two days later, same broken voice: “…help…” Whoever it is, they are still out there.',
  investigate: 'Morning. Eli can reach that signal now. It has hung over him long enough.',
  trap: 'No victim. Fresh tracks, a radio on a loop, sightlines on the road — a trap for towns with power and comms. Eli sets his own.',
  'hunter-coming': 'Trap set. Hide nearby and wait — somebody is coming to check the bait.',
  caught: 'Snare snaps shut. Hunter caught alive. Walk him back to town — he follows you.',
  town: 'Town questions him. He stays silent.',
  silent: 'He stays silent. Walk up and beat him up until he talks.',
  week: 'He talks: more hunters are coming. Rogersville has one week to prepare. Find Nathan at the transmitter — give him Ruth\u2019s letter in person, or read the cabinet notes.',
  nathan: 'Nathan takes the letter. He still does not know Ruth is gone. “Della at the Last Stop decides who eats. Go meet her.”',
  della: 'Della Price looks Eli over — stranger from Waterloo. Then shouts outside: Hallows in the street!',
  defend: 'Hallows attack the town. Defend Rogersville together — swing at them! May Doss, Curtis Hale and Leon Ward fight beside Eli.',
  council: 'Street clear. The council thanks Eli first: May Doss (pantry), Curtis Hale (patrols) and Leon Ward (pumps) — “Waterloo stranger just saved our street.”',
  'power-out': 'Town lights die. Shepherd sabotage — cut wires at the generator. A Shepherd note: “We cut the wires. Towns that talk draw them back.” Restore power!',
  power: 'Generator coughs back. Street lights come on and stay on. Town is yours to help — but Eli lives outside it, on his own grid.',
  home: 'Back to 1205 Turner Lindsey — the only house plot. Make it home.',
  'early-done': '1205 is home, outside town, own grid. One week until more hunters. Prepare.',
  watching: 'A Hallow, close and still — watching Eli. Not chasing. Watching.',
  'hunter-dead': FALLBACK_LINES['hunter-dead'],
  'hunter-escaped': FALLBACK_LINES['hunter-escaped'],
});
export function advanceEarlyStory(state, ctx = {}) {
  const s = normalizeStoryState(state);
  const day = Math.max(1, Math.round(Number(ctx.day)) || 1);
  const prog = Number(ctx.progress) || 0;
  const near = (site, r) => Number.isFinite(ctx.x) && Math.hypot(ctx.x-site.x, ctx.y-site.y) <= r;
  const go = (early, extra={}, line) => ({ state:{...s,early,...extra}, event:early, line:line || EARLY_LINES[early] });
  // F1 day-1 order: arrival card, letter, board, 1205 claim, barricade, then
  // the broken radio call. It fires when the door is barricaded; dusk (0.75)
  // is the fail-forward fallback so a player who skips building still hears it.
  if (s.early==='none' && (ctx.barricaded || prog>=0.75)) return go('help1',{helpDay:day});
  // Fail-forward: riding to the outskirts after the first broken call still
  // opens the trap beat, so a waiting player is never stuck on dead air.
  if ((s.early==='help1' || s.early==='help2') && near(HELP_SITE,18)) return go('investigate');
  if (s.early==='help1' && day>=s.helpDay+2 && prog>=0.35) return go('help2');
  if (s.early==='help2' && day>=s.helpDay+3) return go('investigate');
  if (s.early==='investigate' && near(HELP_SITE,18)) return go('trap');
  if (s.early==='trap' && ctx.action==='set-trap' && near(HELP_SITE,8)) return go('hunter-coming');
  if (s.early==='hunter-coming' && ctx.action==='hunter-caught') return go('caught',{hunterOutcome:'caught'});
  // Slice 2: hunter dies or escapes -> torn Shepherd slate and tracks at the
  // trap, then a note at 1205 next morning. No money, item or NPC needed.
  if ((s.early==='hunter-coming' || s.early==='caught') && ctx.action==='hunter-killed') {
    return go('hunter-dead',{hunterOutcome:'dead', hunterLostDay:day, fallbackNoteDay:day+1, fallbackLead:false, fallbackNoteRead:false});
  }
  if ((s.early==='hunter-coming' || s.early==='caught') && ctx.action==='hunter-escaped') {
    return go('hunter-escaped',{hunterOutcome:'escaped', hunterLostDay:day, fallbackNoteDay:day+1, fallbackLead:false, fallbackNoteRead:false});
  }
  if (LOST_HUNTER_STAGES.includes(s.early) && !s.fallbackLead
      && ((ctx.action==='read-fallback' && near(HELP_SITE,8)) || near(HELP_SITE,5))) {
    return { state:{...s, fallbackLead:true}, event:'fallback-lead', line:FALLBACK_LEAD_LINE };
  }
  if (LOST_HUNTER_STAGES.includes(s.early) && s.fallbackLead
      && day>=s.fallbackNoteDay && near(HOME_SITE,14)) {
    return { state:{...s, early:'week', hunterDeadline:day+WEEK_DAYS, fallbackNoteRead:true, hunterHits:0, hunterAsk:'none'},
      event:'fallback-note', line:FALLBACK_NOTE_LINE };
  }
  if (s.early==='caught' && ctx.hunterNearTown) return go('town');
  if (s.early==='town' && ctx.action==='question') return go('silent');
  if (s.early==='silent' && ctx.action==='beat') return go('week',{hunterDeadline:day+WEEK_DAYS, hunterHits:HUNTER_BEAT_HITS});
  // Slice 3 (E6): first close Hallow sighting in town. A sighting only —
  // stands, watches, leaves. Fires once, saved in hallowWatcherSeen. Passive
  // ticks only, so an explicit Use action is never pre-empted.
  const idle = !ctx.action;
  if (['week','nathan','della'].includes(s.early) && !s.hallowWatcherSeen
      && idle && near(TOWN_SITE, WATCHER_RADIUS)) {
    return { state:{...s, hallowWatcherSeen:true}, event:'hallow-watcher', line:HALLOW_SIGHTING_LINE };
  }
  // E6: Nathan and the letter hand-over stay optional. A dead, hostile or
  // absent Nathan still leaves the transmitter repair notes in the cabinet.
  // No letter, no key, no money and no living contact are needed.
  if (s.early==='week' && ctx.action==='meet-nathan' && near(NATHAN_SITE,6)) return go('nathan',{letterHanded:true});
  if (s.early==='week' && ctx.action==='read-transmitter' && near(NATHAN_SITE,6)) {
    return go('nathan',{letterHanded:false, nathanReaction:'transmitter'}, TRANSMITTER_NOTE_LINE);
  }
  // E7: street fight. It starts whether or not Eli took Della's job: Use on
  // Della or the chalkboard at the Last Stop, or walk to the town square once
  // Nathan's beat is open. Council and Della may be dead, hostile or unmet.
  if (['week','nathan'].includes(s.early) && ctx.action==='read-chalkboard' && near(DELLA_SITE,6)) {
    return go('della',{dellaJob:'board'}, CHALKBOARD_JOB_LINE);
  }
  if (['week','nathan'].includes(s.early) && ctx.action==='meet-della' && near(DELLA_SITE,6)) return go('della');
  if (s.early==='nathan' && idle && near(TOWN_SITE,22)) return go('defend');
  if (s.early==='della') return go('defend');
  if (s.early==='defend' && ctx.action==='defended') return go('council');
  // E7 council stays optional: talk, read the board notice, or go straight to
  // the cut wires at the generator and skip the council entirely.
  if (s.early==='council' && ctx.action==='talk-council' && near(TOWN_SITE,8)) return go('power-out',{sabotageNoteRead:true});
  if (s.early==='council' && ctx.action==='read-council-notice' && near(TOWN_SITE,8)) {
    return go('power-out',{councilPledge:'notice', sabotageNoteRead:true}, COUNCIL_NOTICE_LINE);
  }
  if (s.early==='council' && near(GENERATOR_SITE,8) && (idle || ctx.action==='inspect-generator')) {
    return go('power-out',{councilPledge:'notice', sabotageNoteRead:true});
  }
  // E7 power: cut wires visible at the generator; the Shepherd note says the
  // Shepherds cut them. Repair needs no parts, no money, no living contact.
  if (s.early==='power-out' && ctx.action==='read-sabotage-note' && near(GENERATOR_SITE,8)) {
    return { state:{...s, sabotageNoteRead:true}, event:'sabotage-note', line:SABOTAGE_NOTE_LINE };
  }
  if (s.early==='power-out' && ctx.action==='repair-power' && near(GENERATOR_SITE,8)) {
    return go('power',{powerRestored:true, sabotageNoteRead:true});
  }
  if (s.early==='power') return go('home');
  if (s.early==='home' && ctx.action==='make-home' && near(HOME_SITE,14)) return go('early-done');
  // Soft deadline: one week after the confession the Shepherds arrive. Never a
  // fail state; fires once, persists, and the beat chain keeps running.
  if (AFTER_WEEK_STAGES.includes(s.early) && s.hunterDeadline>0 && !s.weekExpired && day>=s.hunterDeadline) {
    return { state:{...s, weekExpired:true, weekExpiredDay:day}, event:'week-expired', line:WEEK_UP_LINE };
  }
  return { state:s, event:null, line:null };
}
// Slice 2 HUD counter: visible days left, or the soft "Shepherds here" state.
// Null outside the one-week window so old saves never show a stray counter.
export function weekLeft(state, day=1) {
  const s=normalizeStoryState(state);
  const d=Math.max(1, Math.round(Number(day))||1);
  if (!(s.hunterDeadline>0) || !AFTER_WEEK_STAGES.includes(s.early)) return null;
  return Math.max(0, s.hunterDeadline - d);
}
export function weekCounter(state, day=1) {
  const left=weekLeft(state, day);
  if (left===null) return null;
  const s=normalizeStoryState(state);
  const up=!!s.weekExpired || left<=0;
  const value=up ? 'SHEPHERDS HERE' : (left + (left===1 ? ' DAY LEFT' : ' DAYS LEFT'));
  return {
    title: WEEK_COUNTER_TITLE,
    value,
    daysLeft: left,
    expired: up,
    noFail: true,
    text: up ? 'ONE WEEK UP · SHEPHERDS HERE' : ('ONE WEEK · ' + left + (left===1 ? ' DAY LEFT' : ' DAYS LEFT')),
  };
}
// Save-beat label for slices 2+3 (each beat change persists profile.flags.story).
export function storySaveBeat(state) {
  const s=normalizeStoryState(state);
  return ({ help2:'help2', investigate:'investigate', trap:'investigate', 'hunter-coming':'trap-set', caught:'hunter-caught',
    'hunter-dead':'hunter-dead', 'hunter-escaped':'hunter-escaped', town:'town', silent:'silent', week:'talk',
    nathan:'transmitter', della:'last-stop', defend:'street-fight', council:'council-thanks',
    'power-out':'power-out', power:'town-power', home:'home-1205', 'early-done':'home-claimed' })[s.early] || null;
}
// Slice 3 save-beat label for beat events that keep the current stage.
export function storyEventBeat(event) {
  return ({ 'hallow-watcher':'hallow-sighting', 'sabotage-note':'sabotage-note' })[event] || null;
}
export function earlyObjective(state, day=1) {
  const s=normalizeStoryState(state);
  const dd=Math.max(1, Math.round(Number(day))||1);
  const lost=!s.fallbackLead ? 'Read the Shepherd slate and tracks at the trap'
    : (dd>=s.fallbackNoteDay ? 'Read the Shepherd note at 1205' : 'Note at 1205 in the morning — Shepherd warning');
  const up=s.weekExpired || (s.hunterDeadline>0 && dd>=s.hunterDeadline);
  const week=up ? 'Week is up — Shepherds here. Give Ruth\u2019s letter to Nathan'
    : 'Give Ruth\u2019s letter to Nathan at the transmitter ('+Math.max(0,s.hunterDeadline-dd)+' days left)';
  return { help1:'Broken “help” — outskirts. Ride out or wait',
    help2:'“Help” again — outskirts, or wait until morning',
    investigate:'Investigate the “help” signal — outskirts',
    trap:'Set your own trap at the radio bait',
    'hunter-coming':'Wait by your trap — hunter coming',
    caught:'Escort the hunter to town — he follows',
    'hunter-dead':lost, 'hunter-escaped':lost,
    town:'Question the hunter',
    silent:'Beat him up — make him talk',
    week,
    nathan:'Last Stop street — Della, the chalkboard, or the square',
    della:'Hallows in the street!',
    defend:'Defend the town — swing at the Hallows!',
    council:'Talk to the council — or check the cut wires',
    'power-out':'Restore town power at the generator',
    power:'Head home to 1205',
    home:'Make 1205 Turner Lindsey home — own grid',
    'early-done':up ? 'Shepherds are here. Prepare 1205'
      : 'Prepare 1205 — more hunters in '+Math.max(0,s.hunterDeadline-dd)+' days',
  }[s.early] || null;
}

export function earlyTarget(state, day=1){const s=normalizeStoryState(state);
 const dd=Math.max(1, Math.round(Number(day))||1);
 return s.early==='help1'||s.early==='help2'||s.early==='investigate'||s.early==='trap'||s.early==='hunter-coming'?HELP_SITE:
 (s.early==='hunter-dead'||s.early==='hunter-escaped') ? (s.fallbackLead && dd>=s.fallbackNoteDay ? HOME_SITE : HELP_SITE) :
 s.early==='caught'||s.early==='town'||s.early==='silent'||s.early==='council'?TOWN_SITE:
 s.early==='week'?NATHAN_SITE:s.early==='nathan'?DELLA_SITE:
 s.early==='power-out'?GENERATOR_SITE:
 s.early==='power'||s.early==='home'?HOME_SITE:null;}

// NPC dialogue (in-world, not pause reading): walk up, Use, choose.
// Every choice fail-forwards the mission; choices change trust/job state.
export const NPC_DIALOGUES = Object.freeze({
  hunter: Object.freeze({ name:'Captured hunter', stage:'town', action:'question',
    prompt:'He stares at the dirt. The town waits behind Eli. What does Eli ask first?',
    choices:Object.freeze([
      Object.freeze({id:'sent',label:'“Who sent you?”',reply:'Nothing. A slow smile, then silence. He is trained for this.',trust:-1}),
      Object.freeze({id:'coming',label:'“How many more are coming?”',reply:'His eyes flick to the road — just once. Then silence.',trust:0}),
      Object.freeze({id:'power',label:'“You fish for towns with power. Why?”',reply:'“…” His jaw tightens. That one landed. Still no words.',trust:1}),
    ])}),
  'hunter-beat': Object.freeze({ name:'Captured hunter', stage:'silent', action:'beat',
    prompt:'Silent. The council does not stop Eli. How does he make him talk?',
    choices:Object.freeze([
      Object.freeze({id:'beat',label:'Beat him up — make him talk',reply:'It does not take long after that. “More are coming. A week, maybe less.”',trust:-2}),
      Object.freeze({id:'beat-ask',label:'Beat him, then ask again',reply:'Between breaths: “A week. More hunters. That is all I know.”',trust:-2}),
      Object.freeze({id:'water-then-beat',label:'Offer water — then beat him anyway',reply:'He drinks, laughs once, and the beating changes his mind. “One week. They are coming.”',trust:-1}),
    ])}),
  nathan: Object.freeze({ name:'Nathan Bell', stage:'week', action:'meet-nathan',
    prompt:'Nathan looks up from the transmitter. “You are the voice on the radio.” Eli holds out Ruth\u2019s letter.',
    choices:Object.freeze([
      Object.freeze({id:'mama',label:'“Your mama sent me.”',reply:'Nathan takes it like it might break. Reads standing up. “…She still writes like I am twelve.” He does not know. Eli still cannot say it.',trust:2}),
      Object.freeze({id:'silent',label:'Hand it over. Say nothing.',reply:'Nathan reads. Looks at the crest on Eli\u2019s board. “Moon and tree. Mama mentioned that board.”',trust:1}),
      Object.freeze({id:'transmitter',label:'“Letter first. Then show me the transmitter.”',reply:'He reads twice, folds it careful. “Transmitter, then. But Della at the Last Stop decides who eats — meet her first.”',trust:1}),
    ])}),
  della: Object.freeze({ name:'Della Price — Last Stop', stage:'nathan', action:'meet-della',
    prompt:'Della looks Eli over. “Waterloo stranger. Nathan vouched, so you eat. I have a chalkboard job if you want town trust: haul generator parts before dark.”',
    choices:Object.freeze([
      Object.freeze({id:'accepted',label:'Take the job',reply:'“Good. Parts are marked on the board. Do that and Rogersville owes you supper.” Della trusts Eli a little more.',trust:2}),
      Object.freeze({id:'asked-pay',label:'“What does it pay?”',reply:'“Supper, chits, and nobody shooting at you. Take it or leave it.” The job stays on the board.',trust:0}),
      Object.freeze({id:'declined',label:'“Not today.”',reply:'“Suit yourself, stranger.” Della shrugs — then shouts from outside cut her off.',trust:-1}),
    ])}),
  council: Object.freeze({ name:'Rogersville council — May Doss, Curtis Hale, Leon Ward', stage:'council', action:'talk-council',
    prompt:'The council thanks Eli first, in front of the street he just defended. ' + COUNCIL_LINE + ' “What do you need?”',
    choices:Object.freeze([
      Object.freeze({id:'thanks',label:'“Just a place outside town. 1205.”',reply:'“1205 is yours. Own grid, own rules. Town will remember this.” Council trust rises.',trust:2}),
      Object.freeze({id:'warn',label:'“Warn everyone: hunters in a week.”',reply:'Faces harden. “Then we prepare together. You brought us the warning and the prisoner.”',trust:2}),
      Object.freeze({id:'work',label:'“Put me to work. I earn my keep.”',reply:'“Della\u2019s board, Nathan\u2019s transmitter, and our thanks. Start anywhere.”',trust:1}),
    ])}),
});
export function npcDialogueFor(state){
  const s=normalizeStoryState(state);
  return Object.entries(NPC_DIALOGUES).find(([,d])=>d.stage===s.early)?.[0]||null;
}
export function applyNpcDialogue(state,npcId,choiceId,ctx={}){
  const s=normalizeStoryState(state); const d=NPC_DIALOGUES[npcId];
  const c=d?.choices.find(x=>x.id===choiceId);
  if(!d||!c||s.early!==d.stage) return {state:s,choice:null,event:null,reply:null};
  const extra={};
  if(npcId==='hunter'||npcId==='hunter-beat'){extra.trustHunter=Math.max(-5,Math.min(5,s.trustHunter+c.trust));extra.hunterAsk=c.id;}
  if(npcId==='nathan'){extra.trustNathan=Math.max(-5,Math.min(5,s.trustNathan+c.trust));extra.nathanReaction=c.id;}
  if(npcId==='della'){extra.trustDella=Math.max(-5,Math.min(5,s.trustDella+c.trust));extra.dellaJob=c.id;}
  if(npcId==='council'){extra.trustCouncil=Math.max(-5,Math.min(5,s.trustCouncil+c.trust));extra.councilPledge=c.id;}
  if(npcId==='hunter-beat'){
    // F3 (E5): each hit gets its own line; only the third hit breaks him.
    const hits=Math.min(HUNTER_BEAT_HITS,(s.hunterHits||0)+1);
    extra.hunterHits=hits; extra.hunterAsk=c.id;
    if(hits<HUNTER_BEAT_HITS){
      return {state:{...s,...extra},choice:c,event:null,line:null,reply:HUNTER_HIT_LINES[hits-1],hit:hits,hitsLeft:HUNTER_BEAT_HITS-hits};
    }
  }
  const r=advanceEarlyStory({...s,...extra},{...ctx,action:d.action});
  return {state:r.state,choice:c,event:r.event,line:r.line,reply:c.reply};
}

// Physical melee on the tied hunter during silent. Each solid hit counts;
// the third hit (or the hunter-beat dialogue choice) advances silent -> week.
export function applyHunterMeleeHit(state, ctx = {}) {
  const s = normalizeStoryState(state);
  if (s.early !== 'silent') {
    return { state: s, event: null, line: null, hits: s.hunterHits, broke: false, reply: null };
  }
  const hits = Math.min(HUNTER_BEAT_HITS, s.hunterHits + 1);
  if (hits >= HUNTER_BEAT_HITS) {
    const r = advanceEarlyStory({
      ...s,
      hunterHits: hits,
      hunterAsk: s.hunterAsk === 'none' ? 'beat' : s.hunterAsk,
      trustHunter: Math.max(-5, s.trustHunter - 2),
    }, { ...ctx, action: 'beat' });
    return {
      state: r.state,
      event: r.event,
      line: HUNTER_BREAK_LINE,
      hits,
      broke: true,
      reply: 'He breaks. “More are coming. One week.”',
    };
  }
  const line = hits === 1
    ? 'He takes the hit and stays silent. (1/' + HUNTER_BEAT_HITS + ')'
    : 'He staggers. Still silent. (' + hits + '/' + HUNTER_BEAT_HITS + ')';
  return {
    state: { ...s, hunterHits: hits },
    event: 'hunter-hit',
    line,
    hits,
    broke: false,
    reply: null,
  };
}

// Slice 2 fail-forward walker (node): plays the whole early trap-to-warning
// chain under combined failures. Debug only sets the failure context; the
// route itself is played through the normal pure functions.
// Combined failures in every case: 0 chits, no car, empty pack, wanted 5,
// every important NPC dead (no living friendly contact, no hostile helper).
export const SLICE2_WALKER_FAILURES = Object.freeze({
  chits: 0, money: 0, car: false, items: Object.freeze([]), keys: Object.freeze([]),
  wanted: 5,
  deadContacts: Object.freeze(['npc-nathan','npc-della','npc-may-doss','npc-curtis-hale','npc-leon-ward','npc-red-hollis','npc-sam','npc-vernon-pike','npc-hunter']),
  hostileContacts: Object.freeze([]),
});
export function walkSlice2FailForward(opts = {}) {
  const outcome = ['caught', 'dead', 'escaped'].includes(opts.outcome) ? opts.outcome : 'dead';
  const rideEarly = opts.waitForSecond === false; // true: ride outside after help1
  const failures = SLICE2_WALKER_FAILURES;
  const steps = [];
  const mismatches = [];
  let s = normalizeStoryState(defaultStoryState());
  const push = (name, day, r, expectStage) => {
    const ev = r && r.event !== undefined ? r.event : null;
    steps.push({ step: name, day, event: ev, early: r && r.state ? r.state.early : s.early });
    if (r && r.state) s = r.state;
    if (expectStage && s.early !== expectStage) mismatches.push(name + ': early=' + s.early + ', expected ' + expectStage);
    if (r && r.event === null && expectStage !== false) mismatches.push(name + ': no event');
    return r;
  };
  // Beat 1: first broken "help" at 0.5 of Day 1.
  push('help1', 1, advanceEarlyStory(s, { day: 1, progress: 0.5, barricaded: true }), 'help1');
  // Beat 2: wait two days for the second call, or ride to HELP_SITE now.
  let day = 1;
  if (rideEarly) {
    push('ride-help-site', 1, advanceEarlyStory(s, { day: 1, x: HELP_SITE.x, y: HELP_SITE.y }), 'investigate');
    day = 1;
  } else {
    push('wait-day2', 2, advanceEarlyStory(s, { day: 2, progress: 0.5 }), false);
    day = 3;
    push('help2', 3, advanceEarlyStory(s, { day: 3, progress: 0.4 }), 'help2');
    day = 4;
    push('next-morning', day, advanceEarlyStory(s, { day, progress: 0.1 }), 'investigate');
  }
  // Beat 3: ride to the outskirts (HELP_SITE 420, -980); trap, set the snare.
  const help = { x: HELP_SITE.x, y: HELP_SITE.y };
  if (!rideEarly) push('investigate-site', day, advanceEarlyStory(s, { day, ...help }), 'trap');
  else push('investigate-site', day, advanceEarlyStory(s, { day, ...help }), 'trap');
  push('trap-set', day, advanceEarlyStory(s, { day, ...help, action: 'set-trap' }), 'hunter-coming');
  // Beat 4: hunter caught, killed or escaped.
  if (outcome === 'caught') {
    push('hunter-caught', day, advanceEarlyStory(s, { day, action: 'hunter-caught' }), 'caught');
    push('escort-to-town', day, advanceEarlyStory(s, { day, hunterNearTown: true }), 'town');
    const q = applyNpcDialogue(s, 'hunter', 'power', { day, ...help });
    steps.push({ step: 'town-question', day, event: q.event, early: q.state.early });
    s = q.state;
    if (s.early !== 'silent') mismatches.push('town-question: early=' + s.early);
    // Beat 5: make him talk (three melee hits).
    for (let i = 1; i <= HUNTER_BEAT_HITS; i++) {
      const r = applyHunterMeleeHit(s, { day, ...help });
      steps.push({ step: 'melee-' + i, day, event: r.event, early: r.state.early, hit: r.hits, broke: !!r.broke });
      s = r.state;
    }
    if (s.early !== 'week') mismatches.push('melee-fight: early=' + s.early);
  } else {
    const action = outcome === 'dead' ? 'hunter-killed' : 'hunter-escaped';
    const lostStage = outcome === 'dead' ? 'hunter-dead' : 'hunter-escaped';
    push(outcome === 'dead' ? 'hunter-dead' : 'hunter-escaped', day, advanceEarlyStory(s, { day, action }), lostStage);
    push('slate-and-tracks', day, advanceEarlyStory(s, { day, ...help, action: 'read-fallback' }), lostStage);
    // Same day at 1205: no note yet.
    const sameDay = advanceEarlyStory(s, { day, x: HOME_SITE.x, y: HOME_SITE.y });
    steps.push({ step: 'note-same-day', day, event: sameDay.event, early: sameDay.state.early });
    if (sameDay.event !== null || sameDay.state.early !== lostStage) mismatches.push('note arrived too early');
    // Next morning: the Shepherd note at 1205 advances to week.
    day += 1;
    const note = advanceEarlyStory(s, { day, x: HOME_SITE.x, y: HOME_SITE.y });
    steps.push({ step: 'note-next-morning', day, event: note.event, early: note.state.early });
    s = note.state;
    if (note.event !== 'fallback-note' || s.early !== 'week') mismatches.push('fallback note did not advance to week');
  }
  const discoveryLine = s.early === 'week'
    ? (outcome === 'caught' ? HUNTER_BREAK_LINE : FALLBACK_NOTE_LINE) : null;
  const weekDay = day;
  const counter = weekCounter(s, weekDay);
  const ok = mismatches.length === 0
    && s.early === 'week'
    && s.hunterDeadline === weekDay + WEEK_DAYS
    && !!discoveryLine && discoveryLine.includes(HUNTER_BREAK_LINE)
    && !!counter && counter.daysLeft === WEEK_DAYS && counter.value.includes('7 DAYS LEFT')
    && storySaveBeat(s) === 'talk'
    && failures.chits === 0 && failures.car === false && failures.deadContacts.length >= 8;
  return {
    ok, outcome, route: rideEarly ? 'ride-early' : 'wait-two-days',
    failures: { chits: failures.chits, car: failures.car, npcs: 'all-dead', wanted: failures.wanted },
    discovery: { required: HUNTER_BREAK_LINE, line: discoveryLine, daysLeft: counter ? counter.daysLeft : null, counter: counter ? counter.value : null },
    state: s, steps, mismatches, beat: storySaveBeat(s),
  };
}
export function walkSlice2AllCases() {
  const out = [];
  for (const outcome of ['dead', 'escaped', 'caught']) {
    for (const waitForSecond of [true, false]) out.push(walkSlice2FailForward({ outcome, waitForSecond }));
  }
  return out;
}

// Slice 3 fail-forward walker (node): plays the town / Hallow / power / 1205
// chain under combined failures. Debug only sets the failure context BEFORE
// the slice; every step is played through the normal pure functions.
// Combined failures in every case: Della dead or hostile, all three council
// members dead or hostile, Nathan dead or hostile, wanted 5, 0 chits, no car,
// empty pack, no letter. Route 'transmitter' reads the cabinet notes; route
// 'chalkboard' skips the letter hand-over and reads the Last Stop board.
export const SLICE3_WALKER_FAILURES = Object.freeze({
  chits: 0, money: 0, car: false, items: Object.freeze([]), keys: Object.freeze([]),
  wanted: 5, letter: false,
  deadContacts: Object.freeze(['npc-nathan','npc-della','npc-may-doss','npc-curtis-hale','npc-leon-ward','npc-red-hollis','npc-sam','npc-vernon-pike','npc-hunter']),
  hostileContacts: Object.freeze(['npc-della','npc-may-doss','npc-curtis-hale','npc-leon-ward']),
});
export function walkSlice3FailForward(opts = {}) {
  const route = opts.route === 'chalkboard' ? 'chalkboard' : 'transmitter';
  const della = opts.della === 'hostile' ? 'hostile' : 'dead';
  const council = opts.council === 'hostile' ? 'hostile' : 'dead';
  const failures = SLICE3_WALKER_FAILURES;
  const steps = [];
  const mismatches = [];
  let day = 2;
  // Debug only: start where the slice 2 fallback lands (week, one week left).
  let s = normalizeStoryState({
    ...defaultStoryState(), early: 'week', hunterDeadline: day + WEEK_DAYS,
    hunterOutcome: 'dead', fallbackLead: true, fallbackNoteRead: true,
    letterRead: false, letterHanded: false, hallowWatcherSeen: false,
    dellaJob: 'none', councilPledge: 'none', sabotageNoteRead: false, powerRestored: false,
  });
  const push = (name, r, expectStage) => {
    const ev = r && r.event !== undefined ? r.event : null;
    steps.push({ step: name, day, event: ev, early: r && r.state ? r.state.early : s.early });
    if (r && r.state) s = r.state;
    if (expectStage && s.early !== expectStage) mismatches.push(name + ': early=' + s.early + ', expected ' + expectStage);
    if (expectStage !== false && r && r.event === null) mismatches.push(name + ': no event');
    return r;
  };
  const town = { x: TOWN_SITE.x, y: TOWN_SITE.y };
  const nathan = { x: NATHAN_SITE.x, y: NATHAN_SITE.y };
  const dellaSite = { x: DELLA_SITE.x, y: DELLA_SITE.y };
  const gen = { x: GENERATOR_SITE.x, y: GENERATOR_SITE.y };
  const home = { x: HOME_SITE.x, y: HOME_SITE.y };
  // Beat 1: Hallow watcher in town. Fires once, passive, no chase.
  push('hallow-watcher', advanceEarlyStory(s, { day, ...town }), 'week');
  if (!s.hallowWatcherSeen) mismatches.push('hallow-watcher flag not saved');
  const again = advanceEarlyStory(s, { day, x: TOWN_SITE.x + 60, y: TOWN_SITE.y, ...gen });
  steps.push({ step: 'watcher-once', day, event: again.event, early: again.state.early });
  if (again.event === 'hallow-watcher' || again.event !== null) mismatches.push('watcher fired again or stray event: ' + again.event);
  // Beat 2: transmitter notes (no letter hand-over) or the Last Stop chalkboard.
  if (route === 'transmitter') {
    push('read-transmitter-notes', advanceEarlyStory(s, { day, ...nathan, action: 'read-transmitter' }), 'nathan');
    if (s.letterHanded !== false) mismatches.push('transmitter fallback must not hand the letter over');
    if (s.nathanReaction !== 'transmitter') mismatches.push('transmitter fallback reaction');
    // Beat 3: street fight opens at the town square with no Della and no job.
    push('street-fight', advanceEarlyStory(s, { day, ...town }), 'defend');
  } else {
    push('read-chalkboard-job', advanceEarlyStory(s, { day, ...dellaSite, action: 'read-chalkboard' }), 'della');
    if (s.dellaJob !== 'board') mismatches.push('chalkboard job not recorded: ' + s.dellaJob);
    if (s.letterHanded !== false) mismatches.push('chalkboard route must not hand the letter over');
    push('street-fight', advanceEarlyStory(s, { day, ...dellaSite }), 'defend');
  }
  push('defended', advanceEarlyStory(s, { day, action: 'defended' }), 'council');
  // Beat 4: council thanks. Dead council -> board notice; hostile council ->
  // skip the council at the cut wires (no friendly talk at all).
  if (council === 'dead') {
    push('council-notice', advanceEarlyStory(s, { day, ...town, action: 'read-council-notice' }), 'power-out');
    if (s.councilPledge !== 'notice') mismatches.push('council notice pledge');
  } else {
    push('inspect-cut-wires', advanceEarlyStory(s, { day, ...gen }), 'power-out');
    if (s.councilPledge !== 'notice') mismatches.push('generator skip pledge');
  }
  // Beat 5: Shepherd sabotage note and free repair. Visible power state saved.
  const note = advanceEarlyStory(s, { day, ...gen, action: 'read-sabotage-note' });
  steps.push({ step: 'read-sabotage-note', day, event: note.event, early: note.state.early });
  s = note.state;
  if (note.event !== 'sabotage-note' || note.line !== SABOTAGE_NOTE_LINE) mismatches.push('sabotage note did not read');
  if (/\bsam\b/i.test(note.line) || /ruth|dead|died/i.test(note.line)) mismatches.push('sabotage note leaks Sam or Ruth');
  push('repair-power', advanceEarlyStory(s, { day, ...gen, action: 'repair-power' }), 'power');
  if (!s.powerRestored) mismatches.push('powerRestored not saved');
  push('head-home', advanceEarlyStory(s, { day }), 'home');
  if (earlyTarget(s, day) !== HOME_SITE) mismatches.push('home target not 1205');
  push('make-1205-home', advanceEarlyStory(s, { day, ...home, action: 'make-home' }), 'early-done');
  if (!s.powerRestored) mismatches.push('powerRestored lost after home');
  // Save round trip: JSON copy + normalize keeps the same beat and power.
  const back = normalizeStoryState(JSON.parse(JSON.stringify(s)));
  if (back.early !== 'early-done' || back.powerRestored !== true || back.letterHanded !== false
      || back.hallowWatcherSeen !== true) mismatches.push('reload lost a slice 3 flag');
  const ok = mismatches.length === 0 && s.early === 'early-done' && s.powerRestored === true
    && failures.chits === 0 && failures.letter === false && !!storySaveBeat(s);
  return {
    ok, route, della, council,
    failures: { chits: failures.chits, wanted: failures.wanted, della, council, nathan: 'dead', letter: failures.letter, npcs: 'dead-or-hostile' },
    beat: storySaveBeat(s), eventBeats: steps.filter((x) => ['hallow-watcher','sabotage-note'].includes(x.event)).map((x) => x.event + '=' + storyEventBeat(x.event)),
    midReady: s.early === 'early-done', state: s, steps, mismatches,
  };
}
export function walkSlice3AllCases() {
  const out = [];
  for (const route of ['transmitter', 'chalkboard']) {
    for (const council of ['dead', 'hostile']) out.push(walkSlice3FailForward({ route, council, della: council === 'dead' ? 'dead' : 'hostile' }));
  }
  return out;
}
