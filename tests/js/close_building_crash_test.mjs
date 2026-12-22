// Close-to-building crash / camera regressions: run-start snap, polygon
// shells for rotated downtown footprints, finite camera pose, and wall
// grazing on foot and skateboard.
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import {
  createChaseCameraSolver, cameraInsideAny, cameraClearance, cameraHasLos,
  cameraCrossesShell, footprintPoly, pointInCollider, pointInAabb, pointInPoly,
  angDelta, CAM_MIN_DIST_M,
} from '../../web/chase_camera.js';

let n = 0;
const ok = (c, m) => { assert.ok(c, m); n++; };

const game = readFileSync(new URL('../../web/game.js', import.meta.url), 'utf8').replace(/\r\n/g, '\n');
const solverSrc = readFileSync(new URL('../../web/chase_camera.js', import.meta.url), 'utf8').replace(/\r\n/g, '\n');

ok(game.includes('function snapChaseCamera()'), 'run start can snap the chase camera');
ok(/placePlayer\(\);[\s\S]{0,700}snapChaseCamera\(\);/.test(game),
  'startRun snaps the chase camera after the spawn teleport');
ok(game.includes('rebuildCollisionGrid();\n  if (base && typeof base.refreshModels'),
  'rebuildBaseColliders rebuilds the spatial collision grid');
ok(game.includes('buildingOverrides.applyColliders(town);\n      rebuildCollisionGrid();'),
  'override colliders rebuild the spatial grid');
ok(game.includes('if (Array.isArray(pts) && pts.length >= 3) bbs.push({ pts });'),
  'camera shells use building polygons, not rotated AABBs');
ok(game.includes('layoutPlacementsNear(px, py, 28)'),
  'layout camera shells come from a nearby spatial lookup');
ok(game.includes('layoutCamGrid.addBB(bb, p)'),
  'layout camera grid indexes padded footprint boxes, not anchors');
ok(game.includes('bboxDist(shellBB, px, py) > 28'),
  'a far wall of a long building still counts as nearby');
ok(game.includes('pushCameraClearOfAabbs(camX, camY, shellBoxes)'),
  'a clamped chase pose is pushed back out of the wall');
ok(game.includes('cameraOccluderRoots().filter((obj) => obj && obj.isMesh)'),
  'roof rays use nearby paint meshes, not the whole layout group');
ok(game.includes('cameraTreeShells(px, py, 22)'),
  'nearby tree crowns are camera shells so a wall shoulder cannot bury the lens');
ok(game.includes('overgrowth.nearbyLensTrees(px, py, radius)'),
  'overgrowth saplings, snags, and trunks are camera shells at lens height');
ok(game.includes('blocksLos: true') || game.includes('shell.blocksLos = !!blocksLos'),
  'tree trunks block the chase line of sight');
ok(game.includes('cameraTreePoly(t.x, t.y, trunkR)'),
  'line of sight uses the trunk core, not the whole crown');
ok(solverSrc.includes('if (c && c.blocksLos)'),
  'chase LOS treats a crown between camera and rider as blocked');
ok(game.includes('cameraOnly: true'),
  'tree crowns stay camera-only so the rider can stand under them');
ok(game.includes("if ((obj.name || '').includes('ink')) return;"),
  'camera rays skip inverted ink hulls');
ok(game.includes('if (!bb || !Array.isArray(pts) || pts.length < 3) continue;'),
  'pushOut skips stale spatial-grid indices');
ok(solverSrc.includes('function finitePose()') && solverSrc.includes('holdLastPose'),
  'chase solver keeps the last finite pose');
ok(game.includes('camOccluderDirty = true'),
  'camera occluder roots rebuild once per frame');
ok(Number.isFinite(angDelta(Infinity, 0)) && angDelta(Infinity, 0) === 0,
  'infinite heading wrap stays finite');
ok(Math.abs(angDelta(Math.PI * 3, 0) - Math.PI) < 1e-9
    || Math.abs(angDelta(Math.PI * 3, 0) + Math.PI) < 1e-9,
  'heading wrap still lands in [-pi, pi]');

