# SWARM3 2026-12-14 — Hollow `pushOutExtra` wiring + entrance spawn rejection spec

Scope: junction `rogersville-world` only, game HEAD `93fc92e` (verified this pass:
`git rev-parse HEAD` = `93fc92e5f54d…`). Cloud/light: no browser, no code edits.
Diff snippets below are **NOT applied**. Barricade lane S sibling:
`SWARM3_20261214_barricade.md` (entrance geometry, P1–P6 defined there).
Spawn-rejection sibling: `SWARM3_20261214_hollowfix.md` §1.4/§2.2 (base-perimeter
rejection + separation pass order) — this spec plugs into that loop, it does not
duplicate it. Entrance-specific here: the 4 extra footprints, not fence rectangles.

## Verdict: SPEC READY — 2 small slices (S1 chase wiring, S2 spawn rejection) + 1 mode gate

Hollow exits the wall through a missing call, not tunneling: chase calls building-only
`pushOut` (`web/game.js:6819`, step ≤3.8 m/s × dt≤0.05 = 0.19 m) and spawn applies one
building push (`:6774-6775`) with no extra-footprint test, so a ring candidate born
inside a jersey/car footprint is never resolved. The fix the barricade lane asked for
(adjoining `pushOutExtra`, retest, reject-if-still-hit) is correct in shape; this spec
fixes the two things it left open: **pass order against separation/buildings** (§3)
and **reject-don't-eject at spawn**, because `pushOutExtra`'s inside-case eject
(`:3866`) exits through the *nearest* edge — from a jersey centre that is east, into
town, skipping the wall (§4). Pin-on-face is accepted behaviour, not a defect to
steer around in S (§3.2). The entrance also needs a mode gate: it is built and
visible in every mode today while traffic (hidden only in survival, `:6483-6487`)
threads its 0.5 m jersey/car slot on US-72 (§5).

## Glossary (6)

- **Extra collider** — `{pts}` footprint in `extraColliders` (`game.js:2409`), filled
  once at `initSurvival` (`:6908`) from `entrance.colliders`: 3 jerseys
  (`web/entrance.js:212`, hx 0.4 hy 1.5 at y −2409.5/−2412.6/−2415.7, x 1539.6–1540.4)
  + burned car (`:230`, hx 0.95 hy 2.3 at y −2420, x 1539.05–1540.95).
- **Born-inside** — a Hollow whose ring candidate (24–38 m, `:6768-6771`) lands inside
  an extra footprint (or within r of it) while the player is near the wall.
- **Inside-eject** — `pushOutExtra` when the centre is inside: push = nearest-edge
  distance + r, away from that edge (`:3866`). At a jersey centre the east edge ties/
  wins the nearest-edge scan (pts order `:155-158`), ejecting town-side.
- **Pin-on-face** — straight seek (`:6816-6818`) into a face: radial push cancels the
  normal component each tick; Hollow slides tangentially along the face and stops
  opposite the player. Accepted S behaviour (§3.2).
- **Jersey slot** — 0.5 m collider gap, jersey 3 south face y −2417.2 to car north
  face y −2417.7; US-72 centreline (roadY −2417.5, `entrance.js:198`) passes through
  it. Too narrow for any body (Hollow Ø0.9); a pocket mouth, not a passage.
- **Mode gate** — entrance meshes visible and `extraColliders` live iff survival,
  coupled so skate mode has neither a visible barricade nor an invisible wall (§5).

## 1. Actor–collider audit (HEAD `93fc92e`, `web/game.js` unless noted)

Exactly four `pushOut`/`pushOutExtra` call sites exist: player `:6347`, player-extra
`:6362`, Hollow spawn `:6774`, Hollow chase `:6819`.

