// Starter sedan: the one physical car on the 1295 drive. Skateboard-first
// (Tension, 2026-12-18): the sedan is visible at spawn but locked until
// three parts — spare tire, battery, fuel — are found inside nearby
// buildings and installed at the car. That hunt fills the Day-1 daylight
// after claiming 1205 and makes building interiors matter; the town run
// is the reward, not the opening. Pure logic only — game.js owns the
// mesh, the Use prompt and the save write. Lane B (storage) owns
// backpack/crate/trunk contents; this module only leaves the stable ids
// below for the trunk hook.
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
//   unlocked tank 70 (5 left in the tank + 65 from the fuel part)
//     -> 10,000 m range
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
// Locked sedan: a splash left in the tank. The fuel part is a full can
// poured in at install, landing exactly on the old fresh tank (70), so
// the town round-trip math above is unchanged once the car runs.
export const LOCKED_FUEL = 5;
export const FUEL_PART_GAIN = START_FUEL - LOCKED_FUEL; // 65

// The three parts, in guide order: a loop out of 1205 with no backtrack
// (barn by the house -> garage north-east of 1295 -> shed up Turner
// Lindsey -> back south to the sedan). Each sits just inside the named
// building's footprint edge — inside the modeled building, at its
// threshold — because only the base house is enterable today and the
// other buildings are solid footprints (docs/DOORS_CONTRACT.md); the
// 4 m pickup reach (the blueprint pattern) bridges the wall, so the
// prompt is always reachable from outside. Placement ids/anchors are
// data/game/layout_corridor.json records, guard-tested in
// tests/js/starter_car_test.mjs. Visuals reuse boot-loaded loot models
// only (MODEL_IDS.loot): no new preload, no new assets.
export const CAR_PART_RADIUS_M = 4;
export const CAR_PARTS = Object.freeze([
  Object.freeze({
    id: 'tire', name: 'spare tire', label: 'Take spare tire',
    buildingId: 'osm/way/648214474', buildingKind: 'metal-barn',
    place: 'the barn beside 1205', x: 136.8, y: -687.3,
    radius: CAR_PART_RADIUS_M, modelId: 'loot-crate',
    hint: 'Spare tire in the barn beside the white house at 1205.',
  }),
  Object.freeze({
    id: 'battery', name: 'battery', label: 'Take battery',
    buildingId: 'osm/way/649225128', buildingKind: 'garage-shed',
    place: 'the garage north-east of 1295', x: 83.7, y: -584.4,
    radius: CAR_PART_RADIUS_M, modelId: 'loot-toolbox',
    hint: 'Battery inside the garage north-east of 1295, across Turner Lindsey.',
  }),
  Object.freeze({
    id: 'fuel', name: 'fuel can', label: 'Take fuel can',
    buildingId: 'osm/way/649225193', buildingKind: 'garage-shed',
    place: 'the shed up Turner Lindsey', x: 42.7, y: -515.1,
    radius: CAR_PART_RADIUS_M, modelId: 'loot-fuelcan',
    hint: 'Fuel can inside the small shed up Turner Lindsey, north of 1295.',
  }),
]);
export const CAR_PART_IDS = Object.freeze(CAR_PARTS.map((p) => p.id));
export function carPartById(id) {
  return CAR_PARTS.find((p) => p.id === id) || null;
}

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

// Part states: 'missing' (still in its building), 'carried' (in hand,
// persisted with the car so death/reload never loses the hunt), and
// 'installed'. Anything else sanitizes to 'missing'.
function sanitizeParts(raw) {
  const src = raw && typeof raw === 'object' ? raw : {};
  const out = {};
  for (const id of CAR_PART_IDS) {
    out[id] = src[id] === 'carried' || src[id] === 'installed' ? src[id] : 'missing';
  }
  return out;
}

