// Walk-in entry for lootable town buildings. Solid footprints stay solid for
// cars and bikes; on foot or on the board the nearby loot buildings open a
// door gap so the player can walk in, search, and leave without snagging.
//
// Pure geometry lives here. game.js owns when to open a building and feeds
// the wall rects into collision / camera.

import { interiorCamPose } from './house_interior.js';

export const ENTER_RADIUS_M = 28;
export const DOOR_WIDTH_M = 1.7;
export const WALL_THICK_M = 0.28;
export const INTERIOR_INSET_M = 1.35;
export const BUILDING_DOOR_REACH_M = 2.6;

function finite(v) { return typeof v === 'number' && Number.isFinite(v); }

export function polyBBox(pts) {
  let minx = Infinity, maxx = -Infinity, miny = Infinity, maxy = -Infinity;
  if (!Array.isArray(pts)) return null;
  for (const p of pts) {
    if (!p) continue;
    if (p[0] < minx) minx = p[0];
    if (p[0] > maxx) maxx = p[0];
    if (p[1] < miny) miny = p[1];
    if (p[1] > maxy) maxy = p[1];
  }
  if (!Number.isFinite(minx)) return null;
  return [minx, maxx, miny, maxy];
}

export function polyCentroid(pts) {
  if (!Array.isArray(pts) || pts.length < 3) return null;
  let x = 0, y = 0;
  for (const p of pts) { x += p[0]; y += p[1]; }
  return { x: x / pts.length, y: y / pts.length };
}

export function pointInPoly(x, y, pts) {
  if (!Array.isArray(pts) || pts.length < 3) return false;
  let inside = false;
  for (let i = 0, j = pts.length - 1; i < pts.length; j = i++) {
    const xi = pts[i][0], yi = pts[i][1], xj = pts[j][0], yj = pts[j][1];
    if ((yi > y) !== (yj > y) && x < ((xj - xi) * (y - yi)) / ((yj - yi) || 1e-9) + xi) inside = !inside;
  }
  return inside;
}

function edgeLen(a, b) {
  return Math.hypot(b[0] - a[0], b[1] - a[1]);
}

// Door sits on the longest edge, biased toward the loot approach so the
// opening faces the way the player already walks up.
export function doorOnFootprint(pts, approach) {
  if (!Array.isArray(pts) || pts.length < 3) return null;
  let best = null;
  for (let i = 0; i < pts.length; i++) {
    const a = pts[i], b = pts[(i + 1) % pts.length];
    const len = edgeLen(a, b);
    if (len < DOOR_WIDTH_M + 0.6) continue;
    const mx = (a[0] + b[0]) / 2, my = (a[1] + b[1]) / 2;
    let score = len;
    if (approach && finite(approach.x) && finite(approach.y)) {
      score += Math.max(0, 8 - Math.hypot(mx - approach.x, my - approach.y));
    }
    if (!best || score > best.score) {
      const tx = (b[0] - a[0]) / len, ty = (b[1] - a[1]) / len;
      best = {
        score, edge: i, x: mx, y: my, tx, ty, len,
        nx: -ty, ny: tx, // left normal; caller flips toward outside
      };
    }
  }
  if (!best) return null;
  const c = polyCentroid(pts);
  if (c) {
    const outward = (best.x - c.x) * best.nx + (best.y - c.y) * best.ny;
    if (outward < 0) { best.nx = -best.nx; best.ny = -best.ny; }
  }
  return best;
}

function rectPoly(x0, x1, y0, y1) {
  return [[x0, y0], [x1, y0], [x1, y1], [x0, y1]];
}

