# Town-hall audit (new bar)

- **Audited:** PR #325, branch `model/town-hall-new-bar`, head `0ff54c8f5083a11a096146c7ba2270f1bda7df7e`, base `feat/rogersville-skate-world` (`7640b1390111d67b3c6996ac4c0ef1e8cc3405e0`). One model: `town-hall`.
- **Ledger:** `docs/audits/town-hall-ledger.md` at base `7640b139`. **Bar:** `docs/building-audit-bar.md`, unchanged.
- **PR state:** open, not merged. This audit PR is docs-only.
- **Sheet:** Drive `roger-town-hall-the-ledger-ref-sheet.webp` (id `1rP4iM8l1A7ior2ZhSPuK-GMnj0bqM_Mi`, 797,596 B, 1792 x 1344). Direct download failed this turn with HTTP 403 `SignatureDoesNotMatch`; sheet-dependent rows use the committed ledger's measured pixel boxes and the measured GLB/atlas/renders. The sheet WebP was not re-opened by eye this turn.

## 1. Verdict

**FAIL — 2 / 10.** Must-fix: **17 P1**, 9 P2, 6 P3. Hard gates G7, G13 and G15 fail; evidence E1-E5 fail. Do not merge PR #325.

## 2. Score table

| Part | Score | Reason |
|---|---:|---|
| gates | 0 / 2 | G7 fail (`Roof_Back` broad tile has 2 tones), G13 fail (no side cornice), G15 fail (many must-have rows wrong/missing), E1-E5 wrong cameras / missing fire-station in line-up. |
| spec | 0 / 2 | Missing transom and surrounds; wrong counts (2 chimneys vs 1, 2 roof vents vs 1, 2 downspouts vs 1, 3 risers vs 4 front / 1 vs 3 back); wrong sizes/places on eave/ridge, windows, clock, kiosk, doors, columns, steps. |
| style | 1 / 2 | Form language right, zero dirty helpers, UV anisotropy median 1.000 / max 1.324 pass; 1 tile below the 3-tone rule (`Roof_Back`). |
| paint | 0 / 2 | Atlas is one embedded 1024 RGB, PIL L min 50 / max 216 / mean 107.155, G9 2-band; but `Roof_Back` is missing the mid/dark bands and dark-band hatch (a band missing). Plain glass windows are painted as boards (build bug). |
| form | 1 / 2 | Reads as a brick civic hall at 390x844 in the extra forecourt day/night shots (gable, clock pediment, columns, kiosk); but night street shot hides the building, 3/4 is aerial behind trees, line-up lacks fire-station, side trim plain, roof/portico proportions compressed. |

## 3. PR file check

`git diff --name-status 7640b139...0ff54c8f`: **47 files**, 3,932 insertions / 1,725 deletions. `git diff --check` clean.

| Group | Files | Verdict |
|---|---:|---|
| `renders/town-hall/*` | 31 | allowed; all new |
| `models/town-hall/*` | 12 | allowed; build scripts, logs, paint PNG, blend, GLB |
| `models/specs/town-hall.md` | 1 | allowed |
| `models/manifest.json` | 1 | allowed; town-hall bytes 681,228 |
| `models/README.md` | 1 | allowed |
| `COORDINATION.md` | 1 | allowed |

- No `web/` file. No layout/placement data. No `data/game/building_overrides.json`. No `MODEL_IDS` edit. No other model or its renders touched.
- `renders/town-hall/` at PR head: 31 tracked files, 0 untracked files.
- Anchor `[2318,-2554]`, yaw 90, footprint `[20,14]` remain unchanged in placement data; probe report shows the active row with no warning.

## 4. Hard gates (own measurement)

| # | Measured | 2-band target | Result |
|---|---|---|---|
| G1 | 2 materials: `mat_town-hall` + `TownHall_ink`; 105 nodes (root + 102 part empties + 2 mesh nodes) | exactly 2 | PASS |
| G2 | 2 meshes, 2 primitives | 2 | PASS |
| G3 | sRGB (42,28,20); metallic 0, specular 0, roughness 1, culling on, no `COLOR_0`; max displacement 0.0450 m at edge; 1,082 clamped; 87 grounded | growth <= 0.035 (contract max 0.045), 0 hull fail | PASS edge / 1-band — P3 |
| G4 | paint tris 4,492 | 3,000-5,500 | PASS |
| G5 | total tris 4,492 + 4,492 = 8,984 | <= 16,000 | PASS |
| G6 | 681,228 B; SHA-256 `a34e3c010dfd5d1542ec5c475e89c43e1453ecface9d9d20596b29bad0a156c2`; plain GLB | < 1,228,800 B, plain | PASS |
| G7 | embedded 1024x1024 RGB PNG (33,327 B) identical to loose PNG; `Roof_Back` rect (642,398)-(962,440) = 320x42 with only `(184,112,84)` and `(116,64,44)` — 2 tones, no mid/dark, no hatch; 0 dirty helpers; flat-art tiles OK | 3 bands on every material tile; 0 broad tiles < 3 tones | **FAIL** |
| G8 | embedded atlas PIL L: min 50, max 216, mean 107.155; 0 px < 44; Rec.709 min 49.85, mean 107.56 | min >= 44, mean 100.0-110.0 | PASS |
| G9 | roof tiles min >= 65; plane area-weighted mean 103.2 (Roof_Front 105.6, Roof_Back 124.9, Mid 103.5, Dark 81.6, eaves 80.1, portico 104.2, notice 102.0, ridge cap 102.5); night back plane own clean rect (30,370,360,440): median 35.0, 88.4% > 18 (runner rect (20,375,370,470): 35.0, 73.7%; full mask 35.0, 66.7%) | tile min >= 60, mean >= 95; night median >= 22, >= 55% > 18 | PASS on numeric; G7 tile defect separately |
| G10 | no words/letters on any side; notice sheets blank; clock has ticks + 10:10 hands, no numerals | clock art only; no other lettering | PASS |
| G11 | 19.8 x 13.9 x 8.60 m; paint bounds x +-9.9, y 0..8.6, z +-6.95; ink x +-9.93, y 0..8.63, z +-6.981; origin centre x/z 0, min y 0 | W 18.0-22.0, D 12.6-15.4, overall top 7.74-9.46, origin +-0.002 | PASS |
| G12 | no ground pad/terrain/weeds geometry; paint bounds inside footprint; precheck OK; grounded 87; gaps <= 0.020 | no geometry outside rect | PASS |
| G13 | front/back have brick + plinth + cornice + ink; **side walls have no cornice strip** (only `Cornice_F`, `Cornice_B`; no side runs); side renders show brick/plinth/lintels/ink | every side has brick, plinth, lintels/sills, cornice, ink | **FAIL** |
| G14 | root + `TownHall_Paint` + `TownHall_ink`; 29 old names: 13 exact + 16 documented mapped in `models/specs/town-hall.md`; manifest bytes 681,228; probe warning list empty | all 29 kept as empties or documented mapping; manifest new | PASS (Q7) |
| G15 | TH-01..TH-34: 1 missing must-have feature (transom), 1 missing surround (TH-26), wrong counts (TH-17, TH-18, TH-27, TH-29), wrong sizes/places beyond 2x (TH-01, TH-03, TH-04, TH-05, TH-06, TH-07, TH-08, TH-09, TH-13, TH-16, TH-21, TH-23, TH-25, TH-33) | every must-have at count/size/place; conflicts resolved | **FAIL** |

