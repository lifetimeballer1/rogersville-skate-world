// Dead infrastructure + dread for Rogersville: After the Quiet (VFX slice 5).
//
// Pure math only: no THREE, no DOM, no Math.random. Every seeded choice goes
// through prng.js hash32, so the same town seed gives the same dead lamps,
// the same lit safe windows and the same dread events on every device.
//
// Decisions baked in (2026-12-17 atmosphere direction):
// - Lights are MOSTLY DEAD. ~74% of street lamps never come on, ~17% flicker
//   sporadically (long dark gaps, short buzzing bursts), ~6% burn dim and
//   ~3% burn steady. Emissive only -- this module never creates a light.
// - Lit windows belong to safe POIs only. Everywhere else the glass is dark:
//   a lit window must read as "someone / a generator is in there", i.e. safe.
// - Visibility stays very good. Dread thickens fog modestly (creek fog more
//   than general fog), cools/desaturates the grade a little and closes the
//   vignette a little. It never turns the town into soup.
// - One tower beacon still blinks. Smoke still rises somewhere. The Hollow
//   give eye-glint and breath hooks, not jump scares.
//
// Wiring (game.js is NOT touched by this slice; the integrator does this):
//   import { createDreadController } from './dread.js';
//   const dread = createDreadController({ seed: survivalProfile.seed });
//   // per frame / few Hz:
//   const out = dread.update(dt, {
//     night: nightP,                 // 0..1
//     interestScore: duskInterest().score, // live scale 0..11 (or interest01)
//     hollowDist: nearestHollowDist, // metres, Infinity when none
//     hollowCount: swarm.enemies.length,
//     storm: storm01,                // 0..1
//     health01: state.health / 100,
//   });
//   post.setGrade(out.post);         // saturation/contrast/temp/vignette/grain
//   scene.fog.density = baseFogDensity * out.fog.densityMul; // if exp2 fog
//   // or scale fog near/far by out.fog.nearMul / out.fog.farMul
//   if (out.event) soundLayers.playDreadEvent(out.event); // sparse, seeded
//   dressing.setDread(out.dread);    // optional: flicker gets worse
//
// Lamp/window/tower/smoke/Hollow hooks below return plain descriptors; the
// owning systems (dressing, buildings, landmarks, swarm, sound) render them.

import { hash32 } from './prng.js';

export const clamp01 = (v) => {
  const n = Number(v);
  return Number.isFinite(n) ? Math.min(1, Math.max(0, n)) : 0;
};
const clamp = (v, lo, hi) => Math.min(hi, Math.max(lo, v));
const lerp = (a, b, t) => a + (b - a) * t;
const smoothstep = (a, b, v) => {
  const t = clamp01((v - a) / (b - a));
  return t * t * (3 - 2 * t);
};
// Deterministic 0..1 from a hash.
const unit = (h) => (h >>> 0) / 4294967296;

// ------------------------------------------------------------- dread scalar --

// Max contribution of each input to the noisy-or combine below. Night and a
// close Hollow dominate; Interest is a slow background pressure (the town
// knows you are stocked/lit), storm and being hurt sharpen everything.
export const DREAD_WEIGHTS = Object.freeze({
  night: 0.34,
  interest: 0.22,
  hollow: 0.55,
  storm: 0.28,
  hurt: 0.30,
});

export const DREAD_BANDS = Object.freeze([
  { max: 0.12, label: 'quiet' },
  { max: 0.38, label: 'uneasy' },
  { max: 0.58, label: 'watched' },
  { max: 0.78, label: 'hunted' },
  { max: Infinity, label: 'overwhelming' },
]);

export function dreadBand(dread) {
  const d = clamp01(dread);
  for (const band of DREAD_BANDS) if (d <= band.max) return band.label;
  return 'overwhelming';
}

