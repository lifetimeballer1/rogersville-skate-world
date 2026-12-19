// Game audio mix, prefs, iOS unlock graph, and game.js wiring.
// Run: node tests/js/game_audio_test.mjs
import assert from 'node:assert';
import { readFileSync } from 'node:fs';
import {
  AUDIO_PREF_KEY, MAX_VOICES, MASTER_HEADROOM, DEFAULT_VOLUME,
  loadAudioPrefs, saveAudioPrefs, ambiencePhase, ambienceMix,
  footstepSpec, heartbeatMix, hollowMix, grindMix, searchMix,
  voicePriority, createGameAudio,
} from '../../web/game_audio.js';
import { mixLevels } from '../../web/sound_layers.js';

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

// ---- time of day -----------------------------------------------------------
eq(ambiencePhase({ survival: true, progress: 0.05 }), 'dawn', 'early progress is dawn');
eq(ambiencePhase({ survival: true, progress: 0.3 }), 'day', 'morning progress is day');
eq(ambiencePhase({ survival: true, progress: 0.7 }), 'dusk', 'late progress is dusk');
eq(ambiencePhase({ survival: true, progress: 0.9 }), 'night', 'night progress is night');
eq(ambiencePhase({ survival: false, tod: 'Night' }), 'night', 'free-skate Night preset');
eq(ambiencePhase({ survival: false, tod: 'Golden' }), 'dusk', 'Golden reads as dusk bed');

const day = ambienceMix({ phase: 'day', playing: true });
const dusk = ambienceMix({ phase: 'dusk', playing: true });
const night = ambienceMix({ phase: 'night', playing: true, dread: 0.8 });
ok(day.dayLife > 0 && day.nightDrone === 0, 'day has life, no night drone');
ok(dusk.duskPulse > 0 && dusk.cricket > 0, 'dusk adds pulse and crickets');
ok(night.nightDrone > day.breeze * 0.5 && night.dayLife === 0, 'night is drone, not daytime life');
ok(night.nightDrone > ambienceMix({ phase: 'night', dread: 0 }).nightDrone, 'dread thickens night drone');
ok(ambienceMix({ phase: 'day', indoor: true }).dayLife < day.dayLife, 'indoor muffles day bed');
ok(ambienceMix({ phase: 'night', muted: true }).nightDrone === 0, 'mute zeroes ambience');
ok(day.dayLife < 0.05 && night.nightDrone < 0.06, 'ambience stays under gameplay peaks');

// ---- footsteps / grind / search / heart / hollow ---------------------------
const asphalt = footstepSpec({ surface: 'asphalt', indoor: false, speed: 1.6, slot: 0 });
const gravel = footstepSpec({ surface: 'gravel', indoor: false, speed: 1.6, slot: 1 });
const indoor = footstepSpec({ surface: 'asphalt', indoor: true, speed: 1.6, slot: 0 });
ok(gravel.freq > asphalt.freq, 'gravel footsteps brighter than asphalt');
ok(indoor.freq > asphalt.freq && indoor.dur < gravel.dur, 'indoor steps harder and shorter');
ok(footstepSpec({ surface: 'grass' }).peak < asphalt.peak, 'grass steps quieter');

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

ok(voicePriority('bail') > voicePriority('footstep'), 'hero cues outrank footsteps');
ok(MAX_VOICES <= 16 && MASTER_HEADROOM < 1, 'phone voice cap and headroom');

// indoor muffles the existing wheel/wind/radio layers
const outdoor = mixLevels({ speed: 6, mode: 'skate', playing: true, elapsed: 30, surface: 'asphalt' });
const indoors = mixLevels({ speed: 6, mode: 'skate', playing: true, elapsed: 30, surface: 'asphalt', indoor: true });
ok(indoors.wind < outdoor.wind && indoors.radio < outdoor.radio, 'indoor muffles wind and radio');
ok(indoors.wheel === outdoor.wheel, 'indoor does not invent a different wheel mix');

// ---- mock graph: unlock, mute, play, resume --------------------------------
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
    start() {},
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
  }
  resume() { this.resumeCalls += 1; this.state = 'running'; return Promise.resolve(); }
  createGain() { return mockNode(); }
  createDynamicsCompressor() { return mockNode(); }
  createBiquadFilter() { return mockNode(); }
  createOscillator() { return mockNode(); }
  createBufferSource() { return mockNode(); }
  createBuffer(ch, len, rate) {
    const data = new Float32Array(len);
    return { duration: len / rate, getChannelData: () => data };
  }
}

{
  const store = memStore();
  const ctx = new MockCtx();
  const audio = createGameAudio({ ctx, storage: store, seed: 7 });
  ok(audio.unlock() !== false, 'unlock builds the graph');
  ok(audio.ready && audio.buses && audio.buses.sfx && audio.buses.ambience && audio.buses.ui,
    'sfx / ambience / ui buses exist');
  ok(ctx.resumeCalls >= 1, 'unlock resumes a suspended context');
  ok(audio.play('ollie') === true, 'ollie plays when unmuted');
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
    hollowDist: 4, hollowCount: 2, grinding: true, speed: 5,
  });
  ok(st.phase === 'night', 'update tracks night phase');
}

// ---- game.js / UI wiring ---------------------------------------------------
const game = readFileSync(new URL('../../web/game.js', import.meta.url), 'utf8');
const html = readFileSync(new URL('../../index.html', import.meta.url), 'utf8');
ok(game.includes("from './game_audio.js'"), 'game imports the audio engine');
ok(game.includes("sound('hurt')"), 'player damage has its own cue');
ok(game.includes("sound('search')") && game.includes("sound('pickup')"), 'loot search and pickup wired');
ok(game.includes("door-open") && game.includes("door-close"), 'door open/close wired');
ok(game.includes("sound('build-rotate')"), 'rotate cue wired');
ok(game.includes('gameAudio.playDreadEvent'), 'dread events play');
ok(game.includes('createRainAudio'), 'rain audio created');
ok(game.includes('bindLifecycle'), 'iOS gesture/resume lifecycle bound');
ok(game.includes("getElementById('vol-slider')"), 'volume slider wired');
ok(html.includes('id="vol-slider"') && html.includes('id="mute-btn"'), 'pause panel has mute and volume');
ok(game.includes('visibilitychange') && game.includes('gameAudio.resume()'), 'resume audio when returning to the tab');

console.log(`game_audio_test: ${n} checks passed`);
