# SWARM3 2026-12-14 — Trick scoring + combo economy

> Cloud/light audit only: no browser, code, or Blender edits. Source via
> junction `midnight-manor/rogersville-world/`, game HEAD `85415a4` as briefed:
> `web/game.js` scoring core `:5375-5482`, manual `:6247-6283`, grind
> `:6364-6413`, combo timer `:6152-6155`, challenges `:1256-1266/:1347-1367`,
> run lifecycle `:92-93/:120-144/:6031-6049`. Line numbers junction-accurate
> as read; re-grep before fixing on live HEAD. Companion read:
> `SWARM3_20261214_challenges.md` (challenge variety; this doc owns the
> scoring math underneath it — challenge *pay* is scored here because it
> feeds the combo).

## Verdict: CONCERNS — a readable loop with a mis-calibrated top end

The trick economy is legible and implementable: three faucets (discrete
`award()`, continuous `scoreTick()`, challenge bonuses through `award()`),
one sink (bail), a `x1→x8` staircase, and a 2,500 pass mark on a 120 s clock
(`RUN_TARGET=2500`, `game.js:93`, `RUN_SECONDS=120`, `:92`). A competent
chained run modelled from the shipped formulas lands at **≈9,275** (3.7×
target); the same composition with the combo switched off still lands at
**≈4,436** (1.8× target). The pass mark therefore sits between casual and
competent play, but almost everything above the pass mark is governed by
*when* tricks happen inside a combo window, not by trick difficulty — and
two faucets (held manual, challenge completions at high combo) can each
out-pay the whole target on their own. The 2,500 mark works as a floor;
as a calibration anchor for best-score chase it is already spent. No test
pins any of it.

Fix order: S-slices (flat challenge pay, grind-lump consistency, bail
scaling) before any new trick content; M1 (real decay) is the one
structural change worth making.

## Glossary (6)

- **Multiplier decay** — how the combo multiplier falls with idle time.
  Shipped: there is none. `comboTimer` counts down (`:6152-6155`) and at
  zero `combo=0` — a cliff from x8 to x1 in one frame, not a decay curve.
- **Combo leverage** — `award()` pays `points × comboMult()` using the
  multiplier *before* incrementing combo, then adds +1 combo and refills
  the timer (`:5388-5394`). High-combo events are worth more *and* extend
  the state that makes them worth more.
- **Expected value (EV)** — for a risky trick, `EV = p·Pay − (1−p)·BailTax
  − OpportunityCost`, where Pay is the combo-multiplied landing value and
  OpportunityCost is rebuilding speed (`player.v=0` on bail, `:5415`) and
  combo (14 events back to x8). The flat −25 is the smallest term.
- **Manual pressure** — the manual/wheelie balance difficulty that grows
  with time-in-manual: noise stiffness `0.55 + 0.11t + 0.015v` and inverted-
  pendulum gain `0.45 + 0.04t` (`:6266-6270`). Pressure is a function of
  the *current stint's* `manual.t`, which resets to 0 on every re-grab
  (`:6259`) — the exploit surface.
- **Bail tax** — the flat `−25` score on any bail (`:5409`, floored at 0),
  plus combo reset. At score 0 the tax is free; at x8 the combo loss is
  worth thousands of future points. One constant doing both jobs badly.
- **Faucet dominance** — when one scoring source pays more per second (or
  per event) than all others combined, optimal play collapses to farming
  it. Held manual at x8 pays 200 pts/s; challenges sum to 2,800 base
  against a 2,500 target.

## How scoring actually works (the whole economy)

Multiplier staircase (`:5375-5377`): `min(8, 1 + floor(combo/2))` —
combo 0–1 → x1, 2–3 → x2, 4–5 → x3, 6–7 → x4, 8–9 → x5, 10–11 → x6,
12–13 → x7, 14+ → x8.

| Source | Rule (pre-multiplier unless noted) | Combo effect | Code |
|---|---|---|---|
| Air trick (landing) | `30 + 70·air + 0.45·spins°`, +120/flip-turn, +80/shove-pair-step, ×2 if popped out of manual/wheelie | via `award()`: +1 combo, timer 4.0 s | `:5465-5478`, `:5388-5394` |
| Manual / wheelie (continuous) | 25 pts/s | timer floored at 1.2 s/frame; +1 combo per 1.2 s after 1.2 s | `:6278-6281` |
| Grind (continuous) | 16 pts/s, **plus exit lump `round(10 + 20·timer)` paid flat, unmultiplied** | timer floored at 1.2 s/frame; +1 combo per 1.2 s; exit +1 & timer 3.0 s if timer > 0.6 s | `:6407-6409`, `:6389-6398` |
| Challenge completion | flat bonus 250–500 per challenge, 9 challenges, base sum **2,800** | paid **through `award()`**: multiplied by current combo *and* +1 combo | `:1256-1266`, `:1354-1356` |
| Bail | **−25**, combo 0, timer 0, `v=0`, manual/grind cleared | full reset | `:5405-5417` |
| Combo idle | timer −dt each frame; at ≤0 combo = 0 (cliff) | — | `:6152-6155` |

