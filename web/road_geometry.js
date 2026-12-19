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
  shoulder: 0.05, gravel: 0.07, asphalt: 0.11, sidewalk: 0.14, paint: 0.16,
};
