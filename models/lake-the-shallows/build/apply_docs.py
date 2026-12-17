"""Apply lake-the-shallows docs updates: README section, manifest entry, COORDINATION line."""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
WS = os.path.abspath(os.path.join(HERE, "..", ".."))
REPO = os.path.join(WS, "skate-refs")
GLB = os.path.join(REPO, "models", "lake-the-shallows", "lake-the-shallows.glb")
SIZE = os.path.getsize(GLB)
SHA = "98fde3de5b296d6b42b61ca9a683e62b4660f155aa61660275055e63150d073d"


def rd(p):
    with open(p, "rb") as f:
        return f.read()


def wr(p, b):
    with open(p, "wb") as f:
        f.write(b)


# ---- README: append the build section (lake-the-shallows is not in the reserved list) ----
p = os.path.join(REPO, "models", "README.md")
r = rd(p)
SECTION = (
    "\r\n### Lake-the-Shallows build (`lake-the-shallows`)\r\n"
    "\r\n"
    "- **Spec and class:** `models/specs/lake-the-shallows.md` - **building** class, ink 0.030 m, bounds x -9..9, y 0..2.5, z -7..7 m (18 x 14 x 2.5 m). Built new from the spec part table (42 rows) as `models/lake-the-shallows/lake-the-shallows.glb` + `lake-the-shallows.blend` + `lake-the-shallows-paint.png`; builder scripts and the atlas painter are in `models/lake-the-shallows/build/` (`layout.py`, `paint_atlas.py`, `build_lake_the_shallows.py`, `precheck_layout.py`, `strip_glb_extras.py`).\r\n"
    "- **Numbers (this build):** 42 parts, all hull, 0 detail (`Ground_Bank`, `Water_Slab`, `Shore_Rock_1..3`, `Reeds_1..4`, `Dock_Deck`, `Dock_Post_1..4`, `Dock_Lantern`, `Rowboat_Hull`, `Rowboat_Seat_1/2`, `Rowboat_Oar`, `Tent_Green`, `Tent_Rust`, `Tarp_Canopy`, `Tarp_Post_1..4`, `Campfire_Ring`, `Campfire_Logs`, `Campfire_Tripod`, `Campfire_Pot`, `Log_Bench_1..4`, `Supply_Crate`, `Fence_Post_1..3`, `Fence_Rail_Top/Low`, `Lily_Pads_1/2`); paint 4,666 tris (spec table 4,651; cap 6,000), ink 4,666 tris, total 9,332 (cap 20,000); 2 draws (paint `Shallows_Paint`, ink `Shallows_ink`), 2 materials (`mat_lake-the-shallows`, `ink`), 1 atlas `TX_Shallows_paint` 1024 px (42 tiles, 3 value bands + hatching on every tile); GLB 877,912 B (857.3 KB) < 1,536 KB; ink 0.030 m, one merged shell over all 42 hull parts (src 2,417 verts / 4,666 tris; max displacement 0.0750 m, 4 clamped, 218 grounded, 2,502 inner dropped).\r\n"
    "- **Tri count note:** a closed solid always has an even triangle count (2V - 4 per shell) and an 8-sided prism gives 16k or 16k - 4 tris, so three table values cannot be met as written: `Shore_Rock_3` is 56 (spec 55, +1), `Dock_Post_1..4` are 60 each as 8-sided oct flat k=4 (spec 56, +4 each, +16), `Supply_Crate` is 108 as rect flat k=14 (spec 110, -2). Net +15 -> paint 4,666 (still under the 6,000 cap and the 9,332 total under 20,000).\r\n"
    "- **Geometry notes:** built live in the open Blender window on Air12_Lite (MCP) in stages 0-8 plus finalize stage 9, with a `.blend` save after each stage; origin at ground centre, front -Z (lake side), +Z bank; root `lake-the-shallows` with 42 preserved source names as empties (`Shallows_<Part>`, e.g. `Shallows_Dock_Lantern`, `Shallows_Rowboat_Hull`) and extras `source_mesh_count=42`, `source_tris=4666`, `source_bounds=[-9.0, 0.0, -7.0, 9.0, 2.5, 7.0]`, `hull_skips=[]`, `dropped_parts=[]`, `ink.hull_parts` 42 rows summing 4,666; `scn.audit_class=building`, `scn.audit_size_m=18.0,14.0,2.5`. Flush: Ground_Bank y 0..0.3, z -1..7; Water_Slab y 0..0.2, z -7..-1 (meets the bank at z -1.0); dock deck y 0.53..0.71, z -7..-1 (meets the bank at z -1.0), piles y 0..1.05 (tops 0.34 m above the deck); lantern y 1.05..1.29 sits on the corner pile top (-3.1, -6.5); shoreline rocks y 0.20..0.70 / 0.20..0.60 / 0.20..0.56 on the water top and bank edge; reeds y 0.30..1.80 / 0.30..1.60 / 0.30..1.60 / 0.30..1.50 on the bank; rowboat hull y 0.20..0.75 on the water top, seats and oar y 0.75..0.85 on the hull top; tents y 0.30..2.50 (green) and 0.30..2.20 (rust) on the bank; tarp canopy y 1.98..2.10 on 4 posts y 0.30..2.02 (tarp bottom overlaps the post tops by 0.04 m); fire ring y 0.30..0.64, logs y 0.64..0.90 on the ring top, tripod y 0.90..2.20 (base flush on the log-pile top, cone tapering to the hook), pot y 1.95..2.31 hangs at the top of the tripod; log benches y 0.30..0.72 on the bank; crate y 0.30..1.00 on the bank; fence posts y 0.30..1.40 with rails y 0.97..1.13 and 0.72..0.88 at z 6.6; lily pads y 0.20..0.29 on the water top. Shapes: Ground_Bank rect flat k=53 = 420 (terrain dips); Water_Slab rect fan k=40 = 320 (ripple ridges); Shore_Rock_1 ngon7 fan k=5 = 70, Shore_Rock_2 ngon8 flat k=4 = 60, Shore_Rock_3 ngon6 flat k=5 = 56; Reeds_1 ngon10 fan k=5 = 100, Reeds_2/3 ngon9 fan k=5 = 90 each, Reeds_4 ngon8 fan k=5 = 80; Dock_Deck rect flat k=33 = 260 (plank ridges); piles oct flat k=4 = 60 each; lantern ngon7 fan k=5 = 70; Rowboat_Hull boat-profile fan k=19 = 380 (bow taper, flat top); seats rect fan k=4 = 32 each; oar rect fan k=5 = 40; Tent_Green tent-profile fan k=21 = 420, Tent_Rust tent-profile fan k=18 = 360 (canvas sag rings); Tarp_Canopy rect fan k=25 = 200; tarp posts rect fan k=5 = 40 each; fire ring ngon16 fan k=5 = 160; logs ngon5 fan k=9 = 90; tripod ngon10 fan k=5 = 100 (scaled cone); pot ngon7 fan k=5 = 70; benches half8-profile fan k=4 = 64 each (flat base, round back); crate rect flat k=14 = 108; fence posts rect flat k=6 = 44 each; rails rect flat k=8 = 60 each; Lily_Pads_1 ngon9 fan k=5 = 90; Lily_Pads_2 ngon8 flat k=4 = 60.\r\n"
    "- **Paint:** one 1024 atlas `lake-the-shallows-paint.png` (159,902 B), 42 tiles packed to max y 1,014; palette per spec rows - bank earth `#6A5040` + grass `#6E7048` + light `#8C8F63`; water `#4F7C82` + ripples `#3B4A5A` + muddy shallows `#6A5040`; rocks `#8C7A64` + `#56606A`; reeds `#6E7048` + `#8C8F63` (+ `#43332A` cattail seed heads on Reeds_1); dock deck `#907060` + `#6A5040` + `#5A7830` moss; piles `#6A5040` + `#43332A` (waterline band + rope lashing); lantern `#E8A43A` lens + `#56606A` frame; rowboat hull `#6A5040` + `#43332A` + bare `#8C7A64`; seats `#907060`; oar `#907060` + `#6A5040`; Tent_Green `#6E7048` + `#4E5434` + `#8C8F63`; Tent_Rust `#A6512A` + `#6E3320` + `#C97A3F`; tarp `#B59E78` + `#7C6A4E` + olive patch `#6E7048`; tarp posts `#6A5040`; fire ring `#8C7A64` + `#56606A`; fire logs `#43332A` + `#6A5040` + `#E8A43A` ember paint; tripod `#56606A` + `#43332A`; pot `#43332A` + `#56606A`; benches `#6A5040` + `#907060`; crate `#8C7A64` + `#43332A` + `#6E7048` tarp corner (the crate mark is a blank faded rectangle, paint only - no letters, numbers or stencil); fence posts `#6A5040`; fence rails `#907060` + `#6A5040`; lily pads `#5A7830` + `#7C9648` (+ `#E8E1CF` blooms on Lily_Pads_1).\r\n"
    "- **Nodes:** root `lake-the-shallows`; `Shallows_Paint`; `Shallows_ink`; preserved empties `Shallows_Ground_Bank` ... `Shallows_Lily_Pads_2` (42, all `Shallows_<Part>`). `data/game/building_overrides.json` and `MODEL_IDS` were not edited: the spec notes this id is not wired yet and asks for a new placement row (footprint [18, 14], clear [0, 0], pad 0, old null, collide false); that row is left for the wiring lane. Related existing rows at The Shallows are `fishing-pier` (footprint [2.5, 18], collide false) and `lakeside-cabin` ([10, 8]).\r\n"
    "- **Not verified in this lane:** no audits, no audit sub-agents, no GLB inspection or `verify_game_glb.py`, no `check_model_spec.py` / spec checker, no checks beyond a local precheck of the layout and the atlas builder, no test renders or screenshots, no browser tests, no in-game swap, no live deploy; manual mouse/keyboard input in Blender was not used (MCP only).\r\n"
)
assert r.count(b"### Lake-the-Shallows build (`lake-the-shallows`)") == 0
assert r.endswith(b"\r\n") and not r.endswith(b"\r\n\r\n")
r = r + SECTION.encode("utf-8")
wr(p, r)
print("README updated, bytes", len(r))

