// Vertical slice: animation state wiring, story progression, combat feel.
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import {
  locomotionClip, skateClip, resolveClipName, clipForAction, ONE_SHOT_CLIPS,
} from '../../web/anim_manifest.js';
import { storyClipFor, clipIsLoop } from '../../web/story_actors.js';
import {
  createCombatState, tickCombat, tryDodge, incomingDamage, detectRange,
  raiderShouldAggro, dodgeOffset,
} from '../../web/combat_feel.js';
import {
  defaultStoryState, advanceEarlyStory, earlyTarget, HELP_SITE, NATHAN_SITE,
  DELLA_SITE, TOWN_SITE, GENERATOR_SITE, HOME_SITE, applyNpcDialogue, applyHunterMeleeHit, STORY_CLEARINGS,
} from '../../web/story_state.js';

let n = 0;
const ok = (c, m) => { assert.ok(c, m); n++; };
const eq = (a, b, m) => { assert.deepStrictEqual(a, b, m); n++; };

ok(skateClip({ speed: 2, gas: true }) === 'SkatePush', 'push clip');
ok(skateClip({ speed: 4 }) === 'SkateGlide', 'glide clip');
ok(skateClip({ speed: 7 }) === 'SkateCruise', 'cruise clip');
ok(skateClip({ ollie: true }) === 'SkateOllie', 'ollie clip');
ok(locomotionClip({ speed: 0, crouch: true }) === 'CrouchIdle', 'crouch idle');
ok(locomotionClip({ speed: 0.8, crouch: true, gas: true }) === 'CrouchWalk', 'sneak walk');
ok(ONE_SHOT_CLIPS.has('SkateOllie') && ONE_SHOT_CLIPS.has('DodgeStep')
  && ONE_SHOT_CLIPS.has('MeleeSwing') && ONE_SHOT_CLIPS.has('SetTrap')
  && ONE_SHOT_CLIPS.has('HandOverItem') && ONE_SHOT_CLIPS.has('OpenDoor')
  && ONE_SHOT_CLIPS.has('SkatePickupBoard'), 'slice one-shots');
ok(clipIsLoop('Walk') && clipIsLoop('RepairTech') && clipIsLoop('HallowStalk'), 'loops');

const actions = {
  Idle: {}, Walk: {}, RepairTech: {}, BartendWipe: {}, CheckLedger: {},
  GuardIdle: {}, TiedCapturedIdle: {}, HallowStalk: {}, HallowLunge: {},
  PatrolLookout: {}, TalkGesture: {},
};
eq(resolveClipName('SkateCruise', { SkateGlide: {} }), 'SkateGlide');
eq(clipForAction('useRadio', { UseRadio: {}, Idle: {} }), 'UseRadio');

eq(storyClipFor('nathan', {}), 'RepairTech');
eq(storyClipFor('nathan', { talking: true }), 'TalkGesture');
eq(storyClipFor('nathan', { radio: true }), 'UseRadio');
eq(storyClipFor('della', {}), 'BartendWipe');
eq(storyClipFor('council', { index: 0 }), 'CheckLedger');
eq(storyClipFor('council', { index: 1 }), 'GuardIdle');
eq(storyClipFor('hunter', { stage: 'caught' }), 'TiedCapturedIdle');
eq(storyClipFor('hunter', { stage: 'silent' }), 'TiedCapturedIdle');
eq(storyClipFor('hunter', { stage: 'silent', hit: true }), 'HitReact');
eq(storyClipFor('hunter', { stage: 'hunter-coming', moving: true }), 'Walk');
eq(storyClipFor('hallow', { lunge: true }), 'HallowLunge');
eq(storyClipFor('hallow', { moving: true }), 'HallowStalk');
eq(storyClipFor('raider', { chase: true, sprint: true }), 'Sprint');
ok(actions.RepairTech, 'clip table sanity');

