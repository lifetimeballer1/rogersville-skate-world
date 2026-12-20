# country-church audit — PR #333 (new building bar)

## 1. Goal and scope

- **Audit target:** PR #333, branch `model/country-church-new-bar`, head `c8e21cb9`, base `62177cc9` (the base with the town-hall merge and `docs/building-audit-bar.md`). PR not merged. One building only: `country-church`.
- **Bar:** `docs/building-audit-bar.md` at base `62177cc9`, read as written for the town hall. Old 8 = new 5. PASS = 9-10 with zero must-fix. Regions in order: roof, doors, walls, ground. Five parts x 2 points. Hard gates G1-G15, evidence E1-E6.
- **Master reference (owner ruling):** `roger-church-variants-ref-sheet.webp` (Drive id `13Q4UxzGfYb4XaaIVlwf9QgYNfpXwDknW`, 2288 x 1088, 883,794 B), **LEFT white clapboard variant only**: grey standing-seam gable roof, steeple on the ridge, 4 pointed windows on the +X long wall with the front one boarded, blue-grey double door, notice board. The middle brick and right flat-roof variants are alternatives and are not required. `roger-church-interior-ref-sheet.webp` is allowed only for the stained-glass face pattern seen from outside; no interior, pews or floor plan are required. `roger-church-first-light-chapel-ref-sheet.webp` is a different building and is ignored.
- **What ran:** own GLB/atlas parse and sha256 compare; PIL L histogram; all 64 tile histograms; own E5 projection (numpy, 4 GLBs + camera from `lineup.html`); own night-roof rect measurement on the shot; `tools/check_model_spec.py` PASS 1/1; `models/country-church/build/precheck_layout.py` PRECHECK_OK; `tools/verify_rebuild.py` 10 PASS / 0 FAIL / 4 WARN; own review by eye of the QA crops, all 18 phone shots, the atlas and both line-ups; git diff checks (no `web/`, no `data/`).
- **Files read:** `models/specs/country-church.md`, `models/country-church/build/{layout.py,paint_atlas.py,audit.log,build.log,audit_live.py}`, `renders/country-church/{probe-country-church.py,probe-country-church.log,shoot_lineup.py,shoot_lineup.log,lineup.html,render_shots.py}`, `models/README.md` row and rebuild note, `models/manifest.json` entry, PR #333 body.

## 2. Verdict

**FAIL — 4 / 10.**

- Part scores: **gates 0, spec 0, style 2, paint 1, form 1**.
- Region scores: **roof 7 / 10, doors 9 / 10, walls 8 / 10, ground 10 / 10**.
- Must-fix: **2 P1 + 4 P2**, plus 9 P3.
- Why FAIL: the evidence set fails. The probe reuses the town-hall worked camera set (Section 5.2 values) instead of resolving Section 5.1 arms for this building, so the two E2 side shots crop the wall, and the E6 log records wrong resolved parameters. G15 fails on the steeple spire (off the sheet by more than 2x tolerance). Part 0 in gates and spec; no PASS.

### 2.1 Score table

| Part | Score | Reason |
|---|---|---|
| gates | 0 / 2 | E2 left/right shots do not show the full wall (frame 13.4 m vs wall 15.4 m; a +X window is cut at the frame edge). E6 params wrong (W/D swapped, Lf=Lp=8.12, Lw=Lb=10.95, R4=32.16 hard-coded). E3 camera 11.40 m high vs H+2.60 = 14.63 m. E1-close 1.31 m off the steps vs 2.50 m. Root cause: arm constants copied from the town-hall probe. G1, G2, G4-G14 pass; G3 growth 0.0450 m is the 1-band edge. |
| spec | 0 / 2 | Every must-have feature is present with the right count (11 pointed windows, 2 boarded; double door 0.98 x 2.40 per leaf; 3-riser stair 3.0 m; notice board 1.90 x 1.15; bounds 15.000 / 21.000 / 12.000 exact). But the steeple spire is off the sheet by more than 2x tolerance (P1-1), the roof pitch is off (P2-4) and the notice board blocks a front window (P2-3). Zero P1/P2 is not met. |
| style | 2 / 2 | Sheet form language: clapboard walls, standing-seam gable roof, louvered belfry steeple, pointed-arch windows, blue-grey door, notice board, kudzu. Every tile has 3 flat bands + clean ordered hatch on the dark band only; zero dirty helpers on any tile; UV anisotropy median 1.020, max 1.505 (max on faces >= 0.5 m2: 1.261). |
| paint | 1 / 2 | Atlas craft passes: one 1024 RGB atlas, 22,517 B, sha `a89b5408...`, byte-identical to the GLB image; PIL L min 50 / max 205 / mean 104.523 (0 px < 44); 64/64 tiles >= 3 colours; roof tiles min 71, means 119.7-121.7; night roof median 43.0, 97.2 % > 18. But the palette does not read as the white sheet: the wall tile is 43.8 % light (203,195,174) and 52.1 % mid (129,123,108), and the Col dark step (0.56,0.46,0.38, `build_country_church.py:42`) turns the white wall to (114,90,66) brown on the -X and back faces (QA east side and QA back wall read (90,70,50) / (55,42,29)). |
| form | 1 / 2 | Reads as a country church at one glance by day; windows, door and stair read; night roof read holds (G9 2-band); E5 line-up verified. Not 2: the 3/4 landmark read is weak (squat spire 0.62 m, low roof pitch 0.54) and the -X side and back read brown, not white clapboard. |

