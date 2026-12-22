// Atmosphere variants (plan slice S1): six named sky/weather looks from the
// SKY & WEATHER reference sheet, on the locked west view of Highway 72.
//
// Pure data + math: no THREE, no DOM, no scene objects. `visual_grade.js`
// builds its clock presets from the rows here, `visual_atmosphere.js` reads
// the sky part, and `game.js` asks `variantLook()` once per grade tick for
// one flat set of numbers (sun, hemi, fog, exposure, sky, post).
//
// The six variants are time of day × weather kind, NOT six new clock stops.
// The clock stays 0 dawn, 0.25 noon, 0.5 golden, 0.75 dusk, 1 night.
//
//   01 clearDawn     06:10-07:30  warm low key, fog 0.10, 10 km, calm/safe
//   02 mistyMorning  07:00-10:00  flat diffused, fog 0.60 + ground, 400 m
//   03 gathering     15:30-17:00  directional broken, fog 0.20, 6 km
//   04 storm         17:20-19:00  low + flash + wet, fog 0.85 + rain, 250 m
//   05 goldenDusk    18:40-19:50  strong warm low, fog 0.15, 8 km
//   06 moonlitNight  22:00-04:00  cool moon + points, fog 0.30 patches, 2 km
//
// `pickVariant(progress, weatherState)` names the active look. The numbers
// come from `variantLook(progress, weatherState)`, which blends the clock base
// toward a weather row by the continuous system weights (kind/nextKind/gather
// from weather_systems.js), so the picture never jumps when a system changes.
// `variantSample(id)` gives the progress + weather state that reproduces a
// variant through the same `variantLook`, so QA forcing uses the real path.

const clamp01 = v => Math.min(1, Math.max(0, v));
const num = (v, d) => (Number.isFinite(Number(v)) ? Number(v) : d);
const lerp = (a, b, t) => a + (b - a) * t;

export function blendHex(a, b, t) {
  const f = clamp01(t);
  const ar = (a >> 16) & 255, ag = (a >> 8) & 255, ab = a & 255;
  const br = (b >> 16) & 255, bg = (b >> 8) & 255, bb = b & 255;
  return (Math.round(lerp(ar, br, f)) << 16)
    | (Math.round(lerp(ag, bg, f)) << 8)
    | Math.round(lerp(ab, bb, f));
}

export const VARIANT_IDS = Object.freeze([
  'clearDawn', 'mistyMorning', 'gathering', 'storm', 'goldenDusk', 'moonlitNight',
]);

// Sheet palette (global + night raid). Kept here so every slice reads one list.
export const SHEET_PALETTE = Object.freeze({
  creamPaper: 0xF2EAD8, warmSand: 0xE8D9C3, rustClay: 0xC97A4E, burntUmber: 0xA65A3A,
  sage: 0x8A9A7B, moss: 0x5F6F5A, slate: 0x5B6566, nightInk: 0x1E2A38, navy: 0x2A3A48,
  asphalt: 0x3D403C, wetLeaf: 0x4A5A50,
  nightCreamHouse: 0xE8DFC8, nightSageFog: 0x8A9B8B, nightRust: 0xB15E3A,
  nightWeatheredWood: 0x8C7A64, nightWetAsphalt: 0x3A4448, floodlightWarm: 0xF5D9A0,
});

