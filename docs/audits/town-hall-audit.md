# Town-hall audit (new bar) — shipping re-audit of PR #325

- **Audited:** PR #325, branch `model/town-hall-new-bar`, head `7968969558090fab44d5638e34ec602f2b7acf41`, base `feat/rogersville-skate-world` at `ed012caace7bf23c508a5565a2294187ded6a482` (owner E5 ruling merged). One model: `town-hall`.
- **Ledger:** `docs/audits/town-hall-ledger.md` at base. **Bar:** `docs/building-audit-bar.md` at `ed012caa`, held unchanged (includes the 20 Dec 2026 E5 line-up ruling, Section 5.1/5.3 and 8.2).
- **PR state:** open, not merged. This audit PR is docs-only (1 file), based on `ed012caa`.
- **Sheet:** Drive `roger-town-hall-the-ledger-ref-sheet.webp` (797,596 B, 1792 x 1344, sha256 `d30db578…`); ledger targets TH-01..TH-35 used.
- **Prior record:** first audit FAIL 2/10 (PR #326); fix pass 1 FAIL 6/10 (PR #327); final re-audit of `174a1cac` FAIL 6/10 (PR #329, still open; superseded by this pass); owner E5 ruling merged at `ed012caa` (PR #330).
- **Method:** every model, atlas, render and log number below is my own measurement on head `79689695` unless marked worker/README. Unchanged geometry is proved by GLB buffer comparison against `174a1cac`. Committed checks re-run on this head (Section 9).

## 1. Verdict

**PASS — 9 / 10.** Zero P1/P2 must-fix. 5 P3 items (one is the gates 1-band edge).

- **P1-1 TH-32 closed:** the shipped atlas and GLB now hold the true X on `Win_Front_R1`, `Win_E2`, `Win_B2`. `town-hall-paint.png` is 33,041 B, sha256 `ef4ea47282f4de5492ea78235776e71bab3a64296b9794e357f8dffa04a2b8c7`; the embedded GLB image is byte-identical. Rerunning the current `paint_atlas.py` reproduces the shipped PNG pixels exactly. I opened the QA crop, the real-game front shot and the day shots: the X crosses at pane centre.
- **P1-2 E5 closed under the owner ruling:** one fixed camera, pos `(0.00, 21.95, -129.02)`, look `(0.00, 6.20, 0.00)`, fov 36, distance 129.98 m, 6.96 deg down. My own projection of the four GLB AABBs reproduces the logged boxes exactly: town-hall 213.8 x 107.0 px (>= 120 wide), storage 97.3 x 27.1, library 62.3 x 28.4, fire-station 96.7 x 64.9; all inside the 390 x 844 frame; all six pair overlaps 0.0 px^2 day and night. Lights match the game sky: day `sunDir [-40, 78, -85]` sky `#dcc8a4`; night `sunDir [42, 60, 78]` sky `#0c1826`.
- **P1-3 E6 closed:** `renders/town-hall/shoot_lineup.log` holds the complete E5 record; `probe-town-hall.log` line 3 points at it and lines 48-81 embed it. fov is 36; the fov-40 line is gone. 16 probe shots, every one with pos, look, eye/height, distance, angle, preset, weather, 390x844, obstruction entry (all clear), errors `[]`, GLB SHA match.
- **P2 closed:** 18 shots are hyphen `town-hall_*_390x844.png`; spec and README carry the true atlas/PNG/GLB hashes, PIL values and X proof; README no longer says the probe log is from pass 1; `shoot_lineup.py` says four buildings; G9 rect is roof-plane only with the chimney base and vent named as excluded.
- **Gates part is 1, not 2, for one measured reason:** G3 ink max growth is 0.0450 m at the edge. Bar Section 2.3 puts ink growth 0.036-0.045 m in the 1-band ("gaps are P3"). Every other gate sits in the 2-band and E1-E6 are complete. One part at 1 with P3-only gaps gives 9/10, and the verdict rule passes 9-10 with zero must-fix.

**This model ships. PR #325 can merge.**

## 2. Score table

| Part | Score | Reason |
|---|---:|---|
| gates | 1 / 2 | E1-E6 complete and correct (E5/E6 fixed). G1, G2, G4-G15 in the 2-band; G3 ink growth 0.0450 m is the 1-band edge (P3-1). No waiver. |
| spec | 2 / 2 | TH-01..TH-35 counts, sizes and places pass (ridge cap 0.25, pediment 3.60, clock centre 6.55, kiosk 8.10 and W2 +0.20 ruled). TH-32 true X on 3 windows in the built atlas and GLB. Spec prose, hashes and PIL values match the build. Zero P1/P2 in this part. |
| style | 2 / 2 | Form language right (brick field, stone trim, gable with standing seams, portico, square clock gable); 3 flat value bands on 106/106 tiles; clean ordered hatch on the dark band only; zero dirty helpers; UV anisotropy median 1.000 / max 1.317. |
| paint | 2 / 2 | One embedded 1024 RGB atlas = loose PNG (33,041 B, sha `ef4ea472…`); PIL L min 49 / max 209 / mean 104.627 (0 px < 44); roof tiles min 62, means 99.49-101.15, main 100.2; 106/106 tiles >= 3 colours; G9 night roof-plane median 33.0, 64.1 % > 18; 6 blank sheets; no baked light. |
| form | 2 / 2 | Street day/night reads as a brick civic hall (pediment clock, 4 columns, gable, kiosk, door, X-boarded windows); SW 3/4 clear and matches sheet 02; E3 both rear corners clean; four sides finished in atlas + QA; line-up shows all four named buildings, no box overlap, town hall 213.8 px wide; tone and scale compare. |

**Total: 9 / 10 — PASS.** Zero must-fix (P1 0, P2 0); 5 P3.

### Region scores (5 checks x 2 pts)

| Region | Score | Summary |
|---|---:|---|
| Roof | 10 / 10 | Gable, 4 roof parts, 3 bands + hatch; ridge cap 0.25; 1 chimney, 1 vent, 2 louvers, pediment 3.60, clock centre 6.55 with numerals; G9 2-band; E3 both rear corners + QA roof clean. Outer bezel 2.04 vs 1.85 boundary is P3-2. |
| Doors | 10 / 10 | Front 2 x 1.18 x 2.40 leaves, 2x3 glazing each, 4-light transom, 2.90 x 3.30 surround, 4-riser 9.66 m stair, slab 0.72; back 1.80 x 2.40 door + 2.10 x 3.00 surround + 3-riser 2.50 x 0.90 stoop; both lanterns at ruled places; E1-close shows glazing, transom, surround, threshold and handles. |
| Walls | 10 / 10 | Brick/plinth/cornice/lintels/sills/dentils/plain windows/kiosk/downspout pass; TH-32 X boards now true X on front R1, east E2, back B2 in the built atlas; ink 0.0450 m is P3-1. |
| Ground | 10 / 10 | Base y 0, plinth all sides, no ground pad, all inside footprint, steps/stoop/kiosk grounded, origin centred, night street base line reads. |

Region total 40 / 40. Regions: 4 of 4 pass (no check 0).

## 3. What changed since `174a1cac` — checked against the files

- **Atlas (P1-1):** `models/town-hall/town-hall-paint.png` 32,695 B -> 33,041 B, sha `32635b34…` -> `ef4ea47282f4de5492ea78235776e71bab3a64296b9794e357f8dffa04a2b8c7`. The GLB embedded image is 33,041 B, same sha, identical bytes and pixels. Tile-rect diff vs `174a1cac`: 32 tiles changed = the 3 `winboardx` tiles (`Win_Front_R1` (2,362)-(58,454), `Win_E2` (526,351)-(582,443), `Win_B2` (966,345)-(1022,437); 785 px each), the `Pediment` clock (3.60 mapping), and 28 other tiles by max delta **1** luma level from the global gain loop (content unchanged). Rerunning the current `paint_atlas.py`: pixels identical to the shipped PNG. Rerunning it with only clock 3.50 and the old sideways-V planks restored: pixels identical to the `174a1cac` PNG. X proof: the tile wood-fill mask gives IoU **0.326** vs the old sideways-V planks and **0.817** vs the fixed planks (worker 0.346 / 1.000 uses a mask that includes the 2 px plank edge lines; with a boarding-diff mask I get 0.352 vs old); the shipped tile is pixel-exact current-code output, so against line 377 it is 1.000 by construction. The X crosses at pane centre (wood mask crossing at col 27-30, row 40-48 of 56 x 92). Opened by eye: `town-hall_x-boards-qa.png` (three true X tiles), `town-hall_front_x_r1_390x844.png` (real game, X on R1, HUD), day street, day 3/4, E2/E3 shots.
- **Clock (prior P3-2, now closed for centre):** `Pediment` tile (610,132)-(994,249), 384 x 117 px; dark ring bbox x 158..225, y 39..107, centre (191.5, 73.0) = v 0.625 = y 6.55 m. At `174a1cac` the bbox was y 41..109, centre 75.0 (= 6.48, 3.50 mapping). `paint_atlas.py` lines 251-254 divide by 3.60 and are now in the shipped art.
- **GLB:** 687,128 B -> 687,476 B, sha `68c8ff46…` -> `0d6588e1341104a0f94631ed6740d00a228ffcf3f69224098767cd7d25fac181`. Only bufferView 9 (the embedded PNG) differs. JSON accessors, meshes and nodes are identical; all 9 geometry bufferViews are byte-identical. So all geometry numbers from the `174a1cac` audit stand: 106 parts, 4,324 paint + 4,324 ink = 8,648 tris, 2 meshes / 2 materials / 2 primitives, 109 nodes, bounds 20.10 x 14.40 x 8.80 m, ridge cap 0.25 m, pediment 3.60 m, ink growth 0.0450 m.
- **E5 (P1-2):** `renders/town-hall/lineup.html` line 35 ECHELON: town-hall (0, 0), storage-units-the-lockers (-23.93, 122.26), library-the-archive (-20.58, 221.89), fire-station (22.60, 118.28). Portrait camera fixed at pos (0.00, 21.95, -129.02), look (0.00, 6.20, 0.00), fov 36; distance 129.98 m; angle 6.96 deg down. PHASES: day `sunDir [-40, 78, -85]` sky `#dcc8a4` exposure 0.94; night `sunDir [42, 60, 78]` sky `#0c1826` exposure 0.97. My projection of the four GLB AABBs (Section 5 E5 row) matches the logged boxes to 0.1 px and gives 0.0 px^2 overlap on all six pairs. Opened day and night shots: all four buildings fully in frame and unobstructed; no building overlaps another.
- **E6 (P1-3):** `renders/town-hall/shoot_lineup.log` (26 lines) is the E5 record; `probe-town-hall.log` line 3 states the camera/fov 36 and points at the record; lines 48-81 embed the full record (camera, presets, weather, DAY and NIGHT boxes, six overlaps, gate pass, errors 0). The old "fov 40 / E5 section below" line is gone.
- **P2:** 18 phone PNGs renamed `town-hall_*_390x844.png` (16 probe + 2 lineup), all 390 x 844; probe files hyphen; references in README, spec, probe and `shoot_lineup.py` updated; spec and README carry `33,041 / ef4ea472…`, `687,476 / 0d6588e1…`, PIL L min 49 / max 209 / mean 104.63, X-board proof; README Evidence line no longer says pass-1 probe; `shoot_lineup.py` says four rebuilt buildings; G9 rect `[195, 408, 300, 448]` with the chimney base (x 150-190, y 396-436) and roof vent (x 211-236, y 382-406) named as excluded.

## 4. Hard gates (own measurement)

| # | Measured | 2-band target | Result |
|---|---|---|---|
| G1 | 2 materials: `mat_town-hall` + `ink`; 109 nodes = root + 106 part empties + 2 mesh nodes | exactly 2 | PASS |
| G2 | 2 meshes, 2 primitives, 2 draws | 2 | PASS |
| G3 | sRGB (42,28,20); metallic 0, specular 0, roughness 1, culling on, no `COLOR_0`; geometry identical to `174a1cac`: max growth 0.0450 m (998 clamped, 103 grounded, 2,377 inner dropped) | growth <= 0.035 (cap 0.045), 0 hull fail | PASS contract / 1-band edge, P3-1 |
| G4 | paint tris 4,324 | 3,000-5,500 | PASS |
| G5 | total tris 4,324 + 4,324 = 8,648 | <= 16,000 | PASS |
| G6 | 687,476 B; sha256 `0d6588e1341104a0f94631ed6740d00a228ffcf3f69224098767cd7d25fac181`; plain GLB (`KHR_materials_specular` only) | < 1,228,800 B, plain | PASS |
| G7 | embedded 1024 x 1024 RGB 33,041 B identical to loose PNG (bytes and pixels); 106/106 tiles >= 3 unique colours; roof tiles min L 62; means Roof_Front 100.04, Back_A 100.18, Back_B 100.86, Back_C 100.19, Ridge_Cap 99.49, Portico 101.15, Notice 100.18; 0 dirty helpers; clean ordered hatch | 3 bands every material tile; 0 broad tiles < 3 tones | PASS |
| G8 | atlas PIL L: min 49, max 209, mean 104.627; 0 px < 44; Rec.709 min 48.10, max 209.39, mean 103.38 | min >= 44, mean 100.0-110.0 | PASS |
| G9 | roof tiles minL >= 62; means 99.49-101.15; main roof area-weighted 100.2; night roof plane rect [195,408,300,448] on `town-hall_night_roof_390x844.png`: median 33.0, 64.1 % > 18 (p10 17.0, p90 34.0); rect shown to sit on the rear roof plane, with chimney base and vent outside it | tile min >= 60, mean >= 95; night median >= 22, >= 55 % > 18 | PASS |
| G10 | no words/letters on any side; clock XII/III/VI/IX + 12 ticks + 10:10 hands; notice sheets blank | clock art only; no other lettering | PASS |
| G11 | paint bounds x -10.05..10.05, y 0..8.80, z -7.20..7.20 = 20.10 x 14.40 x 8.80 m; ink top 8.830; origin x/z 0.000, min y 0 | W 18.0-22.0, D 12.6-15.4, top 7.74-9.46, origin +-0.002 | PASS |
| G12 | no terrain/road/apron/grass geometry; precheck OK; all paint inside footprint; kiosk roof flush at x 10.05; hull parts min dim >= 0.064 m; gaps <= 0.020 | no geometry outside rect | PASS |
| G13 | front/back/east/west have brick, 0.55 plinth, 0.35x0.45 cornice + painted dentils, lintels/sills and ink; QA day side renders finish all four; back day/night unlit is the allowed page-lighting note | every side finished | PASS |
| G14 | root + `TownHall_Paint` + `TownHall_ink`; 29 old names kept/mapped (13 exact + 16 documented in spec); manifest town-hall bytes 687,476; probe warnings `[]`, active anchor [2318,-2554], footprint [20,14] | all 29 kept/mapped; manifest new | PASS |
| G15 | TH-01..TH-35: counts/sizes/places pass; TH-32 true X on 3 windows; TH-15 cap 0.25; TH-03 3.60; kiosk 8.10 and W2 +0.20 ruled in tolerance | every must-have at count/size/place; conflicts resolved | PASS |

## 5. Evidence set E1-E6 (all 390 x 844, real `/index.html`; no prop hiding)

| # | File(s) / fields | Exists / size | Camera / content measured | Result |
|---|---|---|---|---|
| E1 | `town-hall_{day,night}_street_390x844.png`, `town-hall_{day,night}_front_close_390x844.png` | yes, 4 x 390x844 | street pos (2281.99, -10.702, 2554.00), look (2318.00, -7.902, 2554.00), eye 1.60 m, 36.01 m from anchor, 32.16 m off front eave, 4.45 deg up, Noon/Night; front_close pos (2308.30, -10.702, 2554.00), look (2314.85, -9.502, 2554.00), 2.50 m off frontmost step plane, 6.55 m to wall, 10.38 deg up. Rays 20/20 and 12/12 clear. Opened: day street full front with HUD and X on R1; night street front reads, base line clean; front_close shows door, glazing, transom, surround, handles | **PASS** |
| E2 | `town-hall_{day,night}_{left,right,back}_390x844.png` | yes, 6 x 390x844 | left (2319.70, -10.702, 2528.88) look (2319.70, -9.502, 2544.40); right (2319.70, -10.702, 2579.12) look (2319.70, -9.502, 2563.60); back (2356.71, -10.702, 2554.00) look (2324.55, -9.502, 2554.00); 15.52 / 15.52 / 32.16 m off walls, 4.42 / 4.42 / 2.14 deg up, eye 1.60 m. Rays 20/20, 20/20, 25/25 clear. Opened: left day full west wall (two plain windows, plinth, cornice); back day is the shadow side (allowed G13 note), roof and chimney/vent read | **PASS** (right-day branch at frame edge = P3-6) |
| E3 | `town-hall_{day,night}_roof_390x844.png`, `town-hall_{day,night}_roof_left_390x844.png` | yes, 4 x 390x844 | rear-right (2345.00, -0.902, 2581.00) and rear-left (2345.00, -0.902, 2527.00), look (2318.00, -5.702, 2554.00); camera 11.40 m above ground, 38.19 m from anchor on the 45 deg diagonal, 7.16 deg down. Rays 18/18 clear. Opened: night rear-right (G9 mask source) and night rear-left show rear roof plane, ridge, chimney, vent, clean | **PASS** |
| E4 | `town-hall_{day,night}_34_390x844.png` | yes, 2 x 390x844 | pos (2283.90, -10.702, 2534.31), look (2318.00, -7.902, 2554.00), eye 1.60 m, 39.37 m from anchor, 30 deg off front axis (SW), 4.07 deg up. Rays 32/32 clear. Opened day: clear SW 3/4, portico, clock gable, left side, X windows; matches sheet 02 | **PASS** |
| E5 | `town-hall_lineup_{day,night}_390x844.png`; record `renders/town-hall/shoot_lineup.log` (embedded in probe log) | yes, 2 x 390x844 | camera pos (0.00, 21.95, -129.02), look (0.00, 6.20, 0.00), height 21.95 m, distance 129.98 m, angle 6.96 deg down, fov 36; day Noon `sunDir [-40,78,-85]` sky `#dcc8a4` exp 0.94; night Night `sunDir [42,60,78]` sky `#0c1826` exp 0.97; weather clear (seed 439041101). Own projection of the GLB AABBs, day = night boxes: town-hall [88.1, 388.9, 301.9, 495.9] 213.8 x 107.0; storage-units-the-lockers [270.6, 352.1, 367.9, 379.2] 97.3 x 27.1; library-the-archive [240.7, 318.3, 303.0, 346.7] 62.3 x 28.4; fire-station [26.8, 317.0, 123.5, 381.9] 96.7 x 64.9. All boxes inside the frame; six pair overlaps 0.0 px^2; town hall >= 120 px wide. Opened day and night: all four fully visible, no building overlapping another, no clipping | **PASS** (atlas means not in log = P3-4) |
| E6 | `renders/town-hall/probe-town-hall.py`, `probe-town-hall.log` | yes, hyphen names | real game probe: fetched GLB URL `http://127.0.0.1:8817/models/town-hall/town-hall.glb` 200, 687,476 B, sha `0d6588e1…`, match local True; `buildingOverrides.report()` entry id town-hall, anchor [2318,-2554], yaw 90, footprint [20,14], clear [32,30], pad 1, old osm/way/454893077, collide true, modelSize [20.16, 8.83, 14.46]; inactive `[]`, warnings `[]`, removedBy 0/0, colliders old kept, modelsInScene 52; meshes only `TownHall_Paint`, `TownHall_ink`, modelSource `new:town-hall`; errors `[]`; camera params C, f, l, W 20.1, D 14.4, Ww 19.2, Dw 9.7, he 5.6, H 8.8, Lf 3.85, Lp 7.2, Lw 3.15, Lb 6.55, R3 38.19, R4 39.37; 16 SHOT lines each with pos, look, height, distance, angle, preset, weather, page camera, 390x844; obstruction entries all "none" (20/20, 12/12, 20/20, 20/20, 25/25, 18/18, 18/18, 32/32 per pair). HUD in shots | **PASS** |

Opened by eye this turn: `town-hall_x-boards-qa.png`; `town-hall_front_x_r1_390x844.png`; `town-hall_lineup_day_390x844.png`; `town-hall_lineup_night_390x844.png`; `town-hall_day_street_390x844.png`; `town-hall_night_street_390x844.png`; `town-hall_day_34_390x844.png`; `town-hall_day_left_390x844.png`; `town-hall_day_back_390x844.png`; `town-hall_night_roof_390x844.png` (plus an annotated rect check); `town-hall_night_roof_left_390x844.png`; atlas tiles (3 X tiles, pediment clock).

## 6. Sheet ledger TH-01..TH-35

Targets: heights absolute metres. Plan positions scale by wall fraction to the built body W 19.2 m, D 9.70 m (wall faces x +-9.6, front z -3.15, back z 6.55; stair/portico reach z -7.2, stoop z +7.2). Tolerance: size +-0.15 m or +-10% larger; place +-3% wall length (0.291 m side, 0.576 m front/back) or +-0.15 m larger; P1 outside 2x tolerance. Model z + 0.25 = axis z.

| ID | Ledger target | Model measured | Delta / status |
|---|---|---|---|
| TH-01 | Brick body 14.2x10.4; eave 5.6, ridge 8.8; overall 7.74-9.46 | 20.10 x 14.40 bounds; eave 5.60, ridge 8.70, top 8.80 | OK |
| TH-02 | Cornice 0.35 h x 0.45 d all sides; dentils 0.12 at 0.25 c/c | 4 runs 0.35 x 0.45 (F/B 19.2 m, E/W 9.7 m); dentils painted on cornice tiles | geometry OK; painted dentils ruled OK |
| TH-03 | Pediment 8.8 w x 3.60 h (base 5.20, apex 8.80); width scaled 11.9 | 11.5 w x 3.60 h x 0.20 thick; base 5.20, apex 8.80 | OK; width -0.40 in tolerance |
| TH-04 | Clock dia 1.85, centre y 6.55; Roman quarter numerals + ticks + 10:10 | nominal 1.85 (cream dial 1.89, dark bezel 2.04); centre y 6.55 (ring bbox y 39..107 centre 73.0 px); XII / III / VI / IX, 12 ticks, 10:10 hands, brass hub | OK centre (fixed); bezel +0.19 boundary — P3-2 |
| TH-05 | Entablature 9.0 w x 0.7 h at y 4.6-5.3 (width 12.2) | 11.5 x 0.70 x 2.60 at y 4.60-5.30 | width -0.7 inside 10% (1.22) — OK |
| TH-06 | 4 columns, shaft 0.46, h 3.60, plinth 0.55, base y 0.72; x centres +-4.60/+-1.83 | 4 columns +-4.80/+-2.00, 0.50 dia, h 3.60, capitals 0.60x0.28, bases y 0.72 | OK |
| TH-07 | Portico floor 7.6 w x 0.6 h x 2.6 d (width 10.27), top 0.72 | `Porch_Slab` 10.27 x 0.72 x 2.60, top 0.72, z -6.00..-3.40 | OK |
| TH-08 | Front steps 7.4 w x 1.2 d, 4 risers 0.18, top 0.72 (width 9.66) | 9.66 w x 0.40 x 3 steps + slab = 4 risers, top 0.72, depth 1.20 | OK |
| TH-09 | Double door 2.4 w x 2.4 h, 2 leaves, 2x3 glazing each, lower recessed, brass, sill 0.72 | 2 leaves 1.18 x 2.40 (span 2.36), y 0.72-3.12, 2x3 glazing each, 2 recessed lower panels, brass handles | OK |
| TH-10 | Transom 2.2 w x 0.55 h, 4 lights | 2.20 x 0.55, 4 lights at y 3.12-3.67 | OK |
| TH-11 | Door surround/pilasters 2.9 w x 3.3 h | pilasters 0.25 x 3.30 + head 2.90 x 0.35, overall 2.90 x 3.30 y 0.72-4.02 | OK |
| TH-12 | Front lantern 0.35x0.55, bracket 0.5, centre (2.85, 3.49) | 0.35 x 0.55 at (2.85, 3.49), 0.50 gooseneck arm + drop at y 3.82 | OK |
| TH-13 | 3 front windows 1.6 x 2.7 incl trim, y 1.85-4.64, centres 7.44 / 5.00 / -7.03 | 3 at 7.44 / 5.00 / -7.03; body 1.45 x 2.39 y 2.00-4.39; trim 1.70/1.65 x 0.25/0.15 -> total 2.79 y 1.85-4.64 | OK |
| TH-14 | Front lintels 1.7x0.25, sills 1.65x0.15, 3 pairs | 1.70 x 0.25 / 1.65 x 0.15, 3 pairs | OK |
| TH-15 | Ridge along width, rise ~3.2, overhang 0.45, ridge cap 0.25 w, eave 5.6 / ridge 8.6-8.8 | ridge length 20.1, rise 3.10, side overhang 0.45, cap 20.1 x 0.14 x 0.25, model z 1.325..1.575 centred ridge z 1.45 (axis 1.70); ridge axis 1.70 vs eave midpoint 1.675 | OK (+0.025) |
| TH-16 | 2 gable louvers 0.9x1.1, 8 slats, centre y 7.0 (6.45-7.55), depth centre 5.2 from front | 2 louvers 0.90 x 1.10, 8 slats, y 6.45-7.55 centre 7.00; depth centre 5.10 from front wall | OK (-0.10) |
| TH-17 | 1 roof vent 0.8x0.8x1.0 at plan (-0.84, axis z 3.22) | 1 vent 0.80 x 0.80 x 1.00 at model (-0.84, 2.97) = axis 3.22, y 7.45-8.45 | OK |
| TH-18 | 1 chimney 0.75x0.75, 1.4 above roof, cap 0.95x0.95x0.12 top 8.6, at (-5.86, axis z 4.30) | 1 chimney 0.75 x 0.75 x 1.73 at model (-5.86, 4.05) = axis 4.30, y 6.75-8.48; cap 0.95 x 0.95 x 0.12 top 8.60 | OK |
| TH-19 | Optional TV antenna ~1.0x0.8 | absent | P3-3 optional |
| TH-20 | East 3 windows: outer pair plain, middle boarded; 1.45 x 2.7; outer centres z -1.31, +4.71 (axis) | E1 plain -0.45 axis, E2 boarded X 2.23, E3 plain 4.91; body 1.40 x 2.39, total 2.79 y 1.85-4.64 | OK |
| TH-21 | West 2 plain windows 1.45 x 2.7 at z -1.31, +4.71 | W1 plain -0.45 axis, W2 plain 4.91 axis (4.66 model) = ruled +0.20 | +0.20 inside 0.291 tolerance — OK |
| TH-22 | Side lintels 1.55x0.25, sills 1.50x0.15; 5 pairs | 1.55 x 0.25 / 1.50 x 0.15, 5 pairs | OK |
| TH-23 | Back 2 windows boarded, 1.6 x 2.7, centres x +5.68, -6.17; W1 3 diagonal, W2 2 X | B1 x 5.68 3 diagonal; B2 x -6.17 2 X planks; body 1.45 x 2.39 | OK |
| TH-24 | Back lintels 1.7x0.25, sills 1.65x0.15, 2 pairs | 1.70 x 0.25 / 1.65 x 0.15, 2 pairs | OK |
| TH-25 | Back door 1.8 x 2.4, green, recessed, brass, sill +0.54, centre x +0.46 | 1.80 x 2.40 at x 0, y 0.54-2.94, 2 recessed panels, brass | OK |
| TH-26 | Back surround/head trim 2.1 w x 3.0 h | pilasters 0.15 x 3.00 + head 2.10 x 0.30, overall 2.10 x 3.00 y 0.54-3.54 | OK |
| TH-27 | Back stoop 2.5 w x 0.9 d, 3 risers 0.18, top 0.54 | 2.50 x 0.90 (3 x 0.30 steps), 3 risers, top 0.54 | OK |
| TH-28 | Back lantern 0.35x0.55, mounted 2.4, centre x -2.03 | 0.35 x 0.55 at (-2.03, 2.40-2.95), 0.50 gooseneck arm + drop | OK |
| TH-29 | 1 back-right downspout dia 0.09, h 5.5, x -9.03, axis z 6.61, shoe + brackets | 1 run 0.09 dia x 5.50 at model (-9.03, 6.36) = axis 6.61, with hopper and shoe; no west run | OK |
| TH-30 | Optional back hose bracket 0.35x0.35, pipe 0.05 | absent | P3-3 optional |
| TH-31 | Stone plinth 0.5 h x 0.10 proud all sides | 0.55 h x 0.14-0.15 proud, 4 strips | OK |
| TH-32 | Boards on 6 windows (front 3, east middle, back 2), 4 plain (east outer 2, west 2); 12 front/back planks + 2 east-middle X = 14; W3/B2/E2 2 X | front L1 3 straight, L2 2 diagonal, R1 2 X; east E2 2 X; back B1 3 diagonal, B2 2 X; E1/E3/W1/W2 plain; 14 planks; tile rects Win_Front_R1 (2,362)-(58,454), Win_E2 (526,351)-(582,443), Win_B2 (966,345)-(1022,437), 56x92 px; shipped atlas X crosses at pane centre (wood-fill IoU 0.326 old / 0.817 fixed; pixel-exact current code); QA crop + front game shot show X | **OK** (P1-1 closed) |
| TH-33 | Kiosk 3.5x2.7x0.55, roof 3.9x0.9, board 2.8x1.6, 6 sheets 0.35x0.45 in 2x3, centre x 8.79 | roof 3.90 x 0.90 (x 6.15..10.05), board 2.80 x 1.60, 6 blank sheets 2x3, centre x 8.10, top 2.75, depth 0.90 | centre -0.69 vs sheet 8.79; ruled OK for origin/R01 |
| TH-34 | Base y 0, gap <= 0.020, inside footprint | paint y 0..8.80; precheck OK; all inside x +-10.05, z +-7.20 | OK |
| TH-35 | Optional sparse overgrowth <= 0.4 h, no ivy | absent | P3-3 optional |

## 7. Region tables (5 checks x 2 pts)

### Roof — 10 / 10

| Check | Score | Measured |
|---|---:|---|
| 1. Gable form, seams, ridge cap, cross-gable | 2 | Gable 20.1 x 10.55, rise 3.10, eave 5.60, ridge 8.70, 4 roof parts, standing seams; ridge cap 20.1 x 0.14 x 0.25; cross-gable portico to apex 8.80 |
| 2. Roof attachments TH-16..19 | 2 | 1 chimney at axis (-5.86, 4.30), cap top 8.60; 1 vent at (-0.84, 3.22); 2 louvers 0.90x1.10, 8 slats, centre y 7.00; antenna optional absent (P3-3) |
| 3. Pediment and clock TH-03/04 | 2 | Base 5.20, apex 8.80, h 3.60; clock nominal 1.85 at y 6.55 (ring bbox centre 73.0 px); numerals/ticks/10:10 present; outer bezel 2.04 boundary — P3-2 |
| 4. Roof finish G9 / G7 | 2 | Roof min 62; means 99.49-101.15, main 100.2; 3 bands + hatch on all roof tiles; G9 night roof plane median 33.0 / 64.1 % > 18 (p10 17.0); 0 dirty helpers |
| 5. Roof shot clean | 2 | No hole/z-fight; E3 rear-right and rear-left day/night show rear slope, ridge, chimney, vent, clean; QA roof top clean |

### Doors — 10 / 10

| Check | Score | Measured |
|---|---:|---|
| 1. Front double door TH-09..11 | 2 | 2 x 1.18 x 2.40 leaves, 2x3 glazing each, 4-light transom 2.20x0.55, surround 2.90x3.30, sill 0.72, brass handles; E1-close confirms |
| 2. Portico floor + front steps TH-07/08 | 2 | Slab 10.27 x 0.72 x 2.60 top 0.72; columns 3.60 on 0.72 bases; entablature 11.5 x 0.70 x 2.60 at 4.60-5.30; steps 9.66 w, 3 x 0.40 + slab = 4 risers, depth 1.20 |
| 3. Side walls no side doors; 2 openings / 3 leaves | 2 | No side doors; front pair + back single |
| 4. Back single door/stoop TH-25..27 | 2 | Door 1.80x2.40, surround 2.10x3.00, stoop 2.50x0.90 3 risers top 0.54 |
| 5. Lamps and hardware TH-12/28/30 | 2 | Front 0.35x0.55 at (2.85,3.49); back 0.35x0.55 at x -2.03 y 2.40-2.95; 0.50 gooseneck arms + drops; optional hose bracket absent (P3-3) |

### Walls — 10 / 10

| Check | Score | Measured |
|---|---:|---|
| 1. Brick field, 3 value bands, clean joints, no ivy/belt, all sides | 2 | Running-bond brick tiles, 3 tones + mortar; no ivy/belt geometry; all four walls brick |
| 2. Stone trim TH-02/14/22/24/31 | 2 | Plinth 0.55; 4 cornice runs 0.35x0.45 with painted dentils; lintels 1.70/1.55 x 0.25; sills 1.65/1.50 x 0.15 |
| 3. Windows and gable louvers TH-04/13/16/20/21/23 | 2 | 10 windows body 1.45 x 2.39 (sides 1.40) at y 1.85-4.64 incl trim; 6 boarded / 4 plain; louvers y 7.00, 8 slats; front R1, east E2, back B2 show true X in the built atlas (QA crop + front game shot); clock centre 6.55 |
| 4. Attachments and ink TH-29/30/33 | 2 | Kiosk roof 3.90x0.90, board 2.80x1.60, 6 blank sheets, centre x 8.10; 1 downspout 5.50 h at axis z 6.61 + hopper/shoe; UV median 1.000 / max 1.317; ink growth 0.0450 m (P3-1); hose bracket optional absent (P3-3) |
| 5. Lettering, paint, finish | 2 | No lettering; clock numerals allowed; 6 blank sheets; atlas mean 104.627; four sides finished in atlas + QA day renders; TH-32 closed |

### Ground — 10 / 10

| Check | Score | Measured |
|---|---:|---|
| 1. Base contact y 0, no floating, plinth all sides | 2 | min y 0 (paint); plinth 4 sides; precheck gaps <= 0.020 |
| 2. No baked ground pad; geometry inside rect | 2 | No terrain/road/apron/grass; paint x ±10.05, z ±7.20; kiosk roof flush at 10.05; steps/stoop inside |
| 3. Steps and thresholds TH-08/27/33 | 2 | Front 9.66 x 1.20, 4 risers top 0.72; back 2.50 x 0.90, 3 risers top 0.54; kiosk posts grounded against plinth |
| 4. Footprint and origin G11 | 2 | 20.10 x 14.40 x 8.80 in windows; origin x/z 0, min y 0; ink inside gate |
| 5. Night street shot base line | 2 | E1 night street full front reads at 36 m; base/plinth/steps visible, no ink blob; G9 night median 33.0 |

## 8. Must-fix list

### P1 — none

All three P1 items from PR #329 are closed with measurements in Section 3 and evidence in Section 5: TH-32 true X in the shipped atlas and GLB; E5 line-up under the owner ruling; E6 log complete with E5 record and fov 36.

### P2 — none

Filenames, spec/README claims and hashes, README pass-1-probe line, `shoot_lineup.py` docstring and the G9 mask note are all fixed and verified above.

### P3 — polish / optional (not must-fix)

1. **[ink] G3 1-band edge:** max growth 0.0450 m (998 clamped, 103 grounded, 2,377 inner dropped); target <= 0.035 m (0.030). Hard cap 0.045 passed. This is the only reason gates is 1.
2. **[roof] TH-04 clock bezel:** cream dial 1.89 and dark bezel 2.04 vs nominal 1.85 (+0.19 boundary); centre is now y 6.55 (the regenerated atlas uses the 3.60 mapping; prior centre delta -0.07 is closed).
3. **[ledger] Optional rows absent:** TH-19 TV antenna, TH-30 back hose bracket, TH-35 sparse overgrowth. No waiver needed.
4. **[evidence] E5 log omits the atlas means:** bar Section 5.3 says "record each atlas mean". Add to `renders/town-hall/shoot_lineup.log` on the next edit: town-hall 104.63, storage-units-the-lockers 101.55, library-the-archive 105.55, fire-station (measure its atlas). The ruled E5 gate does not require it; the tone read is visible in both shots.
5. **[renders] Supporting extras / stale comments:** tracked 1600x900 `lineup_day.png` / `lineup_night.png` and `town_hall_{front,back,west_side,east_side,roof,three_quarter,three_quarter_east}.png` plus `town-hall_x-boards-qa.png` / `town-hall_front_x_r1_390x844.png` are supporting QA, not gate evidence; QA renders use custom sun / night exposure 0.4; `render_shots.py` line 109 comment still says old 19.8 x 13.9 x 8.6 m; README pass-1 history bullet still lists "R1 3 straight" (the pass-2 bullet corrects it).
6. **[E2] Tree branches at the right frame edge:** right day shot has branches at x≈373..390, y≈350..430 over background beyond the wall corner; full wall in frame, 20/20 rays clear, no obstruction entry required. Name the branch in the log for clarity only.

## 9. Run / read / not run

Ran in the cloud workspace on PR head `79689695`:

- `git diff --stat 174a1ca..79689695` (61 files: models, renders, logs, spec, README, manifest; no `web/` or `data/`), `git diff --name-only ed012caa..79689695 | grep -E '^(web|data)/'` empty, `git diff --check ed012caa..79689695` clean. Note: the model branch is not rebased on the `ed012caa` docs merge, so a base-relative diff shows the two docs files backwards; commit `79689695` itself touches no docs.
- `python3 models/town-hall/build/precheck_layout.py`: PRECHECK_OK.
- `python3 tools/check_model_spec.py models/specs/town-hall.md`: PASS 1/1.
- `PYTHONPATH=.game-cleanup/src python3 tools/verify_rebuild.py`: 10 PASS, 0 FAIL, 4 WARN, exit 0.
- Own GLB/atlas measurements: sizes and sha256; GLB header plain, 2 materials, 2 meshes, 1 primitive each, 109 nodes, 4,324 + 4,324 tris; embedded image bytes/pixels = loose PNG; accessors/meshes/nodes JSON equal to `174a1cac`; 9 geometry bufferViews byte-identical; bufferView 9 differs (image). PIL L 49/209/104.627, 0 px < 44; Rec.709 48.10/209.39/103.38; 106/106 tiles >= 3 colours; roof min 62, means 99.49-101.15, main 100.2; darkest tile 99 (Pedestal), brightest 176 (ColCap).
- Own atlas regeneration: current `paint_atlas.py` in a scratch copy -> pixels identical to shipped PNG; with clock 3.50 + old V planks restored -> pixels identical to `174a1cac` PNG. Tile diff = 3 X tiles + Pediment + 28 tiles by ±1 luma (gain).
- Own tile masks: winboardx wood-fill IoU 0.326 vs old V planks, 0.817 vs fixed planks; boarding-diff mask 0.352 vs old; clock dark ring bbox x 158..225, y 39..107 (centre 73.0) vs old y 41..109 (centre 75.0).
- Own projection of the four E5 GLB AABBs with camera pos (0, 21.95, -129.02), look (0, 6.20, 0), fov 36, 390x844: boxes match the log to 0.1 px; all in frame; six pair overlaps 0.0 px^2; distance 129.98 m; angle 6.96 deg down.
- Own render measurements: all 16 phone shots + `town-hall_front_x_r1_390x844.png` are 390x844; G9 rect [195,408,300,448] median 33.00, 64.1 % > 18, p10 17.00, p90 34.00; annotated crop confirms the rect sits on the rear roof plane and the chimney base / vent lie outside it; line-up day/night opened; probe log 16 SHOT lines with all obstruction entries "none"; E5 block embedded lines 48-81.
- Re-ran `git diff --check` and confirmed `docs/audits/town-hall-audit.md` is the only changed file in this docs PR.

Read: ledger, bar at `ed012caa`, prior audits (PR #326, #327, #329), `models/specs/town-hall.md`, `models/README.md`, `models/manifest.json`, `paint_atlas.py`, `layout.py`, `build_town_hall.py`, `probe-town-hall.py` / `.log`, `lineup.html`, `shoot_lineup.py` / `.log`, 18 phone shots, QA renders, atlas tiles, `models/town-hall/build/audit.log`.

Not run:

- `models/town-hall/build/audit_live.py`: no Blender in the cloud VM; committed `audit.log` reports 11/11 PASS, read as a log.
- `probe-town-hall.py` / `shoot_lineup.py`: need a live static server and Playwright; the committed logs were checked against files and reproduced by projection.
- Sheet WebP not re-downloaded; ledger targets used.
- Bar doc not changed; PR #325 not merged; PR #325's branch not touched. PR #329 stays open and is superseded by this pass.

## 10. Skills

- `create-game-assets`: asset contract, embedded atlas/style checks, provenance and file-scope checks.
- `gamedev-craft-visual-readability`: 390x844 silhouette, day/night read, value-band and roof-plane checks.
- `pstack-agent-direction`: goal first, measure before judging, adversarial checks, proof by running, root-cause notes, plain writing, decision log.

## 11. Decision log

### Standing sheet conflicts C1-C15

| ID | Ruling |
|---|---|
| C1 | Gate window wins: W 20.10 / D 14.40 inside 18.0-22.0 x 12.6-15.4 m. Wall fractions scale to body W 19.2 / D 9.70; person-scale sizes absolute. |
| C2 | Overall top gate 7.74-9.46 m; eave 5.60, ridge 8.70, pediment apex 8.80. |
| C3 | Pediment height 3.60 m (base 5.20 to apex 8.80); width target 11.9, model 11.5 inside tolerance. |
| C4 | Gable roof wins; 2 gable louvers, 1 vent, 1 chimney. |
| C5 | Front elevation wins: 3 front windows at x 7.44 / 5.00 / -7.03, all boarded; no 4th front window. |
| C6 | 10 windows: front 3 boarded, east 3 (outer 2 plain, middle boarded), west 2 plain, back 2 boarded; 6 boarded / 4 plain; 12 front/back planks + 2 east-middle X = 14. **Built pattern now true X on front R1, east E2, back B2; TH-32 closed.** |
| C7 | Back elevation: 2 boarded tall windows + green single door + lantern + downspout right corner. |
| C8 | Centred ridge at body depth midpoint; ridge axis 1.70 vs eave midpoint 1.675 (+0.025, OK). |
| C9 | Front elevation widths: pediment 11.9 scaled (model 11.5), entablature 12.2 scaled (model 11.5, inside 10%); porch depth 2.6 absolute. |
| C10 | Person-scale: steps 0.18 rise, door 2.4, 4 risers = 0.72, columns 3.60, entablature 0.70 at 4.60-5.30. |
| C11 | Old-only flat roof/4 vents, flagpole, belt course, sandbags, roof notice slab, 4th front window dropped; 29 old names kept/mapped (13 exact + 16 documented). |
| C12 | Ivy omitted; no dirty helpers; optional overgrowth absent (P3-3). |
| C13 | Clock numerals/ticks/10:10 allowed; notice papers blank; no other lettering. |
| C14 | Kiosk centre 8.10 (not 8.79): keeps roof flush at x 10.05, G11 origin x 0 and R01 mirror pairs; sheet delta -0.69 m inside 2x tolerance. |
| C15 | Roof attachments: 2 gable louvers, 1 vent, 1 chimney; antenna optional (P3-3). |

### New rulings this pass

- **R1 (TH-32 closed):** shipped atlas `ef4ea472…` and GLB `0d6588e1…`; 3 X tiles true X crossing at pane centre; current-code rerun pixel-exact; QA crop and front game shot show the X. P1-1 closed.
- **R2 (E5 under owner ruling):** "one camera and one distance for every named building" is applied as one fixed camera and one logged distance for the frame, with no per-building camera or distance. Equal camera-to-building distance is impossible in one 390 px frame: at 130 m the frame is about 39 m wide, and four buildings total about 71.5 m in width; the ruling allows small companions, which needs depth. Companions sit behind the town hall at camera-to-centre 248.9 (fire), 253.2 (storage), 352.0 m (library) vs 130.2 m (town hall). Every named building is fully in frame and unobstructed; all six box pairs are 0.0 px^2; the town hall is 213.8 px wide. E5 passes.
- **R3 (E5 lights):** day `sunDir [-40,78,-85]` sky `#dcc8a4`; night `sunDir [42,60,78]` sky `#0c1826`; matches the game sky. Closed.
- **R4 (E6):** `shoot_lineup.log` is the E5 record; probe log points at it and embeds it; fov 36; all fields present; 16 shots at 390x844; errors 0. Closed.
- **R5 (filenames):** 18 phone shots hyphen `town-hall_*_390x844.png`; probe files hyphen; QA support PNGs keep `town_hall_*` names (not phone shots). Closed.
- **R6 (G9 rect):** rect [195,408,300,448] sits on the rear roof plane; chimney base (x 150-190, y 396-436) and vent (x 211-236, y 382-406) are outside and named in the log; median 33.0 / 64.1 % > 18 passes the 2-band. Closed.
- **R7 (atlas regeneration):** 32 tiles differ vs `174a1cac`: 3 X tiles, Pediment clock, 28 tiles by ±1 luma from the global gain; current-code output matches pixels. Clock 3.50 mapping item from PR #329 P3-2 is closed for centre (6.55); bezel boundary stays P3-2.
- **R8 (GLB geometry):** only the embedded image bufferView differs vs `174a1cac`; all geometry bufferViews, accessors, meshes and nodes are identical, so prior geometry measurements stand.
- **R9 (score):** gates = 1 because G3 ink growth 0.0450 m is the 1-band edge (P3 only); spec, style, paint, form = 2; total 9/10; PASS (9-10 with zero must-fix).

### Waivers and skips

- No waivers on record. Optional skips: TH-19 antenna, TH-30 hose bracket, TH-35 overgrowth (P3-3). E1-E6 all pass at the bar Section 5.1/5.2 arms and the Section 5.3 line-up rule; no blocked evidence item remains.
