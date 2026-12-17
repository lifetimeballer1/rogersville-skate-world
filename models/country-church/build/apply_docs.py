"""Update README.md, manifest.json and COORDINATION.md for country-church (idempotent)."""
import hashlib
import os

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", "skate-refs"))

glb = os.path.join(REPO, "models", "country-church", "country-church.glb")
data = open(glb, "rb").read()
SIZE = len(data)
SHA = hashlib.sha256(data).hexdigest()
SIZE_C = "{:,}".format(SIZE)
KB = SIZE // 1024

OLD_ROW = "| `country-church` | 5,866 | 5,866 | 11,732 | 52/52 | 0 | 1 | 1024 | 985 KB | 0.048 m |"
NEW_ROW = "| `country-church` | 5,620 | 5,620 | 11,240 | 28/28 | 0 | 0 | 1024 | %d KB | \u2014 |" % KB

OLD_PARA = ("The church starts at 6,506 tris. It drops the rear kudzu leaf cluster\n"
            "`Kudzu_Leaves_RearR` (640 tris) to reach 5,866. The front kudzu, steeple,\n"
            "belfry, louvered openings, spire and cross stay and are hulled, so the steeple\n"
            "is a separate readable shape from far away. ")
NEW_PARA = ("`country-church` was rebuilt to `models/specs/country-church.md` (28 hull\n"
            "parts, 5,620 paint tris, steeple, belfry, spire, cross and both kudzu masses\n"
            "hulled; see the country-church rebuild note below). ")

