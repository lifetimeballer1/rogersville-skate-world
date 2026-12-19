"""Update README.md, manifest.json and COORDINATION.md for garden-plot (idempotent)."""
import hashlib
import os

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", "skate-refs"))

glb = os.path.join(REPO, "models", "garden-plot", "garden-plot.glb")
data = open(glb, "rb").read()
SIZE = len(data)
SHA = hashlib.sha256(data).hexdigest()
SIZE_C = "{:,}".format(SIZE)

README_ROW = "| Planted garden plot | `garden-plot` | 2.9 \u00d7 1.2 \u00d7 0.95 m |"

README_PARA = """`garden-plot` was rebuilt in the ink-and-paint style
(`models/specs/garden-plot.md`; the ref sheet `refs/roger-garden-plot-ref-sheet.webp`
is not in the repo tree, so the build follows the spec part table): a mature
garden plot prop, a raised timber bed 2.4 x 1.2 m with soil, four stakes,
two tomato plants, a greens row, a herb row and a sage metal watering can at
the +X end, 2.90 x 1.20 x 0.95 m. New prop id, not in `web/model_pack.js` or
`data/game/base_pieces.json`; distinct from the buildable 2 x 2 m
`base-garden-plot` piece. 20 parts, all hull, 0 detail, on one painted mesh
`GardenPlot_Paint`: 4 raised-bed boards (2.40 x 0.42 x 0.10 m, `Frame_L/R`
0.10 x 0.42 x 1.00 m, #6A5040), 4 chamfered corner posts (0.12 x 0.46 x
0.12 m, #43332A), the tilled soil bed (2.20 x 0.12 x 1.00 m, y 0.30..0.42,
#5C4A3A), 4 stakes (0.06 x 0.95 x 0.06 m, y 0..0.95, #B98854), 2 staked
tomato foliage masses (0.50 x 0.45 x 0.40 m, y 0.42..0.87, #5A7830), the
leafy greens row (1.80 x 0.20 x 0.35 m, y 0.42..0.62), the low herb row
(0.80 x 0.18 x 0.30 m, y 0.42..0.60), and the sage watering can: 10-sided
body (0.30 x 0.35 x 0.30 m, y 0..0.35), spout (0.25 x 0.10 x 0.10 m, x
0.96..1.21) and top handle (0.30 x 0.12 x 0.08 m, y 0.28..0.40). 1428 paint
tris + 1428 ink tris = 2856, 2 draws, 2 materials (`mat_garden-plot`, `ink`),
one 1024 px hand-painted atlas (`models/garden-plot/garden-plot-paint.png`,
20 tiles: frames and soil 256 px; Frame_L/R, both tomatoes, greens row and
can body 192 px; herb row 160 px; corner posts 128 px; spout and handle
96 px; stakes 64 px; 3 value bands + hatching on every tile). Furrows,
clods, straw, leaf daubs, tomato fruit, dry twigs, wood grain, nail heads,
steel corner brackets and rust bloom are paint only, no readable text.
Nodes: `Garden_Plot_Root`, `GardenPlot_Paint`, `GardenPlot_ink` (one merged
shell over the 20 hull parts at 0.008 m, prop class; no detail rows).
Bounds x -1.45..1.45, y 0.00..0.95, z -0.60..0.60 m; collision box
x -1.45..1.45, y 0.00..0.95, z -0.60..0.60 m (2.90 x 1.20 x 0.95 m matching
the mesh; bed alone x -1.45..0.95, z ±0.60). Everything sits on ground y 0:
bed boards, corner posts and watering can body; stakes run y 0..0.95 through
the soil; plants sit on the soil top y 0.42; the spout meets the can body
(x 1.15..1.21) and its tip stops at x 0.96, 0.01 m from the right bed board
(x 0.95) as the spec part table gives. Tri notes: the spec rows 70 (frames),
130 (tomatoes), 110 (herb row) and 110 (10-sided can body) cannot be made on
symmetric prisms, so those parts use the nearest counts (frames 68, tomatoes
132 as 6-sided foliage masses, herb row 108, can body 116) and the build
hits the spec budget of 1428 paint tris exactly. The ink material follows
the style/verifier rule (roughness 1.0, specular 0, backface cull, no
`COLOR_0`) instead of the 0.95 / 0.10 / `Col` text in the spec; `Col` 3-step
vertex colour is on the painted mesh only. Builder scripts:
`models/garden-plot/build/`. Editable source
`models/garden-plot/garden-plot.blend` (packed atlas); GLB {SIZE_C} bytes,
SHA-256 `{SHA}`.
""".format(SIZE_C=SIZE_C, SHA=SHA).rstrip("\n")

