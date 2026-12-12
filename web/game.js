// Rogersville Skate World: third-person 3D test build.
//
// The town is the real Rogersville footprint (town.json, exported from OpenStreetMap).
// The player kit is the Blender kit ported from src/rogersville_world: the same numbers,
// kept in the Blender local frame (+X forward, Y left, Z up) and mapped once on the way
// in, so the models here match the ones the world build makes.
//
// Camera: third person, behind and above the player, drag to look round, wheel to zoom.

import * as THREE from 'three';

const hudVeh = document.getElementById('hud-veh');
const hudSpeed = document.getElementById('hud-speed');
const hint = document.getElementById('hint');
const canvas = document.getElementById('c');

const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
const lerp = (a, b, t) => a + (b - a) * t;

// ---------------------------------------------------------------- vehicles --

// maxV m/s, accel/brake m/s^2, turn rad/s, cam chase distance in metres, fov degrees.
const VEH = {
  skate: { name: 'Skateboard', maxV: 8,  accel: 3.2, brake: 7.0,  drag: 0.55, turn: 2.7,
           len: 0.88, w: 0.26, cam: 4.2, fov: 68 },
  bike:  { name: 'Bicycle',    maxV: 11, accel: 2.6, brake: 8.0,  drag: 0.35, turn: 1.9,
           len: 1.72, w: 0.70, cam: 5.1, fov: 64 },
  car:   { name: 'Sedan',      maxV: 22, accel: 5.2, brake: 13.0, drag: 0.16, turn: 1.5,
           len: 4.90, w: 1.85, cam: 9.2, fov: 58 },
};

// Road width in metres by OSM highway class, as in the Blender road cross-sections.
const ROAD_W = {
  motorway: 14, trunk: 12, primary: 11, secondary: 9, tertiary: 7.5, residential: 6.5,
  living_street: 5, service: 4, unclassified: 6, track: 3.5, path: 2.5, footway: 2,
};

// Sun-bleached palette, same family as the world build.
const MAT = {
  body: '#8d979e', glass: '#22303a', tire: '#161a1c', dark: '#23272a', chrome: '#c7ccd1',
  deck: '#c2452a', grip: '#26262a', hub: '#7d858b', truck: '#8d9499',
  frame: '#1f6f73', seat: '#3a2f28',
  hoodie: '#2f5d8a', jeans: '#3b4a5a', skin: '#c99a72', shoe: '#e8e4da', cap: '#c4473a',
  asphalt: '#4b4e53', asphaltWide: '#43464b', dash: '#e2c45c',
  water: '#2f6d8c', roof: '#5d5a54',
};
const WALLS = ['#cbbba1', '#bdac93', '#d5c9b6', '#b09a7f', '#c2b39b', '#a3907a'];

// ------------------------------------------------------ renderer and scene --

const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance' });
renderer.setPixelRatio(Math.min(2, window.devicePixelRatio || 1));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.02;

const scene = new THREE.Scene();
scene.fog = new THREE.Fog(0xc3d0d3, 240, 1250);

const camera = new THREE.PerspectiveCamera(VEH.skate.fov, 1, 0.1, 6000);

