"""Update README.md, manifest.json and COORDINATION.md for lakeside-cabin (idempotent)."""
import hashlib
import os

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", "skate-refs"))

glb = os.path.join(REPO, "models", "lakeside-cabin", "lakeside-cabin.glb")
data = open(glb, "rb").read()
SIZE = len(data)
SHA = hashlib.sha256(data).hexdigest()
SIZE_C = "{:,}".format(SIZE)
KB = SIZE // 1024

OLD_ROW = "| `lakeside-cabin` | 5,418 | 5,390 | 10,808 | 159/160 | 1 | 0 | 1024 | 862 KB | 0.031 m |"
NEW_ROW = "| `lakeside-cabin` | 4,470 | 4,446 | 8,916 | 21/22 | 0 | 0 | 1024 | %d KB | \u2014 |" % KB
OLD_KNOB = "Lakeside skips one 0.07 m\r\ndoor knob."
NEW_KNOB = "Lakeside keeps its 0.07 m\r\ndoor knob as painted detail (24 tris, not hulled)."

README_SECTION = """### Lakeside cabin rebuild (`lakeside-cabin`)

The lakeside fishing cabin for `data/game/building_overrides.json`
`lakeside-cabin` (footprint 10 x 8 m, anchor (1521.1, -2376), yaw 160.5,
collide true) was rebuilt from `models/specs/lakeside-cabin.md` in the
ink-and-paint style (class **building**, ink 0.030 m, 2 draws, 2 materials,
one 1024 px atlas). The old batch-2 GLB (882,920 B, 5,418 paint + 5,390 ink
tris, 159/160 hull, 1 skipped) is replaced: the spec re-centres the footprint
on x -5..5, z -4..4 and sets a 22-part, 4,470-tri budget (21 hull + 1 detail
`Door_Knob`). Built live in the open Blender window on Air12_Lite through
Blender MCP, staged (stage 0 scene + materials, stages 1-6 small part groups
with a `.blend` save after each, stage 7 empties + ink shell + paint join +
export), no headless run and no factory reset; no checks were run in the
build chat.

| Paint tris | Ink tris | Total | Hull parts | Skipped | Dropped | Draws | Atlas | GLB | SHA-256 |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 4,470 | 4,446 | 8,916 | 21/22 | 0 | 0 | 2 | 1024 | {SIZE_C} B ({KB} KB) | `{SHA}` |

- **Nodes:** root `lakeside-cabin` (ground centre origin), paint mesh
  `LakesideCabin_Paint`, ink mesh `LakesideCabin_ink`, and 22 preserved-name
  empties at their part bbox centres, including the contract door nodes
  `LakesideCabin_Door_Slab`, `LakesideCabin_Door_Threshold`,
  `LakesideCabin_Door_Knob` and window nodes `LakesideCabin_Win_Front_L`,
  `LakesideCabin_Win_Front_R`, `LakesideCabin_Win_Side_R`. No building added
  to `MODEL_IDS`.
- **Parts (22: 21 hull + 1 detail, exact spec AABBs):** `Foundation` 180
  (6 x 0.5 x 4 m cinder-block skirting, 23 rings), `Cabin_Body` 780 (6 x 2.4 x
  4 m wood siding box, 98 rings, 48 board grooves), `Main_Roof` 640 (7 x 1.4 x
  5 m gable roof, 32 rings, 10 standing seams), `Chimney` 60 (0.16 x 0.7 x
  0.16 m 8-sided stovepipe), `Porch_Deck` 160 (6 x 0.24 x 2.4 m, 20 rings, 10
  boards), `Porch_Post_L/R` 48 each (0.16 x 2 x 0.16 m), `Porch_Beam` 48
  (6 x 0.18 x 0.18 m), `Porch_Roof` 320 (6.2 x 0.16 x 3 m ribbed tin slab, 40
  rings, 20 ribs), `Porch_Step` 28 (1.8 x 0.16 x 0.5 m), `Door_Slab` 180
  (1 x 2 x 0.14 m, 23 rings, beveled edges), `Door_Threshold` 24 (1.2 x 0.1 x
  0.22 m), `Door_Knob` 24 detail (0.06 m chamfered cube, not hulled),
  `Win_Front_L` 160 (0.9 x 1.2 x 0.14 m, 4 panes + 3 muntins), `Win_Front_R`
  200 (1.4 x 1.2 x 0.14 m, 5 panes + 4 muntins), `Win_Side_R` 160 (0.14 x 1.2
  x 1.2 m, 4 panes + 3 muntins), `Paddle` 90 (0.18 x 1.6 x 0.14 m, 9 rings,
  full blade low and slender shaft high), `Firewood` 420 (2 x 1.6 x 2 m, 53
  rings), `RainBarrel` 180 (0.8 x 1 x 0.8 m, 10-sided bulged prism, 9 rings),
  `FishingNet` 240 (0.2 x 1.4 x 1.4 m, 15 rings), `Reeds` 260 (1 x 1 x 1.2 m
  lumpy 10-sided clump, 13 rings), `Moss` 220 (1.6 x 0.5 x 1.2 m, 22 rings).
  Hull 4,446 + detail 24 = 4,470 = spec budget exactly; no hull part skipped or
  dropped.
- **Ink:** one merged `LakesideCabin_ink` shell over the 21 hull parts (the
  0.06 m `Door_Knob` is detail and not hulled), Solidify 0.030 m offset 1.0
  flip normals rim off even thickness; 2,265 source verts, 4,446 ink tris, max
  displacement 0.0750 m (2.5x cap, 215 verts clamped), 88 grounded verts, 2,303
  inner faces dropped.
- **Paint:** one 1024 px hand-painted atlas
  (`models/lakeside-cabin/lakeside-cabin-paint.png`, 112,353 B, 22 tiles:
  Foundation, Cabin_Body, Main_Roof, Porch_Roof, Firewood 256 px; Door_Slab,
  Win_Front_L, Win_Front_R, Win_Side_R, FishingNet, Moss 192 px; Porch_Deck,
  Porch_Step, Paddle, RainBarrel, Reeds 160 px; Chimney, Porch_Post_L,
  Porch_Post_R, Porch_Beam 128 px; Door_Threshold, Door_Knob 96 px; max y 1010;
  3 value bands + hatching on every tile). Paint only: cinder-block courses and
  moss; 48 weathered siding boards, grey peel, damp base; main roof sheet laps,
  standing seams, rust streaks (grey tin #8B939C, no near-black roof);
  corrugated porch roof ribs, rust and sag line; stovepipe seams and rust; deck
  boards, worn path and moss; screen door painted #B59E78 mesh (no transparent
  geometry), frame, hinges, handle; window glass panes, muntins, cracked pane
  and cream frames; paddle shaft and pale blade; firewood log ends with growth
  rings; rain-barrel staves and 3 rust hoops; fishing-net mesh, knots, floats
  and hanging loops; reed stalks, leaf blades and cattail heads; moss clumps.
  No lettering or signs anywhere. `mat_lakeside-cabin` roughness 0.95, metallic
  0, specular 0.10; `Col` 3-step vertex colour on the paint mesh only. The ink
  material follows the shared style rule (roughness 1.0, specular 0, backface
  cull, no `COLOR_0`) instead of the spec's 0.95 / 0.10 / `Col` text.
- **Bounds and fit:** paint x -5.00..5.00, y 0.00..4.50, z -4.00..4.00 m
  (10.0 x 8.0 x 4.5 m, exact spec bounds); foundation, porch deck, step, rain
  barrel, reeds, firewood and moss sit on y 0; posts stand on the deck y 0.24,
  beam on the posts y 2.24, porch roof on the beam y 2.42, cabin body on the
  foundation y 0.5, main roof eaves y 2.9, ridge y 4.3, stovepipe top y 4.5;
  porch step front z -4.0, rear moss z +4.0. Collision box matches.
  `data/game/building_overrides.json` was not edited.
- **Spec notes:** ref `concept_art/buildings/lakeside-cabin.jpg`; the spec
  fixes Class building, ink 0.030 m and a 4,470-tri budget (21 hull + 1 detail).
  A new `10` profile (regular decagon, exact AABB) is used for `RainBarrel`
  and `Reeds`. The spec table calls the barrel 12-sided, but a 12-gon prism
  cannot hit the 180-tri row in this generator (24k or 24k-4 tris), so the
  barrel is a 10-sided bulged prism at 180 tris. `Door_Knob` is painted detail
  (24 tris) and stays out of the ink shell, so nothing is skipped.
- **Files:** `models/lakeside-cabin/lakeside-cabin.glb`,
  `lakeside-cabin.blend` (editable, 22 separate paint parts + ink + 22 empties
  + root), `lakeside-cabin-paint.png`, builder scripts in
  `models/lakeside-cabin/build/` (`layout.py`, `paint_atlas.py`,
  `build_lakeside_cabin.py`, `apply_docs.py`, `strip_glb_extras.py`,
  `precheck_layout.py`).
- **Not verified:** no verifier, audit, spec check, GLB inspection, test
  render, screenshot, browser test or critic pass was run in this build chat
  (owner rule); the verifier chat runs `verify_game_glb.py lakeside-cabin` /
  `audit_model.py --class building`; worst ink gap, in-game swap, live Pages
  deploy (branch not merged) and manual Blender input (MCP only) were not
  checked.
""".format(SIZE_C=SIZE_C, KB=KB, SHA=SHA).rstrip("\n")

