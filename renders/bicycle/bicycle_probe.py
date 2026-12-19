"""Bicycle proof: real-game 390x844 play-mode shots of the ridden bike + rider.

Runs the real game page in Playwright (Chromium, software WebGL), dismisses the
load screen and title overlay, waits for the GLB bike rig (Bicycle_Root with
Bicycle_Paint), selects the bicycle with key `2` (web/game.js
`if (e.key === '2') setVeh('bike')`), then:
 - pins the live game camera (camera.position.copy + lookAt + fov hooks, fov 70)
   to a side view, a front 3/4 view and a rear 3/4 view of the bike + rider,
  390x844 screenshots each;
 - reads the posed rider skeleton (hips, handL/R, footL/R bones) in the bike's
   local glTF frame and reports distances to the saddle top, both grips and the
   pedal zone (the rider is a SkinnedMesh: bind-pose geometry bounds do not
   show the seated pose, posed bones do);
 - holds ArrowUp and samples the wheel_F/wheel_R spin pivots and the crank
   group rotation to prove the real wheel meshes spin and the cranks turn;
 - for the scale shot: the phone-quality run has the parked-cars group hidden
   (all 22 parked pickups sit under a hidden `Group`), so one parked pickup
   copy is moved next to the bike, its parked group is made visible for the
  shot only, then both the position and the group visibility are restored;
 - records fetched GLB URL/bytes/SHA-256 and compares with models/bicycle/bicycle.glb.

Note: web/game.js makeGlbRig pulls wheel_F/wheel_R/crank_L/crank_R out of the
GLB root into rig-space spin pivots (addGlbWheel / cranks group); Bicycle_Root
keeps only Bicycle_Paint + Bicycle_ink. The probe therefore looks the animated
nodes up on the rig ancestor (rigRoot), not under Bicycle_Root.

Writes renders/bicycle/bicycle_probe.log and
renders/bicycle/bicycle_ride_{side,front_three_quarter,rear_three_quarter,town_pickup}_390x844.png.
Repo-relative paths only.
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
PORT = 8813
URL = "http://127.0.0.1:%d/index.html" % PORT
LOG = os.path.join(HERE, "bicycle_probe.log")
SHOT_SIDE = os.path.join(HERE, "bicycle_ride_side_390x844.png")
SHOT_FRONT = os.path.join(HERE, "bicycle_ride_front_three_quarter_390x844.png")
SHOT_REAR = os.path.join(HERE, "bicycle_ride_rear_three_quarter_390x844.png")
SHOT_TOWN = os.path.join(HERE, "bicycle_ride_town_pickup_390x844.png")
GLB = os.path.join(REPO, "models", "bicycle", "bicycle.glb")

HELPERS = r"""
  const vis = (o) => { for (let n = o; n; n = n.parent) if (!n.visible) return false; return true; };
  const scene = window.__rsw.scene;
  scene.updateMatrixWorld(true);
  const findRig = () => {
    let root = null;
    scene.traverse(o => { if (!root && o.name === 'Bicycle_Root' && o.getObjectByName('Bicycle_Paint') && vis(o)) root = o; });
    if (!root) return null;
    let rig = root;
    while (rig.parent && rig.parent !== scene) rig = rig.parent;
    return { root, rig };
  };
