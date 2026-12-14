// Rogersville skate world — standalone base-building module (survival workstream).
//
// Scene-only: owns no DOM, no pointer listeners, no inventory. The harness/game
// owns palette buttons and pointer input and calls the API below. All failures
// are reported via onMessage callbacks (the caller must show them on screen).
//
// Frames: "scene metres" are the game frame used by web/game.js — x east,
// y north, z up, as passed to sampleGround(x, y) -> up-metres. THREE world
// position is (x, up, -y); this module does that mapping internally.
//
// Grid: 2.0 m cells local to the site origin (polygon min corner). A piece's
// `cell` is its centre in grid units: centre_m = origin + (cell + 0.5) * 2.0,
// so integer cells are coarse 2 m cell centres. Pointer placement snaps to
// quarter-cells (0.5 m) so sub-cell pieces (1x1, fence) can tile a cell.

export const BASE_VERSION = 1;
export const BASE_STORAGE_KEY = 'rsw.base.v1';
export const BASE_MAX_PIECES = 64;
export const BASE_GRID_M = 2.0;
export const BASE_MAX_SLOPE_M = 0.6;

// Add one migration per old version when BASE_VERSION bumps. Each step must
// return a save with the next version; load() rejects a save with no path.
const SAVE_MIGRATIONS = {
  // 1: (raw) => ({ ...raw, version: 2 }),
};
function migrateSave(raw) {
  if (!raw || typeof raw !== 'object') return null;
  let save = raw;
  let guard = 0;
  while (save.version !== BASE_VERSION) {
    const step = SAVE_MIGRATIONS[save.version];
    if (typeof step !== 'function' || guard++ > 8) return null;
    save = step(save);
    if (!save || typeof save !== 'object') return null;
  }
  return save;
}

// Validity / error reasons (stable strings; see docs/BASE_MODULE_API.md).
export const BASE_REASONS = Object.freeze({
  OK: 'ok',
  NOT_READY: 'not-ready',          // sites/pieces json not loaded (or load failed)
  NOT_ACTIVE: 'not-active',        // enter() not called / exit() called
  UNKNOWN_TYPE: 'unknown-type',
  OUTSIDE_SITE: 'outside-site',    // a footprint corner leaves the site polygon
  OVERLAP: 'overlap',
  SLOPE: 'slope',                  // ground height range across footprint > 0.6 m
  NO_GROUND: 'no-ground',          // sampleGround missing or returned NaN/non-finite
  PLAYER_IN_FOOTPRINT: 'player-in-footprint',
  CAP: 'cap',                      // BASE_MAX_PIECES reached
  NO_SELECTION: 'no-selection',    // remove/rotate with nothing selected
  NOT_GATE: 'not-gate',            // setGateOpen/toggleGate on another type
  BAD_DATA: 'bad-data',            // corrupt save / bad load() argument
  UNKNOWN_SITE: 'unknown-site',    // selectSite(id) with no matching site
  STORAGE: 'storage',              // storage get/set threw
  LOAD: 'load',                    // fetch/parse of sites or pieces json failed
});

const REASON_TEXT = {
  ok: 'OK',
  'not-ready': 'Base data not loaded yet',
  'not-active': 'Base building is not active (call enter())',
  'unknown-type': 'Unknown piece type',
  'outside-site': 'Outside the base site',
  'overlap': 'Overlaps another piece',
  'slope': 'Ground too steep here (over 0.6 m across footprint)',
  'no-ground': 'No ground height at this spot',
  'player-in-footprint': 'You are standing there',
  'cap': 'Piece limit reached (64)',
  'no-selection': 'Nothing selected',
  'not-gate': 'That piece is not a gate',
  'bad-data': 'Saved base data is corrupt or from another version',
  'unknown-site': 'Unknown base site',
  'storage': 'Saving failed (storage unavailable)',
  'load': 'Could not load base data files',
};

// <=5 flat materials; merged geometry is grouped by material so the placed
// pieces cost at most one draw call per material actually in use.
const PALETTE = {
  wood:  0x8a5a33,
  cloth: 0xd6c39a,
  metal: 0x8b939c,
  stone: 0x9a9a90,
  soil:  0x6b4a2f,
};

