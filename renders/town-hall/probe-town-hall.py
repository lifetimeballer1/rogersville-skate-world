"""Town-hall proof: real-game 390x844 phone probe, day and night, with the
rebuilt building in place in the town (evidence E1-E6, bar rule fec2f101).

Rule (docs/building-audit-bar.md Section 5, option 2): NO world-dressing prop
is hidden, culled or excluded in any shot. Every shot is taken from a spot a
player can stand on, on the exact Section 5.2 camera arms; if frozen dressing
blocks the target, the shot shows it and the log names the blocking object,
its axis (where it stands relative to the building) and its distance.

Runs the real web/index.html + web/game.js in Playwright (Chromium, software
WebGL), dismisses the load screen and title overlay, waits for the rebuilt
town-hall GLB (root `building-model-town-hall`, `TownHall_Paint`) to load into
the town, reads its live placement and world bounds from the scene, sets the
free-skate time of day with the game's own T key (Noon = day, Night = night),
and screenshots the real page at 390 x 844:
  town-hall_{day,night}_street_390x844.png       E1 street
  town-hall_{day,night}_front_close_390x844.png  E1-close (2.50 m off front step plane)
  town-hall_{day,night}_left_390x844.png         E2 left  (15.52 m off left wall)
  town-hall_{day,night}_right_390x844.png        E2 right (15.52 m off right wall)
  town-hall_{day,night}_back_390x844.png         E2 back  (32.16 m off back wall)
  town-hall_{day,night}_roof_390x844.png         E3 roof rear-right (11.40 m high)
  town-hall_{day,night}_roof_left_390x844.png    E3 roof rear-left  (11.40 m high)
  town-hall_{day,night}_34_390x844.png           E4 three-quarter SW, eye 1.60 m
E5 line-up shots (town-hall_lineup_{day,night}_390x844.png) are taken by
shoot_lineup.py from renders/town-hall/lineup.html; the committed E5 record
is renders/town-hall/shoot_lineup.log (camera pos (0.00, 21.95, -129.02),
look (0.00, 6.20, 0.00), height 21.95 m, distance 129.98 m, angle 6.96 deg
down, fov 36, both presets, weather, four measured pixel boxes); this probe
log embeds that record as the E5 section.
Camera arms (Section 5.2): C=(2318,-12.302,2554), f=(-1,0,0), l=(0,0,-1),
W=20.10, D=14.40, Ww=19.20, Dw=9.70, he=5.60, H=8.80, Lf=3.85, Lp=7.20,
Lw=3.15, Lb=6.55, eye 1.60 m. World coordinates are Three.js world
coordinates (y = -12.302 is ground).
Views place the page camera in the same scene through a probe-only hook on
window.__rsw.renderer.render (no game file is edited, nothing is hidden); the
player is parked out of frame by setPlayerPos.
Obstruction log: for each shot a set of target points on the building surface
is ray-cast against every other visible mesh in the scene (incl. instanced
meshes); the nearest mesh in front of a target is an obstruction, logged with
object name, axis (side of the building + distance outside the wall) and
distance from the camera.
G9: night roof-plane median luma and share above 18 sRGB measured on the
night roof shot inside ROOF_RECT (log the rect and whether an obstruction
covers it).
E6: buildingOverrides.report() entry for town-hall, warnings, removedBy,
colliders, modelsInScene, modelSources; fetched GLB URL/bytes/SHA-256 against
models/town-hall/town-hall.glb.
Repo-relative paths only; log written to renders/town-hall/probe-town-hall.log.
"""
import hashlib
import json
import os
import subprocess
import sys
import time

from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
PORT = 8817
URL = "http://127.0.0.1:%d/index.html" % PORT
GLB = os.path.join(REPO, "models", "town-hall", "town-hall.glb")
LOG = os.path.join(HERE, "probe-town-hall.log")
ROOF_RECT = (195, 408, 300, 448)   # x0,y0,x1,y1 on the 390x844 night rear-right roof shot: visible rust roof plane between ridge and eave only; excludes the chimney base (x 150-190, y 396-436), the roof vent (x 211-236, y 382-406), sky, wall and ground
SHOT = lambda name: os.path.join(HERE, name + ".png")

