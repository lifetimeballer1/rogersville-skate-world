# Residual ghost classification — the 66 rects (2026-12-14, read-only analysis)

Question: after the buildings.json widening (1,594 -> 2,427 records),
66 collision rects in `web/blender_buildings.json` still have no
exported footprint within 10m. For each: which GLB component(s)
source it, how big/tall, is there a building in the raw OSM snapshot
(`data/rogersville_osm.json`) at that spot (exported or not, inside
TERRAIN_RECT or not, or absent entirely), and is the rect a legit
collider, a plaza-pad-class misfire, or a fragment error?

## Audited versions (pinned — read this first)

- GLB: root `rogersville_skate_world.glb`, 268,801,388 bytes, mtime
  2026-12-14 14:39:34 (rebuild #4). Unchanged during this analysis.
- Rects: `web/blender_buildings.json` **as republished by boss from
  the fixed extractor** — 193,063 bytes, mtime 2026-12-14 14:54:25,
  SHA256 DCCBC39C7B7818BCE49E5B0ADFE0F13013ED7C9C409243094D87EB5BF28828B4,
  2,439 rects. This is *not* the 13:22 file (193,576 bytes) used in the
  Rebuild #4 audit section of `docs/coverage/MAP_COMPLETENESS_AUDIT.md`.
  The file was copied to a frozen snapshot at analysis start (hash
  verified identical to live) and re-verified unchanged at the end;
  all numbers below are for this version. (Ghost count is still 66
  on this file — same headline, independently re-derived below.)
- Footprints: `data/world/buildings.json`, 1,008,208 bytes, mtime
  13:56, 2,427 records (boss widening commit).
- Snapshot: `data/rogersville_osm.json`, 3,026,832 bytes, mtime
  12/10, 6,949 buildings (raw lat/lon rings).

## Method

- Ghosts recomputed with the audit script's own rule
  (`scripts/audit_map_completeness.py:audit_rects`, rect >10m from
  every buildings.json footprint): **66 ghosts** on the pinned rects.
- Source attribution: extractor machinery reused as-is
  (`tools/extract_blender_buildings.py:classify` with frontage zone
  boxes; AREA_MIN/MAX 12..3000 m2, HEIGHT_MIN/MAX 2.2..25 m,
  EXCLUDE_RE name filter) run on the #4 GLB, replicating main()'s
  rect generation (component hull -> scene rect, 3-6 pts, dedup).
  Result: 2,434 of 2,439 frozen rects match a component hull
  exactly, plus the 5 frontage-union rects (zone-overlap) = 2,439/2,439
  attributed. **All 66 ghosts are exact single-component matches**
  (no inference). Height = matched component world-Y span
  (extractor `height`); size = rect hull area + bbox dims.
- Snapshot nearest: all 6,949 snapshot buildings converted
  lat/lon -> UTM project -> scene (`geo.utm_project` +
  `geo.utm_to_scene`, the build pipeline's own path; validated
  bbox-identical to export polys for sampled ids 454893077,
  454894026, 494694590). Nearest = exact polygon-polygon distance
  (bbox-prefiltered brute force; actual distances reported, not
  capped at 10m). Terrain membership = vertex-average centroid in
  TERRAIN_RECT (-712..6100, -3512..4500) — build_buildings' own
  centroid measure.
- Adjacency groups: ghost rects with polygon distance <0.5m grouped
  (one mass split into several per-component rects).

## Classification summary

| class | rects | masses | meaning |
|---|---|---|---|
| A — snapshot-backed mass, absent from 2,427 export | 60 | 27 snapshot buildings | legit colliders; data-lane export gap |
| B — GLB-only authored structure, absent from snapshot | 4 | 2 structures | legit colliders |
| C — exported building, GLB mass offset (marginal) | 2 | 2 buildings | legit colliders; ghost by 0.3-0.5m over threshold |
| Plaza-pad-class (should not collide) | **0** | — | verified absent (see below) |
| Fragment error (provably mis-placed/mis-colliding) | **0** | — | none; per-face fragmentation is composition-wide, see note |

### Class A — in the snapshot, overlapping the mass, not exported (60 rects)

58 rects from `Tier2_kenney_g/h/m` (25 g + 19 h + 14 m) over 26
snapshot buildings, plus 2 `Tier2_metal_barn` rects = the single
`farm_auxiliary` building 651876304. Every A rect's nearest snapshot
polygon is **0.0-4.2m away** (overlapping or grazing) and **absent
from buildings.json** — the mass is real in both GLB and snapshot;
only the export dropped the footprint. These are the east/north
Tier2 tail masses (centroids mostly x 5440..6100), 2-5 rects per
house (adjacent face fragments tiling one mass). Terrain split by
vertex-average snapshot centroid: 56 rects (26 buildings incl. the
barn) **inside** TERRAIN_RECT; 4 rects (1 building, 652391372 at the
north edge, centroid y=4501, polygon straddling y=4500) just outside.

Export-gap scale (same centroid measure): snapshot buildings with
centroid inside TERRAIN_RECT = 2,401, of which only 2,284 are in the
2,427-record export — **117 inside-terrain snapshot buildings are
unexported**, and A's 26 inside-terrain partners are among them.
Note current `build_buildings` includes a building when
`in_corridor OR in_terrain(centroid)` (scope="terrain" for the
latter), so on a plain re-run over this snapshot the inside-terrain
ones would export; the widening evidently used a narrower rule or
source than full snapshot∩terrain. Mechanism not determined in this
read-only lane — flagged for the boss data lane, not the extractor.

### Class B — absent from the OSM snapshot entirely (4 rects)

- #2, #3 `Tier1_Skate_Plazas_And_Pads`, 242.9 m2 each, h=2.6, at
  (1110,-1095)/(-1081): the authored Rogersville UMC building
  (`_add_oriented_building(plaza_buf, 1110.0, -1088.0, ..., 18.0, 26.0,
  5.4, pitched=True)` in blender_scene, built into the plaza buffer
  on its pad at 51 Turner Lindsey Rd). The two rects are the two
  roof-slope quads (4 verts each, 2.6m rise) tiling the 18x26 plan.
  Nearest snapshot building 648215550 is 57.4m away — no footprint
  exists to export. Legit collider for a real authored building.
- #5, #6 `SWWestProps_Details`, 59.5 m2 each, h=2.2, at (60,-1822)/
  (60,-1818), 12.4x4.8m: the swwest_props stage NE house — builder
  docstring: "NE house (SV-only, no OSM footprint ... Tier1 renders
  nothing at ~(60,-1820))", authored from Street View evidence.
  Two roof quads of that house. Nearest snapshot polygon 127-130m
  away. Only 2 components in that node pass the extractor filters at
  all (both are these rects; signs/poles/mailbox correctly rejected).

