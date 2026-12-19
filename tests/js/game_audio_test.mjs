// Recorded foley mix, prefs, iOS unlock graph, and game.js wiring.
// Run: node tests/js/game_audio_test.mjs
import assert from 'node:assert';
import { readFileSync, statSync, existsSync } from 'node:fs';
import {
  AUDIO_PREF_KEY, MAX_VOICES, MASTER_HEADROOM, DEFAULT_VOLUME,
  FOLEY_FILES, FOOTSTEP_SLICES,
  loadAudioPrefs, saveAudioPrefs, ambiencePhase, ambienceMix,
  footstepSpec, heartbeatMix, hollowMix, grindMix, searchMix, skateRollMix,
  voicePriority, createGameAudio, foleyUrl,
} from '../../web/game_audio.js';

let n = 0;
const ok = (c, m) => { assert.ok(c, m); n++; };
const eq = (a, b, m) => { assert.deepStrictEqual(a, b, m); n++; };

function memStore(init = {}) {
  const data = { ...init };
  return {
    getItem: (k) => (k in data ? data[k] : null),
    setItem: (k, v) => { data[k] = String(v); },
    data,
  };
}

function mockBuffer(duration = 1.2) {
  return { duration, length: Math.round(duration * 44100), sampleRate: 44100, numberOfChannels: 1 };
}

function allBuffers() {
  const buffers = {};
  for (const file of FOLEY_FILES) buffers[file] = mockBuffer(file === 'footsteps.mp3' ? 2.47 : 3);
  return buffers;
}

// ---- prefs -----------------------------------------------------------------
{
  const empty = loadAudioPrefs(memStore());
  ok(empty.muted === false && empty.volume === DEFAULT_VOLUME, 'missing prefs -> defaults');
  const store = memStore();
  saveAudioPrefs({ muted: true, volume: 0.4 }, store);
  const loaded = loadAudioPrefs(store);
  ok(loaded.muted === true && loaded.volume === 0.4, 'prefs round-trip mute + volume');
  ok(store.data[AUDIO_PREF_KEY].includes('"muted":true'), 'prefs persist under rsw.audio.v1');
  const bad = loadAudioPrefs(memStore({ [AUDIO_PREF_KEY]: '{nope' }));
  ok(bad.muted === false, 'corrupt prefs fall back');
  const zero = loadAudioPrefs(memStore({ [AUDIO_PREF_KEY]: JSON.stringify({ muted: false, volume: 0 }) }));
  ok(zero.volume === 0, 'volume 0 is kept');
}

// ---- recorded pack on disk -------------------------------------------------
eq(FOLEY_FILES.length, 8, 'approved pack has eight recordings');
let packBytes = 0;
for (const file of FOLEY_FILES) {
  const path = new URL('../../web/audio/' + file, import.meta.url);
  ok(existsSync(path), `${file} is shipped`);
  const size = statSync(path).size;
  ok(size > 8000, `${file} is a real recording, not a stub`);
  packBytes += size;
}
ok(packBytes >= 300000 && packBytes <= 450000, `pack stays mobile-sized (${packBytes} bytes)`);
ok(existsSync(new URL('../../web/audio/CREDITS.md', import.meta.url)), 'foley credits shipped');
const credits = readFileSync(new URL('../../web/audio/CREDITS.md', import.meta.url), 'utf8');
ok(credits.includes('Mixkit Free License') && credits.includes('CC0'), 'credits name Mixkit and CC0');
ok(credits.includes('521588') && credits.includes('2101'), 'credits name the approved sources');

// ---- time of day / recorded ambience --------------------------------------
eq(ambiencePhase({ survival: true, progress: 0.05 }), 'dawn', 'early progress is dawn');
eq(ambiencePhase({ survival: true, progress: 0.3 }), 'day', 'morning progress is day');
eq(ambiencePhase({ survival: true, progress: 0.7 }), 'dusk', 'late progress is dusk');
eq(ambiencePhase({ survival: true, progress: 0.9 }), 'night', 'night progress is night');
eq(ambiencePhase({ survival: false, tod: 'Night' }), 'night', 'free-skate Night preset');
eq(ambiencePhase({ survival: false, tod: 'Golden' }), 'dusk', 'Golden reads as dusk bed');

