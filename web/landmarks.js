// Exterior Game Bible landmarks for Rogersville Skate World.
//
// Lightweight silhouette props only — no interiors, no custom building
// volumes, no audio. Each site is one merged ink-hulled mesh plus a shared
// glow card, so the whole layer stays inside a phone draw-call budget.
//
// Canon sites (story_state.js):
//   NATHAN_SITE  transmitter tower
//   DELLA_SITE   Last Stop bar exterior
//   HOME_SITE    1205 Turner Lindsey plot cues
//   HELP_SITE    outskirts roadblock and radio bait
//
// Map frame matches the rest of the web world: x east, y north, three.js
// position (x, height, -y). groundHeight(x, y) is optional.

import * as THREE from './three.module.js';
import { NATHAN_SITE, DELLA_SITE, HOME_SITE, HELP_SITE } from './story_state.js';

export const LANDMARK_SITES = Object.freeze({
  nathan: Object.freeze({
    id: 'nathan', name: 'Rogersville Transmitter Tower',
    x: NATHAN_SITE.x, y: NATHAN_SITE.y, radius: 18, height: 32,
  }),
  della: Object.freeze({
    id: 'della', name: 'The Last Stop Bar exterior',
    x: DELLA_SITE.x, y: DELLA_SITE.y, radius: 10, height: 5.2,
  }),
  home: Object.freeze({
    id: 'home', name: '1205 Turner Lindsey',
    x: HOME_SITE.x, y: HOME_SITE.y, radius: 12, height: 2.4,
  }),
  help: Object.freeze({
    id: 'help', name: 'Highway 72 / Outskirts Roadblock',
    x: HELP_SITE.x, y: HELP_SITE.y, radius: 14, height: 3.4,
  }),
  // F15 (boss call from F12): the one landmark on the spawn -> 1205 walk.
  // Scene metres, same frame as HOME_SITE; 10.9 m off Turner Lindsey Road.
  oak: Object.freeze({
    id: 'oak', name: 'The Leaning Oak',
    x: 84, y: -661, radius: 8, height: 8.4,
  }),
});

export const LANDMARK_IDS = Object.freeze(['nathan', 'della', 'home', 'help', 'oak']);
export const LANDMARK_DRAW_BUDGET = 10;
export const LANDMARK_TRI_BUDGET = 4200;
export const LANDMARK_INK = '#14110e';
export const LANDMARK_PALETTE = Object.freeze({
  ink: LANDMARK_INK,
  steel: '#6a706c',
  steelDark: '#3a403c',
  rust: '#8a4e32',
  wood: '#8a6844',
  woodDark: '#5a4030',
  paint: '#c4b08a',
  paintRed: '#8e3a32',
  chalk: '#2a2e2c',
  amber: '#ffb24a',
  neon: '#ff8a4a',
  battery: '#4a5248',
  canvas: '#c8b48a',
  warning: '#d8b03a',
});

const NIGHT_PRESETS = { Dawn: 0.18, Noon: 0, Golden: 0.22, Dusk: 0.68, Night: 1 };
const clamp = (v, lo, hi) => Math.min(hi, Math.max(lo, v));

const _rgbCache = new Map();
function rgb(hex) {
  let c = _rgbCache.get(hex);
  if (!c) {
    const col = new THREE.Color(hex);
    c = [col.r, col.g, col.b];
    _rgbCache.set(hex, c);
  }
  return c;
}
const vsub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
const vcross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const vdot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];

