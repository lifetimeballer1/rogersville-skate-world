"""Screenshot sedan in the committed phone viewer at 390x844 via Playwright.

Uses renders/sedan/in_game_viewer.html loading the built GLB
(models/sedan/sedan.glb) in the in-game Noon/Night light presets. Writes
renders/sedan/in_game_run.log with repo-relative paths only.
"""
import json
import os
import subprocess
import sys
import time

from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
PORT = 8799
VIEWER = "renders/sedan/in_game_viewer.html"
BASE = "http://127.0.0.1:%d/%s" % (PORT, VIEWER)
SHOTS = [
    ("sedan_final_ingame_day_front_left_390x844.png", "?mode=day&view=front_left"),
    ("sedan_final_ingame_night_front_left_390x844.png", "?mode=night&view=front_left"),
    ("sedan_final_ingame_day_front_right_390x844.png", "?mode=day&view=front_right"),
    ("sedan_final_ingame_night_front_right_390x844.png", "?mode=night&view=front_right"),
    ("sedan_final_ingame_day_rear_left_390x844.png", "?mode=day&view=rear_left"),
    ("sedan_final_ingame_day_rear_high_390x844.png", "?mode=day&view=rear_high"),
]
LOG = os.path.join(HERE, "in_game_run.log")


def rel(path):
    return os.path.relpath(path, REPO).replace(os.sep, "/")


srv = subprocess.Popen([sys.executable, "-m", "http.server", str(PORT), "--bind", "127.0.0.1"],
                       cwd=REPO, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
results = {}
errors = []
try:
    time.sleep(1.5)
    with sync_playwright() as p:
        browser = p.chromium.launch(args=["--enable-unsafe-swiftshader"])
        page = browser.new_page(viewport={"width": 390, "height": 844})
        page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
        page.on("pageerror", lambda e: errors.append(str(e)))
        for name, qs in SHOTS:
            page.goto(BASE + qs, wait_until="networkidle")
            page.wait_for_function("window.__ready === true || window.__error", timeout=30000)
            err = page.evaluate("window.__error || null")
            if err:
                raise RuntimeError("viewer error for %s: %s" % (name, err))
            page.wait_for_timeout(400)
            info = page.evaluate("window.__info")
            hooks = info.get("hooks") if isinstance(info, dict) else None
            if not hooks or not hooks.get("ok"):
                raise RuntimeError("game-hook check failed for %s: %s" % (name, hooks))
            out = os.path.join(HERE, name)
            page.screenshot(path=out)
            results[name] = {
                "info": info,
                "url": "/%s%s" % (VIEWER, qs),
                "out": rel(out),
            }
        browser.close()
    print(json.dumps({"shots": results, "errors": errors[:5], "viewport": "390x844"}, indent=1))
finally:
    srv.terminate()
    payload = {"shots": results, "errors": errors[:5], "viewport": "390x844",
               "glb": "models/sedan/sedan.glb"}
    with open(LOG, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, indent=1)
        fh.write("\n")
