// Game Bible slice 3: mid/late arcs + fail-forward.
// Run: node tests/js/mid_late_arcs_test.mjs
import assert from 'node:assert';
import { readFileSync } from 'node:fs';
import {
  SAM, VERNON_PIKE, TOLL_COST, TOWN_CONTACTS, MID_STAGES, LATE_STAGES,
  HOME_SITE, GLIMPSE_SITE, HIGHWAY_72_EAST, HIGHWAY_72_WEST, TOLL_CHECKPOINT,
  PIKE_SITE, BOUNTY_SITE, LEDGER_SITE, FAIL_FORWARD, MID_LINES, LATE_LINES,
  defaultMidLateState, normalizeMidLateState, failForwardLead,
  midLateObjective, midLateTarget, midChoiceCard, advanceMidLateStory, applyMidLateChoice,
  walkFailForwardMainStory, mainStoryComplete, adapterFromStoryState,
  mergeArcIntoStory, createMidLateArcs,
} from '../../web/mid_late_arcs.js';
import { defaultStoryState } from '../../web/story_state.js';

let n = 0;
const ok = (c, m) => { assert.ok(c, m); n++; };
const eq = (a, b, m) => { assert.deepStrictEqual(a, b, m); n++; };

const at = (site, extra = {}) => ({ x: site.x, y: site.y, day: extra.day || 12, earlyDone: true, ...extra });

eq(SAM.age, 12);
eq(SAM.raisedBy, 'Shepherds');
eq(VERNON_PIKE.name, 'Vernon Pike');
ok(TOLL_COST > 0, 'toll has a price');
ok(TOWN_CONTACTS.includes('npc-sam') && TOWN_CONTACTS.includes('npc-vernon-pike'), 'late cast listed');
eq(normalizeMidLateState(undefined), defaultMidLateState());
eq(normalizeMidLateState({ mid: 'bogus', samTrust: 99 }).mid, 'none');
eq(normalizeMidLateState({ samTrust: 99 }).samTrust, 10);
eq(normalizeMidLateState({ samTrust: -99 }).samTrust, -10);

ok(readFileSync(new URL('../../web/mid_late_arcs.js', import.meta.url), 'utf8').includes('no DOM'),
  'module stays pure');
ok(!readFileSync(new URL('../../web/mid_late_arcs.js', import.meta.url), 'utf8').includes('three.module'),
  'no three.js dependency');

// Early game must finish before mid starts
eq(advanceMidLateStory(defaultMidLateState(), { day: 8 }).event, null);
eq(midLateObjective(defaultMidLateState(), { earlyDone: false }), null);

