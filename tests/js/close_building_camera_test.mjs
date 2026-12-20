// Close-to-building chase camera: wall grazing, corners, back-to-wall turns,
// and 1205 / loot-house enter-exit without mode thrash or lens teleports.
import assert from 'node:assert/strict';
import { HOME_1205_HOUSE_SPEC, staticCollisionRects } from '../../web/base_house_site.js';
import {
  houseInteriorCamera, houseDoorApproach, houseCameraZone,
} from '../../web/house_interior.js';
import {
  wallCollidersForBuilding, createBuildingEntry, pointInPoly,
} from '../../web/building_entry.js';
import {
  createChaseCameraSolver, cameraInsideAny, cameraClearance, cameraHasLos,
  cameraCrossesShell, footprintPoly, pointInCollider, playerInsideAny,
  CAM_MIN_DIST_M, CAM_WALL_MARGIN_M, CAM_CLEAR_M,
} from '../../web/chase_camera.js';

let n = 0;
const ok = (c, m) => { assert.ok(c, m); n++; };

const spec = HOME_1205_HOUSE_SPEC;
const DT = 1 / 60;
const WALK_STEP = 2.1 * DT;
const SKATE_STEP = 8 * DT;

function rectPoly(r) {
  return [[r.x0, r.y0], [r.x1, r.y0], [r.x1, r.y1], [r.x0, r.y1]];
}

function bbOf(pts) {
  let minx = Infinity, maxx = -Infinity, miny = Infinity, maxy = -Infinity;
  for (const [x, y] of pts) {
    if (x < minx) minx = x;
    if (x > maxx) maxx = x;
    if (y < miny) miny = y;
    if (y > maxy) maxy = y;
  }
  return [minx, maxx, miny, maxy];
}

function houseWallBoxes() {
  return staticCollisionRects(spec)
    .filter((r) => r.kind === 'house')
    .map((r) => [r.x0, r.x1, r.y0, r.y1]);
}

function houseSolidBB() {
  return [spec.body.x0, spec.body.x1, spec.body.y0, spec.body.y1];
}

function camMap(pose) {
  return { x: pose.camX, y: pose.camY };
}

function simulatePath(points, bbs, opts = {}) {
  const solver = createChaseCameraSolver();
  const dist = opts.dist || 3.7;
  const poses = [];
  let sticky = false;
  for (let i = 0; i < points.length; i++) {
    const p = points[i];
    const interior = opts.interior
      ? opts.interior(p, sticky)
      : null;
    sticky = !!interior;
    const pose = solver.step(DT, {
      x: p.x, y: p.y, h: p.h, yaw: 0, pitch: 0.12,
      dist, camH: 1, look: 0.42, base: 0,
      bbs, interior, roofCam: false,
    });
    poses.push({ player: p, pose, interior });
  }
  return poses;
}

function maxJump(poses) {
  let worst = 0;
  for (let i = 1; i < poses.length; i++) {
    const a = poses[i - 1].pose, b = poses[i].pose;
    worst = Math.max(worst, Math.hypot(b.camX - a.camX, b.camY - a.camY));
  }
  return worst;
}

function assertPathSafe(poses, bbs, label, jumpLimit) {
  ok(poses.length > 4, `${label} records a path`);
  ok(maxJump(poses) < jumpLimit, `${label} has no camera teleport (max jump ${maxJump(poses).toFixed(3)})`);
  for (const row of poses) {
    const { pose } = row;
    ok(!cameraInsideAny(pose.camX, pose.camY, bbs, 0.01), `${label} camera stays outside building polygons`);
    ok(cameraClearance(pose.camX, pose.camY, bbs) >= CAM_CLEAR_M - 0.04,
      `${label} camera keeps eave clearance from the wall`);
    ok(cameraHasLos(pose.camX, pose.camY, row.player.x, row.player.y, bbs),
      `${label} camera keeps line of sight to the rider`);
    ok(pose.dist >= 1.05, `${label} camera never collapses into the near clip`);
    ok(Number.isFinite(pose.camX) && Number.isFinite(pose.camY), `${label} camera stays finite`);
  }
}

