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

export function houseCameraRoom(houseSpec) {
  const body = houseSpec && houseSpec.body;
  if (!body) return null;
  const pad = 0.28;
  return {
    x0: body.x0 + pad,
    x1: body.x1 - pad,
    y0: body.y0 + pad,
    y1: body.y1 - pad,
  };
}

export function doorCameraRect(door, half = 0.92, depthOut = 2.55, depthIn = 1.35) {
  if (!door || !finite(door.x) || !finite(door.y)) return null;
  const nx = Number.isFinite(door.nx) ? door.nx : 1;
  const ny = Number.isFinite(door.ny) ? door.ny : 0;
  const tx = -ny, ty = nx;
  const xs = [], ys = [];
  for (const along of [-half, half]) {
    for (const dist of [-depthIn, depthOut]) {
      xs.push(door.x + tx * along + nx * dist);
      ys.push(door.y + ty * along + ny * dist);
    }
  }
  return {
    x0: Math.min(...xs), x1: Math.max(...xs),
    y0: Math.min(...ys), y1: Math.max(...ys),
  };
}

export function houseDoorwayCamRect(houseSpec) {
  if (!houseSpec || !houseSpec.body || !houseSpec.door_scene) return null;
  const [dx, dy] = houseSpec.door_scene;
  const body = houseSpec.body;
  const nx = Math.abs(dx - body.x1) <= Math.abs(dx - body.x0) ? 1 : -1;
  return doorCameraRect(
    { x: dx, y: dy, nx, ny: 0 },
    HOUSE_DOOR_GAP_HALF_M + 0.12,
    2.55,
    1.35,
  );
}

export function houseDoorNormal(houseSpec) {
  if (!houseSpec || !houseSpec.body || !houseSpec.door_scene) return { nx: 1, ny: 0 };
  const [dx] = houseSpec.door_scene;
  const nx = Math.abs(dx - houseSpec.body.x1) <= Math.abs(dx - houseSpec.body.x0) ? 1 : -1;
  return { nx, ny: 0 };
}

export function houseDoorApproach(houseSpec, x, y, sticky = false) {
  if (!houseSpec || !houseSpec.body || !houseSpec.door_scene || !finite(x) || !finite(y)) return false;
  const [dx, dy] = houseSpec.door_scene;
  const { nx, ny } = houseDoorNormal(houseSpec);
  const along = (x - dx) * nx + (y - dy) * ny;
  const side = (x - dx) * -ny + (y - dy) * nx;
  const reach = sticky ? 3.45 : 3.15;
  const half = sticky ? HOUSE_DOOR_GAP_HALF_M + 0.92 : HOUSE_DOOR_GAP_HALF_M + 0.42;
  const minAlong = sticky ? -0.62 : -0.12;
  return along >= minAlong && along <= reach && Math.abs(side) <= half;
}

export function houseCameraZone(houseSpec, x, y) {
  if (!houseSpec || !houseSpec.body || !finite(x) || !finite(y)) return false;
  // Keep the interior camera on the house and its doorway. A wide pad around
  // the whole body would steal the camera from a neighbouring loot building.
  if (pointInRect(x, y, houseBodyClearRect(houseSpec, 0.55))) return true;
  return houseDoorApproach(houseSpec, x, y, true);
}

export function houseInteriorCamera(houseSpec, player, sticky = false) {
  if (!houseSpec || !player) return null;
  const inside = insideHouseRoom(houseSpec, player.x, player.y)
    || pointInRect(player.x, player.y, houseSpec.body)
    || (sticky && pointInRect(player.x, player.y, houseBodyClearRect(houseSpec, 0.28)));
  if (inside) {
    const room = houseCameraRoom(houseSpec) || houseInteriorRect(houseSpec);
    return interiorCamPose(room, player, {
      dist: 2.05, height: 1.82, allowOutside: false,
      extraRooms: [houseDoorwayCamRect(houseSpec)].filter(Boolean),
    });
  }
  if (!houseDoorApproach(houseSpec, player.x, player.y, sticky)) return null;
  // Doorway / porch: keep a chase camera behind the walker so the opening
  // stays in frame and the lens does not collapse into the backpack.
  const pose = interiorCamPose(null, player, { dist: 2.7, height: 1.95, allowOutside: true, doorway: true });
  return keepCameraOutsideRect(pose, player, houseSpec.body, houseDoorNormal(houseSpec));
}