class Soup {
  constructor() { this.pos = []; this.col = []; this.inkPos = []; this.inkCol = []; }
  tri(a, b, c, color) {
    this.pos.push(a[0], a[1], a[2], b[0], b[1], b[2], c[0], c[1], c[2]);
    this.col.push(color[0], color[1], color[2], color[0], color[1], color[2], color[0], color[1], color[2]);
  }
  inkTri(a, b, c, color) {
    this.inkPos.push(a[0], a[1], a[2], b[0], b[1], b[2], c[0], c[1], c[2]);
    this.inkCol.push(color[0], color[1], color[2], color[0], color[1], color[2], color[0], color[1], color[2]);
  }
  triInk(a, b, c, ref, color, inkRgb, inkT) {
    const n = vcross(vsub(b, a), vsub(c, a));
    const cen = [(a[0] + b[0] + c[0]) / 3, (a[1] + b[1] + c[1]) / 3, (a[2] + b[2] + c[2]) / 3];
    let A = a, B = b, C = c;
    if (vdot(n, vsub(cen, ref)) < 0) { B = c; C = b; }
    this.tri(A, B, C, color);
    if (!inkRgb) return;
    const ex = (p) => {
      const dx = p[0] - ref[0], dy = p[1] - ref[1], dz = p[2] - ref[2];
      const l = Math.hypot(dx, dy, dz) || 1;
      const f = (l + inkT) / l;
      return [ref[0] + dx * f, ref[1] + dy * f, ref[2] + dz * f];
    };
    this.inkTri(ex(A), ex(C), ex(B), inkRgb);
  }
  geometry() {
    const g = new THREE.BufferGeometry();
    const bodyVerts = this.pos.length / 3;
    const inkVerts = this.inkPos.length / 3;
    const pos = inkVerts ? this.pos.concat(this.inkPos) : this.pos;
    const col = inkVerts ? this.col.concat(this.inkCol) : this.col;
    g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
    g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
    if (inkVerts) {
      g.addGroup(0, bodyVerts, 0);
      g.addGroup(bodyVerts, inkVerts, 1);
    }
    g.computeVertexNormals();
    g.computeBoundingSphere();
    g.computeBoundingBox();
    return g;
  }
}

function addBox(soup, cx, cy, cz, sx, sy, sz, colorRgb, inkRgb, inkT, yaw = 0) {
  const hx = sx / 2, hy = sy / 2, hz = sz / 2;
  const c = Math.cos(yaw), s = Math.sin(yaw);
  const pt = (x, y, z) => [cx + x * c + z * s, cy + y, cz - x * s + z * c];
  const corners = [
    pt(-hx, -hy, -hz), pt(hx, -hy, -hz), pt(hx, -hy, hz), pt(-hx, -hy, hz),
    pt(-hx, hy, -hz), pt(hx, hy, -hz), pt(hx, hy, hz), pt(-hx, hy, hz),
  ];
  const ref = [cx, cy, cz];
  const faces = [
    [0, 1, 2, 3], [4, 7, 6, 5], [0, 4, 5, 1],
    [1, 5, 6, 2], [2, 6, 7, 3], [3, 7, 4, 0],
  ];
  for (const [a, b, d, e] of faces) {
    soup.triInk(corners[a], corners[b], corners[d], ref, colorRgb, inkRgb, inkT);
    soup.triInk(corners[a], corners[d], corners[e], ref, colorRgb, inkRgb, inkT);
  }
}

function addLimb(soup, a, b, r0, r1, sides, lightRgb, darkRgb, inkRgb, inkT) {
  const dir = vsub(b, a);
  const len = Math.hypot(dir[0], dir[1], dir[2]) || 1e-6;
  const d = [dir[0] / len, dir[1] / len, dir[2] / len];
  const refV = Math.abs(d[1]) < 0.9 ? [0, 1, 0] : [1, 0, 0];
  let u = vcross(d, refV);
  const ul = Math.hypot(u[0], u[1], u[2]) || 1e-6;
  u = [u[0] / ul, u[1] / ul, u[2] / ul];
  const v = vcross(d, u);
  const lightDir = [-0.55, 0.45, 0.62];
  const ring = (center, r) => {
    const out = [];
    for (let k = 0; k < sides; k++) {
      const ang = 2 * Math.PI * k / sides;
      const ca = Math.cos(ang), sa = Math.sin(ang);
      out.push([
        center[0] + (u[0] * ca + v[0] * sa) * r,
        center[1] + (u[1] * ca + v[1] * sa) * r,
        center[2] + (u[2] * ca + v[2] * sa) * r,
      ]);
    }
    return out;
  };
  const rA = ring(a, r0), rB = ring(b, r1);
  const mid = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2];
  for (let k = 0; k < sides; k++) {
    const j = (k + 1) % sides;
    const n = vcross(vsub(rB[k], rA[k]), vsub(rB[j], rA[k]));
    const nl = Math.hypot(n[0], n[1], n[2]) || 1;
    const lit = (n[0] * lightDir[0] + n[1] * lightDir[1] + n[2] * lightDir[2]) / nl;
    const color = lit > 0.1 ? lightRgb : darkRgb;
    soup.triInk(rA[k], rB[k], rB[j], mid, color, inkRgb, inkT);
    soup.triInk(rA[k], rB[j], rA[j], mid, color, inkRgb, inkT);
  }
}

