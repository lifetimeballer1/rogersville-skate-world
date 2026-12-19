"""Update README.md, manifest.json and COORDINATION.md for workbench-crafting (idempotent)."""
import hashlib
import os

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", "skate-refs"))

glb = os.path.join(REPO, "models", "workbench-crafting", "workbench-crafting.glb")
data = open(glb, "rb").read()
SIZE = len(data)
SHA = hashlib.sha256(data).hexdigest()
SIZE_C = "{:,}".format(SIZE)

README_ROW = "| Crafting workbench | `workbench-crafting` | 1.8 \u00d7 0.85 \u00d7 2 m |"

README_PARA = """`workbench-crafting` was rebuilt in the ink-and-paint style
(`models/specs/workbench-crafting.md`; the ref sheet
`refs/roger-workbench-crafting-ref-sheet.webp` is not in the repo tree, so the
build follows the spec part table): a crafting workbench prop, 1.80 x 0.85 m
heavy timber bench at 0.92 m with four legs, front apron, lower shelf,
perforated pegboard with hammer, two wrenches, saw, pliers, screwdriver and
tape measure, cast-iron bench vise, mug, rolled plans, rope coil, sage work
lamp with warm lens, green metal toolbox and wooden parts bin on the shelf, and
a skateboard leaning on the +X side, 1.80 x 0.85 x 2.00 m. New prop id, not in
`web/model_pack.js` or `data/game/base_pieces.json`; distinct from the
buildable 2 x 1 m `base-workbench` piece. 30 parts, all hull, 0 detail, on one
painted mesh `WorkbenchCrafting_Paint`: bench top (1.80 x 0.08 x 0.85 m, y
0.88..0.96, #8B6B4A), 4 legs (0.12 x 0.88 x 0.12 m, y 0..0.88, #6A5040), front
apron (1.70 x 0.12 x 0.08 m, #6A5040), lower shelf (1.60 x 0.08 x 0.55 m, y
0.31..0.39, #6A5040), pegboard (1.70 x 0.65 x 0.04 m, y 0.995..1.645, #B98854)
with 2 peg posts (0.08 x 0.74 x 0.06 m, #6A5040), 8 hanging tools at z 0.335..0.365
on the pegboard front (hammer head 0.16 x 0.07 x 0.05 m #56606A and handle
0.05 x 0.34 x 0.04 m #907060, large wrench 0.06 x 0.34 x 0.03 m and small
wrench 0.07 x 0.28 x 0.03 m #8B939C, saw 0.14 x 0.42 x 0.03 m #8B939C,
pliers 0.08 x 0.22 x 0.03 m #56606A, screwdriver 0.04 x 0.26 x 0.03 m #C9AA56,
tape measure 0.10 x 0.08 x 0.05 m #C9AA56), vise body (0.28 x 0.20 x 0.22 m,
#6B4630) and jaw (0.20 x 0.10 x 0.18 m, #56606A), sage work lamp: base
(0.18 x 0.06 x 0.18 m, #6E7048), arm (0.06 x 0.76 x 0.06 m, y 1.02..1.78) and
shade (0.32 x 0.22 x 0.28 m, y 1.78..2.00, #6E7048), enamel mug (0.10 x 0.12 x
0.10 m, #D6C3A3), plans sheet (0.50 x 0.04 x 0.35 m, #D6C3A3), rope coil
(0.30 x 0.10 x 0.30 m, #B59E78), toolbox (0.65 x 0.32 x 0.40 m, #6E7048) and
handle (0.30 x 0.06 x 0.06 m, #56606A), wooden parts bin (0.55 x 0.28 x 0.40 m,
#8C7A64), and the leaning skateboard (0.14 x 1.05 x 0.75 m, #8C7A64 deck).
1512 paint tris + 1512 ink tris = 3024, 2 draws, 2 materials
(`mat_workbench-crafting`, `ink`), one 1024 px hand-painted atlas
(`models/workbench-crafting/workbench-crafting-paint.png`, 30 tiles:
Bench_Top, Pegboard and Skateboard 256 px; Lamp_Shade, Lower_Shelf, Parts_Bin
and Toolbox 192 px; Apron_Front and Vise_Body 160 px; Plans_Paper, Rope_Coil
and Saw 128 px; Hammer_Head, Lamp_Base, the four legs, Mug, Toolbox_Handle and
Vise_Jaw 96 px; Hammer_Handle, Lamp_Arm, Peg_Post_L/R, Pliers, Screwdriver,
Tape_Measure, Wrench_1 and Wrench_2 64 px; 3 value bands + hatching on every
tile). Pegboard holes and frame, saw teeth, rust bloom, lamp warm lens, blank
parts-bin label and blank plans lines are paint only, no readable text, no
emissive. Nodes: `Workbench_Crafting_Root`, `WorkbenchCrafting_Paint`,
`WorkbenchCrafting_ink` (one merged shell over the 30 hull parts at 0.008 m,
prop class; no detail rows). Bounds x -0.90..0.90, y 0.00..2.00, z
-0.425..0.425 m; collision box x -0.90..0.90, y 0.00..2.00, z -0.425..0.425 m
(1.80 x 0.85 x 2.00 m matching the mesh). Legs and skateboard sit on ground y
0; tools hang on the pegboard front with a 0.015 m overlap into the board
face; vise, mug, plans, rope and lamp base sit on the bench top y 0.96;
toolbox and parts bin sit on the shelf top y 0.39, as the spec part table
gives. Tri notes: 24 parts match the spec rows exactly; six parts use
the nearest counts on their profiles (Bench_Top 108 vs 110, Pegboard 92 vs 90,
Saw 48 vs 50, Lamp_Base 32 vs 30, Toolbox 92 vs 90, Parts_Bin 68 vs 70, sum
0) and the build hits the spec budget of 1512 paint tris exactly. The spec
AABBs leave 5-6 mm paint gaps (lower shelf to the back legs, hanging tools to
the pegboard front); the 0.008 m ink shells bridge them so every part reads
solid. The ink material follows the style/verifier rule (roughness 1.0,
specular 0, backface cull, no `COLOR_0`) instead of the 0.95 / 0.10 / `Col`
text in the spec; `Col` 3-step vertex colour is on the painted mesh only.
Builder scripts: `models/workbench-crafting/build/`. Editable source
`models/workbench-crafting/workbench-crafting.blend` (packed atlas); GLB
{SIZE_C} bytes, SHA-256 `{SHA}`.
""".format(SIZE_C=SIZE_C, SHA=SHA).rstrip("\n")

