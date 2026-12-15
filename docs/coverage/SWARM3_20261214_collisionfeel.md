# SWARM3 — Collision feel audit (2026-12-14)

Scope: player/vehicle vs building rects (`pushOut`), corner snagging, wall
sliding, rect-vs-visual offsets from pulled frontage, vehicle scrape/stop,
props/trees pass-through. Code read only; no edits, no browser run.

Heads: prompt named game code `85415a4`; junction HEAD was `a2ffe75`.
`git diff 85415a4..HEAD -- web/game.js web/blender_buildings.json` is empty
(the extra commit touches only docs/storyboard), so all findings apply to both.

Files: `web/game.js`, `web/blender_buildings.json` (shape stats below),
`web/entrance.js` colliders, `web/base.js` footprint (via game.js tail).

## Verdict

**CONDITIONAL PASS on the solver, NOT READY on feel (amber).**
The core is better than most hand-rolled versions: `pushOut` tests the true
polygon (nearest edge point, inside/outside aware), not its AABB, and Blender
rects are merged to "follow what is drawn" with the pulled-frontage ghosts
explicitly dropped. Sliding even emerges geometrically. What will *feel*
wrong in play is everything around that core: any contact halves speed every
frame and bails above 4.2 m/s (so a graze sticks instead of sliding), the kept
OSM set double-collides with the Blender set (invisible protrusions), vehicle
corners poke ~0.4 m past the collision capsule, and parked cars/trees/poles
have no colliders at all.

## Glossary (6)

- **Push-out** — after a move, translate the body along the contact normal by
  the penetration amount so it just touches the obstacle (`pushOut`, game.js:3801).
- **Penetration depth** — how far the circle centre is past an edge (outside:
  `r - bd`; inside: `bd + r`, game.js:3823-24), where `bd` is distance to the
  nearest polygon edge point.
- **Sliding** — tangential motion along a wall survives contact while the
  normal component is cancelled; needs velocity projection, not just position
  correction, to feel right.
- **Corner snag** — catching on a convex corner (or wedging in a concave one)
  on a path that should pass or slide around it.
- **Tunnelling** — a discrete step jumps clean over a thin collider so no
  sample ever registers overlap (no sweep/substep in `pushOut`).
- **Ghost wall** — collision where nothing is drawn (dropped OSM ring,
  oversized parcel, or an OSM edge protruding past the GLB visual).

## Data shape: `blender_buildings.json`

- One key, `rects`: **2,439 polygons**, from GLB connected components
  (`tools/extract_blender_buildings.py`, game.js:2229).
- Vertex counts: 2,099 quads (4), 173×5, 162×6, rest up to 14 — so "rects"
  are really arbitrary footprint polygons; `pushOut` honours the true shape.
- Size: smallest bbox dimension min 2.2 m, p5 3.3 m, median 4.9 m; median
  bbox area 29.7 m². No sub-metre slivers — buildings are hard to tunnel
  through at capped dt (see below), thin *extras* are the risk, not these.
- **1,939 bbox-overlapping pairs** among the 2,439 (grid-counted): many are
  split components of one mass. They enter collision as separate polygons
  and are resolved sequentially in one pass (risk 5).

## Collision-path audit, per actor

### Path/wheel player (skate, bike, foot-speed survival)
Integrate `x += fx*v*dt` (6317-19), clamp to town bounds+120 m (6323-30,
also `v *= 0.7`), then sample circles along heading: `r = max(0.3, V.w/2)`
— skate 0.30 (board is 0.26 wide, game.js:198), bike 0.35 — at offsets
`[-len/2+r, 0, len/2-r]` when long (6332-34). Each sample's push is applied
immediately, so sample 2 is tested at the corrected position (6337-43):
a one-pass iteration, not convergence. Then `pushOutExtra` for entrance
barricades/burned car (6350-62).

### Cars (sedan/pickup/SUV/ATV + variants, VEH 201-22)
Same path, 3 circles of `r = w/2` (0.93–1.03 m) centred on the long axis at
±(len/2 − r). That is a **capsule**, not the visual rectangle: side-to-side
coverage is exact, but each visual corner sits `(r, r)` from its end circle,
i.e. **0.414r ≈ 0.38–0.42 m outside the collision shape**. Angled
nose/tail-first, the mesh visibly clips a wall the solver thinks is clear;
square-on, contact is correct. Turning sweeps only endpoints per frame.

