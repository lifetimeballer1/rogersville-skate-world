# school-gym-the-gym roof audit — PR #355 (new bar, strict)

- **PR:** #355, branch `model/school-gym-the-gym-new-bar`, head `36a3db97`
- **Base:** `feat/rogersville-skate-world` at `9fa9fd8b` (PR merge-base `97863056`; 7 commits behind; `git merge-tree --write-tree 9fa9fd8b 36a3db97` = clean, exit 0)
- **PR file set:** 57 files vs merge-base; 0 files touched under `data/game/`, `web/`, `tests/`, `src/`, `scripts/`, `docs/`, `index.html`
- **Scope:** ROOF region, evidence set E1–E6, parked items (a) and (b), README / Section 6 check, new-lot confirmation
- **Bar:** `docs/building-audit-bar.md` (strict; old 8 = new 5; PASS = 9–10 with zero must-fix)
- **Ledger / sheet:** `docs/audits/school-gym-the-gym-ledger.md`, `refs/roger-school-gym-the-gym-ref-sheet.webp`
- **Method:** read-only from repo files at `36a3db97`; every number below was measured in this audit (GLB binary parse, atlas pixel read, probe payload/log parse, image pixel stats). Worker numbers were not trusted.
- **Date:** 2026-12-20

## 1. Verdict: FAIL (ISSUES)

