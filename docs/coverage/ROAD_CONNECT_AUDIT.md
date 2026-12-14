# ROAD_CONNECT_AUDIT — centreline road/terrain/ground contact (baseline)

Phase-1 measurement only (no geometry/code changed). Generator:
`scripts/audit_road_connect.py` (deterministic rerun).
Inputs: plain GLB `rogersville_skate_world.glb` road/bridge/terrain node families parsed
directly; `web/ground.bin` + `web/ground.json`; OSM centrelines from
`data/rogersville_osm.json` via `geo.latlon_to_meters` (scene frame,
x = lon offset, y = lat offset; GLB scene frame x = gltf x, y = −gltf z,
z_up = gltf y). Terrain-mesh height = bake-style in-memory raster of
`Terrain_Rogersville_5Mi` at 6 m (`tools/bake_blender_ground.rasterize`
reused, barycentric per cell) + bilinear. Ribbon height = exact barycentric
point-in-triangle on horizontal (|normal_z| ≥ 0.5) road triangles at the
station, max-z among containing triangles; fallback = nearest triangle
centroid when its distance ≤ half carriageway width (geo.road_width_for_highway).
Stations: 1 m along every OSM road (463,998 stations, 803 ways).
Percentiles are numpy linear-interpolation percentiles of signed deltas
(road − reference). Deltas: road−terrain is labelled RT, road−ground.bin GB.

## Headline (THE baseline number set)

Contact-band, non-bridge stations with paired terrain + ground.bin samples:
n = 77,838 of 463,998 stations (16.8%). Exact barycentric
hits: 78,136; nearest-in-band approx hits: 26
(family of exact hits: {'details_roads': 1631, 'tier1': 27805, 'tier2': 48385}). Stations without a ribbon are almost all
outside the built road extent (OSM spans x [-5646, 17776] vs
built FOCUS_RECT x [-700, 3900]) — see coverage by class below.

| Delta | n | p10 | p50 | p90 | p95 | mean | >+0.10 m | <−0.10 m | |.|>0.10 m |
|---|---|---|---|---|---|---|---|---|---|
| RT road−terrain(6m mesh) | 77,838 | +0.106 | **+0.191** | +0.708 | **+1.213** | +0.338 | 97.4% | 0.0% | 97.4% |
| GB road−ground.bin | 77,838 | -0.003 | **+0.000** | +0.004 | **+0.053** | +0.008 | 2.7% | 0.5% | 3.2% |

Exact-hit-only sensitivity (excludes nearest-centroid approx stations):
RT n=77,821 p10=+0.106 p50=+0.191 p90=+0.709 p95=+1.214 mean=+0.338 >+0.10m=97.4% <-0.10m=0.0% |.|>0.10m=97.5%. GB n=77,821 p10=-0.003 p50=+0.000 p90=+0.004 p95=+0.053 mean=+0.008 >+0.10m=2.7% <-0.10m=0.5% |.|>0.10m=3.2%.

Worst non-bridge station by |RT|: (59.3, -1596.2) at
+4.54 m RT / +0.00 m GB —
unnamed (service).

## Per class (paired contact stations)

| Class | Stations | Ribbon hit | Exact % | Paired n | RT p50 | RT p95 | RT >+0.10 | GB p50 | GB p95 | GB >+0.10 |
|---|---|---|---|---|---|---|---|---|---|---|
| trunk | 27,748 | 23.9% | 99.9% | 6,622 | +0.213 | +1.343 | 99.9% | +0.001 | +0.083 | 3.2% |
| secondary | 27,634 | 20.5% | 100.0% | 5,657 | +0.143 | +0.485 | 98.7% | +0.000 | +0.004 | 0.5% |
| tertiary/residential | 324,945 | 15.3% | 100.0% | 49,675 | +0.193 | +1.051 | 98.5% | -0.000 | +0.004 | 0.7% |
| service | 83,671 | 19.0% | 100.0% | 15,884 | +0.207 | +1.916 | 92.6% | +0.001 | +0.199 | 9.7% |

Width by class follows `geo.road_width_for_highway` (trunk 12–14 m, secondary
8–9.5 m, tertiary/residential 6.2–7.2 m, service 4.5 m); it only gates the
nearest-triangle fallback, exact hits are in-band by construction (offset 0).

## Worst 20 stations by |road−terrain| (non-bridge)

