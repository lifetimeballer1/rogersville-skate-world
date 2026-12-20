# Town-hall audit (new bar) — final re-audit of PR #325

- **Audited:** PR #325, branch `model/town-hall-new-bar`, head `174a1cac3e49afb398d476b9899b12089f3de326`, base `feat/rogersville-skate-world` at `fec2f101a30084f20dbcd54c2b75ead6174026e1` (camera-arm bar merged). One model: `town-hall`.
- **Ledger:** `docs/audits/town-hall-ledger.md` at base (closed rulings 20 Dec 2026). **Bar:** `docs/building-audit-bar.md` at `fec2f101`, held unchanged.
- **PR state:** open, not merged. This audit PR is docs-only (1 file, stacked on `174a1cac`).
- **Sheet:** Drive `roger-town-hall-the-ledger-ref-sheet.webp` (797,596 B, 1792 x 1344, sha256 `d30db578…`), opened at full size; ledger §0 panel scale and TH-01..TH-35 targets used.
- **Prior record (merged, stands):** first audit FAIL 2/10 (PR #326, `f45c92c`); fix pass 1 re-audit FAIL 6/10 (PR #327, merge `89a45052`). Those docs are superseded by this final re-audit.
- **Method:** every model, atlas, render and log number below is my own measurement on head `174a1cac` unless marked worker/README. Unchanged bytes are re-measured and cited. Committed checks re-run on this head (Section 10).

## 1. Verdict

**FAIL — 6 / 10.** Hard gates 0. Must-fix: **3 P1**, 3 P2, 4 P3.

- **P1 model:** TH-32 X boards are still the old sideways V in the built atlas and GLB (`Win_Front_R1`, `Win_E2`, `Win_B2`). The pass-2 code fix is in `paint_atlas.py` line 377, but `town-hall-paint.png` was never regenerated: 32,695 B, sha256 `32635b34…`, byte-identical to `1aa24ea` and to the embedded GLB image. Tile wood-mask IoU **1.000 vs old code, 0.346 vs fixed code**. The spec and README claims that the X crosses at pane centre are false for the built model.
- **P1 evidence:** E5 line-up (`town_hall_{day,night}_lineup_390x844.png`) is an echelon, not one camera distance. Town hall 213.8 x 107.0 px passes 120 x 100; storage-units 114.3 x 32.3, library 67.6 x 30.4, fire-station 79.7 x 52.3 do not; storage's lower-left corner is clipped by the town-hall roof; the night sun lights the front, unlike game Night.
- **P1 evidence:** E6 probe log has no E5 shot record (line 3 points to an "E5 section below" that does not exist) and logs fov 40 where `lineup.html` uses fov 36. Bar Section 5.4 failure rule: missing probe field → gates part 0.
- **E1, E2, E3, E4 now pass** at the bar Section 5.2 arms: full front, full side/back walls, rear roof planes at both rear corners, clear SW 3/4, no prop hiding, 0 blocked target rays. Ridge cap 0.25 m is fixed (P2 closed). Probe files are now hyphen names.

**Bar conflict flagged for owner ruling (E5):** bar Section 5.1/5.3 requires the same camera distance for every named building and each named building >= 120 x 100 px in one 390 x 844 frame. This cannot be met with the named buildings: town hall is 20.16 m wide x 8.83 m tall (needs distance >= 32.3 m to fit 390 px wide), storage-units is 18.05 m wide x 4.63 m tall (needs <= 28.9 m to reach 100 px tall), and four buildings each >= 120 px wide need >= 480 px in a 390 px frame. The audit holds the bar as written (E5 fail). The fix is a satisfying line-up or an owner ruling in a docs PR on the bar rule.

## 2. Score table

| Part | Score | Reason |
|---|---:|---|
| gates | 0 / 2 | E1-E4 pass; E5 fails (echelon distances, 3 of 4 buildings under 120 x 100, storage clipped, night sun not game Night); E6 missing E5 camera/box fields and wrong fov. G1-G14 pass; G3 growth 0.0450 m is 1-band edge (P3). |
| spec | 1 / 2 | Counts, sizes and places pass (TH-01..TH-35, ridge cap 0.25 fixed, pediment 3.60, kiosk 8.10 and W2 +0.20 ruled). TH-32 X-board shape is wrong on 3 windows in the built model (P1); spec/README claim fixed while the atlas is old (P2). |
| style | 2 / 2 | Form language right (brick field, stone trim, gable with standing seams, portico, square clock gable); 3 flat value bands on every material tile; clean ordered hatch on dark only; zero dirty helpers; UV anisotropy median 1.000 / max 1.317. |
| paint | 2 / 2 | One embedded 1024 RGB atlas = loose PNG (32,695 B sha `32635b34…`); PIL L min 49 / max 210 / mean 104.633, 0 px < 44; roof tiles min 62, means 99.49-101.15, main 100.2; 106 tiles >= 3 colours; G9 night median 34.0 / 72.6% > 18; 6 blank sheets; no baked light. |
| form | 1 / 2 | Street day/night reads as a brick civic hall (pediment clock, 4 columns, gable, kiosk, door, windows); SW 3/4 clear and matches sheet 02 (portico, clock gable, left side); four sides finished in atlas + QA; E3 rear-right/rear-left clean, QA roof top clean. Line-up scale/tone does not sit together (P1-2). |

**Total: 6 / 10 — FAIL.** No partial pass.

### Region scores (5 checks x 2 pts)

| Region | Score | Summary |
|---|---:|---|
| Roof | 10 / 10 | Gable, 4 roof parts, 3 bands + hatch; ridge cap 0.25 fixed; 1 chimney, 1 vent, 2 louvers, pediment 3.60, clock 1.85 with numerals; G9 2-band; E3 both rear corners + QA roof clean. Clock art still on 3.50 mapping (-0.07 centre, bezel +0.19) is P3. |
| Doors | 10 / 10 | Front 2 x 1.18 x 2.40 leaves, 2x3 glazing each, 4-light transom, 2.90 x 3.30 surround, 4-riser 9.66 m stair, slab 0.72; back 1.80 x 2.40 door + 2.10 x 3.00 surround + 3-riser 2.50 x 0.90 stoop; both lanterns at ruled places; E1-close shows glazing, transom, surround, threshold and handles. |
| Walls | 9 / 10 | Brick/plinth/cornice/lintels/sills/dentils/plain windows/kiosk/downspout pass; TH-32 X boards sideways V on R1/E2/B2 (-1 check 3; counted once). Ink 0.0450 m is P3. |
| Ground | 10 / 10 | Base y 0, plinth all sides, no ground pad, all inside footprint, steps/stoop/kiosk grounded, origin centred, night street base line reads. |

Region total 39 / 40. Regions: 4 of 4 pass (no check 0).

## 3. What changed since the 6/10 audit

- GLB: 687,128 B, sha `68c8ff46f8e98094bc8381aed562414e12fc4f9c1bdc1ee336fa77e31620832d` (was `69d3b845…`). Geometry delta is the ridge cap only: verts y 8.63..8.77, z 1.325..1.575 = 0.25 m wide, centred on ridge z 1.45; `layout.py` `Ridge_Cap (20.10, 0.14, 0.25)`; spec updated. **P2 ridge cap closed.**
- Atlas: 32,695 B, sha `32635b34c14afd4392e3a9cb6dde608f03cb4c6e7a8b6c639b12183d634d2877`; **same bytes as `1aa24ea` and the prior audit**. The pass-2 `paint_atlas.py` edits (X boards line 377, clock 3.60 lines 251-254) are in the source but not in the PNG or embedded image. QA PNGs re-rendered in `4cb9064` were rendered from the old atlas (sideways V visible in `town-hall_x-boards-qa.png` and `town_hall_front_x_r1_390x844.png`).
- Evidence: 18 shots at 390x844 (16 game shots E1-E4 + 2 line-up), probe retaken at the bar Section 5.2 arms with no hide code, exit 0, 0 errors, 0 props hidden; probe files renamed to hyphen names. Filenames of the 18 PNGs are still underscore (P2, closed ruling).

## 4. PR file check

`git diff --stat fec2f101...174a1cac`: **51 files, 3,539 insertions / 2,064 deletions**. No `web/`, no `data/` (`building_overrides.json` and `MODEL_IDS` untouched). `renders/town-hall/`: 35 tracked files at head, 0 untracked; old non-arm extras removed (`street_close`, `*_wide`, `phone`); `lineup_day.png` / `lineup_night.png` (1600x900) and the QA renders remain as supporting extras. `git diff --check` clean; `git status` shows no new untracked files.

## 5. Hard gates (own measurement)

| # | Measured | 2-band target | Result |
|---|---|---|---|
| G1 | 2 materials: `mat_town-hall` (roughness 0.95, metallic 0, specular 0.2, doubleSided) + `ink`; 109 nodes = root `town-hall` + 106 part empties + 2 mesh nodes | exactly 2 | PASS |
| G2 | 2 meshes (`TownHall_Paint`, `TownHall_ink`), 2 primitives, 2 draws | 2 | PASS |
| G3 | ink `#2A1C14` (42,28,20); metallic 0, specular 0, roughness default 1.0, culling on, no `COLOR_0`; max growth 0.0450 m (build.log maxdisp=0.0450 clamped=998 grounded=103 dropped_inner=2377) | growth <= 0.035 (cap 0.045), 0 hull fail | PASS contract / 1-band edge — P3-1 |
| G4 | paint tris 4,324 | 3,000-5,500 | PASS |
| G5 | total tris 4,324 + 4,324 = 8,648 | <= 16,000 | PASS |
| G6 | 687,128 B; sha256 `68c8ff46…20832d`; plain GLB (`KHR_materials_specular` used only, no extensionsRequired) | < 1,228,800 B, plain | PASS |
| G7 | embedded 1024x1024 RGB 32,695 B identical to loose PNG (sha `32635b34…`); 106 tiles, 0 tiles < 3 unique colours; roof tiles min 62: Roof_Front 320x98 mean 100.04, Back_A 72x97 100.18, Back_B 74x97 100.86, Back_C 176x97 100.19, Ridge_Cap 320x12 99.49, Portico_Roof_W/E 80x148 101.15, Notice_Roof_W/E 64x30 100.18; Pediment 384x117 min 49 mean 165.73; ordered hatch on dark only; 0 dirty helpers | 3 bands every material tile; 0 broad tiles < 3 tones | PASS (atlas stale vs code — P1-1) |
| G8 | PIL L min 49, max 210, mean 104.633; 0 px < 44; Rec.709 min 48.10, mean 103.375 | min >= 44, mean 100.0-110.0 | PASS |
| G9 | roof tile min 62, means 99.49-101.15, main roof area-weighted 100.2; night roof plane rect (100,400)-(300,448) on `town_hall_night_roof_390x844.png`: median 34.0, 72.6% > 18, p10 13.0, p90 51.0 (Rec.601 33.76 / 80.3%); mask includes chimney base (rust share 89.9%) | tile min >= 60, mean >= 95; night median >= 22, >= 55% > 18 | PASS 2-band — P2-3 |
| G10 | no words/letters on any side or roof; clock XII/III/VI/IX + 12 ticks + 10:10; notice sheets blank | clock art only | PASS |
| G11 | paint bounds x -10.05..10.05, y 0..8.80, z -7.20..7.20 = 20.10 x 14.40 x 8.80 m; ink x ±10.08, y 0..8.83, z ±7.23; origin x/z 0, min y 0 | W 18.0-22.0, D 12.6-15.4, top 7.74-9.46, origin ±0.002 | PASS |
| G12 | `precheck_layout.py` PRECHECK_OK; 106 hull parts; no terrain/road/apron/grass; gaps <= 0.020; kiosk roof flush at x 10.05 | no geometry outside rect | PASS |
| G13 | front/back/east/west have brick, 0.55 plinth, cornice run + dentils, lintels/sills and ink; QA day renders finish all four; back unlit at Noon and left unlit at Noon are allowed page-lighting notes (lit sides in E2 night / E2 right day) | every side finished | PASS |
| G14 | 29 old names: 13 exact + 16 documented mapped in spec (all 29 present); manifest town-hall bytes 687,128; probe warnings `[]`, active anchor [2318,-2554], footprint [20,14], yaw 90 | all kept/mapped; manifest new | PASS |
| G15 | TH-01..TH-35 count/size/place pass; ridge cap 0.25 fixed; kiosk 8.10 and W2 +0.20 ruled; TH-32 X-board shape wrong on 3 windows | every must-have at count/size/place; conflicts resolved | PASS count/size/place; TH-32 shape P1 (P1-1) |

## 6. Evidence set E1-E6

| # | File(s) | Exists / size | Resolved camera / probe fields | Content measured | Result |
|---|---|---|---|---|---|
| E1 | `town_hall_{day,night}_street_390x844.png`, `town_hall_{day,night}_front_close_390x844.png` | yes, 4 x 390x844 | street pos (2281.99, -10.702, 2554.00) look (2318.00, -7.902, 2554.00), eye 1.60 m, 36.01 m, 4.45° up, Noon/Night; front_close pos (2308.30, -10.702, 2554.00) look (2314.85, -9.502, 2554.00), eye 1.60 m, 2.50 m off porch; obstruction none (20/20, 12/12) | street: full 20.1 m front edge-to-edge, HUD, night base line; close: 2x3 glazing per leaf, 4-light transom, surround, threshold, brass handles (dim at night) | **PASS** |
| E2 | `town_hall_{day,night}_{left,right,back}_390x844.png` | yes, 6 x 390x844 | left pos (2319.70, -10.702, 2528.88) look (2319.70, -9.502, 2544.40); right pos (2319.70, -10.702, 2579.12) look (2319.70, -9.502, 2563.60); back pos (2356.71, -10.702, 2554.00) look (2324.55, -9.502, 2554.00); eye 1.60 m; 15.52 m off side wall, 32.16 m off back; 4.42° / 4.42° / 2.14° up; obstructions none (20/20, 20/20, 25/25) | left night lit (2 plain windows, louver, plinth, cornice); left day unlit dark = allowed page-lighting note; right day lit full wall, corners visible, tree branches at right frame edge (x≈373..390, y≈350..430) over background only; back night lit (back door, 2 boarded windows, lantern, downspout), back day unlit note | **PASS** |
| E3 | `town_hall_{day,night}_roof_390x844.png`, `town_hall_{day,night}_roof_left_390x844.png` | yes, 4 x 390x844 | rear-right pos (2345.00, -0.902, 2581.00); rear-left pos (2345.00, -0.902, 2527.00); look (2318.00, -5.702, 2554.00); camera 11.40 m above ground, 38.19 m, 7.16° down, Noon/Night; obstructions none (18/18) | both rear corners: rear slope, ridge cap, chimney + cap, vent, gable ends, clean; front slope hidden by arm (allowed; QA roof render proves roof form); G9 mask rect on night_roof | **PASS** |
| E4 | `town_hall_{day,night}_34_390x844.png` | yes, 2 x 390x844 | pos (2283.90, -10.702, 2534.31) look (2318.00, -7.902, 2554.00), eye 1.60 m, 39.37 m, 4.07° up, 30° SW; obstructions none (32/32) | clear day/night, no tree: front, left side, portico, columns, clock gable, steps | **PASS** |
| E5 | `town_hall_{day,night}_lineup_390x844.png` | yes, 2 x 390x844 | `lineup.html` ECHELON (line 35): town-hall [0,0,0], storage-units [-21,0,85], library [-27,0,200], fire-station [33,0,175]; camera pos (0, 21.95, -129.02), look (0, 6.20, 0), fov **36** (line 20/136; shoot_lineup.py sets no fov), dist 129.98 m to town hall, pitch 6.96° down; companions at 215.1 / 330.1 / 305.8 m; probe log has **no** E5 record | pixel boxes day = night: town hall 213.8 x 107.0 (PASS), storage-units 114.3 x 32.3, library 67.6 x 30.4, fire-station 79.7 x 52.3 (worker README 114.2 x 32.4 / 67.6 x 30.5 / 79.7 x 52.3); storage lower-left clipped by town-hall roof (boxes overlap x 266..302, y 389..399; x 272..290 rows 397..401 = roof colour 189,89,44); night sunDir [-25,85,-70] lights the front, game Night [78,60,-42] lights back + left | **FAIL** — P1-2 |
| E6 | `probe-town-hall.py`, `probe-town-hall.log` | yes, hyphen names (fixed) | log 49 lines: GLB fetched 200, 687,128 B sha matches local; buildingOverrides active anchor [2318,-2554], yaw 90, footprint [20,14], clear [32,30], pad 1, old osm/way/454893077, collide true, modelSize [20.16, 8.83, 14.46]; warnings `[]`, inactive `[]`, removedBy hidden 0, colliders old kept, modelsInScene 52; modelSource `new:town-hall`; old model gone (meshes only TownHall_Paint / TownHall_ink); errors 0; 16 E1-E4 shot lines with pos, look, height, distance, angle, preset Noon/Night, weather, page camera, 390x844 and obstruction ray count; no hide code (only a docstring mention); HUD seen in all shots | **FAIL** — missing E5 camera/box fields (line 3 points to a missing "E5 section below"); logged fov 40 vs actual 36. Filenames of 18 PNGs underscore vs hyphen = P2 (closed ruling) | **FAIL** — P1-3 |

Opened by eye this turn: 18 phone shots (E1-E5 day/night), `town-hall_x-boards-qa.png`, `town-hall_front_x_r1_390x844.png`, QA `town_hall_{front,back,west_side,east_side,roof,three_quarter}.png`, atlas and tile crops, sheet WebP.

## 7. Sheet ledger TH-01..TH-35

Targets from ledger §2 (heights absolute metres; plan positions scale by wall fraction to body W 19.2 m, D 9.70 m; model z + 0.25 = axis z). Tolerances: size ±0.15 m or ±10% larger; place ±3% wall length (0.291 m side, 0.576 m front/back) or ±0.15 m larger; P1 outside 2x. Atlas bytes unchanged from the prior audit, so prior atlas-based measurements stand; GLB delta is the ridge cap only.

| ID | Ledger target | Model measured | Delta / status |
|---|---|---|---|
| TH-01 | Brick body 14.2x10.4; eave 5.6, ridge 8.8; overall 7.74-9.46 | 20.10 x 14.40 bounds; eave 5.60, ridge 8.70, top 8.80 | OK |
| TH-02 | Cornice 0.35 h x 0.45 d all sides; dentils 0.12 at 0.25 c/c | 4 runs 0.35 x 0.45 (F/B 19.2 m, E/W 9.7 m); dentils painted on cornice tiles | geometry OK; painted dentils ruled OK |
| TH-03 | Pediment 8.8 w x 3.60 h (base 5.20, apex 8.80); width scaled 11.9 | 11.5 w x 3.60 h x 0.20 thick; base 5.20, apex 8.80 | OK (width -0.40 inside tolerance) |
| TH-04 | Clock dia 1.85, centre y 6.55; Roman quarter numerals + ticks + 10:10 | nominal 1.85 (cream dial 1.89, outer bezel 2.04); centre y 6.48; XII / III / VI / IX, 12 ticks, 10:10 hands, brass hub | OK; centre -0.07, bezel +0.19 boundary — P3-2 (built atlas still divides by 3.50) |
| TH-05 | Entablature 9.0 w x 0.7 h at y 4.6-5.3 (width 12.2) | 11.5 x 0.70 x 2.60 at y 4.60-5.30 | width -0.7 inside 10% — OK |
| TH-06 | 4 columns, shaft 0.46, h 3.60, plinth 0.55, base y 0.72; x centres ±4.60/±1.83 | 4 columns ±4.80/±2.00, 0.50 dia, h 3.60, capitals 0.60x0.28, bases y 0.72 (brick pedestals 0.90x0.72) | OK |
| TH-07 | Portico floor 7.6 w x 0.6 h x 2.6 d (width 10.27), top 0.72 | `Porch_Slab` 10.27 x 0.72 x 2.60, top 0.72, z -6.00..-3.40 | OK |
| TH-08 | Front steps 7.4 w x 1.2 d, 4 risers 0.18, top 0.72 (width 9.66) | 9.66 w x 0.40 x 3 steps + slab = 4 risers, top 0.72, depth 1.20 | OK |
| TH-09 | Double door 2.4 w x 2.4 h, 2 leaves, 2x3 glazing each, lower recessed, brass, sill 0.72 | 2 leaves 1.18 x 2.40 (span 2.36), y 0.72-3.12, 2x3 glazing each, 2 recessed lower panels, brass handles | OK |
| TH-10 | Transom 2.2 w x 0.55 h, 4 lights | 2.20 x 0.55, 4 lights at y 3.12-3.67 | OK |
| TH-11 | Door surround/pilasters 2.9 w x 3.3 h | pilasters 0.25 x 3.30 + head 2.90 x 0.35, overall 2.90 x 3.30 y 0.72-4.02 | OK |
| TH-12 | Front lantern 0.35x0.55, bracket 0.5, centre (2.85, 3.49) | 0.35 x 0.55 at (2.85, 3.49), 0.50 gooseneck arm + drop at y 3.82 | OK |
| TH-13 | 3 front windows 1.6 x 2.7 incl trim, y 1.85-4.64, centres 7.44 / 5.00 / -7.03 | 3 at 7.44 / 5.00 / -7.03; body 1.45 x 2.39 y 2.00-4.39; trim 1.70/1.65 x 0.25/0.15 -> total 2.79 y 1.85-4.64 | size/place OK; R1 board shape P1 (TH-32) |
| TH-14 | Front lintels 1.7x0.25, sills 1.65x0.15, 3 pairs | 1.70 x 0.25 / 1.65 x 0.15, 3 pairs | OK |
| TH-15 | Ridge along width, rise ~3.2, overhang 0.45, ridge cap 0.25 w, eave 5.6 / ridge 8.6-8.8 | ridge length 20.1, rise 3.10, side overhang 0.45, cap 20.1 x 0.14 x 0.25, model z 1.325..1.575 centred ridge z 1.45 (axis 1.70); ridge axis 1.70 vs eave midpoint 1.675 | **OK** — cap 0.25 fixed (P2 closed); centring +0.025 OK |
| TH-16 | 2 gable louvers 0.9x1.1, 8 slats, centre y 7.0 (6.45-7.55), depth centre 5.2 from front | 2 louvers 0.90 x 1.10, 8 slats, y 6.45-7.55 centre 7.00; depth centre 5.10 from front wall | OK (-0.10) |
| TH-17 | 1 roof vent 0.8x0.8x1.0 at plan (-0.84, axis z 3.22) | 1 vent 0.80 x 0.80 x 1.00 at model (-0.84, 2.97) = axis 3.22, y 7.45-8.45 | OK |
| TH-18 | 1 chimney 0.75x0.75, 1.4 above roof, cap 0.95x0.95x0.12 top 8.6, at (-5.86, axis z 4.30) | 1 chimney 0.75 x 0.75 x 1.73 at model (-5.86, 4.05) = axis 4.30, y 6.75-8.48; cap 0.95 x 0.95 x 0.12 top 8.60 | OK |
| TH-19 | Optional TV antenna ~1.0x0.8 | absent | P3-3 optional |
| TH-20 | East 3 windows: outer pair plain, middle boarded; 1.45 x 2.7; outer centres z -1.31, +4.71 (axis) | E1 plain -0.45 axis, E2 boarded 2.23, E3 plain 4.91; body 1.40 x 2.39, total 2.79 y 1.85-4.64 | count/size/plain OK; E2 X-board shape P1 (TH-32) |
| TH-21 | West 2 plain windows 1.45 x 2.7 at z -1.31, +4.71 | W1 plain -0.45 axis, W2 plain 4.91 axis (4.66 model) = ruled +0.20 | +0.20 inside 0.291 tolerance — OK, ruling (b) |
| TH-22 | Side lintels 1.55x0.25, sills 1.50x0.15; 5 pairs | 1.55 x 0.25 / 1.50 x 0.15, 5 pairs | OK |
| TH-23 | Back 2 windows boarded, 1.6 x 2.7, centres x +5.68, -6.17; W1 3 diagonal, W2 2 X | B1 x 5.68 3 diagonal; B2 x -6.17 2 planks sideways V (not X); body 1.45 x 2.39 | size/place/count OK; B2 shape P1 (TH-32) |
| TH-24 | Back lintels 1.7x0.25, sills 1.65x0.15, 2 pairs | 1.70 x 0.25 / 1.65 x 0.15, 2 pairs | OK |
| TH-25 | Back door 1.8 x 2.4, green, recessed, brass, sill +0.54, centre x +0.46 | 1.80 x 2.40 at x 0, y 0.54-2.94, 2 recessed panels, brass | OK |
| TH-26 | Back surround/head trim 2.1 w x 3.0 h | pilasters 0.15 x 3.00 + head 2.10 x 0.30, overall 2.10 x 3.00 y 0.54-3.54 | OK |
| TH-27 | Back stoop 2.5 w x 0.9 d, 3 risers 0.18, top 0.54 | 2.50 x 0.90 (3 x 0.30 steps), 3 risers, top 0.54 | OK |
| TH-28 | Back lantern 0.35x0.55, mounted 2.4, centre x -2.03 | 0.35 x 0.55 at (-2.03, 2.40-2.95), 0.50 gooseneck arm + drop | OK |
| TH-29 | 1 back-right downspout dia 0.09, h 5.5, x -9.03, axis z 6.61, shoe + brackets | 1 run 0.09 dia x 5.50 at model (-9.03, 6.36) = axis 6.61, with hopper and shoe; no west run | OK |
| TH-30 | Optional back hose bracket 0.35x0.35, pipe 0.05 | absent | P3-3 optional |
| TH-31 | Stone plinth 0.5 h x 0.10 proud all sides | 0.55 h x 0.14-0.15 proud, 4 strips | OK |
| TH-32 | Boards on 6 windows (front 3, east middle, back 2), 4 plain (east outer 2, west 2); 12 front/back planks + 2 east-middle X = 14; W3/B2/E2 2 X | front L1 3 straight, L2 2 diagonal, **R1 sideways V**; east **E2 sideways V**; back B1 3 diagonal, **B2 sideways V**; E1/E3/W1/W2 plain; 14 planks; tile rects Win_Front_R1 (2,362)-(58,454), Win_E2 (526,351)-(582,443), Win_B2 (966,345)-(1022,437) 56x92 px; IoU 1.000 old / 0.346 fixed code | count/plain OK; **X shape wrong on 3 windows in built atlas/GLB — P1-1** |
| TH-33 | Kiosk 3.5x2.7x0.55, roof 3.9x0.9, board 2.8x1.6, 6 sheets 0.35x0.45 in 2x3, centre x 8.79 | roof 3.90 x 0.90 (x 6.15..10.05), board 2.80 x 1.60, 6 blank sheets 2x3, centre x 8.10, top 2.75, depth 0.90 | centre -0.69 vs sheet 8.79; ruled OK for origin/R01 |
| TH-34 | Base y 0, gap <= 0.020, inside footprint | paint y 0..8.80; precheck OK; all inside x ±10.05, z ±7.20 | OK |
| TH-35 | Optional sparse overgrowth <= 0.4 h, no ivy | absent | P3-3 optional |

## 8. Region tables (5 checks x 2 pts)

### Roof — 10 / 10

| Check | Score | Measured |
|---|---:|---|
| 1. Gable form, seams, ridge cap, cross-gable | 2 | Gable 20.1 x 10.55, rise 3.10, eave 5.60, ridge 8.70, 4 roof parts, standing seams; ridge cap 20.1 x 0.14 x 0.25 fixed (model z 1.325..1.575, centred z 1.45); cross-gable portico to apex 8.80 |
| 2. Roof attachments TH-16..19 | 2 | 1 chimney at axis (-5.86, 4.30), cap top 8.60; 1 vent at (-0.84, 3.22); 2 louvers 0.90x1.10, 8 slats, centre y 7.00; antenna optional absent (P3-3) |
| 3. Pediment and clock TH-03/04 | 2 | Base 5.20, apex 8.80, h 3.60; clock nominal 1.85 at y 6.48 (-0.07), numerals/ticks/10:10 present; built atlas clock still on 3.50 mapping (bezel +0.19 boundary) — P3-2 |
| 4. Roof finish G9 / G7 | 2 | Roof min 62; means 99.49-101.15, main 100.2; 3 bands + hatch on all roof tiles; G9 night median 34.0 / 72.6% > 18 (PIL L; Rec.601 33.76 / 80.3%); 0 dirty helpers |
| 5. Roof shot clean | 2 | No hole/z-fight; E3 rear-right and rear-left day/night show rear slope, ridge, chimney, vent, both gables, clean; QA roof top clean, both slopes, chimney cap reads cream square (not an artifact) |

### Doors — 10 / 10

| Check | Score | Measured |
|---|---:|---|
| 1. Front double door TH-09..11 | 2 | 2 x 1.18 x 2.40 leaves, 2x3 glazing each, 4-light transom 2.20x0.55, surround 2.90x3.30, sill 0.72, brass handles; E1-close confirms |
| 2. Portico floor + front steps TH-07/08 | 2 | Slab 10.27 x 0.72 x 2.60 top 0.72; columns 3.60 on 0.72 bases; entablature 11.5 x 0.70 x 2.60 at 4.60-5.30; steps 9.66 w, 3 x 0.40 + slab = 4 risers, depth 1.20 |
| 3. Side walls no side doors; 2 openings / 3 leaves | 2 | No side doors; front pair + back single |
| 4. Back single door/stoop TH-25..27 | 2 | Door 1.80x2.40, surround 2.10x3.00, stoop 2.50x0.90 3 risers top 0.54; E2 back night confirms |
| 5. Lamps and hardware TH-12/28/30 | 2 | Front 0.35x0.55 at (2.85,3.49); back 0.35x0.55 at x -2.03 y 2.40-2.95; 0.50 gooseneck arms + drops; optional hose bracket absent (P3-3) |

### Walls — 9 / 10

| Check | Score | Measured |
|---|---:|---|
| 1. Brick field, 3 value bands, clean joints, no ivy/belt, all sides | 2 | Running-bond brick tiles, 3 tones + mortar; no ivy/belt geometry; all four walls brick |
| 2. Stone trim TH-02/14/22/24/31 | 2 | Plinth 0.55; 4 cornice runs 0.35x0.45 with painted dentils; lintels 1.70/1.55 x 0.25; sills 1.65/1.50 x 0.15 |
| 3. Windows and gable louvers TH-04/13/16/20/21/23 | 1 | 10 windows body 1.45 x 2.39 (sides 1.40) at y 1.85-4.64 incl trim; 6 boarded / 4 plain; louvers y 7.00, 8 slats; front R1, east E2, back B2 boards form sideways V in built atlas, not X (P1-1) |
| 4. Attachments and ink TH-29/30/33 | 2 | Kiosk roof 3.90x0.90, board 2.80x1.60, 6 blank sheets, centre x 8.10; 1 downspout 5.50 h at axis z 6.61 + hopper/shoe; UV median 1.000 / max 1.317; ink growth 0.0450 m (P3-1); hose bracket optional absent (P3-3) |
| 5. Lettering, paint, finish | 2 | No lettering; clock numerals allowed; 6 blank sheets; atlas mean 104.633; four sides finished in atlas + QA day renders; TH-32 counted under check 3 only |

### Ground — 10 / 10

| Check | Score | Measured |
|---|---:|---|
| 1. Base contact y 0, no floating, plinth all sides | 2 | min y 0 (paint); plinth 4 sides; precheck gaps <= 0.020 |
| 2. No baked ground pad; geometry inside rect | 2 | No terrain/road/apron/grass; paint x ±10.05, z ±7.20; kiosk roof flush at 10.05; steps/stoop inside |
| 3. Steps and thresholds TH-08/27/33 | 2 | Front 9.66 x 1.20, 4 risers top 0.72; back 2.50 x 0.90, 3 risers top 0.54; kiosk posts grounded against plinth |
| 4. Footprint and origin G11 | 2 | 20.10 x 14.40 x 8.80 in windows; origin x/z 0, min y 0; ink inside gate |
| 5. Night street shot base line | 2 | E1 night street full front reads at 36 m; base/plinth/steps visible, no ink blob; G9 night median 34.0 |

## 9. Must-fix list

### P1 — hard gate fail, missing must-have, wrong count/shape, or off place > 2x tolerance

1. **[walls/paint TH-32] X-board pattern wrong on 3 windows in the built atlas and GLB:** `Win_Front_R1`, `Win_E2`, `Win_B2` (the `winboardx` tile) still draw the old sideways V. Tile rects: `Win_Front_R1` (2,362)-(58,454), `Win_E2` (526,351)-(582,443), `Win_B2` (966,345)-(1022,437); 56x92 px each. Committed `models/town-hall/town-hall-paint.png` is 32,695 B, sha256 `32635b34…`, byte-identical to `1aa24ea` and to the embedded GLB image. Tile wood mask: IoU **1.000** vs old planks `[(-0.06,0.14,1.06,0.62),(-0.06,0.14,1.06,-0.30)]`, IoU **0.346** vs the fixed code at `paint_atlas.py` line 377 `[(-0.06,0.10,1.06,0.64),(-0.06,0.74,1.06,-0.64)]`. QA `town-hall_x-boards-qa.png` and `town_hall_front_x_r1_390x844.png` show the sideways V; QA east render shows it on E2. Ledger TH-32: 2 X planks crossing at pane centre on all three. **Fix:** run `python3 models/town-hall/build/paint_atlas.py` with the current line 377 so `town-hall-paint.png` is overwritten (verify the sha changes), then rebuild/export the GLB (`build_town_hall.py` line 181 loads the existing PNG, which is why the old atlas was packed again), re-render `town-hall_x-boards-qa.png` and `town_hall_front_x_r1_390x844.png`, and re-check G7 (106 tiles >= 3 tones; roof min >= 60, mean >= 95), G8 (min >= 44, mean 100.0-110.0) and G9 night (median >= 22, >= 55% > 18). The clock art (P3-2) and the old atlas text (P2-2) fix in the same rebuild.
2. **[gates/E5] Line-up fails same-distance, size gate and night preset:** `renders/town-hall/lineup.html` ECHELON (line 35) puts town-hall at z 0, storage-units [-21, 85], fire-station [33, 175], library [-27, 200]; camera pos (0, 21.95, -129.02), look (0, 6.20, 0), fov 36, 129.98 m to town hall. Companion distances 215.1 / 330.1 / 305.8 m. Pixel boxes (day = night): town hall 213.8 x 107.0 (pass), storage-units 114.3 x 32.3, library 67.6 x 30.4, fire-station 79.7 x 52.3 — **three of four are under the 120 x 100 gate**; storage's lower-left corner is clipped by the town-hall roof (boxes overlap x 266..302, y 389..399; x 272..290 rows 397..401 are roof colour 189,89,44). Night `sunDir [-25,85,-70]` lights the front (front = -Z); game Night `sun [78,60,-42]` leaves the front unlit and lights the back and left. Bar Section 5.1/5.3: same camera distance for every named building, each >= 120 x 100 px, fully in frame and unobstructed, day and night; Section 5: standalone viewers use the game lights and presets. **Fix:** one camera distance for all four named buildings, each unobstructed and >= 120 x 100 px, with game-relative lights (day ≈ [-40,78,-85]; night ≈ [42,60,78] for this scene's front = -Z; sky 0x0c1826) — or get an owner ruling in a docs PR on the line-up rule first, because the bar as written cannot be met in one 390 x 844 frame at one distance: town hall 20.16 m wide needs >= 32.3 m to fit 390 px, storage 4.63 m tall needs <= 28.9 m to reach 100 px, and four buildings each >= 120 px wide need >= 480 px.
3. **[gates/E6] Probe log has no E5 shot record and logs the wrong fov:** `renders/town-hall/probe-town-hall.log` line 3 says "pos = look + dir*dist (dist in shoot_lineup output), fov 40; boxes and camera recorded in the E5 section below"; the 49-line log has no E5 section. Missing: E5 pos, look, camera height, horizontal distance, angle down, preset, and the four pixel boxes (day and night) — they exist only in README prose. Logged fov 40 is wrong: `lineup.html` camera fov is 36, and a fov 36 projection reproduces the worker boxes (213.8 x 107.0 / 114.3 x 32.3 / 67.6 x 30.4 / 79.7 x 52.3). Bar Section 5.4 requires pos/look/height/distance/angle/preset for every shot; a missing probe field makes gates part 0. **Fix:** add an E5 block to the probe log (or a committed `renders/town-hall/shoot_lineup.log` that the probe log references) after P1-2: camera pos (0.00, 21.95, -129.02), look (0.00, 6.20, 0.00), camera height 21.95 m above ground, horizontal distance 129.98 m, angle 6.96° down, fov 36, preset Noon and Night, weather, and the measured pixel boxes for all four buildings, day and night.

