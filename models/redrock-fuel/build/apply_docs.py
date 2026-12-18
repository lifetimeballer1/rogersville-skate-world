"""Update README.md, manifest.json and COORDINATION.md for redrock-fuel (idempotent)."""
import hashlib
import os

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", "skate-refs"))

glb = os.path.join(REPO, "models", "redrock-fuel", "redrock-fuel.glb")
data = open(glb, "rb").read()
SIZE = len(data)
SHA = hashlib.sha256(data).hexdigest()
SIZE_C = "{:,}".format(SIZE)
KB = SIZE // 1024

README_SECTION = """### Redrock Fuel rebuild (`redrock-fuel`)

Redrock Fuel roadside gas station for `data/game/building_overrides.json`
`redrock-fuel` (footprint 24 x 16 m, anchor (2476.8, -2668.4), yaw 258.4,
collide true) was rebuilt from `models/specs/redrock-fuel.md` in the
ink-and-paint style (class **building**, ink 0.030 m, 2 draws, 2 materials,
one 1024 px atlas). The old GLB (424,604 B) is replaced: the spec sets a
28-part, 4,472-tri budget and a 24.0 x 16.0 x 5.6 m footprint on the ground
centre of the apron. Built live in the open Blender window on Air12_Lite
through Blender MCP, staged (stage 0 scene + materials, stages 1-6 small
part groups with a `.blend` save after each, stage 7 empties + ink shell +
paint join + export), no headless run and no factory reset; no checks were
run in the build chat.

| Paint tris | Ink tris | Total | Hull parts | Skipped | Dropped | Draws | Atlas | GLB | SHA-256 |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 4,472 | 4,472 | 8,944 | 28/28 | 0 | 0 | 2 | 1024 | {SIZE_C} B ({KB} KB) | `{SHA}` |

- **Nodes:** root `redrock-fuel` (ground centre origin), paint mesh
  `RedrockFuel_Paint`, ink mesh `RedrockFuel_ink`, and 28 preserved-name
  empties at their part bbox centres, including the contract door nodes
  `RedrockFuel_Kiosk_DoorLeaf`, `RedrockFuel_Kiosk_DoorThreshold`,
  `RedrockFuel_Kiosk_DoorHead`, window nodes `RedrockFuel_Kiosk_WinGlass`,
  `RedrockFuel_Kiosk_SideWin`, pump nodes `RedrockFuel_Pump_00/01/10/11` and
  column nodes `RedrockFuel_Column_00/01/10/11/20/21`. No building added to
  `MODEL_IDS`.
- **Parts (28, all hull, 0 detail, exact spec AABBs):** `Apron` 160
  (concrete slab 24 x 0.2 x 16 m with edge grooves), `Canopy` 220 (flat deck
  18 x 0.5 x 11 m), `Canopy_Fascia` 300 (brick-red blank fascia 18.4 x 0.7 x
  11.4 m, raised trim bands + recessed ribbed field), `Canopy_Cap` 80
  (18.2 x 0.1 x 11.2 m), 6 `Column_00..21` 90 each = 540 (0.32 x 4.55 x 0.32 m
  15-gon steel columns with top collar), `Island_0/1` 120 each = 240 (0.8 x
  0.24 x 3 m), 4 `Pump_00/01/10/11` 260 each = 1,040 (0.7 x 1.9 x 0.5 m old
  pumps with recessed blank dial band), `Kiosk_Body` 520 (5 x 2.8 x 4 m
  fire-damaged box with 32 siding grooves), `Kiosk_Roof` 260 (5.6 x 0.5 x 4.6 m
  gable roof with 3 standing seams), `Kiosk_DoorLeaf` 140 (0.9 x 2 x 0.14 m
  chamfered raised-panel leaf), `Kiosk_DoorThreshold` 24, `Kiosk_DoorHead` 30
  (pent profile), `Kiosk_WinGlass` 160 (1.6 x 1.2 x 0.14 m, 4 recessed panes +
  3 muntins), `Kiosk_SideWin` 150 (0.14 x 1.2 x 1.2 m pointed-arch profile with
  recessed glass field), `Pylon_Pole` 48 (0.3 x 4.6 x 0.3 m), `Pylon_Sign` 140
  (1.6 x 1.6 x 0.2 m framed recessed blank panel), `Sandbags_A` 160 (3 x 0.5 x
  0.6 m), `Sandbags_B` 160 (2.4 x 0.5 x 0.6 m), `FillCaps` 100 (2.8 x 0.12 x
  1 m low pad, 4 round caps painted on top). Total 4,472 = spec budget
  exactly; no part skipped or dropped.
- **Ink:** one merged `RedrockFuel_ink` shell over all 28 hull parts,
  Solidify 0.030 m offset 1.0 flip normals rim off even thickness; 2,292
  source verts, 4,472 ink tris, max displacement 0.0750 m (2.5x cap, 302 verts
  clamped), 5 grounded verts, 2,394 inner faces dropped.
- **Paint:** one 1024 px hand-painted atlas
  (`models/redrock-fuel/redrock-fuel-paint.png`, 98,081 B, 28 tiles: Apron,
  Canopy, Canopy_Fascia, Kiosk_Body 256 px; Canopy_Cap, Kiosk_Roof,
  Pump_00/01/10/11 192 px; Kiosk_DoorLeaf, Pylon_Sign, Kiosk_WinGlass,
  Sandbags_A, Sandbags_B 160 px; Island_0/1, Kiosk_SideWin, FillCaps,
  Pylon_Pole, Kiosk_DoorHead 96 px; Column_00..21, Kiosk_DoorThreshold 64 px;
  max y 978; 3 value bands + hatching on every tile). Paint only: apron
  cracks, oil stains, weeds and faded tyre arcs; canopy deck seams and rust
  streaks; fascia seams, primer chips, water streaks; kiosk scorch, red paint
  band, peeling plaster; roof seams, rust and charred edge (roof stays grey
  #8B939C, no near-black roof); pump body bands, rust, blank #D6C3A3 dial;
  door panels, hinges, ring pull, scorch; blank cream pylon panel (no digits
  or lettering); window frames, panes, muntins and cracks; island hazard
  stripes; sandbag rows, seams, stitches; 4 round caps on the FillCaps top
  face; column rust and base grime. No logo, brand text, price digits or pump
  labels anywhere. `mat_redrock-fuel` roughness 0.95, metallic 0, specular
  0.10; `Col` 3-step vertex colour on the paint mesh only. The ink material
  follows the shared style rule (roughness 1.0, specular 0, backface cull, no
  `COLOR_0`) instead of the spec's 0.95 / 0.10 / `Col` text.
- **Bounds and fit:** paint x -12.00..12.00, y 0.00..5.60, z -8.00..8.00 m
  (24.0 x 16.0 x 5.6 m, exact spec bounds); apron y 0, column feet on the
  apron y 0.2 and heads at the canopy underside y 4.75, cap top y 5.6, kiosk
  roof top 3.5, pylon sign top 4.8. Collision box matches.
  `data/game/building_overrides.json` was not edited.
- **Spec notes:** ref `concept_art/buildings/redrock-fuel.jpg`; the spec fixes
  Class building, ink 0.030 m and a 4,472-tri budget (all 28 parts hull). Two
  new profiles were added for this build: `15` (15-gon columns, exact AABB) and
  `arch` (pointed-arch side window). `FillCaps` is one low manifold pad inside
  the spec AABB with the 4 round tank caps painted on its top face (paint
  only). The old GLB baseline (424,604 B, 22.95 x 5.63 x 17.56 m paint bounds)
  is replaced by the 24.0 x 16.0 x 5.6 m spec footprint.
- **Files:** `models/redrock-fuel/redrock-fuel.glb`,
  `redrock-fuel.blend` (editable, 28 separate paint parts + ink + 28 empties +
  root), `redrock-fuel-paint.png`, builder scripts in
  `models/redrock-fuel/build/` (`layout.py`, `paint_atlas.py`,
  `build_redrock_fuel.py`, `apply_docs.py`, `strip_glb_extras.py`,
  `precheck_layout.py`).
- **Not verified:** no verifier, audit, spec check, GLB inspection, test
  render, screenshot, browser test or critic pass was run in this build chat
  (owner rule); the verifier chat runs `verify_game_glb.py redrock-fuel` /
  `audit_model.py --class building`; worst ink gap, in-game swap, live Pages
  deploy (branch not merged) and manual Blender input (MCP only) were not
  checked.
""".format(SIZE_C=SIZE_C, KB=KB, SHA=SHA).rstrip("\n")

