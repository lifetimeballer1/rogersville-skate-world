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
    "Flagpole_Stump": "old-only; the Drive sheet has a clock gable and 2 brick chimneys, no flagpole",
    "Sandbags_L": "old-only fortification; not on the Drive sheet, dropped",
    "Sandbags_R": "old-only fortification; not on the Drive sheet, dropped",
    "Belt_Course": "stone belt band merged into the brick foundation / cornice paint",
    "Body": "split into Wall_Front/Back/E/W + Gable_W/E + Roof_Front/Back",
    "Roof_Flat": "flat roof replaced by rust metal gable Roof_Front/Roof_Back + Ridge_Cap",
    "Win_Front_R2": "front elevation on the Drive sheet has 3 windows (2 sheet-left, 1 sheet-right)",
    "Win_Side_L1": "west side window 1", "Win_Side_L2": "west side window 2",
    "Win_Side_R1": "east side window 1", "Win_Side_R2": "east side window 3",
    "Portico_Floor": "porch slab top 0.54 m", "Portico_Roof": "clock pediment + pediment gables",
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

- **Ref:** Drive `roger-town-hall-the-ledger-ref-sheet.webp` (id `1rP4iM8l1A7ior2ZhSPuK-GMnj0bqM_Mi`, 797,596 B, 1792 × 1344, sheet `RV_TH_01`); repo `concept_art/buildings/town-hall.jpg` (older art). The Drive sheet wins where they disagree. **Id:** `town-hall` (placed in the frozen layout: anchor (2318.0, -2554.0), yaw 90.0, footprint [20, 14], clear [32, 30], pad 1.0, `collide: true`, `yOffset: 0.0` in `data/game/building_overrides.json`). **File:** `models/town-hall/town-hall.glb`.
- **One line:** Brick civic hall from the Drive sheet: weathered red brick body on a stone plinth, rust standing-seam metal gable roof (6 closed strips, 3 value bands from ridge to eave, ridge cap at y 7.90), cream clock-gable portico 11.5 m wide on 4 cream columns (2 outer on brick pedestals, 2 inner from the porch slab), pediment with a 1.1 m clock stopped at 10:10 (tick marks and hands only), dentil entablature, sage-green glazed double front door 2.40 m tall with brass handles, 3 boarded front windows, 3 east windows (middle boarded), 2 west windows, back sage door + 2 boarded back windows + lantern, west gable louver and east gable louver, 2 brick chimneys with stone caps on the rear slope, 2 roof vents, 2 rear downspouts with hoppers and shoes, eaves gutters, cream raking bargeboards and cornice bands, free-standing notice kiosk with rust roof on the ground front-left.
- **Class:** building
- **Ink thickness:** 0.030 m
- **Size (W × D × H):** 19.8 × 13.9 × 8.6 m
- **Bounds (x, y, z):** x -9.9..9.9, y 0..8.6, z -6.95..6.95 m
- **Collision box:** x -9.9..9.9, y 0..8.6, z -6.95..6.95 m

## Reference sheet (read view by view)

Sheet `RV_TH_01` (1792 × 1344 webp). Every must-have feature with count, size and sheet position, read before the build:

