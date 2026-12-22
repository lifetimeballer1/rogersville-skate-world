// Recorded foley mix, prefs, iOS unlock graph, and game.js wiring.
// Run: node tests/js/game_audio_test.mjs
import assert from 'node:assert';
import { readFileSync, statSync, existsSync } from 'node:fs';
import {
  AUDIO_PREF_KEY, MAX_VOICES, MASTER_HEADROOM, DEFAULT_VOLUME,
  FOLEY_FILES, FOOTSTEP_SLICES, APPROVED_FOLEY_FILES, FOLEY_LOOPS,
  loadAudioPrefs, saveAudioPrefs, ambiencePhase, ambienceMix,
  footstepSpec, heartbeatMix, hollowMix, grindMix, searchMix, skateRollMix,
  carEngineMix, bikeRollMix, trafficMix, windMix, radioMix,
  voicePriority, createGameAudio, foleyUrl, musicMix, MUSIC_TRACK, DEFAULT_MUSIC,
  EMBEDDED_LOOP_FILES,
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
ok(FOLEY_FILES.length >= 20, 'recorded pack restores car and world cues');
ok(FOLEY_FILES.includes('car_engine_idle.mp3') && FOLEY_FILES.includes('car_engine_drive.mp3'),
  'car engine idle/drive loops are in the pack');
ok(FOLEY_FILES.includes('car_horn.mp3') && FOLEY_FILES.includes('car_door.mp3')
  && FOLEY_FILES.includes('car_crash.mp3') && FOLEY_FILES.includes('traffic_pass.mp3'),
  'horn, door, crash, and traffic pass-by are in the pack');
let packBytes = 0;
for (const file of FOLEY_FILES) {
  const path = new URL('../../web/audio/' + file, import.meta.url);
  ok(existsSync(path), `${file} is shipped`);
  const size = statSync(path).size;
  ok(size > 3000, `${file} is a real recording, not a stub`);
  packBytes += size;
}
ok(packBytes >= 700000 && packBytes <= 2200000, `pack stays mobile-sized (${packBytes} bytes)`);
ok(APPROVED_FOLEY_FILES.length === 10, 'ten Billy-approved CC0 foley clips');
for (const file of APPROVED_FOLEY_FILES) {
  ok(FOLEY_FILES.includes(file), `${file} is in the recorded pack`);
  const path = new URL('../../web/audio/' + file, import.meta.url);
  ok(existsSync(path), `${file} is shipped`);
  ok(statSync(path).size > 3000, `${file} is a real recording`);
}
ok(FOLEY_LOOPS.skate === 'foley/skate_roll_asphalt.mp3', 'skate roll uses the approved asphalt loop');
ok(FOLEY_LOOPS.night === 'foley/alabama_night_ambience.mp3', 'night bed uses the Alabama ambience loop');
ok(existsSync(new URL('../../web/audio/CREDITS.md', import.meta.url)), 'foley credits shipped');
const credits = readFileSync(new URL('../../web/audio/CREDITS.md', import.meta.url), 'utf8');
ok(credits.includes('Mixkit Free License') && credits.includes('CC0'), 'credits name Mixkit and CC0');
ok(credits.includes('521588') && credits.includes('2101'), 'credits name the approved sources');
ok(credits.includes('369053') && credits.includes('369045') && credits.includes('718'),
  'credits name the restored car sources');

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
ok(day.night < 0.45 && night.night < 0.9, 'ambience audible but under gameplay peaks');

// ---- footsteps / grind / search / heart / hollow / skate -------------------
const asphalt = footstepSpec({ surface: 'asphalt', indoor: false, speed: 1.6, slot: 0 });
const gravel = footstepSpec({ surface: 'gravel', indoor: false, speed: 1.6, slot: 1 });
const indoor = footstepSpec({ surface: 'asphalt', indoor: true, speed: 1.6, slot: 0 });
ok(gravel.gain > asphalt.gain, 'gravel footsteps louder than asphalt');
ok(indoor.rate > asphalt.rate, 'indoor steps play a touch brighter');
ok(footstepSpec({ surface: 'grass' }).gain < asphalt.gain, 'grass steps quieter');
ok(FOOTSTEP_SLICES.length === 4, 'four gravel slices');
ok(FOOTSTEP_SLICES.every((s) => s.offset + s.duration <= 2.73), 'footstep slices fit the 2.73 s gravel clip');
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

ok(carEngineMix({ driving: true, speed: 0, playing: true }).idle > 0, 'car idle audible at standstill');
ok(carEngineMix({ driving: true, speed: 16, maxV: 22, playing: true }).drive
  > carEngineMix({ driving: true, speed: 2, maxV: 22, playing: true }).drive, 'car drive grows with speed');
ok(carEngineMix({ driving: false, speed: 16, playing: true }).drive === 0, 'engine silent off the car');
ok(bikeRollMix({ riding: true, speed: 8, playing: true }).gain > 0, 'bike roll while riding');
ok(trafficMix({ dist: 6, speed: 10, playing: true }).gain > trafficMix({ dist: 20, speed: 10, playing: true }).gain,
  'traffic pass-by louder when closer');
ok(trafficMix({ dist: 6, speed: 10, playing: true, survival: true }).gain === 0, 'survival has no phantom traffic');
ok(windMix({ speed: 8, playing: true }).gain > windMix({ speed: 1, playing: true }).gain, 'wind rises with speed');
ok(radioMix({ playing: true, onFoot: true }).gain === 0, 'walkie silent by default, no constant static');
ok(radioMix({ playing: true, burst: 1.8 }).gain > 0, 'brief static burst at radio events');
ok(radioMix({ playing: true, burst: 0.25 }).gain < radioMix({ playing: true, burst: 1.8 }).gain, 'static burst fades out');
ok(radioMix({ playing: true, burst: 1.8, muted: true }).gain === 0, 'mute zeroes static burst');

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
    detune: mockParam(0),
    type: 'sine',
    buffer: null,
    loop: false,
    loopStart: 0,
    loopEnd: 0,
    ended: false,
    onended: null,
    disconnect() {},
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
  createMediaElementSource() { return mockNode(); }
  createOscillator() { this.oscillators += 1; return mockNode(); }
  createBufferSource() {
    this.sources += 1;
    const node = mockNode();
    this._sources = this._sources || [];
    this._sources.push(node);
    node.start = (when, offset, duration) => {
      node.started = true; node.ended = false; node._startedAt = this.currentTime;
      node._startOffset = offset; node._startDuration = duration;
    };
    node.stop = () => {
      if (node.ended) return;
      node.ended = true;
      if (typeof node.onended === 'function') node.onended();
    };
    return node;
  }
  tick(dt) {
    this.currentTime += dt;
    for (const node of this._sources || []) {
      if (!node.started || node.ended || node.loop) continue;
      const dur = (node.buffer && node.buffer.duration) || 0.4;
      if (this.currentTime - (node._startedAt || 0) >= dur) node.stop();
    }
  }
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
  ok(audio.foley().loaded === FOLEY_FILES.length && audio.foley().ready, 'injected recordings count as loaded');
  ok(audio.play('ollie') === true, 'ollie plays the skate recording when unmuted');
  ok(audio.play('footstep', { slot: 2, surface: 'gravel' }) === true, 'footstep plays a gravel slice');
  ok(audio.play('door-open') === true, 'door creak plays');
  ok(audio.play('search') === true, 'loot rummage plays');
  ok(audio.play('build-place') === true, 'wood place thud plays');
  ok(audio.play('hollow-aggro') === true, 'hollow growl plays');
  ok(audio.play('car-horn') === true, 'car horn plays the recorded buffer');
  ok(audio.play('car-door') === true, 'car door plays the recorded buffer');
  ok(audio.play('car-crash') === true, 'car crash plays the recorded buffer');
  ok(audio.play('swing') === true, 'melee swing plays a recording');
  ok(audio.play('hit') === true, 'melee hit plays a recording');
  ok(audio.play('shot') === true, 'gun shot plays a recording');
  ok(audio.play('start') === true, 'start plays a recorded UI tap');
  ok(audio.play('point') === true, 'score point plays a recorded UI tap');
  ok(ctx.oscillators === 0, 'no pad oscillators remain');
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
  const audio = createGameAudio({ ctx, storage: memStore(), seed: 9, buffers: allBuffers() });
  audio.unlock();
  await audio.loadFoley();
  ok(audio.play('shot-pistol') === true, 'pistol shot plays the approved foley');
  ok(audio.play('shot-shotgun') === true, 'shotgun shot plays the approved foley');
  ok(audio.play('shot-rifle') === true, 'rifle shot plays the approved foley');
  ok(audio.play('reload') === true, 'reload plays the approved foley');
  ok(audio.play('crowbar-hit') === true, 'crowbar impact plays the approved foley');
  ok(audio.play('radio-static') === true, 'radio crackle plays as a one-shot');
  ok(audio.play('ollie') === true, 'ollie plays the approved pop');
  ok(audio.play('footstep', { surface: 'gravel', slot: 0 }) === true, 'gravel footstep plays the approved clip');
  ok(ctx.oscillators === 0, 'approved foley path adds no oscillators');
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
  ok(fetched.length === FOLEY_FILES.length - EMBEDDED_LOOP_FILES.size,
    'loadFoley fetches every non-embedded MP3');
  ok(FOLEY_FILES.filter((f) => !EMBEDDED_LOOP_FILES.has(f))
    .every((f) => fetched.some((u) => u.endsWith(f))), 'each fetched file is requested');
  ok(!fetched.some((u) => u.endsWith('wind_loop.mp3')),
    'stale bloop wind loop is never fetched');
  ok(loaded.loaded === FOLEY_FILES.length && loaded.failed === 0, 'decodeAudioData path loads the pack');
  ok(audio.play('land', { scale: 0.8 }) === true, 'decoded buffers play');
  ok(ctx.oscillators === 0, 'fetch/decode path adds no oscillators');
}