COORD_LINE = (
    "- Lakeside cabin rebuild (branch `model/lakeside-cabin`, PR ready for review): "
    "`models/lakeside-cabin/lakeside-cabin.glb` {SIZE_C} B, SHA-256 `{SHA}`, class building "
    "(spec `models/specs/lakeside-cabin.md`: ink 0.030 m, paint 6,000 cap, total 20,000 cap, "
    "draws 3 cap, GLB < 1.5 MB), lakeside fishing cabin 10.0 x 8.0 x 4.5 m on ground centre "
    "(x -5..5, y 0..4.5, z -4..4), 22 parts (21 hull, 1 detail Door_Knob), 4470 paint (4446 hull "
    "+ 24 detail) + 4446 ink = 8916 tris, 2 draws, 2 materials (`mat_lakeside-cabin`, `ink`), "
    "1024 px atlas (22 tiles: Foundation/Cabin_Body/Main_Roof/Porch_Roof/Firewood 256, Door_Slab/"
    "Win_Front_L/Win_Front_R/Win_Side_R/FishingNet/Moss 192, Porch_Deck/Porch_Step/Paddle/"
    "RainBarrel/Reeds 160, Chimney/Porch_Post_L/R/Porch_Beam 128, Door_Threshold/Door_Knob 96; "
    "3 value bands + hatching, cinder block+moss, siding boards+peel+damp base, tin roof laps/"
    "seams/rust streaks (grey roof, no near-black), corrugated porch roof ribs/rust/sag, stovepipe "
    "rust, deck boards+moss, painted screen mesh (no transparent geometry), door frame/hinges, "
    "window panes/muntins/cracked pane, paddle, log ends, barrel staves+3 rust hoops, net mesh/"
    "knots/floats, reed stalks/cattails, moss clumps; no lettering or signs, no emissive), one "
    "merged ink shell LakesideCabin_ink 0.030 m over the 21 hull parts (Door_Knob detail not "
    "hulled; Solidify offset 1.0 flip normals rim off even thickness; 2265 src verts, 4446 tris, "
    "maxdisp 0.0750 m, 215 clamped, 88 grounded, 2303 inner faces dropped), bounds x -5..5, "
    "y 0..4.5, z -4..4 = collision box (10 x 8 x 4.5 m), nodes root `lakeside-cabin` + "
    "`LakesideCabin_Paint` + `LakesideCabin_ink` + 22 preserved-name empties at part bbox centres "
    "(door contract names LakesideCabin_Door_Slab/Door_Threshold/Door_Knob, window contract names "
    "LakesideCabin_Win_Front_L/Win_Front_R/Win_Side_R kept), parts flush on the ground y 0 and "
    "stacked deck 0.24 / posts / beam 2.24 / porch roof 2.42 / body 0.5..2.9 / ridge 4.3 / "
    "stovepipe top 4.5; built live in the open Blender window on Air12_Lite (MCP) in 8 stages "
    "(stage 0 scene + materials, stages 1-6 small part groups with blend save after each, stage 7 "
    "empties + ink + paint join + export), never headless, no factory reset, no heavy render; no "
    "checks run in the build chat (verifier chat runs them); ink material follows the style rule "
    "(roughness 1.0, specular 0, no COLOR_0) not the spec 0.95/0.10/Col text; new `10` decagon "
    "profile for RainBarrel (spec says 12-sided, 180-tri row only fits a 10-gon bulged prism in "
    "this generator) and Reeds; README batch 2 lakeside-cabin row updated (old 5,418/5,390/10,808 "
    "159/160 -> 4,470/4,446/8,916 21/22) + knob sentence updated + rebuild note added, manifest "
    "lakeside-cabin bytes 882920 -> {SIZE}; no building added to MODEL_IDS, "
    "building_overrides.json untouched; verifier needs a lakeside-cabin entry (static building, "
    "2 draws, 21 hull / 1 detail parts)."
).format(SIZE_C=SIZE_C, SHA=SHA, SIZE=SIZE)

