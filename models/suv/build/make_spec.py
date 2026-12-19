"""Generate models/specs/suv.md from layout.py + current artifacts/evidence."""
import hashlib
import os
import re
import sys

from PIL import Image
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, HERE)
import layout as L  # noqa: E402

OUT = os.path.join(REPO, "models", "specs", "suv.md")
PNG = os.path.join(REPO, "models", "suv", "suv-paint.png")
GLB = os.path.join(REPO, "models", "suv", "suv.glb")
BLEND = os.path.join(REPO, "models", "suv", "suv.blend")
BUILD_LOG = os.path.join(HERE, "build.log")

SHAPE = {
    "body": "lower body shell, bevelled prism with painted door seams + crease",
    "hood": "hood panel, chamfered",
    "fascia": "front fascia, chamfered",
    "cowl": "cowl panel",
    "roof": "flat long roof, chamfered",
    "pillar": "dark window pillar / frame post",
    "belt_trim": "thin side belt trim strip",
    "door_seam": "raised door shut line strip",
    "handle": "black door handle",
    "mirror": "rectangular mirror housing",
    "mirror_arm": "mirror arm",
    "side_step": "dark rocker side step",
    "bumper": "octagonal bumper beam",
    "grille_h": "horizontal-slat grille panel, chamfered",
    "grille_slat": "horizontal dark grille bar",
    "headlight": "round-square headlight bezel",
    "turn": "amber bumper-corner turn signal lens",
    "bullbar": "dark rubber bull bar rail / upright / top bar",
    "plate": "blank plate, 2 px border + 2 bolt dots",
    "tailgate": "tailgate frame bar around rear window opening",
    "spare_tyre": "rear-mounted spare tyre, 16-sided ring",
    "spare_rim": "rear spare 5-spoke dull-steel rim, 16-sided",
    "axle": "axle carrier / spare mount, octagonal",
    "tow": "rear tow point, box",
    "rack": "dark roof rack rail / cross bar / leg",
    "cargo_bag": "tan roof cargo bag, chamfered with straps",
    "jerrycan": "blue jerry can, chamfered with cap + handle",
    "arch_trim": "black rectangular wheel-arch trim bar",
    "mudflap": "mudflap",
    "tyre": "tyre, 36-segment ring, dark ink ring in tile",
    "rim": "dull-steel 5-spoke wheel rim, 16-sided",
    "glass": "raked windshield pane (Glass mesh)",
    "glass_side": "side window pane (Glass mesh)",
    "glass_rear": "rear tailgate window pane in the frame opening (Glass mesh)",
    "tail_light": "tall rear tail light prism, amber upper + brick lower",
}


def fmt(v):
    s = ("%.4f" % float(v)).rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def row(p):
    name, mesh, size, pos, color, tris = p[0], p[1], p[2], p[3], p[4], p[5]
    style = p[7].get("style", "")
    shape = SHAPE.get(style, style or p[6])
    return "| %s | %s | %s × %s × %s | %s, %s, %s | #%s | %d | %s |" % (
        name, shape, fmt(size[0]), fmt(size[1]), fmt(size[2]),
        fmt(pos[0]), fmt(pos[1]), fmt(pos[2]), color, tris, L.role_of(p))


HDR = "| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |\n|---|---|---|---|---|---|---|"
blocks = []
for mesh in L.MESH_ORDER:
    blocks.append("### %s\n\n%s\n%s" % (
        L.MESH_NODE[mesh], HDR, "\n".join(row(L.PART_BY_NAME[n]) for n in L.MESH_GROUPS[mesh])))
rows_md = "\n\n".join(blocks)

paint_tris = sum(p[5] for p in L.PARTS)
ink_tris = sum(p[5] for p in L.PARTS if L.role_of(p) == "hull")
total_tris = paint_tris + ink_tris
hull_names = L.HULL_PARTS
detail_names = L.DETAIL_PARTS
wheel_names = L.WHEEL_PARTS
glass_names = L.GLASS_PARTS
assert paint_tris == 3788 and ink_tris == 2064, (paint_tris, ink_tris)
assert len(hull_names) == 92 and len(detail_names) == 2 and len(glass_names) == 8 and len(wheel_names) == 8
assert not any(n in hull_names for n in glass_names), glass_names


