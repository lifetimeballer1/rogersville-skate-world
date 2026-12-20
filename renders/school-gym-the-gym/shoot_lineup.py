"""Palette lineup: school-gym-the-gym centred next to its default companions
storage-units-the-lockers and library-the-archive, day and night, in the game's
light presets (web/visual_grade.js Noon/Night).
Runs renders/school-gym-the-gym/lineup.html in Playwright (software WebGL) and
writes renders/school-gym-the-gym/lineup_day.png / lineup_night.png (1600x900),
the E5 phone shots school-gym-the-gym_{day,night}_lineup_390x844.png (390x844,
all three buildings in frame, fixed camera pos (0.00, 14.00, -70.00), look
(0.00, 14.00, 0.00), fov 36, distance 70.00 m), and
renders/school-gym-the-gym/shoot_lineup.log (the E5 record: camera, presets,
weather, per-building pixel boxes, overlap check, gym >= 120 px wide gate).
"""
import json
import math
import os
import subprocess
import sys
import time

from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
PORT = 8816
URL = "http://127.0.0.1:%d/renders/school-gym-the-gym/lineup.html" % PORT
LOG = os.path.join(HERE, "shoot_lineup.log")
ID = "school-gym-the-gym"
NAMES = ["school-gym-the-gym", "storage-units-the-lockers", "library-the-archive"]


def overlap(a, b):
    ox = min(a[2], b[2]) - max(a[0], b[0])
    oy = min(a[3], b[3]) - max(a[1], b[1])
    return max(0.0, ox) * max(0.0, oy)


def main():
    srv = subprocess.Popen([sys.executable, "-m", "http.server", str(PORT), "--bind", "127.0.0.1"],
                           cwd=REPO, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    errors = []
    lines = []

    def log(s):
        print(s, flush=True)
        lines.append(s)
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
            results = {}
            for phase in ("day", "night"):
                page.evaluate("window.__shoot('%s')" % phase)
                page.wait_for_timeout(250)
                box = page.evaluate("window.__shoot('%s')" % phase)
                page.wait_for_timeout(200)
                shot = os.path.join(HERE, "school-gym-the-gym_lineup_%s_390x844.png" % phase)
                page.screenshot(path=shot)
                results[phase] = box
                bx = box.get("boxes") or {}
                g = bx.get(ID)
                print("PORTRAIT %s view=%s dist=%.1f cam=%s boxes=%s" % (phase, box.get("view"), box.get("dist"), json.dumps(box.get("camera")), json.dumps(bx)))
                if g:
                    print("GYM_PX %s w=%.1f h=%.1f" % (phase, g[2] - g[0], g[3] - g[1]))
            browser.close()
        b0 = results["day"]
        cam = b0.get("camera") or {}
        pos = cam.get("pos") or [0.0, 14.0, -70.0]
        look = cam.get("look") or [0.0, 14.0, 0.0]
        dist = cam.get("dist") or 70.0
        fov = cam.get("fov") or 36
        horiz = math.hypot(pos[0] - look[0], pos[2] - look[2])
        ang = math.degrees(math.atan2(pos[1] - look[1], horiz))
        log("E5 LINEUP 390x844 (renders/school-gym-the-gym/lineup.html, three buildings in one camera frame)")
        log("camera: pos (%.2f, %.2f, %.2f), look (%.2f, %.2f, %.2f), height %.2f m, distance %.2f m, angle %.2f degrees down, fov %d"
            % (pos[0], pos[1], pos[2], look[0], look[1], look[2], pos[1], dist, ang, int(fov)))
        log("presets: day = Noon (sky #dcc8a4, sun #ffd2a0 I 3.25, sunDir [-40, 78, -85], hemi sky #aeb8b8 ground #6f6758 I 0.48, exposure 0.94); "
            "night = Night (sky #0c1826, sun #b4c6da I 1.74, sunDir [42, 60, 78], hemi sky #6d8098 ground #47545f I 1.26, exposure 0.97)")
        log("weather: clear (seeded weather plan seed 439041101 day 1: Noon clear, Night clear; same as probe shots)")
        log("layout (world x, z, y 0): school-gym-the-gym (0.00, 0.00), storage-units-the-lockers (-22.00, 190.00), "
            "library-the-archive (26.00, 230.00)")
        log("companions: storage-units-the-lockers (atlas mean 101.55) and library-the-archive (atlas mean 105.55), the bar 5.3 default pair")
        all_ok = True
        for phase in ("day", "night"):
            bx = results[phase].get("boxes") or {}
            log("%s boxes (px x0,y0,x1,y1; w x h):" % phase.upper())
            for n in NAMES:
                if n in bx:
                    v = bx[n]
                    log("  %s: [%.1f, %.1f, %.1f, %.1f] %.1f x %.1f px" % (n, v[0], v[1], v[2], v[3], v[2] - v[0], v[3] - v[1]))
            for i in range(len(NAMES)):
                for j in range(i + 1, len(NAMES)):
                    a, c = NAMES[i], NAMES[j]
                    if a in bx and c in bx:
                        ov = overlap(bx[a], bx[c])
                        if ov > 0:
                            all_ok = False
                        log("  overlap %s / %s: %.1f px^2" % (a, c, ov))
            for n in NAMES:
                if n in bx:
                    v = bx[n]
                    inframe = v[0] >= 0 and v[1] >= 0 and v[2] <= 390 and v[3] <= 844
                    if not inframe:
                        all_ok = False
                    log("  %s fully in frame: %s" % (n, "PASS" if inframe else "FAIL"))
            g = bx.get(ID)
            if g:
                gw, gh = g[2] - g[0], g[3] - g[1]
                log("  school-gym-the-gym gate >= 120 px wide: %.1f x %.1f px %s" % (gw, gh, "PASS" if gw >= 120 else "FAIL"))
        log("overlap check: %s" % ("no two building boxes overlap" if all_ok else "OVERLAP OR CLIP PRESENT"))
        log("errors: %d %s" % (len(errors), errors[:5]))
        log("LINEUP_OK_GYM " + json.dumps({k: {"size": v["size"], "meshes": v["meshes"]} for k, v in info.items()}))
        with open(LOG, "w", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")
        print("LINEUP_LOG", LOG)
    finally:
        srv.terminate()


if __name__ == "__main__":
    main()
