"""Update README.md, manifest.json and COORDINATION.md for prop-planter-box (idempotent)."""
import hashlib
import os

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", "skate-refs"))

glb = os.path.join(REPO, "models", "prop-planter-box", "prop-planter-box.glb")
data = open(glb, "rb").read()
SIZE = len(data)
SHA = hashlib.sha256(data).hexdigest()
SIZE_C = "{:,}".format(SIZE)

README_ROW = "| Planter box | `prop-planter-box` | 0.9 \u00d7 0.6 \u00d7 0.62 m |"

README_PARA = """`prop-planter-box` was rebuilt in the ink-and-paint style
(`models/specs/prop-planter-box.md`; the night raid sheet `night_raid_sheet.webp`
is not in the repo tree, so the build follows the spec part table): a low
weathered timber and stone planter box with dry soil and a low overgrown
shrub, 0.90 x 0.60 x 0.62 m. New prop id, not in `web/model_pack.js` yet.
19 parts, all hull, 0 detail, on one painted mesh `PropPlanterBox_Paint`:
4 planter boards (front/back 0.90 x 0.40 x 0.08 m in #8C7A64, sides 0.08 x
0.40 x 0.52 m in #6B4630), 4 bevelled stone corner blocks (0.10 x 0.44 x
0.10 m, #56606A), 2 top rim boards (0.90 x 0.04 x 0.06 m, #6B4630), the soil
fill (0.74 x 0.04 x 0.44 m, top y 0.42), 4 eight-sided shrub cones and 1
shrub tip cone (0.36, 0.30, 0.24, 0.20 and 0.14 m wide; tips stop at y 0.62),
and 3 six-sided dry stems (0.024 x 0.20 x 0.024 m, y 0.42..0.62). 992 paint
tris + 992 ink tris = 1984, 2 draws, 2 materials (`mat_prop-planter-box`,
`ink`), one 1024 px hand-painted atlas
(`models/prop-planter-box/prop-planter-box-paint.png`, 19 tiles: soil 256 px;
boards and Shrub_1 192 px; Shrub_2 and Shrub_3 160 px; stone corners, lids,
Shrub_4 128 px; Shrub_Top 96 px; dry stems 64 px; 3 value bands + hatching on
every tile). Stone mottling, cracks, moss, mud, knots, nails, board joints,
leaves, dry twigs and soil clods are paint only, no readable text. Nodes:
`PropPlanterBox_Root`, `PropPlanterBox_Paint`, `PropPlanterBox_ink` (one
merged shell over the 19 hull parts at 0.008 m, prop class; no detail rows).
Bounds x -0.45..0.45, y 0.00..0.62, z -0.30..0.30 m; collision box
x -0.45..0.45, y 0.00..0.62, z -0.30..0.30 m (0.90 x 0.60 x 0.62 m matching
the mesh). Boards and stone corners stand on the ground y 0.00; stone corner
tops at y 0.44, rim boards at y 0.40..0.44; soil top at y 0.42; shrub tips and
dry stem tops stop at y 0.62. Shrub tri rows in the spec (80, 72, 56, 48, 32)
cannot all be made on 8-sided prisms, so the 8-sided cones use ring counts 5,
4, 4, 3, 2 and give 80, 64, 64, 48, 32 = 288 tris: the same shrub total and
the same 992 total as the spec budget. The ink material follows the
style/verifier rule (roughness 1.0, specular 0, backface cull, no `COLOR_0`)
instead of the 0.95 / 0.10 / `Col` text in the spec; `Col` 3-step vertex
colour is on the painted mesh only. Builder scripts:
`models/prop-planter-box/build/`. Editable source
`models/prop-planter-box/prop-planter-box.blend` (packed atlas); GLB {SIZE_C}
bytes, SHA-256 `{SHA}`.
""".format(SIZE_C=SIZE_C, SHA=SHA).rstrip("\n")