// Downtown self-storage osm/way/642669183: rotated 32x12 shell. The AABB
// covers yard corners the polygon does not, which used to bury the lens.
const downtownPts = [
  [2240.8, -3065.5], [2241.1, -3061], [2241.5, -3056.4], [2267.6, -3058.3],
  [2270, -3058.5], [2271.8, -3058.6], [2271.2, -3067.8], [2270, -3067.7],
  [2246.8, -3066],
];
const downtownBB = [2240.8, 2271.8, -3067.8, -3056.4];
const downtownPoly = { pts: downtownPts };
const yardCorner = { x: 2241.0, y: -3057.0 };
ok(pointInAabb(yardCorner.x, yardCorner.y, downtownBB),
  'rotated downtown AABB covers the yard corner');
ok(!pointInPoly(yardCorner.x, yardCorner.y, downtownPts),
  'the same yard corner sits outside the real downtown footprint');
ok(!pointInCollider(yardCorner.x, yardCorner.y, downtownPoly, 0),
  'polygon camera shell does not treat the yard corner as indoors');
ok(pointInCollider(yardCorner.x, yardCorner.y, downtownBB, 0),
  'AABB camera shell would treat the yard corner as indoors');

const DT = 1 / 60;
const WALK_STEP = 2.1 * DT;
const SKATE_STEP = 8 * DT;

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

function simulate(points, bbs, dist = 3.7) {
  const solver = createChaseCameraSolver();
  const poses = [];
  for (const p of points) {
    poses.push(solver.step(DT, {
      x: p.x, y: p.y, h: p.h, yaw: 0, pitch: 0.12,
      dist, camH: 1, look: 0.42, base: 0, bbs, interior: null,
    }));
  }
  return poses;
}

function assertSafe(poses, bbs, label, jumpLimit) {
  ok(poses.length > 4, `${label} records a path`);
  let worst = 0;
  for (let i = 1; i < poses.length; i++) {
    worst = Math.max(worst, Math.hypot(poses[i].camX - poses[i - 1].camX, poses[i].camY - poses[i - 1].camY));
  }
  ok(worst < jumpLimit, `${label} has no camera teleport (max jump ${worst.toFixed(3)})`);
  for (const pose of poses) {
    ok([pose.camX, pose.camY, pose.camH, pose.lookX, pose.lookY, pose.dist].every(Number.isFinite),
      `${label} camera stays finite`);
    ok(!cameraInsideAny(pose.camX, pose.camY, bbs, 0.01), `${label} camera stays outside the shell`);
    ok(pose.dist >= 1.05, `${label} camera never collapses into the near clip`);
  }
}

// Stand in the AABB corner, outside the polygon, and orbit the look.
{
  const solver = createChaseCameraSolver();
  const bbs = [downtownPoly];
  let prev = null;
  let maxJump = 0;
  for (let deg = 0; deg <= 360; deg += 10) {
    const pose = solver.step(DT, {
      x: 2256.3, y: -3068.55, h: deg * Math.PI / 180, yaw: 0, pitch: 0.12,
      dist: 3.7, camH: 1, look: 0.42, base: 0, bbs, interior: null,
    });
    ok(Number.isFinite(pose.camX) && Number.isFinite(pose.camY),
      'downtown wall spin stays finite');
    ok(!cameraInsideAny(pose.camX, pose.camY, bbs, 0.01),
      'downtown wall spin camera stays outside the storefront');
    ok(pose.dist >= CAM_MIN_DIST_M - 0.12, 'downtown wall spin keeps framing distance');
    if (prev) maxJump = Math.max(maxJump, Math.hypot(pose.camX - prev.camX, pose.camY - prev.camY));
    prev = pose;
  }
  ok(maxJump < 0.95, `downtown wall spin has no camera teleport (max jump ${maxJump.toFixed(3)})`);
}

