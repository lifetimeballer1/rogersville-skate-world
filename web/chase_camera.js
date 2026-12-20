// Collision-aware third-person camera boom.
// Pure helpers (no THREE, no DOM) so Node tests can walk a rider along walls
// and assert the lens never teleports, clips, or sits inside a footprint.
// Optional juice: pass `input.juice` (a createGameJuice / camera impulse) to
// apply a clamped kick after the collision-safe pose. Solver state stays
// unshaken so the next frame still starts from the legal boom.

import { applyChaseJuice } from './game_juice.js';

export const CAM_WALL_MARGIN_M = 0.22;
// Roof eaves on 1205 stick ~0.35 m past the wall. Keep the lens outside that
// shell so a close wall walk does not bury the camera in the facade.
export const CAM_CLEAR_M = 0.95;
export const CAM_SHELL_CLEAR_M = 0.32;
export const CAM_MIN_DIST_M = 1.18;
export const CAM_SHOULDER_MAX_DEG = 110;
export const CAM_PULL_IN_K = 16;
export const CAM_EASE_OUT_K = 5.4;
export const CAM_AZIMUTH_K = 8.2;
export const CAM_INTERIOR_K = 10;

export function clamp(v, a, b) {
  return Math.max(a, Math.min(b, v));
}

export function lerp(a, b, t) {
  return a + (b - a) * t;
}

export function angDelta(a, b) {
  if (!Number.isFinite(a) || !Number.isFinite(b)) return 0;
  let d = a - b;
  // Infinity used to spin this wrap forever and freeze the frame loop.
  d = ((d + Math.PI) % (Math.PI * 2) + Math.PI * 2) % (Math.PI * 2) - Math.PI;
  return d;
}

export function lerpAngle(a, b, t) {
  return a + angDelta(b, a) * t;
}

export function pointInAabb(x, y, bb, pad = 0) {
  return !!(bb && x >= bb[0] - pad && x <= bb[1] + pad && y >= bb[2] - pad && y <= bb[3] + pad);
}

export function colliderPoly(c) {
  if (!c) return null;
  if (Array.isArray(c) && c.pts) return c.pts;
  if (c.pts && Array.isArray(c.pts)) return c.pts;
  if (Array.isArray(c) && c.length >= 4 && typeof c[0] === 'number') {
    return [[c[0], c[2]], [c[1], c[2]], [c[1], c[3]], [c[0], c[3]]];
  }
  if (Array.isArray(c) && Array.isArray(c[0])) return c;
  return null;
}

export function footprintPoly(anchor, footprint, yawDeg = 0, pad = 0) {
  if (!Array.isArray(anchor) || !Array.isArray(footprint)) return null;
  const cx = Number(anchor[0]), cy = Number(anchor[1]);
  const grow = Number.isFinite(pad) ? Math.max(0, pad) : 0;
  const hw = Number(footprint[0]) / 2 + grow, hd = Number(footprint[1]) / 2 + grow;
  if (![cx, cy, hw, hd].every(Number.isFinite) || hw < 0.4 || hd < 0.4) return null;
  const yaw = (Number(yawDeg) || 0) * Math.PI / 180;
  const c = Math.cos(yaw), s = Math.sin(yaw);
  return [[-hw, -hd], [hw, -hd], [hw, hd], [-hw, hd]].map(([lx, ly]) => [
    cx + lx * c - ly * s,
    cy + lx * s + ly * c,
  ]);
}

export function pointInPoly(x, y, pts, pad = 0) {
  if (!Array.isArray(pts) || pts.length < 3) return false;
  let inside = false;
  for (let i = 0, j = pts.length - 1; i < pts.length; j = i++) {
    const xi = pts[i][0], yi = pts[i][1], xj = pts[j][0], yj = pts[j][1];
    if (((yi > y) !== (yj > y)) && (x < (xj - xi) * (y - yi) / ((yj - yi) || 1e-15) + xi)) {
      inside = !inside;
    }
  }
  if (inside) return true;
  if (pad === 0) return false;
  return distPointPoly(x, y, pts) <= Math.abs(pad);
}

export function pointInCollider(x, y, c, pad = 0) {
  if (!c) return false;
  if (Array.isArray(c) && c.length >= 4 && typeof c[0] === 'number' && !c.pts) {
    return pointInAabb(x, y, c, pad);
  }
  return pointInPoly(x, y, colliderPoly(c), pad);
}

function closestOnSegment(px, py, ax, ay, bx, by) {
  const dx = bx - ax, dy = by - ay;
  const len2 = dx * dx + dy * dy;
  const t = len2 < 1e-12 ? 0 : clamp(((px - ax) * dx + (py - ay) * dy) / len2, 0, 1);
  return { x: ax + dx * t, y: ay + dy * t, t };
}

export function distPointPoly(x, y, pts) {
  if (!Array.isArray(pts) || pts.length < 2) return Infinity;
  if (pointInPoly(x, y, pts, 0)) return 0;
  let best = Infinity;
  for (let i = 0, j = pts.length - 1; i < pts.length; j = i++) {
    const q = closestOnSegment(x, y, pts[j][0], pts[j][1], pts[i][0], pts[i][1]);
    const d = Math.hypot(x - q.x, y - q.y);
    if (d < best) best = d;
  }
  return best;
}

export function cameraInsideAny(x, y, bbs, pad = 0) {
  if (!Array.isArray(bbs)) return false;
  for (let i = 0; i < bbs.length; i++) {
    if (pointInCollider(x, y, bbs[i], pad)) return true;
  }
  return false;
}

// Visual overhangs (porch, open door, eaves) block the lens, but a walker
// standing under them is still outside the room.
export function playerInsideAny(x, y, bbs, pad = 0) {
  if (!Array.isArray(bbs)) return false;
  for (let i = 0; i < bbs.length; i++) {
    const c = bbs[i];
    if (c && c.cameraOnly && !c.shareWhenInside) continue;
    if (pointInCollider(x, y, c, pad)) return true;
  }
  return false;
}

function playerInCollider(x, y, c, pad = 0) {
  // Porch / door overhangs block the lens, but a walker under them is still
  // outdoors. A layout shell the walker is standing inside is different: the
  // drawn walls hide them unless the lens stays in that same volume.
  if (c && c.cameraOnly && !c.shareWhenInside) return false;
  return pointInCollider(x, y, c, pad);
}

