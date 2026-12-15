# SWARM3 — Physics timestep & collision stability audit

- **Date / scope:** 2026-12-14, read-only audit of `web/game.js` (+ `web/entrance.js`
  collider sizes, `town.json` building footprints). No browser run, no code edits.
- **Audited HEAD:** `a2ffe75` in this junction checkout (the spawning brief said
  `85415a4`; `git rev-parse --short HEAD` here reports `a2ffe75` — line numbers
  below are for the tree actually read, 6696 lines / 306 KB).
- **Verdict: CONDITIONAL PASS.** No catastrophic dt-spike or instability path was
  found: the frame step is clamped, tab-hide pauses, and full-building
  through-tunneling at max speed is geometrically impossible at the clamp.
  The real exposure is **device-dependent physics**: endpoint-only collision at
  a 1.375 m worst-case step (corner/thin-collider tunneling, missed bails),
  slow-motion below 20 fps while the run clock stays real-time, and fps-dependent
  air-trick landing tolerances. Fine at 60/120 fps; sketchy for cars at ≤30 fps
  on a slow phone — which is the primary test target, so slice S below is the
  recommended minimum before calling physics "online-verified".

## Glossary (6)

1. **Variable dt** — each frame simulates `dt = seconds since last frame`, so
   step size follows the device's refresh rate / frame pacing.
2. **Fixed dt / substep** — simulate in equal chunks of e.g. 1/120 s regardless
   of frame rate (accumulator + repeated small steps); same result on every device.
3. **Explicit vs semi-implicit Euler** — explicit: position integrates the *old*
   velocity, then velocity updates. Semi-implicit: velocity updates first, then
   position uses the *new* velocity (more stable, slightly energy-adding).
4. **Tunneling** — a fast body moves farther than a collider is thick in one
   step, so endpoint-only tests never see it inside the collider.
5. **Swept (continuous) collision** — test the whole path segment old→new
   position against colliders, not just the endpoint.
6. **Dt clamp slow-motion** — capping `dt` at 0.05 s while real frames take
   longer means game time advances slower than real time (0.5× at 10 fps).

## Timestep audit (file:line, all `web/game.js` unless noted)