## 5. Evidence set E1-E6

| # | File(s) / fields | Exists / size | Camera / content measured | Result |
|---|---|---|---|---|
| E1 | `town_hall_day_street_390x844.png`, `_night_` | yes, 390x844 | cam (2284.07,-10.05,2496.17), root ground -12.302 -> eye 2.25 m; player 63 m from building, 59.6 deg off front; ~67 m from root; town hall hidden behind trees/player | **FAIL** — not 2-3 m off front / eye 1.6 m; full front not in frame |
| E2 | `town_hall_{day,night}_{left,right,back}_390x844.png` | yes, 6 files 390x844 | left/right cam (2314,-5.3,2522/2586) = 32.25 m off side, 7.00 m high; back cam (2349,-3.3,2546) = 31 m behind, 9.0 m high | **FAIL** — not 3-4 m off, eye 1.6 m, square; trees cover |
| E3 | `town_hall_{day,night}_roof_390x844.png` | yes, 2 files 390x844 | day cam (2294,21.7,2554) = 34.0 m high, 51.3 deg down; night cam (2349,-0.3,2554) = 12.0 m high, 13.8 deg down, back slope only | **FAIL** — day not 10-12 m / ~45 deg; night not all roof surfaces + chimney/vents |
| E4 | `town_hall_{day,night}_34_390x844.png` | yes, 2 files 390x844 | cam (2293,-1.8,2577) = 34 m from root, 10.5 m high; aerial behind tree canopy, not street SW | **FAIL** — not street-level SW 3/4 matching sheet HERO |
| E5 | `town_hall_{day,night}_lineup_390x844.png` | yes, 2 files 390x844 | shows town hall + storage-units + library only; fire-station absent; town-hall mask ~215-222 x ~100-110 px (threshold >=120x100) | **FAIL** — missing one of three required buildings |
| E6 | `probe_town_hall.py`, `probe_town_hall.log` | yes, but underscore names | real game probe: GLB URL 200, 681,228 B, SHA match; `buildingOverrides.report()` active row, warnings `[]`, inactive `[]`, removedBy 0, colliders old kept, modelsInScene 52; modelSources `new:town-hall`; errors `[]`; views recorded; HUD in shots | Content PASS; **FAIL on exact filenames/paths** (`probe_town-hall.*`, `town-hall_*`) — P2 |

Extra shots opened by eye: `town_hall_{day,night}_phone_390x844.png` (forecourt, 34 m from root, 5.2 m high; full front readable), `town_hall_{front,back,east_side,west_side,roof,three_quarter,three_quarter_east,night}.png` (QA standalone renders), and both line-up shots. All E1-E5 shots listed above were opened by eye.

## 6. Sheet ledger TH-01..TH-35

Targets: heights are absolute metres. Plan positions scale by wall fraction to the built wall W 19.2 m, D 10.9 m (`model x = 9.6 - sheet_x/14.2*19.2` on front/back; side `z = -4.35 + dist/10.4*10.9`). Wall-filling widths scale by 19.2/14.2 = 1.352; person-scale sizes (doors, window bodies, lamps, steps rise) stay absolute. Tolerance: size +-0.15 m or +-10% larger; place +-3% wall length (0.576 m) or +-0.15 m larger; P1 when outside 2x tolerance.