function skyTexture() {
  const c = document.createElement('canvas');
  c.width = 4; c.height = 256;
  const g = c.getContext('2d');
  const grad = g.createLinearGradient(0, 0, 0, 256);
  grad.addColorStop(0.00, '#4f7ea6');
  grad.addColorStop(0.40, '#93b3c9');
  grad.addColorStop(0.58, '#cfdcdd');
  grad.addColorStop(0.72, '#d9dcc6');
  grad.addColorStop(1.00, '#b9c0a4');
  g.fillStyle = grad;
  g.fillRect(0, 0, 4, 256);
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

const sky = new THREE.Mesh(
  new THREE.SphereGeometry(2600, 24, 16),
  new THREE.MeshBasicMaterial({ map: skyTexture(), side: THREE.BackSide, depthWrite: false, fog: false })
);
scene.add(sky);

scene.add(new THREE.HemisphereLight(0xdfeaf2, 0x6d7355, 1.05));

const sun = new THREE.DirectionalLight(0xfff1d8, 2.1);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -48;
sun.shadow.camera.right = 48;
sun.shadow.camera.top = 48;
sun.shadow.camera.bottom = -48;
sun.shadow.camera.near = 1;
sun.shadow.camera.far = 240;
sun.shadow.bias = -0.0005;
sun.shadow.normalBias = 0.035;
scene.add(sun);
scene.add(sun.target);
const SUN_OFFSET = new THREE.Vector3(32, 62, 26);

function resize() {
  const w = window.innerWidth;
  const h = window.innerHeight;
  renderer.setSize(w, h, false);
  camera.aspect = w / h;
  camera.updateProjectionMatrix();
}
window.addEventListener('resize', resize);
resize();

// ------------------------------------------------- the Blender-frame kit ----

// Blender local frame: +X forward, Y left, Z up. Three: X forward, Y up, Z right.
const to3 = (x, y, z) => [x, z, -y];

function unit(v) {
  const l = Math.hypot(v[0], v[1], v[2]) || 1e-9;
  return [v[0] / l, v[1] / l, v[2] / l];
}
function cross(a, b) {
  return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
}

// Triangles grouped by colour, so one vehicle is a handful of meshes.
class Kit {
  constructor() { this.parts = new Map(); }
  add(colour, x, y, z) {
    let a = this.parts.get(colour);
    if (!a) { a = []; this.parts.set(colour, a); }
    a.push(x, y, z);
  }
  tri(colour, p0, p1, p2) {
    this.add(colour, p0[0], p0[1], p0[2]);
    this.add(colour, p1[0], p1[1], p1[2]);
    this.add(colour, p2[0], p2[1], p2[2]);
  }
  quad(colour, p0, p1, p2, p3) {
    this.tri(colour, p0, p1, p2);
    this.tri(colour, p0, p2, p3);
  }
  build(roughness) {
    const group = new THREE.Group();
    for (const [colour, arr] of this.parts) {
      const geo = new THREE.BufferGeometry();
      geo.setAttribute('position', new THREE.Float32BufferAttribute(arr, 3));
      geo.computeVertexNormals();
      const mat = new THREE.MeshStandardMaterial({
        color: new THREE.Color(colour),
        roughness: roughness === undefined ? 0.72 : roughness,
        metalness: 0.08,
        side: THREE.DoubleSide,
      });
      const mesh = new THREE.Mesh(geo, mat);
      mesh.castShadow = true;
      mesh.receiveShadow = true;
      group.add(mesh);
    }
    return group;
  }
}

// Extruded XZ side profile across Y with per-point half-widths, as vehicles.py.
function extrude(kit, colour, profile, widths) {
  const n = profile.length;
  const ring = [];
  for (const side of [-1, 1]) {
    for (let i = 0; i < n; i++) {
      ring.push(to3(profile[i][0], side * widths[i], profile[i][1]));
    }
  }
  for (let i = 0; i < n; i++) {
    const j = (i + 1) % n;
    kit.quad(colour, ring[i], ring[n + i], ring[n + j], ring[j]);
  }
  for (const end of [0, 1]) {
    let cx = 0, cz = 0;
    for (let k = 0; k < n; k++) { cx += profile[k][0]; cz += profile[k][1]; }
    cx /= n; cz /= n;
    const off = end * n;
    const sy = end === 0 ? -widths[0] : widths[0];
    const centre = to3(cx, sy, cz);
    for (let i = 0; i < n; i++) {
      const j = (i + 1) % n;
      if (end === 0) kit.tri(colour, centre, ring[j], ring[i]);
      else kit.tri(colour, centre, ring[n + i], ring[n + j]);
    }
  }
}

// Cylinder wheel (axis Y), tire tread, dark annulus and chrome hub disc, as vehicles.py.
function wheelAt(kit, colourTire, colourHub, cx, cy, cz, radius, width) {
  const seg = 14;
  const ring = [[], []];
  for (let s = 0; s < 2; s++) {
    const side = s === 0 ? -1 : 1;
    for (let k = 0; k < seg; k++) {
      const a = 2 * Math.PI * k / seg;
      ring[s].push(to3(cx + radius * Math.cos(a), cy + side * width / 2, cz + radius * Math.sin(a)));
    }
  }
  for (let k = 0; k < seg; k++) {
    const j = (k + 1) % seg;
    kit.quad(colourTire, ring[0][k], ring[1][k], ring[1][j], ring[0][j]);
  }
  for (let s = 0; s < 2; s++) {
    const sy = s === 0 ? cy - width / 2 : cy + width / 2;
    const inner = [];
    for (let k = 0; k < seg; k++) {
      const a = 2 * Math.PI * k / seg;
      inner.push(to3(cx + 0.52 * radius * Math.cos(a), sy, cz + 0.52 * radius * Math.sin(a)));
    }
    const hub = to3(cx, sy, cz);
    for (let k = 0; k < seg; k++) {
      const j = (k + 1) % seg;
      if (s === 0) {
        kit.quad(colourTire, ring[0][k], ring[0][j], inner[j], inner[k]);
        kit.tri(colourHub, hub, inner[j], inner[k]);
      } else {
        kit.quad(colourTire, ring[1][k], inner[k], inner[j], ring[1][j]);
        kit.tri(colourHub, hub, inner[k], inner[j]);
      }
    }
  }
}

// Round capped tube, as player_transport.py: frame tubes, limbs, axles.
function tube(kit, colour, p0, p1, radius, sides) {
  const n = sides || 8;
  const d = unit([p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]]);
  const ref = Math.abs(d[2]) < 0.95 ? [0, 0, 1] : [0, 1, 0];
  const u = unit(cross(d, ref));
  const v = cross(d, u);
  const rings = [];
  for (const end of [p0, p1]) {
    const pts = [];
    for (let k = 0; k < n; k++) {
      const a = 2 * Math.PI * k / n;
      const c = radius * Math.cos(a);
      const s = radius * Math.sin(a);
      pts.push(to3(end[0] + c * u[0] + s * v[0],
                   end[1] + c * u[1] + s * v[1],
                   end[2] + c * u[2] + s * v[2]));
    }
    rings.push(pts);
  }
  for (let k = 0; k < n; k++) {
    const j = (k + 1) % n;
    kit.quad(colour, rings[0][k], rings[0][j], rings[1][j], rings[1][k]);
  }
  const c0 = to3(p0[0], p0[1], p0[2]);
  const c1 = to3(p1[0], p1[1], p1[2]);
  for (let k = 0; k < n; k++) {
    const j = (k + 1) % n;
    kit.tri(colour, c0, rings[0][j], rings[0][k]);
    kit.tri(colour, c1, rings[1][k], rings[1][j]);
  }
}