COORD_LINE = (
    "- Workbench-crafting rebuild (branch `model/workbench-crafting`, PR ready for review): "
    "`models/workbench-crafting/workbench-crafting.glb` {SIZE_C} B, SHA-256 `{SHA}`, new prop id, "
    "crafting workbench 1.80 x 0.85 x 2.00 m (timber bench 0.92 m with 4 legs, apron, lower shelf, "
    "pegboard with hammer/wrenches/saw/pliers/screwdriver/tape measure, bench vise, mug, plans, "
    "rope coil, sage work lamp with warm lens, green toolbox, wooden parts bin, leaning skateboard), "
    "30 parts (30 hull, 0 detail), 1512 paint + 1512 ink = 3024 tris, 2 draws, 2 materials "
    "(`mat_workbench-crafting`, `ink`), 1024 px atlas (30 tiles: Bench_Top/Pegboard/Skateboard 256, "
    "Lamp_Shade/Lower_Shelf/Parts_Bin/Toolbox 192, Apron_Front/Vise_Body 160, "
    "Plans_Paper/Rope_Coil/Saw 128, Hammer_Head/Lamp_Base/legs/Mug/Toolbox_Handle/Vise_Jaw 96, "
    "Hammer_Handle/Lamp_Arm/Peg_Post_L/R/Pliers/Screwdriver/Tape_Measure/Wrench_1/Wrench_2 64; "
    "3 value bands + hatching, pegboard holes/saw teeth/rust/lens/blank label paint only, no text, "
    "no emissive), ink 0.008 m (prop class), GLB under 1 MB, bounds x -0.90..0.90, y 0.00..2.00, "
    "z -0.425..0.425, collision box 1.80 x 0.85 x 2.00 m, nodes Workbench_Crafting_Root + "
    "WorkbenchCrafting_Paint + WorkbenchCrafting_ink; built live in the open Blender window on "
    "Air12_Lite (MCP); no checks run in the build chat (verifier chat runs them); ink material follows "
    "the style rule (roughness 1.0, specular 0, no COLOR_0) not the spec 0.95/0.10/Col text; ref sheet "
    "`refs/roger-workbench-crafting-ref-sheet.webp` not in the repo tree, built from the spec part "
    "table; six spec per-part rows use nearest counts on their profiles (Bench_Top 108 vs 110, "
    "Pegboard 92 vs 90, Saw 48 vs 50, Lamp_Base 32 vs 30, Toolbox 92 vs 90, Parts_Bin 68 vs 70, sum "
    "0) and total paint tris is exactly 1512; spec AABBs leave 5-6 mm paint gaps (lower shelf to "
    "back legs, hanging tools to pegboard front) bridged by the 0.008 m ink shells; README Items "
    "table gets a new `workbench-crafting` row, the manifest a new `workbench-crafting` entry; "
    "verifier needs a workbench-crafting entry (static prop, 2 draws)."
).format(SIZE_C=SIZE_C, SHA=SHA)

