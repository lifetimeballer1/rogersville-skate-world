// F14: sound that carries information — one event map, one mix model, one gate.
// Pure module: no DOM, no AudioContext. game.js wires the fire sites and
// game_audio.js holds the buses; this file owns the numbers both use.
//
// audio-design notes:
//   - Buses: Master <- (sfx, ambience, ui, voice, music) -> comp -> limiter.
//   - Sliders and ducks are in decibels (never raw 0..1 amplitude).
//   - Headroom: master 0 dB with 0.82 gain (-1.72 dB); phone target about
//     -18 LUFS, true peak <= -1 dBTP (limiter at -3 dB, comp -16 dB 6:1).
//   - Duck: ambience -18 dB and music -12 dB under any open card; a
//     priority-4/5 cue ducks ambience a further -6 dB for 0.9 s.
//   - Phone speaker: cues carry a small mid-band lift (phoneGainDb, +0..+3 dB)
//     so a 500 Hz-4 kHz phone speaker keeps them on top of the low beds.
//   - Reuse first: every clip below is a recorded file that already ships in
//     web/audio/ (licences in web/audio/CREDITS.md and web/audio/foley/CREDITS.md).
//     No new sound files: 0 bytes added to the download.

export const BUS_DB = Object.freeze({
  master: 0, sfx: 0, ambience: -4, ui: -3, voice: 1, music: -6,
});
export const MASTER_HEADROOM = 0.82;
export const MASTER_HEADROOM_DB = 20 * Math.log10(MASTER_HEADROOM); // -1.72
export const CARD_AMBIENCE_DUCK_DB = -18;
export const CARD_MUSIC_DUCK_DB = -12;
export const PRIORITY_DUCK_DB = -6;
export const PRIORITY_DUCK_MS = 900;
export const PRIORITY_DUCK_MIN = 4;
export const QUEUE_TTL_MS = 2500;
export const QUEUE_MAX = 3;
export const PHONE_BAND = '500 Hz - 4 kHz';
export const PHONE_TARGET_LUFS = -18;
export const SPEAKER_NOTE = 'Phone speaker pass: important cues sit in the 500 Hz - 4 kHz band with a +0..+3 dB phoneGainDb lift; low beds (night ambience, growl pads) stay under them; limiter -3 dB and master -1.72 dB keep the sum from clipping.';

export const SOUND_EVENTS = Object.freeze({
  'mission-open': Object.freeze({
    clip: 'ui_tap.mp3', bus: 'ui', priority: 2, gainDb: -12, cooldownMs: 600, phoneGainDb: 0,
    fire: 'game.js updateSurvivalHud() — the live mission id on the plate changes',
  }),
  'mission-done': Object.freeze({
    clip: 'house_place.mp3', bus: 'ui', priority: 4, gainDb: -4, cooldownMs: 300, phoneGainDb: 2,
    fire: 'game.js tickMissionCard() — the F2 completion card opens',
  }),
  'radio-new': Object.freeze({
    clip: 'foley/radio_static_crackle.mp3', fallback: 'radio_static.mp3', bus: 'voice', priority: 4, gainDb: -6, cooldownMs: 700, phoneGainDb: 3,
    fire: 'game.js radioStaticBurst() — a new radio call',
  }),
  'radio-old': Object.freeze({
    clip: 'radio_static.mp3', offset: 0.4, duration: 0.5, bus: 'voice', priority: 2, gainDb: -12, cooldownMs: 700, phoneGainDb: 2,
    fire: 'game.js #pause-radio-btn tap — replay an old call',
  }),
  'help-voice': Object.freeze({
    clip: 'hollow_growl.mp3', rate: 0.58, duration: 1.2, bus: 'voice', priority: 3, gainDb: -10, cooldownMs: 900, phoneGainDb: 2,
    fire: 'game.js showHelpCardNow() — the help card opens',
  }),
  'trap-spring': Object.freeze({
    clip: 'foley/crowbar_impact.mp3', rate: 1.12, bus: 'sfx', priority: 4, gainDb: -5, cooldownMs: 500, phoneGainDb: 3,
    fire: "game.js handleSurvivalEvent() — type === 'trap:triggered'",
  }),
  'chase': Object.freeze({
    clip: 'hollow_growl.mp3', rate: 1.15, duration: 0.7, bus: 'voice', priority: 4, gainDb: -7, cooldownMs: 4000, phoneGainDb: 2,
    fire: 'game.js updateSurvivalHud() — raid.hudLine() reports a hunting raider',
  }),
  'raid-horn': Object.freeze({
    clip: 'car_horn.mp3', rate: 0.7, duration: 1.3, bus: 'sfx', priority: 5, gainDb: -5, cooldownMs: 2500, phoneGainDb: 3,
    fire: "game.js handleSurvivalEvent() — type === 'raid:warn' or 'raid:start'",
  }),
  'breach': Object.freeze({
    clip: 'car_crash.mp3', rate: 0.9, bus: 'sfx', priority: 5, gainDb: -4, cooldownMs: 1500, phoneGainDb: 2,
    fire: "game.js handleSurvivalEvent() — type === 'raid:breached'",
  }),
  'dawn': Object.freeze({
    clip: 'door_creak.mp3', rate: 1.15, duration: 1.1, bus: 'ambience', priority: 3, gainDb: -10, cooldownMs: 1500, phoneGainDb: 1,
    fire: 'game.js — the DAY N · DAWN REPORT intro (both call sites)',
  }),
  'toll-horn': Object.freeze({
    clip: 'car_horn.mp3', rate: 0.9, duration: 0.9, bus: 'sfx', priority: 4, gainDb: -6, cooldownMs: 2000, phoneGainDb: 3,
    fire: 'game.js openLateChoiceCard() — the Redrock checkpoint card opens',
  }),
  'ledger-page': Object.freeze({
    clip: 'loot_rummage.mp3', offset: 0.25, duration: 0.5, rate: 1.1, bus: 'ui', priority: 3, gainDb: -10, cooldownMs: 700, phoneGainDb: 1,
    fire: "game.js applyMidLateEvent() — r.event === 'ledger'",
  }),
  'ending': Object.freeze({
    clip: 'hollow_growl.mp3', rate: 0.5, duration: 2.2, bus: 'voice', priority: 5, gainDb: -8, cooldownMs: 60000, phoneGainDb: 1,
    fire: 'game.js showEndingCard() — the ending card opens',
  }),
});

