# Map completeness audit (2026-12-14, rebuild #2 artifacts)

Reproduce: `python scripts/audit_map_completeness.py` (~2 min, deterministic).
Inputs: `rogersville_skate_world.glb` (plain, 173.6MB, built 2026-12-14
12:01 — boss rebuild #2; the root `*_merged.glb` from 10:15 is stale and was
not used), `data/world/buildings.json` (1,594 records), `roads.json`
(510 records), `web/blender_buildings.json` (1,878 rects, extracted 11:10 —
from the previous build; see Limits).

## Headline

| measure | result |
|---|---|
| Buildings with GLB geometry at footprint (centroid ≤2m) | **1,252/1,594 = 78.5%** |
| Roads with ribbon present (all samples ≤ width/2+3m) | **237/493 = 48.1%** (corridor-only: **203/271 = 74.9%**) |
| Collision rects with no footprint within 10m (ghosts) | **488/1,878 = 26.0%** |

## Buildings (centroid ≤2m from a component hull; area≥2m² components)

| kind | n | covered | % | mean sampled area coverage |
|---|---|---|---|---|
| apartments | 9 | 9 | 100% | 0.560 |
| church | 7 | 3 | 42.9% | 0.440 |
| fire_station | 1 | 1 | 100% | 0.255 |
| garages | 16 | 14 | 87.5% | 0.592 |
| government | 1 | 1 | 100% | 0.508 |
| industrial | 1 | 0 | 0% | 0.000 |
| retail | 41 | 41 | 100% | 0.998 |
| roof | 11 | 11 | 100% | 0.810 |
| shed / toilets | 1+1 | 2 | 100% | 0.78/0.64 |
| yes | 1,505 | 1,170 | 77.7% | 0.525 |

342 missing: **142 lie outside the terrain extent** (x>6100 or y<−3512 —
OSM buildings the blobber never modelled; e.g. the 645812xxx cluster at
x≈4000–4350, y≈−3100…−3650 and 645784xxx at x≈5250, y≈−4120) and **200 inside
it** (197 `yes`, 2 garages, 1 church). Only 29 of the 342 have any component
within 999m-capped search at all — the rest have no geometry near them.
Mean sampled footprint coverage overall is 0.54 (covered buildings 0.686):
GLB masses are routinely smaller/offset vs OSM polygons (footprint-box
rescaling), so centroid coverage overstates area coverage, especially for
`yes` houses (0.525 of polygon area).

Worst missing (all `d=999` = no component near centroid, frac 0.0):
`osm/way/494694590` industrial (4788,−3567); `645784889/913/994` yes
(~5250,−4130); `645812060/061/062/063/064/065/066/067/068/069/070/071/154/190/228/292`
yes (x≈3900–4360, y≈−3100…−3650). Notable in-extent case:
`osm/way/642670833` church (3169,−2864) d=28.1m frac=0.082 — the rebuilt
11×20 nave sits ~23m from the 44×78m OSM polygon centroid by design
(AF-034), so it reads missing by the centroid rule while geometry exists.

## Roads (3 samples/record ≤ width/2+3m from a road-mesh triangle; path/footway excluded: 17 records)

| scope | covered |
|---|---|
| corridor (272 recs, 271 audited) | **203/271 = 74.9%** |
| backdrop (238 recs, 222 audited) | 34/222 = 15.3% |

By class (all scopes): trunk 12/19, trunk_link 3/5, primary 2/3,
residential 106/204, service 105/230, tertiary 4/20, secondary 2/5,
track 2/3, unclassified 1/2, living_street 0/2. Corridor-only misses:
residential 34, service 18, tertiary 12 — tertiary is the worst corridor
class (3/15). Only 3 audited records are "near misses" (finite distance
10–13m vs ~6m tolerance); 253 of 256 misses have **no** road triangle within
the search radius at all. Spot-check confirmed genuine absence, not method
artifact: Lauderdale County 86 (midpoint scene (5605,1496)) — nearest vertex
in *any* mesh is Terrain at 20.5m, next is water at 294m; County 89 sits at
y=5036, beyond the terrain's north edge entirely. Backdrop roads are
data-only ribbons the builder never modelled.