| Actor | Buildings | Extras | Movement / spawn |
|---|---|---|---|
| Player | ✓ `:6347` (3 samples, r=`max(0.3,V.w/2)` `:6343-6344`) | ✓ `:6362`, gated `extraColliders.length` `:6360`; bail/halve `:6368-6371` | Stateful x,y, move-then-test; fixed spawn, clear of wall |
| Hollow | ✓ spawn r0.5 single pass `:6774-6775`; chase r0.45 `:6819-6820` | ✗ never — comment `:6729` ("closed gate stops them") true for base fences (join `town.buildings`), false here | Straight seek 2.6–3.8 m/s `:6812-6818`, stop d≤0.9 `:6816`; ring 24–38 m `:6768-6771`, finite-ground reject `:6772-6773`, `hitCd=0` at birth `:6779` |
| Traffic (12) | ✗ | ✗; hidden + not updated in survival `:6483-6487`, `updateTraffic` only otherwise `:6486` | Parametric (position re-derived per frame, barricade lane) — a push would vanish next frame |
| Peds (8) | ✗ | ✗; `updatePedestrians(dt)` unconditional `:6488` | Parametric; US-72 offsets land inside jersey/car footprints (barricade lane) — survival-mode clip remains even after §5 |

`pushOutExtra` itself (`:3836-3872`) is a full building-equivalent resolver over
`extraColliders`: per-call bbox recompute (`:3841-3847`), `pointInPoly` inside test
(`:3850`, helper `:3791`), nearest-edge push (`:3861-3868`). n=4, so cost is noise
(≤18 Hollow × 2 rounds × 4 polys/tick worst case).

Through-wall hit check after wiring: flush pin puts centres 1.55 m apart at a jersey
(Hollow west x 1539.15; skate player east x 1540.7) and 2.65 m at the car — both
> hit range d<1.35 (`:6828`), so no through-wall hit at the slot mouth either
(slot-mouth pin dx 1.55, dy ≤0.25 ⇒ ≥1.57). Entrance through-hits close automatically.

## 2. Coordination contract with hollowfix (merge, don't nest)

hollowfix §1.4 already specifies a 12-retry spawn loop (`insideBasePerimeter` reject,
ring preserved) and §2.2 a pass order (seek → separation → `pushOut` → repair →
recomputed-d hit). This spec adds **one predicate** to that loop and **one pass** to
that order. If hollowfix has not landed, S1/S2 below stand alone; if it has, they fold
in — never run two nested 12-loops (24 rolls, worse trace churn; retries consume
`aiRnd` rolls only on rejection, hollowfix §3.1 caveat applies).

Final Hollow tick order (both specs combined):
`perimeter-eject (hollowfix 0, if landed) → seek → separation → buildings → extras →
repair (separation 1 iter + buildings/extras for moved Hollow) → render, hit with
recomputed d`. Collision-clean is preferred over separation-clean at a wall face:
sep spread along a face is tangential, so repair rarely re-violates; where it does,
the last word is the collider pass.

## 3. S1 — chase wiring (do first, ~6 lines)

```js
// NOT APPLIED — inside the :6813 enemy loop, replaces :6819-6820
const pb = pushOut(e.x, e.y, 0.45);
if (pb[2]) { e.x += pb[0]; e.y += pb[1]; }
const pe = pushOutExtra(e.x, e.y, 0.45);
if (pe[2]) {
  e.x += pe[0]; e.y += pe[1];
  const pb2 = pushOut(e.x, e.y, 0.45);            // extras eject can land in a building
  if (pb2[2]) { e.x += pb2[0]; e.y += pb2[1]; }
}
```

- **Order: buildings → extras → buildings-retest-on-hit**, mirroring the player
  (`:6347` then `:6362`). The retest fires only when extras hit (rare, entrance-local),
  so the common tick costs one 4-poly scan. No second extras pass: entrance footprints
  don't overlap buildings, and a second building push cannot re-enter an extra in
  practice; if proof P1 shows oscillation at the car/building gap, bound it at 2 rounds
  (B→E→B→E) rather than looping to convergence.