// Normalize whatever the profile flags held (or nothing) into a car that
// is always safe to spawn: finite pose, fuel inside the tank, stable id.
//
// Save migration (the fairness rule): a pre-gate save has no `parts`.
// If it shows the car was already driven — odometer moved, tank no
// longer exactly the old fresh 70, or parked away from the 1295 drive —
// it stays unlocked with every part installed and its fuel untouched:
// nobody who already drove gets re-locked. A save that never touched
// the car (home pose, 70 fuel, 0 odometer) and every fresh profile
// start locked; their tank reads LOCKED_FUEL until the fuel part is
// installed, which pours it back to exactly 70. No progress is lost
// either way, because an untouched car had none to lose.
export function normalizeStarterCar(raw) {
  const src = raw && typeof raw === 'object' ? raw : {};
  const x = clamp(finite(src.x, STARTER_CAR_HOME.x), -5200, 7800);
  const y = clamp(finite(src.y, STARTER_CAR_HOME.y), -8000, 10200);
  let fuel = clamp(finite(src.fuel, START_FUEL), 0, TANK_CAPACITY);
  const odometerM = Math.max(0, finite(src.odometerM, 0));
  const hasParts = !!(src.parts && typeof src.parts === 'object');
  let parts = sanitizeParts(src.parts);
  let legacyUnlocked = src.legacyUnlocked === true;
  if (!hasParts) {
    const movedM = Math.hypot(x - STARTER_CAR_HOME.x, y - STARTER_CAR_HOME.y);
    const driven = odometerM > 0 || Math.abs(fuel - START_FUEL) > 0.01 || movedM > 3;
    if (driven) {
      parts = { tire: 'installed', battery: 'installed', fuel: 'installed' };
      legacyUnlocked = true;
    }
  }
  const unlocked = CAR_PART_IDS.every((id) => parts[id] === 'installed');
  if (!unlocked) legacyUnlocked = false;
  // Until the fuel can is poured in, the tank is the locked splash —
  // this also stops a haul refuel from quietly filling a dead car.
  if (parts.fuel !== 'installed') fuel = Math.min(fuel, LOCKED_FUEL);
  return {
    id: STARTER_CAR_ID,
    storageId: STARTER_CAR_STORAGE_ID,
    modelId: STARTER_CAR_MODEL_ID,
    x, y,
    h: wrapAngle(src.h),
    fuel,
    odometerM,
    parts,
    unlocked,
    legacyUnlocked,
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
    parts: { ...c.parts },
    unlocked: c.unlocked,
    legacyUnlocked: c.legacyUnlocked,
  };
}

// --- the parts gate ------------------------------------------------------
// The sedan runs only with all three parts installed. Menu vehicles keep
// their day gates in game.js; this helper exists so the bypass for this
// one physical car is explicit and testable, not a hole in the gate table.
export function starterCarUnlocked(car) {
  return normalizeStarterCar(car).unlocked;
}

export function missingCarParts(car) {
  const c = normalizeStarterCar(car);
  return CAR_PARTS.filter((p) => c.parts[p.id] !== 'installed');
}

export function carriedCarParts(car) {
  const c = normalizeStarterCar(car);
  return CAR_PARTS.filter((p) => c.parts[p.id] === 'carried');
}

// First part still in its building, in guide order; null when every part
// is carried or installed.
export function nextCarPart(car) {
  const c = normalizeStarterCar(car);
  return CAR_PARTS.find((p) => c.parts[p.id] === 'missing') || null;
}

export function installedCarPartCount(car) {
  const c = normalizeStarterCar(car);
  return CAR_PART_IDS.filter((id) => c.parts[id] === 'installed').length;
}

// One plain objective line for the HUD/guide, whatever state the hunt is in.
export function carPartGuideLine(car) {
  const c = normalizeStarterCar(car);
  if (c.unlocked) return 'Sedan running — the town is yours.';
  const carried = carriedCarParts(c);
  const n = installedCarPartCount(c);
  if (carried.length) {
    return 'Carry the ' + carried.map((p) => p.name).join(' + ')
      + ' back to the sedan at 1295 (' + n + '/3 installed).';
  }
  const next = nextCarPart(c);
  return 'Sedan needs parts (' + n + '/3): ' + next.hint;
}

