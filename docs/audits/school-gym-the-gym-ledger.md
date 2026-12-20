# School Gym (The Gym) ledger and gate sheet (new bar)

Status: ledger open for the rebuild. Written 20 Dec 2026.
Branch: `audit/school-gym-the-gym-ledger`, base `a0d37780` (after PR #348 rider-a-slate docs merge).
Model under rebuild: `school-gym-the-gym`; current file at base: `models/school-gym-the-gym/school-gym-the-gym.glb` (756,568 B, SHA-256 `428df7c7cc2b873318bc0c95fc142da0adb91c6a21fc83581330a424f1f19f27`). No model or placement edit is made in this docs PR.
Bar: `docs/building-audit-bar.md` gates G1-G15 and evidence E1-E6, exactly as written. **No bar edit.** Old 8 = new 5. PASS needs 9-10 with zero must-fix.
Order: roof, then doors, then walls, then ground. The worker builds in this order and the audit scores in this order; each region must reach 8+/10 with no zero check before the next region starts.

**Bar application note (documented rulings, bar text unchanged).** The bar's style and paint rows name fire-station forms (stepped parapet, tower, shield, `FIRE STATION No. 2`) and G10 names fire-station art. For this building the sheet form language in Section 0 and the SG rows applies: brick box with arched barrel roof, cream stone trim, sage-grey standing-seam roof, arch-headed windows. G10 allow-list for `school-gym-the-gym` is **empty** (the sheet has no lettering, sign, numeral or logo); any letter or digit is a G10 fail. G7/G8/G9, G11-G15, E1-E6, the 5-part scoring and the region order are unchanged and not softened.

## 0. Sheet read and ruler scale

- Drive Refs folder listed: `1pbUri2_u2Q5wxWEZjxGklvCPQb1ky965` (gym query).
- **Master:** `roger-school-gym-the-gym-ref-sheet.webp`, Drive id `1ahgNp03AzVFoVZgs4uEkmX2HuZPQYh0_`.
- Master file: 779,088 B, MD5 `a80a20bf3bf055411851ca2f7990bc4c`, SHA-256 `32ea7c3f651059e5526a7712a9ba95c1c8ad13164250ad1fb40758e436e293ad`, 1792 x 1344 px RGB WebP. Repo copy `refs/roger-school-gym-the-gym-ref-sheet.webp` is byte-identical (same bytes, SHA-256 and size). Only one gym sheet.
- Header: `ROGERSVILLE AFTER THE QUIET`, `THE GYM`, `Small Alabama School Gymnasium`, `SURVIVAL GAME — BUILDING ASSET 03`, `3D REFERENCE SHEET / EXTERIOR MODEL`, `ORIGINAL DESIGN — NO LOGOS / NO MASCOTS`.
- Design notes read: `Small-town Alabama brick gym, 1950s utilitarian`; `arched barrel roof = signature silhouette`; `tall windows for interior daylight`; `faded exterior court = playable landmark`; `quiet decay: weeds, peeling paint, no clutter`.
- Panels (approximate pixel boxes in the 1792 x 1344 image):
  - Hero `HERO VIEW — FRONT THREE-QUARTER`: x 210-1120, y 55-470.
  - Hero `THREE-QUARTER — REAR / SIDE`: x 1240-1790, y 55-470.
  - `FRONT ELEVATION`: x 30-360, y 580-880.
  - `SIDE ELEVATION — LONG SIDE (WEST)`: x 400-880, y 580-880.
  - `BACK ELEVATION`: x 920-1230, y 580-880.
  - `ROOF — TOP VIEW`: x 1250-1790, y 580-900.
  - Details: `DETAIL — DOUBLE DOORS (FRONT)` x 20-360, y 890-1190; `DETAIL — TALL WINDOW` x 360-720; `DETAIL — EAVE / RIDGE VENT` x 720-1030; `DETAIL — FADED COURT MARKINGS (OUTSIDE)` x 1030-1290; `DIMENSION GUIDE — SECTION (CUT LOOK)` x 1290-1770, y 890-1190.
  - Bottom row: `MATERIAL SWATCHES` 01-05 x 20-900, `PALETTE — MUTED CREAM / RUST / SAGE` x 920-1290, `5'-6" FIGURE FOR SCALE` x 1300-1400, `SCALE: 1 UNIT = 1 FT / GAME-READY / LOD0-LOD2 FRIENDLY` bar x 1450-1750, y 1200-1330.
- Printed dimension labels: body `64'-0" x 28'-0"` = 19.507 x 8.534 m; front width 28'-0" = 8.534 m; side length 64'-0" = 19.507 m; eave `22'-6"` = 6.858 m; ridge `28'-0"` = 8.534 m; roof rise 5'-6" = 1.676 m; section `28'-0" CLEAR SPAN` (interior span label, not the exterior body width); scale figure `5'-6"` = 1.676 m.
- The sheet is a drawn concept sheet, not orthographic. Each elevation has its own scale; the vertical drawings are compressed and the roof rise is exaggerated. Read every height from the printed height line (bar 3.4); never take a height from a width scale.

| Panel | Dimension line / label | Arrow-tip or drawn pixels | px/m | Notes |
|---|---|---|---|---|
| 01 FRONT ELEVATION | 28'-0" width (8.534 m) | brick wall x 53-334 = 281 px | 32.9 horizontal | Wall centre x 193.5. |
| 01 FRONT ELEVATION | 22'-6" eave, 28'-0" ridge | cornice/eave about y 705 to ground y 843 = 138 px; apex y 620 | about 20.1 vertical (eave); drawn apex 223 px above ground = 26.1 px/m | Vertical is not one scale; drawn rise 85 px = about 4.2 m at wall scale vs label 1.676 m. Printed lines govern. |
| 02 SIDE ELEVATION (WEST) | 64'-0" width (19.507 m) | brick wall x 428-860 = 432 px | 22.15 horizontal | 5 arched windows, centres x 482, 560, 638, 716, 794. |
| 02 SIDE ELEVATION (WEST) | 22'-6" label (right side prints `TO RIDG...`) | eave y about 705 to ground y 849 = 144 px; apex y 621 | about 20.9 vertical | Drawn roof rise again exaggerated; labels govern. |
| 03 BACK ELEVATION | 28'-0" width (8.534 m) | brick wall x 938-1212 = 274 px | 32.1 horizontal | Wall centre x 1075. Back left label `22'-6" TO RIDGE` is a typo (T3). |
| 03 BACK ELEVATION | 28'-0" ridge (right label; left label typo) | apex y 636, eave y about 706, ground y 842 | about 23.5 vertical | Use 6.858 eave / 8.534 ridge. |
| 04 ROOF — TOP VIEW | 64'-0" arrow (19.507 m) | x 1291-1747 = 456 px | 23.38 | Roof plan curved at corners; roof x about 1287-1752; ridge vent box x 1325-1720, y 701-737. |
| Detail tall window | none | arch 3 cols x 5 rows; drawn height/width about 2.0 | n/a | Wall-filling window: use wall fractions (C21). |
| Detail double doors | none | 2 leaves; each 2 cols x 3 rows glass + 2 lower panels; 2 risers | n/a | Person-scale: door 2.20 m tall (bar 3.3 R5). |
| Detail eave/ridge vent | none | long standing-seam field, raised ridge vent with louvers | n/a | Vent length 16.5 m from roof plan. |
| Detail court markings | `(OUTSIDE)` | faded key/centre lines and cracks | n/a | Outside label + G12: inside the 9 x 21.2 slab only, clean 3-band art (T5). |
| Section guide | 22'-6" TO EAVE, 28'-0" TO RIDGE, 28'-0" CLEAR SPAN | arch barrel section | n/a | Confirms eave 6.858 and ridge 8.534. |
| Swatches 01-05 | none | brick, cream stone/paint, roof metal, doors/frames, asphalt/court | n/a | Palette and material families below. |

- **Palette read:** `#F2EAD8 CREAM`, `#B65A3E RUST`, `#8A4B36 DARK BRICK`, `#7A8B6F SAGE`, `#4E5B52 PINE/INK`. Sheet ink outline `#2B2E2A` is not the game ink; bar G3 ink `#2A1C14` (42,28,20) wins (T7).
- **Swatches read:** 01 brick weathered red (use #8A4B36 family, 3 value bands); 02 trim cream stone/paint (#F2EAD8 family); 03 roof sage-grey metal (mid value, never near-black; G9); 04 doors/frames sage green (#7A8B6F family, frame bars #4E5B52); 05 asphalt/court faded grey-green with faded cream court lines (inside slab only). Rust and wear are palette steps only, never blobs (G7).
- **Pixel read method:** Pillow crops, pixel runs and colour-component boxes on the downloaded master; read error about +-2 px per line.

## 1. Sheet-to-model conflicts and Section 3.3 resolutions

Each row is a resolution to record in the audit decision log. `3.3 Rn` means Section 3.3 rule n of `docs/building-audit-bar.md`.

| ID | Conflict found on the sheet | Resolution by Section 3.3 | Model ruling |
|---|---|---|---|
| C1 | Hero 3/4 shows a projecting gabled entry porch with pitched roof and transom over the double doors. Front, side and back elevations show a flush brick wall, no porch, no projecting bay, no transom. | 3.3 R2: elevation 01 beats the 3/4 hero view. | Flush front wall, no porch/bay/pediment/transom. Old `Entry_Block`, `Entry_Pediment` geometry dropped; names kept as empties. |
| C2 | Hero 3/4 suggests an arched front window; Front elevation shows rectangular sash windows flanking the door. | 3.3 R2: Front elevation wins. | 2 rectangular front sash windows, 2 cols x 3 rows each (SG-30). |
| C3 | Back elevation left label prints `22'-6" TO RIDGE`; Front and Section print `22'-6" TO EAVE` and `28'-0" TO RIDGE`; Back right label prints `28'-0" TO RIDGE`. | 3.3 R2 + printed height lines: Section and Front labels win. | Eave 6.858 m, ridge 8.534 m. Ignore the back `22'-6" TO RIDGE` typo. |
| C4 | Drawn vertical scale is inconsistent: roof rise drawn about 85 px (about 4.2 m at the wall scale) vs printed 5'-6" = 1.676 m; door drawn about half the wall height; front 32.9 px/m horizontal vs about 20 px/m vertical. | 3.3 R1/R5 + bar 3.4: widths from width lines, heights from height lines; person-scale things take absolute metres; wall-filling things take wall fractions. | Body 8.534 x 19.507; eave 6.858; ridge 8.534; doors 2.20 high; front sash 1.10 x 1.70; tall side windows are wall-filling (SG-31). |
| C5 | Detail court markings is labelled `(OUTSIDE)`; hero and side show court lines, cracks, weeds, grass, hoop and pole outside the building. | 3.3 R1 + G12: footprint rect wins. | Only the 9.0 x 21.2 slab inside the frozen rect. Faded court line flat art only inside the slab. No hoop, goal, pole, grass, terrain, road or sidewalk geometry (SG-42, SG-43). |
| C6 | Sheet shows quiet decay: weeds at the base, peeling paint, cracks, rust streaks on roof/seams. | G7 bans dirty helpers: no blobs, wear patches, ellipses, grain, cracks, streaks, wavy hatch. | Clean 3-band tiles with ordered ink hatch on the dark band only. No painted cracks, peel, rust streaks or weed blobs. Weed tufts optional P3 geometry only inside the slab (SG-46). |
| C7 | Sheet ink outline `#2B2E2A`; palette `#4E5B52 PINE/INK`; bar G3 ink `#2A1C14` (42,28,20). | G3 fixed ink wins. | Ink material `#2A1C14`, roughness 1.0, metallic 0, specular 0, no `COLOR_0` on ink. `#4E5B52` is for painted frame/slat/flat art only. |
| C8 | Sheet has no lettering, no sign, no numerals, no mascot, no banner. Old spec/model has a blank `Name_Tablet` 2.6 x 0.5 m on the front. | G10 + 3.3 R7: only sheet art is allowed; the gym sheet has none. | G10 allow-list empty. No tablet geometry, no letters/digits/logos anywhere, no panel titles/dimensions/notes. `Gym_Name_Tablet` empty (SG-38). |
| C9 | Old model has a projecting `Entry_Block` 4.6 x 4.8 x 0.6 m, `Entry_Pediment` 5.2 x 0.5 x 1.0 m, `Name_Tablet` 2.6 x 0.5 m, 3 steps, 1 gable vent, 2 lanterns, rectangular side windows, no front windows, solid roof end caps. | 3.3 R4: old model is not the reference; sheet wins. Old names stay as empties or documented mapping. | All old-only geometry dropped or rebuilt to the SG rows; names kept per Section 6. |
| C10 | No separate east or west long-side elevation; panel 02 is labelled `LONG SIDE (WEST)`; the rear 3/4 hero shows the other long side with the same arched windows. | 3.3 R3/R2: no west vs east conflict for a symmetric gym; hero confirms same window family. | Same 5 arched windows on both +X and -X long sides at the same z centres (SG-31). |
| C11 | Back elevation shows one gable louver, one small rectangular window on the left, one single door on the right, 2 low steps and one gooseneck lantern. Old model has 1 door + 1 window, no back louver, no steps, no back lantern. | 3.3 R4: sheet wins. | Back louver centered y 6.95-7.95; window at x -2.70 (2x2 panes); single door at x +2.75 on 2 steps; 1 back lantern above door (SG-19..SG-21, SG-32). |
| C12 | Front elevation shows 3 lanterns: one above each front window and one low lantern to the viewer's right of the door. Old model has 2 lanterns at x +-2.0, y 2.84-3.16. | Sheet wins. Front panel right = model -X (camera in front at -Z looks +Z). | 4 lanterns total: 3 front (above left window x -2.75, above right window x +2.75, low right-of-door at x -1.75) + 1 back above door at x +2.75 (SG-18, SG-21). |
| C13 | Front double door: sheet detail shows 2 leaves, each 2 cols x 3 rows glass (6 panes) over 2 lower vertical panels, stone jambs/lintel with raised keystone, 2 concrete steps. Old model has 2 leaves 1.1 x 2.6 m on 3 steps, no glass rows, no stone surround, no keystone. | 3.3 R4/R5: sheet wins; person-scale door 2.10-2.20 m tall. | 2 leaves each 1.10 x 2.20 m, y 0.45-2.65, on 2 steps, stone surround 2.88 m wide with keystone, blank sage green (SG-15..SG-17). |
| C14 | Roof top view shows a raised ridge vent along the crown and curved barrel roof with standing seams; side and 3/4 show the ridge vent; old model has no ridge vent and metal roof end caps with no brick gable infill. | 3.3 R4: sheet wins. | Brick arched gable infill front/back, cream raking cornice, 30 standing seams, ridge vent 16.5 x 1.5 m with cap top 8.70 m (SG-01..SG-05). |
| C15 | Front and back gable ends each have one rectangular louver high in the brick gable (cream stone frame, dark horizontal slats). Old model has one `Gable_Vent` 1.0 x 0.8 m at y 5.90-6.70 in front of the pediment, none on back. | 3.3 R4: sheet wins. | 2 gable louvers, each 1.20 x 1.00 m, centered x 0, y 6.95-7.95, front and back, cream frame with 7 dark slats (SG-06). |
| C16 | Long-side walls show brick pilasters at the corners and between every window, each with cream stone capitals under the eave and cream belt blocks at spring/lintel height. Old model has no pilasters, capitals or cornice. | 3.3 R4: sheet wins. | 12 pilasters (4 corner + 8 intermediate long side), 12 capitals y 6.25-6.55, 12 belt blocks y 3.10-3.35, cream stone (SG-33, SG-34). |
| C17 | Side elevation shows 5 tall arched windows per long side (3 cols x 5 rows) with cream arch/kestone/sill; old model has 5 rectangular windows 1.10 x 2.60 m at y 2.1-4.7, z -6,-3,0,3,6, painted 2x2 panes. | 3.3 R4/R5: sheet wins; wall-filling windows take wall fractions (C21). | 10 arched windows, each 1.85 m wide, sill 1.35, spring 5.35, arch top 6.275, 3 cols x 5 rows, stone surround + keystone + sill, centres spaced 3.54 m at z -6.88, -3.34, +0.20, +3.74, +7.28 on both +-X walls (SG-31). |
| C18 | Front wall is 8.1 m wide in the old model; sheet body is 8.534 m wide + roof overhang; old length 18.4 m vs sheet 19.507 m. | 3.3 R1/R4: sheet body wins inside frozen footprint. | Body 8.534 x 19.507 m at x +-4.267, z -9.554..+9.953; gross paint bounds stay 9.000 x 21.200 m inside the frozen footprint (SG-28, SG-48). |
| C19 | Old model id is not wired; the old planned slot `high-school` is the whole campus row footprint [126, 52]; `data/game/building_overrides.json` has no `school-gym-the-gym` row at base `a0d37780`. | Frozen layout wins. Do not move or resize `high-school` or the `gym` landmark. | Keep `high-school` row untouched; code lane adds `school-gym-the-gym` row with footprint [9, 21.2], clear [0, 0], pad 0, old null, collide true. See Section 3.3 and G14. |
| C20 | Standing water/ground: sheet front shows a concrete apron/walk in front and asphalt court around; old slab is 9 x 21.2 x 0.15 with painted cracks, weed blocks and 2 weed meshes; bar G12 forbids terrain outside the rect and G7 forbids dirty paint. | 3.3 R1 + G12/G7: slab inside frozen rect only; clean art. | Keep slab 9.0 x 21.2 x 0.15 inside x +-4.5, z +-10.6. Clean apron tile with faded court lines inside the rect only; no cracks/weed blobs; no outside ground. Weeds optional P3 geometry only (SG-42, SG-43, SG-46). |
| C21 | Tall arched side windows are drawn about 2.0 m wide x 4.9-5.2 m tall (about 72 % of the eave height); bar 3.3 R5 gives 1.0 x 1.7 m as a person-scale window example. | 3.3 R5: person-scale things take absolute metres; wall-filling things take wall fractions. The tall side windows are wall-filling (five bays across the long wall). | Side arched windows 1.85 m wide (52 % of the 3.54 m bay) x 4.925 m tall (sill 1.35, arch top 6.275, 91.5 % of eave height, 3 cols x 5 rows). Front and back small windows are person-scale 1.10 x 1.70 and 1.00 x 1.20 m. |
| C22 | Ridge vent rises above the printed 28'-0" ridge line. | 3.3 R1 + G11: printed ridge line 8.534 m gives the G11 ridge window 7.68-9.39 m; roof crown sits at 8.534 m. | Ridge vent cap top 8.70 m = overall max Y; inside the G11 ridge window 7.68-9.39 m. |

## 2. Current model at base: measurements and what it gets wrong

Current files read/measured at base `a0d37780`:

- `models/school-gym-the-gym/school-gym-the-gym.glb`: 756,568 B, SHA-256 `428df7c7cc2b873318bc0c95fc142da0adb91c6a21fc83581330a424f1f19f27`; 32 nodes = root `school-gym-the-gym` + 30 children (2 mesh nodes `Gym_Paint`, `Gym_ink` + 29 preserved empties `Gym_<Part>`); 2 meshes, 2 materials (`ink`, `mat_school-gym-the-gym`), 2 draws; 1 embedded PNG.
- Tris: paint 4,654; ink 4,654; total 9,308. Bounds: paint x -4.5..4.5, y 0..8.55, z -10.6..10.6; ink x -4.5237..4.5237, y 0..8.58, z -10.6301..10.6301. Ink growth at bounds 0.0301 m (z), within the 0.035 m 2-band; `COLOR_0` on paint only, none on ink; ink material baseColorFactor is linear #2A1C14.
- Atlas `models/school-gym-the-gym/school-gym-the-gym-paint.png`: 1024 x 1024 RGB, 13,061 B, SHA-256 `7fb6f5617b03d5714b3825280d4baf7728ddd219004cb909e04fa942d4fbaa25`; embedded image in the GLB is byte-identical (13,061 B, same SHA-256). PIL L: min 39, max 216, mean 89.97; 46,051 px < 44; 392,629 px < 50; 401,578 px < 60. Tiles: Roof min 61 / mean 139.8; Body min 44 / mean 91.8 (17.7 % < 50); Ground_Slab min 61 / mean 125.0; Foundation min 55 / mean 115.1; Door_Leaf_L min 39 / mean 72.7 (14.2 % < 44); Win_PosX_1 min 40 / mean 72.7 (9.7 % < 44).
- Manifest: `school-gym-the-gym` 756,568 B (matches current GLB bytes). README old section claims paint PNG 75,726 B (stale; actual 13,061 B), bounds 9 x 21.2 x 8.55, 29 parts. No `school-gym-the-gym` row in `data/game/building_overrides.json`; `layout_corridor.json` landmark `gym` still points at `high-school`.

| Item | Sheet / ledger target | Current model at base (measured) | Wrong today |
|---|---|---|---|
| Body brick shell | 8.534 w x 19.507 l, x +-4.267, z -9.554..+9.953, plinth top 0.70, wall top/eave 6.858 | `Body` 8.10 x 6.20 x 18.40 at x +-4.05, y 0.65..6.85, z -9.0..9.4 | Short 0.434 m in width and 1.107 m in length; too high bottom (0.65 vs 0.70), wrong wall-top datum to sheet trim. |
| Foundation / plinth | 8.694 w x 0.55 h x 19.667 l, 0.08 proud, y 0.15..0.70 | `Foundation` 8.30 x 0.50 x 18.80, y 0.15..0.65, z -9.2..9.6 | 0.394 m narrow, 0.867 m short, 0.05 m low. |
| Roof barrel | span 8.974 x length 20.207, eave 6.858, crown 8.534, 30 standing seams, sage-grey metal | `Roof` 8.90 x 1.70 x 19.20 at y 6.85..8.55, z -9.4..9.8, plain prism with metal end caps | 0.074 m narrow, 1.007 m short; no seams as clean geometry/tile; no brick gable ends; caps metal instead of brick gable infill. |
| Ridge vent | 1, 16.5 x 1.50 m, cap top 8.70 m, louver banks | none | Missing (0 vs 1). |
| Brick gable infill + raking cornice | 2 gables (front/back), brick to arch, cream raking cornice 0.25 h | none (roof end caps) | Missing (0 vs 2). |
| Eave cornice | 2 runs, cream 0.258 h x 0.10 proud at y 6.60..6.858 | none | Missing. |
| Gable louvers | 2 total, each 1.20 x 1.00 m, x 0, y 6.95..7.95, front and back | `Gable_Vent` 1.0 x 0.8 m at y 5.9..6.7, z -9.10 (only front) | Count 1 vs 2; size 1.0 x 0.8 vs 1.20 x 1.00; height 5.9..6.7 vs 6.95..7.95; back missing. |
| Front double door | 2 leaves, each 1.10 x 2.20 m, y 0.45..2.65, z proud 0.04, 2x3 glass + 2 lower panels, sage, brass pulls | `Door_Leaf_L/R` each 1.10 x 2.60 x 0.16, y 0.75..3.35, z -9.72..-9.56 | 0.40 m too tall; sits at 0.75 vs 0.45; no pane rows on geometry/tile (2x2 old tile rows); wrong door face z. |
| Front entry block/pediment/tablet | not on sheet (flush wall, blank) | `Entry_Block` 4.6 x 4.8 x 0.6 at z -9.6..-9.0; `Entry_Pediment` 5.2 x 0.5 x 1.0 y 5.45..5.95; `Name_Tablet` 2.6 x 0.5 at y 3.5..4.0 | 3 extra sheet-conflicting volumes; must be removed to empties. |
| Front steps | 2 steps: lower 3.45 w x 0.32 d x 0.15 h, upper 3.05 w x 0.32 d x 0.15 h; top 0.45 | `Step_1/2/3` widths 3.6/3.4/3.2, depths 0.8/0.6/0.5, top 0.75, front z -10.6 | 3 steps vs 2; 0.30 m too high; 0.41-0.81 m too deep; too wide. |
| Front windows | 2 sash, each 1.10 x 1.70 m, 2x3 panes, centres x +-2.75, sill 1.30, head 3.00, stone lintel/sill | none | Missing (0 vs 2). |
| Front lanterns | 3: x -2.75 y 3.55; x +2.75 y 3.55; low x -1.75 y 2.55; shade about 0.28 m | 2: `Door_Lantern_L/R` 0.2 x 0.32 x 0.16 at x +-2.0, y 2.84..3.16 | Count 2 vs 3 front (4 total vs 2); all 3 positions wrong; small size. |
| Side arched windows | 10 (5 per side), each 1.85 w x 4.925 h, y 1.35..6.275, 3x5 panes, arch surround + keystone + sill; z -6.88,-3.34,+0.20,+3.74,+7.28 | 10 (`Win_PosX_1..5`, `Win_NegX_1..5`) 1.10 x 2.60 x 0.18, y 2.1..4.7, z -6,-3,0,3,6 at x +-4.12 | 0.75 m too narrow, 2.325 m too short, 0.75 m too low start; centres up to 1.02 m off; rectangular vs arched; 2x2 tile panes vs 3x5. |
| Back door | 1 single plain sage 1.05 x 2.20 m at x +2.75, y 0.45..2.65, z at back wall, flat stone lintel, 2 steps, 1 lantern | `Back_Door` 1.10 x 2.75 at x +2.2, y 0.15..2.90, z 9.35..9.51 | 0.55 m off in x; 0.55 m too tall; no 2 steps/landing, no lintel, no lantern; sits on apron not on step. |
| Back steps | 2 concrete steps 1.40 w x 0.32 d x 0.15 h, top 0.45, at x +2.75 | none | Missing. |
| Back lantern | 1 gooseneck at x +2.75, y about 3.35 | none | Missing. |
| Back window | 1, 1.00 w x 1.20 h, 2x2 panes, x -2.70, sill 1.70, head 2.90, stone lintel/sill | `Back_Window` 1.20 x 1.60 at x -2.2, y 1.6..3.2 | 0.50 m off in x; 0.20 m wide / 0.40 m tall too large; 2x2 vs old 2x2 tile but wrong size/place; no lintel/sill. |
| Brick pilasters + capitals/belts | 12 pilasters (4 corner + 8 side), 12 capitals 0.58 x 0.25 at y 6.25..6.55, 12 belt blocks 0.58 x 0.20 at y 3.10..3.35 | none | Missing all 36 members. |
| Stone plinth / trim | plinth 0.55 h, 0.08 proud; cream lintels/sills/arches/cornice/keystone | only foundation paint; no lintels, sills, arches, keystone, cornice | Missing trim throughout. |
| Ground slab / apron | 9.0 x 21.2 x 0.15, top y 0.15, clean 3-band + ordered hatch, faded court lines inside only | `Ground_Slab` 9.0 x 0.15 x 21.2 same bounds; tile has cracks + weed helper blobs, no hatch; 2 weed meshes `Weed_Front/Rear` 0.8 x 0.5 x 1.0 | Geometry size correct; atlas fails G7/G8; dirty paint and weeds must go (weeds optional P3). |
| Atlas overall | 1024 sRGB identical embedded; 3 bands; ordered hatch dark only; 0 dirty helpers; min >= 44, mean 100.0-110.0; roof tile min >= 60 mean >= 95 | 1024 RGB identical embedded 13,061 B; min 39, mean 89.97, 46,051 px < 44; no ordered hatch on any tile; cracks/weed tile present | Fails G7 and G8; door/window tiles below 44; body mean 91.8 below atlas mean band; roof tile passes atlas min/mean (61 / 139.8). |
| Nodes / manifest / placement | 29 old names kept; manifest bytes = GLB; row in `building_overrides.json` with no warning | 29 old names present; manifest bytes match; **no row** for `school-gym-the-gym`; README paint bytes stale (75,726 vs 13,061) | G14 fails at base until code lane adds the row and README bytes are updated. |

### 2.1 Gates the current model passes under the new bar

Measured on the files: G1 2 materials; G2 2 draws; G3 ink `#2A1C14`, growth 0.0301 m <= 0.035 m, no `COLOR_0` on ink, backface culling on (doubleSided absent on `ink`), hull violations not re-run here (probe/hull manifest to confirm 0); G4 paint 4,654 inside 3,000-5,500; G5 total 9,308 <= 16,000; G6 756,568 B < 1,228,800 B plain GLB; G9 atlas roof tile min 61 >= 60 and mean 139.8 >= 95 (night plane not measured); G11 gross bounds 9.0 x 21.2 x 8.55 inside W 8.1-9.9, D 19.08-23.32, ridge window 7.68-9.39; G12 slab inside rect only. Fails or unproven: G7, G8, G13 (four sides not finished to sheet: no gable infill/cornice/pilasters/back louver), G14 (no placement row), G15 (sheet ledger), G10 is blank and passes lettering only after the old tablet is dropped.

## 3. G11 height ruling, footprint and frozen placement

Method as bar 3.4 / country-church 8.3 / Redrock: read the sheet's own height lines +-10 % as the G11 windows and cross-check the drawn pixels at the panel scale. Printed labels govern, not the drawn rise.

| Gated element | Sheet line (source) | Pixel scan | G11 window (sheet +-10 %) | Model target |
|---|---|---|---|---|
| Footprint W | 64'-0" x 28'-0" body; placement [9, 21.2] | front 281 px / 32.9 = 8.54 m; side 432 px / 22.15 = 19.51 m | W **8.1-9.9 m** (old 9.0 +-10 %) | gross paint bounds 9.000 m (x +-4.5) |
| Footprint D | body 19.507 m | same | D **19.08-23.32 m** (old 21.2 +-10 %) | gross paint bounds 21.200 m (z +-10.6) |
| Body width | 28'-0" = 8.534 m | front x 53-334 = 281 px | **8.277-8.790 m** (+-3 % body) | 8.534 m (x +-4.267) |
| Body length | 64'-0" = 19.507 m | side x 428-860 = 432 px | **18.922-20.092 m** (+-3 % body) | 19.507 m (z -9.554..+9.953) |
| Eave / wall top | 22'-6" = 6.858 m (Front, Section) | cornice/eave y about 705 to ground 843 = 138 px | **6.172-7.544 m** | 6.858 m (cornice band 6.60..6.858) |
| Ridge / roof crown | 28'-0" = 8.534 m (Front, Back right, Section) | apex y 620-636 | **7.681-9.387 m** | 8.534 m; ridge vent cap top 8.70 m = overall max Y |
| Roof rise | 5'-6" = 1.676 m (28'-0" - 22'-6") | drawn about 85 px (not to scale) | 1.508-1.844 m | 1.676 m |
| Origin | - | - | centre x/z +-0.002 m, min y 0 +-0.002 m | paint bounds centre (0, 0) from slab; y min 0 |

### 3.1 Frozen placement and footprint (do not move)

At base `a0d37780` the frozen files say:

- `data/game/building_overrides.json` contains **no** `school-gym-the-gym` row. The only school row is:
  `{"id":"high-school","name":"Lauderdale County High School","anchor":[2782.9,-2121.8],"yaw":197.3,"footprint":[126,52],"clear":[0,0],"pad":0,"old":null,"collide":true,"yOffset":-0.07}`.
- `data/game/layout_corridor.json` landmark: `{"id":"gym","modelId":"high-school","anchor":[2782.9,-2121.8],"zone":"strip-downtown","blueprint":"beacon"}`.
- `models/README.md` and `models/specs/school-gym-the-gym.md`: the id `school-gym-the-gym` is not wired; the code lane adds a new placement row with `footprint [9, 21.2]`, `clear [0, 0]`, `pad 0`, `old null`, `collide true`; `high-school` is the separate campus slot and stays untouched; keep `school-gym-the-gym` out of `MODEL_IDS`.

Rules for this rebuild and audit:

1. **Do not edit** `data/game/building_overrides.json` or `data/game/layout_corridor.json` in the model PR. Do not edit, move, resize or remove the `high-school` row or the `gym` landmark. No other building anchor moves.
2. **Frozen model footprint:** gross paint bounds `9.000 x 21.200 m` (x +-4.5, z +-10.6), origin at ground centre, min y 0. The body is 8.534 x 19.507 m inside it; roof/steps stay inside the slab rect and within G11 bounds. The slab `Ground_Slab` 9.0 x 21.2 x 0.15 at y 0..0.15 is the apron inside the rect; it keeps the paint bounds centred and 9.0 x 21.2.
3. **Code lane wiring (separate lane):** add the `school-gym-the-gym` row with the frozen footprint `[9, 21.2]`, `clear [0, 0]`, `pad 0`, `old null`, `collide true`; anchor, yaw and yOffset are the code lane's lot decision at the intended gym lot and must not move any existing row. The model build does not depend on anchor/yaw (local origin at ground centre).
4. **Evidence dependency:** E1-E6 cameras resolve from that active row (`C`, `yaw` -> `f`, `l`, `r`, `g` from the probe). Without the row, E6 cannot log `buildingOverrides.report()` with a clean active entry and `modelSources['building.school-gym-the-gym'] === 'new:school-gym-the-gym'`; the personal-audit evidence set is then incomplete and the audit cannot PASS (G14/E6). This is a code-lane prerequisite, not a worker model edit.

### 3.2 Expected as-built parameters used by E1-E6 (E6 re-resolves and logs)

With the model at local origin and the row anchor at `C` on the ground (`g` = anchor ground Y, `f` = front unit vector, `l` = viewer left = `f x up`, `r = -l`, `e = 1.60 m`, `K = 1.60`):

- `W = 9.00` (slab/overall width), `D = 21.20` (overall depth), `Ww = 8.534` (front/back wall width), `Dw = 19.507` (side wall length).
- `he = 6.858` (eave), `H = 8.70` (ridge vent cap top = max Y).
- `Lw = 9.554` (front wall plane z -9.554), `Lb = 9.954` (back wall plane z +9.9535), `Lf = 9.904` (front roof eave plane z -9.9035), `Lp = 10.194` (frontmost step plane z -10.194).
- `c_w = (Lw - Lb)/2 = (9.554 - 9.954)/2 = -0.200 m`; `Wc = C + f*(-0.200)`.
- Side wall planes at `Wc + l*(Ww/2 = 4.267)` and `Wc + r*4.267`.
- `R3 = 1.90W = 17.100 m`; `R3/1.414 = 12.091 m`; `R4 = 1.60*(W*cos30 + D*sin30) = 29.430 m`.
- If the as-built bounds differ from these expected numbers, E6 must log the measured paint bounds and planes and re-resolve the arms from them (bar 5.1); the formulas below do not change.

## 4. Feature ledger (SG-01 to SG-52)

Standard tolerances (bar 3.2): count exact; size +-0.15 m or +-10 %, larger; place +-3 % of wall length or +-0.15 m, larger; height +-0.15 m above the apron (apron top = slab top y 0.15); capped by G11 windows. `x` is left-right when looking at the front from outside (model +X is viewer's left on the front, viewer's right on the back); front = -Z, back = +Z; origin = ground centre of the slab. `y` values are model Y (ground 0, apron top 0.15). Rows are numbered in region order: roof, doors, walls, ground. `must` rows are must-fix if wrong; `optional` rows are P3 only.

### 4.1 Roof region (SG-01 to SG-12)

| ID | Feature | Count | Sheet value (panel, pixel read) | Model target | Tolerance / test | Must |
|---|---|---|---|---|---|---|
| SG-01 | Barrel roof, sage-grey standing-seam metal | 1 | Roof top x 1287-1752, y 627-825; 64' arrow x 1291-1747 = 456 px = 19.51 m at 23.38 px/m; side roof top y 621..?; eave label 22'-6", ridge 28'-0" | Barrel span 8.974 m (x +-4.487), length 20.207 m (z -9.904..+10.304), eave 6.858, crown 8.534, rise 1.676, 30 standing seams at pitch 0.65 +-0.10 m, seam-over-eave edge | Size +-0.15 / +-10 %; crown 8.534 +-0.15; eave 6.858 +-0.15; span/len +-0.20; barrel form, not gable/flat; seams readable | must |
| SG-02 | Brick arched gable infill, front and back | 2 | Front brick gable arch x 53-334, apex y 621, eave y about 705; back same x 938-1212, apex y 636 | 2 brick infill walls filling the arch between eave 6.858 and roof barrel underside up to crown 8.534, flush with body wall planes z -9.554 and +9.953, thickness 0.25-0.40 | Count 2; present both ends; no gap > 0.02 to roof; brick tile 3 tones | must |
| SG-03 | Cream stone raking cornice on gable ends | 2 | Front/back cream band on top of brick arch, about 0.25 m tall at the panel scale; x 53-334 front, 938-1212 back | 2 cream stone sticks 0.25 h x 0.10 proud following the arch curve from eave corners (y 6.858) to crown (y 8.534), front and back | Count 2; section 0.20-0.30 h; no floating ends | must |
| SG-04 | Cream stone eave cornice along long sides | 2 runs | Side cream band y about 701-720; front/back return at eave | 2 cream runs 0.258 h (y 6.600..6.858) x 0.10 proud x 19.507 long on +X and -X walls | Present both sides; height 0.20-0.30; continuous, no gap | must |
| SG-05 | Ridge vent | 1 | Roof top detail box x 1325-1720 = 395 px = 16.9 m at 23.38 px/m; y 701-737 = 36 px = 1.54 m; raised along crown in side/hero | 1 ridge vent 16.5 l x 1.50 w x 0.18-0.24 h, centred x 0, z -8.05..+8.45, cap top 8.70, two louvered slat banks (dark pine/grey slats) along the sides | Count 1; length 14.9-18.2; width 1.35-1.65; top 8.70 +-0.15; geometry, not paint-only | must |
| SG-06 | Gable louver vents, front and back | 2 | Front cream-framed louver x 175-213 (38 px = 1.15 m), y 648-694; back x 1057-1095, y 650-692; 7 dark horizontal slats each | 2 vents, each 1.20 w x 1.00 h x 0.14 proud, centred x 0, y 6.95..7.95, one on front wall (z -9.554), one on back wall (z +9.953); cream stone frame, 7 dark horizontal slats | Count 2 (front + back); width 1.05-1.35; height 0.85-1.15; y within 0.15; 7 slats visible as geometry or crisp 3-tone paint on vent tile (not on wall) | must |
| SG-07 | Roof tile and standing-seam finish | 1 | Swatch 03 roof sage-grey metal; roof top seams about every 14 px = 0.60 m | Roof tile: 3 flat value bands (light/mid/dark) in sage-grey family (#8C948C area, mid value), clean ordered ink hatch on dark band only, zero rust streaks/blobs/cracks/weeds; PIL L min >= 60, mean >= 95 | G7 + G9 atlas; hatch L >= 60 on roof tile; min >= 60; mean >= 95; broad tile has 3 tones | must |
| SG-08 | Roof night read (G9) | 1 | E3 night roof shot, rear-right and rear-left mirror | Night preset no lift; visible roof-plane mask logged rect; roof-plane median L >= 22 and >= 55 % of roof pixels > 18 | E3 night files exist, 390 x 844, rect logged; both thresholds met | must |
| SG-09 | Roof joints: no hole, z-fight, floating trim | 1 | Detail eave/ridge vent shows tight seams; hero shows continuous roof | Roof meets gable infill, eave cornice and ridge vent with gap <= 0.020 m; no hole, no z-fight, no floating coping/seam | Visual E3 day + QA roof; gap <= 0.020; no coplanar flicker | must |
| SG-10 | Barrel silhouette at phone size | 1 | Hero and side show arched barrel as signature silhouette; note `arched barrel roof = signature silhouette` | At 390x844 day and night, roof reads as a curved barrel with raised ridge vent, not a flat or gabled roof; no chimney, flag, dish or roof text | E1/E2/E3/E4 day+night visual; no chimney/flag/dish; G10 | must |
| SG-11 | Ridge vent slat and end-cap detail | 1 | Roof top/side vent ends and slat banks; detail eave/ridge vent | Vent ends closed with ink edge; slat banks recessed/dark, clean 3 tones, no dirt, no hatch on flat art if flat; geometry or tile allowed for slats, vent body must be geometry | Count/size per SG-05; slat readable day/night; no floating vent | must |
| SG-12 | Seam fasteners and folded ridge caps | optional | Detail eave/ridge vent shows subtle fastener dots/ribs | Crisp 3-tone fastener marks or seam ribs on roof tile, no blobs; folded seam caps if tri budget allows inside paint 3,000-5,500 band | Optional polish only; no dirty helper; no must-fix | P3 |

### 4.2 Doors region (SG-13 to SG-27)

| ID | Feature | Count | Sheet value (panel, pixel read) | Model target | Tolerance / test | Must |
|---|---|---|---|---|---|---|
| SG-13 | Front double door leaves | 2 | Front leaves x 159-230 = 72 px = 2.19 m at 32.9 px/m; detail double doors shows 2 leaves, each 2 cols x 3 rows glass + 2 lower vertical panels | 2 leaves, each 1.10 w x 2.20 h x 0.16 d; x -1.10..0 and 0..+1.10, y 0.45..2.65, z -9.604..-9.444 (depth 0.16, proud 0.05, embedded 0.11); sage green frame + glass, 2x3 pane grid, 2 lower panels each | Count 2 exact; width 2.20 +-0.15; height 2.20 +-0.15 (person-scale >= 2.10); bottom y 0.45 +-0.15; 2x3 panes per leaf; sage green; blank | must |
| SG-14 | Front stone door surround + keystone | 1 | Front surround x 147-241 = 94 px = 2.86 m; lintel top y 744 to door top y 759 = 15 px = 0.46 m; detail shows raised keystone | Cream stone: jambs 0.34 w x 2.20 h at x +-1.10..+-1.44, y 0.45..2.65; lintel 2.88 w x 0.38 h at y 2.65..3.03; keystone 0.40 w x 0.55 h at x +-0.20, y 2.65..3.20, proud 0.08; flush to wall | Outer 2.88 w +-0.20; top 3.20 +-0.15; keystone present, proud; not paint-only | must |
| SG-15 | Front concrete steps | 2 | Front elevation shows 2 risers below the door; detail double doors shows 2 treads | Lower 3.45 w x 0.32 d x 0.15 h, y 0.15..0.30, z -10.194..-9.874; upper 3.05 w x 0.32 d x 0.15 h, y 0.30..0.45, z -9.874..-9.554; x 0, seated on slab | Count 2 (not 3); top y 0.45 +-0.05; widths +-0.20; gap to slab <= 0.020 | must |
| SG-16 | Front wall lanterns | 3 | Front: one above each front window, one low to viewer's right of door; components about 0.25-0.30 m shade | 3 gooseneck lanterns, shaded about 0.28 dia, dark bracket + warm lens flat art (no emission): F1 x -2.75 y 3.55; F2 x +2.75 y 3.55; F3 low x -1.75 y 2.55; z at front wall proud 0.18 | Count 3 front; x within 0.20, y within 0.25; shade 0.22-0.35; geometry, not paint-only on wall | must |
| SG-17 | Back door | 1 | Back panel door x 1150-1178 = 29 px = 0.90 m (glass/frame; outer leaf about 1.05 m), y 774-841; single plain sage leaf | 1 single plain sage green leaf 1.05 w x 2.20 h x 0.16 d at x +2.75, y 0.45..2.65, z 9.843..10.003 (depth 0.16, proud 0.05, embedded 0.11); brass pull; blank; flat cream stone lintel 1.35 w x 0.30 h at y 2.65..2.95, no keystone | Count 1; x +2.75 +-0.20; height 2.20 +-0.15; bottom y 0.45 +-0.10; plain leaf, no glazing; lintel present | must |
| SG-18 | Back concrete steps | 2 | Back elevation shows 2 low concrete steps under door, x 1137-1183 area | 2 concrete steps 1.40 w x 0.32 d x 0.15 h at x +2.75, y 0.15..0.30 and 0.30..0.45, z 9.953..10.273 and 10.273..10.593 | Count 2; top y 0.45 +-0.05; within slab z <= 10.60; gap <= 0.020 | must |
| SG-19 | Back lantern | 1 | Back elevation: 1 gooseneck lantern above the back door, at x 1158-1170, y 737-753 | 1 gooseneck lantern at x +2.75, y center 3.35, z back wall proud 0.18; shade about 0.26 dia; unlit warm lens art, dark bracket | Count 1; x within 0.20, y within 0.25; geometry, not paint-only | must |
| SG-20 | No projecting entry porch, pediment, transom or name tablet | 0 built | Front, side, back elevations show flush brick wall; hero porch/transom resolved away (C1); no tablet on sheet (C8) | No `Entry_Block`, `Entry_Pediment`, `Name_Tablet` geometry; old names exist as empties at old bbox centres; no transom; front face one plane except door surround | Zero of those volumes; names present as empties; no porch roof or tablet | must |
| SG-21 | Front door glazing and panel grid | 1 | Detail double doors: each leaf upper 2 cols x 3 rows glass (6 panes) over 2 vertical lower panels; door leaves x 159-230 front | Door leaf tile/frame bars: 2 cols x 3 rows glass panes at 1:1 aspect within upper leaf; 2 recessed lower vertical panels per leaf; sage green 3 tones, glass 3 tones, brass pulls 2 front | Pane grid readable at E1-close/E4; 6 panes per leaf; lower 2 panels per leaf; blank, no lettering | must |
| SG-22 | Door material / atlas | 1 | Swatch 04 doors/frames sage green; palette #7A8B6F SAGE, #4E5B52 PINE/INK | Door/frame tiles 3 flat value bands, clean ordered hatch on dark band only, zero blobs/wear/cracks/peel; sage green family; glass 3 tones flat art no hatch; frame bars pine #4E5B52 | G7 tiles; clean hatch; 3 tones; no dirty helper | must |
| SG-23 | Door hardware | 1 set | Detail double doors: vertical brass pulls near centre meeting stiles; back door handle/pull visible | 2 brass front pull bars near x +-0.12, y 1.15-1.75 (geometry detail or crisp flat 3-tone art on leaf; if geometry, hull min dim >= 0.064 or detail row <= 0.20 max dim); 1 back pull at x +2.40..+2.55, y 1.15-1.65 | Handles visible in E1-close/E4/back QA; brass colour; not missing | must |
| SG-24 | Door count check | 4 | Front double (2 leaves) + back single (1) + 4 lanterns (3 front, 1 back) | Front leaves 2, back leaf 1, no side doors; lanterns 4 total | Count exact: 3 door leaves, 4 lanterns | must |
| SG-25 | Door close-up phone read | 1 | E1-close 390 x 844 day/night; E4 3/4 day/night | E1-close at bar arm shows upper front leaves, glass grid, keystone, stone surround, hardware; E4 shows door pair and steps at eye level; both day/night readable, no black blob at base; log E1-close frame bounds | E1-close + E4 files exist, 390 x 844, correct presets; E6 logs frame limit (vertical bottom vs threshold) | must |
| SG-26 | Door steps in ink / no floating | 1 | Steps sit on apron/walk in front/back elevations | All step parts seated on slab top y 0.15 (gap <= 0.020), ink shell continuous, thresholds meet upper step top y 0.45, no floating door bottom | Gap <= 0.020; no part below y 0 | must |
| SG-27 | Kickplates / hinge marks on doors | optional | Detail double doors shows subtle lower leaf wear/edge | Painted 3-tone kickplate band at lower 0.20 m of each leaf or hinge dots, no dirt blobs | Optional P3 only | P3 |

### 4.3 Walls region (SG-28 to SG-42)

| ID | Feature | Count | Sheet value (panel, pixel read) | Model target | Tolerance / test | Must |
|---|---|---|---|---|---|---|
| SG-28 | Brick body shell | 1 | Front width x 53-334 = 281 px = 8.54 m; side x 428-860 = 432 px = 19.51 m; eave 22'-6" = 6.858 m | Brick box 8.534 w x 19.507 l; x +-4.267, z -9.554..+9.953, y 0.70..6.858 (plinth 0.15..0.70 below); brick field 3 tones, clean brick joints/courses, ordered hatch dark band only | W 8.277-8.790; L 18.922-20.092; eave 6.172-7.544; clean G7 tile | must |
| SG-29 | Stone plinth / foundation | 1 run | Front foundation/base band about 0.5-0.6 m high; side/front/back stone base under brick | 1 stone plinth 8.694 w x 0.55 h x 19.667 l, 0.08 proud of body all round; x +-4.347, z -9.634..+10.033, y 0.15..0.70; cream-grey stone 3 tones; breaks at front/back doors | Present all four sides; height 0.40-0.70; top 0.70 +-0.10; 0.08 proud +-0.04; seated on slab gap <= 0.020 | must |
| SG-30 | Front sash windows | 2 | Front: cream lintels x 87-115 and 266-301, sills y 813-816; glass/frames x about 85-123 and 265-311; centres x about 101 and 283.5 vs wall centre 193.5 = +-2.75 m | 2 rectangular sash windows, each 1.10 w x 1.70 h, 2 cols x 3 rows panes; centres x -2.75 and +2.75, sill 1.30, head 3.00, on front wall z -9.554 (proud 0.05); sage frame, dark glass; cream lintel 1.40 w x 0.18 h at y 3.00..3.18; cream sill 1.30 w x 0.12 h at y 1.18..1.30 | Count 2 exact; centres +-0.15; width 0.95-1.25; height 1.55-1.85; sill 1.15-1.45; 2x3 panes; lintel+sill geometry/paint trim present | must |
| SG-31 | Long-side arched windows | 10 (5 per side) | Side: 5 windows, glass about 44-50 px wide = 1.9-2.1 m at 22.15 px/m; centres x 482, 560, 638, 716, 794 in wall 428-860; glass top y about 724, sill y about 812, ground 849; 3 cols x 5 rows in detail tall window | 5 per side, each opening 1.85 w; sill 1.35, spring 5.35, semicircular arch rise 0.925 -> arch top 6.275; total 4.925 h; 3 cols x 5 rows panes; sage frame, dark glass; cream stone surround 0.15 wide around arch/sides, keystone 0.30 w x 0.40 h at crown, cream sill 2.15 w x 0.15 h at y 1.20..1.35; centres z -6.88, -3.34, +0.20, +3.74, +7.28 on +X and -X walls (spacing 3.54; 2.67 from wall ends); proud 0.05 | Count 10 exact (5+5); centres +-0.15; width 1.70-2.00; arch top 6.10-6.45; sill 1.20-1.50; 3x5 panes; arch form not rectangular; keystone + surround + sill present | must |
| SG-32 | Back window | 1 | Back: cream lintel x 976-1007, sill y 815-817; glass x 972-1009 = 37 px = 1.15 m; centre 990.5 vs wall centre 1075 = -2.63 m | 1 rectangular 2 cols x 2 rows window, 1.00 w x 1.20 h; centre x -2.70, sill 1.70, head 2.90 on back wall z +9.953 (proud 0.05); sage frame, dark glass; cream lintel 1.30 w x 0.18 h, sill 1.20 w x 0.12 h | Count 1; centre +-0.15; width 0.85-1.15; height 1.05-1.35; sill 1.55-1.85; 2x2 panes | must |
| SG-33 | Brick pilasters | 12 | Front/back corners and side wall between every window: brick strips about 0.40-0.45 m wide (18-20 px at 32.9, 9-10 px at 22.15) with cream capitals/belts | 12 pilasters: 4 corner blocks 0.45 x 0.45 footprint at the four body corners, from y 0.70 to 6.60, 0.10 proud on both faces; 8 intermediate long-side strips 0.40 w x 0.10 proud x height 0.70..6.60 at x +- (4.267+0.05), z -5.11, -1.57, +1.97, +5.51 (between windows); brick 3 tones | Count 12 (4+8); intermediate centres +-0.15; width 0.30-0.55; present all sides; no floating | must |
| SG-34 | Cream pilaster capitals and belt blocks | 24 (12 + 12) | Front/side/back cream blocks on every pilaster under eave and at belt/spring height | 12 capitals 0.58 w x 0.25 h x 0.14 proud at y 6.25..6.55; 12 belt blocks 0.58 w x 0.20 h x 0.14 proud at y 3.10..3.35; one of each per pilaster (4 corners + 8 intermediates); cream stone | Count 12 + 12; y within 0.15; width 0.45-0.70; cream colour; geometry, not paint-only | must |
| SG-35 | Window trim: lintels, sills, arch surrounds, keystones | 1 set | Front/back window cream lintels/sills; side arch ring, keystone, sill in detail tall window; front door keystone | Cream stone trim on every window: front 2 lintels + 2 sills; back 1 lintel + 1 sill; side 10 arch surrounds + 10 keystones + 10 sills; all 0.10-0.16 thick/proud, clean 3 tones | Every window trimmed; no missing keystone on side arches; not paint-only | must |
| SG-36 | Brick / wall tile craft | 1 | Swatch 01 brick weathered red; palette #8A4B36 DARK BRICK, #B65A3E RUST | Brick wall tile and brick pilaster tile: 3 flat value bands (light/mid/dark), clean horizontal brick courses and vertical joints, clean ordered hatch on dark band only, zero blobs/peel/cracks/streaks; body tile and pilaster tile each complete | G7 broad tiles 3 tones; zero dirty helpers; hatch ordered only; UV anisotropy median <= 1.2, max <= 2.0 logged | must |
| SG-37 | Four sides finished | 1 | Front, west long side, back, and hero rear/side show finished brick, plinth, trim, windows | All 4 sides finished: brick field, stone plinth, cream trim/cornice, windows, pilasters, ink; no bare, empty or placeholder face | E2 left/right/back day/night + QA; G13 | must |
| SG-38 | G10 lettering / blank walls | 1 | Sheet has no lettering, no sign, no numerals, no logo, no mascot; no tablet on elevations | Zero letters, digits, logos, signs, plaques or tablets anywhere on model atlas or geometry; doors blank; apron no text; panel titles/dimensions/notes never painted; no `Name_Tablet` geometry | G10 allow-list empty; any glyph = G10 fail | must |
| SG-39 | Wall phone read at 390 x 844 | 1 | Hero/side/front show brick box with cream bands, arched windows, pilasters, barrel roof | Day and night E1/E2/E4: brick + cream trim + arched windows + pilasters read; night keeps window arches, lanterns and cream trim separated from brick; no side reads flat/plain | E1/E2/E4 day+night 390 x 844 visual check; no black panel side | must |
| SG-40 | Wall joints and seams | 1 | Elevations show brick meeting stone plinth, cornice, window trim cleanly | Windows/trim proud 0.04-0.16 with wall overlap 0.02; pilasters/capitals sit on wall, gap <= 0.020; no z-fight/coplanar faces; ink growth <= 0.035 m; coverage <= 0.085 m; seams neutral | Gap <= 0.020; ink gate G3; visual E1/E2/E4 | must |
| SG-41 | Interior `28'-0" CLEAR SPAN` label | 0 built | Section guide `28'-0" CLEAR SPAN` is an interior span annotation, not exterior width or a window feature | No interior shell geometry required; interior not built; label never painted; exterior width from 28'-0" elevation label | No interior mesh needed; no lettering (G10) | not built |
| SG-42 | Stone colour and fade | 1 | Swatch 02 trim cream stone/paint; palette #F2EAD8 CREAM, #B65A3E RUST | Cream trim tiles: 3 flat value bands within cream family (light #F2EAD8, mid cream, darker cream; no brown/dirt blobs), clean ordered hatch on dark band only if tile is broad | 3 tones; clean; reads cream day/night; no dirty helper | must |

### 4.4 Ground region (SG-43 to SG-52)

| ID | Feature | Count | Sheet value (panel, pixel read) | Model target | Tolerance / test | Must |
|---|---|---|---|---|---|---|
| SG-43 | Ground slab / apron | 1 | Front ground datum y 843; side y 849; back y 842; detail court `(OUTSIDE)`; old slab 9.0 x 21.2 x 0.15 | 1 slab 9.000 w x 21.200 l x 0.15 h, x -4.5..+4.5, y 0..0.15, z -10.6..+10.6, top apron y 0.15; asphalt/court material 3 tones, ordered hatch on dark band only; faded court line flat art inside the slab only; clean, no cracks/weed blobs | Bounds exact within +-0.002; top 0.15 +-0.01; tile 3 tones + clean hatch; gap/other | must |
| SG-44 | No ground geometry outside the rect | 1 | Detail court labelled `(OUTSIDE)`; hero shows grass/apron/hoop outside | Zero terrain, road, sidewalk, apron, grass, curb, hoop, pole, goal or court geometry outside x +-4.5, z +-10.6; slab rect only; no baked pad | G12 paint bounds; any outside vertex/px = fail | must |
| SG-45 | Court marking art | 1 | Detail faded court markings: faded key/centre lines, label `(OUTSIDE)` | Faded cream court line segments painted inside the slab only (flat art, 3 tones, no hatch on flat art), low contrast, no text/numbers; no cracks, weeds or asphalt blobs; lines may be cropped by slab edge but never outside | Inside rect only; 3 tones; no glyphs; no dirty helper | must |
| SG-46 | Ground / base contact | 1 | All views ground at base; front/back steps sit on apron; plinth sits on ground | Slab top y 0.15; plinth bottom y 0.15; body bottom y 0.70 on plinth; step bottoms y 0.15; door bottoms on step top y 0.45; gap <= 0.020; no part below y 0; no floating | Gap <= 0.020; min y 0 +-0.002; no float | must |
| SG-47 | Base line at night | 1 | E1/E2 night 390 x 844; night preset no lift | Base line reads: slab edge, stone plinth and ink outline separate from ground; no ink blob or black band at the ground; HUD visible | E1/E2 night files; visual + pixel check | must |
| SG-48 | Footprint / origin / max height (G11) | 1 | Frozen placement [9, 21.2]; body 8.534 x 19.507; eave 6.858; ridge 8.534 | Paint bounds x -4.5..+4.5, z -10.6..+10.6, y min 0, y max 8.70 (ridge vent cap; window 7.68-9.39); bounds centre x/z +-0.002; origin ground centre; body/eave/ridge inside G11 windows | Gross W 8.1-9.9, D 19.08-23.32; body +-3 %; eave 6.17-7.54; ridge 7.68-9.39; origin | must |
| SG-49 | Apron / ground tile atlas | 1 | Swatch 05 asphalt/court faded | Ground tile, plinth tile, step tile: 3 flat value bands, clean ordered hatch on dark band only, zero cracks/weed blobs/streak blobs; PIL L contributes to global min >= 44 (0 px under) and mean 100.0-110.0 | G7/G8; ground tile clean 3 tones; no px < 44; global mean 100-110 | must |
| SG-50 | Optional weed tufts | 2 optional | Front base corners show weed clumps; note `quiet decay: weeds`; G7 bans weed paint blobs, G12 allows tufts only on building/inside rect | Optional clean low-poly tufts only at slab corners inside x +-4.5, z +-10.6: max 0.50 h x 0.50 w, 3-tone sage, ink edge; no paint blobs; default omit; if omitted `Gym_Weed_Front/Rear` stay empties | Optional P3 only; inside rect; clean 3 tones; no dirt | P3 |
| SG-51 | Foundation / plinth paint and contact | 1 | Front/side/back stone base band under brick | Stone plinth tile 3 tones with clean ordered hatch on dark band only; damp/dirt gradient not painted as blobs/streaks; plinth seated on slab all round | No dirty helper; gap <= 0.020; reads stone not asphalt | must |
| SG-52 | Steps / thresholds inside the footprint | 1 | Front steps project in front of wall; back steps behind wall; placement [9, 21.2] | Front lower step front plane z -10.194, back lower step rear plane z +10.593; both inside z +-10.6 and x +-4.5; thresholds at y 0.45; no ground pad outside | Inside rect; gap <= 0.020; threshold height 0.45 +-0.05 | must |

### 4.5 Counts to check at a glance

1 barrel roof - 30 standing seams - 1 ridge vent (16.5 x 1.5, top 8.70) - 2 brick gable infills - 2 raking cornices - 2 eave cornices - 2 gable louvers (1.20 x 1.00, front + back) - 2 front sash windows (1.10 x 1.70, 2x3) - 10 arched side windows (1.85 x 4.925, 3x5) - 1 back window (1.00 x 1.20, 2x2) - 1 front double door (2 leaves, 2.20 x 2.20, 2x3 glass + 2 lower panels per leaf) - 1 back single door (1.05 x 2.20) - 4 concrete steps (2 front, 2 back) - 4 gooseneck lanterns (3 front, 1 back) - 12 brick pilasters (4 corner + 8 long-side) - 12 cream capitals - 12 cream belt blocks - 1 stone plinth - 1 ground slab 9.0 x 21.2 x 0.15. No name tablet, no entry porch/pediment, no transom, no chimney, no flag, no exterior hoop, no lettering.

## 5. Old-only, dropped and not-built sheet elements

| Item | Where on sheet / old model | Treatment |
|---|---|---|
| Projecting entry block + pediment | Hero 3/4 only; old `Entry_Block`, `Entry_Pediment` | Dropped (C1, 3.3 R2). Keep both names as empties at old bbox centres. |
| Name tablet | Old model only (`Name_Tablet` 2.6 x 0.5) | Dropped (C8). Keep `Gym_Name_Tablet` as empty at old bbox centre. No lettering. |
| 3rd front step | Old model `Step_3`; sheet shows 2 risers | Dropped to 2 steps. Keep `Gym_Step_3` as empty at old bbox centre. |
| Old 2x2 glass/tile rows and rectangular side windows | Old model | Rebuilt to sheet: doors 2x3 glass + 2 lower panels; side windows arched 3x5. |
| Old gable vent 1.0 x 0.8 at y 5.90-6.70 | Old model `Gable_Vent` | Rebuilt as front louver 1.20 x 1.00 y 6.95-7.95; name mapped to front louver; new back louver `Gym_Gable_Vent_B`. |
| Old 2 lanterns at x +-2.0 | Old model `Door_Lantern_L/R` | Replaced by 4 lanterns; old names mapped to front high lanterns F1/F2; add `Gym_Lantern_F3` (low, x -1.75) and `Gym_Lantern_B` (back). |
| Old 2 weeds and dirty apron paint | Old model `Weed_Front/Rear`, baked cracks/weeds | Geometry omitted by default (optional P3 tufts per SG-50); paint blobs removed; old names kept as empties if omitted. |
| Hoop, pole, grass, terrain, road, sidewalk, exterior court | Hero/side/details, detail `(OUTSIDE)` | Not built (3.3 R6, G12). Only slab inside rect; court lines inside slab only. |
| Interior (`28'-0" CLEAR SPAN`), banners, bleachers, people, scale figure | Section guide, hero, notes | Not built; annotation only, never lettering. |
| Sheet titles, dimensions, notes, `SCALE: 1 UNIT = 1 FT` bar, `LOD0-LOD2 FRIENDLY`, `ORIGINAL DESIGN — NO LOGOS / NO MASCOTS` | All panels | Annotation; never painted on the model (G10). |
| Peeling paint, rust streaks, cracks, weed blobs | Note `quiet decay`, hero/details | No dirty helpers (G7); aged fade carried by 3-value palette only. |

## 6. Old node names to keep and new names

Old GLB at base `a0d37780` has 32 nodes: root `school-gym-the-gym`; mesh nodes `Gym_Paint`, `Gym_ink`; 29 preserved empties `Gym_<Part>`: `Gym_Ground_Slab`, `Gym_Foundation`, `Gym_Body`, `Gym_Roof`, `Gym_Entry_Block`, `Gym_Entry_Pediment`, `Gym_Door_Leaf_L`, `Gym_Door_Leaf_R`, `Gym_Step_1`, `Gym_Step_2`, `Gym_Step_3`, `Gym_Door_Lantern_L`, `Gym_Door_Lantern_R`, `Gym_Name_Tablet`, `Gym_Win_PosX_1`..`Gym_Win_PosX_5`, `Gym_Win_NegX_1`..`Gym_Win_NegX_5`, `Gym_Back_Door`, `Gym_Back_Window`, `Gym_Gable_Vent`, `Gym_Weed_Front`, `Gym_Weed_Rear`.

G14: all 29 old names stay as empties at bbox centres or as a documented mapping to the rebuilt part:

| Old name | Treatment |
|---|---|
| `Gym_Ground_Slab`, `Gym_Foundation`, `Gym_Body`, `Gym_Roof` | Mapped to rebuilt slab, plinth, body, barrel roof. |
| `Gym_Entry_Block`, `Gym_Entry_Pediment`, `Gym_Name_Tablet`, `Gym_Step_3` | Dropped; keep as empties at old bbox centres: (0, 3.05, -9.30), (0, 5.70, -9.30), (0, 3.75, -9.65), (0, 0.65, -9.75). |
| `Gym_Door_Leaf_L`, `Gym_Door_Leaf_R` | Mapped to new front leaves at x -0.55 / +0.55, y 0.45..2.65. |
| `Gym_Step_1`, `Gym_Step_2` | Mapped to lower / upper front steps. |
| `Gym_Door_Lantern_L`, `Gym_Door_Lantern_R` | Mapped to front high lanterns F1 (x -2.75, y 3.55) and F2 (x +2.75, y 3.55). |
| `Gym_Win_PosX_1..5`, `Gym_Win_NegX_1..5` | Mapped to new arched windows on +X / -X at z -6.88, -3.34, +0.20, +3.74, +7.28. |
| `Gym_Back_Door`, `Gym_Back_Window` | Mapped to new back door (+2.75) and back window (-2.70). |
| `Gym_Gable_Vent` | Mapped to new front gable louver at x 0, y 6.95..7.95. |
| `Gym_Weed_Front`, `Gym_Weed_Rear` | Empty at old centres (-3.8, 0.4, -9.68) / (3.8, 0.4, 10.08) if optional tufts are omitted; keep if built. |

New names allowed (documented): `Gym_Gable_F/B`, `Gym_Raking_Cornice_F/B`, `Gym_Eave_Cornice_L/R`, `Gym_Ridge_Vent`, `Gym_Gable_Vent_B`, `Gym_Win_Front_L/R`, `Gym_Door_Surround_F`, `Gym_Keystone_F`, `Gym_Lantern_F3`, `Gym_Lantern_B`, `Gym_Back_Step_1/2`, `Gym_Back_Lintel`, `Gym_Pilaster_Corner_FL/FR/BL/BR`, `Gym_Pilaster_SideL_1..4`, `Gym_Pilaster_SideR_1..4`, `Gym_Capital_*`, `Gym_Belt_*`, `Gym_Arch_*`. Root `school-gym-the-gym`, meshes `Gym_Paint`, `Gym_ink`, materials `mat_school-gym-the-gym`, `ink` keep their names.

## 7. Region scoring sheet (worker and audit order)

Each region has 5 checks. Each check scores 0, 1 or 2. Region score = sum of the 5 checks out of 10. A region fails if any check is 0. **The region must score 8+/10 with no zero before the next region starts.** Order: roof -> doors -> walls -> ground. After a fix, re-run only the fixed region and the shots that show it (bar 6.5). Final bar PASS = 9-10/10 on the 5 parts and zero must-fix (P1/P2).

### 7.1 Roof (first)

| Check | Must meet 2 | Fails at 0 | SG rows | Score |
|---|---|---|---|---|
| R1 Roof form | Barrel roof 8.974 x 20.207, eave 6.858, crown 8.534, 30 seams, ridge vent 16.5 x 1.5 top 8.70, no gable/flat/chimney | Missing barrel, ridge vent or wrong roof form | SG-01, SG-05, SG-11 | audit |
| R2 Gables and trim | 2 brick arched gable infills, 2 raking cornices, 2 eave cornices, 2 gable louvers 1.20 x 1.00 at y 6.95-7.95 | Missing gable infill/cornice/louver or wrong count | SG-02, SG-03, SG-04, SG-06 | audit |
| R3 Roof finish | Roof tile 3 bands, ordered hatch dark only, 0 dirty helpers, PIL L min >= 60 mean >= 95 | Dirty helper, no hatch, tile under G9 | SG-07, SG-12 | audit |
| R4 Roof night read | E3 day/night rear-right + mirror, no hole/z-fight; night roof plane median >= 22 and >= 55 % > 18 with logged mask | Missing E3, night roof under G9 | SG-08, SG-09 | audit |
| R5 Roof silhouette | 390 x 844 day/night barrel + ridge vent + louver read; no roof lettering, chimney, flag or dish | Unreadable or lettering or extra roof object | SG-10, SG-38 (G10) | audit |

### 7.2 Doors (second, after roof >= 8/10)

| Check | Must meet 2 | Fails at 0 | SG rows | Score |
|---|---|---|---|---|
| D1 Front double door | 2 leaves 2.20 w x 2.20 h, y 0.45-2.65, sage, each 2x3 glass + 2 lower panels, flush wall, no porch/pediment/transom/tablet | Wrong count/shape, porch/pediment/tablet or transom present | SG-13, SG-20, SG-21 | audit |
| D2 Front surround, steps, hardware | Stone jambs/lintel 2.88 w, keystone 0.40 x 0.55, 2 steps top 0.45, brass pulls, blank | Missing surround/keystone, 3 steps or floating door | SG-14, SG-15, SG-23, SG-26 | audit |
| D3 Front lanterns | 3 gooseneck geometry: x -2.75/+2.75 y 3.55, low x -1.75 y 2.55; no emission | Wrong count/missing/only paint on wall | SG-16 | audit |
| D4 Back door assembly | Single leaf 1.05 x 2.20 at x +2.75 on 2 steps top 0.45, flat lintel, 1 lantern at y 3.35 | Missing door/steps/lantern or wrong side/height | SG-17, SG-18, SG-19, SG-24 | audit |
| D5 Door finish and read | Clean sage/glass/brass 3-tone tiles with ordered hatch, crisp 2x3 grid, E1-close/E4 day+night read; 3 leaves + 4 lanterns | Dirty tile, unreadable detail, wrong counts | SG-22, SG-25 | audit |

### 7.3 Walls (third, after doors >= 8/10)

| Check | Must meet 2 | Fails at 0 | SG rows | Score |
|---|---|---|---|---|
| W1 Brick body and tile | Body 8.534 x 19.507, eave 6.858; brick tile 3 bands, ordered hatch, 0 dirty helpers; UV anisotropy median <= 1.2 max <= 2.0 | Wrong body size, dirty brick, no hatch, anisotropy > 3.0 | SG-28, SG-36 | audit |
| W2 Plinth and pilasters | Plinth 0.55 h / 0.08 proud all sides; 12 pilasters + 12 capitals + 12 belt blocks | Missing plinth or pilaster members or wrong count | SG-29, SG-33, SG-34, SG-51 | audit |
| W3 Windows and trim | 2 front sash 1.10 x 1.70 2x3; 10 arched side 1.85 x 4.925 3x5 at 5 centers; 1 back 1.00 x 1.20 2x2; all stone trim + keystones + sills | Wrong window shape/count, missing side arches, missing trim | SG-30, SG-31, SG-32, SG-35 | audit |
| W4 Finish and blank rule | 4 sides finished; zero letters/digits/logos/tablet; joints gap <= 0.020; ink growth <= 0.035 | Bare side, any lettering/tablet, ink over cap | SG-37, SG-38, SG-40, SG-42 | audit |
| W5 Wall phone read | E1/E2/E4 day+night: brick, cream trim, arches, pilasters, lanterns read; night not flat/black | Side unfinished/plain, night unreadable | SG-39 | audit |

### 7.4 Ground (last, after walls >= 8/10)

| Check | Must meet 2 | Fails at 0 | SG rows | Score |
|---|---|---|---|---|
| G1 Slab and court art | Slab 9.0 x 21.2 x 0.15 top 0.15, clean 3-tone tile + ordered hatch, court lines inside only, no cracks/weed blobs | Slab wrong size, dirty ground tile, ball outside rect | SG-43, SG-45, SG-49 | audit |
| G2 No baked ground pad | Zero terrain/apron/road/sidewalk/grass/hoop outside x +-4.5, z +-10.6 | Any outside ground geometry | SG-44 | audit |
| G3 Contact and thresholds | Plinth/body/steps/door seated; gap <= 0.020; thresholds y 0.45; no part below y 0 | Floating part, gap > 0.020, part below 0 | SG-46, SG-52 | audit |
| G4 Footprint and origin | Bounds 9.000 x 21.200, x +-4.5, z +-10.6, y 0..8.70, centre x/z +-0.002; G11 windows | Outside G11/origin, max Y outside ridge window | SG-48 | audit |
| G5 Night base and optional weeds | E1/E2 night base line reads, no ink blob/black band; optional tufts clean inside rect only | Black band/blob at base, dirty tufts | SG-47, SG-50 | audit |

Region gate line to copy into the audit after each region: `ROOF __/10 (no zero: Y/N) -> DOORS __/10 -> WALLS __/10 -> GROUND __/10 -> FINAL __/10, must-fix P1 __, P2 __, P3 __, verdict PASS/FAIL`.

## 8. Must-fix list (short; P1 then P2) and optional polish (P3)

These are the current model's sheet failures at base `a0d37780`. The rebuild must clear every P1/P2 item; PASS at audit requires zero P1/P2. Each line follows bar 7.1 voice: `[region] [feature] [what is wrong] - sheet ref - measured vs required`.

### 8.1 Must-fix P1

1. `[roof] barrel roof/gables: plain prism with metal end caps; no ridge vent, no brick arched gable infill, no cream cornice - SG-01..SG-06, C14/C15 - ridge vent 0 vs 1 (16.5 x 1.5, top 8.70), gable infills 0 vs 2, raking/eave cornices 0 vs 2+2. Build the brick arched gables, cream raking and eave cornices, ridge vent and 2 gable louvers 1.20 x 1.00 at y 6.95-7.95 first.`
2. `[doors] front entry: projecting Entry_Block 4.6 x 4.8 x 0.6, Entry_Pediment 5.2 x 0.5 x 1.0, Name_Tablet 2.6 x 0.5 and 3 steps are not on the elevations - SG-13..SG-15, SG-20, C1/C8/C9 - entrance must be flush wall, 2.20 x 2.20 m double door (2 leaves) on 2 steps (top 0.45); remove those volumes, keep old names as empties, delete Step_3 geometry.`
3. `[walls] body and foundation: body 8.10 x 18.40 vs 8.534 x 19.507 (-0.434 m W, -1.107 m L); plinth 8.30 x 18.80 x 0.50 vs 8.694 x 19.667 x 0.55 (top 0.70) - SG-28, SG-29, C18 - rebuild on the same 9.0 x 21.2 slab, eave 6.858.`
4. `[walls] windows: front windows 0 vs 2 (1.10 x 1.70, 2x3, x +-2.75, sill 1.30); side windows 10 rectangular 1.10 x 2.60 y 2.1-4.7 z -6/-3/0/3/6 vs 10 arched 1.85 x 4.925 (sill 1.35, arch top 6.275, 3x5) at z -6.88/-3.34/+0.20/+3.74/+7.28; back window 1.20 x 1.60 x -2.2 vs 1.00 x 1.20 2x2 x -2.70 - SG-30..SG-32, C17/C21 - rebuild all windows to sheet shape/size/count.`
5. `[doors] back and lanterns: back door x +2.2 y 0.15-2.90 (2.75 h) with 0 steps and 0 lantern vs x +2.75 single 1.05 x 2.20 on 2 steps (top 0.45) with flat lintel and 1 lantern at y 3.35; front lanterns 2 at x +-2.0 vs 3 at (-2.75, 3.55), (+2.75, 3.55), (-1.75, 2.55) - SG-16..SG-19, C11/C12 - rebuild back assembly and 4 lanterns total.`
6. `[walls] pilasters and trim: 0 pilasters, 0 capitals, 0 belt blocks, 0 window arch surrounds/keystones/lintels/sills vs 12 pilasters + 12 capitals + 12 belt blocks + trim on every window - SG-33..SG-35, C16 - add all 36 pilaster members and stone trim.`
7. `[walls/paint] atlas fails G7/G8: PIL L min 39, mean 89.97, 46,051 px < 44; door leaf min 39, side window min 40; cracks/weed tile present; no ordered hatch on any tile - SG-07, SG-22, SG-36, SG-42, SG-43, SG-49, G7/G8 - repaint all tiles with 3 clean bands + ordered hatch on dark band only, 0 px under 44, mean 100.0-110.0, roof tile min >= 60 mean >= 95.`
8. `[ground/wiring] placement row missing at base: no school-gym-the-gym row in data/game/building_overrides.json; buildingOverrides.report()/E6 cannot resolve C, yaw, f, l - Section 3.1, C19, G14/E6 - code lane adds row footprint [9, 21.2], clear [0, 0], pad 0, old null, collide true; worker does not edit placement or the high-school row.`

### 8.2 Must-fix P2

- `[doors] front door height 2.60 vs 2.20 (y 0.75-3.35 vs 0.45-2.65); step widths 3.6/3.4/3.2 x depth 0.8/0.6/0.5 vs 2 steps 3.45/3.05 w x 0.32 d x 0.15 h - SG-13, SG-15.`
- `[roof] gable vent 1.0 x 0.8 at y 5.90-6.70 vs 2 louvers 1.20 x 1.00 at y 6.95-7.95 (one front, one back) - SG-06.`
- `[ground] ground tile contains crack/weed paint helpers; clear to clean 3-tone apron + court lines inside slab - SG-43, SG-45, SG-49.`

### 8.3 Optional polish P3 (not must-fix; never a PASS blocker)

- Weed tufts at slab corners only, clean low-poly 3-tone, no dirt blobs; default omit (SG-50).
- Roof seam fasteners / folded ridge caps, crisp 3-tone marks only (SG-12).
- Door kickplates and hinge marks as flat 3-tone art (SG-27).
- Extra subtle brick tone variation within the 3 value bands (no blobs/grain/streaks).
- Extra QA close-ups of ridge vent, louver, side keystone and door hardware.

## 9. Hard gate sheet (G1-G15) for `school-gym-the-gym`

Values are `docs/building-audit-bar.md` Section 4, unchanged. 2-band = new bar; 1-band = contract edge where the bar names one; 0 = fail. Any 0 makes gates part 0 and verdict FAIL. Old model baseline in the last two columns.

| # | Gate | 2-band (new bar) | 1-band / contract edge | 0 = fail | Current model at base | Rebuild target |
|---|---|---|---|---|---|---|
| G1 | Materials | exactly 2: `mat_school-gym-the-gym` (paint) + `ink` | - | 3+ without written waiver | 2 (`ink`, `mat_school-gym-the-gym`) pass | 2 |
| G2 | Draws | 2: `Gym_Paint` + `Gym_ink` | 3 with written waiver | 4+, or 3 without waiver | 2 pass | 2 |
| G3 | Ink | colour `#2A1C14` (42,28,20); Solidify 0.030 m inward; growth <= 0.035 m; 0 hull violations; coverage <= 0.085 m; backface culling on; no `COLOR_0` on ink; roughness 1.0; metallic 0; specular 0 | growth 0.036-0.045 m | growth > 0.045 m, wrong colour, culling off, `COLOR_0` on ink, hull fail | `#2A1C14`; bounds growth 0.0301 m; no `COLOR_0` on ink; culling on; hull count 29 (0 violations not re-run here) | growth <= 0.035; 0 violations |
| G4 | Paint tris | 3,000-5,500 (floor 2,500, cap 6,000) | below 3,000 / above 5,500 inside cap | < 2,500 or > 6,000 | 4,654 pass | 3,000-5,500, cap 6,000 |
| G5 | Total tris | <= 16,000 (cap 20,000; `audit_model.py` old 15,000 cap note applies) | 16,001-20,000 = over band | > 20,000 | 9,308 pass | <= 16,000, cap 20,000 |
| G6 | GLB size | < 1.2 MB (1,228,800 B), plain GLB | 1.2-1.5 MB | >= 1.5 MB (1,572,864 B) or Draco/meshopt | 756,568 B pass | < 1,228,800 B plain |
| G7 | Atlas | one 1024 x 1024 sRGB PNG identical to embedded; 3 flat value bands on every material tile; clean ordered ink hatch on dark band only; flat-art tiles 3 tones no hatch; zero dirty helpers (no blobs, wear, ellipses, grain, cracks, streaks, wavy hatch) | 1-2 tiles below 3 tones = P3; 3+ tiles = P2 | not one 1024 atlas; dirty helper on a main tile; broad tile < 3 tones | 1024 identical; fails: cracks/weed tile; no ordered hatch on any tile | clean 3-band tiles + ordered hatch dark only; 0 dirty helpers |
| G8 | Atlas PIL L | min >= 44 (0 px under 44) **and** mean 100.0-110.0 | mean 95.0-99.9 or 110.1-115.0 | min < 44 (any px) or mean outside 95.0-115.0 | min 39, mean 89.97, 46,051 px < 44 = fail | 0 px < 44; mean 100.0-110.0 |
| G9 | Near-black roof | roof tile PIL L min >= 60, mean >= 95; Night E3 no-lift roof-plane median >= 22 with >= 55 % pixels > 18 | roof rule at 1-band (bar) | roof tile min < 50 or mean < 85; night median < 20 or < 50 % > 18 | atlas roof tile min 61 / mean 139.8 pass; night not measured | atlas min >= 60 mean >= 95; night median >= 22, >= 55 % > 18 |
| G10 | Lettering | **allow-list empty for school-gym (sheet has no art):** zero letters, digits, logos, signs, plaques or tablets anywhere on any side or roof | - | any letter/digit/logo on any side or roof, any tablet/sign, panel titles/dimensions/notes | blank atlas passes; old Name_Tablet geometry still present (fails SG-20/G15) | 0 glyphs, no tablet |
| G11 | Footprint and bounds | W 8.1-9.9 m, D 19.08-23.32 m (old 9.0 x 21.2 +-10 %); body 8.534 x 19.507 (+-3 %); eave 6.172-7.544 (sheet 6.858); ridge 7.681-9.387 (sheet 8.534); overall max Y 8.70 (ridge vent cap) inside ridge window; origin centre x/z +-0.002, min y 0 +-0.002 | - | outside any window or off origin | 9.0 x 21.2 x 8.55 gross pass; body 8.1 x 18.4 outside body window | 9.000 x 21.200; body 8.534 x 19.507; y 0..8.70; origin centred |
| G12 | No baked ground pads | no terrain, road, sidewalk, apron, grass or court geometry outside the 9.0 x 21.2 footprint rect; slab inside rect only; weeds/tufts optional inside rect only (SG-50); skips <= 0.20 m; hull part min dim >= 0.064 m; gap <= 0.020 m | - | any ground geometry outside the rect (paint bounds) | slab 9 x 21.2 inside rect; weeds inside | slab inside rect only; no outside ground |
| G13 | Four sides finished | every side has brick, stone plinth, cream cornice/trim, windows, ink; no bare, empty or placeholder face | - | any side bare or unfinished | fails at base: gable ends are roof caps, no cornice/pilasters/back louver | 4 sides finished to sheet |
| G14 | Node names and manifest | all 29 old names kept as empties at bbox centres (or documented mapping, Section 6); `models/manifest.json` bytes = new GLB bytes; `buildingOverrides.report()` lists the row with no warning; README height/paint rows updated to sheet/measured | - | a name missing, manifest stale, warning for id | 29 names present; manifest 756,568 = GLB; no row for school-gym-the-gym; README paint 75,726 B stale | 29 names mapped/empty; manifest + README updated; row present no warning |
| G15 | Sheet ledger | every must-have SG-01..SG-52 row at count/size/place; every conflict resolved by Section 1 and logged | - | any must-have row missing, wrong count, or off by > 2x tolerance | fails many rows (Section 2 table) | every must row met |

## 10. Evidence: what the worker must bring (E1-E6, 390 x 844)

All renders are 390 x 844 portrait PNG in `renders/school-gym-the-gym/` with the names below. Day = Noon preset (exposure 0.94). Night = Night preset, no lift (`web/visual_grade.js`; exposure 0.97 on base 2be9b1f, 0.86 on older bases). Use the real `/index.html` for probe shots; standalone QA uses the same lights and presets as the game. **No probe shot may hide, cull or exclude world-dressing props** (owner ruling 20 Dec 2026, bar 5.1 option 2); frozen obstruction stays in frame and is named in the log. HUD visible. No old model meshes; old names only as empties.

### 10.1 Expected resolved camera arms (E6 re-resolves from active placement row + as-built GLB and logs every value)

Resolved terms from Section 3.2 (expected build): `W = 9.00`, `D = 21.20`, `Ww = 8.534`, `Dw = 19.507`, `he = 6.858`, `H = 8.70`, `Lf = 9.904`, `Lp = 10.194`, `Lw = 9.554`, `Lb = 9.954`, `c_w = -0.200`, `Wc = C + f*(-0.200)`, `R3 = 17.100`, `R3/1.414 = 12.091`, `R4 = 29.430`, `K = 1.60`, `e = 1.60`. `C = placement anchor on the ground`; `f`, `l`, `r` from active row yaw and probe `frontThree`; all Y columns are `g + offset` (`g` = anchor ground Y, logged by E6; not assumed here).

| Shot / files | Position (probe world) | Look | Eye / camera height | Horizontal distance | Angle down (negative = up) | Must show / cannot prove | Gate |
|---|---|---|---|---|---|---|---|
| **E1 street** `school-gym-the-gym_{day,night}_street_390x844.png` | `C + f*(24.304)` | `C` at `g + 4.35` | eye `g + 1.60` | 24.304 m from anchor (`Lf + K*W = 9.904 + 14.40`); 14.40 m off front roof eave; frame 15.19 m wide x 32.9 m tall at C | `-6.46 deg` (up 6.46) | full front width edge-to-edge, double door, 2 sash windows, 3 lanterns, keystone, steps, barrel roof + louver + ridge vent, HUD, night base line; cannot prove backs/side roof planes | E1; G10 front; ground check 5 |
| **E1-close** `school-gym-the-gym_{day,night}_front_close_390x844.png` | `C + f*(12.694)` | `C + f*9.554` at `g + 3.429` | eye `g + 1.60` | 12.694 m from anchor (`Lp + 2.50`); 2.50 m off frontmost step; 3.14 m to wall; frame 1.96 m wide x 4.25 m tall at wall | `-30.2 deg` (up 30.2) | upper front leaves, glass grid, keystone, stone surround, hardware, wall detail. Frame bottom at wall is about 1.30 m above ground, so threshold (y 0.45) and full 2.88 m surround width exceed this frame; log frame rect and cover threshold/steps in E1/E4/QA. No transom exists (C1). | E1 extra; door detail |
| **E2 left** `school-gym-the-gym_{day,night}_left_390x844.png` | `Wc + l*(4.267 + 31.211) = Wc + l*35.478` | `Wc + l*4.267` at `g + 3.429` | eye `g + 1.60` | 31.211 m off left side wall (`K*Dw`); 35.48 m from anchor; frame 19.51 m wide at wall | `-3.35 deg` (up 3.35) | full 19.507 m side wall from reachable lot point, or frozen obstruction named in log: 5 arched windows, 4 intermediate + 2 corner pilasters, capitals/belts, plinth, eave cornice, barrel roof profile, ridge vent | E2; G13 |
| **E2 right** `school-gym-the-gym_{day,night}_right_390x844.png` | `Wc + r*(4.267 + 31.211)` | `Wc + r*4.267` at `g + 3.429` | eye `g + 1.60` | same as left, right wall | same as left | same as left on right wall; other long side | E2; G13 |
| **E2 back** `school-gym-the-gym_{day,night}_back_390x844.png` | `C - f*(9.954 + 14.40) = C - f*24.354` | `C - f*9.954` at `g + 3.429` | eye `g + 1.60` | 14.40 m off back wall (`K*W`); 24.354 m from anchor; frame 9.00 m wide at wall | `-7.24 deg` (up 7.24) | full back wall and roof width from reachable yard point, or frozen obstruction named in log: back louver, 2x2 window, single door + 2 steps + lantern, pilasters, plinth, gable arch | E2; G13 |
| **E3 roof (rear-right)** `school-gym-the-gym_{day,night}_roof_390x844.png` | `C - f*12.091 + r*12.091`, y `g + 11.30` | `C` at `g + 6.525` | camera `H + 2.60 = 11.30 m` above ground | `R3 = 17.10 m` from anchor on 45 deg rear-right corner diagonal; frame 10.69 m wide | `+15.60 deg` (down) | full barrel roof span, standing seams, ridge vent, rear gable arch + louver + raking cornice, eave joint; enough visible roof for G9 night mask. Cannot prove front/far slope | E3; G9 night plane |
| **E3 roof (rear-left mirror)** `school-gym-the-gym_{day,night}_roof_left_390x844.png` | `C - f*12.091 + l*12.091`, y `g + 11.30` | `C` at `g + 6.525` | camera `g + 11.30` | `R3 = 17.10 m`; frame 10.69 m wide | `+15.60 deg` (down) | mirror rear-left roof planes | E3; G9 |
| **E4 3/4** `school-gym-the-gym_{day,night}_34_390x844.png` | `C + f*25.487 + l*14.715`, y `g + 1.60` | `C` at `g + 4.35` | eye `g + 1.60` | `R4 = 29.430 m`; front-left (SW) 30 deg off front axis; frame 18.39 m wide | `-5.34 deg` (up 5.34) | SW corner eye-level approach: front + left side, barrel roof + gable + louver + ridge vent, 5 side arches, pilasters, door pair + steps, lanterns; if frozen tree/prop blocks, keep in frame and log name/axis/distance | E4; form 3/4 |
| **E5 line-up** `school-gym-the-gym_{day,night}_lineup_390x844.png` | line-up scene camera (Section 10.2) | line-up scene look | as logged | one camera + one distance for every named building | as logged | gym >= 120 px wide; all named buildings fully in frame, unobstructed, zero box overlap; boxes + camera + presets + weather logged day/night | E5; scale/tone |
| **E6 probe** `renders/school-gym-the-gym/probe_school-gym-the-gym.py` and `.log` | not a shot | - | - | - | - | log `C, g, f, l, r, W, D, Ww, Dw, he, H, Lf, Lp, Lw, Lb, c_w, Wc, R3, R4`; every shot pos/look/eye/height/distance/angle/preset; obstruction log; real `/index.html`; no prop hiding; G9 night roof mask rect + median + share > 18 | E6 |

Note on E1-close: bar 5.1 uses `Lp + 2.50` and look at wall mid-eave (`g + he/2`). With this shallow 0.64 m step projection and 6.858 m eave, the wall distance is 3.14 m and the vertical frame bottom is 1.30 m above ground, so the threshold and full surround width fall outside the frame. The arm formula is used **exactly as written**; E6 logs the frame rect and the limit, and E1 street / E4 3/4 / back QA show the full steps and door. This is a geometry note, not a waiver.

### 10.2 E5 line-up

- Companions (bar 5.3 default pair): `storage-units-the-lockers` (atlas 101.55) and `library-the-archive` (atlas 105.55). One frame, one camera, one distance, three buildings. Gym target itself **>= 120 px wide**; companions need only be fully in frame, unobstructed and non-overlapping; no building box may overlap another.
- Files: `renders/school-gym-the-gym/lineup.html`, `shoot_lineup.py`, `shoot_lineup.log`, `school-gym-the-gym_lineup_day_390x844.png`, `school-gym-the-gym_lineup_night_390x844.png`.
- Lights match the game sky: day about `[-40, 78, -85]`; night about `[42, 60, 78]` with sky `0x0c1826`; weather clear, same as probe.
- Log: camera pos/look/height/distance/angle/fov; presets day/night; weather; layout (x, z) for each building; per-building day and night pixel boxes `[x0,y0,x1,y1] w x h`; every pair overlap in px^2 (must be 0.0); `school-gym-the-gym gate >= 120 px wide` PASS/FAIL; `errors: 0`. Suggested starting slots (world x, y 0, z; gym at origin facing -Z): gym `(0, 0, 0)`, storage `(-14, 0, 22)`, library `(-22, 0, 44)`; tune in the line-up scene only until every box fits with 0 px^2 overlap, then log.

### 10.3 E6 probe log fields

Must record: `buildingOverrides.report()` active entry for `school-gym-the-gym` (name, anchor, yaw, footprint, clear, pad, old, collide, modelSize), inactive list, warnings (must show **none** for the id), removedBy, colliders, modelsInScene; `window.__rsw.modelSources['building.school-gym-the-gym'] === 'new:school-gym-the-gym'`; fetched GLB URL, byte count and SHA-256 equal local GLB and manifest bytes; `errors: []`; HUD visible; resolved parameters `C, g, f, l, r, W, D, Ww, Dw, he, H, Lf, Lp, Lw, Lb, c_w, Wc, R3, R4`; every shot's pos, look, eye/camera height, horizontal distance, angle down, preset; per-shot obstruction log (frozen prop name/axis/distance, which target is blocked, which proof moves to QA day renders/atlas); old model gone from every shot (old names only as empties); E1-close frame bounds and note (10.1); G9 night roof mask rect, median and share > 18.

Shot list (all 390 x 844 PNG, 18 files + E6 log; E5 saved from the line-up scene):

1. `school-gym-the-gym_day_street_390x844.png`
2. `school-gym-the-gym_night_street_390x844.png`
3. `school-gym-the-gym_day_front_close_390x844.png`
4. `school-gym-the-gym_night_front_close_390x844.png`
5. `school-gym-the-gym_day_left_390x844.png`
6. `school-gym-the-gym_night_left_390x844.png`
7. `school-gym-the-gym_day_right_390x844.png`
8. `school-gym-the-gym_night_right_390x844.png`
9. `school-gym-the-gym_day_back_390x844.png`
10. `school-gym-the-gym_night_back_390x844.png`
11. `school-gym-the-gym_day_roof_390x844.png`
12. `school-gym-the-gym_night_roof_390x844.png`
13. `school-gym-the-gym_day_roof_left_390x844.png`
14. `school-gym-the-gym_night_roof_left_390x844.png`
15. `school-gym-the-gym_day_34_390x844.png`
16. `school-gym-the-gym_night_34_390x844.png`
17. `school-gym-the-gym_day_lineup_390x844.png`
18. `school-gym-the-gym_night_lineup_390x844.png`
Plus `renders/school-gym-the-gym/probe_school-gym-the-gym.py` and `probe_school-gym-the-gym.log`.

**Phone view requirement:** every shot is the 390 x 844 portrait phone view, day (Noon, exposure 0.94) and night (Night, no lift). At phone size the building must read as a brick gymnasium with a curved barrel roof, raised ridge vent, cream trim, arched windows, double door and lanterns by day, and keep the roof silhouette, trim, arches and lantern points separated at night. A shot that is missing, wrong size, wrong preset, has a hidden prop, or lacks a required target/named obstruction makes gates part 0 (bar 5.4).

## 11. Skills and sources

Skills used for this ledger and what each changed:

- `create-game-assets`: changed the sheet read and provenance (Drive id, bytes, MD5/SHA-256, 1792 x 1344, panel-by-panel pixel boxes, per-panel px/m), the palette/material family calls, the atlas contract (one 1024 sRGB PNG identical to embedded; 3 flat value bands on every material tile; clean ordered ink hatch on dark band only; flat glass/court art 3 tones and no hatch; zero dirty helpers; PIL L min/mean and roof-tile min/mean), and the node/material naming and old-name preservation record.
- `gamedev-craft-audit`: changed the numbered SG row structure (ID, count, sheet value with pixel read, model target, tolerance/test, must/optional), the four-region order with 5 checks x 2 pts and the 8+/10 region gate, the short must-fix P1/P2 list split from P3 polish, the G1-G15/E1-E6 tables, and the PASS rule (9-10 with zero must-fix; old 8 = new 5).
- `gamedev-craft-visual-readability`: changed the phone-read gates at 390 x 844 day and night: barrel-roof + ridge-vent silhouette, brick/cream value separation, arched window and pilaster read, door/lantern contrast, night base line, E5 line-up scale/tone.
- `pstack-agent-direction`: plan before writing, measured evidence in the loop, plain numbers, decision log.

Sources read: `docs/building-audit-bar.md` (whole, Sections 0-9, including 5.1 arms, 5.3 E5 clause, 8.2/8.3 rulings); `docs/audits/redrock-fuel-ledger.md` (pattern); `models/specs/school-gym-the-gym.md`; `models/school-gym-the-gym/build/layout.py`; `models/README.md` school-gym section and building placement/slot sections; `data/game/building_overrides.json`; `data/game/layout_corridor.json`; `web/building_overrides.js`; `tests/test_building_placements.py`; `models/manifest.json`; `models/school-gym-the-gym/school-gym-the-gym.glb` and `school-gym-the-gym-paint.png` at base `a0d37780`; `refs/roger-school-gym-the-gym-ref-sheet.webp`. Drive master sheet pixels measured with Pillow crops/pixel grids saved only in scratch (not committed).

## 12. Decision log

- C1/C9: hero porch/pediment/transom resolved away by 3.3 R2; flush wall; old `Entry_Block`, `Entry_Pediment` names kept as empties. `Name_Tablet` dropped as old-only (C8).
- C2: front elevation wins over hero: 2 rectangular 2x3 sash windows.
- C3: back `22'-6" TO RIDGE` is a typo; Section/Front labels give eave 6.858 m, ridge 8.534 m.
- C4/C21: per-panel px/m recorded; widths from width lines, heights/roof rise from printed labels; person-scale doors/windows/steps/lanterns take absolute metres; tall side windows treated as wall-filling (1.85 x 4.925, 3x5) by wall fraction.
- C5/C20: detail court `(OUTSIDE)` and G12 keep all ground inside the 9.0 x 21.2 slab; court lines flat art inside only; no hoop/pole/grass/terrain.
- C6: G7 clean finish; no cracks/peel/rust blobs/weed paint; weeds optional P3 geometry only inside rect, default omitted (SG-50).
- C7: G3 ink `#2A1C14` wins over sheet outline `#2B2E2A`.
- C8: G10 allow-list empty; no tablet, no letters/digits/logos.
- C10: symmetric 5 arched windows on both long sides, z -6.88, -3.34, +0.20, +3.74, +7.28.
- C11/C12: back door at x +2.75 (viewer right when looking at back from +Z), back window -2.70; front low lantern at x -1.75 (front viewer right = model -X); high lanterns x +-2.75; back lantern x +2.75. 4 lanterns total.
- C13: front double door 2.20 x 2.20 m on 2 steps, top 0.45; stone surround 2.88 w with keystone; 2x3 glass + 2 lower panels per leaf.
- C14/C15: barrel roof with 30 seams, ridge vent 16.5 x 1.5 cap top 8.70; 2 brick gable infills; 2 gable louvers 1.20 x 1.00 at y 6.95-7.95; cream cornices.
- C16/C17: 12 pilasters + 12 capitals + 12 belt blocks; side windows arched 1.85 x 4.925, 3x5, stone surround + keystone + sill.
- C18: body 8.534 x 19.507 inside 9.0 x 21.2 slab; foundation 8.694 x 0.55 x 19.667.
- C19/Section 3.1: placement row for `school-gym-the-gym` is absent at base; frozen `high-school` row and `gym` landmark untouched; code lane adds row footprint [9, 21.2], clear [0, 0], pad 0, old null, collide true; E6 resolves C/yaw/f/l from the active row. If absent at audit: gates part 0 (G14/E6 missing).
- C22: ridge vent cap 8.70 m is overall max Y inside G11 ridge window 7.68-9.39 m; crown 8.534.
- Old names: all 29 `Gym_<Part>` names kept as mapped parts or empties per Section 6; new names documented.
- Bar edits: none. Style/paint row applicability and G10 empty allow-list are documented rulings here, not bar text changes.
- Evidence arms: exact bar 5.1 formulas; E1-close geometry note in Section 10.1 (frame bottom 1.30 m above ground; full steps shown in E1/E4/QA); no prop hiding; 390 x 844 day/night; 18 shots + E6 log; E5 default companions `storage-units-the-lockers` + `library-the-archive`.
