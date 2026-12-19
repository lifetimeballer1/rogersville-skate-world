// Interior house movement and camera: doorway entry/exit, four-way walking,
// container clearance, and framing that stays on the player.
import assert from 'node:assert/strict';
import { HOME_1205_HOUSE_SPEC, staticCollisionRects } from '../../web/base_house_site.js';
import {
  houseInteriorRect, insideHouseRoom, houseInteriorCamera, interiorCamPose,
  houseCameraZone, houseDoorwayCamRect, houseCameraRoom,
} from '../../web/house_interior.js';
import {
  wallCollidersForBuilding, createBuildingEntry, collideAlongMove, pointInPoly,
  polyArea,
} from '../../web/building_entry.js';
import { relocateLootIndoors, homeCachePlace, lootSitsInside } from '../../web/loot_interiors.js';
import { planBuildingContainers, doorwayBlocked } from '../../web/interior_containers.js';

let n = 0;
const ok = (c, m) => { assert.ok(c, m); n++; };

const spec = HOME_1205_HOUSE_SPEC;
const room = houseInteriorRect(spec);
const WALK_R = 0.3;

function rectPoly(r) {
  return [[r.x0, r.y0], [r.x1, r.y0], [r.x1, r.y1], [r.x0, r.y1]];
}

function houseWallPolys() {
  return staticCollisionRects(spec)
    .filter((r) => r.kind === 'house')
    .map((r) => ({ pts: rectPoly(r) }));
}

function walk(x, y, heading, dist, polys, step = 0.12) {
  const fx = Math.sin(heading), fy = Math.cos(heading);
  let cx = x, cy = y, blocked = 0;
  const steps = Math.max(1, Math.round(dist / step));
  for (let i = 0; i < steps; i++) {
    const nx = cx + fx * step, ny = cy + fy * step;
    const hit = collideAlongMove(cx, cy, nx, ny, WALK_R, polys);
    if (hit.hit && Math.hypot(hit.x - cx, hit.y - cy) < step * 0.25) blocked += 1;
    cx = hit.x;
    cy = hit.y;
  }
  return { x: cx, y: cy, blocked };
}

function behindDot(player, pose) {
  const fx = Math.sin(player.h), fy = Math.cos(player.h);
  const dx = pose.camX - player.x, dy = pose.camY - player.y;
  const len = Math.hypot(dx, dy) || 1;
  return (-fx * dx + -fy * dy) / len;
}

// ---- 1205 doorway and interior walking ------------------------------------
const walls = houseWallPolys();
ok(walls.length >= 5, '1205 house exposes split wall colliders');

const entered = walk(155.4, spec.door_scene[1], -Math.PI / 2, 5.2, walls);
ok(entered.x < 151.2, 'walker passes through the 1205 doorway into the room');
ok(insideHouseRoom(spec, entered.x, entered.y), 'entered pose is inside the 1205 room');
ok(entered.blocked === 0, 'doorway entry does not snag on the jambs');

const start = { x: 150.0, y: spec.door_scene[1] };
ok(insideHouseRoom(spec, start.x, start.y), 'room centre is walkable');

const dirs = [
  ['west', -Math.PI / 2, (p) => p.x < start.x - 0.7],
  ['east', Math.PI / 2, (p) => p.x > start.x + 0.7],
  ['north', 0, (p) => p.y > start.y + 0.7],
  ['south', Math.PI, (p) => p.y < start.y - 0.7],
];
for (const [name, heading, moved] of dirs) {
  const pose = walk(start.x, start.y, heading, 1.15, walls);
  ok(moved(pose), `interior walk ${name} covers ground`);
  ok(insideHouseRoom(spec, pose.x, pose.y) || Math.hypot(pose.x - spec.door_scene[0], pose.y - spec.door_scene[1]) < 1.6,
    `interior walk ${name} stays in the house or doorway`);
  ok(pose.blocked <= 1, `interior walk ${name} does not stick on a wall`);
}

const cupboard = homeCachePlace(spec);
ok(cupboard && cupboard.x > spec.body.x0 && cupboard.x < spec.body.x1, 'home cupboard sits inside 1205');
const toCupboard = walk(start.x, start.y, Math.atan2(cupboard.x - start.x, cupboard.y - start.y), 1.6, walls);
ok(Math.hypot(toCupboard.x - cupboard.x, toCupboard.y - cupboard.y) < 1.4, 'walker can approach the home cupboard');

const exited = walk(entered.x, entered.y, Math.PI / 2, 5.4, walls);
ok(exited.x > spec.door_scene[0] + 0.8, 'walker leaves through the 1205 doorway');
ok(!insideHouseRoom(spec, exited.x, exited.y), 'exit pose is outside the interior rect');
ok(exited.blocked === 0, 'doorway exit does not snag');

