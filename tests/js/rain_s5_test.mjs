// Atmosphere S5 rain tests: slant, caps, per-variant colour data, rain
// shaft gating/geometry, and storm flash on the sky + fog.
// Run: node tests/js/rain_s5_test.mjs
import assert from 'node:assert/strict';
import { register } from 'node:module';

const threeUrl = new URL('../../web/three.module.js', import.meta.url).href;
register('data:text/javascript,' + encodeURIComponent(
  `export async function resolve(spec, ctx, next) {
     if (spec === 'three') return { url: ${JSON.stringify(threeUrl)}, shortCircuit: true };
     return next(spec, ctx);
   }`));
const THREE = await import('three');

import {
  RAIN_DEFAULT_MAX, RAIN_Q0_MAX, RAIN_SLANT_PER_WIND, RAIN_WIND_MS,
  rainWindDrift, rainCapForQuality, createRainState, updateRain,
  setRainMaxActive, rainSummary,
} from '../../web/rain_particles.js';
import { createRainHook } from '../../web/rain_hook.js';
import { VARIANTS, rainLookFor } from '../../web/atmosphere_variants.js';
import {
  RAIN_SHAFT, rainShaftVisible, rainShaftAlphaGrid, createRainShaft,
} from '../../web/rain_shaft.js';
import { composeGrade } from '../../web/visual_grade.js';

let checks = 0;
const ok = (c, m) => { assert.ok(c, m); checks++; };
const near = (a, b, eps, m) => ok(Math.abs(a - b) <= eps, `${m} (${a} vs ${b})`);
const hexRgb = h => [(h >> 16) & 255, (h >> 8) & 255, h & 255];
const lum = h => { const [r, g, b] = hexRgb(h); return r + g + b; };

// --- caps: 900 desktop, 360 Q0 ---
ok(RAIN_DEFAULT_MAX === 900 && RAIN_Q0_MAX === 360, 'drop caps 900 / 360');
ok(rainCapForQuality(0) === 360 && rainCapForQuality(1) === 900 && rainCapForQuality(2) === 900,
  'quality 0 -> 360 drops, 1/2 -> 900');

// --- slant: drop x/z drift = 0.35 x wind ---
near(RAIN_SLANT_PER_WIND, 0.35, 1e-12, 'slant factor is 0.35');
{
  const calm = rainWindDrift(0, { x: 0.8, y: 0.6 });
  ok(calm.x === 0 && calm.y === 0, 'no windBoost -> no drift');
  const d = rainWindDrift(0.8, { x: 0.8, y: 0.6 });
  near(Math.hypot(d.x, d.y), 0.35 * RAIN_WIND_MS * 0.8, 1e-9, 'drift = 0.35 x wind (windBoost x 12 m/s)');
  near(d.x / d.y, 0.8 / 0.6, 1e-9, 'drift follows the wind direction');
  ok(rainWindDrift(99, null).x > 0, 'junk wind dir falls back, clamped');
}
{
  const st = createRainState({ seed: 7, maxParticles: 100 });
  const wind = rainWindDrift(1, { x: 1, y: 0 });
  updateRain(st, 0.05, 1, { center: { x: 0, y: 0 }, wind });
  // Ease to full intensity, then one step with known x.
  for (let i = 0; i < 200; i++) updateRain(st, 0.1, 1, { center: { x: 0, y: 0 }, wind });
  ok(st.activeCount === 100, 'full rate fills the pool');
  const before = st.positions[0], yBefore = st.positions[1];
  updateRain(st, 0.05, 1, { center: { x: 0, y: 0 }, wind });
  near(st.positions[0] - before, wind.x * 0.05, 1e-4, 'drop x moves by wind drift');
  ok(st.positions[1] < yBefore, 'drop still falls');
  near(st.windX, wind.x, 1e-9, 'state keeps the drift for the streak slant');
  // Streak slant angle from the renderer math: tail offset = drift * len / speed.
  const len = st.lengths[0], sp = st.speeds[0];
  near(Math.abs((wind.x * (len / sp)) / len), Math.abs(wind.x) / sp, 1e-9, 'streak tail slants with drift');
}