COORD_LINE = (
    "- Prop-planter-box rebuild (branch `model/prop-planter-box`, PR ready for review): "
    "`models/prop-planter-box/prop-planter-box.glb` {SIZE_C} B, SHA-256 `{SHA}`, new prop id, "
    "weathered timber/stone planter box with dry soil and overgrown shrub 0.90 x 0.60 x 0.62 m, "
    "19 parts (19 hull, 0 detail), 992 paint + 992 ink = 1984 tris, 2 draws, 2 materials "
    "(`mat_prop-planter-box`, `ink`), 1024 px atlas (19 tiles: soil 256, boards/Shrub_1 192, "
    "Shrub_2/3 160, corners/lids/Shrub_4 128, Shrub_Top 96, dry stems 64; 3 value bands + "
    "hatching, moss/cracks/leaves/clods/joints paint only, no text), ink 0.008 m (prop class), "
    "GLB under 1 MB, bounds x -0.45..0.45, y 0.00..0.62, z -0.30..0.30 (4 planter boards, "
    "4 stone corners y 0..0.44, 2 rim boards y 0.40..0.44, soil y 0.38..0.42 top y 0.42, "
    "4 shrub cones + tip cone tips stop at y 0.62, 3 dry stems y 0.42..0.62), collision box "
    "0.90 x 0.60 x 0.62 m, nodes PropPlanterBox_Root + PropPlanterBox_Paint + "
    "PropPlanterBox_ink; built live in the open Blender window on Air12_Lite (MCP); no checks "
    "run in the build chat (verifier chat runs them); ink material follows the style rule "
    "(roughness 1.0, specular 0, no COLOR_0) not the spec 0.95/0.10/Col text; night raid "
    "sheet `night_raid_sheet.webp` not in the repo tree, built from the spec part table; "
    "spec shrub tri rows 72/56 cannot be made on 8-sided prisms so the 8-sided cones use "
    "ring counts 5, 4, 4, 3, 2 giving 80, 64, 64, 48, 32 = 288 (same shrub total, same 992 "
    "total); README Items table gets a new `prop-planter-box` row, the manifest a new "
    "`prop-planter-box` entry; verifier needs a prop-planter-box entry (static prop, 2 draws)."
).format(SIZE_C=SIZE_C, SHA=SHA)

# ---- README.md (CRLF) ----
rp = os.path.join(REPO, "models", "README.md")
d = open(rp, "rb").read()
changed = False
if b"| `prop-planter-box` |" not in d:
    anchor_row = "| Bridge-out board | `prop-bridge-out-board` | ~1.8 m wide, ~1.56 m tall |\r\n".encode("utf-8")
    assert d.count(anchor_row) == 1, "README Items row anchor count %d" % d.count(anchor_row)
    d = d.replace(anchor_row, anchor_row + README_ROW.encode("utf-8") + b"\r\n")
    changed = True
if "`prop-planter-box` was rebuilt".encode("utf-8") not in d:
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
if b'"id": "prop-planter-box"' in d:
    print("manifest already has prop-planter-box")
else:
    anchor = b'    {\r\n      "id": "prop-quarantine-barricade",'
    assert d.count(anchor) == 1, "manifest anchor count %d" % d.count(anchor)
    new_entry = (b'    {\r\n      "id": "prop-planter-box",\r\n'
                 b'      "file": "prop-planter-box/prop-planter-box.glb",\r\n'
                 b'      "bytes": %d\r\n    },\r\n' % SIZE)
    d = d.replace(anchor, new_entry + anchor)
    open(mp, "wb").write(d)
    print("manifest updated, bytes", len(d), "new size", SIZE)

# ---- COORDINATION.md (CRLF, one line) ----
cp = os.path.join(REPO, "COORDINATION.md")
d = open(cp, "rb").read()
if b"Prop-planter-box rebuild (branch `model/prop-planter-box`" in d:
    print("COORD already has prop-planter-box line")
else:
    if not d.endswith(b"\r\n"):
        d = d.rstrip(b"\r\n") + b"\r\n"
    d += COORD_LINE.encode("utf-8") + b"\r\n"
    open(cp, "wb").write(d)
    print("COORD appended, bytes", len(d))
