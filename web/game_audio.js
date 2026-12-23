// Game audio engine for Rogersville Skate World.
//
// Recorded foley only: MP3s in web/audio/. Audio is always optional: every
// public call swallows failures so a missing, blocked or interrupted
// AudioContext never stops the run. If a clip has not decoded yet, the cue
// is skipped — never replaced with a synth beep.
//
// Built for phones first (iPhone 14+ / iOS Safari):
//   - Unlock on the first user gesture; resume after background / interruption.
//   - Buses: sfx / ambience / ui -> master -> compressor -> limiter.
//   - Voice cap applies to one-shots only. Continuous loops (skate roll,
//     car engine, night ambience, wind, traffic) are never evicted.
//   - Mute + master volume persist in localStorage (`rsw.audio.v1`).
//
// Pure mix helpers are exported for Node tests. The live graph is created
// only when an AudioContext exists.

import { streamRng } from './prng.js';
import { hollowBreath } from './dread.js';
import { BUS_DB, CARD_AMBIENCE_DUCK_DB, CARD_MUSIC_DUCK_DB, PRIORITY_DUCK_DB, dbToGain, gainToDb } from './f14_sound.js';

export const AUDIO_PREF_KEY = 'rsw.audio.v1';
export const MAX_VOICES = 14;
export const MASTER_HEADROOM = 0.82;
export const DEFAULT_VOLUME = 0.86;
export const DEFAULT_MUSIC = 0.75;

export const FOLEY_FILES = Object.freeze([
  'skateboard_roll.mp3',
  'footsteps.mp3',
  'door_creak.mp3',
  'loot_rummage.mp3',
  'house_place.mp3',
  'hollow_growl.mp3',
  'heartbeat.mp3',
  'night_ambience.mp3',
  'car_engine_idle.mp3',
  'car_engine_drive.mp3',
  'car_horn.mp3',
  'car_door.mp3',
  'car_crash.mp3',
  'traffic_pass.mp3',
  'bike_roll.mp3',
  'bike_chain.mp3',
  'wind_loop.mp3',
  'radio_static.mp3',
  'skate_ollie.mp3',
  'skate_land.mp3',
  'skate_bail.mp3',
  'grind_scrape.mp3',
  'melee_swing.mp3',
  'melee_hit.mp3',
  'gun_shot.mp3',
  'ui_tap.mp3',
  // Billy-approved Freesound CC0 pack (2026-12-20).
  'foley/skate_roll_asphalt.mp3',
  'foley/skate_ollie_pop.mp3',
  'foley/gravel_footsteps.mp3',
  'foley/crowbar_impact.mp3',
  'foley/radio_static_crackle.mp3',
  'foley/alabama_night_ambience.mp3',
  'foley/gun_pistol.mp3',
  'foley/gun_shotgun.mp3',
  'foley/gun_rifle.mp3',
  'foley/gun_reload.mp3',
]);

export const APPROVED_FOLEY_FILES = Object.freeze([
  'foley/skate_roll_asphalt.mp3',
  'foley/skate_ollie_pop.mp3',
  'foley/gravel_footsteps.mp3',
  'foley/crowbar_impact.mp3',
  'foley/radio_static_crackle.mp3',
  'foley/alabama_night_ambience.mp3',
  'foley/gun_pistol.mp3',
  'foley/gun_shotgun.mp3',
  'foley/gun_rifle.mp3',
  'foley/gun_reload.mp3',
]);

export const FOLEY_LOOPS = Object.freeze({
  skate: 'foley/skate_roll_asphalt.mp3',
  night: 'foley/alabama_night_ambience.mp3',
});

// Four gravel steps inside footsteps.mp3, taken from the source silences.
export const FOOTSTEP_SLICES = Object.freeze([
  Object.freeze({ offset: 0.00, duration: 0.28 }),
  Object.freeze({ offset: 0.74, duration: 0.28 }),
  Object.freeze({ offset: 1.46, duration: 0.32 }),
  Object.freeze({ offset: 2.12, duration: 0.32 }),
]);

const LOOP_SPECS = Object.freeze([
  Object.freeze({ key: 'night', file: 'foley/alabama_night_ambience.mp3', fallback: 'night_ambience.mp3', bus: 'ambience', rate: 0.97 }),
  Object.freeze({ key: 'day', file: 'foley/alabama_night_ambience.mp3', fallback: 'night_ambience.mp3', bus: 'ambience', rate: 1.03 }),
  Object.freeze({ key: 'skate', file: 'foley/skate_roll_asphalt.mp3', fallback: 'skateboard_roll.mp3', bus: 'sfx', rate: 1 }),
  Object.freeze({ key: 'grind', file: 'grind_scrape.mp3', bus: 'sfx', rate: 1.04 }),
  Object.freeze({ key: 'search', file: 'loot_rummage.mp3', bus: 'sfx', rate: 1 }),
  Object.freeze({ key: 'heart', file: 'heartbeat.mp3', bus: 'sfx', rate: 1 }),
  Object.freeze({ key: 'hollow', file: 'hollow_growl.mp3', bus: 'sfx', rate: 0.92 }),
  Object.freeze({ key: 'carIdle', file: 'car_engine_idle.mp3', bus: 'sfx', rate: 1 }),
  Object.freeze({ key: 'carDrive', file: 'car_engine_drive.mp3', bus: 'sfx', rate: 1 }),
  Object.freeze({ key: 'bike', file: 'bike_roll.mp3', bus: 'sfx', rate: 1 }),
  Object.freeze({ key: 'traffic', file: 'traffic_pass.mp3', bus: 'sfx', rate: 1 }),
  Object.freeze({ key: 'wind', file: 'wind_loop.mp3', bus: 'ambience', rate: 1 }),
  Object.freeze({ key: 'radio', file: 'foley/radio_static_crackle.mp3', fallback: 'radio_static.mp3', bus: 'sfx', rate: 1 }),
]);