function play(path) {
  let s = defaultMidLateState();
  const log = [];
  const step = (ctx) => {
    const r = advanceMidLateStory(s, { earlyDone: true, day: 12, ...ctx });
    log.push(r.event);
    s = r.state;
    return r;
  };
  step({});
  eq(s.mid, 'glimpse', path + ' starts with glimpse');
  step(at(GLIMPSE_SITE, { action: 'see-sam' }));
  eq(s.mid, 'sneak');
  step(at(HOME_SITE, { action: 'follow-tracks' }));
  eq(s.mid, 'hide');
  ok(midLateTarget(s) === HOME_SITE, path + ' hide targets 1205');

  if (path === 'heroic') {
    step(at(HOME_SITE, { action: 'hide-sam' }));
    eq(s.hideChoice, 'hide');
    ok(s.samTrust >= 2, 'hiding Sam raises trust');
    step(at(HOME_SITE, { action: 'build-fence' }));
    step(at(HOME_SITE, { action: 'light-torch' }));
    eq(s.defenseChoice, 'both');
    step(at(HOME_SITE, { action: 'shepherds-arrive', day: 14, forceSearch: true }));
    eq(s.mid, 'search');
    ok(s.shepherdEscalation >= 3, 'Shepherds escalate');
    step(at(HOME_SITE, { action: 'defend-sam', day: 14 }));
    step(at(HOME_SITE, { action: 'talk-sam', day: 14 }));
    eq(s.kinshipKnown, true);
    step(at(HOME_SITE, { action: 'work-together', day: 14 }));
    step(at(HOME_SITE, { action: 'sam-keeps-secret', day: 14 }));
  } else if (path === 'neutral') {
    step(at(HOME_SITE, { action: 'send-sam-away' }));
    eq(s.hideChoice, 'send-away');
    step(at(HOME_SITE, { action: 'skip-defense' }));
    step(at(HOME_SITE, { action: 'shepherds-arrive', day: 14, forceSearch: true }));
    step(at(HOME_SITE, { action: 'face-shepherds', day: 14 }));
    step(at(HOME_SITE, { action: 'learn-kinship', day: 14 }));
    step(at(HOME_SITE, { action: 'work-together', day: 14 }));
    step(at(HOME_SITE, { action: 'show-brand', day: 14 }));
  } else {
    step(at(HOME_SITE, { action: 'turn-in-sam' }));
    eq(s.hideChoice, 'turn-in');
    eq(s.mid, 'search');
    ok(s.samTrust <= -4, 'turning Sam in drops trust');
    step(at(HOME_SITE, { action: 'hand-sam-over', day: 14 }));
    step(at(HOME_SITE, { action: 'read-note', day: 14 }));
    eq(s.kinshipKnown, true);
    step(at(HOME_SITE, { action: 'see-evidence', day: 14 }));
    step(at(HOME_SITE, { action: 'hear-radio', day: 14 }));
  }

  eq(s.mid, 'mid-done', path + ' finishes mid');
  eq(s.prisonSecret, true, path + ' Sam keeps the prison secret');
  ok(MID_LINES['mid-done'].includes('Highway 72'), 'mid points late');

  step({ day: 15 });
  eq(s.late, 'seals', path + ' late opens on seals');
  step(at(HIGHWAY_72_EAST, { action: 'see-seal', day: 15 }));
  eq(s.sealsSeen, true);
  eq(s.late, 'checkpoints');

  if (path === 'heroic') {
    step(at(TOLL_CHECKPOINT, { action: 'run-roadblock', day: 15 }));
    eq(s.tollPath, 'run');
  } else if (path === 'neutral') {
    const broke = advanceMidLateStory(s, at(TOLL_CHECKPOINT, { action: 'pay-toll', day: 15, chits: 0 }));
    eq(broke.ok, false);
    eq(broke.reason, 'no-chits');
    eq(broke.state.late, 'checkpoints');
    step(at(TOLL_CHECKPOINT, { action: 'pay-toll', day: 15, chits: TOLL_COST }));
    eq(s.tollPaid, true);
    eq(s.tollPath, 'pay');
  } else {
    step(at(TOLL_CHECKPOINT, { action: 'ally-tollmen', day: 15 }));
    eq(s.tollPath, 'ally');
  }

  eq(s.late, 'council');
  step(at(BOUNTY_SITE, { action: 'read-notice', day: 15 }));
  eq(s.late, 'pike');

  if (path === 'heroic') step(at(PIKE_SITE, { action: 'pike-contradict', day: 15 }));
  else if (path === 'neutral') step(at(PIKE_SITE, { action: 'pike-leave', day: 15 }));
  else step(at(PIKE_SITE, { action: 'pike-play-along', day: 15 }));
  eq(s.late, 'bounty');
  ok(['contradict', 'leave', 'play-along'].includes(s.pikeStance), path + ' pike stance');

  step(at(BOUNTY_SITE, { action: 'read-bounty', day: 15 }));
  eq(s.brandSeen, true);
  eq(s.late, 'resolve');

  if (path === 'heroic') step(at(PIKE_SITE, { action: 'confront-pike', day: 15 }));
  else if (path === 'neutral') step(at(LEDGER_SITE, { action: 'read-ledger', day: 15 }));
  else step(at(PIKE_SITE, { action: 'take-cut', day: 15 }));

  eq(s.late, 'late-done', path + ' late done');
  ok(mainStoryComplete(s), path + ' main story complete');
  ok(LATE_LINES['late-done'].length > 20, 'late done line');
  return s;
}

const heroic = play('heroic');
eq(heroic.hideChoice, 'hide');
eq(heroic.defenseChoice, 'both');
eq(heroic.pikeStance, 'contradict');
eq(heroic.resolveChoice, 'confront');
ok(heroic.samTrust > 0, 'heroic Sam trust positive');

const neutral = play('neutral');
eq(neutral.hideChoice, 'send-away');
eq(neutral.tollPaid, true);
eq(neutral.ledgerFound, true);

const villain = play('villainous');
eq(villain.hideChoice, 'turn-in');
eq(villain.tollPath, 'criminal');
eq(villain.resolveChoice, 'cut');
ok(villain.samTrust < 0, 'villain Sam trust negative');

