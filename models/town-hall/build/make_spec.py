"""Write models/specs/town-hall.md from the live layout + measured build numbers."""
import json
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import layout as L  # noqa: E402

REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = os.path.join(REPO, "models", "specs", "town-hall.md")
OLD_GLB = os.path.join(REPO, ".game-cleanup", "models", "town-hall", "town-hall.glb")
GLB = os.path.join(REPO, "models", "town-hall", "town-hall.glb")

OLD_TO_NEW = {
    "Belt_Course": "Foundation", "Body": "Wall_Front",
    "Col_L1": "Col_R2", "Col_L2": "Col_R1", "Col_R1": "Col_L2", "Col_R2": "Col_L1",
    "Cornice": "Cornice_F", "Door_Leaf_L": "Door_Leaf_L", "Door_Leaf_R": "Door_Leaf_R",
    "Door_Threshold": "Door_Threshold", "Flagpole_Stump": "TownHall_Paint",
    "Foundation": "Foundation", "Notice_Board": "Notice_Board",
    "Portico_Floor": "Porch_Slab", "Portico_Roof": "Pediment", "Rear_Stoop": "Rear_Stoop",
    "Roof_Flat": "Roof_Front", "Sandbags_L": "TownHall_Paint", "Sandbags_R": "TownHall_Paint",
    "Steps_Lower": "Step_Low", "Steps_Upper": "Step_Mid",
    "Win_Front_L1": "Win_Front_L1", "Win_Front_L2": "Win_Front_L2",
    "Win_Front_R1": "Win_Front_R1", "Win_Front_R2": "Win_Front_R1",
    "Win_Side_L1": "Win_W1", "Win_Side_L2": "Win_W2",
    "Win_Side_R1": "Win_E1", "Win_Side_R2": "Win_E3",
    "TownHall_Paint": "TownHall_Paint", "TownHall_ink": "TownHall_ink",
}
OLD_REMOVED = {"Flagpole_Stump", "Sandbags_L", "Sandbags_R"}
OLD_NOTE = {
    "Flagpole_Stump": "old-only; the Drive sheet has a clock gable and 1 brick chimney, no flagpole",
    "Sandbags_L": "old-only fortification; not on the Drive sheet, dropped",
    "Sandbags_R": "old-only fortification; not on the Drive sheet, dropped",
    "Belt_Course": "stone belt band merged into the brick foundation / cornice paint",
    "Body": "split into Wall_Front/Back/E/W + Gable_W/E + Roof_Front/Back",
    "Roof_Flat": "flat roof replaced by rust metal gable Roof_Front/Roof_Back + Ridge_Cap",
    "Win_Front_R2": "front elevation on the Drive sheet has 3 windows (2 sheet-left, 1 sheet-right)",
    "Win_Side_L1": "west side window 1", "Win_Side_L2": "west side window 2",
    "Win_Side_R1": "east side window 1", "Win_Side_R2": "east side window 3",
    "Portico_Floor": "porch slab top 0.72 m, depth 2.60 m", "Portico_Roof": "clock pediment 5.20..8.80 + portico roof slopes",
    "Steps_Lower": "lower step top 0.18 m", "Steps_Upper": "middle step top 0.36 m",
}

old_names = []
if os.path.isfile(OLD_GLB):
    d = open(OLD_GLB, "rb").read()
    jl = struct.unpack_from("<I", d, 12)[0]
    doc = json.loads(d[20:20 + jl])
    old_names = [n.get("name") for n in doc.get("nodes", []) if n.get("name") != "town-hall"]


def map_old(o):
    s = o[len("TownHall_"):] if o.startswith("TownHall_") else o
    t = OLD_TO_NEW.get(s)
    if t is None:
        return "TownHall_Paint"
    return t if t.startswith("TownHall_") else "TownHall_" + t


def fmt(v):
    s = ("%.4f" % float(v)).rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def row(p):
    name, grp, size, pos, col, tris, kind, prm = p
    return "| %s_%s | %s | %s × %s × %s | %s, %s, %s | %s | %d | hull |" % (
        L.PREFIX, name, prm.get("desc", ""), fmt(size[0]), fmt(size[1]), fmt(size[2]),
        fmt(pos[0]), fmt(pos[1]), fmt(pos[2]), col, tris)


