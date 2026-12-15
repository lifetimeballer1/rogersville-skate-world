# SWARM3 2026-12-14 — Trick label truth + rider animation sync

> Cloud/light audit only: no browser, code, or Blender edits. Source via
> junction `midnight-manor/rogersville-world/`. Briefed game HEAD `85415a4`;
> junction HEAD is `a2ffe75` but `web/game.js` is byte-identical between them
> (`git diff 85415a4 HEAD -- web/game.js` empty), so all `:line` refs below are
> against the briefed game code. Companion: `SWARM3_20261214_scoring.md`
> (spin cap ≈209°, this doc audits what the labels claim, not the pay).
> No test pins any of this: `tests/` has zero hits for
> `kickflip|shove|landTrick|trick.spin`.

## Verdict: PARTIAL PASS — board physics are honest, three label families are not

What actually rotates is rendered correctly: rider spin is `player.h`
itself (`game.js:6231`, root yaw `:6484`), kickflip rolls only the board
subgroup (`:6505`, rider stays on the deck `:1104`), shove yaws only the
board (`:6506`), manual/wheelie pitch the deck/lean the rider sits on
(`:6496`, `:6530`). A screenshot of the *vehicle* never contradicts the
toast. The failures are in naming and reachability:

1. **`360 ollie` / `720 ollie` are dead labels — unreachable anywhere, not
   just on the flat.** Stronger than the brief's "downhill-only": airtime
   integrates `trick.air` against gravity alone (`:6310-6314`); terrain
   height only offsets the render (`:6483`), so downhill/drops do not
   extend airtime by one frame at any slope. Max spin ≈210° (continuous
   bound; shipped comment `:6229-6230` and scoring audit say ~209–211°
   discrete) vs thresholds 330°/660° (`:5463`). Only a probe writing
   `window.__rsw.trick` directly (`:5351`) can ever produce them.
2. **Kickflip naming erases direction, multiplicity, and its lockstep with
   spin** — left-steer (reverse roll) is also "Kickflip!", a double flip is
   also "Kickflip!", and a single kickflip+180 is mathematically
   impossible (flip ≡ 3.25 × spin, same steer integral).
3. **Shove-it naming erases multiplicity the other way** — only odd 180°
   steps are labelled/paid; a completed 360° shove lands as a plain ollie,
   a 540° shove as singular "Shove-it!".
4. **Manual/wheelie labels persist through pitch extremes where the board
   is flat or nose-down**, and the "Manual 5 s" challenge secretly counts
   bike wheelies.
5. **The rider never enacts the named trick.** One generic `SkateOllie`
   clip (`:1470`) plays for plain/flip/shove/spin alike; bikes keep
   pedalling in the air (`:1487`); grinds reuse the flat `SkateGlide`
   (`:1484`). Labels describe board state, not rider pose.

Fix order: S renames (dead labels, direction/multiplicity, challenge name)
before any M enable work — renaming is zero-risk, enabling 360 needs ground-
relative airtime the sim does not have.

## Glossary (6)

- **Measured yaw** — net heading change takeoff→touchdown, `trick.spin` in
  degrees (`:5432`). Identical integral to the rendered root yaw delta
  (`:6231`→`:6484`); this is the only spin number a capture may trust.
- **Board roll / board yaw** — kickflip is `board.rotation.x` about the
  long (travel) axis (`:6505`); shove-it is `board.rotation.y` about up
  (`:6506`). Rider is a *deck* child, not a board child (`:1104`), so
  neither moves the rider — by design.
- **Tolerance snap** — at touchdown, flip/shove within 1.0 rad (57°) of a
  completed multiple counts; the accumulators are then zeroed (`:5443`
  `-5445`) and the board snaps to 0° next frame (`:6505-6506`). ≤0.6 rad
  (34°) past a multiple escapes the bail gate entirely (`:5455`).
