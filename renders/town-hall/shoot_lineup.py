"""Palette lineup: town-hall centred next to storage-units-the-lockers and
library-the-archive (two rebuilt buildings), day and night, in the game's light presets.
Runs renders/town-hall/lineup.html in Playwright (software WebGL) and
writes renders/town-hall/lineup_day.png / lineup_night.png (1600x900) and the
E5 phone shots town_hall_lineup_{day,night}_390x844.png (390x844, all three
buildings in frame).
"""
import json
import os
import subprocess
import sys
import time

from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
PORT = 8816
URL = "http://127.0.0.1:%d/renders/town-hall/lineup.html" % PORT


def main():
    srv = subprocess.Popen([sys.executable, "-m", "http.server", str(PORT), "--bind", "127.0.0.1"],
                           cwd=REPO, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    errors = []
    try:
        time.sleep(1.2)
        with sync_playwright() as p:
            browser = p.chromium.launch(args=["--enable-unsafe-swiftshader"])
            page = browser.new_page(viewport={"width": 1600, "height": 900})
            page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.goto(URL, wait_until="load")
            page.wait_for_function("window.__ready === true", timeout=120000)
            info = page.evaluate("window.__info")
            for phase in ("day", "night"):
                page.evaluate("window.__shoot('%s')" % phase)
                page.wait_for_timeout(250)
                page.screenshot(path=os.path.join(HERE, "lineup_%s.png" % phase))
            page.set_viewport_size({"width": 390, "height": 844})
            page.wait_for_timeout(300)
            for phase in ("day", "night"):
                page.evaluate("window.__shoot('%s')" % phase)
                page.wait_for_timeout(250)
                box = page.evaluate("window.__shoot('%s')" % phase)
                page.wait_for_timeout(200)
                shot = os.path.join(HERE, "town_hall_lineup_%s_390x844.png" % phase)
                page.screenshot(path=shot)
                bx = box.get("boxes") or {}
                th = bx.get("town-hall")
                print("PORTRAIT %s view=%s dist=%.1f boxes=%s" % (phase, box.get("view"), box.get("dist"), json.dumps(bx)))
                if th:
                    print("TOWN_HALL_PX %s w=%.1f h=%.1f" % (phase, th[2] - th[0], th[3] - th[1]))
            browser.close()
        print("LINEUP_OK_TOWNHALL", json.dumps({k: {"size": v["size"], "meshes": v["meshes"]} for k, v in info.items()}))
        print("errors:", errors[:5])
    finally:
        srv.terminate()


if __name__ == "__main__":
    main()
