// The grade (VFX slice 1): dark, eerie, post-apocalyptic art direction as
// pure data + math. No THREE, no DOM — daynight.js, game.js TOD presets,
// visual_atmosphere sky looks and visual_post defaults all read from here
// so the whole town shares one grade instead of warm sun-bleached defaults.
//
// Pillars (plan 2026-12-17): warmth = safety (only fire/lamps/windows bloom),
// desaturate + cooler shadows, darker dusk/night, blue-grey fog, zone tints
// by light only. Visibility stays very good: fog far never collapses and
// the composer clamps vignette/saturation so the HUD and road stay readable.
//
// Ink-and-watercolor cohesion (2026-12-20): the v4 cast is baked with warm
// paper highlights and cool wash shadows. Day presets lean a little more
// toward that Alabama watercolor (muted chroma, paper warmth) while dusk
// and night keep the readability floors the earlier passes locked in.
//
// Atmosphere slice S1 (2026-12-21): the clock numbers now come from
// atmosphere_variants.js (sheet variants 01 Clear Dawn, 05 Golden Dusk,
// 06 Moonlit Night; Noon and Dusk keep their shipped values). composeGrade
// also takes `weather` and blends toward the Misty Morning / Gathering Rain
// Clouds / Storm rows through variantLook(), so fog, sun, hemisphere,
// exposure and post have one continuous source and never jump.

import {
  CLOCK_ROWS, variantLook, blendHex as blendHexBase,
  FOG_FAR_FLOOR_M, EXPOSURE_FLOOR, EXPOSURE_CEIL,
} from './atmosphere_variants.js';

const clamp = (v, lo, hi) => Math.min(hi, Math.max(lo, Number.isFinite(v) ? v : lo));
const clamp01 = v => clamp(v, 0, 1);
const lerp = (a, b, t) => a + (b - a) * t;

export function blendHex(a, b, t) {
  return blendHexBase(a, b, t);
}

// Progress: 0 dawn, .25 noon, .5 golden, .75 dusk, 1 night (daynight.js).
// Sun stays warm (it is the last safe thing); everything it touches cools.
// Dusk readability note: the old dusk crushed the ground to a black void and
// the saturated low sun turned the road into a red slab. Sun desaturates and
// eases, hemisphere lifts into visible dark green-brown, and the post
// shadow-lift guarantees no pure-black ground.
// Night readability note (Tension 2026-12-18): night must be darker.
// Blue-grey moonlight + ambient fill still carry the ground and road edges;
// warmth comes only from live lamps/fire. Colours are desaturated so asphalt
// reads grey, not a blue slab.
const PRESET_META = [
  { name: 'Dawn', icon: '\u{1F305}', p: 0, row: CLOCK_ROWS.dawn },
  { name: 'Noon', icon: '\u2600\uFE0F', p: 0.25, row: CLOCK_ROWS.noon },
  { name: 'Golden', icon: '\u{1F307}', p: 0.5, row: CLOCK_ROWS.golden },
  { name: 'Dusk', icon: '\u{1F306}', p: 0.75, row: CLOCK_ROWS.dusk },
  { name: 'Night', icon: '\u{1F319}', p: 1, row: CLOCK_ROWS.night },
];

export const GRADE_PRESETS = Object.freeze(PRESET_META.map(({ name, icon, p, row }) => Object.freeze({
  name, icon, p,
  sun: row.sun, sunI: row.sunI, sunPos: Object.freeze([...row.sunPos]),
  hemiSky: row.hemiSky, hemiGround: row.hemiGround, hemiI: row.hemiI,
  fog: row.fog, fogNear: row.fogNear, fogFar: row.fogFar, sky: row.sky, exposure: row.exposure,
  variant: row.id,
  post: Object.freeze({ ...row.post }),
})));

export const GRADE_BY_NAME = Object.freeze(
  Object.fromEntries(GRADE_PRESETS.map(g => [g.name, g])));

// Cool ink-wash shadows, warm paper highlights: safety glows, shade does not.
// Arrays are visual_post shadowTint/highlightTint (added post-ACES).
export const GRADE_TINTS = Object.freeze({
  shadowTint: Object.freeze([-0.005, -0.002, 0.007]),
  highlightTint: Object.freeze([0.024, 0.013, -0.005]),
});

// S8 phone screen pass (one HDR target + one composite; no prepass, no bloom).
// Ink and paper tint plus the soft value-band ladder, shared by visual_post.js
// and the tests so the phone look reads one set of numbers.
export const PHONE_PASS = Object.freeze({
  ink: Object.freeze([0.035, 0.027, 0.022]),
  paper: Object.freeze([1.0, 0.93, 0.82]),
  bands: 4,
  bandSoftness: 0.75,
  bandStrength: 0.55,
  vignetteMax: 0.36,
});

