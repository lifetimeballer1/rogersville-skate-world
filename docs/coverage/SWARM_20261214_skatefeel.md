# SWARM 2026-12-14 — Core Skate Loop & Game Feel (rogersville-skate-world)

**Verdict: CONCERNS — loop is sound, three feel faults are structural.**
Charge-pop ollies, manual/grind linking, and the manual-pop ×2 are a real
core loop; but (1) skate drag caps flat-ground top speed *below* its own
`maxV`, (2) the combo "decay" is an invisible cliff, and (3) board-flip and
rider-spin share one input axis, making clean 180s nearly impossible to
choose. All five prior hypotheses are resolved below (2 confirmed, 1
confirmed-in-part, 1 refuted-in-part, 1 reframed). Evidence: `web/game.js`
unless noted. No code edited; tuning constants are trials, not edits.

## Glossary (1 line each, ≤8)

1. **Game feel / juice** — timing/easing/sound/camera response that makes a
   correct press *feel* right (here: landing cam-dip `game.js:5446`, thud
   scaled by impact `game.js:5481`, speed FOV/pull-back).
2. **Input buffering** — remembering a press made slightly early (~100–150 ms)
   and executing it when valid (absent here: see issue 4).
3. **Coyote time** — grace window after leaving ground where a jump still
   registers (mostly moot here: air is ollie-only, `game.js:6311-14`).
4. **Risk/reward** — harder/longer/later actions pay more (manual-pop ×2,
   `game.js:6302-05`; flip/shove bonuses `game.js:5466-73`).
5. **Combo multiplier decay** — draining of the multiplier when no trick
   links (here it is not decay but a cliff: issue 2).
6. **Skill floor** — first-timer success with minimal mastery (tap-pop
   minimum jump `game.js:6293-94`; cumulative challenges `game.js:1256-65`).
7. **Skill ceiling** — mastery headroom (x8 at 14 combo events
   `game.js:5376`; 720/kickflip lines `game.js:5463-69`).
8. **Drag vs friction** — *drag* here is a velocity-proportional coefficient
   (1/s), `v -= drag·v·dt` (`game.js:6208`); *friction/carve scrub* is the
   separate steering speed loss (`game.js:6223-25`). Not interchangeable.

## Drag 0.55 — unit RESOLVED, recommendation: CHANGE (A/B 0.40, try 0.35)

`skate.drag: 0.55` (`game.js:197`, longboard identical `:217`) is applied at
`game.js:6208` as `v -= 0.55·v·dt` — exponential retention, half-life
ln2/0.55 ≈ **1.26 s**. With `accel 3.2` (`:197`, applied `:6203`), flat-ground
equilibrium is 3.2/0.55 ≈ **5.8 m/s (13 mph)** — the board can never reach
its own `maxV 8` (18 mph) by holding Go on flat ground; only downhill grade
(`game.js:6209`) or the 1.25× clamp (`:6210`) gets there. That is the
"perpetual pushing" feel and the pacing lane's untouched-constant smell.

