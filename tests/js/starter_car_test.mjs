import assert from 'node:assert';
import { readFileSync } from 'node:fs';
import {
  STARTER_CAR_ID, STARTER_CAR_STORAGE_ID, STARTER_CAR_HOME,
  SPAWN_1295, ROUTE_SPAWN_STRIP_ROAD_M, ROUTE_ROUND_TRIP_ROAD_M,
  TANK_CAPACITY, START_FUEL, FUEL_BURN_PER_M, LOW_FUEL, FUEL_CAN_GAIN,
  normalizeStarterCar, serializeStarterCar,
  fuelRangeM, fuelForDistanceM, burnFuel, isLowFuel,
  starterCarUnlocked, distanceToCar,
  CAR_PARTS, LOCKED_FUEL, FUEL_PART_GAIN,
  nearStarterCar, missingCarParts, carriedCarParts, nextCarPart,
  nearestCarPart, takeCarPart, installCarPart, carPartGuideLine,
  canEnterStarterCar, canExitStarterCar,
  enterStarterCar, exitStarterCar, starterCarFootprint,
} from '../../web/starter_car.js';

let checks = 0;
const ok = (cond, msg) => { checks += 1; assert.ok(cond, msg); };
const near = (a, b, eps, msg) => ok(Math.abs(a - b) <= eps, `${msg}: ${a} vs ${b}`);

// --- fuel math: the whole point of the slice -------------------------------
// Road route spawn -> Strip measured with web/road_route.js over town.json.
ok(ROUTE_SPAWN_STRIP_ROAD_M === 3715, 'one-way road distance recorded');
ok(ROUTE_ROUND_TRIP_ROAD_M === 7430, 'round trip road distance');
near(FUEL_BURN_PER_M * 1000, 7, 1e-9, 'burn is 7 fuel per km');
near(fuelRangeM(START_FUEL), 10000, 1, 'fresh tank range is 10 km');
ok(fuelRangeM(START_FUEL) > ROUTE_ROUND_TRIP_ROAD_M, 'fresh tank covers spawn->Strip->spawn');
const afterRoundTrip = burnFuel(START_FUEL, ROUTE_ROUND_TRIP_ROAD_M);
near(afterRoundTrip, 17.99, 0.01, 'round trip leaves about 18 fuel');
ok(afterRoundTrip > 0, 'round trip does not empty the tank');
ok(fuelRangeM(afterRoundTrip) < ROUTE_ROUND_TRIP_ROAD_M,
  'after one round trip a second town run needs fuel first');
ok(fuelRangeM(afterRoundTrip + FUEL_CAN_GAIN) > ROUTE_SPAWN_STRIP_ROAD_M,
  'one fuel can after the round trip gets back to town');
near(fuelForDistanceM(ROUTE_SPAWN_STRIP_ROAD_M), 26.005, 0.001, 'one way burns about 26');
ok(fuelRangeM(LOW_FUEL) > ROUTE_SPAWN_STRIP_ROAD_M,
  'low-fuel warning still leaves enough to drive home from the Strip');
ok(isLowFuel(LOW_FUEL) && !isLowFuel(LOW_FUEL + 1) && !isLowFuel(0), 'low-fuel band');
ok(burnFuel(5, 100000) === 0, 'burn never goes below empty');
ok(burnFuel(START_FUEL, 0) === START_FUEL, 'standing still burns nothing');
near(fuelRangeM(TANK_CAPACITY), 14285.7, 0.1, 'full tank range');

// --- placement: on the 1295 drive, clear of spawn and the guide route -----
const home = normalizeStarterCar(null);
near(home.x, STARTER_CAR_HOME.x, 1e-9, 'default x is the driveway spot');
near(home.y, STARTER_CAR_HOME.y, 1e-9, 'default y is the driveway spot');
ok(home.fuel === LOCKED_FUEL, 'fresh sedan is locked with a splash in the tank');
ok(home.unlocked === false, 'fresh sedan starts locked');
const spawnDist = Math.hypot(home.x - SPAWN_1295.x, home.y - SPAWN_1295.y);
ok(spawnDist > 6 && spawnDist < 12, `car is beside spawn, not on it (${spawnDist.toFixed(1)} m)`);
// Guide route spawn -> 1205 (154,-683): car must sit clear of that line.
{
  const ax = SPAWN_1295.x, ay = SPAWN_1295.y, bx = 154, by = -683;
  const t = Math.max(0, Math.min(1,
    ((home.x - ax) * (bx - ax) + (home.y - ay) * (by - ay))
    / ((bx - ax) ** 2 + (by - ay) ** 2)));
  const d = Math.hypot(home.x - (ax + (bx - ax) * t), home.y - (ay + (by - ay) * t));
  ok(d > 4, `car clears the guided route line by ${d.toFixed(1)} m`);
}
// Nose toward the road anchor (31.33,-629.86): first drive is forward out.
{
  const fx = Math.sin(home.h), fy = Math.cos(home.h);
  const toRoad = Math.hypot(31.33 - home.x, -629.86 - home.y);
  const dot = (fx * (31.33 - home.x) + fy * (-629.86 - home.y)) / toRoad;
  ok(dot > 0.99, 'car faces the road');
}

