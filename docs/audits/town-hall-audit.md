# Town-hall audit (new bar) — fix pass 1 re-audit

- **Audited:** PR #325, branch `model/town-hall-new-bar`, head `654e651332b62ceb00e5adfd574e511d18dc7a7f`, base `feat/rogersville-skate-world` (`f45c92cd03a993c330d20cbb7e97af2068cb1657`, contains the first audit). One model: `town-hall`.
- **Ledger:** `docs/audits/town-hall-ledger.md` at base (closed rulings 20 Dec 2026, see Addendum). **Bar:** `docs/building-audit-bar.md` at base; amended 20 Dec 2026 by Section 5 and Section 8.2 (camera-arm evidence ruling).
- **PR state:** open, not merged. This audit PR is docs-only.
- **Sheet:** Drive `roger-town-hall-the-ledger-ref-sheet.webp` (id `1rP4iM8l1A7ior2ZhSPuK-GMnj0bqM_Mi`, 797,596 B, 1792 x 1344). Direct download failed with HTTP 403 `SignatureDoesNotMatch` on the prior audit and was not retried; sheet targets come from the committed ledger pixel boxes. Model, atlas and render values below are my own measurements on head `654e6513`.

## 1. Verdict

**FAIL / BLOCKED — 6 / 10.** Fix-pass-1 must-fix: **4 P1** (three were blocked evidence items), 5 P2, 6 P3. Hard evidence E2 left/back, E3 front slope/pitch and E4 failed under the old bar, so gates are 0. The window X-board pattern fails on three windows (worker-actionable). Do not merge PR #325.

**Post-ruling status (20 Dec 2026):** bar Section 8.2 closes the three evidence P1s as bar defects. **Only one model P1 remains: TH-32.** See Addendum below.

**Target correction:** the previous audit's pediment height target **3.50 m was wrong**. Base 5.20 to apex 8.80 is **3.60 m**. Corrected in TH-03 and C3/TH-03 below.

## Addendum (20 Dec 2026) — evidence-gate ruling and closed ledger items

Bar amended by Section 5 and Section 8.2. Under that ruling:

- Evidence P1 items 2-4 in Section 8 are **closed as evidence-bar defects, not model defects**. The new camera arms are in bar Section 5.1; the resolved town-hall set is in bar Section 5.2. Retake E2/E3/E4 at those arms for a future evidence pass. Frozen dressing is shown and logged; QA day renders and the atlas prove finish/form.
- **Only one model P1 remains: TH-32** X-board pattern on `Win_Front_R1`, `Win_E2`, `Win_B2`.
- **Ledger closed:** (a) TH-15 ridge cap 0.44 m vs sheet 0.25 m is **P2, not P1** (+0.19 m, inside 2x size tolerance); (b) E6 underscore filenames `probe_town_hall.*` / `town_hall_*` are **P2** (content PASS), not gates 0; (c) TH-03 pediment target is **3.60 m** (base 5.20, apex 8.80; 3.50 corrected in this doc and in the ledger).
- Numbers in this doc that bar Section 5.2 depends on: `C=(2318,-12.302,2554)`; W 20.10, D 14.40, Ww 19.20, Dw 9.70, eave 5.60, H 8.80, Lf 3.85, Lp 7.20, Lw 3.15, Lb 6.55; pediment 3.60. They match bar Section 5.2. Bar Section 5.2 also resolves E1-close to look (2314.85, -9.502, 2554.00) at the front wall centre; that replaces the historical look (2318.00, -9.30, 2554.00) in Section 5.1.
- Fix-pass-1 score table and region scores (roof 9, doors 10, walls 8, ground 10) stand as the merged record. Verdict stays FAIL until TH-32 and the cheap text/size fixes land.

## Owner ruling (20 Dec 2026) — E5 line-up size gate

Bar Section 5.1 (E5 row), Section 5.2 (town hall) and Section 5.3 now carry the owner ruling (docs PR off `fec2f101`). The 390x844 120 x 100 px size gate applies to the audit target's own evidence shots only. It never applies to the other named buildings in the line-up. **This clause replaces the old per-building 120 x 100 requirement for companions.** The line-up gate is: one camera and one distance for every named building; every named building fully in frame and unobstructed; no building's box overlapping another building's box; the audit target itself at least 120 px wide; every box logged with the camera position, look, height, distance, angle, fov, presets and weather, day and night; lights match the game sky (day about `[-40, 78, -85]`; night about `[42, 60, 78]`, sky `0x0c1826`). A clipped or overlapping building is a real fail; a small companion building is not. The E5 row above scored the town hall itself at 205 x 102 px; companion size is not a fail under this clause.

## 2. Score table

| Part | Score | Reason |
|---|---:|---|
| gates | 0 / 2 | E1 and E5 pass with rulings; E2, E3 and E4 fail (tree-blocked, too low pitch / front slope missing), so the evidence set is incomplete. G3 ink growth 0.0450 m would cap gates at 1 anyway. G1-G14 pass; G15 count/size/place passes with TH-32 pattern P1. |
| spec | 1 / 2 | All 17 P1 geometry/count/place fixes measured in; TH-03 corrected target 3.60 passes; kiosk 8.10 and W2 +0.20 ruled acceptable. TH-32 X-board shape is wrong on 3 windows (P1); ridge cap +0.19 m and stale spec prose (3.50, R1 "3 straight") are P2. |
| style | 2 / 2 | Form language right, 3 flat value bands + clean ordered hatch on dark only, zero dirty helpers, every tile >= 3 colours, roof min 62, UV median 1.000 / max 1.3171 (<= 1.2 / <= 2.0). |
| paint | 2 / 2 | One embedded 1024 RGB atlas identical to loose PNG; PIL L min 49 / mean 104.633 (0 px < 44); roof mean 100.2; G9 night 35.0 / 83.0% > 18 (PIL L) and 35.06 / 84.1% (Rec.601); 6 blank sheets; no baked light. |
| form | 1 / 2 | At 390x844 day and night the street shots read as a brick civic hall (pediment clock, 4 columns, gable, kiosk). Four sides are finished in atlas + QA renders; line-up shows all four buildings, town hall 205 x 102 px. Real-game 3/4 is blocked by a tree and the real-game roof shot shows the rear slope only, so the 2-band landmark/roof evidence is not met. |

**Total: 6 / 10 — FAIL (also BLOCKED on evidence).**