# ---- README.md (CRLF) ----
rp = os.path.join(REPO, "models", "README.md")
d = open(rp, "rb").read()
changed = False
if NEW_ROW.encode("utf-8") not in d:
    old = (OLD_ROW + "\r\n").encode("utf-8")
    assert d.count(old) == 1, "README row anchor count %d" % d.count(old)
    d = d.replace(old, (NEW_ROW + "\r\n").encode("utf-8"))
    changed = True
if NEW_KNOB.encode("utf-8") not in d:
    old = OLD_KNOB.encode("utf-8")
    assert d.count(old) == 1, "README knob anchor count %d" % d.count(old)
    d = d.replace(old, NEW_KNOB.encode("utf-8"))
    changed = True
mark = "### Lakeside cabin rebuild (`lakeside-cabin`)".encode("utf-8")
if mark not in d:
    if not d.endswith(b"\r\n"):
        d = d.rstrip(b"\r\n") + b"\r\n"
    sec = README_SECTION.replace("\n", "\r\n").encode("utf-8")
    d += b"\r\n" + sec + b"\r\n"
    changed = True
if changed:
    open(rp, "wb").write(d)
    print("README updated, bytes", len(d))
else:
    print("README already up to date")

# ---- manifest.json (CRLF) ----
mp = os.path.join(REPO, "models", "manifest.json")
d = open(mp, "rb").read()
old_entry = (b'      "id": "lakeside-cabin",\r\n'
             b'      "file": "lakeside-cabin/lakeside-cabin.glb",\r\n'
             b'      "bytes": 882920')
new_entry = (b'      "id": "lakeside-cabin",\r\n'
             b'      "file": "lakeside-cabin/lakeside-cabin.glb",\r\n'
             b'      "bytes": %d' % SIZE)
if new_entry in d:
    print("manifest already has new lakeside-cabin bytes")
else:
    assert d.count(old_entry) == 1, "manifest anchor count %d" % d.count(old_entry)
    d = d.replace(old_entry, new_entry)
    open(mp, "wb").write(d)
    print("manifest updated, bytes", len(d), "new size", SIZE)

# ---- COORDINATION.md (CRLF, one line) ----
cp = os.path.join(REPO, "COORDINATION.md")
d = open(cp, "rb").read()
if b"Lakeside cabin rebuild (branch `model/lakeside-cabin`" in d:
    print("COORD already has lakeside-cabin line")
else:
    if not d.endswith(b"\r\n"):
        d = d.rstrip(b"\r\n") + b"\r\n"
    d += COORD_LINE.encode("utf-8") + b"\r\n"
    open(cp, "wb").write(d)
    print("COORD appended, bytes", len(d))