| Sheet panel | Sheet fact / size | Use in the model |
|---|---|---|
| Plan (top left) | footprint 14.2 × 10.4 m; portico depth 2.6 m on the front | footprint rule wins: model 19.8 × 13.9 m (gate window around the old 20 × 14 and README [20, 14]); portico depth 2.6 m kept at scale (z -6.95..-4.35) |
| 01 Front elevation | eave 3.1 m, ridge 7.9 m, clock gable peak 8.6 m, door ht 2.4 m, step rise 0.18 m; 11.5 m wide clock-gable portico; 4 columns; 3 windows (2 left, 1 right); free-standing notice kiosk at ground front-left; 2 chimneys behind the ridge | eave y 2.95 (roof top edge) / wall top 3.20, ridge 7.90, portico ridge 8.60, door 2.40 m (y 0.54..2.94), steps 0.18 m; portico x ±5.75 apex 8.36; columns x ±4.80 (outer, on brick pedestals 0..0.86 + stone cap to 0.96) and ±2.00 (inner, from 0.54) at z -6.35; Win_Front_L1/L2 at x +4.30/+7.30, Win_Front_R1 at x -7.50 (all boarded); notice kiosk at x 6.65, z -5.44; Chimney_W/E at x ±6.80, z 2.40, caps to 8.56 |
| 02 Clock gable detail | cream tympanum, dentil band, raking cornice, round clock dia 1.1 m, hands at 10:10 with tick marks, no numerals, no lettering | Pediment 11.5 m wide, base y 3.90, apex 8.36, 0.20 m thick at z -6.95..-6.75; clock centre (0, 6.90) dia 1.1 m painted on the pediment tile (12 ticks, hands at 10:10, brass hub); Entablature 11.50 × 0.60 × 2.60 at y 3.30..3.90 with 24 dentils |
| 03 East side elevation | 3 tall windows (middle boarded), gable louver vent, 2 chimneys, gutter, downspout at the rear corner | Win_E1 (z -1.60, glass), Win_E2 (z 1.30, boarded), Win_E3 (z 4.20, glass); Louver_E 0.85 × 1.05 m at y 4.60 z 1.20; Downspout_E with Hopper_E and Shoe_E at x -9.20, z 6.61 |
| 03 West side elevation | 2 tall windows, gable louver vent, downspout at the rear corner | Win_W1 (z -2.20), Win_W2 (z 0.20), Louver_W, Downspout_W with Hopper_W and Shoe_W at x 9.20, z 6.61 |
| 04 Rear elevation | sage-green back door, 2 boarded tall windows, wall lantern, downspouts, 2 chimneys, roof vents | Back_Door 1.00 × 2.10 m at x 0, z 6.55 with Rear_Stoop (0.30 m) and Lintel_Back_Door; Win_B1 (x 5.00) and Win_B2 (x -5.00) boarded; Lamp_Back on arm at x -1.40, y 2.35; RoofVent_Louver at (0.70, 3.30), RoofVent_Capped at (-1.50, 3.30) |
| 05 Roof / three-quarter | rust standing-seam metal roof, ridge cap, cream raking bargeboards, brick gables, 2 chimneys with stone caps, roof vents | two slopes split into closed strips 19.8 m wide × 0.26 m thick at x ±9.9, ridge (y 7.90, z 1.20), eaves y 2.95 at z -4.90 / +6.95: Roof_Front z -4.32..1.20 + Roof_Front_Eave z -4.90..-4.32; Roof_Back z 1.20..3.15 (light band), Roof_Back_Mid 3.15..5.00 (mid), Roof_Back_Dark 5.00..6.50 (dark + ordered hatch), Roof_Back_Eave 6.50..6.95; Ridge_Cap 19.8 × 0.14 × 0.44 at y 7.93; Gable_W/E brick triangles (base y 3.20, apex 7.84); 4 cream bargeboards Gable_Trim_WF/WB/EF/EB; Gutter_F/B 19.2 m |
| 06 Palette swatches 01-07 | #A85A44 / #8F4A38 brick, #E8DCC3 cream, #C05B41 roof, #7A8A6E sage, #B87D5B wood, #CFC7B8 stone, #3F5560 glass; #C29A46 brass | flat band ramps darkened so the atlas mean sits in the 100-110 gate: brick (186,98,76)/(152,72,56)/(118,54,42), cream (214,202,174)/(182,170,142)/(138,128,106), roof (184,112,84)/(152,88,62)/(116,64,44) with roof hatch ink (96,54,36), stone (182,176,162)/(150,145,134)/(114,110,102), sage (150,162,142)/(122,134,116)/(92,104,88), wood (188,142,106)/(156,110,78)/(120,82,56), glass (63,85,96) ramp, brass (194,154,70) ramp |

Front-elevation wins over the rear/three-quarter views (bar rule 3.3 rule 2): the front wall has 3 windows (2 left, 1 right) and the right one is boarded; the west gable has a louver on the sheet's side view and the east gable louver matches it on both gables. No text anywhere: no lettering on the clock, pediment, notice board paper sheets or doors.

## Size, grid, origin