### Class C — exported footprint exists, mass offset just over 10m (2 rects)

- #4 `LotUS72_Details`, 81.0 m2, h=2.3, (3764,-3073): roof/detail
  quad of house 646105424, distance **10.5m** (0.5m over threshold).
- #7 `Archetype_house_a.071`, 52.4 m2, h=3.65, (1040,-1764): quad of
  house 647450262 (the F4-rescale inside-extent miss from the #3/#4
  audits), distance **10.3m**. Ghost by detector margin only; the
  rect sits on the actual GLB house mass.

### Plaza-pad verification: none (expected), confirmed

`_add_plaza_pad` emits 0.14m-thick slabs; extractor HEIGHT_MIN=2.2m
rejects them. Census of the `Tier1_Skate_Plazas_And_Pads` node
components in the #4 GLB: 22 components with area >=12 m2 all have
height <2.2 (pads/slabs, rejected — zero rects), and exactly the 2
UMC roof quads pass. Minimum height among all 66 ghost components is
2.2m (the SWWest roof quads); no ghost is a flat pad. The F6
plaza-pad class does not exist in the current rects file.

### Fragmentation note (composition, not error)

Extractor rects are per-component face hulls (many are single
4-vertex quads). Globally, touching rect clusters (<0.5m) cover
2,088 of 2,439 rects in 785 clusters (Tier2_kenney alone: 1,322
rects, 311 all-kenney clusters). The ghost set follows the same
pattern (A houses split into 2-5 rects). Fragments tile the real
mass footprints — overlaps are redundant colliders, but no ghost
rect provably floats off-mass or covers empty ground (A: snapshot
dist <=4.2m; B: on authored masses; C: on offset masses).

## Largest 15 ghosts