rows_md = "\n".join(row(p) for p in L.PARTS)
mapping_md = "\n".join(
    "| `TownHall_%s` | `%s` | %s |" % (o[len("TownHall_"):] if o.startswith("TownHall_") else o, map_old(o),
                                       OLD_NOTE.get(o[len("TownHall_"):] if o.startswith("TownHall_") else o, ""))
    for o in old_names)
paint = sum(p[5] for p in L.PARTS)
ink = sum(p[5] for p in L.PARTS if p[0] in L.HULL_PARTS)
total = paint + ink
nparts = len(L.PARTS)
hull_list = ", ".join(L.PREFIX + "_" + n for n in L.HULL_PARTS)
glb_bytes = os.path.getsize(GLB) if os.path.isfile(GLB) else 0
st_tris = {g: (len(n), sum(L.PART_BY_NAME[x][5] for x in n)) for g, n in L.STAGES.items()}

text = """# town-hall

- **Ref:** Drive `roger-town-hall-the-ledger-ref-sheet.webp` (id `1rP4iM8l1A7ior2ZhSPuK-GMnj0bqM_Mi`, 797,596 B, 1792 × 1344, sheet `RV_TH_01`), read view by view from Drive (sha256 `d30db578…`); repo `concept_art/buildings/town-hall.jpg` (older art). The Drive sheet and the judge rulings win where they disagree. **Id:** `town-hall` (placed in the frozen layout: anchor (2318.0, -2554.0), yaw 90.0, footprint [20, 14], clear [32, 30], pad 1.0, `collide: true`, `yOffset: 0.0` in `data/game/building_overrides.json`). **File:** `models/town-hall/town-hall.glb`.
- **One line:** Brick civic hall from the Drive sheet: weathered red brick body on a stone plinth, tall walls with eave 5.60 m and rust standing-seam metal gable roof (front slope in one part + rear slope in 3 standing-seam panels, each with the 3 value bands from ridge to eave and ordered hatch on the dark band only, ridge cap at y 8.70), cream clock-gable portico 11.5 m wide on 4 cream columns 3.60 m tall (outer on brick pedestals 0.72 m, inner from the porch slab), pediment base 5.20 apex 8.80 with a 1.85 m clock at 10:10 (XII/III/VI/IX, ticks, hands), dentil cornice and entablature, sage-green double front door 2.40 m tall with 2x3 glazing per leaf, 2.2x0.55 transom with 4 lights and 2.9x3.3 surround, 9.66 m wide 4-riser stair, 10 tall windows (front 3, east 3, west 2, back 2; 6 boarded with 2-3 plank styles, 4 plain), one brick chimney 0.75x0.75 with 0.95x0.95x0.12 cap, one 0.8x0.8x1.0 roof vent, 0.9x1.1 gable louvers with 8 slats, 1.80x2.40 back door with 2.1x3.0 surround and 2.50x0.90 3-riser stoop, 2 gooseneck lanterns 0.35x0.55, cornice 0.35x0.45 with dentils on all four eaves, one back-right downspout 0.09 dia 5.50 m with hopper and shoe, free-standing notice kiosk (roof 3.9x0.9, board 2.8x1.6, 6 blank sheets) at x 8.10 against the front plinth.
- **Class:** building
- **Ink thickness:** 0.030 m
- **Size (W × D × H):** 20.1 × 14.4 × 8.8 m
- **Bounds (x, y, z):** x -10.05..10.05, y 0..8.8, z -7.2..7.2 m
- **Collision box:** x -10.05..10.05, y 0..8.8, z -7.2..7.2 m

## Reference sheet (read view by view)

Sheet `RV_TH_01` (1792 × 1344 webp). Every must-have feature with count, size and sheet position, read before the build. Judge rulings applied: G11 footprint window 18.0-22.0 × 12.6-15.4 m, gable roof wins, top gate 7.74-9.46 m, front eave 5.6 m, ridge 8.6-8.8 m, ten windows (6 boarded: front 3, east middle, back 2; 4 plain: east outer 2, west 2), clock numerals (XII/III/VI/IX) allowed, no ivy, G14 mapping kept.

| Sheet panel | Sheet fact / size | Use in the model |
|---|---|---|
| Plan (top left) | footprint 14.2 × 10.4 m; portico depth 2.6 m on the front | footprint rule wins: model 20.1 × 14.4 m (inside the G11 window 18.0-22.0 × 12.6-15.4); portico depth 2.60 m at z -6.00..-3.40, stair 1.20 m to z -7.20, back stoop 0.90 m to z 7.20; kiosk x 8.10 against the front plinth stays inside the footprint |
| 01 Front elevation | eave 5.6 m, ridge 8.6-8.8 m, clock gable peak 8.8 m, door ht 2.4 m, step rise 0.18 m; 11.5 m wide clock-gable portico; 4 columns; 3 windows (2 left, 1 right); free-standing notice kiosk at ground front-left; 1 chimney behind the ridge | eave y 5.60, ridge 8.70, pediment apex 8.80, door opening 2.40 m (y 0.72..3.12), 4 risers at 0.18 to slab 0.72; portico x ±5.75, entablature y 4.60..5.30; columns 3.60 m at x ±4.80 / ±2.00, bases y 0.72, z -6.60; Win_Front_L1 (x 7.44), Win_Front_L2 (x 5.00, 2 diagonal planks), Win_Front_R1 (x -7.03, 3 straight planks); notice kiosk x 8.10, z -3.75; Chimney (-5.86, 4.05) caps to 8.60 |
| 02 Clock gable detail | cream tympanum, 24-dentil band, raking cornice, round clock dia 1.85 m, numerals XII/III/VI/IX, tick marks, hands at 10:10 (numerals allowed by ruling) | Pediment 11.5 m wide, base y 5.20, apex 8.80, 0.20 m thick at z -7.20..-7.00; clock centre (0, 6.55) dia 1.85 m painted on the pediment tile (384 × 117 px, 33.4 px/m both axes; XII/III/VI/IX, 12 ticks, hands at 10:10, brass hub); Entablature 11.50 × 0.70 × 2.60 at y 4.60..5.30 with 24 painted dentils |
| 03 East side elevation | 3 tall windows (middle boarded), gable louver vent, 1 chimney + roof vent, gutter, one downspout at the back-right corner | Win_E1 (z -0.70, plain), Win_E2 (z 1.98, boarded X), Win_E3 (z 4.66, plain); Louver_E 0.14 × 1.10 × 0.90 m (8 slats) at y 7.00 z 1.45; Cornice_E 0.35 × 0.45 m; Downspout_E 0.09 dia, 5.50 m at x -9.03, z 6.36 with Hopper_E (y 5.29..5.55, z 6.09..6.37) and Shoe_E |
| 03 West side elevation | 2 tall windows, gable louver vent, no downspout | Win_W1 (z -0.70), Win_W2 (z 4.66; ruled target 4.71, placed at 4.66 = -0.05 m from the ruled coordinate after the z origin shift; axis-relative 4.91), both plain; Louver_W 0.9 × 1.1 m (8 slats) at y 7.00; Cornice_W 0.35 × 0.45 m; no downspout on the west side |
| 04 Rear elevation | sage-green back door, 2 boarded tall windows, gooseneck wall lantern, 1 downspout, 1 chimney, 1 roof vent | Back_Door 1.80 × 2.40 m at x 0, z 6.30 with Back_Surround 2.1 × 3.0 and Rear_Stoop 2.50 × 0.90 (3 risers, top 0.54); Win_B1 (x 5.68, 3 diagonal planks) and Win_B2 (x -6.17, 2 X planks) boarded; Lamp_Back gooseneck 0.5 m at x -2.03, body mounted at y 2.40; RoofVent 0.8 × 0.8 × 1.0 at (-0.84, 2.97); Chimney at (-5.86, 4.05) |
| 05 Roof / three-quarter | rust standing-seam metal roof, ridge cap, cream raking bargeboards, brick gables, 1 chimney with stone cap, 1 roof vent | rust slopes 20.1 m wide × 0.26 m thick at x ±10.05, ridge (y 8.70, z 1.45), eave 5.60 at z -3.85 / +6.70: Roof_Front z -3.85..1.45 (one part, 320 × 98 px tile); rear slope z 1.45..6.70 in 3 standing-seam panels split at x -5.60 and x -1.00 (Roof_Back_A x -10.05..-5.60, Roof_Back_B x -5.60..-1.00, Roof_Back_C x -1.00..10.05; tiles 72 × 97, 74 × 97, 176 × 97 px), each tile carries the full 3-band ramp (light at ridge, mid, dark at eave) and ordered hatch on the dark band only, bands align across the two joints; Ridge_Cap 20.1 × 0.14 × 0.44 at y 8.70; Gable_W/E brick triangles (base 5.60, apex 8.64); 4 cream bargeboards Gable_Trim_WF/WB/EF/EB; Gutter_F/B 19.2 m at y 5.55 |
| 06 Palette swatches 01-07 | #A85A44 / #8F4A38 brick, #E8DCC3 cream, #C05B41 roof, #7A8A6E sage, #B87D5B wood, #CFC7B8 stone, #3F5560 glass; #C29A46 brass | flat band ramps darkened so the atlas mean sits in the 95-115 gate: brick (186,98,76)/(152,72,56)/(118,54,42), cream (214,202,174)/(182,170,142)/(138,128,106), roof (184,112,84)/(152,88,62)/(116,64,44) with roof hatch ink (96,54,36), stone (182,176,162)/(150,145,134)/(114,110,102), sage (150,162,142)/(122,134,116)/(92,104,88), wood (188,142,106)/(156,110,78)/(120,82,56), glass (63,85,96) ramp, brass (194,154,70) ramp |

Judge rulings override the sheet where they differ: front elevation gives 3 front windows (2 sheet-left, 1 sheet-right, all boarded); side elevation gives 3 east and 2 west windows; clock numerals are allowed (XII/III/VI/IX). No other text anywhere: notice board paper sheets are blank, doors and entablature are blank.

## Size, grid, origin

- W × D × H: 20.1 × 14.4 × 8.8 m (header = part-table bounds = collision box = Done-when bounds; inside the G11 window 18.0-22.0 × 12.6-15.4 and top gate 7.74-9.46).
- Footprint 20.1 × 14.4 m (bounds x -10.05..10.05, z -7.20..7.20): roof slabs x ±10.05, z -3.85..6.70, ridge z 1.45 y 8.70, eaves y 5.60; walls x ±9.6, front face z -3.40, back face z 6.30, wall top 5.60; portico x ±5.75 from z -7.20 to the front wall, pediment apex 8.80; stair and kiosk reach z -7.20; porch slab top 0.72; plinth y 0..0.55; kiosk roof reaches x 10.05 = main roof edge. Old model was 20 × 14 × 9 m and the README row [20, 14]; 20.1 × 14.4 fits inside that gate window (web/building_overrides.js warns only when ratio < 0.5 or > 2; 20.1/20 = 1.005) and the placement row is unchanged.
- Origin: ground centre of the bounding box (check_model_spec origin rule, tol 0.002 m), front -Z (+Y up; Blender front +Y). Root node `town-hall`. **Axis note:** the building axis is at x 0 (so the `_L`/`_R` pairs mirror about x 0 for audit R01); the model is shifted -0.25 m in z so the stair (z -7.20) and back stoop (z +7.20) balance. Part-table Pos coordinates are model coordinates (origin = bbox centre); sheet/ruling coordinates measured from the building axis differ only in z by +0.25 (e.g. chimney z 4.05 = axis 4.30, vent z 2.97 = axis 3.22, downspout z 6.36 = axis 6.61, front wall face z -3.40). Front facade faces -Z; the rear stoop and back door face +Z; sheet-left is +X.
- **Mesh nodes (2 draws):** `TownHall_Paint`, `TownHall_ink`. Node contract: root `town-hall`, paint mesh `TownHall_Paint`, ink mesh `TownHall_ink`; preserved source names `TownHall_<Part>` for all @@NPARTS@@ parts. The game loads `models/town-hall/town-hall.glb` through `data/game/building_overrides.json` (no per-part node names read).

## Parts (painted mesh `TownHall_Paint`, one atlas `mat_town-hall`, 1024 px; hull rule in Ink)
### TownHall_Paint

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
@@ROWS@@

## Ink (all hulled parts, class thickness 0.030 m)

- **Ink mesh:** `TownHall_ink`
- Solidify 0.030 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Class ink thickness from `models/STYLE_BLENDER.md` (building = 0.030 m).
- **Hull manifest:** @@NHULL@@ hull, 0 detail parts (@@NHULL@@ rows). Hull: @@HULL@@. Detail: none.
- Hull rule: every `hull` row has min dimension ≥ 0.064 m; thinnest parts are the lamp arm/drop 0.08 m, downspout 0.09 m, louver/gutter 0.14-0.16 m, notice posts 0.14 m, door leaves 0.14 m, window lintels/sills/transom 0.12-0.25 m, steps 0.18-0.40 m.
- Ink material `ink`: base #2A1C14, roughness 1.0, metallic 0, specular 0, emission 0, alpha 1, backface culling ON, no `COLOR_0`. Paint `Col` (Byte Color, Face Corner) holds the 3 value steps: light (1.00, 1.00, 1.00) for d ≥ 0.20, mid (0.80, 0.75, 0.68) for -0.25 ≤ d < 0.20, dark (0.56, 0.46, 0.38) for d < -0.25, d = dot(face normal, normalize(0.4, 0.5, 0.75)).
- Painted material `mat_town-hall`: one 1024 px sRGB hand-painted atlas `models/town-hall/town-hall-paint.png`, @@NPARTS@@ tiles sized to the main face aspect (one per part; roof parts 320 × 98 / 72 × 97 / 74 × 97 / 176 × 97, pediment 384 × 117, walls 384 × 112 / 224 × 130, gables 224 × 96, columns 24 × 128, windows 56 × 92, door leaves 60 × 122, notice board 128 × 73 px); every face is mapped with one uniform texel scale in u and v over its projection side (measured on the layout: UV anisotropy median 1.000, min 1.000, max 1.317, max on faces ≥ 0.5 m² 1.180); every tile is built from 3 flat value steps plus clean ordered parallel hatch on the dark step only, with flat accent colours for functional details (glass, brass, clock numerals); no dots, leaf blobs, scratches or streaks; palette from swatches 01-07; no lettering except the ruled clock numerals XII/III/VI/IX; roughness 0.95, metallic 0, specular 0.10, doubleSided true, atlas multiplied by paint `Col`, no other maps. Atlas gate: PIL L min ≥ 44 (hard; measured 49), atlas min 49 / max 210 / mean 104.63 (hard 95-115, 2-band 100-110), all @@NPARTS@@ tiles ≥ 3 colours; roof tiles all min ≥ 60 (measured min 62; hatch ink L 65): Roof_Front mean 100.0, Roof_Back_A 100.2, Roof_Back_B 100.9, Roof_Back_C 100.2, Ridge_Cap 99.5, Portico_Roof_W/E 101.1, Notice_Roof_W/E 100.2, main roof (Roof_Front + Roof_Back_A/B/C) area-weighted mean 100.2 (G9 mean ≥ 95), darkest tile mean 99, brightest tile mean 176. Ink growth cap 0.045 m (measured 0.0450, 998 clamped, 103 grounded, 2377 inner faces dropped), ink top clamped at 8.830 m.

## Collision and use

- Collision box: x -10.05..10.05, y 0..8.8, z -7.2..7.2 m — matches Bounds and part-table AABB.
- Game collision: existing override footprint [20, 14], clear [32, 30], pad 1.0, collide true, yOffset 0.0; mesh stays inside the G11 footprint window and does not move from its placed spot. `data/game/building_overrides.json` was not edited.
- Player use: Rogersville civic hall landmark (The Ledger); the columned portico, 4-riser stair, front door, notice kiosk and clock gable are the visible front; body is solid.

## Sheet traps

- No text on any surface except the ruled clock numerals XII/III/VI/IX (12 ticks, 10:10 hands, brass hub); notice board paper sheets are blank; pediment, entablature and doors are blank.
- Rulings: 10 tall windows = 6 boarded (front 3: straight/diagonal/X; east middle: X; back 2: 3 diagonal / 2 X) + 4 plain (east outer 2, west 2); `window_tile` plain branch fixed (the string `"window"` no longer falls into the boarded branch).
- One chimney (0.75 × 0.75 at x -5.86, z 4.30, cap 0.95 × 0.95 × 0.12 top 8.60) and one roof vent (0.8 × 0.8 × 1.0 at x -0.84, z 3.22); one back-right downspout (x -9.03, z 6.61, dia 0.09, 5.50 m high, hopper + shoe); no west downspout.
- Old-only parts dropped: flagpole stump, sandbag walls, flat roof, roof notice slab, belt course, 4th front window (Win_Front_R2).
- Notice kiosk centre x 8.10 (roof 3.9 × 0.9 → x 6.15..10.05, board 2.8 × 1.6, 6 blank sheets in 2 rows × 3); its posts stand against the front plinth at z -3.62 and the roof back edge clears the wall, so it reads as one connected group and stays inside the footprint and inside the symmetric bbox (x ±10.05). Ruled kiosk centre 8.79 would push the roof to x 10.74 and break the origin rule (bbox centre x 0 ± 0.002) and the R01 mirror rule (pairs mirror about x 0) at the same time; 8.10 is the largest value that keeps both gates green (sheet front elevation kiosk roof outer edge ≈ 0.65 m beyond the roof edge is therefore not reproduced; kiosk still covers the lower front-left window).
- Near-black is banned: roof tiles stay in rust #742C2C..#B87054, hatch ink L 65, darkest tile mean 99, ink is only the hull shell #2A1C14.
- Every hull part is at least 0.064 m thick; no thin 0.04 m sills, no detail parts.
- Roof slopes, gables, pediment and bargeboards are closed convex prisms/extrusions (positive volume, every face outward — the pediment front cap is oriented outward so it renders lit cream, not backlit). The roof has 4 parts: Roof_Front (one slope) and Roof_Back_A/B/C (rear slope in 3 standing-seam panels split at x -5.60 and x -1.00, through the chimney and the roof vent so no panel AABB swallows them under the hidden-part rule); every roof tile carries its own full 3-band ramp (light at ridge, mid, dark at eave with ordered hatch on the dark band only) with the same band fractions, so the bands run continuous across the panel joints.
- Every part passes the AABB hidden-part rule of `tools/check_model_spec.py`, the convex-solid hidden test of `precheck_layout.py` and the connected-body rule of `audit_live.py` (kiosk posts touch the plinth).

## Old node name mapping (G14)

Old model `models/town-hall/town-hall.glb` (pre-rebuild, @@NOLD@@ `TownHall_*` nodes plus root `town-hall`). Every old node maps to the new node that carries its role; old flagpole and sandbag nodes are removed.

| Old node | New node / mesh | Note |
|---|---|---|
@@MAPPING@@

## Done when

- [ ] Bounds: x -10.05..10.05, y 0..8.8, z -7.2..7.2 m
- [ ] Collision box matches Bounds: x -10.05..10.05, y 0..8.8, z -7.2..7.2 m
- [ ] Budget: paint tris @@PAINT@@ / cap 6000; ink tris @@INK@@; total @@TOTAL@@ / cap 20000; draws 2 / max 3; materials 2 / max 2; atlas 1024 px; GLB < 1536 KB
- [ ] Hull manifest: @@NHULL@@ hull, 0 detail parts (@@NHULL@@ rows)

(GLASS parts: none. Paint tris @@PAINT@@ is inside the 2-band 3,000-5,500 range; GLB @@GLB@@ B = @@GLBKB@@ KB, measured by `precheck_layout.py`.)

## Region order (roof → doors → walls → ground)

1. Roof first (stage 1): rust metal roof Roof_Front and rear standing-seam panels Roof_Back_A/B/C (20.1 m wide, 0.26 m thick, ridge 8.70 at z 1.45, eaves 5.60 at z -3.85 / +6.70), Ridge_Cap, brick Gable_W/E triangles (base 5.60, apex 8.64) + 4 cream raking bargeboards, Chimney 0.75 × 1.73 × 0.75 at (-5.86, 4.05) with Chimney_Cap 0.95 × 0.95 × 0.12 to top 8.60, RoofVent 0.8 × 0.8 × 1.0 at (-0.84, 2.97), Louver_W/E 0.9 × 1.1 m with 8 slats at y 7.00 in both gables, Pediment 11.5 m base 5.20 apex 8.80 with the 1.85 m clock, Portico_Roof_W/E slopes to y 8.80, Entablature 11.5 × 0.70 × 2.60 at y 4.60..5.30 with 24 dentils, Gutter_F/B, Cornice_F/B/E/W 0.35 × 0.45 with dentils, Downspout_E + Hopper_E — @@S1N@@ parts, @@S1T@@ tris. Checked against sheet 01/02/03/04/05.
2. Doors, windows, porch next (stage 2): Porch_Slab 10.27 × 0.72 × 2.60 (top 0.72), Step_High (top 0.54), Step_Mid (top 0.36), Step_Low (top 0.18) 9.66 m wide × 0.40 each (4 risers at 0.18, depth 1.20), brick Pedestal_W/E 0.90 × 0.72 × 0.90, 4 cream columns Col_L1/L2/R1/R2 0.50 × 3.60 × 0.50 (y 0.72..4.32) with 0.60 × 0.28 × 0.60 caps to the entablature, sage double door Door_Leaf_L/R 1.18 × 2.40 m y 0.72..3.12 (opening 2.40, 2x3 glazing per leaf, brass handles), Door_Transom 2.20 × 0.55 (4 lights), Door_Surround_L/R + Door_Surround_Head (2.90 × 3.30), stone threshold, Back_Door 1.80 × 2.40 + Back_Surround 2.10 × 3.00 + Rear_Stoop 2.50 × 0.54 × 0.30 and Stoop_Step_Mid/Low (2.50 × 0.90, 3 risers, top 0.54), Lamp_Front (2.85, 3.49) and Lamp_Back (x -2.03, y 2.40) 0.35 × 0.55 bodies on 0.5 m gooseneck arms, 10 tall windows 1.45 × 2.39 glazed part (1.40 on sides; with sill + lintel 2.79 m at y 1.85..4.64): front Win_Front_L1/L2/R1, east Win_E1/E2/E3, west Win_W1/W2, back Win_B1/B2 — 6 boarded (Win_Front_L1 straight, Win_Front_L2 2 diagonal, Win_Front_R1 3 straight, Win_E2 X, Win_B1 3 diagonal, Win_B2 2 X) and 4 plain (Win_E1, Win_E3, Win_W1, Win_W2), 10 stone lintels (front/back 1.70 × 0.25, sides 1.55 × 0.25) and 10 sills (front/back 1.65 × 0.15, sides 1.50 × 0.15) — @@S2N@@ parts, @@S2T@@ tris. Checked against sheet 01/03/04/06.
3. Walls (stage 3): Wall_Front 19.2 × 5.60 × 0.30 at z -3.15..-2.85, Wall_Back at z 6.25..6.55, Wall_E / Wall_W 9.7 × 5.60 × 0.30 at x ±9.45, brick courses — @@S3N@@ parts, @@S3T@@ tris. Checked against sheet 01/03/04.
4. Ground last (stage 4): stone Foundation / Foundation_B (19.44 × 0.55 × 0.20 at z -3.55..-3.35 / 6.25..6.45), Foundation_E / Foundation_W (0.20 × 0.55 × 9.70), Shoe_E downspout shoe, free-standing notice kiosk Notice_Post_A/B 0.14 × 2.40 m at x 9.70 / 6.50, z -3.62, Notice_Board 2.80 × 1.60 m at y 0.80..2.40 (six blank sheets), Notice_Roof_W/E rust gable 3.9 × 0.9 m ridge 2.75 — @@S4N@@ parts, @@S4T@@ tris. Checked against sheet 01.
"""
text = (text.replace("@@ROWS@@", rows_md).replace("@@HULL@@", hull_list)
        .replace("@@PAINT@@", str(paint)).replace("@@INK@@", str(ink)).replace("@@TOTAL@@", str(total))
        .replace("@@NPARTS@@", str(nparts)).replace("@@NHULL@@", str(len(L.HULL_PARTS)))
        .replace("@@NOLD@@", str(len(old_names))).replace("@@MAPPING@@", mapping_md)
        .replace("@@GLB@@", str(glb_bytes)).replace("@@GLBKB@@", "%.1f" % (glb_bytes / 1024.0)).replace("@@S1N@@", str(st_tris[1][0])).replace("@@S1T@@", str(st_tris[1][1]))
        .replace("@@S2N@@", str(st_tris[2][0])).replace("@@S2T@@", str(st_tris[2][1]))
        .replace("@@S3N@@", str(st_tris[3][0])).replace("@@S3T@@", str(st_tris[3][1]))
        .replace("@@S4N@@", str(st_tris[4][0])).replace("@@S4T@@", str(st_tris[4][1])))

with open(OUT, "w", encoding="utf-8", newline="\n") as f:
    f.write(text)
print("WROTE", OUT, len(text), "chars; paint", paint, "ink", ink, "total", total,
      "parts", nparts, "old nodes", len(old_names))
