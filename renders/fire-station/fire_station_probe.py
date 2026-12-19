"""Fire-station proof: real-game 390x844 phone probe, day and night, from the
street with the rebuilt building in place in the town.

Runs the real web/index.html + web/game.js in Playwright (Chromium, software
WebGL), dismisses the load screen and title overlay, waits for the rebuilt
fire-station GLB (root `fire-station` with `FireStation_Paint`) to load into
the town through data/game/building_overrides.json, reads its live placement
and world bounds from the scene, places the player on the street in front of
the facade with window.__rsw.setPlayerPos, sets the free-skate time of day
with the game's own T key (Noon = day, Night = night), and screenshots:
  renders/fire-station/fire_station_phone_day_390x844.png    (forecourt, 18 m)
  renders/fire-station/fire_station_phone_night_390x844.png
  renders/fire-station/fire_station_street_day_390x844.png   (Wheeler Street)
  renders/fire-station/fire_station_street_night_390x844.png
Records the fetched GLB URL/bytes/SHA-256 against models/fire-station/fire-station.glb.
Repo-relative paths only; log written to renders/fire-station/fire_station_probe.log.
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
PORT = 8815
URL = "http://127.0.0.1:%d/index.html" % PORT
GLB = os.path.join(REPO, "models", "fire-station", "fire-station.glb")
LOG = os.path.join(HERE, "fire_station_probe.log")
SHOT_DAY = os.path.join(HERE, "fire_station_phone_day_390x844.png")
SHOT_NIGHT = os.path.join(HERE, "fire_station_phone_night_390x844.png")
SHOT_STREET_DAY = os.path.join(HERE, "fire_station_street_day_390x844.png")
SHOT_STREET_NIGHT = os.path.join(HERE, "fire_station_street_night_390x844.png")

JS_FIND = r"""
(() => {
  const scene = window.__rsw.scene;
  scene.updateMatrixWorld(true);
  const vis = (o) => { for (let n = o; n; n = n.parent) if (!n.visible) return false; return true; };
  let paint = null, root = null;
  scene.traverse(o => {
    if (o.isMesh && o.name === 'FireStation_Paint' && vis(o)) paint = o;
  });
  if (!paint) return { found: false };
  // model root = the building node placed by building_overrides under the
  // 'building-overrides' group (not the group itself)
  let p = paint;
  while (p.parent && p.parent !== scene && p.parent.name !== 'building-overrides') p = p.parent;
  root = p;
  const wp = new (root.position.constructor)();
  root.getWorldPosition(wp);
  const wq = new (root.quaternion.constructor)();
  root.getWorldQuaternion(wq);
  const fwd = new (root.position.constructor)(0, 0, -1).applyQuaternion(wq);
  // world AABB of the building meshes
  let minx = 1e9, maxx = -1e9, miny = 1e9, maxy = -1e9, minz = 1e9, maxz = -1e9;
  root.traverse(o => {
    if (!o.isMesh) return;
    o.geometry.computeBoundingBox();
    const b = o.geometry.boundingBox;
    const v = new (root.position.constructor)();
    for (let i = 0; i < 8; i++) {
      v.set(i & 1 ? b.max.x : b.min.x, i & 2 ? b.max.y : b.min.y, i & 4 ? b.max.z : b.min.z);
      v.applyMatrix4(o.matrixWorld);
      minx = Math.min(minx, v.x); maxx = Math.max(maxx, v.x);
      miny = Math.min(miny, v.y); maxy = Math.max(maxy, v.y);
      minz = Math.min(minz, v.z); maxz = Math.max(maxz, v.z);
    }
  });
  const meshes = [];
  root.traverse(o => { if (o.isMesh) meshes.push(o.name); });
  return {
    found: true, rootName: root.name || root.type,
    rootWorldThree: [wp.x, wp.y, wp.z].map(v => +v.toFixed(3)),
    frontThree: [fwd.x, fwd.y, fwd.z].map(v => +v.toFixed(4)),
    rotationY: +root.rotation.y.toFixed(5),
    aabbThree: [minx, miny, minz, maxx, maxy, maxz].map(v => +v.toFixed(3)),
    meshes: meshes.sort(),
    visible: vis(root),
    modelSource: (window.__rsw.modelSources || {})['building.fire-station'] || null,
    overridesSet: window.__rsw.buildingOverridesSet || null,
  };
})()
"""

JS_PLACE = r"""
(([a, b]) => {
  const scene = window.__rsw.scene;
  scene.updateMatrixWorld(true);
  let paint = null;
  scene.traverse(o => { if (o.isMesh && o.name === 'FireStation_Paint') paint = o; });
  if (!paint) return { error: 'no FireStation_Paint' };
  let root = paint;
  while (root.parent && root.parent !== scene && root.parent.name !== 'building-overrides') root = root.parent;
  // workaround: phone build's DEM fallback throws at some street points; give
  // groundAuthority.height a finite fallback so teleport can seat the rider
  const ga = window.__rsw.groundAuthority;
  if (ga && !ga.__probeWrapped) {
    const orig = ga.height.bind(ga);
    ga.height = (x, y) => { try { const z = orig(x, y); return Number.isFinite(z) ? z : -11.2; } catch (e) { return -11.2; } };
    ga.__probeWrapped = true;
  }
  const wp = new (root.position.constructor)();
  root.getWorldPosition(wp);
  const wq = new (root.quaternion.constructor)();
  root.getWorldQuaternion(wq);
  const fwd = new (root.position.constructor)(0, 0, -1).applyQuaternion(wq); // building front, three coords
  const right = new (root.position.constructor)(fwd.z, 0, -fwd.x);            // along the street to the side
  // stand on Wheeler Street in front of the station: a metres out along the
  // facade normal and b metres along the street (nearest carriageway point to
  // anchor 2347.6,-2595 is 59.3 m away: 30 m out, 51.3 m across)
  const vx = wp.x + fwd.x * a + right.x * b;
  const vz = wp.z + fwd.z * a + right.z * b;
  const gx = vx, gy = -vz;
  // face the building: game forward f = (sin h, cos h); target dir in three = anchor - viewer
  const tx = wp.x - vx, tz = wp.z - vz;
  const dx = tx, dy = -tz; // game (x, y)
  const h = Math.atan2(dx, dy);
  window.__rsw.setPlayerPos(gx, gy, h);
  window.__rsw.setPlayerV(0);
  const t = { x: gx, y: gy, h: h };
  return { player: { x: +gx.toFixed(2), y: +gy.toFixed(2), h: +h.toFixed(4) }, teleport: t,
           buildingAnchor: [+wp.x.toFixed(2), +(-wp.z).toFixed(2)],
           frontGame: [+fwd.x.toFixed(3), +(-fwd.z).toFixed(3)],
           distToBuilding: +Math.hypot(tx, tz).toFixed(2) };
})
"""

JS_CAM = r"""
(() => {
  const c = window.__rsw.camera;
  const d = c.getWorldDirection(new (c.position.constructor)());
  const p = c.position;
  return {
    camThree: [p.x, p.y, p.z].map(v => +v.toFixed(2)),
    dirThree: [d.x, d.y, d.z].map(v => +v.toFixed(3)),
    fov: +c.fov.toFixed(1), aspect: +c.aspect.toFixed(3),
    timeOfDay: window.__rsw.timeOfDay,
    player: (window.__rsw.survivalState ? (() => { const s = window.__rsw.survivalState(); return { x: +s.x.toFixed(2), y: +s.y.toFixed(2), h: +s.h.toFixed(4), v: +s.v.toFixed(2) }; })() : null),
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
            # 1) forecourt: stand on the lot in front of the facade (18 m out)
            #    so the whole elevation reads on a 390 px phone screen
            page.evaluate(JS_PLACE, [18.0, 0.0])
            page.wait_for_timeout(1600)
            log("time of day:", set_tod(page, "Noon", log))
            page.wait_for_timeout(4200)
            page.evaluate(JS_PLACE, [18.0, 0.0])
            page.wait_for_timeout(1500)
            cam = page.evaluate(JS_CAM)
            log("camera day (forecourt):", json.dumps(cam))
            payload["camDay"] = cam
            page.screenshot(path=SHOT_DAY)
            log("saved", SHOT_DAY)
            log("time of day:", set_tod(page, "Night", log))
            page.wait_for_timeout(4200)
            page.evaluate(JS_PLACE, [18.0, 0.0])
            page.wait_for_timeout(1800)
            cam = page.evaluate(JS_CAM)
            log("camera night (forecourt):", json.dumps(cam))
            payload["camNight"] = cam
            page.screenshot(path=SHOT_NIGHT)
            log("saved", SHOT_NIGHT)
            # 2) from Wheeler Street (nearest carriageway point, 30 m out and
            #    51.3 m along the street from the anchor), same day/night pair
            page.evaluate(JS_PLACE, [30.0, 51.3])
            page.wait_for_timeout(4200)
            page.evaluate(JS_PLACE, [30.0, 51.3])
            page.wait_for_timeout(1600)
            cam = page.evaluate(JS_CAM)
            log("camera night (street):", json.dumps(cam))
            payload["camStreetNight"] = cam
            page.screenshot(path=SHOT_STREET_NIGHT)
            log("saved", SHOT_STREET_NIGHT)
            log("time of day:", set_tod(page, "Noon", log))
            page.wait_for_timeout(4200)
            page.evaluate(JS_PLACE, [30.0, 51.3])
            page.wait_for_timeout(1600)
            cam = page.evaluate(JS_CAM)
            log("camera day (street):", json.dumps(cam))
            payload["camStreetDay"] = cam
            page.screenshot(path=SHOT_STREET_DAY)
            log("saved", SHOT_STREET_DAY)
            browser.close()
        log("fetched GLB:", json.dumps(fetched))
        log("match local GLB:", fetched.get("sha256") == glb_sha and fetched.get("bytes") == len(glb_bytes))
        log("errors:", len(errors), errors[:5])
        payload["errors"] = errors[:10]
        payload["glb_sha_match"] = (fetched.get("sha256") == glb_sha)
    except Exception as e:
        log("PROBE_ERROR", repr(e))
        payload["probe_error"] = repr(e)
    finally:
        srv.terminate()
    payload["log"] = lines
    with open(LOG, "w", encoding="utf-8") as f:
        f.write("FIRE STATION PHONE PROBE 390x844 day + night from the street\n")
        f.write("local GLB: %s bytes sha256 %s\n" % (len(glb_bytes), glb_sha))
        f.write("\n".join(lines) + "\n")
        f.write("PAYLOAD " + json.dumps(payload) + "\n")
        f.write("PROBE_DONE\n")
    print("PROBE_DONE")


if __name__ == "__main__":
    main()
