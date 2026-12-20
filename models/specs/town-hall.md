# town-hall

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
| 01 Front elevation | eave 5.6 m, ridge 8.6-8.8 m, clock gable peak 8.8 m, door ht 2.4 m, step rise 0.18 m; 11.5 m wide clock-gable portico; 4 columns; 3 windows (2 left, 1 right); free-standing notice kiosk at ground front-left; 1 chimney behind the ridge | eave y 5.60, ridge 8.70, pediment apex 8.80, door opening 2.40 m (y 0.72..3.12), 4 risers at 0.18 to slab 0.72; portico x ±5.75, entablature y 4.60..5.30; columns 3.60 m at x ±4.80 / ±2.00, bases y 0.72, z -6.60; Win_Front_L1 (x 7.44), Win_Front_L2 (x 5.00, 2 diagonal planks), Win_Front_R1 (x -7.03, 2 X planks); notice kiosk x 8.10, z -3.75; Chimney (-5.86, 4.05) caps to 8.60 |
| 02 Clock gable detail | cream tympanum, 24-dentil band, raking cornice, round clock dia 1.85 m, numerals XII/III/VI/IX, tick marks, hands at 10:10 (numerals allowed by ruling) | Pediment 11.5 m wide, base y 5.20, apex 8.80, 0.20 m thick at z -7.20..-7.00; clock centre (0, 6.55) dia 1.85 m painted on the pediment tile (384 × 117 px, 33.4 px/m both axes; XII/III/VI/IX, 12 ticks, hands at 10:10, brass hub); Entablature 11.50 × 0.70 × 2.60 at y 4.60..5.30 with 24 painted dentils |
| 03 East side elevation | 3 tall windows (middle boarded), gable louver vent, 1 chimney + roof vent, gutter, one downspout at the back-right corner | Win_E1 (z -0.70, plain), Win_E2 (z 1.98, boarded X), Win_E3 (z 4.66, plain); Louver_E 0.14 × 1.10 × 0.90 m (8 slats) at y 7.00 z 1.45; Cornice_E 0.35 × 0.45 m; Downspout_E 0.09 dia, 5.50 m at x -9.03, z 6.36 with Hopper_E (y 5.29..5.55, z 6.09..6.37) and Shoe_E |
| 03 West side elevation | 2 tall windows, gable louver vent, no downspout | Win_W1 (z -0.70), Win_W2 (z 4.66; ruled target 4.71, placed at 4.66 = -0.05 m from the ruled coordinate after the z origin shift; axis-relative 4.91), both plain; Louver_W 0.9 × 1.1 m (8 slats) at y 7.00; Cornice_W 0.35 × 0.45 m; no downspout on the west side |
| 04 Rear elevation | sage-green back door, 2 boarded tall windows, gooseneck wall lantern, 1 downspout, 1 chimney, 1 roof vent | Back_Door 1.80 × 2.40 m at x 0, z 6.30 with Back_Surround 2.1 × 3.0 and Rear_Stoop 2.50 × 0.90 (3 risers, top 0.54); Win_B1 (x 5.68, 3 diagonal planks) and Win_B2 (x -6.17, 2 X planks) boarded; Lamp_Back gooseneck 0.5 m at x -2.03, body mounted at y 2.40; RoofVent 0.8 × 0.8 × 1.0 at (-0.84, 2.97); Chimney at (-5.86, 4.05) |
| 05 Roof / three-quarter | rust standing-seam metal roof, ridge cap, cream raking bargeboards, brick gables, 1 chimney with stone cap, 1 roof vent | rust slopes 20.1 m wide × 0.26 m thick at x ±10.05, ridge (y 8.70, z 1.45), eave 5.60 at z -3.85 / +6.70: Roof_Front z -3.85..1.45 (one part, 320 × 98 px tile); rear slope z 1.45..6.70 in 3 standing-seam panels split at x -5.60 and x -1.00 (Roof_Back_A x -10.05..-5.60, Roof_Back_B x -5.60..-1.00, Roof_Back_C x -1.00..10.05; tiles 72 × 97, 74 × 97, 176 × 97 px), each tile carries the full 3-band ramp (light at ridge, mid, dark at eave) and ordered hatch on the dark band only, bands align across the two joints; Ridge_Cap 20.1 × 0.14 × 0.25 at y 8.70; Gable_W/E brick triangles (base 5.60, apex 8.64); 4 cream bargeboards Gable_Trim_WF/WB/EF/EB; Gutter_F/B 19.2 m at y 5.55 |
| 06 Palette swatches 01-07 | #A85A44 / #8F4A38 brick, #E8DCC3 cream, #C05B41 roof, #7A8A6E sage, #B87D5B wood, #CFC7B8 stone, #3F5560 glass; #C29A46 brass | flat band ramps darkened so the atlas mean sits in the 95-115 gate: brick (186,98,76)/(152,72,56)/(118,54,42), cream (214,202,174)/(182,170,142)/(138,128,106), roof (184,112,84)/(152,88,62)/(116,64,44) with roof hatch ink (96,54,36), stone (182,176,162)/(150,145,134)/(114,110,102), sage (150,162,142)/(122,134,116)/(92,104,88), wood (188,142,106)/(156,110,78)/(120,82,56), glass (63,85,96) ramp, brass (194,154,70) ramp |

Judge rulings override the sheet where they differ: front elevation gives 3 front windows (2 sheet-left, 1 sheet-right, all boarded); side elevation gives 3 east and 2 west windows; clock numerals are allowed (XII/III/VI/IX). No other text anywhere: notice board paper sheets are blank, doors and entablature are blank.

## Size, grid, origin

