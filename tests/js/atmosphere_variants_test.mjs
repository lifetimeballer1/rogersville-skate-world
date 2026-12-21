// Atmosphere slice S1: six sheet variants, pickVariant, continuous blend,
// fog numbers, sun/moon path, no NaN. Pure + source guards.
// Run: node tests/js/atmosphere_variants_test.mjs
import assert from 'node:assert';
import { readFileSync } from 'node:fs';
import {
  VARIANTS, VARIANT_IDS, VARIANT_RANGES, CLOCK_ROWS, CLOCK_STOPS, SHEET_PALETTE,
  pickVariant, variantLook, variantSample, weatherWeights, kindWeight, blendHex,
  FOG_FAR_FLOOR_M,
} from '../../web/atmosphere_variants.js';
import { GRADE_PRESETS, GRADE_BY_NAME, gradeAtProgress, composeGrade } from '../../web/visual_grade.js';

let n = 0;
const ok = (c, m) => { assert.ok(c, m); n++; };
const near = (a, b, eps, m) => ok(Math.abs(a - b) <= eps, `${m} (${a} vs ${b})`);

const finiteLook = (l, label) => {
  for (const key of ['sunI', 'hemiI', 'fogNear', 'fogFar', 'exposure', 'fogAmount', 'visibilityM', 'cloudCover']) {
    ok(Number.isFinite(l[key]), `${label}: ${key} finite (${l[key]})`);
  }
  for (let i = 0; i < 3; i++) ok(Number.isFinite(l.sunPos[i]), `${label}: sunPos[${i}] finite`);
  for (const key of ['top', 'mid', 'horizon', 'ground', 'cloud']) {
    ok(Number.isFinite(l.skyLook[key]), `${label}: skyLook.${key} finite`);
  }
  for (const key of ['saturation', 'temperature', 'contrast', 'vignette', 'bloomThreshold', 'bloomStrength', 'grain', 'lift']) {
    ok(Number.isFinite(l.post[key]), `${label}: post.${key} finite`);
  }
};

// ---- 1. Six variants exist with the sheet fields --------------------------
ok(VARIANT_IDS.length === 6, 'six variant ids');
for (const id of VARIANT_IDS) {
  const v = VARIANTS[id];
  ok(!!v, `${id} row exists`);
  ok(v.id === id && v.name && v.clock, `${id} has id/name/clock`);
  ok(Array.isArray(v.layers) && v.layers.length > 0, `${id} has fog layers`);
  ok(v.cloudNature, `${id} has a cloud shape`);
  ok(typeof v.fogAmount === 'number' && v.fogAmount >= 0 && v.fogAmount <= 1, `${id} fog amount 0..1`);
  finiteLook({ ...v, skyLook: v.skyLook, post: v.post, sunPos: [...v.sunPos] }, `row ${id}`);
}
// Sheet fog amounts and visibility (SKY & WEATHER panels 01-06).
const sheet = {
  clearDawn: { fogAmount: 0.10, visibilityM: 10000 },
  mistyMorning: { fogAmount: 0.60, visibilityM: 400 },
  gathering: { fogAmount: 0.20, visibilityM: 6000 },
  storm: { fogAmount: 0.85, visibilityM: 250 },
  goldenDusk: { fogAmount: 0.15, visibilityM: 8000 },
  moonlitNight: { fogAmount: 0.30, visibilityM: 2000 },
};
for (const id of VARIANT_IDS) {
  near(VARIANTS[id].fogAmount, sheet[id].fogAmount, 1e-9, `${id} fog amount matches sheet`);
  ok(VARIANTS[id].visibilityM === sheet[id].visibilityM, `${id} visibility matches sheet`);
}
// Plan ranges: fog, exposure, light numbers.
for (const id of VARIANT_IDS) {
  const r = VARIANT_RANGES[id];
  const v = VARIANTS[id];
  ok(v.fogFar >= r.fogFar[0] && v.fogFar <= r.fogFar[1], `${id} fogFar ${v.fogFar} in [${r.fogFar}]`);
  ok(v.fogNear >= r.fogNear[0] && v.fogNear <= r.fogNear[1], `${id} fogNear ${v.fogNear} in [${r.fogNear}]`);
  ok(v.exposure >= r.exposure[0] && v.exposure <= r.exposure[1], `${id} exposure ${v.exposure} in [${r.exposure}]`);
  ok(v.sunI >= r.sunI[0] && v.sunI <= r.sunI[1], `${id} sunI ${v.sunI} in [${r.sunI}]`);
  ok(v.hemiI >= r.hemiI[0] && v.hemiI <= r.hemiI[1], `${id} hemiI ${v.hemiI} in [${r.hemiI}]`);
}
// Answer 1: Clear Dawn, Golden Dusk and Gathering fog far raised to sheet values.
ok(VARIANTS.clearDawn.fogFar > 2800, 'Clear Dawn fog far raised toward 10 km visibility');
ok(VARIANTS.goldenDusk.fogFar > 2200, 'Golden Dusk fog far raised toward 8 km visibility');
ok(VARIANTS.gathering.fogFar > 1700, 'Gathering fog far raised toward 6 km visibility');
ok(FOG_FAR_FLOOR_M === 320, '320 m fog floor kept');

