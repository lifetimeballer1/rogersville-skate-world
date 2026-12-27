// Rogersville 100 years after collapse — slice 4: canopy light/fog.
// Dappled shade pools fake canopy shadow on phones, where the sun casts
// no shadow map; canopyAt() reports real mature-tree density around a
// point so the grade can go greener and dimmer under the trees. Shade
// cap is funded by litter/brush/grass trims — phone census stays
// at/below slice 2. Shade fix (in-game dawn frame, 2026-12-19): pools
// were opaque ~9 m dark ellipses on the roof mesh and read as hard
// bands across the asphalt, so they are now smaller feathered-alpha
// discs on their own transparent mesh (+1 draw call, same 24 tris per
// pool), kept out of the driving line, and canopy greens are lifted so
// trees read green at dawn instead of near-black silhouettes.
// Slice 1: forest + overgrowth.
// Slice 3: debris / leaf litter / grass through asphalt. Litter reuses
// the flat roof-lobe mesh with a brown instance tint, fallen branches
// reuse the log mesh at small scale, rubble reuses the moss mesh laid
// flat and greyed, crack grass joins the grass pool and road-edge moss
// joins the moss pool — so still 10 draw calls, and phone caps were
// rebalanced (brush/vine/sapling trimmed) to keep the worst-case phone
// census at/below slice 2 (80,766 vs 80,780 tris). Crack grass and
// edge moss sit on the shoulder band only (S4: >= 0.6 m outside the
// painted white line, >= 1.7 m from the centreline, never in the lane);
// litter stays out of the road centre; debris/rubble keep
// off the asphalt, off the 1295/1205 lots and out of doorways' way.
// Visual only, no collision, deterministic per tile (own rng stream).
// Slice 2: buildings/cars reclaim — thicker vines, moss on walls, sagging
// green roof caps + roof moss, grass at foundations / around parked cars /
// sign bases, vines on signs and car flanks. Same instanced system, +3
// draw calls (moss, roof, grass; car/sign vines reuse the vine mesh), no
// preloads or textures. Road-facing walls (where doors are) get no moss
// or extra vine and only low grass, so entrances stay readable; the
// 1295/1205 lots keep clear of roof/moss dressing.
//
// Mature canopy trees, saplings in cracks/yards/driveway edges, brush on
// road shoulders and vine lobes climbing building walls. Procedural,
// instanced (7 draw calls), deterministic per 40 m world tile so the same
// forest grows town-wide wherever the player goes; the active set is the
// nearest prefix per quality tier and recenters as the player moves.
// Visual only: no collision, trunks keep off the asphalt and off the
// 1295/1205 lots so routes stay readable and unblocked.
import * as THREE from 'three';
import { extractNatureParts } from './nature_glb_swap.js';
import { bough, canopyMaterial } from './painted_canopy.js';
import { STORY_CLEARINGS } from './story_state.js';

// Wilder pass: ~2.3x the instances of slice 1 at the same phone tri
// census, paid for by cheaper geometry (octahedron canopy lobes, 8-tri
// open trunks) instead of more triangles.
export const OVERGROWTH_TIERS = {
  mature: [282, 527, 828],
  sapling: [338, 623, 979],
  brush: [405, 760, 1230],
  vine: [165, 305, 495],
  log: [62, 115, 186],
  snag: [52, 95, 156],
  // Slice 2 reclaim (phone caps; measured census in overgrowth_test).
  // Slice 3 raised moss/grass caps for road-edge moss + crack grass and
  // trimmed brush/vine/sapling/mature to fund litter/debris/rubble.
  moss: [225, 416, 675],
  roof: [138, 248, 396],
  grass: [420, 775, 1215],
  // Slice 3 debris tiers (drawn on roof/log/moss meshes respectively).
  litter: [110, 205, 325],
  // Slice 4 shade pools (own transparent feathered-disc mesh).
  shade: [140, 260, 420],
  debris: [45, 83, 132],
  rubble: [60, 111, 176],
};
const TILE = 40;
const RECENTER_M = 35;
const COLLECT_R = 320;
const ROAD_WIDTH = {
  motorway: 14, trunk: 12, primary: 11, secondary: 9, tertiary: 7.5,
  residential: 6.5, living_street: 5, service: 4, unclassified: 6,
  track: 3.5, path: 2.5, footway: 2,
};
// Lots that must stay usable: spawn 1295, claimable base 1205, and the
// opening-story meeting pads (trap, town square, transmitter, Last Stop).
const KEEP_CLEAR = [
  { x: 26, y: -630, mature: 13, brush: 5 },
  { x: 154, y: -683, mature: 18, brush: 7 },
  ...STORY_CLEARINGS,
];
// Wave E: the downtown strip reads as a town street, not a forest tunnel.
// Thin the roadside canopy inside the downtown core so the Layout A
// storefronts, self-storage and apartment blocks stay in view.
const DOWNTOWN_CORE = Object.freeze({ x: 2279, y: -3050, r: 230, fade: 90 });
function downtownThin(x, y) {
  const d = Math.hypot(x - DOWNTOWN_CORE.x, y - DOWNTOWN_CORE.y);
  if (d >= DOWNTOWN_CORE.r + DOWNTOWN_CORE.fade) return 0;
  return d <= DOWNTOWN_CORE.r ? 1 : 1 - (d - DOWNTOWN_CORE.r) / DOWNTOWN_CORE.fade;
}

