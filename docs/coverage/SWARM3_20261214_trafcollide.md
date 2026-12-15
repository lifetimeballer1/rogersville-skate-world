# SWARM3 2026-12-14 — Traffic/ped building-collision absence

Scope: `web/game.js` at HEAD `93fc92e` (verified: `git rev-parse --short HEAD`
= `93fc92e`), read-only targeted audit. No code edited, no browser run.
Static sweeps below are mine over shipped `town.json` roads (510) +
building polygons = union of 2,557 OSM footprints and 2,439
`web/blender_buildings.json` rects (4,996 polys; runtime collider set is
~3,665 after `mergeBlenderCollision :2314-2325` keeps/drops — union is the
worst-case *visual* set, error ≤7 ghost drops). Thresholds: ped incursion
= offset point within 0.45 m of a polygon (Hollow radius, generous vs a
~0.3 m body radius); traffic = centre within 1.05 m (truck half-width) or
any body corner within 0.3 m.

## Verdict: SAFE-BY-GEOMETRY, NOT SAFE-BY-COLLISION — rare, concentrated, cheaply fixable at build/placement time; per-frame `pushOut` for traffic/peds is the *wrong* first fix

Traffic (12 cars) and peds (8 walkers) call `pushOut` **0 times** — confirmed
by grep: the only call sites are player (`:6347`, `:6362`) and Hollow
(`:6774`, `:6819`). What keeps them out of buildings today is not collision
but parametric paths: traffic centres ride road centrelines (`:1847-1848`),
peds ride centrelines offset 3.2 m (`:1948-1949`). Static sweeps quantify
how good that proxy is:

| Actor | Samples | Incursions | Where |
|---|---|---|---|
| Peds (1 m steps, both offset sides, all paths ≥40 m) | 398,488 | **172 (0.043%)** within 0.45 m, incl. distance 0 (inside) | ~6 clusters; worst are downtown-reachable (below) |
| Traffic centreline (2 m steps) | 112,592 | **25 samples** centre <1.05 m; 36 samples any truck corner <0.3 m | 3 clusters, all centreline-through-building data defects |
| Traffic junction/bend corners (452 bends >20°, centre at vertex, yaw = incoming/outgoing/bisector, truck 5.9×2.02 m) | 452 sites ×12 corner tests | **1 hit** (service-road bend, 85°, at 2828,−1999) | Junction turns are *not* a general risk |
| Ped ping-pong endpoints (both sides, all paths) | 1,676 | **0** | Endpoint clamp is safe; bends are not (below) |

9 of 2,557 OSM buildings have a vertex <3.2 m from a road centreline
(3 within 2 m) — that tail is the entire ped problem. The fix ranking is:
**S** mask bad edges/segments at build + clearance-check placements
(no per-frame cost, no jitter), **M** optional indexed-`pushOut` visual
clamp *after* the spatial-index slice lands, **L** lanes/mitered offsets +
source-data fixes. Naively adding today's linear-scan `pushOut` to
traffic/peds would add ~20 scans/tick (~73k bbox tests/tick daytime) to
fight parametric paths and jitter cars sideways on the long overlaps.

## Glossary (6)

- **Incursion** — an actor's body point inside, or within its radius of, a
  building polygon. Measured statically here; no runtime probe exists.
- **Parametric position** — traffic/ped `x,y` re-derived from a path
  parameter (`s` along an edge/path) every frame (`:1847-1848`, `:1948-1949`),
  not integrated state. Any positional correction applied to `x,y` is
  overwritten next frame unless re-applied or folded back into `s`.
- **Centreline overlap** — a road polyline segment that itself passes
  through a building footprint in source data, so *every* path-following
  actor incursions regardless of collision code. Root cause, not symptom.
- **Lateral jump** — ped offset direction is per-segment (`pedPointAt`
  `:1934-1942`); at a polyline bend the offset point teleports sideways
  between frames (position is never smoothed, only heading `:1953`).
- **Stateless reapply** — applying `pushOut` after the parametric position
  is computed, every frame, purely for rendering. Works, but on a long
  overlap the push is `bd + r` to the *nearest* edge (`:3825`) and flips
  direction at the polygon medial axis ⇒ visible jitter.
