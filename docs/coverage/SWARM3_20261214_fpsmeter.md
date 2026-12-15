# SWARM3 2026-12-14 — FPS meter + governor measurement honesty (proposal only)

Scope: audit only, cloud/light. No browser run, no GLB parse, no code edits.
Code read: `web/game.js` at HEAD `85415a4` (targeted: meter, governor, HUD,
tab-switch). Prior evidence: `docs/coverage/PLAYTHROUGH_QA2.md:166-190`
(QA2 M3), `docs/coverage/SWARM2_20261214_qasuite.md:43,88-90` (suite K).
Labels: **[C]** code-evident, **[S]** synthetic arithmetic check run
2026-12-14 (inline calc, no browser), **[U]** unverified without a device run.

## Verdict: CONCERNS — the HUD number is systematically optimistic exactly in the low-fps regime the governor and QA rely on; no perf claim may cite it as-is

The meter is not fabricated and not stuck: the old clamp that pinned it at
exactly 20 fps on anything slow was already fixed (`game.js:6907-6909`,
commit `64401c62`). Three stacked mechanisms remain, all biasing **upward**
at low / stuttery frame rates:

1. It averages **fps (reciprocals)**, so variable frame times inflate it
   (Jensen): bimodal frames sustain a high reading while true throughput
   is ~1 fps **[S]**.
2. Its weight is **per frame, not per second** (α=0.05/frame ⇒ ≈20-frame
   time constant): at 1–1.5 fps that is a 9–20 s lag, longer than the
   6–8 s QA windows that produced "12–19 fps" **[S]**.
3. Each sample is **capped at 0.5 s ⇒ instant fps ≥ 2**: anything slower
   than 2 fps can never read true (suite K: true 1.5, floor 2 before lag).

The governor consumes the same biased number with a hard-reset 4 s timer,
so at stuttery frame times it can fire late or **never** **[C][S]**. Fairness
note: the harness "true RAF" counts from QA2/suite K are *also* not gold
under SwiftShader — screenshot capture stalls the main thread inside the
counting window — so neither number is trusted; the calibration bar below
is what would settle it. What is certain from the code: the meter cannot
read below 2 fps, cannot converge within a 6 s window at ~1 fps, and
mis-measures variance. That is enough to withdraw it as evidence.

## Glossary (6 terms)

- **Frame time (ms)** — wall time between successive RAF callbacks. The
  raw measurement; everything else derives from it.
- **fps** — a *rate*: frames ÷ elapsed wall time over a window. Not the
  average of per-frame `1000/ms` values (see next).
- **EMA** — exponentially weighted moving average. Here α=0.05 **per
  frame**, so its time constant is ~20 frames — a duration that stretches
  as frame rate falls.
- **Sampling window** — the span over which a rate is counted. The meter
  has none (infinite, frame-weighted EMA); a true count needs e.g. "frames
  with timestamps in the last 2 s ÷ 2 s".
- **Percentile frame time (p50/p95)** — the frame time 50 %/95 % of frames
  beat. p95 exposes stutter that both mean-fps and mean-ms hide.
- **Governor sampling** — `tickGovernor`'s wall-clock accumulation of
  "seconds below 28 fps" that triggers quality steps; only as honest as
  the fps feeding it and its own dt accounting.

## Meter-vs-truth audit (file:line)

### The meter — `frame()` `web/game.js:6902-6910`

```js
const rawDt = (t - (last || t)) / 1000;                    // :6904
...
if (rawDt > 0) { const m = Math.min(rawDt, 0.5);           // :6909
  fpsEma = fpsEma ? fpsEma * 0.95 + (1 / m) * 0.05 : 1 / m; }
```

- **EMA of reciprocals [C].** `fpsEma` averages `1/dt`, not `dt`. Mean of
  reciprocals ≥ reciprocal of mean, gap grows with variance. Worked
  example **[S]**: alternating 16.7 ms + 2.0 s frames ⇒ true throughput
  2/2.017 ≈ **0.99 fps**, meter converges to ≈**31.6** (the 2.0 s sample
  capped to 2 fps, averaged with 60). Alternating 16.7 ms + 1.317 s ⇒
  true 1.5 fps, meter ≈31.6. This alone can sustain "12–19 fps" readings
  over arbitrarily long windows if SwiftShader frame times are bimodal
  (cheap frames + mega-frames) — the QA2 pattern.