### P2 — must fix; exact deltas

1. **[evidence] Shot filenames:** 18 E1-E5 PNGs are `town_hall_*_390x844.png` (underscore) instead of the canonical hyphen names `town-hall_*_390x844.png` (closed ruling: P2, content resolves to the right shot). The two probe files are already hyphen. Fix: rename the 18 shots and all references (probe log, README, shoot_lineup.py, ledger).
2. **[spec/docs] False "fixed" claims on TH-32:** `models/specs/town-hall.md` (header, front/rear elevation rows, `TownHall_Win_Front_R1` / `Win_E2` / `Win_B2` part rows, region text) and `models/README.md` "Fix pass 2" say the X boards cross at pane centre and the rebuilt GLB has them; the built atlas/GLB are the old sideways V (IoU 1.000 old / 0.346 new). Fix: make the claim true with the P1-1 rebuild; also correct README Fix pass 3 "probe log kept from pass 1" (the log is from head `174a1cac`) and `shoot_lineup.py` docstring "all three buildings" (there are four).
3. **[evidence/G9] Probe log mask note is false:** `probe-town-hall.log` says the night roof mask rect contains "no chimney/vent", but rect (100,400)-(300,448) includes the brick chimney base (about x 150..185, y 395..435; rust share 89.9% of the rect). The measured median 34.0 / 72.6% > 18 still passes the 2-band (gate 22 / 55%). Fix: exclude the chimney from the rect, re-log the roof-only median (must stay >= 22 / >= 55% > 18), or name the chimney in the log and in README.

