// Early-game loop polish: house interior placement, walk-in buildings,
// interior loot seating, and the longer day table.
import assert from 'node:assert/strict';
import { HOME_1205_HOUSE_SPEC, createBaseHouseSite, doorRect, staticCollisionRects } from '../../web/base_house_site.js';
import {
  isInteriorFurniture, validateInteriorFurniture, snapInteriorPoint,
  houseInteriorRect, doorAisleRect, HOUSE_DOOR_GAP_HALF_M, doorAssistDelta,
} from '../../web/house_interior.js';
import {
  wallCollidersForBuilding, wallCollidersWithClearDoor, interiorLootSpot, createBuildingEntry, canWalkIntoBuildings,
} from '../../web/building_entry.js';
import { relocateLootIndoors, homeCachePlace, lootSitsInside, HOME_CACHE_ID } from '../../web/loot_interiors.js';
import { dayLengthFor, dayBudget } from '../../web/day_cycle.js';
import * as THREE from '../../web/three.module.js';

let n = 0;
const ok = (c, m) => { assert.ok(c, m); n++; };
const eq = (a, b, m) => { assert.deepStrictEqual(a, b, m); n++; };

const spec = HOME_1205_HOUSE_SPEC;
const room = houseInteriorRect(spec);
ok(room.x1 > room.x0 && room.y1 > room.y0, '1205 house has an interior floor');
ok(isInteriorFurniture('bedroll') && isInteriorFurniture('stash'), 'bedroll and stash are interior furniture');
ok(!isInteriorFurniture('wall') && !isInteriorFurniture('fence'), 'walls and fences stay yard pieces');

const bedFp = { cx: (room.x0 + room.x1) / 2 - 0.8, cy: room.y0 + 0.7, hw: 1.0, hd: 0.5, w: 2, d: 1 };
ok(validateInteriorFurniture('bedroll', bedFp, spec).ok, 'bedroll sits on the interior floor');
const aisle = doorAisleRect(spec);
const aisleFp = { cx: (aisle.x0 + aisle.x1) / 2, cy: (aisle.y0 + aisle.y1) / 2, hw: 0.45, hd: 0.45 };
ok(!validateInteriorFurniture('stash', aisleFp, spec).ok, 'stash cannot plug the doorway');
const wallFp = { cx: spec.body.x0 + 0.05, cy: (spec.body.y0 + spec.body.y1) / 2, hw: 0.5, hd: 0.4 };
ok(!validateInteriorFurniture('workbench', wallFp, spec).ok, 'workbench cannot clip through a wall');

const snapped = snapInteriorPoint(spec, room.x0 + 0.1, (room.y0 + room.y1) / 2);
ok(snapped.x > room.x0 && snapped.x < room.x1, 'interior snap stays inside the room');

const house = createBaseHouseSite({ THREE, scene: new THREE.Scene(), spec });
const walls = staticCollisionRects(spec);
const eastS = walls.find((w) => w.id === 'house_wall_east_s');
const eastN = walls.find((w) => w.id === 'house_wall_east_n');
ok(eastS && eastN, 'east wall is split around the door');
ok(eastN.y0 - eastS.y1 >= HOUSE_DOOR_GAP_HALF_M * 2 - 0.02, 'door gap is wide enough to walk through');
const door = doorRect(spec);
ok(door.y1 - door.y0 >= 1.5, 'closed door collider matches the wider opening');
const insideOk = house.validatePlacement('bedroll', [0, 0], 0, { footprint: () => bedFp });
ok(insideOk && insideOk.ok, 'bedroll placement inside the 1205 house is valid');
const doorStash = house.validatePlacement('stash', [0, 0], 0, {
  footprint: () => ({ cx: 150, cy: -683, hw: 0.45, hd: 0.45 }),
});
ok(doorStash && doorStash.ok === false, 'stash at the front-door aisle is rejected');
const yardWall = house.validatePlacement('wall', [0, 0], 0, {
  footprint: () => ({ cx: (spec.body.x0 + spec.body.x1) / 2, cy: (spec.body.y0 + spec.body.y1) / 2, hw: 1, hd: 0.15 }),
});
ok(yardWall && yardWall.ok === false, 'walls still cannot be built inside the house');
const snap = house.snapAnchor('stash', room.x0 + 0.2, room.y0 + 0.2);
ok(snap && snap.anchor === 'inside the house', 'stash snaps to the interior grid');
const wbAnchor = house.getAnchor('workbench');
ok(wbAnchor && Number.isFinite(wbAnchor.x) && Number.isFinite(wbAnchor.y), 'getAnchor returns the workbench anchor');
const wbSnap = house.snapAnchor('workbench', room.x0 + 0.2, room.y0 + 0.2);
ok(wbSnap && wbSnap.anchor === 'inside the house', 'workbench inside the room snaps to the interior, not the carport anchor');
ok(house.insideRoom((room.x0 + room.x1) / 2, (room.y0 + room.y1) / 2), 'room centre counts as inside');

