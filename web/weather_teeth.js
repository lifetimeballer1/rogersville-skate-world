// Weather teeth (VFX slice 4): rain splashes, wet sheen grade hooks,
// rare lightning + delayed thunder, wind debris gusts, and the rain
// audio layer. Plan: roger-vfx-atmosphere-plan.md slice 4.
//
// Ownership: this module is self-contained so game.js wiring is a few
// lines and sound_layers.js is untouched. It reads the weather state
// weather_systems.js already produces ({ kind, rainRate, windBoost,
// intensity, gather }) and never writes back into it.
//
//   const teeth = createWeatherTeeth({ seed, quality: 1 });
//   const st = teeth.update(dt, { weather: weatherState,
//     center: { x: player.x, y: player.y }, windDir: { x: 0.8, y: 0.6 },
//     roof01, surface, speed, mode, muted, playing, duck01, day, phase });
//   // st.splashes / st.debris: typed-array pools for one instanced draw
//   // st.grade: wet-sheen grade hook values (see wetGrade)
//   // st.flash: 0..FLASH_PEAK sky/fog/hemi flash level this frame
//   // st.events: [{ type:'flash', distanceM, thunderDelayS, peak }, ...]
//   // st.rainMix: pure rain-audio target levels (see rainMixLevels)
//
//   const rainAudio = createRainAudio({ ctx, master, buffer, seed });
//   rainAudio.update(dt, { ...same input, wetness: st.wetness });
//   for (const e of st.events) if (e.type === 'flash')
//     rainAudio.thunder({ delayS: e.thunderDelayS, distanceM: e.distanceM });
//
//   const gradeApplier = createWetGradeApplier({ post });
//   gradeApplier.apply(st.grade); // post.setGrade, base-captured
//
// Hard rules honoured (plan phone budget + photosensitivity):
//   - Fixed pools, no per-frame allocation (events array only grows on
//     an actual flash/thunder, a handful of times per storm).
//   - setQuality(0|1|2): debris shed first, then splash count.
//   - Lightning is a SINGLE smooth pulse, storm only, rare, with a hard
//     minimum interval between flashes. It never strobes: one rise, one
//     decay, peak capped well under full white.
//   - Thunder delay scales with the seeded strike distance (speed of
//     sound), and its synth darkens/softens with that distance.
//   - Rain audio ducks under gravel like the bag radio does; gravel
//     stays the loudest thing in the mix. All synthesized, persistent
//     nodes only (2 looped chains + scheduled patter/thunder bursts),
//     routed through the caller's master so M mute owns it.
//   - Deterministic: every roll comes from streamRng(seed, ...). No
//     Math.random anywhere in this file.

import { streamRng } from './prng.js';

const clamp01 = v => Math.min(1, Math.max(0, Number.isFinite(v) ? v : 0));
const clamp = (v, a, b) => Math.min(b, Math.max(a, Number.isFinite(v) ? v : a));
const lerp = (a, b, t) => a + (b - a) * t;

// ---------------------------------------------------------------- caps ---
// Phone Q1 budget from the plan: ambient+event particles <= ~900 live.
// Splashes are flat rings and debris bits are tiny cards; both pools
// together stay far under that even at Q2.
export const TEETH_QUALITY_CAPS = Object.freeze([
  Object.freeze({ splashes: 36, debris: 0 }),    // Q0: governor shed state
  Object.freeze({ splashes: 120, debris: 48 }),  // Q1: phone
  Object.freeze({ splashes: 220, debris: 90 }),  // Q2: desktop
]);

// ------------------------------------------------------------ lightning ---
export const FLASH_PEAK = 0.5;          // never full white
export const FLASH_RISE_S = 0.14;       // smooth rise, no hard cut
export const FLASH_DECAY_S = 0.55;      // single decay tail
export const FLASH_MIN_INTERVAL_S = 20; // hard floor between flashes
export const FLASH_FIRST_DELAY_S = 12;  // storm must settle before first
export const STORMINESS_FLASH_MIN = 0.75;
export const SPEED_OF_SOUND_MS = 343;

// How stormy the weather state is, 0..1. A gathering storm counts before
// it fully arrives (kind/nextKind + gather), so teeth grow in with it
// instead of flipping on at a boundary — same rule as the weather plan.
export function storminess(weather) {
  if (!weather || typeof weather !== 'object') return 0;
  const rain = clamp01(weather.rainRate);
  const intensity = clamp01(weather.intensity);
  let kindBoost = 0;
  if (weather.kind === 'storm') kindBoost = 1;
  else if (weather.nextKind === 'storm') kindBoost = clamp01(weather.gather) * 0.8;
  else if (weather.kind === 'rain') kindBoost = 0.45;
  return clamp01(Math.max(intensity, rain * 0.9, kindBoost * Math.max(rain, 0.55)));
}