- In hollowfix's restructure this whole block is pass 3 (after separation), and the
  pass-4 repair re-runs the same block for moved enemies only.
- **Inside-guard (recommended, part of S1):** the block above inherits inside-eject.
  Natural play cannot tunnel inside (step 0.19 m < 0.8 m jersey / 1.9 m car), so inside
  states arrive only via spawn (S2 prevents), teleport, or a separation-repair bug.
  Guard cheaply with the pre-seek side: store `e.px = e.x` before `:6817`; if
  `pointInPoly(e.x, e.y, c.pts)` for any extra, exit through the face on the `px` side
  (west face − r if `px` west of the box, east if east; `px` inside the box ⇒ west —
  canonical threat axis is outside→town). ~8 lines. Without the guard, teleport P3
  ejects east and fails; with it, P3 passes and the guard also covers repair-bug entry.
  Boss may defer the guard to L — then P3's teleport subcase is documented-fail, not
  silently dropped.

### 3.2 Pin-on-face acceptance (explicit)

No steering in S. Head-on Hollow pin at x = face − 0.45, slide along the face toward
the player's latitude, and round the north end (y > −2408) or the south skate gap
(y < −2422.3) only when the player's position pulls them there tangentially. The
0.5 m jersey slot becomes a pin pocket at its west mouth — Hollow grind there instead
of passing; that reads as "blocked", which is the barricade working, not a bug.
Route-through-gap steering (waypoint at (1540,−2424) when seek segment crosses the
wall span) is slice L, priced separately (§6).

## 4. S2 — spawn rejection vs entrance footprints (never eject at birth)

```js
// NOT APPLIED — replaces the single-roll head of spawn() :6767-6780; folds into
// hollowfix §1.4 loop if landed (one loop, union predicate):
function spawn() {
  for (let attempt = 0; attempt < 12; attempt++) {
    const ang = Math.random() * Math.PI * 2;          // aiRnd() if hollowfix H0 landed
    const rad = 24 + Math.random() * 14;
    let x = player.x + Math.cos(ang) * rad, y = player.y + Math.sin(ang) * rad;
    if (!Number.isFinite(groundHeight(x, y))) continue;
    const pb = pushOut(x, y, 0.5);
    if (pb[2]) { x += pb[0]; y += pb[1]; }            // building push may move candidate INTO an extra
    if (pushOutExtra(x, y, 0.5)[2]) continue;         // REJECT — do not apply the push (no east eject)
    // if (insideBasePerimeter(x, y)) continue;       // hollowfix §1.4, same loop
    const g = makeHollow(); /* …existing :6776-6779… */ return;
  }
  // exhausted: place nothing. update() sets spawnT = 4.5 unconditionally (:6794),
  // so exhaustion defers ~4.5 s and retries next tick — same shape as today's
  // finite-ground fail (:6773). No fallback eject, no ring-breaking placement.
}
```

Design points:
- **Reject, don't resolve.** Applying `pushOutExtra` at birth risks east eject
  (inside-case) and slot-pocket births; rejection preserves the 24–38 m ring contract
  (accepted spawns are still ≥24 m out) and costs one reroll. Exhaustion probability
  is negligible: worst case (player flush at the wall) the 4 footprints subtend
  ≲20% of ring angles ⇒ 12 retries fail ≈ 0.2¹².
- **Test after the building push**, at spawn radius 0.5 (not chase 0.45): the building
  push can displace a candidate into a footprint, and 0.5 keeps a born-clear margin.
  `pushOutExtra(...)[2]` is used as a pure hit test — its delta is discarded.
- **12 attempts shared** with hollowfix's perimeter rejection (single loop, union
  predicate). Attempts consume RNG rolls only on rejection.
- Cap/clock unchanged: cap `min(18, 3+day·2)` `:6792`, interval 4.5 s `:6794`.