### Region scores (5 checks x 2 pts)

| Region | Score | Summary |
|---|---:|---|
| Roof | 9 / 10 | Gable, 4 roof parts, 3 bands + hatch, 1 chimney, 1 vent, louvers, pediment 3.60, clock 1.85 with numerals all pass; real-game E3 shows rear slope only (-1). |
| Doors | 10 / 10 | Front 2 x 1.18 x 2.40 leaves, 2x3 glazing each, 4-light transom, 2.9x3.3 surround, 4-riser 9.66 m stair, slab top 0.72, back 1.8x2.4 door + 2.1x3.0 surround + 3-riser 2.5x0.9 stoop, both lanterns at ruled places. |
| Walls | 8 / 10 | Brick/plinth/cornice/lintels/sills/count/plain windows fixed; TH-32 sideways-V X boards on front R1, east E2, back B2 (-1 check 3, -1 check 5). |
| Ground | 10 / 10 | Base y 0, plinth all sides, no ground pad, all inside footprint, steps/stoop/kiosk grounded, origin centred, night street base line reads. |

## 3. PR file check

`git diff --name-status f45c92cd...654e651332b62ceb00e5adfd574e511d18dc7a7f`: **57 files**, 3,269 insertions / 2,076 deletions. `git diff --check` clean.

| Group | Files | Verdict |
|---|---:|---|
| `renders/town-hall/*` | 41 | allowed |
| `models/town-hall/*` | 12 | allowed; build scripts, logs, paint PNG, blend, GLB |
| `models/specs/town-hall.md` | 1 | allowed |
| `models/manifest.json` | 1 | allowed; town-hall bytes 687,128 |
| `models/README.md` | 1 | allowed |
| `COORDINATION.md` | 1 | allowed |

- No `web/` file. No placement/layout data edit (`models/town-hall/build/layout.py` is the allowed build script, not `data/` layout). No `data/game/building_overrides.json`. No `MODEL_IDS` edit. No other model or its renders touched.
- `renders/town-hall/` at PR head: 41 tracked files, 0 untracked files.

## 4. Hard gates (own measurement)

| # | Measured | 2-band target | Result |
|---|---|---|---|
| G1 | 2 materials: `mat_town-hall` + `TownHall_ink`; 109 nodes = root + 106 part empties + 2 mesh nodes | exactly 2 | PASS |
| G2 | 2 meshes, 2 primitives, 2 draws | 2 | PASS |
| G3 | sRGB (42,28,20); metallic 0, specular 0, roughness 1, culling on, no `COLOR_0`; max growth 0.0450 m at edge (0 > 0.045, 3,782 > 0.035, 515 <= 0.001) | growth <= 0.035 (cap 0.045), 0 hull fail | PASS contract / 1-band edge — P3 |
| G4 | paint tris 4,324 | 3,000-5,500 | PASS |
| G5 | total tris 4,324 + 4,324 = 8,648 | <= 16,000 | PASS |
| G6 | 687,128 B; SHA-256 `69d3b845c50cc529feab3289e1035068edaab3d94298c0145fe5a841045b85f6`; plain GLB | < 1,228,800 B, plain | PASS |
| G7 | embedded 1024x1024 RGB 32,695 B identical to loose PNG; all 106 tiles >= 3 unique colours; `Roof_Back_A/B/C` 3 bands + hatch (minL 62; means 100.18 / 100.86 / 100.19); 0 dirty helpers; clean ordered hatch | 3 bands every material tile; 0 broad tiles < 3 tones | PASS |
| G8 | embedded atlas PIL L: min 49, max 210, mean 104.633; 0 px < 44; Rec.709 min 48.10, max 209.60, mean 103.37 | min >= 44, mean 100.0-110.0 | PASS |
| G9 | roof tiles minL >= 62; means Roof_Front 100.04, Back_A 100.18, Back_B 100.86, Back_C 100.19, Portico 101.15, Notice 100.18, Ridge 99.49; main roof area-weighted 100.2; night roof plane rect (20,295)-(370,400): PIL L median 35.0, 83.0% > 18; Rec.601 median 35.06, 84.1% > 18 | tile min >= 60, mean >= 95; night median >= 22, >= 55% > 18 | PASS |
| G10 | no words/letters on any side; clock XII/III/VI/IX + 12 ticks + 10:10 hands; notice sheets blank | clock art only; no other lettering | PASS |
| G11 | paint bounds x -10.05..10.05, y 0..8.80, z -7.20..7.20 = 20.10 x 14.40 x 8.80 m; ink x -10.080..10.080, y 0..8.830, z -7.231..7.231; origin x/z 0.000, min y 0 | W 18.0-22.0, D 12.6-15.4, top 7.74-9.46, origin +-0.002 | PASS |
| G12 | no terrain/road/apron/grass geometry; precheck OK; all paint inside footprint; kiosk roof flush at x 10.05; 106 hull parts min dim >= 0.064 m; gaps <= 0.020 | no geometry outside rect | PASS |
| G13 | front/back/east/west have brick, 0.55 plinth, 0.35x0.45 cornice run + painted dentils, lintels/sills and ink; QA day side renders finish all four; back unlit at Noon/Night is the allowed page-lighting note | every side finished | PASS |
| G14 | root + `TownHall_Paint` + `TownHall_ink`; 29 old names: 13 exact + 16 documented mapped in spec; manifest town-hall bytes 687,128; probe warnings `[]`, active anchor [2318,-2554], footprint [20,14] | all 29 kept/mapped; manifest new | PASS (Q7) |
| G15 | TH-01..TH-34: counts/sizes/places pass; TH-03 corrected target 3.60 passes; kiosk 8.10 and W2 +0.20 ruled in tolerance; ridge cap +0.19 P2; TH-32 X-board shape P1 (3 windows sideways V) | every must-have at count/size/place; conflicts resolved | PASS count/size/place; TH-32 shape P1 tracked in spec/verdict |

## 5. Evidence set E1-E6