// Low-poly latitude/longitude ball: heads, hands, knees, cap crowns.
function ball(kit, colour, c, radius, seg, rings) {
  const cols = seg || 8;
  const rows = [];
  for (let i = 1; i < (rings || 5); i++) {
    const th = Math.PI * i / (rings || 5);
    const rr = radius * Math.sin(th);
    const zz = c[2] + radius * Math.cos(th);
    const row = [];
    for (let k = 0; k < cols; k++) {
      const ph = 2 * Math.PI * k / cols;
      row.push(to3(c[0] + rr * Math.cos(ph), c[1] + rr * Math.sin(ph), zz));
    }
    rows.push(row);
  }
  const top = to3(c[0], c[1], c[2] + radius);
  const bot = to3(c[0], c[1], c[2] - radius);
  for (let k = 0; k < cols; k++) {
    const j = (k + 1) % cols;
    kit.tri(colour, top, rows[0][k], rows[0][j]);
  }
  for (let i = 0; i < rows.length - 1; i++) {
    for (let k = 0; k < cols; k++) {
      const j = (k + 1) % cols;
      kit.quad(colour, rows[i][k], rows[i + 1][k], rows[i + 1][j], rows[i][j]);
    }
  }
  const last = rows[rows.length - 1];
  for (let k = 0; k < cols; k++) {
    const j = (k + 1) % cols;
    kit.tri(colour, bot, last[j], last[k]);
  }
}

// Axis-aligned box: centre and full sizes, as skate_kit._add_box.
function box(kit, colour, cx, cy, cz, sx, sy, sz) {
  const hx = sx / 2, hy = sy / 2, hz = sz / 2;
  const P = (x, y, z) => to3(cx + x * hx, cy + y * hy, cz + z * hz);
  const p = [];
  for (const z of [-1, 1]) {
    for (const y of [-1, 1]) {
      for (const x of [-1, 1]) p.push(P(x, y, z));
    }
  }
  // p order: z=-1: (-,-) (+,-) (-,+) (+,+) then z=+1 the same.
  kit.quad(colour, p[0], p[1], p[3], p[2]);
  kit.quad(colour, p[4], p[5], p[7], p[6]);
  kit.quad(colour, p[0], p[1], p[5], p[4]);
  kit.quad(colour, p[2], p[3], p[7], p[6]);
  kit.quad(colour, p[0], p[2], p[6], p[4]);
  kit.quad(colour, p[1], p[3], p[7], p[5]);
}

// ------------------------------------------------------- the player kit -----

function skateboardKit(kit) {
  // 0.88 m street deck with kicked nose and tail, from player_transport.py.
  const profile = [[-0.44, 0.12], [-0.36, 0.075], [0.36, 0.075], [0.44, 0.12],
                   [0.36, 0.105], [-0.36, 0.105]];
  const widths = [0.05, 0.09, 0.10, 0.05, 0.10, 0.10];
  extrude(kit, MAT.deck, profile, widths);
  box(kit, MAT.grip, 0.0, 0.0, 0.105, 0.72, 0.19, 0.002);
  for (const sx of [-0.25, 0.25]) {
    box(kit, MAT.truck, sx, 0.0, 0.058, 0.10, 0.20, 0.017);
    box(kit, MAT.truck, sx, 0.0, 0.030, 0.05, 0.18, 0.028);
    tube(kit, MAT.chrome, [sx, -0.12, 0.027], [sx, 0.12, 0.027], 0.007);
  }
}

function bicycleKit(kit) {
  // 1.72 m cruiser, 26 in wheels, diamond frame with riser bars.
  const radius = 0.34;
  const rear = [-0.52, 0.0, radius];
  const front = [0.52, 0.0, radius];
  const bb = [-0.02, 0.0, 0.30];
  const seatTop = [-0.20, 0.0, 0.92];
  const headLow = [0.42, 0.0, 0.90];
  const headTop = [0.40, 0.0, 1.02];

  tube(kit, MAT.frame, bb, seatTop, 0.017);
  tube(kit, MAT.frame, seatTop, headTop, 0.017);
  tube(kit, MAT.frame, bb, headLow, 0.019);
  tube(kit, MAT.frame, headTop, headLow, 0.024);
  for (const sy of [-0.04, 0.04]) {
    tube(kit, MAT.frame, [bb[0], sy, bb[2]], [rear[0], sy, rear[2]], 0.016);
    tube(kit, MAT.frame, [seatTop[0], sy, 0.88], [rear[0], sy, rear[2]], 0.014);
    tube(kit, MAT.frame, [headLow[0], sy, headLow[2]], [front[0], sy, front[2]], 0.016);
  }
  tube(kit, MAT.chrome, [rear[0], -0.04, rear[2]], [rear[0], 0.04, rear[2]], 0.012);
  tube(kit, MAT.chrome, [front[0], -0.04, front[2]], [front[0], 0.04, front[2]], 0.012);

  tube(kit, MAT.chrome, headTop, [0.42, 0.0, 1.12], 0.018);
  tube(kit, MAT.chrome, [0.42, -0.30, 1.12], [0.42, 0.30, 1.12], 0.014);
  for (const sy of [-1, 1]) {
    tube(kit, MAT.dark, [0.42, sy * 0.22, 1.12], [0.42, sy * 0.31, 1.12], 0.022);
  }
  box(kit, MAT.seat, seatTop[0], 0.0, seatTop[2], 0.26, 0.11, 0.05);

  tube(kit, MAT.chrome, [bb[0], -0.10, bb[2]], [bb[0], 0.10, bb[2]], 0.014);
  tube(kit, MAT.dark, [bb[0], 0.10, bb[2]], [0.15, 0.12, bb[2]], 0.012);
  tube(kit, MAT.dark, [bb[0], -0.10, bb[2]], [-0.19, -0.12, bb[2]], 0.012);
  box(kit, MAT.dark, 0.15, 0.12, 0.29, 0.10, 0.12, 0.02);
  box(kit, MAT.dark, -0.19, -0.12, 0.29, 0.10, 0.12, 0.02);
}

