# FLOAT_ROAD_AUDIT — floating buildings & road-vs-terrain-grid sink

Phase-1 measurement, 2026-12-12. Inputs: `rogersville_skate_world.glb` (repo
root), `web/ground.bin` + `web/ground.json` (minx −712, miny −3512, step 3.0,
1542×1808, int16 cm, row-major [y][x], cell centres min+(i+0.5)·step).
Scene frame: x = gltf x, y = −gltf z, up = gltf y. Terrain = bilinear sample
of the grid (NaN if outside or any corner sentinel −32768), same sampler as
`tools/bake_blender_ground.py`.

## Headline

| Defect | Result |
|---|---|
| Buildings floating, gap_low > 0.3 m | **35.5 %** (541/1526) |
| Buildings floating, gap_low > 1 m | **5.6 %** (86/1526) |
| Buildings floating, gap_low > 2 m | **0.6 %** (9/1526) |
| Buildings sunk, sink > 0.5 m | **26.8 %** (409/1526) |
| Road surface above terrain grid, delta > 0.5 m | **17.4 %** of horizontal road triangles (11,731/67,533); 20.6 % on literal all-triangles |
| Worst road delta (non-bridge) | **+4.76 m** at scene (60.8, −1598.5), `Roads_Tier2_Batch_2` |

## Task 1 — buildings

Definitions per spec: `base_z` = min gltf-y vertex of the (building) component;
footprint = XZ convex hull; terrain sampled at hull corners + centre + edge
midpoints (scene y = −gltf z); `gap_low = base_z − min(terrain)`,
`sink = max(terrain) − base_z`. Filters = extract script's: name regex
(tree/bush/…/road/bridge/… excluded), hull area 12–3000 m², height span
2.2–25 m. Median gap_low 0.19 m, median sink 0.35 m (footprints on slopes
score both at once).

**Method correction (important).** Run verbatim, `extract_blender_buildings.py`'s
per-index components are *not* buildings: GLB vertices are split per face, so
each component is a single quad (floor/wall/roof plane). Literal result:
2070 included / 2069 usable, median gap 3.68 m, **100 % >0.3 m, 100 % >1 m,
100 % >2 m, 0 % sunk** — e.g. the house at (2524, −2612) splits into floor
(y −13.09), walls and roof planes (base y −9.59 = wall top, 3.5 m above
terrain). That measures roof planes, not floaters. Headline above therefore
uses building-level islands: vertices welded at 2 mm within a node (across
primitives), union-find over triangles, then islands in the same node whose
XZ hulls overlap (SAT, touching counts) merged into one building — this joins
box + gable-roof + foundation parts, whose verts don't coincide (roof
overhangs 0.2 m per side in `_add_oriented_building`). 2653 groups examined,
1527 passed filters, 1526 usable (1 excluded: `Tier2_metal_barn` at
(2638.9, −3495.0), 1 of 9 samples outside the grid).

### Gap > 1 m by source group (building-level)

| Group | n | >0.3 m | >1 m | >2 m | sunk >0.5 m |
|---|---|---|---|---|---|
| Tier1 | 780 | 36.2 % (282) | 4.0 % (31) | 0.3 % (2) | 24.2 % |
| Tier2_kenney | 315 | 21.3 % (67) | 1.3 % (4) | 0.0 % (0) | 11.7 % |
| Tier2_other | 254 | 47.2 % (120) | 10.6 % (27) | 0.8 % (2) | 29.9 % |
| Details | 169 | 39.1 % (66) | 10.7 % (18) | 2.4 % (4) | 63.3 % |
| other | 8 | 75.0 % (6) | 75.0 % (6) | 12.5 % (1) | 0.0 % |

Groups are name-based and mutually exclusive (kenney ⊂ Tier2 names;
Tier2 combined: 5.4 % >1 m, 31/569). Kenney imported houses sit best;
procedural Tier2_other (barns/ranch) and Details lots float/sink most.
The 8 "other" are mostly `LotWheeler_Myrtle_*` shrubs passing the filter.

### 10 worst floaters (building-level)

