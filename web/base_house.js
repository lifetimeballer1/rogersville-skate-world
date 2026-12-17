// House kit rules, fallback builders and placeholder templates.
//
// Extracted from web/base_build.js for the swarm split. STRUCTURE owns this
// file; BUILD-FEEL owns web/base_build.js. Pure module, no DOM, no game state.

export const HOUSE_TYPES = ['floor', 'wall', 'door', 'roof'];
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

  // Door placeholder with a real hinged leaf: closed fills the 2 m edge,
  // open swings the leaf about the +X post toward +Z (inside), leaving the
  // gap the collider already vacates. The leaf never just vanishes.
  function doorTemplate(open) {
    const tpl = new THREE.Group();
    tpl.name = open ? 'house-door-open-placeholder' : 'house-door-placeholder';
    for (const x of [-0.93, 0.93]) {
      tpl.add(boxMesh(THREE, mats.woodDark, 0.16, 2.2, 0.2, x, 1.1, 0));
    }
    tpl.add(boxMesh(THREE, mats.woodDark, 2.0, 0.2, 0.2, 0, 2.1, 0));
    const pivot = new THREE.Group();
    pivot.name = 'house-door-leaf-pivot';
    pivot.position.set(0.85, 0, 0);
    pivot.rotation.y = open ? 1.85 : 0;
    const leaf = boxMesh(THREE, mats.door, 1.56, 1.98, 0.12, -0.85, 0.99, 0);
    leaf.name = 'house-door-leaf';
    pivot.add(leaf);
    pivot.add(boxMesh(THREE, mats.woodDark, 1.4, 0.1, 0.14, -0.85, 0.65, 0));
    pivot.add(boxMesh(THREE, mats.woodDark, 1.4, 0.1, 0.14, -0.85, 1.45, 0));
    pivot.add(boxMesh(THREE, mats.metal, 0.1, 0.1, 0.18, -0.35, 1.05, 0));
    tpl.add(pivot);
    return tpl;
  }
  const doorTpl = doorTemplate(false);
  const doorOpenTpl = doorTemplate(true);

  const roofTpl = new THREE.Group();
  roofTpl.name = 'house-roof-placeholder';
  roofTpl.add(boxMesh(THREE, mats.roof, 2.0, 0.14, 2.0, 0, 2.29, 0));
  for (const x of [-0.93, 0.93]) {
    roofTpl.add(boxMesh(THREE, mats.roofTrim, 0.14, 0.1, 2.06, x, 2.21, 0));
  }
  for (const z of [-0.93, 0.93]) {
    roofTpl.add(boxMesh(THREE, mats.roofTrim, 2.06, 0.1, 0.14, 0, 2.21, z));
  }

  const templates = { floor: floorTpl, wall: wallTpl, door: doorTpl, doorOpen: doorOpenTpl, roof: roofTpl };

  // Flat-colour fallback builders for destroyed rubble (intact doors use the
  // hinged templates above, or the base-door GLB when it loads). Same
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
    // Rubble door: frame posts and header only (squashed by base.js).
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
    // Returns undefined for non-house types, or an Object3D template. Doors
    // get the closed or hinged-open placeholder matching their state.
    modelFor(type, piece, isOpen) {
      if (!HOUSE_TYPES.includes(type)) return undefined;
      if (type === 'door') {
        let open = false;
        try { open = !!(isOpen && isOpen(piece)); } catch (e) { open = false; }
        return open ? templates.doorOpen : templates.door;
      }
      return templates[type] || null;
    },
  };
}