{
  const ctx = new MockCtx();
  const audio = createGameAudio({
    ctx, storage: memStore(),
    fetch: async () => ({ ok: false, arrayBuffer: async () => new ArrayBuffer(0) }),
  });
  audio.unlock();
  const loaded = await audio.loadFoley();
  ok(loaded.failed === FOLEY_FILES.length - EMBEDDED_LOOP_FILES.size && loaded.loaded === EMBEDDED_LOOP_FILES.size, 'failed fetches stay silent, embedded loops still load');
  ok(audio.play('ollie') === false, 'missing MP3 does not fall back to a beep');
  ok(audio.play('start') === false, 'missing UI tap stays silent instead of beeping');
  ok(audio.play('car-horn') === false, 'missing horn does not fall back to a beep');
  ok(ctx.oscillators === 0, 'failed load adds no oscillators');
}

// ---- skate roll survives >90s of skating + one-shot traffic ----------------
{
  const ctx = new MockCtx();
  ctx.state = 'running';
  const audio = createGameAudio({ ctx, storage: memStore(), seed: 11, buffers: allBuffers() });
  audio.unlock();
  await audio.loadFoley();
  const skateBuf = audio.buffers['foley/skate_roll_asphalt.mp3'] || audio.buffers['skateboard_roll.mp3'];
  ok(skateBuf && skateBuf.duration > 1, 'skate roll buffer is decoded');
  let t = 0;
  const dt = 0.05;
  while (t < 95) {
    ctx.tick(dt);
    audio.update(dt, {
      playing: true, rolling: true, speed: 5.5, indoor: false,
      driving: false, survival: true, progress: 0.4,
    });
    if (Math.round(t * 20) % 7 === 0) audio.play('footstep', { slot: 1, surface: 'asphalt' });
    if (Math.round(t * 20) % 11 === 0) audio.play('ollie');
    if (Math.round(t * 20) % 13 === 0) audio.play('land', { scale: 0.6 });
    if (Math.round(t * 20) % 17 === 0) audio.play('car-horn');
    if (Math.round(t * 20) % 19 === 0) audio.play('point');
    if (t > 60 && t < 60 + dt) {
      for (const node of ctx._sources || []) {
        if (node.loop && node.started && !node.ended) node.stop();
      }
    }
    t += dt;
  }
  const after = audio.update(dt, { playing: true, rolling: true, speed: 5.5, survival: true });
  ok(after.skateLoopLive === true, 'skate roll loop still live after 95s of skating');
  ok(after.loops.skate.gain > 0.1, 'skate roll gain stays up after 95s');
  ok(after.loops.night.live === true, 'night ambience loop survives the same session');
  const stopped = audio.update(dt, { playing: true, rolling: false, speed: 0, survival: true });
  ok(stopped.loops.skate.gain === 0, 'skate roll pauses cleanly when stopped');
  const again = audio.update(dt, { playing: true, rolling: true, speed: 4, survival: true });
  ok(again.skateLoopLive === true && again.loops.skate.gain > 0.1, 'skate roll restarts when skating resumes');
}