- **Balance pitch** — manual state in degrees, ±35° to bail (`:6274`).
  It is a *deviation* around a visual base of +25° (skate, `:6495`) /
  +20° (bike, `:6529`), not the board angle itself.
- **Category vs vehType** — `player.type` is the rig category
  (`skate|bike|car|pickup|suv`, `rigCat` `:228-232`); every trick gate keys
  off it (`:3934`). Longboard therefore inherits the full skate vocabulary
  and e-bike the full bike vocabulary.
- **Lockstep** — flip and spin accrue from the same signed steer integral
  in the same airborne block (`:6231-6236`), so
  `flip° = spin° × 540/166.1 ≈ 3.25 × spin°` for every skate air, always.

## Label vs physics — per trick

Caps used throughout (flat, full charge 0.4 s `:6291`): take-off velocity
6.2 m/s (`:6294`) → airtime `2×6.2/9.81 ≈ 1.26 s`; spin 2.9 rad/s = 166°/s
(`:6231-6232`) → **max ≈210°**; flip 540°/s (`:6236`) → max ≈683°;
shove 9 rad/s = 516°/s (`:6241`) → max ≈652° of board yaw regardless of
press count. `180 ollie` needs ≥0.99 s air (charge ≥0.25 s); exact 360°
flip needs 0.67 s of steering.

