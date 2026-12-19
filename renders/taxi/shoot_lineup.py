"""Day lineup shot: rebuilt trail-suv beside pickup, sedan and suv, 390x844.

Uses renders/set-audit/harness.html (the same harness the sedan/pickup lineup
shots use) and renders the three new vehicles in one lineup group with the
audit harness day preset. Writes renders/trail-suv/taxi_final_in_set_lineup_day_390x844.png
and renders/trail-suv/shoot_lineup.log. Repo-relative paths only.
"""
import json
import os
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
PORT = 8799
OUT = os.path.join(HERE, "taxi_final_in_set_lineup_day_390x844.png")
LOG = os.path.join(HERE, "shoot_lineup.log")
saved = {}


class H(SimpleHTTPRequestHandler):
    def __init__(self, *a, **kw):
        super().__init__(*a, directory=REPO, **kw)

    def log_message(self, *a):
        pass

    def do_POST(self):
        n = int(self.headers.get("Content-Length", "0"))
        body = self.rfile.read(n)
        name = self.path.split("name=")[-1].split("&")[0]
        saved[name] = body
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"ok")


srv = ThreadingHTTPServer(("127.0.0.1", PORT), H)
threading.Thread(target=srv.serve_forever, daemon=True).start()
errors = []
try:
    with sync_playwright() as p:
        browser = p.chromium.launch(args=["--enable-unsafe-swiftshader"])
        page = browser.new_page(viewport={"width": 390, "height": 844})
        page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
        page.on("pageerror", lambda e: errors.append(str(e)))
        sheets = json.load(open(os.path.join(REPO, "renders", "set-audit", "sheets.json"), encoding="utf-8"))
        ids = ["pickup", "sedan", "suv", "trail-suv", "taxi"]
        files = {"pickup": "models/pickup/pickup.glb", "sedan": "models/sedan/sedan.glb",
                 "suv": "models/suv/suv.glb", "trail-suv": "models/trail-suv/trail-suv.glb",
                 "taxi": "models/taxi/taxi.glb"}
        sheets["groups"]["suvlineup"] = {
            "ids": ids,
            "file": [files[i] for i in ids],
            "labels": [["pickup", "new"], ["sedan", "new"], ["suv"], ["trail-suv"], ["taxi", "new"]],
            "mode": "lineup", "w": 390, "h": 844, "spacing": 3.6, "fov": 34,
            "dir": [-0.42, 0.14, -1.0],
        }
        page.route("**/sheets.json", lambda r: r.fulfill(
            status=200, content_type="application/json", body=json.dumps(sheets)))
        page.goto("http://127.0.0.1:%d/renders/set-audit/harness.html" % PORT, wait_until="load")
        page.wait_for_function("window.__ready === true", timeout=30000)
        res = page.evaluate("window.__render('suvlineup', 'suvlineup')")
        browser.close()
finally:
    srv.shutdown()
if "suvlineup-day.png" in saved:
    with open(OUT, "wb") as fh:
        fh.write(saved["suvlineup-day.png"])
payload = {
    "harness": "renders/set-audit/harness.html",
    "phase": "day",
    "viewport": "390x844",
    "vehicles": ids,
    "out": os.path.relpath(OUT, REPO).replace(os.sep, "/"),
    "bytes": len(saved.get("suvlineup-day.png", b"")),
    "render": res if "res" in dir() else None,
    "errors": errors[:5],
}
with open(LOG, "w", encoding="utf-8") as fh:
    json.dump(payload, fh, indent=1)
    fh.write("\n")
print(json.dumps(payload, indent=1))