// --- normalization / persistence -------------------------------------------
ok(normalizeStarterCar(undefined).id === STARTER_CAR_ID, 'stable id');
ok(normalizeStarterCar({}).storageId === STARTER_CAR_STORAGE_ID, 'trunk storage hook id');
ok(normalizeStarterCar({ fuel: 999 }).fuel === TANK_CAPACITY, 'fuel clamped to tank');
ok(normalizeStarterCar({ fuel: -3 }).fuel === 0, 'fuel clamped at empty');
ok(normalizeStarterCar({ x: 'nope', y: NaN }).x === STARTER_CAR_HOME.x, 'bad pose falls back home');
ok(Math.abs(normalizeStarterCar({ h: Math.PI * 3 }).h) <= Math.PI, 'heading wrapped');
{
  const saved = serializeStarterCar({ x: 100.123, y: -700.456, h: 1.23456, fuel: 41.234, odometerM: 8123.6, parts: { tire: 'installed', battery: 'installed', fuel: 'installed' } });
  const back = normalizeStarterCar(JSON.parse(JSON.stringify(saved)));
  near(back.x, 100.12, 0.001, 'saved x round-trips');
  near(back.y, -700.46, 0.001, 'saved y round-trips');
  near(back.fuel, 41.23, 0.001, 'saved fuel round-trips');
  ok(back.odometerM === 8124, 'odometer round-trips');
}

// --- the parts gate: locked fresh, legacy drivers never re-locked -----------
{
  const fresh = normalizeStarterCar(null);
  ok(starterCarUnlocked(fresh) === false, 'fresh sedan is locked');
  ok(fresh.fuel === LOCKED_FUEL, 'locked tank is the splash');
  ok(missingCarParts(fresh).length === 3, 'all three parts missing fresh');
  ok(nextCarPart(fresh).id === 'tire', 'guide order starts at the barn tire');
  ok(carPartGuideLine(fresh).includes('barn beside'), 'guide line names the first hunt');
  // Untouched pre-gate save: home pose, 70 fuel, no odometer -> locked,
  // tank reads the splash until the fuel part pours it back to 70.
  const untouched = normalizeStarterCar({
    x: STARTER_CAR_HOME.x, y: STARTER_CAR_HOME.y, h: STARTER_CAR_HOME.h,
    fuel: START_FUEL, odometerM: 0,
  });
  ok(!untouched.unlocked && untouched.fuel === LOCKED_FUEL,
    'untouched old save joins the hunt, no progress lost');
  // Already-driven saves stay unlocked however the evidence shows it.
  for (const [label, raw] of [
    ['odometer moved', { fuel: START_FUEL, odometerM: 1200 }],
    ['fuel burned', { fuel: 41, odometerM: 0 }],
    ['fuel topped up', { fuel: 95, odometerM: 0 }],
    ['parked away from home', { x: 900, y: -1500, fuel: START_FUEL, odometerM: 0 }],
  ]) {
    const legacy = normalizeStarterCar(raw);
    ok(legacy.unlocked && legacy.legacyUnlocked, `legacy save (${label}) stays unlocked`);
    ok(missingCarParts(legacy).length === 0, `legacy save (${label}) has all parts`);
  }
  ok(normalizeStarterCar({ fuel: 41, odometerM: 900 }).fuel === 41,
    'legacy fuel is untouched by migration');
  // A parts-era save is never re-migrated, even parked home at 70.
  const partsEra = normalizeStarterCar({
    fuel: START_FUEL, odometerM: 0,
    parts: { tire: 'carried', battery: 'missing', fuel: 'missing' },
  });
  ok(!partsEra.unlocked && partsEra.parts.tire === 'carried',
    'parts-era save keeps its hunt state');
  ok(partsEra.fuel === LOCKED_FUEL, 'fuel part not installed: tank stays the splash');
  // Garbage part states sanitize to missing, never to installed.
  const junk = normalizeStarterCar({ parts: { tire: 'yes', battery: 1, fuel: null } });
  ok(!junk.unlocked && missingCarParts(junk).length === 3, 'junk part states stay missing');
}