def mesh_tris(mesh):
    return sum(L.PART_BY_NAME[n][5] for n in L.MESH_GROUPS[mesh])


# --- dynamic evidence -------------------------------------------------------
im = Image.open(PNG).convert("RGB")
px = np.asarray(im, dtype=np.float64)
rec = 0.2126 * px[:, :, 0] + 0.7152 * px[:, :, 1] + 0.0722 * px[:, :, 2]
pil_min = im.convert("L").getextrema()[0]
rec_min = float(rec.min())
atlas_mean = float(rec.mean())
pil_mean = float(np.asarray(im.convert("L"), dtype=np.float64).mean())
sh_mid = float(((rec >= 80) & (rec <= 160)).mean())
sh_dark = float((rec < 80).mean())
sh_bright = float((rec > 160).mean())
tstats = []
for name, (tx, ty, s) in L.TILES.items():
    t = rec[ty:ty + s, tx:tx + s]
    style = L.PART_BY_NAME[name][7].get("style", "body")
    tstats.append((float(t.mean()), float(np.percentile(t, 10)), float(np.percentile(t, 90)), name, style))
tstats.sort()
worst = tstats[0]
sage = [t for t in tstats if t[4] in ("body", "tailgate", "fascia", "hood", "roof")]
atlas_bytes = os.path.getsize(PNG)
tyre_mean = tstats[[t[3] for t in tstats].index("Tyre_FL")][0]

if os.path.exists(GLB):
    glb_bytes = os.path.getsize(GLB)
    glb_sha = hashlib.sha256(open(GLB, "rb").read()).hexdigest()
else:
    glb_bytes, glb_sha = 0, "PENDING"
blend_bytes = os.path.getsize(BLEND) if os.path.exists(BLEND) else 0
maxdisp, clamped, grounded = 0.0, 0, 0
if os.path.exists(BUILD_LOG):
    m = re.search(r"INK src_verts=\d+ src_tris=\d+ -> verts=\d+ tris=\d+ maxdisp=([0-9.]+) clamped=(\d+) grounded=(\d+) dropped_inner=(\d+)",
                  open(BUILD_LOG, encoding="utf-8").read())
    if m:
        maxdisp, clamped, grounded = float(m.group(1)), int(m.group(2)), int(m.group(3))

