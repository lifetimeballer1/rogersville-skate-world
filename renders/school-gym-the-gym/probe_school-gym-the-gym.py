"""School-gym-the-gym proof: real-game 390x844 phone probe, day and night,
with the rebuilt model in place in the town (evidence E1-E6, bar Section 5).

Rule (docs/building-audit-bar.md Section 5, option 2): NO world-dressing prop
is hidden, culled or excluded in any shot. Every shot is taken from a spot a
player can stand on, on the exact Section 5.1 camera arms; if frozen dressing
blocks the target, the shot shows it and the log names the blocking object,
its axis (where it stands relative to the building) and its distance.

Runs the real web/index.html + web/game.js in Playwright (Chromium, software
WebGL), dismisses the load screen and title overlay, walks the player to the
gym lot so the proximity streamer loads the rebuilt GLB (root
`building-model-school-gym-the-gym`, mesh `Gym_Paint`), reads its live
placement and world bounds, sets the free-skate time of day with the game's
own T key (Noon = day, Night = night), and screenshots the real page at
390 x 844, 16 files:
  school-gym-the-gym_{day,night}_street_390x844.png       E1 street
  school-gym-the-gym_{day,night}_front_close_390x844.png  E1-close
  school-gym-the-gym_{day,night}_left_390x844.png         E2 left
  school-gym-the-gym_{day,night}_right_390x844.png        E2 right
  school-gym-the-gym_{day,night}_back_390x844.png         E2 back
  school-gym-the-gym_{day,night}_roof_390x844.png         E3 roof rear-right
  school-gym-the-gym_{day,night}_roof_left_390x844.png    E3 roof rear-left
  school-gym-the-gym_{day,night}_34_390x844.png           E4 three-quarter SW
E5 line-up shots (school-gym-the-gym_{day,night}_lineup_390x844.png) are taken
by shoot_lineup.py from renders/school-gym-the-gym/lineup.html; the committed
E5 record is renders/school-gym-the-gym/shoot_lineup.log and this log embeds it.
Camera arms (Section 5.1 / ledger Section 10.1) are re-resolved from the live
building transform (C, g, f, l, r) and logged:
  W=9.00, D=21.20, Ww=8.534, Dw=19.507, he=6.858, H=8.70,
  Lf=9.904, Lp=10.194 (ledger 10.1; as-built Step_1 front plane z -10.400),
  Lw=9.554, Lb=9.954, c_w=(Lw-Lb)/2=-0.200, Wc=C+f*c_w,
  R3=1.90W=17.100, R3/1.414=12.091, R4=29.430, K=1.60, e=1.60.
Every ground arm has eye y = g + 1.60; E3 has camera y = g + 11.30 (H + 2.60).
Street sits at C + f*24.304 (Lf + K*W = 9.904 + 14.40, Lf not added twice).
E1-close sits at C + f*12.694 (Lp + 2.50 = 10.194 + 2.50).
Angle is logged signed, negative = up (ledger 10.1 column "Angle down").
`python probe_school-gym-the-gym.py --arms` prints the resolved arm table
from the last log's resolved transform without a browser.
Views place the page camera in the same scene through a probe-only hook on
window.__rsw.renderer.render (no game file is edited, nothing is hidden); the
player is parked far out of frame by setPlayerPos after the model loads.
Obstruction log: for each shot a set of target points on the building surface
is ray-cast against every other visible mesh in the scene (incl. instanced
meshes); the nearest mesh in front of a target is an obstruction, logged with
object name, axis (side of the building + distance outside the wall) and
distance from the camera.
G9: night roof-plane median luma and share above 18 sRGB measured on the
night roof shot inside ROOF_RECT (rect logged).
E6: buildingOverrides.report() entry for school-gym-the-gym, warnings,
removedBy, colliders, modelsInScene, modelSources; fetched GLB URL/bytes/SHA-256
against models/school-gym-the-gym/school-gym-the-gym.glb.
Repo-relative paths only; log written to
renders/school-gym-the-gym/probe_school-gym-the-gym.log.
"""
import hashlib
import json
import math
import os
import subprocess
import sys
import time

from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
PORT = 8818
URL = "http://127.0.0.1:%d/index.html" % PORT
GLB = os.path.join(REPO, "models", "school-gym-the-gym", "school-gym-the-gym.glb")
LOG = os.path.join(HERE, "probe_school-gym-the-gym.log")
ID = "school-gym-the-gym"
# G9 night roof-plane mask on school-gym-the-gym_night_roof_390x844.png (set from the render)
ROOF_RECT = (190, 405, 375, 450)
SHOT = lambda name: os.path.join(HERE, name + ".png")

# Section 3.2 / 10.1 as-built parameters (re-resolved against the live transform)
W, D, Ww, Dw, he, H = 9.00, 21.20, 8.534, 19.507, 6.858, 8.70
Lf, Lp, Lw, Lb = 9.904, 10.400, 9.554, 9.953
EYE = 1.60
R3 = round(1.90 * W, 3)                     # 17.100
R3D = round(R3 / math.sqrt(2.0), 3)         # 12.091
R4 = round(1.60 * (W * math.cos(math.radians(30)) + D * 0.5), 3)   # 29.430