| Label (emitted at) | Trigger | What physically rotates / animates | Landing gate & feasible window | Verdict |
|---|---|---|---|---|
| **Ollie** (`:5464`) | Charge-release pop, skate+bike (`:6293-6294`) | `SkateOllie` clip on takeoff, time-scaled to airtime (`:1469-1472`); deck pitch −0.16 rad in air (`:6499`); board flat | Air ≥0.16 s (`:5459`); min tap air ≈0.53 s, so always awards | **TRUE** (rider clip generic, see Risk 5) |
| **180 ollie** (`:5464`) | Hold steer in air (`:6231`) | Whole rig yaws with `player.h` (`:6484`) — rider+vehicle together, exact sync | Label at spin ≥165° (15° under nominal); flat-feasible ≥0.99 s air, range 165–210° | **TOLERANT** — true 180 achievable, label band starts at 165° |
| **360 ollie** (`:5463`) | Spin ≥330° | Same yaw path | Needs ≥1.99 s air / airV ≥9.7 m/s; cap is 1.26 s / 6.2 m/s | **FALSE — unreachable** flat, downhill, and off drops (Risk 1) |
| **720 ollie** (`:5463`) | Spin ≥660° | Same yaw path | Needs ≥3.97 s air / airV ≥19.5 m/s | **FALSE — unreachable** twice over |
| **Kickflip!** (`:5468`, right steer) | Steer in air, skate cat. (`:6236`) | `board.rotation.x` rolls 540°/s; rider on deck does not roll (`:1104`, `:6505`) | Counts at flip within 57° of 360° (303–417°): ≥0.56 s steering, ≥0.67 s for exact 360°; tap ollie (max 286°) *bails* if steered throughout | **TRUE for board**, but inseparable from spin (lockstep) |
| **Kickflip!** (left steer) | Steer opposite (`steer<0`, `:6212`) | Board rolls reverse (−540°/s) while rider spins the other way; `abs()` at `:5433` erases sign | Same windows, mirrored | **MISNAMED** — reverse roll is a heelflip-family rotation; no stance exists to justify one name (Risk 2) |
| "Kickflip!" = double flip | Continuous steer ≥1.23 s | Flip 663–683° (2 turns), `flipTurns=2` (`:5451`) | Only in the last ~0.04 s of a full-charge air, or held after steer release | **UNDERLABELLED** — pays ×2 (`:5467`), challenge counts 2 (`:5479`), toast still singular |
| **Shove-it!** 180 (`:5472`) | Brake rising edge in air (`:6239`) | `board.rotation.y` → +180° at 516°/s; rider heading untouched — correct shove geometry | Counts at 123–237° (180±57°): press 0.24–0.46 s before touchdown; later press = mid-shove bail (`:5455`) | **TRUE for board**; board then snaps 180°→0° at touchdown (Risk 3) |
| 360° shove (2 steps) | Two brake taps in air | Board visibly yaws a full 360° and holds | Passes bail gate at 303–417°, but `shoveSteps%2==0` → no prefix, no bonus, no challenge (`:5470-5480`) | **UNLABELLED** — a completed trick the game refuses to name |
| 540° shove (3 steps) | Three taps (`:6239` stacks targets) | Board yaws 540° (needs ≥0.94 s of advance) | Pays as 2×180 (`:5471`), counts 1 challenge (`:5480`) | **UNDERLABELLED** — singular "Shove-it!" |
| **Manual pop! / Wheelie pop!** (`:5476`) | Ollie released while manual active (`:6302-6305`) | Whole landing pts ×2 (`:5474-5475`); pop itself is the normal ollie path | Honest: bonus only if manual still engaged at release; releasing the manual key first kills it (`:6256`) | **TRUE** (name says "Manual", bucket/toast say "Tail manual" — wording mismatch only) |
| **Tail manual** (`:6260-6261`, HUD `MANUAL` `:5497`) | Hold brake, skate cat., v>2 (`:6192-6193`) | Deck pitches to 25°+balance (`:6495-6498`), rider (deck child) pitches +10° extra (`:6514`); GLB clip does **not** change — still `SkateGlide` (`:1484`) | Balance −35°…+35° (`:6274`); visual deck angle therefore **−10°…+60°** while labelled+scored throughout (`:6278`) | **PARTIAL** — true mid-range, false at flat/nose-down extreme (Risk 4) |
| **Wheelie** (`:6260`, HUD `WHEELIE`) | Hold gas, bike cat. (`:6192-6193`) | Whole lean (bike+rider) pitches 20°+balance, rear-wheel lift (`:6529-6532`); clip stays `BikePedal` (`:1487`) | Visual pitch **−15°…+55°** across the same ±35° balance band | **PARTIAL** — same extreme problem; below −20° balance it is a front-down stoppie shape called a wheelie |
| **Grind** (`:6379`) | Grounded, v>2, within 0.9 m across / |alongV|≥1.4 of a spot (`:6365-6374`) | Player snapped onto spot line+lift (`:6402-6405`); **no grind pose** — deck/carve pose unchanged, rider clip still `SkateGlide`, no truck/deck distinction (50-50 vs boardslide indistinguishable) | Entry snaps up to ~0.9 m laterally in one frame; exit lump at timer end (`:6389`) | **TRUE geometrically, pose-neutral** — board is on the ledge; rider does nothing grind-specific |
| **Bail!** (`:5417`) | Mid-flip/shove (`:5455`), |pitch|>35° (`:6274`), collision >4.2 m/s (`:6345`) | `Bail` clip 1.2 s **skate only** (`:5423-5426`); bike/car bail has toast+`v=0` only, rider keeps pedalling/driving pose | — | **PARTIAL** — skate true; bike/car pose contradicts the fall |

Challenge-label truth (same code paths): `Kickflip ×3` (`:1258`) counts
*turns*, so one double = 2/3 (`:5479`); `Shove-it ×3` (`:1259`) counts one
per odd-step landing regardless of steps (`:5480`); `Manual 5 s total`
(`:1261`) accumulates bike wheelie dt too (`:6281` inside the shared
manual block) while its label says Manual; `Grind 50 m` (`:1260`) counts
`|v|·dt` while snapped (`:6406`) — the honest one.

### Rider pose per vehicle