function pal() {
  const p = LANDMARK_PALETTE;
  return {
    ink: rgb(p.ink), steel: rgb(p.steel), steelDark: rgb(p.steelDark),
    rust: rgb(p.rust), wood: rgb(p.wood), woodDark: rgb(p.woodDark),
    paint: rgb(p.paint), paintRed: rgb(p.paintRed), chalk: rgb(p.chalk),
    amber: rgb(p.amber), neon: rgb(p.neon), battery: rgb(p.battery),
    canvas: rgb(p.canvas), warning: rgb(p.warning),
  };
}

function buildNathan(soup, c) {
  const inkT = 0.07;
  addBox(soup, 0, 0.18, 0, 1.8, 0.36, 1.8, c.steelDark, c.ink, inkT);
  addLimb(soup, [0, 0.3, 0], [0, 30.4, 0], 0.42, 0.14, 6, c.steel, c.steelDark, c.ink, 0.06);
  for (let i = 0; i < 7; i++) {
    const y = 3.2 + i * 3.8;
    const w = 1.15 - i * 0.08;
    addBox(soup, 0, y, 0, w, 0.08, 0.08, c.steelDark, c.ink, 0.03);
    addBox(soup, 0, y, 0, 0.08, 0.08, w, c.steelDark, c.ink, 0.03);
  }
  const anchors = [[11.5, 0.08, 0], [-6.2, 0.08, 9.6], [-5.4, 0.08, -10.1]];
  for (const a of anchors) {
    addLimb(soup, [0, 24.5, 0], a, 0.035, 0.03, 4, c.steel, c.steelDark, c.ink, 0.02);
    addBox(soup, a[0], 0.16, a[2], 0.38, 0.32, 0.38, c.steelDark, c.ink, 0.04);
  }
  addBox(soup, 2.4, 0.55, 1.6, 1.5, 1.1, 0.9, c.rust, c.ink, 0.05);
  addBox(soup, 2.4, 1.18, 1.6, 1.2, 0.16, 0.7, c.steelDark, c.ink, 0.03);
  addLimb(soup, [1.7, 0.35, 1.2], [0.3, 0.22, 0.3], 0.05, 0.05, 4, c.steelDark, c.ink, c.ink, 0.02);
  addBox(soup, 0, 30.7, 0, 0.42, 0.42, 0.42, c.amber, c.ink, 0.04);
}

function buildDella(soup, c) {
  const inkT = 0.05;
  addBox(soup, 0, 0.08, 0.4, 6.4, 0.16, 3.2, c.woodDark, c.ink, inkT);
  addBox(soup, -2.6, 1.45, 1.5, 0.18, 2.7, 0.18, c.wood, c.ink, 0.04);
  addBox(soup, 2.6, 1.45, 1.5, 0.18, 2.7, 0.18, c.wood, c.ink, 0.04);
  addBox(soup, 0, 2.85, 1.5, 5.6, 0.16, 0.22, c.woodDark, c.ink, 0.04);
  addBox(soup, 0, 3.55, 0.15, 3.8, 1.35, 0.12, c.paint, c.ink, 0.05);
  addBox(soup, 0, 3.55, 0.22, 3.45, 1.05, 0.04, c.paintRed, null, 0);
  addBox(soup, -2.15, 1.55, 1.55, 0.22, 0.38, 0.22, c.amber, c.ink, 0.03);
  addBox(soup, 2.15, 1.55, 1.55, 0.22, 0.38, 0.22, c.amber, c.ink, 0.03);
  addBox(soup, 0, 2.55, 1.62, 1.8, 0.18, 0.08, c.neon, c.ink, 0.03);
  addBox(soup, 3.3, 1.15, 0.2, 0.12, 1.6, 1.2, c.woodDark, c.ink, 0.04);
  addBox(soup, 3.3, 1.2, 0.2, 0.04, 1.28, 1.0, c.chalk, null, 0);
}