// Joint positions per pose, straight from player_transport._RIDER_POSES.
const RIDER_POSES = {
  skate: {
    hip: [0.0, 0.0, 0.98], chest: [0.0, 0.0, 1.40], head: [0.0, 0.0, 1.56],
    shoulder: { 1: [0.0, 0.20, 1.36], '-1': [0.0, -0.20, 1.36] },
    elbow: { 1: [0.08, 0.32, 1.16], '-1': [0.08, -0.32, 1.16] },
    hand: { 1: [0.14, 0.36, 1.00], '-1': [0.14, -0.36, 1.00] },
    hipSide: { 1: [0.0, 0.10, 0.98], '-1': [0.0, -0.10, 0.98] },
    knee: { 1: [0.08, 0.11, 0.58], '-1': [0.08, -0.11, 0.58] },
    ankle: { 1: [0.02, 0.11, 0.20], '-1': [0.02, -0.11, 0.20] },
    footZ: 0.13,
  },
  bike: {
    hip: [-0.16, 0.0, 1.02], chest: [0.08, 0.0, 1.34], head: [0.16, 0.0, 1.50],
    shoulder: { 1: [0.06, 0.20, 1.30], '-1': [0.06, -0.20, 1.30] },
    elbow: { 1: [0.26, 0.22, 1.16], '-1': [0.26, -0.22, 1.16] },
    hand: { 1: [0.40, 0.26, 1.10], '-1': [0.40, -0.26, 1.10] },
    hipSide: { 1: [-0.16, 0.10, 1.02], '-1': [-0.16, -0.10, 1.02] },
    knee: { 1: [0.10, 0.12, 0.72], '-1': [0.00, -0.12, 0.72] },
    ankle: { 1: [0.15, 0.12, 0.40], '-1': [-0.19, -0.12, 0.40] },
    footZ: 0.33,
  },
};

function riderKit(pose, kit) {
  const p = RIDER_POSES[pose];
  const hip = p.hip, chest = p.chest, head = p.head;

  tube(kit, MAT.jeans, p.hipSide[1], p.hipSide['-1'], 0.12);
  tube(kit, MAT.hoodie, hip, chest, 0.16);
  tube(kit, MAT.hoodie, p.shoulder[1], p.shoulder['-1'], 0.07);
  tube(kit, MAT.skin, chest, [head[0], head[1], head[2] - 0.12], 0.05);
  ball(kit, MAT.skin, head, 0.11);
  ball(kit, MAT.cap, [head[0] - 0.02, head[1], head[2] + 0.035], 0.118);
  box(kit, MAT.cap, head[0] + 0.07, head[1], head[2] + 0.05, 0.09, 0.16, 0.015);

  for (const side of [1, -1]) {
    const key = String(side);
    const sh = p.shoulder[key], el = p.elbow[key], hd = p.hand[key];
    tube(kit, MAT.hoodie, sh, el, 0.055);
    tube(kit, MAT.hoodie, el, hd, 0.05);
    ball(kit, MAT.skin, hd, 0.055, 6, 4);

    const hs = p.hipSide[key], kn = p.knee[key], an = p.ankle[key];
    tube(kit, MAT.jeans, hs, kn, 0.085);
    tube(kit, MAT.jeans, kn, an, 0.07);
    ball(kit, MAT.jeans, kn, 0.075);
    tube(kit, MAT.shoe, [an[0] - 0.06, an[1], p.footZ], [an[0] + 0.12, an[1], p.footZ], 0.045);
  }
}

function sedanKit(kit) {
  // Camry-class sedan, 4.9 x 1.85 x 1.44 m, from vehicles.build_sedan.
  const lower = [[2.45, 0.22], [2.47, 0.52], [2.30, 0.68], [1.30, 0.78],
                 [-1.60, 0.76], [-2.30, 0.68], [-2.47, 0.52], [-2.45, 0.22],
                 [-2.30, 0.18], [-1.86, 0.18], [-1.74, 0.46], [-1.50, 0.58],
                 [-1.26, 0.46], [-1.14, 0.18], [1.14, 0.18], [1.26, 0.46],
                 [1.50, 0.58], [1.74, 0.46], [1.86, 0.18], [2.30, 0.18]];
  const widths = [0.84, 0.92, 0.90, 0.88, 0.88, 0.90, 0.92, 0.84, 0.80, 0.80,
                  0.80, 0.80, 0.80, 0.80, 0.80, 0.80, 0.80, 0.80, 0.80, 0.80];
  extrude(kit, MAT.body, lower, widths);

  const cabin = [[1.35, 0.78], [0.95, 1.22], [0.45, 1.42], [-0.45, 1.38],
                 [-0.88, 1.12], [-1.15, 0.76]];
  extrude(kit, MAT.glass, cabin, [0.80, 0.70, 0.66, 0.66, 0.70, 0.80]);

  for (const px of [-0.45, 0.45]) {
    for (const sy of [-1, 1]) {
      box(kit, MAT.body, px, sy * 0.70, 1.02, 0.09, 0.07, 0.38);
    }
  }
  box(kit, MAT.body, 0.0, 0.0, 1.40, 1.05, 1.30, 0.07);
  for (const sy of [-1, 1]) {
    box(kit, MAT.body, 0.98, sy * 0.84, 1.08, 0.08, 0.12, 0.12);
  }

  const hl = 2.45, width = 1.85;
  box(kit, MAT.dark, hl - 0.02, 0.0, 0.34, 0.16, width * 0.92, 0.20);
  box(kit, MAT.dark, -hl + 0.02, 0.0, 0.34, 0.16, width * 0.92, 0.20);
  box(kit, MAT.dark, hl + 0.03, 0.0, 0.58, 0.06, width * 0.45, 0.20);
  for (const sy of [-1, 1]) {
    box(kit, MAT.chrome, hl + 0.02, sy * width * 0.30, 0.60, 0.06, width * 0.24, 0.15);
    box(kit, MAT.dark, -hl - 0.02, sy * width * 0.30, 0.62, 0.06, width * 0.24, 0.14);
  }
}

// --------------------------------------------------------------- the rigs ---