const southY = -3068.55;
const walkSouth = simulate(
  linePath(2246.5, southY, 2268.5, southY, Math.PI / 2, WALK_STEP),
  [downtownPoly],
);
assertSafe(walkSouth, [downtownPoly], 'walk east along downtown south wall', 0.78);

const skateSouth = simulate(
  linePath(2246.5, southY, 2268.5, southY, Math.PI / 2, SKATE_STEP),
  [downtownPoly],
  4.2,
);
assertSafe(skateSouth, [downtownPoly], 'skate east along downtown south wall', 0.95);

// Ranch / loot house shell, walk the corner, then a doorway-width gap.
const ranch = footprintPoly([147.9, -710.4], [12, 9], 8, 0);
ok(ranch && ranch.length === 4, 'ranch footprint builds a camera shell');
const ranchBoxes = [{ pts: ranch }];
const ranchWalk = [];
ranchWalk.push(...linePath(147.9, -716.2, 154.6, -716.2, Math.PI / 2, WALK_STEP));
ranchWalk.push(...linePath(154.6, -716.2, 154.6, -705.0, 0, WALK_STEP));
assertSafe(simulate(ranchWalk, ranchBoxes), ranchBoxes, 'walk the ranch south-east corner', 0.82);

const ranchSkate = simulate(
  linePath(147.9, -716.2, 154.6, -716.2, Math.PI / 2, SKATE_STEP),
  ranchBoxes,
  4.2,
);
assertSafe(ranchSkate, ranchBoxes, 'skate along the ranch south wall', 0.95);

// NaN / Inf input must not poison the solver.
{
  const solver = createChaseCameraSolver();
  const first = solver.step(DT, {
    x: 10, y: 4, h: 0, yaw: 0, pitch: 0.12,
    dist: 3.7, camH: 1, look: 0.42, base: 0, bbs: [downtownPoly], interior: null,
  });
  const bad = solver.step(DT, {
    x: NaN, y: Infinity, h: 0, yaw: 0, pitch: 0.12,
    dist: 3.7, camH: 1, look: 0.42, base: 0, bbs: [downtownPoly], interior: null,
  });
  ok([bad.camX, bad.camY, bad.camH, bad.lookX, bad.lookY, bad.dist].every(Number.isFinite),
    'NaN player pose keeps the last finite camera');
  ok(Math.hypot(bad.camX - first.camX, bad.camY - first.camY) < 0.05,
    'NaN player pose holds the previous camera');
  const recovered = solver.step(DT, {
    x: 10.1, y: 4, h: 0, yaw: 0, pitch: 0.12,
    dist: 3.7, camH: 1, look: 0.42, base: 0, bbs: [downtownPoly], interior: null,
  });
  ok([recovered.camX, recovered.camY, recovered.dist].every(Number.isFinite),
    'solver recovers after a NaN frame');
}

// osm/way/808828455 garage-shed is 22 x 184 m. A walker at the far wall is
// ~90 m from the anchor, so an anchor-radius lookup dropped the shell.
{
  const shed = footprintPoly([127.9, -1241.6], [22, 184], 79.8, 1.85);
  ok(shed && shed.length === 4, 'long shed footprint builds a camera shell');
  let minx = Infinity, maxx = -Infinity, miny = Infinity, maxy = -Infinity;
  for (const [x, y] of shed) {
    minx = Math.min(minx, x); maxx = Math.max(maxx, x);
    miny = Math.min(miny, y); maxy = Math.max(maxy, y);
  }
  const wall = { x: (shed[0][0] + shed[1][0]) / 2, y: (shed[0][1] + shed[1][1]) / 2 };
  const anchorDist = Math.hypot(wall.x - 127.9, wall.y + 1241.6);
  ok(anchorDist > 28, `far shed wall is ${anchorDist.toFixed(1)} m from the anchor`);
  const bbDist = Math.hypot(
    Math.max(minx - wall.x, 0, wall.x - maxx),
    Math.max(miny - wall.y, 0, wall.y - maxy),
  );
  ok(bbDist <= 28, 'footprint-box lookup still finds the far shed wall');
}

