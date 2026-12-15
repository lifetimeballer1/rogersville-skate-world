// Rogersville Skate World: the game.
//
// A two-minute skate run through the real Rogersville, Alabama (town.json,
// exported from OpenStreetMap + Census + the elevation grid). Ollie, spin and
// grind the storefront ledges for points; bail and you lose the combo. Free
// skate drops the clock. Compare parks the camera at the numbered photo spots.
//
// The town is drawn from data/world/: buildings by their OSM kind, names and
// levels; businesses by their record (original game names, never brand art).
// The player kit is the Blender kit ported from src/rogersville_world: the same
// numbers, kept in the Blender local frame (+X forward, Y left, Z up) and mapped
// once on the way in.
//
// Camera: third person, behind and above the player, drag to look round.

import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { PHOTO_SPOTS, EYE_HEIGHT_M } from './photo_spots.js';
import { BUSINESSES } from './businesses.js';

const hudVeh = document.getElementById('hud-veh');
const hudSpeed = document.getElementById('hud-speed');
const hudScore = document.getElementById('hud-score');
const hudTime = document.getElementById('hud-time');
const hudCombo = document.getElementById('hud-combo');
const toastEl = document.getElementById('toast');
const pauseBtn = document.getElementById('pause-btn');
const titleScreen = document.getElementById('title');
const pauseScreen = document.getElementById('pause');
const overScreen = document.getElementById('over');
const overTitle = document.getElementById('over-title');
const overLine = document.getElementById('over-line');
const overScore = document.getElementById('over-score');
const overBest = document.getElementById('over-best');
const overSpots = document.getElementById('over-spots');
const titleBest = document.getElementById('title-best');
const spotHint = document.getElementById('spot-hint');
const spotArrow = document.getElementById('spot-arrow');
const spotDist = document.getElementById('spot-dist');
const hint = document.getElementById('hint');
const canvas = document.getElementById('c');

// ------------------------------------------------------------ game state ----
// loading -> title -> play <-> paused -> over. A run is two minutes; free skate
// has no clock. Points come from air tricks and grinds; a bail drops the combo.
const RUN_SECONDS = 120;
const RUN_TARGET = 2500;
const state = {
  mode: 'loading', timed: true, time: RUN_SECONDS, score: 0, combo: 0,
  comboTimer: 0, spots: new Set(), best: 0, messageTimer: 0, frames: 0,
};
let ollieWas = false;

function loadBest() {
  try {
    const n = parseInt(localStorage.getItem('rsw.best') || '0', 10);
    return Number.isFinite(n) && n > 0 ? n : 0;
  } catch (e) {
    return 0;
  }
}

function saveBest() {
  try {
    localStorage.setItem('rsw.best', String(Math.round(state.best)));
  } catch (e) {
    // private mode: the best score simply does not persist
  }
}

function rememberBest() {
  const score = Math.round(state.score);
  if (score > state.best) {
    state.best = score;
    saveBest();
  }
}

const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
const lerp = (a, b, t) => a + (b - a) * t;

// Terrain height: the same bilinear DEM sampler the Blender world grades with
// (terrain_math.ElevationSampler reads these keys), carried in town.json by the exporter.
let groundHeight = () => 0;
let drapeOrigin = null;

function sampleElevation(grid, x, y) {
  const step = grid.step_m;
  let fx = (x - grid.grid_min_m) / step;
  let fy = (y - grid.grid_min_m) / step;
  fx = Math.max(0, Math.min(grid.cols - 1.000001, fx));
  fy = Math.max(0, Math.min(grid.rows - 1.000001, fy));
  const ix = Math.floor(fx);
  const iy = Math.floor(fy);
  const tx = fx - ix;
  const ty = fy - iy;
  const row0 = grid.heights_m[iy];
  const row1 = grid.heights_m[iy + 1];
  const h00 = row0[ix], h10 = row0[ix + 1];
  const h01 = row1[ix], h11 = row1[ix + 1];
  return (h00 * (1 - tx) + h10 * tx) * (1 - ty) + (h01 * (1 - tx) + h11 * tx) * ty;
}

// ---------------------------------------------------------------- vehicles --

// maxV m/s, accel/brake m/s^2, turn rad/s, cam chase distance in metres, fov degrees.
const VEH = {
  skate:  { name: 'Skateboard', maxV: 8,  accel: 3.2, brake: 7.0,  drag: 0.55, turn: 2.7,
            len: 0.88, w: 0.26, cam: 4.2, fov: 68 },
  bike:   { name: 'Bicycle',    maxV: 11, accel: 2.6, brake: 8.0,  drag: 0.35, turn: 1.9,
            len: 1.72, w: 0.70, cam: 5.1, fov: 64 },
  car:    { name: 'Sedan',      maxV: 22, accel: 5.2, brake: 13.0, drag: 0.16, turn: 1.5,
            len: 4.90, w: 1.85, cam: 9.2, fov: 58 },
  pickup: { name: 'Pickup',     maxV: 21, accel: 4.8, brake: 12.0, drag: 0.17, turn: 1.38,
            len: 5.90, w: 2.02, cam: 10.4, fov: 58 },
  suv:    { name: 'SUV',        maxV: 20, accel: 4.6, brake: 12.0, drag: 0.18, turn: 1.42,
            len: 5.20, w: 2.05, cam: 9.8, fov: 58 },
};

// Road width in metres by OSM highway class, as in the Blender road cross-sections.
const ROAD_W = {
  motorway: 14, trunk: 12, primary: 11, secondary: 9, tertiary: 7.5, residential: 6.5,
  living_street: 5, service: 4, unclassified: 6, track: 3.5, path: 2.5, footway: 2,
};

// Sun-bleached palette, taken from the trim atlas the Blender build paints with
// (src/rogersville_world/trim_atlas.py): pale asphalt, brick, siding, shingle.
const MAT = {
  body: '#8d979e', glass: '#283a48', tire: '#161a1c', dark: '#23272a', chrome: '#c7ccd1',
  deck: '#c2452a', grip: '#26262a', hub: '#7d858b', truck: '#8d9499',
  frame: '#1f6f73', seat: '#3a2f28',
  hoodie: '#2f5d8a', hoodieDark: '#22456a', jeans: '#3b4a5a', jeansDark: '#2c3947',
  skin: '#c99a72', skinDark: '#a87a55', shoe: '#e8e4da', shoeDark: '#c9c2b6',
  cap: '#c4473a', capDark: '#9c342a', hair: '#2a211c', eye: '#20232a',
  asphalt: '#707276', asphaltWide: '#6a6c70', dash: '#c9aa56', dashFaded: '#b6a368',
  sidewalk: '#b6b4ae', kerb: '#a09e98',
  water: '#3f6d84', roof: '#444244', roofMetal: '#707c84',
};
// Brick red, brick tan, white siding, grey siding, concrete wall, wood deck.
const WALLS = ['#984436', '#c2a884', '#e4e2dc', '#949ca4', '#a8a6a0', '#8e6642'];
const WINDOW_GLASS = '#40607c';
const WINDOW_FRAME = '#f2f2f0';

// ------------------------------------------------------ renderer and scene --

const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance' });
renderer.setPixelRatio(Math.min(2, window.devicePixelRatio || 1));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 0.95;

const scene = new THREE.Scene();
scene.fog = new THREE.Fog(0xcfd6d2, 260, 1500);

const camera = new THREE.PerspectiveCamera(VEH.skate.fov, 1, 0.1, 6000);

function skyTexture() {
  const c = document.createElement('canvas');
  c.width = 4; c.height = 256;
  const g = c.getContext('2d');
  const grad = g.createLinearGradient(0, 0, 0, 256);
  grad.addColorStop(0.00, '#5b86ac');
  grad.addColorStop(0.42, '#a7c2d5');
  grad.addColorStop(0.60, '#dde5e3');
  grad.addColorStop(0.74, '#e2e4d2');
  grad.addColorStop(1.00, '#c3c8ac');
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

scene.add(new THREE.HemisphereLight(0xd6e6f4, 0x6b7050, 0.5));

const sun = new THREE.DirectionalLight(0xfff2dc, 3.1);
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
// A high sun from the south-west, the way the world build lights it.
const SUN_OFFSET = new THREE.Vector3(-70, 118, 55);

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
  const headLow = [0.40, 0.0, 0.90];
  const headTop = [0.38, 0.0, 1.04];
  // Riser bars 0.34 m forward and 1.24 m up, near the rider's chest: at 0.42
  // forward and 1.12 up the grips were 0.54 m out from the shoulders, past the
  // 0.55 m arm, so a hand could not reach the bar at all (player_transport.py
  // builds the same bar).
  const bar = [0.34, 0.0, 1.24];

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

  tube(kit, MAT.chrome, headTop, bar, 0.018);
  tube(kit, MAT.chrome, [bar[0], -0.30, bar[2]], [bar[0], 0.30, bar[2]], 0.014);
  for (const sy of [-1, 1]) {
    tube(kit, MAT.dark, [bar[0], sy * 0.22, bar[2]], [bar[0], sy * 0.31, bar[2]], 0.022);
  }
  box(kit, MAT.seat, seatTop[0], 0.0, seatTop[2], 0.26, 0.11, 0.05);

  tube(kit, MAT.chrome, [bb[0], -0.10, bb[2]], [bb[0], 0.10, bb[2]], 0.014);
  tube(kit, MAT.dark, [bb[0], 0.10, bb[2]], [0.15, 0.12, bb[2]], 0.012);
  tube(kit, MAT.dark, [bb[0], -0.10, bb[2]], [-0.19, -0.12, bb[2]], 0.012);
  box(kit, MAT.dark, 0.15, 0.12, 0.29, 0.10, 0.12, 0.02);
  box(kit, MAT.dark, -0.19, -0.12, 0.29, 0.10, 0.12, 0.02);
}

// ------------------------------------------------------- the character -----
// A jointed rider, not a statue: hips, torso, head; two arms (shoulder, elbow,
// hand); two legs (hip, knee, shoe). Every joint is a Group at its pivot and its
// limb is built down the group's -Y, so aiming a joint is one quaternion
// (down -> direction). Animation only aims joints, and every state (stance,
// push, crouch, ollie, grind, bail, pedalling) is a set of target directions
// blended with damping: no state ever snaps into the next.

const DOWN3 = new THREE.Vector3(0, -1, 0);

// Bone lengths in metres, read off the geometry buildRider makes: hip to knee,
// knee to ankle, shoulder to elbow, elbow to hand, and the ankle down to the
// sole. The solver below needs them as numbers, so they are named once here
// rather than repeated as magic offsets.
const BONE = { thigh: 0.44, shin: 0.41, upper: 0.30, fore: 0.25, sole: 0.076 };
// The deck's grip surface in the board's own frame: skateboardKit lays the
// 2 mm grip sheet at z 0.105, so its top face is 0.106. The feet stand on this.
const DECK_TOP = 0.106;
// Hip height over the deck standing on the board, and over the road on a saddle.
// A leg is BONE.thigh + BONE.shin = 0.85 long and the sole hangs another 0.076
// under the ankle, so a hip much above 0.93 cannot reach the road with a foot.
// 0.955 leaves both feet a shade bent on the deck. Pushing drops the hips to
// HIP_PUSH, which is the crouch a skater actually makes to reach the ground:
// at 0.955 the pushing foot was 60 mm past the end of the leg and locked
// straight, so it skimmed the road instead of planting on it.
const HIP_SKATE = 0.955;
const HIP_PUSH = 0.78;
// On a bike the rider SITS: bicycleKit's saddle spans z 0.895 to 0.945, so the
// pelvis (a 0.19 box centred 0.03 above the hips, its underside 0.065 below
// them) rests on that top with the hips at 0.945 + 0.065 = 1.01.
const HIP_BIKE = 1.01;
// A regular-footed stance: the body turns toward the leading side and both feet
// lie across the deck, so the rider stands sideways instead of square to it.
const STANCE_YAW = 0.72;

// Scratch vectors for the solver, reused every frame so a pose costs no garbage.
const _d = new THREE.Vector3();
const _perp = new THREE.Vector3();
const _mid = new THREE.Vector3();
const _boneA = new THREE.Vector3();
const _boneB = new THREE.Vector3();

function quatDown(dir) {
  return new THREE.Quaternion().setFromUnitVectors(DOWN3, dir.clone().normalize());
}

// Aim the parent limb along parentDir (in body space), then the child along
// childDir (also body space), so a bent knee or elbow is two directions.
function aimChain(parent, child, parentDir, childDir) {
  parent.quaternion.copy(quatDown(parentDir));
  child.quaternion.copy(parent.quaternion).invert().multiply(quatDown(childDir));
}

// Put a two-bone limb's end exactly on a target point instead of guessing a
// direction. Everything is in the body's own frame: the joint's parent, the
// target, and the pole (the direction the knee or elbow must bend toward).
//
// The joint chain is parent -> hinge (knee/elbow) -> end (ankle/hand), each
// built down its own -Y, so aiming the parent bone at the point that solves the
// triangle puts the end on the target to within a millimetre. This is what puts
// a foot on the deck or the ground and a hand on the bar, instead of a limb
// aimed near it.
//
// Returns false when the target is out of reach; the limb is then stretched
// straight at it, which reads as a locked arm and never as a random pose.
function solveTwoBone(parent, hinge, target, pole, lenA, lenB) {
  _d.subVectors(target, parent.position);
  let dist = _d.length();
  if (dist < 1e-6) return false;
  _d.divideScalar(dist);
  // Clamp just inside full extension so the triangle never degenerates.
  const reach = (lenA + lenB) * 0.999;
  const clamped = Math.min(dist, reach);
  const a = (lenA * lenA - lenB * lenB + clamped * clamped) / (2 * clamped);
  const h = Math.sqrt(Math.max(0, lenA * lenA - a * a));

  // The bend plane: the pole projected off the bone axis, so the knee leads the
  // way the pole says even when the pole is nearly parallel to the bone.
  _perp.copy(pole).addScaledVector(_d, -pole.dot(_d));
  if (_perp.lengthSq() < 1e-8) {
    _perp.set(0, 0, 1).addScaledVector(_d, -_d.z);
    if (_perp.lengthSq() < 1e-8) _perp.set(1, 0, 0);
  }
  _perp.normalize();

  _mid.copy(_d).multiplyScalar(a).addScaledVector(_perp, h).add(parent.position);
  _boneA.subVectors(_mid, parent.position);
  _boneB.subVectors(target, _mid);
  aimChain(parent, hinge, _boneA, _boneB);
  return dist <= reach;
}

// Pull a body-space target in to the farthest point a limb can actually reach,
// leaving a hair of bend so the joint never locks. The poses below are all
// inside reach at rest; this is the guard for the moments when several state
// weights peak together (a bail at the top of a grind, say) and the sum of
// their offsets would otherwise straighten the arm.
function clampReach(from, target, reach) {
  _d.subVectors(target, from);
  const dist = _d.length();
  const limit = reach * 0.985;
  if (dist > limit) target.copy(from).addScaledVector(_d.divideScalar(dist), limit);
  return target;
}

