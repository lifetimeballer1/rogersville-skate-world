# SWARM3 2026-12-14 — Water + terrain edges

Scope: junction `rogersville-world` only, HEAD `85415a4` (game) / `a2ffe75` working tree.
Data/builders/game-collision audit. No Blender, render, or code edits. Weather lane's
deferred water utility is out of scope; this audits what exists today.

## Verdict: CONDITIONAL FAIL for water gameplay; PASS for bridge geometry in the Blender lane

Creek/lake records and a real bridge-lift/grading mechanism exist and are tested
(`find_bridge_crossings/segments`, `smooth_road_profile`, `split_grading_by_bridge`).
But there is **no water gameplay anywhere**: no depth query, slowdown, splash, wade,
swim, drown, or barrier. A vehicle entering water simply follows DEM/`ground.bin`
height down the creek trench and up the other bank (or across a raised lakebed that
reads as dry land). Two divergent water data sources feed Blender vs web, Blender
renders only polygon water at one lake datum while the web fallback drapes every
creek line as a 12 m ribbon, and the map edge is a hard rectangle with an invisible
player clamp in web and fall-through in the Godot proto. Bridges read correctly in
still renders from the Blender build; they are not proven as drivable, railed
crossings in the shipped game collision.

## Glossary (6)

| term | meaning here |
|---|---|
| `water_z` | Flat lake datum `-32.1` (scene metres), `blender_scene.py:1633`; every Blender water polygon is flattened to it regardless of local DEM. |
| Crossing / bridge mask | Road∩water intersection confined to ±18 m of arc length (`BRIDGE_HALF_LEN_M`), `terrain_math.py:115`. |
| Raise zone | Hand rectangles Z1/Z2 where lakebed DEM below `-32.1` is lifted toward `-31.15`/`-31.9` ditch floor, `terrain_math.py:40-61`. |
| Drape | Web fallback paints water/roads at `groundHeight(x,y)+0.008/0.02`, `web/game.js:2453,3439,3465` — no bridge elevation. |
| Skirt / swale | Road ribbon edge flare burying to graded ground; rural "ditch" is now a 0.16-0.18 m monotonic swale, `road_mesh.py:209-224`, `terrain_math.py:319-327`. |
| `ground.bin` MAX-blend | 3 m web ground grid = element-wise max(terrain, road/bridge raster), `tools/bake_blender_ground.py:5-12,299-305`; water is not in it. |

## Inventory from records

### Data/world (web lane): 43 records, built 2026-12-12

`data/world/water.json` (generator `scripts/build_world_data.py:444-469` — corridor
test is the **centroid** only, so long features whose centroid is outside the corridor
are dropped whole):

- 37 lines: 35 `stream` + 2 `river`; 6 areas: 5 `pond` + 1 `water`.
- Named (8 records): First Creek `osm/way/653249853` (10,658 m, 121 pts, river),
  Neeley Branch ×3 (`863998616` 4,111 m; `772959956` 1,673 m; +1), Weaver Branch ×3
  (`954403428` 949 m; `954403431` 482 m; +1), Simpson Branch ×1. Remaining 35 unnamed.
- Ponds by area: `646465574` 3,202 m² (downtown, by Weaver Branch), `1571755584`
  3,016 m², `742623297` 1,941 m², `742623300` 1,352 m², `742623298` 1,176 m²;
  `863998618` 672 m².
- **Absent despite existing in OSM**: Wheeler Lake proper, Tennessee River, Second
  Creek, Elk River, Anderson/Dement Creek — `data/game/base_sites.json:73` states
  this explicitly for Wheeler Lake ("no polygon within the corridor snapshot").
  Exported `town.json` carries the same 43 as bare polylines (kind/name/is_polygon
  stripped, `scripts/export_web_town.py:100-103`), so the web lane cannot tell a
  pond from a creek line except by ring closure (`game.js:3442`).

### Legacy Blender lane: 612 features, different source

`blender_scene._load_project_data` (`blender_scene.py:684`) reads
`data/rogersville_osm.json`, **not** `data/world/`: 335 `water_relation_outer` rings
(Wheeler Lake / Tennessee River relation `1744778` alone contributes dozens of rings),
205+ unnamed streams, named First/Second/Anderson/Elk/Tennessee rivers. Clipped to
`TERRAIN_RECT` (`-712,6100,-3512,4500`, `blender_scene.py:256`) that is 104 pieces.
Only polygons render (`is_polygon` gate, `:1889`), flattened to `water_z=-32.1`
(`:1909`); creek **lines render nothing** in Blender — they exist only as bridge
detection input (`:1640-1644`) and as DEM trenches. One hand-authored farm-pond
ellipse at `(-150,-642)` (`:4423-4453`) exists in no data record.