const combat = createCombatState();
ok(tryDodge(combat), 'dodge starts');
ok(incomingDamage(combat, 10).dodged, 'i-frames eat the hit');
tickCombat(combat, 0.4, {});
combat.blocking = true;
eq(incomingDamage(combat, 10).damage, 3, 'block cuts damage');
ok(detectRange(true) < detectRange(false), 'crouch shrinks detection');
ok(raiderShouldAggro(8, false, false), 'open player is spotted');
ok(!raiderShouldAggro(8, true, false), 'sneak hides at 8 m');
const off = dodgeOffset(0, 1);
ok(Math.hypot(off.dx, off.dy) > 2, 'dodge steps away');

let s = defaultStoryState();
s = advanceEarlyStory(s, { day: 1, progress: 0.6, barricaded: true }).state;
eq(s.early, 'help1');
eq(earlyTarget(s), HELP_SITE, 'help1 wayfinding points outskirts');
s = advanceEarlyStory(s, { day: 1, x: HELP_SITE.x, y: HELP_SITE.y }).state;
eq(s.early, 'investigate', 'riding out fail-forwards the wait');
s = advanceEarlyStory(s, { day: 1, x: HELP_SITE.x, y: HELP_SITE.y }).state;
eq(s.early, 'trap');
s = advanceEarlyStory(s, { day: 1, action: 'set-trap', x: HELP_SITE.x, y: HELP_SITE.y }).state;
eq(s.early, 'hunter-coming');
s = advanceEarlyStory(s, { day: 1, action: 'hunter-caught' }).state;
eq(s.early, 'caught');
s = advanceEarlyStory(s, { day: 1, hunterNearTown: true }).state;
eq(s.early, 'town');
s = applyNpcDialogue(s, 'hunter', 'power', { day: 1 }).state;
eq(s.early, 'silent');
{
  let melee = { ...s };
  melee = applyHunterMeleeHit(melee, { day: 1 }).state;
  melee = applyHunterMeleeHit(melee, { day: 1 }).state;
  const broke = applyHunterMeleeHit(melee, { day: 1 });
  eq(broke.state.early, 'week');
  ok(broke.line.includes('One week'), 'three melee hits break the hunter');
}
// F3 (E5): three hits in the hunter-beat dialogue; the third breaks him.
s = applyNpcDialogue(s, 'hunter-beat', 'beat', { day: 1 }).state;
eq(s.early, 'silent');
s = applyNpcDialogue(s, 'hunter-beat', 'beat', { day: 1 }).state;
eq(s.early, 'silent');
s = applyNpcDialogue(s, 'hunter-beat', 'beat', { day: 1 }).state;
eq(s.early, 'week');
eq(earlyTarget(s), NATHAN_SITE);
s = applyNpcDialogue(s, 'nathan', 'mama', { day: 1, x: NATHAN_SITE.x, y: NATHAN_SITE.y }).state;
eq(s.early, 'nathan');
eq(earlyTarget(s), DELLA_SITE);
s = applyNpcDialogue(s, 'della', 'accepted', { day: 1, x: DELLA_SITE.x, y: DELLA_SITE.y }).state;
eq(s.early, 'della');
s = advanceEarlyStory(s, { day: 1 }).state;
eq(s.early, 'defend');
s = advanceEarlyStory(s, { day: 1, action: 'defended' }).state;
eq(s.early, 'council');
s = applyNpcDialogue(s, 'council', 'warn', { day: 1, x: TOWN_SITE.x, y: TOWN_SITE.y }).state;
eq(s.early, 'power-out');
eq(earlyTarget(s), GENERATOR_SITE);
s = advanceEarlyStory(s, { day: 1, action: 'repair-power', x: GENERATOR_SITE.x, y: GENERATOR_SITE.y }).state;
eq(s.early, 'power');
s = advanceEarlyStory(s, { day: 1 }).state;
eq(s.early, 'home');
eq(earlyTarget(s), HOME_SITE);
s = advanceEarlyStory(s, { day: 1, action: 'make-home', x: HOME_SITE.x, y: HOME_SITE.y }).state;
eq(s.early, 'early-done');

