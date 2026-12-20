"""Redrock-fuel proof: real-game 390x844 phone probe, day and night, with the
rebuilt building in place in the town (evidence E1-E6, bar rule fec2f101).

Rule (docs/building-audit-bar.md Section 5, option 2): NO world-dressing prop
is hidden, culled or excluded in any shot. Every shot is taken from a spot a
player can stand on, on the Section 5.1 camera arms resolved for this
building from its placement row and loaded world bounds; if frozen dressing
blocks the target, the shot shows it and the log names the blocking object,
its axis (where it stands relative to the building) and its distance.

Runs the real web/index.html + web/game.js in Playwright (Chromium, software
WebGL), dismisses the load screen and title overlay, waits for the rebuilt
redrock-fuel GLB (root `building-model-redrock-fuel`, `RedrockFuel_Paint`) to load into
the town, reads its live placement and world bounds from the scene, sets the
free-skate time of day with the game's own T key (Noon = day, Night = night),
and screenshots the real page at 390 x 844:
  redrock-fuel_{day,night}_street_390x844.png       E1 street
  redrock-fuel_{day,night}_front_close_390x844.png  E1-close (3.50 m off the door step plane, C + f*3.10, look g+1.55, 0.70 deg down, frame 2.56 m)
  redrock-fuel_{day,night}_left_390x844.png         E2 left  (store west side, K*Dw off the wall plane)
  redrock-fuel_{day,night}_right_390x844.png        E2 right (store east side, K*Dw off the wall plane)
  redrock-fuel_{day,night}_back_390x844.png         E2 back  (store back wall, K*W off the back plane)
  redrock-fuel_{day,night}_roof_390x844.png         E3 roof rear-right (H + 2.60 m high)
  redrock-fuel_{day,night}_roof_left_390x844.png    E3 roof rear-left  (H + 2.60 m high)
  redrock-fuel_{day,night}_34_390x844.png           E4 three-quarter SW, eye 1.60 m
E5 line-up shots (redrock-fuel_lineup_{day,night}_390x844.png) are taken by
shoot_lineup.py from renders/redrock-fuel/lineup.html; the committed E5 record
is renders/redrock-fuel/shoot_lineup.log (fixed camera pos/look/fov, both
presets, weather, four measured pixel boxes, redrock-fuel >= 120 px wide,
zero overlap); this probe log embeds that record as the E5 section.
Camera arms (docs/building-audit-bar.md Section 5.1, resolved for THIS building):
C = placement anchor on the ground (rootWorldThree), f = horizontal front
vector (frontThree), l = f x up, eye e = 1.60 m, K = 1.60. W, D, H = measured
from the loaded world AABB of the rebuilt GLB in its own frame; model planes
from the spec / layout (spec +X = sheet-left = west = viewer's left off the
street, front = -Z): Ww = 18.00 (overall width x -9..+9, canopy edge), Dw = 16.00
(overall depth z -8..+8), he = 5.20 (canopy top / eave line),
Lf = 8.00 (canopy front roof edge plane z -8.0), Lp = -0.40 (step plane =
Store_Door_Threshold front face z +0.40, Q14 ruling), Lw = -1.00 (storefront
wall plane z +1.0, 1.0 m behind the anchor), Lb = 7.70 (store back wall plane
z +7.70, as-built recessed back wall), c_w = (Lw - Lb)/2 = -4.35, Wc = C + f*c_w
(store centre),
R3 = 1.90W, R4 = 1.60*(W*cos30 + D*sin30). The resolved values are logged in
the camera params line. No fixed world coordinate from another building is used.
Views place the page camera in the same scene through a probe-only hook on
window.__rsw.renderer.render (no game file is edited, nothing is hidden); the
player is parked out of frame by setPlayerPos.
Obstruction log: for each shot a set of target points on the building surface
is ray-cast against every other visible mesh in the scene (incl. instanced
meshes); the nearest mesh in front of a target is an obstruction, logged with
object name, axis (side of the building + distance outside the wall) and
distance from the camera.
M26: every shot logs the live game light rig (time of day, grade phase and
exposure, sun / hemisphere / fill / bounce, material and neutral Col) and the
surface ROI medians in RGB (median, mean, share > 18 sRGB, share <= 10) for the
door region (front_close) and the east wall (right, day + night), projected
from the model planes through the live camera and logged with the rect used.
Whole-frame luma is logged for reference only and is NOT surface proof; the
QA frontal-sun renders in render_shots.py are not evidence. The probe adds no
light and changes no preset: it uses the same T-key Noon/Night path as the
fire-station, town-hall and country-church probes.
G9: night roof-plane median luma and share above 18 sRGB measured on the
night roof shot inside ROOF_RECT (log the rect and whether an obstruction
covers it).
E6: buildingOverrides.report() entry for redrock-fuel, warnings, removedBy,
colliders, modelsInScene, modelSources; fetched GLB URL/bytes/SHA-256 against
models/redrock-fuel/redrock-fuel.glb.
Repo-relative paths only; log written to renders/redrock-fuel/probe-redrock-fuel.log.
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
PORT = 8817
URL = "http://127.0.0.1:%d/index.html" % PORT
GLB = os.path.join(REPO, "models", "redrock-fuel", "redrock-fuel.glb")
LOG = os.path.join(HERE, "probe-redrock-fuel.log")
ROOF_RECT = (150, 330, 260, 420)   # fallback only; set from the projected roof points on the night roof shot
SHOT = lambda name: os.path.join(HERE, name + ".png")

# Section 5.1 arms: resolved in main() from this building's own placement row
# (redrock-fuel: anchor (2476.8, -2668.4), yaw 258.4, footprint [24, 16],
# clear [43, 24], pad 1.0, yOffset -0.03) and the loaded GLB world bounds.
C = (0.0, 0.0, 0.0); G = 0.0; F = (0.0, 0.0, -1.0); L = (0.0, 0.0, 1.0)
W = D = Ww = Dw = he = H = 0.0
Lf = Lp = Lw = Lb = 0.0
EYE = 1.60
R4 = R3 = 0.0
CW = 0.0
SHOTS = []


def _pt(df, dl, y):
    """World point: df metres toward the front from the building centre, dl metres to sheet-left."""
    return [C[0] + F[0] * df + L[0] * dl, G + y, C[2] + F[2] * df + L[2] * dl]


JS_FIND = r"""
(() => {
  const scene = window.__rsw.scene;
  scene.updateMatrixWorld(true);
  const vis = (o) => { for (let n = o; n; n = n.parent) if (!n.visible) return false; return true; };
  let paint = null;
  scene.traverse(o => { if (o.isMesh && o.name === 'RedrockFuel_Paint' && vis(o)) paint = o; });
  if (!paint) return { found: false };
  let root = paint;
  while (root.parent && root.parent !== scene && root.parent.name !== 'building-overrides') root = root.parent;
  const V = root.position.constructor;
  const wp = new V(); root.getWorldPosition(wp);
  const wq = new root.quaternion.constructor(); root.getWorldQuaternion(wq);
  const fwd = new V(0, 0, -1).applyQuaternion(wq);
  let minx = 1e9, maxx = -1e9, miny = 1e9, maxy = -1e9, minz = 1e9, maxz = -1e9;
  let lminx = 1e9, lmaxx = -1e9, lminy = 1e9, lmaxy = -1e9, lminz = 1e9, lmaxz = -1e9;
  const inv = root.matrixWorld.clone().invert();
  const meshes = [];
  root.traverse(o => {
    if (!o.isMesh) return;
    meshes.push(o.name);
    o.geometry.computeBoundingBox();
    const b = o.geometry.boundingBox;
    const v = new V();
    const w = new V();
    for (let i = 0; i < 8; i++) {
      v.set(i & 1 ? b.max.x : b.min.x, i & 2 ? b.max.y : b.min.y, i & 4 ? b.max.z : b.min.z);
      v.applyMatrix4(o.matrixWorld);
      minx = Math.min(minx, v.x); maxx = Math.max(maxx, v.x);
      miny = Math.min(miny, v.y); maxy = Math.max(maxy, v.y);
      minz = Math.min(minz, v.z); maxz = Math.max(maxz, v.z);
      w.copy(v).applyMatrix4(inv);
      lminx = Math.min(lminx, w.x); lmaxx = Math.max(lmaxx, w.x);
      lminy = Math.min(lminy, w.y); lmaxy = Math.max(lmaxy, w.y);
      lminz = Math.min(lminz, w.z); lmaxz = Math.max(lmaxz, w.z);
    }
  });
  return {
    found: true, rootName: root.name || root.type,
    rootWorldThree: [wp.x, wp.y, wp.z].map(v => +v.toFixed(3)),
    frontThree: [fwd.x, fwd.y, fwd.z].map(v => +v.toFixed(4)),
    rotationY: +root.rotation.y.toFixed(5),
    aabbThree: [minx, miny, minz, maxx, maxy, maxz].map(v => +v.toFixed(3)),
    localAabb: [lminx, lminy, lminz, lmaxx, lmaxy, lmaxz].map(v => +v.toFixed(4)),
    meshes: meshes.sort(), visible: vis(root),
    modelSource: (window.__rsw.modelSources || {})['building.redrock-fuel'] || null,
  };
})()
"""

JS_REPORT = r"""
(() => {
  const b = window.__rsw.buildingOverrides.report();
  const entry = (b.active || []).find(x => x.id === 'redrock-fuel') || null;
  const inactive = (b.inactive || []).filter(x => x.id === 'redrock-fuel');
  const mp = window.__rsw.modelPack.report();
  return {
    entry, inactive,
    warnings: b.warnings || [],
    removedBy: (b.removedBy || {})['redrock-fuel'] || null,
    colliders: {
      added: ((b.colliders && b.colliders.added) || []).includes('redrock-fuel'),
      skipped: ((b.colliders && b.colliders.skipped) || []).filter(x => x.id === 'redrock-fuel'),
    },
    modelsInScene: b.modelsInScene,
    modelPack: {
      loadedTH: (mp.loaded || []).includes('redrock-fuel'),
      failedTH: (mp.failed || []).filter(x => x.id === 'redrock-fuel'),
      warningsTH: (mp.warnings || []).filter(x => x.id === 'redrock-fuel'),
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

JS_LIGHTS = r"""
(() => {
  const rn = window.__rsw.renderer, sc = window.__rsw.scene;
  const out = { timeOfDay: window.__rsw.timeOfDay, grade: window.__rsw.grade || {}, exposure: +rn.toneMappingExposure.toFixed(3), lights: [], env: null, material: null };
  sc.traverse(o => {
    if (o.isLight) out.lights.push({ type: o.type, color: '#' + o.color.getHexString(), intensity: +o.intensity.toFixed(3),
      pos: [o.position.x, o.position.y, o.position.z].map(v => +v.toFixed(2)),
      ground: o.groundColor ? '#' + o.groundColor.getHexString() : null, visible: o.visible });
  });
  out.env = { environment: !!sc.environment, intensity: sc.environmentIntensity !== undefined ? +sc.environmentIntensity.toFixed(3) : null };
  sc.traverse(o => { if (o.isMesh && o.name === 'RedrockFuel_Paint') { const m = o.material; out.material = { type: m.type, color: '#' + m.color.getHexString(), roughness: m.roughness, metalness: m.metalness, specularIntensity: m.specularIntensity, vertexColors: m.vertexColors, map: !!m.map }; } });
  try { out.weather = window.__rsw.weather ? window.__rsw.weather() : null; } catch (e) {}
  return out;
})
"""

DOOR_INTENT = ("Q14 door-close intent: this E1-close arm is a door close shot on purpose; camera C + f*(Lp + 3.50) = C + f*%.2f, 3.50 m off the step plane (Lp %.2f), %.2f m to the storefront wall plane (Lw %.2f), look g+1.55, 0.70 deg down, frame 2.56 m wide x 5.55 m tall at the wall; it must show the door pair (1.80 m, 2 leaves) with handles, mid-rails, door poster area, threshold and brick wainscot clearly under the Noon and Night presets; the display windows and front-left lantern are covered by E1 street, E2 and E4, not this arm.")

JS_PROJ = r"""
((pts) => {
  const cam = window.__rsw.camera;
  const V = cam.position.constructor;
  const W = window.innerWidth, H = window.innerHeight;
  let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9;
  for (const p of pts) {
    const v = new V(p[0], p[1], p[2]).project(cam);
    const px = (v.x + 1) / 2 * W, py = (1 - v.y) / 2 * H;
    x0 = Math.min(x0, px); x1 = Math.max(x1, px);
    y0 = Math.min(y0, py); y1 = Math.max(y1, py);
  }
  return [x0, y0, x1, y1].map(v => +v.toFixed(1));
})
"""

JS_OBSTRUCT = r"""
(([pos, targets]) => {
  const scene = window.__rsw.scene;
  scene.updateMatrixWorld(true);
  let th = null;
  scene.traverse(o => { if (o.isMesh && o.name === 'RedrockFuel_Paint') th = o; });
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
  // Moller-Trumbore: nearest triangle hit along local ray o + t*d (d not normalised -> t is the world distance)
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


def side_of(point):
    """Axis of an obstruction point relative to the building: side name + how far outside the bound."""
    dx, dy, dz = point[0] - C[0], point[1] - G, point[2] - C[2]
    df = dx * F[0] + dz * F[2]
    dl = dx * L[0] + dz * L[2]
    front, back, half_w = D / 2.0, D / 2.0, W / 2.0
    names = []
    if df > front:
        names.append("front side, %.1f m in front of the front bounds" % (df - front))
    elif df < -back:
        names.append("back side, %.1f m behind the back bounds" % (-df - back))
    if dl > half_w:
        names.append("left side, %.1f m outside the left bounds" % (dl - half_w))
    elif dl < -half_w:
        names.append("right side, %.1f m outside the right bounds" % (-dl - half_w))
    if not names:
        names.append("above/inside the footprint (df %.1f, dl %.1f, height %.1f m)" % (df, dl, dy))
    return "; ".join(names) + " (rel df %+.1f m, dl %+.1f m, height %.1f m)" % (df, dl, dy)


def summarise_obstructions(hits, log, payload, key):
    by = {}
    n = len(hits)
    for h in hits:
        b = h["blocked"]
        if not b:
            continue
        k = b["object"]
        e = by.setdefault(k, {"object": k, "parent": b["parent"], "instanced": b["instanced"],
                              "rays_blocked": 0, "nearest_dist_m": 1e9, "nearest_point": None})
        e["rays_blocked"] += 1
        if b["dist"] < e["nearest_dist_m"]:
            e["nearest_dist_m"] = b["dist"]
            e["nearest_point"] = b["point"]
    out = []
    for k, e in sorted(by.items(), key=lambda kv: kv[1]["nearest_dist_m"]):
        pt = e["nearest_point"]
        e["axis"] = side_of(pt)
        e["nearest_dist_m"] = round(e["nearest_dist_m"], 2)
        e["targets_blocked"] = "%d/%d target rays" % (e["rays_blocked"], n)
        e["proof_moves_to"] = "QA day renders + atlas (G13 sides, G7/G9 roof)"
        out.append(e)
        log("  OBSTRUCTION %s: axis [%s]; nearest %.2f m from the camera at %s; blocks %s; proof moves to %s"
            % (k, e["axis"], e["nearest_dist_m"], json.dumps(pt), e["targets_blocked"], e["proof_moves_to"]))
    if not out:
        log("  obstructions: none (%d/%d target rays clear)" % (n, n))
    payload.setdefault("obstructions", {})[key] = {"targets": n, "blockers": out}
    return out


def main():
    global ROOF_RECT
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
            # Fix the profile seed to the game default (0x1a2b3c4d = 439041101, day 1) so the seeded weather
            # plan is the same in every run: clear at Noon (morning 0.25) and clear at Night (progress 1.0).
            # No game file is edited; this only pre-fills the save slot the game itself reads at startup.
            page.add_init_script(
                "try { if (!localStorage.getItem('rsw.survival.v2')) localStorage.setItem('rsw.survival.v2',"
                " JSON.stringify({ version: 2, seed: 439041101, day: 1 })); } catch (e) {}")

            def on_response(resp):
                if "redrock-fuel.glb" in resp.url:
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
            log("page loaded")
            page.wait_for_function("window.__rsw && window.__rsw.scene", timeout=120000)
            page.wait_for_function(
                "(() => { const l = window.__rswLoad; return !l || l.state === 'ready' || l.state === 'dismissed'; })()",
                timeout=180000)
            page.evaluate("(() => { const l = window.__rswLoad; if (l && l.state === 'ready') l.dismiss(); })()")
            page.wait_for_timeout(1200)
            page.wait_for_function("!document.getElementById('load-screen')", timeout=20000)
            log("load screen dismissed")
            page.wait_for_function(
                "(() => { let ok = false; const sc = window.__rsw.scene; if (sc) sc.traverse(o => { if (o.isMesh && o.name === 'RedrockFuel_Paint') ok = true; }); return ok; })()",
                timeout=300000)
            log("redrock-fuel GLB in town")
            page.wait_for_timeout(1200)
            for _ in range(100):
                page.evaluate("(() => { const t = document.getElementById('title'); if (t && t.classList.contains('open')) document.getElementById('free-btn').click(); })()")
                if not page.evaluate("document.getElementById('title').classList.contains('open')"):
                    break
                page.wait_for_timeout(200)
            page.wait_for_function("!document.getElementById('title').classList.contains('open')", timeout=30000)
            log("free play started")
            page.wait_for_timeout(1200)
            found = page.evaluate(JS_FIND)
            log("building in scene:", json.dumps(found))
            payload["building"] = found
            payload["fetched"] = fetched
            if not found.get("found"):
                raise RuntimeError("redrock-fuel not found in scene")
            global C, G, F, L, W, D, Ww, Dw, he, H, Lf, Lp, Lw, Lb, R4, R3, CW, SHOTS
            bb = found["aabbThree"]
            G = round(bb[1], 3)
            cx, cz = 0.5 * (bb[0] + bb[3]), 0.5 * (bb[2] + bb[5])
            fx, fz = found["frontThree"][0], found["frontThree"][2]
            fl = (fx * fx + fz * fz) ** 0.5 or 1.0
            F = (round(fx / fl, 4), 0.0, round(fz / fl, 4))
            L = (round(-F[2], 4), 0.0, round(F[0], 4))
            # W (front width along local X), D (depth along local Z), H (height along local Y)
            # are measured on the loaded GLB in its own frame (root-local bounds);
            # the world AABB is axis-aligned to the town map and would add yaw error.
            la = found["localAabb"]
            W = round(la[3] - la[0], 2)
            D = round(la[5] - la[2], 2)
            H = round(la[4] - la[1], 2)
            C = (round(cx, 3), G, round(cz, 3))
            K = 1.60
            EYE = 1.60
            # model planes measured on the rebuilt GLB / spec (front = -z, +X sheet-left):
            # storefront wall z +1.0 -> Lw -1.00; store back wall z +7.70 -> Lb 7.70;
            # canopy front roof edge z -8.0 -> Lf 8.00; step front face z +0.40 -> Lp -0.40;
            # overall width Ww 18.00 (x -9..+9, canopy edge), overall depth Dw 16.00 (z -8..+8),
            # canopy top / eave height he 5.20.
            Ww, Dw, he = 18.00, 16.00, 5.20
            Lf, Lp, Lw, Lb = 8.00, -0.40, -1.00, 7.70
            CW = round((Lw - Lb) / 2.0, 3)          # store-centre offset along f = -4.35
            R3 = round(1.90 * W, 2)                  # rear 45 deg corner diagonal distance from C
            R4 = round(1.60 * (W * math.cos(math.radians(30.0)) + D * 0.5), 2)
            log("resolved placement bounds: aabbThree %s localAabb %s centre %s ground %.3f front %s left %s W %.2f D %.2f H %.2f" % (
                json.dumps(bb), json.dumps(la), json.dumps(C), G, json.dumps(F), json.dumps(L), W, D, H))
            log("resolved Section 5.1 params: C %s f %s l %s Ww %.2f Dw %.2f he %.2f H %.2f Lf %.2f Lp %.2f Lw %.2f Lb %.2f c_w %.2f R3 %.2f R4 %.2f eye %.2f K %.2f" % (
                json.dumps(C), json.dumps(F), json.dumps(L), Ww, Dw, he, H, Lf, Lp, Lw, Lb, CW, R3, R4, EYE, K))
            # obstruction target points on the building surface (spec/world planes)
            def _roof_y(df):
                return 3.10 + (-1.0 - df) * (1.50 / 6.70)
            T_FRONT = ([_pt(Lw + 0.05, dl, y) for dl in (-4.5, -3.0, 0.0, 3.0, 4.5) for y in (1.2, 2.4, 3.6, 4.4)] +
                       [_pt(8.05, dl, 5.0) for dl in (-7.0, 0.0, 7.0)] + [_pt(Lf + 0.05, 0.0, 4.7)])
            T_DOOR = [_pt(Lw + 0.07, dl, y) for dl in (-1.4, -0.6, 0.0, 0.6, 1.4) for y in (0.6, 1.4, 2.2, 3.0, 3.7, 4.3)]
            T_LEFT = [_pt(df, Ww / 2.0 + 0.05, y) for df in (-7.0, -5.0, -3.0, -1.0) for y in (0.6, 1.6, 2.6, 3.6)]
            T_RIGHT = [_pt(df, -Ww / 2.0 - 0.05, y) for df in (-7.0, -5.0, -3.0, -1.0) for y in (0.6, 1.6, 2.6, 3.6)]
            T_BACK = ([_pt(-(Lb + 0.05), dl, y) for dl in (-4.5, -2.0, 0.0, 2.0, 4.5) for y in (0.6, 1.5, 2.4, 3.0)] +
                      [_pt(-(Lb + 0.05), 0.0, 4.4)])
            T_ROOF = ([_pt(df, dl, 5.25) for df in (-7.5, -4.0, 0.5) for dl in (-8.5, -4.0, 0.0, 4.0, 8.5)] +
                      [_pt(df, dl, _roof_y(df)) for df in (-1.0, -3.0, -5.0, -7.0) for dl in (-5.0, -2.5, 0.0, 2.5, 5.0)] +
                      [_pt(7.6, 0.0, 5.7), _pt(6.60, 10.84, 7.8)])
            T_34 = T_FRONT + [_pt(df, Ww / 2.0 + 0.05, y) for df in (-7.0, -4.0, -1.0) for y in (0.8, 2.0, 3.2)]

            def _ang_up(dy, dx):
                return "%.2f deg up (down %.2f)" % (math.degrees(math.atan2(dy, dx)), -math.degrees(math.atan2(dy, dx)))

            d_street = Lf + K * W
            d_close = Lp + 3.50
            d_side = Ww / 2.0 + K * Dw
            d_back = Lb + K * W
            d_roofh = R3
            cam_roof_y = H + 2.60
            look_roof_y = 0.75 * H
            SHOTS = [
                ("street", _pt(d_street, 0.0, EYE), _pt(0.0, 0.0, H / 2.0), "eye 1.60 m",
                 "%.2f m off front roof eave plane (Lf + K*W = %.2f + %.2f), %.2f m from anchor; frame %.2f m" % (K * W, Lf, K * W, d_street, 0.625 * d_street),
                 _ang_up(H / 2.0 - EYE, d_street), T_FRONT),
                ("front_close", _pt(d_close, 0.0, EYE), _pt(Lw, 0.0, 1.55), "eye 1.60 m",
                 "C + f*3.10: 3.50 m off the step plane (Lp %.2f + 3.50 = %.2f), %.2f m to front wall (Lw %.2f), frame %.2f m" % (Lp, d_close, d_close - Lw, Lw, 0.625 * (d_close - Lw)),
                 _ang_up(1.55 - EYE, d_close - Lw), T_DOOR),
                ("left", _pt(CW, d_side, EYE), _pt(CW, Ww / 2.0, he / 2.0), "eye 1.60 m",
                 "%.2f m off left wall plane (K*Dw = %.2f), %.2f m from anchor; frame %.2f m = Dw %.1f" % (K * Dw, K * Dw, math.hypot(CW, d_side), 0.625 * K * Dw, Dw),
                 _ang_up(he / 2.0 - EYE, K * Dw), T_LEFT),
                ("right", _pt(CW, -d_side, EYE), _pt(CW, -Ww / 2.0, he / 2.0), "eye 1.60 m",
                 "%.2f m off right wall plane (K*Dw = %.2f), %.2f m from anchor; frame %.2f m = Dw %.1f" % (K * Dw, K * Dw, math.hypot(CW, d_side), 0.625 * K * Dw, Dw),
                 _ang_up(he / 2.0 - EYE, K * Dw), T_RIGHT),
                ("back", _pt(-d_back, 0.0, EYE), _pt(-Lb, 0.0, 2.30), "eye 1.60 m",
                 "%.2f m off back wall plane (K*W = %.2f), %.2f m from anchor; frame %.2f m; look g+2.30 at Lb as-built %.2f" % (K * W, K * W, d_back, 0.625 * d_back, Lb),
                 _ang_up(2.30 - EYE, K * W), T_BACK),
                ("roof", _pt(-d_roofh / 1.41421356, -d_roofh / 1.41421356, cam_roof_y), _pt(0.0, 0.0, look_roof_y),
                 "camera %.2f m above ground (H + 2.60)" % cam_roof_y,
                 "rear-right 45 deg diagonal, R3 = 1.90*W = %.2f m horizontal from anchor (%.2f/%.2f m)" % (R3, d_roofh / 1.41421356, d_roofh / 1.41421356),
                 "%.2f deg down (look at 0.75H = %.2f m)" % (math.degrees(math.atan2(cam_roof_y - look_roof_y, R3)), look_roof_y), T_ROOF),
                ("roof_left", _pt(-d_roofh / 1.41421356, d_roofh / 1.41421356, cam_roof_y), _pt(0.0, 0.0, look_roof_y),
                 "camera %.2f m above ground (H + 2.60)" % cam_roof_y,
                 "rear-left 45 deg diagonal, R3 = 1.90*W = %.2f m horizontal from anchor (%.2f/%.2f m)" % (R3, d_roofh / 1.41421356, d_roofh / 1.41421356),
                 "%.2f deg down (look at 0.75H = %.2f m)" % (math.degrees(math.atan2(cam_roof_y - look_roof_y, R3)), look_roof_y), T_ROOF),
                ("34", _pt(R4 * math.cos(math.radians(30.0)), R4 * 0.5, EYE), _pt(0.0, 0.0, H / 2.0), "eye 1.60 m",
                 "R4 = 1.60*(W*cos30 + D*sin30) = %.2f m from anchor, 30 deg off front axis (SW)" % R4,
                 _ang_up(H / 2.0 - EYE, R4), T_34),
            ]

            rep = page.evaluate(JS_REPORT)
            log("E6 report:", json.dumps(rep))
            log("E6 Q14 door-close intent:", DOOR_INTENT % (Lp + 3.50, Lp, Lp + 3.50 - Lw, Lw))
            payload["report"] = rep
            params = {"C": list(C), "f": list(F), "l": list(L), "W": W, "D": D, "Ww": Ww, "Dw": Dw, "he": he, "H": H,
                      "Lf": Lf, "Lp": Lp, "Lw": Lw, "Lb": Lb, "eye": EYE, "R3": R3, "R4": R4, "c_w": CW, "K": K, "ground_y": G,
                      "placement": {"anchor": [2476.8, -2668.4], "yaw_deg": 258.4, "footprint": [24, 16], "clear": [43, 24], "pad": 1.0, "yOffset": -0.03},
                      "arms": ("Section 5.1 arms resolved from this placement row + loaded world AABB (W %.2f, D %.2f, H %.2f; ledger RF targets Ww 18.00, Dw 16.00, Lp -0.40, Lw -1.00, Lb 7.70 as-built): "
                               "street C + f*(Lf + K*W) = C + f*%.2f (%.2f m off front roof eave plane Lf %.2f); "
                               "front_close C + f*(Lp + 3.50) = C + f*%.2f (3.50 m off the door step plane Lp %.2f, %.2f m to the storefront wall plane Lw %.2f, look g+1.55, 0.70 deg down, frame 2.56 m); "
                               "left/right Wc +- l*(Ww/2 + K*Dw) = Wc +- l*%.2f (%.2f m off wall, Wc offset c_w %.2f, frame %.2f m = Dw %.1f); "
                               "back C - f*(Lb + K*W) = C - f*%.2f (%.2f m off back wall Lb %.2f); "
                               "roof C - f*(R3/1.414) +- l*(R3/1.414), y = g + H + 2.60 = g + %.2f, look g + 0.75H = g + %.2f, R3 = 1.90W = %.2f m, 45 deg down %.2f deg; "
                               "34 C + f*R4*cos30 + l*R4*sin30, R4 = 1.60*(W*cos30 + D*sin30) = %.2f m, look g + H/2 = g + %.2f, down %.2f deg")
                              % (W, D, H, Lf + K * W, K * W, Lf, Lp + 3.50, Lp, Lp + 3.50 - Lw, Lw,
                                 Ww / 2.0 + K * Dw, K * Dw, CW, 0.625 * K * Dw, Dw, Lb + K * W, K * W, Lb,
                                 H + 2.60, 0.75 * H, R3, math.degrees(math.atan2((H + 2.60) - 0.75 * H, R3)),
                                 R4, H / 2.0, math.degrees(math.atan2(H / 2.0 - EYE, R4))),
                      "fov_v_deg": 68.1, "fov_h_deg": 34.7, "viewport": [390, 844]}
            log("camera params:", json.dumps(params))
            payload["params"] = params
            page.evaluate(JS_CAMERA_HOOK)

            def _roi_stats(path, rect):
                x0, y0, x1, y1 = [int(round(float(q))) for q in rect]
                x0, x1 = max(0, min(390, x0)), max(0, min(390, x1))
                y0, y1 = max(0, min(844, y0)), max(0, min(844, y1))
                if x1 - x0 < 4 or y1 - y0 < 4:
                    return None
                a = np.asarray(Image.open(path).convert("RGB"), dtype=np.float32)[y0:y1, x0:x1].reshape(-1, 3)
                med = np.median(a, axis=0); mean = a.mean(axis=0); mx = a.max(axis=1)
                return {"rect": [x0, y0, x1, y1], "px": int(a.shape[0]),
                        "median_rgb": [int(round(v)) for v in med], "mean_rgb": [round(float(v), 1) for v in mean],
                        "pct_gt18": round(float((mx > 18).mean() * 100.0), 1),
                        "pct_le10": round(float((mx <= 10).mean() * 100.0), 1)}

            door_pts = [_pt(Lw + 0.08, dl, y) for dl in (-0.90, 0.90) for y in (0.15, 2.35)]
            east_pts = [_pt(df, -6.03, y) for df, y in ((-1.00, 0.05), (-7.70, 0.05), (-7.70, 4.55), (-1.00, 3.05))]
            log("SURFACE ROI definition: door_region = door pair front plane z 0.92 (df %.2f), x -0.90..+0.90, y 0.15..2.35; east_wall = east wall silhouette plane x -6.03 (dl -6.03), z 1.00..7.70, y 0.05..roof line (3.05 front, 4.55 back); rects projected from the live camera each shot" % (Lw + 0.08))
            rig_logged = set()
            for label, pos, look, hgt, dist, ang, targets in SHOTS:
                for tod, tag in (("Noon", "day"), ("Night", "night")):
                    set_tod(page, tod, log)
                    page.wait_for_timeout(3800 if tod == "Night" else 3200)
                    if tod not in rig_logged:
                        rig_logged.add(tod)
                        log("LIGHT RIG %s (live game scene, same preset and T-key path for every building; probe adds no light, changes no preset, hides no prop): %s" % (tod, json.dumps(page.evaluate(JS_LIGHTS))))
                    name = "redrock-fuel_%s_%s_390x844" % (tag, label)
                    v = page.evaluate(JS_VIEW, [list(pos), list(look)])
                    page.wait_for_timeout(900)
                    cam = page.evaluate("window.__rsw.camera.position ? [window.__rsw.camera.position.x, window.__rsw.camera.position.y, window.__rsw.camera.position.z].map(x => +x.toFixed(2)) : null")
                    wx = page.evaluate(JS_WEATHER)
                    todnow = page.evaluate("window.__rsw.timeOfDay")
                    page.screenshot(path=SHOT(name))
                    im = Image.open(SHOT(name))
                    arr_l = np.asarray(im.convert("L"), dtype=np.float32)
                    luma = {"median": round(float(np.median(arr_l)), 1), "share_above_18_pct": round(float((arr_l > 18).mean() * 100.0), 1)}
                    intent = (" | " + (DOOR_INTENT % (Lp + 3.50, Lp, Lp + 3.50 - Lw, Lw))) if label == "front_close" else ""
                    log("SHOT %s: pos %s look %s; height %s; distance %s; angle %s; preset %s; weather %s; page camera %s; %dx%d; frame luma (whole frame, not surface proof) median %.1f share>18 %.1f%%%s"
                        % (name, json.dumps(v["pos"]), json.dumps(v["look"]), hgt, dist, ang, todnow, json.dumps(wx), json.dumps(cam), im.size[0], im.size[1], luma["median"], luma["share_above_18_pct"], intent))
                    surface = {}
                    for rname, rpts in (("door_region", door_pts), ("east_wall", east_pts)):
                        rr = page.evaluate(JS_PROJ, rpts)
                        st = _roi_stats(SHOT(name), rr)
                        surface[rname] = st if st else {"projected_rect": rr, "note": "off-frame or smaller than 4x4 px in this shot"}
                        if st:
                            log("SURFACE %s %s: rect %s %d px; median RGB %d/%d/%d; mean RGB %.1f/%.1f/%.1f; >18 sRGB %.1f%%; <=10 sRGB %.1f%%"
                                % (name, rname, json.dumps(st["rect"]), st["px"], st["median_rgb"][0], st["median_rgb"][1], st["median_rgb"][2],
                                   st["mean_rgb"][0], st["mean_rgb"][1], st["mean_rgb"][2], st["pct_gt18"], st["pct_le10"]))
                        else:
                            log("SURFACE %s %s: not measurable in this shot (projected rect %s, %s)" % (name, rname, json.dumps(rr), surface[rname]["note"]))
                    hits = page.evaluate(JS_OBSTRUCT, [list(pos), targets])
                    blockers = summarise_obstructions(hits, log, payload, name)
                    if name.endswith("night_roof_390x844"):
                        rpts = ([_pt(df, dl, 5.20) for df in (-7.9, 0.9) for dl in (-8.9, 8.9)] +
                                [_pt(df, dl, _roof_y(df)) for df in (-1.0, -7.9) for dl in (-6.4, 6.4)] +
                                [_pt(7.6, 0.0, 5.7)])
                        pr = page.evaluate(JS_PROJ, rpts)
                        x0, y0, x1, y1 = [int(v) for v in pr]
                        mx, my = int((x1 - x0) * 0.18) + 1, int((y1 - y0) * 0.18) + 1
                        pv = page.evaluate("window.__probeView")
                        ROOF_RECT = (max(0, x0 + mx), max(0, y0 + my), min(390, x1 - mx), min(844, y1 - my))
                        log("G9 roof rect from projected roof points %s (probeView %s) -> %s" % (
                            json.dumps(pr), json.dumps(pv), json.dumps(ROOF_RECT)))

                    payload.setdefault("shots", {})[name] = {"label": label, "pos": list(pos), "look": list(look), "height": hgt, "distance": dist,
                                                              "angle": ang, "preset": todnow, "weather": wx, "camera_three": cam, "luma": luma,
                                                              "surface": surface, "size": list(im.size), "obstructions": blockers}
            page.evaluate(JS_VIEW_CLEAR)
            browser.close()
        log("fetched GLB:", json.dumps(fetched))
        log("match local GLB:", fetched.get("sha256") == glb_sha and fetched.get("bytes") == len(glb_bytes))
        log("errors:", len(errors), errors[:5])
        payload["errors"] = errors[:10]
        payload["glb_sha_match"] = (fetched.get("sha256") == glb_sha)
        # G9: night roof-plane luma on the real night roof shot (rect logged)
        im = Image.open(SHOT("redrock-fuel_night_roof_390x844")).convert("L")
        x0, y0, x1, y1 = ROOF_RECT
        arr = np.asarray(im.crop((x0, y0, x1, y1)), dtype=np.float32)
        roofstat = {"shot": "redrock-fuel_night_roof_390x844.png", "rect": list(ROOF_RECT),
                    "rect_note": "roof planes only on the night rear-right roof shot: canopy top (y 5.20) and store mono-pitch roof between the projected roof corners, inset 18 % from the projected roof-point box; excludes fascia, emblem, pylon, sky, walls and ground",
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
    with open(LOG, "w", encoding="utf-8") as f:
        f.write("REDROCK FUEL PHONE PROBE 390x844 day + night (E1-E6), bar evidence rule fec2f101: no prop hiding, Section 5.1 arms resolved for redrock-fuel\n")
        f.write("local GLB: %s bytes sha256 %s\n" % (len(glb_bytes), glb_sha))
        f.write("E5 lineup (shoot_lineup.py, renders/redrock-fuel/lineup.html; committed record renders/redrock-fuel/shoot_lineup.log): "
                "camera and the four measured pixel boxes are in the committed E5 block below; "
                "both presets, weather and the four measured pixel boxes day and night are in the E5 block below\n")
        f.write("\n".join(lines) + "\n")
        e5_path = os.path.join(HERE, "shoot_lineup.log")
        f.write("--- E5 LINEUP RECORD (renders/redrock-fuel/shoot_lineup.log) ---\n")
        if os.path.exists(e5_path):
            f.write(open(e5_path, encoding="utf-8").read())
        else:
            f.write("MISSING renders/redrock-fuel/shoot_lineup.log\n")
        f.write("--- END E5 LINEUP RECORD ---\n")
        f.write("PAYLOAD " + json.dumps(payload) + "\n")
        f.write("PROBE_DONE\n")
    print("PROBE_DONE")


if __name__ == "__main__":
    main()