// Axis-aligned wall ring with a door gap. Works for the town's mostly
// rectangular footprints; odd polygons still get a usable ring from the bbox.
export function wallCollidersForBuilding(pts, approach) {
  const bb = polyBBox(pts);
  if (!bb) return { walls: [], door: null, room: null };
  const [minx, maxx, miny, maxy] = bb;
  const door = doorOnFootprint(pts, approach) || {
    x: maxx, y: (miny + maxy) / 2, tx: 0, ty: 1, nx: 1, ny: 0, len: maxy - miny,
  };
  const t = WALL_THICK_M;
  const gap = DOOR_WIDTH_M / 2;
  const walls = [];

  // Four bbox walls; the wall nearest the door is split around the gap.
  const faces = [
    { axis: 'x', at: minx, a0: miny, a1: maxy, nx: -1, ny: 0 },
    { axis: 'x', at: maxx, a0: miny, a1: maxy, nx: 1, ny: 0 },
    { axis: 'y', at: miny, a0: minx, a1: maxx, nx: 0, ny: -1 },
    { axis: 'y', at: maxy, a0: minx, a1: maxx, nx: 0, ny: 1 },
  ];
  let doorFace = faces[0], bestD = Infinity;
  for (const f of faces) {
    const dx = f.axis === 'x' ? f.at : door.x;
    const dy = f.axis === 'y' ? f.at : door.y;
    const d = Math.hypot(dx - door.x, dy - door.y);
    if (d < bestD) { bestD = d; doorFace = f; }
  }
  for (const f of faces) {
    if (f !== doorFace) {
      if (f.axis === 'x') walls.push(rectPoly(f.at - t / 2, f.at + t / 2, f.a0, f.a1));
      else walls.push(rectPoly(f.a0, f.a1, f.at - t / 2, f.at + t / 2));
      continue;
    }
    const doorAlong = f.axis === 'x' ? door.y : door.x;
    const left1 = Math.max(f.a0, doorAlong - gap);
    const right0 = Math.min(f.a1, doorAlong + gap);
    if (left1 - f.a0 > 0.2) {
      if (f.axis === 'x') walls.push(rectPoly(f.at - t / 2, f.at + t / 2, f.a0, left1));
      else walls.push(rectPoly(f.a0, left1, f.at - t / 2, f.at + t / 2));
    }
    if (f.a1 - right0 > 0.2) {
      if (f.axis === 'x') walls.push(rectPoly(f.at - t / 2, f.at + t / 2, right0, f.a1));
      else walls.push(rectPoly(right0, f.a1, f.at - t / 2, f.at + t / 2));
    }
  }

  const room = {
    x0: minx + INTERIOR_INSET_M,
    x1: maxx - INTERIOR_INSET_M,
    y0: miny + INTERIOR_INSET_M,
    y1: maxy - INTERIOR_INSET_M,
  };
  return {
    walls,
    door: {
      x: door.x, y: door.y, nx: doorFace.nx, ny: doorFace.ny,
      outside: { x: door.x + doorFace.nx * 1.8, y: door.y + doorFace.ny * 1.8 },
      inside: { x: door.x - doorFace.nx * 2.15, y: door.y - doorFace.ny * 2.15 },
    },
    room,
    bbox: bb,
  };
}

export function wallCollidersWithClearDoor(pts, approach, isBlocked) {
  const first = wallCollidersForBuilding(pts, approach);
  if (!first.door || typeof isBlocked !== 'function' || !isBlocked(first.door.outside.x, first.door.outside.y)) {
    return first;
  }
  const bb = first.bbox;
  if (!bb) return first;
  const [minx, maxx, miny, maxy] = bb;
  const faces = [
    { x: maxx, y: (miny + maxy) / 2 },
    { x: minx, y: (miny + maxy) / 2 },
    { x: (minx + maxx) / 2, y: maxy },
    { x: (minx + maxx) / 2, y: miny },
  ];
  for (const face of faces) {
    const pack = wallCollidersForBuilding(pts, face);
    if (pack.door && !isBlocked(pack.door.outside.x, pack.door.outside.y)) return pack;
  }
  return first;
}

export function interiorLootSpot(pts, approach) {
  const built = wallCollidersForBuilding(pts, approach);
  if (!built.door || !built.room) return null;
  const room = built.room;
  if (room.x1 - room.x0 < 0.8 || room.y1 - room.y0 < 0.8) return null;
  let x = built.door.inside.x;
  let y = built.door.inside.y;
  x = Math.min(room.x1, Math.max(room.x0, x));
  y = Math.min(room.y1, Math.max(room.y0, y));
  return { x, y, door: built.door, room };
}

export function canWalkIntoBuildings(vehicleType) {
  return vehicleType === 'walk' || vehicleType === 'skate';
}

