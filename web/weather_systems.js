// Seeded weather systems for Rogersville: a few systems per phase, gathering.
//
// Each phase (dawn / morning / night) gets 2-3 weather systems rolled from
// the world seed + day + phase, so the same save sees the same sky on every
// device and a new day re-rolls. Systems never flip: as the next system
// approaches, its parameters gather in over a long window (light dims,
// fog closes, cloud piles up) and every exposed value is rate-smoothed on
// top of that, so no frame can jump.
//
// The module owns no scene objects. update() returns a plain state the sky /
// fog / sound lanes can read:
//   kind, nextKind   current and incoming system names
//   gather           0..1, how far the next system has gathered in
//   intensity        0 clear .. 1 full storm
//   cloudCover       0..1 for the sky shader
//   fogNearScale / fogFarScale   multiply the day/night preset fog distances
//   fogGrey          0..1, mix fog colour toward storm grey
//   lightDim         0..1, fraction of sun intensity the weather removes
//   rainRate         0..1 for rain particles / audio
//   windBoost        0..1 extra wind for the sound layers
// applyWeatherToScene() is the minimal fog/sun hookup; the atmosphere lane
// can take cloudCover/rainRate from the state when it is ready.

import { streamRng } from './prng.js';

export const WEATHER_KINDS = ['clear', 'mist', 'rain', 'storm'];
export const WEATHER_PHASES = ['dawn', 'morning', 'night'];

// Per-kind target parameters. fogFarScale 0.32 in a storm pulls the preset
// 680 m far plane in to ~220 m; mist is a dawn/night blanket, not rain.
const KIND_PARAMS = {
  clear: { intensity: 0, cloudCover: 0.08, fogNearScale: 1, fogFarScale: 1, fogGrey: 0, lightDim: 0, rainRate: 0, windBoost: 0 },
  mist: { intensity: 0.35, cloudCover: 0.45, fogNearScale: 0.35, fogFarScale: 0.38, fogGrey: 0.35, lightDim: 0.22, rainRate: 0, windBoost: 0.05 },
  rain: { intensity: 0.65, cloudCover: 0.8, fogNearScale: 0.6, fogFarScale: 0.55, fogGrey: 0.6, lightDim: 0.45, rainRate: 0.65, windBoost: 0.35 },
  storm: { intensity: 1, cloudCover: 1, fogNearScale: 0.45, fogFarScale: 0.32, fogGrey: 0.85, lightDim: 0.68, rainRate: 1, windBoost: 0.8 },
};
const PARAM_KEYS = Object.keys(KIND_PARAMS.clear);

// Roll weights per phase: mist belongs to dawn and night, storms are rare
// everywhere, and clear stays the common case so weather reads as an event.
const PHASE_WEIGHTS = {
  dawn: { clear: 0.58, mist: 0.26, rain: 0.11, storm: 0.05 },
  morning: { clear: 0.68, mist: 0.08, rain: 0.17, storm: 0.07 },
  night: { clear: 0.6, mist: 0.22, rain: 0.13, storm: 0.05 },
};

const clamp01 = v => Math.min(1, Math.max(0, Number.isFinite(v) ? v : 0));
const smooth = t => { const x = clamp01(t); return x * x * (3 - 2 * x); };

// Map a day-cycle progress (0 dawn .. 1 night, night from 0.8 as in game.js)
// or a day/night preset name onto a weather phase.
export function weatherPhaseFor(progressOrName) {
  if (typeof progressOrName === 'string') {
    const n = progressOrName.toLowerCase();
    if (n === 'dawn') return 'dawn';
    if (n === 'night' || n === 'dusk') return 'night';
    return 'morning';
  }
  const p = clamp01(progressOrName);
  return p < 0.18 ? 'dawn' : p < 0.8 ? 'morning' : 'night';
}