README_SECTION = """### Country church rebuild (`country-church`)

The First Community Church ("First Light") model for
`data/game/building_overrides.json` `country-church` (footprint 15 x 22 m,
anchor (2503.6, -2430.6), yaw 88.4, collide true) was rebuilt from
`models/specs/country-church.md` in the ink-and-paint style (class
**building**, ink 0.030 m, 2 draws, 2 materials, one 1024 px atlas). The old
52-part batch-2 GLB (5,866 paint + 5,866 ink tris, 985 KB, z centre -0.63) is
replaced: the new spec re-centres the footprint on x +-7.5, z +-11.0 and sets
a 28-part, 5,620-tri budget. Built live in the open Blender window on
Air12_Lite through Blender MCP, staged (stage 0 scene + materials, stages 1-7
small part groups with a `.blend` save after each, stage 8 empties + ink
shell + paint join + export), no headless run and no factory reset; no checks
were run in the build chat.

| Paint tris | Ink tris | Total | Hull parts | Skipped | Dropped | Draws | Atlas | GLB | SHA-256 |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 5,620 | 5,620 | 11,240 | 28/28 | 0 | 0 | 2 | 1024 | {SIZE_C} B ({KB} KB) | `{SHA}` |

- **Nodes:** root `country-church` (at ground centre origin), paint mesh
  `CountryChurch_Paint`, ink mesh `CountryChurch_ink`, and 28 preserved-name
  empties at their part bbox centres, including the contract door nodes
  `CountryChurch_Door_Leaf_L`, `CountryChurch_Door_Leaf_R`,
  `CountryChurch_Door_Threshold` and window nodes
  `CountryChurch_Window_Front_L/R`, `CountryChurch_Window_NegX_1..3`,
  `CountryChurch_Window_PosX_1..3`, `CountryChurch_Window_Rear_1..2`. No game
  code reads church door/window nodes yet; no building added to `MODEL_IDS`.
- **Parts (28, all hull, 0 detail, exact spec AABBs):** `Base_Piers` 180
  (cinder-block skirting 10 x 0.6 x 16 m with weathering grooves), `Nave_Body`
  800 (white clapboard, 50 laps, 10 x 5 x 16 m), `Roof` 700 (grey gable prism
  11 x 3 x 17 m with 11 standing seams), `Steeple_Base` 260 (3.2 x 3.6 x 3.2 m),
  `Steeple_Belfry` 240 (2.6 x 1.4 x 2.6 m louvered), `Steeple_Spire` 140
  (octagonal 1.8 x 0.9 x 1.8 m), `Steeple_Cross` 36 (0.14 x 0.5 x 0.14 m),
  `Steps_Lower/Upper/Landing` 36/36/48, `Door_Leaf_L/R` 150 each (pointed-arch
  pentagon profile with raised panels), `Door_Threshold` 28, 10 windows 200
  each = 2,000 (tall narrow 1.4 x 2.8 m with rails, 5 muntin bars and recessed
  glass or boards; `Window_PosX_2` and `Window_Rear_1` boarded), `Sign_Board`
  60 (blank face, 1.4 x 0.8 m), `Sign_Post_L/R` 28 each, `Kudzu_Rear` 380
  (3 x 4 x 3 m lumpy 8-sided mass), `Kudzu_Front` 320 (3 x 3 x 2 m). Total
  5,620 = spec budget exactly; no part skipped or dropped.
- **Ink:** one merged `CountryChurch_ink` shell over all 28 hull parts,
  Solidify 0.030 m offset 1.0 flip normals rim off even thickness; 2,866
  source verts, 5,620 ink tris, max displacement 0.0750 m (2.5x cap, 109 verts
  clamped), 35 grounded verts, 2,882 inner faces dropped.
- **Paint:** one 1024 px hand-painted atlas
  (`models/country-church/country-church-paint.png`, 28 tiles: Base_Piers,
  Nave_Body, Roof, Kudzu_Rear 256 px; Steeple_Base/Belfry/Spire, Kudzu_Front,
  Window_Front_L/R 192 px; Sign_Board, Steps_Landing 160 px; 8 side/rear
  windows 128 px; Door_Leaf_L/R, Door_Threshold, Steeple_Cross,
  Steps_Lower/Upper, Sign_Post_L/R 96 px; 3 value bands + hatching on every
  tile). Paint only: clapboard laps, peeling paint, cinder-block joints,
  standing seams, roof rust streaks, louver slats, window panes/muntins (glass
  #3B4A5A or boards #6A5040), door panels and hinges, cross motif on the
  finial, blank sign face (no lettering), kudzu leaves and vines.
  `mat_country-church` roughness 0.95, metallic 0, specular 0.10; `Col` 3-step
  vertex colour on the paint mesh only. The ink material follows the shared
  style rule (roughness 1.0, specular 0, backface cull, no `COLOR_0`) instead
  of the spec's 0.95 / 0.10 / `Col` text.
- **Bounds and fit:** paint x -7.50..7.50, y 0.00..12.00, z -11.00..11.00 m
  (15.0 x 22.0 x 12.0 m, exact spec bounds); front steps at z -11.0, rear
  kudzu at z +11.0, cross top y 12.0. Collision box matches.
  `data/game/building_overrides.json` was not edited.
- **Spec notes:** ref `concept_art/buildings/country-church.jpg`; the spec
  fixes Class building, ink 0.030 m and a 5,620-tri budget. The
  0.14 x 0.5 x 0.14 m `Steeple_Cross` finial cannot carry a wider arm inside
  its spec AABB, so the cross arm is paint only; all other parts carry their
  feature shapes in geometry. The old `Kudzu_Leaves_RearR` drop row is gone
  with the old 52-part build.
- **Files:** `models/country-church/country-church.glb`,
  `country-church.blend` (editable, 28 separate paint parts + ink + 28 empties
  + root), `country-church-paint.png`, builder scripts in
  `models/country-church/build/` (`layout.py`, `paint_atlas.py`,
  `build_country_church.py`, `apply_docs.py`, `strip_glb_extras.py`,
  `precheck_layout.py`).
- **Not verified:** no verifier, audit, spec check, GLB inspection, test
  render, screenshot, browser test or critic pass was run in this build chat
  (owner rule); the verifier chat runs `verify_game_glb.py country-church` /
  `audit_model.py --class building`; worst ink gap, in-game swap, live Pages
  deploy (branch not merged) and manual Blender input (MCP only) were not
  checked.
""".format(SIZE_C=SIZE_C, KB=KB, SHA=SHA).rstrip("\n")
COORD_LINE = (
    "- Country-church rebuild (branch `model/country-church`, PR ready for review): "
    "`models/country-church/country-church.glb` {SIZE_C} B, SHA-256 `{SHA}`, class building "
    "(spec `models/specs/country-church.md`: ink 0.030 m, paint 6,000 cap, total 20,000 cap, "
    "draws 3 cap, GLB < 1.5 MB), First Community Church 15.0 x 22.0 x 12.0 m re-centred on "
    "x -7.5..7.5, z -11..11 (front steps z -11.0, rear kudzu z +11.0, cross top y 12.0), 28 parts "
    "(28 hull, 0 detail), 5620 paint + 5620 ink = 11240 tris, 2 draws, 2 materials "
    "(`mat_country-church`, `ink`), 1024 px atlas (28 tiles: Base_Piers/Nave_Body/Roof/Kudzu_Rear "
    "256, Steeple_Base/Belfry/Spire + Kudzu_Front + Window_Front_L/R 192, Sign_Board/Steps_Landing "
    "160, 8 side/rear windows 128, Door_Leaf_L/R/Door_Threshold/Steeple_Cross/Steps_Lower/Upper/"
    "Sign_Post_L/R 96; 3 value bands + hatching, clapboard laps/peeling paint/block joints/"
    "standing seams/rust/louvers/panes/muntins/door panels/cross motif/blank sign/kudzu leaves "
    "paint only, no lettering, no emissive), one merged ink shell CountryChurch_ink 0.030 m "
    "(Solidify offset 1.0 flip normals rim off even thickness; 2866 src verts, 5620 tris, maxdisp "
    "0.0750 m, 109 clamped, 35 grounded, 2882 inner faces dropped), bounds x -7.5..7.5, y 0..12, "
    "z -11..11 = collision box (15 x 22 x 12 m), nodes root `country-church` + "
    "`CountryChurch_Paint` + `CountryChurch_ink` + 28 preserved-name empties at part bbox centres "
    "(door contract names CountryChurch_Door_Leaf_L/R + CountryChurch_Door_Threshold, window "
    "contract names kept); built live in the open Blender window on Air12_Lite (MCP) in 9 stages "
    "(stage 0 scene + materials, stages 1-7 small part groups with blend save after each, stage 8 "
    "empties + ink + paint join + export), never headless, no factory reset, no heavy render; no "
    "checks run in the build chat (verifier chat runs them); ink material follows the style rule "
    "(roughness 1.0, specular 0, no COLOR_0) not the spec 0.95/0.10/Col text; Steeple_Cross "
    "0.14 x 0.5 x 0.14 m spec AABB carries the cross arm as paint only; README batch 2 "
    "country-church row updated + old church paragraph replaced + rebuild note added, manifest "
    "country-church bytes updated; no building added to MODEL_IDS, building_overrides.json "
    "untouched; verifier needs a country-church entry (static building, 2 draws, 28/28 hull parts)."
).format(SIZE_C=SIZE_C, SHA=SHA)

