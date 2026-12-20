# Town-hall ledger and gate sheet (new bar)

Status: audit preparation only. No model scored. Ledger closed on three rulings 20 Dec 2026 (Section 7.1).
Branch: `audit/town-hall-ledger`, base `cf2fcf92666ea8446bbabd14a06c4b4b6ccdaef3`.
Model under rebuild: `town-hall` on `model/town-hall-new-bar` (not audited here; PR not open).
Bar: `docs/building-audit-bar.md` (fire-station audit bar; evidence arms amended 20 Dec 2026, Section 5 and Section 8.2).

## 0. Sheet read and ruler scale

- Source: Google Drive Refs `roger-town-hall-the-ledger-ref-sheet.webp`, id `1rP4iM8l1A7ior2ZhSPuK-GMnj0bqM_Mi`.
- File: 797,596 B, MD5 `64fd177265828a2bae49e0f94bc7770c`, SHA-256 `d30db578ab28aa7229aa042ddccd90f9d3ab8e71af439183305f7c9b2469fadb`, 1792 x 1344 px RGB WebP.
- Panels: HERO 3/4 VIEW — FRONT RIGHT, FRONT ELEVATION, SIDE ELEVATION — RIGHT, BACK ELEVATION, REAR 3/4 VIEW, ROOF PLAN, DETAIL CALL-OUTS A-D, DESIGN NOTES, STATE NOTES, DIMENSION GUIDE, PALETTE / MATERIALS.
- The sheet is a drawn concept sheet, not orthographic. Each panel has its own scale. Widths come from the width dimension line; heights come from the height lines and the absolute metre rules (bar 3.3 rule 5, 3.4). Pixel boxes below are inclusive xyxy in the 1792 x 1344 image.

| Panel | Dimension line | Arrow-tip pixels | px/m | Notes |
|---|---|---|---|---|
| FRONT ELEVATION | 14.2 m wide | x 1271-1699 (428 px) | 30.14 | Drawn wall face x 1261-1708 = 447 px = 14.83 m at this scale; wall length is 14.2 m by the width line. Position below uses fraction of drawn wall face. |
| FRONT ELEVATION | 8.6 m overall height | y 117-386 (269 px) | 31.28 | Cross-check: 2.4 m door is 78 px = 2.49 m at this scale. Roof peak y 111 = 8.79 m. |
| SIDE ELEVATION — RIGHT | 10.4 m wide | x 1261-1699 (438 px) | 42.12 | Drawn wall x 1260-1698 = 438 px = 10.4 m. |
| SIDE ELEVATION — RIGHT | 7.9 m eave height | y 491-643 (152 px) | 19.24 | Vertically compressed versus width (2.19x). Do not take opening heights from this scale. |
| BACK ELEVATION | 14.2 m wide | x 1260-1701 (441 px) | 31.06 | No height line. Openings use absolute front-guide sizes. |
| ROOF PLAN | 14.2 m wide | x 204-705 (501 px) | 35.28 | Roof eave rectangle x 208-704 (496 px), y 800-1042. |
| ROOF PLAN | 10.4 m deep | y 799-1041 (242 px) | 23.27 | Ridge drawn at y ~905, 4.5 m from rear eave / 5.9 m from front eave (see C8). |
| HERO / REAR 3/4 / DETAILS / NOTES | none | - | n/a | Used for form, presence and conflict resolution only; no size taken from these panels. |

Ground datum: front ground y 386; back ground y ~858. Heights below are above the apron/ground unless marked.

## 1. Sheet-to-model conflicts and Section 3.3 resolutions

Each row is a resolution to record in the audit decision log. `3.3 Rn` means Section 3.3 rule n of `docs/building-audit-bar.md`.

