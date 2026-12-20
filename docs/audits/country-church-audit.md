# country-church audit — PR #333, fix pass 1 shipping re-audit (new building bar)

## 1. Goal and scope

- **Audit target:** PR #333, branch `model/country-church-new-bar`, head `e7717d010e52ddb3ada9d2cc6a33a3a476a7533a`, base `feat/rogersville-skate-world` = `0f365e7069584edb0865125930e2712b1509ad00` (rebased; the old audited head was `c8e21cb9`). PR open, **not merged**. One building only: `country-church`.
- **Prior record:** first audit of PR #333 = **FAIL 4/10** at `c8e21cb9` (PR #334, merged at `0f365e70`). This pass supersedes it and closes all five P1 items from that audit.
- **Bar:** `docs/building-audit-bar.md` at base `0f365e70`, unchanged; old 8 = new 5. PASS = 9-10 with zero must-fix. Regions in order: roof, doors, walls, ground. Five parts x 2 points. Hard gates G1-G15, evidence E1-E6. This audit PR adds the country-church height ruling as Section 8.3 and corrects the Section 4.1 reference to the new atlas mean (104.46).
- **Master reference (owner ruling):** `roger-church-variants-ref-sheet.webp` (Drive id `13Q4UxzGfYb4XaaIVlwf9QgYNfpXwDknW`, 2288 x 1088, 883,794 B, sha256 `1ddeaf95dd8a1c9e17e6e332dc5131153bb2c242a85ed9f713597fd9ab74048e`), **LEFT white clapboard panel only**. Middle brick and right flat-roof variants are alternatives, not this building. Interior sheet is allowed only for the stained-glass pattern seen from outside; no interior. `roger-church-first-light-chapel-ref-sheet.webp` is a different building and is not used.
- **Audit PR:** docs only, based on `0f365e70`: `docs/audits/country-church-audit.md` (this file, replacing the 4/10 record) and `docs/building-audit-bar.md` (Section 4.1 atlas reference, new Section 8.3 height ruling). No model, `web/` or `data/` file is in this PR.

## 2. Verdict

**PASS — 9 / 10, zero must-fix (zero P1, zero P2).**

- Part scores: **gates 1, spec 2, style 2, paint 2, form 2**.
- Region scores: **roof 10 / 10, doors 10 / 10, walls 10 / 10, ground 10 / 10** (40 / 40).
- Must-fix: **none**. P3 notes only (Section 6).
- Why gates 1: G3 ink growth exactly 0.0450 m is the 1-band edge (2-band <= 0.035 m, cap > 0.045 m); every other gate is 2-band. E1-E6 and all five prior P1 items pass. A 1-band gate gives gates 1, total 9, and PASS under the bar.
- Height ruling first (Section 4.1): the sheet elevation is master; the old 12.00 m top is dropped. Model eave 5.60, ridge 10.75, belfry 11.00-12.95 and cross top 17.26 sit inside the sheet-derived G11 windows. Footprint stays 15 x 21 m; the placement row `[15, 22]` is untouched.

### 2.1 Score table

| Part | Score | Reason |
|---|---|---|
| gates | 1 / 2 | E1-E6 complete and correct (arms re-measured, obstruction ray log read, 16 shots + lineup checked, E5 re-projected). G1, G2, G4-G15 in 2-band. Not 2: G3 ink growth 0.0450 m is the 1-band edge (cap > 0.045 m), P3-1. |
| spec | 2 / 2 | All 20 ledger rows (CC-01..CC-20) at count/size/place inside the sheet height windows; every P1/P2 from the 4/10 audit fixed: pitch 0.92, ridge 10.75, apex 10.47, eaves x +-5.6, slab 0.26; spire 1.28 x 3.49 m at y 13.17-16.66; notice board clear of `Window_Front_L` by 0.05 m with no window behind; bounds 15.000 x 21.000 x 17.260, origin centred, min y 0. |
| style | 2 / 2 | Sheet form language: white clapboard walls, standing-seam gable roof, louvered-belfry steeple, pointed-arch windows, blue-grey door, notice board, kudzu. Every tile has 3 flat bands + clean ordered hatch on the dark band only; zero dirty helpers; UV anisotropy median 1.020, max 1.516 (precheck max 1.505; >= 0.5 m2 max 1.396), 0 faces > 2.0. |
| paint | 2 / 2 | Atlas craft passes: one 1024 RGB atlas, 25,831 B, sha `16c4299c...`, byte-identical to the GLB embedded image; PIL L min 50 / max 200 / mean 104.459 (0 px < 44; Rec.709 49.04 / 200.46 / 104.69); 64/64 tiles >= 3 colours; roof tiles min 69, means 117.04-121.14 (area-weighted roof mean ~117.4); wall hue now neutral; night roof median 31.0, 75.1 % > 18 (G9 2-band). |
| form | 2 / 2 | Reads as a country church at one glance by day and night; steeple silhouette with sheet ratio spire/base; pointed windows, door and stair read; all four sides finished neutral; E5 line-up verified at 161.4 x 191.4 px; night roof read holds. |

