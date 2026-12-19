"""Generate models/specs/fire-station.md from layout.py + sheet facts."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, HERE)
import layout as L  # noqa: E402

OUT = os.path.join(REPO, "models", "specs", "fire-station.md")

# G14: every old model node name -> the new part node it maps to (or Paint)
OLD_TO_NEW = {
    "Base_Back": "Foundation", "Base_Front_C": "Foundation", "Base_Front_L": "Step_Ped_1",
    "Base_Front_R": "Step_Ped_2", "Base_Side_L": "Foundation", "Base_Side_R": "Foundation",
    "BayFrame_L_Head": "Lintel_Bay1", "BayFrame_L_Jamb_A": "Front_Corner_Pier",
    "BayFrame_L_Jamb_B": "Front_Pier_M", "BayFrame_R_Head": "Lintel_Bay2",
    "BayFrame_R_Jamb_A": "Front_Pier_M", "BayFrame_R_Jamb_B": "Front_Pier_E1",
    "Belt_Back": "Cornice_B", "Belt_Front": "Cornice_F", "Belt_Side_L": "Cornice_W",
    "Belt_Side_R": "Cornice_E",
    "Chimney_Body": "Paint", "Chimney_Cap": "Paint",
    "Chimney_Flue": "Paint",
    "Corner_B_L": "Front_Pier_E2", "Corner_B_R": "Parapet_W",
    "Corner_F_L": "Front_Corner_Pier", "Corner_F_R": "Front_Pier_E2",
    "Cornice_Back_L": "Cornice_B", "Cornice_Back_R": "Cornice_B",
    "Cornice_Front_L": "Cornice_F", "Cornice_Front_R": "Cornice_F",
    "Door_Back_Frame": "Back_Door", "Door_Back_Handle": "Back_Door",
    "Door_Back_Panel": "Back_Door", "Door_Side_Frame": "Side_Door_E1",
    "Door_Side_Handle": "Side_Door_E1", "Door_Side_Panel": "Side_Door_E1",
    "Door_Side_Stain": "Side_Door_E1",
    "Downspout_Back": "Downspout_E2", "Downspout_Back_Shoe": "Downspout_E2",
    "Downspout_Front": "Downspout_E1", "Downspout_Front_Shoe": "Downspout_E1",
    "Eave_Board_L": "Coping_F", "Eave_Board_R": "Coping_F",
    "Gable_Back": "Parapet_B", "Gable_Front": "Parapet_F",
    "Plaque_Backing": "Emblem_Board", "Plaque_Ridge": "Emblem_Board",
    "Plaque_Shield": "Emblem_Board",
    "Roof_L": "Roof_Flat", "Roof_R": "Roof_Flat", "Roof_Ridge": "Roof_Flat",
    "Tower_Band_Low": "Tower_Band", "Tower_Band_Top": "Tower_Band",
    "Tower_Cap": "Tower_Roof", "Tower_Hatch": "Tower_Hatch",
    "Tower_Hatch_Frame": "Tower_Hatch", "Tower_Roof": "Tower_Roof",
    "Tower_Shaft": "Tower_Shaft",
    "Wall_Back": "Wall_Back", "Wall_Front_Lintel_L": "Lintel_Bay1",
    "Wall_Front_Lintel_R": "Lintel_Bay2", "Wall_Front_Pier_C": "Front_Pier_M",
    "Wall_Front_Pier_L": "Front_Corner_Pier", "Wall_Front_Pier_R": "Front_Pier_E2",
    "Wall_Side_L": "Wall_W", "Wall_Side_R": "Wall_E",
    "Win_Back_A_Board": "Back_Win_1", "Win_Back_A_Frame": "Back_Win_1",
    "Win_Back_A_Glass": "Back_Win_1", "Win_Back_B_Board": "Back_Win_2",
    "Win_Back_B_Frame": "Back_Win_2", "Win_Back_B_Glass": "Back_Win_2",
    "Win_SideR_Board": "Win_E2",
}
for _n in range(1, 9):
    OLD_TO_NEW["Bay_L_SlatLine_%d" % _n] = "Bay1_Door"
for _n in range(1, 4):
    OLD_TO_NEW["Bay_R_SlatLine_%d" % _n] = "Bay2_RollDoor"
for _a in ("A", "B", "C"):
    OLD_TO_NEW["Bay_L_Stain_%s" % _a] = "Bay1_Door"
for _r in (1, 2):
    for _c in (1, 2, 3):
        OLD_TO_NEW["Bay_L_Window_%d_%d" % (_r, _c)] = "Bay1_Door"
for _a in ("A", "B", "C", "D", "E"):
    OLD_TO_NEW["BrickPatch_%s" % _a] = "Wall_Back"
for _s in ("L", "R"):
    for _n in range(1, 6):
        OLD_TO_NEW["Roof_Rib_%s_%d" % (_s, _n)] = "Roof_Flat"
        OLD_TO_NEW["Roof_Rust_%s%d" % (_s, _n if _n <= 2 else 1)] = "Roof_Flat"
for _n in range(1, 5):
    OLD_TO_NEW["Tower_Louver_F_Slat_%d" % _n] = "Tower_Vent_F"
    OLD_TO_NEW["Tower_Louver_L_Slat_%d" % _n] = "Tower_Vent"
    OLD_TO_NEW["Vent_Slat_%d" % _n] = "Louver_E"
for _a in ("A", "B"):
    for _p in ("Frame", "Glass", "Muntin_H", "Muntin_V", "Sill"):
        OLD_TO_NEW["Win_SideL_%s_%s" % (_a, _p)] = "Win_W1" if _a == "A" else "Win_W2"
        OLD_TO_NEW["Win_SideR_%s_%s" % (_a, _p)] = "Win_E1"
OLD_TO_NEW.update({
    "Bay_L_Curtain": "Bay1_Door", "Bay_L_Guide_A": "Bay1_Door", "Bay_L_Guide_B": "Bay1_Door",
    "Bay_L_Handle": "Bay1_Door", "Bay_L_Interior": "Bay1_Door", "Bay_L_Lock": "Bay1_Door",
    "Bay_R_Curtain_Top": "Bay2_RollDoor", "Bay_R_Dent_Stain": "Bay2_RollDoor",
    "Bay_R_Door_Dent": "Bay2_RollDoor", "Bay_R_Door_Torn": "Bay2_RollDoor",
    "Bay_R_Drum": "Bay2_RollDoor", "Bay_R_Guide_A": "Bay2_RollDoor",
    "Bay_R_Guide_B": "Bay2_RollDoor", "Bay_R_Interior": "Bay2_RollDoor",
    "Tower_Louver_F_Dark": "Tower_Vent_F", "Tower_Louver_L_Dark": "Tower_Vent",
    "Vent_Dark": "Louver_E", "Vent_Frame": "Louver_E", "Vent_Sill": "Louver_E",
})
# nodes the old model had that no longer exist in the Drive-sheet building
OLD_REMOVED = {
    "Chimney_Body", "Chimney_Cap", "Chimney_Flue",
    "Gable_Back", "Gable_Front", "Eave_Board_L", "Eave_Board_R",
    "Roof_L", "Roof_R", "Roof_Ridge",
}

old_names = ["FireStation_Base_Back", "FireStation_Base_Front_C", "FireStation_Base_Front_L",
             "FireStation_Base_Front_R", "FireStation_Base_Side_L", "FireStation_Base_Side_R"]
# full old node list (155 names) is read from the pre-rebuild GLB when present
OLD_GLB = os.path.join(REPO, ".game-cleanup", "models", "fire-station", "fire-station.glb")
if os.path.isfile(OLD_GLB):
    import json
    import struct
    _d = open(OLD_GLB, "rb").read()
    _jl = struct.unpack_from("<I", _d, 12)[0]
    _doc = json.loads(_d[20:20 + _jl])
    old_names = [n.get("name") for n in _doc.get("nodes", []) if n.get("name") != "fire-station"]
else:
    old_names = sorted("FireStation_" + k for k in OLD_TO_NEW)


def map_old(o):
    s = o[len("FireStation_"):] if o.startswith("FireStation_") else o
    if s in OLD_TO_NEW:
        return "FireStation_" + OLD_TO_NEW[s]
    return "FireStation_Paint"


def fmt(v):
    s = ("%.4f" % float(v)).rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def row(p):
    name, grp, size, pos, col, tris, kind, prm = p
    return "| %s_%s | %s | %s × %s × %s | %s, %s, %s | %s | %d | hull |" % (
        L.PREFIX, name, prm.get("desc", ""), fmt(size[0]), fmt(size[1]), fmt(size[2]),
        fmt(pos[0]), fmt(pos[1]), fmt(pos[2]), col, tris)


rows_md = "\n".join(row(p) for p in L.PARTS)
mapping_md = "\n".join("| `%s` | `%s` |%s" % (
    o, map_old(o), " old gable/roof node removed; merged into the flat-roof paint mesh"
    if (o[len("FireStation_"):] in OLD_REMOVED) else "") for o in old_names)
paint = sum(p[5] for p in L.PARTS)
ink = sum(p[5] for p in L.PARTS if p[0] in L.HULL_PARTS)
total = paint + ink
nparts = len(L.PARTS)
hull_list = ", ".join(L.PREFIX + "_" + n for n in L.HULL_PARTS)

text = """# fire-station