function linePath(x0, y0, x1, y1, heading, step) {
  const len = Math.hypot(x1 - x0, y1 - y0);
  const nSteps = Math.max(2, Math.round(len / step));
  const out = [];
  for (let i = 0; i <= nSteps; i++) {
    const t = i / nSteps;
    out.push({ x: x0 + (x1 - x0) * t, y: y0 + (y1 - y0) * t, h: heading });
  }
  return out;
}

// ---- chase boom along 1205 exterior walls ---------------------------------
const wallBoxes = houseWallBoxes();
ok(wallBoxes.length >= 5, '1205 exposes wall collision boxes for the camera');
const solid = houseSolidBB();
const eastX = spec.body.x1 + 0.32;
const westX = spec.body.x0 - 0.32;
const northY = spec.body.y1 + 0.32;
const southY = spec.body.y0 - 0.32;

const walkEast = simulatePath(
  linePath(eastX, spec.body.y0 + 0.45, eastX, spec.body.y1 - 0.45, 0, WALK_STEP),
  wallBoxes,
);
assertPathSafe(walkEast, wallBoxes, 'walk north along 1205 east wall', 0.72);

const skateEast = simulatePath(
  linePath(eastX, spec.body.y0 + 0.45, eastX, spec.body.y1 - 0.45, 0, SKATE_STEP),
  wallBoxes,
  { dist: 4.2 },
);
assertPathSafe(skateEast, wallBoxes, 'skate north along 1205 east wall', 0.85);

const walkWest = simulatePath(
  linePath(westX, spec.body.y1 - 0.45, westX, spec.body.y0 + 0.45, Math.PI, WALK_STEP),
  wallBoxes,
);
assertPathSafe(walkWest, wallBoxes, 'walk south along 1205 west wall', 0.72);

// Corner: east wall heading north, then turn west along the north wall.
const corner = [];
corner.push(...linePath(eastX, spec.body.y1 - 1.6, eastX, northY, 0, WALK_STEP));
corner.push(...linePath(eastX, northY, spec.body.x0 + 0.5, northY, -Math.PI / 2, WALK_STEP));
const cornerPoses = simulatePath(corner, wallBoxes);
assertPathSafe(cornerPoses, wallBoxes, 'walk the 1205 north-east corner', 0.78);

// Pull-in / ease-out: stand backed against the east wall, then walk away.
{
  const solver = createChaseCameraSolver();
  const y = spec.door_scene[1] + 2.4;
  const bbs = [solid, ...wallBoxes];
  let pose = null;
  for (let i = 0; i < 45; i++) {
    pose = solver.step(DT, {
      x: eastX, y, h: Math.PI / 2, yaw: 0, pitch: 0.12,
      dist: 3.7, camH: 1, look: 0.42, base: 0, bbs, interior: null,
    });
  }
  const nearDist = pose.dist;
  ok(nearDist >= 1.05, 'backed-against-wall settle keeps framing distance');
  ok(pose.camX > eastX + 1.0, 'backed-against-wall camera sits on the open side of the rider');
  const leave = [];
  for (let x = eastX; x <= spec.body.x1 + 8.0; x += WALK_STEP) {
    leave.push({ x, y, h: Math.PI / 2 });
  }
  const leavePoses = [];
  for (const p of leave) {
    pose = solver.step(DT, {
      x: p.x, y: p.y, h: p.h, yaw: 0, pitch: 0.12,
      dist: 3.7, camH: 1, look: 0.42, base: 0, bbs, interior: null,
    });
    leavePoses.push({ player: p, pose });
    ok(!cameraInsideAny(pose.camX, pose.camY, [solid], 0.01), 'walk away camera stays outside 1205');
    ok(pose.dist >= 1.05, 'walk away camera never collapses into the near clip');
  }
  for (let i = 0; i < 36; i++) {
    const p = leave[leave.length - 1];
    pose = solver.step(DT, {
      x: p.x, y: p.y, h: p.h, yaw: 0, pitch: 0.12,
      dist: 3.7, camH: 1, look: 0.42, base: 0, bbs, interior: null,
    });
    leavePoses.push({ player: p, pose });
  }
  ok(maxJump(leavePoses) < 0.72, `walk away from the 1205 east wall has no camera teleport (max jump ${maxJump(leavePoses).toFixed(3)})`);
  const farDist = pose.dist;
  ok(nearDist >= CAM_MIN_DIST_M - 0.05, 'backed-against-wall camera keeps a shoulder boom');
  ok(farDist >= 3.0, 'camera recovers chase distance after leaving the wall');
  ok(pose.camX < leave[leave.length - 1].x - 1.5, 'recovered chase camera sits behind the walker');
}