| # | Source mesh | Centre (scene x, y) | gap_low | base_z | Terrain range | sink | area / h |
|---|---|---|---|---|---|---|---|
| 1 | NECorrProps_Details | (1940.5, 194.4) | 8.82 m | 20.87 | 12.05…14.42 | −6.45 | 46 m² / 2.6 m |
| 2 | Tier1_Rogersville_Buildings | (1372.0, 1627.1) | 4.11 m | 2.13 | −1.98…3.14 | 1.01 | 287 m² / 6.1 m |
| 3 | Downtown_Details | (2304.6, −1140.6) | 3.99 m | 7.07 | 3.09…3.91 | −3.17 | 282 m² / 2.9 m |
| 4 | Tier1_Rogersville_Buildings | (1270.6, 1420.6) | 2.93 m | 1.13 | −1.80…1.03 | −0.10 | 340 m² / 6.1 m |
| 5 | LotDetail_Details | (18.2, 861.1) | 2.56 m | −5.39 | −7.96…−4.40 | 0.99 | 130 m² / 5.2 m |
| 6 | Tier2_metal_barn | (200.1, −2183.0) | 2.10 m | −14.78 | −16.88…−13.66 | 1.12 | 374 m² / 7.8 m |
| 7 | LotWheeler_Myrtle_0_0 | (2278.0, −2520.0) | 2.10 m | −9.58 | −11.68…−11.25 | −1.66 | 13 m² / 3.0 m |
| 8 | SWWestProps_Details | (61.6, −1821.8) | 2.08 m | −22.36 | −24.44…−21.91 | 0.45 | 143 m² / 5.5 m |
| 9 | Tier2_metal_barn | (2067.4, 1476.8) | 2.07 m | 6.85 | 4.78…7.82 | 0.97 | 466 m² / 7.8 m |
| 10 | LotTlRem_Details | (−41.2, −543.1) | 1.99 m | 1.04 | −0.95…2.94 | 1.90 | 808 m² / 6.0 m |

Caveats: #1 is a 1×152 m thin strip (hull area 46 m²) — likely a fence/rail
prop passing the filter, not a building; #7 is a myrtle shrub. Both kept in
counts (removing them: >1 m becomes 84/1524 = 5.5 %). #3 (h 2.9 m) may be a
roof/canopy island whose walls live in another node — verify before fixing.
Worst sink overall (not in table): 10.61 m, LotTlRem_Details at (17.6, 703.9),
a 48 m strip whose base is flat at −13.07 while terrain rises to −2.45.

## Task 2 — roads vs terrain grid

`delta = road_z(centroid) − terrain_bilinear(centroid scene xy)`; road_z at a
centroid = mean vertex y (barycentric). Nodes matched by prefix:
Roads_Tier1_Core, Roads_Tier2_Batch_0..3, Bridges_Network,
US72TailsRoads_Details, LeeMidRoads_Details. All 95,540 road + 952 bridge
triangle centroids had finite terrain. "Horizontal" = |normal_y| ≥ 0.5
(either winding; line-marking boxes in Details contribute top+bottom faces,
±0.03 m). Negative delta = terrain grid *above* the road (player floats).

| Set | n | p10 | median | p90 | >0.15 m | >0.5 m | >1 m |
|---|---|---|---|---|---|---|---|
| Roads, horizontal (primary) | 67,533 | −0.26 | **0.19** | **0.75** | 57.4 % | **17.4 %** | 6.5 % |
| Roads, all triangles (literal) | 95,540 | −0.30 | 0.21 | 0.83 | 61.0 % | 20.6 % | 7.3 % |
| Roads, horiz. excl. GalvSteel* | 63,005 | −0.29 | 0.18 | 0.65 | 55.8 % | 14.0 % | 5.5 % |
| Bridges_Network, horizontal | 408 | 1.23 | 2.30 | 4.58 | 99.5 % | 98.3 % | 95.8 % |
| Bridges_Network, all triangles | 952 | 1.11 | 2.11 | 4.37 | 99.2 % | 97.9 % | 92.3 % |
| Bridges deck only (Trim_Roads) | 136 | 0.86 | 1.51 | 4.11 | 98.5 % | 94.9 % | 87.5 % |

\* `Mat_US72Tails_GalvSteel` is guardrail steel in US72TailsRoads_Details
(horizontal faces median delta 0.70 m) — not drivable surface; excluded only
in that sensitivity row. Literal all-triangles includes skirts/arch sides.

### Per node, horizontal triangles only (excl. Bridges)