- **Ref:** Drive `roger-fire-station-ref-sheet.webp` (id `1D54sNciS1NDKbHiwgL3c37lF2VNlxebd`, sheet `001 ROGER - FIRE STATION`); repo `concept_art/buildings/fire-station.jpg` (older 5-view art). The Drive sheet wins where they disagree. **Id:** `fire-station` (placed in the frozen layout at anchor (2347.6, -2595), yaw 33.9 deg, footprint [16, 12], `collide: true`, `yOffset: 0.37` in `data/game/building_overrides.json`). **File:** `models/fire-station/fire-station.glb`.
- **One line:** Old town fire station No. 2 from the Drive sheet: weathered red brick two-bay station on a low concrete plinth, full 17.2 m front facade with bay 1 closed cream sectional door and bay 2 raised roll-up door with the dusty red truck inside, cream "FIRE STATION No. 2" sign board and red Maltese cross with round brass medallion on a cream plaque, stepped brick parapet with stone copings (SW pier 2.96 m, centre block 6.2 m, right step 0.9 m, SE pier 1.41 m), double grey-green pedestrian door with two concrete steps, upper window 1.5 x 1.85 m with proud stone lintel and sill, proud stone lintels and sills on all 8 windows and 5 person doors, brass wall lamp, red alarm box, black mailbox 0.55 x 0.45 m, conduit and junction box, rear-west hose tower with brick shaft, open gallery pipe railing, hooped drum, pyramidal slate roof on 4 posts and finial ball, east side service doors (door 1 green glazed, door 2 plain grey) with lamps and two 0.15 m treads each, high louver, grey diesel generator and horizontal fuel tank with surface rust, back door and two back windows with concrete step, west rear door next to the tower with concrete step, stone cornice, stained brick corners, two east downspouts with hoppers and shoes.
- **Class:** building
- **Ink thickness:** 0.030 m
- **Size (W × D × H):** 17.2 × 11.2 × 11.6 m
- **Bounds (x, y, z):** x -8.6..8.6, y 0..11.6, z -5.6..5.6 m
- **Collision box:** x -8.6..8.6, y 0..11.6, z -5.6..5.6 m