// ---- car loops are protected from the one-shot voice cap -------------------
{
  const ctx = new MockCtx();
  ctx.state = 'running';
  const audio = createGameAudio({ ctx, storage: memStore(), seed: 5, buffers: allBuffers() });
  audio.unlock();
  await audio.loadFoley();
  for (let i = 0; i < 40; i++) audio.play(i % 2 ? 'car-horn' : 'footstep');
  const st = audio.update(0.016, {
    playing: true, driving: true, speed: 12, carMaxV: 22, gas: true, survival: false,
    trafficDist: 7, trafficSpeed: 9,
  });
  ok(st.loops.carIdle.live && st.loops.carDrive.live, 'car engine loops stay live under one-shot traffic');
  ok(st.loops.carDrive.gain > 0, 'car drive loop is audible while driving');
  ok(st.loops.traffic.gain > 0, 'traffic pass-by loop follows nearby cars');
}

// ---- game.js / UI wiring ---------------------------------------------------
const game = readFileSync(new URL('../../web/game.js', import.meta.url), 'utf8');
const engine = readFileSync(new URL('../../web/game_audio.js', import.meta.url), 'utf8');
const html = readFileSync(new URL('../../index.html', import.meta.url), 'utf8');
ok(game.includes("from './game_audio.js?v=audio5'"), 'game imports audio engine cache-busted so phones drop stale module');
ok(game.includes("sound('hurt')"), 'player damage has its own cue');
ok(game.includes("sound('search')") && game.includes("sound('pickup')"), 'loot search and pickup wired');
ok(game.includes("door-open") && game.includes("door-close"), 'door open/close wired');
ok(game.includes("sound('build-rotate')"), 'rotate cue wired');
ok(game.includes('gameAudio.playDreadEvent'), 'dread events play');
ok(game.includes('loadFoley'), 'game starts recorded foley load');
ok(game.includes("gameAudio.play('footstep'"), 'walk cycle plays recorded footsteps');
ok(game.includes('rolling:'), 'skate roll state is passed to the recorded loop');
ok(game.includes('driving:'), 'car driving state is passed to the engine loops');
ok(game.includes("sound('car-door')") && game.includes("sound('car-crash')"), 'car door and crash cues wired');
ok(game.includes("gameAudio.play('bike-chain')"), 'bike chain ticks restored');
ok(!game.includes('createRainAudio'), 'synth rain audio is unwired');
ok(!game.includes('createOscillator') && !game.includes('noiseBurst'), 'game.js has no synth beep fallback');
ok(!game.includes('createBuildSfx'), 'build oscillator cues are unwired');
ok(engine.includes('startMusic') && engine.includes('MUSIC_TRACK') && !engine.includes('createOscillator'), 'Blood track streams, pad oscillators gone');
ok(engine.includes('decodeAudioData'), 'engine decodes recorded MP3s');
ok(engine.includes('skateboard_roll.mp3') && engine.includes('night_ambience.mp3'), 'engine names the recorded loops');
ok(game.includes('bindLifecycle'), 'iOS gesture/resume lifecycle bound');
ok(game.includes("getElementById('vol-slider')"), 'volume slider wired');
ok(html.includes('id="vol-slider"') && html.includes('id="mute-btn"'), 'pause panel has mute and volume');
ok(game.includes('visibilitychange') && game.includes('gameAudio.resume()'), 'resume audio when returning to the tab');