JS_FIND = r"""
(() => {
  const scene = window.__rsw.scene;
  scene.updateMatrixWorld(true);
  const vis = (o) => { for (let n = o; n; n = n.parent) if (!n.visible) return false; return true; };
  let paint = null;
  scene.traverse(o => { if (o.isMesh && o.name === 'Gym_Paint' && vis(o)) paint = o; });
  if (!paint) return { found: false };
  let root = paint;
  while (root.parent && root.parent !== scene && root.parent.name !== 'building-overrides') root = root.parent;
  const V = root.position.constructor;
  const wp = new V(); root.getWorldPosition(wp);
  const wq = new root.quaternion.constructor(); root.getWorldQuaternion(wq);
  const fwd = new V(0, 0, -1).applyQuaternion(wq);
  let minx = 1e9, maxx = -1e9, miny = 1e9, maxy = -1e9, minz = 1e9, maxz = -1e9;
  const meshes = []; const nodes = [];
  root.traverse(o => {
    nodes.push(o.name || o.type);
    if (!o.isMesh) return;
    meshes.push(o.name);
    o.geometry.computeBoundingBox();
    const b = o.geometry.boundingBox;
    const v = new V();
    for (let i = 0; i < 8; i++) {
      v.set(i & 1 ? b.max.x : b.min.x, i & 2 ? b.max.y : b.min.y, i & 4 ? b.max.z : b.min.z);
      v.applyMatrix4(o.matrixWorld);
      minx = Math.min(minx, v.x); maxx = Math.max(maxx, v.x);
      miny = Math.min(miny, v.y); maxy = Math.max(maxy, v.y);
      minz = Math.min(minz, v.z); maxz = Math.max(maxz, v.z);
    }
  });
  return {
    found: true, rootName: root.name || root.type,
    rootWorldThree: [wp.x, wp.y, wp.z].map(v => +v.toFixed(3)),
    frontThree: [fwd.x, fwd.y, fwd.z].map(v => +v.toFixed(4)),
    rotationY: +root.rotation.y.toFixed(5),
    aabbThree: [minx, miny, minz, maxx, maxy, maxz].map(v => +v.toFixed(3)),
    meshes: meshes.sort(), nodeCount: nodes.length,
    preservedPresent: (() => {
      const old = ["Gym_Ground_Slab","Gym_Foundation","Gym_Body","Gym_Roof","Gym_Entry_Block","Gym_Entry_Pediment",
        "Gym_Door_Leaf_L","Gym_Door_Leaf_R","Gym_Step_1","Gym_Step_2","Gym_Step_3","Gym_Door_Lantern_L",
        "Gym_Door_Lantern_R","Gym_Name_Tablet"];
      for (let i = 1; i <= 5; i++) { old.push('Gym_Win_PosX_' + i); old.push('Gym_Win_NegX_' + i); }
      old.push("Gym_Back_Door","Gym_Back_Window","Gym_Gable_Vent","Gym_Weed_Front","Gym_Weed_Rear");
      const have = new Set();
      root.traverse(o => have.add(o.name));
      return { old: old.length, present: old.filter(n => have.has(n)).length, missing: old.filter(n => !have.has(n)) };
    })(),
    visible: vis(root),
    modelSource: (window.__rsw.modelSources || {})['building.school-gym-the-gym'] || null,
  };
})()
"""

JS_REPORT = r"""
(() => {
  const b = window.__rsw.buildingOverrides.report();
  const entry = (b.active || []).find(x => x.id === 'school-gym-the-gym') || null;
  const inactive = (b.inactive || []).filter(x => x.id === 'school-gym-the-gym');
  const mp = window.__rsw.modelPack.report();
  const allWarnings = b.warnings || [];
  return {
    entry, inactive,
    warnings: allWarnings,
    warningsForId: allWarnings.filter(w => JSON.stringify(w).includes('school-gym-the-gym')),
    removedBy: (b.removedBy || {})['school-gym-the-gym'] || null,
    colliders: {
      added: ((b.colliders && b.colliders.added) || []).includes('school-gym-the-gym'),
      skipped: ((b.colliders && b.colliders.skipped) || []).filter(x => x.id === 'school-gym-the-gym'),
    },
    modelsInScene: b.modelsInScene,
    modelPack: {
      loadedGym: (mp.loaded || []).includes('school-gym-the-gym'),
      failedGym: (mp.failed || []).filter(x => x.id === 'school-gym-the-gym'),
      warningsGym: (mp.warnings || []).filter(x => x.id === 'school-gym-the-gym'),
      warningsCount: (mp.warnings || []).length,
    },
  };
})()
"""

JS_CAMERA_HOOK = r"""
(() => {
  const rn = window.__rsw.renderer;
  if (!rn.__probePatched) {
    const orig = rn.render.bind(rn);
    rn.render = function (sc, cam) {
      const pv = window.__probeView;
      if (pv) {
        cam.position.set(pv.pos[0], pv.pos[1], pv.pos[2]);
        cam.lookAt(pv.look[0], pv.look[1], pv.look[2]);
        cam.updateMatrixWorld(true);
      }
      return orig(sc, cam);
    };
    rn.__probePatched = true;
  }
  return true;
})()
"""

