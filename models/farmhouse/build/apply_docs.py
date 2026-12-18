"""Apply farmhouse docs updates: README section + reserved list, manifest entry, COORDINATION line."""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
WS = os.path.abspath(os.path.join(HERE, "..", ".."))
REPO = os.path.join(WS, "skate-refs")
GLB = os.path.join(REPO, "models", "farmhouse", "farmhouse.glb")
SIZE = os.path.getsize(GLB)
SHA = "6b1d59f8587a7e5333e5cfbb8844b7cce99d6cfbe038032b395a313984c79f38"


def rd(p):
    with open(p, "rb") as f:
        return f.read()


def wr(p, b):
    with open(p, "wb") as f:
        f.write(b)


# ---- README: drop farmhouse from the reserved list, append the build section ----
p = os.path.join(REPO, "models", "README.md")
r = rd(p)
old_res = b"(`farmhouse`, `town-hall`,\r\n`sports-complex-fieldhouse`, `hometown-fuel`"
new_res = b"(`town-hall`,\r\n`sports-complex-fieldhouse`, `hometown-fuel`"
assert r.count(old_res) == 1, r.count(old_res)
r = r.replace(old_res, new_res)

SECTION = (
    "\r\n### Farmhouse build (`farmhouse`)\r\n"
    "\r\n"
    "- **Spec and class:** `models/specs/farmhouse.md` - **building** class, ink 0.030 m, bounds x -6.5..6.5, y 0..8.5, z -5.5..5.5 m (13 x 11 x 8.5 m). Built new from the spec part table (20 rows) as `models/farmhouse/farmhouse.glb` + `farmhouse.blend` + `farmhouse-paint.png`; builder scripts and the atlas painter are in `models/farmhouse/build/` (`layout.py`, `paint_atlas.py`, `build_farmhouse.py`, `precheck_layout.py`, `strip_glb_extras.py`).\r\n"
    "- **Numbers (this build):** 20 parts, all hull, 0 detail (`Foundation`, `House_Body`, `Roof`, `Chimney`, `Porch_Deck`, `Porch_Roof`, `Porch_Post_1..4`, `Porch_Rail`, `Porch_Steps`, `Door`, `Win_Lower_L`, `Win_Lower_R`, `Win_Upper_L`, `Win_Upper_R`, `Win_Side_L`, `Win_Side_R`, `Kudzu`); paint 3,832 tris (cap 6,000), ink 3,832 tris, total 7,664 (cap 20,000); 2 draws (paint `Farmhouse_Paint`, ink `Farmhouse_ink`), 2 materials (`mat_farmhouse`, `ink`), 1 atlas `TX_Farmhouse_paint` 1024 px (20 tiles, 3 value bands + hatching on every tile); GLB 681,376 B (665.4 KB) < 1,536 KB; ink 0.030 m, one merged shell over all 20 hull parts (src 1,956 verts / 3,832 tris; max displacement 0.0750 m, 110 clamped, 64 grounded, 1,964 inner dropped).\r\n"
    "- **Geometry notes:** built live in the open Blender window on Air12_Lite (MCP) in stages 0-7 with a `.blend` save after each stage; origin at ground centre, front -Z; root `farmhouse` with 20 preserved source names as empties (`Farmhouse_<Part>`, including `Farmhouse_Door`, `Farmhouse_Win_Lower_L/R`, `Farmhouse_Win_Upper_L/R`, `Farmhouse_Win_Side_L/R`) and extras `source_mesh_count=20`, `source_tris=3832`, `source_bounds=[-6.5, 0.0, -5.5, 6.5, 8.5, 5.5]`, `hull_skips=[]`, `dropped_parts=[]`, `ink.hull_parts` 20 rows summing 3,832; `scn.audit_class=building`, `scn.audit_size_m=13.0,11.0,8.5`. Parts are flush: Foundation y 0..0.6; House_Body y 0.6..6.0, z -3.4..5.0 (front face z -3.4); Roof y 6.0..8.5 (eaves on the body top 6.0, ridge at x 0, y 8.5), z -3.9..5.5; Chimney x 5.4..6.3, y 0..8.5, z 1.05..1.95 (from ground, overlaps the +X wall at x 6.0); Porch_Deck y 0..0.3, z -4.9..-3.4; Porch_Roof y 3.4..3.6, z -5.4..-3.2; porch posts y 0.3..3.4 (deck top to porch roof bottom) at x -6.2/-2.2/2.2/6.2, z -4.95; Porch_Rail y 1.01..1.19, z -4.95 (meets the posts); Porch_Steps x -0.4..2.0, y 0..0.15, z -5.5..-4.9; Door x 0.25..1.35, y 0.3..2.5 (sits on the deck top), z -3.48..-3.32; lower windows x +-2.5..+-3.9, y 1.4..3.0; upper windows x +-2.6..+-3.8, y 4.1..5.5; side windows x -6.08..-5.92 / 5.92..6.08, y 4.1..5.5, z 0.4..1.6; Kudzu x 4.4..6.4, y 0..3.0, z 3.8..5.4 (rear +X corner, on the ground against the wall). Shapes: Foundation rect fan k=25 = 200 tris (stone courses); House_Body rect flat k=98 = 780 tris (clapboard laps); Roof gable fan k=32 = 640 tris (gable prism, ridge along z); Chimney rect flat k=23 = 180 tris; Porch_Deck rect fan k=20 = 160 tris (deck ridges); Porch_Roof rect flat k=33 = 260 tris (tin ribs); posts rect flat k=5 = 36 tris each; Porch_Rail rect flat k=8 = 60 tris (break notches, sag painted); Porch_Steps rect flat k=4 = 28 tris; Door rect fan k=20 = 160 tris (rail and panel relief); lower windows rect fan k=20 = 160 tris each (board relief); upper windows rect fan k=20 = 160 tris each (sash relief); side windows rect flat k=18 = 140 tris each; Kudzu \"10\" fan k=15 = 300 tris (lumpy 10-sided mass, 15 rings, scales 0.72..1.0, exact AABB at three rings).\r\n"
    "- **Paint:** one 1024 atlas `farmhouse-paint.png` (79,570 B), 20 tiles packed to max y 686; palette per spec - stone base `#8C7A64` + `#6A5A4A`; white clapboard `#D6C3A3` + `#A8946F` peeling + `#E8E1CF`; tin roof `#8B939C` + `#A6512A` rust streaks + `#6E3320`; stone chimney `#7A756C` + `#56606A` + `#5A7830` moss; porch deck `#907060` + `#6A5040`; porch roof `#8B939C` + `#A6512A`; posts `#6A5040`; rail `#907060` + `#6A5040` with the broken gap painted; steps `#907060`; door `#6A5040` + `#43332A` panels + `#56606A` handle paint; boarded lower windows `#6A5040` boards + `#6E7048` shutters + `#D6C3A3` trim; upper and side windows `#3B4A5A` glass + `#6E7048` shutters + `#D6C3A3` trim; kudzu `#5A7830` + `#384820` + `#7C9648` (the kudzu is a hulled lump with painted leaves, not leaf geometry). The tin roofs are grey with rust (no near-black roof). Shutters, peeling paint, rust streaks, boarded panes and the broken rail are paint only; no lettering, no house numbers, no signs.\r\n"
    "- **Nodes:** root `farmhouse`; `Farmhouse_Paint`; `Farmhouse_ink`; preserved empties `Farmhouse_Foundation`, `Farmhouse_House_Body`, `Farmhouse_Roof`, `Farmhouse_Chimney`, `Farmhouse_Porch_Deck`, `Farmhouse_Porch_Roof`, `Farmhouse_Porch_Post_1..4`, `Farmhouse_Porch_Rail`, `Farmhouse_Porch_Steps`, `Farmhouse_Door`, `Farmhouse_Win_Lower_L/R`, `Farmhouse_Win_Upper_L/R`, `Farmhouse_Win_Side_L/R`, `Farmhouse_Kudzu`. `data/game/building_overrides.json` and `MODEL_IDS` were not edited; the placement row already on this base is `farmhouse`, anchor (876.9, -927.6), yaw 0.0, footprint [13, 11], collide true.\r\n"
    "- **Not verified in this lane:** no audits, no audit sub-agents, no GLB inspection or `verify_game_glb.py`, no `check_model_spec.py` / spec checker, no checks beyond a local precheck of the layout and the atlas builder, no test renders or screenshots, no browser tests, no in-game swap, no live deploy; manual mouse/keyboard input in Blender was not used (MCP only).\r\n"
)
assert r.count(b"### Farmhouse build (`farmhouse`)") == 0
assert r.endswith(b"\r\n") and not r.endswith(b"\r\n\r\n")
r = r + SECTION.encode("utf-8")
wr(p, r)
print("README updated, bytes", len(r))

