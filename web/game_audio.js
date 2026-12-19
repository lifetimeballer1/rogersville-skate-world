// Game audio engine for Rogersville Skate World.
//
// Recorded foley only: eight approved MP3s in web/audio/. Audio is always
// optional: every public call swallows failures so a missing, blocked or
// interrupted AudioContext never stops the run. If a clip has not decoded
// yet, the cue is skipped — never replaced with a synth beep.
//
// Built for phones first (iPhone 14+ / iOS Safari):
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

export const FOLEY_FILES = Object.freeze([
  'skateboard_roll.mp3',
  'footsteps.mp3',
  'door_creak.mp3',
  'loot_rummage.mp3',
  'house_place.mp3',
  'hollow_growl.mp3',
  'heartbeat.mp3',
  'night_ambience.mp3',
]);

// Four gravel steps inside footsteps.mp3, taken from the source silences.
export const FOOTSTEP_SLICES = Object.freeze([
  Object.freeze({ offset: 0.00, duration: 0.28 }),
  Object.freeze({ offset: 0.74, duration: 0.28 }),
  Object.freeze({ offset: 1.46, duration: 0.32 }),
  Object.freeze({ offset: 2.12, duration: 0.32 }),
]);

const clamp01 = (v) => Math.min(1, Math.max(0, Number.isFinite(v) ? v : 0));
const clamp = (v, a, b) => Math.min(b, Math.max(a, Number.isFinite(v) ? v : a));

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

// Recorded night bed, shaped by time of day and indoor shelter.
export function ambienceMix({
  phase = 'day', indoor = false, dread = 0, playing = true, muted = false,
  weatherWind = 0, rain = 0,
} = {}) {
  const zero = { night: 0, day: 0, indoorTone: 0, phase };
  if (!playing || muted) return zero;
  const d = clamp01(dread);
  const wind = clamp01(weatherWind);
  const wet = clamp01(rain);
  const room = indoor ? 0.42 : 1;
  let night = 0.10;
  if (phase === 'dawn') night = 0.16;
  else if (phase === 'day') night = 0.12;
  else if (phase === 'dusk') night = 0.28 + 0.06 * d;
  else night = 0.40 + 0.10 * d;
  night *= room * (1 - 0.25 * wet);
  const day = (phase === 'day' || phase === 'dawn' ? 0.08 + 0.04 * wind : 0.04) * room;
  return { night, day, indoorTone: indoor ? 0.04 : 0, phase };
}

export function footstepSpec({
  surface = 'asphalt', indoor = false, speed = 1.2, slot = 0,
} = {}) {
  const slice = FOOTSTEP_SLICES[Math.abs(slot | 0) % FOOTSTEP_SLICES.length];
  const v = clamp01(Math.abs(speed) / 2.1);
  let gain = 0.55 + 0.25 * v;
  let rate = 1;
  if (indoor) { gain *= 0.85; rate = 1.04; }
  else if (surface === 'gravel') { gain *= 1.08; rate = 0.98; }
  else if (surface === 'grass') { gain *= 0.62; rate = 0.94; }
  else { gain *= 0.9; rate = 1.02; }
  return { ...slice, gain, rate, surface, indoor };
}

export function heartbeatMix({ health01 = 1, playing = true, muted = false } = {}) {
  if (!playing || muted) return { gain: 0, rateHz: 0 };
  const h = clamp01(health01);
  if (h >= 0.38) return { gain: 0, rateHz: 0 };
  const hurt = clamp01((0.38 - h) / 0.38);
  return { gain: 0.22 + 0.28 * hurt, rateHz: 0.95 + 0.55 * hurt };
}

export function hollowMix({ dist = Infinity, count = 0, playing = true, muted = false, t = 0 } = {}) {
  if (!playing || muted) return { breath: 0, presence: 0, aggro: false };
  const breath = hollowBreath({ dist, t, exertion: count > 2 ? 0.7 : 0.35 });
  const near = Number.isFinite(dist) ? 1 - clamp01((dist - 1.5) / 18) : 0;
  return {
    breath: breath.audioGain * 0.18,
    presence: near * (0.06 + 0.05 * clamp01(count / 6)),
    aggro: Number.isFinite(dist) && dist < 9 && count > 0,
  };
}

export function grindMix({ grinding = false, speed = 0, playing = true, muted = false } = {}) {
  if (!playing || muted || !grinding) return { gain: 0, rate: 1.08 };
  const v = clamp01(Math.abs(speed) / 8);
  return { gain: 0.28 + 0.22 * v, rate: 1.04 + 0.04 * v };
}