# ---- README.md (CRLF) ----
rp = os.path.join(REPO, "models", "README.md")
d = open(rp, "rb").read()
changed = False
if NEW_ROW.encode("utf-8") not in d:
    old = (OLD_ROW + "\r\n").encode("utf-8")
    assert d.count(old) == 1, "README row anchor count %d" % d.count(old)
    d = d.replace(old, (NEW_ROW + "\r\n").encode("utf-8"))
    changed = True
if NEW_PARA.split(" (28 hull")[0].encode("utf-8") not in d:
    old = OLD_PARA.replace("\n", "\r\n").encode("utf-8")
    assert d.count(old) == 1, "README paragraph anchor count %d" % d.count(old)
    d = d.replace(old, NEW_PARA.replace("\n", "\r\n").encode("utf-8"))
    changed = True
mark = "### Country church rebuild (`country-church`)".encode("utf-8")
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
old_entry = (b'      "id": "country-church",\r\n'
             b'      "file": "country-church/country-church.glb",\r\n'
             b'      "bytes": 1008916')
new_entry = (b'      "id": "country-church",\r\n'
             b'      "file": "country-church/country-church.glb",\r\n'
             b'      "bytes": %d' % SIZE)
if new_entry in d:
    print("manifest already has new country-church bytes")
else:
    assert d.count(old_entry) == 1, "manifest anchor count %d" % d.count(old_entry)
    d = d.replace(old_entry, new_entry)
    open(mp, "wb").write(d)
    print("manifest updated, bytes", len(d), "new size", SIZE)

# ---- COORDINATION.md (CRLF, one line) ----
cp = os.path.join(REPO, "COORDINATION.md")
d = open(cp, "rb").read()
if b"Country-church rebuild (branch `model/country-church`" in d:
    print("COORD already has country-church line")
else:
    if not d.endswith(b"\r\n"):
        d = d.rstrip(b"\r\n") + b"\r\n"
    d += COORD_LINE.encode("utf-8") + b"\r\n"
    open(cp, "wb").write(d)
    print("COORD appended, bytes", len(d))