function buildHome(soup, c) {
  const inkT = 0.045;
  addLimb(soup, [-3.4, 0, 1.6], [-3.4, 1.15, 1.6], 0.07, 0.06, 5, c.wood, c.woodDark, c.ink, 0.03);
  addBox(soup, -3.4, 1.38, 1.6, 0.62, 0.48, 0.92, c.steelDark, c.ink, 0.04);
  addBox(soup, -3.12, 1.34, 1.6, 0.05, 0.22, 0.46, c.paint, null, 0);
  addBox(soup, -2.98, 1.48, 1.6, 0.10, 0.10, 0.26, c.paintRed, c.ink, 0.02);
  // Block digits so 1205 reads even without the sign atlas.
  const digit = (x, z, w) => addBox(soup, x, 1.34, z, 0.03, 0.16, w, c.paint, null, 0);
  digit(-3.09, 1.42, 0.08);
  digit(-3.09, 1.52, 0.08);
  digit(-3.09, 1.62, 0.08);
  digit(-3.09, 1.74, 0.10);
  for (let i = 0; i < 5; i++) {
    const x = -4.2 + i * 1.7;
    addBox(soup, x, 0.55, -2.4, 0.12, 1.1, 0.12, c.wood, c.ink, 0.03);
  }
  addBox(soup, -0.8, 0.95, -2.4, 7.0, 0.08, 0.08, c.woodDark, c.ink, 0.03);
  addBox(soup, -0.8, 0.55, -2.4, 7.0, 0.08, 0.08, c.woodDark, c.ink, 0.03);
  addBox(soup, 2.8, 0.42, 1.1, 1.15, 0.84, 0.62, c.battery, c.ink, 0.05);
  addBox(soup, 2.8, 0.88, 1.1, 0.9, 0.08, 0.42, c.steel, c.ink, 0.03);
  addBox(soup, 1.6, 0.12, 2.4, 2.4, 0.24, 0.7, c.woodDark, c.ink, 0.04);
  addBox(soup, 1.6, 0.28, 2.85, 2.4, 0.12, 0.28, c.wood, c.ink, 0.03);
}

function buildHelp(soup, c) {
  const inkT = 0.05;
  const horse = (x, z, yaw) => {
    addBox(soup, x, 0.55, z, 1.9, 0.18, 0.16, c.warning, c.ink, 0.04, yaw);
    addBox(soup, x, 0.95, z, 1.9, 0.18, 0.16, c.paintRed, c.ink, 0.04, yaw);
    const c0 = Math.cos(yaw), s0 = Math.sin(yaw);
    addLimb(soup, [x - 0.7 * c0, 0, z + 0.7 * s0], [x - 0.7 * c0, 1.15, z + 0.7 * s0], 0.05, 0.04, 4, c.wood, c.woodDark, c.ink, 0.03);
    addLimb(soup, [x + 0.7 * c0, 0, z - 0.7 * s0], [x + 0.7 * c0, 1.15, z - 0.7 * s0], 0.05, 0.04, 4, c.wood, c.woodDark, c.ink, 0.03);
  };
  horse(-1.6, 0.4, 0.12);
  horse(1.8, -0.3, -0.18);
  addBox(soup, -1.6, 0.55, 0.4, 2.3, 0.2, 0.18, c.warning, c.ink, 0.04, 0.12);
  addBox(soup, 1.8, 0.95, -0.3, 2.3, 0.2, 0.18, c.paintRed, c.ink, 0.04, -0.18);
  addBox(soup, -3.6, 1.35, 1.8, 0.1, 2.5, 0.1, c.steelDark, c.ink, 0.03);
  addBox(soup, -3.6, 2.35, 1.8, 1.15, 0.85, 0.08, c.warning, c.ink, 0.04);
  addBox(soup, 3.8, 1.25, -1.6, 0.1, 2.3, 0.1, c.steelDark, c.ink, 0.03);
  addBox(soup, 3.8, 2.15, -1.6, 1.05, 0.75, 0.08, c.paintRed, c.ink, 0.04);
  addBox(soup, 0.2, 0.38, 2.6, 0.7, 0.76, 0.5, c.steelDark, c.ink, 0.04);
  addLimb(soup, [0.2, 0.7, 2.6], [0.2, 2.8, 2.6], 0.055, 0.035, 4, c.steel, c.steelDark, c.ink, 0.02);
  addBox(soup, 0.2, 2.85, 2.6, 0.28, 0.18, 0.28, c.amber, c.ink, 0.03);
  addBox(soup, 4.6, 0.22, 0.8, 1.4, 0.18, 0.7, c.canvas, c.ink, 0.04);
}