export const EVENT_KEYS = Object.freeze(Object.keys(SOUND_EVENTS));

// F14: haptics for hit and breach, gated by the F12 Options switch.
export const HAPTIC_PATTERNS = Object.freeze({
  hit: Object.freeze({ pattern: Object.freeze([12]), fire: 'game.js hurtPlayer() (player hit taken) and weaponMeleeStrike() (melee lands)' }),
  breach: Object.freeze({ pattern: Object.freeze([30, 40, 30]), fire: "game.js handleSurvivalEvent() — type === 'raid:breached'" }),
});

export function dbToGain(db) {
  return Math.pow(10, Number(db) / 20);
}

export function gainToDb(gain) {
  const g = Math.max(1e-6, Number(gain) || 0);
  return 20 * Math.log10(g);
}

export function eventFor(key) {
  return Object.prototype.hasOwnProperty.call(SOUND_EVENTS, key) ? SOUND_EVENTS[key] : null;
}

// Effective cue gain in dB (before the master headroom): bus + event + phone lift.
export function cueGainDb(key, opts = {}) {
  const ev = eventFor(key);
  if (!ev) return null;
  const phone = opts.phone !== false ? (ev.phoneGainDb || 0) : 0;
  let db = BUS_DB[ev.bus] + ev.gainDb + phone;
  // A cue on the ambience bus is ducked with the bed while a card is open.
  if (ev.bus === 'ambience' && opts.cardOpen) db += CARD_AMBIENCE_DUCK_DB;
  return Math.round(db * 100) / 100;
}

// Bus levels in dB for a given mix state: card open (ambience + cards duck)
// and whether an important cue (priority >= 4) is holding the priority duck.
export function mixState(opts = {}) {
  const cardOpen = !!opts.cardOpen;
  const important = !!opts.importantCue;
  return {
    master: Math.round((BUS_DB.master + MASTER_HEADROOM_DB) * 100) / 100,
    sfx: BUS_DB.sfx,
    ui: BUS_DB.ui,
    voice: BUS_DB.voice,
    ambience: BUS_DB.ambience + (cardOpen ? CARD_AMBIENCE_DUCK_DB : 0) + (important ? PRIORITY_DUCK_DB : 0),
    music: BUS_DB.music + (cardOpen ? CARD_MUSIC_DUCK_DB : 0),
    cardOpen,
    importantCue: important,
    ambienceDuckDb: (cardOpen ? CARD_AMBIENCE_DUCK_DB : 0) + (important ? PRIORITY_DUCK_DB : 0),
  };
}

// The audio engine ramps the ambience bus to this linear gain.
export function ambienceBusGain(opts = {}) {
  return dbToGain(mixState(opts).ambience);
}

