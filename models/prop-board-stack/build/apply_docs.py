"""Update README.md, manifest.json and COORDINATION.md for prop-board-stack (idempotent)."""
import hashlib
import os

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", "skate-refs"))

glb = os.path.join(REPO, "models", "prop-board-stack", "prop-board-stack.glb")
data = open(glb, "rb").read()
SIZE = len(data)
SHA = hashlib.sha256(data).hexdigest()
SIZE_C = "{:,}".format(SIZE)

README_ROW = "| Board stack | `prop-board-stack` | 1.6 \u00d7 0.6 \u00d7 0.7 m |"

README_PARA = """`prop-board-stack` was rebuilt in the ink-and-paint style
(`models/specs/prop-board-stack.md`; the night raid sheet `night_raid_sheet.webp`
is not in the repo tree, so the build follows the spec part table): a stack of
weathered planks and two leaning corrugated sheets with a loose board, 1.60 x
0.60 x 0.70 m. New prop id, not in `web/model_pack.js` yet. 15 parts, all
hull, 0 detail, on one painted mesh `PropBoardStack_Paint`: 2 timber bearers
(0.08 x 0.08 x 0.48 m) on the ground, 6 weathered planks (1.60 x 0.036 x 0.44
m) stacked on them, 2 corrugated sheets (1.30 x 0.46 and 1.20 x 0.40 m) stood
on edge behind/atop the stack with folded rims (tops at y 0.70), 2 shims on
top, and 1 loose board (0.90 x 0.036 x 0.24 m) on the ground at z -0.30..-0.06
over the front bearer. 960 paint tris + 960 ink tris = 1920, 2 draws, 2
materials (`mat_prop-board-stack`, `ink`), one 1024 px hand-painted atlas
(`models/prop-board-stack/prop-board-stack-paint.png`, 15 tiles: sheets
256 px, planks and loose board 192 px, bearers 128 px, rims and shims 96 px;
3 value bands + hatching on every tile). Corrugation ridges, rust, nail
heads, knots and dirt are paint only on flat boxes, no readable text. Nodes:
`PropBoardStack_Root`, `PropBoardStack_Paint`, `PropBoardStack_ink` (one
merged shell over the 15 hull parts at 0.008 m, prop class; no detail rows).
Bounds x -0.80..0.80, y 0.00..0.70, z -0.30..0.30 m; collision box
x -0.80..0.80, y 0.00..0.70, z -0.30..0.30 m (1.60 x 0.60 x 0.70 m matching
the mesh). Sheets stay inside z 0.202..0.274 (Sheet_A z 0.202..0.238, Sheet_B
z 0.238..0.274), inside the ±0.30 depth limit. Every part matches its spec
tri row (64, 60 x 6, 112 x 2, 48 x 2, 72, 40 x 2 = 960). The ink material
follows the style/verifier rule (roughness 1.0, specular 0, backface cull,
no `COLOR_0`) instead of the 0.95 / 0.10 / `Col` text in the spec; `Col`
3-step vertex colour is on the painted mesh only. Builder scripts:
`models/prop-board-stack/build/`. Editable source
`models/prop-board-stack/prop-board-stack.blend` (packed atlas); GLB {SIZE_C}
bytes, SHA-256 `{SHA}`.
""".format(SIZE_C=SIZE_C, SHA=SHA).rstrip("\n")

COORD_LINE = (
    "- Prop-board-stack rebuild (branch `model/prop-board-stack`, PR ready for review): "
    "`models/prop-board-stack/prop-board-stack.glb` {SIZE_C} B, SHA-256 `{SHA}`, new prop id, "
    "weathered plank and corrugated sheet stack 1.60 x 0.60 x 0.70 m, 15 parts (15 hull, 0 "
    "detail), 960 paint + 960 ink = 1920 tris, 2 draws, 2 materials "
    "(`mat_prop-board-stack`, `ink`), 1024 px atlas (15 tiles: sheets 256, planks/loose board "
    "192, bearers 128, rims/shims 96; 3 value bands + hatching, corrugation stripes/rust/nail "
    "heads/knots/dirt paint only on flat boxes, no text), ink 0.008 m (prop class), GLB under "
    "1 MB, bounds x -0.80..0.80, y 0.00..0.70, z -0.30..0.30 (2 bearers, 6 planks on them, 2 "
    "sheets z 0.202..0.238 and 0.238..0.274 inside ±0.30 with folded rims tops y 0.70, 2 shims "
    "on top, loose board z -0.30..-0.06 on the ground over the front bearer), collision box "
    "1.60 x 0.60 x 0.70 m, nodes PropBoardStack_Root + PropBoardStack_Paint + "
    "PropBoardStack_ink; built live in the open Blender window on Air12_Lite (MCP); no checks "
    "run in the build chat (verifier chat runs them); ink material follows the style rule "
    "(roughness 1.0, specular 0, no COLOR_0) not the spec 0.95/0.10/Col text; night raid "
    "sheet `night_raid_sheet.webp` not in the repo tree, built from the spec part table; "
    "every part matches its spec tri row (64, 60 x 6, 112 x 2, 48 x 2, 72, 40 x 2 = 960); "
    "README Items table gets a new `prop-board-stack` row, the manifest a new "
    "`prop-board-stack` entry; verifier needs a prop-board-stack entry (static prop, 2 draws)."
).format(SIZE_C=SIZE_C, SHA=SHA)

# ---- README.md (CRLF) ----
rp = os.path.join(REPO, "models", "README.md")
d = open(rp, "rb").read()
changed = False
if b"| `prop-board-stack` |" not in d:
    anchor_row = "| Bridge-out board | `prop-bridge-out-board` | ~1.8 m wide, ~1.56 m tall |\r\n".encode("utf-8")
    assert d.count(anchor_row) == 1, "README Items row anchor count %d" % d.count(anchor_row)
    d = d.replace(anchor_row, anchor_row + README_ROW.encode("utf-8") + b"\r\n")
    changed = True
if "`prop-board-stack` was rebuilt".encode("utf-8") not in d:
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
if b'"id": "prop-board-stack"' in d:
    print("manifest already has prop-board-stack")
else:
    anchor = b'    {\r\n      "id": "prop-bridge-out-board",'
    assert d.count(anchor) == 1, "manifest anchor count %d" % d.count(anchor)
    new_entry = (b'    {\r\n      "id": "prop-board-stack",\r\n'
                 b'      "file": "prop-board-stack/prop-board-stack.glb",\r\n'
                 b'      "bytes": %d\r\n    },\r\n' % SIZE)
    d = d.replace(anchor, new_entry + anchor)
    open(mp, "wb").write(d)
    print("manifest updated, bytes", len(d), "new size", SIZE)

# ---- COORDINATION.md (CRLF, one line) ----
cp = os.path.join(REPO, "COORDINATION.md")
d = open(cp, "rb").read()
if b"Prop-board-stack rebuild (branch `model/prop-board-stack`" in d:
    print("COORD already has prop-board-stack line")
else:
    if not d.endswith(b"\r\n"):
        d = d.rstrip(b"\r\n") + b"\r\n"
    d += COORD_LINE.encode("utf-8") + b"\r\n"
    open(cp, "wb").write(d)
    print("COORD appended, bytes", len(d))