| ID | Ledger target (sheet; scaled model target) | Model measured | Delta / status |
|---|---|---|---|
| TH-01 | Brick body 14.2x10.4; eave 5.6, ridge 8.8; overall gate 8.6 +-10% | 19.8x13.9 (gate pass); eave y 2.95/3.20; ridge y 7.90; top 8.60 | eave -2.40/-2.60 m; ridge -0.70/-0.90 m — **P1** |
| TH-02 | Cornice/eave fascia 0.35 h x 0.45 d all sides; dentils 0.12 at 0.25 c/c | `Cornice_F/B` only, 0.30 h x 0.22 d; no side runs; dentils paint-only on entablature/pediment | missing side cornice/dentil geometry — **P1** |
| TH-03 | Pediment 8.8 w x 3.5 h, base 5.2, apex 8.8 (width scaled 11.9 m) | 11.5 w, base 3.90, apex 8.36, h 4.46 | width OK (-0.40); base -1.30 **P1**; apex -0.44; h +0.96 **P1** |
| TH-04 | Clock dia 1.85, centre y 6.55; Roman quarter numerals + ticks + 10:10 | dia 1.10, centre y 6.90; 12 ticks + hands, no numerals | dia -0.75 **P1**; y +0.35 **P1**; numerals P2 |
| TH-05 | Entablature 9.0 w x 0.7 h at y 4.6-5.3 (width scaled 12.2 m) | 11.5 w x 0.6 h at y 3.30-3.90 | width/h OK; y -1.30/-1.40 **P1** |
| TH-06 | 4 columns, shaft dia 0.46, h 3.60, plinth 0.55, base y 0.72; x centres scaled +-4.60, +-1.83 | 4 columns at +-4.80, +-2.00, width 0.50; heights 2.34 outer / 2.76 inner; bases y 0.96 / 0.54 | x OK; h -1.26/-0.84 **P1**; outer base +0.24 P2 |
| TH-07 | Portico floor 7.6 w x 0.6 h x 2.6 d (width scaled 10.27 m), top 0.72 | `Porch_Slab` 11.50 x 0.54 x 2.00, top 0.54, z -6.35..-4.35 | width +1.23 P2; top -0.18 P2; depth -0.60 **P1** |
| TH-08 | Front steps 7.4 w x 1.2 d, 4 risers at 0.18, top 0.72 (width scaled 9.66 m) | 4.60 w x 0.60 d; 2 steps + slab = 3 risers, top 0.54 | width -5.06 **P1**; depth -0.60 **P1**; 3 vs 4 risers **P1** |
| TH-09 | Double door 2.4 w x 2.4 h, 2 leaves, upper 2x3 glazing each, lower recessed, brass, sill +0.72 | 2 leaves 0.98 w x 2.40 h, opening 2.2 w; 2x2 glazing per leaf; lower 2 recesses, brass; sill 0.54 | glazing 2x2 vs 2x3 **P1**; width OK; sill -0.18 P2 |
| TH-10 | Transom 2.2 w x 0.55 h, 4 lights | absent | **missing — P1** |
| TH-11 | Door surround/pilasters 2.9 w x 3.3 h | no pilasters/surround; only lintel/head | **missing — P1** |
| TH-12 | Front lantern 0.35x0.55, bracket 0.5, centre (x 2.85, y 3.49) | 0.24x0.34 at (1.75, 2.05); straight box arm | x -1.10 P2; y -1.44 **P1**; size/shape P2 |
| TH-13 | 3 front windows 1.6 w x 2.7 h incl trim, y 1.85-4.64, centres x 7.44 / 5.00 / -7.03, all boarded | 3 front at x 8.35 / 6.65 / -7.50; body 1.05x1.85 y 0.95-2.80; trim 1.35x2.13 y 0.83-2.96; all painted boards (L1/L2 3 straight, R1 X+bar) | size/height **P1**; W2 x +1.65 **P1**; W1 +0.91 P2; W3 -0.47 OK |
| TH-14 | Front lintels 1.7x0.25, sills 1.65x0.15, 3 pairs | all lintels/sills 1.35x0.16 / 1.35x0.12 | width -0.35 **P1**; heights -0.09/-0.03 P2 |
| TH-15 | Main gable ridge along width, rise ~3.2, eave overhang 0.45, ridge cap 0.25 w, eave 5.6 / ridge 8.6-8.8 | ridge length 19.8 (OK), rise 4.95 (7.90-2.95), overhangs side 0.30/front 0.55/back 0.40, cap 0.44 w x 0.14 h | eave/ridge/rise **P1**; cap +0.19 P2; side overhang -0.15 P2 |
| TH-16 | 2 gable louvers 0.9x1.1, 8 slats, centre y 7.0 (6.45-7.55), side depth centre 5.2 from front | 2 louvers 0.85x1.05 at y 4.60 (4.075-5.125), z 1.20 (target z 1.10), 6 slats | y -2.40 **P1**; size/z OK; slats 6 vs 8 P2 |
| TH-17 | 1 square roof vent 0.8x0.8x1.0 at plan (x -0.84, z 3.22) | 2 vents: (0.70, 6.36, 3.30) and (-1.50, 6.42, 3.30), 0.66x0.72x0.66 | count +1 **P1**; nearest x -0.66 P2; height -0.28 P2 |
| TH-18 | 1 chimney 0.75x0.75, 1.4 above roof, cap 0.95x0.95x0.12 top 8.6, at (x -5.86, z 4.30) | 2 chimneys at x +-6.80, z 2.40, 0.80x0.80, cap 0.96x0.96x0.14 top 8.56 | count +1 **P1**; east z -1.90 **P1**, x -0.94 P2; extra west |
| TH-19 | Optional TV antenna ~1.0x0.8, rods <=0.02 | absent | P3 optional |
| TH-20 | East 3 windows under Q4: outer pair plain, middle boarded; 1.45 w x 2.7 h; outer centres z -1.31, +4.71 | 3 at z -1.60, 1.30, 4.20; 1.05x1.85; all painted winboard/winboardx | outer z -0.29/-0.51 OK; size/plain-board pattern **P1** |
| TH-21 | West 2 plain windows 1.45 w x 2.7 h at z -1.31, +4.71 | 2 at z -2.20, +0.20; 1.05x1.85; both painted winboardx | W2 z -4.51 **P1**; W1 -0.89 P2; size/plain **P1** |
| TH-22 | Side lintels 1.55x0.25, sills 1.50x0.15; 5 pairs under Q4 (east 3 + west 2) | 5 pairs, all 1.35x0.16 / 1.35x0.12 | width -0.20/-0.15 P2; height -0.09/-0.03 P2 |
| TH-23 | Back 2 windows boarded, 1.6 w x 2.7 h, centres x +5.68, -6.17; W1 3 diagonal planks, W2 2 X planks | 2 at x +5.00, -5.00; 1.05x1.85; both painted 3 straight planks | size/pattern **P1**; B2 x +1.17 **P1**; B1 -0.68 P2 |
| TH-24 | Back lintels 1.7x0.25, sills 1.65x0.15, 2 pairs | 1.35x0.16 / 1.35x0.12 | P2 (same as TH-14) |
| TH-25 | Back door 1.8 w x 2.4 h, green, recessed, brass, sill +0.54, centre x +0.46 | 1.00 w x 2.10 h, y 0.30-2.40, 2 recess panels, brass, centre x 0 | width -0.80 **P1**; height -0.30 P2; sill -0.24 P2; x OK |
| TH-26 | Back surround/head trim 2.1 w x 3.0 h | absent; only lintel 1.30x0.16 | **missing — P1** |
| TH-27 | Back stoop 2.5 w x 0.9 d, 3 risers at 0.18, top 0.54 | 1.40 w x 0.40 d, 1 riser, top 0.30 | width -1.10 **P1**; depth -0.50 **P1**; 1 vs 3 risers **P1** |
| TH-28 | Back lantern 0.35x0.55, mounted 2.4, centre x -2.03 | 0.24x0.34 at (-1.40, 2.05), arm top 2.48 | x +0.63 P2; size/mount/straight arm P2 |
| TH-29 | 1 back-right downspout, dia 0.09, h 5.5, x -9.03, z 6.61, shoe + brackets | 2 runs at x +-9.20, z 6.61, dia 0.12, h 2.60, 2 hoppers | count +1 **P1**; h -2.90 **P1**; position E x -0.17 OK |
| TH-30 | Optional back hose bracket 0.35x0.35, pipe dia 0.05 | absent | P3 optional |
| TH-31 | Stone plinth 0.5 h x 0.10 proud all sides | 0.55 h x 0.14 proud, 4 strips | +0.05/+0.04 OK |
| TH-32 | Boards on 6 windows under Q4 (front 3, east middle, back 2), 4 plain (east outer 2, west 2); 12 front/back planks + 2 east-middle X planks | all 10 windows painted boarded; only 2 window tiles (3 straight planks; X+bar); no plain tile | wrong count/shape/pattern **P1** |
| TH-33 | Kiosk 3.5x2.7x0.55, roof 3.9 w x 0.9 d, board 2.8x1.6, 6 sheets 0.35x0.45 in 2x3, centre x 8.79 | roof 2.60 w x 0.44 d, board 1.86x1.25, centre x 6.65, z -5.44, top 2.62; 6 blank sheets measured 3 col x 2 row | centre -2.14 **P1**; roof w -1.30 **P1**, d -0.46 **P1**; board -0.94 x -0.35 **P1** |
| TH-34 | Base y 0, gap <= 0.020, all inside footprint | paint y 0..8.6, ink y 0..8.63; precheck OK; 87 grounded; bounds inside | OK |
| TH-35 | Optional sparse overgrowth <=0.4 h, no ivy blobs | absent | P3 optional |

