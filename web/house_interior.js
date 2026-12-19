// Player-house interior placement: furniture sits on the floor, inside the
// walls, clear of the door aisle. Pure helpers (no THREE, no DOM) so Node
// tests can lock the rules. The house site owns collision; this file owns
// "does this piece belong in the room, and where should it snap?"

export const INTERIOR_FURNITURE = Object.freeze([
  'bedroll', 'stash', 'workbench', 'board_rack', 'campfire', 'water_collector',
]);

export const INTERIOR_WALL_INSET_M = 0.38;
export const INTERIOR_DOOR_AISLE_M = 1.9;
export const INTERIOR_SNAP_M = 0.5;
export const HOUSE_DOOR_GAP_HALF_M = 0.78; // 1.56 m opening; walk radius is 0.3 m

const FURNITURE = new Set(INTERIOR_FURNITURE);

function finite(v) { return typeof v === 'number' && Number.isFinite(v); }

export function isInteriorFurniture(type) {
  return FURNITURE.has(String(type || ''));
}

export function houseInteriorRect(houseSpec) {
  const body = houseSpec && houseSpec.body;
  if (!body) return null;
  return {
    x0: body.x0 + INTERIOR_WALL_INSET_M,
    x1: body.x1 - INTERIOR_WALL_INSET_M,
    y0: body.y0 + INTERIOR_WALL_INSET_M,
    y1: body.y1 - INTERIOR_WALL_INSET_M,
  };
}

export function houseBodyClearRect(houseSpec, pad = 0.12) {
  const body = houseSpec && houseSpec.body;
  if (!body) return null;
  return {
    x0: body.x0 - pad, x1: body.x1 + pad,
    y0: body.y0 - pad, y1: body.y1 + pad,
  };
}

export function pointInRect(x, y, r) {
  return !!(r && finite(x) && finite(y) && x >= r.x0 && x <= r.x1 && y >= r.y0 && y <= r.y1);
}

export function rectFromFootprint(fp) {
  if (!fp) return null;
  return { x0: fp.cx - fp.hw, x1: fp.cx + fp.hw, y0: fp.cy - fp.hd, y1: fp.cy + fp.hd };
}

export function rectsOverlap(a, b) {
  if (!a || !b) return false;
  const EPS = 1e-9;
  return a.x0 < b.x1 - EPS && a.x1 > b.x0 + EPS && a.y0 < b.y1 - EPS && a.y1 > b.y0 + EPS;
}

export function footprintInsideRect(fp, room) {
  const r = rectFromFootprint(fp);
  if (!r || !room) return false;
  return r.x0 >= room.x0 - 1e-6 && r.x1 <= room.x1 + 1e-6
    && r.y0 >= room.y0 - 1e-6 && r.y1 <= room.y1 + 1e-6;
}

// Door aisle: a strip from the front door into the room so furniture never
// plugs the only way in or out.
export function doorAisleRect(houseSpec) {
  if (!houseSpec || !houseSpec.body || !houseSpec.door_scene) return null;
  const [dx, dy] = houseSpec.door_scene;
  const inward = houseSpec.body.x0 < dx ? -1 : 1;
  const depth = Math.min(3.1, Math.abs(houseSpec.body.x1 - houseSpec.body.x0) * 0.55);
  const xA = dx;
  const xB = dx + inward * depth;
  return {
    x0: Math.min(xA, xB),
    x1: Math.max(xA, xB),
    y0: dy - INTERIOR_DOOR_AISLE_M / 2,
    y1: dy + INTERIOR_DOOR_AISLE_M / 2,
  };
}

export function insideHouseRoom(houseSpec, x, y) {
  return pointInRect(x, y, houseInteriorRect(houseSpec));
}

