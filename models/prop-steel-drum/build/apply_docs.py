"""Update README.md, manifest.json and COORDINATION.md for prop-steel-drum (idempotent)."""
import hashlib
import os

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", "skate-refs"))

glb = os.path.join(REPO, "models", "prop-steel-drum", "prop-steel-drum.glb")
data = open(glb, "rb").read()
SIZE = len(data)
SHA = hashlib.sha256(data).hexdigest()
SIZE_C = "{:,}".format(SIZE)

README_ROW = "| Steel drum | `prop-steel-drum` | 0.58 m across \u00d7 0.90 m tall |"

README_PARA = """`prop-steel-drum` was rebuilt in the ink-and-paint style
(`models/specs/prop-steel-drum.md`; the night raid sheet `night_raid_sheet.webp`
is not in the repo tree, so the build follows the spec part table): an upright
200 L steel drum, blue-grey with ribbed hoops, a dented lid and rust streaks.
New prop id, not in `web/model_pack.js` yet. 11 parts, all hull, 0 detail, on
one painted mesh `PropSteelDrum_Paint`: 24-sided drum body (Ø0.56 x 0.80 m),
bottom and top rolled rims and three rib hoops (all Ø0.58 m so the drum stays
inside x/z ±0.29 and the 0.58 m collision box; lid 0.04 m thick sits on the
top rim), 8-sided bung cap, bevelled blank label plate on the front (-Z) and
two lid handles. 956 paint tris + 956 ink tris = 1912, 2 draws, 2 materials
(`mat_prop-steel-drum`, `ink`), one 1024 px hand-painted atlas
(`models/prop-steel-drum/prop-steel-drum-paint.png`, 11 tiles: body 384 px,
lid 256 px, label 192 px, rims/hoops 128 px, bung and handles 96 px; 3 value
bands + hatching on every tile, rust streaks, dents, scratches and rolled
lips are paint only). Label and stencil areas stay blank: no readable text,
no fuel branding, no leaking liquid or fire mesh. Nodes: `PropSteelDrum_Root`,
`PropSteelDrum_Paint`, `PropSteelDrum_ink` (one merged shell over the 11 hull
parts at 0.008 m, prop class; no detail rows). Bounds x -0.29..0.29,
y 0.00..0.90, z -0.29..0.29 m; collision box x -0.29..0.29, y 0.00..0.90,
z -0.29..0.29 m (0.58 x 0.58 x 0.90 m matching the mesh). Closed 24-sided
prisms cannot give the spec's per-part 200 / 96 / 72 / 112 tri counts (fan =
48k, flat = 48k - 4), so the 24-sided rows are balanced to keep the 956
total: Drum_Body 188 (spec 200), Rim_Bottom 92 (96), Hoop_Lower 92 (72),
Hoop_Mid 92 (96), Hoop_Upper 92 (72), Rim_Top 92 (96), Lid 96 (112); Bung_Cap
44, Label_Plate 64 and Lid_Handle_A/B 52 each match the table. The ink
material follows the style/verifier rule (roughness 1.0, specular 0,
backface cull, no `COLOR_0`) instead of the 0.95 / 0.10 / `Col` text in the
spec; `Col` 3-step vertex colour is on the painted mesh only. Builder scripts:
`models/prop-steel-drum/build/`. Editable source
`models/prop-steel-drum/prop-steel-drum.blend` (packed atlas); GLB {SIZE_C}
bytes, SHA-256 `{SHA}`.
""".format(SIZE_C=SIZE_C, SHA=SHA).rstrip("\n")