- W × D × H: 19.8 × 13.9 × 8.6 m (header = part-table bounds = collision box = Done-when bounds).
- Footprint 19.8 × 13.9 m (bounds x ±9.9, z ±6.95): roof slabs x ±9.9, z -4.90..6.95, ridge z 1.20 y 7.90, eaves y 2.95; walls x ±9.6 (z -4.35..6.55), wall top 3.20; portico x ±5.75 from z -6.95 to the front wall, portico ridge y 8.60; steps and kiosk reach z -6.95; porch slab top 0.54; plinth y 0..0.30. Old model was 20 × 14 × 9 m and the README row [20, 14]; 19.8 × 13.9 fits inside that gate window and the placement row is unchanged.
- Origin: ground centre of the footprint, front -Z (+Y up; Blender front +Y). Root node `town-hall`. Front facade faces -Z; the rear stoop and back door face +Z; sheet-left is +X.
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
- Hull rule: every `hull` row has min dimension ≥ 0.064 m; thinnest parts are the lamp arms 0.10 m, downspouts and louver 0.12-0.14 m, notice posts 0.14 m, door leaves 0.14 m, window lintels/sills 0.16-0.22 m, steps 0.18-0.36 m.
- Ink material `ink`: base #2A1C14, roughness 1.0, metallic 0, specular 0, emission 0, alpha 1, backface culling ON, no `COLOR_0`. Paint `Col` (Byte Color, Face Corner) holds the 3 value steps: light (1.00, 1.00, 1.00) for d ≥ 0.20, mid (0.80, 0.75, 0.68) for -0.25 ≤ d < 0.20, dark (0.56, 0.46, 0.38) for d < -0.25, d = dot(face normal, normalize(0.4, 0.5, 0.75)).
- Painted material `mat_town-hall`: one 1024 px sRGB hand-painted atlas `models/town-hall/town-hall-paint.png`, @@NPARTS@@ tiles sized to the main face aspect (one per part; wall 384 × 64 / 224 × 66, roof strips 320 × 115 / 42 / 40 / 32 / 12 / 10, pediment 384 × 149, gables 224 × 96, columns 24 × 128, windows 56 × 100, door leaves 48 × 112, notice board 96 × 64 px); every face is mapped with one uniform texel scale in u and v over its projection side (measured on the layout: UV anisotropy median 1.000, max 1.324, max on faces ≥ 0.5 m² 1.266); every tile is built from 3 flat value steps plus clean ordered parallel hatch on the dark step only, with flat accent colours for functional details (glass, brass, tiles); no dots, leaf blobs, scratches or streaks; palette from swatches 01-07; no lettering; roughness 0.95, metallic 0, specular 0.10, doubleSided true, atlas multiplied by paint `Col`, no other maps. Atlas gate: PIL L min ≥ 44 (hard; measured 50), atlas min 50 / max 216 / mean 107.16 (hard 95-115, 2-band 100-110), roof tiles all min ≥ 65 (G9 min ≥ 60; hatch ink L 65): Ridge_Cap mean 102.5, Portico_Roof_W/E 104.2, Notice_Roof_W/E 102.0, main roof strips Roof_Front 105.6 / Roof_Front_Eave 80.1 / Roof_Back 124.9 / Roof_Back_Mid 103.5 / Roof_Back_Dark 81.6 / Roof_Back_Eave 80.1, area-weighted main roof mean 103.2 (G9 mean ≥ 95), darkest tile mean 80, brightest tile mean 176. Ink growth cap 0.045 m (measured 0.0450, 1082 clamped, 87 grounded, 2429 inner faces dropped), ink top clamped at 8.630 m.

## Collision and use

- Collision box: x -9.9..9.9, y 0..8.6, z -6.95..6.95 m — matches Bounds and part-table AABB.
- Game collision: existing override footprint [20, 14], clear [32, 30], pad 1.0, collide true, yOffset 0.0; mesh stays inside the 19.8 × 13.9 m envelope and does not move from its placed spot. `data/game/building_overrides.json` was not edited.
- Player use: Rogersville civic hall landmark (The Ledger); the columned portico, steps, front door, notice kiosk and clock gable are the visible front; body is solid.

## Sheet traps

- No text on any surface: clock has tick marks and hands only (12 ticks, 10:10, brass hub); notice board paper sheets are blank; pediment, entablature and doors are blank.
- Front elevation beats rear/three-quarter: 3 front windows (2 sheet-left, 1 sheet-right, all boarded), 3 east windows (middle boarded), 2 west windows, 1 green back door + 2 boarded back windows, gable louvers on both gables.
- Old-only parts dropped: flagpole stump, sandbag walls, flat roof, roof notice slab, belt course, 4th front window (Win_Front_R2).
- Footprint rule beats the sheet plan: 14.2 × 10.4 m plan would break the placement footprint [20, 14]; model is 19.8 × 13.9 m and heights are the sheet's own lines (eave ~3.1, ridge 7.9, gable peak 8.6).
- Notice kiosk is a free-standing ground prop at the front-left (x 6.65, z -5.44); its left post meets the porch slab edge at x 5.75 so it reads as one connected group.
- Near-black is banned: roof tiles stay in rust #742C2C..#B87054, hatch ink L 60+, darkest tile mean 102, ink is only the hull shell #2A1C14.
- Every hull part is at least 0.064 m thick; no thin 0.04 m sills, no detail parts.
- Roof strips, gables, pediment and bargeboards are closed convex prisms/extrusions (positive volume, every face outward — the pediment front cap is oriented outward so it renders lit cream, not backlit). The roof is 6 strips with the global 3-band gradient painted continuously across them (same 14 seam columns), so no band break shows at a strip join.
- Every part passes the AABB hidden-part rule of `tools/check_model_spec.py` and the convex-solid hidden test of `precheck_layout.py`.