// Clock clock-stop rows that are not one of the six weather variants. Noon
// and Dusk keep the shipped numbers so the existing grade tests stay true.
const NOON = Object.freeze({
  id: 'noon', name: 'Noon', clock: '12:30', weather: Object.freeze(['clear']),
  sun: 0xffd2a0, sunI: 3.25, sunPos: Object.freeze([10, 130, 62]),
  hemiSky: 0xaeb8b8, hemiGround: 0x6f6758, hemiI: 0.48,
  fog: 0xc9bea6, fogNear: 105, fogFar: 700, exposure: 0.94, sky: 0xddc9a6,
  fogAmount: 0.10, visibilityM: 10000, layers: Object.freeze(['L1']),
  cloudCover: 0.20, cloudNature: 'cumulusHumilis',
  skyLook: Object.freeze({
    top: 0x4a5c64, mid: 0x8f8c80, horizon: 0xdcc8a4, ground: 0x776c5a,
    haze: 0.82, farHaze: 0.30, cloud: 0xe6d6b8, cloudOpacity: 0.38,
    sunGlow: 0.22, star: 0, moon: 0, moonDir: null,
  }),
  post: Object.freeze({
    saturation: 0.68, temperature: 0.06, contrast: 1.04, vignette: 0.15,
    bloomThreshold: 1.40, bloomStrength: 0.15, grain: 0.003, lift: 0.005,
  }),
  sample: Object.freeze({ progress: 0.25, weather: null }),
});

const DUSK = Object.freeze({
  id: 'dusk', name: 'Dusk', clock: '19:50', weather: Object.freeze(['clear']),
  sun: 0xd98a5f, sunI: 1.90, sunPos: Object.freeze([-120, 12, 24]),
  hemiSky: 0x8593a2, hemiGround: 0x706e58, hemiI: 1.22,
  fog: 0x7f8894, fogNear: 65, fogFar: 480, exposure: 0.99, sky: 0xc47848,
  fogAmount: 0.15, visibilityM: 3000, layers: Object.freeze(['L1']),
  cloudCover: 0.30, cloudNature: 'altostratus',
  skyLook: Object.freeze({
    top: 0x2a3040, mid: 0x6a584c, horizon: 0xc47848, ground: 0x4a4d45,
    haze: 0.86, farHaze: 0.45, cloud: 0x8a6a58, cloudOpacity: 0.26,
    sunGlow: 0.24, star: 0.08, moon: 0.14, moonDir: Object.freeze([-0.55, 0.62, -0.56]),
  }),
  post: Object.freeze({
    saturation: 0.60, temperature: 0.05, contrast: 1.03, vignette: 0.25,
    bloomThreshold: 1.15, bloomStrength: 0.22, grain: 0.006, lift: 0.024,
  }),
  sample: Object.freeze({ progress: 0.75, weather: null }),
});