| # | File(s) / fields | Exists / size | Camera / content measured | Result |
|---|---|---|---|---|
| E1 | `town_hall_{day,night}_street_390x844.png` | yes, 2 x 390x844 | cam (2282, -10.70, 2554), look (2318, -7.90, 2554), eye 1.602 m, 36.0 m from root, 32.85 m off front wall face, 32.15 m off front roof eave; full 20.1 m front at 34.7 deg hFOV fits exactly edge-to-edge. Extra front_close cam (2308.30, -10.70, 2554) look (2318, -9.30, 2554), 2.50 m off frontmost stair/portico plane (6.55 m off wall), eye 1.602 m, door/surround/transom close. Both day/night shots opened by eye: full front reads, HUD visible | **PASS with ruling** — 2-3 m off front wall is geometrically impossible at 34.7 deg hFOV; 36 m + eye 1.6 m + 2.5 m extra accepted |
| E2 | `town_hall_{day,night}_{left,right,back}_390x844.png` | yes, 6 x 390x844 | left/right cam (2318, -10.70, 2540.90)/(2318, -10.70, 2567.10), look (2318, -9.70, 2554), 3.50 m off side wall planes 2544.40/2563.60, eye 1.602 m, square (aimed up 16 deg); back cam (2327.80, -10.70, 2554), look (2318, -9.70, 2554), 3.25 m off back wall 2324.55, eye 1.602 m. At 3.5 m the frame holds only 2.19 m of wall (2.03 m back). Opened by eye: left day blocked by dark tree (little wall), left night green tree; back day black shadow side (allowed G13 lighting note), back night dark; right day 2.2 m close brick/window slice, right night near-black | **FAIL / BLOCKED** — metric cameras correct, content blocked (left, back, unlit right night); QA side renders custom-light, not a bar E2 shot |
| E3 | `town_hall_{day,night}_roof_390x844.png` | yes, 2 x 390x844 | cam (2338, -1.30, 2564) look (2318, -8.30, 2554): 11.00 m above ground (in 10-12 m), 22.36 m horizontal, pitch **17.4 deg down** (not ~45 deg). Opens by eye: rear/east slope, ridge, 1 chimney, 1 vent, trees in foreground; front slope hidden. Roof pitch is 30.3 deg front / 30.5 deg back; from 11 m high the front slope is visible over the ridge only within 3.74 m of the ridge (2.2 m above ridge / tan 30.5 deg), while framing 20.1 m width needs >= 32.2 m | **FAIL / BLOCKED** — pitch wrong and front slope not shown; E3 arms (10-12 m high, ~45 deg down, all roof surfaces + chimney/vents) cannot all hold at 34.7 deg hFOV |
| E4 | `town_hall_{day,night}_34_390x844.png` | yes, 2 x 390x844 | cam (2282, -10.70, 2532), look (2318, -8.10, 2554), eye 1.602 m, 42.19 m from root, 32.85 m off front wall, 31.4 deg off front axis. Opened by eye: large central tree covers the facade day and night; only a sliver of roof/brick at left edge | **FAIL / BLOCKED** — SW 3/4 blocked by world tree |
| E5 | `town_hall_{day,night}_lineup_390x844.png` | yes, 2 x 390x844 | opened by eye: all four buildings visible both presets (fire-station top-left, library top-right, storage mid-right, town hall centre). Own pixel bbox against ground (threshold >20, x 85..295, y 394..499): day x 91..295, y 394..495 = **205 x 102 px**; night x 91..295, y 394..495 = **205 x 102 px** (rows 390-393 are the storage units; excluded) | **PASS** (>= 120 x 100; 2 px height margin; worker 213.8x107.0 is the 3D AABB projection) |
| E6 | `probe_town_hall.py`, `probe_town_hall.log` | yes, underscore names | real game probe: GLB URL 200, 687,128 B, SHA `69d3b845...`; active anchor [2318,-2554], yaw 90, footprint [20,14], clear [32,30], pad 1; warnings `[]`, inactive `[]`, removedBy 0/0, colliders old kept, modelsInScene 52, modelSource `new:town-hall`; errors `[]`; 20 views with cameras; HUD in shots | Content **PASS**; exact bar filenames fail — **P2** |

Opened by eye this turn: E1 street day/night + street_close day/night + front_close day/night; E2 left/right/back day/night + all three `_wide_` day shots + wide night shots; E3 roof day/night; E4 34 day/night; E5 line-up day/night; phone day/night; QA `town_hall_{front,back,west_side,east_side,roof,three_quarter,three_quarter_east,night}.png`; atlas/pediment/window crops (front R1 X tile, front L1 straight tile, plain E1 tile, front door, pediment clock).

### 5.1 Blocked evidence ruling and exact cameras (fix-pass-1 record; superseded by bar Section 8.2 and bar Section 5.1/5.2 cameras)

**Ruled 20 Dec 2026:** under bar Section 8.2, the E2/E3/E4 fail labels in this subsection are closed as evidence-bar defects. Use the arms in bar Section 5.1/5.2. This subsection stays as the historical fix-pass-1 record.

**E2 left/back — real fail of the evidence set (acceptable limit only for model finish, not for E2).** The probe cameras are the exact bar metrics and need no change: left (2318, -10.70, 2540.90) look (2318, -9.70, 2554); right (2318, -10.70, 2567.10) look (2318, -9.70, 2554); back (2327.80, -10.70, 2554) look (2318, -9.70, 2554). World trees block left; back is unlit at both presets (allowed as a G13 lighting note, not a model fail). Replacement QA renders (`west_side`, `back` 1100x760/1400x800, ortho, custom sun/world) are **not enough** as E2: not 390x844, not the real game, not the game Noon/Night presets. To sign off, either (1) allow a probe-only in-memory hide of the forest/tree layer (no `web/` or layout edit) and retake the same six cameras, or (2) record a written owner waiver and accept QA 390x844 day/night renders at those cameras with game presets (Noon exposure 0.94; Night no lift). If a full side is wanted instead of a 2.2 m slice, the bar's 3-4 m off rule must change; full 9.7 m side at 34.7 deg hFOV needs >= 15.54 m off wall: left (2319.70, -10.70, 2528.86) look (2319.70, -6.50, 2544.40); right (2319.70, -10.70, 2579.14) look (2319.70, -6.50, 2563.60); back (2356.72, -10.70, 2554) look (2324.55, -6.50, 2554).