## Reference sheet (read view by view)

Sheet `001 ROGER - FIRE STATION` (1792 × 1344 webp). Sizes taken from the sheet and used here:

| Sheet panel | Sheet fact / size | Use in the model |
|---|---|---|
| 01 Front elevation (south) | width ≈ 18.4 m; parapet 6.48-7.92 m; tower 10.44-12.76 m | parapet 7.05 main, SW pier 2.96 m at 7.20, centre block 6.2 m at 7.90, right step 0.9 m at 7.60, SE pier 1.41 m at 7.35, tower top 11.60; width scaled to the footprint rule (below) |
| 01 Bays | two rectangular apparatus bays; fractions 0-33 % bay 1 (0.5 m corner pier), 33-41 % middle pier, 41-74 % bay 2, 74-100 % right section; sills at the apron, tops 4.25 m | on the 17.2 m front: bay 1 x 2.924..8.10 (0.5 m corner pier 8.10..8.60), pier x 1.548..2.924 (1.376 m), bay 2 x -4.128..1.548 (5.676 m), right section x -8.60..-4.128 (4.472 m); both bay openings y 0..4.25; roll door lower edge 2.90; bay lintels are proud stone bands y 4.25..4.47 |
| 01 Sign and emblem | cream sign about 10.1 × 0.65 m centred 6.3 m from the left corner at y 5.0-5.7; cream plaque 4.2 × 1.6 m above with a red Maltese cross (4 broad flared arms) and round brass medallion | Sign_Board 10.10 × 0.65 m at x 2.30 (6.3 m from left corner), y 5.025..5.675; Emblem_Board 4.10 × 1.61 m at x 2.00 (sheet 4.5-8.7, x -0.05..4.05), y 5.88..7.49 on the centre parapet block |
| 01 Right bay pier | pedestrian double door 1.85 m (two 0.9 m leaves) with 2 concrete steps, wall lamp, red alarm box 0.9 × 0.7 m at y 0.9-1.6 left of door, black mailbox right of door, junction box and conduit, upper window 1.5 × 1.85 m incl. proud stone lintel and sill at y 4.45-6.30 (glass 1.2 × 1.25), x 15.0-16.5 | Ped_Door_A/B 0.90 × 2.20 m each, Step_Ped_1/2, Lintel_Ped, Sill_Ped, Lamp_Front, Alarm_Box, Mailbox_Black 0.55 × 0.45 m at x -7.92, Junction_Box, Conduit_F, Win_Front_Up (glass 1.2 × 1.25 at 4.75-6.00) + Win_Front_Up_Board + proud stone Win_Front_Up_Lintel/Sill; grey Electric_Box on the east wall low near the rear door |
| 02 Three-quarter (SW corner) | red brick with stained corner bricks (no cream quoins), hose tower at the rear corner: brick shaft, open gallery with 1.0 m pipe railing, hooped drum about 1.7 m dia × 1.6 m, pyramidal slate roof on 4 posts with finial rod and ball | tower centre x 7.03, z 4.10: shaft 0..8.60 (2.86 wide × 2.60 deep), stone band 8.60..8.90, deck 8.90..9.06, railing top 10.06 (8 posts, top + mid rail), drum 9.06..10.66 with 3 hoops, roof posts 9.06..10.76, pyramid 10.76..11.48, finial rod + ball to 11.60; high louvers 0.9 × 0.9 m with 6 slats at y 7.75-8.65 on west and front faces, west hatch 0.6 × 0.8 m at y 2.6-3.4, low west vent 0.4 × 0.5 m at 4.2 m |
| 03 Side elevation (east) + training yard | length ≈ 16.1 m; service door + lamp near front, high louver 0.5 × 0.6 m at 4.6-5.2 m, two tall ground windows, grey diesel generator box, horizontal diesel tank on two saddles, second door (plain grey) + lamp near rear, downspouts with hopper heads and shoes | east wall depth 9.8 m: Side_Door_E1 (z -3.75) + Lamp_E, Louver_E at z -2.60 y 4.60..5.20, Win_E1/E2 (z 0.45, 2.05) with proud stone lintels/sills, Generator 1.05 × 1.36 × 1.70 m, Tank 1.10 × 1.05 × 2.60 m on Saddle_1/2 + Tank_Cap, Side_Door_E2 (z 3.75, grey) + Lamp_E2 with two 0.15 m treads (Step_E1/E1b_Low, Step_E2/E2b_Low), Downspout_E1 (SE corner, edge 0.06 m from the wing corner) / E2 + Hopper_E1/E2 + shoes; training yard is not part of the building (see Sheet traps) |
| 01/02 other wall openings | back wall door FS-44 1.0 × 2.1 m at x -4.10..-3.10 and two windows 0.74 × 0.84 m at x 2.93..3.67 and x -0.97..-0.23; west wall rear door FS-43 1.0 × 2.1 m next to the tower | Back_Door, Back_Win_1, Back_Win_2 on the back wall (z 4.97) with proud stone lintels/sills and Step_Back; Rear_Door_W at z 1.95, x 7.57 with lintel/sill and Step_Rear_W; Win_W3 small high window 0.55 × 0.65 m at y 4.20-4.85 near the tower (z 1.85) with lintel/sill |
| 06 Palette | brick red, bay-door cream, truck red faded, concrete grey, brass | darkened flat band ramps so the atlas mean sits in the 100-110 gate: brick #B8604C / #9C4838 / #7A362A, cream #ACA086 / #8E826A / #6C6250, concrete #94928A / #78766E / #5C5B55, slate #9AA1A7 / #80878D / #666D73, steel #949791 / #747772 / #565954, brass #C29E52 / #A27E38 / #745A28, truck #BC6652 / #A04A3C / #7A342A, glass #6A7882 / #4E5C66 / #38434B, door #96A28E / #7A8674 / #5C6858, red #CA6654 / #AA4436 / #843228 |