| Vehicle(s) | Category | Labels reachable | Rider pose/animation during the trick |
|---|---|---|---|
| Skateboard | `skate` | All (spin/flip/shove/manual/grind) | GLB: `SkateOllie` at takeoff only (`:1470`), then timer expires into `SkateGlide` mid-air if air > scaled clip (`:1475-1484`); procedural: crouch scale by charge/air (`:6510`). Flip/shove/grind do not select a clip. |
| Longboard | `skate` (`:230`) | All, identical rates/thresholds | Same clips/logic as skateboard; only GLB mesh, length (1.00 m `:217`) and rider offset (`:899`) differ. A 540°/s "kickflip" is asserted of a 1 m longboard with no gating. |
| Bicycle, E-Bike | `bike` (`:230`) | Ollie/180/(360/720 dead), Wheelie, pops; **no** flip/shove/grind (`:6233`, `:6365`) | `BikePedal` always (`:1487-1492`), cranks keep turning in air (`:6520`); no hop/tuck pose. Wheelie pitches rider+bike together (`:6529`) — the one fully synced bike state. |
| Sedan/pickup/SUV + police/taxi/farm/trail/ATV | `car/pickup/suv` (`:229-230`) | None (`canOllie` false `:6289`, manual/grind gated out) | `CarDrive` loop always (`:1494`), incl. ATV (car seat pose solved onto ATV seat `:903-904`). No false labels possible. |
| Any, procedural fallback (GLB failed) | as above | Same labels | Skate/bike: static `riderKit` pose (`:601`) + procedural crouch/lean (`:6509-6525`). Cars: **no rider at all** (`:821-841`). Labels persist with no rider animation (`:1438` mixer guard). |

## Top 5 false-label risks

### 1. Dead spin labels — 360/720 unreachable on every surface (worst)

Thresholds ≥330°/≥660° (`:5463`) vs hard cap: charge capped 0.4 s
(`:6291`), airV ≤6.2 m/s (`:6294`), airtime ≤1.26 s (`:6310-6314`), spin
≤2.9 rad/s (`:6232`) ⇒ ≈210°. The brief's "downhill-only" premise does not
survive the integrator: `trick.air` decays by gravity only, `grade` applies
to speed while grounded (`:6209`), and terrain enters only the render
height `player.z + trick.air` (`:6483`). Downhill today buys visual
clearance, not airtime — a downhill full-charge steer-hold lands at the
same ~210° labelled "180 ollie". Downstream cost: trick-log/results
vocabulary (`:5463-5477`), challenges commentary, and any future
"360 ×2" challenge design all assume a trick the physics cannot produce.

### 2. Kickflip: direction erased, multiplicity erased, spin-locked

`landTrick` takes `abs()` of flip and spin (`:5432-5434`) then always
prefixes "Kickflip!" (`:5468`). Three distinct rotations collapse to one
word: right-steer roll, left-steer reverse roll (heelflip family — and no
stance/regular/goofy state exists anywhere in `game.js` to cash the name
out), and the 663–683° double (paid and challenge-counted as two, named
as one). Lockstep makes it structural, not cosmetic: flip°≈3.25×spin° on
every skate air, so the passing single-flip window (303–417°) lands at
spin 93–128° — labelled "Kickflip! Ollie" — while "Kickflip! 180 ollie"
is attainable only in the double-flip sliver (spin ≥204°, steer held
≥1.23 s). A clean single kickflip-180 cannot be produced by any input
sequence; captures claiming one are misread doubles.

### 3. Shove-it: even multiples invisible, odd multiples flattened, touchdown snap

Only odd 180° steps label/pay/count (`:5470-5480`). A completed 360°
board yaw (two taps, 303–417° landing window) is rendered in full
(`:6506`) then reported as a plain ollie with zero shove bonus; a 540°
yaw is "Shove-it!" singular paying 160 base. At touchdown the board is
left at 180°/540° (nose-backward) and `landTrick` zeroes the accumulator
(`:5444-5445`), so the next rendered frame snaps the board 180° forward
under the rider's feet (`:6506`) — the one frame where pose and label
visibly disagree. (≤34° leftovers snap too, invisibly.)

### 4. Manual/wheelie: label holds while the board is flat or nose-down