## 3. Hard gates (G1-G15)

| # | Measured | Band | Result |
|---|---|---|---|
| G1 | materials 2: `ink`, `mat_country-church` (GLB JSON) | exactly 2 | PASS |
| G2 | 2 meshes, 1 primitive each = 2 draws (`CountryChurch_ink`, `CountryChurch_Paint`) | 2 | PASS |
| G3 | ink baseColorFactor (0.023153, 0.011612, 0.006995) = sRGB (42,28,20); metallic 0; roughness default 1.0; specular 0; culling on (no `doubleSided`); ink mesh has no `COLOR_0`; hull manifest 64/64, 0 violations; growth max 0.0450 m (clamp 647, grounded 83, dropped 2390, `build.log`) | growth <= 0.035 (cap 0.045) | PASS contract / **1-band edge, P3-3** |
| G4 | paint tris 4,566 | 3,000-5,500 | PASS |
| G5 | total tris 9,132 (4,566 + 4,566) | <= 16,000 | PASS |
| G6 | GLB 703,876 B (687.4 KB), glTF 2.0, extensionsUsed only `KHR_materials_specular`, no Draco/meshopt | < 1,228,800 B | PASS |
| G7 | 1024 x 1024 RGB PNG 22,517 B sha `a89b5408ab121c2d56fca339b4a127bb613b205fb246b0c9d403599c2702ba9f`; embedded image 22,517 B sha `a89b5408...` **byte-identical to the committed PNG**; 64/64 tiles >= 3 colours (4 each); hatch on dark band only; no dirty helpers | one 1024 atlas, identical; 0 broad tiles < 3 tones | PASS |
| G8 | PIL L min 50, max 205, mean 104.523, 0 px < 44; Rec.709 49.04 / 204.67 / 104.76 | min >= 44, mean 100-110 | PASS |
| G9 | roof tiles min 71: Roof_L/R 71 / 120.0, Ridge_Cap 71 / 119.7, Steeple_Spire 71 / 121.7, Sign_Roof_F/B 71 / 120.3; main area-weighted mean 120.0. Night roof-plane rect [150,367,244,388] on `country-church_night_roof_390x844.png`: own measure median 43.0, 97.2 % > 18, p10 26.0 | tile min >= 60, mean >= 95; night median >= 22, >= 55 % > 18 | PASS |
| G10 | no letter or digit on any side, roof or atlas; notice sheet blank | sign art only (none) | PASS |
| G11 | paint bounds x -7.50..7.50, y 0.00..12.00, z -10.50..10.50 = 15.000 x 21.000 x 12.000 exact; origin centre (0,6,0); min y 0; old model 15 x 22 x 12 (+-10 % window) | inside window, centred | PASS |
| G12 | GLB = building parts only; kudzu inside the rect (Kudzu_Front x 4.9..7.5 z -8.3..-5.5; Kudzu_Rear x -7.5..-4.9 z 8.2..10.5); thinnest hull 0.10 m >= 0.064; audit R04 64/64 connected, 0 floating | no ground outside rect | PASS |
| G13 | four sides finished in atlas + QA renders (front, back, west, east, roof, 3/4 x2, night): clapboard, plinth, sills, ink, openings on all four sides. QA east side and back read brown (P2-2 paint), not bare | no bare side | PASS |
| G14 | `models/manifest.json` bytes 703876 = GLB; `buildingOverrides.report()` entry active, warnings []; all 28 old node names covered by the mapping table in the spec | names + manifest | PASS |
| G15 | ledger CC-01..CC-20 (Section 5): CC-07 spire off > 2x tolerance (P1-1), CC-02 roof pitch (P2-4), CC-16 notice board blocks front-right window (P2-3) | all rows at count/size/place | **FAIL** |

## 4. Evidence (E1-E6)