## Ghost rects (>10m from every buildings.json footprint)

488 of 1,878 rects (26%). Largest: 434m² at (293…359, −2677…−2660) and its
pair (428m²) — a 64×7m two-rect structure with no OSM footprint near it;
424/422m² pair at (483…519, −2226…−2166); 243m² pair at (1101…1119, −1088…−1075);
then a tail of 80–104m² rects around x≈225–660, y≈−1200…−2130. These are
GLB structures (hero masses, walls, bridges, or split components) whose
footprints are absent from or >10m offset from the OSM-derived
`buildings.json` — collision for them may be correct in-game even though
they read as ghosts here (see Limits).

## Method limits (read before acting on these numbers)

- **Component matching is approximate.** Building coverage uses convex
  hulls of connected components (area ≥2m², extractor name-noise excluded).
  A footprint counts covered if its centroid is ≤2m from some hull; masses
  placed by footprint-box recentring can sit metres from polygon centroids
  (church case above), and per-material fragmentation splits one building
  into several components. Area coverage is grid-sampled against those
  hulls, so it understates buildings whose GLB mass is smaller than the
  OSM polygon (common: retail 0.998 vs `yes` 0.525).
- **Roads measure only "Roads"-named meshes** (14 nodes, 105,948 tris;
  triangle distance, not vertices — ribbon stations are ~20m apart, so
  vertex distance false-misses built roads; an early vertex-based pass
  read 15.8% and was discarded). Any ribbon living in a differently-named
  mesh reads as missing. The 253 no-triangle misses were spot-checked
  against all meshes and are genuinely unbuilt.
- **Rects file predates the current GLB** (extracted 11:10 from rebuild #1
  geometry; plain GLB rebuilt 12:01). Ghost verdicts mix builds; re-extract
  before treating the ghost list as rebuild-#2 truth.
- **Backdrop scope:** `roads.json`/`buildings.json` include records beyond
  the modelled terrain (buildings 142 outside extent, roads 238 backdrop
  records). Headline road % mixes both; corridor-only is the actionable
  number. No fix is proposed by this audit — it gates rebuild #3 triage.

## Rebuild #3 re-audit (2026-12-14, measurement only)

Evidence: `scripts/audit_map_completeness.py` run **twice** against the
rebuild-#3 plain GLB (`rogersville_skate_world.glb`, 259.7 MB, mtime
13:17) and current `web/blender_buildings.json` (2439 rects, mtime
13:22 — extracted from this build; the rebuild-#2 rects-staleness
caveat above no longer applies). Both runs byte-identical JSON
(deterministic): 43,087 components, 152,020 road tris. This is
**GLB-measured**, not simulated — compare slice-16's centre-distance
sim (94.6%) and slice-18's hull-distance sim (99.4%) with that in mind.

| measure | rebuild #2 | rebuild #3 |
|---|---|---|
| Buildings covered (centroid ≤2m) | 1,252/1,594 = 78.5% | **1,443/1,594 = 90.5%** |
| — inside terrain extent | 1,251/1,451 = 86.2% | **1,442/1,451 = 99.4%** |
| — outside extent | ~0/143 | 1/143 (centroid 0.8m past the north edge, box overlaps in) |
| Corridor roads covered | 203/271 = 74.9% | **244/271 = 90.0%** |
| All roads covered | 237/493 = 48.1% | 301/493 = 61.1% (backdrop 57/222 = 25.7%, was 15.3%) |
| Ghost rects (>10m from any footprint) | 488/1,878 = 26.0% | 892/2,439 = 36.6% (see below) |

### Buildings — inside-extent residual is 9 records, all explained