// ---- soundtrack / audible bed (2026-12-20 bloop + silence fix) -------------
{
  ok(ambienceMix({ phase: 'dawn', playing: true }).night >= 0.4, 'dawn bed audible, not -43dB');
  ok(windMix({ speed: 0, playing: true }).gain <= 0.08, 'resting wind low, no swell bloop');
  ok(radioMix({ playing: true, onFoot: true }).gain === 0 && radioMix({ playing: true }).gain === 0, 'no constant walkie noise');
  ok(engine.includes('playRadioStatic') && game.includes('radioStaticBurst'), 'event-only static wired to story radio beats');
  ok(musicMix({ phase: 'dawn', playing: true }).gain >= 0.6, 'Blood present at dawn at default slider');
  ok(ambienceMix({ phase: 'dawn', playing: true }).day === 0, 'no duplicate ambience loop beating at dawn');
  ok(MUSIC_TRACK.file === 'blood_scott_buckley.mp3' && MUSIC_TRACK.credit.includes('Scott Buckley'), 'Blood track + CC BY credit named');
  ok(engine.includes('createMediaElementSource') && engine.includes('MUSIC_TRACKS') && engine.includes('musicGapSeconds'), 'Blood streams looped via media element, not decoded');
  ok(musicMix({ phase: 'night', dread: 1, playing: true }).gain
    < musicMix({ phase: 'night', dread: 0, playing: true }).gain, 'Blood thins under dread');
  ok(musicMix({ playing: true, muted: true }).gain === 0, 'mute zeroes Blood');
  ok(musicMix({ playing: true, music: 0 }).gain === 0, 'music slider 0 zeroes Blood');
  const store = memStore();
  saveAudioPrefs({ muted: false, volume: 0.8, music: 0.25 }, store);
  ok(loadAudioPrefs(store).music === 0.25, 'music pref persists');
  ok(loadAudioPrefs(memStore({ [AUDIO_PREF_KEY]: '{"muted":false,"volume":0.8}' })).music === DEFAULT_MUSIC,
    'old prefs without music fall back to default');
  ok(engine.includes("navigator.audioSession"), 'iOS playback session declared on unlock');
  ok(html.includes('id="music-slider"'), 'pause panel has music slider');
  ok(game.includes('setMusicVolume'), 'music slider wired in game');
}

