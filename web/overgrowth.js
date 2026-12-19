// Rogersville 100 years after collapse — slice 1: forest + overgrowth.
//
// Mature canopy trees, saplings in cracks/yards/driveway edges, brush on
// road shoulders and vine lobes climbing building walls. Procedural,
// instanced (7 draw calls), deterministic per 40 m world tile so the same
// forest grows town-wide wherever the player goes; the active set is the
// nearest prefix per quality tier and recenters as the player moves.
// Visual only: no collision, trunks keep off the asphalt and off the
// 1295/1205 lots so routes stay readable and unblocked.
import * as THREE from 'three';

// Wilder pass: ~2.3x the instances of slice 1 at the same phone tri
// census, paid for by cheaper geometry (octahedron canopy lobes, 8-tri
// open trunks) instead of more triangles.
export const OVERGROWTH_TIERS = {
  mature: [300, 560, 880],
  sapling: [380, 700, 1100],
  brush: [560, 1050, 1700],
  vine: [200, 370, 600],
  log: [70, 130, 210],
  snag: [60, 110, 180],
};
const TILE = 40;
const RECENTER_M = 35;
const COLLECT_R = 320;
const ROAD_WIDTH = {
  motorway: 14, trunk: 12, primary: 11, secondary: 9, tertiary: 7.5,
  residential: 6.5, living_street: 5, service: 4, unclassified: 6,
  track: 3.5, path: 2.5, footway: 2,
};
// Lots that must stay usable: spawn 1295 and claimable base 1205.
const KEEP_CLEAR = [
  { x: 26, y: -630, mature: 13, brush: 5 },
  { x: 154, y: -683, mature: 18, brush: 7 },
];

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
  const pos = [], nor = [], col = [];
  for (const g of geoms) {
    const src = g.index ? g.toNonIndexed() : g;
    const p = src.getAttribute('position'), n = src.getAttribute('normal'), c = src.getAttribute('color');
    for (let i = 0; i < p.count; i++) {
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
  return addColor(g, '#4a3826');
}
// Mature century tree: ~11 m, broad layered canopy that can overhang roads.
function matureGeometry(variant) {
  const greens = variant ? ['#2e4d26', '#385c2c', '#2a4522'] : ['#33552a', '#3f6631', '#2c4a24'];
  const geoms = [trunk(6.8, 0.4, 0.18, variant ? 0.09 : -0.07)];
  const branch = new THREE.CylinderGeometry(0.07, 0.14, 3.6, 4, 1, true);
  branch.translate(0, 1.6, 0); branch.rotateZ(0.7); branch.translate(0.4, 5.2, 0);
  geoms.push(addColor(branch, '#4a3826'));
  geoms.push(lobe(0, 8.8, 0, 3.5, greens[0]));
  geoms.push(lobe(2.3, 7.5, 0.8, 2.4, greens[1]));
  geoms.push(lobe(-2.2, 7.8, -0.7, 2.3, greens[2]));
  geoms.push(lobe(0.4, 10.6, -0.4, 2.2, greens[1]));
  geoms.push(lobe(variant ? -0.7 : 0.9, 6.4, 1.7, 1.8, greens[0]));
  geoms.push(lobe(variant ? 1.4 : -1.5, 6.1, -1.6, 1.6, greens[2]));
  return merge(geoms);
}
function saplingGeometry() {
  return merge([
    trunk(2.2, 0.07, 0.035, 0.06),
    lobe(0.15, 2.7, 0, 0.85, '#466e33'),
    lobe(-0.45, 2.15, 0.25, 0.55, '#3c612c'),
    lobe(0.55, 2.3, -0.2, 0.5, '#517a39'),
  ]);
}
function brushGeometry() {
  return merge([
    lobe(0, 0.55, 0, 0.85, '#3a5c2b'),
    lobe(0.65, 0.42, 0.3, 0.58, '#446832'),
    lobe(-0.6, 0.4, -0.25, 0.52, '#335226'),
    lobe(0.1, 0.95, -0.35, 0.5, '#4c7236'),
  ]);
}
// Vine curtain: flattened lobes stacked, placed against building walls.
function vineGeometry() {
  const geoms = [];
  const cols = ['#37582a', '#41652f', '#2f4d24', '#4a6e34'];
  for (let i = 0; i < 5; i++) {
    const g = new THREE.OctahedronGeometry(0.72 - i * 0.05, 0);
    g.scale(1, 1.15, 0.32);
    g.translate((i % 2 ? 0.28 : -0.24), 0.55 + i * 0.78, 0);
    geoms.push(addColor(g, cols[i % 4]));
  }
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
  geoms.push(lobe(-0.8, 0.55, 0.25, 0.85, '#3d6030', 0.5));
  geoms.push(lobe(1.4, 0.5, -0.2, 0.7, '#466e33', 0.5));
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
  geoms.push(lobe(0.5, 0.4, 0.3, 0.65, '#37582a', 0.6));
  return merge(geoms);
}
function triCount(geo) {
  const p = geo.getAttribute('position');
  return Math.round((geo.index ? geo.index.count : p.count) / 3);
}

export function createOvergrowth({ scene, town, groundHeight, quality = 1, seed = 1919 } = {}) {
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

  // Deterministic candidates per tile, independent of focus.
  const tileCache = new Map();
  function tileItems(ix, iy) {
    const key = ix + ',' + iy;
    if (tileCache.has(key)) return tileCache.get(key);
    const rng = mulberry32((seed ^ Math.imul(ix | 0, 0x85ebca6b) ^ Math.imul(iy | 0, 0xc2b2ae35)) >>> 0);
    const out = { mature: [], sapling: [], brush: [], vine: [], log: [], snag: [] };
    const attempt = (kind, n, accept) => {
      for (let i = 0; i < n; i++) {
        const x = (ix + rng()) * TILE, y = (iy + rng()) * TILE;
        const scaleR = rng(), yaw = rng() * Math.PI * 2, tint = rng();
        const patch = patchNoise(x, y);
        if (rng() > accept(patch)) continue;
        const rg = roadEdgeGap(x, y), bg = buildingGap(x, y);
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
      for (let j = 0; j < pts.length; j++) {
        const a = pts[j], b = pts[(j + 1) % pts.length];
        const len = Math.hypot(b[0] - a[0], b[1] - a[1]);
        if (len < 3) continue;
        for (let d = 1.2; d < len; d += 2.2) {
          const t = d / len;
          const x = a[0] + (b[0] - a[0]) * t, y = a[1] + (b[1] - a[1]) * t;
          if (Math.floor(x / TILE) !== ix || Math.floor(y / TILE) !== iy) continue;
          if (rng() > 0.82 || roadEdgeGap(x, y) < 0.4) continue;
          const yaw = Math.atan2(-(b[1] - a[1]), b[0] - a[0]);
          out.vine.push({ x, y, wy: heightAt(x, y) - 0.03, yaw, scaleR: rng(), tint: rng() });
        }
      }
    }
    if (tileCache.size > 900) tileCache.clear();
    tileCache.set(key, out);
    return out;
  }

  const mat = new THREE.MeshStandardMaterial({
    color: 0xffffff, roughness: 0.95, metalness: 0, flatShading: true, vertexColors: true, fog: true,
  });
  const kinds = {
    matureA: { geo: matureGeometry(0), cap: OVERGROWTH_TIERS.mature[2], shadow: true },
    matureB: { geo: matureGeometry(1), cap: OVERGROWTH_TIERS.mature[2], shadow: true },
    sapling: { geo: saplingGeometry(), cap: OVERGROWTH_TIERS.sapling[2], shadow: false },
    brush: { geo: brushGeometry(), cap: OVERGROWTH_TIERS.brush[2], shadow: false },
    vine: { geo: vineGeometry(), cap: OVERGROWTH_TIERS.vine[2], shadow: false },
    log: { geo: logGeometry(), cap: OVERGROWTH_TIERS.log[2], shadow: false },
    snag: { geo: snagGeometry(), cap: OVERGROWTH_TIERS.snag[2], shadow: true },
  };
  const meshes = {};
  for (const [name, k] of Object.entries(kinds)) {
    const mesh = new THREE.InstancedMesh(k.geo, mat, k.cap);
    mesh.name = 'Overgrowth_' + name;
    mesh.castShadow = k.shadow;
    mesh.receiveShadow = true;
    mesh.frustumCulled = true;
    mesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
    mesh.count = 0;
    group.add(mesh);
    meshes[name] = mesh;
  }
  if (scene) scene.add(group);

  const center = { x: focus0.x, y: focus0.y };
  const counts = { mature: 0, sapling: 0, brush: 0, vine: 0, log: 0, snag: 0 };
  const tmpM = new THREE.Matrix4(), tmpQ = new THREE.Quaternion(),
    tmpP = new THREE.Vector3(), tmpS = new THREE.Vector3(), tmpE = new THREE.Euler(),
    tmpC = new THREE.Color();

  function fill(mesh, items, scaleFn) {
    const n = Math.min(items.length, mesh.instanceMatrix.count);
    for (let i = 0; i < n; i++) {
      const it = items[i];
      const s = scaleFn(it);
      tmpP.set(it.x, it.wy, -it.y);
      tmpE.set(0, it.yaw, 0);
      tmpQ.setFromEuler(tmpE);
      tmpS.set(s * (0.88 + it.tint * 0.24), s, s * (0.88 + (1 - it.tint) * 0.24));
      tmpM.compose(tmpP, tmpQ, tmpS);
      mesh.setMatrixAt(i, tmpM);
      tmpC.setHSL(0.29 + it.tint * 0.045, 0.32, 0.86 + it.scaleR * 0.22);
      // Instance colour multiplies vertex colour: keep near-white, hue-shift only.
      tmpC.r = 0.82 + it.tint * 0.3; tmpC.g = 0.92 + it.scaleR * 0.18; tmpC.b = 0.78 + (1 - it.tint) * 0.24;
      mesh.setColorAt(i, tmpC);
    }
    mesh.count = n;
    mesh.instanceMatrix.needsUpdate = true;
    if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
    mesh.computeBoundingSphere();
    return n;
  }

  function rebuild(cx, cy) {
    if (disposed) return;
    center.x = cx; center.y = cy;
    const pool = { mature: [], sapling: [], brush: [], vine: [], log: [], snag: [] };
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
    const a = pool.mature.filter((_, i) => i % 2 === 0);
    const b = pool.mature.filter((_, i) => i % 2 === 1);
    fill(meshes.matureA, a, it => 0.95 + it.scaleR * 0.65);
    fill(meshes.matureB, b, it => 0.9 + it.scaleR * 0.7);
    fill(meshes.sapling, pool.sapling, it => 0.85 + it.scaleR * 1.05);
    fill(meshes.brush, pool.brush, it => 0.9 + it.scaleR * 1.3);
    fill(meshes.vine, pool.vine, it => 0.9 + it.scaleR * 0.85);
    fill(meshes.log, pool.log, it => 0.8 + it.scaleR * 0.8);
    fill(meshes.snag, pool.snag, it => 0.85 + it.scaleR * 0.6);
  }
  rebuild(center.x, center.y);

  return {
    group,
    update(dt, camera, player) {
      if (disposed || !player) return;
      const dx = player.x - center.x, dy = player.y - center.y;
      if (dx * dx + dy * dy > RECENTER_M * RECENTER_M) rebuild(player.x, player.y);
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
    dispose() {
      disposed = true;
      if (group.parent) group.parent.remove(group);
      for (const mesh of Object.values(meshes)) mesh.geometry.dispose();
      mat.dispose();
    },
  };
}
