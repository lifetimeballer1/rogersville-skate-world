# SWARM3 2026-12-14 — Airtime + terrain-relative jump physics (design spec)

> Cloud/light design only: no browser, code, or Blender edits. Source via
> junction `midnight-manor/rogersville-world/`. Game code `a2ffe75`
> (junction HEAD `80d325f` is docs-only on top); all `:line` refs are
> `web/game.js` unless noted. Companions: `SWARM3_20261214_tricklabels.md`
> (Risk 1 / M1 here is that doc's M1, specified) and
> `SWARM3_20261214_physics.md` (timestep audit; its L slice names the same
> ground-relative landing). No test pins any of this.

## Verdict: SPEC READY — two mechanisms, both bounded; 360 stays expert-only

The fix is not one change but two distinct mechanisms the current integrator
conflates by ignoring terrain entirely:

1. **Ground-relative landing** (drops/downhill extend air): land when the
   ballistic height reaches *current* terrain, not a flat datum. This alone
   makes a 360 label reachable only after a ≥7.0 m drop at full charge
   (worked below) — honest, rare, and farmable, so it needs the scoring cap.
2. **Crest launch** (convex lip adds upward velocity): a pop at a lip gets
   `vy += v·sin(θ_approach)`; rolling over a crest at speed separates
   naturally with that same vertical velocity. At road grades this is small
   for skate (vy +1.5 m/s at 10 m/s over 15%) and only crosses the 330°
   label line for bike/e-bike at downhill-clamp speed — and for the
   skateboard only if in-air drag is reduced (design knob, §Model).

Cars stay glued in S/M (cosmetic unweight only); natural car air is an L
owner call because the currently category-ungated air-spin (`:6231`) would
otherwise score spins for a car the moment it leaves the ground.

Order: S first (ground-relative landing + scoring caps + no-pop gating),
then M (crest boost/natural separation + landing-impact tiers), then L
(car air, 720 terrain, rider pose — pose is tricklabels L2, not this doc).

## Glossary (6)

- **Clearance (`trick.air`)** — today: height above the *takeoff* datum,
  integrated to zero (`:6311-6314`). Proposed: height above *current*
  terrain, recomputed after the horizontal move (`yAbs − groundNow`), so
  the existing render (`:6483`) and grounded checks (`air ≤ 0.0001`) keep
  working unchanged.
- **Takeoff datum (`takeoffZ`)** — `groundHeight` at the pop/separation
  point. Landing today is judged against it implicitly; proposal keeps it
  only as the integration origin, never as the landing surface.
- **Crest boost** — upward velocity inherited from climbing toward a lip:
  `vyGround = dz/dt` while grounded, peak-held ~0.25 s, added to a pop made
  at the lip. Zero on the flat (regression guard: flat numbers identical).
- **Natural air** — airborne with no pop input (`trick.pop = 0`): crest
  separation. Must not award "Ollie"; scores only on measured spin/flip.
- **Normal impact (`vn`)** — landing velocity component perpendicular to
  the landing slope, `|vy − v_h·s_land|`. Matching a downslope *reduces*
  `vn`; landing into an upslope increases it. Replaces today's
  slope-blind `fallV = |airV|` (`:5431`) for thud/dip/bail decisions.
- **Credited airtime** — scoring-only airtime with diminishing returns
  past the flat maximum (1.26 s). Physics stays true; points/challenges
  use the credited value (§Scoring caps).

## Current integrator audit (file:line)

| Piece | Code | Finding for this design |
|---|---|---|
| Terrain sampler | `groundHeight` prefers baked grid, DEM fallback (`:6943-6946`); bilinear grid `sampleGroundGrid` (`:160-174`), DEM `sampleElevation` (`:176-191`); initial stub `() => 0` (`:151`) | O(1) per sample — 1–2 extra samples/substep is free. Grid step is 3 m (`web/ground.json`), so lips sharper than ~3 m are smoothed before any detector sees them. Stub-until-loaded must gate natural separation. |
| Grade (grounded only) | ±2 m along heading, `(ahead−behind)/4` (`:6185-6188`); `v -= 9.81·grade·0.85·dt` only if grounded (`:6209`) | 4 m smoothing window: at a crest top grade ≈ 0 even mid-launch — unusable as the launch slope. Launch must come from `dz/dt` history (below), not this sample. 0.85 factor is a feel knob on slope accel, not kinematics; `dz/dt` is unaffected. |
| Speed clamp | `clamp(v, …, V.maxV·1.25)` (`:6210`); VEH table (`:196-223`) | Downhill caps: skate/longboard 10, bike 13.75, e-bike 15, car 27.5 m/s. Bounds every launch velocity — no infinite hill-bomb speed. |
| In-air drag | `v -= V.drag·v·dt` unconditionally (`:6208`) | **Applies in air at full rolling-drag rate.** Skate (drag 0.55) loses ~65% of speed over a 1.9 s lip air. This, not gravity, is what keeps skate crest airs short (worked table). Explicit knob in §Model. |
| Spin/flip/shove | Airborne block (`:6226-6244`): spin `2.9 rad/s` for **all** categories (`:6231`), flip 540°/s + shove 9 rad/s skate-only (`:6233-6242`); lockstep flip≈3.25×spin (tricklabels) | Spin rate 166.1°/s is the clock every label threshold is divided by: 330° needs 1.99 s, 660° needs 3.97 s. Car spin must be gated *before* any car air exists. |
| Pop | `canOllie` = skate/bike (`:6289`); charge ≤0.4 s (`:6291`); `airV = 2.6 + 3.6·charge/0.4` (`:6294`); `air = 0.001` (`:6295`) | Flat full pop: vy 6.2 m/s → 1.26 s, apex 1.96 m, max spin ≈210°. Tap pop: 2.6 m/s → 0.53 s. Cars can never enter `trick.air` today. |
| Air integration + landing | `air += airV·dt; airV -= 9.81·dt; airTime += dt; if (air ≤ 0) landTrick()` (`:6310-6314`), explicit Euler (old velocity), judged **before** the horizontal move (`:6317-6319`) and before `player.z` refresh (`:6480`) | The defect: landing is flat-datum, previous-position, explicit-Euler. Downhill buys render clearance only (root y = `z + lift + air`, `:6483`, same pattern for camera `:6620`) — exactly tricklabels Risk 1. Timestep consequences in physics doc (landing lags ~1 step; 50 ms at the `:6905` dt cap). |
| Translation/collision order | Move (`:6317-6319`), bounds clamp (`:6323-6330`), endpoint `pushOut` ×3 samples (`:6332-6347`), grind capture requires grounded (`:6365`) | Collision is 2-D (x,y) and runs airborne too — extended air cannot fly over buildings/barriers, a useful anti-exploit property. Landing must resolve *before* grind capture in the same step or next, or lip-to-grind landings eat a dead frame. |
| Landing/scoring | `landTrick` (`:5429-5482`): zeroes accumulators (`:5439-5445`), bail gate flip/shove within 1.0 rad (`:5450-5455`), `air < 0.16` no-award (`:5459`), spin scoring rounds to 180° steps (`:5460`), labels ≥165/330/660° (`:5463-5464`), `pts = 30 + air·70 + spins·0.45` (`:5465`), manual-pop ×2 (`:5474-5476`), thud scale `clamp(fallV/7,…)` (`:5481`) | No fall-speed bail exists today; uncapped air term is the hill-bomb faucet (quantified §Risks). `spins` rounding pays 360-points from 270° while the label still says 180 — pre-existing (tricklabels S3), do not widen it. |
| Airtime challenge | `chalAdd('airT', dt)` every airborne frame (`:6227`); "Airtime 10 s total", 250 bonus (`:1262`) | Counts raw integrator time incl. any future natural/micro air — needs the credited cap or crest-hopping a bumpy road farms it. |
| Animation hooks | Ollie clip scaled by `2·airV/9.81`, clamped 0.4–1.1 s (`:1468-1472`); deck pitch `−0.16·sign(airV)` in air (`:6499`); root has yaw only, no slope pitch ever (`:6484`) | Clip scale assumes flat-return airtime; crest/drop airs will outlast the clip (falls back to glide mid-air — visible but pre-existing for spins). Slope-matched deck pitch on landing is optional polish, not in S/M. |
| Timestep | Single variable step `dt = min(0.05, rawDt)` (`:6903-6912`), no substeps | At the cap, one step at vy≈−10 m/s penetrates 0.5 m past touchdown before `landTrick` zeroes it — the snap gets *worse* with ground-relative landing unless the hit-fraction interpolation (§Model) or the physics doc's substep S lands with it. |

## Proposed model

State added to `trick` (`:2427`): `yAbs` (ballistic height of the contact
point), `vy` (reuse `airV` name to keep the diff small), `takeoffZ`,
`pop` (0/1), `landVN`. On `player`: `_gPrev`, `_vyGround` (EMA, τ≈0.08 s),
`_vyPeak` + `_vyPeakT` (decays with τ≈0.25 s). `trick.air` keeps its meaning
to all existing readers: clearance above current terrain,
`air = max(0, yAbs − groundNow)`, recomputed after each horizontal move.

Per step (order is the change; rates unchanged):

1. Grounded: after the move, `gNow = groundHeight(x,y)`; 
   `vyGround = clamp((gNow − _gPrev)/dt, −6, +6)`, EMA it; update peak.
   `yAbs = gNow (+ lift)`.
2. **Pop** (existing gate `:6293`): `yAbs = gNow; takeoffZ = gNow; pop = 1;`
   `vy = popVy(charge) + clamp(max(0, _vyPeak), 0, boostCap)`.
   boostCap: skate 2.0 m/s, bike 2.5 m/s (e-bike inherits bike category,
   `:230` — per-vehType override only if captures demand it).
3. **Natural separation** (new, grounded, no pop): if `v > 3` and
   `_vyGround > 0.8` and predicted clearance next step
   `(yAbs + vyGround·dt − ½g·dt²) − groundNext > 0.05 m` for 2 consecutive
   steps → airborne, `pop = 0`, `vy = _vyGround` (instantaneous, not peak —
   peak is for pops made exactly at the lip where `dz/dt` has already
   decayed). The predicted-gap test *is* the crest-radius test
   (`R_crit = v²/g`: skate@10 → 10 m, bike@13.75 → 19 m, car@27.5 → 77 m);
   wide road crests simply never separate, which is correct.
4. Airborne: semi-implicit `vy -= 9.81·dt; yAbs += vy·dt` (matches the
   semi-implicit horizontal move; kills the explicit-Euler ~1-step lag),
   horizontal move, recompute clearance. If clearance ≤ 0: interpolate the
   hit fraction `f` within the step and credit `airTime`/spin/flip/shove
   only up to `f` (rates are constant, so this is exact and cheap) →
   touchdown with `vy_land`, `s_land` (post-move grade sample, same ±2 m
   sampler), `vn = |vy_land − v_h·s_land|`, then `landTrick` as today.
5. Render/camera unchanged (`:6483`, `:6620`) because `trick.air` is now
   clearance-above-current-terrain by construction.

Landing tiers (initial constants, owner-tunable after captures; slice 1
uses only the first row, so no new bail source ships before it's measured):

| `vn` (m/s) | Effect |
|---|---|
| ≤ 7 | Today: thud scale `vn/7`, cam dip if air > 0.25 s (`:5446`, `:5481` with `fallV := vn`). |
| 7–11 skate / 7–13 bike | Heavy thud (scale 1), landing scrub `v *= 0.8`. No bail, no pts change. |
| above 11 / 13 | Bail (M2, gated on proof-matrix data). Flat full-pop landing is vn 6.2, so ordinary play never reaches this; only overshot lips/drops do. |

### Per-vehicle

| Vehicle (cat) | Pop air | Natural air | Spin in air | Boost cap | Bail `vn` |
|---|---|---|---|---|---|
| Skateboard, longboard (`skate`, `:228-232`) | Yes (today) | Yes | Yes (today) | 2.0 m/s | >11 (M2) |
| Bicycle, e-bike (`bike`) | Yes (today) | Yes | Yes (today); no flip/shove (`:6233`) | 2.5 m/s | >13 (M2) |
| Sedan/pickup/SUV + variants, ATV (`car/pickup/suv`) | **No** (`:6289` unchanged) | **No in S/M** — cosmetic unweight dip only (render lift −≤0.06 m past a crest, stays grounded) | Gate off (`:6231`) *as part of L*, before any car air | — | L only: >15 |

Longboard inherits skate wholesale today (tricklabels); this spec does not
fix that. E-bike's higher clamp (15 m/s) makes it the strongest crest
vehicle — that's the intended per-vehicle difference: boost scales with
`v·sinθ`, caps stop it becoming a second pop.

**In-air drag decision (owner knob, affects skate most):** slice 1 keeps
current drag (`:6208`). Worked numbers below use it. If captures show the
skateboard visibly braking mid-air (10 → 3.5 m/s over a lip jump), M2
option: scale drag ×0.25 while airborne for skate/bike. Constant-velocity
bounds are given for the steepest row so the knob's swing is explicit.

### Scoring caps (ship with S, non-negotiable)

- Physics `airTime` stays raw. Points use
  `creditedAir = min(air,1.26) + 0.25·max(0,air−1.26)` in the `:5465` term.
- Spin points cap at the 360 step (`spins ≤ 360`) until 720 is proven.
- `airT` challenge credits ≤1.5 s per air (`:6227` site).
- Natural air (`pop=0`) awards only if spin ≥165° or a flip/shove
  completed; otherwise silent touchdown (thud only). Label prefix is not
  "Ollie" — propose `"Airborne <band>"` pending owner naming. This kills
  both micro-hop farming and toast spam on bumpy terrain.
- Manual-pop ×2 (`:5474`) applies after caps, as today.

## Worked numbers (verified by script; g = 9.81, spin 166.1°/s)

Flat baselines (unchanged by this spec): tap pop vy 2.6 → 0.53 s;
full pop vy 6.2 → 1.26 s, spin ≈210° ("180 ollie").

Pure drop (full pop, land on flat ground Δh below takeoff; horizontal
speed irrelevant): Δh 2 m → 1.53 s / 254°; 5 m → 1.82 s / 303°;
**7.0 m → 1.99 s / 330° = first possible "360 ollie"**; 10 m → 2.19 s / 364°.
Landing 1 m *above* takeoff cuts full-pop air to 1.07 s / 178°.

Crest pop: `vy0 = 6.2 + v·s_in`, land on matching `−s_out` downslope,
**current in-air drag included** (constant-v flight time is the upper
bound in the last column):

| Case | v (m/s) | vy0 | Airtime | Spin | Dist | vy_land / vn | Const-v bound |
|---|---|---|---|---|---|---|---|
| Skate 10% lip | 8.0 (maxV) | 7.00 | 1.54 s | 255° | 8.3 m | −8.1 / ~7.3 | 1.59 s / 264° |
| Skate 15% lip | 10.0 (clamp) | 7.70 | 1.77 s | 293° | 11.3 m | −9.6 / ~9 | 1.88 s / 312° |
| Skate 20% lip | 10.0 (clamp) | 8.20 | 1.92 s | 320° | 11.9 m | −10.7 / 10.0 | 2.08 s / 345° |
| Bike 10% lip | 13.75 (clamp) | 7.58 | 1.75 s | 292° | 18.0 m | −9.6 / ~9 | 1.82 s / 303° |
| Bike 15% lip | 13.75 (clamp) | 8.26 | 1.99 s | ≈330° | 19.7 m | −11.2 / ~10 | 2.10 s / 350° |
| E-bike 15% lip | 15.0 (clamp) | 8.45 | 2.05 s | 341° | 22.0 m | −11.7 / 10.6 | 2.18 s / 362° |

Read: bike/e-bike cross 330° at a sustained 15% lip; the skateboard does
not (320°) unless the air-drag knob is turned down (bound 345°). A "360
skate" claim in a capture therefore implies either a ≥7 m drop, a reduced
air-drag build, or a misread probe — the proof bar checks which.

Natural crest air (no pop, symmetric slope, drag included) — short, low
(apex above crest is the small number; the *gap* grows because the ground
falls away), and below every label band on two wheels:

| Case | vy0 | Airtime | Spin | Apex >crest |
|---|---|---|---|---|
| Skate 10 m/s, 15% | 1.50 | 0.57 s | 95° | 0.11 m |
| Bike 13.75 m/s, 15% | 2.06 | 0.79 s | 131° | 0.22 m |
| Car 27.5 m/s, 10% (L only) | 2.75 | 1.08 s | — (gated) | 0.39 m |

Whether sustained 15–20% lips exist on graded Rogersville roads is
**unknown** (not asserted here): road grading blends over ~6 m cells
(`docs/coverage/SWARM3_20261214_roads.md`), and the proof bar's first job
is a scripted lip scan, not an assumption.

## Top risks

1. **Hill-bomb farming (worst).** Uncapped, a 1.92 s lip air pays
   `30+1.92·70+360·0.45 = 326` ×2 manual-pop = 653 pre-combo, ×8 combo
   (`:5375-5376`, `:5388-5390`) ≈ 5,200/landing on a loopable hill vs
   199 flat. Mitigated by credited-air + spin caps (§Scoring): same jump
   pays ≈292 ×2 pre-combo. Without the caps, do not ship ground-relative
   landing.
2. **Micro-air spam.** DEM/grid bumps at 3 m cells can separate a rider
   repeatedly; if each touchdown awarded the `30 + air·70` base (`:5465`)
   it farms points, combo (`:5393`), and `airT` (`:6227`). Mitigations:
   separation gates (v>3, vyGround>0.8, gap>0.05 m ×2 steps), silent
   non-qualifying natural landings, per-air challenge credit cap.
3. **Landing snap / fps variance.** Ground-relative touchdown at dt=0.05
   overshoots up to |vn|·dt ≈ 0.5 m; without hit-fraction interpolation
   (or the physics doc's ≤1/120 substeps) the label band a jump earns
   will vary by device — the exact defect physics Risk 3 already flags.
   S includes interpolation precisely so S does not depend on the substep
   slice.
4. **Bail-rate surprise on steep lips.** Ground-relative landing shortens
   upslope airs (1.07 s for +1 m) — a flip held for a flat 360° now lands
   mid-flip and bails via `:5455`; and vn>11 bail (M2) will catch the
   steepest skate lips (vn 10.0 at 20%) if the constant is set by feel
   instead of captures. M2 gates on proof-matrix data per vehicle.
5. **Terrain-source discontinuities.** `groundHeight` switches baked-grid
   → DEM at grid edges/sentinels (`:6943-6946`); a step there reads as a
   cliff (false drop extension) or a wall (false instant landing).
   Separation hysteresis + gap test absorb single-sample steps; the scan
   in the proof bar must also report grid/DEM seam locations on test
   routes.
6. **Cars (if L is taken early).** Ungated air-spin (`:6231`) + no
   `canOllie` means a car would score spins it cannot steer; 27 m crest
   airs at car lengths break grind/traffic assumptions tested only
   grounded. Hence L, with the spin gate first.

## Slices

- **S — ground-relative landing + scoring safety (code-only).** `yAbs`
  integration, post-move clearance, hit-fraction touchdown, `vn` for
  thud/dip only (no new bail), credited-air/spin caps, airT per-air cap,
  `pop` flag (always 1 in S — no natural air yet, no crest boost). Flat
  regression: identical airtime/spin/labels to today within interpolation
  error. This lands tricklabels M1's core and un-fences nothing yet.
- **M1 — crest boost + natural separation (skate/bike).** `_vyGround`/
  peak tracking, lip pop boost with per-cat caps, natural-air gating and
  silent landings, qualifying natural-air labels. Ships only with a
  scanned lip site that passes the proof bar.
- **M2 — landing impact tiers + air-drag knob.** vn scrub/bail constants
  set from proof data; optional airborne drag ×0.25 for skate/bike if
  captures show mid-air braking. Requires the ≤1/120 substep slice from
  the physics doc for phone parity (interpolation alone leaves gap-test
  separation fps-sensitive).
- **L — owner calls.** Car natural air (spin gate first, no scoring,
  vn bail >15), 720 label un-fencing (needs a proven ~3.97 s / 52 m-drop
  or ramp feature — none known), slope-matched deck pitch, rider poses
  (tricklabels L2).

## Proof bar — scripted crest jumps with measured airtime/yaw

Harness as in tricklabels/physics docs: drive `window.__rsw` probes
(`:5351-5361`), poll every rAF, sample touchdown values on the last
airborne frame (accumulators zero at `:5439-5445`). Measured yaw =
unwrapped `player.h` delta takeoff→last airborne frame, cross-checked
vs `trick.spin`°. No eyeball-only passes; zero console errors per cell.

0. **Lip scan (prerequisite, scripted):** walk `groundHeight` along the
   drivable road network at 1 m steps; report every sustained
   grade reversal ≥10%→≤−10% within 15 m, every ≥7 m drop along a
   fall-line, and grid/DEM seam steps >0.3 m. If no lip ≥15% exists,
   M1's skate numbers are moot and the doc's crest rows stand as
   *requirements on future terrain features*, not current roads.
1. **Flat regression (S):** full-charge pop on flat at dt ∈ {1/120, 1/60,
   1/30, 0.05 cap}: airtime 1.26 s ±1 step, yaw 209–211°, label "180
   ollie", pts unchanged vs today. Tap pop: 0.53 s.
2. **Drop ladder (S):** full pop landing on ground 1/2/5/7/10 m below
   takeoff (synthetic flat planes via probe, then the best real site
   from row 0): expect 1.41/1.53/1.82/1.99/2.19 s and yaw
   234/254/303/330/364° ±10°; labels flip to "360 ollie" only at ≥330°;
   credited pts follow the cap formula, raw airtime still reported.
   Uphill +1 m control: 1.07 s.
3. **Crest matrix (M1):** per vehicle {skate@10, bike@13.75, e-bike@15}
   × lip {10%, 15%, 20% synthetic, best real from row 0} × {pop at lip,
   roll-through no pop}: record vy0, airtime, yaw, vn, distance.
   Pass = within ±10% / ±10° of the worked table; roll-through on
   skate@15% ≈0.57 s silent (no toast, no pts, no airT credit);
   pop-at-lip e-bike@15% yaw ≥330° with margin ≥10° past the band edge
   on every dt row (bike@15% at ≈330° is a threshold-edge case — report,
   don't pass/fail the slice on it).
4. **Farming checks:** loop the steepest scanned hill 5×: score/landing
   ≤ capped prediction; crest-hop a bumpy stretch 10×: zero awards from
   non-qualifying natural airs; `airT` credit ≤1.5 s/air.
5. **Landing tiers (M2):** scripted vn sweep (drop heights giving vn
   5–14 m/s per vehicle): thud/dip/scrub per tier, bail only above the
   cap, identical verdicts across dt rows. Steepest-lip skate jump
   (vn≈10) must *not* bail.
6. **Negative controls:** car over the best crest in S/M: never airborne,
   no `trick.air`, cosmetic dip only; pop into a +20% upslope: shortened
   air + mid-flip bail path unchanged (`:5455`); pause mid-air (update
   early-return) freezes `vy`/`yAbs` exactly; grind capture on a
   lip-to-rail landing registers within 1 frame of touchdown.