## 7. Region tables (5 checks x 2 pts)

### Roof — 2 / 10 (FAIL)

| Check | Score | Measured |
|---|---:|---|
| 1. Gable form, seams, ridge cap, cross-gable portico, no flat roof | 1 | Gable, standing seams, ridge cap and cross-gable present; eave 2.95/3.20 vs 5.6, ridge 7.90 vs 8.6-8.8, rise 4.95 vs 3.2 (P1) |
| 2. Roof attachments TH-16..19 | 0 | 2 chimneys vs 1; 2 roof vents vs 1; louvers y 4.60 vs 7.00; antenna optional absent (P3) |
| 3. Pediment and clock TH-03/04 | 0 | Base 3.90 vs 5.20, apex 8.36 vs 8.80, h 4.46 vs 3.50; clock dia 1.10 vs 1.85 at y 6.90 vs 6.55; no Roman numerals |
| 4. Roof finish G9 / G7 | 0 | Tile min 65, plane mean 103.2, G9 night 35.0 / 73.7% (own clean rect 88.4%) pass; `Roof_Back` 2 tones only = G7 fail |
| 5. Roof shot clean | 1 | No hole/z-fight; old flat roof/flagpole gone; day top-down clean; night shows back slope only at 13.8 deg |

### Doors — 3 / 10 (FAIL)

| Check | Score | Measured |
|---|---:|---|
| 1. Front double door TH-09..11 | 0 | 2x2 glazing vs 2x3; 2.2 vs 2.4 opening; sill 0.54 vs 0.72; transom missing; surround missing |
| 2. Portico floor + front steps TH-07/08 | 0 | Slab top 0.54 vs 0.72, depth 2.00 vs 2.60, width 11.50 vs 10.27; steps 4.60 vs 9.66 scaled width, 0.60 vs 1.20 depth, 3 vs 4 risers |
| 3. Side walls no side doors; 2 openings / 3 leaves | 2 | No side doors; front pair (2 leaves) + back single (1 leaf) |
| 4. Back single door/stoop TH-25..27 | 0 | Door 1.00x2.10 vs 1.80x2.40, surround missing; stoop 1.40x0.40 single riser 0.30 vs 2.50x0.90 3 risers 0.54 |
| 5. Lamps and hardware TH-12/28/30 | 1 | Both lamps are geometry with arms, no paint-only; front (1.75,2.05) vs (2.85,3.49) P1; back x -1.40 vs -2.03 P2; boxes straight not gooseneck; hose bracket optional missing P3 |