| Shot | File exists | Measured camera (own check) | Required (Section 5.1) | Result |
|---|---|---|---|---|
| E1 street | `country-church_{day,night}_street_390x844.png`, 390x844, real probe, HUD visible, front fully in frame, night base line reads (wall L 12-23 vs ground L 50-55) | pos [2463.34, -7.63, 2429.48] = 40.28 m from C | Lf + 1.60 W = 8.04 + 24.11 = 32.15 m from C | arm off (8.1 m far); target shown |
| E1-close | `country-church_{day,night}_front_close_390x844.png`, door, panes, surround, threshold shown | 10.61 m from C = 1.31 m off the frontmost step plane (z -9.30); log claims 2.50 m off steps | Lp + 2.50 = 9.30 + 2.50 = 11.80 m from C | **arm off** (1.19 m too close); target shown |
| E2 left (+X wall) | `country-church_day_left_390x844.png`: front-most +X window cut at the frame edge; `night_left` crops the wall both sides | 26.47 m from C = 21.47 m off the +X wall plane; frame at wall 13.4 m | Ww/2 + 1.60 Dw = 5.0 + 24.64 = 29.64 m from Wc = 24.64 m off wall; frame 15.4 m (nave 16.0 m) | **FAIL: full wall not shown** |
| E2 right (-X wall) | `country-church_day_right_390x844.png`: wall runs off both frame edges | 26.47 m from C = 21.47 m off the -X wall plane | 24.64 m off wall, frame 15.4 m | **FAIL: full wall not shown** |
| E2 back | `country-church_{day,night}_back_390x844.png`: full back wall in frame (unlit at Noon per G13 note) | 40.28 m from C = 31.78 m off back wall | Lb + 1.60 W = 8.5 + 24.11 = 32.61 m from C = 24.11 m off wall | arm off (farther); target shown |
| E3 roof | `country-church_{day,night}_roof_390x844.png` + `_roof_left_`; roof planes, ridge, steeple, sign roof in frame; G9 rect valid | camera y = 11.40 m above ground, 38.18 m horizontal (27/27 m), look 5.1 m | y = H + 2.60 = 14.63 m; R3 = 1.90 W = 28.63 m (W 15.07) or 40.01 m (D 21.06); look g + 0.75 H = 9.02 m | **arm off** (3.2 m below required height; below steeple top 12.0) |
| E4 3/4 | `country-church_{day,night}_34_390x844.png`: front + +X side in frame | 39.37 m at 30 deg off front; logged R4 = 32.16 | R4 = 1.60 (W cos30 + D sin30) = 1.60 (13.05 + 10.53) = 37.73 m | arm off 1.6 m; R4 field wrong |
| E5 line-up | `country-church_lineup_{day,night}_390x844.png` + `shoot_lineup.log`; day/night, weather clear, box log complete | own projection (4 GLB bounds, cam (0,23,-132), look (0,6.4,0), fov 36, dist 133.04): church [114.7, 359.3, 275.3, 502.7] 160.5 x 143.4 px; storage 95.7 x 26.6; library 60.9 x 28.0; fire 95.4 x 63.8; all 6 overlaps 0.0 px2; all in frame; target >= 120 px wide | owner ruling (Section 5.3): fixed camera, all named buildings in frame, no overlap, target >= 120 px wide, boxes logged, lights match sky (day [-40,78,-85], night [42,60,78], sky 0x0c1826) | PASS (same one-camera reading as town hall R2; companions behind at 252-357 m) |
| E6 probe | 16 SHOT lines + embedded E5 record; real `/index.html` 390x844, no prop hiding (grep), fetched GLB 703,876 B sha `1b66fd7e...` = local, errors 0, report no warning, `modelSource new:country-church`, obstruction entries all none | logged params: W 21.90, D 16.24, Ww 10.0, Dw 15.4, Lf 8.12, Lp 8.12, Lw 10.95, Lb 10.95, R4 32.16, R3 41.61 | true values: W 15.07 (front width), D 21.06 (depth), Ww 10.0, Dw 15.4, Lf 8.04 (roof eave plane), Lp 9.30 (step plane; 10.50 sign roof), Lw 7.5, Lb 8.5, R4 37.73 | **FAIL: fields wrong (W/D swapped, Lp/Lw/Lb/R4 wrong)** |

