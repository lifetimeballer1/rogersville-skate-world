// Spatial layer for the Risk Map: simplified streets, player, claimed base,
// discovered POIs and the route target(s) on one north-up canvas.
//
// Pure and DOM-free (imports cleanly in Node): web/risk_map_ui.js owns the
// <canvas> element and tap/keyboard handling, web/game.js only hands over
// { roads, player, base } through a closure. World frame matches the rest of
// the game: metres, x east, y north (town.json / pois.json), heading `h` is
// the minimap convention (0 = north, clockwise). The place list in the UI is
// the fallback whenever this layer has no canvas or no street data.
//
// API:
//   simplifyPolyline(pts, epsilonM)        Douglas-Peucker, endpoints kept
//   streetTier(road)                       0 major .. 2 minor, -1 = skip
//   centroidOfPolygon(polygon_m)           {x,y} | null
//   buildSpatialModel(input)               bounds + simplified streets + markers
//   drawSpatialMap(g, model, w, h)         -> hit targets [{id,x,y,r}]
//   pickMarker(hits, x, y, maxPx)          nearest hit | null
//   runSpatialSelfCheck()                  assertion results for tests

export const RISK_COLORS = Object.freeze({
  1: '#9dcba5', 2: '#d8cf8a', 3: '#e8b45a', 4: '#e08a4a', 5: '#e05a4a',
});

const SKIP_HIGHWAYS = new Set(['path', 'footway', 'track', 'steps', 'cycleway']);
const MAJOR_HIGHWAYS = new Set(['trunk', 'primary', 'secondary']);
const MID_HIGHWAYS = new Set(['tertiary', 'unclassified', 'residential']);

function finitePt(p) {
  if (!p) return null;
  const x = Number(Array.isArray(p) ? p[0] : p.x);
  const y = Number(Array.isArray(p) ? p[1] : p.y);
  return Number.isFinite(x) && Number.isFinite(y) ? { x, y } : null;
}

export function streetTier(road) {
  if (!road || typeof road !== 'object') return -1;
  const hw = String(road.highway || '').toLowerCase();
  if (SKIP_HIGHWAYS.has(hw)) return -1;
  if (MAJOR_HIGHWAYS.has(hw)) return 0;
  if (MID_HIGHWAYS.has(hw) || !hw) return 1;
  return 2; // service / living_street / anything else: thinnest line
}

// Iterative Douglas-Peucker so long road polylines cannot blow the stack.
export function simplifyPolyline(pts, epsilonM = 4) {
  const clean = [];
  for (const p of Array.isArray(pts) ? pts : []) {
    const q = finitePt(p);
    if (!q) continue;
    const last = clean[clean.length - 1];
    if (!last || Math.hypot(q.x - last.x, q.y - last.y) > 0.01) clean.push(q);
  }
  if (clean.length <= 2) return clean;
  const eps = Math.max(0, Number(epsilonM) || 0);
  if (eps === 0) return clean;
  const keep = new Uint8Array(clean.length);
  keep[0] = 1;
  keep[clean.length - 1] = 1;
  const stack = [[0, clean.length - 1]];
  while (stack.length) {
    const [a, b] = stack.pop();
    if (b <= a + 1) continue;
    const ax = clean[a].x, ay = clean[a].y;
    const dx = clean[b].x - ax, dy = clean[b].y - ay;
    const len = Math.hypot(dx, dy);
    let worst = -1, worstD = eps;
    for (let i = a + 1; i < b; i++) {
      const d = len < 1e-9
        ? Math.hypot(clean[i].x - ax, clean[i].y - ay)
        : Math.abs(dy * clean[i].x - dx * clean[i].y + clean[b].x * ay - clean[b].y * ax) / len;
      if (d > worstD) { worstD = d; worst = i; }
    }
    if (worst > 0) {
      keep[worst] = 1;
      stack.push([a, worst], [worst, b]);
    }
  }
  return clean.filter((_, i) => keep[i]);
}

export function centroidOfPolygon(polygon) {
  const pts = (Array.isArray(polygon) ? polygon : []).map(finitePt).filter(Boolean);
  if (!pts.length) return null;
  let sx = 0, sy = 0;
  for (const p of pts) { sx += p.x; sy += p.y; }
  return { x: sx / pts.length, y: sy / pts.length };
}

function basePointOf(base) {
  if (!base || typeof base !== 'object') return null;
  const direct = finitePt(base);
  if (direct) return { ...direct, name: base.name || 'Base' };
  const c = centroidOfPolygon(base.polygon_m || base.polygon);
  return c ? { ...c, name: base.name || 'Base' } : null;
}

