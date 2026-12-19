"""Trail-suv glass proof: real-game 390x844 play-mode front-3/4, side and rear shots of the seated driver.

Runs the real game page in Playwright (Chromium, software WebGL), dismisses the
title overlay by clicking "Free skate", selects the trail-suv with Shift+4 (extraVeh.Digit4 = 'trail' in
web/game.js; plain key 4 is pickup), then pins the live game camera (camera.position.copy + lookAt
hooks, fov 70; game loop still renders) to a front-left 3/4 view, a left
side view and a rear view of the player trail-suv rig and takes one 390x844
play-mode screenshot per view. The seated driver is visible through the
windshield, side glass and rear glass.

Ray checks in the real scene (backface-culled triangle casts, same method the
sedan probe used):
 - camera -> each seated rider mesh posed vertex centre: hits on TrailSuv_ink,
   TrailSuv_Glass and TrailSuv_Paint with first-hit distance, plus whether an
   opaque ink triangle is in front of the glass.
 - 75 interior cab points -> 8 camera directions: visible through glass, ink
   in front of the glass, blocked by body paint.
 - 84 glass triangle centres -> 8 camera directions: clear glass, ink in
   front, blocked by other.

Writes renders/trail-suv/trail_suv_glass_probe.log,
renders/trail-suv/trail_suv_glass_front_390x844.png,
renders/trail-suv/trail_suv_glass_side_390x844.png,
renders/trail-suv/trail_suv_glass_side_sun_390x844.png (sunlit side, whole vehicle in frame),
renders/trail-suv/trail_suv_glass_side_right_390x844.png (right side, whole vehicle in frame)
and renders/trail-suv/trail_suv_glass_rear_390x844.png. Repo-relative paths only.

Also measures the cap-to-windshield clearance on the live meshes in vehicle
local space: cap centre to windshield front face >= 0.10 m and the cap front
clear of the windshield back face.
"""
import hashlib
import json
import os
import subprocess
import sys
import time
import urllib.request

from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
PORT = 8797
URL = "http://127.0.0.1:%d/index.html" % PORT
LOG = os.path.join(HERE, "trail_suv_glass_probe.log")
SHOT_FRONT = os.path.join(HERE, "trail_suv_glass_front_390x844.png")
SHOT_SIDE = os.path.join(HERE, "trail_suv_glass_side_390x844.png")
SHOT_SIDE_SUN = os.path.join(HERE, "trail_suv_glass_side_sun_390x844.png")
SHOT_SIDE_RIGHT = os.path.join(HERE, "trail_suv_glass_side_right_390x844.png")
SHOT_REAR = os.path.join(HERE, "trail_suv_glass_rear_390x844.png")
GLB = os.path.join(REPO, "models", "trail-suv", "trail-suv.glb")