- **Root cause of the evidence failure:** `renders/country-church/probe-country-church.py` is the town-hall probe with the town-hall Section 5.2 arm set left in it: docstring lines 30-33 (`C=(2318,-12.302,2554), ... W=20.10, D=14.40, Ww=19.20, Dw=9.70, ... Lf=3.85, Lp=7.20, Lw=3.15, Lb=6.55`), line 474-475 (W = extent along the front axis = 21.90, D = side extent = 16.24 — swapped for this building), line 479 (`Lf, Lp, Lw, Lb = D/2, D/2, W/2, W/2`), line 480 (`R4 = 32.16`), line 493 (`rf, rb, rw = D/2 + 32.16, D/2 + 32.16, W/2 + 15.52`), lines 505-510 (`27.0, 27.0, 11.40`, look 5.1; `34.1, 19.69`). The log repeats them: `probe-country-church.log` line 12 (`"arms": "Section 5.2 arms ..."`), line 21 (left "15.52 m off left bounds"), line 25 (right), line 17 (front-close "2.50 m off frontmost bounds (steps)" — actually 1.31 m off the steps).
- **Claim check (worker claims vs own measurement):** 64 hull parts, 4,566 + 4,566 = 9,132 tris, 2 materials / 2 draws, 1024 atlas — confirmed. Atlas 22,517 B sha `a89b5408...`, PIL L 50 / 205 / 104.523, roof tiles min 71 (claim 70) — confirmed. GLB 703,876 B sha `1b66fd7e...` — confirmed; **embedded image is byte-identical to the committed PNG (sha `a89b5408...`, 22,517 B)**. Ink class 0.030, growth 0.0450, clamp 12.030 — confirmed (`build.log`, ink max y 12.026). Nave x +-5.0 z -7.5..8.5, wall top 5.60, ridge 8.60, steeple top 12.00 at z -5.8, 11 pointed windows, door 0.98 x 2.40 per leaf, 3-riser stair, notice board 1.90 x 1.15, bounds 15.000 / 21.000 / 12.000 — confirmed. E6 16 shots + lineup, no prop hiding, rays clear, G9 43.0 / 97.2 % — confirmed. E5 camera and boxes — confirmed by own projection (160.5 x 143.4 vs 160.6 x 143.4). "Section 5.1 arms resolved from this placement row" — **not true**: hard-coded town-hall values (Section 4 above).

## 5. Sheet ledger (CC-01..CC-20)

Sheet is a drawn concept sheet with no dimension lines; vertical proportions are stylised (the front door is drawn almost to the eave), so person-scale items keep absolute metres and ratios are taken inside one panel. Front-elevation panel pixels: ground y 766, eave y 668 (wall 98 px), gable apex y 578 (gable rise 90 px), belfry y 575-541 (34 px), spire y 541-480 (61 px), cross y 480-465 (15 px), spire base 36 px vs belfry width 45 px.

| ID | Feature | Sheet value | Model value | Result |
|---|---|---|---|---|
| CC-01 | Nave walls, white clapboard on stone plinth | 10 x 16 m walls, white | Wall_Front/Back/L/R 10.0 x 5.60 x 0.30 / 15.4, plinth 0.55 h; atlas light (203,195,174) but 52.1 % of the tile is mid (129,123,108); -X and back read (90,70,50)/(55,42,29) brown from Col dark | P2-2 |
| CC-02 | Grey standing-seam gable roof | gable rise / wall = 90 / 98 = 0.92 | Roof_L/R 5.60 x 3.26 x 17.0, ridge 8.60, gable rise 3.00 / 5.60 = 0.54 | P2-4 |
| CC-03 | Ridge cap | ridge strip | Ridge_Cap 0.34 x 0.14 x 17.0 at 8.67 | OK |
| CC-04 | Steeple base on the ridge | square, near front gable | Steeple_Base 1.90 x 1.70 x 1.90 at (0, 9.05, -5.8) | OK |
| CC-05 | Belfry with one pointed-arch louver per face | 1 tall louver per face | Steeple_Belfry 1.60 x 1.05 x 1.60 at 10.425; 1 louver per face painted on the belfry tile (QA side/back/3-4) | OK (P3-2 paint-only) |
| CC-06 | Flared skirt / cornice | overhanging cornice | Steeple_Skirt 2.15 x 0.22 x 2.15 at 11.06 | OK |
| CC-07 | Tall octagonal spire | spire / belfry height = 61 / 34 = 1.79; spire base / belfry width = 36 / 45 = 0.80 | Steeple_Spire 1.70 base x 0.62 tall (y 11.17-11.79) / belfry 1.05 = 0.59; base 1.70 / 1.60 = 1.06; steeple above ridge 3.40 m (0.61 x wall) vs sheet 113 px (1.15 x wall) | **P1-1** |
| CC-08 | Cross finial | cross on spire top | Steeple_Cross_V 0.12 x 0.21 + H 0.40 x 0.10, top 12.00 | OK |
| CC-09 | Front gable attic louver | small louver near apex | Gable_Louver_F 0.62 x 0.75 at (0, 7.10, -7.57) | OK |
| CC-10 | Blue-grey double door | 2 leaves, glazed upper, brass handles | Door_Leaf_L/R 0.98 x 2.40, 2x3 panes per leaf, brass handles, white surround 0.22, threshold | OK |
| CC-11 | 3-riser stone stair | 3 steps, wide | Step_Lower/Upper/Landing 3.0 w, 0.15 / 0.30 / 0.45 tops, z -9.30..-7.50 | OK |
| CC-12 | Front pointed windows x2 | 2, stained glass | Window_Front_L/R 1.10 x 2.90 at x +-3.20, sills 1.36 x 0.14 | OK |
| CC-13 | +X long wall pointed windows x4, front one boarded | 4, front-most boarded with horizontal planks | Window_PosX_1..4 at z -5.0 / -1.2 / 2.6 / 6.4; PosX_1 boarded (5 planks) | OK |
| CC-14 | -X long wall pointed windows | sheet silent; keep old 3 | Window_NegX_1..3 at z -4.0 / 0.5 / 5.0 | OK |
| CC-15 | Rear pointed windows | sheet silent; keep old 2 | Window_Rear_1 (boarded, as old model) + Rear_2 at x -2.4 / 1.0 | OK |
| CC-16 | Notice board with roof, 2 posts, blank sheet | 1.9 x 1.15 board; standalone prop | Sign_Board 1.90 x 1.15 at x -2.35, z -8.96; roof 2.40 x 0.38 at y 2.11 (top 2.30), z -10.50..-8.37; posts at x -1.60 / -3.10. Front-right window x -3.75..-2.65, glass bottom 1.55 -> overlap 0.65 m = 59 % of the 1.10 m window; hides the lower 0.45 m + sill | P2-3 |
| CC-17 | Kudzu masses | climbing kudzu at corners | Kudzu_Front 2.60 x 3.20 x 2.80 at (6.20, 1.60, -6.90); Kudzu_Rear 2.60 x 3.00 x 2.30 at (-6.20, 1.50, 9.35) — read as faceted domes | OK (P3-7) |
| CC-18 | Bounds and origin | inside old 15 x 22 x 12 +-10 % | 15.000 x 21.000 x 12.000 exact; centre (0,6,0); min y 0 | OK |
| CC-19 | Corner boards / water table | white corner boards (front elevation, old model) | none in the 64 parts; corners are plain wall edges + ink | P3-1 |
| CC-20 | No lettering; interior sheet used only for glass | blank notice sheet | no letters; stained-glass lattice + cross motif from the interior sheet; first-light chapel not used | OK |