| ID | Conflict found on the sheet | Resolution by Section 3.3 | Open question |
|---|---|---|---|
| C1 | Sheet footprint is 14.2 x 10.4 m (front width line; roof plan). Old model is 20 x 14 m and README says 20 x 14 m. G11 formula (old model +-10 % and README footprint +-10 %) gives W 18.0-22.0 m, D 12.6-15.4 m. | 3.3 R1: gate window wins. Build inside W 18.0-22.0, D 12.6-15.4 m. Scale wall-filling features by the sheet wall fractions (x/14.2 of W, z/10.4 of D). Keep person-scale sizes absolute (doors 2.4 m, steps 0.18 m rise, lamps, boxes). | Q1 |
| C2 | Height labels conflict. Front elevation prints "8.6 m" on both the upper and lower segments of the right height line. Dimension guide says 8.6 m overall and 3.1 m secondary. Side elevation says 7.9 m. Drawn front peak is 8.8 m at the 31.28 px/m scale; drawn side roof rises above the 7.9 m line. | 3.3 R1 + R5: overall height is 8.6 m from the guide/front line; G11 window is 7.74-9.46 m. Read 7.9 m as the side wall/eave line (window 7.11-8.69 m if gated) and 3.1 m as the secondary storey/portico datum (window 2.79-3.41 m if gated). Drop the duplicate upper "8.6 m" label. Do not take side-panel vertical scale for openings. | Q3 |
| C3 | Panel scales are not uniform. Front is near-square (30.1 x / 31.3 y). Side is 42.1 x / 19.2 y (2.19x compressed vertically). Back has 31.1 x and no height line. Roof plan is 35.3 x / 23.3 y. | 3.3 R5 + bar 3.4: record px/m per panel and axis. Take widths from the width line, heights from height lines or absolute metres. Use front scale for person-scale heights. | - |
| C4 | Roof form. HERO, REAR 3/4 and ROOF PLAN show a gabled roof, ridge along the 14.2 m width, two gable-end louver vents, one square louver vent, one brick chimney. SIDE ELEVATION draws a flat eave band and no gable. Old model is a flat roof with 4 vents and a flagpole stump. | 3.3 R4: old model is not the reference; sheet wins. Build the gable roof, gable louvers, square vent and chimney. Drop flat roof, old 4 vents and flagpole stump; keep old node names as empties. Bar style/G7/G9 wording that says "flat roof, no gable, no chimney" is fire-station text. | Q2 |
| C5 | Front window count. FRONT ELEVATION shows 3 tall windows: 2 left of the portico (x 1285-1336 and 1341-1392), 1 right (x 1624-1674), all boarded. HERO shows 4 front windows: an extra plain tall window between the two right columns. | 3.3 R2: the front elevation (the 01 hero elevation) wins over the 3/4 view. Build 3 front windows at the front-elevation positions, all boarded. Drop the extra plain right-bay window. | Q4 |
| C6 | Side window count and boarding. SIDE ELEVATION — RIGHT shows 3 tall windows, middle one boarded. HERO right side and REAR 3/4 gable end show 2 tall plain windows under the gable louver, no boarded side window. | 3.3 R2: hero/rear 3/4 + gable louver read wins. Build 2 plain tall windows per side wall, no side boardings. Keep the outer pair of side-elevation positions (centres 2.90 m and 8.64 m, rounded 2.9 / 8.6 m from the front corner). Drop the middle boarded window. | Q4 |
| C7 | Back wall. BACK ELEVATION shows 2 boarded tall windows + 1 green single door + 1 wall lantern + 1 downspout at the right corner. REAR 3/4 long face shows 3 tall windows and no door. | 3.3 R2: back elevation wins. Build 2 boarded tall windows + green single door + lantern + downspout. REAR 3/4's 3-window back wall is dropped. | - |
| C8 | Roof-plan ridge is drawn at y ~905 = 4.5 m from rear eave and 5.9 m from front eave on a 10.4 m depth. A symmetric gable ridge is 5.2 m. | 3.3 R5: wall-filling fraction; use a centred ridge at 5.2 m depth. Treat the 0.7 m offset as sheet drawing drift. | - |
| C9 | Portico width/depth. FRONT ELEVATION pediment base is 8.8 m wide (x 1360-1625); ROOF PLAN cross-gable base is 6.3 m (x 338-560). Dimension guide Porch Depth is 2.6 m; ROOF PLAN cross-gable runs 6.2 m from front eave to main ridge. | 3.3 R2: front elevation wins for pediment/entablature width (8.8 m, centre 7.2 m). ROOF PLAN wins for roof form: the cross-gable runs from the front eave to the main ridge. Dimension guide 2.6 m is the porch floor/stylobate projection from the front wall. | - |
| C10 | Secondary 3.1 m dimension is drawn 58 px at 19.0 px/m while the door and overall height run 31.3 px/m. Drawn entablature bottom is 4.8 m above ground; drawn column height 3.7 m; step rise 0.18 m. | 3.3 R5: person-scale things take absolute metres. Steps are 0.18 m rise; door height is 2.4 m. Portico platform is 4 risers = 0.72 m. Derive column/entablature heights from front pixels (column 3.6 m, entablature 0.7 m, base 4.3-5.0 m) and keep 3.1 m as a datum only. | Q3 |
| C11 | Old-only features: flat roof + 4 vents, flagpole stump, stone belt course at mid-wall, Sandbags_L/R, notice board slab on the roof, 4 front windows. The sheet has none of these; it has a freestanding notice board kiosk in front-left. | 3.3 R4: drop old-only geometry. Keep all 29 old source names as empties. Build the sheet notice board kiosk as front-left geometry inside the footprint; its old name `TownHall_Notice_Board` stays as an empty or documented mapping. | Q7 |
| C12 | Ivy and weeds. HERO/SIDE show climbing ivy at corners and weeds at base/steps. STATE NOTES says overgrowth is light at foundation and steps. Bar G7/style forbids blobs, wear patches, streaks and dirty helpers. | Style/G7 wins (3.3 R1 gate/contract beats sheet decoration). No ivy blobs or streaks on brick. Limit growth to sparse clean paint/tufts on the building or inside the footprint, low at plinth and step ends. | Q6 |
| C13 | Lettering. Clock dial has Roman numerals, tick marks and hands stopped at 10:10. Notice board has 6 paper sheets; DESIGN NOTES names a "ledger window". No other sign art exists. | 3.3 R7 + G10: clock dial numerals/ticks/hands are the sheet's own clock art and are allowed as flat art on the clock tile. Notice board papers stay blank: no words, no readable ledger text. No lettering on frieze, doors, roof or walls. | Q5 |
| C14 | Notice board form/place. Old model has a flat slab on the roof. Sheet shows a freestanding roofed kiosk with posts, a pitched metal roof and 6 pinned blank sheets in front of the left wing. | 3.3 R4/R5: sheet form wins. Build 3.5 x 2.7 m kiosk at front-left, centre 0.6 m from the front-left corner (spans -1.1 to +2.4 m), within the footprint depth. Board face 2.8 x 1.6 m, 6 blank sheets. | - |
| C15 | Roof attachments. Old model has 4 flat roof vents. Sheet has 2 gable-end louver vents, 1 square louver vent on the rear slope and 1 brick chimney with cap. HERO also shows a thin rooftop TV antenna. | 3.3 R4: sheet wins. Build 2 gable louvers, 1 square roof vent, 1 chimney. Antenna is optional (thin rod detail <=0.20 m may be skipped with waiver). | Q2 |

