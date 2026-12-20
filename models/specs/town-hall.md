# town-hall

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
- **Mesh nodes (2 draws):** `TownHall_Paint`, `TownHall_ink`. Node contract: root `town-hall`, paint mesh `TownHall_Paint`, ink mesh `TownHall_ink`; preserved source names `TownHall_<Part>` for all 102 parts. The game loads `models/town-hall/town-hall.glb` through `data/game/building_overrides.json` (no per-part node names read).

## Parts (painted mesh `TownHall_Paint`, one atlas `mat_town-hall`, 1024 px; hull rule in Ink)
### TownHall_Paint

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| TownHall_Roof_Front | rust metal front roof slope, ridge 7.90 down to z -4.32 (lower 0.58 m is Roof_Front_Eave), x -9.9..9.9 | 19.8 × 4.7393 × 5.52 | 0, 5.5303, -1.56 | #C05B41 | 148 | hull |
| TownHall_Roof_Front_Eave | rust metal front roof eave strip z -4.90..-4.32, eave y 2.95 | 19.8 × 0.7307 × 0.58 | 0, 3.0553, -4.61 | #C05B41 | 148 | hull |
| TownHall_Roof_Back | rust metal rear roof ridge strip z 1.20..3.15 (light band), x -9.9..9.9 | 19.8 × 1.9387 × 1.95 | 0, 6.9307, 2.175 | #C05B41 | 148 | hull |
| TownHall_Roof_Back_Mid | rust metal rear roof middle strip z 3.15..5.00 (mid band) | 19.8 × 1.8526 × 1.85 | 0, 5.295, 4.075 | #C05B41 | 148 | hull |
| TownHall_Roof_Back_Dark | rust metal rear roof dark strip z 5.00..6.50 (dark band, ordered hatch) | 19.8 × 1.5513 × 1.5 | 0, 3.853, 5.75 | #C05B41 | 148 | hull |
| TownHall_Roof_Back_Eave | rust metal rear roof eave strip z 6.50..6.95, eave y 2.95 | 19.8 × 0.6474 × 0.45 | 0, 3.0137, 6.725 | #C05B41 | 148 | hull |
| TownHall_Ridge_Cap | rust metal ridge cap along x at y 7.86-8.00, z 0.98-1.42 | 19.8 × 0.14 × 0.44 | 0, 7.93, 1.2 | #C05B41 | 40 | hull |
| TownHall_Gable_W | west gable brick triangle, base y 3.20 at z -4.35..6.55, apex z 1.20 at 7.84 | 0.3 × 4.64 × 10.9 | 9.45, 5.52, 1.1 | #A85A44 | 62 | hull |
| TownHall_Gable_E | east gable brick triangle, base y 3.20, apex z 1.20 at 7.84 | 0.3 × 4.64 × 10.9 | -9.45, 5.52, 1.1 | #A85A44 | 62 | hull |
| TownHall_Gable_Trim_WF | cream raking bargeboard, west gable front slope | 0.24 × 5.026 × 5.75 | 9.62, 5.447, -1.675 | #E8DCC3 | 68 | hull |
| TownHall_Gable_Trim_WB | cream raking bargeboard, west gable back slope | 0.24 × 5.0948 × 5.5 | 9.62, 5.4126, 3.95 | #E8DCC3 | 68 | hull |
| TownHall_Gable_Trim_EF | cream raking bargeboard, east gable front slope | 0.24 × 5.026 × 5.75 | -9.62, 5.447, -1.675 | #E8DCC3 | 68 | hull |
| TownHall_Gable_Trim_EB | cream raking bargeboard, east gable back slope | 0.24 × 5.0948 × 5.5 | -9.62, 5.4126, 3.95 | #E8DCC3 | 68 | hull |
| TownHall_Chimney_W | west brick chimney on rear roof slope at x 6.80, z 2.40, y 6.50-8.42 | 0.8 × 1.92 × 0.8 | 6.8, 7.46, 2.4 | #A85A44 | 88 | hull |
| TownHall_Chimney_E | east brick chimney on rear roof slope at x -6.80, z 2.40, y 6.50-8.42 | 0.8 × 1.92 × 0.8 | -6.8, 7.46, 2.4 | #A85A44 | 88 | hull |
| TownHall_Chimney_Cap_W | stone chimney cap west, top 8.56 m | 0.96 × 0.14 × 0.96 | 6.8, 8.49, 2.4 | #CFC7B8 | 12 | hull |
| TownHall_Chimney_Cap_E | stone chimney cap east, top 8.56 m | 0.96 × 0.14 × 0.96 | -6.8, 8.49, 2.4 | #CFC7B8 | 12 | hull |
| TownHall_RoofVent_Louver | square louvered roof vent box on rear slope at x 0.70, z 3.30, y 6.00-6.72 | 0.66 × 0.72 × 0.66 | 0.7, 6.36, 3.3 | #8A8172 | 24 | hull |
| TownHall_RoofVent_Capped | square capped roof vent box on rear slope at x -1.50, z 3.30, y 6.06-6.78 | 0.66 × 0.72 × 0.66 | -1.5, 6.42, 3.3 | #8A8D89 | 24 | hull |
| TownHall_Louver_W | west gable louver vent 0.85 x 1.05 m at y 4.075-5.125, z 1.20 | 0.14 × 1.05 × 0.85 | 9.63, 4.6, 1.2 | #8A8172 | 20 | hull |
| TownHall_Louver_E | east gable louver vent 0.85 x 1.05 m at y 4.075-5.125, z 1.20 | 0.14 × 1.05 × 0.85 | -9.63, 4.6, 1.2 | #8A8172 | 20 | hull |
| TownHall_Pediment | cream pediment tympanum 11.5 m wide, base y 3.90, apex 8.36; clock dia 1.1 m centre (0, 6.90) stopped at 10:10 | 11.5 × 4.46 × 0.2 | 0, 6.13, -6.85 | #E8DCC3 | 8 | hull |
| TownHall_Portico_Roof_W | rust metal west portico roof slope, ridge (0, 8.60) down to x 6.00 at 4.06 | 6 × 4.8 × 3.75 | 3, 6.2, -5.075 | #C05B41 | 28 | hull |
| TownHall_Portico_Roof_E | rust metal east portico roof slope, ridge (0, 8.60) down to x -6.00 at 4.06 | 6 × 4.8 × 3.75 | -3, 6.2, -5.075 | #C05B41 | 28 | hull |
| TownHall_Entablature | cream portico entablature / porch ceiling 11.5 x 0.60 x 2.6 m, y 3.30-3.90, dentil band front | 11.5 × 0.6 × 2.6 | 0, 3.6, -5.65 | #E8DCC3 | 56 | hull |
| TownHall_Gutter_F | front eave gutter under the roof edge, z -4.92..-4.72 | 19.2 × 0.16 × 0.2 | 0, 2.9, -4.82 | #8A8D89 | 40 | hull |
| TownHall_Gutter_B | back eave gutter under the roof edge, z 6.75..6.95 | 19.2 × 0.16 × 0.2 | 0, 2.9, 6.85 | #8A8D89 | 40 | hull |
| TownHall_Cornice_F | cream eave cornice band front, y 2.90-3.20 | 19.2 × 0.3 × 0.22 | 0, 3.05, -4.39 | #E8DCC3 | 72 | hull |
| TownHall_Cornice_B | cream eave cornice band back, y 2.90-3.20 | 19.2 × 0.3 × 0.22 | 0, 3.05, 6.59 | #E8DCC3 | 72 | hull |
| TownHall_Downspout_W | west rear downspout pipe 0.12 m near the back-west corner, y 0.30-2.90 | 0.12 × 2.6 × 0.12 | 9.2, 1.6, 6.61 | #8A8D89 | 36 | hull |
| TownHall_Downspout_E | east rear downspout pipe near the back-east corner, y 0.30-2.90 | 0.12 × 2.6 × 0.12 | -9.2, 1.6, 6.61 | #8A8D89 | 36 | hull |
| TownHall_Hopper_W | downspout hopper head, west rear | 0.28 × 0.28 × 0.28 | 9.2, 2.76, 6.67 | #8A8D89 | 12 | hull |
| TownHall_Hopper_E | downspout hopper head, east rear | 0.28 × 0.28 × 0.28 | -9.2, 2.76, 6.67 | #8A8D89 | 12 | hull |
| TownHall_Porch_Slab | stone portico floor slab, top 0.54 m, x -5.75..5.75, z -6.35..-4.35 | 11.5 × 0.54 × 2 | 0, 0.27, -5.35 | #CFC7B8 | 72 | hull |
| TownHall_Step_Mid | middle stone step 4.60 w x 0.30 d, top 0.36 m, z -6.65..-6.35 | 4.6 × 0.36 × 0.3 | 0, 0.18, -6.5 | #CFC7B8 | 40 | hull |
| TownHall_Step_Low | lower stone step 4.60 w x 0.30 d, top 0.18 m, z -6.95..-6.65 | 4.6 × 0.18 × 0.3 | 0, 0.09, -6.8 | #CFC7B8 | 40 | hull |
| TownHall_Pedestal_W | brick column pedestal under outer west column at x 4.80, z -6.35, y 0-0.86 | 0.9 × 0.86 × 0.9 | 4.8, 0.43, -6.35 | #A85A44 | 72 | hull |
| TownHall_Pedestal_E | brick column pedestal under outer east column at x -4.80, z -6.35, y 0-0.86 | 0.9 × 0.86 × 0.9 | -4.8, 0.43, -6.35 | #A85A44 | 72 | hull |
| TownHall_Pedestal_Cap_W | stone cap on west column pedestal, top 0.96 m | 1 × 0.1 × 1 | 4.8, 0.91, -6.35 | #CFC7B8 | 12 | hull |
| TownHall_Pedestal_Cap_E | stone cap on east column pedestal, top 0.96 m | 1 × 0.1 × 1 | -4.8, 0.91, -6.35 | #CFC7B8 | 12 | hull |
| TownHall_Col_L1 | cream portico column L1 (outer left), 0.36 shaft on 0.50 base/capital, y 0.96-3.30, z -6.35 | 0.5 × 2.34 × 0.5 | 4.8, 2.13, -6.35 | #E8DCC3 | 48 | hull |
| TownHall_Col_L2 | cream portico column L2 (inner left), 0.36 shaft on 0.50 base/capital, y 0.54-3.30, z -6.35 | 0.5 × 2.76 × 0.5 | 2, 1.92, -6.35 | #E8DCC3 | 48 | hull |
| TownHall_Col_R1 | cream portico column R1 (inner right), 0.36 shaft on 0.50 base/capital, y 0.54-3.30, z -6.35 | 0.5 × 2.76 × 0.5 | -2, 1.92, -6.35 | #E8DCC3 | 48 | hull |
| TownHall_Col_R2 | cream portico column R2 (outer right), 0.36 shaft on 0.50 base/capital, y 0.96-3.30, z -6.35 | 0.5 × 2.34 × 0.5 | -4.8, 2.13, -6.35 | #E8DCC3 | 48 | hull |
| TownHall_Door_Leaf_R | front double door right leaf (building _R = sheet left side) 0.98 x 2.40 m, sage green, glazed upper half, brass handle at centre | 0.98 × 2.4 × 0.14 | 0.49, 1.74, -4.38 | #7A8A6E | 72 | hull |
| TownHall_Door_Leaf_L | front double door left leaf (building _L, sheet right side) 0.98 x 2.40 m, sage green, glazed upper half, brass handle at centre | 0.98 × 2.4 × 0.14 | -0.49, 1.74, -4.38 | #7A8A6E | 72 | hull |
| TownHall_Door_Frame_R | cream jamb strip left of the front double door, x 0.98-1.10 | 0.12 × 2.4 × 0.2 | 1.04, 1.74, -4.38 | #E8DCC3 | 24 | hull |
| TownHall_Door_Frame_L | cream jamb strip right of the front double door, x -1.10..-0.98 | 0.12 × 2.4 × 0.2 | -1.04, 1.74, -4.38 | #E8DCC3 | 24 | hull |
| TownHall_Door_Threshold | stone door threshold under the front double door, top 0.62 m | 2.2 × 0.08 × 0.38 | 0, 0.58, -4.44 | #CFC7B8 | 12 | hull |
| TownHall_Door_Lintel_F | cream door head over the front double door, y 2.94-3.30 | 2.3 × 0.36 × 0.26 | 0, 3.12, -4.4 | #E8DCC3 | 24 | hull |
| TownHall_Back_Door | green back door 1.0 x 2.1 m, y 0.30-2.40, on the back wall x 0 | 1 × 2.1 × 0.14 | 0, 1.35, 6.62 | #7A8A6E | 72 | hull |
| TownHall_Lintel_Back_Door | proud stone lintel on back door | 1.3 × 0.16 × 0.24 | 0, 2.48, 6.61 | #CFC7B8 | 12 | hull |
| TownHall_Rear_Stoop | stone step at the back door, top 0.30 m, z 6.55..6.95 | 1.4 × 0.3 × 0.4 | 0, 0.15, 6.75 | #CFC7B8 | 12 | hull |
| TownHall_Lamp_Front | brass wall lantern left of the front door at x 1.75, y 1.88-2.22 (unlit) | 0.24 × 0.34 × 0.18 | 1.75, 2.05, -4.44 | #C29A46 | 12 | hull |
| TownHall_Lamp_Front_Arm | front lantern bracket arm | 0.1 × 0.26 × 0.16 | 1.75, 2.35, -4.42 | #8A8D89 | 12 | hull |
| TownHall_Lamp_Back | brass wall lantern right of the back door at x -1.40, y 1.88-2.22 (unlit) | 0.24 × 0.34 × 0.18 | -1.4, 2.05, 6.64 | #C29A46 | 12 | hull |
| TownHall_Lamp_Back_Arm | back lantern bracket arm | 0.1 × 0.26 × 0.16 | -1.4, 2.35, 6.62 | #8A8D89 | 12 | hull |
| TownHall_Win_Front_L1 | winboard window glass 1.05 x 1.85 m at y 0.95-2.80, x 8.35 on the front wall | 1.05 × 1.85 × 0.14 | 8.35, 1.875, -4.4 | #3F5560 | 40 | hull |
| TownHall_Lintel_Win_Front_L1 | proud stone lintel over Win_Front_L1, y 2.80-2.96 | 1.35 × 0.16 × 0.24 | 8.35, 2.88, -4.41 | #CFC7B8 | 12 | hull |
| TownHall_Sill_Win_Front_L1 | proud stone sill under Win_Front_L1, y 0.83-0.95 | 1.35 × 0.12 × 0.28 | 8.35, 0.89, -4.42 | #CFC7B8 | 12 | hull |
| TownHall_Win_Front_L2 | winboard window glass 1.05 x 1.85 m at y 0.95-2.80, x 6.65 on the front wall | 1.05 × 1.85 × 0.14 | 6.65, 1.875, -4.4 | #3F5560 | 40 | hull |
| TownHall_Lintel_Win_Front_L2 | proud stone lintel over Win_Front_L2, y 2.80-2.96 | 1.35 × 0.16 × 0.24 | 6.65, 2.88, -4.41 | #CFC7B8 | 12 | hull |
| TownHall_Sill_Win_Front_L2 | proud stone sill under Win_Front_L2, y 0.83-0.95 | 1.35 × 0.12 × 0.28 | 6.65, 0.89, -4.42 | #CFC7B8 | 12 | hull |
| TownHall_Win_Front_R1 | winboardx window glass 1.05 x 1.85 m at y 0.95-2.80, x -7.50 on the front wall | 1.05 × 1.85 × 0.14 | -7.5, 1.875, -4.4 | #3F5560 | 40 | hull |
| TownHall_Lintel_Win_Front_R1 | proud stone lintel over Win_Front_R1, y 2.80-2.96 | 1.35 × 0.16 × 0.24 | -7.5, 2.88, -4.41 | #CFC7B8 | 12 | hull |
| TownHall_Sill_Win_Front_R1 | proud stone sill under Win_Front_R1, y 0.83-0.95 | 1.35 × 0.12 × 0.28 | -7.5, 0.89, -4.42 | #CFC7B8 | 12 | hull |
| TownHall_Win_E1 | window window glass 1.05 x 1.85 m at y 0.95-2.80, z -1.60 on the east wall | 0.14 × 1.85 × 1.05 | -9.65, 1.875, -1.6 | #3F5560 | 40 | hull |
| TownHall_Lintel_Win_E1 | proud stone lintel over Win_E1, y 2.80-2.96 | 0.24 × 0.16 × 1.35 | -9.66, 2.88, -1.6 | #CFC7B8 | 12 | hull |
| TownHall_Sill_Win_E1 | proud stone sill under Win_E1, y 0.83-0.95 | 0.28 × 0.12 × 1.35 | -9.67, 0.89, -1.6 | #CFC7B8 | 12 | hull |
| TownHall_Win_E2 | winboard window glass 1.05 x 1.85 m at y 0.95-2.80, z 1.30 on the east wall | 0.14 × 1.85 × 1.05 | -9.65, 1.875, 1.3 | #3F5560 | 40 | hull |
| TownHall_Lintel_Win_E2 | proud stone lintel over Win_E2, y 2.80-2.96 | 0.24 × 0.16 × 1.35 | -9.66, 2.88, 1.3 | #CFC7B8 | 12 | hull |
| TownHall_Sill_Win_E2 | proud stone sill under Win_E2, y 0.83-0.95 | 0.28 × 0.12 × 1.35 | -9.67, 0.89, 1.3 | #CFC7B8 | 12 | hull |
| TownHall_Win_E3 | window window glass 1.05 x 1.85 m at y 0.95-2.80, z 4.20 on the east wall | 0.14 × 1.85 × 1.05 | -9.65, 1.875, 4.2 | #3F5560 | 40 | hull |
| TownHall_Lintel_Win_E3 | proud stone lintel over Win_E3, y 2.80-2.96 | 0.24 × 0.16 × 1.35 | -9.66, 2.88, 4.2 | #CFC7B8 | 12 | hull |
| TownHall_Sill_Win_E3 | proud stone sill under Win_E3, y 0.83-0.95 | 0.28 × 0.12 × 1.35 | -9.67, 0.89, 4.2 | #CFC7B8 | 12 | hull |
| TownHall_Win_W1 | window window glass 1.05 x 1.85 m at y 0.95-2.80, z -2.20 on the west wall | 0.14 × 1.85 × 1.05 | 9.65, 1.875, -2.2 | #3F5560 | 40 | hull |
| TownHall_Lintel_Win_W1 | proud stone lintel over Win_W1, y 2.80-2.96 | 0.24 × 0.16 × 1.35 | 9.66, 2.88, -2.2 | #CFC7B8 | 12 | hull |
| TownHall_Sill_Win_W1 | proud stone sill under Win_W1, y 0.83-0.95 | 0.28 × 0.12 × 1.35 | 9.67, 0.89, -2.2 | #CFC7B8 | 12 | hull |
| TownHall_Win_W2 | window window glass 1.05 x 1.85 m at y 0.95-2.80, z 0.20 on the west wall | 0.14 × 1.85 × 1.05 | 9.65, 1.875, 0.2 | #3F5560 | 40 | hull |
| TownHall_Lintel_Win_W2 | proud stone lintel over Win_W2, y 2.80-2.96 | 0.24 × 0.16 × 1.35 | 9.66, 2.88, 0.2 | #CFC7B8 | 12 | hull |
| TownHall_Sill_Win_W2 | proud stone sill under Win_W2, y 0.83-0.95 | 0.28 × 0.12 × 1.35 | 9.67, 0.89, 0.2 | #CFC7B8 | 12 | hull |
| TownHall_Win_B1 | winboard window glass 1.05 x 1.85 m at y 0.95-2.80, x 5.00 on the back wall | 1.05 × 1.85 × 0.14 | 5, 1.875, 6.6 | #3F5560 | 40 | hull |
| TownHall_Lintel_Win_B1 | proud stone lintel over Win_B1, y 2.80-2.96 | 1.35 × 0.16 × 0.24 | 5, 2.88, 6.61 | #CFC7B8 | 12 | hull |
| TownHall_Sill_Win_B1 | proud stone sill under Win_B1, y 0.83-0.95 | 1.35 × 0.12 × 0.28 | 5, 0.89, 6.62 | #CFC7B8 | 12 | hull |
| TownHall_Win_B2 | winboard window glass 1.05 x 1.85 m at y 0.95-2.80, x -5.00 on the back wall | 1.05 × 1.85 × 0.14 | -5, 1.875, 6.6 | #3F5560 | 40 | hull |
| TownHall_Lintel_Win_B2 | proud stone lintel over Win_B2, y 2.80-2.96 | 1.35 × 0.16 × 0.24 | -5, 2.88, 6.61 | #CFC7B8 | 12 | hull |
| TownHall_Sill_Win_B2 | proud stone sill under Win_B2, y 0.83-0.95 | 1.35 × 0.12 × 0.28 | -5, 0.89, 6.62 | #CFC7B8 | 12 | hull |
| TownHall_Wall_Front | front brick wall 19.2 x 3.2 m, z -4.35..-4.05, stained brick base | 19.2 × 3.2 × 0.3 | 0, 1.6, -4.2 | #A85A44 | 136 | hull |
| TownHall_Wall_Back | back brick wall 19.2 x 3.2 m, z 6.25..6.55, door and two boarded windows | 19.2 × 3.2 × 0.3 | 0, 1.6, 6.4 | #A85A44 | 136 | hull |
| TownHall_Wall_E | east brick wall 10.9 m deep, x -9.6..-9.3, z -4.35..6.55, three windows | 0.3 × 3.2 × 10.9 | -9.45, 1.6, 1.1 | #A85A44 | 136 | hull |
| TownHall_Wall_W | west brick wall 10.9 m deep, x 9.3..9.6, z -4.35..6.55, two windows | 0.3 × 3.2 × 10.9 | 9.45, 1.6, 1.1 | #A85A44 | 136 | hull |
| TownHall_Foundation | stone plinth strip front 0.55 m high, 0.15 m proud, z -4.50..-4.30 | 19.44 × 0.55 × 0.2 | 0, 0.275, -4.4 | #CFC7B8 | 56 | hull |
| TownHall_Foundation_B | stone plinth strip back 0.55 m high, 0.15 m proud, z 6.50..6.70 | 19.44 × 0.55 × 0.2 | 0, 0.275, 6.6 | #CFC7B8 | 56 | hull |
| TownHall_Foundation_E | stone plinth strip east 0.55 m high, 0.14 m proud, x -9.79..-9.59 | 0.2 × 0.55 × 10.9 | -9.69, 0.275, 1.1 | #CFC7B8 | 56 | hull |
| TownHall_Foundation_W | stone plinth strip west 0.55 m high, 0.14 m proud, x 9.59..9.79 | 0.2 × 0.55 × 10.9 | 9.69, 0.275, 1.1 | #CFC7B8 | 56 | hull |
| TownHall_Shoe_W | downspout shoe at the foot of the west rear downspout, z 6.59..6.93 | 0.14 × 0.3 × 0.34 | 9.2, 0.15, 6.76 | #8A8D89 | 12 | hull |
| TownHall_Shoe_E | downspout shoe at the foot of the east rear downspout, z 6.59..6.93 | 0.14 × 0.3 × 0.34 | -9.2, 0.15, 6.76 | #8A8D89 | 12 | hull |
| TownHall_Notice_Post_A | notice kiosk post left at x 7.55, z -5.30, y 0-2.20 | 0.14 × 2.2 × 0.14 | 7.5, 1.1, -5.3 | #B87D5B | 40 | hull |
| TownHall_Notice_Post_B | notice kiosk post right at x 5.85, z -5.30, y 0-2.20 | 0.14 × 2.2 × 0.14 | 5.8, 1.1, -5.3 | #B87D5B | 40 | hull |
| TownHall_Notice_Board | notice kiosk board 1.86 x 1.25 m at y 0.82-2.07, z -5.50..-5.38, six pale paper sheets, no lettering | 1.86 × 1.25 × 0.12 | 6.65, 1.445, -5.44 | #B87D5B | 20 | hull |
| TownHall_Notice_Roof_W | notice kiosk rust roof west slope, ridge x 6.70 at 2.62 down to x 8.00 at 2.30 | 1.3 × 0.44 × 0.44 | 7.3, 2.4, -5.4 | #C05B41 | 12 | hull |
| TownHall_Notice_Roof_E | notice kiosk rust roof east slope, ridge x 6.70 at 2.62 down to x 5.40 at 2.30 | 1.3 × 0.44 × 0.44 | 6, 2.4, -5.4 | #C05B41 | 12 | hull |