// Single-pulse flash envelope at `ageS` seconds after the strike.
// Unimodal by construction: smoothstep rise, exponential decay, and it
// is exactly 0 before the strike and after FLASH_RISE+~4*DECAY.
export function flashEnvelope(ageS) {
  const age = Number(ageS);
  if (!Number.isFinite(age) || age < 0) return 0;
  if (age < FLASH_RISE_S) {
    const t = age / FLASH_RISE_S;
    return FLASH_PEAK * t * t * (3 - 2 * t);
  }
  return FLASH_PEAK * Math.exp(-(age - FLASH_RISE_S) / FLASH_DECAY_S);
}

// Seeded interval to the next flash. Rare: 26..64 s of full storm,
// stretched further while the storm is only just gathering. The hard
// floor is enforced again by the scheduler, not just here.
export function lightningIntervalS(rngValue, storm01) {
  const base = 26 + clamp01(rngValue) * 38;
  const stretch = 1 + (1 - clamp01(storm01)) * 1.5;
  return Math.max(FLASH_MIN_INTERVAL_S, base * stretch);
}

// Strike distance -> thunder character. Delay is physics (distance /
// speed of sound); gain, attack and brightness fall off with distance
// so a far strike is a soft low roll and a near one has a crack.
export function thunderFor(distanceM) {
  const d = clamp(distanceM, 150, 4200);
  const near01 = clamp01(1 - (d - 150) / 2600); // 1 close .. 0 far
  return {
    distanceM: d,
    delayS: d / SPEED_OF_SOUND_MS,
    near01,
    peak: lerp(0.16, 0.46, Math.pow(near01, 1.4)),
    attackS: lerp(0.45, 0.03, near01),
    durationS: lerp(4.6, 2.6, near01),
    bodyFreqStartHz: lerp(150, 340, near01),
    bodyFreqEndHz: lerp(42, 62, near01),
    crack01: clamp01((near01 - 0.45) / 0.55), // crack layer only when close
    sub01: near01 * near01,
  };
}

// ------------------------------------------------------------- wet sheen ---
// Wetness integrates rainRate: surfaces wet through in ~20 s of rain and
// take ~4 minutes to dry, so sheen outlives the shower that made it.
export const WET_TAU_UP_S = 20;
export const WET_TAU_DOWN_S = 240;

export function stepWetness(wetness, rainRate, dt) {
  const w = clamp01(wetness);
  const target = clamp01(rainRate);
  const step = clamp(dt, 0, 2);
  const tau = target > w ? WET_TAU_UP_S : WET_TAU_DOWN_S;
  return clamp01(w + (target - w) * (1 - Math.exp(-step / tau)));
}

// Grade hook values for a wetness (+ optional flash) level. Pure numbers
// the caller leans on the existing grade — no new materials, no extra
// post pass. Multipliers are relative to whatever base grade slice 1
// settles on; the applier below captures that base instead of assuming.
export function wetGrade(wetness, flash = 0) {
  const w = clamp01(wetness);
  const f = clamp01(flash);
  return {
    wetness: w,
    flash: f,
    saturationMul: 1 - 0.16 * w + 0.05 * f,
    temperatureAdd: -0.10 * w - 0.06 * f,   // cooler when wet / flashing
    contrastMul: 1 + 0.05 * w,
    vignetteAdd: 0.05 * w - 0.08 * f,       // flash opens the frame up
    bloomThresholdMul: 1 - 0.18 * w,        // wet highlights catch bloom
    fogGreyAdd: 0.22 * w,                   // for the fog lean, if wanted
    groundDarken01: 0.35 * w,               // field/ground tint hook
    sheen01: Math.pow(w, 1.5),              // puddle/specular hook 0..1
    roadDarken01: 0.30 * w,                 // road ribbon vertex-colour darken (S5)
    roadSeam01: Math.pow(w, 1.5),           // wet seam line strength on the road (S5)
    exposureMul: 1 - 0.04 * w + 0.35 * f,   // caller may lean exposure
  };
}