export function computeBounds(points, { padM = 90, minSpanM = 650 } = {}) {
  const pts = (Array.isArray(points) ? points : []).map(finitePt).filter(Boolean);
  if (!pts.length) return null;
  let minX = Infinity, maxX = -Infinity, minY = Infinity, maxY = -Infinity;
  for (const p of pts) {
    minX = Math.min(minX, p.x); maxX = Math.max(maxX, p.x);
    minY = Math.min(minY, p.y); maxY = Math.max(maxY, p.y);
  }
  const grow = (lo, hi) => {
    const span = Math.max(hi - lo, minSpanM);
    const mid = (lo + hi) / 2;
    return [mid - span / 2 - padM, mid + span / 2 + padM];
  };
  [minX, maxX] = grow(minX, maxX);
  [minY, maxY] = grow(minY, maxY);
  return { minX, maxX, minY, maxY };
}

// Aspect-preserving north-up projection into a w x h box with padding.
// Optional view { zoom, panX, panY } zooms around the canvas centre and pans
// in CSS pixels; omitted/identity keeps the original fitted projection.
export function makeProjection(bounds, w, h, padPx = 14, view = null) {
  const spanX = Math.max(1, bounds.maxX - bounds.minX);
  const spanY = Math.max(1, bounds.maxY - bounds.minY);
  const baseScale = Math.min((w - padPx * 2) / spanX, (h - padPx * 2) / spanY);
  const ox = w / 2 - ((bounds.minX + bounds.maxX) / 2) * baseScale;
  const oy = h / 2 + ((bounds.minY + bounds.maxY) / 2) * baseScale;
  const zoom = view && Number.isFinite(Number(view.zoom))
    ? Math.max(1, Math.min(8, Number(view.zoom))) : 1;
  const panX = view && Number.isFinite(Number(view.panX)) ? Number(view.panX) : 0;
  const panY = view && Number.isFinite(Number(view.panY)) ? Number(view.panY) : 0;
  const cx = w / 2, cy = h / 2;
  return {
    scale: baseScale * zoom, // px per metre
    x: (wx) => cx + (ox + wx * baseScale - cx) * zoom + panX,
    y: (wy) => cy + (oy - wy * baseScale - cy) * zoom + panY, // north up
  };
}

// Keep a zoomed/panned view over the map bounds: zoom 1..8, and pan clamped
// so the map edge cannot be dragged past the inner 8 px of the canvas.
export function clampView(bounds, w, h, view, padPx = 14) {
  const z = view && Number.isFinite(Number(view.zoom))
    ? Math.max(1, Math.min(8, Number(view.zoom))) : 1;
  if (!bounds || !(w > 0) || !(h > 0)) return { zoom: z, panX: 0, panY: 0 };
  const spanX = Math.max(1, bounds.maxX - bounds.minX);
  const spanY = Math.max(1, bounds.maxY - bounds.minY);
  const baseScale = Math.min((w - padPx * 2) / spanX, (h - padPx * 2) / spanY);
  const halfW = spanX * baseScale * z / 2;
  const halfH = spanY * baseScale * z / 2;
  const maxPanX = Math.max(0, halfW - (w / 2 - 8));
  const maxPanY = Math.max(0, halfH - (h / 2 - 8));
  const clampPan = (v, max) => {
    const n = Number.isFinite(Number(v)) ? Number(v) : 0;
    return Math.max(-max, Math.min(max, n));
  };
  return {
    zoom: z,
    panX: clampPan(view && view.panX, maxPanX),
    panY: clampPan(view && view.panY, maxPanY),
  };
}

export function niceScaleBar(scale, targetPx = 72) {
  if (!(scale > 0)) return { metres: 0, px: 0, label: '' };
  const steps = [25, 50, 100, 200, 250, 500, 1000, 2000, 5000];
  let best = steps[0];
  for (const s of steps) if (Math.abs(s * scale - targetPx) < Math.abs(best * scale - targetPx)) best = s;
  return {
    metres: best,
    px: best * scale,
    label: best >= 1000 ? (best / 1000) + ' km' : best + ' m',
  };
}

