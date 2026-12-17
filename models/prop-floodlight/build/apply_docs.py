"""Update README.md, manifest.json and COORDINATION.md for prop-floodlight (idempotent)."""
import hashlib
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", "skate-refs"))

glb = os.path.join(REPO, "models", "prop-floodlight", "prop-floodlight.glb")
data = open(glb, "rb").read()
SIZE = len(data)
SHA = hashlib.sha256(data).hexdigest()
SIZE_C = "{:,}".format(SIZE)

README_ROW = "| Floodlight | `prop-floodlight` | 0.6 \u00d7 0.6 m base, 4.0 m mast |"

README_PARA = """`prop-floodlight` was rebuilt in the ink-and-paint style
(`models/specs/prop-floodlight.md`; the night raid sheet `night_raid_sheet.webp`
is not in the repo tree, so the build follows the spec part table): a 4 m steel
mast on a chamfered 0.6 m base plate with a twin warm floodlight head aimed
down-forward over the yard gate, standalone (not tied to a fence post). New
prop id, not in `web/model_pack.js` yet. 21 parts, all hull, 0 detail, on one
painted mesh `PropFloodlight_Paint` (base plate, 4 anchor bolts, 2 gussets, 8-
sided lower mast, 8-sided upper mast, collar, mast cap, yoke bar + neck, 2 lamp
cases with rust paint, 2 thick warm lenses, 2 visors, 6-sided drop cable,
conduit box): 956 paint tris + 956 ink tris = 1912, 2 draws, 2 materials
(`mat_prop-floodlight`, `ink`), one 1024 px hand-painted atlas
(`models/prop-floodlight/prop-floodlight-paint.png`, 21 tiles, 3 value bands +
hatching). Nodes: `PropFloodlight_Root`, `PropFloodlight_Paint`,
`PropFloodlight_ink` (one merged shell over the 21 hull parts at 0.008 m, prop
class; no detail rows). Bounds x -0.30..0.30, y 0..4.00, z -0.30..0.30 m:
base plate on the ground, lamp heads at y 3.86 aimed -Z, visor tops at 3.96,
mast cap top at 4.00, cable dropping vertically from the mast/collar to the
base plate (y 0.05..1.95) and clamped by the conduit box at y 0.60. The lens is
paint colour only (#F5D9A0), not emissive; no beam or cone mesh; no empties
and no sheet text. The ink material follows the style/verifier rule (roughness
1.0, specular 0, backface cull, no `COLOR_0`) instead of the 0.95 / 0.10 /
`Col` text in the spec; `Col` 3-step vertex colour is on the painted mesh
only. Closed 8-sided prisms cannot give 88 / 72 tris, so `Mast_Lower` is oct 5
rings fan (80, spec 88) and `Mast_Upper` is oct 5 rings fan (80, spec 72); the
pair keeps its 160-tri total and every other part matches the table, paint
total 956. Builder scripts: `models/prop-floodlight/build/`. Editable source
`models/prop-floodlight/prop-floodlight.blend` (packed atlas); GLB {SIZE_C}
bytes, SHA-256 `{SHA}`.
""".format(SIZE_C=SIZE_C, SHA=SHA).rstrip("\n")

COORD_LINE = (
    "- Prop-floodlight rebuild (branch `model/prop-floodlight`, PR ready for review): "
    "`models/prop-floodlight/prop-floodlight.glb` {SIZE_C} B, SHA-256 `{SHA}`, new prop "
    "id, 21 parts (21 hull, 0 detail), 956 paint + 956 ink = 1912 tris, 2 draws, "
    "2 materials (`mat_prop-floodlight`, `ink`), 1024 px atlas (21 tiles), ink 0.008 m "
    "(prop class), GLB under 1 MB, no empties / no beam mesh / no sheet text, lens warm "
    "paint only #F5D9A0 (not emissive), standalone 4.0 m mast on a 0.60 x 0.60 m base "
    "plate (bounds x -0.30..0.30, y 0..4.00, z -0.30..0.30; lamp heads y 3.86 aimed -Z, "
    "visor tops 3.96, mast cap top 4.00, cable vertical y 0.05..1.95, conduit box at "
    "y 0.60), nodes PropFloodlight_Root + PropFloodlight_Paint + PropFloodlight_ink; "
    "built live in the open Blender window on Air12_Lite (MCP); no checks run in the "
    "build chat (verifier chat runs them); ink material follows the style rule "
    "(roughness 1.0, specular 0, no COLOR_0) not the spec 0.95/0.10/Col text; night raid "
    "sheet `night_raid_sheet.webp` not in the repo tree, built from the spec part table; "
    "closed 8-sided prisms cannot give 88/72 tris so Mast_Lower is oct 5 rings fan (80, "
    "spec 88) and Mast_Upper is oct 5 rings fan (80, spec 72), pair total 160 kept, "
    "paint total 956; README Items table gets a new `prop-floodlight` row, the manifest "
    "gets a new `prop-floodlight` entry; verifier needs a prop-floodlight entry "
    "(static prop, 2 draws)."
).format(SIZE_C=SIZE_C, SHA=SHA)

# ---- README.md (CRLF) ----
rp = os.path.join(REPO, "models", "README.md")
d = open(rp, "rb").read()
changed = False
if b"| `prop-floodlight` |" not in d:
    anchor_row = "| Bridge-out board | `prop-bridge-out-board` | ~1.8 m wide, ~1.56 m tall |\r\n".encode("utf-8")
    assert d.count(anchor_row) == 1, "README Items row anchor count %d" % d.count(anchor_row)
    d = d.replace(anchor_row, anchor_row + README_ROW.encode("utf-8") + b"\r\n")
    changed = True
if "`prop-floodlight` was rebuilt".encode("utf-8") not in d:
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
if b'"id": "prop-floodlight"' in d:
    print("manifest already has prop-floodlight")
else:
    m = re.search(rb'"file": "prop-burned-car/prop-burned-car\.glb",\r\n      "bytes": \d+\r\n    },', d)
    assert m, "manifest anchor not found"
    old_entry = m.group(0)
    new_entry = (old_entry + b'\r\n    {\r\n      "id": "prop-floodlight",\r\n'
                 b'      "file": "prop-floodlight/prop-floodlight.glb",\r\n'
                 b'      "bytes": %d\r\n    },' % SIZE)
    d = d.replace(old_entry, new_entry)
    open(mp, "wb").write(d)
    print("manifest updated, bytes", len(d), "new size", SIZE)

# ---- COORDINATION.md (CRLF, one line) ----
cp = os.path.join(REPO, "COORDINATION.md")
d = open(cp, "rb").read()
if b"Prop-floodlight rebuild (branch `model/prop-floodlight`" in d:
    print("COORD already has prop-floodlight line")
else:
    if not d.endswith(b"\r\n"):
        d = d.rstrip(b"\r\n") + b"\r\n"
    d += COORD_LINE.encode("utf-8") + b"\r\n"
    open(cp, "wb").write(d)
    print("COORD appended, bytes", len(d))
