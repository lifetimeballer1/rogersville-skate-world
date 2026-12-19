// Game audio engine for Rogersville Skate World.
//
// Synth-only (no audio files). Audio is always optional: every public call
// swallows failures so a missing, blocked or interrupted AudioContext never
// stops the run. Built for phones first (iPhone 14+ / iOS Safari):
//
//   - Unlock on the first user gesture; resume after background / interruption.
//   - Buses: sfx / ambience / ui -> master -> compressor -> limiter.
//   - Voice cap so one-shots cannot pile up on a phone CPU.
//   - Mute + master volume persist in localStorage (`rsw.audio.v1`).
//
// Pure mix helpers are exported for Node tests. The live graph is created
// only when an AudioContext exists.

import { streamRng } from './prng.js';
import { hollowBreath } from './dread.js';

export const AUDIO_PREF_KEY = 'rsw.audio.v1';
export const MAX_VOICES = 14;
export const MASTER_HEADROOM = 0.82;
export const DEFAULT_VOLUME = 0.86;

const clamp01 = (v) => Math.min(1, Math.max(0, Number.isFinite(v) ? v : 0));
const clamp = (v, a, b) => Math.min(b, Math.max(a, Number.isFinite(v) ? v : a));
const lerp = (a, b, t) => a + (b - a) * t;

function safeStorage(storage) {
  if (storage) return storage;
  try { return typeof localStorage !== 'undefined' ? localStorage : null; }
  catch (e) { return null; }
}

export function loadAudioPrefs(storage) {
  const fallback = { v: 1, muted: false, volume: DEFAULT_VOLUME };
  const store = safeStorage(storage);
  if (!store || typeof store.getItem !== 'function') return { ...fallback };
  try {
    const raw = store.getItem(AUDIO_PREF_KEY);
    if (!raw) return { ...fallback };
    const parsed = JSON.parse(raw);
    if (!parsed || typeof parsed !== 'object') return { ...fallback };
    return {
      v: 1,
      muted: !!parsed.muted,
      volume: Number.isFinite(Number(parsed.volume))
        ? clamp(Number(parsed.volume), 0, 1) : DEFAULT_VOLUME,
    };
  } catch (e) {
    return { ...fallback };
  }
}

export function saveAudioPrefs(prefs, storage) {
  const store = safeStorage(storage);
  const next = {
    v: 1,
    muted: !!(prefs && prefs.muted),
    volume: clamp(prefs && prefs.volume, 0, 1),
  };
  if (!store || typeof store.setItem !== 'function') return next;
  try { store.setItem(AUDIO_PREF_KEY, JSON.stringify(next)); } catch (e) { /* private mode */ }
  return next;
}

// Survival day progress 0..1 -> ambience phase. Free-skate uses the named
// time-of-day preset when provided.
export function ambiencePhase({ progress = 0.25, tod = '', survival = false } = {}) {
  const name = String(tod || '');
  if (!survival && name) {
    if (name === 'Night') return 'night';
    if (name === 'Dusk' || name === 'Golden') return 'dusk';
    if (name === 'Dawn') return 'dawn';
    return 'day';
  }
  const p = clamp01(progress);
  if (p < 0.12) return 'dawn';
  if (p < 0.50) return 'day';
  if (p < 0.80) return 'dusk';
  return 'night';
}

// Time-of-day bed. Gains stay well under wheel/footstep peaks so gameplay
// cues stay readable on a phone speaker.
export function ambienceMix({
  phase = 'day', indoor = false, dread = 0, playing = true, muted = false,
  weatherWind = 0, rain = 0,
} = {}) {
  const zero = {
    dayLife: 0, breeze: 0, duskPulse: 0, nightDrone: 0, cricket: 0,
    indoorTone: 0, phase,
  };
  if (!playing || muted) return zero;
  const d = clamp01(dread);
  const wind = clamp01(weatherWind);
  const wet = clamp01(rain);
  const room = indoor ? 0.42 : 1;
  const duckWeather = 1 - 0.35 * wet;
  let dayLife = 0, breeze = 0, duskPulse = 0, nightDrone = 0, cricket = 0;
  if (phase === 'dawn' || phase === 'day') {
    dayLife = (phase === 'dawn' ? 0.018 : 0.028) * room * duckWeather;
    breeze = (0.022 + 0.018 * wind) * room;
  } else if (phase === 'dusk') {
    breeze = (0.018 + 0.012 * wind) * room;
    duskPulse = 0.026 * room * (0.7 + 0.3 * d);
    cricket = 0.016 * room;
  } else {
    nightDrone = (0.024 + 0.018 * d) * room;
    cricket = 0.022 * room * (1 - 0.4 * wet);
    breeze = 0.012 * room;
  }
  return {
    dayLife, breeze, duskPulse, nightDrone, cricket,
    indoorTone: indoor ? 0.012 : 0,
    phase,
  };
}

