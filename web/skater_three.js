// web/skater_three.js — the player skater for Rogersville: After the Quiet,
// built entirely in code (no Blender, no GLB). Only the vendored three.js copy
// in web/ is used, so it runs in the browser and in Node (tests) the same way.
//
// Look (Telltale-style):
//   * warm, muted palette; ink is #1d1411, never pure black; no pure white;
//   * 3 value bands from MeshToonMaterial + a 3-texel gradient map (no gloss);
//   * a small generated 256x256 texture atlas (plaid, canvas, denim, leather,
//     hair, skin, metal, rope) painted into a DataTexture at build time;
//   * hand-painted vertex colours (linear) layered over the atlas;
//   * dark ink outlines: one inverted-hull mesh per part + ink seam geometry.
//
// Frame: +Y up, the skater faces +Z, his left hand is +X. Feet rest at y = 0.
// The skateboard is a separate asset; this module does not model it.
//
// Usage:
//   const skater = createSkater({ pose: 'stand' });
//   scene.add(skater);
//   setSkaterPose(skater, 'skate');   // or 'push'
//   getSkaterStats(skater);           // { triangles, drawCalls, parts, ... }
//
// No per-frame work: nothing here allocates or updates on its own. Call
// setSkaterPose only when the pose changes; the pose solver reuses module
// level scratch vectors and quaternions.

import * as THREE from './three.module.js';

const TAU = Math.PI * 2;

// Triangle budget checked by tests/js/skater_three_test.mjs.
export const SKATER_TRI_BUDGET = 30000;
export const SKATER_POSE_NAMES = ['stand', 'skate', 'push'];

// Part names that are separate nodes for animation (feet, hands, etc.).
export const SKATER_PART_NAMES = [
  'head', 'torso', 'backpack', 'bedroll', 'canteen', 'pelvis',
  'upper_arm_L', 'lower_arm_L', 'hand_L', 'upper_arm_R', 'lower_arm_R', 'hand_R',
  'upper_leg_L', 'lower_leg_L', 'foot_L', 'upper_leg_R', 'lower_leg_R', 'foot_R',
];

// ---------------------------------------------------------------- palette ----
// Muted, warm. Every value is a mid tone: no #000000, no #ffffff.
const C = {
  ink: '#1d1411',
  skin: '#cb9874', hair: '#4a3122', hairL: '#66462f', beard: '#5e4332',
  flannel: '#8f8168',
  canvas: '#a58d61', canvasL: '#b79d6e', canvasD: '#8e7750',
  leather: '#6b4a30', belt: '#4d3423', buckle: '#a08b62', strap: '#66462c',
  boot: '#7d5130', bootD: '#583720', bootL: '#8a5c38', sole: '#2f241e', lace: '#c0a374',
  jeans: '#6f8a9b', jeansLow: '#8098a8', cuff: '#9fb0bb', thread: '#b9c4c7',
  metal: '#8f8b80', cap: '#5a544c',
  roll: '#a48c5c', rollD: '#6f5a3b',
  rope: '#b1996a', glove: '#8c6338', gloveD: '#6e4d2c', bone: '#c9b792',
  dark: '#34271f', eye: '#33241c',
};

const _colTmp = new THREE.Color();
const _lcCache = new Map();
function lc(hex) {
  let c = _lcCache.get(hex);
  if (!c) {
    _colTmp.set(hex); // sRGB -> linear working space
    c = [_colTmp.r, _colTmp.g, _colTmp.b];
    _lcCache.set(hex, c);
  }
  return c;
}
const mul = (c, r, g = r, b = r) => [c[0] * r, c[1] * g, c[2] * b];
const mixc = (a, b, t) => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t];
const clamp01 = (t) => (t < 0 ? 0 : t > 1 ? 1 : t);

// ------------------------------------------------------------ atlas ----------
// 256x256 atlas, 9 zones. "plaid" is full colour; the other zoned textures are
// luminance patterns whose hue comes from the vertex colours. "flat" is a
// neutral texel for vertex-colour-only geometry.
const ATLAS = 256;
const ZONES = {
  plaid: [0, 0, 128, 128],
  canvas: [128, 0, 64, 64],
  denim: [192, 0, 64, 64],
  leather: [128, 64, 64, 64],
  hair: [192, 64, 64, 64],
  skin: [128, 128, 64, 64],
  flat: [192, 128, 64, 64],
  metal: [128, 192, 64, 64],
  rope: [192, 192, 64, 64],
};

function zoneUV(zone, tu, tv) {
  const u01 = tu - Math.floor(tu);
  const v01 = tv - Math.floor(tv);
  const z = ZONES[zone];
  const u0 = (z[0] + 0.5) / ATLAS, u1 = (z[0] + z[2] - 0.5) / ATLAS;
  const v0 = 1 - (z[1] + z[3] - 0.5) / ATLAS, v1 = 1 - (z[1] + 0.5) / ATLAS;
  return [u0 + u01 * (u1 - u0), v0 + v01 * (v1 - v0)];
}
const FLAT_UV = zoneUV('flat', 0.5, 0.5);

function hash2(i, j) {
  let h = (i * 374761393 + j * 668265263) | 0;
  h = Math.imul(h ^ (h >>> 13), 1274126177);
  return ((h ^ (h >>> 16)) >>> 0) / 4294967296;
}
const clamp255 = (v) => (v < 0 ? 0 : v > 249 ? 249 : v); // never pure white

// Plaid: muted red ground, wide charcoal-navy bands crossed by thin tan lines
// (buffalo tartan, like the concept sheet).
const P_RED = [163, 62, 45], P_DARK = [56, 45, 43], P_TAN = [198, 148, 90];
function plaidPx(tu, tv) {
  const tw = ((Math.floor(tu * 32) + Math.floor(tv * 32)) & 1) ? 1.0 : 0.92;
  let c = [P_RED[0] * tw, P_RED[1] * tw, P_RED[2] * tw];
  const bu = tu >= 0.07 && tu < 0.45, bv = tv >= 0.07 && tv < 0.45;
  if (bu || bv) {
    const t = (bu && bv) ? 0.95 : 0.87;
    c = [c[0] + (P_DARK[0] - c[0]) * t, c[1] + (P_DARK[1] - c[1]) * t, c[2] + (P_DARK[2] - c[2]) * t];
  }
  const lu = tu >= 0.56 && tu < 0.62, lv = tv >= 0.56 && tv < 0.62;
  if (lu || lv) {
    const t = (lu && lv) ? 0.82 : 0.58;
    c = [c[0] + (P_TAN[0] - c[0]) * t, c[1] + (P_TAN[1] - c[1]) * t, c[2] + (P_TAN[2] - c[2]) * t];
  }
  return c;
}

// Luminance patterns, 0.7..1.08; the writer adds a warm bias.
function lumPx(zone, tu, tv) {
  const ix = Math.floor(tu * 32), iy = Math.floor(tv * 32);
  let L = 0.96;
  switch (zone) {
    case 'canvas':
      L = 0.93 + 0.04 * (((ix + iy) & 1) ? 1 : -1) + 0.07 * (hash2(ix * 3 + 1, iy * 7 + 2) - 0.5) + 0.025 * Math.sin((tv * 6 + 0.3) * TAU);
      if (ix % 11 === 0) L -= 0.04;
      break;
    case 'denim': {
      const tw = ((ix + iy) % 4 < 2) ? 0.03 : -0.027;
      L = 0.94 + tw + 0.05 * (hash2(ix * 5 + 3, iy * 3 + 1) - 0.5);
      if (hash2(ix * 13 + 7, iy * 5 + 11) > 0.94) L += 0.07; // slub
      break;
    }
    case 'leather':
      L = 0.95 + 0.035 * Math.sin((tu * 3 + 0.25 * Math.sin(tv * TAU * 2)) * TAU) + 0.06 * (hash2(ix, iy) - 0.5);
      break;
    case 'hair':
      L = 0.85 + 0.11 * hash2(ix, 5) + 0.05 * Math.sin((tv * 2 + ix * 0.37) * TAU);
      break;
    case 'skin':
      L = 0.975 + 0.03 * (hash2(ix, iy) - 0.5);
      break;
    case 'metal':
      L = 0.94 + 0.08 * (hash2(3, iy) - 0.5) + 0.04 * (hash2(ix, iy) - 0.5);
      break;
    case 'rope':
      L = 0.87 + 0.11 * Math.sin((tu * 3 + tv * 1.0) * TAU);
      break;
    default: // flat
      L = 0.965;
  }
  return L < 0.72 ? 0.72 : L > 1.08 ? 1.08 : L;
}

let _atlasData = null;
function atlasPixels() {
  if (_atlasData) return _atlasData;
  const N = ATLAS, data = new Uint8Array(N * N * 4);
  // Unused atlas space (bottom-left 128x128) holds the neutral canvas tone,
  // so no pixel is ever pure black or left transparent.
  for (let i = 0; i < data.length; i += 4) { data[i] = 236; data[i + 1] = 230; data[i + 2] = 218; data[i + 3] = 255; }
  const put = (x, y, r, g, b) => {
    const i = (((N - 1 - y) * N) + x) * 4; // y is top-left pixel row; row 0 = v 0
    data[i] = clamp255(r); data[i + 1] = clamp255(g); data[i + 2] = clamp255(b); data[i + 3] = 255;
  };
  for (const name of Object.keys(ZONES)) {
    const [zx, zy, zw, zh] = ZONES[name];
    for (let py = 0; py < zh; py++) {
      for (let px = 0; px < zw; px++) {
        const tu = (px + 0.5) / zw, tv = 1 - (py + 0.5) / zh;
        let rgb;
        if (name === 'plaid') rgb = plaidPx(tu, tv);
        else { const L = lumPx(name, tu, tv) * 255; rgb = [L * 1.0, L * 0.975, L * 0.935]; }
        put(zx + px, zy + py, rgb[0], rgb[1], rgb[2]);
      }
    }
  }
  _atlasData = data;
  return data;
}

function makeGradientMap() {
  // 3 value bands: N.L < -1/3 -> 0.30, mid -> 0.62, lit -> 1.0.
  const data = new Uint8Array([77, 158, 255]);
  const tex = new THREE.DataTexture(data, 3, 1, THREE.RedFormat, THREE.UnsignedByteType);
  tex.minFilter = THREE.NearestFilter;
  tex.magFilter = THREE.NearestFilter;
  tex.generateMipmaps = false;
  tex.needsUpdate = true;
  return tex;
}

const _sharedAssets = new Map();
function getAssets(inkHex) {
  const key = inkHex;
  let a = _sharedAssets.get(key);
  if (a) return a;
  const atlas = new THREE.DataTexture(atlasPixels(), ATLAS, ATLAS, THREE.RGBAFormat, THREE.UnsignedByteType);
  atlas.colorSpace = THREE.SRGBColorSpace;
  atlas.wrapS = THREE.ClampToEdgeWrapping;
  atlas.wrapT = THREE.ClampToEdgeWrapping;
  atlas.magFilter = THREE.LinearFilter;
  atlas.minFilter = THREE.LinearMipmapLinearFilter;
  atlas.generateMipmaps = true;
  atlas.needsUpdate = true;

  const material = new THREE.MeshToonMaterial({
    map: atlas,
    vertexColors: true,
    gradientMap: makeGradientMap(),
    color: 0xffffff,
  });
  material.name = 'skater_toon';

  const outlineMaterial = new THREE.MeshBasicMaterial({ color: inkHex, side: THREE.BackSide });
  outlineMaterial.name = 'skater_ink';

  a = { atlas, material, outlineMaterial };
  _sharedAssets.set(key, a);
  return a;
}

// ------------------------------------------------------- geometry buffer ----
class GeoBuf {
  constructor() {
    this.pos = []; this.nor = []; this.uv = []; this.col = []; this.idx = [];
    this.skip = []; // index ranges (small details) left out of the ink hull
    this._skipAt = -1;
  }
  beginDetail() { this._skipAt = this.idx.length; }
  endDetail() {
    if (this._skipAt >= 0 && this.idx.length > this._skipAt) this.skip.push([this._skipAt, this.idx.length]);
    this._skipAt = -1;
  }
  get count() { return this.pos.length / 3; }
  vert(x, y, z, nx, ny, nz, u, v, r, g, b) {
    const i = this.pos.length / 3;
    this.pos.push(x, y, z);
    this.nor.push(nx, ny, nz);
    this.uv.push(u, v);
    this.col.push(r, g, b);
    return i;
  }
  tri(a, b, c) { this.idx.push(a, b, c); }
  translate(dx, dy, dz) {
    const p = this.pos;
    for (let i = 0; i < p.length; i += 3) { p[i] += dx; p[i + 1] += dy; p[i + 2] += dz; }
  }
  toGeometry() {
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(this.pos, 3));
    g.setAttribute('normal', new THREE.Float32BufferAttribute(this.nor, 3));
    g.setAttribute('uv', new THREE.Float32BufferAttribute(this.uv, 2));
    g.setAttribute('color', new THREE.Float32BufferAttribute(this.col, 3));
    g.setIndex(this.idx);
    g.computeBoundingSphere();
    g.computeBoundingBox();
    return g;
  }
}