## 2. Feature ledger (TH-01 to TH-35)

Sheet sizes are from the ruler scale; positions are percentages of the drawn wall face and sheet metres on the 14.2 m front / 10.4 m side / 14.2 m back wall. Model targets: wall-filling rows scale by wall fraction (3.3 R5) to the G11 footprint; person-scale rows keep the sheet metre size. No model value is filled in yet: this ledger is the pre-build target.

### 2.1 Front elevation and portico (sheet FRONT ELEVATION, HERO, DETAILS A-B)

Drawn front wall face x 1261-1708 (447 px = 14.2 m), ground y 386. x% = (px - 1261) / 447. Sheet metres = x% x 14.2.

| ID | Feature | Count | Size (sheet, m) | Sheet position | Must | Views |
|---|---|---|---|---|---|---|
| TH-01 | Brick body, rectangular plan, gable-roof envelope | 1 | 14.2 W x 10.4 D; eave 5.6 m, ridge 8.8 m (gate overall 8.6 m +-10 %) | full footprint; wall x 1261-1708, eave y 210, peak y 111, ground y 386 | must | all |
| TH-02 | Cornice / eave fascia with dentil molding, all sides | 1 run | 0.35 h x 0.45 d overhang; dentils ~0.12 w at ~0.25 c/c | front y 210-222 (5.6 m), x 1250-1720; all four eaves | must | front, side, back, hero |
| TH-03 | Front cross-gable portico roof / pediment, cream field, raking dentil cornice | 1 | 8.8 w x **3.60 h**; apex 8.8 m, base 5.2 m (ruled 20 Dec 2026; old 3.50 corrected) | base x 1360-1625 (59.3 %, centre 7.21 m), apex (1488, 111) | must | front, hero, detail A |
| TH-04 | Pediment clock: round, dark bezel, cream dial, Roman quarter numerals/ticks, hands at 10:10 | 1 | dia 1.85 m (bezel 57 px) | box x 1460-1518, y 151-211; centre x 1489 (51.0 %, 7.24 m), y 6.55 m | must | front, hero, detail A, state note |
| TH-05 | Portico entablature and dentil frieze | 1 | 9.0 w x 0.7 h | x 1348-1626 (62.2 %, centre 7.21 m), y 4.6-5.3 m (px 220-236) | must | front, hero, detail B |
| TH-06 | Fluted columns with square plinth and capital (Roman Doric/Tuscan) | 4 | shaft dia 0.46 m; height 3.6 m; plinth 0.55 w x 0.25 h; capital 0.60 w | centres x 1377 / 1442 / 1535 / 1600 = 25.9 / 40.5 / 61.3 / 75.8 % = 3.7 / 5.75 / 8.7 / 10.8 m; base y 0.72 m | must | front, hero, detail B |
| TH-07 | Portico floor / stylobate | 1 | 7.6 w x 0.6 h x 2.6 d (porch depth 2.6 m) | centre x 1488 (7.21 m), top y 0.72 m, projects to front | must | front, hero, dimension guide |
| TH-08 | Front entry steps, stone/concrete | 1 flight (4 risers) | 7.4 w x 1.2 d; rise 0.18 m; tread 0.30 m; total rise 0.72 m | x 1377-1602 (70.2 %, centre 7.21 m), ground y 386 to platform y 352 | must | front, hero, detail B, dimension guide |
| TH-09 | Front double door, green, glazed upper half, brass hardware | 1 pair (2 leaves) | 2.4 w x 2.4 h (leaf 1.2 w); each leaf upper 2 x 3 glazing, lower recessed panel | outer x 1448-1522 (16.6 %, centre 7.11 m); sill +0.72 m; head y 274 | must | front, hero, detail B |
| TH-10 | Door transom, 4 lights | 1 | 2.2 w x 0.55 h | x 1451-1519, y 255-274; over door head | must | front, hero, detail B |
| TH-11 | Front door surround / pilasters and head trim | 1 | 2.9 w x 3.3 h | x 1440-1530, centre 7.18 m | must | front, detail B |
| TH-12 | Front portico wall lantern, gooseneck bracket | 1 | 0.35 w x 0.55 h; bracket 0.5 | centre x 1418 (35.1 %, 4.99 m), y 3.49 m (px 277) | must | front, hero, detail B |
| TH-13 | Front tall sash windows, 6-pane, stone lintel + sill | 3 | 1.6 w x 2.7 h incl. lintel/sill; glass ~1.15 x 2.15; 2 cols x 3 rows | boxes: W1 x 1285-1336, W2 1341-1392, W3 1624-1674; y 241-328; centres 1.6 / 3.4 / 12.3 m (11.2 / 23.7 / 86.8 %); all 3 boarded (see TH-32) | must | front, hero |
| TH-14 | Front window stone lintels and sills | 3 pairs | lintel 1.7 w x 0.25 h x 0.12 d; sill 1.65 w x 0.15 h x 0.12 d | over/under each TH-13 window at y 241-255 and 316-328 | must | front, hero |
| TH-15 | Main gable roof, standing-seam metal, ridge along 14.2 m width | 2 slopes | ridge length 14.2 m; eave-to-ridge rise ~3.2 m; eave overhang 0.45 m; ridge cap 0.25 w (measured 0.44 = +0.19, ruled P2 not P1) | eave y 210 (5.6 m), ridge y 111-117 (8.6-8.8 m); plan x 208-704, y 800-1042 | must | front, side, hero, roof plan |