const day = ambienceMix({ phase: 'day', playing: true });
const dusk = ambienceMix({ phase: 'dusk', playing: true });
const night = ambienceMix({ phase: 'night', playing: true, dread: 0.8 });
ok(day.night > 0 && day.day > 0, 'day keeps a quiet recorded bed');
ok(dusk.night > day.night, 'dusk lifts the night bed');
ok(night.night > dusk.night, 'night is the loudest recorded bed');
ok(night.night > ambienceMix({ phase: 'night', dread: 0 }).night, 'dread thickens night ambience');
ok(ambienceMix({ phase: 'night', indoor: true }).night < night.night, 'indoor muffles the night bed');
ok(ambienceMix({ phase: 'night', muted: true }).night === 0, 'mute zeroes ambience');
ok(day.night < 0.2 && night.night < 0.6, 'ambience stays under gameplay peaks');

// ---- footsteps / grind / search / heart / hollow / skate -------------------
const asphalt = footstepSpec({ surface: 'asphalt', indoor: false, speed: 1.6, slot: 0 });
const gravel = footstepSpec({ surface: 'gravel', indoor: false, speed: 1.6, slot: 1 });
const indoor = footstepSpec({ surface: 'asphalt', indoor: true, speed: 1.6, slot: 0 });
ok(gravel.gain > asphalt.gain, 'gravel footsteps louder than asphalt');
ok(indoor.rate > asphalt.rate, 'indoor steps play a touch brighter');
ok(footstepSpec({ surface: 'grass' }).gain < asphalt.gain, 'grass steps quieter');
ok(FOOTSTEP_SLICES.length === 4, 'four gravel slices');
ok(asphalt.offset === FOOTSTEP_SLICES[0].offset && asphalt.duration > 0.2, 'footsteps slice the recording');
ok(footstepSpec({ slot: 5 }).offset === FOOTSTEP_SLICES[1].offset, 'footstep slices wrap');

ok(grindMix({ grinding: true, speed: 6, playing: true }).gain > 0, 'grind loop while grinding');
ok(grindMix({ grinding: false, speed: 6, playing: true }).gain === 0, 'grind silent off the ledge');
ok(searchMix({ searching: true, playing: true }).gain > 0, 'search bed while rummaging');
ok(heartbeatMix({ health01: 0.9 }).gain === 0, 'healthy: no heartbeat');
ok(heartbeatMix({ health01: 0.2 }).gain > 0 && heartbeatMix({ health01: 0.2 }).rateHz > 1, 'low health heartbeat');
ok(heartbeatMix({ health01: 0.1 }).gain > heartbeatMix({ health01: 0.3 }).gain, 'lower health louder heart');

ok(hollowMix({ dist: 3, count: 2, t: 0.2 }).breath > 0, 'close Hollow breath audible');
ok(hollowMix({ dist: 80, count: 2, t: 0.2 }).breath === 0, 'far Hollow silent');
ok(hollowMix({ dist: 6, count: 1 }).aggro === true, 'close Hollow flags aggro');
ok(hollowMix({ dist: 20, count: 1 }).aggro === false, 'distant Hollow not aggro');

const rollSlow = skateRollMix({ rolling: true, speed: 2, playing: true });
const rollFast = skateRollMix({ rolling: true, speed: 7, playing: true });
ok(rollSlow.gain > 0 && rollFast.gain > rollSlow.gain, 'skate roll grows with speed');
ok(rollFast.rate > rollSlow.rate && rollFast.rate <= 1.08, 'skate roll playbackRate tracks speed');
ok(skateRollMix({ rolling: false, speed: 7, playing: true }).gain === 0, 'skate roll silent when stopped');
ok(skateRollMix({ rolling: true, speed: 7, playing: true, indoor: true }).gain < rollFast.gain, 'indoor muffles skate roll');