// Piece builders: flat-coloured boxes/cylinders only, local metres with the
// origin at the footprint centre, a along width (w), b along depth (d),
// parts are {mat, kind:'box'|'cyl'|'cone', size:[a,h,b] or [r,h], pos:[a,baseUp,b], rot:[rx,ry,rz] deg}.
const BUILDERS = {
  campfire() {
    const parts = [];
    for (let i = 0; i < 6; i++) {
      const a = (i / 6) * Math.PI * 2;
      parts.push({ mat: 'stone', kind: 'box', size: [0.2, 0.18, 0.2], pos: [Math.cos(a) * 0.34, 0, Math.sin(a) * 0.34], rot: [0, -(a * 180) / Math.PI, 0] });
    }
    for (let i = 0; i < 3; i++) {
      parts.push({ mat: 'wood', kind: 'cyl', size: [0.055, 0.6], pos: [0, 0.1, 0], rot: [90, i * 60, 0] });
    }
    parts.push({ mat: 'cloth', kind: 'cone', size: [0.17, 0.42], pos: [0, 0.16, 0] });
    parts.push({ mat: 'soil', kind: 'cyl', size: [0.3, 0.06], pos: [0, 0, 0] });
    return parts;
  },
  bedroll() {
    return [
      { mat: 'cloth', kind: 'box', size: [1.9, 0.14, 0.9], pos: [0, 0, 0] },
      { mat: 'cloth', kind: 'box', size: [0.42, 0.18, 0.62], pos: [-0.68, 0.14, 0] },
      { mat: 'metal', kind: 'box', size: [0.08, 0.17, 0.94], pos: [0.45, 0, 0] },
      { mat: 'soil', kind: 'box', size: [2.0, 0.04, 1.0], pos: [0, -0.02, 0] },
    ];
  },
  stash() {
    return [
      { mat: 'wood', kind: 'box', size: [0.9, 0.62, 0.9], pos: [0, 0.08, 0] },
      { mat: 'wood', kind: 'box', size: [0.98, 0.08, 0.98], pos: [0, 0.7, 0] },
      { mat: 'metal', kind: 'box', size: [0.2, 0.16, 0.04], pos: [0, 0.55, 0.47] },
      { mat: 'wood', kind: 'box', size: [0.12, 0.1, 0.12], pos: [-0.38, 0, -0.38] },
      { mat: 'wood', kind: 'box', size: [0.12, 0.1, 0.12], pos: [0.38, 0, -0.38] },
      { mat: 'wood', kind: 'box', size: [0.12, 0.1, 0.12], pos: [-0.38, 0, 0.38] },
      { mat: 'wood', kind: 'box', size: [0.12, 0.1, 0.12], pos: [0.38, 0, 0.38] },
    ];
  },
  fence() {
    const parts = [];
    for (const a of [-0.92, 0, 0.92]) parts.push({ mat: 'wood', kind: 'box', size: [0.14, 1.1, 0.14], pos: [a, 0, 0] });
    for (const y of [0.38, 0.82]) for (const b of [-0.07, 0.07]) {
      parts.push({ mat: 'wood', kind: 'box', size: [2.0, 0.14, 0.05], pos: [0, y, b] });
    }
    return parts;
  },
  gate(piece) {
    const open = !!(piece && piece.open);
    const parts = [
      { mat: 'metal', kind: 'box', size: [0.12, 1.2, 0.12], pos: [-0.94, 0, 0] },
      { mat: 'metal', kind: 'box', size: [0.12, 1.2, 0.12], pos: [0.94, 0, 0] },
    ];
    if (open) {
      // Swung 90 degrees around the left post: the opening is visible.
      parts.push(
        { mat: 'metal', kind: 'box', size: [0.08, 0.1, 1.9], pos: [-0.94, 1.02, 0.95] },
        { mat: 'metal', kind: 'box', size: [0.08, 0.1, 1.9], pos: [-0.94, 0.18, 0.95] },
      );
      for (let i = 0; i < 5; i++) {
        parts.push({ mat: 'wood', kind: 'box', size: [0.06, 1.05, 0.3], pos: [-0.94, 0.08, 0.08 + i * 0.36] });
      }
      return parts;
    }
    parts.push(
      { mat: 'metal', kind: 'box', size: [1.9, 0.1, 0.08], pos: [0, 1.02, 0] },
      { mat: 'metal', kind: 'box', size: [1.9, 0.1, 0.08], pos: [0, 0.18, 0] },
    );
    for (let i = 0; i < 5; i++) parts.push({ mat: 'wood', kind: 'box', size: [0.3, 1.05, 0.06], pos: [-0.72 + i * 0.36, 0.08, 0] });
    return parts;
  },
  workbench() {
    return [
      { mat: 'wood', kind: 'box', size: [2.0, 0.1, 1.0], pos: [0, 0.8, 0] },
      { mat: 'wood', kind: 'box', size: [1.8, 0.06, 0.8], pos: [0, 0.3, 0] },
      { mat: 'wood', kind: 'box', size: [0.12, 0.8, 0.12], pos: [-0.88, 0, -0.4] },
      { mat: 'wood', kind: 'box', size: [0.12, 0.8, 0.12], pos: [0.88, 0, -0.4] },
      { mat: 'wood', kind: 'box', size: [0.12, 0.8, 0.12], pos: [-0.88, 0, 0.4] },
      { mat: 'wood', kind: 'box', size: [0.12, 0.8, 0.12], pos: [0.88, 0, 0.4] },
      { mat: 'metal', kind: 'box', size: [0.5, 0.22, 0.3], pos: [-0.55, 0.9, -0.2] },
      { mat: 'metal', kind: 'box', size: [0.24, 0.18, 0.24], pos: [0.7, 0.9, 0.15] },
    ];
  },
  water_collector() {
    return [
      { mat: 'metal', kind: 'cyl', size: [0.33, 0.9], pos: [0, 0.05, 0] },
      { mat: 'cloth', kind: 'cone', size: [0.48, 0.3], pos: [0, 0.95, 0] },
      { mat: 'wood', kind: 'box', size: [0.1, 0.2, 0.1], pos: [-0.3, 0, -0.3] },
      { mat: 'wood', kind: 'box', size: [0.1, 0.2, 0.1], pos: [0.3, 0, -0.3] },
      { mat: 'wood', kind: 'box', size: [0.1, 0.2, 0.1], pos: [-0.3, 0, 0.3] },
      { mat: 'wood', kind: 'box', size: [0.1, 0.2, 0.1], pos: [0.3, 0, 0.3] },
    ];
  },
  garden_plot() {
    const parts = [
      { mat: 'soil', kind: 'box', size: [1.8, 0.22, 1.8], pos: [0, 0, 0] },
      { mat: 'wood', kind: 'box', size: [2.0, 0.3, 0.12], pos: [0, 0, -0.94] },
      { mat: 'wood', kind: 'box', size: [2.0, 0.3, 0.12], pos: [0, 0, 0.94] },
      { mat: 'wood', kind: 'box', size: [0.12, 0.3, 2.0], pos: [-0.94, 0, 0] },
      { mat: 'wood', kind: 'box', size: [0.12, 0.3, 2.0], pos: [0.94, 0, 0] },
    ];
    for (const a of [-0.6, 0, 0.6]) for (const b of [-0.6, 0, 0.6]) {
      parts.push({ mat: 'cloth', kind: 'cone', size: [0.09, 0.22], pos: [a, 0.22, b] });
    }
    return parts;
  },
};