const clamp = (v, lo, hi) => Math.min(hi, Math.max(lo, v));
function mulberry32(seed) {
  let a = seed >>> 0;
  return function random() {
    a = (a + 0x6D2B79F5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
function hash2(ix, iy, salt) {
  let h = (0x9e3779b9 ^ salt) >>> 0;
  h = Math.imul(h ^ (ix | 0), 0x85ebca6b) >>> 0;
  h = Math.imul(h ^ (iy | 0), 0xc2b2ae35) >>> 0;
  h ^= h >>> 16;
  return (h >>> 0) / 4294967296;
}
// Smooth value noise for forest patches: dense groves, thinner clearings.
function patchNoise(x, y) {
  const s = 1 / 90;
  const ix = Math.floor(x * s), iy = Math.floor(y * s);
  const fx = x * s - ix, fy = y * s - iy;
  const sx = fx * fx * (3 - 2 * fx), sy = fy * fy * (3 - 2 * fy);
  const a = hash2(ix, iy, 11), b = hash2(ix + 1, iy, 11);
  const c = hash2(ix, iy + 1, 11), d = hash2(ix + 1, iy + 1, 11);
  return a + (b - a) * sx + (c - a) * sy + (a - b - c + d) * sx * sy;
}
function distSeg(px, py, ax, ay, bx, by) {
  const dx = bx - ax, dy = by - ay;
  const len2 = dx * dx + dy * dy;
  let t = len2 < 1e-9 ? 0 : ((px - ax) * dx + (py - ay) * dy) / len2;
  t = clamp(t, 0, 1);
  return Math.hypot(px - (ax + dx * t), py - (ay + dy * t));
}
function pointInPoly(x, y, pts) {
  let inside = false;
  for (let i = 0, j = pts.length - 1; i < pts.length; j = i++) {
    const xi = pts[i][0], yi = pts[i][1], xj = pts[j][0], yj = pts[j][1];
    if (((yi > y) !== (yj > y)) && x < (xj - xi) * (y - yi) / ((yj - yi) || 1e-12) + xi) inside = !inside;
  }
  return inside;
}

function addColor(geo, color) {
  const c = new THREE.Color(color);
  const n = geo.getAttribute('position').count;
  const arr = new Float32Array(n * 3);
  for (let i = 0; i < n; i++) { arr[i * 3] = c.r; arr[i * 3 + 1] = c.g; arr[i * 3 + 2] = c.b; }
  geo.setAttribute('color', new THREE.BufferAttribute(arr, 3));
  return geo;
}
function merge(geoms) {
  const uv = geoms.some(g => g.userData.bough) ? [] : null;
  const pos = [], nor = [], col = [];
  for (const g of geoms) {
    const src = g.index ? g.toNonIndexed() : g;
    const p = src.getAttribute('position'), n = src.getAttribute('normal'), c = src.getAttribute('color');
    const leaves = g.userData.bough ? src.getAttribute('uv') : null;
    for (let i = 0; i < p.count; i++) {
      if (uv) uv.push(leaves ? leaves.getX(i) : 0.75, leaves ? leaves.getY(i) : 0.25);
      pos.push(p.getX(i), p.getY(i), p.getZ(i));
      nor.push(n ? n.getX(i) : 0, n ? n.getY(i) : 1, n ? n.getZ(i) : 0);
      col.push(c ? c.getX(i) : 1, c ? c.getY(i) : 1, c ? c.getZ(i) : 1);
    }
    if (src !== g) src.dispose();
    g.dispose();
  }
  const out = new THREE.BufferGeometry();
  out.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  out.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3));
  out.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
  if (uv) out.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  out.computeBoundingSphere();
  return out;
}
function lobe(x, y, z, r, color, sy = 0.82) {
  // Octahedron lobe: 8 tris vs 20 for an icosahedron. Rotated off-axis so
  // the silhouette reads as a broken canopy mass, not a diamond.
  const g = new THREE.OctahedronGeometry(r, 0);
  g.scale(1.18, sy, 1.18);
  g.rotateY(0.6); g.rotateZ(0.18);
  g.translate(x, y, z);
  return addColor(g, color);
}
function trunk(h, r0, r1, lean = 0) {
  const g = new THREE.CylinderGeometry(r1, r0, h, 4, 1, true);
  g.translate(0, h / 2, 0);
  if (lean) g.rotateZ(lean);
  return addColor(g, '#5a4630');
}
// Mature century tree: ~11 m, broad layered canopy that can overhang roads.
// Greens lifted ~30% from slice 1: at dawn exposure the old palette
// crushed to near-black silhouettes in the in-game frame.
function matureGeometry(variant, lobe) {
  const greens = variant ? ['#47573b', '#556648', '#3f4e36'] : ['#4c5c3e', '#5a6c4a', '#44533a'];
  const geoms = [trunk(6.8, 0.4, 0.18, variant ? 0.09 : -0.07)];
  const branch = new THREE.CylinderGeometry(0.07, 0.14, 3.6, 4, 1, true);
  branch.translate(0, 1.6, 0); branch.rotateZ(0.7); branch.translate(0.4, 5.2, 0);
  geoms.push(addColor(branch, '#5a4630'));
  geoms.push(lobe(0, 8.8, 0, 3.5, greens[0]));
  geoms.push(lobe(2.3, 7.5, 0.8, 2.4, greens[1]));
  geoms.push(lobe(-2.2, 7.8, -0.7, 2.3, greens[2]));
  geoms.push(lobe(0.4, 10.6, -0.4, 2.2, greens[1]));
  geoms.push(lobe(variant ? -0.7 : 0.9, 6.4, 1.7, 1.8, greens[0]));
  geoms.push(lobe(variant ? 1.4 : -1.5, 6.1, -1.6, 1.6, greens[2]));
  return merge(geoms);
}
function saplingGeometry(lobe) {
  return merge([
    trunk(2.2, 0.07, 0.035, 0.06),
    lobe(0.15, 2.7, 0, 0.85, '#5a6c4a'),
    lobe(-0.45, 2.15, 0.25, 0.55, '#4f6040'),
    lobe(0.55, 2.3, -0.2, 0.5, '#647650'),
  ]);
}
function brushGeometry(lobe) {
  return merge([
    lobe(0, 0.55, 0, 0.85, '#4c5c3e'),
    lobe(0.65, 0.42, 0.3, 0.58, '#566848'),
    lobe(-0.6, 0.4, -0.25, 0.52, '#445338'),
    lobe(0.1, 0.95, -0.35, 0.5, '#5e704c'),
  ]);
}
// Vine curtain: flattened lobes stacked, placed against building walls.
function vineGeometry() {
  // Refined: small flat lobes hugging the wall (was burying houses in
  // huge circles); density comes from more patches, not bigger lobes.
  const geoms = [];
  const cols = ['#48583c', '#526446', '#3e4d35', '#5c6e4c'];
  for (let i = 0; i < 6; i++) {
    const g = new THREE.OctahedronGeometry(0.58 - i * 0.04, 0);
    g.scale(1.05, 1.1, 0.26);
    g.translate((i % 2 ? 0.22 : -0.2), 0.45 + i * 0.62, 0);
    geoms.push(addColor(g, cols[i % 4]));
  }
  const tendril = new THREE.OctahedronGeometry(0.3, 0);
  tendril.scale(0.6, 1.8, 0.25);
  tendril.translate(0.55, 1.1, 0.05);
  geoms.push(addColor(tendril, '#3e4d35'));
  return merge(geoms);
}
// Moss patch: two flattened lobes hugging a wall (16 tris).
function mossGeometry() {
  const geoms = [];
  const a = new THREE.OctahedronGeometry(0.6, 0);
  a.scale(1.4, 0.8, 0.12); a.translate(0, 0, 0);
  geoms.push(addColor(a, '#5c6e4c'));
  const b = new THREE.OctahedronGeometry(0.42, 0);
  b.scale(1.25, 0.75, 0.12); b.translate(0.55, -0.28, 0.02);
  geoms.push(addColor(b, '#4e5e40'));
  return merge(geoms);
}
// Sagging green roof cap: three flattened lobes, centre dipped (24 tris).
// Scaled per instance to a fraction of the footprint; small scales read
// as roof moss patches.
function roofGeometry() {
  const geoms = [];
  const c = new THREE.OctahedronGeometry(1, 0);
  c.scale(1, 0.1, 1); c.translate(0, -0.06, 0);
  geoms.push(addColor(c, '#526446'));
  const l = new THREE.OctahedronGeometry(0.72, 0);
  l.scale(1, 0.11, 1); l.translate(-0.8, 0.03, 0.2);
  geoms.push(addColor(l, '#5c6e4c'));
  const r = new THREE.OctahedronGeometry(0.66, 0);
  r.scale(1, 0.11, 1); r.translate(0.85, 0.01, -0.25);
  geoms.push(addColor(r, '#4a5a3e'));
  return merge(geoms);
}
// Grass tuft: three open cones + a low lobe (20 tris), knee-high max.
function grassGeometry() {
  const geoms = [];
  for (const [x, z, tilt] of [[-0.28, 0.1, 0.35], [0.05, -0.15, -0.2], [0.32, 0.18, 0.5]]) {
    const g = new THREE.ConeGeometry(0.24, 0.72, 4, 1, true);
    g.translate(0, 0.34, 0); g.rotateZ(tilt); g.translate(x, 0, z);
    geoms.push(addColor(g, '#66784f'));
  }
  geoms.push(lobe(0, 0.16, 0, 0.42, '#586a48', 0.55));
  return merge(geoms);
}
// Fallen century log: mossy trunk on the ground, stub branches up.
function logGeometry() {
  const geoms = [];
  const body = new THREE.CylinderGeometry(0.3, 0.42, 5.6, 5, 1, true);
  body.rotateZ(Math.PI / 2 - 0.04); body.translate(0, 0.34, 0);
  geoms.push(addColor(body, '#54432e'));
  for (const [x, rz] of [[-1.6, 0.8], [0.4, -0.7], [1.9, 0.9]]) {
    const stub = new THREE.CylinderGeometry(0.04, 0.09, 1.3, 4, 1, true);
    stub.translate(0, 0.65, 0); stub.rotateZ(rz); stub.translate(x, 0.45, 0.1);
    geoms.push(addColor(stub, '#4a3826'));
  }
  geoms.push(lobe(-0.8, 0.55, 0.25, 0.85, '#4e5e40', 0.5));
  geoms.push(lobe(1.4, 0.5, -0.2, 0.7, '#586a48', 0.5));
  return merge(geoms);
}
// Dead snag: bare grey trunk, broken crown, no leaves — a century of rot.
function snagGeometry() {
  const geoms = [];
  const body = new THREE.CylinderGeometry(0.09, 0.34, 7.6, 4, 1, true);
  body.translate(0, 3.8, 0); body.rotateZ(0.06);
  geoms.push(addColor(body, '#6b6257'));
  for (const [y, rz, len] of [[4.6, 0.95, 2.2], [5.8, -0.85, 1.8], [6.7, 0.7, 1.3]]) {
    const br = new THREE.CylinderGeometry(0.03, 0.08, len, 4, 1, true);
    br.translate(0, len / 2, 0); br.rotateZ(rz); br.translate(0, y, 0);
    geoms.push(addColor(br, '#5d554b'));
  }
  geoms.push(lobe(0.5, 0.4, 0.3, 0.65, '#48583c', 0.6));
  return merge(geoms);
}
// Shade pool: flat octagon disc (24 tris, same as the old roof-mesh
// pool) with RGBA vertex colours — alpha feathers to zero at the rim
// so overlapping pools read as dappled shadow, not hard-edged bands.
// Drawn with a transparent basic material; instance colour only
// varies the tint slightly.
function shadeGeometry() {
  const SEG = 8, pos = [], nor = [], col = [];
  const ring = (r, a) => {
    const pts = [];
    for (let i = 0; i < SEG; i++) {
      const t = (i / SEG) * Math.PI * 2;
      pts.push([Math.cos(t) * r, 0, Math.sin(t) * r, a]);
    }
    return pts;
  };
  const mid = ring(0.55, 0.34), rim = ring(1, 0);
  const vert = ([x, y, z, a]) => {
    pos.push(x, y, z); nor.push(0, 1, 0);
    col.push(0.10, 0.16, 0.09, a);
  };
  for (let i = 0; i < SEG; i++) {
    const j = (i + 1) % SEG;
    vert([0, 0, 0, 0.52]); vert(mid[j]); vert(mid[i]);
    vert(mid[i]); vert(mid[j]); vert(rim[j]);
    vert(mid[i]); vert(rim[j]); vert(rim[i]);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3));
  g.setAttribute('color', new THREE.Float32BufferAttribute(col, 4));
  g.computeBoundingSphere();
  return g;
}
function triCount(geo) {
  const p = geo.getAttribute('position');
  return Math.round((geo.index ? geo.index.count : p.count) / 3);
}