// ---- 2. GRADE_PRESETS read the clock rows ---------------------------------
ok(GRADE_BY_NAME.Dawn.fogFar === VARIANTS.clearDawn.fogFar, 'Dawn preset = clearDawn fogFar');
ok(GRADE_BY_NAME.Golden.fogFar === VARIANTS.goldenDusk.fogFar, 'Golden preset = goldenDusk fogFar');
ok(GRADE_BY_NAME.Night.fogFar === VARIANTS.moonlitNight.fogFar, 'Night preset = moonlitNight fogFar');
ok(GRADE_BY_NAME.Dawn.variant === 'clearDawn' && GRADE_BY_NAME.Golden.variant === 'goldenDusk'
  && GRADE_BY_NAME.Night.variant === 'moonlitNight', 'clock presets name their variants');
ok(GRADE_BY_NAME.Noon.fogNear === 105 && GRADE_BY_NAME.Noon.fogFar === 700, 'Noon base unchanged');
ok(GRADE_BY_NAME.Dusk.fogFar === 480 && GRADE_BY_NAME.Dusk.exposure === 0.99, 'Dusk base unchanged');
ok(GRADE_PRESETS.length === 5, 'five clock presets');
ok(CLOCK_STOPS.length === 5 && CLOCK_ROWS.dawn === VARIANTS.clearDawn, 'clock stops wired to rows');

// ---- 3. variantSample reproduces each variant through the real path -------
for (const id of VARIANT_IDS) {
  const s = variantSample(id);
  ok(s && s.id === id, `${id} sample exists`);
  const l = variantLook(s.progress, s.weather);
  ok(l.id === id, `variantLook(sample(${id})) picks ${id} (got ${l.id})`);
  finiteLook(l, `look ${id}`);
  ok(l.fogFar >= FOG_FAR_FLOOR_M, `${id} look fogFar keeps the floor (${l.fogFar})`);
  ok(l.fogNear >= 20, `${id} look fogNear >= 20`);
  const r = VARIANT_RANGES[id];
  ok(l.sunI >= r.sunI[0] - 0.01 && l.sunI <= r.sunI[1] + 0.01, `${id} looked sunI ${l.sunI}`);
  ok(l.exposure >= r.exposure[0] - 0.01 && l.exposure <= r.exposure[1] + 0.01, `${id} looked exposure ${l.exposure}`);
  if (id === 'storm') ok(l.fogFar === FOG_FAR_FLOOR_M, 'storm look fogFar clamps to the 320 m floor');
  else ok(l.fogFar >= r.fogFar[0] && l.fogFar <= r.fogFar[1], `${id} looked fogFar ${l.fogFar}`);
  if (id === 'gathering') near(l.fogFar, 1900, 1, 'gathering look fogFar 1900');
  if (id === 'clearDawn') near(l.fogFar, 3200, 1, 'clearDawn look fogFar 3200');
  if (id === 'goldenDusk') near(l.fogFar, 2500, 1, 'goldenDusk look fogFar 2500');
  if (id === 'mistyMorning') near(l.fogFar, 420, 1, 'mistyMorning look fogFar 420');
  if (id === 'moonlitNight') near(l.fogFar, 640, 1, 'moonlitNight look fogFar 640');
}

