"""Real-game pickup probe on the committed web/game.js + index.html.

Runs the real game page in Playwright (Chromium, software WebGL), dismisses the
title overlay by clicking "Free skate", selects the pickup with key 4, drives
and brakes it, and records:
  - the player pickup rig GLB loaded (Pickup_Root + Pickup_Glass/TailLight/Paint)
  - 4 real wheel meshes wheel_FL/FR/RL/RR on mat_pickup at the GLB hubs,
    front 2 steered, spin/steer angles measured while driving
  - glass material mat_pickup_glass cloned transparent at 0.38
  - tail material mat_pickup_taillight emissiveIntensity 0.12 -> 3.5 -> 0.12
  - seated rider meshes visible through the clear glass
  - phone screenshot 390x844 in play mode (title overlay dismissed)

Writes renders/pickup/pickup_real_game_probe.log and
renders/pickup/pickup_real_game_390x844.png. Repo-relative paths only.
"""
import json
import os
import subprocess
import sys
import time

from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
PORT = 8798
URL = "http://127.0.0.1:%d/index.html" % PORT
LOG = os.path.join(HERE, "pickup_real_game_probe.log")
SHOT = os.path.join(HERE, "pickup_real_game_390x844.png")

COLLECT = r"""
() => {
  const rsw = window.__rsw;
  const scene = rsw.scene;
  const vis = (o) => { for (let n = o; n; n = n.parent) if (!n.visible) return false; return true; };
  const isDesc = (o, a) => { for (let n = o; n; n = n.parent) if (n === a) return true; return false; };
  const WN = ['wheel_FL', 'wheel_FR', 'wheel_RL', 'wheel_RR'];
  scene.updateMatrixWorld(true);
  const roots = [];
  scene.traverse(o => { if (o.name === 'Pickup_Root') roots.push(o); });
  const wheelMeshes = [];
  scene.traverse(o => { if (o.isMesh && WN.includes(o.name) && vis(o)) wheelMeshes.push(o); });
  // The player rig's GLB wheels are re-parented out of Pickup_Root into rig
  // spin pivots; parked pickups keep their wheels under their own root.
  let root = null;
  for (const r of roots) { if (!r.getObjectByName('wheel_FL')) { root = r; break; } }
  if (!root) for (const r of roots) if (vis(r)) { root = r; break; }
  const out = { vehType: rsw.vehType, rigCat: rsw.rigCat, onFoot: rsw.onFoot,
    titleOpen: document.getElementById('title').classList.contains('open'),
    pickupRootsInScene: roots.length, pickupRoot: !!root,
    pickupRootVisible: root ? vis(root) : false };
  if (!root) return out;
  const inv = root.matrixWorld.clone().invert();
  const applyM = (m, v) => {
    const e = m.elements;
    return [e[0] * v[0] + e[4] * v[1] + e[8] * v[2] + e[12],
            e[1] * v[0] + e[5] * v[1] + e[9] * v[2] + e[13],
            e[2] * v[0] + e[6] * v[1] + e[10] * v[2] + e[14]];
  };
  let rigRoot = root;
  while (rigRoot.parent && rigRoot.parent !== scene) rigRoot = rigRoot.parent;
  const wheels = {};
  for (const w of wheelMeshes) {
    if (isDesc(w, root) || !isDesc(w, rigRoot)) continue;
    const we = w.matrixWorld.elements;
    const p = applyM(inv, [we[12], we[13], we[14]]);
    const spin = w.parent ? w.parent.parent : null;
    wheels[w.name] = {
      isMesh: true,
      material: w.material && w.material.name ? w.material.name : '',
      origin: [+p[0].toFixed(3), +p[1].toFixed(3), +p[2].toFixed(3)],
      spinZ: spin ? +spin.rotation.z.toFixed(4) : null,
      steerY: spin ? +spin.rotation.y.toFixed(4) : null,
    };
  }
  const glass = [], tail = [], rider = [], parts = [];
  root.traverse(o => {
    if (o.isMesh) parts.push(o.name);
    if (!o.isMesh) return;
    const m = o.material;
    const mname = m && m.name ? m.name : '';
    if (mname.includes('glass')) glass.push({ mesh: o.name, material: mname, transparent: !!m.transparent, opacity: m.opacity, depthWrite: m.depthWrite });
    if (mname.includes('taillight')) tail.push({ mesh: o.name, material: mname, emissive: m.emissive ? [+m.emissive.r.toFixed(3), +m.emissive.g.toFixed(3), +m.emissive.b.toFixed(3)] : null, intensity: m.emissiveIntensity });
  });
  rigRoot.traverse(o => {
    if (o.isMesh && vis(o) && !isDesc(o, root) && !WN.includes(o.name)) rider.push(o.name || o.type);
  });
  out.pickupParts = parts;
  out.wheels = wheels;
  out.glass = glass;
  out.tail = tail;
  out.riderMeshes = rider.length;
  out.riderNames = rider.slice(0, 8);
  out.rigRootChildren = rigRoot.children.length;
  out.modelPackLoaded = !!(rsw.modelPack && typeof rsw.modelPack.load === 'function');
  return out;
}
"""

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
            "(() => { let ok = false; window.__rsw.scene.traverse(o => { if (o.name === 'Pickup_Root') ok = true; }); return ok; })()",
            timeout=90000)
        page.wait_for_timeout(800)
        page.click("#free-btn")
        page.wait_for_function("!document.getElementById('title').classList.contains('open')", timeout=15000)
        page.wait_for_timeout(700)
        before = page.evaluate(COLLECT)
        page.keyboard.press("4")
        page.wait_for_timeout(900)
        idle = page.evaluate(COLLECT)
        page.keyboard.down("w")
        page.wait_for_timeout(900)
        drive1 = page.evaluate(COLLECT)
        page.keyboard.down("a")
        page.wait_for_timeout(700)
        drive2 = page.evaluate(COLLECT)
        page.keyboard.up("a")
        page.keyboard.up("w")
        page.keyboard.down("s")
        page.wait_for_timeout(350)
        brake = page.evaluate(COLLECT)
        page.keyboard.up("s")
        page.wait_for_timeout(900)
        rest = page.evaluate(COLLECT)
        page.screenshot(path=SHOT)
        browser.close()
    payload = {
        "url": "/index.html",
        "viewport": "390x844",
        "clicked": "#free-btn (title overlay dismissed)",
        "key": "4 -> setVeh('pickup')",
        "before": before,
        "after_key4": idle,
        "drive_straight": drive1,
        "drive_steer_left": drive2,
        "braking": brake,
        "rest": rest,
        "screenshot": "renders/pickup/pickup_real_game_390x844.png",
        "errors": errors[:8],
    }
finally:
    srv.terminate()
    with open(LOG, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, indent=1)
        fh.write("\n")
print(json.dumps(payload, indent=1))
