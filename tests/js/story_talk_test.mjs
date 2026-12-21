// Story NPC facing, talk-orb labels, and dialogue input hold.
// Run: node tests/js/story_talk_test.mjs
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import {
  STORY_FACE_RANGE, STORY_FACE_RATE, DIALOGUE_INPUT_LOCK_MS,
  yawToward, shortestAngle, easeYaw, shouldFacePlayer, talkOrbLabel,
  dialogueBlocksPlay, dialogueInputLocked,
} from '../../web/story_talk.js';

let n = 0;
const ok = (c, m) => { assert.ok(c, m); n++; };
const eq = (a, b, m) => { assert.equal(a, b, m); n++; };

ok(STORY_FACE_RANGE >= 7 && STORY_FACE_RANGE <= 10, 'talk facing starts inside a short walk-up');
ok(STORY_FACE_RATE >= 5 && STORY_FACE_RATE <= 10, 'turn rate is readable, not a snap');
ok(DIALOGUE_INPUT_LOCK_MS >= 160 && DIALOGUE_INPUT_LOCK_MS <= 320, 'post-choice lock covers a leftover tap');

eq(Math.round(yawToward(0, 0, 0, 1) * 1000) / 1000, 0, 'facing +Y is yaw 0');
ok(Math.abs(yawToward(0, 0, 1, 0) - Math.PI / 2) < 1e-9, 'facing +X is yaw PI/2');

ok(Math.abs(shortestAngle(3.0, -3.0) - (Math.PI * 2 - 6.0)) < 1e-9
  || Math.abs(shortestAngle(3.0, -3.0)) < Math.PI, 'shortest arc stays within PI');
ok(Math.abs(shortestAngle(0.1, -0.1) + 0.2) < 1e-9, 'small left turn is negative');

{
  const start = 0;
  const want = Math.PI / 2;
  const stepped = easeYaw(start, want, 1 / 60);
  ok(stepped > 0 && stepped < want, 'one frame eases toward Eli instead of snapping');
  let yaw = start;
  for (let i = 0; i < 30; i++) yaw = easeYaw(yaw, want, 1 / 60);
  ok(Math.abs(shortestAngle(yaw, want)) < 0.02, 'half a second of easing faces Eli');
  eq(easeYaw(0.4, 1.2, 0), 0.4, 'zero dt holds the current yaw');
}

ok(shouldFacePlayer(3.2, false), 'nearby Eli gets a look');
ok(!shouldFacePlayer(14, false), 'far Eli does not pull every idle NPC');
ok(shouldFacePlayer(14, true), 'open dialogue always turns the speaker');

eq(talkOrbLabel('story-meet-nathan'), 'Talk', 'Nathan Use orb reads Talk');
eq(talkOrbLabel('story-meet-della'), 'Talk', 'Della Use orb reads Talk');
eq(talkOrbLabel('story-talk-council'), 'Talk', 'council Use orb reads Talk');
eq(talkOrbLabel('story-question'), 'Talk', 'hunter question orb reads Talk');
eq(talkOrbLabel('story-midlate'), 'Talk', 'Sam card orb reads Talk');
eq(talkOrbLabel('search'), 'Use', 'loot stays Use');
eq(talkOrbLabel(null), 'Use', 'empty action stays Use');

ok(dialogueBlocksPlay(true), 'open dialogue blocks skate/jump');
ok(!dialogueBlocksPlay(false), 'closed dialogue restores play');
ok(dialogueInputLocked(100, 250), 'lock holds until the deadline');
ok(!dialogueInputLocked(250, 250), 'lock ends on the deadline');

const game = readFileSync(new URL('../../web/game.js', import.meta.url), 'utf8');
ok(game.includes("from './story_talk.js'"), 'game imports story talk helpers');
ok(game.includes('faceStoryToward(earlyNathan'), 'Nathan turns toward Eli');
ok(game.includes('faceStoryToward(earlyDella'), 'Della turns toward Eli');
ok(game.includes("faceStoryToward(f, dt, npcDialogueOpen && storyState.early==='council')"),
  'council turns toward Eli while talking');
ok(game.includes('easeYaw(obj.rotation.y, want, easeDt)'), 'placeEarly can ease facing');
ok(game.includes("document.body.classList.toggle('npc-talking'"), 'talking toggles the phone hold class');
ok(game.includes('dialogueBlocksPlay(npcDialogueOpen)'), 'open dialogue freezes Eli');
ok(game.includes('bindDialogueTap'), 'choices advance on a captured tap');
ok(game.includes("if (npcDialogueOpen) return;"), 'Use is ignored while a card is open');

const html = readFileSync(new URL('../../index.html', import.meta.url), 'utf8');
ok(html.includes('body.survival-mode #npc-dialogue'), 'survival talk card clears the objective stack');
ok(html.includes('top: calc(160px + env(safe-area-inset-top, 0px))'),
  'iPhone talk card sits below the week chip');
ok(html.includes('body.npc-talking #rsw-touch'), 'touch skate controls hide while talking');
ok(html.includes('body.npc-talking #rsw-survival-hud .sh-prompt'),
  'talk prompt hides under the open card');

const hud = readFileSync(new URL('../../web/touch_hud.js', import.meta.url), 'utf8');
ok(hud.includes('body.npc-talking #rsw-touch'), 'touch HUD CSS also hides during talk');

console.log('PASS story talk: facing ease, Talk orb, dialogue hold (' + n + ' checks)');
