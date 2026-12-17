"""Apply town-hall docs updates: README section, manifest entry, COORDINATION line."""
import json
import os
import time

HERE = os.path.dirname(os.path.abspath(__file__))
WS = os.path.abspath(os.path.join(HERE, "..", ".."))
REPO = os.path.join(WS, "skate-refs")
GLB = os.path.join(REPO, "models", "town-hall", "town-hall.glb")
SIZE = os.path.getsize(GLB)
KB = "%d KB" % round(SIZE / 1024.0)
SHA = "c6174eb82001c672c4643d00ab1bc5b2e81a5f808ea429d9ae7ea10f79937754"


def rd(p):
    with open(p, "rb") as f:
        return f.read()


def wr(p, b):
    with open(p, "wb") as f:
        f.write(b)


# ---- README: drop town-hall from the reserved list, append the build section ----
p = os.path.join(REPO, "models", "README.md")
r = rd(p)
old_res = b"(`farmhouse`, `town-hall`,\r\n`sports-complex-fieldhouse`, `hometown-fuel`"
new_res = b"(`farmhouse`,\r\n`sports-complex-fieldhouse`, `hometown-fuel`"
assert r.count(old_res) == 1, r.count(old_res)
r = r.replace(old_res, new_res)

SECTION = (
    "\r\n### Town hall build (`town-hall`)\r\n"
    "\r\n"
    "- **Spec and class:** `models/specs/town-hall.md` - **building** class, ink 0.030 m, bounds x -10..10, y 0..9, z -7..7 m (20 x 14 x 9 m). Built new from the spec part table (29 rows) as `models/town-hall/town-hall.glb` + `town-hall.blend` + `town-hall-paint.png`; builder scripts and the atlas painter are in `models/town-hall/build/` (`layout.py`, `paint_atlas.py`, `build_town_hall.py`, `precheck_layout.py`, `strip_glb_extras.py`).\r\n"
    "- **Numbers (this build):** 29 parts, all hull, 0 detail (`Foundation`, `Body`, `Belt_Course`, `Cornice`, `Roof_Flat`, `Flagpole_Stump`, `Notice_Board`, `Portico_Floor`, `Portico_Roof`, `Steps_Lower`, `Steps_Upper`, `Rear_Stoop`, `Col_L1/L2/R1/R2`, `Door_Leaf_L/R`, `Door_Threshold`, `Win_Front_L1/L2/R1/R2`, `Win_Side_L1/L2/R1/R2`, `Sandbags_L/R`); paint 3,356 tris (cap 6,000), ink 3,356 tris, total 6,712 (cap 20,000); 2 draws (paint `TownHall_Paint`, ink `TownHall_ink`), 2 materials (`mat_town-hall`, `ink`), 1 atlas `TX_TownHall_paint` 1024 px (29 tiles, 3 value bands + hatching on every tile); GLB 598,748 B (584.7 KB) < 1,536 KB; ink 0.030 m, one merged shell over all 29 hull parts (src 1,736 verts / 3,356 tris; max displacement 0.0750 m, 106 clamped, 29 grounded, 1,754 inner dropped).\r\n"
    "- **Geometry notes:** built live in the open Blender window on Air12_Lite (MCP) in stages 0-7 with a `.blend` save after each stage; origin at ground centre, front -Z; root `town-hall` with 29 preserved source names as empties (`TownHall_<Part>`) and extras `source_mesh_count=29`, `source_tris=3356`, `source_bounds=[-10.0, 0.0, -7.0, 10.0, 9.0, 7.0]`, `hull_skips=[]`, `dropped_parts=[]`, `ink.hull_parts` 29 rows summing 3,356; `scn.audit_class=building`, `scn.audit_size_m=20.0,14.0,9.0`. Parts are flush: Foundation y 0..0.6 on the ground, Body y 0.6..7.6, Belt_Course y 3.74..3.98, Cornice y 7.6..8.0, Roof_Flat y 8.0..8.2 (cornice top = roof slab bottom), Flagpole_Stump and Notice_Board y 8.2..9.0 (on the roof slab top; flagpole top = 9.0 m), columns y 0.6..3.4 (portico floor top to portico roof bottom), door leaves y 0.6..3.6, front steps stack Steps_Lower y 0..0.2, Steps_Upper y 0.2..0.4, Portico_Floor y 0.4..0.6; Rear_Stoop y 0..0.4 on the ground against the rear wall (z 5.75..7.0); Steps_Lower z -7.0..-5.8; Sandbags_L/R y 0..0.5 on the ground. Windows are 4-pane front (1.4 x 2.4, `Win_Front_L1/L2/R1/R2`, rect flat k=17 = 132 tris) and 3-pane side (0.16 x 2 x 1.2, `Win_Side_L1/L2/R1/R2`, rect fan k=15 = 120 tris) with real muntin relief. `Flagpole_Stump` is 40 tris: an 8-gon prism cannot hit 40 in this generator (16k or 16k-4), so it is a tapered 10-sided prism (2 rings, 0.84 top scale); `Sandbags_L/R` are 10-sided 6-ring bulged prisms (120 tris each); `Portico_Roof` is a low gable pediment prism (7 x 0.4 x 2, gable fan k=9 = 180 tris); `Door_Leaf_L/R` are rect flat k=18 with a centered bevel relief (140 tris); `Notice_Board` is rect flat k=8 (60 tris) with framed faces.\r\n"
    "- **Paint:** one 1024 atlas `town-hall-paint.png` (82,393 B), 29 tiles packed to max y 914; palette per spec - red brick `#984436` + `#6A2E25` courses with `#B8664F` wear, stone belt `#D6C3A3`, cornice `#B8664F` + `#6A2E25` dentil band, flat roof `#56606A` with seams, patches and puddles (no near-black roof), flagpole `#8B939C`, notice board `#6A5040` + `#D6C3A3` blank paper sheets, portico stone `#B4B2A6`, pediment/entablature `#D6C3A3` with `#984436` frieze, doors `#43332A` + `#907060` raised panels, glass `#3B4A5A` + `#D6C3A3` frames, sandbags `#B59E78` + `#7C6A4E`. The notice board paper, frieze and doors are blank: no lettering, no signs, no readable text.\r\n"
    "- **Nodes:** root `town-hall`; `TownHall_Paint`; `TownHall_ink`; preserved empties `TownHall_Door_Leaf_L`, `TownHall_Door_Leaf_R`, `TownHall_Door_Threshold`, `TownHall_Win_Front_L1/L2/R1/R2`, `TownHall_Win_Side_L1/L2/R1/R2` and the other 17 part names. `data/game/building_overrides.json` and `MODEL_IDS` were not edited; the placement row already on this base is `town-hall`, anchor (2318.0, -2554.0), yaw 90.0, footprint [20, 14], collide true.\r\n"
    "- **Not verified in this lane:** no audits, no audit sub-agents, no GLB inspection or `verify_game_glb.py`, no `check_model_spec.py` / spec checker, no test renders or screenshots, no browser tests, no in-game swap, no live deploy; manual mouse/keyboard input in Blender was not used (MCP only).\r\n"
)
assert r.count(b"### Town hall build (`town-hall`)") == 0
assert not r.endswith(b"\r\n\r\n")
r = r + SECTION.encode("utf-8")
wr(p, r)
print("README updated, bytes", len(r))