// --- take / install ceremony ---------------------------------------------------
{
  let car = normalizeStarterCar(null);
  const beside = { x: car.x + 2.2, y: car.y, h: 0, v: 0 };
  ok(nearStarterCar(car, beside), 'beside the locked sedan (Check/Install reach)');
  ok(!canEnterStarterCar(car, beside), 'locked sedan cannot be entered');
  const refused = enterStarterCar(car, beside);
  ok(!refused.ok && refused.reason === 'locked' && refused.missing.length === 3,
    'enter refuses locked with the missing list');
  ok(!installCarPart(car).ok, 'nothing carried, nothing to install');
  ok(!takeCarPart(car, 'flux-capacitor').ok, 'unknown part refused');

  // Pickup reach at each building, and only while missing.
  for (const part of CAR_PARTS) {
    const hit = nearestCarPart(car, part.x + 1, part.y);
    ok(hit && hit.id === part.id, `nearest part at ${part.place} is the ${part.name}`);
    ok(!nearestCarPart(car, part.x + 30, part.y), `no ${part.name} prompt from 30 m`);
  }
  // Out-of-order finds are fine; each take persists as carried.
  let r = takeCarPart(car, 'fuel'); car = r.car;
  ok(r.ok && car.parts.fuel === 'carried', 'fuel can carried');
  ok(!takeCarPart(car, 'fuel').ok, 'cannot take the same part twice');
  ok(!nearestCarPart(car, CAR_PARTS[2].x, CAR_PARTS[2].y),
    'carried part leaves no prompt in its building');
  ok(carPartGuideLine(car).includes('back to the sedan'), 'guide sends carried parts home');
  r = takeCarPart(car, 'tire'); car = r.car;
  r = takeCarPart(car, 'battery'); car = r.car;
  ok(carriedCarParts(car).length === 3, 'all three carried');
  ok(nextCarPart(car) === null, 'nothing left in the buildings');
  // Carried state round-trips through the save shape (death/reload safe).
  const back = normalizeStarterCar(JSON.parse(JSON.stringify(serializeStarterCar(car))));
  ok(carriedCarParts(back).length === 3 && !back.unlocked, 'carried parts survive a save round-trip');

  // One press per part, guide order; fuel pours the tank to exactly 70.
  r = installCarPart(car); car = r.car;
  ok(r.ok && r.part.id === 'tire' && !r.unlockedNow, 'first install is the tire');
  r = installCarPart(car); car = r.car;
  ok(r.ok && r.part.id === 'battery' && car.fuel === LOCKED_FUEL, 'battery in, tank still splash');
  ok(!canEnterStarterCar(car, beside), 'two of three is still locked');
  r = installCarPart(car); car = r.car;
  ok(r.ok && r.part.id === 'fuel' && r.unlockedNow && car.unlocked, 'third part turns the key');
  ok(car.fuel === START_FUEL, `fuel part pours ${LOCKED_FUEL}+${FUEL_PART_GAIN} to the fresh tank`);
  ok(canEnterStarterCar(car, beside), 'unlocked sedan can be entered');
  ok(carPartGuideLine(car).includes('running'), 'guide line celebrates');
  // Fuel-first install order keeps the poured tank through later installs.
  let c2 = normalizeStarterCar(null);
  c2 = takeCarPart(c2, 'fuel').car;
  c2 = installCarPart(c2, 'fuel').car;
  ok(c2.fuel === START_FUEL && !c2.unlocked, 'fuel installed first: tank full, still locked');
  c2 = takeCarPart(c2, 'tire').car;
  c2 = installCarPart(c2).car;
  ok(c2.fuel === START_FUEL, 'later installs never drain the poured tank');
}