- W × D × H: 20.1 × 14.4 × 8.8 m (header = part-table bounds = collision box = Done-when bounds; inside the G11 window 18.0-22.0 × 12.6-15.4 and top gate 7.74-9.46).
- Footprint 20.1 × 14.4 m (bounds x -10.05..10.05, z -7.20..7.20): roof slabs x ±10.05, z -3.85..6.70, ridge z 1.45 y 8.70, eaves y 5.60; walls x ±9.6, front face z -3.40, back face z 6.30, wall top 5.60; portico x ±5.75 from z -7.20 to the front wall, pediment apex 8.80; stair and kiosk reach z -7.20; porch slab top 0.72; plinth y 0..0.55; kiosk roof reaches x 10.05 = main roof edge. Old model was 20 × 14 × 9 m and the README row [20, 14]; 20.1 × 14.4 fits inside that gate window (web/building_overrides.js warns only when ratio < 0.5 or > 2; 20.1/20 = 1.005) and the placement row is unchanged.
- Origin: ground centre of the bounding box (check_model_spec origin rule, tol 0.002 m), front -Z (+Y up; Blender front +Y). Root node `town-hall`. **Axis note:** the building axis is at x 0 (so the `_L`/`_R` pairs mirror about x 0 for audit R01); the model is shifted -0.25 m in z so the stair (z -7.20) and back stoop (z +7.20) balance. Part-table Pos coordinates are model coordinates (origin = bbox centre); sheet/ruling coordinates measured from the building axis differ only in z by +0.25 (e.g. chimney z 4.05 = axis 4.30, vent z 2.97 = axis 3.22, downspout z 6.36 = axis 6.61, front wall face z -3.40). Front facade faces -Z; the rear stoop and back door face +Z; sheet-left is +X.
- **Mesh nodes (2 draws):** `TownHall_Paint`, `TownHall_ink`. Node contract: root `town-hall`, paint mesh `TownHall_Paint`, ink mesh `TownHall_ink`; preserved source names `TownHall_<Part>` for all 106 parts. The game loads `models/town-hall/town-hall.glb` through `data/game/building_overrides.json` (no per-part node names read).