## 5. Mode gate — entrance visible/live only in survival (slice M, coupled)

Today `initSurvival()` runs unconditionally at town load (`:6978`, `:6870`) and the
entrance group is never hidden, while its colliders gate only on
`extraColliders.length` (`:6360`): in skate mode the barricade renders, traffic
threads the jersey slot every US-72 pass, and the player collides with a set piece
that exists for a mode they're not in. Visual/collider state must move together —
hiding meshes alone leaves an invisible wall; clearing colliders alone leaves a
walk-through visual.

```js
// NOT APPLIED — mirror the loot visibility pattern (:5877 show / :5962 hide)
const entranceGroup = () => survival && survival.entrance && survival.entrance.group;
// initSurvival (:6908): keep colliders OUT of extraColliders; set group.visible=false.
// startSurvivalMode (:5877 neighbour): entranceGroup().visible = true;
//   extraColliders.length = 0; extraColliders.push(...survival.entrance.colliders);
// stopSurvivalMode (:5962 neighbour): entranceGroup().visible = false;
//   extraColliders.length = 0;
```

- Player extras pass (`:6360`) and new Hollow passes need **no** mode check: empty
  list = no-op, exactly as today pre-init. Traffic in skate then crosses x=1540
  through empty road — no slot threading, no parametric-push fight.
- Tradeoff (boss call): the town sign (`entrance.js:172-194`) also hides in skate.
  If the sign must stay, split a barricade subgroup in `createEntrance` and gate
  only jerseys+car (meshes + their 4 colliders); sign/bridge boards have no
  colliders today and can stay visible in all modes. Default spec: gate the whole
  group (smallest diff); subgroup split is the upgrade.
- **Survival peds remain** (`:6488` unconditional): ped offsets inside footprints
  still clip the visible jerseys in survival. Not fixed by the gate — slice L
  masks ped segments crossing the barricade band in survival (trafcollide pattern)
  or freezes peds within the band. P5 below asserts peds explicitly so this isn't lost.

## 6. Top risks

