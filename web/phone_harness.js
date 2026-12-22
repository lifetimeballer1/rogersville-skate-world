// Pure helpers for the phone proof harness (Wave A): build stamp parsing,
// windowed frame-time percentiles, the phone T_world mark mapping, and the
// playtest day/time presets. No DOM, no THREE: Node-importable for tests.

export function parseBuildStamp(metaContent, queryBuild) {
  const out = { sha: 'local', built_at: null, source: 'local' };
  const meta = String(metaContent || '').trim();
  if (meta) {
    const at = meta.indexOf('@');
    const sha = (at >= 0 ? meta.slice(0, at) : meta).trim().slice(0, 40);
    if (sha) {
      out.sha = sha;
      out.built_at = at >= 0 ? (meta.slice(at + 1).trim().slice(0, 40) || null) : null;
      out.source = 'meta';
    }
  }
  const q = String(queryBuild || '').trim();
  if (q) {
    out.sha = q.slice(0, 40);
    out.built_at = null;
    out.source = 'query';
  }
  return out;
}

export function summarizeFrameTimes(samples) {
  const arr = Array.from(samples || []).filter(v => Number.isFinite(v) && v > 0).sort((a, b) => a - b);
  const n = arr.length;
  if (!n) return { window_fps: null, p50_ms: null, p95_ms: null, max_ms: null, samples: 0 };
  const pct = p => arr[Math.min(n - 1, Math.max(0, Math.ceil((p / 100) * n) - 1))];
  let sum = 0;
  for (const v of arr) sum += v;
  const mean = sum / n;
  return {
    window_fps: Math.round((1000 / mean) * 10) / 10,
    p50_ms: Math.round(pct(50) * 10) / 10,
    p95_ms: Math.round(pct(95) * 10) / 10,
    max_ms: Math.round(arr[n - 1] * 10) / 10,
    samples: n,
  };
}

export function resolveTWorld(marks, skippedPhone) {
  const at = name => {
    const m = (marks || []).find(e => e && e[0] === name);
    return m ? Math.round(m[1]) : null;
  };
  const world = at('rsw:glb-instanced');
  if (world !== null) return world;
  return skippedPhone ? at('rsw:phone-ready') : null;
}

export const QA_TIME = Object.freeze({ Dawn: 0.05, Noon: 0.25, Golden: 0.5, Dusk: 0.76, Night: 0.9 });

export function qaTimeProgress(name) {
  const key = Object.keys(QA_TIME).find(k => k.toLowerCase() === String(name || '').toLowerCase());
  return key ? QA_TIME[key] : null;
}

export function rescaleCycleForDay(cycle, oldLen, newLen) {
  const c = Number(cycle), a = Number(oldLen), b = Number(newLen);
  if (!(Number.isFinite(c) && Number.isFinite(a) && Number.isFinite(b) && a > 0 && b > 0)) return 0;
  const progress = Math.max(0, Math.min(1, c / a));
  return progress * b;
}