// Every fail-forward pack has note/radio/roadside text
for (const [k, pack] of Object.entries(FAIL_FORWARD)) {
  ok(pack.primary.length > 12, k + ' primary');
  ok(pack.note.length > 12, k + ' note');
  ok(pack.radio.length > 12, k + ' radio');
  ok(pack.roadside.length > 12, k + ' roadside');
}

const deadCtx = {
  earlyDone: true,
  deadContacts: TOWN_CONTACTS.slice(),
  contacts: Object.fromEntries(TOWN_CONTACTS.map((id) => [id, 'dead'])),
  chits: 0,
  items: [],
  wanted: 5,
};
let glimpse = advanceMidLateStory(defaultMidLateState(), { earlyDone: true }).state;
const leadDead = failForwardLead(glimpse, deadCtx);
eq(leadDead.fallback, true);
ok(leadDead.text.length > 12, 'dead-contact lead still speaks');
const leadLive = failForwardLead(glimpse, { earlyDone: true });
eq(leadLive.fallback, false);
eq(leadLive.via, 'contact');

// Worst-case fail-forward proof
const worst = walkFailForwardMainStory();
ok(worst.complete, 'worst-case walker completes');
ok(mainStoryComplete(worst.state), 'worst-case mainDone');
eq(worst.state.mid, 'mid-done');
eq(worst.state.late, 'late-done');
eq(worst.state.kinshipKnown, true);
eq(worst.state.sealsSeen, true);
eq(worst.state.brandSeen, true);
ok(worst.state.fallbacks.length >= 3, 'worst case recorded fallbacks');
const payStep = worst.steps.find((s) => s.action === 'pay-toll');
ok(payStep && payStep.ok === false, '0 chits cannot pay the toll');
ok(worst.steps.some((s) => s.action === 'run-roadblock' && s.late === 'council'),
  'run roadblock fail-forwards with 0 chits');

const worstSamDead = walkFailForwardMainStory({ samAlive: false });
ok(worstSamDead.complete, 'story finishes even if Sam is gone');

// West approach seals also count
let west = defaultMidLateState();
west = advanceMidLateStory(west, { earlyDone: true }).state;
west = { ...west, mid: 'mid-done', late: 'seals' };
west = advanceMidLateStory(west, at(HIGHWAY_72_WEST, { action: 'see-seal', day: 15 })).state;
eq(west.late, 'checkpoints');

// applyMidLateChoice aliases
let hid = advanceMidLateStory(defaultMidLateState(), { earlyDone: true }).state;
hid = advanceMidLateStory(hid, at(GLIMPSE_SITE, { action: 'see-sam' })).state;
hid = advanceMidLateStory(hid, at(HOME_SITE)).state;
const chosen = applyMidLateChoice(hid, 'hide', at(HOME_SITE));
eq(chosen.state.hideChoice, 'hide');

// Adapters do not require mutating story_state.js
const story = { ...defaultStoryState(), early: 'early-done', samTrust: 0, wanted: 2 };
const ad = adapterFromStoryState(story, { day: 12, x: 1, y: 2, chits: 0 });
eq(ad.earlyDone, true);
eq(ad.wanted, 2);
const merged = mergeArcIntoStory(story, { ...defaultMidLateState(), samTrust: 4 });
eq(merged.samTrust, 4);
eq(story.samTrust, 0);

const api = createMidLateArcs();
api.advance({ earlyDone: true });
eq(api.getState().mid, 'glimpse');
ok(api.objective({ earlyDone: true }).length > 8, 'api objective');
ok(api.lead({}).text.length > 8, 'api lead');
eq(api.complete(), false);

ok(MID_STAGES.includes('defend') && LATE_STAGES.includes('bounty'), 'stage lists');
ok(midLateObjective({ ...defaultMidLateState(), mid: 'hide' }, { earlyDone: true }).includes('1205'),
  'hide objective names 1205');

// Late arc cannot open while the Sam arc is still in progress
let gated = advanceMidLateStory(defaultMidLateState(), { earlyDone: true, day: 12 }).state;
gated = advanceMidLateStory(gated, at(HIGHWAY_72_EAST, { action: 'see-seal', day: 12 })).state;
eq(gated.mid, 'glimpse', 'seal sighting does not skip the Sam arc');
eq(gated.late, 'none', 'late arc stays closed before mid-done');
let gatedHide = { ...defaultMidLateState(), mid: 'hide', hideDay: 12 };
gatedHide = advanceMidLateStory(gatedHide, at(HIGHWAY_72_EAST, { action: 'see-seal', day: 12 })).state;
eq(gatedHide.mid, 'hide', 'hide stage stays put at the highway');
eq(gatedHide.late, 'none', 'late arc does not open during hide');