# Section 5.2 values
C = (2318.0, -12.302, 2554.0)
G = -12.302
F = (-1.0, 0.0, 0.0)
L = (0.0, 0.0, -1.0)
W, D, Ww, Dw, he, H = 20.10, 14.40, 19.20, 9.70, 5.60, 8.80
Lf, Lp, Lw, Lb = 3.85, 7.20, 3.15, 6.55
EYE = 1.60
R4 = round(1.60 * (W * 0.8660254 + D * 0.5), 2)
R3 = round(1.90 * W, 2)

# world-space surface target points for the obstruction ray-casts (front face x, back face x, side faces z)
X_FRONT, X_BACK = 2311.0, 2324.6
Z_LEFT, Z_RIGHT = 2544.4, 2563.6
def _grid(xs, ys, zs):
    return [[x, y, z] for x in xs for y in ys for z in zs]
T_FRONT = _grid([X_FRONT], [G + 1.0, G + 2.6, G + 4.2, G + 5.6], [2546.0, 2550.0, 2554.0, 2558.0, 2562.0])
T_DOOR = _grid([X_FRONT], [G + 0.8, G + 1.8, G + 2.8, G + 3.6], [2551.5, 2554.0, 2556.5])
T_LEFT = _grid([2312.0, 2315.0, 2318.0, 2321.0, 2324.0], [G + 1.0, G + 2.6, G + 4.2, G + 5.6], [Z_LEFT])
T_RIGHT = _grid([2312.0, 2315.0, 2318.0, 2321.0, 2324.0], [G + 1.0, G + 2.6, G + 4.2, G + 5.6], [Z_RIGHT])
T_BACK = _grid([X_BACK], [G + 1.0, G + 2.6, G + 4.2, G + 5.6, G + 8.0], [2546.0, 2550.0, 2554.0, 2558.0, 2562.0])
T_ROOF = (_grid([2317.8], [G + 8.7], [2546.0, 2554.0, 2562.0]) +
          _grid([2314.0, 2321.0], [G + 7.1, G + 5.9], [2546.0, 2554.0, 2562.0]) +
          _grid([2325.0], [G + 5.4], [2546.0, 2554.0, 2562.0]))
T_34 = T_FRONT + _grid([2312.0, 2316.0, 2320.0, 2324.0], [G + 1.0, G + 3.0, G + 5.4], [Z_LEFT])

# exact Section 5.2 cameras: name, pos, look, eye/cam height, horizontal distance note, angle note, targets
SHOTS = [
    ("street", (2281.99, -10.702, 2554.00), (2318.00, -7.902, 2554.00), "eye 1.60 m",
     "36.01 m from anchor, 32.16 m off front eave", "4.45 deg up (down -4.45)", T_FRONT),
    ("front_close", (2308.30, -10.702, 2554.00), (2314.85, -9.502, 2554.00), "eye 1.60 m",
     "9.70 m from anchor, 2.50 m off frontmost step plane, 6.55 m to wall", "10.38 deg up (down -10.38)", T_DOOR),
    ("left", (2319.70, -10.702, 2528.88), (2319.70, -9.502, 2544.40), "eye 1.60 m",
     "15.52 m off left wall, 25.18 m from anchor", "4.42 deg up (down -4.42)", T_LEFT),
    ("right", (2319.70, -10.702, 2579.12), (2319.70, -9.502, 2563.60), "eye 1.60 m",
     "15.52 m off right wall, 25.18 m from anchor", "4.42 deg up (down -4.42)", T_RIGHT),
    ("back", (2356.71, -10.702, 2554.00), (2324.55, -9.502, 2554.00), "eye 1.60 m",
     "32.16 m off back wall, 38.71 m from anchor", "2.14 deg up (down -2.14)", T_BACK),
    ("roof", (2345.00, -0.902, 2581.00), (2318.00, -5.702, 2554.00), "camera 11.40 m above ground",
     "38.19 m from anchor on the rear-right 45 deg diagonal", "7.16 deg down", T_ROOF),
    ("roof_left", (2345.00, -0.902, 2527.00), (2318.00, -5.702, 2554.00), "camera 11.40 m above ground",
     "38.19 m from anchor on the rear-left 45 deg diagonal", "7.16 deg down", T_ROOF),
    ("34", (2283.90, -10.702, 2534.31), (2318.00, -7.902, 2554.00), "eye 1.60 m",
     "39.37 m from anchor, 30 deg off front axis (SW)", "4.07 deg up (down -4.07)", T_34),
]