const sideHit = walk(150.0, spec.body.y1 - 0.55, 0, 1.2, walls);
ok(sideHit.y < spec.body.y1 - 0.15, 'north wall still stops an interior walker');

// ---- loot house walls, containers, tiny footprints ------------------------
const footprint = [[141.9, -718.5], [147.0, -718.5], [147.0, -706.2], [141.9, -706.2]];
const pack = wallCollidersForBuilding(footprint, { x: 140.1, y: -712.35 });
ok(pack.cameraRoom && pack.cameraRoom.x1 - pack.cameraRoom.x0 > pack.room.x1 - pack.room.x0,
  'camera room is wider than the loot inset so the lens can sit near the walls');
const lootWalls = pack.walls.map((pts) => ({ pts }));
const lootIn = walk(pack.door.outside.x, pack.door.outside.y, Math.atan2(pack.door.nx * -1, pack.door.ny * -1), 3.4, lootWalls);
ok(pointInPoly(lootIn.x, lootIn.y, footprint), 'open loot-house doorway lets a walker in');
ok(lootIn.blocked === 0, 'loot-house doorway entry does not snag');

const lootDirs = [
  [0, (p) => p.y > lootIn.y + 0.5],
  [Math.PI, (p) => p.y < lootIn.y - 0.5],
  [Math.PI / 2, (p) => p.x > lootIn.x + 0.4],
  [-Math.PI / 2, (p) => p.x < lootIn.x - 0.4],
];
for (const [heading, moved] of lootDirs) {
  const pose = walk(lootIn.x, lootIn.y, heading, 0.95, lootWalls);
  ok(moved(pose), 'loot-house interior walk covers ground');
  ok(pointInPoly(pose.x, pose.y, footprint), 'loot-house interior walk stays inside');
}

const lootOut = walk(lootIn.x, lootIn.y, Math.atan2(pack.door.nx, pack.door.ny), 3.4, lootWalls);
ok(!pointInPoly(lootOut.x, lootOut.y, footprint), 'walker leaves the loot house through the doorway');

const containers = planBuildingContainers({
  pts: footprint, kind: 'shed', buildingIndex: 3, seed: 9, placeId: 'shed:361',
  approach: { x: pack.door.outside.x, y: pack.door.outside.y },
});
ok(containers.length >= 1, 'loot house spawns interior containers');
ok(!doorwayBlocked(containers, pack.door), 'containers leave the loot-house doorway clear');
ok(containers.every((c) => pointInPoly(c.x, c.y, footprint)), 'containers sit inside the loot house');

const wallSlab = [[152.9, -682.22], [153.1, -682.22], [153.1, -679.1], [152.9, -679.1]];
ok(polyArea(wallSlab) < 8, 'house wall slab is below the loot-building area floor');
const relocated = relocateLootIndoors(
  [{ id: 'shed:near', kind: 'shed', x: 144.4, y: -712.3, buildingIndex: 0, access: 'ground' }],
  [wallSlab, footprint],
  { houseSpec: spec, seed: 4, spawn: { x: 150, y: -683 } },
);
const shedLoot = relocated.filter((p) => p.kind === 'shed' && p.access === 'interior');
ok(shedLoot.length >= 1, 'shed loot still relocates when a wall slab is in the building list');
ok(shedLoot.every((p) => Number(p.buildingIndex) === 1), 'loot binds to the real footprint, not a house wall slab');
ok(shedLoot.every((p) => lootSitsInside(p, [wallSlab, footprint])), 'relocated shed loot sits in the real footprint');

const entry = createBuildingEntry();
entry.setBuildings([wallSlab, footprint]);
entry.setLootPlaces([{ id: 'shed:near', kind: 'shed', x: 144.4, y: -712.3, buildingIndex: 0 }]);
entry.update({ x: 140.2, y: -712.35 }, 'walk');
ok(!entry.isNearbyIndex(0), 'wall slabs never arm as enterable loot buildings');
entry.setLootPlaces([{ id: 'shed:near', kind: 'shed', x: 144.4, y: -712.3, buildingIndex: 1 }]);
entry.update({ x: 140.2, y: -712.35 }, 'walk');
ok(entry.isNearbyIndex(1), 'the real shed footprint still arms its door');

// ---- interior camera framing ----------------------------------------------
ok(houseCameraZone(spec, 150, -683), 'room centre uses the house camera zone');
ok(houseCameraZone(spec, spec.door_scene[0] + 1.6, spec.door_scene[1]), 'door approach uses the house camera zone');
ok(!houseCameraZone(spec, 144.4, -712.3), 'a nearby shed does not steal the 1205 house camera');

