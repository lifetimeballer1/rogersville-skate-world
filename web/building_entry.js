// Walk-in entry for lootable town buildings. Solid footprints stay solid for
// cars and bikes; on foot or on the board the nearby loot buildings open a
// door gap so the player can walk in, search, and leave without snagging.
//
// Pure geometry lives here. game.js owns when to open a building and feeds
// the wall rects into collision / camera.

import { doorCameraRect, interiorCamPose, keepCameraOutsideRect } from './house_interior.js';

export const ENTER_RADIUS_M = 28;
export const DOOR_WIDTH_M = 1.7;
export const WALL_THICK_M = 0.55;
export const INTERIOR_INSET_M = 1.35;
export const BUILDING_DOOR_REACH_M = 2.6;
export const COLLISION_STEP_M = 0.18;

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

export function polyArea(pts) {
  if (!Array.isArray(pts) || pts.length < 3) return 0;
  let a = 0;
  for (let i = 0, j = pts.length - 1; i < pts.length; j = i++) {
    a += pts[j][0] * pts[i][1] - pts[i][0] * pts[j][1];
  }
  return Math.abs(a) * 0.5;
}

// Prefer the tightest footprint that actually contains the point so a
// large overlapping collider cannot steal an interior container.
export function containingBuildingIndex(x, y, buildings) {
  let best = -1, bestA = Infinity;
  if (!Array.isArray(buildings)) return -1;
  for (let i = 0; i < buildings.length; i++) {
    const pts = buildings[i];
    if (!pointInPoly(x, y, pts)) continue;
    const area = polyArea(pts);
    if (!(area >= 8)) continue;
    if (area < bestA) { bestA = area; best = i; }
  }
  return best;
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
  const cameraRoom = {
    x0: minx + 0.38,
    x1: maxx - 0.38,
    y0: miny + 0.38,
    y1: maxy - 0.38,
  };
  // Corner posts so a diagonal skate hit cannot squeeze through a wall joint.
  const post = Math.max(t, 0.42);
  walls.push(rectPoly(minx - post / 2, minx + post / 2, miny - post / 2, miny + post / 2));
  walls.push(rectPoly(maxx - post / 2, maxx + post / 2, miny - post / 2, miny + post / 2));
  walls.push(rectPoly(minx - post / 2, minx + post / 2, maxy - post / 2, maxy + post / 2));
  walls.push(rectPoly(maxx - post / 2, maxx + post / 2, maxy - post / 2, maxy + post / 2));
  return {
    walls,
    door: {
      x: door.x, y: door.y, nx: doorFace.nx, ny: doorFace.ny,
      outside: { x: door.x + doorFace.nx * 1.8, y: door.y + doorFace.ny * 1.8 },
      inside: { x: door.x - doorFace.nx * 2.15, y: door.y - doorFace.ny * 2.15 },
    },
    room,
    cameraRoom,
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
  let nearby = new Map(); // index -> wall pack (player close enough to use the door)
  let open = new Map(); // index -> wall pack (door actually open: walls replace solid footprint)
  let doorOpen = new Map(); // index -> bool
  let focus = null;

  function setBuildings(list) {
    buildings = Array.isArray(list) ? list : [];
    nearby.clear();
    open.clear();
    focus = null;
    rebuildIndex();
  }

  function setDoorOpen(index, isOpen) {
    const i = Number(index);
    if (!Number.isFinite(i)) return false;
    doorOpen.set(i, !!isOpen);
    if (!isOpen) open.delete(i);
    return true;
  }

  function isDoorOpen(index) {
    return !!doorOpen.get(Number(index));
  }

  function setLootPlaces(places) {
    lootByBuilding = new Map();
    for (const p of Array.isArray(places) ? places : []) {
      if (!p || p.home || p.id === 'home-cupboard' || !Number.isFinite(Number(p.buildingIndex))) continue;
      const i = Number(p.buildingIndex);
      if (buildings[i] && polyArea(buildings[i]) < 8) continue;
      if (!lootByBuilding.has(i)) lootByBuilding.set(i, p);
      else {
        const prev = lootByBuilding.get(i);
        if (prev && !prev.door && p.door) lootByBuilding.set(i, p);
      }
    }
  }

  function nearestBuildingIndex(x, y, maxD = 10) {
    let best = -1, bestD = maxD;
    for (let i = 0; i < buildings.length; i++) {
      const pts = buildings[i];
      if (polyArea(pts) < 8) continue;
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

  function bindIndexForPoint(x, y) {
    if (!finite(x) || !finite(y)) return -1;
    const inside = containingBuildingIndex(x, y, buildings);
    if (inside >= 0) return inside;
    return nearestBuildingIndex(x, y, 42);
  }

  function bindLootToBuildings(places) {
    const next = [];
    for (const p of Array.isArray(places) ? places : []) {
      if (!p) continue;
      const copy = { ...p };
      if (copy.home || copy.id === 'home-cupboard') {
        delete copy.buildingIndex;
      } else if (copy.kind === 'house' || copy.kind === 'store' || copy.kind === 'shed') {
        const x = Number(copy.x), y = Number(copy.y);
        const extra = typeof copy.id === 'string' && /:c\d+$/.test(copy.id);
        const parentId = extra ? copy.id.replace(/:c\d+$/, '') : null;
        const parent = parentId ? next.find((q) => q && q.id === parentId) : null;
        const parentIndex = parent && Number.isFinite(Number(parent.buildingIndex))
          ? Number(parent.buildingIndex) : -1;
        const parentPts = parentIndex >= 0 ? buildings[parentIndex] : null;
        if (parentPts && finite(x) && finite(y) && pointInPoly(x, y, parentPts)) {
          copy.buildingIndex = parentIndex;
        } else {
          const bound = bindIndexForPoint(x, y);
          if (bound >= 0) copy.buildingIndex = bound;
        }
      }
      next.push(copy);
    }
    setLootPlaces(next);
    return next;
  }

  const CELL = 40;
  const cellMap = new Map();
  const cellKey = (i, j) => i + ',' + j;
  function rebuildIndex() {
    cellMap.clear();
    for (let j = 0; j < buildings.length; j++) {
      const bb = polyBBox(buildings[j]);
      if (!bb) continue;
      const i0 = Math.floor(bb[0] / CELL), i1 = Math.floor(bb[1] / CELL);
      const j0 = Math.floor(bb[2] / CELL), j1 = Math.floor(bb[3] / CELL);
      for (let i = i0; i <= i1; i++) {
        for (let k = j0; k <= j1; k++) {
          const key = cellKey(i, k);
          let list = cellMap.get(key);
          if (!list) { list = []; cellMap.set(key, list); }
          list.push(j);
        }
      }
    }
  }
  rebuildIndex();

  function update(player, vehicleType) {
    if (!player || !finite(player.x) || !finite(player.y)) return open.size;
    if (!canWalkIntoBuildings(vehicleType)) {
      if (open.size) open.clear();
      nearby.clear();
      return 0;
    }
    if (focus && Math.hypot(player.x - focus[0], player.y - focus[1]) < 2.5 && nearby.size) {
      refreshOpenFromNearby();
      return open.size;
    }
    focus = [player.x, player.y];
    const nextNear = new Map();
    for (const [index, place] of lootByBuilding) {
      const pts = buildings[index];
      if (!pts) continue;
      if (polyArea(pts) < 8) continue; // skip wall slabs, posts, and house pieces
      const c = polyCentroid(pts);
      if (!c) continue;
      const bb = polyBBox(pts);
      const reach = ENTER_RADIUS_M + (bb ? 0.5 * Math.max(bb[1] - bb[0], bb[3] - bb[2]) : 0);
      if (Math.hypot(player.x - c.x, player.y - c.y) > reach) continue;
      const blocked = (x, y) => {
        const i = Math.floor(x / CELL), k = Math.floor(y / CELL);
        const list = cellMap.get(cellKey(i, k));
        if (!list) return false;
        for (const j of list) {
          if (j === index) continue;
          if (pointInPoly(x, y, buildings[j])) return true;
        }
        return false;
      };
      const pack = wallCollidersWithClearDoor(pts, place, blocked);
      // Keep the pack even if every door face is crowded: the player still
      // needs a prompt, and a later collision merge can free a face.
      if (!pack || !pack.door) continue;
      nextNear.set(index, pack);
    }
    nearby = nextNear;
    refreshOpenFromNearby();
    return open.size;
  }

  function refreshOpenFromNearby() {
    const next = new Map();
    for (const [index, pack] of nearby) {
      if (doorOpen.get(index)) next.set(index, pack);
    }
    open = next;
  }

  function isOpenIndex(index) {
    return open.has(index);
  }

  function isNearbyIndex(index) {
    return nearby.has(index);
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
      // Wall rings are bbox-based, so a rotated footprint can leave the
      // walk-in point outside the polygon while still inside the room.
      const bb = pack && pack.bbox;
      if (bb && x >= bb[0] && x <= bb[1] && y >= bb[2] && y <= bb[3]) {
        return { index, pack, pts };
      }
    }
    return null;
  }

  function nearestDoor(x, y, reach = BUILDING_DOOR_REACH_M) {
    let best = null, bestD = reach;
    for (const [index, pack] of nearby) {
      if (!pack.door) continue;
      const d = Math.hypot(pack.door.x - x, pack.door.y - y);
      if (d <= bestD) {
        bestD = d;
        best = {
          index, door: pack.door, dist: d,
          inside: pointInPoly(x, y, buildings[index]),
          open: !!doorOpen.get(index),
        };
      }
    }
    return best;
  }

  function doorAssist(x, y) {
    const hit = nearestDoor(x, y, 1.4);
    if (!hit || !hit.open) return { dx: 0, dy: 0 };
    const door = hit.door;
    // Slide toward the door centre along the wall tangent.
    const tx = -door.ny, ty = door.nx;
    const along = (x - door.x) * tx + (y - door.y) * ty;
    const pull = Math.max(-0.07, Math.min(0.07, -along * 0.4));
    return { dx: tx * pull, dy: ty * pull };
  }

  let camMode = 'chase';
  let camIndex = -1;

  function inDoorCorridor(player, door, sticky) {
    if (!player || !door) return false;
    const dx = player.x - door.x, dy = player.y - door.y;
    const along = dx * door.nx + dy * door.ny;
    const side = dx * -door.ny + dy * door.nx;
    const reach = sticky ? 3.45 : 3.15;
    const half = sticky ? 1.62 : 1.12;
    const minAlong = sticky ? -0.72 : -0.18;
    return along >= minAlong && along <= reach && Math.abs(side) <= half;
  }

  function interiorCamera(player) {
    const hit = insideBuilding(player.x, player.y);
    if (hit) {
      camMode = 'interior';
      camIndex = hit.index;
      const room = (hit.pack && (hit.pack.cameraRoom || hit.pack.room)) || null;
      const extra = hit.pack && hit.pack.door ? doorCameraRect(hit.pack.door) : null;
      const pose = interiorCamPose(room, player, {
        dist: 2.05, height: 1.82, extraRooms: extra ? [extra] : [],
      });
      return pose ? { ...pose, index: hit.index } : null;
    }
    const sticky = camMode === 'doorway';
    const door = nearestDoor(player.x, player.y, sticky ? 4.2 : 3.3);
    if (!door || !inDoorCorridor(player, door.door, sticky && camIndex === door.index)) {
      camMode = 'chase';
      camIndex = -1;
      return null;
    }
    camMode = 'doorway';
    camIndex = door.index;
    // Outside the door the chase cam otherwise collapses into the backpack
    // or clips through the wall. Stay behind the walker and look at them.
    const pose = interiorCamPose(null, player, {
      dist: 2.7, height: 1.95, allowOutside: true, doorway: true,
    });
    const bb = buildings[door.index] ? polyBBox(buildings[door.index]) : null;
    const rect = bb ? { x0: bb[0], x1: bb[1], y0: bb[2], y1: bb[3] } : null;
    const kept = keepCameraOutsideRect(pose, player, rect, door.door);
    return kept ? { ...kept, index: door.index, approach: true } : null;
  }

  return {
    setBuildings,
    setLootPlaces,
    bindLootToBuildings,
    update,
    isOpenIndex,
    isNearbyIndex,
    setDoorOpen,
    isDoorOpen,
    wallColliders,
    insideBuilding,
    nearestDoor,
    doorAssist,
    interiorCamera,
    openCount: () => open.size,
    nearestBuildingIndex,
    packFor: (index) => nearby.get(Number(index)) || open.get(Number(index)) || null,
  };
}

// Push a circle out of polygon colliders. Shared by tests and the runtime
// wall check so a skate step cannot skip a closed footprint.
export function pushOutOfPolys(x, y, r, polys) {
  let dx = 0, dy = 0, hit = false;
  for (const c of Array.isArray(polys) ? polys : []) {
    const pts = c && c.pts ? c.pts : c;
    if (!Array.isArray(pts) || pts.length < 3) continue;
    const cx = x + dx, cy = y + dy;
    const inside = pointInPoly(cx, cy, pts);
    let bx = 0, by = 0, bd = Infinity;
    for (let i = 0; i < pts.length; i++) {
      const a = pts[i], b = pts[(i + 1) % pts.length];
      const ex = b[0] - a[0], ey = b[1] - a[1];
      const l2 = ex * ex + ey * ey || 1e-9;
      const t = Math.max(0, Math.min(1, ((cx - a[0]) * ex + (cy - a[1]) * ey) / l2));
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

export function collideAlongMove(x0, y0, x1, y1, r, polys) {
  const dist = Math.hypot(x1 - x0, y1 - y0);
  const steps = Math.max(1, Math.ceil(dist / COLLISION_STEP_M));
  let x = x0, y = y0, hit = false;
  const sx = (x1 - x0) / steps, sy = (y1 - y0) / steps;
  for (let i = 1; i <= steps; i++) {
    let nx = x + sx;
    let ny = y + sy;
    const push = pushOutOfPolys(nx, ny, r, polys);
    if (push[2]) {
      hit = true;
      nx += push[0];
      ny += push[1];
      // Thin walls can eject the centre to the far face. Keep the last
      // free pose so a skate dash cannot tunnel or merge through.
      const jumped = Math.hypot(nx - x, ny - y) > COLLISION_STEP_M + r * 0.35;
      const again = pushOutOfPolys(nx, ny, r, polys);
      if (again[2] || jumped) {
        nx = x;
        ny = y;
      }
    }
    x = nx;
    y = ny;
  }
  return { x, y, hit };
}