### 2.2 Roof and roof attachments (ROOF PLAN, HERO, REAR 3/4)

Roof plan scale: x 35.28 px/m (x 204-705 = 14.2 m); y 23.27 px/m (y 799-1041 = 10.4 m). Plan x from left roof edge x 208; plan y from rear eave y 800 (front eave y 1042).

| ID | Feature | Count | Size (sheet, m) | Sheet position | Must | Views |
|---|---|---|---|---|---|---|
| TH-16 | Gable-end louver vents, louvered slats | 2 | 0.9 w x 1.1 h; 8 slats | one centred on each side gable: wall depth centre 5.2 m, height centre 7.0 m (y 6.45-7.55 m) | must | hero, rear 3/4, roof plan (form) |
| TH-17 | Square louvered roof vent / cupola, cap | 1 | 0.8 x 0.8 plan x 1.0 h | plan box x 463-490, y 846-884; centre x 477 = 7.70 m from left (54.2 % W), y 865 = 2.79 m from rear eave (7.61 m from front eave) | must | roof plan, hero |
| TH-18 | Brick chimney with stone/concrete cap | 1 | 0.75 x 0.75 plan; 1.4 m above roof; cap 0.95 x 0.95 x 0.12 | plan box x 586-624, y 824-868; centre x 603 = 11.30 m from left (79.6 % W), y 846 = 1.98 m from rear eave; top at 8.6 m | must | roof plan, hero, rear 3/4 |
| TH-19 | Rooftop TV antenna, thin rod/mast | 1 | ~1.0 w x 0.8 h; rods <=0.02 dia | rear-right slope near chimney, approx x 10.8-12.0 m, y 3.5 m from rear eave; hero only | optional (P3 / <=0.20 skip waiver) | hero |

### 2.3 Side walls and back wall (SIDE ELEVATION — RIGHT, BACK ELEVATION, HERO, REAR 3/4)

Side wall face x 1260-1698 (438 px = 10.4 m), front at left; side x metres from front corner. Back wall face x 1260-1701 (441 px = 14.2 m); back x metres from left (west) corner.

| ID | Feature | Count | Size (sheet, m) | Sheet position | Must | Views |
|---|---|---|---|---|---|---|
| TH-20 | Right-side (east) tall sash windows, plain (no boards) | 2 | 1.45 w x 2.7 h incl. lintel/sill; 6-pane | side x 1354-1412 (centre 1383 = 2.90 m from front) and x 1595-1653 (centre 1624 = 8.64 m from front); y centre 4.5 m | must | hero, rear 3/4, side elevation (outer pair) |
| TH-21 | Left-side (west) tall sash windows, plain (no boards) | 2 | as TH-20 | mirrored on west wall: centres 2.90 m and 8.64 m from front corner | must | hero, rear 3/4 |
| TH-22 | Side-window stone lintels and sills | 4 pairs | lintel 1.55 w x 0.25 h x 0.12 d; sill 1.50 w x 0.15 h x 0.12 d | over/under TH-20 and TH-21 windows, all 4 sides windows | must | hero, rear 3/4, side elevation |
| TH-23 | Back tall sash windows, boarded | 2 | 1.6 w x 2.7 h incl. lintel/sill; 6-pane | back x 1322-1378 (centre 1350 = 2.90 m from left) and x 1594-1651 (centre 1622 = 11.66 m from left); y 730-835 | must | back elevation |
| TH-24 | Back-window stone lintels and sills | 2 pairs | as TH-14 | over/under TH-23 windows | must | back elevation |
| TH-25 | Back single green door, recessed panel, brass handle | 1 | 1.8 w x 2.4 h | back x 1441-1499 (centre 1470 = 6.76 m from left); sill +0.54 m | must | back elevation |
| TH-26 | Back door surround / head trim | 1 | 2.1 w x 3.0 h | back x 1432-1508, centre 6.76 m | must | back elevation |
| TH-27 | Back door steps / stoop, concrete | 1 flight (3 risers) | 2.5 w x 0.9 d; rise 0.18 m; total rise 0.54 m | back x 1434-1512 (centre 6.90 m); ground y 858 | must | back elevation, back steps detail |
| TH-28 | Back wall lantern, gooseneck | 1 | 0.35 w x 0.55 h | back x 1518-1536 (centre 1527 = 8.60 m from left), mounted 2.4 m above ground | must | back elevation |
| TH-29 | Back downspout, pipe + shoe + brackets | 1 run | pipe dia 0.09 m; height 5.5 m | back x 1682-1694 (centre 1688 = 13.78 m, right corner); shoe at ground | must | back elevation |
| TH-30 | Back wall tap / hose bracket, curved pipe | 1 | 0.35 x 0.35; pipe dia 0.05 | back x 1700-1718 (centre ~1710 = 14.0 m, right corner), y 1.9-2.2 m | optional (P3) | back elevation |

### 2.4 Whole building, notice board and ground (all views, DETAIL C, notes)

