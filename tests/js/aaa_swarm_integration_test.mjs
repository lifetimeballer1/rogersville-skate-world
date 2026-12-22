// Live wiring for the six merged AAA swarm modules in game.js / touch HUD.
// Run: node tests/js/aaa_swarm_integration_test.mjs
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { createReputationWanted, mergeWantedIntoStory } from '../../web/reputation_wanted.js';
import { createMidLateArcs, mergeArcIntoStory } from '../../web/mid_late_arcs.js';
import { createTownSchedules, SCHEDULE_NPCS, adapterScheduleCtx } from '../../web/town_schedules.js';
import { FIREARM_IDS, findHandR } from '../../web/weapons.js';
import { APPROVED_FOLEY_FILES } from '../../web/game_audio.js';
import { normalizeStoryState } from '../../web/story_state.js';

let n = 0;
const ok = (c, m) => { assert.ok(c, m); n++; };

const game = readFileSync('web/game.js', 'utf8');
const hud = readFileSync('web/touch_hud.js', 'utf8');
const html = readFileSync('index.html', 'utf8');

ok(game.includes("from './game_juice.js'"), 'game imports juice');
ok(game.includes('createGameJuice'), 'game constructs juice');
ok(game.includes('juice: gameJuice'), 'chase camera gets live juice');
ok(game.includes('gameJuice.tryJump'), 'ollie/jump uses the 120 ms buffer + coyote');
ok(game.includes('gameJuice.tryDodge'), 'dodge uses the 120 ms buffer');
ok(game.includes('gameJuice.tryMelee'), 'melee uses the juice buffer');
ok(game.includes("juiceImpactLive('bail'"), 'bail fires juice');
ok(game.includes("juiceImpactLive('land'"), 'land fires juice');
ok(game.includes("juiceBurstLive('grind'"), 'grind fires sparks');
ok(game.includes("juiceBurstLive('push'"), 'push fires asphalt dust');
ok(game.includes('vfx.speedLines'), 'speed lines fire at cruise');
ok(game.includes('gameJuice.hitStop.isFrozen()'), 'hit-stop freezes the live sim');

ok(game.includes("from './town_schedules.js'"), 'game imports town schedules');
ok(game.includes("from './reputation_wanted.js'"), 'game imports wanted/reputation');
ok(game.includes("from './mid_late_arcs.js'"), 'game imports mid/late arcs');
ok(game.includes("from './landmarks.js'"), 'game imports landmarks');
ok(game.includes('flags.reputation'), 'wanted persists on the save profile');
ok(game.includes('flags.midLate'), 'mid/late persists on the save profile');
ok(game.includes('tickTownLife'), 'town schedules tick in the live loop');
ok(game.includes('tickMidLateStory'), 'mid/late arcs tick after early-done');
ok(game.includes("storyState.early !== 'early-done'"), 'early story keeps NPCs locked');
ok(game.includes('tryHunterMelee()'), 'captured hunter beat-up stays wired');
ok(game.includes('FIREARM_IDS'), 'firearm ids come from weapons.js');
ok(!game.includes('gun-pistol') && !game.includes('gun-shotgun') && !game.includes('gun-rifle'),
  'boot source never names firearm GLBs');
ok(game.includes('findHandR') && game.includes('attachFirearmToHandR'), 'guns attach to hand.R');
ok(game.includes('playerCycleWeapon') && game.includes('playerReload'), 'cycle/reload live');
ok(game.includes('SHADER_WARM_BUDGET_MS = PHONE_SUSTAINED ? 2 : 8'),
  'shader warm stays on an 8 ms budget, 2 ms on sustained phones');
ok(game.includes('tickShaderWarm'), 'spawn frames stagger shader compiles');
ok(game.includes('yieldTrickleFrame'), 'boot trickle yields between models');
ok(!game.includes('createOscillator') && !game.includes('noiseBurst'), 'no synth beep audio');

ok(hud.includes('rsw-cycle') && hud.includes('rsw-reload') && hud.includes('rsw-swing'),
  'touch HUD has cycle/reload/fire');
ok(hud.includes("pointer: coarse"), 'touch HUD mounts only for coarse pointers');
ok(game.includes('if (COARSE_POINTER)'), 'desktop play skips the mobile touch HUD');
ok(game.includes("playClip(holdRig, 'Idle'"), 'firearm fire keeps Eli in Idle');
ok(html.includes('bottom:calc(168px'), 'mobile weapon pills sit above the needs bars');
ok(html.includes('@media (pointer:fine)'), 'desktop hides mobile touch overlays');
ok(html.includes(':not(.rsw-touch) #sh-storage'), 'desktop hides the mobile backpack line');
ok(hud.includes('playerCycleWeapon') && hud.includes('playerReload'), 'touch HUD calls live weapon actions');
ok(hud.includes("gun ? 'Fire' : 'Swing'"), 'swing orb becomes Fire with a gun out');
ok(html.includes('#rsw-cycle') && html.includes('#rsw-reload'), 'index pins cycle/reload for iPhone');
ok(html.includes('#rsw-use{right:') && html.includes('#rsw-swing{right:')
  && html.includes('#rsw-radio{right:'), 'existing slice orbs stay pinned');

ok(FIREARM_IDS.join(',') === 'pistol,shotgun,rifle', 'three live firearms');
{
  const bone = { name: 'handR', getObjectByName: (n) => (n === 'handR' ? bone : null) };
  ok(findHandR({ rider: { name: 'rider', getObjectByName: (n) => (n === 'handR' ? bone : null) } }) === bone,
    'findHandR accepts the live rider handR bone');
}
ok(APPROVED_FOLEY_FILES.length === 10, 'ten approved CC0 foley clips');
ok(SCHEDULE_NPCS.length === 6, 'six scheduled town NPCs');

{
  const oldStory = normalizeStoryState({ early: 'early-done', wanted: 2 });
  const wanted = createReputationWanted(undefined);
  ok(wanted.getState().wanted === 0, 'missing reputation flag defaults cleanly');
  const restored = createReputationWanted({ wanted: 3, factions: { rogersville: -2 } });
  ok(restored.getState().wanted === 3, 'saved wanted heat reloads');
  const merged = mergeWantedIntoStory(oldStory, restored.getState());
  ok(merged.wanted === 3 && merged.early === 'early-done', 'wanted merges into story without wiping early-done');

  const arcs = createMidLateArcs(undefined);
  ok(arcs.getState().mid === 'none' && arcs.getState().late === 'none', 'missing midLate flag defaults cleanly');
  const saved = createMidLateArcs({ mid: 'hide', late: 'none', samAlive: true });
  ok(saved.getState().mid === 'hide', 'saved mid arc reloads');
  const story = mergeArcIntoStory(oldStory, saved.getState());
  ok(story.early === 'early-done', 'mid arc merge keeps early-done');

  const schedules = createTownSchedules();
  const rows = schedules.all(adapterScheduleCtx({ progress: 0.4, weather: 'clear', raid: false, day: 8 }, { wanted: 0 }));
  for (const id of SCHEDULE_NPCS) {
    ok(rows[id] && rows[id].clip, id + ' has a live schedule slot');
  }
}

console.log(`aaa_swarm_integration_test: ${n} checks passed`);