// The six sheet variants. Sun/moon positions follow the sheet's west-view
// path: east is +x (behind the locked camera), west is -x (ahead), south is
// +z, north is -z. Dawn sun low east, noon high south, dusk low west, moon
// high north-west.
export const VARIANTS = Object.freeze({
  clearDawn: Object.freeze({
    id: 'clearDawn', name: 'Clear Dawn', clock: '06:10-07:30', weather: Object.freeze(['clear']),
    sun: 0xffa870, sunI: 2.90, sunPos: Object.freeze([140, 26, 46]),
    hemiSky: 0x9fb0b8, hemiGround: 0x756a58, hemiI: 0.92,
    fog: 0xe7d5be, fogNear: 220, fogFar: 3200, exposure: 1.00, sky: 0xe8d2b0,
    fogAmount: 0.10, visibilityM: 10000, layers: Object.freeze(['L1']),
    cloudCover: 0.25, cloudNature: 'cumulusHumilis',
    skyLook: Object.freeze({
      top: 0x7e8e9e, mid: 0xc9b8a6, horizon: 0xf2d7ae, ground: 0x6d6152,
      haze: 0.90, farHaze: 0.34, cloud: 0xe9d4be, cloudOpacity: 0.30,
      sunGlow: 0.34, star: 0, moon: 0.02, moonDir: null,
    }),
    post: Object.freeze({
      saturation: 0.66, temperature: 0.08, contrast: 1.04, vignette: 0.20,
      bloomThreshold: 1.35, bloomStrength: 0.18, grain: 0.004, lift: 0.014,
    }),
    rain: null,
    sample: Object.freeze({ progress: 0.0, weather: null }),
  }),
  mistyMorning: Object.freeze({
    id: 'mistyMorning', name: 'Misty Morning', clock: '07:00-10:00', weather: Object.freeze(['mist']),
    sun: 0xd8d2c4, sunI: 1.10, sunPos: Object.freeze([150, 34, 40]),
    hemiSky: 0xb4bcbc, hemiGround: 0x8c8878, hemiI: 1.10,
    fog: 0xc9ccc4, fogNear: 25, fogFar: 420, exposure: 0.94, sky: 0xd9d6cc,
    fogAmount: 0.60, visibilityM: 400, layers: Object.freeze(['L1', 'L2', 'L3']),
    cloudCover: 0.45, cloudNature: 'stratocumulus',
    skyLook: Object.freeze({
      top: 0xa9b0ae, mid: 0xc2c4bc, horizon: 0xd9d6cc, ground: 0x8c8878,
      haze: 0.96, farHaze: 0.85, cloud: 0xd4d2c8, cloudOpacity: 0.22,
      sunGlow: 0.08, star: 0, moon: 0, moonDir: null,
    }),
    post: Object.freeze({
      saturation: 0.56, temperature: 0.02, contrast: 1.02, vignette: 0.20,
      bloomThreshold: 1.40, bloomStrength: 0.12, grain: 0.004, lift: 0.010,
    }),
    rain: null,
    sample: Object.freeze({
      progress: 0.08,
      weather: Object.freeze({
        kind: 'mist', nextKind: 'mist', gather: 0, intensity: 0.35,
        cloudCover: 0.45, rainRate: 0, windBoost: 0.05,
      }),
    }),
  }),
  gathering: Object.freeze({
    id: 'gathering', name: 'Gathering Rain Clouds', clock: '15:30-17:00', weather: Object.freeze(['rain']),
    sun: 0xffd2a0, sunI: 2.60, sunPos: Object.freeze([-90, 52, 44]),
    hemiSky: 0xa9b0b4, hemiGround: 0x746c5c, hemiI: 0.62,
    fog: 0xb9b8ac, fogNear: 140, fogFar: 1900, exposure: 0.96, sky: 0xc9c2b0,
    fogAmount: 0.20, visibilityM: 6000, layers: Object.freeze(['L1', 'L2']),
    cloudCover: 0.75, cloudNature: 'cumulusCongestus',
    skyLook: Object.freeze({
      top: 0x5a6b7c, mid: 0x8e969e, horizon: 0xd2c7b4, ground: 0x6f6858,
      haze: 0.84, farHaze: 0.45, cloud: 0xb9bec2, cloudOpacity: 0.44,
      sunGlow: 0.22, star: 0, moon: 0, moonDir: null,
    }),
    post: Object.freeze({
      saturation: 0.62, temperature: 0.05, contrast: 1.05, vignette: 0.21,
      bloomThreshold: 1.32, bloomStrength: 0.16, grain: 0.004, lift: 0.012,
    }),
    rain: Object.freeze({ id: 'gathering', color: 0xC7D3D8, opacity: 0.35 }),
    sample: Object.freeze({
      progress: 0.55,
      weather: Object.freeze({
        kind: 'rain', nextKind: 'rain', gather: 0, intensity: 0.4,
        cloudCover: 0.75, rainRate: 0, windBoost: 0.35,
      }),
    }),
  }),
  storm: Object.freeze({
    id: 'storm', name: 'Storm', clock: '17:20-19:00', weather: Object.freeze(['storm']),
    sun: 0xc4ccd4, sunI: 1.20, sunPos: Object.freeze([-120, 22, 34]),
    hemiSky: 0x7c8894, hemiGround: 0x4c5250, hemiI: 0.95,
    fog: 0x6f7980, fogNear: 20, fogFar: 260, exposure: 0.86, sky: 0x7e8890,
    fogAmount: 0.85, visibilityM: 250, layers: Object.freeze(['L2', 'L4']),
    cloudCover: 1.0, cloudNature: 'cumulusNimbus',
    skyLook: Object.freeze({
      top: 0x2e3844, mid: 0x4c5862, horizon: 0x7e8890, ground: 0x4c5250,
      haze: 0.80, farHaze: 0.70, cloud: 0x5e6a74, cloudOpacity: 0.58,
      sunGlow: 0.04, star: 0, moon: 0, moonDir: null,
    }),
    post: Object.freeze({
      saturation: 0.46, temperature: 0.0, contrast: 1.03, vignette: 0.24,
      bloomThreshold: 1.15, bloomStrength: 0.20, grain: 0.006, lift: 0.022,
    }),
    rain: Object.freeze({ id: 'storm', color: 0xB9C4CC, opacity: 0.62 }),
    sample: Object.freeze({
      progress: 0.70,
      weather: Object.freeze({
        kind: 'storm', nextKind: 'storm', gather: 0, intensity: 1,
        cloudCover: 1, rainRate: 0.85, windBoost: 0.8,
      }),
    }),
  }),
  goldenDusk: Object.freeze({
    id: 'goldenDusk', name: 'Golden Dusk', clock: '18:40-19:50', weather: Object.freeze(['clear']),
    sun: 0xf59a52, sunI: 3.10, sunPos: Object.freeze([-150, 16, 20]),
    hemiSky: 0xb7a58e, hemiGround: 0x6b5942, hemiI: 0.50,
    fog: 0xd9a47c, fogNear: 180, fogFar: 2500, exposure: 0.98, sky: 0xdeaa7a,
    fogAmount: 0.15, visibilityM: 8000, layers: Object.freeze(['L1']),
    cloudCover: 0.30, cloudNature: 'cirrus',
    skyLook: Object.freeze({
      top: 0x5a5868, mid: 0xc98a62, horizon: 0xf6c27a, ground: 0x7a654c,
      haze: 0.94, farHaze: 0.26, cloud: 0xe8b888, cloudOpacity: 0.46,
      sunGlow: 0.46, star: 0, moon: 0, moonDir: null,
    }),
    post: Object.freeze({
      saturation: 0.70, temperature: 0.12, contrast: 1.06, vignette: 0.23,
      bloomThreshold: 1.30, bloomStrength: 0.18, grain: 0.004, lift: 0.009,
    }),
    rain: null,
    sample: Object.freeze({ progress: 0.5, weather: null }),
  }),
  moonlitNight: Object.freeze({
    id: 'moonlitNight', name: 'Moonlit Night', clock: '22:00-04:00', weather: Object.freeze(['night']),
    sun: 0xb4c6da, sunI: 1.70, sunPos: Object.freeze([-70, 110, -90]),
    hemiSky: 0x6d8098, hemiGround: 0x47545f, hemiI: 1.20,
    fog: 0x283a4c, fogNear: 70, fogFar: 640, exposure: 0.95, sky: 0x0c1826,
    fogAmount: 0.30, visibilityM: 2000, layers: Object.freeze(['L1', 'L2']),
    cloudCover: 0.35, cloudNature: 'stratocumulus',
    skyLook: Object.freeze({
      top: 0x101a28, mid: 0x1c2a3a, horizon: 0x2e4256, ground: 0x0c141c,
      haze: 0.36, farHaze: 0.22, cloud: 0x2a3a48, cloudOpacity: 0.16,
      sunGlow: 0.0, star: 0.80, moon: 0.95, moonDir: Object.freeze([-0.699, 0.310, -0.648]),
    }),
    post: Object.freeze({
      saturation: 0.44, temperature: -0.04, contrast: 1.05, vignette: 0.33,
      bloomThreshold: 1.00, bloomStrength: 0.26, grain: 0.008, lift: 0.023,
    }),
    rain: Object.freeze({ id: 'night', color: 0x7E8FA0, opacity: 0.40 }),
    sample: Object.freeze({ progress: 1.0, weather: null }),
  }),
});