| # | area m2 | centroid | size m | component | h m | nearest snapshot building | class |
|---|---|---|---|---|---|---|---|
| #0 | 1435.6 | (5762,3613) | 67.7x31.4 | Tier2_metal_barn | 3.0 | 651876304 farm_auxiliary d=0.0 notExp/inTerr | A |
| #1 | 1434.6 | (5765,3591) | 67.6x31.4 | Tier2_metal_barn | 3.0 | 651876304 farm_auxiliary d=0.0 notExp/inTerr | A |
| #2 | 242.9 | (1110,-1095) | 18.4x13.2 | Tier1_Skate_Plazas_And_Pads | 2.6 | 648215550 d=57.4 inExp/inTerr | B |
| #3 | 242.9 | (1110,-1081) | 18.4x13.2 | Tier1_Skate_Plazas_And_Pads | 2.6 | 648215550 d=57.4 inExp/inTerr | B |
| #4 | 81.0 | (3764,-3073) | 9.5x16.1 | LotUS72_Details | 2.3 | 646105424 d=10.5 inExp/inTerr | C |
| #5 | 59.5 | (60,-1822) | 12.4x4.8 | SWWestProps_Details | 2.2 | 863998620 d=130.3 inExp/inTerr | B |
| #6 | 59.5 | (60,-1818) | 12.4x4.8 | SWWestProps_Details | 2.2 | 647449110 d=126.7 inExp/inTerr | B |
| #7 | 52.4 | (1040,-1764) | 4.7x13.6 | Archetype_house_a.071 | 3.65 | 647450262 d=10.3 inExp/inTerr | C |
| #8 | 23.2 | (5902,1780) | 5.2x5.4 | Tier2_kenney_h | 2.92 | 650380865 d=2.1 notExp/inTerr | A |
| #9 | 22.5 | (5562,1400) | 6.8x6.6 | Tier2_kenney_h | 2.92 | 650380829 d=1.3 notExp/inTerr | A |
| #10 | 22.5 | (5565,1396) | 6.4x6.9 | Tier2_kenney_h | 2.92 | 650380829 d=0.9 notExp/inTerr | A |
| #11 | 21.9 | (6079,-3068) | 6.4x6.8 | Tier2_kenney_h | 2.92 | 646889291 d=0.4 notExp/inTerr | A |
| #12 | 21.3 | (6033,1363) | 4.6x5.4 | Tier2_kenney_h | 2.92 | 650380859 d=0.4 notExp/inTerr | A |
| #13 | 20.9 | (5717,236) | 4.5x5.2 | Tier2_kenney_h | 2.92 | 649591157 d=0.4 notExp/inTerr | A |
| #14 | 20.9 | (5910,1775) | 4.6x5.2 | Tier2_kenney_h | 2.8 | 650380865 d=2.3 notExp/inTerr | A |

## Ranked recommendation