## 6. Region tables (5 checks x 2 pts)

### 6.1 Roof — 7 / 10 (region fails)

| # | Check | Score | Measured |
|---|---|---|---|
| 1 | Gable roof + standing seams + ridge + rake trim match sheet | 1 | seams, ridge cap and rake trim read; pitch 0.54 vs sheet 0.92 (P2-4) |
| 2 | Steeple base, belfry, skirt, spire, cross match sheet | 0 | spire 0.62 m, spire/belfry 0.59 vs 1.79; base wider than belfry (P1-1); belfry 1 louver per face OK |
| 3 | Attic gable louver present and placed | 2 | Gable_Louver_F 0.62 x 0.75 at (0, 7.10, -7.57) |
| 4 | Roof tile and night roof-plane pass G9 at 2-band | 2 | tiles min 71, means 119.7-121.7; night rect [150,367,244,388] median 43.0, 97.2 % > 18; rect verified roof-only |
| 5 | Roof shot reads clean | 2 | QA roof + 3/4: no hole, no z-fight, no floating part; steeple, crossing and notice roof read |

### 6.2 Doors — 9 / 10

| # | Check | Score | Measured |
|---|---|---|---|
| 1 | Front double door: blue-grey, 0.98 x 2.40 per leaf, 2x3 glazing, brass handles, white surround | 2 | atlas door tile + QA front + E1-close |
| 2 | 3-riser stone stair and threshold on the ground | 2 | 3 steps, 3.0 m wide, tops 0.15 / 0.30 / 0.45, landing to wall |
| 3 | Entry detail shot E1-close | 1 | door, panes, threshold shown; arm 1.31 m off the steps vs 2.50 m |
| 4 | No other doors on the sheet (side/rear silent, old model had none) | 2 | none built |
| 5 | Door shape/count vs sheet | 2 | 2 leaves, 2x3 upper panes, lower panel, 2 handles, no lettering |

### 6.3 Walls — 8 / 10

| # | Check | Score | Measured |
|---|---|---|---|
| 1 | White clapboard field: 3 bands, clean hatch, zero dirty helpers | 1 | tile clean, 3 bands + ordered hatch, no dirty helper; white reads grey-brown: tile 52.1 % mid (129,123,108) + 43.8 % light; Col dark (0.56,0.46,0.38) -> (114,90,66) brown on -X and back (P2-2) |
| 2 | Plinth, sills, corner boards | 2 | plinth 4 sides 0.55 h proud; 11 sills; corner boards absent (P3-1) |
| 3 | 11 pointed windows, 2 boarded, stained glass, sills | 2 | +X 4 (front boarded), -X 3, front 2, rear 2 (one boarded, as old model) |
| 4 | Notice board 1.90 x 1.15, roof, 2 posts, blank sheet | 1 | present; placed in front of the front-right window, hides its lower 0.45 m and sill (P2-3) |
| 5 | G10 no lettering; UV anisotropy; four sides finished | 2 | no lettering; anisotropy median 1.020, max 1.505; four sides finished in atlas + QA |