### Walls — 2 / 10 (FAIL)

| Check | Score | Measured |
|---|---:|---|
| 1. Brick field, 3 value bands, clean joints, no ivy/belt, all sides | 2 | Brick tiles clean running bond with 3 tones + mortar; no belt/ivy geometry; all four walls brick |
| 2. Stone trim TH-02/14/22/24/31 | 0 | Plinth 0.55 OK; **side cornice missing** (no side runs, dentils paint-only); lintels/sills 1.35x0.16/0.12 vs 1.55-1.70x0.25/0.15 |
| 3. Windows and gable louvers TH-04/13/16/20/21/23 | 0 | All 10 windows 1.05x1.85 at y 0.83-2.96 vs 1.45-1.60x2.70 at y 1.85-4.64; all painted boarded; front W2 +1.65, west W2 -4.51, back W2 +1.17; louvers y 4.60 vs 7.00; clock dia 1.10 |
| 4. Attachments and ink TH-29/30/33 | 0 | Kiosk x 6.65 vs 8.79, roof 2.60x0.44 vs 3.9x0.9, board 1.86x1.25 vs 2.8x1.6; 2 downspouts 2.60 h vs 1 x 5.50 h; UV median 1.000 / max 1.324 pass; ink growth 0.0450 edge (P3); hose optional absent (P3) |
| 5. Lettering, paint, finish C13 | 0 | No lettering; 6 blank sheets OK; side cornice missing; `Roof_Back` 2 tones; board pattern wrong; front door glazing 2x2 vs 2x3; atlas min 50 / mean 107.155 pass |

### Ground — 6 / 10 (FAIL)

| Check | Score | Measured |
|---|---:|---|
| 1. Base contact y 0, no floating, plinth all sides | 2 | min y 0 (paint/ink); precheck OK; 87 grounded; plinth all sides |
| 2. No baked ground pad; geometry inside rect | 2 | No terrain/road/apron/grass/weeds geometry; paint x +-9.9, z +-6.95; kiosk and steps inside |
| 3. Steps and thresholds TH-08/27/33 | 0 | Front 3 risers top 0.54 vs 4 risers 0.72; back 1 riser 0.30 vs 3 risers 0.54; widths 4.60/1.40 vs 9.66/2.50; kiosk posts grounded OK |
| 4. Footprint and origin G11 | 2 | 19.8x13.9x8.60 in 18-22 x 12.6-15.4 x 7.74-9.46; origin x/z 0, min y 0; ink inside window |
| 5. Night street shot base line | 0 | Town hall hidden behind trees/player at 63 m / 59.6 deg off front; base line not visible; own G9 back-plane numeric passes |

## 8. Must-fix list

### P1 — hard gate fail, missing must-have, wrong count/shape, or off place > 2x tolerance

