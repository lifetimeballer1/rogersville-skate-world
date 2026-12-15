# SWARM2 2026-12-14 — Skate Tuning A/B Build Order (one knob per build)

Source audit: `docs/coverage/SWARM_20261214_skatefeel.md`. Evidence: `web/game.js`
at HEAD `9a35bbd`, re-verified this pass (table §1). No code edited by this doc;
constants below are the exact values each future build must set. Phone touch is
the acceptance target (portrait ~390×844); keyboard/desktop evidence never
counts as a pass.

## 0. Build order at a glance

| Build | Single knob | Exact change | Headline prediction |
|---|---|---|---|
| B0 | — (baseline) | current HEAD constants | flat equilibrium 5.82 m/s (13 mph) |
| B1 | skate drag | `drag 0.55 → 0.40` (skate + longboard) | flat equilibrium 8.00 m/s = `maxV` (18 mph) |
| B2 | combo window | `comboTimer 4.0 → 5.0 s` + timer bar | +25% link window, visible expiry |
| B3 | ollie buffer | latch airborne press ≤0.12 s | early presses pop on landing, not discarded |

Order rationale: drag first because approach speed feeds everything downstream
(manual stiffness has a `0.015·v` term, `game.js:6266`; trick distances scale
with v), so its effect must be measured before combo/buffer changes add noise.
Combo second (window + display, no physics). Buffer last: it is the only slice
touching input state near the charge reset at `:6309`, so it gets the cleanest
baseline to regress against. Each build is one revertable diff; never stack
two builds in one phone session.

## 1. Verified constants on current HEAD (9a35bbd)

| Claim | Line | Verified text |
|---|---|---|
| Drag applied `v -= drag·v·dt`, ×0.25 in manual | `:6208` | `player.v -= V.drag * player.v * dt * ((manual \|\| manualWanted) ? 0.25 : 1)` ✓ |
| Grade force, grounded only | `:6209` | `if (trick.air <= 0.0001) player.v -= 9.81 * grade * 0.85 * dt` ✓ |
| Speed clamp | `:6210` | `clamp(player.v, …, V.maxV * 1.25)` → skate ceiling 10.0 m/s (22 mph) ✓ |
| Combo timer set on award | `:5394` | `state.comboTimer = 4.0` ✓ |
| Combo hard-zero on expiry | `:6152-54` | `comboTimer -= dt; if (<= 0) state.combo = 0` ✓ |
| Multiplier | `:5376` | `Math.min(8, 1 + Math.floor(state.combo / 2))` (×8 at 14 events) ✓ |
| Ollie charge grounded-only, cap 0.4 s | `:6290-91` | `if (held && grounded && !grind && canOllie) charge = min(0.4, charge + dt)` ✓ |
| Pop on release, min tap airV 2.6 | `:6293-94` | `released && grounded && … && charge > 0 && v > 0.3` → `airV = 2.6 + 3.6·(charge/0.4)` ✓ |
| Charge reset | `:6309` | `if (!held && grounded) trick.charge = 0` ✓ |
| Rider spin in air | `:6231-32` | `steer * 2.9 * dt` rad/s both heading and `trick.spin` ✓ |
| Board flip in air | `:6236` | `steer * (540 * π/180) * dt` = 9.42 rad/s ✓ |
| Landing tolerance / flip-bail | `:5450`, `:5455` | `TOL = 1.0` rad; `flipOff > TOL → bail()` ✓ |
| Bail penalties | `:5409`, `:5415` | score `−25`; `player.v = 0` (full stop) ✓ |
| Skate/longboard vehicle row | `:197`, `:217` | `maxV 8, accel 3.2, brake 7.0, drag 0.55, turn 2.7` (identical rows) ✓ |
| Grade sampling | `:6186-88` | heights ±2 m ahead/behind heading, `grade = (ahead − behind) / 4.0` ✓ |
| Manual combo floor / tick | `:6279-80` | timer ≥1.2 s; +1 combo per 1.2 s ✓ (grind mirrors at `:6408-09`, exit reset 3.0 at `:6397`) |
| Manual bail / entry | `:6274`, `:6192` | `\|pitch\| > 35° → bail()`; entry needs `v > 2` ✓ |
| HUD speed / combo display | `:5486-93` | integer mph (`v × 2.237`); combo shows `xN` only, **no timer bar** ✓ |

All five lines named in the brief (`:6208`, `:5394`, `:6290`, `:6231/:6236`,
`:5415`) match the source audit exactly; nothing has drifted.