# ---- README.md (CRLF) ----
rp = os.path.join(REPO, "models", "README.md")
d = open(rp, "rb").read()
changed = False
if b"| `workbench-crafting` |" not in d:
    anchor_row = "| Bridge-out board | `prop-bridge-out-board` | ~1.8 m wide, ~1.56 m tall |\r\n".encode("utf-8")
    assert d.count(anchor_row) == 1, "README Items row anchor count %d" % d.count(anchor_row)
    d = d.replace(anchor_row, anchor_row + README_ROW.encode("utf-8") + b"\r\n")
    changed = True
if "`workbench-crafting` was rebuilt".encode("utf-8") not in d:
    idx = d.index(b"\r\n## Buildings")
    head = d[:idx].rstrip(b"\r\n")
    para = README_PARA.replace("\n", "\r\n").encode("utf-8")
    d = head + b"\r\n\r\n" + para + b"\r\n\r\n" + d[idx + 2:]
    changed = True
if changed:
    open(rp, "wb").write(d)
    print("README updated, bytes", len(d))
else:
    print("README already up to date")

# ---- manifest.json (CRLF) ----
mp = os.path.join(REPO, "models", "manifest.json")
d = open(mp, "rb").read()
if b'"id": "workbench-crafting"' in d:
    print("manifest already has workbench-crafting")
else:
    anchor = b'    {\r\n      "id": "trail-suv",\r\n      "file": "trail-suv/trail-suv.glb",\r\n      "bytes": 457976\r\n    }\r\n  ]'
    assert d.count(anchor) == 1, "manifest anchor count %d" % d.count(anchor)
    new_entry = (b',\r\n    {\r\n      "id": "workbench-crafting",\r\n'
                 b'      "file": "workbench-crafting/workbench-crafting.glb",\r\n'
                 b'      "bytes": %d\r\n    }\r\n  ]' % SIZE)
    d = d.replace(anchor, anchor[:-5] + b",\r\n" + new_entry[2:])
    open(mp, "wb").write(d)
    print("manifest updated, bytes", len(d), "new size", SIZE)

# ---- COORDINATION.md (CRLF, one line) ----
cp = os.path.join(REPO, "COORDINATION.md")
d = open(cp, "rb").read()
if b"Workbench-crafting rebuild (branch `model/workbench-crafting`" in d:
    print("COORD already has workbench-crafting line")
else:
    if not d.endswith(b"\r\n"):
        d = d.rstrip(b"\r\n") + b"\r\n"
    d += COORD_LINE.encode("utf-8") + b"\r\n"
    open(cp, "wb").write(d)
    print("COORD appended, bytes", len(d))
