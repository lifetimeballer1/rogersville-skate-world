"""Pickup rider proof attempt: one 390x844 play-mode screenshot from a front-3/4 camera.

Runs the real game page in Playwright (Chromium, software WebGL), dismisses the
title overlay by clicking "Free skate", selects the pickup with key 4, then pins
the live game camera to a front-3/4 position of the player pickup rig (camera
copy/lookAt hooks on the real game camera, game loop keeps rendering) and takes
one 390x844 play-mode screenshot. It also casts rays from the pinned camera to
the seated rider's meshes and counts what the real scene (Pickup_ink,
Pickup_Glass, Pickup_Paint) puts between the camera and the rider.

Writes renders/pickup/pickup_rider_hidden_ink_probe.log and
renders/pickup/pickup_rider_hidden_ink_390x844.png. Repo-relative paths only.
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
PORT = 8796
URL = "http://127.0.0.1:%d/index.html" % PORT
LOG = os.path.join(HERE, "pickup_rider_hidden_ink_probe.log")
GLB = os.path.join(REPO, "models", "pickup", "pickup.glb")
SHOT = os.path.join(HERE, "pickup_rider_hidden_ink_390x844.png")

PIN = r"""
() => {
  const rsw = window.__rsw;
  const scene = rsw.scene;
  const vis = (o) => { for (let n = o; n; n = n.parent) if (!n.visible) return false; return true; };
  const isDesc = (o, a) => { for (let n = o; n; n = n.parent) if (n === a) return true; return false; };
  const WN = ['wheel_FL', 'wheel_FR', 'wheel_RL', 'wheel_RR'];
  scene.updateMatrixWorld(true);
  const roots = [];
  scene.traverse(o => { if (o.name === 'Pickup_Root') roots.push(o); });
  let root = null;
  for (const r of roots) { if (!r.getObjectByName('wheel_FL')) { root = r; break; } }
  if (!root) return { error: 'no player pickup rig' };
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
  // front direction from the tail-lamp centre to the windshield centre (world)
  const g = wc('Pickup_Glass'), t = wc('Pickup_TailLight');
  let f = [0, 0, -1];
  if (g && t) {
    const dx = g[0] - t[0], dz = g[2] - t[2];
    const dl = Math.hypot(dx, dz) || 1;
    f = [dx / dl, 0, dz / dl];
  }
  const side = [-f[2], 0, f[0]];
  // front-left 3/4 on the cab: 6.0 m ahead, 2.8 m to the side, 2.0 m up; wide
  // 70 deg lens pinned on the live game camera
  const pos = [o[0] + f[0] * 6.0 + side[0] * 2.8, o[1] + 2.0, o[2] + f[2] * 6.0 + side[2] * 2.8];
  const look = [o[0] + f[0] * 0.3, o[1] + 1.2, o[2] + f[2] * 0.3];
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
  // rider meshes + world bbox centres
  const rider = [];
  const riderPos = {};
  rigRoot.traverse(x => {
    if (x.isMesh && vis(x) && !isDesc(x, root) && !WN.includes(x.name)) {
      rider.push(x.name || x.type);
      x.geometry.computeBoundingBox();
      const v = x.position.clone();
      x.geometry.boundingBox.getCenter(v);
      v.applyMatrix4(x.matrixWorld);
      riderPos[x.name] = [v.x, v.y, v.z];
    }
  });
  // ray vs scene meshes: count triangles between the camera and each rider mesh centre
  const triCache = {};
  const worldTris = (mesh) => {
    if (triCache[mesh.uuid]) return triCache[mesh.uuid];
    const pos = mesh.geometry.attributes.position;
    const idx = mesh.geometry.index;
    const m = mesh.matrixWorld.elements;
    const xf = (i) => {
      const x = pos.getX(i), y = pos.getY(i), z = pos.getZ(i);
      return [m[0] * x + m[4] * y + m[8] * z + m[12],
              m[1] * x + m[5] * y + m[9] * z + m[13],
              m[2] * x + m[6] * y + m[10] * z + m[14]];
    };
    const n = idx ? idx.count : pos.count;
    const tris = [];
    for (let i = 0; i < n; i += 3) {
      const a = idx ? idx.getX(i) : i, b = idx ? idx.getX(i + 1) : i + 1, c = idx ? idx.getX(i + 2) : i + 2;
      tris.push([xf(a), xf(b), xf(c)]);
    }
    triCache[mesh.uuid] = tris;
    return tris;
  };
  const rayHits = (orig, target, mesh) => {
    const dir = [target[0] - orig[0], target[1] - orig[1], target[2] - orig[2]];
    const dist = Math.hypot(dir[0], dir[1], dir[2]);
    dir[0] /= dist; dir[1] /= dist; dir[2] /= dist;
    let hits = 0, first = null;
    for (const [a, b, c] of worldTris(mesh)) {
      const e1 = [b[0] - a[0], b[1] - a[1], b[2] - a[2]];
      const e2 = [c[0] - a[0], c[1] - a[1], c[2] - a[2]];
      const p = [dir[1] * e2[2] - dir[2] * e2[1], dir[2] * e2[0] - dir[0] * e2[2], dir[0] * e2[1] - dir[1] * e2[0]];
      const det = e1[0] * p[0] + e1[1] * p[1] + e1[2] * p[2];
      if (Math.abs(det) < 1e-9) continue;
      const inv = 1 / det;
      const tv = [orig[0] - a[0], orig[1] - a[1], orig[2] - a[2]];
      const u = (tv[0] * p[0] + tv[1] * p[1] + tv[2] * p[2]) * inv;
      if (u < 0 || u > 1) continue;
      const q = [tv[1] * e1[2] - tv[2] * e1[1], tv[2] * e1[0] - tv[0] * e1[2], tv[0] * e1[1] - tv[1] * e1[0]];
      const v = (dir[0] * q[0] + dir[1] * q[1] + dir[2] * q[2]) * inv;
      if (v < 0 || u + v > 1) continue;
      const tt = (e2[0] * q[0] + e2[1] * q[1] + e2[2] * q[2]) * inv;
      if (tt > 0.05 && tt < dist - 0.02) {
        hits++;
        if (first === null || tt < first) first = +tt.toFixed(3);
      }
    }
    return { hits, firstHitM: first };
  };
  const blockers = {};
  const meshes = {};
  root.traverse(x => { if (x.isMesh) meshes[x.name] = x; });
  const inkVisibleBefore = meshes.Pickup_ink ? meshes.Pickup_ink.visible : null;
  // hide ink BEFORE the ray test so the log never reports ink hits for the hidden-ink shot
  if (meshes.Pickup_ink) meshes.Pickup_ink.visible = false;
  for (const nm of Object.keys(riderPos)) {
    blockers[nm] = {
      ink: null,
      ink_rays: "not cast (Pickup_ink visible=false before ray test)",
      glass: meshes.Pickup_Glass ? rayHits(pos, riderPos[nm], meshes.Pickup_Glass) : null,
      paint: meshes.Pickup_Paint ? rayHits(pos, riderPos[nm], meshes.Pickup_Paint) : null,
    };
  }
  const glass = [];
  root.traverse(x => {
    if (x.isMesh && x.material && /glass/i.test(x.material.name || '')) {
      glass.push({ mesh: x.name, material: x.material.name, transparent: !!x.material.transparent, opacity: x.material.opacity });
    }
  });
  return {
    inkVisibleBefore: inkVisibleBefore,
    inkVisibleNow: meshes.Pickup_ink ? meshes.Pickup_ink.visible : false,
    inkHiddenBeforeRays: true,
    vehType: rsw.vehType, rigCat: rsw.rigCat, onFoot: rsw.onFoot,
    titleOpen: document.getElementById('title').classList.contains('open'),
    rigWorld: o.map(v => +v.toFixed(3)),
    camPos: pos.map(v => +v.toFixed(3)),
    lookAt: look.map(v => +v.toFixed(3)),
    frontDir: f.map(v => +v.toFixed(3)),
    distToRigM: +Math.hypot(pos[0] - o[0], pos[2] - o[2]).toFixed(2),
    fov: cam.fov,
    riderMeshes: rider.length, riderNames: rider.slice(0, 8),
    glass: glass,
    occluderHitsToRider: blockers,
  };
}
"""

srv = subprocess.Popen([sys.executable, "-m", "http.server", str(PORT), "--bind", "127.0.0.1"],
                       cwd=REPO, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
glb_sha = hashlib.sha256(open(GLB, "rb").read()).hexdigest() if os.path.exists(GLB) else "MISSING"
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
            "(() => { let ok = false; window.__rsw.scene.traverse(o => { if (o.name === 'Pickup_Root') ok = true; }); return ok; })()",
            timeout=90000)
        page.wait_for_timeout(900)
        page.click("#free-btn")
        page.wait_for_function("!document.getElementById('title').classList.contains('open')", timeout=15000)
        page.wait_for_timeout(700)
        page.keyboard.press("4")
        page.wait_for_function(
            "(() => { const roots = []; window.__rsw.scene.traverse(o => { if (o.name === 'Pickup_Root') roots.push(o); });"
            " for (const r of roots) { if (!r.getObjectByName('wheel_FL')) { const e = r.matrixWorld.elements; return Math.hypot(e[12], e[14]) > 1; } } return false; })()",
            timeout=20000)
        page.wait_for_timeout(1200)
        pin = page.evaluate(PIN)
        page.wait_for_timeout(900)
        pin2 = page.evaluate(PIN)
        page.screenshot(path=SHOT)
        browser.close()
    payload = {
        "url": "/index.html",
        "viewport": "390x844",
        "clicked": "#free-btn (title overlay dismissed)",
        "key": "4 -> setVeh('pickup')",
        "glb": "models/pickup/pickup.glb",
        "glb_sha256": glb_sha,
        "camera": "same pinned player pickup front-left 3/4 as pickup_rider_front_probe.py (fov 70), game loop renders",
        "diagnostic": "player pickup Pickup_ink mesh hidden (visible=false); this probe changes no GLB file",
        "pin": pin,
        "after_0_9s": pin2,
        "screenshot": "renders/pickup/pickup_rider_hidden_ink_390x844.png",
        "errors": errors[:8],
    }
finally:
    srv.terminate()
    with open(LOG, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, indent=1)
        fh.write("\n")
print(json.dumps(payload, indent=1))
