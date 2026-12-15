# SWARM3 20261214 — Vehicle handling differentiation (FEEL audit)

Sources read 2026-12-14 via junction (game HEAD `85415a4`): `web/game.js`
(VEH table `:193-232`, `update()` drive model `:6180-6245`, manual/ollie/grind
`:6247-6315`, lean/camera `:6482-6553,6574-6670`, engine audio `:5689-5701`),
`docs/coverage/SWARM3_20261214_vehicles.md` (the "7/12 same-stat reskins"
findings this audit feel-tests). Cloud/light only; no code changed. All
derived figures below are computed from the constants, flat-ground,
gas-held assumptions stated in §Method — not measured on a phone yet.

## Verdict

**Differentiation is real between families, absent inside them.**
Of 12 selectable types there are effectively **5 handling clusters**
(skate, bike, sedan, pickup, SUV) plus two partial variants (ebike,
ATV) — and **5 rows are exact stat clones**: police/taxi = sedan,
farm = pickup, trail = SUV, longboard = skate (`web/game.js:196-223`,
comment at `:207` admits "copy their base type's params verbatim").
A blindfolded driver (HUD name hidden) cannot distinguish police from
taxi from sedan *at all* — every accel/brake/drag/turn/len/w/cam/fov
value is identical, and the engine-audio pitch table also keys off the
shared category (`:5693`), so even the sound lies the same.

Where types do differ, the differences are smaller than they look:

- Sedan/pickup/SUV differ by 5–13% per knob and their full-lock turn
  radii at top speed converge to 20–22 m, so the steering *feel* is
  near-identical; the main tells are camera distance (9.2 / 10.4 /
  9.8 m) and the HUD mph ceiling.
- E-bike is the one honest variant: +31% accel and a drag-cruise of
  9.7 vs 7.4 m/s — but it never reaches its listed 12 m/s on flat
  ground (see Risk 1).
- ATV has unique numbers but borrows the car category's behaviour
  wholesale (reverse, turn dropoff, lean, no ollie/wheelie) with an
  SUV's turn value — it drives like a slow SUV in a short body.

Category leakage is the deepest sameness force: `player.type` is the
rig *category* (`:3934`, `VEH_CAT` `:228-232`), and reverse, manual,
ollie, grind, carve and lean all key off category, not the selected
type. Longboard inherits the full skate trick set; ebike inherits
bike wheelie/ollie; ATV inherits car reverse. Tuning only the VEH
rows cannot fix that — see §Slices.

## Glossary (6)

- **Drag-cruise (eq):** top speed reachable on flat ground holding
  gas forever = `accel / drag`, capped by `maxV`
  (`v += accel·dt`, `v −= drag·v·dt`, `:6203,6208`). If eq < maxV the
  listed top speed is downhill-only.
- **Clamp overshoot:** hard cap is `maxV × 1.25` (`:6210`), so
  downhill/grade can exceed the listed max by 25% for every type.
- **Turn-at-speed dropoff (cars only):** car-category turn is scaled
  by `1.15 − 0.45·(|v|/maxV)` — boosted +15% at a crawl, cut to 70%
  at top speed (`:6216,6220`). Skate/bike categories get factor 1.0.
- **Carve scrub:** steering while grounded at v > 1 bleeds speed at
  `0.09·min(1, v/5)` per second (`:6223-6225`) — same coefficient for
  every type; it does not apply in reverse (v < 0 fails the test).
- **Reverse latch:** holding brake below 0.4 m/s engages reverse
  (drops out above 0.8 m/s or on brake release, `:6201-6202`);
  skate category is exempt (`:6199`). Heading change flips sign in
  reverse via `Math.sign(v)` in the turn rate (`:6219`).
- **Rig category:** the 5-way functional class (skate/bike/car/
  pickup/suv) stored in `player.type`; `player.vehType` is the
  selected file type (`:225-232,3933-3934`). Almost all behaviour
  rules read the category, not the type.

## Per-type handling table (from code)