- **Per-frame α ⇒ lag scales inversely with fps [C][S].** Half-life
  = ln½/ln0.95 ≈ 13.5 frames: 0.23 s at 60 fps, **9 s at 1.5 fps, 13.5 s
  at 1 fps**. Simulated **[S]**: 100 fast frames (60 fps) then a stable
  true 1.5 fps — after 9 frames (6 s, the suite-K window) the meter reads
  **38.6**; after 30 s (45 frames) still **7.8**, converging to the 2 fps
  floor, never 1.5. QA2's 6–8 s windows at 0.5–1.6 true fps are far too
  short for this EMA to have converged from any lighter scene/mode.
- **0.5 s cap ⇒ 2 fps floor [C].** `m = min(rawDt, 0.5)` (`:6909`): every
  frame slower than 500 ms counts as exactly 2 fps. True 0.5–1.6 fps
  (QA2) is compressed onto/above the floor; suite K true 1.5 reads ≥2
  even fully converged. The previous bug (dt clamped at 0.05 ⇒ pinned at
  20, comment `:6907-6908`) was the same shape with the floor moved.
- **No reset, seed from first sample [C].** `fpsEma` is written only at
  `:118` (init 0) and `:6909`; the falsy branch seeds it with the very
  first instant fps. It is never reset on scene load, mode change, or
  vehicle change (`resetGovernor` at `:3932` resets only the governor).
  Fast pre-town/title frames therefore seed the meter high into play.
- **Unconditional [C].** Updated in every mode (title/play/paused) before
  `update()` (`:6909` precedes `:6912`); `update()` itself early-returns
  outside play (`:6146-6149`) but the loop still renders (`:6920`), so
  title/paused rendering cost *is* in the meter — defensible, but it means
  a play-mode reading inherits title-mode history (see lag above).
- **Exception freeze (minor) [C].** On a throw, `frame` rethrows
  (`:6921-6923`) before re-scheduling RAF (`:6925`): meter and loop freeze
  together. Honest failure, but no "stale" indicator exists.

### HUD display — `updateHud()` `web/game.js:5484-5487`

- `Math.round(fpsEma) + ' fps'` (`:5487`), written every frame
  (`:6916`). Rounding contributes at most ±0.5 — negligible beside the
  biases above; it is **not** the cause of 12–19 vs 0.5–1.6.
- The label says plain "fps" with no window, time-base, or "smoothed"
  qualifier, and shows the same EMA in title/pause/play. A reader cannot
  tell a 20-frame-lagged EMA-of-reciprocals from a measured rate.
- Under 10 fps, integer rounding also hides the floor: everything below
  2.5 true fps displays "2 fps" minimum once settled.

### Governor — `tickGovernor()` `web/game.js:2176-2223`

- **Input is the biased EMA [C].** Gate is `fpsEma >= 28` ⇒ reset
  (`:2206`). Worked example **[S]**: alternating 5 ms + 200 ms frames ⇒
  true 9.8 fps, mean-instant-fps ≈102 ⇒ meter ≥28 forever ⇒ **governor
  never fires** in exactly the stutter regime it exists for. Stable-but-
  slow is fine (converges <28 in ~20 frames); variance defeats it.
- **Timer resets on one fast sample [C].** Any single frame with
  `fpsEma ≥ 28` (or any non-play frame) zeroes `govLowT` (`:2206`) —
  no decay, no hysteresis. Hovering near threshold ⇒ repeated 4 s
  restarts, steps delayed indefinitely. Log lines (`:2215`, `:2220`) print
  only the rounded EMA: no raw ms, no percentile, no frame count — a
  trip cannot be audited after the fact.
- **"Wall clock" claim breaks below 1 fps [C].** Comment `:2176-2178`
  promises real-time accumulation, but dt is clamped to ≤1 s per tick
  (`:2204`) and ticks happen per RAF (`:6918`). At 0.5 fps each frame
  credits 1 s for 2 s elapsed ⇒ first step needs 4 frames ≈ **8 s wall**,
  not 4 s. Above 1 fps the claim holds.
