// Actual creek/river geometry for Rogersville.
//
// Why this exists: the Blender map only carries OSM water *polygons*
// (Water_Wheeler_Lake in blender_scene.py), and the old procedural fallback
// drew every water line as one flat 12 m ribbon draped per-vertex onto the
// DEM, then hid it with the rest of the procedural town when the Blender
// map loaded. So First Creek, Weaver Branch, Neeley Branch and every other
// stream had no shipped geometry at all.
//
// This module builds real channel geometry from the mapped centrelines and
// shoreline polygons in town.json (exported from data/world/water.json with
// id/kind/water/name preserved):
//   - lines (river/stream): resampled stations, a five-point cross-section
//     per station (outer bank -> water edge -> bed centre -> water edge ->
//     outer bank). The water surface is a smoothed level below the banks,
//     never a per-vertex drape that climbs the valley sides.
//   - areas (pond/water): the mapped shoreline ring at one flat level with
//     a bank skirt out to the surrounding ground.
// Widths/depths/colours are editable in data/game/water.json (per OSM class,
// with per-id / per-name overrides); DEFAULT_WATER_CONFIG mirrors that file
// so the layer still builds if the fetch fails.
//
// Pure geometry: no THREE import, so node tests can build and measure it.
// Map frame in (x east, y north, metres); positions out are three-frame
// (x east, y up, z = -map y), non-indexed triangles with vertex colours,
// split into `water` (surface) and `bank` (bed + banks) buffers so the
// caller can give them different materials.

export const DEFAULT_WATER_CONFIG = {
  classes: {
    river: { width: 14, depth: 0.9, bankWidth: 3.2, freeboard: 0.35, stationStep: 9,
             waterColor: '#35637c', bedColor: '#2c3a33', bankColor: '#5d6248' },
    stream: { width: 5, depth: 0.55, bankWidth: 1.8, freeboard: 0.25, stationStep: 6,
              waterColor: '#3f7186', bedColor: '#33413a', bankColor: '#66684c' },
    pond: { depth: 0.7, bankWidth: 2.2, freeboard: 0.2,
            waterColor: '#386a82', bedColor: '#2c3a33', bankColor: '#5d6248' },
    water: { depth: 0.7, bankWidth: 2.2, freeboard: 0.2,
             waterColor: '#386a82', bedColor: '#2c3a33', bankColor: '#5d6248' },
  },
  overrides: {
    'First Creek': { width: 16 },
    'Weaver Branch': { width: 6 },
    'Neeley Branch': { width: 6 },
    // Impounded Tennessee/Elk reaches: the DEM under them is lakebed
    // (~-35.9), so the surface is pinned just under the Blender map's
    // Wheeler Lake plane (-32.1) instead of following the bed. Widths are
    // channel ribbons inside the real lake arm, not the full shoreline.
    'Tennessee River': { width: 240, depth: 1.2, bankWidth: 6,
                         stationStep: 60, level: -32.25 },
    'Elk River': { width: 160, depth: 1.2, bankWidth: 6,
                   stationStep: 50, level: -32.25 },
    'Second Creek': { width: 20, stationStep: 25 },
    'Wheeler Lake': { depth: 1.0, bankWidth: 3, level: -32.25 },
  },
};

function num(v, fallback) {
  return typeof v === 'number' && Number.isFinite(v) ? v : fallback;
}

function hexRgb(hex, fallback) {
  const m = /^#?([0-9a-f]{6})$/i.exec(String(hex || ''));
  if (!m) return fallback;
  const n = parseInt(m[1], 16);
  return [((n >> 16) & 255) / 255, ((n >> 8) & 255) / 255, (n & 255) / 255];
}

// Accept both the record shape ({id,kind,water,name,pts}) and the legacy
// bare polyline shape, so an older town.json still renders (class guessed
// from closure, exactly like the old ribbon did).
export function normalizeWaterRecords(input) {
  const out = [];
  if (!Array.isArray(input)) return out;
  for (const item of input) {
    if (Array.isArray(item)) {
      if (item.length < 2) continue;
      const closed = item.length > 2
        && Math.hypot(item[0][0] - item[item.length - 1][0],
                      item[0][1] - item[item.length - 1][1]) < 2;
      out.push({ id: '', kind: closed ? 'water_area' : 'water_line',
                 water: closed ? 'pond' : 'stream', name: '', pts: item });
    } else if (item && Array.isArray(item.pts) && item.pts.length >= 2) {
      out.push({
        id: String(item.id || ''),
        kind: String(item.kind || 'water_line'),
        water: String(item.water || 'stream'),
        name: String(item.name || ''),
        pts: item.pts,
      });
    }
  }
  return out;
}