export function skateRollMix({
  rolling = false, speed = 0, playing = true, muted = false, indoor = false,
} = {}) {
  if (!playing || muted || !rolling) return { gain: 0, rate: 1 };
  const v = clamp01(Math.abs(speed) / 8);
  return {
    gain: (0.16 + 0.42 * Math.pow(v, 0.85)) * (indoor ? 0.55 : 1),
    rate: 0.92 + 0.16 * v,
  };
}

export function searchMix({ searching = false, playing = true, muted = false } = {}) {
  if (!playing || muted || !searching) return { gain: 0 };
  return { gain: 0.28 };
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

export function foleyUrl(file, base) {
  if (base) return String(base).replace(/\/?$/, '/') + file;
  try { return new URL('./audio/' + file, import.meta.url).href; }
  catch (e) { return './audio/' + file; }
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

function decodeBuffer(ctx, arrayBuffer) {
  return new Promise((resolve, reject) => {
    try {
      const copy = arrayBuffer.slice ? arrayBuffer.slice(0) : arrayBuffer;
      const ret = ctx.decodeAudioData(copy, resolve, reject);
      if (ret && typeof ret.then === 'function') ret.then(resolve, reject);
    } catch (e) { reject(e); }
  });
}

export function createGameAudio(opts = {}) {
  const prefs0 = loadAudioPrefs(opts.storage);
  let muted = prefs0.muted;
  let volume = prefs0.volume;
  let ctx = opts.ctx || null;
  let ready = false;
  let voices = 0;
  let buses = null;
  let unlocked = false;
  const rng = streamRng(opts.seed || 0x51a7e, 'game-audio');
  const buffers = Object.create(null);
  const loadState = { started: false, loaded: 0, failed: 0, ready: false };
  const loops = {};
  let lastPhase = '';
  let lastHollowAggro = false;
  let hollowT = 0;
  let loadPromise = null;

  const graphState = () => ({
    ready, muted, volume, voices, unlocked,
    ctxState: ctx ? ctx.state : 'none',
    phase: lastPhase,
    foleyLoaded: loadState.loaded,
    foleyFailed: loadState.failed,
    foleyReady: loadState.ready,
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
      buses = { master, sfx, ambience, ui, comp, limiter };
      ready = true;
      loadFoley();
      return true;
    } catch (e) {
      ready = false;
      buses = null;
      return false;
    }
  }

  function makeLoop(bus, file) {
    const g = ctx.createGain();
    g.gain.value = 0;
    g.connect(bus);
    return { file, gain: g, src: null, bus };
  }

  function startLoop(loop, rate = 1) {
    const buf = buffers[loop.file];
    if (!buf || loop.src) return;
    try {
      const src = ctx.createBufferSource();
      src.buffer = buf;
      src.loop = true;
      src.playbackRate.value = rate;
      src.connect(loop.gain);
      src.start();
      loop.src = src;
    } catch (e) { loop.src = null; }
  }

  function ensureLoops() {
    if (!ready || loops.night) return;
    loops.night = makeLoop(buses.ambience, 'night_ambience.mp3');
    loops.day = makeLoop(buses.ambience, 'night_ambience.mp3');
    loops.skate = makeLoop(buses.sfx, 'skateboard_roll.mp3');
    loops.grind = makeLoop(buses.sfx, 'skateboard_roll.mp3');
    loops.search = makeLoop(buses.sfx, 'loot_rummage.mp3');
    loops.heart = makeLoop(buses.sfx, 'heartbeat.mp3');
    loops.hollow = makeLoop(buses.sfx, 'hollow_growl.mp3');
  }

  function armLoops() {
    ensureLoops();
    startLoop(loops.night, 0.97);
    startLoop(loops.day, 1.03);
    startLoop(loops.skate, 1);
    startLoop(loops.grind, 1.06);
    startLoop(loops.search, 1);
    startLoop(loops.heart, 1);
    startLoop(loops.hollow, 0.92);
  }

  async function loadOne(file) {
    if (opts.buffers && opts.buffers[file]) {
      buffers[file] = opts.buffers[file];
      loadState.loaded += 1;
      return;
    }
    const fetchFn = opts.fetch || (typeof fetch === 'function' ? fetch : null);
    if (!fetchFn || !ctx) {
      loadState.failed += 1;
      return;
    }
    try {
      const res = await fetchFn(foleyUrl(file, opts.assetBase));
      if (!res || !res.ok) throw new Error('fetch failed');
      const raw = await res.arrayBuffer();
      const decoded = opts.decode
        ? await opts.decode(ctx, raw)
        : await decodeBuffer(ctx, raw);
      if (!decoded) throw new Error('decode failed');
      buffers[file] = decoded;
      loadState.loaded += 1;
    } catch (e) {
      loadState.failed += 1;
    }
  }

  function loadFoley() {
    if (loadPromise) return loadPromise;
    loadState.started = true;
    loadPromise = Promise.all(FOLEY_FILES.map(loadOne)).then(() => {
      loadState.ready = loadState.loaded > 0;
      try { armLoops(); } catch (e) { /* optional */ }
      return loadState;
    }).catch(() => loadState);
    return loadPromise;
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

  function varyRate(base = 1) {
    return clamp(base * (0.92 + rng.next() * 0.16), 0.84, 1.16);
  }

  function playBuffer(file, {
    bus, gain = 0.7, rate = 1, offset = 0, duration = 0, loop = false,
  } = {}) {
    const buf = buffers[file];
    if (!buf || !ctx || !buses) return false;
    try {
      const src = ctx.createBufferSource();
      src.buffer = buf;
      src.loop = !!loop;
      src.playbackRate.value = varyRate(rate);
      const g = ctx.createGain();
      const at = ctx.currentTime;
      const dur = duration > 0 ? duration : Math.max(0.05, (buf.duration || 0.4) - offset);
      g.gain.setValueAtTime(0.0001, at);
      g.gain.exponentialRampToValueAtTime(Math.max(0.0002, gain), at + 0.012);
      g.gain.exponentialRampToValueAtTime(0.0001, at + dur);
      src.connect(g);
      g.connect(bus || buses.sfx);
      const startAt = Math.max(0, offset);
      if (duration > 0) src.start(at, startAt, duration);
      else src.start(at, startAt);
      src.stop(at + dur + 0.04);
      return true;
    } catch (e) {
      return false;
    }
  }

  function play(kind, opt = {}) {
    if (!kind) return false;
    try {
      if (!ensureGraph()) return false;
      resumeContext(ctx);
      if (muted) return false;
      // UI chirps used to be oscillator notes. Stay silent rather than beep.
      if (kind === 'start' || kind === 'pause' || kind === 'end' || kind === 'point'
          || kind === 'dusk' || kind === 'nightfall' || kind === 'dawn'
          || kind === 'build-select') {
        return true;
      }
      if (!takeVoice(kind)) return false;
      const sfx = buses.sfx;
      let played = false;
      if (kind === 'footstep') {
        const spec = footstepSpec(opt);
        played = playBuffer('footsteps.mp3', {
          bus: sfx, gain: spec.gain, rate: spec.rate,
          offset: spec.offset, duration: spec.duration,
        });
      } else if (kind === 'door-open' || kind === 'door-close' || kind === 'build-gate') {
        played = playBuffer('door_creak.mp3', {
          bus: sfx, gain: kind === 'door-close' ? 0.72 : 0.8,
          rate: kind === 'door-close' ? 0.96 : 1.02,
        });
      } else if (kind === 'search' || kind === 'rummage' || kind === 'pickup' || kind === 'empty') {
        played = playBuffer('loot_rummage.mp3', {
          bus: sfx,
          gain: kind === 'pickup' ? 0.7 : kind === 'rummage' ? 0.38 : 0.55,
          rate: kind === 'empty' ? 0.94 : 1,
          offset: kind === 'rummage' ? rng.next() * 1.4 : 0,
          duration: kind === 'rummage' ? 0.28 : kind === 'pickup' ? 0.7 : 0,
        });
      } else if (kind === 'build-place' || kind === 'build-rotate' || kind === 'build-remove'
          || kind === 'build-repair' || kind === 'build-error' || kind === 'hurt'
          || kind === 'bail' || kind === 'land') {
        const scale = opt.scale !== undefined ? clamp01(opt.scale) : 0.6;
        played = playBuffer('house_place.mp3', {
          bus: sfx,
          gain: kind === 'land' ? 0.45 + 0.4 * scale : kind === 'bail' || kind === 'hurt' ? 0.85 : 0.7,
          rate: kind === 'build-rotate' ? 1.08 : kind === 'hurt' || kind === 'bail' ? 0.9 : 1,
        });
      } else if (kind === 'hollow-aggro' || kind === 'kill') {
        played = playBuffer('hollow_growl.mp3', {
          bus: sfx, gain: kind === 'kill' ? 0.55 : 0.72, rate: kind === 'kill' ? 1.06 : 1,
        });
      } else if (kind === 'ollie' || kind === 'launch' || kind === 'grind'
          || kind === 'swing' || kind === 'hit' || kind === 'shot') {
        played = playBuffer('skateboard_roll.mp3', {
          bus: sfx,
          gain: kind === 'shot' ? 0.7 : kind === 'hit' ? 0.62 : 0.5,
          rate: kind === 'ollie' ? 1.08 : kind === 'grind' ? 1.1 : 1,
          offset: rng.next() * 1.6,
          duration: kind === 'grind' ? 0.35 : kind === 'ollie' ? 0.28 : 0.4,
        });
      } else if (kind === 'dread-event') {
        played = playBuffer('night_ambience.mp3', {
          bus: buses.ambience, gain: 0.18, offset: rng.next() * 3, duration: 0.8,
        });
      } else {
        voices = Math.max(0, voices - 1);
        return false;
      }
      releaseVoice(0.9);
      return played;
    } catch (e) {
      return false;
    }
  }

  function playDreadEvent(kind) {
    if (!ready || muted) return;
    play('dread-event', { kind });
  }

  function update(dt, input = {}) {
    if (!ready || !ctx) return graphState();
    try {
      if (loadState.ready) armLoops();
      const playing = !!input.playing && ctx.state === 'running';
      const phase = ambiencePhase(input);
      const indoor = !!input.indoor;
      const mix = ambienceMix({
        phase, indoor, dread: input.dread, playing, muted,
        weatherWind: input.weatherWind, rain: input.rain,
      });
      if (loops.night) setParam(loops.night.gain.gain, mix.night, 0.7);
      if (loops.day) setParam(loops.day.gain.gain, mix.day * 0.55, 0.8);

      const roll = skateRollMix({
        rolling: !!input.rolling, speed: input.speed, playing, muted, indoor,
      });
      if (loops.skate) {
        setParam(loops.skate.gain.gain, roll.gain, 0.08);
        if (loops.skate.src) setParam(loops.skate.src.playbackRate, roll.rate, 0.1);
      }

      const grind = grindMix({
        grinding: !!input.grinding, speed: input.speed, playing, muted,
      });
      if (loops.grind) {
        setParam(loops.grind.gain.gain, grind.gain, 0.05);
        if (loops.grind.src) setParam(loops.grind.src.playbackRate, grind.rate, 0.08);
      }

      const search = searchMix({ searching: !!input.searching, playing, muted });
      if (loops.search) setParam(loops.search.gain.gain, search.gain, 0.08);

      hollowT += clamp(dt, 0, 0.1);
      const hollow = hollowMix({
        dist: input.hollowDist, count: input.hollowCount, playing, muted, t: hollowT,
      });
      if (loops.hollow) setParam(loops.hollow.gain.gain, hollow.presence + hollow.breath, 0.12);

      if (playing && !muted) {
        lastPhase = phase || lastPhase;
        if (hollow.aggro && !lastHollowAggro) play('hollow-aggro');
        lastHollowAggro = hollow.aggro;

        const heart = heartbeatMix({ health01: input.health01, playing, muted });
        if (loops.heart) {
          setParam(loops.heart.gain.gain, heart.gain, 0.12);
          if (loops.heart.src && heart.rateHz > 0) {
            setParam(loops.heart.src.playbackRate, 0.92 + 0.2 * (heart.rateHz - 0.95), 0.2);
          }
        }
        if (input.dreadEvent) playDreadEvent(input.dreadEvent.kind || input.dreadEvent);
      } else {
        lastHollowAggro = false;
        if (loops.heart) setParam(loops.heart.gain.gain, 0, 0.1);
        if (loops.skate) setParam(loops.skate.gain.gain, 0, 0.08);
        if (loops.grind) setParam(loops.grind.gain.gain, 0, 0.05);
        if (loops.search) setParam(loops.search.gain.gain, 0, 0.08);
        if (loops.hollow) setParam(loops.hollow.gain.gain, 0, 0.1);
        if (!playing) {
          if (loops.night) setParam(loops.night.gain.gain, 0, 0.2);
          if (loops.day) setParam(loops.day.gain.gain, 0, 0.2);
        }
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
      loadFoley();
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
    bindLifecycle, graphState, playDreadEvent, loadFoley,
    isMuted: () => muted,
    volume: () => volume,
    prefs: () => ({ muted, volume }),
    foley: () => ({ ...loadState, files: FOLEY_FILES.slice() }),
    get ctx() { return ctx; },
    get buffers() { return buffers; },
    get buses() { return buses; },
    get ready() { return ready; },
    sfxBus: () => (buses ? buses.sfx : null),
    ambienceBus: () => (buses ? buses.ambience : null),
    masterBus: () => (buses ? buses.master : null),
  };
}
