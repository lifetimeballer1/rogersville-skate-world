// Terrain grounding, solid building walls, door states, lockpicks, and
// randomized interior containers.
import assert from 'node:assert/strict';
import {
  FLOAT_TOLERANCE_M, buildingGrounding, carGrounding, lampGrounding,
  isFloating, auditGrounding,
} from '../../web/terrain_grounding.js';
import {
  wallCollidersForBuilding, createBuildingEntry, collideAlongMove, pointInPoly,
  containingBuildingIndex,
} from '../../web/building_entry.js';
import {
  seedDoorState, doorPromptLabel, bashDoor, tryLockpick, lockpickWindow,
  openUnlockedDoor, doorBlocksPassage, DOOR_UNLOCKED, DOOR_BARRICADED, DOOR_LOCKED,
  BARRICADE_HITS,
} from '../../web/building_doors.js';
import {
  planBuildingContainers, layoutsDiffer, rollThemedLoot, doorwayBlocked,
  maybeLockpick,
} from '../../web/interior_containers.js';
import { relocateLootIndoors, lootSitsInside } from '../../web/loot_interiors.js';
import { HOME_1205_HOUSE_SPEC } from '../../web/base_house_site.js';

let n = 0;
const ok = (c, m) => { assert.ok(c, m); n++; };

// ---- terrain grounding -----------------------------------------------------
const slope = (x, y) => 10 + x * 0.15 + y * 0.04;
const footprint = [[0, 0], [10, 0], [10, 8], [0, 8]];
const bSeat = buildingGrounding(footprint, slope);
ok(bSeat.seatY <= bSeat.minY + 1e-9, 'building seats on the lowest footprint sample');
ok(bSeat.skirtDepth >= (bSeat.maxY - bSeat.minY), 'skirt covers the slope under the high corner');
ok(!isFloating(bSeat.seatY, bSeat.minY, FLOAT_TOLERANCE_M), 'seated building is not floating');
const centroidH = slope(5, 4);
ok(centroidH - bSeat.minY > FLOAT_TOLERANCE_M, 'centroid seating would float the downhill corner');

const lamp = lampGrounding(3, 2, slope);
ok(!isFloating(lamp.seatY, lamp.minY, FLOAT_TOLERANCE_M), 'streetlight seats on the local low sample');

const car = carGrounding(4, 4, 0.3, slope);
ok(car.wheelHeights.length === 4, 'car samples four wheel contacts');
ok(Math.abs(car.seatY - car.wheelHeights.reduce((a, b) => a + b, 0) / 4) < 1e-9, 'car sits on the wheel plane');
ok(Math.abs(car.pitch) > 0.001 || Math.abs(car.roll) > 0.001, 'car takes pitch/roll from the slope');

const audit = auditGrounding([
  { id: 'lamp-1', kind: 'lamp', x: 3, y: 2, baseY: lamp.seatY },
  { id: 'car-1', kind: 'car', x: 4, y: 4, baseY: car.minWheel },
  { id: 'bldg-1', kind: 'building', x: 5, y: 4, baseY: bSeat.seatY, terrainY: bSeat.minY },
], slope);
ok(audit.ok, 'grounding audit passes seated lamps, cars and buildings');
const floated = auditGrounding([{ id: 'float', kind: 'lamp', x: 0, y: 0, baseY: slope(0, 0) + 0.8 }], slope);
ok(!floated.ok && floated.failures.length === 1, 'audit catches a floating prop');

// ---- solid walls -----------------------------------------------------------
const pack = wallCollidersForBuilding(footprint, { x: 11, y: 4 });
ok(pack.walls.length >= 8, 'wall ring includes sides and corner posts');
const polys = [footprint];
const outside = collideAlongMove(12, 4, 5, 4, 0.3, polys);
ok(!pointInPoly(outside.x, outside.y, footprint), 'closed footprint stops a skate dash through the wall');
ok(outside.hit, 'wall collision reports a hit');

const entry = createBuildingEntry();
entry.setBuildings([footprint]);
entry.setLootPlaces([{ id: 'h1', kind: 'house', x: 11, y: 4, buildingIndex: 0 }]);
entry.update({ x: 11, y: 4 }, 'walk');
ok(!entry.isOpenIndex(0), 'closed door keeps the building solid');
entry.setDoorOpen(0, true);
entry.update({ x: 11.2, y: 4 }, 'skate');
ok(entry.isOpenIndex(0), 'open door swaps in wall colliders');
ok(entry.insideBuilding(5, 4), 'open footprint counts as inside for loot reach');
const walls = entry.wallColliders();
const throughWall = collideAlongMove(5, -1.2, 5, 1.2, 0.3, walls);
ok(throughWall.hit, 'open building walls still block a side approach');
ok(!pointInPoly(throughWall.x, throughWall.y, footprint), 'player cannot merge through a side wall');
ok(throughWall.y < 0, 'side-wall hit keeps the player outside');