COORD_LINE = (
    "- Prop-steel-drum rebuild (branch `model/prop-steel-drum`, PR ready for review): "
    "`models/prop-steel-drum/prop-steel-drum.glb` {SIZE_C} B, SHA-256 `{SHA}`, new prop id, "
    "upright 200 L steel drum (Ø0.58 x 0.90 m), 11 parts (11 hull, 0 detail), 956 paint + 956 "
    "ink = 1912 tris, 2 draws, 2 materials (`mat_prop-steel-drum`, `ink`), 1024 px atlas (11 "
    "tiles: body 384, lid 256, label 192, rims/hoops 128, bung/handles 96; 3 value bands + "
    "hatching, rust streaks, dents, scratches, blank label no text, no fire/liquid), ink "
    "0.008 m (prop class), GLB under 1 MB, bounds x -0.29..0.29, y 0.00..0.90, z -0.29..0.29 "
    "(body Ø0.56 y 0.02..0.82, rims/hoops Ø0.58, lid Ø0.52 y 0.86..0.90 on the top rim, bung "
    "oct 44, label plate rect 8 rings 64 front -Z, handles 52 each), collision box 0.58 x "
    "0.58 x 0.90 m, nodes PropSteelDrum_Root + PropSteelDrum_Paint + PropSteelDrum_ink; built "
    "live in the open Blender window on Air12_Lite (MCP); no checks run in the build chat "
    "(verifier chat runs them); ink material follows the style rule (roughness 1.0, specular "
    "0, no COLOR_0) not the spec 0.95/0.10/Col text; night raid sheet `night_raid_sheet.webp` "
    "not in the repo tree, built from the spec part table; closed 24-sided prisms cannot give "
    "the spec 200/96/72/112 tri counts so the 24-sided rows are balanced to the 956 total "
    "(Body 188, Rim_Bottom 92, Hoop_Lower 92, Hoop_Mid 92, Hoop_Upper 92, Rim_Top 92, Lid 96; "
    "Bung 44, Label 64, Handles 52 each exact); README Items table gets a new "
    "`prop-steel-drum` row, the manifest a new `prop-steel-drum` entry; verifier needs a "
    "prop-steel-drum entry (static prop, 2 draws)."
).format(SIZE_C=SIZE_C, SHA=SHA)

# ---- README.md (CRLF) ----
rp = os.path.join(REPO, "models", "README.md")
d = open(rp, "rb").read()
changed = False
if b"| `prop-steel-drum` |" not in d:
    anchor_row = "| Bridge-out board | `prop-bridge-out-board` | ~1.8 m wide, ~1.56 m tall |\r\n".encode("utf-8")
    assert d.count(anchor_row) == 1, "README Items row anchor count %d" % d.count(anchor_row)
    d = d.replace(anchor_row, anchor_row + README_ROW.encode("utf-8") + b"\r\n")
    changed = True
if "`prop-steel-drum` was rebuilt".encode("utf-8") not in d:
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
if b'"id": "prop-steel-drum"' in d:
    print("manifest already has prop-steel-drum")
else:
    anchor = b'    {\r\n      "id": "prop-town-sign",'
    assert d.count(anchor) == 1, "manifest anchor count %d" % d.count(anchor)
    new_entry = (b'    {\r\n      "id": "prop-steel-drum",\r\n'
                 b'      "file": "prop-steel-drum/prop-steel-drum.glb",\r\n'
                 b'      "bytes": %d\r\n    },\r\n' % SIZE)
    d = d.replace(anchor, new_entry + anchor)
    open(mp, "wb").write(d)
    print("manifest updated, bytes", len(d), "new size", SIZE)

# ---- COORDINATION.md (CRLF, one line) ----
cp = os.path.join(REPO, "COORDINATION.md")
d = open(cp, "rb").read()
if b"Prop-steel-drum rebuild (branch `model/prop-steel-drum`" in d:
    print("COORD already has prop-steel-drum line")
else:
    if not d.endswith(b"\r\n"):
        d = d.rstrip(b"\r\n") + b"\r\n"
    d += COORD_LINE.encode("utf-8") + b"\r\n"
    open(cp, "wb").write(d)
    print("COORD appended, bytes", len(d))