house.setDoorOpen(true);
const assist = doorAssistDelta(spec, spec.door_scene[0], spec.door_scene[1] + 0.4, true);
ok(assist.dy < 0, 'door assist pulls a walker back to the centreline');

const footprint = [[0, 0], [8, 0], [8, 6], [0, 6]];
const pack = wallCollidersForBuilding(footprint, { x: 9, y: 3 });
ok(pack.walls.length >= 4, 'enterable building becomes a wall ring');
ok(pack.door && pack.door.outside && pack.door.inside, 'building door has inside and outside poses');
const spot = interiorLootSpot(footprint, { x: 9, y: 3 });
ok(spot && spot.x > 0 && spot.x < 8 && spot.y > 0 && spot.y < 6, 'interior loot sits inside the footprint');
const blockedEast = (x) => x > 8.2;
const clearPack = wallCollidersWithClearDoor(footprint, { x: 9, y: 3 }, (x) => blockedEast(x));
ok(clearPack.door && clearPack.door.outside.x <= 8.2, 'door moves to a free face when the first side is buried');

ok(canWalkIntoBuildings('walk') && canWalkIntoBuildings('skate'), 'walk and skate can enter');
ok(!canWalkIntoBuildings('car'), 'cars keep buildings solid');

const entry = createBuildingEntry();
entry.setBuildings([footprint]);
entry.setLootPlaces([{ id: 'h1', kind: 'house', x: 9, y: 3, buildingIndex: 0 }]);
entry.update({ x: 9, y: 3 }, 'walk');
ok(!entry.isOpenIndex(0), 'nearby loot house stays solid until the door opens');
ok(entry.isNearbyIndex(0), 'nearby loot house arms its door for a walker');
entry.setDoorOpen(0, true);
entry.update({ x: 9, y: 3 }, 'walk');
ok(entry.isOpenIndex(0), 'opened door replaces the solid footprint with walls');
ok(entry.wallColliders().length >= 4, 'open house exposes wall colliders');
entry.update({ x: 9, y: 3 }, 'car');
ok(!entry.isOpenIndex(0), 'car approach keeps the house solid');

const home = homeCachePlace(spec);
ok(home && home.id === HOME_CACHE_ID && home.access === 'interior', 'home cupboard is an interior cache');
ok(home.x > spec.body.x0 && home.x < spec.body.x1, 'home cupboard sits inside the house');

const relocated = relocateLootIndoors(
  [{ id: 'house:1', kind: 'house', x: 9.2, y: 3, buildingIndex: 0, access: 'ground' }],
  [footprint],
  { houseSpec: spec },
);
const moved = relocated.find((p) => p.id === 'house:1');
ok(moved && moved.access === 'interior', 'house loot moves indoors and keeps its id');
ok(lootSitsInside(moved, [footprint]), 'relocated loot is inside the building');
ok(relocated.some((p) => p.id === HOME_CACHE_ID), 'relocate adds the home cupboard');
const homeKept = relocated.find((p) => p.id === HOME_CACHE_ID);
ok(homeKept && homeKept.x > spec.body.x0 && homeKept.x < spec.body.x1
  && homeKept.y > spec.body.y0 && homeKept.y < spec.body.y1,
  'home cupboard stays inside the 1205 house');

ok(dayLengthFor(1) === 600 && dayBudget(1).daylightSeconds === 450, 'day 1 daylight is 450 s');
ok(dayBudget(1).daylightSeconds > 270, 'day 1 daylight is longer than the old 270 s');
ok(dayBudget(5).daylightSeconds === 630, 'day 5+ daylight is 630 s');

console.log(`PASS early_game_loop (${n} checks)`);
