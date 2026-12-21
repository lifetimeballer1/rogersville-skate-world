// Rogersville: pure rain particle state, driven by weather `rainRate`.
//
// No THREE, no DOM, no rendering and no wiring: this module only owns the
// numbers. A later slice can pour `state.positions` (x, up, y in scene
// metres, matching base.js's frame) into a THREE.Points / line-segment
// buffer and map up/y to three's (x, up, -y). Until then nothing in the
// game imports this file, and the sky/fog stay exactly as shipped.
//
// Weather contract: pass either a number or an object with `rainRate`
// (0 = dry, 1 = full rain), e.g. the seeded gathering-weather state. Rain
// intensity eases toward rainRate instead of flipping, so a shower gathers
// and thins the way the weather design asks. Particle count follows the
// eased intensity; drops already falling finish their fall when it dries.
//
// Also here: the pale-fields / fog palette constants for the gathering-
// weather look (pale dry fields under a hazy sky, fog closing in as rain
// arrives). Exported for a later atmosphere slice to consume; not applied
// anywhere yet. Colours are hex numbers, matching daynight.js conventions.

export const RAIN_DEFAULT_MAX = 900;   // desktop drop cap
export const RAIN_Q0_MAX = 360;        // phone (Q0) drop cap
export const RAIN_FALL_SPEED = Object.freeze([9, 14]); // m/s, per-drop range
export const RAIN_EASE_PER_SEC = 1.2;  // intensity approach rate toward rainRate
export const RAIN_DT_MAX = 0.1;        // hitch clamp, seconds
export const RAIN_SLANT_PER_WIND = 0.35; // drop x/z drift = 0.35 x wind speed
export const RAIN_WIND_MS = 12;        // wind speed at windBoost 1, m/s

// Wind drift for the drops: 0.35 x wind, wind = windBoost x 12 m/s along
// windDir (unit vector). Returns a plain {x, y} in m/s; pure numbers.
export function rainWindDrift(windBoost, windDir) {
  const wb = clamp01(windBoost);
  let dx = Number(windDir && windDir.x), dy = Number(windDir && windDir.y);
  if (!Number.isFinite(dx) || !Number.isFinite(dy) || (dx === 0 && dy === 0)) { dx = 0.8; dy = 0.6; }
  const l = Math.hypot(dx, dy) || 1;
  const speed = RAIN_SLANT_PER_WIND * RAIN_WIND_MS * wb;
  return { x: (dx / l) * speed, y: (dy / l) * speed };
}

// Drop cap per visual quality tier: Q0 (phone) 360, Q1/Q2 900.
export function rainCapForQuality(quality) {
  return Math.round(Number(quality) || 0) <= 0 ? RAIN_Q0_MAX : RAIN_DEFAULT_MAX;
}

// Pale fields + fog. `dry` is the sun-bleached field/sky of the painted
// look; `wet` is where rain pulls it: fields darken and cool, fog comes
// closer and greyer. fogNear/fogFar are metres, in daynight.js's ranges.
export const PALE_FIELDS_PALETTE = Object.freeze({
  dry: Object.freeze({
    field: 0xcbb98f,       // pale dry grass
    fieldShadow: 0xa8946e,
    sky: 0xe9d8ba,
    fog: 0xd7c4a5,
    fogNear: 115,
    fogFar: 760,
  }),
  wet: Object.freeze({
    field: 0x8f8663,       // rain-darkened field
    fieldShadow: 0x6f6a50,
    sky: 0xb9bcb4,
    fog: 0xa9ada6,
    fogNear: 55,
    fogFar: 420,
  }),
  rain: 0xc7d3d8,          // drop colour, pale against dark ground
  rainOpacity: 0.55,
});

function clamp01(v) {
  const n = Number(v);
  return Number.isFinite(n) ? Math.max(0, Math.min(1, n)) : 0;
}

function lerp(a, b, t) { return a + (b - a) * t; }