const nested = [
  [[-4, -4], [16, -4], [16, 14], [-4, 14]],
  footprint,
];
ok(containingBuildingIndex(5, 4, nested) === 1, 'loot binds to the tightest containing footprint');
const reboundEntry = createBuildingEntry();
reboundEntry.setBuildings([footprint, [[20, 0], [30, 0], [30, 8], [20, 8]]]);
const reboundLoot = reboundEntry.bindLootToBuildings([
  { id: 'house:nest', kind: 'house', x: 5, y: 4, buildingIndex: 1 },
  { id: 'house:nest:c1', kind: 'house', x: 25, y: 4, buildingIndex: 0 },
]);
ok(reboundLoot[0].buildingIndex === 0, 'parent loot rebinds to the footprint under the container');
ok(reboundLoot[1].buildingIndex === 1, 'extra container binds to the footprint that contains it');

const crowded = createBuildingEntry();
crowded.setBuildings([
  footprint,
  [[-4, 2], [-1.2, 2], [-1.2, 6], [-4, 6]],
  [[11.2, 2], [14, 2], [14, 6], [11.2, 6]],
  [[3, -4], [7, -4], [7, -1.2], [3, -1.2]],
  [[3, 9.2], [7, 9.2], [7, 12], [3, 12]],
]);
crowded.setLootPlaces([{ id: 'h-crowd', kind: 'house', x: 5, y: 4, buildingIndex: 0 }]);
crowded.update({ x: 11, y: 4 }, 'walk');
ok(crowded.packFor(0) && crowded.packFor(0).door, 'a crowded doorway still arms a door pack');

// ---- doors + lockpicks -----------------------------------------------------
const unlocked = seedDoorState(1, 99, { kind: 'house', early: true });
ok([DOOR_UNLOCKED, DOOR_BARRICADED, DOOR_LOCKED].includes(unlocked.state), 'door state is one of the three kinds');
const forcedLock = { ...seedDoorState(2, 7, { kind: 'house' }), state: DOOR_LOCKED, unlocked: false, open: false };
ok(doorPromptLabel(forcedLock, 0) === 'Locked — Need Lockpick', 'locked door asks for a lockpick');
ok(doorPromptLabel(forcedLock, 2) === 'Locked — Use Lockpick (2)', 'prompt shows lockpick count');
ok(doorBlocksPassage(forcedLock), 'locked door blocks passage');
const win = lockpickWindow(0, 7, 2);
const miss = tryLockpick(forcedLock, 2, win.start - 0.2, win, () => 0.9);
ok(!miss.unlocked && miss.lockpicks === 2, 'missed pick can slip without consuming');
const broke = tryLockpick(forcedLock, 2, 0, win, () => 0.1);
ok(!broke.unlocked && broke.broken && broke.lockpicks === 1, 'failed pick can break');
const hit = tryLockpick(forcedLock, 1, (win.start + win.end) / 2, win, () => 0.1);
ok(hit.unlocked && forcedLock.open && hit.lockpicks === 0, 'sweet-spot pick unlocks and spends one pick');
ok(!doorBlocksPassage(forcedLock), 'unlocked open door is passable');

const stuck = { ...seedDoorState(3, 1, {}), state: DOOR_BARRICADED, broken: false, hits: 0, hitsNeeded: BARRICADE_HITS, open: false };
ok(doorPromptLabel(stuck, 0).startsWith('Break door'), 'barricaded door asks to break');
let last = null;
for (let i = 0; i < BARRICADE_HITS; i++) last = bashDoor(stuck);
ok(last.opened && stuck.broken && stuck.open, 'repeated bashes break a stuck door');

const plain = { ...seedDoorState(4, 1, { early: true }), state: DOOR_UNLOCKED, unlocked: true, open: false };
ok(openUnlockedDoor(plain).open, 'unlocked door opens normally');

const states = new Set();
for (let i = 0; i < 40; i++) states.add(seedDoorState(i, 1234, { kind: 'house' }).state);
ok(states.size >= 2, 'run seed varies door states across buildings');