| Node | n | p10 | median | p90 | >0.15 m | >0.5 m | >1 m |
|---|---|---|---|---|---|---|---|
| Roads_Tier1_Core | 21,481 | −0.47 | 0.22 | 0.54 | 66.4 % | 11.4 % | 3.3 % |
| Roads_Tier2_Batch_0 | 15,738 | −0.14 | 0.14 | 0.63 | 48.7 % | 13.5 % | 5.6 % |
| Roads_Tier2_Batch_1 | 11,346 | −0.30 | 0.11 | 0.76 | 40.2 % | 15.5 % | 6.2 % |
| Roads_Tier2_Batch_2 | 1,981 | −0.56 | 0.09 | 0.38 | 24.4 % | 6.9 % | 2.7 % |
| Roads_Tier2_Batch_3 | 5,997 | −0.51 | 0.15 | 1.12 | 50.0 % | 20.6 % | 10.8 % |
| LeeMidRoads_Details | 3,232 | 0.13 | 0.27 | 0.86 | 84.7 % | 19.6 % | 7.7 % |
| US72TailsRoads_Details | 7,758 | 0.04 | 0.41 | 1.17 | 77.8 % | 43.9 % | 14.5 % |

### 8 worst road locations (identical under all/horizontal/all-minus-steel)

| # | Scene (x, y) | delta | Node |
|---|---|---|---|
| 1 | (60.8, −1598.5) | +4.76 m | Roads_Tier2_Batch_2 |
| 2 | (58.8, −1595.6) | +4.53 m | Roads_Tier2_Batch_2 |
| 3 | (57.3, −1593.6) | +4.31 m | Roads_Tier2_Batch_2 |
| 4 | (54.6, −1603.1) | +4.19 m | Roads_Tier2_Batch_2 |
| 5 | (53.2, −1601.0) | +3.98 m | Roads_Tier2_Batch_2 |
| 6 | (67.7, −1586.6) | +3.73 m | Roads_Tier2_Batch_2 |
| 7 | (69.9, −1589.3) | +3.65 m | Roads_Tier2_Batch_2 |
| 8 | (−517.6, −2417.2) | +3.63 m | Roads_Tier2_Batch_3 |

Items 1–7 are one cluster (~15 m across) — a single road segment where the
3 m terrain grid sits up to 4.8 m below the pavement. Bridges (separate, as
expected large): worst deck triangle +6.11 m at (−378.0, −1682.9); worst
horizontal bridge triangle +7.35 m at (−357.2, −1698.2) (arch material).

## Limits

3 m grid smoothing inflates both tails on curved/graded roads; building
hull corners can sample road pads/embankments outside the real footprint;
extract-script filters admit a few props/shrubs as "buildings" (flagged
above). No code or data changed; measurement scripts were run from temp.

## After rebuild

2026-12-12, same Task 1 building-level method (2 mm weld within a node,
union-find islands with hull ≥ 3 points, same-node XZ-hull SAT merge,
extract filters area 12–3000 m² / height 2.2–25 m) on the rebuilt GLB
(`_footprint_base_z` placement), but terrain sampled from an in-memory
terrain-only 3 m raster of `Terrain_Rogersville_5Mi` triangles only
(`bake_blender_ground.rasterize`, same rect, int16-cm conversion and
bilinear sampler) — deliberately not `web/ground.bin` v2, whose baked-in
roads would flatter the float numbers. Reproduction checks vs baseline:
2,651 merged groups examined (baseline 2,653), 1,527 passed filters,
1,526 usable (same single exclusion: `Tier2_metal_barn` at
(2638.9, −3495.0), 1 of 9 samples NaN), usable by group identical
(Tier1 780, Tier2_kenney 315, Tier2_other 254, Details 169, other 8).
Terrain-only raster coverage 99.94 % of cells.

| Metric | Before | After rebuild |
|---|---|---|
| gap_low > 0.3 m | 35.5 % (541/1526) | **3.3 % (51/1526)** |
| gap_low > 1 m | 5.6 % (86/1526) | **0.9 % (13/1526)** |
| gap_low > 2 m | 0.6 % (9/1526) | **0.4 % (6/1526)** |
| sunk > 0.5 m | 26.8 % (409/1526) | **67.9 % (1036/1526)** |
| Median gap_low / sink | 0.19 m / 0.35 m | −0.13 m / 0.66 m |

Float has essentially collapsed for real buildings (Tier1 >1 m: 1/780;
Tier2_kenney and Tier2_other: 0; Details: 6/169; the 8-building "other"
group still contributes 6 of the 13 >1 m cases, the `LotWheeler_Myrtle_*`
shrubs flagged above). The sink rise is the expected trade-off of
footprint-base placement: bases now sit at/near the low side of each
footprint, so `sink` ≈ terrain range across the footprint on slopes
(median 0.66 m) rather than being shared with `gap_low`. Worst sink is
unchanged at 10.61 m (the `LotTlRem_Details` strip at (17.6, 703.9)).

### 5 worst remaining floaters

