# SWARM3 2026-12-14 — survival entrance barricade audit

Scope: junction `rogersville-world` only, game HEAD `93fc92e` (verified this
pass: `git rev-parse --short HEAD` = `93fc92e` "boss batch1"). Read-only;
no browser run, no code edits (cloud/light lane). Line refs are HEAD
`93fc92e`. Sources: `web/game.js`, `web/entrance.js`, plus sibling lanes
`trafcollide` (Hollow never calls `pushOutExtra`) and `physics`
(0.8 m barrier vs step size) — both re-verified against the code below,
with one arithmetic correction to the physics lane (§3).

## Verdict: FAIL for Hollow (the actor the barricade exists to stop), PASS head-on for the player, cosmetic FAIL for traffic/peds in skate mode

The entrance is a 4-collider wall the player collides with and Hollow
ignores. `extraColliders` (`game.js:2409`, filled `game.js:6908` from
`entrance.js:212,230`) is tested only in the player path
(`game.js:6360-6372`). Hollow calls building `pushOut` only
(`game.js:6774` spawn, `:6819` chase) — the comment at `:6729` ("a closed
gate or fence stops them") is true for base fences (they join
`town.buildings`) and **false for the entrance set piece**: Hollow
walk straight through the jersey barriers and the burned car, from
either side, at any speed. Their step is tiny (≤3.8 m/s × 0.05 s cap =
0.19 m, `game.js:6812,6915`), so this is a missing call, not tunneling.

Player tunneling is real only at corners. Raw barrier thickness is
0.8 m (`entrance.js:212`, half-extents 0.4×1.5) vs a capped car step of
1.375 m (`game.js:6220` v ≤ 22×1.25, `:6915` dt ≤ 0.05; 0.92 m at
30 fps). But the endpoint test expands the box by the sample radius:
effective width 0.8+2r = 2.65 m (car r=0.925, `game.js:6343`) / 1.4 m
(skate r=0.3 floor), and a car presents a 3-sample train
(`game.js:6344`, offsets ±1.525 m) — a full head-on pass in one step is
impossible at HEAD. Diagonal clips at the wall ends (north end
y=-2408, burned-car south end y=-2422.3) have arbitrarily thin chords
and can still skip: corner tunneling, same class as buildings.

Spawn is geometrically clear but has **no gameplay protection**: the
spawn point (1500,-2405, `entrance.js:19`) sits 39.6 m west of the
barrier face, and survival starts at dawn with the swarm cleared
(`game.js:5872,5874`). Nothing grants grace after that: no
invuln/grace symbol exists in `web/` (grep: only per-Hollow attack
`hitCd`, `game.js:6779,6827-6829`). Hollow spawn in a 24-38 m ring
around the player (`game.js:6768-6771`) with one building-only push
(`:6774-6775`) — near the barricade that ring overlaps the entrance
footprints, and a Hollow born inside one is never pushed out of it.

## Glossary (6)

- **Extra collider** — a `{pts}` convex footprint in `extraColliders`
  (`game.js:2409`), populated only by entrance pieces
  (`entrance.js:153-160,212,230`); tested by `pushOutExtra`
  (`game.js:3836-3872`), whose own comment says "push the player" (`:3834`).
- **Skate gap** — the intended passable slot south of the burned car
  (`entrance.js:215-216`); also the only route a correctly-collided
  Hollow could take.
- **Slot** — the unintended 0.5 m collider gap between jersey 3
  (south face y=-2417.2) and the burned car (north face y=-2417.7):
  too narrow for any body circle (skate Ø0.6, Hollow Ø0.9) but exactly
  where the US-72 centreline passes (roadY -2417.5, `entrance.js:198`).
- **Inside-case eject** — `pushOutExtra` when the centre is inside:
  push = nearest-edge distance + r, away from that edge
  (`game.js:3866`). A Hollow spawned mid-footprint can eject to the
  *far* (town) side without ever crossing.
- **Spawn-under-pressure** — a Hollow ring spawn (24-38 m,
  `game.js:6769`) landing inside/near the barricade while the player
  is pinned against it, so contact (`d<1.35`, `game.js:6828`) is
  seconds away with no grace window.