- **Try `0.40` first:** equilibrium = 8.0 m/s = exactly `maxV`; half-life
  1.73 s. **Try `0.35`** (bike's value, `:199`): equilibrium 9.1 m/s, clamped
  at maxV; half-life 1.98 s; coast distance from 8 m/s ≈ 23 m vs ~15 m now.
- Note the manual discontinuity: drag drops to ×0.25 in a manual (`:6208`),
  so entering a manual suddenly coasts 4× slicker. Any drag change should
  keep or deliberately re-tune that 0.25 factor — don't change both blindly.
- Carve scrub (`:6224`, up to ~9%/s at full steer) is second-order; leave it.

## Top 5 issues — VERIFIED

### 1. Drag equilibrium below maxV; constant pushing (CONFIRMED, drag above)
Evidence: `game.js:197` (accel 3.2, drag 0.55, maxV 8), `:6203`, `:6208`,
`:6210`. Skill-floor consequence: a new player holding Go forever rolls at
13 mph and must discover rhythmic pushing; on touch, "Go" is a held 70 px
button (`index.html:71,142`) competing with Ollie/Brake thumbs.

### 2. Combo decay is an invisible cliff, not decay (CONFIRMED)
`award()` sets `comboTimer = 4.0` (`game.js:5394`); expiry hard-zeroes the
combo (`:6152-54`). Manuals/grinds only floor the timer at 1.2 s
(`:6279`, `:6408`) with +1 combo per 1.2 s (`:6280`, `:6409`); grind exit
resets to 3.0 (`:6395-97`). Multiplier `min(8, 1+floor(combo/2))` (`:5376`)
needs 14 events for ×8, but the HUD shows only `xN` (`:5491-93`) — **no
timer bar**, so the player cannot see the 4.0 s/1.2 s cliff approaching.
Violates Competence feedback-clarity: combo loss reads as arbitrary.

### 3. Spin and flip share the steer axis — you cannot choose a clean 180 (CONFIRMED, new)
In air, steer spins the rider at 2.9 rad/s (`game.js:6231-32`) **and** rolls
the board at 540°/s = 9.42 rad/s (`:6236`). Holding Left/Right to turn a 180
necessarily starts a flip; landing tolerance is ±1.0 rad (`:5450`, bail at
`:5455`) ≈ ±106 ms of flip rotation at full rate. Shove-it (9 rad/s,
`:6241`, brake-press `:6239`) has the same ±111 ms window. The intended
skill is currently "release steer at the right instant twice," conflating
two tricks into one axis — high ceiling, punishing floor, poor readability.

### 4. No input buffering; ollie is hold-to-charge/release-to-pop (CONFIRMED)
Charge accrues only grounded (`game.js:6290-91`, cap 0.4 s), pop requires
release *while grounded* with `charge > 0` (`:6293-94`), and charge resets
the moment `!held && grounded` (`:6309`). A press begun airborne just before
touchdown is discarded; there is no buffer or coyote window (grep: no
`buffer/coyote` input logic; `buffer` hits are audio, `:5593`). Mitigant:
minimum tap still pops (airV min 2.6, `:6294`), and touch buttons are
60–70 px (`index.html:70-71`) bound via pointer events (`game.js:4017-24`) —
floor is OK, last-frame timing is not.

### 5. Bail is double punishment with a dead-time tail (CONFIRMED; manual-degeneracy hypothesis REFUTED in part)
`bail()` (`game.js:5405-27`): combo→0, timer→0, score −25, `v = 0` full
stop. Re-accelerating to cruise takes ~1.8 s at accel 3.2 — ~3 s dead per
bail inside a 120 s run (`RUN_SECONDS`, `:92`; session target 2,500,
`README.md:101-02`). Wall hits bail above 4.2 m/s (`:6345`).
By contrast, the infinite-manual fear is **refuted**: stiffness rises with
time/speed (`:6266`), the inverted-pendulum term self-feeds (`:6270`), and
|pitch| > 35° bails (`:6274`) — long manuals self-limit; score is a flat
25 pts/s pre-multiplier (`:6278`) repaid by the ×2 pop (`:6302-05`). Real
manual risk is ergonomic, not economic: hold Brake + tap Left/Right trim
(`:6269`) = Brake thumb + steering taps while Ollie waits on the same pad
row (`index.html:141-42`); manual entry needs v > 2 (`:6192`) and brake
suppression only while `manualWanted` (`:6204`), so at low speed Brake
brakes instead — mode confusion at the floor.
Challenges (`game.js:1256-65`) are cumulative (manual 5 s *total*, airtime
10 s *total*, grind 50 m *total*) — good floor design; but kickflip×3
inherits issue 3's ±106 ms window, and bonuses pay through `award()`
(`:1255`), so they also refresh the combo timer — economy lane to note.

## Prioritized tuning slices — constants to TRY (experiments, not edits)

### S (one knob per phone A/B build)
- **Drag `0.55 → 0.40`** (try 0.35): flat top speed 5.8 → 8.0 m/s; watch
  pushes/min and downhill overspeed vs the 1.25× clamp (`:6210`).
- **Combo timer `4.0 → 5.0 s` on award** (`:5394`) **plus a timer bar** in
  the combo HUD (`:5491-93`): the bar matters more than the number; try
  stepwise decay (drop ×1 per 1.2 s idle) as variant B.
- **Ollie input buffer `0.12 s`**: latch a press begun ≤120 ms before
  touchdown and pop on landing if charge input is held at touchdown
  (`:6290-93` region). Touch-only win; keyboard unaffected.

### M (coupled, after S signals)
- **Separate flip from spin:** flip keyed to steer *tap* (edge) instead of
  held steer (`:6236`), or flip rate `540 → 380°/s` so a full-charge air
  (~1.26 s, `:6229`) completes ~0.75 flip and kickflips become thresholded,
  not default. Re-tune tolerance `1.0 → 1.25 rad` (`:5450`) as variant.
- **Bail softening:** retain `v × 0.4` instead of `v = 0` (`:5415`), score
  penalty `25 → 10` (`:5409`); combo loss stays (it is the stakes).
- **Manual trim on touch:** while manual, Left/Right pad buttons already
  trim (`:6269`); try widening bail to 40° (`:6274`) *only* if playtest
  shows trim-input deaths dominate, and show the 35° zone earlier than the
  current red-at-25° needle (`:5499`).

### L (structural — needs playtest data first)
- Stepwise combo decay with bank-on-bail fraction; speed-tiered trick
  scoring for ledge/rail vs flat; replay/ghost lines. Do not build before
  S/M numbers exist.

## Playtest proof bar (phone, touch — the acceptance target)

Portrait phone browser (~390×844; pad is 60 px / 70 px big, `index.html:70-71`,
≥44 px ✓), 3–5 first-time testers, no coaching, no keyboard evidence counts:

1. **Floor:** each tester pops a moving ollie unaided in <30 s and completes
   any one cumulative challenge (manual 5 s / airtime 10 s) in the first
   2:00 run; ≥4/5 report controls "instant" (no dead presses on the big pad).
2. **Line:** each tester links trick→manual *or* grind→trick ≥1×, and can
   state why their combo ended (timer vs bail) — if they can't, issue 2's
   HUD bar is not yet shipped/felt.
3. **Skill expression:** ≥2/5 land a deliberate 180 (not a bail-flip) by
   run 2 — currently near-impossible by construction (issue 3); this is
   the M-slice pass/fail signal.
4. **Recovery:** rolling again ≤2 s after a bail; zero "controls ate my
   input" reports when pressing Ollie just before touchdown (issue 4).
   Log per build: flat top speed held-Go, pushes/min, combo-end cause,
   bail cause (flip tolerance vs pitch vs wall), first-trick latency.
   A slice passes only if its metric moves ≥20% with no floor regression.
