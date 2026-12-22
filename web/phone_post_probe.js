// Boot-time frame probe for the S8 phone post (Q1 one-composite).
//
// Phones boot at Q1 (scene -> one HDR target -> one composite + rider
// outline). A short window of real frames right after the load screen is
// ready decides whether that tier holds the phone budget: mean >= 50 fps
// (the governor's phone floor) and p95 <= 34 ms (no sustained 30 fps
// jank). If the window is too short (fewer than minFrames samples) or the
// budget is missed, the caller sheds post to Q0 (postShed) exactly like the
// governor's second rung. Pure: no DOM, no THREE, Node-importable.

export const PHONE_POST_PROBE = Object.freeze({
  windowMs: 1500,
  minFrames: 12,
  floorFps: 50,
  maxP95Ms: 34,
  warmupFrames: 2,
  maxGapMs: 2000,
});

// ?phonepost=1|on|pass keeps Q1 without measuring; ?phonepost=0|off|fail
// sheds to Q0. Headless evidence only: the default (null) runs the probe.
export function parsePhonePostForce(raw) {
  const v = String(raw == null ? '' : raw).trim().toLowerCase();
  if (v === '1' || v === 'on' || v === 'pass' || v === 'true') return true;
  if (v === '0' || v === 'off' || v === 'fail' || v === 'false') return false;
  return null;
}

export function evaluatePhonePostProbe(samples, options = {}) {
  const cfg = { ...PHONE_POST_PROBE, ...options };
  const arr = Array.from(samples || []).filter(v => Number.isFinite(v) && v > 0);
  const n = arr.length;
  if (n < cfg.minFrames) {
    return {
      pass: false, reason: 'too-few-frames', samples: n,
      fps: null, p50_ms: null, p95_ms: null, max_ms: null,
    };
  }
  const sorted = arr.slice().sort((a, b) => a - b);
  const pct = p => sorted[Math.min(n - 1, Math.max(0, Math.ceil((p / 100) * n) - 1))];
  let sum = 0;
  for (const v of arr) sum += v;
  const mean = sum / n;
  const fps = 1000 / mean;
  const p50 = pct(50);
  const p95 = pct(95);
  const max = sorted[n - 1];
  const pass = fps >= cfg.floorFps && p95 <= cfg.maxP95Ms;
  return {
    pass,
    reason: pass ? 'holds-budget' : (fps < cfg.floorFps ? 'below-floor' : 'p95-spike'),
    samples: n,
    fps: Math.round(fps * 10) / 10,
    p50_ms: Math.round(p50 * 10) / 10,
    p95_ms: Math.round(p95 * 10) / 10,
    max_ms: Math.round(max * 10) / 10,
  };
}

export function createPhonePostProbe(options = {}) {
  const cfg = { ...PHONE_POST_PROBE, ...options };
  const forced = options.forced === true ? true : (options.forced === false ? false : null);
  let phase = 'idle'; // idle | running | done
  let startedAt = 0;
  let samples = [];
  let result = null;

  function finish(res) {
    result = res;
    phase = 'done';
    return result;
  }

  function forcedResult(pass) {
    return {
      pass: pass, reason: pass ? 'forced-pass' : 'forced-fail', samples: samples.length,
      fps: null, p50_ms: null, p95_ms: null, max_ms: null,
    };
  }

  function begin(nowMs) {
    if (phase !== 'idle') return result;
    startedAt = Number.isFinite(nowMs) ? nowMs : 0;
    samples = [];
    if (forced !== null) return finish(forcedResult(forced));
    phase = 'running';
    return null;
  }

  function sample(dtMs, nowMs) {
    if (phase !== 'running') return result;
    const now = Number.isFinite(nowMs) ? nowMs : startedAt;
    if (Number.isFinite(dtMs) && dtMs > cfg.maxGapMs) {
      // A tab switch or multi-second stall is not a frame sample: restart
      // the window so the probe measures visible frames only.
      startedAt = now;
      samples = [];
      return null;
    }
    if (Number.isFinite(dtMs) && dtMs > 0) samples.push(dtMs);
    if (now - startedAt >= cfg.windowMs) {
      const kept = samples.slice(Math.max(0, cfg.warmupFrames | 0));
      return finish(evaluatePhonePostProbe(kept, cfg));
    }
    return null;
  }

  function force(mode) {
    if (phase === 'done') return result;
    const next = mode === true ? true : (mode === false ? false : null);
    if (next === null) return result;
    return finish(forcedResult(next));
  }

  function state() {
    return {
      phase,
      forced,
      windowMs: cfg.windowMs,
      minFrames: cfg.minFrames,
      floorFps: cfg.floorFps,
      maxP95Ms: cfg.maxP95Ms,
      samples: samples.length,
      result: result ? { ...result } : null,
    };
  }

  return {
    begin,
    sample,
    force,
    state,
    isRunning: () => phase === 'running',
    result: () => (result ? { ...result } : null),
  };
}