1. **[roof/atlas] `Roof_Back` tile rect (642,398)-(962,440):** 320x42 has only 2 RGB tones `(184,112,84)` / `(116,64,44)` — no mid/dark band, no hatch; **TH-15/G7**. Paint 3 bands (use 184/152/116 ramp like `Roof_Front`) + ordered hatch on dark only; keep tile min >= 60, mean >= 95, plane mean 103.2, G9 night median 35.0 / 73.7% > 18.
2. **[roof] Main roof/wall vertical frame:** eave y 2.95/3.20 vs 5.6 m, ridge y 7.90 vs 8.6-8.8 m, rise 4.95 vs 3.2 m; **TH-01, TH-15**. Raise wall top/eave to 5.6 m, ridge to 8.6-8.8 m; move windows, trim, louvers, cornice, downspouts and portico up with it; keep overall top in 7.74-9.46 m.
3. **[roof] Roof attachments:** 2 chimneys vs 1 (**TH-18**) and 2 roof vents vs 1 (**TH-17**); louvers at y 4.60 vs 7.00 (**TH-16**). Keep one chimney 0.75x0.75 at (x -5.86, z 4.30), cap 0.95x0.95x0.12 top 8.6; one vent 0.8x0.8x1.0 at (x -0.84, z 3.22); two louvers 0.9x1.1, 8 slats, centre y 7.00.
4. **[roof] Pediment and clock:** pediment base y 3.90 vs 5.20, height 4.46 vs 3.50, apex 8.36 vs 8.80; clock dia 1.10 vs 1.85 at y 6.90 vs 6.55, no Roman numerals; **TH-03, TH-04**. Set base 5.20, apex 8.80, clock dia 1.85 at y 6.55 with XII / III / VI / IX numerals, ticks and 10:10 hands.
5. **[doors] Front door assembly:** upper glazing 2x2 (4 panes per leaf) vs 2x3; opening 2.2 vs 2.4 m wide; sill 0.54 vs 0.72; transom 2.2x0.55 (4 lights) missing; surround 2.9x3.3 missing; **TH-09, TH-10, TH-11**. Build 2.4x2.4 pair with 2x3 glazing per leaf, 4-light transom, and 2.9x3.3 surround/pilasters.
6. **[doors] Portico and front steps:** entablature y 3.30-3.90 vs 4.6-5.3; columns h 2.34/2.76 vs 3.60; porch slab top 0.54 vs 0.72, depth 2.00 vs 2.60; steps 4.60 w x 0.60 d, 3 risers vs 9.66 m scaled width (7.4 sheet) x 1.20 d, 4 risers; **TH-05, TH-06, TH-07, TH-08**. Rebuild platform top 0.72, columns 3.60 m (bases 0.72), entablature 4.6-5.3, 3 steps + platform = 4 risers at 0.18, width 9.66, depth 1.20.
7. **[doors] Back door and stoop:** door 1.00x2.10 vs 1.80x2.40, surround 2.1x3.0 missing, stoop 1.40x0.40 top 0.30 one riser vs 2.50x0.90 top 0.54 three risers; **TH-25, TH-26, TH-27**. Build 1.8x2.4 door with surround, and 3-riser stoop 2.5 w x 0.9 d with sill +0.54.
8. **[doors] Wall lanterns:** front at (1.75, 2.05) vs (2.85, 3.49); back x -1.40 vs -2.03; bodies 0.24x0.34 vs 0.35x0.55; straight arms vs gooseneck; **TH-12, TH-28**. Move front to (2.85, 3.49), back to x -2.03 mounted 2.4, size 0.35x0.55, gooseneck arms 0.5.
9. **[walls] Tall windows:** all 10 painted boarded (root cause: `window_tile` returns only when `boarded` is falsy; style string `"window"` is truthy and falls into the winboardx branch); body 1.05x1.85 at y 0.83-2.96 vs 1.45-1.60 w x 2.70 h at y 1.85-4.64; front W2 x 6.65 vs 5.00 (+1.65 m), west W2 z 0.20 vs 4.71 (-4.51 m), back W2 x -5.00 vs -6.17 (+1.17 m); **TH-13, TH-20, TH-21, TH-23, TH-32**. Fix `window_tile` plain branch; build 2.7 m tall windows at y 1.85-4.64; 6 boarded (front 3, east middle, back 2; front W2 2 diagonal, back B1 3 diagonal, B2 2 X) and 4 plain (east outer 2, west 2); front centres x 7.44 / 5.00 / -7.03; west z -1.31 / +4.71; back x +5.68 / -6.17.
10. **[walls] Stone trim:** side cornice missing (only `Cornice_F/B`, 0.30 h x 0.22 d; no side runs, dentils paint-only); all 10 lintels/sills 1.35x0.16 / 0.12 vs 1.55-1.70 w x 0.25 / 0.15; **TH-02, TH-14, TH-22, TH-24**. Add cornice 0.35 h x 0.45 d with dentils on all four eaves; resize lintels/sills to front/back 1.70/1.65, sides 1.55/1.50.
11. **[walls] Notice kiosk:** centre x 6.65 vs 8.79 (-2.14 m); roof 2.60 w x 0.44 d vs 3.9 x 0.9; board 1.86x1.25 vs 2.8x1.6; **TH-33**. Move/resize to ledger; 6 blank sheets 2x3 already correct; keep inside footprint (model W may rise within G11 max 22.0 m; do not edit placement row).
12. **[walls] Back downspouts:** 2 runs at x +-9.20, h 2.60 m, 2 hoppers vs 1 back-right run at x -9.03, z 6.61, dia 0.09, h 5.50 m, one hopper/shoe; **TH-29**. Remove the left run; raise the back-right run to 5.50 m.
13. **[gates/E1] Street shots:** camera 63 m from building / 59.6 deg off front, 67 m from root, eye 2.25 m; town hall hidden by trees/player; **E1**. Retake day/night 390x844 at 2-3 m off the front (-X) wall, eye 1.6 m (cam y ~ root +1.6), full front and HUD in frame.
14. **[gates/E2] Left/right/back shots:** left/right 32.25 m off, 7.00 m high; back 31 m behind, 9.0 m high; trees/black cover; **E2**. Retake 6 shots 390x844 square to each wall, 3-4 m off, eye 1.6 m (cam y = -10.70; e.g. x 2318 / z 2540.6, 2567.4 for sides; x 2328.5 / z 2554 for back).
15. **[gates/E3] Roof shots:** day camera 34.0 m high / 51.3 deg down; night 12.0 m high / 13.8 deg down, back slope only; **E3**. Retake day and night 390x844 at 10-12 m above ground (cam y ~ -1.3), ~45 deg down, all roof surfaces + chimney/vents + portico gable in frame. Back-plane G9 numeric is accepted: own clean rect median 35.0, 88.4% > 18.
16. **[gates/E4] 3/4 shots:** camera 34 m from root, 10.5 m high, behind tree canopy; **E4**. Retake day/night 390x844 at street-level SW corner (eye 1.6 m), matching sheet HERO: front, west side, portico and gable in one frame.
17. **[gates/E5] Line-up:** only town hall, storage-units and library; **fire-station missing**; town hall ~215-222 x ~100-110 px; **E5**. Add fire-station, retake day/night 390x844 with all four buildings fully in frame/unobstructed at same camera distance; keep town hall >= 120x100.

### P2 — must fix; exact deltas

1. **[evidence] Filenames:** use exact bar/ledger names `town-hall_*_390x844.png`, `probe_town-hall.py`, `probe_town-hall.log` (current `town_hall_*`, `probe_town_hall.*`); rename all E1-E6 files and references.
2. **[roof] TH-03/TH-04 small deltas:** pediment apex 8.36 vs 8.80 (-0.44); clock centre y 6.90 vs 6.55 (+0.35); add Roman quarter numerals (XII, III, VI, IX) — currently ticks only.
3. **[roof] TH-06/TH-07 small deltas:** outer column base y 0.96 vs 0.72 (+0.24); porch slab width 11.50 vs 10.27 (+1.23), top 0.54 vs 0.72 (-0.18).
4. **[roof] TH-15 small deltas:** ridge cap width 0.44 vs 0.25 (+0.19); side eave overhang 0.30 vs 0.45 (-0.15); ridge z 1.20 vs roof-eave centre 1.025 (+0.175, P3).
5. **[roof] TH-16/TH-17 small deltas:** louver slats 6 vs 8; nearest roof vent x -1.50 vs -0.84 (-0.66), height 0.72 vs 1.00 (-0.28).
6. **[doors] TH-09/TH-25 small deltas:** front door sill 0.54 vs 0.72 (-0.18); back door height 2.10 vs 2.40 (-0.30), sill 0.30 vs 0.54 (-0.24).
7. **[walls] TH-13/TH-21/TH-23 small deltas:** front W1 x +0.91; west W1 z -0.89; back B1 x -0.68; TH-14/22/24 lintel/sill heights 0.16/0.12 vs 0.25/0.15.
8. **[walls] TH-28 back lantern:** x -1.40 vs -2.03 (+0.63); size 0.24x0.34 vs 0.35x0.55; body y 2.05 vs mounted 2.40; straight arm.
9. **[spec] `models/specs/town-hall.md`** records wrong targets (eave 3.1/ridge 7.9, clock 1.1 no numerals, 2 chimneys/2 vents, 2 downspouts, back door 1.0x2.1, kiosk x 6.65). Update to the ruled values and model after fixes; keep the Q7 old-name mapping.