## Parts (painted mesh `TownHall_Paint`, one atlas `mat_town-hall`, 1024 px; hull rule in Ink)
### TownHall_Paint

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| TownHall_Roof_Front | rust metal front roof slope z -3.60..1.70, ridge y 8.70 down to eave y 5.60, x -10.05..10.05; 3 bands + ordered hatch on the dark band | 20.1 × 3.36 × 5.3 | 0, 7.02, -1.2 | #C05B41 | 148 | hull |
| TownHall_Roof_Back_A | rust metal rear roof slope panel A, x -10.05..-5.60, z 1.70..6.95, ridge y 8.70 down to eave 5.60; 3 bands + ordered hatch on the dark band | 4.45 × 3.36 × 5.25 | -7.825, 7.02, 4.075 | #C05B41 | 52 | hull |
| TownHall_Roof_Back_B | rust metal rear roof slope panel B, x -5.60..-1.00, z 1.70..6.95, ridge y 8.70 down to eave 5.60; 3 bands + ordered hatch on the dark band | 4.6 × 3.36 × 5.25 | -3.3, 7.02, 4.075 | #C05B41 | 52 | hull |
| TownHall_Roof_Back_C | rust metal rear roof slope panel C, x -1.00..10.05, z 1.70..6.95, ridge y 8.70 down to eave 5.60; 3 bands + ordered hatch on the dark band | 11.05 × 3.36 × 5.25 | 4.525, 7.02, 4.075 | #C05B41 | 116 | hull |
| TownHall_Ridge_Cap | rust metal ridge cap along x at y 8.63-8.77, z 1.575-1.825, width 0.25 | 20.1 × 0.14 × 0.25 | 0, 8.7, 1.45 | #C05B41 | 40 | hull |
| TownHall_Gable_W | west gable brick triangle, base y 5.60 at z -3.15..6.55, apex z 1.70 at 8.64 | 0.3 × 3.04 × 9.7 | 9.45, 7.12, 1.45 | #A85A44 | 62 | hull |
| TownHall_Gable_E | east gable brick triangle, base y 5.60, apex z 1.70 at 8.64 | 0.3 × 3.04 × 9.7 | -9.45, 7.12, 1.45 | #A85A44 | 62 | hull |
| TownHall_Gable_Trim_WF | cream raking bargeboard at the west roof edge, front slope | 0.24 × 3.4308 × 5.25 | 9.92, 7.0446, -1.175 | #E8DCC3 | 68 | hull |
| TownHall_Gable_Trim_WB | cream raking bargeboard at the west roof edge, back slope | 0.24 × 3.3124 × 5 | 9.92, 7.1038, 3.95 | #E8DCC3 | 68 | hull |
| TownHall_Gable_Trim_EF | cream raking bargeboard at the east roof edge, front slope | 0.24 × 3.4308 × 5.25 | -9.92, 7.0446, -1.175 | #E8DCC3 | 68 | hull |
| TownHall_Gable_Trim_EB | cream raking bargeboard at the east roof edge, back slope | 0.24 × 3.3124 × 5 | -9.92, 7.1038, 3.95 | #E8DCC3 | 68 | hull |
| TownHall_Chimney | one brick chimney 0.75 x 0.75 on the rear roof slope at x -5.86, z 4.30, y 6.75-8.48 | 0.75 × 1.73 × 0.75 | -5.86, 7.615, 4.05 | #A85A44 | 88 | hull |
| TownHall_Chimney_Cap | stone chimney cap 0.95 x 0.95 x 0.12, top 8.60 m | 0.95 × 0.12 × 0.95 | -5.86, 8.54, 4.05 | #CFC7B8 | 12 | hull |
| TownHall_RoofVent | one square louvered roof vent 0.80 x 0.80 x 1.00 on the rear slope at x -0.84, z 3.22, y 7.45-8.45 | 0.8 × 1 × 0.8 | -0.84, 7.95, 2.97 | #8A8172 | 40 | hull |
| TownHall_Louver_W | west gable louver vent 0.90 x 1.10 m (8 slats) at y 6.45-7.55, z 1.70 | 0.14 × 1.1 × 0.9 | 9.63, 7, 1.45 | #8A8172 | 20 | hull |
| TownHall_Louver_E | east gable louver vent 0.90 x 1.10 m (8 slats) at y 6.45-7.55, z 1.70 | 0.14 × 1.1 × 0.9 | -9.63, 7, 1.45 | #8A8172 | 20 | hull |
| TownHall_Pediment | cream pediment tympanum 11.5 m wide, base y 5.20, apex y 8.80, height 3.60; clock dia 1.85 m centre (0, 6.55) stopped at 10:10 | 11.5 × 3.6 × 0.2 | 0, 7, -7.1 | #E8DCC3 | 8 | hull |
| TownHall_Portico_Roof_W | rust metal west portico roof slope, ridge (0, 8.80) down to x 6.00 at y 5.30 | 6 × 3.76 × 3.75 | 3, 6.92, -5.325 | #C05B41 | 28 | hull |
| TownHall_Portico_Roof_E | rust metal east portico roof slope, ridge (0, 8.80) down to x -6.00 at y 5.30 | 6 × 3.76 × 3.75 | -3, 6.92, -5.325 | #C05B41 | 28 | hull |
| TownHall_Entablature | cream portico entablature / porch ceiling 11.5 x 0.70 x 2.6 m, y 4.60-5.30, dentil band front | 11.5 × 0.7 × 2.6 | 0, 4.95, -5.9 | #E8DCC3 | 56 | hull |
| TownHall_Gutter_F | front eave gutter under the roof edge, z -3.62..-3.42, y 5.55 | 19.2 × 0.16 × 0.2 | 0, 5.55, -3.77 | #8A8D89 | 40 | hull |
| TownHall_Gutter_B | back eave gutter under the roof edge, z 6.75..6.95, y 5.55 | 19.2 × 0.16 × 0.2 | 0, 5.55, 6.6 | #8A8D89 | 40 | hull |
| TownHall_Cornice_F | cream eave cornice with dentils, front, 0.35 h x 0.45 d, y 5.25-5.60, z -3.60..-3.15 | 19.2 × 0.35 × 0.45 | 0, 5.425, -3.625 | #E8DCC3 | 72 | hull |
| TownHall_Cornice_B | cream eave cornice with dentils, back, 0.35 h x 0.45 d, y 5.25-5.60, z 6.50..6.95 | 19.2 × 0.35 × 0.45 | 0, 5.425, 6.475 | #E8DCC3 | 72 | hull |
| TownHall_Cornice_E | cream eave cornice with dentils, east side, 0.35 h x 0.45 d, x -10.05..-9.60, z -3.15..6.55 | 0.45 × 0.35 × 9.7 | -9.825, 5.425, 1.45 | #E8DCC3 | 72 | hull |
| TownHall_Cornice_W | cream eave cornice with dentils, west side, 0.35 h x 0.45 d, x 9.60..10.05, z -3.15..6.55 | 0.45 × 0.35 × 9.7 | 9.825, 5.425, 1.45 | #E8DCC3 | 72 | hull |
| TownHall_Downspout_E | one back-right downspout run, dia 0.09, 5.50 m high, at x -9.03, z 6.61 | 0.09 × 5.5 × 0.09 | -9.03, 2.75, 6.36 | #8A8D89 | 36 | hull |
| TownHall_Hopper_E | downspout hopper head at the top of the back-right run, off the back gutter, in front of the cornice run (z 6.34..6.62) | 0.24 × 0.26 × 0.28 | -9.03, 5.42, 6.23 | #8A8D89 | 12 | hull |
| TownHall_Porch_Slab | stone portico floor slab, top 0.72 m, x -5.135..5.135, z -5.75..-3.15 (depth 2.60) | 10.27 × 0.72 × 2.6 | 0, 0.36, -4.7 | #CFC7B8 | 72 | hull |
| TownHall_Step_Low | lowest front stone step 9.66 w x 0.40 d, top 0.18 m, z -6.95..-6.55 | 9.66 × 0.18 × 0.4 | 0, 0.09, -7 | #CFC7B8 | 40 | hull |
| TownHall_Step_Mid | middle front stone step 9.66 w x 0.40 d, top 0.36 m, z -6.55..-6.15 | 9.66 × 0.36 × 0.4 | 0, 0.18, -6.6 | #CFC7B8 | 40 | hull |
| TownHall_Step_High | upper front stone step 9.66 w x 0.40 d, top 0.54 m, z -6.15..-5.75; slab top 0.72 is the 4th riser | 9.66 × 0.54 × 0.4 | 0, 0.27, -6.2 | #CFC7B8 | 40 | hull |
| TownHall_Pedestal_W | brick column pedestal under outer west column at x 4.80, z -6.35, y 0-0.72 (flush with porch slab) | 0.9 × 0.72 × 0.9 | 4.8, 0.36, -6.6 | #A85A44 | 72 | hull |
| TownHall_Pedestal_E | brick column pedestal under outer east column at x -4.80, z -6.35, y 0-0.72 | 0.9 × 0.72 × 0.9 | -4.8, 0.36, -6.6 | #A85A44 | 72 | hull |
| TownHall_Col_L1 | cream portico column L1 (outer left), 3.60 m tall on base 0.72 (0.72-4.32), z -6.35 | 0.5 × 3.6 × 0.5 | 4.8, 2.52, -6.6 | #E8DCC3 | 48 | hull |
| TownHall_Col_L2 | cream portico column L2 (inner left), 3.60 m tall on base 0.72 (0.72-4.32), z -6.35 | 0.5 × 3.6 × 0.5 | 2, 2.52, -6.6 | #E8DCC3 | 48 | hull |
| TownHall_Col_R1 | cream portico column R1 (inner right), 3.60 m tall on base 0.72 (0.72-4.32), z -6.35 | 0.5 × 3.6 × 0.5 | -2, 2.52, -6.6 | #E8DCC3 | 48 | hull |
| TownHall_Col_R2 | cream portico column R2 (outer right), 3.60 m tall on base 0.72 (0.72-4.32), z -6.35 | 0.5 × 3.6 × 0.5 | -4.8, 2.52, -6.6 | #E8DCC3 | 48 | hull |
| TownHall_ColCap_L1 | column capital block L1 0.60 x 0.28 x 0.60, y 4.32-4.60 up to the entablature | 0.6 × 0.28 × 0.6 | 4.8, 4.46, -6.6 | #E8DCC3 | 12 | hull |
| TownHall_ColCap_L2 | column capital block L2 0.60 x 0.28 x 0.60, y 4.32-4.60 | 0.6 × 0.28 × 0.6 | 2, 4.46, -6.6 | #E8DCC3 | 12 | hull |
| TownHall_ColCap_R1 | column capital block R1 0.60 x 0.28 x 0.60, y 4.32-4.60 | 0.6 × 0.28 × 0.6 | -2, 4.46, -6.6 | #E8DCC3 | 12 | hull |
| TownHall_ColCap_R2 | column capital block R2 0.60 x 0.28 x 0.60, y 4.32-4.60 | 0.6 × 0.28 × 0.6 | -4.8, 4.46, -6.6 | #E8DCC3 | 12 | hull |
| TownHall_Door_Leaf_R | front double door right leaf 1.18 x 2.40 m, sage green, 2x3 glazed upper half, brass handle, y 0.72-3.12 | 1.18 × 2.4 × 0.14 | 0.6, 1.92, -3.46 | #7A8A6E | 72 | hull |
| TownHall_Door_Leaf_L | front double door left leaf 1.18 x 2.40 m, sage green, 2x3 glazed upper half, brass handle, y 0.72-3.12 | 1.18 × 2.4 × 0.14 | -0.6, 1.92, -3.46 | #7A8A6E | 72 | hull |
| TownHall_Door_Transom | door transom 2.20 x 0.55 m with 4 lights over the door head, y 3.12-3.67 | 2.2 × 0.55 × 0.12 | 0, 3.395, -3.45 | #7A8A6E | 24 | hull |
| TownHall_Door_Surround_L | front door surround pilaster left 0.25 x 3.30 m, x -1.45..-1.20, y 0.72-4.02 | 0.25 × 3.3 × 0.2 | -1.325, 2.37, -3.5 | #E8DCC3 | 40 | hull |
| TownHall_Door_Surround_R | front door surround pilaster right 0.25 x 3.30 m, x 1.20-1.45, y 0.72-4.02 | 0.25 × 3.3 × 0.2 | 1.325, 2.37, -3.5 | #E8DCC3 | 40 | hull |
| TownHall_Door_Surround_Head | front door surround head trim 2.90 x 0.35 m, y 3.67-4.02; surround overall 2.90 x 3.30 m | 2.9 × 0.35 × 0.22 | 0, 3.845, -3.51 | #E8DCC3 | 24 | hull |
| TownHall_Door_Threshold | stone door threshold, top 0.72 m, z -3.49..-3.03 | 2.6 × 0.1 × 0.46 | 0, 0.67, -3.51 | #CFC7B8 | 12 | hull |
| TownHall_Back_Door | green back door 1.80 x 2.40 m, y 0.54-2.94, on the back wall x 0 | 1.8 × 2.4 × 0.14 | 0, 1.74, 6.37 | #7A8A6E | 72 | hull |
| TownHall_Back_Surround_L | back door surround pilaster left 0.15 x 3.00 m, x -1.05..-0.90, y 0.54-3.54 | 0.15 × 3 × 0.2 | -0.975, 2.04, 6.4 | #E8DCC3 | 40 | hull |
| TownHall_Back_Surround_R | back door surround pilaster right 0.15 x 3.00 m, x 0.90-1.05, y 0.54-3.54 | 0.15 × 3 × 0.2 | 0.975, 2.04, 6.4 | #E8DCC3 | 40 | hull |
| TownHall_Back_Surround_Head | back door surround head trim 2.10 x 0.30 m, y 2.94-3.24; surround overall 2.10 x 3.00 m | 2.1 × 0.3 × 0.24 | 0, 3.09, 6.42 | #E8DCC3 | 24 | hull |
| TownHall_Rear_Stoop | back stoop top step / landing 2.50 w x 0.30 d, top 0.54 m, z 6.55-6.85 (sill +0.54) | 2.5 × 0.54 × 0.3 | 0, 0.27, 6.45 | #CFC7B8 | 72 | hull |
| TownHall_Stoop_Step_Mid | back stoop middle step 2.50 w x 0.30 d, top 0.36 m, z 6.85-7.15 | 2.5 × 0.36 × 0.3 | 0, 0.18, 6.75 | #CFC7B8 | 40 | hull |
| TownHall_Stoop_Step_Low | back stoop low step 2.50 w x 0.30 d, top 0.18 m, z 7.15-7.45; stoop 0.90 d, 3 risers | 2.5 × 0.18 × 0.3 | 0, 0.09, 7.05 | #CFC7B8 | 40 | hull |
| TownHall_Lamp_Front | brass front wall lantern 0.35 x 0.55 m at centre (x 2.85, y 3.49), hanging off the gooseneck (unlit) | 0.35 × 0.55 × 0.24 | 2.85, 3.49, -3.87 | #C29A46 | 12 | hull |
| TownHall_Lamp_Front_Arm | front lantern gooseneck arm, 0.50 m out from the wall at y 3.82, z -3.65..-3.15 | 0.08 × 0.08 × 0.5 | 2.85, 3.82, -3.65 | #8A8D89 | 12 | hull |
| TownHall_Lamp_Front_Drop | front lantern gooseneck drop from arm to lantern top | 0.08 × 0.1 × 0.08 | 2.85, 3.79, -3.87 | #8A8D89 | 12 | hull |
| TownHall_Lamp_Back | brass back wall lantern 0.35 x 0.55 m at x -2.03, mounted 2.40 m above ground (unlit) | 0.35 × 0.55 × 0.24 | -2.03, 2.675, 6.77 | #C29A46 | 12 | hull |
| TownHall_Lamp_Back_Arm | back lantern gooseneck arm, 0.50 m out from the wall at y 3.00, z 6.55..7.05 | 0.08 × 0.08 × 0.5 | -2.03, 3, 6.55 | #8A8D89 | 12 | hull |
| TownHall_Lamp_Back_Drop | back lantern gooseneck drop from arm to lantern top | 0.08 × 0.1 × 0.08 | -2.03, 2.97, 6.77 | #8A8D89 | 12 | hull |
| TownHall_Win_Front_L1 | winboard tall window 1.45 x 2.39 m at y 2.00-4.39, x 7.44 on the front wall | 1.45 × 2.39 × 0.14 | 7.44, 3.195, -3.45 | #3F5560 | 40 | hull |
| TownHall_Lintel_Win_Front_L1 | proud stone lintel 1.70 x 0.25 over Win_Front_L1, y 4.39-4.64 | 1.7 × 0.25 × 0.16 | 7.44, 4.515, -3.46 | #CFC7B8 | 12 | hull |
| TownHall_Sill_Win_Front_L1 | proud stone sill 1.65 x 0.15 under Win_Front_L1, y 1.85-2.00 | 1.65 × 0.15 × 0.16 | 7.44, 1.925, -3.47 | #CFC7B8 | 12 | hull |
| TownHall_Win_Front_L2 | winboard2d tall window 1.45 x 2.39 m at y 2.00-4.39, x 5.00 on the front wall | 1.45 × 2.39 × 0.14 | 5, 3.195, -3.45 | #3F5560 | 40 | hull |
| TownHall_Lintel_Win_Front_L2 | proud stone lintel 1.70 x 0.25 over Win_Front_L2, y 4.39-4.64 | 1.7 × 0.25 × 0.16 | 5, 4.515, -3.46 | #CFC7B8 | 12 | hull |
| TownHall_Sill_Win_Front_L2 | proud stone sill 1.65 x 0.15 under Win_Front_L2, y 1.85-2.00 | 1.65 × 0.15 × 0.16 | 5, 1.925, -3.47 | #CFC7B8 | 12 | hull |
| TownHall_Win_Front_R1 | winboardx tall window 1.45 x 2.39 m at y 2.00-4.39, x -7.03 on the front wall | 1.45 × 2.39 × 0.14 | -7.03, 3.195, -3.45 | #3F5560 | 40 | hull |
| TownHall_Lintel_Win_Front_R1 | proud stone lintel 1.70 x 0.25 over Win_Front_R1, y 4.39-4.64 | 1.7 × 0.25 × 0.16 | -7.03, 4.515, -3.46 | #CFC7B8 | 12 | hull |
| TownHall_Sill_Win_Front_R1 | proud stone sill 1.65 x 0.15 under Win_Front_R1, y 1.85-2.00 | 1.65 × 0.15 × 0.16 | -7.03, 1.925, -3.47 | #CFC7B8 | 12 | hull |
| TownHall_Win_E1 | window tall window 1.40 x 2.39 m at y 2.00-4.39, z -0.45 on the east wall | 0.14 × 2.39 × 1.4 | -9.65, 3.195, -0.7 | #3F5560 | 40 | hull |
| TownHall_Lintel_Win_E1 | proud stone lintel 1.55 x 0.25 over Win_E1, y 4.39-4.64 | 0.16 × 0.25 × 1.55 | -9.66, 4.515, -0.7 | #CFC7B8 | 12 | hull |
| TownHall_Sill_Win_E1 | proud stone sill 1.50 x 0.15 under Win_E1, y 1.85-2.00 | 0.16 × 0.15 × 1.5 | -9.67, 1.925, -0.7 | #CFC7B8 | 12 | hull |
| TownHall_Win_E2 | winboardx tall window 1.40 x 2.39 m at y 2.00-4.39, z 2.23 on the east wall | 0.14 × 2.39 × 1.4 | -9.65, 3.195, 1.98 | #3F5560 | 40 | hull |
| TownHall_Lintel_Win_E2 | proud stone lintel 1.55 x 0.25 over Win_E2, y 4.39-4.64 | 0.16 × 0.25 × 1.55 | -9.66, 4.515, 1.98 | #CFC7B8 | 12 | hull |
| TownHall_Sill_Win_E2 | proud stone sill 1.50 x 0.15 under Win_E2, y 1.85-2.00 | 0.16 × 0.15 × 1.5 | -9.67, 1.925, 1.98 | #CFC7B8 | 12 | hull |
| TownHall_Win_E3 | window tall window 1.40 x 2.39 m at y 2.00-4.39, z 4.91 on the east wall | 0.14 × 2.39 × 1.4 | -9.65, 3.195, 4.66 | #3F5560 | 40 | hull |
| TownHall_Lintel_Win_E3 | proud stone lintel 1.55 x 0.25 over Win_E3, y 4.39-4.64 | 0.16 × 0.25 × 1.55 | -9.66, 4.515, 4.66 | #CFC7B8 | 12 | hull |
| TownHall_Sill_Win_E3 | proud stone sill 1.50 x 0.15 under Win_E3, y 1.85-2.00 | 0.16 × 0.15 × 1.5 | -9.67, 1.925, 4.66 | #CFC7B8 | 12 | hull |
| TownHall_Win_W1 | window tall window 1.40 x 2.39 m at y 2.00-4.39, z -0.45 on the west wall | 0.14 × 2.39 × 1.4 | 9.65, 3.195, -0.7 | #3F5560 | 40 | hull |
| TownHall_Lintel_Win_W1 | proud stone lintel 1.55 x 0.25 over Win_W1, y 4.39-4.64 | 0.16 × 0.25 × 1.55 | 9.66, 4.515, -0.7 | #CFC7B8 | 12 | hull |
| TownHall_Sill_Win_W1 | proud stone sill 1.50 x 0.15 under Win_W1, y 1.85-2.00 | 0.16 × 0.15 × 1.5 | 9.67, 1.925, -0.7 | #CFC7B8 | 12 | hull |
| TownHall_Win_W2 | window tall window 1.40 x 2.39 m at y 2.00-4.39, z 4.91 on the west wall | 0.14 × 2.39 × 1.4 | 9.65, 3.195, 4.66 | #3F5560 | 40 | hull |
| TownHall_Lintel_Win_W2 | proud stone lintel 1.55 x 0.25 over Win_W2, y 4.39-4.64 | 0.16 × 0.25 × 1.55 | 9.66, 4.515, 4.66 | #CFC7B8 | 12 | hull |
| TownHall_Sill_Win_W2 | proud stone sill 1.50 x 0.15 under Win_W2, y 1.85-2.00 | 0.16 × 0.15 × 1.5 | 9.67, 1.925, 4.66 | #CFC7B8 | 12 | hull |
| TownHall_Win_B1 | winboard3d tall window 1.45 x 2.39 m at y 2.00-4.39, x 5.68 on the back wall | 1.45 × 2.39 × 0.14 | 5.68, 3.195, 6.35 | #3F5560 | 40 | hull |
| TownHall_Lintel_Win_B1 | proud stone lintel 1.70 x 0.25 over Win_B1, y 4.39-4.64 | 1.7 × 0.25 × 0.16 | 5.68, 4.515, 6.36 | #CFC7B8 | 12 | hull |
| TownHall_Sill_Win_B1 | proud stone sill 1.65 x 0.15 under Win_B1, y 1.85-2.00 | 1.65 × 0.15 × 0.16 | 5.68, 1.925, 6.37 | #CFC7B8 | 12 | hull |
| TownHall_Win_B2 | winboardx tall window 1.45 x 2.39 m at y 2.00-4.39, x -6.17 on the back wall | 1.45 × 2.39 × 0.14 | -6.17, 3.195, 6.35 | #3F5560 | 40 | hull |
| TownHall_Lintel_Win_B2 | proud stone lintel 1.70 x 0.25 over Win_B2, y 4.39-4.64 | 1.7 × 0.25 × 0.16 | -6.17, 4.515, 6.36 | #CFC7B8 | 12 | hull |
| TownHall_Sill_Win_B2 | proud stone sill 1.65 x 0.15 under Win_B2, y 1.85-2.00 | 1.65 × 0.15 × 0.16 | -6.17, 1.925, 6.37 | #CFC7B8 | 12 | hull |
| TownHall_Wall_Front | front brick wall 19.2 x 5.60 m, z -3.15..-2.85, wall top / eave 5.60 | 19.2 × 5.6 × 0.3 | 0, 2.8, -3.25 | #A85A44 | 136 | hull |
| TownHall_Wall_Back | back brick wall 19.2 x 5.60 m, z 6.25..6.55, door and two boarded windows | 19.2 × 5.6 × 0.3 | 0, 2.8, 6.15 | #A85A44 | 136 | hull |
| TownHall_Wall_E | east brick wall 9.70 m deep, x -9.60..-9.30, z -3.15..6.55, three windows | 0.3 × 5.6 × 9.7 | -9.45, 2.8, 1.45 | #A85A44 | 136 | hull |
| TownHall_Wall_W | west brick wall 9.70 m deep, x 9.30..9.60, z -3.15..6.55, two plain windows | 0.3 × 5.6 × 9.7 | 9.45, 2.8, 1.45 | #A85A44 | 136 | hull |
| TownHall_Foundation | stone plinth strip front 0.55 m high, 0.15 m proud, z -3.30..-3.10 | 19.44 × 0.55 × 0.2 | 0, 0.275, -3.45 | #CFC7B8 | 56 | hull |
| TownHall_Foundation_B | stone plinth strip back 0.55 m high, 0.15 m proud, z 6.50..6.70 | 19.44 × 0.55 × 0.2 | 0, 0.275, 6.35 | #CFC7B8 | 56 | hull |
| TownHall_Foundation_E | stone plinth strip east 0.55 m high, 0.14 m proud, x -9.79..-9.59 | 0.2 × 0.55 × 9.7 | -9.69, 0.275, 1.45 | #CFC7B8 | 56 | hull |
| TownHall_Foundation_W | stone plinth strip west 0.55 m high, 0.14 m proud, x 9.59..9.79 | 0.2 × 0.55 × 9.7 | 9.69, 0.275, 1.45 | #CFC7B8 | 56 | hull |
| TownHall_Shoe_E | downspout shoe at the foot of the back-right downspout, x -9.03, z 6.59..6.93 | 0.14 × 0.3 × 0.34 | -9.03, 0.15, 6.51 | #8A8D89 | 12 | hull |
| TownHall_Notice_Post_A | notice kiosk post left at x 9.70, z -3.37, y 0-2.40, standing against the front plinth | 0.14 × 2.4 × 0.14 | 9.7, 1.2, -3.62 | #B87D5B | 40 | hull |
| TownHall_Notice_Post_B | notice kiosk post right at x 6.50, z -3.37, y 0-2.40, standing against the front plinth | 0.14 × 2.4 × 0.14 | 6.5, 1.2, -3.62 | #B87D5B | 40 | hull |
| TownHall_Notice_Board | notice kiosk board 2.80 x 1.60 m at y 0.80-2.40, z -3.56..-3.44, centre x 8.10, six blank paper sheets (2 rows x 3) | 2.8 × 1.6 × 0.12 | 8.1, 1.6, -3.75 | #B87D5B | 20 | hull |
| TownHall_Notice_Roof_W | notice kiosk rust roof west slope, ridge x 8.10 at 2.75 down to x 10.05 at 2.45, z -4.02..-3.12 | 1.95 × 0.42 × 0.9 | 9.075, 2.54, -3.82 | #C05B41 | 12 | hull |
| TownHall_Notice_Roof_E | notice kiosk rust roof east slope, ridge x 8.10 at 2.75 down to x 6.15 at 2.45, z -4.02..-3.12 | 1.95 × 0.42 × 0.9 | 7.125, 2.54, -3.82 | #C05B41 | 12 | hull |