const _mTmp = new THREE.Matrix4();
const _eTmp = new THREE.Euler();
const _qTmp = new THREE.Quaternion();
const _vTmp = new THREE.Vector3();
const _nTmp = new THREE.Vector3();
const _sTmp = new THREE.Vector3(1, 1, 1);

function mat4(x, y, z, rx = 0, ry = 0, rz = 0, order = 'YXZ') {
  _eTmp.set(rx, ry, rz, order);
  _qTmp.setFromEuler(_eTmp);
  _vTmp.set(x, y, z);
  return new THREE.Matrix4().compose(_vTmp, _qTmp, _sTmp);
}

function lerpRing(a, b, f) {
  return {
    y: a.y + (b.y - a.y) * f,
    rx: a.rx + (b.rx - a.rx) * f, rz: a.rz + (b.rz - a.rz) * f,
    cx: a.cx + (b.cx - a.cx) * f, cz: a.cz + (b.cz - a.cz) * f,
    p: a.p + (b.p - a.p) * f,
  };
}

// Split ring spans at v tile boundaries so tiled zones never interpolate
// across a wrap inside one quad.
function splitRings(rings, yRef, vScale) {
  const out = [];
  for (let i = 0; i < rings.length - 1; i++) {
    const a = rings[i], b = rings[i + 1];
    out.push(a);
    const dy = b.y - a.y;
    if (dy > 1e-6) {
      const va = (a.y - yRef) * vScale, vb = (b.y - yRef) * vScale;
      for (let k = Math.floor(va) + 1; k < vb - 1e-6; k++) {
        const f = (k / vScale + yRef - a.y) / dy;
        if (f > 1e-3 && f < 1 - 1e-3) out.push(lerpRing(a, b, f));
      }
    }
  }
  out.push(rings[rings.length - 1]);
  out.sort((q, r) => q.y - r.y);
  return out;
}

// Loft along local Y with superellipse cross-sections.
// rings: [{ y, rx, rz, cx, cz, p, yFn }] (sorted here, ascending y)
// spec: { seg, t0, t1, zone, uTiles, vScale, yRef, color, colorFn, capTop, capBottom, matrix }
function addLoft(g, spec) {
  const seg = spec.seg || 14;
  const t0 = spec.t0 ?? 0;
  const t1 = spec.t1 ?? TAU;
  const full = Math.abs((t1 - t0) - TAU) < 1e-6;
  const zone = spec.zone || 'flat';
  const tiled = zone !== 'flat' && spec.vScale;
  const uTiles = spec.uTiles ?? 1;
  const vScale = spec.vScale ?? 1;
  const yRef = spec.yRef ?? 0;
  const baseColor = spec.color || [1, 1, 1];
  const mat = spec.matrix || null;

  let rings = spec.rings.map((r) => ({
    y: r.y, rx: r.rx, rz: r.rz, cx: r.cx ?? 0, cz: r.cz ?? 0, p: r.p ?? 1, yFn: r.yFn ?? null,
  }));
  rings.sort((a, b) => a.y - b.y);
  if (tiled) {
    const plain = rings.map((r) => ({ y: r.y, rx: r.rx, rz: r.rz, cx: r.cx, cz: r.cz, p: r.p }));
    const split = splitRings(plain, yRef, vScale);
    // Keep the jagged bottom ring: the split list starts with the same ring 0.
    if (rings[0].yFn) split[0].yFn = rings[0].yFn;
    rings = split;
  }

  const R = rings.length, C = seg + 1;
  const pts = new Array(R * C);
  const angs = new Array(C);
  for (let j = 0; j < C; j++) angs[j] = t0 + (t1 - t0) * (j / seg);
  for (let i = 0; i < R; i++) {
    const r = rings[i];
    for (let j = 0; j < C; j++) {
      const t = angs[j];
      const ct = Math.cos(t), st = Math.sin(t);
      const sx = Math.sign(ct) * Math.pow(Math.abs(ct), r.p);
      const sz = Math.sign(st) * Math.pow(Math.abs(st), r.p);
      const y = r.yFn ? r.yFn(t) : r.y;
      pts[i * C + j] = [r.cx + r.rx * sx, y, r.cz + r.rz * sz];
    }
  }

  const base = g.count;
  for (let i = 0; i < R; i++) {
    const r = rings[i];
    for (let j = 0; j < C; j++) {
      const jj = full ? j % seg : j;
      const ja = full ? (jj - 1 + seg) % seg : Math.max(0, j - 1);
      const jb = full ? (jj + 1) % seg : Math.min(seg, j + 1);
      const ia = Math.max(0, i - 1), ib = Math.min(R - 1, i + 1);
      const pA = pts[i * C + ja], pB = pts[i * C + jb];
      const pC = pts[ib * C + j], pD = pts[ia * C + j];
      const ux = pB[0] - pA[0], uy = pB[1] - pA[1], uz = pB[2] - pA[2];
      const vx = pC[0] - pD[0], vy = pC[1] - pD[1], vz = pC[2] - pD[2];
      let nx = vy * uz - vz * uy, ny = vz * ux - vx * uz, nz = vx * uy - vy * ux;
      let l = Math.hypot(nx, ny, nz);
      const p = pts[i * C + j];
      if (l < 1e-12) {
        nx = p[0] - r.cx; ny = 0; nz = p[2] - r.cz;
        l = Math.hypot(nx, nz) || 1;
      }
      nx /= l; ny /= l; nz /= l;

      // UV (tile coordinates in the untransformed loft space)
      let u, v;
      if (zone === 'flat') { u = FLAT_UV[0]; v = FLAT_UV[1]; }
      else {
        const uvz = zoneUV(zone, (j / seg) * uTiles, (p[1] - yRef) * vScale);
        u = uvz[0]; v = uvz[1];
      }
      // vertex colour (hand-painted variation)
      let c = baseColor;
      if (spec.colorFn) { const cc = spec.colorFn(p[0], p[1], p[2], angs[j], baseColor); if (cc) c = cc; }

      let px = p[0], py = p[1], pz = p[2];
      if (mat) {
        _vTmp.set(px, py, pz).applyMatrix4(mat);
        _nTmp.set(nx, ny, nz).transformDirection(mat);
        px = _vTmp.x; py = _vTmp.y; pz = _vTmp.z;
        nx = _nTmp.x; ny = _nTmp.y; nz = _nTmp.z;
      }
      g.vert(px, py, pz, nx, ny, nz, u, v, c[0], c[1], c[2]);
    }
  }
  for (let i = 0; i < R - 1; i++) {
    for (let j = 0; j < seg; j++) {
      const a = base + i * C + j, b = a + 1, d = base + (i + 1) * C + j, c = d + 1;
      g.tri(a, d, c); g.tri(a, c, b);
    }
  }

  // caps (full lofts only)
  if (full && (spec.capTop || spec.capBottom)) {
    const cu = zone === 'flat' ? FLAT_UV[0] : zoneUV(zone, 0.5, 0.5)[0];
    const cv = zone === 'flat' ? FLAT_UV[1] : zoneUV(zone, 0.5, 0.5)[1];
    for (const top of [true, false]) {
      if (top ? !spec.capTop : !spec.capBottom) continue;
      const i = top ? R - 1 : 0;
      let mx = 0, my = 0, mz = 0;
      for (let j = 0; j < seg; j++) { mx += pts[i * C + j][0]; my += pts[i * C + j][1]; mz += pts[i * C + j][2]; }
      mx /= seg; my /= seg; mz /= seg;
      const c = spec.colorFn && spec.colorFn(mx, my, mz, 0, baseColor) || baseColor;
      let nx = 0, ny = top ? 1 : -1, nz = 0;
      let px = mx, py = my, pz = mz;
      if (mat) {
        _vTmp.set(px, py, pz).applyMatrix4(mat); px = _vTmp.x; py = _vTmp.y; pz = _vTmp.z;
        _nTmp.set(nx, ny, nz).transformDirection(mat); nx = _nTmp.x; ny = _nTmp.y; nz = _nTmp.z;
      }
      const ci = g.vert(px, py, pz, nx, ny, nz, cu, cv, c[0], c[1], c[2]);
      const ring = [];
      for (let j = 0; j < seg; j++) {
        const q = pts[i * C + j];
        let qx = q[0], qy = q[1], qz = q[2];
        if (mat) { _vTmp.set(qx, qy, qz).applyMatrix4(mat); qx = _vTmp.x; qy = _vTmp.y; qz = _vTmp.z; }
        ring.push(g.vert(qx, qy, qz, nx, ny, nz, cu, cv, c[0], c[1], c[2]));
      }
      for (let j = 0; j < seg; j++) {
        const a = ring[j], b = ring[(j + 1) % seg];
        if (top) g.tri(ci, b, a); else g.tri(ci, a, b);
      }
    }
  }
}

function addEllipsoid(g, c, r, spec = {}) {
  const K = spec.rings || 6;
  const p = spec.p ?? 1;
  const rings = [];
  for (let k = 1; k <= K; k++) {
    const phi = -Math.PI / 2 + (k * Math.PI) / (K + 1);
    const s = Math.cos(phi);
    rings.push({ y: c[1] + r[1] * Math.sin(phi), rx: r[0] * s, rz: r[2] * s, cx: c[0], cz: c[2], p });
  }
  const matrix = spec.rot ? mat4(c[0], c[1], c[2], spec.rot[0], spec.rot[1], spec.rot[2]) : null;
  const s2 = { ...spec, rings, capTop: true, capBottom: true, matrix };
  if (matrix) {
    // rings were authored around c; move them to local origin for the matrix.
    for (const q of s2.rings) { q.cx -= c[0]; q.y -= c[1]; q.cz -= c[2]; }
  }
  addLoft(g, s2);
}

function addBox(g, c, size, spec = {}) {
  const [w, h, d] = size;
  const rx = w / 2, rz = d / 2, p = spec.p ?? 0.42;
  const bev = Math.min(0.014, h * 0.24, w * 0.24, d * 0.24);
  const rings = [
    { y: -h / 2, rx: rx * 0.84, rz: rz * 0.84, p },
    { y: -h / 2 + bev, rx, rz, p },
    { y: h / 2 - bev, rx, rz, p },
    { y: h / 2, rx: rx * 0.84, rz: rz * 0.84, p },
  ];
  const s2 = { ...spec, rings, seg: spec.seg || 10, capTop: true, capBottom: true };
  if (spec.rot) s2.matrix = mat4(c[0], c[1], c[2], spec.rot[0], spec.rot[1], spec.rot[2]);
  else s2.matrix = mat4(c[0], c[1], c[2]);
  addLoft(g, s2);
}