### P3 — polish / optional

1. **[ink] G3 1-band edge:** max growth 0.0450 m (clamped; 998 clamped, 103 grounded, 2,377 inner dropped); target <= 0.035 m (0.030). Hard cap 0.045 passed.
2. **[roof] Clock art still on 3.50 mapping in the built atlas:** pediment tile (610,132)-(994,249), 384x117 px; dark ring bbox y 41..109 centre y 75.0 = model y 6.48 vs 6.55 (-0.07); outer bezel 2.04 vs 1.85 (+0.19 boundary). `paint_atlas.py` lines 251-254 already divide by 3.60; rebuilds with P1-1.
3. **[ledger] Optional rows absent:** TH-19 TV antenna, TH-30 back hose bracket, TH-35 sparse overgrowth. No waiver needed.
4. **[renders] Supporting extras / stale comments:** tracked 1600x900 `lineup_day.png` / `lineup_night.png`, `town_hall_{front,back,west_side,east_side,roof,three_quarter,three_quarter_east}.png`, `town-hall_x-boards-qa.png`, `town-hall_front_x_r1_390x844.png` are supporting QA, not gate evidence; `render_shots.py` comment says old 19.8 x 13.9 x 8.6 m; QA renders use custom sun/night exposure 0.4.
5. **[E2] Tree branches at the right frame edge:** right day shot has branches at x≈373..390, y≈350..430 over background beyond the wall corner; full wall in frame, ray test 20/20 clear, no obstruction entry required. Name the branch in the log for clarity only.

