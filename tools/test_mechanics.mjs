// Headless tests for web/mechanics.js + parked-car take/release in
// web/placement_consumer.js. Run: node tools/test_mechanics.mjs
import * as THREE from '../web/three.module.js';
import { readFileSync } from 'node:fs';
import {
  isCarType, distToCarBody, nearestParkedCar, carTypeForParked,
  headingDegToPlayerH, playerHToHeadingDeg, exitSideOffset,
} from '../web/mechanics.js';
import { createPlacementConsumer } from '../web/placement_consumer.js';

let fails = 0;
const ok = (c, m) => { console.log((c ? 'PASS ' : 'FAIL ') + m); if (!c) fails++; };
const near = (a, b, eps = 1e-9) => Math.abs(a - b) < eps;

// Type classes: cars physical, small rides carry-on.
ok(['car', 'pickup', 'suv', 'police', 'taxi', 'farm', 'trail', 'atv'].every(isCarType), 'car types physical');
ok(['walk', 'skate', 'bike', 'longboard', 'ebike'].every(t => !isCarType(t)), 'small rides not physical');

// Body distance: heading 0 => long axis along +x, 4.5 x 1.8 at (100, 200).
const car = { id: 'c1', anchor: [100, 200], heading_deg: 0, length_m: 4.5, width_m: 1.8 };
ok(distToCarBody(car, 100, 200) === 0, 'inside body = 0');
ok(near(distToCarBody(car, 100 + 2.25 + 0.75, 200), 0.75), 'past the nose');
ok(near(distToCarBody(car, 100, 200 + 0.9 + 2), 2), 'past the door');
ok(nearestParkedCar([car], 100 + 2.25 + 3, 200, 2.4) === null, 'beyond reach = null');
ok(nearestParkedCar([car], 100 + 2.25 + 2, 200, 2.4) === car, 'within reach grabs it');
ok(nearestParkedCar([], 0, 0) === null && nearestParkedCar(null, 0, 0) === null, 'empty list = null');

// Parked class by length.
ok(carTypeForParked({ length_m: 4.5 }) === 'car' &&
   carTypeForParked({ length_m: 5.2 }) === 'suv' &&
   carTypeForParked({ length_m: 5.9 }) === 'pickup', 'type by length');

// Heading frames round-trip (placement deg <-> player h), all four dirs.
for (const deg of [0, 45, 90, 180, 270, 88.56]) {
  const h = headingDegToPlayerH(deg);
  ok(near(Math.sin(h), Math.cos(deg * Math.PI / 180), 1e-9) &&
     near(Math.cos(h), Math.sin(deg * Math.PI / 180), 1e-9), `h dir matches deg ${deg}`);
  ok(near(playerHToHeadingDeg(h), deg, 1e-6), `deg round-trip ${deg}`);
}

// Step-out lands beside the body, not on it.
const exit = exitSideOffset(100, 200, headingDegToPlayerH(0), 1.8);
ok(distToCarBody(car, exit.x, exit.y) > 0.5, 'exit spot clears the body');

// Take/release against the real placement data (no scene needed).
const doc = JSON.parse(readFileSync(new URL('../data/game/placement.json', import.meta.url), 'utf8'));
const sink = [];
const pc = createPlacementConsumer({ groundHeight: () => 0, data: doc, colliderSink: sink });
const first = pc.cars[0];
ok(pc.isTaken(first.id) === false && sink.some(c => c.id === first.id), 'parked: visible + collider in sink');
ok(pc.takeCar(first.id) === true && pc.isTaken(first.id), 'take hides the car');
ok(!sink.some(c => c.id === first.id), 'taken car drops its collider');
ok(pc.takeCar(first.id) === false, 'double take refused');
ok(pc.takeCar('no-such-car') === false, 'unknown id refused, never throws');
const colBefore = { ...pc.colliders.find(c => c.id === first.id) };
ok(pc.releaseCar(first.id, 500, -500, 90) === true && !pc.isTaken(first.id), 'release parks it again');
const moved = pc.cars.find(c => c.id === first.id);
ok(moved.anchor[0] === 500 && moved.anchor[1] === -500 && moved.heading_deg === 90, 'record moved to park spot');
const colAfter = pc.colliders.find(c => c.id === first.id);
ok(sink.includes(colAfter) && Math.abs(colAfter.minx - colBefore.minx) > 100, 'collider back in sink at new spot');
ok(pc.releaseCar(first.id, 0, 0, 0) === false, 'double release refused');
pc.dispose();

console.log(fails ? `\n${fails} FAIL` : '\nALL PASS');
process.exit(fails ? 1 : 0);