- **One-way ratchet [C].** Steps pixelRatio `[init,1.5,1.25,1]` then
  shadows off (`:2210-2222`, steps built `:2181-2189`, cached once from
  boot DPR); recovery only via `resetGovernor()` on vehicle change
  (`:2191-2200`, called `:3932`). Intentional per `:2178`, but combined
  with late firing there is no path back if a step was unneeded.
- **Scope note [C].** Governor runs only in `play` (`:2206`); title/paused
  heavy rendering is ungoverned (reasonable) but its EMA history leaks
  into play (lag above).

### Tab-switch — `web/game.js:4077-4080`, `:5966-5996`, `:6904-6910`

- **Good [C]:** `visibilitychange` hidden + play ⇒ `pauseGame()`
  (`:4078-4080`); run clock uses capped `clockDt` (`:6906`, `:6159`), sim
  dt capped 0.05 (`:6905`). Hidden time does not drain the run.
- **Stale-sample artefact [C].** RAF halts while hidden; `last` (`:6902`)
  and `govLastT` (`:2179`) are **not** reset on return. First resumed
  frame: `rawDt` = whole hidden span ⇒ capped sample = 2 fps instant,
  pulling the EMA 5 % toward 2 (e.g. 60 → 57.1) — a spurious dip, small.
  Governor: that frame's dt clamps to 1 s (`:2204`) and, once resumed to
  play, credits **1 s of hidden time** toward the 4 s low-fps budget.
  One return cannot trip it (needs <28 EMA *and* 4 accumulated seconds);
  repeated hide/show cycles could farm credit. Low risk, real mechanism.
- The `(last || t)` guard (`:6904`) plus `rawDt > 0` (`:6909`) already
  make "skip first frame after resume" a one-line fix (`last = 0`) — it is
  simply not wired to `visibilitychange`/`resumeGame` today.
- While paused-and-visible, RAF keeps rendering and the EMA keeps
  updating, but the governor timer is held at 0 (`:2206`): honest.

### Reconciliation with QA2 M3 / suite K

| Case | True RAF (harness) | HUD | Code-consistent explanation |
|---|---|---|---|
| QA2 title/skate/reload | 0.5 / 1.6 / 1.0 | 14 / 12 / 13 | Lag (6–8 s ≪ 13.5-frame half-life at ≲1.6 fps) + 2 fps floor + reciprocal-averaging on bimodal SwiftShader frames **[C][S]**; harness count also depressed by in-window screenshots **[U]** |
| Suite K closeout | 1.5 (9 fr / 6 s) | 4 | Same: 9 frames ≈ 0.6 of one half-life; converged value would be 2.0 (floor), still ≠1.5 **[C][S]** |

Both numbers are therefore unusable, for different reasons. The meter's
defects are provable from code alone; the harness's are environmental.

## Top 5 measurement risks

1. **Reciprocal averaging (Jensen) [C]** — variance inflates the reading;
   stutter (the failure mode that matters) reads *best*. Governor can be
   permanently blind to it. `game.js:6909`, gate `:2206`.
2. **Frame-count EMA lag [C]** — convergence time ∝ 1/fps; at phone-under-
   load rates the meter describes the *previous* scene/mode for tens of
   seconds. Any short QA window (< ~30 s at <2 fps) is meaningless.
3. **0.5 s sample cap = 2 fps floor [C]** — sub-2 fps reality is
   unrepresentable; trend data below 2 fps is flat by construction.
   Governor mirror: 1 s dt clamp breaks its wall-clock claim below 1 fps.
4. **Hard-reset governor timer on a biased input [C]** — one ≥28 sample
   erases 4 s of sustained slowness; hover/flap ⇒ no step, ever; trips
   that do fire log only the biased rounded EMA (unauditable).
5. **No windowed truth anywhere [C]** — no frame-count/window rate, no
   percentile frame times, no probe exposure (`__rsw` has no perf
   surface): every fps figure in every QA doc is either the biased EMA or
   an ad-hoc harness count taken during screenshot stalls. Tab-return
   stale samples (`last`/`govLastT` never reset) add small phantom
   credits/dips on top.

