// Seat loot inside the player's house and inside lootable buildings so a
// search means walking in, not tapping a cache through a solid wall.
// Place ids stay stable so searched/empty save state survives the move.

import { HOME_1205_HOUSE_SPEC } from './base_house_site.js';
import { houseInteriorRect, doorAisleRect } from './house_interior.js';
import {
  interiorLootSpot, polyCentroid, polyArea, pointInPoly, wallCollidersWithClearDoor,
  containingBuildingIndex,
} from './building_entry.js';
import { planBuildingContainers } from './interior_containers.js';
import { interiorPoint } from './interior_slots.js';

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

function footprintNearPlace(place, pts, maxD = 28) {
  if (!place || !pts) return false;
  if (pointInPoly(place.x, place.y, pts)) return true;
  if (place.access === 'interior') return false;
  const c = polyCentroid(pts);
  return !!(c && Math.hypot(c.x - place.x, c.y - place.y) <= maxD);
}

function nearestBuilding(place, buildings) {
  const stored = Number(place.buildingIndex);
  if (Number.isFinite(stored) && buildings[stored] && polyArea(buildings[stored]) >= 8
      && footprintNearPlace(place, buildings[stored])) {
    return { index: stored, pts: buildings[stored] };
  }
  const contained = containingBuildingIndex(place.x, place.y, buildings);
  if (contained >= 0) return { index: contained, pts: buildings[contained] };
  let best = null, bestD = 9;
  for (let i = 0; i < buildings.length; i++) {
    const pts = buildings[i];
    if (polyArea(pts) < 8) continue;
    const c = polyCentroid(pts);
    if (!c) continue;
    const d = Math.hypot(c.x - place.x, c.y - place.y);
    if (d < bestD) { bestD = d; best = { index: i, pts }; }
  }
  return best;
}

function nearestBuildingWide(place, buildings) {
  const close = nearestBuilding(place, buildings);
  if (close) return close;
  let best = null, bestD = 42;
  for (let i = 0; i < buildings.length; i++) {
    const pts = buildings[i];
    if (polyArea(pts) < 8) continue;
    const c = polyCentroid(pts);
    if (!c) continue;
    const d = Math.hypot(c.x - place.x, c.y - place.y);
    if (d < bestD) { bestD = d; best = { index: i, pts: buildings[i] }; }
  }
  return best;
}

export function relocateLootIndoors(places, buildings, opts = {}) {
  const houseSpec = opts.houseSpec || HOME_1205_HOUSE_SPEC;
  const seed = opts.seed || 0;
  const spawn = opts.spawn || null;
  const rawList = Array.isArray(places) ? places.map((p) => ({ ...p })) : [];
  // Extra containers from a previous relocate are rebuilt against the
  // current footprints (collision rects replace OSM indices after boot).
  const list = rawList.filter((p) => !(p && typeof p.id === 'string' && /:c\d+$/.test(p.id)));
  const footprints = Array.isArray(buildings) ? buildings : [];
  const usedBuildings = new Set();
  const extras = [];
  let earlyLockpicks = 0;

  for (const place of list) {
    if (!place || !finite(place.x) || !finite(place.y)) continue;
    if (place.access === 'roof' || place.home || place.id === HOME_CACHE_ID) continue;
    // F15: a fixed ground place (the risk-2 cache on the spawn -> 1205 walk)
    // stays where the planner put it. Never relocate a fixed place indoors.
    if (place.fixed) continue;
    if (place.kind !== 'house' && place.kind !== 'store' && place.kind !== 'shed') continue;
    if (place.container) {
      delete place.container;
      delete place.lootTheme;
      delete place.guaranteeLockpick;
    }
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
    const containers = planBuildingContainers({
      pts: hit.pts,
      kind: place.kind,
      buildingIndex: hit.index,
      seed,
      placeId: place.id,
      approach: place,
      slots: opts.slotsFor ? opts.slotsFor(hit, place, pack) : null,
    });
    if (!containers.length) {
      const spot = pack && pack.door && pack.room ? {
        x: Math.min(pack.room.x1, Math.max(pack.room.x0, pack.door.inside.x)),
        y: Math.min(pack.room.y1, Math.max(pack.room.y0, pack.door.inside.y)),
        door: pack.door,
        room: pack.room,
      } : interiorLootSpot(hit.pts, place);
      if (!spot) continue;
      place.x = Math.round(spot.x * 100) / 100;
      place.y = Math.round(spot.y * 100) / 100;
      if (!pointInPoly(place.x, place.y, hit.pts)) {
        const c = interiorPoint(hit.pts);
        if (c) {
          place.x = Math.round(c.x * 100) / 100;
          place.y = Math.round(c.y * 100) / 100;
        }
      }
      place.access = 'interior';
      place.buildingIndex = hit.index;
      place.door = spot.door;
      place.container = place.kind === 'shed' ? 'toolbox' : 'crate';
      place.lootTheme = place.container;
      place.visualKind = place.container === 'toolbox' ? 'toolbox' : 'crate';
      place.label = place.kind === 'shed' ? 'Search Toolbox' : 'Search Crate';
      continue;
    }
    const first = containers[0];
    place.x = first.x;
    place.y = first.y;
    if (!pointInPoly(place.x, place.y, hit.pts)) {
      const c = interiorPoint(hit.pts);
      if (c) {
        place.x = Math.round(c.x * 100) / 100;
        place.y = Math.round(c.y * 100) / 100;
      }
    }
    place.access = 'interior';
    place.buildingIndex = hit.index;
    place.door = pack && pack.door;
    place.visualKind = first.visualKind;
    place.container = first.container;
    place.lootTheme = first.lootTheme;
    place.label = first.label;
    const early = spawn && finite(spawn.x) && finite(spawn.y)
      && Math.hypot(place.x - spawn.x, place.y - spawn.y) < 220;
    if (early && earlyLockpicks < 2 && (place.kind === 'house' || place.kind === 'shed')) {
      place.guaranteeLockpick = true;
      earlyLockpicks += 1;
    }
    usedBuildings.add(hit.index);
    for (let i = 1; i < containers.length; i++) {
      const c = containers[i];
      let ex = c.x, ey = c.y;
      if (!pointInPoly(ex, ey, hit.pts)) {
        const inside = interiorPoint(hit.pts);
        if (inside) { ex = Math.round(inside.x * 100) / 100; ey = Math.round(inside.y * 100) / 100; }
      }
      extras.push({
        ...place,
        id: c.id,
        x: ex,
        y: ey,
        visualKind: c.visualKind,
        container: c.container,
        lootTheme: c.lootTheme,
        label: c.label,
        guaranteeLockpick: false,
        access: 'interior',
        buildingIndex: hit.index,
      });
    }
  }

  const home = homeCachePlace(houseSpec);
  if (home && !list.some((p) => p && p.id === HOME_CACHE_ID)) list.push(home);
  return list.concat(extras);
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