## Ink (all hulled parts, class thickness 0.030 m)

- **Ink mesh:** `TownHall_ink`
- Solidify 0.030 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Class ink thickness from `models/STYLE_BLENDER.md` (building = 0.030 m).
- **Hull manifest:** 102 hull, 0 detail parts (102 rows). Hull: TownHall_Roof_Front, TownHall_Roof_Front_Eave, TownHall_Roof_Back, TownHall_Roof_Back_Mid, TownHall_Roof_Back_Dark, TownHall_Roof_Back_Eave, TownHall_Ridge_Cap, TownHall_Gable_W, TownHall_Gable_E, TownHall_Gable_Trim_WF, TownHall_Gable_Trim_WB, TownHall_Gable_Trim_EF, TownHall_Gable_Trim_EB, TownHall_Chimney_W, TownHall_Chimney_E, TownHall_Chimney_Cap_W, TownHall_Chimney_Cap_E, TownHall_RoofVent_Louver, TownHall_RoofVent_Capped, TownHall_Louver_W, TownHall_Louver_E, TownHall_Pediment, TownHall_Portico_Roof_W, TownHall_Portico_Roof_E, TownHall_Entablature, TownHall_Gutter_F, TownHall_Gutter_B, TownHall_Cornice_F, TownHall_Cornice_B, TownHall_Downspout_W, TownHall_Downspout_E, TownHall_Hopper_W, TownHall_Hopper_E, TownHall_Porch_Slab, TownHall_Step_Mid, TownHall_Step_Low, TownHall_Pedestal_W, TownHall_Pedestal_E, TownHall_Pedestal_Cap_W, TownHall_Pedestal_Cap_E, TownHall_Col_L1, TownHall_Col_L2, TownHall_Col_R1, TownHall_Col_R2, TownHall_Door_Leaf_R, TownHall_Door_Leaf_L, TownHall_Door_Frame_R, TownHall_Door_Frame_L, TownHall_Door_Threshold, TownHall_Door_Lintel_F, TownHall_Back_Door, TownHall_Lintel_Back_Door, TownHall_Rear_Stoop, TownHall_Lamp_Front, TownHall_Lamp_Front_Arm, TownHall_Lamp_Back, TownHall_Lamp_Back_Arm, TownHall_Win_Front_L1, TownHall_Lintel_Win_Front_L1, TownHall_Sill_Win_Front_L1, TownHall_Win_Front_L2, TownHall_Lintel_Win_Front_L2, TownHall_Sill_Win_Front_L2, TownHall_Win_Front_R1, TownHall_Lintel_Win_Front_R1, TownHall_Sill_Win_Front_R1, TownHall_Win_E1, TownHall_Lintel_Win_E1, TownHall_Sill_Win_E1, TownHall_Win_E2, TownHall_Lintel_Win_E2, TownHall_Sill_Win_E2, TownHall_Win_E3, TownHall_Lintel_Win_E3, TownHall_Sill_Win_E3, TownHall_Win_W1, TownHall_Lintel_Win_W1, TownHall_Sill_Win_W1, TownHall_Win_W2, TownHall_Lintel_Win_W2, TownHall_Sill_Win_W2, TownHall_Win_B1, TownHall_Lintel_Win_B1, TownHall_Sill_Win_B1, TownHall_Win_B2, TownHall_Lintel_Win_B2, TownHall_Sill_Win_B2, TownHall_Wall_Front, TownHall_Wall_Back, TownHall_Wall_E, TownHall_Wall_W, TownHall_Foundation, TownHall_Foundation_B, TownHall_Foundation_E, TownHall_Foundation_W, TownHall_Shoe_W, TownHall_Shoe_E, TownHall_Notice_Post_A, TownHall_Notice_Post_B, TownHall_Notice_Board, TownHall_Notice_Roof_W, TownHall_Notice_Roof_E. Detail: none.
- Hull rule: every `hull` row has min dimension ≥ 0.064 m; thinnest parts are the lamp arms 0.10 m, downspouts and louver 0.12-0.14 m, notice posts 0.14 m, door leaves 0.14 m, window lintels/sills 0.16-0.22 m, steps 0.18-0.36 m.
- Ink material `ink`: base #2A1C14, roughness 1.0, metallic 0, specular 0, emission 0, alpha 1, backface culling ON, no `COLOR_0`. Paint `Col` (Byte Color, Face Corner) holds the 3 value steps: light (1.00, 1.00, 1.00) for d ≥ 0.20, mid (0.80, 0.75, 0.68) for -0.25 ≤ d < 0.20, dark (0.56, 0.46, 0.38) for d < -0.25, d = dot(face normal, normalize(0.4, 0.5, 0.75)).
- Painted material `mat_town-hall`: one 1024 px sRGB hand-painted atlas `models/town-hall/town-hall-paint.png`, 102 tiles sized to the main face aspect (one per part; wall 384 × 64 / 224 × 66, roof strips 320 × 115 / 42 / 40 / 32 / 12 / 10, pediment 384 × 149, gables 224 × 96, columns 24 × 128, windows 56 × 100, door leaves 48 × 112, notice board 96 × 64 px); every face is mapped with one uniform texel scale in u and v over its projection side (measured on the layout: UV anisotropy median 1.000, max 1.324, max on faces ≥ 0.5 m² 1.266); every tile is built from 3 flat value steps plus clean ordered parallel hatch on the dark step only, with flat accent colours for functional details (glass, brass, tiles); no dots, leaf blobs, scratches or streaks; palette from swatches 01-07; no lettering; roughness 0.95, metallic 0, specular 0.10, doubleSided true, atlas multiplied by paint `Col`, no other maps. Atlas gate: PIL L min ≥ 44 (hard; measured 50), atlas min 50 / max 216 / mean 107.16 (hard 95-115, 2-band 100-110), roof tiles all min ≥ 65 (G9 min ≥ 60; hatch ink L 65): Ridge_Cap mean 102.5, Portico_Roof_W/E 104.2, Notice_Roof_W/E 102.0, main roof strips Roof_Front 105.6 / Roof_Front_Eave 80.1 / Roof_Back 124.9 / Roof_Back_Mid 103.5 / Roof_Back_Dark 81.6 / Roof_Back_Eave 80.1, area-weighted main roof mean 103.2 (G9 mean ≥ 95), darkest tile mean 80, brightest tile mean 176. Ink growth cap 0.045 m (measured 0.0450, 1082 clamped, 87 grounded, 2429 inner faces dropped), ink top clamped at 8.630 m.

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
| `TownHall_Flagpole_Stump` | `TownHall_Paint` | old-only; the Drive sheet has a clock gable and 2 brick chimneys, no flagpole |
| `TownHall_Foundation` | `TownHall_Foundation` |  |
| `TownHall_ink` | `TownHall_Paint` |  |
| `TownHall_Notice_Board` | `TownHall_Notice_Board` |  |
| `TownHall_Paint` | `TownHall_Paint` |  |
| `TownHall_Portico_Floor` | `TownHall_Porch_Slab` | porch slab top 0.54 m |
| `TownHall_Portico_Roof` | `TownHall_Pediment` | clock pediment + pediment gables |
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