JS_VIEW = r"""
(([pos, look]) => {
  window.__probeView = { pos, look };
  return { pos: pos.map(v => +v.toFixed(2)), look: look.map(v => +v.toFixed(2)) };
})
"""
JS_VIEW_CLEAR = "(() => { window.__probeView = null; return true; })()"
JS_WEATHER = "(() => { try { const w = window.__rsw.weather && window.__rsw.weather(); return w ? { kind: w.kind, intensity: +(w.intensity || 0).toFixed(2), lightDim: +(w.lightDim || 0).toFixed(2), rainRate: +(w.rainRate || 0).toFixed(2) } : null; } catch (e) { return null; } })()"
JS_CAM = "(() => { const c = window.__rsw.camera; const p = c.position; return { game_camera: [p.x, p.y, p.z].map(v => +v.toFixed(2)), probe_view: window.__probeView ? window.__probeView.pos.map(v => +v.toFixed(2)) : null }; })()"

JS_OBSTRUCT = r"""
(([pos, targets]) => {
  const scene = window.__rsw.scene;
  scene.updateMatrixWorld(true);
  let th = null;
  scene.traverse(o => { if (o.isMesh && o.name === 'Gym_Paint') th = o; });
  if (th) { while (th.parent && th.parent !== scene && th.parent.name !== 'building-overrides') th = th.parent; }
  const inTH = (o) => { for (let n = o; n; n = n.parent) { if (n === th) return true; } return false; };
  const vis = (o) => { for (let n = o; n; n = n.parent) if (n.visible === false) return false; return true; };
  const cand = [];
  scene.traverse(o => {
    if (!o.isMesh || !o.geometry || !o.geometry.attributes || !o.geometry.attributes.position) return;
    if (inTH(o) || !vis(o)) return;
    const nm = o.name || '';
    if (/^(sky|sun|moon|rain|snow|cloud)/i.test(nm)) return;
    if (!o.geometry.boundingBox) o.geometry.computeBoundingBox();
    if (!o.geometry.boundingBox) return;
    cand.push(o);
  });
  const col = (m, i) => [m[i], m[i + 1], m[i + 2]];
  const mul = (R, v) => [
    R[0][0] * v[0] + R[0][1] * v[1] + R[0][2] * v[2],
    R[1][0] * v[0] + R[1][1] * v[1] + R[1][2] * v[2],
    R[2][0] * v[0] + R[2][1] * v[1] + R[2][2] * v[2],
  ];
  const inv3 = (X, Y, Z) => {
    const a = X[0], b = Y[0], c = Z[0], d = X[1], e = Y[1], f = Z[1], g = X[2], h = Y[2], i = Z[2];
    const A = e * i - f * h, B = -(d * i - f * g), Cc = d * h - e * g;
    const det = a * A + b * B + c * Cc;
    if (Math.abs(det) < 1e-12) return null;
    const k = 1 / det;
    return [
      [A * k, (c * h - b * i) * k, (b * f - c * e) * k],
      [B * k, (a * i - c * g) * k, (c * d - a * f) * k],
      [Cc * k, (b * g - a * h) * k, (a * e - b * d) * k],
    ];
  };
  const slab = (o, d, mn, mx) => {
    let tmin = -1e9, tmax = 1e9;
    for (let a = 0; a < 3; a++) {
      const oo = o[a], dd = d[a];
      if (Math.abs(dd) < 1e-9) { if (oo < mn[a] || oo > mx[a]) return null; continue; }
      let t1 = (mn[a] - oo) / dd, t2 = (mx[a] - oo) / dd;
      if (t1 > t2) { const tt = t1; t1 = t2; t2 = tt; }
      if (t1 > tmin) tmin = t1;
      if (t2 < tmax) tmax = t2;
      if (tmin > tmax) return null;
    }
    return [tmin, tmax];
  };
  const triHit = (o, d, posArr, idx, tmin, tmax) => {
    const ntri = (idx ? idx.length : posArr.length / 3) / 3;
    let best = tmax;
    for (let f = 0; f < ntri; f++) {
      const i0 = idx ? idx[f * 3] : f * 3, i1 = idx ? idx[f * 3 + 1] : f * 3 + 1, i2 = idx ? idx[f * 3 + 2] : f * 3 + 2;
      const ax = posArr[i0 * 3], ay = posArr[i0 * 3 + 1], az = posArr[i0 * 3 + 2];
      const e1x = posArr[i1 * 3] - ax, e1y = posArr[i1 * 3 + 1] - ay, e1z = posArr[i1 * 3 + 2] - az;
      const e2x = posArr[i2 * 3] - ax, e2y = posArr[i2 * 3 + 1] - ay, e2z = posArr[i2 * 3 + 2] - az;
      const px = d[1] * e2z - d[2] * e2y, py = d[2] * e2x - d[0] * e2z, pz = d[0] * e2y - d[1] * e2x;
      const det = e1x * px + e1y * py + e1z * pz;
      if (Math.abs(det) < 1e-12) continue;
      const inv = 1 / det;
      const tx = o[0] - ax, ty = o[1] - ay, tz = o[2] - az;
      const u = (tx * px + ty * py + tz * pz) * inv;
      if (u < -1e-6 || u > 1 + 1e-6) continue;
      const qx = ty * e1z - tz * e1y, qy = tz * e1x - tx * e1z, qz = tx * e1y - ty * e1x;
      const v = (d[0] * qx + d[1] * qy + d[2] * qz) * inv;
      if (v < -1e-6 || u + v > 1 + 1e-6) continue;
      const t = (e2x * qx + e2y * qy + e2z * qz) * inv;
      if (t > tmin && t < best) best = t;
    }
    return best < tmax ? best : null;
  };
  const out = [];
  for (const T of targets) {
    const dx = T[0] - pos[0], dy = T[1] - pos[1], dz = T[2] - pos[2];
    const len = Math.hypot(dx, dy, dz);
    const d = [dx / len, dy / len, dz / len];
    const list = [];
    for (const o of cand) {
      const e = o.matrixWorld.elements;
      const RX = col(e, 0), RY = col(e, 4), RZ = col(e, 8), tt = col(e, 12);
      const bb = o.geometry.boundingBox;
      const mn = [bb.min.x, bb.min.y, bb.min.z], mx = [bb.max.x, bb.max.y, bb.max.z];
      const insts = o.isInstancedMesh ? o.count : 1;
      for (let ii = 0; ii < insts; ii++) {
        let X = RX, Y = RY, Z = RZ, t = tt;
        if (o.isInstancedMesh) {
          const ie = o.instanceMatrix.array, k = ii * 16;
          const ix = [ie[k], ie[k + 1], ie[k + 2]], iy = [ie[k + 4], ie[k + 5], ie[k + 6]], iz = [ie[k + 8], ie[k + 9], ie[k + 10]], it = [ie[k + 12], ie[k + 13], ie[k + 14]];
          X = [RX[0] * ix[0] + RY[0] * ix[1] + RZ[0] * ix[2], RX[1] * ix[0] + RY[1] * ix[1] + RZ[1] * ix[2], RX[2] * ix[0] + RY[2] * ix[1] + RZ[2] * ix[2]];
          Y = [RX[0] * iy[0] + RY[0] * iy[1] + RZ[0] * iy[2], RX[1] * iy[0] + RY[1] * iy[1] + RZ[1] * iy[2], RX[2] * iy[0] + RY[2] * iy[1] + RZ[2] * iy[2]];
          Z = [RX[0] * iz[0] + RY[0] * iz[1] + RZ[0] * iz[2], RX[1] * iz[0] + RY[1] * iz[1] + RZ[1] * iz[2], RX[2] * iz[0] + RY[2] * iz[1] + RZ[2] * iz[2]];
          t = [tt[0] + RX[0] * it[0] + RY[0] * it[1] + RZ[0] * it[2], tt[1] + RX[1] * it[0] + RY[1] * it[1] + RZ[1] * it[2], tt[2] + RX[2] * it[0] + RY[2] * it[1] + RZ[2] * it[2]];
        }
        const Ri = inv3(X, Y, Z);
        if (!Ri) continue;
        const oL = mul(Ri, [pos[0] - t[0], pos[1] - t[1], pos[2] - t[2]]);
        const dL = mul(Ri, d);
        const hit = slab(oL, dL, mn, mx);
        if (!hit) continue;
        if (hit[1] < 0.05 || hit[0] >= len - 0.10) continue;
        list.push({ o, oL, dL, t0: Math.max(hit[0], 0.05), t1: Math.min(hit[1], len - 0.10) });
      }
    }
    list.sort((a, b) => a.t0 - b.t0);
    let best = null;
    for (const c of list) {
      if (best && c.t0 >= best.dist) break;
      const o = c.o;
      const posArr = (o.geometry.attributes.position.array);
      const idx = o.geometry.index ? o.geometry.index.array : null;
      const td = triHit(c.oL, c.dL, posArr, idx, c.t0, best ? Math.min(c.t1, best.dist) : c.t1);
      if (td == null) continue;
      let parent = '';
      if (o.parent && o.parent !== scene) parent = o.parent.name || o.parent.type || '';
      best = {
        object: o.name || o.type, parent: parent, instanced: !!o.isInstancedMesh,
        dist: +td.toFixed(2),
        point: [pos[0] + d[0] * td, pos[1] + d[1] * td, pos[2] + d[2] * td].map(v => +v.toFixed(2)),
      };
    }
    out.push({ target: T.map(v => +v.toFixed(2)), blocked: best });
  }
  return out;
})
"""