- **Parametric actor** — traffic/peds whose x,y are re-derived from a
  path parameter each frame (`game.js:1847-1848,1948-1949`); a push
  applied to x,y vanishes next frame unless folded back or re-applied
  statelessly (trafcollide lane).

## Entrance geometry (computed, `entrance.js:207-230`)

| Piece | Collider (x × y, m) | Notes |
|---|---|---|
| Jersey barriers ×3 (`:212`, hx 0.4, hy 1.5, at y -2409.5/-2412.6/-2415.7) | x 1539.6-1540.4; y -2411.0…-2408.0, -2414.1…-2411.1, -2417.2…-2414.2 | Adjacent barriers overlap 0.1 m ⇒ continuous wall y -2408.0…-2417.2 (9.2 m) |
| Burned car (`:230`, hx 0.95, hy 2.3, at y -2420.0) | x 1539.05-1540.95; y -2422.3…-2417.7 | 0.5 m slot north of it (above); skate gap south of it (`:215-216`) |
| Sign posts, quarantine board, bridge sign (`:190-194,248-249,265`) | **none** | Visual only; colliders are pushed only at `:212,230` |

Barricade line x≈1540 (`ENTRANCE.barricadeX`, `entrance.js:22`); spawn
(1500,-2405,h=1.885) heads east-southeast (unit 0.95,-0.31,
`game.js:6327-6329`) straight at the wall, 40 m away.

## Per-actor collider matrix (HEAD `93fc92e`)

Call-site grep for `pushOut(`/`pushOutExtra(` in `web/game.js` returns
exactly four sites: player buildings `:6347`, player extras `:6362`,
Hollow spawn `:6774`, Hollow chase `:6819`. Everything else is ✗.

| Actor | Buildings `pushOut` | Entrance `pushOutExtra` | Movement / step | Spawn placement | Through the wall? |
|---|---|---|---|---|---|
| **Player** (skate→car) | ✓ 3 samples/frame (`:6343-6353`, r=`max(0.3,w/2)`) | ✓ same 3 samples, gated `extraColliders.length` (`:6360-6372`); bail/halve on hit (`:6368-6371`) | Stateful x,y; move-then-test endpoint (`:6328-6329`→`:6347`); v≤maxV×1.25 (`:6220`), dt≤0.05 (`:6915`) | Fixed point, no push check (`:6689-6694`); point itself is clear (39.6 m from face) | Head-on: no (effective 1.4/2.65 m > step 0.5/1.375 m). Corner/end diagonal: yes, possible (§3) |
| **Hollow** | ✓ spawn r=0.5 single pass (`:6774-6775`), chase r=0.45 (`:6819-6820`) | ✗ **never called** — comment `:6729` claims otherwise for fences | Stateful x,y, straight seek 2.6-3.8 m/s (`:6812-6818`), step ≤0.19 m — tunneling impossible, walk-through certain | Ring 24-38 m (`:6768-6771`), finite-ground reject (`:6772-6773`), one building push, **no retest, no extra test** | **Yes, always**, from either side; also spawns inside footprints unpushed when player is within 38 m of the line |
| **Traffic cars** (12) | ✗ 0 calls | ✗ 0 calls; position re-derived from edge `s` (`:1845-1852`), placed by `placeTrafficCar` (`:1684-1694`, no lateral offset) | Parametric; cruise 7-12 m/s; US-72 graph edge crosses x=1540 (only path/footway/track excluded, `:1655`) | Respawn `randomEdgeNear` no clearance check (`:1858-1863`) | In survival: moot — hidden & not updated (`:6483-6487`). In skate mode: **yes** — centre threads the 0.5 m slot, body (half-width ≥1.0 m) clips jersey 3 and car every crossing. Entrance is built unconditionally (`:6970-6978,6870`) |
| **Peds** (8) | ✗ 0 calls | ✗ 0 calls; offset point re-derived (`:1948-1949`, `PED_OFFSET=3.2` `:1906`) | Parametric ping-pong; runs in **all** modes incl. survival (`:6488` unconditional); freezes <2.5 m from player (`:2038`) | Init/relocate no clearance check (trafcollide lane) | Conditional: US-72 ped paths (≥40 m, `:1916,1925`) offset ±3.2 m from centre (-2417.5) land at y≈-2414.3 (inside jersey 3) / -2420.7 (inside car) at x=1540 — reachable via relocate when the player is near the entrance |