// Where inside its phase a progress value sits, 0..1. Dawn is 0..0.18 of
// the cycle, morning 0.18..0.8, night 0.8..1 (SWARM_NIGHT_AT in game.js).
export function phaseProgressFor(progress) {
  const p = clamp01(progress);
  if (p < 0.18) return p / 0.18;
  if (p < 0.8) return (p - 0.18) / 0.62;
  return (p - 0.8) / 0.2;
}

function rollKind(rng, phase, avoid) {
  const w = PHASE_WEIGHTS[phase] || PHASE_WEIGHTS.morning;
  let total = 0;
  for (const k of WEATHER_KINDS) if (k !== avoid) total += w[k];
  let r = rng.next() * total;
  for (const k of WEATHER_KINDS) {
    if (k === avoid) continue;
    r -= w[k];
    if (r <= 0) return k;
  }
  return 'clear';
}

// The seeded plan for one phase of one day: 2-3 systems tiling the phase,
// each { kind, start, end } in phase-progress units. Pure: same seed, day
// and phase always produce the same plan. Consecutive systems differ, and
// a storm is always preceded by something milder gathering into it.
export function planWeather(seed, day, phase) {
  const ph = WEATHER_PHASES.includes(phase) ? phase : 'morning';
  const rng = streamRng(seed, 'weather', Math.max(1, Math.round(day) || 1), ph);
  const count = 2 + (rng.next() < 0.45 ? 1 : 0);
  // Random cut points, kept off the edges so every system gets real time.
  const cuts = [];
  for (let i = 0; i < count - 1; i++) cuts.push(0.22 + rng.next() * 0.56);
  cuts.sort((a, b) => a - b);
  const bounds = [0, ...cuts, 1];
  const systems = [];
  let prev = null;
  for (let i = 0; i < count; i++) {
    const kind = rollKind(rng, ph, prev);
    systems.push({ kind, start: bounds[i], end: bounds[i + 1] });
    prev = kind;
  }
  return systems;
}

export function planWeatherDay(seed, day) {
  return {
    dawn: planWeather(seed, day, 'dawn'),
    morning: planWeather(seed, day, 'morning'),
    night: planWeather(seed, day, 'night'),
  };
}

// Target parameters at a point in a phase, with the next system gathering
// in over the last `gatherSpan` of the current system's remaining time.
// Exported pure so tests can prove there is no flip at a boundary.
export function weatherTargetAt(systems, phase01, gatherSpan = 0.35) {
  const p = clamp01(phase01);
  let i = systems.findIndex(s => p < s.end);
  if (i < 0) i = systems.length - 1;
  const cur = systems[i];
  const next = systems[i + 1] || null;
  let gather = 0;
  if (next) {
    const span = Math.max(0.05, (cur.end - cur.start) * gatherSpan);
    gather = smooth((p - (cur.end - span)) / span);
  }
  const a = KIND_PARAMS[cur.kind];
  const b = next ? KIND_PARAMS[next.kind] : a;
  const out = { kind: cur.kind, nextKind: next ? next.kind : cur.kind, gather };
  for (const k of PARAM_KEYS) out[k] = a[k] + (b[k] - a[k]) * gather;
  return out;
}