export function snapInteriorPoint(houseSpec, x, y) {
  const room = houseInteriorRect(houseSpec);
  if (!room || !finite(x) || !finite(y)) return { x, y };
  const snap = (v) => Math.round(v / INTERIOR_SNAP_M) * INTERIOR_SNAP_M;
  let sx = snap(x);
  let sy = snap(y);
  // Wall-align when the pointer is already close to a wall: furniture reads
  // as "set against the wall" instead of floating in the middle of a snap.
  const wallPull = 0.72;
  if (Math.abs(x - room.x0) <= wallPull) sx = room.x0 + 0.55;
  else if (Math.abs(x - room.x1) <= wallPull) sx = room.x1 - 0.55;
  if (Math.abs(y - room.y0) <= wallPull) sy = room.y0 + 0.45;
  else if (Math.abs(y - room.y1) <= wallPull) sy = room.y1 - 0.45;
  sx = Math.min(room.x1 - 0.2, Math.max(room.x0 + 0.2, sx));
  sy = Math.min(room.y1 - 0.2, Math.max(room.y0 + 0.2, sy));
  return { x: sx, y: sy };
}

export function validateInteriorFurniture(type, fp, houseSpec) {
  if (!isInteriorFurniture(type)) {
    return { ok: false, reason: 'house', message: 'Build floors and walls in the yard — furniture goes inside' };
  }
  const room = houseInteriorRect(houseSpec);
  if (!footprintInsideRect(fp, room)) {
    return { ok: false, reason: 'house-wall', message: 'Keep it on the floor, inside the walls' };
  }
  const aisle = doorAisleRect(houseSpec);
  if (rectsOverlap(rectFromFootprint(fp), aisle)) {
    return { ok: false, reason: 'door-aisle', message: 'Leave the doorway clear' };
  }
  return { ok: true, reason: 'ok', message: 'Ready to set down inside' };
}

export function houseDoorGap(houseSpec) {
  const [dx, dy] = houseSpec.door_scene;
  return {
    x: dx,
    y: dy,
    half: HOUSE_DOOR_GAP_HALF_M,
    y0: dy - HOUSE_DOOR_GAP_HALF_M,
    y1: dy + HOUSE_DOOR_GAP_HALF_M,
  };
}

// Pull a walker toward the door centreline so the 1.56 m opening never
// catches a shoulder on the jamb. Only while close to an open door.
export function doorAssistDelta(houseSpec, x, y, doorOpen) {
  if (!doorOpen || !houseSpec || !finite(x) || !finite(y)) return { dx: 0, dy: 0 };
  const gap = houseDoorGap(houseSpec);
  const along = Math.abs(x - gap.x);
  if (along > 1.35) return { dx: 0, dy: 0 };
  if (y < gap.y0 - 0.35 || y > gap.y1 + 0.35) return { dx: 0, dy: 0 };
  const targetY = gap.y;
  const pull = Math.max(-0.08, Math.min(0.08, (targetY - y) * 0.35));
  return { dx: 0, dy: pull };
}

export function houseInteriorCamera(houseSpec, player) {
  if (!houseSpec || !player) return null;
  const room = houseInteriorRect(houseSpec);
  if (!room || !insideHouseRoom(houseSpec, player.x, player.y)) return null;
  return interiorCamPose(room, player);
}

export function interiorCamPose(room, player) {
  if (!room || !player) return null;
  const fx = Number.isFinite(player.h) ? Math.sin(player.h) : 0;
  const fy = Number.isFinite(player.h) ? Math.cos(player.h) : 1;
  const tries = [
    [-fx, -fy], [fx, fy], [-fy, fx], [fy, -fx],
    [1, 0], [-1, 0], [0, 1], [0, -1],
  ];
  let camX = player.x, camY = player.y, best = -1;
  for (const [dx, dy] of tries) {
    const len = Math.hypot(dx, dy) || 1;
    let x = player.x + (dx / len) * 1.85;
    let y = player.y + (dy / len) * 1.85;
    x = Math.min(room.x1 - 0.15, Math.max(room.x0 + 0.15, x));
    y = Math.min(room.y1 - 0.15, Math.max(room.y0 + 0.15, y));
    const d = Math.hypot(x - player.x, y - player.y);
    if (d > best) { best = d; camX = x; camY = y; }
  }
  return {
    inside: true,
    lookX: player.x,
    lookY: player.y,
    camX, camY,
    height: 1.7,
    dist: 1.85,
  };
}