text = """# suv

- **Ref:** Drive Refs `roger-suv-ref-sheet.jpg` (parent folder `1pbUri2_u2Q5wxWEZjxGklvCPQb1ky965`), five views: front, side-L, rear, rear 3/4, front 3/4; built model checked against all five views. **Id:** `suv` (`MODEL_IDS.playerVehicles.suv = 'suv'`; parked/traffic `suv` slot, old `luxury` slot also uses `suv`). **File:** `models/suv/suv.glb` (replaces the old 12-material build).
- **One line:** Faded sage-green boxy 4-door SUV to the sheet: long square cabin, flat roof with full-length dark roof rack carrying 2 tan cargo bags + 2 blue jerry cans, 23.1° raked windshield, dark bull bar, horizontal-slat grille, round-square headlights, small bumper-corner signals, 2 doors/side with shut lines, 3 side windows/side, black handles, dull-steel 5-spoke wheels, black rectangular arch trim, dark side steps, dark window frames, mirrors, flat tailgate with mounted 5-spoke spare tyre and tailgate handle, tall corner tail lights below the rear window, blank plates, rust/primer chips at arch lips and sill, no lettering.
- **Class:** car
- **Ink thickness:** 0.014 m
- **Size (W × D × H):** 2.05 × 5.20 × 1.90 m
- **Bounds (x, y, z):** x -1.025..1.025, y 0.00..1.90, z -2.60..2.60 m
- **Collision box:** x -1.025..1.025, y 0.00..1.90, z -2.60..2.60 m
- **Waiver:** Vehicle game-hook waiver (`models/STYLE_BLENDER.md`, 2026-12-19): 4 materials (`ink`, `mat_suv`, `mat_suv_glass`, `mat_suv_taillight`) and 8 draws (`Suv_ink` 1, `Suv_Paint` 1, `Suv_Glass` 1, `Suv_TailLight` 1, `wheel_FL/FR/RL/RR` 4 meshes). Non-hook vehicles stay 2 materials / 3 draws; this waiver is limited to drivable cars/taxis/cruisers/SUVs/pickups that the game animates and lights.

## Ref comparison (Drive Refs, checked before building)

Drive file `roger-suv-ref-sheet.jpg` shows the SUV in five views: front, side-L, rear, rear 3/4 and front 3/4.

- **Front:** flat grille with 5 horizontal dark bars, round-square headlights with an amber outer corner strip, dark bull bar across the bumper with two uprights crossing the grille and a top bar, small square amber turn signals in the bumper corners, blank front plate; roof rack with 2 tan bags visible over the cab.
- **Side-L:** long square 4-door cabin with 3 side windows (front door, rear door, small rear quarter), 2 doors per side with visible shut lines, black handles, small mirror on each front door, black rectangular wheel-arch trim, rocker/side step under the doors, steel 5-spoke wheels, faded sage paint with primer/rust chips at arch lips and sill, roof rack with tan bags + blue jerry cans.
- **Rear:** flat tailgate with a tall rear window (about 0.50 m) and a tailgate handle above the left plate, a mounted 5-spoke spare tyre (offset to the right, overlapping the lower-right of the rear window), rear plate on the left, tall corner tail lights below the window (amber upper lens, red lower lens), small bumper with tow point, roof rack cargo (tan bag + blue jerry cans).
- **Rear 3/4 / front 3/4:** boxy sage-green volume, full-length roof rack with 2 tan cargo bags and 2 blue jerry cans, black arches, steel wheels, bull bar and horizontal grille, muted palette.
- **Sheet chrome:** the `ROGERSVILLE RQ` front plate lettering is dropped per the no-lettering rule; sheet paint swatches/styling marks are not geometry.

Model match: sage body tiles use `{SAGE}` base / `{SAGE_LT}` light / `{SAGE_DK}` dark (tile mean {sage_min:.1f}-{sage_max:.1f}); hood, fascia, roof and tailgate bars share the same 3 sage bands. Worn steel `{STEEL}` / `{STEEL_LT}` / `{STEEL_DK}` is only on the bumpers; the spare rim and wheel rims use dull steel `{STEEL_DK}` / `{STEEL}` / `{STEEL_LT}` (5 dark-dish radial spokes, small highlights); dark rubber `{RUBBER}` / `{RUBBER_LT}` / `{RUBBER_DK}` is on the bull bar, roof rack, side steps, black arch trim, window pillars/frames, handles, mudflaps and tyres (tyre mean {tyre_mean:.1f}, darkest tile `{worst[3]}` mean {worst[0]:.1f}); mirrors and grille bars use dark trim `{TRIM}` / `{TRIM_LT}` / `{TRIM_DK}`; glass is muted grey-green `{GLASS}` with lighter/darker bands; tail lights are amber/ochre `{OCHRE}` upper and brick `{BRICK}` lower (sheet order); signals are ochre `{OCHRE}`; grille `{GRILLE}`; plates are `{PLATE}` with a 2 px border and two bolt dots only; cargo bags are tan `{CARGO}` with darker straps; jerry cans are muted blue `{BLUE}` with cap and handle; primer `#8C8578` and rust `#9A5636` hard-edged chips sit at the arch lips, sill, door bottoms, hood and tailgate (no full-width rust band). Tile template: 3 flat horizontal value bands per tile, no diagonal wedges, no per-tile ink frames, no lettering/hatching/blobs/cracks/smear/`_filler`. Raised geometry carries the form: chamfered hood/fascia/roof, 8 dark pillars + 2 belt trims forming real window openings, 6 raised door seam strips, 4 handles, 2 mirrors on arms, 2 dark side steps, horizontal-slat grille with 5 bars, 2 round-square headlights with an amber outer corner strip, 2 detail turn signals, dark rubber bull bar (bar + 2 uprights at x ±0.30 + top bar at y 0.97..1.05, clear of grille slat 5 so all 5 bars read), 4-part tailgate frame around the tall rear window, tailgate handle, 2 tall corner tail light prisms (amber upper, red lower), rear spare tyre (z 2.47..2.59) + 5-spoke dull-steel rim (z 2.56..2.60) + mount, 2 blank plates, 4 black rectangular arch trim sets (top bar + 2 legs each), 4 axle mounts, 4 mudflaps, 4 dull-steel 5-spoke rims, 4 tyres, dark roof rack (2 rails, 4 cross bars, 4 legs), 2 cargo bags and 2 blue jerry cans. `Turn_Signal_L/R` are the 2 detail parts (0.03 m thick, max dimension <= 0.20 m); all other hull rows have min dimension >= 0.032 m. The 8 glass panes are separate real panes outside the hull.

## Size, grid, origin

- W × D × H: 2.05 × 5.20 × 1.90 m (header = part-table bounds = collision box = Done-when bounds).
- Height **1.90 m** to the roof rack cargo top; width **2.05 m** across the mirrors; depth **5.20 m** from the front bull bar/plate z -2.60 to the rear spare rim z 2.60. Sheet length is about 4.6 m; the game contract 5.20 × 2.05 × 1.90 m is kept.
- Origin: ground centre, front -Z (+Y up; Blender front +Y). Root node `Suv_Root` at scale 1, rotation 0. No road grid footprint (vehicle). Table positions are model-space rest metres.
- **Nodes (9):** `Suv_Root` (only empty), child meshes `Suv_Paint`, `Suv_ink`, `Suv_Glass`, `Suv_TailLight`, `wheel_FL`, `wheel_FR`, `wheel_RL`, `wheel_RR`. **4 materials / 8 draws:** `Suv_ink` (`ink`), `Suv_Paint` (`mat_suv`), `Suv_Glass` (`mat_suv_glass`), `Suv_TailLight` (`mat_suv_taillight`) and 4 wheel meshes (`mat_suv`), 1 draw each. Glass and tail lights are real separate meshes so `web/game.js` clears the glass for the seated driver and lights the tail lights for brake glow. The 4 wheels are real meshes named `wheel_FL/FR/RL/RR` attached at the hub origins: `wheel_FL` (-0.85, 0.38, -1.70), `wheel_FR` (0.85, 0.38, -1.70), `wheel_RL` (-0.85, 0.38, 1.70), `wheel_RR` (0.85, 0.38, 1.70); wheel radius 0.38 m (Ø0.76), track 1.70 m, wheelbase 3.40 m. Wheel node origins are the hub centres; tyre and rim vertices are local to the hub so `addGlbWheel` spins and steers them. Wheel parts are not in the ink hull; a dark comic ink ring is painted in the tyre tile and five spoke wedges in the rim tile. There are no wheel empties.
- **Rider seat fit (hard-coded in `web/game.js`):** `GLB_RIDER_OFFSET.suv = [-0.38, 0.28, -0.93]` (driver hip point x -0.38, y 0.78, z -0.93; seat cushion top about y 0.76 m at z -0.93, left-hand drive). **Headroom (live probe, posed cap):** the posed cap centre is at (-0.404, 1.601, -1.049) and the posed cap bbox is x -0.535..-0.288, y 1.548..1.665, z -1.225..-0.908 (0.118 m tall, top y 1.665); the roof underside is y 1.64, so the cap centre is 0.039 m below the roof underside and the cap top sits 0.025 m into the roof slab (hidden above the 1.64 m glass line, roof paint top y 1.70); windshield and side glass tops are y 1.64 and the rear window top is y 1.60, and the cap sees glass first from the front, side and rear. **Windshield clearance (live probe rule `minGap >= 0.10`):** the windshield is 23.1° raked (0.26 m over 0.61 m, zf_bottom -1.62, zf_top -1.36, thick 0.05); the cap centre is 0.327 m behind the windshield front face along z (0.301 m perpendicular to the plane; 0.323-0.327 / 0.297-0.301 across the four pins) and the cap front (z -1.225, y 1.571) clears the windshield back face by 0.1149 m (0.1149-0.122 across the four pins; at cap centre y 1.601 the back face is z -1.3266). No seat geometry is built because it would sit inside the closed body shell.
- Long square cabin layout: lower body 1.60 m wide (`x ±0.80`); pillars and side glass reach x ±0.835; A-pillars are raked slabs x ±0.68..0.887 (outer face 3.2 cm proud of the glass at ±0.855, so the dark pillar reads in front of the glass in the side silhouette; inner edge meets the windshield edge); the front side panes (`Glass_Front_L/R`) are raked to follow the A-pillar back face (front edge z -1.516 at y 1.04 to z -1.26 at y 1.64, vertical rear edge z -0.302), so there is no glass tab ahead of the pillar and the pane top tucks under the roof (roof front z -1.36); roof 1.64 m wide (z -1.36..2.36, widest ring in the 4 mm gap between front and rear-door panes so no roof ink vertex enters a pane AABB); black arch trim reaches x ±0.93; mirrors reach x ±1.025 at z -1.42; bumpers 1.86 m wide; roof top y 1.70 with rack rails at y 1.76 (top 1.79) and cargo top y 1.90. Cabin front: windshield z -1.62 bottom / -1.36 top (23.1° rake), cowl at z -1.53, hood z -2.38..-1.46, front side panes z -1.516..-1.26 front edge.

## Parts (painted meshes: Suv_Paint, Suv_Glass, Suv_TailLight, wheel_FL/FR/RL/RR; one atlas; hull rule in Ink)

{ROWS}

## Ink (all hulled parts, class thickness 0.014 m)

- **Ink mesh:** `Suv_ink`
- Solidify 0.014 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Ink thickness from the `models/STYLE_BLENDER.md` Vehicles row (0.014 m). Displacement is clamped to 2.5 × 0.014 = 0.035 m ({clamped} clamped) and ink vertices sourced at or above ground are clamped to y >= 0 ({grounded} grounded); measured max displacement {maxdisp:.4f} m. Inner faces are deleted after Solidify; output has {ink_tris} tris (same as the {n_hull} hull rows).
- **Hull manifest:** {HULL_MANIFEST}
- The 8 wheel rows (`Tyre_FL/FR/RL/RR`, `Rim_FL/FR/RL/RR`) are separate spinning wheel meshes and the {n_glass} glass rows (`Windshield`, `Glass_Front_L/R`, `Glass_RearDoor_L/R`, `Glass_Quarter_L/R`, `Glass_Rear`) are `Suv_Glass` panes; both carry **no ink hull** (`Hull` column `wheel` / `glass`), so no ink box covers any window. The tailgate is four hull frame parts (`Tailgate_Lower`, `Tailgate_Top`, `Tailgate_L`, `Tailgate_R`) around a real 1.30 × 0.50 m rear window opening (x ±0.65, y 1.10..1.60); `Glass_Rear` sits in that opening at z 2.40..2.44 (0.04 m thick, flush with the tailgate frame rear face), so the pane reads as a window from the back and there is no solid panel behind it. Side windows are real openings between the pillars and belt trim, with the 6 side panes at x ±0.815..0.855. Each glass row matches exactly one welded GLB glass pane (AABB ±0.03 m, equal Tris, 1:1). They are excluded from the {ink_tris} ink triangles.
- Hull rule: every `hull` row has min dimension >= 0.032 m (2 × 0.014 m ink + 0.004 m painted core). `detail` rows are only sub-threshold small parts (max dimension <= 0.20 m) left as painted detail on their carrier.
- Ink material `ink`: base `#2A1C14`, roughness 1.0, metallic 0, specular 0, emission 0, alpha 1, backface culling ON, unused UV `HullPart` collapsed to (0, 0), no `COLOR_0`; one merged shell over the {n_hull} hull parts ({ink_tris} tris).
- Painted meshes: `Suv_Paint` {t_paint} parts / {t_paint_tris} tris (`mat_suv`); `Suv_Glass` {t_glass} parts / {t_glass_tris} tris (`mat_suv_glass`); `Suv_TailLight` {t_tail} parts / {t_tail_tris} tris (`mat_suv_taillight`); `wheel_FL/FR/RL/RR` 2 parts / {t_wheel_tris} tris each (`mat_suv`). Total paint triangles {paint_tris}. All share one 1024 px sRGB atlas (`models/suv/suv-paint.png`, {atlas_bytes} bytes, {n_tiles} square tiles, used height {used_h} px, 3 clean horizontal value bands per tile, crisp seams/hardware/rust chips, no diagonal wedges, no per-tile ink frames, no lettering/hatching/blobs/cracks/smear/`_filler`). Vertex colour `Col` (Byte Color, Face Corner) is set on every painted mesh from the face normal: light (1.00, 1.00, 1.00) for d >= 0.20, mid (0.80, 0.75, 0.68) for -0.25 <= d < 0.20, dark (0.56, 0.46, 0.38) for d < -0.25, d = dot(face normal, normalize(0.4, 0.5, 0.75)) (3 steps on the body and wheel meshes; glass and tail light panes fall in 2 of the 3 bands).
- Atlas luma: saved PNG PIL `convert("L")` min {pil_min} (floor 44+), Rec.709 min {rec_min:.2f} (floor 40+), whole-atlas mean Rec.709 {atlas_mean:.2f} (target 105-115; PIL `convert("L")` mean {pil_mean:.2f}), pixels 80-160 {sh_mid:.1%} (target >= 60%), < 80 {sh_dark:.1%} (target <= 20%), > 160 {sh_bright:.1%} (target <= 12%). Darkest tile `{worst[3]}` mean {worst[0]:.1f} (target >= 85), p10 {worst[1]:.1f} / p90 {worst[2]:.1f}; sage tiles mean {sage_min:.1f}-{sage_max:.1f} (target 110-122). No near-black pixels.
- Painted materials `mat_suv`, `mat_suv_glass`, `mat_suv_taillight`: one base-colour atlas only, roughness 0.95, metallic 0, Specular IOR Level 0.10 (GLB `KHR_materials_specular` specularFactor 0.2), backface culling ON (single-sided), no normal/roughness/metallic maps, alpha 1.0. Material names include `glass` and `taillight` for the game hooks; `mat_suv_glass` is opaque in the GLB and the committed game sets its opacity to 0.55 for SUV in `web/game.js` at load (see Sheet traps for the brief conflict).

## Collision and use

- Collision box: x -1.025..1.025, y 0.00..1.90, z -2.60..2.60 m — matches Bounds and part-table AABB.
- Game collision: no mesh-derived collider for player rides; the rig uses the SUV box/capsule footprint (2.05 × 5.20 m, height 1.90 m) and a single ground contact. Nothing invisible beyond the bumpers/spare.
- Player use: drivable SUV (`suv` type, `trail` parked/traffic slot; old `luxury` slot uses `suv`). Game hooks work with the merged game without a web PR: `mat_suv_glass` matches `glass` (seated driver visible through tinted glazing), `mat_suv_taillight` matches `taillight` (brake light glow feeds `brakeLightMats`), and `wheel_FL/FR/RL/RR` are real mesh children at the hub origins (spin and steer). The model uses the vehicle hook waiver (4 materials / 8 draws); non-hook vehicles remain 2 materials / 3 draws. No game code is edited in this PR; local `web/game.js` and `web/weapons.js` edits stay uncommitted.

## Sheet traps

- Sheet length ≈ 4.6 m, width 1.85 m, height 1.8 m including rack contradicts the game SUV contract 5.20 × 2.05 × 1.90 m; the game contract is kept. Front bull bar/plate reaches z -2.60 and the rear spare rim z 2.60; mirrors reach x ±1.025; cargo top reaches y 1.90.
- \\"ROGERSVILLE RQ\\" front plate text is omitted: no lettering allowed; both plates carry only a 2 px border and two corner bolt dots. Plate text is a code job later; the model keeps both plates blank.
- Sheet paint swatches, hatching and styling marks are sheet chrome, not geometry; rust/primer chips are clean hard-edged paint patches on arch lips, sill, door bottoms, hood and tailgate tiles (no full-width rust band).
- The brief wording says key 4 and glass opacity 0.38; the committed game actually maps key 4 → pickup and key 5 → `suv` (`web/game.js` `if (e.key === '5') setVeh('suv')`) and sets SUV glass opacity to 0.55 (`g.opacity = cat === 'suv' ? 0.55 : 0.38`). The real-game probe therefore uses key 5 and records the actual 0.55 opacity; no game code is changed here.
- Rear window must not be buried in a solid tailgate: the tailgate is four separate hull bars (`Tailgate_Lower/Top/L/R`) around the real 1.30 × 0.50 m opening (y 1.10..1.60), with `Glass_Rear` (1.30 × 0.50, 0.04 m thick) at z 2.40..2.44 flush with the frame rear face; the spare tyre (z 2.47..2.59, still overlapping the lower-right of the window from the rear view) sits to the right and clears the pane slab by 0.016 m in z (no spare ink inside the pane AABB). Side glass panes sit between pillars and belt trim, outside the ink hull; no solid panel is placed behind any pane.
- Glass panes (`Windshield`, 6 side panes, `Glass_Rear`) are `Suv_Glass` rows excluded from the ink hull; each matches exactly one welded GLB pane 1:1 in AABB (±0.03 m) and Tris (Windshield 12, each side pane 24, rear 24; total 180 tris).
- Tail light prisms are 0.06 m thick hull rows (above the 0.032 m hull minimum); wheel geometry is not in the ink hull (it spins) and the dark ring/spokes are painted in the tyre/rim tiles. The old wheel empties and old fused 12-material build are removed.
- The two bumper-corner turn signals are the only detail rows (0.03 m thick, max dimension 0.10 m); all other parts are hull, glass or wheel rows.
- No interior seats: they would be hidden geometry inside the closed shell and fail the hidden-part check; the hip-point fit only needs the cab volume.

## Done when

- [ ] Bounds: x -1.025..1.025, y 0.00..1.90, z -2.60..2.60 m
- [ ] Collision box matches Bounds: x -1.025..1.025, y 0.00..1.90, z -2.60..2.60 m
- [ ] Budget: paint tris {paint_tris} / cap 6000; ink tris {ink_tris}; total {total_tris} / cap 12000; draws 8 / max 8; materials 4 / max 4; atlas 1024 px; GLB < 1536 KB
- [ ] Hull manifest: {n_hull} hull, {n_detail} detail, {n_glass} glass parts ({n_rows} rows) (see Ink; 8 wheel rows have no hull)
- [ ] Nodes (9): `Suv_Root`, `Suv_Paint`, `Suv_ink`, `Suv_Glass`, `Suv_TailLight`, `wheel_FL`, `wheel_FR`, `wheel_RL`, `wheel_RR`; front -Z; all child nodes are meshes; wheel meshes at (-0.85, 0.38, -1.70), (0.85, 0.38, -1.70), (-0.85, 0.38, 1.70), (0.85, 0.38, 1.70), wheel radius 0.38 m; 4 materials / 8 draws (vehicle hook waiver: `mat_suv_glass` has `glass`, `mat_suv_taillight` has `taillight`; wheels use `mat_suv`).
- [ ] GLB plain, embedded texture, no Draco/meshopt; `models/_lib/audit_model.py` class car passes 11/11 (R01-R11, R09 via scene `audit_vehicle_hook_waiver=vehicle-hooks-v1`); `tools/check_model_spec.py models/specs/suv.md` PASS; `models/suv/build/precheck_layout.py` PRECHECK_OK.
- [ ] Atlas luma: saved PNG PIL `convert("L")` min {pil_min} >= 44, Rec.709 min {rec_min:.2f} >= 40, whole-atlas mean Rec.709 {atlas_mean:.2f} (PIL `L` mean {pil_mean:.2f}), 80-160 share {sh_mid:.1%}, <80 share {sh_dark:.1%}, >160 share {sh_bright:.1%} (darkest tile `{worst[3]}` {worst[0]:.1f} / p10 {worst[1]:.1f} / p90 {worst[2]:.1f}; sage tiles {sage_min:.1f}-{sage_max:.1f}); clean 3 bands; no near-black/lettering/hatching/blobs/cracks/smear/`_filler`.
- [ ] Ink hull `#2A1C14` 0.014 m, roughness 1.0, specular 0, single-sided, no `COLOR_0`, UVs zeroed; painted materials roughness 0.95, Specular IOR Level 0.10 -> GLB `KHR_materials_specular` specularFactor 0.2, doubleSided false, `Col` vertex colour + `TEXCOORD_0`; glass material name includes `glass`, tail light material name includes `taillight`.
- [ ] Renders in `renders/suv/`: `suv_final_{{front,back,side,three_quarter,night_front}}.png`, probe shots `suv_glass_{{front,side,side_sun,rear}}_390x844.png` (side_sun = sunlit side, whole SUV in frame), day lineup `suv_final_in_set_lineup_day_390x844.png` (suv beside pickup and sedan), probe script/log `suv_glass_probe.py` + `suv_glass_probe.log`; built live in the open Blender 5.3.1 window on Air12_Lite (MCP, default `Scene` kept) and new scene `Suv` added.
- [ ] Real-game proof (`renders/suv/suv_glass_probe.log`): real `index.html` + `web/game.js`, 390x844 play mode, load screen dismissed (`web/load_screen.js`), key 5 -> `suv` (actual committed mapping; brief said key 4), glass opacity 0.55 (actual committed SUV value; brief said 0.38), fetched GLB URL + byte length + SHA-256 of the fetched bytes, GLB SHA recorded, 0 errors; driver visible through windshield, side windows and rear window; capped driver head glass-first from front, side and rear; cap-to-windshield check from the live mesh: cap centre >= 0.10 m behind the windshield front face (perp) and cap front >= 0.10 m clear of the back face (`minGap >= 0.10`), with the posed cap bounding box and top y logged; backface-culled pane-centre clear/ink counts per pin, 0 ink-before-glass to rider centres and a no-glass-hit count per rider mesh.
- [ ] GLB {glb_bytes} bytes, SHA-256 `{glb_sha}`; editable source `models/suv/suv.blend` ({blend_bytes} bytes, packed atlas, {n_rows} separate parts + ink + root, no wheel empties); builder scripts in `models/suv/build/`.
- [ ] Local `web/game.js` and `web/weapons.js` edits stay uncommitted; other models untouched.

""".format(
    ROWS=rows_md,
    n_tiles=len(L.PARTS),
    paint_tris=paint_tris, ink_tris=ink_tris, total_tris=total_tris,
    n_hull=len(hull_names), n_detail=len(detail_names), n_glass=len(glass_names), n_rows=len(L.PARTS),
    HULL_MANIFEST=("%d hull, %d detail parts (%d rows). Hull: %s. Detail: %s." % (
        len(hull_names), len(detail_names), len(L.PARTS),
        ", ".join(hull_names), ", ".join(detail_names))),
    t_paint=len(L.MESH_GROUPS["Paint"]), t_paint_tris=mesh_tris("Paint"),
    t_glass=len(L.MESH_GROUPS["Glass"]), t_glass_tris=mesh_tris("Glass"),
    t_tail=len(L.MESH_GROUPS["TailLight"]), t_tail_tris=mesh_tris("TailLight"),
    t_wheel_tris=mesh_tris("wheel_FL"),
    SAGE=L.SAGE, SAGE_LT=L.SAGE_LT, SAGE_DK=L.SAGE_DK,
    STEEL=L.STEEL, STEEL_LT=L.STEEL_LT, STEEL_DK=L.STEEL_DK,
    TRIM=L.TRIM, TRIM_LT=L.TRIM_LT, TRIM_DK=L.TRIM_DK,
    RUBBER=L.RUBBER, RUBBER_LT=L.RUBBER_LT, RUBBER_DK=L.RUBBER_DK,
    GLASS=L.GLASS, BRICK=L.BRICK, OCHRE=L.OCHRE, GRILLE=L.GRILLE,
    PLATE=L.PLATE, CARGO=L.CARGO, BLUE=L.BLUE,
    atlas_bytes=atlas_bytes, used_h=L.ATLAS_USED_H,
    pil_min=pil_min, rec_min=rec_min, atlas_mean=atlas_mean, pil_mean=pil_mean,
    sh_mid=sh_mid, sh_dark=sh_dark, sh_bright=sh_bright,
    worst=worst, sage_min=min(t[0] for t in sage), sage_max=max(t[0] for t in sage),
    tyre_mean=tyre_mean,
    maxdisp=maxdisp, clamped=clamped, grounded=grounded,
    glb_bytes=glb_bytes, glb_sha=glb_sha, blend_bytes=blend_bytes)

with open(OUT, "w", encoding="utf-8", newline="\n") as fh:
    fh.write(text)
print("wrote", OUT, len(text), "bytes", len(text.splitlines()), "lines")
