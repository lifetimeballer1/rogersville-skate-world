// VFX slice 5: dead infrastructure + dread (web/dread.js) and the lamp
// emissive split in web/visual_dressing.js. Pure math; no browser needed
// except a headless THREE scene for the dressing lamp buckets.
// Run: node tests/js/dread_test.mjs
import assert from 'node:assert/strict';
import * as THREE from '../../web/three.module.js';
import {
  DREAD_EVENT_KINDS, LAMP_STATE_FRACTIONS,
  clamp01, dreadBand, normalizeDreadInputs, dreadTarget, dreadOutputs,
  dreadPostPatch, dreadEventFor, createDreadController,
  lampStateFor, lampLevel, lampEmissiveIntensity, lampGlowOpacity,
  windowStateFor, towerBlink, smokeColumn, hollowEyeGlint, hollowBreath,
} from '../../web/dread.js';
// visual_dressing.js imports bare 'three' (browser importmap); map it to the
// vendored module for node, then import dynamically.
import { register } from 'node:module';
import { readFileSync } from 'node:fs';
const threeUrl = new URL('../../web/three.module.js', import.meta.url).href;
register('data:text/javascript,' + encodeURIComponent(
  `export async function resolve(spec, ctx, next) {
     if (spec === 'three') return { url: ${JSON.stringify(threeUrl)}, shortCircuit: true };
     return next(spec, ctx);
   }`));
const { createVisualDressing } = await import('../../web/visual_dressing.js');
const { createWorldDressing } = await import('../../web/world_dressing.js');

let checks = 0;
const ok = (cond, msg) => { checks += 1; assert.ok(cond, msg); };
const near = (a, b, eps, msg) => ok(Math.abs(a - b) <= eps, `${msg} (${a} vs ${b})`);

// ---- 1. Dread scalar: bounded, monotonic in every input --------------------
const calm = { night: 0, interestScore: 0, hollowDist: Infinity, hollowCount: 0, storm: 0, health01: 1 };
ok(dreadTarget(calm) === 0, 'calm day dread is 0');
const worst = { night: 1, interestScore: 11, hollowDist: 2, hollowCount: 8, storm: 1, health01: 0.02 };
ok(dreadTarget(worst) > 0.85 && dreadTarget(worst) <= 1, 'worst case high but bounded');
for (const [key, lo, hi] of [
  ['night', 0, 1], ['interestScore', 0, 11], ['storm', 0, 1],
]) {
  const base = { night: 0.6, interestScore: 4, hollowDist: 30, hollowCount: 2, storm: 0.2, health01: 0.8 };
  ok(dreadTarget({ ...base, [key]: hi }) > dreadTarget({ ...base, [key]: lo }),
    `dread rises with ${key}`);
}
{
  const base = { night: 1, interestScore: 4, storm: 0, health01: 1 };
  ok(dreadTarget({ ...base, hollowDist: 5, hollowCount: 3 })
    > dreadTarget({ ...base, hollowDist: 45, hollowCount: 3 }), 'closer Hollow, more dread');
  ok(dreadTarget({ ...base, hollowDist: 20, hollowCount: 6 })
    > dreadTarget({ ...base, hollowDist: 20, hollowCount: 1 }), 'more Hollow, more dread');
  ok(dreadTarget({ ...base, hollowDist: Infinity, hollowCount: 0, health01: 0.1 })
    > dreadTarget({ ...base, hollowDist: Infinity, hollowCount: 0, health01: 1 }),
    'hurt raises dread');
  // Hollow pressure is a night pressure.
  const day = dreadTarget({ night: 0, hollowDist: 5, hollowCount: 3, health01: 1 });
  const night = dreadTarget({ night: 1, hollowDist: 5, hollowCount: 3, health01: 1 });
  ok(night > day + 0.15, 'same Hollow is far worse at night');
  // No single input maxes dread alone.
  ok(dreadTarget({ night: 1, health01: 1 }) < 0.5, 'night alone is not max dread');
  ok(dreadTarget({ night: 0, storm: 1, health01: 1 }) < 0.35, 'storm alone is not max');
  // Garbage inputs never produce NaN.
  ok(Number.isFinite(dreadTarget({ night: 'x', health01: NaN, hollowDist: 'y' })), 'garbage-safe');
  ok(Number.isFinite(dreadTarget()), 'empty inputs safe');
  ok(normalizeDreadInputs({ interestScore: 4 }).interest > 0.3, 'neutral Interest still presses');
  ok(normalizeDreadInputs({ health: 50 }).health01 === 0.5, 'health 0..100 accepted');
  ok(dreadBand(0) === 'quiet' && dreadBand(1) === 'overwhelming', 'bands span');
}

