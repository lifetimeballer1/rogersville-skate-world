// Optional synthesized build cues. No audio files, no network, no THREE.
//
// createBuildSfx returns a tiny WebAudio wrapper. Every call is safe when
// AudioContext is missing, muted, suspended or blocked: the function returns
// false and never throws. Lead can route through this module or the existing
// sound() helper without changing game.js.

export const CUE_NAMES = Object.freeze([
  'build-place',
  'build-remove',
  'build-select',
  'build-error',
  'build-upgrade',
  'build-repair',
  'build-gate',
  'goal-pop',
  'raid-warn',
  'trap-place',
  'trap-fire',
  'beacon',
  'chit-sell',
  'chit-buy',
  'roof-lift',
]);

const CUES = {
  // [frequency Hz, start offset s, duration s, type, gain]
  'build-place': [[392, 0, 0.08, 'square', 0.10], [523.25, 0.055, 0.10, 'triangle', 0.12]],
  'build-remove': [[220, 0, 0.10, 'sawtooth', 0.07], [164.81, 0.07, 0.12, 'triangle', 0.08]],
  'build-select': [[660, 0, 0.045, 'triangle', 0.07]],
  'build-error': [[155.56, 0, 0.11, 'square', 0.09], [130.81, 0.11, 0.14, 'square', 0.08]],
  'build-upgrade': [[392, 0, 0.07, 'triangle', 0.09], [523.25, 0.06, 0.08, 'triangle', 0.10], [783.99, 0.12, 0.14, 'triangle', 0.11]],
  'build-repair': [[329.63, 0, 0.07, 'square', 0.08], [440, 0.07, 0.10, 'triangle', 0.10]],
  'build-gate': [[246.94, 0, 0.07, 'sawtooth', 0.07], [329.63, 0.07, 0.11, 'triangle', 0.09]],
  'goal-pop': [[587.33, 0, 0.06, 'triangle', 0.08], [880, 0.06, 0.12, 'triangle', 0.09]],
  'raid-warn': [[196, 0, 0.16, 'sawtooth', 0.08], [196, 0.22, 0.16, 'sawtooth', 0.08]],
  // Field Kit cues: short, dry and distinct so a phone speaker separates them.
  'trap-place': [[146.83, 0, 0.07, 'square', 0.07], [220, 0.06, 0.09, 'triangle', 0.08]],
  'trap-fire': [[392, 0, 0.05, 'sawtooth', 0.09], [261.63, 0.05, 0.12, 'square', 0.08], [130.81, 0.16, 0.16, 'triangle', 0.07]],
  'beacon': [[329.63, 0, 0.10, 'triangle', 0.08], [493.88, 0.10, 0.12, 'triangle', 0.09], [659.25, 0.22, 0.18, 'triangle', 0.10]],
  'chit-sell': [[880, 0, 0.05, 'triangle', 0.07], [1174.66, 0.05, 0.07, 'triangle', 0.07]],
  'chit-buy': [[523.25, 0, 0.06, 'triangle', 0.08], [392, 0.06, 0.09, 'triangle', 0.07]],
  'roof-lift': [[196, 0, 0.08, 'sawtooth', 0.06], [392, 0.08, 0.10, 'triangle', 0.08], [587.33, 0.18, 0.12, 'triangle', 0.08]],
};

function defaultContext() {
  try {
    const Ctor = (typeof window !== 'undefined' && (window.AudioContext || window.webkitAudioContext))
      || (typeof globalThis !== 'undefined' && (globalThis.AudioContext || globalThis.webkitAudioContext));
    if (!Ctor) return null;
    return new Ctor();
  } catch (e) {
    return null;
  }
}

export function createBuildSfx(opts = {}) {
  let enabled = opts.enabled !== false;
  let ctx = null;
  let master = null;

  function getContext() {
    if (!ctx) {
      try {
        ctx = typeof opts.getContext === 'function' ? opts.getContext() : defaultContext();
      } catch (e) { ctx = null; }
    }
    if (!ctx) return null;
    try {
      if (ctx.state === 'suspended' && typeof ctx.resume === 'function') {
        const p = ctx.resume();
        if (p && typeof p.catch === 'function') p.catch(() => {});
      }
    } catch (e) { /* resume is best effort */ }
    return ctx;
  }

  function getMaster(ac) {
    if (master) return master;
    if (typeof ac.createGain !== 'function') return null;
    try {
      master = ac.createGain();
      master.gain.value = enabled ? 0.16 : 0;
      let dest = ac.destination;
      if (typeof opts.getMaster === 'function') {
        const injected = opts.getMaster(ac);
        if (injected) dest = injected;
      }
      if (typeof master.connect === 'function' && dest) master.connect(dest);
      return master;
    } catch (e) {
      master = null;
      return null;
    }
  }

  function play(name, playOpts = {}) {
    if (!enabled) return false;
    const cue = CUES[name];
    if (!cue) return false;
    const ac = getContext();
    if (!ac || typeof ac.createOscillator !== 'function' || typeof ac.createGain !== 'function') return false;
    const out = getMaster(ac);
    if (!out) return false;
    const volume = Math.max(0, Math.min(1, Number(playOpts.volume) || 1));
    const now = typeof ac.currentTime === 'number' ? ac.currentTime : 0;
    let played = 0;
    for (const [freq, offset, duration, type, gain] of cue) {
      try {
        const osc = ac.createOscillator();
        const env = ac.createGain();
        osc.type = type;
        osc.frequency.setValueAtTime(freq, now + offset);
        const peak = Math.max(0.0002, gain * volume);
        const t0 = now + offset;
        const t1 = t0 + duration;
        env.gain.setValueAtTime(0.0001, t0);
        env.gain.exponentialRampToValueAtTime(peak, t0 + Math.min(0.02, duration * 0.4));
        env.gain.exponentialRampToValueAtTime(0.0001, t1);
        osc.connect(env);
        env.connect(out);
        osc.start(t0);
        osc.stop(t1 + 0.02);
        played += 1;
      } catch (e) { /* one failed note must not break the game */ }
    }
    return played > 0;
  }

  function setEnabled(value) {
    enabled = !!value;
    if (!enabled && master && typeof master.gain === 'object') {
      try { master.gain.value = 0; } catch (e) { /* optional */ }
    } else if (enabled && master && typeof master.gain === 'object') {
      try { master.gain.value = 0.16; } catch (e) { /* optional */ }
    }
    return enabled;
  }

  return {
    play,
    setEnabled,
    isEnabled: () => enabled,
    names: CUE_NAMES.slice(),
  };
}