Hit-through-wall note: Hollow contact is centre-distance `d<1.35`
(`game.js:6828`) with no wall test — but today Hollow simply crosses,
so the hit is "legitimate." If `pushOutExtra` is added, flush pinning
puts centres 1.55 m apart at a jersey (Hollow west face 1539.15,
skate player east face 1540.7) and 2.65 m at the car — both >1.35, so
entrance through-hits close automatically (unlike the 0.3 m base
fence case in trafcollide).

## Top 5 risks

1. **The barricade is a decoy for its intended threat.** Hollow ignore
   it entirely (`:6819` buildings-only); a player who shelters behind
   the jerseys at the entrance — the first set piece the game teaches
   — gets walked through. This is the survival-defence fantasy broken
   at spawn, not a cosmetic clip.
2. **Spawn-under-pressure with no grace.** Night falls at day01≥0.8
   (`game.js:106,6782`): 192 s on Day 1 (`:98-105`). A player who
   lingers at the entrance spawn meets ring spawns at 24 m that can
   birth *inside* the car/jersey footprint (ring overlaps the wall
   whenever the player is within 38 m of x=1540); `hitCd=0` at birth
   (`:6779`) means first contact is an instant -10 hp (`:6830`) with
   only ring distance (~6.3 s at max Hollow speed) as de-facto grace.
   The inside-case eject (`:3866`) can also pop such a Hollow to the
   town side, skipping the wall entirely even after fix S.
3. **Player corner tunneling (physics lane, corrected).** Head-on is
   safe at HEAD (radius expansion + sample train), but the north end
   (y=-2408), the jersey-car slot, and the car's south end admit
   arbitrarily thin diagonal chords; at ≤30 fps (car step 0.92 m) a
   corner can be skipped with no bail. Reports will read "drove
   through the barricade" while head-on tests pass.
4. **Skate-mode traffic/peds drive through a set piece that only
   exists for survival.** `initSurvival` runs unconditionally
   (`:6978`), so the entrance meshes render in timed mode while
   traffic (hidden only in survival, `:6483-6487`) crosses x=1540 on
   US-72 every pass, and peds relocate onto US-72 offsets that land
   inside the footprints. Any per-frame push fix fights parametric
   position (`game.js` re-derives x,y from `s`); the fix belongs in
   path masking or in not building the entrance outside survival.
5. **Naive fix pins Hollow at the face.** Straight-line seek
   (`:6816-6818`) + radial push-out has no steering around ends: with
   `pushOutExtra` added, Hollow will grind on the jersey/car faces
   (and in the 0.5 m slot pocket) rather than route through the south
   skate gap — visually "stuck on the invisa-wall" unless the slot is
   closed or widened deliberately. Pinning is still better than
   walk-through, but price it as behaviour, not a free win.

## Slices

### S — Hollow gets `pushOutExtra`, spawn retest (do first, ~6 lines)
- Chase: after `pushOut(e.x,e.y,0.45)` (`:6819-6820`) apply
  `pushOutExtra(e.x,e.y,0.45)` and add it (`:6820` pattern). Spawn:
  after the building push (`:6774-6775`) apply `pushOutExtra(x,y,0.5)`,
  then **retest buildings once** (inside-eject can land in a second
  footprint); if still hitting either, reject and retry the ring
  angle (≤8 tries) instead of spawning — rejection beats eject for
  the inside-case (§risk 2). Cost: ≤3 extra linear scans over 4
  colliders per Hollow per tick, negligible; `pushOutExtra` bbox is
  recomputed per call (`:3841-3847`) but n=4.
- Accept the face-pinning behaviour for now (risk 5); do not add
  steering in this slice.