Physical caps that bound the faucets: full-charge ollie airtime on the flat
is `2 × 6.2 / 9.81 ≈ 1.26 s` (`airV = 2.6 + 3.6·charge/0.4`, `:6294`);
rider spin accumulates at 2.9 rad/s ≈ 166°/s (`:6231-6232`), so a flat
full ollie caps at ≈209° of spin; board flip rolls at 540°/s while
steering (`:6236`, skate only) — both from the *same* steer input;
shove-it advances at 9 rad/s toward a brake-press target (`:6239-6242`).

Per-trick landing values (flat, full charge, air 1.26 s, base 118.2):

| Trick | Base | At x1 | At x4 | At x8 |
|---|---|---|---|---|
| Plain ollie | 118 | 118 | 473 | 946 |
| +180 (spin 180°: +81) | 199 | 199 | 797 | 1,594 |
| +360 (spin 360°: +162) — *downhill/drop only, see Risk 5* | 280 | 280 | 1,122 | 2,243 |
| 360 + kickflip (+120) | 400 | 400 | 1,602 | 3,203 |
| 360 + kickflip + shove-it (+80) | 480 | 480 | 1,922 | 3,843 |
| Manual-pop ×2 of the above | 961 | 961 | 3,843 | **7,687** |

## Worked scoring math — typical 2:00 run (modelled, not telemetry)

Assumptions, stated so the table can be falsified by the proof-bar runs
below: skate, 120 s; 18 landed air tricks in chains of 2–4 within the 4 s
window (gaps reset combo), bases from the formula at feasible airtimes
(plain 86 @ air 0.8 s; 180 = 188 @ ≥1.1 s air — the minimum for 180° at
166°/s; kickflip-180 = 319 @ 1.26 s; shove-180 = 268 @ 1.1 s; one downhill
360 = 332 @ 2.0 s air); 3 manuals × 4 s starting at combo 0 (per-manual
integral: 0–2.4 s at x1 = 60, 2.4–4.0 s at x2 = 80, total 140); 8 grind
passes × 0.7 s (tick 11.2 base each, split x1/x2; lump 24 flat each);
challenges completed: First Blood (300 @ ×2), Manual 5 s (250 @ ×2),
Airtime 10 s (250 @ ×3) — airtime sum ≈18.6 s, manual total 12 s.

| Component | Count | Base | Paid (modelled combo) |
|---|---|---|---|
| Air tricks landing in x1 band (combo 0–1) | 6 | 902 | 902 |
| Air tricks landing in x2 band (combo 2–3) | 6 | 953 | 1,906 |
| Air tricks landing in x3 band (combo 4–5) | 4 | 925 | 2,775 |
| Air tricks landing in x4 band (combo 6–7) | 2 | 274 | 1,096 |
| Manuals 3 × 4 s (25 pts/s, rising mult) | 12 s | 300 | 420 |
| Grinds 8 × 0.7 s (tick + flat lump 24) | 8 | 282 | 326 |
| Challenges ×3 (First Blood, Manual, Airtime) | 3 | 800 | 1,850 |
| **Total** | | **4,436** | **9,275** |

Sensitivities from the same composition: combo off everywhere (all x1,
challenges flat) = **4,436 (1.77× target)**; half the tricks/manuals at
flat pay ≈ **2,061 (0.82× target, fail)**. The 2,500 mark is reachable
flat by a competent player and unreachable flat by a casual one — the
combo then multiplies the spread by ~2× on top. Best-score chase above
9k is dominated by *chaining density* (tricks inside 4 s windows), which
the results screen does not report (no peak-combo or bail count,
`:6031-6049`).

## Top 5 inflation / deflation risks

### 1. Inflation — challenge bonuses are combo-leveraged and out-pay the target alone
All 9 bonuses sum to 2,800 base vs the 2,500 pass mark (`:1256-1266`,
`:93`), and every completion pays through `award()` (`:1356`), i.e.
×current multiplier *and* +1 combo (`:5389-5394`). At x8: Photo Tour 500
→ 4,000, Dodge 400 → 3,200, First Blood 300 → 2,400 — any one of these
single-handedly passes the run. First Blood is also self-referential: it
fires the frame score crosses 500 (`:6469`) and then pays 300×mult toward
the score it celebrates. Two identical acts pay 8× apart purely by
completion order.