// --- part placement: real buildings, spread out, existing models only ---------
{
  const corridor = JSON.parse(readFileSync(
    new URL('../../data/game/layout_corridor.json', import.meta.url), 'utf8'));
  const byId = new Map(corridor.placements.map((q) => [q.id, q]));
  const manifest = JSON.parse(readFileSync(
    new URL('../../models/manifest.json', import.meta.url), 'utf8'));
  const modelIds = new Set(manifest.models.map((m) => m.id));
  for (const part of CAR_PARTS) {
    const b = byId.get(part.buildingId);
    ok(b, `${part.name}: building ${part.buildingId} exists in layout data`);
    ok(b.modelId === part.buildingKind,
      `${part.name}: building is a ${part.buildingKind} (logical home)`);
    // Inside the modeled footprint (rotated rect), near its edge so the
    // 4 m prompt reaches from outside the solid collider.
    const rad = b.yaw * Math.PI / 180;
    const dx = part.x - b.anchor[0], dy = part.y - b.anchor[1];
    const lx = dx * Math.cos(rad) + dy * Math.sin(rad);
    const lz = dx * Math.sin(rad) - dy * Math.cos(rad);
    const inX = Math.abs(lx) <= b.footprint[0] / 2 + 0.6;
    const inZ = Math.abs(lz) <= b.footprint[1] / 2 + 0.6;
    ok(inX && inZ, `${part.name} sits inside/at the ${part.buildingKind} footprint edge`);
    const dSpawn = Math.hypot(part.x - SPAWN_1295.x, part.y - SPAWN_1295.y);
    ok(dSpawn > 60 && dSpawn < 220, `${part.name} is a skate away, not at spawn (${Math.round(dSpawn)} m)`);
    ok(modelIds.has(part.modelId), `${part.name} visual ${part.modelId} is an existing model`);
  }
  for (let i = 0; i < CAR_PARTS.length; i++) {
    for (let j = i + 1; j < CAR_PARTS.length; j++) {
      const d = Math.hypot(CAR_PARTS[i].x - CAR_PARTS[j].x, CAR_PARTS[i].y - CAR_PARTS[j].y);
      ok(d > 60, `${CAR_PARTS[i].name} and ${CAR_PARTS[j].name} are spread out (${Math.round(d)} m)`);
    }
  }
}

// --- enter / exit transitions ------------------------------------------------
{
  const car = normalizeStarterCar({
    parts: { tire: 'installed', battery: 'installed', fuel: 'installed' },
    fuel: START_FUEL,
  });
  const beside = { x: car.x + 2.2, y: car.y, h: 0, v: 0 };
  ok(distanceToCar(car, car.x, car.y) === 0, 'centre is inside the body');
  ok(canEnterStarterCar(car, beside), 'beside the car can enter');
  ok(!canEnterStarterCar(car, { x: car.x + 30, y: car.y }), 'far away cannot enter');
  ok(!canEnterStarterCar(car, beside, { driving: true }), 'already driving cannot re-enter');
  const entered = enterStarterCar(car, beside);
  ok(entered.ok, 'enter succeeds beside the car');
  ok(entered.player.vehType === 'car' && entered.player.v === 0, 'enter puts player in the sedan at rest');
  near(entered.player.x, car.x, 1e-9, 'enter takes the car x');
  near(entered.player.h, car.h, 1e-9, 'enter takes the car heading');
  ok(entered.player.fuel === car.fuel, 'enter takes the car tank');
  ok(!enterStarterCar(car, { x: car.x + 30, y: car.y }).ok, 'enter refused from far away');

  ok(canExitStarterCar({ driving: true, speed: 0 }), 'stopped driver can exit');
  ok(canExitStarterCar({ driving: true, speed: -0.5 }), 'slow reverse can exit');
  ok(!canExitStarterCar({ driving: true, speed: 12 }), 'moving driver cannot exit');
  ok(!canExitStarterCar({ driving: false, speed: 0 }), 'not driving cannot exit');

  const parkedAt = { ...car, x: 500, y: -1200, h: 0.7, fuel: 33 };
  const exited = exitStarterCar(parkedAt, { x: 500, y: -1200, h: 0.7, v: 0 });
  ok(exited.ok && exited.player.vehType === 'walk' && exited.player.v === 0,
    'exit puts player on foot at rest');
  near(exited.car.x, 500, 1e-9, 'car stays where it parked (x)');
  near(exited.car.y, -1200, 1e-9, 'car stays where it parked (y)');
  near(exited.car.h, 0.7, 1e-9, 'car keeps its heading');
  ok(exited.car.fuel === 33, 'car keeps its fuel');
  ok(distanceToCar(exited.car, exited.player.x, exited.player.y) > 0.4,
    'player steps out clear of the body');
  ok(exited.candidates.length === 3, 'exit offers side/rear candidates');
  ok(canEnterStarterCar(exited.car, exited.player), 'can get straight back in');
}

// --- collider footprint -------------------------------------------------------
{
  const pts = starterCarFootprint(normalizeStarterCar(null));
  ok(pts.length === 4, 'footprint is a quad');
  const side = Math.hypot(pts[0][0] - pts[1][0], pts[0][1] - pts[1][1]);
  near(side, 1.85, 0.001, 'footprint width is the sedan width');
  const len = Math.hypot(pts[1][0] - pts[2][0], pts[1][1] - pts[2][1]);
  near(len, 4.9, 0.001, 'footprint length is the sedan length');
}

console.log(`starter_car PASS (${checks} checks)`);
