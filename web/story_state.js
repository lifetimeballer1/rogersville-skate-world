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
    early: 'none', // none|help1|help2|investigate|trap|hunter-coming|caught|town|silent|week|nathan|della|defend|council|power-out|power|home|early-done
    helpDay: 0, hunterDeadline: 0, hallowWatched: false,
    trustNathan: 0, trustDella: 0, trustCouncil: 0, trustHunter: 0,
    dellaJob: 'none', nathanReaction: 'none', hunterAsk: 'none', councilPledge: 'none',
    hunterHits: 0, // solid melee hits on the silent captured hunter; 3 breaks him
  };
}

export function normalizeStoryState(raw) {
  const d = defaultStoryState();
  const src = raw && typeof raw === 'object' ? raw : {};
  return {
    v: 1,
    letterRead: !!src.letterRead,
    arrivalSeen: src.arrivalSeen === undefined ? false : !!src.arrivalSeen,
    toldNathan: TOLD.has(src.toldNathan) ? src.toldNathan : d.toldNathan,
    nathanContact: ['none', 'pending', 'done'].includes(src.nathanContact)
      ? src.nathanContact : d.nathanContact,
    samTrust: clampInt(src.samTrust, -10, 10),
    wanted: clampInt(src.wanted, 0, 5),
    early: ['none','help1','help2','investigate','trap','hunter-coming','caught','town','silent','week','nathan','della','defend','council','power-out','power','home','early-done'].includes(src.early)?src.early:'none',
    helpDay: clampInt(src.helpDay,0,999), hunterDeadline: clampInt(src.hunterDeadline,0,999),
    hallowWatched: !!src.hallowWatched,
    trustNathan: clampInt(src.trustNathan,-5,5), trustDella: clampInt(src.trustDella,-5,5),
    trustCouncil: clampInt(src.trustCouncil,-5,5), trustHunter: clampInt(src.trustHunter,-5,5),
    dellaJob: ['none','accepted','declined','asked-pay'].includes(src.dellaJob)?src.dellaJob:'none',
    nathanReaction: ['none','silent','mama','transmitter'].includes(src.nathanReaction)?src.nathanReaction:'none',
    hunterAsk: ['none','sent','coming','power','beat','beat-ask','water-then-beat'].includes(src.hunterAsk)?src.hunterAsk:'none',
    councilPledge: ['none','thanks','warn','work'].includes(src.councilPledge)?src.councilPledge:'none',
    hunterHits: clampInt(src.hunterHits, 0, HUNTER_BEAT_HITS),
  };
}

function clampInt(v, min, max) {
  const n = Math.round(Number(v));
  return Number.isFinite(n) ? Math.max(min, Math.min(max, n)) : 0;
}