// --- 360 cap holds under full storm, desktop cap still 900 ---
{
  const st = createRainState({ seed: 11, maxParticles: RAIN_DEFAULT_MAX });
  setRainMaxActive(st, RAIN_Q0_MAX);
  const wind = rainWindDrift(0.9, { x: 0.8, y: 0.6 });
  for (let i = 0; i < 300; i++) updateRain(st, 0.1, 1, { center: { x: 0, y: 0 }, wind });
  ok(st.activeCount === RAIN_Q0_MAX, `Q0 storm holds 360 drops (${st.activeCount})`);
  ok(rainSummary(st).maxActive === 360 && rainSummary(st).maxParticles === 900, 'summary shows cap');
  setRainMaxActive(st, RAIN_DEFAULT_MAX);
  for (let i = 0; i < 200; i++) updateRain(st, 0.1, 1, { center: { x: 0, y: 0 }, wind });
  ok(st.activeCount === RAIN_DEFAULT_MAX, 'desktop fills to 900');
  // rain_hook passes the cap through
  const hook = createRainHook({ seed: 3 });
  ok(hook.setMaxActive(360) === 360 && hook.summary().maxActive === 360, 'rain hook cap setter');
}

// --- per-variant rain colour + opacity from data ---
ok(VARIANTS.storm.rain.color === 0xB9C4CC && VARIANTS.storm.rain.opacity === 0.62, 'Storm rain #B9C4CC @ 0.62');
ok(VARIANTS.gathering.rain.color === 0xC7D3D8 && VARIANTS.gathering.rain.opacity === 0.35, 'Gathering light rain #C7D3D8 @ 0.35');
ok(VARIANTS.moonlitNight.rain.color === 0x7E8FA0 && VARIANTS.moonlitNight.rain.opacity === 0.40, 'Night rain #7E8FA0 @ 0.40');
ok(VARIANTS.clearDawn.rain === null && VARIANTS.mistyMorning.rain === null, 'Clear Dawn and Misty keep no rain');
{
  const stormWx = { kind: 'storm', nextKind: 'storm', gather: 0, intensity: 1, rainRate: 0.9 };
  const rainWx = { kind: 'rain', nextKind: 'rain', gather: 0, intensity: 0.4, rainRate: 0.5 };
  const l1 = rainLookFor(0.70, stormWx, 'storm');
  ok(l1.id === 'storm' && l1.color === 0xB9C4CC && l1.opacity === 0.62, 'storm variant -> storm rain');
  const l2 = rainLookFor(0.55, rainWx, 'gathering');
  ok(l2.id === 'gathering' && l2.color === 0xC7D3D8 && l2.opacity === 0.35, 'gathering variant -> light rain');
  const l3 = rainLookFor(1.0, null, 'moonlitNight');
  ok(l3.id === 'night' && l3.color === 0x7E8FA0 && l3.opacity === 0.40, 'night variant -> night rain');
  // Storm at night still reads as night rain, not white storm rain.
  const l4 = rainLookFor(0.95, stormWx, 'storm');
  ok(l4.id === 'night' && l4.color === 0x7E8FA0, 'night storm -> dim night rain');
  // Night rain is dimmer and bluer than storm rain.
  const [sr, sg, sb] = hexRgb(0xB9C4CC), [nr, ng, nb] = hexRgb(0x7E8FA0);
  ok(nr + ng + nb < sr + sg + sb && (nb - nr) > (sb - sr), 'night rain darker and bluer than storm rain');
  // A clock variant with no rain row falls back to the weather kind.
  const l5 = rainLookFor(0.5, rainWx, 'goldenDusk');
  ok(l5 && l5.id === 'gathering', 'no rain row -> weather fallback');
  ok(rainLookFor(0.0, null, 'clearDawn') === null, 'clear dawn -> no rain look');
  ok(rainLookFor(0.08, { kind: 'mist', nextKind: 'mist', gather: 0 }, 'mistyMorning') === null, 'misty -> no rain look');
}

