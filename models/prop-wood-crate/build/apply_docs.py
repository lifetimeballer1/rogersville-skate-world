"""Update README.md, manifest.json and COORDINATION.md for prop-wood-crate (idempotent)."""
import hashlib
import os

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", "skate-refs"))

glb = os.path.join(REPO, "models", "prop-wood-crate", "prop-wood-crate.glb")
data = open(glb, "rb").read()
SIZE = len(data)
SHA = hashlib.sha256(data).hexdigest()
SIZE_C = "{:,}".format(SIZE)

README_ROW = "| Wood crate | `prop-wood-crate` | 0.8 \u00d7 0.8 \u00d7 0.8 m |"

README_PARA = """`prop-wood-crate` was rebuilt in the ink-and-paint style
(`models/specs/prop-wood-crate.md`; the night raid sheet `night_raid_sheet.webp`
is not in the repo tree, so the build follows the spec part table): a
weathered 0.80 x 0.80 x 0.80 m slatted wooden shipping crate with four
chamfered corner battens, open slat sides, top and bottom rails and three lid
boards. New prop id, not in `web/model_pack.js` yet. Open scenery crate, not
the buildable `base-stash` (locked crate with hasp). 31 parts, all hull, 0
detail, on one painted mesh `PropWoodCrate_Paint`: 4 chamfered corner battens
(0.07 x 0.8 x 0.07 m, 8-sided 3-ring prisms, 48 tris each), 16 bevelled slats
(4 per side, 0.66 x 0.14 x 0.036 m, 36 tris each, real 0.04 m gaps between
them, no solid `Body_Core` box), 4 top rails (40 tris each), 4 bottom rails
(32 tris each) and 3 lid boards (0.24 x 0.036 x 0.66 m, 40 tris each). 1176
paint tris + 1176 ink tris = 2352, 2 draws, 2 materials
(`mat_prop-wood-crate`, `ink`), one 1024 px hand-painted atlas
(`models/prop-wood-crate/prop-wood-crate-paint.png`, 31 tiles: battens and
slats at 128 px, top and bottom rails at 96 px, lids at 160 px; 3 value bands
+ hatching on every tile, wood grain, knots, nails and edge wear; the faded
stencil rectangle on the front slats is a blank box, no readable text or
brand). Nodes: `PropWoodCrate_Root`, `PropWoodCrate_Paint`,
`PropWoodCrate_ink` (one merged shell over the 31 hull parts at 0.008 m, prop
class; no detail rows). Bounds x -0.40..0.40, y 0.00..0.80, z -0.40..0.40 m:
battens and rails reach the outer shell, slat faces at x/z ±0.40, lid tops at
y 0.768, top rails and batten tops at y 0.80. Collision box x -0.40..0.40,
y 0.00..0.80, z -0.40..0.40 m (0.80 m cube matching the mesh). The ink
material follows the style/verifier rule (roughness 1.0, specular 0,
backface cull, no `COLOR_0`) instead of the 0.95 / 0.10 / `Col` text in the
spec; `Col` 3-step vertex colour is on the painted mesh only. Builder scripts:
`models/prop-wood-crate/build/`. Editable source
`models/prop-wood-crate/prop-wood-crate.blend` (packed atlas); GLB {SIZE_C}
bytes, SHA-256 `{SHA}`.
""".format(SIZE_C=SIZE_C, SHA=SHA).rstrip("\n")

