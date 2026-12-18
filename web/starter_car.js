// Starter sedan: the one physical, drivable car Tension asked for
// (2026-12-18) so the town is reachable on Day 1. Pure logic only —
// game.js owns the mesh, the Use prompt and the save write. Lane B
// (storage) owns backpack/crate/trunk contents; this module only leaves
// the stable ids below for the trunk hook.
//
// Placement evidence: data/game/placement.json driveway apron at 1295
// runs anchor (31.33,-629.86) -> end (23.22,-660.09), gravel, 3.4 m wide.
// The car parks 8 m down that drive from the road anchor, nose toward
// the road, south of the 1295 spawn (26,-630) and clear of the guided
// 1295 -> 1205 route (which heads east). First loot cache rings start
// 14 m from spawn, so the car does not cover it.
//
// Fuel math (road distance measured with web/road_route.js over
// town.json, spawn 1295 -> Strip 2180,-2650): 3,715 m one way by road,
// 7,430 m round trip. Tank is the existing 0..100 HUD scale.
//   burn 0.007 fuel/m = 7.0 fuel/km
//   fresh tank 70 -> 10,000 m range
//   round trip burns 52.0, leaving 18.0 (2,570 m) — margin, then fuel
//   matters: a second town run needs a can (+25 = 3,570 m) first.
//   low-fuel warning at 30 -> 4,286 m left, still more than the full
//   3,715 m one-way road home from the Strip.

export const STARTER_CAR_ID = 'starter-sedan-1295';
export const STARTER_CAR_STORAGE_ID = 'vehicle:starter-sedan-1295:trunk';
export const STARTER_CAR_MODEL_ID = 'sedan';

export const SPAWN_1295 = Object.freeze({ x: 26, y: -630 });
export const STRIP = Object.freeze({ x: 2180, y: -2650 });
export const ROUTE_SPAWN_STRIP_ROAD_M = 3715;
export const ROUTE_ROUND_TRIP_ROAD_M = ROUTE_SPAWN_STRIP_ROAD_M * 2;

export const TANK_CAPACITY = 100;
export const START_FUEL = 70;
export const FUEL_BURN_PER_M = 0.007;
export const LOW_FUEL = 30;
export const FUEL_CAN_GAIN = 25;

export const CAR_LEN_M = 4.9;
export const CAR_WID_M = 1.85;
// How close (metres from the body rectangle) the Use prompt offers Drive.
export const ENTER_REACH_M = 1.6;
// Exit is offered at or below this speed; faster, Use stays refuel/swing.
export const EXIT_MAX_SPEED = 0.8;

// Driveway anchor/end from placement.json (see header). Parked centre is
// 8 m from the road anchor toward the house end; heading faces back out
// to the road so the first drive is forward, not a reverse puzzle.
const DRIVE_ANCHOR = Object.freeze({ x: 31.33, y: -629.86 });
const DRIVE_END = Object.freeze({ x: 23.22, y: -660.09 });
const driveDx = DRIVE_END.x - DRIVE_ANCHOR.x;
const driveDy = DRIVE_END.y - DRIVE_ANCHOR.y;
const driveLen = Math.hypot(driveDx, driveDy);
export const STARTER_CAR_HOME = Object.freeze({
  x: DRIVE_ANCHOR.x + (driveDx / driveLen) * 8,
  y: DRIVE_ANCHOR.y + (driveDy / driveLen) * 8,
  // Player heading convention: forward = (sin h, cos h).
  h: Math.atan2(-driveDx, -driveDy),
});

function clamp(v, a, b) { return Math.min(b, Math.max(a, v)); }
function finite(v, fallback) {
  const n = Number(v);
  return Number.isFinite(n) ? n : fallback;
}
function wrapAngle(h) {
  let a = finite(h, STARTER_CAR_HOME.h) % (Math.PI * 2);
  if (a > Math.PI) a -= Math.PI * 2;
  if (a < -Math.PI) a += Math.PI * 2;
  return a;
}

// Normalize whatever the profile flags held (or nothing) into a car that
// is always safe to spawn: finite pose, fuel inside the tank, stable id.
export function normalizeStarterCar(raw) {
  const src = raw && typeof raw === 'object' ? raw : {};
  return {
    id: STARTER_CAR_ID,
    storageId: STARTER_CAR_STORAGE_ID,
    modelId: STARTER_CAR_MODEL_ID,
    x: clamp(finite(src.x, STARTER_CAR_HOME.x), -4000, 6000),
    y: clamp(finite(src.y, STARTER_CAR_HOME.y), -6000, 4000),
    h: wrapAngle(src.h),
    fuel: clamp(finite(src.fuel, START_FUEL), 0, TANK_CAPACITY),
    odometerM: Math.max(0, finite(src.odometerM, 0)),
  };
}