**E3 front slope — real fail, plus a bar geometry conflict.** Current camera is metric on height (11.00 m) but only 17.4 deg down (not ~45 deg), so the front slope is hidden behind the ridge. At 10-12 m high and 34.7 deg hFOV the three E3 arms cannot all be met for a 20.1 m roof. Replacement QA `town_hall_roof.png` (1300x1000 ortho) shows both slopes, ridge, chimney, vent, back stoop and both louvers; it is enough to verify roof form/atlas/G9 geometry, **not enough** as E3 (not real-game, not 390x844, custom light). A real-game full-roof ~45 deg camera that works is **pos (2340.80, 26.90, 2576.80), look (2318.00, -5.10, 2554.00)** = 39.2 m above ground, 32.24 m horizontal, 44.8 deg down, 31.2 m from ridge (44.2 deg over the ridge > 30.5 deg slope), frame width 20.1 m — it violates the 10-12 m height arm, so it needs an owner/bar waiver or a bar E3 revision.

**E4 — real fail of the evidence set.** Current SW camera (2282, -10.70, 2532) look (2318, -8.10, 2554) is eye 1.60 m, 31.4 deg off front axis, blocked by a central tree. QA `town_hall_three_quarter.png` / `town_hall_three_quarter_east.png` (1400x860, SW/SE 3/4) show front, side, portico and gable; they are **not enough** as E4 (not 390x844, not real game, custom light). A narrower SW 3/4 that stays outside the flank tree row is unverified from the cloud; candidate: **pos (2278.00, -10.70, 2542.00), look (2318.00, -8.10, 2554.00)** = 1.60 m eye, 41.76 m from root, 36.85 m off front wall, 16.7 deg off front axis. It still needs the probe tree hide or a written waiver + QA 390x844 game-preset render.

**E1 — acceptable limit (owner ruling).** 2-3 m off front wall cannot hold a 20.1 m front at 34.7 deg hFOV. Use cam (2282.00, -10.70, 2554.00), look (2318.00, -7.90, 2554.00), eye 1.60 m (36.0 m from root, 32.85 m off front wall face) for street day/night, plus extra (2308.30, -10.70, 2554.00), look (2318.00, -9.30, 2554.00), 2.50 m off the stair/portico front plane, for front_close day/night.

## 6. Sheet ledger TH-01..TH-35

Targets: heights absolute metres. Plan positions scale by wall fraction to the built body W 19.2 m, D 9.70 m (wall faces x +-9.6, front z -3.15, back z 6.55; stair/portico reach z -7.2, stoop z +7.2). Tolerance: size +-0.15 m or +-10% larger; place +-3% wall length (0.291 m side, 0.576 m front/back) or +-0.15 m larger; P1 outside 2x tolerance. Model z + 0.25 = axis z (origin shift ruling (c)).

| ID | Ledger target | Model measured | Delta / status |
|---|---|---|---|
| TH-01 | Brick body 14.2x10.4; eave 5.6, ridge 8.8; overall 7.74-9.46 | 20.10 x 14.40 bounds; eave 5.60, ridge 8.70, top 8.80 | OK |
| TH-02 | Cornice 0.35 h x 0.45 d all sides; dentils 0.12 at 0.25 c/c | 4 runs 0.35 x 0.45 (F/B 19.2 m, E/W 9.7 m); dentils painted on cornice tiles | geometry OK; painted dentils ruled OK — (f) |
| TH-03 | Pediment 8.8 w x **3.60 h** (base 5.20, apex 8.80); width scaled 11.9 | 11.5 w x 3.60 h x 0.20 thick; base 5.20, apex 8.80 | OK; width -0.40 in tolerance; target corrected 3.50 -> **3.60** — (d) |
| TH-04 | Clock dia 1.85, centre y 6.55; Roman quarter numerals + ticks + 10:10 | nominal 1.85 (cream dial 1.89, outer bezel 2.04); centre y 6.48; XII / III / VI / IX, 12 ticks, 10:10 hands, brass hub | OK; centre -0.07, bezel +0.19 boundary — P3 (code still divides by 3.50) |
| TH-05 | Entablature 9.0 w x 0.7 h at y 4.6-5.3 (width 12.2) | 11.5 x 0.70 x 2.60 at y 4.60-5.30 | width -0.7 inside 10% (1.22) — OK |
| TH-06 | 4 columns, shaft 0.46, h 3.60, plinth 0.55, base y 0.72; x centres +-4.60/+-1.83 | 4 columns +-4.80/+-2.00, 0.50 dia, h 3.60, capitals 0.60x0.28, bases y 0.72 (brick pedestals 0.90x0.72) | OK |
| TH-07 | Portico floor 7.6 w x 0.6 h x 2.6 d (width 10.27), top 0.72 | `Porch_Slab` 10.27 x 0.72 x 2.60, top 0.72, z -6.00..-3.40 | OK |
| TH-08 | Front steps 7.4 w x 1.2 d, 4 risers 0.18, top 0.72 (width 9.66) | 9.66 w x 0.40 x 3 steps + slab = 4 risers, top 0.72, depth 1.20 | OK |
| TH-09 | Double door 2.4 w x 2.4 h, 2 leaves, 2x3 glazing each, lower recessed, brass, sill 0.72 | 2 leaves 1.18 x 2.40 (span 2.36), y 0.72-3.12, 2x3 glazing each, 2 recessed lower panels, brass handles | OK |
| TH-10 | Transom 2.2 w x 0.55 h, 4 lights | 2.20 x 0.55, 4 lights at y 3.12-3.67 | OK |
| TH-11 | Door surround/pilasters 2.9 w x 3.3 h | pilasters 0.25 x 3.30 + head 2.90 x 0.35, overall 2.90 x 3.30 y 0.72-4.02 | OK |
| TH-12 | Front lantern 0.35x0.55, bracket 0.5, centre (2.85, 3.49) | 0.35 x 0.55 at (2.85, 3.49), 0.50 gooseneck arm + drop at y 3.82 | OK |
| TH-13 | 3 front windows 1.6 x 2.7 incl trim, y 1.85-4.64, centres 7.44 / 5.00 / -7.03 | 3 at 7.44 / 5.00 / -7.03; body 1.45 x 2.39 y 2.00-4.39; trim 1.70/1.65 x 0.25/0.15 -> total 2.79 y 1.85-4.64 | size/place OK; R1 board shape P1 (TH-32) |
| TH-14 | Front lintels 1.7x0.25, sills 1.65x0.15, 3 pairs | 1.70 x 0.25 / 1.65 x 0.15, 3 pairs | OK |
| TH-15 | Ridge along width, rise ~3.2, overhang 0.45, ridge cap 0.25 w, eave 5.6 / ridge 8.6-8.8 | ridge length 20.1, rise 3.10, side overhang 0.45, cap 20.1 x 0.14 x 0.44, ridge z axis 1.70 vs eave midpoint 1.675 | cap +0.19 **P2**; rest OK |
| TH-16 | 2 gable louvers 0.9x1.1, 8 slats, centre y 7.0 (6.45-7.55), depth centre 5.2 from front | 2 louvers 0.90 x 1.10, 8 slats, y 6.45-7.55 centre 7.00; depth centre 5.10 from front wall | OK (-0.10) |
| TH-17 | 1 roof vent 0.8x0.8x1.0 at plan (-0.84, axis z 3.22) | 1 vent 0.80 x 0.80 x 1.00 at model (-0.84, 2.97) = axis 3.22, y 7.45-8.45 | OK |
| TH-18 | 1 chimney 0.75x0.75, 1.4 above roof, cap 0.95x0.95x0.12 top 8.6, at (-5.86, axis z 4.30) | 1 chimney 0.75 x 0.75 x 1.73 at model (-5.86, 4.05) = axis 4.30, y 6.75-8.48; cap 0.95 x 0.95 x 0.12 top 8.60 | OK |
| TH-19 | Optional TV antenna ~1.0x0.8 | absent | P3 optional |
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
| TH-30 | Optional back hose bracket 0.35x0.35, pipe 0.05 | absent | P3 optional |
| TH-31 | Stone plinth 0.5 h x 0.10 proud all sides | 0.55 h x 0.14-0.15 proud, 4 strips | OK |
| TH-32 | Boards on 6 windows (front 3, east middle, back 2), 4 plain (east outer 2, west 2); 12 front/back planks + 2 east-middle X = 14; W3/B2/E2 2 X | front L1 3 straight (OK), L2 2 diagonal (OK), **R1 2 planks sideways V not X**; east **E2 sideways V not X**; back B1 3 diagonal (OK), **B2 sideways V not X**; E1/E3/W1/W2 plain; 14 planks total | count/plain OK; **X shape wrong on 3 windows — P1** |
| TH-33 | Kiosk 3.5x2.7x0.55, roof 3.9x0.9, board 2.8x1.6, 6 sheets 0.35x0.45 in 2x3, centre x 8.79 | roof 3.90 x 0.90 (x 6.15..10.05), board 2.80 x 1.60, 6 blank sheets 2x3, centre x 8.10, top 2.75, depth 0.90 | centre -0.69 vs sheet 8.79; ruled OK for origin/R01 — (a) |
| TH-34 | Base y 0, gap <= 0.020, inside footprint | paint y 0..8.80; precheck OK; all inside x +-10.05, z +-7.20 | OK |
| TH-35 | Optional sparse overgrowth <= 0.4 h, no ivy | absent | P3 optional |