## Fixes (proposal only — sizes S/M/L; no code written)

### S — make the existing number honest (days, one file)

- EMA the **frame time**: `emaMs = emaMs ? emaMs*0.95 + rawMs*0.05 : rawMs`
  (cap rawMs at ~2000 ⇒ display floor 0.5 fps), display `1000/emaMs`.
  Kills risk 1 and 3 in one line — harmonic-vs-arithmetic fixed by
  averaging the quantity you actually measured.
- Reset `last = 0; govLastT = 0` (and optionally re-seed EMA) in the
  `visibilitychange` visible branch / `resumeGame`; skip first sample
  (machinery exists, `:6904/:6909`).
- Governor: accumulate **uncapped** wall dt (cap only pathological
  >5 s), and *decay* `govLowT` (e.g. −dt) instead of zeroing on a fast
  sample. Log `emaMs` + frame count at each step.
- HUD: show 1 decimal below 10 fps, label it smoothed (`~12 fps`).

### M — measure truth alongside (one small perf module)

- Ring buffer of last ~240 RAF timestamps: publish **windowed true fps**
  (count ÷ span, 2 s and 10 s windows) + **p50/p95 frame ms**; HUD shows
  window fps with p95 ms; governor triggers on window fps **or** p95 ms
  over threshold for the same 4 s, with decay-not-reset.
- Expose `window.__rsw.perf` (window fps, p50/p95/p99 ms, emaMs, gov
  step/state, frame count) so QA reads machine numbers, never HUD text.
- Screenshot-free counting: harness counts in-page over wall windows with
  captures outside the window (or subtracts capture durations).

### L — calibrated, absolute (harness + device gate)

- Synthetic-load calibration suite (below) gating any future perf claim.
- `PerformanceObserver` longtask / frame-timing where available, with
  honest "unknown" fallback on Safari; thermal-soak re-read on the owner
  phone (Safari, real device) as the acceptance target — SwiftShader
  numbers stay labelled software-render and never satisfy the bar.

## Proof bar — synthetic-load calibration (any fix must pass all)

Inject known frame costs via a `__rsw`-only probe (busy-wait X ms inside
the RAF callback, or a stubbed timestamp source in tests):

1. **Steady loads** X ∈ {0, 50, 100, 200, 500, 1000} ms ⇒ true fps =
   1000/(X+overhead). After ≥10 s warmup, meter within **±10 % or ±1 fps**
   (whichever larger) of true at every point; reads <2 fps correctly at
   X=1000 (no floor).
2. **Bimodal load** alternating 5 ms / 200 ms (true ≈9.8 fps): meter reads
   9.8 ±10 %, **not** ~100; p95 ms ≈200 reported.
3. **Step change** 60 fps-stable ⇒ 1.5 fps-stable: meter settles within
   tolerance in ≤5 s (time-based), not ≤20 s.
4. **Governor**: sustained synthetic-below-threshold trips first step at
   4 ±1 s wall **even at 0.5 fps**; bimodal case trips; 1-frame blip above
   threshold does not erase >2 s of accumulated low time; no trip at
   sustained-good load.
5. **Tab-switch**: hide 10 s mid-play, return: no phantom governor credit,
   no >5 % meter dip from the return sample, run clock unchanged.
6. **Reporting**: every figure in the run labelled SwiftShader-vs-device,
   window length, warmup excluded, screenshots excluded from windows.

Until 1–6 pass on a real device (SwiftShader may contain cases 1–5), the
HUD fps and any governor trip remain **unverified evidence** and prior
fps figures in QA docs stay labelled as such.

## Skipped / limits

No browser was run and no GLB parsed (per brief): harness-side effects
(screenshot stalls) are flagged **[U]**, not measured here. Skipped:
rerunning QA2/K windows, any code-health pass beyond the meter path.
Risk to know: fixing the meter will make HUD fps *drop* on slow devices
and the governor fire earlier — expect apparent "regressions" that are
the truth arriving; ratify thresholds (28 fps / 4 s) with the boss before
landing S, so the change stays attributable.
