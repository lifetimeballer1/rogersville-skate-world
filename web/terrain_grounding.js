// Terrain seating for buildings, cars and streetlights.
// Pure helpers: no THREE, no DOM. Callers pass a height sampler.

export const FLOAT_TOLERANCE_M = 0.12;
export const SKIRT_PAD_M = 0.18;
export const LAMP_SAMPLE_R_M = 0.28;
export const CAR_WHEELBASE_M = 2.55;
export const CAR_TRACK_M = 1.52;

function finite(v) { return typeof v === 'number' && Number.isFinite(v); }

export function sampleHeight(heightFn, x, y) {
  if (typeof heightFn !== 'function' || !finite(x) || !finite(y)) return 0;
  try {
    const h = heightFn(x, y);
    return finite(h) ? h : 0;
  } catch (e) {
    return 0;
  }
}

export function footprintSamplePoints(pts) {
  if (!Array.isArray(pts) || pts.length < 3) return [];
  const out = [];
  let cx = 0, cy = 0;
  for (const p of pts) {
    if (!p || !finite(p[0]) || !finite(p[1])) continue;
    out.push([p[0], p[1]]);
    cx += p[0];
    cy += p[1];
  }
  if (!out.length) return [];
  cx /= out.length;
  cy /= out.length;
  out.push([cx, cy]);
  for (let i = 0; i < pts.length; i++) {
    const a = pts[i], b = pts[(i + 1) % pts.length];
    if (!a || !b) continue;
    out.push([(a[0] + b[0]) / 2, (a[1] + b[1]) / 2]);
  }
  return out;
}

export function rectSamplePoints(cx, cy, hw, hd, yawRad = 0) {
  const c = Math.cos(yawRad), s = Math.sin(yawRad);
  const corners = [[-hw, -hd], [hw, -hd], [hw, hd], [-hw, hd], [0, 0]];
  return corners.map(([lx, ly]) => [cx + lx * c - ly * s, cy + lx * s + ly * c]);
}

export function heightRange(points, heightFn) {
  let min = Infinity, max = -Infinity;
  const samples = [];
  for (const p of Array.isArray(points) ? points : []) {
    const h = sampleHeight(heightFn, p[0], p[1]);
    samples.push(h);
    if (h < min) min = h;
    if (h > max) max = h;
  }
  if (!Number.isFinite(min)) return { min: 0, max: 0, samples: [] };
  return { min, max, samples };
}

// Seat a rigid building on the lowest footprint sample so the downhill
// corner never floats. Skirt depth fills from that seat up to the high side.
export function buildingGrounding(pts, heightFn, opts = {}) {
  const pad = finite(opts.pad) ? opts.pad : SKIRT_PAD_M;
  const range = heightRange(footprintSamplePoints(pts), heightFn);
  const seatY = range.min;
  const skirtDepth = Math.max(pad, range.max - range.min + pad);
  return {
    seatY,
    minY: range.min,
    maxY: range.max,
    skirtDepth,
    floatIfSeatedAtCentroid: range.max - sampleHeight(
      heightFn,
      pts && pts.length ? pts.reduce((s, p) => s + p[0], 0) / pts.length : 0,
      pts && pts.length ? pts.reduce((s, p) => s + p[1], 0) / pts.length : 0,
    ),
  };
}

export function buildingGroundingFromRect(cx, cy, hw, hd, yawRad, heightFn, opts) {
  const pts = rectSamplePoints(cx, cy, hw, hd, yawRad).slice(0, 4);
  return buildingGrounding(pts, heightFn, opts);
}

export function lampGrounding(x, y, heightFn) {
  const r = LAMP_SAMPLE_R_M;
  const pts = [[x, y], [x + r, y], [x - r, y], [x, y + r], [x, y - r]];
  const range = heightRange(pts, heightFn);
  // Sit the pole on the lowest nearby sample so a slope never leaves a gap
  // under the downhill edge of the base plate.
  return { seatY: range.min, minY: range.min, maxY: range.max };
}

export function carWheelPoints(x, y, headingRad, wheelbase = CAR_WHEELBASE_M, track = CAR_TRACK_M) {
  const fx = Math.sin(headingRad), fy = Math.cos(headingRad);
  const rx = fy, ry = -fx;
  const hb = wheelbase / 2, ht = track / 2;
  return [
    [x + fx * hb + rx * ht, y + fy * hb + ry * ht],
    [x + fx * hb - rx * ht, y + fy * hb - ry * ht],
    [x - fx * hb + rx * ht, y - fy * hb + ry * ht],
    [x - fx * hb - rx * ht, y - fy * hb - ry * ht],
  ];
}

// headingRad matches game.js player.h: 0 = +Y (north), +clockwise? game uses
// fx = sin(h), fy = cos(h). Callers pass that same heading.
export function carGrounding(x, y, headingRad, heightFn, opts = {}) {
  const wheelbase = finite(opts.wheelbase) ? opts.wheelbase : CAR_WHEELBASE_M;
  const track = finite(opts.track) ? opts.track : CAR_TRACK_M;
  const wheels = carWheelPoints(x, y, headingRad, wheelbase, track);
  const hs = wheels.map((p) => sampleHeight(heightFn, p[0], p[1]));
  const fl = hs[0], fr = hs[1], rl = hs[2], rr = hs[3];
  const front = (fl + fr) / 2, rear = (rl + rr) / 2;
  const left = (fl + rl) / 2, right = (fr + rr) / 2;
  const seatY = (fl + fr + rl + rr) / 4;
  const pitch = Math.atan2(front - rear, wheelbase); // nose up positive
  const roll = Math.atan2(left - right, track);
  const minWheel = Math.min(fl, fr, rl, rr);
  return {
    seatY,
    pitch,
    roll,
    wheelHeights: hs,
    minWheel,
    floatAtCentre: sampleHeight(heightFn, x, y) - minWheel,
  };
}

export function isFloating(objectBaseY, terrainY, tolerance = FLOAT_TOLERANCE_M) {
  if (!finite(objectBaseY) || !finite(terrainY)) return true;
  return objectBaseY - terrainY > tolerance;
}

export function auditGrounding(records, heightFn, tolerance = FLOAT_TOLERANCE_M) {
  const failures = [];
  for (const rec of Array.isArray(records) ? records : []) {
    if (!rec) continue;
    const terrain = finite(rec.terrainY) ? rec.terrainY : sampleHeight(heightFn, rec.x, rec.y);
    if (isFloating(rec.baseY, terrain, tolerance)) {
      failures.push({
        id: rec.id || null,
        kind: rec.kind || 'object',
        gap: rec.baseY - terrain,
        x: rec.x, y: rec.y,
      });
    }
  }
  return { ok: failures.length === 0, failures, tolerance };
}