### 6.4 Ground — 10 / 10

| # | Check | Score | Measured |
|---|---|---|---|
| 1 | Base at y 0, no floating part | 2 | audit R04 64/64 connected, 0 floating, gap tol 0.020 m |
| 2 | No baked ground pad, apron, road or weeds outside the rect | 2 | GLB = building parts only; kudzu inside x +-7.5, z +-10.5 |
| 3 | Steps and thresholds inside the footprint, on the ground | 2 | Step_Lower z -9.30..-8.75; sign roof front z -10.50 = bound |
| 4 | Footprint and origin pass G11 | 2 | 15.000 x 21.000 x 12.000; centre (0,6,0); min y 0 |
| 5 | Night street base line reads | 2 | wall L 12-23 vs ground L 50-55 at y 495/499; no ink blob at the ground |

## 7. Must-fix list

### P1 (for the worker)

1. **[roof] steeple spire is a low cap, not the sheet's tall spire — CC-07 —** sheet front elevation: spire 61 px vs belfry 34 px (ratio 1.79), spire base 36 px vs belfry width 45 px (0.80); model `Steeple_Spire` 1.70 base x 0.62 tall (`layout.py:141-143`) vs belfry 1.05 (ratio 0.59), base 1.70 vs belfry 1.60 (1.06); steeple above ridge 3.40 m (0.61 x wall) vs sheet 113 px (1.15 x wall). Fix: tall octagonal spire about 1.7x the belfry height and about 0.8x its width, on the ridge at z -5.8, cross top 12.00.
2. **[gates / evidence] probe camera arms are the town-hall worked set, not resolved for this building — E2, E3, E6 —** `probe-country-church.py:30-33` (docstring still lists C=(2318,-12.302,2554), W=20.10, D=14.40, Dw=9.70, Lf=3.85, Lp=7.20), `:474-475` (W/D swapped: logs W 21.90, D 16.24 for a building whose front width is 15.07 and depth 21.06), `:479` (`Lf=Lp=8.12, Lw=Lb=10.95`; true 8.04 / 9.30 / 7.5 / 8.5), `:480` (`R4=32.16`; true 37.73), `:493` (`+32.16`, `+15.52`), `:505-510` (roof 27/27 m at 11.40 m; 34 at 34.1/19.69). Result: E2 left/right at 21.47 m off the wall (frame 13.4 m) crop the 15.4 m wall — `country-church_day_left_390x844.png` cuts the front-most +X window at the frame edge and `day_right` runs off both edges; E3 at 11.40 m is 3.2 m below H+2.60 = 14.63 m; E1-close is 1.31 m off the steps, not 2.50 m. Fix: resolve each arm from Section 5.1 in the probe (W 15.07, D 21.06, Ww 10.0, Dw 15.4, Lf 8.04, Lp 9.30, Lw 7.5, Lb 8.5, c_w -0.5, R3 1.90 W, R4 37.73, roof y 14.63), retake the 16 shots, log the true params. Log line 12 ("Section 5.2 arms") and the SHOT lines 13 (street), 17 (front_close), 21 (left), 25 (right), 29 (back), 33 (roof), 38 (roof_left), 42 (34) carry the same wrong values.

### P2

3. **[walls] notice board blocks the front-right window — CC-16 —** board 1.90 m wide at x -3.30..-1.40, z -9.02..-8.90 (`layout.py:254`), top 2.00 m, roof 1.92..2.30 m, z -10.50..-8.37 (`Sign_Roof_F/B`); front-right window x -3.75..-2.65, glass bottom 1.55 m; x overlap 0.65 m (59 % of the window), hiding its lower 0.45 m and sill in the QA front, day street and night street shots. Fix: move the board clear of the window span (right of the door or past the corner) and keep the front-right window unobstructed.
4. **[roof] roof pitch is shallower than the sheet — CC-02 —** gable rise 3.00 m on 5.60 m wall = 0.54 (ridge 8.60) vs sheet front elevation gable rise 90 px / wall 98 px = 0.92. Fix: steepen the roof toward the sheet and re-fit the steeple under the 12.00 top.
5. **[walls] white clapboard reads brown on the -X side and the back — CC-01 —** wall tile 43.8 % light (203,195,174), 52.1 % mid (129,123,108); Col dark step (0.56,0.46,0.38), `build_country_church.py:42`, gives (203,195,174) x dark = (114,90,66); QA east side (-X wall) reads (90,70,50) / (55,42,29) and QA back wall the same, while QA west (+X) reads (186,178,155) and QA front (201,192,167); day street front median (135,114,94); day right (-X) wall (48,26,11). Fix: neutral grey Col steps for the white clapboard/trim (for example mid (0.80,0.80,0.78), dark (0.62,0.64,0.66)) and a lighter board split (about 65-70 % light band, thin lap shadow), so the four sides read white clapboard.
6. **[gates / logs] E6 resolved fields wrong in the log — E6 —** `probe-country-church.log:12`: W 21.90, D 16.24 (true 15.07 / 21.06), Lf 8.12, Lp 8.12 (true 8.04 / 9.30), Lw 10.95, Lb 10.95 (true 7.5 / 8.5), R4 32.16 (true 37.73). Fix with P1-2 (same rerun).