| # | Scene (x, y) | RT (m) | GB (m) | Road | Highway | Ribbon family |
|---|---|---|---|---|---|---|
| 1 | 59.3, -1596.2 | +4.54 | +0.00 | id=808828450 | service | tier2 |
| 2 | 58.5, -1596.7 | +4.51 | -0.00 | id=808828450 | service | tier2 |
| 3 | 60.2, -1595.6 | +4.51 | +0.00 | id=808828450 | service | tier2 |
| 4 | 61.0, -1595.1 | +4.47 | +0.00 | id=808828450 | service | tier2 |
| 5 | 57.7, -1597.2 | +4.43 | -0.00 | id=808828450 | service | tier2 |
| 6 | 61.9, -1594.5 | +4.42 | +0.00 | id=808828450 | service | tier2 |
| 7 | 62.7, -1594.0 | +4.37 | +0.00 | id=808828450 | service | tier2 |
| 8 | 56.8, -1597.8 | +4.34 | -0.00 | id=808828450 | service | tier2 |
| 9 | 63.5, -1593.5 | +4.31 | +0.00 | id=808828450 | service | tier2 |
| 10 | 64.4, -1592.9 | +4.26 | -0.00 | id=808828450 | service | tier2 |
| 11 | 56.0, -1598.3 | +4.26 | -0.00 | id=808828450 | service | tier2 |
| 12 | 65.2, -1592.4 | +4.18 | -0.01 | id=808828450 | service | tier2 |
| 13 | 55.1, -1598.9 | +4.17 | -0.00 | id=808828450 | service | tier2 |
| 14 | 66.0, -1591.8 | +4.09 | -0.01 | id=808828450 | service | tier2 |
| 15 | 54.3, -1599.4 | +4.07 | -0.00 | id=808828450 | service | tier2 |
| 16 | 66.7, -1591.2 | +4.00 | -0.00 | id=808828450 | service | tier2 |
| 17 | 53.5, -1599.9 | +3.98 | -0.00 | id=808828450 | service | tier2 |
| 18 | 67.4, -1590.5 | +3.92 | -0.00 | id=808828450 | service | tier2 |
| 19 | 52.6, -1600.5 | +3.87 | +0.00 | id=808828450 | service | tier2 |
| 20 | 68.1, -1589.9 | +3.83 | +0.00 | id=808828450 | service | tier2 |

All 20 are one segment cluster (OSM way 808828450) — the same cluster as
FLOAT_ROAD_AUDIT items 1–7. Full worst-1000 subset: `data/road_connect_audit.csv`.

## Bridges (separate, excluded from headline)

Bridge stations = bridge-tagged ways or stations where a Bridges_Network deck
triangle contains the point at/above the road ribbon: 589.
With deck + terrain samples: RT n=589 p10=+0.650 p50=+1.385 p90=+4.994 p95=+5.573 mean=+2.002 >+0.10m=100.0% <-0.10m=0.0% |.|>0.10m=100.0%.
With deck + ground.bin samples: GB n=589 p10=-0.241 p50=-0.002 p90=+0.002 p95=+0.004 mean=-0.072 >+0.10m=0.3% <-0.10m=19.5% |.|>0.10m=19.9%.
(Decks are expected to sit metres above the terrain raster over water; the GB
column is the meaningful contact check for bridges because ground.bin v2
max-blends bridge ribbons in. GB <−0.10 m at 19.5% of
bridge stations means the baked grid sits above the deck there — bake
over-read at deck edges/approaches, so the player would float above the deck
at those spots despite the max-blend.)

## Junction inventory (OSM geometry, vertex coincidence < 0.5 m)

`data/world/roads.json` carries no node ids, so junctions are geometric
clusters of coincident vertices (< 0.5 m) over all 803 OSM ways.
A junction = cluster touched by ≥ 2 distinct ways; stubs count an interior
pass as 2 and a way end as 1.

| Metric | Count |
|---|---|
| Vertex clusters total | 12,936 |
| Junctions (≥2 ways) | 899 |
| …inside built FOCUS_RECT | 280 |
| Continuations (2 stubs) | 106 |
| Tee (3 stubs) | 725 |
| Cross (4 stubs) | 67 |
| Multi (>4 stubs) | 1 |
| Terminating way-ends at junctions | 1,178 |
| Tee junctions with a mouth inside the crossing carriageway | 725 |
| Side-road mouths inside crossing corridor (≤ half-width) | 1,178 |
| Mouths penetrating >1 m past crossing centreline (over-extended ends) | 0 |
| Junctions with ≥1 penetrating mouth | 0 |
| Tier-1 way-ends terminating at junctions (curb/sidewalk by tier rule) | 258 |
| Junctions touched by a terminating tier-1 way | 191 |
| Isolated single-way ends (leaf vertices) | 12,004 |

Mouth test (the specified approximation): a terminating way's end vertex
within the other way's half carriageway width of its centreline polyline.
Caveat: under <0.5 m vertex-coincidence clustering that test is nearly
tautological (the end vertex coincides with a vertex on the crossing
polyline), so the discriminating companion metric is penetration: the end
vertex projected along its own incoming direction past the closest point
on the crossing centreline. >1 m penetration = side centreline drawn past
the crossing centre (ribbon mouth over-extends across the crossing
carriageway). Tier-1 termination counts follow the build rule that tier-1
urban ribbons carry curb/sidewalk strips, so those strips are what crosses
each such mouth.

