// The west entrance to Rogersville, at the town limit on US-72.
//
// Survival start set piece: a weathered town sign on the south shoulder, a
// quarantine barricade across the highway with one skate-sized gap, a burned
// car, and a BRIDGE OUT board at the Weaver Branch crossing.
//
// All art is procedural and original: no brand marks, no copied signs, no
// downloaded textures. Each set piece keeps its own compact group so a new
// model from models/ can replace just that piece; the old piece is hidden,
// never rebuilt, when a new model is present.
//
// Map frame: x east, y north, metres. three frame: x east, y up, z south
// (world z = -map y). groundHeight(x, y) returns the ground height.

import * as THREE from 'three';
import { collapseStaticClone } from './static_batch.js';

export const ENTRANCE = {
  // Scene frame, not the UTM project frame. The road at the west town limit
  // runs through (1500, -2405); the sign stands on the south shoulder.
  x: 1500, y: -2405, h: 1.885,
  signX: 1536, signY: -2430,
  // BRIDGE OUT board on the south shoulder before the Weaver Branch
  // crossing (US-72 centreline crosses the creek at about 1685.6, -2462.8).
  // Water lane: was (1683, -2470), 0.6 m from the mapped creek centreline —
  // inside the channel once Weaver Branch has real geometry. (1677, -2470)
  // is 4.8 m clear of the centreline (6 m channel + bank) and still reads
  // before the crossing from the west spawn.
  bridgeX: 1677.0, bridgeY: -2470.0,
  barricadeX: 1540,
};

const MAT = {
  post: '#2d4636',
  board: '#8a6a45',
  concrete: '#b3afa4',
  burnt: '#22211f',
  steel: '#4a4b48',
  rust: '#7a4a2e',
};

const WEATHER = '#e6ddc2';
const INK = '#20352a';
const INK_LIGHT = '#5b3b2a';

function canvasTex(lines, width, height) {
  const c = document.createElement('canvas');
  c.width = width;
  c.height = height;
  const g = c.getContext('2d');
  // Aged board.
  g.fillStyle = WEATHER;
  g.fillRect(0, 0, width, height);
  for (let i = 0; i < 90; i++) {
    const x = Math.random() * width;
    const y = Math.random() * height;
    const r = 8 + Math.random() * 46;
    g.fillStyle = 'rgba(90,70,40,' + (0.02 + Math.random() * 0.05).toFixed(3) + ')';
    g.beginPath();
    g.arc(x, y, r, 0, Math.PI * 2);
    g.fill();
  }
  // Rust runs from the top bolts.
  for (let i = 0; i < 7; i++) {
    const x = 40 + Math.random() * (width - 80);
    const len = 40 + Math.random() * height * 0.8;
    const grad = g.createLinearGradient(0, 0, 0, len);
    grad.addColorStop(0, 'rgba(110,55,30,0.38)');
    grad.addColorStop(1, 'rgba(110,55,30,0)');
    g.fillStyle = grad;
    g.fillRect(x, 0, 2 + Math.random() * 5, len);
  }
  // Painted border.
  g.strokeStyle = INK;
  g.lineWidth = 10;
  g.strokeRect(16, 16, width - 32, height - 32);
  g.strokeStyle = 'rgba(32,53,42,0.45)';
  g.lineWidth = 3;
  g.strokeRect(28, 28, width - 56, height - 56);

  g.textAlign = 'center';
  g.textBaseline = 'middle';
  for (const line of lines) {
    g.fillStyle = line.colour || INK;
    g.font = line.font;
    if (line.spacing && 'letterSpacing' in g) g.letterSpacing = line.spacing;
    g.fillText(line.text, width / 2, height * line.y);
  }
  if ('letterSpacing' in g) g.letterSpacing = '0px';

  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = 4;
  return tex;
}