## 10. Run / read / not run

Ran in the cloud workspace on head `174a1cac`:

- `git log` / `git diff --stat fec2f101...174a1cac` (51 files, 3,539 / 2,064), `git diff --check` clean; no `web/` or `data/` files; 35 tracked files in `renders/town-hall/`.
- `python3 models/town-hall/build/precheck_layout.py`: PRECHECK_OK.
- `python3 tools/check_model_spec.py models/specs/town-hall.md`: PASS 1/1.
- `PYTHONPATH=.game-cleanup/src python3 tools/verify_rebuild.py`: 10 PASS, 0 FAIL, 4 WARN, exit 0.
- Own GLB/atlas measurements: 687,128 B sha `68c8ff46…20832d`; 109 nodes; 2 meshes / 2 materials / 2 prims; paint 4,324 + ink 4,324 = 8,648 tris; material factors; plain GLB (`KHR_materials_specular` only); embedded image 32,695 B sha `32635b34…` = loose PNG and = `1aa24ea` PNG; PIL L 49/210/104.633, 0 px < 44; 106 tiles >= 3 colours, roof min 62, means 99.49-101.15; bounds; ink bounds; ridge cap verts y 8.63..8.77, z 1.325..1.575.
- Own tile masks: winboardx wood mask from the atlas vs old and fixed code (IoU 1.000 / 0.346); clock ring bbox 41..109 (centre 75.0) vs fixed-code 39..107 (73.0).
- Own render measurements: G9 night rect (100,400)-(300,448) median 34.0 / 72.6% > 18; E5 line-up projection (fov 36) and box overlap; pixel sample rows 397..401 showing roof colour inside storage box; shot sizes (all 390x844) and presets.
- Re-ran `git diff --check` and confirmed `docs/audits/town-hall-audit.md` is the only changed file in this docs PR.