// F15: The Leaning Oak — a wind-bent oak on the south shoulder of Turner
// Lindsey between 1295 and 1205, right beside the risk-2 route cache.
function buildOak(soup, c) {
  const inkT = 0.05;
  addBox(soup, 0, 0.12, 0, 1.5, 0.24, 1.2, c.woodDark, c.ink, inkT);
  addLimb(soup, [0, 0.1, 0], [1.7, 4.7, 0.2], 0.44, 0.26, 5, c.wood, c.woodDark, c.ink, inkT);
  addLimb(soup, [1.35, 3.6, 0.1], [3.3, 5.6, 0.6], 0.2, 0.1, 4, c.wood, c.woodDark, c.ink, 0.04);
  addLimb(soup, [1.7, 4.6, 0.2], [0.5, 6.3, -0.4], 0.2, 0.1, 4, c.wood, c.woodDark, c.ink, 0.04);
  addBox(soup, 2.2, 5.9, 0.2, 2.6, 1.5, 2.2, c.rust, c.ink, 0.05, 0.3);
  addBox(soup, 0.7, 6.8, -0.2, 2.0, 1.2, 1.8, c.rust, c.ink, 0.05, 0.2);
  addBox(soup, 3.3, 5.2, 0.7, 1.5, 1.0, 1.4, c.woodDark, c.ink, 0.05, 0.35);
  addBox(soup, 1.9, 7.5, 0.1, 1.4, 0.7, 1.3, c.rust, c.ink, 0.04, 0.25);
  // A pale blaze mark on the trunk facing the road (north side).
  addBox(soup, 0.92, 2.35, -0.26, 0.3, 0.42, 0.06, c.paint, c.ink, 0.02);
}

const BUILDERS = {
  nathan: buildNathan,
  della: buildDella,
  home: buildHome,
  help: buildHelp,
  oak: buildOak,
};

export function buildLandmarkGeometry(id) {
  const soup = new Soup();
  const builder = BUILDERS[id];
  if (!builder) throw new Error('unknown landmark ' + id);
  builder(soup, pal());
  return soup.geometry();
}

export function landmarkPlacements() {
  return LANDMARK_IDS.map((id) => {
    const s = LANDMARK_SITES[id];
    return { id, name: s.name, x: s.x, y: s.y, radius: s.radius, height: s.height };
  });
}

export function landmarkBounds(id) {
  const s = LANDMARK_SITES[id];
  if (!s) return null;
  return {
    id,
    minX: s.x - s.radius, maxX: s.x + s.radius,
    minY: s.y - s.radius, maxY: s.y + s.radius,
    height: s.height,
  };
}

export function landmarkDrawPlan() {
  return {
    sites: LANDMARK_IDS.length,
    opaqueMeshes: LANDMARK_IDS.length,
    glowMeshes: 1,
    signCards: 1,
    drawCalls: LANDMARK_IDS.length + 1 + 1,
    budget: LANDMARK_DRAW_BUDGET,
  };
}

// Local offsets from each site origin, matching the builder geometry.
// three.js z is -map y, so a builder +z sits on the south face.
export const LANDMARK_SIGN_CARDS = Object.freeze([
  Object.freeze({ id: 'della', lx: 0, ly: 3.55, lz: 0.28, w: 3.4, h: 1.02, yaw: 0, atlas: 'lastStop' }),
  Object.freeze({ id: 'della', lx: 3.36, ly: 1.2, lz: 0.2, w: 0.96, h: 1.22, yaw: Math.PI / 2, atlas: 'chalk' }),
  Object.freeze({ id: 'home', lx: -3.08, ly: 1.34, lz: 1.6, w: 0.44, h: 0.2, yaw: Math.PI / 2, atlas: 'mail' }),
  Object.freeze({ id: 'help', lx: -3.6, ly: 2.35, lz: 1.86, w: 1.08, h: 0.78, yaw: 0, atlas: 'slow' }),
  Object.freeze({ id: 'help', lx: 3.8, ly: 2.15, lz: -1.54, w: 0.98, h: 0.68, yaw: 0, atlas: 'detour' }),
]);