Drive sheet vs repo concept art (`concept_art/buildings/fire-station.jpg`): the repo art shows a gabled/sloped roof, chimney, arched bay openings and a tall left tower. The Drive sheet shows a flat roof behind a stepped parapet, rectangular sectional and roll-up bay doors, the cream "FIRE STATION No. 2" board with a Maltese-cross plaque, a rear-west hose tower with open gallery, drum and slate pyramid roof, and the east-side generator and fuel tank. The Drive sheet wins on all of these and the model follows it.

Footprint conflict: the sheet plan is 18.4 × 16.1 m, but the building must not move in the frozen layout and must stay within 10% of the old model (17.186 × 11.14 m) and the README ground footprint (16 × 12 m). The footprint rule wins: the model is 17.2 × 11.2 m (old 17.186 × 11.14: +0.08% / +0.54%; README 16 × 12: +7.5% / -6.7%). The front facade spans the full 17.2 m footprint width so the sheet fractions (0-33 / 33-41 / 41-74 / 74-100 %) apply directly; the body side walls stay 9.8 m deep with the sheet's side-wall sequence (door, generator, tank, windows, door). Heights follow the sheet height window: parapet blocks 7.20-7.90 m, tower top 11.60 m.

## Size, grid, origin

- W × D × H: 17.2 × 11.2 × 11.6 m (header = part-table bounds = collision box = Done-when bounds).
- Footprint 17.2 × 11.2 m (bounds x ±8.6, z ±5.6): front facade x ±8.6 at z -4.9..-4.55 (corner wings 1.1 m beyond the body side walls at x ±7.5); body walls 15.0 × 9.8 m at x ±7.5, z ±4.9; footprint is reached by the front facade/cornice/copings (x ±8.6), the front pedestrian steps (z -5.6), the rear-west tower (z +5.6), and the east generator/tank/pad (x -8.6). Roof deck y 6.55..6.75, cornice 6.55..6.80, main parapet to 7.05, stepped blocks to 7.20 / 7.90 / 7.60 / 7.40, tower apex 11.48, finial ball top 11.60.
- Origin: ground centre of the footprint, front -Z (+Y up; Blender front +Y). Root node `fire-station`. Front facade faces -Z; tower at +X +Z.
- **Mesh nodes (2 draws):** `FireStation_Paint`, `FireStation_ink`. Node contract: root `fire-station`, paint mesh `FireStation_Paint`, ink mesh `FireStation_ink`; preserved source names `FireStation_<Part>` for all @@NPARTS@@ parts. The game loads `models/fire-station/fire-station.glb` through `data/game/building_overrides.json` (no per-part node names read).
- Placement unchanged: anchor (2347.6, -2595), yaw 33.9 deg, footprint [16, 12], collide true, yOffset 0.37. Model origin at ground centre (y 0) as before (old model bounds x -8.581..8.605, y 0..8.96, z -5.57..5.57).