// One spinning wheel: its own group so it turns about the axle (three +Z).
function spinningWheel(radius, width, tire, hub, spokes) {
  const kit = new Kit();
  wheelAt(kit, tire, hub, 0, 0, 0, radius, width);
  if (spokes) {
    for (const sy of [-width * 0.45, width * 0.45]) {
      for (let k = 0; k < 12; k++) {
        const a = 2 * Math.PI * k / 12;
        tube(kit, hub, [0, sy, 0],
             [radius * 0.88 * Math.cos(a), sy, radius * 0.88 * Math.sin(a)], 0.004, 4);
      }
    }
  }
  return { group: kit.build(0.62), radius };
}

function makeRig(type) {
  const root = new THREE.Group();
  const lean = new THREE.Group();
  root.add(lean);
  const wheels = [];

  const addWheel = (x, y, z, radius, width, tire, hub, spokes) => {
    const w = spinningWheel(radius, width, tire, hub, spokes);
    w.group.position.set(...to3(x, y, z));
    lean.add(w.group);
    wheels.push(w);
  };

  if (type === 'skate') {
    const kit = new Kit();
    skateboardKit(kit);
    lean.add(kit.build(0.55));
    const rider = new Kit();
    riderKit('skate', rider);
    lean.add(rider.build(0.9));
    for (const sx of [-0.25, 0.25]) {
      for (const sy of [-0.11, 0.11]) {
        addWheel(sx, sy, 0.027, 0.027, 0.032, MAT.tire, MAT.hub, false);
      }
    }
  } else if (type === 'bike') {
    const kit = new Kit();
    bicycleKit(kit);
    lean.add(kit.build(0.6));
    const rider = new Kit();
    riderKit('bike', rider);
    lean.add(rider.build(0.9));
    addWheel(-0.52, 0, 0.34, 0.34, 0.05, MAT.tire, MAT.chrome, true);
    addWheel(0.52, 0, 0.34, 0.34, 0.05, MAT.tire, MAT.chrome, true);
  } else {
    const kit = new Kit();
    sedanKit(kit);
    lean.add(kit.build(0.45));
    for (const sx of [1.50, -1.50]) {
      for (const sy of [-0.80, 0.80]) {
        addWheel(sx, sy, 0.33, 0.33, 0.24, MAT.tire, MAT.chrome, false);
      }
    }
  }

  root.visible = false;
  scene.add(root);
  return { root, lean, wheels };
}

const rigs = {
  skate: makeRig('skate'),
  bike: makeRig('bike'),
  car: makeRig('car'),
};

// ------------------------------------------------------------- the town -----

const player = { x: 0, y: 0, h: 0, v: 0, type: 'skate' };
const input = { left: false, right: false, gas: false, brake: false };
const town = { roads: [], water: [], buildings: [], buildingBB: [] };

// Merged geometry with per-vertex colour: roads, water, buildings.
class Paint {
  constructor() { this.pos = []; this.col = []; }
  tri(a, b, c, colour) {
    this.pos.push(a[0], a[1], a[2], b[0], b[1], b[2], c[0], c[1], c[2]);
    for (let i = 0; i < 3; i++) this.col.push(colour.r, colour.g, colour.b);
  }
  quad(a, b, c, d, colour) {
    this.tri(a, b, c, colour);
    this.tri(a, c, d, colour);
  }
  mesh(material) {
    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.Float32BufferAttribute(this.pos, 3));
    geo.setAttribute('color', new THREE.Float32BufferAttribute(this.col, 3));
    geo.computeVertexNormals();
    const mesh = new THREE.Mesh(geo, material);
    mesh.castShadow = true;
    mesh.receiveShadow = true;
    return mesh;
  }
}

// Map metres (x east, y north) to three: X east, Z south, Y up.
const P = (x, y, h) => [x, h, -y];

const paintMat = new THREE.MeshStandardMaterial({
  vertexColors: true, roughness: 0.92, metalness: 0.0, side: THREE.DoubleSide,
});
const roadMat = new THREE.MeshStandardMaterial({
  vertexColors: true, roughness: 0.74, metalness: 0.02, side: THREE.DoubleSide,
});
const waterMat = new THREE.MeshStandardMaterial({
  vertexColors: true, roughness: 0.14, metalness: 0.4, side: THREE.DoubleSide,
});

function ribbon(paint, pts, width, colour, height) {
  const half = width / 2;
  const left = [], right = [];
  for (let i = 0; i < pts.length; i++) {
    const a = pts[Math.max(0, i - 1)];
    const b = pts[Math.min(pts.length - 1, i + 1)];
    let dx = b[0] - a[0], dy = b[1] - a[1];
    const l = Math.hypot(dx, dy) || 1e-6;
    dx /= l; dy /= l;
    const nx = -dy, ny = dx;
    left.push([pts[i][0] + nx * half, pts[i][1] + ny * half]);
    right.push([pts[i][0] - nx * half, pts[i][1] - ny * half]);
  }
  for (let i = 0; i < pts.length - 1; i++) {
    paint.quad(P(left[i][0], left[i][1], height), P(right[i][0], right[i][1], height),
               P(right[i + 1][0], right[i + 1][1], height), P(left[i + 1][0], left[i + 1][1], height),
               colour);
  }
}

function pointAt(pts, cum, d) {
  let i = 1;
  while (i < cum.length && cum[i] < d) i++;
  if (i >= pts.length) return pts[pts.length - 1];
  const span = cum[i] - cum[i - 1];
  const t = span > 1e-6 ? (d - cum[i - 1]) / span : 0;
  const a = pts[i - 1], b = pts[i];
  return [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t];
}