function triCount(geo) {
  const p = geo && geo.getAttribute && geo.getAttribute('position');
  return p ? Math.floor(p.count / 3) : 0;
}

function makeSignAtlas() {
  if (typeof document === 'undefined' || !document.createElement) return null;
  try {
    const canvas = document.createElement('canvas');
    canvas.width = 512;
    canvas.height = 256;
    const ctx = canvas.getContext('2d');
    if (!ctx) return null;
    ctx.fillStyle = '#c4b08a';
    ctx.fillRect(0, 0, 512, 256);
    ctx.fillStyle = '#8e3a32';
    ctx.fillRect(8, 8, 240, 112);
    ctx.fillStyle = '#f4e6c8';
    ctx.font = 'bold 42px sans-serif';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText('LAST STOP', 128, 64);
    ctx.fillStyle = '#2a2e2c';
    ctx.fillRect(264, 8, 240, 112);
    ctx.fillStyle = '#e4ddd0';
    ctx.font = 'bold 26px sans-serif';
    ctx.fillText('TONIGHT', 384, 48);
    ctx.fillText('SOUP  ·  COFFEE', 384, 84);
    ctx.fillStyle = '#2c3034';
    ctx.fillRect(8, 136, 160, 104);
    ctx.fillStyle = '#f4e6c8';
    ctx.font = 'bold 48px sans-serif';
    ctx.fillText('1205', 88, 188);
    ctx.fillStyle = '#d8b03a';
    ctx.fillRect(184, 136, 152, 104);
    ctx.fillStyle = '#2a2010';
    ctx.font = 'bold 26px sans-serif';
    ctx.fillText('SLOW', 260, 170);
    ctx.font = 'bold 18px sans-serif';
    ctx.fillText('ROAD CLOSED', 260, 206);
    ctx.fillStyle = '#8e3a32';
    ctx.fillRect(352, 136, 152, 104);
    ctx.fillStyle = '#f4e6c8';
    ctx.font = 'bold 32px sans-serif';
    ctx.fillText('DETOUR', 428, 188);
    const tex = new THREE.CanvasTexture(canvas);
    tex.name = 'rsw_landmark_signs';
    tex.colorSpace = THREE.SRGBColorSpace;
    tex.flipY = true;
    tex.needsUpdate = true;
    return tex;
  } catch (e) {
    return null;
  }
}

function makeGlowGeometry() {
  const g = new THREE.PlaneGeometry(1, 1);
  g.computeBoundingSphere();
  return g;
}

const ATLAS_RECTS = Object.freeze({
  lastStop: [8, 8, 248, 120],
  chalk: [264, 8, 504, 120],
  mail: [8, 136, 168, 240],
  slow: [184, 136, 336, 240],
  detour: [352, 136, 504, 240],
});

function atlasUV(name) {
  const r = ATLAS_RECTS[name];
  const W = 512, H = 256;
  return {
    u0: r[0] / W, u1: r[2] / W,
    v0: 1 - r[3] / H, v1: 1 - r[1] / H,
  };
}

