// Lighting/VFX integration wiring: slices 1+2+3+4+5+7 in game.js,
// phone budget, governor sheds atmosphere first.
// Run: node tests/js/vfx_integration_test.mjs
import assert from 'node:assert';
import { readFileSync } from 'node:fs';
const game = readFileSync(new URL('../../web/game.js', import.meta.url), 'utf8');
const lighting = readFileSync(new URL('../../web/visual_lighting.js', import.meta.url), 'utf8');
let n = 0; const ok = (c, m) => { assert.ok(c, m); n++; };

for (const mod of ['visual_grade', 'ambient_air', 'weather_teeth', 'dread', 'comic_look', 'noir_toggle', 'vfx', 'graphic_black']) {
  ok(game.includes(`from './${mod}.js'`), `game imports ${mod}`);
}
// Recorded foley and sparse dread events play through the game audio engine.
ok(game.includes("from './game_audio.js?v=audio3'"), 'game audio engine imported');
ok(game.includes('gameAudio.update'), 'recorded ambience updated from the game loop');
ok(game.includes('playDreadEvent'), 'dread sound events played');
ok(!game.includes('createRainAudio'), 'synth rain audio is unwired');
ok(!game.includes('createOscillator'), 'game.js has no oscillator synth cues');
// Single grade composer + zone tints + forced QA probe.
ok(game.includes('composeGrade({'), 'grade composer wired');
ok(game.includes('zoneFor(player.x, player.y)'), 'zone tint by player zone');
ok(game.includes('window.__rsw.atmosphere'), 'atmosphere probe');
ok(game.includes("air.setWaterRecords"), 'mist from real water records');
ok(game.includes('dressing.litLamps()'), 'moths at live lamps only');
ok(game.includes('dressing.setDread') && game.includes('lighting.setDread'), 'dread drives lamps');
// Noir toggle replaces filmic, button + persistence via toggle module.
ok(game.includes('createNoirToggle({'), 'noir toggle wraps post');
ok(game.includes('createComicLook'), 'comic chain lazy factory');
ok(game.includes("cornerButton('noir-btn'"), 'noir button');
// Governor sheds atmosphere first, before pixel ratio.
const shedAt = game.indexOf('atmosphere shed first');
const pixelAt = game.indexOf('pixelRatio -> ');
ok(shedAt > 0 && pixelAt > shedAt, 'atmosphere shed rung precedes pixel rung');
ok(game.includes('post.shedNoir()'), 'noir floor shed by governor');
ok(game.includes('air.setQuality(aq)') && game.includes('teeth.setQuality(aq)'), 'air/teeth quality from governor');
// Lamp cards respect mostly-dead rule.
ok(lighting.includes("lamp.state === 'dead'"), 'dead lamps get no light card');
ok(lighting.includes('lampLevel(a.lamp'), 'flicker drives card scale');
// Phone budget constants in wiring: splash/debris caps bounded.
ok(game.includes('}), 220);') && game.includes('    90);'), 'teeth renderer caps');
console.log(`vfx_integration_test: ${n} checks passed`);