const approach = [];
for (let x = spec.body.x1 + 4.2; x >= eastX; x -= WALK_STEP) {
  approach.push({ x, y: spec.door_scene[1] + 2.4, h: -Math.PI / 2 });
}
const approachPoses = simulatePath(approach, [solid, ...wallBoxes]);
assertPathSafe(approachPoses, [solid], 'walk up to the 1205 east wall', 0.72);

// ---- back against wall, rotate 360 ----------------------------------------
{
  const solver = createChaseCameraSolver();
  const player = { x: eastX, y: (spec.body.y0 + spec.body.y1) / 2, h: 0 };
  const bbs = [solid, ...wallBoxes];
  let prev = null;
  let maxTurnJump = 0;
  for (let deg = 0; deg <= 360; deg += 4) {
    player.h = deg * Math.PI / 180;
    const pose = solver.step(DT, {
      x: player.x, y: player.y, h: player.h, yaw: 0, pitch: 0.12,
      dist: 3.7, camH: 1, look: 0.42, base: 0, bbs, interior: null,
    });
    ok(!cameraInsideAny(pose.camX, pose.camY, [solid], 0.01), '360 turn camera stays outside 1205');
    ok(pose.dist >= 1.05, '360 turn camera keeps framing distance');
    if (prev) maxTurnJump = Math.max(maxTurnJump, Math.hypot(pose.camX - prev.camX, pose.camY - prev.camY));
    prev = pose;
  }
  ok(maxTurnJump < 0.85, `back-to-wall 360 has no camera teleport (max jump ${maxTurnJump.toFixed(3)})`);
}

// Facing the wall: camera must not flip through the house or sit in the backpack.
{
  const solver = createChaseCameraSolver();
  const player = { x: eastX, y: spec.door_scene[1] + 2.2, h: -Math.PI / 2 };
  let pose = null;
  for (let i = 0; i < 20; i++) {
    pose = solver.step(DT, {
      x: player.x, y: player.y, h: player.h, yaw: 0, pitch: 0.12,
      dist: 3.7, camH: 1, look: 0.42, base: 0, bbs: [solid, ...wallBoxes], interior: null,
    });
  }
  ok(pose.camX >= spec.body.x1 + CAM_CLEAR_M - 0.08, 'back-to-wall camera stays on the open exterior side');
  ok(pose.dist >= CAM_MIN_DIST_M - 0.08, 'back-to-wall camera keeps a shoulder/min boom');
  ok(pose.camH >= 1.7, 'back-to-wall camera lifts so the rider stays framed');
  ok(cameraClearance(pose.camX, pose.camY, [solid, ...wallBoxes]) >= CAM_CLEAR_M - 0.04,
    'back-to-wall camera stays outside the roof eave');
  ok(cameraHasLos(pose.camX, pose.camY, player.x, player.y, [solid]),
    'back-to-wall camera can see the rider');
}

// ---- doorway / interior hysteresis ----------------------------------------
ok(!houseDoorApproach(spec, eastX, spec.body.y1 - 0.4), 'walking the east wall away from the door is not a doorway approach');
ok(houseDoorApproach(spec, spec.door_scene[0] + 1.6, spec.door_scene[1]), 'standing in front of the 1205 door is a doorway approach');
ok(!houseInteriorCamera(spec, { x: eastX, y: spec.body.y1 - 0.35, h: 0 }),
  'walking the exterior north-east wall does not steal the interior camera');
ok(houseCameraZone(spec, 150, -683), 'room centre still uses the house camera zone');