| id | kind | centroid | d | frac | cause |
|---|---|---|---|---|---|
| 642670833 | church | (3169,−2864) | 28.1 | 0.082 | AF-034 nave by design |
| 642669182 | yes | (2221,−3046) | 25.5 | 0.0 | pulled Tier2 mass (F0 extractor-side) |
| 727843895 | yes | (2240,−3039) | 18.8 | 0.101 | pano-guarded (R23 keep-out) |
| 642669185 | garages | (2254,−3031) | 15.1 | 0.006 | pano-guarded |
| 646104110 | yes | (1867,−2569) | 13.6 | 0.126 | 14.5×10 rescale vs 74×19 footprint (F4) |
| 642669189 | yes | (2326,−3062) | 11.1 | 0.155 | pulled Tier2 mass (F0) |
| 642669184 | garages | (2254,−3047) | 10.9 | 0.0 | pano-guarded |
| 647456491 | yes | (2663,−2162) | 6.3 | 0.003 | rescale vs 104×58 footprint (F4) |
| 647450262 | yes | (1047,−1767) | 4.8 | 0.086 | rescale vs 52×46 footprint (F4) |

Worst cluster: 5 of 9 in the downtown cell x2100–2400/y−3300…−3000
(pano + pulled frontage — deliberate/F0). No east (C1/C2), north (C4)
or west inside-extent clusters remain — slice-16's Tier2 TERRAIN
admission materialized in the GLB (sim predicted 1443 hull-covered
inside; GLB measures 1442, 1-record diff from component
fragmentation). Outside-extent misses are unchanged by design
(142 records: south clusters at y<−3512, `645812xxx`/`645784xxx`/
`646079xxx`, industrial 494694590 at (4788,−3567) 55m past the edge).
By kind, only `yes` moved (1,170→1,361 covered); church 3/7 and
industrial 0/1 unchanged (both outside-extent or AF-034 cases).

### Corridor roads — 27 misses: 26 outside-extent + 1 naming artifact

244/271 covered (sim predicted 245). The 26 genuine misses all have
audit samples outside TERRAIN_RECT (Co92 west arm x<−712, Co53/51 west,
Co86/550/533 far north y>4500, Co76 north edge, south Co165/77 and
service ways y<−3512, Alabama 207 samples to y8994) — unmodelled by
design, same list as the slice-16/18 sims. The 27th is the known
artifact: Co92 way 1540085624 (bridge-tagged 2-pt way, deck in
`Bridges_Network`) still reads max_d=12.9 vs tol 6.1 because the audit
only counts "Roads"-named meshes. Road tris grew 105,948 → 152,020.

### Ghosts — 892/2,439 (36.6%), mostly legit masses without footprints

Rects grew +561 (slice-16 east/north Tier2 masses now extract
collision) and ghosts grew with them: 872/892 have *no* footprint
within the ±10m search (nearest=None). Area buckets: 860 rects
10–100 m², 16 at 100–500 m², 16 ≥500 m² (top-20 = 15,106 of 39,502 m²
total ghost area). Worst are paired adjacent rects (one mass split
per component, ~1,435 m² pairs at (4947,1662) and (5728,3619), ~730 m²
pairs along y≈3014–3080 north, ~530 m² at (4373,3900s)) — the same
class as rebuild #2's metal-barn ghosts: real Tier2 masses outside
the corridor polygon `buildings.json` filters by. Given 99.4%
inside-extent footprint coverage, this is a data-lane follow-up
(include tail/east/north Tier2 masses in `buildings.json`), not a
builder regression. F6 plaza-pad rects remain in the small tail.

### Slice materialization in rebuild #3

- **Slice-16: YES** — buildings 99.4% inside-extent, corridor roads
  90.0%, Tier2 kenney masses + east/north ribbons in the GLB.
- **Slice-17: YES** — `Tier2_ranch_house_t*` aged variants present.
- **Slice-19: NO — rides rebuild #4.** `Trees_gothic_oak` = 279,720
  tris = 540×518 and `Trees_dead_tree` = 318,600 = 270×1,180 exactly
  the pre-19 placement counts (slice-19 sims 662/327 after widening);
  `Tier2_canopy_patch` = 1 patch (24 tris), unchanged. The dressing
  dedup change is not visible to this audit.

### Rebuild #4 triage (what remains)