## 2. B1 — Drag 0.55 → 0.40 (first knob)

**Change (only this):** `drag: 0.55 → 0.40` at `game.js:197` (skate) **and**
`:217` (longboard — same knob, same value; changing only one splits two
near-identical vehicles). Do not touch bike `drag: 0.35` (`:199`), `accel 3.2`,
`maxV 8`, carve scrub (`:6224`), or the manual ×0.25 factor (`:6208`) — the
0.25 is re-tuned only after B1 data, never blindly with it.

**Math** (gas held, grounded, not manual): `dv/dt = accel − drag·v − 8.336·grade`,
so equilibrium `v_eq = (3.2 − 8.336·grade) / drag`.

| Grade | B0 (0.55) | B1 (0.40) | Note |
|---|---|---|---|
| Flat (0%) | 5.82 m/s · 13 mph | **8.00 m/s · 18 mph = maxV** | headline metric |
| Uphill +5% | 5.06 | 6.96 | still above B0 flat until +10.5% grade |
| Downhill −5% | 6.58 | 9.04 | enters the 8–10 m/s overspeed band |
| Downhill −10% | 7.33 | 10.09 → clamped 10.0 | hits the 1.25× clamp (`:6210`) |

Derived: half-life `ln2/drag` 1.26 s → 1.73 s; coast distance from 8 m/s
(no gas) `v0/drag` 14.5 m → 20.0 m; manual effective drag `0.55×0.25 = 0.1375`
→ `0.40×0.25 = 0.100` su/s (coast in manual from 8→2 m/s: ~10.1 s → ~13.9 s,
but pitch bail at 35° normally ends manuals first — see §5).

### Grade-physics interaction check (`:6209`) — required before B1 ships

1. **Grade term is unchanged and grounded-only** (`trick.air <= 0.0001`):
   no airborne effect; B1 cannot alter airtime indirectly. ✓ by inspection.
2. **Downhill saturation threshold collapses.** With gas held, grade needed to
   reach the 10.0 m/s clamp: B0 needs −27.6% grade (`(3.2+8.336·|g|)/0.55 = 10`),
   B1 needs only −9.6%. **Risk:** on real DEM hills (grade sampled over ±2 m,
   `:6188`, so grades are local/smoothed, not route-average) testers may now
   pin at 22 mph on ordinary descents. This is the #1 B1 regression to watch;
   log peak mph + seconds at clamp (§5).
3. **Uphill is strictly kinder than baseline** for grades < +10.5% (table
   above): B1 uphill equilibrium stays above B0's flat 5.82 m/s everywhere a
   sane road goes. No hill-climb regression expected. ✓
4. **Coasting (no gas) barely moves:** downhill terminal `8.336·|g|/drag` at
   −5% is 0.76 → 1.04 m/s. The visible change is gas-held speed, not gravity
   feel. If testers report "floaty hills," suspect the longer half-life
   (slower speed decay when releasing Go), not `:6209`.
5. **Manual entry speed rises:** testers will enter manuals near 8 m/s instead
   of ~5.8 m/s; manual stiffness `0.55 + 0.11·t + 0.015·v` (`:6266`) rises
   slightly (≈+0.03 at +2.2 m/s — negligible), entry gate `v > 2` (`:6192`)
   unaffected. Manual duration metric (§3) is the guard.

**Pass bar (B1):** flat equilibrium ≥17 mph displayed (≥7.6 m/s) in a 10 s
hold-Go; pushes/min drops ≥20% vs B0; **and** no floor regression: ≥4/5
testers still pop a moving ollie unaided <30 s, and time-at-clamp on the
test descent does not produce "out of control" reports from ≥2 testers.
Fail → try `0.35` only if 0.40 under-shoots; if clamp-pinning is the failure,
the fix is a lower clamp multiplier (`:6210`), recorded as a new knob — not
drag refinement.

## 3. Metrics to log on every build (same protocol, same route)

Log per tester-run; identical route/order on B0–B3 so deltas attribute cleanly.