Constants verbatim from `VEH` (`web/game.js:196-223`). Derived:
cruise = min(maxV, accel/drag); brake dist/time = stop from maxV
with `dv/dt = −(brake + drag·v)` integrated; turn radius at maxV =
`maxV / (turn × dropoff)`, dropoff = 0.70 for car-category, 1.0 else.
Reverse: bike-category 1.5 m/s @ 2.6 m/s², car-category 3.5 @ 3.4
(literals at `:6200,6205`), skate-category never (`:6199,6210`).

| Type (category) | maxV m/s (mph) | accel | brake | drag | turn rad/s | Flat cruise m/s (mph) | Brake from maxV: dist / time | Turn radius @ maxV | Reverse |
|---|---|---|---|---|---|---|---|---|---|
| skate (skate) | 8 (18) | 3.2 | 7.0 | 0.55 | 2.7 | 5.8 (13) | 3.3 m / 0.9 s | 3.0 m | never |
| longboard (skate) | 8 (18) | 3.2 | 7.0 | 0.55 | 2.7 | 5.8 (13) | 3.3 m / 0.9 s | 3.0 m | never |
| bike (bike) | 11 (25) | 2.6 | 8.0 | 0.35 | 1.9 | 7.4 (17) | 5.7 m / 1.1 s | 5.8 m | 1.5 m/s |
| ebike (bike) | 12 (27) | 3.4 | 8.0 | 0.35 | 1.9 | 9.7 (22) | 6.8 m / 1.2 s | 6.3 m @12; 5.1 @cruise | 1.5 m/s |
| car/sedan (car) | 22 (49) | 5.2 | 13.0 | 0.16 | 1.5 | 22 (49) | 15.9 m / 1.5 s | 21.0 m | 3.5 m/s |
| police (car) | 22 (49) | 5.2 | 13.0 | 0.16 | 1.5 | 22 (49) | 15.9 m / 1.5 s | 21.0 m | 3.5 m/s |
| taxi (car) | 22 (49) | 5.2 | 13.0 | 0.16 | 1.5 | 22 (49) | 15.9 m / 1.5 s | 21.0 m | 3.5 m/s |
| pickup (pickup) | 21 (47) | 4.8 | 12.0 | 0.17 | 1.38 | 21 (47) | 15.3 m / 1.5 s | 21.7 m | 3.5 m/s |
| farm (pickup) | 21 (47) | 4.8 | 12.0 | 0.17 | 1.38 | 21 (47) | 15.3 m / 1.5 s | 21.7 m | 3.5 m/s |
| suv (suv) | 20 (45) | 4.6 | 12.0 | 0.18 | 1.42 | 20 (45) | 13.9 m / 1.5 s | 20.1 m | 3.5 m/s |
| trail (suv) | 20 (45) | 4.6 | 12.0 | 0.18 | 1.42 | 20 (45) | 13.9 m / 1.5 s | 20.1 m | 3.5 m/s |
| atv (car) | 18 (40) | 3.6 | 12.0 | 0.18 | 1.42 | 18 (40) | 11.5 m / 1.3 s | 18.1 m | 3.5 m/s |

Presentation constants that also shape feel (`:197-222`): cam chase
9.2 m sedan/police/taxi, 10.4 m pickup/farm, 9.8 m SUV/trail,
8.0 m ATV, 5.1 m bike/ebike, 4.2 m skate/longboard; fov 58 cars /
64 bikes / 68 skate, widening with speed (+10, skate +5, `:6660`),
plus +16% camera pull-back toward max speed (`:6577`). Body len
(collision, 3-point at `:6333-6334`): sedan 4.9, pickup 5.9, SUV
5.2, ATV 2.1, ebike 1.72 (= bike), longboard 1.00 (skate is 0.88 —
the only numeric difference in that pair).

### The shared drive model (why so much feels the same)

`update()` (`:6180-6245`) is one equation set for all 12 types;
per-type identity enters only through the VEH row and the category
branches:

