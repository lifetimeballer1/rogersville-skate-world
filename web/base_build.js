// Phone-first base building slice (docs/LOOT_AND_BASE_DESIGN.md).
//
// New code lives here; web/base.js only gains small extension hooks
// (extra builders, overlap/placement hooks, outside tolerance, ghost lift,
// ghost rotation setter, clearSelection). This module owns:
//   - the four placeholder house pieces (floor, wall, door, roof) as meshes
//     and fallback builders, plus their placement rules;
//   - "claim this lot" state and world markers;
//   - the one-button phone build UI: picture tiles, affordances, player-
//     following ghost, nudge/rotate/drag controls and place.
//
// Slice 2 adds piece tiers, repair all, workbench recipes, stash summaries and
// the sound-free raid warning flash on the claimed marker.

import { TIER_MAX, tierOf, tierLabel, tierMaxHp, upgradeCost, repairCostFor } from './base_tiers.js';
import { recipesForTier } from './base_storage.js';

export const HOUSE_TYPES = ['floor', 'wall', 'door', 'roof'];
export const CLAIM_KEY = 'rsw.base.claim.v1';
const GRID_M = 2.0;
const NEAR = 0.06;

// ----------------------------------------------------------- house kit ----

function near(a, b, eps = NEAR) { return Math.abs(a - b) <= eps; }

function isWallType(t) { return t === 'wall' || t === 'door'; }

// Overlap exceptions for house pieces:
// - walls/doors sit on floor edges and overlap the floor; adjacent wall/door
//   corners overlap slightly, and duplicate edges are rejected by validateExtra.
// - roofs sit over floor/walls/doors/props; a second roof on the same cell is
//   rejected by overlapExact (roof vs roof).
// - floors may be placed under later pieces; two floors do not overlap.
// - props may sit on a floor and under a roof, but never inside walls/doors or
//   each other.
export function houseOverlapAllowed(a, fa, b, fb) {
  const aHouse = HOUSE_TYPES.includes(a);
  const bHouse = HOUSE_TYPES.includes(b);
  if (a === 'roof' && b === 'roof') return false;
  if (a === 'roof' || b === 'roof') return true; // roof over floor/wall/door/prop
  if (a === 'floor' && b === 'floor') return false;
  if (a === 'floor' || b === 'floor') return true; // floor under anything else
  if (isWallType(a) && isWallType(b)) return true; // corners; extra checks edge
  if (!aHouse || !bHouse) return false; // prop vs prop or prop vs wall/door
  return true;
}

function footprintOf(ctx, type, cell, rot) {
  try { return ctx.footprint(type, cell, rot ? 1 : 0); } catch (e) { return null; }
}

function floorPieceAt(ctx, cx, cy) {
  for (const p of ctx.pieces) {
    if (p.type !== 'floor') continue;
    const fp = footprintOf(ctx, p.type, p.cell, p.rot);
    if (!fp) continue;
    if (near(fp.cx, cx, 0.08) && near(fp.cy, cy, 0.08)) return p;
  }
  return null;
}

function edgePieceOn(floorFp, side, ctx, skipIndex = -1) {
  // side: 'n','s','e','w'. Returns the wall/door piece already on that edge.
  const def = {
    n: { x: floorFp.cx, y: floorFp.cy + floorFp.hd, rot: 0 },
    s: { x: floorFp.cx, y: floorFp.cy - floorFp.hd, rot: 0 },
    e: { x: floorFp.cx + floorFp.hw, y: floorFp.cy, rot: 1 },
    w: { x: floorFp.cx - floorFp.hw, y: floorFp.cy, rot: 1 },
  }[side];
  for (const p of ctx.pieces) {
    if (p.index === skipIndex || !isWallType(p.type)) continue;
    if ((p.rot ? 1 : 0) !== def.rot) continue;
    const fp = footprintOf(ctx, p.type, p.cell, p.rot);
    if (!fp) continue;
    if (near(fp.cx, def.x, 0.2) && near(fp.cy, def.y, 0.2)) return p;
  }
  return null;
}

export function roofSideCount(floorPiece, pieces, ctx, skipIndex = -1) {
  const fp = footprintOf(ctx, 'floor', floorPiece.cell, 0);
  if (!fp) return 0;
  const c = { ...ctx, pieces: pieces.map((p) => ({ ...p, index: p.index === undefined ? -1 : p.index })) };
  let n = 0;
  for (const side of ['n', 's', 'e', 'w']) {
    if (edgePieceOn(fp, side, c, skipIndex)) n++;
  }
  return n;
}

// Extra validation after base.js's generic checks (site bounds, overlap,
// slope, ground, player footprint, cap).
export function validateHousePlacement(type, cell, rot, ctx) {
  if (!HOUSE_TYPES.includes(type)) return null;
  const r = rot ? 1 : 0;
  if (!ctx || !Array.isArray(ctx.pieces) || typeof ctx.footprint !== 'function') return null;

  if (type === 'floor') {
    if (!near(cell[0], Math.round(cell[0]), 0.01) || !near(cell[1], Math.round(cell[1]), 0.01)) {
      return { ok: false, reason: 'grid', message: 'Floors snap to the 2 m grid' };
    }
    return null;
  }

  if (type === 'wall' || type === 'door') {
    if (!near(cell[0] * 2, Math.round(cell[0] * 2), 0.02) || !near(cell[1] * 2, Math.round(cell[1] * 2), 0.02)) {
      return { ok: false, reason: 'grid', message: 'Walls snap to floor edges' };
    }
    const fp = footprintOf(ctx, type, cell, r);
    if (!fp) return null;
    // Need an existing floor touching this edge, with the matching axis.
    let floorFp = null;
    if (r === 0) {
      const cx = fp.cx, cy = fp.cy;
      for (const p of ctx.pieces) {
        if (p.type !== 'floor') continue;
        const f = footprintOf(ctx, 'floor', p.cell, 0);
        if (!f) continue;
        if (near(f.cx, cx, 0.08) && (near(f.cy + f.hd, cy, 0.08) || near(f.cy - f.hd, cy, 0.08))) {
          floorFp = f; break;
        }
      }
    } else {
      const cx = fp.cx, cy = fp.cy;
      for (const p of ctx.pieces) {
        if (p.type !== 'floor') continue;
        const f = footprintOf(ctx, 'floor', p.cell, 0);
        if (!f) continue;
        if (near(f.cy, cy, 0.08) && (near(f.cx + f.hw, cx, 0.08) || near(f.cx - f.hw, cx, 0.08))) {
          floorFp = f; break;
        }
      }
    }
    if (!floorFp) {
      const anyFloor = ctx.pieces.some((p) => p.type === 'floor');
      return {
        ok: false,
        reason: 'floor-edge',
        message: anyFloor ? 'Walls and doors need to sit on a floor edge (rotate or nudge)'
          : 'Place a floor first — walls and doors sit on floor edges',
      };
    }
    // Duplicate wall/door on this edge?
    for (const p of ctx.pieces) {
      if (!isWallType(p.type) || (p.rot ? 1 : 0) !== r) continue;
      const op = footprintOf(ctx, p.type, p.cell, p.rot);
      if (op && near(op.cx, fp.cx, 0.2) && near(op.cy, fp.cy, 0.2)) {
        return { ok: false, reason: 'overlap', message: 'That edge already has a wall or door' };
      }
    }
    return null;
  }

  if (type === 'roof') {
    if (!near(cell[0], Math.round(cell[0]), 0.01) || !near(cell[1], Math.round(cell[1]), 0.01)) {
      return { ok: false, reason: 'grid', message: 'Roofs snap over a 2 m floor cell' };
    }
    const fp = footprintOf(ctx, 'roof', cell, r);
    if (!fp) return null;
    const floor = floorPieceAt(ctx, fp.cx, fp.cy);
    if (!floor) {
      return { ok: false, reason: 'floor-support', message: 'Roofs need a floor beneath them' };
    }
    for (const p of ctx.pieces) {
      if (p.type !== 'roof') continue;
      const op = footprintOf(ctx, p.type, p.cell, p.rot);
      if (op && near(op.cx, fp.cx, 0.2) && near(op.cy, fp.cy, 0.2)) {
        return { ok: false, reason: 'roof-duplicate', message: 'That cell already has a roof' };
      }
    }
    const sides = roofSideCount(floor, ctx.pieces, ctx);
    if (sides < 2) {
      return {
        ok: false,
        reason: 'roof-support',
        message: 'Roof needs 2 wall or door sides (' + sides + '/2)',
      };
    }
    return null;
  }
  return null;
}

function boxMesh(THREE, mat, sx, sy, sz, x, y, z) {
  const m = new THREE.Mesh(new THREE.BoxGeometry(sx, sy, sz), mat);
  m.position.set(x, y, z);
  m.castShadow = true;
  m.receiveShadow = true;
  return m;
}