const wait = defaultStoryState();
const h1 = advanceEarlyStory(wait, { day: 1, progress: 0.6, barricaded: true }).state;
eq(advanceEarlyStory(h1, { day: 2, progress: 0.9 }).event, null, 'old wait path still holds');

const game = readFileSync('web/game.js', 'utf8');
ok(game.includes("from './story_actors.js'"), 'game imports story actors');
ok(game.includes("from './combat_feel.js'"), 'game imports combat feel');
ok(game.includes("playActionClip('SkatePickupBoard')"), 'dismount plays pickup board');
ok(game.includes("playActionClip('SkateDropBoard')"), 'mount plays drop board');
ok(game.includes("playActionClip('DodgeStep')"), 'dodge clip wired');
ok(game.includes("playActionClip('CheckTrap'"), 'check trap wired');
ok(game.includes('attachStoryRig'), 'story GLBs bind the shared pack');
ok(game.includes('function storyModelTemplate'), 'story cast reads peek() as a scene');
ok(game.includes('function standClear'), 'story figures snap out of building footprints');
ok(NATHAN_SITE.y === TOWN_SITE.y + 6, 'Nathan stands on the walkable transmitter pad');
ok(STORY_CLEARINGS.length >= 6, 'story meeting pads stay clear of century trees');
ok(game.includes('TOWN_SITE.x-3+i*3,TOWN_SITE.y,TOWN_SITE.x,TOWN_SITE.y-10'), 'council stands on the town square');
ok(game.includes('retryStoryCastUpgrade'), 'late GLB loads still upgrade the cast');
ok(game.includes("storyClipFor('nathan'"), 'Nathan role clips');
ok(game.includes("storyClipFor('hallow'"), 'Hallow role clips');
ok(game.includes('getPlayer:'), 'raiders can see the player');
ok(game.includes('onPlayerHit:'), 'raiders can hit the player');
ok(game.includes('window.__rsw.playerDodge'), 'dodge exposed for touch/pad');
ok(game.includes('tryHunterMelee()'), 'melee swings can hit the captured hunter');
ok(game.includes('playerSwing()'), 'keyboard Q and pad RT share the swing path');
ok(game.includes("storyClipFor('hunter'"), 'hunter role clips');

const hud = readFileSync('web/touch_hud.js', 'utf8');
ok(hud.includes('rsw-use') && hud.includes('rsw-crouch') && hud.includes('rsw-dodge')
  && hud.includes('rsw-swing') && hud.includes('rsw-radio'), 'touch slice buttons');
ok(hud.includes('#rsw-use { right:') && hud.includes('#rsw-swing { right:')
  && hud.includes('#rsw-radio { right:'), 'survival mode pins slice orbs on screen');

const html = readFileSync('index.html', 'utf8');
ok(html.includes('<div id="npc-dialogue"'), 'dialogue overlay exists');
ok(html.includes('#rsw-use{right:') && html.includes('#rsw-swing{right:')
  && html.includes('#rsw-radio{right:'), 'index pins slice orbs for survival touch');
ok(html.includes('top: calc(118px'), 'dialogue sits high enough to keep the cast in view');
ok(!html.includes('id="npc-dialogue" aria-live="polite"></div>\n    <button id="credits-btn-pause"'),
  'dialogue is no longer trapped inside the pause panel');
ok(html.indexOf('id="npc-dialogue"') > html.indexOf('id="pause"'), 'dialogue lives outside pause');

const overgrowth = readFileSync('web/overgrowth.js', 'utf8');
ok(overgrowth.includes('STORY_CLEARINGS'), 'overgrowth keeps story pads readable');
const dressing = readFileSync('web/world_dressing.js', 'utf8');
ok(dressing.includes('keep-clear-story'), 'dressing trees skip story pads');

const raid = readFileSync('web/night_raid.js', 'utf8');
ok(raid.includes('raiderShouldAggro') && raid.includes("'hunting'"), 'raider hunt states');
ok(raid.includes('HitReact') && raid.includes('PatrolLookout'), 'raider telegraph clips');

console.log(`vertical_slice_test: ${n} checks passed`);