{
  const path = linePath(eastX, spec.body.y0 - 1.2, eastX, spec.body.y1 + 1.2, 0, WALK_STEP);
  let sticky = false;
  const modes = [];
  for (const p of path) {
    const pose = houseInteriorCamera(spec, p, sticky);
    sticky = !!pose;
    modes.push(pose ? (pose.doorway ? 'doorway' : 'interior') : 'chase');
  }
  let switches = 0;
  for (let i = 1; i < modes.length; i++) if (modes[i] !== modes[i - 1]) switches += 1;
  ok(switches <= 2, `walking past the 1205 door switches camera mode at most twice (got ${switches})`);
  ok(modes[0] === 'chase' && modes[modes.length - 1] === 'chase',
    'walking past 1205 starts and ends on the exterior chase camera');
  const solver = createChaseCameraSolver();
  let stickyDoor = false;
  let prevDoorCam = null;
  let doorWalkJump = 0;
  let doorSnaps = 0;
  for (const p of path) {
    const interior = houseInteriorCamera(spec, p, stickyDoor);
    stickyDoor = !!interior;
    const pose = solver.step(DT, {
      x: p.x, y: p.y, h: p.h, yaw: 0, pitch: 0.12,
      dist: 3.7, camH: 1, look: 0.42, base: 0,
      bbs: [solid, ...wallBoxes], interior,
    });
    if (pose.snapped && prevDoorCam) doorSnaps += 1;
    if (prevDoorCam) {
      doorWalkJump = Math.max(doorWalkJump, Math.hypot(pose.camX - prevDoorCam.camX, pose.camY - prevDoorCam.camY));
    }
    prevDoorCam = pose;
    ok(pose.dist >= 1.05, 'walking past the 1205 door keeps framing distance');
  }
  ok(doorSnaps === 0, `walking past the 1205 door does not snap the chase camera (got ${doorSnaps})`);
  ok(doorWalkJump < 0.72, `walking past the 1205 door has no camera teleport (max jump ${doorWalkJump.toFixed(3)})`);
}

{
  const enter = [];
  for (let x = spec.door_scene[0] + 3.4; x >= 150.0; x -= WALK_STEP) {
    enter.push({ x, y: spec.door_scene[1], h: -Math.PI / 2 });
  }
  const exit = [];
  for (let x = 150.0; x <= spec.door_scene[0] + 3.4; x += WALK_STEP) {
    exit.push({ x, y: spec.door_scene[1], h: Math.PI / 2 });
  }
  const bbs = wallBoxes;
  let sticky = false;
  const solver = createChaseCameraSolver();
  const modes = [];
  let prev = null;
  let maxEnterJump = 0;
  for (const p of enter.concat(exit)) {
    const interior = houseInteriorCamera(spec, p, sticky);
    sticky = !!interior;
    const pose = solver.step(DT, {
      x: p.x, y: p.y, h: p.h, yaw: 0, pitch: 0.12,
      dist: 3.7, camH: 1, look: 0.42, base: 0, bbs, interior,
    });
    modes.push(interior ? (interior.doorway ? 'doorway' : 'interior') : 'chase');
    if (interior) {
      ok(pose.dist >= 1.05, '1205 interior/doorway camera keeps framing distance');
    } else {
      ok(!cameraInsideAny(pose.camX, pose.camY, [solid], -0.02) || pose.camX >= spec.body.x1,
        '1205 exterior camera does not sit in the house');
    }
    if (prev) maxEnterJump = Math.max(maxEnterJump, Math.hypot(pose.camX - prev.camX, pose.camY - prev.camY));
    prev = pose;
  }
  let switches = 0;
  for (let i = 1; i < modes.length; i++) if (modes[i] !== modes[i - 1]) switches += 1;
  ok(modes.includes('doorway') && modes.includes('interior'), '1205 enter/exit visits doorway and interior cameras');
  ok(switches <= 4, `1205 enter/exit does not thrash camera modes (got ${switches})`);
  ok(maxEnterJump < 2.4, `1205 enter/exit camera stays continuous except a single interior seat (max jump ${maxEnterJump.toFixed(3)})`);
}

// ---- loot house -----------------------------------------------------------
const footprint = [[141.9, -718.5], [147.0, -718.5], [147.0, -706.2], [141.9, -706.2]];
const pack = wallCollidersForBuilding(footprint, { x: 140.1, y: -712.35 });
const lootBB = bbOf(footprint);
const lootWalls = pack.walls.map(bbOf);
const lootEntry = createBuildingEntry();
lootEntry.setBuildings([footprint]);
lootEntry.setLootPlaces([{ id: 'shed:cam', kind: 'shed', x: 144.4, y: -712.3, buildingIndex: 0 }]);
lootEntry.setDoorOpen(0, true);