**Part scores (model as shipped in PR #355), 4/10**

| Part | Score | Why |
|---|---:|---|
| Gates | 0 | E6 probe log has **no E1-close frame-bounds field** (bar 5.4: missing probe field → 0); E1-close day/night does not show the entry target; E3 at the ruled arm crops the rear gable / louver / raking cornice. |
| Spec | 0 | Must-have count wrong: `Gym_Step_3` is geometry (3 steps), SG-15 / Section 5 / 6 say 2 steps and Step_3 empty. Part names do not match Section 6 (15 names) and README has no part-name table. Walls/ground rows (SG-33..SG-52) not yet rebuilt. |
| Style | 1 | Tiles are clean (3 bands + ordered hatch on dark only, no dirty helpers); roof style is right; but roof UV spreads the 3-band ramp over the girth (two-tone slopes → checker at phone size) and `Gym_Step_3` is not clean. |
| Paint | 2 | Atlas 1024² RGB, 41 tiles all ≥ 3 major L levels, roof tile L min 101 mean 161.4, global L min 49, 0 px < 44; no hatch out of place; no glyphs. |
| Form | 1 | Reads as the gym in the line-up and E4 day/night; night roof reads; day roof breaks down into a dark checker/moiré (E5 roof box L median 70, std 36.0) and the day front is near-black. |

**Region score: ROOF = 8/10** (R1 2, R2 2, R3 1, R4 2, R5 1); no check at 0. Doors, walls and ground are not re-scored in this pass (doors carries must-fix P1-1; walls/ground are not rebuilt to the ledger yet).

**Must-fix:** 5 × P1, 2 × P2 (Section 8). **P3:** 6 items (Section 9). **No PASS.**

## 2. What holds (measured)

- **GLB:** `models/school-gym-the-gym/school-gym-the-gym.glb`, 684,124 B, sha256 `6aad5396…91f59`; manifest bytes 684124 match. 47 nodes = 1 root + 44 empties + `Gym_Paint` + `Gym_ink`; 2 meshes / 2 primitives / 2 materials; paint 4,234 tris, ink 4,234 tris, total 8,468; 41 paint parts classified by `layout.tile_rects()`, 0 mixed-tile triangles.
- **Paint bounds:** x ±4.500, y 0..8.700, z ±10.600 (9.0 × 8.70 × 21.2). **Ink bounds:** x ±4.5284, y 0..8.7255, z ±10.6247 → edge growth 0.0284 (x), 0.0255 (y), 0.0247 (z); build log max vertex displacement 0.0350 m (cap 0.035, clamped 2066, grounded 184). Growth ≤ 0.035 holds.
- **Ink colour:** glTF linear (0.023153, 0.011612, 0.006995) → sRGB (42, 28, 20) = `#2A1C14`; metallic 0, specular 0; no `COLOR_0` on ink (paint has none either; per-tile colour is baked in the atlas).
- **Atlas:** `-paint.png` 1024×1024 RGB, 21,652 B, sha `3e1369b5…a7b06`; embedded image byte-identical. PIL L: min 49, max 203, mean 107.40; 0 px < 44; 35,079 px < 50. rec709: mean 107.3, min 48.33. All 41 tiles ≥ 3 major L levels. Hatch lines exist only on the dark band of each tile; roof tile hatch 3,047 px = 11.8 % of its dark band; no glyph pixels.
- **Roof tile** (rect 518,2–774,258): L min 101, mean 161.43, max 197; bands light 197 (rows 0–77), mid 168 (77–155), dark 133 + hatch 101 (155–256).
- **Sheet match:** barrel sage-grey metal roof with standing seams, raised ridge vent on the crown, brick gable with louver and cream raking cornice, eave cornice, no lettering — the model's parts match this language.

## 3. Roof form vs ledger (SG-01..SG-12)

| Row | Ledger / sheet target | Measured at `36a3db97` | Result |
|---|---|---|---|
| SG-01 | Barrel roof, eave 6.858, crown 8.534, overhang 0.35 front/back, 30 seams | Roof 20 tris, x ±4.487, y 6.858..8.534, z −9.904..10.304 (20.208 m); overhang front 0.350 / back 0.351; side 0.223; 30 seams z pitch 0.6968 (0.55–0.75), seam bounds x ±4.500, y 6.861..8.579, z −9.949..10.348 | PASS |
| SG-02 | `Gym_Ridge_Vent` 16.5 × 1.5 × 0.24, base 8.460, top 8.700, centred | x ±0.75 (1.50), y 8.460..8.700 (0.240), z −8.05..8.45 (16.50), 12 tris | PASS |
| SG-03 | Gable walls, arch, 36 tris each; raking cornice follows arch from eave corners 6.858 to crown 8.534 | Gable_Wall_F/B 36 tris, x ±4.265, y 6.858..8.534, z −9.554..−9.254 / 9.653..9.953. Roof_Coping_F/B 68 tris, x ±4.487, y 6.608..8.534, z −9.654..−9.554 / 9.953..10.053 (ends 0.25 below eave corner to meet eave return) | PASS (P3-3) |
| SG-04 | Eave cornice L/R, 36 tris each | Eave_Cornice_L/R x ±4.265..±4.487, y 6.600..6.858, z −9.643..10.043, 36 tris each | PASS |
| SG-05 | Gable louver `Gym_Gable_Vent_F/B` 1.20 × 1.00, proud of wall | F z −9.694..−9.554, B z 9.953..10.093, x ±0.60, y 6.950..7.950, 12 tris each | PASS |
| SG-06 | Ridge vent slat bank q 0.558..0.628 on **both** long sides | Long sides (ny ±0.72) and closed ends (nz ±1): glTF v 0.5578..0.6278 = q 0.400..0.960, 7-slat bank L 49/71/111/165; cap (ny 1.0) glTF v 0.545 = q 0.30 | PASS (P3-2) |
| SG-07 | Roof finish: clean sage-grey metal, 3 bands, hatch only on dark, no checker at phone size | UV q = 0.18 + 0.64·v over full girth → −X slope q 0.180..0.452 (light 197 → mid 168), +X slope q 0.548..0.820 (mid 168 → dark 133 + hatch 101); hatch pitch 13.71 px = 0.90 m along arc / 1.13 m along z | **FAIL — P1-2 (parked a)** |
| SG-08 | Atlas tile L min ≥ 60, mean ≥ 95; no near-black tile | Roof tile min 101, mean 161.43; atlas min 49, 0 px < 44; hatch L 101 | PASS |
| SG-09 | Ink `#2A1C14`, growth ≤ 0.035 m, culling on | sRGB (42,28,20); growth ≤ 0.0284 m bounds / 0.0350 m vertices; `Gym_ink` single-sided, `mat_school-gym-the-gym` double-sided roughness 0.95 specular 0.2 | PASS |
| SG-10 | Seams / folded ridge caps, 30 pitch | 30 seams present at 0.6968; no fasteners | PASS (P3-1) |
| SG-11 | Total roof build within rect, no z-fight | All roof parts inside x ±4.5, z ±10.6, y ≤ 8.700; ridge vent base 8.460 embeds 0.074 into crown; seams 0.003 off skin | PASS |
| SG-12 | Optional: seam fasteners / folded caps | Not built | OPTIONAL (P3-1) |

## 4. Parked items — rulings with measurements

### (a) Roof tile UV full-ramp / checker → **MUST-FIX, P1-2, stays open**

Measured on the GLB: `assign_roof_uv` sets q = 0.18 + 0.64·v, with v from −X eave to +X eave over the full arch girth (10.758 m, upper surface 20.208 × 10.758 = 217.86 m²).

- Per-vertex q: −X eave 0.180 (light), −3.949 0.263 (light), −2.468 0.353 (mid), −0.808 0.452 (mid), +0.808 0.548 (mid), +2.468 0.647 (dark), +3.949 0.737 (dark), +X eave 0.785..0.820 (dark+hatch).
- Per-face class: light-only 4 tris 28.20 m² (12.9 %); light+mid 2 tris 30.76 m² (14.1 %); mid-only 4 tris 66.30 m² (30.4 %); mid+dark 2 tris 33.66 m² (15.4 %); dark-only 6 tris 58.95 m² (27.1 %). Underside 2 tris 181.35 m² (dark→light).
- Visible upper surface touching dark+hatch: 92.61 m² (42.5 %); touching light: 58.95 m² (27.1 %); strips crossing a band boundary (hard tone step mid-slope): 64.41 m² (29.6 %).
- Texel pitch: u 12.16 px/m along z (245.8 px over 20.208 m) vs v 15.23 px/m along arc (163.8 px over 10.758 m) → 1.25:1. Hatch pitch 13.71 px → 0.90 m along the arc, 1.13 m along z.
- Render at phone size (390×844, real lot): E5 day line-up gym box [95.9, 507.0, 294.1, 728.2] is 198.2 × 221.2 px, fully in frame, 0 overlaps. Roof box ≈ (100, 500)–(290, 590): PIL L median 70, mean 74.9, p10 32, p90 107, std 36.0, 26.5 % of pixels high-pass > 12. The roof reads as a dark checker / moiré, not sage-grey metal. In the E4 day shot (day_34), the +X slope eave strip (box 100..220 × 342..358) reads L 93 vs L 138 near the crown (box 100..220 × 320..340) — a 45 L step on one slope.
- The tile itself is clean (197/168/133 + 101 hatch). The cause is the UV spread, not the paint. **Ruling: (a) is a real finish defect; must-fix P1.** Fix: map each slope to one clean tone rather than the full ramp (keep the tile 3-band + hatch; put the seam and hatch accents where the sheet has them, at ≤ 1 tone step across a slope so the roof reads uniform at 390×844). The existing standalone masks `roof_day_390x844.png` / `roof_night_390x844.png` (day mask L min 101, mean 144.5, std 16.0) do not represent the in-game mapped roof.

### (b) `Gym_Step_3` geometry vs empty → **MUST-FIX, P1-1, stays open**

Measured on the GLB: `Gym_Step_3` is a mesh part (60 tris), bounds x ±1.300, y 0.550..0.750, z −9.800..−9.300 (2.6 × 0.2 × 0.5 box top at y 0.750, centre (0, 0.65, −9.55)). The model builds 3 steps (Step_1 top 0.15, Step_2 top 0.35, Step_3 top 0.75); the door leaf bottom is at y 0.750, so the leaves sit on the third step. Ledger Section 5 (dropped `Gym_Step_3`), Section 6 (`Gym_Step_3` = empty at (0, 0.65, −9.75)), SG-15 and the doors text (2 steps, top 0.45) require 2 steps and `Gym_Step_3` as an empty. The README fix block says "`Gym_Step_3` (step slab, now empty)" — false. **Ruling: (b) is a wrong must-have count; must-fix P1.** Fix: remove the third step geometry (2 steps, top 0.45), make `Gym_Step_3` an empty at (0, 0.65, −9.75), move the door sill/leaf bottom to 0.45, keep the 47-node budget (re-add one empty elsewhere if needed to keep 41 part names + 3 old-only empties).

## 5. Evidence set E1–E6 (390×844, real lot)

All 16 probe shots are 390×844, Noon / Night, eye = g + 1.60 (ground arms) or g + 11.30 (roof arms), 0 obstructions on every ray, 0 page errors, GLB sha matches the manifest, `modelsInScene` 50.

| Shot | Arm (ledger 10.1) | Camera position (three) | Eye above g | Distance | Signed angle | Rays clear | File |
|---|---|---|---:|---:|---:|---|---|
| day/night_street | C + f·24.304 | (2907.19, 1.277, 2085.19) | 1.60 | 24.304 m | −6.46° | 0 obs / 12/12 | `school-gym-the-gym_{day,night}_street_390x844.png` |
| day/night_front_close | C + f·12.694 | (2898.98, 1.277, 2076.98) | 1.60 | 12.694 m | −30.22° | 0 obs / 12/12 | `..._{day,night}_front_close_390x844.png` |
| day/night_left | Wc + l·35.478 | (2864.77, 1.277, 2092.95) | 1.60 | 35.478 m | −3.35° | 0 obs / 20/20 | `..._{day,night}_left_390x844.png` |
| day/night_right | Wc + r·35.478 | (2914.95, 1.277, 2042.77) | 1.60 | 35.478 m | −3.35° | 0 obs / 20/20 | `..._{day,night}_right_390x844.png` |
| day/night_back | C − f·24.354 | (2872.78, 1.277, 2050.78) | 1.60 | 24.354 m | −7.24° | 0 obs / 20/20 | `..._{day,night}_back_390x844.png` |
| day/night_roof | C − f·12.092 + r·12.092 | (2890.0, 10.977, 2050.90) | 11.30 | 17.10 m | +15.60° | 0 obs / 22/22 | `..._{day,night}_roof_390x844.png` |
| day/night_roof_left | C − f·12.092 + l·12.092 | (2872.9, 10.977, 2068.0) | 11.30 | 17.10 m | +15.60° | 0 obs / 22/22 | `..._{day,night}_roof_left_390x844.png` |
| day/night_34 | C + f·25.487 + l·14.715 | (2897.62, 1.277, 2096.43) | 1.60 | 29.430 m | −5.34° | 0 obs / 21/21 | `..._{day,night}_34_390x844.png` |

- **Files:** 18 named files (16 probe + `day_lineup_390x844.png`, `night_lineup_390x844.png`) all exist at 390×844. QA extras exist: `_day_roof_rear_right/left`, `_day_roof_louver_closeup`, `_qa_roof_top`, `_day/night_vent_long_posX/negX`, `_day_louver_closeup`, `_day_ridge_closeup`.
- **Probe arms:** code (`renders/school-gym-the-gym/probe_school-gym-the-gym.py`) and log agree with ledger 10.1 on every arm: street C + f·24.304; front_close C + f·12.694; left/right Wc + l/r·(4.267 + 31.211) = 35.478; back C − f·24.354; roof/roof_left C − f·12.091 ± r/l·12.091 (code/log 12.092, 0.001 m off); 34 C + f·25.487 + l·14.715. Eye g + 1.60 = 1.277; roof g + 11.30 = 10.977; g = −0.323. Signed angles −6.46, −30.22, −3.35, −7.24, +15.60, −5.34. **Confirmed correct.**
- **New lot:** probe `rootWorldThree` = [2890, −0.323, 2068] → anchor [2890, −2068]; probe models the merged `data/game/building_overrides.json` row (yaw 225, yOffset 0.04); `buildingOverrides` at 9fa9fd8b has the gym at [2890, −2068], high-school row untouched at [2782.9, −2121.8], 197.3, [126, 52], −0.07 (27 buildings). High-school world box x 2717.9..2847.9, z 2080.0..2163.6 (three); gym box x 2879.3..2900.7, z 2057.3..2078.7 → clear ≥ 31.4 m in x and ≥ 1.3 m in z; anchor separation 119.9 m. **Shots are on the new lot.**
- **E5 line-up:** 198.2 × 221.2 px gym (storage 93.6 × 24.9, library 74.0 × 32.3), 0 overlaps, all fully in frame; camera (0, 14, −70) look (0, 14, 0) fov 36; Noon/Night clear.
- **E6 log fields:** C, g, f, l, r, W, D, Ww, Dw, he, H, Lf, Lp 10.4, Lp_ledger 10.194, Lw 9.554, Lb 9.953, c_w −0.1995, Wc, R3, R3_diag, R4, eye/eye_y, K, fov_v 68.1, fov_h 34.7, viewport [390, 844], plus per-shot obstructions and ray counts. **Missing: E1-close frame bounds (ledger 10.1/10.3, SG-25, bar 5.4).**

### Evidence fails

1. **E1-close (day and night) — target not readable, probe field missing (P1-3, P1-4).** Day `front_close`: full-frame PIL L median 4, mean 13.0; door box (40, 470)–(350, 720): median 3, p90 25, 84.2 % of pixels ≤ 10; keystone at (195, 489) L 25; door leaf top L 1; pulls at (235, 827) and (155, 827) sit under the HUD. Night `front_close`: mean 22, median 14. The entry target (leaves, glass grid, surround, hardware) is not readable in the required 390×844 shot, and the log has no frame-bounds field (vertical bottom vs threshold) for E1-close. The front faces SE while the Noon sun is NW (N·L = −88 on the front normal), so the front is the shadow side at Noon — a page-lighting note under bar 8.1 for the G13 finish check, but it does not supply the E1-close target read; the proof must move to a 390×844 front-lit QA close-up (bar 8.2) and the log must record the frame limit.
2. **E3 (day and night roof) — rear gable, louver and raking cornice are out of frame (P2-1).** Projecting the rear gable centre gives px x ≈ 614 (day) / 616 (night), crown px 616/616, frame width 390; only the far front gable sits at px 17. Visual check of both images: roof plane, long wall, no rear gable face, no rear louver, no raking cornice. The QA `_day_roof_rear_right/left` and `_day_roof_louver_closeup` (390×844) show them (7 slats, arch, cream cornice). The ruled arm formula cannot frame the rear gable, so the ledger "must show rear gable" line is over-specified for the arm: accept the QA extra as the gable/louver proof, and record the frame limit + QA reference in the E6 log / README (currently unrecorded).
3. **Day light on the roof (E1 street):** roof box (60, 250)–(330, 300) PIL L median 7, mean 12.0 — near-black at Noon. This follows from the sun/azimuth (front and roof facing away) and is a page-lighting note under bar 8.1, not a model fail; the night street and E4 day shots carry the day read.

## 6. G9 night roof — my own measurement

File `school-gym-the-gym_night_roof_390x844.png`, rect [190, 405, 375, 450] (185 × 45 = 8,325 px; mean RGB [72, 91, 98], i.e. the cool roof plane, not brick or sky):

| Metric | Measured | Bar (SG-11 / 5.4) |
|---|---:|---|
| Median (PIL L) | **78.0** | ≥ 22 |
| > 18 (PIL L) | **99.71 %** (8,301 / 8,325) | ≥ 55 % |
| p10 / p90 | 73 / 111 | — |
| min / max / mean | 18 / 111 / 86.17 | — |
| rec709 median | 79.54 (> 18: 100 %; min 27.3 vs 18) | — |

**G9 PASS** (independent of the worker's numbers).

## 7. README, spec and Section 6

- **Old-lot numbers withdrawn cleanly: PASS.** No `2782`, `2121.8`, `197.3` in the gym section. Old-lot readings 82.0 L / 100.0 % and pre-fix 106 L / 99.4 %, 94 L / 99.1 % appear only as withdrawn; pre-fix overhang 0.149/0.549 withdrawn; "Audit 11/11 PASS" refers to the `audit_model.py` self-check, not a judge audit.
- **README part-name table vs ledger Section 6: FAIL (P1-4 / P2-2).** README has no part-name table at all (only a one-line list "41 empties Gym_<Part> (Gym_Ground_Slab … Gym_Weed_Rear)"). The GLB has 44 empties. 15 part names differ from the Section 6 allowed names: `Gym_Roof_Ridge_Vent` (vs `Gym_Ridge_Vent`), `Gym_Roof_Coping_Front/Back` (vs `Gym_Raking_Cornice_F/B`), `Gym_Gable_Wall_Front/Back` (vs `Gym_Gable_F/B`), `Gym_Roof_Eave_Cornice_L/R` (vs `Gym_Eave_Cornice_L/R`), `Gym_Gable_Vent_Back` (vs `Gym_Gable_Vent_B`), `Gym_Small_Window_L/R` (vs `Gym_Win_Front_L/R`), `Gym_Door_Surround` (vs `Gym_Door_Surround_F`), `Gym_Door_Lantern_C` (vs `Gym_Lantern_F3`), `Gym_Back_Lantern` (vs `Gym_Lantern_B`). All 29 old names are still present, plus 3 old-only empties (`Entry_Block`, `Entry_Pediment`, `Name_Tablet`). `models/specs/school-gym-the-gym.md` still lists the old 29-part model (roof 640 tris, top 8.55, rust streaks 26 seeds).
- README claims match the GLB on bytes (684,124), sha, 4,234/8,468 tris, ink `#2A1C14`, growth 0.0350, 41 tiles, slat bank both sides, steps fix are described as done but `Gym_Step_3` is still geometry (P1-1).

## 8. Must-fix

**P1 — blocking**

| # | Part | Finding (exact) | Fix |
|---|---|---|---|
| P1-1 | Doors / nodes | `Gym_Step_3` is geometry, 60 tris, x ±1.300, y 0.550..0.750, z −9.800..−9.300 (top 0.750); 3 steps built vs SG-15/Section 5/6 count 2 (top 0.45); `Gym_Step_3` must be an empty at (0, 0.65, −9.75); door leaves y 0.75..2.90 sit on the third step. | Drop the third step, 2 steps top 0.45, `Gym_Step_3` empty at (0, 0.65, −9.75), move sill/leaf bottom to 0.45. |
| P1-2 | Roof finish | UV q = 0.18 + 0.64·v: −X slope q 0.180..0.452 (L 197→168), +X slope q 0.548..0.820 (L 168→133 + hatch 101); dark+hatch covers 92.6 m² (42.5 %) of the visible roof; hatch pitch 13.71 px = 0.90 m arc / 1.13 m z; E5 day roof box L median 70, std 36.0, 26.5 % high-pass > 12; day_34 eave L 93 vs crown L 138. Reads as dark checker/moiré. | One clean tone per slope (keep the 3-band tile + hatch); verify with a 390×844 day in-game crop. |
| P1-3 | Evidence E6 | No E1-close frame-bounds field in the probe payload or log (ledger 10.1/10.3, SG-25); bar 5.4 missing probe field → gates 0. | Add `frame: {bottom_px, vertical_bottom_m, threshold}` to the E1-close shot in the payload, log and README. |
| P1-4 | Evidence E1 | E1-close day/night does not show the entry target: day door box L median 3, p90 25, 84.2 % ≤ 10; pulls at py 827 under the HUD; full median 4, mean 13.0; night mean 22, median 14. | Add a 390×844 QA day front-lit close-up of the door (leaves, glass, surround, hardware) and record the shadow-side frame limit + QA reference in E6/README; keep the preset shots. |
| P1-5 | Nodes / README | README has no part-name table; 15 names differ from Section 6 allowed names; spec file still the old 29-part model. | Add the 41-row part table to README using Section 6 names, rename the 15 parts in the build, and refresh `models/specs/school-gym-the-gym.md`. |

Count: five P1 rows (four topics: (b), (a), E6 field, E1-close read, names/README).

**P2**

| # | Part | Finding | Fix |
|---|---|---|---|
| P2-1 | Evidence E3 | Rear gable arch/louver/raking cornice out of frame at the ruled arm (projected px 614/616 > 390); only QA `_roof_rear_*` / `_roof_louver_closeup` show them; E6 log does not record the limit. | Record the frame limit + QA proof reference in E6/README; keep the QA extra; note in the ledger that E3's arm cannot show the rear gable. |
| P2-2 | README / ledger | README fix block claims `Gym_Step_3` is now an empty and the roof region is complete; both are false (P1-1, P1-2); README says "41 empties" while the GLB has 44. | Correct the claims after P1-1/P1-2 are fixed; list the 44 empties by name. |

## 9. P3 (nice to fix, not blocking)

1. **SG-12:** no seam fasteners / folded caps (optional row).
2. **Ridge vent cap:** top cap (ny 1.0) maps q 0.30 → glTF v 0.545, inside the ridge-vent tile's dark+hatch zone; the cap reads dark hatched in QA closeups. README calls it a "clean 3-band metal cap"; either move q to the tile's 3-band strip (q 0.0..0.34) or drop the claim.
3. **Raking cornice ends:** `Gym_Roof_Coping_Front/Back` y min 6.608 = 0.250 below the eave corner 6.858 (to meet the eave return 6.600..6.858); SG-03 says from eave corners. Reads fine.
4. **Roof seams extents:** `Gym_Roof_Seams` x ±4.500, y 6.861..8.579, z −9.949..10.348 overhang the roof skin (±4.487, 6.858..8.534, −9.904..10.304) by 0.013 / 0.045 / 0.045 at the crown and eaves; inside paint bounds; intended seam-over-eave.
5. **Page lighting:** the back face is unlit at Noon and Night, and the west face is unlit at Noon; day E1 street roof box L median 7, day E1-close median 4; QA day side/roof renders cover the finish (bar 8.1 note, not a model fail).
6. **Spec / README history:** `models/specs/school-gym-the-gym.md` is stale (old 29-part model, 640-tri roof, rust streaks); README still carries the old-lot withdrawal blocks (correctly labelled).

## 10. Hard gates G1–G15

| Gate | Result |
|---|---|
| G1 files / size | PASS — GLB 684,124 B, PNG 21,652 B, 18 named shots 390×844 exist |
| G2 GLB parse | PASS — 47 nodes, 2 meshes, 2 materials, 8,468 tris |
| G3 paint bounds | PASS — 9.0 × 8.70 × 21.2 |
| G4 ink bounds / growth | PASS — ≤ 0.0284 bounds, 0.0350 vertices; ≤ 0.035 |
| G5 ink colour / culling | PASS — #2A1C14, single-sided ink, double-sided paint |
| G6 atlas size / min / mean | PASS — 1024² RGB, L min 49, mean 107.40, 0 px < 44 |
| G7 tile tones / hatch | PASS — 41 tiles ≥ 3 L levels, hatch only on dark band |
| G8 no glyphs in atlas | PASS |
| G9 night roof | PASS — median 78.0, 99.71 % > 18 (Section 6) |
| G10 E1–E4 files / sizes / presets | PASS — 16/16 at 390×844, Noon/Night |
| G11 probe arms / signed angles / eye | PASS — Section 5 |
| G12 obstructions / rays | PASS — 0 obstructions, 12/12, 12/12, 20/20 ×3, 22/22 ×2, 21/21 |
| G13 shadow-side finish | PASS with note — day front/back shadow is page lighting; QA day side/roof shows finish |
| G14 names / Section 6 | **FAIL** — 15 names differ; README has no part table (P1-5) |
| G15 ledger counts | **FAIL** — `Gym_Step_3` 3 steps vs 2 (P1-1); SG-07 roof finish (P1-2) |
| Evidence E6 / bar 5.4 | **FAIL** — missing E1-close frame-bounds field (P1-3); E1-close target not shown (P1-4) → gates 0 |

## 11. Commands run / files read / not run

- **Run (read-only):** git fetch origin; merge-tree 9fa9fd8b × 36a3db97; diff --name-only merge-base..PR; GLB binary parse (nodes, accessors, bounds, UVs, materials, tile classification); atlas pixel statistics (PIL + rec709); probe payload/log parse; image pixel stats (E5 line-up, E3/E4/E1 boxes, G9 rect); JSON row check at 9fa9fd8b; README/spec text checks. Temp worktree at PR head removed after the audit.
- **Read:** ledger, bar, sheet, PR build scripts (`layout.py`, `build_school_gym_the_gym.py`, `paint_atlas.py`, `precheck_layout.py`, `build.log`), probe script/log, shoot_lineup script/log, README (gym section), spec, `building_overrides.json`, all 18 named shots + QA extras, reference sheet, existing audit docs.
- **Not run:** Blender / build / PC; probe re-run; no repo code changed by this audit.
- **Could not verify:** walls/ground regions (out of scope, not rebuilt); a proper whole-mesh UV anisotropy precheck (no tool in this build; the roof skin UV scale 12.16 vs 15.23 px/m = 1.25 is measured directly).

## 12. Skills used

- **gamedev-craft-visual-readability** — judged the roof at real phone size (390×844): the tile is clean but the UV ramp turns the roof into a dark checker/moiré at that size (E5 roof box std 36.0, 26.5 % high-pass > 12); value separation and the shadow-side read.
- **create-game-assets** — atlas/tile QA: 3 L bands per tile, ordered hatch on the dark band only, no glyphs, L min/mean, ink `#2A1C14`, growth cap; check the UV-to-tile mapping, not only the tile, against the reference sheet.
- **pstack-agent-direction** — evidence-first: re-measured every worker number from the binary/render, ruled the two parked items with numbers, separated must-fix from P3, root cause (UV mapping) named instead of the symptom.

## 13. Decision log

1. Base is `9fa9fd8b`; PR merge-base is `97863056` (7 commits behind); merge-tree clean; no runtime files touched → audit judged from the PR head files only.
2. **Parked (a) → must-fix P1-2:** measured UV ramp, per-face class areas, hatch pitch, E5 day roof stats and the E4 two-tone step; the tile is clean, the mapping is the defect.
3. **Parked (b) → must-fix P1-1:** measured `Gym_Step_3` as a 60-tri box with top 0.750, leaves at 0.750; ledger says 2 steps, top 0.45, Step_3 empty at (0, 0.65, −9.75).
4. **Gates 0:** bar 5.4 names a missing probe field; E1-close frame bounds are absent from payload, log and README; E1-close target is not readable at 390×844 (day door box median 3). The shadow-side sun position is recorded as page lighting (bar 8.1) but does not waive the target read.
5. **E3 framing:** the ruled arm projects the rear gable to px 614/616 (> 390); accepted the QA rear/roof/louver renders as the gable proof, P2 to record the limit.
6. **G9 PASS:** own measurement on the game Night shot, median 78.0, 99.71 % > 18.
7. **New lot confirmed:** probe root [2890, −0.323, 2068], row [2890, −2068] yaw 225 yOffset 0.04, high-school row untouched, ≥ 31.4 m x / ≥ 1.3 m z clearance.
8. **Part scores for the model as shipped:** gates 0, spec 0, style 1, paint 2, form 1 = 4/10; roof region 8/10; FAIL.
9. **Next fix:** roof UV mapping (P1-2) — one clean tone per slope so the roof reads uniform sage-grey at 390×844.
