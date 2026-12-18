// Street-level visual dressing for Rogersville Skate World.
//
// Adds cheap, procedural detail that makes the town feel lived in:
// grass and flowers on road shoulders, rocks and bushes on open ground,
// downtown lamps, benches, bins, mailboxes, hydrants, newspaper boxes,
// and simple utility poles with sagging wires.
//
// Everything is visual only. Nothing here creates collision, gameplay
// records, or new data files. Placement is deterministic and checks the
// existing town roads, building footprints, water and ground height.
//
// Performance contract:
// - one InstancedMesh per prop type (lamps use a body + emissive head +
//   ground glow; newspaper boxes use one vertex-coloured mesh);
// - fixed caps, quality levels 0/1/2;
// - no per-frame allocations; update() only advances lamp flicker emissive.
//
// API:
//   createVisualDressing({ scene, town, groundHeight, clearOfBuildings, quality, seed })
//     -> { group, update(dt, camera, player), setQuality(level), setNight(t),
//          setDread(t), setPreset(name), dispose(), debug() }
//
// Grass (VFX slice 2): one InstancedMesh of jittered clumps with a dark base /
// light tip vertex gradient, vertex-shader wind and player bend-away within
// 2.5 m. It fades with scene fog and stays visible at quality 0 as a light
// phone crop (GRASS_TIER_COUNT), while other props still hide at tier 0.
//
// Dead infrastructure (VFX slice 5, web/dread.js): street lamps are mostly
// dead. Lamp heads are split into seeded emissive buckets -- dead (dark
// glass, no glow), flicker (sporadic bursts, 4 phase buckets), dim and
// steady -- driven from update(dt)/setNight/setDread. Emissive only: this
// module still creates no lights, and placement/caps are unchanged.

import * as THREE from 'three';
import { lampStateFor, lampEmissiveIntensity, lampGlowOpacity } from './dread.js';
import { valueNoise2 } from './vfx_ground_tint.js';

const CAPS = {
  grass: 2600,
  flowers: 260,
  rocks: 90,
  bushes: 70,
  lamps: 26,
  benches: 14,
  bins: 12,
  mailboxes: 10,
  hydrants: 8,
  news: 8,
  poles: 30,
};

const QUALITY_FACTOR = [0, 0.55, 1];
// Grass clumps per visual tier. Tier 0 is the phone boot tier (coarse pointer,
// post off): one draw call with a light crop of clumps nearest the start area.
// The array stays sorted by focus distance so a tier prefix is always local.
export const GRASS_TIER_COUNT = [260, 800, CAPS.grass];
const NIGHT_PRESETS = {
  Dawn: 0.18,
  Noon: 0,
  Golden: 0.22,
  Dusk: 0.68,
  Night: 1,
};

const ROAD_WIDTH = {
  motorway: 14, trunk: 12, primary: 11, secondary: 9, tertiary: 7.5,
  residential: 6.5, living_street: 5, service: 4, unclassified: 6,
  track: 3.5, path: 2.5, footway: 2,
};

const clamp = (v, lo, hi) => Math.min(hi, Math.max(lo, v));
const lerp = (a, b, t) => a + (b - a) * t;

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

function roadWidth(road) {
  return ROAD_WIDTH[road && road.highway] || 6.5;
}

function distancePointSegment(px, py, ax, ay, bx, by) {
  const dx = bx - ax;
  const dy = by - ay;
  const len2 = dx * dx + dy * dy;
  if (len2 < 1e-9) return Math.hypot(px - ax, py - ay);
  let t = ((px - ax) * dx + (py - ay) * dy) / len2;
  t = clamp(t, 0, 1);
  return Math.hypot(px - (ax + dx * t), py - (ay + dy * t));
}

function pointInPolygon(x, y, pts) {
  let inside = false;
  for (let i = 0, j = pts.length - 1; i < pts.length; j = i++) {
    const xi = pts[i][0], yi = pts[i][1];
    const xj = pts[j][0], yj = pts[j][1];
    if (((yi > y) !== (yj > y))
        && (x < (xj - xi) * (y - yi) / ((yj - yi) || 1e-12) + xi)) {
      inside = !inside;
    }
  }
  return inside;
}

function segmentIntersectsBB(ax, ay, bx, by, bb, pad) {
  const minx = bb[0] - pad, maxx = bb[1] + pad;
  const miny = bb[2] - pad, maxy = bb[3] + pad;
  const dx = bx - ax, dy = by - ay;
  let t0 = 0, t1 = 1;
  const p = [-dx, dx, -dy, dy];
  const q = [ax - minx, maxx - ax, ay - miny, maxy - ay];
  for (let i = 0; i < 4; i++) {
    if (Math.abs(p[i]) < 1e-12) {
      if (q[i] < 0) return false;
    } else {
      const r = q[i] / p[i];
      if (p[i] < 0) t0 = Math.max(t0, r);
      else t1 = Math.min(t1, r);
      if (t0 > t1) return false;
    }
  }
  return true;
}

class SpatialGrid {
  constructor(cell) {
    this.cell = cell;
    this.cells = new Map();
  }

  key(ix, iy) {
    return ix + ',' + iy;
  }

  insertBox(minx, maxx, miny, maxy, item) {
    const c = this.cell;
    const x0 = Math.floor(minx / c), x1 = Math.floor(maxx / c);
    const y0 = Math.floor(miny / c), y1 = Math.floor(maxy / c);
    for (let ix = x0; ix <= x1; ix++) {
      for (let iy = y0; iy <= y1; iy++) {
        const k = this.key(ix, iy);
        let list = this.cells.get(k);
        if (!list) { list = []; this.cells.set(k, list); }
        list.push(item);
      }
    }
  }

  query(x, y, radius) {
    const c = this.cell;
    const x0 = Math.floor((x - radius) / c), x1 = Math.floor((x + radius) / c);
    const y0 = Math.floor((y - radius) / c), y1 = Math.floor((y + radius) / c);
    const out = [];
    const seen = new Set();
    for (let ix = x0; ix <= x1; ix++) {
      for (let iy = y0; iy <= y1; iy++) {
        const list = this.cells.get(this.key(ix, iy));
        if (!list) continue;
        for (const item of list) {
          if (seen.has(item)) continue;
          seen.add(item);
          out.push(item);
        }
      }
    }
    return out;
  }
}

// ---------------------------------------------------------------- geometry --

function mergeGeoms(geoms) {
  const positions = [];
  const normals = [];
  const uvs = [];
  const colors = [];
  let hasColor = false;
  for (const g of geoms) {
    if (!g) continue;
    const src = g.index ? g.toNonIndexed() : g;
    const pos = src.getAttribute('position');
    const nor = src.getAttribute('normal');
    const uv = src.getAttribute('uv');
    const col = src.getAttribute('color');
    if (col) hasColor = true;
    for (let i = 0; i < pos.count; i++) {
      positions.push(pos.getX(i), pos.getY(i), pos.getZ(i));
      if (nor) normals.push(nor.getX(i), nor.getY(i), nor.getZ(i));
      else normals.push(0, 1, 0);
      if (uv) uvs.push(uv.getX(i), uv.getY(i));
      else uvs.push(0, 0);
      if (col) colors.push(col.getX(i), col.getY(i), col.getZ(i));
      else colors.push(1, 1, 1);
    }
    if (src !== g) src.dispose();
  }
  const out = new THREE.BufferGeometry();
  out.setAttribute('position', new THREE.Float32BufferAttribute(positions, 3));
  out.setAttribute('normal', new THREE.Float32BufferAttribute(normals, 3));
  out.setAttribute('uv', new THREE.Float32BufferAttribute(uvs, 2));
  if (hasColor) out.setAttribute('color', new THREE.Float32BufferAttribute(colors, 3));
  out.computeBoundingSphere();
  return out;
}