// Tube along a polyline (rope, straps, bedroll spiral, buckles). Frames use
// parallel transport so the tube never twists sharply.
function addTube(g, pts, radius, spec = {}) {
  const radial = spec.radial || 6;
  const zone = spec.zone || 'flat';
  const tiled = zone !== 'flat' && spec.vScale;
  const uTiles = spec.uTiles ?? 2;
  const vScale = spec.vScale ?? 1;
  const color = spec.color || [1, 1, 1];
  const radsIn = Array.isArray(radius) ? radius : pts.map(() => radius);

  // Resample at tile boundaries along the arc length when tiled.
  let P = pts, RR = radsIn, S = null;
  if (tiled) {
    const sIn = [0];
    for (let i = 1; i < pts.length; i++) {
      sIn.push(sIn[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1], pts[i][2] - pts[i - 1][2]));
    }
    const total = sIn[sIn.length - 1];
    const sv = sIn.slice();
    for (let k = Math.floor(total * vScale) + 1; k < total * vScale - 1e-6; k++) sv.push(k / vScale);
    sv.sort((a, b) => a - b);
    P = []; RR = [];
    let seg = 0;
    for (const s of sv) {
      while (seg < sIn.length - 2 && sIn[seg + 1] < s) seg++;
      const span = sIn[seg + 1] - sIn[seg] || 1;
      const f = clamp01((s - sIn[seg]) / span);
      const a = pts[seg], b = pts[seg + 1];
      P.push([a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, a[2] + (b[2] - a[2]) * f]);
      RR.push(radsIn[seg] + (radsIn[seg + 1] - radsIn[seg]) * f);
    }
    S = sv;
  }
  const n = P.length;
  if (n < 2) return;
  if (!S) {
    S = [0];
    for (let i = 1; i < n; i++) S.push(S[i - 1] + Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1], P[i][2] - P[i - 1][2]));
  }

  const T = [], N = [], B = [];
  for (let i = 0; i < n; i++) {
    const a = P[Math.max(0, i - 1)], b = P[Math.min(n - 1, i + 1)];
    let tx = b[0] - a[0], ty = b[1] - a[1], tz = b[2] - a[2];
    const l = Math.hypot(tx, ty, tz) || 1;
    tx /= l; ty /= l; tz /= l;
    T.push([tx, ty, tz]);
  }
  // initial normal
  {
    const t = T[0];
    const ref = Math.abs(t[2]) > 0.9 ? [1, 0, 0] : [0, 0, 1];
    const d = ref[0] * t[0] + ref[1] * t[1] + ref[2] * t[2];
    let nx = ref[0] - t[0] * d, ny = ref[1] - t[1] * d, nz = ref[2] - t[2] * d;
    const l = Math.hypot(nx, ny, nz) || 1;
    N.push([nx / l, ny / l, nz / l]);
  }
  for (let i = 0; i < n; i++) {
    if (i > 0) {
      const t = T[i], pn = N[i - 1];
      const d = pn[0] * t[0] + pn[1] * t[1] + pn[2] * t[2];
      let nx = pn[0] - t[0] * d, ny = pn[1] - t[1] * d, nz = pn[2] - t[2] * d;
      const l = Math.hypot(nx, ny, nz) || 1;
      N.push([nx / l, ny / l, nz / l]);
    }
    const t = T[i], nn = N[i];
    B.push([nn[1] * t[2] - nn[2] * t[1], nn[2] * t[0] - nn[0] * t[2], nn[0] * t[1] - nn[1] * t[0]]);
  }

  const base = g.count, C = radial + 1;
  for (let i = 0; i < n; i++) {
    const p = P[i], nn = N[i], bb = B[i], r = RR[i];
    for (let j = 0; j < C; j++) {
      const a = (j / radial) * TAU;
      const ca = Math.cos(a), sa = Math.sin(a);
      const dx = nn[0] * ca + bb[0] * sa, dy = nn[1] * ca + bb[1] * sa, dz = nn[2] * ca + bb[2] * sa;
      let u, v;
      if (zone === 'flat') { u = FLAT_UV[0]; v = FLAT_UV[1]; }
      else { const uvz = zoneUV(zone, (j / radial) * uTiles, S[i] * vScale); u = uvz[0]; v = uvz[1]; }
      let c = color;
      if (spec.colorFn) { const cc = spec.colorFn(S[i], a, color); if (cc) c = cc; }
      g.vert(p[0] + dx * r, p[1] + dy * r, p[2] + dz * r, dx, dy, dz, u, v, c[0], c[1], c[2]);
    }
  }
  for (let i = 0; i < n - 1; i++) {
    for (let j = 0; j < radial; j++) {
      const a = base + i * C + j, b = a + 1, d = base + (i + 1) * C + j, c = d + 1;
      g.tri(a, d, c); g.tri(a, c, b);
    }
  }
  // end caps
  if (spec.caps !== false) {
    for (const end of [0, n - 1]) {
      const p = P[end], t = T[end], sgn = end === 0 ? -1 : 1;
      const ci = g.vert(p[0] + t[0] * sgn * RR[end] * 0.4, p[1] + t[1] * sgn * RR[end] * 0.4, p[2] + t[2] * sgn * RR[end] * 0.4,
        t[0] * sgn, t[1] * sgn, t[2] * sgn, FLAT_UV[0], FLAT_UV[1], color[0], color[1], color[2]);
      const ring = [];
      for (let j = 0; j < radial; j++) {
        const vi = base + end * C + j;
        ring.push(g.vert(g.pos[vi * 3], g.pos[vi * 3 + 1], g.pos[vi * 3 + 2], g.nor[vi * 3], g.nor[vi * 3 + 1], g.nor[vi * 3 + 2],
          FLAT_UV[0], FLAT_UV[1], color[0], color[1], color[2]));
      }
      for (let j = 0; j < radial; j++) {
        const a = ring[j], b = ring[(j + 1) % radial];
        if (end === 0) g.tri(ci, b, a); else g.tri(ci, a, b);
      }
    }
  }
}