// input: { roads, pois, player:{x,y,h}, base, routeTargets:[id], selectedId }
// Only discovered POIs become markers. A route target the player picked from
// the list is still drawn (hollow, numbered) so the route reads end to end.
export function buildSpatialModel(input = {}) {
  const pois = Array.isArray(input.pois) ? input.pois : [];
  const byId = new Map(pois.filter((p) => p && p.id).map((p) => [p.id, p]));
  const player = finitePt(input.player);
  const heading = Number(input.player && input.player.h);
  const base = basePointOf(input.base);
  const routeTargets = (Array.isArray(input.routeTargets) ? input.routeTargets : [])
    .filter((id) => byId.has(id));
  const markers = pois
    .filter((p) => p && p.discovered && finitePt(p))
    .map((p) => ({
      id: p.id, name: p.name || p.id, x: Number(p.x), y: Number(p.y),
      risk: Math.max(1, Math.min(5, Math.round(Number(p.risk) || 1))),
      selected: p.id === input.selectedId,
      routeIndex: routeTargets.indexOf(p.id),
    }));
  const routePts = routeTargets
    .map((id, i) => {
      const p = byId.get(id);
      const pt = finitePt(p);
      return pt ? { id, name: p.name || id, ...pt, discovered: !!p.discovered, index: i } : null;
    })
    .filter(Boolean);

  const focus = [player, base, ...markers, ...routePts].filter(Boolean);
  const bounds = computeBounds(focus);
  if (!bounds) {
    return { bounds: null, streets: [], markers, routePts, player: null, base, heading: 0 };
  }

  // Simplify to roughly one pixel of error at the fitted scale, and only
  // keep streets that can touch the fitted window.
  const approxScale = 360 / Math.max(bounds.maxX - bounds.minX, bounds.maxY - bounds.minY);
  const eps = Math.max(2, Math.min(18, 1.2 / Math.max(approxScale, 1e-6)));
  const streets = [];
  for (const road of Array.isArray(input.roads) ? input.roads : []) {
    const tier = streetTier(road);
    if (tier < 0) continue;
    const raw = road.pts || road.points || road;
    if (!Array.isArray(raw) || raw.length < 2) continue;
    let touches = false;
    for (const p of raw) {
      const q = finitePt(p);
      if (q && q.x >= bounds.minX - 60 && q.x <= bounds.maxX + 60
        && q.y >= bounds.minY - 60 && q.y <= bounds.maxY + 60) { touches = true; break; }
    }
    if (!touches) continue;
    const pts = simplifyPolyline(raw, eps);
    if (pts.length >= 2) streets.push({ tier, name: road.name || '', pts });
  }
  streets.sort((a, b) => b.tier - a.tier); // minor first, majors on top
  return {
    bounds, streets, markers, routePts,
    player: player ? { ...player } : null,
    base,
    heading: Number.isFinite(heading) ? heading : 0,
    selectedId: input.selectedId || null,
  };
}

const STREET_STYLE = [
  { casing: 'rgba(16,20,20,.85)', fill: '#c9bfa4', width: 4.6 },
  { casing: 'rgba(16,20,20,.7)', fill: '#8f968c', width: 3.0 },
  { casing: 'rgba(16,20,20,.55)', fill: '#5d665f', width: 1.8 },
];

function label(g, text, x, y, color = 'rgba(242,231,207,.95)') {
  g.font = '600 10px system-ui, sans-serif';
  g.lineWidth = 3;
  g.strokeStyle = 'rgba(10,14,14,.85)';
  g.strokeText(text, x, y);
  g.fillStyle = color;
  g.fillText(text, x, y);
}