export function resolveWaterStyle(record, config) {
  const cfg = config && typeof config === 'object' ? config : DEFAULT_WATER_CONFIG;
  const classes = { ...DEFAULT_WATER_CONFIG.classes, ...(cfg.classes || {}) };
  const base = { ...(classes[record.water] || classes.stream || {}) };
  const overrides = cfg.overrides || {};
  const over = (record.id && overrides[record.id])
    || (record.name && overrides[record.name]) || null;
  return over ? { ...base, ...over } : base;
}

// Resample a polyline at ~step metres, keeping every original vertex that
// turns sharply enough to matter (so mapped bends survive).
function resample(pts, step) {
  const out = [pts[0]];
  let carry = 0;
  for (let i = 1; i < pts.length; i++) {
    const a = pts[i - 1], b = pts[i];
    const seg = Math.hypot(b[0] - a[0], b[1] - a[1]);
    if (seg < 1e-6) continue;
    let d = step - carry;
    while (d < seg) {
      const t = d / seg;
      out.push([a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t]);
      d += step;
    }
    carry = (carry + seg) % step;
    // Keep the mapped vertex itself when the next leg turns.
    if (i < pts.length - 1) {
      const c = pts[i + 1];
      const v1 = [b[0] - a[0], b[1] - a[1]];
      const v2 = [c[0] - b[0], c[1] - b[1]];
      const cross = Math.abs(v1[0] * v2[1] - v1[1] * v2[0])
        / ((Math.hypot(...v1) || 1) * (Math.hypot(...v2) || 1));
      const last = out[out.length - 1];
      if (cross > 0.18 && Math.hypot(b[0] - last[0], b[1] - last[1]) > step * 0.35) {
        out.push(b);
        carry = 0;
      }
    }
  }
  const end = pts[pts.length - 1];
  const last = out[out.length - 1];
  if (Math.hypot(end[0] - last[0], end[1] - last[1]) > 0.5) out.push(end);
  else out[out.length - 1] = end;
  return out;
}

class Buffer {
  constructor() { this.positions = []; this.colors = []; this.triangles = 0; }
  tri(a, b, c, rgb) {
    // a/b/c are [mapX, mapY, height]; emit three-frame (x, height, -y).
    for (const p of [a, b, c]) {
      this.positions.push(p[0], p[2], -p[1]);
      this.colors.push(rgb[0], rgb[1], rgb[2]);
    }
    this.triangles++;
  }
  quad(a, b, c, d, rgb) { this.tri(a, b, c, rgb); this.tri(a, c, d, rgb); }
}