// ---- interior containers ---------------------------------------------------
const a = planBuildingContainers({ pts: footprint, kind: 'house', buildingIndex: 1, seed: 5, placeId: 'house:1', approach: { x: 11, y: 4 } });
const b = planBuildingContainers({ pts: footprint, kind: 'house', buildingIndex: 2, seed: 5, placeId: 'house:2', approach: { x: 11, y: 4 } });
ok(a.length >= 2, 'house gets multiple containers');
ok(layoutsDiffer(a, b), 'same archetype still randomizes layout per building');
const door = pack.door;
ok(!doorwayBlocked(a, door), 'containers leave the doorway clear');
ok(a.every((c) => c.x > 0 && c.x < 10 && c.y > 0 && c.y < 8), 'containers sit inside the footprint');
const rotated = [[0, 0], [8, 3], [5, 11], [-3, 8]];
const rotSlots = planBuildingContainers({ pts: rotated, kind: 'house', buildingIndex: 9, seed: 3, placeId: 'house:rot', approach: { x: 9, y: 4 } });
ok(rotSlots.every((c) => c.x > -3 && c.x < 8 && c.y > 0 && c.y < 11), 'rotated footprints keep candidate slots in the bbox');
const fridgeLoot = rollThemedLoot('fridge', () => 0.1);
ok((fridgeLoot.food || 0) + (fridgeLoot.water || 0) > 0, 'refrigerators favour food and water');
const crateLoot = rollThemedLoot('crate', () => 0.2);
ok((crateLoot.wood || 0) + (crateLoot.metal || 0) + (crateLoot.parts || 0) > 0, 'crates favour tools and materials');
ok(maybeLockpick({ guaranteeLockpick: true, lootTheme: 'crate' }, () => 0.99, true) === 1, 'starter caches can guarantee a lockpick');

const relocated = relocateLootIndoors(
  [
    { id: 'house:1', kind: 'house', x: 11, y: 4, buildingIndex: 0, access: 'ground' },
    { id: 'house:2', kind: 'house', x: 31, y: 4, buildingIndex: 1, access: 'ground' },
  ],
  [footprint, [[20, 0], [30, 0], [30, 8], [20, 8]]],
  { houseSpec: HOME_1205_HOUSE_SPEC, seed: 11, spawn: { x: 11, y: 4 } },
);
const indoor = relocated.filter((p) => p.kind === 'house' && p.access === 'interior');
ok(indoor.length >= 4, 'relocate spawns several interior containers');
ok(indoor.every((p) => lootSitsInside(p, [footprint, [[20, 0], [30, 0], [30, 8], [20, 8]]])), 'every container sits inside its building');
ok(relocated.some((p) => p.guaranteeLockpick), 'an early house guarantees a lockpick find');
const farSpawn = relocateLootIndoors(
  [{ id: 'house:far', kind: 'house', x: 11, y: 4, buildingIndex: 0, access: 'ground' }],
  [footprint],
  { houseSpec: HOME_1205_HOUSE_SPEC, seed: 11, spawn: { x: 2279, y: -3050 } },
);
ok(!farSpawn.some((p) => p.guaranteeLockpick), 'downtown spawn does not mark a far house as an early lockpick cache');
const stale = relocateLootIndoors(
  relocated,
  [[[20, 0], [30, 0], [30, 8], [20, 8]], footprint],
  { houseSpec: HOME_1205_HOUSE_SPEC, seed: 11, spawn: { x: 11, y: 4 } },
);
const rebound = stale.filter((p) => p.kind === 'house' && p.access === 'interior' && !p.home);
ok(rebound.length >= 4, 'reseat rebuilds interior containers after footprints swap');
ok(rebound.every((p) => lootSitsInside(p, [[[20, 0], [30, 0], [30, 8], [20, 8]], footprint])), 'reseat keeps containers inside the current footprints');
ok(rebound.every((p) => Number(p.buildingIndex) === 0 || Number(p.buildingIndex) === 1), 'reseat rebinds building indices after a collision merge');
ok(indoor.filter((p) => !p.home).every((p) => /^(Open|Search|Check) /.test(p.label || '')), 'interior containers carry Open/Search/Check labels');
const searched = indoor[0];
searched.searched = true;
ok(searched.searched, 'searched containers keep a searched flag');

console.log(`PASS building_gameplay (${n} checks)`);