ok(voicePriority('bail') > voicePriority('footstep'), 'hero cues outrank footsteps');
ok(MAX_VOICES <= 16 && MASTER_HEADROOM < 1, 'phone voice cap and headroom');
ok(foleyUrl('footsteps.mp3', './audio').endsWith('footsteps.mp3'), 'foley URL joins the asset base');

// ---- mock graph: unlock, decode, mute, play, resume ------------------------
function mockParam(v = 0) {
  return {
    value: v,
    setTargetAtTime(x) { this.value = x; },
    setValueAtTime(x) { this.value = x; },
    exponentialRampToValueAtTime(x) { this.value = x; },
  };
}
function mockNode() {
  return {
    connect() { return this; },
    start() { this.started = true; },
    stop() {},
    gain: mockParam(1),
    frequency: mockParam(440),
    Q: mockParam(1),
    threshold: mockParam(0),
    knee: mockParam(0),
    ratio: mockParam(1),
    attack: mockParam(0),
    release: mockParam(0),
    playbackRate: mockParam(1),
    type: 'sine',
    buffer: null,
    loop: false,
  };
}
class MockCtx {
  constructor() {
    this.state = 'suspended';
    this.sampleRate = 44100;
    this.currentTime = 0;
    this.destination = mockNode();
    this.resumeCalls = 0;
    this.oscillators = 0;
    this.sources = 0;
  }
  resume() { this.resumeCalls += 1; this.state = 'running'; return Promise.resolve(); }
  createGain() { return mockNode(); }
  createDynamicsCompressor() { return mockNode(); }
  createBiquadFilter() { return mockNode(); }
  createOscillator() { this.oscillators += 1; return mockNode(); }
  createBufferSource() { this.sources += 1; return mockNode(); }
  createBuffer(ch, len, rate) {
    const data = new Float32Array(len);
    return { duration: len / rate, getChannelData: () => data };
  }
  decodeAudioData(raw, resolve) {
    const buf = mockBuffer(1.5);
    if (typeof resolve === 'function') resolve(buf);
    return Promise.resolve(buf);
  }
}

{
  const store = memStore();
  const ctx = new MockCtx();
  const audio = createGameAudio({ ctx, storage: store, seed: 7, buffers: allBuffers() });
  ok(audio.unlock() !== false, 'unlock builds the graph');
  ok(audio.ready && audio.buses && audio.buses.sfx && audio.buses.ambience && audio.buses.ui,
    'sfx / ambience / ui buses exist');
  ok(ctx.resumeCalls >= 1, 'unlock resumes a suspended context');
  await audio.loadFoley();
  ok(audio.foley().loaded === 8 && audio.foley().ready, 'injected recordings count as loaded');
  ok(audio.play('ollie') === true, 'ollie plays the skate recording when unmuted');
  ok(audio.play('footstep', { slot: 2, surface: 'gravel' }) === true, 'footstep plays a gravel slice');
  ok(audio.play('door-open') === true, 'door creak plays');
  ok(audio.play('search') === true, 'loot rummage plays');
  ok(audio.play('build-place') === true, 'wood place thud plays');
  ok(audio.play('hollow-aggro') === true, 'hollow growl plays');
  ok(ctx.oscillators === 0, 'recorded playback never creates oscillators');
  ok(ctx.sources > 0, 'recorded playback uses buffer sources');
  audio.setMuted(true);
  ok(audio.isMuted() && loadAudioPrefs(store).muted === true, 'mute persists');
  ok(audio.play('ollie') === false, 'muted play is a no-op');
  audio.setMuted(false);
  audio.setVolume(0.5);
  ok(loadAudioPrefs(store).volume === 0.5, 'volume persists');
  ctx.state = 'interrupted';
  audio.resume();
  ok(ctx.state === 'running', 'resume recovers from iOS interrupted');
  const st = audio.update(0.016, {
    playing: true, survival: true, progress: 0.9, health01: 0.2,
    hollowDist: 4, hollowCount: 2, grinding: true, rolling: true, speed: 5,
  });
  ok(st.phase === 'night', 'update tracks night phase');
  ok(st.foleyReady === true, 'update reports foley ready');
}