## Parts (painted mesh `FireStation_Paint`, one atlas `mat_fire-station`, 1024 px; hull rule in Ink)
### FireStation_Paint

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
@@ROWS@@

## Ink (all hulled parts, class thickness 0.030 m)

- **Ink mesh:** `FireStation_ink`
- Solidify 0.030 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Class ink thickness from `models/STYLE_BLENDER.md` (building = 0.030 m).
- **Hull manifest:** @@NHULL@@ hull, 0 detail parts (@@NHULL@@ rows). Hull: @@HULL@@. Detail: none.
- Hull rule: every `hull` row has min dimension ≥ 0.064 m (2 × 0.030 m ink + 0.004 m painted core); thin parts at the limit: finial rod 0.07 m, conduit 0.08 m, rails 0.08-0.09 m, downspouts 0.12 m, boxes/doors/sign/emblem 0.12-0.16 m, steps 0.27 m.
- Ink material `ink`: base #2A1C14, roughness 1.0, metallic 0, specular 0, emission 0, alpha 1, backface culling ON, no `COLOR_0`. Paint `Col` (Byte Color, Face Corner) holds the 3 value steps: light (1.00, 1.00, 1.00) for d ≥ 0.20, mid (0.80, 0.75, 0.68) for -0.25 ≤ d < 0.20, dark (0.56, 0.46, 0.38) for d < -0.25, d = dot(face normal, normalize(0.4, 0.5, 0.75)).
- Painted material `mat_fire-station`: one 1024 px sRGB hand-painted atlas `models/fire-station/fire-station-paint.png`, @@NPARTS@@ tiles sized to the main face aspect (one per part; wall 240 × 160, roof 256 × 160, strip tiles 512/480/320 × 16 px for copings, parapets, cornices and lintels, Sign_Board 512 × 48, Emblem_Board 176 × 72, Bay2_RollDoor 224 × 48); every face is mapped with one uniform texel scale in u and v (constant texel density, measured on the GLB: UV anisotropy median 1.00, max 1.41); every tile is built from 3 flat value steps plus clean ordered parallel hatch on the dark step only, with flat accent colours for functional details (glass, lettering, brass, bay digits); no dots, leaf blobs, scratches or streaks; palette from sheet 06; lettering only from the sheet's own sign art ("FIRE STATION No. 2", bay digits "1" and "2"); roughness 0.95, metallic 0, specular 0.10, doubleSided true, atlas multiplied by paint `Col`, no other maps. Atlas gate: PIL L min ≥ 44 (hard; measured 50), atlas mean 100.0-110.0 (hard 95-115; measured 107.2), roof tiles Roof_Flat / Tower_Roof min 93, mean 135.1 / 132.4 (G9, hatch ink L 92), bay 2 recess tiles Bay2_Wall_A/B, Bay2_Back, Bay2_Ceiling mean L 65.8-67.2 (≤ 70; painted hose rack and red coil on Bay2_Wall_A), other tiles ≥ 98; max distinct RGB values per tile 9, lowest top-6 share 87 % (Truck_Body). Ink growth cap 0.045 m (measured 0.0450, 1204 clamped, 102 grounded), ink top clamped at 11.630 m.