function mergeGeometries(geos) {
  let count = 0;
  for (const g of geos) count += g.index ? g.index.count : g.attributes.position.count;
  const pos = new Float32Array(count * 3);
  const nor = new Float32Array(count * 3);
  let o = 0;
  for (const g of geos) {
    const src = g.index ? g.toNonIndexed() : g;
    const p = src.attributes.position.array;
    const n = src.attributes.normal.array;
    pos.set(p, o * 3);
    nor.set(n, o * 3);
    o += src.attributes.position.count;
    if (src !== g) src.dispose();
    g.dispose();
  }
  const out = new THREE.BufferGeometry();
  out.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  out.setAttribute('normal', new THREE.BufferAttribute(nor, 3));
  out.computeBoundingSphere();
  return out;
}

// One merged mesh per flat colour.
class Batch {
  constructor(colour, opts) {
    this.colour = colour;
    this.geos = [];
    this.opts = opts || {};
  }
  box(cx, cy, cz, sx, sy, sz, rotY) {
    const g = new THREE.BoxGeometry(sx, sy, sz);
    if (rotY) g.rotateY(rotY);
    g.translate(cx, cy, cz);
    this.geos.push(g);
    return this;
  }
  cylinder(cx, cy, cz, radius, height, seg, axis) {
    const g = new THREE.CylinderGeometry(radius, radius, height, seg || 10);
    if (axis === 'x') g.rotateZ(Math.PI / 2);
    else if (axis === 'z') g.rotateX(Math.PI / 2);
    g.translate(cx, cy, cz);
    this.geos.push(g);
    return this;
  }
  build() {
    if (!this.geos.length) return null;
    const mat = new THREE.MeshStandardMaterial({
      color: new THREE.Color(this.colour),
      roughness: this.opts.roughness === undefined ? 0.92 : this.opts.roughness,
      metalness: this.opts.metalness || 0.04,
    });
    const mesh = new THREE.Mesh(mergeGeometries(this.geos), mat);
    mesh.castShadow = this.opts.shadow !== false;
    mesh.receiveShadow = true;
    return mesh;
  }
}

function ground(groundHeight, x, y) {
  const z = groundHeight ? groundHeight(x, y) : 0;
  return Number.isFinite(z) ? z : 0;
}

function boxCollider(x, y, hx, hy) {
  return {
    pts: [
      [x - hx, y - hy], [x + hx, y - hy],
      [x + hx, y + hy], [x - hx, y + hy],
    ],
  };
}