Read: sheet WebP (797,596 B, 1792x1344), ledger, bar at `fec2f101`, prior audit, `models/specs/town-hall.md`, `models/README.md`, `paint_atlas.py`, `layout.py`, `build_town_hall.py`, `probe-town-hall.py` / `.log`, `lineup.html`, `shoot_lineup.py`, 18 phone shots, QA renders, atlas/tile crops.

Not run:

- `models/town-hall/build/audit_live.py`: no Blender in the cloud VM; committed `audit.log` reports 11/11 PASS, read as a log.
- `probe-town-hall.py` / `shoot_lineup.py`: need a live static server and Playwright; the committed log and README numbers were checked against files and reproduced by projection.
- Bar doc not changed; PR #325 not merged; PR #325's branch not touched.

## 11. Skills

- `create-game-assets`: asset contract, embedded atlas/style checks, provenance and file-scope checks.
- `gamedev-craft-visual-readability`: 390x844 silhouette, day/night read, value-band and roof-plane checks.
- `pstack-agent-direction`: goal first, measure before judging, adversarial checks, proof by running, root-cause notes, plain writing, decision log.

## 12. Decision log

### Standing sheet conflicts C1-C15 (prior rulings, updated where noted)

| ID | Ruling |
|---|---|
| C1 | Gate window wins: W 20.10 / D 14.40 inside 18.0-22.0 x 12.6-15.4 m. Wall fractions scale to body W 19.2 / D 9.70; person-scale sizes absolute. |
| C2 | Overall top gate 7.74-9.46 m; eave 5.60, ridge 8.70, pediment apex 8.80. |
| C3 | Pediment height 3.60 m (base 5.20 to apex 8.80); width target 11.9, model 11.5 inside tolerance. |
| C4 | Gable roof wins; 2 gable louvers, 1 vent, 1 chimney. |
| C5 | Front elevation wins: 3 front windows at x 7.44 / 5.00 / -7.03, all boarded; no 4th front window. |
| C6 | 10 windows: front 3 boarded, east 3 (outer 2 plain, middle boarded), west 2 plain, back 2 boarded; 6 boarded / 4 plain; 12 front/back planks + 2 east-middle X = 14. **Built pattern: X wrong on 3 (TH-32, P1-1).** |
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

