# SWARM3 2026-12-14 — Junction driving experience (cloud/light audit)

Scope: **turning at intersections** — sightlines, turn radius vs road widths,
traffic conflict points, ped crossings, stop behaviour, junction camera
swings on a phone. Junction *surfaces* are the roads lane
(`SWARM3_20261214_roads.md`); generic AI avoidance specs are
`SWARM2_20261214_ai_scenarios.md` (S2–S6). This lane owns what the driver
feels and sees *in the turn*. No browser, Blender, or code edits.

Evidence: `web/game.js` traffic `:1619-1899`, peds `:1901-2050`, drive model
`:6180-6245`, collision `:6332-6362`, camera `:6556-6673`, road paint
`:3458-3473`; `src/rogersville_world/blender_scene.py` hero junction
builders (Bank×Lee `:7976-8057`, Wheeler signals `:7345-7372`, downtown
markings `:10028-10118`); current data re-inventoried from `town.json` /
`data/world/roads.json` (methods below). Junction HEAD `a2ffe75`
(docs-only over the brief's game-code HEAD `85415a4`).

## Verdict

**FAIL as a driving system; the player can always get round, traffic
cannot.** The town has 408 traffic-graph junction nodes (66 within 420 m
of Town Hall), and every one is driven the same wrong way: ambient cars
run the **centreline in both directions, at 7–12 m/s, with no lane, no
yield, no stop, and no car–car check of any kind**, choosing a random
non-U-turn arm at the node. Conflict points that a real junction solves
with lanes, markings, and priority are collapsed to a single centreline
point that any number of cars may occupy at once — they pass *through*
each other (the SWARM2 S2/S3 prediction, still uncoded). The player
survives junctions only by exploiting two artefacts: a crawl-pivot turn
(~2 m radius in a 5.9 m pickup) and a pose-copy camera that whips to
heading. Stop signs, stop bars, ladder crosswalks, yield teeth, and the
Wheeler traffic signals **exist only as static Blender geometry** — the
shipped web game draws none of them, enforces none of them, and its
pedestrians never cross a road at all. Nothing here needs new map data:
the graph, the braking profile, and the paint helpers already exist;
they are just not connected at junctions.

## Glossary (6)

- **Stub** — one arm of a junction (a way-end at the cluster = 1 stub, an
  interior pass = 2). Tee = 3 stubs, cross = 4, continuation = 2.
- **Conflict point** — trajectory crossing/merging/diverging point: 9 per
  tee, 32 per cross in conventional two-way geometry. Here all collapse
  into the graph node plus head-on centreline edges (below).
- **Sight triangle** — the corner area that must stay clear so a driver
  on one arm can see a vehicle approaching on the other; sized by
  approach speed × perception/braking time, not by a fixed offset.
- **Turn radius (drive model)** — `v / turnRate`, with
  `turnRate = turn × min(1,|v|/3.2) × dropoff` (`game.js:6219-6222`);
  constant below 3.2 m/s, dropoff-cut above it for car categories.
- **Crawl pivot** — the ≤3.2 m/s regime where radius is constant at
  ~1.9–2.1 m for cars: a crew-cab rotates inside its own length.
- **Stop line / mouth** — the bar behind the crosswalk on a terminating
  (tee) arm, 8 m out (13.5 m at trunk mouths) in the Blender builder
  (`blender_scene.py:10096-10115`); the point a yielding driver waits at.

## Junction inventory / types (from current data)

Recomputed 2026-12-14, coincident-vertex clusters <0.5 m over the 510
records of `town.json` (= `data/world/roads.json` pieces; the older
`ROAD_CONNECT_AUDIT.md:94-117` counted 899 junctions over 803 raw OSM
ways including out-of-corridor extent — different denominator, same
shape: mostly tees). The shipped game's own graph (2 m vertex snap,
path/footway/track excluded, replicated exactly) is the driving-relevant
denominator:

| Inventory | Count |
|---|---|
| Junctions <0.5 m (tee / cross / continuation / multi) | 488 = 382 / 41 / 64 / 1 |
| Traffic-graph junction nodes (degree ≥3, 2 m snap) | **408** = 372×deg3, 35×deg4, 1×deg5 |
| …within 420 m of Town Hall (downtown core) | 66 |
| Junctions involving trunk/primary/secondary | 120 (88 tee, 17 cross, 15 cont.) |
| Min-angle <45° (acute/skew) / 45–75° / 75–105° / >105° | 30 / 96 / 302 / 60 |

