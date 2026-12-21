// Rogersville: minimal seeded rain hook over rain_particles.js.
//
// This is the wiring seam, not a weather system. Rate resolution, in order:
//   1. an explicit override (window.__rsw.setRainRate in game.js; null clears)
//   2. a PR #18 weather state: an object (or function returning one) with a
//      finite `rainRate` 0..1, e.g. window.__rsw.weather()
//   3. a small seeded schedule from the profile seed, so rain can gather on
//      some days before/without the full weather slice. Day 1 stays dry.
// When PR #18 lands its weather state simply takes over via (2); nothing
// here needs to change. Rendering lives in game.js; this module is pure.

import { createRainState, updateRain, rainSummary, setRainMaxActive } from './rain_particles.js';

function clamp01(v) {
  const n = Number(v);
  return Number.isFinite(n) ? Math.max(0, Math.min(1, n)) : 0;
}

// Deterministic 0..1 hash of (seed, day, salt); same inputs, same shower.
function hash01(seed, day, salt) {
  let a = ((Number(seed) >>> 0) ^ Math.imul(day | 0, 0x9e3779b1) ^ Math.imul(salt | 0, 0x85ebca6b)) >>> 0;
  a = Math.imul(a ^ (a >>> 16), 0x21f0aaad);
  a = Math.imul(a ^ (a >>> 15), 0x735a2d97);
  return ((a ^ (a >>> 15)) >>> 0) / 4294967296;
}

// Seeded fallback schedule: ~1 day in 3 gets one shower window inside the
// day cycle (day01 0..1), gathering and thinning at the edges instead of
// flipping. Peak rate stays light (0.30..0.65); storms are PR #18's job.
export function seededRainRate(seed, day, day01) {
  const d = Math.max(1, Math.round(Number(day)) || 1);
  if (d < 2) return 0;
  if (hash01(seed, d, 1) >= 1 / 3) return 0;
  const start = 0.15 + hash01(seed, d, 2) * 0.5;       // 0.15..0.65
  const len = 0.18 + hash01(seed, d, 3) * 0.22;        // 0.18..0.40 of the day
  const peak = 0.3 + hash01(seed, d, 4) * 0.35;        // 0.30..0.65
  const p = clamp01(day01);
  if (p <= start || p >= start + len) return 0;
  const edge = Math.min(0.06, len / 3);
  const gather = Math.min(1, (p - start) / edge, (start + len - p) / edge);
  return peak * Math.max(0, gather);
}

// `weather` may be a PR #18 state object, a function returning one, or
// null/undefined. Only a finite rainRate counts, so a half-built weather
// object never silences the seeded schedule by accident.
export function resolveRainRate(opts) {
  const o = opts || {};
  if (o.override != null) return clamp01(o.override);
  let weather = o.weather;
  if (typeof weather === 'function') {
    try { weather = weather(); } catch (e) { weather = null; }
  }
  if (weather && Number.isFinite(Number(weather.rainRate))) return clamp01(weather.rainRate);
  return seededRainRate(o.seed, o.day, o.day01);
}

export function createRainHook(opts) {
  const o = opts || {};
  const seed = o.seed != null ? o.seed : 0x5eed;
  const state = createRainState({ seed, maxParticles: o.maxParticles, radius: o.radius, height: o.height });
  let override = null;
  let rate = 0;
  return {
    state,
    // Probe/override: a number pins the rate (clamped 0..1), null/undefined
    // hands control back to weather/seeded schedule. Returns the override.
    setRainRate(v) {
      override = v == null ? null : clamp01(v);
      return override;
    },
    // Live drop cap by quality tier (Q0 360, else 900).
    setMaxActive(n) { return setRainMaxActive(state, n); },
    update(dt, ctx) {
      const c = ctx || {};
      rate = resolveRainRate({ override, weather: c.weather, seed, day: c.day, day01: c.day01 });
      updateRain(state, dt, rate, { center: c.center, wind: c.wind });
      return rate;
    },
    summary() {
      return { ...rainSummary(state), rate, override };
    },
  };
}