// Sent-away and handed-in Sam get search cards that match what is possible
const searchSent = { ...defaultMidLateState(), mid: 'search', hideChoice: 'send-away', searchDay: 12 };
const sentCard = midChoiceCard(searchSent);
eq(sentCard.choices.map((c) => c.id), ['send-sam-away'], 'sent-away search card only sends them off');
ok(sentCard.prompt.includes('sent him off'), 'sent-away prompt says Sam is gone');
const sentChoice = applyMidLateChoice(searchSent, sentCard.choices[0].id, { ...at(HOME_SITE, { day: 12 }), anywhere: true });
eq(sentChoice.state.mid, 'kinship', 'sent-away search choice advances');
eq(sentChoice.state.hideChoice, 'send-away', 'sent-away search choice keeps Sam sent away');
const searchHanded = { ...defaultMidLateState(), mid: 'search', hideChoice: 'turn-in', searchDay: 12 };
const handedCard = midChoiceCard(searchHanded);
eq(handedCard.choices.map((c) => c.id), ['hand-over'], 'handed-in search card only closes the gate');
ok(handedCard.prompt.includes('already at the gate'), 'handed-in prompt says Sam is already at the gate');
const handedChoice = applyMidLateChoice(searchHanded, handedCard.choices[0].id, { ...at(HOME_SITE, { day: 12 }), anywhere: true });
eq(handedChoice.state.mid, 'kinship', 'handed-in search choice advances');
eq(handedChoice.state.hideChoice, 'turn-in', 'handed-in search choice keeps Sam handed in');

// Late-stage choice cards map through applyMidLateChoice to real advances
const lateBase = { ...defaultMidLateState(), mid: 'mid-done', day: 15 };
const cpCard = midChoiceCard({ ...lateBase, late: 'checkpoints' });
eq(cpCard.id, 'checkpoints');
eq(cpCard.choices.map((c) => c.id), ['pay', 'run', 'ally', 'criminal']);
for (const c of cpCard.choices) {
  const r = applyMidLateChoice({ ...lateBase, late: 'checkpoints' }, c.id, { day: 15, chits: TOLL_COST, anywhere: true });
  eq(r.state.late, 'council', 'checkpoint choice ' + c.id + ' advances');
}
const brokePay = applyMidLateChoice({ ...lateBase, late: 'checkpoints' }, 'pay', { day: 15, chits: 0, anywhere: true });
eq(brokePay.ok, false, 'checkpoint pay with 0 chits fails');
eq(brokePay.state.late, 'checkpoints', 'checkpoint pay with 0 chits does not advance');
const pikeCard = midChoiceCard({ ...lateBase, late: 'pike' });
eq(pikeCard.id, 'pike');
eq(pikeCard.choices.map((c) => c.id), ['contradict', 'play-along', 'leave']);
for (const c of pikeCard.choices) {
  const r = applyMidLateChoice({ ...lateBase, late: 'pike' }, c.id, { day: 15, anywhere: true });
  eq(r.state.late, 'bounty', 'pike choice ' + c.id + ' advances');
  eq(r.state.pikeStance, c.id, 'pike choice ' + c.id + ' records stance');
}
const resolveCard = midChoiceCard({ ...lateBase, late: 'resolve' });
eq(resolveCard.id, 'resolve');
eq(resolveCard.choices.map((c) => c.id), ['confront', 'families', 'cut', 'leave']);
for (const c of resolveCard.choices) {
  const r = applyMidLateChoice({ ...lateBase, late: 'resolve' }, c.id, { day: 15, anywhere: true });
  eq(r.state.late, 'late-done', 'resolve choice ' + c.id + ' finishes');
  eq(r.state.resolveChoice, c.id, 'resolve choice ' + c.id + ' recorded');
  ok(mainStoryComplete(r.state), 'resolve choice ' + c.id + ' completes main story');
}
eq(midChoiceCard({ ...lateBase, late: 'seals' }), null, 'seals has no choice card');
eq(midChoiceCard({ ...lateBase, late: 'council' }), null, 'council has no choice card');
eq(midChoiceCard({ ...lateBase, late: 'bounty' }), null, 'bounty has no choice card');

console.log(`mid_late_arcs_test: ${n} checks passed`);