export function createHouseKit(THREE) {
  if (!THREE) throw new Error('createHouseKit needs THREE');
  const mats = {
    wood: new THREE.MeshLambertMaterial({ color: 0x9a6a3f }),
    woodLight: new THREE.MeshLambertMaterial({ color: 0xb98854 }),
    woodDark: new THREE.MeshLambertMaterial({ color: 0x6f4828 }),
    door: new THREE.MeshLambertMaterial({ color: 0x7a4a2a }),
    metal: new THREE.MeshLambertMaterial({ color: 0x9aa3ad }),
    roof: new THREE.MeshLambertMaterial({ color: 0x6b4f3a }),
    roofTrim: new THREE.MeshLambertMaterial({ color: 0x4f3a2b }),
  };

  // Intact models. Local frame: x along w, y up, z along -b (same as base.js).
  const floorTpl = new THREE.Group();
  floorTpl.name = 'house-floor-placeholder';
  floorTpl.add(boxMesh(THREE, mats.woodDark, 2.0, 0.1, 2.0, 0, 0.05, 0));
  for (let i = 0; i < 5; i++) {
    floorTpl.add(boxMesh(THREE, i % 2 ? mats.wood : mats.woodLight, 1.9, 0.05, 0.36,
      0, 0.125, -0.76 + i * 0.38));
  }

  const wallTpl = new THREE.Group();
  wallTpl.name = 'house-wall-placeholder';
  wallTpl.add(boxMesh(THREE, mats.woodDark, 2.0, 0.18, 0.16, 0, 0.09, 0));
  wallTpl.add(boxMesh(THREE, mats.woodDark, 2.0, 0.18, 0.16, 0, 2.11, 0));
  for (let i = 0; i < 5; i++) {
    wallTpl.add(boxMesh(THREE, i % 2 ? mats.woodLight : mats.wood, 0.36, 1.82, 0.13,
      -0.8 + i * 0.4, 1.0, 0));
  }

  const doorTpl = new THREE.Group();
  doorTpl.name = 'house-door-placeholder';
  for (const x of [-0.93, 0.93]) {
    doorTpl.add(boxMesh(THREE, mats.woodDark, 0.16, 2.2, 0.2, x, 1.1, 0));
  }
  doorTpl.add(boxMesh(THREE, mats.woodDark, 2.0, 0.2, 0.2, 0, 2.1, 0));
  doorTpl.add(boxMesh(THREE, mats.door, 1.56, 1.98, 0.12, 0, 0.99, 0));
  doorTpl.add(boxMesh(THREE, mats.woodDark, 1.4, 0.1, 0.14, 0, 0.65, 0));
  doorTpl.add(boxMesh(THREE, mats.woodDark, 1.4, 0.1, 0.14, 0, 1.45, 0));
  doorTpl.add(boxMesh(THREE, mats.metal, 0.1, 0.1, 0.18, 0.5, 1.05, 0));

  const roofTpl = new THREE.Group();
  roofTpl.name = 'house-roof-placeholder';
  roofTpl.add(boxMesh(THREE, mats.roof, 2.0, 0.14, 2.0, 0, 2.29, 0));
  for (const x of [-0.93, 0.93]) {
    roofTpl.add(boxMesh(THREE, mats.roofTrim, 0.14, 0.1, 2.06, x, 2.21, 0));
  }
  for (const z of [-0.93, 0.93]) {
    roofTpl.add(boxMesh(THREE, mats.roofTrim, 2.06, 0.1, 0.14, 0, 2.21, z));
  }

  const templates = { floor: floorTpl, wall: wallTpl, door: doorTpl, roof: roofTpl };

  // Flat-colour fallback builders for open doors and destroyed rubble. Same
  // shape as web/base.js BUILDERS: pos is part base.
  const builders = {
    floor() {
      const parts = [{ mat: 'wood', kind: 'box', size: [2.0, 0.12, 2.0], pos: [0, 0, 0] }];
      for (let i = 0; i < 4; i++) {
        parts.push({ mat: i % 2 ? 'wood' : 'cloth', kind: 'box', size: [1.86, 0.05, 0.4],
          pos: [0, 0.13, -0.7 + i * 0.47] });
      }
      return parts;
    },
    wall() {
      const parts = [
        { mat: 'wood', kind: 'box', size: [2.0, 0.2, 0.14], pos: [0, 0, 0] },
        { mat: 'wood', kind: 'box', size: [2.0, 0.2, 0.14], pos: [0, 2.0, 0] },
      ];
      for (let i = 0; i < 5; i++) {
        parts.push({ mat: 'wood', kind: 'box', size: [0.34, 1.8, 0.12],
          pos: [-0.8 + i * 0.4, 0.2, 0] });
      }
      return parts;
    },
    // Open door: frame posts and header only, so the 1.6 m gap is passable.
    door() {
      return [
        { mat: 'wood', kind: 'box', size: [0.16, 2.2, 0.2], pos: [-0.93, 0, 0] },
        { mat: 'wood', kind: 'box', size: [0.16, 2.2, 0.2], pos: [0.93, 0, 0] },
        { mat: 'wood', kind: 'box', size: [2.0, 0.2, 0.2], pos: [0, 2.0, 0] },
      ];
    },
    roof() {
      const parts = [
        { mat: 'wood', kind: 'box', size: [2.0, 0.14, 2.0], pos: [0, 2.22, 0] },
      ];
      for (const x of [-0.93, 0.93]) {
        parts.push({ mat: 'soil', kind: 'box', size: [0.14, 0.1, 2.06], pos: [x, 2.2, 0] });
      }
      return parts;
    },
  };

  return {
    builders,
    overlapAllowed: houseOverlapAllowed,
    validateExtra: validateHousePlacement,
    templates,
    // Returns undefined for non-house types, null for an open door (use the
    // frame builder), or an Object3D template.
    modelFor(type, piece, isOpen) {
      if (!HOUSE_TYPES.includes(type)) return undefined;
      if (type === 'door') {
        let open = false;
        try { open = !!(isOpen && isOpen(piece)); } catch (e) { open = false; }
        return open ? null : templates.door;
      }
      return templates[type] || null;
    },
  };
}

// ------------------------------------------------------ claim + markers ----

function pointInPoly(x, y, poly) {
  if (!Array.isArray(poly) || poly.length < 3) return false;
  let inside = false;
  for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) {
    const xi = poly[i][0], yi = poly[i][1], xj = poly[j][0], yj = poly[j][1];
    if ((yi > y) !== (yj > y) && x < ((xj - xi) * (y - yi)) / (yj - yi) + xi) inside = !inside;
  }
  return inside;
}

function readJson(storage, key) {
  if (!storage) return null;
  try {
    const raw = storage.getItem(key);
    if (!raw) return null;
    return JSON.parse(raw);
  } catch (e) { return null; }
}

export function loadClaim(storage) {
  const d = readJson(storage, CLAIM_KEY);
  if (!d || typeof d !== 'object' || typeof d.siteId !== 'string' || !d.siteId) return null;
  return d.siteId;
}

export function saveClaim(storage, siteId) {
  if (!storage) return true;
  try {
    storage.setItem(CLAIM_KEY, JSON.stringify({ version: 1, siteId: String(siteId || ''), at: Date.now() }));
    return true;
  } catch (e) { return false; }
}

function inferClaim(storage, sites) {
  const have = (id) => !!(id && sites.some((s) => s.id === id));
  const saved = loadClaim(storage);
  if (have(saved)) return saved;
  // Fallback: an existing saved base layout already pins a site id.
  const layout = readJson(storage, 'rsw.base.v1');
  if (layout && have(layout.siteId)) return layout.siteId;
  return null;
}

function makeLabelTexture(THREE, text, bg, fg) {
  const canvas = document.createElement('canvas');
  canvas.width = 256; canvas.height = 72;
  const g = canvas.getContext('2d');
  g.clearRect(0, 0, 256, 72);
  const r = 16;
  g.fillStyle = bg;
  g.beginPath();
  g.moveTo(r, 4); g.lineTo(256 - r, 4); g.quadraticCurveTo(252, 4, 252, 4 + r);
  g.lineTo(252, 68 - r); g.quadraticCurveTo(252, 68, 252 - r, 68);
  g.lineTo(r, 68); g.quadraticCurveTo(4, 68, 4, 68 - r);
  g.lineTo(4, 4 + r); g.quadraticCurveTo(4, 4, r, 4);
  g.closePath(); g.fill();
  g.strokeStyle = fg; g.lineWidth = 2; g.stroke();
  g.fillStyle = fg;
  g.font = '800 30px system-ui, sans-serif';
  g.textAlign = 'center'; g.textBaseline = 'middle';
  g.fillText(text, 128, 37);
  const tex = new THREE.CanvasTexture(canvas);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.needsUpdate = true;
  return tex;
}

// --------------------------------------------------------------- UI DOM ----