// Inverted-hull geometry: weld coincident vertices, average face normals, push
// every vertex outward along the welded normal. BackSide renders the rim.
function buildHullGeometry(g, width) {
  const n = g.count;
  const acc = new Map();
  const keys = new Array(n);
  for (let i = 0; i < n; i++) {
    const kx = Math.round(g.pos[i * 3] * 400) + 4096;
    const ky = Math.round(g.pos[i * 3 + 1] * 400) + 4096;
    const kz = Math.round(g.pos[i * 3 + 2] * 400) + 4096;
    const k = kx + ky * 8192 + kz * 67108864;
    keys[i] = k;
    if (!acc.has(k)) acc.set(k, [0, 0, 0]);
  }
  let idx = g.idx;
  if (g.skip && g.skip.length) {
    // thin details (brows, buttons, laces, ink seams) keep their own size:
    // a hull around them would swallow the detail into a dark blob.
    const keep = [];
    let s = 0;
    for (const [a, b] of g.skip) {
      for (let k = s; k < a; k++) keep.push(idx[k]);
      s = b;
    }
    for (let k = s; k < idx.length; k++) keep.push(idx[k]);
    idx = keep;
  }
  const P = g.pos;
  for (let t = 0; t < idx.length; t += 3) {
    const a = idx[t], b = idx[t + 1], c = idx[t + 2];
    const ax = P[a * 3], ay = P[a * 3 + 1], az = P[a * 3 + 2];
    const e1x = P[b * 3] - ax, e1y = P[b * 3 + 1] - ay, e1z = P[b * 3 + 2] - az;
    const e2x = P[c * 3] - ax, e2y = P[c * 3 + 1] - ay, e2z = P[c * 3 + 2] - az;
    const fx = e1y * e2z - e1z * e2y, fy = e1z * e2x - e1x * e2z, fz = e1x * e2y - e1y * e2x;
    for (let q = 0; q < 3; q++) {
      const A = acc.get(keys[idx[t + q]]);
      A[0] += fx; A[1] += fy; A[2] += fz;
    }
  }
  const pos = new Float32Array(n * 3), nor = new Float32Array(n * 3);
  for (let i = 0; i < n; i++) {
    const A = acc.get(keys[i]);
    const l = Math.hypot(A[0], A[1], A[2]);
    let nx, ny, nz;
    if (l < 1e-9) { nx = g.nor[i * 3]; ny = g.nor[i * 3 + 1]; nz = g.nor[i * 3 + 2]; }
    else { nx = A[0] / l; ny = A[1] / l; nz = A[2] / l; }
    pos[i * 3] = P[i * 3] + nx * width;
    pos[i * 3 + 1] = P[i * 3 + 1] + ny * width;
    pos[i * 3 + 2] = P[i * 3 + 2] + nz * width;
    nor[i * 3] = nx; nor[i * 3 + 1] = ny; nor[i * 3 + 2] = nz;
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  geo.setAttribute('normal', new THREE.BufferAttribute(nor, 3));
  geo.setIndex(idx.slice());
  geo.computeBoundingSphere();
  return geo;
}

// ---------------------------------------------------- surface helpers -------
const TORSO_PROFILE = [
  [0.895, 0.208, 0.138, 0.0],
  [0.985, 0.202, 0.134, 0.0],
  [1.055, 0.188, 0.127, 0.0],
  [1.200, 0.212, 0.143, 0.005],
  [1.350, 0.238, 0.152, 0.008],
  [1.440, 0.242, 0.140, 0.0],
  [1.498, 0.150, 0.100, -0.006],
  [1.516, 0.074, 0.074, 0.0],
];
const TORSO_P = 0.8;
const PLAID_V = 7.3; // plaid tiles per metre (tile ~0.137 m)
const PLAID_U = 8;   // plaid tiles around the torso

function profileAt(y, prof = TORSO_PROFILE) {
  if (y <= prof[0][0]) return { rx: prof[0][1], rz: prof[0][2], cz: prof[0][3] };
  for (let i = 0; i < prof.length - 1; i++) {
    const a = prof[i], b = prof[i + 1];
    if (y <= b[0]) {
      const f = (y - a[0]) / (b[0] - a[0]);
      return { rx: a[1] + (b[1] - a[1]) * f, rz: a[2] + (b[2] - a[2]) * f, cz: a[3] + (b[3] - a[3]) * f };
    }
  }
  const l = prof[prof.length - 1];
  return { rx: l[1], rz: l[2], cz: l[3] };
}
function surfZ(x, y, prof = TORSO_PROFILE, p = TORSO_P) {
  const r = profileAt(y, prof);
  const a = Math.min(Math.abs(x) / r.rx, 0.97);
  return r.cz + r.rz * Math.pow(1 - Math.pow(a, 2 / p), p / 2);
}
// Outward normal (x,z) + yaw for a detail laid on the chest surface.
function surfPlace(x, y, off, prof = TORSO_PROFILE, p = TORSO_P) {
  const e = 0.008;
  const z1 = surfZ(x - e, y, prof, p), z2 = surfZ(x + e, y, prof, p);
  let nx = -(z2 - z1) / (2 * e), nz = 1;
  const l = Math.hypot(nx, nz);
  nx /= l; nz /= l;
  return { x: x + nx * off, y, z: surfZ(x, y, prof, p) + nz * off, yaw: Math.atan2(nx, nz) };
}

// ============================================================ body parts ====
// Small, thin pieces added inside detail(g, ...) are excluded from the ink hull.
function detail(g, fn) {
  g.beginDetail();
  fn();
  g.endDetail();
}

function buildTorso(g) {
  // --- flannel shirt body: plaid loft with a torn, jagged hem ---
  addLoft(g, {
    seg: 18, zone: 'plaid', uTiles: PLAID_U, vScale: PLAID_V, yRef: 0.9,
    rings: [
      { y: 0.905, rx: 0.208, rz: 0.138, cz: 0.0, p: 0.8,
        yFn: (t) => 0.928 + 0.020 * Math.sin(4 * t + 0.6) + 0.010 * Math.sin(9 * t + 2.0) + 0.006 * Math.sin(17 * t + 0.4) },
      { y: 0.985, rx: 0.202, rz: 0.134, cz: 0.0, p: 0.8 },
      { y: 1.055, rx: 0.188, rz: 0.127, cz: 0.0, p: 0.8 },
      { y: 1.200, rx: 0.212, rz: 0.143, cz: 0.005, p: 0.8 },
      { y: 1.350, rx: 0.238, rz: 0.152, cz: 0.008, p: 0.8 },
      { y: 1.440, rx: 0.242, rz: 0.140, cz: 0.0, p: 0.8 },
      { y: 1.498, rx: 0.150, rz: 0.100, cz: -0.006, p: 0.8 },
      { y: 1.516, rx: 0.074, rz: 0.074, cz: 0.0, p: 0.9 },
    ],
    color: [1, 1, 1],
    colorFn: (x, y, z) => {
      let f = 0.80 + 0.24 * clamp01((y - 0.90) / 0.34); // darker at the hem, lit on the chest
      if (z < -0.02) f *= 0.90;
      f *= 1 - 0.10 * clamp01((Math.abs(x) - 0.16) / 0.10);
      return [f, f * 0.985, f * 0.96];
    },
  });

  // --- torn hem tatters (thin plaid flaps hanging below the hem) ---
  const tatters = [
    [0.115, 0.935, 0.122, 0.085, 0.10, 0.22], [-0.130, 0.945, 0.112, 0.070, -0.12, 0.18],
    [0.196, 0.940, 0.020, 0.060, 0.10, -0.30], [-0.192, 0.950, -0.045, 0.075, -0.10, 0.25],
    [0.100, 0.925, -0.118, 0.065, 0.12, -0.15], [-0.020, 0.930, -0.132, 0.080, -0.05, 0.10],
  ];
  for (const [tx, ty, tz, len, tilt, spin] of tatters) {
    addLoft(g, {
      seg: 8, zone: 'plaid', uTiles: 1, vScale: PLAID_V, yRef: 0.9, capBottom: true, capTop: true,
      matrix: mat4(tx, ty, tz, 0, spin, tilt),
      rings: [
        { y: -len, rx: 0.010, rz: 0.006, p: 0.7 },
        { y: -len * 0.45, rx: 0.026, rz: 0.009, p: 0.7 },
        { y: 0.01, rx: 0.032, rz: 0.010, p: 0.7 },
      ],
      color: [0.78, 0.74, 0.72],
    });
  }

  // --- front placket strip + buttons ---
  addLoft(g, {
    seg: 8, zone: 'plaid', uTiles: 1, vScale: PLAID_V, yRef: 0.9,
    rings: [0.985, 1.06, 1.20, 1.35, 1.44, 1.462].map((y) => ({
      y, rx: 0.017, rz: 0.011, cz: surfZ(0, y) + 0.004, p: 0.6,
    })),
    color: [0.82, 0.80, 0.78],
  });
  detail(g, () => {
    for (const by of [1.415, 1.33, 1.245, 1.16, 1.075]) {
      const bz = surfZ(0, by) + 0.017;
      addLoft(g, {
        seg: 8, zone: 'metal', uTiles: 1, vScale: 30, capTop: true, capBottom: true,
        matrix: mat4(0, by, bz, Math.PI / 2, 0, 0),
        rings: [{ y: -0.005, rx: 0.0095, rz: 0.0095, p: 0.9 }, { y: 0.005, rx: 0.0095, rz: 0.0095, p: 0.9 }],
        color: lc(C.bone),
      });
    }
  });

  // --- chest pockets with flaps and buttons ---
  for (const s of [1, -1]) {
    const px = s * 0.108, py = 1.335;
    const p1 = surfPlace(px, py, 0.006);
    addBox(g, [p1.x, p1.y, p1.z], [0.094, 0.098, 0.016], { rot: [0, p1.yaw, 0], zone: 'plaid', uTiles: 1, vScale: PLAID_V, seg: 8, color: [0.88, 0.86, 0.84] });
    const p2 = surfPlace(px, py + 0.040, 0.012);
    addBox(g, [p2.x, p2.y, p2.z], [0.100, 0.030, 0.016], { rot: [0, p2.yaw, 0], zone: 'plaid', uTiles: 1, vScale: PLAID_V, seg: 8, color: [0.80, 0.78, 0.76] });
    detail(g, () => {
      const p3 = surfPlace(px, py + 0.004, 0.020);
      addBox(g, [p3.x, p3.y, p3.z], [0.014, 0.014, 0.010], { rot: [0, p3.yaw, 0], zone: 'metal', seg: 6, color: lc(C.bone) });
      // ink seam across the pocket top
      const p4 = surfPlace(px, py + 0.052, 0.016);
      addBox(g, [p4.x, p4.y, p4.z], [0.104, 0.006, 0.006], { rot: [0, p4.yaw, 0], zone: 'flat', seg: 6, color: lc(C.ink) });
    });
  }

  // --- collar wings, open V of chest ---
  addEllipsoid(g, [0, 1.478, 0.092], [0.042, 0.060, 0.022], { seg: 10, zone: 'skin', uTiles: 2, vScale: 8, color: mul(lc(C.skin), 0.97, 0.95, 0.93) });
  for (const s of [1, -1]) {
    const c1 = surfPlace(s * 0.058, 1.458, 0.012);
    addBox(g, [c1.x, c1.y, c1.z], [0.066, 0.080, 0.016], { rot: [-0.15, c1.yaw, s * 0.60], zone: 'plaid', uTiles: 1, vScale: PLAID_V, seg: 8, color: [0.86, 0.84, 0.82] });
  }

  // --- belt over the shirt, buckle ---
  addLoft(g, {
    seg: 18, zone: 'leather', uTiles: 14, vScale: 22,
    rings: [
      { y: 1.010, rx: 0.196, rz: 0.135, p: 0.8 },
      { y: 1.020, rx: 0.203, rz: 0.140, p: 0.8 },
      { y: 1.058, rx: 0.202, rz: 0.139, p: 0.8 },
      { y: 1.068, rx: 0.195, rz: 0.134, p: 0.8 },
    ],
    color: lc(C.belt),
  });
  addBox(g, [0, 1.039, 0.150], [0.062, 0.052, 0.018], { zone: 'metal', seg: 8, color: lc(C.buckle) });
  detail(g, () => {
    addBox(g, [0, 1.039, 0.160], [0.030, 0.022, 0.008], { zone: 'flat', seg: 6, color: lc(C.ink) });
    // belt loops
    for (const lx of [0.085, -0.085, 0.168, -0.168]) {
      const lz = lx > 0.15 ? surfZ(lx, 1.03) - 0.004 : lx < -0.15 ? -(surfZ(lx, 1.03) - 0.004) : surfZ(lx, 1.03) + 0.002;
      const yaw = lx > 0.15 ? 1.25 : lx < -0.15 ? -1.25 : 0;
      addBox(g, [lx, 1.040, lz], [0.020, 0.070, 0.012], { rot: [0, yaw, 0], zone: 'leather', uTiles: 1, vScale: 22, seg: 6, color: mul(lc(C.belt), 0.82) });
    }
  });

  // --- rope hanging at his right hip (x < 0) ---
  const ropeC = lc(C.rope);
  addTube(g, [
    [-0.180, 1.030, 0.060], [-0.200, 0.965, 0.068], [-0.212, 0.890, 0.074],
    [-0.208, 0.820, 0.080], [-0.200, 0.770, 0.084], [-0.212, 0.715, 0.088],
  ], 0.0105, { radial: 5, zone: 'rope', uTiles: 1, vScale: 22, color: ropeC });
  addTube(g, [
    [-0.172, 1.020, 0.072], [-0.186, 0.930, 0.080], [-0.196, 0.840, 0.086],
    [-0.212, 0.790, 0.090], [-0.232, 0.815, 0.092], [-0.238, 0.885, 0.090], [-0.214, 0.960, 0.082], [-0.188, 1.010, 0.074],
  ], 0.0095, { radial: 5, zone: 'rope', uTiles: 1, vScale: 22, color: mul(ropeC, 0.92) });
  // knot
  addEllipsoid(g, [-0.207, 0.822, 0.080], [0.020, 0.022, 0.018], { seg: 8, zone: 'rope', uTiles: 1, vScale: 22, color: ropeC });

  // --- backpack shoulder straps over both shoulders, with chest buckles ---
  const strapC = lc(C.canvas);
  for (const s of [1, -1]) {
    const pts = [
      [s * 0.098, 1.496, -0.105], [s * 0.102, 1.514, -0.045], [s * 0.106, 1.516, 0.020],
      [s * 0.112, 1.494, 0.076],
    ];
    for (const y of [1.468, 1.40, 1.32, 1.24, 1.16, 1.08, 1.025]) {
      const x = s * (0.113 + (1.50 - y) * 0.085);
      const q = surfPlace(x, y, 0.014);
      pts.push([q.x, y, q.z]);
    }
    addTube(g, pts, 0.0165, { radial: 6, zone: 'canvas', uTiles: 2, vScale: 16, color: mul(strapC, 0.92), caps: false });
    // buckle on the chest strap
    const bx = s * 0.131, by = 1.250;
    const bq = surfPlace(bx, by, 0.028);
    addBox(g, [bq.x, bq.y, bq.z], [0.042, 0.032, 0.016], { rot: [0, bq.yaw, 0], zone: 'leather', uTiles: 1, vScale: 20, seg: 8, color: lc(C.strap) });
    detail(g, () => addBox(g, [bq.x + 0.002 * s, bq.y, bq.z + 0.010], [0.018, 0.010, 0.006], { rot: [0, bq.yaw, 0], zone: 'flat', seg: 6, color: lc(C.ink) }));
  }

  // --- ink seams: back yoke and a waist seam line ---
  detail(g, () => {
    addBox(g, [0, 1.425, -surfZ(0, 1.425) - 0.001], [0.330, 0.007, 0.007], { zone: 'flat', seg: 6, color: lc(C.ink) });
    addBox(g, [0, 1.012, 0.139], [0.030, 0.006, 0.006], { zone: 'flat', seg: 6, color: lc(C.ink) });
  });
}

function buildPelvis(g) {
  const jeans = lc(C.jeans);
  addLoft(g, {
    seg: 16, zone: 'denim', uTiles: 8, vScale: 7.2, yRef: 0.8,
    rings: [
      { y: 0.835, rx: 0.152, rz: 0.106, cz: -0.004, p: 0.8 },
      { y: 0.890, rx: 0.182, rz: 0.124, cz: 0.0, p: 0.8 },
      { y: 0.950, rx: 0.190, rz: 0.128, cz: 0.0, p: 0.8 },
      { y: 1.020, rx: 0.186, rz: 0.124, cz: 0.0, p: 0.8 },
      { y: 1.050, rx: 0.174, rz: 0.116, cz: 0.0, p: 0.8 },
    ],
    color: mul(jeans, 0.86),
    colorFn: (x, y, z, t, c) => {
      let f = 0.82 + 0.14 * clamp01((y - 0.84) / 0.16);
      if (z < 0) f *= 0.92;
      return [c[0] * f, c[1] * f, c[2] * f];
    },
  });
  // back pockets with ink top seams
  for (const s of [1, -1]) {
    const px = s * 0.086, py = 0.948;
    const zBack = -(profileAt(py, [[0.835, 0.152, 0.106, -0.004], [0.890, 0.182, 0.124, 0], [0.95, 0.19, 0.128, 0], [1.05, 0.174, 0.116, 0]]).rz
      * Math.pow(1 - Math.pow(Math.min(Math.abs(px) / 0.19, 0.95), 2 / 0.8), 0.4));
    addBox(g, [px, py, zBack + 0.007], [0.098, 0.090, 0.012], { rot: [0.05, Math.PI - s * 0.42, 0], zone: 'denim', uTiles: 1, vScale: 7.2, seg: 8, color: mul(jeans, 0.84) });
    detail(g, () => addBox(g, [px, py + 0.042, zBack + 0.004], [0.100, 0.007, 0.007], { rot: [0.05, Math.PI - s * 0.42, 0], zone: 'flat', seg: 6, color: lc(C.ink) }));
  }
}

function buildUpperArm(g, s) {
  // shoulder cap
  addEllipsoid(g, [s * 0.222, 1.452, 0.0], [0.082, 0.076, 0.086], { seg: 12, zone: 'plaid', uTiles: 4, vScale: PLAID_V, color: [0.90, 0.88, 0.86] });
  // plaid sleeve down to the elbow
  addLoft(g, {
    seg: 12, zone: 'plaid', uTiles: 4, vScale: PLAID_V, yRef: 0.9,
    rings: [
      { y: 1.130, rx: 0.064, rz: 0.066, cx: s * 0.232, p: 0.9 },
      { y: 1.200, rx: 0.066, rz: 0.068, cx: s * 0.231, p: 0.9 },
      { y: 1.320, rx: 0.070, rz: 0.073, cx: s * 0.228, p: 0.9 },
      { y: 1.420, rx: 0.076, rz: 0.079, cx: s * 0.224, p: 0.9 },
      { y: 1.468, rx: 0.068, rz: 0.072, cx: s * 0.220, p: 0.9 },
    ],
    color: [1, 1, 1],
    colorFn: (x, y, z, t, c) => {
      let f = 0.80 + 0.20 * clamp01((y - 1.13) / 0.30);
      if (x * s < 0.222 && Math.abs(x) < 0.225) f *= 0.88; // inner side in shade
      return [c[0] * f, c[1] * f * 0.985, c[2] * f * 0.96];
    },
  });
  if (s > 0) {
    // torn patch on his left sleeve showing skin (3/4 sheet)
    addEllipsoid(g, [0.2885, 1.352, 0.012], [0.015, 0.030, 0.028], { seg: 10, zone: 'skin', uTiles: 2, vScale: 9, color: mul(lc(C.skin), 0.96, 0.93, 0.9) });
  }
}

function buildLowerArm(g, s) {
  // rolled cuff: grey-tan lining, the thick rolled band below the elbow
  addLoft(g, {
    seg: 12, zone: 'canvas', uTiles: 3, vScale: 12,
    rings: [
      { y: 1.050, rx: 0.078, rz: 0.080, cx: s * 0.231, p: 0.9 },
      { y: 1.072, rx: 0.086, rz: 0.088, cx: s * 0.230, p: 0.9 },
      { y: 1.122, rx: 0.084, rz: 0.086, cx: s * 0.230, p: 0.9 },
      { y: 1.165, rx: 0.074, rz: 0.076, cx: s * 0.229, p: 0.9 },
    ],
    color: lc(C.flannel),
    colorFn: (x, y, z, t, c) => {
      const f = 0.84 + 0.20 * clamp01((y - 1.05) / 0.11);
      return [c[0] * f, c[1] * f, c[2] * f];
    },
  });
  // ink fold line on the cuff
  addLoft(g, {
    seg: 12, zone: 'flat', rings: [
      { y: 1.094, rx: 0.0865, rz: 0.0885, cx: s * 0.230, p: 0.9 },
      { y: 1.102, rx: 0.0865, rz: 0.0885, cx: s * 0.230, p: 0.9 },
    ],
    color: mul(lc(C.flannel), 0.42),
  });
  // bare forearm
  addLoft(g, {
    seg: 10, zone: 'skin', uTiles: 2, vScale: 8,
    rings: [
      { y: 0.866, rx: 0.033, rz: 0.037, cx: s * 0.233, p: 0.9 },
      { y: 0.920, rx: 0.041, rz: 0.045, cx: s * 0.233, p: 0.9 },
      { y: 1.000, rx: 0.050, rz: 0.053, cx: s * 0.232, p: 0.9 },
      { y: 1.070, rx: 0.052, rz: 0.055, cx: s * 0.231, p: 0.9 },
      { y: 1.100, rx: 0.050, rz: 0.052, cx: s * 0.230, p: 0.9 },
    ],
    color: lc(C.skin),
    colorFn: (x, y, z, t, c) => {
      const f = 0.82 + 0.18 * clamp01((1.09 - y) / 0.16);
      return [c[0] * f, c[1] * f * 0.985, c[2] * f * 0.97];
    },
  });
}

function buildHand(g, s) {
  const gloved = s > 0; // work glove on his left hand, bare right hand
  const cx = (v) => s * v;
  const skinC = lc(C.skin);
  if (gloved) {
    // glove cuff band (leather, darker)
    addLoft(g, {
      seg: 10, zone: 'leather', uTiles: 2, vScale: 18,
      rings: [
        { y: 0.842, rx: 0.047, rz: 0.040, cx: cx(0.232), p: 0.85 },
        { y: 0.852, rx: 0.052, rz: 0.045, cx: cx(0.232), p: 0.85 },
        { y: 0.884, rx: 0.047, rz: 0.040, cx: cx(0.232), p: 0.85 },
      ],
      color: lc(C.gloveD),
    });
  } else {
    // bare wrist
    addLoft(g, {
      seg: 10, zone: 'skin', uTiles: 2, vScale: 9,
      rings: [
        { y: 0.842, rx: 0.034, rz: 0.030, cx: cx(0.232), p: 0.85 },
        { y: 0.884, rx: 0.038, rz: 0.034, cx: cx(0.232), p: 0.85 },
      ],
      color: mul(skinC, 0.95),
    });
  }
  const mainC = gloved ? lc(C.glove) : skinC;
  // palm
  addLoft(g, {
    seg: 10, zone: gloved ? 'leather' : 'skin', uTiles: 2, vScale: 18,
    rings: [
      { y: 0.758, rx: 0.044, rz: 0.027, cx: cx(0.232), cz: 0.012, p: 0.75 },
      { y: 0.790, rx: 0.046, rz: 0.030, cx: cx(0.232), cz: 0.009, p: 0.75 },
      { y: 0.830, rx: 0.041, rz: 0.030, cx: cx(0.232), cz: 0.005, p: 0.75 },
      { y: 0.858, rx: 0.037, rz: 0.029, cx: cx(0.232), cz: 0.002, p: 0.75 },
    ],
    color: mainC,
    colorFn: (x, y, z, t, c) => {
      const f = 0.86 + 0.14 * clamp01((0.86 - y) / 0.10);
      return [c[0] * f, c[1] * f * 0.985, c[2] * f * 0.97];
    },
  });
  // four fingers, slightly curled forward (+Z)
  for (let k = 0; k < 4; k++) {
    const fx = cx(0.232 + (k - 1.5) * 0.0222);
    const len = k === 1 || k === 2 ? 0.0 : 0.008;
    const fr = gloved ? 0.0108 : 0.0098;
    addLoft(g, {
      seg: 6, zone: gloved ? 'leather' : 'skin', uTiles: 1, vScale: 18, capBottom: true, capTop: true,
      rings: [
        { y: 0.696 + len, rx: fr * 0.84, rz: fr * 0.9, cx: fx, cz: 0.028, p: 0.85 },
        { y: 0.722 + len, rx: fr, rz: fr * 1.08, cx: fx, cz: 0.024, p: 0.85 },
        { y: 0.764, rx: fr, rz: fr * 1.12, cx: fx, cz: 0.012, p: 0.85 },
      ],
      color: mul(mainC, gloved ? 0.96 : 0.95, gloved ? 0.94 : 0.93, gloved ? 0.92 : 0.92),
    });
  }
  // thumb on the front side
  addLoft(g, {
    seg: 6, zone: gloved ? 'leather' : 'skin', uTiles: 1, vScale: 18, capBottom: true, capTop: true,
    rings: [
      { y: 0.742, rx: 0.010, rz: 0.012, cx: cx(0.226), cz: 0.050, p: 0.85 },
      { y: 0.774, rx: 0.012, rz: 0.013, cx: cx(0.229), cz: 0.044, p: 0.85 },
      { y: 0.806, rx: 0.013, rz: 0.014, cx: cx(0.232), cz: 0.032, p: 0.85 },
    ],
    color: mul(mainC, 0.94, 0.92, 0.9),
  });
}

function buildUpperLeg(g, s) {
  const cx = (v) => s * v;
  addLoft(g, {
    seg: 12, zone: 'denim', uTiles: 4, vScale: 7.2, yRef: 0.4,
    rings: [
      { y: 0.540, rx: 0.071, rz: 0.077, cx: cx(0.095), cz: 0.012, p: 0.88 },
      { y: 0.620, rx: 0.076, rz: 0.082, cx: cx(0.094), cz: 0.010, p: 0.88 },
      { y: 0.740, rx: 0.083, rz: 0.090, cx: cx(0.093), cz: 0.004, p: 0.88 },
      { y: 0.860, rx: 0.090, rz: 0.098, cx: cx(0.094), cz: 0.0, p: 0.88 },
      { y: 0.955, rx: 0.089, rz: 0.097, cx: cx(0.095), cz: 0.0, p: 0.88 },
    ],
    color: lc(C.jeans),
    colorFn: (x, y, z, t, c) => {
      let f = 0.86 + 0.20 * clamp01((z + 0.02) / 0.10);     // thigh front catches light
      f *= 0.82 + 0.18 * clamp01((y - 0.52) / 0.25);        // darker toward the knee
      if (Math.abs(x) < 0.095) f *= 0.86;                   // inner thigh shade
      return [c[0] * f, c[1] * f, c[2] * f];
    },
  });
  if (s > 0) {
    // small tear on his left thigh
    detail(g, () => {
      addEllipsoid(g, [0.072, 0.612, 0.090], [0.014, 0.026, 0.006], { rot: [0, 0.3, 0.2], seg: 8, zone: 'flat', color: lc(C.dark) });
      addBox(g, [0.074, 0.616, 0.094], [0.024, 0.004, 0.005], { rot: [0, 0.3, 0.3], zone: 'flat', seg: 6, color: lc(C.thread) });
    });
  }
}

function buildLowerLeg(g, s) {
  const cx = (v) => s * v;
  // shin / calf
  addLoft(g, {
    seg: 12, zone: 'denim', uTiles: 4, vScale: 7.2, yRef: 0.2,
    rings: [
      { y: 0.232, rx: 0.068, rz: 0.070, cx: cx(0.095), cz: -0.002, p: 0.88 },
      { y: 0.320, rx: 0.071, rz: 0.077, cx: cx(0.095), cz: -0.012, p: 0.88 },
      { y: 0.420, rx: 0.076, rz: 0.085, cx: cx(0.095), cz: -0.008, p: 0.88 },
      { y: 0.500, rx: 0.072, rz: 0.078, cx: cx(0.095), cz: 0.008, p: 0.88 },
      { y: 0.556, rx: 0.069, rz: 0.075, cx: cx(0.095), cz: 0.014, p: 0.88 },
    ],
    color: lc(C.jeansLow),
    colorFn: (x, y, z, t, c) => {
      let f = 0.90 + 0.16 * clamp01((z + 0.01) / 0.09); // faded front highlight
      f *= 0.90 + 0.10 * clamp01((y - 0.24) / 0.28);
      if (z < -0.03) f *= 0.88;                          // back of the knee / calf in shade
      return [c[0] * f, c[1] * f, c[2] * f];
    },
  });
  // rolled cuff above the boot
  addLoft(g, {
    seg: 12, zone: 'denim', uTiles: 4, vScale: 7.2, yRef: 0.2,
    rings: [
      { y: 0.182, rx: 0.072, rz: 0.074, cx: cx(0.095), cz: 0.008, p: 0.86 },
      { y: 0.198, rx: 0.081, rz: 0.083, cx: cx(0.095), cz: 0.007, p: 0.86 },
      { y: 0.244, rx: 0.080, rz: 0.082, cx: cx(0.095), cz: 0.003, p: 0.86 },
      { y: 0.266, rx: 0.070, rz: 0.074, cx: cx(0.095), cz: 0.002, p: 0.86 },
    ],
    color: lc(C.cuff),
    colorFn: (x, y, z, t, c) => {
      const f = 0.86 + 0.16 * clamp01((z + 0.02) / 0.08);
      return [c[0] * f, c[1] * f, c[2] * f];
    },
  });
  // ink fold line at the cuff top
  addLoft(g, {
    seg: 12, zone: 'flat', rings: [
      { y: 0.264, rx: 0.0735, rz: 0.0775, cx: cx(0.095), cz: 0.003, p: 0.86 },
      { y: 0.272, rx: 0.0730, rz: 0.0770, cx: cx(0.095), cz: 0.003, p: 0.86 },
    ],
    color: mul(lc(C.jeans), 0.38),
  });
  // knee rip: dark hole with pale threads across it
  const k = s < 0 ? 1.0 : 0.72;
  detail(g, () => {
    addEllipsoid(g, [cx(0.095), 0.506, 0.080], [0.028 * k, 0.038 * k, 0.008], { seg: 10, zone: 'flat', color: mul(lc(C.dark), 0.86) });
    addBox(g, [cx(0.096), 0.514, 0.088], [0.044 * k, 0.0045, 0.005], { rot: [0, 0, 0.2], zone: 'flat', seg: 6, color: lc(C.thread) });
    addBox(g, [cx(0.093), 0.497, 0.088], [0.032 * k, 0.0045, 0.005], { rot: [0, 0, -0.28], zone: 'flat', seg: 6, color: mul(lc(C.thread), 0.9) });
  });
}

function buildFoot(g, s) {
  const cx = (v) => s * v;
  const bootC = lc(C.boot);
  // boot shaft
  addLoft(g, {
    seg: 12, zone: 'leather', uTiles: 3, vScale: 12, yRef: 0.05,
    rings: [
      { y: 0.070, rx: 0.060, rz: 0.070, cx: cx(0.095), cz: -0.010, p: 0.85 },
      { y: 0.140, rx: 0.062, rz: 0.070, cx: cx(0.095), cz: -0.012, p: 0.85 },
      { y: 0.200, rx: 0.066, rz: 0.070, cx: cx(0.095), cz: -0.012, p: 0.85 },
      { y: 0.242, rx: 0.069, rz: 0.072, cx: cx(0.095), cz: -0.012, p: 0.85 },
    ],
    color: bootC,
    colorFn: (x, y, z, t, c) => {
      let f = 0.88 + 0.14 * clamp01((z + 0.08) / 0.12); // front of the boot lighter
      if (y > 0.2) f *= 0.9;
      return [c[0] * f, c[1] * f, c[2] * f];
    },
  });
  // padded collar (darker leather)
  addLoft(g, {
    seg: 12, zone: 'leather', uTiles: 3, vScale: 14,
    rings: [
      { y: 0.236, rx: 0.072, rz: 0.074, cx: cx(0.095), cz: -0.012, p: 0.85 },
      { y: 0.252, rx: 0.078, rz: 0.079, cx: cx(0.095), cz: -0.012, p: 0.85 },
      { y: 0.272, rx: 0.072, rz: 0.074, cx: cx(0.095), cz: -0.012, p: 0.85 },
    ],
    color: lc(C.bootD),
  });
  // rounded toe / vamp
  addLoft(g, {
    seg: 12, zone: 'leather', uTiles: 3, vScale: 12, yRef: 0.04,
    rings: [
      { y: 0.036, rx: 0.061, rz: 0.118, cx: cx(0.095), cz: 0.058, p: 0.66 },
      { y: 0.072, rx: 0.060, rz: 0.114, cx: cx(0.095), cz: 0.060, p: 0.66 },
      { y: 0.108, rx: 0.056, rz: 0.092, cx: cx(0.095), cz: 0.040, p: 0.70 },
      { y: 0.150, rx: 0.052, rz: 0.064, cx: cx(0.095), cz: 0.010, p: 0.78 },
    ],
    color: bootC,
    colorFn: (x, y, z, t, c) => {
      const toe = clamp01((z - 0.10) / 0.06);
      const lite = lc(C.bootL);
      const m = mixc(c, lite, toe * 0.8);
      const f = 0.9 + 0.12 * clamp01((y - 0.03) / 0.08);
      return [m[0] * f, m[1] * f, m[2] * f];
    },
  });
  // heel counter
  addLoft(g, {
    seg: 10, zone: 'leather', uTiles: 2, vScale: 12,
    rings: [
      { y: 0.038, rx: 0.059, rz: 0.062, cx: cx(0.095), cz: -0.024, p: 0.7 },
      { y: 0.085, rx: 0.060, rz: 0.064, cx: cx(0.095), cz: -0.022, p: 0.7 },
      { y: 0.135, rx: 0.057, rz: 0.060, cx: cx(0.095), cz: -0.020, p: 0.78 },
    ],
    color: mul(bootC, 0.88),
  });
  // tongue
  addLoft(g, {
    seg: 8, zone: 'leather', uTiles: 1, vScale: 12, capTop: true, capBottom: true,
    rings: [
      { y: 0.105, rx: 0.030, rz: 0.018, cx: cx(0.095), cz: 0.076, p: 0.8 },
      { y: 0.170, rx: 0.032, rz: 0.019, cx: cx(0.095), cz: 0.058, p: 0.8 },
      { y: 0.228, rx: 0.030, rz: 0.017, cx: cx(0.095), cz: 0.040, p: 0.8 },
    ],
    color: lc(C.bootD),
  });
  // laces
  detail(g, () => {
    for (const [ly, lz] of [[0.116, 0.092], [0.140, 0.074], [0.164, 0.058], [0.188, 0.046]]) {
      addBox(g, [cx(0.095), ly, lz], [0.064, 0.009, 0.012], { rot: [-0.62, 0, 0], zone: 'flat', seg: 6, color: lc(C.lace) });
    }
  });
  // sole + heel block; top edge reads as a lighter welt
  addLoft(g, {
    seg: 14, zone: 'flat',
    rings: [
      { y: 0.000, rx: 0.060, rz: 0.142, cx: cx(0.095), cz: 0.050, p: 0.62 },
      { y: 0.014, rx: 0.068, rz: 0.152, cx: cx(0.095), cz: 0.050, p: 0.62 },
      { y: 0.036, rx: 0.067, rz: 0.150, cx: cx(0.095), cz: 0.050, p: 0.62 },
      { y: 0.046, rx: 0.060, rz: 0.140, cx: cx(0.095), cz: 0.050, p: 0.62 },
    ],
    color: lc(C.sole),
    capBottom: true, capTop: true,
    colorFn: (x, y, z, t, c) => (y > 0.038 ? lc(C.bootD) : c),
  });
  addBox(g, [cx(0.095), 0.012, -0.026], [0.118, 0.032, 0.086], { zone: 'flat', seg: 8, color: lc(C.sole), p: 0.6 });
  // toe seam ink line (sits on the vamp just behind the toe cap)
  detail(g, () => addBox(g, [cx(0.095), 0.092, 0.146], [0.104, 0.006, 0.008], { rot: [-0.62, 0, 0], zone: 'flat', seg: 6, color: lc(C.ink) }));
}

function buildHead(g) {
  // neck
  addLoft(g, {
    seg: 12, zone: 'skin', uTiles: 2, vScale: 8,
    rings: [
      { y: 1.490, rx: 0.058, rz: 0.056, cz: -0.004, p: 0.9 },
      { y: 1.530, rx: 0.053, rz: 0.051, cz: -0.004, p: 0.9 },
      { y: 1.580, rx: 0.050, rz: 0.050, cz: 0.0, p: 0.9 },
      { y: 1.625, rx: 0.052, rz: 0.052, cz: 0.004, p: 0.9 },
    ],
    color: mul(lc(C.skin), 0.96, 0.94, 0.92),
    colorFn: (x, y, z, t, c) => {
      const f = 0.80 + 0.18 * clamp01((y - 1.49) / 0.10);
      return [c[0] * f, c[1] * f, c[2] * f];
    },
  });

  // head: superellipse loft; stubble painted on the lower front via colour
  const skin = lc(C.skin);
  const stub = mul(skin, 0.80, 0.75, 0.72);
  const HEAD_P = 0.86;
  const headProf = [
    [1.545, 0.030, 0.036, 0.034], [1.560, 0.052, 0.060, 0.030], [1.582, 0.074, 0.082, 0.022],
    [1.615, 0.086, 0.095, 0.014], [1.655, 0.095, 0.102, 0.006], [1.695, 0.097, 0.104, 0.002],
    [1.735, 0.095, 0.101, -0.002], [1.768, 0.086, 0.093, -0.005], [1.792, 0.055, 0.062, -0.006],
    [1.800, 0.022, 0.026, -0.006],
  ];
  addLoft(g, {
    seg: 16, zone: 'skin', uTiles: 4, vScale: 9, yRef: 1.5, capTop: true,
    rings: headProf.map(([y, rx, rz, cz]) => ({ y, rx, rz, cz, p: HEAD_P })),
    color: skin,
    colorFn: (x, y, z, t, c) => {
      const front = clamp01((z - 0.01) / 0.07);
      const s = clamp01((1.636 - y) / 0.07) * front;      // beard-shadow zone
      let col = mixc(c, stub, s * 0.7);
      // brow shade + cheek warmth
      const brow = clamp01((y - 1.702) / 0.02) * clamp01((1.748 - y) / 0.02) * front;
      col = mul(col, 1 - 0.06 * brow);
      const cheek = clamp01(1 - Math.abs(y - 1.655) / 0.04) * clamp01(1 - Math.abs(Math.abs(x) - 0.06) / 0.04) * front;
      col = [col[0] * (1 + 0.05 * cheek), col[1] * (1 + 0.0 * cheek), col[2] * (1 - 0.02 * cheek)];
      return col;
    },
  });

  // ears
  for (const s of [1, -1]) {
    addEllipsoid(g, [s * 0.097, 1.668, 0.004], [0.014, 0.032, 0.023], { seg: 8, zone: 'skin', uTiles: 1, vScale: 9, color: mul(skin, 0.92, 0.88, 0.85), rot: [0, 0, s * -0.12] });
  }
  // nose
  addLoft(g, {
    seg: 8, zone: 'skin', uTiles: 1, vScale: 9, capTop: true,
    rings: [
      { y: 1.640, rx: 0.021, rz: 0.014, cz: 0.092, p: 0.8 },
      { y: 1.656, rx: 0.022, rz: 0.026, cz: 0.098, p: 0.8 },
      { y: 1.678, rx: 0.016, rz: 0.022, cz: 0.098, p: 0.8 },
      { y: 1.700, rx: 0.012, rz: 0.010, cz: 0.092, p: 0.8 },
    ],
    color: mul(skin, 1.0, 0.96, 0.93),
  });

  // eyes, brows, mouth (thin details: no ink hull)
  const inkC = lc(C.hair);
  detail(g, () => {
    for (const s of [1, -1]) {
      addBox(g, [s * 0.037, 1.690, 0.100], [0.021, 0.0065, 0.008], { rot: [0, s * 0.30, s * 0.05], zone: 'flat', seg: 6, color: lc(C.eye) });
      addBox(g, [s * 0.039, 1.713, 0.101], [0.037, 0.007, 0.009], { rot: [0, s * 0.30, s * 0.09], zone: 'hair', uTiles: 1, vScale: 30, seg: 6, color: mul(inkC, 1.02) });
    }
    addBox(g, [0, 1.600, 0.104], [0.030, 0.005, 0.007], { zone: 'flat', seg: 6, color: lc('#5a3c2e') });
  });

  // short beard: chin (hulled), mustache + jaw strips + sideburns (flat paint)
  const beardC = lc(C.beard);
  addLoft(g, {
    seg: 12, zone: 'hair', uTiles: 2, vScale: 14, yRef: 1.5, capBottom: true,
    rings: [
      { y: 1.538, rx: 0.022, rz: 0.026, cz: 0.046, p: 0.8 },
      { y: 1.552, rx: 0.044, rz: 0.044, cz: 0.048, p: 0.8 },
      { y: 1.568, rx: 0.058, rz: 0.050, cz: 0.041, p: 0.8 },
      { y: 1.586, rx: 0.054, rz: 0.043, cz: 0.034, p: 0.8 },
    ],
    color: beardC,
  });
  detail(g, () => {
    for (const s of [1, -1]) {
      addBox(g, [s * 0.0145, 1.616, 0.108], [0.027, 0.009, 0.012], { rot: [-0.1, s * 0.25, s * -0.30], zone: 'hair', uTiles: 1, vScale: 26, seg: 8, color: mul(beardC, 0.97) });
      addBox(g, [s * 0.079, 1.598, 0.034], [0.012, 0.060, 0.058], { rot: [0, s * -0.45, s * 0.30], zone: 'hair', uTiles: 1, vScale: 20, seg: 8, color: mul(beardC, 0.95) });
      // sideburns
      addBox(g, [s * 0.092, 1.654, 0.030], [0.011, 0.052, 0.028], { rot: [0, s * -0.15, 0], zone: 'hair', uTiles: 1, vScale: 20, seg: 8, color: mul(inkC, 0.98) });
    }
  });

  // hair: top cap, swept front quiff, back shell, side tufts
  const hairC = lc(C.hair);
  addLoft(g, {
    seg: 16, zone: 'hair', uTiles: 4, vScale: 20, yRef: 1.7, capTop: true,
    rings: [
      { y: 1.754, rx: 0.089, rz: 0.093, cz: -0.014, p: 0.9 },
      { y: 1.782, rx: 0.101, rz: 0.106, cz: -0.006, p: 0.9 },
      { y: 1.814, rx: 0.096, rz: 0.103, cz: 0.002, p: 0.9 },
      { y: 1.842, rx: 0.074, rz: 0.082, cz: 0.008, p: 0.9 },
      { y: 1.860, rx: 0.032, rz: 0.040, cz: 0.012, p: 0.9 },
    ],
    color: hairC,
    colorFn: (x, y, z, t, c) => {
      const f = 0.86 + 0.26 * clamp01((y - 1.77) / 0.08) * clamp01((z + 0.04) / 0.12);
      return [c[0] * f, c[1] * f, c[2] * f];
    },
  });
  // swept-up quiff above the forehead, drifting to his left (+X)
  addLoft(g, {
    seg: 12, zone: 'hair', uTiles: 3, vScale: 20, yRef: 1.7, capTop: true, capBottom: true,
    rings: [
      { y: 1.756, rx: 0.076, rz: 0.048, cx: -0.008, cz: 0.070, p: 0.85 },
      { y: 1.796, rx: 0.084, rz: 0.060, cx: 0.006, cz: 0.074, p: 0.85 },
      { y: 1.834, rx: 0.072, rz: 0.054, cx: 0.018, cz: 0.064, p: 0.85 },
      { y: 1.862, rx: 0.042, rz: 0.032, cx: 0.030, cz: 0.052, p: 0.85 },
    ],
    color: lc(C.hairL),
    colorFn: (x, y, z, t, c) => {
      const f = 0.88 + 0.2 * clamp01((y - 1.78) / 0.07);
      return [c[0] * f, c[1] * f, c[2] * f];
    },
  });
  // back of the head down to the nape (partial loft over the rear half)
  addLoft(g, {
    seg: 10, t0: Math.PI, t1: TAU, zone: 'hair', uTiles: 2, vScale: 20, yRef: 1.6,
    rings: [
      { y: 1.655, rx: 0.058, rz: 0.070, cz: -0.030, p: 0.9 },
      { y: 1.700, rx: 0.094, rz: 0.094, cz: -0.012, p: 0.9 },
      { y: 1.745, rx: 0.100, rz: 0.106, cz: -0.008, p: 0.9 },
      { y: 1.790, rx: 0.097, rz: 0.104, cz: -0.004, p: 0.9 },
    ],
    color: mul(hairC, 0.94),
  });
  for (const s of [1, -1]) {
    addEllipsoid(g, [s * 0.088, 1.738, -0.014], [0.024, 0.046, 0.086], { seg: 8, zone: 'hair', uTiles: 2, vScale: 20, color: mul(hairC, 0.96) });
  }
}

function buildBackpack(g) {
  const canvas = lc(C.canvas);
  // main canvas bag
  addLoft(g, {
    seg: 16, zone: 'canvas', uTiles: 6, vScale: 6.5, yRef: 1.0,
    rings: [
      { y: 1.075, rx: 0.138, rz: 0.092, cz: -0.255, p: 0.58 },
      { y: 1.110, rx: 0.165, rz: 0.115, cz: -0.262, p: 0.58 },
      { y: 1.280, rx: 0.172, rz: 0.125, cz: -0.265, p: 0.58 },
      { y: 1.450, rx: 0.165, rz: 0.120, cz: -0.258, p: 0.58 },
      { y: 1.495, rx: 0.140, rz: 0.100, cz: -0.250, p: 0.58 },
    ],
    color: canvas,
    colorFn: (x, y, z, t, c) => {
      let f = 0.84 + 0.18 * clamp01((y - 1.07) / 0.25);
      if (z > -0.2) f *= 0.86; // the side against his back is in shade
      return [c[0] * f, c[1] * f * 0.98, c[2] * f * 0.95];
    },
  });
  // rear pocket bulge
  addLoft(g, {
    seg: 12, zone: 'canvas', uTiles: 3, vScale: 6.5, yRef: 1.0,
    rings: [
      { y: 1.118, rx: 0.100, rz: 0.026, cz: -0.381, p: 0.6 },
      { y: 1.140, rx: 0.124, rz: 0.038, cz: -0.388, p: 0.6 },
      { y: 1.240, rx: 0.126, rz: 0.040, cz: -0.390, p: 0.6 },
      { y: 1.288, rx: 0.112, rz: 0.030, cz: -0.386, p: 0.6 },
    ],
    color: lc(C.canvasL),
  });
  // top flap hanging over the back face
  addLoft(g, {
    seg: 16, zone: 'canvas', uTiles: 6, vScale: 6.5, yRef: 1.0, capTop: true,
    rings: [
      { y: 1.332, rx: 0.148, rz: 0.130, cz: -0.270, p: 0.55 },
      { y: 1.356, rx: 0.172, rz: 0.142, cz: -0.270, p: 0.55 },
      { y: 1.440, rx: 0.176, rz: 0.146, cz: -0.268, p: 0.55 },
      { y: 1.490, rx: 0.162, rz: 0.130, cz: -0.262, p: 0.55 },
      { y: 1.520, rx: 0.130, rz: 0.100, cz: -0.256, p: 0.55 },
    ],
    color: lc(C.canvasL),
    colorFn: (x, y, z, t, c) => {
      const f = 0.90 + 0.14 * clamp01((y - 1.33) / 0.12);
      return [c[0] * f, c[1] * f * 0.985, c[2] * f * 0.95];
    },
  });
  // flap hem ink line
  detail(g, () => {
    addBox(g, [0, 1.352, -0.415], [0.262, 0.008, 0.008], { zone: 'flat', seg: 6, color: lc(C.ink) });
    // diamond patch with stitch ticks
    addBox(g, [0, 1.436, -0.418], [0.050, 0.050, 0.010], { rot: [0, 0, Math.PI / 4], zone: 'canvas', uTiles: 1, vScale: 12, seg: 6, color: lc(C.bone) });
    addBox(g, [-0.006, 1.436, -0.425], [0.014, 0.004, 0.006], { zone: 'flat', seg: 6, color: lc(C.strap) });
    addBox(g, [0.006, 1.428, -0.425], [0.004, 0.012, 0.006], { zone: 'flat', seg: 6, color: lc(C.strap) });
  });
  // vertical leather straps + buckles
  const strapC = lc(C.strap);
  for (const s of [1, -1]) {
    addTube(g, [
      [s * 0.076, 1.528, -0.345], [s * 0.076, 1.522, -0.405], [s * 0.076, 1.450, -0.428],
      [s * 0.076, 1.360, -0.428], [s * 0.076, 1.300, -0.418], [s * 0.076, 1.220, -0.408], [s * 0.076, 1.165, -0.400],
    ], 0.0155, { radial: 5, zone: 'leather', uTiles: 1, vScale: 22, color: strapC });
    addBox(g, [s * 0.076, 1.238, -0.408], [0.044, 0.032, 0.016], { zone: 'metal', seg: 8, color: lc(C.buckle) });
    detail(g, () => addBox(g, [s * 0.076, 1.238, -0.417], [0.020, 0.010, 0.006], { zone: 'flat', seg: 6, color: lc(C.ink) }));
  }
  // side pockets
  for (const s of [1, -1]) {
    addLoft(g, {
      seg: 10, zone: 'canvas', uTiles: 2, vScale: 6.5, yRef: 1.0, capTop: true,
      rings: [
        { y: 1.095, rx: 0.028, rz: 0.066, cx: s * 0.168, cz: -0.255, p: 0.6 },
        { y: 1.118, rx: 0.042, rz: 0.086, cx: s * 0.174, cz: -0.255, p: 0.6 },
        { y: 1.220, rx: 0.042, rz: 0.086, cx: s * 0.174, cz: -0.258, p: 0.6 },
        { y: 1.248, rx: 0.028, rz: 0.070, cx: s * 0.166, cz: -0.255, p: 0.6 },
      ],
      color: lc(C.canvasD),
    });
    detail(g, () => addBox(g, [s * 0.216, 1.232, -0.258], [0.008, 0.008, 0.090], { zone: 'flat', seg: 6, color: lc(C.ink) }));
  }
  // shoulder-strap anchors behind the shoulders (ink),
  addBox(g, [0, 1.492, -0.150], [0.230, 0.030, 0.030], { zone: 'canvas', uTiles: 2, vScale: 8, seg: 8, color: mul(canvas, 0.8) });
}

function buildBedroll(g, pivot) {
  // canvas roll lying across the top of the pack; pivot = [x,y,z], built in local coords
  const [px, py, pz] = pivot;
  const M = mat4(px, py, pz, 0, 0, Math.PI / 2); // loft Y -> world X
  addLoft(g, {
    seg: 14, zone: 'canvas', uTiles: 5, vScale: 6.5, yRef: -0.24, capTop: true, capBottom: true, matrix: M,
    rings: [
      { y: -0.238, rx: 0.060, rz: 0.060, p: 0.95 },
      { y: -0.226, rx: 0.078, rz: 0.078, p: 0.95 },
      { y: -0.120, rx: 0.082, rz: 0.082, p: 0.95 },
      { y: 0.000, rx: 0.083, rz: 0.083, p: 0.95 },
      { y: 0.120, rx: 0.082, rz: 0.082, p: 0.95 },
      { y: 0.226, rx: 0.078, rz: 0.078, p: 0.95 },
      { y: 0.238, rx: 0.060, rz: 0.060, p: 0.95 },
    ],
    color: lc(C.roll),
    colorFn: (x, y, z, t, c) => {
      // local y is the roll axis; local z is world -Y... lighten the top of the roll
      const f = 0.86 + 0.16 * clamp01((y + 0.24) / 0.48);
      return [c[0] * f, c[1] * f * 0.99, c[2] * f * 0.95];
    },
  });
  // two leather wrap straps
  for (const ax of [-0.115, 0.115]) {
    addLoft(g, {
      seg: 12, zone: 'leather', uTiles: 4, vScale: 22,
      matrix: mat4(px, py, pz, 0, 0, Math.PI / 2),
      rings: [
        { y: ax - 0.014, rx: 0.086, rz: 0.086, p: 0.95 },
        { y: ax - 0.010, rx: 0.089, rz: 0.089, p: 0.95 },
        { y: ax + 0.010, rx: 0.089, rz: 0.089, p: 0.95 },
        { y: ax + 0.014, rx: 0.086, rz: 0.086, p: 0.95 },
      ],
      color: lc(C.strap),
    });
  }
  // spiral ends (both sides), so the roll reads as a rolled bedroll
  for (const s of [1, -1]) {
    const pts = [];
    const N = 26;
    for (let k = 0; k <= N; k++) {
      const a = k * 0.40;
      const r = 0.008 + 0.052 * (k / N);
      pts.push([px + s * 0.240, py + Math.cos(a) * r, pz + Math.sin(a) * r]);
    }
    addTube(g, pts, 0.0075, { radial: 5, zone: 'rope', uTiles: 1, vScale: 18, color: lc(C.rollD) });
  }
}

function buildCanteen(g) {
  const cx = 0.214, cz = -0.206;
  // canteen body (flattened metal flask)
  addLoft(g, {
    seg: 14, zone: 'metal', uTiles: 3, vScale: 9, yRef: 1.0,
    rings: [
      { y: 1.045, rx: 0.030, rz: 0.046, cx, cz, p: 0.8 },
      { y: 1.062, rx: 0.048, rz: 0.064, cx, cz, p: 0.8 },
      { y: 1.130, rx: 0.052, rz: 0.068, cx, cz, p: 0.8 },
      { y: 1.195, rx: 0.046, rz: 0.060, cx, cz, p: 0.8 },
      { y: 1.212, rx: 0.026, rz: 0.036, cx, cz, p: 0.8 },
    ],
    color: lc(C.metal),
    colorFn: (x, y, z, t, c) => {
      const f = 0.84 + 0.24 * clamp01((y - 1.05) / 0.12) - 0.08 * clamp01((-z + cz + 0.04) / 0.08);
      return [c[0] * f, c[1] * f, c[2] * f * 0.98];
    },
  });
  // neck + cap
  addLoft(g, {
    seg: 10, zone: 'metal', uTiles: 1, vScale: 14,
    rings: [{ y: 1.208, rx: 0.020, rz: 0.024, cx, cz, p: 0.9 }, { y: 1.230, rx: 0.018, rz: 0.022, cx, cz, p: 0.9 }],
    color: mul(lc(C.metal), 0.9),
  });
  addLoft(g, {
    seg: 10, zone: 'metal', uTiles: 1, vScale: 14, capTop: true,
    rings: [{ y: 1.228, rx: 0.025, rz: 0.029, cx, cz: cz - 0.004, p: 0.8 }, { y: 1.254, rx: 0.023, rz: 0.027, cx, cz: cz - 0.006, p: 0.8 }],
    color: lc(C.cap),
  });
  // canvas holder band
  addLoft(g, {
    seg: 14, zone: 'canvas', uTiles: 3, vScale: 10,
    rings: [
      { y: 1.088, rx: 0.052, rz: 0.068, cx, cz, p: 0.8 },
      { y: 1.096, rx: 0.057, rz: 0.073, cx, cz, p: 0.8 },
      { y: 1.136, rx: 0.057, rz: 0.073, cx, cz, p: 0.8 },
      { y: 1.144, rx: 0.052, rz: 0.068, cx, cz, p: 0.8 },
    ],
    color: lc(C.canvasD),
  });
  // ink ring line
  detail(g, () => addLoft(g, {
    seg: 14, zone: 'flat',
    rings: [
      { y: 1.158, rx: 0.0535, rz: 0.0695, cx, cz, p: 0.8 },
      { y: 1.166, rx: 0.0530, rz: 0.0690, cx, cz, p: 0.8 },
    ],
    color: mul(lc(C.metal), 0.4),
  }));
}

// ============================================================ poses =========
// Angles in radians. Arm: sh/el/wr = shoulder, elbow, wrist Euler (YXZ).
// Foot: ankle target in ground space, yaw, and the knee pole direction.
const POSES = {
  stand: {
    root: [0, -0.006, 0],
    pelvis: [0, 0, 0],
    torso: [0.02, 0.0, 0.0],
    head: [-0.01, 0.0, 0.0],
    backpack: [0, 0, 0],
    armL: { sh: [0.04, 0.06, 0.12], el: [-0.18, 0.0, 0.05], wr: [0.0, 0.0, 0.0] },
    armR: { sh: [0.04, -0.06, -0.12], el: [-0.18, 0.0, -0.05], wr: [0.0, 0.0, 0.0] },
    footL: { ankle: [0.108, 0.12, 0.0], yaw: 0.15, pole: [0.06, 0.0, 1.0] },
    footR: { ankle: [-0.108, 0.12, 0.0], yaw: -0.15, pole: [-0.06, 0.0, 1.0] },
  },
  skate: {
    root: [0, -0.115, 0],
    pelvis: [0.04, -1.02, 0.0],
    torso: [0.10, -0.72, 0.05],
    head: [-0.03, 0.60, 0.0],
    backpack: [0.02, 0, 0],
    armL: { sh: [-0.34, 0.10, 0.80], el: [-0.74, 0.0, 0.40], wr: [0.0, 0.0, 0.2] },
    armR: { sh: [0.02, 0.0, -0.94], el: [-0.62, 0.0, -0.42], wr: [0.0, 0.0, -0.2] },
    footL: { ankle: [0.02, 0.12, 0.215], yaw: -1.25, pole: [-0.72, 0.15, 0.68] },
    footR: { ankle: [0.02, 0.12, -0.155], yaw: -1.95, pole: [-0.72, 0.15, -0.68] },
  },
  push: {
    root: [0.0, -0.10, 0.03],
    pelvis: [0.05, -0.85, 0.0],
    torso: [0.20, -0.60, 0.03],
    head: [-0.12, 0.48, 0.0],
    backpack: [0.03, 0, 0],
    armL: { sh: [-0.78, 0.05, 0.46], el: [-0.46, 0.0, 0.10], wr: [0.0, 0.0, 0.15] },
    armR: { sh: [0.52, 0.0, -0.56], el: [-0.42, 0.0, -0.12], wr: [0.0, 0.0, -0.15] },
    footL: { ankle: [0.0, 0.12, 0.13], yaw: -1.38, pole: [-0.78, 0.12, 0.62] },
    footR: { ankle: [0.135, 0.12, -0.265], yaw: -0.42, pole: [-0.25, 0.20, 1.0] },
  },
};

const HIP_X = 0.095, HIP_Y = 0.945, HIP_Z = 0.0;
const LEG_L1 = 0.420, LEG_L2 = 0.405; // hip->knee, knee->ankle (m)
const ANKLE_Y = 0.12;

// Scratch objects for setSkaterPose (no allocations per call).
const _H = new THREE.Vector3(), _A = new THREE.Vector3(), _POLE = new THREE.Vector3();
const _T = new THREE.Vector3(), _S = new THREE.Vector3(), _K = new THREE.Vector3();
const _qU = new THREE.Quaternion(), _qL = new THREE.Quaternion(), _qF = new THREE.Quaternion(), _qInv = new THREE.Quaternion();
const _mBasis = new THREE.Matrix4(), _eul = new THREE.Euler(0, 0, 0, 'YXZ');
const _footEul = new THREE.Euler(0, 0, 0, 'YXZ');

function setBoneQuat(out, dir, zHint) {
  // Local +Y points opposite to the bone direction; local +Z follows zHint.
  const yx = -dir.x, yy = -dir.y, yz = -dir.z;
  let zx = zHint.x, zy = zHint.y, zz = zHint.z;
  const d = zx * yx + zy * yy + zz * yz;
  zx -= yx * d; zy -= yy * d; zz -= yz * d;
  let l = Math.hypot(zx, zy, zz);
  if (l < 1e-6) { zx = 0; zy = 0; zz = 1; l = 1; }
  zx /= l; zy /= l; zz /= l;
  const xx = yy * zz - yz * zy, xy = yz * zx - yx * zz, xz = yx * zy - yy * zx;
  _mBasis.set(
    xx, yx, zx, 0,
    xy, yy, zy, 0,
    xz, yz, zz, 0,
    0, 0, 0, 1,
  );
  out.setFromRotationMatrix(_mBasis);
}

function solveLeg(upper, lower, footNode, foot) {
  // _H = hip in ground space, foot = { ankle, yaw, pole }
  _A.fromArray(foot.ankle);
  _POLE.fromArray(foot.pole);
  _T.subVectors(_A, _H);
  let d = _T.length();
  const maxD = LEG_L1 + LEG_L2 - 0.004, minD = Math.abs(LEG_L1 - LEG_L2) + 0.03;
  if (d > maxD) { _T.multiplyScalar(maxD / d); d = maxD; }
  else if (d < minD) { _T.multiplyScalar(minD / d); d = minD; }
  _T.multiplyScalar(1 / d); // unit direction hip -> ankle
  const a = (LEG_L1 * LEG_L1 - LEG_L2 * LEG_L2 + d * d) / (2 * d);
  const h = Math.sqrt(Math.max(LEG_L1 * LEG_L1 - a * a, 0));
  const pd = _POLE.x * _T.x + _POLE.y * _T.y + _POLE.z * _T.z;
  _POLE.x -= _T.x * pd; _POLE.y -= _T.y * pd; _POLE.z -= _T.z * pd;
  let pl = _POLE.length();
  if (pl < 1e-6) { _POLE.set(0, 0, 1); pl = 1; }
  _POLE.multiplyScalar(1 / pl);
  _K.set(_H.x + _T.x * a + _POLE.x * h, _H.y + _T.y * a + _POLE.y * h, _H.z + _T.z * a + _POLE.z * h);
  // thigh
  _S.subVectors(_K, _H).normalize();
  setBoneQuat(_qU, _S, _POLE);
  upper.quaternion.copy(_qU);
  // shin
  _S.set(_H.x + _T.x * d - _K.x, _H.y + _T.y * d - _K.y, _H.z + _T.z * d - _K.z).normalize();
  setBoneQuat(_qL, _S, _POLE);
  _qInv.copy(_qU).invert();
  lower.quaternion.copy(_qInv).multiply(_qL);
  // foot: flat on the ground, yawed (local rotation = qL^-1 * qF)
  _footEul.set(0, foot.yaw, 0, 'YXZ');
  _qF.setFromEuler(_footEul);
  _qInv.copy(_qL).invert();
  footNode.quaternion.copy(_qInv).multiply(_qF);
}

function applyArm(arm, def) {
  arm.sh.rotation.set(def.sh[0], def.sh[1], def.sh[2]);
  arm.el.rotation.set(def.el[0], def.el[1], def.el[2]);
  arm.wr.rotation.set(def.wr[0], def.wr[1], def.wr[2]);
}

function setSkaterPoseImpl(group, nodes, poseName) {
  const pose = POSES[poseName];
  if (!pose) return false;
  const rx = pose.root[0], ry = pose.root[1] + (group.userData.skaterBaseY || 0), rz = pose.root[2];
  group.position.set(rx, ry, rz);
  nodes.pelvis.rotation.set(pose.pelvis[0], pose.pelvis[1], pose.pelvis[2]);
  nodes.torso.rotation.set(pose.torso[0], pose.torso[1], pose.torso[2]);
  nodes.head.rotation.set(pose.head[0], pose.head[1], pose.head[2]);
  nodes.backpack.rotation.set(pose.backpack[0], pose.backpack[1], pose.backpack[2]);
  applyArm(nodes.armL, pose.armL);
  applyArm(nodes.armR, pose.armR);
  // legs: hips move with the root offset; ankles stay where the pose puts them
  _H.set(HIP_X + rx, HIP_Y + ry, HIP_Z + rz);
  solveLeg(nodes.upperLegL, nodes.lowerLegL, nodes.footL, pose.footL);
  _H.set(-HIP_X + rx, HIP_Y + ry, HIP_Z + rz);
  solveLeg(nodes.upperLegR, nodes.lowerLegR, nodes.footR, pose.footR);
  group.userData.skater.pose = poseName;
  return true;
}

// ------------------------------------------------------------- public API ---

/**
 * Build the skater as a THREE.Group. Parts are named groups so they can be
 * rotated or swapped; each holds one merged mesh plus (optionally) an ink hull.
 * options: { pose: 'stand'|'skate'|'push', outline: boolean, outlineWidth: number, ink: string }
 */
export function createSkater(options = {}) {
  const poseName = POSES[options.pose] ? options.pose : 'stand';
  const outline = options.outline !== false;
  const baseW = options.outlineWidth ?? 0.0065;
  const assets = getAssets(options.ink || C.ink);

  const root = new THREE.Group();
  root.name = 'skater';
  const abs = {};
  const nodes = {};

  const part = (name, parentName, pivot, build, width) => {
    const g = new GeoBuf();
    build(g);
    g.translate(-pivot[0], -pivot[1], -pivot[2]);
    const node = new THREE.Group();
    node.name = name;
    node.userData.skaterPart = true;
    const pp = parentName ? abs[parentName] : [0, 0, 0];
    node.position.set(pivot[0] - pp[0], pivot[1] - pp[1], pivot[2] - pp[2]);
    node.rotation.order = 'YXZ';
    const mesh = new THREE.Mesh(g.toGeometry(), assets.material);
    mesh.name = name + '_mesh';
    mesh.castShadow = false;
    mesh.receiveShadow = false;
    node.add(mesh);
    const w = width === undefined ? baseW : width;
    if (outline && w > 0) {
      const hull = new THREE.Mesh(buildHullGeometry(g, w), assets.outlineMaterial);
      hull.name = name + '_ink';
      node.add(hull);
    }
    (parentName ? nodes[parentName] : root).add(node);
    abs[name] = pivot;
    nodes[name] = node;
    return node;
  };

  // trunk
  part('torso', null, [0, 1.0, 0], buildTorso);
  part('pelvis', null, [0, 0.95, 0], buildPelvis);
  // head
  part('head', 'torso', [0, 1.535, 0], buildHead, baseW * 0.85);
  // backpack, bedroll, canteen (children of the torso, so they lean with it)
  part('backpack', 'torso', [0, 1.30, -0.14], buildBackpack);
  const rollPivot = [0, 1.588, -0.262];
  part('bedroll', 'backpack', rollPivot, (g) => buildBedroll(g, rollPivot), baseW * 0.9);
  part('canteen', 'backpack', [0.214, 1.13, -0.206], buildCanteen, baseW * 0.75);
  // arms
  for (const s of [1, -1]) {
    const tag = s > 0 ? 'L' : 'R';
    const shP = [s * 0.215, 1.445, 0];
    const elP = [s * 0.232, 1.148, 0];
    const wrP = [s * 0.232, 0.872, 0];
    part('upper_arm_' + tag, 'torso', shP, (g) => buildUpperArm(g, s));
    part('lower_arm_' + tag, 'upper_arm_' + tag, elP, (g) => buildLowerArm(g, s));
    part('hand_' + tag, 'lower_arm_' + tag, wrP, (g) => buildHand(g, s), baseW * 0.55);
  }
  // legs
  for (const s of [1, -1]) {
    const tag = s > 0 ? 'L' : 'R';
    part('upper_leg_' + tag, null, [s * HIP_X, HIP_Y, HIP_Z], (g) => buildUpperLeg(g, s));
    part('lower_leg_' + tag, 'upper_leg_' + tag, [s * HIP_X, 0.525, 0.012], (g) => buildLowerLeg(g, s));
    part('foot_' + tag, 'lower_leg_' + tag, [s * HIP_X, ANKLE_Y, 0.012], (g) => buildFoot(g, s), baseW * 0.9);
  }

  const rigNodes = {
    torso: nodes.torso, head: nodes.head, pelvis: nodes.pelvis, backpack: nodes.backpack,
    upperLegL: nodes.upper_leg_L, lowerLegL: nodes.lower_leg_L, footL: nodes.foot_L,
    upperLegR: nodes.upper_leg_R, lowerLegR: nodes.lower_leg_R, footR: nodes.foot_R,
    armL: { sh: nodes.upper_arm_L, el: nodes.lower_arm_L, wr: nodes.hand_L },
    armR: { sh: nodes.upper_arm_R, el: nodes.lower_arm_R, wr: nodes.hand_R },
  };
  root.userData.skater = { nodes: rigNodes, pose: poseName, baseW };

  setSkaterPoseImpl(root, rigNodes, poseName);
  return root;
}

/**
 * Set the pose: 'stand' | 'skate' | 'push'. Moves the root by the pose offset,
 * rotates torso/head/arms and solves both legs so the feet stay planted.
 * Allocates nothing; safe to call at any time (only on pose changes).
 */
export function setSkaterPose(group, poseName) {
  const sk = group && group.userData && group.userData.skater;
  if (!sk || !POSES[poseName]) return false;
  return setSkaterPoseImpl(group, sk.nodes, poseName);
}

/** Current pose name ('stand' | 'skate' | 'push') or null. */
export function getSkaterPose(group) {
  return (group && group.userData && group.userData.skater && group.userData.skater.pose) || null;
}

/**
 * Count triangles and draw calls (one draw call per mesh: the part mesh and its
 * ink hull) for a skater group. Returns a fresh plain object.
 */
export function getSkaterStats(group) {
  let triangles = 0, drawCalls = 0, parts = 0, inkTriangles = 0, vertices = 0;
  group.traverse((o) => {
    if (o.userData && o.userData.skaterPart) parts++;
    if (!o.isMesh || !o.geometry) return;
    const geo = o.geometry;
    const t = (geo.index ? geo.index.count : geo.attributes.position.count) / 3;
    triangles += t;
    vertices += geo.attributes.position.count;
    drawCalls++;
    if (/_ink$/.test(o.name || '')) inkTriangles += t;
  });
  return {
    triangles, drawCalls, parts, vertices,
    meshTriangles: triangles - inkTriangles,
    outlineTriangles: inkTriangles,
    budget: SKATER_TRI_BUDGET,
    overBudget: triangles > SKATER_TRI_BUDGET,
  };
}
