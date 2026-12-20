// Layered procedural soundscape: wheels, deck creak, wind, bag radio.
//
// Direction (2026-12-16 brainstorm): wheels first, a little wind after,
// seconds later the crisp radio static from the bag. No layer is locked to
// another — each rises, falls and ducks on its own clock, and whichever is
// loudest takes the spotlight while the others muffle under it.
//
//   wheels   by surface: asphalt smooth hum, gravel the loudest crunch
//            (it gives you away), grass soft and low.
//   creak    the deck under your feet; louder in the gravel crunch, drops
//            right away back on asphalt.
//   wind     part of the world, not the surface: a constant base that
//            strengthens with speed and settles slowly as you slow.
//   radio    close and dry, in the bag next to you. Randomized static pops,
//            no voice yet. Louder on foot (no board noise), still present
//            riding, ducked under gravel and fast wind, back up front
//            when you slow down.
//
// Everything is synthesized WebAudio (looped noise through filters, one
// creak oscillator, short scheduled bursts) — no audio assets. The layers
// connect to the game's existing master gain, so the M mute owns them too;
// update() also takes `muted` and zeroes its targets when set. Pure mix
// math (mixLevels) and the surface sampler are exported for tests.

import { streamRng } from './prng.js';

export const SURFACES = ['asphalt', 'gravel', 'grass'];

// Recorded CC0 foley keys owned by game_audio.js. Surface mix math below
// stays for tests; playback uses these clips, never a synth beep.
export const FOLEY_SURFACE_CLIPS = Object.freeze({
  asphalt: 'foley/skate_roll_asphalt.mp3',
  gravel: 'foley/gravel_footsteps.mp3',
  grass: 'footsteps.mp3',
});
export const FOLEY_LOOP_CLIPS = Object.freeze({
  skate: 'foley/skate_roll_asphalt.mp3',
  night: 'foley/alabama_night_ambience.mp3',
  radio: 'foley/radio_static_crackle.mp3',
});

const clamp01 = v => Math.min(1, Math.max(0, Number.isFinite(v) ? v : 0));
const clamp = (v, a, b) => Math.min(b, Math.max(a, Number.isFinite(v) ? v : a));

// Surface from distance to the nearest road centreline: inside the painted
// half-width is asphalt, the shoulder band past it is gravel, beyond that
// grass. A sidewalk counts as hard surface out to its outer edge.
export function classifySurface(distance, halfWidth, shoulderWidth = 0.55, sidewalk = false) {
  const d = Number.isFinite(distance) ? distance : Infinity;
  const hw = Number.isFinite(halfWidth) && halfWidth > 0 ? halfWidth : 3;
  if (d <= hw) return 'asphalt';
  const shoulder = sidewalk ? 1.5 : clamp(shoulderWidth, 0.2, 2);
  if (d <= hw + shoulder) return sidewalk ? 'asphalt' : 'gravel';
  return 'grass';
}