function box(w, h, d, x, y, z, color) {
  const g = new THREE.BoxGeometry(w, h, d);
  g.translate(x, y, z);
  if (color) addColor(g, color);
  return g;
}

function cyl(rt, rb, h, seg, x, y, z, color) {
  const g = new THREE.CylinderGeometry(rt, rb, h, seg);
  g.translate(x, y, z);
  if (color) addColor(g, color);
  return g;
}

function addColor(geo, color) {
  const c = new THREE.Color(color);
  const n = geo.getAttribute('position').count;
  const arr = new Float32Array(n * 3);
  for (let i = 0; i < n; i++) {
    arr[i * 3] = c.r;
    arr[i * 3 + 1] = c.g;
    arr[i * 3 + 2] = c.b;
  }
  geo.setAttribute('color', new THREE.BufferAttribute(arr, 3));
}

function grassGeometry() {
  const pos = [];
  const col = [];
  const blades = 5;
  // Base dark, mid tone, light tip: the colour gradient runs up each blade
  // and the instance colour multiplies it for per-clump variation.
  const cB = 0.5, cM = 0.78, cT = 1.04;
  for (let i = 0; i < blades; i++) {
    const a = (i / blades) * Math.PI * 2 + 0.35;
    const w = 0.038 + (i % 2) * 0.012;
    const h = 0.3 + (i % 3) * 0.075;
    const bx = Math.cos(a) * 0.06;
    const bz = Math.sin(a) * 0.06;
    const tx = Math.cos(a) * 0.2;
    const tz = Math.sin(a) * 0.2;
    const px = -Math.sin(a), pz = Math.cos(a);
    // Two-segment blade: base quad, then a leaning tip triangle.
    const mx = bx + (tx - bx) * 0.52 + Math.cos(a + 1.3) * 0.035;
    const mz = bz + (tz - bz) * 0.52 + Math.sin(a + 1.3) * 0.035;
    const tipX = tx + Math.cos(a + 1.3) * 0.08;
    const tipZ = tz + Math.sin(a + 1.3) * 0.08;
    const bLx = bx - px * w, bLz = bz - pz * w;
    const bRx = bx + px * w, bRz = bz + pz * w;
    const mLx = mx - px * w * 0.72, mLz = mz - pz * w * 0.72;
    const mRx = mx + px * w * 0.72, mRz = mz + pz * w * 0.72;
    pos.push(
      bLx, 0, bLz, bRx, 0, bRz, mLx, h * 0.52, mLz,
      bRx, 0, bRz, mRx, h * 0.52, mRz, mLx, h * 0.52, mLz,
      mLx, h * 0.52, mLz, mRx, h * 0.52, mRz, tipX, h, tipZ,
    );
    for (const c of [cB, cB, cM, cB, cM, cM, cM, cM, cT]) col.push(c, c, c);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
  g.computeVertexNormals();
  g.computeBoundingSphere();
  return g;
}

// Grass wind + player push, injected into the stock standard material vertex
// shader so fog, shadows and lighting chunks stay untouched. World position
// comes from the instance matrix translation; clump yaw is 0 so local x/z
// offsets are already world x/z. Player push bends blades away within 2.5 m
// and dips the tip slightly, so the crop opens around the rider.
const grassUniforms = {
  uGrassTime: { value: 0 },
  uGrassPlayer: { value: new THREE.Vector3(0, 0, 1e6) },
};
const GRASS_WIND_VERT = /* glsl */`
#ifdef USE_INSTANCING
  float rswGrassH = clamp(position.y * 2.2, 0.0, 1.0);
  float rswGrassBend = rswGrassH * rswGrassH;
  vec3 rswGrassInst = instanceMatrix[3].xyz;
  float rswGrassPh = rswGrassInst.x * 0.43 + rswGrassInst.z * 0.37;
  float rswGrassGust = sin(uGrassTime * 1.35 + rswGrassPh) * 0.62
                     + sin(uGrassTime * 2.55 + rswGrassPh * 1.9 + rswGrassInst.z * 0.11) * 0.38;
  vec2 rswGrassWind = vec2(0.82, 0.57) * (0.045 + 0.06 * rswGrassGust) * rswGrassBend;
  vec2 rswGrassRel = rswGrassInst.xz - uGrassPlayer.xz;
  float rswGrassDist = length(rswGrassRel);
  float rswGrassNear = 1.0 - smoothstep(0.15, 2.5, rswGrassDist);
  vec2 rswGrassPush = (rswGrassDist > 0.001 ? rswGrassRel / rswGrassDist : vec2(0.0))
                    * (rswGrassNear * rswGrassNear * 0.55) * rswGrassBend;
  transformed.x += rswGrassWind.x + rswGrassPush.x;
  transformed.z += rswGrassWind.y + rswGrassPush.y;
  transformed.y -= length(rswGrassPush) * 0.35;
#endif
`;

function flowerGeometry() {
  const geoms = [];
  // Stem: two crossed thin quads, green.
  const stemA = new THREE.PlaneGeometry(0.025, 0.24);
  stemA.translate(0, 0.12, 0);
  addColor(stemA, '#4f7a3a');
  geoms.push(stemA);
  const stemB = stemA.clone();
  stemB.rotateY(Math.PI / 2);
  geoms.push(stemB);
  // Petals: two crossed quads, white so instance colour tints them.
  const petalA = new THREE.PlaneGeometry(0.13, 0.13);
  petalA.translate(0, 0.25, 0);
  addColor(petalA, '#ffffff');
  geoms.push(petalA);
  const petalB = petalA.clone();
  petalB.rotateY(Math.PI / 2);
  geoms.push(petalB);
  return mergeGeoms(geoms);
}

function rockGeometry() {
  const g = new THREE.DodecahedronGeometry(0.36, 0);
  g.scale(1, 0.72, 0.9);
  g.translate(0, 0.22, 0);
  return g;
}

function bushGeometry() {
  const geoms = [];
  const lobes = [
    [0, 0.34, 0, 0.55],
    [0.32, 0.26, 0.12, 0.38],
    [-0.28, 0.24, -0.12, 0.34],
  ];
  for (const [x, y, z, r] of lobes) {
    const g = new THREE.IcosahedronGeometry(r, 0);
    g.scale(1, 0.8, 1);
    g.translate(x, y, z);
    geoms.push(g);
  }
  return mergeGeoms(geoms);
}

function lampBodyGeometry() {
  const geoms = [];
  geoms.push(cyl(0.065, 0.09, 4.2, 6, 0, 2.1, 0));
  geoms.push(box(0.9, 0.075, 0.075, 0.45, 4.12, 0));
  geoms.push(box(0.16, 0.12, 0.16, 0.9, 4.02, 0));
  return mergeGeoms(geoms);
}

function lampHeadGeometry() {
  const g = new THREE.BoxGeometry(0.34, 0.12, 0.22);
  g.translate(0.9, 3.98, 0);
  return g;
}

function benchGeometry() {
  const geoms = [];
  geoms.push(box(1.6, 0.08, 0.45, 0, 0.45, 0));
  geoms.push(box(1.6, 0.5, 0.06, 0, 0.72, -0.2));
  for (const x of [-0.65, 0.65]) {
    geoms.push(box(0.08, 0.45, 0.08, x, 0.225, -0.16));
    geoms.push(box(0.08, 0.45, 0.08, x, 0.225, 0.16));
  }
  return mergeGeoms(geoms);
}

function binGeometry() {
  const geoms = [];
  geoms.push(cyl(0.27, 0.24, 0.72, 8, 0, 0.36, 0));
  geoms.push(cyl(0.29, 0.29, 0.06, 8, 0, 0.75, 0));
  return mergeGeoms(geoms);
}

function mailboxGeometry() {
  const geoms = [];
  geoms.push(box(0.08, 1.05, 0.08, 0, 0.525, 0));
  geoms.push(box(0.36, 0.26, 0.5, 0, 1.18, 0));
  geoms.push(box(0.4, 0.05, 0.54, 0, 1.33, 0));
  return mergeGeoms(geoms);
}

function hydrantGeometry() {
  const geoms = [];
  geoms.push(cyl(0.13, 0.15, 0.55, 8, 0, 0.275, 0));
  geoms.push(cyl(0.16, 0.16, 0.06, 8, 0, 0.58, 0));
  geoms.push(cyl(0.05, 0.05, 0.08, 6, 0, 0.64, 0));
  const side = cyl(0.055, 0.055, 0.24, 6, 0, 0.38, 0);
  side.rotateZ(Math.PI / 2);
  geoms.push(side);
  return mergeGeoms(geoms);
}

function newsBoxGeometry() {
  const geoms = [];
  geoms.push(box(0.46, 0.9, 0.4, 0, 0.45, 0, '#3f6f8a'));
  geoms.push(box(0.32, 0.38, 0.02, 0, 0.62, 0.205, '#1b2a33'));
  geoms.push(box(0.5, 0.05, 0.44, 0, 0.92, 0, '#2b4d60'));
  return mergeGeoms(geoms);
}

function poleGeometry() {
  const geoms = [];
  geoms.push(cyl(0.1, 0.14, 7.5, 6, 0, 3.75, 0));
  geoms.push(box(1.7, 0.1, 0.1, 0, 6.8, 0));
  geoms.push(cyl(0.035, 0.035, 0.16, 5, -0.7, 6.9, 0));
  geoms.push(cyl(0.035, 0.035, 0.16, 5, 0.7, 6.9, 0));
  return mergeGeoms(geoms);
}

function glowTexture() {
  // Headless (node tests): no canvas, glow discs render untextured.
  if (typeof document === 'undefined') return null;
  const c = document.createElement('canvas');
  c.width = 64;
  c.height = 64;
  const g = c.getContext('2d');
  const grad = g.createRadialGradient(32, 32, 2, 32, 32, 31);
  grad.addColorStop(0, 'rgba(255,220,160,0.95)');
  grad.addColorStop(0.35, 'rgba(255,190,110,0.45)');
  grad.addColorStop(1, 'rgba(255,170,80,0)');
  g.fillStyle = grad;
  g.fillRect(0, 0, 64, 64);
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

// ---------------------------------------------------------------- module ----

export function createVisualDressing({
  scene,
  town,
  groundHeight,
  clearOfBuildings,
  quality = 2,
  seed = 0x5eed1234,
} = {}) {
  const group = new THREE.Group();
  group.name = 'VisualDressing';
  group.userData.rswVisualDressing = true;

  const rng = mulberry32(0x5eed1234);
  const heightAt = typeof groundHeight === 'function' ? groundHeight : () => 0;
  const roads = (town && Array.isArray(town.roads)) ? town.roads : [];
  const buildings = (town && Array.isArray(town.buildings)) ? town.buildings : [];
  // town.json stores building records as { pts, ... }; the live game stores
  // bare point arrays in town.buildings. Accept both.
  const buildingPts = buildings
    .map(rec => (Array.isArray(rec) ? rec : (rec && rec.pts)))
    .filter(pts => Array.isArray(pts) && pts.length >= 3);
  const buildingBB = (town && Array.isArray(town.buildingBB))
    ? town.buildingBB
    : buildingPts.map(pts => {
      let minx = Infinity, maxx = -Infinity, miny = Infinity, maxy = -Infinity;
      for (const [x, y] of pts) {
        if (x < minx) minx = x;
        if (x > maxx) maxx = x;
        if (y < miny) miny = y;
        if (y > maxy) maxy = y;
      }
      return [minx, maxx, miny, maxy];
    });
  const water = (town && Array.isArray(town.water)) ? town.water : [];

  const focus = findFocus(town, buildingBB, roads);
  const roadGrid = new SpatialGrid(24);
  const buildingGrid = new SpatialGrid(24);
  const waterPolys = [];
  const waterLines = [];

  for (let i = 0; i < roads.length; i++) {
    const road = roads[i];
    const pts = road && road.pts;
    if (!Array.isArray(pts) || pts.length < 2) continue;
    const width = roadWidth(road);
    for (let j = 0; j < pts.length - 1; j++) {
      const a = pts[j], b = pts[j + 1];
      if (!a || !b) continue;
      const seg = {
        ax: a[0], ay: a[1], bx: b[0], by: b[1],
        width, roadIndex: i, s: j,
      };
      const pad = width / 2 + 12;
      roadGrid.insertBox(
        Math.min(a[0], b[0]) - pad, Math.max(a[0], b[0]) + pad,
        Math.min(a[1], b[1]) - pad, Math.max(a[1], b[1]) + pad,
        seg,
      );
    }
  }

  for (let i = 0; i < buildingBB.length; i++) {
    const bb = buildingBB[i];
    if (!bb || bb.length < 4) continue;
    buildingGrid.insertBox(bb[0] - 3, bb[1] + 3, bb[2] - 3, bb[3] + 3, bb);
  }

  for (const rec of water) {
    // town.json water records carry {kind, water, name, pts}; legacy bare
    // polylines are still accepted. Clearance follows the real channel
    // width (data/game/water.json defaults), not a flat 2.5 m, so dressing
    // never plants in First Creek or on Weaver Branch's banks.
    const line = Array.isArray(rec) ? rec : (rec && rec.pts);
    if (!Array.isArray(line) || line.length < 2) continue;
    const closed = rec && !Array.isArray(rec)
      ? rec.kind === 'water_area'
      : line.length > 2
        && Math.hypot(line[0][0] - line[line.length - 1][0],
          line[0][1] - line[line.length - 1][1]) < 2;
    if (closed) {
      waterPolys.push(line);
    } else {
      const cls = rec && !Array.isArray(rec) ? rec.water : 'stream';
      const clear = cls === 'river' ? 9.5 : 4.5;
      waterLines.push({ pts: line, clear });
    }
  }

  function isClear(x, y, radius, opts = {}) {
    if (!Number.isFinite(x) || !Number.isFinite(y)) return false;
    // The game's internal clearOfBuildings(index, x, y, r) has a different
    // signature. Only use a simple (x, y, r) callback here; the town grids
    // below are the authoritative check either way.
    if (typeof clearOfBuildings === 'function' && clearOfBuildings.length <= 3
        && clearOfBuildings(x, y, radius) === false) return false;

    const bQuery = buildingGrid.query(x, y, radius + 2);
    for (const bb of bQuery) {
      if (x > bb[0] - radius && x < bb[1] + radius
          && y > bb[2] - radius && y < bb[3] + radius) return false;
    }

    const roadClear = opts.roadClear !== undefined ? opts.roadClear : 0.35;
    const rQuery = roadGrid.query(x, y, radius + 14);
    for (const seg of rQuery) {
      const d = distancePointSegment(x, y, seg.ax, seg.ay, seg.bx, seg.by);
      if (d < seg.width / 2 + roadClear) return false;
    }

    for (const poly of waterPolys) {
      if (pointInPolygon(x, y, poly)) return false;
    }
    for (const { pts: line, clear } of waterLines) {
      for (let i = 0; i < line.length - 1; i++) {
        const a = line[i], b = line[i + 1];
        if (distancePointSegment(x, y, a[0], a[1], b[0], b[1]) < clear) return false;
      }
    }

    if (opts.maxSlope !== undefined) {
      const h0 = heightAt(x, y);
      const hx = heightAt(x + 1.5, y);
      const hy = heightAt(x, y + 1.5);
      if (!Number.isFinite(h0) || !Number.isFinite(hx) || !Number.isFinite(hy)) return false;
      const slope = Math.max(Math.abs(hx - h0), Math.abs(hy - h0));
      if (slope > opts.maxSlope) return false;
    }
    return true;
  }

  function shuffledRoadIndices() {
    const idx = [];
    for (let i = 0; i < roads.length; i++) idx.push(i);
    for (let i = idx.length - 1; i > 0; i--) {
      const j = Math.floor(rng() * (i + 1));
      const t = idx[i]; idx[i] = idx[j]; idx[j] = t;
    }
    return idx;
  }

  const roadFocusDist = roads.map(road => {
    const pts = road && road.pts;
    if (!Array.isArray(pts) || !pts.length) return Infinity;
    let best = Infinity;
    for (const p of pts) {
      const d = Math.hypot(p[0] - focus.x, p[1] - focus.y);
      if (d < best) best = d;
    }
    return best;
  });

  function collectRoadCandidates(opts) {
    const out = [];
    const order = shuffledRoadIndices();
    // Sample the roads nearest the player first. The cap then fills with
    // useful downtown detail instead of random far-away shoulders.
    order.sort((a, b) => roadFocusDist[a] - roadFocusDist[b]);
    const cap = opts.cap || 0;
    const maxDist = opts.maxDist !== undefined ? opts.maxDist : Infinity;
    const spacing = opts.spacing || 12;
    const marginMin = opts.marginMin !== undefined ? opts.marginMin : 1.2;
    const marginMax = opts.marginMax !== undefined ? opts.marginMax : 3;
    const clearRadius = opts.clearRadius !== undefined ? opts.clearRadius : 0.8;
    const roadClear = opts.roadClear !== undefined ? opts.roadClear : 0.8;
    const maxSlope = opts.maxSlope !== undefined ? opts.maxSlope : 0.55;
    // Focus-biased passes sample a larger pool before thinning by distance.
    const poolCap = opts.focusBias ? cap * 6 : cap * 2;

    for (const ri of order) {
      const road = roads[ri];
      const pts = road && road.pts;
      if (!Array.isArray(pts) || pts.length < 2) continue;
      const width = roadWidth(road);
      for (let j = 0; j < pts.length - 1; j++) {
        const a = pts[j], b = pts[j + 1];
        if (!a || !b) continue;
        const dx = b[0] - a[0], dy = b[1] - a[1];
        const len = Math.hypot(dx, dy);
        if (len < 0.5) continue;
        const tx = dx / len, ty = dy / len;
        const nx = -ty, ny = tx;
        const start = rng() * spacing;
        for (let d = start; d < len; d += spacing) {
          const t = d / len;
          const px = a[0] + dx * t;
          const py = a[1] + dy * t;
          if (Math.hypot(px - focus.x, py - focus.y) > maxDist) continue;
          const side = rng() < 0.5 ? -1 : 1;
          const off = width / 2 + marginMin + rng() * (marginMax - marginMin);
          const x = px + nx * side * off;
          const y = py + ny * side * off;
          if (!isClear(x, y, clearRadius, { roadClear, maxSlope })) continue;
          out.push({
            x, y, side, nx: nx * side, ny: ny * side,
            tx, ty, roadIndex: ri, s: d, width, edge: off - width / 2,
          });
          if (out.length >= poolCap) break;
        }
        if (out.length >= poolCap) break;
      }
      if (out.length >= poolCap) break;
    }
    // Deterministic shuffle so the cap is not just the first roads.
    for (let i = out.length - 1; i > 0; i--) {
      const j = Math.floor(rng() * (i + 1));
      const t = out[i]; out[i] = out[j]; out[j] = t;
    }
    if (opts.focusBias) {
      // Denser near the start area, thinner out toward the fog: each
      // candidate survives with probability 1 / (1 + (d / r0)^k).
      const r0 = opts.focusBias.radius || 60;
      const k = opts.focusBias.power || 1.6;
      const floor = opts.focusBias.floor || 0.04;
      const kept = [];
      for (const c of out) {
        const d = Math.hypot(c.x - focus.x, c.y - focus.y);
        const p = Math.max(floor, 1 / (1 + Math.pow(d / r0, k)));
        if (rng() < p) kept.push(c);
      }
      return kept.slice(0, cap);
    }
    return out.slice(0, cap);
  }

  function collectGroundCandidates(opts) {
    const out = [];
    const cap = opts.cap || 0;
    const radius = opts.radius || 280;
    const attempts = opts.attempts || cap * 8;
    for (let i = 0; i < attempts && out.length < cap; i++) {
      const a = rng() * Math.PI * 2;
      const r = Math.sqrt(rng()) * radius;
      const x = focus.x + Math.cos(a) * r;
      const y = focus.y + Math.sin(a) * r;
      if (!isClear(x, y, opts.clearRadius || 1, {
        roadClear: opts.roadClear !== undefined ? opts.roadClear : 1.2,
        maxSlope: opts.maxSlope !== undefined ? opts.maxSlope : 0.6,
      })) continue;
      out.push({ x, y });
    }
    return out;
  }

  // Field grass: open ground in every direction, packed tighter near the start
  // area (r = radius * rng^bias) so the field around the rider reads as grass.
  function collectFieldGrass(opts) {
    const out = [];
    const cap = opts.cap || 0;
    const radius = opts.radius || 85;
    const bias = opts.bias || 1.4;
    const attempts = opts.attempts || cap * 6;
    for (let i = 0; i < attempts && out.length < cap; i++) {
      const a = rng() * Math.PI * 2;
      const r = Math.pow(rng(), bias) * radius;
      const x = focus.x + Math.cos(a) * r;
      const y = focus.y + Math.sin(a) * r;
      if (!isClear(x, y, opts.clearRadius || 0.3, {
        roadClear: opts.roadClear !== undefined ? opts.roadClear : 0.12,
        maxSlope: opts.maxSlope !== undefined ? opts.maxSlope : 0.85,
      })) continue;
      out.push({ x, y, nx: 0, ny: 0, tx: 0, ty: 0, edge: 99 });
    }
    return out;
  }

  // ------------------------------------------------------------- placement --
  // Grass meets the road edge instead of stopping short: a few clumps sprout
  // in the ragged rim (roadClear negative), then shorten and dry toward it.
  const grassShoulder = collectRoadCandidates({
    cap: 1500, spacing: 1.3, marginMin: -0.12, marginMax: 3.2,
    clearRadius: 0.24, roadClear: -0.28, maxDist: 480, maxSlope: 0.85,
    focusBias: { radius: 60, power: 1.35, floor: 0.035 },
  });
  const grassField = collectFieldGrass({
    cap: Math.max(0, CAPS.grass - grassShoulder.length),
    radius: 85, bias: 1.4, clearRadius: 0.3, roadClear: 0.12, maxSlope: 0.85,
  });
  const grass = grassShoulder.concat(grassField);
  const flowers = collectRoadCandidates({
    cap: CAPS.flowers, spacing: 13, marginMin: 1.0, marginMax: 3.0,
    clearRadius: 0.35, roadClear: 0.25, maxDist: 420, maxSlope: 0.7,
  });
  const rocks = collectGroundCandidates({
    cap: CAPS.rocks, radius: 320, attempts: 900, clearRadius: 0.9,
    roadClear: 1.0, maxSlope: 0.75,
  });
  const bushes = collectGroundCandidates({
    cap: CAPS.bushes, radius: 340, attempts: 800, clearRadius: 1.3,
    roadClear: 1.4, maxSlope: 0.7,
  });

  const lamps = collectRoadCandidates({
    cap: CAPS.lamps, spacing: 24, marginMin: 1.0, marginMax: 1.8,
    clearRadius: 0.45, roadClear: 0.35, maxDist: 300, maxSlope: 0.6,
  });
  const benches = collectRoadCandidates({
    cap: CAPS.benches, spacing: 38, marginMin: 3.2, marginMax: 5.2,
    clearRadius: 1.2, roadClear: 1.0, maxDist: 230, maxSlope: 0.45,
  });
  const bins = collectRoadCandidates({
    cap: CAPS.bins, spacing: 52, marginMin: 2.0, marginMax: 3.6,
    clearRadius: 0.8, roadClear: 0.9, maxDist: 230, maxSlope: 0.45,
  });
  const mailboxes = collectRoadCandidates({
    cap: CAPS.mailboxes, spacing: 64, marginMin: 2.0, marginMax: 3.6,
    clearRadius: 0.7, roadClear: 0.9, maxDist: 280, maxSlope: 0.5,
  });
  const hydrants = collectRoadCandidates({
    cap: CAPS.hydrants, spacing: 74, marginMin: 1.5, marginMax: 2.8,
    clearRadius: 0.7, roadClear: 0.8, maxDist: 280, maxSlope: 0.5,
  });
  const news = collectRoadCandidates({
    cap: CAPS.news, spacing: 46, marginMin: 2.0, marginMax: 3.4,
    clearRadius: 0.8, roadClear: 0.9, maxDist: 220, maxSlope: 0.45,
  });
  const poles = collectRoadCandidates({
    cap: CAPS.poles, spacing: 42, marginMin: 5.5, marginMax: 8.0,
    clearRadius: 1.4, roadClear: 1.2, maxDist: 420, maxSlope: 0.65,
  });

  // Keep the larger street props from stacking on one another. Grass,
  // flowers, rocks and bushes are small and may share a shoulder.
  const occupied = [];
  function separate(list, minDist) {
    const out = [];
    for (const p of list) {
      let ok = true;
      for (const q of occupied) {
        if (Math.hypot(p.x - q.x, p.y - q.y) < minDist) { ok = false; break; }
      }
      if (!ok) continue;
      occupied.push(p);
      out.push(p);
    }
    return out;
  }
  const lampsPlaced = separate(lamps, 2.2);
  const benchesPlaced = separate(benches, 2.0);
  const binsPlaced = separate(bins, 1.2);
  const mailboxesPlaced = separate(mailboxes, 1.0);
  const hydrantsPlaced = separate(hydrants, 1.0);
  const newsPlaced = separate(news, 1.2);
  const polesPlaced = separate(poles, 3.0);

  // --------------------------------------------------------------- meshes --
  const meshes = [];
  const disposables = [];

  // Ground height can be missing or NaN while the DEM is still loading. A
  // non-finite Y would poison an InstancedMesh bounding sphere and hide the
  // whole batch, so fall back to 0 for those rare points.
  function safeHeight(x, y) {
    const h = heightAt(x, y);
    return Number.isFinite(h) ? h : 0;
  }

  function addInstanced(name, geometry, material, items, opts = {}) {
    if (!items.length) {
      geometry.dispose();
      material.dispose();
      return null;
    }
    const mesh = new THREE.InstancedMesh(geometry, material, items.length);
    mesh.name = 'Dressing_' + name;
    mesh.castShadow = opts.castShadow === true;
    mesh.receiveShadow = opts.receiveShadow !== false;
    mesh.frustumCulled = true;
    mesh.instanceMatrix.setUsage(THREE.StaticDrawUsage);
    mesh.userData.rswDressingType = name;
    mesh.userData.rswDressingMax = items.length;
    const m = new THREE.Matrix4();
    const q = new THREE.Quaternion();
    const pos = new THREE.Vector3();
    const scl = new THREE.Vector3();
    const euler = new THREE.Euler();
    for (let i = 0; i < items.length; i++) {
      const it = items[i];
      const y = safeHeight(it.x, it.y) + (opts.yOffset || 0);
      pos.set(it.x, y, -it.y);
      euler.set(0, it.yaw || 0, 0);
      q.setFromEuler(euler);
      const s = it.scale || 1;
      scl.set(s * (it.sx || 1), s * (it.sy || 1), s * (it.sz || 1));
      m.compose(pos, q, scl);
      mesh.setMatrixAt(i, m);
      if (it.color) mesh.setColorAt(i, it.color);
    }
    mesh.instanceMatrix.needsUpdate = true;
    if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
    mesh.computeBoundingSphere();
    group.add(mesh);
    meshes.push(mesh);
    disposables.push(geometry, material);
    return mesh;
  }

  const grassMat = new THREE.MeshStandardMaterial({
    color: 0xffffff, roughness: 1, metalness: 0, side: THREE.DoubleSide,
    vertexColors: true, fog: true,
  });
  grassMat.onBeforeCompile = (shader) => {
    shader.uniforms.uGrassTime = grassUniforms.uGrassTime;
    shader.uniforms.uGrassPlayer = grassUniforms.uGrassPlayer;
    shader.vertexShader = shader.vertexShader
      .replace('#include <common>', '#include <common>\nuniform float uGrassTime;\nuniform vec3 uGrassPlayer;')
      .replace('#include <begin_vertex>', '#include <begin_vertex>\n' + GRASS_WIND_VERT);
  };
  grassMat.customProgramCacheKey = () => 'rsw-grass-wind-v1';
  const flowerMat = new THREE.MeshStandardMaterial({
    color: 0xffffff, roughness: 0.9, metalness: 0, side: THREE.DoubleSide,
    vertexColors: true,
  });
  const rockMat = new THREE.MeshStandardMaterial({
    color: 0xffffff, roughness: 0.95, metalness: 0, flatShading: true,
  });
  const bushMat = new THREE.MeshStandardMaterial({
    color: 0xffffff, roughness: 0.95, metalness: 0, flatShading: true,
  });
  const lampBodyMat = new THREE.MeshStandardMaterial({
    color: 0x2a3034, roughness: 0.55, metalness: 0.45,
  });
  // Lamp head materials are per seeded state bucket (see lampBuckets below):
  // dead heads are dark glass, live heads carry the sodium emissive.
  const benchMat = new THREE.MeshStandardMaterial({
    color: 0x6b4a32, roughness: 0.85, metalness: 0.05,
  });
  const binMat = new THREE.MeshStandardMaterial({
    color: 0x2f4a3a, roughness: 0.8, metalness: 0.15,
  });
  const mailboxMat = new THREE.MeshStandardMaterial({
    color: 0x4a5a6a, roughness: 0.6, metalness: 0.3,
  });
  const hydrantMat = new THREE.MeshStandardMaterial({
    color: 0xb23a2e, roughness: 0.55, metalness: 0.1,
  });
  const newsMat = new THREE.MeshStandardMaterial({
    color: 0xffffff, roughness: 0.7, metalness: 0.1, vertexColors: true,
  });
  const poleMat = new THREE.MeshStandardMaterial({
    color: 0x4a3a2a, roughness: 0.95, metalness: 0,
  });

  const grassItems = grass.map(p => {
    const gap = Math.max(0, Number.isFinite(p.edge) ? p.edge : 2.6);
    const near = Math.max(0, 1 - gap / 1.8); // 1 at the edge, 0 past 1.8 m
    const dry = Math.max(0, 1 - gap / 1.4);  // straw blend toward the edge
    const baseScale = 0.8 + rng() * 0.6;
    const hueGreen = 0.235 + rng() * 0.05;
    const satGreen = 0.34 + rng() * 0.18;
    const lightGreen = 0.26 + rng() * 0.14;
    // Jitter along the shoulder and outward only, so a clump never steps
    // into the road; yaw stays 0 so the wind shader can push along world x/z.
    const jitterT = (rng() - 0.5) * 1.4;
    const jitterN = rng() * 0.5;
    const gx = p.x + (p.tx || 0) * jitterT + (p.nx || 0) * jitterN;
    const gy = p.y + (p.ty || 0) * jitterT + (p.ny || 0) * jitterN;
    // Low-frequency patch noise: colour drifts in soft swathes, not per tuft.
    const patch = valueNoise2(p.x * 0.035 + 3.1, p.y * 0.035 - 7.4);
    // Shorten and dry near the road edge; stay the same green as the terrain
    // grass palette out in the field.
    const hue = (hueGreen + (patch - 0.5) * 0.028) * (1 - dry) + (0.14 + rng() * 0.025) * dry;
    const sat = satGreen * (1 - 0.32 * dry);
    const light = Math.min(0.54,
      (lightGreen + 0.03 * dry + (patch - 0.5) * 0.03) * (0.94 + patch * 0.12));
    return {
      x: gx, y: gy, yaw: 0, yOffset: 0.02,
      scale: baseScale * (1 - 0.38 * near),
      sx: 0.82 + rng() * 0.36, sy: 0.86 + rng() * 0.3, sz: 0.82 + rng() * 0.36,
      color: new THREE.Color().setHSL(hue, sat, light),
    };
  });
  // Nearest-to-focus first: the tier 0 / tier 1 count prefixes then show the
  // clumps around the start area instead of remote shoulders.
  grassItems.sort((a, b) => {
    const da = (a.x - focus.x) * (a.x - focus.x) + (a.y - focus.y) * (a.y - focus.y);
    const db = (b.x - focus.x) * (b.x - focus.x) + (b.y - focus.y) * (b.y - focus.y);
    return da - db;
  });
  const flowerItems = flowers.map(p => ({
    x: p.x, y: p.y, yaw: rng() * Math.PI * 2,
    scale: 0.7 + rng() * 0.7,
    color: new THREE.Color().setHSL(rng() < 0.5 ? 0.12 : 0.92, 0.55 + rng() * 0.3, 0.62 + rng() * 0.18),
  }));
  const rockItems = rocks.map(p => ({
    x: p.x, y: p.y, yaw: rng() * Math.PI * 2,
    scale: 0.55 + rng() * 1.1,
    sx: 0.8 + rng() * 0.5, sy: 0.6 + rng() * 0.5, sz: 0.8 + rng() * 0.5,
    color: new THREE.Color().setHSL(0.08 + rng() * 0.04, 0.08 + rng() * 0.1, 0.38 + rng() * 0.18),
  }));
  const bushItems = bushes.map(p => ({
    x: p.x, y: p.y, yaw: rng() * Math.PI * 2,
    scale: 0.6 + rng() * 0.8,
    color: new THREE.Color().setHSL(0.26 + rng() * 0.05, 0.3 + rng() * 0.2, 0.24 + rng() * 0.12),
  }));

  function faceRoadYaw(p) {
    // Local +Z faces the road. Map normal points away from the road.
    const dx = -p.nx;
    const dz = p.ny;
    return Math.atan2(dx, dz);
  }

  const lampItems = lampsPlaced.map(p => ({
    x: p.x, y: p.y,
    yaw: Math.atan2(-p.ny, -p.nx), // local +X arm points at the road
    scale: 1,
    // Stable key: a lamp keeps its seeded fate across sessions/quality.
    lamp: lampStateFor(seed, Math.round(p.x) + ',' + Math.round(p.y)),
  }));
  const lampCounts = { total: lampItems.length, dead: 0, flicker: 0, dim: 0, steady: 0 };
  for (const it of lampItems) lampCounts[it.lamp.state] += 1;
  const benchItems = benchesPlaced.map(p => ({
    x: p.x, y: p.y, yaw: faceRoadYaw(p), scale: 1,
  }));
  const binItems = binsPlaced.map(p => ({
    x: p.x, y: p.y, yaw: rng() * Math.PI * 2, scale: 0.9 + rng() * 0.2,
  }));
  const mailboxItems = mailboxesPlaced.map(p => ({
    x: p.x, y: p.y, yaw: faceRoadYaw(p), scale: 1,
  }));
  const hydrantItems = hydrantsPlaced.map(p => ({
    x: p.x, y: p.y, yaw: rng() * Math.PI * 2, scale: 1,
  }));
  const newsItems = newsPlaced.map(p => ({
    x: p.x, y: p.y, yaw: faceRoadYaw(p), scale: 1,
  }));
  const poleItems = polesPlaced.map(p => ({
    x: p.x, y: p.y, yaw: Math.atan2(p.ny, p.nx), scale: 1,
  }));

  const grassMesh = addInstanced('grass', grassGeometry(), grassMat, grassItems, {
    castShadow: false, receiveShadow: true,
  });
  const flowerMesh = addInstanced('flowers', flowerGeometry(), flowerMat, flowerItems, {
    castShadow: false, receiveShadow: true,
  });
  const rockMesh = addInstanced('rocks', rockGeometry(), rockMat, rockItems, {
    castShadow: false, receiveShadow: true,
  });
  const bushMesh = addInstanced('bushes', bushGeometry(), bushMat, bushItems, {
    castShadow: false, receiveShadow: true,
  });
  const lampBodyMesh = addInstanced('lampBodies', lampBodyGeometry(), lampBodyMat, lampItems, {
    castShadow: true, receiveShadow: true,
  });
  // Lamp heads split by seeded state so dead lamps stay dark while a few
  // flicker. Flicker lamps get 4 phase buckets (cap is 26 lamps, ~4-5
  // flicker, so a bucket is usually one lamp); each bucket is one instanced
  // mesh + one emissive material. No new lights, ever.
  const lampBuckets = [];
  {
    const byBucket = new Map();
    for (const it of lampItems) {
      const name = it.lamp.state === 'flicker'
        ? 'flicker' + (Math.floor(it.lamp.phase) % 4)
        : it.lamp.state;
      if (!byBucket.has(name)) byBucket.set(name, []);
      byBucket.get(name).push(it);
    }
    for (const [name, items] of byBucket) {
      const dead = name === 'dead';
      const headMat = new THREE.MeshStandardMaterial({
        color: dead ? 0x23282b : 0xffd9a0,
        emissive: items[0].lamp.emissive,
        emissiveIntensity: 0,
        roughness: 0.4, metalness: 0.1,
      });
      const mesh = addInstanced('lampHeads_' + name, lampHeadGeometry(), headMat, items, {
        castShadow: false, receiveShadow: false,
      });
      if (mesh) lampBuckets.push({ name, items, headMat, glowMat: null, glowMesh: null });
    }
  }
  const benchMesh = addInstanced('benches', benchGeometry(), benchMat, benchItems, {
    castShadow: true, receiveShadow: true,
  });
  const binMesh = addInstanced('bins', binGeometry(), binMat, binItems, {
    castShadow: true, receiveShadow: true,
  });
  const mailboxMesh = addInstanced('mailboxes', mailboxGeometry(), mailboxMat, mailboxItems, {
    castShadow: true, receiveShadow: true,
  });
  const hydrantMesh = addInstanced('hydrants', hydrantGeometry(), hydrantMat, hydrantItems, {
    castShadow: true, receiveShadow: true,
  });
  const newsMesh = addInstanced('newsBoxes', newsBoxGeometry(), newsMat, newsItems, {
    castShadow: true, receiveShadow: true,
  });
  const poleMesh = addInstanced('utilityPoles', poleGeometry(), poleMat, poleItems, {
    castShadow: true, receiveShadow: true,
  });

  // Soft ground pools under the lamps that still burn. One instanced disc
  // mesh per live bucket, additive; dead lamps get no pool at all.
  const glowTex = glowTexture();
  const glowMeshes = [];
  for (const bucket of lampBuckets) {
    if (bucket.name === 'dead') continue;
    const glowMat = new THREE.MeshBasicMaterial({
      map: glowTex, color: 0xffc36b, transparent: true, opacity: 0,
      blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide,
      fog: false,
    });
    const glowGeo = new THREE.CircleGeometry(1.55, 16);
    glowGeo.rotateX(-Math.PI / 2);
    const glowMesh = new THREE.InstancedMesh(glowGeo, glowMat, Math.max(1, bucket.items.length));
    glowMesh.name = 'Dressing_lampGlow_' + bucket.name;
    glowMesh.castShadow = false;
    glowMesh.receiveShadow = false;
    glowMesh.frustumCulled = true;
    glowMesh.visible = false;
    glowMesh.userData.rswDressingType = 'lampGlow';
    glowMesh.userData.rswDressingMax = bucket.items.length;
    const m = new THREE.Matrix4();
    const q = new THREE.Quaternion();
    const pos = new THREE.Vector3();
    const scl = new THREE.Vector3(1, 1, 1);
    for (let i = 0; i < bucket.items.length; i++) {
      const it = bucket.items[i];
      pos.set(it.x, safeHeight(it.x, it.y) + 0.035, -it.y);
      m.compose(pos, q, scl);
      glowMesh.setMatrixAt(i, m);
    }
    glowMesh.instanceMatrix.needsUpdate = true;
    glowMesh.computeBoundingSphere();
    group.add(glowMesh);
    meshes.push(glowMesh);
    disposables.push(glowGeo, glowMat);
    bucket.glowMat = glowMat;
    bucket.glowMesh = glowMesh;
    glowMeshes.push(glowMesh);
  }
  disposables.push(glowTex);

  // Utility wires: one LineSegments draw call, grouped by road.
  const wirePositions = [];
  const byRoad = new Map();
  for (const p of polesPlaced) {
    let list = byRoad.get(p.roadIndex);
    if (!list) { list = []; byRoad.set(p.roadIndex, list); }
    list.push(p);
  }
  for (const list of byRoad.values()) {
    list.sort((a, b) => a.s - b.s);
    for (let i = 0; i < list.length - 1; i++) {
      const a = list[i], b = list[i + 1];
      const dist = Math.hypot(b.x - a.x, b.y - a.y);
      if (dist < 4 || dist > 70) continue;
      let blocked = false;
      for (const bb of buildingBB) {
        if (segmentIntersectsBB(a.x, a.y, b.x, b.y, bb, 0.6)) { blocked = true; break; }
      }
      if (blocked) continue;
      const ya = safeHeight(a.x, a.y);
      const yb = safeHeight(b.x, b.y);
      for (const wireH of [6.65, 6.95]) {
        const sag = 0.32;
        const steps = 6;
        for (let k = 0; k < steps; k++) {
          const t0 = k / steps, t1 = (k + 1) / steps;
          const x0 = lerp(a.x, b.x, t0), y0 = lerp(a.y, b.y, t0);
          const x1 = lerp(a.x, b.x, t1), y1 = lerp(a.y, b.y, t1);
          const h0 = lerp(ya, yb, t0) + wireH - Math.sin(Math.PI * t0) * sag;
          const h1 = lerp(ya, yb, t1) + wireH - Math.sin(Math.PI * t1) * sag;
          wirePositions.push(x0, h0, -y0, x1, h1, -y1);
        }
      }
    }
  }
  let wireMesh = null;
  if (wirePositions.length) {
    const wireGeo = new THREE.BufferGeometry();
    wireGeo.setAttribute('position', new THREE.Float32BufferAttribute(wirePositions, 3));
    const wireMat = new THREE.LineBasicMaterial({
      color: 0x2a2a2a, transparent: true, opacity: 0.55,
    });
    wireMesh = new THREE.LineSegments(wireGeo, wireMat);
    wireMesh.name = 'Dressing_wires';
    wireMesh.frustumCulled = true;
    group.add(wireMesh);
    meshes.push(wireMesh);
    disposables.push(wireGeo, wireMat);
  }

  if (scene && typeof scene.add === 'function') scene.add(group);

  let currentQuality = clamp(Math.round(quality), 0, 2);
  let night = 0;
  let dreadLevel = 0;
  let lampTime = 0;
  let windTime = 0;
  let disposed = false;

  // Drive bucket emissive + glow from dread.js pure math. Flicker buckets
  // follow their representative lamp (usually the only lamp in the bucket);
  // dim/steady average their lamps. No allocations.
  function applyLampEmissive() {
    for (const bucket of lampBuckets) {
      let emissive = 0;
      let glow = 0;
      if (bucket.name.startsWith('flicker') || bucket.items.length === 1) {
        const lamp = bucket.items[0].lamp;
        emissive = lampEmissiveIntensity(lamp, lampTime, { night, dread: dreadLevel });
        glow = lampGlowOpacity(lamp, lampTime, { night, dread: dreadLevel });
      } else {
        for (const it of bucket.items) {
          emissive += lampEmissiveIntensity(it.lamp, lampTime, { night, dread: dreadLevel });
          glow += lampGlowOpacity(it.lamp, lampTime, { night, dread: dreadLevel });
        }
        emissive /= bucket.items.length;
        glow /= bucket.items.length;
      }
      bucket.headMat.emissiveIntensity = emissive;
      if (bucket.glowMat) bucket.glowMat.opacity = glow;
    }
  }

  function applyQuality() {
    const factor = QUALITY_FACTOR[currentQuality];
    // Tier 0 keeps the cheap grass crop; every other prop still hides at
    // tier 0 so the phone boot frame stays at the old draw/tri budget +1.
    group.visible = true;
    for (const mesh of meshes) {
      if (!mesh || !mesh.userData) continue;
      const type = mesh.userData.rswDressingType;
      if (type === 'grass') {
        mesh.visible = true;
        mesh.count = Math.min(mesh.userData.rswDressingMax, GRASS_TIER_COUNT[currentQuality]);
        continue;
      }
      if (currentQuality === 0) {
        mesh.visible = false;
        mesh.count = 0;
        continue;
      }
      if (type === 'lampGlow') {
        mesh.visible = night > 0.02;
        mesh.count = Math.max(0, Math.floor(mesh.userData.rswDressingMax * factor));
        continue;
      }
      if (mesh.isInstancedMesh) {
        mesh.visible = true;
        mesh.count = Math.max(0, Math.floor(mesh.userData.rswDressingMax * factor));
      }
    }
    if (wireMesh) wireMesh.visible = currentQuality > 0;
  }

  function setNight(t) {
    if (disposed) return night;
    const n = Number(t);
    night = clamp(Number.isFinite(n) ? n : 0, 0, 1);
    applyLampEmissive();
    for (const glowMesh of glowMeshes) {
      glowMesh.visible = currentQuality > 0 && night > 0.02;
    }
    return night;
  }

  function setQuality(level) {
    if (disposed) return currentQuality;
    const n = Number(level);
    currentQuality = clamp(Math.round(Number.isFinite(n) ? n : 2), 0, 2);
    applyQuality();
    return currentQuality;
  }

  function setPreset(name) {
    if (disposed) return;
    if (Object.prototype.hasOwnProperty.call(NIGHT_PRESETS, name)) {
      setNight(NIGHT_PRESETS[name]);
    }
  }

  function setDread(t) {
    if (disposed) return dreadLevel;
    const n = Number(t);
    dreadLevel = clamp(Number.isFinite(n) ? n : 0, 0, 1);
    applyLampEmissive();
    return dreadLevel;
  }

  function update(dt, camera, player) {
    // No per-frame allocations. Placement is static; lamp emissive animates
    // at night and the grass wind clock ticks every frame. The player
    // position feeds the grass bend-away uniform (map y -> world -z).
    if (disposed) return dt;
    const step = clamp(Number(dt) || 0, 0, 0.25);
    lampTime += step;
    windTime += step;
    grassUniforms.uGrassTime.value = windTime;
    if (player && Number.isFinite(player.x) && Number.isFinite(player.y)) {
      grassUniforms.uGrassPlayer.value.set(player.x, 0, -player.y);
    }
    if (night > 0.02 && currentQuality > 0) applyLampEmissive();
    return dt;
  }

  function debug() {
    let drawCalls = 0;
    let triangles = 0;
    const counts = {};
    for (const mesh of meshes) {
      if (!mesh || mesh.visible === false) continue;
      const type = mesh.userData.rswDressingType || mesh.name;
      const count = mesh.isInstancedMesh ? mesh.count : 1;
      counts[type] = count;
      if (count <= 0) continue;
      drawCalls += 1;
      if (mesh.geometry && mesh.isLineSegments !== true) {
        const index = mesh.geometry.index;
        const pos = mesh.geometry.getAttribute('position');
        const tris = index ? index.count / 3 : (pos ? pos.count / 3 : 0);
        triangles += tris * count;
      }
    }
    return {
      quality: currentQuality,
      night,
      dread: dreadLevel,
      lamps: { ...lampCounts },
      counts,
      caps: { ...CAPS },
      grass: {
        count: grassMesh ? grassMesh.count : 0,
        tierCounts: [...GRASS_TIER_COUNT],
        windTime: +windTime.toFixed(3),
        player: grassUniforms.uGrassPlayer.value.toArray().map(v => +v.toFixed(2)),
      },
      drawCalls,
      triangles: Math.round(triangles),
      focus: { x: focus.x, y: focus.y },
      roads: roads.length,
      buildings: buildingBB.length,
      disposed,
    };
  }

  function dispose() {
    if (disposed) return;
    disposed = true;
    if (group.parent) group.parent.remove(group);
    const seen = new Set();
    for (const d of disposables) {
      if (!d || seen.has(d)) continue;
      seen.add(d);
      if (typeof d.dispose === 'function') d.dispose();
    }
    group.clear();
    meshes.length = 0;
  }

  applyQuality();
  setNight(0);

  return {
    group,
    update,
    setQuality,
    setNight,
    setDread,
    setPreset,
    dispose,
    debug,
    // Live lamps only (mostly-dead rule): ambient-air moths gather here.
    litLamps: () => lampItems
      .filter(it => it.lamp.state !== 'dead')
      .map(it => ({ mapX: it.x, mapY: it.y, height: safeHeight(it.x, it.y) + 4.4, lit: true, state: it.lamp.state })),
  };
}

function findFocus(town, buildingBB, roads) {
  if (town && town.spawn && Number.isFinite(town.spawn.x) && Number.isFinite(town.spawn.y)) {
    return { x: town.spawn.x, y: town.spawn.y };
  }
  let sx = 0, sy = 0, n = 0;
  for (const bb of buildingBB) {
    if (!bb || bb.length < 4) continue;
    sx += (bb[0] + bb[1]) / 2;
    sy += (bb[2] + bb[3]) / 2;
    n += 1;
  }
  if (n) return { x: sx / n, y: sy / n };
  for (const road of roads) {
    const pts = road && road.pts;
    if (!Array.isArray(pts) || !pts.length) continue;
    for (const p of pts) { sx += p[0]; sy += p[1]; n += 1; }
  }
  return n ? { x: sx / n, y: sy / n } : { x: 0, y: 0 };
}