export function cameraCrossesShell(camX, camY, px, py, bbs, pad = 0.02) {
  if (!Array.isArray(bbs)) return false;
  for (let i = 0; i < bbs.length; i++) {
    const camIn = pointInCollider(camX, camY, bbs[i], pad);
    const playerIn = playerInCollider(px, py, bbs[i], 0);
    if (camIn !== playerIn) return true;
  }
  return false;
}

// First hit of a ray against an AABB expanded by `margin`. Returns Infinity
// when the ray misses, 0 when the origin is already inside the expanded box.
function slabRange(ox, dx, min, max) {
  if (Math.abs(dx) < 1e-9) {
    if (ox < min || ox > max) return null;
    return [-Infinity, Infinity];
  }
  let ta = (min - ox) / dx, tb = (max - ox) / dx;
  if (ta > tb) { const t = ta; ta = tb; tb = t; }
  return [ta, tb];
}

export function rayAabbT(ox, oy, dx, dy, bb, margin = 0) {
  if (!bb) return Infinity;
  const minx = bb[0] - margin, maxx = bb[1] + margin;
  const miny = bb[2] - margin, maxy = bb[3] + margin;
  const insideSolid = ox >= bb[0] && ox <= bb[1] && oy >= bb[2] && oy <= bb[3];
  if (insideSolid) return 0;
  const insideMargin = ox >= minx && ox <= maxx && oy >= miny && oy <= maxy;
  const xr = slabRange(ox, dx, minx, maxx);
  const yr = slabRange(oy, dy, miny, maxy);
  if (!xr || !yr) return Infinity;
  const t0 = Math.max(0, xr[0], yr[0]);
  const t1 = Math.min(xr[1], yr[1]);
  if (t0 > t1) return Infinity;
  if (insideMargin) {
    // Walker standing in the camera margin is still outside the wall. Only
    // block rays that travel into the solid box; outbound / parallel rays miss.
    const solidX = slabRange(ox, dx, bb[0], bb[1]);
    const solidY = slabRange(oy, dy, bb[2], bb[3]);
    if (!solidX || !solidY) return Infinity;
    const s0 = Math.max(0, solidX[0], solidY[0]);
    const s1 = Math.min(solidX[1], solidY[1]);
    if (s0 > s1) return Infinity;
    return s0;
  }
  return t0;
}

function raySegmentT(ox, oy, dx, dy, ax, ay, bx, by) {
  const ex = bx - ax, ey = by - ay;
  const den = dx * ey - dy * ex;
  if (Math.abs(den) < 1e-10) return Infinity;
  const t = ((ax - ox) * ey - (ay - oy) * ex) / den;
  const u = ((ax - ox) * dy - (ay - oy) * dx) / den;
  if (t < 0 || u < -1e-6 || u > 1 + 1e-6) return Infinity;
  return t;
}

export function rayPolyT(ox, oy, dx, dy, pts, margin = 0) {
  if (!Array.isArray(pts) || pts.length < 3) return Infinity;
  if (pointInPoly(ox, oy, pts, 0)) return 0;
  let hitT = Infinity;
  for (let i = 0, j = pts.length - 1; i < pts.length; j = i++) {
    const t = raySegmentT(ox, oy, dx, dy, pts[j][0], pts[j][1], pts[i][0], pts[i][1]);
    if (t < hitT) hitT = t;
  }
  if (margin > 0 && distPointPoly(ox, oy, pts) <= margin) {
    // Origin sits in the margin ring. Only block rays that travel inward.
    const here = distPointPoly(ox, oy, pts);
    const probe = distPointPoly(ox + dx * 0.08, oy + dy * 0.08, pts);
    if (probe + 1e-4 < here) return 0;
    if (hitT < 0.08) return hitT;
    return hitT;
  }
  if (margin > 0 && hitT < Infinity) return Math.max(0, hitT - margin);
  return hitT;
}

export function rayColliderT(ox, oy, dx, dy, c, margin = 0) {
  if (!c) return Infinity;
  if (Array.isArray(c) && c.length >= 4 && typeof c[0] === 'number' && !c.pts) {
    return rayAabbT(ox, oy, dx, dy, c, margin);
  }
  return rayPolyT(ox, oy, dx, dy, colliderPoly(c), margin);
}

export function rayBuildingsT(ox, oy, dx, dy, maxT, bbs, margin = CAM_WALL_MARGIN_M, skipOriginInside = false) {
  let hitT = Infinity;
  if (!Array.isArray(bbs)) return hitT;
  for (let i = 0; i < bbs.length; i++) {
    const c = bbs[i];
    if (!c) continue;
    if (c && c.cameraOnly && pointInCollider(ox, oy, c, 0)) {
      // Walker is under a porch, open door, or layout eave. The overhang
      // must not shorten the boom to the shell edge: that jams the lens
      // into the rider. The final camera pose is pushed outside afterwards.
      continue;
    }
    if (skipOriginInside && playerInCollider(ox, oy, c, 0)) {
      // Player is inside this shell. A boom may stay inside with them, but
      // it cannot leave through the wall.
      const ex = ox + dx * maxT, ey = oy + dy * maxT;
      if (!pointInCollider(ex, ey, c, 0)) {
        let lo = 0, hi = maxT;
        for (let n = 0; n < 14; n++) {
          const mid = (lo + hi) / 2;
          if (pointInCollider(ox + dx * mid, oy + dy * mid, c, 0)) lo = mid;
          else hi = mid;
        }
        if (lo < hitT) hitT = lo;
      }
      continue;
    }
    const t = rayColliderT(ox, oy, dx, dy, c, margin);
    if (t < hitT) hitT = t;
  }
  return hitT > maxT ? Infinity : hitT;
}

export function distPointAabb(x, y, bb) {
  if (!bb) return Infinity;
  const qx = clamp(x, bb[0], bb[1]);
  const qy = clamp(y, bb[2], bb[3]);
  if (x >= bb[0] && x <= bb[1] && y >= bb[2] && y <= bb[3]) return 0;
  return Math.hypot(x - qx, y - qy);
}

export function distPointCollider(x, y, c) {
  if (!c) return Infinity;
  if (Array.isArray(c) && c.length >= 4 && typeof c[0] === 'number' && !c.pts) {
    return distPointAabb(x, y, c);
  }
  return distPointPoly(x, y, colliderPoly(c));
}