## Ink (all hulled parts, class thickness 0.030 m)

- **Ink mesh:** `TownHall_ink`
- Solidify 0.030 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Class ink thickness from `models/STYLE_BLENDER.md` (building = 0.030 m).
- **Hull manifest:** 106 hull, 0 detail parts (106 rows). Hull: TownHall_Roof_Front, TownHall_Roof_Back_A, TownHall_Roof_Back_B, TownHall_Roof_Back_C, TownHall_Ridge_Cap, TownHall_Gable_W, TownHall_Gable_E, TownHall_Gable_Trim_WF, TownHall_Gable_Trim_WB, TownHall_Gable_Trim_EF, TownHall_Gable_Trim_EB, TownHall_Chimney, TownHall_Chimney_Cap, TownHall_RoofVent, TownHall_Louver_W, TownHall_Louver_E, TownHall_Pediment, TownHall_Portico_Roof_W, TownHall_Portico_Roof_E, TownHall_Entablature, TownHall_Gutter_F, TownHall_Gutter_B, TownHall_Cornice_F, TownHall_Cornice_B, TownHall_Cornice_E, TownHall_Cornice_W, TownHall_Downspout_E, TownHall_Hopper_E, TownHall_Porch_Slab, TownHall_Step_Low, TownHall_Step_Mid, TownHall_Step_High, TownHall_Pedestal_W, TownHall_Pedestal_E, TownHall_Col_L1, TownHall_Col_L2, TownHall_Col_R1, TownHall_Col_R2, TownHall_ColCap_L1, TownHall_ColCap_L2, TownHall_ColCap_R1, TownHall_ColCap_R2, TownHall_Door_Leaf_R, TownHall_Door_Leaf_L, TownHall_Door_Transom, TownHall_Door_Surround_L, TownHall_Door_Surround_R, TownHall_Door_Surround_Head, TownHall_Door_Threshold, TownHall_Back_Door, TownHall_Back_Surround_L, TownHall_Back_Surround_R, TownHall_Back_Surround_Head, TownHall_Rear_Stoop, TownHall_Stoop_Step_Mid, TownHall_Stoop_Step_Low, TownHall_Lamp_Front, TownHall_Lamp_Front_Arm, TownHall_Lamp_Front_Drop, TownHall_Lamp_Back, TownHall_Lamp_Back_Arm, TownHall_Lamp_Back_Drop, TownHall_Win_Front_L1, TownHall_Lintel_Win_Front_L1, TownHall_Sill_Win_Front_L1, TownHall_Win_Front_L2, TownHall_Lintel_Win_Front_L2, TownHall_Sill_Win_Front_L2, TownHall_Win_Front_R1, TownHall_Lintel_Win_Front_R1, TownHall_Sill_Win_Front_R1, TownHall_Win_E1, TownHall_Lintel_Win_E1, TownHall_Sill_Win_E1, TownHall_Win_E2, TownHall_Lintel_Win_E2, TownHall_Sill_Win_E2, TownHall_Win_E3, TownHall_Lintel_Win_E3, TownHall_Sill_Win_E3, TownHall_Win_W1, TownHall_Lintel_Win_W1, TownHall_Sill_Win_W1, TownHall_Win_W2, TownHall_Lintel_Win_W2, TownHall_Sill_Win_W2, TownHall_Win_B1, TownHall_Lintel_Win_B1, TownHall_Sill_Win_B1, TownHall_Win_B2, TownHall_Lintel_Win_B2, TownHall_Sill_Win_B2, TownHall_Wall_Front, TownHall_Wall_Back, TownHall_Wall_E, TownHall_Wall_W, TownHall_Foundation, TownHall_Foundation_B, TownHall_Foundation_E, TownHall_Foundation_W, TownHall_Shoe_E, TownHall_Notice_Post_A, TownHall_Notice_Post_B, TownHall_Notice_Board, TownHall_Notice_Roof_W, TownHall_Notice_Roof_E. Detail: none.
- Hull rule: every `hull` row has min dimension ≥ 0.064 m; thinnest parts are the lamp arm/drop 0.08 m, downspout 0.09 m, louver/gutter 0.14-0.16 m, notice posts 0.14 m, door leaves 0.14 m, window lintels/sills/transom 0.12-0.25 m, steps 0.18-0.40 m.
- Ink material `ink`: base #2A1C14, roughness 1.0, metallic 0, specular 0, emission 0, alpha 1, backface culling ON, no `COLOR_0`. Paint `Col` (Byte Color, Face Corner) holds the 3 value steps: light (1.00, 1.00, 1.00) for d ≥ 0.20, mid (0.80, 0.75, 0.68) for -0.25 ≤ d < 0.20, dark (0.56, 0.46, 0.38) for d < -0.25, d = dot(face normal, normalize(0.4, 0.5, 0.75)).
- Painted material `mat_town-hall`: one 1024 px sRGB hand-painted atlas `models/town-hall/town-hall-paint.png`, 106 tiles sized to the main face aspect (one per part; roof parts 320 × 98 / 72 × 97 / 74 × 97 / 176 × 97, pediment 384 × 117, walls 384 × 112 / 224 × 130, gables 224 × 96, columns 24 × 128, windows 56 × 92, door leaves 60 × 122, notice board 128 × 73 px); every face is mapped with one uniform texel scale in u and v over its projection side (measured on the layout: UV anisotropy median 1.000, min 1.000, max 1.317, max on faces ≥ 0.5 m² 1.180); every tile is built from 3 flat value steps plus clean ordered parallel hatch on the dark step only, with flat accent colours for functional details (glass, brass, clock numerals); no dots, leaf blobs, scratches or streaks; palette from swatches 01-07; no lettering except the ruled clock numerals XII/III/VI/IX; roughness 0.95, metallic 0, specular 0.10, doubleSided true, atlas multiplied by paint `Col`, no other maps. Atlas PNG 33,041 B sha256 `ef4ea47282f4de5492ea78235776e71bab3a64296b9794e357f8dffa04a2b8c7` (1024 px, byte-identical to the image embedded in the GLB); the three `winboardx` tiles (`Win_Front_R1`, `Win_E2`, `Win_B2`) draw 2 planks crossed at the pane centre (true X, wood-mask IoU 0.346 against the old sideways-V code and 1.000 against the current `paint_atlas.py` line 377). Atlas gate: PIL L min ≥ 44 (hard; measured 49), atlas min 49 / max 209 / mean 104.63 (hard 95-115, 2-band 100-110), all 106 tiles ≥ 3 colours; roof tiles all min ≥ 60 (measured min 62; hatch ink L 65): Roof_Front mean 100.0, Roof_Back_A 100.2, Roof_Back_B 100.9, Roof_Back_C 100.2, Ridge_Cap 99.5, Portico_Roof_W/E 101.1, Notice_Roof_W/E 100.2, main roof (Roof_Front + Roof_Back_A/B/C) area-weighted mean 100.2 (G9 mean ≥ 95), darkest tile mean 99, brightest tile mean 176. Ink growth cap 0.045 m (measured 0.0450, 998 clamped, 103 grounded, 2377 inner faces dropped), ink top clamped at 8.830 m.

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

