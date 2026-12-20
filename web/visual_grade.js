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

const clamp = (v, lo, hi) => Math.min(hi, Math.max(lo, Number.isFinite(v) ? v : lo));
const clamp01 = v => clamp(v, 0, 1);
const lerp = (a, b, t) => a + (b - a) * t;

export function blendHex(a, b, t) {
  const f = clamp01(t);
  const ar = (a >> 16) & 255, ag = (a >> 8) & 255, ab = a & 255;
  const br = (b >> 16) & 255, bg = (b >> 8) & 255, bb = b & 255;
  return (Math.round(lerp(ar, br, f)) << 16)
    | (Math.round(lerp(ag, bg, f)) << 8)
    | Math.round(lerp(ab, bb, f));
}

// Progress: 0 dawn, .25 noon, .5 golden, .75 dusk, 1 night (daynight.js).
// Sun stays warm (it is the last safe thing); everything it touches cools.
export const GRADE_PRESETS = Object.freeze([
  Object.freeze({
    name: 'Dawn', icon: '\u{1F305}', p: 0,
    sun: 0xffa870, sunI: 2.70, sunPos: [118, 64, 52],
    hemiSky: 0x9fb0b8, hemiGround: 0x756a58, hemiI: 0.92,
    fog: 0xb8b6aa, fogNear: 85, fogFar: 620, sky: 0xdbb892, exposure: 0.95,
    post: Object.freeze({ saturation: 0.66, temperature: 0.08, contrast: 1.04, vignette: 0.20, bloomThreshold: 1.35, bloomStrength: 0.18, grain: 0.004, lift: 0.014 }),
  }),
  Object.freeze({
    name: 'Noon', icon: '\u2600\uFE0F', p: 0.25,
    sun: 0xffd2a0, sunI: 3.25, sunPos: [-105, 82, 44],
    hemiSky: 0xaeb8b8, hemiGround: 0x6f6758, hemiI: 0.48,
    fog: 0xc9bea6, fogNear: 105, fogFar: 700, sky: 0xddc9a6, exposure: 0.94,
    post: Object.freeze({ saturation: 0.68, temperature: 0.06, contrast: 1.04, vignette: 0.15, bloomThreshold: 1.40, bloomStrength: 0.15, grain: 0.003, lift: 0.005 }),
  }),
  Object.freeze({
    name: 'Golden', icon: '\u{1F307}', p: 0.5,
    sun: 0xf59a52, sunI: 3.0, sunPos: [-135, 42, 58],
    hemiSky: 0xb7a58e, hemiGround: 0x6b5942, hemiI: 0.46,
    fog: 0xc2a386, fogNear: 85, fogFar: 560, sky: 0xdeaa7a, exposure: 0.95,
    post: Object.freeze({ saturation: 0.70, temperature: 0.12, contrast: 1.06, vignette: 0.23, bloomThreshold: 1.30, bloomStrength: 0.18, grain: 0.004, lift: 0.009 }),
  }),
  Object.freeze({
    name: 'Dusk', icon: '\u{1F306}', p: 0.75,
    // Readability pass (2026-12-17 re-inspection): the old dusk crushed the
    // ground to a black void and the saturated low sun turned the road into
    // a red slab. Sun desaturates and eases, hemisphere (the ground's main
    // light at this angle) lifts into visible dark green-brown, and the
    // post shadow-lift guarantees no pure-black ground. Sky gradient kept.
    sun: 0xd98a5f, sunI: 1.90, sunPos: [135, 26, 34],
    hemiSky: 0x8593a2, hemiGround: 0x706e58, hemiI: 1.22,
    fog: 0x7f8894, fogNear: 65, fogFar: 480, sky: 0xc47848, exposure: 0.99,
    post: Object.freeze({ saturation: 0.60, temperature: 0.05, contrast: 1.03, vignette: 0.25, bloomThreshold: 1.15, bloomStrength: 0.22, grain: 0.006, lift: 0.024 }),
  }),
  Object.freeze({
    name: 'Night', icon: '\u{1F319}', p: 1,
    // Readability pass, then Tension's 2026-12-18 verdict: closer, but
    // night itself must be darker. Blue-grey moonlight + ambient fill
    // still carry the ground, road edges, grass and house silhouettes,
    // just at a lower level; sky/fog deepen with them and warmth still
    // comes only from live lamps/fire. Light colours are desaturated so
    // asphalt reads grey, not a blue slab.
    sun: 0xb4c6da, sunI: 1.74, sunPos: [78, 60, -42],
    hemiSky: 0x6d8098, hemiGround: 0x47545f, hemiI: 1.26,
    fog: 0x1c2c3e, fogNear: 70, fogFar: 470, sky: 0x0c1826, exposure: 0.97,
    post: Object.freeze({ saturation: 0.44, temperature: -0.04, contrast: 1.05, vignette: 0.33, bloomThreshold: 1.00, bloomStrength: 0.26, grain: 0.008, lift: 0.023 }),
  }),
]);

export const GRADE_BY_NAME = Object.freeze(
  Object.fromEntries(GRADE_PRESETS.map(g => [g.name, g])));

// Cool ink-wash shadows, warm paper highlights: safety glows, shade does not.
// Arrays are visual_post shadowTint/highlightTint (added post-ACES).
export const GRADE_TINTS = Object.freeze({
  shadowTint: Object.freeze([-0.005, -0.002, 0.007]),
  highlightTint: Object.freeze([0.024, 0.013, -0.005]),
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
export function composeGrade({ progress = 0.25, zone = null, wet = null, dread = null, flash = 0, canopy = 0 } = {}, out = {}) {
  const base = gradeAtProgress(progress, out._base || (out._base = {}));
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
  out.fogFar = Math.max(320, base.fogFar * fogFarMul * (1 - canopyDay * 0.07));
  out.sky = base.sky;
  out.hemiI = base.hemiI * (1 - canopyDay * 0.10) * (1 + f * 1.6);
  out.exposure = clamp(base.exposure * (1 - canopyDay * 0.06)
    * (wet ? clamp(wet.exposureMul, 0.8, 1.4) : 1)
    * (dread && dread.grade ? clamp(dread.grade.exposureMul, 0.85, 1) : 1)
    * (1 + f * 0.22), 0.55, 1.25);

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
  out.phase = base.name;
  return out;
}