{
  const sideX = footprint[0][0] - 0.38;
  const path = linePath(sideX, footprint[0][1] - 1.1, sideX, footprint[2][1] + 1.1, 0, WALK_STEP);
  const modes = [];
  for (const p of path) {
    lootEntry.update(p, 'walk');
    const pose = lootEntry.interiorCamera(p);
    modes.push(pose ? (pose.approach ? 'doorway' : 'interior') : 'chase');
  }
  let switches = 0;
  for (let i = 1; i < modes.length; i++) if (modes[i] !== modes[i - 1]) switches += 1;
  ok(switches <= 2, `walking the loot-house door wall switches mode at most twice (got ${switches})`);
}

{
  const along = simulatePath(
    linePath(sideXSafe(footprint), footprint[0][1] + 0.4, sideXSafe(footprint), footprint[2][1] - 0.4, 0, WALK_STEP),
    [lootBB, ...lootWalls],
  );
  assertPathSafe(along, [lootBB], 'walk along the loot-house west wall', 0.72);
}

function sideXSafe(fp) {
  return fp[0][0] - 0.38;
}

{
  lootEntry.update({ x: pack.door.outside.x, y: pack.door.outside.y }, 'walk');
  const doorPose = lootEntry.interiorCamera({ x: pack.door.outside.x, y: pack.door.outside.y, h: Math.PI / 2 });
  ok(doorPose && doorPose.doorway, 'loot-house door approach still uses the doorway camera');
  ok(!pointInPoly(doorPose.camX, doorPose.camY, footprint), 'loot-house doorway camera stays outside');

  const enter = [];
  const headingIn = Math.atan2(-pack.door.nx, -pack.door.ny);
  for (let d = 3.2; d >= -2.0; d -= WALK_STEP) {
    enter.push({
      x: pack.door.x + pack.door.nx * d,
      y: pack.door.y + pack.door.ny * d,
      h: headingIn,
    });
  }
  const exit = [];
  const headingOut = Math.atan2(pack.door.nx, pack.door.ny);
  for (let d = -2.0; d <= 3.2; d += WALK_STEP) {
    exit.push({
      x: pack.door.x + pack.door.nx * d,
      y: pack.door.y + pack.door.ny * d,
      h: headingOut,
    });
  }
  const solver = createChaseCameraSolver();
  const modes = [];
  let prev = null;
  let maxLootJump = 0;
  for (const p of enter.concat(exit)) {
    lootEntry.update(p, 'walk');
    const interior = lootEntry.interiorCamera(p);
    const pose = solver.step(DT, {
      x: p.x, y: p.y, h: p.h, yaw: 0, pitch: 0.12,
      dist: 3.7, camH: 1, look: 0.42, base: 0,
      bbs: interior ? lootWalls : [lootBB, ...lootWalls],
      interior,
    });
    modes.push(interior ? (interior.approach || interior.doorway ? 'doorway' : 'interior') : 'chase');
    if (!interior) ok(!cameraInsideAny(pose.camX, pose.camY, [lootBB], 0.01), 'loot exterior camera stays outside the footprint');
    ok(pose.dist >= 1.05, 'loot camera keeps framing distance');
    if (prev) maxLootJump = Math.max(maxLootJump, Math.hypot(pose.camX - prev.camX, pose.camY - prev.camY));
    prev = pose;
  }
  let switches = 0;
  for (let i = 1; i < modes.length; i++) if (modes[i] !== modes[i - 1]) switches += 1;
  ok(modes.includes('interior'), 'loot enter/exit uses the interior camera');
  ok(switches <= 4, `loot enter/exit does not thrash camera modes (got ${switches})`);
  ok(maxLootJump < 2.4, `loot enter/exit camera stays continuous (max jump ${maxLootJump.toFixed(3)})`);
}