Old model `models/town-hall/town-hall.glb` (pre-rebuild, 31 `TownHall_*` nodes plus root `town-hall`). Every old node maps to the new node that carries its role; old flagpole and sandbag nodes are removed.

| Old node | New node / mesh | Note |
|---|---|---|
| `TownHall_Belt_Course` | `TownHall_Foundation` | stone belt band merged into the brick foundation / cornice paint |
| `TownHall_Body` | `TownHall_Wall_Front` | split into Wall_Front/Back/E/W + Gable_W/E + Roof_Front/Back |
| `TownHall_Col_L1` | `TownHall_Col_R2` |  |
| `TownHall_Col_L2` | `TownHall_Col_R1` |  |
| `TownHall_Col_R1` | `TownHall_Col_L2` |  |
| `TownHall_Col_R2` | `TownHall_Col_L1` |  |
| `TownHall_Cornice` | `TownHall_Cornice_F` |  |
| `TownHall_Door_Leaf_L` | `TownHall_Door_Leaf_L` |  |
| `TownHall_Door_Leaf_R` | `TownHall_Door_Leaf_R` |  |
| `TownHall_Door_Threshold` | `TownHall_Door_Threshold` |  |
| `TownHall_Flagpole_Stump` | `TownHall_Paint` | old-only; the Drive sheet has a clock gable and 1 brick chimney, no flagpole |
| `TownHall_Foundation` | `TownHall_Foundation` |  |
| `TownHall_ink` | `TownHall_Paint` |  |
| `TownHall_Notice_Board` | `TownHall_Notice_Board` |  |
| `TownHall_Paint` | `TownHall_Paint` |  |
| `TownHall_Portico_Floor` | `TownHall_Porch_Slab` | porch slab top 0.72 m, depth 2.60 m |
| `TownHall_Portico_Roof` | `TownHall_Pediment` | clock pediment 5.20..8.80 + portico roof slopes |
| `TownHall_Rear_Stoop` | `TownHall_Rear_Stoop` |  |
| `TownHall_Roof_Flat` | `TownHall_Roof_Front` | flat roof replaced by rust metal gable Roof_Front/Roof_Back + Ridge_Cap |
| `TownHall_Sandbags_L` | `TownHall_Paint` | old-only fortification; not on the Drive sheet, dropped |
| `TownHall_Sandbags_R` | `TownHall_Paint` | old-only fortification; not on the Drive sheet, dropped |
| `TownHall_Steps_Lower` | `TownHall_Step_Low` | lower step top 0.18 m |
| `TownHall_Steps_Upper` | `TownHall_Step_Mid` | middle step top 0.36 m |
| `TownHall_Win_Front_L1` | `TownHall_Win_Front_L1` |  |
| `TownHall_Win_Front_L2` | `TownHall_Win_Front_L2` |  |
| `TownHall_Win_Front_R1` | `TownHall_Win_Front_R1` |  |
| `TownHall_Win_Front_R2` | `TownHall_Win_Front_R1` | front elevation on the Drive sheet has 3 windows (2 sheet-left, 1 sheet-right) |
| `TownHall_Win_Side_L1` | `TownHall_Win_W1` | west side window 1 |
| `TownHall_Win_Side_L2` | `TownHall_Win_W2` | west side window 2 |
| `TownHall_Win_Side_R1` | `TownHall_Win_E1` | east side window 1 |
| `TownHall_Win_Side_R2` | `TownHall_Win_E3` | east side window 3 |