export const EMBEDDED_LOOP_FILES = Object.freeze(
  new Set(['wind_loop.mp3', 'skateboard_roll.mp3']));

function base64ToBuffer(b64) {
  const bin = typeof atob === 'function'
    ? atob(b64)
    : Buffer.from(b64, 'base64').toString('binary');
  const bytes = new Uint8Array(bin.length);
  for (let i = 0; i < bin.length; i += 1) bytes[i] = bin.charCodeAt(i);
  return bytes.buffer;
}

const clamp01 = (v) => Math.min(1, Math.max(0, Number.isFinite(v) ? v : 0));
const clamp = (v, a, b) => Math.min(b, Math.max(a, Number.isFinite(v) ? v : a));

function safeStorage(storage) {
  if (storage) return storage;
  try { return typeof localStorage !== 'undefined' ? localStorage : null; }
  catch (e) { return null; }
}

export function loadAudioPrefs(storage) {
  const fallback = { v: 1, muted: false, volume: DEFAULT_VOLUME, music: DEFAULT_MUSIC };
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
      music: Number.isFinite(Number(parsed.music))
        ? clamp(Number(parsed.music), 0, 1) : DEFAULT_MUSIC,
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
    music: prefs && Number.isFinite(Number(prefs.music))
      ? clamp(Number(prefs.music), 0, 1) : DEFAULT_MUSIC,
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
  let night = 0.34;
  if (phase === 'dawn') night = 0.44;
  else if (phase === 'day') night = 0.34;
  else if (phase === 'dusk') night = 0.58 + 0.10 * d;
  else night = 0.72 + 0.14 * d;
  night *= room * (1 - 0.25 * wet);
  const day = (phase === 'day' ? 0.10 + 0.03 * wind : 0) * room; // one bed only: duplicate loop at a second rate beats/swells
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
    gain: (0.30 + 0.52 * Math.pow(v, 0.85)) * (indoor ? 0.55 : 1),
    rate: 0.92 + 0.16 * v,
  };
}

export function searchMix({ searching = false, playing = true, muted = false } = {}) {
  if (!playing || muted || !searching) return { gain: 0 };
  return { gain: 0.28 };
}

export function carEngineMix({
  driving = false, speed = 0, maxV = 22, gas = false, playing = true, muted = false,
} = {}) {
  if (!playing || muted || !driving) return { idle: 0, drive: 0, rate: 1 };
  const s01 = clamp01(Math.abs(speed) / Math.max(1, maxV));
  const idle = (0.22 + 0.06 * (1 - s01)) * (s01 < 0.18 ? 1 : Math.max(0, 1 - (s01 - 0.18) / 0.35));
  const drive = 0.10 + 0.28 * s01 + (gas ? 0.05 : 0);
  return {
    idle: Math.max(0, idle),
    drive: Math.max(0, drive * (0.35 + 0.65 * s01)),
    rate: 0.92 + 0.28 * s01 + (gas ? 0.04 : 0),
  };
}

export function bikeRollMix({
  riding = false, speed = 0, playing = true, muted = false,
} = {}) {
  if (!playing || muted || !riding) return { gain: 0, rate: 1 };
  const v = clamp01(Math.abs(speed) / 11);
  return { gain: 0.10 + 0.22 * v, rate: 0.94 + 0.18 * v };
}

export function trafficMix({
  dist = Infinity, speed = 0, playing = true, muted = false, survival = false,
} = {}) {
  if (!playing || muted || survival || !Number.isFinite(dist) || dist >= 25) {
    return { gain: 0, rate: 1 };
  }
  const p = 1 - dist / 25;
  return {
    gain: p * p * (0.08 + clamp01(speed / 12) * 0.16),
    rate: 0.92 + 0.18 * p,
  };
}

export function windMix({
  speed = 0, weatherWind = 0, playing = true, muted = false, indoor = false,
} = {}) {
  if (!playing || muted) return { gain: 0 };
  const v = clamp01(Math.abs(speed) / 10);
  const weather = clamp01(weatherWind);
  const room = indoor ? 0.35 : 1;
  return { gain: (0.07 + 0.26 * v + 0.14 * weather) * room }; // resting wind low: embedded loop envelope swells
}

// Walkie/bag-radio static is EVENT-ONLY (2026-12-20, Tension: constant
// noise). Silent by default; a brief burst only when playRadioStatic()
// is called for a radio event (broken "help", Nathan, night-3).
// `burst` is seconds of burst remaining; gain fades out over the last
// half second so it dies away instead of cutting.
export function radioMix({
  playing = true, muted = false, burst = 0, indoor = false,
} = {}) {
  const b = Number.isFinite(burst) ? burst : 0;
  if (!playing || muted || b <= 0) return { gain: 0 };
  return { gain: 0.14 * clamp01(b / 0.5) * (indoor ? 0.7 : 1) };
}