// ---- audio audit regressions: single bed, slices, static, music URLs, gesture play ----
class MockAudio {
  constructor() {
    this._src = '';
    this.paused = true;
    this.loop = false;
    this.preload = '';
    this.crossOrigin = '';
    this.playCalls = 0;
    this.playReject = null;
    this._listeners = {};
    MockAudio.last = this;
  }
  get src() { return this._src; }
  set src(v) { this._src = v; this.paused = true; }
  addEventListener(type, fn) { (this._listeners[type] = this._listeners[type] || []).push(fn); }
  emit(type) { for (const fn of this._listeners[type] || []) fn(); }
  play() {
    this.playCalls += 1;
    if (this.playReject) return Promise.reject(this.playReject);
    this.paused = false;
    return Promise.resolve();
  }
  pause() { this.paused = true; }
}

{
  const ctx = new MockCtx();
  ctx.state = 'running';
  const audio = createGameAudio({ ctx, storage: memStore(), seed: 13, buffers: allBuffers() });
  audio.unlock();
  await audio.loadFoley();
  const daySt = audio.update(0.016, { playing: true, survival: true, progress: 0.25 });
  ok(daySt.phase === 'day', 'update tracks day phase');
  ok(daySt.loops.day === undefined, 'day phase runs one ambience loop, not a duplicate');
  ok(daySt.loops.night.live === true && daySt.loops.night.gain > 0.3, 'single night bed carries the day lift');
  ok(audio.play('footstep', { surface: 'gravel', slot: 2 }) === true, 'gravel footstep slot 2 plays');
  const footSrc = ctx._sources[ctx._sources.length - 1];
  ok(footSrc._startOffset === FOOTSTEP_SLICES[2].offset
    && footSrc._startDuration === FOOTSTEP_SLICES[2].duration,
    'gravel footsteps use the slot slice offset and duration');
  ok(footSrc.playbackRate.value >= 0.84 && footSrc.playbackRate.value <= 1.16,
    'gravel footstep keeps rate jitter');
  const beforeRadio = ctx._sources.length;
  ok(audio.playRadioStatic(1.8) === 1.8, 'playRadioStatic sets the burst timer');
  ok(ctx._sources.length === beforeRadio, 'playRadioStatic adds no one-shot of the same clip');
  const radioSt = audio.update(0.016, { playing: true, survival: true, progress: 0.9 });
  ok(radioSt.loops.radio.live === true && radioSt.loops.radio.gain > 0,
    'radio burst rides the single looping radio bed');
}