### Hit response (all player vehicles) — the feel problem
Any sample hit ⇒ `player.v *= 0.5` that frame, and `bail()` if `v > 4.2`
unless grinding (6344-47). While scraping along a wall at 45°, contact
repeats every frame, so speed halves per frame and the board/car creeps to
a stop instead of sliding; heading is never adjusted and no
normal/tangential split exists. A light corner brush at 4.3 m/s bails the
same as a head-on at 22. The extra-collider block (6358-61) reuses the same
`hitAny` flag without resetting it, so a building hit can be penalised
twice (halve again, possibly bail) even if no extra collider touched.

### Night swarm (Hollow)
Single circle r=0.45 (6809) and spawn push r=0.5 (6764), direct chase
velocity toward the player, no pathfinding. `town.buildings` only — base
pieces included (they are appended to the same arrays) but entrance
`extraColliders` are not, so they walk through barricades. Sliding emerges
positionally, but against a building between it and the player it will pin
and jitter on the far wall; no actor-vs-actor separation anywhere.

### Traffic cars
Not `pushOut` against buildings at all: graph-constrained
(1786-1851). Player interaction is two-part and notably better tuned than
the building path: a forward braking corridor with speed-scaled gap
profiles (1793-1823, stop gaps 1.2/2.0 m), then an oriented-box snap
`hl = halfLen+0.35, hw = 1.35` fixed for every car type (1873-82) —
`bail()` if player speed > 3 regardless of closing speed. The snap is a
teleport to the box face (preserving the other axis, so axis-aligned
slides work, diagonal corner cases pop). Curve: `hw` 1.35 vs a 2.02 m-wide
pickup (half 1.01) + margin is generous laterally, slightly tight vs the
halved-length+0.35 longitudinally.

### Base pieces / gates (survival building)
Appended as a tail of `town.buildings/buildingBB`, stripped by array
identity on rebuild (4518-44); walk-through types and open gates get no
rect (4535-37). Same pushOut feel, including the halve/bail response —
relevant since base play is on foot at low speed, mostly below bail.

### Camera (plan-view only)
Ray/clamp against **AABB** `buildingBB` expanded 0.45 m (6584-6615), min
allowed back 0.85 m, plus an inward snap for the smoothed camera
(6643-48). Conservative for rotated buildings: their AABB corners block
the camera in empty air. No heights — a low fence rect pulls the camera
as much as a tower. Feel item, not a correctness bug.

### Props, trees, parked cars — pass-through
Nothing outside `town.buildings` + `extraColliders` collides. The Blender
map's parked fleet (game.js:2336), trees (heavy-signature instancing,
2327-32), poles and signs are GLB meshes with **no exported colliders** —
`blender_buildings.json` has only the `rects` key. Procedural placement
guards keep props >11 m from buildings and >8 m from road centrelines
(2644-49, AGENTS.md), so pass-through is mostly over lawns, but driving
through a parked car or a trunk is fully visible. Entrance set pieces are
the honourable exception: real box colliders (entrance.js:153-60, 212,
~0.8 m barriers — the thinnest colliders in the game).

### Frame-step safety
`dt` capped at 0.05 s (6905), **no substeps, no sweep**. Worst steps:
car 22 m/s → 1.1 m/frame vs smallest building dimension 2.2 m (safe);
skate 8 m/s → 0.4 m/frame vs r=0.15…0.30 circles and 0.8 m entrance
barriers (a diagonal corner-crossing can skip a sample). `pushOut`
iterates **all** buildings per sample (3803) — 3 samples/frame for the
player plus every swarm actor — so frame drops both slow the sim and
widen steps exactly when tunnelling risk rises. A `Grid` already exists
for placement (3401-20) but pushOut does not use it.

## Top 5 snag / mismatch risks

1. **Double collision set = invisible protrusions.** `mergeBlenderCollision`
   keeps an OSM footprint if its bbox overlaps a Blender rect expanded by
   3 m (2294-95, kept at 2313-15) and then appends *every* Blender rect
   (2321-24). Where the OSM polygon extends past the GLB visual, the player
   stops at air. The code already fights the worst case — five pulled
   frontage rings (~50 m toward Co91, 2234-42, sigs at 2277-83) and two
   undrawn parcels gated by area>3000 m², ratio>4, centre>15 m (2306-07) —
   but every smaller mismatch passes both filters. `collisionDropped` is
   exposed for inspection (2318) yet nothing reports the kept-set overlap
   error.
2. **Contact kills sliding.** Halve-speed-per-contact-frame + bail over
   4.2 m/s with no normal-velocity projection (6344-47), doubled penalty
   via shared `hitAny` (6350-62). Expected feel: wall-grind slows to a
   crawl within ~5 frames and any >4.2 m/s brush bails. This is the
   single biggest "collision feel" defect and the cheapest to fix.