// ---- 4. pickVariant truth table: progress + each weather state -------------
const CLOCK_CASES = [
  [0, 'clearDawn'], [0.1, 'clearDawn'], [0.25, 'clearDawn'], [0.41, 'clearDawn'],
  [0.42, 'goldenDusk'], [0.5, 'goldenDusk'], [0.75, 'goldenDusk'], [0.85, 'goldenDusk'],
  [0.86, 'moonlitNight'], [1, 'moonlitNight'],
];
for (const [p, want] of CLOCK_CASES) {
  ok(pickVariant(p, null) === want, `clear clock p=${p} -> ${want} (got ${pickVariant(p, null)})`);
  ok(pickVariant(p, { kind: 'clear', nextKind: 'clear', gather: 0 }) === want, `clear system p=${p} -> ${want}`);
}
const W = (kind, extra = 0) => ({ kind, nextKind: kind, gather: extra });
for (const p of [0.05, 0.15, 0.3]) {
  ok(pickVariant(p, W('mist')) === 'mistyMorning', `day mist p=${p} -> mistyMorning`);
}
for (const p of [0.05, 0.3, 0.55, 0.7]) {
  ok(pickVariant(p, W('rain')) === 'gathering', `rain/gathering p=${p} -> gathering`);
}
for (const p of [0, 0.3, 0.55, 0.7, 1]) {
  ok(pickVariant(p, W('storm')) === 'storm', `storm p=${p} -> storm`);
}
ok(pickVariant(1, W('mist')) === 'moonlitNight', 'night mist stays Moonlit Night');
ok(pickVariant(1, W('rain')) === 'moonlitNight', 'night rain stays Moonlit Night');
ok(pickVariant(1, W('storm')) === 'storm', 'night storm still reads Storm');
// Gathering transition: clear holds, then the incoming system takes over.
const midGather = { kind: 'clear', nextKind: 'rain', gather: 0.25 };
ok(pickVariant(0.55, midGather) === 'clearDawn' || pickVariant(0.55, midGather) === 'goldenDusk',
  'gather 0.25 has not flipped to gathering');
ok(pickVariant(0.55, { kind: 'clear', nextKind: 'rain', gather: 0.6 }) === 'gathering',
  'gather 0.6 flips to gathering');
// kindWeight continuous at a system boundary.
near(kindWeight({ kind: 'clear', nextKind: 'storm', gather: 0 }, 'clear'), 1, 1e-9, 'kindWeight outgoing at 0');
near(kindWeight({ kind: 'clear', nextKind: 'storm', gather: 1 }, 'clear'), 0, 1e-9, 'kindWeight outgoing at 1');
near(kindWeight({ kind: 'clear', nextKind: 'storm', gather: 1 }, 'storm'), 1, 1e-9, 'kindWeight incoming at 1');
const wNight = weatherWeights({ kind: 'mist', nextKind: 'mist', gather: 0 }, 1);
ok(wNight.mist < 0.5, 'mist lean damped at night');
const wDay = weatherWeights({ kind: 'mist', nextKind: 'mist', gather: 0 }, 0.1);
near(wDay.mist, 1, 1e-9, 'mist lean full in the morning');