function buildLine(record, style, groundHeight, water, bank) {
  const width = Math.max(0.6, num(style.width, 5));
  const depth = Math.max(0.05, num(style.depth, 0.55));
  const bankWidth = Math.max(0.3, num(style.bankWidth, 1.8));
  const freeboard = Math.max(0, num(style.freeboard, 0.25));
  const step = Math.max(2, num(style.stationStep, 6));
  const waterRgb = hexRgb(style.waterColor, [0.22, 0.42, 0.5]);
  const bedRgb = hexRgb(style.bedColor, [0.18, 0.23, 0.2]);
  const bankRgb = hexRgb(style.bankColor, [0.37, 0.39, 0.28]);

  const stations = resample(record.pts, step);
  if (stations.length < 2) return null;
  const n = stations.length;

  // Centreline ground, smoothed over ~5 stations so the water level is a
  // believable surface instead of DEM noise, then slope-clamped so it can
  // neither climb a bank nor drop off a step between neighbours.
  const raw = stations.map(([x, y]) => {
    const h = groundHeight(x, y);
    return Number.isFinite(h) ? h : 0;
  });
  const smooth = raw.map((_, i) => {
    let sum = 0, wsum = 0;
    for (let j = Math.max(0, i - 2); j <= Math.min(n - 1, i + 2); j++) {
      const w = 3 - Math.abs(j - i);
      sum += raw[j] * w; wsum += w;
    }
    return sum / wsum;
  });
  const maxStepDrop = 0.45; // m of level change per station, either way
  for (let i = 1; i < n; i++) {
    const d = smooth[i] - smooth[i - 1];
    if (d > maxStepDrop) smooth[i] = smooth[i - 1] + maxStepDrop;
    if (d < -maxStepDrop) smooth[i] = smooth[i - 1] - maxStepDrop;
  }
  // Absolute level override (impounded river/lake): surface pinned to the
  // mapped pool level; freeboard is already accounted for in the value.
  const fixedLevel = Number.isFinite(style.level) ? style.level : null;
  if (fixedLevel !== null) {
    for (let i = 0; i < n; i++) smooth[i] = fixedLevel + freeboard;
  }

  // Cross-section rows: [offset, height, buffer, rgb] per station.
  // Ends taper to a point-ish width so a mapped stream head/tail does not
  // end in a blunt 5 m wall.
  const rows = [];
  let length = 0;
  for (let i = 0; i < n; i++) {
    const a = stations[Math.max(0, i - 1)];
    const b = stations[Math.min(n - 1, i + 1)];
    let dx = b[0] - a[0], dy = b[1] - a[1];
    const l = Math.hypot(dx, dy) || 1e-6;
    dx /= l; dy /= l;
    if (i > 0) length += Math.hypot(stations[i][0] - stations[i - 1][0],
                                    stations[i][1] - stations[i - 1][1]);
    const endTaper = Math.min(1, Math.min(i, n - 1 - i) / 2 + 0.25);
    const half = (width / 2) * endTaper;
    const bankHalf = half + bankWidth;
    const level = smooth[i] - freeboard;
    const [cx, cy] = stations[i];
    const at = (offset, h) => [cx - dy * offset, cy + dx * offset, h];
    const bankGroundL = groundHeight(cx + dy * bankHalf, cy - dx * bankHalf);
    const bankGroundR = groundHeight(cx - dy * bankHalf, cy + dx * bankHalf);
    // Outer bank sits on the real ground but never below the water edge,
    // so the channel always reads as cut into the valley, not floating.
    const bankL = Math.max(Number.isFinite(bankGroundL) ? bankGroundL : level,
                           level + 0.06);
    const bankR = Math.max(Number.isFinite(bankGroundR) ? bankGroundR : level,
                           level + 0.06);
    rows.push({
      bankL: at(-bankHalf, bankL),
      edgeL: at(-half, level),
      bed: at(0, level - depth),
      edgeR: at(half, level),
      bankR: at(bankHalf, bankR),
      level,
    });
  }

  for (let i = 0; i < n - 1; i++) {
    const r0 = rows[i], r1 = rows[i + 1];
    // Water surface: one flat-ish quad per station pair at the level.
    water.quad(r0.edgeL, r0.edgeR, r1.edgeR, r1.edgeL, waterRgb);
    // Bed under the surface (visible through the shallows / at low level).
    bank.quad(r0.edgeL, r0.bed, r1.bed, r1.edgeL, bedRgb);
    bank.quad(r0.bed, r0.edgeR, r1.edgeR, r1.bed, bedRgb);
    // Banks from water edge out to real ground.
    bank.quad(r0.bankL, r0.edgeL, r1.edgeL, r1.bankL, bankRgb);
    bank.quad(r0.edgeR, r0.bankR, r1.bankR, r1.edgeR, bankRgb);
  }
  return { stations: n, length, width };
}

// Ear-clipping triangulation of a simple ring (either winding). O(n^2)
// worst case; the largest ring shipped is the ~110-point Wheeler Lake
// shoreline, so this stays well inside the water build budget.
function triangulateRing(ring) {
  const pts = ring.slice();
  let area2 = 0;
  for (let i = 0; i < pts.length; i++) {
    const a = pts[i], b = pts[(i + 1) % pts.length];
    area2 += a[0] * b[1] - b[0] * a[1];
  }
  if (area2 < 0) pts.reverse(); // work counter-clockwise
  const cross = (a, b, c) =>
    (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]);
  const inTri = (p, a, b, c) =>
    cross(a, b, p) > 1e-9 && cross(b, c, p) > 1e-9 && cross(c, a, p) > 1e-9;
  const idx = pts.map((_, i) => i);
  const tris = [];
  let guard = pts.length * pts.length + 16;
  while (idx.length > 3 && guard-- > 0) {
    let clipped = false;
    for (let i = 0; i < idx.length; i++) {
      const ia = idx[(i + idx.length - 1) % idx.length];
      const ib = idx[i];
      const ic = idx[(i + 1) % idx.length];
      const a = pts[ia], b = pts[ib], c = pts[ic];
      if (cross(a, b, c) <= 1e-9) continue; // reflex or degenerate
      let ear = true;
      for (const j of idx) {
        if (j === ia || j === ib || j === ic) continue;
        if (inTri(pts[j], a, b, c)) { ear = false; break; }
      }
      if (!ear) continue;
      tris.push([a, b, c]);
      idx.splice(i, 1);
      clipped = true;
      break;
    }
    if (!clipped) break; // malformed ring: keep what we have, never hang
  }
  if (idx.length === 3) tris.push(idx.map(i => pts[i]));
  return tris;
}