const ART = {
  floor: '<rect x="4" y="16" width="56" height="20" rx="2" fill="#a97645"/><path d="M4 23h56M4 30h56M18 16v20M32 16v20M46 16v20" stroke="#6f4828" stroke-width="2"/>',
  wall: '<rect x="10" y="4" width="44" height="36" fill="#b98854"/><path d="M18 4v36M26 4v36M34 4v36M42 4v36M50 4v36" stroke="#7a4e2b" stroke-width="2"/><rect x="10" y="4" width="44" height="5" fill="#8a5a33"/><rect x="10" y="35" width="44" height="5" fill="#8a5a33"/>',
  door: '<rect x="17" y="2" width="30" height="38" rx="2" fill="#8a5a33"/><rect x="22" y="7" width="20" height="28" fill="#b98854"/><path d="M22 21h20M22 29h20" stroke="#7a4e2b" stroke-width="2"/><circle cx="38" cy="22" r="2.4" fill="#efe6c6"/>',
  roof: '<path d="M3 26L32 5l29 21v10H3z" fill="#8a5a33"/><path d="M11 23h42v9H11z" fill="#6b4a2f"/><path d="M3 36h58" stroke="#4f3a2b" stroke-width="3"/>',
  campfire: '<rect x="12" y="32" width="40" height="6" rx="3" fill="#6f4828" transform="rotate(-12 32 35)"/><rect x="12" y="32" width="40" height="6" rx="3" fill="#8a5a33" transform="rotate(14 32 35)"/><path d="M32 8c8 9 11 14 11 20a11 11 0 0 1-22 0c0-4 2-7 5-10 0 4 2 6 4 6 2-6 1-11 2-16z" fill="#f08a3c"/><path d="M32 24c3 4 5 6 5 9a5 5 0 0 1-10 0c0-2 1-3 2-5 0 2 1 3 2 3 1-3 1-5 1-7z" fill="#ffd76a"/>',
  bedroll: '<rect x="6" y="17" width="52" height="18" rx="6" fill="#8fa46c"/><rect x="12" y="20" width="14" height="12" rx="4" fill="#e9e1c4"/><path d="M6 37h52" stroke="#3e4b34" stroke-width="3" stroke-linecap="round"/><path d="M36 17v18" stroke="#5e7048" stroke-width="2"/>',
  stash: '<rect x="9" y="15" width="46" height="25" rx="2" fill="#8a5a33"/><rect x="7" y="10" width="50" height="8" rx="2" fill="#b98854"/><rect x="28" y="23" width="8" height="8" fill="#5f6670"/><path d="M12 32h40" stroke="#6f4828" stroke-width="2"/>',
  fence: '<rect x="4" y="20" width="56" height="4" fill="#8a5a33"/><rect x="4" y="31" width="56" height="4" fill="#8a5a33"/><path d="M12 7l4 5 4-5v33h-8zM28 7l4 5 4-5v33h-8zM44 7l4 5 4-5v33h-8z" fill="#b98854"/>',
  gate: '<rect x="8" y="6" width="7" height="33" rx="2" fill="#8a5a33"/><rect x="49" y="6" width="7" height="33" rx="2" fill="#8a5a33"/><path d="M15 14h34M15 22h34M15 30h34M34 14v16" stroke="#9aa3ad" stroke-width="3"/>',
  workbench: '<rect x="5" y="15" width="54" height="6" rx="2" fill="#b98854"/><rect x="9" y="21" width="6" height="19" fill="#7a4e2b"/><rect x="49" y="21" width="6" height="19" fill="#7a4e2b"/><rect x="29" y="21" width="6" height="13" fill="#8a5a33"/><rect x="38" y="7" width="12" height="8" rx="2" fill="#9aa3ad"/><rect x="18" y="9" width="4" height="6" fill="#5f6670"/>',
  water_collector: '<rect x="17" y="12" width="30" height="28" rx="5" fill="#8b939c"/><rect x="14" y="19" width="36" height="4" fill="#626a72"/><rect x="14" y="30" width="36" height="4" fill="#626a72"/><ellipse cx="32" cy="12" rx="15" ry="4" fill="#d6c39a"/><path d="M22 4l4 6M42 4l-4 6M32 2v8" stroke="#7fb2d6" stroke-width="2.5" stroke-linecap="round"/>',
  garden_plot: '<rect x="6" y="25" width="52" height="15" rx="2" fill="#6b4a2f"/><path d="M10 32h44" stroke="#4a3320" stroke-width="2"/><path d="M18 25c0-7 3-10 6-12M32 25c0-8 3-12 6-14M46 25c0-7 3-10 6-12" stroke="#6d9a4a" stroke-width="3" stroke-linecap="round"/><circle cx="24" cy="12" r="3.5" fill="#8fbf5c"/><circle cx="38" cy="10" r="3.5" fill="#8fbf5c"/><circle cx="52" cy="12" r="3.5" fill="#8fbf5c"/>',
};

const STYLE = `
#bb-action{position:fixed;left:50%;transform:translateX(-50%);bottom:calc(204px + env(safe-area-inset-bottom,0px));z-index:14;display:none;min-height:52px;padding:6px 22px;border-radius:26px;border:1px solid #ffd88a;background:rgba(22,26,23,.95);color:#fff6dc;font:800 16px/1.15 system-ui,sans-serif;box-shadow:0 6px 18px rgba(0,0,0,.45);pointer-events:auto;touch-action:manipulation;cursor:pointer;text-align:center;max-width:calc(100vw - 24px);box-sizing:border-box}
#bb-action.bb-on{display:block}
#bb-action small{display:block;font-weight:600;font-size:11.5px;color:#ffd88a;margin-top:2px}
#bb-action[data-mode="claim"]{background:#ffbe46;color:#20180a;border-color:#fff1c2}
#bb-action[data-mode="claim"] small{color:#3a2b10}
#bb-action[data-mode="move"]{background:#2a3330;color:#ffe6c0;border-color:#c9a96b}
#bb-panel{position:fixed;left:50%;bottom:calc(8px + env(safe-area-inset-bottom,0px));transform:translateX(-50%);width:min(430px,calc(100vw - 12px));max-height:min(60vh,400px);overflow:auto;z-index:22;display:none;background:rgba(17,21,19,.97);color:#f1efe7;border:1px solid rgba(255,255,255,.22);border-radius:16px;padding:10px;box-sizing:border-box;font-family:system-ui,sans-serif;pointer-events:auto;touch-action:manipulation;box-shadow:0 -6px 22px rgba(0,0,0,.45);scrollbar-width:thin;scrollbar-color:rgba(255,255,255,.35) transparent}
#bb-panel::-webkit-scrollbar{width:6px;height:6px}
#bb-panel::-webkit-scrollbar-thumb{background:rgba(255,255,255,.3);border-radius:3px}
#bb-panel.bb-on{display:block}
#bb-repair-all{position:fixed;left:50%;transform:translateX(-50%);bottom:calc(272px + env(safe-area-inset-bottom,0px));z-index:14;display:none;min-height:48px;padding:6px 18px;border-radius:24px;border:1px solid #e08a5a;background:rgba(46,22,15,.95);color:#ffe9d6;font:800 14px/1.15 system-ui,sans-serif;box-shadow:0 6px 18px rgba(0,0,0,.45);pointer-events:auto;touch-action:manipulation;cursor:pointer;text-align:center;max-width:calc(100vw - 24px);box-sizing:border-box}
#bb-repair-all.bb-on{display:block}
#bb-repair-all small{display:block;font-weight:700;font-size:11px;color:#ffb894;margin-top:2px}
body:has(.overlay.open) #bb-panel,body:has(.overlay.open) #bb-action,body:has(.overlay.open) #bb-repair-all,body.photo-mode #bb-panel,body.photo-mode #bb-action,body.photo-mode #bb-repair-all{display:none !important}
body.build-mode #bb-repair-all{display:none !important}
body.build-mode #rsw-survival-hud .sh-needs,body.build-mode #rsw-survival-hud .sh-prompt,body.build-mode #toast{display:none !important}
body.build-mode #use-btn,body.build-mode #pad{display:none !important}
#bb-head{display:flex;align-items:center;gap:8px;margin-bottom:4px}
#bb-title{font-weight:800;font-size:15px;flex:1;min-width:0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
#bb-stock{font-size:11.5px;font-weight:700;color:#ffd88a;margin:0 2px 5px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
#bb-done{min-height:44px;min-width:64px;padding:0 12px;border-radius:10px;border:1px solid rgba(255,255,255,.25);background:#e9e4d5;color:#1c211e;font:800 14px/1 system-ui,sans-serif;cursor:pointer;touch-action:manipulation}
#bb-tabs{display:flex;gap:6px;margin-bottom:6px}
.bb-tab{flex:1;min-height:42px;border-radius:10px;border:1px solid rgba(255,255,255,.18);background:#232a26;color:#d8d5ca;font:800 13px/1 system-ui,sans-serif;cursor:pointer;touch-action:manipulation}
.bb-tab[aria-selected="true"]{background:#3a2d17;border-color:#ffbe46;color:#ffe9b0}
#bb-tiles{display:flex;gap:6px;overflow-x:auto;padding:2px 2px 4px;-webkit-overflow-scrolling:touch;scrollbar-width:thin;scrollbar-color:rgba(255,255,255,.28) transparent}
#bb-tiles::-webkit-scrollbar{height:5px}
#bb-tiles::-webkit-scrollbar-thumb{background:rgba(255,255,255,.25);border-radius:3px}
.bb-tile{flex:0 0 82px;min-height:94px;border-radius:12px;border:2px solid rgba(255,255,255,.14);background:#242b27;color:#ece9df;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:2px;padding:6px 3px;box-sizing:border-box;font-family:system-ui,sans-serif;cursor:pointer;touch-action:manipulation;position:relative}
#bb-tiles .bb-tile[hidden]{display:none}
.bb-tile svg{width:54px;height:38px;display:block}
.bb-tile .bb-name{font-size:12px;font-weight:800;line-height:1.1;text-align:center}
.bb-tile .bb-cost{font-size:10.5px;font-weight:700;line-height:1.1;color:#c9d3c3;text-align:center}
.bb-tile[aria-pressed="true"]{border-color:#ffbe46;background:#3a2d17;box-shadow:0 0 0 1px #ffbe46 inset}
.bb-tile.bb-poor{opacity:.45}
.bb-tile.bb-poor .bb-cost{color:#ff9c8c}
#bb-status{min-height:17px;font-size:12px;font-weight:700;line-height:1.3;margin:2px 2px 3px;color:#c9e7b7}
#bb-status.bb-bad{color:#ffb0a0}
#bb-detail{display:none;font-size:11px;line-height:1.35;color:#d7d3c6;margin:0 2px 5px}
#bb-detail.bb-on{display:block}
#bb-hp{display:none;height:6px;border-radius:3px;background:rgba(255,255,255,.14);overflow:hidden;margin:0 2px 6px}
#bb-hp.bb-on{display:block}
#bb-hp-fill{height:100%;width:100%;border-radius:3px;transition:width .15s linear}
#bb-craft-row{display:flex;gap:5px;padding:0;margin-bottom:4px}
#bb-craft-row.bb-hidden{display:none}
#bb-panel:has(#bb-detail.bb-on) .bb-hint{display:none}
#bb-craft-row .bb-recipe{flex:1 1 0;min-width:0;min-height:48px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:2px;padding:4px 3px;font-size:11px;font-weight:800;line-height:1.15;white-space:normal;text-align:center}
#bb-craft-row .bb-rcost{font-size:10px;font-weight:700;color:#cbd5c9;line-height:1.1}
#bb-place-row{display:grid;grid-template-columns:repeat(4,44px) 52px minmax(64px,1fr);gap:5px}
#bb-select-row{display:flex;gap:5px}
#bb-place-row.bb-hidden,#bb-select-row.bb-hidden{display:none}
#bb-select-row .bb-ctl{flex:1 1 0;min-width:0;padding:0 2px;font-size:12px}
.bb-ctl{min-height:46px;border-radius:10px;border:1px solid rgba(255,255,255,.22);background:#2b332e;color:#f1efe7;font:800 13px/1 system-ui,sans-serif;padding:0 6px;pointer-events:auto;touch-action:manipulation;cursor:pointer}
.bb-ctl.bb-arrow{font-size:17px;padding:0}
.bb-ctl.bb-primary{background:#ffbe46;color:#1e1708;border-color:#fff0c0;font-size:14px}
.bb-ctl.bb-dim{opacity:.5}
.bb-ctl.bb-primary.bb-dim{opacity:.5}
.bb-ctl.bb-danger{background:#4a2620;border-color:#e08a5a;color:#ffe9d6}
.bb-ctl:disabled{opacity:.35;cursor:default}
#bb-select-row .bb-ctl{flex:1;min-width:0}
.bb-hint{font-size:10.5px;line-height:1.3;color:#9fa9a0;margin:6px 2px 0}
@media (max-height:600px){
  #bb-panel{max-height:58vh}
  .bb-tile{min-height:82px;flex-basis:80px}
  .bb-hint{display:none}
  #bb-action{bottom:calc(150px + env(safe-area-inset-bottom,0px))}
  #bb-repair-all{bottom:calc(214px + env(safe-area-inset-bottom,0px))}
}
`;