export function createOvergrowth({ scene, town, roadShade = null, groundHeight, quality = 1, seed = 1919, placement = null } = {}) {
  const group = new THREE.Group();
  group.name = 'overgrowth-century';
  const roads = (town && town.roads) || [];
  const buildings = (town && town.buildings) || [];
  const buildingPts = buildings.map(r => (Array.isArray(r) ? r : r && r.pts))
    .filter(p => Array.isArray(p) && p.length >= 3);
  const buildingBB = (town && town.buildingBB) || buildingPts.map(pts => {
    let a = [Infinity, -Infinity, Infinity, -Infinity];
    for (const [x, y] of pts) { a[0] = Math.min(a[0], x); a[1] = Math.max(a[1], x); a[2] = Math.min(a[2], y); a[3] = Math.max(a[3], y); }
    return a;
  });
  const water = (town && town.water) || [];
  const focus0 = (town && town.spawn) || { x: 26, y: -630 };
  let currentQuality = clamp(Math.round(quality), 0, 2);
  let disposed = false;
  const heightAt = (x, y) => {
    try { const h = groundHeight ? groundHeight(x, y) : 0; return Number.isFinite(h) ? h : 0; }
    catch { return 0; }
  };

  // Spatial grids for roads/buildings (segment/bbox lists per 32 m cell).
  const CELL = 32;
  const roadCells = new Map(), bldCells = new Map();
  const put = (map, minx, maxx, miny, maxy, item) => {
    for (let ix = Math.floor(minx / CELL); ix <= Math.floor(maxx / CELL); ix++)
      for (let iy = Math.floor(miny / CELL); iy <= Math.floor(maxy / CELL); iy++) {
        const k = ix + ',' + iy;
        if (!map.has(k)) map.set(k, []);
        map.get(k).push(item);
      }
  };
  for (const road of roads) {
    const pts = road && road.pts;
    if (!Array.isArray(pts) || pts.length < 2) continue;
    const width = ROAD_WIDTH[road.highway] || 6.5;
    for (let j = 0; j < pts.length - 1; j++) {
      const seg = { ax: pts[j][0], ay: pts[j][1], bx: pts[j + 1][0], by: pts[j + 1][1], width };
      const pad = width / 2 + 16;
      put(roadCells, Math.min(seg.ax, seg.bx) - pad, Math.max(seg.ax, seg.bx) + pad,
        Math.min(seg.ay, seg.by) - pad, Math.max(seg.ay, seg.by) + pad, seg);
    }
  }
  buildingBB.forEach((bb, i) => { if (bb && bb.length >= 4) put(bldCells, bb[0] - 8, bb[1] + 8, bb[2] - 8, bb[3] + 8, i); });
  const near = (map, x, y) => map.get(Math.floor(x / CELL) + ',' + Math.floor(y / CELL)) || [];

  function roadEdgeGap(x, y) {
    let gap = Infinity;
    for (const s of near(roadCells, x, y)) {
      const g = distSeg(x, y, s.ax, s.ay, s.bx, s.by) - s.width / 2;
      if (g < gap) gap = g;
    }
    return gap;
  }
  function buildingGap(x, y) {
    let gap = Infinity;
    for (const i of near(bldCells, x, y)) {
      const bb = buildingBB[i];
      const dx = Math.max(bb[0] - x, 0, x - bb[1]);
      const dy = Math.max(bb[2] - y, 0, y - bb[3]);
      const g = (dx === 0 && dy === 0) ? -1 : Math.hypot(dx, dy);
      if (g < gap) gap = g;
    }
    return gap;
  }
  function inWater(x, y) {
    for (const rec of water) {
      const line = Array.isArray(rec) ? rec : rec && rec.pts;
      if (!Array.isArray(line) || line.length < 2) continue;
      if (rec && rec.kind === 'water_area') { if (pointInPoly(x, y, line)) return true; continue; }
      const clear = rec && rec.water === 'river' ? 8 : 3.5;
      for (let i = 0; i < line.length - 1; i++)
        if (distSeg(x, y, line[i][0], line[i][1], line[i + 1][0], line[i + 1][1]) < clear) return true;
    }
    return false;
  }
  function lotClear(x, y, kind) {
    for (const lot of KEEP_CLEAR) {
      const r = kind === 'mature' ? lot.mature : lot.brush;
      if (Math.hypot(x - lot.x, y - lot.y) < r) return false;
    }
    return true;
  }

  // Parked cars / street signs for reclaim dressing (placement.json raw
  // or sanitized shape). Optional and late-arriving: setPlacement()
  // re-indexes and rebuilds; without it buildings still get dressed.
  let placementTiles = new Map();
  function indexPlacement(data) {
    placementTiles = new Map();
    if (!data) return;
    const cars = data.parked_cars || data.cars || [];
    const signs = data.street_signs || data.signs || [];
    const putT = (x, y, item) => {
      const k = Math.floor(x / TILE) + ',' + Math.floor(y / TILE);
      if (!placementTiles.has(k)) placementTiles.set(k, []);
      placementTiles.get(k).push(item);
    };
    for (const c of cars) {
      const a = c && c.anchor;
      if (Array.isArray(a) && Number.isFinite(a[0]) && Number.isFinite(a[1]))
        putT(a[0], a[1], { kind: 'car', x: a[0], y: a[1], heading: (c.heading_deg || 0) * Math.PI / 180 });
    }
    for (const sg of signs) {
      const a = sg && sg.anchor;
      if (Array.isArray(a) && Number.isFinite(a[0]) && Number.isFinite(a[1]))
        putT(a[0], a[1], { kind: 'sign', x: a[0], y: a[1], heading: 0 });
    }
  }
  indexPlacement(placement);

  // Deterministic candidates per tile, independent of focus.
  const tileCache = new Map();
  function tileItems(ix, iy) {
    const key = ix + ',' + iy;
    if (tileCache.has(key)) return tileCache.get(key);
    const rng = mulberry32((seed ^ Math.imul(ix | 0, 0x85ebca6b) ^ Math.imul(iy | 0, 0xc2b2ae35)) >>> 0);
    const out = { mature: [], sapling: [], brush: [], vine: [], log: [], snag: [], moss: [], roof: [], grass: [], litter: [], debris: [], rubble: [] };
    const attempt = (kind, n, accept) => {
      for (let i = 0; i < n; i++) {
        const x = (ix + rng()) * TILE, y = (iy + rng()) * TILE;
        const scaleR = rng(), yaw = rng() * Math.PI * 2, tint = rng();
        const patch = patchNoise(x, y);
        if (rng() > accept(patch)) continue;
        const rg = roadEdgeGap(x, y), bg = buildingGap(x, y);
        const thin = downtownThin(x, y);
        if (kind === 'mature' && (rg < 1.6 || bg < 2.6)) continue;
        if (kind === 'sapling' && (rg < 0.2 || bg < 0.5)) continue;
        if (kind === 'brush' && (rg < 0.1 || bg < 0.3)) continue;
        if (kind === 'log' && (rg < 0.5 || bg < 1.2)) continue;
        if (kind === 'snag' && (rg < 1.8 || bg < 2.2)) continue;
        if (!lotClear(x, y, kind) || inWater(x, y)) continue;
        const h = heightAt(x, y);
        if (Math.abs(heightAt(x + 2, y) - h) > 1.6 || Math.abs(heightAt(x, y + 2) - h) > 1.6) continue;
        // Saplings favour cracks: road edges, driveway/yard margins near walls.
        let boost = 1;
        // Road-edge mature trees are the canopy tunnel: favour them.
        if (kind === 'mature') boost = rg < 10 ? 1 : 0.62;
        if (kind === 'sapling') boost = (rg < 2.6 || (bg > 0.5 && bg < 8)) ? 1 : 0.45;
        if (kind === 'brush') boost = rg < 4 ? 1 : 0.7;
        // Wave E downtown thinning: fewer mature/sapling/brush in the core,
        // and no mature trunk on the sidewalk or against a storefront wall.
        // The boost draw still runs so the tile rng stream stays identical.
        if (thin > 0) {
          if (kind === 'mature') {
            boost *= 1 - 0.62 * thin;
            if (thin > 0.5 && (rg < 3.4 || bg < 6)) boost = 0;
          } else if (kind === 'sapling') boost *= 1 - 0.45 * thin;
          else if (kind === 'brush') boost *= 1 - 0.4 * thin;
        }
        if (rng() > boost) continue;
        out[kind].push({ x, y, wy: h - 0.05, yaw, scaleR, tint });
      }
    };
    attempt('mature', 36, p => 0.45 + p * 0.55);
    attempt('sapling', 50, p => 0.5 + p * 0.5);
    attempt('brush', 72, p => 0.55 + p * 0.45);
    attempt('log', 7, p => 0.35 + p * 0.65);
    attempt('snag', 6, p => 0.3 + p * 0.7);
    // Vines on building walls inside this tile.
    for (const i of near(bldCells, (ix + 0.5) * TILE, (iy + 0.5) * TILE)) {
      const pts = buildingPts[i];
      if (!pts) continue;
      // Door side = wall nearest a road: vines thin there so entrances
      // stay readable under the thicker slice-2 curtains.
      let frontSeg = -1, frontGap = Infinity;
      for (let j = 0; j < pts.length; j++) {
        const a = pts[j], b = pts[(j + 1) % pts.length];
        const g = roadEdgeGap((a[0] + b[0]) / 2, (a[1] + b[1]) / 2);
        if (g < frontGap) { frontGap = g; frontSeg = j; }
      }
      for (let j = 0; j < pts.length; j++) {
        const a = pts[j], b = pts[(j + 1) % pts.length];
        const len = Math.hypot(b[0] - a[0], b[1] - a[1]);
        if (len < 3) continue;
        for (let d = 0.9; d < len; d += 1.6) {
          const t = d / len;
          const x = a[0] + (b[0] - a[0]) * t, y = a[1] + (b[1] - a[1]) * t;
          if (Math.floor(x / TILE) !== ix || Math.floor(y / TILE) !== iy) continue;
          if (rng() > (j === frontSeg ? 0.22 : 0.85) || roadEdgeGap(x, y) < 0.4) continue;
          const yaw = Math.atan2(-(b[1] - a[1]), b[0] - a[0]);
          out.vine.push({ x, y, wy: heightAt(x, y) - 0.03, yaw, scaleR: rng(), tint: rng() });
        }
      }
    }
    // --- Slice 2 reclaim, separate rng stream so slice-1 placement is
    // unchanged. Buildings: moss + foundation grass per wall, sagging
    // roof cap + roof moss per footprint. Road-facing wall = door side:
    // no moss there, grass stays low. ---
    const rng2 = mulberry32(((seed ^ 0x5eed2) ^ Math.imul(ix | 0, 0x85ebca6b) ^ Math.imul(iy | 0, 0xc2b2ae35)) >>> 0);
    const inTile = (x, y) => Math.floor(x / TILE) === ix && Math.floor(y / TILE) === iy;
    for (const i of near(bldCells, (ix + 0.5) * TILE, (iy + 0.5) * TILE)) {
      const pts = buildingPts[i];
      if (!pts) continue;
      let cx = 0, cy = 0;
      for (const p of pts) { cx += p[0]; cy += p[1]; }
      cx /= pts.length; cy /= pts.length;
      const bb = buildingBB[i];
      const area = bb ? Math.max(0, (bb[1] - bb[0]) * (bb[3] - bb[2])) : 0;
      const lotD = Math.min(...KEEP_CLEAR.map(l => Math.hypot(cx - l.x, cy - l.y)));
      // Roof cap + patches, generated once from the centroid tile.
      if (inTile(cx, cy) && area > 35 && lotD > 18) {
        const roofH = 3.1 + Math.min(2.6, Math.sqrt(area) * 0.09) + rng2() * 0.5;
        const gy = heightAt(cx, cy);
        if (rng2() < 0.65) {
          out.roof.push({
            x: cx, y: cy, wy: gy + roofH, yaw: rng2() * 0.6 - 0.3,
            scaleR: rng2(), tint: rng2(),
            sx: Math.sqrt(area) * 0.17, sy: 0.8 + rng2() * 0.4, sz: Math.sqrt(area) * 0.15,
          });
        }
        const patches = 3 + Math.floor(rng2() * 3);
        for (let k = 0; k < patches; k++) {
          const px = bb[0] + (0.2 + rng2() * 0.6) * (bb[1] - bb[0]);
          const py = bb[2] + (0.2 + rng2() * 0.6) * (bb[3] - bb[2]);
          if (!pointInPoly(px, py, pts)) continue;
          out.roof.push({
            x: px, y: py, wy: gy + roofH + 0.12, yaw: rng2() * Math.PI,
            scaleR: rng2(), tint: rng2(),
            sx: 0.7 + rng2() * 0.8, sy: 0.5, sz: 0.7 + rng2() * 0.7,
          });
        }
      }
      // Walls: find door side (segment midpoint nearest a road).
      let frontSeg = -1, frontGap = Infinity;
      for (let j = 0; j < pts.length; j++) {
        const a = pts[j], b = pts[(j + 1) % pts.length];
        const g = roadEdgeGap((a[0] + b[0]) / 2, (a[1] + b[1]) / 2);
        if (g < frontGap) { frontGap = g; frontSeg = j; }
      }
      for (let j = 0; j < pts.length; j++) {
        const a = pts[j], b = pts[(j + 1) % pts.length];
        const len = Math.hypot(b[0] - a[0], b[1] - a[1]);
        if (len < 3) continue;
        // Outward normal (away from centroid).
        let nx = -(b[1] - a[1]) / len, ny = (b[0] - a[0]) / len;
        const mx = (a[0] + b[0]) / 2, my = (a[1] + b[1]) / 2;
        if ((mx + nx - cx) ** 2 + (my + ny - cy) ** 2 < (mx - cx) ** 2 + (my - cy) ** 2) { nx = -nx; ny = -ny; }
        const yawOut = Math.atan2(nx, -ny);
        for (let d = 1.0; d < len; d += 1.9) {
          const t = d / len;
          const x = a[0] + (b[0] - a[0]) * t, y = a[1] + (b[1] - a[1]) * t;
          if (!inTile(x, y)) continue;
          // Foundation grass ring (low, doors stay clear/readable).
          if (rng2() < 0.55) {
            const gx = x + nx * (0.55 + rng2() * 0.7), gy2 = y + ny * (0.55 + rng2() * 0.7);
            if (roadEdgeGap(gx, gy2) > 0.15 && lotClear(gx, gy2, 'brush') && !inWater(gx, gy2))
              out.grass.push({ x: gx, y: gy2, wy: heightAt(gx, gy2) - 0.03, yaw: rng2() * Math.PI * 2, scaleR: rng2() * 0.7, tint: rng2() });
          }
          // Wall moss, never on the door side or the home lots.
          if (j !== frontSeg && lotD > 18 && rng2() < 0.62) {
            const mxp = x + nx * 0.18, myp = y + ny * 0.18;
            out.moss.push({
              x: mxp, y: myp, wy: heightAt(x, y) + 0.5 + rng2() * 2.2,
              yaw: yawOut, scaleR: rng2(), tint: rng2(),
            });
          }
        }
      }
    }
    // Cars + signs in this tile: grass ring, flank vine, moss.
    for (const it of placementTiles.get(ix + ',' + iy) || []) {
      if (!lotClear(it.x, it.y, 'brush')) continue;
      const gy = heightAt(it.x, it.y);
      if (it.kind === 'sign') {
        for (let k = 0; k < 2; k++) {
          const a = rng2() * Math.PI * 2, r = 0.35 + rng2() * 0.4;
          out.grass.push({ x: it.x + Math.cos(a) * r, y: it.y + Math.sin(a) * r, wy: gy - 0.03, yaw: rng2() * 6.28, scaleR: rng2() * 0.8, tint: rng2() });
        }
        if (rng2() < 0.75)
          out.vine.push({ x: it.x + 0.22, y: it.y, wy: gy - 0.03, yaw: rng2() * 6.28, scaleR: -0.45 + rng2() * 0.2, tint: rng2() });
      } else {
        const hx = Math.cos(it.heading), hy = Math.sin(it.heading);
        const px = -hy, py = hx;
        for (let k = 0; k < 5; k++) {
          const along = -2 + k + rng2() * 0.6, side = (k % 2 ? 1 : -1) * (1.05 + rng2() * 0.5);
          const gx = it.x + hx * along + px * side, gy2 = it.y + hy * along + py * side;
          if (roadEdgeGap(gx, gy2) > 0.1)
            out.grass.push({ x: gx, y: gy2, wy: heightAt(gx, gy2) - 0.03, yaw: rng2() * 6.28, scaleR: rng2(), tint: rng2() });
        }
        if (rng2() < 0.7) {
          const side = rng2() < 0.5 ? 1 : -1;
          out.vine.push({
            x: it.x + px * side * 0.95, y: it.y + py * side * 0.95, wy: gy - 0.03,
            yaw: Math.atan2(px * side, -py * side), scaleR: -0.4 + rng2() * 0.25, tint: rng2(),
          });
        }
        if (rng2() < 0.5) {
          const side = rng2() < 0.5 ? 1 : -1;
          out.moss.push({
            x: it.x + px * side * 0.92, y: it.y + py * side * 0.92, wy: gy + 0.75,
            yaw: Math.atan2(px * side, -py * side), scaleR: rng2() * 0.6, tint: rng2(),
          });
        }
      }
    }
    // --- Slice 3: debris / leaf litter / grass through asphalt.
    // Own rng stream so slice 1+2 placement is unchanged. ---
    const rng3 = mulberry32(((seed ^ 0x5eed3) ^ Math.imul(ix | 0, 0x85ebca6b) ^ Math.imul(iy | 0, 0xc2b2ae35)) >>> 0);
    // Road segments touching this tile, for edge-hugging crack grass
    // and road-edge moss (uniform scatter almost never lands in band).
    const tileSegs = new Set();
    for (let cx = Math.floor(ix * TILE / CELL); cx <= Math.floor(((ix + 1) * TILE - 1) / CELL); cx++)
      for (let cy = Math.floor(iy * TILE / CELL); cy <= Math.floor(((iy + 1) * TILE - 1) / CELL); cy++)
        for (const seg of near(roadCells, cx * CELL + 1, cy * CELL + 1)) tileSegs.add(seg);
    for (const seg of tileSegs) {
      const dx = seg.bx - seg.ax, dy = seg.by - seg.ay;
      const len = Math.hypot(dx, dy);
      if (len < 2) continue;
      const ux = dx / len, uy = dy / len, px = -uy, py = ux;
      const samples = Math.min(14, Math.floor(len / 3.2));
      for (let k = 0; k < samples; k++) {
        const t = (k + rng3()) / samples;
        const bx = seg.ax + dx * t, by = seg.ay + dy * t;
        // S4 ragged edge: crack grass and road-edge moss sit on the shoulder
        // band only -- at least 0.6 m outside the painted white line (line
        // outer edge = width/2 - 0.21, so off >= width/2 + 0.39) and out to
        // the gravel shoulder. Nothing inside the driving lane; the 1.7 m
        // centreline rule stays as a hard floor.
        if (rng3() < 0.72) {
          const side = rng3() < 0.5 ? 1 : -1;
          const r = rng3();
          const off = seg.width / 2 + 0.39 + r * 1.25;
          if (off >= 1.7) {
            const x = bx + px * side * off, y = by + py * side * off;
            // Re-check against every road: near a corner the offset from one
            // segment can land close to the next one, so require >= 0.39 m
            // beyond the widest half-width (0.6 m outside the white line).
            if (roadEdgeGap(x, y) >= 0.39 && inTile(x, y) && lotClear(x, y, 'brush') && buildingGap(x, y) > 0.3 && !inWater(x, y))
              out.grass.push({ x, y, wy: heightAt(x, y) - 0.02, yaw: rng3() * 6.28, scaleR: rng3(), tint: rng3(), s: 0.42 + rng3() * 0.5, crack: true, rgb: [1.08, 1.0, 0.7] });
          }
        }
        // Road-edge moss: flat patches creeping in from the shoulder band.
        if (rng3() < 0.3) {
          const side = rng3() < 0.5 ? 1 : -1;
          const off = seg.width / 2 + 0.39 + rng3() * 0.95;
          if (off >= 1.7) {
            const x = bx + px * side * off, y = by + py * side * off;
            if (roadEdgeGap(x, y) >= 0.39 && inTile(x, y) && lotClear(x, y, 'brush') && buildingGap(x, y) > 0.3 && !inWater(x, y))
              out.moss.push({ x, y, wy: heightAt(x, y) + 0.03, yaw: rng3() * 6.28, scaleR: rng3(), tint: rng3(), s: 0.85 + rng3() * 0.95, pitch: -Math.PI / 2, rgb: [0.72, 1.02, 0.68], road: true });
          }
        }
      }
    }
    // Leaf litter: under canopy / along shoulders / against walls.
    // Flat brown-tinted lobes; kept out of the road centre (rg >= -1.1
    // is the outer band only) and off the home lots.
    // Muted browns: instance rgb x green vertex colour lands ~(.3,.22,.1).
    const litterRgb = [[1.38, 0.62, 0.52], [1.24, 0.55, 0.46], [1.5, 0.72, 0.58], [1.28, 0.6, 0.55], [1.34, 0.68, 0.48]];
    for (let i = 0; i < 52; i++) {
      const x = (ix + rng3()) * TILE, y = (iy + rng3()) * TILE;
      const rg = roadEdgeGap(x, y), bg = buildingGap(x, y), patch = patchNoise(x, y);
      if (rg < -1.1 || bg < 0.25) continue;
      if (!(rg < 7 || bg < 7 || patch > 0.6)) continue;
      if (rng3() > 0.3 + patch * 0.7) continue;
      if (!lotClear(x, y, 'brush') || inWater(x, y)) continue;
      out.litter.push({
        x, y, wy: heightAt(x, y) + 0.03, yaw: rng3() * 6.28, scaleR: rng3(), tint: rng3(),
        sx: 0.55 + rng3() * 0.95, sy: 0.32, sz: 0.45 + rng3() * 0.8,
        rgb: litterRgb[Math.floor(rng3() * litterRgb.length)],
      });
    }
    // Fallen branches / debris piles: shoulder and yard, never asphalt.
    for (let i = 0; i < 12; i++) {
      const x = (ix + rng3()) * TILE, y = (iy + rng3()) * TILE;
      const rg = roadEdgeGap(x, y), bg = buildingGap(x, y), patch = patchNoise(x, y);
      if (rg <= 0.5 || !((rg < 5.5) || (bg > 1.2 && bg < 7))) continue;
      if (rng3() > 0.35 + patch * 0.65) continue;
      if (!lotClear(x, y, 'brush') || inWater(x, y)) continue;
      out.debris.push({ x, y, wy: heightAt(x, y) - 0.04, yaw: rng3() * 6.28, scaleR: rng3(), tint: rng3(), s: 0.27 + rng3() * 0.3, rgb: [1.06, 0.9, 0.74] });
    }
    // Stones / rubble near buildings and driveway edges.
    for (let i = 0; i < 16; i++) {
      const x = (ix + rng3()) * TILE, y = (iy + rng3()) * TILE;
      const rg = roadEdgeGap(x, y), bg = buildingGap(x, y);
      if (rg <= 0.25 || !((bg > 0.45 && bg < 5) || rg < 3)) continue;
      if (rng3() > 0.72) continue;
      if (!lotClear(x, y, 'brush') || inWater(x, y)) continue;
      out.rubble.push({ x, y, wy: heightAt(x, y) + 0.02, yaw: rng3() * 6.28, scaleR: rng3(), tint: rng3(), s: 0.65 + rng3() * 1.05, pitch: -Math.PI / 2, rgb: [2.15, 1.62, 1.95] });
    }
    if (tileCache.size > 900) tileCache.clear();
    tileCache.set(key, out);
    return out;
  }

  const mat = new THREE.MeshStandardMaterial({
    color: 0xffffff, roughness: 0.95, metalness: 0, flatShading: true, vertexColors: true, fog: true,
  });
  const foliage = canopyMaterial(scene && scene.fog);
  const crown = foliage ? bough : lobe;
  const kinds = {
    matureA: { geo: matureGeometry(0, crown), material: foliage, cap: OVERGROWTH_TIERS.mature[2], shadow: true },
    matureB: { geo: matureGeometry(1, crown), material: foliage, cap: OVERGROWTH_TIERS.mature[2], shadow: true },
    sapling: { geo: saplingGeometry(crown), material: foliage, cap: OVERGROWTH_TIERS.sapling[2], shadow: false },
    brush: { geo: brushGeometry(crown), material: foliage, cap: OVERGROWTH_TIERS.brush[2], shadow: false },
    vine: { geo: vineGeometry(), cap: OVERGROWTH_TIERS.vine[2], shadow: false },
    log: { geo: logGeometry(), cap: OVERGROWTH_TIERS.log[2] + OVERGROWTH_TIERS.debris[2], shadow: false },
    snag: { geo: snagGeometry(), cap: OVERGROWTH_TIERS.snag[2], shadow: true },
    moss: { geo: mossGeometry(), cap: OVERGROWTH_TIERS.moss[2] + OVERGROWTH_TIERS.rubble[2], shadow: false },
    roof: { geo: roofGeometry(), cap: OVERGROWTH_TIERS.roof[2] + OVERGROWTH_TIERS.litter[2], shadow: false },
    grass: { geo: grassGeometry(), cap: OVERGROWTH_TIERS.grass[2], shadow: false },
  };
  const meshes = {};
  const extraDisposables = [];
  for (const [name, k] of Object.entries(kinds)) {
    const mesh = new THREE.InstancedMesh(k.geo, k.material || mat, k.cap);
    mesh.name = 'Overgrowth_' + name;
    mesh.castShadow = k.shadow;
    mesh.receiveShadow = true;
    mesh.frustumCulled = true;
    mesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
    mesh.count = 0;
    group.add(mesh);
    meshes[name] = mesh;
  }
  // Shade pools get their own transparent material (the shared opaque
  // material is what made them hard bands). Basic + fog: shadow stays
  // dark at every phase, alpha does the feathering, no depth write so
  // pools layer over road/grass without sorting artefacts.
  const shadeMat = new THREE.MeshBasicMaterial({
    transparent: true, opacity: 0.5, depthWrite: false,
    vertexColors: true, fog: true,
    polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -1,
  });
  const shadeMesh = new THREE.InstancedMesh(shadeGeometry(), shadeMat, OVERGROWTH_TIERS.shade[2]);
  shadeMesh.name = 'Overgrowth_shade';
  shadeMesh.castShadow = false;
  shadeMesh.receiveShadow = false;
  shadeMesh.frustumCulled = true;
  shadeMesh.renderOrder = 1;
  shadeMesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
  shadeMesh.count = 0;
  group.add(shadeMesh);
  meshes.shade = shadeMesh;
  if (scene) scene.add(group);

  const center = { x: focus0.x, y: focus0.y };
  const counts = { mature: 0, sapling: 0, brush: 0, vine: 0, log: 0, snag: 0, moss: 0, roof: 0, grass: 0, litter: 0, debris: 0, rubble: 0, shade: 0 };
  let activeMature = [];
  let activeSapling = [];
  let activeSnag = [];
  const tmpM = new THREE.Matrix4(), tmpQ = new THREE.Quaternion(),
    tmpP = new THREE.Vector3(), tmpS = new THREE.Vector3(), tmpE = new THREE.Euler(),
    tmpC = new THREE.Color();

  function fill(mesh, items, scaleFn) {
    const n = Math.min(items.length, mesh.instanceMatrix.count);
    for (let i = 0; i < n; i++) {
      const it = items[i];
      const s = it.s !== undefined ? it.s : scaleFn(it);
      tmpP.set(it.x, it.wy, -it.y);
      tmpE.set(it.pitch || 0, it.yaw, 0);
      tmpQ.setFromEuler(tmpE);
      if (it.sx) tmpS.set(it.sx, it.sy || 1, it.sz || it.sx);
      else tmpS.set(s * (0.88 + it.tint * 0.24), s, s * (0.88 + (1 - it.tint) * 0.24));
      tmpM.compose(tmpP, tmpQ, tmpS);
      mesh.setMatrixAt(i, tmpM);
      // Instance colour multiplies vertex colour: keep near-white,
      // hue-shift only — unless the item carries an explicit rgb
      // (slice 3 litter browns, rubble grey, debris desat).
      if (it.rgb) { tmpC.r = it.rgb[0]; tmpC.g = it.rgb[1]; tmpC.b = it.rgb[2]; }
      else { tmpC.r = 0.82 + it.tint * 0.3; tmpC.g = 0.92 + it.scaleR * 0.18; tmpC.b = 0.78 + (1 - it.tint) * 0.24; }
      mesh.setColorAt(i, tmpC);
    }
    mesh.count = n;
    mesh.instanceMatrix.needsUpdate = true;
    const inkTwin = mesh.userData && mesh.userData.rswInkTwin;
    if (inkTwin) {
      inkTwin.instanceMatrix.array.set(mesh.instanceMatrix.array);
      inkTwin.count = n;
      inkTwin.instanceMatrix.needsUpdate = true;
      if (typeof inkTwin.computeBoundingSphere === 'function') inkTwin.computeBoundingSphere();
    }
    if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
    mesh.computeBoundingSphere();
    return n;
  }

  function rebuild(cx, cy) {
    if (disposed) return;
    center.x = cx; center.y = cy;
    const pool = { mature: [], sapling: [], brush: [], vine: [], log: [], snag: [], moss: [], roof: [], grass: [], litter: [], debris: [], rubble: [] };
    const rTiles = Math.ceil(COLLECT_R / TILE);
    const cix = Math.floor(cx / TILE), ciy = Math.floor(cy / TILE);
    for (let dx = -rTiles; dx <= rTiles; dx++)
      for (let dy = -rTiles; dy <= rTiles; dy++) {
        const items = tileItems(cix + dx, ciy + dy);
        for (const kind of Object.keys(pool)) pool[kind].push(...items[kind]);
      }
    for (const kind of Object.keys(pool)) {
      pool[kind] = pool[kind]
        .map(it => ({ it, d: Math.hypot(it.x - cx, it.y - cy) }))
        .filter(e => e.d <= COLLECT_R)
        .sort((a, b) => a.d - b.d)
        .slice(0, OVERGROWTH_TIERS[kind][currentQuality])
        .map(e => e.it);
      counts[kind] = pool[kind].length;
    }
    // Distance order changes as we ride. Keep each tree’s shape fixed.
    const a = pool.mature.filter(it => it.tint < 0.5);
    const b = pool.mature.filter(it => it.tint >= 0.5);
    // Foliage instance tint lifted well above 1: dawn backlight +
    // desaturating grade crushed canopy to near-black silhouettes in
    // the in-game frame even after the palette lift.
    const leaf = (items, r, g, b) => items.map(it => ({ ...it, rgb: [r * (0.9 + it.tint * 0.2), g * (0.92 + it.scaleR * 0.16), b * (0.9 + (1 - it.tint) * 0.2)] }));
    fill(meshes.matureA, leaf(a, 1.5, 1.65, 1.35), it => 0.95 + it.scaleR * 0.65);
    fill(meshes.matureB, leaf(b, 1.5, 1.65, 1.35), it => 0.9 + it.scaleR * 0.7);
    fill(meshes.sapling, leaf(pool.sapling, 1.35, 1.5, 1.25), it => 0.85 + it.scaleR * 1.05);
    fill(meshes.brush, leaf(pool.brush, 1.3, 1.45, 1.2), it => 0.9 + it.scaleR * 1.3);
    fill(meshes.vine, pool.vine, it => 0.8 + it.scaleR * 0.5);
    fill(meshes.log, pool.log.concat(pool.debris), it => 0.8 + it.scaleR * 0.8);
    fill(meshes.snag, pool.snag, it => 0.85 + it.scaleR * 0.6);
    fill(meshes.moss, pool.moss.concat(pool.rubble), it => 0.65 + it.scaleR * 0.55);
    if (roadShade) roadShade.rebuild(cx, cy, pool.mature, pool.sapling, foliage && foliage.map.image);
    activeMature = pool.mature;
    activeSapling = pool.sapling;
    activeSnag = pool.snag;
    // Shade pools under the nearest mature canopies, offset away from
    // the noon sun. Smaller than slice 4 (~4.6 m across, was ~9 m) and
    // pools whose centre would land deep on the asphalt are dropped —
    // edge dapple stays, the driving line keeps no dark bands.
    const shade = [];
    for (const it of pool.mature) {
      if (shade.length >= OVERGROWTH_TIERS.shade[currentQuality]) break;
      const ts = 0.95 + it.scaleR * 0.65;
      const x = it.x + 1.5 * ts, y = it.y + 0.9 * ts;
      if (roadEdgeGap(x, y) < -1.4) continue;
      shade.push({ x, y, wy: heightAt(x, y) + 0.07, yaw: it.yaw, scaleR: it.scaleR, tint: it.tint,
        sx: 2.3 * ts, sy: 1, sz: 1.9 * ts,
        rgb: [0.9 + it.tint * 0.2, 0.95 + it.scaleR * 0.1, 0.9 + (1 - it.tint) * 0.2] });
    }
    counts.shade = shade.length;
    fill(meshes.shade, shade, () => 1);
    fill(meshes.roof, pool.roof.concat(pool.litter), () => 1);
    fill(meshes.grass, pool.grass, it => 0.75 + it.scaleR * 0.8);
  }
  rebuild(center.x, center.y);

  return {
    group,
    update(dt, camera, player) {
      if (disposed || !player) return;
      const dx = player.x - center.x, dy = player.y - center.y;
      if (dx * dx + dy * dy > RECENTER_M * RECENTER_M) rebuild(player.x, player.y);
    },
    // Mature-canopy density 0..1 around a map point, from the actual
    // active tree set (road tunnels and groves read high, clear lots
    // low). Cheap: phone set is <300 trees, called at grade throttle.
    canopyAt(x, y) {
      let sum = 0;
      for (const it of activeMature) {
        const dx = it.x - x, dy = it.y - y;
        const d2 = dx * dx + dy * dy;
        if (d2 > 196) continue;
        const w = 1 - Math.sqrt(d2) / 14;
        sum += w * w * (0.8 + it.scaleR * 0.5);
      }
      return 1 - Math.exp(-sum * 0.85);
    },
    // Chase camera keep-out: mature trunks sit at lens height even though
    // the crown is higher. Return the active set near a map point.
    nearbyMature(x, y, radius = 22) {
      const out = [];
      if (!Number.isFinite(x) || !Number.isFinite(y)) return out;
      const reach = Number.isFinite(radius) ? radius : 22;
      for (const it of activeMature) {
        if (!it || !Number.isFinite(it.x) || !Number.isFinite(it.y)) continue;
        if (Math.hypot(it.x - x, it.y - y) > reach) continue;
        out.push({ x: it.x, y: it.y, scaleR: it.scaleR });
      }
      return out;
    },
    // Chase lens keep-out: sapling crowns and snag limbs sit at camera
    // height, and a mature trunk fills the phone view from beside a wall.
    nearbyLensTrees(x, y, radius = 22) {
      const out = [];
      if (!Number.isFinite(x) || !Number.isFinite(y)) return out;
      const reach = Number.isFinite(radius) ? radius : 22;
      const take = (list, kind) => {
        for (const it of list) {
          if (!it || !Number.isFinite(it.x) || !Number.isFinite(it.y)) continue;
          if (Math.hypot(it.x - x, it.y - y) > reach) continue;
          out.push({ x: it.x, y: it.y, scaleR: it.scaleR, kind });
        }
      };
      take(activeMature, 'mature');
      take(activeSapling, 'sapling');
      take(activeSnag, 'snag');
      return out;
    },
    setPlacement(data) {
      indexPlacement(data);
      tileCache.clear();
      rebuild(center.x, center.y);
    },
    setQuality(q) {
      const nq = clamp(Math.round(q), 0, 2);
      if (nq !== currentQuality) { currentQuality = nq; rebuild(center.x, center.y); }
    },
    debug() {
      let tris = 0;
      for (const mesh of Object.values(meshes)) tris += triCount(mesh.geometry) * mesh.count;
      return {
        quality: currentQuality, counts: { ...counts }, tris,
        drawCalls: Object.keys(meshes).length,
        tiers: OVERGROWTH_TIERS, center: { ...center },
      };
    },
    applyNatureModels(pack) {
      if (disposed || !pack || typeof pack.get !== 'function') return { swapped: 0 };
      const map = {
        matureA: { id: 'nature-oak-tree', scale: 1.28 },
        matureB: { id: 'nature-gnarl-oak', scale: 1.28 },
        brush:   { id: 'nature-bush-cluster', scale: 1.12 },
        log:     { id: 'nature-stump-log', scale: 1.35 },
      };
      let swapped = 0;
      for (const [key, spec] of Object.entries(map)) {
        const mesh = meshes[key];
        if (!mesh || (mesh.userData && mesh.userData.rswNatureSwapped)) continue;
        const gltf = pack.get(spec.id);
        if (!gltf || !gltf.scene) continue;
        const parts = extractNatureParts(gltf.scene, { scale: spec.scale });
        if (!parts || !parts.body) continue;
        mesh.userData.rswNatureSwapped = true;
        mesh.geometry = parts.body.geometry;
        mesh.material = parts.body.material;
        extraDisposables.push(parts.body.geometry, parts.body.material);
        if (parts.ink) {
          const cap = mesh.instanceMatrix.count;
          const inkMesh = new THREE.InstancedMesh(parts.ink.geometry, parts.ink.material, cap);
          inkMesh.name = mesh.name + '_ink';
          inkMesh.castShadow = false;
          inkMesh.receiveShadow = false;
          inkMesh.frustumCulled = true;
          inkMesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
          inkMesh.instanceMatrix.array.set(mesh.instanceMatrix.array);
          inkMesh.count = mesh.count;
          inkMesh.instanceMatrix.needsUpdate = true;
          if (typeof inkMesh.computeBoundingSphere === 'function') inkMesh.computeBoundingSphere();
          mesh.userData.rswInkTwin = inkMesh;
          group.add(inkMesh);
          meshes[key + '_ink'] = inkMesh;
          extraDisposables.push(parts.ink.geometry, parts.ink.material);
        }
        swapped += 1;
      }
      return { swapped };
    },
    dispose() {
      disposed = true;
      if (group.parent) group.parent.remove(group);
      for (const mesh of Object.values(meshes)) mesh.geometry.dispose();
      for (const d of extraDisposables) { if (d && typeof d.dispose === 'function') d.dispose(); }
      mat.dispose();
      shadeMat.dispose();
      if (foliage) { foliage.map.dispose(); foliage.dispose(); }
    },
  };
}
