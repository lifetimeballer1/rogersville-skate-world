# SWARM3 20261214 — Downhill / grade tuning implementation spec (lane S)

Sources read 2026-12-14 via junction at boss batch1 `93fc92e` ("skate/longboard
drag 0.40"): `web/game.js` VEH `:197-224`, speed update `:6190-6235`,
`VEH_CAT` `:229-233`, record keys `:121-136,1274-1279`, day lengths `:92-105`;
`SWARM3_20261214_terrainplay.md` (lane-S source, §S), `SWARM2_20261214_skate_tuning.md`
(B1 drag math). This spec **applies nothing** — diffs in §Spec are snippets for
the boss. Equilibria and TL timings recomputed this run from the code equations
at 60 fps (Python, constant-grade windows; limits §Method).

**Batch1 verified by grep:** `drag: 0.40` at `:198` (skate) and `:218`
(longboard) ✓. Grade factor still `0.85` (`:6219`) and clamp still `maxV * 1.25`
for all rigs (`:6220`) — lane S is not yet in the tree. No test pins any of
these constants (`tests/` grep: no `drag:` / `1.25` / grade hits).

## Verdict

**GO, sequenced S1 (grade factor) then S2 (car clamp), with an era-key bump
landing with S1.** Recomputed headline effects:

- **Skate/longboard** (drag 0.40 already live): flat 13.0 → **17.9 mph**;
  on TL's steepest −10.1% it goes 16.4 → **22.4 mph (clamp-pinned)**. The
  grade needed to pin the clamp collapses from −27.6% to **−8.2%**, i.e.
  ordinary TL descent territory — downhill skate becomes real, and
  clamp-pinning on descents becomes the #1 feel risk.
- **Cars** (sedan/pickup/SUV + ATV, see car-cat below): top speed falls
  12% everywhere flat/downhill (61.5 → 54.1 mph sedan). Hills stay invisible
  downhill (still clamp-bound) and, for the sedan, uphill too below +13.5%
  grade. The clamp cut is a top-speed honesty fix, not a downhill fix.
- **Bike/ebike:** small in both directions (downhill +0.4 mph, uphill
  −0.8 mph at +9%) — grade factor 1.0 is the only mover; flat unchanged.

## Glossary (6)

- **Grade factor (GF):** the `0.85` multiplier on `9.81 * grade` at `:6219`
  (lane S: → 1.0). Scales slope acceleration only; grounded only.
- **Clamp multiplier:** hard cap `maxV * 1.25` at `:6220` (lane S: car-cat
  → 1.10, others stay 1.25).
- **Car-cat:** `player.type` category (`car`/`pickup`/`suv`, `:6226` pattern),
  not `vehType`. Via `VEH_CAT` (`:229-232`) it includes police/taxi→car,
  farm→pickup, trail→suv **and atv→car** — an atv cut to 1.10× is a
  consequence to confirm, not a surprise.
- **Equilibrium `v_eq`:** steady speed, gas held, grounded, no brake/steer:
  `(accel − 9.81·GF·grade) / drag_eff`, capped at the clamp. Coast terminal
  is the same with `accel = 0`.
- **Era:** the physics generation a saved record was set under. Records are
  unversioned single keys today (`rsw.best` `:123`, `rsw.challenges` `:1274`).
- **Manual drag ×0.25:** `:6218` scales drag while `(manual || manualWanted)`;
  lane S does not touch it, but drag 0.40 changes its absolute value.

## Before / after equilibria (gas held, grounded, not manual)

BEFORE = pre-batch1 drag 0.55 skate, GF 0.85, clamp 1.25 all.
AFTER = drag 0.40 skate (live), GF 1.0, car-cat clamp 1.10 / others 1.25.
Cells are mph (HUD unit, `v × 2.237`); m/s = mph / 2.237. Grades: TL steepest
50 m −10.1%, mid −5%, flat, +5%, TL/Lee uphill +9% (terrainplay §Inventory).

| Vehicle (maxV, accel, drag B→A) | Cap B→A mph | −10.1% B→A | −5% B→A | Flat B→A | +5% B→A | +9% B→A |
|---|---|---|---|---|---|---|
| skate / longboard (8, 3.2, 0.55→0.40) | 22.4→22.4 | 16.4→**22.4 pin** | 14.7→20.6 | 13.0→17.9 | 11.3→15.2 | 10.0→13.0 |
| bike (11, 2.6, 0.35) | 30.8→30.8 | 22.0→22.9 | 19.3→19.8 | 16.6→16.6 | 14.0→13.5 | 11.8→11.0 |
| ebike (12, 3.4, 0.35) | 33.6→33.6 | 27.1→28.1 | 24.4→24.9 | 21.7→21.7 | 19.1→18.6 | 16.9→16.1 |
| car / police / taxi (22, 5.2, 0.16) † | 61.5→54.1 | 61.5→54.1 pin | 61.5→54.1 pin | 61.5→54.1 pin | 61.5→54.1 pin | 61.5→54.1 pin |
| pickup / farm (21, 4.8, 0.17) † | 58.7→51.7 | 58.7→51.7 pin | 58.7→51.7 pin | 58.7→51.7 pin | 57.7→51.7 pin | 53.3→51.5 (≈pin) |
| suv / trail (20, 4.6, 0.18) † | 55.9→49.2 | 55.9→49.2 pin | 55.9→49.2 pin | 55.9→49.2 pin | 52.0→49.2 pin | 47.8→46.2 |
| atv (18, 3.6, 0.18) † cat=car | 50.3→44.3 | 50.3→44.3 pin | 49.9→44.3 pin | 44.7→44.3 pin | 39.6→38.6 | 35.4→33.8 |

† car-cat clamp 1.10 in AFTER. "Pin" = uncapped `v_eq` above cap.

Saturation / fall-below grades (gas held, solve `v_eq = cap`):

| Rig | Grade to pin clamp downhill B→A | Uphill grade where `v_eq` falls below cap B→A |
|---|---|---|
| skate | −27.6% → **−8.2%** | n/a (eq below cap flat in both) |
| bike | −26.5% → −22.6% (never on real roads) | n/a |
| ebike | −22.2% → −18.9% (never) | n/a |
| sedan | pinned even flat both | +9.6% → +13.5% |
| pickup | pinned even flat both | +4.1% → +9.1% |
| suv | pinned even flat both | +1.2% → +6.5% |
| atv | −5.4% → pinned even flat | flat already below cap B; +0.4% A |

**Decomposition (skate):** drag 0.40 alone (GF still 0.85) gives −10%:
10.0 pin (same), −5%: 9.04 m/s vs AFTER 9.23, +9%: 6.13 vs AFTER 5.79.
So batch1 did most of the downhill work; GF 1.0 adds +0.19 m/s at −5%
and *costs* −0.34 m/s at +9%. GF is a bike/car/uphill knob, not a skate
downhill knob — do not credit it for the TL gains below.

## TL downhill timing estimates (arc 1200–1500, ~300 m, ~16 m drop)

Constant-grade ODE sims at 60 fps, gas held, entering at each era's flat
equilibrium. Real route grades vary (steepest 50 m −10.1%, baked ±2 m spots
to −13.3%); treat as brackets, not predictions. BEFORE peaks match
terrainplay's baked-grid sim (skate 16.5 mph) within 0.1 mph.

| Window | skate B→A | bike B→A | ebike B→A | sedan B→A | pickup B→A | suv B→A |
|---|---|---|---|---|---|---|
| 300 m @ sustained −5.3% (segment avg) | 45.5→**32.6 s** (−12.9) | 34.9→34.1 | 27.7→27.2 | 10.9→12.4 (+1.5) | 11.4→13.0 (+1.6) | 12.0→13.7 (+1.6) |
| 300 m @ sustained −10.1% (bound) | 41.2→30.3 s | 31.2→30.0 | 25.3→24.6 | 10.9→12.4 | 11.4→13.0 | 12.0→13.7 |
| Steepest 50 m @ −10.1%, flat-eq entry | 7.2→5.3 s, ends 16.4→22.4 mph | 5.7→5.5 | 4.6→4.5 | 1.8→2.1 | 1.9→2.2 | 2.0→2.3 |

Score exposure: a skate TL-descent routing saves ~13 s of the 120 s timed
run (`RUN_SECONDS` `:92`) vs BEFORE — at 8–10 m/s approach speeds that is
roughly one extra street block of trick opportunities per descent. This is
the main timed-score inflation vector (see Risks), already mostly incurred
by batch1; lane S adds ~0 s of it on the segment average.

## Interactions: manual ×0.25 and the air case

**Manual (`:6218`, unchanged by lane S, changed in absolute terms by batch1):**

- Skate manual effective drag: 0.55×0.25 = 0.1375 → **0.40×0.25 = 0.100 /s**.
  Coast (brake held = manual input, no gas) terminal on −10%:
  B 6.06 m/s (13.6 mph) → A **9.81 m/s (21.9 mph)**, i.e. a no-gas manual
  down TL's steepest pitch now *accelerates toward the 10 m/s clamp*
  instead of bleeding speed. Flat manual coast 8→2 m/s stretches
  ~10.1 s → ~13.9 s (pitch bail at 35° usually ends it first). Manual
  entry speed also rises (cruise 8.0 vs 5.8); stiffness term `0.015·v`
  (`:6276`) adds only ≈+0.03 — negligible.
- Bike wheelie *is* gas-held (`manualWanted` on `input.gas`, `:6202-03`), so
  its manual equilibrium is accel/(0.25·drag) = 29.7 m/s → clamp-pinned at
  13.75 m/s flat and downhill, and still pinned uphill to +14.2% grade
  (A). Pre-existing behaviour; GF 1.0 only moves the pin threshold
  slightly. Skate manual+gas (both pedals) likewise pins at clamp — same
  note, not new.
- Guard metric: manual duration + exit cause (skate_tuning M3) on descent
  vs flat, per build. A manual that cannot be braked out of below clamp
  speed on a −10% pitch is a feel fail, not a score exploit to tune away
  blindly — retune ×0.25 only with that data, as its own knob.

**Air case (`trick.air > 0.0001`):**

- Grade term is gated grounded-only (`:6219`): **GF 1.0 has zero effect on
  airtime, apex, or trajectory.** No "grade in air" falsifier risk.
- Drag (`:6218`) and clamp (`:6220`) are unconditional: in air `v` still
  decays at `drag·v` (or rises toward `accel/drag` if gas held — skate A:
  exactly 8.0 m/s, vs B 5.8). Entry-speed gains carry linearly into ollie
  distance (~+38% flat full-charge carry, skate 5.8→8.0 m/s entry at
  unchanged ~1.26 s airtime). Car clamp cut trims any future crest-launch
  carry by 12% at entry; vertical ballistics unchanged.
- Downhill ollies still land on the flat-datum `air` integrator with z
  snapped to the grid (terrainplay Risk 5c) — slope-aware landing is the
  separate M-slice, explicitly **not** in lane S. Do not let S be sold as
  fixing downhill air.

**Reverse:** grade term applies while reversing too (canRev rigs), so GF 1.0
strengthens hill rollback ~18% when backing on a grade. Clamp lower bound
(`-maxRev`) unchanged. Minor, listed so it is not discovered as a bug.

## Spec (exact constants/lines — NOT applied)

Current lines at batch1 HEAD (`93fc92e`); terrainplay's `:6209/:6210` are
now `:6219/:6220` (+10 from batch1's fps-meter/overlay additions).

**S1 — grade factor 0.85 → 1.0** (one line, `:6219`):

```diff
-  if (trick.air <= 0.0001) player.v -= 9.81 * grade * 0.85 * dt;
+  if (trick.air <= 0.0001) player.v -= 9.81 * grade * dt;
```

Effect: slope accel ×1.176. Skate −10% push 0.83→0.98 m/s²; bike uphill
+9% eq 5.28→4.91 m/s (the only rig family made strictly slower uphill).

**S2 — car-cat clamp 1.25 → 1.10** (one hunk, after `:6210` `maxRev`, before
the gas line `:6213`; `isCar` at `:6226` is defined *after* the clamp, so
lane S cannot reuse it in place — inline the category test):

```diff
   const canRev = player.type !== 'skate';
   const maxRev = player.type === 'bike' ? 1.5 : 3.5;
+  // Over-maxV overshoot: cars-cat are capped near their listed top
+  // (their drag equilibria otherwise pin the 1.25x cap on any grade).
+  const over = (player.type === 'car' || player.type === 'pickup' ||
+                player.type === 'suv') ? 1.10 : 1.25;
   ...
-  player.v = clamp(player.v, canRev ? -maxRev : 0, V.maxV * 1.25);
+  player.v = clamp(player.v, canRev ? -maxRev : 0, V.maxV * over);
```

Keying on `player.type` (category) is deliberate: it covers police/taxi/farm/
trail variants and atv exactly as `isCar` (`:6226`) does. Keying on
`vehType` would silently exempt atv and the variants — the P5 proof below
catches that miswire. Optional same-diff cleanup: reuse `over`'s test for
`isCar` at `:6226` — cosmetic, boss's call, do not bundle silently.

**Era bump (lands with S1, one-time copy, no deletion):** first run under
era E3 copies current `rsw.best` → `rsw.best.e2` and `rsw.challenges` →
`rsw.challenges.e2` (preserving the batch1-drag generation), then reads/
writes `rsw.best.e3` / `rsw.challenges.e3`. Old keys stay in localStorage
(recoverable, zero data destruction). Survival saves (`SURV_KEY` etc.)
untouched — inventory/base state is not a record.

**Explicitly not in lane S:** manual ×0.25 retune, slope-aware landing,
crest launch, named `GRADE_FACTOR`/`CLAMP` constants (house style is inline
literals; extraction is a refactor, not tuning), traffic/AI cruise speeds
(separate code path, `:1822`), survival day-length retune (re-audit after
phone data, §Risks).

## Top risks

1. **Skate clamp-pinning on ordinary descents (RISK, #1).** Pin threshold
   −8.2% (A) vs TL steepest −10.1% sustained 50 m and baked ±2 m spots to
   −13.3%: testers will sit at 22.4 mph through the whole steepest window
   at 60 fps sim; brake 7.0 m/s² stops from 10 m/s in ~7 m plus reaction.
   Watch: seconds-at-clamp + "out of control" verbatim (skate_tuning M7)
   on P1. If it fails, the recorded follow-up knob is the skate clamp
   multiplier (1.25 → 1.10), *not* drag — do not pre-emptively stack it.
2. **Record incomparability, already incurred (RISK).** `rsw.best`
   (`:123,132`) and challenge bests (`:1274-1279`) are single unversioned
   keys. Batch1 (drag) already invalidated pre-`93fc92e` bests for skate;
   lane S invalidates them again (car tops −12%, bike uphill −7%, skate
   downhill routes ~13 s faster per TL descent). Without the era bump,
   "best" silently mixes three physics generations. With it, E2 bests are
   preserved but no longer displayed as current — a product call for the
   boss, stated here so it is made deliberately.
3. **Survival pacing drift (RISK).** Day lengths (`:98-100`) were set from
   old cruises (comment `:95`: bike 7.43 m/s — flat eq unchanged, so
   bike-tier days hold on flat; Day-1 skate 240 s at 5.82 → now 8.0 m/s =
   +37% range/day on flat, more downhill). Car-tier Day 5+ (120 s) loses
   ~12% top speed. Net: Day 1 easier/farther, car days shorter-legged.
   Lane S ships without retuning; a pacing re-audit is the follow-up, and
   P2's uphill numbers are its input.
4. **Uphill bike/ebike regression (small, real).** GF 1.0 with no drag
   change: +9% eq 11.8→11.0 mph bike, 16.9→16.1 ebike; Lee St +9.5% crawl
   4.77 m/s. Survival bike-tier travel on climbs gets measurably slower
   while descents barely gain (+0.9 mph). Acceptable if P2 confirms the
   dip is ≤1 mph — that is the pass bar, not zero.
5. **Phantom-grade amplification (RISK, inherited).** Grade is sampled
   ±2 m on a 3 m grid; baked spikes reach −16.8% at junctions (terrainplay
   Risk 5). GF 1.0 amplifies every spike's accel by 17.6%. For skate at
   those spots it is clamp-masked; for bike it is a ±0.3 m/s² kick —
   noticeable, probably fine, but P7/P2 phone runs must not be read off
   a junction mouth. No sampler change in S.
6. **ATV surprise (RISK, small).** atv is car-cat (`VEH_CAT` `:231`), so S2
   cuts its flat top 44.7→44.3 (eq-bound→pin) and downhill 50.3→44.3 mph.
   If the boss wants atv exempt, that is a deliberate `vehType` carve-out
   in S2 — say so in the diff, don't discover it in P5.

## Slice order

1. **Era-key bump in the same build as S1** (copy-migrate, §Spec). Records
   honesty precedes physics claims; retroactively labels batch1 as E2.
2. **S1 GF 0.85→1.0** (`:6219`, one line). Phone P2, P3, P6, P7.
3. **S2 car-cat clamp 1.10** (`:6210` region, one hunk). Phone P1, P5, P2.
4. **Re-audit, do not retune blind:** survival day lengths + timed-run
   score inflation from P1/P2 phone numbers; manual ×0.25 only if P4
   indicts it. Each is its own later knob.

Never stack S1+S2 in one phone session without the P2 between-reading:
GF moves bike uphill, clamp moves car flat — same-session stacking makes
P5's sedan-flat check unable to attribute a miss.

## Proof bar (P1–P7 adapted from terrainplay, phone 390×844, HUD mph)

Sim expectations are this run's recomputation (exact equations, 60 fps,
gas held from segment start at flat equilibrium unless noted). Phone pass =
HUD plateau within ±2 mph of AFTER sim, two runs per vehicle. Precondition
flat check (10 s hold-Go, flattest ≥30 m): skate 17.9, bike 16.6, ebike
21.7, sedan 54.1, pickup 51.7, suv 49.2, atv 44.3 mph. (If sedan flat shows
61.5, S2 did not land or keyed wrong rigs — stop, do not proceed to P1.)

| # | Drive | Segment | Expected AFTER (mph) | Pass signal |
|---|---|---|---|---|
| P1 | TL downhill run | arc1200–1500 (−29,−618)→(−175,−592) | skate **22.4 pin** on steepest window (≥21 HUD), bike ~22–23, ebike ~28, sedan/pickup/suv pinned 54.1/51.7/49.2 | skate ≥21 on steepest 50 m; cars pinned at new caps = Risk 1/2 confirmed on device; log seconds-at-clamp |
| P2 | TL uphill test | arc3200–3450 (−16,886)→(−40,1034) | skate sags to ~13.0 (@+9%), bike 11.0, ebike 16.1, sedan still 54.1 pin, pickup ~51.5, suv 46.2 | bike dip vs flat ≤1 mph from BEFORE-relative loss (11.8→11.0); sedan dip 0 (Risk table confirmed); skate dip ≥4 mph vs P1 |
| P3 | Crest ollie, air falsifier | Church crest arc448 (2698,−2172), full-charge ollie flat then downhill side | airtime ~1.26 s **unchanged** by S1 (±0.03 s); carry distance up ~38% skate (entry 8.0 vs 5.8) | airtime equal before/after proves GF is grounded-only in shipped build; any airtime change = wrong diff, revert |
| P4 | Manual downhill | TL steepest pitch, skate manual coast no-gas, enter ~17.9 mph | decays toward 21.9 mph terminal — i.e. **holds ≥15 mph ≥5 s**, brake-out only via pitch exit/bail, not coast-down | if tester cannot exit without bail and reports loss of control ≥2×, ×0.25 retune becomes its own S3 knob; record exit causes |
| P5 | Car-cat honesty incl. atv trap | flat ≥30 m each: sedan, pickup, suv, **atv**, police | 54.1 / 51.7 / 49.2 / **44.3** / 54.1 | atv at ~44 confirms category keying; atv ~50 = vehType miswire, fail S2; police = sedan confirms variant coverage |
| P6 | Coast downhill (no gas) | TL arc1200–1500, skate enter 17.9 mph, release Go | decays toward 5.5 mph (@−10% terminal 2.45 m/s) with τ=2.5 s: still ~7 mph after 5 s sustained steep pitch (B: ~4 mph, τ=1.8 s) | proves coast-downhill is possible but slow post-drag; if it reads as "never slows," Risks 1+4 both live |
| P7 | Valley pump + junction guard | Rose arc250–550 valley pair; repeat one junction-mouth sample on TL | skate gas-held holds ~17.9 through valley; junction spike kick ≤±1 mph HUD wobble for bike | pump baseline for a future timed segment; guard proves Risk 5 amplification is cosmetic on phone |

## Method & limits

Equilibria are closed-form from the shipped equations (`:6213` gas,
`:6218` drag incl. ×0.25 manual, `:6219` grade, `:6220` clamp; brake off,
steer scrub `:6233-35` excluded — carving at speed lowers real plateaus by
up to ~0.09·v/s while steering). TL timings are constant-grade 60 fps ODE
integrations entering at flat equilibrium, bracketing the real varying
profile; terrainplay's baked-grid BEFORE peaks (skate 16.5 / bike 21.7 /
ebike 26.5 mph on arc1200–1500) validate the model within ~0.5 mph.
Phone fps (30–120, dt-capped below 20 fps) will move plateaus a few %.
No browser, Blender, or phone run performed (cloud/light); no code changed.
Skipped: traffic-car cruise interaction, bridge-deck grades, and any
sampler/landing change — each is outside lane S by construction.