export function cameraClearance(x, y, bbs) {
  let best = Infinity;
  if (!Array.isArray(bbs)) return best;
  for (let i = 0; i < bbs.length; i++) {
    const d = distPointCollider(x, y, bbs[i]);
    if (d < best) best = d;
  }
  return best;
}

function closestPointOnCollider(x, y, c) {
  if (Array.isArray(c) && c.length >= 4 && typeof c[0] === 'number' && !c.pts) {
    return { x: clamp(x, c[0], c[1]), y: clamp(y, c[2], c[3]) };
  }
  const pts = colliderPoly(c);
  if (!pts) return { x, y };
  let best = { x: pts[0][0], y: pts[0][1], d: Infinity };
  for (let i = 0, j = pts.length - 1; i < pts.length; j = i++) {
    const q = closestOnSegment(x, y, pts[j][0], pts[j][1], pts[i][0], pts[i][1]);
    const d = Math.hypot(x - q.x, y - q.y);
    if (d < best.d) best = { x: q.x, y: q.y, d };
  }
  return best;
}

export function nearestWallOutward(px, py, bbs) {
  let best = null;
  if (!Array.isArray(bbs)) return null;
  for (let i = 0; i < bbs.length; i++) {
    const c = bbs[i];
    if (!c) continue;
    if (playerInCollider(px, py, c, 0)) continue;
    const q = closestPointOnCollider(px, py, c);
    const dx = px - q.x, dy = py - q.y;
    const d = Math.hypot(dx, dy);
    if (d < 1e-5) continue;
    if (!best || d < best.d) best = { d, nx: dx / d, ny: dy / d };
  }
  return best;
}

export function playerSharesVolume(px, py, camX, camY, bbs) {
  if (!Array.isArray(bbs)) return false;
  for (let i = 0; i < bbs.length; i++) {
    if (playerInCollider(px, py, bbs[i], 0) && pointInCollider(camX, camY, bbs[i], 0.02)) {
      return true;
    }
  }
  return false;
}

export function cameraHasLos(camX, camY, px, py, bbs, ignoreEnd = 0.45) {
  const dx = px - camX, dy = py - camY;
  const dist = Math.hypot(dx, dy);
  if (dist < 1e-4) return false;
  if (!Array.isArray(bbs)) return true;
  for (let i = 0; i < bbs.length; i++) {
    const c = bbs[i];
    if (!c) continue;
    // Tree crowns keep the lens out and also hide the rider. A porch
    // overhang is camera-only too, but a walker under it stays visible
    // from the yard, so only shells marked blocksLos break the boom.
    if (c && c.blocksLos) {
      if (pointInCollider(camX, camY, c, 0)) return false;
      // The rider can walk through a crown. An exterior lens may still
      // frame them; the camera itself must stay outside the foliage.
      if (pointInCollider(px, py, c, 0)) continue;
      const treeHit = rayColliderT(camX, camY, dx / dist, dy / dist, c, 0);
      if (treeHit < dist - ignoreEnd) return false;
      continue;
    }
    // Overhang shells keep the lens out, but a walker under the eave is
    // still visible from the yard. 3D rescue handles the real door and roof.
    if (c && c.cameraOnly && !c.shareWhenInside) continue;
    const camIn = pointInCollider(camX, camY, c, 0);
    const playerIn = playerInCollider(px, py, c, 0);
    if (camIn && playerIn) continue;
    if (camIn !== playerIn) return false;
    const hitT = rayColliderT(camX, camY, dx / dist, dy / dist, c, 0);
    if (hitT < dist - ignoreEnd) return false;
  }
  return true;
}

export function pushCameraOutOfAabbs(x, y, bbs, margin = CAM_WALL_MARGIN_M) {
  let cx = x, cy = y;
  if (!Array.isArray(bbs)) return { x: cx, y: cy };
  for (let n = 0; n < 4; n++) {
    let moved = false;
    for (let i = 0; i < bbs.length; i++) {
      const c = bbs[i];
      if (!c) continue;
      if (Array.isArray(c) && c.length >= 4 && typeof c[0] === 'number' && !c.pts) {
        if (!pointInAabb(cx, cy, c, margin)) continue;
        const left = Math.abs(cx - (c[0] - margin));
        const right = Math.abs((c[1] + margin) - cx);
        const down = Math.abs(cy - (c[2] - margin));
        const up = Math.abs((c[3] + margin) - cy);
        const best = Math.min(left, right, down, up);
        if (best === left) cx = c[0] - margin;
        else if (best === right) cx = c[1] + margin;
        else if (best === down) cy = c[2] - margin;
        else cy = c[3] + margin;
        moved = true;
        continue;
      }
      if (!pointInCollider(cx, cy, c, margin)) continue;
      const q = closestPointOnCollider(cx, cy, c);
      let dx = cx - q.x, dy = cy - q.y;
      let d = Math.hypot(dx, dy);
      if (d < 1e-5) {
        const pts = colliderPoly(c);
        let sx = 0, sy = 0;
        for (const p of pts) { sx += p[0]; sy += p[1]; }
        dx = cx - sx / pts.length;
        dy = cy - sy / pts.length;
        d = Math.hypot(dx, dy) || 1;
      }
      const inv = 1 / (d || 1);
      cx = q.x + dx * inv * Math.max(margin, 0.04);
      cy = q.y + dy * inv * Math.max(margin, 0.04);
      moved = true;
    }
    if (!moved) break;
  }
  return { x: cx, y: cy };
}