export function createBuildingEntry(opts = {}) {
  let buildings = [];
  let lootByBuilding = new Map();
  let open = new Map(); // index -> wall pack
  let focus = null;

  function setBuildings(list) {
    buildings = Array.isArray(list) ? list : [];
    open.clear();
    focus = null;
  }

  function setLootPlaces(places) {
    lootByBuilding = new Map();
    for (const p of Array.isArray(places) ? places : []) {
      if (!p || p.home || p.id === 'home-cupboard' || !Number.isFinite(Number(p.buildingIndex))) continue;
      const i = Number(p.buildingIndex);
      if (!lootByBuilding.has(i)) lootByBuilding.set(i, p);
    }
  }

  function nearestBuildingIndex(x, y, maxD = 10) {
    let best = -1, bestD = maxD;
    for (let i = 0; i < buildings.length; i++) {
      const pts = buildings[i];
      const bb = polyBBox(pts);
      if (!bb) continue;
      if (x < bb[0] - maxD || x > bb[1] + maxD || y < bb[2] - maxD || y > bb[3] + maxD) continue;
      const c = polyCentroid(pts);
      if (!c) continue;
      const d = Math.hypot(c.x - x, c.y - y);
      if (d < bestD) { bestD = d; best = i; }
    }
    return best;
  }

  function bindLootToBuildings(places) {
    const next = [];
    for (const p of Array.isArray(places) ? places : []) {
      if (!p) continue;
      const copy = { ...p };
      if (copy.home || copy.id === 'home-cupboard') {
        delete copy.buildingIndex;
      } else if (!Number.isFinite(Number(copy.buildingIndex))) {
        const i = nearestBuildingIndex(Number(copy.x), Number(copy.y), 42);
        if (i >= 0 && (copy.kind === 'house' || copy.kind === 'store' || copy.kind === 'shed')) {
          copy.buildingIndex = i;
        }
      }
      next.push(copy);
    }
    setLootPlaces(next);
    return next;
  }

  function update(player, vehicleType) {
    if (!player || !finite(player.x) || !finite(player.y)) return open.size;
    if (!canWalkIntoBuildings(vehicleType)) {
      if (open.size) open.clear();
      return 0;
    }
    if (focus && Math.hypot(player.x - focus[0], player.y - focus[1]) < 2.5 && open.size) {
      return open.size;
    }
    focus = [player.x, player.y];
    const next = new Map();
    for (const [index, place] of lootByBuilding) {
      const pts = buildings[index];
      if (!pts) continue;
      const c = polyCentroid(pts);
      if (!c) continue;
      const bb = polyBBox(pts);
      const reach = ENTER_RADIUS_M + (bb ? 0.5 * Math.max(bb[1] - bb[0], bb[3] - bb[2]) : 0);
      if (Math.hypot(player.x - c.x, player.y - c.y) > reach) continue;
      const blocked = (x, y) => {
        for (let j = 0; j < buildings.length; j++) {
          if (j === index) continue;
          if (pointInPoly(x, y, buildings[j])) return true;
        }
        return false;
      };
      const pack = wallCollidersWithClearDoor(pts, place, blocked);
      if (pack.door && blocked(pack.door.outside.x, pack.door.outside.y)) continue;
      next.set(index, pack);
    }
    open = next;
    return open.size;
  }

  function isOpenIndex(index) {
    return open.has(index);
  }

  function wallColliders() {
    const out = [];
    for (const pack of open.values()) {
      for (const pts of pack.walls) out.push({ pts });
    }
    return out;
  }

  function insideBuilding(x, y) {
    for (const [index, pack] of open) {
      const pts = buildings[index];
      if (pts && pointInPoly(x, y, pts)) return { index, pack, pts };
    }
    return null;
  }

  function nearestDoor(x, y, reach = BUILDING_DOOR_REACH_M) {
    let best = null, bestD = reach;
    for (const [index, pack] of open) {
      if (!pack.door) continue;
      const d = Math.hypot(pack.door.x - x, pack.door.y - y);
      if (d <= bestD) {
        bestD = d;
        best = { index, door: pack.door, dist: d, inside: pointInPoly(x, y, buildings[index]) };
      }
    }
    return best;
  }

  function doorAssist(x, y) {
    const hit = nearestDoor(x, y, 1.4);
    if (!hit) return { dx: 0, dy: 0 };
    const door = hit.door;
    // Slide toward the door centre along the wall tangent.
    const tx = -door.ny, ty = door.nx;
    const along = (x - door.x) * tx + (y - door.y) * ty;
    const pull = Math.max(-0.07, Math.min(0.07, -along * 0.4));
    return { dx: tx * pull, dy: ty * pull };
  }

  function interiorCamera(player) {
    const hit = insideBuilding(player.x, player.y);
    if (hit) {
      const pose = interiorCamPose(hit.pack.room, player);
      return pose ? { ...pose, index: hit.index } : null;
    }
    const door = nearestDoor(player.x, player.y, 3.4);
    if (!door) return null;
    // Outside the door the chase cam otherwise collapses into the backpack.
    const back = {
      x0: Math.min(player.x, door.door.outside.x) - 2.2,
      x1: Math.max(player.x, door.door.outside.x) + 2.2,
      y0: Math.min(player.y, door.door.outside.y) - 2.2,
      y1: Math.max(player.y, door.door.outside.y) + 2.2,
    };
    const pose = interiorCamPose(back, player);
    return pose ? { ...pose, index: door.index, approach: true } : null;
  }

  return {
    setBuildings,
    setLootPlaces,
    bindLootToBuildings,
    update,
    isOpenIndex,
    wallColliders,
    insideBuilding,
    nearestDoor,
    doorAssist,
    interiorCamera,
    openCount: () => open.size,
    nearestBuildingIndex,
  };
}