// 'Blood' soundtrack level: present at dawn/dusk, thins under dread so
// Hollow/raid cues cut through. `music` is the player's Music slider.
export function musicMix({
  phase = 'day', dread = 0, playing = true, muted = false, music = DEFAULT_MUSIC,
} = {}) {
  if (!playing || muted) return { gain: 0, phase };
  const base = phase === 'dawn' ? 0.85 : phase === 'dusk' ? 0.90
    : phase === 'night' ? 0.65 : 0.72;
  return { gain: base * clamp01(music) * (1 - 0.5 * clamp01(dread)), phase };
}

// Soundtrack: 'Blood' by Scott Buckley, CC BY 4.0 (credit in credits screen).
// Streamed with an <audio> element (loop), never decoded into a buffer and
// never preloaded before the unlock gesture, so the 5:48 track costs no
// boot memory on phones. Re-encoded 96 kbps / -16 LUFS for phone speakers.
export const MUSIC_TRACKS = Object.freeze([
  Object.freeze({ file:'blood_scott_buckley.mp3', title:'Blood', artist:'Scott Buckley', credit:"'Blood' by Scott Buckley - released under CC-BY 4.0. www.scottbuckley.com.au", url:'https://www.scottbuckley.com.au/library/blood/', loader:'loadBloodBase64', module:'./blood_data.js?v=audio3' }),
  Object.freeze({ file:'sleep_scott_buckley.mp3', title:'Sleep', artist:'Scott Buckley', credit:"'Sleep' by Scott Buckley - released under CC-BY 4.0. www.scottbuckley.com.au", url:'https://www.scottbuckley.com.au/library/sleep/', loader:'loadSleepBase64', module:'./sleep_data.js?v=audio3' }),
  Object.freeze({ file:'cobalt_scott_buckley.mp3', title:'Cobalt', artist:'Scott Buckley', credit:"'Cobalt' by Scott Buckley - released under CC-BY 4.0. www.scottbuckley.com.au", url:'https://www.scottbuckley.com.au/library/cobalt/', loader:'loadCobaltBase64', module:'./cobalt_data.js?v=audio3' }),
]);
export const MUSIC_GAP_SECONDS = Object.freeze({ min: 45, max: 120 });
export function nextMusicIndex(current, rand = Math.random) { let n = Math.floor(rand() * MUSIC_TRACKS.length); if (n === current) n = (n + 1) % MUSIC_TRACKS.length; return n; }
export function musicGapSeconds(rand = Math.random) { return MUSIC_GAP_SECONDS.min + rand() * (MUSIC_GAP_SECONDS.max - MUSIC_GAP_SECONDS.min); }
export const MUSIC_TRACK = Object.freeze({
  file: 'blood_scott_buckley.mp3',
  title: 'Blood',
  artist: 'Scott Buckley',
  credit: "'Blood' by Scott Buckley - released under CC-BY 4.0. www.scottbuckley.com.au",
  url: 'https://www.scottbuckley.com.au/library/blood/',
});

const HERO_KINDS = new Set([
  'ollie', 'land', 'bail', 'hurt', 'hit', 'shot', 'kill', 'hollow-aggro',
  'nightfall', 'dusk', 'door-open', 'door-close', 'car-crash', 'car-horn',
  'car-door', 'shot-pistol', 'shot-shotgun', 'shot-rifle', 'reload',
  'crowbar-hit', 'radio-static',
]);