### Bridges

- `data/world/roads.json`: 8 `bridge=yes` ways; only 3 inside `TERRAIN_RECT`:
  US-72 divided pair `562517740`/`562517744` (~115-129 m, around x −352..−480,
  y −1654..−1701) and Lauderdale Co. 92 `1540085624` (26 m, First Creek arm at
  x 1462..1487, y 1668..1673). Legacy file has 17 tagged, incl. Henry E. Hamilton
  Memorial Bridge `7778415` — outside the stage-1 rect, so no stage-1 deck.
- Untagged crossings computed in-rect: **49 road×water intersections**. Major named:
  Turner Lindsey × First Creek (−118.5, 227.5) + 3 unnamed streams; Co. 55 × First
  Creek (760.2, 680.0); Co. 92 × First Creek (1461.6, 1672.8); US-72 × Weaver Branch
  (1685.6, −2462.8), × Neeley Branch (3348.1, −2990.7); Lee × Weaver (1674.8, −2110.8),
  × Neeley (3453.1, −2787.3); Rose × Weaver (1663.0, −1673.8); McLean/Jimmy Sims ×
  Weaver+Neeley (1259..1542, −3315..−3464).
- Deck dispatch (`blender_scene.py:1967-1972,2052-2064`): tagged ways get a full
  deck; untagged spans get a sub-span deck **only** for rural/trunk/tier2 non-path
  roads. US-72 pair gets the guardrail variant (0.22 m curb + separate rail,
  `:1460-1494`) with a profile taper patch. Paths (Jimmy Sims) stay flush over
  culverts; the TLmids crossing (−259.4, −580.4) is suppressed by a pano-distance
  hack (<40 m of `(-235.8,-581.6)`), not a data flag.

## Top 5 edge risks (with evidence)

1. **Driving into water is undefined — there is no water in gameplay.**
   `web/game.js` has no in-water/depth/splash/wade state (grep: zero hits); vehicle
   z is always `groundHeight` (`:1696,2762,6480`), speed affected only by grade
   sampled ±2 m (`:6186-6209`). Consequences: cars/skates descend creek trenches
   (2-6 m deep, `docs/coverage/DOWNTOWN_TERRAIN.md:118`), ride *under* the draped
   blue ribbon in fallback mode, or drive across raise zones that sit 0.95 m above
   the lake plane as if land (`terrain_math.py:50`). No bail, no stop, no HUD cue;
   the only collision push-out is buildings (`game.js:6332-6347`).
2. **Two water truths (Blender ≠ web ≠ collision).** Blender: legacy 612 features,
   polygons only, flat −32.1. Web fallback: world 43, all lines as 12 m ribbons
   draped to DEM (`game.js:3453`). Web with Blender GLB: fallback meshes hidden
   (`:2383`), so creeks lose their surface entirely. `ground.bin` MAX-blends
   terrain+roads+bridges but knows nothing of water (`bake_blender_ground.py:299-305`);
   parapet triangles can raise a 3 m cell, and audit code itself notes bridge GB
   contact is only "meaningful" as a separate column (`scripts/audit_road_connect.py:737-740`).
   A data rebuild can silently change one lane and not the others.
3. **Pond/lake datum mismatch — most ponds are buried or dry in Blender.**
   All polygons flatten to −32.1, but the downtown pond's DEM is ≈ −23.1, ~9 m
   *above* the plane: "no water renders: a shoreline placement reads as dry grass"
   (`DOWNTOWN_TERRAIN.md:90,118`), while web paints it visible. The SW lakebed
   needed `RAISE_ZONES` plus years of vegetation screens to hide plane leaks
   (WaterBand oaks/kudzu, `blender_scene.py:11719-12078`); the raise border/ramp
   (25 m smoothstep, 12→20 m road falloff) re-exposes a moat exactly at zone edges.
4. **Bridge drape vs deck inconsistency at crossings.** Blender lifts crossings
   ±18 m to `raw+1.2` / `water+1.0` (tagged: `water+2.5`), exempts them from the
   grade-jump limiter and DEM clamp, and cuts span grading only — documented to
   have produced a 1.02 m step at the US-72 north deck joint, patched by an ad-hoc
   taper (`_seat_us72_deck`, `:1932-1958`). Tier-1 urban crossings (e.g. Lee × Weaver,
   6.7% grade) get the lift but **no deck or parapet** (dispatch condition above);
   parapets in all cases are visual-only — no collider in web (buildings only) or
   in `tools/godot_proto/main.gd` (raycast ground only), so a car can drive off a
   bridge side through the rail. In web fallback there is no bridge at all: road
   (+0.02) over water (+0.008), both draped to the same DEM.