// ---- 2. Outputs: modest caps, visibility stays very good -------------------
{
  const o0 = dreadOutputs(0);
  const o1 = dreadOutputs(1, worst);
  ok(o0.fog.densityMul === 1 && o0.vignette === 0.15, 'zero dread = neutral look');
  ok(o1.fog.densityMul <= 1.6, 'fog density cap keeps visibility');
  ok(o1.fog.farMul >= 0.7, 'fog far plane never soup');
  ok(o1.fog.creekMul > o1.fog.densityMul, 'creek fog thickens more than general fog');
  ok(o1.vignette <= 0.45, 'vignette cap');
  ok(o1.static.grain <= 0.015, 'grain cap');
  ok(o1.grade.exposureMul >= 0.9, 'exposure barely drops');
  ok(o1.grade.saturationMul < 1 && o1.grade.temperatureAdd < 0, 'grade cools/desaturates');
  ok(o1.event.ratePerMin > o0.event.ratePerMin, 'events get more frequent');
  ok(o1.event.meanIntervalSec >= 20, 'events stay sparse even at max dread');
  ok(o0.event.meanIntervalSec >= 240, 'resting events are rare');
  ok(o1.vignettePulse.amplitude > 0 && o1.vignettePulse.rateHz < 2, 'hurt pulse, no strobe');
  const patch = dreadPostPatch(o1, { saturation: 1.1, contrast: 1.05, temperature: 0.1 });
  ok(patch.saturation < 1.1 && patch.contrast > 1.05 && patch.temperature < 0.1,
    'post patch nudges preset, shaped for setGrade');
  ok(patch.vignette === o1.vignette && patch.grain === o1.static.grain, 'patch carries vignette/grain');
  // Monotonic outputs.
  let prev = dreadOutputs(0);
  for (let d = 0.1; d <= 1.001; d += 0.1) {
    const o = dreadOutputs(d);
    ok(o.fog.densityMul >= prev.fog.densityMul && o.vignette >= prev.vignette
      && o.static.radio >= prev.static.radio, `outputs monotonic at ${d.toFixed(1)}`);
    prev = o;
  }
}

// ---- 3. Controller smoothing + seeded sparse events ------------------------
{
  const c = createDreadController({ seed: 42 });
  let out;
  for (let i = 0; i < 60; i++) out = c.update(1 / 60, worst); // 1 s of worst
  ok(out.dread > 0.4 && out.dread < out.target, 'dread attacks over ~1 s, not instantly');
  for (let i = 0; i < 60 * 10; i++) out = c.update(1 / 60, calm); // 10 s calm
  ok(out.dread < 0.15, 'dread ebbs slowly back down');
  // Deterministic event sequence for a seed; floor on spacing.
  const seq = (seed) => Array.from({ length: 40 }, (_, i) => dreadEventFor(seed, i, 0.8));
  assert.deepEqual(seq(7), seq(7)); checks += 1;
  ok(seq(7).some((e, i) => e.kind !== seq(8)[i].kind || e.delaySec !== seq(8)[i].delaySec),
    'different seed, different events');
  for (const e of seq(7)) {
    ok(DREAD_EVENT_KINDS.includes(e.kind), 'event kind known');
    ok(e.delaySec >= 6, 'event delay floor');
  }
  ok(seq(7).every((e) => e.kind !== 'radio-voice-ghost' || e.dread >= 0.45),
    'voice ghost only at high dread');
  // Controller actually fires events over a long run, sparsely.
  const c2 = createDreadController({ seed: 3 });
  let fired = 0;
  for (let t = 0; t < 3600; t += 0.25) if (c2.update(0.25, worst).event) fired += 1;
  ok(fired >= 20 && fired <= 200, `events fire sparsely (${fired}/hour at worst)`);
}

