// Game Bible slices 1+2: Eli/letter/crest/Hallow + Postage Due radio choice.
// Run: node tests/js/story_state_test.mjs
import assert from 'node:assert';
import { readFileSync } from 'node:fs';
import {
  ELI, CREST_SVG, ELI_HOLDS_BACK, RUTH_LETTER, INTRO_LINES, TITLE_INTRO, NATHAN_CHOICES,
  defaultStoryState, normalizeStoryState, maybeOfferNathanContact,
  applyNathanChoice, storyObjective, advanceEarlyStory, NPC_DIALOGUES, npcDialogueFor, applyNpcDialogue, applyHunterMeleeHit, HUNTER_BEAT_HITS, HUNTER_BREAK_LINE, earlyObjective, earlyTarget, HELP_SITE, TOWN_SITE, NATHAN_SITE, DELLA_SITE, GENERATOR_SITE, HOME_SITE, EARLY_LINES,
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
eq(normalizeStoryState({}).hunterHits, 0, 'old saves start hunter hits at 0');
eq(normalizeStoryState({ hunterHits: 9 }).hunterHits, HUNTER_BEAT_HITS);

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


// First Bible early arc order/timing
let e=defaultStoryState();
eq(advanceEarlyStory(e,{day:1,progress:.6}).event,null);
e=advanceEarlyStory(e,{day:1,progress:.6,barricaded:true}).state; eq(e.early,'help1'); eq(e.helpDay,1);
eq(earlyTarget(e),HELP_SITE);
eq(advanceEarlyStory(e,{day:2,progress:.9}).event,null);
eq(advanceEarlyStory({...e},{day:1,x:HELP_SITE.x,y:HELP_SITE.y}).state.early,'investigate');
e=advanceEarlyStory(e,{day:3,progress:.4}).state; eq(e.early,'help2');
e=advanceEarlyStory(e,{day:4,progress:.1}).state; eq(e.early,'investigate');
ok(earlyObjective(e,4).includes('outskirts'),'investigate outskirts');
e=advanceEarlyStory(e,{day:4,x:HELP_SITE.x,y:HELP_SITE.y}).state; eq(e.early,'trap');
ok(EARLY_LINES.trap.includes('power and comms'),'hunters fish power/comms');
eq(earlyTarget(e),HELP_SITE);
eq(advanceEarlyStory(e,{day:4,action:'set-trap',x:0,y:0}).event,null); // must be at site
e=advanceEarlyStory(e,{day:4,action:'set-trap',x:HELP_SITE.x,y:HELP_SITE.y}).state; eq(e.early,'hunter-coming');
e=advanceEarlyStory(e,{day:4,action:'hunter-caught'}).state; eq(e.early,'caught');
eq(earlyTarget(e),TOWN_SITE);
eq(advanceEarlyStory(e,{day:4,x:TOWN_SITE.x,y:TOWN_SITE.y}).event,null); // hunter must arrive too
e=advanceEarlyStory(e,{day:4,hunterNearTown:true}).state; eq(e.early,'town');
e=advanceEarlyStory(e,{day:4,action:'question'}).state; eq(e.early,'silent');
eq(earlyTarget(e),TOWN_SITE,'silent wayfinding points at the captured hunter in town');
let hit=applyHunterMeleeHit(e,{day:4}); eq(hit.hits,1); eq(hit.state.early,'silent'); eq(hit.broke,false);
hit=applyHunterMeleeHit(hit.state,{day:4}); eq(hit.hits,2); eq(hit.state.hunterHits,2);
hit=applyHunterMeleeHit(hit.state,{day:4}); eq(hit.broke,true); eq(hit.state.early,'week'); eq(hit.state.hunterHits,HUNTER_BEAT_HITS);
ok(hit.line.includes('One week'),'third melee hit makes him talk');
eq(HUNTER_BREAK_LINE,'More are coming. One week.');
e=hit.state; eq(e.hunterDeadline,11);
ok(earlyObjective(e,5).includes('6 days left'),'week countdown');
ok(EARLY_LINES.watching.includes('watching Eli'),'Hallow watching');
ok(game.includes('tickEarlyStory')&&game.includes('make hunter talk'),'game wiring');
ok(game.includes("kind:'story-set-trap'")&&game.includes("kind:'story-question'")&&game.includes("kind:'story-beat'"),'in-world Use actions');
ok(!game.includes('Pause: set your own trap')&&!game.includes('earlyBtn'),'no pause-panel story actions');
ok(game.includes('earlyMarker')&&game.includes('earlyDistanceText'),'travel marker + distance');
ok(game.includes("stage==='caught'")&&game.includes('hunterNearTown'),'escort follow wiring');
// Remaining early beats: Nathan in person, Della, defend, council, power, home
eq(earlyTarget(e),NATHAN_SITE);
eq(advanceEarlyStory(e,{day:5,action:'meet-nathan',x:0,y:0}).event,null);
e=advanceEarlyStory(e,{day:5,action:'meet-nathan',x:NATHAN_SITE.x,y:NATHAN_SITE.y}).state;eq(e.early,'nathan');
ok(EARLY_LINES.nathan.includes('does not know Ruth is gone'),'Nathan still not told');
e=advanceEarlyStory(e,{day:5,action:'meet-della',x:DELLA_SITE.x,y:DELLA_SITE.y}).state;eq(e.early,'della');
ok(EARLY_LINES.della.includes('stranger from Waterloo'),'Della stranger beat');
e=advanceEarlyStory(e,{day:5}).state;eq(e.early,'defend');
ok(earlyObjective(e,5).includes('swing'),'defend objective playable');
eq(advanceEarlyStory(e,{day:5}).event,null); // must actually defend
e=advanceEarlyStory(e,{day:5,action:'defended'}).state;eq(e.early,'council');
ok(EARLY_LINES.council.includes('council thanks Eli first'),'council thanks first');
e=advanceEarlyStory(e,{day:5,action:'talk-council',x:TOWN_SITE.x,y:TOWN_SITE.y}).state;eq(e.early,'power-out');
ok(EARLY_LINES['power-out'].includes('Shepherd sabotage'),'power sabotage');
eq(advanceEarlyStory(e,{day:5,action:'repair-power',x:0,y:0}).event,null);
e=advanceEarlyStory(e,{day:5,action:'repair-power',x:GENERATOR_SITE.x,y:GENERATOR_SITE.y}).state;eq(e.early,'power');
e=advanceEarlyStory(e,{day:5}).state;eq(e.early,'home');eq(earlyTarget(e),HOME_SITE);
e=advanceEarlyStory(e,{day:6,action:'make-home',x:HOME_SITE.x,y:HOME_SITE.y}).state;eq(e.early,'early-done');
ok(earlyObjective(e,6).includes('Prepare 1205'),'home prepare objective');
for(const k of ['story-meet-nathan','story-meet-della','story-swing-hallow','story-talk-council','story-repair-power','story-make-home'])
  ok(game.includes(k),'in-world Use '+k);
ok(game.includes('hallowFight')&&game.includes('Townspeople fight beside Eli'),'defend together wiring');
ok(game.includes('earlyTownLights.visible'),'power lights wiring');

// NPC dialogue: in-world choices, trust/job, fail-forward every choice
for(const [id,d] of Object.entries(NPC_DIALOGUES)){
  ok(d.choices.length>=3,id+' has 3 choices'); ok(d.prompt.length>20,id+' prompt');
  for(const c of d.choices) ok(c.reply.length>20,id+'/'+c.id+' reply');
}
let nd={...defaultStoryState(),early:'town'}; eq(npcDialogueFor(nd),'hunter');
let r=applyNpcDialogue(nd,'hunter','power',{day:4}); eq(r.state.early,'silent'); eq(r.state.hunterAsk,'power'); eq(r.state.trustHunter,1);
// F3 (E5): the hunter reacts after each hit; only the third hit breaks him.
r=applyNpcDialogue(r.state,'hunter-beat','beat',{day:4}); eq(r.state.early,'silent'); eq(r.state.hunterHits,1); eq(r.event,null); ok(r.reply.length>0,'first hit line');
r=applyNpcDialogue(r.state,'hunter-beat','beat',{day:4}); eq(r.state.early,'silent'); eq(r.state.hunterHits,2); eq(r.event,null);
r=applyNpcDialogue(r.state,'hunter-beat','beat',{day:4}); eq(r.state.early,'week'); eq(r.state.hunterDeadline,11); eq(r.state.hunterHits,HUNTER_BEAT_HITS); ok(r.reply.includes('week'),'beat reveal');
eq(applyHunterMeleeHit({...defaultStoryState(),early:'town'},{day:4}).event,null,'melee hits only count during silent');
ok(game.includes('tryHunterMelee')&&game.includes('applyHunterMeleeHit'),'physical hunter melee wiring');
ok(game.includes("hit: (hunterPos.hitT||0)>0"),'hunter HitReact on melee');
for(const c of NPC_DIALOGUES.nathan.choices){const q=applyNpcDialogue({...defaultStoryState(),early:'week'},'nathan',c.id,{day:5,x:NATHAN_SITE.x,y:NATHAN_SITE.y});
  eq(q.state.early,'nathan'); eq(q.state.nathanReaction,c.id); ok(q.state.trustNathan>0,'nathan trust'); ok(!/Ruth is (dead|gone)/.test(q.reply),'nathan not told');}
for(const c of NPC_DIALOGUES.della.choices){const q=applyNpcDialogue({...defaultStoryState(),early:'nathan'},'della',c.id,{day:5,x:DELLA_SITE.x,y:DELLA_SITE.y});
  eq(q.state.early,'della'); eq(q.state.dellaJob,c.id);}
eq(applyNpcDialogue({...defaultStoryState(),early:'nathan'},'della','accepted',{day:5,x:DELLA_SITE.x,y:DELLA_SITE.y}).state.trustDella,2);
for(const c of NPC_DIALOGUES.council.choices){const q=applyNpcDialogue({...defaultStoryState(),early:'council'},'council',c.id,{day:5,x:TOWN_SITE.x,y:TOWN_SITE.y});
  eq(q.state.early,'power-out'); eq(q.state.councilPledge,c.id); ok(q.state.trustCouncil>0,'council trust');}
eq(applyNpcDialogue(nd,'nathan','mama',{}).event,null); // wrong stage no-op
eq(normalizeStoryState({dellaJob:'bogus',trustDella:99}).dellaJob,'none');
eq(normalizeStoryState({trustDella:99}).trustDella,5);
ok(game.includes('openNpcDialogue')&&game.includes('npc-dialogue'),'in-world dialogue overlay wiring');
ok(game.includes('Talk to Nathan')&&game.includes('Talk to Della')&&game.includes('interrogate hunter'),'walk-up talk labels');
ok(index.includes('npc-dialogue'),'dialogue overlay in index');
console.log(`story_state_test: ${n} checks passed`);