// Leans wetGrade values onto visual_post's setGrade. Base grade is
// captured on first apply (or via setBase when slice 1 retunes), so
// this never fights the grade owner — it only offsets from its base,
// the same contract createWeatherSceneApplier uses for fog/sun.
export function createWetGradeApplier({ post = null, base = null } = {}) {
  // Defaults mirror visual_post.js grade defaults at slice-4 base; if
  // slice 1 lands first, pass its grade as `base` (or call setBase).
  let baseGrade = base ? { ...base } : {
    saturation: 0.80, temperature: 0.16, contrast: 1.02,
    vignette: 0.15, bloomThreshold: 0.78,
  };
  let lastKey = '';
  function apply(grade) {
    if (!post || typeof post.setGrade !== 'function' || !grade) return false;
    const next = {
      saturation: clamp(baseGrade.saturation * grade.saturationMul, 0, 2),
      temperature: clamp(baseGrade.temperature + grade.temperatureAdd, -1, 1),
      contrast: clamp(baseGrade.contrast * grade.contrastMul, 0, 2),
      vignette: clamp(baseGrade.vignette + grade.vignetteAdd, 0, 1),
      bloomThreshold: Math.max(0.05, baseGrade.bloomThreshold * grade.bloomThresholdMul),
    };
    // Skip no-op writes (dry + no flash) so the post chain is untouched
    // in clear weather; flash frames still update every frame.
    const key = [next.saturation, next.temperature, next.contrast,
      next.vignette, next.bloomThreshold].map(v => v.toFixed(4)).join(',');
    if (key === lastKey) return false;
    lastKey = key;
    post.setGrade(next);
    return true;
  }
  return {
    apply,
    setBase(next) { if (next) { baseGrade = { ...baseGrade, ...next }; lastKey = ''; } },
    base: () => ({ ...baseGrade }),
  };
}

// -------------------------------------------------------------- splashes ---
// S5: road splashes read bigger and denser than grass ones, from one pool.
// Each spawn tries 3 points in the 14 m ring and takes the first on asphalt;
// road rings get a larger max radius and a longer life than grass rings.
export const SPLASH_ROAD_TRIES = 3;
export const SPLASH_ROAD_RADIUS = Object.freeze([0.18, 0.36]);
export const SPLASH_GRASS_RADIUS = Object.freeze([0.08, 0.16]);
export const SPLASH_ROAD_LIFE = Object.freeze([0.40, 0.74]);
export const SPLASH_GRASS_LIFE = Object.freeze([0.34, 0.64]);

// Ring visual for one splash at age01 of its life: expands fast then
// settles, alpha fades out. Renderer: flat ring/decal at (x, ground, -y)
// scaled by radiusM, alpha by alpha01. No allocation.
export function splashVisual(age01, maxRadiusM = 0.16) {
  const t = clamp01(age01);
  const expand = 1 - Math.pow(1 - t, 2.2);
  return {
    radiusM: Math.max(0.01, maxRadiusM) * (0.25 + 0.75 * expand),
    alpha01: (1 - t) * (1 - t) * 0.85,
  };
}

// Splash spawn rate (per second) near the player by rain rate + quality.
export function splashRatePerS(rainRate, quality = 1) {
  const q = TEETH_QUALITY_CAPS[clamp(Math.round(quality) || 0, 0, 2)];
  const full = q.splashes * 2.4; // ~0.42 s mean life keeps pool ~full
  return Math.pow(clamp01(rainRate), 1.25) * full;
}

// ----------------------------------------------------------------- gusts ---
// Debris gust envelope: smooth in/out, peak mid-gust, 0 at both ends.
export function gustEnvelope(age01) {
  const t = clamp01(age01);
  const s = Math.sin(Math.PI * t);
  return s * s;
}

// ------------------------------------------------------------ rain audio ---
// Shared spec so the offline QA render (proactivity/vfx4-audio) mirrors
// the live graph's filters/levels instead of inventing its own.
export const RAIN_AUDIO_SPEC = Object.freeze({
  bodyPeak: 0.16,          // storm, open sky, standing still
  hissPeak: 0.04,         // high spray layer over the body
  patterPeak: 0.07,       // per-tick roof patter peak (before jitter)
  dripPeak: 0.12,          // post-rain roof drips
  bodyFreqOpenHz: 1500,    // lowpass, open sky
  bodyFreqRoofHz: 520,     // muffled under a roof
  hissFreqHz: 3800,        // bandpass spray
  patterFreqMinHz: 1700,
  patterFreqMaxHz: 4300,
  // Gravel wheels peak at 0.30 in sound_layers mixLevels; rain must
  // stay under that even before ducking. Asserted in tests.
  gravelWheelPeak: 0.30,
});