# ---- manifest: new lake-the-shallows entry between item-wood and lakeside-cabin ----
p = os.path.join(REPO, "models", "manifest.json")
m = rd(p)
old = b'    },\r\n    {\r\n      "id": "lakeside-cabin",'
new = (b'    },\r\n    {\r\n      "id": "lake-the-shallows",\r\n'
       b'      "file": "lake-the-shallows/lake-the-shallows.glb",\r\n'
       b'      "bytes": ' + str(SIZE).encode() + b'\r\n'
       b'    },\r\n    {\r\n      "id": "lakeside-cabin",')
assert m.count(old) == 1, m.count(old)
m = m.replace(old, new)
d = json.loads(m.decode("utf-8"))
ids = [x["id"] for x in d["models"]]
i = ids.index("lake-the-shallows")
assert len(ids) == 75 and ids == sorted(ids), (len(ids), ids[i - 1:i + 2])
assert ids[i - 1] == "item-wood" and ids[i + 1] == "lakeside-cabin"
assert any(x["id"] == "lake-the-shallows" and x["bytes"] == SIZE for x in d["models"])
assert m.count(b"\n") == m.count(b"\r\n")
wr(p, m)
print("manifest updated, bytes", len(m), "new size", SIZE, "entries", len(ids))

# ---- COORDINATION.md: append one CRLF line ----
p = os.path.join(REPO, "COORDINATION.md")
c = rd(p)
LINE = (
    "- Lake-the-Shallows build (branch `model/lake-the-shallows`, PR ready for review): built new from `models/specs/lake-the-shallows.md` as `models/lake-the-shallows/lake-the-shallows.glb` (877,912 B, 857.3 KB, sha256 98fde3de5b29...): building class, ink 0.030 m, bounds x -9..9, y 0..2.5, z -7..7 m (18 x 14 x 2.5 m); 42 parts, all hull (42 hull / 0 detail), paint 4,666 + ink 4,666 = 9,332 tris (spec table 4,651: closed solids need even tri counts and an 8-sided pile cannot hit 56 tris), 2 draws, 2 materials, one 1024 atlas (42 tiles, 3 value bands + hatching); built live in the open Blender window on Air12_Lite (MCP) in stages 0-8 + finalize 9 with a .blend save after each stage (`lake-the-shallows.blend`, 393,400 B; `lake-the-shallows-paint.png`, 159,902 B; scripts in `models/lake-the-shallows/build/`); `models/README.md` section appended, `models/manifest.json` entry added (74 -> 75); `building_overrides.json` and `MODEL_IDS` not touched (the spec's new placement row is left for wiring); no audits, no spec checker, no GLB inspection, no test shots, no browser tests (verifier runs them); next: farm-the-orchard.\r\n"
)
assert b"model/lake-the-shallows" not in c
assert c.endswith(b"\r\n") and c.count(b"\n") == c.count(b"\r\n")
c = c + LINE.encode("utf-8")
wr(p, c)
print("COORD appended, bytes", len(c))
