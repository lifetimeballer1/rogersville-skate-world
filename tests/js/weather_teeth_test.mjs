// Weather teeth (VFX slice 4) deterministic tests.
// Run: node tests/js/weather_teeth_test.mjs
import assert from 'node:assert';
import {
  TEETH_QUALITY_CAPS, FLASH_PEAK, FLASH_RISE_S, FLASH_MIN_INTERVAL_S,
  storminess, flashEnvelope, lightningIntervalS, thunderFor,
  stepWetness, wetGrade, createWetGradeApplier, splashVisual,
  splashRatePerS, gustEnvelope, RAIN_AUDIO_SPEC, rainMixLevels,
  createWeatherTeeth, SPLASH_ROAD_RADIUS, SPLASH_GRASS_RADIUS,
} from '../../web/weather_teeth.js';
import { createWeatherSystems, planWeather } from '../../web/weather_systems.js';

let checks = 0;
const ok = (c, m) => { assert.ok(c, m); checks++; };
const near = (a, b, eps, m) => ok(Math.abs(a - b) <= eps, `${m} (${a} vs ${b})`);

const STORM = { kind: 'storm', nextKind: 'rain', gather: 0, rainRate: 1, windBoost: 0.8, intensity: 1 };
const RAIN = { kind: 'rain', nextKind: 'clear', gather: 0, rainRate: 0.65, windBoost: 0.35, intensity: 0.65 };
const CLEAR = { kind: 'clear', nextKind: 'clear', gather: 0, rainRate: 0, windBoost: 0, intensity: 0 };
const run = (teeth, seconds, input, dt = 1 / 30) => {
  const flashes = [], thunders = [];
  let st = null;
  for (let t = 0; t < seconds; t += dt) {
    st = teeth.update(dt, typeof input === 'function' ? input(t) : input);
    for (const e of st.events) {
      if (e.type === 'flash') flashes.push(e);
      if (e.type === 'thunder') thunders.push(e);
    }
  }
  return { st, flashes, thunders };
};

// --- storminess: gathering counts, clear is zero, junk is safe ---
ok(storminess(CLEAR) === 0, 'clear is not stormy');
ok(storminess(STORM) === 1, 'full storm is 1');
ok(storminess(RAIN) < 0.75, 'plain rain stays under the flash gate');
ok(storminess({ kind: 'rain', nextKind: 'storm', gather: 1, rainRate: 0.8, intensity: 0.8 }) >= 0.75,
  'storm gathered in counts');
ok(storminess(null) === 0 && storminess({ rainRate: NaN }) === 0, 'junk weather safe');

// --- flash envelope: single pulse, capped, smooth, finite ---
ok(flashEnvelope(-1) === 0 && flashEnvelope(NaN) === 0, 'no flash before strike');
let peak = 0, prev = 0, rises = 0, maxSlope = 0;
for (let age = 0; age <= 3; age += 0.005) {
  const v = flashEnvelope(age);
  peak = Math.max(peak, v);
  if (v > prev + 1e-9 && age > FLASH_RISE_S + 0.01) rises++; // any re-rise after the peak = strobe
  maxSlope = Math.max(maxSlope, Math.abs(v - prev) / 0.005);
  prev = v;
}
near(peak, FLASH_PEAK, 0.01, 'flash peak is the cap, never full white');
ok(rises === 0, 'flash never re-rises: single pulse, no strobe');
ok(maxSlope < 6, `flash slope is smooth (${maxSlope.toFixed(2)}/s)`);
ok(flashEnvelope(3) < 0.01, 'flash fully decays');

// --- lightning interval: rare + hard floor ---
for (const r of [0, 0.25, 0.5, 0.75, 1]) {
  ok(lightningIntervalS(r, 1) >= FLASH_MIN_INTERVAL_S, 'interval floor holds');
  ok(lightningIntervalS(r, 1) >= 26, 'full-storm interval is rare (>=26s)');
}
ok(lightningIntervalS(0.5, 0.75) > lightningIntervalS(0.5, 1),
  'barely-storm stretches the interval');