COORD_LINE = (
    "- Garden-plot rebuild (branch `model/garden-plot`, PR ready for review): "
    "`models/garden-plot/garden-plot.glb` {SIZE_C} B, SHA-256 `{SHA}`, new prop id, mature "
    "garden plot 2.90 x 1.20 x 0.95 m (raised timber bed 2.4 x 1.2 m with soil, 4 stakes, 2 "
    "tomato plants, greens row, herb row, sage 10-sided metal watering can at +X), 20 parts "
    "(20 hull, 0 detail), 1428 paint + 1428 ink = 2856 tris, 2 draws, 2 materials "
    "(`mat_garden-plot`, `ink`), 1024 px atlas (20 tiles: frames/soil 256, Frame_L/R + "
    "tomatoes + greens + can body 192, herb row 160, corner posts 128, spout/handle 96, stakes "
    "64; 3 value bands + hatching, furrows/leaves/fruit/brackets/rust paint only, no text), "
    "ink 0.008 m (prop class), GLB under 1 MB, bounds x -1.45..1.45, y 0.00..0.95, "
    "z -0.60..0.60, collision box 2.90 x 1.20 x 0.95 m, nodes Garden_Plot_Root + "
    "GardenPlot_Paint + GardenPlot_ink; built live in the open Blender window on Air12_Lite "
    "(MCP); no checks run in the build chat (verifier chat runs them); ink material follows "
    "the style rule (roughness 1.0, specular 0, no COLOR_0) not the spec 0.95/0.10/Col text; "
    "ref sheet `refs/roger-garden-plot-ref-sheet.webp` not in the repo tree, built from the "
    "spec part table; spec per-part rows 70/130/110/110 cannot be made on symmetric prisms so "
    "frames use 68, tomatoes 132 (6-sided foliage masses), herb row 108, 10-sided can body "
    "116 (added a 10-gon profile), total paint tris exactly 1428; spec AABBs leave the spout "
    "tip at x 0.96, 0.01 m from the right bed board at x 0.95; README Items table gets a new "
    "`garden-plot` row, the manifest a new `garden-plot` entry; verifier needs a garden-plot "
    "entry (static prop, 2 draws)."
).format(SIZE_C=SIZE_C, SHA=SHA)

# ---- README.md (CRLF) ----
rp = os.path.join(REPO, "models", "README.md")
d = open(rp, "rb").read()
changed = False
if b"| `garden-plot` |" not in d:
    anchor_row = "| Bridge-out board | `prop-bridge-out-board` | ~1.8 m wide, ~1.56 m tall |\r\n".encode("utf-8")
    assert d.count(anchor_row) == 1, "README Items row anchor count %d" % d.count(anchor_row)
    d = d.replace(anchor_row, anchor_row + README_ROW.encode("utf-8") + b"\r\n")
    changed = True
if "`garden-plot` was rebuilt".encode("utf-8") not in d:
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
if b'"id": "garden-plot"' in d:
    print("manifest already has garden-plot")
else:
    anchor = b'    {\r\n      "id": "high-school",'
    assert d.count(anchor) == 1, "manifest anchor count %d" % d.count(anchor)
    new_entry = (b'    {\r\n      "id": "garden-plot",\r\n'
                 b'      "file": "garden-plot/garden-plot.glb",\r\n'
                 b'      "bytes": %d\r\n    },\r\n' % SIZE)
    d = d.replace(anchor, new_entry + anchor)
    open(mp, "wb").write(d)
    print("manifest updated, bytes", len(d), "new size", SIZE)

# ---- COORDINATION.md (CRLF, one line) ----
cp = os.path.join(REPO, "COORDINATION.md")
d = open(cp, "rb").read()
if b"Garden-plot rebuild (branch `model/garden-plot`" in d:
    print("COORD already has garden-plot line")
else:
    if not d.endswith(b"\r\n"):
        d = d.rstrip(b"\r\n") + b"\r\n"
    d += COORD_LINE.encode("utf-8") + b"\r\n"
    open(cp, "wb").write(d)
    print("COORD appended, bytes", len(d))