## 7. Region tables (5 checks x 2 pts)

### Roof — 9 / 10

| Check | Score | Measured |
|---|---:|---|
| 1. Gable form, seams, ridge cap, cross-gable | 2 | Gable 20.1 x 10.55, rise 3.10, eave 5.60, ridge 8.70, 4 roof parts, standing seams, ridge cap present (width +0.19 P2), cross-gable portico to apex 8.80 |
| 2. Roof attachments TH-16..19 | 2 | 1 chimney at axis (-5.86, 4.30), cap top 8.60; 1 vent at (-0.84, 3.22); 2 louvers 0.90x1.10, 8 slats, centre y 7.00; antenna optional absent (P3) |
| 3. Pediment and clock TH-03/04 | 2 | Base 5.20, apex 8.80, h 3.60 (target corrected); clock nominal 1.85 at y 6.48 (-0.07), numerals/ticks/10:10 present |
| 4. Roof finish G9 / G7 | 2 | Roof min 62; means 100.04-100.86, main 100.2; 3 bands + hatch on all rear panels; G9 night 35.0 / 83.0% PIL L (35.06 / 84.1% Rec.601); 0 dirty helpers |
| 5. Roof shot clean | 1 | No hole/z-fight; QA roof clean, both slopes; real-game E3 shows rear slope + chimney/vent only (17.4 deg down; front slope hidden) |

### Doors — 10 / 10

| Check | Score | Measured |
|---|---:|---|
| 1. Front double door TH-09..11 | 2 | 2 x 1.18 x 2.40 leaves, 2x3 glazing each, 4-light transom 2.20x0.55, surround 2.90x3.30, sill 0.72, brass handles |
| 2. Portico floor + front steps TH-07/08 | 2 | Slab 10.27 x 0.72 x 2.60 top 0.72; columns 3.60 on 0.72 bases; entablature 11.5 x 0.70 x 2.60 at 4.60-5.30; steps 9.66 w, 3 x 0.40 + slab = 4 risers, depth 1.20 |
| 3. Side walls no side doors; 2 openings / 3 leaves | 2 | No side doors; front pair + back single |
| 4. Back single door/stoop TH-25..27 | 2 | Door 1.80x2.40, surround 2.10x3.00, stoop 2.50x0.90 3 risers top 0.54 |
| 5. Lamps and hardware TH-12/28/30 | 2 | Front 0.35x0.55 at (2.85,3.49); back 0.35x0.55 at x -2.03 y 2.40-2.95; 0.50 gooseneck arms + drops; optional hose bracket absent (P3) |

### Walls — 8 / 10

| Check | Score | Measured |
|---|---:|---|
| 1. Brick field, 3 value bands, clean joints, no ivy/belt, all sides | 2 | Running-bond brick tiles, 3 tones + mortar; no ivy/belt geometry; all four walls brick |
| 2. Stone trim TH-02/14/22/24/31 | 2 | Plinth 0.55; 4 cornice runs 0.35x0.45 with painted dentils; lintels 1.70/1.55 x 0.25; sills 1.65/1.50 x 0.15 |
| 3. Windows and gable louvers TH-04/13/16/20/21/23 | 1 | 10 windows body 1.45 x 2.39 (sides 1.40) at y 1.85-4.64 incl trim; 6 boarded / 4 plain; louvers y 7.00, 8 slats; clock okay; front R1, east E2, back B2 boards form sideways V, not X (P1) |
| 4. Attachments and ink TH-29/30/33 | 2 | Kiosk roof 3.90x0.90, board 2.80x1.60, 6 blank sheets, centre x 8.10; 1 downspout 5.50 h at axis z 6.61 + hopper/shoe; UV median 1.000 / max 1.3171; ink edge 0.0450 (P3); hose bracket optional absent (P3) |
| 5. Lettering, paint, finish C13 | 1 | No lettering; clock numerals allowed; 6 blank sheets; atlas mean 104.633; side cornice/glazing/Roof_Back fixed; TH-32 board shape still wrong (P1) |

