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
    toldNathan: 'unset', // unset | warm | guarded | silent
    nathanContact: 'none', // none | pending | done
    samTrust: 0, // defined now, used by the Shepherds/Sam arc later
    wanted: 0, // defined now, used by crime/wanted later
  };
}

export function normalizeStoryState(raw) {
  const d = defaultStoryState();
  const src = raw && typeof raw === 'object' ? raw : {};
  return {
    v: 1,
    letterRead: !!src.letterRead,
    toldNathan: TOLD.has(src.toldNathan) ? src.toldNathan : d.toldNathan,
    nathanContact: ['none', 'pending', 'done'].includes(src.nathanContact)
      ? src.nathanContact : d.nathanContact,
    samTrust: clampInt(src.samTrust, -10, 10),
    wanted: clampInt(src.wanted, 0, 5),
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

// Objective-line story text, or null when survival/guide owns the line.
// Only speaks after the sedan runs, so the first five minutes are frozen.
export function storyObjective(state, sedanUnlocked) {
  const s = normalizeStoryState(state);
  if (!sedanUnlocked) return null;
  if (s.nathanContact === 'pending') {
    return 'Bag radio crackles — Nathan? Pause to answer';
  }
  const choice = NATHAN_CHOICES.find((c) => c.id === s.toldNathan);
  return choice ? choice.objective : null;
}