Balance pitch is scored and labelled over the whole ±35° band
(`:6274-6278`), but visual pitch is base+balance (`:6495` skate 25°,
`:6529` bike 20°): at balance −35° the "tail manual" deck sits at −10°
(nose-down, both trucks down) and the "wheelie" bike at −15°
(front-weighted) while `scoreTick`, combo timer, and the challenge all
keep accruing. The toast also fires on the grab frame (`:6260-6261`)
before the deck lerps anywhere near 25° (`:6496`, ~0.3 s). And the
"Manual 5 s" challenge (`:1261`) counts bike wheelie time (`:6281`),
so a bike player completes a manual challenge without ever manual-ing.

### 5. Rider animation never matches the named trick (pose falsehood by omission)

`tickPlayerAnimations` selects clips from vehicle+speed+air only
(`:1457-1495`): flip/shove/spin magnitude/manual/grind are never read.
Consequences a capture will show: identical `SkateOllie` pose for plain
ollie, kickflip (feet planted while the board rolls beneath them — the
deck-child hierarchy at `:1104` guarantees this), shove, and 180; flip
angle freezes mid-air when steer is released (accumulator holds, `:6236`)
with no catch motion; bike "ollies" pedal through the air (`:1487`,
cranks `:6520`); grinds glide (`:1484`); bike/car bails keep their
locomotion pose (`:5423` skate-only). Headless screenshot scoring will
read several labelled tricks as plain ollies — the board mesh is the only
witness, and it snaps to rest at touchdown (Risk 3).

## Tuning slices — rename vs enable

### S — rename only, zero physics change (do these first)

- **S1. Retire or fence the dead labels.** Delete the 360/720 branches
  (`:5463-5464`) or gate them behind the M1 airtime work with a comment
  stating the reachable max. Cheapest honest alternative: label by
  measured band, e.g. `Ollie (spin 210°)` in the trick log only. Do not
  raise thresholds cosmetically — 330° stays unreachable at any threshold
  ≥211°.
- **S2. Name direction and multiplicity from signed values captured before
  `abs()`** (`:5432-5434`): negative roll → "Heelflip!" (adopt regular
  stance as the documented convention), `flipTurns==2` → "Double
  kickflip!", shove steps 2/3 → "360 shove-it!" / "540 shove-it!"
  (`:5470-5473`). Decide challenge counting in the same edit: per landing
  (today's shove rule) vs per turn (today's flip rule) — pick one rule.
- **S3. Fix the two vocabulary mismatches:** challenge `Manual 5 s` →
  "Manual/Wheelie 5 s" (`:1261`, counts both at `:6281`); pop prefix
  "Manual pop!" → "Tail-manual pop!" to match bucket/toast (`:6260`,
  `:5476`). Also decide the 90°-pays-180 scoring round (`:5460`) vs label
  — either pay follows the ≥165° label band or the log shows the oddity.

### M — enable + sync, one system each

- **M1. Make 360 real via ground-relative airtime.** Store takeoff ground
  height; land when airborne height relative to *current* terrain crosses
  zero, instead of integrating `trick.air` to zero against takeoff level
  (`:6310-6314`, `:6483`). Drops/downhill then genuinely extend air, flat
  stays capped — and S1's fence can lift for 360 only. 720 additionally
  needs ~4 s airs (big drops/ramps) — keep fenced until such terrain play
  is proven. Any variant that instead raises spin rate must state the new
  flat cap in the `:6229` comment and keep every threshold ≤ that cap.
