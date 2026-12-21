// VFX slice 3: fog + sky share one colour, fog distance follows time of day
// and weather. Pure tests + source guards (no browser needed).
// Run: node tests/js/vfx_fog_sky_test.mjs
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import {
  createWeatherSceneApplier, weatherTargetAt,
} from '../../web/weather_systems.js';

let checks = 0;
const ok = (cond, msg) => { checks += 1; assert.ok(cond, msg); };
const near = (a, b, eps, msg) => ok(Math.abs(a - b) <= eps, `${msg} (${a} vs ${b})`);

const atmo = readFileSync(new URL('../../web/visual_atmosphere.js', import.meta.url), 'utf8');
const game = readFileSync(new URL('../../web/game.js', import.meta.url), 'utf8');

// ---- 1. Sky dome reads the live scene fog colour --------------------------
ok(atmo.includes('uFogColor: { value: new THREE.Color('), 'dome has an uFogColor uniform');
ok(atmo.includes('uniform vec3 uFogColor;'), 'shader declares uFogColor');
ok(atmo.includes('float rswFogBand = 1.0 - smoothstep(0.0, 0.16, abs(h));'),
  'eye-level horizon band term exists');
ok(atmo.includes('col = mix(col, uFogColor, rswFogBand);'),
  'horizon band mixes the dome to the fog colour');
const sunHazeAt = atmo.indexOf('col += uSunColor * sunHaze');
const bandAt = atmo.indexOf('col = mix(col, uFogColor, rswFogBand)');
const ditherAt = atmo.indexOf('// A tiny dither');
ok(sunHazeAt > 0 && bandAt > sunHazeAt && ditherAt > bandAt,
  'fog band wins over sun haze and sits before dither/tone map');
ok(atmo.includes('function setFogColor(c)'), 'setFogColor method exists');
ok(atmo.includes('setFogColor, setQuality'), 'setFogColor is returned');
ok(atmo.includes('if (scene.fog && scene.fog.color) setFogColor(scene.fog.color);'),
  'update syncs fog colour');
ok(atmo.includes('fogColor: \'#\' + uniforms.uFogColor.value.getHexString()'),
  'debug reports the sky fog colour');
ok(atmo.includes('fogMatch:'), 'debug reports fog/sky colour match');
// No new dome material/mesh: the same single dome ShaderMaterial is reused.
// Atmosphere S2 adds exactly one more ShaderMaterial: the instanced watercolor
// cloud pool (one draw call for all cloud quads); no per-cloud material.
ok((atmo.match(/new THREE\.ShaderMaterial\(/g) || []).length === 2,
  'one sky dome shader material + one S2 cloud-pool shader material (no extra draw)');
ok(atmo.includes('InstancedBufferGeometry') && atmo.includes('cloudPool'),
  'clouds share one instanced pool (one draw call)');

// ---- 2. Scene clear colour and sky share the fog colour object ------------
ok(game.includes('scene.background = scene.fog.color;'),
  'scene.background shares the live fog Color object');
const renderAt = game.lastIndexOf('if (post) post.render(); else renderer.render(scene, camera);');
const syncAt = game.lastIndexOf('atmosphere.setFogColor(scene.fog.color)');
ok(syncAt > 0 && renderAt > syncAt && renderAt - syncAt < 160,
  'fog colour syncs right before the frame render');

// ---- 3. Forced weather drives fog distance like seeded weather ------------
ok(game.includes('function atmoForcedWeather()'), 'shared forced weather state');
ok(game.includes('const shown = atmoForcedWeather() || weatherState;'),
  'weather applier reads forced weather');
ok(game.includes('weatherApplier.apply(shown)'), 'applier applies the shown weather');
const tickWeatherAt = game.indexOf('function tickWeather(dt)');
const tickUiAt = game.indexOf('function tickUi(dt)');
ok(tickWeatherAt > 0 && tickUiAt > tickWeatherAt
  && game.indexOf('tickWeather(dt);', tickUiAt) < tickUiAt + 60,
  'tickUi runs tickWeather (post-grade fog applier)');

// ---- 4. Fog distance follows time of day and weather (live math) ----------
const storm = weatherTargetAt([{ kind: 'storm', start: 0, end: 1 }], 0.5);
const clear = weatherTargetAt([{ kind: 'clear', start: 0, end: 1 }], 0.5);
const mist = weatherTargetAt([{ kind: 'mist', start: 0, end: 1 }], 0.5);
const makeFog = (near, far, hex) => ({
  near, far,
  color: {
    r: ((hex >> 16) & 255) / 255, g: ((hex >> 8) & 255) / 255, b: (hex & 255) / 255,
  },
});
const sun = { intensity: 3.25 };

// Noon base 105 / 700, Night base 70 / 470 (visual_grade.js presets).
for (const [label, baseNear, baseFar, hex] of [
  ['Noon', 105, 700, 0xc6c2b4],
  ['Night', 70, 470, 0x223446],
]) {
  const fog = makeFog(baseNear, baseFar, hex);
  const applier = createWeatherSceneApplier({ fog, sun });
  applier.apply(clear);
  near(fog.near, baseNear, 0.01, `${label} clear keeps base fog near`);
  near(fog.far, baseFar, 0.01, `${label} clear keeps base fog far`);
  applier.apply(storm);
  near(fog.near, baseNear * 0.45, 0.01, `${label} storm closes fog near`);
  near(fog.far, baseFar * 0.32, 0.01, `${label} storm closes fog far`);
  ok(fog.far < baseFar * 0.35, `${label} storm pulls the far plane in`);
  ok(fog.color.r !== ((hex >> 16) & 255) / 255 || fog.color.b !== (hex & 255) / 255,
    `${label} storm greys the fog colour`);
}

// Time of day changes distance at the same weather: noon far > night far.
{
  const noon = makeFog(105, 700, 0xc6c2b4);
  const night = makeFog(70, 470, 0x223446);
  const aN = createWeatherSceneApplier({ fog: noon, sun });
  const aT = createWeatherSceneApplier({ fog: night, sun });
  aN.apply(mist); aT.apply(mist);
  ok(noon.far > night.far, 'time of day drives fog far (noon farther than night)');
  ok(noon.near > night.near, 'time of day drives fog near');
  const noonMist = noon.far;
  aN.apply(storm);
  ok(noon.far < noonMist, 'weather drives fog far at the same time of day');
}

// Grade writer (composeGrade) rewrites the base every 0.12 s; weather must
// still win on the next applier call (the live frame order).
{
  const fog = makeFog(105, 700, 0xc6c2b4);
  const applier = createWeatherSceneApplier({ fog, sun });
  for (let i = 0; i < 5; i++) {
    fog.near = 105; fog.far = 700;
    fog.color.r = 0xc6 / 255; fog.color.g = 0xc2 / 255; fog.color.b = 0xb4 / 255;
    applier.apply(storm);
    near(fog.near, 105 * 0.45, 0.01, `storm fog near holds frame ${i}`);
    near(fog.far, 700 * 0.32, 0.01, `storm fog far holds frame ${i}`);
  }
}

console.log(`vfx_fog_sky_test PASS (${checks} checks)`);