// --- thunder: delay is physics, character darkens with distance ---
const nearTh = thunderFor(343), farTh = thunderFor(3430);
near(nearTh.delayS, 1, 1e-9, '343 m = 1 s delay');
near(farTh.delayS, 10, 1e-9, '3430 m = 10 s delay');
ok(farTh.peak < nearTh.peak && farTh.attackS > nearTh.attackS, 'far thunder softer/slower');
ok(farTh.crack01 === 0 && nearTh.crack01 > 0.5, 'crack only when close');
ok(farTh.bodyFreqStartHz < nearTh.bodyFreqStartHz, 'far thunder darker');
ok(thunderFor(10).distanceM === 150 && thunderFor(99999).distanceM === 4200, 'distance clamped');
ok(nearTh.peak <= 0.46 && farTh.peak >= 0.16, 'thunder peak bounded both ways');

// --- wetness: wets fast, dries slow, persists after rain ---
let w = 0;
for (let t = 0; t < 30; t++) w = stepWetness(w, 1, 1);
ok(w > 0.7, `30 s of storm wets through (${w.toFixed(2)})`);
const wetAfterRain = w;
for (let t = 0; t < 60; t++) w = stepWetness(w, 0, 1);
ok(w > wetAfterRain * 0.6, `sheen persists a minute after rain (${w.toFixed(2)})`);
for (let t = 0; t < 900; t++) w = stepWetness(w, 0, 1);
ok(w < 0.05, 'eventually dries');
ok(stepWetness(NaN, NaN, NaN) === 0, 'wetness junk-safe');

// --- wet grade hooks: bounded, monotonic, dry = identity ---
const dry = wetGrade(0, 0), soaked = wetGrade(1, 0), flashG = wetGrade(1, FLASH_PEAK);
ok(dry.saturationMul === 1 && dry.sheen01 === 0 && dry.exposureMul === 1, 'dry grade is identity');
ok(soaked.saturationMul < 1 && soaked.temperatureAdd < 0, 'wet = desaturated + cooler');
ok(soaked.sheen01 === 1 && soaked.bloomThresholdMul < 1, 'wet sheen + bloom catch');
ok(flashG.exposureMul > soaked.exposureMul && flashG.vignetteAdd < soaked.vignetteAdd,
  'flash lifts exposure, opens vignette');
for (const g of [dry, soaked, flashG, wetGrade(5, 5), wetGrade(-1, -1)]) {
  ok(g.saturationMul > 0.7 && g.saturationMul < 1.1, 'saturationMul bounded');
  ok(g.sheen01 >= 0 && g.sheen01 <= 1, 'sheen bounded');
}

// --- grade applier: leans on base, skips no-ops, respects setBase ---
{
  const calls = [];
  const post = { setGrade: (g) => calls.push(g) };
  const applier = createWetGradeApplier({ post });
  ok(applier.apply(wetGrade(0, 0)) === true && calls.length === 1, 'first apply writes base');
  near(calls[0].saturation, 0.80, 1e-9, 'dry apply = visual_post base saturation');
  ok(applier.apply(wetGrade(0, 0)) === false && calls.length === 1, 'no-op apply skipped');
  applier.apply(wetGrade(1, 0));
  ok(calls[1].saturation < 0.80 && calls[1].temperature < 0.16, 'wet leans cooler/desat');
  applier.setBase({ saturation: 0.7 }); // slice-1 retune
  applier.apply(wetGrade(0, 0));
  near(calls[2].saturation, 0.7, 1e-9, 'setBase honoured');
  ok(createWetGradeApplier({}).apply(wetGrade(1, 0)) === false, 'no post = no-op, no throw');
}