// Layout ranch / barn visuals sit off the collision AABB. The chase lens
// must stay out of those drawn shells, including a wall walk beside them.
{
  const ranch = { cameraOnly: true, shareWhenInside: true, pts: footprintPoly([147.9, -707.9], [16, 24], 13.8) };
  const barn = { cameraOnly: true, shareWhenInside: true, pts: footprintPoly([139.2, -694.9], [20, 18], 17.4) };
  ok(ranch.pts && barn.pts, 'layout visual footprints build camera shells');
  const bbs = [solid, ...wallBoxes, ranch, barn];
  const eastWalk = simulatePath(
    linePath(eastX, spec.body.y0 + 0.45, eastX, spec.body.y1 - 0.45, 0, WALK_STEP),
    bbs,
  );
  ok(maxJump(eastWalk) < 0.72, `1205 east walk beside layout shells has no teleport (max jump ${maxJump(eastWalk).toFixed(3)})`);
  for (const row of eastWalk) {
    ok(!cameraCrossesShell(row.pose.camX, row.pose.camY, row.player.x, row.player.y, [ranch, barn], 0.02),
      '1205 east walk camera stays out of neighbouring layout shells');
    ok(row.pose.dist >= 1.05, '1205 east walk beside layout shells keeps framing distance');
  }

  const ranchWalk = [];
  for (let y = -717.6; y <= -707.2; y += WALK_STEP) ranchWalk.push({ x: 141.52, y, h: 0 });
  const ranchPoses = simulatePath(ranchWalk, [lootBB, ranch, barn]);
  ok(maxJump(ranchPoses) < 1.45, `loot wall walk beside the ranch shell stays bounded (max jump ${maxJump(ranchPoses).toFixed(3)})`);
  let ranchCrossGrace = 0;
  let ranchWasIn = false;
  for (const row of ranchPoses) {
    const playerInRanch = pointInCollider(row.player.x, row.player.y, ranch, 0);
    if (playerInRanch !== ranchWasIn) ranchCrossGrace = 24;
    ranchWasIn = playerInRanch;
    if (ranchCrossGrace > 0) {
      // The lens eases across the ranch shell instead of teleporting.
    } else if (playerInRanch) {
      ok(pointInCollider(row.pose.camX, row.pose.camY, ranch, 0.55),
        'loot camera stays with the rider under the ranch roof');
    } else {
      ok(!pointInCollider(row.pose.camX, row.pose.camY, ranch, 0.02),
        'loot camera stays outside the ranch visual shell');
    }
    if (ranchCrossGrace > 0) ranchCrossGrace -= 1;
    else if (!playerInRanch) {
      ok(cameraHasLos(row.pose.camX, row.pose.camY, row.player.x, row.player.y, [lootBB]),
        'loot wall walk camera keeps line of sight to the rider');
    } else {
      ok(row.pose.dist >= 1.2, 'loot camera under the ranch keeps framing distance');
    }
    ok(row.pose.dist >= 1.05, 'loot wall walk camera never collapses into the near clip');
  }

  const doorSolver = createChaseCameraSolver();
  const doorPlayer = { x: 141.5, y: -712.35, h: Math.PI / 2 };
  let doorPose = null;
  let prevDoor = null;
  let doorJump = 0;
  for (let i = 0; i < 36; i++) {
    doorPose = doorSolver.step(DT, {
      x: doorPlayer.x, y: doorPlayer.y, h: doorPlayer.h, yaw: 0, pitch: 0.12,
      dist: 3.7, camH: 1, look: 0.42, base: 0,
      bbs: [lootBB, ranch, barn],
      interior: {
        camX: 138.8, camY: -712.35, lookX: doorPlayer.x, lookY: doorPlayer.y,
        height: 1.95, lookH: 1.12, doorway: true,
      },
    });
    ok(doorPose.dist >= 1.18, 'loot-door camera keeps framing distance under the ranch');
    ok(!cameraInsideAny(doorPose.camX, doorPose.camY, [lootBB], 0.01),
      'loot-door camera stays outside the loot-house footprint');
    if (prevDoor) doorJump = Math.max(doorJump, Math.hypot(doorPose.camX - prevDoor.camX, doorPose.camY - prevDoor.camY));
    prevDoor = doorPose;
  }
  ok(doorJump < 0.35, `loot-door settle has no camera teleport (max jump ${doorJump.toFixed(3)})`);
  ok(doorPose.camX < doorPlayer.x - 1.4, 'loot-door camera stays behind the walker facing the door');
}

