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

import { TIER_MAX, tierOf, tierMaxHp, tierLook, damageLook, upgradeCost, repairCostFor } from './base_tiers.js';
import { roofSideCount } from './base_house.js';
import { collapseStaticClone } from './static_batch.js';

export const BASE_VERSION = 2;
export const BASE_STORAGE_KEY = 'rsw.base.v1';
export const BASE_MAX_PIECES = 64;
export const BASE_GRID_M = 2.0;
export const BASE_MAX_SLOPE_M = 0.6;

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
  BAD_DATA: 'bad-data',            // corrupt save / bad load() argument
  STORAGE: 'storage',              // storage get/set threw
  LOAD: 'load',                    // fetch/parse of sites or pieces json failed
});

const DEFAULT_PIECE_HP = {
  floor: 40, wall: 100, door: 120, roof: 60, campfire: 60, bedroll: 40,
  stash: 80, fence: 80, gate: 120, workbench: 100, board_rack: 60, water_collector: 70, garden_plot: 50,
  beacon: 60, barricade: 45,
};
const WALKTHROUGH_TYPES = new Set(['floor', 'roof', 'campfire', 'bedroll']);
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
  'bad-data': 'Saved base data is corrupt or from another version',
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
  gate() {
    // Posts only: the shell draws the closed leaf panel between them, so an
    // open gate shows a real opening instead of a static closed leaf.
    return [
      { mat: 'metal', kind: 'box', size: [0.14, 1.3, 0.14], pos: [-0.93, 0, 0] },
      { mat: 'metal', kind: 'box', size: [0.14, 1.3, 0.14], pos: [0.93, 0, 0] },
      { mat: 'metal', kind: 'box', size: [0.18, 0.08, 0.18], pos: [-0.93, 1.3, 0] },
      { mat: 'metal', kind: 'box', size: [0.18, 0.08, 0.18], pos: [0.93, 1.3, 0] },
    ];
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
  board_rack() {
    return [
      { mat: 'wood', kind: 'box', size: [0.12, 1.2, 0.12], pos: [-0.42, 0, 0] },
      { mat: 'wood', kind: 'box', size: [0.12, 1.2, 0.12], pos: [0.42, 0, 0] },
      { mat: 'wood', kind: 'box', size: [1.0, 0.1, 0.16], pos: [0, 1.12, 0] },
      { mat: 'wood', kind: 'box', size: [0.86, 0.06, 0.18], pos: [0, 0.22, 0] },
      { mat: 'cloth', kind: 'box', size: [0.22, 1.02, 0.05], pos: [0.08, 0.56, 0.08] },
      { mat: 'metal', kind: 'box', size: [0.1, 0.12, 0.1], pos: [-0.42, 1.2, 0] },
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
  beacon() {
    const parts = [
      { mat: 'wood', kind: 'cyl', size: [0.05, 3.0], pos: [0, 0, 0] },
      { mat: 'wood', kind: 'box', size: [0.7, 0.08, 0.08], pos: [-0.35, 2.51, 0] },
      { mat: 'cloth', kind: 'box', size: [0.34, 0.72, 0.02], pos: [-0.55, 1.81, 0] },
      { mat: 'metal', kind: 'box', size: [0.36, 0.06, 0.06], pos: [0.2, 2.75, 0] },
      { mat: 'cloth', kind: 'box', size: [0.14, 0.22, 0.14], pos: [0.37, 2.39, 0] },
    ];
    for (let i = 0; i < 5; i++) {
      const a = (i / 5) * Math.PI * 2;
      parts.push({ mat: 'stone', kind: 'box', size: [0.16, 0.14, 0.16], pos: [Math.cos(a) * 0.23, 0, Math.sin(a) * 0.23] });
    }
    return parts;
  },
  barricade() {
    return [
      { mat: 'wood', kind: 'box', size: [0.14, 1.2, 0.14], pos: [-0.92, 0, 0] },
      { mat: 'wood', kind: 'box', size: [0.14, 1.2, 0.14], pos: [0.92, 0, 0] },
      { mat: 'wood', kind: 'box', size: [1.86, 0.18, 0.08], pos: [0, 0.18, -0.06] },
      { mat: 'wood', kind: 'box', size: [1.86, 0.18, 0.08], pos: [0, 0.52, 0.05], rot: [0, 0, -4] },
      { mat: 'wood', kind: 'box', size: [1.86, 0.18, 0.08], pos: [0, 0.86, -0.04], rot: [0, 0, 3] },
      { mat: 'metal', kind: 'box', size: [0.08, 1.05, 0.18], pos: [-0.58, 0.05, 0.05] },
      { mat: 'metal', kind: 'box', size: [0.08, 1.05, 0.18], pos: [0.58, 0.05, 0.05] },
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
  const temp = [];
  const prepared = list.map((g) => {
    const ng = g.index ? g.toNonIndexed() : g;
    if (ng !== g) temp.push(ng); // caller disposes the originals; release these clones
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
  for (const g of temp) {
    try { g.dispose(); } catch (e) { /* already released */ }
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

// Distance from a point to the nearest polygon edge (0 on the edge).
function polygonEdgeDistance(x, y, poly) {
  let best = Infinity;
  for (let i = 0; i < poly.length; i++) {
    const [ax, ay] = poly[i];
    const [bx, by] = poly[(i + 1) % poly.length];
    const dx = bx - ax, dy = by - ay;
    const len2 = dx * dx + dy * dy;
    let t = len2 > 0 ? ((x - ax) * dx + (y - ay) * dy) / len2 : 0;
    t = Math.max(0, Math.min(1, t));
    const d = Math.hypot(ax + t * dx - x, ay + t * dy - y);
    if (d < best) best = d;
  }
  return best;
}

// Pure v1/v2 base save migration. Accepts legacy {type, cell:[gx,gy], rot, hp, tier}
// and the compact v2 shape {t,x,y,r,hp,tier} where x/y are quarter-cell ints.
// Optional opts.pieceTypes (Map or object keyed by type) gives exact piece HP.
export function migrateBaseSave(data, opts = {}) {
  const src = data && typeof data === 'object' ? data : {};
  const table = opts && opts.pieceTypes ? opts.pieceTypes : null;
  const recOf = (type) => {
    if (!table) return null;
    if (typeof table.get === 'function') return table.get(type) || null;
    return table[type] || null;
  };
  const pieces = [];
  for (const raw of Array.isArray(src.pieces) ? src.pieces : []) {
    if (pieces.length >= BASE_MAX_PIECES) break;
    if (!raw || typeof raw !== 'object') continue;
    const type = String(raw.t || raw.type || '');
    if (!type) continue;
    let x, y;
    if (Number.isFinite(Number(raw.x)) && Number.isFinite(Number(raw.y))) {
      x = Math.round(Number(raw.x));
      y = Math.round(Number(raw.y));
    } else if (Array.isArray(raw.cell) && raw.cell.length === 2 &&
      Number.isFinite(Number(raw.cell[0])) && Number.isFinite(Number(raw.cell[1]))) {
      x = Math.round(Number(raw.cell[0]) * 4);
      y = Math.round(Number(raw.cell[1]) * 4);
    } else continue;
    const r = raw.r !== undefined ? (raw.r ? 1 : 0) : (raw.rot ? 1 : 0);
    const tier = Math.max(1, Math.min(TIER_MAX, Math.round(Number(raw.tier)) || 1));
    const rec = recOf(type);
    const baseHp = rec && Number.isFinite(Number(rec.hp)) ? Number(rec.hp) : (DEFAULT_PIECE_HP[type] || 100);
    const maxHp = tierMaxHp(baseHp, tier);
    const hp = Number.isFinite(Number(raw.hp)) ? Math.max(0, Math.min(maxHp, Math.round(Number(raw.hp)))) : maxHp;
    pieces.push({ t: type, x, y, r, hp, tier });
  }
  return {
    version: BASE_VERSION,
    siteId: src.siteId != null ? String(src.siteId) : null,
    wild: !!src.wild,
    pieces,
  };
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
  // Visual seat height: may use a broader ground source than validation so a
  // saved piece never renders at y=0 while the terrain grid is still loading.
  const pieceGround = typeof opts.pieceGround === 'function' ? opts.pieceGround : sampleGround;
  const storage = opts.storage || null;
  const getPlayerPos = typeof opts.getPlayerPos === 'function' ? opts.getPlayerPos : null;
  const storageKey = opts.storageKey || BASE_STORAGE_KEY;
  // Optional extension hooks (base_build.js house kit): extra builders, an
  // overlap exception, post-validation rules, a small outside-lot tolerance
  // for edge-hugging walls, and a ghost height offset for lifted pieces.
  const extraBuilders = (opts.builders && typeof opts.builders === 'object') ? opts.builders : {};
  const builderOf = (type) => BUILDERS[type] || extraBuilders[type] || null;
  const overlapAllowed = typeof opts.overlapAllowed === 'function' ? opts.overlapAllowed : null;
  const validateExtra = typeof opts.validateExtra === 'function' ? opts.validateExtra : null;
  const outsidePad = Number.isFinite(opts.outsidePad) ? Math.max(0, Number(opts.outsidePad)) : 0;
  const onEvent = typeof opts.onEvent === 'function' ? opts.onEvent : null;
  const persist = typeof opts.persist === 'function' ? opts.persist : null;
  const isOpenOpt = typeof opts.isOpen === 'function' ? opts.isOpen : null;
  const allowWild = opts.allowWild !== false;
  const initialSiteId = opts.siteId || null;
  const initialWild = !!opts.wild;
  // Ground sampling is optional and must never throw into the game loop.
  const safeGround = (x, y) => {
    if (!sampleGround) return NaN;
    try {
      const z = sampleGround(x, y);
      return typeof z === 'number' && Number.isFinite(z) ? z : NaN;
    } catch (e) { return NaN; }
  };
  const safePieceGround = (x, y) => {
    if (!pieceGround) return NaN;
    try {
      const z = pieceGround(x, y);
      return typeof z === 'number' && Number.isFinite(z) ? z : NaN;
    } catch (e) { return NaN; }
  };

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
  const emitEvent = (type, payload) => {
    if (!onEvent) return;
    try { onEvent(type, payload || {}); } catch (e) { /* listener errors never break the loop */ }
  };
  const failHud = (reason, message, extra) => {
    const r = fail(reason, extra);
    if (message) r.message = message;
    emit('error', reason, r.message, extra);
    emitEvent('error:hud', { reason, message: r.message, source: 'structure' });
    return r;
  };

  let sites = [];
  let site = null; // active site record (first in file; selectSite(id) switches)
  let pieceTypes = new Map(); // type -> json record
  let loaded = false;
  let active = false;
  let pieces = []; // {type, cell:[gx,gy], rot:0|1, hp}
  let selectedIndex = -1;
  let ghostType = null;
  let ghostRot = 0;
  let ghostWorld = null; // {x,y} scene metres, last pointer position
  let lastGhostSig = '';
  // A failed boot read must not let the next placement overwrite the saved
  // layout. Cleared by a successful no-arg load() or an explicit reset().
  let saveBlocked = false;
  let hearth = (opts.hearth && typeof opts.hearth === 'object') ? { ...opts.hearth } : null;

  const group = new THREE.Group();
  group.name = 'base-system';
  scene.add(group);

  const materials = {};
  for (const [name, color] of Object.entries(PALETTE)) {
    materials[name] = new THREE.MeshLambertMaterial({ color });
  }
  const tintedMaterials = new Map(); // 'matName|tier|hpBucket' -> tinted Lambert material
  const modelMaterials = []; // cloned per-instance materials disposed on rebuild
  const mergedMeshes = new Map(); // key -> intact Mesh (rebuilt on change)
  const mergedRubbleMeshes = new Map(); // key -> squashed destroyed Mesh
  function lookedColor(srcColor, tier, hpFrac) {
    const c = srcColor.clone();
    const tl = tierLook(tier);
    if (tl && tl.mix > 0 && tl.target != null) c.lerp(new THREE.Color(tl.target), tl.mix);
    const dl = damageLook(hpFrac);
    if (dl && dl.mix > 0) c.lerp(new THREE.Color(dl.target), dl.mix);
    return c;
  }
  function tintedMaterial(key) {
    if (tintedMaterials.has(key)) return tintedMaterials.get(key);
    const [matName, tierStr, bucketStr] = String(key).split('|');
    const baseMat = materials[matName];
    if (!baseMat) return null;
    const mat = baseMat.clone();
    const tier = Math.max(1, Math.min(TIER_MAX, Number(tierStr) || 1));
    const hpFrac = Math.max(0, Math.min(1, (Number(bucketStr) || 0) / 10));
    mat.color.copy(lookedColor(baseMat.color, tier, hpFrac));
    tintedMaterials.set(key, mat);
    return mat;
  }
  const ghostMat = new THREE.MeshBasicMaterial({ color: 0x33ff66, transparent: true, opacity: 0.45, depthWrite: false });
  const ghostMesh = new THREE.Mesh(new THREE.BoxGeometry(1, 1, 1), ghostMat);
  ghostMesh.name = 'base-ghost';
  ghostMesh.visible = false;
  group.add(ghostMesh);

  // Optional new-model source: pieceModel(type, piece) returns an Object3D
  // template (e.g. a GLB scene) or null to use the old box/cylinder builder.
  // New models live in their own group so the old merged meshes and the draw
  // call count stay exactly as before when no new model is supplied.
  const pieceModel = typeof opts.pieceModel === 'function' ? opts.pieceModel : null;
  const modelGroup = new THREE.Group();
  modelGroup.name = 'base-model-pieces';
  group.add(modelGroup);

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
    for (const mesh of [...mergedMeshes.values(), ...mergedRubbleMeshes.values()]) {
      group.remove(mesh);
      mesh.geometry.dispose();
    }
    mergedMeshes.clear();
    mergedRubbleMeshes.clear();
    // Model clones share template geometry; their tinted materials are ours.
    for (const mat of modelMaterials) { try { mat.dispose(); } catch (e) { /* already released */ } }
    modelMaterials.length = 0;
    for (const node of [...modelGroup.children]) modelGroup.remove(node);
    const byMat = new Map();
    const rubbleByMat = new Map();
    for (const piece of pieces) {
      const rec = pieceTypes.get(piece.type);
      const builder = builderOf(piece.type);
      if (!rec || !builder) continue;
      const centre = cellCentre(piece.cell);
      const gz = safePieceGround(centre.x, centre.y);
      const isRubble = Number.isFinite(piece.hp) && piece.hp <= 0;
      const maxHp = tierMaxHp(rec, tierOf(piece));
      // New model for an intact piece; destroyed pieces keep the rubble pile.
      let custom = null;
      if (!isRubble && pieceModel) {
        try {
          custom = pieceModel(piece.type, { type: piece.type, cell: [...piece.cell], rot: piece.rot ? 1 : 0, hp: piece.hp, tier: tierOf(piece) });
        } catch (e) { custom = null; }
      }
      if (custom && typeof custom.clone === 'function') {
        const inst = custom.clone(true);
        inst.position.set(centre.x, Number.isFinite(gz) ? gz : 0, -centre.y);
        inst.rotation.y = piece.rot ? Math.PI / 2 : 0;
        const tier = tierOf(piece);
        const hpFrac = maxHp > 0 ? Math.max(0, Math.min(1, (piece.hp || 0) / maxHp)) : 0;
        inst.traverse(o => {
          if (!o.isMesh) return;
          o.castShadow = true; o.receiveShadow = true;
          const tintOne = (src) => {
            if (!src || !src.color) return src;
            const mat = src.clone();
            mat.color.copy(lookedColor(src.color, tier, hpFrac));
            modelMaterials.push(mat);
            return mat;
          };
          if (Array.isArray(o.material)) o.material = o.material.map(tintOne);
          else if (o.material) o.material = tintOne(o.material);
        });
        collapseStaticClone(inst);
        modelGroup.add(inst);
        continue;
      }
      const baseUp = Number.isFinite(gz) ? gz - 0.03 : 0;
      const rotM = new THREE.Matrix4().makeRotationY(piece.rot ? Math.PI / 2 : 0);
      const transM = new THREE.Matrix4().makeTranslation(centre.x, baseUp, -centre.y);
      const target = isRubble ? rubbleByMat : byMat;
      const tier = tierOf(piece);
      const hpFrac = maxHp > 0 ? Math.max(0, Math.min(1, (piece.hp || 0) / maxHp)) : 0;
      const bucket = Math.max(0, Math.min(10, Math.round(hpFrac * 10)));
      for (const part of builder()) {
        const g = partGeometry(part);
        if (isRubble) {
          // E3c-1: destroyed pieces draw as a low pile. partGeometry returns
          // local piece coords with the piece base at local y=0, so squash Y
          // around local zero before the piece is rotated and moved to the
          // site. The old code pivoted around the world ground height, then
          // translated by it again, which buried the rubble.
          g.scale(1, 0.3, 1);
        }
        g.applyMatrix4(rotM);
        g.applyMatrix4(transM);
        const key = `${part.mat}|${tier}|${bucket}`;
        if (!target.has(key)) target.set(key, []);
        target.get(key).push(g);
      }
    }
    const buildMerged = (map, prefix, dest) => {
      for (const [key, geoms] of map) {
        const [matName] = String(key).split('|');
        const merged = concatGeoms(geoms, THREE);
        for (const g of geoms) g.dispose();
        const mat = tintedMaterial(key);
        if (!mat) continue;
        const mesh = new THREE.Mesh(merged, mat);
        mesh.name = `base-${prefix}${key}`;
        mesh.matrixAutoUpdate = false;
        group.add(mesh);
        dest.set(key, mesh);
      }
    };
    buildMerged(byMat, '', mergedMeshes);
    buildMerged(rubbleByMat, 'rubble-', mergedRubbleMeshes);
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
    if (!rec || !builderOf(type)) return fail(BASE_REASONS.UNKNOWN_TYPE, { type });
    if (!Array.isArray(cell) || cell.length !== 2 || !cell.every(Number.isFinite)) {
      return fail(BASE_REASONS.BAD_DATA, { type, cell });
    }
    if (ignoreIndex < 0 && pieces.length >= BASE_MAX_PIECES) return fail(BASE_REASONS.CAP);
    const fp = footprint(type, cell, rot ? 1 : 0);
    for (const [cx, cy] of fp.corners) {
      if (pointInPolygon(cx, cy, site.polygon_m)) continue;
      // Edge-hugging walls/doors may sit a few centimetres past the lot line.
      if (outsidePad > 0 && polygonEdgeDistance(cx, cy, site.polygon_m) <= outsidePad) continue;
      return fail(BASE_REASONS.OUTSIDE_SITE, { type, cell, rot: rot ? 1 : 0 });
    }
    for (let i = 0; i < pieces.length; i++) {
      if (i === ignoreIndex) continue;
      const other = footprint(pieces[i].type, pieces[i].cell, pieces[i].rot);
      if (!other || !rectsOverlap(fp, other)) continue;
      if (overlapAllowed && overlapAllowed(type, fp, pieces[i].type, other, pieces[i])) continue;
      return fail(BASE_REASONS.OVERLAP, { type, cell, rot: rot ? 1 : 0, conflictsWith: i });
    }
    if (!sampleGround) return fail(BASE_REASONS.NO_GROUND, { type, cell });
    const pts = [...fp.corners, [fp.cx, fp.cy]];
    let mn = Infinity, mx = -Infinity;
    for (const [px, py] of pts) {
      const z = safeGround(px, py);
      if (!Number.isFinite(z)) return fail(BASE_REASONS.NO_GROUND, { type, cell });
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
    if (validateExtra) {
      let extra = null;
      try {
        extra = validateExtra(type, cell, rot ? 1 : 0, {
          site: { id: site.id },
          pieces: pieces.map((p, idx) => ({ type: p.type, cell: [p.cell[0], p.cell[1]], rot: p.rot ? 1 : 0, hp: p.hp, tier: tierOf(p), index: idx })),
          footprint: (t, c, r) => footprint(t, c, r ? 1 : 0),
          cellAt, gridM: BASE_GRID_M,
        });
      } catch (e) { extra = null; }
      if (extra && extra.ok === false) return { ...fail(extra.reason || BASE_REASONS.OVERLAP, extra), ...extra };
    }
    return okMsg({ type, cell: [cell[0], cell[1]], rot: rot ? 1 : 0, footprint: fp });
  }

  // ---- persistence --------------------------------------------------------
  function serializePiece(p) {
    const tier = tierOf(p);
    const rec = pieceTypes.get(p.type);
    const maxHp = tierMaxHp(rec, tier);
    const hp = Number.isFinite(Number(p.hp)) ? Math.max(0, Math.min(maxHp, Math.round(Number(p.hp)))) : maxHp;
    const out = {
      t: p.type,
      x: Math.round(p.cell[0] * 4),
      y: Math.round(p.cell[1] * 4),
      r: p.rot ? 1 : 0,
      hp,
      tier,
    };
    // Non-enumerable aliases keep the old game.js repair/upgrade helpers
    // working without bloating the saved JSON (JSON.stringify skips these).
    Object.defineProperties(out, {
      type: { get() { return this.t; }, enumerable: false },
      cell: { get() { return [this.x / 4, this.y / 4]; }, enumerable: false },
    });
    return out;
  }
  function serialize() {
    return {
      version: BASE_VERSION,
      siteId: site ? site.id : null,
      wild: !!(site && site.wild),
      pieces: pieces.map(serializePiece),
      hearth: hearth ? { ...hearth } : null,
    };
  }
  function save() {
    if (persist) {
      try {
        const r = persist();
        if (r === false || (r && r.ok === false)) {
          emit('error', BASE_REASONS.STORAGE, (r && r.message) || 'Saving base failed');
          return false;
        }
        return true;
      } catch (e) {
        emit('error', BASE_REASONS.STORAGE, `Saving base failed: ${e && e.message ? e.message : e}`);
        return false;
      }
    }
    if (!storage) return true; // in-memory only; documented, not an error
    if (saveBlocked) {
      emit('error', BASE_REASONS.STORAGE, 'Saving blocked: the saved base could not be loaded (reset to overwrite)');
      return false;
    }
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
    const type = raw.t || raw.type;
    const rec = pieceTypes.get(type);
    if (!rec || !builderOf(type)) return null;
    let cell = null;
    if (Number.isFinite(Number(raw.x)) && Number.isFinite(Number(raw.y))) {
      cell = [Number(raw.x) / 4, Number(raw.y) / 4];
    } else if (Array.isArray(raw.cell) && raw.cell.length === 2 && raw.cell.every(Number.isFinite)) {
      cell = [raw.cell[0], raw.cell[1]];
    }
    if (!cell || !Number.isFinite(cell[0]) || !Number.isFinite(cell[1])) return null;
    // An explicit hp (incl. 0 = destroyed rubble) persists clamped to 0..max;
    // only a missing/non-finite hp means legacy full hp.
    const tier = Math.max(1, Math.min(TIER_MAX, Math.round(Number(raw.tier)) || 1));
    const maxHp = tierMaxHp(rec, tier);
    const hp = Number.isFinite(Number(raw.hp)) ? Math.max(0, Math.min(maxHp, Number(raw.hp))) : maxHp;
    const rot = raw.r !== undefined ? (raw.r ? 1 : 0) : (raw.rot ? 1 : 0);
    return { type, cell, rot, hp, tier };
  }
  // load() with no argument reads storage; load(data) takes a serialize() or
  // legacy v1 shape. Both v1 and v2 are accepted.
  function load(data) {
    let raw = data;
    const fromStorage = raw === undefined;
    if (fromStorage) {
      if (!storage) { saveBlocked = false; pieces = []; selectedIndex = -1; hearth = null; rebuildMeshes(); return okMsg(); }
      let text = null;
      try { text = storage.getItem(storageKey); } catch (e) {
        saveBlocked = true;
        emit('error', BASE_REASONS.STORAGE, `Reading saved base failed: ${e && e.message ? e.message : e}`);
        return fail(BASE_REASONS.STORAGE);
      }
      if (text == null) { saveBlocked = false; pieces = []; selectedIndex = -1; hearth = null; rebuildMeshes(); return okMsg({ empty: true }); }
      try { raw = JSON.parse(text); } catch (e) {
        saveBlocked = true;
        emit('error', BASE_REASONS.BAD_DATA, `Saved base is corrupt JSON: ${e && e.message ? e.message : e}`);
        return fail(BASE_REASONS.BAD_DATA);
      }
    }
    if (!loaded || !site) return fail(BASE_REASONS.NOT_READY);
    if (!raw || typeof raw !== 'object' || !Array.isArray(raw.pieces) || (raw.version !== 1 && raw.version !== 2)) {
      if (fromStorage) saveBlocked = true;
      emit('error', BASE_REASONS.BAD_DATA, `Saved base has wrong shape or version (expected version ${BASE_VERSION})`);
      return fail(BASE_REASONS.BAD_DATA);
    }
    if (raw.siteId != null && raw.siteId !== site.id) {
      if (fromStorage) saveBlocked = true;
      emit('error', BASE_REASONS.BAD_DATA, `Saved base is for site "${raw.siteId}", this site is "${site.id}"`);
      return fail(BASE_REASONS.BAD_DATA);
    }
    if (fromStorage) saveBlocked = false;
    const migrated = migrateBaseSave(raw, { pieceTypes });
    const next = [];
    let skipped = 0;
    for (const rawPiece of migrated.pieces) {
      let p = normalizePiece(rawPiece);
      if (!p) { skipped++; continue; }
      if (next.length >= BASE_MAX_PIECES) { skipped++; continue; }
      next.push(p);
    }
    pieces = next;
    selectedIndex = -1;
    hearth = null;
    if (raw.hearth && typeof raw.hearth === 'object') {
      const h = raw.hearth;
      const idx = Math.round(Number(h.pieceIndex));
      if (Number.isFinite(idx) && idx >= 0 && idx < pieces.length) {
        hearth = { siteId: site.id, pieceIndex: idx, tier: tierOf(pieces[idx]) };
      }
    }
    rebuildMeshes();
    if (skipped > 0) emit('error', BASE_REASONS.BAD_DATA, `Skipped ${skipped} invalid saved piece(s)`);
    return okMsg({ loaded: pieces.length, skipped, migrated: raw.version === 1 });
  }
  function reset() {
    pieces = [];
    selectedIndex = -1;
    hearth = null;
    saveBlocked = false; // an explicit reset is allowed to overwrite a bad save
    rebuildMeshes();
    save();
    emit('info', BASE_REASONS.OK, 'Base cleared');
    return okMsg();
  }

  function piecesSnapshot() {
    return pieces.map((p) => ({ type: p.type, cell: [...p.cell], rot: p.rot ? 1 : 0, hp: p.hp, tier: tierOf(p) }));
  }
  function restoreSnapshot(snapshot) {
    pieces = snapshot.map((p) => ({ type: p.type, cell: [...p.cell], rot: p.rot ? 1 : 0, hp: p.hp, tier: tierOf(p) }));
    rebuildMeshes();
  }
  function isOpenPiece(p, openFn) {
    const fn = openFn || isOpenOpt;
    if (!fn) return false;
    try {
      return !!fn({ type: p.type, cell: [...p.cell], rot: p.rot ? 1 : 0, hp: p.hp, tier: tierOf(p) });
    } catch (e) { return false; }
  }

  // ---- damage, repair, upgrade ---------------------------------------------
  function applyDamage(entries) {
    if (!loaded || !site) return fail(BASE_REASONS.NOT_READY);
    const list = Array.isArray(entries) ? entries : (entries && typeof entries === 'object' ? [entries] : []);
    const byIndex = new Map();
    for (const e of list) {
      const idx = e && Math.round(Number(e.index));
      const amt = e && Number(e.amount);
      if (!Number.isFinite(idx) || idx < 0 || idx >= pieces.length || !Number.isFinite(amt) || amt <= 0) continue;
      byIndex.set(idx, (byIndex.get(idx) || 0) + amt);
    }
    if (!byIndex.size) return { ok: true, applied: [] };
    const snapshot = piecesSnapshot();
    const selBefore = selectedIndex;
    const applied = [];
    for (const [idx, amt] of byIndex) {
      const p = pieces[idx];
      if (!p) continue;
      const rec = pieceTypes.get(p.type);
      const tier = tierOf(p);
      const maxHp = tierMaxHp(rec, tier);
      const before = Number.isFinite(Number(p.hp)) ? Math.max(0, Math.min(maxHp, Number(p.hp))) : maxHp;
      const after = Math.max(0, Math.min(maxHp, before - amt));
      if (after === before) continue;
      p.hp = after;
      p.tier = tier;
      applied.push({
        index: idx, type: p.type, label: (rec && rec.label) || p.type,
        amount: Math.round(before - after), hp: after, maxHp, tier, destroyed: after <= 0,
      });
    }
    if (!applied.length) return { ok: true, applied: [] };
    if (!save()) {
      restoreSnapshot(snapshot);
      selectedIndex = selBefore;
      emitEvent('error:hud', { reason: 'storage', message: 'Damage not saved', source: 'structure' });
      return { ok: false, reason: 'storage', message: 'Damage not saved — reverted', applied: [] };
    }
    rebuildMeshes();
    selectedIndex = selBefore < pieces.length ? selBefore : -1;
    for (const a of applied) {
      emitEvent('piece:damaged', a);
      if (a.destroyed) emitEvent('piece:destroyed', a);
    }
    return { ok: true, applied };
  }

  function repairPiece(index) {
    if (!loaded || !site) return fail(BASE_REASONS.NOT_READY);
    const idx = Math.round(Number(index));
    const p = Number.isFinite(idx) ? pieces[idx] : null;
    if (!p) return failHud('no-selection', 'Select a piece to repair');
    const rec = pieceTypes.get(p.type);
    const tier = tierOf(p);
    const maxHp = tierMaxHp(rec, tier);
    const hp = Number.isFinite(Number(p.hp)) ? Math.max(0, Math.min(maxHp, Number(p.hp))) : maxHp;
    if (hp >= maxHp) return failHud('full-hp', ((rec && rec.label) || p.type) + ' is already undamaged');
    const cost = repairCostFor(rec, tier, hp);
    const snapshot = piecesSnapshot();
    const selBefore = selectedIndex;
    p.hp = maxHp;
    p.tier = tier;
    if (!save()) {
      restoreSnapshot(snapshot);
      selectedIndex = selBefore;
      emitEvent('error:hud', { reason: 'storage', message: 'Repair not saved', source: 'structure' });
      return { ok: false, reason: 'storage', message: 'Repair not saved — not charged' };
    }
    rebuildMeshes();
    selectedIndex = selBefore;
    const payload = { index: idx, type: p.type, hp: maxHp, maxHp, cost };
    emitEvent('piece:repaired', payload);
    return { ok: true, ...payload };
  }

  function upgradePiece(index, toTier) {
    if (!loaded || !site) return fail(BASE_REASONS.NOT_READY);
    const idx = Math.round(Number(index));
    const p = Number.isFinite(idx) ? pieces[idx] : null;
    if (!p) return failHud('no-selection', 'Select a piece to upgrade');
    const rec = pieceTypes.get(p.type);
    const tier = tierOf(p);
    if (tier >= TIER_MAX) return failHud('max-tier', ((rec && rec.label) || p.type) + ' is already Tier ' + TIER_MAX);
    const target = toTier === undefined ? tier + 1 : Math.round(Number(toTier));
    if (!Number.isFinite(target) || target <= tier) return failHud('tier', 'Pick a higher tier');
    if (target > TIER_MAX) return failHud('max-tier', 'Maximum tier is ' + TIER_MAX);
    if (!(Number(p.hp) > 0)) return failHud('rubble', 'Repair the rubble before upgrading it');
    const oldMax = tierMaxHp(rec, tier);
    const newMax = tierMaxHp(rec, target);
    const oldHp = Math.max(0, Math.min(oldMax, Number.isFinite(Number(p.hp)) ? Number(p.hp) : oldMax));
    let cost = {};
    for (let t = tier + 1; t <= target; t++) {
      for (const [k, v] of Object.entries(upgradeCost(rec, t))) cost[k] = (cost[k] || 0) + v;
    }
    const newHp = Math.max(1, Math.min(newMax, Math.round((oldHp / oldMax) * newMax)));
    const snapshot = piecesSnapshot();
    const selBefore = selectedIndex;
    p.tier = target;
    p.hp = newHp;
    if (!save()) {
      restoreSnapshot(snapshot);
      selectedIndex = selBefore;
      emitEvent('error:hud', { reason: 'storage', message: 'Upgrade not saved', source: 'structure' });
      return { ok: false, reason: 'storage', message: 'Upgrade not saved — not charged' };
    }
    rebuildMeshes();
    selectedIndex = selBefore;
    const payload = { index: idx, type: p.type, fromTier: tier, tier: target, hp: newHp, maxHp: newMax, cost };
    emitEvent('piece:upgraded', payload);
    return { ok: true, ...payload };
  }

  // ---- support, hearth, collision ------------------------------------------
  function findFloorBelow(p) {
    if (!p) return null;
    if (p.type === 'floor') return p;
    const fp = footprint(p.type, p.cell, p.rot);
    if (!fp) return null;
    for (const q of pieces) {
      if (q.type !== 'floor') continue;
      const ffp = footprint('floor', q.cell, 0);
      if (!ffp) continue;
      const sameCentre = Math.abs(ffp.cx - fp.cx) <= 0.2 && Math.abs(ffp.cy - fp.cy) <= 0.2;
      const onEdge = (p.type === 'wall' || p.type === 'door') && (
        (Math.abs(ffp.cx - fp.cx) <= 0.2 && Math.abs(Math.abs(ffp.cy - fp.cy) - ffp.hd) <= 0.2) ||
        (Math.abs(ffp.cy - fp.cy) <= 0.2 && Math.abs(Math.abs(ffp.cx - fp.cx) - ffp.hw) <= 0.2)
      );
      if (sameCentre || onEdge) return q;
    }
    return null;
  }
  function getSupport(pieceIndex) {
    const idx = Math.round(Number(pieceIndex));
    const p = Number.isFinite(idx) ? pieces[idx] : null;
    if (!p) return { ok: false, floorBelow: false, sides: 0, roofOk: false, reason: 'no-selection' };
    const floor = findFloorBelow(p);
    let sides = 0;
    if (floor) {
      const indexed = pieces.map((q, i) => ({ type: q.type, cell: [...q.cell], rot: q.rot ? 1 : 0, index: i }));
      try {
        sides = roofSideCount(floor, indexed, {
          footprint: (t, c, r) => footprint(t, c, r ? 1 : 0),
          pieces: indexed,
        });
      } catch (e) { sides = 0; }
    }
    return { ok: true, floorBelow: !!floor, sides, roofOk: !!floor && sides >= 2 };
  }
  function getHearth() {
    if (!hearth) return null;
    if (site && hearth.siteId && hearth.siteId !== site.id) return null;
    return { ...hearth };
  }
  function claimHearth(siteId, pieceIndex) {
    if (!site) return fail(BASE_REASONS.NOT_READY);
    const sid = siteId || site.id;
    if (sid !== site.id) return failHud('bad-data', 'Hearth must be on the active site');
    const idx = Math.round(Number(pieceIndex));
    if (!Number.isFinite(idx) || idx < 0 || idx >= pieces.length) return failHud('no-selection', 'Select a piece for the hearth');
    hearth = { siteId: sid, pieceIndex: idx, tier: tierOf(pieces[idx]) };
    save();
    return okMsg({ hearth: { ...hearth } });
  }
  function getCollisionRects(collisionOpts = {}) {
    const out = [];
    const openFn = collisionOpts && collisionOpts.isOpen ? collisionOpts.isOpen : null;
    for (let i = 0; i < pieces.length; i++) {
      const p = pieces[i];
      if (!(Number(p.hp) > 0)) continue; // rubble never collides
      if (isOpenPiece(p, openFn)) continue; // open gate/door passes
      const fp = footprint(p.type, p.cell, p.rot);
      if (!fp) continue;
      out.push({
        index: i,
        type: p.type,
        rect: { cx: fp.cx, cy: fp.cy, w: fp.w, d: fp.d },
        solid: !WALKTHROUGH_TYPES.has(p.type),
      });
    }
    return out;
  }

  // ---- wild claim / sites ---------------------------------------------------
  function insideTown(x, y) {
    if (typeof opts.insideTown === 'function') return !!opts.insideTown(x, y);
    const b = opts.townBounds || (Array.isArray(opts.town) && opts.town.length === 4 && opts.town.every(Number.isFinite) ? opts.town : null);
    if (Array.isArray(b) && b.length === 4) return x >= Math.min(b[0], b[2]) && x <= Math.max(b[0], b[2]) && y >= Math.min(b[1], b[3]) && y <= Math.max(b[1], b[3]);
    if (b && typeof b === 'object') return x >= Number(b.minX) && x <= Number(b.maxX) && y >= Number(b.minY) && y <= Number(b.maxY);
    const poly = opts.townPolygon || (Array.isArray(opts.town) && opts.town.length >= 3 ? opts.town : null);
    if (Array.isArray(poly) && poly.length >= 3) return pointInPolygon(x, y, poly);
    return true;
  }
  function createWildSite(claim = {}) {
    if (!allowWild) return failHud('wild-unsupported', 'Wild claims are off in this run');
    const x = Number(claim.x), y = Number(claim.y);
    if (!Number.isFinite(x) || !Number.isFinite(y)) return failHud('no-ground', 'Stand on open ground to claim a wild site');
    if (!sampleGround) return failHud('no-ground', 'Ground height is not available here');
    const hw = 6, hd = 8;
    const corners = [[x - hw, y - hd], [x + hw, y - hd], [x + hw, y + hd], [x - hw, y + hd]];
    for (const [cx, cy] of corners) {
      if (!insideTown(cx, cy)) return failHud('outside-town', 'Wild claims must be inside the town limits');
    }
    let mn = Infinity, mx = -Infinity;
    const pts = [...corners, [x, y]];
    for (const [px, py] of pts) {
      const z = safeGround(px, py);
      if (!Number.isFinite(z)) return failHud('no-ground', 'No ground height across the wild lot');
      mn = Math.min(mn, z); mx = Math.max(mx, z);
    }
    if (mx - mn > BASE_MAX_SLOPE_M) return failHud('slope', 'Wild lot ground is too steep');
    const id = `wild-${Math.round(x)}-${Math.round(y)}`;
    const site = {
      id,
      name: 'Wild claim',
      conf: 'player',
      note: 'Player-cleared 12 x 16 m wild lot',
      wild: true,
      heading: Number.isFinite(Number(claim.heading)) ? Number(claim.heading) : 0,
      centre_m: [x, y],
      origin_m: [x - hw, y - hd],
      size_m: [12, 16],
      polygon_m: corners,
    };
    return okMsg({ site, siteId: id });
  }
  function claimSite(claim = {}) {
    if (!loaded) return fail(BASE_REASONS.NOT_READY);
    if (claim.wild) {
      const pos = claim.playerPos || claim;
      const r = createWildSite({ x: pos.x, y: pos.y, heading: claim.heading });
      if (!r.ok) return r;
      const existing = sites.find((s) => s.id === r.site.id);
      if (!existing) sites.push(r.site);
      const prev = site ? site.id : null;
      site = existing || r.site;
      pieces = [];
      selectedIndex = -1;
      clearGhost();
      lastGhostSig = '';
      rebuildMeshes();
      emitEvent('base:claimed', { siteId: site.id, wild: true });
      if (prev !== site.id) emitEvent('base:site-changed', { siteId: site.id, previous: prev });
      return okMsg({ siteId: site.id, site: { ...site, polygon_m: site.polygon_m.map((p) => [...p]) } });
    }
    const sid = claim.siteId || claim.id;
    const rec = sites.find((s) => s.id === sid);
    if (!rec) return failHud(BASE_REASONS.BAD_DATA, 'Unknown base site', { siteId: sid });
    const prev = site ? site.id : null;
    site = rec;
    pieces = [];
    selectedIndex = -1;
    clearGhost();
    lastGhostSig = '';
    rebuildMeshes();
    emitEvent('base:claimed', { siteId: sid });
    if (prev !== sid) emitEvent('base:site-changed', { siteId: sid, previous: prev });
    return okMsg({ siteId: sid, site: { ...rec, polygon_m: rec.polygon_m.map((p) => [...p]) } });
  }

  // ---- placement ----------------------------------------------------------
  function tryPlace(type, cell, rot) {
    if (!active) { const r = fail(BASE_REASONS.NOT_ACTIVE); emit('error', r.reason, r.message, { type, cell, rot }); return r; }
    const v = validate(type, cell, rot ? 1 : 0);
    if (!v.ok) { emit('error', v.reason, v.message, { type, cell, rot: rot ? 1 : 0 }); return v; }
    const rec = pieceTypes.get(type);
    const hp = tierMaxHp(rec, 1);
    pieces.push({ type, cell: [cell[0], cell[1]], rot: rot ? 1 : 0, hp, tier: 1 });
    selectedIndex = pieces.length - 1;
    rebuildMeshes();
    save();
    emitEvent('piece:placed', { index: selectedIndex, type, cell: [cell[0], cell[1]], rot: rot ? 1 : 0, tier: 1, hp });
    emit('ok', BASE_REASONS.OK, `Placed ${rec.label || type}`, { type, cell: v.cell, rot: v.rot, index: selectedIndex });
    refreshGhost(true);
    return { ...okMsg({ type, cell: v.cell, rot: v.rot, index: selectedIndex }) };
  }
  function tryPlaceAt(x, y) {
    if (!ghostType) { const r = fail(BASE_REASONS.UNKNOWN_TYPE); emit('error', r.reason, 'No piece type selected for placement'); return r; }
    const cell = cellAt(x, y);
    if (!cell) { const r = fail(BASE_REASONS.NOT_READY); emit('error', r.reason, r.message); return r; }
    const first = tryPlace(ghostType, cell, ghostRot);
    if (first && first.ok) return first;
    // Forgiving confirm: a near-miss tap tries the neighbouring snap cells
    // before refusing, so a thumb a few centimetres off still sets the piece.
    // House floors/roofs snap to whole cells and walls/doors to half-cells.
    const step = ghostType === 'floor' || ghostType === 'roof' ? 1
      : ghostType === 'wall' || ghostType === 'door' ? 0.5 : 0.25;
    const snapTo = (v) => Math.round(v / step) * step;
    const bx = snapTo(cell[0]), by = snapTo(cell[1]);
    const nudges = [[0, 0], [step, 0], [-step, 0], [0, step], [0, -step], [step, step], [-step, step], [step, -step], [-step, -step]];
    for (const [dx, dy] of nudges) {
      const next = [bx + dx, by + dy];
      if (next[0] === cell[0] && next[1] === cell[1]) continue;
      const v = validate(ghostType, next, ghostRot);
      if (v && v.ok) return tryPlace(ghostType, next, ghostRot);
    }
    return first;
  }
  function moveSelectedTo(x, y) {
    if (selectedIndex < 0 || selectedIndex >= pieces.length) {
      const r = fail(BASE_REASONS.NO_SELECTION); emit('error', r.reason, r.message); return r;
    }
    const p = pieces[selectedIndex];
    const cell = cellAt(x, y);
    if (!cell) { const r = fail(BASE_REASONS.NOT_READY); emit('error', r.reason, r.message); return r; }
    const v = validate(p.type, cell, p.rot, selectedIndex);
    if (!v.ok) { emit('error', v.reason, v.message, { type: p.type, cell }); return v; }
    p.cell = [cell[0], cell[1]];
    rebuildMeshes();
    save();
    emitEvent('piece:placed', { index: selectedIndex, type: p.type, cell: [...p.cell], rot: p.rot ? 1 : 0, tier: tierOf(p), hp: p.hp, moved: true });
    emit('ok', BASE_REASONS.OK, `Moved ${p.type}`, { type: p.type, cell: p.cell, rot: p.rot, index: selectedIndex });
    return okMsg({ type: p.type, cell: [...p.cell], rot: p.rot, index: selectedIndex, moved: true });
  }
  function findPieceAt(x, y) {
    // Pick the smallest footprint under the tap (walls/doors over their floor
    // and roof), ties to the newest piece (roof over floor, prop over floor).
    let best = -1, bestArea = Infinity;
    for (let i = 0; i < pieces.length; i++) {
      const fp = footprint(pieces[i].type, pieces[i].cell, pieces[i].rot);
      if (!fp || !pointInRect(x, y, fp)) continue;
      const area = fp.w * fp.d;
      if (area < bestArea - 1e-6 || (Math.abs(area - bestArea) <= 1e-6 && i > best)) {
        best = i; bestArea = area;
      }
    }
    return best;
  }
  function selectAt(x, y) {
    selectedIndex = findPieceAt(x, y);
    if (selectedIndex >= 0) {
      const p = pieces[selectedIndex];
      emitEvent('piece:selected', { index: selectedIndex, type: p.type, cell: [...p.cell], rot: p.rot ? 1 : 0, tier: tierOf(p), hp: p.hp });
      return { ...p, cell: [...p.cell], index: selectedIndex };
    }
    return null;
  }
  function removeSelected() {
    if (selectedIndex < 0 || selectedIndex >= pieces.length) {
      const r = fail(BASE_REASONS.NO_SELECTION); emit('error', r.reason, r.message); return r;
    }
    const removedIndex = selectedIndex;
    const removed = pieces.splice(selectedIndex, 1)[0];
    selectedIndex = -1;
    if (hearth && (!hearth.siteId || !site || hearth.siteId === site.id)) {
      if (hearth.pieceIndex === removedIndex) hearth = null;
      else if (hearth.pieceIndex > removedIndex) hearth = { ...hearth, pieceIndex: hearth.pieceIndex - 1 };
      if (hearth && (hearth.pieceIndex < 0 || hearth.pieceIndex >= pieces.length)) hearth = null;
    }
    rebuildMeshes();
    save();
    emitEvent('piece:removed', { index: removedIndex, type: removed.type, cell: [...removed.cell], rot: removed.rot ? 1 : 0, tier: tierOf(removed), hp: removed.hp });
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

  // ---- ghost ---------------------------------------------------------------
  function refreshGhost(force) {
    if (!active || !ghostType || !ghostWorld || !loaded || !site) { ghostMesh.visible = false; lastGhostSig = ''; return null; }
    const cell = cellAt(ghostWorld.x, ghostWorld.y);
    const v = validate(ghostType, cell, ghostRot);
    const rec = pieceTypes.get(ghostType);
    const fp = rec ? footprint(ghostType, cell, ghostRot) : null;
    if (!fp) { ghostMesh.visible = false; return v; }
    const gz = safeGround(fp.cx, fp.cy);
    ghostMesh.visible = true;
    const lift = Number(rec.ghostLift) || 0;
    ghostMesh.scale.set(fp.w, rec.h || 0.5, fp.d);
    ghostMesh.position.set(fp.cx, (Number.isFinite(gz) ? gz : 0) + lift + (rec.h || 0.5) / 2, -fp.cy);
    ghostMat.color.setHex(v.ok ? 0x33ff66 : 0xff4444);
    ghostMat.opacity = v.ok ? 0.5 : 0.62;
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
    if (!Number.isFinite(x) || !Number.isFinite(y)) {
      clearGhost();
      const r = fail(BASE_REASONS.BAD_DATA, { message: 'Invalid pointer position' });
      emit('error', r.reason, r.message, { ghost: true });
      return r;
    }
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
        opts.sitesData ? Promise.resolve(opts.sitesData) : fetchJson('../data/game/base_sites.json'),
        opts.piecesData ? Promise.resolve(opts.piecesData) : fetchJson('../data/game/base_pieces.json'),
      ]);
      if (!sitesData || !Array.isArray(sitesData.sites) || !sitesData.sites.length) throw new Error('base_sites.json has no sites[]');
      if (!piecesData || !Array.isArray(piecesData.pieces) || !piecesData.pieces.length) throw new Error('base_pieces.json has no pieces[]');
      sites = sitesData.sites;
      site = (initialSiteId && sites.find((s) => s.id === initialSiteId)) || (initialWild && sites.find((s) => s.wild)) || sites[0];
      for (const rec of piecesData.pieces) {
        if (rec && rec.type && builderOf(rec.type)) pieceTypes.set(rec.type, rec);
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
    isWild: () => !!(site && site.wild),
    // Phase C extension (SURVIVAL_SHELL_DESIGN §2): site listing + switching.
    // Additive only — save shape and BASE_VERSION unchanged. selectSite
    // clears the in-memory layout WITHOUT saving: the shell archives the old
    // site's serialize() first and load()s the new site's archive right
    // after, so an empty save can never clobber the active-site key.
    listSites: () => sites.map((s) => ({ ...s, polygon_m: s.polygon_m.map((p) => [...p]) })),
    selectSite(id) {
      const rec = sites.find((s) => s.id === id);
      if (!rec) return fail(BASE_REASONS.BAD_DATA, { siteId: id });
      const prev = site ? site.id : null;
      site = rec;
      pieces = [];
      selectedIndex = -1;
      clearGhost();
      lastGhostSig = '';
      rebuildMeshes();
      emitEvent('base:site-changed', { siteId: id, previous: prev });
      return okMsg({ siteId: id });
    },
    listTypes: () => [...pieceTypes.values()].map((r) => ({ ...r, tier: r.tier || 1, cost: { ...(r.cost || {}) } })),
    listPieces: () => pieces.map((p, i) => ({ ...p, cell: [...p.cell], index: i })),
    getPieceCount: () => pieces.length,
    // ghost / placement
    setGhostType, getGhostType: () => ghostType,
    getGhostRot: () => ghostRot,
    setGhostRot(r) { ghostRot = r ? 1 : 0; lastGhostSig = ''; return ghostRot; },
    clearSelection() { selectedIndex = -1; },
    rotateGhost, rotate: rotateGhost,
    setGhostWorld, clearGhost,
    getGhost: () => (ghostMesh.visible && ghostWorld
      ? { type: ghostType, rot: ghostRot, cell: cellAt(ghostWorld.x, ghostWorld.y), world: { ...ghostWorld }, valid: ghostMat.color.getHex() === 0x33ff66 }
      : null),
    validate, footprint, cellAt, worldToCell: cellAt,
    tryPlace, tryPlaceAt, moveSelectedTo,
    selectAt, getSelected: () => (selectedIndex >= 0 && pieces[selectedIndex] ? { ...pieces[selectedIndex], cell: [...pieces[selectedIndex].cell], index: selectedIndex } : null),
    removeSelected, removeAt, removeLast,
    rotateSelected, rotateAt,
    // multi-site / wild claim
    createWildSite, claimSite,
    // damage / repair / upgrade / support / hearth / collision
    applyDamage, repairPiece, upgradePiece, getSupport, getHearth, claimHearth, getCollisionRects,
    // persistence
    serialize, load, save, reset,
    // rendering accounting: tracked mesh-group count (ghost excluded).
    // Old intact pieces cost <=5 and rubble adds <=5 (E3c-1), so the cap is
    // <=10. Each new-model piece is one cloned group. This is NOT
    // renderer.info.render.calls (that includes every scene object).
    getDrawCalls: () => mergedMeshes.size + mergedRubbleMeshes.size + modelGroup.children.length,
    getMeshCount: () => mergedMeshes.size + mergedRubbleMeshes.size + modelGroup.children.length,
    // Re-clone new-model pieces after an external state change (the game uses
    // this when a gate opens/closes so the closed model is not left across an
    // open gateway). Old builders rebuild exactly as before.
    refreshModels: () => rebuildMeshes(),
    onMessage(cb) {
      listeners.add(cb);
      return () => listeners.delete(cb);
    },
  };
}