function makeEl(tag, attrs, text) {
  const el = document.createElement(tag);
  if (attrs) {
    for (const [k, v] of Object.entries(attrs)) {
      if (k === 'class') el.className = v;
      else if (k === 'html') el.innerHTML = v;
      else if (k === 'style') el.style.cssText = v;
      else el.setAttribute(k, v);
    }
  }
  if (text !== undefined) el.textContent = text;
  return el;
}

// ---------------------------------------------------------- controller ----

export function createBaseBuildController(opts = {}) {
  const THREE = opts.THREE;
  const base = opts.base;
  const storage = opts.storage || null;
  const player = opts.player || { x: 0, y: 0, h: 0 };
  if (!base) throw new Error('createBaseBuildController needs base');

  const getSites = () => (base.listSites ? base.listSites() : []);
  const playerPos = () => {
    if (typeof opts.getPlayerPos === 'function') {
      try { return opts.getPlayerPos() || player; } catch (e) { return player; }
    }
    return player;
  };
  const toast = (msg, secs) => { if (typeof opts.toast === 'function') opts.toast(msg, secs); };
  const sound = (name) => { if (typeof opts.sound === 'function') opts.sound(name); };
  const groundZ = (x, y) => {
    try {
      const z = typeof opts.groundHeight === 'function' ? opts.groundHeight(x, y) : 0;
      return Number.isFinite(z) ? z : 0;
    } catch (e) { return 0; }
  };

  function playerInSite(site) {
    if (!site || !site.polygon_m) return false;
    const p = playerPos();
    if (!p || !Number.isFinite(p.x) || !Number.isFinite(p.y)) return false;
    return pointInPoly(p.x, p.y, site.polygon_m);
  }
  function playerLot() {
    const p = playerPos();
    for (const s of getSites()) {
      if (pointInPoly(p.x, p.y, s.polygon_m || [])) return s;
    }
    return null;
  }

  let claimedSiteId = inferClaim(storage, getSites());
  let currentLot = null;
  let buildOpen = false;
  let ghostType = null;
  let ghostRot = 0;
  let follow = true;
  let request = null;
  let lastApplied = null;
  let activeTab = 'house';
  let tiles = new Map();
  let markerRecords = [];
  let markersGroup = null;
  let pointerDrag = null;
  let lastRefresh = 0;
  let lastPromptKey = '';
  let raidWarning = false;
  let warnPhase = false;
  let lastRepairKey = '';
  let lastRepairAt = 0;

  // ---- styles + DOM -------------------------------------------------------
  if (!document.getElementById('bb-style')) {
    const style = makeEl('style', { id: 'bb-style' });
    style.textContent = STYLE;
    document.head.appendChild(style);
  }
  const actionBtn = makeEl('button', {
    id: 'bb-action', type: 'button', 'aria-live': 'polite',
  });
  const actionMain = makeEl('span', { id: 'bb-action-main' }, '');
  const actionSub = makeEl('small', { id: 'bb-action-sub' }, '');
  actionBtn.appendChild(actionMain);
  actionBtn.appendChild(actionSub);
  document.body.appendChild(actionBtn);
  const repairAllBtn = makeEl('button', { id: 'bb-repair-all', type: 'button', 'aria-live': 'polite' });
  const repairAllMain = makeEl('span', { id: 'bb-repair-all-main' }, 'Repair all');
  const repairAllSub = makeEl('small', { id: 'bb-repair-all-sub' }, '');
  repairAllBtn.append(repairAllMain, repairAllSub);
  document.body.appendChild(repairAllBtn);

  const panel = makeEl('div', { id: 'bb-panel', role: 'dialog', 'aria-label': 'Build base' });
  const head = makeEl('div', { id: 'bb-head' });
  const titleEl = makeEl('div', { id: 'bb-title' }, 'Build');
  const stockEl = makeEl('div', { id: 'bb-stock' }, '');
  const doneBtn = makeEl('button', { id: 'bb-done', type: 'button' }, 'Done');
  head.append(titleEl, doneBtn);
  const tabsEl = makeEl('div', { id: 'bb-tabs', role: 'tablist', 'aria-label': 'Piece groups' });
  const tabHouse = makeEl('button', { class: 'bb-tab', type: 'button', role: 'tab', 'aria-selected': 'true' }, 'House');
  const tabCamp = makeEl('button', { class: 'bb-tab', type: 'button', role: 'tab', 'aria-selected': 'false' }, 'Camp');
  tabsEl.append(tabHouse, tabCamp);
  const tilesEl = makeEl('div', { id: 'bb-tiles', role: 'group', 'aria-label': 'Pieces' });
  const statusEl = makeEl('div', { id: 'bb-status' }, 'Tap a piece tile to start.');
  const detailEl = makeEl('div', { id: 'bb-detail' }, '');
  const hpWrap = makeEl('div', { id: 'bb-hp', 'aria-hidden': 'true' });
  const hpFill = makeEl('div', { id: 'bb-hp-fill' });
  hpWrap.appendChild(hpFill);
  const craftRow = makeEl('div', { id: 'bb-craft-row', 'aria-label': 'Workbench recipes' });
  craftRow.classList.add('bb-hidden');
  const controls = makeEl('div', { id: 'bb-controls' });
  const placeRow = makeEl('div', { id: 'bb-place-row' });
  const btnLeft = makeEl('button', { id: 'bb-left', class: 'bb-ctl bb-arrow', type: 'button', 'aria-label': 'Move piece left' }, '◀');
  const btnUp = makeEl('button', { id: 'bb-up', class: 'bb-ctl bb-arrow', type: 'button', 'aria-label': 'Move piece forward' }, '▲');
  const btnDown = makeEl('button', { id: 'bb-down', class: 'bb-ctl bb-arrow', type: 'button', 'aria-label': 'Move piece back' }, '▼');
  const btnRight = makeEl('button', { id: 'bb-right', class: 'bb-ctl bb-arrow', type: 'button', 'aria-label': 'Move piece right' }, '▶');
  const btnRotate = makeEl('button', { id: 'bb-rotate', class: 'bb-ctl', type: 'button', 'aria-label': 'Rotate piece' }, 'Rotate');
  const btnPlace = makeEl('button', { id: 'bb-place', class: 'bb-ctl bb-primary', type: 'button', 'aria-label': 'Place piece' }, 'Place');
  placeRow.append(btnLeft, btnUp, btnDown, btnRight, btnRotate, btnPlace);
  const selectRow = makeEl('div', { id: 'bb-select-row' });
  const btnOpen = makeEl('button', { id: 'bb-open', class: 'bb-ctl', type: 'button' }, 'Open');
  const btnRepair = makeEl('button', { id: 'bb-repair', class: 'bb-ctl', type: 'button' }, 'Repair');
  const btnUpgrade = makeEl('button', { id: 'bb-upgrade', class: 'bb-ctl', type: 'button' }, 'Upgrade');
  const btnRemove = makeEl('button', { id: 'bb-remove', class: 'bb-ctl bb-danger', type: 'button' }, 'Remove');
  const btnBack = makeEl('button', { id: 'bb-back', class: 'bb-ctl', type: 'button' }, 'Back');
  selectRow.append(btnOpen, btnRepair, btnUpgrade, btnRemove, btnBack);
  const hintEl = makeEl('div', { class: 'bb-hint' },
    'Tap a tile, drag the ground or use arrows to aim, then Place. Tap the selected tile again to edit placed pieces.');
  controls.append(placeRow, selectRow);
  panel.append(head, stockEl, tabsEl, tilesEl, statusEl, detailEl, hpWrap, craftRow, controls, hintEl);
  document.body.appendChild(panel);

  // ---- markers ------------------------------------------------------------
  function buildMarkers() {
    if (!THREE || !opts.scene) return;
    markersGroup = new THREE.Group();
    markersGroup.name = 'base-lot-markers';
    opts.scene.add(markersGroup);
    const poleMat = new THREE.MeshLambertMaterial({ color: 0x5d4630 });
    const flagEmpty = new THREE.MeshLambertMaterial({ color: 0xb7b1a2 });
    const flagClaimed = new THREE.MeshLambertMaterial({ color: 0xffbe46, emissive: 0x4a3200, emissiveIntensity: 0.35 });
    const labelEmptyTex = makeLabelTexture(THREE, 'EMPTY LOT', 'rgba(30,34,32,0.92)', '#f0ece1');
    const labelClaimedTex = makeLabelTexture(THREE, 'YOUR BASE', 'rgba(38,27,8,0.95)', '#ffd76a');
    const spriteEmptyMat = new THREE.SpriteMaterial({ map: labelEmptyTex, transparent: true, depthTest: false });
    const spriteClaimedMat = new THREE.SpriteMaterial({ map: labelClaimedTex, transparent: true, depthTest: false });
    const outlineEmpty = new THREE.LineBasicMaterial({ color: 0xc9c3b3, transparent: true, opacity: 0.55 });
    const outlineClaimed = new THREE.LineBasicMaterial({ color: 0xffbe46, transparent: true, opacity: 0.95 });
    // Sound-free raid warning flash: red flag, red outline and a RAID TONIGHT
    // label alternate with the claimed amber marker.
    const flagWarn = new THREE.MeshLambertMaterial({ color: 0xff5a3c, emissive: 0x7a1c08, emissiveIntensity: 0.85 });
    const labelWarnTex = makeLabelTexture(THREE, 'RAID TONIGHT', 'rgba(64,12,8,0.96)', '#ffd7c2');
    const spriteWarnMat = new THREE.SpriteMaterial({ map: labelWarnTex, transparent: true, depthTest: false });
    const outlineWarn = new THREE.LineBasicMaterial({ color: 0xff5a3c, transparent: true, opacity: 1 });

    for (const site of getSites()) {
      const poly = site.polygon_m || [];
      if (poly.length < 3) continue;
      let cx = 0, cy = 0, minx = Infinity, miny = Infinity;
      for (const [x, y] of poly) { cx += x; cy += y; if (x < minx) minx = x; if (y < miny) miny = y; }
      cx /= poly.length; cy /= poly.length;
      // Marker sits just inside the first corner, away from the build grid centre.
      const p0 = poly[0];
      const mx = p0[0] + (cx - p0[0]) * 0.12;
      const my = p0[1] + (cy - p0[1]) * 0.12;
      const mz = groundZ(mx, my);
      const g = new THREE.Group();
      g.position.set(mx, mz, -my);
      const plate = new THREE.Mesh(new THREE.BoxGeometry(0.42, 0.12, 0.42), poleMat);
      plate.position.y = 0.06;
      const pole = new THREE.Mesh(new THREE.CylinderGeometry(0.045, 0.06, 2.5, 6), poleMat);
      pole.position.y = 1.25;
      pole.castShadow = true;
      const flag = new THREE.Mesh(new THREE.BoxGeometry(0.95, 0.52, 0.04), flagEmpty);
      flag.position.set(0.52, 2.05, 0);
      flag.castShadow = true;
      const label = new THREE.Sprite(spriteEmptyMat);
      label.position.set(0, 3.1, 0);
      label.scale.set(2.7, 0.76, 1);
      label.renderOrder = 900;
      g.add(plate, pole, flag, label);
      markersGroup.add(g);

      const outlinePts = [];
      for (const [x, y] of poly) outlinePts.push(new THREE.Vector3(x, groundZ(x, y) + 0.12, -y));
      const outlineGeo = new THREE.BufferGeometry().setFromPoints(outlinePts);
      const outline = new THREE.LineLoop(outlineGeo, outlineEmpty);
      outline.name = 'base-lot-outline';
      markersGroup.add(outline);

      markerRecords.push({
        siteId: site.id, flag, label, outline, flagEmpty, flagClaimed,
        spriteEmptyMat, spriteClaimedMat, outlineEmpty, outlineClaimed,
        flagWarn, spriteWarnMat, outlineWarn,
      });
    }
    updateMarkers();
  }

  function applyMarkerLook() {
    for (const r of markerRecords) {
      const claimed = r.siteId === claimedSiteId;
      if (!claimed) {
        r.flag.material = r.flagEmpty;
        r.label.material = r.spriteEmptyMat;
        r.outline.material = r.outlineEmpty;
        continue;
      }
      const flash = raidWarning && warnPhase;
      r.flag.material = flash ? r.flagWarn : r.flagClaimed;
      r.label.material = flash ? r.spriteWarnMat : r.spriteClaimedMat;
      r.outline.material = flash ? r.outlineWarn : r.outlineClaimed;
    }
  }

  function updateMarkers() {
    applyMarkerLook();
  }

  function setRaidWarning(on) {
    const next = !!on;
    if (raidWarning === next) return;
    raidWarning = next;
    warnPhase = false;
    applyMarkerLook();
  }

  // ---- tile picker --------------------------------------------------------
  function costText(cost) {
    const e = Object.entries(cost || {});
    return e.length ? e.map(([k, v]) => v + ' ' + k).join(' + ') : 'free';
  }

  function buildTiles() {
    const recs = base.listTypes();
    for (const rec of recs) {
      const type = rec.type;
      const isHouse = HOUSE_TYPES.includes(type);
      const b = makeEl('button', {
        class: 'bb-tile', type: 'button', 'data-type': type,
        'aria-pressed': 'false', 'aria-label': rec.label || type,
      });
      const art = isHouse ? ART[type] : ART[type];
      b.innerHTML = '<svg viewBox="0 0 64 44" aria-hidden="true" focusable="false">'
        + (art || '<rect x="10" y="10" width="44" height="24" rx="3" fill="#8a5a33"/>')
        + '</svg>';
      b.appendChild(makeEl('span', { class: 'bb-name' }, rec.label || type));
      const cost = makeEl('span', { class: 'bb-cost' }, costText(rec.cost));
      b.appendChild(cost);
      b.addEventListener('click', () => {
        if (ghostType === type) {
          // Tap the armed tile again: put the ghost away to edit placed pieces.
          // This must work even after the stock dropped below the piece cost.
          ghostType = null;
          base.setGhostType(null);
          request = null;
          lastApplied = null;
          refresh();
          return;
        }
        const recNow = base.listTypes().find((r) => r.type === type);
        const cNow = recNow ? recNow.cost : rec.cost;
        if (!opts.canAfford(cNow)) {
          toast('Need ' + opts.missingCost(cNow) + ' for ' + (rec.label || type), 1.9);
          sound('build-error');
          return;
        }
        ghostType = type;
        ghostRot = 0;
        follow = true;
        lastApplied = null;
        base.setGhostRot(0);
        base.setGhostType(type);
        seedGhostAhead();
        refresh();
      });
      tiles.set(type, { el: b, costEl: cost, isHouse, rec });
      tilesEl.appendChild(b);
    }
  }

  function setTab(tab) {
    activeTab = tab;
    tabHouse.setAttribute('aria-selected', String(tab === 'house'));
    tabCamp.setAttribute('aria-selected', String(tab === 'camp'));
    for (const t of tiles.values()) {
      t.el.hidden = (tab === 'house') !== t.isHouse;
    }
  }

  function refreshStock() {
    const inv = opts.inventory || {};
    stockEl.textContent = 'Wood ' + (inv.wood || 0) + ' · Cloth ' + (inv.cloth || 0) + ' · Metal ' + (inv.metal || 0);
  }

  function selectedPiece() {
    return base.getSelected ? base.getSelected() : null;
  }

  function removalProblem(sel) {
    if (!sel || !isWallType(sel.type)) return null;
    const pieces = base.listPieces();
    const floors = pieces.filter((p) => p.type === 'floor');
    const remaining = pieces.filter((p) => p.index !== sel.index);
    const roofs = remaining.filter((p) => p.type === 'roof');
    for (const r of roofs) {
      const f = floors.find((fp) => near(fp.cell[0], r.cell[0], 0.08) && near(fp.cell[1], r.cell[1], 0.08));
      if (!f) continue;
      if (roofSideCount(f, remaining, base) < 2) {
        return 'Roof needs 2 wall or door sides — remove the roof first';
      }
    }
    return null;
  }

  function renderCraftRow(sel, tier) {
    craftRow.innerHTML = '';
    if (!sel || sel.type !== 'workbench' || sel.hp <= 0) { craftRow.classList.add('bb-hidden'); return; }
    const recipes = recipesForTier(tier);
    if (!recipes.length) { craftRow.classList.add('bb-hidden'); return; }
    for (const rec of recipes) {
      const b = makeEl('button', { class: 'bb-ctl bb-recipe', type: 'button', 'data-recipe': rec.id });
      b.append(makeEl('span', { class: 'bb-rname' }, rec.name), makeEl('span', { class: 'bb-rcost' }, costText(rec.cost)));
      b.title = rec.desc || '';
      b.setAttribute('aria-label', rec.name + ' — ' + (rec.desc || '') + ' — ' + costText(rec.cost));
      const afford = opts.canAfford(rec.cost);
      b.classList.toggle('bb-dim', !afford);
      b.setAttribute('aria-disabled', String(!afford));
      b.addEventListener('click', () => {
        if (typeof opts.onCraftRecipe === 'function') opts.onCraftRecipe(rec.id);
        refresh();
      });
      craftRow.appendChild(b);
    }
    craftRow.classList.remove('bb-hidden');
  }

  function refresh() {
    if (!buildOpen) return;
    const site = base.getSite();
    titleEl.textContent = 'Build — ' + (site && site.name ? site.name : 'Base');
    refreshStock();
    for (const [type, t] of tiles.entries()) {
      const cost = t.rec.cost || {};
      const afford = opts.canAfford(cost);
      t.el.classList.toggle('bb-poor', !afford);
      t.el.setAttribute('aria-pressed', String(ghostType === type));
      // Cost text is the live stock requirement, readable on the tile.
      t.el.setAttribute('aria-disabled', String(!afford));
      t.el.title = afford ? '' : 'Need ' + opts.missingCost(cost);
    }
    const g = ghostType ? base.getGhost() : null;
    placeRow.classList.toggle('bb-hidden', !ghostType);
    selectRow.classList.toggle('bb-hidden', !!ghostType);
    statusEl.classList.remove('bb-bad');
    detailEl.classList.remove('bb-on');
    hpWrap.classList.remove('bb-on');
    craftRow.classList.add('bb-hidden');

    if (ghostType) {
      const label = (tiles.get(ghostType) && tiles.get(ghostType).rec.label) || ghostType;
      const cost = opts.costOf(ghostType);
      const missing = opts.canAfford(cost) ? '' : 'Need ' + opts.missingCost(cost);
      if (missing) {
        statusEl.textContent = label + ': ' + missing;
        statusEl.classList.add('bb-bad');
        btnPlace.classList.add('bb-dim');
        btnPlace.setAttribute('aria-disabled', 'true');
      } else if (!g) {
        statusEl.textContent = 'Move the ghost onto the lot';
        btnPlace.classList.add('bb-dim');
        btnPlace.setAttribute('aria-disabled', 'true');
      } else {
        const v = base.validate(ghostType, g.cell, g.rot);
        if (v && v.ok) {
          statusEl.textContent = label + ' ready — tap Place (' + costText(cost) + ')';
          btnPlace.classList.remove('bb-dim');
          btnPlace.setAttribute('aria-disabled', 'false');
        } else {
          statusEl.textContent = label + ': ' + ((v && v.message) || 'Cannot place here');
          statusEl.classList.add('bb-bad');
          btnPlace.classList.add('bb-dim');
          btnPlace.setAttribute('aria-disabled', 'true');
        }
      }
      btnPlace.textContent = 'Place';
      selectRow.classList.add('bb-hidden');
    } else {
      const sel = selectedPiece();
      if (sel) {
        const rec = base.listTypes().find((r) => r.type === sel.type) || {};
        const label = rec.label || (tiles.get(sel.type) && tiles.get(sel.type).rec.label) || sel.type;
        const tier = tierOf(sel);
        const maxHp = maxHpOf(sel.type, tier);
        const hp = Math.max(0, Math.min(maxHp, Number.isFinite(sel.hp) ? sel.hp : maxHp));
        const openable = sel.type === 'door' || sel.type === 'gate';
        btnOpen.hidden = !openable;
        if (openable) {
          const open = !!(opts.isOpen && opts.isOpen(sel));
          btnOpen.textContent = open ? 'Close' : 'Open';
          btnOpen.setAttribute('aria-label', (open ? 'Close ' : 'Open ') + label.toLowerCase());
        }
        statusEl.textContent = label + ' · Tier ' + tier + ' ' + tierLabel(tier) + ' · HP ' + Math.round(hp) + ' / ' + maxHp + (hp <= 0 ? ' · RUBBLE' : '');
        const repairCost = repairCostFor(rec, tier, hp);
        const upCost = tier < TIER_MAX ? upgradeCost(rec, tier + 1) : null;
        const bits = [];
        bits.push(hp < maxHp ? ('Repair: ' + (costText(repairCost) || 'free')) : 'Undamaged');
        bits.push(tier >= TIER_MAX ? 'Max tier' : ('Upgrade: ' + costText(upCost)));
        if (sel.type === 'stash' && typeof opts.stashSummary === 'function') {
          let stash = '';
          try { stash = opts.stashSummary() || ''; } catch (e) { stash = ''; }
          if (stash) bits.push(stash);
        }
        detailEl.textContent = bits.join(' · ');
        detailEl.classList.add('bb-on');
        hpWrap.classList.add('bb-on');
        hpFill.style.width = Math.round(maxHp > 0 ? (hp / maxHp) * 100 : 0) + '%';
        const frac = maxHp > 0 ? hp / maxHp : 0;
        hpFill.style.background = hp <= 0 ? '#6b5a52' : frac <= 0.25 ? '#e05a3c' : frac <= 0.5 ? '#ffbe46' : '#7fcf6a';
        btnRepair.textContent = 'Repair';
        btnRepair.classList.toggle('bb-dim', hp >= maxHp || !opts.canAfford(repairCost));
        btnRepair.setAttribute('aria-label', hp >= maxHp ? 'Repair (undamaged)' : 'Repair ' + label + ' for ' + costText(repairCost));
        btnUpgrade.textContent = tier >= TIER_MAX ? 'Max' : 'Upgrade';
        const canUp = tier < TIER_MAX && hp > 0;
        btnUpgrade.classList.toggle('bb-dim', !canUp || !!(upCost && !opts.canAfford(upCost)));
        btnUpgrade.setAttribute('aria-disabled', String(!canUp));
        btnUpgrade.setAttribute('aria-label', tier >= TIER_MAX ? label + ' is max tier'
          : (hp <= 0 ? 'Repair ' + label + ' before upgrading' : 'Upgrade ' + label + ' to Tier ' + (tier + 1) + ' for ' + costText(upCost)));
        renderCraftRow(sel, tier);
      } else {
        statusEl.textContent = 'Tap a piece tile to start, or tap a placed piece to inspect.';
        btnOpen.hidden = true;
        btnRepair.classList.remove('bb-dim');
        btnUpgrade.textContent = 'Upgrade';
        btnUpgrade.classList.add('bb-dim');
        btnUpgrade.setAttribute('aria-disabled', 'true');
      }
      placeRow.classList.add('bb-hidden');
    }
  }

  function maxHpOf(type, tier) {
    const rec = base.listTypes().find((r) => r.type === type);
    return tierMaxHp(rec, tier || 1);
  }

  // ---- ghost placement ----------------------------------------------------
  function cellCentre(ox, oy, cell) {
    return { x: ox + (cell[0] + 0.5) * GRID_M, y: oy + (cell[1] + 0.5) * GRID_M };
  }

  function snapForType(type, x, y, rot) {
    const site = base.getSite();
    if (!site || !site.polygon_m || !site.polygon_m.length) return { x, y };
    let ox = Infinity, oy = Infinity;
    for (const [px, py] of site.polygon_m) { if (px < ox) ox = px; if (py < oy) oy = py; }
    const pieces = base.listPieces();

    if (type === 'floor' || type === 'roof') {
      if (type === 'roof') {
        const floors = pieces.filter((p) => p.type === 'floor');
        const roofs = pieces.filter((p) => p.type === 'roof');
        let cands = floors.filter((f) => !roofs.some((r) => near(r.cell[0], f.cell[0], 0.08) && near(r.cell[1], f.cell[1], 0.08)));
        if (!cands.length) cands = floors;
        if (cands.length) {
          let best = null, bd = Infinity;
          for (const f of cands) {
            const fp = base.footprint('floor', f.cell, 0);
            if (!fp) continue;
            const d = Math.hypot(fp.cx - x, fp.cy - y);
            if (d < bd) { bd = d; best = fp; }
          }
          if (best) return { x: best.cx, y: best.cy };
        }
      }
      const cellX = Math.round((x - ox) / GRID_M - 0.5);
      const cellY = Math.round((y - oy) / GRID_M - 0.5);
      return cellCentre(ox, oy, [cellX, cellY]);
    }

    if (type === 'wall' || type === 'door') {
      const floors = pieces.filter((p) => p.type === 'floor');
      const walls = pieces.filter((p) => isWallType(p.type));
      let best = null, bd = Infinity, fallback = null, fd = Infinity;
      for (const f of floors) {
        const fp = base.footprint('floor', f.cell, 0);
        if (!fp) continue;
        const edges = rot
          ? [[fp.cx + fp.hw, fp.cy], [fp.cx - fp.hw, fp.cy]]
          : [[fp.cx, fp.cy + fp.hd], [fp.cx, fp.cy - fp.hd]];
        for (const [ex, ey] of edges) {
          const d = Math.hypot(ex - (x), ey - (y));
          if (d < fd) { fd = d; fallback = { x: ex, y: ey }; }
          let occupied = false;
          for (const w of walls) {
            if ((w.rot ? 1 : 0) !== rot) continue;
            const wfp = base.footprint(w.type, w.cell, w.rot);
            if (wfp && near(wfp.cx, ex, 0.2) && near(wfp.cy, ey, 0.2)) { occupied = true; break; }
          }
          if (occupied) continue;
          if (d < bd) { bd = d; best = { x: ex, y: ey }; }
        }
      }
      if (best) return best;
      if (fallback) return fallback;
      return { x, y };
    }
    return { x, y };
  }

  function applyGhost(force = false) {
    if (!ghostType || !request) return;
    const snapped = snapForType(ghostType, request.x, request.y, ghostRot);
    if (!force && lastApplied && near(lastApplied.x, snapped.x, 0.01)
        && near(lastApplied.y, snapped.y, 0.01) && lastApplied.rot === ghostRot) return;
    lastApplied = { x: snapped.x, y: snapped.y, rot: ghostRot };
    base.setGhostRot(ghostRot);
    base.setGhostWorld(snapped.x, snapped.y);
    refresh();
  }

  function seedGhostAhead() {
    const p = playerPos();
    const h = Number(p.h) || 0;
    request = { x: p.x + Math.sin(h) * 2.3, y: p.y + Math.cos(h) * 2.3 };
    follow = true;
    lastApplied = null;
    applyGhost(true);
  }

  function recenterAfterPlace() {
    ghostRot = 0;
    follow = true;
    lastApplied = null;
    seedGhostAhead();
  }

  function ghostKey() {
    return ghostType + '|' + ghostRot;
  }

  // ---- actions ------------------------------------------------------------
  function onPlace() {
    if (!ghostType) { toast('Pick a piece first', 1.7); sound('build-error'); return; }
    const cost = opts.costOf(ghostType);
    if (!opts.canAfford(cost)) {
      toast('Need ' + opts.missingCost(cost) + ' for ' + ((tiles.get(ghostType) || {}).rec || {}).label, 1.9);
      sound('build-error');
      return;
    }
    const g = base.getGhost();
    if (!g) { toast('Move the ghost onto the lot first', 1.7); sound('build-error'); return; }
    const r = opts.onPlace(g.world.x, g.world.y);
    if (r && r.ok) {
      recenterAfterPlace();
    }
    refresh();
  }

  function onSelectTileAgain() {
    ghostType = null;
    request = null;
    lastApplied = null;
    base.setGhostType(null);
    refresh();
  }

  function disarmGhost() {
    if (!ghostType) return;
    ghostType = null;
    request = null;
    lastApplied = null;
    base.setGhostType(null);
    refresh();
  }

  function nudge(dx, dy, step) {
    if (!ghostType) return;
    if (!request) {
      const p = playerPos();
      request = { x: p.x, y: p.y };
    }
    follow = false;
    request = { x: request.x + dx * step, y: request.y + dy * step };
    applyGhost(true);
  }

  function rotateGhostOrSelected() {
    if (ghostType) {
      ghostRot = ghostRot ? 0 : 1;
      base.setGhostRot(ghostRot);
      lastApplied = null;
      applyGhost(true);
      return;
    }
    const sel = selectedPiece();
    if (!sel) { toast('Pick a piece to rotate', 1.7); sound('build-error'); return; }
    opts.onRotateSelected();
    refresh();
  }

  function onOpenSelected() {
    const sel = selectedPiece();
    if (!sel) return;
    opts.onToggleOpen();
    refresh();
  }

  function onRepairSelected() {
    const sel = selectedPiece();
    if (!sel) { toast('Select a piece first', 1.7); sound('build-error'); return; }
    opts.onRepairSelected();
    refresh();
  }

  function onUpgradeSelected() {
    const sel = selectedPiece();
    if (!sel) { toast('Select a piece first', 1.7); sound('build-error'); return; }
    if (typeof opts.onUpgradeSelected === 'function') opts.onUpgradeSelected();
    refresh();
  }

  function onRemoveSelected() {
    const sel = selectedPiece();
    if (!sel) { toast('Select a piece first', 1.7); sound('build-error'); return; }
    const problem = removalProblem(sel);
    if (problem) { toast(problem, 2.2); sound('build-error'); return; }
    opts.onRemoveSelected();
    refresh();
  }

  // ---- panel open / close -------------------------------------------------
  function open() {
    buildOpen = true;
    panel.classList.add('bb-on');
    const site = base.getSite();
    titleEl.textContent = 'Build — ' + (site && site.name ? site.name : 'Base');
    if (base.clearSelection) base.clearSelection();
    if (base.setGhostType) base.setGhostType(null);
    ghostType = null;
    ghostRot = 0;
    follow = true;
    request = null;
    lastApplied = null;
    activeTab = 'house';
    setTab('house');
    actionBtn.classList.remove('bb-on');
    repairAllBtn.classList.remove('bb-on');
    refresh();
  }
  function close() {
    buildOpen = false;
    panel.classList.remove('bb-on');
    ghostType = null;
    request = null;
    lastApplied = null;
    pointerDrag = null;
    lastPromptKey = '';
  }

  // ---- lot claim ----------------------------------------------------------
  function claimLot(site) {
    if (!site) return false;
    if (claimedSiteId === site.id) return true;
    let ok = false;
    try { ok = !!opts.onClaim(site.id); } catch (e) { ok = false; }
    if (!ok) return false;
    claimedSiteId = site.id;
    const claimSaved = saveClaim(storage, site.id);
    let layoutSaved = true;
    try { layoutSaved = base.save(); } catch (e) { layoutSaved = false; }
    updateMarkers();
    if (!claimSaved || !layoutSaved) {
      toast('Lot claimed — saved state may not persist', 2.6);
    } else {
      toast('Lot claimed — your base is here', 2.2);
    }
    sound('build-place');
    refresh();
    return true;
  }

  function restore() {
    // Claim state follows the player across reloads; the saved base.v1 siteId
    // already restores the active lot, but the claim store is authoritative.
    const sites = getSites();
    claimedSiteId = inferClaim(storage, sites);
    if (claimedSiteId) saveClaim(storage, claimedSiteId);
    const cur = base.getSite();
    if (claimedSiteId && cur && claimedSiteId !== cur.id && typeof opts.onRestoreSite === 'function') {
      let restored = false;
      try { restored = !!opts.onRestoreSite(claimedSiteId); } catch (e) { restored = false; }
      if (restored) base.save();
    }
    updateMarkers();
    refresh();
  }

  // ---- action prompt ------------------------------------------------------
  function canPrompt() {
    try {
      if (typeof opts.canPrompt === 'function') return !!opts.canPrompt();
    } catch (e) { return false; }
    return true;
  }

  function canRepairPrompt() {
    try {
      if (typeof opts.canRepairPrompt === 'function') return !!opts.canRepairPrompt();
    } catch (e) { /* fall through */ }
    return canPrompt();
  }

  function hideRepairAll() {
    if (repairAllBtn.classList.contains('bb-on')) repairAllBtn.classList.remove('bb-on');
  }

  // "Repair all" sits on the claimed base marker prompt. It shows the live
  // total cost and stays available at night so a player can patch up at home.
  function updateRepairAllPrompt(force) {
    const now = performance.now();
    if (!force && now - lastRepairAt < 220) return;
    lastRepairAt = now;
    if (buildOpen || !canRepairPrompt()) { hideRepairAll(); lastRepairKey = ''; return; }
    const lot = playerLot();
    const own = !!(lot && claimedSiteId && claimedSiteId === lot.id);
    if (!own) { hideRepairAll(); lastRepairKey = ''; return; }
    let info = null;
    try { info = typeof opts.repairAllInfo === 'function' ? opts.repairAllInfo() : null; } catch (e) { info = null; }
    if (!info || !info.count) { hideRepairAll(); lastRepairKey = ''; return; }
    const costStr = costText(info.cost);
    const missing = opts.canAfford(info.cost) ? '' : ' — need ' + opts.missingCost(info.cost);
    const key = info.count + '|' + costStr + '|' + missing;
    if (!force && key === lastRepairKey) {
      if (!repairAllBtn.classList.contains('bb-on')) repairAllBtn.classList.add('bb-on');
      return;
    }
    lastRepairKey = key;
    repairAllMain.textContent = 'Repair all (' + info.count + ')';
    repairAllSub.textContent = costStr + missing;
    repairAllBtn.setAttribute('aria-label', repairAllMain.textContent + ' — ' + costStr + missing);
    repairAllBtn.classList.add('bb-on');
  }

  function updatePrompt(force) {
    if (buildOpen || !canPrompt()) {
      if (lastPromptKey !== '') {
        lastPromptKey = '';
        actionBtn.classList.remove('bb-on');
      }
      return;
    }
    const lot = playerLot();
    currentLot = lot;
    const own = !!(lot && claimedSiteId === lot.id);
    const elsewhere = !!(lot && claimedSiteId && claimedSiteId !== lot.id);
    const key = lot ? lot.id + '|' + (own ? 'own' : elsewhere ? 'move' : 'claim') : '';
    if (!force && key === lastPromptKey) return;
    lastPromptKey = key;
    if (!lot) {
      actionBtn.classList.remove('bb-on');
      return;
    }
    if (own) {
      actionMain.textContent = 'Build base';
      actionSub.textContent = 'Build, open, repair or remove pieces';
      actionBtn.dataset.mode = 'own';
    } else if (elsewhere) {
      actionMain.textContent = 'Move base here';
      actionSub.textContent = 'Archives your current lot';
      actionBtn.dataset.mode = 'move';
    } else {
      actionMain.textContent = 'Claim this lot';
      actionSub.textContent = (lot.name ? lot.name + ' — ' : '') + 'build your base here';
      actionBtn.dataset.mode = 'claim';
    }
    actionBtn.setAttribute('aria-label', actionMain.textContent + ' — ' + actionSub.textContent);
    actionBtn.classList.add('bb-on');
  }

  // ---- pointer capture on canvas (drag ghost / tap to select) -------------
  function canvasPointerDown(e) {
    if (!buildOpen || pointerDrag) return;
    if (e.button !== undefined && e.button !== 0) return;
    pointerDrag = {
      id: e.pointerId, x: e.clientX, y: e.clientY,
      startX: e.clientX, startY: e.clientY, t: performance.now(), moved: false,
    };
    try { opts.canvas.setPointerCapture(e.pointerId); } catch (err) { /* ignore */ }
    e.preventDefault();
    e.stopPropagation();
  }
  function canvasPointerMove(e) {
    if (!pointerDrag || e.pointerId !== pointerDrag.id) return;
    e.preventDefault();
    e.stopPropagation();
    const dx = e.clientX - pointerDrag.x, dy = e.clientY - pointerDrag.y;
    if (Math.hypot(e.clientX - pointerDrag.startX, e.clientY - pointerDrag.startY) > 8) pointerDrag.moved = true;
    pointerDrag.x = e.clientX; pointerDrag.y = e.clientY;
    if (ghostType && pointerDrag.moved) {
      const gp = opts.aimGroundPoint(e.clientX, e.clientY);
      if (gp) {
        follow = false;
        request = { x: gp.x, y: gp.y };
        applyGhost(true);
      }
    }
  }
  function canvasPointerUp(e) {
    if (!pointerDrag || e.pointerId !== pointerDrag.id) return;
    e.preventDefault();
    e.stopPropagation();
    const drag = pointerDrag;
    pointerDrag = null;
    const quick = !drag.moved && (performance.now() - drag.t) < 600;
    if (!quick) return;
    const gp = opts.aimGroundPoint(e.clientX, e.clientY);
    if (!gp) return;
    if (ghostType) {
      follow = false;
      request = { x: gp.x, y: gp.y };
      applyGhost(true);
    } else {
      const sel = base.selectAt(gp.x, gp.y);
      if (!sel && opts.sound) sound('build-select');
      refresh();
    }
  }
  function canvasPointerCancel(e) {
    if (!pointerDrag || e.pointerId !== pointerDrag.id) return;
    pointerDrag = null;
  }
  if (opts.canvas) {
    opts.canvas.addEventListener('pointerdown', canvasPointerDown, true);
    opts.canvas.addEventListener('pointermove', canvasPointerMove, true);
    opts.canvas.addEventListener('pointerup', canvasPointerUp, true);
    opts.canvas.addEventListener('pointercancel', canvasPointerCancel, true);
  }
  document.addEventListener('pointerdown', (e) => {
    if (pointerDrag) return;
    if (buildOpen && ghostType && e.target && e.target !== actionBtn && !actionBtn.contains(e.target)) {
      // Tapping outside the panel/canvas does not disarm; only clicking a tile
      // again does. Nothing to do here.
    }
  }, true);

  // ---- control wiring -----------------------------------------------------
  doneBtn.addEventListener('click', () => {
    if (typeof opts.onExitBuild === 'function') opts.onExitBuild();
    else close();
  });
  tabHouse.addEventListener('click', () => setTab('house'));
  tabCamp.addEventListener('click', () => setTab('camp'));
  actionBtn.addEventListener('click', () => {
    if (!currentLot) return;
    if (claimedSiteId !== currentLot.id) {
      const ok = claimLot(currentLot);
      if (!ok) return;
    }
    if (typeof opts.onEnterBuild === 'function') opts.onEnterBuild();
  });
  btnLeft.addEventListener('click', () => {
    const p = playerPos(), h = Number(p.h) || 0;
    const rx = Math.cos(h), ry = -Math.sin(h);
    nudge(-rx, -ry, HOUSE_TYPES.includes(ghostType) ? 2.0 : 0.5);
  });
  btnRight.addEventListener('click', () => {
    const p = playerPos(), h = Number(p.h) || 0;
    const rx = Math.cos(h), ry = -Math.sin(h);
    nudge(rx, ry, HOUSE_TYPES.includes(ghostType) ? 2.0 : 0.5);
  });
  btnUp.addEventListener('click', () => {
    const p = playerPos(), h = Number(p.h) || 0;
    const fx = Math.sin(h), fy = Math.cos(h);
    nudge(fx, fy, HOUSE_TYPES.includes(ghostType) ? 2.0 : 0.5);
  });
  btnDown.addEventListener('click', () => {
    const p = playerPos(), h = Number(p.h) || 0;
    const fx = Math.sin(h), fy = Math.cos(h);
    nudge(-fx, -fy, HOUSE_TYPES.includes(ghostType) ? 2.0 : 0.5);
  });
  btnRotate.addEventListener('click', rotateGhostOrSelected);
  btnPlace.addEventListener('click', onPlace);
  btnOpen.addEventListener('click', onOpenSelected);
  btnRepair.addEventListener('click', onRepairSelected);
  btnUpgrade.addEventListener('click', onUpgradeSelected);
  btnRemove.addEventListener('click', onRemoveSelected);
  repairAllBtn.addEventListener('click', () => {
    if (typeof opts.onRepairAll === 'function') opts.onRepairAll();
    updateRepairAllPrompt(true);
  });
  btnBack.addEventListener('click', () => {
    if (base.clearSelection) base.clearSelection();
    refresh();
  });

  buildTiles();
  setTab('house');
  buildMarkers();

  // ---- per-frame update ---------------------------------------------------
  function update(dt, nowMs) {
    const t = nowMs !== undefined ? nowMs : performance.now();
    if (raidWarning) {
      const phase = (Math.floor(t / 320) % 2) === 0;
      if (phase !== warnPhase) { warnPhase = phase; applyMarkerLook(); }
    }
    updateRepairAllPrompt(false);
    if (buildOpen && !opts.isBuildMode()) close();
    if (buildOpen) {
      if (ghostType) {
        if (follow) {
          const p = playerPos();
          const h = Number(p.h) || 0;
          const target = { x: p.x + Math.sin(h) * 2.3, y: p.y + Math.cos(h) * 2.3 };
          if (!request || !near(request.x, target.x, 0.02) || !near(request.y, target.y, 0.02)) {
            request = target;
            applyGhost(true);
          }
        }
      }
      if (t - lastRefresh > 180) {
        lastRefresh = t;
        refresh();
      }
      return;
    }
    updatePrompt(false);
  }

  const api = {
    update,
    open,
    close,
    refresh: () => refresh(),
    restore,
    updateMarkers,
    setRaidWarning,
    claimLot,
    playerAtClaimedLot() {
      const id = claimedSiteId;
      if (!id) return false;
      const site = getSites().find((s) => s.id === id);
      return playerInSite(site);
    },
    playerLot,
    getClaimedSiteId: () => claimedSiteId,
    getLot: () => currentLot,
    isOpen: () => buildOpen,
    capturesPointer: () => buildOpen && !!(opts.isBuildMode && opts.isBuildMode()),
    // Test/probe helpers.
    panel, actionBtn,
    getState: () => {
      const r = markerRecords.find((rec) => rec.siteId === claimedSiteId) || null;
      return {
        buildOpen, ghostType, ghostRot, follow, claimedSiteId,
        request: request ? { ...request } : null,
        lastApplied: lastApplied ? { ...lastApplied } : null,
        raidWarning, warnPhase,
        markerFlag: r ? '#' + r.flag.material.color.getHexString() : null,
        markerLabelWarn: !!(r && r.label.material === r.spriteWarnMat),
        repairAll: repairAllBtn.classList.contains('bb-on') ? repairAllBtn.innerText : '',
      };
    },
  };
  return api;
}
