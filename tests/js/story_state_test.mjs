// Game Bible slices 1+2: Eli/letter/crest/Hallow + Postage Due radio choice.
// Run: node tests/js/story_state_test.mjs
import assert from 'node:assert';
import { readFileSync } from 'node:fs';
import {
  ELI, CREST_SVG, ELI_HOLDS_BACK, RUTH_LETTER, INTRO_LINES, TITLE_INTRO, NATHAN_CHOICES,
  defaultStoryState, normalizeStoryState, maybeOfferNathanContact,
  applyNathanChoice, storyObjective,
} from '../../web/story_state.js';

let n = 0;
const ok = (c, m) => { assert.ok(c, m); n++; };
const eq = (a, b, m) => { assert.deepStrictEqual(a, b, m); n++; };

// Slice 1 identity + crest (Tension: crescent moon with a tree)
eq(ELI.name, 'Eli Thadberry');
eq(ELI.crest, 'crescent moon with a tree');
eq(ELI.brand, 'bull horns down');
ok(ELI_HOLDS_BACK.includes('Ruth is gone'), 'Eli holds Ruth death back');
for (const c of NATHAN_CHOICES) ok(!/dead|gone|died/i.test(c.label), c.id + ' choice does not reveal Ruth death');
ok(CREST_SVG.includes('crescent moon with a tree'), 'crest svg labelled');
ok(INTRO_LINES.join(' ').includes('Eli Thadberry'), 'intro names Eli');
ok(INTRO_LINES.join(' ').includes('Nathan'), 'intro names Nathan');
ok(TITLE_INTRO.includes('1295 Turner Lindsey'), 'title keeps 1295 start');
ok(RUTH_LETTER.lines.join(' ').includes('moon and tree'), 'letter names crest');
ok(RUTH_LETTER.lines.join(' ').includes('transmitter'), 'letter seeds transmitter');

// Save migration: old saves (no story flags) default cleanly
eq(normalizeStoryState(undefined), defaultStoryState());
eq(normalizeStoryState(null), defaultStoryState());
eq(normalizeStoryState({ toldNathan: 'bogus', wanted: 99 }).toldNathan, 'unset');
eq(normalizeStoryState({ wanted: 99 }).wanted, 5);
eq(normalizeStoryState({ samTrust: -99 }).samTrust, -10);

// First five frozen: no story objective before the sedan runs
eq(storyObjective(defaultStoryState(), false), null);
eq(maybeOfferNathanContact(defaultStoryState(), false).nathanContact, 'none');

// Postage Due gate: sedan unlock (or old save already unlocked) -> pending
const pending = maybeOfferNathanContact(defaultStoryState(), true);
eq(pending.nathanContact, 'pending');
ok(storyObjective(pending, true).includes('Nathan'), 'pending objective names Nathan');

// Fail-forward: every choice, including silence, surfaces the lead
for (const c of NATHAN_CHOICES) {
  const r = applyNathanChoice(pending, c.id);
  eq(r.state.toldNathan, c.id);
  eq(r.state.nathanContact, 'done');
  ok(r.choice.objective.toLowerCase().includes('town'), c.id + ' objective drives to town');
  ok(r.choice.reply.length > 20, c.id + ' has a reply');
  eq(storyObjective(r.state, true), c.objective);
  // Re-offering after a choice never reopens it
  eq(maybeOfferNathanContact(r.state, true).nathanContact, 'done');
}
eq(applyNathanChoice(pending, 'nope').choice, null);

// Wiring + player-facing rename audit
const game = readFileSync(new URL('../../web/game.js', import.meta.url), 'utf8');
const index = readFileSync(new URL('../../index.html', import.meta.url), 'utf8');
ok(game.includes("from './story_state.js'"), 'game imports story_state');
ok(game.includes('flags.story'), 'story persists in profile flags');
ok(game.includes('thadberryCrestPlane'), 'crest on board underside');
ok(!game.includes("'Hollow down.'"), 'no player-facing Hollow down');
ok(!game.includes("+ ' Hollow'"), 'no player-facing Hollow count');
ok(game.includes("'Hallow down.'"), 'Hallow rename landed');
ok(index.includes('Eli Thadberry'), 'title names Eli');
ok(index.includes('story-btn') && index.includes('story-panel'), 'pause letter UI present');
ok(!/chemical/i.test(game.split('\n').filter((l) => !l.trim().startsWith('//')).join('\n')),
  'no player-facing chemical-fire origin');

console.log(`story_state_test: ${n} checks passed`);