export function footstepSpec({
  surface = 'asphalt', indoor = false, speed = 1.2, slot = 0,
} = {}) {
  const v = clamp01(Math.abs(speed) / 2.1);
  const heel = (slot % 2) === 0;
  if (indoor) {
    return {
      dur: 0.048, peak: 0.028 + 0.022 * v,
      type: 'bandpass', freq: heel ? 780 : 920, q: 1.6,
      thumpFrom: heel ? 168 : 154, thumpTo: 78, thumpPeak: 0.018 + 0.012 * v,
    };
  }
  if (surface === 'gravel') {
    return {
      dur: 0.07, peak: 0.034 + 0.028 * v,
      type: 'highpass', freq: 1800, q: 0.8,
      thumpFrom: heel ? 110 : 98, thumpTo: 52, thumpPeak: 0.02 + 0.014 * v,
    };
  }
  if (surface === 'grass') {
    return {
      dur: 0.08, peak: 0.02 + 0.018 * v,
      type: 'lowpass', freq: 420, q: 0.7,
      thumpFrom: heel ? 92 : 84, thumpTo: 46, thumpPeak: 0.016 + 0.01 * v,
    };
  }
  return {
    dur: 0.055, peak: 0.024 + 0.024 * v,
    type: 'bandpass', freq: heel ? 520 : 460, q: 1.2,
    thumpFrom: heel ? 118 : 104, thumpTo: 58, thumpPeak: 0.018 + 0.014 * v,
  };
}

export function heartbeatMix({ health01 = 1, playing = true, muted = false } = {}) {
  if (!playing || muted) return { gain: 0, rateHz: 0 };
  const h = clamp01(health01);
  if (h >= 0.38) return { gain: 0, rateHz: 0 };
  const hurt = clamp01((0.38 - h) / 0.38);
  return { gain: 0.045 + 0.07 * hurt, rateHz: 0.95 + 0.55 * hurt };
}

export function hollowMix({ dist = Infinity, count = 0, playing = true, muted = false, t = 0 } = {}) {
  if (!playing || muted) return { breath: 0, presence: 0, aggro: false };
  const breath = hollowBreath({ dist, t, exertion: count > 2 ? 0.7 : 0.35 });
  const near = Number.isFinite(dist) ? 1 - clamp01((dist - 1.5) / 18) : 0;
  return {
    breath: breath.audioGain * 0.07,
    presence: near * (0.012 + 0.01 * clamp01(count / 6)),
    aggro: Number.isFinite(dist) && dist < 9 && count > 0,
  };
}

export function grindMix({ grinding = false, speed = 0, playing = true, muted = false } = {}) {
  if (!playing || muted || !grinding) return { gain: 0, freq: 2400 };
  const v = clamp01(Math.abs(speed) / 8);
  return { gain: 0.045 + 0.05 * v, freq: 2100 + 900 * v };
}

export function searchMix({ searching = false, playing = true, muted = false } = {}) {
  if (!playing || muted || !searching) return { gain: 0 };
  return { gain: 0.03 };
}

const HERO_KINDS = new Set([
  'ollie', 'land', 'bail', 'hurt', 'hit', 'shot', 'kill', 'hollow-aggro',
  'nightfall', 'dusk', 'door-open', 'door-close',
]);

export function voicePriority(kind) {
  if (HERO_KINDS.has(kind)) return 3;
  if (kind === 'footstep' || kind === 'rummage' || kind === 'cricket') return 1;
  return 2;
}

function makeNoiseBuffer(ctx, seconds = 1) {
  const rate = ctx.sampleRate || 44100;
  const len = Math.max(1, Math.floor(rate * seconds));
  const buffer = ctx.createBuffer(1, len, rate);
  const data = buffer.getChannelData(0);
  const rng = streamRng(0xa11d10, 'game-audio-noise');
  for (let i = 0; i < len; i++) data[i] = rng.next() * 2 - 1;
  return buffer;
}