// ---- 4. Lamps: mostly dead, sporadic flicker, seeded -----------------------
{
  const counts = { dead: 0, flicker: 0, dim: 0, steady: 0 };
  const N = 4000;
  for (let i = 0; i < N; i++) counts[lampStateFor(99, i).state] += 1;
  for (const [state, frac] of Object.entries(LAMP_STATE_FRACTIONS)) {
    near(counts[state] / N, frac, 0.03, `lamp fraction ${state}`);
  }
  ok(counts.dead / N > 0.65, 'most lamps are dead');
  assert.deepEqual(lampStateFor(5, 'lamp-12'), lampStateFor(5, 'lamp-12')); checks += 1;

  // Dead lamps never light, day or night, any dread.
  const dead = Array.from({ length: 200 }, (_, i) => lampStateFor(1, i)).find((l) => l.state === 'dead');
  for (let t = 0; t < 300; t += 0.37) {
    ok(lampLevel(dead, t, { dread: 1 }) === 0, 'dead lamp stays dead');
    ok(lampGlowOpacity(dead, t, { night: 1 }) === 0, 'dead lamp has no glow pool');
  }
  ok(lampEmissiveIntensity(dead, 10, { night: 1 }) < 0.05, 'dead head is dark glass');

  // Flicker lamps: mostly dark, sometimes lit, never a steady burn.
  const flickers = Array.from({ length: 400 }, (_, i) => lampStateFor(2, i))
    .filter((l) => l.state === 'flicker').slice(0, 12);
  ok(flickers.length >= 8, 'found flicker lamps to sample');
  for (const lamp of flickers) {
    let lit = 0; let samples = 0; let peak = 0;
    for (let t = 0; t < 600; t += 0.05) {
      const lv = lampLevel(lamp, t);
      if (lv > 0.05) lit += 1;
      peak = Math.max(peak, lv);
      samples += 1;
    }
    ok(lit / samples < 0.12, `flicker duty is sporadic (${(lit / samples).toFixed(3)})`);
    ok(lit > 0 && peak > 0.3, 'flicker lamp does sometimes catch');
    // Dread makes it try less.
    let litDread = 0;
    for (let t = 0; t < 600; t += 0.05) if (lampLevel(lamp, t, { dread: 1 }) > 0.05) litDread += 1;
    ok(litDread <= lit, 'dread worsens flicker');
  }
  // Steady/dim behave; night scales emissive to ~0 by day.
  const steady = Array.from({ length: 400 }, (_, i) => lampStateFor(3, i)).find((l) => l.state === 'steady');
  const dim = Array.from({ length: 400 }, (_, i) => lampStateFor(3, i)).find((l) => l.state === 'dim');
  ok(lampLevel(steady, 5) > 0.7, 'steady lamp burns');
  ok(lampLevel(dim, 5) > 0.15 && lampLevel(dim, 5) < lampLevel(steady, 5), 'dim lamp is dim');
  ok(lampEmissiveIntensity(steady, 5, { night: 0 }) === 0, 'no emissive by day');
  ok(lampEmissiveIntensity(steady, 5, { night: 1 }) > 3, 'steady emissive matches old night scale');
}

// ---- 5. Windows / tower / smoke / Hollow hooks -----------------------------
{
  for (let i = 0; i < 500; i++) {
    ok(windowStateFor(9, i, { safePoi: false }).lit === false, 'non-safe windows never lit');
  }
  let litSafe = 0;
  for (let i = 0; i < 500; i++) if (windowStateFor(9, i, { safePoi: true }).lit) litSafe += 1;
  ok(litSafe / 500 > 0.25 && litSafe / 500 < 0.55, 'safe POI lights a minority of windows');
  const w = Array.from({ length: 50 }, (_, i) => windowStateFor(9, i, { safePoi: true, night: 1 }))
    .find((x) => x.lit);
  ok(w.steady && w.emissiveIntensity > 1, 'safe window steady warm, not flicker');

  // Tower: mostly dark, brief pulse each period, double-blink at high dread.
  let on = 0;
  for (let t = 0; t < 60; t += 0.02) if (towerBlink(t).level > 0.1) on += 1;
  ok(on / 3000 < 0.12 && on > 0, 'tower beacon mostly dark, still blinks');
  ok(towerBlink(0.95, { dread: 0 }).level === 0, 'no second blink at low dread');
  ok(towerBlink(0.95, { dread: 0.9 }).level > 0.3, 'double-blink at high dread');

  const calmSmoke = smokeColumn({ storm: 0, dread: 0 });
  const stormSmoke = smokeColumn({ storm: 1, dread: 1 });
  ok(stormSmoke.driftSpeed > calmSmoke.driftSpeed, 'storm bends smoke');
  ok(stormSmoke.heightM < calmSmoke.heightM, 'storm flattens smoke');
  ok(stormSmoke.darkness > calmSmoke.darkness, 'dread smoke is darker');

  const glintNear = hollowEyeGlint({ dist: 8, facing01: 1, night: 1, dread: 0.8, t: 2 });
  const glintFar = hollowEyeGlint({ dist: 60, facing01: 1, night: 1, dread: 0.8, t: 2 });
  const glintAway = hollowEyeGlint({ dist: 8, facing01: 0, night: 1, dread: 0.8, t: 2 });
  ok(glintNear.level > 0.3 && glintFar.level === 0 && glintAway.level === 0,
    'eye-glint needs close + facing + night');
  ok(hollowEyeGlint({ dist: 8, facing01: 1, night: 0, t: 2 }).level === 0, 'no glint by day');

  const breath = hollowBreath({ dist: 3, t: 0.2, exertion: 0.5 });
  ok(breath.rateHz > 0.16 && breath.audioGain > 0, 'breath audible close');
  ok(hollowBreath({ dist: 80, t: 0.2 }).audioGain === 0, 'breath inaudible far');
  ok(hollowBreath({ dist: 3, t: 0, exertion: 1 }).rateHz
    > hollowBreath({ dist: 3, t: 0, exertion: 0 }).rateHz, 'exertion quickens breath');
}