| # | Metric | Definition / open constants it pins |
|---|---|---|
| M1 | **Flat equilibrium speed** | Hold Go 10 s on the flattest ≥30 m stretch; record plateau mph from HUD (`:5486`, integer mph ⇒ ±0.22 m/s). Pins drag via `accel/drag`. |
| M2 | **Pushes/min** | Count Go re-presses (touch) during a 60 s flat cruise. B1 should cut this hard. |
| M3 | **Manual duration** | Median of 5 manual attempts: brake-hold entry (`v > 2`, `:6192`) until clean exit (`v ≤ 2`, `:6256`) or bail (`\|pitch\| > 35°`, `:6274`). Record exit cause. Must not collapse in B1 (speed ↑) nor inflate suspiciously. |
| M4 | **Landing window** | Flip-tolerance window is structural: `TOL 1.0 rad` (`:5450`) ÷ flip rate 9.42 rad/s (`:6236`) = **±106 ms**; spin equivalent `1.0/2.9` = ±345 ms of steer-hold. Log per charged ollie: steer-held ms in last 200 ms of air, outcome (clean / flip-bail `:5455` / pitch-bail / wall `:6345`). Expected **unchanged** B1–B3; it is the guard metric for the future M-slice (flip/spin split). |
| M5 | **Combo-end cause** | Timer expiry (`:6154`) vs bail (`:5408`) vs run end, per combo; plus tester verbal: "why did it end?" Correct attribution = Competence feedback working. |
| M6 | **First-trick latency** | Seconds from run start to first successful ollie (floor check, §source audit). |
| M7 | **Clamp dwell (B1+)** | Seconds at displayed 22 mph on the test descent; peak mph. |
| M8 | **Dead presses** | Ollie presses begun airborne that produce no pop (B3 target: zero within 120 ms pre-touchdown). Count by deliberate early-press drills, §6. |

Suggested per-run log fields: `build, tester, run, mph_plateau, pushes60,
manual_durs[], manual_exits[], ollies{clean,flipbail,pitchbail,wall},
combo_ends{timer,bail}, first_trick_s, clamp_s, dead_presses`. If a future
build adds instrumentation, emit exactly these fields (plus `v, grade,
comboTimer` sampled at events) — do not invent per-build one-off metrics.

## 4. B2 — Combo window 4.0 → 5.0 s + visible timer bar

**Change (only this slice):** `state.comboTimer = 4.0 → 5.0` at `:5394`, and a
timer bar in the combo HUD (`:5491-93`, currently `xN` text only). The bar is
display-only (reads `comboTimer`, writes nothing), so bundling is safe: if B2
metrics move, the cause-split is readable — M5 attribution accuracy measures
the bar; combo survival through 4–5 s gaps measures the number.

**Spec for the bar (implementer-ready):**
- Fraction = `clamp(comboTimer / comboWindow, 0, 1)` where `comboWindow` is
  set to `5.0` wherever award sets the timer (`:5394`), `3.0` on grind exit
  (`:6397`); manual/grind floors (`:6279`, `:6408`: `max(timer, 1.2)`) do not
  change `comboWindow`, so a floor-lifted timer shows a small bar refill —
  intended, it *is* extended time.
- Hide at `combo == 0` exactly as now (`hudCombo` opacity logic `:5492-93`);
  bar ≥44 px touch-safe is N/A (display only), but must be readable at arm's
  length on the test phone.
- **Unchanged in B2:** hard-zero expiry (`:6152-54`), multiplier curve
  (`:5376`), manual/grind tick rates. Stepwise decay (drop ×1 per 1.2 s idle)
  is variant B *after* B2 data — do not sneak it in.

**Prediction:** 4.0→5.0 s is +25% window; combos needing 14 events for ×8
(`:5376`) become linkable across one extra street-crossing gap. **Pass bar:**
testers correctly state combo-end cause ≥4/5 (vs B0/B1 rate), and ≥1
previously-dying link (manual→trick or grind→trick across a 4–5 s gap)
succeeds per tester by run 2; no score inflation >30% median at equal skill
(if inflated, the window — not the bar — is too generous; revert to 4.5 s as
the recorded follow-up knob).

## 5. B3 — Ollie input buffer 0.12 s

**Change (only this):** latch the ollie **rising edge** while airborne
(`!grounded`, between `:6290` charge and `:6309` reset). Rules, exactly:

1. On a rising edge while airborne, stamp `ollieBufferT = 0.12` (one slot,
   latest press wins; overwrite any older stamp).
2. Each frame while airborne: `ollieBufferT -= dt`; stamp expires at ≤0 —
   no pop, no charge (press released airborne = discarded, as today).
