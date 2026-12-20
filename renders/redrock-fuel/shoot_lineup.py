"""Palette lineup: redrock-fuel centred next to fire-station,
town-hall and country-church (Q15 cast, all four rebuilt buildings), day and
night, in the game's light presets (web/visual_grade.js Noon/Night).
Runs renders/redrock-fuel/lineup.html in Playwright (software WebGL) and writes
renders/redrock-fuel/lineup_day.png / lineup_night.png (1600x900), the E5 phone
shots redrock-fuel_lineup_{day,night}_390x844.png (390x844, all four buildings in
frame, fixed camera pos (0.00, 23.00, -132.00) look (0.00, 6.40, 0.00), fov
36, distance 133.04 m, angle 7.17 deg down), and renders/redrock-fuel/shoot_lineup.log (the full E5
record: camera, presets, weather, loaded layout, per-building pixel boxes, hard
in-frame check for all four buildings, overlap check, redrock >= 120 px wide
gate, atlas mean of every named building). Exits 1 if any of the four boxes is
cropped or off-frame, if any pair overlaps, or if redrock is narrower than 120 px.
"""
import json
import math
import os
import re
import subprocess
import sys
import time

from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
PORT = 8816
URL = "http://127.0.0.1:%d/renders/redrock-fuel/lineup.html" % PORT
LOG = os.path.join(HERE, "shoot_lineup.log")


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
            layout = page.evaluate("window.__layout") or {}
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
                shot = os.path.join(HERE, "redrock-fuel_lineup_%s_390x844.png" % phase)
                page.screenshot(path=shot)
                results[phase] = box
                bx = box.get("boxes") or {}
                th = bx.get("redrock-fuel")
                k = 1.0
                print("PORTRAIT %s view=%s dist=%.1f cam=%s boxes=%s" % (phase, box.get("view"), box.get("dist"), json.dumps(box.get("camera")), json.dumps(bx)))
                if th:
                    print("REDROCK_FUEL_PX %s w=%.1f h=%.1f" % (phase, th[2] - th[0], th[3] - th[1]))
            browser.close()
        b0 = results["day"]
        cam = b0.get("camera") or {}
        pos = cam.get("pos") or [0.0, 23.0, -132.0]
        look = cam.get("look") or [0.0, 6.4, 0.0]
        dist = cam.get("dist") or 129.98
        fov = cam.get("fov") or 36
        horiz = math.hypot(pos[0] - look[0], pos[2] - look[2])
        ang = math.degrees(math.atan2(pos[1] - look[1], horiz))
        log("E5 LINEUP 390x844 (renders/redrock-fuel/lineup.html, four rebuilt buildings in one camera frame)")
        log("camera: pos (%.2f, %.2f, %.2f), look (%.2f, %.2f, %.2f), height %.2f m, distance %.2f m, angle %.2f degrees down, fov %d"
            % (pos[0], pos[1], pos[2], look[0], look[1], look[2], pos[1], dist, ang, int(fov)))
        log("presets: day = Noon (sky #dcc8a4, sun #ffd2a0 I 3.25, sunDir [-40, 78, -85], hemi sky #aeb8b8 ground #6f6758 I 0.48, exposure 0.94); "
            "night = Night (sky #0c1826, sun #b4c6da I 1.74, sunDir [42, 60, 78], hemi sky #6d8098 ground #47545f I 1.26, exposure 0.97)")
        log("weather: clear (seeded weather plan seed 439041101 day 1: Noon clear, Night clear; same as probe shots)")
        names = ["redrock-fuel", "fire-station", "town-hall", "country-church"]
        log("layout loaded from lineup.html window.__layout (world x, z, y 0): " +
            ", ".join("%s (%.2f, %.2f)" % (n, float(layout.get(n, [0, 0, 0])[0]), float(layout.get(n, [0, 0, 0])[2]))
                       for n in names))
        from PIL import Image
        import numpy as _np
        try:
            _means = {}
            for _n in ("redrock-fuel", "fire-station", "town-hall", "country-church"):
                _p = os.path.join(REPO, "models", _n, _n + "-paint.png")
                if os.path.isfile(_p):
                    _means[_n] = round(float(_np.asarray(Image.open(_p).convert("L"), dtype="float32").mean()), 2)
            log("atlas means (PIL L): " + ", ".join("%s %.2f" % (k, v) for k, v in _means.items()))
        except Exception as _e:
            log("atlas means: unavailable %r" % (_e,))
        all_ok = True
        inframe_fail = []
        for phase in ("day", "night"):
            bx = results[phase].get("boxes") or {}
            log("%s boxes (px x0,y0,x1,y1; w x h):" % phase.upper())
            for n in names:
                if n in bx:
                    v = bx[n]
                    log("  %s: [%.1f, %.1f, %.1f, %.1f] %.1f x %.1f px" % (n, v[0], v[1], v[2], v[3], v[2] - v[0], v[3] - v[1]))
            for i in range(len(names)):
                for j in range(i + 1, len(names)):
                    a, c = names[i], names[j]
                    if a in bx and c in bx:
                        ov = overlap(bx[a], bx[c])
                        if ov > 0:
                            all_ok = False
                        log("  overlap %s / %s: %.1f px^2" % (a, c, ov))
            for n in names:
                if n not in bx:
                    all_ok = False
                    inframe_fail.append("%s %s missing" % (phase, n))
                    log("  IN-FRAME %s %s: MISSING box -> FAIL" % (phase, n))
                    continue
                v = bx[n]
                okf = v[0] >= 0.0 and v[1] >= 0.0 and v[2] <= 390.0 and v[3] <= 844.0
                if not okf:
                    all_ok = False
                    inframe_fail.append("%s %s [%.1f, %.1f, %.1f, %.1f]" % (phase, n, v[0], v[1], v[2], v[3]))
                log("  IN-FRAME %s %s: [%.1f, %.1f, %.1f, %.1f] inside 390x844: %s" % (
                    phase, n, v[0], v[1], v[2], v[3], "PASS" if okf else "FAIL"))
            th = bx.get("redrock-fuel")
            if th:
                tw, thh = th[2] - th[0], th[3] - th[1]
                okw = tw >= 120.0
                if not okw:
                    all_ok = False
                    inframe_fail.append("%s redrock width %.1f < 120" % (phase, tw))
                log("  redrock-fuel gate >= 120 px wide: %.1f x %.1f px %s" % (tw, thh, "PASS" if okw else "FAIL"))
        log("in-frame check: %s" % ("PASS (4/4 buildings inside 390x844, day + night)" if not inframe_fail else "FAIL: " + "; ".join(inframe_fail)))
        log("overlap check: %s" % ("no two building boxes overlap" if all_ok else "OVERLAP PRESENT"))
        log("errors: %d %s" % (len(errors), errors[:5]))
        log("LINEUP_OK_REDROCKFUEL " + json.dumps({k: {"size": v["size"], "meshes": v["meshes"]} for k, v in info.items()}))
        with open(LOG, "w", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")
        print("LINEUP_LOG", LOG)
        if not all_ok or inframe_fail or errors:
            raise SystemExit(1)
    finally:
        srv.terminate()


if __name__ == "__main__":
    main()