// If the walker is outside and a behind-camera would sit indoors, keep the
// lens on the exterior side of the wall. Slide along the wall instead of
// parking the camera in front of the player.
export function keepCameraOutsideRect(pose, player, rect, outward) {
  if (!pose || !player || !rect || !outward) return pose;
  const camInside = pose.camX >= rect.x0 && pose.camX <= rect.x1
    && pose.camY >= rect.y0 && pose.camY <= rect.y1;
  if (!camInside) return pose;
  const nx = Number.isFinite(outward.nx) ? outward.nx : 1;
  const ny = Number.isFinite(outward.ny) ? outward.ny : 0;
  const tx = -ny, ty = nx;
  const margin = 0.28;
  let camX = pose.camX;
  let camY = pose.camY;
  if (Math.abs(nx) >= Math.abs(ny)) {
    camX = nx >= 0 ? rect.x1 + margin : rect.x0 - margin;
  } else {
    camY = ny >= 0 ? rect.y1 + margin : rect.y0 - margin;
  }
  let dist = Math.hypot(camX - player.x, camY - player.y);
  if (dist < 1.18) {
    const side = ((player.x - camX) * tx + (player.y - camY) * ty) >= 0 ? 1 : -1;
    camX += tx * side * 1.25;
    camY += ty * side * 1.25;
    dist = Math.hypot(camX - player.x, camY - player.y);
  }
  return {
    ...pose,
    camX, camY,
    dist,
  };
}

function angDelta(a, b) {
  if (!Number.isFinite(a) || !Number.isFinite(b)) return 0;
  let d = a - b;
  d = ((d + Math.PI) % (Math.PI * 2) + Math.PI * 2) % (Math.PI * 2) - Math.PI;
  return d;
}

export function interiorCamPose(room, player, opts = {}) {
  if (!player) return null;
  const dist = Number.isFinite(opts.dist) ? opts.dist : 2.05;
  const height = Number.isFinite(opts.height) ? opts.height : 1.82;
  const pad = Number.isFinite(opts.pad) ? opts.pad : 0.18;
  const allowOutside = !!opts.allowOutside || !room;
  const extraRooms = Array.isArray(opts.extraRooms) ? opts.extraRooms.filter(Boolean) : [];
  const inCamSpace = (x, y) => {
    if (room && x >= room.x0 + pad && x <= room.x1 - pad && y >= room.y0 + pad && y <= room.y1 - pad) {
      return true;
    }
    for (const extra of extraRooms) {
      if (x >= extra.x0 && x <= extra.x1 && y >= extra.y0 && y <= extra.y1) return true;
    }
    return !room;
  };
  const fx = Number.isFinite(player.h) ? Math.sin(player.h) : 0;
  const fy = Number.isFinite(player.h) ? Math.cos(player.h) : 1;
  const backAng = Math.atan2(-fx, -fy);
  const lengths = [dist, dist * 0.82, dist * 0.64, 1.25];
  let best = null;
  for (let step = 0; step < 16; step++) {
    const swing = step === 0 ? 0 : ((step % 2 ? 1 : -1) * Math.ceil(step / 2) * (Math.PI / 8));
    const ang = backAng + swing;
    const dx = Math.sin(ang);
    const dy = Math.cos(ang);
    for (const len of lengths) {
      let x = player.x + dx * len;
      let y = player.y + dy * len;
      if (room && !allowOutside) {
        if (!inCamSpace(x, y)) continue;
      } else if (room && allowOutside) {
        // Doorway may sit just outside the room; still keep the lens out of
        // the far walls by clamping only when the unclamped point is wildly out.
        const loose = 1.8;
        if (x < room.x0 - loose || x > room.x1 + loose || y < room.y0 - loose || y > room.y1 + loose) continue;
      }
      const d = Math.hypot(x - player.x, y - player.y);
      if (d < 1.05) continue;
      const behind = 1 - Math.min(1, Math.abs(angDelta(ang, backAng)) / Math.PI);
      const score = d + behind * 1.35 - Math.abs(swing) * 0.08;
      if (!best || score > best.score) best = { x, y, d, score };
      break;
    }
  }
  let camX = player.x - fx * Math.min(dist, 1.6);
  let camY = player.y - fy * Math.min(dist, 1.6);
  if (best) { camX = best.x; camY = best.y; }
  else if (room && !allowOutside) {
    camX = Math.min(room.x1 - pad, Math.max(room.x0 + pad, camX));
    camY = Math.min(room.y1 - pad, Math.max(room.y0 + pad, camY));
  }
  return {
    inside: true,
    doorway: !!opts.doorway,
    lookX: player.x,
    lookY: player.y,
    lookH: 1.12,
    camX, camY,
    height,
    dist: Math.hypot(camX - player.x, camY - player.y),
  };
}