### P3

1. Corner boards absent (sheet front elevation and old model had protruding white corner boards; the 64 parts have no vertical corner trim).
2. Belfry louvers are painted flat on the belfry tile (`layout.py:136-137`), no recess or slats in geometry; reads in QA side and 3/4.
3. G3 ink growth 0.0450 m sits at the 1-band edge (2-band <= 0.035; clamp 647, grounded 83, dropped 2390).
4. Probe log and `probe-country-church.py:567` `rect_note` name a "chimney base (x 150-190, y 396-436)" and a "roof vent (x 211-236, y 382-406)" that do not exist; `ROOF_RECT` fallback comment at line 65 is the town-hall rect. The measured rect [150,367,244,388] is correct.
5. Stale town-hall comments: `lineup.html` ECHELON comment (camera 21.95/-129.02/6.20, dist 129.98, "213.8 x 107.0 px"), `shoot_lineup.py` docstring (look 6.20, dist 129.98) vs the code and log (0,23,-132 / 0,6.4,0 / 133.04 / 160.6 x 143.4).
6. `models/specs/country-church.md` keeps a stale first GLB sha `5a58795c3877de1a88ca0278efbf88f314dc79b8d75cd9ee138c627eb4f833ce` beside the live `1b66fd7e...`; the committed GLB is `1b66fd7e...`. Remove the old hash.
7. Kudzu masses are faceted green domes (Kudzu_Front 2.60 x 3.20 x 2.80; Kudzu_Rear 2.60 x 3.00 x 2.30), not kudzu climbing the corner as on the sheet.
8. `render_shots.py` `which == "night"` returns before the night render (`render_shots.py:103-107`): a night-only resume would render nothing. No effect on the 8 committed QA renders.
9. 62 % of the 1024 atlas is unused background (87,85,81): 649,532 of 1,048,576 px. Not a gate fail; could pack tighter.

## 8. Incident trace (live Blender crash / restart)

Checked the committed logs and files for traces of the crash and the live rebuild. Found:

- **Build state is consistent:** `build.log` ends with the live export 703,876 B sha `1b66fd7e...` and `country-church.blend` 201,798 B; the committed GLB, manifest bytes, spec, README row and probe log all carry `1b66fd7e...` / 703,876 B; `audit.log` reports the same GLB bytes and 64 body + 1 ink meshes; `build.log` shows three `own scene reset: CountryChurch` entries (lines 2, 91, 186) with live scenes `['CountryChurch', 'FireStation', 'TownHall']` kept. No missing files: 8 QA renders, 18 phone shots (16 probe + 2 line-up) exist and match the log.
- **Stale first GLB hash:** the spec keeps the pre-rebuild hash `5a58795c...` (same byte size 703,876) beside the live `1b66fd7e...` (P3-6).
- **Probe script is the town-hall probe with town-hall constants:** docstring lines 30-33 (town-hall camera set), line 65 (town-hall roof rect comment with chimney and roof vent), line 567 `rect_note` (chimney/roof vent), log line 3 and 12 ("Section 5.2 arms"). This is the root cause of P1-2/P2-6 (P3-4).
- **Line-up scripts are the town-hall line-up with stale comments:** `lineup.html` ECHELON comment (21.95/-129.02/6.20, 213.8 x 107.0 px) and `shoot_lineup.py` docstring (look 6.20, dist 129.98) do not match the code/log (0,23,-132, look 0,6.4,0, 133.04, 160.6 x 143.4) (P3-5).
- **`render_shots.py` night-only resume bug:** `which == "night"` returns before the night shot (P3-8). The committed QA night render exists.
- No wrong scene order: QA renders come from the `CountryChurch` scene (`render_shots.py` `bpy.data.scenes.get("CountryChurch")`), and `audit_live.py` appends the saved blend and audits the copy.

## 9. Comparison with town hall and fire station (third new-bar building)