| ID | Feature | Count | Size (sheet, m) | Sheet position | Must | Views |
|---|---|---|---|---|---|---|
| TH-31 | Stone plinth / base course | 1 run | 0.5 h x 0.10 proud | all four sides except front/back steps; front y 371-386, back y 838-858, side y 619-643 | must | all |
| TH-32 | Window boarding planks, weathered grey, irregular angles, no fresh lumber | 12 planks on 5 windows | plank 1.8-2.0 L x 0.16-0.20 W x 0.03 T; front W1 3 planks, W2 2 diagonal, W3 2 X; back W1 3 diagonal, W2 2 X | on the 5 boarded windows only: front TH-13 x 3; back TH-23 x 2 | must | front, hero, back, detail D, state note |
| TH-33 | Freestanding notice board kiosk: pitched metal roof, posts, cork board, 6 pinned blank paper sheets | 1 kiosk; 6 sheets | kiosk 3.5 w x 2.7 h x 0.55 d; roof 3.9 w x 0.9 d; board face 2.8 w x 1.6 h; sheet 0.35 x 0.45; 2 rows x 3 sheets | front-left: roof/board x 1227-1332, y 300-373 (top 2.75 m); centre x 1280 = 0.60 m from left corner; spans -1.13 to +2.36 m; in front of wall, on apron inside footprint | must | front, hero, detail C, design note |
| TH-34 | Ground contact: base y=0, steps and kiosk posts on ground, no baked ground pad/apron/road/weeds outside footprint | 1 | gap <=0.020 m; all geometry inside footprint rect | full footprint and thresholds at TH-08, TH-27, TH-33 | must | all |
| TH-35 | Light overgrowth at foundation and step ends, sparse tufts/paint only | n/a | <=0.4 h; no ivy blobs/streaks | plinth base and front/back step ends, inside footprint only | P3 polish | all, state note |

### 2.5 Counts to check at a glance

1 brick building body (14.2 x 10.4 sheet, G11 window on model) - 1 gable roof - 1 front cross-gable portico roof/pediment - 1 clock (hands 10:10) - 4 fluted columns - 1 front double door (2 green leaves, glazed upper half) - 1 transom - 1 back single green door - 9 tall sash windows (front 3, right 2, left 2, back 2) - 5 boarded windows with 12 planks (front 3 windows, back 2) - 2 gable-end louver vents - 1 square louver roof vent - 1 brick chimney and cap - 1 optional TV antenna - 2 wall lanterns (front portico, back) - 1 downspout - 1 notice board kiosk with 6 blank sheets - 1 stone plinth run - 1 cornice run - front steps 4 risers, back steps 3 risers (0.18 m each).

Old model had 8 windows (4 front, 4 side) and 4 front windows; this ledger resolves to 9 tall windows (3 front, 4 side, 2 back), with the 4 old front-window names kept as empties.

## 3. Old-only, dropped and not-built sheet elements

| Item | Where on sheet | Treatment |
|---|---|---|
| Flat roof + 4 roof vents | old model only | Dropped (3.3 R4). New gable roof TH-15. Keep `TownHall_Roof_Flat` empty. |
| Flagpole stump | old model only | Dropped (3.3 R4). Optional TV antenna TH-19 instead. Keep `TownHall_Flagpole_Stump` empty. |
| Stone belt course | old model only | Dropped (3.3 R4). Brick wall is continuous from plinth to cornice. Keep `TownHall_Belt_Course` empty. |
| Sandbags_L / Sandbags_R | old model only | Dropped (3.3 R4). Keep both names as empties. |
| Old roof notice board slab | old model only | Replaced by freestanding kiosk TH-33. Keep `TownHall_Notice_Board` empty or documented mapping. |
| Old 4 front windows | old model only | Resolved to 3 from front elevation (C5). Keep all four `TownHall_Win_Front_*` names as empties. |
| Truck / vehicles / props / landscaping outside building | none on town-hall sheet | Not built. Scene props are not part of the model. |
| Baked concrete apron, road, sidewalk, grass, dirt | none allowed | Not built (G12). Only paint/tufts on the building or inside the footprint. |
| Sheet titles, dimensions, callouts, design/state notes | all panels | Annotation. Never lettering on the model (G10). |
| Notice-board paper text | detail C | Blank paper with fold/crease marks only; no readable words or ledger copy (G10, C13). |
| Climbing ivy | hero, side | Omitted as dirty helper (C12, Q6). |
| Ledger window interactable | design note | Not drawn as a distinct feature. No special geometry or lettering; resolve under Q4/Q5. |

## 4. Region walk order (roof -> doors -> walls -> ground)

Follow bar Section 6 order. One region at a time. Region checks are 5 x 2 pts = 10; a region fails if any check is 0.

### 4.1 Roof (first)

1. Gable roof form: main ridge along width, two standing-seam slopes, eave overhang, cross-gable portico roof/pediment, ridge cap; no old flat roof (TH-01, TH-03, TH-15).
2. Roof attachments: 2 gable-end louver vents, 1 square louver roof vent, 1 brick chimney + cap, optional antenna; counts, sizes and places match TH-16..TH-19 (C4/C15).
3. Pediment and clock: cream pediment field, raking dentil cornice, clock diameter/dial/hands at 10:10, no added letters (TH-03, TH-04, C13).
4. Roof finish G9: both main gable roof planes and portico roof tile pass 2-band (min >=60, mean >=95; night median >=22, >=55 % >18), 3 bands, clean ordered hatch on dark band only, zero dirty helpers on roof tiles.
5. Roof shot reads clean: no hole, z-fight, floating coping/ridge, open gable joint; old flat-roof/flagpole geometry gone; roof top reads day and night.

### 4.2 Doors