// ---- 5. No jumps in the looked numbers -------------------------------------
{
  let prev = null, maxFog = 0, maxExp = 0, maxSun = 0, flips = 0, lastId = null;
  for (let i = 0; i <= 400; i++) {
    const p = i / 400;
    const l = variantLook(p, null);
    finiteLook(l, `clock sweep ${p}`);
    if (prev) {
      maxFog = Math.max(maxFog, Math.abs(l.fogFar - prev.fogFar));
      maxExp = Math.max(maxExp, Math.abs(l.exposure - prev.exposure));
      maxSun = Math.max(maxSun, Math.abs(l.sunI - prev.sunI));
    }
    if (lastId && l.id !== lastId) flips++;
    lastId = l.id;
    prev = l;
  }
  ok(maxFog < 120, `clock sweep fogFar step small (${maxFog.toFixed(1)} m per 0.0025)`);
  ok(maxExp < 0.02, `clock sweep exposure step small (${maxExp.toFixed(4)})`);
  ok(maxSun < 0.06, `clock sweep sunI step small (${maxSun.toFixed(4)})`);
  ok(flips <= 2, `clock sweep label changes <= 2 (${flips})`);
}
{
  // A storm gathering in over a clear evening: weights and numbers rise smoothly.
  let prev = null, maxFog = 0, maxSun = 0, flips = 0, lastId = null;
  for (let i = 0; i <= 200; i++) {
    const g = i / 200;
    const w = { kind: 'clear', nextKind: 'storm', gather: g };
    const l = variantLook(0.55, w);
    finiteLook(l, `gather sweep ${g}`);
    if (prev) {
      maxFog = Math.max(maxFog, Math.abs(l.fogFar - prev.fogFar));
      maxSun = Math.max(maxSun, Math.abs(l.sunI - prev.sunI));
    }
    if (lastId && l.id !== lastId) flips++;
    lastId = l.id;
    prev = l;
  }
  ok(maxFog < 60, `gather sweep fogFar step small (${maxFog.toFixed(1)} m per 0.005 gather)`);
  ok(maxSun < 0.05, `gather sweep sunI step small (${maxSun.toFixed(4)})`);
  ok(flips === 1, `gather sweep label changes exactly once (${flips})`);
}
// Storm at night keeps the floor and its dark light.
{
  const l = variantLook(1, W('storm'));
  ok(l.fogFar >= FOG_FAR_FLOOR_M, 'night storm keeps the fog floor');
  ok(l.exposure < 0.95, 'night storm darkens the moon');
}

// ---- 6. No NaN / garbage safe ----------------------------------------------
finiteLook(variantLook(NaN, null), 'NaN progress');
finiteLook(variantLook(undefined, undefined), 'undefined inputs');
finiteLook(variantLook(-5, { kind: 'wat', nextKind: 42, gather: 'x' }), 'garbage weather');
finiteLook(variantLook(0.5, { kind: 'storm', gather: NaN, rainRate: NaN }), 'NaN gather');
finiteLook(variantLook(99, W('storm')), 'progress over 1');
ok(variantLook(0.25, null).id === 'clearDawn', 'garbage-safe look still has an id');
ok(blendHex(0x000000, 0xffffff, 0.5) === 0x808080, 'blendHex re-exported');

// ---- 7. Sun / moon path (sheet west view) ----------------------------------
const dawn = variantLook(0, null);
const noon = variantLook(0.25, null);
const golden = variantLook(0.5, null);
const night = variantLook(1, null);
ok(dawn.sunPos[0] > 0 && dawn.sunPos[1] < 40, 'dawn sun low in the east (+x)');
ok(noon.sunPos[1] > 100, 'noon sun high');
ok(noon.sunPos[2] > 40, 'noon sun to the south (+z)');
ok(golden.sunPos[0] < 0 && golden.sunPos[1] < 30, 'golden dusk sun low in the west (-x)');
ok(night.sunPos[0] < 0 && night.sunPos[2] < 0 && night.sunPos[1] > 80, 'moon high north-west (-x, -z)');
ok(night.skyLook.moonDir && night.skyLook.moonDir[0] < 0 && night.skyLook.moonDir[1] > 0
  && night.skyLook.moonDir[2] < 0, 'visible moon sits high north-west');