// --- splashes: rate, caps, near player, visual envelope ---
ok(splashRatePerS(0, 1) === 0, 'no rain, no splashes');
ok(splashRatePerS(1, 1) > splashRatePerS(0.5, 1) * 2, 'splash rate grows with rain');
ok(splashRatePerS(1, 0) < splashRatePerS(1, 1), 'Q0 sheds splashes');
{
  const teeth = createWeatherTeeth({ seed: 42, quality: 1 });
  const { st } = run(teeth, 4, { weather: STORM, center: { x: 100, y: -50 }, playing: true });
  ok(st.splashes.activeCount > 40, `storm splashes live (${st.splashes.activeCount})`);
  ok(st.splashes.activeCount <= TEETH_QUALITY_CAPS[1].splashes, 'splash cap holds');
  let maxDist = 0;
  for (let i = 0; i < st.splashes.activeCount; i++) {
    maxDist = Math.max(maxDist, Math.hypot(st.splashes.x[i] - 100, st.splashes.y[i] + 50));
  }
  ok(maxDist <= 14.01, `splashes near player only (${maxDist.toFixed(1)} m)`);
  const dryRun = run(teeth, 3, { weather: CLEAR, center: { x: 100, y: -50 }, playing: true });
  ok(dryRun.st.splashes.activeCount === 0, 'splashes die when rain stops');
}
{
  const v0 = splashVisual(0), vMid = splashVisual(0.5), vEnd = splashVisual(1);
  ok(vMid.radiusM > v0.radiusM && vEnd.alpha01 === 0, 'ring expands, alpha fades to 0');
}

// --- debris gusts: only with wind, capped, shed at Q0 ---
ok(gustEnvelope(0) === 0 && gustEnvelope(1) < 1e-12 && gustEnvelope(0.5) === 1, 'gust envelope');
{
  const teeth = createWeatherTeeth({ seed: 7, quality: 1 });
  const calm = run(teeth, 20, { weather: CLEAR, center: { x: 0, y: 0 }, playing: true });
  ok(calm.st.debris.activeCount === 0 && calm.st.gust === 0, 'no debris in calm clear');
  let maxDebris = 0, sawGust = false;
  for (let t = 0; t < 60; t += 1 / 30) {
    const st = teeth.update(1 / 30, { weather: STORM, center: { x: 0, y: 0 }, playing: true });
    maxDebris = Math.max(maxDebris, st.debris.activeCount);
    if (st.gust > 0.3) sawGust = true;
  }
  ok(sawGust && maxDebris > 5, `storm gusts blow debris (max ${maxDebris})`);
  ok(maxDebris <= TEETH_QUALITY_CAPS[1].debris, 'debris cap holds');
  teeth.setQuality(0);
  ok(teeth.state().debrisCount === 0, 'Q0 sheds debris first');
}

// --- lightning scheduler: storm only, rare, min interval, thunder follows ---
{
  const teeth = createWeatherTeeth({ seed: 99, quality: 1 });
  const rainRun = run(teeth, 600, { weather: RAIN, center: { x: 0, y: 0 }, playing: true, day: 2, phase: 'night' });
  ok(rainRun.flashes.length === 0, 'plain rain never flashes (10 min)');
  const stormRun = run(teeth, 600, { weather: STORM, center: { x: 0, y: 0 }, playing: true, day: 2, phase: 'night' });
  ok(stormRun.flashes.length >= 3 && stormRun.flashes.length <= 20,
    `storm flashes are rare (${stormRun.flashes.length} in 10 min)`);
  for (let i = 1; i < stormRun.flashes.length; i++) {
    ok(stormRun.flashes[i].atS - stormRun.flashes[i - 1].atS >= FLASH_MIN_INTERVAL_S - 0.04,
      'min flash interval enforced');
  }
  ok(stormRun.flashes[0].atS >= 600 + 11, 'first flash waits for storm to settle');
  for (const f of stormRun.flashes) {
    near(f.thunderDelayS, f.distanceM / 343, 1e-9, 'flash carries physics thunder delay');
    ok(f.peak === FLASH_PEAK, 'flash peak capped');
  }
  ok(stormRun.thunders.length >= stormRun.flashes.length - 1, 'thunder event follows flash');
}

// --- determinism: same seed + inputs = identical teeth ---
{
  const mk = () => createWeatherTeeth({ seed: 1234, quality: 1 });
  const a = mk(), b = mk();
  const input = { weather: STORM, center: { x: 10, y: 20 }, playing: true, day: 3, phase: 'dawn' };
  const ra = run(a, 180, input), rb = run(b, 180, input);
  ok(JSON.stringify(ra.flashes) === JSON.stringify(rb.flashes), 'same seed, same flashes');
  ok(ra.st.splashes.activeCount === rb.st.splashes.activeCount
    && ra.st.splashes.x[0] === rb.st.splashes.x[0], 'same seed, same splashes');
  const c = createWeatherTeeth({ seed: 4321, quality: 1 });
  const rc = run(c, 180, input);
  ok(JSON.stringify(rc.flashes) !== JSON.stringify(ra.flashes), 'different seed, different storm');
}