// Lane dashes along the centreline of the wide roads, every 6 m.
function centreDashes(paint, pts, colour, height) {
  const cum = [0];
  for (let i = 1; i < pts.length; i++) {
    cum.push(cum[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]));
  }
  const total = cum[cum.length - 1];
  if (total < 8) return;
  const STEP = 6, DASH = 2.8, HALF = 0.09;
  for (let d = 2.5; d + DASH < total; d += STEP) {
    const a = pointAt(pts, cum, d);
    const b = pointAt(pts, cum, d + DASH);
    let dx = b[0] - a[0], dy = b[1] - a[1];
    const l = Math.hypot(dx, dy) || 1e-6;
    dx /= l; dy /= l;
    const nx = -dy * HALF, ny = dx * HALF;
    paint.quad(P(a[0] + nx, a[1] + ny, height), P(a[0] - nx, a[1] - ny, height),
               P(b[0] - nx, b[1] - ny, height), P(b[0] + nx, b[1] + ny, height), colour);
  }
}

function grassTexture() {
  const size = 128;
  const c = document.createElement('canvas');
  c.width = c.height = size;
  const g = c.getContext('2d');
  g.fillStyle = '#7d8f57';
  g.fillRect(0, 0, size, size);
  for (let i = 0; i < 2600; i++) {
    const t = Math.random();
    g.fillStyle = t < 0.4 ? '#6f8149' : (t < 0.75 ? '#8a9b62' : '#939f6a');
    g.fillRect(Math.random() * size, Math.random() * size, 1.7, 1.7);
  }
  const tex = new THREE.CanvasTexture(c);
  tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = 4;
  return tex;
}

function dataBounds(data) {
  let minx = Infinity, maxx = -Infinity, miny = Infinity, maxy = -Infinity;
  const hit = pts => {
    for (const [x, y] of pts) {
      if (x < minx) minx = x;
      if (x > maxx) maxx = x;
      if (y < miny) miny = y;
      if (y > maxy) maxy = y;
    }
  };
  for (const r of data.roads) hit(r.pts);
  for (const w of data.water) hit(w);
  for (const b of data.buildings) hit(b);
  if (!isFinite(minx)) {
    const f = data.focus_rect || [-700, 3900, -3500, 1900];
    return { minx: f[0], maxx: f[1], miny: f[2], maxy: f[3] };
  }
  return { minx, maxx, miny, maxy };
}

function buildWorld(data) {
  const b = dataBounds(data);
  const pad = 260;
  const w = b.maxx - b.minx + pad * 2;
  const d = b.maxy - b.miny + pad * 2;
  const cx = (b.minx + b.maxx) / 2;
  const cy = (b.miny + b.maxy) / 2;

  const grass = grassTexture();
  grass.repeat.set(w / 9, d / 9);
  const ground = new THREE.Mesh(
    new THREE.PlaneGeometry(w, d),
    new THREE.MeshStandardMaterial({ map: grass, color: 0xffffff, roughness: 0.95 })
  );
  ground.rotation.x = -Math.PI / 2;
  ground.position.set(cx, -0.02, -cy);
  ground.receiveShadow = true;
  scene.add(ground);

  // Building collision in map metres.
  town.roads = data.roads;
  town.water = data.water;
  town.buildings = data.buildings;
  town.buildingBB = data.buildings.map(pts => {
    let minx = Infinity, maxx = -Infinity, miny = Infinity, maxy = -Infinity;
    for (const [x, y] of pts) {
      if (x < minx) minx = x;
      if (x > maxx) maxx = x;
      if (y < miny) miny = y;
      if (y > maxy) maxy = y;
    }
    return [minx, maxx, miny, maxy];
  });

  // Water first, just under the road surface so a causeway still reads as a road.
  const water = new Paint();
  const waterCol = new THREE.Color(MAT.water);
  const waterY = 0.008;
  for (const line of data.water) {
    const n = line.length;
    const closed = n > 2 && Math.hypot(line[0][0] - line[n - 1][0], line[0][1] - line[n - 1][1]) < 2;
    if (closed) {
      const pts = line.slice(0, n - 1);
      let mx = 0, my = 0;
      for (const [x, y] of pts) { mx += x; my += y; }
      mx /= pts.length; my /= pts.length;
      for (let i = 0; i < pts.length; i++) {
        const a = pts[i], c = pts[(i + 1) % pts.length];
        water.tri(P(mx, my, waterY), P(a[0], a[1], waterY), P(c[0], c[1], waterY), waterCol);
      }
    } else {
      ribbon(water, line, 12, waterCol, waterY);
    }
  }
  scene.add(water.mesh(waterMat));

  const roads = new Paint();
  const asphalt = new THREE.Color(MAT.asphalt);
  const asphaltWide = new THREE.Color(MAT.asphaltWide);
  const dashCol = new THREE.Color(MAT.dash);
  for (const r of data.roads) {
    const width = ROAD_W[r.highway] || 6;
    ribbon(roads, r.pts, width, width >= 9 ? asphaltWide : asphalt, 0.02);
    if (width >= 9) centreDashes(roads, r.pts, dashCol, 0.03);
  }
  scene.add(roads.mesh(roadMat));

  const city = new Paint();
  const roofCol = new THREE.Color(MAT.roof);
  const wallCols = WALLS.map(c => new THREE.Color(c));
  const plinthCols = WALLS.map(c => new THREE.Color(c).multiplyScalar(0.86));
  for (let i = 0; i < data.buildings.length; i++) {
    const pts = data.buildings[i];
    if (pts.length < 3) continue;
    let area = 0;
    for (let k = 0; k < pts.length; k++) {
      const a = pts[k], c = pts[(k + 1) % pts.length];
      area += a[0] * c[1] - c[0] * a[1];
    }
    area = Math.abs(area) / 2;
    const storeys = 1 + Math.min(4, Math.floor(area / 240));
    const height = 3.3 * storeys + ((i * 37) % 9) * 0.11;
    const wall = wallCols[i % wallCols.length];
    const plinth = plinthCols[i % plinthCols.length];
    const base = Math.min(0.5, height * 0.12);

    for (let k = 0; k < pts.length; k++) {
      const a = pts[k], c = pts[(k + 1) % pts.length];
      city.quad(P(a[0], a[1], 0), P(c[0], c[1], 0), P(c[0], c[1], base), P(a[0], a[1], base), plinth);
      city.quad(P(a[0], a[1], base), P(c[0], c[1], base),
                P(c[0], c[1], height), P(a[0], a[1], height), wall);
    }
    let mx = 0, my = 0;
    for (const [x, y] of pts) { mx += x; my += y; }
    mx /= pts.length; my /= pts.length;
    for (let k = 0; k < pts.length; k++) {
      const a = pts[k], c = pts[(k + 1) % pts.length];
      city.tri(P(mx, my, height), P(a[0], a[1], height), P(c[0], c[1], height), roofCol);
    }
  }
  scene.add(city.mesh(paintMat));

  return { cx, cy };
}