PIN = r"""
(view) => {
  const rsw = window.__rsw;
  const scene = rsw.scene;
  const vis = (o) => { for (let n = o; n; n = n.parent) if (!n.visible) return false; return true; };
  const isDesc = (o, a) => { for (let n = o; n; n = n.parent) if (n === a) return true; return false; };
  const WN = ['wheel_FL', 'wheel_FR', 'wheel_RL', 'wheel_RR'];
  scene.updateMatrixWorld(true);
  const roots = [];
  scene.traverse(o => { if (o.name === 'TrailSuv_Root') roots.push(o); });
  let root = null;
  for (const r of roots) { if (!r.getObjectByName('wheel_FL')) { root = r; break; } }
  if (!root) return { error: 'no player trail-suv rig' };
  let rigRoot = root;
  while (rigRoot.parent && rigRoot.parent !== scene) rigRoot = rigRoot.parent;
  const e = root.matrixWorld.elements;
  const o = [e[12], e[13], e[14]];
  const wc = (nm) => {
    const m = root.getObjectByName(nm);
    if (!m || !m.geometry) return null;
    m.geometry.computeBoundingBox();
    const v = m.position.clone();
    m.geometry.boundingBox.getCenter(v);
    v.applyMatrix4(m.matrixWorld);
    return [v.x, v.y, v.z];
  };
  // front direction from the tail-lamp centre to the glass centre (world xz)
  const g = wc('TrailSuv_Glass'), t = wc('TrailSuv_TailLight');
  let f = [0, 0, -1];
  if (g && t) {
    const dx = g[0] - t[0], dz = g[2] - t[2];
    const dl = Math.hypot(dx, dz) || 1;
    f = [dx / dl, 0, dz / dl];
  }
  const side = [-f[2], 0, f[0]];
  // cab centre is about 1.0 m ahead of the rig origin (front = -z)
  const cab = [o[0] + f[0] * 1.0, o[1], o[2] + f[2] * 1.0];
  let pos, look;
  if (view === 'side') {
    pos = [cab[0] - side[0] * 4.4 + f[0] * 0.05, o[1] + 1.50, cab[2] - side[2] * 4.4 + f[2] * 0.05];
    look = [cab[0], o[1] + 1.25, cab[2]];
  } else if (view === 'side_sun') {
    // sunlit side, whole vehicle in frame: SUN_OFFSET in web/game.js is (-70, 118, 55)
    const sl = Math.hypot(-70, 55);
    const sd = [-70 / sl, 0, 55 / sl];
    const sg = (side[0] * sd[0] + side[2] * sd[2]) >= 0 ? 1 : -1;
    pos = [o[0] + side[0] * sg * 13.5, o[1] + 1.60, o[2] + side[2] * sg * 13.5];
    look = [o[0], o[1] + 0.95, o[2]];
  } else if (view === 'side_right') {
    // right side of the vehicle (opposite the driver side), whole vehicle in frame
    const sl = Math.hypot(-70, 55);
    const sd = [-70 / sl, 0, 55 / sl];
    const sg = (side[0] * sd[0] + side[2] * sd[2]) >= 0 ? -1 : 1;
    pos = [o[0] + side[0] * sg * 13.5, o[1] + 1.60, o[2] + side[2] * sg * 13.5];
    look = [o[0], o[1] + 0.95, o[2]];
  } else if (view === 'rear') {
    // trail-suv tailgate glass is 0.66 m tall (y 1.10..1.76) and the spare
    // tyre sits to the right (x +0.08): stand 5.2 m behind the cab, offset
    // left away from the spare, at seated head height so cap, body, pack,
    // radio and ink centres all read through the rear window opening.
    pos = [cab[0] - f[0] * 5.2 - side[0] * 0.35, o[1] + 1.45, cab[2] - f[2] * 5.2 - side[2] * 0.35];
    look = [cab[0], o[1] + 1.30, cab[2]];
  } else {
    pos = [cab[0] + f[0] * 4.9 + side[0] * 2.5, o[1] + 1.85, cab[2] + f[2] * 4.9 + side[2] * 2.5];
    look = [cab[0], o[1] + 1.20, cab[2]];
  }
  const cam = rsw.camera;
  if (!cam.__pinBase) cam.__pinBase = cam.position.copy.bind(cam.position);
  if (!cam.__pinLook) cam.__pinLook = cam.lookAt.bind(cam);
  window.__pinPos = cam.position.clone().set(pos[0], pos[1], pos[2]);
  window.__pinLookAt = cam.position.clone().set(look[0], look[1], look[2]);
  cam.position.copy = function () { cam.__pinBase(window.__pinPos); return this; };
  cam.lookAt = function () { cam.__pinLook(window.__pinLookAt); };
  if (cam.fov !== 70) {
    Object.defineProperty(cam, 'fov', { get: () => 70, set: () => {}, configurable: true });
    cam.updateProjectionMatrix();
  }
  // rider meshes: posed vertex centre (skinned getVertexPosition), not bind-pose bbox
  const rider = [];
  const riderPos = {};
  const riderLocal = {};
  const riderPoseInfo = {};
  const posedCentre = (mesh) => {
    const posAttr = mesh.geometry.attributes.position;
    const n = posAttr.count;
    const v = mesh.position.clone();
    if (typeof mesh.getVertexPosition === 'function' && n > 0) {
      const step = Math.max(1, Math.floor(n / 300));
      let sx = 0, sy = 0, sz = 0, cnt = 0;
      for (let i = 0; i < n; i += step) {
        mesh.getVertexPosition(i, v);
        v.applyMatrix4(mesh.matrixWorld);
        sx += v.x; sy += v.y; sz += v.z; cnt++;
      }
      return { p: [sx / cnt, sy / cnt, sz / cnt], posed: true, sampled: cnt, verts: n };
    }
    mesh.geometry.computeBoundingBox();
    v.set(0, 0, 0);
    mesh.geometry.boundingBox.getCenter(v);
    v.applyMatrix4(mesh.matrixWorld);
    return { p: [v.x, v.y, v.z], posed: false, sampled: 0, verts: n };
  };
  rigRoot.traverse(x => {
    if (x.isMesh && vis(x) && !isDesc(x, root) && !WN.includes(x.name)) {
      rider.push(x.name || x.type);
      const c = posedCentre(x);
      riderPos[x.name] = c.p;
      riderPoseInfo[x.name] = { posed: c.posed, sampled: c.sampled, verts: c.verts };
      const dx = c.p[0] - o[0], dy = c.p[1] - o[1], dz = c.p[2] - o[2];
      riderLocal[x.name] = [+(dx * f[0] + dz * f[2]).toFixed(3), +dy.toFixed(3), +(dx * side[0] + dz * side[2]).toFixed(3)];
    }
  });
  // ray vs scene meshes: backface-culled (single-sided ink) Moller-Trumbore
  const triCache = {};
  const worldTris = (mesh) => {
    if (triCache[mesh.uuid]) return triCache[mesh.uuid];
    const posAttr = mesh.geometry.attributes.position;
    const idx = mesh.geometry.index;
    const m = mesh.matrixWorld.elements;
    const xf = (i) => {
      const x = posAttr.getX(i), y = posAttr.getY(i), z = posAttr.getZ(i);
      return [m[0] * x + m[4] * y + m[8] * z + m[12],
              m[1] * x + m[5] * y + m[9] * z + m[13],
              m[2] * x + m[6] * y + m[10] * z + m[14]];
    };
    const n = idx ? idx.count : posAttr.count;
    const tris = [];
    for (let i = 0; i < n; i += 3) {
      const a = idx ? idx.getX(i) : i, b = idx ? idx.getX(i + 1) : i + 1, c = idx ? idx.getX(i + 2) : i + 2;
      tris.push([xf(a), xf(b), xf(c)]);
    }
    triCache[mesh.uuid] = tris;
    return tris;
  };
  const firstHit = (orig, dir, mesh, maxD) => {
    let first = null, count = 0;
    for (const [a, b, c] of worldTris(mesh)) {
      const e1 = [b[0] - a[0], b[1] - a[1], b[2] - a[2]];
      const e2 = [c[0] - a[0], c[1] - a[1], c[2] - a[2]];
      const p = [dir[1] * e2[2] - dir[2] * e2[1], dir[2] * e2[0] - dir[0] * e2[2], dir[0] * e2[1] - dir[1] * e2[0]];
      const det = e1[0] * p[0] + e1[1] * p[1] + e1[2] * p[2];
      if (det < 1e-9) continue;   // backface-culled ray (front faces only)
      const inv = 1 / det;
      const tv = [orig[0] - a[0], orig[1] - a[1], orig[2] - a[2]];
      const u = (tv[0] * p[0] + tv[1] * p[1] + tv[2] * p[2]) * inv;
      if (u < 0 || u > 1) continue;
      const q = [tv[1] * e1[2] - tv[2] * e1[1], tv[2] * e1[0] - tv[0] * e1[2], tv[0] * e1[1] - tv[1] * e1[0]];
      const v = (dir[0] * q[0] + dir[1] * q[1] + dir[2] * q[2]) * inv;
      if (v < 0 || u + v > 1) continue;
      const tt = (e2[0] * q[0] + e2[1] * q[1] + e2[2] * q[2]) * inv;
      if (tt > 0.02 && tt < maxD) {
        count++;
        if (first === null || tt < first) first = tt;
      }
    }
    return { hits: count, firstM: first === null ? null : +first.toFixed(3) };
  };
  const meshes = {};
  root.traverse(x => { if (x.isMesh) meshes[x.name] = x; });
  const ray = (orig, target) => {
    const d = [target[0] - orig[0], target[1] - orig[1], target[2] - orig[2]];
    const dist = Math.hypot(d[0], d[1], d[2]) || 1;
    const dir = [d[0] / dist, d[1] / dist, d[2] / dist];
    return {
      ink: firstHit(orig, dir, meshes.TrailSuv_ink, dist - 0.02),
      glass: firstHit(orig, dir, meshes.TrailSuv_Glass, dist - 0.02),
      paint: firstHit(orig, dir, meshes.TrailSuv_Paint, dist - 0.02),
    };
  };
  // glass pane points: centroid of every triangle of the TrailSuv_Glass mesh
  const glassPts = [];
  {
    const gm = meshes.TrailSuv_Glass;
    const gp = gm.geometry.attributes.position, gi = gm.geometry.index;
    const m = gm.matrixWorld.elements;
    const xf = (i) => {
      const x = gp.getX(i), y = gp.getY(i), z = gp.getZ(i);
      return [m[0] * x + m[4] * y + m[8] * z + m[12],
              m[1] * x + m[5] * y + m[9] * z + m[13],
              m[2] * x + m[6] * y + m[10] * z + m[14]];
    };
    const n = gi ? gi.count : gp.count;
    for (let i = 0; i < n; i += 3) {
      const a = xf(gi ? gi.getX(i) : i), b = xf(gi ? gi.getX(i + 1) : i + 1), c = xf(gi ? gi.getX(i + 2) : i + 2);
      glassPts.push([(a[0] + b[0] + c[0]) / 3, (a[1] + b[1] + c[1]) / 3, (a[2] + b[2] + c[2]) / 3]);
    }
  }
  const riderRays = {};
  for (const nm of Object.keys(riderPos)) riderRays[nm] = ray(pos, riderPos[nm]);
  const riderInkInFront = Object.values(riderRays).filter(r => r.ink.firstM !== null &&
    (r.glass.firstM === null || r.ink.firstM < r.glass.firstM) &&
    (r.paint.firstM === null || r.ink.firstM < r.paint.firstM)).length;
  // 8 camera directions around the cab
  const cams = {
    front: [cab[0] + f[0] * 4.4, o[1] + 1.25, cab[2] + f[2] * 4.4],
    front_left: [cab[0] + f[0] * 3.8 + side[0] * 2.6, o[1] + 1.60, cab[2] + f[2] * 3.8 + side[2] * 2.6],
    front_right: [cab[0] + f[0] * 3.8 - side[0] * 2.6, o[1] + 1.60, cab[2] + f[2] * 3.8 - side[2] * 2.6],
    left: [cab[0] - side[0] * 4.4, o[1] + 1.30, cab[2] - side[2] * 4.4],
    right: [cab[0] + side[0] * 4.4, o[1] + 1.30, cab[2] + side[2] * 4.4],
    rear: [cab[0] - f[0] * 4.4, o[1] + 1.55, cab[2] - f[2] * 4.4],
    rear_left: [cab[0] - f[0] * 3.8 - side[0] * 2.6, o[1] + 1.60, cab[2] - f[2] * 3.8 - side[2] * 2.6],
    high: [cab[0] + f[0] * 1.5, o[1] + 6.0, cab[2] + f[2] * 1.5],
  };
  const pxs = [-0.55, -0.275, 0, 0.275, 0.55];
  const pys = [1.15, 1.30, 1.45];
  const pzs = [-1.20, -1.00, -0.80, -0.60, -0.40];
  const interior = {};
  let totalPts = 0, totalRays = 0, totalVisible = 0, totalInkFront = 0, totalPaintBlocked = 0, totalOpen = 0;
  const inkFrontSamples = [];
  for (const cn of Object.keys(cams)) {
    const st = { pts: 0, rays: 0, visible_through_glass: 0, ink_in_front_of_glass: 0, blocked_by_paint: 0, open_no_hit: 0 };
    const camP = cams[cn];
    for (const lx of pxs) for (const ly of pys) for (const lz of pzs) {
      const p = [o[0] - f[0] * lz + side[0] * lx, o[1] + ly, o[2] - f[2] * lz + side[2] * lx];
      st.pts++; st.rays++; totalRays++;
      const r = ray(p, camP);
      const ink = r.ink.firstM, gl = r.glass.firstM, pa = r.paint.firstM;
      if (gl !== null && (ink === null || gl < ink) && (pa === null || gl < pa)) { st.visible_through_glass++; totalVisible++; continue; }
      if (ink !== null && (gl === null || ink < gl) && (pa === null || ink < pa)) {
        st.ink_in_front_of_glass++; totalInkFront++;
        if (inkFrontSamples.length < 12) inkFrontSamples.push({ cam: cn, local: [lx, ly, lz], inkM: ink, glassM: gl, paintM: pa });
        continue;
      }
      if (pa !== null) { st.blocked_by_paint++; totalPaintBlocked++; continue; }
      st.open_no_hit++; totalOpen++;
    }
    interior[cn] = st; totalPts += st.pts;
  }
  const paneTest = {};
  for (const cn of Object.keys(cams)) {
    const camP = cams[cn];
    const st = { pane_points: glassPts.length, clear_glass: 0, ink_in_front: 0, blocked_by_other: 0 };
    for (const pt of glassPts) {
      const d = [pt[0] - camP[0], pt[1] - camP[1], pt[2] - camP[2]];
      const dist = Math.hypot(d[0], d[1], d[2]) || 1;
      const dir = [d[0] / dist, d[1] / dist, d[2] / dist];
      const r = {
        ink: firstHit(camP, dir, meshes.TrailSuv_ink, dist + 0.05),
        glass: firstHit(camP, dir, meshes.TrailSuv_Glass, dist + 0.05),
        paint: firstHit(camP, dir, meshes.TrailSuv_Paint, dist + 0.05),
      };
      const ink = r.ink.firstM, gl = r.glass.firstM, pa = r.paint.firstM;
      if (ink !== null && (gl === null || ink < gl - 0.002) && (pa === null || ink < pa)) st.ink_in_front++;
      else if (gl !== null && (pa === null || gl <= pa)) st.clear_glass++;
      else st.blocked_by_other++;
    }
    paneTest[cn] = st;
  }
  // cap-to-windshield clearance, measured on the live meshes in root-local space
  const capCheck = (() => {
    const gm = meshes.TrailSuv_Glass, gp = gm.geometry.attributes.position;
    const wp = [];
    for (let i = 0; i < gp.count; i++) {
      const x = gp.getX(i), y = gp.getY(i), z = gp.getZ(i);
      if (Math.abs(x) <= 0.725 && y >= 1.0 && y <= 1.80 && z < -1.0) wp.push([x, y, z]);
    }
    if (!wp.length) return { error: 'windshield pane not found in TrailSuv_Glass' };
    let y0 = 1e9, y1 = -1e9;
    for (const p of wp) { y0 = Math.min(y0, p[1]); y1 = Math.max(y1, p[1]); }
    const faceZ = (yv, lo) => {
      let best = lo ? 1e9 : -1e9;
      for (const p of wp) if (Math.abs(p[1] - yv) < 1e-4) best = lo ? Math.min(best, p[2]) : Math.max(best, p[2]);
      return best;
    };
    const f0 = faceZ(y0, true), f1 = faceZ(y1, true), b0 = faceZ(y0, false), b1 = faceZ(y1, false);
    const slope = (f1 - f0) / (y1 - y0);
    const zf = (yv) => f0 + (yv - y0) * slope;
    const zb = (yv) => b0 + ((yv - y0) / (y1 - y0)) * (b1 - b0);
    let capMesh = null;
    rigRoot.traverse(x => { if (x.isMesh && vis(x) && !isDesc(x, root) && /Cap/.test(x.name || '')) capMesh = x; });
    const capV = [];
    if (capMesh && capMesh.geometry && capMesh.geometry.attributes.position) {
      const invRoot = root.matrixWorld.clone().invert();
      const n = capMesh.geometry.attributes.position.count;
      const vv = capMesh.position.clone();
      for (let i = 0; i < n; i++) {
        if (typeof capMesh.getVertexPosition === 'function') capMesh.getVertexPosition(i, vv);
        else vv.fromBufferAttribute(capMesh.geometry.attributes.position, i);
        vv.applyMatrix4(capMesh.matrixWorld);
        const w = vv.clone().applyMatrix4(invRoot);
        capV.push([w.x, w.y, w.z]);
      }
    }
    if (!capV.length) return { error: 'cap mesh not found' };
    let cx = 0, cy = 0, cz = 0;
    for (const p of capV) { cx += p[0]; cy += p[1]; cz += p[2]; }
    cx /= capV.length; cy /= capV.length; cz /= capV.length;
    const zfC = zf(cy), zbC = zb(cy);
    const behindZ = cz - zfC;   // positive: cap centre is behind the front face (+z = rearward)
    const perp = behindZ / Math.sqrt(1 + slope * slope);
    let minGap = 1e9, frontZ = 1e9, frontY = null;
    const bb = { min: [1e9, 1e9, 1e9], max: [-1e9, -1e9, -1e9] };
    for (const p of capV) {
      for (let k = 0; k < 3; k++) { bb.min[k] = Math.min(bb.min[k], p[k]); bb.max[k] = Math.max(bb.max[k], p[k]); }
      if (p[2] < frontZ) { frontZ = p[2]; frontY = p[1]; }
      if (Math.abs(p[0]) <= 0.68 && p[1] >= y0 && p[1] <= y1) {
        const g = p[2] - zb(p[1]);
        if (g < minGap) minGap = g;
      }
    }
    return {
      source: 'TrailSuv_Glass windshield pane + posed cap mesh, root-local coords',
      pane: { y0: +y0.toFixed(3), y1: +y1.toFixed(3), zf_bottom: +f0.toFixed(4), zf_top: +f1.toFixed(4),
              thick: +(zbC - zfC).toFixed(4), rake_deg: +(Math.atan(Math.abs(slope)) * 180 / Math.PI).toFixed(1) },
      capCentreLocal: [+cx.toFixed(3), +cy.toFixed(3), +cz.toFixed(3)],
      capTopY: +bb.max[1].toFixed(3),
      capBboxLocal: { min: bb.min.map(v => +v.toFixed(3)), max: bb.max.map(v => +v.toFixed(3)) },
      windshieldFrontZAtCapY: +zfC.toFixed(4), windshieldBackZAtCapY: +zbC.toFixed(4),
      capCentreBehindFrontFaceZ_M: +behindZ.toFixed(4),
      capCentreToFrontFacePerp_M: +perp.toFixed(4),
      capFrontZ: +frontZ.toFixed(4), capFrontY: frontY === null ? null : +frontY.toFixed(3),
      capFrontClearOfBackFace_M: minGap === 1e9 ? null : +minGap.toFixed(4),
      pass: behindZ >= 0.10 && perp >= 0.10 && minGap !== 1e9 && minGap >= 0.10,
    };
  })();
  const glass = [];
  root.traverse(x => {
    if (x.isMesh && x.material && /glass/i.test(x.material.name || '')) {
      glass.push({ mesh: x.name, material: x.material.name, transparent: !!x.material.transparent, opacity: x.material.opacity });
    }
  });
  return {
    view: view, vehType: rsw.vehType, rigCat: rsw.rigCat, onFoot: rsw.onFoot,
    titleOpen: document.getElementById('title').classList.contains('open'),
    rigRootName: rigRoot.name, rigWorld: o.map(v => +v.toFixed(3)),
    camPos: pos.map(v => +v.toFixed(3)), lookAt: look.map(v => +v.toFixed(3)),
    frontDir: f.map(v => +v.toFixed(3)),
    distToRigM: +Math.hypot(pos[0] - o[0], pos[2] - o[2]).toFixed(2), fov: cam.fov,
    meshes: Object.keys(meshes).sort(),
    riderMeshes: rider.length, riderNames: rider.slice(0, 8),
    riderPoseAim: "posed skinned vertex centre (getVertexPosition), not bind-pose bbox",
    riderPoseInfo: riderPoseInfo,
    riderLocalXZY: riderLocal,
    glass: glass,
    occluderHitsToRider: riderRays, riderInkInFrontOfGlass: riderInkInFront,
    riderNoGlassHit: Object.values(riderRays).filter(r => r.glass.firstM === null).length,
    capToWindshield: capCheck,
    modelSource: (window.__rsw.modelSources || {})['playerVehicle.trail'] || null,
    pane_triangle_centres: paneTest,
    interior: { points: totalPts, rays: totalRays, total: { visible_through_glass: totalVisible, ink_in_front_of_glass: totalInkFront, blocked_by_paint: totalPaintBlocked, open_no_hit: totalOpen }, ink_front_samples: inkFrontSamples, by_camera: interior },
  };
}
"""