// Zone identity by light only (same models, different air). fogMix is how
// far the preset fog leans toward the zone fog colour.
export const ZONE_TINTS = Object.freeze({
  homestead: Object.freeze({ fog: 0xbfae94, fogMix: 0.22, saturationAdd: 0.04, temperatureAdd: 0.05, vignetteAdd: -0.03 }),
  'farm-belt': Object.freeze({ fog: 0xb3b096, fogMix: 0.18, saturationAdd: 0.0, temperatureAdd: 0.01, vignetteAdd: 0.0 }),
  'strip-downtown': Object.freeze({ fog: 0xa8a49a, fogMix: 0.26, saturationAdd: -0.06, temperatureAdd: -0.03, vignetteAdd: 0.03 }),
  'lake-shallows': Object.freeze({ fog: 0x93a8a4, fogMix: 0.30, saturationAdd: -0.03, temperatureAdd: -0.05, vignetteAdd: 0.02 }),
  'north-woods': Object.freeze({ fog: 0x77877c, fogMix: 0.30, saturationAdd: -0.05, temperatureAdd: -0.04, vignetteAdd: 0.05 }),
});

const NUM_KEYS = ['sunI', 'hemiI', 'fogNear', 'fogFar', 'exposure'];
const HEX_KEYS = ['sun', 'hemiSky', 'hemiGround', 'fog', 'sky'];
const POST_KEYS = ['saturation', 'temperature', 'contrast', 'vignette', 'bloomThreshold', 'bloomStrength', 'grain', 'lift'];

// Interpolated grade at day progress. Writes into `out` when given.
export function gradeAtProgress(progress, out = {}) {
  const p = clamp01(progress === undefined ? 0.25 : progress);
  let i = 0;
  while (i < GRADE_PRESETS.length - 2 && p > GRADE_PRESETS[i + 1].p) i += 1;
  const a = GRADE_PRESETS[i], b = GRADE_PRESETS[i + 1];
  const f = clamp01((p - a.p) / ((b.p - a.p) || 1));
  out.name = f < 0.5 ? a.name : b.name;
  out.p = p;
  for (const k of NUM_KEYS) out[k] = lerp(a[k], b[k], f);
  for (const k of HEX_KEYS) out[k] = blendHex(a[k], b[k], f);
  out.sunPos = out.sunPos || [0, 0, 0];
  for (let j = 0; j < 3; j++) out.sunPos[j] = lerp(a.sunPos[j], b.sunPos[j], f);
  out.post = out.post || {};
  for (const k of POST_KEYS) out.post[k] = lerp(a.post[k], b.post[k], f);
  return out;
}

export function progressForPhase(name) {
  const g = GRADE_BY_NAME[name];
  return g ? g.p : 0.25;
}