function resumeContext(ctx) {
  if (!ctx || typeof ctx.resume !== 'function') return;
  const state = ctx.state;
  if (state === 'suspended' || state === 'interrupted') {
    try {
      const p = ctx.resume();
      if (p && typeof p.catch === 'function') p.catch(() => {});
    } catch (e) { /* optional */ }
  }
}

function unlockSilent(ctx) {
  try {
    const buf = ctx.createBuffer(1, 1, ctx.sampleRate || 22050);
    const src = ctx.createBufferSource();
    src.buffer = buf;
    src.connect(ctx.destination);
    src.start(0);
  } catch (e) { /* optional */ }
}

export function createGameAudio(opts = {}) {
  const prefs0 = loadAudioPrefs(opts.storage);
  let muted = prefs0.muted;
  let volume = prefs0.volume;
  let ctx = opts.ctx || null;
  let ready = false;
  let voices = 0;
  let buffer = null;
  let buses = null;
  let unlocked = false;
  const rng = streamRng(opts.seed || 0x51a7e, 'game-audio');
  const loops = {};
  let lastPhase = '';
  let lastHollowAggro = false;
  let heartTimer = 0;
  let cricketTimer = 1.4;
  let rummageTimer = 0.12;
  let hollowT = 0;
  let grindNodes = null;
  let searchGain = null;

  const graphState = () => ({
    ready, muted, volume, voices, unlocked,
    ctxState: ctx ? ctx.state : 'none',
    phase: lastPhase,
  });

  function persist() {
    saveAudioPrefs({ muted, volume }, opts.storage);
  }

  function applyMaster() {
    if (!buses) return;
    const g = muted ? 0 : volume * MASTER_HEADROOM;
    try { buses.master.gain.setTargetAtTime(g, ctx.currentTime, 0.03); }
    catch (e) { try { buses.master.gain.value = g; } catch (e2) { /* optional */ } }
  }

  function ensureGraph() {
    if (ready && ctx) return true;
    try {
      if (!ctx) {
        const Ctor = opts.AudioContext
          || (typeof window !== 'undefined' && (window.AudioContext || window.webkitAudioContext))
          || (typeof globalThis !== 'undefined' && (globalThis.AudioContext || globalThis.webkitAudioContext));
        if (!Ctor) return false;
        try { ctx = new Ctor({ latencyHint: 'interactive' }); }
        catch (e) { ctx = new Ctor(); }
      }
      const master = ctx.createGain();
      master.gain.value = muted ? 0 : volume * MASTER_HEADROOM;
      const sfx = ctx.createGain(); sfx.gain.value = 1;
      const ambience = ctx.createGain(); ambience.gain.value = 1;
      const ui = ctx.createGain(); ui.gain.value = 1;
      const comp = ctx.createDynamicsCompressor();
      comp.threshold.value = -16;
      comp.knee.value = 18;
      comp.ratio.value = 6;
      comp.attack.value = 0.004;
      comp.release.value = 0.18;
      const limiter = ctx.createDynamicsCompressor();
      limiter.threshold.value = -3;
      limiter.knee.value = 0;
      limiter.ratio.value = 20;
      limiter.attack.value = 0.001;
      limiter.release.value = 0.08;
      sfx.connect(master);
      ambience.connect(master);
      ui.connect(master);
      master.connect(comp);
      comp.connect(limiter);
      limiter.connect(ctx.destination);
      buffer = makeNoiseBuffer(ctx, 1);
      buses = { master, sfx, ambience, ui, comp, limiter };
      buildLoops();
      ready = true;
      return true;
    } catch (e) {
      ready = false;
      buses = null;
      return false;
    }
  }

  function loopNoise(bus, type, freq, q, rate = 1) {
    const src = ctx.createBufferSource();
    src.buffer = buffer; src.loop = true; src.playbackRate.value = rate;
    const f = ctx.createBiquadFilter();
    f.type = type; f.frequency.value = freq; f.Q.value = q || 0.7;
    const g = ctx.createGain(); g.gain.value = 0;
    src.connect(f); f.connect(g); g.connect(bus); src.start();
    return { src, filter: f, gain: g };
  }

  function buildLoops() {
    loops.dayLife = loopNoise(buses.ambience, 'bandpass', 2400, 0.6, 1.11);
    loops.breeze = loopNoise(buses.ambience, 'lowpass', 380, 0.5, 0.67);
    loops.duskPulse = loopNoise(buses.ambience, 'bandpass', 640, 1.4, 0.91);
    loops.nightDrone = loopNoise(buses.ambience, 'lowpass', 180, 0.8, 0.53);
    loops.indoor = loopNoise(buses.ambience, 'lowpass', 240, 0.7, 0.79);
    grindNodes = loopNoise(buses.sfx, 'bandpass', 2400, 2.2, 1.27);
    searchGain = loopNoise(buses.sfx, 'bandpass', 1400, 0.9, 1.05);
    // Hollow breath: filtered noise, gain driven per frame.
    loops.hollow = loopNoise(buses.sfx, 'bandpass', 420, 1.1, 0.73);
    loops.hollowPresence = loopNoise(buses.ambience, 'lowpass', 140, 0.6, 0.61);
  }

  function setParam(param, value, tau) {
    if (!param) return;
    try { param.setTargetAtTime(value, ctx.currentTime, tau); }
    catch (e) { try { param.value = value; } catch (e2) { /* optional */ } }
  }

  function takeVoice(kind) {
    const pri = voicePriority(kind);
    if (voices < MAX_VOICES) { voices += 1; return true; }
    if (pri >= 3 && voices < MAX_VOICES + 4) { voices += 1; return true; }
    return false;
  }

  function releaseVoice(afterS) {
    const ms = Math.max(20, (afterS || 0.1) * 1000 + 30);
    setTimeout(() => { voices = Math.max(0, voices - 1); }, ms);
  }

  function burst(bus, at, dur, peak, type, freq, q, rate) {
    const src = ctx.createBufferSource();
    src.buffer = buffer;
    src.playbackRate.value = rate || (0.88 + rng.next() * 0.28);
    const f = ctx.createBiquadFilter();
    f.type = type; f.frequency.value = freq; if (q) f.Q.value = q;
    const g = ctx.createGain();
    g.gain.setValueAtTime(0.0001, at);
    g.gain.exponentialRampToValueAtTime(Math.max(0.0002, peak), at + 0.006);
    g.gain.exponentialRampToValueAtTime(0.0001, at + dur);
    src.connect(f); f.connect(g); g.connect(bus);
    src.start(at); src.stop(at + dur + 0.03);
  }

  function tone(bus, at, dur, peak, type, fromHz, toHz) {
    const osc = ctx.createOscillator();
    const g = ctx.createGain();
    osc.type = type || 'sine';
    osc.frequency.setValueAtTime(Math.max(1, fromHz), at);
    if (toHz && toHz !== fromHz) {
      osc.frequency.exponentialRampToValueAtTime(Math.max(1, toHz), at + dur);
    }
    g.gain.setValueAtTime(0.0001, at);
    g.gain.exponentialRampToValueAtTime(Math.max(0.0002, peak), at + Math.min(0.014, dur * 0.3));
    g.gain.exponentialRampToValueAtTime(0.0001, at + dur);
    osc.connect(g); g.connect(bus);
    osc.start(at); osc.stop(at + dur + 0.03);
  }

  function notes(bus, kind, pairs, saw) {
    const at = ctx.currentTime;
    let nt = at;
    for (const [hz, dur] of pairs) {
      tone(bus, nt, dur, saw ? 0.07 : 0.045, saw ? 'sawtooth' : 'triangle', hz, hz);
      nt += dur * 0.85;
    }
  }

  function play(kind, opt = {}) {
    if (!kind) return false;
    try {
      if (!ensureGraph()) return false;
      resumeContext(ctx);
      if (muted) return false;
      if (!takeVoice(kind)) return false;
      const at = ctx.currentTime;
      const sfx = buses.sfx;
      const ui = buses.ui;
      const scale = opt.scale !== undefined ? clamp01(opt.scale) : 0.5;

      if (kind === 'ollie') {
        burst(sfx, at, 0.055, 0.16, 'highpass', 1800, 0.8);
        burst(sfx, at, 0.07, 0.12, 'bandpass', 1400, 1.1);
        tone(sfx, at, 0.12, 0.14, 'sine', 210, 78);
      } else if (kind === 'launch') {
        burst(sfx, at, 0.1, 0.09, 'bandpass', 900, 1);
        tone(sfx, at, 0.1, 0.1, 'sine', 150, 70);
      } else if (kind === 'land') {
        burst(sfx, at, 0.12, 0.07 + 0.16 * scale, 'lowpass', 480);
        burst(sfx, at, 0.06, 0.05 + 0.08 * scale, 'bandpass', 1600, 1.2);
        tone(sfx, at, 0.13, 0.09 + 0.14 * scale, 'sine', 130, 48);
      } else if (kind === 'grind') {
        burst(sfx, at, 0.16, 0.07, 'bandpass', 2400, 2.2);
        tone(sfx, at, 0.05, 0.03, 'triangle', 1200, 900);
      } else if (kind === 'bail') {
        burst(sfx, at, 0.28, 0.26, 'lowpass', 340);
        burst(sfx, at + 0.04, 0.12, 0.1, 'bandpass', 900, 1);
        tone(sfx, at, 0.28, 0.22, 'sine', 98, 36);
      } else if (kind === 'hurt') {
        burst(sfx, at, 0.14, 0.2, 'lowpass', 380);
        tone(sfx, at, 0.16, 0.18, 'sine', 140, 52);
        tone(sfx, at + 0.03, 0.1, 0.06, 'sawtooth', 90, 50);
      } else if (kind === 'swing') {
        burst(sfx, at, 0.1, 0.08, 'bandpass', 980, 0.9);
        burst(sfx, at, 0.06, 0.04, 'highpass', 2200);
      } else if (kind === 'hit') {
        burst(sfx, at, 0.08, 0.16, 'lowpass', 420);
        tone(sfx, at, 0.1, 0.16, 'sine', 150, 58);
      } else if (kind === 'shot') {
        burst(sfx, at, 0.16, 0.28, 'lowpass', 860);
        burst(sfx, at, 0.05, 0.12, 'highpass', 2400);
        tone(sfx, at, 0.15, 0.22, 'sine', 120, 42);
      } else if (kind === 'kill') {
        notes(sfx, kind, [[392, 0.07], [262, 0.12]], false);
      } else if (kind === 'empty') {
        notes(ui, kind, [[180, 0.04], [140, 0.05]], false);
      } else if (kind === 'footstep') {
        const spec = footstepSpec(opt);
        burst(sfx, at, spec.dur, spec.peak, spec.type, spec.freq, spec.q);
        tone(sfx, at, spec.dur + 0.02, spec.thumpPeak, 'sine', spec.thumpFrom, spec.thumpTo);
      } else if (kind === 'door-open') {
        burst(sfx, at, 0.05, 0.1, 'bandpass', 1600, 1.8);
        tone(sfx, at, 0.08, 0.06, 'triangle', 220, 180);
        burst(sfx, at + 0.05, 0.16, 0.07, 'lowpass', 500);
      } else if (kind === 'door-close') {
        burst(sfx, at, 0.12, 0.09, 'lowpass', 420);
        burst(sfx, at + 0.08, 0.05, 0.11, 'bandpass', 1400, 2);
        tone(sfx, at, 0.1, 0.08, 'sine', 110, 60);
      } else if (kind === 'search') {
        burst(sfx, at, 0.12, 0.08, 'bandpass', 1200, 0.8);
        burst(sfx, at + 0.06, 0.1, 0.05, 'highpass', 1800);
      } else if (kind === 'rummage') {
        burst(sfx, at, 0.07, 0.045, 'bandpass', 1100 + rng.next() * 500, 0.9);
      } else if (kind === 'pickup') {
        burst(sfx, at, 0.06, 0.07, 'bandpass', 1500, 1.2);
        notes(ui, kind, [[660, 0.06], [880, 0.09]], false);
      } else if (kind === 'build-rotate') {
        burst(sfx, at, 0.07, 0.07, 'bandpass', 800, 1.1);
        tone(sfx, at, 0.06, 0.04, 'triangle', 240, 200);
      } else if (kind === 'build-place') {
        burst(sfx, at, 0.08, 0.13, 'bandpass', 700, 1);
        tone(sfx, at, 0.1, 0.12, 'sine', 160, 70);
        notes(ui, kind, [[262, 0.08], [392, 0.1]], false);
      } else if (kind === 'build-remove') {
        burst(sfx, at, 0.1, 0.1, 'lowpass', 600);
        notes(ui, kind, [[330, 0.07], [220, 0.1]], false);
      } else if (kind === 'build-gate') {
        burst(sfx, at, 0.06, 0.11, 'bandpass', 1100, 2);
        notes(ui, kind, [[185, 0.09], [147, 0.12]], false);
      } else if (kind === 'build-select') {
        notes(ui, kind, [[660, 0.045]], false);
      } else if (kind === 'build-repair') {
        notes(ui, kind, [[660, 0.08], [990, 0.12]], false);
      } else if (kind === 'build-error') {
        notes(ui, kind, [[138, 0.11], [104, 0.15]], true);
      } else if (kind === 'hollow-aggro') {
        burst(sfx, at, 0.22, 0.1, 'bandpass', 280, 1.4);
        tone(sfx, at, 0.24, 0.08, 'sawtooth', 70, 42);
      } else if (kind === 'dusk') {
        notes(ui, kind, [[330, 0.12], [247, 0.16]], false);
      } else if (kind === 'nightfall') {
        notes(ui, kind, [[196, 0.14], [147, 0.2]], true);
      } else if (kind === 'dawn') {
        notes(ui, kind, [[392, 0.1], [523, 0.14]], false);
      } else if (kind === 'dread-event') {
        playDreadEvent(opt.event || opt.kind || 'distant-metal');
      } else if (kind === 'point') {
        notes(ui, kind, [[880, 0.09], [1320, 0.07]], false);
      } else if (kind === 'start') {
        notes(ui, kind, [[520, 0.08], [660, 0.09], [880, 0.12]], false);
      } else if (kind === 'pause') {
        notes(ui, kind, [[440, 0.06]], false);
      } else if (kind === 'end') {
        notes(ui, kind, [[660, 0.12], [520, 0.16], [392, 0.24]], false);
      } else {
        voices = Math.max(0, voices - 1);
        return false;
      }
      releaseVoice(0.4);
      return true;
    } catch (e) {
      return false;
    }
  }

  function playDreadEvent(kind) {
    if (!ready || muted) return;
    const at = ctx.currentTime;
    const bus = buses.ambience;
    if (kind === 'distant-metal') {
      tone(bus, at, 0.4, 0.03, 'triangle', 740, 620);
    } else if (kind === 'timber-creak') {
      tone(bus, at, 0.35, 0.028, 'sawtooth', 110, 86);
    } else if (kind === 'lamp-surge') {
      burst(bus, at, 0.18, 0.03, 'bandpass', 1800, 2);
    } else if (kind === 'dog-bark-far') {
      tone(bus, at, 0.09, 0.025, 'sawtooth', 420, 280);
    } else if (kind === 'sign-swing') {
      tone(bus, at, 0.3, 0.022, 'triangle', 180, 140);
    } else if (kind === 'radio-voice-ghost') {
      burst(bus, at, 0.25, 0.02, 'bandpass', 2800, 0.6);
    } else {
      burst(bus, at, 0.16, 0.02, 'lowpass', 400);
    }
  }

  function update(dt, input = {}) {
    if (!ready || !ctx) return graphState();
    try {
      const step = clamp(dt, 0, 0.1);
      const playing = !!input.playing && ctx.state === 'running';
      const phase = ambiencePhase(input);
      const indoor = !!input.indoor;
      const mix = ambienceMix({
        phase, indoor, dread: input.dread, playing, muted,
        weatherWind: input.weatherWind, rain: input.rain,
      });
      setParam(loops.dayLife.gain.gain, mix.dayLife, 0.6);
      setParam(loops.breeze.gain.gain, mix.breeze, 0.8);
      setParam(loops.duskPulse.gain.gain, mix.duskPulse, 0.7);
      setParam(loops.nightDrone.gain.gain, mix.nightDrone, 0.9);
      setParam(loops.indoor.gain.gain, mix.indoorTone, 0.4);

      const grind = grindMix({
        grinding: !!input.grinding, speed: input.speed, playing, muted,
      });
      setParam(grindNodes.gain.gain, grind.gain, 0.05);
      setParam(grindNodes.filter.frequency, grind.freq, 0.08);

      const search = searchMix({ searching: !!input.searching, playing, muted });
      setParam(searchGain.gain.gain, search.gain, 0.08);

      hollowT += step;
      const hollow = hollowMix({
        dist: input.hollowDist, count: input.hollowCount, playing, muted, t: hollowT,
      });
      setParam(loops.hollow.gain.gain, hollow.breath, 0.08);
      setParam(loops.hollowPresence.gain.gain, hollow.presence, 0.2);

      if (playing && !muted) {
        if (phase && lastPhase && phase !== lastPhase) {
          if (phase === 'dusk') play('dusk');
          else if (phase === 'night') play('nightfall');
          else if (phase === 'dawn') play('dawn');
        }
        lastPhase = phase || lastPhase;

        if (hollow.aggro && !lastHollowAggro) play('hollow-aggro');
        lastHollowAggro = hollow.aggro;

        const heart = heartbeatMix({
          health01: input.health01, playing, muted,
        });
        if (heart.gain > 0) {
          heartTimer -= step;
          if (heartTimer <= 0) {
            heartTimer = 1 / heart.rateHz;
            const at = ctx.currentTime;
            tone(buses.sfx, at, 0.09, heart.gain, 'sine', 62, 48);
            tone(buses.sfx, at + 0.14, 0.08, heart.gain * 0.7, 'sine', 58, 44);
          }
        } else {
          heartTimer = 0;
        }

        if (mix.cricket > 0.004) {
          cricketTimer -= step;
          if (cricketTimer <= 0) {
            cricketTimer = (phase === 'night' ? 0.18 : 0.28) + rng.next() * 0.45;
            if (takeVoice('cricket')) {
              const at = ctx.currentTime;
              tone(buses.ambience, at, 0.04, mix.cricket, 'sine',
                3800 + rng.next() * 900, 3600);
              releaseVoice(0.06);
            }
          }
        }

        if (input.searching) {
          rummageTimer -= step;
          if (rummageTimer <= 0) {
            rummageTimer = 0.11 + rng.next() * 0.1;
            play('rummage');
          }
        }

        if (input.dreadEvent) playDreadEvent(input.dreadEvent.kind || input.dreadEvent);
      } else if (!playing) {
        lastHollowAggro = false;
      }
    } catch (e) { /* audio is optional */ }
    return graphState();
  }

  function unlock() {
    try {
      if (!ensureGraph()) return false;
      resumeContext(ctx);
      if (!unlocked) {
        unlockSilent(ctx);
        unlocked = true;
      }
      return ctx.state === 'running' || ctx.state === 'suspended';
    } catch (e) {
      return false;
    }
  }

  function resume() {
    try {
      if (!ctx) return false;
      resumeContext(ctx);
      return true;
    } catch (e) { return false; }
  }

  function setMuted(value) {
    muted = !!value;
    persist();
    applyMaster();
    return muted;
  }

  function toggleMute() {
    return setMuted(!muted);
  }

  function setVolume(value) {
    volume = clamp(Number(value), 0, 1);
    persist();
    applyMaster();
    return volume;
  }

  function bindLifecycle(target) {
    const win = target || (typeof window !== 'undefined' ? window : null);
    const doc = (typeof document !== 'undefined' ? document : null);
    if (!win) return;
    const onGesture = () => { unlock(); };
    const gestureOpts = { capture: true, passive: true };
    for (const ev of ['pointerdown', 'touchstart', 'touchend', 'keydown', 'click']) {
      try { win.addEventListener(ev, onGesture, gestureOpts); } catch (e) { /* optional */ }
    }
    const onVis = () => {
      if (doc && !doc.hidden) resume();
    };
    try { if (doc) doc.addEventListener('visibilitychange', onVis); } catch (e) {}
    try { win.addEventListener('pageshow', () => resume()); } catch (e) {}
    try { win.addEventListener('focus', () => resume()); } catch (e) {}
  }

  return {
    unlock, resume, play, update, setMuted, toggleMute, setVolume,
    bindLifecycle, graphState, playDreadEvent,
    isMuted: () => muted,
    volume: () => volume,
    prefs: () => ({ muted, volume }),
    get ctx() { return ctx; },
    get buffer() { return buffer; },
    get buses() { return buses; },
    get ready() { return ready; },
    sfxBus: () => (buses ? buses.sfx : null),
    ambienceBus: () => (buses ? buses.ambience : null),
    masterBus: () => (buses ? buses.master : null),
  };
}