def set_tod(page, target, log):
    for _ in range(8):
        cur = page.evaluate("window.__rsw.timeOfDay")
        if cur == target:
            return cur
        page.keyboard.press("t")
        page.wait_for_timeout(180)
    cur = page.evaluate("window.__rsw.timeOfDay")
    log("timeOfDay wanted %s got %s" % (target, cur))
    return cur


def add(p, q, k=1.0):
    return [p[i] + q[i] * k for i in range(3)]


def resolve_arms(C, G, f, l, r):
    """Ledger 10.1 arms from the live transform (C, g, f, l, r).
    Returns dicts with pos, look, eye offset from g, horizontal distance to the
    look point, anchor distance, signed angle down (negative = up) and the
    formula text that produced each value."""
    c_w = round((Lw - Lb) / 2.0, 4)
    Wc = add(C, f, c_w)
    ground_y = G + EYE
    roof_y = G + H + 2.60

    def at_y(p, y):
        return [p[0], y, p[2]]

    s_pos = at_y(add(C, f, 24.304), ground_y)
    s_look = at_y(C, G + H / 2.0)
    fc_pos = at_y(add(C, f, 12.694), ground_y)
    fc_look = at_y(add(C, f, Lw), G + he / 2.0)
    lw_pos = at_y(add(Wc, l, Ww / 2.0 + 31.211), ground_y)
    lw_look = at_y(add(Wc, l, Ww / 2.0), G + he / 2.0)
    rw_pos = at_y(add(Wc, r, Ww / 2.0 + 31.211), ground_y)
    rw_look = at_y(add(Wc, r, Ww / 2.0), G + he / 2.0)
    bk_pos = at_y(add(C, f, -24.354), ground_y)
    bk_look = at_y(add(C, f, -Lb), G + he / 2.0)
    rr_pos = at_y(add(add(C, f, -R3D), r, R3D), roof_y)
    rl_pos = at_y(add(add(C, f, -R3D), l, R3D), roof_y)
    rf_look = at_y(C, G + 0.75 * H)
    h_pos = at_y(add(add(C, f, R4 * math.cos(math.radians(30))), l, R4 * math.sin(math.radians(30))), ground_y)

    raw = [
        ("street", s_pos, s_look, EYE,
         "24.304 m from anchor (Lf + K*W = 9.904 + 14.40); 14.40 m off front roof eave"),
        ("front_close", fc_pos, fc_look, EYE,
         "12.694 m from anchor (Lp + 2.50 = 10.194 + 2.50, ledger 10.1); as-built Step_1 front plane z -10.400, so 2.294 m off the as-built frontmost step and 3.140 m to the wall"),
        ("left", lw_pos, lw_look, EYE,
         "35.478 m from anchor (K*Dw + Ww/2 = 31.211 + 4.267); 31.211 m off left side wall (K*Dw)"),
        ("right", rw_pos, rw_look, EYE,
         "35.478 m from anchor (K*Dw + Ww/2 = 31.211 + 4.267); 31.211 m off right side wall (K*Dw)"),
        ("back", bk_pos, bk_look, EYE,
         "24.354 m from anchor (Lb + K*W = 9.954 + 14.40); 14.40 m off back wall (K*W)"),
        ("roof", rr_pos, rf_look, H + 2.60,
         "17.10 m from anchor (R3 = 1.90W) on the rear-right 45 deg diagonal (C - f*12.091 + r*12.091)"),
        ("roof_left", rl_pos, rf_look, H + 2.60,
         "17.10 m from anchor (R3 = 1.90W) on the rear-left 45 deg diagonal (C - f*12.091 + l*12.091)"),
        ("34", h_pos, s_look, EYE,
         "29.430 m from anchor (R4 = 1.60*(W*cos30 + D*sin30)) = C + f*25.487 + l*14.715, 30 deg off front axis (SW)"),
    ]
    arms = []
    for label, pos, look, eye_off, formula in raw:
        hd = math.hypot(pos[0] - look[0], pos[2] - look[2])
        ad = math.hypot(pos[0] - C[0], pos[2] - C[2])
        ang_down = round(math.degrees(math.atan2(pos[1] - look[1], hd)), 2)
        arms.append({
            "label": label, "pos": pos, "look": look,
            "eye_above_g": round(eye_off, 2), "eye_y": round(pos[1], 3),
            "height": ("eye g + %.2f" % eye_off) if eye_off == EYE else ("camera g + %.2f (H + 2.60)" % eye_off),
            "distance": formula, "anchor_dist_m": round(ad, 3),
            "horiz_to_look_m": round(hd, 3), "angle_down_deg": ang_down,
            "angle_text": "%s %.2f" % (("up" if ang_down < 0 else "down"), abs(ang_down)),
        })
    return arms


