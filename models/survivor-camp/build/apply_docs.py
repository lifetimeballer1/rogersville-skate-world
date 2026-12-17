"""Apply survivor-camp docs updates: README section, manifest entry, COORDINATION line."""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
WS = os.path.abspath(os.path.join(HERE, "..", ".."))
REPO = os.path.join(WS, "skate-refs")
GLB = os.path.join(REPO, "models", "survivor-camp", "survivor-camp.glb")
SIZE = os.path.getsize(GLB)
SHA = "e5e065af17fb2b079888f644e6562e03b3509d28b728af486717db6e40e72085"


def rd(p):
    with open(p, "rb") as f:
        return f.read()


def wr(p, b):
    with open(p, "wb") as f:
        f.write(b)


# ---- README: append the build section ----
p = os.path.join(REPO, "models", "README.md")
r = rd(p)
SECTION = (
    "\r\n### Survivor camp build (`survivor-camp`)\r\n"
    "\r\n"
    "- **Spec and class:** `models/specs/survivor-camp.md` - **building** class, ink 0.030 m, bounds x -7..7, y 0..6.5, z -6..6 m (14 x 12 x 6.5 m). Built new from the spec part table (26 rows) as `models/survivor-camp/survivor-camp.glb` + `survivor-camp.blend` + `survivor-camp-paint.png`; builder scripts and the atlas painter are in `models/survivor-camp/build/` (`layout.py`, `paint_atlas.py`, `build_survivor_camp.py`, `precheck_layout.py`, `strip_glb_extras.py`).\r\n"
    "- **Numbers (this build):** 26 parts, all hull, 0 detail (`Camp_Tarp_Ground`, `Wall_Back`, `Wall_L`, `Wall_R`, `Wall_Front_L`, `Wall_Front_R`, `Gate_Post_L`, `Gate_Post_R`, `Gate_Crossbar`, `Gate_Leaf`, `Tower_Post_1..4`, `Tower_Platform`, `Tower_Cabin`, `Tower_Roof`, `Tent_A`, `Tent_B`, `Trader_Counter`, `Trader_Canopy`, `Trader_Post_L`, `Trader_Post_R`, `Campfire_Ring`, `Campfire_Logs`, `Stash_Crate`); paint 3,064 tris (cap 6,000), ink 3,064 tris, total 6,128 (cap 20,000); 2 draws (paint `SurvivorCamp_Paint`, ink `SurvivorCamp_ink`), 2 materials (`mat_survivor-camp`, `ink`), 1 atlas `TX_SurvivorCamp_paint` 1024 px (26 tiles, 3 value bands + hatching on every tile); GLB 585,304 B (571.6 KB) < 1,536 KB; ink 0.030 m, one merged shell over all 26 hull parts (src 1,584 verts / 3,064 tris; max displacement 0.0750 m, 136 clamped, 283 grounded, 1,624 inner dropped).\r\n"
    "- **Geometry notes:** built live in the open Blender window on Air12_Lite (MCP) in stages 0-7 with a `.blend` save after each stage; origin at ground centre, front -Z; root `survivor-camp` with 26 preserved source names as empties (`SurvivorCamp_<Part>`) and extras `source_mesh_count=26`, `source_tris=3064`, `source_bounds=[-7.0, 0.0, -6.0, 7.0, 6.5, 6.0]`, `hull_skips=[]`, `dropped_parts=[]`, `ink.hull_parts` 26 rows summing 3,064; `scn.audit_class=building`, `scn.audit_size_m=14.0,12.0,6.5`. Parts are flush: dirt/tarp pad y 0..0.1 on the ground (14 x 12); perimeter walls y 0..1.8 (Wall_Back z 5.625..5.975, Wall_L/R x +-6.975/+-6.625, Wall_Front_L/R z -5.975..-5.625 with the 2.8 m gate gap at centre); gate posts y 0..2.2 (x +-1.8..+-1.4), crossbar y 2.0..2.2 across the posts, gate leaf x -1.4..1.4, y 0.1..1.8 (bottom on the pad top), z -5.87..-5.73; watchtower legs x 3.9..4.1 / 5.5..5.7, z 3.1..3.3 / 4.7..4.9, y 0.1..4.1 (on the pad top, top meets platform bottom 4.10); platform y 4.10..4.35; cabin y 4.35..5.75; roof y 5.75..6.5 (ridge at y 6.5, eaves at 5.75 on the cabin top); Tent_A x -5.3..-2.7, y 0..1.8, z 0.4..3.6; Tent_B x -5.0..-2.6, y 0..1.6, z -3.8..-1.0; counter x -1.3..1.3, y 0..0.9, z 0.5..1.5; canopy y 1.975..2.125, z 0.3..1.7; stall posts x +-1.24..+-1.36, y 0.0005..1.9755, z 0.34..0.46 (top at the canopy bottom 1.975); campfire ring y 0..0.4 at (-0.8, -2), charred logs y 0.3..0.6 (on the ring, sunk 0.1 into it); stash crate x 1.9..2.9, y 0..0.8, z -4.8..-4.0 on the pad. Shapes: walls are rect ribs/prisms (Wall_Back rect flat k=18 = 140 tris; Wall_L/R rect fan k=20 = 160 tris; Wall_Front_L/R pent fan k=9 = 90 tris); gate posts rect fan k=6 = 48 tris; crossbar rect flat k=5 = 36 tris; gate leaf rect flat k=23 = 180 tris (vertical plank ridges); tower legs rect flat k=5 = 36 tris; platform rect flat k=18 = 140 tris (deck ridges); cabin rect flat k=33 = 260 tris (slat/rail bands); roof gable fan k=12 = 240 tris; Tent_A gable fan k=15 = 300 tris, Tent_B gable fan k=13 = 260 tris (A-frame hulls, not cloth cards); counter rect fan k=20 = 160 tris; canopy rect flat k=18 = 140 tris; stall posts rect fan k=3 = 24 tris; campfire ring \"10\" fan k=6 = 120 tris; charred logs pent fan k=9 = 90 tris; stash crate pent fan k=9 = 90 tris (peaked lid).\r\n"
    "- **Paint:** one 1024 atlas `survivor-camp-paint.png` (107,902 B), 26 tiles packed to max y 914; palette per spec - dirt/tarp pad `#8C7A64` + `#6A5A4A`, scrap walls `#7E8890` + `#A6512A` rust + `#6A5040` planks, gate posts `#6A5040` + `#E8A43A` hazard paint (diagonal stripes, paint only), crossbar and legs `#6A5040`, platform `#907060` + `#6A5040`, tower cabin `#6A5040` + `#B59E78` tarp, tin roof `#8B939C` + `#A6512A` rust (grey tin, no near-black roof), Tent_A `#6E7048` / `#4E5434` / `#8C8F63`, Tent_B `#B59E78` / `#7C6A4E` / `#D6C3A3`, counter `#907060` + `#6A5040`, canopy `#B59E78` + `#6E7048` patch, campfire ring `#7A756C` + `#56606A`, charred logs `#43332A` + `#2E2E2C` (paint only, no flame, no emission), stash crate `#6A5040` + `#56606A` brackets + `#6E7048` tarp. All paper-free surfaces are blank: no signs, no lettering, no readable text.\r\n"
    "- **Nodes:** root `survivor-camp`; `SurvivorCamp_Paint`; `SurvivorCamp_ink`; preserved empties including `SurvivorCamp_Gate_Leaf`, `SurvivorCamp_Gate_Post_L`, `SurvivorCamp_Gate_Post_R`, `SurvivorCamp_Gate_Crossbar`, `SurvivorCamp_Tower_Platform`, `SurvivorCamp_Tower_Cabin`, `SurvivorCamp_Tower_Roof`, `SurvivorCamp_Tent_A`, `SurvivorCamp_Tent_B`, `SurvivorCamp_Trader_Counter`, `SurvivorCamp_Trader_Canopy`, `SurvivorCamp_Campfire_Ring`, `SurvivorCamp_Stash_Crate` (all 26 source names kept). `data/game/building_overrides.json` and `MODEL_IDS` were not edited; the placement row already on this base is `survivor-camp`, anchor (2180.0, -2600.0), yaw 163.5, footprint [14, 12], collide true.\r\n"
    "- **Not verified in this lane:** no audits, no audit sub-agents, no GLB inspection or `verify_game_glb.py`, no `check_model_spec.py` / spec checker, no checks beyond a local precheck of the layout and the atlas builder, no test renders or screenshots, no browser tests, no in-game swap, no live deploy; manual mouse/keyboard input in Blender was not used (MCP only).\r\n"
)
assert r.count(b"### Survivor camp build (`survivor-camp`)") == 0
assert r.endswith(b"\r\n") and not r.endswith(b"\r\n\r\n")
r = r + SECTION.encode("utf-8")
wr(p, r)
print("README updated, bytes", len(r))