// Pure rain-audio target levels for one frame, in the same spirit as
// sound_layers mixLevels. `roof01`: 0 open sky, ~0.5 beside a building,
// 1 under a roof/porch — body muffles, patter takes over. Ducking:
// pass `duck01` from the sound layers (wheel/0.3) when available, else
// it is derived from surface+speed here. Gravel buries patter most,
// exactly like it buries the radio.
export function rainMixLevels({
  rainRate = 0, roof01 = 0, surface = 'asphalt', speed = 0, mode = 'skate',
  playing = true, muted = false, duck01 = null, wetness = 0,
} = {}) {
  const zero = {
    body: 0, hiss: 0, patter: 0, patterRatePerS: 0, dripRatePerS: 0,
    bodyFreqHz: RAIN_AUDIO_SPEC.bodyFreqOpenHz, duck: 0, rain01: 0,
  };
  if (!playing || muted) return zero;
  const rain = clamp01(rainRate);
  const roof = clamp01(roof01);
  const v = Math.abs(Number.isFinite(speed) ? speed : 0);
  const speed01 = clamp01(v / (mode === 'walk' ? 2.1 : 8));
  let duck;
  if (duck01 !== null && duck01 !== undefined && Number.isFinite(duck01)) {
    duck = clamp01(duck01);
  } else if (surface === 'gravel' && mode === 'skate') {
    duck = clamp01(0.25 + speed01 * 0.75) * clamp01(v / 1.5);
  } else {
    duck = speed01 * 0.25;
  }
  const body01 = Math.pow(rain, 0.9);
  const body = RAIN_AUDIO_SPEC.bodyPeak * body01
    * (1 - 0.25 * roof) * (1 - 0.55 * duck);
  const hiss = RAIN_AUDIO_SPEC.hissPeak * Math.pow(rain, 1.5)
    * (1 - 0.75 * roof) * (1 - 0.65 * duck);
  const patter = RAIN_AUDIO_SPEC.patterPeak * Math.pow(rain, 0.9)
    * (0.15 + 0.85 * roof) * (1 - 0.72 * duck);
  // Tick density: sparse drips of sound at light rain, a busy roof in a
  // storm. Capped so scheduled bursts stay cheap on phone.
  const patterRatePerS = rain <= 0.02 ? 0
    : (2 + 26 * Math.pow(rain, 1.3)) * (0.25 + 0.75 * roof);
  // After the rain: wet roof keeps dripping for a while, then stops.
  const dripRatePerS = (rain < 0.12 && clamp01(wetness) > 0.35 && roof > 0.3)
    ? 0.7 * clamp01(wetness) * roof : 0;
  return {
    body, hiss, patter, patterRatePerS, dripRatePerS,
    bodyFreqHz: lerp(RAIN_AUDIO_SPEC.bodyFreqOpenHz,
      RAIN_AUDIO_SPEC.bodyFreqRoofHz, roof) * (1 + 0.5 * rain),
    duck, rain01: rain,
  };
}