// Keep the lens outside the visual shell, including roof eaves. A walker can
// stand closer to a wall than this; the camera steps outward instead of
// scraping the facade.
export function pushCameraClearOfAabbs(x, y, bbs, clearance = CAM_CLEAR_M) {
  let cx = x, cy = y;
  const solid = pushCameraOutOfAabbs(cx, cy, bbs, 0.04);
  cx = solid.x;
  cy = solid.y;
  if (!Array.isArray(bbs)) return { x: cx, y: cy };
  for (let n = 0; n < 6; n++) {
    let moved = false;
    for (let i = 0; i < bbs.length; i++) {
      const c = bbs[i];
      if (!c) continue;
      if (pointInCollider(cx, cy, c, 0)) {
        const out = pushCameraOutOfAabbs(cx, cy, [c], 0.04);
        cx = out.x;
        cy = out.y;
      }
      const q = closestPointOnCollider(cx, cy, c);
      let dx = cx - q.x, dy = cy - q.y;
      let d = Math.hypot(dx, dy);
      if (d < 1e-5) {
        dx = 1; dy = 0; d = 0;
      }
      const need = (Array.isArray(c) && c.length >= 4 && typeof c[0] === 'number' && !c.pts)
        ? clearance
        : Math.min(clearance, CAM_SHELL_CLEAR_M);
      if (d + 1e-6 < need) {
        const inv = 1 / (Math.hypot(dx, dy) || 1);
        cx = q.x + dx * inv * need;
        cy = q.y + dy * inv * need;
        moved = true;
      }
    }
    if (!moved) break;
  }
  const again = pushCameraOutOfAabbs(cx, cy, bbs, 0.04);
  return { x: again.x, y: again.y };
}

export function sweepBoom(px, py, camX, camY, bbs, margin = CAM_WALL_MARGIN_M) {
  const dx = camX - px, dy = camY - py;
  const dist = Math.hypot(dx, dy);
  if (dist < 1e-6) return { x: camX, y: camY, dist: 0, hit: false };
  const ux = dx / dist, uy = dy / dist;
  const hitT = rayBuildingsT(px, py, ux, uy, dist, bbs, margin, true);
  if (hitT === Infinity) return { x: camX, y: camY, dist, hit: false };
  const pull = Math.max(0, hitT);
  return { x: px + ux * pull, y: py + uy * pull, dist: pull, hit: true };
}

function boomAt(px, py, az, dist) {
  return {
    x: px - Math.sin(az) * dist,
    y: py - Math.cos(az) * dist,
    az,
    dist,
  };
}

function clearDistance(px, py, az, wantDist, bbs, margin) {
  const probe = boomAt(px, py, az, wantDist);
  const swept = sweepBoom(px, py, probe.x, probe.y, bbs, margin);
  if (!swept.hit && !cameraCrossesShell(swept.x, swept.y, px, py, bbs, margin * 0.35)) {
    return { ...swept, az, clear: true };
  }
  return { ...swept, az, clear: false };
}