1. **Pin/slot grind reads as abuse.** Dozens of Hollow stacked on the west face
   (no separation if hollowfix hasn't landed) or grinding in the slot pocket —
   correct blocking, ugly show. Mitigated only by hollowfix separation (L-wave
   ordering) + optional gap steering later; S1 alone ships the grind knowingly.
2. **Inside-eject east skip** if the §3 guard is deferred and any non-spawn path
   (teleport/harness, repair bug, future spawn-distance change) puts a centre
   inside: nearest-edge exit can cross to town side with no crossing event.
   Spawn path is safe regardless (reject, §4).
3. **Mode-gate visual regression:** hiding the whole entrance in skate removes the
   town-limit sign from timed runs; and if a future mode toggle misses one of the
   two coupled writes (visible XOR colliders), invisible-wall or ghost-wall returns.
   P5 asserts both halves.
4. **Survival ped clip survives the gate** (§5): peds are the one actor still
   inside footprints in survival. If boss wants zero incursion, ped masking must
   join M, not L.
5. **B↔E oscillation** near any future extra/building adjacency: bounded by the
   single retest (S1) — accept residual penetration over an unbounded alternation.
   Entrance is isolated from buildings today, so this is latent.
6. **Spawn suppression near the wall:** a player camping flush at the barricade
   rejects ~20% of rolls; with 12 retries that's invisible, but if ring radius or
   wall width ever changes, exhaustion deferrals (4.5 s each, `:6794`) quietly
   thin the wave. Count rejections in P2 (§7) so it can't creep unnoticed.

## 7. Slice order

1. **S1 chase wiring** (+retest, +inside-guard) — ~14 lines in `web/game.js`
   `createSwarm` only. Passes P1; P3 needs the guard.
2. **S2 spawn rejection** — fold extra predicate into hollowfix §1.4 loop (or standalone
   loop above). Passes P2/P3-spawn. Land S1+S2 together: S1 without S2 still births
   Hollow inside footprints where S1's eject then misbehaves.
3. **M mode gate** — visibility+colliders coupled (§5), whole-group default.
   Passes P5 (traffic half). Slot decision (close 0.5 m gap in `entrance.js` data vs
   widen to a second gap) is a boss data call bundled here; default: close it —
   wall reads continuous, pocket grind disappears, skate gap south stays the route.
4. **L (later, separate lanes):** Hollow gap steering via south waypoint; survival
   ped masking; separation interplay if hollowfix order changes.

## 8. Proof bar (P1–P6, barricade scenarios — binding)

Static predictions today: P1/P2/P3/P5 FAIL by construction; P4 head-on PASS,
corner FAIL (barricade lane); P6 PASS. All runtime: counters via `window.__rsw`
(`pushOut`, `pushOutExtra`, `town` exposed `:2419-2422`), 60 s+ per scenario,
desktop supporting, phone spot-check acceptance.

1. **P1 Wall integrity, both directions.** Player parked 2 m east of jerseys,
   Hollow wave west (and mirrored): no centre crosses band x∈[1539.05,1540.95],
   y∈[−2422.3,−2408] except via y<−2422.75 (south gap) or y>−2407.55 (north end);
   no d<1.35 hit through wall. Pins at face−0.45 expected and accepted.
2. **P2 Spawn-under-pressure.** Player idle at entrance spawn (1500,−2405) and flush
   east of barricade; force night (`SWARM_NIGHT_AT :6782`, probe day `:5896`):
   every born Hollow has `pushOut` and `pushOutExtra` both clean at birth, ≥24 m
   from player; rejection counter logged (risk 6); health untouched until legal
   contact through a gap.
3. **P3 Inside-footprint injection.** (a) Spawn-path: force ring candidates at jersey
   centre (1540,−2412.6) and car centre (1540,−2420) — all rejected/rerolled, none
   born east. (b) Chase teleport to same centres: with inside-guard, exits **west**
   within 1 tick, never stands inside a footprint for a rendered frame; without the
   guard this subcase is expected-fail (§3) and must be reported as such.
4. **P4 Player parity.** Skate+car × dt {1/120,1/60,1/30,0.05-cap} × approaches
   {head-on jersey/car, 45° north end, slot, car south end}: outcomes identical to
   pre-change for the player (S1/S2 touch Hollow only; M changes skate-mode player
   outcome at the wall by design — no bail, no stop — assert that explicitly).
5. **P5 Mode crossing.** Timed/skate: scripted traffic + ped passes over US-72
   x=1540 — rendered incursion into any extra footprint = 0, and player drives/
   skates through the (hidden) barricade line with no hit. Survival: traffic
   hidden (`:6483-6487`), peds counted separately — incursion 0 only if ped
   masking lands in M; otherwise reported as the known §5 residual.
6. **P6 No-regression.** Hollow cap/speed unchanged (`:6792`,`:6812`), spawn interval
   4.5 s (`:6794`), survival spawn point reached (`:6689-6694`), separation
   minPair ≥0.60 if hollowfix landed (coords with its S8 rerun), entrance draw
   calls unchanged in survival, `aiMs` swarm p95 ≤0.5 ms at cap 18 in an
   S9-style cluster run (extra passes are ≤36 4-poly scans/tick).

---
Skipped: no browser/device run (lane), so P1–P6 are code-derived predictions;
road width at the south skate gap not measured from `town.json` (gap asserted from
`entrance.js:215-216` + collider extents only); sign/quarantine/bridge posts have no
colliders — noted, not counted. Unresolved boss calls: inside-guard in S1 or defer
to L (§3); whole-group vs barricade-subgroup mode gate (§5); close vs widen the
0.5 m slot (§7-M). Risk: all numbers are predictions from `93fc92e` pending P1–P6 runs.