1. **Leave as-is — all 66 rects stay.** Every ghost rect collides a
   real GLB mass: 60 snapshot-backed masses the export dropped (A),
   4 rects of 2 authored structures with no OSM footprint to export
   (B), 2 marginal-offset mass quads (C). Deleting any class creates
   run-through-visible-geometry. The correct fix for class A is
   data-lane, not extractor: export the 117 inside-terrain snapshot
   buildings currently missing from the 2,427 records (or at minimum
   A's 26 inside-terrain partners) — ghost count then falls
   66 -> 6 (B4 + C2 remain, correctly footprint-less or marginal).
   No extractor change proposed.
2. **Rejected tweaks (blast radius measured on the audited 2,439
   rects):**
   - Name-exclude `plaza|pad` in EXCLUDE_RE: blast = exactly **-2
     rects** (only the UMC roof quads match "Plaza"/"Pad" in the
     whole file) — would strip colliders from a real 18x26m
     building. Wrong.
   - Drop small fragments (area<25 & height<3.0): blast = **-1,327
     rects (54% of file)** — removes most Tier2 kenney scatter
     houses everywhere, not just ghosts. Wrong.
   - Raise HEIGHT_MIN 2.2 -> 2.5: blast = **-378 rects**; component
     "height" for these quads is tilted-face span (roof quads
     2.2-2.9m), not building height — arbitrary amputation. Wrong.
3. **Optional hygiene only (not a correctness fix):** generalize the
   frontage-union step to merge touching same-mass rects. Blast:
   785 touching clusters over 2,088 rects -> 2,439 shrinks by ~1,303
   rects (to ~1,136). Risks: chaining distinct adjacent masses via
   touching detail quads; convex hulls over-cover concave plans.
   Defer unless rect count/perf demands it; it changes no ghost
   verdict (fragments already tile their masses).

## Appendix — all 66 ghosts

Columns: # (area rank) | rect area m2 | centroid (scene) | bbox size
m | source component (T2_ = Tier2_) | component height m | nearest
snapshot building id + polygon distance (notExp = absent from the
2,427 export / inExp = exported; inTerr/outTerr = snapshot
vertex-average centroid inside/outside TERRAIN_RECT) | class.

| # | area | centroid | size | component | h | snapshot nearest | class |
|---|---|---|---|---|---|---|---|
| #0 | 1435.6 | (5762,3613) | 67.7x31.4 | T2_metal_barn | 3.0 | 651876304 d=0.0 notExp/inTerr | A |
| #1 | 1434.6 | (5765,3591) | 67.6x31.4 | T2_metal_barn | 3.0 | 651876304 d=0.0 notExp/inTerr | A |
| #2 | 242.9 | (1110,-1095) | 18.4x13.2 | Tier1_Skate_Plazas_And_Pads | 2.6 | 648215550 d=57.4 inExp/inTerr | B |
| #3 | 242.9 | (1110,-1081) | 18.4x13.2 | Tier1_Skate_Plazas_And_Pads | 2.6 | 648215550 d=57.4 inExp/inTerr | B |
| #4 | 81.0 | (3764,-3073) | 9.5x16.1 | LotUS72_Details | 2.3 | 646105424 d=10.5 inExp/inTerr | C |
| #5 | 59.5 | (60,-1822) | 12.4x4.8 | SWWestProps_Details | 2.2 | 863998620 d=130.3 inExp/inTerr | B |
| #6 | 59.5 | (60,-1818) | 12.4x4.8 | SWWestProps_Details | 2.2 | 647449110 d=126.7 inExp/inTerr | B |
| #7 | 52.4 | (1040,-1764) | 4.7x13.6 | Archetype_house_a.071 | 3.65 | 647450262 d=10.3 inExp/inTerr | C |
| #8 | 23.2 | (5902,1780) | 5.2x5.4 | T2_kenney_h | 2.92 | 650380865 d=2.1 notExp/inTerr | A |
| #9 | 22.5 | (5562,1400) | 6.8x6.6 | T2_kenney_h | 2.92 | 650380829 d=1.3 notExp/inTerr | A |
| #10 | 22.5 | (5565,1396) | 6.4x6.9 | T2_kenney_h | 2.92 | 650380829 d=0.9 notExp/inTerr | A |
| #11 | 21.9 | (6079,-3068) | 6.4x6.8 | T2_kenney_h | 2.92 | 646889291 d=0.4 notExp/inTerr | A |
| #12 | 21.3 | (6033,1363) | 4.6x5.4 | T2_kenney_h | 2.92 | 650380859 d=0.4 notExp/inTerr | A |
| #13 | 20.9 | (5717,236) | 4.5x5.2 | T2_kenney_h | 2.92 | 649591157 d=0.4 notExp/inTerr | A |
| #14 | 20.9 | (5910,1775) | 4.6x5.2 | T2_kenney_h | 2.8 | 650380865 d=2.3 notExp/inTerr | A |
| #15 | 20.8 | (6084,-3074) | 6.6x6.2 | T2_kenney_h | 2.8 | 646889291 d=0.6 notExp/inTerr | A |
| #16 | 20.7 | (5717,231) | 4.5x5.2 | T2_kenney_h | 2.92 | 649591157 d=0.4 notExp/inTerr | A |
| #17 | 20.5 | (5712,232) | 4.6x5.0 | T2_kenney_h | 2.8 | 649591157 d=0.6 notExp/inTerr | A |
| #18 | 20.3 | (5562,1400) | 6.3x6.4 | T2_kenney_h | 2.8 | 650380829 d=1.5 notExp/inTerr | A |
| #19 | 20.0 | (6088,-3071) | 6.3x6.3 | T2_kenney_h | 2.8 | 646889291 d=0.6 notExp/inTerr | A |
| #20 | 19.9 | (5906,141) | 5.0x4.2 | T2_kenney_g | 2.62 | 649229888 d=0.0 notExp/inTerr | A |
| #21 | 18.0 | (5901,145) | 5.0x3.9 | T2_kenney_g | 2.62 | 649229888 d=3.3 notExp/inTerr | A |
| #22 | 17.5 | (5900,142) | 4.8x3.9 | T2_kenney_g | 2.51 | 649229888 d=1.0 notExp/inTerr | A |
| #23 | 17.5 | (5905,149) | 4.8x3.9 | T2_kenney_g | 2.51 | 649229888 d=0.1 notExp/inTerr | A |
| #24 | 17.2 | (5905,142) | 4.8x3.9 | T2_kenney_g | 2.51 | 649229888 d=0.0 notExp/inTerr | A |
| #25 | 16.2 | (5931,437) | 5.1x3.8 | T2_kenney_h | 2.92 | 649591217 d=0.4 notExp/inTerr | A |
| #26 | 16.0 | (5909,407) | 4.1x4.2 | T2_kenney_g | 2.62 | 649591154 d=0.0 notExp/inTerr | A |
| #27 | 16.0 | (5813,1387) | 4.4x4.1 | T2_kenney_g | 2.62 | 650380838 d=2.5 notExp/inTerr | A |
| #28 | 15.8 | (5805,1391) | 4.4x4.0 | T2_kenney_g | 2.62 | 650380838 d=0.0 notExp/inTerr | A |
| #29 | 15.5 | (5932,440) | 4.9x3.8 | T2_kenney_h | 2.8 | 649591217 d=0.6 notExp/inTerr | A |
| #30 | 15.3 | (5664,2396) | 4.0x4.5 | T2_kenney_g | 2.51 | 651207686 d=0.0 notExp/inTerr | A |
| #31 | 15.3 | (5931,434) | 4.9x3.7 | T2_kenney_h | 2.8 | 649591217 d=0.6 notExp/inTerr | A |
| #32 | 15.2 | (5906,416) | 3.9x4.2 | T2_kenney_g | 2.51 | 649591154 d=1.8 notExp/inTerr | A |
| #33 | 14.9 | (5668,2400) | 4.2x4.1 | T2_kenney_g | 2.62 | 651207686 d=0.0 notExp/inTerr | A |
| #34 | 14.7 | (5915,4394) | 4.6x4.5 | T2_kenney_g | 2.62 | 652394522 d=1.0 notExp/inTerr | A |
| #35 | 14.4 | (5489,2306) | 3.9x3.9 | T2_kenney_g | 2.51 | 651207716 d=3.6 notExp/inTerr | A |
| #36 | 14.4 | (5520,3081) | 3.8x3.8 | T2_kenney_g | 2.51 | 651560942 d=0.0 notExp/inTerr | A |
| #37 | 14.3 | (5482,2302) | 3.9x3.8 | T2_kenney_g | 2.51 | 651207716 d=1.4 notExp/inTerr | A |
| #38 | 14.2 | (5548,1468) | 4.2x4.1 | T2_kenney_g | 2.51 | 650380820 d=1.4 notExp/inTerr | A |
| #39 | 14.2 | (5517,3089) | 3.8x3.8 | T2_kenney_g | 2.51 | 651560942 d=0.9 notExp/inTerr | A |
| #40 | 14.1 | (5543,1777) | 3.7x4.7 | T2_kenney_m | 2.66 | 650380852 d=0.1 notExp/inTerr | A |
| #41 | 13.9 | (5500,-644) | 4.8x3.8 | T2_kenney_g | 2.62 | 649229876 d=2.3 notExp/inTerr | A |
| #42 | 13.9 | (6093,-954) | 3.5x4.6 | T2_kenney_m | 2.66 | 648222052 d=3.4 notExp/inTerr | A |
| #43 | 13.8 | (6088,-3176) | 4.2x3.7 | T2_kenney_h | 2.92 | 646079219 d=0.3 notExp/inTerr | A |
| #44 | 13.6 | (5530,2783) | 4.4x4.6 | T2_kenney_m | 2.66 | 651560968 d=3.4 notExp/inTerr | A |
| #45 | 13.4 | (3369,4502) | 4.1x4.3 | T2_kenney_g | 2.62 | 652391372 d=0.0 notExp/outTerr | A |
| #46 | 13.4 | (5497,1398) | 4.7x3.6 | T2_kenney_m | 2.66 | 650380834 d=0.0 notExp/inTerr | A |
| #47 | 13.4 | (5709,4224) | 3.7x4.7 | T2_kenney_m | 2.66 | 651876328 d=3.6 notExp/inTerr | A |
| #48 | 13.3 | (6095,-963) | 3.5x4.6 | T2_kenney_m | 2.66 | 648222052 d=2.3 notExp/inTerr | A |
| #49 | 13.2 | (3375,4501) | 3.7x4.3 | T2_kenney_g | 2.62 | 652391372 d=0.0 notExp/outTerr | A |
| #50 | 13.2 | (5541,1782) | 3.3x4.7 | T2_kenney_m | 2.66 | 650380852 d=2.5 notExp/inTerr | A |
| #51 | 12.9 | (3371,4498) | 3.8x4.3 | T2_kenney_g | 2.62 | 652391372 d=2.5 notExp/outTerr | A |
| #52 | 12.9 | (5983,4372) | 5.0x5.1 | T2_kenney_m | 2.55 | 652394602 d=1.9 notExp/inTerr | A |
| #53 | 12.8 | (5496,-640) | 4.3x3.9 | T2_kenney_g | 2.62 | 649229876 d=0.0 notExp/inTerr | A |
| #54 | 12.8 | (5711,237) | 4.8x5.2 | T2_kenney_h | 2.92 | 649591157 d=0.4 notExp/inTerr | A |
| #55 | 12.7 | (3375,4501) | 3.7x4.2 | T2_kenney_g | 2.51 | 652391372 d=0.0 notExp/outTerr | A |
| #56 | 12.6 | (6081,-3176) | 3.9x3.6 | T2_kenney_h | 2.8 | 646079219 d=0.4 notExp/inTerr | A |
| #57 | 12.4 | (5540,3203) | 4.7x3.4 | T2_kenney_h | 2.8 | 651560951 d=0.6 notExp/inTerr | A |
| #58 | 12.3 | (5496,-643) | 4.3x3.8 | T2_kenney_g | 2.62 | 649229876 d=2.3 notExp/inTerr | A |
| #59 | 12.3 | (5541,1782) | 3.3x4.6 | T2_kenney_m | 2.55 | 650380852 d=2.6 notExp/inTerr | A |
| #60 | 12.3 | (5542,1786) | 3.3x4.6 | T2_kenney_m | 2.55 | 650380852 d=2.8 notExp/inTerr | A |
| #61 | 12.2 | (5531,235) | 3.9x3.3 | T2_kenney_g | 2.62 | 649591196 d=0.3 notExp/inTerr | A |
| #62 | 12.1 | (5447,1849) | 3.7x4.3 | T2_kenney_m | 2.55 | 651207694 d=0.7 notExp/inTerr | A |
| #63 | 12.0 | (6089,-955) | 3.4x4.1 | T2_kenney_m | 2.55 | 648222052 d=3.2 notExp/inTerr | A |
| #64 | 12.0 | (5442,1854) | 3.5x4.6 | T2_kenney_m | 2.55 | 651207694 d=1.8 notExp/inTerr | A |
| #65 | 11.8 | (6095,-959) | 3.1x4.4 | T2_kenney_m | 2.55 | 648222052 d=4.2 notExp/inTerr | A |

## Limits

- Attribution is exact-hull matching (2,434 rects) + zone-overlap
  for the 5 frontage-union rects (none ghost); every ghost matched
  exactly one included component.
- "Absent from snapshot" = nearest of all 6,949 snapshot polygons
  at the reported distance (57m / 127-130m for class B); snapshot
  file is the 12/10 build input, so post-12/10 OSM edits are out of
  scope by construction.
- Terrain membership uses vertex-average centroids (build rule);
  polygon-centroid membership could differ for the north-edge
  straddle case (#45/#49/#51/#55, building 652391372).
- Read-only lane: no extractor/builder/export code changed. The
  class-A export fix in recommendation 1 is a boss data-lane action.