- **R1 (TH-32 root cause):** `paint_atlas.py` line 377 was fixed in `4cb9064`, but the PNG was never regenerated (byte-identical to `1aa24ea`; `build_town_hall.py` line 181 loads the existing PNG). The built model keeps the old V tile. Model P1 stays; rebuild with `paint_atlas.py` then `build_town_hall.py`.
- **R2 (E5 bar conflict):** bar Section 5.1/5.3 as written (same distance for every named building, each >= 120 x 100 px in one 390 x 844 frame) cannot be met with town hall (20.16 m wide) and storage-units (4.63 m tall) plus four named buildings. E5 fails; the owner must rule on the line-up rule in a docs PR, or the worker must produce a line-up that satisfies it.
- **R3 (E5 night preset):** `lineup.html` night sunDir [-25,85,-70] lights the front; game Night sun [78,60,-42] lights back and left, front unlit. A standalone viewer must use the game lights (bar Section 5). Game-relative vector in the front=-Z scene is about [42,60,78]; sky 0x0c1826.
- **R4 (E6 log):** E5 shot fields are missing from `probe-town-hall.log` (line 3 points to a missing "E5 section"); fov is logged 40 but the camera is 36. Gates 0.
- **R5 (filenames):** probe files hyphen (fixed); 18 PNGs underscore vs hyphen = P2 (closed ruling).
- **R6 (E2 branches):** branches at the right frame edge do not block wall targets (20/20 rays clear, full wall in frame); no obstruction entry required; P3-5 note.
- **R7 (G9 rect):** rect (100,400)-(300,448) includes the chimney base (89.9% rust); median 34.0 / 72.6% > 18 passes 2-band; tighten rect and correct the log note (P2-3).
- **R8 (ridge cap):** TH-15 closed; cap 0.25 m, centred on ridge z 1.45.

### Waivers and skips

- No waivers on record. Optional skips: TH-19 antenna, TH-30 hose bracket, TH-35 overgrowth (P3-3). No blocked evidence items remain: E1-E4 pass at the bar Section 5.1/5.2 arms; frozen dressing is shown in frame and logged per the option 2 ruling.