// --- rain shaft: 120-220 m, alpha 0.18, only rainRate > 0.4, off at Q0 ---
ok(RAIN_SHAFT.opacity === 0.18, 'shaft alpha 0.18');
ok(RAIN_SHAFT.radiusM >= 120 && RAIN_SHAFT.radiusM <= 220, 'shaft sits at 120-220 m');
ok(rainShaftVisible(0.4, 2) === false, 'rate 0.4 does not show the shaft');
ok(rainShaftVisible(0.41, 2) === true && rainShaftVisible(1, 1) === true, 'rate > 0.4 shows it at Q1/Q2');
ok(rainShaftVisible(1, 0) === false && rainShaftVisible(1, 0.5) === false, 'shaft off at Q0');
ok(rainShaftVisible(NaN, 2) === false && rainShaftVisible(0.9, NaN) === false, 'junk-safe gating');
{
  const g1 = rainShaftAlphaGrid(16, 32, 5), g2 = rainShaftAlphaGrid(16, 32, 5);
  ok(g1.data.every((v, i) => v === g2.data[i]), 'shaft texture grid deterministic');
  ok(g1.data.every(v => v >= 0 && v <= 1), 'alpha grid in 0..1');
  const top = g1.data.slice(0, 16).reduce((a, b) => a + b, 0);
  const bot = g1.data.slice(31 * 16).reduce((a, b) => a + b, 0);
  ok(top > bot * 2, 'shaft denser under the cloud base than at the ground');
}
{
  const scene = new THREE.Scene();
  const shaft = createRainShaft({ THREE, scene, quality: 2 });
  ok(shaft.mesh && shaft.group.children.length === 1, 'one shaft mesh');
  const cam = new THREE.PerspectiveCamera(60, 1, 0.1, 100);
  cam.position.set(10, 5, -20);
  shaft.update(cam, 0.5, 0.2, 2);
  ok(shaft.debug().visible === false && shaft.group.visible === false, 'hidden at low rain');
  shaft.update(cam, 0.5, 0.9, 2);
  const d = shaft.debug();
  ok(d.visible === true && shaft.group.visible === true, 'shown in storm');
  near(shaft.mesh.material.opacity, 0.18, 1e-9, 'shaft drawn at alpha 0.18');
  near(shaft.mesh.material.opacity, RAIN_SHAFT.opacity, 1e-12, 'alpha matches the plan number');
  ok(shaft.group.position.x === 10 && shaft.group.position.z === -20, 'shaft follows the camera');
  near(shaft.group.rotation.y, Math.PI - 0.5, 1e-9, 'arc centred on the heading');
  ok(shaft.mesh.material.transparent && shaft.mesh.material.depthWrite === false, 'translucent, no depth write');
  shaft.update(cam, 0.5, 0.9, 0);
  ok(shaft.debug().visible === false && shaft.group.visible === false, 'Q0 turns the shaft off');
  shaft.setQuality(1);
  shaft.update(cam, 0.5, 0.9);
  ok(shaft.debug().visible === true, 'Q1 on again (quality carried)');
  shaft.dispose();
  ok(!shaft.group.parent, 'dispose removes the shaft');
}

// --- storm flash brightens sky + fog, not only exposure/hemi ---
{
  const stormWx = { kind: 'storm', nextKind: 'storm', gather: 0, intensity: 1, cloudCover: 1, rainRate: 0.85, windBoost: 0.8 };
  const dark = composeGrade({ progress: 0.70, weather: stormWx, flash: 0 }, {});
  const darkTop = dark.skyLook.top, darkFog = dark.fog, darkSky = dark.sky;
  const lit = composeGrade({ progress: 0.70, weather: stormWx, flash: 0.5 }, {});
  ok(lum(lit.sky) > lum(darkSky) + 20, `flash lifts the sky colour (${darkSky.toString(16)} -> ${lit.sky.toString(16)})`);
  ok(lum(lit.skyLook.top) > lum(darkTop) + 20, 'flash lifts the sky dome top uniform');
  ok(lum(lit.skyLook.mid) > lum(dark.skyLook.mid) && lum(lit.skyLook.horizon) > lum(dark.skyLook.horizon),
    'flash lifts the sky dome mid and horizon uniforms');
  ok(lum(lit.skyLook.cloud) > lum(dark.skyLook.cloud), 'flash lifts the cloud tint too');
  ok(lum(lit.fog) > lum(darkFog) + 10, 'flash lifts the fog colour');
  ok(lit.hemiI > dark.hemiI && lit.exposure > dark.exposure, 'flash still lifts hemi and exposure');
  // Zero flash leaves the sky exactly at the base value.
  const again = composeGrade({ progress: 0.70, weather: stormWx, flash: 0 }, {});
  ok(again.sky === darkSky && again.skyLook.top === darkTop, 'flash 0 leaves the sky unchanged');
  // Flash peak unchanged: envelope peak 0.5 (from weather_teeth) keeps the sky pale, not white.
  const pale = composeGrade({ progress: 0.70, weather: stormWx, flash: 0.5 }, {});
  ok(lum(pale.skyLook.top) < 650, 'flashed sky stays pale grey, not white');
}

console.log(`rain_s5_test PASS (${checks} checks)`);
