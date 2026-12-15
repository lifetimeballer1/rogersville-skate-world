# Pulled-mass neighbour overlap audit — rebuild #4 GLB (2026-12-14)

Read-only measurement. GLB: `rogersville_skate_world.glb` (268,801,388 B,
mtime 2026-12-14 14:39, rebuild #4). No code changed; temp scripts only.

## TL;DR — premise vs measured

- **The storage interpenetrations are NOT in the rebuild #4 GLB as drawn
  masses.** Both storage footprints are skipped by the Tier1/Tier2 pano
  guard (`_pano_in_footprint`, downtown pano at scene (2279.6, -3041.1)
  within 12 m pad of their box faces: Mini Storage ex/ey = 0/5.4 m,
  North Lake = 0/9.4 m), so no storage mass exists in the GLB to
  interpenetrate. Inside the Mini Storage footprint polygon the only GLB
  components are the pulled 182/183 masses (+ their face overlays).
  A live-drive observation of pulled masses "inside" storage buildings
  therefore cannot come from this GLB's masses — it matches the
  *footprint-level* overlaps below (or another build) — and needs boss
  adjudication before rebuild #5.
- **The one real drawn interpenetration is pulled-vs-pulled:
  642669182 ∩ 642669183 = 34.1 m² plan** (GLB floor/ceiling/wall/roof
  components overlap in plan and in height). Nobody else's pull created
  a drawn overlap.
- Footprint-level, 182 and 183 sit **100 % inside** the Mini Storage
  footprint polygon and 949 sits 77 % inside the North Lake polygon at
  full pull — but all three already overlapped those polygons at
  **zero pull** (source footprints overlap each other; see §4). The pull
  did not create the storage overlaps; for 949 it reduced them
  (387 → 296 m²). If rebuild #5 un-skips storage drawing (as single
  67×57 m / ~108×99 m boxes), these become real engulfments that no
  pull cap can fix (allowable pull = 0 and still overlapping).
- 181 and 189: clean at both levels. No pulled id beyond the famous
  five exists in code (§5).

## Method

- Pulled OBBs recomputed with the extractor's replica machinery
  (`tools/extract_blender_buildings.py`: `_footprint_box_params`,
  `_sidewalk_pull`, `frontage_footprints`) on `data/world/buildings.json`
  + Co91 way 7783603 from `data/world/roads.json` (scene coords via
  `geo.utm_to_scene`). Matches builder intent (comments at
  `blender_scene.py:2116-2117`; extractor notes 189 ≈ 24.1 m, 182 ≈ 49.8 m).
- Footprint sweep: every other building footprint (2,555 records)
  within 60 m of a pulled centre (or polygon gap < ~5 m); plan overlap =
  Sutherland–Hodgman clip of neighbour polygon by pulled OBB (convex).
- GLB sweep: extractor `components()` over all non-name-excluded nodes
  (370,892 components examined), kept 744 with vertex-mean centre within
  90 m of a pulled centre; per-component convex XZ hull, area, Y span.
  Pulled masses are per-material primitives (floor plane h≈0, ceiling
  plane, wall strips, roof slopes), so "mass" = component group at the
  pulled centre; extents quoted floor-plane→highest component.
- Face distance = min distance from the polygon edge facing Co91 to the
  Co91 centreline (sampled). Smaller = in front from the road.
- Depth = excess pull past first contact along the pull ray (other mass
  at its final position), m. "Retreat" = shift back along −pull until
  plan overlap = 0.

## 1. Pull inventory (`blender_scene.py:2118`)

`PULL_TO_SIDEWALK_IDS = {642668949, 642669183, 642669181, 642669189, 642669182}`
— exactly these five, used at three sites (Tier1 `:2904`, Tier2 `:3402`,
downtown overlay `:10138-10142`, all calling `_sidewalk_pull` `:2121`).

| id | tier in GLB | box sx×sy (m) | pull off (m) | pulled centre (scene) | face dist (m) | drawn extent |
|---|---|---|---|---|---|---|
| 642668949 | Tier1 box (`Tier1_Rogersville_Buildings`) | 39.6×9.8 | 11.74 (−11.7,+0.9) | (2293.6, −3015.6) | 6.35 | y −19.5…−13.5 ≈ 6.0 m |
| 642669183 | Tier2 ranch (`Tier2_ranch_house_t0_b`) | 30.5×9.2 | 11.19 (+11.2,−0.8) | (2256.3, −3062.1) | 6.54 | y −20.2…−15.0 ≈ 5.2 m |
| 642669181 | Tier2 ranch (`Tier2_ranch_house_t0_b`) | 25.6×19.0 | 7.49 (+7.5,−0.1) | (2257.7, −3093.3) | 6.47 | y −17.6…−12.4 ≈ 5.2 m |
| 642669189 | Tier2 ranch (`Tier2_ranch_house_t-1`) | 31.8×18.1 | 24.14 (−24.1,+0.4) | (2300.6, −3063.4) | 6.09 | y −18.5…−13.3 ≈ 5.2 m |
| 642669182 | Tier2 ranch (`Tier2_ranch_house_t0_b`) | 38.5×4.4 | 49.77 (+49.8,−0.4) | (2270.1, −3050.3) | 5.70 | y −20.1…−14.9 ≈ 5.2 m |