// Sedan running is the radio gate. Old saves with the sedan already
// unlocked get the contact pending too — nobody misses Postage Due.
export function maybeOfferNathanContact(state, sedanUnlocked) {
  const s = normalizeStoryState(state);
  if (sedanUnlocked && s.toldNathan === 'unset' && s.nathanContact === 'none') {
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
const HELP_HEARD = new Set(['help1','help2','investigate','trap','hunter-coming','caught','town','silent','week','nathan','della','defend','council','power-out','power','home','early-done']);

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
  if (['help1','help2','investigate','trap','hunter-coming','caught','town','silent','week','nathan','della','defend','council','power-out','power','home','early-done'].includes(s.early)) return earlyObjective(s, day);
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
// Old offset (TOWN+34,+18) sat inside a downtown footprint. This pad is the
// nearest walkable transmitter ground so Nathan, the marker, and talk range agree.
export const NATHAN_SITE = Object.freeze({ x: TOWN_SITE.x + 34, y: TOWN_SITE.y + 6 });
export const DELLA_SITE = Object.freeze({ x: TOWN_SITE.x - 28, y: TOWN_SITE.y - 14 }); // Last Stop bar
export const GENERATOR_SITE = Object.freeze({ x: TOWN_SITE.x + 12, y: TOWN_SITE.y - 30 });
export const HOME_SITE = Object.freeze({ x: 154, y: -683 }); // 1205 Turner Lindsey, only base plot
// Silent interrogation: three solid in-world melee hits, or the hunter-beat
// dialogue choice, and he talks. Old saves without hunterHits start at 0.
export const HUNTER_BEAT_HITS = 3;
export const HUNTER_BREAK_LINE = 'More are coming. One week.';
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
  week: 'He talks: more hunters are coming. Rogersville has one week to prepare. Find Nathan at the transmitter — give him Ruth\u2019s letter in person.',
  nathan: 'Nathan takes the letter. He still does not know Ruth is gone. “Della at the Last Stop decides who eats. Go meet her.”',
  della: 'Della Price looks Eli over — stranger from Waterloo. Then shouts outside: Hallows in the street!',
  defend: 'Hallows attack the town. Defend Rogersville together — swing at them!',
  council: 'Street clear. The council thanks Eli first: “Waterloo stranger just saved our street.”',
  'power-out': 'Town lights die. Shepherd sabotage — cut wires at the generator. Restore power!',
  power: 'Generator coughs back. Lights return. Town is yours to help — but Eli lives outside it, on his own grid.',
  home: 'Back to 1205 Turner Lindsey — the only house plot. Make it home.',
  'early-done': '1205 is home, outside town, own grid. One week until more hunters. Prepare.',
  watching: 'A Hallow, close and still — watching Eli. Not chasing. Watching.',
});
export function advanceEarlyStory(state, ctx = {}) {
  const s = normalizeStoryState(state);
  const day = Math.max(1, Math.round(Number(ctx.day)) || 1);
  const prog = Number(ctx.progress) || 0;
  const near = (site, r) => Number.isFinite(ctx.x) && Math.hypot(ctx.x-site.x, ctx.y-site.y) <= r;
  const go = (early, extra={}) => ({ state:{...s,early,...extra}, event:early, line:EARLY_LINES[early] });
  if (s.early==='none' && prog>=0.5) return go('help1',{helpDay:day});
  // Fail-forward: riding to the outskirts after the first broken call still
  // opens the trap beat, so a waiting player is never stuck on dead air.
  if ((s.early==='help1' || s.early==='help2') && near(HELP_SITE,18)) return go('investigate');
  if (s.early==='help1' && day>=s.helpDay+2 && prog>=0.35) return go('help2');
  if (s.early==='help2' && day>=s.helpDay+3) return go('investigate');
  if (s.early==='investigate' && near(HELP_SITE,18)) return go('trap');
  if (s.early==='trap' && ctx.action==='set-trap' && near(HELP_SITE,8)) return go('hunter-coming');
  if (s.early==='hunter-coming' && ctx.action==='hunter-caught') return go('caught');
  if (s.early==='caught' && ctx.hunterNearTown) return go('town');
  if (s.early==='town' && ctx.action==='question') return go('silent');
  if (s.early==='silent' && ctx.action==='beat') return go('week',{hunterDeadline:day+7, hunterHits:HUNTER_BEAT_HITS});
  if (s.early==='week' && ctx.action==='meet-nathan' && near(NATHAN_SITE,6)) return go('nathan');
  if (s.early==='nathan' && ctx.action==='meet-della' && near(DELLA_SITE,6)) return go('della');
  if (s.early==='della') return go('defend');
  if (s.early==='defend' && ctx.action==='defended') return go('council');
  if (s.early==='council' && ctx.action==='talk-council' && near(TOWN_SITE,8)) return go('power-out');
  if (s.early==='power-out' && ctx.action==='repair-power' && near(GENERATOR_SITE,6)) return go('power');
  if (s.early==='power') return go('home');
  if (s.early==='home' && ctx.action==='make-home' && near(HOME_SITE,14)) return go('early-done');
  return { state:s, event:null, line:null };
}
export function earlyObjective(state, day=1) {
  const s=normalizeStoryState(state);
  return { help1:'Broken “help” — outskirts. Ride out or wait',
    help2:'“Help” again — outskirts, or wait until morning',
    investigate:'Investigate the “help” signal — outskirts',
    trap:'Set your own trap at the radio bait',
    'hunter-coming':'Wait by your trap — hunter coming',
    caught:'Escort the hunter to town — he follows',
    town:'Question the hunter',
    silent:'Beat him up — make him talk',
    week:'Give Ruth\u2019s letter to Nathan at the transmitter ('+Math.max(0,s.hunterDeadline-day)+' days left)',
    nathan:'Meet Della at the Last Stop bar',
    della:'Hallows in the street!',
    defend:'Defend the town — swing at the Hallows!',
    council:'Talk to the council at Town Hall',
    'power-out':'Restore town power at the generator',
    power:'Head home to 1205',
    home:'Make 1205 Turner Lindsey home — own grid',
    'early-done':'Prepare 1205 — more hunters in '+Math.max(0,s.hunterDeadline-day)+' days',
  }[s.early] || null;
}

export function earlyTarget(state){const s=normalizeStoryState(state);
 return s.early==='help1'||s.early==='help2'||s.early==='investigate'||s.early==='trap'||s.early==='hunter-coming'?HELP_SITE:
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
  council: Object.freeze({ name:'Rogersville council', stage:'council', action:'talk-council',
    prompt:'The council thanks Eli first, in front of the street he just defended. “Waterloo stranger saved our street. What do you need?”',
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
  if(npcId==='hunter-beat') extra.hunterHits=HUNTER_BEAT_HITS;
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