### Ground — 10 / 10

| Check | Score | Measured |
|---|---:|---|
| 1. Base contact y 0, no floating, plinth all sides | 2 | min y 0 (paint); plinth 4 sides; precheck gaps <= 0.020 |
| 2. No baked ground pad; geometry inside rect | 2 | No terrain/road/apron/grass; paint x +-10.05, z +-7.20; kiosk roof flush at 10.05; steps/stoop inside |
| 3. Steps and thresholds TH-08/27/33 | 2 | Front 9.66 x 1.20, 4 risers top 0.72; back 2.50 x 0.90, 3 risers top 0.54; kiosk posts grounded against plinth |
| 4. Footprint and origin G11 | 2 | 20.10 x 14.40 x 8.80 in windows; origin x/z 0.000, min y 0; ink inside gate |
| 5. Night street shot base line | 2 | E1 night street full front reads at 36 m; base/plinth/steps visible, no ink blob; G9 night median 35.0 |

## 8. Must-fix list

### P1 — hard gate fail, missing must-have, wrong count/shape, or off place > 2x tolerance

**Status 20 Dec 2026:** item 1 (TH-32) remains model P1; items 2-4 are closed as evidence-bar defects under bar Section 8.2 and are kept below as historical record.

1. **[walls/paint TH-32] X-board pattern wrong on 3 windows:** `Win_Front_R1`, `Win_E2`, `Win_B2` (the `winboardx` tile) draw two planks that share the top-left start (-0.06, 0.14) and diverge to (1.06, 0.76) and (1.06, -0.16): a sideways V that only touches at the left edge, not a crossing X. Tile 56x92 px; confirmed in QA front-right window crop. Ledger TH-32 requires front W3, east middle and back W2 = **2 X planks** each. Fix the second plank to start at bottom-left (e.g. (-0.06, 0.72) -> (1.06, -0.16), thickness 0.12, clipped) so both planks cross near tile centre; keep 14 planks total (12 front/back + 2 east middle), 6 boarded / 4 plain. Also fix spec prose that says R1 "3 straight" (see P2).
2. **[gates/E2, BLOCKED] Left/back shots fail content:** left day/night blocked by world trees (dark/green canopy); back day unlit black (allowed G13 lighting note) and night dark; right night near-black; at 3.5 m off only 2.19 m of a 9.7 m wall is in frame. Metric cameras are correct: left (2318,-10.70,2540.90), right (2318,-10.70,2567.10), back (2327.80,-10.70,2554), looks (2318,-9.70,2554), eye 1.602 m, 3.50/3.50/3.25 m off wall planes. Replacement QA renders are **not enough** (not 390x844, not game presets). Needs probe-only tree hide (no `web/`/layout edit) or owner waiver + QA 390x844 game-preset renders; full-side cameras at 15.54/32.17 m in 5.1 if the bar distance changes.
3. **[gates/E3, BLOCKED] Roof shots fail pitch and front slope:** cam (2338,-1.30,2564) look (2318,-8.30,2554) = 11.00 m high but only **17.4 deg down**, not ~45 deg; shows rear slope/ridge/chimney/vent only; front slope hidden and trees in foreground. At 11 m high the 30.5 deg roof pitch hides the front slope unless within 3.74 m of the ridge, while 20.1 m width needs >= 32.2 m at 34.7 deg hFOV. Replacement QA roof is **not enough** as E3. Feasible full-roof ~45 deg camera: pos (2340.80, 26.90, 2576.80), look (2318.00, -5.10, 2554.00) = 39.2 m above ground, 44.8 deg down; requires owner/bar waiver on the 10-12 m arm.
4. **[gates/E4, BLOCKED] 3/4 shots fail:** cam (2282,-10.70,2532) look (2318,-8.10,2554), eye 1.602 m, 42.19 m from root, 31.4 deg off front axis; a large central tree covers the facade day and night. Replacement QA 3/4 renders are **not enough** as E4. Candidate narrower SW: pos (2278.00,-10.70,2542.00), look (2318.00,-8.10,2554.00), 1.60 m eye, 41.76 m from root, 16.7 deg off front axis; unverified tree-free from cloud; needs tree hide or waiver.

### P2 — must fix; exact deltas

1. **[evidence] Filenames (ruled P2, ledger closed):** use exact bar/ledger names `town-hall_*_390x844.png`, `probe_town-hall.py`, `probe_town-hall.log` (current `town_hall_*`, `probe_town_hall.*`); rename all 41 files/references. Underscore names are P2, not gates 0.
2. **[roof] TH-15 ridge cap width (ruled P2, not P1):** 0.44 vs 0.25 (+0.19, over 0.15 tolerance, inside 2x size tolerance); side eave overhang is now 0.45 (fixed); ridge centring axis 1.70 vs 1.675 (+0.025, fixed).
3. **[spec] `models/specs/town-hall.md` stale targets:** part table says Pediment "height 3.50" while size is 11.5 x 3.6; front-elevation row and region text say `Win_Front_R1 ... 3 straight planks` while part table says winboardx and ledger TH-32 says front W3 **2 X** (model has 2 planks); `pediment_tile` docstring and clock mapping still use 3.50. Update to 3.60 and R1 2 X.
4. **[evidence/QA] Replacement QA renders are not bar-preset shots:** `render_shots.py` uses custom sun/world, night exposure 0.4 (not no-lift) and 1100-1400 px landscape, not 390x844. They are valid supporting QA (G13/roof form) only; any replacement evidence needs 390x844 with game Noon 0.94 / Night no-lift and a written waiver.
5. **[spec/build] `pediment_tile` clock centre uses 3.50 denominator:** code docstring "11.5 x 3.5 m" and cv=(8.80-6.55)/3.50 put clock at y 6.48 vs 6.55 (-0.07, inside tolerance) and bezel 2.04 vs 1.85 (+0.19 boundary). Clean up with the 3.60 target.

### P3 — polish / optional