// Normalise the many shapes the live game can hand us into 0..1 inputs.
export function normalizeDreadInputs(inputs = {}) {
  const night = clamp01(inputs.night ?? inputs.night01 ?? 0);

  let interest;
  if (inputs.interest01 !== undefined) interest = clamp01(inputs.interest01);
  else if (inputs.interestScore !== undefined) {
    // Live duskInterest() scale: 0..11, neutral 4. Neutral must still press
    // a little at night, so map 4 -> ~0.36, 11 -> 1.
    interest = clamp01((Number(inputs.interestScore) || 0) / 11);
  } else if (inputs.interest !== undefined) {
    const v = Number(inputs.interest) || 0;
    interest = v > 1 ? clamp01(v / 11) : clamp01(v);
  } else interest = 0;

  let hollow;
  if (inputs.hollow01 !== undefined) hollow = clamp01(inputs.hollow01);
  else {
    const dist = Number(inputs.hollowDist);
    const count = Math.max(0, Math.floor(Number(inputs.hollowCount) || 0));
    if (!Number.isFinite(dist) && count === 0) hollow = 0;
    else {
      // Full pressure inside ~6 m, gone by ~55 m; extra bodies add a little.
      const near = Number.isFinite(dist) ? 1 - smoothstep(6, 55, dist) : 0.35;
      hollow = clamp01(near * (0.75 + 0.25 * Math.min(1, count / 6))
        + (count > 0 ? 0.08 : 0));
    }
  }
  // The Hollow are a night pressure; by day the same proximity is only a
  // third as dreadful (you can see them, and they mostly are not there).
  hollow *= 0.3 + 0.7 * night;

  const storm = clamp01(inputs.storm ?? inputs.storm01 ?? 0);
  const health01 = inputs.health01 !== undefined
    ? clamp01(inputs.health01)
    : (inputs.health !== undefined
      ? clamp01((Number(inputs.health) || 0) > 1
        ? (Number(inputs.health) || 0) / 100
        : Number(inputs.health))
      : 1);
  // Only real hurt counts; a scratch is not dread. 0 at >=65%, 1 at <=5%.
  const hurt01 = clamp01((0.65 - health01) / 0.6);

  return { night, interest, hollow, storm, health01, hurt: hurt01 * hurt01 };
}

// Target dread (unsmoothed) for one set of inputs. Noisy-or combine:
// monotonic in every input, bounded 0..1, no single input maxes it alone.
export function dreadTarget(inputs = {}) {
  const n = normalizeDreadInputs(inputs);
  const w = DREAD_WEIGHTS;
  const survive = (1 - w.night * n.night)
    * (1 - w.interest * n.interest * (0.35 + 0.65 * n.night))
    * (1 - w.hollow * n.hollow)
    * (1 - w.storm * n.storm)
    * (1 - w.hurt * n.hurt);
  return clamp01(1 - survive);
}

// Everything downstream systems consume, derived from the scalar. All ranges
// are deliberately modest: visibility stays very good even at dread 1.
export function dreadOutputs(dread, inputs = {}) {
  const d = clamp01(dread);
  const n = normalizeDreadInputs(inputs);
  const e = d * d * (3 - 2 * d); // smooth ease; low dread barely touches look
  return {
    dread: d,
    band: dreadBand(d),
    inputs: n,
    fog: {
      // Exponential-fog density multiplier (scene.fog.density *= this).
      densityMul: 1 + 0.55 * e,
      // Linear-fog alternative: pull near/far in a little, never soup.
      nearMul: 1 - 0.25 * e,
      farMul: 1 - 0.28 * e, // >= 0.72: you can still see across town
      // Creek/river fog banks thicken more than general fog (direction:
      // fog hugs the creeks). Multiplier for the atmosphere creek layer.
      creekMul: 1 + 0.9 * e,
      // Slight blue-grey shift amount for fog colour lerp, 0..1.
      coolShift: 0.45 * e,
    },
    grade: {
      saturationMul: 1 - 0.28 * e, // multiply the preset saturation
      contrastAdd: 0.10 * e,
      temperatureAdd: -0.18 * e, // cooler
      exposureMul: 1 - 0.07 * e, // barely darker; readability first
    },
    vignette: 0.15 + 0.27 * e, // visual_post uVignette scale, cap 0.42
    // Slow breathing pulse on the vignette when hurt and hunted. Amplitude
    // is added to vignette by the integrator as amp*sin(2*pi*rateHz*t).
    vignettePulse: {
      amplitude: 0.05 * n.hurt * clamp01(n.hollow + 0.4 * d),
      rateHz: 0.55 + 0.75 * n.hurt, // ~heartbeat-ish, never strobing
    },
    static: {
      grain: 0.003 + 0.011 * e, // visual_post uGrain scale, cap 0.014
      // Radio static amount for the sound layer (bag radio): crisp, close,
      // ducks under gravel -- that mixing stays in the sound slice.
      radio: clamp01(0.15 + 0.65 * e + 0.2 * n.hollow),
      // Occasional single-frame tear probability per second (post hook).
      tearPerSec: 0.02 + 0.25 * e * e,
    },
    // Sparse dread events (distant metal, creak, lamp surge...). Even at
    // max dread this is ~1 per 25 s; at rest ~1 per 5 minutes.
    event: {
      ratePerMin: 0.2 + 2.2 * e,
      meanIntervalSec: 60 / (0.2 + 2.2 * e),
    },
    lamp: {
      // Flicker lamps fail more often / stay dark longer as dread rises.
      dropoutMul: 1 + 0.8 * e,
      surgeChance: 0.04 + 0.20 * e, // brief too-bright buzz before dropout
    },
  };
}