ok(cameraClearance(2256.3, -3068.55, [downtownPoly]) > 0.4,
  'south-wall stand stays outside the downtown polygon');
ok(cameraHasLos(2256.3, -3074.2, 2256.3, -3068.55, [downtownPoly]),
  'chase boom behind the downtown south wall keeps line of sight');
ok(!cameraCrossesShell(2256.3, -3074.2, 2256.3, -3068.55, [downtownPoly], 0.02),
  'chase boom behind the downtown south wall does not cross the shell');

// A sapling crown between the lens and the rider used to fill the phone
// view at the downtown storefront. The shell stays camera-only so the
// walker can pass through, but the boom must not look through it.
{
  const crown = [];
  for (let i = 0; i < 8; i++) {
    const a = (i / 8) * Math.PI * 2;
    crown.push([2263.04 + Math.cos(a) * 1.7, -2707.6 + Math.sin(a) * 1.7]);
  }
  const sapling = { pts: crown, cameraOnly: true, blocksLos: true };
  ok(!cameraHasLos(2265.62, -2708.57, 2259.2, -2709.12, [sapling]),
    'a sapling crown between camera and rider blocks line of sight');
  ok(cameraHasLos(2265.62, -2712.4, 2259.2, -2709.12, [sapling]),
    'a boom that clears the sapling keeps line of sight');
  const porch = { cameraOnly: true, pts: [[10, 0], [12, 0], [12, 2], [10, 2]] };
  ok(cameraHasLos(8, 1, 14, 1, [porch]),
    'a porch overhang still does not break yard line of sight');
  const solver = createChaseCameraSolver();
  let pose = null;
  for (let i = 0; i < 24; i++) {
    pose = solver.step(DT, {
      x: 2259.2, y: -2709.12, h: 0, yaw: 0, pitch: 0.12,
      dist: 3.7, camH: 1, look: 0.42, base: 0, bbs: [sapling], interior: null,
    });
  }
  ok(pose && !cameraInsideAny(pose.camX, pose.camY, [sapling], 0.01),
    'chase camera stays outside the storefront sapling crown');
  ok(pose && cameraHasLos(pose.camX, pose.camY, 2259.2, -2709.12, [sapling]),
    'chase camera shoulders until the rider is visible past the sapling');
  // Ranch walker stands inside the sapling crown, 1.7 m from the trunk.
  // The crown must not waive line of sight through that trunk.
  const ranchCrown = [];
  const ranchTrunk = [];
  for (let i = 0; i < 8; i++) {
    const a = (i / 8) * Math.PI * 2;
    ranchCrown.push([148.34 + Math.cos(a) * 2.5, -728.63 + Math.sin(a) * 2.5]);
    ranchTrunk.push([148.34 + Math.cos(a) * 0.5, -728.63 + Math.sin(a) * 0.5]);
  }
  const ranchShells = [
    { pts: ranchCrown, cameraOnly: true },
    { pts: ranchTrunk, cameraOnly: true, blocksLos: true },
  ];
  ok(!cameraHasLos(149.69, -733.2, 147.9, -726.98, ranchShells),
    'a ranch sapling trunk on the boom hides the rider');
  const ranchSolver = createChaseCameraSolver();
  let ranchPose = null;
  for (let i = 0; i < 30; i++) {
    ranchPose = ranchSolver.step(DT, {
      x: 147.9, y: -726.98, h: 0, yaw: 0, pitch: 0.12,
      dist: 3.7, camH: 1, look: 0.42, base: 0, bbs: ranchShells, interior: null,
    });
  }
  ok(ranchPose && !cameraInsideAny(ranchPose.camX, ranchPose.camY, ranchShells, 0.01),
    'ranch chase camera stays outside the sapling crown');
  ok(ranchPose && cameraHasLos(ranchPose.camX, ranchPose.camY, 147.9, -726.98, ranchShells),
    'ranch chase camera shoulders off the sapling trunk');
}

console.log(`PASS close_building_crash (${n} checks)`);
