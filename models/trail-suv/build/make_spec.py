"""Generate models/specs/trail-suv.md from layout.py + current artifacts/evidence."""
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

OUT = os.path.join(REPO, "models", "specs", "trail-suv.md")
PNG = os.path.join(REPO, "models", "trail-suv", "trail-suv-paint.png")
GLB = os.path.join(REPO, "models", "trail-suv", "trail-suv.glb")
BLEND = os.path.join(REPO, "models", "trail-suv", "trail-suv.blend")
BUILD_LOG = os.path.join(HERE, "build.log")

SHAPE = {
    "body": "lower body shell, bevelled rrect prism with painted door seams + crease",
    "hood": "hood panel, chamfered",
    "fascia": "front fascia, chamfered",
    "wing": "front wing top rail beside the hood",
    "cowl": "cowl panel",
    "roof": "flat cream hardtop roof, rounded long plan, chamfered",
    "pillar": "dark window pillar / frame post / header bar",
    "belt_trim": "thin side belt trim strip",
    "door_seam": "raised door shut line strip",
    "handle": "black door / tailgate handle",
    "mirror": "rectangular mirror housing",
    "mirror_arm": "mirror arm",
    "fuel_cap": "round fuel filler cap",
    "snorkel": "left A-pillar snorkel pipe / base",
    "snorkel_head": "snorkel head",
    "bumper": "weathered steel bumper beam",
    "grille_h": "6-slat dark grille panel, chamfered",
    "grille_slat": "horizontal dark grille bar",
    "headlight": "round cream headlight in dark bezel",
    "turn": "amber turn signal lens",
    "plate": "blank plate, 2 px border + 2 bolt dots",
    "panel": "olive quarter panel / corner outer panel",
    "tailgate": "tailgate frame bar around rear window opening",
    "tail_light": "tail light prism, amber upper + red lower",
    "spare_tyre": "rear-mounted spare tyre, 16-sided ring",
    "spare_rim": "rear spare khaki 5-slot steel rim, 16-sided",
    "axle": "axle carrier / spare mount, octagonal",
    "tow": "rear tow point, box",
    "rack": "dark roof rack basket rail / cross bar / leg",
    "cargo_roll": "dark striped roll bag, chamfered",
    "jerrycan": "rust-red jerry can, chamfered with cap + handle",
    "arch_trim": "squared dark wheel-arch flare bar",
    "mudflap": "mudflap",
    "tyre": "tyre, 36-segment ring, dark ink ring in tile",
    "rim": "khaki 5-slot steel wheel rim, 16-sided",
    "glass": "raked windshield pane (Glass mesh)",
    "glass_side": "side window pane (Glass mesh)",
    "glass_rear": "rear window / corner pane in the frame opening (Glass mesh)",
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
assert paint_tris == 3932 and ink_tris == 2184, (paint_tris, ink_tris)
assert len(hull_names) == 101 and len(detail_names) == 4 and len(glass_names) == 8 and len(wheel_names) == 8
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
olive = [t for t in tstats if t[4] in ("body", "wing", "panel", "tailgate", "fascia", "hood")]
atlas_bytes = os.path.getsize(PNG)
tyre_mean = tstats[[t[3] for t in tstats].index("Tyre_FL")][0]
roof_t = tstats[[t[3] for t in tstats].index("Roof")][0]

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

text = """# trail-suv

- **Ref:** Drive Refs `roger-trail-suv-ref-sheet.jpg` (Drive file id `1A143P7qB1kEyLNIOpAYZEXrS5ZJmgtga`, local copy `models/trail-suv/roger-trail-suv-ref-sheet.jpg`), five views: front, side-L, rear, side-R, front 3/4; built model checked against all five views. **Id:** `trail-suv` (game key `trail`, `model_pack.js` `trail: 'trail-suv'`, play key Shift+Digit4). **File:** `models/trail-suv/trail-suv.glb` (replaces the old 13-material 226-mesh build).
- **One line:** Faded olive-green Defender-style 4x4 station wagon to the sheet: tall boxy cabin with a cream hardtop roof, dark basket roof rack over the rear 2/3 carrying 2 rust-red jerry cans (front-right) and a dark striped roll bag (rear), 13.6° raked windshield with the front side panes raked to match, A-pillars outboard of the side panes, left A-pillar snorkel, 6-slat dark grille, round cream headlights in dark rounded bezels with small amber indicators, weathered steel bumpers, squared dark arch flares, khaki 5-slot steel wheels on large tyres, 2 doors/side with shut lines, black handles, round fuel cap, mudflaps, rear door window with 2 tall narrow corner windows in a 4-bar frame, big rear spare (khaki 5-slot rim) offset 8 cm right of centre, small amber-over-red corner tail light prisms, rear indicators, blank plates, rust/primer chips, no lettering.
- **Class:** car
- **Ink thickness:** 0.014 m
- **Size (W × D × H):** 2.05 × 5.20 × 2.32 m
- **Bounds (x, y, z):** x -1.025..1.025, y 0.00..2.32, z -2.60..2.60 m
- **Collision box:** x -1.025..1.025, y 0.00..2.32, z -2.60..2.60 m
- **Waiver:** Vehicle game-hook waiver (`models/STYLE_BLENDER.md`, 2026-12-19): 4 materials (`ink`, `mat_trail-suv`, `mat_trail-suv_glass`, `mat_trail-suv_taillight`) and 8 draws (`TrailSuv_ink` 1, `TrailSuv_Paint` 1, `TrailSuv_Glass` 1, `TrailSuv_TailLight` 1, `wheel_FL/FR/RL/RR` 4 meshes). Non-hook vehicles stay 2 materials / 3 draws; this waiver is limited to drivable cars/taxis/cruisers/SUVs/pickups that the game animates and lights.

## Ref comparison (Drive Refs, checked before building)

Drive file `roger-trail-suv-ref-sheet.jpg` shows the trail-suv in five views: panel 1 front, panel 2 side-L, panel 3 rear, panel 4 side-R and panel 5 front 3/4.

- **Front:** flat olive face with a 6-slat dark grille between two round cream headlights in dark rounded bezels (small amber indicator dot under each lamp), weathered steel bumper with amber corner signals and a blank plate, left A-pillar snorkel rising past the windshield to roof height, cream roof band above the windshield, roof rack with 2 rust-red jerry cans and the dark roll bag visible over the cabin.
- **Side-L / side-R (panels 2 and 4):** tall boxy 4-door station-wagon cabin, long side glazing split into front door window, long sliding rear window and a tall narrow rear corner window; 3 shut lines with black handles, small mirrors on arms, round fuel cap behind the rear door; squared dark arch flares over 4 large tyres on khaki 5-slot steel wheels, mudflaps behind each wheel; faded olive paint with rust/primer chips at the sill, arch lips and door bottoms; cream hardtop roof with the dark basket rack over the rear 2/3, roll bag on the rear, snorkel on the A-pillar, spare tyre on the tailgate.
- **Rear:** 4-bar tailgate frame around the rear door window (about 0.66 m tall) with a tall narrow corner window each side, big spare tyre mounted on the tailgate a little right of centre (covering the lower window), khaki 5-slot spare rim, small vertical amber-over-red tail light prisms low on each corner, rear indicators in the bumper, blank rear plate, tow point, roof rack cargo (roll bag + red cans).
- **Front 3/4:** round headlights, 6-slat grille, snorkel on the left A-pillar, cream roof with dark rack and red cans, flat olive hood with a raised centre crease, steel bumper, khaki wheels; boxy Defender-like proportions.
- **Sheet chrome:** the front plate lettering is dropped per the no-lettering rule; sheet paint swatches/styling marks are not geometry. The spare sits at the sheet's centre position in the drawing; it is shifted 8 cm right (x +0.08) so the driver sees the rear window clear from the left of centre (see Sheet traps).

Model match: olive body tiles use `{OLIVE}` base / `{OLIVE_LT}` light / `{OLIVE_DK}` dark (tile mean {olive_min:.1f}-{olive_max:.1f}); hood, fascia, wings, quarter panels and tailgate bars share the same 3 olive bands. Cream hardtop `{CREAM}` uses cream_lt `D6CFB8` / base `C4BDA6` / cream_dk `A69E8A` (roof tile mean {roof_mean:.1f}, brightest tile); weathered steel `{STEEL}` / `{STEEL_LT}` / `{STEEL_DK}` is only on the bumpers; khaki rims and the spare use `{RIMK}` (5 dark slots, small highlights); dark rubber `{RUBBER}` / `{RUBBER_LT}` / `{RUBBER_DK}` is on the pillars, headers, belt trims, handles, snorkel, rack, arches, mudflaps, fuel cap and tyres (tyre mean {tyre_mean:.1f}, darkest tile `{worst[3]}` mean {worst[0]:.1f}); mirrors and grille slats use dark trim `{TRIM}` / `{TRIM_LT}` / `{TRIM_DK}`; glass is muted grey-green `{GLASS}` with lighter/darker bands; tail light prisms are ochre `{OCHRE}` upper and brick `{BRICK}` lower; front/rear signals are ochre `{OCHRE}`; grille `{GRILLE}`; plates are `{PLATE}` with a 2 px border and two bolt dots only; roll bag is dark olive-brown `{CARGO}` with darker straps; jerry cans are rust red `{REDCAN}` with cap and handle; primer `#8C8578` and rust `#9A5636` hard-edged chips sit at the arch lips, sill, door bottoms, hood and tailgate (no full-width rust band). Tile template: 3 flat horizontal value bands per tile, no diagonal wedges, no per-tile ink frames, no lettering/hatching/blobs/cracks/smear/`_filler`. Raised geometry carries the form: chamfered hood/fascia/roof, 6 dark pillars + 2 belt trims + 2 window headers forming real window openings, 6 raised door seam strips, 4 door handles + tailgate handle, 2 mirrors on arms, left A-pillar snorkel (pipe + head + base), 6-slat dark grille with 6 bars, 2 round headlights in dark bezels, 2 detail front turn signals + 2 detail rear signals, steel bumpers front/rear, 4-bar tailgate frame around the tall rear window, 2 corner outer panels + 2 corner posts + 2 corner headers around the 2 narrow rear corner windows, 2 tail light prisms (ochre upper, red lower), rear spare tyre (z 2.45..2.56) + khaki spare rim (z 2.56..2.60) + mount, 2 blank plates, 4 squared arch flare sets (top bar + 2 legs each), 4 axle mounts, 4 mudflaps, 4 khaki 5-slot rims, 4 tyres, dark roof rack basket (2 rails, 4 cross bars, 4 legs), 1 roll bag and 2 red jerry cans. `Turn_Signal_L/R` and `Rear_Signal_L/R` are the 4 detail parts (0.03 m thick, max dimension <= 0.20 m); all other hull rows have min dimension >= 0.032 m. The 8 glass panes are separate real panes outside the hull.

## Size, grid, origin

- W × D × H: 2.05 × 5.20 × 2.32 m (header = part-table bounds = collision box = Done-when bounds).
- Height **2.32 m** to the top of the jerry cans on the roof rack; width **2.05 m** across the mirrors; depth **5.20 m** from the front bumper/plate z -2.60 to the rear spare rim z 2.60. Sheet length is about 4.6 m; the game vehicle contract 5.20 × 2.05 m is kept, with height 2.32 m (roof rack cargo top; audit R07 contract height 2.28 m, +1.8% within the 10% tolerance).
- Origin: ground centre, front -Z (+Y up; Blender front +Y). Root node `TrailSuv_Root` at scale 1, rotation 0. No road grid footprint (vehicle). Table positions are model-space rest metres.
- **Nodes (9):** `TrailSuv_Root` (only empty), child meshes `TrailSuv_Paint`, `TrailSuv_ink`, `TrailSuv_Glass`, `TrailSuv_TailLight`, `wheel_FL`, `wheel_FR`, `wheel_RL`, `wheel_RR`. **4 materials / 8 draws:** `TrailSuv_ink` (`ink`), `TrailSuv_Paint` (`mat_trail-suv`), `TrailSuv_Glass` (`mat_trail-suv_glass`), `TrailSuv_TailLight` (`mat_trail-suv_taillight`) and 4 wheel meshes (`mat_trail-suv`), 1 draw each. Glass and tail lights are real separate meshes so `web/game.js` clears the glass for the seated driver and lights the tail lights for brake glow. The 4 wheels are real meshes named `wheel_FL/FR/RL/RR` attached at the hub origins: `wheel_FL` (-0.82, 0.40, -1.70), `wheel_FR` (0.82, 0.40, -1.70), `wheel_RL` (-0.82, 0.40, 1.30), `wheel_RR` (0.82, 0.40, 1.30); wheel radius 0.40 m (Ø0.80), track 1.64 m, wheelbase 3.00 m, front overhang 0.90 m, rear overhang 1.30 m. Wheel node origins are the hub centres; tyre and rim vertices are local to the hub so `addGlbWheel` spins and steers them. Wheel parts are not in the ink hull; a dark comic ink ring is painted in the tyre tile and 5 slot wedges in the rim tile. There are no wheel empties.
- **Rider seat fit:** the committed game rider offset for `trail` is `[-0.38, 0.28, -0.93]` (driver hip point x -0.38, y 0.78, z -0.93; left-hand drive; `CAT_OF.trail = 'suv'` so glass opacity is 0.55, as recorded by the real-game probe). The offset is unchanged: the model was re-laid around it. **Headroom:** the seated driver cap centre is at y 1.601 with the cap top at y 1.665; the roof underside is y 1.78, the windshield and front side pane tops are y 1.78 and 1.76 and the rear window top is y 1.76, so the cap centre clears the roof underside by 0.179 m (cap top clears it by 0.115 m) and sees glass first from the front, side and rear. **Windshield clearance:** the windshield is 13.6° raked (0.16 m over 0.66 m; front face zf_bottom -1.50, zf_top -1.34, back face -1.45 / -1.29, thick 0.05; pane y 1.12..1.78); the cap centre (probe: x -0.399, y 1.601, z -1.051) is 0.334 m behind the windshield front face along z (0.325 m perpendicular to the pane) and the cap front (z -1.225 at y 1.57) is 0.116 m clear of the back face (real-game probe log `renders/trail-suv/trail_suv_glass_probe.log`; probe rule `minGap >= 0.10`). No seat geometry is built because it would sit inside the closed body shell.
- Tall boxy cabin layout: lower body 1.72 m wide (`x ±0.86`); pillars, belt trim and headers reach x ±0.915; side panes sit at x ±0.855..0.895, so `Pillar_A`, `Pillar_B`, `Pillar_D` and the belt trim sit 2 cm outboard of the glass (0.07 m thick, x ±0.845..0.915 for the side bars). Roof 1.80 m wide, y 1.78..1.90, z -1.33..2.25 (12-sided rounded plan, rings at z -1.33 / 0.46 / 2.25; the middle ring at z 0.46 sits above the mid pane span) plus `Roof_Rear` rear header, x ±0.90, y 1.78..1.86, z 2.25..2.41. Squared arch flares reach x ±0.975; mirrors reach x ±1.025 at z -1.42..-1.34; bumpers 1.88 m wide; roof underside y 1.78 with rack legs at z 0.16 / 2.14, rails z 0.10..2.20 at y 1.94..2.02, roll bag z 1.00..2.10 top y 2.27, jerry cans z 0.12..0.48 top y 2.32. Cabin front: windshield front face z -1.50 bottom / -1.34 top (back face -1.45 / -1.29; 13.6° rake), cowl z -1.74..-1.54, hood z -2.36..-1.42, front wings z -2.36..-1.56, `Pillar_A` z -1.50..-1.22 (outer face x ±0.915, inner edge x ±0.72 meets the windshield edge), front side panes `Glass_Front_L/R` are `pane` prisms raked on the front edge (zf_bottom -1.38, zf_top -1.22, rear edge z -0.45, y 1.12..1.76, 24 tris each) matching the pillar back face. Side glazing: front pane z -1.38..-0.45, `Pillar_B` z -0.45..-0.35, mid pane z -0.35..2.01 (y 1.12..1.76), `Pillar_D` z 2.01..2.05, rear quarter `Quarter_Panel` z 2.05..2.30; axles at z -1.70 / +1.30.

## Parts (painted meshes: TrailSuv_Paint, TrailSuv_Glass, TrailSuv_TailLight, wheel_FL/FR/RL/RR; one atlas; hull rule in Ink)

{ROWS}

## Ink (all hulled parts, class thickness 0.014 m)

- **Ink mesh:** `TrailSuv_ink`
- Solidify 0.014 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Ink thickness from the `models/STYLE_BLENDER.md` Vehicles row (0.014 m). Displacement is clamped to 2.5 × 0.014 = 0.035 m ({clamped} clamped) and ink vertices sourced at or above ground are clamped to y >= 0 ({grounded} grounded); measured max displacement {maxdisp:.4f} m. Inner faces are deleted after Solidify; output has {ink_tris} tris (same as the {n_hull} hull rows).
- **Hull manifest:** {HULL_MANIFEST}
- The 8 wheel rows (`Tyre_FL/FR/RL/RR`, `Rim_FL/FR/RL/RR`) are separate spinning wheel meshes and the {n_glass} glass rows (`Windshield`, `Glass_Front_L/R`, `Glass_Mid_L/R`, `Glass_Corner_L/R`, `Glass_Rear`) are `TrailSuv_Glass` panes; both carry **no ink hull** (`Hull` column `wheel` / `glass`), so no ink box covers any window. The tailgate is four hull frame parts (`Tailgate_Lower`, `Tailgate_Top`, `Tailgate_L`, `Tailgate_R`) around a real 0.92 × 0.66 m rear window opening (x ±0.46, y 1.10..1.76); `Glass_Rear` sits in that opening at z 2.37..2.41 (0.04 m thick, flush with the tailgate frame rear face), so the pane reads as a window from the back and there is no solid panel behind it. Each rear corner window is a real opening between `Corner_Post`, `Corner_Outer`, `Corner_Header` and `Tailgate_Lower/Top` with `Glass_Corner_L/R` (0.17 × 0.62 m, y 1.10..1.72) at z 2.37..2.41. Side windows are real openings between the pillars, belt trim and window headers, with the 4 side panes at x ±0.855..0.895 (pillars 2 cm outboard, x ±0.845..0.915); the front panes are raked `pane` prisms that follow the A-pillar back face. Each glass row matches exactly one welded GLB glass pane (AABB ±0.03 m, equal Tris, 1:1: 12 + 24 + 24 + 24 + 24 + 24 + 24 + 24 = 180). They are excluded from the {ink_tris} ink triangles. The exported GLB is checked by `precheck_layout.py`: 0 ink vertices inside any pane AABB and glass 1:1 rows out of the hull.
- Hull rule: every `hull` row has min dimension >= 0.032 m (2 × 0.014 m ink + 0.004 m painted core). `detail` rows are only sub-threshold small parts (max dimension <= 0.20 m) left as painted detail on their carrier.
- Ink material `ink`: base `#2A1C14`, roughness 1.0, metallic 0, specular 0, emission 0, alpha 1, backface culling ON, unused UV `HullPart` collapsed to (0, 0), no `COLOR_0`; one merged shell over the {n_hull} hull parts ({ink_tris} tris).
- Painted meshes: `TrailSuv_Paint` {t_paint} parts / {t_paint_tris} tris (`mat_trail-suv`); `TrailSuv_Glass` {t_glass} parts / {t_glass_tris} tris (`mat_trail-suv_glass`); `TrailSuv_TailLight` {t_tail} parts / {t_tail_tris} tris (`mat_trail-suv_taillight`); `wheel_FL/FR/RL/RR` 2 parts / {t_wheel_tris} tris each (`mat_trail-suv`). Total paint triangles {paint_tris}. All share one 1024 px sRGB atlas (`models/trail-suv/trail-suv-paint.png`, {atlas_bytes} bytes, {n_tiles} square tiles, used height {used_h} px, 3 clean horizontal value bands per tile, crisp seams/hardware/rust chips, no diagonal wedges, no per-tile ink frames, no lettering/hatching/blobs/cracks/smear/`_filler`). Vertex colour `Col` (Byte Color, Face Corner) is set on every painted mesh from the face normal: light (1.00, 1.00, 1.00) for d >= 0.20, mid (0.80, 0.75, 0.68) for -0.25 <= d < 0.20, dark (0.56, 0.46, 0.38) for d < -0.25, d = dot(face normal, normalize(0.4, 0.5, 0.75)) (3 steps on the body and wheel meshes; glass and tail light panes fall in 2 of the 3 bands).
- Atlas luma: saved PNG PIL `convert("L")` min {pil_min} (floor 44+), Rec.709 min {rec_min:.2f} (floor 40+), whole-atlas mean Rec.709 {atlas_mean:.2f} (target 105-115; PIL `convert("L")` mean {pil_mean:.2f}), pixels 80-160 {sh_mid:.1%} (target >= 60%), < 80 {sh_dark:.1%} (target <= 20%), > 160 {sh_bright:.1%} (target <= 12%). Darkest tile `{worst[3]}` mean {worst[0]:.1f} (target >= 85), p10 {worst[1]:.1f} / p90 {worst[2]:.1f}; olive tiles mean {olive_min:.1f}-{olive_max:.1f} (target 110-122); brightest tile `Roof` mean {roof_mean:.1f}. No near-black pixels.
- Painted materials `mat_trail-suv`, `mat_trail-suv_glass`, `mat_trail-suv_taillight`: one base-colour atlas only, roughness 0.95, metallic 0, Specular IOR Level 0.10 (GLB `KHR_materials_specular` specularFactor 0.2), backface culling ON (single-sided), no normal/roughness/metallic maps, alpha 1.0. Material names include `glass` and `taillight` for the game hooks; `mat_trail-suv_glass` is opaque in the GLB and the committed game sets its opacity to 0.55 for `trail` (`CAT_OF.trail = 'suv'`) in `web/game.js` at load.

## Collision and use

- Collision box: x -1.025..1.025, y 0.00..2.32, z -2.60..2.60 m — matches Bounds and part-table AABB.
- Game collision: no mesh-derived collider for player rides; the rig uses the vehicle box/capsule footprint (2.05 × 5.20 m, height 2.32 m) and a single ground contact. Nothing invisible beyond the bumpers/spare.
- Player use: drivable trail-suv (`trail` type; play key Shift+Digit4, plain 4 is pickup; `model_pack.js` maps `trail: 'trail-suv'`). Game hooks work with the merged game without a web PR: `mat_trail-suv_glass` matches `glass` (seated driver visible through tinted glazing), `mat_trail-suv_taillight` matches `taillight` (brake light glow feeds `brakeLightMats`), and `wheel_FL/FR/RL/RR` are real mesh children at the hub origins (spin and steer). The model uses the vehicle hook waiver (4 materials / 8 draws); non-hook vehicles remain 2 materials / 3 draws. No game code is edited in this PR; local `web/game.js` and `web/weapons.js` edits stay uncommitted.

## Sheet traps

- Sheet length ≈ 4.6 m contradicts the game vehicle contract 5.20 × 2.05 m; the contract is kept, with height 2.32 m to the roof rack cargo top. Front bumper/plate reaches z -2.60 and the rear spare rim z 2.60; mirrors reach x ±1.025.
- Front plate lettering is omitted: no lettering allowed; both plates carry only a 2 px border and two corner bolt dots.
- Sheet paint swatches, hatching and styling marks are sheet chrome, not geometry; rust/primer chips are clean hard-edged paint patches on arch lips, sill, door bottoms, hood and tailgate tiles (no full-width rust band).
- Sheet spare is centred on the tailgate; the model spare sits at x +0.08 so the driver's rear glass sight line (offset left of centre) passes beside the spare and the spare ink shell stays out of the rear pane AABB. It still covers the lower-right part of the rear window from the rear view.
- Sheet reads the side sliding rear window as one long pane: built as one long `Glass_Mid_L/R` pane per side (z -0.35..2.01, 2.36 m) between `Pillar_B` (z -0.45..-0.35) and `Pillar_D` (z 2.01..2.05), followed by the olive `Quarter_Panel` z 2.05..2.30 (side glass ends 0.59 m before the body rear z 2.60).
- Sheet side vs fixed game seat: the sheet's windscreen base z -0.65 / roof front -0.49 (at 5.20 m) cannot hold with the committed `GLB_RIDER_OFFSET.trail` z -0.93. The seated cap centre sits at vehicle-local z -1.049 and the cap front at z -1.225; a windscreen base at z -0.65 would place the cap 0.36 m ahead of the glass, outside the cab, and fail the cap-to-windshield clearance rule. The model follows the fixed seat: cabin front moved forward so the windscreen back face clears the cap front by 0.116 m (rule >= 0.10 m); roof z -1.33..2.25 (2.71 m of the 5.20 body) plus `Roof_Rear` 2.25..2.41, windscreen base -1.50, roof front -1.33, side glass to 2.01, axles -1.70 / +1.30, front overhang 0.90 m. A full sheet front position needs the rider offset moved back in `web/game.js`, which is outside this model PR.
- Rear window must not be buried in a solid tailgate: the tailgate is four separate hull bars (`Tailgate_Lower/Top/L/R`) plus `Corner_Post/Outer/Header` around the real openings, with `Glass_Rear` (0.92 × 0.66, 0.04 m thick) and `Glass_Corner_L/R` (0.17 × 0.62, 0.04 m thick) at z 2.37..2.41 flush with the frame rear face; the spare tyre (z 2.45..2.56) clears the pane slab in z (no spare ink inside the pane AABB). Side glass panes sit between pillars, belt trim and headers, outside the ink hull; no solid panel is placed behind any pane.
- Glass panes (`Windshield`, 4 side panes, 2 corner panes, `Glass_Rear`) are `TrailSuv_Glass` rows excluded from the ink hull; each matches exactly one welded GLB pane 1:1 in AABB (±0.03 m) and Tris (Windshield 12, each side pane 24, each corner pane 24, rear 24; total 180 tris).
- Ink-in-pane clearance drove layout choices: cowl moved forward to z -1.74..-1.54 (ink stays ahead of the windshield pane), mirrors moved outboard to x ±0.925..1.025 at z -1.42..-1.34, front wings shortened to z -2.36..-1.56, spare moved back to z 2.45..2.56; `Window_Header_L/R` and `Corner_Header_L/R` close the glass-top slots. The exported GLB is checked: 0 ink vertices in any pane AABB.
- Tail light prisms are 0.06 m thick hull rows (above the 0.032 m hull minimum); wheel geometry is not in the ink hull (it spins) and the dark ring/slots are painted in the tyre/rim tiles. The old wheel empties and old fused 13-material build are removed.
- The two front turn signals and two rear indicators are the only detail rows (0.03 m thick, max dimension 0.10 m); all other parts are hull, glass or wheel rows.
- No interior seats: they would be hidden geometry inside the closed shell and fail the hidden-part check; the hip-point fit only needs the cab volume.

## Done when

- [ ] Bounds: x -1.025..1.025, y 0.00..2.32, z -2.60..2.60 m
- [ ] Collision box matches Bounds: x -1.025..1.025, y 0.00..2.32, z -2.60..2.60 m
- [ ] Budget: paint tris {paint_tris} / cap 6000; ink tris {ink_tris}; total {total_tris} / cap 12000; draws 8 / max 8; materials 4 / max 4; atlas 1024 px; GLB < 1536 KB
- [ ] Hull manifest: {n_hull} hull, {n_detail} detail, {n_glass} glass parts ({n_rows} rows) (see Ink; 8 wheel rows have no hull)
- [ ] Nodes (9): `TrailSuv_Root`, `TrailSuv_Paint`, `TrailSuv_ink`, `TrailSuv_Glass`, `TrailSuv_TailLight`, `wheel_FL`, `wheel_FR`, `wheel_RL`, `wheel_RR`; front -Z; all child nodes are meshes; wheel meshes at (-0.82, 0.40, -1.70), (0.82, 0.40, -1.70), (-0.82, 0.40, 1.30), (0.82, 0.40, 1.30), wheel radius 0.40 m; 4 materials / 8 draws (vehicle hook waiver: `mat_trail-suv_glass` has `glass`, `mat_trail-suv_taillight` has `taillight`; wheels use `mat_trail-suv`).
- [ ] GLB plain, embedded texture, no Draco/meshopt; `models/_lib/audit_model.py` class car passes 11/11 (R01-R11, R09 via scene `audit_vehicle_hook_waiver=vehicle-hooks-v1`); `tools/check_model_spec.py models/specs/trail-suv.md` PASS; `models/trail-suv/build/precheck_layout.py` PRECHECK_OK.
- [ ] Atlas luma: saved PNG PIL `convert("L")` min {pil_min} >= 44, Rec.709 min {rec_min:.2f} >= 40, whole-atlas mean Rec.709 {atlas_mean:.2f} (PIL `L` mean {pil_mean:.2f}), 80-160 share {sh_mid:.1%}, <80 share {sh_dark:.1%}, >160 share {sh_bright:.1%} (darkest tile `{worst[3]}` {worst[0]:.1f} / p10 {worst[1]:.1f} / p90 {worst[2]:.1f}; olive tiles {olive_min:.1f}-{olive_max:.1f}; brightest tile `Roof` {roof_mean:.1f}); clean 3 bands; no near-black/lettering/hatching/blobs/cracks/smear/`_filler`.
- [ ] Ink hull `#2A1C14` 0.014 m, roughness 1.0, specular 0, single-sided, no `COLOR_0`, UVs zeroed; painted materials roughness 0.95, Specular IOR Level 0.10 -> GLB `KHR_materials_specular` specularFactor 0.2, doubleSided false, `Col` vertex colour + `TEXCOORD_0`; glass material name includes `glass`, tail light material name includes `taillight`.
- [ ] Renders in `renders/trail-suv/`: `trail-suv_final_{{front,back,side,side_left,three_quarter,night_front}}.png` (`side` = right side +x, `side_left` = left side with snorkel), probe shots `trail_suv_glass_{{front,side,side_sun,side_right,rear}}_390x844.png` (side = driver side close-up, side_sun = sunlit side whole vehicle, side_right = right side whole vehicle), before-fix copies in `renders/trail-suv/before_fix/`, day lineup `trail-suv_final_in_set_lineup_day_390x844.png` (trail-suv beside pickup, sedan and suv), probe script/log `trail_suv_probe.py` + `trail_suv_glass_probe.log`; built live in the open Blender 5.3.1 window on Air12_Lite (MCP, `Scene` and `Suv` kept) and new scene `TrailSuv` added.
- [ ] Real-game proof (`renders/trail-suv/trail_suv_glass_probe.log`): real `index.html` + `web/game.js`, 390x844 play mode, Shift+Digit4 -> `trail`, `modelSources['playerVehicle.trail'] = 'new:trail-suv'`, glass opacity 0.55 (`CAT_OF.trail = 'suv'`), fetched GLB URL + byte length + SHA-256 of the fetched bytes, GLB SHA recorded, 0 errors; driver visible through windshield, side windows and rear window (probe shots front, side, side_sun, side_right, rear); capped driver head, backpack and radio glass-first from the pins and all 5 rider meshes glass-first from the rear pin; 0 ink-in-front-of-glass in all pins; cap-to-windshield rule `minGap >= 0.10`: cap centre 0.334 m behind the windshield front face (0.325 m perpendicular), cap front 0.116 m clear of the back face, posed cap bounding box x -0.535..-0.288, y 1.548..1.665, z -1.225..-0.908, cap top y 1.665; 600 interior rays per pin: 486 visible / 1 ink-before / 113 paint / 0 open.
- [ ] GLB {glb_bytes} bytes, SHA-256 `{glb_sha}`; editable source `models/trail-suv/trail-suv.blend` ({blend_bytes} bytes, packed atlas, {n_rows} separate parts + ink + root, no wheel empties); builder scripts in `models/trail-suv/build/`.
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
    OLIVE=L.OLIVE, OLIVE_LT=L.OLIVE_LT, OLIVE_DK=L.OLIVE_DK, CREAM=L.CREAM,
    STEEL=L.STEEL, STEEL_LT=L.STEEL_LT, STEEL_DK=L.STEEL_DK, RIMK=L.RIMK,
    TRIM=L.TRIM, TRIM_LT=L.TRIM_LT, TRIM_DK=L.TRIM_DK,
    RUBBER=L.RUBBER, RUBBER_LT=L.RUBBER_LT, RUBBER_DK=L.RUBBER_DK,
    GLASS=L.GLASS, BRICK=L.BRICK, OCHRE=L.OCHRE, GRILLE=L.GRILLE,
    PLATE=L.PLATE, REDCAN=L.REDCAN, CARGO=L.CARGO,
    atlas_bytes=atlas_bytes, used_h=L.ATLAS_USED_H,
    pil_min=pil_min, rec_min=rec_min, atlas_mean=atlas_mean, pil_mean=pil_mean,
    sh_mid=sh_mid, sh_dark=sh_dark, sh_bright=sh_bright,
    worst=worst, olive_min=min(t[0] for t in olive), olive_max=max(t[0] for t in olive),
    roof_mean=roof_t, tyre_mean=tyre_mean,
    maxdisp=maxdisp, clamped=clamped, grounded=grounded,
    glb_bytes=glb_bytes, glb_sha=glb_sha, blend_bytes=blend_bytes)

with open(OUT, "w", encoding="utf-8", newline="\n") as fh:
    fh.write(text)
print("wrote", OUT, len(text), "bytes", len(text.splitlines()), "lines")