// One composer for every atmosphere lean, so post/fog have exactly one
// writer per frame: base grade -> zone tint -> wet (weather teeth grade)
// -> dread outputs -> lightning flash. `wet` is weather_teeth wetGrade(),
// `dread` is dread.js dreadOutputs(); both optional/null-safe.
// Returns absolute fog/exposure/hemi + a visual_post setGrade patch.
export function composeGrade({ progress = 0.25, zone = null, wet = null, dread = null, flash = 0, canopy = 0, weather = null } = {}, out = {}) {
  // Clock base + weather lean in one continuous look (atmosphere_variants.js).
  // With no weather it equals gradeAtProgress(progress) exactly.
  const look = variantLook(progress, weather, out._look || (out._look = {}));
  const clock = gradeAtProgress(progress, out._base || (out._base = {}));
  const base = look;
  const zt = ZONE_TINTS[zone] || null;
  const f = clamp01(flash);

  // Century canopy: under mature trees the air goes greener and the
  // light dims (slice 4). Daylight-weighted — dawn/dusk lean less,
  // night almost not at all, so the darker-night verdict stands.
  const p01 = clamp01(progress);
  const daylight = clamp01(Math.sin(Math.PI * clamp(p01 / 0.92, 0, 1)));
  const canopyDay = clamp01(canopy) * daylight;
  out.canopy = canopyDay;
  let fog = base.fog;
  if (canopyDay > 0) fog = blendHex(fog, 0x93a487, canopyDay * 0.34);
  if (zt) fog = blendHex(fog, zt.fog, zt.fogMix * (1 - clamp01(progress) * 0.55));
  // Wet fields darken/cool toward the pale-fields wet fog (rain_particles).
  if (wet) fog = blendHex(fog, 0x8d968f, clamp01(wet.fogGreyAdd) * 0.8);
  if (dread && dread.fog) fog = blendHex(fog, 0x5d6d7d, clamp01(dread.fog.coolShift) * 0.5);
  if (f > 0) fog = blendHex(fog, 0xc7d2dc, f * 0.55);

  const fogNearMul = dread && dread.fog ? clamp(dread.fog.nearMul, 0.7, 1) : 1;
  const fogFarMul = dread && dread.fog ? clamp(dread.fog.farMul, 0.72, 1) : 1;
  out.fog = fog;
  out.fogNear = Math.max(35, base.fogNear * fogNearMul);
  // Visibility floor: dread/weather lean, never soup (owner decision).
  out.fogFar = Math.max(FOG_FAR_FLOOR_M, base.fogFar * fogFarMul * (1 - canopyDay * 0.07));
  out.sky = base.skyColor;
  out.hemiI = base.hemiI * (1 - canopyDay * 0.10) * (1 + f * 1.6);
  out.exposure = clamp(base.exposure * (1 - canopyDay * 0.06)
    * (wet ? clamp(wet.exposureMul, 0.8, 1.4) : 1)
    * (dread && dread.grade ? clamp(dread.grade.exposureMul, 0.85, 1) : 1)
    * (1 + f * 0.22), EXPOSURE_FLOOR, EXPOSURE_CEIL);

  const post = out.post || (out.post = {});
  let saturation = base.post.saturation + (zt ? zt.saturationAdd : 0);
  let temperature = base.post.temperature + (zt ? zt.temperatureAdd : 0);
  let contrast = base.post.contrast;
  let vignette = base.post.vignette + (zt ? zt.vignetteAdd : 0) + canopyDay * 0.02;
  saturation *= 1 + canopyDay * 0.06;
  temperature -= canopyDay * 0.03;
  let bloomThreshold = base.post.bloomThreshold;
  let grain = base.post.grain;
  if (wet) {
    saturation *= clamp(wet.saturationMul, 0.7, 1.1);
    temperature += clamp(wet.temperatureAdd, -0.2, 0.1);
    contrast *= clamp(wet.contrastMul, 0.95, 1.1);
    vignette += clamp(wet.vignetteAdd, -0.1, 0.1);
    bloomThreshold *= clamp(wet.bloomThresholdMul, 0.75, 1);
  }
  if (dread && dread.grade) {
    saturation *= clamp(dread.grade.saturationMul, 0.7, 1);
    temperature += clamp(dread.grade.temperatureAdd, -0.25, 0);
    contrast += clamp(dread.grade.contrastAdd, 0, 0.15);
    vignette = Math.max(vignette, clamp(dread.vignette, 0, 0.42));
    if (dread.static) grain = Math.max(grain, clamp(dread.static.grain, 0, 0.014));
  }
  vignette -= f * 0.08;
  post.saturation = clamp(saturation, 0.35, 0.80);
  post.temperature = clamp(temperature, -0.30, 0.18);
  post.contrast = clamp(contrast, 1.0, 1.12); // pivot crushes shadows past this
  post.vignette = clamp(vignette, 0.08, 0.36); // HUD/road stay readable
  post.bloomThreshold = clamp(bloomThreshold, 0.85, 1.5); // fire/lamps only
  post.bloomStrength = base.post.bloomStrength;
  post.grain = clamp(grain, 0, 0.014);
  // Shadow lift is a readability floor, never shed by dread/weather.
  post.lift = clamp(base.post.lift || 0, 0, 0.08);
  post.shadowTint = canopyDay > 0.01
    ? [GRADE_TINTS.shadowTint[0] * (1 - canopyDay), GRADE_TINTS.shadowTint[1] + canopyDay * 0.005, GRADE_TINTS.shadowTint[2] * (1 - canopyDay * 0.7)]
    : GRADE_TINTS.shadowTint;
  post.highlightTint = GRADE_TINTS.highlightTint;
  out.zone = zone || null;
  out.phase = clock.name;
  // Everything the scene writers need from the variant look.
  out.variant = base.id;
  out.variantName = base.name;
  out.progress = base.progress;
  out.sun = base.sun;
  out.sunI = base.sunI;
  out.sunPos = base.sunPos;
  out.hemiSky = base.hemiSky;
  out.hemiGround = base.hemiGround;
  out.fogAmount = base.fogAmount;
  out.visibilityM = base.visibilityM;
  out.layers = base.layers;
  out.cloudCover = base.cloudCover;
  out.cloudNature = base.cloudNature;
  // S5 storm flash: the sky itself goes pale, not just the ground. The sky
  // colour and the dome's top/mid/horizon/ground/cloud colours lean toward
  // pale blue-grey with the same flash share as the fog (c7d2dc, f * 0.55).
  if (f > 0) {
    out.sky = blendHex(base.skyColor, 0xd9e2ea, f * 0.55);
    const sl = base.skyLook;
    if (sl) {
      for (const k of ['top', 'mid', 'horizon', 'ground', 'cloud']) {
        sl[k] = blendHex(sl[k], 0xc9d4de, f * 0.55);
      }
    }
  }
  out.skyLook = base.skyLook;
  out.weights = base.weights;
  return out;
}
