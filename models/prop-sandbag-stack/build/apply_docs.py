"""Update README.md, manifest.json and COORDINATION.md for prop-sandbag-stack (idempotent)."""
import hashlib
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", "skate-refs"))

glb = os.path.join(REPO, "models", "prop-sandbag-stack", "prop-sandbag-stack.glb")
data = open(glb, "rb").read()
SIZE = len(data)
SHA = hashlib.sha256(data).hexdigest()
SIZE_C = "{:,}".format(SIZE)

README_ROW = "| Sandbag stack | `prop-sandbag-stack` | 1.2 \u00d7 0.6 m footprint, 0.48 m high |"

README_PARA = """`prop-sandbag-stack` was rebuilt in the ink-and-paint style
(`models/specs/prop-sandbag-stack.md`; the night raid sheet `night_raid_sheet.webp`
is not in the repo tree, so the build follows the spec part table): a low
cream-tan sandbag wall, 3 courses x 2 bags wide x 2 bags deep on the ground,
1.20 x 0.61 x 0.48 m. New prop id, not in `web/model_pack.js` yet. A low cover
prop; it is not the buildable tiered wall (`base-barricade` is a different
file). 14 parts, all hull, 0 detail, on one painted mesh
`PropSandbagStack_Paint`: 12 chamfered bags, each a 9-ring pillow prism
(0.58 x 0.16 x 0.28 m, 72 tris) in 4 soft-chamfer shapes cycling A-D, and 2
tie knots (0.04 x 0.05 x 0.05 m, 6-sided prism, 36 tris each) at the top
corners (-0.58, 0.40, 0.28) and (0.58, 0.40, -0.28). 936 paint tris + 936 ink
tris = 1872, 2 draws, 2 materials (`mat_prop-sandbag-stack`, `ink`), one
1024 px hand-painted atlas (`models/prop-sandbag-stack/prop-sandbag-stack-paint.png`,
14 tiles: 12 bag tiles at 224 px + 2 tie tiles at 128 px, 3 value bands +
hatching on every tile; seams, folds, patches and dirt are paint only, no
readable text). Nodes: `PropSandbagStack_Root`, `PropSandbagStack_Paint`,
`PropSandbagStack_ink` (one merged shell over the 14 hull parts at 0.008 m,
prop class; no detail rows). Bounds x -0.60..0.60, y 0.00..0.48, z
-0.305..0.305 m: bags stay inside x ±0.59 and z ±0.285, tie knots reach
x ±0.60 / z ±0.30, top course tops at y 0.48. Collision box x -0.60..0.60,
y 0.00..0.48, z -0.305..0.305 m (1.20 x 0.60 x 0.48 m, matching the mesh). The
ink material follows the style/verifier rule (roughness 1.0, specular 0,
backface cull, no `COLOR_0`) instead of the 0.95 / 0.10 / `Col` text in the
spec; `Col` 3-step vertex colour is on the painted mesh only. Builder scripts:
`models/prop-sandbag-stack/build/`. Editable source
`models/prop-sandbag-stack/prop-sandbag-stack.blend` (packed atlas); GLB
{SIZE_C} bytes, SHA-256 `{SHA}`.
""".format(SIZE_C=SIZE_C, SHA=SHA).rstrip("\n")

COORD_LINE = (
    "- Prop-sandbag-stack rebuild (branch `model/prop-sandbag-stack`, PR ready for review): "
    "`models/prop-sandbag-stack/prop-sandbag-stack.glb` {SIZE_C} B, SHA-256 `{SHA}`, new prop "
    "id, low cover sandbag wall (not buildable; `base-barricade` is a different file), "
    "3 courses x 2 bags wide x 2 bags deep = 12 chamfered 9-ring pillow bags (0.58 x 0.16 x "
    "0.28 m, 72 tris each, 4 soft-chamfer shapes A-D, each keeps a full-size ring for the "
    "exact AABB) + 2 hex 3-ring tie knots (0.04 x 0.05 x 0.05 m, 36 tris each) at (-0.58, "
    "0.40, 0.28) and (0.58, 0.40, -0.28), 14 parts (14 hull, 0 detail), 936 paint + 936 ink "
    "= 1872 tris, 2 draws, 2 materials (`mat_prop-sandbag-stack`, `ink`), 1024 px atlas "
    "(14 tiles: 12 bag tiles at 224 px + 2 tie tiles at 128 px, 3 value bands + hatching, "
    "seams/folds/patches/dirt are paint only, no text), ink 0.008 m (prop class), GLB under "
    "1 MB, bounds x -0.60..0.60, y 0.00..0.48, z -0.305..0.305 (bags inside x ±0.59 / z "
    "±0.285, tie knots reach x ±0.60 / z ±0.30), collision box 1.20 x 0.60 x 0.48 m, nodes "
    "PropSandbagStack_Root + PropSandbagStack_Paint + PropSandbagStack_ink; built live in "
    "the open Blender window on Air12_Lite (MCP); no checks run in the build chat (verifier "
    "chat runs them); ink material follows the style rule (roughness 1.0, specular 0, no "
    "COLOR_0) not the spec 0.95/0.10/Col text; night raid sheet `night_raid_sheet.webp` not "
    "in the repo tree, built from the spec part table; README Items table gets a new "
    "`prop-sandbag-stack` row, the manifest a new `prop-sandbag-stack` entry; verifier needs "
    "a prop-sandbag-stack entry (static prop, 2 draws)."
).format(SIZE_C=SIZE_C, SHA=SHA)

# ---- README.md (CRLF) ----
rp = os.path.join(REPO, "models", "README.md")
d = open(rp, "rb").read()
changed = False
if b"| `prop-sandbag-stack` |" not in d:
    anchor_row = "| Bridge-out board | `prop-bridge-out-board` | ~1.8 m wide, ~1.56 m tall |\r\n".encode("utf-8")
    assert d.count(anchor_row) == 1, "README Items row anchor count %d" % d.count(anchor_row)
    d = d.replace(anchor_row, anchor_row + README_ROW.encode("utf-8") + b"\r\n")
    changed = True
if "`prop-sandbag-stack` was rebuilt".encode("utf-8") not in d:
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
if b'"id": "prop-sandbag-stack"' in d:
    print("manifest already has prop-sandbag-stack")
else:
    anchor = b'    {\r\n      "id": "prop-town-sign",'
    assert d.count(anchor) == 1, "manifest anchor count %d" % d.count(anchor)
    new_entry = (b'    {\r\n      "id": "prop-sandbag-stack",\r\n'
                 b'      "file": "prop-sandbag-stack/prop-sandbag-stack.glb",\r\n'
                 b'      "bytes": %d\r\n    },\r\n' % SIZE)
    d = d.replace(anchor, new_entry + anchor)
    open(mp, "wb").write(d)
    print("manifest updated, bytes", len(d), "new size", SIZE)

# ---- COORDINATION.md (CRLF, one line) ----
cp = os.path.join(REPO, "COORDINATION.md")
d = open(cp, "rb").read()
if b"Prop-sandbag-stack rebuild (branch `model/prop-sandbag-stack`" in d:
    print("COORD already has prop-sandbag-stack line")
else:
    if not d.endswith(b"\r\n"):
        d = d.rstrip(b"\r\n") + b"\r\n"
    d += COORD_LINE.encode("utf-8") + b"\r\n"
    open(cp, "wb").write(d)
    print("COORD appended, bytes", len(d))