export function createWeatherSystems({ seed = 0x1a2b3c4d, gatherSpan = 0.35, tau = 6 } = {}) {
  // Smoothed parameter state; starts clear and gathers toward the plan, so
  // even a mid-storm save load fades in instead of snapping.
  const cur = { ...KIND_PARAMS.clear };
  let day = 1;
  let phase = 'dawn';
  let systems = planWeather(seed, day, phase);
  let target = weatherTargetAt(systems, 0, gatherSpan);
  let curKind = target.kind;
  let curNextKind = target.nextKind;
  let curGather = target.gather;
  let started = false;

  function update(dt, { day: d = day, progress = 0, phase: ph = null, phase01 = null } = {}) {
    const nextDay = Math.max(1, Math.round(d) || 1);
    const nextPhase = ph && WEATHER_PHASES.includes(ph) ? ph : weatherPhaseFor(progress);
    if (nextDay !== day || nextPhase !== phase || !started) {
      day = nextDay;
      phase = nextPhase;
      systems = planWeather(seed, day, phase);
      started = true;
    }
    const p01 = phase01 === null || phase01 === undefined
      ? phaseProgressFor(progress) : clamp01(phase01);
    target = weatherTargetAt(systems, p01, gatherSpan);
    // Rate smoothing on top of the gather window: tau seconds to cover
    // ~63% of the remaining distance. A phase change or a clock jump can
    // only ever move the sky gradually.
    const step = Math.max(0, Math.min(2, Number.isFinite(dt) ? dt : 0));
    const k = 1 - Math.exp(-step / Math.max(0.5, tau));
    for (const key of PARAM_KEYS) cur[key] += (target[key] - cur[key]) * k;
    // Cross-fade the discrete kind/gather pair too: a phase boundary replans
    // the weather systems, and returning the new kind immediately would snap
    // the whole grade before the smoothed parameters catch up.
    if (target.kind !== curKind) {
      curNextKind = target.kind;
      curGather += (1 - curGather) * k;
      if (curGather >= 0.995) {
        curKind = target.kind;
        curNextKind = target.nextKind;
        curGather = target.gather;
      }
    } else {
      curNextKind = target.nextKind;
      curGather += (target.gather - curGather) * k;
    }
    return state();
  }

  function state() {
    return {
      day, phase,
      kind: curKind, nextKind: curNextKind, gather: curGather,
      intensity: cur.intensity, cloudCover: cur.cloudCover,
      fogNearScale: cur.fogNearScale, fogFarScale: cur.fogFarScale,
      fogGrey: cur.fogGrey, lightDim: cur.lightDim,
      rainRate: cur.rainRate, windBoost: cur.windBoost,
      systems: systems.map(s => ({ ...s })),
    };
  }

  return { update, state, plan: (d, ph) => planWeather(seed, d, ph) };
}

// Minimal scene hookup: scale the fog distances and sun intensity the
// day/night system last wrote, and grey the fog colour. The base values are
// re-captured whenever something else (a preset change, the day clock)
// writes fog/sun, detected by the live value differing from what weather
// last wrote — so weather never fights the preset owner, it only leans on
// its output. `grey` is a THREE.Color-like {r,g,b} or a hex number handled
// by the caller's colour object via setHex/lerpColors when available.
export function createWeatherSceneApplier({ fog = null, sun = null } = {}) {
  let base = null;
  let written = null;
  const grey = { r: 0.42, g: 0.45, b: 0.48 };

  function apply(state) {
    if (!state) return;
    if (fog) {
      const moved = !written
        || Math.abs(fog.near - written.near) > 0.5
        || Math.abs(fog.far - written.far) > 0.5;
      if (moved) {
        base = {
          near: fog.near, far: fog.far,
          color: fog.color ? { r: fog.color.r, g: fog.color.g, b: fog.color.b } : null,
          sunI: sun ? sun.intensity : null,
        };
      }
      fog.near = Math.max(8, base.near * state.fogNearScale);
      fog.far = Math.max(fog.near + 40, base.far * state.fogFarScale);
      if (fog.color && base.color) {
        const g = clamp01(state.fogGrey) * 0.75;
        fog.color.r = base.color.r + (grey.r - base.color.r) * g;
        fog.color.g = base.color.g + (grey.g - base.color.g) * g;
        fog.color.b = base.color.b + (grey.b - base.color.b) * g;
      }
      written = { near: fog.near, far: fog.far };
    }
    if (sun && base && base.sunI !== null && base.sunI !== undefined) {
      // Sun base refresh: if the live intensity is not what weather wrote
      // last frame, the preset owner moved it; adopt it as the new base.
      if (written && written.sunI !== undefined
          && Math.abs(sun.intensity - written.sunI) > 0.02) {
        base.sunI = sun.intensity;
      }
      sun.intensity = base.sunI * (1 - clamp01(state.lightDim));
      if (written) written.sunI = sun.intensity;
    }
  }

  return { apply, _base: () => base };
}