// ------------------------------------------------------------- collision ----

function pointInPoly(x, y, pts) {
  let inside = false;
  for (let i = 0, j = pts.length - 1; i < pts.length; j = i++) {
    const xi = pts[i][0], yi = pts[i][1];
    const xj = pts[j][0], yj = pts[j][1];
    if ((yi > y) !== (yj > y) && x < (xj - xi) * (y - yi) / (yj - yi) + xi) inside = !inside;
  }
  return inside;
}

// Push a circle of radius r out of every building it overlaps: [dx, dy, hit].
function pushOut(x, y, r) {
  let dx = 0, dy = 0, hit = false;
  for (let b = 0; b < town.buildings.length; b++) {
    const bb = town.buildingBB[b];
    const cx = x + dx, cy = y + dy;
    if (cx < bb[0] - r || cx > bb[1] + r || cy < bb[2] - r || cy > bb[3] + r) continue;
    const pts = town.buildings[b];
    const inside = pointInPoly(cx, cy, pts);
    let bx = 0, by = 0, bd = Infinity;
    for (let i = 0; i < pts.length; i++) {
      const a = pts[i], c = pts[(i + 1) % pts.length];
      const ex = c[0] - a[0], ey = c[1] - a[1];
      const l2 = ex * ex + ey * ey || 1e-9;
      const t = clamp(((cx - a[0]) * ex + (cy - a[1]) * ey) / l2, 0, 1);
      const qx = a[0] + ex * t, qy = a[1] + ey * t;
      const dist = Math.hypot(cx - qx, cy - qy);
      if (dist < bd) { bd = dist; bx = qx; by = qy; }
    }
    if (inside || bd < r) {
      hit = true;
      let nx = cx - bx, ny = cy - by;
      const nl = Math.hypot(nx, ny) || 1e-9;
      let push = r - bd;
      if (inside) { nx = -nx; ny = -ny; push = bd + r; }
      dx += nx / nl * push;
      dy += ny / nl * push;
    }
  }
  return [dx, dy, hit];
}

// --------------------------------------------------------------- playing ----

function setVeh(type) {
  player.type = type;
  player.v = Math.min(player.v, VEH[type].maxV);
  for (const key of Object.keys(rigs)) rigs[key].root.visible = key === type;
  camera.fov = VEH[type].fov;
  camera.updateProjectionMatrix();
  document.querySelectorAll('[data-v]').forEach(b => {
    b.classList.toggle('on', b.dataset.v === type);
  });
}

const KEYS = {
  ArrowLeft: 'left', a: 'left', A: 'left',
  ArrowRight: 'right', d: 'right', D: 'right',
  ArrowUp: 'gas', w: 'gas', W: 'gas',
  ArrowDown: 'brake', s: 'brake', S: 'brake', ' ': 'brake',
};

window.addEventListener('keydown', e => {
  if (KEYS[e.key]) { input[KEYS[e.key]] = true; e.preventDefault(); }
  if (e.key === '1') setVeh('skate');
  if (e.key === '2') setVeh('bike');
  if (e.key === '3') setVeh('car');
});
window.addEventListener('keyup', e => {
  if (KEYS[e.key]) input[KEYS[e.key]] = false;
});

document.querySelectorAll('[data-k]').forEach(b => {
  const on = e => { e.preventDefault(); input[b.dataset.k] = true; b.classList.add('on'); };
  const off = e => { e.preventDefault(); input[b.dataset.k] = false; b.classList.remove('on'); };
  b.addEventListener('pointerdown', on);
  b.addEventListener('pointerup', off);
  b.addEventListener('pointercancel', off);
  b.addEventListener('pointerleave', off);
});
document.querySelectorAll('[data-v]').forEach(b => {
  b.addEventListener('click', () => setVeh(b.dataset.v));
});

// Drag to look round the player, wheel to zoom.
const camLook = { yaw: 0, pitch: 0.18, zoom: 1 };
let dragAt = null;
canvas.addEventListener('pointerdown', e => {
  dragAt = { x: e.clientX, y: e.clientY };
  canvas.setPointerCapture(e.pointerId);
  if (hint) hint.style.opacity = '0';
});
canvas.addEventListener('pointermove', e => {
  if (!dragAt) return;
  camLook.yaw -= (e.clientX - dragAt.x) * 0.005;
  camLook.pitch = clamp(camLook.pitch + (e.clientY - dragAt.y) * 0.0032, -0.12, 0.85);
  dragAt = { x: e.clientX, y: e.clientY };
});
canvas.addEventListener('pointerup', () => { dragAt = null; });
canvas.addEventListener('pointercancel', () => { dragAt = null; });
canvas.addEventListener('wheel', e => {
  e.preventDefault();
  camLook.zoom = clamp(camLook.zoom * (1 + e.deltaY * 0.0012), 0.65, 1.9);
}, { passive: false });

