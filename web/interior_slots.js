// Interior anchor slots for loot containers. Tied to building bounds and
// archetype so custom interiors can drop in later without rewriting loot.
// Pure module: no THREE, no DOM.

import { polyBBox, polyCentroid, doorOnFootprint, wallCollidersForBuilding, INTERIOR_INSET_M, pointInPoly } from './building_entry.js';

export const SLOT_WALL_INSET_M = 0.95;
export const SLOT_DOOR_CLEAR_M = 1.55;
export const SLOT_MIN_SEP_M = 1.35;

function finite(v) { return typeof v === 'number' && Number.isFinite(v); }

export const ARCHETYPE_SLOTS = Object.freeze({
  house: Object.freeze(['fridge', 'cupboard', 'crate', 'cupboard']),
  store: Object.freeze(['crate', 'fridge', 'shelf', 'crate', 'toolbox']),
  shed: Object.freeze(['crate', 'toolbox', 'crate']),
  dwelling: Object.freeze(['fridge', 'cupboard', 'crate']),
  shop: Object.freeze(['crate', 'fridge', 'shelf']),
  storage: Object.freeze(['crate', 'toolbox']),
});

export function archetypeForKind(kind) {
  const k = String(kind || 'house');
  if (k === 'store' || k === 'shop' || k === 'retail' || k === 'commercial') return 'store';
  if (k === 'shed' || k === 'garage' || k === 'storage' || k === 'barn') return 'shed';
  return 'house';
}

export function roomFromFootprint(pts, approach) {
  const pack = wallCollidersForBuilding(pts, approach);
  if (pack && pack.room && pack.door) return pack;
  const bb = polyBBox(pts);
  if (!bb) return null;
  return {
    walls: [],
    door: doorOnFootprint(pts, approach),
    room: {
      x0: bb[0] + INTERIOR_INSET_M,
      x1: bb[1] - INTERIOR_INSET_M,
      y0: bb[2] + INTERIOR_INSET_M,
      y1: bb[3] - INTERIOR_INSET_M,
    },
    bbox: bb,
  };
}

function distToDoorAisle(x, y, door) {
  if (!door) return Infinity;
  const tx = -door.ny, ty = door.nx;
  const along = (x - door.x) * tx + (y - door.y) * ty;
  const inward = (x - door.x) * -door.nx + (y - door.y) * -door.ny;
  if (inward < -0.2 || inward > 3.4) return Math.hypot(x - door.x, y - door.y);
  return Math.abs(along);
}

// Wall-hugging slots inside the room, doorway aisle kept clear.
export function interiorAnchorSlots(pts, approach) {
  const pack = roomFromFootprint(pts, approach);
  if (!pack || !pack.room) return [];
  const room = pack.room;
  if (room.x1 - room.x0 < 0.7 || room.y1 - room.y0 < 0.7) return [];
  const door = pack.door;
  const inset = SLOT_WALL_INSET_M;
  const slots = [];
  const xs = [];
  const ys = [];
  const x0 = room.x0 + 0.15, x1 = room.x1 - 0.15;
  const y0 = room.y0 + 0.15, y1 = room.y1 - 0.15;
  const nx = Math.max(2, Math.round((x1 - x0) / 1.6));
  const ny = Math.max(2, Math.round((y1 - y0) / 1.6));
  for (let i = 0; i <= nx; i++) xs.push(x0 + (x1 - x0) * (i / nx));
  for (let j = 0; j <= ny; j++) ys.push(y0 + (y1 - y0) * (j / ny));
  for (const x of xs) {
    slots.push({ x, y: room.y0 + inset * 0.35, wall: 's', yaw: 0 });
    slots.push({ x, y: room.y1 - inset * 0.35, wall: 'n', yaw: Math.PI });
  }
  for (const y of ys) {
    slots.push({ x: room.x0 + inset * 0.35, y, wall: 'w', yaw: Math.PI / 2 });
    slots.push({ x: room.x1 - inset * 0.35, y, wall: 'e', yaw: -Math.PI / 2 });
  }
  const c = polyCentroid(pts);
  return slots.filter((s) => {
    if (!finite(s.x) || !finite(s.y)) return false;
    if (s.x < room.x0 || s.x > room.x1 || s.y < room.y0 || s.y > room.y1) return false;
    if (door && distToDoorAisle(s.x, s.y, door) < SLOT_DOOR_CLEAR_M) return false;
    if (c && door) {
      const toDoor = Math.hypot(s.x - door.inside.x, s.y - door.inside.y);
      if (toDoor < 1.15) return false;
    }
    if (!pointInPoly(s.x, s.y, pts)) return false;
    return true;
  }).map((s, i) => ({ ...s, id: 'slot-' + i }));
}

export function interiorPoint(pts) {
  if (!Array.isArray(pts) || pts.length < 3) return null;
  const c = polyCentroid(pts);
  if (c && pointInPoly(c.x, c.y, pts)) return c;
  const bb = polyBBox(pts);
  if (!bb) return c;
  const [minx, maxx, miny, maxy] = bb;
  for (let i = 1; i <= 6; i++) {
    for (let j = 1; j <= 6; j++) {
      const x = minx + (maxx - minx) * (i / 7);
      const y = miny + (maxy - miny) * (j / 7);
      if (pointInPoly(x, y, pts)) return { x, y };
    }
  }
  return c;
}

export function pickSeparatedSlots(slots, count, rng) {
  const pool = Array.isArray(slots) ? slots.slice() : [];
  const n = Math.max(0, Math.min(pool.length, Math.round(Number(count) || 0)));
  if (!n) return [];
  const next = typeof rng === 'function' ? rng
    : (rng && typeof rng.next === 'function') ? () => rng.next()
    : () => 0.5;
  for (let i = pool.length - 1; i > 0; i--) {
    const j = Math.min(i, Math.floor(next() * (i + 1)));
    [pool[i], pool[j]] = [pool[j], pool[i]];
  }
  const picked = [];
  for (const slot of pool) {
    if (picked.length >= n) break;
    if (picked.some((p) => Math.hypot(p.x - slot.x, p.y - slot.y) < SLOT_MIN_SEP_M)) continue;
    picked.push(slot);
  }
  return picked;
}