const headings = [0, Math.PI / 2, Math.PI, -Math.PI / 2];
for (const h of headings) {
  const player = { x: 150.0, y: -683.0, h };
  const pose = houseInteriorCamera(spec, player);
  ok(pose && pose.inside, `interior camera is active facing ${h.toFixed(2)}`);
  ok(pose.lookX === player.x && pose.lookY === player.y, 'interior camera looks at the player');
  ok(pose.dist >= 1.05, 'interior camera stays far enough to frame the player');
  ok(behindDot(player, pose) > 0.15, 'interior camera sits behind the walker');
  const camRoom = houseCameraRoom(spec);
  const doorRect = houseDoorwayCamRect(spec);
  const inRoom = pose.camX >= camRoom.x0 && pose.camX <= camRoom.x1
    && pose.camY >= camRoom.y0 && pose.camY <= camRoom.y1;
  const inDoor = doorRect && pose.camX >= doorRect.x0 && pose.camX <= doorRect.x1
    && pose.camY >= doorRect.y0 && pose.camY <= doorRect.y1;
  ok(inRoom || inDoor, 'interior camera stays in the room or doorway opening');
  ok(pose.height >= 1.7 && pose.height <= 2.1, 'interior camera height frames a standing walker');
}

const doorPlayer = { x: spec.door_scene[0] + 1.8, y: spec.door_scene[1], h: -Math.PI / 2 };
const doorPose = houseInteriorCamera(spec, doorPlayer);
ok(doorPose && doorPose.doorway, 'door approach uses the doorway camera');
ok(doorPose.lookX === doorPlayer.x && doorPose.lookY === doorPlayer.y, 'doorway camera looks at the player');
ok(doorPose.dist >= 1.8, 'doorway camera stays pulled back from the backpack');
ok(behindDot(doorPlayer, doorPose) > 0.7, 'doorway camera stays behind the walker');
const exitPlayer = { x: spec.door_scene[0] + 2.1, y: spec.door_scene[1], h: Math.PI / 2 };
const exitPose = houseInteriorCamera(spec, exitPlayer);
ok(exitPose && exitPose.camX > spec.body.x1, 'exit camera stays outside the 1205 walls');
ok(exitPose.lookX === exitPlayer.x && exitPose.lookY === exitPlayer.y, 'exit camera still looks at the player');

const justInside = { x: spec.body.x1 - 0.35, y: spec.door_scene[1], h: -Math.PI / 2 };
const justPose = houseInteriorCamera(spec, justInside);
ok(justPose && justPose.dist >= 1.05, 'just-inside doorway camera still frames the player');
ok(behindDot(justInside, justPose) > 0.2, 'just-inside camera can sit in the door opening');

const lootCamEntry = createBuildingEntry();
lootCamEntry.setBuildings([footprint]);
lootCamEntry.setLootPlaces([{ id: 'shed:cam', kind: 'shed', x: 144.4, y: -712.3, buildingIndex: 0 }]);
lootCamEntry.setDoorOpen(0, true);
lootCamEntry.update({ x: 144.4, y: -712.3 }, 'walk');
const lootInside = { x: 144.4, y: -712.3, h: Math.PI / 2 };
const lootPose = lootCamEntry.interiorCamera(lootInside);
ok(lootPose && lootPose.lookX === lootInside.x && lootPose.lookY === lootInside.y,
  'loot-house camera looks at the player');
ok(lootPose.dist >= 1.05, 'loot-house camera keeps framing distance');
ok(behindDot(lootInside, lootPose) > 0.1, 'loot-house camera stays generally behind the walker');

const lootDoorPlayer = { x: pack.door.outside.x, y: pack.door.outside.y, h: Math.PI / 2 };
lootCamEntry.update(lootDoorPlayer, 'walk');
const lootDoorPose = lootCamEntry.interiorCamera(lootDoorPlayer);
ok(lootDoorPose && lootDoorPose.doorway, 'loot-house approach uses the doorway camera');
ok(lootDoorPose.lookX === lootDoorPlayer.x, 'loot-house doorway camera looks at the player');
ok(lootDoorPose.camX < footprint[0][0] || lootDoorPose.camX > footprint[1][0]
  || lootDoorPose.camY < footprint[0][1] || lootDoorPose.camY > footprint[2][1],
  'loot-house approach camera stays outside the footprint');
const lootExitPlayer = { x: pack.door.outside.x, y: pack.door.outside.y, h: Math.atan2(pack.door.nx, pack.door.ny) };
const lootExitPose = lootCamEntry.interiorCamera(lootExitPlayer);
ok(lootExitPose && !pointInPoly(lootExitPose.camX, lootExitPose.camY, footprint),
  'loot-house exit camera stays outside the walls');

const freePose = interiorCamPose(null, { x: 0, y: 0, h: 0 }, { dist: 2.7, height: 1.95, doorway: true });
ok(Math.abs(freePose.camX) < 0.05 && freePose.camY < -2.4, 'open chase pose sits behind heading 0');

console.log(`PASS house_interior_move_camera (${n} checks)`);