// Pick a boom that stays outside buildings. Prefer the desired heading; if
// that jams into a wall, slide to a shoulder rather than collapsing into the
// rider or flipping through the building.
export function resolveBoom(px, py, desiredAz, wantDist, bbs, opts = {}) {
  const margin = Number.isFinite(opts.margin) ? opts.margin : CAM_WALL_MARGIN_M;
  const minDist = Number.isFinite(opts.minDist) ? opts.minDist : CAM_MIN_DIST_M;
  const prevAz = Number.isFinite(opts.prevAz) ? opts.prevAz : desiredAz;
  const maxShoulder = (Number.isFinite(opts.maxShoulderDeg) ? opts.maxShoulderDeg : CAM_SHOULDER_MAX_DEG) * Math.PI / 180;
  const desired = clearDistance(px, py, desiredAz, wantDist, bbs, margin);
  // If the chase heading is free, keep it and only step the lens off the
  // eave. Shoulder when that heading would bury the camera in a wall.
  if (desired.clear && desired.dist >= minDist - 1e-4
      && !cameraCrossesShell(desired.x, desired.y, px, py, bbs, 0.02)) {
    const cleared = playerSharesVolume(px, py, desired.x, desired.y, bbs)
      ? { x: desired.x, y: desired.y }
      : pushCameraClearOfAabbs(desired.x, desired.y, bbs, CAM_CLEAR_M);
    if (!cameraCrossesShell(cleared.x, cleared.y, px, py, bbs, 0.02)
        && cameraHasLos(cleared.x, cleared.y, px, py, bbs)
        && Math.hypot(cleared.x - px, cleared.y - py) >= minDist - 0.08) {
      return {
        x: cleared.x, y: cleared.y,
        az: Math.atan2(px - cleared.x, py - cleared.y),
        dist: Math.hypot(cleared.x - px, cleared.y - py),
        shoulder: Math.hypot(cleared.x - desired.x, cleared.y - desired.y) > 0.04,
        blocked: Math.hypot(cleared.x - desired.x, cleared.y - desired.y) > 0.04,
      };
    }
  }

  const seed = playerSharesVolume(px, py, desired.x, desired.y, bbs)
    ? { x: desired.x, y: desired.y }
    : pushCameraClearOfAabbs(desired.x, desired.y, bbs, CAM_CLEAR_M);
  let best = {
    x: seed.x, y: seed.y, az: desiredAz,
    dist: Math.hypot(seed.x - px, seed.y - py),
    shoulder: Math.hypot(seed.x - desired.x, seed.y - desired.y) > 0.04,
    blocked: true,
    score: cameraHasLos(seed.x, seed.y, px, py, bbs) ? Math.hypot(seed.x - px, seed.y - py) : -1,
  };

  const consider = (x, y, az, blocked, bias) => {
    const sameVolume = playerSharesVolume(px, py, x, y, bbs);
    const cleared = sameVolume ? { x, y } : pushCameraClearOfAabbs(x, y, bbs, CAM_CLEAR_M);
    if (cameraCrossesShell(cleared.x, cleared.y, px, py, bbs, 0.02)) return;
    const dist = Math.hypot(cleared.x - px, cleared.y - py);
    if (dist < 1.05) return;
    const los = cameraHasLos(cleared.x, cleared.y, px, py, bbs);
    if (!los) return;
    const headingCost = Math.abs(angDelta(az, desiredAz));
    const stickCost = Math.hypot(cleared.x - (opts.prevX ?? cleared.x), cleared.y - (opts.prevY ?? cleared.y));
    const short = Math.max(0, minDist - dist);
    const clear = cameraClearance(cleared.x, cleared.y, bbs);
    const wall = nearestWallOutward(px, py, bbs);
    let openSide = 0;
    if (wall && wall.d < 1.2) {
      const outward = (cleared.x - px) * wall.nx + (cleared.y - py) * wall.ny;
      // A blocked behind-boom should step into open ground, not slide along
      // the facade where the wall fills the phone view.
      if (outward < 0.2 && clear < 1.05) return;
      openSide = outward * 1.35;
    }
    const score = dist * 1.15 - headingCost * 0.35 - stickCost * 0.18 - short * 2.4
      + Math.min(clear, CAM_CLEAR_M) * 0.85 + openSide + bias;
    if (score > best.score) {
      best = {
        x: cleared.x, y: cleared.y, az: Math.atan2(px - cleared.x, py - cleared.y), dist,
        shoulder: Math.abs(angDelta(az, desiredAz)) > 1e-3
          || Math.hypot(cleared.x - x, cleared.y - y) > 0.04,
        blocked: blocked || dist + 1e-4 < wantDist,
        score,
      };
    }
  };

  const tryAz = (az, bias) => {
    const hit = clearDistance(px, py, az, wantDist, bbs, margin);
    consider(hit.x, hit.y, az, !hit.clear || hit.dist + 1e-4 < wantDist, bias);
  };

  // Hold the previous shoulder while it is still a legal exterior pose.
  if (Math.abs(angDelta(prevAz, desiredAz)) > 0.04) tryAz(prevAz, 0.55);

  const shoulderMax = Number.isFinite(opts.maxShoulderDeg) ? opts.maxShoulderDeg : CAM_SHOULDER_MAX_DEG;
  for (let deg = 10; deg <= shoulderMax; deg += 10) {
    tryAz(desiredAz + deg * Math.PI / 180, 0);
    tryAz(desiredAz - deg * Math.PI / 180, 0);
  }

  // Walker inside a visual shell: keep the lens in that same volume so the
  // camera never looks through the wall from outside.
  if (playerInsideAny(px, py, bbs, 0)) {
    for (const dist of [wantDist, Math.max(minDist, 1.7), minDist]) {
      for (let deg = 0; deg < 360; deg += 20) {
        const az = desiredAz + deg * Math.PI / 180;
        const probe = boomAt(px, py, az, dist);
        if (!cameraCrossesShell(probe.x, probe.y, px, py, bbs, 0.02)) {
          consider(probe.x, probe.y, az, true, 1.15);
        }
      }
    }
  }

  // Backed against a wall: shoulder along the open side. A 180° flip puts
  // the lens in front of the rider and is only a last resort below.
  if (!desired.clear || desired.dist < minDist) {
    const wall = nearestWallOutward(px, py, bbs);
    if (wall && wall.d < 1.2) {
      const tx = -wall.ny, ty = wall.nx;
      for (const side of [1, -1]) {
        const sx = px + wall.nx * 0.55 + tx * side * Math.max(minDist, 2.15);
        const sy = py + wall.ny * 0.55 + ty * side * Math.max(minDist, 2.15);
        consider(sx, sy, Math.atan2(px - sx, py - sy), true, 0.7);
      }
    }
  }

  // Slide along the nearest wall so a back-to-wall stand still frames the rider.
  if (best.dist < minDist && Array.isArray(bbs)) {
    for (let i = 0; i < bbs.length; i++) {
      const bb = bbs[i];
      if (!bb) continue;
      const q = closestPointOnCollider(px, py, bb);
      const dx = px - q.x, dy = py - q.y;
      const near = Math.hypot(dx, dy);
      if (near > 1.4) continue;
      const tx = near > 1e-4 ? -dy / near : 1;
      const ty = near > 1e-4 ? dx / near : 0;
      for (const side of [1, -1]) {
        const sx = px + tx * side * minDist;
        const sy = py + ty * side * minDist;
        if (cameraCrossesShell(sx, sy, px, py, bbs, margin * 0.5)) continue;
        const az = Math.atan2(px - sx, py - sy);
        consider(sx, sy, az, true, 0.1);
      }
    }
  }

  if (best.dist < minDist) {
    for (let deg = 0; deg < 360; deg += 15) {
      const az = desiredAz + deg * Math.PI / 180;
      for (const dist of [minDist, Math.max(minDist, 1.7), wantDist]) {
        const probe = boomAt(px, py, az, dist);
        consider(probe.x, probe.y, az, true, 0.2);
      }
    }
  }
  // Last resort only: if every shoulder is blocked, a front boom is better
  // than collapsing into the near plane.
  if (best.dist < minDist) tryAz(desiredAz + Math.PI, -1.4);

  const cleared = playerSharesVolume(px, py, best.x, best.y, bbs)
    ? { x: best.x, y: best.y }
    : pushCameraClearOfAabbs(best.x, best.y, bbs, CAM_CLEAR_M);
  if (!cameraCrossesShell(cleared.x, cleared.y, px, py, bbs, 0.02)
      && cameraHasLos(cleared.x, cleared.y, px, py, bbs)) {
    best.x = cleared.x;
    best.y = cleared.y;
    best.dist = Math.hypot(best.x - px, best.y - py);
    best.az = Math.atan2(px - best.x, py - best.y);
  }
  return best;
}

export function chaseHeight(allowedBack, wantBack, pitch, camH, closeLift = 1.15) {
  const closeIn = clamp(1 - allowedBack / Math.max(wantBack, 0.001), 0, 1);
  const up = (1.15 + allowedBack * (0.30 + pitch * 0.55)) * (camH || 1) + closeIn * closeLift;
  return Math.max(0.65, up);
}