// S5 rain look: colour + opacity per variant, from the variant rows above.
// Night wins once the clock is in the Moonlit Night band (the storm row still
// wins the sky name there, but rain reads as dim night rain). Otherwise the
// active variant row gives the look; a variant with no rain row (Golden Dusk
// under a passing shower) falls back to the weather weight. Returns null when
// nothing classifies as rain. `out` may be reused.
export function rainLookFor(progress, weather, variantId, out = {}) {
  const p = clamp01(num(progress, 0.25));
  const night01 = clamp01((p - 0.62) / 0.30);
  let row = null;
  if (night01 >= 0.8) row = VARIANTS.moonlitNight.rain;
  else {
    const v = variantId && VARIANTS[variantId] ? VARIANTS[variantId].rain : null;
    if (v) row = v;
    else {
      const w = weatherWeights(weather, p);
      if (w.storm >= 0.5) row = VARIANTS.storm.rain;
      else if (w.gather >= 0.5) row = VARIANTS.gathering.rain;
    }
  }
  if (!row) return null;
  out.id = row.id; out.color = row.color; out.opacity = row.opacity;
  return out;
}

// Clock stops: the same order as GRADE_PRESETS in visual_grade.js.
export const CLOCK_ROWS = Object.freeze({
  dawn: VARIANTS.clearDawn,
  noon: NOON,
  golden: VARIANTS.goldenDusk,
  dusk: DUSK,
  night: VARIANTS.moonlitNight,
});

