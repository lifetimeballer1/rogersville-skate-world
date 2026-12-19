"""Regenerate the sedan lineup check shots from renders/set-audit/harness.html.

Serves the repo on 127.0.0.1, captures the harness POST /__save bodies and
writes:
  renders/sedan/sedan_final_in_audit_lineup_day.png   (vehicles group, day)
  renders/sedan/sedan_final_in_audit_lineup_night.png (vehicles group, night)
  renders/sedan/sedan_final_in_set_lineup_day.png     (new-set group, day)
Writes renders/sedan/lineup_run.log. Repo-relative paths only.
"""
import json
import os
import threading
import time
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
PORT = 8797
OUT = {
    "vehicles-day.png": "renders/sedan/sedan_final_in_audit_lineup_day.png",
    "vehicles-night.png": "renders/sedan/sedan_final_in_audit_lineup_night.png",
    "newset-day.png": "renders/sedan/sedan_final_in_set_lineup_day.png",
}
PICKUP_OUT = {
    "vehicles-day.png": "renders/pickup/pickup_final_in_audit_lineup_day.png",
    "vehicles-night.png": "renders/pickup/pickup_final_in_audit_lineup_night.png",
}
saved = {}


class H(SimpleHTTPRequestHandler):
    def __init__(self, *a, **kw):
        super().__init__(*a, directory=REPO, **kw)

    def log_message(self, *a):
        pass

    def do_POST(self):
        n = int(self.headers.get("Content-Length", "0"))
        body = self.rfile.read(n)
        name = self.path.split("name=")[-1]
        name = name.split("&")[0]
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
        page = browser.new_page(viewport={"width": 390, "height": 705})
        page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
        page.on("pageerror", lambda e: errors.append(str(e)))
        # The harness has no "newset" group in sheets.json (it was composed by
        # the earlier temp script). Build an 11-cell value/scale lineup from the
        # existing groups: pickup, sedan, police-cruiser, 2 buildings, 2 towers,
        # 2 props, 2 raiders.
        sheets = json.load(open(os.path.join(REPO, "renders", "set-audit", "sheets.json"), encoding="utf-8"))
        by_id = {}
        for g in sheets["groups"].values():
            for i, gid in enumerate(g["ids"]):
                by_id[gid] = (g["file"][i], g["labels"][i][1] if "labels" in g else "")
        newset_ids = ["pickup", "sedan", "police-cruiser", "bank-the-vault", "farmhouse", "beacon-tower",
                      "town-hall", "prop-wood-crate", "prop-steel-drum", "raider-night", "raider-night-c"]
        # the new pickup and sedan replace the old Kenney-era models; label
        # them "new" in both the audit vehicles group and the new-set group.
        new_labels = {"pickup": "new", "sedan": "new"}
        veh = sheets["groups"].get("vehicles")
        if veh is not None:
            for gid, lab in new_labels.items():
                if gid in veh.get("ids", []):
                    idx = veh["ids"].index(gid)
                    if idx < len(veh.get("labels", [])):
                        veh["labels"][idx][1] = lab
        sheets["groups"]["newset"] = {
            "ids": newset_ids,
            "file": [by_id[i][0] for i in newset_ids],
            "labels": [[i, new_labels.get(i, by_id[i][1])] for i in newset_ids],
            "mode": "grid", "cols": 2, "cellW": 195, "cellH": 128,
        }
        page.route("**/sheets.json", lambda r: r.fulfill(
            status=200, content_type="application/json", body=json.dumps(sheets)))
        page.goto("http://127.0.0.1:%d/renders/set-audit/harness.html" % PORT, wait_until="load")
        page.wait_for_function("window.__ready === true", timeout=30000)
        r1 = page.evaluate("window.__render('vehicles', 'vehicles')")
        r2 = page.evaluate("window.__render('newset', 'newset')")
        browser.close()
finally:
    srv.shutdown()
sources = []
for name, dest in list(OUT.items()) + list(PICKUP_OUT.items()):
    if name in saved:
        with open(os.path.join(REPO, dest), "wb") as fh:
            fh.write(saved[name])
        sources.append({"sheet": name, "out": dest, "bytes": len(saved[name])})
payload = {"viewport": "390x705 / 390x436", "sources": sources, "errors": errors[:5]}
with open(os.path.join(HERE, "lineup_run.log"), "w", encoding="utf-8") as fh:
    json.dump(payload, fh, indent=1)
    fh.write("\n")
print(json.dumps(payload, indent=1))