{
  const ctx = new MockCtx();
  const revoked = [];
  const origRevoke = URL.revokeObjectURL;
  URL.revokeObjectURL = (u) => { revoked.push(u); };
  try {
    const created = [];
    const audio = createGameAudio({
      ctx, storage: memStore(), seed: 17, buffers: allBuffers(), Audio: MockAudio,
      loadTrackUrl: async () => {
        const u = `blob:test-${created.length + 1}`;
        created.push(u);
        return u;
      },
    });
    audio.unlock();
    await new Promise((r) => setTimeout(r, 0));
    const el = MockAudio.last;
    ok(el && el.src === 'blob:test-1', 'first track assigns its blob URL');
    el.emit('ended');
    await new Promise((r) => setTimeout(r, 0));
    ok(el.src === 'blob:test-2', 'track change assigns the next blob URL');
    ok(revoked.includes('blob:test-1'), 'previous blob URL is revoked after the new src is set');
    ok(!revoked.includes('blob:test-2'), 'current blob URL stays alive');
  } finally {
    URL.revokeObjectURL = origRevoke;
  }
}

{
  const ctx = new MockCtx();
  const audio = createGameAudio({
    ctx, storage: memStore(), seed: 19, buffers: allBuffers(), Audio: MockAudio,
    musicUrl: 'data:audio/mpeg;base64,AA==',
  });
  audio.unlock();
  const el = MockAudio.last;
  ok(el.src === 'data:audio/mpeg;base64,AA==', 'injected music URL is ready during unlock');
  ok(el.playCalls === 1 && el.paused === false, 'unlock plays the ready track synchronously');
  el.paused = true;
  el.playReject = Object.assign(new Error('Autoplay blocked'), { name: 'NotAllowedError' });
  audio.update(0.016, { playing: true, survival: true, progress: 0.3 });
  await new Promise((r) => setTimeout(r, 0));
  const blockedCalls = el.playCalls;
  ok(blockedCalls === 2, 'rAF attempts music play once');
  audio.update(0.016, { playing: true, survival: true, progress: 0.3 });
  audio.update(0.016, { playing: true, survival: true, progress: 0.3 });
  ok(el.playCalls === blockedCalls, 'blocked music play is not retried every frame');
  el.playReject = null;
  audio.unlock();
  ok(el.playCalls === blockedCalls + 1 && el.paused === false,
    'gesture unlock retries and starts music synchronously');
  await new Promise((r) => setTimeout(r, 0));
  audio.update(0.016, { playing: false, survival: true, progress: 0.3 });
  const pausedCalls = el.playCalls;
  ok(el.paused === true, 'leaving play pauses music');
  audio.unlock();
  ok(el.playCalls === pausedCalls, 'gesture unlock does not wake music while paused');
}

// ---- cold load: async track import still primes inside the first gesture ----
{
  const ctx = new MockCtx();
  ctx.state = 'running';
  let resolveTrack;
  const trackPromise = new Promise((r) => { resolveTrack = r; });
  let loads = 0;
  const audio = createGameAudio({
    ctx, storage: memStore(), seed: 23, buffers: allBuffers(), Audio: MockAudio,
    loadTrackUrl: async () => { loads += 1; return trackPromise; },
  });
  audio.unlock();
  const el = MockAudio.last;
  ok(el && el.src.startsWith('data:audio/wav'), 'cold load primes a silent element inside the gesture');
  ok(el.playCalls === 1 && el.paused === false, 'silent prime plays synchronously during unlock');
  ok(el.loop === true, 'silent placeholder loops so it cannot fire ended');
  el.emit('ended');
  await new Promise((r) => setTimeout(r, 0));
  ok(loads === 1, 'silent placeholder ended event does not advance the track');
  resolveTrack('blob:cold-1');
  await new Promise((r) => setTimeout(r, 0));
  ok(el.src === 'blob:cold-1', 'lazy track swaps into the primed element when it lands');
  ok(el.loop === false, 'real track clears the placeholder loop');
  ok(audio.graphState().musicReady === true, 'graph reports the real track ready');
  audio.update(0.016, { playing: true, survival: true, progress: 0.3 });
  await new Promise((r) => setTimeout(r, 0));
  ok(el.playCalls >= 2 && el.paused === false, 'real track plays once it lands in play');
}
console.log(`game_audio_test: ${n} checks passed`);