// Nearest part still in its building within pickup reach, or null.
export function nearestCarPart(car, x, y) {
  const c = normalizeStarterCar(car);
  let best = null;
  for (const part of CAR_PARTS) {
    if (c.parts[part.id] !== 'missing') continue;
    const d = Math.hypot(part.x - finite(x, part.x), part.y - finite(y, part.y));
    if (d <= part.radius && (!best || d < best.distance)) {
      best = { ...part, distance: d };
    }
  }
  return best;
}

// Take a part out of its building. Pure: game.js persists + toasts.
export function takeCarPart(car, id) {
  const c = normalizeStarterCar(car);
  const part = carPartById(id);
  if (!part) return { ok: false, reason: 'unknown-part', car: c };
  if (c.parts[id] === 'carried') return { ok: false, reason: 'already-carried', car: c, part };
  if (c.parts[id] === 'installed') return { ok: false, reason: 'already-installed', car: c, part };
  const next = normalizeStarterCar({ ...c, parts: { ...c.parts, [id]: 'carried' } });
  const left = missingCarParts(next).filter((p) => next.parts[p.id] === 'missing');
  return {
    ok: true, car: next, part,
    message: 'Got the ' + part.name + '. '
      + (left.length
        ? 'Still out there: ' + left.map((p) => p.name).join(', ') + '.'
        : 'That is all three — back to the sedan at 1295.'),
  };
}

// Install one carried part at the sedan (guide order when id is omitted).
// One press per part: the ceremony is three small beats, and the third
// one turns the key. Installing fuel pours the can into the tank.
export function installCarPart(car, id) {
  const c = normalizeStarterCar(car);
  const part = id ? carPartById(id) : carriedCarParts(c)[0] || null;
  if (!part) return { ok: false, reason: 'nothing-carried', car: c };
  if (c.parts[part.id] !== 'carried') {
    return { ok: false, reason: 'not-carried', car: c, part };
  }
  const fuel = part.id === 'fuel'
    ? clamp(c.fuel + FUEL_PART_GAIN, 0, TANK_CAPACITY)
    : c.fuel;
  const next = normalizeStarterCar({
    ...c, fuel, parts: { ...c.parts, [part.id]: 'installed' },
  });
  const n = installedCarPartCount(next);
  return {
    ok: true, car: next, part,
    unlockedNow: next.unlocked && !c.unlocked,
    message: next.unlocked
      ? part.name[0].toUpperCase() + part.name.slice(1)
        + ' in. The sedan turns over — she runs. Drive when ready.'
      : part.name[0].toUpperCase() + part.name.slice(1)
        + ' installed (' + n + '/3). Still needs: '
        + missingCarParts(next).map((p) => p.name).join(', ') + '.',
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

// Beside the body, locked or not: the Check/Install prompt uses this.
export function nearStarterCar(car, player) {
  if (!player) return false;
  return distanceToCar(car, player.x, player.y) <= ENTER_REACH_M;
}

export function canEnterStarterCar(car, player, { driving = false } = {}) {
  if (driving || !player) return false;
  return starterCarUnlocked(car) && nearStarterCar(car, player);
}

export function canExitStarterCar({ driving = false, speed = 0 } = {}) {
  return !!driving && Math.abs(finite(speed, 0)) <= EXIT_MAX_SPEED;
}

// Enter transition: the player takes the car's pose and tank. Pure —
// game.js applies it to the rig and hides the parked mesh.
export function enterStarterCar(car, player) {
  const c = normalizeStarterCar(car);
  if (!nearStarterCar(c, player)) return { ok: false, reason: 'too-far', car: c };
  if (!c.unlocked) {
    return { ok: false, reason: 'locked', car: c, missing: missingCarParts(c) };
  }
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