def print_arms():
    """Print the resolved arm table from the last log's live transform."""
    payload = {}
    if os.path.exists(LOG):
        for line in open(LOG, encoding="utf-8"):
            if line.startswith("PAYLOAD "):
                payload = json.loads(line[len("PAYLOAD "):])
                break
    pp = payload.get("params", {})
    C = pp.get("C", [2782.9, -1.052, 2121.8])
    G = pp.get("g", C[1])
    f = pp.get("f", [0.2974, 0.0, 0.9548])
    l = pp.get("l", [-0.9548, 0.0, 0.2974])
    r = pp.get("r", [0.9548, 0.0, -0.2974])
    arms = resolve_arms(C, G, f, l, r)
    ledger = {"street": (1.60, 24.304, -6.46), "front_close": (1.60, 12.694, -30.20),
              "left": (1.60, 35.478, -3.35), "right": (1.60, 35.478, -3.35),
              "back": (1.60, 24.354, -7.24), "roof": (11.30, 17.100, 15.60),
              "roof_left": (11.30, 17.100, 15.60), "34": (1.60, 29.430, -5.34)}
    print("RESOLVED ARMS (ledger 10.1) from C=%s g=%.3f f=%s l=%s r=%s" % (C, G, f, l, r))
    ok = True
    for a in arms:
        ex_off, ex_dist, ex_ang = ledger[a["label"]]
        good = (abs(a["eye_above_g"] - ex_off) < 0.005 and abs(a["anchor_dist_m"] - ex_dist) < 0.005
                and abs(a["angle_down_deg"] - ex_ang) < 0.02)
        ok = ok and good
        print("%-11s pos [%8.3f, %7.3f, %8.3f]  eye y %.3f = g %.3f + %.2f  anchor %.3f m  to look %.3f m  angle %+.2f deg down (%s)  ledger %+.2f / %.3f m  %s"
              % (a["label"], a["pos"][0], a["pos"][1], a["pos"][2], a["eye_y"], G, a["eye_above_g"],
                 a["anchor_dist_m"], a["horiz_to_look_m"], a["angle_down_deg"], a["angle_text"], ex_ang, ex_dist,
                 "MATCH" if good else "MISMATCH"))
        print("            look [%8.3f, %7.3f, %8.3f]  %s" % (a["look"][0], a["look"][1], a["look"][2], a["distance"]))
    print("ARMS_%s" % ("OK" if ok else "MISMATCH"))
    return 0 if ok else 1