- **Palette:** in the E5 day line-up the church (cream/grey/olive) sits beside fire-station (cream/red), storage (tan/green) and library (cream/red). Scale and tone sit together; the church is the least saturated new-bar building. Its own two brown sides (P2-5) break the white sheet read, not the line-up.
- **Ink weight:** 64 hull shells, 9,132 tris; ink lines are clean and ordered (clapboard rows, seams, window tracery). Growth 0.0450 m matches the town hall edge. At 390x844 the clapboard ink rows are heavier than the town hall's panels; walls read striped rather than white (P2-5).
- **Light drift:** line-up and phone presets match the game sky (day `[-40,78,-85]` sky `#dcc8a4`; night `[42,60,78]` sky `#0c1826`). Day street vs town-hall day street: the town hall reads bright warm brick; the church front reads muted tan (median 135,114,94). Night roof read holds at 2-band (43.0).

## 10. Run / read / not run

- **Ran:** GLB header/JSON parse (materials, meshes, primitives, accessors, embedded image sha vs PNG, node list, old GLB node list); atlas PIL L, Rec.709, unique colours, 64 tile histograms via `layout.tile_rects()`; sha256 of GLB and PNG; own E5 projection (numpy) over the 4 committed GLBs; own night-roof rect measure; pixel samples on QA and phone shots; `python3 tools/check_model_spec.py models/specs/country-church.md` -> PASS 1/1; `python3 models/country-church/build/precheck_layout.py` -> PRECHECK_OK; `python3 tools/verify_rebuild.py` -> 10 PASS / 0 FAIL / 4 WARN; `git diff 62177cc9 c8e21cb9 -- web data` -> empty (49 files, no web/data); own read of PR #333 body via the GitHub API.
- **Read:** all files in Section 1; images read by eye: QA front, back, west side, east side, roof, 3/4, 3/4 east, night; phone shots street/front_close/left/right/back/roof/roof_left/34 day and night; both line-ups; atlas and 2x quadrant crops; reference sheet at full size and crops (front elevation, steeple, strip).
- **Not run:** live Blender `audit_live.py` (no Blender in this cloud environment; `audit.log` read as supplied evidence); probe and line-up not re-executed (no live game server / browser run this pass; logs read and E5 re-projected analytically); no re-download of the interior sheet image (boss ruling allows the stained-glass pattern; atlas/QA checked).

## 11. Skills

- `gamedev-craft-audit` (loaded): read-only review, evidence inventory, strongest evidence, ranked findings with measured numbers and pass conditions, untested paths marked.
- `gamedev-craft-visual-readability` (loaded): phone-scale read at 390x844, day and night, white-clapboard recognition against the sheet, value read of the side walls.
- `create-game-assets` (loaded): asset QA (GLB/atlas hashes, embedded image check, tile histograms, UV anisotropy, provenance of the reference sheet), native-scale inspection.
- pstack way (`pstack-agent-direction`): plan before code, prove by running (own projection, own PIL/tile/rect measures), root-cause the evidence failure (copied town-hall probe constants), adversarial checks (old node mapping, embedded image byte compare, edge-pixel crop check), plain writing with a decision log.

## 12. Decision log

- **D1 (sheet panel scale):** the variants sheet has no dimension lines and vertical proportions are stylised (front door drawn almost to the eave). Person-scale features keep absolute metres (door 2.40, window 1.10 x 2.90, stair 3.0); roof pitch, belfry and spire are judged by ratios inside the front elevation panel (gable rise / wall = 0.92; spire / belfry = 1.79; spire base / belfry width = 0.80).
- **D2 (E5 one distance):** same reading as the town-hall ruling R2: one fixed camera and one logged distance for the frame, not equal camera-to-building distance (companions behind at 252-357 m vs the church at 133 m). The target is 160.5 x 143.4 px, all four boxes in frame, zero overlap.
- **D3 (COLOR_0):** `CountryChurch_Paint` carries `COLOR_0` (uint16 VEC4) like `TownHall_Paint`; the ink mesh `CountryChurch_ink` has no `COLOR_0`. G3 is the ink gate; PASS, consistent with the town-hall audit.
- **D4 (G3 growth):** max 0.0450 m is inside the hard cap 0.045 and at the 1-band edge; recorded as P3-3; not the reason for FAIL.
- **D5 (Col dark step):** the class Col 3-step technique is accepted (town hall), but on white clapboard the dark step (0.56,0.46,0.38) is a brown hue shift measured on two sides; scored once in paint (1) and noted in walls check 1 (P2-5), not double-counted as a gate fail.
- **D6 (rear boarded window):** sheet silent on the rear; old model had `Window_Rear_1` boarded and 2 rear windows; the new model keeps that. Recorded, no item.
- **D7 (stained glass):** interior sheet allowed only for the window pattern; the coloured lattice with cross motif is accepted; no interior demanded.
- **D8 (alt variants):** brick and flat-roof variants not required; first-light chapel ignored.
- **D9 (corner boards):** sheet front elevation and old model show white corner boards; absence is a trim detail, P3, not a must-fix.
- **D10 (verdict):** gates 0 (evidence failure), spec 0 (spire off > 2x tolerance), style 2, paint 1, form 1 = 4/10; FAIL.