// Draws in CSS-pixel space; the caller scales the context for devicePixelRatio.
// Returns tap targets for discovered POI markers.
export function drawSpatialMap(g, model, w, h, view = null) {
  const hits = [];
  if (!g || !model || !model.bounds || !(w > 40) || !(h > 40)) return hits;
  const proj = makeProjection(model.bounds, w, h, 14, view);
  const X = proj.x, Y = proj.y;

  g.fillStyle = '#141c1a';
  g.fillRect(0, 0, w, h);

  g.lineCap = 'round';
  g.lineJoin = 'round';
  for (const pass of ['casing', 'fill']) {
    for (const s of model.streets) {
      const st = STREET_STYLE[s.tier] || STREET_STYLE[2];
      g.strokeStyle = st[pass];
      g.lineWidth = pass === 'casing' ? st.width + 1.6 : st.width;
      g.beginPath();
      g.moveTo(X(s.pts[0].x), Y(s.pts[0].y));
      for (let i = 1; i < s.pts.length; i++) g.lineTo(X(s.pts[i].x), Y(s.pts[i].y));
      g.stroke();
    }
  }

  // Route: dashed line player -> each target in order, numbered diamonds.
  if (model.routePts.length) {
    g.save();
    g.strokeStyle = '#ffb45e';
    g.lineWidth = 2.2;
    g.setLineDash([6, 5]);
    g.beginPath();
    const start = model.player || model.routePts[0];
    g.moveTo(X(start.x), Y(start.y));
    for (const p of model.routePts) g.lineTo(X(p.x), Y(p.y));
    g.stroke();
    g.restore();
    for (const p of model.routePts) {
      const x = X(p.x), y = Y(p.y), r = 9;
      g.beginPath();
      g.moveTo(x, y - r); g.lineTo(x + r, y); g.lineTo(x, y + r); g.lineTo(x - r, y);
      g.closePath();
      g.fillStyle = p.discovered ? 'rgba(184,92,43,.92)' : 'rgba(28,36,35,.92)';
      g.fill();
      g.lineWidth = 1.8;
      g.strokeStyle = '#ffb45e';
      g.stroke();
      g.fillStyle = '#fff6e8';
      g.font = '700 10px system-ui, sans-serif';
      g.textAlign = 'center';
      g.textBaseline = 'middle';
      g.fillText(p.discovered ? String(p.index + 1) : '?', x, y + 0.5);
      g.textAlign = 'left';
      g.textBaseline = 'alphabetic';
    }
  }

  // Discovered POIs, coloured by risk; selected gets a ring + name.
  for (const m of model.markers) {
    const x = X(m.x), y = Y(m.y);
    if (x < -16 || x > w + 16 || y < -16 || y > h + 16) continue;
    hits.push({ id: m.id, x, y, r: 14 });
    if (m.selected) {
      g.beginPath(); g.arc(x, y, 11, 0, Math.PI * 2);
      g.lineWidth = 2; g.strokeStyle = '#ffcf87'; g.stroke();
    }
    g.beginPath(); g.arc(x, y, m.selected ? 6 : 5, 0, Math.PI * 2);
    g.fillStyle = RISK_COLORS[m.risk] || RISK_COLORS[1];
    g.fill();
    g.lineWidth = 1.6; g.strokeStyle = 'rgba(10,14,14,.9)'; g.stroke();
    if (m.selected) label(g, m.name, Math.min(x + 10, w - 90), Math.max(12, y - 8));
  }

  // Claimed base: house glyph, always labelled (it is the way home).
  if (model.base) {
    const x = X(model.base.x), y = Y(model.base.y);
    g.beginPath();
    g.moveTo(x - 8, y + 1); g.lineTo(x, y - 9); g.lineTo(x + 8, y + 1);
    g.lineTo(x + 5.5, y + 1); g.lineTo(x + 5.5, y + 8); g.lineTo(x - 5.5, y + 8);
    g.lineTo(x - 5.5, y + 1); g.closePath();
    g.fillStyle = '#7ad7ff';
    g.fill();
    g.lineWidth = 1.6; g.strokeStyle = 'rgba(8,20,26,.9)'; g.stroke();
    label(g, 'Base', Math.min(x + 11, w - 36), Math.max(12, y + 3), '#bfe9ff');
  }

  // Player arrow (heading 0 = north, clockwise, as on the minimap).
  if (model.player) {
    const x = X(model.player.x), y = Y(model.player.y);
    g.save();
    g.translate(x, y);
    g.rotate(model.heading || 0);
    g.beginPath();
    g.moveTo(0, -11); g.lineTo(7, 8); g.lineTo(0, 3.5); g.lineTo(-7, 8);
    g.closePath();
    g.fillStyle = '#ffbe46';
    g.fill();
    g.lineWidth = 1.8; g.strokeStyle = 'rgba(20,14,0,.85)'; g.stroke();
    g.restore();
    g.beginPath(); g.arc(x, y, 2.2, 0, Math.PI * 2);
    g.fillStyle = '#fff6e8'; g.fill();
  }

  // North arrow + scale bar.
  g.fillStyle = 'rgba(242,231,207,.9)';
  g.font = '700 11px system-ui, sans-serif';
  g.fillText('N', w - 18, 16);
  g.beginPath();
  g.moveTo(w - 14, 20); g.lineTo(w - 10, 30); g.lineTo(w - 18, 30);
  g.closePath(); g.fill();
  const bar = niceScaleBar(proj.scale);
  if (bar.px > 12) {
    const bx = 12, by = h - 14;
    g.fillStyle = 'rgba(242,231,207,.9)';
    g.fillRect(bx, by, bar.px, 3);
    g.font = '600 10px system-ui, sans-serif';
    g.fillText(bar.label, bx, by - 5);
  }
  return hits;
}