Face target is 6.55 m from centreline; measured mins 5.70–6.54 m
(corner-to-polyline effect at the Co91 bend).

## 2. Footprint-level overlaps at full pull (plan, m²)

| pulled | neighbour | overlap @full | overlap @zero pull | % of pulled OBB | first-contact pull | retreat to clear |
|---|---|---|---|---|---|---|
| 642669183 | 727843895 Rogersville Mini Storage (3,595 m² poly) | 280.2 | 280.2 | 100 % | 0 (already inside) | 54.5 m |
| 642669182 | 727843895 Mini Storage | 169.2 | 169.2 | 100 % | 0 (already inside) | 55.0 m |
| 642669182 | 642669185 garages (317 m²) | 5.4 | 0 | 3 % | 8.0 m | 42.0 m* |
| 642669182 | 642669184 garages (295 m²) | 1.6 | 0 | 1 % | 9.7 m | 40.1 m* |
| 642668949 | 646455951 North Lake Storage (8,898 m² poly) | 296.3 | 386.9 | 77 % (100 % @0) | 0 (already inside) | 101.6 m* |
| 642669182 | 642669183 (pulled) | 34.1 | 0 | 20 % of 182 | 18.7 m | 31.1 m (excess pull) |
| 642669183 | 642669182 (pulled) | 34.1 | 0 | 12 % of 183 | 7.3 m | 3.9 m (excess pull) |
| 642669181 | nearest: Mini Storage poly (gap 6.6 m), 642669144 (gap 15.4 m) | 0 | 0 | — | none | — |
| 642669189 | nearest: Mini Storage poly (gap 11.5 m), 642669184 (gap 17.2 m) | 0 | 0 | — | none | — |

\* Retreat along −pull axis until the *polygons* separate; for the
storage pairs this is exiting the far side of a huge polygon, not a
usable cap (zero pull already overlaps).

## 3. GLB-drawn overlaps (rebuild #4)

| pair | drawn? | plan overlap | vertical (bbox) volume | in front from road |
|---|---|---|---|---|
| 642669182 ∩ 642669183 | **yes — both Tier2 ranch in `Tier2_ranch_house_t0_b`** | **34.1 m²** (floor & ceiling planes 34.10; wall/roof components 21.6 + 13.8–20.6 m² pieces) | extents overlap 5.1 m → ≈174 m³ bbox (shell only in reality) | 182 face 5.70 m vs 183 face 6.54 m → **182 in front by ~0.8 m**; heights equal (5.2 m). Overlap zone x 2267.8–2271.8, y −3056…−3068: 183's NE corner buried in 182's slab, incl. 183's storefront overlay face (overlay follows the pull, `blender_scene.py:10138`) |
| 642669183 / 182 vs 727843895 | **no mass drawn** (pano-skip) | 0 in GLB | 0 | hypothetical: Mini face 5.33 m would be in front of 182 (5.70) and 183 (6.54) and engulf both |
| 642669182 vs 642669185 / 642669184 | **no mass drawn** (both pano-skip: ex/ey ≈ 11/2.5 m and 11/4.6 m < 12 m pad) | 0 in GLB | 0 | footprint faces 11.05/11.04 m → 182 in front by ~5.3 m |
| 642668949 vs 646455951 | **no mass drawn** (pano-skip) | 0 in GLB | 0 | hypothetical: 949 face 6.35 m in front of North Lake face 8.42 m by ~2.1 m; drawn North Lake units east of 949 (947/948 boxes at (2323,−2986)/(2339,−3017)) do not touch it (footprint gap to 947 = 6.9 m, GLB overlap 0) |
| 642669181, 642669189 vs anything | drawn, own mass only | 0 | 0 | nearest drawn masses ≫10 m away |

Excluded by design: `Downtown_Details` face-overlay boxes mounted on
pulled faces (centred +0.07…0.17 m outside the face, plan intrusion
0.6–4.3 m² per fragment, height < 0.4 m) — face dressing, not masses.

## 4. Root cause

- `_sidewalk_pull` (`blender_scene.py:2121-2154`) computes
  `off = max(0, face_dist_to_Co91 − 6.55)` from the distance to the
  **face centre only**, along the building-local face normal. No
  neighbour footprint, box, or sweep test of any kind; `off` is
  unbounded (49.77 m for 182). The only guard in the pull path is the
  target line itself.