# ---- manifest: new farmhouse entry between farm-pickup and fire-station ----
p = os.path.join(REPO, "models", "manifest.json")
m = rd(p)
old = b'    },\r\n    {\r\n      "id": "fire-station",'
new = (b'    },\r\n    {\r\n      "id": "farmhouse",\r\n'
       b'      "file": "farmhouse/farmhouse.glb",\r\n'
       b'      "bytes": ' + str(SIZE).encode() + b'\r\n'
       b'    },\r\n    {\r\n      "id": "fire-station",')
assert m.count(old) == 1, m.count(old)
m = m.replace(old, new)
d = json.loads(m.decode("utf-8"))
ids = [x["id"] for x in d["models"]]
i = ids.index("farmhouse")
assert len(ids) == 75 and ids == sorted(ids), (len(ids), ids[i - 1:i + 2])
assert ids[i - 1] == "farm-pickup" and ids[i + 1] == "fire-station"
assert any(x["id"] == "farmhouse" and x["bytes"] == SIZE for x in d["models"])
assert m.count(b"\n") == m.count(b"\r\n")
wr(p, m)
print("manifest updated, bytes", len(m), "new size", SIZE, "entries", len(ids))

# ---- COORDINATION.md: append one CRLF line ----
p = os.path.join(REPO, "COORDINATION.md")
c = rd(p)
LINE = (
    "- Farmhouse build (branch `model/farmhouse`, PR ready for review): built new from `models/specs/farmhouse.md` as `models/farmhouse/farmhouse.glb` (681,376 B, 665.4 KB, sha256 6b1d59f8587a...): building class, ink 0.030 m, bounds x -6.5..6.5, y 0..8.5, z -5.5..5.5 m (13 x 11 x 8.5 m); 20 parts, all hull (20 hull / 0 detail), paint 3,832 + ink 3,832 = 7,664 tris, 2 draws, 2 materials, one 1024 atlas (20 tiles, 3 value bands + hatching); built live in the open Blender window on Air12_Lite (MCP) in stages 0-7 with a .blend save after each stage (`farmhouse.blend`, 270,751 B; `farmhouse-paint.png`, 79,570 B; scripts in `models/farmhouse/build/`); `models/README.md` section appended and farmhouse removed from the reserved list, `models/manifest.json` entry added (74 -> 75); `building_overrides.json` and `MODEL_IDS` not touched; no audits, no spec checker, no GLB inspection, no test shots, no browser tests (verifier runs them); next: lake-the-shallows.\r\n"
)
assert b"model/farmhouse" not in c
assert c.endswith(b"\r\n") and c.count(b"\n") == c.count(b"\r\n")
c = c + LINE.encode("utf-8")
wr(p, c)
print("COORD appended, bytes", len(c))
