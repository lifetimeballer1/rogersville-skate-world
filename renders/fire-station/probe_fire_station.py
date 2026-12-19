"""Fire-station proof: real-game 390x844 phone probe, day and night, with the
rebuilt building in place in the town (evidence E2-E6).

Runs the real web/index.html + web/game.js in Playwright (Chromium, software
WebGL), dismisses the load screen and title overlay, waits for the rebuilt
fire-station GLB (root `building-model-fire-station`, `FireStation_Paint`) to
load into the town, reads its live placement and world bounds from the scene,
sets the free-skate time of day with the game's own T key (Noon = day,
Night = night), and screenshots the real page at 390 x 844:
  fire_station_phone_{day,night}_390x844.png          forecourt front (extra)
  fire_station_{day,night}_street_390x844.png         E1 Wheeler Street (gameplay chase camera)
  fire_station_{day,night}_left_390x844.png           E2 left side
  fire_station_{day,night}_right_390x844.png          E2 right side
  fire_station_{day,night}_back_390x844.png           E2 back
  fire_station_{day,night}_34_390x844.png             E4 3/4 view
  fire_station_{day,night}_roof_390x844.png           E3 roof top (night = G9)
The street shots use the real gameplay chase camera through
window.__rsw.setPlayerPos. The framed views place the page camera in the same
scene through a probe-only hook on window.__rsw.renderer.render (no game file
is edited); the player is parked out of frame by setPlayerPos.
Measures the night roof-plane median luma and share above 18 sRGB (G9) on the
night roof shot, inside the roof deck rect (no parapet, wall or ground).
E6: buildingOverrides.report() entry for fire-station (name, anchor, yaw,
footprint, clear, pad, old, collide, modelSize), warnings check, removedBy,
colliders, modelsInScene and the modelPack report.
Records the fetched GLB URL/bytes/SHA-256 against models/fire-station/fire-station.glb.
Repo-relative paths only; log written to renders/fire-station/probe_fire_station.log.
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
PORT = 8815
URL = "http://127.0.0.1:%d/index.html" % PORT
GLB = os.path.join(REPO, "models", "fire-station", "fire-station.glb")
LOG = os.path.join(HERE, "probe_fire_station.log")
ROOF_RECT = (80, 355, 320, 448)   # x0,y0,x1,y1 on the 390x844 night roof shot: roof deck inside the parapet
SHOT = lambda name: os.path.join(HERE, name + ".png")

JS_FIND = r"""
(() => {
  const scene = window.__rsw.scene;
  scene.updateMatrixWorld(true);
  const vis = (o) => { for (let n = o; n; n = n.parent) if (!n.visible) return false; return true; };
  let paint = null;
  scene.traverse(o => { if (o.isMesh && o.name === 'FireStation_Paint' && vis(o)) paint = o; });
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
    modelSource: (window.__rsw.modelSources || {})['building.fire-station'] || null,
  };
})()
"""

JS_REPORT = r"""
(() => {
  const b = window.__rsw.buildingOverrides.report();
  const entry = (b.active || []).find(x => x.id === 'fire-station') || null;
  const inactive = (b.inactive || []).filter(x => x.id === 'fire-station');
  const mp = window.__rsw.modelPack.report();
  return {
    entry, inactive,
    warnings: b.warnings || [],
    removedBy: (b.removedBy || {})['fire-station'] || null,
    colliders: {
      added: ((b.colliders && b.colliders.added) || []).includes('fire-station'),
      skipped: ((b.colliders && b.colliders.skipped) || []).filter(x => x.id === 'fire-station'),
    },
    modelsInScene: b.modelsInScene,
    modelPack: {
      loadedFire: (mp.loaded || []).includes('fire-station'),
      failedFire: (mp.failed || []).filter(x => x.id === 'fire-station'),
      warningsFire: (mp.warnings || []).filter(x => x.id === 'fire-station'),
      warningsCount: (mp.warnings || []).length,
    },
  };
})()
"""

JS_ROOT = r"""
(() => {
  const scene = window.__rsw.scene;
  scene.updateMatrixWorld(true);
  let paint = null;
  scene.traverse(o => { if (o.isMesh && o.name === 'FireStation_Paint') paint = o; });
  if (!paint) return null;
  let root = paint;
  while (root.parent && root.parent !== scene && root.parent.name !== 'building-overrides') root = root.parent;
  const V = root.position.constructor;
  const wp = new V(); root.getWorldPosition(wp);
  const wq = new root.quaternion.constructor(); root.getWorldQuaternion(wq);
  const fwd = new V(0, 0, -1).applyQuaternion(wq);
  // screen-right when looking at the building from its front (-fwd): world right = (fwd.z, 0, -fwd.x) reversed
  const right = new V(-fwd.z, 0, fwd.x);
  window.__fsRoot = { x: wp.x, y: wp.y, z: wp.z, fwdx: fwd.x, fwdz: fwd.z, rx: right.x, rz: right.z };
  return window.__fsRoot;
})()
"""

JS_CHASE = r"""
(([dist, ang]) => {
  const r = window.__fsRoot;
  if (!r) return { error: 'no root' };
  const a = ang * Math.PI / 180;
  const vx = r.x + r.fwdx * Math.cos(a) * dist + r.rx * Math.sin(a) * dist;
  const vz = r.z + r.fwdz * Math.cos(a) * dist + r.rz * Math.sin(a) * dist;
  const ga = window.__rsw.groundAuthority;
  if (ga && !ga.__probeWrapped) {
    const orig = ga.height.bind(ga);
    ga.height = (x, y) => { try { const z = orig(x, y); return Number.isFinite(z) ? z : -11.2; } catch (e) { return -11.2; } };
    ga.__probeWrapped = true;
  }
  window.__probeView = null;
  const h = Math.atan2(r.x - vx, vz - r.z);
  window.__rsw.setPlayerPos(vx, -vz, h);
  window.__rsw.setPlayerV(0);
  return { player: [+vx.toFixed(2), +(-vz).toFixed(2), +h.toFixed(4)], dist: +dist.toFixed(1), ang };
})
"""

JS_VIEW = r"""
(([ro, fo, hgt, lookH]) => {
  const r = window.__fsRoot;
  if (!r) return { error: 'no root' };
  const pos = [
    r.x + r.rx * ro + r.fwdx * fo,
    r.y + hgt,
    r.z + r.rz * ro + r.fwdz * fo,
  ];
  const look = [r.x, r.y + lookH, r.z];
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
  window.__probeView = { pos, look };
  return { pos: pos.map(v => +v.toFixed(2)), look: look.map(v => +v.toFixed(2)) };
})
"""

JS_VIEW_CLEAR = "(() => { window.__probeView = null; return true; })()"

JS_CAM = r"""
(() => {
  const c = window.__rsw.camera;
  const p = c.position;
  return {
    camThree: [p.x, p.y, p.z].map(v => +v.toFixed(2)),
    fov: +c.fov.toFixed(1), aspect: +c.aspect.toFixed(3),
    timeOfDay: window.__rsw.timeOfDay,
  };
})()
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

            def on_response(resp):
                if "fire-station.glb" in resp.url:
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
                "(() => { let ok = false; const sc = window.__rsw.scene; if (sc) sc.traverse(o => { if (o.isMesh && o.name === 'FireStation_Paint') ok = true; }); return ok; })()",
                timeout=300000)
            log("fire-station GLB in town")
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
                raise RuntimeError("fire-station not found in scene")
            rep = page.evaluate(JS_REPORT)
            log("E6 report:", json.dumps(rep))
            payload["report"] = rep
            page.evaluate(JS_ROOT)

            def shoot_chase(name, tod, dist, ang):
                set_tod(page, tod, log)
                page.wait_for_timeout(3800 if tod == "Night" else 3200)
                info = page.evaluate(JS_CHASE, [dist, ang])
                page.wait_for_timeout(1800)
                cam = page.evaluate(JS_CAM)
                page.screenshot(path=SHOT(name))
                log("saved", name, "cam", json.dumps(cam), "place", json.dumps(info))
                payload.setdefault("cams", {})[name] = cam

            def shoot_view(name, tod, ro, fo, hgt, lookH):
                set_tod(page, tod, log)
                page.wait_for_timeout(3800 if tod == "Night" else 3200)
                v = page.evaluate(JS_VIEW, [ro, fo, hgt, lookH])
                page.wait_for_timeout(900)
                page.screenshot(path=SHOT(name))
                log("saved", name, "view", json.dumps(v), "tod", page.evaluate("window.__rsw.timeOfDay"))
                payload.setdefault("views", {})[name] = v

            # E2/E3: forecourt front elevation + Wheeler Street gameplay chase, day and night
            for tod, tag in (("Noon", "day"), ("Night", "night")):
                shoot_view("fire_station_phone_%s_390x844" % tag, tod, 0.0, 30.0, 5.5, 5.4)
            for tod, tag in (("Night", "night"), ("Noon", "day")):
                shoot_chase("fire_station_%s_street_390x844" % tag, tod, 59.3, 59.6)
            # E4/E5: left side, right side, back, 3/4 and roof top, day and night
            views = [
                ("left", 29.0, 4.0, 7.0, 5.2),
                ("right", -29.0, 4.0, 7.0, 5.2),
                ("back", 8.0, -27.0, 9.0, 5.0),
                ("34", -20.0, 22.0, 10.0, 5.2),
                ("roof", 0.0, 22.0, 32.0, 4.5),
            ]
            for label, ro, fo, hgt, lookH in views:
                for tod, tag in (("Noon", "day"), ("Night", "night")):
                    shoot_view("fire_station_%s_%s_390x844" % (tag, label), tod, ro, fo, hgt, lookH)
            page.evaluate(JS_VIEW_CLEAR)
            browser.close()
        log("fetched GLB:", json.dumps(fetched))
        log("match local GLB:", fetched.get("sha256") == glb_sha and fetched.get("bytes") == len(glb_bytes))
        log("errors:", len(errors), errors[:5])
        payload["errors"] = errors[:10]
        payload["glb_sha_match"] = (fetched.get("sha256") == glb_sha)
        # G9: night roof-plane luma on the real night roof shot (roof deck only)
        im = Image.open(SHOT("fire_station_night_roof_390x844")).convert("L")
        x0, y0, x1, y1 = ROOF_RECT
        arr = np.asarray(im.crop((x0, y0, x1, y1)), dtype=np.float32)
        roofstat = {"rect": list(ROOF_RECT), "median": round(float(np.median(arr)), 2),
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
        f.write("FIRE STATION PHONE PROBE 390x844 day + night (E2-E6)\n")
        f.write("local GLB: %s bytes sha256 %s\n" % (len(glb_bytes), glb_sha))
        f.write("\n".join(lines) + "\n")
        f.write("PAYLOAD " + json.dumps(payload) + "\n")
        f.write("PROBE_DONE\n")
    print("PROBE_DONE")


if __name__ == "__main__":
    main()