- **Longitudinal:** `v += accel·dt` on gas; `v −= brake·dt` on
  brake (or reverse ramp); `v −= drag·v·dt` always (×0.25 in a
  manual); grade term `−9.81·grade·0.85·dt` grounded (`:6203-6210`).
  No surface/grip stat exists — asphalt, grass and gravel are the
  same physics; only the DEM grade differs.
- **Steering:** `turnRate = turn × min(1, |v|/3.2) × sign(v) × dropoff
  × (manual ? 0.35 : 1)` (`:6219-6222`). Below 3.2 m/s turn rate is
  proportional to speed, which makes the minimum turn radius a
  constant per type (≈1.2 m skate, 1.7 m bike, ~1.9–2.0 m cars) —
  cars pivot almost in place at a crawl despite being 5–6 m long.
- **Carve:** universal scrub (`:6223-6225`, above) and universal
  airborne spin 2.9 rad/s (`:6231`).
- **Lean/visual tell:** car-category lean 0.05 rad vs 0.2 for
  skate/bike (`:6487`), steer-wheel angle shared (`:6536-6539`) —
  all driven by category, so variants lean identically too.

### Skate-exempt paths (category rules, `:6192-6365`)

| Rule | Skate category (skate, longboard) | Bike category (bike, ebike) | Car category (car, pickup, suv, atv) |
|---|---|---|---|
| Reverse (`:6199-6205`) | **never** — brake stays brake/manual | 1.5 m/s crawl | 3.5 m/s @ 3.4 m/s² |
| Manual (`:6192-6193,6253-6263`) | tail manual on brake (brake suppressed, `:6204`) | wheelie on gas | none |
| Ollie (`:6289`) | yes | yes | no |
| Grind (`:6365`) | yes | no | no |
| Air kickflip / shove-it (`:6233-6243`) | yes | no (spin only) | no (spin only) |
| Carve scrub / grade / drag / clamp | applies | applies | applies |

Note the surprises this creates: a longboard kickflips and grinds
like a skateboard; an ebike wheelies and ollies like a bicycle;
an ATV — the shortest, lightest motor vehicle — cannot ollie,
cannot manual, and reverses at full car speed.

## Top 5 sameness / surprise risks

1. **Listed top speeds lie on flat ground (ebike worst).**
   Drag-cruise = accel/drag: ebike 9.7 m/s (22 mph) vs listed 12
   (27 mph); bike 7.4 vs 11; skate/longboard 5.8 vs 8
   (`:197-222,6203-6210`). The ebike's upgrade over the bike is real
   (+31% cruise) but reads as "broken" against the HUD/pause
   expectation, and its last m/s asymptotically never arrives.
   Downhill overshoot to maxV×1.25 (`:6210`) then surprises in the
   other direction.
2. **Police and taxi are indistinguishable from the sedan — by
   every channel.** Identical VEH rows (`:201,208,210`), identical
   category behaviour, identical engine pitch range
   (`{car: [60, 220]}` keyed by category, `:5693`). The pursuit
   fantasy ("police should be the fast one") and the comfort
   fantasy ("taxi should be the soft one") both fail; unlocking
   three Day-5 vehicles (`SWARM3_20261214_vehicles.md:56-59`)
   delivers one feel three times.
3. **Car-family convergence: sedan/pickup/SUV radii meet at
   ~20–22 m.** Turn-at-top-speed: sedan 1.05, pickup 0.97, SUV
   0.99 rad/s (`:6220` applied to `:201-205`). The pickup is the
   *worst*-turning yet longest (5.9 m, 3-point collision
   `:6333-6334`), so it clips where the SUV doesn't — a difference
   felt as unfairness, not identity. ATV compounds it: SUV turn
   (1.42) under car dropoff gives 18.1 m radius, but its 3.6 accel
   (31% below sedan) makes it feel like a slow sedan, not a nimble
   quad, and time-to-cap stretches to ~12.8 s as cruise eq
   (20 m/s) barely exceeds its maxV (18).