COORD_LINE = (
    "- Redrock Fuel rebuild (branch `model/redrock-fuel`, PR ready for review): "
    "`models/redrock-fuel/redrock-fuel.glb` {SIZE_C} B, SHA-256 `{SHA}`, class building "
    "(spec `models/specs/redrock-fuel.md`: ink 0.030 m, paint 6,000 cap, total 20,000 cap, "
    "draws 3 cap, GLB < 1.5 MB), Redrock Fuel gas station 24.0 x 16.0 x 5.6 m on ground centre "
    "of the apron (x -12..12, y 0..5.6, z -8..8), 28 parts (28 hull, 0 detail), 4472 paint + "
    "4472 ink = 8944 tris, 2 draws, 2 materials (`mat_redrock-fuel`, `ink`), 1024 px atlas "
    "(28 tiles: Apron/Canopy/Canopy_Fascia/Kiosk_Body 256, Canopy_Cap/Kiosk_Roof/Pump_00/01/10/11 "
    "192, Kiosk_DoorLeaf/Pylon_Sign/Kiosk_WinGlass/Sandbags_A/B 160, Island_0/1/Kiosk_SideWin/"
    "FillCaps/Pylon_Pole/Kiosk_DoorHead 96, Column_00..21/Kiosk_DoorThreshold 64; 3 value bands + "
    "hatching, cracks/oil/weeds, deck seams, fascia seams+chips, kiosk scorch+red band, roof seams/"
    "rust/char edge (grey roof, no near-black), pump bands+rust+blank dial, door panels+hinges+"
    "scorch, blank pylon panel, window panes/muntins, island hazard stripes, sandbag rows, 4 round "
    "caps paint only, column rust; no logo/text/digits/labels, no near-black roofs, no emissive), "
    "one merged ink shell RedrockFuel_ink 0.030 m (Solidify offset 1.0 flip normals rim off even "
    "thickness; 2292 src verts, 4472 tris, maxdisp 0.0750 m, 302 clamped, 5 grounded, 2394 inner "
    "faces dropped), bounds x -12..12, y 0..5.6, z -8..8 = collision box (24 x 16 x 5.6 m), nodes "
    "root `redrock-fuel` + `RedrockFuel_Paint` + `RedrockFuel_ink` + 28 preserved-name empties at "
    "part bbox centres (door contract names RedrockFuel_Kiosk_DoorLeaf/DoorThreshold/DoorHead, "
    "window contract names RedrockFuel_Kiosk_WinGlass/Kiosk_SideWin, pump contract names "
    "RedrockFuel_Pump_00/01/10/11, column contract names RedrockFuel_Column_00/01/10/11/20/21 kept); "
    "built live in the open Blender window on Air12_Lite (MCP) in 8 stages (stage 0 scene + "
    "materials, stages 1-6 small part groups with blend save after each, stage 7 empties + ink + "
    "paint join + export), never headless, no factory reset, no heavy render; no checks run in the "
    "build chat (verifier chat runs them); ink material follows the style rule (roughness 1.0, "
    "specular 0, no COLOR_0) not the spec 0.95/0.10/Col text; FillCaps 2.8 x 0.12 x 1 m spec AABB "
    "carries the 4 round tank caps as paint on its top face; new profiles `15` (columns) and `arch` "
    "(side window); README rebuild note added (no batch row exists), manifest redrock-fuel bytes "
    "424604 -> {SIZE}, slot line unchanged; no building added to MODEL_IDS, building_overrides.json "
    "untouched; verifier needs a redrock-fuel entry (static building, 2 draws, 28/28 hull parts)."
).format(SIZE_C=SIZE_C, SHA=SHA, SIZE=SIZE)