// A priority-4/5 cue is "important": it holds the priority duck for 0.9 s.
export function isImportant(key) {
  const ev = eventFor(key);
  return !!ev && ev.priority >= PRIORITY_DUCK_MIN;
}

// Call shape for gameAudio.playClip: bus name + linear gain + pitch/trim.
export function playbackSpec(key, opts = {}) {
  const ev = eventFor(key);
  if (!ev) return null;
  return {
    clip: ev.clip, fallback: ev.fallback || null, bus: ev.bus,
    gain: dbToGain(cueGainDb(key, opts)),
    rate: ev.rate || 1, offset: ev.offset || 0, duration: ev.duration || 0,
    priority: ev.priority,
  };
}

// Gate: per-event dedupe (cooldown + in-flight) and the pre-unlock rule.
// Nothing plays before the first tap unlocks audio: requests are queued
// (one per event, at most QUEUE_MAX, ttl QUEUE_TTL_MS) and flushed by unlock().
export function createEventGate(nowFn) {
  const now = typeof nowFn === 'function' ? nowFn : () => 0;
  const last = Object.create(null);
  const inflight = Object.create(null);
  const queue = [];
  let unlocked = false;
  const log = [];
  const remember = (entry) => {
    log.push(entry);
    if (log.length > 80) log.shift();
    return entry;
  };
  function decide(key, t) {
    const ev = eventFor(key);
    if (!ev) return { play: false, reason: 'unknown' };
    if (inflight[key]) return { play: false, reason: 'inflight' };
    if (last[key] !== undefined && (t - last[key]) < ev.cooldownMs) return { play: false, reason: 'cooldown' };
    return { play: true, reason: 'ok' };
  }
  function mark(key, t) {
    last[key] = t;
    inflight[key] = true;
    // Release the in-flight guard after the cue's short life (tests call finish()).
    const ev = eventFor(key);
    const life = Math.max(60, (ev.duration ? ev.duration * 1000 : 220) + 40);
    setTimeout(() => { delete inflight[key]; }, life);
  }
  return {
    request(key, tArg) {
      const t = tArg !== undefined ? tArg : now();
      const ev = eventFor(key);
      if (!ev) return remember({ event: key, t, reason: 'unknown', play: false });
      if (!unlocked) {
        const exists = queue.findIndex((q) => q.key === key);
        if (exists >= 0) { queue[exists].t = t; return remember({ event: key, t, reason: 'locked-queued', play: false }); }
        if (queue.length >= QUEUE_MAX) return remember({ event: key, t, reason: 'locked-dropped', play: false });
        queue.push({ key, t });
        return remember({ event: key, t, reason: 'locked-queued', play: false });
      }
      const d = decide(key, t);
      if (!d.play) return remember({ event: key, t, reason: d.reason, play: false });
      mark(key, t);
      return remember({ event: key, t, reason: 'ok', play: true });
    },
    finish(key) { delete inflight[key]; },
    unlock(tArg) {
      const t = tArg !== undefined ? tArg : now();
      unlocked = true;
      const out = [];
      while (queue.length) {
        const q = queue.shift();
        if (t - q.t > QUEUE_TTL_MS) { remember({ event: q.key, t, reason: 'locked-expired', play: false }); continue; }
        const d = decide(q.key, t);
        if (!d.play || d.reason !== 'ok') { remember({ event: q.key, t, reason: d.reason, play: false }); continue; }
        mark(q.key, t);
        out.push(q.key);
        remember({ event: q.key, t, reason: 'flushed-after-unlock', play: true });
      }
      return out;
    },
    isUnlocked: () => unlocked,
    lock() { unlocked = false; }, // tests: simulate a reload
    log: () => log.slice(),
    queued: () => queue.slice(),
    lastPlayed: (key) => last[key],
    inflight: (key) => !!inflight[key],
  };
}

// F14 haptics: returns the pattern when haptics are on, null when off.
export function hapticFor(kind, hapticsOn) {
  const h = HAPTIC_PATTERNS[kind];
  if (!h || hapticsOn !== true) return null;
  return h.pattern.slice();
}

// Every new sound: none. All thirteen events reuse recorded clips already in
// web/audio/. Listed for the PR and the tests.
export const NEW_SOUNDS = Object.freeze([]);
export const SFX_REUSE_NOTE = 'All F14 cues reuse the existing recorded pack in web/audio/ (Mixkit Free License / Freesound CC0 / in-repo generated wind). Licences: web/audio/CREDITS.md and web/audio/foley/CREDITS.md. New files added: 0, bytes added: 0.';