export const CLOCK_STOPS = Object.freeze([
  Object.freeze({ p: 0, row: VARIANTS.clearDawn, sunPos: VARIANTS.clearDawn.sunPos }),
  // Noon sun is high south (sheet: noon 12:30 high, S).
  Object.freeze({ p: 0.25, row: NOON, sunPos: NOON.sunPos }),
  Object.freeze({ p: 0.5, row: VARIANTS.goldenDusk, sunPos: VARIANTS.goldenDusk.sunPos }),
  Object.freeze({ p: 0.75, row: DUSK, sunPos: DUSK.sunPos }),
  Object.freeze({ p: 1, row: VARIANTS.moonlitNight, sunPos: VARIANTS.moonlitNight.sunPos }),
]);

// Plan §2.3 ranges the new test checks the six rows against.
export const VARIANT_RANGES = Object.freeze({
  clearDawn:     { fogFar: [2800, 3600], fogNear: [180, 260], exposure: [0.96, 1.04], sunI: [2.6, 3.2], hemiI: [0.80, 1.00] },
  mistyMorning:  { fogFar: [360, 480], fogNear: [15, 40], exposure: [0.90, 0.98], sunI: [0.9, 1.3], hemiI: [1.00, 1.20] },
  gathering:     { fogFar: [1700, 2100], fogNear: [110, 170], exposure: [0.92, 1.00], sunI: [2.3, 2.9], hemiI: [0.50, 0.75] },
  storm:         { fogFar: [230, 280], fogNear: [15, 40], exposure: [0.80, 0.92], sunI: [1.0, 1.4], hemiI: [0.80, 1.05] },
  goldenDusk:    { fogFar: [2200, 2800], fogNear: [150, 210], exposure: [0.94, 1.02], sunI: [2.8, 3.4], hemiI: [0.40, 0.60] },
  moonlitNight:  { fogFar: [580, 720], fogNear: [55, 90], exposure: [0.92, 0.99], sunI: [1.55, 1.85], hemiI: [1.10, 1.30] },
});

export const FOG_FAR_FLOOR_M = 320;   // owner: keep the 320 m readability floor
export const FOG_NEAR_FLOOR_M = 35;   // visual_grade composer floor
export const EXPOSURE_FLOOR = 0.55;
export const EXPOSURE_CEIL = 1.25;

// Continuous share of a weather kind inside the current system. weatherState
// comes from weather_systems.js: { kind, nextKind, gather }. At a boundary the
// outgoing kind falls from 1 to 0 while gather rises 0 to 1 and the incoming
// kind takes over at exactly 1, so the weight never steps.
export function kindWeight(weather, kind) {
  if (!weather || typeof weather !== 'object') return 0;
  const k = weather.kind || null;
  const n = weather.nextKind || null;
  const g = clamp01(num(weather.gather, 0));
  if (k === kind && (!n || n === kind)) return 1;
  let w = 0;
  if (k === kind) w += 1 - g;
  if (n === kind) w += g;
  return clamp01(w);
}