// Nearest-centreline sampler over the painted-road specs game.js already
// builds ({ pts, width, sidewalk, shoulderWidth }). Segments are bucketed
// into a coarse grid once per specs array; sample() only tests the handful
// of segments near the player, so it can run every frame.
export function createSurfaceSampler({ cell = 32 } = {}) {
  let specsRef = null;
  let buckets = new Map();
  let segCount = 0;
  const key = (i, j) => i * 73856093 + j * 19349663;

  function setRoads(specs) {
    if (!Array.isArray(specs) || specs === specsRef) return segCount;
    specsRef = specs;
    buckets = new Map();
    segCount = 0;
    for (const spec of specs) {
      if (!spec || !Array.isArray(spec.pts) || spec.pts.length < 2) continue;
      const hw = (Number(spec.width) || 6) / 2;
      const pad = hw + 2.5;
      for (let i = 0; i < spec.pts.length - 1; i++) {
        const a = spec.pts[i], b = spec.pts[i + 1];
        if (!a || !b) continue;
        const seg = {
          ax: a[0], ay: a[1], bx: b[0], by: b[1], hw,
          shoulder: spec.shoulderWidth, sidewalk: !!spec.sidewalk,
        };
        const i0 = Math.floor((Math.min(seg.ax, seg.bx) - pad) / cell);
        const i1 = Math.floor((Math.max(seg.ax, seg.bx) + pad) / cell);
        const j0 = Math.floor((Math.min(seg.ay, seg.by) - pad) / cell);
        const j1 = Math.floor((Math.max(seg.ay, seg.by) + pad) / cell);
        for (let ci = i0; ci <= i1; ci++) {
          for (let cj = j0; cj <= j1; cj++) {
            const k = key(ci, cj);
            let arr = buckets.get(k);
            if (!arr) { arr = []; buckets.set(k, arr); }
            arr.push(seg);
          }
        }
        segCount++;
      }
    }
    return segCount;
  }

  function sample(x, y) {
    if (!Number.isFinite(x) || !Number.isFinite(y) || segCount === 0) {
      return { surface: 'grass', distance: Infinity, halfWidth: 0 };
    }
    const arr = buckets.get(key(Math.floor(x / cell), Math.floor(y / cell)));
    let best = null;
    let bestEdge = Infinity; // distance past the asphalt edge; <0 on asphalt
    if (arr) {
      for (const s of arr) {
        const dx = s.bx - s.ax, dy = s.by - s.ay;
        const len2 = dx * dx + dy * dy || 1e-9;
        const t = clamp(((x - s.ax) * dx + (y - s.ay) * dy) / len2, 0, 1);
        const px = s.ax + dx * t, py = s.ay + dy * t;
        const d = Math.hypot(x - px, y - py);
        const edge = d - s.hw;
        if (edge < bestEdge) { bestEdge = edge; best = { d, s }; }
      }
    }
    if (!best) return { surface: 'grass', distance: Infinity, halfWidth: 0 };
    return {
      surface: classifySurface(best.d, best.s.hw, best.s.shoulder, best.s.sidewalk),
      distance: best.d,
      halfWidth: best.s.hw,
    };
  }

  return { setRoads, sample, get segCount() { return segCount; } };
}

// Intro staging: wheels from the first push, wind fades in after ~1.2 s,
// the radio a few seconds later. Each fade is its own smooth ramp.
const introFade = (elapsed, start, span) => {
  const t = clamp01((elapsed - start) / span);
  return t * t * (3 - 2 * t);
};

const MODE_MAX_V = { walk: 2.1, skate: 8, bike: 11, car: 22, pickup: 21, suv: 20 };
const RADIO_BASE = { walk: 0.055, skate: 0.038, bike: 0.034, car: 0.028, pickup: 0.028, suv: 0.028 };