export function voicePriority(kind) {
  if (HERO_KINDS.has(kind)) return 3;
  if (kind === 'footstep' || kind === 'rummage' || kind === 'cricket' || kind === 'bike-chain') return 1;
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

function loopIsLive(loop) {
  if (!loop || !loop.src) return false;
  if (loop.ended) return false;
  if (loop.src.ended) return false;
  return true;
}

export function createGameAudio(opts = {}) {
  const prefs0 = loadAudioPrefs(opts.storage);
  let muted = prefs0.muted;
  let volume = prefs0.volume;
  let musicVolume = prefs0.music;
  let ctx = opts.ctx || null;
  let ready = false;
  let voices = 0;
  let buses = null;
  let unlocked = false;
  const unlockListeners = [];
  // F14: flush cues queued before the first tap when audio first unlocks.
  function onUnlock(fn) {
    if (typeof fn === 'function' && unlockListeners.indexOf(fn) < 0) unlockListeners.push(fn);
    return unlockListeners.length;
  }
  const rng = streamRng(opts.seed || 0x51a7e, 'game-audio');
  const buffers = Object.create(null);
  const loadState = { started: false, loaded: 0, failed: 0, ready: false };
  const loops = {};
  let lastPhase = '';
  let lastHollowAggro = false;
  let hollowT = 0;
  let loadPromise = null;
  let hornCool = 0;
  let radioBurstT = 0; // seconds of event static remaining; 0 = silent

  const loopSnapshot = () => {
    const out = {};
    for (const spec of LOOP_SPECS) {
      const loop = loops[spec.key];
      out[spec.key] = {
        live: loopIsLive(loop),
        gain: loop && loop.gain ? loop.gain.gain.value : 0,
        file: spec.file,
      };
    }
    return out;
  };

  const graphState = () => ({
    ready, muted, volume, musicVolume, voices, unlocked,
    ctxState: ctx ? ctx.state : 'none',
    phase: lastPhase,
    foleyLoaded: loadState.loaded,
    foleyFailed: loadState.failed,
    foleyReady: loadState.ready,
    loops: loopSnapshot(),
    skateLoopLive: loopIsLive(loops.skate),
    musicTrack: MUSIC_TRACK.file,
    musicPlaying: !!(musicEl && !musicEl.paused),
  });

  function persist() {
    saveAudioPrefs({ muted, volume, music: musicVolume }, opts.storage);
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
      // F14: bus levels in dB (audio-design); ambience is ducked under cards.
      const sfx = ctx.createGain(); sfx.gain.value = dbToGain(BUS_DB.sfx);
      const ambience = ctx.createGain(); ambience.gain.value = dbToGain(BUS_DB.ambience);
      const ui = ctx.createGain(); ui.gain.value = dbToGain(BUS_DB.ui);
      const voice = ctx.createGain(); voice.gain.value = dbToGain(BUS_DB.voice);
      const music = ctx.createGain(); music.gain.value = 0;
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
      voice.connect(master);
      music.connect(master);
      master.connect(comp);
      comp.connect(limiter);
      limiter.connect(ctx.destination);
      buses = { master, sfx, ambience, ui, voice, music, comp, limiter };
      try {
        if (typeof ctx.addEventListener === 'function' && !ctx.__rswStateBound) {
          ctx.__rswStateBound = true;
          ctx.addEventListener('statechange', () => {
            if (ctx.state === 'running') keepLoops();
            else resumeContext(ctx);
          });
        }
      } catch (e) { /* optional */ }
      startMusic();
      ready = true;
      loadFoley();
      return true;
    } catch (e) {
      ready = false;
      buses = null;
      return false;
    }
  }

  let musicEl = null;
  let musicSrc = null;
  let musicIndex = -1;
  let musicGapUntil = 0;
  async function loadTrackUrl(track) {
    const mod = await import(track.module);
    const b64 = await mod[track.loader]();
    const bin = atob(b64); const bytes = new Uint8Array(bin.length);
    for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
    return URL.createObjectURL(new Blob([bytes], { type: 'audio/mpeg' }));
  }
  async function startMusic() {
    if (musicEl || !ctx || !buses) return;
    try {
      const AudioCtor = opts.Audio || (typeof Audio !== 'undefined' ? Audio : null);
      if (!AudioCtor) return;
      musicIndex = nextMusicIndex(-1, opts.random || Math.random);
      const el = new AudioCtor();
      el.src = opts.musicUrl || await loadTrackUrl(MUSIC_TRACKS[musicIndex]);
      el.loop = false; el.preload = 'auto'; el.crossOrigin = 'anonymous';
      el.addEventListener('ended', async () => {
        musicGapUntil = Date.now() + musicGapSeconds(opts.random || Math.random) * 1000;
        musicIndex = nextMusicIndex(musicIndex, opts.random || Math.random);
        try { el.src = await loadTrackUrl(MUSIC_TRACKS[musicIndex]); } catch (e) {}
      });
      musicSrc = ctx.createMediaElementSource(el);
      musicSrc.connect(buses.music);
      musicEl = el;
    } catch (e) { musicEl = null; musicSrc = null; }
  }
  function tickMusic(mixGain, live) {
    if (!buses) return;
    setParam(buses.music.gain, mixGain, 1.2);
    if (!musicEl) return;
    try {
      if (live && mixGain > 0 && Date.now() >= musicGapUntil) {
        if (musicEl.paused) {
          const p = musicEl.play();
          if (p && typeof p.catch === 'function') p.catch(() => {});
        }
      } else if (!musicEl.paused) {
        musicEl.pause();
      }
    } catch (e) { /* optional */ }
  }

  function resolveLoopFile(spec) {
    if (buffers[spec.file]) return spec.file;
    if (spec.fallback && buffers[spec.fallback]) return spec.fallback;
    return spec.file;
  }

  function makeLoop(bus, file) {
    const g = ctx.createGain();
    g.gain.value = 0;
    g.connect(bus);
    return { file, gain: g, src: null, bus, ended: false, rate: 1 };
  }

  function stopLoopSource(loop) {
    if (!loop || !loop.src) return;
    try { loop.src.onended = null; } catch (e) { /* optional */ }
    try { loop.src.stop(); } catch (e) { /* already stopped */ }
    try { loop.src.disconnect(); } catch (e) { /* optional */ }
    loop.src = null;
    loop.ended = true;
  }

  function startLoop(loop, rate = 1) {
    const buf = buffers[loop.file];
    if (!buf) return;
    if (loopIsLive(loop)) return;
    stopLoopSource(loop);
    try {
      const src = ctx.createBufferSource();
      src.buffer = buf;
      src.loop = true;
      const dur = Number(buf.duration) || 0;
      if (dur > 0.25) {
        try { src.loopStart = 0.02; src.loopEnd = Math.max(0.2, dur - 0.02); } catch (e) { /* optional */ }
      }
      src.playbackRate.value = rate;
      src.connect(loop.gain);
      loop.ended = false;
      loop.rate = rate;
      src.onended = () => {
        if (loop.src === src) {
          loop.src = null;
          loop.ended = true;
        }
      };
      src.start();
      loop.src = src;
    } catch (e) {
      loop.src = null;
      loop.ended = true;
    }
  }

  function ensureLoops() {
    if (!ready || loops.night) return;
    for (const spec of LOOP_SPECS) {
      loops[spec.key] = makeLoop(buses[spec.bus], resolveLoopFile(spec));
      loops[spec.key].rate = spec.rate;
    }
  }

  function armLoops() {
    ensureLoops();
    for (const spec of LOOP_SPECS) {
      const loop = loops[spec.key];
      loop.file = resolveLoopFile(spec);
      startLoop(loop, loop.rate || spec.rate);
    }
  }

  function keepLoops() {
    if (!ready || !loadState.ready) return;
    ensureLoops();
    for (const spec of LOOP_SPECS) {
      const loop = loops[spec.key];
      loop.file = resolveLoopFile(spec);
      if (!loopIsLive(loop)) startLoop(loop, loop.rate || spec.rate);
    }
  }

  async function loadOne(file) {
    if (opts.buffers && opts.buffers[file]) {
      buffers[file] = opts.buffers[file];
      loadState.loaded += 1;
      return;
    }
    if (!ctx) {
      loadState.failed += 1;
      return;
    }
    try {
      let raw;
      if (EMBEDDED_LOOP_FILES.has(file)) {
        // Regenerated seamless wind/skate loops ship embedded (connector
        // cannot push binary MP3s); never fetch the stale on-disk loops,
        // whose tonal wind swell was the constant bloop.
        const { EMBEDDED_LOOPS } = await import('./audio_loops_data.js?v=audio3');
        raw = base64ToBuffer(EMBEDDED_LOOPS[file]);
      } else {
        const fetchFn = opts.fetch || (typeof fetch === 'function' ? fetch : null);
        if (!fetchFn) throw new Error('no fetch');
        const res = await fetchFn(foleyUrl(file, opts.assetBase));
        if (!res || !res.ok) throw new Error('fetch failed');
        raw = await res.arrayBuffer();
      }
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
    const v = Number.isFinite(value) ? value : 0;
    try { param.setTargetAtTime(v, ctx.currentTime, tau); }
    catch (e) { try { param.value = v; } catch (e2) { /* optional */ } }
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

  function firstBuffer(files) {
    for (const file of files) {
      if (file && buffers[file]) return file;
    }
    return files[0];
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
      src.onended = () => {
        try { src.disconnect(); } catch (e) { /* optional */ }
        try { g.disconnect(); } catch (e) { /* optional */ }
      };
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
      if (!takeVoice(kind)) return false;
      const sfx = buses.sfx;
      const ui = buses.ui;
      let played = false;
      if (kind === 'footstep') {
        const spec = footstepSpec(opt);
        const gravel = spec.surface === 'gravel' && !spec.indoor;
        const file = gravel
          ? firstBuffer(['foley/gravel_footsteps.mp3', 'footsteps.mp3'])
          : 'footsteps.mp3';
        played = playBuffer(file, {
          bus: sfx, gain: spec.gain, rate: spec.rate,
          offset: gravel && file.indexOf('gravel_footsteps') >= 0 ? 0 : spec.offset,
          duration: gravel && file.indexOf('gravel_footsteps') >= 0 ? 0.32 : spec.duration,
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
          || kind === 'build-repair' || kind === 'hurt') {
        const scale = opt.scale !== undefined ? clamp01(opt.scale) : 0.6;
        played = playBuffer('house_place.mp3', {
          bus: sfx,
          gain: kind === 'hurt' ? 0.85 : 0.7,
          rate: kind === 'build-rotate' ? 1.08 : kind === 'hurt' ? 0.9 : 1,
        });
        void scale;
      } else if (kind === 'land') {
        const scale = opt.scale !== undefined ? clamp01(opt.scale) : 0.6;
        played = playBuffer('skate_land.mp3', {
          bus: sfx, gain: 0.45 + 0.4 * scale, rate: 0.96 + 0.08 * scale,
        });
      } else if (kind === 'bail') {
        played = playBuffer('skate_bail.mp3', { bus: sfx, gain: 0.88, rate: 0.94 });
      } else if (kind === 'ollie' || kind === 'launch') {
        played = playBuffer(firstBuffer(['foley/skate_ollie_pop.mp3', 'skate_ollie.mp3']), {
          bus: sfx, gain: kind === 'launch' ? 0.62 : 0.74,
          rate: kind === 'ollie' ? 1.04 : 0.98,
        });
      } else if (kind === 'grind') {
        played = playBuffer('grind_scrape.mp3', { bus: sfx, gain: 0.55, rate: 1.06 });
      } else if (kind === 'swing') {
        played = playBuffer('melee_swing.mp3', { bus: sfx, gain: 0.62, rate: 1 });
      } else if (kind === 'crowbar-hit' || ((kind === 'hit' || kind === 'kill') && opt.item === 'crowbar')) {
        played = playBuffer(firstBuffer(['foley/crowbar_impact.mp3', 'melee_hit.mp3']), {
          bus: sfx, gain: kind === 'kill' ? 0.74 : 0.82, rate: kind === 'kill' ? 0.94 : 1,
        });
      } else if (kind === 'hit' || kind === 'kill') {
        played = playBuffer('melee_hit.mp3', {
          bus: sfx, gain: kind === 'kill' ? 0.7 : 0.78, rate: kind === 'kill' ? 0.94 : 1,
        });
      } else if (kind === 'shot-pistol' || (kind === 'shot' && opt.item === 'pistol')) {
        played = playBuffer(firstBuffer(['foley/gun_pistol.mp3', 'gun_shot.mp3']), {
          bus: sfx, gain: 0.78, rate: 1.02,
        });
      } else if (kind === 'shot-shotgun' || (kind === 'shot' && opt.item === 'shotgun')) {
        played = playBuffer(firstBuffer(['foley/gun_shotgun.mp3', 'gun_shot.mp3']), {
          bus: sfx, gain: 0.88, rate: 0.96,
        });
      } else if (kind === 'shot' || kind === 'shot-rifle' || opt.item === 'rifle') {
        played = playBuffer(firstBuffer(['foley/gun_rifle.mp3', 'gun_shot.mp3']), {
          bus: sfx, gain: 0.84, rate: 0.98,
        });
      } else if (kind === 'reload') {
        played = playBuffer(firstBuffer(['foley/gun_reload.mp3', 'melee_swing.mp3']), {
          bus: sfx, gain: 0.7, rate: 1,
        });
      } else if (kind === 'radio-static') {
        played = playBuffer(firstBuffer(['foley/radio_static_crackle.mp3', 'radio_static.mp3']), {
          bus: sfx, gain: 0.42, rate: 1, duration: 1.6,
        });
      } else if (kind === 'hollow-aggro') {
        played = playBuffer('hollow_growl.mp3', { bus: sfx, gain: 0.72, rate: 1 });
      } else if (kind === 'car-horn') {
        played = playBuffer('car_horn.mp3', { bus: sfx, gain: 0.7, rate: 1 });
      } else if (kind === 'car-door') {
        played = playBuffer('car_door.mp3', { bus: sfx, gain: 0.78, rate: 1 });
      } else if (kind === 'car-crash') {
        played = playBuffer('car_crash.mp3', { bus: sfx, gain: 0.86, rate: 0.98 });
      } else if (kind === 'bike-chain') {
        played = playBuffer('bike_chain.mp3', { bus: sfx, gain: 0.28, rate: 1 });
      } else if (kind === 'start' || kind === 'pause' || kind === 'end' || kind === 'point'
          || kind === 'build-select' || kind === 'build-error'
          || kind === 'dusk' || kind === 'nightfall' || kind === 'dawn') {
        played = playBuffer('ui_tap.mp3', {
          bus: ui,
          gain: kind === 'end' || kind === 'nightfall' ? 0.55 : 0.42,
          rate: kind === 'pause' || kind === 'build-error' ? 0.92 : 1.02,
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

  // F14: play one cue from the event map on its named bus (recorded pack only).
  function playCue(spec, key) {
    if (!spec || !spec.clip) return false;
    try {
      if (!ensureGraph()) return false;
      if (muted) return false;
      const bus = buses[spec.bus] || buses.sfx;
      const file = firstBuffer([spec.clip, spec.fallback].filter(Boolean));
      if (!buffers[file]) return { file, played: false };
      const played = playBuffer(file, {
        bus, gain: spec.gain, rate: spec.rate || 1, offset: spec.offset || 0, duration: spec.duration || 0,
      });
      return { file, played, key: key || '' };
    } catch (e) { return false; }
  }

  // F14: mix state in dB for the live graph (and for the sound log).
  const mixNow = { cardOpen: false, importantCue: false, ambienceDb: BUS_DB.ambience, musicDb: BUS_DB.music, voiceDb: BUS_DB.voice, masterDb: BUS_DB.master + gainToDb(MASTER_HEADROOM) };
  function applyCardDuck(cardOpen, cueDuck) {
    mixNow.cardOpen = !!cardOpen;
    mixNow.importantCue = !!cueDuck;
    const ambDb = BUS_DB.ambience + (cardOpen ? CARD_AMBIENCE_DUCK_DB : 0) + (cueDuck ? PRIORITY_DUCK_DB : 0);
    mixNow.ambienceDb = Math.round(ambDb * 100) / 100;
    mixNow.musicDb = BUS_DB.music + (cardOpen ? CARD_MUSIC_DUCK_DB : 0);
    if (buses && buses.ambience) setParam(buses.ambience.gain, dbToGain(ambDb), 0.18);
  }

  // Brief walkie static for a radio event; otherwise the radio is silent.
  function playRadioStatic(seconds = 1.8) {
    const secs = clamp(Number(seconds) || 1.8, 0.3, 3);
    radioBurstT = Math.max(radioBurstT, secs);
    try { play('radio-static'); } catch (e) { /* optional */ }
    return radioBurstT;
  }

  // F3 (E2, audio-design): the "help" call is a quiet voice under a short
  // static burst, then the squelch tail dies away. Recorded audio only (the
  // engine stays synth-free): the low murmur is the growl buffer pitched down
  // to 0.58x at 1/8 of the static gain. Words come from the radio card.
  function playRadioVoice(seconds = 1.6) {
    const secs = clamp(Number(seconds) || 1.6, 0.4, 3);
    radioBurstT = Math.max(radioBurstT, 0.7);
    try { play('radio-static'); } catch (e) { /* optional */ }
    if (!ready || !ctx) return false;
    try {
      return playBuffer('hollow_growl.mp3', {
        bus: buses.ambience, gain: 0.1, rate: 0.58, duration: Math.min(1.4, secs),
      });
    } catch (e) { return false; }
  }

  // F3 (E6, audio-design): the watcher hum. A low steady recorded loop
  // (night ambience pitched down, 0.05 gain) that starts when the watcher is
  // seen and fades out when it leaves at dawn. No pulse, no alarm, no synth.
  let watcherHum = null;
  function startWatcherHum() {
    if (!ready || !ctx) return false;
    try {
      if (!watcherHum) watcherHum = makeLoop(buses.ambience, 'night_ambience.mp3');
      startLoop(watcherHum, 0.55);
      setParam(watcherHum.gain.gain, 0.05, 0.6);
      return true;
    } catch (e) { return false; }
  }
  function stopWatcherHum() {
    if (!watcherHum) return false;
    try {
      setParam(watcherHum.gain.gain, 0, 0.4);
      stopLoopSource(watcherHum);
    } catch (e) { /* optional */ }
    return true;
  }

  function playDreadEvent(kind) {
    if (!ready || muted) return;
    if (kind === 'radio-voice-ghost') { playRadioStatic(1.4); return; }
    play('dread-event', { kind });
  }

  function update(dt, input = {}) {
    if (!ready || !ctx) { try { applyCardDuck(!!(input && input.cardOpen), !!(input && input.cueDuck)); } catch (e) {} return graphState(); }
    try {
      resumeContext(ctx);
      if (loadState.ready) keepLoops();
      const playing = !!input.playing && (ctx.state === 'running' || ctx.state === 'suspended');
      const live = !!input.playing && ctx.state === 'running';
      const phase = ambiencePhase(input);
      const indoor = !!input.indoor;
      const mix = ambienceMix({
        phase, indoor, dread: input.dread, playing: live, muted,
        weatherWind: input.weatherWind, rain: input.rain,
      });
      if (loops.night) setParam(loops.night.gain.gain, mix.night, 0.7);
      if (loops.day) setParam(loops.day.gain.gain, mix.day * 0.55, 0.8);

      const roll = skateRollMix({
        rolling: !!input.rolling, speed: input.speed, playing: live, muted, indoor,
      });
      if (loops.skate) {
        if (roll.gain > 0 && !loopIsLive(loops.skate)) startLoop(loops.skate, roll.rate);
        setParam(loops.skate.gain.gain, roll.gain, 0.08);
        if (loops.skate.src) setParam(loops.skate.src.playbackRate, roll.rate, 0.1);
      }

      const grind = grindMix({
        grinding: !!input.grinding, speed: input.speed, playing: live, muted,
      });
      if (loops.grind) {
        setParam(loops.grind.gain.gain, grind.gain, 0.05);
        if (loops.grind.src) setParam(loops.grind.src.playbackRate, grind.rate, 0.08);
      }

      const search = searchMix({ searching: !!input.searching, playing: live, muted });
      if (loops.search) setParam(loops.search.gain.gain, search.gain, 0.08);

      const engine = carEngineMix({
        driving: !!input.driving, speed: input.speed, maxV: input.carMaxV || 22,
        gas: !!input.gas, playing: live, muted,
      });
      if (loops.carIdle) {
        setParam(loops.carIdle.gain.gain, engine.idle, 0.09);
        if (loops.carIdle.src) setParam(loops.carIdle.src.playbackRate, 0.96 + 0.08 * engine.rate, 0.1);
      }
      if (loops.carDrive) {
        setParam(loops.carDrive.gain.gain, engine.drive, 0.09);
        if (loops.carDrive.src) setParam(loops.carDrive.src.playbackRate, engine.rate, 0.1);
      }

      const bike = bikeRollMix({
        riding: !!input.ridingBike, speed: input.speed, playing: live, muted,
      });
      if (loops.bike) {
        setParam(loops.bike.gain.gain, bike.gain, 0.1);
        if (loops.bike.src) setParam(loops.bike.src.playbackRate, bike.rate, 0.1);
      }

      const traffic = trafficMix({
        dist: input.trafficDist, speed: input.trafficSpeed, playing: live, muted,
        survival: !!input.survival,
      });
      if (loops.traffic) {
        setParam(loops.traffic.gain.gain, traffic.gain, 0.12);
        if (loops.traffic.src) setParam(loops.traffic.src.playbackRate, traffic.rate, 0.15);
      }

      const wind = windMix({
        speed: input.speed, weatherWind: input.weatherWind, playing: live, muted, indoor,
      });
      if (loops.wind) setParam(loops.wind.gain.gain, wind.gain, 0.8);

      applyCardDuck(!!input.cardOpen, !!input.cueDuck);
      tickMusic(musicMix({
        phase, dread: input.dread, playing: live, muted, music: musicVolume,
      }).gain * dbToGain(mixNow.musicDb - BUS_DB.music), live);
      radioBurstT = Math.max(0, radioBurstT - clamp(dt, 0, 0.1));
      const radio = radioMix({
        playing: live, muted, burst: radioBurstT, indoor,
      });
      if (loops.radio) setParam(loops.radio.gain.gain, radio.gain, 0.08);

      hollowT += clamp(dt, 0, 0.1);
      hornCool = Math.max(0, hornCool - clamp(dt, 0, 0.1));
      const hollow = hollowMix({
        dist: input.hollowDist, count: input.hollowCount, playing: live, muted, t: hollowT,
      });
      if (loops.hollow) setParam(loops.hollow.gain.gain, hollow.presence + hollow.breath, 0.12);

      if (live && !muted) {
        lastPhase = phase || lastPhase;
        if (hollow.aggro && !lastHollowAggro) play('hollow-aggro');
        lastHollowAggro = hollow.aggro;

        const heart = heartbeatMix({ health01: input.health01, playing: live, muted });
        if (loops.heart) {
          setParam(loops.heart.gain.gain, heart.gain, 0.12);
          if (loops.heart.src && heart.rateHz > 0) {
            setParam(loops.heart.src.playbackRate, 0.92 + 0.2 * (heart.rateHz - 0.95), 0.2);
          }
        }
        if (input.dreadEvent) playDreadEvent(input.dreadEvent.kind || input.dreadEvent);
        if (input.trafficHorn && hornCool <= 0) {
          play('car-horn');
          hornCool = 2.4;
        }
      } else {
        lastHollowAggro = false;
        if (loops.heart) setParam(loops.heart.gain.gain, 0, 0.1);
        if (loops.skate) setParam(loops.skate.gain.gain, 0, 0.08);
        if (loops.grind) setParam(loops.grind.gain.gain, 0, 0.05);
        if (loops.search) setParam(loops.search.gain.gain, 0, 0.08);
        if (loops.hollow) setParam(loops.hollow.gain.gain, 0, 0.1);
        if (loops.carIdle) setParam(loops.carIdle.gain.gain, 0, 0.09);
        if (loops.carDrive) setParam(loops.carDrive.gain.gain, 0, 0.09);
        if (loops.bike) setParam(loops.bike.gain.gain, 0, 0.1);
        if (loops.traffic) setParam(loops.traffic.gain.gain, 0, 0.12);
        if (loops.radio) setParam(loops.radio.gain.gain, 0, 0.2);
        if (!playing) {
          if (loops.night) setParam(loops.night.gain.gain, 0, 0.2);
          if (loops.day) setParam(loops.day.gain.gain, 0, 0.2);
          if (loops.wind) setParam(loops.wind.gain.gain, 0, 0.3);
        }
      }
    } catch (e) { /* audio is optional */ }
    return graphState();
  }

  function unlock() {
    try {
      // iOS Safari routes WebAudio through the ring/silent switch unless
      // the page declares a playback audio session (Safari 17+).
      if (typeof navigator !== 'undefined' && navigator.audioSession) {
        navigator.audioSession.type = 'playback';
      }
    } catch (e) { /* optional */ }
    try {
      if (!ensureGraph()) return false;
      resumeContext(ctx);
      let flipped = false;
      if (!unlocked) {
        unlockSilent(ctx);
        unlocked = true;
        flipped = true;
      }
      loadFoley();
      keepLoops();
      if (flipped) {
        for (const fn of unlockListeners) { try { fn(); } catch (e) { /* optional */ } }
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
      keepLoops();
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

  function setMusicVolume(value) {
    musicVolume = clamp(Number(value), 0, 1);
    persist();
    return musicVolume;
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
    try {
      if (ctx && typeof ctx.addEventListener === 'function') {
        ctx.addEventListener('statechange', () => {
          if (ctx.state === 'running') keepLoops();
          else resumeContext(ctx);
        });
      }
    } catch (e) { /* optional */ }
  }

  return {
    unlock, resume, play, update, setMuted, toggleMute, setVolume, setMusicVolume,
    bindLifecycle, onUnlock, graphState, playDreadEvent, playRadioStatic, playRadioVoice, startWatcherHum, stopWatcherHum, loadFoley, keepLoops,
    playCue, mixState: () => ({ ...mixNow }), voiceBus: () => (buses ? buses.voice : null),
    isMuted: () => muted,
    volume: () => volume,
    musicVolume: () => musicVolume,
    prefs: () => ({ muted, volume, music: musicVolume }),
    foley: () => ({ ...loadState, files: FOLEY_FILES.slice() }),
    loops: loopSnapshot,
    get ctx() { return ctx; },
    get buffers() { return buffers; },
    get buses() { return buses; },
    get ready() { return ready; },
    sfxBus: () => (buses ? buses.sfx : null),
    ambienceBus: () => (buses ? buses.ambience : null),
    masterBus: () => (buses ? buses.master : null),
    musicBus: () => (buses ? buses.music : null),
  };
}