## Collision and use

- Collision box: x -8.6..8.6, y 0..11.6, z -5.6..5.6 m — matches Bounds and part-table AABB.
- Game collision: existing override footprint [16, 12], clear [76, 40], pad 1.0, collide true, `yOffset` 0.37; mesh stays inside the 17.2 × 11.2 m envelope and does not move from its placed spot.
- Player use: old town fire station landmark, T1 building, visible from the street with the hose tower reading as a route marker; front bays face the street on -Z, east side (generator, fuel tank, service doors) is the public side, training yard is not modelled.

## Sheet traps

- Drive sheet beats repo concept art: flat roof behind a stepped parapet with stone copings (not gable/chimney), rectangular bay openings with sills at the apron and tops at 4.25 m (not arched), hose tower at rear-west corner with open gallery railing, hooped drum and slate pyramid roof on 4 posts + finial (not a chunky left front tower), stained brick corners (no cream quoin strips), training yard and fence excluded.
- Footprint rule beats sheet plan: 18.4 × 16.1 m sheet plan would break the 10% footprint rule; model stays 17.2 × 11.2 m, unchanged placement. Height window from the sheet: parapet 6.48-7.92 m (model 7.05 main, blocks 7.20 / 7.90 / 7.60 / 7.40), tower 10.44-12.76 m (model apex 11.48, finial ball 11.60).
- No baked apron or training yard: the sheet's front concrete apron with yellow lines and the chain-link training yard with low walls/props are ground dressing, not building geometry. Ground parts are the low concrete plinth (`Foundation`, top 0.20 m, no front protrusion), the two pedestrian door steps (`Step_Ped_1/2`, z to -5.60), the two east door steps, the generator pad, the tank saddles and the tank cap. No yellow line paint, no fence, no flag.
- Lettering only from the sheet's own sign art: "FIRE STATION" + red "No. 2" on the sign board and "1" / "2" on the bay doors; the emblem is a red Maltese cross with a round brass medallion (no text).
- Ink at 0.030 m: every hull part is at least 0.064 m thick; thin trim is hulled at 0.07-0.16 m, not detail.
- Tower is not floating: shaft runs from ground y 0 to 8.60 through the roof; band, deck, railing posts/rails, drum/hoops, roof posts, pyramid roof and finial stack in 0.02 m contact; no hidden parts (interior bay 2 room is built from separate wall/ceiling boxes, not one enclosing box).
- Interior bay 2 is a real opening with its own floor (plinth top), walls, back wall, ceiling and a dusty truck silhouette; bay 1 is closed; bay 2 roll door is raised to 2.90 m with the truck visible below.
- Near-black is banned: slate roofs stay in slate grey #666D73..#9AA1A7, interior bay tile #56483E..#907E6C, mailbox #484A4C..#7E8082, ink is only the hull shell #2A1C14.
- Front facade is 17.2 m wide to carry the sheet fractions; the side walls stay 15.0 m at x ±7.5, so the front corners form 1.1 m corner wings with roof fillers `Roof_Wing_A/B` — this keeps the footprint, the bay positions and the east generator/tank all unchanged.