1. Front double door: two green leaves, glazed upper half (2 x 3 per leaf), lower recessed panels, brass handles, 2.4 x 2.4 m, transom 4 lights, surround and head trim (TH-09..TH-11).
2. Front portico floor + steps: platform 0.72 m, 4 risers at 0.18 m, width 7.4 m, treads on ground, door sill on platform, no gap >0.020 m (TH-07, TH-08).
3. Side walls: no side doors. Door count check: 1 front double door pair (2 leaves) + 1 back single door = 2 openings / 3 leaves.
4. Back single green door: 1.8 x 2.4 m, recessed panel, brass handle, surround, 3 risers at 0.18 m (2.5 m wide stoop), on ground, no gap (TH-25..TH-27).
5. Lamps and hardware: front portico lantern left of door and back lantern right of door present as geometry with gooseneck brackets; no paint-only lamps/boxes/steps; door counts match ledger (TH-12, TH-28, TH-30).

### 4.3 Walls

1. Brick field: clean brick joints, 3 flat value bands light/mid/dark on wall tile, zero dirty helpers, no belt course or ivy blobs; all four sides (TH-01, C12).
2. Stone trim: plinth 0.5 m all sides, cornice/eave fascia with dentils 0.35 m all sides, stone lintels/sills on all 9 tall windows; counts and places (TH-02, TH-14, TH-22, TH-24, TH-31).
3. Windows and gable louvers: 9 tall windows (front 3, right 2, left 2, back 2) at count/size/place; 2 gable louvers centred on side gables; clock and pediment (TH-04, TH-13, TH-16, TH-20, TH-21, TH-23).
4. Attachments and ink: notice board kiosk 3.5 x 2.7 m at front-left with 6 blank sheets; downspout at back-right; optional hose bracket; ink growth <=0.035 m, neutral seams, UV anisotropy median <=1.2, max <=2.0 (TH-29, TH-30, TH-33).
5. Lettering, paint and finish: G10 no lettering except clock dial art, notice-board papers blank; all four sides finished brick + plinth + cornice + ink; atlas PIL min/mean, 3-band, hatch rule and 1:1 glass rows pass (C13).

### 4.4 Ground (last)

1. Base contact: body/plinth sits at y=0, no floating part (gap <=0.020 m), plinth reads all sides (TH-31, TH-34).
2. No baked ground pad: no terrain, road, sidewalk, apron, grass or weeds outside footprint rect; notice board, steps and stoop inside rect (TH-34, G12).
3. Steps and thresholds: front 4 risers / back 3 risers at 0.18 m, treads on ground, kiosk posts on ground, no floating threshold (TH-08, TH-27, TH-33).
4. Footprint and origin G11: W/D in gate window, overall height in window, origin centre x/z +-0.002 m, min y 0 +-0.002 m; ink overhang <=0.035 m stays in window (TH-01).
5. Night street shot: base line reads clearly, no ink blob or black band at ground; weeds/paint light at foundation and step ends inside footprint only (C12).

## 5. Hard gate sheet (exact values the rebuild must hit)

Values are from `docs/building-audit-bar.md` Section 4, applied to `town-hall`. Gate-specific open questions are noted where the bar text is fire-station-specific.