// Pure target levels for one frame. Gains are linear, pre-master; the
// caller smooths each layer with its own time constant so nothing moves
// in lockstep. `elapsed` is seconds since the run started (intro staging),
// `weatherWind` is the weather system's windBoost 0..1.
export function mixLevels({
  speed = 0, surface = 'asphalt', mode = 'skate', grounded = true,
  playing = true, muted = false, elapsed = 99, weatherWind = 0,
  indoor = false,
} = {}) {
  const zero = {
    wheel: 0, creak: 0, wind: 0, radio: 0, duck: 0, speed01: 0,
    wheelFreq: 900, windFreq: 320, radioFreq: 3200, surface,
  };
  if (!playing || muted) return zero;
  const v = Math.abs(Number.isFinite(speed) ? speed : 0);
  const maxV = MODE_MAX_V[mode] || 8;
  const speed01 = clamp01(v / maxV);
  const surf = SURFACES.includes(surface) ? surface : 'asphalt';

  // Wheels: skateboard only (bike tyre / engine keep their own chains in
  // game.js). Gravel is deliberately the loudest thing in the mix.
  let wheel = 0;
  let wheelFreq = 900;
  if (mode === 'skate' && grounded && v > 0.2) {
    const roll = Math.pow(clamp01((v - 0.2) / 7.8), 0.8);
    if (surf === 'gravel') { wheel = 0.3 * roll; wheelFreq = 2400 + 900 * speed01; }
    else if (surf === 'grass') { wheel = 0.07 * roll; wheelFreq = 340 + 220 * speed01; }
    else { wheel = 0.16 * roll; wheelFreq = 850 + 1400 * speed01; }
  }

  // Deck creak: present on asphalt, up in the gravel, soft on grass.
  let creak = 0;
  if (mode === 'skate' && grounded && v > 0.4) {
    const base = surf === 'gravel' ? 0.05 : surf === 'grass' ? 0.02 : 0.012;
    creak = base * (0.4 + 0.6 * speed01);
  }

  // Wind: constant world base + speed, plus whatever the weather adds.
  // Cars move fast enough that wind takes over the top end.
  const indoorMul = indoor ? 0.38 : 1;
  const wind = (0.035 + 0.16 * Math.pow(speed01, 1.5)
    + 0.07 * clamp01(weatherWind)) * introFade(elapsed, 1.2, 2.2) * indoorMul;
  const windFreq = 300 + 750 * speed01 + 250 * clamp01(weatherWind);

  // Radio: close static, louder on foot. Ducked independently by the wheel
  // layer (gravel most of all), by speed, and a little by the wind itself;
  // it comes back up front on its own as those fall away.
  const duck = clamp01((wheel / 0.3) * 0.78 + speed01 * 0.22
    + clamp01(weatherWind) * 0.15);
  // Radio static is event-only now (2026-12-20): no constant bag-radio
  // layer. Brief bursts live in game_audio.playRadioStatic().
  const radio = 0;

  return {
    wheel, creak, wind, radio, duck, speed01,
    wheelFreq, windFreq, radioFreq: 3200, surface: surf,
  };
}