function concatGeoms(list, THREE) {
  // Merge non-indexed position/normal/uv attributes; no addons needed.
  let total = 0;
  const prepared = list.map((g) => {
    const ng = g.index ? g.toNonIndexed() : g;
    total += ng.attributes.position.count;
    return ng;
  });
  const pos = new Float32Array(total * 3);
  const nor = new Float32Array(total * 3);
  const uv = new Float32Array(total * 2);
  let o = 0;
  for (const g of prepared) {
    pos.set(g.attributes.position.array, o * 3);
    nor.set(g.attributes.normal.array, o * 3);
    if (g.attributes.uv) uv.set(g.attributes.uv.array, o * 2);
    o += g.attributes.position.count;
  }
  const out = new THREE.BufferGeometry();
  out.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  out.setAttribute('normal', new THREE.BufferAttribute(nor, 3));
  out.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
  return out;
}

function pointInPolygon(x, y, poly) {
  // Boundary counts as inside.
  const EPS = 1e-6;
  for (let i = 0; i < poly.length; i++) {
    const [ax, ay] = poly[i];
    const [bx, by] = poly[(i + 1) % poly.length];
    const dx = bx - ax, dy = by - ay;
    const len2 = dx * dx + dy * dy;
    let t = len2 > 0 ? ((x - ax) * dx + (y - ay) * dy) / len2 : 0;
    t = Math.max(0, Math.min(1, t));
    const px = ax + t * dx - x, py = ay + t * dy - y;
    if (px * px + py * py <= EPS * EPS) return true;
  }
  let inside = false;
  for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) {
    const [xi, yi] = poly[i];
    const [xj, yj] = poly[j];
    if ((yi > y) !== (yj > y) && x < ((xj - xi) * (y - yi)) / (yj - yi) + xi) inside = !inside;
  }
  return inside;
}

/**
 * Create a base-building system bound to a THREE scene.
 * opts: { THREE, scene, sampleGround(x,y)->zUp, storage, getPlayerPos?, storageKey? }
 * storage is localStorage-like {getItem,setItem,removeItem}; exceptions are
 * guarded and reported, never thrown. getPlayerPos() -> {x,y} scene metres
 * or null (optional; when null/absent the player-in-footprint check is skipped).
 */