// How far each weather row leans on the clock base (0..1).
export function weatherWeights(weather, progress = 0.25) {
  const mistW0 = kindWeight(weather, 'mist');
  const gatherW0 = kindWeight(weather, 'rain');
  const stormW0 = kindWeight(weather, 'storm');
  // Night keeps its own light; weather can still close it in, but less.
  const night01 = clamp01((num(progress, 0.25) - 0.62) / 0.30);
  return {
    mist: clamp01(mistW0 * (1 - 0.70 * night01)),
    gather: clamp01(gatherW0 * (1 - 0.45 * night01)),
    storm: clamp01(stormW0 * (1 - 0.15 * night01)),
  };
}

// Name the active variant. Storm wins, then rain/gathering, then mist, then
// the evening family, then clear daylight, then night. Because it reads the
// same continuous weights as variantLook, the label changes only when a
// system has really gathered in (gather 0.5), never mid-frame.
export function pickVariant(progress, weatherState) {
  const p = clamp01(num(progress, 0.25));
  const w = weatherWeights(weatherState, p);
  if (w.storm >= 0.5) return 'storm';
  // Night keeps its own name for mist and rain (Moonlit Night, fog patches).
  if (p >= 0.86) return 'moonlitNight';
  if (w.gather >= 0.5) return 'gathering';
  if (w.mist >= 0.5) return 'mistyMorning';
  if (p >= 0.42) return 'goldenDusk';
  return 'clearDawn';
}

function lerpRow(out, row, w) {
  if (!(w > 0)) return;
  const t = clamp01(w);
  out.sun = blendHex(out.sun, row.sun, t);
  out.sunI = lerp(out.sunI, row.sunI, t);
  out.hemiSky = blendHex(out.hemiSky, row.hemiSky, t);
  out.hemiGround = blendHex(out.hemiGround, row.hemiGround, t);
  out.hemiI = lerp(out.hemiI, row.hemiI, t);
  out.fog = blendHex(out.fog, row.fog, t);
  out.fogNear = lerp(out.fogNear, row.fogNear, t);
  out.fogFar = lerp(out.fogFar, row.fogFar, t);
  out.exposure = lerp(out.exposure, row.exposure, t);
  out.skyColor = blendHex(out.skyColor, row.sky, t);
  out.fogAmount = lerp(out.fogAmount, row.fogAmount, t);
  out.visibilityM = lerp(out.visibilityM, row.visibilityM, t);
  out.cloudCover = lerp(out.cloudCover, row.cloudCover, t);
  const sl = out.skyLook;
  for (const key of ['top', 'mid', 'horizon', 'ground', 'cloud']) {
    sl[key] = blendHex(sl[key], row.skyLook[key], t);
  }
  for (const key of ['haze', 'farHaze', 'cloudOpacity', 'sunGlow', 'star', 'moon']) {
    sl[key] = lerp(sl[key], row.skyLook[key], t);
  }
  const po = out.post, rp = row.post;
  for (const key of ['saturation', 'temperature', 'contrast', 'vignette',
    'bloomThreshold', 'bloomStrength', 'grain', 'lift']) {
    po[key] = lerp(po[key], rp[key], t);
  }
  // Layer list and cloud shape follow the strongest lean.
  out._layersFrom = { layers: row.layers, nature: row.cloudNature, w: t };
}