COORD_LINE = (
    "- Prop-wood-crate rebuild (branch `model/prop-wood-crate`, PR ready for review): "
    "`models/prop-wood-crate/prop-wood-crate.glb` {SIZE_C} B, SHA-256 `{SHA}`, new prop id, "
    "weathered 0.80 x 0.80 x 0.80 m slatted shipping crate (open scenery crate, not the "
    "buildable `base-stash`): 4 chamfered corner battens (oct 3 rings fan, 48 tris each), 16 "
    "bevelled slats (4 per side, rect 5 rings flat, 36 tris each, real 0.04 m gaps, no solid "
    "core box), 4 top rails (40 tris each), 4 bottom rails (32 tris each), 3 lid boards (40 "
    "tris each), 31 parts (31 hull, 0 detail), 1176 paint + 1176 ink = 2352 tris, 2 draws, "
    "2 materials (`mat_prop-wood-crate`, `ink`), 1024 px atlas (31 tiles: battens/slats 128 "
    "px, rails 96 px, lids 160 px, 3 value bands + hatching on every tile, grain/knots/"
    "nails/wear, faded blank stencil rectangle on front slats, no readable text), ink "
    "0.008 m (prop class), GLB under 1 MB, bounds x -0.40..0.40, y 0.00..0.80, z -0.40..0.40, "
    "collision box 0.80 m cube, nodes PropWoodCrate_Root + PropWoodCrate_Paint + "
    "PropWoodCrate_ink; built live in the open Blender window on Air12_Lite (MCP); no checks "
    "run in the build chat (verifier chat runs them); ink material follows the style rule "
    "(roughness 1.0, specular 0, no COLOR_0) not the spec 0.95/0.10/Col text; night raid "
    "sheet `night_raid_sheet.webp` not in the repo tree, built from the spec part table; "
    "README Items table gets a new `prop-wood-crate` row, the manifest a new "
    "`prop-wood-crate` entry; verifier needs a prop-wood-crate entry (static prop, 2 draws)."
).format(SIZE_C=SIZE_C, SHA=SHA)

# ---- README.md (CRLF) ----
rp = os.path.join(REPO, "models", "README.md")
d = open(rp, "rb").read()
changed = False
if b"| `prop-wood-crate` |" not in d:
    anchor_row = "| Bridge-out board | `prop-bridge-out-board` | ~1.8 m wide, ~1.56 m tall |\r\n".encode("utf-8")
    assert d.count(anchor_row) == 1, "README Items row anchor count %d" % d.count(anchor_row)
    d = d.replace(anchor_row, anchor_row + README_ROW.encode("utf-8") + b"\r\n")
    changed = True
if "`prop-wood-crate` was rebuilt".encode("utf-8") not in d:
    idx = d.index(b"\r\n## Buildings")
    head = d[:idx].rstrip(b"\r\n")
    para = README_PARA.replace("\n", "\r\n").encode("utf-8")
    d = head + b"\r\n\r\n" + para + b"\r\n" + d[idx + 2:]
    changed = True
if changed:
    open(rp, "wb").write(d)
    print("README updated, bytes", len(d))
else:
    print("README already up to date")

# ---- manifest.json (CRLF) ----
mp = os.path.join(REPO, "models", "manifest.json")
d = open(mp, "rb").read()
if b'"id": "prop-wood-crate"' in d:
    print("manifest already has prop-wood-crate")
else:
    anchor = b'    {\r\n      "id": "public-library",'
    assert d.count(anchor) == 1, "manifest anchor count %d" % d.count(anchor)
    new_entry = (b'    {\r\n      "id": "prop-wood-crate",\r\n'
                 b'      "file": "prop-wood-crate/prop-wood-crate.glb",\r\n'
                 b'      "bytes": %d\r\n    },\r\n' % SIZE)
    d = d.replace(anchor, new_entry + anchor)
    open(mp, "wb").write(d)
    print("manifest updated, bytes", len(d), "new size", SIZE)

# ---- COORDINATION.md (CRLF, one line) ----
cp = os.path.join(REPO, "COORDINATION.md")
d = open(cp, "rb").read()
if b"Prop-wood-crate rebuild (branch `model/prop-wood-crate`" in d:
    print("COORD already has prop-wood-crate line")
else:
    if not d.endswith(b"\r\n"):
        d = d.rstrip(b"\r\n") + b"\r\n"
    d += COORD_LINE.encode("utf-8") + b"\r\n"
    open(cp, "wb").write(d)
    print("COORD appended, bytes", len(d))