### P3 — polish / optional

1. **[ink] G3 1-band edge:** max displacement 0.0450 m at edge (1,082 verts clamped, 87 grounded); reduce to <= 0.035 m (target 0.030 m).
2. **[roof] TH-19 optional TV antenna** absent (rear-right slope near chimney).
3. **[walls/doors] TH-30 optional back hose bracket** absent (0.35x0.35, pipe dia 0.05, x near right corner, y 1.9-2.2).
4. **[ground] TH-35 optional light overgrowth** absent (sparse tufts/paint <=0.4 h at plinth/steps, inside footprint only).
5. **[roof] C8 ridge centring:** model ridge z 1.20 vs eave midpoint z 1.025 (+0.175 m; inside tolerance, not a fail).
6. **[renders] Cleanup:** tracked 1600x900 `lineup_day.png` and `lineup_night.png` are extras, not E5 evidence; keep out of scoring or remove.

## 9. Run / read / not run

Ran in the cloud workspace on PR head `0ff54c8f`:

- `git diff --name-status 7640b139...0ff54c8f`, `git diff --check`: 47 files, no forbidden path, clean.
- `python3 models/town-hall/build/precheck_layout.py`: `PRECHECK_OK`.
- `python3 tools/check_model_spec.py models/specs/town-hall.md`: PASS 1/1.
- `PYTHONPATH=.game-cleanup/src python3 tools/verify_rebuild.py`: 14 checks, 10 PASS, 0 FAIL, 4 WARN, exit 0.
- Own Python measurements from `models/town-hall/town-hall.glb` and its embedded image: node/mesh/material counts, bytes and SHA, paint/ink bounds, embedded atlas equality, 1024 RGB, PIL L min/max/mean and Rec.709, per-tile roof min/mean, `Roof_Back` tones, UV anisotropy (4,492 tris, median 1.000, max 1.3238, p99 1.3171, 116 > 1.2, 0 > 1.5/2.0; max at area >= 0.5 m2 = 1.2656), ink material, G9 night masks on three rects, window-tile hashes, notice-sheet grid, line-up pixel mask.
- Opened by eye: E1-E5 day/night shots, `town_hall_{day,night}_phone_390x844.png`, `town_hall_{front,back,east_side,west_side,roof,three_quarter,three_quarter_east,night}.png`, and atlas tile zooms (door leaf, back door, notice board, pediment).

Not run / blocked:

- `models/town-hall/build/audit_live.py` was not run: no `bpy`/Blender in this cloud VM. The committed `models/town-hall/build/audit.log` reports 11/11 PASS; it is read as a log, not counted as my run.
- Direct Drive sheet download failed (HTTP 403 `SignatureDoesNotMatch`); the sheet WebP was not re-opened this turn. Sheet targets come from the committed ledger's measured pixel boxes; model/atlas/shot values are measured directly.
- PR #325 was not merged; bar doc was not changed.

## 10. Skills used

- `create-game-assets`: asset contract, embedded atlas/style checks, provenance and file-scope checks.
- `gamedev-craft-visual-readability`: 390x844 silhouette, day/night read, value-band and roof-plane checks.
- pstack way (`pstack-agent-direction`): goal first, measure before judging, adversarial checks, proof by running, root-cause notes, plain writing, decision log.

## 11. Decision log

### Sheet conflicts C1-C15

