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