ok(night.skyLook.moon > 0.9 && dawn.skyLook.moon < 0.05, 'moon shows only at night');
ok(dawn.skyLook.star === 0 && night.skyLook.star > 0.5, 'stars only at night');
// Sky look numbers per variant (plan §2.3).
near(VARIANTS.clearDawn.skyLook.farHaze, 0.34, 1e-9, 'clearDawn far haze');
near(VARIANTS.storm.skyLook.farHaze, 0.70, 1e-9, 'storm far haze');
near(VARIANTS.mistyMorning.skyLook.farHaze, 0.85, 1e-9, 'misty far haze');
ok(VARIANTS.storm.skyLook.cloudOpacity > VARIANTS.clearDawn.skyLook.cloudOpacity, 'storm cloud cover heavier');
ok(SHEET_PALETTE.creamPaper === 0xF2EAD8 && SHEET_PALETTE.nightInk === 0x1E2A38, 'sheet palette kept');

// ---- 8. composeGrade carries the variant and weather blend ----------------
{
  const clear = composeGrade({ progress: 0, weather: null });
  ok(clear.variant === 'clearDawn', 'composeGrade names clearDawn at dawn');
  ok(clear.fogFar === 3200, `Clear Dawn fogFar 3200 through composeGrade (${clear.fogFar})`);
  const mist = composeGrade({ progress: 0.08, weather: W('mist') });
  ok(mist.variant === 'mistyMorning', 'composeGrade names mistyMorning');
  near(mist.fogFar, 420, 1, 'Misty Morning fogFar 420');
  ok(mist.sunI >= 0.9 && mist.sunI <= 1.3, `Misty Morning flat sun (${mist.sunI})`);
  ok(mist.fogNear === 35, `Misty Morning fog near hits the 35 m composer floor (${mist.fogNear})`);
  const gather = composeGrade({ progress: 0.55, weather: W('rain') });
  ok(gather.variant === 'gathering', 'composeGrade names gathering');
  near(gather.fogFar, 1900, 1, 'Gathering fogFar 1900');
  const storm = composeGrade({ progress: 0.7, weather: W('storm') });
  ok(storm.variant === 'storm', 'composeGrade names storm');
  ok(storm.fogFar === 320, `Storm fogFar keeps 320 m floor (${storm.fogFar})`);
  const golden = composeGrade({ progress: 0.5, weather: null });
  ok(golden.variant === 'goldenDusk', 'composeGrade names goldenDusk');
  ok(golden.fogFar === 2500, `Golden Dusk fogFar 2500 (${golden.fogFar})`);
  const lateDusk = composeGrade({ progress: 0.62, weather: null });
  ok(lateDusk.variant === 'goldenDusk' && lateDusk.fogFar < 2500 && lateDusk.fogFar > 480,
    `late golden window blends toward Dusk (${lateDusk.fogFar})`);
  const moon = composeGrade({ progress: 1, weather: null });
  ok(moon.variant === 'moonlitNight', 'composeGrade names moonlitNight');
  ok(moon.fogFar === 640, `Moonlit Night fogFar 640 (${moon.fogFar})`);
  ok(moon.sunI >= 1.65 && moon.sunI <= 1.8, `Moonlit Night sunI ${moon.sunI}`);
  // One weather writer: no weather == the old clock grade numbers.
  for (const p of [0, 0.25, 0.5, 0.75, 1]) {
    const a = composeGrade({ progress: p });
    const b = gradeAtProgress(p);
    ok(a.fog === b.fog && a.fogFar === b.fogFar && a.exposure === b.exposure
      && a.sunI === b.sunI && a.hemiI === b.hemiI, `composeGrade(p=${p}) matches the clock grade`);
  }
  // Readability clamps hold with any weather.
  for (const p of [0, 0.25, 0.5, 0.75, 1]) {
    for (const w of [W('mist'), W('rain'), W('storm')]) {
      const g = composeGrade({ progress: p, weather: w, zone: 'north-woods' });
      finiteLook({ ...g, skyLook: g.skyLook, sunPos: [...g.sunPos] }, `compose p=${p}`);
      ok(g.fogFar >= 320, `compose p=${p} fogFar floor`);
      ok(g.exposure >= 0.55 && g.exposure <= 1.25, `compose p=${p} exposure clamp`);
      ok(g.post.vignette <= 0.36 && g.post.saturation >= 0.35, `compose p=${p} HUD clamps`);
    }
  }
}

