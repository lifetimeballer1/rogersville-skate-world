# QA route audit — 1295 → 1205 → church → strip

Lane: QA (report + tests only, no gameplay/data fixes, no merge).
Base: `feat/rogersville-skate-world` @ `416a307` (PR #158 merged, Layout A
visual consumer live). Audited 2026-12-17. Method: data + road-graph audit
(`web/road_route.js` over `town.json` roads, placements/POIs/base sites
cross-checked geometrically), existing test suites re-run. **No phone ride,
no browser render** — visual/feel verdicts below are data verdicts only.
Lanes in flight at audit time are *not* in this base and not audited:
water (#159), zone scatter (#157), driveways/signs/cars (#161),
culling (#160), doors, interiors.

## The route as the data defines it

| Leg | Straight | Road | Roads used | Snap to road | Skate @10 m/s | Bike @7.43 m/s |
|---|---|---|---|---|---|---|
| 1295 spawn (26,-630) → 1205 home (150,-685) | 136 m | **152 m** | Turner Lindsey Rd | 1.7 / 16.1 m | 15 s | 20 s |
| 1205 → church, 51 Turner Lindsey (1108,-1091) | 1041 m | **1218 m** | Turner Lindsey 1026 m + Turner Lane 193 m | 16.1 / 1.7 m | 122 s | 164 s |
| church → strip POI (2180,-2650) | 1892 m | **2411 m** | Turner Lane 764 m, Lee St 1352 m, Wheeler 153 m, US-72 141 m | 1.7 / 27.4 m | 241 s | 324 s |
| 1205 → strip direct (for reference) | 2825 m | **3629 m** | — | 16.1 / 27.4 m | 363 s | 488 s (car @24.2: 150 s) |

Cruise = `min(accel/drag, cap·maxV)` from the current `VEH` table in
`web/game.js` (skate cap 1.25·8 = 10; bike 2.6/0.35 = 7.43; car 1.10·22 =
24.2), flat, no steering scrub/grade — real rides are slower. DEM (40 m
grid, coarse): Day-1 leg net −2.1 m; 1205→church climbs ~21 m / descends
~18 m; church→strip climbs ~20 m / descends ~33 m.

## What passes

- **Day 1 works on paper.** Spawn is 0.9 m from the Turner Lindsey
  centreline, first cache 17 m from spawn (≤30 m rule), guide steps cover
  board → loot → ride 140 m → claim → barricade → morning, and the loot
  planner guarantees a first cache within 50 m of 1295.
- **Corridor is physically clear.** Sampling the routed path every ~2 m,
  no building footprint intersects any leg (the church leg ends inside the
  church polygon only because its anchor is the building centroid).
  Nearest buildings to the driven line are 7–9 m away — frontage, not
  blockage. No POI hazard ring touches the Day-1 leg (`long_mile`, risk 2,
  is 44 m from the path; fire r10 + 8 m warn buffer = 18 m).
- **Church building is real and road-fronting.** `glb/authored/
  umc-51-turner-lindsey`, kind `church`, centroid (1108,-1091), 1.5 m from
  a Turner Lane segment, 1176 m straight from spawn — matching the plan's
  "~1.1 km church". The strip endpoint is a proper hazard POI (risk 2,
  fire + noise, telegraphed), 27 m off US-72 as a frontage approach.
- **Density along the route** (Layout A placements within 700 m, the
  visual consumer's selection radius): 44 at spawn, 56 at 1205, 115 at
  church, 353 at strip. Phone frame rate at the strip end is still the
  open question from `docs/LAYOUT_A_CORRIDOR.md`; culling lane #160 owns it.

## Findings, ranked

### P1 — There are three different "churches", and the real one spawns as a shed
- Corridor landmark `church` anchor is (1110,-1750): **659 m south** of the
  real 51 Turner Lindsey church, in farm-belt zone, 65 m from the nearest
  building. Anything routed/markered off landmarks sends the player to a
  field past the church (1205→landmark is 1885 m road vs 1218 m to the
  real church).
- The placement for `umc-51-turner-lindsey` has `modelId: garage-shed`
  (footprint 18×26 m), so the visual consumer spawns a garage shed there
  and suppresses/cuts the old church geometry. The Day-3 destination
  currently looks like a shed. The `country-church` model is placed by
  building override downtown at (2504,-2431) instead.
- POI `first_light` ("First Light Chapel") is at (1850,-2400): **1505 m**
  from the real church and **59 m from the nearest road segment** — the
  worst snap of any route waypoint; a guide arrow to it ends in a long
  cross-country stub.
Fix direction (layout/data lane): landmark anchor = umc-51 centroid, zone
homestead; placement modelId `country-church` (or exclude the landmark
building from placements); move/rename `first_light` onto the church or
accept it as a separate downtown chapel and stop implying it is the
Turner Lindsey church.

### P1 — Route pacing does not fit the day clock, and the bike is slower than the skateboard
- Skate cruise is now 10 m/s (cap) but bike cruise is 7.43 m/s, so the
  Day-2 vehicle tier is a **downgrade** from Day-1 skating.
- 1205→church round trip: 244 s skate / **328 s bike** against a 210 s
  Day-2–4 cycle (168 s to the 0.8 swarm point). Even crow-flies at bike
  cruise it is 280 s. The planned Day-3 church trip cannot be ridden
  there-and-back inside one cycle on either vehicle.
- Strip: 3629 m road from home = 363 s skate / 488 s bike / 150 s car,
  against day lengths 240/210/120 s. One-way by car already exceeds the
  120 s car-tier day, before looting or returning.
This may be intended (survival is an untimed sandbox; nighting out /
forward stash at Lee St), but nothing in the guide or docs says so, and
the plan frames church as a Day-3 ride with an optional strip push and
turn-back. Design call needed: day length, bike cruise, or an explicit
"expeditions span nights" rule. Phone timing will only make these
numbers worse (grade + steering scrub excluded above).

### P2 — Road router graph is one-way on long segments
`web/road_route.js` adds each polyline edge only forward
(`addEdge(prev, i)`); the 7 m join edges mask it where vertices are dense.
3,709 of 23,464 road segments are longer than the 7 m join radius and are
effectively one-way. Measured asymmetry: church→strip 2411 m vs
strip→church 2375 m; 1205→strip 3629 vs 3593; church-landmark→redrock
1680 vs 1811 (131 m). Guide arrows home from the strip/church can take a
different (longer) road than the ride out. One-line fix in the router
(add the reverse edge); no test covered `road_route.js` before this audit.

### P2 — 1205 claim lot overlaps the neighbouring barn
Lot rect [142,-693]–[158,-677] overlaps building `osm/way/648214474` by
**~10.3 m²** at the SW corner (building vertex inside the lot, lot corner
inside the building). That building's placement is `metal-barn`
(20×18 m, anchor 15 m from lot centre), so the barn visual + old collider
intersect the claim lot where the base house/fences go. This closes the
"1205 lot polygon vs buildings unverified" gap from the layout plan: it
does not clear. A second placement (`ranch-house`, 16×24 m) sits 23 m
south of centre. Fix direction: shift/shrink the lot or suppress that
placement, then phone-check fence lines.

### P2 — Landmark anchors are stale beyond the church
Landmarks are not spawned by the visual consumer, but they are the
corridor's authored truth for future guide/marker work, and several are
wrong: `redrock` anchor (2196,-2446) is exactly the Lee St lot centre —
241 m from the redrock POI and 358 m from the `redrock-fuel` override;
`vault` is 250 m from the bank override; `gym` 839 m from the school
override; only `archive` (13 m) and `base-1205` agree with their systems.
`spawn-1295`'s modelId is `prop-town-sign`. Re-anchor landmarks from
POIs/overrides or delete the ones no system owns.

### P3 — No guide past the first morning; stacked blueprint pickups
Guide steps end at "Survive until morning" — the church and strip legs
have no objective, marker, or distance hint, so a new player has no
in-game reason to ride Turner Lane. Blueprint pickups stack in pairs at
identical coordinates (workbench + board_rack at the 1205 lot centre,
garden_plot + water_collector at (121,-658)) and `fence_gate` sits
exactly on spawn, where the blueprint prompt outranks Search/swing in
`survivalUseAction`. Sequential taps work, but the first thing a new
player is offered is a fence blueprint, not the board/cache the guide
asks for.

### P3 — Strip endpoint sits inside its own hazards (by design, verify feel)
Strip POI centre = strip base-site centre, inside fire r10 + noise r12.
`hazardSuppressedAtBase` covers a claimed lot; an unclaimed arrival
stands in both rings while reading the claim prompt. Telegraph grace is
2.5 s. Phone-check the arrival moment.

## Tests added with this report

- `tests/test_qa_route_1295_1205_church_strip.py` — 4 passing invariants
  (Day-1 geometry, real church, strip POI, long_mile clearance) + 8
  strict xfails pinning P1/P2/P3 findings above. A fix trips its xfail.
- `tests/js/qa_route_1295_1205_church_strip_test.mjs` — road-graph legs
  (152 / 1218 / 2411 / 3629 m), corridor-clear sampling, 2 xfails for
  router asymmetry. Run manually; CI only parse-checks `tests/js`.

Baseline at `416a307`: `pytest -q` 94 passed, 1 skipped, 1 failed
(`test_businesses_have_source_confidence_and_original_names` — sign PNGs
are excluded by this workspace's sparse checkout `!/assets/**`;
`bank_sign.png` exists in the tree, 12,649 bytes, so this is a local
checkout artifact, not a head failure). With this PR's tests: 98 passed,
8 xfailed, 1 skipped, same 1 sparse-checkout failure. All 9 pre-existing
`tests/js/*.mjs` pass.

## Still unverified (needs phone / browser, not this lane)

Ride feel and timing 1295→1205→church→strip at dawn/night; whether the
garage-shed church and barn-in-lot read as badly in 3D as in data; strip
frame rate with 353 placements in radius; guide arrow behaviour on the
asymmetric return legs; hazard arrival at the strip.

## Fix slice 2026-12-17 (phone held after crash fix)
Bike cruise 12 m/s (accel 4.2), bike-tier day 300 s; road router edges two-way
(symmetry asserted); first_light moved onto real church (1108.2,-1090.6);
1205 lot shifted to [146,-691]-[162,-675] clearing the barn; redrock landmark
re-anchored to its POI; guide gains church + strip legs (expeditions span
nights); base-house GLB/door/collision swapped in at 1205 via translated spec;
blueprint pickups render new loot-toolbox markers. Phone visual still verdict.