4. **Low-speed pivot + universal carve flatten the corners.**
   Below 3.2 m/s every vehicle turns inside ~2 m radius (the
   `min(1, v/3.2)` ramp, `:6219`), so a crew-cab pickup can
   rotate in less than its own length at a crawl; and the carve
   scrub coefficient 0.09 is identical for a skateboard and a
   pickup (`:6224`), so sustained steering bleeds the same % —
   cornering *cost* never differentiates, only cornering *rate*
   does. No grip/surface term exists anywhere, so "wagons on
   grass" feels identical to tarmac.
5. **Category leaks produce wrong-feel moments.** Brake-to-reverse
   latch (`:6201-6202`) means holding brake through a stop rolls
   straight into reverse at 3.5 m/s with reversed steering
   (`sign(v)`, `:6219`) — expected for a car, surprising on an
   ebike (aligns with bike's forward accel 2.6, `:6205`) and
   impossible on a longboard. Conversely the ATV's car-category
   reverse/lean/no-ollie set (`:6199,6216,6289`) makes the most
   agile-looking vehicle handle like the least agile class.

## S/M/L tuning slices (constants only — no new systems, no grip field)

All proposals are edits to existing numeric literals: VEH rows
(`:196-223`) for S/M, shared feel literals in `update()` for L.
Numbers are starting points for the phone matrix in §Proof, not
validated balances. Anchors: keep flat cruise within ±10% of
today's family cruise unless the identity says otherwise; keep
brake distance from listed maxV in the 12–17 m car band.

### S — two rows (smallest diff, fixes the worst lies)

- **Ebike cruise fix:** `accel 3.4 → 4.0` (eq 14.3 > maxV 12, so
  the listed top speed is actually reachable; time-to-cap ~6.5 s
  vs ∞ today). Bike row untouched: ebike stays "same handling,
  stronger motor" — one knob, honest identity.
- **Police pursuit split:** `maxV 22 → 23, accel 5.2 → 5.7,
  turn 1.5 → 1.58, drag 0.16 → 0.15`. Radius @23 ≈ 20.8 m
  (tighter than sedan's 21.0 despite higher speed), launch +10%.
  One-row change; taxi/sedan unchanged underneath it.

### M — all seven variant rows differentiated (VEH literals only)

Give every non-base type one readable trait, transitive within
family (sedan < police in speed; pickup < farm in turn; etc.):

| Type | Change (from today) | Intended identity |
|---|---|---|
| police | maxV 23, accel 5.7, turn 1.58, drag 0.15 | pursuit: fastest + tightest car |
| taxi | accel 4.5, brake 11.5, turn 1.45 | comfort: soft launch/brake, same top |
| farm | accel 5.0, maxV 20, turn 1.30, brake 11, drag 0.18 | work truck: torque launch, slow turn, long stop |
| trail | accel 4.9, turn 1.55, brake 12.5, drag 0.17 | loose SUV: tightest SUV radius (~18.4 m) |
| longboard | accel 3.4, drag 0.48, turn 2.45, maxV 9 | cruiser board: cruise 7.1 vs skate 5.8, wider min radius |
| ebike | accel 4.0 (S above) | torque bike reaching its listed cap |
| atv | accel 4.4, turn 1.70, drag 0.18 (maxV 18 stays) | nimble quad: radius @18 ≈ 15.1 m, tightest motor vehicle |

### L — shared feel literals (one balance pass, all types shift)

Constants in `update()` only; re-run the whole phone matrix after:

- Carve scrub `0.09 → 0.12` (`:6224`): sustained steering costs
  ~⅓ more speed; rewards straight-line speed builds (pickup/SUV).
- Car dropoff `1.15 − 0.45x → 1.05 − 0.55x` (`:6220`): top-speed
  factor 0.70 → 0.50 widens the car-vs-bike cornering gap
  (sedan radius @22: 21.0 → 29.3 m) — the single biggest
  family-feel lever available without new code.
- Low-speed ramp `v/3.2 → v/4.2` (`:6219`): minimum turn radii
  grow ~31% (cars ~2.0 → ~2.6 m); kills most of the crawl-pivot
  surprise while skate/bike stay playful.
- Bike-category reverse accel `2.6 → 1.9` (`:6205` literals):
  ebike/bike reverse becomes a crawl, not a second gear.

Not possible with constants alone (flagged, not proposed here):
per-type grip/surface response, per-type carve cost, ATV
category-independent reverse/ollie — each needs a category-branch
or VEH-field change, i.e. code, not tuning.

## Phone proof steps (feels, not fixtures)

Target: user's phone, portrait browser build. Use a flat,
straight stretch (Turner Lindsey Road), screen-record with the
HUD mph readout visible (`:5486-5487` shows mph + `R ·` in
reverse). A second person picks the vehicle from pause; driver
does not look at the vehicle name. Run each test twice per type.
Pass = driver names the *family trait* (not the exact type)
before the reveal; record mph plateau, stopwatch times from the
recording, and pass/fail per type.

- **P1 Launch & cruise (per class):** from stop, hold gas 10 s on
  flat. Read plateau mph. Expected today: skate/longboard ~13,
  bike ~17, ebike ~22 (not 27 — Risk 1 check), car ~49, pickup
  ~47, SUV ~45, ATV ~40. This single test separates every family
  except the clones.
- **P2 Brake slap:** at plateau, hold brake to stop; count
  distance in car-lengths / poles passed and stop time from
  recording. Expect ~1.5 s for all cars (Risk: they will feel
  identical — that is the finding to confirm). Ebike vs bike:
  same brake, longer distance only from higher cruise.
- **P3 Slalom (grip substitute — there is no grip stat):** weave
  five utility poles / parked cars on one straight, both
  directions; record time and exit mph. Carve scrub shows as
  exit-mph loss vs P1 plateau. Compare sedan vs pickup vs SUV:
  today expect <10% spread; after M/L slices expect pickup
  slowest, trail/ATV fastest through the gates.
- **P4 Full-lock circle:** at ~80% speed hold steer + gas in an
  open lot/intersection; describe the circle vs road width
  (residential 6.5 m, `:236`). Expect cars to need most of a
  block (~40 m diameter), bike ~11 m, skate ~6 m. ATV should
  noticeably out-turn every sedan variant after M.
- **P5 Reverse & crawl-pivot:** brake to a stop, keep holding:
  HUD should show `R ·` (~8 mph cars, ~3 mph bike/ebike, nothing
  for skate/longboard). Then at crawl speed hold full steer and
  try to rotate inside one car-length — trucks pivoting in
  ~2 m confirms Risk 4 (before L).
- **P6 Blind clone test (the verdict test):** shuffle
  sedan/police/taxi (then pickup/farm, SUV/trail, skate/
  longboard) with the name covered; driver calls the type after
  P1+P3 runs. Today: chance level (1/3, 1/2, 1/2) — any claimed
  differentiation is paint. After S: police should be callable
  by plateau mph (51 vs 49) + launch; after M: ≥2 of 3 calls per
  family, twice each, is the acceptance bar.

Per-class trait checklist for the call: skate = tightest circle,
no reverse, plateau ~13; bike = ~17 plateau, wheelie on gas;
car = ~49 plateau, strong short brake; pickup = longest body,
widest circle; SUV = mid plateau, tighter than pickup; ATV =
~40 plateau in a short body, threads gaps (2.1 m) cars cannot;
ebike = bike circle with ~22 plateau.

## Method & limits

Derived cruise/brake/radius assume flat ground, no grade term,
no manual/air/grind/collision, gas (or brake) held throughout.
Grade (`:6209`) and the 1.25× clamp (`:6210`) move real numbers
on Rogersville's hills; brake-distance integrals include drag
and ignore the grade. Turn radius uses the dropoff at maxV;
below 3.2 m/s radius is the constant `3.2/(turn×factor)`. No
phone/browser run was performed for this audit (cloud/light);
P1–P6 above are the measurement plan, and every derived figure
should be re-read against the HUD on device before any slice
is applied.