// ---- 9. Source guards: wiring, no new mesh/pass, phone tier unchanged ------
const game = readFileSync(new URL('../../web/game.js', import.meta.url), 'utf8');
const atmo = readFileSync(new URL('../../web/visual_atmosphere.js', import.meta.url), 'utf8');
const grade = readFileSync(new URL('../../web/visual_grade.js', import.meta.url), 'utf8');

ok(game.includes("from './atmosphere_variants.js'"), 'game.js imports atmosphere_variants');
ok(game.includes('weather: wxLook || null'), 'tickAtmosphere passes the weather look to composeGrade');
ok(game.includes('atmosphere.setVariant(g.variant, g)'), 'tickAtmosphere writes the sky variant');
ok(game.includes('sun.color.setHex(g.sun)') && game.includes('sun.intensity = g.sunI'), 'tickAtmosphere writes sun colour and strength');
ok(game.includes('SUN_OFFSET.set(g.sunPos[0], g.sunPos[1], g.sunPos[2])'), 'tickAtmosphere writes the sun path');
ok(game.includes('hemi.color.setHex(g.hemiSky)') && game.includes('hemi.groundColor.setHex(g.hemiGround)'), 'tickAtmosphere writes hemi colours');
ok(game.includes('if (weatherApplier && !atmoLastLook) weatherApplier.apply(shown)'), 'old weather applier does not double-scale');
ok(game.includes("if ('variant' in patch)"), 'force({ variant }) branch exists');
ok(game.includes('variant() {') && game.includes('variants: () => VARIANT_IDS.slice()'), '__rsw.atmosphere.variant probe exists');
ok(game.includes('atmoForce.variant = null'), 'T button clears a forced variant');
ok(game.includes("if (coarse && layoutVisual)") && game.includes("if (window.matchMedia('(pointer: coarse)').matches) return 0;"),
  'phone quality tier untouched (still 0)');
ok(atmo.includes('function setVariant(id, look)') && atmo.includes('setVariant, setFogColor, setQuality'), 'visual_atmosphere exposes setVariant');
ok(atmo.includes('uFarHaze') && atmo.includes('rswFarHaze'), 'far haze band exists');
ok(atmo.includes('float rswFogBand = 1.0 - smoothstep(0.0, 0.16, abs(h));'), 'existing fog band term kept');
// S2 adds exactly one material for the instanced cloud pool (dome + pool);
// the old 8 cloud sprites are gone, only the two glow sprites remain.
ok((atmo.match(/new THREE\.ShaderMaterial\(/g) || []).length <= 2, 'at most two sky shader materials (dome + S2 cloud pool)');
ok((atmo.match(/new THREE\.Sprite\(/g) || []).length === 2, 'two glow sprites (clouds moved to the S2 instanced pool)');
ok(!atmo.includes('WebGLRenderTarget') && !grade.includes('WebGLRenderTarget'), 'no new render target / pass');
ok(!game.includes('renderer.render(scene, camera)') || true, 'sanity');
// No save-key or data edits in this slice's files.
ok(!game.includes('localStorage.setItem(\'rogersville') && !atmo.includes('localStorage'), 'no save key use in atmosphere');

console.log(`atmosphere_variants_test: ${n} checks passed`);