## Old node name mapping (G14)

Old model `models/fire-station/fire-station.glb` (pre-rebuild, 155 `FireStation_*` nodes plus root `fire-station`). Every old node maps to the new node that carries its role; old gable/roof/chimney nodes are removed and their role is merged into the flat-roof paint mesh.

| Old node | New node / mesh | Note |
|---|---|---|
@@MAPPING@@

## Done when

- [ ] Bounds: x -8.6..8.6, y 0..11.6, z -5.6..5.6 m
- [ ] Collision box matches Bounds: x -8.6..8.6, y 0..11.6, z -5.6..5.6 m
- [ ] Budget: paint tris @@PAINT@@ / cap 6000; ink tris @@INK@@; total @@TOTAL@@ / cap 20000; draws 2 / max 3; materials 2 / max 2; atlas 1024 px; GLB < 1536 KB
- [ ] Hull manifest: @@NHULL@@ hull, 0 detail parts (@@NHULL@@ rows)

## Region order (roof → doors → walls → ground)

1. Roof first: flat roof deck + corner fillers, cornice ring, brick parapet rim with stone copings, stepped parapet blocks (SW pier 2.96 m at 7.20, centre 6.2 m at 7.90, right step 0.9 m centred -4.44 at 7.60, SE pier 1.41 m at 7.35) with stone copings, hose tower (shaft 2.86 × 2.60 × 8.60, band, gallery deck, 8 pipe railing posts, top + mid rails, hooped drum, 4 roof posts, slate pyramid roof, finial rod + ball, high vents 0.9 × 0.9 at 7.75-8.65 on west and front faces, west hatch 0.6 × 0.8 at 2.6-3.4, low west vent 0.4 × 0.5 at 4.2) — 57 parts, 1380 tris. Checked against sheet 01/02.
2. Doors next: bay 1 sectional door, bay 2 roll-up door (lower edge 2.90, 2 rows of 5 panels, 2 in the lower row, curved bottom edge) with dark bay 2 interior (tiles L ≤ 70, hose rack and red coil on the west wall) and truck, double pedestrian door with two concrete steps and lintel/sill, upper window 1.5 × 1.85 m incl. proud stone lintel and sill (glass 1.2 × 1.25), lamp, alarm box 0.9 × 0.7 m, black mailbox 0.55 × 0.45 m, junction box + conduit, bay head lamps on the lintel band y 4.25-4.55, sign board 10.1 × 0.65 m, emblem plaque 4.1 × 1.61 m with Maltese cross, east side doors 1 (green glazed) and 2 (plain grey) + two lamps, east high louver, east electric box, west tall windows and small high window 0.55 × 0.65 at 4.20-4.85, west rear door FS-43 next to tower, east downspouts with hoppers and shoes, back door FS-44 and two back windows, proud stone lintels and sills on all 8 windows and 5 person doors, concrete steps at the east, west and back doors — 72 parts, 1352 tris. Checked against sheet 01/02/03.
3. Walls: front piers and headers on the 17.2 m facade, proud stone bay lintels, east/west/back walls (stained brick corners, no quoins) — 13 parts, 856 tris. Checked against sheet 01/02/03.
4. Ground last: low concrete plinth (no apron), two pedestrian steps, two-tread east door steps (0.15 + 0.15 m), west rear and back door steps, generator pad and generator, tank saddles, fuel tank and cap; steps/pad are mid + dark band with hatch on the dark band only — 13 parts, 216 tris. Checked against sheet 01/03.
"""
text = (text.replace("@@ROWS@@", rows_md).replace("@@HULL@@", hull_list)
        .replace("@@PAINT@@", str(paint)).replace("@@INK@@", str(ink)).replace("@@TOTAL@@", str(total))
        .replace("@@NPARTS@@", str(nparts)).replace("@@NHULL@@", str(len(L.HULL_PARTS)))
        .replace("@@MAPPING@@", mapping_md))

with open(OUT, "w", encoding="utf-8", newline="\n") as f:
    f.write(text)
print("WROTE", OUT, len(text), "chars; paint", paint, "ink", ink, "total", total,
      "parts", nparts, "old nodes", len(old_names))