// Patch object shaped for visual_post.setGrade(). Base grade values are the
// caller's current preset; dread only nudges them.
export function dreadPostPatch(outputs, base = {}) {
  const o = outputs && outputs.grade ? outputs : dreadOutputs(outputs);
  const sat = Number.isFinite(Number(base.saturation)) ? Number(base.saturation) : 1;
  const con = Number.isFinite(Number(base.contrast)) ? Number(base.contrast) : 1;
  const temp = Number.isFinite(Number(base.temperature)) ? Number(base.temperature) : 0;
  return {
    saturation: clamp(sat * o.grade.saturationMul, 0, 2),
    contrast: clamp(con + o.grade.contrastAdd, 0, 2),
    temperature: clamp(temp + o.grade.temperatureAdd, -1, 1),
    vignette: clamp(o.vignette, 0, 1),
    grain: clamp(o.static.grain, 0, 0.2),
  };
}

// ------------------------------------------------------------ dread events --

export const DREAD_EVENT_KINDS = Object.freeze([
  'distant-metal', // sparse distant metal, abandoned town
  'timber-creak',
  'lamp-surge', // a flicker lamp buzzes bright, then dies again
  'tower-double-blink',
  'window-darkens', // a safe-POI window goes out for a while
  'radio-voice-ghost', // static almost resolves; voice stays chapters away
  'dog-bark-far',
  'sign-swing', // road sign creaking in the breeze
]);

// The index-th seeded dread event at a given dread level. Delay is an
// exponential-ish draw around the mean interval so events feel unmetered,
// with a hard floor so they can never machine-gun.
export function dreadEventFor(seed, index, dread) {
  const d = clamp01(dread);
  const mean = dreadOutputs(d).event.meanIntervalSec;
  const uDelay = unit(hash32(seed, 'dread-event-delay', index));
  const uKind = unit(hash32(seed, 'dread-event-kind', index));
  // Weighted kinds: metal/creak common, voice-ghost rare and night-only.
  const weights = [0.24, 0.20, 0.14, 0.08, 0.08, 0.04, 0.10, 0.12];
  let acc = 0;
  let kind = DREAD_EVENT_KINDS[0];
  for (let i = 0; i < weights.length; i++) {
    acc += weights[i];
    if (uKind <= acc) { kind = DREAD_EVENT_KINDS[i]; break; }
  }
  if (kind === 'radio-voice-ghost' && d < 0.45) kind = 'distant-metal';
  const delaySec = clamp(-Math.log(1 - uDelay * 0.999) * mean, 6, mean * 4);
  return { index, kind, delaySec, dread: d };
}

// Stateful controller: asymmetric smoothing (dread rises in ~1 s when a
// Hollow closes in, ebbs over ~6 s) plus the seeded event clock.
export function createDreadController({ seed = 1 } = {}) {
  let dread = 0;
  let eventIndex = 0;
  let eventIn = dreadEventFor(seed, 0, 0).delaySec;
  let elapsed = 0;

  function update(dt, inputs = {}) {
    const step = clamp(Number(dt) || 0, 0, 0.25);
    elapsed += step;
    const target = dreadTarget(inputs);
    const tau = target > dread ? 1.1 : 6.0;
    dread += (target - dread) * (1 - Math.exp(-step / tau));
    dread = clamp01(dread);

    let event = null;
    eventIn -= step;
    if (eventIn <= 0) {
      event = dreadEventFor(seed, eventIndex, dread);
      eventIndex += 1;
      eventIn = dreadEventFor(seed, eventIndex, dread).delaySec;
    }
    const out = dreadOutputs(dread, inputs);
    out.target = target;
    out.event = event; // non-null on the frame an event fires
    out.nextEventInSec = Math.max(0, eventIn);
    out.elapsed = elapsed;
    return out;
  }

  return {
    update,
    get dread() { return dread; },
    reset() {
      dread = 0; eventIndex = 0; elapsed = 0;
      eventIn = dreadEventFor(seed, 0, 0).delaySec;
    },
  };
}

// ------------------------------------------------------- dead street lamps --