# ---- README.md (CRLF) ----
rp = os.path.join(REPO, "models", "README.md")
d = open(rp, "rb").read()
mark = "### Redrock Fuel rebuild (`redrock-fuel`)".encode("utf-8")
if mark not in d:
    if not d.endswith(b"\r\n"):
        d = d.rstrip(b"\r\n") + b"\r\n"
    sec = README_SECTION.replace("\n", "\r\n").encode("utf-8")
    d += b"\r\n" + sec + b"\r\n"
    open(rp, "wb").write(d)
    print("README updated, bytes", len(d))
else:
    print("README already up to date")

# ---- manifest.json (CRLF) ----
mp = os.path.join(REPO, "models", "manifest.json")
d = open(mp, "rb").read()
old_entry = (b'      "id": "redrock-fuel",\r\n'
             b'      "file": "redrock-fuel/redrock-fuel.glb",\r\n'
             b'      "bytes": 424604')
new_entry = (b'      "id": "redrock-fuel",\r\n'
             b'      "file": "redrock-fuel/redrock-fuel.glb",\r\n'
             b'      "bytes": %d' % SIZE)
if new_entry in d:
    print("manifest already has new redrock-fuel bytes")
else:
    assert d.count(old_entry) == 1, "manifest anchor count %d" % d.count(old_entry)
    d = d.replace(old_entry, new_entry)
    open(mp, "wb").write(d)
    print("manifest updated, bytes", len(d), "new size", SIZE)

# ---- COORDINATION.md (CRLF, one line) ----
cp = os.path.join(REPO, "COORDINATION.md")
d = open(cp, "rb").read()
if b"Redrock Fuel rebuild (branch `model/redrock-fuel`" in d:
    print("COORD already has redrock-fuel line")
else:
    if not d.endswith(b"\r\n"):
        d = d.rstrip(b"\r\n") + b"\r\n"
    d += COORD_LINE.encode("utf-8") + b"\r\n"
    open(cp, "wb").write(d)
    print("COORD appended, bytes", len(d))