export function serializeStarterCar(car) {
  const c = normalizeStarterCar(car);
  return {
    id: c.id, storageId: c.storageId, modelId: c.modelId,
    x: Math.round(c.x * 100) / 100,
    y: Math.round(c.y * 100) / 100,
    h: Math.round(c.h * 10000) / 10000,
    fuel: Math.round(c.fuel * 100) / 100,
    odometerM: Math.round(c.odometerM),
  };
}

export function fuelRangeM(fuel) {
  return clamp(finite(fuel, 0), 0, TANK_CAPACITY) / FUEL_BURN_PER_M;
}

export function fuelForDistanceM(distanceM) {
  return Math.max(0, finite(distanceM, 0)) * FUEL_BURN_PER_M;
}

// Distance-based burn. Returns the new tank level; never below empty.
export function burnFuel(fuel, distanceM) {
  return clamp(finite(fuel, 0) - fuelForDistanceM(distanceM), 0, TANK_CAPACITY);
}

export function isLowFuel(fuel) {
  const f = finite(fuel, 0);
  return f > 0 && f <= LOW_FUEL;
}

// This specific car is drivable from Day 1 (Tension's direction). Menu
// vehicles keep their day gates in game.js; this helper exists so the
// bypass is explicit and testable, not a hole in the gate table.
export function starterCarUnlocked(day) {
  return finite(day, 1) >= 1;
}

// Distance from a point to the car's body rectangle (0 when inside).
export function distanceToCar(car, x, y) {
  const c = normalizeStarterCar(car);
  const fx = Math.sin(c.h), fy = Math.cos(c.h); // forward
  const rx = fy, ry = -fx; // right
  const dx = finite(x, c.x) - c.x, dy = finite(y, c.y) - c.y;
  const along = Math.abs(dx * fx + dy * fy) - CAR_LEN_M / 2;
  const across = Math.abs(dx * rx + dy * ry) - CAR_WID_M / 2;
  if (along <= 0 && across <= 0) return 0;
  return Math.hypot(Math.max(0, along), Math.max(0, across));
}

export function canEnterStarterCar(car, player, { driving = false } = {}) {
  if (driving || !player) return false;
  return distanceToCar(car, player.x, player.y) <= ENTER_REACH_M;
}

export function canExitStarterCar({ driving = false, speed = 0 } = {}) {
  return !!driving && Math.abs(finite(speed, 0)) <= EXIT_MAX_SPEED;
}

// Enter transition: the player takes the car's pose and tank. Pure —
// game.js applies it to the rig and hides the parked mesh.
export function enterStarterCar(car, player) {
  const c = normalizeStarterCar(car);
  if (!canEnterStarterCar(c, player)) return { ok: false, reason: 'too-far', car: c };
  return {
    ok: true,
    car: c,
    player: { x: c.x, y: c.y, h: c.h, v: 0, vehType: 'car', fuel: c.fuel },
  };
}

// Exit transition: the car stays exactly where it stopped; the player
// steps out beside it. Both side candidates are returned (driver side
// first) so game.js can pick the one that is not inside a wall.
export function exitStarterCar(car, player) {
  const c = normalizeStarterCar({
    ...car,
    x: player ? player.x : car && car.x,
    y: player ? player.y : car && car.y,
    h: player ? player.h : car && car.h,
  });
  const fx = Math.sin(c.h), fy = Math.cos(c.h);
  const rx = fy, ry = -fx; // right of travel
  const side = CAR_WID_M / 2 + 0.75;
  const candidates = [
    { x: c.x - rx * side, y: c.y - ry * side, side: 'driver' },
    { x: c.x + rx * side, y: c.y + ry * side, side: 'passenger' },
    { x: c.x - fx * (CAR_LEN_M / 2 + 0.9), y: c.y - fy * (CAR_LEN_M / 2 + 0.9), side: 'rear' },
  ];
  return {
    ok: true,
    car: c,
    player: { ...candidates[0], h: c.h, v: 0, vehType: 'walk' },
    candidates,
  };
}

// Body-rectangle corners for the parked collider (extraColliders shape).
export function starterCarFootprint(car) {
  const c = normalizeStarterCar(car);
  const fx = Math.sin(c.h), fy = Math.cos(c.h);
  const rx = fy, ry = -fx;
  const hl = CAR_LEN_M / 2, hw = CAR_WID_M / 2;
  return [
    [c.x + fx * hl + rx * hw, c.y + fy * hl + ry * hw],
    [c.x + fx * hl - rx * hw, c.y + fy * hl - ry * hw],
    [c.x - fx * hl - rx * hw, c.y - fy * hl - ry * hw],
    [c.x - fx * hl + rx * hw, c.y - fy * hl + ry * hw],
  ];
}