## Done when

- [ ] Bounds: x -10.05..10.05, y 0..8.8, z -7.2..7.2 m
- [ ] Collision box matches Bounds: x -10.05..10.05, y 0..8.8, z -7.2..7.2 m
- [ ] Budget: paint tris 4324 / cap 6000; ink tris 4324; total 8648 / cap 20000; draws 2 / max 3; materials 2 / max 2; atlas 1024 px; GLB < 1536 KB
- [ ] Hull manifest: 106 hull, 0 detail parts (106 rows)

(GLASS parts: none. Paint tris 4324 is inside the 2-band 3,000-5,500 range; GLB 687128 B = 671.0 KB, measured by `precheck_layout.py`.)

## Region order (roof → doors → walls → ground)

1. Roof first (stage 1): rust metal roof Roof_Front and rear standing-seam panels Roof_Back_A/B/C (20.1 m wide, 0.26 m thick, ridge 8.70 at z 1.45, eaves 5.60 at z -3.85 / +6.70), Ridge_Cap, brick Gable_W/E triangles (base 5.60, apex 8.64) + 4 cream raking bargeboards, Chimney 0.75 × 1.73 × 0.75 at (-5.86, 4.05) with Chimney_Cap 0.95 × 0.95 × 0.12 to top 8.60, RoofVent 0.8 × 0.8 × 1.0 at (-0.84, 2.97), Louver_W/E 0.9 × 1.1 m with 8 slats at y 7.00 in both gables, Pediment 11.5 m base 5.20 apex 8.80 with the 1.85 m clock, Portico_Roof_W/E slopes to y 8.80, Entablature 11.5 × 0.70 × 2.60 at y 4.60..5.30 with 24 dentils, Gutter_F/B, Cornice_F/B/E/W 0.35 × 0.45 with dentils, Downspout_E + Hopper_E — 28 parts, 1520 tris. Checked against sheet 01/02/03/04/05.
2. Doors, windows, porch next (stage 2): Porch_Slab 10.27 × 0.72 × 2.60 (top 0.72), Step_High (top 0.54), Step_Mid (top 0.36), Step_Low (top 0.18) 9.66 m wide × 0.40 each (4 risers at 0.18, depth 1.20), brick Pedestal_W/E 0.90 × 0.72 × 0.90, 4 cream columns Col_L1/L2/R1/R2 0.50 × 3.60 × 0.50 (y 0.72..4.32) with 0.60 × 0.28 × 0.60 caps to the entablature, sage double door Door_Leaf_L/R 1.18 × 2.40 m y 0.72..3.12 (opening 2.40, 2x3 glazing per leaf, brass handles), Door_Transom 2.20 × 0.55 (4 lights), Door_Surround_L/R + Door_Surround_Head (2.90 × 3.30), stone threshold, Back_Door 1.80 × 2.40 + Back_Surround 2.10 × 3.00 + Rear_Stoop 2.50 × 0.54 × 0.30 and Stoop_Step_Mid/Low (2.50 × 0.90, 3 risers, top 0.54), Lamp_Front (2.85, 3.49) and Lamp_Back (x -2.03, y 2.40) 0.35 × 0.55 bodies on 0.5 m gooseneck arms, 10 tall windows 1.45 × 2.39 glazed part (1.40 on sides; with sill + lintel 2.79 m at y 1.85..4.64): front Win_Front_L1/L2/R1, east Win_E1/E2/E3, west Win_W1/W2, back Win_B1/B2 — 6 boarded (Win_Front_L1 straight, Win_Front_L2 2 diagonal, Win_Front_R1 2 X, Win_E2 X, Win_B1 3 diagonal, Win_B2 2 X) and 4 plain (Win_E1, Win_E3, Win_W1, Win_W2), 10 stone lintels (front/back 1.70 × 0.25, sides 1.55 × 0.25) and 10 sills (front/back 1.65 × 0.15, sides 1.50 × 0.15) — 64 parts, 1900 tris. Checked against sheet 01/03/04/06.
3. Walls (stage 3): Wall_Front 19.2 × 5.60 × 0.30 at z -3.15..-2.85, Wall_Back at z 6.25..6.55, Wall_E / Wall_W 9.7 × 5.60 × 0.30 at x ±9.45, brick courses — 4 parts, 544 tris. Checked against sheet 01/03/04.
4. Ground last (stage 4): stone Foundation / Foundation_B (19.44 × 0.55 × 0.20 at z -3.55..-3.35 / 6.25..6.45), Foundation_E / Foundation_W (0.20 × 0.55 × 9.70), Shoe_E downspout shoe, free-standing notice kiosk Notice_Post_A/B 0.14 × 2.40 m at x 9.70 / 6.50, z -3.62, Notice_Board 2.80 × 1.60 m at y 0.80..2.40 (six blank sheets), Notice_Roof_W/E rust gable 3.9 × 0.9 m ridge 2.75 — 10 parts, 360 tris. Checked against sheet 01.