| # | Source mesh | Centre (scene x, y) | gap_low | base_z | Terrain range | sink | area / h |
|---|---|---|---|---|---|---|---|
| 1 | NECorrProps_Details | (1940.4, 197.7) | 8.82 m | 20.87 | 12.05…14.42 | −6.45 | 46 m² / 2.6 m |
| 2 | Downtown_Details | (2304.6, −1142.4) | 3.44 m | 6.53 | 3.09…3.91 | −2.62 | 282 m² / 3.0 m |
| 3 | Downtown_Details | (2484.6, −2522.8) | 3.19 m | −9.24 | −12.43…−11.61 | −2.37 | 860 m² / 3.0 m |
| 4 | Tier1_Rogersville_Buildings | (1372.0, 1627.1) | 2.19 m | 0.21 | −1.98…3.14 | 2.94 | 287 m² / 6.1 m |
| 5 | LotWheeler_Myrtle_0_0 | (2278.0, −2520.0) | 2.10 m | −9.58 | −11.68…−11.25 | −1.66 | 13 m² / 3.0 m |

#1 (thin strip, likely a fence/rail prop) and #5 (myrtle shrub) are the
same unchanged non-buildings as baseline #1/#7. #4 improved from 4.11 m
but its footprint spans 5.12 m of terrain, so no single base_z can both
float <0.3 m at the low corner and not sink at the high one.

## After round-2 patch

2026-12-12, same Task 1 building-level method and in-memory terrain-only
raster as "After rebuild" above, on the current rebuilt GLB. Reproduction
checks vs round 1: 2,651 merged groups examined, 1,527 passed filters,
1,526 usable (same single exclusion: `Tier2_metal_barn` at
(2638.9, −3495.0), 1 of 9 samples NaN), usable by group identical
(Tier1 780, Tier2_kenney 315, Tier2_other 254, Details 169, other 8).
Terrain-only raster coverage 99.94 % of cells.

| Metric | Before | After round 1 | After round 2 |
|---|---|---|---|
| gap_low > 0.3 m | 35.5 % (541/1526) | 3.3 % (51/1526) | **3.3 % (50/1526)** |
| gap_low > 1 m | 5.6 % (86/1526) | 0.9 % (13/1526) | **0.8 % (12/1526)** |
| gap_low > 2 m | 0.6 % (9/1526) | 0.4 % (6/1526) | **0.3 % (5/1526)** |
| sunk > 0.5 m | 26.8 % (409/1526) | 67.9 % (1036/1526) | **68.0 % (1038/1526)** |
| Median gap_low / sink | 0.19 m / 0.35 m | −0.13 m / 0.66 m | −0.13 m / 0.66 m |

Round 2 moves exactly one component below the >1 m / >2 m thresholds
(Details >1 m: 6/169 → 5/169; Tier1, Tier2_kenney, Tier2_other and the
8-building "other" group are unchanged at 1, 0, 0 and 6 cases >1 m).
The 5 worst remaining floaters are byte-identical to round 1:

| # | Source mesh | Centre (scene x, y) | gap_low | base_z | Terrain range | sink | area / h |
|---|---|---|---|---|---|---|---|
| 1 | NECorrProps_Details | (1940.4, 197.7) | 8.82 m | 20.87 | 12.05…14.42 | −6.45 | 46 m² / 2.6 m |
| 2 | Downtown_Details | (2304.6, −1142.4) | 3.44 m | 6.53 | 3.09…3.91 | −2.62 | 282 m² / 3.0 m |
| 3 | Downtown_Details | (2484.6, −2522.8) | 3.19 m | −9.24 | −12.43…−11.61 | −2.37 | 860 m² / 3.0 m |
| 4 | Tier1_Rogersville_Buildings | (1372.0, 1627.1) | 2.19 m | 0.21 | −1.98…3.14 | 2.94 | 287 m² / 6.1 m |
| 5 | LotWheeler_Myrtle_0_0 | (2278.0, −2520.0) | 2.10 m | −9.58 | −11.68…−11.25 | −1.66 | 13 m² / 3.0 m |

NECorr spot check: the component at scene (1940.4, 197.7) is still
identifiable (`NECorrProps_Details`, merged centre (1940.43, 197.67))
and its gap_low is unchanged at **8.82 m** (base_z 20.87 vs terrain
12.05…14.42) — still the worst floater, still the thin strip flagged
since baseline. A neighbouring duplicate strip at (1956.4, 197.5) gaps
8.96 m but fails the height filter (1.9 m), so it is outside the counts.