{
  const ctx = new MockCtx();
  const fetched = [];
  const audio = createGameAudio({
    ctx, storage: memStore(), seed: 3,
    fetch: async (url) => {
      fetched.push(String(url));
      return { ok: true, arrayBuffer: async () => new ArrayBuffer(16) };
    },
    decode: async () => mockBuffer(1.1),
  });
  audio.unlock();
  const loaded = await audio.loadFoley();
  ok(fetched.length === 8, 'loadFoley fetches all eight MP3s');
  ok(FOLEY_FILES.every((f) => fetched.some((u) => u.endsWith(f))), 'each approved file is requested');
  ok(loaded.loaded === 8 && loaded.failed === 0, 'decodeAudioData path loads the pack');
  ok(audio.play('land', { scale: 0.8 }) === true, 'decoded buffers play');
  ok(ctx.oscillators === 0, 'fetch/decode path stays oscillator-free');
}

{
  const ctx = new MockCtx();
  const audio = createGameAudio({
    ctx, storage: memStore(),
    fetch: async () => ({ ok: false, arrayBuffer: async () => new ArrayBuffer(0) }),
  });
  audio.unlock();
  const loaded = await audio.loadFoley();
  ok(loaded.failed === 8 && loaded.loaded === 0, 'failed fetches stay silent');
  ok(audio.play('ollie') === false, 'missing MP3 does not fall back to a beep');
  ok(audio.play('start') === true, 'UI chirps stay silent instead of beeping');
  ok(ctx.oscillators === 0, 'failed load never creates oscillators');
}

// ---- game.js / UI wiring ---------------------------------------------------
const game = readFileSync(new URL('../../web/game.js', import.meta.url), 'utf8');
const engine = readFileSync(new URL('../../web/game_audio.js', import.meta.url), 'utf8');
const html = readFileSync(new URL('../../index.html', import.meta.url), 'utf8');
ok(game.includes("from './game_audio.js'"), 'game imports the audio engine');
ok(game.includes("sound('hurt')"), 'player damage has its own cue');
ok(game.includes("sound('search')") && game.includes("sound('pickup')"), 'loot search and pickup wired');
ok(game.includes("door-open") && game.includes("door-close"), 'door open/close wired');
ok(game.includes("sound('build-rotate')"), 'rotate cue wired');
ok(game.includes('gameAudio.playDreadEvent'), 'dread events play');
ok(game.includes('loadFoley'), 'game starts recorded foley load');
ok(game.includes("gameAudio.play('footstep'"), 'walk cycle plays recorded footsteps');
ok(game.includes('rolling:'), 'skate roll state is passed to the recorded loop');
ok(!game.includes('createRainAudio'), 'synth rain audio is unwired');
ok(!game.includes('createOscillator') && !game.includes('noiseBurst'), 'game.js has no synth beep fallback');
ok(!game.includes('createBuildSfx'), 'build oscillator cues are unwired');
ok(!engine.includes('createOscillator'), 'audio engine has no oscillator cues');
ok(engine.includes('decodeAudioData'), 'engine decodes recorded MP3s');
ok(engine.includes('skateboard_roll.mp3') && engine.includes('night_ambience.mp3'), 'engine names the recorded loops');
ok(game.includes('bindLifecycle'), 'iOS gesture/resume lifecycle bound');
ok(game.includes("getElementById('vol-slider')"), 'volume slider wired');
ok(html.includes('id="vol-slider"') && html.includes('id="mute-btn"'), 'pause panel has mute and volume');
ok(game.includes('visibilitychange') && game.includes('gameAudio.resume()'), 'resume audio when returning to the tab');

console.log(`game_audio_test: ${n} checks passed`);