JS_FIND = r"""
(() => {
  const scene = window.__rsw.scene;
  scene.updateMatrixWorld(true);
  const vis = (o) => { for (let n = o; n; n = n.parent) if (!n.visible) return false; return true; };
  let paint = null;
  scene.traverse(o => { if (o.isMesh && o.name === 'TownHall_Paint' && vis(o)) paint = o; });
  if (!paint) return { found: false };
  let root = paint;
  while (root.parent && root.parent !== scene && root.parent.name !== 'building-overrides') root = root.parent;
  const V = root.position.constructor;
  const wp = new V(); root.getWorldPosition(wp);
  const wq = new root.quaternion.constructor(); root.getWorldQuaternion(wq);
  const fwd = new V(0, 0, -1).applyQuaternion(wq);
  let minx = 1e9, maxx = -1e9, miny = 1e9, maxy = -1e9, minz = 1e9, maxz = -1e9;
  const meshes = [];
  root.traverse(o => {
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
    meshes: meshes.sort(), visible: vis(root),
    modelSource: (window.__rsw.modelSources || {})['building.town-hall'] || null,
  };
})()
"""

JS_REPORT = r"""
(() => {
  const b = window.__rsw.buildingOverrides.report();
  const entry = (b.active || []).find(x => x.id === 'town-hall') || null;
  const inactive = (b.inactive || []).filter(x => x.id === 'town-hall');
  const mp = window.__rsw.modelPack.report();
  return {
    entry, inactive,
    warnings: b.warnings || [],
    removedBy: (b.removedBy || {})['town-hall'] || null,
    colliders: {
      added: ((b.colliders && b.colliders.added) || []).includes('town-hall'),
      skipped: ((b.colliders && b.colliders.skipped) || []).filter(x => x.id === 'town-hall'),
    },
    modelsInScene: b.modelsInScene,
    modelPack: {
      loadedTH: (mp.loaded || []).includes('town-hall'),
      failedTH: (mp.failed || []).filter(x => x.id === 'town-hall'),
      warningsTH: (mp.warnings || []).filter(x => x.id === 'town-hall'),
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

JS_OBSTRUCT = r"""
(([pos, targets]) => {
  const scene = window.__rsw.scene;
  scene.updateMatrixWorld(true);
  let th = null;
  scene.traverse(o => { if (o.isMesh && o.name === 'TownHall_Paint') th = o; });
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
    """Axis of an obstruction point relative to the building: side name + how far outside the wall."""
    x, y, z = point
    df = -(x - C[0])          # + toward the front (f = (-1,0,0))
    dl = -(z - C[2])          # + toward viewer-left (l = (0,0,-1))
    # building half extents: front-back D/2 = 7.20 along -f/+f from centre, width W/2 = 10.05 along l
    front, back = D / 2.0, D / 2.0
    half_w = W / 2.0
    names = []
    if df > front:
        names.append("front side, %.1f m in front of the front eave line" % (df - front))
    elif df < -back:
        names.append("back side, %.1f m behind the back eave line" % (-df - back))
    if dl > half_w:
        names.append("left side, %.1f m outside the left eave line" % (dl - half_w))
    elif dl < -half_w:
        names.append("right side, %.1f m outside the right eave line" % (-dl - half_w))
    if not names:
        names.append("above/inside the footprint (df %.1f, dl %.1f, y %.1f)" % (df, dl, y - G))
    return "; ".join(names) + " (rel df %+.1f m, dl %+.1f m, height %.1f m)" % (df, dl, y - G)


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
                if "town-hall.glb" in resp.url:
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
                "(() => { let ok = false; const sc = window.__rsw.scene; if (sc) sc.traverse(o => { if (o.isMesh && o.name === 'TownHall_Paint') ok = true; }); return ok; })()",
                timeout=300000)
            log("town-hall GLB in town")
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
                raise RuntimeError("town-hall not found in scene")
            rep = page.evaluate(JS_REPORT)
            log("E6 report:", json.dumps(rep))
            payload["report"] = rep
            # resolved camera parameters (Section 5.4)
            params = {"C": list(C), "f": list(F), "l": list(L), "W": W, "D": D, "Ww": Ww, "Dw": Dw, "he": he, "H": H,
                      "Lf": Lf, "Lp": Lp, "Lw": Lw, "Lb": Lb, "eye": EYE, "R3": R3, "R4": R4, "ground_y": G,
                      "fov_v_deg": 68.1, "fov_h_deg": 34.7, "viewport": [390, 844]}
            log("camera params:", json.dumps(params))
            payload["params"] = params
            page.evaluate(JS_CAMERA_HOOK)

            for label, pos, look, hgt, dist, ang, targets in SHOTS:
                for tod, tag in (("Noon", "day"), ("Night", "night")):
                    set_tod(page, tod, log)
                    page.wait_for_timeout(3800 if tod == "Night" else 3200)
                    name = "town-hall_%s_%s_390x844" % (tag, label)
                    v = page.evaluate(JS_VIEW, [list(pos), list(look)])
                    page.wait_for_timeout(900)
                    cam = page.evaluate("window.__rsw.camera.position ? [window.__rsw.camera.position.x, window.__rsw.camera.position.y, window.__rsw.camera.position.z].map(x => +x.toFixed(2)) : null")
                    wx = page.evaluate(JS_WEATHER)
                    todnow = page.evaluate("window.__rsw.timeOfDay")
                    page.screenshot(path=SHOT(name))
                    im = Image.open(SHOT(name))
                    log("SHOT %s: pos %s look %s; height %s; distance %s; angle %s; preset %s; weather %s; page camera %s; %dx%d"
                        % (name, json.dumps(v["pos"]), json.dumps(v["look"]), hgt, dist, ang, todnow, json.dumps(wx), json.dumps(cam), im.size[0], im.size[1]))
                    hits = page.evaluate(JS_OBSTRUCT, [list(pos), targets])
                    blockers = summarise_obstructions(hits, log, payload, name)
                    payload.setdefault("shots", {})[name] = {"label": label, "pos": list(pos), "look": list(look), "height": hgt, "distance": dist,
                                                              "angle": ang, "preset": todnow, "weather": wx, "camera_three": cam,
                                                              "size": list(im.size), "obstructions": blockers}
            page.evaluate(JS_VIEW_CLEAR)
            browser.close()
        log("fetched GLB:", json.dumps(fetched))
        log("match local GLB:", fetched.get("sha256") == glb_sha and fetched.get("bytes") == len(glb_bytes))
        log("errors:", len(errors), errors[:5])
        payload["errors"] = errors[:10]
        payload["glb_sha_match"] = (fetched.get("sha256") == glb_sha)
        # G9: night roof-plane luma on the real night roof shot (rect logged)
        im = Image.open(SHOT("town-hall_night_roof_390x844")).convert("L")
        x0, y0, x1, y1 = ROOF_RECT
        arr = np.asarray(im.crop((x0, y0, x1, y1)), dtype=np.float32)
        roofstat = {"shot": "town-hall_night_roof_390x844.png", "rect": list(ROOF_RECT),
                    "rect_note": "roof-plane only: excludes chimney base (x 150-190, y 396-436), roof vent (x 211-236, y 382-406), sky, wall and ground",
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
        f.write("TOWN HALL PHONE PROBE 390x844 day + night (E1-E6), bar evidence rule fec2f101: no prop hiding, Section 5.2 arms\n")
        f.write("local GLB: %s bytes sha256 %s\n" % (len(glb_bytes), glb_sha))
        f.write("E5 lineup (shoot_lineup.py, renders/town-hall/lineup.html; committed record renders/town-hall/shoot_lineup.log): "
                "camera pos (0.00, 21.95, -129.02), look (0.00, 6.20, 0.00), height 21.95 m, distance 129.98 m, angle 6.96 deg down, fov 36; "
                "both presets, weather and the four measured pixel boxes day and night are in the E5 block below\n")
        f.write("\n".join(lines) + "\n")
        e5_path = os.path.join(HERE, "shoot_lineup.log")
        f.write("--- E5 LINEUP RECORD (renders/town-hall/shoot_lineup.log) ---\n")
        if os.path.exists(e5_path):
            f.write(open(e5_path, encoding="utf-8").read())
        else:
            f.write("MISSING renders/town-hall/shoot_lineup.log\n")
        f.write("--- END E5 LINEUP RECORD ---\n")
        f.write("PAYLOAD " + json.dumps(payload) + "\n")
        f.write("PROBE_DONE\n")
    print("PROBE_DONE")


if __name__ == "__main__":
    main()