| ID | Ruling |
|---|---|
| C1 | Gate window wins: keep W 19.8 / D 13.9 inside 18.0-22.0 x 12.6-15.4 m. Scale wall-filling x/z by wall fraction; keep person-scale heights/sizes absolute. Model passes W/D/*height gate*; opening sizes/places do not. |
| C2 | Overall top gate 7.74-9.46 m (sheet 8.6). 7.9 m is the side eave line, 3.1 m the secondary datum only; drop the duplicate 8.6 label. Do not use the vertically compressed side scale for openings. Front geometry target eave 5.6, ridge 8.6-8.8. Model top 8.60 passes overall gate; eave 2.95/3.20 and ridge 7.90 fail TH-01/TH-15. |
| C3 | Panel scales recorded: front 30.14 x / 31.28 y; side 42.12 x / 19.24 y; back 31.06; roof plan 35.28 x / 23.27 y. Heights from height lines/absolute metres; front scale for person-scale heights. |
| C4 (Q2) | Sheet gable roof wins over the bar's fire-station flat-roof wording. Build gable roof, 2 gable louvers, 1 square roof vent, 1 brick chimney. Old flat roof, 4 vents, flagpole stump dropped; old names mapped. |
| C5 (Q4) | Front elevation wins: 3 front windows at sheet x 1.6 / 3.4 / 12.3 m (model x 7.44 / 5.00 / -7.03), all boarded; drop the extra plain right-bay window. |
| C6 (Q4) | Q4 ruling overrides provisional C6: priority FRONT > SIDE/BACK elevations > HERO 3/4 > REAR > notes. East gets 3 windows (outer pair plain, middle boarded); west 2 plain. Total 10 windows; TH-20 count 3; TH-22 becomes 5 side pairs; TH-32 boarded set becomes 6 windows (front 3, east middle, back 2), 4 plain; 12 front/back planks + 2 east-middle X planks = 14. Model count 10 matches, finish/pattern does not. |
| C7 | Back elevation wins: 2 boarded tall windows + 1 green single door + 1 lantern + 1 downspout right corner; REAR 3/4's 3-window back wall dropped. |
| C8 | Centred ridge at 5.2 m depth; 0.7 m plan offset is drawing drift. Model ridge z 1.20 vs eave midpoint 1.025 (+0.175 m, P3). |
| C9 | Front elevation wins for pediment/entablature width: 8.8 m pediment -> 11.9 m scaled; 9.0 m entablature -> 12.2 m scaled; model 11.5 m is inside tolerance. Roof plan wins for cross-gable running to main ridge; dimension-guide 2.6 m porch depth is absolute. Model depth 2.0 fails. |
| C10 | Person-scale: steps 0.18 rise, door 2.4 m; platform 4 risers = 0.72 m; columns 3.6 m; entablature 0.7 m at 4.6-5.3 m. 3.1 m is datum only. Model heights compressed (2.34/2.76 columns, 3.30-3.90 entablature, 0.54 platform). |
| C11 (Q7) | Old-only flat roof/4 vents, flagpole stump, belt course, sandbags, roof notice slab, 4 front windows dropped; 29 old names kept as empties or documented mapping. Freestanding kiosk built front-left (wrong place/size). |
| C12 (Q6) | Ivy omitted (dirty helper); weeds only sparse clean paint/tufts on building or inside footprint. Model has no ivy blobs, no ground pad; optional overgrowth absent (P3). |
| C13 (Q5) | Clock Roman quarter numerals, ticks and 10:10 hands are allowed clock flat art; notice papers blank; no other lettering; "ledger window" is not a distinct drawn feature (no unique geometry/lettering). Model has ticks/hands but no numerals (P2); 6 blank sheets and no lettering pass. |
| C14 | Kiosk form/place per sheet: 3.5x2.7 kiosk, 3.9x0.9 roof, 2.8x1.6 board, 6 blank sheets, centre x 8.79. Model built kiosk with 6 sheets but centre x 6.65 and smaller size (P1). |
| C15 (Q2) | Roof attachments per sheet: 2 gable louvers, 1 square roof vent, 1 brick chimney; antenna optional. Model has 2 chimneys and 2 vents (P1); antenna absent (P3). |

### Open questions Q1-Q7

- **Q1:** Keep the current G11 window (old model 20x14 and README 20x14, +-10% = W 18.0-22.0, D 12.6-15.4). Do not shrink to the 14.2x10.4 sheet; scale wall fractions. The built 19.8x13.9 passes.
- **Q2:** Sheet gable form wins; G9 is measured on the gable roof planes/tiles and portico roof tile, not a flat roof top. G9 numeric passes (roof tiles min 65, mean 103.2, night 35.0 / 73.7% > 18).
- **Q3:** Overall top gate is 7.74-9.46 m (sheet 8.6). 7.9 m is read as the side eave label; 3.1 m is the secondary datum only. Side-panel vertical scale is not used for openings. Front elevation eave 5.6 / ridge 8.6-8.8 remains the geometry target for TH-01/TH-15; model eave/ridge fail spec even though top 8.60 passes the height gate.
- **Q4:** Priority FRONT > SIDE/BACK elevations > HERO 3/4 > REAR > notes. Front 3 windows all boarded; east 3 windows with middle boarded and outer pair plain; west 2 plain; back 2 boarded + door. Total 10 windows. This corrects provisional C6/TH-20 and updates TH-22 to 5 side pairs and TH-32 to 6 boarded / 4 plain.
- **Q5:** Clock numerals/ticks/hands are allowed clock art; no ledger-window geometry or lettering is needed. Model missing Roman numerals (P2).
- **Q6:** Ivy is omitted; weeds limited to sparse paint/tufts inside footprint; no dirty helpers. Model clean; optional overgrowth absent (P3).
- **Q7:** Documented mapping satisfies G14: 13 old names kept exactly, 16 mapped in `models/specs/town-hall.md`; all 29 accounted, 105 nodes = root + 102 part empties + 2 mesh nodes, old geometry gone.

### Runner open items (a)-(d)

- **(a) Night roof shot on back plane:** Acceptable for the G9 number — G9 asks for the Night preset no-lift roof-plane median, and the back plane passes (median 35.0, 73.7% > 18 in runner rect; 88.4% in own clean rect). Front slope ambient-only is a real night-read note, not a G9 fail. The E3 night camera itself is still nonconforming (12.0 m high, 13.8 deg down, back plane only, no chimney/vents/all surfaces) and must be retaken.
- **(b) Probe save prefill with default seed 439041101:** Acceptable. It uses the game default seed to force clear weather, does not edit placement data, and does not hide a base-night failure: the Night preset no-lift still applies and the measured G9 pass is genuine. No issue.
- **(c) Local `.git/info/sparse-checkout` edit:** Local-only and absent from the 47-file PR diff; PR head tracks 31 renders. Same pattern as the fire-station; no PR issue.
- **(d) Five stale untracked PNGs in `renders/town-hall/`:** At PR head there are 0 untracked files in `renders/town-hall/` (31 tracked). They are not in the PR; leave them out. No issue.

### Waivers and skips

- No waivers on record. Optional skips: TH-19 TV antenna (P3), TH-30 back hose bracket (P3), TH-35 overgrowth (P3), C8 ridge drift (P3). No other skip >= 0.20 m is waived.