// Live WebAudio rain + thunder. Two persistent looped-noise chains
// (body lowpass, hiss bandpass) plus seeded scheduled bursts for roof
// patter, post-rain drips and thunder. Slow independent wander on each
// chain's gain/filter keeps it from sounding like a loop; nothing is
// locked to the wheel/wind/radio clocks.
export function createRainAudio({ ctx, master, buffer, seed = 0x1a2b3c4d } = {}) {
  if (!ctx || !master || !buffer) return null;
  const rng = streamRng(seed, 'weather-teeth-rain-audio');
  const nodes = [];

  const loopNoise = (type, freq, q, rate) => {
    const src = ctx.createBufferSource();
    src.buffer = buffer; src.loop = true; src.playbackRate.value = rate;
    const f = ctx.createBiquadFilter();
    f.type = type; f.frequency.value = freq; f.Q.value = q;
    const g = ctx.createGain(); g.gain.value = 0;
    src.connect(f); f.connect(g); g.connect(master);
    // Seeded start offset into the shared buffer: chains (and seeds)
    // never phase-lock with each other or with sound_layers.
    try { src.start(0, rng.next() * (buffer.duration || 1)); }
    catch (e) { src.start(); }
    nodes.push(src);
    return { filter: f, gain: g, src };
  };
  // Two body sources at incommensurate rates: a single looped source
  // over the 1 s buffer repeats audibly (offline QA measured 0.49
  // autocorrelation at the 1/0.83 s loop period); the pair beats
  // against itself and the loop disappears. Rates also differ from
  // sound_layers' chains. 3 persistent chains total.
  const bodyChains = [
    loopNoise('lowpass', RAIN_AUDIO_SPEC.bodyFreqOpenHz, 0.4, 0.83),
    loopNoise('lowpass', RAIN_AUDIO_SPEC.bodyFreqOpenHz, 0.4, 0.617),
  ];
  bodyChains[0].baseRate = 0.83;
  bodyChains[1].baseRate = 0.617;
  const hissChain = loopNoise('bandpass', RAIN_AUDIO_SPEC.hissFreqHz, 0.5, 1.61);

  let levels = rainMixLevels({ playing: false });
  let patterTimer = 0.2;
  let dripTimer = 1;
  // Wander state: retargeted on independent seeded timers.
  const wander = [
    { timer: 1 + rng.next() * 2, gainMul: 1, freqMul: 1, rateMul: 1 },
    { timer: 2 + rng.next() * 3, gainMul: 1, freqMul: 1, rateMul: 1 },
    { timer: 1.5 + rng.next() * 2, gainMul: 1, freqMul: 1, rateMul: 1 },
  ];

  const burst = (at, dur, peak, type, freq, q, rate) => {
    const src = ctx.createBufferSource();
    src.buffer = buffer;
    src.playbackRate.value = rate || (0.85 + rng.next() * 0.6);
    const f = ctx.createBiquadFilter();
    f.type = type; f.frequency.value = freq; if (q) f.Q.value = q;
    const g = ctx.createGain();
    // Short raised attack: a tick, not a click. Clicks read as robotic.
    g.gain.setValueAtTime(0.0001, at);
    g.gain.exponentialRampToValueAtTime(Math.max(0.0002, peak), at + 0.004);
    g.gain.exponentialRampToValueAtTime(0.0001, at + dur);
    src.connect(f); f.connect(g); g.connect(master);
    src.start(at); src.stop(at + dur + 0.03);
  };

  function thunder({ delayS = 0, distanceM = 1200 } = {}) {
    const th = thunderFor(distanceM);
    const at = ctx.currentTime + Math.max(0, Number(delayS) || 0);
    // Body: looped noise through a lowpass sweeping down as it rolls,
    // with a second swell so it rumbles instead of one clean decay.
    const src = ctx.createBufferSource();
    src.buffer = buffer; src.loop = true;
    src.playbackRate.value = 0.5 + rng.next() * 0.2;
    const f = ctx.createBiquadFilter();
    f.type = 'lowpass'; f.Q.value = 0.6;
    f.frequency.setValueAtTime(th.bodyFreqStartHz, at);
    f.frequency.exponentialRampToValueAtTime(th.bodyFreqEndHz, at + th.durationS);
    const g = ctx.createGain();
    g.gain.setValueAtTime(0.0001, at);
    g.gain.exponentialRampToValueAtTime(th.peak, at + th.attackS);
    g.gain.exponentialRampToValueAtTime(th.peak * 0.55, at + th.durationS * 0.45);
    g.gain.exponentialRampToValueAtTime(th.peak * 0.72, at + th.durationS * 0.62);
    g.gain.exponentialRampToValueAtTime(0.0001, at + th.durationS);
    src.connect(f); f.connect(g); g.connect(master);
    src.start(at); src.stop(at + th.durationS + 0.05);
    // Crack: only a close strike tears; far thunder never has one.
    if (th.crack01 > 0.02) {
      burst(at, 0.14 + rng.next() * 0.1, th.peak * 0.8 * th.crack01,
        'highpass', 1100 + rng.next() * 700, 0.7, 1.2);
    }
    // Sub thump: felt more than heard, close strikes only, kept small
    // so phone speakers don't distort trying to reproduce it.
    if (th.sub01 > 0.05) {
      const osc = ctx.createOscillator();
      osc.type = 'sine';
      osc.frequency.setValueAtTime(52, at);
      osc.frequency.exponentialRampToValueAtTime(34, at + 1.1);
      const og = ctx.createGain();
      og.gain.setValueAtTime(0.0001, at);
      og.gain.exponentialRampToValueAtTime(th.peak * 0.35 * th.sub01, at + 0.09);
      og.gain.exponentialRampToValueAtTime(0.0001, at + 1.4);
      osc.connect(og); og.connect(master);
      osc.start(at); osc.stop(at + 1.5);
    }
    return th;
  }

  function update(dt, input = {}) {
    const step = clamp(dt, 0, 0.1);
    levels = rainMixLevels(input);
    const t = ctx.currentTime;
    const set = (param, value, tau) => {
      try { param.setTargetAtTime(value, t, tau); } catch (e) { /* optional */ }
    };
    for (const w of wander) {
      w.timer -= step;
      if (w.timer <= 0) {
        w.timer = 1.2 + rng.next() * 2.2;
        w.gainMul = 0.8 + rng.next() * 0.4;     // ±20% breathing
        w.freqMul = 0.86 + rng.next() * 0.3;    // filter drift
        w.rateMul = 0.96 + rng.next() * 0.08;   // playback-rate drift
      }
    }
    bodyChains.forEach((chain, i) => {
      set(chain.gain.gain, levels.body * 0.5 * wander[0].gainMul, 0.8);
      set(chain.filter.frequency, levels.bodyFreqHz * wander[0].freqMul, 1.1);
      // Independent rate drift per source breaks any residual loop
      // periodicity in the shared 1 s buffer (QA-measured).
      set(chain.src.playbackRate, chain.baseRate * wander[i === 0 ? 0 : 2].rateMul, 1.4);
    });
    set(hissChain.gain.gain, levels.hiss * wander[1].gainMul, 0.5);
    set(hissChain.filter.frequency,
      RAIN_AUDIO_SPEC.hissFreqHz * wander[1].freqMul, 0.9);

    if (input.playing && !input.muted) {
      // Roof patter: Poisson-ish ticks, jittered pitch/gain/length,
      // occasional double-tick. Rate follows the pure mix levels.
      if (levels.patterRatePerS > 0 && levels.patter > 0.001) {
        patterTimer -= step;
        if (patterTimer <= 0) {
          const meanGap = 1 / levels.patterRatePerS;
          patterTimer = meanGap * (0.25 + rng.next() * 1.6);
          const tick = (delay) => burst(t + delay,
            0.018 + rng.next() * 0.03,
            levels.patter * (0.45 + rng.next() * 0.9),
            'bandpass',
            RAIN_AUDIO_SPEC.patterFreqMinHz
              + rng.next() * (RAIN_AUDIO_SPEC.patterFreqMaxHz
                - RAIN_AUDIO_SPEC.patterFreqMinHz),
            2.2);
          tick(0);
          if (rng.next() < 0.22) tick(0.03 + rng.next() * 0.05);
        }
      }
      // Post-rain drips off a wet roof: sparse, lower, rounder.
      if (levels.dripRatePerS > 0) {
        dripTimer -= step;
        if (dripTimer <= 0) {
          dripTimer = (1 / levels.dripRatePerS) * (0.4 + rng.next() * 1.4);
          burst(t, 0.05 + rng.next() * 0.05,
            RAIN_AUDIO_SPEC.dripPeak * (0.5 + rng.next() * 0.7),
            'bandpass', 900 + rng.next() * 900, 3.5);
        }
      }
    }
    return levels;
  }

  return {
    update, thunder,
    levels: () => ({ ...levels }),
    dispose: () => {
      for (const n of nodes) { try { n.stop(); } catch (e) { /* stopped */ } }
    },
  };
}