1. **[ink] G3 1-band edge:** max growth 0.0450 m at edge (3,782 verts > 0.035, 515 <= 0.001); reduce to <= 0.035 m (target 0.030).
2. **[roof] TH-19 optional TV antenna** absent.
3. **[walls/doors] TH-30 optional back hose bracket** absent.
4. **[ground] TH-35 optional sparse overgrowth** absent.
5. **[roof] clock bezel/centre:** nominal 1.85, outer bezel 2.04 (+0.19 boundary), centre y 6.48 (-0.07); tie to P2 5.
6. **[renders] cleanup:** `render_shots.py` comment says old 19.8 x 13.9 x 8.6 m; tracked 1600x900 `lineup_day.png` / `lineup_night.png` are extras, not E5 evidence.

## 9. Decisions on the six worker points (a)-(f)

- **(a) Kiosk x 8.10 instead of 8.79 — 8.10 ACCEPTED; gate priority wins.** Roof 3.90 wide would span x 6.84..10.74 at 8.79, exceeding the main roof x 10.05 by +0.69 m, moving the paint bbox centre to x +0.345 (breaks G11 origin 0 +-0.002) and breaking R01 mirror pairs about x 0. At 8.10 the roof spans x 6.15..10.05, flush with the main roof edge, bbox centre x 0, mirror pairs intact, origin z shift unaffected. Sheet delta -0.69 m is outside 1x tolerance (0.576) but inside 2x (1.152); revise C14 target to **8.10** and record the sheet roof protrusion (~0.65 m beyond edge) as a conflict resolved by gate rule 3.3.1. No item.
- **(b) West W2 at axis z 4.91 vs 4.71 — ACCEPTED, +0.20 m inside tolerance.** Built side wall depth is 9.70 m (old scale frame 10.9 m); W2 sits at 8.06 m from the front corner (sheet fraction 8.64/10.4), giving axis 4.91; tolerance 3% of 9.70 = 0.291 m, so +0.20 passes. W1/W2/E1/E2/E3 all sit ~0.25 m forward of the scaled 9.70 target (inside 0.291). No item.
- **(c) Origin shifted -0.25 m in z — ACCEPTED.** Stair front reaches model z -7.20 and back stoop reaches +7.20; paint bounds z -7.20..7.20 centre 0.000, min y 0, G11 origin passes; axis coords = model z + 0.25 (chimney model 4.05 = axis 4.30; vent 2.97 = 3.22; downspout 6.36 = 6.61; ridge 1.45 = axis 1.70 vs eave midpoint 1.675, +0.025). No item.
- **(d) Pediment height 3.60 m — CORRECT; prior audit's 3.50 was wrong.** Base 5.20 to apex 8.80 = 3.60. Model is 11.5 x 3.60 x 0.20 at y 5.20-8.80; target corrected to 3.60 in this doc. Clock nominal 1.85 at y 6.48 (-0.07 inside tolerance); fix the stale 3.50 denominator/docstring (P2 5).
- **(e) Rear roof split into 3 parts — ACCEPTED.** `Roof_Back_A/B/C` (x -10.05..-5.60, -5.60..-1.00, -1.00..10.05; 72x97, 74x97, 176x97 px tiles) let the chimney and vent stand clear of the hidden-part AABB rule; each tile has the same 3-band rows (0-31 / 32-64 / 65-96) and dark-band hatch, means 100.18 / 100.86 / 100.19, minL 62; cuts at -5.60 and -1.00 run through the chimney and vent; bands and seams read continuous in QA roof. No item.
- **(f) Cornice dentils painted on cornice tiles — ACCEPTED.** Geometry has 4 cornice runs 0.35 x 0.45 on all four eaves; dentils are flat ornament painted on the cornice tile (same class as flat trim art), not a functional 3D element (lamp/pipe/step/lintel/door/window). All four cornices exist in geometry and read in QA side/front renders. No item.

## 10. Rulings on blocked evidence and E1 (fix-pass-1 record; evidence gates superseded by bar Section 8.2)

**Ruled 20 Dec 2026:** bar Section 8.2 replaces the E1-E4 arms with reachable arms (bar Section 5.1; town-hall values in bar Section 5.2) and closes the E2/E3/E4 fail labels below as bar defects. Model facts below stand.

- **E1:** acceptable limit per owner: 36 m + eye 1.6 m + 2.5 m extra; exact cameras in 5.1. Bar's 2-3 m off front wall is impossible for a 20.1 m front at 34.7 deg hFOV.
- **E2 left/back:** **real fail** of the evidence set; metric cameras already correct; tree cover and unlit back are outside model geometry, but QA replacements are not enough under the bar. Needs probe-only in-memory tree hide or written waiver + QA 390x844 game-preset renders. Model finish is still verifiable in QA day sides (G13 ruling).
- **E3:** **real fail** (17.4 deg vs ~45 deg, front slope hidden) plus bar geometry conflict (10-12 m high + 45 deg + all roof surfaces cannot coexist at 34.7 deg hFOV). QA roof supports geometry only; feasible full-roof ~45 deg real-game camera violates the height arm and needs a waiver/bar revision.
- **E4:** **real fail** (tree covers SW 3/4); QA 3/4 supports form only, not E4. Candidate narrower SW camera given; needs tree hide or waiver.
- **No `web/` or layout edit** is required or allowed for PR #325; none of the blocked shots are a model geometry defect.

## 11. Run / read / not run

Ran in the cloud workspace on PR head `654e6513`:

- `git diff --name-status f45c92cd...654e651332b62ceb00e5adfd574e511d18dc7a7f` (57 files, 3,269 / 2,076), `git diff --check` clean; `git ls-tree` 41 tracked renders.
- `python3 models/town-hall/build/precheck_layout.py`: `PRECHECK_OK`.
- `python3 tools/check_model_spec.py models/specs/town-hall.md`: PASS 1/1.
- `PYTHONPATH=.game-cleanup/src python3 tools/verify_rebuild.py`: 14 checks, 10 PASS, 0 FAIL, 4 WARN, exit 0.
- Own GLB/atlas measurements: 687,128 B SHA `69d3b845...`; 109 nodes / 106 parts / 2 meshes / 2 materials / 2 prims; paint 4,324 + ink 4,324 = 8,648 tris; bounds; ink growth; embedded atlas equality 32,695 B, 1024 RGB, PIL L 49/210/104.633, Rec.709 48.10/209.60/103.37, 106 tiles >= 3 colours, roof min 62 / means 100.04-100.86 / main 100.2; UV anisotropy median 1.000, max 1.3171, p99 1.1803, 32 > 1.2, 0 > 1.5/2.0, max at >= 0.5 m2 1.1798; old-name audit 13 exact + 16 mapped; manifest 687,128.
- Own pixel measurements: E5 town-hall bbox 205 x 102 px day and night; G9 night roof rect (20,295)-(370,400) PIL L median 35.0 / 83.0% > 18 (Rec.601 35.06 / 84.1%); E2/E3/E4 camera geometry and wall offsets.
- Opened by eye: shots listed in Section 5; window/pediment/door atlas crops.