export function createChaseCameraSolver() {
  const state = {
    ready: false,
    mode: 'chase',
    camX: 0,
    camY: 0,
    camH: 2,
    lookX: 0,
    lookY: 0,
    lookH: 1,
    az: 0,
    dist: 3.7,
    snapped: false,
    prevPx: 0,
    prevPy: 0,
  };

  function reset() {
    state.ready = false;
    state.mode = 'chase';
    state.snapped = false;
    state.prevPx = 0;
    state.prevPy = 0;
  }

  function finitePose() {
    return [state.camX, state.camY, state.camH, state.lookX, state.lookY, state.lookH, state.az, state.dist]
      .every(Number.isFinite);
  }

  function holdLastPose(px, py) {
    return {
      camX: state.camX,
      camY: state.camY,
      camH: state.camH,
      lookX: state.lookX,
      lookY: state.lookY,
      lookH: state.lookH,
      az: state.az,
      dist: Number.isFinite(px) && Number.isFinite(py)
        ? Math.hypot(state.camX - px, state.camY - py)
        : state.dist,
      allowedBack: state.dist,
      swung: false,
      mode: state.mode,
      snapped: false,
      enteringInterior: false,
      leavingInterior: false,
    };
  }

  function step(dt, input) {
    const px = input && Number.isFinite(input.x) ? input.x : state.prevPx;
    const py = input && Number.isFinite(input.y) ? input.y : state.prevPy;
    if (!input || !Number.isFinite(input.x) || !Number.isFinite(input.y)) {
      if (state.ready && finitePose()) return holdLastPose(px, py);
      input = input || {};
    }
    const heading = Number.isFinite(input.h) ? input.h : 0;
    const yaw = Number.isFinite(input.yaw) ? input.yaw : 0;
    const pitch = Number.isFinite(input.pitch) ? input.pitch : 0.12;
    const wantDist = Math.max(0.4, Number(input.dist) || 3.7);
    const wantBack = wantDist * (1 - pitch * 0.3);
    const bbs = Array.isArray(input.bbs) ? input.bbs : [];
    const interior = input.interior || null;
    const roofCam = !!input.roofCam;
    const base = Number(input.base) || 0;
    const lookAhead = Number.isFinite(input.look) ? input.look : 1.05;
    const camH = Number.isFinite(input.camH) ? input.camH : 1;
    const shoulderIn = Number.isFinite(input.shoulder) ? input.shoulder : 0;
    const nextMode = interior ? (interior.doorway ? 'doorway' : 'interior') : 'chase';
    const prevMode = state.mode;
    state.snapped = false;

    let wantX, wantY, wantCamH, wantLookX, wantLookY, wantLookH, wantAz, allowedBack, swung;

    if (interior) {
      wantX = interior.camX;
      wantY = interior.camY;
      wantCamH = base + (interior.height || 1.82);
      wantLookX = interior.lookX;
      wantLookY = interior.lookY;
      wantLookH = base + (interior.lookH || 1.12);
      wantAz = Math.atan2(px - wantX, py - wantY);
      allowedBack = Math.hypot(wantX - px, wantY - py);
      swung = false;
    } else {
      const desiredAz = heading + yaw;
      const boom = roofCam
        ? { ...boomAt(px, py, desiredAz, wantBack), az: desiredAz, dist: wantBack, shoulder: false, blocked: false }
        : resolveBoom(px, py, desiredAz, wantBack, bbs, {
          prevAz: state.ready ? state.az : desiredAz,
          prevX: state.ready ? state.camX : undefined,
          prevY: state.ready ? state.camY : undefined,
        });
      wantX = boom.x;
      wantY = boom.y;
      // Camera B shoulder offset: body sits off-centre so the road ahead
      // stays visible. Scaled down as walls pull the boom in, dropped when
      // the boom swung to an open side or the offset would cross a shell.
      const shoulderAmt = boom.shoulder ? 0
        : shoulderIn * clamp(boom.dist / Math.max(wantBack, 0.001), 0, 1);
      if (shoulderAmt) {
        const rx = Math.cos(boom.az), ry = -Math.sin(boom.az);
        const sx = wantX + rx * shoulderAmt, sy = wantY + ry * shoulderAmt;
        if (!cameraCrossesShell(sx, sy, px, py, bbs, 0.02)) { wantX = sx; wantY = sy; }
      }
      wantAz = boom.az;
      allowedBack = boom.dist;
      swung = !!boom.shoulder;
      wantCamH = base + chaseHeight(allowedBack, wantBack, pitch, camH);
      const wallClear = cameraClearance(wantX, wantY, bbs);
      if (playerSharesVolume(px, py, wantX, wantY, bbs)) {
        // Inside a visual shell with the walker: stay under the ceiling
        // instead of burying the lens in the roof.
        wantCamH = Math.min(wantCamH, base + 1.58);
      } else if (wallClear < 1.35) {
        wantCamH += (1.35 - wallClear) * 0.9;
      }
      const fx = Math.sin(heading), fy = Math.cos(heading);
      const lookOff = swung ? 0 : Math.min(wantDist * 0.42, allowedBack * 0.55);
      const lookShoulder = (boom.shoulder ? 0 : shoulderIn * clamp(allowedBack / Math.max(wantBack, 0.001), 0, 1)) * 0.35;
      wantLookX = px + fx * lookOff + Math.cos(boom.az) * lookShoulder;
      wantLookY = py + fy * lookOff - Math.sin(boom.az) * lookShoulder;
      // Close wall shots look at the rider's chest so the head stays in frame.
      const closeLook = allowedBack < 2.4 ? Math.max(lookAhead, 1.18) : lookAhead;
      wantLookH = base + closeLook;
    }

    const enteringInterior = (nextMode === 'interior' || nextMode === 'doorway')
      && prevMode === 'chase';
    const leavingInterior = nextMode === 'chase'
      && (prevMode === 'interior' || prevMode === 'doorway');
    const jump = state.ready ? Math.hypot(state.camX - wantX, state.camY - wantY) : 0;
    const framePrevX = state.camX, framePrevY = state.camY;

    // Snap only when a real interior crossing would otherwise drag the lens
    // through a wall. Doorway approaches and exterior wall grazing always damp.
    const snapInterior = nextMode === 'interior' && prevMode !== 'interior' && jump > 1.15;
    if (!state.ready || snapInterior) {
      state.camX = wantX;
      state.camY = wantY;
      state.camH = wantCamH;
      state.lookX = wantLookX;
      state.lookY = wantLookY;
      state.lookH = wantLookH;
      state.az = wantAz;
      state.dist = allowedBack;
      state.snapped = !state.ready || snapInterior;
      state.ready = true;
    } else {
      const prevCamX = state.camX, prevCamY = state.camY;
      const pullingIn = allowedBack + 0.02 < state.dist;
      const distK = pullingIn ? CAM_PULL_IN_K : CAM_EASE_OUT_K;
      const posK = interior ? CAM_INTERIOR_K : (pullingIn ? 12 : 7.2);
      state.az = lerpAngle(state.az, wantAz, 1 - Math.exp(-dt * CAM_AZIMUTH_K));
      state.dist = lerp(state.dist, allowedBack, 1 - Math.exp(-dt * distK));
      if (!interior && !roofCam) {
        if (cameraCrossesShell(state.camX, state.camY, px, py, bbs, 0.02)
            || playerInsideAny(px, py, bbs, 0)) {
          const kBoom = 1 - Math.exp(-dt * (state.dist < 1.6 ? 22 : 16));
          state.camX = lerp(state.camX, wantX, kBoom);
          state.camY = lerp(state.camY, wantY, kBoom);
        } else {
          const damped0 = boomAt(px, py, state.az, state.dist);
          const dampShoulder = shoulderIn * clamp(state.dist / Math.max(wantBack, 0.001), 0, 1);
          const damped = { x: damped0.x + Math.cos(state.az) * dampShoulder,
                           y: damped0.y - Math.sin(state.az) * dampShoulder };
          const swept = sweepBoom(px, py, damped.x, damped.y, bbs, CAM_WALL_MARGIN_M);
          const cleared = playerSharesVolume(px, py, swept.x, swept.y, bbs)
            ? { x: swept.x, y: swept.y }
            : pushCameraClearOfAabbs(swept.x, swept.y, bbs, CAM_CLEAR_M);
          state.camX = cleared.x;
          state.camY = cleared.y;
        }
        state.dist = Math.hypot(state.camX - px, state.camY - py);
        if (state.dist < CAM_MIN_DIST_M && state.dist > 1e-4) {
          const scale = CAM_MIN_DIST_M / state.dist;
          const nx = px + (state.camX - px) * scale;
          const ny = py + (state.camY - py) * scale;
          if (!cameraCrossesShell(nx, ny, px, py, bbs, 0.02)) {
            state.camX = nx;
            state.camY = ny;
            state.dist = CAM_MIN_DIST_M;
          }
        }
      } else if (interior) {
        // Orbit the interior lens around the walker so a 180° turn never
        // lerps the camera through the player's head.
        const curAz = Math.atan2(px - state.camX, py - state.camY);
        const curDist = Math.max(0.2, Math.hypot(state.camX - px, state.camY - py));
        const nextAz = lerpAngle(curAz, wantAz, 1 - Math.exp(-dt * 11));
        const nextDist = lerp(curDist, Math.max(CAM_MIN_DIST_M, allowedBack), 1 - Math.exp(-dt * posK));
        const orb = boomAt(px, py, nextAz, nextDist);
        state.camX = orb.x;
        state.camY = orb.y;
        state.az = nextAz;
        state.dist = nextDist;
      } else {
        const k = 1 - Math.exp(-dt * posK);
        state.camX = lerp(state.camX, wantX, k);
        state.camY = lerp(state.camY, wantY, k);
      }
      const playerMove = Math.hypot(px - state.prevPx, py - state.prevPy);
      const maxMove = playerMove + (playerInsideAny(px, py, bbs, 0) ? 0.95 : (pullingIn ? 0.34 : 0.26));
      const moveX = state.camX - prevCamX, moveY = state.camY - prevCamY;
      const moved = Math.hypot(moveX, moveY);
      if (moved > maxMove && moved > 1e-6) {
        state.camX = prevCamX + moveX * maxMove / moved;
        state.camY = prevCamY + moveY * maxMove / moved;
        if (!interior && !roofCam && !playerSharesVolume(px, py, state.camX, state.camY, bbs)) {
          const pushed = pushCameraClearOfAabbs(state.camX, state.camY, bbs, CAM_CLEAR_M);
          state.camX = pushed.x;
          state.camY = pushed.y;
        }
        state.dist = Math.hypot(state.camX - px, state.camY - py);
      }
      if (!interior && !roofCam && state.dist < CAM_MIN_DIST_M) {
        // Player walked into a pulled-in or open-side lens: keep framing
        // distance instead of letting the near plane swallow the rider.
        const rescued = resolveBoom(px, py, heading + yaw, wantBack, bbs, {
          prevAz: state.az, prevX: state.camX, prevY: state.camY,
        });
        const rx = lerp(state.camX, rescued.x, 1 - Math.exp(-dt * 12));
        const ry = lerp(state.camY, rescued.y, 1 - Math.exp(-dt * 12));
        const pushed = playerSharesVolume(px, py, rx, ry, bbs)
          ? { x: rx, y: ry }
          : pushCameraClearOfAabbs(rx, ry, bbs, CAM_CLEAR_M);
        const cap = playerMove + (state.dist < 1.05 ? 0.55 : 0.28);
        const jx = pushed.x - state.camX, jy = pushed.y - state.camY;
        const jump = Math.hypot(jx, jy);
        if (jump > cap && jump > 1e-6) {
          state.camX += jx * cap / jump;
          state.camY += jy * cap / jump;
        } else {
          state.camX = pushed.x;
          state.camY = pushed.y;
        }
        state.az = rescued.az;
        state.dist = Math.hypot(state.camX - px, state.camY - py);
      }
      const kH = 1 - Math.exp(-dt * (pullingIn ? 12 : 7.2));
      state.camH = lerp(state.camH, wantCamH, kH);
      const k2 = 1 - Math.exp(-dt * 16);
      state.lookX = lerp(state.lookX, wantLookX, k2);
      state.lookY = lerp(state.lookY, wantLookY, k2);
      state.lookH = lerp(state.lookH, wantLookH, k2);

      if (!interior && !roofCam && !playerInsideAny(px, py, bbs, 0)
          && (cameraCrossesShell(state.camX, state.camY, px, py, bbs, 0.02)
          || (!playerSharesVolume(px, py, state.camX, state.camY, bbs)
            && cameraInsideAny(state.camX, state.camY, bbs, 0.02))
          || !cameraHasLos(state.camX, state.camY, px, py, bbs))) {
        const rescued = resolveBoom(px, py, heading + yaw, wantBack, bbs, {
          prevAz: state.az, prevX: state.camX, prevY: state.camY,
        });
        const pushed = playerSharesVolume(px, py, rescued.x, rescued.y, bbs)
          ? { x: rescued.x, y: rescued.y }
          : pushCameraClearOfAabbs(rescued.x, rescued.y, bbs, CAM_CLEAR_M);
        const cap = playerMove + 0.28;
        let nx = lerp(state.camX, pushed.x, 1 - Math.exp(-dt * 14));
        let ny = lerp(state.camY, pushed.y, 1 - Math.exp(-dt * 14));
        const settled = playerSharesVolume(px, py, nx, ny, bbs)
          ? { x: nx, y: ny }
          : pushCameraClearOfAabbs(nx, ny, bbs, CAM_CLEAR_M);
        const jx = settled.x - state.camX, jy = settled.y - state.camY;
        const jump = Math.hypot(jx, jy);
        if (jump > cap && jump > 1e-6) {
          state.camX += jx * cap / jump;
          state.camY += jy * cap / jump;
        } else {
          state.camX = settled.x;
          state.camY = settled.y;
        }
        state.az = rescued.az;
        state.dist = Math.hypot(state.camX - px, state.camY - py);
      }
      let insideSnap = false;
      const sharingNow = bbs.some((c) => c && c.shareWhenInside && pointInCollider(px, py, c, 0));
      if (!sharingNow && !interior && !roofCam && playerInsideAny(px, py, bbs, 0) && state.dist < 1.05
          && allowedBack >= 1.12) {
        state.camX = wantX;
        state.camY = wantY;
        state.dist = Math.hypot(state.camX - px, state.camY - py);
        insideSnap = true;
      }
      if (!interior && !roofCam) {
      const playerMove = Math.hypot(px - state.prevPx, py - state.prevPy);
      const sharing = bbs.some((c) => c && c.shareWhenInside && pointInCollider(px, py, c, 0));
      const crossing = cameraCrossesShell(state.camX, state.camY, px, py, bbs, 0.02)
        || cameraCrossesShell(framePrevX, framePrevY, px, py, bbs, 0.02);
        let crossedSnap = insideSnap;
        if (!sharing && crossing && (state.dist < 1.35 || !cameraHasLos(state.camX, state.camY, px, py, bbs))) {
          const rescued = resolveBoom(px, py, heading + yaw, wantBack, bbs, {
            prevAz: state.az, prevX: state.camX, prevY: state.camY,
          });
          if (rescued.dist >= 1.12 && !cameraCrossesShell(rescued.x, rescued.y, px, py, bbs, 0.02)) {
            state.camX = rescued.x;
            state.camY = rescued.y;
            state.dist = rescued.dist;
            state.snapped = true;
            crossedSnap = true;
          }
        }
        const recoverInside = playerSharesVolume(px, py, state.camX, state.camY, bbs)
          && state.dist < 2.4 && allowedBack > 2.2;
        const maxMove = playerMove + (sharing ? 0.42 : (recoverInside ? 0.95 : (crossing || state.dist < 1.05 ? 0.72 : 0.34)));
        const mx = state.camX - framePrevX, my = state.camY - framePrevY;
        const moved = Math.hypot(mx, my);
        if (!crossedSnap && moved > maxMove && moved > 1e-6) {
          state.camX = framePrevX + mx * maxMove / moved;
          state.camY = framePrevY + my * maxMove / moved;
          state.dist = Math.hypot(state.camX - px, state.camY - py);
        }
        if (state.dist < 1.35) {
          const baseAz = state.dist > 0.08
            ? Math.atan2(px - state.camX, py - state.camY)
            : heading + yaw;
          const shell = sharing
            ? bbs.find((c) => c && c.shareWhenInside && pointInCollider(px, py, c, 0))
            : null;
          for (let deg = 0; deg <= 120 && state.dist < 1.35; deg += 20) {
            for (const side of deg === 0 ? [0] : [1, -1]) {
              const probe = boomAt(px, py, baseAz + side * deg * Math.PI / 180, 1.7);
              if (shell && !pointInCollider(probe.x, probe.y, shell, 0)) continue;
              if (!shell && cameraCrossesShell(probe.x, probe.y, px, py, bbs, 0.02)) continue;
              state.camX = lerp(state.camX, probe.x, 0.5);
              state.camY = lerp(state.camY, probe.y, 0.5);
              state.dist = Math.hypot(state.camX - px, state.camY - py);
              break;
            }
          }
        }
      }
    }

    state.prevPx = px;
    state.prevPy = py;
    state.mode = nextMode;
    if (!finitePose()) {
      const fx = Math.sin(heading), fy = Math.cos(heading);
      state.camX = px - fx * 3.7;
      state.camY = py - fy * 3.7;
      state.camH = (Number.isFinite(base) ? base : 0) + 2.1;
      state.lookX = px;
      state.lookY = py;
      state.lookH = (Number.isFinite(base) ? base : 0) + 1.15;
      state.az = heading;
      state.dist = 3.7;
      state.snapped = true;
    }
    const pose = {
      camX: state.camX,
      camY: state.camY,
      camH: state.camH,
      lookX: state.lookX,
      lookY: state.lookY,
      lookH: state.lookH,
      az: state.az,
      dist: Math.hypot(state.camX - px, state.camY - py),
      allowedBack,
      swung,
      mode: state.mode,
      snapped: state.snapped,
      enteringInterior,
      leavingInterior,
    };
    // Juice is a post-solve offset. Keep `state` on the collision-safe boom
    // so shake never accumulates into the next frame's wall tests.
    if (input && input.juice) {
      applyChaseJuiceHook(pose, input.juice, {
        px, py, bbs, interior: !!interior, roofCam,
      });
      pose.dist = Math.hypot(pose.camX - px, pose.camY - py);
    }
    return pose;
  }

  return { state, reset, step };
}

// Wall-safe juice hook. Shake is applied to the returned pose only; a
// candidate that would enter a shell or cross a wall is scaled down or
// dropped so the boom never clips.
export function applyChaseJuiceHook(pose, juice, ctx = {}) {
  if (!pose || !juice) return pose;
  const bbs = Array.isArray(ctx.bbs) ? ctx.bbs : [];
  const px = Number.isFinite(ctx.px) ? ctx.px : pose.lookX;
  const py = Number.isFinite(ctx.py) ? ctx.py : pose.lookY;
  const interior = !!ctx.interior;
  return applyChaseJuice(pose, juice, {
    isSafe: (x, y) => {
      if (interior || ctx.roofCam) return true;
      if (!Number.isFinite(x) || !Number.isFinite(y)) return false;
      if (cameraInsideAny(x, y, bbs, 0.02)) return false;
      if (Number.isFinite(px) && Number.isFinite(py)
          && cameraCrossesShell(x, y, px, py, bbs, 0.02)) return false;
      return true;
    },
  });
}
