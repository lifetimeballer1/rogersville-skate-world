// Procedural road geometry helpers (phone town, no Blender map).
//
// Why this exists (played 2026-12-19): the procedural terrain mesh is a
// coarse grid (cells ~59x82 m over the full town extent) sampled from a
// 40 m DEM, while road ribbons draped on the DEM itself at +0.02 m. The
// terrain triangles deviate from the DEM by metres between nodes, so
// ~40% of Turner Lindsey near spawn was buried under the drawn ground —
// the player spawned on the centreline and stood on brown dirt, with a
// pale strip emerging in the distance. Roads must drape on
// max(DEM, drawn terrain triangle) so they are finished and visible
// from the first revealed frame, with no map swap to wait for.

// Densify a centreline so no segment exceeds maxStep metres: ribbon
// vertices then follow the ground instead of cutting through it.
export function densifyRoadPts(pts, maxStep = 6) {
  if (!pts || pts.length < 2) return pts ? pts.slice() : [];
  const out = [pts[0]];
  for (let i = 1; i < pts.length; i++) {
    const a = pts[i - 1], b = pts[i];
    const len = Math.hypot(b[0] - a[0], b[1] - a[1]);
    const n = Math.max(1, Math.ceil(len / maxStep));
    for (let k = 1; k <= n; k++) {
      const t = k / n;
      out.push([a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t]);
    }
  }
  return out;
}

// Height of the drawn terrain mesh at map (x, y), triangle-accurate for
// THREE.PlaneGeometry(w, d, segX, segY).rotateX(-PI/2) positioned at
// (cx, 0, -cy): vertex row j runs north->south (map y = cy + d/2 - j*dy),
// column i west->east. Cell triangles: (i,j),(i,j+1),(i+1,j) and
// (i,j+1),(i+1,j+1),(i+1,j). heights[j][i] are the node heights.
export function terrainTriangleHeight(grid, x, y) {
  const { cx, cy, w, d, segX, segY, heights } = grid;
  const dx = w / segX, dy = d / segY;
  let fx = (x - (cx - w / 2)) / dx;
  let fy = ((cy + d / 2) - y) / dy;
  fx = Math.max(0, Math.min(segX - 1e-6, fx));
  fy = Math.max(0, Math.min(segY - 1e-6, fy));
  const i = Math.floor(fx), j = Math.floor(fy);
  const tx = fx - i, ty = fy - j;
  const h00 = heights[j][i], h10 = heights[j][i + 1];
  const h01 = heights[j + 1][i], h11 = heights[j + 1][i + 1];
  if (tx + ty <= 1) return h00 + tx * (h10 - h00) + ty * (h01 - h00);
  return h11 + (1 - tx) * (h01 - h11) + (1 - ty) * (h10 - h11);
}

// Road surface/marking style by OSM highway class + built width.
// Residential streets (Turner Lindsey, 6.5 m) get the full finished
// treatment: dark asphalt, gravel shoulder, white edge lines, yellow
// centre dashes. Service/track/path stay gravel/dirt with no paint.
export function roadStyleFor(highway, width) {
  const hw = String(highway || '').toLowerCase();
  if (hw === 'service' || hw === 'track' || hw === 'path' || hw === 'footway') {
    return { surface: 'gravel', shoulder: false, edgeLines: false, centre: 'none' };
  }
  return {
    surface: 'asphalt',
    shoulder: true,
    edgeLines: width >= 5.5,
    centre: width >= 9 ? 'double-yellow' : (width >= 6 ? 'yellow-dashes' : 'none'),
  };
}

// Layer heights above max(DEM, drawn terrain). Shoulder below asphalt
// below paint, all clear of z-fighting at phone depth precision.
export const ROAD_LAYER_H = {
  apron: 0.008, shoulder: 0.018, gravel: 0.025, asphalt: 0.03, sidewalk: 0.05, paint: 0.045,
};

// Road surface sampler: the ONE ground height on a road. Roads drape on
// the drawn terrain (not max(DEM, terrain) — that floated the ribbon
// metres over the fields while the player stood on DEM and sank under
// the asphalt, phone screenshot 2026-12-19). Inside the asphalt the
// surface is drawn terrain + asphalt layer; across the shoulder it
// blends smoothly down to terrain + apron, so riding off-road has no
// step. Returns null off-road (caller uses drawn terrain height).
export function createRoadSurfaceSampler(roads, terrainHeight) {
  const CELL = 32;
  const grid = new Map();
  const segs = [];
  for (const r of roads || []) {
    const pts = densifyRoadPts(r.pts, 12);
    const half = (r.width || 6) / 2;
    const top = r.surface === 'gravel' ? ROAD_LAYER_H.gravel : ROAD_LAYER_H.asphalt;
    for (let i = 0; i < pts.length - 1; i++) {
      const seg = { ax: pts[i][0], ay: pts[i][1], bx: pts[i + 1][0], by: pts[i + 1][1], half, top };
      const idx = segs.length;
      segs.push(seg);
      const reach = half + 1.2;
      const x0 = Math.floor((Math.min(seg.ax, seg.bx) - reach) / CELL);
      const x1 = Math.floor((Math.max(seg.ax, seg.bx) + reach) / CELL);
      const y0 = Math.floor((Math.min(seg.ay, seg.by) - reach) / CELL);
      const y1 = Math.floor((Math.max(seg.ay, seg.by) + reach) / CELL);
      for (let gx = x0; gx <= x1; gx++) for (let gy = y0; gy <= y1; gy++) {
        const k = gx + ',' + gy;
        let arr = grid.get(k);
        if (!arr) { arr = []; grid.set(k, arr); }
        arr.push(idx);
      }
    }
  }
  function sample(x, y) {
    const arr = grid.get(Math.floor(x / CELL) + ',' + Math.floor(y / CELL));
    if (!arr) return null;
    let best = null; // smallest edge distance (dist - half)
    for (const idx of arr) {
      const s = segs[idx];
      const dx = s.bx - s.ax, dy = s.by - s.ay;
      const len2 = dx * dx + dy * dy || 1e-9;
      let t = ((x - s.ax) * dx + (y - s.ay) * dy) / len2;
      t = Math.max(0, Math.min(1, t));
      const dist = Math.hypot(x - (s.ax + dx * t), y - (s.ay + dy * t));
      const edge = dist - s.half;
      if (!best || edge < best.edge) best = { edge, top: s.top };
    }
    if (!best || best.edge > 0.9) return null;
    const terrain = terrainHeight(x, y);
    if (best.edge <= 0) return terrain + best.top;
    // Shoulder blend: smoothstep from asphalt top to apron at +0.9 m.
    const t = best.edge / 0.9;
    const k = t * t * (3 - 2 * t);
    return terrain + best.top + (ROAD_LAYER_H.apron - best.top) * k;
  }
  return { sample, segments: segs.length };
}