## Old node name mapping (G14)

Old model `models/town-hall/town-hall.glb` (pre-rebuild, @@NOLD@@ `TownHall_*` nodes plus root `town-hall`). Every old node maps to the new node that carries its role; old flagpole and sandbag nodes are removed.

| Old node | New node / mesh | Note |
|---|---|---|
@@MAPPING@@

## Done when

- [ ] Bounds: x -9.9..9.9, y 0..8.6, z -6.95..6.95 m
- [ ] Collision box matches Bounds: x -9.9..9.9, y 0..8.6, z -6.95..6.95 m
- [ ] Budget: paint tris @@PAINT@@ / cap 6000; ink tris @@INK@@; total @@TOTAL@@ / cap 20000; draws 2 / max 3; materials 2 / max 2; atlas 1024 px; GLB < 1536 KB
- [ ] Hull manifest: @@NHULL@@ hull, 0 detail parts (@@NHULL@@ rows)

(GLASS parts: none. Paint tris @@PAINT@@ is inside the 2-band 3,000-5,500 range; GLB @@GLB@@ B = @@GLBKB@@ KB, measured by `precheck_layout.py`.)

## Region order (roof → doors → walls → ground)

1. Roof first (stage 1): rust metal roof strips Roof_Front, Roof_Front_Eave, Roof_Back, Roof_Back_Mid, Roof_Back_Dark, Roof_Back_Eave (19.8 m wide, 0.26 m thick, ridge 7.90, eaves 2.95; each strip is its own closed convex part so no eave lintel or vent sits inside a roof bounding box), Ridge_Cap, brick Gable_W/E triangles + 4 cream raking bargeboards, Chimney_W/E 0.80 × 1.92 × 0.80 at x ±6.80 z 2.40 on the rear slope with stone caps to 8.56, RoofVent_Louver / RoofVent_Capped, Louver_W/E 0.85 × 1.05 m in both gables, Pediment 11.5 m with clock, Portico_Roof_W/E slopes to y 8.60, Entablature 11.5 × 0.6 × 2.6 with 24 dentils, Gutter_F/B, Cornice_F/B, Downspout_W/E + Hopper_W/E — @@S1N@@ parts, @@S1T@@ tris. Checked against sheet 01/02/03/04/05.
2. Doors, windows, porch next (stage 2): Porch_Slab 11.5 × 0.54 × 2.0, Step_Mid (top 0.36) and Step_Low (top 0.18) 4.60 m wide, brick Pedestal_W/E + stone caps, 4 cream columns Col_L1/L2/R1/R2 (outer from y 0.96, inner from 0.54, to 3.30), sage double door Door_Leaf_L/R 0.98 × 2.40 m y 0.54..2.94 with cream frames, stone threshold, cream lintel, brass handles on the leaves, Back_Door + Rear_Stoop + Lintel_Back_Door, Lamp_Front/Lamp_Back on iron arms, 3 front windows + 3 east + 2 west + 2 back windows (8 of 10 boarded: Win_Front_L1/L2/R1, Win_E2, Win_B1/B2 with planks on the window tiles; Win_E1/Win_E3/Win_W1/Win_W2 glass), 10 stone lintels and 10 sills — @@S2N@@ parts, @@S2T@@ tris. Checked against sheet 01/03/04/06.
3. Walls (stage 3): Wall_Front / Wall_Back (19.2 × 3.20 × 0.30 at z -4.35 / 6.55), Wall_E / Wall_W (10.9 × 3.20 × 0.30 at x ±9.60), brick courses 12 rows — @@S3N@@ parts, @@S3T@@ tris. Checked against sheet 01/03/04.
4. Ground last (stage 4): stone Foundation / Foundation_B / Foundation_E / Foundation_W plinth y 0..0.30, Shoe_W/E downspout shoes, free-standing notice kiosk Notice_Post_A/B 0.14 × 2.20 m, Notice_Board 1.86 × 1.25 m (blank paper sheets), Notice_Roof_W/E rust gable — @@S4N@@ parts, @@S4T@@ tris. Checked against sheet 01.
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