### 2. Inflation — held manual is a risk-free faucet with a resettable pressure curve
25 pts/s pre-multiplier (`:6278`), timer floored at 1.2 s every frame
(`:6279`), +1 combo per 1.2 s (`:6280`). A single 20 s hold integrates to
**2,320 pts** (60+120+180+…+420 over the x1→x7 staircase, then 200/s at
x8) — nearly the pass mark from one straight street, no obstacle needed.
The only counter is manual pressure (`:6266-6273`), and it keys off
`manual.t`, which resets to 0 on release/re-grab (`:6256`, `:6259`):
pulse the manual (hold a few seconds, release, re-grab inside the 1.2 s
timer floor) and pressure never matures while the combo survives. The
manual-pop ×2 (`:6302-6305` → `:5474-5476`) then doubles the exit trick.

### 3. Inflation — air-trick stacking multiplies three bonuses from one input
Spin, flip, and airtime all accrue from the same held steer (`:6231-6236`),
shove-it from an independent brake tap (`:6239`), and the pop ×2 applies
to the *sum* before `award()` applies the combo multiplier a second time
(`:5474-5477`, `:5389-5391`). Worst case on the flat is bounded by physics
(see Risk 5), but one manual-pop kickflip-180 at x8 pays
319 × 2 × 8 = **5,106** — 2.0× the pass mark for one landing. EV makes
spam rational: at combo 6 (x4) that trick pays 2,552 landed vs a −25
bail tax (`:5409`); even at 30% success EV ≈ 748 before opportunity cost,
matching a certain plain 180 at x4 (752).

### 4. Deflation (and inflation's twin) — no decay, only a cliff; continuous tricks are inconsistent with each other
Combo never decays gradually: timer expiry zeroes it (`:6154`), while
holding a manual or grind re-floors the timer at 1.2 s *every frame*
(`:6279`, `:6408`), so a held trick freezes expiry indefinitely. The
multiplier is a latch, not an economy: full value or nothing, with the
4 s window the only skill gate. Meanwhile the grind exit lump bypasses
the multiplier entirely (`:6390`, added raw to `state.score`) while its
companion tick is multiplied (`:6407`) — the two continuous tricks price
opposite ways, and the grind double-counts (tick during + lump at exit).
Spot reuse never decays either: `state.spots` (Set of indices, `:6378`)
only feeds the results line (`:6044`); the 15th pass on one 4 m ledge
pays exactly like the 1st.

### 5. Deflation — spin pay is physically capped below its own labels; bail tax is noise early, cliff late
Max spin on a flat full ollie is ≈209° (2.9 rad/s × 1.26 s, `:6231`,
`:6294`), so the 360 label (≥330°, `:5463`) needs ≥2.0 s of air and the
720 label (≥660°) ≥4.0 s — both only on drops/downhill, never on the
flat where most tricks happen. Kickflip (540°/s) *is* flat-feasible.
Scoring also rounds spin to the nearest 180 (`:5460`), so 90° earns the
full 180 pay (+81) while labelled "Ollie". On the sink side, bail is a
flat −25 floored at 0 (`:5409`): free at run start, and at x8 the real
cost is the combo/speed reset (`:5407-5415`) — 14 events to rebuild x8 —
which no number on screen communicates. Bails also fire from collisions
at speed (`:6345`, `:6358-6359`) at the same −25, so the tax does not
distinguish trick risk from traffic risk. (Survival bail additionally
costs health/stamina, `:5410-5413`; timed-run scoring is unaffected.)

Best-score chase, for completeness: best persists in `rsw.best`
(`:120-135`), updates at finish (`:6031-6036`) and on quit/pause paths
via `rememberBest()` (`:5798`, `:5969`, `:6000`) — a farm run quit early
still banks. No outlier trimming, no decay; one manual-farm best stands
forever. In survival the score still accumulates via the same paths but
results report the haul, not the score (`:6027-6029`, `:138`).

## Tuning slices (S/M/L, with numbers)

### S — constants at existing lines, no new systems
- **S1. Challenges pay flat, and do not feed combo.** Completion pays
  `def.bonus` ×1 through a no-multiplier path beside `award()` (`:1356`),
  no +1 combo. Effect: all-9 sum drops from up to 22,400 (x8) to a fixed
  2,800; modelled run drops 1,850 → 800.
- **S2. Bail tax scales.** `−max(25, round(0.10 × score))` at `:5409`
  (at 5,000 pts a bail costs 500; at 200 pts, 25). Combo/speed reset
  unchanged. Makes late-run bail EV honest without touching early game.