function buildRider(pose) {
  const isBike = pose === 'bike';
  const group = new THREE.Group();
  const body = new THREE.Group();
  // Hips sit one straight-leg reach above the surface the feet stand on, less a
  // crouch: the deck's grip top for a board, the saddle for a bike. The old 0.99
  // put the soles 43 mm inside the deck, so the feet never touched it.
  body.position.set(...to3(isBike ? -0.14 : 0.0, 0, isBike ? HIP_BIKE : HIP_SKATE));
  // Yaw first, then lean and pitch in the yawed frame, so turning the shoulders
  // into a stance does not tilt the rider off the board.
  body.rotation.order = 'YXZ';
  group.add(body);

  const joint = (parent, x, y, z) => {
    const g = new THREE.Group();
    g.position.set(...to3(x, y, z));
    parent.add(g);
    return g;
  };

  // Pelvis: jeans, belt, seams, back pockets, hoodie hem.
  const pelvis = new Kit();
  box(pelvis, MAT.jeans, 0.0, 0.0, 0.03, 0.24, 0.31, 0.19);
  box(pelvis, MAT.jeansDark, 0.0, 0.0, -0.07, 0.235, 0.29, 0.02);
  box(pelvis, MAT.dark, 0.0, 0.0, 0.125, 0.25, 0.32, 0.025);
  for (const sy of [-1, 1]) {
    box(pelvis, MAT.jeansDark, -0.03, sy * 0.15, -0.01, 0.12, 0.016, 0.09);
    box(pelvis, MAT.hoodie, 0.0, sy * 0.15, 0.135, 0.20, 0.022, 0.055);
  }
  body.add(pelvis.build(0.9));

  // The chest turns into the stance on a board (a skater stands sideways) and
  // stays square on a bike. Everything above the waist hangs off it, so the
  // shoulders, arms and head all turn together.
  const chest = new THREE.Group();
  chest.rotation.z = isBike ? 0 : STANCE_YAW * -1;
  body.add(chest);

  // Torso: hoodie body, hood and inner shadow, kangaroo pocket, seams,
  // drawstrings and shoulders.
  const torso = new Kit();
  tube(torso, MAT.hoodie, [0, 0, 0.12], [0.02, 0, 0.30], 0.175);
  tube(torso, MAT.hoodie, [0.02, 0, 0.30], [0.03, 0, 0.41], 0.162);
  tube(torso, MAT.hoodie, [0.02, 0, 0.41], [0.02, 0, 0.47], 0.135);
  tube(torso, MAT.hoodie, [0.02, -0.20, 0.41], [0.02, 0.20, 0.41], 0.078);
  for (const sy of [-1, 1]) {
    tube(torso, MAT.hoodieDark, [0.05, sy * 0.12, 0.29], [0.05, sy * 0.12, 0.15], 0.011);
    box(torso, MAT.hoodieDark, 0.02, sy * 0.215, 0.37, 0.02, 0.03, 0.11);
    tube(torso, MAT.shoe, [0.10, sy * 0.06, 0.44], [0.17, sy * 0.045, 0.25], 0.008);
  }
  box(torso, MAT.hoodie, 0.15, 0, 0.20, 0.075, 0.25, 0.13);       // pocket
  box(torso, MAT.hoodieDark, 0.172, 0, 0.14, 0.02, 0.26, 0.03);    // pocket lip
  ball(torso, MAT.hoodie, [0.09, 0, 0.49], 0.13, 8, 5);            // hood
  ball(torso, MAT.dark, [0.06, 0, 0.475], 0.095, 8, 5);            // hood inside
  chest.add(torso.build(0.92));

  // Neck, head and face: skull, jaw, nose, ears, eyes, brow, hair, cap, brim,
  // cap button and strap.
  const headJoint = joint(chest, 0.03, 0, 0.47);
  const head = new Kit();
  tube(head, MAT.skin, [0, 0, 0], [0.008, 0, 0.09], 0.052);
  ball(head, MAT.skin, [0.06, 0, 0.18], 0.104, 10, 6);             // skull
  box(head, MAT.skin, 0.085, 0, 0.105, 0.10, 0.135, 0.07);          // jaw
  box(head, MAT.skinDark, 0.158, 0, 0.175, 0.035, 0.032, 0.038);     // nose
  for (const sy of [-1, 1]) {
    ball(head, MAT.skin, [0.035, sy * 0.098, 0.18], 0.03, 6, 4);     // ears
    box(head, MAT.eye, 0.122, sy * 0.042, 0.202, 0.014, 0.036, 0.022);
    box(head, MAT.hair, 0.118, sy * 0.052, 0.232, 0.02, 0.05, 0.016); // brow
  }
  box(head, MAT.hair, 0.0, 0, 0.205, 0.09, 0.19, 0.10);              // hair at the back
  box(head, MAT.skinDark, 0.148, 0, 0.128, 0.022, 0.062, 0.009);      // mouth
  box(head, MAT.skinDark, 0.13, 0, 0.098, 0.05, 0.10, 0.02);           // chin shade
  for (const sy of [-1, 1]) {
    box(head, MAT.skin, 0.115, sy * 0.068, 0.162, 0.035, 0.04, 0.03);  // cheekbone
  }
  ball(head, MAT.cap, [0.045, 0, 0.252], 0.118, 10, 6);               // cap dome
  box(head, MAT.capDark, 0.045, 0, 0.247, 0.21, 0.20, 0.02);          // cap band
  box(head, MAT.cap, 0.168, 0, 0.238, 0.13, 0.20, 0.014);             // brim
  ball(head, MAT.capDark, [0.045, 0, 0.36], 0.016, 6, 4);             // cap button
  box(head, MAT.capDark, -0.05, 0, 0.26, 0.03, 0.16, 0.02);           // strap
  headJoint.add(head.build(0.9));

  // Arms: hoodie sleeve, rolled cuff at the elbow, bare forearm, wrist and a
  // hand with a palm, thumb and four fingers. Bone lengths are BONE.upper and
  // BONE.fore, so the solver can put the hand on a bar or a pocket.
  const arms = {};
  for (const side of [1, -1]) {
    const shoulder = joint(chest, 0.02, side * 0.20, 0.42);
    const upper = new Kit();
    tube(upper, MAT.hoodie, [0, 0, 0], [0, 0, -0.29], 0.06);
    tube(upper, MAT.hoodieDark, [0, 0, -0.245], [0, 0, -0.30], 0.063);
    shoulder.add(upper.build(0.9));

    const elbow = joint(shoulder, 0, 0, -BONE.upper);
    const fore = new Kit();
    ball(fore, MAT.hoodie, [0, 0, 0.005], 0.058, 6, 4);
    tube(fore, MAT.skin, [0, 0, 0], [0, 0, -0.24], 0.047);
    elbow.add(fore.build(0.9));

    const hand = joint(elbow, 0, 0, -BONE.fore);
    const palm = new Kit();
    box(palm, MAT.skin, 0.005, 0, -0.035, 0.055, 0.085, 0.09);
    box(palm, MAT.dark, 0.006, 0, -0.07, 0.05, 0.075, 0.014);         // glove back
    box(palm, MAT.skinDark, 0.0, -side * 0.045, -0.01, 0.03, 0.03, 0.06); // thumb
    for (let f = 0; f < 4; f++) {
      box(palm, MAT.skin, 0.005, -side * (0.03 - f * 0.022), -0.09,
          0.045, 0.018, 0.06);                                       // fingers
    }
    hand.add(palm.build(0.9));
    arms[side] = { shoulder, elbow, hand };
  }

  // Legs: jeans thigh with a seam, knee, shin with a cuff, sock and a sneaker
  // (sole, upper, toe cap, tongue, laces, heel). BONE.thigh and BONE.shin are
  // these two joint offsets, and the sole sits BONE.sole under the ankle, so a
  // solved foot lands its sole exactly on the deck, a pedal or the road.
  const legs = {};
  for (const side of [1, -1]) {
    const hip = joint(body, 0.0, side * 0.10, 0.0);
    const thigh = new Kit();
    tube(thigh, MAT.jeans, [0, 0, 0], [0, 0, -0.43], 0.085);
    tube(thigh, MAT.jeansDark, [0.075, 0, -0.06], [0.075, 0, -0.34], 0.011);
    hip.add(thigh.build(0.9));

    const knee = joint(hip, 0, 0, -BONE.thigh);
    const shin = new Kit();
    ball(shin, MAT.jeans, [0, 0, 0], 0.082, 8, 5);
    tube(shin, MAT.jeans, [0, 0, 0], [0, 0, -0.40], 0.067);
    tube(shin, MAT.jeansDark, [0, 0, -0.335], [0, 0, -0.41], 0.069);
    knee.add(shin.build(0.9));

    const ankle = joint(knee, 0, 0, -BONE.shin);
    const shoe = new Kit();
    tube(shoe, MAT.shoeDark, [0, 0, 0.0], [0, 0, -0.03], 0.052);        // sock
    box(shoe, MAT.shoe, 0.06, 0, -0.02, 0.26, 0.11, 0.075);             // upper
    box(shoe, MAT.shoeDark, 0.06, 0, -0.062, 0.27, 0.115, 0.028);        // sole
    box(shoe, MAT.shoe, 0.185, 0, -0.005, 0.065, 0.10, 0.06);            // toe cap
    box(shoe, MAT.shoeDark, 0.05, 0, 0.03, 0.13, 0.075, 0.02);            // tongue
    for (const k of [-1, 0, 1]) {
      box(shoe, MAT.shoeDark, 0.095 + k * 0.035, 0, 0.036, 0.012, 0.07, 0.012); // laces
    }
    box(shoe, MAT.shoeDark, -0.055, 0, -0.01, 0.03, 0.10, 0.055);        // heel
    ankle.add(shoe.build(0.9));
    legs[side] = { hip, knee, ankle };
  }

  return { group, body, chest, head: headJoint, arms, legs };
}

// Pose the rider from the animation state. Nothing here aims a limb "roughly":
// both feet are solved onto the surface they stand on (the deck's grip, a
// pedal, or the road under a pushing foot) and both hands onto the bars on a
// bike or out for balance on a board. Because the targets move and the hip
// height is recomputed every frame, the knees and elbows bend by themselves and
// a crouch lowers the hips over planted feet instead of sinking the soles into
// the board.
//
// Every value is given in the Blender frame the kit is built in (+X forward, Y
// left, Z up) and converted once by to3, exactly as the geometry above is.
const _chestInv = new THREE.Quaternion();
const _tgt = new THREE.Vector3();
const _pole = new THREE.Vector3();
const _poleC = new THREE.Vector3();