## Reconciliation with prior audits

**audit_road_terrain.py (production intent, 57 failure rows, all `pavement`)**
recomputes profiles with `smooth_road_profile` + lifts (+0.05/+0.08 m) and
samples pavement/shoulder/skirt offsets (±half-width, sidewalk, skirt bottom)
against the *rebuilt* adaptive terrain grid (exact triangle interpolation)
before anything is built. Its failure test is one-sided burial
(terrain − pavement > −0.03 m): by construction the grader lifts terrain
under roads, so near-zero findings say the *intent* is flush — it cannot see
shipped float, lateral profile mismatch between ribbon segments and terrain
nodes, or the baked web grid. Its worst filed margin is +0.130 m. This audit
instead measures the shipped plain GLB at centrelines, so disagreement in
sign/magnitude vs 57 near-zero intent findings is expected, not contradictory.

**FLOAT_ROAD_AUDIT (+0.19 m median)** sampled every *horizontal triangle
centroid* of the shipped GLB (pavement, sidewalks at +0.15 m, shoulder and
even guardrail steel in the Details nodes; 67,533 tris) against a 3 m
terrain-only raster/bilinear — i.e. the whole ribbon cross-section's height
above raw terrain, where the terrain grid sits in graded corridors but
adaptive quad interpolation between nodes sags below the smoothed ribbon
profile. Measured here at centrelines only (6 m raster, this audit's
non-bridge sampler also includes the *_Roads_Details ribbons FLOAT used,
2.1% of exact hits): RT p50 +0.191 m vs
FLOAT +0.19 m, p90 +0.708 m vs FLOAT +0.75 m — the medians agree
almost exactly (sidewalk +0.15 m contributions and shoulder/steel
contributions roughly cancel at the median), and the tails agree on *where*
(curved/graded segments where the coarse terrain mesh cuts the corner). At the
FLOAT worst point (60.8, -1598.5, +4.76 m centroid delta),
the nearest centreline station here is (59.3, -1596.2):
RT +4.54 m, GB +0.00 m — confirming the same defect
longitudinally at the carriageway centre, not just at off-centre triangles.

**Why road−ground.bin is a different question:** `web/ground.bin` v2 is
bake-blender_ground's element-wise MAX(terrain raster, road/bridge raster),
so GB ≈ 0 by construction wherever a road triangle covers the cell centre.
Non-zero GB tails here therefore measure bake-raster misses (cell centres no
road triangle covers, grade/curve interpolation between cell centres), not
terrain float. RT is the physical contact metric; GB is the player-height
metric the web game actually collides with.

**Reconciliation verdict:** the three audits measure three different surfaces
(intent grid, shipped ribbon cross-section, shipped centreline vs baked grid);
they agree on the defect locations and disagree on magnitude exactly as their
sampling definitions predict — no contradiction, and RT above is the baseline
to move in later phases.

## Packed vs plain equivalence

`assets/imported/rogersville_blender.glb` is EXT_meshopt_compression + tiled
(`_tNN` node suffixes). Triangle counts per family from JSON accessors:

| Family | Plain tris | Packed tris | |
|---|---|---|---|
| tier1 | 21,728 | 21,728 | match |
| tier2 | 41,720 | 41,720 | match |
| details_roads | 42,492 | 42,492 | match |
| bridges | 952 | 952 | match |
| terrain | 403,866 | 403,866 | match |

Identical family triangle counts ⇒ the plain GLB carries the same geometry
the packed file ships to Godot; parsing plain (uncompressed) is equivalent
and avoids a meshopt decoder. Vertex counts differ slightly from tiling
splits at tile seams.

## Limits

- Terrain height is the 6 m raster (task-specified bake reuse), not exact
  mesh barycentric: vertex-check vs raster bilinear p50 0.020 m,
  p95 0.141 m, max 0.497 m over 999 stride-sampled
  terrain vertices; raster cell coverage 99.84%. RT percentiles inherit
  this smoothing (FLOAT used 3 m).
- Centreline-only: cross-slope/shoulder/sidewalk contact is out of scope here
  (FLOAT covers the cross-section). Sampler guard: centroid self-test hits
  100.000% of 2000 sampled horizontal triangles (must be ~100%).
- Approx (nearest-centroid) stations are the dense-OSM-centreline vs
  simplified-ribbon-chord cases on curves/terrain breaks; the exact-only
  sensitivity row above bounds their effect on the headline.
- Built widths for rural/trunk pieces differ from geo widths used for the
  fallback band (audit_road_terrain uses 6.2/4.8 m rural, 17 m tier-1 trunk);
  exact-hit stations are unaffected.
- Junction mouths are the geometric approximation specified; grade-separated
  crossings sharing a cluster would count as mouths.