5. **Map edge is a hard rectangle; banks/ditches have no gameplay presence.**
   Terrain/water/roads are clipped to `TERRAIN_RECT` with straight-cut shorelines
   (`_clip_ring_to_rect`, `:1860-1879`); `extend_polyline_ends` adds only 20 m of
   grading past the edge (`terrain_math.py:427-453`). Critic rounds 23-29 repeatedly
   flag the exposed flat green slab rectangle at `us72w`. In web the player hits an
   invisible clamp at data bounds +120 m with `v*=0.7` (`game.js:6323-6330`), beyond
   which the DEM sampler clamps to its grid edge (flat extrusion); in the Godot
   proto a missed raycast means falling forever (`main.gd:46-48`). Rural ditches
   are 0.16-0.18 m swales — below the 3 m `ground.bin` step and the ±2 m grade
   sample, so banks are rolled over with no jolt, slowdown, or bail at any speed.

## Slices

**S (days, no rebuild):**
- S1. Manifest+crossing table generated from records (the 49 intersections above,
  tagged vs untagged, deck-dispatched or not) checked into `docs/coverage/`; assert
  in `tests/test_geo.py` style that counts don't drift silently.
- S2. Minimal water-depth query in `game.js`: `depth = waterLevelAt(x,y) − groundHeight`
  (polygon = −32.1 plane lane / draped ribbon lane) → drag curve + stop-and-sink
  clamp for skate/bike, HUD "in water" state. One function, no new assets.
- S3. Bridge parapet colliders: export `Bridges_Network` parapet lines as the same
  rect format as `blender_buildings.json` so `pushOut*` respects rails.

**M (one rebuild cycle):**
- M1. Single water source: Blender reads `data/world/water.json` plus an explicit
  clipped Wheeler Lake relation piece; web export preserves `kind/is_polygon/name`.
- M2. Per-feature water level from DEM shoreline (ponds at local rim z, not −32.1);
  creek ribbons in Blender at local z with kind-based width; remove raise-zone
  dependence for pond areas.
- M3. Edge falloff band inside `TERRAIN_RECT`: terrain skirt dropping/feathering
  + treeline screen at all four edges, replacing the slab rectangle; visible
  barrier at the web clamp.

**L (program):**
- L1. Weather-lane water utility: animated/flow water, buoyancy & wading for
  player/NPCs, seasonal creek levels, boat ramps (First/Second Creek ramps exist
  in raw OSM, in no record), eroded banks with collision, flooded-crossing states.

## Proof bar (named views/drives required before "done")

Blender stills (yaw 0/90/180/270) + a driven crossing in the shipped web game:

| # | crossing / edge | must show |
|---|---|---|
| 1 | US-72W decks `562517740/744`, (−346,−1669) & (−427,−1681) | no joint step, continuous guardrail, rail blocks exit in game |
| 2 | First Creek × Co.92 (1461.6, 1672.8) tagged `1540085624`; × Co.55 (760.2, 680.0); × Turner Lindsey (−118.5, 227.5) | deck spans water, banks cut not filled, no submerged pavement (`audit_road_terrain` WATER_Z check) |
| 3 | Weaver × US-72 (1685.6, −2462.8) and × Lee (1674.8, −2110.8); Neeley × US-72 (3348.1, −2990.7) and × Lee (3453.1, −2787.3) | Lee tier-1 crossing has an explicit deck-or-culvert answer, not a lifted ribbon over a trench |
| 4 | TLmids culvert (−259.4, −580.4) and Jimmy Sims culverts (1268.6,−3357.2 … 1488.6,−3461.7) | negative tests: flush, **no** parapet deck |
| 5 | Downtown pond `646465574` (1643,−2392) from Lee/Ezell | one truth in both lanes: water visible at its DEM level, or formally reclassified dry |
| 6 | Lakebed drives: Z2 north of US-72W (−300,−1500), Z1 Jimmy/McLean (1150,−3370) | no blue moat along road, no floating/waterline trees, defined drive-into-water behaviour |
| 7 | Map edges: west x=−712 (Co.92 arm), east x=6100 (Co.26), south y=−3512, north y=4500 (Co.76) | no slab rectangle, no fall-through; barrier/clamp is visible before the void |
| 8 | Off-road entries: car, bike, skate into Weaver creek off Lee and into the downtown pond | recorded S2 behaviour (drag/splash/stop) — silent DEM-following is a fail |