export function pickMarker(hits, x, y, maxPx = 30) {
  let best = null, bestD = maxPx;
  for (const hit of Array.isArray(hits) ? hits : []) {
    const d = Math.hypot(Number(x) - hit.x, Number(y) - hit.y);
    if (d <= Math.max(bestD, hit.r || 0) && (best === null || d < bestD)) {
      best = hit; bestD = d;
    }
  }
  return best;
}

// Headless assertions shared by web/risk_map_spatial_test.html and Node.
export function runSpatialSelfCheck() {
  const results = [];
  const check = (name, ok) => results.push({ name, ok: !!ok });

  const straight = simplifyPolyline([[0, 0], [10, 0.2], [20, -0.2], [30, 0]], 1);
  check('simplify drops near-straight points, keeps endpoints',
    straight.length === 2 && straight[0].x === 0 && straight[1].x === 30);
  const bent = simplifyPolyline([[0, 0], [10, 12], [20, 0]], 1);
  check('simplify keeps a real bend', bent.length === 3);
  check('simplify tolerates junk', simplifyPolyline([null, ['a', 1], [5, 5]], 1).length === 1);

  check('street tiers: major/mid/minor/skip',
    streetTier({ highway: 'primary' }) === 0
    && streetTier({ highway: 'residential' }) === 1
    && streetTier({ highway: 'service' }) === 2
    && streetTier({ highway: 'footway' }) === -1);

  const c = centroidOfPolygon([[0, 0], [10, 0], [10, 10], [0, 10]]);
  check('polygon centroid', c && c.x === 5 && c.y === 5);
  check('centroid of nothing is null', centroidOfPolygon([]) === null);

  const model = buildSpatialModel({
    roads: [
      { highway: 'primary', name: 'Main', pts: [[0, 0], [500, 40], [1000, 0]] },
      { highway: 'footway', pts: [[0, 0], [100, 100]] },
      { highway: 'residential', pts: [[9000, 9000], [9500, 9000]] },
    ],
    pois: [
      { id: 'a', name: 'A', x: 300, y: 100, risk: 4, discovered: true },
      { id: 'b', name: 'B', x: 800, y: -100, risk: 2, discovered: false },
    ],
    player: { x: 0, y: 0, h: 0 },
    base: { polygon_m: [[-20, -20], [20, -20], [20, 20], [-20, 20]] },
    routeTargets: ['a', 'b', 'missing'],
    selectedId: 'a',
  });
  check('only discovered POIs are markers', model.markers.length === 1 && model.markers[0].id === 'a');
  check('route keeps known targets in order, drops unknown',
    model.routePts.length === 2 && model.routePts[1].id === 'b' && !model.routePts[1].discovered);
  check('base resolves from lot polygon', model.base && model.base.x === 0 && model.base.y === 0);
  check('footways skipped, far streets culled',
    model.streets.length === 1 && model.streets[0].tier === 0);
  check('bounds cover player, base and route target',
    model.bounds.minX <= 0 && model.bounds.maxX >= 800 && model.bounds.minY <= -100);

  const proj = makeProjection(model.bounds, 360, 270);
  check('projection is north-up', proj.y(100) < proj.y(-100) && proj.x(100) > proj.x(-100));
  check('scale bar is a round distance', [25, 50, 100, 200, 250, 500, 1000].includes(niceScaleBar(proj.scale).metres));

  // Fake 2d context: every draw call is recorded, nothing is rendered.
  const calls = [];
  const g = new Proxy({}, {
    get: (t, k) => (k in t ? t[k] : (...a) => { calls.push(k); }),
    set: (t, k, v) => { t[k] = v; return true; },
  });
  const hits = drawSpatialMap(g, model, 360, 270);
  check('draw returns a hit target per discovered marker', hits.length === 1 && hits[0].id === 'a');
  check('draw actually paints streets/markers', calls.includes('stroke') && calls.includes('arc') && calls.includes('fillText'));
  check('pickMarker finds the tap, misses far taps',
    pickMarker(hits, hits[0].x + 3, hits[0].y).id === 'a' && pickMarker(hits, -80, -80) === null);
  check('empty model draws nothing and does not throw',
    drawSpatialMap(g, buildSpatialModel({}), 360, 270).length === 0);

  return { ok: results.every((r) => r.ok), results };
}
