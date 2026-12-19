// Seat loot inside the player's house and inside lootable buildings so a
// search means walking in, not tapping a cache through a solid wall.
// Place ids stay stable so searched/empty save state survives the move.

import { HOME_1205_HOUSE_SPEC } from './base_house_site.js';
import { houseInteriorRect, doorAisleRect } from './house_interior.js';
import { interiorLootSpot, polyCentroid, pointInPoly, wallCollidersWithClearDoor } from './building_entry.js';

export const HOME_CACHE_ID = 'home-cupboard';
export const INTERIOR_SEARCH_REACH_M = 2.35;

function finite(v) { return typeof v === 'number' && Number.isFinite(v); }

export function homeCachePlace(houseSpec = HOME_1205_HOUSE_SPEC) {
  const room = houseInteriorRect(houseSpec);
  const aisle = doorAisleRect(houseSpec);
  if (!room) return null;
  // Back-west corner, opposite the front door, clear of the aisle.
  let x = room.x0 + 0.7;
  let y = (room.y0 + room.y1) / 2 + 1.15;
  if (aisle && y >= aisle.y0 && y <= aisle.y1) y = room.y0 + 0.7;
  return {
    id: HOME_CACHE_ID,
    kind: 'house',
    x: Math.round(x * 100) / 100,
    y: Math.round(y * 100) / 100,
    access: 'interior',
    risk: 1,
    noiseRadius: 8,
    respawn: 3,
    locked: null,
    label: 'Home cupboard',
    visualKind: 'fridge',
    home: true,
  };
}

function nearestBuilding(place, buildings) {
  if (Number.isFinite(Number(place.buildingIndex)) && buildings[place.buildingIndex]) {
    return { index: Number(place.buildingIndex), pts: buildings[place.buildingIndex] };
  }
  let best = null, bestD = 9;
  for (let i = 0; i < buildings.length; i++) {
    const c = polyCentroid(buildings[i]);
    if (!c) continue;
    const d = Math.hypot(c.x - place.x, c.y - place.y);
    if (d < bestD) { bestD = d; best = { index: i, pts: buildings[i] }; }
  }
  return best;
}

function nearestBuildingWide(place, buildings) {
  const close = nearestBuilding(place, buildings);
  if (close) return close;
  let best = null, bestD = 42;
  for (let i = 0; i < buildings.length; i++) {
    const c = polyCentroid(buildings[i]);
    if (!c) continue;
    const d = Math.hypot(c.x - place.x, c.y - place.y);
    if (d < bestD) { bestD = d; best = { index: i, pts: buildings[i] }; }
  }
  return best;
}

export function relocateLootIndoors(places, buildings, opts = {}) {
  const houseSpec = opts.houseSpec || HOME_1205_HOUSE_SPEC;
  const list = Array.isArray(places) ? places.map((p) => ({ ...p })) : [];
  const footprints = Array.isArray(buildings) ? buildings : [];
  const used = [];

  for (const place of list) {
    if (!place || !finite(place.x) || !finite(place.y)) continue;
    if (place.access === 'roof' || place.home || place.id === HOME_CACHE_ID) continue;
    if (place.kind !== 'house' && place.kind !== 'store' && place.kind !== 'shed') continue;
    const hit = nearestBuildingWide(place, footprints);
    if (!hit) continue;
    const blocked = (x, y) => {
      for (let i = 0; i < footprints.length; i++) {
        if (i === hit.index) continue;
        if (pointInPoly(x, y, footprints[i])) return true;
      }
      return false;
    };
    const pack = wallCollidersWithClearDoor(hit.pts, place, blocked);
    const spot = pack && pack.door && pack.room ? {
      x: Math.min(pack.room.x1, Math.max(pack.room.x0, pack.door.inside.x)),
      y: Math.min(pack.room.y1, Math.max(pack.room.y0, pack.door.inside.y)),
      door: pack.door,
      room: pack.room,
    } : interiorLootSpot(hit.pts, place);
    if (!spot) continue;
    // Keep spots from stacking if two places map to one building.
    let x = spot.x, y = spot.y;
    for (const u of used) {
      if (Math.hypot(u.x - x, u.y - y) < 1.1) {
        x += 0.85;
        y += 0.35;
      }
    }
    if (spot.room) {
      x = Math.min(spot.room.x1, Math.max(spot.room.x0, x));
      y = Math.min(spot.room.y1, Math.max(spot.room.y0, y));
    }
    place.x = Math.round(x * 100) / 100;
    place.y = Math.round(y * 100) / 100;
    place.access = 'interior';
    place.buildingIndex = hit.index;
    place.door = spot.door;
    if (!place.label) {
      place.label = place.kind === 'store' ? 'shop floor'
        : place.kind === 'shed' ? 'shed stash' : 'house cupboard';
    }
    used.push({ x: place.x, y: place.y });
  }

  const home = homeCachePlace(houseSpec);
  if (home && !list.some((p) => p && p.id === HOME_CACHE_ID)) list.push(home);
  return list;
}

export function lootSitsInside(place, buildings) {
  if (!place || place.access !== 'interior') return false;
  if (place.home) return true;
  const i = Number(place.buildingIndex);
  if (!Number.isFinite(i) || !buildings[i]) return false;
  return pointInPoly(place.x, place.y, buildings[i]);
}

export function searchReachFor(place, fallback = 6) {
  if (place && place.access === 'interior') return INTERIOR_SEARCH_REACH_M;
  return fallback;
}