- **Clearance mask** — build-time filter: edges/segments whose minimum
  building distance is below actor radius + margin are excluded (or the
  ped's side flipped) before any actor is placed on them.

## Per-actor path audit (file:line, `web/game.js` HEAD `93fc92e`)

### Traffic — 12 cars, centreline graph, no lanes, no building collision

- Graph built from `town.roads` with 2 m vertex snapping (`:1637-1653`);
  only `path/footway/track` excluded (`:1655`) — **`service` roads included**,
  which is where two of the three centre clusters live. Deduped undirected
  edges (`:1664-1671`).
- `placeTrafficCar` (`:1684-1694`): position = lerp on edge, **no lateral
  lane offset** (comment at `:1803`: "Lanes do not exist in the centreline
  graph"). Both directions share the centreline; no car–car test exists.
- `updateTraffic` (`:1787-1900`): cruise 7–12 m/s (`:1754`), player-braking
  corridor only (`:1804-1825`); at nodes picks a random non-U-turn edge,
  dead-ends U-turn (`:1829-1842`); position re-derived from `s`
  (`:1845-1848`); yaw smoothed `exp(−dt·7)` (`:1851`) — the body sweeps
  through the turn while the centre pivots on the node, hence corner sweep
  above (1/452 bends with a corner hit). Respawn `>900 m` for 20 s →
  `randomEdgeNear(300–500 m, 80 tries)` → `placeTrafficCar` with **no
  clearance check** (`:1854-1867`); init placement likewise (`:1766`,
  first 4 cars biased ahead of spawn `:1727-1763`).
- Only interaction is pushing the *player* out of the car's oriented box
  (`:1871-1884`) — applied to `player.x/y` with no subsequent building
  retest that tick (player `pushOut` runs earlier in `update`, so a
  car-push into a wall embeds the player for ≤1 frame).
- Hidden and not updated in survival (`:6483-6487`) — zero risk there.

### Peds — 8 walkers, fixed-side 3.2 m offset, ping-pong, no collision

- `PED_OFFSET = 3.2`, `PED_SPEED = 1.4` (`:1906`); paths = roads with
  cum-length ≥40 m, same highway exclusions (`:1912-1932`);
  `pedPathsDowntown` = paths whose closest point is ≤500 m from the
  downtown anchor (`:1930`), fallback to all paths if <8 (`:1931`).
- Offset uses the **canonical segment perp × fixed per-ped `side`**
  (`±1` by index parity, `:2009`, applied `:1948-1949`) — by design
  ping-ponging keeps the same sidewalk (`:1946-1947` comment), and the
  endpoint sweep confirms 0 endpoint incursions. But there is **no
  per-path side choice**: whichever side a ped is born on is its side for
  life, on every road, including condo frontages 2.7 m from the centreline.
- Position recomputed from `s` each frame (`applyPedTransform :1944-1955`);
  at bends the offset jumps laterally (measured: 1,070 vertex-sides >1 m,
  258 >2 m, max 6.05 m at Joyce Court 231,−2121) — a one-frame sideways
  teleport that can land inside a corner building even when both segments
  are individually clear (38 vertex outbound points <0.45 m townwide, most
  on the straight overlap segments below).
- `updatePedestrians` (`:2033-2051`): ping-pong clamp at path ends
  (`:2040-2041`); **freezes, gait included, within 2.5 m of the player**
  (`:2038`) — a ped stopped mid-incursion stands inside the wall at full
  visibility. Relocate `>700 m`/20 s → random point on **any** path
  200–400 m ahead, no clearance check (`:1964-1980`); init likewise
  (`:2018` spawn road +35 m; `:2021-2022` random downtown at 15–85%).
- Runs in **all** modes including survival nights (`:6488` unconditional).

### Hollow — the exception: real `pushOut`, three gaps

- Spawn ring 24–38 m (`:6768-6771`) → finite-ground check → **one**
  `pushOut(x, y, 0.5)` (`:6774-6775`), no retest: an inside-push can land
  in a second footprint or still inside (the extension case the
  spatial-index spec §3.2 already flags). Chase: straight-line seek at
  2.6–3.8 m/s (`:6812-6818`) then `pushOut(e.x, e.y, 0.45)` (`:6819-6820`) —
  stateful `x,y`, so the push persists; this part is correct.
- **No separation exists at HEAD** (no pairwise code in `update :6781-6836`;
  the hollowfix spec's separation pass is unapplied). So the brief's
  "Hollow-separation pushes into walls" is a *future-spec* risk, not current
  code: today Hollow coincident-stack (minPair ≈0 per hollowfix §2), and
  every one independently `pushOut`s to the same wall-face point. If
  separation lands *before* `pushOut` without the repair retest, pairs will
  pin/oscillate at faces (hollowfix pass-4 problem, already specced).
- Hollow never calls `pushOutExtra` (`:3836`, entrance barricades/burned
  car): the comment at `:6729` ("a closed gate or fence stops them") is true
  for base fences (they enter `town.buildings` tail `:4528-4544`) but
  **false for entrance set pieces** — Hollow walk through the barricade car.
  Player gets both (`:6347` + `:6362`); Hollow gets buildings only.
- Hit test is centre-distance `d < 1.35` (`:6828`) with no wall between
  actors: Hollow pinned 0.45 m from a 0.3 m fence face + player flush on
  the far side puts centres ≈1.35 m apart — a through-fence hit is
  geometrically borderline-reachable (unmeasured in browser; flag, don't assert).

### Static parked cars — placed, never collided

`placeCars :1589-1618` stamps `svCars()` records at data coordinates
(`:1608`) with asphalt pads (`:1611-1612`) but adds **no collider** to
`town.buildings` and has no update. The player skates through parked cars;
whether any pad overlaps a footprint is a data question outside this lane,
noted because they are the only other "traffic" bodies in the world.

## Worst-case incursion scenarios (ranked by reachability × visibility)

1. **US-72 strip frontage peds (downtown, opening view).** Offset points
   at distance 0 inside buildings around (2074,−2665…−2708) and
   (2145,−2703) on unnamed service/frontage roads — inside the 500 m
   downtown ped pool, near spawn. A heel-side ped walks *through* a
   storefront/parking structure for metres, ping-ponging past it forever.
   Highest priority: this is the first thing a player sees a ped do.
2. **Cedar Street frontage (2606,−2230, bldg vertex 2.69 m from centre).**
   Ped on the building side at 3.2 m offset is ~0.5 m inside the face —
   shoulders/head clip the wall the whole block. Rolling Brook Drive
   (2245,−2893, vertex 2.00 m) is worse: ~1.2 m inside.
3. **Turner Lane centreline-through-building (1109,−1077…−1101 inside
   `osm#2556 glb/authored/umc-51-turner-lindsey`, ≥24 m stretch).** Both
   traffic centre *and* both ped offsets are inside the polygon — a
   source-data defect. Reachable only via ped relocate (any-path pool,
   `:1969`) or traffic respawn (`:1858`) if the player travels ~1.6 km
   from spawn; low probability per roll, certain over a long enough
   session. Any late `pushOut` clamp here produces medial-axis jitter —
   this segment must be masked/fixed in data, not clamped.
4. **Service road at (4015,−3169) (bldg vertex 1.81 m).** Traffic centre and
   ped offsets inside `osm#476` for ~8 m. Same class as (3), far east edge.
5. **Ped bend teleports (Joyce Court 231,−2121 jump 5.99 m; Lamoray Dr
   1833,−1993 jump 5.98 m).** Measured outbound points there are clear of
   buildings, but a 6 m one-frame lateral jump across a corner reads as a
   teleport and will cut through fences/yards at tighter bends (38 vertex
   outbound hits <0.45 m townwide include bend landings).
6. **Spawn/relocate rolls landing inside.** Ped init/relocate and traffic
   init/respawn pick uniformly with no clearance test (`:1766`, `:1858-1861`,
   `:1971-1979`, `:2021-2022`): any bad segment above can also *birth* an
   actor inside a wall, where a ped then freezes inside it if the player
   happens to be within 2.5 m (`:2038`).
7. **Junction turns — the brief's prime suspect is nearly innocent.**
   1/452 bends >20° produced a truck-corner hit (service bend at
   2828,−1999, 85°). Setbacks mostly beat the 3.12 m corner radius
   (`√(2.95²+1.01²)`). Fixing junctions before (1)–(3) would be waste.
8. **Hollow at a fence face (survival night).** Coincident stacking at one
   `pushOut` equilibrium point + `d < 1.35` hit through a 0.3 m fence:
   plausible, unproven, and exactly the base-defense fantasy the game sells.

## Top 5 risks

1. **Naive `pushOut` wrecks parametric actors.** Positions are re-derived
   from `s` every frame; an unstored push either vanishes next frame or,
   if re-applied statelessly, jitters on long overlaps (scenario 3) and
   shoves cars off-road into yards. Collision for these actors must be
   applied to *path selection*, not fought per-frame.
2. **Cost before the spatial index.** +20 linear `pushOut` calls/tick
   (12 traffic + 8 peds) ≈ +73k bbox tests/tick — doubling today's night
   peak (`spatialindex §3.3`) for a cosmetic defect. Any M-slice is gated
   on the indexed `pushOut` landing first (then it's ~+90 tests/tick).
3. **Masking shrinks the ped pool.** `pedPathsDowntown` can be small
   (`:1930-1931` fallback exists for a reason); dropping whole paths for
   one bad segment may drop downtown density below the designed 8.
   Per-segment masking or per-path side-flip must be preferred over
   whole-path rejection, with a pool-count assert.
4. **Clamps mask data defects.** Turner Lane / service roads through
   footprints live in source data (`town.json`); a runtime clamp hides
   them until the next data rebuild reintroduces them elsewhere. The
   durable fix for centreline overlaps is `data/world/overrides.json`.
5. **Hollow ordering when separation lands.** Separation → `pushOut` →
   repair retest ordering (hollowfix) plus the missing `pushOutExtra`
   and single-pass spawn push (`:6774`) are survival-integrity issues
   (through-fence hits, barricade walk-through), unlike the cosmetic
   traffic/ped clips. Don't let the cheap ped fix consume the Hollow fix.

## Slices

### S — clearance mask + placement rejection (cheap clamp at build time; do first)
- At `buildTrafficGraph`/`buildPedPaths` time, compute per-edge /
  per-segment min distance to building polygons (reuse the build-time
  `Grid`/bboxes `:3402,3422`; actor radii: traffic 1.05 m + 0.3 margin,
  ped offset-point 0.45 m). Drop traffic edges below threshold (cars
  reroute via remaining graph; dead-end U-turn logic `:1833` already
  handles graph holes); for peds, **choose the clear side per path**
  (sample both offsets at build, store per-path side instead of per-ped
  parity `:2009`) and drop only segments bad on *both* sides (drop the
  path only if the bad fraction is high — assert pool ≥8 downtown).
- Placement rejection with the same distance fn: `placeTrafficCar`
  callers (`:1766`, `:1860`), `relocatePedestrian` (`:1971-1979`), ped
  init (`:2018`, `:2021`) retry ≤20 samples for a point ≥ radius+margin
  from all polygons; fall back to current behaviour after retries.
- Cost: build/placement only, zero per-tick. Kills scenarios 1–4 and 6
  for traffic and both-side peds. Does not fix bend jumps (5) or Hollow.

### M — indexed `pushOut` visual clamp (only after spatial-index slice)
- After the parametric position is computed (`:1848`, `:1949`) and before
  `applyTrafficTransform`/`applyPedTransform`, apply indexed
  `pushOut(x, y, r)` statelessly: ped `r=0.35` single probe; traffic
  centre probe `r=1.0` **plus** trigger-only corner probes (front/rear,
  player pattern `:6344-6347`) — if a corner hits but centre doesn't,
  displace by the corner push (documented approximation; corner hits are
  1/452 bends). S-mask remains primary; M is belt-and-braces for short
  clips and future data drift. Budget after index: +20 calls ≈ +90 bbox
  tests/tick (spatialindex §3.3 rates). Hollow: add `pushOutExtra` call
  and spawn retest loop (≤3 iterations) in the same slice — those are
  correctness, not cosmetic.

### L — lanes, mitered offsets, data fixes, Hollow separation order
- Right-hand lane offset for traffic (`±lane` by `dir`, ~1.8 m) — also
  fixes centreline car-vs-car pass-through, but re-tunes the player-brake
  corridor (`:1816` lat threshold) and near-miss box (`:1874`); own slice
  with junction proof. Ped mitered offset (vertex-averaged perp) kills
  lateral jumps. Source-data: fix Turner Lane/service centreline overlaps
  in `overrides.json` and regenerate. Hollow separation per hollowfix
  order (seek → separation → `pushOut`(+`pushOutExtra`) → repair retest).

## Proof bar

1. **Static sweep (binding, repeatable):** the audit method above as a
   script over shipped data — ped offset samples (1 m, both sides) with
   **0** points <0.45 m on *retained* paths/segments; traffic retained
   edges with **0** centre samples <1.35 m and **0** truck-corner samples
   <0.3 m (junction bisector sweep included). Print retained-pool counts
   (pedPathsDowntown ≥8, traffic edges near spawn >0) so masking can't
   silently empty the world.
2. **Runtime probe:** `window.__rsw` incursion counters — per tick,
   actors with `pushOut(x,y,r)[2]===true` at their *rendered* position
   (traffic centre r=1.0, ped r=0.35, Hollow r=0.45 already pushed);
   assert **0** over a 10-min soak: downtown idle (ped pool), scripted
   drives/walks past Cedar St, US-72 strip, Rolling Brook, plus a
   Turner Lane trek and 20 junction turns each direction. Desktop
   counters are supporting evidence; a phone spot-check of the US-72
   strip (opening view) is the acceptance view.
3. **Hollow wall test:** player flush against the far side of a closed
   base fence and of the entrance barricade; assert no `d<1.35` hit
   registers through either for 60 s of Hollow contact.
4. **No-regression counters:** ped downtime density (8 active), traffic
   respawn success rate, and player `pushOut` behaviour unchanged
   (spatialindex parity harness §5a stays green; M-slice calls counted
   separately from player calls).

---
Skipped: no browser/device run (lane); runtime collider count (~3,665)
taken from `SWARM3_20261214_spatialindex.md` §1, not re-measured;
downtown-anchor distance for clusters estimated from Town Hall area —
the S-slice build-time mask must use the runtime anchor (`:3431-3432`);
parked-car pad/footprint overlap not audited (no colliders exist to audit).