// Interpolate two 0xRRGGBB colours; returns a 0xRRGGBB number.
export function lerpColorHex(a, b, t) {
  const f = clamp01(t);
  const ar = (a >> 16) & 255, ag = (a >> 8) & 255, ab = a & 255;
  const br = (b >> 16) & 255, bg = (b >> 8) & 255, bb = b & 255;
  const r = Math.round(lerp(ar, br, f));
  const g = Math.round(lerp(ag, bg, f));
  const bl = Math.round(lerp(ab, bb, f));
  return (r << 16) | (g << 8) | bl;
}

// Fog/field look for a given rainRate (0..1), interpolated dry -> wet.
// Pure numbers out; the caller decides whether/how to apply them.
export function atmosphereForRain(rainRate) {
  const t = clamp01(rainRate);
  const { dry, wet } = PALE_FIELDS_PALETTE;
  return {
    rainRate: t,
    field: lerpColorHex(dry.field, wet.field, t),
    fieldShadow: lerpColorHex(dry.fieldShadow, wet.fieldShadow, t),
    sky: lerpColorHex(dry.sky, wet.sky, t),
    fog: lerpColorHex(dry.fog, wet.fog, t),
    fogNear: Math.round(lerp(dry.fogNear, wet.fogNear, t)),
    fogFar: Math.round(lerp(dry.fogFar, wet.fogFar, t)),
    rain: PALE_FIELDS_PALETTE.rain,
    rainOpacity: PALE_FIELDS_PALETTE.rainOpacity * t,
  };
}