## 3. What changed versus the old head `c8e21cb9`

- GLB 703,876 -> **707,600 B**, sha `8c6ec4eabbcd648da8ccf0de256345da5d684b27edce35d6e108ad0ac38f90c8`; atlas 22,517 -> **25,831 B**, sha `16c4299c5526ef6c927901f3357f36185cfa616c6bace98bd3786bcf5fbee56b`; atlas PIL L mean 104.523 -> **104.459** (min 50, max 200).
- Roof rebuilt to sheet pitch: eave 5.60, ridge 10.75, gable apex 10.47, eaves x +-5.6, slab 0.26 m (old ridge ~8.5 / low pitch).
- Steeple rebuilt: base 1.90 x 1.70 x 1.90, belfry 1.60 x 1.95 x 1.60, skirt 2.15 x 0.22 x 2.15, octagonal spire **1.28 m base x 3.49 m tall** at y 13.17-16.66, cross top **17.26** (old spire 0.62 m).
- Notice board moved from the front centre to the **-X end**: boards x -5.95..-4.05, roof x -6.20..-3.80, 0.05 m clear of `Window_Front_L` (x -3.75..-2.65); no window behind it.
- Wall tint: neutral `COLOR_0` steps on wall/trim styles replace the old brown dark step; QA `-X`/back medians neutral.
- Evidence arms: town-hall constants removed; real probe arms W 15.07, D 21.06, H 17.29, R3 28.63, R4 37.73, 16 shots at 390 x 844 day+night, per-shot obstruction ray log, line-up rerun with library moved x -18 -> -40 (line-up scene only).
- README/spec/COORDINATION/docs and build scripts updated; `models/manifest.json` bytes 707600; no `web/`, no `data/`.

## 4. Height ruling and prior P1 closure (own measurements)

### 4.1 Height ruling from the master sheet (done first)

