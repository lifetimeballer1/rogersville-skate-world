"""Fetch Street View thumbnails (360 sweep) for a known panoid.

Evidence only: downloads stay in audit_renders/ (gitignored). Panoid for
US-72 at 16060 AL-2 resolved via Google Maps in the in-app browser.
"""
import urllib.request
from pathlib import Path

ROOT = Path(r"C:\Users\Bubs\.gemini\antigravity\scratch\rogersville-skate-world")
OUT = ROOT / "audit_renders"
PANIOD = "wZEPcZNNGQpiySGHbagjJw"  # 16060 AL-2, Rogersville (Sep 2026)
YAWS = [0, 45, 90, 110, 135, 180, 225, 270, 315]

for yaw in YAWS:
    url = (f"https://streetviewpixels-pa.clients6.google.com/v1/thumbnail"
           f"?panoid={PANIOD}&cb_client=maps_sv.tactile&w=1400&h=900"
           f"&pitch=0&yaw={yaw}&fov=90")
    dest = OUT / f"sv16060_yaw{yaw}.png"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        data = resp.read()
    dest.write_bytes(data)
    print("wrote", dest.name, len(data))
print("DONE")