| Where | What | Finding |
|---|---|---|
| `frame()` 6902–6926 | `rawDt`, `dt=min(0.05,rawDt)`, `clockDt=min(rawDt,0.5)` (6904–6906); `update(dt,clockDt)` once per rAF (6912) | **Single variable step, no accumulator/substeps anywhere.** Below 20 fps the sim runs in slow-motion (see numbers). First frame safe: `(t-(last\|\|t))` → 0 (6904). |
| `frame()` 6909 | `fpsEma` from capped unclamped dt | Display-only; already fixed to not pin at 20 fps. OK. |
| `update()` 6145–6149 | early-return when `state.mode!=='play'` (and zeroes `player.v`) | Paused/title frames still refresh `last=t` (6910), so resume-after-pause has no spike. Good. |
| Timed clock 6156–6160 | `state.time -= clockDt` (real elapsed, cap 0.5 s) | **Mismatch:** physics uses capped `dt` (0.05), clock uses real time. At 10 fps the rider moves at 0.5× speed but the 2:00 timer runs full speed. |
| Survival cycle 6421–6424, swarm spawn 6783 | day cycle & Hollow spawn cadence use `clockDt`/`realDt`; Hollow *movement* uses `dt` (6807) | Same split: spawn cadence real-time, movement slow-mo below 20 fps. Day never stretches (comment 6421–6422) — intended, but note the asymmetry. |
| Speed clamp 6210 | `player.v=clamp(v,-maxRev, V.maxV*1.25)` | Effective maxima are 1.25× the table at 196–223: car/police/taxi **27.5 m/s**, pickup/farm 26.25, SUV/trail 25, ATV 22.5, e-bike 15, bike 13.75, skate/longboard 10. Downhill grade (6209) is what reaches the 1.25× band. |
| Grade 6185–6209 | samples `groundHeight` ±2 m along heading *before* moving; `v -= 9.81*grade*0.85*dt` grounded only | One stale sample per frame: at max step the sample window is up to 1.375 m behind the new position. 10% grade ⇒ 0.83 m/s² ⇒ Δv≈0.04 m/s per capped frame. No NaN guard needed locally — `groundHeight` falls back grid→DEM (6943–6946), but a NaN grade would poison `v` (clamp 6210 would then propagate NaN — `Math.min/max` with NaN ⇒ NaN; unverified path, `sampleGroundGrid` returns NaN only when the DEM fallback also fails to be finite). |
| Translation 6317–6319 | heading updated (6222, 6231), then `x+=fx*v*dt` | Semi-implicit (new `v`, incl. this frame's grade/brake) — stable and fine. |
| Air/trick 6294, 6310–6315 | `air+=airV*dt` **then** `airV-=9.81*dt`; land when `air<=0` | **Explicit Euler for height** (old velocity) while translation is semi-implicit — landing lags ~1 step (derived below). Landing is judged against a flat `air=0` datum, *before* the horizontal move (6318) and before `player.z=groundHeight(...)` (6480): terrain slope at touchdown is ignored, so on downhills you float past the visual ground then snap; on uphills you land late/high. Full-charge ollie: `airV=6.2` (6294), analytic airtime 1.26 s. |
| Spin/flip/shove 6231–6242, scoring 5447–5465 | spin 2.9 rad/s, flip 540°/s, shove 9 rad/s, all `*dt`; land tolerances: flip/shove within 1.0 rad (57°) of a completed turn (5450–5455), spin labels at 165°/330° (5463) | Integrals of constant rates are dt-exact, but *airtime* itself stretches ~1 step: extra spin ≈2.9·dt rad (8.3° at dt=0.05 vs 1.4° at 120 fps), extra flip ≈540°·dt (27° vs 4.5°). The 57° tolerance absorbs most of it; the 165° "180" label boundary is the fps-sensitive one. |
| Manual/wheelie 6264–6283 | explicit Euler on pitch/vel; noise up to 11.3 rad/s (1.8 Hz); stiff grows with `t` and `v` | Stable at dt≤0.05 (damping `exp(-0.45dt)` 6271), but balance difficulty/noise phase is sample-rate dependent; 1.8 Hz noise is well under Nyquist even at 20 fps, so this is feel variance, not aliasing blow-up. Combo tick `manual.t%1.2<dt` (6280) is dt-safe. |
| Player↔building 6332–6347, `pushOut` 3801–3830 | move first (6318), then test 3 body sample circles (front/mid/rear, `r=max(0.3,w/2)`) at the **endpoint only**; push out along nearest-edge normal, halved `v`, bail if `v>4.2` | **No swept test.** Endpoint-inside is handled correctly (push = `bd+r` outward, 3824), but an endpoint beyond the far face registers nothing. Sample spacing along a car (len 4.9, r 0.925): offsets ±1.53 m, circles overlap (⌀1.85) — longitudinal coverage is complete; lateral coverage is exactly `w`. The hole is purely *along-path*. |
| Player↔extras 6350–6362, `pushOutExtra` 3835–3871 | same endpoint method vs entrance colliders | Thin geometry exists: jersey barriers are 0.8 m thick × 3.0 m (`web/entrance.js:212`, half-extents 0.4×1.5), burned car 1.9×4.6 m (`entrance.js:230`). Thinnest targets in the game. |
| Player↔traffic 1874–1883 | endpoint AABB-in-car-frame test after traffic moves (1826) | Endpoint-only, but the box is long (halfLen+0.35 ≈ 2.8 m half-length); whole-car jumps impossible (see numbers), shallow side-clips at high relative speed can be skipped. Traffic itself substeps *graph edges* correctly (`while car.s>=e.len`, guard 8, 1828–1842) — the one place large steps are handled. |
| Grind capture 6365–6383 | endpoint within 0.9 m across / inside length, after the move | Endpoint-only: at a 1.375 m step a short spot can be jumped over entirely (no capture, no bail — forgiving, but fps-dependent). |
| Tab-hide 4078–4080 | `visibilitychange` → `pauseGame()` (5966) if playing | The refocus spike is covered three ways: pause + `dt` cap 0.05 + `clockDt` cap 0.5. Residual: no `blur`/`pagehide`/`freeze` listener exists (grep: none), and `resumeGame` (5978) does not reset `last` — safe today only because rAF keeps running while paused-visible and refreshes `last` (6910). A >0.5 s *visible* hitch while playing (GC, shader compile) charges the timer only 0.5 s regardless of real length (≤0.5 s/stall — negligible, and in the player's favour). |
| Visual smoothing 6496–6553, camera 6560+ | `1-exp(-dt*k)` lerps everywhere | Correctly frame-rate independent. The one place fps variance was already engineered out. |

## Numeric worst cases

Step distance = `v_effective × dt` (v_eff = 1.25× table max, line 6210):

| Case | 120 fps (dt .0083) | 60 fps (.0167) | 30 fps (.0333) | ≤20 fps (dt capped .05) |
|---|---|---|---|---|
| Car 27.5 m/s | 0.23 m | 0.46 m | **0.92 m** | **1.38 m** |
| Pickup 26.25 | 0.22 | 0.44 | 0.88 | 1.31 |
| Skate 10 m/s | 0.08 | 0.17 | 0.33 | 0.50 |
| Head-on vs traffic (cruise 7–12 m/s, 1753): closing 34.5–39.5 m/s | 0.29–0.33 | 0.58–0.66 | 1.15–1.32 | 1.73–1.98 m/frame relative |

Against collider thickness (thin→thick): jersey barrier **0.8 m** > skate step at
30 fps 0.33 m (safe) but < car steps at 30 fps and capped; burned car 1.9 m;
buildings: computed from `town.json` (2557 footprints) — thinnest
bounding-box depth is **2.7 m**, 1st percentile 4.6 m, median 12.4 m (bbox
overstates rotated-thin buildings, so treat 2.7 m as an upper bound on the
thinnest true depth). Consequences at the 1.375 m cap:

- **Whole-building through-tunneling: impossible** straight-on (2.7 m > 1.375 m
  + entry clearance). **Corner tunneling is not**: near a convex corner the
  chord through the footprint is arbitrarily thin, and a 0.92–1.38 m step can
  land past the corner having never been sampled inside — you cut the corner
  with no bail. At 30 fps (0.92 m) the same applies to corners; at 60 fps
  (0.46 m) only very tight diagonal clips.
- **Barrier (0.8 m):** car at 30 fps (0.92 m step) can clear it in one jump if
  it starts within ~0.1 m of the face; skateboard (0.5 m max step) cannot at
  any fps. Burned car (1.9 m) is safe from full jumps.
- **Air landing:** explicit-Euler height overshoot mid-air ≈ ½·g·t·dt
  (≈0.16 m at t=0.63 s, dt=0.05) and touchdown delayed ≈1 step vs analytic
  (50 ms at cap, 8 ms at 120 fps); final-step penetration below datum up to
  `|airV|·dt` ≈ 6.2×0.05 = 0.31 m is silently discarded (`landTrick` zeroes
  `air`, 5439). Net effect: identical inputs land measurably differently
  across devices; spin/flip bonuses inherit the ~1-step airtime stretch.
- **Below 20 fps (slow-motion):** sim-time rate = `20/fps` — 0.5× at 10 fps,
  0.25× at 5 fps — while the timed-run clock (6159) and survival day/spawn
  cadence (6424, 6783) run at real time (capped 0.5 s/frame). A 10 fps phone
  plays the 2:00 run at half rider speed. Step *distance* stays 1.375 m
  (cap), so collision risk does not grow below 20 fps — fairness does the
  damage instead.

## Top 5 risks

1. **Corner/thin-collider tunneling at car speed, ≤30 fps** (6318→6337,
   `pushOut` 3801): endpoint-only test + 0.92–1.38 m steps. Whole buildings
   safe; corners and the 0.8 m entrance barriers are not. Symptom: silent
   pass-through, no bail, occasional "drove through the barrier" report.
   Skateboard (≤0.5 m step) is effectively immune.
2. **<20 fps slow-motion vs real-time clock** (6905 vs 6906/6159): timed runs
   and survival pacing are unwinnable/unfair on very slow devices rather than
   merely laggy; also makes any cross-device score comparison meaningless
   below 20 fps. No crash, no spike — a fairness defect, invisible in testing
   on a fast desktop.
3. **Ground-blind, explicit-Euler air** (6311–6314 before 6480): landing time,
   spin/flip/shove scoring near thresholds (165° label, 57° tolerance) vary
   with fps; visual float/snap on slopes. Worst at capped dt.
4. **Refocus/stall residual** (4078 only): protection depends entirely on
   `visibilitychange` firing and on rAF refreshing `last` while paused.
   Occluded-iframe/OS-freeze cases without `hidden` would take one 0.05 s
   physics step + 0.5 s clock charge — safe physically, but the clock charge
   is length-independent (a 60 s freeze costs 0.5 s of run time). Low
   likelihood, low physical severity, hence last-but-one.
5. **Endpoint-only interactions elsewhere** (grind 6371, traffic-hit 1874,
   dodge 1893): capture/hit/near-miss windows are sampled once per frame;
   high closing speeds at low fps skip short grind spots and shallow
   traffic clips. Forgiving failures (missed trick), not unfair bails —
   except the symmetric case: a skipped traffic hit that *should* have bailed.

## Slices (smallest first; all keep the current `update(dt)` signature)

- **S — substep the movement+collision core (recommended minimum).**
  In `frame()` (6905) split the physics portion of `update()` into
  `n = clamp(ceil(dt/0.0083), 1, 6)` substeps of `dt/n` around lines
  6180–6413 (speed/grade/steer/air/move/pushOut/grind), leaving timers,
  HUD, camera, traffic/peds, survival ticking once per frame. At the cap
  this gives 8.3 ms steps (120 Hz-equivalent): car step 0.23 m, barrier
  and corner tunneling effectively closed, air landing delay ≤8 ms on
  every device. Also reset `last=t` in `resumeGame()` (5978) as belt-and-
  braces. Cost: up to 6× `pushOut` calls on slow frames — `pushOut` is
  bbox-culled (3806) so worst-case cost is bounded by nearby buildings;
  measure on the phone target before raising the cap.
- **M — swept collision.** Replace endpoint checks with segment tests:
  for each of the 3 body samples, walk old→new in ≤`r/2` increments (or
  segment-vs-polygon) calling the existing `pushOut`; same treatment for
  grind capture (segment-to-spot distance) and the traffic AABB (segment
  in car frame). Closes corner clipping even if substep count is later
  reduced. Pairs naturally with S (S alone likely suffices; M is the
  belt-and-braces if S is capped lower for perf).
- **L — fixed-step accumulator + terrain-relative air.** Decouple physics
  from rAF entirely: accumulate real time, step physics at fixed 1/120 s,
  interpolate rendering. Fold in the two correctness fixes this enables:
  (a) air stores takeoff ground height and lands when
  `takeoffZ + air <= groundHeight(newX,newY)` sampled *after* the move —
  slope-aware touchdowns; (b) grade sampled at the substep midpoint.
  Also decide the <20 fps policy explicitly (sim-time timer vs real-time
  clock) instead of the current split; fixed-step makes sim-time the
  natural default and scores comparable across devices.

## Proof bar (scripted, no eyeballs)

A headless harness driving `update()` with synthetic `dt` sequences (the
game already exposes state via `window.__rsw`; a Node/vm shim or an
in-page `?test` hook both work — implementer's choice, not specified here):

1. **Speed × fps matrix:** vehicles {skate 10, car 27.5} × dt
   {1/120, 1/60, 1/30, 0.05-cap steady, 0.1 s/frame (10 fps), injected
   250 ms and 2 s stalls} × approaches {entrance barrier head-on
   (`entrance.js:212`), burned car (230), thinnest town building straight
   and 45° corner clip, grind spot end-on, traffic car head-on and
   side-clip}. Assert per cell: final position never beyond the collider's
   far face; bail/hit flags **identical across all dt rows**; distance
   travelled in 2 s of *sim* time within 1% across rows.
2. **Air matrix:** full-charge ollie (0.4 s charge) on flat, +10% and −10%
   grade × dt rows above. Assert: airtime within ±1 step of analytic
   1.26 s at 120 Hz-equivalent accuracy, spin label (165° boundary) and
   flip/shove verdict identical across rows; no sub-datum penetration
   beyond one substep.
3. **Refocus:** simulated hidden→visible (pause path) and raw 5 s `t` jump
   with mode=play: assert ≤1 capped step taken and clock charged ≤0.5 s,
   and after slice S/L, identical outcomes to the no-stall run.
4. **Slow-device declaration:** at 10 fps sustained, assert the *documented*
   policy holds (either sim-time advances 0.5× with the clock also summing
   capped dt, or fixed-step accumulator keeps up to its cap) — whichever
   policy is chosen in S/L must be the measured one.
5. **Perf guard:** worst cell (car, capped dt, downtown density) frame
   CPU time recorded on the phone-class target; substep cap tuned so
   physics stays within the frame budget at 30 fps. Desktop numbers are
   supporting evidence only (project rule).

Until rows 1–3 pass, treat "physics verified" claims as desktop-only.