// ---- 6. One lamp system: world_dressing owns the lamps ----------------
// Street lamps (mostly dead, 7 lit near the base corridor and strip) live in
// web/world_dressing.js. visual_dressing.js must build no lamps/grass and its
// litLamps hook is a no-op; world_dressing makes no lights and keeps night
// glow warm and additive only for the lit minority.
{
  const scene = new THREE.Scene();
  const town = {
    spawn: { x: 0, y: 0 },
    roads: [{ highway: 'residential', pts: [[-400, 0], [400, 0]] }],
    buildings: [], water: [],
  };
  const dressing = createVisualDressing({ scene, town, groundHeight: () => 0, quality: 2 });
  let lights = 0;
  scene.traverse((o) => { if (o.isLight) lights += 1; });
  ok(lights === 0, 'street dressing adds no lights');
  const dbg = dressing.debug();
  ok(dbg.lamps === undefined, 'visual_dressing builds no lamp records');
  ok(dbg.grass === undefined, 'visual_dressing builds no grass grid');
  ok(Array.isArray(dressing.litLamps()) && dressing.litLamps().length === 0,
    'visual_dressing litLamps hook is an empty no-op');
  const oldLampMeshes = [];
  scene.traverse((o) => { if (o.name && /Dressing_(lamp|grass)/.test(o.name)) oldLampMeshes.push(o.name); });
  ok(oldLampMeshes.length === 0, 'no Dressing_lamp / Dressing_grass meshes remain');
  ok(typeof dressing.setDread === 'function', 'dressing.setDread hook stays safe');
  dressing.setDread(0.9);
  dressing.update(0.1);
  dressing.setDread(0);
  dressing.dispose();

  const ws = new THREE.Scene();
  const realTown = JSON.parse(readFileSync(new URL('../../town.json', import.meta.url), 'utf8'));
  const layout = JSON.parse(readFileSync(new URL('../../data/game/layout_corridor.json', import.meta.url), 'utf8'));
  const scatter = JSON.parse(readFileSync(new URL('../../data/game/zone_scatter.json', import.meta.url), 'utf8'));
  const placement = JSON.parse(readFileSync(new URL('../../data/game/placement.json', import.meta.url), 'utf8'));
  const wd = createWorldDressing({
    scene: ws, town: realTown, layout, scatter, placement,
    groundAuthority: { height: () => 0, register: () => () => {} }, quality: 2,
  });
  let wdLights = 0;
  ws.traverse((o) => { if (o.isLight) wdLights += 1; });
  ok(wdLights === 0, 'world dressing lamps add no lights');
  const wdbg = wd.debug();
  ok(wdbg.lamps.total > 500, `lamps placed (${wdbg.lamps.total})`);
  ok(wdbg.lamps.dead > wdbg.lamps.total * 0.98, 'world lamps are mostly dead');
  ok(wdbg.lamps.lit >= 2 && wdbg.lamps.lit <= 8, `a few world lamps lit (${wdbg.lamps.lit})`);
  ok(wd.litLamps().length === wdbg.lamps.lit, 'litLamps returns exactly the lit minority');
  wd.setPreset('Night');
  const glow = [];
  ws.traverse((o) => { if (o.isInstancedMesh && o.name === 'world-dressing-glow') glow.push(o); });
  ok(glow.length === 1 && glow[0].visible === true, 'night glow mesh visible');
  ok(glow[0].material.blending === THREE.AdditiveBlending
    && glow[0].material.toneMapped === false, 'night glow is warm additive');
  ok(glow[0].count === wdbg.lamps.lit, 'glow only on the lit lamps');
  wd.setPreset('Noon');
  ok(glow[0].visible === false, 'glow hidden by day');
  wd.dispose();
}

console.log(`dread_test: ${checks} checks passed`);