// One entrance set piece: old procedural meshes in their own group, plus the
// new GLB clone from models/ when present. `models` is keyed by canonical id
// (prop-town-sign, prop-quarantine-barricade, prop-burned-car,
// prop-bridge-out-board) and holds already-loaded THREE scenes. Old and new
// share the same anchors; old geometry is hidden, never rebuilt, when a model
// is used. Colliders are untouched.
export function createEntrance({ scene, groundHeight, models }) {
  const group = new THREE.Group();
  group.name = 'rogersville-entrance';
  const colliders = [];
  const groundPieces = []; // { object, x, y, baseY }: pieces re-seated when ground changes
  const gz = groundHeight || (() => 0);
  const modelTemplates = models || {};

  function addProp(name, id, oldGroup, x, baseY, z, yaw) {
    const piece = new THREE.Group();
    piece.name = 'entrance-' + name;
    oldGroup.visible = false; // pruned: old procedural prop never shows
    piece.add(oldGroup);
    const tpl = modelTemplates[id];
    if (tpl && typeof tpl.clone === 'function') {
      oldGroup.visible = false;
      const holder = new THREE.Group();
      holder.name = 'entrance-model-' + id;
      const inst = collapseStaticClone(tpl.clone(true));
      inst.traverse(o => {
        if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; }
      });
      holder.add(inst);
      holder.position.set(x, baseY, z);
      holder.rotation.y = yaw;
      piece.add(holder);
    }
    group.add(piece);
    groundPieces.push({ object: piece, x, y: -z, baseY });
    return piece;
  }
  function addBatch(batch, target) {
    const mesh = batch.build();
    if (mesh) target.add(mesh);
  }
  function countVisibleMeshes(root) {
    let n = 0;
    const walk = o => {
      if (!o.visible) return;
      if (o.isMesh) { n += 1; return; }
      for (const c of o.children) walk(c);
    };
    walk(root);
    return n;
  }

  // ---- town sign -----------------------------------------------------------
  const sx = ENTRANCE.signX, sy = ENTRANCE.signY;
  const signZ = -sy;
  const baseZ = ground(gz, sx, sy);
  const signOld = new THREE.Group();
  signOld.name = 'old-town-sign';
  const signTex = canvasTex([
    { text: 'TOWN LIMIT', y: 0.14, font: '600 34px Georgia, serif', spacing: '10px', colour: INK_LIGHT },
    { text: 'ROGERSVILLE', y: 0.44, font: '700 116px Georgia, serif', spacing: '2px' },
    { text: 'NO FUEL \u00b7 NO POWER \u00b7 NO HELP', y: 0.77, font: '600 30px Georgia, serif', spacing: '4px', colour: INK_LIGHT },
  ], 1024, 320);
  const boardMat = new THREE.MeshStandardMaterial({ map: signTex, roughness: 0.86, metalness: 0 });
  const board = new THREE.Mesh(new THREE.PlaneGeometry(4.6, 1.4), boardMat);
  board.position.set(sx - 0.06, baseZ + 1.9, signZ);
  board.rotation.y = -Math.PI / 2; // face west, readable from the spawn
  board.castShadow = true;
  board.receiveShadow = true;
  signOld.add(board);

  const signWood = new Batch(MAT.board, { roughness: 0.95 });
  signWood.box(sx, baseZ + 1.9, signZ, 0.1, 1.5, 4.7);
  addBatch(signWood, signOld);
  // Posts, just inside the board ends, with small feet.
  const signGreen = new Batch(MAT.post, { roughness: 0.8, metalness: 0.15 });
  signGreen.box(sx, baseZ + 1.35, signZ - 2.0, 0.16, 2.7, 0.16);
  signGreen.box(sx, baseZ + 1.35, signZ + 2.0, 0.16, 2.7, 0.16);
  signGreen.box(sx, baseZ + 0.06, signZ - 2.0, 0.5, 0.12, 0.5);
  signGreen.box(sx, baseZ + 0.06, signZ + 2.0, 0.5, 0.12, 0.5);
  addBatch(signGreen, signOld);
  // Ground skirts so the posts do not float on the graded road edge.
  const skirt = new Batch('#6d6a5c', { roughness: 1 });
  skirt.box(sx, baseZ - 0.12, signZ - 2.0, 0.6, 0.3, 0.6);
  skirt.box(sx, baseZ - 0.12, signZ + 2.0, 0.6, 0.3, 0.6);
  addBatch(skirt, signOld);
  // New GLB faces -Z; yaw +PI/2 makes it face west like the old board.
  addProp('town-sign', 'prop-town-sign', signOld, sx, baseZ, signZ, Math.PI / 2);

  // ---- quarantine board (always old procedural: no new model slot) ---------
  const bx = ENTRANCE.barricadeX;
  const roadY = -2417.5; // US-72 centreline at x = 1540, scene frame
  const base = ground(gz, bx, roadY);
  const qy = -2404.5;
  const qz = -qy;
  const qbase = ground(gz, bx + 1, qy);
  const quarantineBoard = new THREE.Group();
  quarantineBoard.name = 'entrance-quarantine-board';
  const qTex = canvasTex([
    { text: 'QUARANTINE', y: 0.36, font: '700 86px Georgia, serif', spacing: '2px' },
    { text: 'TOWN CLOSED', y: 0.72, font: '600 40px Georgia, serif', spacing: '8px', colour: INK_LIGHT },
  ], 768, 256);
  const qMat = new THREE.MeshStandardMaterial({ map: qTex, roughness: 0.9 });
  const qBoard = new THREE.Mesh(new THREE.PlaneGeometry(3.1, 1.05), qMat);
  qBoard.position.set(bx + 0.94, qbase + 1.55, qz);
  qBoard.rotation.y = -Math.PI / 2;
  qBoard.castShadow = true;
  quarantineBoard.add(qBoard);
  const boardWood = new Batch(MAT.board, { roughness: 0.95 });
  boardWood.box(bx + 1, qbase + 1.55, qz, 0.1, 1.15, 3.2);
  addBatch(boardWood, quarantineBoard);
  const boardGreen = new Batch(MAT.post, { roughness: 0.8, metalness: 0.15 });
  boardGreen.box(bx + 1, qbase + 0.9, qz - 1.25, 0.14, 1.8, 0.14);
  boardGreen.box(bx + 1, qbase + 0.9, qz + 1.25, 0.14, 1.8, 0.14);
  addBatch(boardGreen, quarantineBoard);
  quarantineBoard.visible = false; // pruned old board; barricade model remains
  group.add(quarantineBoard);
  groundPieces.push({ object: quarantineBoard, x: bx + 1, y: qy, baseY: qbase });

  // ---- quarantine barricade: three jersey barriers across the north half ---
  const barricadeOld = new THREE.Group();
  barricadeOld.name = 'old-quarantine-barricade';
  const concrete = new Batch(MAT.concrete, { roughness: 0.98 });
  for (const my of [-2409.5, -2412.6, -2415.7]) {
    const wz = -my;
    concrete.box(bx, base + 0.18, wz, 0.78, 0.36, 3.0);
    concrete.box(bx, base + 0.62, wz, 0.52, 0.52, 2.9);
    concrete.box(bx, base + 0.9, wz, 0.3, 0.06, 2.8);
    colliders.push(boxCollider(bx, my, 0.4, 1.5));
  }
  addBatch(concrete, barricadeOld);
  // New barricade width runs along X -> yaw PI/2 across the road (along Z).
  addProp('quarantine-barricade', 'prop-quarantine-barricade', barricadeOld,
    bx, ground(gz, bx, -2412.6), 2412.6, Math.PI / 2);

  // ---- burned car, long axis across the road, south of the barriers --------
  // The gap is between the car's north end and the last barrier's south end.
  // It is 1.2 m wide (was 0.5 m): the rider is 0.6 m wide, so the first
  // obstacle no longer bails them.
  const carY = -2420.7;
  const carZ = -carY;
  const carOld = new THREE.Group();
  carOld.name = 'old-burned-car';
  const burnt = new Batch(MAT.burnt, { roughness: 0.9, metalness: 0.1 });
  burnt.box(bx, base + 0.52, carZ, 1.8, 0.62, 4.4);
  burnt.box(bx, base + 0.98, carZ - 0.1, 1.55, 0.5, 2.2);
  burnt.box(bx, base + 0.28, carZ, 1.9, 0.18, 4.5);
  for (const dz of [-1.35, 1.35]) {
    for (const dx of [-0.86, 0.86]) {
      burnt.cylinder(bx + dx, base + 0.32, carZ + dz, 0.32, 0.2, 10, 'x');
    }
  }
  addBatch(burnt, carOld);
  // A bent steel rail across the hood, and a rust patch.
  const steel = new Batch(MAT.steel, { roughness: 0.8, metalness: 0.35 });
  steel.box(bx + 0.2, base + 0.86, carZ - 1.4, 0.1, 0.1, 1.6, 0.4);
  addBatch(steel, carOld);
  const rust = new Batch(MAT.rust, { roughness: 0.95 });
  rust.box(bx - 0.6, base + 0.72, carZ + 1.0, 0.7, 0.34, 0.5);
  addBatch(rust, carOld);
  colliders.push(boxCollider(bx, carY, 0.95, 2.3));
  // New car length is along Z, origin at ground centre: yaw 0.
  addProp('burned-car', 'prop-burned-car', carOld, bx, ground(gz, bx, carY), carZ, 0);

  // ---- skate gap marker ----------------------------------------------------
  // An amber beam and downward chevron over the gap, so the way through is
  // visible from the spawn. The beam is thin and has no collider.
  const gapY = (-2417.2 + (carY + 2.3)) / 2; // between barrier and car
  const gapZ = -gapY;
  const gapBase = ground(gz, bx, gapY);
  const gapMarker = new THREE.Group();
  gapMarker.name = 'entrance-gap-marker';
  const gapBeamMat = new THREE.MeshBasicMaterial({
    color: 0xffbe46, transparent: true, opacity: 0.5,
    depthWrite: false, blending: THREE.AdditiveBlending,
  });
  const gapBeam = new THREE.Mesh(new THREE.CylinderGeometry(0.07, 0.07, 3.4, 6), gapBeamMat);
  gapBeam.position.set(bx, gapBase + 1.7, gapZ);
  const gapCone = new THREE.Mesh(new THREE.ConeGeometry(0.5, 0.85, 4),
    new THREE.MeshBasicMaterial({ color: 0xffd27a }));
  gapCone.position.set(bx, gapBase + 3.9, gapZ);
  gapCone.rotation.x = Math.PI; // point down at the gap
  gapMarker.add(gapBeam, gapCone);
  group.add(gapMarker);
  groundPieces.push({ object: gapMarker, x: bx, y: gapY, baseY: gapBase });

  // ---- bridge out sign -----------------------------------------------------
  const brX = ENTRANCE.bridgeX, brY = ENTRANCE.bridgeY;
  const brZ = -brY;
  const brBase = ground(gz, brX, brY);
  const bridgeOld = new THREE.Group();
  bridgeOld.name = 'old-bridge-out-board';
  const bTex = canvasTex([
    { text: 'BRIDGE OUT', y: 0.5, font: '700 72px Georgia, serif', spacing: '2px' },
  ], 512, 160);
  const bMat = new THREE.MeshStandardMaterial({ map: bTex, roughness: 0.9 });
  const bBoard = new THREE.Mesh(new THREE.PlaneGeometry(1.8, 0.62), bMat);
  bBoard.position.set(brX - 0.05, brBase + 1.55, brZ);
  bBoard.rotation.y = -Math.PI / 2;
  bBoard.castShadow = true;
  bridgeOld.add(bBoard);
  const bridgeWood = new Batch(MAT.board, { roughness: 0.95 });
  bridgeWood.box(brX, brBase + 1.55, brZ, 0.08, 0.7, 1.9);
  addBatch(bridgeWood, bridgeOld);
  const bridgeGreen = new Batch(MAT.post, { roughness: 0.8, metalness: 0.15 });
  bridgeGreen.box(brX, brBase + 0.78, brZ, 0.12, 1.56, 0.12);
  bridgeGreen.box(brX, brBase + 0.04, brZ, 0.4, 0.1, 0.4);
  addBatch(bridgeGreen, bridgeOld);
  addProp('bridge-out-board', 'prop-bridge-out-board', bridgeOld, brX, brBase, brZ, Math.PI / 2);

  scene.add(group);

  // Re-seat every piece on the current ground authority: the entrance is
  // built once the town lands, before ground.bin or the visible terrain mesh
  // may arrive, so its baked y would otherwise stay on the coarse DEM.
  function refreshGround() {
    for (const p of groundPieces) {
      const next = ground(gz, p.x, p.y);
      const dy = next - p.baseY;
      if (!Number.isFinite(dy) || Math.abs(dy) < 1e-4) continue;
      p.object.position.y += dy;
      p.baseY = next;
    }
  }

  return {
    group,
    colliders,
    spawn: { x: ENTRANCE.x, y: ENTRANCE.y, h: ENTRANCE.h },
    get drawCalls() { return countVisibleMeshes(group); },
    refreshGround,
  };
}
