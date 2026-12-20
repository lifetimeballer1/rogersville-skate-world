// Wanted heat, factions, dead contacts, fail-forward quest routing.
// Run: node tests/js/reputation_wanted_test.mjs
import assert from 'node:assert';
import { readFileSync } from 'node:fs';
import {
  WANTED_MIN, WANTED_MAX, FACTION_IDS, IMPORTANT_NPCS, CRIME_KINDS,
  QUEST_CONTACTS, FALLBACK_ROUTES,
  defaultReputationState, normalizeReputationState, contactDisposition,
  isContactAvailable, questRoute, allQuestRoutes, commitCrime, markHostile,
  adjustFaction, tickReputation, setLayLow, bountyHunterActive,
  worstCaseReputation, failForwardOpen, adapterFromStoryState,
  mergeWantedIntoStory, adapterCrimeContext, createReputationWanted,
} from '../../web/reputation_wanted.js';
import { walkFailForwardMainStory, mainStoryComplete } from '../../web/mid_late_arcs.js';
import { defaultStoryState } from '../../web/story_state.js';

let n = 0;
const ok = (c, m) => { assert.ok(c, m); n++; };
const eq = (a, b, m) => { assert.deepStrictEqual(a, b, m); n++; };

eq(WANTED_MIN, 0);
eq(WANTED_MAX, 5);
eq(FACTION_IDS, ['rogersville', 'relay', 'shepherds', 'tollmen']);
ok(IMPORTANT_NPCS.includes('npc-nathan') && IMPORTANT_NPCS.includes('npc-sam'), 'important NPCs');
ok(CRIME_KINDS.includes('robbery') && CRIME_KINDS.includes('kill'), 'crime kinds');

eq(normalizeReputationState(undefined).wanted, 0);
eq(normalizeReputationState({ wanted: 99 }).wanted, 5);
eq(normalizeReputationState({ wanted: -3 }).wanted, 0);
eq(normalizeReputationState({ factions: { rogersville: 99 } }).factions.rogersville, 10);

const src = readFileSync(new URL('../../web/reputation_wanted.js', import.meta.url), 'utf8');
ok(!src.includes('three.module') && !src.includes('document.'), 'pure module');

let s = defaultReputationState();
eq(s.wanted, 0);
eq(isContactAvailable(s, 'npc-nathan'), true);
eq(contactDisposition(s, 'npc-della'), 'alive');

// Unwitnessed robbery: little or no heat
let r = commitCrime(s, { kind: 'robbery', witnessed: false, faction: 'rogersville' }, { day: 3, witnessed: false });
ok(r.ok, 'unwitnessed robbery accepted');
eq(r.state.wanted, 0);
s = r.state;

// Witnessed robbery raises heat
r = commitCrime(s, { kind: 'robbery', witnessed: true }, { day: 3 });
ok(r.state.wanted >= 1, 'witnessed robbery raises wanted');
ok(r.state.factions.rogersville < defaultReputationState().factions.rogersville, 'robbery hits town standing');
s = r.state;

// Witness escalation same day
const before = s.wanted;
r = commitCrime(s, { kind: 'assault', witnessed: true, npcId: 'npc-della' }, { day: 3 });
ok(r.state.wanted > before, 'second witnessed crime escalates');
s = r.state;

// Killing an important NPC fills deadContacts and jumps wanted
r = commitCrime(s, { kind: 'kill', npcId: 'npc-nathan', witnessed: true }, { day: 4 });
ok(r.ok, 'kill recorded');
ok(r.state.deadContacts.includes('npc-nathan'), 'Nathan enters deadContacts');
eq(contactDisposition(r.state, 'npc-nathan'), 'dead');
eq(isContactAvailable(r.state, 'npc-nathan'), false);
ok(r.state.wanted >= 3, 'important kill spikes wanted');
ok(r.route && r.route.fallback, 'killing Nathan fail-forwards postage');
s = r.state;

r = commitCrime(s, { kind: 'kill', npcId: 'npc-nathan', witnessed: true }, { day: 4 });
eq(r.ok, false);
eq(r.reason, 'already-dead');

r = commitCrime(s, { kind: 'nope' }, { day: 4 });
eq(r.ok, false);