Not run / blocked:

- `models/town-hall/build/audit_live.py` was not run: no `bpy`/Blender in this cloud VM. Committed `audit.log` reports 11/11 PASS; read as a log, not counted as my run.
- Direct Drive sheet download previously failed HTTP 403; sheet WebP not re-opened this turn.
- Tree-free camera views could not be tested in the cloud; PR #325 was not merged; bar doc was not changed.

## 12. Skills used

- `create-game-assets`: asset contract, embedded atlas/style checks, provenance and file-scope checks.
- `gamedev-craft-visual-readability`: 390x844 silhouette, day/night read, value-band and roof-plane checks.
- pstack way (`pstack-agent-direction`): goal first, measure before judging, adversarial checks, proof by running, root-cause notes, plain writing, decision log.

## 13. Decision log

### Prior sheet conflicts C1-C15 (standing; updates in bold)

| ID | Ruling |
|---|---|
| C1 | Gate window wins: W 20.10 / D 14.40 inside 18.0-22.0 x 12.6-15.4 m. Wall fractions scale to built body W 19.2 / D 9.70; person-scale sizes absolute. Model passes counts/sizes/places. |
| C2 / Q3 | Overall top gate 7.74-9.46 m; eave target 5.60, ridge 8.6-8.8, pediment apex 8.80. Model eave 5.60, ridge 8.70, top 8.80. |
| C3 / TH-03 | **Pediment height target 3.60 m (base 5.20 to apex 8.80); prior 3.50 was wrong.** Pediment width target 11.9; model 11.5 inside tolerance. |
| C4 / Q2 | Sheet gable roof wins; 2 gable louvers, 1 square roof vent, 1 brick chimney. Model has 1 chimney + 1 vent + 2 louvers. |
| C5 / Q4 | Front elevation wins: 3 front windows at x 7.44 / 5.00 / -7.03, all boarded; drop extra plain right-bay window. |
| C6 / Q4 | Total 10 windows: front 3 boarded, east 3 (outer 2 plain, middle boarded), west 2 plain, back 2 boarded; 6 boarded / 4 plain; 12 front/back planks + 2 east-middle X = 14. Model count 14, pattern X wrong on 3. |
| C7 | Back elevation wins: 2 boarded tall windows + green single door + lantern + downspout right corner. |
| C8 | Centred ridge at body depth midpoint; model ridge axis 1.70 vs eave midpoint 1.675 (+0.025, OK). |
| C9 | Front elevation wins widths: pediment 11.9 scaled (model 11.5), entablature 12.2 scaled (model 11.5, inside 10%); porch depth 2.6 absolute (model 2.60). |
| C10 | Person-scale: steps 0.18 rise, door 2.4, platform 4 risers = 0.72, columns 3.60, entablature 0.70 at 4.60-5.30. Model matches. |
| C11 / Q7 | Old-only flat roof/4 vents, flagpole, belt course, sandbags, roof notice slab, 4th front window dropped; 29 old names kept/mapped (13 exact + 16 documented). |
| C12 / Q6 | Ivy omitted; no dirty helpers; optional overgrowth absent (P3). |
| C13 / Q5 | Clock numerals/ticks/10:10 allowed; notice papers blank; no other lettering. Model passes. |
| C14 | **Kiosk centre revised 8.79 -> 8.10** (roof flush at main roof x 10.05) to keep G11 origin 0 and R01 mirror pairs; sheet delta -0.69 m (inside 2x 1.152, outside 1x 0.576). See ruling (a). |
| C15 | Roof attachments per sheet: 2 gable louvers, 1 vent, 1 chimney; antenna optional (P3 absent). |

### Open questions Q1-Q7 (standing)

- **Q1:** G11 window W 18.0-22.0, D 12.6-15.4; model 20.10 x 14.40 passes.
- **Q2:** Gable form wins; G9 measured on gable roof tiles/planes. Passes (min 62, mean 100.2, night 35.0 / 83.0% PIL L).
- **Q3:** Overall top 7.74-9.46; eave 7.9 label read as side wall/eave line, 3.1 as secondary datum only. Model eave 5.60, ridge 8.70.
- **Q4:** Priority FRONT > SIDE/BACK > HERO > REAR > notes; 10 windows, 6 boarded / 4 plain; corrected pattern still needs true X on 3 windows.
- **Q5:** Clock numerals/ticks/hands allowed; no ledger-window lettering. Model has numerals.
- **Q6:** Ivy omitted; sparse overgrowth inside footprint only; optional absent P3.
- **Q7:** Documented mapping passes G14; 13 exact + 16 mapped; 109 nodes.
- **Q8 (new):** Kiosk gate-priority ruling (a) — accept 8.10, revise C14.
- **Q9 (new):** E1 36 m + eye 1.6 m + 2.5 m extra; E3 bar arms conflict; E2/E4 tree obstruction outside PR #325 scope.

### Prior runner points (a)-(d) from first audit

- **(a) Night roof back-plane numeric:** accepted for G9; current night roof rect (20,295)-(370,400) passes stronger (35.0 / 83.0% PIL L; 35.06 / 84.1% Rec.601).
- **(b) Probe save prefill default seed 439041101:** acceptable (default seed, clear weather, no placement edit, Night no-lift preserved).
- **(c) Local sparse-checkout edit:** local-only, absent from 57-file PR; no issue.
- **(d) Stale untracked PNGs:** none at PR head in `renders/town-hall/` (41 tracked, 0 untracked); my own scratch files were removed before finishing.

### Waivers and skips

- No waivers on record. Optional skips: TH-19 antenna (P3), TH-30 hose bracket (P3), TH-35 overgrowth (P3), C8 ridge drift fixed (+0.025). Kiosk -0.69 m resolved by C14 revision/Q8. Blocked evidence E2/E3/E4 is closed by the bar Section 8.2 camera-arm ruling (not a model waiver); retake at the new arms when convenient.
