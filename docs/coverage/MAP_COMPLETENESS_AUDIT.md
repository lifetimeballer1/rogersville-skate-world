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