// Bounty hunters at 4+
s = normalizeReputationState({ ...s, wanted: 4 });
eq(bountyHunterActive(s), true);
eq(s.bountyHunters, true);
s = normalizeReputationState({ ...s, wanted: 3 });
eq(bountyHunterActive(s), false);

// Hostile mark
r = markHostile(defaultReputationState(), 'npc-della');
eq(contactDisposition(r.state, 'npc-della'), 'hostile');
eq(questRoute('lastStop', r.state).fallback, true);
ok(questRoute('lastStop', r.state).text.toLowerCase().includes('chalkboard'), 'Della fallback is the board');

// Faction standing collapse makes town faces hostile
r = adjustFaction(defaultReputationState(), 'rogersville', -8);
ok(r.ok, 'faction adjust');
eq(contactDisposition(r.state, 'npc-curtis-hale'), 'hostile');
r = adjustFaction(defaultReputationState(), 'choir', -1);
eq(r.ok, false);

r = adjustFaction(defaultReputationState(), 'relay', -8);
eq(contactDisposition(r.state, 'npc-red-hollis'), 'hostile');
eq(questRoute('relay', r.state).via, 'radio');

// Lay-low decay
s = normalizeReputationState({ wanted: 3, lastCrimeDay: 2, cooldownUntilDay: 4 });
r = tickReputation(s, { day: 3, layLow: true });
eq(r.state.layLow, true);
r = tickReputation(r.state, { day: 4, layLow: true });
ok(r.state.wanted <= 3, 'lay low does not raise wanted');
// After cooldown day, hiding drops a star
s = normalizeReputationState({ wanted: 3, lastCrimeDay: 2, cooldownUntilDay: 4, layLowDays: 1 });
r = tickReputation(s, { day: 5, layLow: true });
ok(r.state.wanted < 3, 'lay-low after cooldown decays wanted');

s = normalizeReputationState({ wanted: 2, lastCrimeDay: 1, cooldownUntilDay: 3 });
r = tickReputation(s, { day: 4, layLow: false });
eq(r.state.wanted, 1);

eq(setLayLow(defaultReputationState(), true).layLow, true);

// Every fallback route stays open
for (const id of Object.keys(FALLBACK_ROUTES)) {
  const live = questRoute(id, defaultReputationState());
  ok(live.ok && live.text.length > 8, id + ' live route');
  const deadState = worstCaseReputation();
  const gone = questRoute(id, deadState);
  ok(gone.ok && gone.fallback && gone.text.length > 8, id + ' worst-case fallback');
}
ok(failForwardOpen(worstCaseReputation()), 'all fallbacks open at worst case');
eq(allQuestRoutes(worstCaseReputation()).length, Object.keys(FALLBACK_ROUTES).length);

const worst = worstCaseReputation();
eq(worst.wanted, 5);
eq(worst.deadContacts.length, IMPORTANT_NPCS.length);
ok(worst.bountyHunters, 'worst case bounty hunters');
for (const id of IMPORTANT_NPCS) eq(contactDisposition(worst, id), 'dead');

// Combined worst case: reputation + mid/late story still completes
const storyWalk = walkFailForwardMainStory();
ok(storyWalk.complete && mainStoryComplete(storyWalk.state),
  'main story completes with all contacts dead, wanted 5, 0 chits, no items');

// Quest contact table
eq(QUEST_CONTACTS.postage, 'npc-nathan');
eq(QUEST_CONTACTS.sam, 'npc-sam');
eq(QUEST_CONTACTS.pike, 'npc-vernon-pike');

// Adapters
const story = { ...defaultStoryState(), wanted: 3 };
const adapted = adapterFromStoryState(story);
eq(adapted.wanted, 3);
const merged = mergeWantedIntoStory(story, { wanted: 5 });
eq(merged.wanted, 5);
eq(story.wanted, 3);
const ctx = adapterCrimeContext(worst);
eq(ctx.wanted, 5);
ok(ctx.deadContacts.includes('npc-sam'), 'adapter lists dead Sam');

const api = createReputationWanted();
api.crime({ kind: 'robbery', witnessed: true }, { day: 2 });
ok(api.getState().wanted >= 1, 'api crime');
ok(api.route('seals').text.toLowerCase().includes('seal'), 'seals never need a contact');
api.tick({ day: 6, layLow: true });
eq(api.available('npc-may-doss'), true);

console.log(`reputation_wanted_test: ${n} checks passed`);
