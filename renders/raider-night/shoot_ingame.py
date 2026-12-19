"""Screenshot raider-night in the committed in-game viewer at 390x844 via Playwright.

Shoots the night three-quarter-left view and one front-right view so the bat
reads. Writes renders/raider-night/in_game_run.log with the run results.
"""
import json
import os
import subprocess
import sys
import time

from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
PORT = 8796
BASE = ("http://127.0.0.1:%d/renders/raider-night/in_game_viewer.html"
        "?char=raider-night&mode=night&clip=Idle&t=1.0") % PORT
SHOTS = [
    ("raider_fp5_ingame_390x844.png", "&view=three_quarter_left"),
    ("raider_fp5_ingame_front_right_390x844.png", "&view=three_quarter_right"),
]
LOG = os.path.join(HERE, "in_game_run.log")

srv = subprocess.Popen([sys.executable, "-m", "http.server", str(PORT), "--bind", "127.0.0.1"],
                       cwd=REPO, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
results = {}
try:
    time.sleep(1.5)
    errors = []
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
            page.wait_for_timeout(500)
            out = os.path.join(HERE, name)
            page.screenshot(path=out)
            results[name] = {
                "info": page.evaluate("window.__info"),
                "clips": page.evaluate("window.__clips"),
                "url": "/renders/raider-night/in_game_viewer.html?char=raider-night&mode=night&clip=Idle&t=1.0" + qs,
                "out": out,
            }
        browser.close()
    payload = {"shots": results, "errors": errors[:5], "viewport": "390x844"}
    print(json.dumps(payload, indent=1))
finally:
    srv.terminate()
    payload = {"shots": results, "errors": errors[:5] if 'errors' in dir() else ["aborted"], "viewport": "390x844"}
    with open(LOG, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, indent=1)
        fh.write("\n")