- **S3. Grind lump consistency.** Multiply the exit lump by `comboMult()`
  (`:6389-6390`): a 0.7 s pass at x2 goes 22.4 tick + 24 lump = 46.4 →
  22.4 + 48 = 70.4. Or delete the tick and keep lump×mult — pick one
  pricing rule for continuous tricks.

### M — one systems pass each, still no new assets
- **M1. Replace the cliff with stepped decay.** On timer expiry, drop one
  multiplier level per 1.5 s (combo −2 per step) instead of combo = 0
  (`:6152-6155`): x8 → x1 over ≈10.5 s idle. Keeps the chase alive across
  gaps between spots; removes the all-or-nothing window.
- **M2. Manual diminishing returns + pressure carry-over.** Rate
  25 pts/s for 0–5 s of cumulative manual, 15 pts/s 5–10 s, 8 pts/s after;
  combo tick per 2.4 s (not 1.2 s) after 10 s; `manual.t` effect decays
  over 5 s of release instead of resetting (`:6259`, `:6266`, `:6278-6280`).
  A 20 s hold then pays ≈1,250 instead of 2,320, and pulse-farming dies.
- **M3. Spot reuse decay + medal tiers.** Grind pay per spot index ×0.75^n
  per run (n = prior passes; `state.spots` Set → counts, `:6378`), reset
  on visiting a new spot. Replace the binary 2,500 with medals
  2,500 / 5,000 / 9,000 (`RUN_TARGET`, `:93`, `:6038-6041`) so the
  modelled competent run (9,275 today, ≈5,500 after S1–S3/M2) has a top
  end to chase.

### L — owner calls, larger swings
- **L1. Banked combo.** Tricks accumulate into a pending bank ( ×mult
  applied at bank time); bank settles after 2 s clean riding or on a
  clean manual-to-grind transition; bail forfeits the bank instead of
  −25. This is the Tony Hawk structure the current latch imitates; it
  makes Risk 3's EV negative until landed and gives M1 something to
  decay. Touches `award()`/`scoreTick()`/`bail()` wholesale.
- **L2. Trick-class diminishing.** Same landing name (labels exist at
  `:5463-5477`) pays ×0.85^n within a run until a different class lands.
  Needs a per-run counter keyed by name; kills repeat-olive farming on
  one straight without any level changes.

## Proof bar (scripted trick sequences)

This audit ran no browser. Before any slice above is called done, drive
these sequences headlessly via the existing probes (`window.__rsw` state/
trick/manual handles and `setManualPitch`, `:5351-5361`; pitch forced to
0 for held-manual rows) and record `state.score` after each step.
Expected values are today's shipped math; sliders must move them as
noted, not merely move the menu.

1. **Air ladder:** 5 plain full-charge flat ollies (air 1.26 s, base
   118.2), each <4 s apart, no spin/flip. Expected cumulative:
   118 / 236 / 472 / 708 / **1,063** (mults x1,x1,x2,x2,x3; `award()`
   rounds per trick).
2. **Manual hold:** one 20 s held manual, pitch pinned. Expected
   **2,320** pts, combo 14 at t≈16.8 s. Post-M2 target ≈1,250.
3. **Manual → pop:** scripted manual-pop kickflip-180 landing at combo 3
   (x2) after a 4 s manual. Expected manual 140 + landing
   round(319.2 × 2 × 2) = 1,277 → **1,417** (drive charge time explicitly;
   ollie charge ticks add ≈40 if the manual is held through the charge).
4. **Challenge at x8:** set combo 14, force Dodge completion (400).
   Today: **+3,200**, combo 15, timer 4.0. Post-S1: +400, combo unchanged.
5. **Grind pass:** 0.70 s grind at x2. Today: tick 22.4 + lump 24 =
   **46.4**, combo +1 on exit (timer > 0.6). Post-S3: 70.4.
6. **Decay probe:** combo 14, timer 4.0, ride idle. Today: x8 at 3.9 s,
   x1 at 4.1 s (cliff). Post-M1: stepped x8→x7→… per 1.5 s.
7. **Bail probe:** score 1,000, combo 14 → bail. Today: **975**, combo 0,
   `v=0`. Post-S2: 900.
8. **Full-run regression:** the modelled composition above (18 air tricks
   in the stated bands, 12 s manual, 8 grinds, 3 challenges) scripted or
   driven end-to-end over 120 s; record score at 60 s/120 s and peak
   combo. Today’s formula expectation ≈**9,275**. Any slice claiming a
   better curve must move this number and rows 1–7 in the same table.
   Phone-size viewport, no console errors — desktop/headless evidence is
   supporting only, per repo rule.