export const LAMP_STATES = Object.freeze(['dead', 'flicker', 'dim', 'steady']);
// Mostly dead, sporadic flicker (2026-12-17 decision). Fractions of lamps.
export const LAMP_STATE_FRACTIONS = Object.freeze({
  dead: 0.74, flicker: 0.17, dim: 0.06, steady: 0.03,
});

// Seeded identity of one lamp. `key` should be stable per lamp (index, or
// rounded x/y) so a lamp keeps its fate across sessions and quality levels.
export function lampStateFor(seed, key) {
  const roll = unit(hash32(seed, 'lamp-state', key));
  const f = LAMP_STATE_FRACTIONS;
  let state = 'dead';
  if (roll >= f.dead + f.flicker + f.dim) state = 'steady';
  else if (roll >= f.dead + f.flicker) state = 'dim';
  else if (roll >= f.dead) state = 'flicker';
  const r2 = unit(hash32(seed, 'lamp-phase', key));
  const r3 = unit(hash32(seed, 'lamp-temper', key));
  return {
    key,
    state,
    seed,
    phase: r2 * 60, // seconds offset into its cycle
    // Flicker cycle: long dark gap, short attempt. 9..22 s period.
    periodSec: 9 + r3 * 13,
    // Fraction of the cycle it even tries to light: 6..16%.
    duty: 0.06 + r2 * 0.10,
    brightness: state === 'steady' ? 0.85 + r3 * 0.15
      : state === 'dim' ? 0.30 + r3 * 0.18
        : state === 'flicker' ? 0.55 + r3 * 0.45 : 0,
    // Sodium-vapour orange, some lamps greener/sicker than others.
    emissive: state === 'dead' ? 0x1a1d1f : (r3 < 0.25 ? 0xcfe8a8 : 0xffb45e),
    glow: state !== 'dead',
  };
}

// Instantaneous lamp level 0..1 (before night scaling). Pure in t.
export function lampLevel(lamp, tSec, { dread = 0 } = {}) {
  if (!lamp || lamp.state === 'dead') return 0;
  const t = Number(tSec) || 0;
  if (lamp.state === 'steady') {
    // Mains hum you can barely see; never drops out.
    return lamp.brightness * (0.97 + 0.03 * Math.sin(t * 47 + lamp.phase));
  }
  if (lamp.state === 'dim') {
    // Slow breathing sag, like a dying ballast on a weak feeder.
    const sag = 0.82 + 0.18 * Math.sin(t * 0.35 + lamp.phase);
    return lamp.brightness * sag;
  }
  // Flicker: sporadic. Inside the short active window it buzzes in
  // ~1/14 s buckets with seeded dropouts; outside it is simply dead.
  const d = clamp01(dread);
  const cycle = ((t + lamp.phase) % lamp.periodSec) / lamp.periodSec;
  const duty = lamp.duty / (1 + 0.8 * d); // dread: tries less often
  if (cycle > duty) return 0;
  const bucket = Math.floor((t + lamp.phase) * 14);
  const roll = unit(hash32(lamp.seed, 'lamp-buzz', lamp.key, bucket));
  if (roll < 0.38 + 0.25 * d) return 0; // dropout
  if (roll > 0.96) return Math.min(1.25, lamp.brightness * 1.35); // surge
  return lamp.brightness * (0.45 + 0.55 * roll);
}

// Emissive intensity for a lamp head material, matching the dressing scale
// (was 0.12 + night*4.2 for every lamp; now dead lamps stay dark glass).
export function lampEmissiveIntensity(lamp, tSec, { night = 1, dread = 0 } = {}) {
  const n = clamp01(night);
  if (!lamp || lamp.state === 'dead') return 0.015 * n; // faint glass sheen
  return n * (0.05 + lampLevel(lamp, tSec, { dread }) * 4.2);
}

// Ground-glow disc opacity for one lamp (additive disc in the dressing).
export function lampGlowOpacity(lamp, tSec, { night = 1, dread = 0 } = {}) {
  if (!lamp || !lamp.glow) return 0;
  return clamp01(night) * 0.34 * clamp01(lampLevel(lamp, tSec, { dread }));
}

// ------------------------------------------------------------- lit windows --