// ------------------------------------------------------------- the teeth ---
export function createWeatherTeeth({ seed = 0x1a2b3c4d, quality = 1 } = {}) {
  let q = clamp(Math.round(quality) || 0, 0, 2);
  const maxSplash = TEETH_QUALITY_CAPS[2].splashes;
  const maxDebris = TEETH_QUALITY_CAPS[2].debris;

  // Splash pool: ring buffer, oldest overwritten. Packed typed arrays;
  // renderer reads first `activeCount` after compacting by age in
  // update (swap-remove), same contract as rain_particles.
  const splash = {
    cap: TEETH_QUALITY_CAPS[q].splashes,
    activeCount: 0,
    x: new Float32Array(maxSplash), y: new Float32Array(maxSplash),
    age: new Float32Array(maxSplash), life: new Float32Array(maxSplash),
    maxRadius: new Float32Array(maxSplash),
  };
  // Debris pool: leaves/paper bits advected by gusts.
  const debris = {
    cap: TEETH_QUALITY_CAPS[q].debris,
    activeCount: 0,
    x: new Float32Array(maxDebris), y: new Float32Array(maxDebris),
    h: new Float32Array(maxDebris),       // height above ground, m
    vx: new Float32Array(maxDebris), vy: new Float32Array(maxDebris),
    rot: new Float32Array(maxDebris), rotV: new Float32Array(maxDebris),
    age: new Float32Array(maxDebris), life: new Float32Array(maxDebris),
    kind: new Uint8Array(maxDebris),       // 0 leaf, 1 paper
    flutter: new Float32Array(maxDebris),
  };

  // Independent seeded streams: adding a roll to one system never
  // shifts another system's sequence.
  let splashRng = streamRng(seed, 'weather-teeth-splash');
  let debrisRng = streamRng(seed, 'weather-teeth-debris');
  let flashRng = streamRng(seed, 'weather-teeth-lightning');
  let dayPhaseKey = '';

  let wetness = 0;
  let splashAcc = 0;
  let debrisAcc = 0;
  let flashAge = Infinity;          // seconds since last strike
  let flashCountdown = FLASH_FIRST_DELAY_S;
  let sinceFlash = Infinity;        // hard min-interval guard
  let pendingThunder = null;        // { inS, distanceM }
  let gustAge = Infinity, gustDur = 0, gustCountdown = 5, gustPeak = 0;
  let time = 0;
  const events = [];

  function setQuality(next) {
    q = clamp(Math.round(next) || 0, 0, 2);
    splash.cap = TEETH_QUALITY_CAPS[q].splashes;
    debris.cap = TEETH_QUALITY_CAPS[q].debris;
    if (splash.activeCount > splash.cap) splash.activeCount = splash.cap;
    if (debris.activeCount > debris.cap) debris.activeCount = debris.cap;
    return q;
  }

  let splashSurfaceAt = null; // input.surfaceAt(x, y) -> 'asphalt' | 'gravel' | 'grass'

  function spawnSplash(cx, cy) {
    if (splash.cap <= 0) return;
    let i;
    if (splash.activeCount < splash.cap) i = splash.activeCount++;
    else { // overwrite the oldest (largest age fraction)
      i = 0;
      let worst = -1;
      for (let k = 0; k < splash.activeCount; k++) {
        const f = splash.age[k] / splash.life[k];
        if (f > worst) { worst = f; i = k; }
      }
    }
    const r = splashRng;
    // Biased near the player: rings you can actually see, radius <=14 m.
    // Try 3 points and keep the first on asphalt, else the last: on a road
    // the rings pack onto the road instead of the grass beside it.
    let sx = cx, sy = cy, surf = 'grass';
    for (let k = 0; k < SPLASH_ROAD_TRIES; k++) {
      const dist = 14 * Math.pow(r.next(), 0.65);
      const ang = r.next() * Math.PI * 2;
      sx = cx + Math.cos(ang) * dist;
      sy = cy + Math.sin(ang) * dist;
      surf = splashSurfaceAt ? (splashSurfaceAt(sx, sy) || 'grass') : 'grass';
      if (surf === 'asphalt') break;
    }
    const road = surf === 'asphalt';
    splash.x[i] = sx;
    splash.y[i] = sy;
    splash.age[i] = 0;
    const lr = road ? SPLASH_ROAD_LIFE : SPLASH_GRASS_LIFE;
    splash.life[i] = lr[0] + r.next() * (lr[1] - lr[0]);
    const rr = road ? SPLASH_ROAD_RADIUS : SPLASH_GRASS_RADIUS;
    splash.maxRadius[i] = rr[0] + r.next() * (rr[1] - rr[0]);
  }

  function spawnDebris(cx, cy, windX, windY, gust) {
    if (debris.cap <= 0 || debris.activeCount >= debris.cap) return;
    const i = debris.activeCount++;
    const r = debrisRng;
    // Spawn upwind so bits blow past the player, not away from them.
    const back = 10 + r.next() * 14;
    const side = (r.next() * 2 - 1) * 12;
    debris.x[i] = cx - windX * back - windY * side;
    debris.y[i] = cy - windY * back + windX * side;
    debris.h[i] = 0.2 + r.next() * 1.8;
    const speed = 2.5 + gust * 7 + r.next() * 2;
    debris.vx[i] = windX * speed + (r.next() - 0.5) * 1.2;
    debris.vy[i] = windY * speed + (r.next() - 0.5) * 1.2;
    debris.rot[i] = r.next() * Math.PI * 2;
    debris.rotV[i] = (r.next() - 0.5) * 7;
    debris.age[i] = 0;
    debris.life[i] = 2.2 + r.next() * 2.2;
    debris.kind[i] = r.next() < 0.72 ? 0 : 1;
    debris.flutter[i] = r.next() * Math.PI * 2;
  }

  function update(dt, input = {}) {
    const step = clamp(dt, 0, 0.1); // hitch clamp, same as rain
    time += step;
    events.length = 0;
    const weather = input.weather || {};
    const rainRate = clamp01(weather.rainRate);
    const windBoost = clamp01(weather.windBoost);
    const storm = storminess(weather);
    const cx = Number(input.center && input.center.x) || 0;
    const cy = Number(input.center && input.center.y) || 0;
    let windX = Number(input.windDir && input.windDir.x);
    let windY = Number(input.windDir && input.windDir.y);
    if (!Number.isFinite(windX) || !Number.isFinite(windY)
        || (windX === 0 && windY === 0)) { windX = 0.8; windY = 0.6; }
    const wl = Math.hypot(windX, windY) || 1;
    windX /= wl; windY /= wl;

    // Reseed the lightning stream per day/phase so the same save sees
    // the same storm rhythm; splash/debris streams run continuously.
    const key = `${Math.max(1, Math.round(input.day) || 1)}:${input.phase || weather.phase || ''}`;
    if (key !== dayPhaseKey) {
      dayPhaseKey = key;
      flashRng = streamRng(seed, 'weather-teeth-lightning', key);
      flashCountdown = Math.max(flashCountdown, FLASH_FIRST_DELAY_S);
    }

    wetness = stepWetness(wetness, rainRate, step);
    splashSurfaceAt = typeof input.surfaceAt === 'function' ? input.surfaceAt : null;

    // --- splashes near the player, rate by rainRate ---
    splashAcc += splashRatePerS(rainRate, q) * step;
    while (splashAcc >= 1) { splashAcc -= 1; spawnSplash(cx, cy); }
    splash.dt = step; // frame step, so the splash renderer's fresh window tracks the frame rate
    for (let i = 0; i < splash.activeCount; i++) {
      splash.age[i] += step;
      if (splash.age[i] < splash.life[i]) continue;
      const last = --splash.activeCount;
      if (last !== i) {
        splash.x[i] = splash.x[last]; splash.y[i] = splash.y[last];
        splash.age[i] = splash.age[last]; splash.life[i] = splash.life[last];
        splash.maxRadius[i] = splash.maxRadius[last];
      }
      i -= 1;
    }

    // --- debris gusts, tied to the gather (windBoost) ---
    let gust = 0;
    if (gustAge < gustDur) {
      gustAge += step;
      gust = gustEnvelope(gustAge / gustDur) * gustPeak;
    } else if (windBoost > 0.2 && debris.cap > 0) {
      gustCountdown -= step * (0.35 + windBoost);
      if (gustCountdown <= 0) {
        gustDur = 1.6 + debrisRng.next() * 2.0;
        gustAge = 0;
        gustPeak = clamp01(0.35 + windBoost * 0.75) * (0.7 + debrisRng.next() * 0.3);
        gustCountdown = 6 + debrisRng.next() * 12;
      }
    }
    if (gust > 0.12) {
      debrisAcc += gust * 26 * step;
      while (debrisAcc >= 1) { debrisAcc -= 1; spawnDebris(cx, cy, windX, windY, gust); }
    }
    for (let i = 0; i < debris.activeCount; i++) {
      debris.age[i] += step;
      debris.flutter[i] += step * (5 + gust * 6);
      debris.x[i] += (debris.vx[i] + windX * gust * 3) * step;
      debris.y[i] += (debris.vy[i] + windY * gust * 3) * step;
      debris.h[i] += (Math.sin(debris.flutter[i]) * 0.9 - 0.35) * step;
      if (debris.h[i] < 0.03) debris.h[i] = 0.03;
      if (debris.h[i] > 3.2) debris.h[i] = 3.2;
      debris.rot[i] += debris.rotV[i] * step;
      const dx = debris.x[i] - cx, dy = debris.y[i] - cy;
      if (debris.age[i] < debris.life[i] && dx * dx + dy * dy < 42 * 42) continue;
      const last = --debris.activeCount;
      if (last !== i) {
        for (const k of ['x', 'y', 'h', 'vx', 'vy', 'rot', 'rotV', 'age', 'life', 'flutter']) {
          debris[k][i] = debris[k][last];
        }
        debris.kind[i] = debris.kind[last];
      }
      i -= 1;
    }

    // --- lightning: storm only, rare, single pulse, never strobes ---
    flashAge += step;
    sinceFlash += step;
    if (storm >= STORMINESS_FLASH_MIN) {
      flashCountdown -= step;
      if (flashCountdown <= 0 && sinceFlash >= FLASH_MIN_INTERVAL_S) {
        const distanceM = 350 + Math.pow(flashRng.next(), 1.4) * 3000;
        const th = thunderFor(distanceM);
        flashAge = 0;
        sinceFlash = 0;
        flashCountdown = lightningIntervalS(flashRng.next(), storm);
        pendingThunder = { inS: th.delayS, distanceM };
        events.push({
          type: 'flash', distanceM, thunderDelayS: th.delayS,
          peak: FLASH_PEAK, atS: time,
        });
      } else if (flashCountdown <= 0) {
        flashCountdown = FLASH_MIN_INTERVAL_S - sinceFlash; // wait out floor
      }
    }
    if (pendingThunder) {
      pendingThunder.inS -= step;
      if (pendingThunder.inS <= 0) {
        events.push({ type: 'thunder', distanceM: pendingThunder.distanceM, atS: time });
        pendingThunder = null;
      }
    }
    const flash = flashEnvelope(flashAge);

    return {
      time, wetness, storminess: storm, gust, flash,
      grade: wetGrade(wetness, flash),
      splashes: splash, debris,
      rainMix: rainMixLevels({
        rainRate, roof01: input.roof01, surface: input.surface,
        speed: input.speed, mode: input.mode, playing: input.playing,
        muted: input.muted, duck01: input.duck01, wetness,
      }),
      events,
      quality: q,
    };
  }

  return {
    update, setQuality,
    state: () => ({ wetness, quality: q, splashCount: splash.activeCount,
      debrisCount: debris.activeCount, flash: flashEnvelope(flashAge) }),
    // Test/QA probe: force the next flash soon (still storm-gated and
    // still bound by the min-interval floor). Not used by gameplay.
    _armFlash: (inS = 0) => { flashCountdown = Math.min(flashCountdown, Math.max(0, inS)); },
    // QA probe only (screenshots): set the wetness the way a long storm would.
    _setWetness: (w) => { wetness = clamp01(w); return wetness; },
    _splashRngState: () => splashRng.state(),
  };
}