3. **Vehicle capsule corner poke.** 3-circle capsule vs rectangular body
   (6332-34; dims 201-06): visual corners protrude 0.38–0.42 m past
   collision when yawed. Cars will clip corners they "should" hit late,
   and players will read it as snagging-then-clipping inconsistency,
   worst on the pickup (r=1.01).
4. **No colliders for parked cars, trees, poles.** Pass-through is total
   for everything in the GLB except buildings (3801/3835 are the only
   tests; json has no prop key). Most noticeable: driving through parked
   cars on the road edge and through tree trunks off-road.
5. **Overlapping rects resolved in one sequential pass.** 1,939
   bbox-overlapping Blender pairs plus kept-OSM overlaps; each polygon
   pushes along its own nearest edge and earlier polygons are never
   revisited (3803-27). At shared seams the inside-case jump (`bd + r`)
   can eject the circle into the neighbour rect, producing seam jitter,
   corner pocketing, or a stuck creep where two pushes alternate.
   (Runner-up: AABB camera clamp, 6595 — early block in rotated-building
   corners.)

## Tuning slices

**Small (one PR each, constants only)**
- **Slide-aware hit response:** split velocity at contact — cancel/reflect
  only the normal component scaled by impact speed; tangential keeps
  ~85–100%. Bail only when normal impact speed exceeds a threshold
  (e.g. >6 m/s), scrape = speed loss proportional to normal component.
  Reset `hitAny` before `pushOutExtra`.
- **Debug exposure:** publish `pushOut`, `town.buildings/buildingBB` on
  `window.__rsw` (one line) so the proof harness below can run headless.

**Medium**
- **Kill the double set:** inside terrain, collide with Blender rects
  only; keep OSM only outside terrain. The frontage/parcel special cases
  (2277-2312) then become deletable safety nets. Report kept/dropped
  counts and worst OSM-vs-rect edge offset before/after.
- **Vehicle corners:** 5 samples (add quarter-length circles) cuts corner
  poke from 0.414r to ≲0.1r for ~zero cost; or true OBB-vs-polygon if the
  harness shows side-swipe cases matter.
- **Prop colliders v2:** extend `blender_buildings.json` (or a sibling
  file) with parked-car OBBs and trunk circles (r≈0.3) from the same GLB
  pass; feed `pushOutExtra`. Decide explicitly which small props stay
  pass-through.

**Large**
- **Substep + iterate:** integrate movement in steps ≤ r/2 (skate ≤0.15 m)
  and run pushOut to convergence (2–3 passes, early-out on zero push);
  back it with the existing `Grid` so substeps stay cheap. Fixes seam
  fights and thin-extra tunnelling together.
- **Unified solver:** one OBB/circle-vs-polygon contact routine with a
  deepest-penetration normal shared by player, swarm, and traffic snap —
  replacing the 3-circle, single-circle, and box-teleport variants.

## Proof bar (scripted, before tuning is called done)

Harness: headless Node script extracting `pushOut`/`pointInPoly` (pure —
needs only `town.buildings/buildingBB`, game.js:3790-3830) seeded from the
real `blender_buildings.json` + the merge rules, driving synthetic actors
at fixed dt=1/60 and 1/20 (the 0.05 cap case). No browser needed.

1. **Wall slide:** 45° approach into a long rect wall at 10 m/s (car) and
   6 m/s (skate), heading held 2 s. Pass: tangential travel ≥70% of the
   no-wall run, speed ≥80% of entry after 1 s of contact, no bail,
   no residual penetration at any sample.
2. **Corner pass:** convex corner at 30°/45°/60°, lateral offsets
   −0.2/+0.0/+0.2 m around exact-touch, both directions and reversed.
   Pass: no frame with speed <80% of entry (no snag), visual-corner
   penetration = 0 for cars (today's 0.4 m poke must show as a measured
   number before the fix, ~0 after).
3. **Head-on settle:** perpendicular at 3 and 8 m/s. Pass: stops with
   centre exactly r from the edge (±2 cm) within 0.5 s, no jitter,
   no oscillation across the seam cases (pick an overlapping-pair rect).
4. **Seam run:** drive parallel along a shared edge of an overlapping
   Blender pair. Pass: lateral deviation ≤5 cm frame-to-frame, completes
   the run without sticking.
5. **Props:** scripted line through one GLB parked car and one tree trunk
   position. Pass = the *decided* behaviour (collide-stop/slide, or an
   explicit documented pass-through) — measured, not assumed.
6. **Numbers on record:** before/after table for (1)-(4) speeds and
   penetrations, plus `collisionDropped`/kept counts from the merge, so
   the medium-slice dedupe can be judged against the small-slice baseline.