function buildSignGeometry(groundY) {
  const pos = [];
  const uv = [];
  const idx = [];
  const bases = [];
  for (const card of LANDMARK_SIGN_CARDS) {
    const site = LANDMARK_SITES[card.id];
    const gy = groundY(site.x, site.y);
    const cx = site.x + card.lx;
    const cy = gy + card.ly;
    const cz = -site.y + card.lz;
    const { u0, v0, u1, v1 } = atlasUV(card.atlas);
    const c = Math.cos(card.yaw), s = Math.sin(card.yaw);
    const hw = card.w / 2, hh = card.h / 2;
    const corners = [[-hw, hh], [hw, hh], [-hw, -hh], [hw, -hh]];
    const uvs = [[u0, v1], [u1, v1], [u0, v0], [u1, v0]];
    const base = pos.length / 3;
    for (let i = 0; i < 4; i++) {
      const lx = corners[i][0], ly = corners[i][1];
      pos.push(cx + lx * c, cy + ly, cz - lx * s);
      uv.push(uvs[i][0], uvs[i][1]);
      bases.push({ siteX: site.x, siteY: site.y, localY: card.ly + ly });
    }
    idx.push(base, base + 2, base + 1, base + 1, base + 2, base + 3);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  g.setIndex(idx);
  g.computeVertexNormals();
  g.computeBoundingSphere();
  g.userData.signBases = bases;
  return g;
}

export function createLandmarks({
  scene = null, groundHeight = null, quality = 2,
} = {}) {
  const height = typeof groundHeight === 'function' ? groundHeight : () => 0;
  const safeY = (x, y) => {
    const h = height(x, y);
    return Number.isFinite(h) ? h : 0;
  };

  const group = new THREE.Group();
  group.name = 'rogersville-landmarks';
  const disposables = [];
  const addDisposable = (d) => { if (d && disposables.indexOf(d) < 0) disposables.push(d); };

  const bodyMat = new THREE.MeshStandardMaterial({
    vertexColors: true, roughness: 0.92, metalness: 0.04, flatShading: true,
    side: THREE.FrontSide, fog: true,
  });
  const glowMat = new THREE.MeshBasicMaterial({
    color: 0xffb24a, transparent: true, opacity: 0.0,
    blending: THREE.AdditiveBlending, depthWrite: false, fog: false,
    side: THREE.DoubleSide, toneMapped: false,
  });
  addDisposable(bodyMat);
  addDisposable(glowMat);
  const atlas = makeSignAtlas();
  if (atlas) addDisposable(atlas);
  const signMat = atlas ? new THREE.MeshBasicMaterial({
    map: atlas, transparent: false, fog: true, toneMapped: true,
    side: THREE.DoubleSide, polygonOffset: true,
    polygonOffsetFactor: -1, polygonOffsetUnits: -1,
  }) : null;
  if (signMat) addDisposable(signMat);

  const geos = {};
  let triangles = 0;
  for (const id of LANDMARK_IDS) {
    geos[id] = buildLandmarkGeometry(id);
    triangles += triCount(geos[id]);
    addDisposable(geos[id]);
  }
  const glowGeo = makeGlowGeometry();
  addDisposable(glowGeo);

  const meshes = [];
  for (const id of LANDMARK_IDS) {
    const site = LANDMARK_SITES[id];
    const mesh = new THREE.Mesh(geos[id], bodyMat);
    mesh.name = 'landmark-' + id;
    mesh.castShadow = false;
    mesh.receiveShadow = true;
    mesh.frustumCulled = true;
    mesh.position.set(site.x, safeY(site.x, site.y), -site.y);
    group.add(mesh);
    meshes.push(mesh);
  }

  const glowAnchors = [
    { id: 'nathan', x: NATHAN_SITE.x, y: NATHAN_SITE.y, lift: 30.7, sx: 1.4, sy: 1.4, blink: true },
    { id: 'della', x: 2287.55, y: -2565.55, lift: 1.55, sx: 0.7, sy: 0.9, blink: false },
    { id: 'della', x: 2291.85, y: -2565.55, lift: 1.55, sx: 0.7, sy: 0.9, blink: false },
    { id: 'della', x: 2289.7, y: -2565.48, lift: 2.55, sx: 1.8, sy: 0.35, blink: false },
    { id: 'help', x: 420.2, y: -977.4, lift: 2.85, sx: 0.45, sy: 0.45, blink: true },
    { id: 'home', x: 156.8, y: -681.9, lift: 0.95, sx: 0.28, sy: 0.22, blink: false },
  ];
  const glowMesh = new THREE.InstancedMesh(glowGeo, glowMat, glowAnchors.length);
  glowMesh.name = 'landmark-glows';
  glowMesh.frustumCulled = true;
  glowMesh.castShadow = false;
  glowMesh.receiveShadow = false;
  glowMesh.renderOrder = 5;
  const _m = new THREE.Matrix4();
  const _p = new THREE.Vector3();
  const _q = new THREE.Quaternion();
  const _s = new THREE.Vector3();
  function writeGlows(night, elapsed) {
    for (let i = 0; i < glowAnchors.length; i++) {
      const a = glowAnchors[i];
      const blink = a.blink ? (0.35 + 0.65 * (0.5 + 0.5 * Math.sin(elapsed * 3.1 + i))) : 1;
      const k = Math.max(0.001, night * blink);
      _p.set(a.x, safeY(a.x, a.y) + a.lift, -a.y);
      _s.set(a.sx * (0.7 + 0.3 * k), a.sy * (0.7 + 0.3 * k), 1);
      _m.compose(_p, _q, _s);
      glowMesh.setMatrixAt(i, _m);
    }
    glowMesh.instanceMatrix.needsUpdate = true;
    glowMesh.computeBoundingSphere();
  }
  writeGlows(0, 0);
  group.add(glowMesh);

  let signMesh = null;
  if (signMat) {
    const signGeo = buildSignGeometry(safeY);
    addDisposable(signGeo);
    signMesh = new THREE.Mesh(signGeo, signMat);
    signMesh.name = 'landmark-signs';
    signMesh.frustumCulled = false;
    signMesh.castShadow = false;
    signMesh.receiveShadow = false;
    signMesh.renderOrder = 2;
    group.add(signMesh);
  }

  let night = 0;
  let wet = 0;
  let elapsed = 0;
  let currentQuality = clamp(Math.round(Number.isFinite(quality) ? quality : 2), 0, 2);
  let visible = true;
  let disposed = false;

  function applyGlow() {
    const on = visible && night > 0.04 && currentQuality >= 0;
    glowMesh.visible = on;
    glowMat.opacity = on ? Math.min(0.72, 0.18 + night * 0.52) * (1 - 0.12 * wet) : 0;
  }

  function reseat() {
    for (const mesh of meshes) {
      const id = mesh.name.slice('landmark-'.length);
      const site = LANDMARK_SITES[id];
      mesh.position.set(site.x, safeY(site.x, site.y), -site.y);
    }
    if (signMesh) {
      const pos = signMesh.geometry.getAttribute('position');
      const bases = signMesh.geometry.userData.signBases || [];
      for (let i = 0; i < bases.length; i++) {
        pos.setY(i, bases[i].localY + safeY(bases[i].siteX, bases[i].siteY));
      }
      pos.needsUpdate = true;
      signMesh.geometry.computeBoundingSphere();
    }
    writeGlows(night, elapsed);
    return meshes.length;
  }

  function update(_player, dt) {
    if (disposed) return 0;
    const step = clamp(Number(dt) || 0, 0, 0.25);
    elapsed += step;
    if (night > 0.04) writeGlows(night, elapsed);
    applyGlow();
    return meshes.length + (glowMesh.visible ? 1 : 0);
  }

  function setNight(t) {
    const n = Number(t);
    night = clamp(Number.isFinite(n) ? n : 0, 0, 1);
    applyGlow();
    return night;
  }
  function setPreset(name) {
    if (Object.prototype.hasOwnProperty.call(NIGHT_PRESETS, name)) setNight(NIGHT_PRESETS[name]);
  }
  function setWet(t) {
    const n = Number(t);
    wet = clamp(Number.isFinite(n) ? n : 0, 0, 1);
    applyGlow();
    return wet;
  }
  function setQuality(level) {
    currentQuality = clamp(Math.round(Number.isFinite(Number(level)) ? Number(level) : 2), 0, 2);
    applyGlow();
    return currentQuality;
  }
  function setVisible(v) {
    visible = !!v;
    group.visible = visible;
    applyGlow();
    return visible;
  }

  function debug() {
    const draws = visible ? meshes.length + (glowMesh.visible ? 1 : 0) + (signMesh ? 1 : 0) : 0;
    return {
      sites: landmarkPlacements(),
      drawCalls: draws,
      drawBudget: LANDMARK_DRAW_BUDGET,
      triangles,
      triBudget: LANDMARK_TRI_BUDGET,
      night, wet, quality: currentQuality, visible, disposed,
      atlas: !!atlas,
    };
  }

  function dispose() {
    if (disposed) return;
    disposed = true;
    if (group.parent) group.parent.remove(group);
    for (const d of disposables) {
      if (d && typeof d.dispose === 'function') d.dispose();
    }
    group.clear();
  }

  if (scene) scene.add(group);
  applyGlow();

  return {
    group, update, setNight, setPreset, setWet, setQuality, setVisible,
    reseat, debug, dispose,
    get visible() { return visible; },
  };
}