function animateRider(rider, pose, a) {
  if (!rider) return;
  const bike = pose === 'bike';
  const body = rider.body;
  const chest = rider.chest;

  // Hips. A push drops them a little so the trailing leg can reach the road; a
  // crouch, a tuck, a landing and a bail drop them more. The feet are re-planted
  // from the new height below, so the knees take the bend.
  let bodyY = bike ? HIP_BIKE : lerp(HIP_SKATE, HIP_PUSH, a.push);
  if (!bike) {
    bodyY -= 0.09 * a.crouch + 0.05 * a.air + 0.075 * a.land + 0.22 * a.bail;
  }
  body.position.y = bodyY;

  // The body. The rider stands ON the deck, and the deck is the parent of the
  // rider, so every tilt of the deck already tilts the rider with it. The body
  // therefore adds only what a body adds to a board rather than a second copy
  // of the board's own roll: the sway of a push and the tumble of a bail.
  // Positive X drops the right side, positive Z lifts the nose.
  body.rotation.x = -0.10 * Math.sin(a.phase * Math.PI * 2) * a.push;
  body.rotation.z = (bike ? 0 : 0.05 * a.crouch + 0.07 * a.air) + 0.55 * a.bail;

  // Shoulders: turned into a skater's stance on a board, leaning forward onto
  // the bars on a bike. Yaw first, then pitch, so the lean stays in the rider's
  // own frame. A cruiser rider sits fairly upright: the bar at 0.34 forward and
  // 1.24 up is only 0.40 from the shoulder, well inside the 0.55 m arm.
  chest.rotation.order = 'YXZ';
  chest.rotation.y = bike ? 0 : -STANCE_YAW;
  chest.rotation.z = bike ? (-0.18 - 0.04 * a.steer)
    : (0.10 * a.crouch + 0.16 * a.air - 0.10 * a.land);

  // The head stays over the shoulders and looks where the rider is going. On a
  // board the chest is already turned STANCE_YAW, so the head turns back by
  // most of it to face along the deck (a skater looks where they travel, not at
  // their own shoulder) while still reading as a turned stance.
  rider.head.rotation.z = (bike ? 0.30 : -0.14 * a.crouch) - 0.18 * a.bail;
  rider.head.rotation.y = -a.steer * 0.22 + (bike ? 0.10 : STANCE_YAW * 0.72);

  // Hip-relative heights of the two surfaces a foot can stand on. The solver
  // lands the ANKLE on its target and the sole hangs BONE.sole below it, so a
  // sole resting on a surface puts the ankle that much higher.
  const deckZ = DECK_TOP - bodyY + BONE.sole;
  const roadZ = -bodyY + BONE.sole;
  _chestInv.copy(chest.quaternion).invert();

  for (const side of [1, -1]) {
    const arm = rider.arms[side];
    const leg = rider.legs[side];

    // ------------------------------------------------------------- legs ----
    if (bike) {
      // Feet ride the pedals. The cranks turn about the bottom bracket, which
      // bicycleKit puts at (x -0.02, z 0.30); the body hangs at x -0.14, so in
      // body space the bracket is at x 0.12. Pedal radius 0.17, sides opposed.
      const th = a.crank + (side > 0 ? 0 : Math.PI);
      const px = 0.12 + 0.17 * Math.cos(th);
      const pz = (0.30 + 0.17 * Math.sin(th)) + BONE.sole - bodyY;
      _tgt.set(...to3(px, side * 0.12, pz));
      _pole.set(...to3(0.8, side * 0.15, 0));
      solveTwoBone(leg.hip, leg.knee, _tgt, _pole, BONE.thigh, BONE.shin);
    } else {
      // On the board the leading foot is planted forward of the trailing one,
      // both across the deck: that fore-and-aft split is the stance.
      let tx = side > 0 ? 0.22 : -0.20;
      let ty = side * 0.06;
      let tz = deckZ;
      if (side < 0 && a.push > 0.001) {
        // The trailing foot pushes: planted on the road beside the board and
        // sweeping back, then lifted clear and swung forward again. Without
        // this the foot slid along the deck while the arm pretended to push.
        const u = a.phase;
        let sx, sz;
        if (u < 0.55) {
          const k = u / 0.55;
          sx = 0.02 - 0.34 * k;
          sz = roadZ;
        } else {
          const k = (u - 0.55) / 0.45;
          sx = -0.32 + 0.34 * k;
          sz = roadZ + 0.18 * Math.sin(k * Math.PI);
        }
        tx = lerp(tx, sx, a.push);
        ty = lerp(ty, -0.26, a.push);
        tz = lerp(tz, sz, a.push);
      }
      // The loaded crouch widens the stance a little; a tuck draws the feet in.
      tx += (side > 0 ? 1 : -1) * (0.03 * a.crouch + 0.05 * a.air);
      tz += 0.06 * a.air;
      if (a.bail > 0.02) {
        tx += side * 0.30 * a.bail;
        ty += side * 0.18 * a.bail;
        tz += 0.22 * a.bail;
      }
      _tgt.set(...to3(tx, ty, tz));
      _pole.set(...to3(1, side * 0.45, 0));
      solveTwoBone(leg.hip, leg.knee, _tgt, _pole, BONE.thigh, BONE.shin);
    }

    // The shoe stays level with the body rather than with the swinging shin, so
    // a planted foot lies flat on the deck or the road and a foot on a pedal
    // sits flat on it.
    leg.ankle.quaternion
      .copy(leg.hip.quaternion)
      .multiply(leg.knee.quaternion)
      .invert();

    // ------------------------------------------------------------- arms ----
    if (bike) {
      // Hands close on the grips. bicycleKit puts the bar at (x 0.34, z 1.24)
      // in the rig frame and the body hangs at x -0.14, so in body space the
      // bar is 0.48 forward and 0.23 above the hips, with the grips 0.26 out to
      // each side. That is inside the 0.55 m arm at the upright lean above.
      _tgt.set(...to3(0.48, side * 0.26, 0.23));
      _pole.set(...to3(-0.5, side * 0.9, -0.5));
    } else {
      // Arms hang at the sides with the elbows bent, the way a skater actually
      // stands: a hand pushed as far forward as it is down reads as hands on
      // hips (akimbo), and both held out level reads as a scarecrow. From the
      // shoulder a drop of 0.40 and 0.10 out is 0.42 from the joint, which
      // leaves the 0.30 + 0.25 arm bent by about 90 degrees.
      const swing = a.push * Math.sin(a.phase * Math.PI * 2 + (side > 0 ? 0 : Math.PI));
      let hx = (side > 0 ? 0.10 : -0.04) + 0.16 * swing;
      let hy = side * (0.30 + 0.10 * a.air + 0.06 * a.grind);
      let hz = 0.02 + 0.08 * a.air + 0.05 * a.grind - 0.05 * a.crouch;
      if (a.bail > 0.02) {
        hx += 0.14 * a.bail;
        hy += side * 0.16 * a.bail;
        hz += 0.22 * a.bail;
      }
      _tgt.set(...to3(hx, hy, hz));
      // The elbow bends BACKWARD, not outward: a pole pointing out to the side
      // bows the elbows away from the body and the hands then converge on the
      // hips, which read as akimbo again. Down and slightly back is where an
      // arm hangs when it is not pushing.
      _pole.set(...to3(-1, side * 0.2, -0.35));
    }
    // The arms hang off the chest, so bring the body-space target into chest
    // space before solving: the yawed stance moves the shoulders with it.
    _tgt.applyQuaternion(_chestInv);
    _poleC.copy(_pole).applyQuaternion(_chestInv);
    clampReach(arm.shoulder.position, _tgt, BONE.upper + BONE.fore);
    solveTwoBone(arm.shoulder, arm.elbow, _tgt, _poleC, BONE.upper, BONE.fore);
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

// ---------------------------------------------------------- the car kits ----

// Crew-cab pickup, 5.9 x 2.02 x 1.90 m, from vehicles.build_pickup: open bed
// behind the cab, body-color bed walls and tailgate.
function pickupKit(kit) {
  const lower = [[2.97, 0.38], [2.90, 0.75], [2.35, 0.92], [1.55, 1.02],
                 [-0.60, 1.05], [-2.80, 1.02], [-2.97, 0.85], [-2.95, 0.30],
                 [-2.80, 0.24], [-2.32, 0.24], [-2.18, 0.52], [-1.85, 0.62],
                 [-1.52, 0.52], [-1.38, 0.24], [1.38, 0.24], [1.52, 0.52],
                 [1.85, 0.62], [2.18, 0.52], [2.32, 0.24], [2.80, 0.24]];
  const widths = [0.94, 1.0, 1.01, 1.0, 1.0, 1.0, 1.0, 0.94,
                  0.90, 0.90, 0.90, 0.90, 0.90, 0.90, 0.90, 0.90, 0.90, 0.90, 0.90, 0.90];
  extrude(kit, MAT.body, lower, widths);

  const cab = [[2.25, 1.02], [2.05, 1.55], [1.85, 1.85], [0.75, 1.82],
               [0.35, 1.55], [0.15, 1.02]];
  extrude(kit, MAT.glass, cab, [0.92, 0.84, 0.80, 0.80, 0.84, 0.92]);
  for (const px of [0.95, 1.70]) {
    for (const sy of [-1, 1]) box(kit, MAT.body, px, sy * 0.84, 1.38, 0.10, 0.07, 0.42);
  }
  box(kit, MAT.body, 1.30, 0.0, 1.83, 1.15, 1.58, 0.07);
  for (const sy of [-1, 1]) box(kit, MAT.body, 2.02, sy * 0.94, 1.48, 0.08, 0.12, 0.13);

  // Open bed: dark floor, body-color walls and tailgate.
  box(kit, MAT.dark, -1.42, 0.0, 1.03, 2.85, 1.62, 0.06);
  for (const sy of [-1, 1]) box(kit, MAT.body, -1.42, sy * 0.93, 1.20, 2.95, 0.09, 0.40);
  box(kit, MAT.body, -2.92, 0.0, 1.20, 0.09, 1.86, 0.40);

  const hl = 2.95, width = 2.02;
  box(kit, MAT.dark, hl - 0.02, 0.0, 0.34, 0.16, width * 0.92, 0.20);
  box(kit, MAT.dark, -hl + 0.02, 0.0, 0.34, 0.16, width * 0.92, 0.20);
  box(kit, MAT.dark, hl + 0.03, 0.0, 0.58, 0.06, width * 0.45, 0.20);
  for (const sy of [-1, 1]) {
    box(kit, MAT.chrome, hl + 0.02, sy * width * 0.30, 0.60, 0.06, width * 0.24, 0.15);
    box(kit, MAT.dark, -hl - 0.02, sy * width * 0.30, 0.62, 0.06, width * 0.24, 0.14);
  }
}

// Full-size SUV, 5.2 x 2.05 x 1.90 m, from vehicles.build_suv: long glasshouse.
function suvKit(kit) {
  const lower = [[2.60, 0.32], [2.58, 0.62], [2.30, 0.95], [1.60, 1.10],
                 [-2.45, 1.08], [-2.62, 0.95], [-2.60, 0.25], [-2.40, 0.20],
                 [-2.15, 0.20], [-2.02, 0.46], [-1.70, 0.56], [-1.38, 0.46],
                 [-1.25, 0.20], [1.25, 0.20], [1.38, 0.46], [1.70, 0.56],
                 [2.02, 0.46], [2.15, 0.20], [2.40, 0.20]];
  const widths = [0.95, 1.02, 1.0, 0.99, 0.99, 1.02, 0.95,
                  0.90, 0.90, 0.90, 0.90, 0.90, 0.90, 0.90, 0.90, 0.90, 0.90, 0.90, 0.90];
  extrude(kit, MAT.body, lower, widths);

  const glass = [[2.35, 1.10], [2.05, 1.45], [1.55, 1.82], [-1.95, 1.80],
                 [-2.30, 1.62], [-2.35, 1.08]];
  extrude(kit, MAT.glass, glass, [0.92, 0.84, 0.82, 0.82, 0.86, 0.92]);
  for (const px of [-1.20, 0.20, 1.50]) {
    for (const sy of [-1, 1]) box(kit, MAT.body, px, sy * 0.84, 1.42, 0.10, 0.07, 0.38);
  }
  box(kit, MAT.body, -0.20, 0.0, 1.81, 3.60, 1.62, 0.07);
  for (const sy of [-1, 1]) box(kit, MAT.body, 1.98, sy * 0.94, 1.45, 0.08, 0.12, 0.13);

  const hl = 2.60, width = 2.05;
  box(kit, MAT.dark, hl - 0.02, 0.0, 0.34, 0.16, width * 0.92, 0.20);
  box(kit, MAT.dark, -hl + 0.02, 0.0, 0.34, 0.16, width * 0.92, 0.20);
  box(kit, MAT.dark, hl + 0.03, 0.0, 0.58, 0.06, width * 0.45, 0.20);
  for (const sy of [-1, 1]) {
    box(kit, MAT.chrome, hl + 0.02, sy * width * 0.30, 0.60, 0.06, width * 0.24, 0.15);
    box(kit, MAT.dark, -hl - 0.02, sy * width * 0.30, 0.62, 0.06, width * 0.24, 0.14);
  }
}

// Axles, wheels and rear-light position per drivable car, from vehicles._wheels.
const CAR_SPECS = {
  car:    { kit: sedanKit,  axleX: 1.50, trackY: 0.80, radius: 0.33, width: 0.24,
            hl: 2.45, bodyW: 1.85 },
  pickup: { kit: pickupKit, axleX: 1.85, trackY: 0.86, radius: 0.40, width: 0.28,
            hl: 2.95, bodyW: 2.02 },
  suv:    { kit: suvKit,    axleX: 1.70, trackY: 0.88, radius: 0.38, width: 0.27,
            hl: 2.60, bodyW: 2.05 },
};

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
  const steerWheels = [];
  const brakeLights = [];
  let deck = null;
  let rider = null;
  let cranks = null;

  const addWheel = (parent, x, y, z, radius, width, tire, hub, spokes, steer) => {
    const w = spinningWheel(radius, width, tire, hub, spokes);
    w.group.position.set(...to3(x, y, z));
    parent.add(w.group);
    wheels.push(w);
    if (steer) steerWheels.push(w);
  };

  if (type === 'skate') {
    // The deck and the rider on it tilt for a carve and an ollie; the wheels
    // belong to the deck, so they tilt with it instead of floating.
    deck = new THREE.Group();
    lean.add(deck);
    const kit = new Kit();
    skateboardKit(kit);
    deck.add(kit.build(0.55));
    rider = buildRider('skate');
    deck.add(rider.group);
    for (const sx of [-0.25, 0.25]) {
      for (const sy of [-0.11, 0.11]) {
        addWheel(deck, sx, sy, 0.027, 0.027, 0.032, MAT.tire, MAT.hub, false, false);
      }
    }
  } else if (type === 'bike') {
    const kit = new Kit();
    bicycleKit(kit);
    lean.add(kit.build(0.6));
    rider = buildRider('bike');
    lean.add(rider.group);
    // Cranks and pedals turn about the bottom bracket with the wheels.
    cranks = new THREE.Group();
    cranks.position.set(...to3(-0.02, 0.0, 0.30));
    lean.add(cranks);
    const crankKit = new Kit();
    tube(crankKit, MAT.chrome, [0, -0.10, 0], [0, 0.10, 0], 0.014);
    tube(crankKit, MAT.dark, [0, 0.10, 0], [0.17, 0.12, 0], 0.012);
    box(crankKit, MAT.dark, 0.17, 0.12, -0.01, 0.10, 0.12, 0.02);
    tube(crankKit, MAT.dark, [0, -0.10, 0], [-0.17, -0.12, 0], 0.012);
    box(crankKit, MAT.dark, -0.17, -0.12, -0.01, 0.10, 0.12, 0.02);
    cranks.add(crankKit.build(0.6));
    addWheel(lean, -0.52, 0, 0.34, 0.34, 0.05, MAT.tire, MAT.chrome, true, false);
    addWheel(lean, 0.52, 0, 0.34, 0.34, 0.05, MAT.tire, MAT.chrome, true, false);
  } else {
    const spec = CAR_SPECS[type] || CAR_SPECS.car;
    const kit = new Kit();
    spec.kit(kit);
    lean.add(kit.build(0.45));
    for (const sx of [spec.axleX, -spec.axleX]) {
      for (const sy of [-spec.trackY, spec.trackY]) {
        addWheel(lean, sx, sy, spec.radius, spec.radius, spec.width,
                 MAT.tire, MAT.chrome, false, sx > 0);
      }
    }
    // Brake lights: two red lenses at the tail, lit only while braking.
    const lensGeo = new THREE.BoxGeometry(0.05, 0.20, 0.11);
    for (const sy of [-1, 1]) {
      const lens = new THREE.Mesh(lensGeo, new THREE.MeshBasicMaterial({ color: '#ff3a26' }));
      lens.position.set(...to3(-spec.hl - 0.02, sy * spec.bodyW * 0.30, 0.62));
      lens.visible = false;
      lean.add(lens);
      brakeLights.push(lens);
    }
  }

  root.visible = false;
  scene.add(root);
  return { root, lean, wheels, steerWheels, brakeLights, deck, rider, cranks };
}

const rigs = {
  skate: makeRig('skate'),
  bike: makeRig('bike'),
  car: makeRig('car'),
  pickup: makeRig('pickup'),
  suv: makeRig('suv'),
};

// ------------------------------------------- the Kenney cars (CC0, GLB) ------

// The repo's own car models, placed from the lot records in data/world/ (the old
// Street View positions were not evidence and are being re-derived from photos):
// Turner Lindsey Rd (build_stage_imported_assets) and the US-72 downtown lots. Positions,
// headings and body colours are the Blender stage's numbers, so the fleet lands in the
// same spots in both builds. Kenney models face local -Y, which is +Z once exported.

const CAR_COLORS = [
  [0.82, 0.82, 0.80], [0.30, 0.31, 0.33], [0.05, 0.05, 0.06],
  [0.16, 0.03, 0.025], [0.02, 0.03, 0.07], [0.58, 0.59, 0.61],
];
const CAR_FILES = {
  sedan: 'sedan.glb', truck: 'truck.glb', suv: 'suv.glb',
  luxury: 'suv-luxury.glb', van: 'van.glb', hatch: 'hatchback-sports.glb',
};
const CAR_LEN = { sedan: 4.9, truck: 5.9, suv: 5.2, luxury: 5.2, van: 5.4, hatch: 4.5 };
const CAR_KINDS = ['sedan', 'truck', 'suv'];

function svCars() {
  const cars = [];
  const add = (model, x, y, heading, rgb) => cars.push({ model, x, y, heading, rgb });

  // Turner Lindsey Rd yards, from the 1205/1295 lot records (class D until a photo).
  add('truck', 26.0, -578.0, 180, [0.03, 0.03, 0.035]);              // N1 black truck
  const a779 = -93.8 * Math.PI / 180;
  add('sedan',
      779.1 + (-3.0) * Math.cos(a779) - (-(26.3 / 2 + 2.6)) * Math.sin(a779),
      -884.1 + (-3.0) * Math.sin(a779) + (-(26.3 / 2 + 2.6)) * Math.cos(a779),
      -93.8, [0.32, 0.34, 0.37]);                                     // 779 carport sedan
  add('truck', 120.0, -698.0, Math.atan2(-1, 0.15) * 180 / Math.PI, [0.82, 0.83, 0.82]);
  add('suv', 167.0, -752.0, Math.atan2(0.85, -0.3) * 180 / Math.PI, [0.84, 0.84, 0.82]);
  add('suv', 22.0, -668.0, Math.atan2(0.15, 1.0) * 180 / Math.PI, [0.85, 0.85, 0.83]);
  add('truck', 2.0, -652.0, Math.atan2(1.0, 0.2) * 180 / Math.PI, [0.26, 0.035, 0.03]);
  add('truck', 547.0, -826.0, Math.atan2(0.1, -1.0) * 180 / Math.PI, [0.05, 0.05, 0.055]);
  add('luxury', -18.0, -556.0, Math.atan2(0.2, -1.0) * 180 / Math.PI, [0.12, 0.12, 0.13]);

  // US-72 downtown lots: stall rows, market, motels, pumps and tenants.
  for (let i = 0; i < 11; i++) {
    add(CAR_KINDS[i % 3], 2068.7 + 5.4 * i, -2556.0, 180, CAR_COLORS[i % 6]);
  }
  for (let i = 0; i < 6; i++) {
    add(CAR_KINDS[(i + 1) % 3], 2071.4 + 5.4 * i, -2544.0, 0, CAR_COLORS[(i + 3) % 6]);
  }
  for (let i = 0; i < 9; i++) {
    add(CAR_KINDS[i % 3], 2094.7 + 5.4 * i, -2666.0, 0, CAR_COLORS[(i + 2) % 6]);
  }
  add('sedan', 2055.0, -2620.0, 0, [0.16, 0.03, 0.025]);
  add('truck', 2070.0, -2620.0, 180, [0.82, 0.82, 0.80]);
  add('sedan', 1892.0, -2548.0, 90, [0.62, 0.63, 0.65]);
  add('truck', 1892.0, -2572.0, 90, [0.10, 0.10, 0.12]);
  add('suv', 1892.0, -2596.0, 90, [0.82, 0.82, 0.80]);
  add('sedan', 2252.0, -2682.0, 90, [0.35, 0.36, 0.38]);
  add('truck', 2268.0, -2682.0, 270, [0.82, 0.82, 0.80]);
  add('sedan', 2468.0, -2702.0, 180, [0.02, 0.03, 0.07]);
  add('truck', 1992.0, -2592.0, 0, [0.10, 0.10, 0.12]);
  add('sedan', 2005.0, -2592.0, 0, [0.58, 0.59, 0.61]);
  add('sedan', 2200.0, -2676.0, 0, [0.58, 0.59, 0.61]);
  return cars;
}

const carTemplates = new Map();

// Scale a car to its real length and stand it on the ground, centred on its origin.
function fitCar(holder, targetLen) {
  const box = new THREE.Box3().setFromObject(holder);
  const size = box.getSize(new THREE.Vector3());
  const s = targetLen / Math.max(size.x, size.z, 0.001);
  holder.scale.multiplyScalar(s);
  const fitted = new THREE.Box3().setFromObject(holder);
  const mid = fitted.getCenter(new THREE.Vector3());
  holder.position.set(-mid.x, -fitted.min.y, -mid.z);
}

function loadCars() {
  const loader = new GLTFLoader();
  const jobs = Object.keys(CAR_FILES).map(name => new Promise(resolve => {
    loader.load('assets/imported/' + CAR_FILES[name], gltf => {
      const holder = new THREE.Group();
      holder.add(gltf.scene);
      fitCar(holder, CAR_LEN[name]);
      carTemplates.set(name, holder);
      resolve();
    }, undefined, () => resolve());
  }));
  return Promise.all(jobs);
}

// Clone a template, tint its body by the recorded colour and park it on a stall pad.
function placeCars() {
  const group = new THREE.Group();
  const pads = new Paint();
  for (const car of svCars()) {
    const template = carTemplates.get(car.model) || carTemplates.get('sedan');
    if (!template) continue;
    const copy = template.clone(true);
    copy.traverse(o => {
      if (!o.isMesh) return;
      o.castShadow = false;
      o.receiveShadow = true;
      const src = Array.isArray(o.material) ? o.material : [o.material];
      const mats = src.map(m => {
        const c = m.clone();
        if (c.color) c.color.setRGB(car.rgb[0], car.rgb[1], car.rgb[2]);
        return c;
      });
      o.material = Array.isArray(o.material) ? mats : mats[0];
    });
    copy.position.set(car.x, groundHeight(car.x, car.y) + 0.012, -car.y);
    copy.rotation.y = Math.PI - car.heading * Math.PI / 180;
    group.add(copy);
    lbox(pads, COL.asphalt, car.x, car.y,
         car.heading * Math.PI / 180, 0, 0, 0.004, 5.4, 2.7, 0.004);
  }
  scene.add(pads.mesh(paintMat));
  scene.add(group);
  return group;
}

// The player's car is the procedural kit (sedan / pickup / SUV), not a parked
// GLB: it has its own spinning wheels, steering front wheels, brake lights and
// suspension, so it animates. The parked fleet still uses the Kenney GLBs.

// ------------------------------------------------------------- the town -----

const player = { x: 0, y: 0, z: 0, h: 0, v: 0, type: 'skate', lift: 0 };
const input = { left: false, right: false, gas: false, brake: false, ollie: false };
const town = { roads: [], water: [], buildings: [], buildingBB: [], spawn: null };

// Skateable rails/ledges (gameplay extras): position, direction, length, height.
// Recorded when the extras are built, so the game knows what can be ground.
const grindSpots = [];
let grind = null;
const trick = { air: 0, airV: 0, airTime: 0, spin: 0, charge: 0 };
// The character's blended animation state: push amount and phase, crouch load,
// air tuck, steer lean, grind balance, and the landing / bail impulses
// (one-shot, decayed), plus the clock for the idle sway and the crank angle the
// bike pedals and the rider's feet both follow.
const anim = {
  push: 0, phase: 0, crouch: 0, air: 0, steer: 0, land: 0, bail: 0, grind: 0, t: 0,
  crank: 0,
};

// Merged geometry with per-vertex colour and UV: roads, water, buildings, props.
const UV0 = [0, 0];

class Paint {
  constructor() { this.pos = []; this.col = []; this.uv = []; }
  tri(a, b, c, colour, ua, ub, uc) {
    // Everything drapes onto the DEM: a building sets one height for all its faces.
    const ya = a[1] + (drapeOrigin !== null ? drapeOrigin : groundHeight(a[0], -a[2]));
    const yb = b[1] + (drapeOrigin !== null ? drapeOrigin : groundHeight(b[0], -b[2]));
    const yc = c[1] + (drapeOrigin !== null ? drapeOrigin : groundHeight(c[0], -c[2]));
    this.pos.push(a[0], ya, a[2], b[0], yb, b[2], c[0], yc, c[2]);
    const u0 = ua || UV0, u1 = ub || UV0, u2 = uc || UV0;
    this.col.push(colour.r, colour.g, colour.b, colour.r, colour.g, colour.b,
                  colour.r, colour.g, colour.b);
    this.uv.push(u0[0], u0[1], u1[0], u1[1], u2[0], u2[1]);
  }
  quad(a, b, c, d, colour, ua, ub, uc, ud) {
    this.tri(a, b, c, colour, ua, ub, uc);
    this.tri(a, c, d, colour, ua, uc, ud);
  }
  mesh(material) {
    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.Float32BufferAttribute(this.pos, 3));
    geo.setAttribute('color', new THREE.Float32BufferAttribute(this.col, 3));
    geo.setAttribute('uv', new THREE.Float32BufferAttribute(this.uv, 2));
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

// A ribbon offset sideways from a centreline: kerbs, sidewalks, shoulders.
function offsetRibbon(paint, pts, width, offset, colour, height) {
  const half = width / 2;
  const left = [], right = [];
  for (let i = 0; i < pts.length; i++) {
    const a = pts[Math.max(0, i - 1)];
    const b = pts[Math.min(pts.length - 1, i + 1)];
    let dx = b[0] - a[0], dy = b[1] - a[1];
    const l = Math.hypot(dx, dy) || 1e-6;
    dx /= l; dy /= l;
    const nx = -dy, ny = dx;
    left.push([pts[i][0] + nx * (offset + half), pts[i][1] + ny * (offset + half)]);
    right.push([pts[i][0] + nx * (offset - half), pts[i][1] + ny * (offset - half)]);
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
  g.fillStyle = '#607a3e';
  g.fillRect(0, 0, size, size);
  for (let i = 0; i < 2600; i++) {
    const t = Math.random();
    g.fillStyle = t < 0.4 ? '#546e34' : (t < 0.75 ? '#677f3c' : '#788444');
    g.fillRect(Math.random() * size, Math.random() * size, 1.7, 1.7);
  }
  const tex = new THREE.CanvasTexture(c);
  tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = 4;
  return tex;
}

// ------------------------------------------------- world detail -------------

// Colours for the detail the world build gets from its trim atlas, the CC0 trees and the
// skate kit: the same family, flat, so they read at skate speed.
const COL = {
  trunk: new THREE.Color('#5b4632'), bark: new THREE.Color('#6d5b48'),
  cypress: new THREE.Color('#2f4a34'), oak: new THREE.Color('#4a6234'),
  oakLight: new THREE.Color('#556f3c'),
  steel: new THREE.Color('#8d9499'), dark: new THREE.Color('#4a4d52'),
  wood: new THREE.Color('#8a6b4a'), lamp: new THREE.Color('#f3e2b0'),
  concrete: new THREE.Color('#b9b4a8'),
  glass: new THREE.Color(WINDOW_GLASS), frame: new THREE.Color(WINDOW_FRAME),
  lit: new THREE.Color('#e8c98c'), cornice: new THREE.Color('#c8c6c0'),
  roof: new THREE.Color(MAT.roof), roofMetal: new THREE.Color(MAT.roofMetal),
  asphalt: new THREE.Color(MAT.asphalt), sidewalk: new THREE.Color(MAT.sidewalk),
  awning: [new THREE.Color('#9c3d33'), new THREE.Color('#3f6b52'), new THREE.Color('#37566f')],
};

// Shop boards where no business record names the building. Generic words only:
// no real brand, no sound-alike, no chain colour layout.
const FASCIA_NAMES = ['MARKET', 'HARDWARE', 'CAFE', 'SHOES', 'FEED & SEED', 'FLORIST',
  'BAKERY', 'PHARMACY', 'BARBER', 'RESALE', 'LAUNDRY', 'DINER'];
const STREET_SIGNS = ['street_sign_lee.png', 'street_sign_hannah.png', 'street_sign_co92.png',
  'street_sign_spring.png', 'street_sign_thornton.png', 'street_sign_townview.png',
  'street_sign_church.png'];

let seedState = 1;
function rnd() {
  seedState = (seedState * 16807) % 2147483647;
  return seedState / 2147483647;
}

// Coarse uniform grid, so placement can ask "what is within r metres?" cheaply.
class Grid {
  constructor(cell) { this.cell = cell; this.cells = new Map(); }
  _key(i, j) { return i * 73856093 + j * 19349663; }
  add(x, y, item) {
    const k = this._key(Math.floor(x / this.cell), Math.floor(y / this.cell));
    let a = this.cells.get(k);
    if (!a) { a = []; this.cells.set(k, a); }
    a.push(item);
  }
  forNear(x, y, r, cb) {
    const c = this.cell;
    const i0 = Math.floor((x - r) / c), i1 = Math.floor((x + r) / c);
    const j0 = Math.floor((y - r) / c), j1 = Math.floor((y + r) / c);
    for (let i = i0; i <= i1; i++) {
      for (let j = j0; j <= j1; j++) {
        const a = this.cells.get(this._key(i, j));
        if (a) for (const it of a) cb(it);
      }
    }
  }
}

function bboxDist(bb, x, y) {
  const dx = Math.max(bb[0] - x, 0, x - bb[1]);
  const dy = Math.max(bb[2] - y, 0, y - bb[3]);
  return Math.hypot(dx, dy);
}

// Placement guard from AGENTS.md: keep trees and props >11 m from a building footprint.
function clearOfBuildings(index, x, y, r) {
  let clear = true;
  index.forNear(x, y, r, bb => { if (clear && bboxDist(bb, x, y) < r) clear = false; });
  return clear;
}

// Nearest road sample within maxR: [x, y, width, distance], or null.
function nearestRoadPoint(index, x, y, maxR) {
  let best = null;
  let bd = maxR;
  index.forNear(x, y, maxR, p => {
    const d = Math.hypot(p[0] - x, p[1] - y);
    if (d < bd) { bd = d; best = p; }
  });
  return best ? [best[0], best[1], best[2], bd] : null;
}

// OSM building kinds, grouped the way the world build's archetypes group them. Each
// building is built as the kind it is: a shed is not a shop, a barn is not a house.
const KIND_SETS = {
  garage: ['garage', 'garages', 'shed', 'carport', 'storage', 'hangar', 'silo',
           'greenhouse', 'roof'],
  barn: ['barn', 'farm_auxiliary', 'stable', 'cowshed', 'sty'],
  church: ['church', 'chapel', 'cathedral', 'mosque', 'shrine', 'religious'],
  civic: ['school', 'college', 'university', 'civic', 'public', 'government',
          'townhall', 'museum', 'library', 'hospital', 'community_centre',
          'fire_station', 'police', 'courthouse'],
  retail: ['retail', 'commercial', 'shop', 'supermarket', 'convenience', 'restaurant',
           'fast_food', 'fuel', 'kiosk', 'hotel', 'motel', 'office', 'bank',
           'pharmacy', 'department_store', 'mall', 'marketplace', 'bakery', 'cafe',
           'bar', 'warehouse'],
  industrial: ['industrial', 'factory', 'works', 'manufacture', 'storage_tank',
               'shed_industrial'],
  house: ['house', 'residential', 'detached', 'semidetached_house', 'apartments',
          'terrace', 'bungalow', 'cabin', 'hut', 'yes', 'roof_line', 'static_caravan',
          'mobile_home', 'trailer', 'dormitory', 'farm'],
};

// Public-place words in the OSM building name, for places with no business record.
const NAME_CLASSES = [
  ['town hall', 'civic'], ['city hall', 'civic'], ['school', 'civic'],
  ['library', 'civic'], ['church', 'church'], ['chapel', 'church'],
  ['cemetery', 'church'],
];

// Buildings named after a real business are matched to the inventory record
// (data/world/businesses.json) by name; the record supplies the original game
// name for the board and the kind for the building class. Matching ignores
// case and punctuation ("McDonald's" == "mcdonald s").
function normaliseName(name) {
  return (name || '').toLowerCase().replace(/[^a-z0-9]+/g, ' ').trim();
}

const BUSINESS_INDEX = BUSINESSES.map(b => ({ ...b, key: normaliseName(b.real) }))
  .filter(b => b.key.length >= 4)
  .sort((a, b) => b.key.length - a.key.length);

function businessFor(name) {
  const n = normaliseName(name);
  if (n.length < 4) return null;
  for (const biz of BUSINESS_INDEX) {
    if (n.indexOf(biz.key) >= 0 || biz.key.indexOf(n) >= 0) return biz;
  }
  return null;
}

// Business kinds that are civic or religious buildings rather than shops.
const BIZ_CLASS = {
  bank: 'civic', library: 'civic', townhall: 'civic', school: 'civic',
  park: 'civic', state_park: 'civic', church: 'church', cemetery: 'church',
};

function kindClass(kind, name) {
  const biz = businessFor(name);
  if (biz) return BIZ_CLASS[biz.kind] || 'retail';
  const n = (name || '').toLowerCase();
  if (n) {
    for (const [needle, cls] of NAME_CLASSES) {
      if (n.indexOf(needle) >= 0) return cls;
    }
  }
  const k = (kind || '').toLowerCase();
  for (const cls of Object.keys(KIND_SETS)) {
    if (KIND_SETS[cls].indexOf(k) >= 0) return cls;
  }
  return 'house';
}

// US-72 through town is the world build's 17 m ribbon, not the generic highway width.
function roadWidth(road) {
  const name = (road.name || '').toLowerCase();
  if (name.indexOf('72') >= 0) return 17;
  return ROAD_W[road.highway] || 6;
}

// Gameplay extras mesh (skate ledges + grind rails), built by buildTown().
// It is a gameplay addition, never a real object: the HUD switch hides it.
let extrasMesh = null;

// Compare stations: the numbered photo spots from data/photo_spots.json (exported to
// web/photo_spots.js). Compare parks the camera at the station's project metres and
// yaw, at eye height, so a photo taken there overlays the render frame for frame.
// There is no Street View here and nothing is fetched: the list is local.
const compare = { active: false, index: 0, spot: PHOTO_SPOTS[0] };

// Leave the compare camera and snap the chase camera back behind the player.
function leaveCompare() {
  if (!compare.active) return;
  compare.active = false;
  camera.fov = VEH[player.type].fov;
  camera.updateProjectionMatrix();
  camReady = false;
  const info = document.getElementById('cmp-info');
  if (info) info.style.display = 'none';
}

// Park the camera exactly at the photo station: same place, same yaw, eye height,
// and say which station and which way to face, so the photo lines up. Compare is
// an inspection tool: it pauses the run and leaves the camera free of the overlay.
function compareSpot() {
  if (state.mode === 'loading') return;
  if (state.mode === 'play') {
    state.mode = 'paused';
    pauseBtn.hidden = false;
  } else if (state.mode === 'title') {
    state.mode = 'paused';
    pauseBtn.hidden = false;
  } else if (state.mode === 'over') {
    state.mode = 'paused';
    overScreen.classList.remove('open');
    pauseBtn.hidden = false;
  }
  titleScreen.classList.remove('open');
  pauseScreen.classList.remove('open');
  const spot = PHOTO_SPOTS[compare.index % PHOTO_SPOTS.length];
  compare.index += 1;
  compare.active = true;
  compare.spot = spot;
  player.x = spot.x;
  player.y = spot.y;
  player.h = spot.yaw * Math.PI / 180;
  player.v = 0;
  camLook.yaw = 0;
  camera.fov = 75;
  camera.updateProjectionMatrix();
  const info = document.getElementById('cmp-info');
  if (info) {
    info.textContent = 'Photo spot ' + spot.n + ' \u00b7 ' + spot.name +
      ' \u00b7 yaw ' + spot.yaw + ' \u2014 ' + spot.face;
    info.style.display = 'block';
  }
  toast('Photo spot ' + spot.n + ': ' + spot.face + '. Tap II to leave.', 3.0);
}

// Downtown: the point on a wide road with the most buildings around it. That is the
// storefront block, not the highway's outskirts, so it seeds the spawn and the shop fronts.
function findDowntown(index, data) {
  let best = null;
  let bestCount = 0;
  for (const r of data.roads) {
    const width = roadWidth(r);
    if (width < 9 || r.pts.length < 3) continue;
    for (let i = 1; i < r.pts.length - 1; i++) {
      const p = r.pts[i];
      let count = 0;
      index.forNear(p[0], p[1], 55, bb => { if (bboxDist(bb, p[0], p[1]) < 55) count++; });
      if (count > bestCount) {
        bestCount = count;
        best = { road: r, i };
      }
    }
  }
  if (!best) return null;
  const a = best.road.pts[best.i - 1];
  const b = best.road.pts[best.i + 1];
  const p = best.road.pts[best.i];
  return { x: p[0], y: p[1], h: Math.atan2(b[0] - a[0], b[1] - a[1]), count: bestCount };
}

// Local prop frame: (along the wall, out from it) to map metres.
function at(x, y, ang, lx, ly) {
  const c = Math.cos(ang), s = Math.sin(ang);
  return [x + lx * c - ly * s, y + lx * s + ly * c];
}

function lbox(paint, colour, x, y, ang, lx, ly, z0, sx, sy, sz) {
  const hx = sx / 2, hy = sy / 2, z1 = z0 + sz;
  const c = [at(x, y, ang, lx - hx, ly - hy), at(x, y, ang, lx + hx, ly - hy),
             at(x, y, ang, lx + hx, ly + hy), at(x, y, ang, lx - hx, ly + hy)];
  const top = c.map(([px, py]) => P(px, py, z1));
  const bot = c.map(([px, py]) => P(px, py, z0));
  paint.quad(bot[0], bot[1], bot[2], bot[3], colour);
  paint.quad(top[0], top[1], top[2], top[3], colour);
  for (let k = 0; k < 4; k++) {
    const j = (k + 1) % 4;
    paint.quad(bot[k], bot[j], top[j], top[k], colour);
  }
}

// Round tube between two map points at heights z0/z1: poles, rails, bare branches.
function tube3(paint, colour, x0, y0, z0, x1, y1, z1, radius, sides) {
  const n = sides || 6;
  const dx = x1 - x0, dy = y1 - y0, dz = z1 - z0;
  const len = Math.hypot(dx, dy, dz) || 1e-6;
  const d = [dx / len, dy / len, dz / len];
  const ref = Math.abs(d[2]) < 0.95 ? [0, 0, 1] : [0, 1, 0];
  let u = [d[1] * ref[2] - d[2] * ref[1], d[2] * ref[0] - d[0] * ref[2], d[0] * ref[1] - d[1] * ref[0]];
  const ul = Math.hypot(u[0], u[1], u[2]) || 1e-6;
  u = [u[0] / ul, u[1] / ul, u[2] / ul];
  const v = [d[1] * u[2] - d[2] * u[1], d[2] * u[0] - d[0] * u[2], d[0] * u[1] - d[1] * u[0]];
  const rings = [];
  for (const p of [[x0, y0, z0], [x1, y1, z1]]) {
    const ring = [];
    for (let k = 0; k < n; k++) {
      const a = 2 * Math.PI * k / n;
      const c = radius * Math.cos(a), s = radius * Math.sin(a);
      ring.push(P(p[0] + c * u[0] + s * v[0], p[1] + c * u[1] + s * v[1],
                 p[2] + c * u[2] + s * v[2]));
    }
    rings.push(ring);
  }
  for (let k = 0; k < n; k++) {
    const j = (k + 1) % n;
    paint.quad(rings[0][k], rings[0][j], rings[1][j], rings[1][k], colour);
  }
}

function cone3(paint, colour, x, y, z0, r, h, seg) {
  const ring = [];
  for (let k = 0; k < seg; k++) {
    const a = 2 * Math.PI * k / seg;
    ring.push(P(x + r * Math.cos(a), y + r * Math.sin(a), z0));
  }
  const tip = P(x, y, z0 + h);
  for (let k = 0; k < seg; k++) {
    const j = (k + 1) % seg;
    paint.tri(ring[k], ring[j], tip, colour);
  }
  const base = P(x, y, z0);
  for (let k = 0; k < seg; k++) {
    const j = (k + 1) % seg;
    paint.tri(base, ring[j], ring[k], colour);
  }
}

function blob3(paint, colour, x, y, z, rx, ry, rz, seg, rings) {
  const rows = [];
  for (let i = 1; i < rings; i++) {
    const th = Math.PI * i / rings;
    const rr = Math.sin(th), zz = Math.cos(th);
    const row = [];
    for (let k = 0; k < seg; k++) {
      const ph = 2 * Math.PI * k / seg;
      row.push(P(x + rx * rr * Math.cos(ph), y + ry * rr * Math.sin(ph), z + rz * zz));
    }
    rows.push(row);
  }
  const top = P(x, y, z + rz), bot = P(x, y, z - rz);
  for (let k = 0; k < seg; k++) {
    const j = (k + 1) % seg;
    paint.tri(top, rows[0][k], rows[0][j], colour);
  }
  for (let i = 0; i < rows.length - 1; i++) {
    for (let k = 0; k < seg; k++) {
      const j = (k + 1) % seg;
      paint.quad(rows[i][k], rows[i + 1][k], rows[i + 1][j], rows[i][j], colour);
    }
  }
  const last = rows[rows.length - 1];
  for (let k = 0; k < seg; k++) {
    const j = (k + 1) % seg;
    paint.tri(bot, last[j], last[k], colour);
  }
}

// The three species the world instances: gothic_oak, dark_cypress and dead_tree, at the
// same normalized heights (4.49 / 4.07 / 4.5 m) as their CC0 templates.
function cypressTree(paint, x, y, s, groundY) {
  const H = 4.07 * s;
  tube3(paint, COL.trunk, x, y, groundY, x, y, groundY + H * 0.3, 0.11 * s, 5);
  for (let i = 0; i < 3; i++) {
    const f = i / 3;
    cone3(paint, COL.cypress, x, y, groundY + H * (0.22 + f * 0.26),
          (1.15 - f * 0.6) * s, H * 0.42, 7);
  }
}

function oakTree(paint, x, y, s, groundY) {
  const H = 4.49 * s;
  tube3(paint, COL.trunk, x, y, groundY, x, y, groundY + H * 0.5, 0.14 * s, 5);
  blob3(paint, COL.oak, x, y, groundY + H * 0.6, 1.15 * s, 1.15 * s, 0.95 * s, 7, 4);
  blob3(paint, COL.oakLight, x + 0.55 * s, y + 0.35 * s, groundY + H * 0.5,
         0.8 * s, 0.8 * s, 0.7 * s, 6, 3);
}

function deadTree(paint, x, y, s, groundY) {
  tube3(paint, COL.bark, x, y, groundY, x, y, groundY + 3.1 * s, 0.13 * s, 5);
  for (let i = 0; i < 3; i++) {
    const a = 2.4 + i * 2.1;
    tube3(paint, COL.bark, x, y, groundY + (1.9 + i * 0.35) * s,
          x + Math.cos(a) * 0.9 * s, y + Math.sin(a) * 0.9 * s,
          groundY + (2.7 + i * 0.3) * s, 0.05 * s, 4);
  }
}

// Street light from skate_kit.build_light_pole: base, pole and an arm over the road.
function streetLight(paint, x, y, ang, height) {
  lbox(paint, COL.steel, x, y, ang, 0, 0, 0, 0.26, 0.26, 0.45);
  lbox(paint, COL.steel, x, y, ang, 0, 0, 0.45, 0.14, 0.14, height - 0.45);
  lbox(paint, COL.steel, x, y, ang, 0.6, 0, height - 0.16, 1.2, 0.12, 0.12);
  lbox(paint, COL.lamp, x, y, ang, 1.1, 0, height - 0.27, 0.5, 0.34, 0.16);
}

function benchProp(paint, x, y, ang) {
  for (const lx of [-0.7, 0.7]) lbox(paint, COL.dark, x, y, ang, lx, 0, 0, 0.08, 0.45, 0.41);
  lbox(paint, COL.wood, x, y, ang, 0, 0, 0.41, 1.8, 0.5, 0.04);
  lbox(paint, COL.wood, x, y, ang, 0, 0.23, 0.45, 1.8, 0.05, 0.36);
}

// Skate kit: a ledge with metal coping, and a grind handrail on two posts.
function ledgeProp(paint, x, y, ang, len) {
  lbox(paint, COL.concrete, x, y, ang, 0, 0, 0, len, 0.8, 0.43);
  lbox(paint, COL.steel, x, y, ang, 0, 0, 0.43, len + 0.04, 0.84, 0.03);
}

function handrailProp(paint, x, y, ang, len) {
  for (const lx of [-len / 2 + 0.3, len / 2 - 0.3]) {
    lbox(paint, COL.steel, x, y, ang, lx, 0, 0, 0.07, 0.07, 0.72);
  }
  lbox(paint, COL.steel, x, y, ang, 0, 0, 0.72, len, 0.06, 0.06);
}

// A quad on a wall: centred on the wall point, facing outward along its normal. UVs are
// passed in, so a tiled wall or a single window tile both work.
function facadeQuad(paint, colour, wx, wy, ux, uy, nx, ny, off, half, z0, z1, u0, u1, v0, v1) {
  const x0 = wx + nx * off - ux * half, y0 = wy + ny * off - uy * half;
  const x1 = wx + nx * off + ux * half, y1 = wy + ny * off + uy * half;
  paint.quad(P(x0, y0, z0), P(x1, y1, z0), P(x1, y1, z1), P(x0, y0, z1), colour,
             [u0 || 0, v0 || 0], [u1 || 0, v0 || 0], [u1 || 0, v1 || 0], [u0 || 0, v1 || 0]);
}

// Storefront awning: sloped cloth out from the wall with a short front lip.
function awning(paint, colour, wx, wy, ux, uy, nx, ny, half, z0) {
  const i0 = [wx - ux * half, wy - uy * half];
  const i1 = [wx + ux * half, wy + uy * half];
  const o0 = [i0[0] + nx * 1.05, i0[1] + ny * 1.05];
  const o1 = [i1[0] + nx * 1.05, i1[1] + ny * 1.05];
  paint.quad(P(i0[0], i0[1], z0), P(i1[0], i1[1], z0),
             P(o1[0], o1[1], z0 - 0.34), P(o0[0], o0[1], z0 - 0.34), colour);
  paint.quad(P(o0[0], o0[1], z0 - 0.46), P(o1[0], o1[1], z0 - 0.46),
             P(o1[0], o1[1], z0 - 0.34), P(o0[0], o0[1], z0 - 0.34), colour);
}

// A band on the outside of one wall edge: plinth, cornice, parapet.
function edgeBand(paint, colour, a, c, nx, ny, off, z0, z1) {
  const len = Math.hypot(c[0] - a[0], c[1] - a[1]);
  if (len < 1e-3) return;
  const ux = (c[0] - a[0]) / len, uy = (c[1] - a[1]) / len;
  facadeQuad(paint, colour, (a[0] + c[0]) / 2, (a[1] + c[1]) / 2, ux, uy, nx, ny,
             off, len / 2, z0, z1);
}

// --- the trim atlases: assets/textures/trim_*.png, the same tiles the Blender build
// paints walls, roofs and ground with (src/rogersville_world/trim_atlas.py).

const ATLAS_FILES = {
  trim_arch: 'assets/textures/trim_arch.png',
  trim_roads: 'assets/textures/trim_roads.png',
};

// Tile pixel boxes (x0, y0, x1, y1), y measured from the top.
const TILE_BOXES = {
  trim_arch: {
    brick_red: [0, 0, 256, 102], brick_tan: [256, 0, 512, 102],
    siding_white: [0, 102, 256, 204], siding_gray: [256, 102, 512, 204],
    window_storefront: [0, 204, 256, 306], window_residential: [256, 204, 512, 306],
    roof_shingle: [0, 306, 256, 408], roof_metal: [256, 306, 512, 408],
    concrete_wall: [0, 408, 256, 512], wood_deck: [256, 408, 512, 512],
  },
  trim_roads: {
    asphalt_plain: [0, 0, 512, 64], asphalt_dashed_yellow: [0, 64, 512, 128],
    asphalt_double_yellow: [0, 128, 512, 192], asphalt_white_edge: [0, 192, 512, 256],
    crosswalk: [0, 256, 512, 320], parking_stall: [0, 320, 512, 384],
    sidewalk_concrete: [0, 384, 512, 448], curb_concrete: [0, 448, 512, 512],
  },
};

// Metres of wall/roof/ground that one tile covers, so the courses and laps read real.
const TILE_METRES = {
  brick_red: [4.0, 3.2], brick_tan: [4.0, 3.2],
  siding_white: [3.0, 3.0], siding_gray: [3.0, 3.0],
  concrete_wall: [3.0, 3.0], wood_deck: [3.0, 2.4],
  roof_shingle: [3.0, 3.0], roof_metal: [3.0, 3.0],
  asphalt_plain: [6.0, 6.0], sidewalk_concrete: [3.0, 3.0],
};

const atlasImages = new Map();
const tileTextures = new Map();

function atlasImage(atlas) {
  let img = atlasImages.get(atlas);
  if (!img) {
    img = new Image();
    img.src = ATLAS_FILES[atlas];
    atlasImages.set(atlas, img);
  }
  return img;
}

// One texture per tile: the atlas sub-rect drawn into its own small canvas, so it can
// repeat freely without bleeding into the neighbouring tiles.
function tileTexture(atlas, tile) {
  const key = atlas + '/' + tile;
  let tex = tileTextures.get(key);
  if (tex) return tex;
  const box = TILE_BOXES[atlas][tile];
  const w = box[2] - box[0];
  const h = box[3] - box[1];
  const canvas = document.createElement('canvas');
  canvas.width = w;
  canvas.height = h;
  tex = new THREE.CanvasTexture(canvas);
  tex.wrapS = THREE.RepeatWrapping;
  tex.wrapT = THREE.RepeatWrapping;
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = 4;
  // A flat base colour, so a missing atlas shows plain walls rather than black ones.
  const base = canvas.getContext('2d');
  base.fillStyle = '#c8c2b6';
  base.fillRect(0, 0, w, h);
  const metres = TILE_METRES[tile];
  if (metres) tex.repeat.set(1 / metres[0], 1 / metres[1]);
  const draw = img => {
    if (!img.complete || !img.naturalWidth) return;
    const g = canvas.getContext('2d');
    g.drawImage(img, box[0], box[1], w, h, 0, 0, w, h);
    tex.needsUpdate = true;
  };
  const img = atlasImage(atlas);
  if (img.complete && img.naturalWidth) draw(img);
  else img.addEventListener('load', () => draw(img));
  tileTextures.set(key, tex);
  return tex;
}

// One merged mesh per tile, each with its own tiled texture.
class TileSet {
  constructor(atlas) { this.atlas = atlas; this.paints = new Map(); }
  paint(tile) {
    let paint = this.paints.get(tile);
    if (!paint) {
      paint = new Paint();
      this.paints.set(tile, paint);
    }
    return paint;
  }
  build() {
    for (const [tile, paint] of this.paints) {
      if (!paint.pos.length) continue;
      const mat = new THREE.MeshStandardMaterial({
        map: tileTexture(this.atlas, tile),
        vertexColors: true,
        roughness: tile.indexOf('roof') === 0 ? 0.85 : 0.92,
        metalness: 0,
        side: THREE.DoubleSide,
      });
      scene.add(paint.mesh(mat));
    }
  }
}

// Flat roof, UVs in map metres so the tile repeats across it.
function roofFan(paint, pts, height, colour) {
  let mx = 0, my = 0;
  for (const [x, y] of pts) { mx += x; my += y; }
  mx /= pts.length;
  my /= pts.length;
  for (let k = 0; k < pts.length; k++) {
    const a = pts[k], c = pts[(k + 1) % pts.length];
    paint.tri(P(mx, my, height), P(a[0], a[1], height), P(c[0], c[1], height), colour,
              [mx, my], [a[0], a[1]], [c[0], c[1]]);
  }
}

// Gabled roof over the footprint's own longest edge: ranch, farmhouse, cabin, barn.
function gableRoof(paint, gablePaint, pts, eaveH, roofCol, gableCol) {
  let best = 0, dir = [1, 0];
  for (let i = 0; i < pts.length; i++) {
    const a = pts[i], c = pts[(i + 1) % pts.length];
    const l = Math.hypot(c[0] - a[0], c[1] - a[1]);
    if (l > best) { best = l; dir = [(c[0] - a[0]) / l, (c[1] - a[1]) / l]; }
  }
  const nx = -dir[1], ny = dir[0];
  let cx = 0, cy = 0;
  for (const [x, y] of pts) { cx += x; cy += y; }
  cx /= pts.length;
  cy /= pts.length;
  let a0 = Infinity, a1 = -Infinity, b0 = Infinity, b1 = -Infinity;
  for (const [x, y] of pts) {
    const u = (x - cx) * dir[0] + (y - cy) * dir[1];
    const v = (x - cx) * nx + (y - cy) * ny;
    if (u < a0) a0 = u;
    if (u > a1) a1 = u;
    if (v < b0) b0 = v;
    if (v > b1) b1 = v;
  }
  const uMid = (a0 + a1) / 2, vMid = (b0 + b1) / 2;
  const L = (a1 - a0) / 2 + 0.3, W = (b1 - b0) / 2 + 0.3;
  const ridge = Math.min(2.6, W * 0.62);
  const rc = [cx + dir[0] * uMid + nx * vMid, cy + dir[1] * uMid + ny * vMid];
  const at = (u, v) => [rc[0] + dir[0] * u + nx * v, rc[1] + dir[1] * u + ny * v];
  const e0 = at(-L, -W), e1 = at(L, -W), e2 = at(L, W), e3 = at(-L, W);
  const r0 = at(-L, 0), r1 = at(L, 0);
  const hi = eaveH + ridge;
  paint.quad(P(e0[0], e0[1], eaveH), P(e1[0], e1[1], eaveH), P(r1[0], r1[1], hi),
             P(r0[0], r0[1], hi), roofCol, e0, e1, r1, r0);
  paint.quad(P(e3[0], e3[1], eaveH), P(e2[0], e2[1], eaveH), P(r1[0], r1[1], hi),
             P(r0[0], r0[1], hi), roofCol, e3, e2, r1, r0);
  gablePaint.tri(P(e1[0], e1[1], eaveH), P(e2[0], e2[1], eaveH), P(r1[0], r1[1], hi),
                 gableCol, [0, 0], [3, 0], [1.5, 2]);
  gablePaint.tri(P(e0[0], e0[1], eaveH), P(e3[0], e3[1], eaveH), P(r0[0], r0[1], hi),
                 gableCol, [0, 0], [3, 0], [1.5, 2]);
}

// Hipped roof: four slopes, the ridge pulled in from both ends (Town Hall, the halls).
function hipRoof(paint, pts, eaveH, roofCol) {
  let best = 0, dir = [1, 0];
  for (let i = 0; i < pts.length; i++) {
    const a = pts[i], c = pts[(i + 1) % pts.length];
    const l = Math.hypot(c[0] - a[0], c[1] - a[1]);
    if (l > best) { best = l; dir = [(c[0] - a[0]) / l, (c[1] - a[1]) / l]; }
  }
  const nx = -dir[1], ny = dir[0];
  let cx = 0, cy = 0;
  for (const [x, y] of pts) { cx += x; cy += y; }
  cx /= pts.length;
  cy /= pts.length;
  let a0 = Infinity, a1 = -Infinity, b0 = Infinity, b1 = -Infinity;
  for (const [x, y] of pts) {
    const u = (x - cx) * dir[0] + (y - cy) * dir[1];
    const v = (x - cx) * nx + (y - cy) * ny;
    if (u < a0) a0 = u;
    if (u > a1) a1 = u;
    if (v < b0) b0 = v;
    if (v > b1) b1 = v;
  }
  const uMid = (a0 + a1) / 2, vMid = (b0 + b1) / 2;
  const L = (a1 - a0) / 2 + 0.4, W = (b1 - b0) / 2 + 0.4;
  const ridge = Math.min(2.8, W * 0.7);
  const rc = [cx + dir[0] * uMid + nx * vMid, cy + dir[1] * uMid + ny * vMid];
  const at = (u, v) => [rc[0] + dir[0] * u + nx * v, rc[1] + dir[1] * u + ny * v];
  const e0 = at(-L, -W), e1 = at(L, -W), e2 = at(L, W), e3 = at(-L, W);
  const r0 = at(-L + W, 0), r1 = at(L - W, 0);
  const hi = eaveH + ridge;
  paint.quad(P(e0[0], e0[1], eaveH), P(e1[0], e1[1], eaveH), P(r1[0], r1[1], hi),
             P(r0[0], r0[1], hi), roofCol, e0, e1, r1, r0);
  paint.quad(P(e3[0], e3[1], eaveH), P(e2[0], e2[1], eaveH), P(r1[0], r1[1], hi),
             P(r0[0], r0[1], hi), roofCol, e3, e2, r1, r0);
  paint.tri(P(e0[0], e0[1], eaveH), P(e3[0], e3[1], eaveH), P(r0[0], r0[1], hi),
            roofCol, e0, e3, r0);
  paint.tri(P(e1[0], e1[1], eaveH), P(e2[0], e2[1], eaveH), P(r1[0], r1[1], hi),
            roofCol, e1, e2, r1);
}

const signLoader = new THREE.TextureLoader();
const signCache = new Map();
const signTextCache = new Map();

function signTexture(name) {
  let tex = signCache.get(name);
  if (!tex) {
    tex = signLoader.load('assets/textures/signs/' + name);
    tex.colorSpace = THREE.SRGBColorSpace;
    signCache.set(name, tex);
  }
  return tex;
}

// Business boards are DRAWN from the data, never loaded from a brand image: a
// canvas in a colour pair for the business kind, with the original game name.
// Same colour layout per kind, so a row of shops reads as a row of shops.
const SIGN_STYLES = {
  fuel: ['#16305c', '#f2f2ee'], convenience: ['#f2f2ee', '#16305c'],
  grocery: ['#ece5d8', '#145654'], discount: ['#3a1e34', '#f6c460'],
  fast_food: ['#b4581f', '#faf2e4'], restaurant: ['#5b2320', '#f7e9d8'],
  bank: ['#22344e', '#f6f6f2'], church: ['#eee7d8', '#1e1e22'],
  school: ['#1e1e22', '#f5f5f5'], park: ['#1d3b28', '#eef2e6'],
  civic: ['#3d3a34', '#f4f1e6'], car_parts: ['#182a4e', '#fafaf6'],
  default: ['#23252a', '#f2f2ee'],
};

function signTextTexture(text, kind) {
  const key = kind + '|' + text;
  let tex = signTextCache.get(key);
  if (tex) return tex;
  const style = SIGN_STYLES[kind] || SIGN_STYLES.default;
  const c = document.createElement('canvas');
  c.width = 512;
  c.height = 96;
  const g = c.getContext('2d');
  g.fillStyle = style[0];
  g.fillRect(0, 0, 512, 96);
  g.strokeStyle = style[1];
  g.lineWidth = 5;
  g.strokeRect(3, 3, 506, 90);
  g.fillStyle = style[1];
  g.textAlign = 'center';
  g.textBaseline = 'middle';
  g.font = 'bold 46px -apple-system, system-ui, sans-serif';
  g.fillText(text, 256, 51, 462);
  tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = 4;
  signTextCache.set(key, tex);
  return tex;
}

// Sign boards: fascia signs over storefronts and street-name blades on their poles.
// One material per texture, shared by every board that uses it. A board is either
// a drawn business name (spot.text) or a committed PNG (spot.tex).
function addSigns(spots) {
  const group = new THREE.Group();
  const mats = new Map();
  for (const spot of spots) {
    const key = spot.text ? 'text|' + (spot.kind || '') + '|' + spot.text : 'file|' + spot.tex;
    let mat = mats.get(key);
    if (!mat) {
      const map = spot.text ? signTextTexture(spot.text, spot.kind) : signTexture(spot.tex);
      mat = new THREE.MeshStandardMaterial({
        map, roughness: 0.76, metalness: 0.04, side: THREE.DoubleSide,
      });
      mats.set(key, mat);
    }
    const mesh = new THREE.Mesh(new THREE.PlaneGeometry(spot.w, spot.h), mat);
    mesh.position.set(...P(spot.x, spot.y, spot.z));
    mesh.rotation.y = Math.PI / 2 + spot.ang;
    group.add(mesh);
  }
  scene.add(group);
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
  for (const b of data.buildings) hit(Array.isArray(b) ? b : b.pts);
  if (!isFinite(minx)) {
    const f = data.focus_rect || [-700, 3900, -3500, 1900];
    return { minx: f[0], maxx: f[1], miny: f[2], maxy: f[3] };
  }
  return { minx, maxx, miny, maxy };
}

function buildWorld(data) {
  grindSpots.length = 0;
  const b = dataBounds(data);
  town.bounds = b;
  const pad = 260;
  const w = b.maxx - b.minx + pad * 2;
  const d = b.maxy - b.miny + pad * 2;
  const cx = (b.minx + b.maxx) / 2;
  const cy = (b.miny + b.maxy) / 2;

  // Buildings arrive with their OSM levels, kind and name; an older export carried bare
  // footprints, so both shapes are accepted.
  const buildings = data.buildings.map(rec => (Array.isArray(rec)
    ? { pts: rec, levels: 0, kind: 'yes', name: '' }
    : { pts: rec.pts, levels: rec.levels || 0, kind: rec.kind || 'yes', name: rec.name || '' }));

  const grass = grassTexture();
  grass.repeat.set(w / 9, d / 9);
  if (data.elevation) {
    const grid = data.elevation;
    groundHeight = (x, y) => sampleElevation(grid, x, y);
  }
  // The terrain mesh: the DEM sampled across the same extent the world grades, about
  // a 24 m grid, so the hills, creek valleys and lake beds are the real ones.
  const segX = Math.min(220, Math.max(60, Math.round(w / 24)));
  const segY = Math.min(220, Math.max(60, Math.round(d / 24)));
  const groundGeo = new THREE.PlaneGeometry(w, d, segX, segY);
  groundGeo.rotateX(-Math.PI / 2);
  const groundPos = groundGeo.attributes.position;
  for (let i = 0; i < groundPos.count; i++) {
    const lx = groundPos.getX(i);
    const lz = groundPos.getZ(i);
    groundPos.setY(i, groundHeight(cx + lx, cy - lz));
  }
  groundGeo.computeVertexNormals();
  const ground = new THREE.Mesh(groundGeo, new THREE.MeshStandardMaterial({
    map: grass, color: 0xffffff, roughness: 0.95,
  }));
  ground.position.set(cx, 0, -cy);
  ground.receiveShadow = true;
  scene.add(ground);

  // Building collision in map metres.
  town.roads = data.roads;
  town.water = data.water;
  town.buildings = buildings.map(rec => rec.pts);
  town.buildingBB = town.buildings.map(pts => {
    let minx = Infinity, maxx = -Infinity, miny = Infinity, maxy = -Infinity;
    for (const [x, y] of pts) {
      if (x < minx) minx = x;
      if (x > maxx) maxx = x;
      if (y < miny) miny = y;
      if (y > maxy) maxy = y;
    }
    return [minx, maxx, miny, maxy];
  });

  // Placement indexes: building footprints (guards) and road samples (frontages).
  const bGrid = new Grid(28);
  for (const bb of town.buildingBB) bGrid.add((bb[0] + bb[1]) / 2, (bb[2] + bb[3]) / 2, bb);
  const rGrid = new Grid(28);
  for (const r of data.roads) {
    const width = roadWidth(r);
    for (let i = 0; i < r.pts.length; i += 2) {
      rGrid.add(r.pts[i][0], r.pts[i][1], [r.pts[i][0], r.pts[i][1], width]);
    }
  }

  // Downtown: the storefront block, which seeds both the spawn and the shop fronts.
  const anchor = findDowntown(bGrid, data);
  town.spawn = anchor;
  const dc = anchor || { x: 0, y: 0 };
  const DOWNTOWN_R = 420;
  const downtownAt = (x, y) => Math.hypot(x - dc.x, y - dc.y) < DOWNTOWN_R;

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

  // Roads: sun-bleached asphalt, the faded double yellow, and downtown sidewalks.
  const roads = new Paint();
  const asphalt = new THREE.Color(MAT.asphalt);
  const asphaltWide = new THREE.Color(MAT.asphaltWide);
  const dashCol = new THREE.Color(MAT.dash);
  for (const r of data.roads) {
    const width = roadWidth(r);
    ribbon(roads, r.pts, width, width >= 9 ? asphaltWide : asphalt, 0.02);
    if (width >= 9) centreDashes(roads, r.pts, dashCol, 0.03);
    const mid = r.pts[(r.pts.length / 2) | 0];
    if (width >= 9 && mid && downtownAt(mid[0], mid[1])) {
      offsetRibbon(roads, r.pts, 1.9, width / 2 + 1.0, COL.sidewalk, 0.024);
      offsetRibbon(roads, r.pts, 1.9, -(width / 2 + 1.0), COL.sidewalk, 0.024);
    }
  }
  scene.add(roads.mesh(roadMat));

  const city = new Paint();
  const arch = new TileSet('trim_arch');
  const props = new Paint();
  // Gameplay extras (skate ledges and grind rails) are additions, not real
  // objects: they get their own paint buffer and their own mesh so the HUD can
  // switch them off without hiding benches, lights or mailboxes.
  const extras = new Paint();
  // A starter skate spot at the spawn block: two ledges and a rail on the road
  // side, as gameplay extras, so the very first run has something to grind in
  // sight. Skipped wherever a building footprint already fills the spot.
  if (anchor) {
    const fdx = Math.sin(anchor.h), fdy = Math.cos(anchor.h);
    const rdx = Math.cos(anchor.h), rdy = -Math.sin(anchor.h);
    let placed = 0;
    for (const along of [-16, -6, 6, 16]) {
      for (const side of [1, -1]) {
        if (placed >= 3) break;
        const x = anchor.x + fdx * along + rdx * 11.0 * side;
        const y = anchor.y + fdy * along + rdy * 11.0 * side;
        if (!clearOfBuildings(bGrid, x, y, 3.0)) continue;
        if (placed === 1) handrailProp(extras, x, y, anchor.h, 4.0);
        else ledgeProp(extras, x, y, anchor.h, 4.0);
        grindSpots.push({
          x, y, ang: anchor.h,
          dx: Math.cos(anchor.h), dy: Math.sin(anchor.h),
          len: 4.0, lift: 0.47,
        });
        placed += 1;
      }
    }
  }
  const trees = new Paint();
  const signSpots = [];
  const white = new THREE.Color('#ffffff');
  // Rogersville's walls: siding and brick houses, brick and concrete shops.
  const HOUSE_WALLS = ['siding_white', 'siding_gray', 'brick_tan', 'siding_white', 'brick_red'];
  const SHOP_WALLS = ['siding_white', 'siding_white', 'brick_tan'];
  let signIndex = 0;

  for (let i = 0; i < buildings.length; i++) {
    const rec = buildings[i];
    const biz = businessFor(rec.name);
    const pts = rec.pts;
    if (pts.length < 3) continue;
    let signed = 0, mx = 0, my = 0;
    for (let k = 0; k < pts.length; k++) {
      const a = pts[k], c = pts[(k + 1) % pts.length];
      signed += a[0] * c[1] - c[0] * a[1];
      mx += a[0];
      my += a[1];
    }
    signed /= 2;
    const area = Math.abs(signed);
    mx /= pts.length;
    my /= pts.length;
    let cls = kindClass(rec.kind, rec.name);
    // OSM types only 87 of these 1,518 buildings (the rest are "yes"), so where the tag is
    // silent the footprint and the frontage decide: sheds are small, the wide-road frontage
    // is the commercial strip, halls are large, everything else is a house.
    if (!rec.kind || rec.kind === 'yes' || rec.kind === 'roof') {
      const near = nearestRoadPoint(rGrid, mx, my, 45);
      const onStrip = near && near[2] >= 9 && near[3] < 45;
      if (onStrip && area > 120) cls = 'retail';
      else if (area > 900) cls = 'civic';
      else if (area < 55) cls = 'garage';
      else cls = 'house';
    }
    const downtown = downtownAt(mx, my);
    // Storeys: the OSM levels tag is the real building; otherwise the kind's own rule.
    const tagged = rec.levels > 0 && rec.levels < 8;
    let storeys = tagged ? Math.min(rec.levels, 4) : (downtown ? 1 : area > 700 ? 2 : 1);
    if (cls === 'garage') storeys = 1;
    const storeyH = (cls === 'civic' || cls === 'retail') ? 3.7 : 3.3;
    const eaveH = (cls === 'garage' ? 2.7 : cls === 'barn' ? 4.6
                    : cls === 'church' ? 5.6 : cls === 'industrial' ? 5.4
                    : storeys * storeyH) + ((i * 37) % 7) * 0.08;
    // Roof shape: what that kind of building has — shops flat, barns gabled, halls hipped.
    const roofKind = cls === 'garage' ? 'flat'
                   : (cls === 'barn' || cls === 'church') ? 'gable'
                   : cls === 'civic' ? 'hip'
                   : (cls === 'retail' || cls === 'industrial' || downtown) ? 'flat'
                   : (area > 45 && area < 900 ? 'gable' : 'hip');
    const gable = roofKind === 'gable';
    const topH = gable ? (cls === 'church' ? 4.4 : 3.4) : eaveH;
    const base = Math.min(0.55, topH * 0.13);
    const sgn = signed > 0 ? 1 : -1;
    const windows = cls !== 'garage' && cls !== 'industrial';
    const wallPaint = arch.paint(cls === 'barn' ? 'wood_deck'
                   : cls === 'industrial' ? 'concrete_wall'
                   : cls === 'garage' ? ((i % 2) ? 'concrete_wall' : 'siding_gray')
                   : cls === 'church' ? ((i % 2) ? 'siding_white' : 'brick_tan')
                   : cls === 'retail' ? SHOP_WALLS[i % SHOP_WALLS.length]
                   : HOUSE_WALLS[i % HOUSE_WALLS.length]);
    const plinthPaint = arch.paint('concrete_wall');
    const roofPaint = arch.paint((cls === 'barn' || cls === 'industrial') ? 'roof_metal'
                                 : (i % 3 === 0) ? 'roof_metal' : 'roof_shingle');
    // One ground height for the whole building, so its walls stay true on a slope.
    const g0 = groundHeight(mx, my);
    drapeOrigin = g0;

    // Brick, siding and concrete, tiled in metres; the plinth band is concrete.
    for (let k = 0; k < pts.length; k++) {
      const a = pts[k], c = pts[(k + 1) % pts.length];
      const len = Math.hypot(c[0] - a[0], c[1] - a[1]);
      if (len < 1e-3) continue;
      plinthPaint.quad(P(a[0], a[1], 0), P(c[0], c[1], 0),
                       P(c[0], c[1], base), P(a[0], a[1], base), white,
                       [0, 0], [len, 0], [len, base], [0, base]);
      wallPaint.quad(P(a[0], a[1], base), P(c[0], c[1], base),
                     P(c[0], c[1], topH), P(a[0], a[1], topH), white,
                     [0, base], [len, base], [len, topH], [0, topH]);
    }

    // A window grid on every facade; downtown keeps its ground floor for shops.
    let street = null;
    for (let k = 0; k < pts.length; k++) {
      const a = pts[k], c = pts[(k + 1) % pts.length];
      const ex = c[0] - a[0], ey = c[1] - a[1];
      const len = Math.hypot(ex, ey);
      if (len < 1.8) continue;
      const ux = ex / len, uy = ey / len;
      const nx = sgn * uy, ny = -sgn * ux;
      const bays = Math.max(1, Math.round(len / 3.4));
      const bayW = len / bays;

      if ((downtown || cls === 'retail') && area > 70) {
        const road = nearestRoadPoint(rGrid, (a[0] + c[0]) / 2, (a[1] + c[1]) / 2, 42);
        if (road && (!street || road[3] < street.gap)) {
          street = { a, c, ux, uy, nx, ny, len, bayW, bays, gap: road[3] };
        }
      }

      const first = downtown ? base + 2.9 : base + 1.0;
      for (let b = 0; b < bays; b++) {
        const t = (b + 0.5) / bays;
        const wx = a[0] + ex * t, wy = a[1] + ey * t;
        const half = Math.min(0.62, bayW * 0.27);
        for (let s = 0; s < storeys; s++) {
          const z0 = first + s * 3.3;
          if (!windows || z0 + 1.35 > topH - 0.25) continue;
          const lit = ((i * 31 + k * 17 + b * 7 + s * 3) % 11) === 0;
          facadeQuad(arch.paint('window_residential'), lit ? COL.lit : white,
                     wx, wy, ux, uy, nx, ny, 0.05, half, z0, z0 + 1.35,
                     0, 1, 0, 1);
        }
      }
    }

    // Storefront glass, awnings, a fascia sign and street furniture on the road side.
    if (street) {
      const a = street.a, c = street.c;
      const mid = [(a[0] + c[0]) / 2, (a[1] + c[1]) / 2];
      for (let b = 0; b < street.bays; b++) {
        const t = (b + 0.5) / street.bays;
        const wx = a[0] + (c[0] - a[0]) * t, wy = a[1] + (c[1] - a[1]) * t;
        const half = street.bayW * 0.4;
        facadeQuad(arch.paint('window_storefront'), white, wx, wy, street.ux, street.uy,
                   street.nx, street.ny, 0.05, half, base + 0.35, base + 2.7,
                   0, 1, 0, 1);
        // The white fascia band over the shop fronts (estimated from NAIP; photos pending).
        facadeQuad(arch.paint('siding_white'), white, wx, wy, street.ux, street.uy,
                   street.nx, street.ny, 0.05, half + 0.08, base + 2.74, base + 3.5,
                   0, 1, 0, 1);
        if (cls !== 'retail') {
          awning(city, COL.awning[i % COL.awning.length], wx, wy, street.ux, street.uy,
                 street.nx, street.ny, half, base + 2.95);
        }
      }
      // A named building gets its own board (the original name from
      // data/world/businesses.json); an unnamed shop gets a generic one.
      const board = biz ? biz.game : FASCIA_NAMES[signIndex++ % FASCIA_NAMES.length];
      signSpots.push({
        text: board,
        kind: biz ? biz.kind : 'default',
        x: mid[0] + street.nx * 0.09, y: mid[1] + street.ny * 0.09,
        ang: Math.atan2(street.ny, street.nx),
        w: Math.min(biz ? 4.4 : 3.2, street.len * (biz ? 0.72 : 0.55)),
        h: biz ? 0.7 : 0.62, z: base + 3.45 + g0,
      });
      if (rnd() < 0.34) {
        const ang = Math.atan2(street.uy, street.ux) + (sgn > 0 ? 0 : Math.PI);
        benchProp(props, mid[0] + street.nx * 2.3, mid[1] + street.ny * 2.3, ang);
      }
      if (rnd() < 0.16) {
        const sx = mid[0] + street.nx * 2.6, sy = mid[1] + street.ny * 2.6;
        const ang = Math.atan2(street.uy, street.ux);
        if (rnd() < 0.5) handrailProp(extras, sx, sy, ang, 4.0);
        else ledgeProp(extras, sx, sy, ang, 4.0);
        grindSpots.push({
          x: sx, y: sy, ang,
          dx: Math.cos(ang), dy: Math.sin(ang),
          len: 4.0, lift: 0.47,
        });
      }
    }

    if (roofKind === 'gable') {
      gableRoof(roofPaint, wallPaint, pts, topH, white, white);
    } else if (roofKind === 'hip') {
      hipRoof(roofPaint, pts, topH, white);
    } else {
      roofFan(roofPaint, pts, topH, white);
      for (let k = 0; k < pts.length; k++) {
        const a = pts[k], c = pts[(k + 1) % pts.length];
        const ex = c[0] - a[0], ey = c[1] - a[1];
        const len = Math.hypot(ex, ey);
        if (len < 1.8) continue;
        const nx = sgn * (ey / len), ny = -sgn * (ex / len);
        edgeBand(city, COL.cornice, a, c, nx, ny, 0.08, topH - 0.34, topH + 0.26);
      }
    }
    drapeOrigin = null;
  }
  scene.add(city.mesh(paintMat));
  arch.build();

  // --- the environment: trees along the roadsides, lights along the arterials and
  // street-name blades downtown, sparse and placed with the world's guards ---
  let streetSign = 0;
  for (const r of data.roads) {
    const width = roadWidth(r);
    if (r.pts.length < 2) continue;
    const cum = [0];
    for (let i = 1; i < r.pts.length; i++) {
      cum.push(cum[i - 1] + Math.hypot(r.pts[i][0] - r.pts[i - 1][0], r.pts[i][1] - r.pts[i - 1][1]));
    }
    const total = cum[cum.length - 1];
    if (total < 40) continue;
    const plant = width < 12;
    const lit = width >= 9;
    for (let along = 14; along < total; along += 30) {
      const p = pointAt(r.pts, cum, along);
      const q = pointAt(r.pts, cum, Math.min(total, along + 2));
      let dx = q[0] - p[0], dy = q[1] - p[1];
      const l = Math.hypot(dx, dy) || 1e-6;
      dx /= l;
      dy /= l;
      const nx = -dy, ny = dx;
      const side = ((along / 30) | 0) % 2 === 0 ? 1 : -1;

      if (plant) {
        if (rnd() < 0.34) continue;
        const off = width / 2 + 4.2 + rnd() * 6;
        const tx = p[0] + nx * off * side, ty = p[1] + ny * off * side;
        if (!clearOfBuildings(bGrid, tx, ty, 11)) continue;
        const s = 0.85 + rnd() * 0.55;
        const kind = rnd();
        if (kind < 0.45) cypressTree(trees, tx, ty, s, 0);
        else if (kind < 0.93) oakTree(trees, tx, ty, s, 0);
        else deadTree(trees, tx, ty, s, 0);
      } else if (lit) {
        const off = width / 2 + 1.5;
        streetLight(props, p[0] + nx * off * side, p[1] + ny * off * side,
                    Math.atan2(-nx * side, -ny * side), 6.5);
      }
    }

    const ends = [r.pts[0], r.pts[r.pts.length - 1]];
    const midRoad = [(ends[0][0] + ends[1][0]) / 2, (ends[0][1] + ends[1][1]) / 2];
    if (Math.hypot(midRoad[0] - dc.x, midRoad[1] - dc.y) < DOWNTOWN_R && total > 60) {
      for (let along = 30; along < total; along += 150) {
        if (rnd() < 0.45) continue;
        const p = pointAt(r.pts, cum, along);
        const q = pointAt(r.pts, cum, Math.min(total, along + 2));
        let dx = q[0] - p[0], dy = q[1] - p[1];
        const l = Math.hypot(dx, dy) || 1e-6;
        dx /= l;
        dy /= l;
        const side = rnd() < 0.5 ? 1 : -1;
        const off = width / 2 + 1.2;
        const sx = p[0] - dy * off * side, sy = p[1] + dx * off * side;
        const ang = Math.atan2(dx, dy);
        lbox(props, COL.steel, sx, sy, ang, 0, 0, 0, 0.06, 0.06, 2.3);
        signSpots.push({
          tex: STREET_SIGNS[streetSign++ % STREET_SIGNS.length],
          x: sx, y: sy, ang: ang + Math.PI / 2, w: 1.3, h: 0.34, z: 2.35,
        });
      }
    }
  }
  // The strip's frontage trees: the big broadleaf row along US-72 (SV yaw0 canopies).
  for (const r of data.roads) {
    if ((r.name || '').indexOf('72') < 0 || r.pts.length < 2) continue;
    const cum = [0];
    for (let i = 1; i < r.pts.length; i++) {
      cum.push(cum[i - 1] + Math.hypot(r.pts[i][0] - r.pts[i - 1][0], r.pts[i][1] - r.pts[i - 1][1]));
    }
    const total = cum[cum.length - 1];
    for (let along = 22; along < total; along += 34) {
      const p = pointAt(r.pts, cum, along);
      const q = pointAt(r.pts, cum, Math.min(total, along + 2));
      let dx = q[0] - p[0], dy = q[1] - p[1];
      const l = Math.hypot(dx, dy) || 1e-6;
      dx /= l;
      dy /= l;
      const side = (((along / 34) | 0) % 2) ? 1 : -1;
      const off = 17 / 2 + 3.5;
      const tx = p[0] - dy * off * side, ty = p[1] + dx * off * side;
      if (!clearOfBuildings(bGrid, tx, ty, 9)) continue;
      oakTree(trees, tx, ty, 1.5 + rnd() * 0.7, 0);
    }
  }
  scene.add(props.mesh(paintMat));
  extrasMesh = extras.mesh(paintMat);
  scene.add(extrasMesh);
  const treeMesh = trees.mesh(paintMat);
  treeMesh.castShadow = false;
  scene.add(treeMesh);
  addSigns(signSpots);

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
  // Only a board or a bike grinds and hops: switching clears any carry-over.
  if (type !== 'skate') grind = null;
  player.lift = 0;
  trick.air = 0;
  trick.airV = 0;
  trick.airTime = 0;
  trick.charge = 0;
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
  ArrowDown: 'brake', s: 'brake', S: 'brake',
  ' ': 'ollie',
};

window.addEventListener('keydown', e => {
  if (KEYS[e.key]) { input[KEYS[e.key]] = true; e.preventDefault(); }
  if (e.key === '1') setVeh('skate');
  if (e.key === '2') setVeh('bike');
  if (e.key === '3') setVeh('car');
  if (e.key === '4') setVeh('pickup');
  if (e.key === '5') setVeh('suv');
  if (e.key === 'p' || e.key === 'P' || e.key === 'Escape') {
    if (state.mode === 'play') pauseGame();
    else if (state.mode === 'paused') resumeGame();
  }
  if (e.key === 'r' || e.key === 'R') {
    if (state.mode === 'play' || state.mode === 'paused' || state.mode === 'over') {
      startRun(state.timed);
    }
  }
  if (e.key === 'Enter' && (state.mode === 'title' || state.mode === 'over')) {
    startRun(state.mode === 'title' ? true : state.timed);
  }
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
document.querySelectorAll('[data-cmp]').forEach(b => {
  b.addEventListener('click', () => compareSpot());
});
// The skate rails and ledges are gameplay extras, not real objects: this switch
// hides them, so the world can also be seen exactly as the data describes it.
document.querySelectorAll('[data-extra]').forEach(b => {
  b.addEventListener('click', () => {
    if (!extrasMesh) return;
    extrasMesh.visible = !extrasMesh.visible;
    b.classList.toggle('on', extrasMesh.visible);
  });
});

// The run: Play, free skate, pause, restart, and the end screen.
const onClick = (id, fn) => {
  const el = document.getElementById(id);
  if (el) el.addEventListener('click', fn);
};
onClick('play-btn', () => startRun(true));
onClick('free-btn', () => startRun(false));
onClick('resume-btn', () => resumeGame());
onClick('restart-btn', () => startRun(state.timed));
onClick('again-btn', () => startRun(true));
onClick('over-free-btn', () => startRun(false));
if (pauseBtn) pauseBtn.addEventListener('click', () => {
  if (state.mode === 'play') pauseGame();
  else if (state.mode === 'paused') resumeGame();
});
// Leaving the app pauses the run: the clock never runs off screen.
document.addEventListener('visibilitychange', () => {
  if (document.hidden && state.mode === 'play') pauseGame();
});

// Drag to look round the player, wheel to zoom.
const camLook = { yaw: 0, pitch: 0.12, zoom: 1 };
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

// ------------------------------------------------------------- the run -----

function formatTime(seconds) {
  const s = Math.max(0, Math.ceil(seconds));
  const m = Math.floor(s / 60);
  return m + ':' + String(s % 60).padStart(2, '0');
}

function toast(text, seconds) {
  toastEl.textContent = text;
  toastEl.style.opacity = '1';
  state.messageTimer = seconds || 1.7;
}

function comboMult() {
  return Math.min(8, 1 + Math.floor(state.combo / 2));
}

function scoreTick(points) {
  state.score += points * comboMult();
}

function award(points, label) {
  const mult = comboMult();
  const total = Math.round(points * mult);
  state.score += total;
  state.combo += 1;
  state.comboTimer = 4.0;
  toast(label + '  +' + total + (mult > 1 ? '  x' + mult : ''));
  sound('point');
}

function bail() {
  state.combo = 0;
  state.comboTimer = 0;
  state.score = Math.max(0, state.score - 25);
  grind = null;
  player.v = 0;
  player.lift = 0;
  anim.bail = 1;
  anim.land = 0;
  toast('Bail!  combo lost', 1.8);
  sound('bail');
}

function landTrick() {
  const air = trick.airTime;
  const spin = Math.abs(trick.spin) * 180 / Math.PI;
  trick.air = 0;
  trick.airV = 0;
  trick.airTime = 0;
  trick.spin = 0;
  trick.charge = 0;
  anim.land = 1;
  if (air < 0.16) return;
  const spins = Math.round(spin / 180) * 180;
  const name = spins >= 720 ? '720 ollie' : spins >= 360 ? '360 ollie'
             : spins >= 180 ? '180 ollie' : 'Ollie';
  award(30 + air * 70 + spins * 0.45, name);
  sound('land');
}

function updateHud() {
  hudVeh.textContent = VEH[player.type].name;
  hudSpeed.textContent = Math.round(player.v * 2.237) + ' mph';
  hudScore.textContent = Math.round(state.score).toLocaleString();
  hudTime.textContent = state.timed ? formatTime(state.time) : 'free';
  hudTime.classList.toggle('low', state.timed && state.time <= 10 && state.mode === 'play');
  const mult = comboMult();
  hudCombo.textContent = state.combo > 0 ? 'x' + mult : '';
  hudCombo.style.opacity = state.combo > 0 ? '1' : '0';

  // Point at the nearest rail or ledge while playing: that is where the points are.
  let near = null;
  let nearD = Infinity;
  if (state.mode === 'play' && player.type === 'skate') {
    for (const spot of grindSpots) {
      const d = Math.hypot(spot.x - player.x, spot.y - player.y);
      if (d < nearD) { nearD = d; near = spot; }
    }
  }
  if (near) {
    let rel = Math.atan2(near.x - player.x, near.y - player.y) - player.h;
    while (rel > Math.PI) rel -= Math.PI * 2;
    while (rel < -Math.PI) rel += Math.PI * 2;
    spotArrow.style.transform = 'rotate(' + (rel * 180 / Math.PI).toFixed(0) + 'deg)';
    spotDist.textContent = Math.round(nearD) + ' m to a ledge';
    spotHint.style.opacity = '1';
  } else {
    spotHint.style.opacity = '0';
  }
}

function tickUi(dt) {
  if (state.messageTimer > 0) {
    state.messageTimer -= dt;
    if (state.messageTimer <= 0) toastEl.style.opacity = '0';
  }
  rollSound(state.mode === 'play' ? player.v : 0);
}

let audio = null;

// Sound is a bonus, never a requirement: every call is guarded, and the audio
// context is created on the Play tap so iOS lets it run.
function initAudio() {
  try {
    if (audio) {
      if (audio.ctx.state === 'suspended') audio.ctx.resume();
      return;
    }
    const Ctx = window.AudioContext || window.webkitAudioContext;
    if (!Ctx) return;
    const ctx = new Ctx();
    const buffer = ctx.createBuffer(1, Math.floor(ctx.sampleRate * 0.5), ctx.sampleRate);
    const data = buffer.getChannelData(0);
    for (let i = 0; i < data.length; i++) data[i] = Math.random() * 2 - 1;
    const src = ctx.createBufferSource();
    src.buffer = buffer;
    src.loop = true;
    const filter = ctx.createBiquadFilter();
    filter.type = 'lowpass';
    filter.frequency.value = 420;
    const gain = ctx.createGain();
    gain.gain.value = 0;
    src.connect(filter);
    filter.connect(gain);
    gain.connect(ctx.destination);
    src.start();
    audio = { ctx, gain };
  } catch (e) {
    audio = null;
  }
}

function rollSound(speed) {
  if (!audio) return;
  try {
    const want = clamp(Math.abs(speed) / 8, 0, 1) * 0.06;
    audio.gain.gain.setTargetAtTime(want, audio.ctx.currentTime, 0.12);
  } catch (e) {
    // silent
  }
}

function sound(kind) {
  if (!audio) return;
  try {
    const ctx = audio.ctx;
    let at = ctx.currentTime;
    const notes = {
      point: [[880, 0.09], [1320, 0.07]],
      land: [[520, 0.08], [780, 0.1]],
      ollie: [[300, 0.06]],
      grind: [[1200, 0.04], [900, 0.05]],
      bail: [[110, 0.22], [70, 0.3]],
      start: [[520, 0.08], [660, 0.09], [880, 0.12]],
      pause: [[440, 0.06]],
      end: [[660, 0.12], [520, 0.16], [392, 0.24]],
    }[kind];
    if (!notes) return;
    for (const [hz, dur] of notes) {
      const osc = ctx.createOscillator();
      const gain = ctx.createGain();
      osc.type = kind === 'bail' ? 'sawtooth' : 'triangle';
      osc.frequency.value = hz;
      gain.gain.setValueAtTime(0.0001, at);
      gain.gain.exponentialRampToValueAtTime(kind === 'bail' ? 0.09 : 0.05, at + 0.01);
      gain.gain.exponentialRampToValueAtTime(0.0001, at + dur);
      osc.connect(gain);
      gain.connect(ctx.destination);
      osc.start(at);
      osc.stop(at + dur + 0.02);
      at += dur * 0.85;
    }
  } catch (e) {
    // audio is a bonus: never let it break the run
  }
}

function startRun(timed) {
  if (state.mode === 'loading') return;
  if (state.mode === 'play' || state.mode === 'paused' || state.mode === 'over') rememberBest();
  initAudio();
  state.mode = 'play';
  state.timed = timed !== false;
  state.time = RUN_SECONDS;
  state.score = 0;
  state.combo = 0;
  state.comboTimer = 0;
  state.spots = new Set();
  state.messageTimer = 0;
  grind = null;
  trick.air = 0;
  trick.airV = 0;
  trick.airTime = 0;
  trick.spin = 0;
  trick.charge = 0;
  player.lift = 0;
  player.v = 0;
  placePlayer();
  leaveCompare();
  titleScreen.classList.remove('open');
  pauseScreen.classList.remove('open');
  overScreen.classList.remove('open');
  pauseBtn.hidden = false;
  setVeh('skate');
  updateHud();
  if (titleBest) titleBest.textContent = Math.round(state.best).toLocaleString();
  if (hint) {
    hint.textContent = state.timed
      ? 'Space to ollie, ride the storefront ledges to grind, P to pause'
      : 'Free skate: no clock. P pauses.';
    hint.style.opacity = '0.85';
    setTimeout(() => { if (hint) hint.style.opacity = '0'; }, 7000);
  }
  toast(state.timed ? 'Two minutes: go!' : 'Free skate: go!', 1.8);
  sound('start');
}

function pauseGame() {
  if (state.mode !== 'play') return;
  rememberBest();
  state.mode = 'paused';
  pauseScreen.classList.add('open');
  pauseBtn.hidden = true;
  sound('pause');
}

function resumeGame() {
  if (state.mode !== 'paused') return;
  leaveCompare();
  state.mode = 'play';
  pauseScreen.classList.remove('open');
  pauseBtn.hidden = false;
}

function finishRun() {
  if (state.mode === 'over') return;
  state.mode = 'over';
  grind = null;
  player.v = 0;
  player.lift = 0;
  const score = Math.round(state.score);
  const record = score > state.best;
  if (record) {
    state.best = score;
    saveBest();
  }
  overTitle.textContent = score >= RUN_TARGET ? 'Session made!' : 'Run over';
  overLine.textContent = record ? 'New best score.'
    : score >= RUN_TARGET ? 'That is the town session.'
    : 'Grind the ledges and spin the ollies for more.';
  overScore.textContent = score.toLocaleString();
  overBest.textContent = Math.round(state.best).toLocaleString();
  overSpots.textContent = String(state.spots.size);
  overScreen.classList.add('open');
  pauseBtn.hidden = true;
  if (titleBest) titleBest.textContent = Math.round(state.best).toLocaleString();
  sound('end');
}

function update(dt) {
  if (state.mode !== 'play') {
    player.v = 0;
    return;
  }
  state.frames += 1;

  if (state.comboTimer > 0) {
    state.comboTimer -= dt;
    if (state.comboTimer <= 0) state.combo = 0;
  }
  if (state.timed) {
    state.time -= dt;
    if (state.time <= 0) {
      state.time = 0;
      finishRun();
      return;
    }
  }

  const V = VEH[player.type];
  if (input.gas || input.brake || input.left || input.right) leaveCompare();

  // The ground is the real DEM, so the hills push and pull: sample the grade
  // 2 m either side of the rider and let gravity do the rest.
  const fx0 = Math.sin(player.h), fy0 = Math.cos(player.h);
  const ahead = groundHeight(player.x + fx0 * 2.0, player.y + fy0 * 2.0);
  const behind = groundHeight(player.x - fx0 * 2.0, player.y - fy0 * 2.0);
  const grade = (ahead - behind) / 4.0;

  if (input.gas) player.v += V.accel * dt;
  if (input.brake) player.v -= V.brake * dt;
  player.v -= V.drag * player.v * dt;
  if (trick.air <= 0.0001) player.v -= 9.81 * grade * 0.85 * dt;
  player.v = clamp(player.v, 0, V.maxV * 1.25);

  const steer = (input.right ? 1 : 0) - (input.left ? 1 : 0);
  const grounded = trick.air <= 0.0001;
  // A skateboard and a bike turn with the rider; a car turns less at speed.
  // Carving scrubs a little speed off the tyres.
  const isCar = player.type === 'car' || player.type === 'pickup' || player.type === 'suv';
  const turnRate = V.turn * Math.min(1, player.v / 3.2)
    * (isCar ? 1.15 - 0.45 * Math.min(1, player.v / V.maxV) : 1);
  player.h += steer * turnRate * dt;
  if (steer !== 0 && grounded && player.v > 1.0) {
    player.v *= 1 - Math.abs(steer) * 0.09 * Math.min(1, player.v / 5) * dt;
  }
  if (!grounded) {
    // No wheels on the ground: the whole rider spins, and the spin is scored.
    player.h += steer * 2.2 * dt;
    trick.spin += steer * 2.2 * dt;
  }

  // Ollie: hold to charge, release to pop. A quick tap still clears the pavement.
  const held = input.ollie;
  const released = !held && ollieWas;
  ollieWas = held;
  const canOllie = player.type === 'skate' || player.type === 'bike';
  if (held && grounded && !grind && canOllie) {
    trick.charge = Math.min(0.4, trick.charge + dt);
  }
  if (released && grounded && !grind && canOllie && trick.charge > 0 && player.v > 0.3) {
    trick.airV = 2.6 + 3.6 * (trick.charge / 0.4);
    trick.air = 0.001;
    trick.airTime = 0;
    trick.spin = 0;
    sound('ollie');
  }
  if (!held && grounded) trick.charge = 0;
  if (!grounded) {
    trick.air += trick.airV * dt;
    trick.airV -= 9.81 * dt;
    trick.airTime += dt;
    if (trick.air <= 0) landTrick();
  }

  const fx = Math.sin(player.h), fy = Math.cos(player.h);
  player.x += fx * player.v * dt;
  player.y += fy * player.v * dt;

  // Stay inside the town: past the data there is only backdrop, so the run keeps
  // its wheels on Rogersville instead of skating into an empty hillside.
  if (town.bounds) {
    const pad = 120;
    const nx = clamp(player.x, town.bounds.minx - pad, town.bounds.maxx + pad);
    const ny = clamp(player.y, town.bounds.miny - pad, town.bounds.maxy + pad);
    if (nx !== player.x || ny !== player.y) player.v *= 0.7;
    player.x = nx;
    player.y = ny;
  }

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
  if (hitAny) {
    if (!grind && player.v > 4.2) bail();
    player.v *= 0.5;
  }

  // Grinding: on the skateboard, near a rail or ledge, moving along it.
  if (player.type === 'skate' && !grind && trick.air <= 0.0001 && player.v > 2.0) {
    for (let i = 0; i < grindSpots.length; i++) {
      const spot = grindSpots[i];
      const relx = player.x - spot.x, rely = player.y - spot.y;
      const along = relx * spot.dx + rely * spot.dy;
      const across = -relx * spot.dy + rely * spot.dx;
      if (Math.abs(across) > 0.9) continue;
      if (Math.abs(along) > spot.len / 2 - 0.3) continue;
      const alongV = player.v * (fx * spot.dx + fy * spot.dy);
      if (Math.abs(alongV) < 1.4) continue;
      grind = { spot, along, alongV: Math.sign(alongV) || 1, timer: 0 };
      state.spots.add(i);
      toast('Grind!', 1.1);
      sound('grind');
      break;
    }
  }
  if (grind) {
    grind.timer += dt;
    grind.along += grind.alongV * player.v * dt;
    const spot = grind.spot;
    if (Math.abs(grind.along) > spot.len / 2 - 0.25 || player.v < 1.4) {
      state.score += Math.round(10 + grind.timer * 20);
      if (grind.timer > 0.6) {
        state.combo += 1;
        state.comboTimer = 3.0;
      }
      grind = null;
      player.lift = 0;
    } else {
      player.x = spot.x + spot.dx * grind.along;
      player.y = spot.y + spot.dy * grind.along;
      player.h = Math.atan2(spot.dx * grind.alongV, spot.dy * grind.alongV);
      player.lift = spot.lift;
      scoreTick(16 * dt);
      state.comboTimer = Math.max(state.comboTimer, 1.2);
      if (grind.timer > 1.2 && grind.timer % 1.2 < dt) state.combo += 1;
    }
  } else {
    player.lift = Math.max(0, player.lift - dt * 4);
  }

  player.z = groundHeight(player.x, player.y);

  const rig = rigs[player.type];
  rig.root.position.set(player.x, player.z + player.lift + trick.air, -player.y);
  rig.root.rotation.y = Math.PI / 2 - player.h;
  // Sit the whole rig on the slope it stands on. One height sample under the
  // middle left a 5.9 m pickup standing level half-buried in a hill and floating
  // at the crest; sampling the four corners and pitching and rolling to them
  // puts every wheel on the surface. Pitch is about the lateral axis (three Z),
  // roll about the forward axis (three X), in that order with yaw outermost.
  rig.root.rotation.order = 'YXZ';
  {
    const half = Math.max(0.4, V.len / 2);
    const across = Math.max(0.25, V.w / 2);
    const rx = Math.cos(player.h), ry = -Math.sin(player.h);
    const hF = groundHeight(player.x + fx * half, player.y + fy * half);
    const hB = groundHeight(player.x - fx * half, player.y - fy * half);
    const hR = groundHeight(player.x + rx * across, player.y + ry * across);
    const hL = groundHeight(player.x - rx * across, player.y - ry * across);
    // Ground contact holds the rig on the surface even when it is airborne only
    // by a hop, so the grade blend fades out while the wheels are off the road.
    const contact = Math.max(0, 1 - (player.lift + trick.air) / 0.25);
    rig.root.rotation.z = lerp(rig.root.rotation.z,
      Math.atan2(hF - hB, half * 2) * contact, 1 - Math.exp(-dt * 9));
    rig.root.rotation.x = lerp(rig.root.rotation.x,
      -Math.atan2(hR - hL, across * 2) * contact, 1 - Math.exp(-dt * 9));
  }
  const speed01 = Math.min(1, player.v / Math.max(1, V.maxV));
  const isCarRig = player.type === 'car' || player.type === 'pickup' || player.type === 'suv';
  const lean = steer * Math.min(1, player.v / 4) * (isCarRig ? 0.05 : 0.2);

  // The character's own state, damped so no pose ever snaps: push cycle,
  // loaded crouch, airborne tuck and steer.
  const approach = (v, target, k) => lerp(v, target, 1 - Math.exp(-k * dt));
  anim.steer = approach(anim.steer, steer, 6);
  anim.crouch = approach(anim.crouch, trick.charge / 0.4, 10);
  anim.air = approach(anim.air, trick.air > 0.02 ? 1 : 0, 8);
  const pushing = !isCarRig && grounded && !grind && (input.gas || player.v > 1.2);
  anim.push = approach(anim.push, pushing ? 1 : 0, 4);
  anim.land = approach(anim.land, 0, 5);
  anim.bail = approach(anim.bail, 0, 3.5);
  anim.grind = approach(anim.grind, grind ? 1 : 0, 8);
  anim.t += dt;
  anim.phase = (anim.phase + dt * (0.5 + Math.min(1.6, player.v * 0.22))) % 1;
  // The bike's feet follow the cranks the drivetrain actually turns, so a
  // planted foot never drifts off its pedal.
  if (rig.cranks) anim.crank = rig.cranks.rotation.z;

  if (rig.deck) {
    // Skateboard: the deck rolls into the carve (about the forward axis) and
    // pitches nose-up on the pop (about the lateral axis). These two were the
    // wrong way round, so a carve pitched the nose and an ollie rolled the deck.
    //
    // The sign: the rig's local +X is forward and +Z is the rider's right, so a
    // positive X rotation drops the right side. Steering right increases the
    // heading toward that same right, and a board carves by leaning INTO the
    // turn, so the roll has the same sign as the steer.
    const roll = steer * 0.26 * Math.min(1, player.v / 5) * (grounded ? 1 : 0.4);
    rig.deck.rotation.x = lerp(rig.deck.rotation.x, roll, 1 - Math.exp(-dt * 9));
    // A pop lifts the nose: positive Z rotation raises local +X toward +Y.
    const pitch = trick.air > 0.02 ? 0.20 * clamp(trick.airV / 4, -1, 1) : 0;
    rig.deck.rotation.z = lerp(rig.deck.rotation.z, pitch, 1 - Math.exp(-dt * 8));
    rig.lean.rotation.x = lerp(rig.lean.rotation.x, lean, 1 - Math.exp(-dt * 6));
    animateRider(rig.rider, 'skate', anim);
  } else if (rig.cranks) {
    // Bicycle: cranks turn with the drivetrain, the rider leans and turns the bars.
    rig.lean.rotation.x = lerp(rig.lean.rotation.x, lean, 1 - Math.exp(-dt * 6));
    const cadence = Math.max(player.v, input.gas ? 1.6 : 0) / 0.34;
    rig.cranks.rotation.z -= cadence * dt * 0.6;
    animateRider(rig.rider, 'bike', anim);
  } else {
    // Cars: steer the front wheels, roll the body, pitch the nose on the
    // throttle and the brakes, and light the brake lenses only when braking.
    // The body rolls about the forward axis (three X) and pitches about the
    // lateral one (three Z); these were the wrong way round, so a corner made
    // the car dive and a braking car leaned onto two wheels.
    const steerAngle = steer * (0.45 - 0.18 * speed01);
    for (const w of rig.steerWheels) {
      w.group.rotation.y = lerp(w.group.rotation.y, steerAngle, 1 - Math.exp(-dt * 10));
    }
    // Body roll: a car leans OUT of a corner, so a right turn (steer > 0) lifts
    // the right side, which is a negative X rotation. Nose pitch: positive Z
    // lifts the nose, so the throttle squats the tail and raises the nose while
    // the brakes dive it. Both signs were inverted before, so the car leaned
    // into corners like a motorcycle and dipped its nose when accelerating.
    rig.lean.rotation.x = lerp(rig.lean.rotation.x, -steer * 0.05 * speed01,
                               1 - Math.exp(-dt * 6));
    const pitch = (input.gas ? 0.022 : 0) + (input.brake && player.v > 0.4 ? -0.030 : 0);
    rig.lean.rotation.z = lerp(rig.lean.rotation.z, pitch, 1 - Math.exp(-dt * 8));
    const braking = input.brake && player.v > 0.3;
    for (const lens of rig.brakeLights) lens.visible = braking;
  }

  for (const w of rig.wheels) w.group.rotation.z -= (player.v / w.radius) * dt;
}

const camPos = new THREE.Vector3();
const camTarget = new THREE.Vector3();
let camReady = false;

function updateCamera(dt) {
  if (compare.active) {
    const spot = compare.spot;
    const h = spot.yaw * Math.PI / 180;
    const fx = Math.sin(h), fz = -Math.cos(h);
    const gy = groundHeight(spot.x, spot.y);
    camera.position.set(spot.x, gy + EYE_HEIGHT_M, -spot.y);
    camera.lookAt(spot.x + fx * 10, gy + EYE_HEIGHT_M - 0.15, -spot.y + fz * 10);
    sky.position.copy(camera.position);
    sun.position.set(spot.x + SUN_OFFSET.x, SUN_OFFSET.y, -spot.y + SUN_OFFSET.z);
    sun.target.position.set(spot.x, 0, -spot.y);
    sun.target.updateMatrixWorld();
    return;
  }
  const V = VEH[player.type];
  const dist = V.cam * camLook.zoom;
  const h = player.h + camLook.yaw;
  const fx = Math.sin(h), fz = -Math.cos(h);
  const px = player.x, pz = -player.y;

  const back = dist * (1 - camLook.pitch * 0.3);
  const up = 0.85 + dist * (0.2 + camLook.pitch * 0.6);
  const base = player.z + player.lift + trick.air;
  const wantPos = [px - fx * back, base + Math.max(0.65, up), pz - fz * back];
  const fhx = Math.sin(player.h), fhz = -Math.cos(player.h);
  const wantLook = [px + fhx * dist * 0.35, base + 1.05, pz + fhz * dist * 0.35];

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

// Start downtown, in the street, facing along it; fall back to the widest road nearest
// the OSM origin if the data has no downtown block.
function placePlayer() {
  if (town.spawn) {
    player.x = town.spawn.x;
    player.y = town.spawn.y;
    player.h = town.spawn.h;
    player.z = groundHeight(player.x, player.y);
    return;
  }
  let best = null;
  let bd = Infinity;
  for (const r of town.roads) {
    const width = roadWidth(r);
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
  player.z = groundHeight(player.x, player.y);
}

let last = 0;
function frame(t) {
  const dt = Math.min(0.05, (t - (last || t)) / 1000);
  last = t;
  try {
    update(dt);
    updateCamera(dt);
    updateHud();
    tickUi(dt);
    renderer.render(scene, camera);
  } catch (err) {
    hudVeh.textContent = 'Game error: ' + err.message;
    throw err;
  }
  requestAnimationFrame(frame);
}

hudVeh.textContent = 'Building the town…';
hudSpeed.textContent = '';
hudScore.textContent = '0';
hudTime.textContent = formatTime(RUN_SECONDS);

fetch('town.json')
  .then(r => { if (!r.ok) throw new Error('HTTP ' + r.status); return r.json(); })
  .then(data => {
    buildWorld(data);
    placePlayer();
    setVeh('skate');
    // Pose both riders once before anything is drawn. Until now the joints sit
    // in their unposed build directions, so the first frame (and the title
    // screen behind the panel) showed a rider with straight, splayed limbs.
    // Every joint is driven by animateRider, so an idle state is all it takes.
    animateRider(rigs.skate.rider, 'skate', anim);
    animateRider(rigs.bike.rider, 'bike', anim);
    state.best = loadBest();
    state.mode = 'title';
    if (titleBest) titleBest.textContent = Math.round(state.best).toLocaleString();
    updateHud();
    loadCars().then(() => {
      placeCars();
    }).catch(err => {
      hudSpeed.textContent = 'Cars: ' + err.message;
    });
    requestAnimationFrame(frame);
    if (hint) setTimeout(() => { hint.style.opacity = '0'; }, 9000);
  })
  .catch(err => {
    hudVeh.textContent = 'Could not load the town map: ' + err.message;
  });