function buildArea(record, style, groundHeight, water, bank) {
  const depth = Math.max(0.05, num(style.depth, 0.7));
  const bankWidth = Math.max(0.3, num(style.bankWidth, 2.2));
  const freeboard = Math.max(0, num(style.freeboard, 0.2));
  const waterRgb = hexRgb(style.waterColor, [0.22, 0.42, 0.5]);
  const bankRgb = hexRgb(style.bankColor, [0.37, 0.39, 0.28]);

  let ring = record.pts.slice();
  if (ring.length > 2
      && Math.hypot(ring[0][0] - ring[ring.length - 1][0],
                    ring[0][1] - ring[ring.length - 1][1]) < 2) {
    ring = ring.slice(0, -1);
  }
  if (ring.length < 3) return null;

  // One flat level for the whole pond: low percentile of shoreline ground
  // minus freeboard, so the surface sits in its basin instead of draping.
  // An absolute style.level (Wheeler Lake pool) wins over the shoreline.
  const shore = ring.map(([x, y]) => groundHeight(x, y))
    .filter(Number.isFinite).sort((a, b) => a - b);
  const base = shore.length ? shore[Math.floor(shore.length * 0.25)] : 0;
  const level = Number.isFinite(style.level) ? style.level : base - freeboard;

  // Triangulate the ring itself (ear clipping): a centroid fan floods
  // land wherever the shoreline is concave, which the Wheeler Lake arm
  // is. Rings here are simple (mapped shoreline, rect-clipped).
  for (const [a, b, c] of triangulateRing(ring)) {
    water.tri([a[0], a[1], level], [b[0], b[1], level],
              [c[0], c[1], level], waterRgb);
  }
  // Bank skirt: each shoreline edge pushed along its outward normal to
  // real ground, bed lip just under level. Outward is right of travel
  // for a clockwise ring (negative signed area), left otherwise.
  let area2 = 0;
  for (let i = 0; i < ring.length; i++) {
    const a = ring[i], b = ring[(i + 1) % ring.length];
    area2 += a[0] * b[1] - b[0] * a[1];
  }
  const side = area2 < 0 ? 1 : -1;
  for (let i = 0; i < ring.length; i++) {
    const a = ring[i], b = ring[(i + 1) % ring.length];
    const dx = b[0] - a[0], dy = b[1] - a[1];
    const l = Math.hypot(dx, dy) || 1e-6;
    const nx = side * dy / l, ny = -side * dx / l;
    const out = (p) => {
      const ox = p[0] + nx * bankWidth;
      const oy = p[1] + ny * bankWidth;
      const g = groundHeight(ox, oy);
      return [ox, oy, Math.max(Number.isFinite(g) ? g : level, level + 0.04)];
    };
    bank.quad([a[0], a[1], level - depth * 0.4], out(a), out(b),
              [b[0], b[1], level - depth * 0.4], bankRgb);
  }
  return { stations: ring.length, length: 0, width: 0, level };
}

// Build every record. Returns { water, bank, stats } where water/bank are
// { positions, colors, triangles } and stats is per-record evidence
// (id/name/class/stations/length/width) for probes and tests.
export function buildWaterGeometry(records, config, groundHeight) {
  const gh = typeof groundHeight === 'function' ? groundHeight : () => 0;
  const water = new Buffer();
  const bank = new Buffer();
  const stats = [];
  for (const record of normalizeWaterRecords(records)) {
    const style = resolveWaterStyle(record, config);
    if (style.enabled === false) {
      stats.push({ id: record.id, name: record.name, water: record.water,
                   kind: record.kind, skipped: 'disabled' });
      continue;
    }
    const before = water.triangles + bank.triangles;
    const built = record.kind === 'water_area'
      ? buildArea(record, style, gh, water, bank)
      : buildLine(record, style, gh, water, bank);
    stats.push({
      id: record.id, name: record.name, water: record.water, kind: record.kind,
      stations: built ? built.stations : 0,
      length: built ? Math.round(built.length) : 0,
      width: built ? built.width : 0,
      triangles: water.triangles + bank.triangles - before,
    });
  }
  return {
    water: { positions: water.positions, colors: water.colors, triangles: water.triangles },
    bank: { positions: bank.positions, colors: bank.colors, triangles: bank.triangles },
    stats,
  };
}
