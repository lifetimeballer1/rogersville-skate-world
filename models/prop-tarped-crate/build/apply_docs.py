"""Update README.md, manifest.json and COORDINATION.md for prop-tarped-crate (idempotent)."""
import hashlib
import os

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", "skate-refs"))

glb = os.path.join(REPO, "models", "prop-tarped-crate", "prop-tarped-crate.glb")
data = open(glb, "rb").read()
SIZE = len(data)
SHA = hashlib.sha256(data).hexdigest()
SIZE_C = "{:,}".format(SIZE)

README_ROW = "| Tarped crate | `prop-tarped-crate` | 1.0 \u00d7 0.8 \u00d7 0.86 m |"

README_PARA = """`prop-tarped-crate` was rebuilt in the ink-and-paint style
(`models/specs/prop-tarped-crate.md`; the night raid sheet `night_raid_sheet.webp`
is not in the repo tree, so the build follows the spec part table): a low
wooden crate draped under a sagging olive tarp, tied with rope, corners of
the crate showing at the base. New prop id, not in `web/model_pack.js` yet.
15 parts, all hull, 0 detail, on one painted mesh `PropTarpedCrate_Paint`:
chamfered crate body (0.92 x 0.64 x 0.72 m) with 4 corner battens, opaque
olive tarp as real painted geometry (top panel, ridge fold peaking at y 0.86,
front/back/side drapes down to y 0.28, front flap and hem band; no cloth
sim, no transparency, no wind animation), and 2 eight-sided tie ropes on top
of the tarp at x ±0.18 outside the 0.24 m wide ridge fold (y 0.772..0.808).
988 paint tris + 988 ink tris = 1976, 2 draws, 2 materials
(`mat_prop-tarped-crate`, `ink`), one 1024 px hand-painted atlas
(`models/prop-tarped-crate/prop-tarped-crate-paint.png`, 15 tiles: top and
front 256 px, sides 224 px, back/ridge 192 px, flap/hem 160 px, ropes 128 px,
battens 96 px; 3 value bands + hatching on every tile; folds, seams, patches,
stitches and dirt are paint only; no readable text). Nodes:
`PropTarpedCrate_Root`, `PropTarpedCrate_Paint`, `PropTarpedCrate_ink` (one
merged shell over the 15 hull parts at 0.008 m, prop class; no detail rows).
Bounds x -0.50..0.50, y 0.00..0.86, z -0.40..0.40 m; collision box
x -0.50..0.50, y 0.00..0.86, z -0.40..0.40 m (1.00 x 0.80 x 0.86 m matching
the mesh). Closed 8-sided ropes cannot give 56 tris (fan = 16k, flat =
16k - 4), so Rope_Cross_A/B are oct 4 rings flat = 60 tris each (+4) and
Crate_Body is a rect 10 rings flat prism = 76 tris (spec 84, -8) to keep the
988 total exact; every other part matches the table. The ink material
follows the style/verifier rule (roughness 1.0, specular 0, backface cull,
no `COLOR_0`) instead of the 0.95 / 0.10 / `Col` text in the spec; `Col`
3-step vertex colour is on the painted mesh only. Builder scripts:
`models/prop-tarped-crate/build/`. Editable source
`models/prop-tarped-crate/prop-tarped-crate.blend` (packed atlas); GLB
{SIZE_C} bytes, SHA-256 `{SHA}`.
""".format(SIZE_C=SIZE_C, SHA=SHA).rstrip("\n")

COORD_LINE = (
    "- Prop-tarped-crate rebuild (branch `model/prop-tarped-crate`, PR ready for review): "
    "`models/prop-tarped-crate/prop-tarped-crate.glb` {SIZE_C} B, SHA-256 `{SHA}`, new prop "
    "id, low wooden crate 0.92 x 0.64 x 0.72 m under a sagging olive tarp, 15 parts (15 hull, "
    "0 detail), 988 paint + 988 ink = 1976 tris, 2 draws, 2 materials "
    "(`mat_prop-tarped-crate`, `ink`), 1024 px atlas (15 tiles: top/front 256, sides 224, "
    "back/ridge 192, flap/hem 160, ropes 128, battens 96; 3 value bands + hatching, folds/"
    "seams/patch/dirt paint only, no text), ink 0.008 m (prop class), GLB under 1 MB, bounds "
    "x -0.50..0.50, y 0.00..0.86, z -0.40..0.40 (tarp drapes to y 0.28, ridge peaks 0.86, "
    "ropes at x ±0.18 on the tarp top y 0.772..0.808 outside the 0.24 m ridge fold, crate "
    "corners/battens show below y 0.28), collision box 1.00 x 0.80 x 0.86 m, nodes "
    "PropTarpedCrate_Root + PropTarpedCrate_Paint + PropTarpedCrate_ink; built live in the "
    "open Blender window on Air12_Lite (MCP); no checks run in the build chat (verifier chat "
    "runs them); ink material follows the style rule (roughness 1.0, specular 0, no COLOR_0) "
    "not the spec 0.95/0.10/Col text; night raid sheet `night_raid_sheet.webp` not in the "
    "repo tree, built from the spec part table; closed 8-sided ropes cannot give 56 tris so "
    "Rope_Cross_A/B are oct 4 rings flat = 60 each (+4) and Crate_Body is rect 10 rings flat "
    "= 76 (spec 84, -8), 988 total kept, all other rows exact; README Items table gets a new "
    "`prop-tarped-crate` row, the manifest a new `prop-tarped-crate` entry; verifier needs a "
    "prop-tarped-crate entry (static prop, 2 draws)."
).format(SIZE_C=SIZE_C, SHA=SHA)

# ---- README.md (CRLF) ----
rp = os.path.join(REPO, "models", "README.md")
d = open(rp, "rb").read()
changed = False
if b"| `prop-tarped-crate` |" not in d:
    anchor_row = "| Bridge-out board | `prop-bridge-out-board` | ~1.8 m wide, ~1.56 m tall |\r\n".encode("utf-8")
    assert d.count(anchor_row) == 1, "README Items row anchor count %d" % d.count(anchor_row)
    d = d.replace(anchor_row, anchor_row + README_ROW.encode("utf-8") + b"\r\n")
    changed = True
if "`prop-tarped-crate` was rebuilt".encode("utf-8") not in d:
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
if b'"id": "prop-tarped-crate"' in d:
    print("manifest already has prop-tarped-crate")
else:
    anchor = b'    {\r\n      "id": "prop-town-sign",'
    assert d.count(anchor) == 1, "manifest anchor count %d" % d.count(anchor)
    new_entry = (b'    {\r\n      "id": "prop-tarped-crate",\r\n'
                 b'      "file": "prop-tarped-crate/prop-tarped-crate.glb",\r\n'
                 b'      "bytes": %d\r\n    },\r\n' % SIZE)
    d = d.replace(anchor, new_entry + anchor)
    open(mp, "wb").write(d)
    print("manifest updated, bytes", len(d), "new size", SIZE)

# ---- COORDINATION.md (CRLF, one line) ----
cp = os.path.join(REPO, "COORDINATION.md")
d = open(cp, "rb").read()
if b"Prop-tarped-crate rebuild (branch `model/prop-tarped-crate`" in d:
    print("COORD already has prop-tarped-crate line")
else:
    if not d.endswith(b"\r\n"):
        d = d.rstrip(b"\r\n") + b"\r\n"
    d += COORD_LINE.encode("utf-8") + b"\r\n"
    open(cp, "wb").write(d)
    print("COORD appended, bytes", len(d))