- **M2. Decouple flip from spin.** The flick must not be the spin input:
  e.g. flip accrues only from a steer *tap* in the first ~0.3 s of air (or
  a dedicated flick edge like shove's brake tap `:6239`), spin from held
  steer thereafter. This is what makes single kickflip+180 — and a
  stationary-direction kickflip — producible at all. Pair with a catch
  cue: board angle eases to the completed multiple over the last 0.1 s
  instead of freezing/snap (`:6505`), and a small rider bob on the deck
  child (`:6509` block) timed to `flip` completion.

### L — owner calls, new content

- **L1. Full spin vocabulary:** stance selection (regular/goofy) so
  kickflip/heelflip are earned names, varial/tre-flip composites from
  real flip+shove sums, fakie/switch prefixes from landing heading vs
  takeoff heading (data already exists: signed `trick.spin` before
  `abs()`). Requires M1+M2 first; landing-heading fakie is free once
  360 exists (`spins%360≈180`).
- **L2. Rider clip work:** distinct catch/scoop/grind/bike-hop poses —
  Blender-authored clips selected in `tickPlayerAnimations` (`:1457`),
  or procedural foot-lift approximations on GLB rigs (limited: skinned
  rider). Also a bike/car Bail pose (`:5423` is skate-only). This is the
  only slice needing asset work; S/M1/M2 are code-only.

## Proof bar — scripted captures with measured yaw

Drive via existing probes (`window.__rsw` state/trick/manual/grind
`:5351-5361`; poll every rAF — `landTrick` zeroes accumulators at
`:5443-5445`, so touchdown values must be sampled on the **last airborne
frame**, or the harness must snapshot inside its own injected landing
hook). Measured yaw = unwrapped `player.h` delta takeoff→last airborne
frame, cross-checked against `trick.spin`° and, for shove/flip,
`trick.shove`/`trick.flip`°. Capture takeoff/mid/touchdown frames plus
toast/trickLog text. Expected values below are *today's* shipped math.

1. **Flat spin cap:** full-charge (0.4 s) ollie, steer held throughout, on
   flat ground and repeated on the steepest downhill available. Expect
   both: airtime ≈1.26 s, measured yaw ≈209–210°, label "180 ollie",
   **never** 360. (This is the Risk-1 falsifier: downhill must not differ.)
2. **180 threshold ladder:** charges 0.20/0.25/0.30/0.40 s, steer held.
   Expect labels Ollie/Ollie(≥165° boundary)/180/180 at measured yaws
   ≈149°/165°/181°/210°; note spin-pay rounding (`:5460`) pays the 180
   bonus from ≈90° while the label still says Ollie — record both.
3. **Kickflip lockstep:** right-steer held 0.56/0.67/1.08/1.26 s (then
   released), full charge. Expect flip≈303°/360°/585°→**bail**/683°→
   "Kickflip! 180 ollie" (double), flip°/spin° = 3.25±0.05 throughout;
   mirror with left steer: same label today, reverse board roll in
   frames — the S2 renaming target. Assert: no capture exists of single
   kickflip+180 (flip 303–417° **and** spin 165–210° simultaneously).
4. **Shove windows:** brake tap at air t≈0.10/0.80/1.10 s, and double-tap
   early. Expect: 180 label only for the middle timing (advance
   123–237° at touchdown), bail for the late tap, shove≤34° snap-through
   for very late taps; double-tap landing at 303–417° board yaw labelled
   plain ollie (Risk 3). Frames must show the 180° board snap at
   touchdown.
5. **Manual/wheelie pitch sweep:** engage each, then `setManualPitch`
   (`:5361`) to −35/−25/0/+35. Capture deck.rotation.z / lean.rotation.z
   + HUD label + bucket pts. Today: deck −10°…+60°, bike −15°…+55°, label
   and scoring constant across the sweep (Risk 4). Post-M pass bar:
   scoring/label suppress or visual floor ≥15° nose-up at balance −35°.
6. **Grind + per-vehicle matrix:** one grind entry capture (board on
   spot line, rider clip name = `SkateGlide`) and one attempted
   ollie+steer+brake sequence per vehType (skateboard, longboard, bike,
   e-bike, one car): record category, toast/label, `currentAnim`, board
   rotation.x/y at mid-air. Expect: longboard ≡ skateboard labels;
   bike labels spin/manual only with `BikePedal` in air; car: no labels.
   Post-slice pass = every captured label's measured yaw/roll within
   ±10° of its name (180 label ≥170°, flip names match signed roll,
   shove names match step count), zero console errors.
