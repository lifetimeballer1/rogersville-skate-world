import assert from 'node:assert';
import {
  STARTER_CAR_ID, STARTER_CAR_STORAGE_ID, STARTER_CAR_HOME,
  SPAWN_1295, ROUTE_SPAWN_STRIP_ROAD_M, ROUTE_ROUND_TRIP_ROAD_M,
  TANK_CAPACITY, START_FUEL, FUEL_BURN_PER_M, LOW_FUEL, FUEL_CAN_GAIN,
  normalizeStarterCar, serializeStarterCar,
  fuelRangeM, fuelForDistanceM, burnFuel, isLowFuel,
  starterCarUnlocked, distanceToCar,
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
ok(home.fuel === START_FUEL, 'default fuel is the fresh tank');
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
  const saved = serializeStarterCar({ x: 100.123, y: -700.456, h: 1.23456, fuel: 41.234, odometerM: 8123.6 });
  const back = normalizeStarterCar(JSON.parse(JSON.stringify(saved)));
  near(back.x, 100.12, 0.001, 'saved x round-trips');
  near(back.y, -700.46, 0.001, 'saved y round-trips');
  near(back.fuel, 41.23, 0.001, 'saved fuel round-trips');
  ok(back.odometerM === 8124, 'odometer round-trips');
}

// --- Day-1 access ------------------------------------------------------------
ok(starterCarUnlocked(1) === true, 'starter car drivable on Day 1');
ok(starterCarUnlocked(5) === true, 'still drivable later');

// --- enter / exit transitions ------------------------------------------------
{
  const car = normalizeStarterCar(null);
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