### M — close the tunneling corner + decide the skate-mode entrance
- Reuse the physics/substep lane's S slice (substep the
  move+collide core) or add swept sampling only for `pushOutExtra`
  (≤`r/2` increments along the player's frame step, 3 samples):
  closes end/corner skips without touching building collision.
- Gate the entrance by mode: either build/show it only in survival
  (move `createEntrance`/`extraColliders.push` `:6870,6908` behind
  `state.survival`, restore mesh visibility on mode switch), or mask
  the traffic-graph edge and ped segments crossing x=1540 at build
  time (trafcollide S-mask pattern). Pick one; silently rendering it
  in skate mode is the bug.
- Resolve the 0.5 m slot explicitly: extend jersey 3 or the car
  collider to close it (wall reads continuous), or widen to ≥0.9 m
  and treat it as a second gap. Decide in data (`entrance.js:207,230`),
  not by accident of centreline placement.

### L — route Hollow around the wall, lanes, spawn policy
- Hollow gap routing: steer seek around the wall ends / through the
  south skate gap (waypoint at (1540,-2424) when segment player↔Hollow
  crosses the wall span), so fixed Hollow threaten the gap instead of
  pinning — pairs with the hollowfix separation order
  (seek → separation → `pushOut`(+`pushOutExtra`) → repair retest).
- Spawn policy: exclusion radius (no ring spawn inside any collider,
  buildings or extra, verified after pushes) + a short player grace
  after survival start/respawn if design wants one — currently none
  exists; any grace is a design decision, not a bugfix.
- Traffic lanes/mitered ped offsets per trafcollide L, if the
  skate-mode entrance stays.

## Proof bar (spawn-under-pressure scenarios are binding)

Static predictions today: P1, P2, P6 FAIL by construction (no call
site); P4 head-on PASS, corner FAIL expected; P5 FAIL in skate mode.
All need runtime counters (`window.__rsw` already exposes `pushOut`,
`pushOutExtra`, `town` — `game.js:2419-2422`); assert per scenario,
60 s+ each, desktop counters supporting, phone spot-check acceptance:

1. **P1 Wall integrity, both directions.** Player parked 2 m east of
   the jerseys, Hollow wave west of the wall (and mirrored): assert no
   Hollow centre crosses the wall band x∈[1539.05,1540.95],
   y∈[-2422.3,-2408] except via y<-2422.75 (south gap) or
   y>-2407.55 (north end); assert no `d<1.35` hit through the wall.
2. **P2 Spawn-under-pressure.** Player idle at the entrance spawn
   (1500,-2405) and again flush east of the barricade; force
   day01→0.8 (`SWARM_NIGHT_AT`, probe-settable survival day exists
   `game.js:5247-5253`). Assert every ring spawn lands with
   `pushOut` and `pushOutExtra` both clean at its *born* position,
   ≥24 m from player, and player health untouched until a Hollow
   legally reaches contact range through a gap.
3. **P3 Inside-footprint injection.** Teleport a Hollow to jersey
   centre (1540,-2412.6) and car centre (1540,-2420): after S, assert
   it is rejected/repositioned **west** of the wall (never ejected
   east), and never stands inside a footprint for a rendered frame.
4. **P4 Player speed×fps matrix.** Skate + car × dt {1/120, 1/60,
   1/30, 0.05-cap steady} × approaches {head-on jersey, head-on car,
   45° at north end y=-2408, through the slot, around car south end}:
   assert final position never beyond the far face without a hit,
   identical bail/damage outcome across dt rows.
5. **P5 Skate-mode crossing.** Timed mode, scripted traffic/ped
   passes over US-72 x=1540: incursion counter (rendered position
   inside any extra footprint, Hollow-style probe r=body) = 0 — via
   mode-gating or masking from slice M; survival mode unchanged
   (traffic hidden `:6483-6487`, peds masked or clamped).
6. **P6 No-regression.** Player building collision parity (spatial
   index harness if landed), Hollow chase speed/cap unchanged
   (`:6792,6812`), entrance draw calls unchanged, spawn point still
   reached on survival start (`:6689-6694`).

---
Skipped: no browser/device run (lane), so P1-P6 are code-derived
predictions, not observed failures; road width at the south skate gap
not measured from `town.json` (gap width asserted only from
`entrance.js:215-216` comment + collider extents); sign/quarantine/
bridge posts have no colliders at all — noted, not counted as
barricade risk; base-fence through-hit geometry is trafcollide's,
reused here only for the entrance numbers.