// Drawn 1205 porch and open door stick past the collision body. The lens
// must stay outside that visual shell even when the walker is under the eave.
{
  const visualX1 = Math.max(spec.body.x1, spec.steps.x1) + 0.18;
  const visual = {
    cameraOnly: true,
    pts: [
      [spec.body.x0 - 0.42, spec.body.y0 - 0.55],
      [visualX1, spec.body.y0 - 0.55],
      [visualX1, spec.body.y1 + 0.55],
      [spec.body.x0 - 0.42, spec.body.y1 + 0.55],
    ],
  };
  const doorSwing = {
    cameraOnly: true,
    pts: [
      [spec.body.x1 - 0.05, spec.door_scene[1] - 1.15],
      [spec.body.x1 + 1.83, spec.door_scene[1] - 1.15],
      [spec.body.x1 + 1.83, spec.door_scene[1] + 1.15],
      [spec.body.x1 - 0.05, spec.door_scene[1] + 1.15],
    ],
  };
  const bbs = [solid, ...wallBoxes, visual, doorSwing];
  ok(!playerInsideAny(eastX, spec.door_scene[1] + 2.4, bbs),
    'standing under the 1205 eave is still outdoors for camera occupancy');
  const solver = createChaseCameraSolver();
  let prev = null;
  let maxSpinJump = 0;
  for (let deg = 0; deg <= 360; deg += 5) {
    const pose = solver.step(DT, {
      x: eastX, y: spec.door_scene[1] + 2.4, h: deg * Math.PI / 180, yaw: 0, pitch: 0.12,
      dist: 3.7, camH: 1, look: 0.42, base: 0, bbs, interior: null,
    });
    ok(!pointInCollider(pose.camX, pose.camY, visual, 0.02),
      'back-to-wall spin keeps the lens outside the 1205 porch and open door');
    ok(pose.camX >= visualX1 - 0.02, 'back-to-wall spin camera stays east of the open door swing');
    ok(pose.dist >= 2.05, 'porch spin camera keeps framing distance');
    if (prev) maxSpinJump = Math.max(maxSpinJump, Math.hypot(pose.camX - prev.camX, pose.camY - prev.camY));
    prev = pose;
  }
  ok(maxSpinJump < 0.9, `porch spin has no camera teleport (max jump ${maxSpinJump.toFixed(3)})`);

  const north = solver.step(DT, {
    x: eastX, y: spec.door_scene[1] + 2.4, h: 0, yaw: 0, pitch: 0.12,
    dist: 3.7, camH: 1, look: 0.42, base: 0, bbs, interior: null,
  });
  ok(north.camX >= visualX1 - 0.02, 'facing north beside 1205 keeps the chase lens clear of the door leaf');
  ok(north.dist >= 2.15, 'facing north beside 1205 keeps a framed chase distance');

  const backed = createChaseCameraSolver();
  let backPose = null;
  for (let i = 0; i < 36; i++) {
    backPose = backed.step(DT, {
      x: eastX, y: spec.door_scene[1] + 2.4, h: Math.PI / 2, yaw: 0, pitch: 0.12,
      dist: 3.7, camH: 1, look: 0.42, base: 0, bbs, interior: null,
    });
  }
  ok(backPose.dist >= 2.2, `backed against the open 1205 porch keeps framing distance (got ${backPose.dist.toFixed(2)})`);
  ok(!pointInCollider(backPose.camX, backPose.camY, visual, 0.02),
    'backed-against-porch camera stays outside the 1205 visual shell');
  let backAzErr = backPose.az - Math.PI / 2;
  while (backAzErr > Math.PI) backAzErr -= Math.PI * 2;
  while (backAzErr < -Math.PI) backAzErr += Math.PI * 2;
  ok(Math.abs(backAzErr) < 2.2,
    'backed against the 1205 wall does not flip the chase camera 180 degrees');
}

ok(CAM_WALL_MARGIN_M < 0.3, 'camera wall margin stays inside the walker radius so grazing rays are not born inside the box');
ok(CAM_CLEAR_M > 0.45, 'camera eave clearance stays outside the 1205 roof overhang');

console.log(`PASS close_building_camera (${n} checks)`);