1. Slice-19 vegetation gains (already coded; +179 trees, +130k tris).
2. F0 extractor pulled-footprint union (182/189 ghosts-in-waiting).
3. F6 plaza-pad exclusion (small ghost tail).
4. Data lane: `buildings.json` corridor filter vs Tier2 masses
   (the 872 None-nearest ghosts) + 142 outside-extent records.
5. Bridge-name artifact (1540085624) — geometry exists; rename
   blocked by exact-name consumers outside builder scope.
6. Pano-guarded downtown holes (3–4 records) — owner call (F3).

## Rebuild #4 re-audit (2026-12-14, measurement only)

Evidence: `scripts/audit_map_completeness.py` run **twice** against the
rebuild-#4 plain GLB (`rogersville_skate_world.glb`, 268,801,388 bytes,
mtime 14:39; build log traceback-free, mtime/size stable across checks
60s apart). Both runs byte-identical JSON outputs (552,646 bytes,
SHA256 `62D7557F43E1D178134B8733BB17D9864F369814402C33BBCA8C5CB0F6611069`,
deterministic): 42,985 components, 152,020 road tris. Input change vs
#3: `data/world/buildings.json` widened 1,594 -> **2,427 records**
(mtime 13:56, +833, all inside-extent by centroid; boss committed);
`roads.json` denominators unchanged (510 records, 493 audited).
Inside/outside split = footprint centroid in TERRAIN_RECT
(-712..6100, -3512..4500); method validated by reproducing #3 exactly
(inside 1442/1451, outside 1/143). Caveat now material to ghosts:
`web/blender_buildings.json` is still the #3 extraction (2,439 rects,
mtime 13:22) — it predates the #4 GLB, so the ghost number below
measures #3 rects vs the widened footprint file, **not** #4 collision
geometry (see Ghosts).

| measure | rebuild #3 | rebuild #4 |
|---|---|---|
| Buildings covered (centroid ≤2m) | 1,443/1,594 = 90.5% | **2,272/2,427 = 93.6%** |
| — inside terrain extent | 1,442/1,451 = 99.4% | **2,271/2,284 = 99.4%** |
| — outside extent | 1/143 | 1/143 (same record, 0.8m past north edge) |
| Corridor roads covered | 244/271 = 90.0% | **244/271 = 90.0%** (unchanged) |
| All roads covered | 301/493 = 61.1% | 301/493 = 61.1% (backdrop 57/222 = 25.7%, unchanged) |
| Ghost rects (>10m from any footprint) | 892/2,439 = 36.6% | **66/2,439 = 2.7%** (footprint widening only — see below) |

### Buildings — overall % rise is composition, not new coverage

Per-id partition vs the #3 audit: 0 records removed, +833 added
(829 covered = 99.5%). Of the 1,594 common ids, **zero changed
covered status** (1,443 still covered, 151 still missing, 0 gains,
0 regressions) — so the entire +829 covered is the widened footprint
set landing on existing GLB geometry, and the overall 90.5% -> 93.6%
move is denominator composition (the 142 outside-extent misses are
now a smaller share), not geometry improvement on the old set.
Inside-extent rate is flat at 99.4% (99.38% -> 99.43%). Covered
status of the old 9 inside misses is unchanged; inside misses are
now 13 = those 9 + 4 added-footprint misses. Mean sampled area
coverage 0.600 overall (0.641 covered-only). By kind, widening adds
barn/garage/house/static_caravan (all covered) and +809 `yes`
(805 covered); church 3/7, garages 14/16, industrial 0/1 unchanged.