// The live WebAudio graph. Built once on the Play tap alongside the game's
// existing chains and routed through the same master gain, so M mutes
// everything together. Every node is persistent; per-frame work is gain /
// frequency targets plus two randomized burst schedulers (gravel pebbles,
// radio pops) on independent timers.
export function createSoundLayers({ ctx, master, buffer, seed = 0x1a2b3c4d } = {}) {
  if (!ctx || !master || !buffer) return null;
  const rng = streamRng(seed, 'sound-layers');
  const nodes = [];

  const loopNoise = (type, freq, q, rate = 1) => {
    const src = ctx.createBufferSource();
    src.buffer = buffer; src.loop = true; src.playbackRate.value = rate;
    const f = ctx.createBiquadFilter();
    f.type = type; f.frequency.value = freq; f.Q.value = q;
    const g = ctx.createGain(); g.gain.value = 0;
    src.connect(f); f.connect(g); g.connect(master); src.start();
    nodes.push(src);
    return { filter: f, gain: g };
  };

  const wheelChain = loopNoise('bandpass', 900, 0.8, 1);
  const crunchChain = loopNoise('highpass', 1900, 0.7, 1.37); // gravel body
  const windChain = loopNoise('lowpass', 320, 0.5, 0.71);
  const radioChain = loopNoise('bandpass', 3200, 0.45, 1.93); // crisp, close

  // Deck creak: a low saw through a tight bandpass reads as wood flexing;
  // its pitch wanders slowly so it never sounds like a held note.
  const creakOsc = ctx.createOscillator();
  creakOsc.type = 'sawtooth'; creakOsc.frequency.value = 96;
  const creakFilter = ctx.createBiquadFilter();
  creakFilter.type = 'bandpass'; creakFilter.frequency.value = 420; creakFilter.Q.value = 6;
  const creakGain = ctx.createGain(); creakGain.gain.value = 0;
  creakOsc.connect(creakFilter); creakFilter.connect(creakGain);
  creakGain.connect(master); creakOsc.start();
  nodes.push(creakOsc);

  let elapsed = 0;
  let levels = mixLevels({ playing: false });
  let surface = 'asphalt';
  let popTimer = 1.5 + rng.next() * 2;
  let pebbleTimer = 0.1;
  let creakDriftTimer = 0;
  let creakHz = 96;

  const burst = (dur, peak, type, freq, q) => {
    const at = ctx.currentTime;
    const src = ctx.createBufferSource();
    src.buffer = buffer;
    src.playbackRate.value = 0.9 + rng.next() * 0.5;
    const f = ctx.createBiquadFilter();
    f.type = type; f.frequency.value = freq; if (q) f.Q.value = q;
    const g = ctx.createGain();
    g.gain.setValueAtTime(peak, at);
    g.gain.exponentialRampToValueAtTime(0.0001, at + dur);
    src.connect(f); f.connect(g); g.connect(master);
    src.start(at); src.stop(at + dur + 0.02);
  };

  function update(dt, input = {}) {
    const step = clamp(dt, 0, 0.1);
    if (input.playing && !input.muted) elapsed += step;
    surface = SURFACES.includes(input.surface) ? input.surface : surface;
    levels = mixLevels({ ...input, surface, elapsed });
    const t = ctx.currentTime;
    // Independent time constants: wheels react fast, the creak drops right
    // away off gravel, wind settles slowly, the radio breathes between.
    const set = (param, value, tau) => {
      try { param.setTargetAtTime(value, t, tau); } catch (e) { /* audio is optional */ }
    };
    const gravel = surface === 'gravel';
    set(wheelChain.gain.gain, gravel ? levels.wheel * 0.45 : levels.wheel, 0.07);
    set(wheelChain.filter.frequency, levels.wheelFreq, 0.09);
    set(crunchChain.gain.gain, gravel ? levels.wheel * 0.75 : 0, 0.05);
    set(creakGain.gain, levels.creak, levels.creak > 0.02 ? 0.12 : 0.045);
    set(windChain.gain.gain, levels.wind, 1.1);
    set(windChain.filter.frequency, levels.windFreq, 0.8);
    set(radioChain.gain.gain, levels.radio, 0.35);
    set(radioChain.filter.frequency, levels.radioFreq + Math.sin(elapsed * 0.37) * 260, 0.6);

    creakDriftTimer -= step;
    if (creakDriftTimer <= 0) {
      creakDriftTimer = 0.5 + rng.next() * 0.9;
      creakHz = 78 + rng.next() * 52 + levels.speed01 * 26;
    }
    set(creakOsc.frequency, creakHz, 0.18);
    set(creakFilter.frequency, creakHz * 4.4, 0.18);

    if (input.playing && !input.muted) {
      // Radio pops: randomized, sometimes a double crackle. Their level
      // follows the ducked radio layer, so gravel buries them too.
      popTimer -= step;
      if (popTimer <= 0 && levels.radio > 0.002) {
        burst(0.03 + rng.next() * 0.05, levels.radio * (1.4 + rng.next()),
          'bandpass', 2600 + rng.next() * 1800, 1.4);
        if (rng.next() < 0.35) {
          popTimer = 0.07 + rng.next() * 0.12; // second crackle right after
        } else {
          popTimer = 0.4 + Math.pow(rng.next(), 1.6) * 3.2;
        }
      } else if (popTimer <= 0) {
        popTimer = 0.5;
      }
      // Gravel pebbles: short bright crunches at a speed-scaled rate.
      if (gravel && levels.wheel > 0.02) {
        pebbleTimer -= step * (0.35 + levels.speed01 * 0.9);
        if (pebbleTimer <= 0) {
          pebbleTimer = 0.06 + rng.next() * 0.16;
          burst(0.025 + rng.next() * 0.04, levels.wheel * (0.35 + rng.next() * 0.5),
            'highpass', 2200 + rng.next() * 1600);
        }
      }
    }
    return levels;
  }

  return {
    update,
    levels: () => ({ ...levels, surface, elapsed }),
    resetIntro: () => { elapsed = 0; popTimer = 1.5 + rng.next() * 2; },
    dispose: () => { for (const n of nodes) { try { n.stop(); } catch (e) { /* already stopped */ } } },
  };
}