| # | Gate | 2-band target for town-hall | 0 = fail |
|---|---|---|---|
| G1 | Materials | exactly 2: `mat_town-hall` and `ink` | 3+ without written waiver |
| G2 | Draws | 2 (paint mesh `TownHall_Paint` + ink mesh `TownHall_ink`) | 4+, or 3 without written waiver |
| G3 | Ink | colour `#2A1C14` (42, 28, 20); Solidify 0.030 m inward; growth <=0.035 m; 0 hull violations; coverage <=0.085 m; backface culling on; no `COLOR_0`; roughness 1.0; metallic 0; specular 0 | growth >0.045 m, wrong colour, culling off, `COLOR_0` present, hull fail |
| G4 | Paint tris | 3,000-5,500 (floor 2,500, cap 6,000) | <2,500 or >6,000 |
| G5 | Total tris | <=16,000 (hard cap 20,000) | >20,000 |
| G6 | GLB size | <1.2 MB = <1,228,800 B; plain GLB only | >=1.5 MB = >=1,572,864 B, or Draco/meshopt/non-plain |
| G7 | Atlas | one 1024 x 1024 sRGB PNG, identical to embedded image; 3 flat value bands light/mid/dark on every material tile; clean ordered ink hatch on dark band only; flat-art tiles (clock dial, notice papers, glass) 3 tones, no hatch; 0 dirty helpers; 0 broad tiles with <3 tones; glass rows 1:1 | not one 1024 atlas; dirty helper on a main tile; broad field tile (>=96 px side or full field) with <3 tones; 3+ tiles below 3 tones = P2; 1-2 tiles below 3 tones = P3; 48 px step/pad tile <3 tones = P2 |
| G8 | Atlas PIL L | min >=44 (0 px under 44) **and** mean 100.0-110.0; Rec.709 min/mean recorded, not gated | min <44 (any px) or mean outside 95.0-115.0 |
| G9 | Near-black roof | roof tile PIL L min >=60 and mean >=95; Night preset no-lift roof-plane median >=22 with >=55 % of roof pixels >18; hatch ink on roof tile at L >=60; other tiles INK hatch L 50 allowed inside G8 | roof tile min <50 or mean <85; night median <20 or <50 % >18 |
| G10 | Lettering | only the sheet's own art: clock dial numerals/ticks/hands; notice-board sheets blank; no words, no added letters/digits on any side, frieze, door or roof | any other letter or digit on any side or roof |
| G11 | Footprint and bounds | Under current bar formula (old model 20 x 14 +-10 % and README 20 x 14 +-10 %): W 18.00-22.00 m, D 12.60-15.40 m. Height from sheet own lines +-10 %: overall top 7.74-9.46 m (sheet 8.6 m); side eave 7.11-8.69 m if gated (sheet 7.9 m); secondary 2.79-3.41 m if gated (sheet 3.1 m). Origin centre x/z +-0.002 m; min y 0 +-0.002 m; ink overhang <=0.035 m stays inside windows. README height row is not a gate source; update it to the sheet in the rebuild PR. | outside any window, or off origin (see Q1/Q3) |
| G12 | No baked ground pads | no terrain, road, sidewalk, apron or grass outside footprint rect; weeds/tufts only on building or inside rect; skips <=0.20 m; hull part min dimension >=0.064 m; gap <=0.020 m; notice board, steps and stoop inside rect | any ground geometry outside rect |
| G13 | Four sides finished | every side has brick field, stone plinth, stone lintels/sills, cornice and ink; no bare/empty/placeholder face; all four sides QA day renders; 390x844 side shots read lit sides (north/back unlit at Noon/Night is a page-lighting note, not a G13 fail) | any side bare or unfinished |
| G14 | Node names and manifest | keep root `town-hall`, meshes `TownHall_Paint` and `TownHall_ink`, and all 29 old source names `TownHall_<Part>` as empties at bbox centres (or documented mapping): Foundation, Body, Belt_Course, Cornice, Roof_Flat, Flagpole_Stump, Notice_Board, Portico_Floor, Portico_Roof, Steps_Lower, Steps_Upper, Rear_Stoop, Col_L1, Col_L2, Col_R1, Col_R2, Door_Leaf_L, Door_Leaf_R, Door_Threshold, Win_Front_L1, Win_Front_L2, Win_Front_R1, Win_Front_R2, Win_Side_L1, Win_Side_L2, Win_Side_R1, Win_Side_R2, Sandbags_L, Sandbags_R; 32 nodes total unless documented mapping; `models/manifest.json` entry has new GLB bytes; `buildingOverrides.report()` lists row with no warning | a name missing, manifest stale, or warning for id |
| G15 | Sheet ledger | every must-have TH-01..TH-34 at exact count, size (+-0.15 m or +-10 %, larger) and place (+-3 % wall length or +-0.15 m, larger); all conflicts C1-C15 resolved by 3.3 and logged; skips <=0.20 m have waiver | any must-have row missing, wrong count, or off by >2x tolerance |

### 5.1 Evidence set E1-E6 (exact files for `renders/town-hall/`)

| # | Files / fields | Exact requirements |
|---|---|---|
| E1 | `town-hall_day_street_390x844.png`, `town-hall_night_street_390x844.png` | 390 x 844 portrait; bar Section 5.1/5.2 street arm: eye 1.60 m, 36.01 m from anchor, 32.16 m off front eave, full front edge-to-edge; plus E1-close 2.50 m off frontmost step/porch; day = Noon (exposure 0.94), night = Night no lift; log resolved camera. |
| E2 | `town-hall_day_left_390x844.png`, `_day_right_`, `_day_back_` and the three `_night_` versions (6 files) | 390 x 844; square to wall, eye 1.60 m, 1.60 wall length off (bar Section 5.1: 15.52 m sides, 32.16 m back); left = west, right = east, back = north; frozen dressing shown and obstruction logged, no prop hiding. |
| E3 | `town-hall_day_roof_390x844.png`, `town-hall_night_roof_390x844.png` | 390 x 844; rear-corner high 3/4 arm at 1.90W radius and H+2.60 height (38.19 m radius, 11.40 m high, 7.16 deg down for town hall; bar Section 5.1/5.2); visible roof planes, ridge and attachments in frame; front slope hidden by ridge is proved by QA roof render. |
| E4 | `town-hall_day_34_390x844.png`, `town-hall_night_34_390x844.png` | 390 x 844; SW corner from street, eye 1.60 m, 30 deg off front axis, R4 = 1.60(W cos30 + D sin30) (39.37 m for town hall); front, west side, portico, gable as frozen lot allows; if a tree blocks, show it, log obstruction, use QA 3/4 for sheet form. |
| E5 | `town-hall_lineup_day_390x844.png`, `town-hall_lineup_night_390x844.png` | 390 x 844; town hall beside the three named buildings in Section 6, same camera distance; all four fully in frame and unobstructed; every named building >= 120 px wide and >= 100 px tall (gate unchanged; town hall 205 x 102 passes). |
| E6 | `probe_town-hall.py`, `probe_town-hall.log` | Real `/index.html`, viewport 390 x 844, no edits to `data/game/building_overrides.json`, no prop hiding; log has `buildingOverrides.report()` active row + inactive list + warnings none for `town-hall` + removedBy + colliders + modelsInScene; `window.__rsw.modelSources['building.town-hall'] === 'new:town-hall'`; fetched GLB URL, bytes and SHA-256 match local GLB and manifest bytes; `errors: []`; HUD visible in probe shots; resolved camera parameters and position/look/eye/height/distance/angle/preset for every shot; obstruction log per shot; probe shots at 390x844 E1-E5; old model gone, old names only as empties. Underscore filenames `probe_town_hall.*` / `town_hall_*` are P2 (content PASS), not gates 0. |

## 6. Line-up shot buildings