// Only safe POIs get lit windows. A non-safe building is always dark, no
// matter the seed -- that readability is the point. Safe POIs light a seeded
// minority of windows, steady warm (generator / lantern), never flickering
// like a street lamp: steady light = people keeping it alive.
export function windowStateFor(seed, key, { safePoi = false, night = 1 } = {}) {
  if (!safePoi) {
    return { key, lit: false, emissive: 0x0d1216, emissiveIntensity: 0, safePoi: false };
  }
  const roll = unit(hash32(seed, 'window-lit', key));
  const lit = roll < 0.38;
  const warm = unit(hash32(seed, 'window-warm', key));
  return {
    key,
    lit,
    safePoi: true,
    emissive: warm < 0.3 ? 0xffc98a : 0xffd9a0,
    emissiveIntensity: lit ? clamp01(night) * (1.6 + warm * 1.2) : 0,
    steady: true,
  };
}

// ------------------------------------------------------- tower + smoke hooks --

// The one aviation beacon that still blinks: slow, mostly dark, a short red
// pulse every 6 s. At high dread it occasionally double-blinks (the seeded
// dread event 'tower-double-blink' is the sound-side cue for the same beat).
export function towerBlink(tSec, { dread = 0, phase = 0 } = {}) {
  const period = 6;
  const t = ((Number(tSec) || 0) + phase) % period;
  const pulse = (centre) => {
    const dt = Math.abs(t - centre);
    return dt >= 0.22 ? 0 : Math.cos((dt / 0.22) * Math.PI * 0.5) ** 2;
  };
  let level = pulse(0.3);
  if (clamp01(dread) > 0.6) level = Math.max(level, 0.8 * pulse(0.95));
  return {
    level: clamp01(level),
    emissive: 0xff2a1e,
    emissiveIntensity: clamp01(level) * 5,
    periodSec: period,
  };
}

// Smoke column descriptor for the particle/landmark owner: somebody, or
// something, is still burning. Storm bends and thins it; dread makes it
// darker and a little denser (a fire being fed, not a chimney at rest).
export function smokeColumn({ storm = 0, dread = 0, windDir = 0 } = {}) {
  const s = clamp01(storm);
  const d = clamp01(dread);
  return {
    ratePerSec: 6 + 5 * d,
    riseSpeed: lerp(1.6, 0.9, s), // m/s; storm flattens the column
    driftSpeed: 0.4 + 3.2 * s,
    driftDir: windDir,
    opacity: clamp01(0.32 + 0.25 * d - 0.12 * s),
    darkness: clamp01(0.35 + 0.45 * d), // 0 pale woodsmoke, 1 oily black
    heightM: lerp(26, 13, s),
    spreadM: 2.2 + 2.5 * s,
  };
}

// ------------------------------------------------------------ Hollow hooks --

// Eye-glint: two pinpoints when a Hollow faces you at night. Fades with
// distance, gated by a slow seeded blink so it is not a constant HUD marker.
export function hollowEyeGlint({
  seed = 1, key = 0, dist = Infinity, facing01 = 0, night = 1, dread = 0, t = 0,
} = {}) {
  const d = Number(dist);
  const near = Number.isFinite(d) ? 1 - smoothstep(4, 42, d) : 0;
  const blinkCycle = 3.7 + unit(hash32(seed, 'hollow-blink', key)) * 2.6;
  const phase = unit(hash32(seed, 'hollow-blink-phase', key)) * blinkCycle;
  const bt = ((Number(t) || 0) + phase) % blinkCycle;
  const eyesOpen = bt > 0.16 ? 1 : bt / 0.16; // brief close, mostly open
  const level = clamp01(near * clamp01(facing01) * clamp01(night)
    * eyesOpen * (0.55 + 0.45 * clamp01(dread)));
  return {
    level,
    emissive: 0xd8e6c8, // pale, not red: wrong-animal eyeshine
    emissiveIntensity: level * 3.2,
    blinkCycleSec: blinkCycle,
  };
}

// Breath hook for VFX (cold puff) + sound (close, wet, too slow). Rate rises
// with exertion; audibility/puff size fall off fast with distance.
export function hollowBreath({ dist = Infinity, t = 0, exertion = 0, cold = 0.6 } = {}) {
  const d = Number(dist);
  const near = Number.isFinite(d) ? 1 - smoothstep(1.5, 16, d) : 0;
  const rateHz = 0.16 + 0.30 * clamp01(exertion); // 10..28 breaths/min
  const phase = ((Number(t) || 0) * rateHz) % 1;
  // Exhale is the first 40% of the cycle, with a soft attack.
  const exhale = phase < 0.4 ? Math.sin((phase / 0.4) * Math.PI) : 0;
  return {
    rateHz,
    exhale: clamp01(exhale),
    puffOpacity: clamp01(exhale * near * clamp01(cold) * 0.5),
    audioGain: clamp01(near * (0.35 + 0.65 * exhale)),
  };
}