Worst remaining inside-extent misses (d = centroid distance, frac =
sampled area coverage; "carry" = #3 cause, re-measured distance):

| id | kind | centroid | d | frac | note |
|---|---|---|---|---|---|
| 646103358 | yes | (316,−2891) | 999.0 | 0.0 | NEW (widening) — no component near centroid, genuine hole |
| 642670833 | church | (3169,−2864) | 28.1 | 0.082 | carry: AF-034 nave by design |
| 652389085 | yes | (708,4302) | 26.9 | 0.0 | NEW (widening) |
| 642669182 | yes | (2221,−3046) | 22.4 | 0.0 | carry: pulled Tier2 mass (F0) |
| 727843895 | yes | (2240,−3039) | 17.4 | 0.137 | carry: pano-guarded |
| 642669185 | garages | (2254,−3031) | 14.1 | 0.019 | carry: pano-guarded |
| 649229155 | yes | (4867,62) | 13.7 | 0.0 | NEW (widening) |
| 646104110 | yes | (1867,−2569) | 13.6 | 0.126 | carry: rescale (F4) |
| 642669184 | garages | (2254,−3047) | 10.1 | 0.0 | carry: pano-guarded |
| 642669189 | yes | (2326,−3062) | 9.1 | 0.220 | carry: pulled Tier2 mass (F0) |
| 647456491 | yes | (2663,−2162) | 6.3 | 0.003 | carry: rescale (F4) |
| 650379584 | yes | (5017,1649) | 5.1 | 0.498 | NEW (widening) — near miss, half footprint covered |
| 647450262 | yes | (1047,−1767) | 4.8 | 0.086 | carry: rescale (F4) |

### Corridor roads — identical to #3

244/271 = 90.0%; per-id gained/lost vs #3 = 0/0, road tris identical
at 152,020. The same 27 misses: 26 have at least one audit sample
outside TERRAIN_RECT (west Co92/53/51 arms, far-north Co86/550/533
and Alabama 207, south Co165/77 and service ways below y=-3512) —
unmodelled by design; plus the bridge naming artifact 1540085624
(max_d=12.9 vs tol 6.1, samples inside at ~(1470,1670), deck in
`Bridges_Network`).

### Ghosts — 892 -> 66 is footprint-file widening, separated out

The rect set is **identical** to the #3 audit input (same file,
2,439 rects, mtime 13:22, not re-extracted from the #4 GLB), so the
geometry contribution to the ghost change is zero by construction:
826 of #3's 892 ghosts are now within 10m of a widened footprint,
and all 66 remaining ghosts were already ghosts in #3. That closes
the #3 triage data-lane item ("include Tier2 masses in
buildings.json") for those 826 rects. Remaining: nearest=None
64/66 (finite 2 at 10.3m/10.5m, marginal). Area buckets: >=500m²: 2,
100-500m²: 2, 10-100m²: 62; total ghost area 39,502 -> 4,516 m².
Worst remaining is unchanged from #3: the 1,435.6 + 1,434.6 m² pair
at (5728..5799, 3575..3629) — still no footprint within the ±10m
search even after widening (2,870m² = 64% of remaining ghost area);
then the 242.9m² pair at (1101..1119, -1101..-1075), a 59.5m² pair
at (54..66, -1825..-1815), and a ~20m² tail clustered at the east
edge (x≈5558..6090). **Honest read:** do not quote 2.7% as the #4
collision-ghost rate — #4-geometry ghosts are unmeasured until
rects are re-extracted from the #4 GLB; 2.7% is "#3 rects explained
by the widened (2,427-record) footprint file".

### Slice-19 materialization: YES, exact

From GLB mesh stats (this audit's GLB header/primitive counts):
`Trees_gothic_oak` = **342,916 tris = 662×518** (the expected
post-cap-raise count; #3 measured 540×518 = 279,720) and
`Trees_dead_tree` = **385,860 tris = 327×1180** (#3: 270×1180 =
318,600). Slice-19 placements landed in full: +122 oak / +57 dead =
+179 trees, +130,196 tris, GLB +9,091,152 bytes vs #3.
`Tier2_canopy_patch` is still 1 patch (24 tris), unchanged.

### What remains (audit notes only)

1. New inside-extent hole 646103358 (316,−2891, d=999) plus 3 smaller
   added-footprint misses — triage whether geometry or footprint.
2. Re-extract `web/blender_buildings.json` from the #4 GLB before
   quoting any #4 ghost rate.
3. NE ghost pair (5760,3600), 1,435m²×2, still footprint-less after
   widening.
4. Unchanged residuals: 142 outside-extent records, 26
   outside-terrain corridor road misses + bridge-name artifact,
   AF-034/pano/F0/F4 inside-extent 9.