def main():
    if "--arms" in sys.argv:
        sys.exit(print_arms())
    import numpy as np
    from PIL import Image
    t0 = time.time()
    lines = []

    def log(*a):
        s = "%.1f %s" % (time.time() - t0, " ".join(str(x) for x in a))
        print(s, flush=True)
        lines.append(s)

    glb_bytes = open(GLB, "rb").read()
    glb_sha = hashlib.sha256(glb_bytes).hexdigest()
    log("local GLB", len(glb_bytes), glb_sha)
    srv = subprocess.Popen([sys.executable, "-m", "http.server", str(PORT), "--bind", "127.0.0.1"],
                           cwd=REPO, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    errors = []
    fetched = {}
    payload = {}
    try:
        time.sleep(1.5)
        with sync_playwright() as p:
            browser = p.chromium.launch(args=["--enable-unsafe-swiftshader"])
            page = browser.new_page(viewport={"width": 390, "height": 844})
            page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.add_init_script(
                "try { if (!localStorage.getItem('rsw.survival.v2')) localStorage.setItem('rsw.survival.v2',"
                " JSON.stringify({ version: 2, seed: 439041101, day: 1 })); } catch (e) {}")

            def on_response(resp):
                if "school-gym-the-gym.glb" in resp.url:
                    try:
                        body = resp.body()
                        fetched["url"] = resp.url
                        fetched["status"] = resp.status
                        fetched["bytes"] = len(body)
                        fetched["sha256"] = hashlib.sha256(body).hexdigest()
                    except Exception as e:
                        fetched["error"] = str(e)
            page.on("response", on_response)
            page.goto(URL, wait_until="load")
            log("page loaded (real /index.html, 390x844)")
            page.wait_for_function("window.__rsw && window.__rsw.scene", timeout=120000)
            page.wait_for_function(
                "(() => { const l = window.__rswLoad; return !l || l.state === 'ready' || l.state === 'dismissed'; })()",
                timeout=180000)
            page.evaluate("(() => { const l = window.__rswLoad; if (l && l.state === 'ready') l.dismiss(); })()")
            page.wait_for_timeout(1200)
            page.wait_for_function("!document.getElementById('load-screen')", timeout=20000)
            log("load screen dismissed")
            for _ in range(100):
                page.evaluate("(() => { const t = document.getElementById('title'); if (t && t.classList.contains('open')) document.getElementById('free-btn').click(); })()")
                if not page.evaluate("document.getElementById('title').classList.contains('open')"):
                    break
                page.wait_for_timeout(200)
            page.wait_for_function("!document.getElementById('title').classList.contains('open')", timeout=30000)
            log("free play started")
            page.wait_for_timeout(1000)
            # walk the player to the gym lot so the proximity streamer loads the rebuilt GLB
            log("setPlayerPos near gym lot ->", page.evaluate("(() => { window.__rsw.setPlayerPos(2802.9, -2101.8, 0); if (window.__rsw.setPlayerV) window.__rsw.setPlayerV(0); return true; })()"))
            page.wait_for_function(
                "(() => { let ok = false; const sc = window.__rsw.scene; if (sc) sc.traverse(o => { if (o.isMesh && o.name === 'Gym_Paint') ok = true; }); return ok; })()",
                timeout=300000)
            log("gym GLB in town (proximity load)")
            page.wait_for_timeout(1200)
            # park the player far out of every frame (no prop is hidden; player is the probe's own avatar)
            page.evaluate("(() => { window.__rsw.setPlayerPos(2000.0, -1000.0, 0); if (window.__rsw.setPlayerV) window.__rsw.setPlayerV(0); return true; })()")
            page.wait_for_timeout(600)
            found = page.evaluate(JS_FIND)
            log("building in scene:", json.dumps(found))
            payload["building"] = found
            payload["fetched"] = fetched
            if not found.get("found"):
                raise RuntimeError("school-gym-the-gym not found in scene")
            rep = page.evaluate(JS_REPORT)
            log("E6 report:", json.dumps(rep))
            payload["report"] = rep

            C = found["rootWorldThree"]
            G = C[1]
            f = found["frontThree"]
            # l = f x up = (-f_z, 0, f_x); r = -l
            l = [-f[2], 0.0, f[0]]
            r = [-l[0], 0.0, -l[2]]
            c_w = (Lw - Lb) / 2.0
            Wc = add(C, f, c_w)
            params = {"C": C, "g": G, "f": f, "l": [round(v, 4) for v in l], "r": [round(v, 4) for v in r],
                      "W": W, "D": D, "Ww": Ww, "Dw": Dw, "he": he, "H": H,
                      "Lf": Lf, "Lp": Lp, "Lp_ledger": 10.194, "Lw": Lw, "Lb": Lb, "c_w": round(c_w, 4),
                      "Wc": [round(v, 3) for v in Wc], "R3": R3, "R3_diag": R3D, "R4": R4,
                      "eye": EYE, "eye_y": round(G + EYE, 3), "K": 1.60, "fov_v_deg": 68.1, "fov_h_deg": 34.7, "viewport": [390, 844]}
            log("camera params:", json.dumps(params))
            payload["params"] = params
            page.evaluate(JS_CAMERA_HOOK)
            log("probe camera hook installed on window.__rsw.renderer.render (no game file edited; nothing hidden)")

            def loc(sx, sy, sz):
                # spec local (x viewer-left, y up, z front=-Z) -> world
                return add(add(add(C, l, sx), f, -sz), [0.0, 1.0, 0.0], sy)

            def grid(xs, ys, zs):
                return [[round(v, 2) for v in loc(x, y, z)] for x in xs for y in ys for z in zs]

            T_FRONT = grid([0.0, -2.75, 2.75], [1.0, 2.6, 4.2, 6.0], [-Lw])
            T_DOOR = grid([0.0, -1.2, 1.2], [0.8, 1.8, 2.8, 3.4], [-Lw])
            T_LEFT = grid([-Ww / 2], [1.0, 2.6, 4.2, 6.0], [-6.0, -2.0, 2.0, 6.0, 9.0])
            T_RIGHT = grid([Ww / 2], [1.0, 2.6, 4.2, 6.0], [-6.0, -2.0, 2.0, 6.0, 9.0])
            T_BACK = grid([0.0, -2.70, 0.0, 2.75], [1.0, 2.6, 4.2, 6.0, 7.4], [Lb])
            T_ROOF = (grid([-2.0, 0.0, 2.0], [8.70], [-6.0, 0.2, 6.0]) +
                      grid([-3.0, 3.0], [7.2, 6.9], [-6.0, 0.2, 6.0]) +
                      grid([0.0], [7.4], [Lb]))
            T_34 = T_FRONT + grid([-Ww / 2], [1.0, 3.0, 5.4], [-6.0, 0.0, 6.0])

            def shot(label, pos, look, hgt, dist, ang, targets):
                return (label, pos, look, hgt, dist, ang, targets)

            arms = {a["label"]: a for a in resolve_arms(C, G, f, l, r)}
            SHOTS = [(lab, arms[lab], tg) for lab, tg in (
                ("street", T_FRONT), ("front_close", T_DOOR), ("left", T_LEFT), ("right", T_RIGHT),
                ("back", T_BACK), ("roof", T_ROOF), ("roof_left", T_ROOF), ("34", T_34))]
            for label, arm, targets in SHOTS:
                pos, look = arm["pos"], arm["look"]
                hgt, dist, ang_d = arm["height"], arm["distance"], arm["angle_down_deg"]
                for tod, tag in (("Noon", "day"), ("Night", "night")):
                    set_tod(page, tod, log)
                    page.wait_for_timeout(3800 if tod == "Night" else 3200)
                    name = "school-gym-the-gym_%s_%s_390x844" % (tag, label)
                    v = page.evaluate(JS_VIEW, [pos, look])
                    page.wait_for_timeout(900)
                    cam = page.evaluate(JS_CAM)
                    wx = page.evaluate(JS_WEATHER)
                    todnow = page.evaluate("window.__rsw.timeOfDay")
                    page.screenshot(path=SHOT(name))
                    im = Image.open(SHOT(name))
                    log("SHOT %s: pos %s look %s; eye/camera y %.3f = g %.3f + %.2f (%s); distance %s; angle %+.2f deg down (%s); preset %s; weather %s; render camera %s; %dx%d"
                        % (name, json.dumps(v["pos"]), json.dumps(v["look"]), arm["eye_y"], G, arm["eye_above_g"], hgt, dist, ang_d, arm["angle_text"], todnow, json.dumps(wx), json.dumps(cam), im.size[0], im.size[1]))
                    hits = page.evaluate(JS_OBSTRUCT, [pos, targets])
                    blocked = {}
                    for h in hits:
                        b = h.get("blocked")
                        if not b:
                            continue
                        e = blocked.setdefault(b["object"], {"object": b["object"], "parent": b["parent"],
                                                             "rays_blocked": 0, "nearest_dist_m": 1e9, "nearest_point": None})
                        e["rays_blocked"] += 1
                        if b["dist"] < e["nearest_dist_m"]:
                            e["nearest_dist_m"] = b["dist"]
                            e["nearest_point"] = b["point"]
                    blist = []
                    for k2, e in sorted(blocked.items(), key=lambda kv: kv[1]["nearest_dist_m"]):
                        pt = e["nearest_point"]
                        df = (pt[0] - C[0]) * f[0] + (pt[2] - C[2]) * f[2]
                        dl = (pt[0] - C[0]) * l[0] + (pt[2] - C[2]) * l[2]
                        side = []
                        if df > D / 2.0:
                            side.append("front side, %.1f m in front of front wall" % (df - D / 2.0))
                        elif df < -D / 2.0:
                            side.append("back side, %.1f m behind back wall" % (-df - D / 2.0))
                        if dl > W / 2.0:
                            side.append("left side, %.1f m outside left wall" % (dl - W / 2.0))
                        elif dl < -W / 2.0:
                            side.append("right side, %.1f m outside right wall" % (-dl - W / 2.0))
                        if not side:
                            side.append("above/inside footprint (df %.1f, dl %.1f, y %.1f)" % (df, dl, pt[1] - G))
                        e["axis"] = "; ".join(side)
                        e["nearest_dist_m"] = round(e["nearest_dist_m"], 2)
                        e["targets_blocked"] = "%d/%d target rays" % (e["rays_blocked"], len(targets))
                        e["proof_moves_to"] = "QA day renders + atlas (G13 sides, G7/G9 roof)"
                        blist.append(e)
                        log("  OBSTRUCTION %s: axis [%s]; nearest %.2f m from the camera at %s; blocks %s; proof moves to %s"
                            % (k2, e["axis"], e["nearest_dist_m"], json.dumps(pt), e["targets_blocked"], e["proof_moves_to"]))
                    if not blist:
                        log("  obstructions: none (%d/%d target rays clear)" % (len(targets), len(targets)))
                    payload.setdefault("shots", {})[name] = {"label": label, "pos": [round(x, 2) for x in pos], "look": [round(x, 2) for x in look],
                                                              "eye_y": arm["eye_y"], "g": G, "eye_above_g": arm["eye_above_g"],
                                                              "height": hgt, "distance": dist, "anchor_dist_m": arm["anchor_dist_m"],
                                                              "horiz_to_look_m": arm["horiz_to_look_m"],
                                                              "angle_down_deg": ang_d, "angle_text": arm["angle_text"], "preset": todnow,
                                                              "weather": wx, "camera_three": cam, "size": list(im.size), "obstructions": blist}
            page.evaluate(JS_VIEW_CLEAR)
            browser.close()
        log("fetched GLB:", json.dumps(fetched))
        log("match local GLB:", fetched.get("sha256") == glb_sha and fetched.get("bytes") == len(glb_bytes))
        log("errors:", len(errors), errors[:5])
        payload["errors"] = errors[:10]
        payload["glb_sha_match"] = (fetched.get("sha256") == glb_sha)
        im = Image.open(SHOT("school-gym-the-gym_night_roof_390x844")).convert("L")
        x0, y0, x1, y1 = ROOF_RECT
        arr = np.asarray(im.crop((x0, y0, x1, y1)), dtype=np.float32)
        roofstat = {"shot": "school-gym-the-gym_night_roof_390x844.png", "rect": list(ROOF_RECT),
                    "rect_note": "visible gym barrel-roof plane (near slope, standing seams) only; excludes the frozen HighSchool roof above, the gable wall, eave, ground and HUD",
                    "median": round(float(np.median(arr)), 2),
                    "share_above_18_pct": round(float((arr > 18).mean() * 100.0), 1),
                    "p10": round(float(np.percentile(arr, 10)), 2),
                    "p90": round(float(np.percentile(arr, 90)), 2)}
        log("G9 night roof plane:", json.dumps(roofstat))
        payload["roofNight"] = roofstat
    except Exception as e:
        log("PROBE_ERROR", repr(e))
        payload["probe_error"] = repr(e)
    finally:
        srv.terminate()
    payload["log"] = lines
    with open(LOG, "w", encoding="utf-8") as fh:
        fh.write("SCHOOL-GYM-THE-GYM PHONE PROBE 390x844 day + night (E1-E6), bar Section 5 option 2: no prop hiding, Section 5.1 arms\n")
        fh.write("local GLB: %s bytes sha256 %s\n" % (len(glb_bytes), glb_sha))
        fh.write("E5 lineup (shoot_lineup.py, renders/school-gym-the-gym/lineup.html; committed record renders/school-gym-the-gym/shoot_lineup.log) is embedded below\n")
        fh.write("\n".join(lines) + "\n")
        e5 = os.path.join(HERE, "shoot_lineup.log")
        fh.write("--- E5 LINEUP RECORD (renders/school-gym-the-gym/shoot_lineup.log) ---\n")
        fh.write(open(e5, encoding="utf-8").read() if os.path.exists(e5) else "MISSING renders/school-gym-the-gym/shoot_lineup.log\n")
        fh.write("--- END E5 LINEUP RECORD ---\n")
        fh.write("PAYLOAD " + json.dumps(payload) + "\n")
        fh.write("PROBE_DONE\n")
    print("PROBE_DONE")


if __name__ == "__main__":
    main()