- All three callers apply the result unconditionally, immediately:
  Tier1 `:2904-2906`, Tier2 `:3402-3404`, overlay `:10138-10142`
  (cx/cy += dx/dy). The comment at `:2116-2117` quantifies the gaps
  (12.0 / 11.5 / 7.8 / 24.4 / 50.1 m) but no clearance check was built.
  (The general ">11 m from building footprint" placement guards in
  AGENTS.md cover props/trees passes, not this path.)
- The extractor replica (`tools/extract_blender_buildings.py:348,394`)
  mirrors the pull for collision seeds, also without neighbour checks;
  its swallow-guard only clips hull points to the pulled box.
- Pre-existing source overlap: 182/183/949 footprints lie inside the
  Mini/North Lake storage polygons *in the source data* (storage ways
  727843895/646455951 are 2026-07-17 edits outlining whole complexes;
  the garages are 2018–2020 records). Zero-pull overlaps (§2) prove the
  pull did not create the storage pairs. The storage polygons are
  site-scale outlines, not single masses — drawing each as one box
  (67×57 m / 108×99 m OBB) would engulf the garages regardless of pulls.
  The pano-skip currently hides them entirely from the GLB.

## 5. Beyond the famous five

`PULL_TO_SIDEWALK_IDS` contains exactly the five ids above (grep over
`src/` = definition + 3 call sites + overlay sign table `:10073`).
No other Tier1/Tier2 mass is pulled by `_sidewalk_pull` anywhere.
Created-by-pull overlaps beyond the five: **none**. The only
drawn overlap the pull created is 182∩183 (both inside the set).

## 6. Guard recommendation (ranked by visual impact)

**R1 — neighbour-aware cap in the shared helper (recommended).**
After `_sidewalk_pull`, binary-search the largest pull fraction
s ∈ [0,1] whose OBB clears every *drawn* neighbour mass (final
positions: pulled neighbours at pulled centres, others at OSM boxes)
by ≥ 0.3 m; apply at all three call sites via one wrapped helper so
mass and overlay stay in sync. Per-site results (first-contact =
touching; subtract 0.3 m clearance):

| site | keep full pull? | cap (touching) | cap (−0.3 m) | visual cost |
|---|---|---|---|---|
| 642669182 | yes, 49.77 m | — (wins) | — | none — slab stays on sidewalk line |
| 642669183 | **capped** | 7.28 m of 11.19 m | **≈ 7.0 m** | face retreats 3.9 m → ~10.5 m from centreline instead of 6.55; still reads as downtown row; removes the 34.1 m² interpenetration and un-buries its storefront |
| 642668949 | yes, 11.74 m | — | — | none (no drawn neighbour; gap to drawn 947 = 6.9 m) |
| 642669181 | yes, 7.49 m | — | — | none |
| 642669189 | yes, 24.14 m | — | — | none |

Order matters: exactly one of 182/183 can keep full pull (the other's
first-contact is measured against it at full pull). Priority to 182
(the 49.8 m pull; capping it instead strands it at 18.7 m pull,
face ~38 m from centreline, mid-lot). Implement priority explicitly
(e.g. evaluate caps against final positions with 182 fixed first, or
cap 183 by table) rather than relying on OSM loop order.

**R2 — hard per-site cap table only** (if the generic guard is too
risky for rebuild #5): `CAP = {642669183: 7.0}` applied after
`_sidewalk_pull` at the same three sites; rest unchanged. Same visual
result, zero generality.

**R3 — do not cap against raw footprints.** Against storage/184/185
polygons the allowable pull is 0 *and still overlapping* (§2) — a
footprint guard would zero 182/183/949 and leave the overlaps in
place (949's would worsen: 296 → 387 m²). Storage drawing needs its
own decision (segment into unit rows vs keep pano-skip) *before* any
footprint-based guard can be meaningful; flagged here, not solved.

## Limits

- Plan overlaps are polygon-clip areas of OBBs/hulls, not triangle
  booleans; "volume" is bbox-intersection (plan × vertical overlap),
  an upper bound for hollow shells.
- GLB components are per-material primitives; mass extents are
  floor-plane→highest-component spans (182/183/181/189 ≈ 5.2 m,
  949 ≈ 6.0 m). Wall strips are thin components below the area
  filters and were not used as masses.
- Face distances sampled to the Co91 polyline (±~0.3 m at bends);
  rankings (≥0.8 m gaps) are robust to that.
- Pano-skip replica checked the downtown pano only; the other six
  keep-out points are hundreds of metres away and cannot affect
  these footprints.
- Reproduction: extractor replica functions + convex clip over
  `data/world/*.json`; GLB components via
  `tools/extract_blender_buildings.py:components/classify` machinery
  (same path as `scripts/audit_map_completeness.py:collect_components`).
