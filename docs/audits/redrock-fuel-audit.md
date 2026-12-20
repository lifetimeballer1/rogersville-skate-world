# redrock-fuel audit — PR #337, first audit (new building bar)

## 1. Goal and scope

- **Audit target:** PR #337, branch `model/redrock-fuel-new-bar`, head `4dafde342a806d2b1ebf96e522f7aa7f594bf480`, base `cc6aa733`, 50 files (+3,505 / -2,360), open, **not merged**. One building only: `redrock-fuel`.
- **Contract:** `docs/audits/redrock-fuel-ledger.md` on base `a1a6464e` (PR #336 merged), 45 RF rows, 22 conflict rulings C1-C22, owner rulings Q1-Q16. Bar: `docs/building-audit-bar.md`, unchanged.
- **Q14 extra ruling (20 Dec 2026):** E1-close stays at 3.50 m off the step plane. It is a door close shot on purpose (door pair, handles, poster, threshold, brick wainscot); display windows and the front-left lantern are covered by E1 front and E2/E4. The earlier arm-too-tight frame-coverage check is dropped. This audit PR logs that intent in the ledger and drops the check in Section 7.1 of the ledger.
- **Scoring:** old 8 = new 5. PASS = 9-10 overall, zero must-fix, and all four regions (roof, doors, walls, ground) at 9 or 10. Parts x2 = gates, spec, style, paint, form (10). Regions x10. A must-have row is failed when count is wrong or size/place is outside 2x tolerance.
- **This audit PR:** docs only, off base `a1a6464e`: `docs/audits/redrock-fuel-audit.md` (new) and `docs/audits/redrock-fuel-ledger.md` (Q14 E6 intent only). No model edit, no bar edit, no merge of PR #337, no score written to the model.

## 2. Verdict

**FAIL — 2 / 10 overall. 27 P1 must-fix items. Zero regions at 9-10.**

| Part | Score | Reason |
|---|---:|---|
| gates | 0 / 2 | G1-G6, G8-G10, G12 pass. **G7 fail** (ordered hatch painted inside flat-art door and side-window glass tiles). **G11 fail** (store front eave 4.62 vs 2.79-3.41; back high edge 3.12 vs 4.14-5.06). **G13 fail** (back bare box, roof buried, missing back openings). **G14 fail** (README slot row still 5.5 / 3.5; new README text reverses front/back heights). **G15 fail** (about 20 of 45 RF rows fail). Evidence E1-close, E2 left/right/back, E5 and E6 fail. |
| spec | 0 / 2 | The build follows the old 6-column / 4-pump / dumpster layout and an inverted store roof. Fails RF-01, RF-05, RF-07, RF-08, RF-09, RF-10, RF-11, RF-12, RF-13, RF-14, RF-15, RF-16, RF-17, RF-19, RF-20, RF-21, RF-22, RF-23, RF-25, RF-26, RF-27, RF-28, RF-29 to RF-34, RF-44, RF-45. |
| style | 0 / 2 | Sheet form is wrong: store roof high at the front and low at the back, store lifted on a 0.90 m plinth, box body protruding above the back roof, 6 columns, 4 tall pumps, faded-red bollards, side lanterns, dumpster, no standing seams, no clapboard read. |
| paint | 1 / 2 | Atlas craft passes the numeric gates (1024, identical, L 49 / 100-110 mean, 3 bands, ordered hatch, no dirty helpers, no forbidden text) but flat-art glass carries hatch, blank boards have no allowed art yet, and job is low-detail blocky (3,738 tris). |
| form | 1 / 2 | Reads as a fuel station at a glance (canopy + small store + pylon) but fails as the Redrock rebuild: wrong store silhouette, wrong forecourt, unreadable east/day-entry evidence, broken entry. |
| **total** | **2 / 10** | **FAIL** |

| Region | Score |
|---|---:|
| roof | **2 / 10** |
| doors | **1 / 10** |
| walls | **2 / 10** |
| ground | **2 / 10** |

### 2.1 Direct answers to the runner claims

| Claim / check | Finding |
|---|---|
| **G11 window labels: front 4.14-5.06 glazing, back 2.79-3.41** | **WRONG and built wrong.** GLB/spec: `Store_Roof` runs from **top 4.62 at the front eave (z +0.70..+1.00)** down to **3.12 at the back (z +8.00)**; `Store_Body` is a flat box **y 1.10..4.48** on all four sides, so at the back the box protrudes ~1.36 m above the 3.12 roof. Ruling Q2/C3/RF-10/RF-11: **front eave 3.10 (G11 2.79-3.41), back high edge 4.60 (G11 4.14-5.06)**. Front is +1.21 m over its window ceiling; back is -1.02 m under its window floor. **P1 (M01).** |
| **Bounds say y 0.00-7.80 but loaded H is 7.83** | **Not a fail.** Paint mesh is 24.000 x 16.000 x 7.800. Ink shell adds +0.030 m at the top (max ink displacement 0.0350 m; pylon top clamped at 7.830) and +0.0247 m in x/z: loaded local AABB `[-12.0247, 0, -8.0247] .. [12.0247, 7.83, 8.0272]`, world W 24.05 x D 16.05 x H 7.83. This is inside G11 footprint 21.6-26.4 / 14.4-17.6 and overall top window 7.02-8.58. Paint top = 7.80, loaded top = 7.83. No height fail. |
| **E5 lineup companions** | **WRONG cast; redo.** `shoot_lineup.log` / `lineup.html`: redrock-fuel (0,0), **storage-units-the-lockers (-27.5, 125)**, **library-the-archive (-40, 225)**, fire-station (25, 120). Ruling Q15: **fire-station, town-hall, country-church** plus redrock = four buildings, one camera, target >= 120 px wide. Current redrock box is 250.0 x 98.1 px (size pass), 6 pair overlaps 0.0 px2, errors 0; but two companions are wrong, town-hall and country-church are absent, and the night lineup is near-black. **P1 (M25).** |
| **No dumpster/fence in 57 parts (Q7)** | **FAIL.** `Dumpster` is part 56/57: prism 1.25 x 1.12 x 2.20 m at (-7.525, 0.760, 6.500), y 0.20-1.32, 44 tris, visible in `qa_east_side` / `qa_front`. No fence geometry (pass that half). Q7 omits both from the GLB. **P1 (M21).** |
| **No FillCaps or Sandbags geometry (Q11)** | **Pass.** `RedrockFuel_FillCaps`, `RedrockFuel_Sandbags_A`, `RedrockFuel_Sandbags_B` are preserved-name empties only; none of the 57 hull parts is FillCaps or Sandbags. No geometry. |
| **All 28 old names as empties** | **Pass.** All 28 old `RedrockFuel_*` part names exist as GLB nodes; 68 part empties = 57 parts + 11 mapped old-only names (`Canopy_Cap`, `FillCaps`, `Kiosk_*` x7, `Sandbags_A/B`). 71 nodes = root + 2 meshes + 68 empties. |
| **Counts** | 2 pumps: **4 built** (`Pump_00/01/10/11`, 2 per island). 2 columns: **6 built**. 4 bollards: **4 count**, wrong place and faded red, not safety yellow. 3 lanterns: **3 count**, but 1 front + 2 side-wall, 0 back (ruling: 2 front + 1 back). 2 downspouts: **0 built**, 0 gutter. Double door 2 leaves: one 1.80 x 2.20 slab at y 1.10-3.30, leaves painted only, no handles. 2 front display windows: **2 built**, 2.40 x 1.90, sill 1.30 (target 1.90 x 2.00, sill 0.80). 1 east large window: **none**; both side walls carry one identical 1.20 x 1.40 window (target east 2.20 x 1.70, 3 vertical panes). 2 west small high: **none** (target 2 x 0.70 x 0.80). Pylon 1.80 x 7.80 double-sided: **yes** (width 1.80, top 7.80, top/bottom boards painted both sides; pole at front-left inside footprint), **stack heights wrong**. Roof crest emblem: **built**, 3.20 x 0.50 x 0.30, rust-red at x +-1.6, y 5.20-5.70, z -7.90..-7.60; width exceeds 2.3-2.9 window. |
| **No weeds / no dirty helpers** | **Pass.** 57 parts contain no weed/tuft/grass geometry; apron/apron top clean. Atlas has no blobs, rust streaks, wear, cracks, peeling, grain or random hatch; ordered diagonal hatch only. |
| **Atlas 3 value bands, roofs not near-black, L min/mean, tris/draws, GLB, embedded image** | **Pass.** 1024 x 1024 RGB PNG, 19,494 B, sha256 `7e7ecd22...`, byte-identical to the GLB embedded image (19,494 B, same sha). PIL L min **49** / max **200** / mean **104.53**, 0 px under 44. Roof tiles: `Canopy_Roof` min 76 mean 120.3; `Store_Roof` min 76 mean 120.3. G9 night roof rect [136, 430, 305, 473] on `night_roof`: median **30.0**, **68.5 %** > 18 (p10 8, p90 55). Paint 3,738 tris (band 3,000-5,500); ink 3,738; total 7,476 (band <=16,000); 2 draws; 2 materials; GLB **579,008 B** (565.4 KB, under 1.2 MB band and 1.5 MB hard cap); manifest 579008 matches. |
| **E4 tree blocking 3 of 33 rays** | **Acceptable; no re-shoot needed.** Probe log names `instanced:geometry:680` (tree trunk), 3/33 rays, nearest 18.34 m at [2495.69, -13.13, 2689.46], axis front side 14.7 m in front / left side 4.8 m outside left bounds, height 1.3 m. Bar 5.1: frozen dressing is shown, not hidden; obstruction is not a model fail; proof moves to QA day 3/4 + atlas. `redrock-fuel_qa_three_quarter.png` exists and QA 3/4 shows the form. |
| **Day shading on east wall and front_close** | **FAIL — evidence not readable; re-shoot.** `day_right_390x844` (east wall) wall region: median sRGB **2/1/0**, 59.7 % of pixels max-channel <= 5 (silhouette black). `night_right` wall region median 5/7/8, 26.1 % <=10. `day_front_close_390x844` entry region (x 40-350, y 280-690): mean RGB **6.2/5.0/3.5**, median **4/3/2**, 50.2 % <=5, 81.2 % <=10. You cannot judge wall, brick wainscot, door frame or glass at those levels. `day_left` (opposite side) is readable (median 126/95/59). **P1 (M26).** |
| **Blank sign boards / allowed art** | **Owner paint lane, P2 only.** No letters or digits exist on any tile (no G10 fail; no forbidden art). Missing allowed art is listed in Section 8 as P2 paint-lane items for the owner; none is a runner must-fix. |

## 3. PR contents and baseline cross-check

- 50 files: new `redrock-fuel.glb` 579,008 B (sha256 `8e0ded23d434466ec48d9a666c7166f0090f28072e088fe36f7eec5310c0e33e`, old 754,784 B); atlas 19,494 B (old 21,034 B); README, spec, build scripts, manifest bytes, probe/lineup scripts and 16 phone shots + 2 lineups + 8 QA renders.
- Loaded GLB parsed independently: 2 meshes (`RedrockFuel_ink`, `RedrockFuel_Paint`), 2 materials (`ink`, `mat_redrock-fuel`), 1 embedded PNG, 71 nodes, 57 hull parts, 3,738 paint + 3,738 ink tris. No interiors, no hoses, no downspouts, no gutter, no back window.
- `precheck_layout.py`: `PRECHECK_OK`; `check_model_spec.py`: PASS 1/1 (self-consistency only; its spec repeats the wrong layout); `verify_rebuild.py`: 10 PASS / 0 FAIL / 4 optional WARN. None of these checks the ledger or sheet.
- Probe log: real GLB bytes/sha match local; `rootWorldThree [2476.8, -14.438, 2668.4]`, local AABB as in 2.1; 16 shots at 390x844; errors 0; warnings []; `modelSource new:redrock-fuel`; no prop hiding.
- README line 1713 still reads `canopy 5.5, kiosk 3.5`; the new README section says `Store_Body ... back 3.10 / front 4.60` (reversed). `models/manifest.json` bytes 579008 matches GLB.

## 4. G11 height and footprint resolution (own measurement)

| Element | Ruling target | G11 window | As-built GLB (paint) | Result |
|---|---|---|---|---|
| Overall top / pylon | 7.80 | 7.02-8.58 | paint 7.800; ink/loaded 7.830 | PASS (ink +0.030 explained) |
| Canopy top | 5.20 | 4.68-5.72 | 5.200 (`Canopy_Roof` 17.8 x 0.08 x 8.8, top 5.20) | PASS |
| Canopy soffit / column top | 4.80 derived | 4.65-4.95 | soffit 4.72-4.80; columns top 4.80 | PASS |
| Store front eave / wall top (z +1.0) | **3.10** | **2.79-3.41** | roof/eave top **4.62**, wall box top 4.48 | **FAIL +1.21** (M01) |
| Store back high edge (z +8.0) | **4.60** | **4.14-5.06** | roof edge **3.12**, wall box flat top 4.48 | **FAIL -1.02** (M01) |
| Store roof rise | 1.50 (12.1 deg) | 1.35-1.65 | -1.50 (falls front to back) | **FAIL reversed** (M01) |
| Pump height | 1.40, top 1.55 | 1.26-1.54 | 2.00, y 0.42-2.42 | **FAIL +0.60** (M17) |
| Footprint paint | 24.0 x 16.0 | W 21.6-26.4, D 14.4-17.6 | 24.000 x 16.000 | PASS |
| Origin / min y | centre, 0 | +-0.002 | root at 0, paint min 0, ink min 0 | PASS |
| Loaded AABB | - | inside windows | 24.0495 x 7.83 x 16.052 | PASS |

**Root cause of the 4.14-5.06 / 2.79-3.41 mix-up:** the runner read the front/back height labels backwards and built a roof that is high over the storefront and low at the back, on a full-height flat box. It is not a label typo only; the geometry is inverted.

## 5. Hard gates G1-G15

| Gate | Measurement | Result |
|---|---|---|
| G1 Materials | 2: `ink`, `mat_redrock-fuel` | PASS |
| G2 Draws | 2: `RedrockFuel_Paint`, `RedrockFuel_ink` | PASS |
| G3 Ink | colour `#2A1C14`, growth 0.0350 <= 0.035, specular 0, roughness 1.0, metallic 0, backface culling, 0 hull fail | PASS (2-band edge) |
| G4 Paint tris | 3,738 (3,000-5,500) | PASS |
| G5 Total tris | 7,476 (<=16,000) | PASS |
| G6 GLB | 579,008 B (<1.2 MB), plain glTF, extensionsUsed KHR_materials_specular, required none | PASS |
| G7 Atlas | 1024 sRGB, identical; 3 bands + ordered hatch; no dirty helpers; **but hatch inside flat-art door glass (v 0.46-0.56) and side-window glass (v 0.75-0.94)** | **FAIL** (M27) |
| G8 PIL L | min 49, max 200, mean 104.53, 0 px < 44 | PASS |
| G9 Roof | roof tiles min 76 mean 120.3; night median 30.0, 68.5 % > 18 | PASS |
| G10 Lettering | no letters/digits/emblems outside allow-list (in fact no letters at all); blank boards are owner lane | PASS |
| G11 Bounds/heights | footprint/top pass; store front eave 4.62 and back high edge 3.12 fail | **FAIL** (M01) |
| G12 Ground | apron inside 24 x 16; no terrain/road/gravel/grass; no weeds; hull min dim >= 0.064; ink skips <= 0.20 | PASS (apron top datum fails RF-01/RF-45, M03) |
| G13 Four sides | back is a blank flat box with roof buried, no window/lantern/gutter; side walls carry one identical small sash window | **FAIL** (M01/M08-M12) |
| G14 Names/manifest | 28/28 old names; manifest 579008 = GLB; no override warning; **README slot row still `canopy 5.5, kiosk 3.5`; README new section reverses front/back** | **FAIL** (M22) |
| G15 Sheet ledger | RF rows failed: 01, 05, 07-14, 16-17, 19-23, 25-34, 44, 45 (details Section 7) | **FAIL** |

## 6. Evidence E1-E6

| Gate | Evidence read | Result |
|---|---|---|
| E1 street day/night | `probe-redrock-fuel.log`: pos [2522.33, -12.84, 2677.75], 38.48 m off eave, 46.48 m from anchor, 24/24 rays clear; full front in frame; HUD visible. As-built W/D/H used. Day street dim but readable; night street reads canopy/store/pylon. | **PASS** |
| E1-close day/night | Actual arm 2.50 m formula: pos [2479.67, -12.84, 2668.99] = C + f*2.94; as-built step front z +0.435 (f -0.435) -> **3.375 m off step** (0.125 short of 3.50); 3.94 m to wall; look g+2.598 (y -11.84), **14.26 deg up**. Target Q14: C + f*3.10 = [2479.84, g+1.60, 2669.02], 3.50 m off step front z +0.40, 4.10 m to wall, look g+1.55, **+0.70 deg down**; frame 2.56 m wide. Day shot unreadable (median 4/3/2, 81.2 % <=10 sRGB); night readable but shows a raised blank slab door with no handles and no poster. | **FAIL** (M23, M26) |
| E2 left/right day/night | Probe used **Ww 12.00, Dw 7.00**: cameras `Wc +- l*17.20`, 11.20 m off wall, frame 7.00 m, 17.78 m from anchor. Ledger 6.1/6.2: `Ww = 18.00`, `Dw = 16.00`, camera 25.60 m off x +-9 canopy-edge plane, 31.60 m from centreline, frame 16.00 m, 34.89 m from anchor. Shots crop the 16 m side to 7 m. East (`right`) day and night unreadable (median 2/1/0 and 5/7/8). | **FAIL** (M24, M26) |
| E2 back day/night | 46.48 m from anchor, 38.48 m off back wall, 21/21 rays clear, full back width in frame. Look logged g+2.60 vs ledger g+2.30 (back high edge 4.60/2) and frame logged 29.05 vs 24.00 at wall; re-resolve after roof/back rebuild. Night back dark, blank wall. | **FAIL** (M24 + M01/M10/M12) |
| E3 roof/roof_left | R3 45.70 (as-built 1.9 x 24.05), camera g+10.43, look g+5.87, 5.70 deg down, 38/38 rays clear; G9 night roof rect logged [136,430,305,473], median 30.0, 68.5 % > 18. | **PASS** (re-run after rebuild) |
| E4 3/4 day/night | R4 46.16 (as-built), 3/33 rays blocked by frozen tree `instanced:geometry:680` at 18.34 m, logged with axis and distance; bar 5.1 allows frozen obstruction with QA 3/4 proof. QA 3/4 day exists. | **PASS / accepted** |
| E5 lineup day/night | Camera (0, 23, -132), look (0, 6.4, 0), fov 36, dist 133.04, 7.17 deg down; boxes redrock 250.0 x 98.1 px, overlaps 0.0 px2, errors 0; **cast = lockers + library + fire-station** (wrong), no town-hall, no country-church; night companions near-black. | **FAIL** (M25) |
| E6 probe | Real game, 390x844, 16 shots, sha match, root y -14.438 logged, 0 errors, no hiding. Fails resolved parameters: Ww 12 / Dw 7 / Lp 0.435; missing Q14 door-close intent; wrong E1-close look and E2 arms. | **FAIL** (re-run after M23-M25) |

## 7. Must-fix P1 (model lane — send these to the runner)

Every row below fails a must-have ledger row or hard gate. Exact targets and fixes use the ledger rulings; x is local x, front at -Z. **Coordinate note:** in the GLB local frame the probe's left vector `l` maps to **+X**, so +X is the viewer's left when facing the front. The sheet's front-left pylon at x +10.84 is correct; ledger C18/RF-29 printed `-10.6` with the opposite sign. Fix side/window/lantern signs against the sheet and record one convention; the failures below are count/size/place failures either way.

| ID | Region | Ledger row | As-built (GLB / render) | Target | Exact fix |
|---|---|---|---|---|---|
| M01 | roof / walls | RF-10, RF-11, C5, Q2, G11, G13 | `Store_Roof` top 4.62 at front z +0.70..+1.00, 3.12 at back z +8.00; `Store_Body` flat box y 1.10-4.48 (back box protrudes ~1.36 m above roof); no standing seams, no back gutter | Front eave/top 3.10 at z +1.0 (G11 2.79-3.41); back high edge 4.60 at z +8.0 (G11 4.14-5.06); rise 1.50 over 7.0 = 12.1 deg; mono-pitch with standing seams; gutter at back | Rebuild store as a wedge body + mono-pitch roof rising to the back: body front wall 3.10 / back wall 4.60, roof top 3.10 at front eave rising to 4.60 at back, 12.0 x 7.0 roof with 0.25 overhang and standing seams; delete the flat 4.48 body box above the roof; add back gutter. |
| M02 | walls | RF-10, RF-17, RF-18, C14, Q2 | `Store_Plinth` 12.24 x 0.90 x 7.12 at y 0.20-1.10 lifts the whole store 0.90 m; store floor 1.10, door bottom 1.10, window sill 1.30, wainscot top 1.10; clapboard starts 1.10 | Store floor at apron y 0; brick wainscot 0.80 m high from ground, 0.06 proud, stops at door; cream clapboard 0.80 to eave/roof on all 4 sides | Remove the 0.90 m plinth lift; seat store body on ground (post M03 y 0); rebuild brick wainscot y 0-0.80 around 4 sides (clear door opening); clapboard 0.80 to wall top; lower door/windows/sills to target. |
| M03 | ground | RF-01, RF-45, G11 | `Apron` 24.00 x 0.20 x 16.00 at y 0.00-0.20; every grounded part bottom at y 0.20 (columns, bollards, islands, plinth, pylon pole, dumpster, threshold bottom 0.20) | Apron slab inside 24 x 16, top at y 0; grounded parts bottom y 0 +-0.02, gap <= 0.020; min y 0 +-0.002 | Make y 0 the apron top and seat all grounded parts at y 0; hold ruled tops from y 0. If a 0.15-0.25 m slab below y 0 conflicts with G11 min y 0, raise that conflict to the owner before building (do not leave parts 0.20 m above the datum). |
| M04 | doors | RF-16, RF-13, Q14 | `Store_Door_Threshold` 2.00 w x 0.20 h x 0.45 d at x +-1.00, y 0.20-0.40, z 0.435-0.885 (top 0.40); door bottom 1.10 -> **0.70 m gap** above step | Step 1.60 w x 0.60 d x 0.15 h, x -0.8..+0.8, z +0.40..+1.00, top 0.15, Lp -0.40; door threshold sits on it, no gap | Rebuild step 1.60 x 0.60 x 0.15 with top 0.15 at x +-0.8, z +0.40..+1.00; lower door/threshold so door sits on the step (bottom 0.15), no gap. |
| M05 | doors | RF-13, C20, Q16 | `Store_Door` one prism 1.80 x 2.20 x 0.14 at x +-0.9, y 1.10-3.30, z 0.88-1.02 (104 tris); leaves/grid painted only; 0 pull handles, 0 geometric mid-rail; bottom 1.10 | Double door 2 leaves, 1.80 w x 2.20 h, x -0.9..+0.9, bottom on step (0.15) to 2.35; black frames, mid-rail 0.95, two vertical pull handles ~0.30, thin threshold; not paint-only | Build 2 leaves with center stile, geometric vertical pull handles ~0.30 at centre, mid-rail at 0.95, threshold on step; seat bottom at 0.15; keep header/transom to 2.60. |
| M06 | doors / walls | RF-12 | Glazing head 3.20 (door head 3.30); frames/window boxes proud 0.12 (z 0.88-1.02 vs wall z 1.00); extra `Store_Sign_Band` 4.80 x 0.42 at y 3.46-3.88 above target eave 3.10 | Storefront frames dark charcoal, proud <= 0.08; glazing top about 2.60; header band above within eave 3.10; system width 7.0-8.0 (target 7.4) | Lower glazing/header to 2.60 head under eave 3.10; bring door/window/sign plates to <= 0.08 proud of z 1.00; place sign band inside the 3.10 eave or remove the extra band. |
| M07 | doors / walls | RF-14, C20, Q16 | `Store_Window_L/R` 2.40 w x 1.90 h x 0.12 at x +-2.70, y 1.30-3.20, z 0.88-1.00; sill 1.30, head 3.20; 2x2 painted grid | 2 windows 1.90 w x 2.00 h, centres x +-2.9, sill 0.80, head 2.60, black frames with vertical mullions as drawn; glass flat art shelves | Resize to 1.90 x 2.00, centres x +-2.9 (outer x +-3.85), sill 0.80, head 2.60, z proud <= 0.08; rebuild frames/mullions dark charcoal with vertical mullions; keep 2 windows and shelf art. |
| M08 | walls | RF-19, Q12, C16 | Both side walls have one identical `Store_Window_E/W` 1.20 w x 1.40 h x 0.12 at z 2.40-3.60, y 1.70-3.10, sill 1.70, head 3.10; PR labels East x -6.0 / West x +6.0 (swapped from ledger East x +6.0 / West x -6.0) | East wall: 1 large window about 2.20 w x 1.70 h, sill 0.90, head 2.60, centred z ~3.2, black frame, 3 vertical panes | On the sheet's east wall rebuild 1 window 2.20 x 1.70, sill 0.90, head 2.60, centre z 3.2, 3 vertical panes; fix the spec East/West label swap and keep probe E2 consistent. |
| M09 | walls | RF-20, Q12, C16 | Opposite side wall has the same ONE 1.20 x 1.40 window at y 1.70-3.10; no second window | West wall: 2 small high windows, each 0.70 w x 0.80 h, sill about 1.90, centres about 1.8 m and 4.8 m from front corner (z ~2.8 and ~5.8), black frame + cream casing | Remove the single large side window; add 2 windows 0.70 x 0.80 at sill 1.90, centres z ~2.8 and ~5.8 on the opposite wall. |
| M10 | walls | RF-21, Q16, C16 | 0 back windows; `Store_Body` back face is blank | 1 back window about 1.20 w x 1.60 h incl. trim, sill 1.90, head 3.50, centre x +3.2 (23.6 % from panel-left), 2 x 3 panes, dark glass, cream casing/sill | Add back window + cream casing/sill at z +8.0 wall, x +3.2, y 1.90-3.50, 1.20 w, 2 x 3 pane grid; finish wall around it. |
| M11 | walls | RF-22, Q16, C21 | 3 lamps: `Store_Lamp_F` 0.24 x 0.34 x 0.20 at x +1.28, y 3.07-3.41, z 0.70-0.90; `Store_Lamp_E` x -6.32, y 2.63-2.97, z 2.80; `Store_Lamp_W` x +6.32, y 2.63-2.97, z 2.80; 2 on side walls, 0 on back | 3 wall lanterns (2 front, 1 back): front-left far side of left window, front-right right of door, back at x ~+4.2, y ~3.3; black gooseneck, warm glass, shade 0.25-0.35, height 2.4-3.6; no side-wall lanterns | Delete the 2 side-wall lanterns; place 2 front gooseneck lanterns (one far-left of left display window ~5.2 from centre, one right of door ~1.6 from centre; verify signs against sheet) and 1 back lantern at back wall x +4.2, y ~3.3, z +8; small unlit trim only. |
| M12 | walls | RF-23, Q16, RF-11 | 0 downspouts, no back gutter | Back gutter 12.0 m along back eave; 2 downspouts 0.09 m dia at both back corners (x +-5.85, z +8.05), from gutter y ~4.45 to apron y ~0.05 with shoes, touching ground | Add back gutter and 2 corner downspouts 0.09 dia with hopper/shoe to ground at both back corners after M01 roof fix. |
| M13 | roof / ground | RF-07, Q10 | 6 soffit fixtures `Canopy_Light_0..5`, 0.50 x 0.08 x 0.30 at x -5.5 / 0 / +5.5, z -5.5 / -1.5, y 4.64-4.72 | Count 4, dia about 0.30, flush at soffit y 4.80, roughly x +-4.5, z -6.2 and -2.2; unlit trim only, no emissive | Remove 2 fixtures; rebuild 4 fixtures about 0.30 dia flush at soffit y 4.80 at x +-4.5, z -6.2/-2.2 (spread evenly); keep unlit trim. |
| M14 | roof / ground | RF-08, RF-09, C6, Q4 | 6 columns 0.30 x 4.60 x 0.30 at x +-8.2 z -7.4, x +-2.7 z -7.4, x +-8.2 z +0.5; y 0.20-4.80; grey; 0 column plinths | 2 columns ~0.35 x 0.35, centres x +-5.2, z -7.1 (0.9 m behind front eave), top y 4.80, red lower third + dark band + cream shaft, on 2 square plinths 0.55 x 0.55 x 0.30 | Delete 4 extra column geometries (keep old 6 names as empties; 2 geometry columns); rebuild 2 at x +-5.2, z -7.1, 0.35 x 0.35 from y 0 to soffit 4.80; add 2 plinths 0.55 x 0.55 x 0.30 at their feet; paint brick-red lower third/dark band + cream shaft. |
| M15 | roof | RF-05, C2, Q4 | `Canopy_Emblem` 3.20 w x 0.50 h x 0.30 d at x -1.6..+1.6, y 5.20-5.70, z -7.90..-7.60 | About 2.6 w x 0.6 h (place +-0.15; width 2.3-2.9, height 0.5-0.7), on canopy top centre, y 5.2-5.8, thin plate with ink edge, must-build | Resize crest plate to 2.60 w x 0.60 h (top 5.80), centred x 0, keep on front roof crown; rust-red, ink edge. |
| M16 | ground | RF-25, C7, Q5 | 2 islands 0.90 w x 0.22 h x 3.20 l at x +-4.2, z -1.0, y 0.20-0.42; no hazard stripe read | 2 islands 1.00 w x 2.40 l x 0.15 h, centres x +-7.0, z -4.2, base on apron, top 0.15; hazard yellow/black stripe band on sides | Rebuild 2 islands 1.00 x 2.40 x 0.15 at x +-7.0, z -4.2, y 0-0.15; paint hazard yellow/black striped sides. |
| M17 | ground | RF-26, C7, C8, Q5 | 4 pumps 0.64 w x 2.00 h x 0.52 d at x +-4.2, z -1.85 and -0.15, y 0.42-2.42; top 2.42 | 2 pumps (Pump_00 left, Pump_10 right; Pump_01/Pump_11 empties), each 0.60 w x 1.40 d x 1.40 h at x +-7.0, z -4.2, base 0.15 on island, top 1.55; cream body, red band lower third, red/orange header, blank dial, no digits | Delete Pump_01/Pump_11 geometry; rebuild Pump_00/Pump_10 to 0.60 x 1.40 x 1.40 at island centres +-7.0, -4.2, base 0.15 top 1.55; paint cream/red/orange band, blank dark dial, buttons. |
| M18 | ground | RF-27 | 0 hoses, 0 nozzles; pump parts are plain boxes | 2 black hose loops per pump (4 total), tube dia ~0.04, hanging y ~0.9-1.3 on pump sides with nozzle handles/holsters; attached, radius 0.015-0.06 | Add 2 black hose loops + nozzle/holster per pump (4 total), dia ~0.04, y 0.9-1.3, both sides, attached to pumps. |
| M19 | ground | RF-28, C11, Q8 | 4 bollards 0.16 x 0.90 x 0.16 at x +-4.2, z -2.95 / +0.78, y 0.20-1.10, colour #A6533A faded red/brick | 4 safety-yellow bollards, dia 0.15 (range 0.12-0.18), height 0.90, one at each long end of each island: x +-7.0, z ~-5.3 and -3.1, on apron, dark base ring | Move 4 bollards to x +-7.0, z -5.3/-3.1; dia 0.15, height 0.90 from y 0; paint safety yellow (not red) with dark base ring. |
| M20 | roof / ground | RF-29, RF-30, RF-31, RF-32, RF-33, C9, C19, Q6 | Width 1.80 and top 7.80 pass; pole 0.16 x 7.60 at y 0.20-7.80, no base plate; brand board 1.80 x 2.20 y 5.60-7.80; price board 1.80 x 1.50 y 3.90-5.40; OPEN board 1.80 x 1.30 y 2.40-3.70; gaps 0.20; bottom 2.40 | 1.80 x 7.80 double-sided; stack top 7.80: brand 1.80 x 2.60 y 5.20-7.80; price 1.80 x 2.00 y 3.20-5.20; OPEN 1.80 x 1.15 y 2.05-3.20; sign bottom 2.05; pole 0.16 from y 0 to 7.70 behind boards; base plate 0.45 x 0.45 x 0.05 on apron; exposed pole 2.05 | Resize and reposition the 3 boards to the ruled stack (brand 2.60 / 5.20-7.80, price 2.00 / 3.20-5.20, OPEN 1.15 / 2.05-3.20, bottom 2.05, no gaps); add 0.45 x 0.45 x 0.05 base plate; set pole 0.16 from y 0 to 7.70; keep both faces painted; width/top unchanged. |
| M21 | ground | RF-34, C10, Q7 | `Dumpster` geometry 1.25 x 1.12 x 2.20 at (-7.525, 0.760, 6.500), y 0.20-1.32, 44 tris, 1 of 57 parts; visible in QA east/front | Omit dumpster and fence from GLB; any dumpster/fence geometry = remove | Delete the Dumpster part and all its geometry from GLB (57 -> 56 hull parts); fence already absent. |
| M22 | docs / gate | RF-44, G14 | README line 1713 still `canopy 5.5, kiosk 3.5`; new README section says `back 3.10 / front 4.60`; spec repeats reversed heights and `specular 0.10` while GLB paint has specularFactor 0.20 | README height row updated to canopy 5.2, store 3.1 front / 4.6 back, pylon 7.8; manifest bytes = GLB; spec values match GLB | Update README slot row to `canopy 5.2, store front 3.1 / back 4.6, pylon 7.8`; correct README/spec front/back height text after M01; fix specular claim to 0.20 or set factor 0.10; keep manifest 579008 updated after rebuild. |
| M23 | evidence | E6, Q14, ledger 6.1/6.2/7.1 | E1-close camera C + f*2.94 = [2479.67, g+1.60, 2668.99], 2.50 m formula; 3.375 m off as-built step (z +0.435), 3.94 m to wall; look g+2.598, 14.26 deg up; frame 2.46 m; no door-close intent logged | Keep 3.50 m off step plane: camera C + f*(Lp + 3.50) = C + f*3.10 = [2479.84, g+1.60, 2669.02]; 4.10 m to wall z +1.0; look [2475.82, g+1.55, 2668.20]; +0.70 deg down; frame 2.56 m x 5.55 m; log door-close intent (door pair, handles, poster, threshold, brick wainscot; windows/lantern not in this arm) | Recompute E1-close with Lp from as-built step after M04 (target -0.40) and the ruled 3.50 m arm; update probe/lineup log and re-shoot day+night; log the Q14 intent in E6. |
| M24 | evidence | E6, ledger 6.1/6.2 | Probe resolved Ww 12.00 / Dw 7.00; E2 left/right cameras Wc +- l*17.20 = 11.20 m off wall, frame 7.00 m, 17.78 m from anchor; E2 back look g+2.60, frame log 29.05 | Ww 18.00 (x +-9 canopy edge), Dw 16.00; E2 left/right camera 25.60 m off x +-9 plane (31.60 m from centreline, 34.89 m from anchor), frame 16.00 m; E2 back look g+2.30 (back high edge 4.60/2), frame 24.00 at wall | Re-resolve Ww, Dw, E2 side arms, E2 back look/frame from the rebuilt GLB; log all parameters and re-shoot E2 left/right/back day+night. |
| M25 | evidence | E5, Q15 | Lineup cast: storage-units-the-lockers (-27.5, 125), library-the-archive (-40, 225), fire-station (25, 120); redrock 250.0 x 98.1 px; night companions near-black | Companions: fire-station, town-hall, country-church; four buildings (redrock + 3) in one frame at one camera/distance; all fully in frame, unobstructed, 0 box overlap; redrock >= 120 px wide; day/night boxes, camera, presets, weather logged | Rebuild lineup scene cast/layout with fire-station, town-hall, country-church; fixed camera, all 4 fully in frame, 0 overlap, redrock >= 120 px; log boxes day/night and presets/weather; re-shoot readable day+night. |
| M26 | evidence | E1-close, E2 right, G13 | `day_right` wall median 2/1/0 sRGB, 59.7 % <=5; `night_right` median 5/7/8, 26.1 % <=10; `day_front_close` entry region mean 6.2/5.0/3.5, median 4/3/2, 50.2 % <=5, 81.2 % <=10 | Day/night shots must show surface and entry detail readably (brick wainscot, frames, glass, door, step, roof edge) | Re-shoot E1-close day and E2 east wall day+night at readable exposure/lighting from the ruled arm with no prop hiding; keep HUD and log preset/weather; do not use near-black frames as surface proof. |
| M27 | walls / paint | RF-15, G7 | `door_front_tile` draws diagonal hatch inside door glass at v 0.46-0.56 (glass pane v 0.08-0.56); `sashwin_tile` draws hatch inside glass v 0.75-0.94; `shopwin_tile` hatch mask is inverted (v 64/72 = 0.889 > 0.88) | Flat-art glass tiles: 3 tones, bottles/shelves readable, **no hatch on flat-art tiles**, no baked glow, no interior mesh | Remove hatch from door glass and side-window glass tiles (keep 3 flat bands and stock blocks); fix or drop the degenerate shop-window hatch; rebuild atlas/GLB and keep G8/G9 means in band. |

## 8. P2 paint-lane items for the owner (not runner must-fix)

The runner left every sign plate blank; no letters or digits exist (G10 clean). All allowed art is the owner's paint lane. Missing items:

| Item | Allowed art | Surface / place | Current |
|---|---|---|---|
| P2-1 | `REDROCK FUEL` wordmark + mountain emblem | Canopy fascia front (18.0 x 0.40 m) | Fascia painted cream with rust trim stripes; blank (no wordmark/emblem) |
| P2-2 | `REDROCK FUEL` wordmark | Pylon brand board (1.80 x 2.60 target; currently 1.80 x 2.20) | Mountain emblem painted; wordmark missing |
| P2-3 | `UNLEADED 2.89^9`, `DIESEL 3.19^9` | Pylon price board (two rows) | Blank cream price rows |
| P2-4 | `OPEN` | Pylon OPEN board (1.80 x 1.15 target; currently 1.30 high) | Blank cream board |
| P2-5 | `REDROCK FUEL` wordmark + mountain emblem | Pump headers (2 pumps) | Small rust mountain polygon present; wordmark missing; header geometry/place must be fixed first (M17) |
| P2-6 | `COLD DRINKS / SNACKS / ICE` poster | Right door leaf glass, about 0.55 w x 0.80 h, y 1.25-2.05 | Blank door glass; door must be rebuilt first (M05) |
| P2-7 | `ICE` leaning sign | About 0.45 w x 0.50 h at base, x ~-1.6, y 0.15-0.65 | No art, no leaning plate |
| P2-8 | `NO LOITERING` plaque | About 0.45 w x 0.30 h, x ~-4.8, y 1.5 | No art, no plate |

- Roof crest geometric emblem is already built (rust-red; M15 width fix); no wordmark is required on the crest (Q9 allows wordmark + emblem; sheet crest is emblem only).
- Keep pump dial blank (no dial digits) and no other text anywhere. Q9 allow-list only.

## 9. Regions (out of 10)

### 9.1 Roof — 2 / 10

| Check | Score | Reason |
|---|---:|---|
| 1 canopy roof 18 x 9, top 5.20, fascia 0.40, soffit 4.80 | 1 | Roof 17.8 x 8.8, top 5.20; fascia 18 x 0.36 x 9.0; soffit 17.6 x 8.6 at 4.72-4.80; passes height/tolerance except roof -0.20 size; fascia reads thin orange stripe, no cream band in game. |
| 2 store mono-pitch, standing seams, front 3.10 / back 4.60 | 0 | Reversed: front 4.62, back 3.12; flat body protrudes at back; no seam geometry. **M01.** |
| 3 roof crest must-build | 1 | Built 3.20 x 0.50 x 0.30, rust-red, y 5.20-5.70; width 3.20 outside 2.3-2.9; reads as a small brown hump. **M15.** |
| 4 back gutter and roof drainage | 0 | 0 gutter, 0 downspouts. **M12.** |
| 5 G9 roof paint, night plane, E3/G9 log | 1 | Roof tile min 76 mean 120.3; night median 30.0 / 68.5 % > 18 pass; roof texture reads blocky patchwork, not standing-seam metal. |
| **total** | **2 / 10** | |

### 9.2 Doors — 1 / 10

| Check | Score | Reason |
|---|---:|---|
| 1 front double door, 2 leaves, handles, mid-rail | 0 | One prism, leaves painted only, no handles, no geometric mid-rail; bottom y 1.10. **M05.** |
| 2 step / threshold count, size, land | 0 | Step 2.00 x 0.20 x 0.45, top 0.40; door bottom 1.10 -> 0.70 m gap; target 1.60 x 0.60 x 0.15 top 0.15. **M04.** |
| 3 E1-close 3.50 m arm shows door close intent, readable | 0 | Actual 3.375 m off step, look 14.26 deg up vs +0.70 down; day unreadable (median 4/3/2, 81.2 % <=10). **M23, M26.** |
| 4 2 front display windows 1.90 x 2.00, sill 0.80, head 2.60 | 0 | 2 windows 2.40 x 1.90, sill 1.30, head 3.20; frames proud 0.12. **M07.** |
| 5 storefront header/frame system 7.0-8.0, proud <= 0.08 | 1 | 2 windows + door exist, overall glazing 7.8 wide inside 7.0-8.0; but head 3.20 and signs band above eave fail. **M06.** |
| **total** | **1 / 10** | |

### 9.3 Walls — 2 / 10

| Check | Score | Reason |
|---|---:|---|
| 1 brick wainscot 0.80 + cream clapboard 0.80-eave, 3 bands, no dirt | 1 | Atlas clean 3 bands/ordered hatch, no dirty helpers; but store lifted 0.90, wainscot top 1.10, clapboard starts 1.10, no clapboard relief/read. **M02, M27.** |
| 2 windows: 2 front, east 1 large, west 2 small high, back 1 | 0 | Front wrong size/sill; east no large (one 1.20 x 1.40); west no 2 small high (one 1.20 x 1.40); back 0. **M07-M10.** |
| 3 lanterns 2 front + 1 back, gutter, downspouts | 0 | 1 front + 2 side, 0 back; 0 downspouts, 0 gutter. **M11, M12.** |
| 4 sign art / G10 allow-list | 1 | No forbidden lettering (G10 pass); all allowed art absent (owner P2 paint lane); blank boards read unfinished. |
| 5 all four sides finished (G13), no bare/placeholder | 0 | Back is blank flat box with roof buried, no window/lantern/gutter; side walls identical small sash; front lifted. |
| **total** | **2 / 10** | |

### 9.4 Ground — 2 / 10

| Check | Score | Reason |
|---|---:|---|
| 1 base y 0, grounded parts seated, no gap | 0 | Apron top y 0.20; all grounded parts bottom y 0.20; 0.20 gap to y 0 datum (RF-45). **M03.** |
| 2 apron 24 x 16 inside footprint, clean, no terrain/weeds/dirt | 1 | 24.00 x 16.00 inside footprint; clean concrete no cracks/oil/weeds; top datum wrong. |
| 3 2 islands, 2 pumps, 4 hoses, 4 bollards | 0 | Islands 0.90 x 0.22 x 3.20 at x +-4.2, z -1.0; pumps 4 x (0.64 x 2.00 x 0.52) at x +-4.2; 0 hoses; bollards 4 count but at x +-4.2, z -2.95/+0.78 and red. **M16-M19.** |
| 4 pylon 1.8 x 7.8 double-sided + step + no dumpster | 0 | Pylon width/top/double-sided pass; stack 2.20/1.50/1.30, bottom 2.40, no base plate; step wrong; dumpster present. **M20, M21, M04.** |
| 5 footprint/origin/min y/no ground outside | 1 | Paint 24.000 x 16.000 x 7.800, centre origin, min y 0; loaded AABB 24.0495 x 7.83 x 16.052 inside G11; no terrain/grass/tufts; ink +0.03 explained. |
| **total** | **2 / 10** | |

## 10. Non-blocking notes / accepted claims

1. **7.83 not a fail:** paint top 7.800 + ink 0.030 shell = loaded 7.830; x/z +0.0247 ink growth; inside G11 top 7.02-8.58 and footprint window.
2. **G9 pass:** roof tile min 76 / mean 120.3; night roof rect [136,430,305,473] median 30.0, 68.5 % > 18.
3. **Atlas/photo gates pass:** 1024, identical 19,494 B sha `7e7ecd22...`, L min 49 max 200 mean 104.53, 0 < 44, 3 bands, no dirty helpers, no forbidden text; 7,476 tris, 2 draws, 2 mats, 579,008 B.
4. **E4 accepted:** 3/33 rays blocked by frozen tree `instanced:geometry:680` at 18.34 m, logged, QA 3/4 day shows form; no re-shoot required by bar 5.1.
5. **G12 pass:** no terrain/road/gravel/grass, no weeds, apron inside 24 x 16, hull min dim pass.
6. **Old names pass:** 28/28 old names as empties, 68 part empties; FillCaps/Sandbags/Fence geometry absent; Dumpster geometry present (M21).
7. **Canopy roof minor:** `Canopy_Roof` 17.8 x 8.8 vs 18.0 x 9.0 (delta -0.20, just over 0.18 tolerance) while fascia is 18 x 9; P3 note, fix with roof rebuild.
8. **Material spec mismatch:** GLB paint `specularFactor` 0.20 vs spec claim 0.10 (no bar gate on paint specular); P3 note in M22.
9. **`shopwin_tile` hatch mask** is degenerate (v0 0.889 > v1 0.88); with door/sash hatch it fails flat-art no-hatch (M27).
10. **README E5 text** claims "redrock 250.0 x 98.1 px 0 overlap with lockers/library/fire-station" — true as numbers, wrong cast under Q15 (M25).

## 11. Checks run and not run

- **Run:** parsed PR GLB directly (nodes, meshes, materials, triangles, embedded image, connectivity/bounds); compared to base `cc6aa733` GLB for 28 old names; read `probe-redrock-fuel.log`, `shoot_lineup.log`, `audit.log`, `build.log`, `precheck_layout.py` output, `check_model_spec.py` output, `verify_rebuild.py` output; measured atlas PIL L and embedded-vs-PNG hash; measured day/night PNG luminance for east wall/front_close/left; opened 16 phone shots, 2 lineups, 8 QA renders, atlas; read PR spec/README/build scripts.
- **Not run:** live Blender `audit_live.py` (no Blender in cloud; `audit.log` read as supplied and cross-checked with shipped bytes); probe/lineup scenes not re-executed live (logs and PNGs read, arms recomputed from logged numbers); no model edits, no bar edits, no merge.

## 12. Skills used

- `gamedev-craft-audit` — hard-gate table G1-G15, five-part scoring, four region tables, evidence E1-E6, ranked P1/P2/P3 and release verdict.
- `pstack-agent-direction` — claim-by-claim adversarial checks (roof labels from GLB, 7.83 ink delta, cast of E5, dumpster/FillCaps/Sandbags, counts), own measurements, root-cause fixes, decision log, plain writing.
- `create-game-assets` — asset contract, atlas/palette/provenance checks, 3-band/hatch/no-dirty-helper rules, embedded image identity, triangle/draw/size caps.
- `gamedev-craft-visual-readability` — phone-scale day/night read, surface luminance on east wall and front_close, roof night tone, silhouette/form review.

## 13. Decision log

- **D1 height first:** GLB `Store_Roof` is high at the front (4.62) and low at the back (3.12), with a flat 4.48 body; the ruling is front eave 3.10 (2.79-3.41), back high edge 4.60 (4.14-5.06). Runner's "front 4.14-5.06, back 2.79-3.41" is wrong; M01.
- **D2 7.83:** paint 7.800 + ink 0.030 = 7.830; inside G11 top 7.02-8.58; not a fail.
- **D3 E5:** wrong companions (lockers, library, fire-station); must be fire-station, town-hall, country-church; M25. Redrock 250.0 x 98.1 px size itself passes.
- **D4 Q7/Q11:** Dumpster geometry present (44 tris) = fail; fence absent; FillCaps/Sandbags empties only = pass.
- **D5 old names:** 28/28 present; 68 part empties = 57 + 11 mapped old-only.
- **D6 counts:** columns 6, pumps 4, hoses 0, downspouts 0, back windows 0, lanterns 1 front + 2 side, bollards 4 but wrong place/red, pylon stack wrong, crest built 3.20 wide.
- **D7 E4:** 3/33 tree-blocked rays accepted under bar 5.1 (logged, QA 3/4 proof); no re-shoot.
- **D8 day shading:** east wall day/night and front_close day fail readability (median 2/1/0 and 4/3/2 sRGB); re-shoot readable; M26.
- **D9 Q14 extra ruling:** keep 3.50 m arm; door close intent; runner used 2.50 m formula (camera 3.375 m off as-built step, look 14.26 deg up); re-shoot and log intent; M23.
- **D10 paint lane:** no lettering exists; all allowed art missing is owner P2, not runner must-fix; Section 8.
- **D11 score:** gates 0, spec 0, style 0, paint 1, form 1 = **2/10 FAIL**; regions roof 2, doors 1, walls 2, ground 2; 27 P1 must-fix.
## 14. Re-audit (Section 8 pass) — PR #337 head `26e91040` under the new bar

Re-audit of the rebuild on `model/redrock-fuel-new-bar`, head `26e91040` (worktree `26e91048`), against base `345c6b12` (first audit + ledger Q1-Q16 closed). Judged on the shipped GLB (`models/redrock-fuel/redrock-fuel.glb`, 667,788 B, SHA-256 `0fae71f451eb2d332ffaf76782df288b2f89d3016004349ceae01c55d48fe998`; atlas 17,406 B, SHA-256 `fbb06751a958f0e019d835cc8b71ff1e4e60edd4a67e254bbb9b9b5c6f9b321a`, embedded image identical) and the files in the PR. PR #337 stays open and unmerged. Docs only: this section is appended on `audit/redrock-fuel-reaudit` off `345c6b12`; the #336 ledger is not edited.

### 14.1 Verdict

**ISSUES — FAIL, 5 / 10 overall. 5 P1 must-fix items. Zero regions at 9-10 with zero must-fix. PR #337 does not pass.**

| Part | Score | Reason |
|---|---:|---|
| gates | 0 / 2 | G1-G9, G11-G14 pass on my own read (G12 hull min 0.064 m; G13 four sides finished; G14 README row 1713 + manifest 667788 = GLB). **G10/Q9 and G15 fail**: the atlas paints a mountain emblem on the pylon OPEN board, which the Q9 ruling does not allow there (RF-33 "word `OPEN` only", RF-43 "emblems only on allowed parts"); no lettering or digits are painted, so G10 lettering itself is clean. **E5 fails**: in the 390x844 lineup shot town-hall is fully off-frame and fire-station is cropped; the committed log layout line is stale and names fire-station twice. **E6 fails**: the probe log omits the Q14 door-close intent. E1-E4 pass (arms re-derived below). |
| spec | 1 / 2 | 43 of 45 RF rows pass on my own GLB read; count/size/place match everywhere. RF-01/RF-10/RF-14/RF-30/RF-45 conflicts are accepted as P3 (14.2). RF-33 fails (OPEN board carries a mountain emblem + dark band, no `OPEN`), RF-43 fails (emblem on a panel off the allow-list). Wordmark/price/OPEN/poster/ICE/plaque art is owner paint lane (P2). |
| style | 2 / 2 | Sheet form is now right: mono-pitch store with standing seams, wedge store body, canopy fascia/soffit/crest, 2 columns on plinths, 2 islands / 2 pumps, pylon stack, clapboard + brick wainscot, colours. |
| paint | 1 / 2 | Atlas gates pass (1024, identical, L 49 / 210 / mean 104.43, 0 px < 44, all 73 tiles >= 3 L levels, roof tiles 85-159, glass flat art no hatch, no dirty helpers). Off-allow-list emblem on the OPEN board; allowed wordmarks/price/OPEN/poster/ICE/plaque are blank (owner P2 paint lane). |
| form | 1 / 2 | Reads clearly as the Redrock station at phone scale day and night (street, left, back, roof, 3/4, QA views). The E5 phone lineup does not show 4 of 4 buildings; E1-close day and E2 east wall are near-black in the real Noon/Night presets. |
| **total** | **5 / 10** | **FAIL / ISSUES** |

| Region | Score |
|---|---:|
| roof | **9 / 10** |
| doors | **8 / 10** |
| walls | **8 / 10** |
| ground | **8 / 10** |

### 14.2 Five ISSUES — rulings (one line each)

1. **Apron top +0.064 m vs y 0 — ACCEPT (P3).** It is the only value that satisfies RF-01 (24 x 16 slab inside the footprint), RF-45 (min y 0, no gaps) and G12 (hull min dim >= 0.064 m) together; the 0.064 m delta is inside the 0.15 m tolerance, all grounded parts sit at y 0 (embedded 0.064, no float) and paint bounds stay 24.00 x 16.00 x 7.80 min y 0.
2. **Store back wall z 7.70, depth 6.70 (-4.3 %) — ACCEPT (P3).** Inside the +-10 % depth test; the 0.30 m shift is 1.43x the 0.21 m place tolerance (inside 2x) and it closes the RF-10 (z 1..8) vs RF-23 (gutter/downspouts z 8.05) vs G11/G12 (z <= 8.00) conflict, keeping all back kit inside z <= 8.00 (gutter z 7.70-7.90, downspouts z 7.90 +- 0.045, shoes to 7.98).
3. **Pylon base plate 0.07 m vs 0.05 — ACCEPT (P3).** Delta 0.02 m is inside the 0.15 m tolerance and 0.07 m is required to clear the G12 hull minimum 0.064 m; base 0.45 x 0.07 x 0.45 on the apron, pole 0.16 from y 0 to 7.70.
4. **Display windows 1.90 x 1.80 vs ledger 2.00 h — ACCEPT (P3).** RF-14 itself fixes sill 0.80 and head 2.60, so 2.60 - 0.80 = 1.80; 1.80 sits inside the RF-14 test range 1.8-2.2 and matches sill/head (a ledger self-conflict, ruled in favour of sill/head).
5. **Lettering, wordmarks, emblem art deferred to the paint lane — ACCEPT for lettering/wordmarks (owner P2), MUST-FIX for the emblem actually painted.** No text or digit exists (0 letters/digits, G10 lettering clean) and blank boards/wordmark/price/OPEN/poster/ICE/plaque stay owner P2; but the atlas does paint mountain emblems: allowed on `Pylon_Sign` (brand) and pump headers, and **not allowed on `Pylon_Sign_Low` (OPEN board)** — remove that one (P1 W3).

### 14.3 Direct answers to the runner claims (own measurements)

| Claim | Finding |
|---|---|
| `check_rf_ledger.py`: 45 PASS / 0 FAIL | The log says 45/0, but the script is written to pass: RF-24 and RF-43 are hard-coded `True` (lines 316, 414); RF-10 accepts depth 6.3-7.7 (line 189); RF-14 accepts h 1.8-2.2; RF-30 accepts base 0.05-0.08; RF-45 checks a hand-picked 10-name floating list (line 431); RF-01 allows apron top 0.06-0.25. It cannot see the OPEN-board emblem (RF-43 is `True`). Not proof; my own read below is. |
| Geometry list (bounds 24.00 x 16.00 x 7.80 min y 0; canopy 18x9 top 5.20, fascia 0.40, soffit 4.80, 4 LEDs dia 0.30, crest 2.60x0.60 y 5.20-5.80, 2 columns 0.35 at x +-5.2 z -7.10 on 0.55 plinths; store eave 3.10 z 1.0 to 4.60 z 7.70; step 1.60x0.60x0.15; 2 leaves 0.90x2.20, handles 0.30, mid-rail 0.95, head 2.60; 2 display windows 1.90x1.80 x +-2.9 sill 0.80 head 2.60 proud 0.08; east 2.20x1.70 3 vertical panes; 2 west 0.70x0.80 sill 1.90; back 1.20x1.60 2x3 sill 1.90 head 3.50 x +3.2; 3 lanterns +5.2/-1.6/+4.2; gutter 12.0 + 2 downspouts 0.09 with shoes; wainscot 0.80 4 sides; 2 islands 1.00x2.40x0.15 at +-7.0,-4.2; 2 pumps 0.60x1.40x1.40 top 1.55 + 4 hoses + 4 nozzles; 4 bollards dia 0.15 h 0.90 yellow at +-7.0 z -5.3/-3.1; pylon top 7.80, 3 boards 2.60/2.00/1.15; base 0.45x0.07; pole 0.16; apron 24.00x0.064x16.00; no dumpster/fence/pickup/utility/interior/terrain; 28 old names as empties, 0 old meshes; 93 nodes = root + 2 mesh + 90 empties; 73 parts) | **All verified in the GLB.** Every one of the 73 geometry AABBs matches root `extras.part_aabbs` through the UV-tile mapping (0 mismatch); smallest hull dims: Apron 0.064, handles/base/hoses 0.07, lantern arms 0.08. Paint 4,282 + ink 4,282 = 8,564 tris, 2 materials, 2 primitives = 2 draws; ink max displacement 0.0350 (build log), ink AABB +0.0247 x/z, top 7.819. |
| Caps: atlas PIL L 49/210/104.43; GLB 667,788 B sha `0fae71f4...` | **Verified.** Atlas min 49 / max 210 / mean 104.425, 0 px < 44, 73/73 tiles >= 3 L levels; roof tiles 85/159 (mean ~120); glass tiles 7-10 L levels, hatch gone (M27 closed). |
| Checkers: precheck OK, check_model_spec PASS 1/1, audit_live 11/11, verify_rebuild 10 PASS / 0 FAIL / 4 WARN | **precheck PRECHECK_OK, check_model_spec PASS 1/1, verify_rebuild 10/0/4 re-run and seen.** `audit_live` 11/11 read from `build/audit.log` only (not re-run: needs the Blender MCP, not available in this sandbox). |
| E1-close at 3.50 m off step plane, look g+1.55, 0.70 deg down, frame 2.56 m | **Verified from the ledger rows and the log.** pos [2479.84, g+1.60, 2669.02] = C + f*3.10; Lp -0.40 -> 3.50 m off step plane; 4.10 m to wall Lw -1.00; look [2475.82, g+1.55, 2668.20]; +0.70 deg down; frame 2.56 m. |
| E2 left/right 25.60 m off x +-9 plane, frame 16.0 m | **Verified.** Wc = C + f*(-4.35); left [2465.58, -12.84, 2701.42], right [2479.50, -12.84, 2633.63] = Wc +- l*34.60; wall plane at Wc +- l*9.0 -> 25.60 m; frame 16.00 m = Dw; look g+2.60. (0.15 m anchor shift vs ledger 6.2 follows the accepted 0.30 m back-wall shift.) E2 back C - f*46.18 = 38.48 m off back wall Lb 7.70; look g+2.30. **Log error (P3):** log prints "frame 28.86 m" (0.625 x 46.18 from the anchor) where the frame at the back wall is 0.625 x 38.48 = 24.05 m. |
| E4: one instanced tree blocks 3/33 rays (pylon corner) | **Verified.** `instanced:geometry:680`, 3/33 rays, nearest 18.36 m; accepted under bar 5.1, QA 3/4 exists. |
| G9 night roof rect [136, 427, 305, 461] median 33.0, 67.8 % > 18 | **Verified.** My pixel read of `redrock-fuel_night_roof_390x844.png` in the same rect: median luma 32.7 (RGB median 26/34/36), 68.0 % > 18. |
| E5 lineup: fire-station + town-hall + country-church + redrock-fuel, redrock 250 x 98 px, 0 px2 overlap, both presets | **Cast is right in code, evidence fails.** `lineup.html` ECHELON (line 39) = fire-station (-28, 62), town-hall (-73, 112), country-church (-8, 164), matching `shoot_lineup.py` line 90. But the committed `shoot_lineup.log` line 5 still prints the old layout "fire-station (-27.50, 125.00), town-hall (-40.00, 225.00), fire-station (25.00, 120.00)" (not regenerated), and its own boxes show the failure in the 390x844 shot: town-hall [519.1, 332.6, 650.9, 385.3] is entirely outside x <= 390; fire-station [320.2, 333.3, 447.6, 417.3] runs 57.6 px past the right edge; only redrock [70.0, 399.8, 320.0, 497.8] (250 x 98) and country-church [197.0, 283.2, 266.0, 363.9] are in frame. `shoot_lineup.py` checks overlap and redrock width only, no in-frame condition. Night boxes identical to day (world-AABB projection). **M25 open.** |
| M26: day front_close median 37.0, night 44.0, east 125.0; two QA daylit renders added | **Numbers are whole-frame luma medians (ground/sky/HUD included), not surface readability.** My surface read: day front_close door region (x 100-290, y 250-560) median RGB 4/4/2, mean 7.2/6.3/3.7, 4.3 % > 18; day right/east wall (x 130-270, y 405-465) median 2/1/0, mean 4.7/3.2/2.4, 2.2 % > 18; night right/east wall median 15/10/6, mean 14.4/10.5/7.1, 9.8 % > 18. Night front_close is readable (median 32/35/33, 75.1 % > 18 in my rect). QA `side_daylit.png` and `entry_daylit.png` show the east wall/window/wainscot and door pair/handles/glass/wainscot clearly (whole-frame median 206 / 152), but they are custom-sun QA renders, not the ruled-arm shots. **M26 open** (two parts: D1, W2). |
| 16 shots Noon + Night, fetched GLB sha match, errors 0, warnings [], modelSource new:redrock-fuel, removedBy 0/0, collider added | **Verified in `probe-redrock-fuel.log`** (16 `SHOT` lines, 8 Noon + 8 Night, 390x844, obstruction log present, errors 0, fetched sha equals local). Note the night probe shots carry light weather (0.03-0.07), not zero. |

### 14.4 Must-fix closure M01-M27 (own measurements)

| ID | Status | Measured in the shipped GLB / evidence |
|---|---|---|
| M01 | **CLOSED** | Store wedge: eave 3.10 at z 1.0 rising to 4.60 at z 7.70 (rise 1.50); roof underside follows the slope (front 3.03, back 4.53), no box protruding; standing seams on both roof tiles. |
| M02 | **CLOSED** | Store floor at y 0 (old 0.90 plinth gone); wainscot 0.80 high on 4 sides, stops at door x +-0.90, proud 0.08; clapboard from 0.80 to eave on all sides. |
| M03 | **CLOSED** | Apron 24.00 x 16.00 x 0.064 at y 0-0.064; min y 0; all grounded parts bottom y 0; no part below 0 or floating (smallest hull dim 0.064; no part with 0.02 < y0 < 0.10). ISSUE 1 accepted. |
| M04 | **CLOSED** | Step 1.60 x 0.60 x 0.15, x -0.80..0.80, z 0.40..1.00, top 0.15, y0 0; door leaves bottom y 0.15 on the step, no gap. |
| M05 | **CLOSED** | 2 leaves 0.90 x 2.20 (x +-0.45, y 0.15-2.35, gap 0 at x 0), 2 mid-rails 0.95, 2 handles 0.30 at x +-0.12, 2 geometric leaves. |
| M06 | **CLOSED** | Glazing head 2.60, door head 2.60, display-window boxes proud 0.08, wainscot proud 0.08; storefront system x -3.85..+3.85 (7.70 wide, inside 7.0-8.0); old 4.80 sign band gone; header 2.60-3.03 clapboard. |
| M07 | **CLOSED** | 2 display windows 1.90 w x 1.80 h at x +-2.90, y 0.80-2.60, proud 0.08; black frames with vertical mullions; flat-art shelves. ISSUE 4 accepted (1.80 = 2.60 - 0.80, inside test 1.8-2.2). |
| M08 | **CLOSED** | East window (x -6.08..-6.00, local -X = sheet-right when facing front) 2.20 w x 1.70 h, sill 0.90, head 2.60, centre z 3.20; atlas `Store_Window_E` tile shows 3 vertical panes. |
| M09 | **CLOSED** | West wall (x +6.00 plane) 2 windows 0.70 x 0.80, sill 1.90, centres z 2.80 and 5.80; cream casing + 2x2 panes. |
| M10 | **CLOSED** | Back window 1.20 x 1.60 at x +3.20, sill 1.90, head 3.50, casing `Store_Window_B_Sill` 1.36 wide; 2 x 3 panes (atlas tile); on back wall z 7.74. ISSUE 2 accepted (wall at 7.70). |
| M11 | **CLOSED** | 3 lanterns: F1 x +5.2 y 2.77, F2 x -1.6 y 2.77, B x +4.2 y 3.36; shade 0.30, arm/drop geometry, unlit trim; F1 is on the wall right of the door bay under the canopy. |
| M12 | **CLOSED** | Back gutter 12.0 at y 4.38-4.52, z 7.70-7.90; 2 downspouts 0.09 dia at x +-5.85, z 7.90, y 0-4.44 + shoes to ground (z 7.98 max, inside 8.00). (z 7.90 vs target 8.05 = 0.15, at tolerance; inside the accepted depth shift.) |
| M13 | **CLOSED** | 4 LEDs dia 0.30 at x +-4.5, z -6.2 / -2.2, y 4.64-4.72 flush under soffit (4.72); unlit, no emissive. |
| M14 | **CLOSED** | 2 columns 0.35 x 4.50 x 0.35 at x +-5.20, z -7.10, y 0.30-4.80 on 2 plinths 0.55 x 0.55 x 0.30 (y 0-0.30); painted tile red lower third, dark band, cream shaft. |
| M15 | **CLOSED** | Crest 2.60 x 0.60 x 0.30 at x 0, y 5.20-5.80, z -7.90..-7.60, rust-brown geometry with ink edge. (P3 look: single-peak plate reads as a hump; the sheet emblem is multi-peak and its tile art is unpainted.) |
| M16 | **CLOSED** | 2 islands 1.00 x 0.15 x 2.40 at x +-7.0, z -4.2, y 0-0.15, hazard stripe band painted on the sides. |
| M17 | **CLOSED** | 2 pumps `Pump_00`/`Pump_10` 0.60 w x 1.40 d x 1.40 h at +-7.0, -4.2, y 0.15-1.55; `Pump_01`/`Pump_11` empties; painted cream body, red lower band, header, blank dial; no digits. |
| M18 | **CLOSED** | 4 hoses (2 per pump) dia 0.07 (radius 0.035) + 4 nozzles, attached y 0.86-1.48. (P3: straight vertical tubes, no loop, dia 0.07 vs ~0.04 target; within the RF-27 radius window 0.015-0.06 at its upper edge.) |
| M19 | **CLOSED** | 4 bollards dia 0.15 h 0.90 at x +-7.0, z -5.3 and -3.1, y 0-0.90, safety yellow with dark base ring. |
| M20 | **CLOSED** | Pylon 1.80 w, top 7.80, x +10.84, z -6.60 (0.20 m vs ledger -6.8, P3), double-sided; brand 1.80 x 2.60 y 5.20-7.80, price 1.80 x 2.00 y 3.20-5.20, OPEN 1.80 x 1.15 y 2.05-3.20, gaps 0.20/0.15; pole 0.16 y 0-7.70; base 0.45 x 0.07 x 0.45. ISSUE 3 accepted. Art: brand emblem OK, OPEN-board emblem off-list -> **W3**. |
| M21 | **CLOSED** | 73 parts, no dumpster/fence geometry; names `FillCaps`, `Sandbags_A/B` are empties. |
| M22 | **CLOSED** | README line 1713 `canopy 5.2, store front 3.1 / back 4.6, pylon 7.8`; spec specular 0.20; manifest 667788 = GLB bytes; probe fetched sha equals local. (P3 doc typo: README new section says `Store_Body ... y 0..4.47` where spec line 115 says 4.530 and the GLB back height is 4.53.) |
| M23 | **OPEN (partial) — W1** | E1-close arm is exact (3.10 from anchor, 3.50 off step, 4.10 to wall, look g+1.55, +0.70 deg, frame 2.56 m), but the Q14 door-close intent is NOT logged in `probe-redrock-fuel.log`: grep for intent / door pair / poster / wainscot / Q14 / handles in the log returns nothing; the only trace is a code comment (probe.py line 38) and a short README phrase "(door pair, handles, threshold, poster area)". Ledger 6.4/7.1 requires numbers **plus this intent** in E6. Also probe.py module docstring lines 22-27 still state the old Ww 12.00 / Dw 7.00 / store z +1..+8. |
| M24 | **CLOSED** | Probe resolved Ww 18.00, Dw 16.00, he 5.20, Lf 8.00, Lp -0.40, Lw -1.00, Lb 7.70, c_w -4.35, R3 45.70, R4 46.16 (log line 11); E2 left/right = Wc +- l*34.60, 25.60 m off x +-9 plane, frame 16.00 m; E2 back look g+2.30, 38.48 m off back wall. Only P3 log error: back frame printed 28.86 instead of 24.05. |
| M25 | **OPEN — G1** | Cast names are right in `lineup.html`/`shoot_lineup.py` but the 390x844 evidence does not show 4 of 4: town-hall box x 519.1-650.9 (off-frame), fire-station x 320.2-447.6 (57.6 px cropped), redrock 250 x 98 px, country-church 197.0-266.0 in frame; 0 overlap; committed log line 5 stale with old coordinates and "fire-station" twice; no in-frame check in `shoot_lineup.py`. |
| M26 | **OPEN — D1 + W2** | See 14.3: day E1-close door region median RGB 4/4/2 (mean 7.2/6.3/3.7, 4.3 % > 18); day E2 right/east wall median 2/1/0 (2.2 % > 18); night right/east wall median 15/10/6 (9.8 % > 18). Runner's 37/44/125 are whole-frame medians. QA daylit renders are clear but are not the ruled-arm evidence. |
| M27 | **CLOSED** | Glass tiles flat art, 7-10 L levels, no hatch; door leaves, display, east, west and back tiles all show 3-tone shelves/bottles/panes, no hatch, no baked glow, no interior mesh. |

**Closure count: 24 of 27 closed; M23 (partial), M25, M26 still open. Plus one new P1 (W3, OPEN-board emblem).**

### 14.5 Hard gates and evidence (own read)

| Gate | Result | Measured |
|---|---|---|
| G1-G9 | PASS | Bounds 24.00 x 16.00 x 7.80 paint (ink +0.0247 / +0.019 x/z, top 7.819 = loaded 24.05 x 16.05 x 7.82, inside windows); 2 mats / 2 draws; 8,564 tris; atlas 1024, L 49/210/104.43; roof tiles min 85 mean ~120; G9 night roof median 32.7 / 68.0 % > 18; G7 glass flat art no hatch; G8 ink 0.030. |
| G10 | **FAIL via Q9** | 0 letters/digits painted (lettering clean), but a mountain emblem is painted on the OPEN board, which Q9 allows only on fascia/crest/brand board/pump headers ("Nothing else, anywhere"). |
| G11 | PASS | Footprint 24.00 x 16.00 inside 21.6-26.4 / 14.4-17.6; front eave 3.10 inside 2.79-3.41; back high edge 4.60 inside 4.14-5.06; pylon top 7.80 inside 7.02-8.58; origin centre, min y 0. |
| G12 | PASS | No terrain/road/apron outside the 24 x 16 rect; 0 weeds; hull min dim 0.064 (>= 0.064); gaps 0 (door on step, column on plinth, pylon base on apron). |
| G13 | PASS | All four sides finished: clapboard + wainscot 4 sides, 6 windows, 3 lanterns, gutter/2 downspouts, back lantern. QA daylit side/entry/west/east/back/3q/front/roof views all show finished faces. |
| G14 | PASS | 28 old names as empties, 0 old meshes, 73 parts mapped; README row 1713 correct; manifest 667788 = GLB; probe fetched sha equals local; no override warnings. |
| G15 | **FAIL** | RF-33 and RF-43 do not pass on their test ("word `OPEN` only"; "emblems only on allowed parts"); the other 43 rows pass at count/size/place with the 5 accepted ISSUES. |
| E1 / E1-close | PASS (arm) / surface FAIL (D1) | Arms exact; street, left, back, roof, roof_left, 3/4 read; day E1-close entry dark. |
| E2 | PASS (arm) / surface FAIL (W2) | Arms exact; left/back day read; right/east wall dark day and night. |
| E3 | PASS | R3 45.70, camera g+10.42, look g+5.87 (0.75H), 37/37 rays clear both roof shots. |
| E4 | PASS | R4 46.16, 30 deg off front, 3/33 rays blocked by one instanced tree at 18.36 m, named in log; QA 3/4 proves the corner. |
| E5 | **FAIL (G1)** | 2 of 4 boxes not in the 390x844 frame; log stale; no in-frame check. |
| E6 | **FAIL (W1)** | Q14 door-close intent not in probe log; 16 shots, sha, errors 0, warnings [] otherwise OK. |

### 14.6 Sheet match (own read against `roger-fuel-station-redrock-ref-sheet.webp`, Drive id `1EwgqRch0mRpKuC1lzgG75i2TrfsGqJsJ`)

| Feature | Sheet | Shipped GLB | Match |
|---|---|---|---|
| Massing | Canopy over forecourt, small wedge store behind, pylon front-left | Canopy 18 x 9 top 5.20, store wedge 12 x 6.70 behind, pylon at x +10.84 z -6.60 | Yes |
| Roof slopes | Store mono-pitch low at front, high at back; canopy flat with standing seams | Eave 3.10 at z 1.0 -> 4.60 at z 7.70 (rise 1.50); standing seams on both roof tiles; crest on front crown | Yes |
| Pumps / islands | 2 islands, 2 pumps, 4 hoses, 4 bollards | 2 islands 1.00 x 2.40 at +-7.0,-4.2; 2 pumps 0.60 x 1.40 x 1.40 top 1.55; 4 hoses + 4 nozzles; 4 yellow bollards at +-7.0, -5.3/-3.1 | Yes |
| Pylon layout | 3-board stack: brand (emblem + wordmark), price (2 lines), OPEN; top 7.80 | Brand 2.60, price 2.00, OPEN 1.15, stack 2.05-7.80, both faces, pole 0.16, base 0.45 | Yes (OPEN board emblem wrong, W3) |
| Window layout | 2 front display + 1 large east (3 vertical panes) + 2 small high west + 1 back (2x3) | 2 front 1.90 x 1.80 +-2.9; east 2.20 x 1.70 3 panes; west 2 x 0.70 x 0.80 z 2.8/5.8; back 1.20 x 1.60 2x3 x +3.2 | Yes |
| Kit | No dumpster, fence, pickup, utility pole, interior, terrain | None of these in 73 parts or 90 empties; no terrain; apron only inside footprint | Yes (no invented kit) |

### 14.7 Region tables (5 checks x 2 pts)

**Roof — 9 / 10.** Form and slope: 2/2 (mono-pitch 3.10 -> 4.60, rise 1.50, overhangs 0.25 front/sides, underside follows slope). Roof surfaces: 2/2 (standing seams painted both roofs, grey metal, atlas 85-159, G9 night 32.7 / 68.0 %). Crest: 2/2 (2.60 x 0.60, x 0, y 5.20-5.80, rust-brown plate, ink edge). Gutter/downspouts: 2/2 (12.0 back gutter, 2 x 0.09 downspouts with shoes). Soffit kit: 1/2 (4 LEDs dia 0.30 flush, soffit 4.72-4.80, fascia 18 x 0.40 top 5.20; minus for crest reading as a single hump and zero rear roof overhang). No P1.

**Doors — 8 / 10.** Leaves/handles: 2/2 (2 x 0.90 x 2.20, y 0.15-2.35 on step, mid-rail 0.95, 2 handles 0.30, gap 0). Step/threshold: 2/2 (1.60 x 0.60 x 0.15, z 0.40-1.00, top 0.15, door bottom 0.15). Glazing/frames: 2/2 (head 2.60, frames proud 0.08, mid-rail geometric, flat glass art 3 tones). Entry evidence: 0/2 (day E1-close door region median RGB 4/4/2, 4.3 % > 18 — near-black; night readable; QA `entry_daylit` clear). Wainscot/glass tile: 2/2 (brick wainscot stops at door +-0.90; door leaf tile carries flat glass art and a pale centre panel; poster stays owner P2).

**Walls — 8 / 10.** Storefront: 2/2 (7.70 wide, 2 display windows 1.90 x 1.80 sill 0.80 head 2.60, charcoal frames, proud 0.08). Side/back windows: 2/2 (east 2.20 x 1.70 3 panes; west 2 x 0.70 x 0.80; back 1.20 x 1.60 2x3 + cream sill). Cladding: 2/2 (clapboard 3 tones 0.80 -> eave, wainscot 0.80 on 4 sides proud 0.08, cream header). Fittings: 2/2 (3 lanterns front +5.2/-1.6, back +4.2; gutter + 2 downspouts + shoes; store depth 6.70 / back wall 7.70 accepted). Wall evidence and sign art: 0/2 (E2 right/east wall median RGB 2/1/0 day, 15/10/6 night, near-black in the ruled arms; OPEN-board emblem off-list = W3; P2 paint-lane text/art still blank).

**Ground — 8 / 10.** Apron/contact: 2/2 (24.00 x 16.00 x 0.064 top, min y 0, 0 floating, 0 below, hull min 0.064). Islands/pumps/hoses/bollards: 2/2 (2 islands 1.00 x 0.15 x 2.40; 2 pumps 0.60 x 1.40 x 1.40 top 1.55; 4 hoses + 4 nozzles; 4 bollards dia 0.15 h 0.90 yellow; positions exact; hazard bands). Pylon geometry: 2/2 (top 7.80, 3-board stack 2.60/2.00/1.15, pole 0.16 y 0-7.70, base 0.45 x 0.07, z -6.60, double-sided). Clean footprint: 2/2 (no dumpster/fence/pickup/utility/weeds/FillCaps/Sandbags geometry, 28 old names empties, 73 parts, UV/AABB 0 mismatch). Polish: 0/2 (hoses straight vertical dia 0.07 no loop; pylon 0.20 m behind ledger z -6.8; OPEN board art off-list W3).

### 14.8 P1 fix list for this pass (region order roof, doors, walls, ground)

| # | Region | ID | Problem, measured | Target | Source of target | File to fix |
|---|---|---|---|---|---|---|
| 1 | **Roof** | none | No P1. Crest reading as a single hump and rear overhang 0 are P3 (14.9). | - | - | - |
| 2 | **Doors** | **D1** (M26) | Day E1-close entry is near-black: door region median RGB 4/4/2, mean 7.2/6.3/3.7, 4.3 % > 18 (runner logged whole-frame median 37, 64.6 %). Night E1-close is readable (median 32/35/33, 75.1 % > 18). | E1-close day OR night must show the Q14 door-close detail readably (door pair, handles, wainscot, threshold), **or** the owner must rule that QA `qa_entry_daylit.png` replaces the ruled-arm day frame as surface proof (bar G13 shadow-side rule). If QA replaces it: cite the QA surface pixels in README, do not cite whole-frame medians as surface proof. | Q14, M26, bar 5.1/G13 | `renders/redrock-fuel/probe-redrock-fuel.py` (line 52 note + front_close block lines 536-584), `probe-redrock-fuel.log`, `models/README.md` line 1922 |
| 3 | **Walls** | **W1** (M23/E6) | Q14 door-close intent missing from `probe-redrock-fuel.log` (grep: no poster/wainscot/door pair/Q14/intent); probe.py docstring lines 22-27 still print old Ww 12.00 / Dw 7.00 / store z +1..+8. | E6 log must carry the resolved arm numbers **and** the intent sentence: "door close shot on purpose: door pair (1.80 m, 2 leaves) with handles, door poster, threshold, brick wainscot; display windows and front-left lantern are covered by E1 front and E2/E4, not E1-close". Docstring shows resolved Ww 18.00, Dw 16.00, Lb 7.70. | ledger 6.2, 6.4, 7.1; Q14 | `renders/redrock-fuel/probe-redrock-fuel.py` lines 22-27 and the camera-params log write; regenerate `probe-redrock-fuel.log`; `models/README.md` line 1921 |
| 4 | **Walls** | **W2** (M26) | E2 right/east wall near-black: day region (x 130-270, y 405-465) median RGB 2/1/0, mean 4.7/3.2/2.4, 2.2 % > 18; night median 15/10/6, mean 14.4/10.5/7.1, 9.8 % > 18 (runner logged whole-frame median 125.0 day). QA `qa_side_daylit.png` shows the wall/window/wainscot finished. | E2 right day+night must show the east wall surface readably (window, wainscot, clapboard), **or** the owner must rule QA `qa_side_daylit.png` is the G13 surface proof for the shaded side; README line 1922 then quotes the QA render and marks the ruled-arm frames as page-lighting notes. | M26, bar G13, E2 | `renders/redrock-fuel/probe-redrock-fuel.py` line 52 note + README line 1922; or new QA render reference in `probe-redrock-fuel.log` |
| 5 | **Walls** | **W3** (new) | Atlas paints a mountain emblem (+ dark band) on the pylon OPEN board: `Pylon_Sign_Low` tile = cream field with emblem and dark bottom band; no `OPEN`. Q9 allows the emblem only on fascia, crest, pylon brand board and pump headers. | OPEN board face = cream field only, word `OPEN` only (owner paint lane will set the word); no emblem, no dark band. Brand board (`Pylon_Sign`) emblem and pump-header emblems stay. | RF-33 test "word `OPEN` only", RF-43 "emblems only on allowed parts", Q9 "Nothing else, anywhere" | `models/redrock-fuel/build/paint_atlas.py` (`Pylon_Sign_Low` tile draw; `emblem_tile` call path around lines 205/370/415), rebuild atlas + GLB, re-run G8/G9 means and `check_rf_ledger.py` |
| 6 | **Ground** | none | No P1 (pylon z -6.60 vs -6.8 = 0.20 m and straight dia 0.07 hoses are P3; pylon geometry, stack, base, apron, islands, pumps, bollards, hoses count all pass). | - | - | - |
| 7 | **Form / evidence (E5)** | **G1** (M25) | 390x844 lineup shot: town-hall box [519.1, 332.6, 650.9, 385.3] fully off-frame; fire-station [320.2, 333.3, 447.6, 417.3] cropped 57.6 px at x 390; only redrock [70.0, 399.8, 320.0, 497.8] 250 x 98 and country-church [197.0, 283.2, 266.0, 363.9] in frame. Committed `shoot_lineup.log` line 5 layout is stale ("fire-station (-27.50, 125.00), town-hall (-40.00, 225.00), fire-station (25.00, 120.00)") vs `lineup.html` line 39 / `shoot_lineup.py` line 90. No in-frame check exists. | All four buildings (redrock-fuel, fire-station, town-hall, country-church) fully inside the 390x844 frame (0 <= x0 and x1 <= 390, 0 <= y0 and y1 <= 844), unobstructed, 0 px2 overlap, redrock >= 120 px wide, on one fixed camera, day + night. Log prints the layout actually loaded and an explicit in-frame PASS/FAIL per building. | Q15, M25 | `renders/redrock-fuel/lineup.html` (ECHELON line 39 and/or portrait camera `posP/lookP/dirP` lines 44-46), `renders/redrock-fuel/shoot_lineup.py` (layout log line 90, add in-frame check near lines 105-125), regenerate `renders/redrock-fuel/shoot_lineup.log`, re-shoot `redrock-fuel_lineup_{day,night}_390x844.png` and embed the new record in the probe log |

### 14.9 P2 paint-lane items for the owner (not runner must-fix) and P3 notes

- **P2 owner paint lane:** `REDROCK FUEL` wordmark on canopy fascia and pylon brand board; `UNLEADED 2.89^9` / `DIESEL 3.19^9` on the price board; `OPEN` on the OPEN board (after W3 clears the emblem); pump header wordmarks; `COLD DRINKS / SNACKS / ICE` poster on right door glass (y 1.25-2.05, 0.55 x 0.80); `ICE` leaning board (x -1.6, y 0.15-0.65); `NO LOITERING` plaque (x -4.8, y 1.5); canopy-fascia emblem; crest plate paint (multi-peak silhouette) — the geometry plate is rust-brown only.
- **P3 notes:** (a) README new section says `Store_Body ... y 0..4.47`, spec line 115 says 4.530; (b) probe.py docstring lines 22-27 stale (old Ww/Dw); (c) probe log E2 back frame prints 28.86 m (anchor distance) where the wall frame is 24.05 m; (d) pylon z -6.60 vs ledger -6.8 (0.20 m, inside 2x but outside 0.15); (e) hoses straight vertical tubes dia 0.07, no loop; (f) roof rear overhang 0 (rear gutter flush); (g) crest single-peak hump; (h) night probe shots carry light weather 0.03-0.07 while the lineup log says clear; (i) `check_rf_ledger.py` leniencies (RF-24/RF-43 hard-coded True; RF-10 d 6.3-7.7; RF-14 h 1.8-2.2; RF-30 base 0.05-0.08; RF-45 10-name floating list; RF-01 apron top 0.06-0.25) — the script should print the measured value and the accepted ISSUE on every softened row, not PASS silently.

### 14.10 Checks run and not run

Run (own, in `.pr337` at 26e91040): GLB parse (nodes, extras, materials, primitives, triangle counts, AABB vs UV-tile mapping, 73 parts); atlas PIL L/tile/value-band/glass-tile/pane-count checks; PNG pixel measurements on the 16 probe shots and 11 QA shots; arm re-derivation from ledger 6.1/6.2/7.1 against the probe log; `precheck_layout.py` -> PRECHECK_OK; `check_model_spec.py models/specs/redrock-fuel.md` -> PASS 1/1; `verify_rebuild.py` -> 10 PASS / 0 FAIL / 4 WARN; ref sheet fetch (808,128 B, SHA-256 `6f27ba15...`) and visual comparison; `check_rf_ledger.py` code read (not used as proof). Not run: Blender/`audit_live.py` (no Blender MCP here; read `build/audit.log` 11/11), live browser probe/lineup (Playwright not run here; judged the committed logs and PNGs), any `npx`/web build.

### 14.11 Skills used and where they changed judgement

Loaded and used: **`create-game-assets`** and **`pstack-agent-direction`**.
- `create-game-assets` (atlas/tile contract, provenance, silhouette read): it made me measure every tile and the flat-art glass tiles one by one instead of accepting "no lettering" as a clean G10 — that is how the off-allow-list mountain emblem on `Pylon_Sign_Low` was found, and why I held the paint-lane boundary for blank boards (owner P2) while failing the runner's own extra art (P1 W3). It also had me check pane counts in the atlas tiles (east 3 panes, back 2x3) rather than trusting the part sizes, and kept the crest/roof-tile value read on the two-band roof test.
- `pstack-agent-direction` (proof by running, no log on trust, root cause, decision log): it changed the verdict from "trust the 45/0 log and README numbers" to re-deriving the E1/E2 arms from ledger 6.1/6.2/7.1 and re-measuring the renders, which exposed that M26's 37/44/125 are whole-frame medians and that M25's own log boxes put town-hall off-frame and fire-station cropped; root-cause reading of RF-10 vs RF-23 vs G11/G12 led to accepting the 6.70/7.70 store depth as P3 rather than failing it; and the adversarial check of `check_rf_ledger.py` showed the softened tests, so its 45/0 is reported as "true by its own tests, not proof".

### 14.12 Decision log

| # | Decision | Reason |
|---|---|---|
| D1 | FAIL 5/10, PR #337 stays open | 5 P1 open (M23 partial, M25, M26, new W3); 24/27 closed |
| D2 | ISSUE 1 apron +0.064 accepted | only value satisfying RF-01 + RF-45 + G12 together; inside 0.15 |
| D3 | ISSUE 2 store depth 6.70 / back wall 7.70 accepted | inside +-10 %; closes RF-10/RF-23/G11/G12; 0.30 = 1.43x place tol |
| D4 | ISSUE 3 base 0.07 accepted | delta 0.02; G12 hull min 0.064 |
| D5 | ISSUE 4 display 1.90 x 1.80 accepted | 2.60 - 0.80 = 1.80; ledger 2.00 h self-conflicts; inside 1.8-2.2 |
| D6 | ISSUE 5 lettering deferred accepted (P2 owner); emblem on OPEN board NOT accepted | no letters/digits; but emblem on OPEN board is off Q9 ("Nothing else, anywhere") -> W3 |
| D7 | M26 kept open as D1 + W2 despite QA daylit renders | the ruled-arm day/night surfaces are still near-black; QA is clear but is not the ruled-arm evidence; fix allows an explicit owner G13 ruling |
| D8 | E4 tree 3/33 accepted (unchanged) | frozen dressing named in log; bar 5.1; QA 3/4 proof |
| D9 | score bands: gates 0/2 (G10/Q9 + G15 + E5 + E6 fail), spec 1/2 (RF-33/RF-43 fail, rest pass with P3), style 2/2, paint 1/2 (numeric gates pass, off-list emblem), form 1/2 (E5) | old 8 = new 5; PASS needs 9-10 and zero must-fix |
## 15. Harsh re-audit (P1 fix pass 2) — PR #337 head `37747979` under the new bar

Re-audit of the P1 fix pass on PR #337 (`model/redrock-fuel-new-bar`), head `37747979` (`Fix redrock-fuel pass 2 P1: OPEN board art, surface readability, Q14 intent, E5 in-frame, strict ledger`), base `26e91040`, judged on the shipped GLB (`redrock-fuel.glb`, 667,400 B, SHA-256 `9bcd6c2c1ecba78f385ea7ac9d07c5b1969ef3fcb26da0e59b329f8bde8c86ec`) and atlas (`redrock-fuel-paint.png`, 17,020 B, SHA-256 `000a19cd3d959073332f469cfc90e0500a2888dce182aaab76ac3674ca671760`, embedded image identical). PR #337 stays open and unmerged. Docs only; the Q1-Q16 ledger is not edited. Base `78af11ca` carries the Section 14 commit message but not its content; Section 14 is carried into this docs PR from `29e5ba8`, then Section 15 is appended.

### 15.1 Verdict

**ISSUES — FAIL, 5 / 10 overall. 1 P1 must-fix (W4 / G7). Four of the five prior P1s are closed; one new P1 is open. PR #337 does not pass.**

| Part | Score | Reason |
|---|---:|---|
| gates | 0 / 2 | **G7 fails:** broad wall field tile `Store_Body` (clapboard, 112 x 64 px) has only 2 non-ink fill tones (L 236 and L 255); light and mid bands both clipped to L 255. **G15 fails:** must-have RF-18 "tile 3 bands" is not met. G1-G6, G8-G14 pass; E1-E6 complete (E5 in-frame, E6 Q14 intent, E1-close/E2 readable). |
| spec | 1 / 2 | 44 of 45 RF rows pass on my own GLB/atlas read; count/size/place match; accepted P3 items unchanged; RF-18 fails its "3 tones" test. Owner paint-lane art remains P2 (not runner must-fix). |
| style | 1 / 2 | Form language right, hatch clean, no dirty helpers, UV median 1.000; 2 tiles are below the 3-tone rule (`Store_Body` broad wall field; `Store_Door_Threshold` step) -> style 1 per 2.5. |
| paint | 1 / 2 | One 1024 sRGB atlas identical to embedded; PIL L min 59 / max 255 / mean 108.32; roof G9 pass; glass flat art clean; no off-list emblem; **but** `Store_Body` lost its light/mid separation (clipped) and the step tile has 2 tones, so "3 value bands on every material tile" is not met. |
| form | 2 / 2 | Reads as Redrock Fuel at 390 x 844 day and night; four finished sides; E5 line-up now shows all four buildings in frame with 0 overlap; E1-close and E2 east wall read; no floating part, hole or z-fight. |
| **total** | **5 / 10** | **FAIL / ISSUES** |

| Region | Score |
|---|---:|
| roof | **9 / 10** |
| doors | **9 / 10** |
| walls | **9 / 10** |
| ground | **9 / 10** |

### 15.2 Prior 5 P1s — closure on the shipped artifacts

| Prior P1 | Status | My measurement |
|---|---|---|
| **W3** OPEN-board emblem | **CLOSED** | `signopen_tile` paints `Pylon_Sign_Low` as blank cream 3-band plate with thin rust border only. Tile L levels 6 (59 ink, 98/132 rust, 175/222/253 cream), no emblem, no dark band. Brand board `Pylon_Sign` and pump header keep the emblem; E-shots and day/night line-up show the bottom board blank. |
| **W2 + D1** near-black door/east wall | **CLOSED** | Paint `COLOR_0` all (1,1,1,1); shadow-side tiles lifted. Day E1-close door ROI [56,298,334,638]: median RGB 35/36/27, 84.5 % > 18, 1.8 % <= 10; night 95/97/101, 99.1 %, 0.6 %. Day E2 right/east wall [122,382,268,480]: 42/43/39, 93.4 % > 18, 3.2 % <= 10; night 108/119/122, 98.0 %, 1.6 %. Phone-scale crops show door pair, handles, glass shelves, mid-rail, wainscot, east window 3 panes, clapboard, roof slope and downspout. |
| **W1** Q14 intent | **CLOSED** | E6 line 13 and both front_close SHOT lines (26, 30) carry the Q14 door-close intent sentence; stale `Ww 12.00 / Dw 7.00` hits = 0; docstring/resolved params show `Ww 18.00`, `Dw 16.00`, `Lb 7.70`. E1-close re-derived: C + f*3.10 = 3.50 m off step plane Lp -0.40, 4.10 m to wall Lw -1.00, look g+1.55, 0.70 deg down, frame 2.56 m. E2 left/right = Wc +- l*34.60, 25.60 m off wall, frame 16.00 m. |
| **E5** line-up | **CLOSED** | Log layout matches `lineup.html` ECHELON: fire-station (4.00, 94.00), town-hall (-19.00, 120.00), country-church (24.50, 111.00). Day + night boxes all inside 390 x 844: redrock 250.0 x 98.0, fire-station 101.8 x 71.5, town-hall 109.9 x 50.9, country-church 93.2 x 99.3 px; 0 px2 overlap on all 6 pairs; errors 0. `shoot_lineup.py` adds an in-frame/overlap/width check and exits 1 on fail. Line-up images show all four buildings readable. **Width ruling in 15.4.** |
| **Strict ledger** | **CONFIRMED strict on geometry** | Re-ran `check_rf_ledger.py`: exit 1, **39 PASS / 4 FAIL / 2 NOT-APPLICABLE-CHECKER**. No hard-coded `True`; RF-24/RF-43 are N/A (text/paint only); RF-10 tests z +1..+8 / D 7.00 +-0.05; RF-30 tests base 0.05 +-0.01; RF-45 checks all 22 grounded parts + apron top; RF-14 tests ruled 1.80 +-0.02. The 4 FAILs are exactly RF-01 (apron top +0.064), RF-10 (z1 7.70 / D 6.70), RF-30 (pylon base 0.07), RF-45 (apron top +0.064) = the owner-accepted P3 rows. Caveat: RF-42 still does not test 3 bands per tile (15.3). |

### 15.3 New P1 — W4 / G7: clapboard wall tile clipped to 2 tones

The lift plus atlas mean normalization (mean 108.32, padding L 50) pushed the light and mid bands of `Store_Body` to 255 and merged them.

- **`Store_Body`** (clapboard wall field tile, rect (100,394)-(212,458), 112 x 64 px): non-ink L **236** (`[245,236,216]`, 2,864 px) and L **255** (`[255,255,255]`, 2,576 px + `[255,255,252]`, 1,568 px = 4,144 px); ink L 59 (`[69,57,47]`, 160 px). The top light band and the middle band are both L 255; only the lower dark band is L 236. The enlarged tile reads as a white upper field plus one cream lower band, not 3 flat value bands.
- **`Store_Door_Threshold`** (step tile, rect (855,417)-(967,459), 112 x 42 px): non-ink L **229** (`[236,228,214]`, 2,242 px) and L **255** (`[255,255,252]` 1,568 px + `[255,255,255]` 784 px = 2,352 px); ink L 59 (110 px). Also 2 fill tones. Step/pad tile <3 tones is a P2 gap, not the gate fail, but fix it in the same pass.
- **Why this fails the bar:** G7 0 = fail on "broad tile with < 3 tones"; "broad" = a wall, roof, door or ground field tile (>= 96 px side or a full field); `Store_Body` is the 112 x 64 clapboard wall field tile. Section 8.1: "a G7 fail only on a broad field tile." RF-18 must-have requires "tile 3 bands"; G15 therefore fails. README line 159's "3 value bands per tile" is false. The "73/73 tiles >= 3 L levels" check counts the ink hatch (L 59) as one level; only 71/73 tiles have >= 3 non-ink fill tones.
- **Checker gap:** RF-42 prints "3 bands per tile, no blobs/cracks/hatch" but its condition tests only atlas global min >= 44 and mean 95-115; RF-18 tests only that `Store_Body` exists with top > 3.0 m. Neither is proof of per-tile 3 bands. This is a P3 checker-text issue, not the P1 itself; the P1 is the clipped tile.

### 15.4 Direct answers to the runner claims and the owner width question

| Claim / question | Finding |
|---|---|
| W3: OPEN board blank; emblem only brand board + pump header | **Verified.** Tile source and atlas colors show blank cream 3-band + thin rust border; E-shots and line-up read blank. Brand `Pylon_Sign` and pump header keep the emblem. **Closed.** |
| W2/D1: measured surface medians and "reads like passing buildings" | **Numbers verified; readable at phone scale.** On the ruled side arm, redrock day east wall 42/43/39 with 93.4 % > 18 and 3.2 % <= 10; passing fire-station day right 93.9 % > 18 / 2.2 % <= 10 and town-hall day right 62.6 % > 18 / 20.2 % <= 10; redrock night east wall 98.0 % > 18 vs fire-station night 6.0 % and town-hall night 1.8 %. Day E1-close 84.5 % > 18 / 1.8 % <= 10 is darker in median than the sun-facing day front_close of town-hall (91/77/47, 97.8 % > 18, 1.7 % <= 10) and country-church (83/77/58, 95.5 % > 18, 3.8 % <= 10), but its low-luma share matches/betters them and every Q14 detail reads. Whole-frame luma is reference only (redrock day right 126 vs FS 69 / TH 92 / CC 101; night redrock brighter); QA daylit renders not used as proof. **M26 / D1 + W2 closed.** |
| W1: Q14 intent in log; stale hits 0 | **Verified.** Intent sentence present in E6 line 13 and SHOT lines 26/30; stale Ww/Dw hits 0; docstring and log show Ww 18.00 / Dw 16.00. **Closed.** |
| E5: cast, boxes, in-frame check, 0 overlap | **Verified.** Four boxes inside 390 x 844 day + night; 0 overlap all 6 pairs; redrock 250.0 x 98.0 >= 120; log layout matches `lineup.html`; hard check exits 1 on fail. **Closed.** |
| **Owner ruling: "all four buildings >= 120 px wide in frame"** | **Not the ruled requirement; no P1 for width.** Bar Section 5.3 and the 20 Dec standing clause (Section 8.2) and ledger Q15 say the 120 x 100 px size gate applies to the **audit target only**. Companions must be fully in frame and unobstructed, no box overlap, one camera/distance, every box logged, lights match. Redrock at 250.0 px meets 120; fire-station 101.8, town-hall 109.9 and country-church 93.2 px are allowed companions. Four buildings at 120 px need 480 px of frame that does not exist in 390 px. Changing the rule needs a new bar ruling first; do not fail E5 or the runner on this clause. |
| Strict ledger: 39 / 4 / 2 and 4 FAILs accepted P3 | **Verified.** Exit 1; FAILs RF-01, RF-10, RF-30, RF-45 exactly match accepted P3 rows (apron top +0.064, back wall 7.70 / depth 6.70, pylon base 0.07). RF-24/RF-43 are N/A. No hard-coded `True`. Caveat: RF-42/RF-18 do not test per-tile 3 bands. |
| Build numbers | **Verified.** GLB 667,400 B sha `9bcd6c2c...` matches; paint 4,282 + ink 4,282 = 8,564 tris; 2 materials, 2 draws; ink max displacement 0.0350 m; atlas 17,020 B sha `000a19cd...`, PIL L min 59 / max 255 / mean 108.32; embedded PNG identical; 16 probe shots, errors 0, warnings []; `audit_live` 11/11 read from `build/audit.log`; `verify_rebuild` 10 PASS / 0 FAIL / 4 WARN; G9 night roof rect [136,427,305,461] my pixel read median 44.0, 95.6 % > 18. **Max 255 is the clipping evidence for W4.** |
| README / probe doc nits | **P3.** README new section says `Store_Body ... y 0..4.47` where spec line 115 and GLB give 4.530/4.53; E2 back SHOT logs "frame 28.86 m" (anchor distance) where wall frame is 0.625 x 38.48 = 24.05 m. Both non-blocking. |

### 15.5 Hard gates and evidence (own read)

| Gate | Result | Measured |
|---|---|---|
| G1-G6 | PASS | 2 materials (`ink`, `mat_redrock-fuel`), 2 draws; 8,564 tris; ink 0.030 m growth max 0.0350, 0 hull violations, no `COLOR_0`, culling on, roughness 1.0; paint 4,282 (3,000-5,500); GLB 667,400 B plain, 1 image. |
| **G7** | **FAIL** | Broad wall field tile `Store_Body` (112 x 64) has 2 fill tones (L 236 / 255); light and mid both L 255. `Store_Door_Threshold` also 2 tones (P2). All other tiles clean, ordered hatch, no dirty helpers; OPEN tile blank; glass flat art no hatch. |
| G8 | PASS | Atlas 1024 sRGB, PIL L min 59 (0 px < 44), max 255, mean 108.32 (100-110). The max 255 reflects clipping, not a G8 fail. |
| G9 | PASS | Roof tiles min 105, mean 149.4 / 148.05; night roof rect [136,427,305,461] median 44.0, 95.6 % > 18. |
| G10 | PASS | 0 letters/digits; no off-list emblem; OPEN board blank cream/rust; emblem only on brand board and pump header; owner paint-lane text deferred (P2). |
| G11 | PASS | Bounds 24.00 x 16.00 x 7.80; front eave 3.10, back high edge 4.60, pylon top 7.80; origin centre, min y 0. |
| G12 | PASS | No terrain/road/weeds outside 24 x 16; hull min dim 0.064; gaps 0. |
| G13 | PASS | Four sides finished; E2 east wall now readable day + night; QA day views unaffected. |
| G14 | PASS | 28 old names as empties, 0 old meshes, 73 parts; manifest 667400 = GLB; README SHA/row match; probe fetched sha matches; no override warnings (probe payload `warnings: []`). |
| **G15** | **FAIL** | RF-18 must-have "tile 3 bands" fails on `Store_Body`; other RF rows pass at count/size/place with accepted P3 rows RF-01, RF-10, RF-14, RF-30, RF-45 and owner P2 art. |
| E1 / E1-close | PASS | Arm exact; day/night surface readable (15.2); Q14 intent logged. |
| E2 | PASS | Arms exact; left/right/back day + night captured; east wall readable day/night; E2 back frame log P3. |
| E3 | PASS | R3 45.70, camera g+10.42, look g+5.87; 37/37 rays clear; G9 rect passes. |
| E4 | PASS | 3/33 tree-blocked rays logged at 18.36 m; accepted under bar 5.1; QA 3/4 proof. |
| E5 | PASS | 4/4 in frame day + night, 0 overlap, redrock 250.0 px, hard check exits 1 on fail; width clause ruled in 15.4. |
| E6 | PASS | 16 shots; resolved params Ww 18 / Dw 16 / Lb 7.70; Q14 intent in log; errors 0; warnings []; modelSource `new:redrock-fuel`; fetched GLB sha = local. Night shots carry light weather 0.05-0.07 (P3, unchanged). |

### 15.6 Sheet match and region tables

**Sheet match:** unchanged from 14.6 (massing, roof slopes, pumps/islands, window layout, no dumpster/fence/pickup/utility/interior/terrain all match the sheet). Pylon stack matches; OPEN board now blank cream/rust with word left to owner paint lane. No new mismatch.

**Roof — 9 / 10.** Form/slope 2/2 (mono-pitch 3.10 -> 4.60, rise 1.50). Roof surfaces 2/2 (standing seams, G9 night 44.0 / 95.6 %). Crest 2/2 (2.60 x 0.60, y 5.20-5.80). Gutter/downspouts 2/2 (12.0 gutter, 2 x 0.09 downspouts with shoes). Soffit kit 1/2 (4 LEDs, fascia/soffit exact; P3 crest single hump, zero rear overhang). No P1.

**Doors — 9 / 10.** Leaves/handles 2/2 (2 x 0.90 x 2.20, mid-rail 0.95, 2 handles 0.30, gap 0). Step/threshold 1/2 (geometry 1.60 x 0.60 x 0.15 exact; `Store_Door_Threshold` tile has 2 fill tones L 229 / 255, P2). Glazing/frames 2/2 (head 2.60, frames proud 0.08, flat glass art). Entry evidence 2/2 (day 35/36/27, 84.5 % > 18, 1.8 % <= 10; night 95/97/101, 99.1 %, 0.6 %; Q14 details read). Wainscot/glass tile 2/2 (door glass flat art; poster owner P2). No P1.

**Walls — 9 / 10.** Storefront 2/2 (7.70 wide, 2 display windows 1.90 x 1.80, sill 0.80 head 2.60, proud 0.08). Side/back windows 2/2 (east 2.20 x 1.70 3 panes; west 2 x 0.70 x 0.80; back 1.20 x 1.60 2x3). Cladding 1/2 (geometry/size exact; 0.80 wainscot 4 sides; **`Store_Body` broad wall tile clipped to 2 fill tones = G7 fail / P1 W4**). Fittings 2/2 (3 lanterns, gutter, 2 downspouts, accepted 6.70/7.70 depth). Wall evidence and sign art 2/2 (E2 day 42/43/39, 93.4 % > 18, 3.2 % <= 10; night 108/119/122, 98.0 %, 1.6 %; OPEN board blank; brand/pump emblem allowed; P2 paint-lane text blank). **P1 W4.**

**Ground — 9 / 10.** Apron/contact 2/2 (24.00 x 16.00 x 0.064, min y 0, 0 floating, 0 below, hull min 0.064). Islands/pumps/hoses/bollards 2/2 (2 islands, 2 pumps, 4 hoses + 4 nozzles, 4 yellow bollards; positions exact). Pylon geometry 2/2 (top 7.80, 3-board stack 2.60/2.00/1.15, pole 0.16, base 0.07 accepted, double-sided). Clean footprint 2/2 (no dumpster/fence/pickup/utility/weeds/FillCaps/Sandbags; 73 parts). Polish 1/2 (P3 hoses straight vertical dia 0.07 no loop; pylon z -6.60 vs ledger -6.8; W3 emblem gone). No P1.

### 15.7 Must-fix list (region order roof, doors, walls, ground)

| # | Region | ID | Problem, measured | Target | Source | File to fix |
|---|---|---|---|---|---|---|
| 1 | **Roof** | none | No P1. Crest single-hump and zero rear overhang are P3. | - | - | - |
| 2 | **Doors** | none P1 (P2 tile) | `Store_Door_Threshold` step tile has only 2 fill tones (L 229, 255 + ink) - 112 x 42 px. | 3 distinct fill bands on the step tile. | G7 step/pad note; RF-16; 2.5 | `models/redrock-fuel/build/paint_atlas.py` (`step_tile` palette / lift) |
| 3 | **Walls** | **W4 (new, P1)** | `Store_Body` clapboard wall field tile (112 x 64, rect (100,394)-(212,458)) has 2 non-ink fill tones: L 236 (`[245,236,216]`) and L 255 (`[255,255,255]` + `[255,255,252]`); light and mid bands both clipped to 255. G7 broad field tile <3 tones; RF-18 "tile 3 bands" fail; G15 fail; README line 159 false. | Restore 3 distinct flat fill bands (light / mid / dark, each separated by >= 8 L) on `Store_Body` after normalization; keep PIL L min >= 44, mean 100-110, roof G9, neutral `Col`, and ruled-arm readability (day E1-close >= 84 % > 18, day E2 >= 93 % > 18, night >= 98 % > 18). Rebuild atlas + GLB; update README/checker text to match. | G7 (broad tile <3 tones); RF-18 "3 tones"; G15; bar 2.5/2.6; Section 8.1 | `models/redrock-fuel/build/paint_atlas.py` (`CLAP` palette, shadow-side lift, global mean normalization / padding); `models/README.md` line 159; `models/redrock-fuel/build/check_rf_ledger.py` (RF-18 / RF-42 per-tile 3 fill-tone test) |
| 4 | **Ground** | none | No P1; P3 hoses and pylon z. | - | - | - |

**P1 count: 1 (W4).** P2 runner items to fold into the same pass: `Store_Door_Threshold` 2 tones; README line 159 "3 value bands per tile" false; checker RF-18/RF-42 must test per-tile 3 fill tones instead of printing an unverified claim. P2 owner paint-lane art (wordmark, prices, OPEN, poster, ICE, plaque, crest paint) stays owner-side, not runner must-fix. P3 notes: E2 back frame 28.86 vs 24.05; README `Store_Body y 0..4.47` vs 4.530; hoses straight dia 0.07; pylon z -6.60 vs -6.8; crest single hump / zero rear overhang; night probe light weather 0.05-0.07.

### 15.8 Checks run and not run

Run (own, in `.audit_pass2/pass2` at 37747979): GLB parse (nodes, extras, materials, primitives, tris, AABB, embedded PNG); atlas PIL L/tile unique-value and RGB-count read; enlarged tile crops; PNG pixel measurements on E1-close/E2 right day + night and G9 roof; passing-building ROI comparison; `precheck_layout.py` -> PRECHECK_OK; `check_model_spec.py models/specs/redrock-fuel.md` -> PASS 1/1; `verify_rebuild.py` -> 10 PASS / 0 FAIL / 4 WARN; `check_rf_ledger.py` -> exit 1, 39 PASS / 4 FAIL / 2 N/A; source read of `check_rf_ledger.py`, `paint_atlas.py`, `shoot_lineup.py`, `lineup.html`; probe log + lineup log + README/spec read. Not run: Blender/`audit_live.py` (no Blender MCP; read `build/audit.log` 11/11), live browser probe/lineup (Playwright not run; judged committed logs/PNGs), any `npx`/web build.

### 15.9 Skills used and where they changed findings

- **`gamedev-craft-audit`** — hard-gate table, 5-part scoring, region tables, verdict and evidence template. It made G7 a hard-gate fail (broad wall field tile <3 tones), set gates 0 / spec 1 / style 1 / paint 1 / form 2 = 5/10, and kept the strict-ledger and E5 checks evidence-based instead of accepting the runner's pass claims.
- **`gamedev-craft-visual-readability`** — phone-scale day/night surface read and comparison against the three passing buildings. It confirmed the ruled arms now read (day E1-close 84.5 % > 18 / 1.8 % <= 10; day E2 93.4 % / 3.2 %; night 98.0 % / 1.6 %) and closed W2/D1/M26, while rejecting whole-frame medians and QA daylit renders as surface proof; it also noted day front_close is darker in median than sun-facing passing entries and judged G9 night roof.
- **`create-game-assets`** — atlas and tile-by-tile audit, value-band and allow-list checks. It changed the verdict: inspecting every tile instead of trusting "73/73 >= 3 L levels" found `Store_Body` clipped to 2 fill tones (light/mid both L 255) and `Store_Door_Threshold` at 2 tones; it also verified the OPEN board is blank, the brand/pump emblems stay on the allow-list, glass flat art is clean, and held the owner paint-lane boundary.

### 15.10 Decision log

| # | Decision | Reason |
|---|---|---|
| D1 | **FAIL 5/10, 1 P1 (W4/G7); PR #337 stays open** | 4 of 5 prior P1s closed; new G7 broad-tile 2-tone clip fails gates and G15 |
| D2 | E5 width ruling: target-only 120 px, no P1 | Bar 5.3 + 8.2 standing clause + Q15; redrock 250.0 passes; companions 101.8 / 109.9 / 93.2 allowed; all-four >= 120 would need a new bar ruling and cannot fit 390 px |
| D3 | W2/D1/M26 closed; E1-close/E2 readable | Ruled-arm ROI medians and >18 / <=10 shares match or exceed passing side walls; phone-scale detail reads; QA not used as proof |
| D4 | W3 closed; owner paint-lane art stays P2 | OPEN tile blank cream 3-band + rust border; emblem only brand board + pump header; no text/digits |
| D5 | W1 closed | Q14 intent in E6 + SHOT lines; arm exact; stale hits 0 |
| D6 | Strict ledger verified 39/4/2; 4 FAILs accepted P3 | No hard-coded True; RF-10/30/45/14 test the ledger as written; RF-24/RF-43 N/A; RF-42/RF-18 do not test 3 bands per tile |
| D7 | G7 fail on `Store_Body`; gates 0, style 1, paint 1, walls 9 | 112 x 64 clapboard wall field tile has only L 236 / L 255 fill tones; light/mid clipped to 255 |
| D8 | P2/P3 carry | Threshold tile 2 tones (P2); README/checker text (P2/P3); doc nits, hoses, pylon z, crest, weather (P3); owner paint lane P2 not runner must-fix |

## 16. Harsh re-audit (P1 fix pass 3) — PR #337 head `8b2862c2` under the new bar

Re-audit of the P1-only fix pass on PR #337 (`model/redrock-fuel-new-bar`), head `8b2862c2` (`Fix pass 3 (P1): restore Store_Body 3-band clapboard fill after normalization`), judged on the fresh GLB, atlas, logs and shots in `8b2862c2`. Prior head `37747979` and its numbers are superseded. PR #337 stays open and unmerged. Docs only; ledger `docs/audits/redrock-fuel-ledger.md` is untouched.

Base note: `feat/rogersville-skate-world` at `ecc4bc3a` has `docs/audits/redrock-fuel-audit.md` through Section 13 only. PR #341 merged with no file change (`2d86cad3`; its head `b43f8ac3` was already the base file), so Sections 14 and 15 are not on `feat`. This docs PR carries Section 14 (from `29e5ba8`) and Section 15 (from `94f84f30`) into the file and appends Section 16.

### 16.1 Verdict

**PASS — 9 / 10 overall, zero runner must-fix (zero P1, zero runner P2). PR #337 can merge under the bar.** W4 is closed; all prior P1s remain closed; no new P1 was found. Owner paint-lane lettering/wordmark art stays deferred P2 (owner lane, not a runner must-fix and not a PR #337 merge blocker).

| Part | Score | Reason |
|---|---:|---|
| gates | 2 / 2 | All 15 gates measured in the 2-band; evidence E1-E6 complete. G7 passes 73/73 tiles at >= 3 non-ink fill tones; G15 passes RF-18 and RF-42; PIL L min 59 / max 255 / mean 108.32; G9 night roof median 44.0, 95.6 % > 18. |
| spec | 1 / 2 | On my GLB/atlas read every must-have feature is present at the ruled count/size/place; checker 39 PASS / 4 FAIL / 2 N/A, and the 4 FAILs are the owner-accepted P3 rows (RF-01, RF-10, RF-30, RF-45). Spec 1 under bar 2.4 (P3 only): RF-10 back wall z 7.70 / D 6.70 is 0.30 m off place, inside the 2x tolerance 0.42; RF-01/RF-45 apron top +0.064, RF-30 base 0.07 and RF-14 ruled 1.80 h accepted. Zero runner P1/P2. |
| style | 2 / 2 | Sheet form language right; every tile has 3 flat fill bands and clean ordered hatch on the dark band only; zero dirty helpers; UV anisotropy median 1.000, max 1.704 (<= 2.0; faces >= 0.5 m2 max 1.001). |
| paint | 2 / 2 | One 1024 sRGB atlas, byte-identical to the embedded PNG; PIL L min 59 / max 255 / mean 108.32 (0 px < 44); 73/73 tiles >= 3 non-ink fill tones >= 8 L apart; Store_Body L 255/247/236; threshold L 251/240/225; glass flat art has 5-9 L levels and no hatch; OPEN board blank; no off-list emblem; G9 2-band. |
| form | 2 / 2 | Reads as Redrock Fuel at 390 x 844 day and night; four finished sides; E1-close/E2 readable; E5 four buildings in frame day + night with 0 overlap; W4 tile reads as clapboard on the phone shots (16.2). |
| **total** | **9 / 10** | **PASS** |

| Region | Score |
|---|---:|
| roof | **9 / 10** |
| doors | **10 / 10** |
| walls | **9 / 10** |
| ground | **9 / 10** |

### 16.2 Runner claims — own measurements and rulings

**1. W4 `Store_Body` 3 fill tones — VERIFIED; reads as clapboard at phone scale, no new P1.** Rect (100,394)-(212,458), 112 x 64 = 7,168 px: L **255** `[255,255,255]` 4,144 px (57.8 %), L **247** `[252,246,240]` 1,120 px (15.6 %), L **236** `[245,236,216]` 1,844 px (25.7 %), ink L **59** `[69,57,47]` 60 px (0.8 %). Tile mean 247.2; 7 lap grooves kept. The runner's table matches my read exactly. The 8x tile alone is high-key (one pale field with 7 lap lines and a darker lower band), but on the committed phone shots it does not read flat or washed out: `day_left` and `day_back` read cream clapboard with clear horizontal laps and tonal steps; `day_right` (east, shaded) reads grey-green lap lines; `night_right` reads pale blue lap lines; `day_street` storefront reads lap lines in shade. **W4 closed, no new P1.** P3: the light band sits at the 255 ceiling with only 8 L to mid and 11 L to dark; if a future polish pass wants headroom, use about L 242-248 / 226-234 / 208-216 and recheck the east wall, but this is not required now.

**2. Checker tightening — VERIFIED on code and on both GLBs.** `fill_tones` loops all 73 rects in `layout.tile_rects()`, drops L < 70 (ink and anything darker), drops values below `max(4, int(0.01 * tile px))`, merges values < 8 L apart, and requires >= 3 bands. RF-18 uses `Store_Body` tones plus `bb(Store_Body).y1 > 3.0`; RF-42 requires all 73 tiles ok and atlas PIL L min >= 44 / mean 95-115; no hard-coded `True`; RF-24/RF-43 are N/A. I ran the **new checker** on the **old `37747979` GLB/PNG** (new scripts/README): exit 1, **71/73**, FAIL `Store_Body` (L 236 2,864 px, L 255 4,144 px, ink 160 px) and `Store_Door_Threshold` (L 229 2,242 px, L 255 2,352 px, ink 110 px); **RF-18 FAIL, RF-42 FAIL**. I ran it on the new `8b2862c2` build: **73/73**, RF-18/RF-42 PASS, ledger **39 PASS / 4 FAIL / 2 N/A** (RF-01/10/30/45 accepted P3), exit 1; the generated log matches committed `rf_ledger_check.log` except the file-path line. Caveat: the old commit's own checker on the old GLB still passes, because the old checker had no fill-tone test; the 71/73 failure is real only when the new checker is run against the old GLB.

**3. Spec / README text — MATCHES the checker in substance.** `models/specs/redrock-fuel.md` line 159 and the README redrock paragraph (lines 1913/1918) state the enforced rule: fill pixels only, ink L ~59 excluded, fills L >= 70, bands >= 8 L apart, band >= max(4, 1 % tile px), 73/73, `Store_Body` L 255/247/236; no redrock text still offers plain "3 value bands per tile" as the only test. `models/README.md` line 159 itself is the vehicle table (`bike`), not this rule. P3 precision nits: the code floors the 1 % threshold with `int()` (71 px on the 7,168 px tile, not 71.68; 30 px on a 3,072 px tile, not 30.72); the checker counts distinct L levels, not band flatness, hue, hatch or dirty helpers; `make_spec.py` still writes "clean 3-band paint" (now true).

**4. New build numbers — all verified except "365 objects".** GLB **667,352 B**, sha256 `a3a7c00d08a7e530bf8e420b1ca83ee0b487a57c92cbd0cc2b46614c109f5f71`; blend **203,457 B**; atlas **16,971 B**, sha256 `f4ba3e59286d4e92409c752e8ef38170c0ec79a2836fb2558f7dc653327a3bbe`; embedded PNG byte-identical (16,971 B, same sha); PIL L min **59** / max **255** / mean **108.315** (108.32), 0 px < 44; paint **4,282** + ink **4,282** = **8,564** tris; **2** materials (`ink`, `mat_redrock-fuel`), **2** draw calls (2 mesh nodes, 1 primitive each); `COLOR_0` all **1,1,1,1**; ink max disp **0.0350 m** (build log); **73** parts (root extras). Nodes/objects: GLB has **93 nodes** (root + 2 meshes + 90 empties) and the blend has **165 objects**; no artifact shows **365 objects** — the claim is unsupported (likely a typo for 165), P3, no model impact. Geometry is unchanged from `37747979`: `part_aabbs` identical, GLB JSON differs only in `bufferViews`/`buffers` (image length), and only bufferView 9 (the atlas image) differs in bytes. G9 night roof rect [136,427,305,461], PIL L median **44.0**, **95.6 % > 18**, p10 26, p90 66 — runner matches.

**5. Ruled arms — re-measured on the committed PNGs (max-channel definition).** Day E1-close door rect [56,298,334,638], 94,520 px: median RGB **35/36/27**, **84.4 % > 18**, **1.8 % <= 10** (runner 84.4 / 1.8 matches). Day E2 east wall rect [122,382,268,480], 14,308 px: **42/43/40**, **94.2 % > 18**, 3.0 % <= 10 (runner 94.2 matches). Night E1-close door rect [55,298,335,639], 95,480 px: **95/97/101**, **99.1 % > 18**, 0.7 % <= 10 (runner 99.1 matches). Night E2 east wall: **106/118/124**, **98.0 % > 18**, 1.6 % <= 10 (runner 98.0 matches). Extra own read: day E2 west wall 183/155/120, 100.0 % > 18, 0.0 % <= 10; night E2 west wall 42/53/65, 99.4 % > 18, 0.2 % <= 10.

**6. `Store_Door_Threshold` repaint — VERIFIED, no hurt.** Tile rect (855,417)-(967,459), 112 x 42: L **251** `[255,251,242]` 784 px, L **240** `[248,239,222]` 1,568 px, L **225** `[234,224,206]` 2,242 px, ink L 59 110 px; mean 230.5; bands 11/15 L apart. Only two tiles changed from `37747979` (pixel diff: `Store_Body` 2,688 px, `Store_Door_Threshold` 4,594 px); geometry binary identical. Entry readability is unchanged (day 84.4 / 1.8 vs 84.5 / 1.8; night 99.1 / 0.7 vs 99.1 / 0.6); the P2 tile gap is closed and doors score 10.

**7. Probe ROI half-pixel boundaries and the 2.3 % border read — reported rect is honest; the border read does not matter.** `_roi_stats` uses `int(round(float(q)))` on projected corners. The day E1-close corners sit on half-pixel edges; Python banker's rounding gives [56,298,334,638] (94,520 px) by day and [55,298,335,639] (95,480 px) for the same camera at night, and a rerun can snap either way. The committed rect is the script's own rounded rect, and the alternate snap is disclosed in the README; not a P1. On the committed day PNG the snapped [55,298,335,639] reads **84.2 % > 18** and **2.1 % <= 10** by max-channel (2.55 % by PIL L); the runner's 2.3 % is not reproducible from committed bytes (it would need the rerun PNG), but the magnitude is the same ~2 %. The extra <= 10 pixels are the two border columns of ink/edge, not door surface; > 18 stays 84.2 % and the bar has no <= 10 threshold. **Ruling: honest rect, border read immaterial.** P3: snap outward consistently (floor x0/y0, ceil x1/y1) or log the fractional rect; README's "gate ... <= 10 no worse than 1.8 %" is a runner-authored self-gate, not a bar gate — restate the measured 1.8-2.3 % range.

**8. Line-up / width ruling — unchanged.** `lineup.html` and `shoot_lineup.log` are byte-identical to `37747979`; the four PNGs were retaken because the redrock paint changed, with the same boxes. Layout: redrock (0,0), fire-station (4,94), town-hall (-19,120), country-church (24.5,111). Day and night: redrock **250.0 x 98.0**, fire-station 101.8 x 71.5, town-hall 109.9 x 50.9, country-church 93.2 x 99.3 px; all 4 inside 390 x 844; 0 px2 overlap on all 6 pairs; errors 0. Width ruling stands: bar 5.3 + 8.2 standing clause + Q15 apply the 120 px gate to the **audit target only**; redrock 250.0 passes, companions 101.8 / 109.9 / 93.2 are allowed. All four at >= 120 px would need a new bar ruling first and cannot fit 390 px. No width P1.

### 16.3 Prior P1 closure and no regression

| Prior P1 | Status at `8b2862c2` | Own check |
|---|---|---|
| W3 OPEN-board emblem | **CLOSED** | `Pylon_Sign_Low` still blank cream 5 fill tones + rust border (L 98/132/175/222/253 + ink 59), no emblem/dark band; brand board and pump header keep the emblem. |
| W2 + D1 near-black surface | **CLOSED** | `COLOR_0` all (1,1,1,1); ruled-arm reads in 16.2.5; entry/east wall/west wall read day + night. |
| W1 Q14 intent | **CLOSED** | Q14 sentence in E6 line and both front_close SHOT lines; resolved params Ww 18.00 / Dw 16.00 / Lp -0.40 / Lw -1.00 / Lb 7.70; stale Ww 12 / Dw 7 hits 0. |
| E5 line-up | **CLOSED** | 4/4 in frame day + night, 0 overlap, redrock 250.0 >= 120, hard check exits 1; log/layout unchanged; width ruling 16.2.8. |
| Strict ledger | **CLOSED** | 39 PASS / 4 FAIL / 2 N/A; no hard-coded True; RF-18/RF-42 now per-tile fill-tone tests; 4 FAILs are accepted P3 RF-01/10/30/45. |
| W4 3-tone wall | **CLOSED** | 16.2.1; checker 73/73; threshold P2 closed (16.2.6). |

Regression checks: `precheck_layout.py` -> `PRECHECK_OK`; `check_model_spec.py models/specs/redrock-fuel.md` -> PASS 1/1; `verify_rebuild.py` -> 10 PASS / 0 FAIL / 4 optional WARN; `build/audit.log` -> 11/11 PASS; probe log -> 16 shots, errors 0, warnings [], fetched GLB sha = local; atlas embedded identical; only two tiles and the atlas image changed.

### 16.4 Hard gates and evidence (own read)

| Gate | Result | Measured |
|---|---|---|
| G1-G6 | PASS | 2 materials (`ink`, `mat_redrock-fuel`), 2 draws; 8,564 tris (4,282 + 4,282); ink 0.030 growth max 0.0350, 0 hull violations, culling on, roughness 1.0; paint 4,282 (3,000-5,500); GLB 667,352 B plain, 1 embedded image. |
| G7 | PASS | 73/73 tiles >= 3 non-ink fill tones >= 8 L apart; `Store_Body` L 255/247/236; threshold L 251/240/225; glass flat art no hatch; OPEN blank; no dirty helpers; no off-list emblem. |
| G8 | PASS | 1024 sRGB; PIL L min 59 (0 px < 44), max 255, mean 108.32 (100-110). |
| G9 | PASS | Roof tiles min 105, mean 149.4 / 148.0; night roof rect [136,427,305,461] median 44.0, 95.6 % > 18. |
| G10 | PASS | 0 letters/digits; no off-list emblem; OPEN board blank cream/rust; brand board + pump header emblem allowed; owner paint-lane text deferred (P2, not runner). |
| G11 | PASS | Bounds 24.00 x 16.00 x 7.80; front eave 3.10, back high edge 4.60, pylon top 7.80; origin centre, min y 0. |
| G12 | PASS | No terrain/road/weeds outside 24 x 16; hull min dim 0.064; gaps 0. |
| G13 | PASS | Four sides finished; E2 east wall readable day + night; QA views unaffected. |
| G14 | PASS | 28 old names as empties, 0 old meshes, 73 parts; manifest 667352 = GLB; README SHA/row match; probe fetched sha matches; warnings []. |
| G15 | PASS | RF-18 and RF-42 pass; 39/4/2 with the 4 owner-accepted P3 rows; all must-have rows at count/size/place. |
| E1 / E1-close | PASS | Arm exact; day/night readable (16.2.5); Q14 intent logged. |
| E2 | PASS | Arms exact; left/right/back day + night; east 94.2 / 98.0 % > 18; west 100.0 / 99.4 %; back frame log P3. |
| E3 | PASS | R3 45.70, camera g+10.42, look g+5.87; 37/37 rays clear; G9 rect passes. |
| E4 | PASS | 3/33 tree-blocked rays logged at 18.36 m; accepted under bar 5.1; QA 3/4 proof. |
| E5 | PASS | 4/4 in frame day + night, 0 overlap, redrock 250.0 px, hard check exits 1 on fail; width clause 16.2.8. |
| E6 | PASS | 16 shots; resolved params Ww 18 / Dw 16 / Lb 7.70; Q14 intent; errors 0; warnings []; modelSource `new:redrock-fuel`; fetched GLB sha = local. Night weather 0.05-0.07 (P3, unchanged). |

### 16.5 Sheet match and region tables

**Sheet match:** unchanged from 14.6/15.6 (massing, roof slopes, pumps/islands, window layout, no dumpster/fence/pickup/utility/interior/terrain; pylon stack; OPEN board blank). No new mismatch.

**Roof — 9 / 10.** Form/slope 2/2 (mono-pitch 3.10 -> 4.60, rise 1.50). Roof surfaces 2/2 (standing seams, G9 44.0 / 95.6 %). Crest 2/2 (2.60 x 0.60, y 5.20-5.80). Gutter/downspouts 2/2 (12.0 gutter, 2 x 0.09 downspouts with shoes). Soffit kit 1/2 (4 LEDs, fascia/soffit exact; P3 crest single hump, zero rear overhang). No P1.

**Doors — 10 / 10.** Leaves/handles 2/2 (2 x 0.90 x 2.20, mid-rail 0.95, 2 handles 0.30, gap 0). Step/threshold 2/2 (geometry 1.60 x 0.60 x 0.15 exact; tile now 3 fill tones L 251/240/225; readability unchanged). Glazing/frames 2/2 (head 2.60, frames proud 0.08, flat glass art). Entry evidence 2/2 (day 84.4 % > 18 / 1.8 % <= 10; night 99.1 % > 18 / 0.7 % <= 10; Q14 details read). Wainscot/glass tile 2/2 (door glass flat art; poster owner P2). No P1, no runner P2.

**Walls — 9 / 10.** Storefront 2/2 (7.70 wide, 2 display windows 1.90 x 1.80, sill 0.80 head 2.60, proud 0.08). Side/back windows 2/2 (east 2.20 x 1.70 3 panes; west 2 x 0.70 x 0.80; back 1.20 x 1.60 2x3). Cladding 1/2 (geometry/size exact; 0.80 wainscot 4 sides; `Store_Body` now 3 fill tones and reads as clapboard on the phone shots; P3 the light band is at L 255 with only 8 L to mid -> headroom note 16.2.1). Fittings 2/2 (3 lanterns, gutter, 2 downspouts, accepted 6.70/7.70 depth). Wall evidence/sign art 2/2 (E2 day 94.2 % > 18, 3.0 % <= 10; night 98.0 % > 18, 1.6 % <= 10; OPEN blank; brand/pump emblem allowed; owner paint-lane text blank). No P1.

**Ground — 9 / 10.** Apron/contact 2/2 (24.00 x 16.00 x 0.064, min y 0, 0 floating, 0 below, hull min 0.064). Islands/pumps/hoses/bollards 2/2 (2 islands, 2 pumps, 4 hoses + 4 nozzles, 4 yellow bollards; positions exact). Pylon geometry 2/2 (top 7.80, 3-board stack 2.60/2.00/1.15, pole 0.16, base 0.07 accepted, double-sided). Clean footprint 2/2 (no dumpster/fence/pickup/utility/weeds/FillCaps/Sandbags; 73 parts). Polish 1/2 (P3 hoses straight vertical dia 0.07 no loop; pylon z -6.60 vs ledger -6.8). No P1.

### 16.6 Must-fix list (region order roof, doors, walls, ground)

| # | Region | ID | Problem, measured | Target | Source | File to fix |
|---|---|---|---|---|---|---|
| 1 | **Roof** | none | No P1. Crest single-hump and zero rear overhang are P3. | - | - | - |
| 2 | **Doors** | none | No P1; threshold P2 tile closed (3 tones L 251/240/225). | - | - | - |
| 3 | **Walls** | none | No P1; W4 closed (`Store_Body` 3 fill tones; reads clapboard on phone shots). P3 light-band headroom at L 255. | - | - | - |
| 4 | **Ground** | none | No P1; P3 hoses and pylon z. | - | - | - |

**P1 list: empty. Runner P2 list: empty.** P3 notes only: (a) `Store_Body` light band at L 255, 8 L to mid — optional future ramp L 242-248 / 226-234 / 208-216; (b) ROI rounding at half-pixel edges — snap outward or log fractional rect; README self-gate <= 1.8 % reword to measured range; (c) README/spec `Store_Body` y 0..4.47 vs GLB 4.53; (d) E2 back SHOT frame 28.86 m (anchor) vs 24.05 m (wall); (e) "365 objects" unsupported (actual 165 blend objects / 93 GLB nodes); (f) checker 1 % floor and L-level-only test noted in 16.2.2/16.2.3; (g) night weather 0.05-0.07; (h) owner paint-lane lettering/wordmark/poster/ICE/plaque remains deferred P2 (owner lane).

### 16.7 Checks run and not run

- **Run:** parsed fresh `8b2862c2` GLB/atlas/blend (bytes, sha256, PIL L, embedded image, nodes/parts, tris, materials, `COLOR_0`, bufferView diff vs `37747979`); measured `Store_Body` and `Store_Door_Threshold` tile pixels; ran `precheck_layout.py` (PRECHECK_OK), `check_model_spec.py models/specs/redrock-fuel.md` (PASS 1/1), `verify_rebuild.py` (10 PASS / 0 FAIL / 4 WARN), `check_rf_ledger.py` on new GLB (73/73, 39/4/2) and the new checker on the old `37747979` GLB/PNG (71/73, RF-18/RF-42 FAIL); read `paint_atlas.py`, `check_rf_ledger.py`, `make_spec.py`, README/spec lines, `build.log`, `audit.log` (11/11), `probe-redrock-fuel.log`, `shoot_lineup.log`; pixel-measured ruled arms and G9 on the committed PNGs; viewed phone shots, line-up day/night and night roof; compared atlas old/new tile diff and GLB geometry.
- **Not run:** live Blender/`audit_live.py` (no Blender here; read `build/audit.log` 11/11), live Playwright probe/line-up (read the committed logs/PNGs; did not rerun the browser), any `npx`/web build. No model edit, no bar edit, no merge.

### 16.8 Skills used and where they changed findings

- **`gamedev-craft-audit`** — follow-up audit on the same path: marked each prior P1 closed/unchanged, checked new build evidence before scoring, and applied the bar's PASS rule. It kept W4 from failing on the runner's table alone (own tile + phone-shot read), held spec at 1 for the owner-accepted P3 row inside 2x tolerance, and produced PASS 9/10 with zero runner must-fix instead of an inflated 10.
- **`gamedev-craft-visual-readability`** — phone-scale day/night read and the user's "flat or washed out" test. It changed the W4 ruling: the tile is high-key but the sunlit/shaded/night phone shots read as clapboard, so no new P1; it also ruled the day E1-close half-pixel border read immaterial (84.2 % > 18 remains readable) and confirmed the ruled arms day/night.
- **`create-game-assets`** — atlas/tile contract and per-tile checks. It verified the exact three fill-tone counts on both changed tiles, the embedded atlas identity, the 73/73 checker result, and the old-vs-new tile diff; it also caught that the old commit's own checker passes on the old GLB (the 71/73 proof needs the new checker) and that the L 255 light band has only 8 L headroom (P3).

### 16.9 Decision log

| # | Decision | Reason |
|---|---|---|
| D1 | **PASS 9/10, zero runner must-fix; PR #337 can merge** | W4 closed, prior P1s closed, no new P1; gates 2, spec 1 (P3 only), style 2, paint 2, form 2 |
| D2 | W4 `Store_Body` closed; no new P1 | Exact 3 fill tones L 255/247/236 with 7 lap grooves; reads clapboard on day/night phone shots, not flat/washed out; L 255 headroom is P3; walls 9 |
| D3 | Checker tightening is real; old GLB fails 71/73 with new checker | Code read + run; old commit's own checker lacked the test, so proof uses the new checker on old GLB |
| D4 | Spec/README text matches checker in substance | Spec line 159 + README 1913/1918; P3 nits: 1 % floor, L-levels only, README line 159 is the bike table |
| D5 | New numbers match except "365 objects" | 73 parts, 93 GLB nodes, 165 blend objects; 365 unsupported (P3 claim note) |
| D6 | Threshold tile fixed, no hurt | L 251/240/225; only two tiles changed; geometry binary identical; entry readability unchanged; doors 10 |
| D7 | ROI rect honest; 2.3 % border read immaterial | int(round()) at half-pixel edges; snapped rect reads 84.2 % > 18 and 2.1 % <= 10 on committed bytes (runner 2.3 % needs rerun PNG); bar has no <= 10 gate |
| D8 | E5 width ruling stands; line-up unchanged | 120 px target-only under bar 5.3/8.2 + Q15; redrock 250.0 passes; companions allowed; log/layout byte-identical |
| D9 | Docs PR carries Sections 14-15 and appends 16 | Base `ecc4bc3a` stops at Section 13; PR #341 merged with no file change |