"""

JS_RIG = r"""
(() => {
""" + HELPERS + r"""
  const r = findRig();
  if (!r) return { error: 'no visible GLB bicycle rig (Bicycle_Root with Bicycle_Paint)' };
  const { root, rig } = r;
  const wpos = (nm) => {
    const m = rig.getObjectByName(nm);
    if (!m) return null;
    const v = m.position.clone();
    m.getWorldPosition(v);
    return [v.x, v.y, v.z];
  };
  const o = root.matrixWorld.elements;
  const wf = wpos('wheel_F'), wr = wpos('wheel_R');
  if (!wf || !wr) return { error: 'wheel_F or wheel_R missing on the rig' };
  let dx = wf[0] - wr[0], dz = wf[2] - wr[2];
  const dl = Math.hypot(dx, dz) || 1;
  const f = [dx / dl, 0, dz / dl];
  const side = [-f[2], 0, f[0]];
  const has = (n) => !!rig.getObjectByName(n);
  const childNames = [];
  root.children.forEach(c => childNames.push(c.name || c.type));
  return {
    vehType: window.__rsw.vehType, rigCat: window.__rsw.rigCat,
    rigRootName: rig.name || rig.type,
    rootWorld: [o[12], o[13], o[14]].map(v => +v.toFixed(3)),
    front: f.map(v => +v.toFixed(3)), side: side.map(v => +v.toFixed(3)),
    wheelFWorld: wf.map(v => +v.toFixed(3)), wheelRWorld: wr.map(v => +v.toFixed(3)),
    rootChildren: childNames,
    nodesOnRig: {
      wheel_F: has('wheel_F'), wheel_R: has('wheel_R'), crank_L: has('crank_L'), crank_R: has('crank_R'),
      Bicycle_Paint: has('Bicycle_Paint'), Bicycle_ink: has('Bicycle_ink'),
      Bicycle_Paint_under_root: !!root.getObjectByName('Bicycle_Paint'),
      Bicycle_ink_under_root: !!root.getObjectByName('Bicycle_ink'),
    },
    meshNamesOnRig: (() => { const a = []; rig.traverse(x => { if (x.isMesh) a.push(x.name); }); return a.sort(); })(),
    modelSource: (window.__rsw.modelSources || {})['playerVehicle.bike'] || null,
  };
})()
"""

JS_SPIN = r"""
(() => {
""" + HELPERS + r"""
  const r = findRig();
  if (!r) return { error: 'no rig' };
  const { rig } = r;
  const spinOf = (nm) => {
    const m = rig.getObjectByName(nm);
    if (!m) return null;
    let g = m.parent;
    while (g && g.rotation && Math.abs(g.rotation.y + Math.PI / 2) < 1e-4) g = g.parent;
    return g ? +g.rotation.z.toFixed(4) : null;
  };
  const wpos = (nm) => {
    const m = rig.getObjectByName(nm);
    const v = m.position.clone();
    m.getWorldPosition(v);
    return [v.x, v.y, v.z];
  };
  const root = rig.getObjectByName('Bicycle_Root');
  const e = root.matrixWorld.elements;
  return {
    wheel_F: spinOf('wheel_F'), wheel_R: spinOf('wheel_R'),
    crank_L: spinOf('crank_L'), crank_R: spinOf('crank_R'),
    wheelFWorld: wpos('wheel_F').map(v => +v.toFixed(3)),
    wheelRWorld: wpos('wheel_R').map(v => +v.toFixed(3)),
    bikeWorld: [e[12], e[13], e[14]].map(v => +v.toFixed(3)),
  };
})()
"""

JS_RIDER = r"""
(() => {
""" + HELPERS + r"""
  const r = findRig();
  if (!r) return { error: 'no rig' };
  const { root, rig } = r;
  const isDesc = (o, a) => { for (let n = o; n; n = n.parent) if (n === a) return true; return false; };
  const inv = root.matrixWorld.clone().invert();
  const meshes = [];
  const bones = {};
  rig.traverse(x => {
    if (x.isMesh && vis(x) && !isDesc(x, root)) {
      const mats = Array.isArray(x.material) ? x.material : [x.material];
      const mn = mats.map(m => (m && m.name) || '');
      if (mn.length && !mn.some(q => /^ink$|mat_bicycle/i.test(q))) {
        meshes.push({ name: x.name || x.type, type: x.type, material: mn[0] });
      }
    }
    if (x.isSkinnedMesh && x.skeleton && vis(x)) {
      for (const bn of x.skeleton.bones) {
        if (!bn || !bn.name) continue;
        const key = bn.name.replace(/\d+$/, '');
        if (bones[key] && bones[key].n > bn.name.length) continue;
        const v = bn.position.clone();
        bn.getWorldPosition(v);
        v.applyMatrix4(inv);
        bones[key] = { bone: bn.name, local: [v.x, v.y, v.z].map(q => +q.toFixed(3)), n: bn.name.length };
      }
    }
  });
  if (!meshes.length) return { error: 'no rider meshes found' };
  const targets = {
    saddle_top: [0.0, 0.977, 0.30],
    saddle_rear: [0.0, 0.977, 0.40],
    saddle_nose: [0.0, 0.960, 0.16],
    grip_L: [-0.33, 1.145, -0.26],
    grip_R: [0.33, 1.145, -0.26],
    pedal_zone: [0.0, 0.20, 0.05],
  };
  const dist = (a, b) => +Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]).toFixed(3);
  const check = {};
  for (const bn of ['hips', 'spine', 'chest', 'head', 'handL', 'handR', 'footL', 'footR']) {
    if (!bones[bn]) continue;
    const p = bones[bn].local;
    const row = { bone: bones[bn].bone, local: p };
    for (const [tn, tp] of Object.entries({ saddle_top: targets.saddle_top, saddle_nose: targets.saddle_nose,
                                              grip_L: targets.grip_L, grip_R: targets.grip_R, pedal_zone: targets.pedal_zone })) {
      row['dist_' + tn] = dist(p, tp);
    }
    check[bn] = row;
  }
  return {
    parts: meshes.length,
    riderMeshes: meshes.map(m => m.name),
    riderMaterials: [...new Set(meshes.map(m => m.material))],
    riderSkins: meshes.filter(m => m.type === 'SkinnedMesh').length,
    bonesFound: Object.keys(bones).length,
    poseLocal: check,
  };
})()
"""

JS_FRAME = r"""
(args) => {
""" + HELPERS + r"""
  const mode = args.mode;
  const r = findRig();
  if (!r) return { error: 'no rig' };
  const { root, rig } = r;
  const e = root.matrixWorld.elements;
  const origin = [e[12], e[13], e[14]];
  const wpos = (nm) => {
    const m = rig.getObjectByName(nm);
    const v = m.position.clone();
    m.getWorldPosition(v);
    return [v.x, v.y, v.z];
  };
  const wf = wpos('wheel_F'), wr = wpos('wheel_R');
  let dx = wf[0] - wr[0], dz = wf[2] - wr[2];
  const dl = Math.hypot(dx, dz) || 1;
  const f = [dx / dl, 0, dz / dl];
  const side = [-f[2], 0, f[0]];
  const boxCorners = (obj) => {
    const out = [];
    obj.traverse(x => {
      if (!x.isMesh || !vis(x)) return;
      const g = x.geometry;
      if (!g || !g.attributes || !g.attributes.position) return;
      if (!g.boundingBox) g.computeBoundingBox();
      const bb = g.boundingBox;
      for (const xx of [bb.min.x, bb.max.x]) for (const yy of [bb.min.y, bb.max.y]) for (const zz of [bb.min.z, bb.max.z]) {
        const p = x.position.clone().set(xx, yy, zz).applyMatrix4(x.matrixWorld);
        out.push([p.x, p.y, p.z]);
      }
    });
    return out;
  };
  const extreme = (pts) => {
    const mn = [0, 1, 2].map(k => Math.min(...pts.map(p => p[k])));
    const mx = [0, 1, 2].map(k => Math.max(...pts.map(p => p[k])));
    return { mn, mx, centre: [0, 1, 2].map(k => (mn[k] + mx[k]) / 2), size: [0, 1, 2].map(k => +(mx[k] - mn[k]).toFixed(3)) };
  };
  let pts = boxCorners(rig);
  if (!pts.length) return { error: 'no bike/rider meshes for framing' };
  let dir, camY, centre, pickupInfo = null, fitK = 0.88;
  if (mode === 'side') {
    dir = side; camY = origin[1] + 0.95;
    centre = [origin[0], origin[1] + 0.95, origin[2]];
  } else if (mode === 'front') {
    dir = [f[0] * 0.80 + side[0] * 0.60, 0, f[2] * 0.80 + side[2] * 0.60];
    camY = origin[1] + 1.05;
    centre = [origin[0], origin[1] + 0.95, origin[2]];
  } else if (mode === 'rear') {
    dir = [-f[0] * 0.80 - side[0] * 0.55, 0, -f[2] * 0.80 - side[2] * 0.55];
    camY = origin[1] + 1.05;
    centre = [origin[0], origin[1] + 0.95, origin[2]];
  } else if (mode === 'town') {
    // Pick the parked pickup copy with the lightest body tint (some parked
    // colours are near black), move it ahead of the bike, parallel to it.
    let pickup = null, bestScore = -1, hiddenGroup = null;
    scene.traverse(x => {
      if (x.name !== 'Pickup_Root') return;
      let top = x;
      while (top.parent && top.parent !== scene) top = top.parent;
      if (top === rig) return;
      let score = 0, n = 0;
      x.traverse(m => {
        if (!m.isMesh || !m.material) return;
        const mats = Array.isArray(m.material) ? m.material : [m.material];
        for (const mt of mats) {
          if (mt && mt.color && !/ink/i.test(mt.name || '')) { score += (mt.color.r + mt.color.g + mt.color.b) / 3; n++; }
        }
      });
      const avg = n ? score / n : 0;
      if (avg > bestScore) {
        bestScore = avg;
        pickup = x;
        let c = x;
        while (c.parent && c.parent !== scene && c.parent.parent !== scene) c = c.parent;
        hiddenGroup = c.parent && c.parent !== scene ? c.parent : null;
      }
    });
    if (!pickup) return { error: 'no parked pickup found in scene' };
    let copy = pickup;
    while (copy.parent && copy.parent !== scene && copy.parent.parent !== scene) copy = copy.parent;
    window.__pickupRestore = {
      obj: copy, pos: copy.position.clone(), rotY: copy.rotation.y,
      group: hiddenGroup, groupVisible: hiddenGroup ? hiddenGroup.visible : null,
      tintScore: +bestScore.toFixed(3),
    };
    if (hiddenGroup && !hiddenGroup.visible) hiddenGroup.visible = true;
    // Align the pickup's long axis (template local z) with the bike forward.
    copy.rotation.y = Math.atan2(f[0], f[2]);
    copy.updateMatrixWorld(true);
    scene.updateMatrixWorld(true);
    const c0 = boxCorners(copy);
    if (!c0.length) {
      if (hiddenGroup) hiddenGroup.visible = window.__pickupRestore.groupVisible;
      window.__pickupRestore = null;
      return { error: 'parked pickup copy has no meshes' };
    }
    const ex0 = extreme(c0);
    const want = [origin[0] + f[0] * 0.40 - side[0] * 2.05, 0, origin[2] + f[2] * 0.40 - side[2] * 2.05];
    copy.position.x += want[0] - ex0.centre[0];
    copy.position.z += want[2] - ex0.centre[2];
    copy.position.y += origin[1] - ex0.mn[1];
    copy.updateMatrixWorld(true);
    scene.updateMatrixWorld(true);
    const c1 = boxCorners(copy);
    const ex1 = extreme(c1);
    pickupInfo = {
      copyName: copy.name || copy.type, parentName: (hiddenGroup && (hiddenGroup.name || hiddenGroup.type)) || null,
      parkedPosBefore: window.__pickupRestore.pos.toArray().map(v => +v.toFixed(3)),
      parkedRotBefore: +window.__pickupRestore.rotY.toFixed(3),
      parkedTintAvg: +window.__pickupRestore.tintScore,
      parkedGroupWasHidden: !!(window.__pickupRestore.groupVisible === false),
      parkedGroupTempVisible: hiddenGroup ? hiddenGroup.visible : null,
      sizeM: ex0.size,
      movedToCentre: ex1.centre.map(v => +v.toFixed(3)),
      modelSource: (window.__rsw.modelSources || {})['car.pickup'] || null,
    };
    // Frame on the bike only (~45% of screen width, fitK 0.42) with the pickup
    // parked parallel on the far side, filling the frame behind it.
    centre = [origin[0] + f[0] * 0.45, origin[1] + 0.95, origin[2] + f[2] * 0.45];
    dir = [f[0] * 0.20 + side[0] * 0.98, 0, f[2] * 0.20 + side[2] * 0.98];
    camY = origin[1] + 1.15;
    fitK = 0.42;
  } else {
    return { error: 'bad mode ' + mode };
  }
  const dl2 = Math.hypot(dir[0], dir[2]) || 1;
  dir = [dir[0] / dl2, 0, dir[2] / dl2];
  const cam = window.__rsw.camera;
  const fov = 70;
  const aspect = 390 / 844;
  const tanV = Math.tan(fov * Math.PI / 360), tanH = tanV * aspect;
  const lookAt = cam.position.clone().set(centre[0], centre[1] + (mode === 'town' ? 0 : 0.0), centre[2]);
  const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
  const norm = (v) => { const l = Math.hypot(v[0], v[1], v[2]) || 1; return [v[0] / l, v[1] / l, v[2] / l]; };
  const basisAt = (eye, target) => {
    const z = norm([eye[0] - target[0], eye[1] - target[1], eye[2] - target[2]]);
    const x = norm([z[2], 0, -z[0]]);           // up (0,1,0) x z
    const y = [z[1] * x[2] - z[2] * x[1], z[2] * x[0] - z[0] * x[2], z[0] * x[1] - z[1] * x[0]];
    return { x, y, z };
  };
  const fits = (dist) => {
    const eye = [lookAt.x + dir[0] * dist, camY, lookAt.z + dir[2] * dist];
    const tgt = [lookAt.x, lookAt.y, lookAt.z];
    const b = basisAt(eye, tgt);
    for (const p of pts) {
      const rel = [p[0] - eye[0], p[1] - eye[1], p[2] - eye[2]];
      const zc = -dot(rel, b.z);
      if (zc <= 0.2) return false;
      if (Math.abs(dot(rel, b.x)) > tanH * fitK * zc) return false;
      if (Math.abs(dot(rel, b.y)) > tanV * 0.80 * zc) return false;
    }
    return true;
  };
  let lo = 1.2, hi = 80;
  for (let it = 0; it < 50; it++) {
    const mid = (lo + hi) / 2;
    if (fits(mid)) hi = mid; else lo = mid;
  }
  const dist = hi;
  const eyeArr = [lookAt.x + dir[0] * dist, camY, lookAt.z + dir[2] * dist];
  const b = basisAt(eyeArr, [lookAt.x, lookAt.y, lookAt.z]);
  const m4 = cam.matrixWorld.clone();
  const el = m4.elements;
  el[0] = b.x[0]; el[1] = b.x[1]; el[2] = b.x[2]; el[3] = 0;
  el[4] = b.y[0]; el[5] = b.y[1]; el[6] = b.y[2]; el[7] = 0;
  el[8] = b.z[0]; el[9] = b.z[1]; el[10] = b.z[2]; el[11] = 0;
  el[12] = 0; el[13] = 0; el[14] = 0; el[15] = 1;
  const quat = cam.quaternion.clone().setFromRotationMatrix(m4);
  window.__pinPos = cam.position.clone().set(eyeArr[0], eyeArr[1], eyeArr[2]);
  window.__pinQuat = quat;
  cam.position.copy = function () {
    cam.position.set(window.__pinPos.x, window.__pinPos.y, window.__pinPos.z);
    return this;
  };
  cam.lookAt = function () { cam.quaternion.copy(window.__pinQuat); };
  if (!cam.__fovPinned) {
    Object.defineProperty(cam, 'fov', { get: () => 70, set: () => {}, configurable: true });
    cam.__fovPinned = true;
  }
  cam.updateProjectionMatrix();
  return {
    mode, camPos: eyeArr.map(v => +v.toFixed(3)), lookAt: [lookAt.x, lookAt.y, lookAt.z].map(v => +v.toFixed(3)),
    dist: +dist.toFixed(2), fov: 70, pts: pts.length, pickup: pickupInfo,
    bikeWorld: origin.map(v => +v.toFixed(3)), front: f.map(v => +v.toFixed(3)),
  };
}
"""

JS_RESTORE_PICKUP = r"""
(() => {
  const r = window.__pickupRestore;
  if (!r || !r.obj) return { restored: false };
  r.obj.position.copy(r.pos);
  if (typeof r.rotY === 'number') r.obj.rotation.y = r.rotY;
  r.obj.updateMatrixWorld(true);
  if (r.group) r.group.visible = r.groupVisible;
  window.__rsw.scene.updateMatrixWorld(true);
  window.__pickupRestore = null;
  return { restored: true, groupVisibleAfter: r.group ? r.group.visible : null };
})()
"""

JS_RIDER_COUNT = r"""
(() => {
""" + HELPERS + r"""
  const r = findRig();
  if (!r) return 0;
  const { root, rig } = r;
  const isDesc = (o, a) => { for (let n = o; n; n = n.parent) if (n === a) return true; return false; };
  let n = 0;
  rig.traverse(x => {
    if (!x.isSkinnedMesh || !vis(x) || isDesc(x, root)) return;
    n++;
  });
  return n;
})()
"""

JS_VISIBLE_BIKE = r"""
(() => {
  try {
""" + HELPERS + r"""
    return window.__rsw.vehType === 'bike' && !!findRig();
  } catch (e) { return false; }
})()
"""


def main():
    t0 = time.time()

    def log(*a):
        print("%.1f" % (time.time() - t0), *a, flush=True)

    glb_sha = hashlib.sha256(open(GLB, "rb").read()).hexdigest() if os.path.exists(GLB) else "MISSING"
    glb_len = os.path.getsize(GLB) if os.path.exists(GLB) else 0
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
            log("loaded")
            page.wait_for_function("window.__rsw && window.__rsw.scene", timeout=90000)
            log("scene ok")
            page.wait_for_function(
                "(() => { const l = window.__rswLoad; return !l || l.state === 'ready' || l.state === 'dismissed'; })()",
                timeout=150000)
            page.evaluate("(() => { const l = window.__rswLoad; if (l && l.state === 'ready') l.dismiss(); })()")
            page.wait_for_timeout(1200)
            page.wait_for_function("!document.getElementById('load-screen')", timeout=15000)
            log("load screen dismissed")
            # Phone boot trickles vehicle GLBs after the title; wait for the GLB
            # Bicycle_Root (with Bicycle_Paint) to exist, then press key 2.
            page.wait_for_function(
                "(() => { let ok = false; window.__rsw.scene.traverse(o => { if (o.name === 'Bicycle_Root' && o.getObjectByName('Bicycle_Paint')) ok = true; }); return ok; })()",
                timeout=240000)
            log("bike GLB rig present")
            page.wait_for_timeout(900)
            for _ in range(80):
                page.evaluate("(() => { const t = document.getElementById('title'); if (t && t.classList.contains('open')) document.getElementById('free-btn').click(); })()")
                page.keyboard.press("2")
                page.wait_for_timeout(500)
                if page.evaluate(JS_VISIBLE_BIKE) and not page.evaluate("document.getElementById('title').classList.contains('open')"):
                    break
            page.wait_for_function("!document.getElementById('title').classList.contains('open')", timeout=20000)
            page.wait_for_function(JS_VISIBLE_BIKE, timeout=30000)
            log("bike selected and visible")
            page.wait_for_timeout(1500)
            for _ in range(40):
                if page.evaluate(JS_RIDER_COUNT) >= 3:
                    break
                page.wait_for_timeout(500)
            page.wait_for_timeout(2500)
            find = page.evaluate(JS_RIG)
            rider = page.evaluate(JS_RIDER)
            log("rig", json.dumps(find)[:400])
            log("rider", json.dumps(rider)[:600])
            spin0 = page.evaluate(JS_SPIN)
            page.keyboard.down("ArrowUp")
            page.wait_for_timeout(3500)
            spin1 = page.evaluate(JS_SPIN)
            page.wait_for_timeout(900)
            page.keyboard.up("ArrowUp")
            page.wait_for_timeout(600)
            spin2 = page.evaluate(JS_SPIN)
            log("spin", spin0, spin1, spin2)
            views = {}
            for vn, shot in (("side", SHOT_SIDE), ("front", SHOT_FRONT), ("rear", SHOT_REAR)):
                pin = page.evaluate(JS_FRAME, {"mode": vn})
                page.wait_for_timeout(1000)
                page.screenshot(path=shot)
                views[vn] = {"pin": pin, "screenshot": os.path.relpath(shot, REPO).replace(os.sep, "/")}
                log("shot", vn, json.dumps(pin)[:220])
            town_pin = page.evaluate(JS_FRAME, {"mode": "town"})
            page.wait_for_timeout(1100)
            page.screenshot(path=SHOT_TOWN)
            restored = page.evaluate(JS_RESTORE_PICKUP)
            views["town"] = {"pin": town_pin, "screenshot": os.path.relpath(SHOT_TOWN, REPO).replace(os.sep, "/"),
                             "pickup_restored": restored}
            log("shot town", json.dumps(town_pin)[:300])
            res_urls = page.evaluate(
                "performance.getEntriesByType('resource').map(e => e.name).filter(n => /[.]glb(\\?|$)/i.test(n))")
            page_model_source = page.evaluate(
                "(() => { const m = window.__rsw.modelSources || {}; return {bike: m['playerVehicle.bike'] || null, pickup: m['car.pickup'] || null}; })()")
            last_frame_error = page.evaluate("window.__rsw.lastFrameError || null")
            browser.close()

        def spin_delta(a, b, k):
            if a is None or b is None or k not in a or k not in b:
                return None
            d = b[k] - a[k]
            while d > 3.141592653589793:
                d -= 2 * 3.141592653589793
            while d < -3.141592653589793:
                d += 2 * 3.141592653589793
            return round(d, 4)

        d01 = {k: spin_delta(spin0, spin1, k) for k in ("wheel_F", "wheel_R", "crank_L", "crank_R")}
        d12 = {k: spin_delta(spin1, spin2, k) for k in ("wheel_F", "wheel_R", "crank_L", "crank_R")}
        d02 = {k: spin_delta(spin0, spin2, k) for k in ("wheel_F", "wheel_R", "crank_L", "crank_R")}
        spin_check = {
            "t1_t0": d01, "t2_t1": d12, "t2_t0": d02,
            "samples": {"t0": spin0, "t1": spin1, "t2": spin2},
            "wheel_F_spun": bool(any(v not in (None, 0.0) for v in (d01["wheel_F"], d12["wheel_F"], d02["wheel_F"]))),
            "wheel_R_spun": bool(any(v not in (None, 0.0) for v in (d01["wheel_R"], d12["wheel_R"], d02["wheel_R"]))),
            "crank_turned": bool(any(v not in (None, 0.0) for v in (d01["crank_L"], d12["crank_L"], d02["crank_L"]))),
            "bike_moved_m": round(sum((spin2["bikeWorld"][i] - spin0["bikeWorld"][i]) ** 2 for i in range(3)) ** 0.5, 3)
            if spin0.get("bikeWorld") and spin2.get("bikeWorld") else None,
            "note": "angle samples are wrapped to (-pi, pi]; opposite signs across t1->t2 are one wrap at +-pi",
        }
        pose = (rider or {}).get("poseLocal", {})
        seated = {
            "rider_meshes": (rider or {}).get("riderMeshes"),
            "rider_materials": (rider or {}).get("riderMaterials"),
            "rider_skinned_meshes": (rider or {}).get("riderSkins"),
            "bones_found": (rider or {}).get("bonesFound"),
            "pose_local_bike_frame": pose,
            "targets_local": {
                "saddle_top": [0.0, 0.977, 0.30], "saddle_nose": [0.0, 0.960, 0.16],
                "grip_L": [-0.33, 1.145, -0.26], "grip_R": [0.33, 1.145, -0.26],
                "pedal_zone": [0.0, 0.20, 0.05],
            },
            "hips_on_saddle": bool(pose.get("hips") and pose["hips"]["dist_saddle_top"] <= 0.14),
            "hands_on_grips": bool(pose.get("handL") and pose.get("handR")
                                   and max(pose["handL"]["dist_grip_L"], pose["handR"]["dist_grip_R"]) <= 0.12),
            "feet_at_pedals": bool(pose.get("footL") and pose.get("footR")
                                   and max(pose["footL"]["dist_pedal_zone"], pose["footR"]["dist_pedal_zone"]) <= 0.40),
        }
        fetched_url = None
        for ru in res_urls or []:
            if ru.replace("\\", "/").lower().endswith("/models/bicycle/bicycle.glb"):
                fetched_url = ru
                break
        if fetched_url is None:
            fetched_url = URL.rsplit("/", 1)[0] + "/models/bicycle/bicycle.glb"
        try:
            with urllib.request.urlopen(fetched_url, timeout=15) as r:
                fetched_bytes = r.read()
            fetched_len = len(fetched_bytes)
            fetched_sha = hashlib.sha256(fetched_bytes).hexdigest()
        except Exception as exc:
            fetched_len, fetched_sha = 0, "FETCH_ERROR: %s" % exc
        payload = {
            "url": "/index.html",
            "viewport": "390x844",
            "clicked": "#free-btn (title overlay dismissed); #load-screen wait+ready+dismiss",
            "key": "2 -> setVeh('bike')",
            "rig_find": find,
            "rider_seated": seated,
            "spin_check": spin_check,
            "views": views,
            "glb": "models/bicycle/bicycle.glb",
            "glb_bytes": glb_len,
            "glb_sha256": glb_sha,
            "page_modelSources": page_model_source,
            "glb_resource_urls": res_urls,
            "glb_fetched_url": fetched_url,
            "glb_fetched_bytes": fetched_len,
            "glb_fetched_sha256": fetched_sha,
            "glb_fetched_matches_local": fetched_sha == glb_sha,
            "camera": "live game camera pinned (camera.position.copy + lookAt quaternion + fov hooks, fov 70); game loop keeps rendering",
            "town_pickup_note": "one parked pickup copy was moved next to the bike in the live town for the scale shot; its parked group was hidden by phone quality and was shown for the shot only; position and group visibility restored right after",
            "last_frame_error": last_frame_error,
            "errors": errors[:8],
        }
    finally:
        srv.terminate()
        if payload:
            with open(LOG, "w", encoding="utf-8") as fh:
                json.dump(payload, fh, indent=1)
                fh.write("\n")
    summary = {k: payload.get(k) for k in ("glb_bytes", "glb_sha256", "glb_fetched_matches_local", "page_modelSources",
                                           "rider_seated", "spin_check", "last_frame_error", "errors")}
    print(json.dumps(summary, indent=1))
    print("PROBE_DONE")


if __name__ == "__main__":
    main()