# ---- manifest: new town-hall entry between taxi and trail-suv ----
p = os.path.join(REPO, "models", "manifest.json")
m = rd(p)
old = b'    },\r\n    {\r\n      "id": "trail-suv",'
new = (b'    },\r\n    {\r\n      "id": "town-hall",\r\n'
       b'      "file": "town-hall/town-hall.glb",\r\n'
       b'      "bytes": ' + str(SIZE).encode() + b'\r\n'
       b'    },\r\n    {\r\n      "id": "trail-suv",')
assert m.count(old) == 1, m.count(old)
m = m.replace(old, new)
d = json.loads(m.decode("utf-8"))
ids = [x["id"] for x in d["models"]]
assert ids == sorted(ids) and len(ids) == 75, (len(ids), ids[ids.index("taxi") - 1:ids.index("taxi") + 3])
assert any(x["id"] == "town-hall" and x["bytes"] == SIZE for x in d["models"])
assert m.count(b"\n") - m.count(b"\r\n") == 0
wr(p, m)
print("manifest updated, bytes", len(m), "new size", SIZE, "entries", len(ids))

# ---- COORDINATION.md: append one CRLF line ----
p = os.path.join(REPO, "COORDINATION.md")
c = rd(p)
LINE = (
    "- Town-hall build (branch `model/town-hall`, PR ready for review): built new from `models/specs/town-hall.md` as `models/town-hall/town-hall.glb` (598,748 B, 584.7 KB, sha256 c6174eb82001...): building class, ink 0.030 m, bounds x -10..10, y 0..9, z -7..7 m (20 x 14 x 9 m); 29 parts, all hull (29 hull / 0 detail), paint 3,356 + ink 3,356 = 6,712 tris, 2 draws, 2 materials, one 1024 atlas (29 tiles, 3 value bands + hatching); built live in the open Blender window on Air12_Lite (MCP) in stages 0-7 with a .blend save after each stage (`town-hall.blend`, 269,501 B; `town-hall-paint.png`, 82,393 B; scripts in `models/town-hall/build/`); `models/README.md` section appended and town-hall removed from the reserved list, `models/manifest.json` entry added (74 -> 75); `building_overrides.json` and `MODEL_IDS` not touched; no audits, no spec checker, no GLB inspection, no test shots, no browser tests (verifier runs them); next: survivor-camp.\r\n"
)
assert b"model/town-hall" not in c
assert c.endswith(b"\r\n")
assert c.count(b"\n") - c.count(b"\r\n") == 0
c = c + LINE.encode("utf-8")
wr(p, c)
print("COORD appended, bytes", len(c), "wait", time.strftime("%H:%M"))