// Deterministic PRNG (same mulberry32 as visual_atmosphere.js) so a seeded
// shower falls the same way on every reload and in tests.
function mulberry32(seed) {
  let a = seed >>> 0;
  return function rng() {
    a = (a + 0x6D2B79F5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

// Rain state: preallocated typed arrays, no per-frame allocation.
// Positions are scene metres (x east, up, y north) inside a box of
// `radius` metres around `center`, falling from `height` to the ground
// plane up=0 (the caller offsets by ground height when rendering).
// Only the first `activeCount` drops are live; the rest are parked.
export function createRainState(opts) {
  const o = opts || {};
  const maxParticles = Math.max(1, Math.min(10000, Math.round(Number(o.maxParticles) || RAIN_DEFAULT_MAX)));
  const state = {
    maxParticles,
    maxActive: maxParticles, // live cap (setRainMaxActive lowers it at Q0)
    windX: 0, windY: 0,      // last drift used, m/s (renderer slants streaks by it)
    radius: Math.max(2, Number(o.radius) || 26),
    height: Math.max(2, Number(o.height) || 18),
    center: {
      x: Number(o.center && o.center.x) || 0,
      y: Number(o.center && o.center.y) || 0,
    },
    intensity: 0,     // eased 0..1, chases rainRate
    activeCount: 0,   // drops currently falling
    positions: new Float32Array(maxParticles * 3),
    speeds: new Float32Array(maxParticles),
    lengths: new Float32Array(maxParticles), // streak length, metres
    rng: mulberry32(o.seed != null ? o.seed : 0x5eed),
    time: 0,
  };
  for (let i = 0; i < maxParticles; i++) respawn(state, i, true);
  return state;
}

function respawn(state, i, anywhere) {
  const r = state.rng;
  const i3 = i * 3;
  state.positions[i3] = state.center.x + (r() * 2 - 1) * state.radius;
  state.positions[i3 + 1] = anywhere ? r() * state.height : state.height * (0.85 + r() * 0.15);
  state.positions[i3 + 2] = state.center.y + (r() * 2 - 1) * state.radius;
  const [lo, hi] = RAIN_FALL_SPEED;
  state.speeds[i] = lo + r() * (hi - lo);
  state.lengths[i] = 0.35 + r() * 0.45;
}

function rainRateOf(weather) {
  if (typeof weather === 'number') return clamp01(weather);
  if (weather && typeof weather === 'object') return clamp01(weather.rainRate);
  return 0;
}

// Advance the rain. `weather` is a rainRate number or { rainRate }.
// opts: { wind: {x, y} m/s slant, center: {x, y} to follow the player }.
// Mutates and returns `state` (it is a particle buffer, not a save file);
// dt is clamped so a hitch never teleports the shower.
export function updateRain(state, dt, weather, opts) {
  const o = opts || {};
  const step = Math.max(0, Math.min(RAIN_DT_MAX, Number(dt) || 0));
  const target = rainRateOf(weather);

  // Gather/thin gradually: intensity approaches rainRate, never snaps.
  const ease = 1 - Math.exp(-RAIN_EASE_PER_SEC * step);
  state.intensity += (target - state.intensity) * (step === 0 ? 0 : ease);
  if (Math.abs(target - state.intensity) < 0.001) state.intensity = target;
  state.time += step;

  if (o.center) {
    state.center.x = Number(o.center.x) || 0;
    state.center.y = Number(o.center.y) || 0;
  }
  const windX = Number(o.wind && o.wind.x) || 0;
  const windY = Number(o.wind && o.wind.y) || 0;
  state.windX = windX; state.windY = windY;

  const cap = Math.max(1, Math.min(state.maxParticles, state.maxActive || state.maxParticles));
  const wanted = Math.min(cap, Math.round(state.intensity * state.maxParticles));
  // Grow instantly into newly-wanted slots (they respawn at the top);
  // shrink by letting surplus drops land instead of vanishing mid-air.
  if (wanted > state.activeCount) {
    for (let i = state.activeCount; i < wanted; i++) respawn(state, i, false);
    state.activeCount = wanted;
  }

  const { positions, speeds, lengths, radius, center } = state;
  for (let i = 0; i < state.activeCount; i++) {
    const i3 = i * 3;
    positions[i3] += windX * step;
    positions[i3 + 1] -= speeds[i] * step;
    positions[i3 + 2] += windY * step;
    // Wrap around the follow box so rain stays with the player.
    if (positions[i3] < center.x - radius) positions[i3] += radius * 2;
    else if (positions[i3] > center.x + radius) positions[i3] -= radius * 2;
    if (positions[i3 + 2] < center.y - radius) positions[i3 + 2] += radius * 2;
    else if (positions[i3 + 2] > center.y + radius) positions[i3 + 2] -= radius * 2;

    if (positions[i3 + 1] > 0) continue;
    if (i < wanted) {
      respawn(state, i, false); // still raining: this drop falls again
    } else {
      // Surplus drop has landed as the shower thins: retire it by swapping
      // the last live drop into its slot (drops are interchangeable).
      const last = state.activeCount - 1;
      if (last !== i) {
        positions[i3] = positions[last * 3];
        positions[i3 + 1] = positions[last * 3 + 1];
        positions[i3 + 2] = positions[last * 3 + 2];
        speeds[i] = speeds[last];
        lengths[i] = lengths[last];
      }
      state.activeCount -= 1;
      i -= 1; // re-examine the swapped-in drop
    }
  }
  return state;
}

// Lower (or raise) the live cap without resizing the buffers: the phone tier
// keeps 360 drops, desktop keeps 900. Surplus drops retire on the next tick.
export function setRainMaxActive(state, cap) {
  const n = Math.round(Number(cap) || 0);
  if (!state || !(n >= 0)) return state ? state.maxActive : 0;
  state.maxActive = Math.max(1, Math.min(state.maxParticles, n));
  return state.maxActive;
}

// Snapshot for a renderer/HUD without exposing the buffers.
export function rainSummary(state) {
  return {
    intensity: state.intensity,
    activeCount: state.activeCount,
    maxParticles: state.maxParticles,
    maxActive: state.maxActive,
    windX: state.windX, windY: state.windY,
    raining: state.activeCount > 0,
  };
}