glb_sha = hashlib.sha256(open(GLB, "rb").read()).hexdigest() if os.path.exists(GLB) else "MISSING"
srv = subprocess.Popen([sys.executable, "-m", "http.server", str(PORT), "--bind", "127.0.0.1"],
                       cwd=REPO, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
payload = {}
errors = []
try:
    time.sleep(1.5)
    with sync_playwright() as p:
        browser = p.chromium.launch(args=["--enable-unsafe-swiftshader"])
        page = browser.new_page(viewport={"width": 390, "height": 844})
        page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto(URL, wait_until="load")
        page.wait_for_function("window.__rsw && window.__rsw.scene", timeout=60000)
        page.wait_for_function(
            "(() => { let ok = false; window.__rsw.scene.traverse(o => { if (o.name === 'TrailSuv_Root') ok = true; }); return ok; })()",
            timeout=90000)
        page.wait_for_timeout(900)
        # Dismiss the boot load screen ("Tap to start") so shots show the game, not the radio title art.
        page.wait_for_function(
            "(() => { const l = window.__rswLoadScreen; return !l || l.state === 'ready' || l.state === 'failed' || l.state === 'absent'; })()",
            timeout=180000)
        if page.evaluate("!!document.getElementById('load-screen')"):
            page.click("#load-screen")
            page.wait_for_function("!document.getElementById('load-screen')", timeout=20000)
            page.wait_for_timeout(600)
        # The game ignores the Free skate click while state.mode is 'loading'
        # (slow on software WebGL), and the title overlay is only 'open' once
        # boot reaches it. Click Free skate and press Shift+4 until the title is
        # closed AND the player trail-suv rig (TrailSuv_Root without wheel_FL) exists.
        rig_js = ("(() => { const roots = []; window.__rsw.scene.traverse(o => { if (o.name === 'TrailSuv_Root') roots.push(o); });"
                  " for (const r of roots) { if (!r.getObjectByName('wheel_FL')) { const e = r.matrixWorld.elements; return Math.hypot(e[12], e[14]) > 1; } } return false; })()")
        for _ in range(240):
            page.evaluate("(() => { const t = document.getElementById('title'); if (t.classList.contains('open')) document.getElementById('free-btn').click(); })()")
            page.keyboard.down("Shift"); page.keyboard.press("Digit4"); page.keyboard.up("Shift")
            page.wait_for_timeout(500)
            if page.evaluate(rig_js) and not page.evaluate("document.getElementById('title').classList.contains('open')"):
                break
        page.wait_for_function("!document.getElementById('title').classList.contains('open')", timeout=20000)
        page.wait_for_function(rig_js, timeout=30000)
        page.wait_for_timeout(1200)
        # The software-rendered game runs at a few fps, so the seated rider pose
        # blends over several frames. Wait until the cap posed centre sits at
        # the seated height (below the 1.78 m roof underside) before the pins.
        page.wait_for_function(
            """(() => {
              const rsw = window.__rsw, scene = rsw.scene;
              let root = null;
              scene.traverse(o => { if (o.name === 'TrailSuv_Root' && !o.getObjectByName('wheel_FL')) root = o; });
              if (!root) return false;
              let rig = root; while (rig.parent && rig.parent !== scene) rig = rig.parent;
              let cap = null;
              rig.traverse(x => { if (x.isMesh && /Cap/.test(x.name || '')) cap = x; });
              if (!cap || !cap.geometry || !cap.geometry.attributes.position) return false;
              const n = cap.geometry.attributes.position.count;
              const step = Math.max(1, Math.floor(n / 120));
              const v = cap.position.clone();
              let sy = 0, cnt = 0;
              for (let i = 0; i < n; i += step) {
                if (typeof cap.getVertexPosition === 'function') cap.getVertexPosition(i, v);
                else v.fromBufferAttribute(cap.geometry.attributes.position, i);
                v.applyMatrix4(cap.matrixWorld);
                sy += v.y; cnt++;
              }
              const oy = root.matrixWorld.elements[13];
              const y = sy / cnt - oy;
              return rsw.vehType === 'trail' && y > 1.45 && y < 1.60;
            })()""",
            timeout=90000)
        page.wait_for_timeout(600)
        views = {}
        for vn, shot in (("front", SHOT_FRONT), ("side", SHOT_SIDE), ("side_sun", SHOT_SIDE_SUN), ("side_right", SHOT_SIDE_RIGHT), ("rear", SHOT_REAR)):
            pin = page.evaluate(PIN, vn)
            page.wait_for_timeout(900)
            page.screenshot(path=shot)
            views[vn] = {"pin": pin, "screenshot": os.path.relpath(shot, REPO).replace(os.sep, "/")}
        res_urls = page.evaluate(
            "performance.getEntriesByType('resource').map(e => e.name).filter(n => /[.]glb(\\?|$)/i.test(n))")
        page_model_source = page.evaluate("(() => { const m = window.__rsw.modelSources || {}; return {trail: m['playerVehicle.trail'] || null, car_trail: m['car.trail'] || null}; })()")
        browser.close()
    fetched_url = None
    for ru in res_urls or []:
        if '/trail-suv/trail-suv.glb' in ru.replace('\\', '/') or ru.lower().endswith('/trail-suv/trail-suv.glb'):
            fetched_url = ru
            break
    if fetched_url is None:
        fetched_url = URL.rsplit('/', 1)[0] + '/models/trail-suv/trail-suv.glb'
    try:
        with urllib.request.urlopen(fetched_url, timeout=15) as r:
            fetched_bytes = r.read()
        fetched_len = len(fetched_bytes)
        fetched_sha = hashlib.sha256(fetched_bytes).hexdigest()
    except Exception as exc:
        fetched_len, fetched_sha = 0, 'FETCH_ERROR: %s' % exc
    cap_chk = (views.get("front", {}).get("pin", {}) or {}).get("capToWindshield", {})
    payload = {
        "cap_windshield_check": {
            "pass": bool(cap_chk.get("pass")),
            "rule": "cap centre >= 0.10 m behind the windshield front face AND cap front clear of the back face by >= 0.10 m",
            "pane": cap_chk.get("pane"),
            "capCentreLocal": cap_chk.get("capCentreLocal"),
            "capTopY": cap_chk.get("capTopY"),
            "capBboxLocal": cap_chk.get("capBboxLocal"),
            "capCentreToFrontFacePerp_M": cap_chk.get("capCentreToFrontFacePerp_M"),
            "capCentreBehindFrontFaceZ_M": cap_chk.get("capCentreBehindFrontFaceZ_M"),
            "capFrontZ": cap_chk.get("capFrontZ"),
            "capFrontY": cap_chk.get("capFrontY"),
            "capFrontClearOfBackFace_M": cap_chk.get("capFrontClearOfBackFace_M"),
        },
        "url": "/index.html",
        "viewport": "390x844",
        "clicked": "#free-btn (title overlay dismissed)",
        "key": "Shift+Digit4 -> extraVeh.Digit4 = 'trail' (plain 4 = pickup)",
        "glass_opacity_expected": "0.55 (CAT_OF.trail = suv)",
        "glb": "models/trail-suv/trail-suv.glb",
        "glb_sha256": glb_sha,
        "page_modelSources": page_model_source,
        "glb_resource_urls": res_urls,
        "glb_fetched_url": fetched_url,
        "glb_fetched_bytes": fetched_len,
        "glb_fetched_sha256": fetched_sha,
        "glb_fetched_matches_local": fetched_sha == glb_sha,
        "camera": "live game camera pinned (camera.position.copy + lookAt hooks, fov 70); game loop still renders",
        "views": views,
        "errors": errors[:8],
    }
finally:
    srv.terminate()
    with open(LOG, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, indent=1)
        fh.write("\n")
print(json.dumps(payload, indent=1))
