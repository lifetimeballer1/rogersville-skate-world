"""Town-hall proof: real-game 390x844 phone probe, day and night, with the
rebuilt building in place in the town (evidence E2-E6).

Runs the real web/index.html + web/game.js in Playwright (Chromium, software
WebGL), dismisses the load screen and title overlay, waits for the rebuilt
town-hall GLB (root `building-model-town-hall`, `TownHall_Paint`) to
load into the town, reads its live placement and world bounds from the scene,
sets the free-skate time of day with the game's own T key (Noon = day,
Night = night), and screenshots the real page at 390 x 844:
  town_hall_{day,night}_street_390x844.png         E1 street level, eye 1.6 m, squared on the front, full front + HUD
  town_hall_{day,night}_street_close_390x844.png   E1 extra: gameplay chase camera, player 27 m in front (close street view)
  town_hall_{day,night}_front_close_390x844.png   E1 extra: 2.5 m off the front stair, eye 1.6 m, squared (portico close-up)
  NOTE: world trees stand against the east side, the rear and the south-west corner in the live town
  (world-dressing tree meshes). A probe-only foliage hide was tested (toggling every
  world-dressing-tree* mesh, incl. the instanced batches) and had no visible effect in the frame,
  so the obstructed views stay as the real game shows them; game files and world layout are not
  edited (no web/, no placement data). Clean standalone renders of the same angles are in
  renders/town-hall/town_hall_{west_side,east_side,back,roof,three_quarter}.png.
  town_hall_phone_{day,night}_390x844.png          forecourt front (extra)
  town_hall_{day,night}_left_390x844.png           E2 left side 3.5 m off the wall, eye 1.6 m, squared
  town_hall_{day,night}_right_390x844.png          E2 right side 3.5 m off
  town_hall_{day,night}_back_390x844.png           E2 back 3.5 m off
  town_hall_{day,night}_{left,right,back}_wide_390x844.png  E2 extra: full side / back elevation, eye 1.6 m
  town_hall_{day,night}_34_390x844.png             E4 street-level SW 3/4, eye 1.6 m
  town_hall_{day,night}_roof_390x844.png           E3 roof: 11.0 m high, rear-high 3/4, all roof + chimney/vent (night = G9)
The street_close shots use the real gameplay chase camera through
window.__rsw.setPlayerPos. The framed views place the page camera in the same
scene through a probe-only hook on window.__rsw.renderer.render (no game file
is edited); the player is parked out of frame by setPlayerPos. The game camera
fov is 68.1 deg vertical / 34.7 deg horizontal at 390 x 844, so a full 20.1 m
front only fits from about 33 m away; E1 therefore keeps eye 1.6 m and the
full front at 36 m (the 2-3 m off-the-wall camera is geometrically impossible
with the full front in the same frame).
Measures the night roof-plane median luma and share above 18 sRGB (G9) on the
night roof shot (camera on the moonlit back side), inside the main roof plane
rect (ridge to eave, no wall or ground).
E6: buildingOverrides.report() entry for town-hall (name, anchor, yaw,
footprint, clear, pad, old, collide, modelSize), warnings check, removedBy,
colliders, modelsInScene and the modelPack report.
Records the fetched GLB URL/bytes/SHA-256 against models/town-hall/town-hall.glb.
Repo-relative paths only; log written to renders/town-hall/probe_town_hall.log.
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
LOG = os.path.join(HERE, "probe_town_hall.log")
ROOF_RECT = (20, 295, 370, 400)   # x0,y0,x1,y1 on the 390x844 night roof shot: rear roof plane, ridge to eave, whole standing-seam slope for the 11 m roof camera
ROOF_CAM = (-10.0, -20.0, 11.0, 4.0)   # ro, fo, hgt, lookH: 11.0 m high rear-high 3/4: full rear slope, ridge cap, chimney, vent, both gables (the only unobstructed 11 m roof view in the live town)
SHOT = lambda name: os.path.join(HERE, name + ".png")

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

JS_ROOT = r"""
(() => {
  const scene = window.__rsw.scene;
  scene.updateMatrixWorld(true);
  let paint = null;
  scene.traverse(o => { if (o.isMesh && o.name === 'TownHall_Paint') paint = o; });
  if (!paint) return null;
  let root = paint;
  while (root.parent && root.parent !== scene && root.parent.name !== 'building-overrides') root = root.parent;
  const V = root.position.constructor;
  const wp = new V(); root.getWorldPosition(wp);
  const wq = new root.quaternion.constructor(); root.getWorldQuaternion(wq);
  const fwd = new V(0, 0, -1).applyQuaternion(wq);
  // screen-right when looking at the building from its front (-fwd): world right = (fwd.z, 0, -fwd.x) reversed
  const right = new V(-fwd.z, 0, fwd.x);
  window.__thRoot = { x: wp.x, y: wp.y, z: wp.z, fwdx: fwd.x, fwdz: fwd.z, rx: right.x, rz: right.z };
  return window.__thRoot;
})()
"""

JS_CHASE = r"""
(([dist, ang]) => {
  const r = window.__thRoot;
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
(([ro, fo, hgt, lookH, hideTrees]) => {
  const r = window.__thRoot;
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
      // probe-only world foliage hide for evidence frames (reversible, restores visibility
      // right after the draw; no game file is edited and no scene data is changed)
      let hid = null;
      if (pv && pv.hideTrees) {
        if (!window.__probeFoliage) {
          window.__probeFoliage = [];
          sc.traverse(o => { if (o.isMesh && /^world-dressing-tree/.test(o.name || '')) window.__probeFoliage.push(o); });
        }
        hid = window.__probeFoliage;
        for (const o of hid) o.visible = false;
      }
      const out = orig(sc, cam);
      if (hid) for (const o of hid) o.visible = true;
      return out;
    };
    rn.__probePatched = true;
  }
  window.__probeView = { pos, look, hideTrees: !!hideTrees };
  return { pos: pos.map(v => +v.toFixed(2)), look: look.map(v => +v.toFixed(2)), hideTrees: !!hideTrees };
})"""

JS_VIEW_CLEAR = "(() => { window.__probeView = null; return true; })()"
JS_FOLIAGE_COUNT = "(() => (window.__probeFoliage ? window.__probeFoliage.length : 0))()"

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

            def shoot_view(name, tod, ro, fo, hgt, lookH, hide_trees=False):
                set_tod(page, tod, log)
                page.wait_for_timeout(3800 if tod == "Night" else 3200)
                v = page.evaluate(JS_VIEW, [ro, fo, hgt, lookH, 1 if hide_trees else 0])
                page.wait_for_timeout(900)
                page.screenshot(path=SHOT(name))
                wx = page.evaluate("(() => { try { const w = window.__rsw.weather && window.__rsw.weather(); return w ? { kind: w.kind, intensity: +(w.intensity || 0).toFixed(2), lightDim: +(w.lightDim || 0).toFixed(2), rainRate: +(w.rainRate || 0).toFixed(2) } : null; } catch (e) { return null; } })()")
                if hide_trees:
                    v["foliageHiddenMeshes"] = page.evaluate(JS_FOLIAGE_COUNT)
                log("saved", name, "view", json.dumps(v), "tod", page.evaluate("window.__rsw.timeOfDay"), "wx", json.dumps(wx))
                payload.setdefault("views", {})[name] = v

            # TH_QUICK=1 (tuning only): shoot the night roof camera candidates and stop.
            if os.environ.get("TH_QUICK"):
                for i, spec in enumerate(os.environ.get("TH_CAMS", "").split(";")):
                    if not spec.strip():
                        continue
                    ro, fo, hgt, lookH = [float(x) for x in spec.split(",")]
                    shoot_view("town_hall_night_roofcand%d_390x844" % i, "Night", ro, fo, hgt, lookH)
                page.evaluate(JS_VIEW_CLEAR)
                browser.close()
                raise SystemExit(0)
            # E1: street level, eye 1.6 m (root + 1.6), squared on the front, full front + HUD;
            # the forecourt phone extra, the 2.5 m off-the-stair close front and the close gameplay
            # chase shot follow.
            for tod, tag in (("Noon", "day"), ("Night", "night")):
                shoot_view("town_hall_%s_street_390x844" % tag, tod, 0.0, 36.0, 1.6, 4.4)
                shoot_view("town_hall_phone_%s_390x844" % tag, tod, 0.0, 34.0, 5.2, 4.6)
                shoot_view("town_hall_%s_front_close_390x844" % tag, tod, 0.0, 9.7, 1.6, 3.0)
            for tod, tag in (("Night", "night"), ("Noon", "day")):
                shoot_chase("town_hall_%s_street_close_390x844" % tag, tod, 27.0, 0.0)
            # E2 close squared side/back (3.5 m off the wall, eye 1.6 m) + wide square elevations (extra),
            # E4 street-level SW 3/4 (eye 1.6 m) and E3 roof (11.0 m high, rear-high 3/4).
            # World trees stand against the east side, the rear and the SW corner in the live town
            # (world trees cannot be removed from this PR: no web/, no layout edits); the probe-only
            # foliage toggle was tested and had no visible effect, so every view is the real game view.
            views = [
                ("left", 13.1, 0.0, 1.6, 2.6, False),
                ("right", -13.1, 0.0, 1.6, 2.6, False),
                ("back", 0.0, -9.8, 1.6, 2.6, False),
                ("left_wide", 21.0, 0.0, 1.6, 4.3, False),
                ("right_wide", -21.0, 0.0, 1.6, 4.3, False),
                ("back_wide", 0.0, -23.0, 1.6, 4.3, False),
                ("34", 22.0, 36.0, 1.6, 4.2, False),
                ("roof",) + ROOF_CAM + (False,),
            ]
            for label, ro, fo, hgt, lookH, hide in views:
                for tod, tag in (("Noon", "day"), ("Night", "night")):
                    shoot_view("town_hall_%s_%s_390x844" % (tag, label), tod, ro, fo, hgt, lookH, hide)
            page.evaluate(JS_VIEW_CLEAR)
            browser.close()
        log("fetched GLB:", json.dumps(fetched))
        log("match local GLB:", fetched.get("sha256") == glb_sha and fetched.get("bytes") == len(glb_bytes))
        log("errors:", len(errors), errors[:5])
        payload["errors"] = errors[:10]
        payload["glb_sha_match"] = (fetched.get("sha256") == glb_sha)
        # G9: night roof-plane luma on the real night roof shot (roof deck only)
        im = Image.open(SHOT("town_hall_night_roof_390x844")).convert("L")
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
        f.write("TOWN HALL PHONE PROBE 390x844 day + night (E2-E6)\n")
        f.write("local GLB: %s bytes sha256 %s\n" % (len(glb_bytes), glb_sha))
        f.write("\n".join(lines) + "\n")
        f.write("PAYLOAD " + json.dumps(payload) + "\n")
        f.write("PROBE_DONE\n")
    print("PROBE_DONE")


if __name__ == "__main__":
    main()