function update(dt) {
  const V = VEH[player.type];
  if (input.gas) player.v += V.accel * dt;
  if (input.brake) player.v -= V.brake * dt;
  player.v -= V.drag * player.v * dt;
  player.v = clamp(player.v, 0, V.maxV);

  const steer = (input.right ? 1 : 0) - (input.left ? 1 : 0);
  player.h += steer * V.turn * Math.min(1, player.v / 3.2) * dt;

  const fx = Math.sin(player.h), fy = Math.cos(player.h);
  player.x += fx * player.v * dt;
  player.y += fy * player.v * dt;

  // Collide with the body's front, middle and rear so long vehicles don't clip corners.
  const r = Math.max(0.3, V.w / 2);
  const offs = V.len > 2 * r ? [-V.len / 2 + r, 0, V.len / 2 - r] : [0];
  let hitAny = false;
  for (const o of offs) {
    const push = pushOut(player.x + fx * o, player.y + fy * o, r);
    if (push[2]) {
      player.x += push[0];
      player.y += push[1];
      hitAny = true;
    }
  }
  if (hitAny) player.v *= 0.5;

  const rig = rigs[player.type];
  rig.root.position.set(player.x, 0, -player.y);
  rig.root.rotation.y = Math.PI / 2 - player.h;
  const lean = steer * Math.min(1, player.v / 4) * (player.type === 'car' ? 0.05 : 0.2);
  rig.lean.rotation.x = lerp(rig.lean.rotation.x, lean, 1 - Math.exp(-dt * 6));
  for (const w of rig.wheels) w.group.rotation.z -= (player.v / w.radius) * dt;

  const mph = Math.round(player.v * 2.237);
  hudVeh.textContent = V.name;
  hudSpeed.textContent = mph + ' mph';
}

const camPos = new THREE.Vector3();
const camTarget = new THREE.Vector3();
let camReady = false;

function updateCamera(dt) {
  const V = VEH[player.type];
  const dist = V.cam * camLook.zoom;
  const h = player.h + camLook.yaw;
  const fx = Math.sin(h), fz = -Math.cos(h);
  const px = player.x, pz = -player.y;

  const back = dist * (1 - camLook.pitch * 0.35);
  const up = 1.0 + dist * (0.30 + camLook.pitch * 0.72);
  const wantPos = [px - fx * back, Math.max(0.65, up), pz - fz * back];
  const fhx = Math.sin(player.h), fhz = -Math.cos(player.h);
  const wantLook = [px + fhx * dist * 0.35, 1.15, pz + fhz * dist * 0.35];

  if (!camReady) {
    camPos.set(wantPos[0], wantPos[1], wantPos[2]);
    camTarget.set(wantLook[0], wantLook[1], wantLook[2]);
    camReady = true;
  } else {
    const k = 1 - Math.exp(-dt * 7.5);
    camPos.set(lerp(camPos.x, wantPos[0], k), lerp(camPos.y, wantPos[1], k), lerp(camPos.z, wantPos[2], k));
    const k2 = 1 - Math.exp(-dt * 11);
    camTarget.set(lerp(camTarget.x, wantLook[0], k2), lerp(camTarget.y, wantLook[1], k2),
                  lerp(camTarget.z, wantLook[2], k2));
  }
  camera.position.copy(camPos);
  camera.lookAt(camTarget);

  // Recentre the look when rolling.
  if (player.v > 1) camLook.yaw *= Math.exp(-dt * 0.9);

  sky.position.copy(camera.position);
  sun.position.set(player.x + SUN_OFFSET.x, SUN_OFFSET.y, -player.y + SUN_OFFSET.z);
  sun.target.position.set(player.x, 0, -player.y);
  sun.target.updateMatrixWorld();
}

// Start on the widest road nearest the OSM origin, facing along it.
function placePlayer() {
  let best = null;
  let bd = Infinity;
  for (const r of town.roads) {
    const width = ROAD_W[r.highway] || 6;
    if (width < 9 || r.pts.length < 3) continue;
    for (let i = 1; i < r.pts.length - 1; i++) {
      const d = Math.hypot(r.pts[i][0], r.pts[i][1]);
      if (d < bd) { bd = d; best = { road: r, i }; }
    }
  }
  if (!best) {
    player.x = 0;
    player.y = 0;
    player.h = 0;
    return;
  }
  const a = best.road.pts[best.i - 1];
  const b = best.road.pts[best.i + 1];
  player.x = best.road.pts[best.i][0];
  player.y = best.road.pts[best.i][1];
  player.h = Math.atan2(b[0] - a[0], b[1] - a[1]);
}

let last = 0;
function frame(t) {
  const dt = Math.min(0.05, (t - (last || t)) / 1000);
  last = t;
  try {
    update(dt);
    updateCamera(dt);
    renderer.render(scene, camera);
  } catch (err) {
    hudVeh.textContent = 'Game error: ' + err.message;
    throw err;
  }
  requestAnimationFrame(frame);
}

hudVeh.textContent = 'Building the town…';
hudSpeed.textContent = '';

fetch('town.json')
  .then(r => { if (!r.ok) throw new Error('HTTP ' + r.status); return r.json(); })
  .then(data => {
    buildWorld(data);
    placePlayer();
    setVeh('skate');
    requestAnimationFrame(frame);
    if (hint) setTimeout(() => { hint.style.opacity = '0'; }, 9000);
  })
  .catch(err => {
    hudVeh.textContent = 'Could not load the town map: ' + err.message;
  });