3. On the first grounded frame after landing, if `ollieBufferT > 0` **and
   ollie still held** and `!grind && v > 0.3` (same gates as `:6293`): seed
   charge accrual from that frame — i.e. treat the held press as grounded
   charge starting at touchdown (`:6290-91` logic), so hold→release pops
   normally afterward, tap still yields min `airV 2.6` (`:6294`). **No free
   pop on landing:** releasing during the buffered window before touchdown,
   or going to grind, cancels the buffer.
4. Clear the stamp on pop, on landing-without-pop, and on bail (`:5405-27`
   — add stamp clear there if the implementer touches `bail()`; `v = 0` at
   `:5415` and `−25` at `:5409` stay untouched in B3).
5. Keyboard path is identical (same `input.ollie` signal) — acceptance is
   still phone-only, but no platform branch is needed.

**Edge cases:** buffer during a manual-pop air (`:6302-05`): manual clears on
leaving ground (`:6256`), so a buffered pop after landing gets no ×2 popBonus
— correct, no exploit. Buffer expiring exactly at touchdown frame: age ≤0.12 s
counts (inclusive). Press begun grounded (normal charge) is untouched.

**Pass bar:** in deliberate early-press drills (§6), presses 0–120 ms
pre-touchdown pop ≥90% when held through landing; presses >120 ms early still
discard (window is a buffer, not coyote time — overshoot means the constant
is wrong, retune to 0.10/0.15 as the single follow-up). "Controls ate my
input" reports → zero (source audit proof bar #4). M4 landing-window bail
rate must not move (buffer must not change flip/spin `:6231/:6236`).

## 6. Phone proof steps (per build, ~15 min)

Setup: portrait phone browser ~390×844, touch pad (60 px / 70 px targets,
`index.html:70-71`), same route every build, counter/timer by a second
person or screen recording. 3–5 first-time testers, no coaching, no keyboard.

1. **Flat equilibrium (M1/M2):** flat ≥30 m stretch; hold Go 10 s → record
   plateau mph; then 60 s cruise counting Go re-presses. (B0 expect 13 mph;
   B1 expect 18 mph.)
2. **Descent (M7, B1+):** the steepest road on the route, full descent holding
   Go: record peak mph and seconds at 22 mph. Any "can't stop/control" report
   is logged verbatim — it is a B1 fail signal, not flavour.
3. **Manuals (M3):** 5 attempts per tester: roll >2 m/s, hold Brake to enter,
   trim with L/R taps; recorder times entry→exit/bail and cause (clean /
   >35° bail / slowed <2 m/s).
4. **Ollies + landing window (M4/M8):** 10 charged ollies (hold ~0.4 s,
   release), half with deliberate steer-hold into landing; record clean /
   flip-bail / other bail. Then 10 early-press drills: press Ollie at
   roughly ½-charge-airtime early, ¼, and just before touchdown; record
   pop/no-pop (pre-B3: just-before-touchdown presses die — that is the B0
   baseline M8 count).
5. **Combo line (M5):** free 2:00 run per instructions "link tricks, keep the
   combo alive"; recorder logs each combo-end cause from screen (timer bar
   emptying vs bail toast `Bail! combo lost`, `:5417`); tester states why
   each of their last two combos ended — B2 pass/fail rests on this.
6. **Floor check (M6):** time from run start to first unaided moving ollie;
   <30 s per tester, every build. Any build regressing this is an automatic
   fail regardless of its headline metric.
7. **Recovery:** after any bail, time to rolling again (`v = 0`, `:5415` →
   cruise). Unchanged B1–B3 by design (~1.8 s to cruise at accel 3.2);
   recorded so the future bail-softening slice has its baseline.

A build ships only if its headline metric moves ≥20% in the predicted
direction **with no floor (step 6) or guard-metric (M3/M4) regression**.
Keyboard/headless runs may sanity-check that nothing crashes; they never
substitute for steps 1–7.

## 7. Explicitly not in B1–B3 (do not bundle)

- Flip/spin separation (`:6231` spin 2.9 rad/s vs `:6236` flip 540°/s on one
  steer axis) and `TOL 1.0 → 1.25 rad` variant — M-slice, guarded by M4.
- Bail softening (`v × 0.4` at `:5415`, penalty `25 → 10` at `:5409`) —
  M-slice, baselined by step 7.
- Stepwise combo decay / bank-on-bail — L-slice, after B2 data.
- Manual ×0.25 drag factor, carve scrub `:6224`, clamp 1.25× `:6210` —
  each a future single knob if B1 data indicts it.