# ---- manifest: new survivor-camp entry between sunshine-car-wash and suv ----
p = os.path.join(REPO, "models", "manifest.json")
m = rd(p)
old = b'    },\r\n    {\r\n      "id": "suv",'
new = (b'    },\r\n    {\r\n      "id": "survivor-camp",\r\n'
       b'      "file": "survivor-camp/survivor-camp.glb",\r\n'
       b'      "bytes": ' + str(SIZE).encode() + b'\r\n'
       b'    },\r\n    {\r\n      "id": "suv",')
assert m.count(old) == 1, m.count(old)
m = m.replace(old, new)
d = json.loads(m.decode("utf-8"))
ids = [x["id"] for x in d["models"]]
i = ids.index("survivor-camp")
assert len(ids) == 75 and ids == sorted(ids), (len(ids), ids[i - 1:i + 2])
assert ids[i - 1] == "sunshine-car-wash" and ids[i + 1] == "suv"
assert any(x["id"] == "survivor-camp" and x["bytes"] == SIZE for x in d["models"])
assert m.count(b"\n") == m.count(b"\r\n")
wr(p, m)
print("manifest updated, bytes", len(m), "new size", SIZE, "entries", len(ids))

# ---- COORDINATION.md: append one CRLF line ----
p = os.path.join(REPO, "COORDINATION.md")
c = rd(p)
LINE = (
    "- Survivor-camp build (branch `model/survivor-camp`, PR ready for review): built new from `models/specs/survivor-camp.md` as `models/survivor-camp/survivor-camp.glb` (585,304 B, 571.6 KB, sha256 e5e065af17fb...): building class, ink 0.030 m, bounds x -7..7, y 0..6.5, z -6..6 m (14 x 12 x 6.5 m); 26 parts, all hull (26 hull / 0 detail), paint 3,064 + ink 3,064 = 6,128 tris, 2 draws, 2 materials, one 1024 atlas (26 tiles, 3 value bands + hatching); built live in the open Blender window on Air12_Lite (MCP) in stages 0-7 with a .blend save after each stage (`survivor-camp.blend`, 287,690 B; `survivor-camp-paint.png`, 107,902 B; scripts in `models/survivor-camp/build/`); `models/README.md` section appended, `models/manifest.json` entry added (74 -> 75); `building_overrides.json` and `MODEL_IDS` not touched; no audits, no spec checker, no GLB inspection, no test shots, no browser tests (verifier runs them); next: farmhouse.\r\n"
)
assert b"model/survivor-camp" not in c
assert c.endswith(b"\r\n") and c.count(b"\n") == c.count(b"\r\n")
c = c + LINE.encode("utf-8")
wr(p, c)
print("COORD appended, bytes", len(c))