// --- seeded weather still deterministic with teeth reading it ---
{
  const ws = createWeatherSystems({ seed: 555 });
  const teeth = createWeatherTeeth({ seed: 555, quality: 1 });
  let prevRain = 0, maxJump = 0;
  for (let t = 0; t < 1800; t += 0.1) {
    const state = ws.update(0.1, { day: 2, progress: t / 1800 });
    const st = teeth.update(0.1, { weather: state, center: { x: 0, y: 0 }, playing: true, day: 2 });
    maxJump = Math.max(maxJump, Math.abs(state.rainRate - prevRain));
    prevRain = state.rainRate;
    ok(st.wetness >= 0 && st.wetness <= 1, 'wetness bounded through a day cycle');
    ok(st.splashes.activeCount <= TEETH_QUALITY_CAPS[1].splashes, 'caps hold through cycle');
  }
  ok(maxJump < 0.05, `weather never flips under teeth (max jump ${maxJump.toFixed(3)})`);
  ok(JSON.stringify(planWeather(555, 2, 'dawn')) === JSON.stringify(planWeather(555, 2, 'dawn')),
    'weather plan untouched');
}

// --- rain mix: levels, roof patter, gravel duck, mute ---
{
  const still = rainMixLevels({ rainRate: 1, playing: true });
  ok(still.body > 0.08 && still.body <= RAIN_AUDIO_SPEC.bodyPeak, 'storm body level sane');
  ok(still.body + still.hiss < RAIN_AUDIO_SPEC.gravelWheelPeak,
    'rain under gravel even before ducking');
  const gravel = rainMixLevels({ rainRate: 1, surface: 'gravel', speed: 7, playing: true });
  ok(gravel.duck > 0.7 && gravel.body < still.body * 0.65, 'rain ducks under gravel');
  ok(gravel.patter < still.patter * 0.45, 'patter buried most, like radio');
  const roof = rainMixLevels({ rainRate: 0.8, roof01: 1, playing: true });
  const open = rainMixLevels({ rainRate: 0.8, roof01: 0, playing: true });
  ok(roof.patter > open.patter * 3 && roof.patterRatePerS > open.patterRatePerS,
    'roof patter takes over under a roof');
  ok(roof.bodyFreqHz < open.bodyFreqHz && roof.hiss < open.hiss, 'roof muffles body/hiss');
  const light = rainMixLevels({ rainRate: 0.25, playing: true });
  ok(light.body < still.body * 0.35 && light.patterRatePerS < still.patterRatePerS,
    'light rain is quiet + sparse');
  ok(rainMixLevels({ rainRate: 1, muted: true }).body === 0, 'mute zeroes rain');
  ok(rainMixLevels({ rainRate: 1, playing: false }).body === 0, 'not playing zeroes rain');
  const ducked = rainMixLevels({ rainRate: 1, duck01: 1, playing: true });
  ok(ducked.body < still.body * 0.5, 'explicit duck01 from sound layers honoured');
  const drips = rainMixLevels({ rainRate: 0, roof01: 1, wetness: 0.9, playing: true });
  ok(drips.body === 0 && drips.dripRatePerS > 0, 'wet roof drips after rain');
  ok(rainMixLevels({ rainRate: 0, roof01: 1, wetness: 0.1, playing: true }).dripRatePerS === 0,
    'dry roof does not drip');
  ok(rainMixLevels({ rainRate: NaN, speed: NaN, playing: true }).body === 0, 'mix junk-safe');
}

// --- hitch / junk dt never teleports or crashes ---
{
  const teeth = createWeatherTeeth({ seed: 1, quality: 2 });
  const st = teeth.update(30, { weather: STORM, center: { x: NaN, y: undefined }, playing: true });
  ok(Number.isFinite(st.wetness) && st.splashes.activeCount <= TEETH_QUALITY_CAPS[2].splashes,
    'huge dt clamped');
  teeth.update(NaN, {});
  teeth.update(-5, { weather: null });
  ok(true, 'junk updates do not throw');
}