Show the town hall with three rebuilt buildings in one 390 x 844 frame at the same camera distance, day and night:

1. `fire-station` (rebuilt building, atlas PIL L mean 107.42; tower height read, strong silhouette; GLB 674,384 B).
2. `library-the-archive` (civic height match, atlas PIL L mean 105.55; GLB 837,952 B).
3. `storage-units-the-lockers` (plain box tone match, atlas PIL L mean 101.55; GLB 594,380 B).

All four buildings (town hall + these three) must be fully in frame and unobstructed. A closer 3/4 elevated line-up may be added, not substituted.

## 7. Open questions for the bar (ruling needed before scoring)

- **Q1 (G11 / 3.3 R1) Footprint window.** The current G11 formula on the old model/README 20 x 14 m gives W 18.0-22.0 m, D 12.6-15.4 m. The sheet is 14.2 x 10.4 m (29 % / 26 % smaller), outside that window. Rule 1 says the gate window wins, so the ledger target above is 20 x 14 m with sheet fractions scaled. Confirm that town hall must stay in 18.0-22.0 x 12.6-15.4 m, or set a sheet-derived town-hall window (12.78-15.62 x 9.36-11.44 m) and reduce the model to 14.2 x 10.4 m.
- **Q2 (style / G7 / G9 roof wording).** The bar style says "flat roof (no gable, no chimney)" and G9 is written for a roof top. The town hall sheet shows a gable roof, two gable-end louvers, a square roof vent and a brick chimney. Confirm that the sheet roof form wins and that G9 is measured on the gable roof planes/roof tile (and portico roof tile), not on a flat roof top.
- **Q3 (G11 heights).** The sheet has conflicting height lines: 8.6 m overall (guide + front), duplicate 8.6 m on the upper front segment, 7.9 m on the side elevation, 3.1 m secondary. Proposed: gate overall top 7.74-9.46 m (8.6 +-10 %); treat 7.9 m as eave (7.11-8.69 m) and 3.1 m as secondary datum only. Confirm which height lines are gates and whether eave is gated separately.
- **Q4 (3.3 R2 view priority).** The sheet has both a labelled HERO 3/4 view and a FRONT ELEVATION. Rule 2 says the 01 hero elevation wins. Proposed priority: FRONT ELEVATION > SIDE/BACK elevations > HERO 3/4 > REAR 3/4 > notes. This gives 3 front windows (all boarded), 2 plain windows per side, back 2 windows + door (C5-C7). Confirm the priority, or rule that the labelled HERO 3/4 outranks the elevations (which changes front to 4 windows and reopens C6/C7).
- **Q5 (G10 clock art / ledger window).** Confirm that the clock dial's Roman numerals, ticks and 10:10 hands are allowed clock art under G10, and that the design-note "ledger window" needs no unique geometry or lettering (no distinct ledger window is drawn).
- **Q6 (G7 dirty helpers vs ivy).** The sheet shows climbing ivy at corners and weeds at base/steps. The bar bans blobs, wear patches and streaks. Confirm ivy is omitted and weeds are limited to sparse clean paint/tufts on the building or inside the footprint.
- **Q7 (G14 old names).** Confirm that all 29 old `TownHall_<Part>` names stay as empties at bbox centres even when the old part is dropped (Roof_Flat, Flagpole_Stump, Belt_Course, Sandbags_L/R, Steps_Lower/Upper, Notice_Board, Portico_Roof) and that new back-window or kiosk nodes may be added with documented mapping.

### 7.1 Closed ledger rulings (20 Dec 2026)

- **(a) TH-15 ridge cap:** sheet 0.25 m; measured 0.44 m is +0.19 m, inside 2x size tolerance -> **P2, not P1**. Ledger target stays 0.25 m.
- **(b) E6 underscore filenames:** `probe_town_hall.*` / `town_hall_*` are **P2**, not gates 0, when content matches. Canonical names stay `probe_town-hall.*` and `town-hall_*_390x844.png`.
- **(c) TH-03 pediment:** target is **3.60 m** (base 5.20, apex 8.80). Old 3.50 is corrected here and in the audit doc; bar and ledger use 3.60.
- **Evidence arms:** E1-E4 use bar Section 5.1/5.2 camera arms (reachable per-class arms; no prop hiding; where frozen dressing blocks, show it, log it, and use QA renders/atlas for finish/form). E5 gate stays 120 x 100 per named building; town hall 205 x 102 passes.

## 8. Skills and sources

Skills used: `create-game-assets` (asset contract, atlas/style and provenance rules), `gamedev-craft-visual-readability` (phone-scale silhouette, day/night tone, value bands, colour meaning) and the pstack way (`pstack-agent-direction`: plan before code, proof by measurement, plain writing, decision log).

Sources read: `docs/building-audit-bar.md`; Drive sheet `roger-town-hall-the-ledger-ref-sheet.webp` (pixels measured with Pillow); `models/specs/town-hall.md`; `models/README.md` town-hall section; `models/town-hall/town-hall.glb` (32 nodes, 2 meshes, 2 materials, 1 image, 665,772 B, SHA-256 `6b39cd01dad0be099a9ed13c19a0dd9bfe1bd1ec07870e92219b5c9e3d4e36ca`, 9,280 tris); `models/town-hall/town-hall-paint.png` (1024 x 1024, PIL L min 43, mean 107.10, 15,295 px <44); `models/manifest.json`; `data/game/building_overrides.json`; `renders/fire-station/` and `docs/critic-new-assets.md` for the fire-station precedent and line-up atlas means.