export function createBaseSystem(opts) {
  if (!opts || !opts.THREE || !opts.scene) throw new Error('createBaseSystem: {THREE, scene} required');
  const THREE = opts.THREE;
  const scene = opts.scene;
  const sampleGround = typeof opts.sampleGround === 'function' ? opts.sampleGround : null;
  const storage = opts.storage || null;
  const getPlayerPos = typeof opts.getPlayerPos === 'function' ? opts.getPlayerPos : null;
  const storageKey = opts.storageKey || BASE_STORAGE_KEY;
  const initialSiteId = typeof opts.siteId === 'string' ? opts.siteId : null;

  const listeners = new Set();
  const emit = (level, reason, message, extra) => {
    const msg = { level, reason, message: message || REASON_TEXT[reason] || reason, ...(extra || {}) };
    for (const cb of listeners) {
      try { cb(msg); } catch (e) { /* listener errors must not break the module */ }
    }
    return msg;
  };
  const fail = (reason, extra) => ({ ok: false, reason, message: REASON_TEXT[reason] || reason, ...(extra || {}) });
  const okMsg = (extra) => ({ ok: true, reason: BASE_REASONS.OK, message: REASON_TEXT.ok, ...(extra || {}) });

  let sites = [];
  let site = null; // active site record (first in file unless load() picks another)
  let pieceTypes = new Map(); // type -> json record
  let loaded = false;
  let active = false;
  let pieces = []; // {type, cell:[gx,gy], rot:0|1, hp, open}
  let selectedIndex = -1;
  let ghostType = null;
  let ghostRot = 0;
  let ghostWorld = null; // {x,y} scene metres, last pointer position
  let lastGhostSig = '';

  const group = new THREE.Group();
  group.name = 'base-system';
  scene.add(group);

  const materials = {};
  for (const [name, color] of Object.entries(PALETTE)) {
    materials[name] = new THREE.MeshLambertMaterial({ color });
  }
  const mergedMeshes = new Map(); // matName -> Mesh (rebuilt on change)
  const ghostMat = new THREE.MeshBasicMaterial({ color: 0x33ff66, transparent: true, opacity: 0.45, depthWrite: false });
  const ghostMesh = new THREE.Mesh(new THREE.BoxGeometry(1, 1, 1), ghostMat);
  ghostMesh.name = 'base-ghost';
  ghostMesh.visible = false;
  group.add(ghostMesh);

  // ---- geometry -----------------------------------------------------------
  function partGeometry(part) {
    let g;
    if (part.kind === 'cyl') g = new THREE.CylinderGeometry(part.size[0], part.size[0], part.size[1], 10);
    else if (part.kind === 'cone') g = new THREE.CylinderGeometry(0.001, part.size[0], part.size[1], 10);
    else g = new THREE.BoxGeometry(part.size[0], part.size[1], part.size[2]);
    const h = part.kind === 'box' ? part.size[1] : part.size[1];
    const [px, baseUp, pz] = part.pos;
    // Local three coords: a -> +x, up -> +y, b -> -z (scene y-up frame).
    const m = new THREE.Matrix4();
    const e = new THREE.Euler(
      THREE.MathUtils.degToRad(part.rot ? part.rot[0] : 0),
      THREE.MathUtils.degToRad(part.rot ? part.rot[1] : 0),
      THREE.MathUtils.degToRad(part.rot ? part.rot[2] : 0),
    );
    m.makeRotationFromEuler(e);
    // Cylinder/cone/box origins are centres; pos baseUp is the part base.
    m.setPosition(px, baseUp + h / 2, -pz);
    g.applyMatrix4(m);
    return g;
  }

  function rebuildMeshes() {
    for (const mesh of mergedMeshes.values()) {
      group.remove(mesh);
      mesh.geometry.dispose();
    }
    mergedMeshes.clear();
    const byMat = new Map();
    for (const piece of pieces) {
      const rec = pieceTypes.get(piece.type);
      const builder = BUILDERS[piece.type];
      if (!rec || !builder) continue;
      const centre = cellCentre(piece.cell);
      const gz = sampleGround ? sampleGround(centre.x, centre.y) : 0;
      const baseUp = Number.isFinite(gz) ? gz - 0.03 : 0;
      const rotM = new THREE.Matrix4().makeRotationY(piece.rot ? Math.PI / 2 : 0);
      const transM = new THREE.Matrix4().makeTranslation(centre.x, baseUp, -centre.y);
      for (const part of builder(piece)) {
        const g = partGeometry(part);
        g.applyMatrix4(rotM);
        g.applyMatrix4(transM);
        if (!byMat.has(part.mat)) byMat.set(part.mat, []);
        byMat.get(part.mat).push(g);
      }
    }
    for (const [matName, geoms] of byMat) {
      const merged = concatGeoms(geoms, THREE);
      for (const g of geoms) g.dispose();
      const mesh = new THREE.Mesh(merged, materials[matName]);
      mesh.name = `base-${matName}`;
      mesh.matrixAutoUpdate = false;
      group.add(mesh);
      mergedMeshes.set(matName, mesh);
    }
  }

  // ---- grid / footprint ---------------------------------------------------
  function cellCentre(cell) {
    const ox = site.polygon_m.reduce((m, p) => Math.min(m, p[0]), Infinity);
    const oy = site.polygon_m.reduce((m, p) => Math.min(m, p[1]), Infinity);
    return { x: ox + (cell[0] + 0.5) * BASE_GRID_M, y: oy + (cell[1] + 0.5) * BASE_GRID_M };
  }
  function footprintDims(rec, rot) {
    return rot ? { w: rec.d, d: rec.w } : { w: rec.w, d: rec.d };
  }
  function footprint(type, cell, rot) {
    const rec = pieceTypes.get(type);
    if (!rec || !site) return null;
    const { w, d } = footprintDims(rec, rot ? 1 : 0);
    const c = cellCentre(cell);
    const hw = w / 2, hd = d / 2;
    return {
      cx: c.x, cy: c.y, w, d, hw, hd,
      corners: [
        [c.x - hw, c.y - hd], [c.x + hw, c.y - hd],
        [c.x + hw, c.y + hd], [c.x - hw, c.y + hd],
      ],
    };
  }
  function cellAt(x, y) {
    if (!site) return null;
    const ox = site.polygon_m.reduce((m, p) => Math.min(m, p[0]), Infinity);
    const oy = site.polygon_m.reduce((m, p) => Math.min(m, p[1]), Infinity);
    const snap = (v) => Math.round(v * 4) / 4; // quarter-cell = 0.5 m
    return [snap((x - ox) / BASE_GRID_M - 0.5), snap((y - oy) / BASE_GRID_M - 0.5)];
  }
  function rectsOverlap(a, b) {
    const EPS = 1e-9;
    return Math.abs(a.cx - b.cx) < a.hw + b.hw - EPS && Math.abs(a.cy - b.cy) < a.hd + b.hd - EPS;
  }
  function pointInRect(x, y, fp, pad = 0) {
    return Math.abs(x - fp.cx) <= fp.hw + pad && Math.abs(y - fp.cy) <= fp.hd + pad;
  }

  // ---- validation ---------------------------------------------------------
  function validate(type, cell, rot, ignoreIndex = -1) {
    if (!loaded || !site) return fail(BASE_REASONS.NOT_READY);
    const rec = pieceTypes.get(type);
    if (!rec || !BUILDERS[type]) return fail(BASE_REASONS.UNKNOWN_TYPE, { type });
    if (!Array.isArray(cell) || cell.length !== 2 || !cell.every(Number.isFinite)) {
      return fail(BASE_REASONS.BAD_DATA, { type, cell });
    }
    if (ignoreIndex < 0 && pieces.length >= BASE_MAX_PIECES) return fail(BASE_REASONS.CAP);
    const fp = footprint(type, cell, rot ? 1 : 0);
    for (const [cx, cy] of fp.corners) {
      if (!pointInPolygon(cx, cy, site.polygon_m)) return fail(BASE_REASONS.OUTSIDE_SITE, { type, cell, rot: rot ? 1 : 0 });
    }
    for (let i = 0; i < pieces.length; i++) {
      if (i === ignoreIndex) continue;
      const other = footprint(pieces[i].type, pieces[i].cell, pieces[i].rot);
      if (other && rectsOverlap(fp, other)) return fail(BASE_REASONS.OVERLAP, { type, cell, rot: rot ? 1 : 0, conflictsWith: i });
    }
    if (!sampleGround) return fail(BASE_REASONS.NO_GROUND, { type, cell });
    const pts = [...fp.corners, [fp.cx, fp.cy]];
    let mn = Infinity, mx = -Infinity;
    for (const [px, py] of pts) {
      const z = sampleGround(px, py);
      if (typeof z !== 'number' || !Number.isFinite(z)) return fail(BASE_REASONS.NO_GROUND, { type, cell });
      mn = Math.min(mn, z); mx = Math.max(mx, z);
    }
    if (mx - mn > BASE_MAX_SLOPE_M) return fail(BASE_REASONS.SLOPE, { type, cell, rot: rot ? 1 : 0, slope_m: mx - mn });
    if (getPlayerPos) {
      let p = null;
      try { p = getPlayerPos(); } catch (e) { p = null; }
      if (p && Number.isFinite(p.x) && Number.isFinite(p.y) && pointInRect(p.x, p.y, fp)) {
        return fail(BASE_REASONS.PLAYER_IN_FOOTPRINT, { type, cell, rot: rot ? 1 : 0 });
      }
    }
    return okMsg({ type, cell: [cell[0], cell[1]], rot: rot ? 1 : 0, footprint: fp });
  }

  // ---- persistence --------------------------------------------------------
  function serialize() {
    return {
      version: BASE_VERSION,
      siteId: site ? site.id : null,
      pieces: pieces.map((p) => ({ type: p.type, cell: [p.cell[0], p.cell[1]], rot: p.rot ? 1 : 0, hp: p.hp, open: p.open === true })),
    };
  }
  function save() {
    if (!storage) return true; // in-memory only; documented, not an error
    try {
      storage.setItem(storageKey, JSON.stringify(serialize()));
      return true;
    } catch (e) {
      emit('error', BASE_REASONS.STORAGE, `Saving base failed: ${e && e.message ? e.message : e}`);
      return false;
    }
  }
  function normalizePiece(raw) {
    if (!raw || typeof raw !== 'object') return null;
    const rec = pieceTypes.get(raw.type);
    if (!rec || !BUILDERS[raw.type]) return null;
    if (!Array.isArray(raw.cell) || raw.cell.length !== 2 || !raw.cell.every(Number.isFinite)) return null;
    const hp = Number.isFinite(raw.hp) && raw.hp > 0 ? raw.hp : (rec.hp || 100);
    return { type: raw.type, cell: [raw.cell[0], raw.cell[1]], rot: raw.rot ? 1 : 0, hp,
      open: raw.type === 'gate' ? raw.open === true : false };
  }
  // load() with no argument reads storage; load(data) takes a serialize() shape.
  function load(data) {
    let raw = data;
    if (raw === undefined) {
      if (!storage) { pieces = []; selectedIndex = -1; rebuildMeshes(); return okMsg(); }
      let text = null;
      try { text = storage.getItem(storageKey); } catch (e) {
        emit('error', BASE_REASONS.STORAGE, `Reading saved base failed: ${e && e.message ? e.message : e}`);
        return fail(BASE_REASONS.STORAGE);
      }
      if (text == null) { pieces = []; selectedIndex = -1; rebuildMeshes(); return okMsg({ empty: true }); }
      try { raw = JSON.parse(text); } catch (e) {
        emit('error', BASE_REASONS.BAD_DATA, `Saved base is corrupt JSON: ${e && e.message ? e.message : e}`);
        return fail(BASE_REASONS.BAD_DATA);
      }
    }
    if (!loaded || !site) return fail(BASE_REASONS.NOT_READY);
    const migrated = migrateSave(raw);
    if (!migrated) {
      emit('error', BASE_REASONS.BAD_DATA, `Saved base has unsupported version (expected ${BASE_VERSION})`);
      return fail(BASE_REASONS.BAD_DATA);
    }
    raw = migrated;
    if (!raw || typeof raw !== 'object' || raw.version !== BASE_VERSION || !Array.isArray(raw.pieces)) {
      emit('error', BASE_REASONS.BAD_DATA, `Saved base has wrong shape or version (expected version ${BASE_VERSION})`);
      return fail(BASE_REASONS.BAD_DATA);
    }
    if (raw.siteId != null && raw.siteId !== site.id) {
      emit('error', BASE_REASONS.BAD_DATA, `Saved base is for site "${raw.siteId}", this site is "${site.id}"`);
      return fail(BASE_REASONS.BAD_DATA);
    }
    const next = [];
    let skipped = 0;
    for (const rawPiece of raw.pieces) {
      const p = normalizePiece(rawPiece);
      if (!p) { skipped++; continue; }
      if (next.length >= BASE_MAX_PIECES) { skipped++; continue; }
      next.push(p);
    }
    pieces = next;
    selectedIndex = -1;
    rebuildMeshes();
    if (skipped > 0) emit('error', BASE_REASONS.BAD_DATA, `Skipped ${skipped} invalid saved piece(s)`);
    return okMsg({ loaded: pieces.length, skipped });
  }
  function reset() {
    pieces = [];
    selectedIndex = -1;
    rebuildMeshes();
    save();
    emit('info', BASE_REASONS.OK, 'Base cleared');
    return okMsg();
  }

  function listSites() {
    return sites.map((s) => ({
      ...s,
      centre_m: Array.isArray(s.centre_m) ? [...s.centre_m] : s.centre_m,
      origin_m: Array.isArray(s.origin_m) ? [...s.origin_m] : s.origin_m,
      size_m: Array.isArray(s.size_m) ? [...s.size_m] : s.size_m,
      polygon_m: Array.isArray(s.polygon_m) ? s.polygon_m.map((p) => [...p]) : [],
    }));
  }
  // The caller archives the current layout before switching. This clears the
  // active layout and saves an empty layout for the new site; load(archive)
  // restores the new site's pieces.
  function selectSite(id) {
    if (!loaded || !site) {
      const r = fail(BASE_REASONS.NOT_READY);
      emit('error', r.reason, r.message);
      return r;
    }
    const next = sites.find((s) => s && s.id === id);
    if (!next) {
      const r = fail(BASE_REASONS.UNKNOWN_SITE, { siteId: id });
      emit('error', r.reason, r.message, { siteId: id });
      return r;
    }
    if (next.id === site.id) return okMsg({ siteId: site.id, unchanged: true });
    site = next;
    pieces = [];
    selectedIndex = -1;
    clearGhost();
    rebuildMeshes();
    save();
    emit('info', BASE_REASONS.OK, `Switched to base site ${site.id}`, { siteId: site.id });
    return okMsg({ siteId: site.id, cleared: true });
  }

  // ---- placement ----------------------------------------------------------
  function tryPlace(type, cell, rot) {
    if (!active) { const r = fail(BASE_REASONS.NOT_ACTIVE); emit('error', r.reason, r.message, { type, cell, rot }); return r; }
    const v = validate(type, cell, rot ? 1 : 0);
    if (!v.ok) { emit('error', v.reason, v.message, { type, cell, rot: rot ? 1 : 0 }); return v; }
    const rec = pieceTypes.get(type);
    pieces.push({ type, cell: [cell[0], cell[1]], rot: rot ? 1 : 0, hp: rec.hp || 100, open: false });
    selectedIndex = pieces.length - 1;
    rebuildMeshes();
    save();
    emit('ok', BASE_REASONS.OK, `Placed ${rec.label || type}`, { type, cell: v.cell, rot: v.rot, index: selectedIndex });
    refreshGhost(true);
    return { ...okMsg({ type, cell: v.cell, rot: v.rot, index: selectedIndex, open: pieces[selectedIndex].open }) };
  }
  function tryPlaceAt(x, y) {
    if (!ghostType) { const r = fail(BASE_REASONS.UNKNOWN_TYPE); emit('error', r.reason, 'No piece type selected for placement'); return r; }
    const cell = cellAt(x, y);
    if (!cell) return fail(BASE_REASONS.NOT_READY);
    return tryPlace(ghostType, cell, ghostRot);
  }
  function findPieceAt(x, y) {
    for (let i = pieces.length - 1; i >= 0; i--) {
      const fp = footprint(pieces[i].type, pieces[i].cell, pieces[i].rot);
      if (fp && pointInRect(x, y, fp)) return i;
    }
    return -1;
  }
  function selectAt(x, y) {
    selectedIndex = findPieceAt(x, y);
    return selectedIndex >= 0 ? { ...pieces[selectedIndex], index: selectedIndex } : null;
  }
  function clearSelection() {
    selectedIndex = -1;
    return okMsg();
  }
  function removeSelected() {
    if (selectedIndex < 0 || selectedIndex >= pieces.length) {
      const r = fail(BASE_REASONS.NO_SELECTION); emit('error', r.reason, r.message); return r;
    }
    const removed = pieces.splice(selectedIndex, 1)[0];
    selectedIndex = -1;
    rebuildMeshes();
    save();
    emit('ok', BASE_REASONS.OK, `Removed ${removed.type}`, { type: removed.type });
    return okMsg({ removed: { ...removed } });
  }
  function removeAt(x, y) {
    selectAt(x, y);
    return removeSelected();
  }
  function removeLast() {
    if (!pieces.length) { const r = fail(BASE_REASONS.NO_SELECTION); emit('error', r.reason, r.message); return r; }
    selectedIndex = pieces.length - 1;
    return removeSelected();
  }
  function rotateSelected() {
    if (selectedIndex < 0 || selectedIndex >= pieces.length) {
      const r = fail(BASE_REASONS.NO_SELECTION); emit('error', r.reason, r.message); return r;
    }
    const p = pieces[selectedIndex];
    const v = validate(p.type, p.cell, p.rot ? 0 : 1, selectedIndex);
    if (!v.ok) { emit('error', v.reason, v.message, { type: p.type, cell: p.cell }); return v; }
    p.rot = p.rot ? 0 : 1;
    rebuildMeshes();
    save();
    emit('ok', BASE_REASONS.OK, `Rotated ${p.type}`, { type: p.type, cell: p.cell, rot: p.rot });
    return okMsg({ type: p.type, cell: p.cell, rot: p.rot });
  }
  function rotateAt(x, y) {
    selectAt(x, y);
    return rotateSelected();
  }
  function setGateOpen(index, open) {
    const i = Number(index);
    if (!Number.isInteger(i) || i < 0 || i >= pieces.length) {
      const r = fail(BASE_REASONS.NO_SELECTION, { index });
      emit('error', r.reason, r.message, r);
      return r;
    }
    const p = pieces[i];
    if (!p || p.type !== 'gate') {
      const r = fail(BASE_REASONS.NOT_GATE, { index: i, type: p && p.type });
      emit('error', r.reason, r.message, r);
      return r;
    }
    p.open = open === true;
    rebuildMeshes();
    save();
    emit('info', BASE_REASONS.OK, p.open ? 'Gate opened' : 'Gate closed',
      { index: i, type: 'gate', open: p.open });
    return okMsg({ index: i, type: 'gate', open: p.open });
  }
  function toggleGate(index) {
    const i = Number(index);
    const p = pieces[i];
    if (!p || p.type !== 'gate') {
      const r = fail(p ? BASE_REASONS.NOT_GATE : BASE_REASONS.NO_SELECTION, { index: i });
      emit('error', r.reason, r.message, r);
      return r;
    }
    return setGateOpen(i, !(p.open === true));
  }

  // ---- ghost ---------------------------------------------------------------
  function refreshGhost(force) {
    if (!active || !ghostType || !ghostWorld || !loaded || !site) { ghostMesh.visible = false; lastGhostSig = ''; return null; }
    const cell = cellAt(ghostWorld.x, ghostWorld.y);
    const v = validate(ghostType, cell, ghostRot);
    const rec = pieceTypes.get(ghostType);
    const fp = rec ? footprint(ghostType, cell, ghostRot) : null;
    if (!fp) { ghostMesh.visible = false; return v; }
    const gz = sampleGround ? sampleGround(fp.cx, fp.cy) : 0;
    ghostMesh.visible = true;
    ghostMesh.scale.set(fp.w, rec.h || 0.5, fp.d);
    ghostMesh.position.set(fp.cx, (Number.isFinite(gz) ? gz : 0) + (rec.h || 0.5) / 2, -fp.cy);
    ghostMat.color.setHex(v.ok ? 0x33ff66 : 0xff4444);
    const sig = `${ghostType}|${cell[0]},${cell[1]}|${ghostRot}|${v.reason}`;
    if (force || sig !== lastGhostSig) {
      lastGhostSig = sig;
      emit(v.ok ? 'info' : 'error', v.reason,
        v.ok ? `${rec.label || ghostType} ready` : `${rec.label || ghostType}: ${v.message}`,
        { type: ghostType, cell, rot: ghostRot, ghost: true });
    }
    return v;
  }
  function setGhostWorld(x, y) {
    ghostWorld = { x, y };
    return refreshGhost(false);
  }
  function setGhostType(type) {
    ghostType = type || null;
    lastGhostSig = '';
    return refreshGhost(true);
  }
  function rotateGhost() {
    ghostRot = ghostRot ? 0 : 1;
    lastGhostSig = '';
    return refreshGhost(true);
  }
  function clearGhost() {
    ghostWorld = null;
    ghostMesh.visible = false;
    lastGhostSig = '';
  }

  // ---- lifecycle ------------------------------------------------------------
  async function fetchJson(rel) {
    const url = new URL(rel, import.meta.url);
    const res = await fetch(url.href);
    if (!res.ok) throw new Error(`${rel} HTTP ${res.status}`);
    return res.json();
  }
  const ready = (async () => {
    try {
      if (!sampleGround) emit('error', BASE_REASONS.NO_GROUND, 'createBaseSystem: no sampleGround(x,y) provided; placement will fail validation');
      const [sitesData, piecesData] = await Promise.all([
        fetchJson('../data/game/base_sites.json'),
        fetchJson('../data/game/base_pieces.json'),
      ]);
      if (!sitesData || !Array.isArray(sitesData.sites) || !sitesData.sites.length) throw new Error('base_sites.json has no sites[]');
      if (!piecesData || !Array.isArray(piecesData.pieces) || !piecesData.pieces.length) throw new Error('base_pieces.json has no pieces[]');
      sites = sitesData.sites;
      if (initialSiteId) {
        const found = sites.find((s) => s && s.id === initialSiteId);
        if (found) site = found;
        else {
          site = sites[0];
          emit('error', BASE_REASONS.UNKNOWN_SITE,
            `Unknown base site "${initialSiteId}"; using "${site.id}"`, { siteId: initialSiteId });
        }
      } else {
        site = sites[0];
      }
      for (const rec of piecesData.pieces) {
        if (rec && rec.type && BUILDERS[rec.type]) pieceTypes.set(rec.type, rec);
        else emit('error', BASE_REASONS.UNKNOWN_TYPE, `Ignoring piece type "${rec && rec.type}" with no builder`);
      }
      loaded = true;
      rebuildMeshes();
      return true;
    } catch (e) {
      loaded = false;
      emit('error', BASE_REASONS.LOAD, `Could not load base data: ${e && e.message ? e.message : e}`);
      return false;
    }
  })();

  function enter() {
    active = true;
    if (!loaded) emit('error', BASE_REASONS.NOT_READY, 'Base data not loaded yet (await ready)');
    emit('info', BASE_REASONS.OK, site ? `Entered base site ${site.id}` : 'Base building active, no site loaded');
    refreshGhost(true);
    return okMsg();
  }
  function exit() {
    active = false;
    clearGhost();
    emit('info', BASE_REASONS.OK, 'Exited base building');
    return okMsg();
  }
  function update(_dt) {
    // Cheap: re-validate the ghost at the last pointer world position.
    if (active && ghostWorld) refreshGhost(false);
  }

  return {
    ready,
    enter, exit, isActive: () => active,
    update,
    // data / listings
    isLoaded: () => loaded,
    getSite: () => (site ? { ...site, polygon_m: site.polygon_m.map((p) => [...p]) } : null),
    listSites,
    selectSite,
    listTypes: () => [...pieceTypes.values()].map((r) => ({ ...r, cost: { ...(r.cost || {}) } })),
    listPieces: () => pieces.map((p, i) => ({ ...p, cell: [...p.cell], index: i })),
    getPieceCount: () => pieces.length,
    // ghost / placement
    setGhostType, getGhostType: () => ghostType,
    rotateGhost, rotate: rotateGhost,
    setGhostWorld, clearGhost,
    getGhost: () => (ghostMesh.visible && ghostWorld
      ? { type: ghostType, rot: ghostRot, cell: cellAt(ghostWorld.x, ghostWorld.y), world: { ...ghostWorld }, valid: ghostMat.color.getHex() === 0x33ff66 }
      : null),
    validate, footprint, cellAt, worldToCell: cellAt,
    tryPlace, tryPlaceAt,
    selectAt, clearSelection, getSelected: () => (selectedIndex >= 0 && pieces[selectedIndex] ? { ...pieces[selectedIndex], cell: [...pieces[selectedIndex].cell], index: selectedIndex } : null),
    removeSelected, removeAt, removeLast,
    rotateSelected, rotateAt,
    setGateOpen, toggleGate,
    // persistence
    serialize, load, save, reset,
    // rendering accounting: tracked merged-mesh count (ghost excluded).
    // This is NOT renderer.info.render.calls (that includes every scene object).
    getDrawCalls: () => mergedMeshes.size,
    getMeshCount: () => mergedMeshes.size,
    onMessage(cb) {
      listeners.add(cb);
      return () => listeners.delete(cb);
    },
  };
}