- [ ] Bounds: x -9.9..9.9, y 0..8.6, z -6.95..6.95 m
- [ ] Collision box matches Bounds: x -9.9..9.9, y 0..8.6, z -6.95..6.95 m
- [ ] Budget: paint tris 4492 / cap 6000; ink tris 4492; total 8984 / cap 20000; draws 2 / max 3; materials 2 / max 2; atlas 1024 px; GLB < 1536 KB
- [ ] Hull manifest: 102 hull, 0 detail parts (102 rows)

(GLASS parts: none. Paint tris 4492 is inside the 2-band 3,000-5,500 range; GLB 681228 B = 665.3 KB, measured by `precheck_layout.py`.)

## Region order (roof → doors → walls → ground)

1. Roof first (stage 1): rust metal roof strips Roof_Front, Roof_Front_Eave, Roof_Back, Roof_Back_Mid, Roof_Back_Dark, Roof_Back_Eave (19.8 m wide, 0.26 m thick, ridge 7.90, eaves 2.95; each strip is its own closed convex part so no eave lintel or vent sits inside a roof bounding box), Ridge_Cap, brick Gable_W/E triangles + 4 cream raking bargeboards, Chimney_W/E 0.80 × 1.92 × 0.80 at x ±6.80 z 2.40 on the rear slope with stone caps to 8.56, RoofVent_Louver / RoofVent_Capped, Louver_W/E 0.85 × 1.05 m in both gables, Pediment 11.5 m with clock, Portico_Roof_W/E slopes to y 8.60, Entablature 11.5 × 0.6 × 2.6 with 24 dentils, Gutter_F/B, Cornice_F/B, Downspout_W/E + Hopper_W/E — 33 parts, 2052 tris. Checked against sheet 01/02/03/04/05.
2. Doors, windows, porch next (stage 2): Porch_Slab 11.5 × 0.54 × 2.0, Step_Mid (top 0.36) and Step_Low (top 0.18) 4.60 m wide, brick Pedestal_W/E + stone caps, 4 cream columns Col_L1/L2/R1/R2 (outer from y 0.96, inner from 0.54, to 3.30), sage double door Door_Leaf_L/R 0.98 × 2.40 m y 0.54..2.94 with cream frames, stone threshold, cream lintel, brass handles on the leaves, Back_Door + Rear_Stoop + Lintel_Back_Door, Lamp_Front/Lamp_Back on iron arms, 3 front windows + 3 east + 2 west + 2 back windows (8 of 10 boarded: Win_Front_L1/L2/R1, Win_E2, Win_B1/B2 with planks on the window tiles; Win_E1/Win_E3/Win_W1/Win_W2 glass), 10 stone lintels and 10 sills — 54 parts, 1524 tris. Checked against sheet 01/03/04/06.
3. Walls (stage 3): Wall_Front / Wall_Back (19.2 × 3.20 × 0.30 at z -4.35 / 6.55), Wall_E / Wall_W (10.9 × 3.20 × 0.30 at x ±9.60), brick courses 12 rows — 4 parts, 544 tris. Checked against sheet 01/03/04.
4. Ground last (stage 4): stone Foundation / Foundation_B / Foundation_E / Foundation_W plinth y 0..0.30, Shoe_W/E downspout shoes, free-standing notice kiosk Notice_Post_A/B 0.14 × 2.20 m, Notice_Board 1.86 × 1.25 m (blank paper sheets), Notice_Roof_W/E rust gable — 11 parts, 372 tris. Checked against sheet 01.