// One flat look for the frame. `out` may be reused (no allocation when given).
export function variantLook(progress, weatherState, out = {}) {
  const p = clamp01(num(progress, 0.25));
  // Clock base: linear between the clock stops, same as gradeAtProgress.
  let i = 0;
  while (i < CLOCK_STOPS.length - 2 && p > CLOCK_STOPS[i + 1].p) i += 1;
  const a = CLOCK_STOPS[i], b = CLOCK_STOPS[i + 1];
  const span = (b.p - a.p) || 1;
  const f = clamp01((p - a.p) / span);
  const ra = a.row, rb = b.row;
  const hex = (k) => blendHex(ra[k], rb[k], f);
  const lf = (k) => lerp(ra[k], rb[k], f);

  out.progress = p;
  out.night01 = clamp01((p - 0.62) / 0.30);
  out.sun = hex('sun');
  out.sunI = lf('sunI');
  out.sunPos = out.sunPos || [0, 0, 0];
  for (let j = 0; j < 3; j++) out.sunPos[j] = lerp(a.sunPos[j], b.sunPos[j], f);
  out.hemiSky = hex('hemiSky');
  out.hemiGround = hex('hemiGround');
  out.hemiI = lf('hemiI');
  out.fog = hex('fog');
  out.fogNear = lf('fogNear');
  out.fogFar = lf('fogFar');
  out.exposure = lf('exposure');
  out.skyColor = hex('sky');
  out.fogAmount = lf('fogAmount');
  out.visibilityM = lf('visibilityM');
  out.cloudCover = lf('cloudCover');

  if (!out.skyLook) out.skyLook = {};
  const sl = out.skyLook;
  const sa = ra.skyLook, sb = rb.skyLook;
  for (const key of ['top', 'mid', 'horizon', 'ground', 'cloud']) {
    sl[key] = blendHex(sa[key], sb[key], f);
  }
  for (const key of ['haze', 'farHaze', 'cloudOpacity', 'sunGlow', 'star', 'moon']) {
    sl[key] = lerp(sa[key], sb[key], f);
  }
  if (sa.moonDir || sb.moonDir) {
    const ma = sa.moonDir || sb.moonDir, mb = sb.moonDir || sa.moonDir;
    sl.moonDir = sl.moonDir || [0, 0, 0];
    for (let j = 0; j < 3; j++) sl.moonDir[j] = lerp(ma[j], mb[j], f);
  } else {
    sl.moonDir = null;
  }

  if (!out.post) out.post = {};
  for (const key of ['saturation', 'temperature', 'contrast', 'vignette',
    'bloomThreshold', 'bloomStrength', 'grain', 'lift']) {
    out.post[key] = lerp(ra.post[key], rb.post[key], f);
  }

  const dom = f < 0.5 ? ra : rb;
  out.layers = dom.layers;
  out.cloudNature = dom.cloudNature;

  // Weather lean (continuous weights).
  const w = weatherWeights(weatherState, p);
  out.weights = out.weights || { mist: 0, gather: 0, storm: 0 };
  out.weights.mist = w.mist;
  out.weights.gather = w.gather;
  out.weights.storm = w.storm;
  out._layersFrom = null;
  lerpRow(out, VARIANTS.mistyMorning, w.mist);
  lerpRow(out, VARIANTS.gathering, w.gather);
  lerpRow(out, VARIANTS.storm, w.storm);
  if (out._layersFrom && out._layersFrom.w > 0.5) {
    out.layers = out._layersFrom.layers;
    out.cloudNature = out._layersFrom.nature;
  }
  delete out._layersFrom;

  // Floors and clamps: the same readability limits as the grade composer.
  out.fogFar = Math.max(FOG_FAR_FLOOR_M, out.fogFar);
  out.fogNear = Math.max(20, out.fogNear);
  out.exposure = Math.min(EXPOSURE_CEIL, Math.max(EXPOSURE_FLOOR, out.exposure));
  out.sunI = Math.max(0.4, out.sunI);
  out.hemiI = Math.max(0.3, out.hemiI);
  out.cloudCover = clamp01(out.cloudCover);

  // Id: forced-sample variants keep their name through pickVariant because the
  // sample's weather row gives weight 1. A sample with weather null uses the
  // clock rule.
  out.id = pickVariant(p, weatherState);
  const row = VARIANTS[out.id];
  out.name = row ? row.name : out.id;
  out.clock = row ? row.clock : '';
  return out;
}

// The progress + weather state that reproduces a variant through variantLook.
export function variantSample(id) {
  const row = VARIANTS[id];
  if (!row) return null;
  const base = row.sample;
  return {
    id,
    progress: base.progress,
    weather: base.weather,
  };
}