Top highway combinations: residential-only 121, service-only 118,
residential+service 73, residential+trunk 29, service+trunk 25,
residential+tertiary 20, primary+residential 16. Web carriageway widths
(`ROAD_W`, `game.js:235-238`; US-72 forced 17 m, `:2736`): trunk 17,
primary 11, secondary 9, tertiary 7.5, residential 6.5, service 4 m.
Sharpest driving cases (town coords): US-72 kink, 11° at (1117,−2287);
Lauderdale Co 55×559, 15° (1949,305); Lee×Rose tee, 25° (739,−1660 — a
hero junction with Blender stop signs); Ada×Church×College skew cross,
~50° (2702,−2326). Hero set for the proof bar: Wheeler×US-72 cross
(2285,−1692, Blender signals), Bank×Lee (2518.9,−2559.8, Blender
stop bars/yield teeth), Lee×Rose/Adams, Coleman×Turner Lindsey,
Haraway×TL cross (706,−841).

## Top 5 driving risks

### R1 — No lanes, no yield, no stop: traffic conflicts are resolved by overlap

Cars are placed and advanced purely on centrelines
(`placeTrafficCar` interpolates the edge, `dir` ±1, `:1683-1693`), so
opposing cars on an edge are head-on on the same line. `updateTraffic`
projects **only the player** into a braking profile (`:1793-1824`; its
own comment: "Lanes do not exist in the centreline graph, so this is
brake-only", `:1802`). There is no car–car term, no junction-occupancy
check, and no speed reduction by junction class or angle: cruise
7–12 m/s (`:1753`) is held from the trunk to a 4 m service stub, and at a
node the choice is uniform random among non-U-turn arms (`:1831-1840`).
Dead ends reverse in place (`dir *= −1`, `:1832-1834`). Conventional
conflict accounting gives 372×9 + 35×32 ≈ **4,468 conflict points** on
the traffic graph; the implementation realises them as one shared node
point plus 22,110 bidirectional centreline edges. Two cars arriving
simultaneously from perpendicular arms, or meeting head-on mid-edge,
occupy the same space — the predicted SWARM2 S2/S3 failures, unchanged
at HEAD. Junction *entry* is also where the one existing brake profile
is weakest: it fires only for a target **ahead** of the smoothed heading
(`ahead > 0`, `:1808`, corridor half-width ≈1.35 m + target half-size),
so a car entering from the side arm is invisible to the profile until it
crosses into the corridor, and `car.dx/dy` snaps to the new edge
instantly at the node (`:1849`) while the body yaws over ~0.14 s
(`:1850`) — the braking corridor rotates 90° before the car visually
does.

### R2 — Player turn radius dwarfs the road; only the crawl pivot saves the turn

Computed from the drive model (`:6219-6222`, flat, no grade):

| Vehicle | Radius @3.2 m/s | @5 | @8 | @11 | @maxV |
|---|---|---|---|---|---|
| Sedan (22 m/s) | 2.0 m | 3.2 m | 5.4 m | 7.9 m | **21.0 m** |
| Pickup (21) | 2.1 m | 3.5 m | 5.9 m | 8.7 m | **21.7 m** |
| Bike (11) | 1.7 m | 2.6 m | 4.2 m | 5.8 m | 5.8 m |
| Skate (8) | 1.2 m | 1.9 m | 3.0 m | — | 3.0 m |

A sedan at cruise needs a 42 m diameter circle to turn: residential
carriageway is 6.5 m, service 4 m, even US-72 is 17 m. At a tee the car
cannot execute the turn inside the junction box above ~5 m/s; it must
either brake to a crawl (where the radius collapses to ~2 m and a 5.9 m
pickup pivots in less than its own length — handling lane's Risk 4) or
overshoot across the mouth into the far verge, where the 3-point
building push-out (`:6333-6346`, bail above 4.2 m/s) punishes the
overshoot as a crash. Acute junctions (30 under 45°, Lee×Rose 25°)
worsen every case: the useful opening is far narrower than the nominal
width. Stop behaviour at the mouth is actively hostile: holding brake
to *wait* at a junction latches reverse below 0.4 m/s (`:6201-6205`) and
the car creeps backward at up to 3.5 m/s with sign-flipped steering
(`:6219`); on the skateboard the same pedal is suppressed into a manual
above 2 m/s (`manualWanted`, `:6192-6193,6204`) — the board coasts into
the junction balancing instead of braking. There is no stop-sign
object, obligation, or penalty anywhere in the web build: the Blender
stop bars/signs (Bank×Lee, Lee×Rose/Adams, Coleman, Lurleen, Cherry —
`blender_scene.py:5291,8037-8050,10712,11058,11481`) and the Wheeler
signals (static lamp boxes, all three lit, `:7369-7372`) are geometry
in a GLB the web game never loads; the web road painter draws ribbons,
centre dashes on ≥9 m roads, and downtown sidewalks only (`:3463-3472`).

### R3 — Sightlines: no sight-triangle clearing anywhere in the shipped build

Every placement guard in both builders is *perpendicular distance from
one road*: web trees at `width/2 + 4.2…10.2 m` every 30 m, alternating
sides, rejected only within 11 m of a building (`:3715-3719`); US-72
frontage rows at 12 m off centreline (`:3771`); Blender props/trees
>8 m from a centreline (`blender_scene.py:4141` and passim). A tree
legally 9 m from its own road can sit squarely in the sight triangle of
the crossing arm. The only junction-aware clearance in the repo is
downtown-scoped: `_dt_clear` keeps props >12 m from junction centres
(`blender_scene.py:10086-10089`), but only for the named downtown
street set plus four hard-coded hero points (`:10030-10047`). Corner
buildings are OSM footprints in both builds — the occluder is the map
itself, and nothing trims it. The driver-side view makes it worse:
portrait phone hFOV is 28.7° (car) / 34.6° (skate) (camera lane §R2), so
a vehicle approaching on the side arm at 45°+ bearing is off-frame until
it is nearly in the junction; the minimap that could compensate renders
traffic as 2.5 px dots on a 700 m window (`:2058,2127-2133`) ≈4.7 m/px.
Net effect: junction entry is a guess at exactly the speeds (22 m/s
player, 7–12 m/s traffic) where stopping distance (car ~16 m from maxV)
exceeds the visible warning.

### R4 — Pedestrians never cross: there are no ped crossings to yield to

Peds walk a *single* road polyline at a fixed 3.2 m offset
(`PED_OFFSET`, `:1905,1947-1948`), ping-ponging at the path ends
(`:2039-2040`). They never turn at a junction, never traverse a
crosswalk, and never enter a carriageway — at path ends they reverse
mid-block or at a leaf. The offset itself misfits the network: 3.2 m is
the residential edge (half of 6.5 m) but puts peds 1.2 m *off* a 4 m
service road and mid-lane-adjacent on 17 m US-72 paths chosen by the
<40 m-length filter (`:1924`). Interaction is one-sided and radial: a
ped freezes (gait too) when the *player* is within 2.5 m (`:2037-2041`)
— no step-aside, no look, no push-out, so the player drives through the
frozen figure — and traffic cars never check peds at all (R1), so a ped
on a sidewalk beside a centreline car is safe only by the accident of
the 3.2 m offset. Blender's ladder crosswalks and stop bars at hero
junctions (`blender_scene.py:8037-8050,10091-10118`) therefore mark
crossings that no pedestrian in either build ever uses.

### R5 — Junction camera swings on the phone: heading-locked chase + step pull-in

The chase azimuth is `player.h + camLook.yaw` (`:6579`), damped at
k=7.5/s (`:6634`): angular lag ≈ ω/k is ~20° (skate, 2.7 rad/s) / ~8°
(car) in a flick turn, with chord-cutting on fast azimuth changes
(camera lane §R1). At a junction that lag is aimed at the worst target:
the player turns 90° while the camera is still looking down the arm
just left, and the cross arm — the one with the traffic — enters the
28.7° portrait frame last. Recentre (`yaw *= exp(−dt·0.9)` while
`v > 1`, `:6667`) then fights any deliberate look into the junction at
τ≈1.1 s with no deadband, so a player who drags to check the side arm
while rolling has the view pulled back mid-check. Pull-in adds a step:
corner buildings clamp `allowedBack` instantly (`:6614,6643-6648`) and
height is coupled to the clamped distance (`:6619`), so turning a
downtown corner pulses the camera inward and downward exactly where
the sightline is already poorest. Reversing out of a failed turn keeps
the heading-based look-ahead (`:6622-6627`) — the player backs *toward*
the lens with reversed steering (R2).

## Slices (reuse first; no new map data)

### S — constants + one precomputed set (traffic graph already built)

1. **Junction slow-down (traffic).** `buildTrafficGraph` returns
   `junctionsByNode` (degree ≥3 — computed there for free). In
   `updateTraffic`, when the car's remaining distance on the current
   edge to a junction node is <20 m, cap `target` at 4.5 m/s (2.5 m/s
   for min-angle <45° nodes — angle precomputed per node). One clamp,
   reuses the existing slew (`:1825`). Cars still conflict, but at
   survivable, visible speeds — and the player-as-obstacle profile gets
   the time it needs.
2. **Wait-at-the-mouth fix (player).** Reverse latch requires brake
   *held* 0.35 s below 0.4 m/s (one timer next to `revEngaged`,
   `:6201-6202`); skate manual requires brake held 0.25 s
   (`manualWanted`, `:6192`) so a tap brakes. Constants only; stopping
   at a junction stops staying stopped.
3. **Sightline rejection (web dressing).** Precompute junction nodes in
   JS from `town.roads` (2 m snap, as the graph does) and reject
   tree/light/sign placements within 12 m of a junction centre —
   generalising Blender's `_dt_clear` (`blender_scene.py:10086`) from
   downtown-only to all roads. Placement sites: `:3717-3719,3771-3774`.

### M — small structure, existing helpers

4. **Right-hand lane offset + junction yield (traffic).** Add the
   SWARM2 §2.1/§2.2 spec (per-car `lat`, oncoming engage → ±1.15 m,
   longitudinal brake generalised to other cars): with lanes, head-ons
   separate by 2.3 m and the junction becomes a crossing of two lanes,
   not one point. Add a node-occupancy yield on top: before an edge
   transition into a degree ≥3 node (`:1828-1841`), if another car is
   within the node box (half-widths of both arms + 2 m) on a crossing
   arm, hold at the stop line (stopGap profile, `:1818`) until clear.
   Priority: lower index / higher road class wins — deterministic, no
   new fields beyond `lat`/`stopT`.
5. **Ped crossing leg.** `buildPedPaths` stitches two roads sharing a
   junction vertex into one path whose middle segment crosses the
   carriageway at the stop-bar distance (8 m / 13.5 m trunk, per
   `blender_scene.py:10098`); offset interpolates across the road
   instead of fixed-side. Give 2 of 8 peds a crossing downtown. Cars
   brake for the crossing ped via M4's generalised profile (ped dims
   0.35 m, gap 2.0 m, a=2.2 — SWARM2 S4 numbers).
6. **Export junction markings to the web paint.** `export_web_town.py`
   emits per-junction stop arms (terminating arms of tees/crosses on
   tertiary+ roads, mirroring `:10110-10115`) and crosswalk centres;
   `game.js` draws them with the existing `Paint`/`lbox` helpers
   (`:3458-3473` pattern). Visual only in this slice — no enforcement
   until M4 gives traffic a reason to stop there.
7. **Junction camera softening.** Suppress recentre while
   `|steer|>0` or within 15 m of a junction node (reuse S3's set), and
   cap chase azimuth rate at ~1.4 rad/s in turns (one clamp on the
   `wantPos` azimuth before the lerp, `:6583` site). Phone-first:
   side-arm traffic reaches the frame before the turn completes.

### L — systems (only if S+M still read wrong on the phone)

8. **Junction controller.** Per-node reservation: one entering car at a
   time on conflicting movements, major-road priority, Wheeler×US-72
   signal phase (the physical signals already exist in Blender,
   `:7345-7372`). Replaces random-arm choice for traffic; player gains
   a readable right-of-way.
9. **Swept turns for traffic.** Replace the centreline kink at nodes
   with a radius arc (radius from arm angle + widths, entry/exit
   tangents), yaw from arc tangent — kills the kink-snap and the
   corner-cut clip on the 74 deg-2 bends deviating >45° (26 over 75°,
   max 154°, recomputed on the traffic graph).
10. **Sight-triangle audit in the data pipeline.** Per junction, per
    arm: clear sight distance along the crossing arm from the stop
    line, minus building/tree occluders from `town.json`; flag arms
    whose clear distance < player braking distance at that road's
    class speed (car ~16 m @22 m/s → flag <25 m urban). Output joins
    `junctions` export; fixes are footprint-aware corner trims, not
    guesses.

## Proof bar (scripted turn runs — determinism first, phone acceptance last)

Prereqs still missing (SWARM2 §1.0): seeded RNG + `__rsw.stepAi(dt)`
fixed-step harness; `tests/` has zero traffic/junction coverage today
(one `test_geo` junction-vertex assertion). Placement is by field
mutation (`__rsw.trafficCars`/`player` are exposed, `:1775,2419`).
Every run: seed `20261214`, dt=1/60, sample pose/speed/state per step
to CSV; pass bars below are post-slice targets, "today" column is the
traced prediction to confirm first.

| # | Scripted run | Pass bar | Today |
|---|---|---|---|
| T1 | **Player tee turn, acute:** sedan + pickup + skate, cruise approach 30 m out → Lee×Rose (739,−1660), steer at the stop line | Completes 90° (25°-skew) turn with body inside carriageway/arm mouths, zero `pushOut` building hits, exit on arm centreline ±1.5 m; entry speed at turn ≤6 m/s for cars (radius ≤3.5 m) | FAIL at cruise (radius 5–21 m overshoots); pass only via crawl pivot |
| T2 | **Player cross turn:** left turn US-72→Wheeler (2285,−1692) with one traffic car placed oncoming 60 m out @10 m/s | No box overlap; player yields or clears before conflict; traffic brakes to gap ≥1.2 m if player stalls in box | FAIL: traffic never yields; centreline head-on |
| T3 | **Traffic simultaneous arrival:** two cars placed on perpendicular arms into one deg-3 node, both @cruise, arrive within 0.5 s | Exactly one enters; other stops ≥1.2 m before node box; both clear ≤15 s; zero overlap steps (SWARM2 S2 box metric) | FAIL: both occupy node point; pass-through |
| T4 | **Traffic head-on pass** on the longest edge (SWARM2 S2 verbatim) | Lateral separation ≥2.0 m at crossing (M4 lanes) or one U-turn resolver ≤6 s, gap never <1.2 m | FAIL: centreline overlap |
| T5 | **Ped crossing:** M5 crossing ped at Bank×Lee (2518.9,−2559.8), car @10 m/s approaching crosswalk | Car reaches <0.5 m/s with box-edge↔ped gap ≥0.4 m before ped in box, or slows to ≤2 m/s and passes behind ped; zero overlap; ped completes crossing | N/A today (no crossing movement) — baseline: ped freeze-only vs player (S7) |
| T6 | **Stop-and-wait:** car brake-stops at a tee mouth stop line, brake held 3 s; skate brakes from 5 m/s toward same tee | Car creeps <0.5 m in 3 s (no reverse latch); skate stops within its braking distance with manual state = off during the tap | FAIL: reverse creep 3.5 m/s; skate manual-coast |
| T7 | **Traffic kink:** one car @cruise through the sharpest deg-2 bend (>75° dev) | Max yaw-vs-edge-direction error <20°; corner cut ≤0.5 m from centreline | FAIL predicted: position snaps, yaw τ≈0.14 s lags |
| T8 | **Phone junction pass (acceptance):** 390×844 portrait, timed run, car + skate, downtown loop through ≥6 junctions incl. Bank×Lee and Wheeler×US-72, screen-recorded | Side-arm traffic car enters frame ≥1.5 s before junction entry at cruise; camera azimuth lag ≤20° through the turn; player in frame 100% of turn frames; no pull-in step >0.3 m/frame at corners; driver reports "I could see/predict the turn" per junction; nausea <4/10; zero console errors | FAIL predicted (R3/R5): side traffic invisible until in junction |

Skipped: live browser/phone run (cloud/light) — every "today" above is
code-traced or recomputed from data, not measured; Blender GLB junction
geometry (roads lane). Risk: turn-radius figures assume flat ground and
the `:6219-6222` model exactly; DEM grade at specific junctions moves
them ±10–20% — T1/T2 CSVs on the real coords are the measurement, and
the 408-node inventory will drift if `town.json` is re-exported.