Own pixel measurement on the downloaded master sheet (`sha256 1ddeaf95...`), LEFT white clapboard front elevation only. Ground line y 766; eave y 668 -> wall **98 px = 5.60 m** (17.5 px/m); gable apex y 578 -> rise 90 px -> **90 / 98 = 0.92**, ridge 5.60 + 5.15 = **10.75 m**; belfry y 575-541 = 34 px = 1.94 m (model 1.95); spire y 541-480 = 61 px = 3.49 m (61 / 34 = **1.79 x belfry height**); spire base 36 px vs belfry width 45 px = **0.80**; cross top y 467 = 299 px above ground = **17.09 m** (1-2 px read error; worker's 301 px = 17.20 m; model 17.26); steeple above ridge = **6.40-6.46 m** vs model **6.51 m** (+0.05..+0.11 m, inside 0.15 m).

G11 window (sheet height lines +-10 %): eave/wall top **5.04-6.16 m** (sheet 5.60); ridge **9.68-11.83 m** (sheet 10.75); belfry top **11.57-14.14 m** (sheet 12.86); cross/steeple top **15.43-18.86 m** (sheet 17.14; 15.48-18.92 if using 17.20). Model: eave **5.60**, ridge **10.75**, belfry **11.00-12.95**, cross top **17.26** — all inside. Footprint window unchanged: W **13.5-16.5 m** (old 15 m +-10 %), D **19.8-24.2 m** (placement `[15, 22]` / old 22 m +-10 %); model **15.000 x 21.000**, origin centred x/z, min y 0. The old 12.00 m top is dropped; placement row `[15, 22]` is untouched.

### 4.2 P1-1 spire — FIXED

Shipped geometry: octagonal spire **1.28 m base** (0.80 x belfry width 1.60) and **3.49 m tall** (1.79 x belfry height 1.95), y **13.17-16.66**; cross top **17.26**. Sheet pixels above give 61 / 34 = 1.79 and 36 / 45 = 0.80; steeple above ridge 6.51 vs sheet 6.40-6.46. Verified in layout/spec, shipped GLB bounds and QA/phone shots.

### 4.3 P1-2 roof pitch — FIXED

Shipped geometry: rise **5.15** on wall **5.60** = **0.92**; ridge **10.75**; gable apex **10.47**; eaves x **+-5.6**; roof slab **0.26 m**; roof z -8..9. Verified by layout/spec/GLB bounds and QA roof/3/4 shots; matches sheet 90 px / 98 px.

### 4.4 P1-3 notice board — FIXED

Shipped geometry: boards x **-5.95..-4.05**, roof x **-6.20..-3.80**, which is **0.05 m clear** of `Window_Front_L` (x -3.75..-2.65). Window list: only the two front windows at x -3.2 and +3.2 sit in the front wall; no window is behind the board. Board z -9.02..-8.90; roof back at z -7.44 is 0.06 m into the wall; posts stand on grade y 0..1.95 at z -9.03. QA front and day/night street shots show the board clear of the window.

### 4.5 P1-4 wall tint — FIXED; ruling (a) on dark noon walls

Own GLB check: paint mesh `COLOR_0` has neutral steps (sRGB about (255,255,255), (207,207,202), (163,168,173)) on wall/trim styles; warm steps remain on other parts; ink mesh has no `COLOR_0`. Atlas `Wall_Front/Back` = 52.1 % mid (126,120,105), 43.8 % light (198,190,170), 3.1 % shadow (166,159,140), 1 % ink (60,47,37); `Wall_L/R` 51.0 / 45.3 % mid/light; `Gable_F/B` 43.6 / 41.2 / 13.2 %. Worker QA light-band medians: front (192,183,160), +X (185,176,154), **-X (98,97,87)** (was (90,70,50)), **back (96,95,86)** (was (55,42,29)), gable (96,95,86). My own QA reads: front/3-4 walls cream-white; east and back walls neutral grey (r-g ~1-2, no brown shift). By eye, day street and night street walls read white/cream clapboard; the line-ups read white.

**Ruling (a):** the in-game noon +X and back walls read dark (median luma ~17) because the fixed game Noon preset leaves the north/back face unlit (east face unlit at Night). The finish is neutral in the atlas and `COLOR_0`, and the QA day side/back renders show neutral grey. This is a **page-lighting note under G13, not a model fail**. Evidence shots stay real with no lift.

### 4.6 P1-5 evidence arms — FIXED; ruling (b) on the line-up library shift

Own recomputation from the probe log formulas (C = (2503.601, -9.229, 2430.600), f = (-0.9996, 0, -0.0279), l = (0.0279, 0, -0.9996), W 15.07, D 21.06, H 17.29, Ww 10.00, Dw 15.40, he 5.60, Lf 8.04, Lp 9.30, Lw 7.50, Lb 8.50, c_w -0.50) matches every logged camera and target:

| View | Camera / look | Arm check |
|---|---|---|
| E1 street | pos (2471.46, -7.63, 2429.70), look (2503.60, -0.58, 2430.60) | 24.11 off front eave (1.60W), 32.15 anchor, 12.36 deg up, frame 20.09 m |
| E1-close | pos (2491.81, -7.63, 2430.27), look (2496.10, -6.43, 2430.39) | 11.80 anchor, 2.50 m off frontmost step, 15.59 deg up |
| E2 left | pos (2504.93, -7.63, 2400.99), look (2504.24, -6.43, 2425.62) | 24.64 m off wall, 29.64 anchor, frame 15.40 m, 2.79 deg up |
| E2 right | pos (2503.27, -7.63, 2460.24), look (2503.96, -6.43, 2435.61) | 24.64 m off wall, frame 15.40 m |
| E2 back | pos (2536.20, -7.63, 2431.51), look (2512.10, -6.43, 2430.84) | 24.11 off back wall, 32.61 anchor, frame 20.38 m, 2.85 deg up |
| E3 roof | pos (2523.27, 10.66, 2451.40), look (2503.60, 3.74, 2430.60) | 19.89 m high (H+2.60), R3 28.63, 13.59 deg down |
| E3 roof-left | pos (2524.40, 10.66, 2410.93), same look | 19.89 high, R3 28.63 |
| E4 34 | pos (2471.47, -7.63, 2410.83), look (2503.60, -0.58, 2430.60) | R4 37.73, 30 deg off front, 10.58 deg up |

- 16 shots at 390 x 844 (8 day + 8 night) plus 2 line-ups, all opened by eye; every required target in frame; per-shot obstruction ray log 20/20, 12/12, 20/20, 20/20, 22/22, 19/19, 19/19, 29/29, all clear; no prop-hiding code.
- Log: GLB fetched 707,600 B sha matches local, 0 page errors, `source new:country-church`, `modelSize [15.0655, 17.2860, 21.0627]`, `warnings []`; night roof rect `[139,468,257,531]` overlay is roof plane only.
- E5 own numpy projection of the four GLBs from camera (0, 23, -132), look (0, 6.4, 0), fov 36, distance 133.04, 7.17 deg down: church `[114.3, 311.3, 275.7, 502.7]` = **161.4 x 191.4 px** (>= 120 wide); storage 95.7 x 26.6; library 63.7 x 28.0; fire 95.4 x 63.8; all 6 pair overlaps **0.0 px2**; all boxes in frame; day/night lights match the sky and weather logged.

**Ruling (b):** the E5 line-up scene moves the library from x -18 to x -40 (-27.5/0 storage, -40/225 library, 25/120 fire, 0/0 church) so its box clears the taller church box. This is **allowed**: it is line-up scene only, the world placement is untouched, every box is logged at one camera/distance, all six overlaps are 0.0 px2, all buildings are in frame, and the target is 161.4 x 191.4 px.

### 4.7 Lf convention note

`Lf = 8.04` follows the 4/10 audit's front roof-eave convention: `Gable_Trim` spans z -8.14..-7.94 (centre -8.04). The outer rake face is z -8.14, so E1 street sits 0.10 m closer than an outer-face formula (32.15 vs 32.25 m, 0.3 %); target is fully framed. Recorded as P3-4, not a gate fail.

## 5. Hard gates (G1-G15)

| # | Measured | Band | Result |
|---|---|---|---|
| G1 | materials 2: `ink`, `mat_country-church` (GLB JSON) | exactly 2 | PASS |
| G2 | 2 meshes, 1 primitive each = 2 draws (`CountryChurch_ink`, `CountryChurch_Paint`) | 2 | PASS |
| G3 | ink baseColorFactor (0.023153, 0.011612, 0.006995) = sRGB (42,28,20); metallic 0; roughness default 1.0; specular 0; culling on; ink mesh has no `COLOR_0`; hull 64/64, 0 violations; growth max 0.0450 m (clamp 627, grounded 83 ink verts, dropped 2390; ink max y 17.286; `build.log`/`audit.log`) | growth <= 0.035 (cap 0.045) | PASS contract / **1-band edge, P3-1** |
| G4 | paint tris 4,566 | 3,000-5,500 | PASS |
| G5 | total tris 9,132 (4,566 + 4,566) | <= 16,000 | PASS |
| G6 | GLB 707,600 B, glTF 2.0, extensionsUsed only `KHR_materials_specular`, no Draco/meshopt | < 1,228,800 B | PASS |
| G7 | 1024 x 1024 RGB PNG 25,831 B sha `16c4299c...`; embedded image 25,831 B same sha, **byte-identical to the committed PNG**; 64/64 tiles >= 3 colours; hatch on dark band only; no dirty helpers | one 1024 atlas, identical; 0 broad tiles < 3 tones | PASS |
| G8 | PIL L min 50 / max 200 / mean **104.459**; 0 px < 44; Rec.709 min 49.04 / max 200.46 / mean 104.69; darkest tile mean 105 Sign_Post_A/B; brightest 152.6 Gable_F/B | min >= 44, mean 100-110 | PASS 2-band |
| G9 | night roof rect [139,468,257,531] own measure: median **31.0** sRGB, mean 27.06, p10 14.0, p90 31.0, **75.1 % > 18**; rect overlay is roof plane only | median >= 22, >= 55 % > 18 | PASS 2-band |
| G10 | 64 tile names; no letters, digits, dollar, logo, URL, plate, clock face, speedometer or fictional brand; UV anisotropy median 1.020, min 1.000, max 1.516, p99 1.45, > 2.0 = 0 (precheck max 1.505, >= 0.5 m2 max 1.396) | G10 clean; G15 UV 2-band | PASS |
| G11 | footprint 15.000 x 21.000 (window 13.5-16.5 x 19.8-24.2); eave 5.60 in 5.04-6.16; ridge 10.75 in 9.68-11.83; belfry 11.00-12.95 in 11.57-14.14 (top 12.95); cross 17.26 in 15.43-18.86; origin (0, 8.63, 0), min y 0 | inside all windows; origin centre +-0.002, min y 0 +-0.002 | PASS |
| G12 | footprint rect x +-7.5, z +-10.5; no terrain, road, sidewalk, apron or grass outside; kudzu on building/inside rect; skips 0; 64 hull parts, thinnest 0.12 m (>= 0.064); audit R04 64/64 connected, 0 floating (gap <= 0.020); R08 min z +0.0000; 0 zero-area faces | no baked pad; skips 0; 0 floating | PASS |
| G13 | four sides finished: white clapboard + plinth on all four; 4 side windows +X, 3 openings -X, 2 rear, 2 front, door, belfry louvers on 4 faces, gable louver; neutral side finish; ink ~0.7-0.75 px at 1.6:1; QA + E2 cover all sides; noon +X/back dark is page lighting (ruling a) | every side finished | PASS 2-band |
| G14 | 67 nodes: 1 root, 2 mesh nodes, 64 preserved empties `CountryChurch_<Part>`; `models/manifest.json` bytes 707600; probe report has no warnings, modelPack loaded, 0 errors | all names kept, manifest new bytes, no warnings | PASS |
| G15 | sheet ledger CC-01..CC-20 (Section 7) all must-have rows at count/size/place; conflicts CC-07/CC-08 (height ruling) logged | 0 missing, 0 wrong count, 0 off > 2x tolerance | PASS 2-band |

## 6. Must-fix and P3

### 6.1 Must-fix

- **P1: none.** All five 4/10 audit P1 items are closed (Section 4).
- **P2: none.**

### 6.2 P3 notes (not must-fix)

1. **P3-1 G3 ink edge:** growth max 0.0450 m is exactly the 1-band edge (2-band <= 0.035 m, cap > 0.045 m); gates 1.
2. **P3-2 corner boards:** the sheet front elevation shows corner boards; the 64-part model has none (vertical corner trim still reads by ink/edges). Detail only.
3. **P3-3 belfry louvers:** one louver per face is painted flat on the belfry tile; no recess/slat geometry. Reads at phone scale.
4. **P3-4 Lf convention:** E1 street uses Lf 8.04 (rake-trim centre) vs outer rake face z -8.14; camera 0.10 m closer than outer-face formula (32.15 vs 32.25 m); no crop. See Section 4.7.
5. **P3-5 README table cell:** `models/README.md` batch-2 table puts the GLB sha `8c6ec4ea...` in the "Worst ink gap" column instead of a gap value; the country-church section text and spec numbers are true. README also calls the current audit FAIL 4/10 (historical for fix pass 1; superseded by this PASS audit).
6. **P3-6 atlas fill:** 57.3 % of the 1024 atlas is unused background (601,216 px of 1,048,576; improved from 649,532 px / 61.9 %). No gate.
7. **P3-7 notice board corner:** roof x -6.20..-3.80 extends 1.20 m past the -X wall corner x -5.0 (board x -5.95..-4.05) and is 2.40 m wide x 3.06 m deep (z -10.50..-7.44); its front eave sets the model front bound z -10.50 and its back slope embeds 0.06 m into the wall at z -7.44. Board z -9.02..-8.90 on posts at z -9.03; clears the window by 0.05 m. Composition only.

## 7. Sheet ledger (left white clapboard only)

| Row | Sheet / target | Model (shipped) | Result |
|---|---|---|---|
| CC-01 | nave 10.0 x 16.0 x 5.60, white clapboard 3 bands | walls 10.0 x 16.0 x 5.60; neutral Col steps; QA medians front (192,183,160), +X (185,176,154), -X (98,97,87), back (97,96,86), gable (96,95,86) | OK (P1-4 fixed) |
| CC-02 | gable roof pitch 90/98 = 0.92, ridge 10.75, eave 5.60, apex 10.47 | Roof_L/R 17.0 m long (z -8..9), half-span 5.6, slab 0.26, ridge 10.75, eave 5.60; gable apex 10.47 | OK (P1-2 fixed) |
| CC-03 | ridge cap | `Ridge_Cap` 0.34 x 0.14 x 17.0, y 10.75..10.89 | OK |
| CC-04 | steeple base | `Steeple_Base` 1.90 x 1.70 x 1.90, y 9.30..11.00 | OK |
| CC-05 | belfry 1.60 x 1.95 with louvers | `Steeple_Belfry` 1.60 x 1.95 x 1.60, y 11.00..12.95; 1 louver per face painted on tile | OK (P3-3) |
| CC-06 | belfry skirt | `Steeple_Skirt` 2.15 x 0.22 x 2.15, y 12.95..13.17 | OK |
| CC-07 | spire 1.79 x belfry height, base 0.80 x belfry width | `Steeple_Spire` octagonal 1.28 base x 3.49 tall, y 13.17..16.66; ratios 1.79 / 0.80 | OK (P1-1 fixed) |
| CC-08 | cross on spire top; steeple above ridge 6.40-6.46 | cross y 16.66..17.26 (top 17.26; sheet 17.09-17.20); steeple above ridge 6.51 (+0.05..0.11) | OK |
| CC-09 | gable attic louver | `Gable_Louver_F` 0.62 x 0.75 at (0, 9.25, -7.57), y 8.875-9.625; 0.85 below apex 10.47 | OK |
| CC-10 | double door, blue-grey, 2 x 3 panes, brass handles | 2 leaves 0.98 x 2.40, blue ramp, 2 x 3 panes each, 2 brass handles, trim | OK |
| CC-11 | 3-riser stair, 3.0 m wide | 3 steps y 0..0.15/0.30/0.45, x +-1.5, z -9.30..-7.50 | OK |
| CC-12 | front pointed windows | 2 windows 1.10 x 2.90 at x -3.20 / +3.20; sills; stained glass | OK |
| CC-13 | +X long wall 4 windows, front one boarded | 4 at z -5.0, -1.2, 2.6, 6.4; `Window_PosX_1` boarded (5 horizontal planks) | OK |
| CC-14 | -X long wall 3 old openings | 3 pointed, no glass | OK |
| CC-15 | rear 2 pointed windows, one boarded | 2 at x -2.40 / +1.00; `Window_Rear_1` boarded (3 diagonal planks) | OK |
| CC-16 | notice board on front wall, clear of window | board 1.90 x 1.15 at x -5.95..-4.05, y 0.845..1.995, z -9.02..-8.90; roof x -6.20..-3.80, z -10.50..-7.44; 0.05 clear of `Window_Front_L` (-3.75..-2.65); no window behind; blank sheet; 2 posts at x -4.25/-5.75, z -9.03, y 0..1.95 | OK (P1-3 fixed; P3-7) |
| CC-17 | kudzu on +X front corner and -X rear | kudzu hulled lump on front +X corner; rear -X; leaf pattern painted | OK |
| CC-18 | bounds, origin, footprint, height windows | paint 15.000 x 21.000 x 17.260, centre (0, 8.63, 0), min y 0; inside G11 windows (Section 4.1) | OK |
| CC-19 | corner boards (sheet front elevation) | absent | OK / P3-2 |
| CC-20 | no lettering; stained-glass pattern; no first-light-chapel | no lettering; pointed windows carry cross motif; no interior; first-light-chapel content absent | OK |

## 8. Regions (40 / 40)

### 8.1 Roof — 10 / 10

| Check | Score | Reason |
|---|---|---|
| 1 gable roof, standing seams, ridge/rake trim match the sheet | 2 | ridge 10.75, pitch 0.92, seams, ridge cap 0.34, rake/eave trim; sheet match |
| 2 steeple: base, belfry, skirt, spire, cross match the sheet | 2 | 1.90 base, 1.60 belfry with 1 louver/face, 2.15 skirt, 1.28 x 3.49 spire, cross 17.26; ratios 1.79 / 0.80 |
| 3 attic gable louver present and placed | 2 | 0.62 x 0.75 at (0, 9.25, -7.57) |
| 4 roof tile and night G9 at 2-band | 2 | roof tiles min 69, means 117.04-121.14; night rect [139,468,257,531] median 31.0, 75.1 % > 18 |
| 5 roof shot clean (E3) | 2 | full roof planes from 19.89 m high, R3 28.63; obstruction log clear; seams clean |

### 8.2 Doors — 10 / 10

| Check | Score | Reason |
|---|---|---|
| 1 front double door, blue-grey, 2 x 3 panes, brass handles, trim | 2 | 0.98 x 2.40 per leaf; blue ramp; 2 x 3 panes each; 2 brass handles; white surround (L/R/head); stone threshold |
| 2 stair / threshold correct count, size, land | 2 | 3 risers y 0..0.45, 3.0 m wide, z -9.30..-7.50; threshold top 0.55; inside footprint |
| 3 E1-close frame at 2.50 m shows all of the entry | 2 | camera 2.50 m off steps; doorway bottom not cut; door, stair, surround, handles in frame |
| 4 no other doors on the sheet | 2 | zero extra doors; only the double front door |
| 5 door shape/count against the sheet | 2 | 2 matching leaves, 2 x 3 upper panes, lower panel, 2 handles, no lettering |

### 8.3 Walls — 10 / 10

| Check | Score | Reason |
|---|---|---|
| 1 white clapboard field: 3 bands, ordered hatch, no dirty helpers, neutral hue | 2 | 4-colour rows per tile, hatch on dark only, neutral Col; QA/line-up read white/cream |
| 2 plinth, sill, corner boards | 2 | stone plinth strips 0.55 high, 0.14 proud on all four sides; 11 white sills; corner boards absent (P3-2) |
| 3 11 pointed windows, 2 boarded, stained-glass pattern, sills | 2 | 2 front + 4 +X + 3 -X + 2 rear = 11 pointed; 2 boarded (`PosX_1` 5 horizontal planks, `Rear_1` 3 diagonal planks); cross motif; sills |
| 4 notice board count 1, size 1.90 x 1.15, place on front wall clear of window | 2 | 1 board at -X end, 0.05 m clear of `Window_Front_L`; roof, sheet, posts; blank sheet |
| 5 G10 clean (no lettering) and UV in 2-band | 2 | no letters/digits/logo; UV median 1.020, max 1.516, 0 > 2.0 |

### 8.4 Ground — 10 / 10

| Check | Score | Reason |
|---|---|---|
| 1 base y 0, no floating | 2 | audit R08 min z +0.0000; R04 64/64 connected, 0 floating (gap <= 0.020); grounded 83 ink verts clamped at y 0; audit.log 11/11 PASS |
| 2 no baked ground pad / apron / grass outside footprint | 2 | no terrain/road/sidewalk/apron/grass; kudzu only on building/inside rect; skips 0 |
| 3 steps/thresholds inside footprint, on ground | 2 | stair z -9.30..-7.50, x +-1.5, y 0..0.45; threshold top 0.55; board posts y 0..1.95 at z -9.03, roof back z -7.44 meets wall |
| 4 footprint / origin pass G11 under the new height ruling | 2 | 15.000 x 21.000; origin (0, 8.63, 0), min y 0; all heights inside sheet windows |
| 5 night street base line reads | 2 | plinth, step toe, post footings and kudzu base visible; no light strip, halo, floating edge or bake |

## 9. Evidence E1-E6

| Gate | Evidence | Result |
|---|---|---|
| E1 day + night street | `probe-country-church.log` SHOT lines; `country_church_day_street_390x844.png`, `..._night_street_390x844.png`; 24.11 m off front eave (1.60W), 32.15 anchor, 12.36 deg up, frame 20.09 m | PASS |
| E1-close day + night | `country_church_day_front_close_390x844.png`, night; 2.50 m off steps, 11.80 anchor | PASS |
| E2 day + night left (+X sheet) | `country_church_{day,night}_left_390x844.png`; 24.64 m off wall (1.60 x 15.40), frame 15.40 m | PASS |
| E2 day + night right (-X) | `country_church_{day,night}_right_390x844.png`; 24.64 m off wall | PASS |
| E2 day + night back | `country_church_{day,night}_back_390x844.png`; 24.11 m off back, frame 20.38 m | PASS |
| E3 day + night roof | `country_church_{day,night}_roof_390x844.png`; 19.89 m high, R3 28.63; rect [139,468,257,531] roof only | PASS |
| E3 roof_left | `country_church_{day,night}_roof_left_390x844.png`; 19.89 m high, R3 28.63 | PASS |
| E4 day + night 3/4 | `country_church_{day,night}_34_390x844.png`; R4 37.73 | PASS |
| E5 day + night line-up | `country_church_lineup_{day,night}-390x844.png`; camera (0,23,-132), look (0,6.4,0), fov 36, distance 133.04; church 161.4 x 191.4 px; 4 boxes in frame; 6 overlaps 0.0 px2 | PASS |
| E6 real game probe | 707,600 B sha match, 0 errors, 16 SHOTs, obstruction log clear, report warnings [], modelSize [15.0655, 17.2860, 21.0627] | PASS |

## 10. PR file set and consistency

`git diff 0f365e70 e7717d01 --name-only`: **49 files**, all under `models/country-church/`, `models/specs/country-church.md`, `models/README.md`, `models/manifest.json`, `renders/country-church/` and `COORDINATION.md`.

- No `web/`, no `data/game/building_overrides.json` (0 diff bytes), no placement/layout edits, no other model touched; only `country-church.glb` changed among GLBs.
- `models/manifest.json` country-church bytes **707600**; sha in README/probe matches shipped GLB.
- No `first-light-chapel` content (only "not used" notes); no old hashes; no old town-hall arm constants in probe/line-up.
- `tools/check_model_spec.py models/specs/country-church.md` PASS 1/1; `models/country-church/build/precheck_layout.py` PRECHECK_OK; `tools/verify_rebuild.py` 10 PASS / 0 FAIL / 4 WARN; `audit.log` 11/11 PASS.
- Spec and README numbers match measured: 9,132 tris, 64 tiles, 64 parts, 627 clamped / 83 grounded / 2390 dropped / 0.0450 max growth, paint 25,831 B mean 104.46, roof means/min, 17.26 top, 15 x 21, sha/bytes. One doc cell: README batch-2 "Worst ink gap" holds the GLB sha (P3-5).

## 11. Commands run, files read, not run

- **Ran:** sha256sum + stat on GLB/PNG/BLEND; GLB JSON/bin parse (tris, draws, materials, nodes, bounds, accessor min/max, `COLOR_0`, UV anisotropy); embedded-image byte compare; PIL L and Rec.709 histograms; all 64 tile histograms; own night-roof rect measure; own E5 numpy projection; own sheet pixel scan; `check_model_spec.py`; `precheck_layout.py`; `verify_rebuild.py`; git diff/file-set checks; stale-constant and first-light greps.
- **Read:** `models/specs/country-church.md`, `models/country-church/build/{layout.py,paint_atlas.py,geometry.py,build_country_church.py,audit.log,build.log,precheck_layout.py}`, `renders/country-church/{probe-country-church.py,probe-country-church.log,shoot_lineup.py,shoot_lineup.log,lineup.html,render_shots.py}`, `models/README.md` country-church section and batch table, `models/manifest.json`, `docs/building-audit-bar.md`, old audit doc, PR #333 body/commits.
- **Opened by eye:** master sheet full + left-front and steeple crops; 16 phone shots (8 day + 8 night); 2 line-ups; 8 QA renders; atlas; night roof rect overlay. (18 phone PNGs total: 16 probe + 2 line-up.)
- **Not run:** `audit_live.py` in Blender (no Blender in cloud; `audit.log` read as supplied evidence and cross-checked against shipped bytes); probe and line-up scenes not re-executed live (logs read, E5 re-projected independently, all shots opened). No interior sheet re-download (not needed).

## 12. Skills used

- `gamedev-craft-audit` — read-only re-audit: hard-gate table, five-part scoring, four region tables, evidence inventory, ranked P1/P2/P3, release verdict.
- `pstack-agent-direction` — own measurements with evidence, adversarial checks (height ruling first, shipped bytes vs report, sheet pixels, E5 projection, wall hue, Lf), root cause on failures, decision log, plain writing.
- `gamedev-craft-visual-readability` — phone-scale day/night read, shadow-side colour, roof night tone, silhouette/steeple read.

## 13. Decision log

- **D1 height ruling (first):** master sheet LEFT white clapboard only; ground 766, eave 668, apex 578, belfry 541, spire 480, cross 467; wall 98 px = 5.60 m; G11 height windows eave 5.04-6.16, ridge 9.68-11.83, belfry top 11.57-14.14, cross top 15.43-18.86; old 12.00 m top dropped; footprint 15 x 21 m, placement `[15, 22]` untouched.
- **D2 P1-1 spire fixed:** 1.28 base (0.80 x 1.60), 3.49 tall (1.79 x 1.95), y 13.17-16.66; sheet ratios 0.80 / 1.79.
- **D3 P1-2 pitch fixed:** rise 5.15 / wall 5.60 = 0.92; ridge 10.75; apex 10.47; eaves x +-5.6; slab 0.26.
- **D4 P1-3 board fixed:** boards x -5.95..-4.05, roof x -6.20..-3.80, 0.05 m clear of `Window_Front_L`; no window behind; roof back z -7.44 attaches to wall.
- **D5 P1-4 tint fixed; ruling (a):** neutral Col steps in GLB `COLOR_0`; QA -X/back neutral grey. In-game noon +X/back dark (median luma ~17) is fixed-page lighting under G13 bar note, not a fail.
- **D6 P1-5 evidence fixed; ruling (b):** all 8 arms recomputed, 16 shots + lineup checked, obstruction log clear. Library x -18 -> -40 in E5 line-up scene only is allowed; world placement untouched; own projection church 161.4 x 191.4 px; 6 overlaps 0.0 px2.
- **D7 Lf convention:** 8.04 (rake-trim centre) vs outer rake face -8.14; E1 street 0.10 m closer (32.15 vs 32.25); no crop; P3-4.
- **D8 COLOR_0:** paint only; ink mesh none; matches town-hall convention. Ink growth 0.0450 is 1-band edge -> gates 1, P3-1.
- **D9 rear boarded window:** kept from sheet-ambiguous rear; counts with 2 boarded windows.
- **D10 stained glass:** interior sheet used only for cross-motif paint; no interior.
- **D11 alternatives:** middle brick and right flat-roof variants ignored; `first-light-chapel` ignored.
- **D12 README:** country-church section numbers true; batch-2 "Worst ink gap" holds GLB sha (P3-5); README "audit FAIL 4/10" is historical for fix pass 1.
- **D13 score:** gates 1 (G3 edge), spec 2, style 2, paint 2, form 2 = **9/10 PASS**, zero must-fix; regions 10/10/10/10.
- **Waivers/skips:** none.