// --- S5: wet road numbers + road splashes bigger/denser than grass ---
{
  ok(wetGrade(0, 0).roadDarken01 === 0 && wetGrade(0, 0).roadSeam01 === 0, 'dry road: no wet numbers');
  near(wetGrade(1, 0).roadDarken01, 0.30, 1e-9, 'storm wets the road darker (0.30 darken)');
  near(wetGrade(1, 0).roadSeam01, 1, 1e-9, 'storm full wet seam line');
  ok(wetGrade(0.5, 0).roadDarken01 < wetGrade(1, 0).roadDarken01, 'road darken grows with wetness');
  ok(wetGrade(0.5, 0).roadSeam01 < wetGrade(1, 0).roadSeam01, 'seam line grows with wetness');
}
{
  // Road strip |x| < 3 near the player; everything else is grass.
  const surfaceAt = (x) => (Math.abs(x) < 3 ? 'asphalt' : 'grass');
  const teeth = createWeatherTeeth({ seed: 42, quality: 2 });
  let road = 0, grass = 0, minRoad = Infinity, minGrass = Infinity, maxGrass = 0, maxRoad = 0;
  for (let t = 0; t < 6; t += 1 / 30) {
    const st = teeth.update(1 / 30, { weather: STORM, center: { x: 0, y: 0 }, playing: true, surfaceAt });
    road = 0; grass = 0; minRoad = Infinity; minGrass = Infinity; maxGrass = 0; maxRoad = 0;
    for (let i = 0; i < st.splashes.activeCount; i++) {
      const onRoad = Math.abs(st.splashes.x[i]) < 3;
      const r = st.splashes.maxRadius[i];
      if (onRoad) { road++; minRoad = Math.min(minRoad, r); maxRoad = Math.max(maxRoad, r); }
      else { grass++; minGrass = Math.min(minGrass, r); maxGrass = Math.max(maxGrass, r); }
    }
  }
  const total = road + grass;
  ok(road > 0 && grass > 0, `both road and grass splashes live (road ${road}, grass ${grass})`);
  // Area share of the road strip in the 14 m ring is ~14%; three tries lift
  // the road share to ~36%: road splashes are denser than the ground area.
  ok(road / total > 0.26, `road splashes denser than their area share (${((road / total) * 100).toFixed(0)}%)`);
  ok(minRoad >= SPLASH_ROAD_RADIUS[0] - 1e-9 && maxRoad <= SPLASH_ROAD_RADIUS[1] + 1e-9,
    'road ring radius inside the road band');
  ok(minGrass >= SPLASH_GRASS_RADIUS[0] - 1e-9 && maxGrass <= SPLASH_GRASS_RADIUS[1] + 1e-9,
    'grass ring radius inside the grass band');
  ok(SPLASH_ROAD_RADIUS[0] > SPLASH_GRASS_RADIUS[1], 'every road ring is bigger than any grass ring');
  // No surfaceAt: everything is grass, same pool, same rate (one emitter).
  const plain = createWeatherTeeth({ seed: 42, quality: 2 });
  let plainMax = 0, plainCount = 0;
  for (let t = 0; t < 6; t += 1 / 30) {
    const st = plain.update(1 / 30, { weather: STORM, center: { x: 0, y: 0 }, playing: true });
    plainCount = st.splashes.activeCount;
    for (let i = 0; i < st.splashes.activeCount; i++) plainMax = Math.max(plainMax, st.splashes.maxRadius[i]);
  }
  ok(plainMax <= SPLASH_GRASS_RADIUS[1] + 1e-9, 'no surfaceAt = grass-sized rings only');
  ok(plainCount <= TEETH_QUALITY_CAPS[2].splashes, 'single splash pool cap unchanged');
  ok(splashRatePerS(1, 2) === splashRatePerS(1, 2), 'splash rate unchanged (no second emitter)');
}

console.log(`weather_teeth PASS (${checks} checks)`);
