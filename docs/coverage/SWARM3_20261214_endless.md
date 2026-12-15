# SWARM3 20261214 — Long-tail / endless progression (post-Day-8 audit)

Sources read 2026-12-14 via junction (game code HEAD `9a35bbd` per brief):
`web/game.js` targeted (`dayLengthFor`, vehicle unlocks, wallet kit/transfer,
repair, raid resolver), `web/base.js:18,382`, `web/scavenge.js:14,41,187-197`,
`data/game/base_pieces.json:4-11`, `docs/coverage/SWARM_20261214_economy.md`,
`docs/coverage/SWARM3_20261214_baseprog.md` (SWARM1/SWARM3-baseprog findings
re-verified below only where they feed Day 8→30 math). Cloud/light only; no
code changed, no browser run. **Code governs where docs are stale.**

## Verdict

**FAIL beyond Day 13; PASS Day 1–12 core loop.** By the brief's own landmarks
the game is content-complete at Day 8 (SUV is the last vehicle unlock,
`web/game.js:3884-3891`) and pressure-complete at Day 12–13 (raid strength
capped, `web/game.js:4716`). From Day 16 to Day 120 nothing in code changes
except the day counter and the wallet totals: faucet flat, damage flat, bills
flat, day length flat 120 s (`web/game.js:98-105`). The fix below uses only
existing systems — raid resolver, repair, wallet/haul keys, piece catalog,
sites, vehicle/day-length tables, dawn report — sequenced as S (tuning),
M (Mk2 tiers + slow uncap), L (Beacon ceiling + optional season prestige).
**Recommended: Option C.** Uncap-alone (A) one-shots the Mk1 gate at S8
(120 = gate hp); prestige-alone (B) resets progress into the same flat curve.
Both are rejected below with the numbers that reject them.

## Glossary (6 terms)

- **Long tail:** play after the last designed unlock/win — here, Day 8 (SUV) to Day 120+.
- **Power ceiling:** the max threat/defense tier pair the curves converge to (proposed: S11 vs Mk3).
- **Sink saturation:** recurring sinks stop growing while faucets run forever (flat repair vs day-locked refill).
- **Prestige:** voluntary reset that spends accumulated stock for a permanent head-start modifier.
- **Seasonal reset:** a bounded prestige cycle (proposed: 30 dawns) after which day/vehicles restart, base persists.
- **Time-to-exhaustion:** dawns until one-time sinks (catalog, 64-cap, unlocks) can no longer absorb faucet.

## Current trajectory, Day 8 → Day 30 (code constants only)

Constants: day length 240 s D1 / 210 s D2–4 / **120 s D5+ forever**
(`game.js:98-105`); vehicles bike D2, sedan D5, pickup D7, **SUV D8 = last**
(`:3884-3891`; SUV maxV 20 < sedan 22, `:201-205` — the final unlock is a
stat downgrade, variants copy base rigs `:207-215`); raid nights every 3rd
from D4 (`:4722-4725`), `S = min(7, 3+floor((day−4)/2))` (`:4714-4716`),
closed-gate damage `round(45·S/3)` (`:4709,4731,4871`), fence chip
`round(10·S/3)` (`:4872-4873`); repair flat `ceil(cost/2)` per resource,
damage-independent (`:4648-4651`); faucet post-crate-fix k10 =
**4w·4c·2m/day** wallet + food1·water2·fuel3·parts3 stranded haul
(`scavenge.js:187-196` kinds/amounts; conversion cited in SWARM1);
8 piece types (`base_pieces.json:4-11`), hard cap 64 (`base.js:18,382`);
kit 10w·6c·2m; steal ≤2 breach-only (`game.js:4822`), death −1 (`:4842`).

| Day | S / gate dmg | What is new | Wallet trajectory (maintained starter, k10) |
|---|---|---|---|
| 8 | S5 / 75 (raid night 10 next) | SUV + Trail SUV — **last unlock** | Starter set (41w·4c·6m) affordable ≈ D8–9 (SWARM3-baseprog) |
| 10 | S6 / 90 | — | Raid: gate+fence repair 5w·1m per 3 days |
| 12 | S7 cap reached | — | — |
| 13 | **S7 / 105** (105 < 120 hp: repaired gate never one-shot, `:4712-4713`) | Last difficulty change **ever** | Net **+7w·+12c·+5m per 3 days** after repairs |
| 16–30 | S7 / 105 ×7 raids (16,19,22,25,28) | Nothing | D8–30 inclusive (23 dawns, 7 raids): gross 92w·92c·46m − repair 35w·7m = **+57w·+92c·+39m**, uncapped |
| 31–120 | S7 / 105 | Nothing | Same +2.3w·+4c·+1.7m/day forever; day counter unbounded (`:4718-4721`), no win/season in code |

Capability exhaustion precedes the wallet numbers: minimum defended base
(gate+fence from kit + stash) is done ~Day 2, and the closed-gate allocation
(`:4871-4873`) makes every other piece raid-irrelevant; breach defense counts
intact perimeter pieces anywhere (factor `max(0, 1−0.25·n)`, `:4882-4883`),
so 4 perimeter pieces zero interior damage. Filling the 64-cap is possible
only as filler fences (4w each) with zero mechanical return.

## Top 5 long-tail failures

1. **Threat flatlines at S7 (D12) with a deterministic allocation.** Gate
   damage freezes at 105 < 120 hp, chip at 23, same first-gate/first-fence
   targets every raid (`:4866-4873`). A repaired starter base is mathematically
   immortal from D13 on; an unrepaired gate dies on a fixed schedule (2nd
   raid). No variance, no escalation, no decision after D13.
2. **Sink saturation → uncapped surplus.** Recurring sink = flat 5w·1m/raid
   (`ceil(cost/2)`, `:4650`); one-time sinks = 8 types, 64 pieces. Net
   +57w·+92c·+39m over D8–30 (above), cloth worst: 4c/day faucet vs zero
   recurring cloth sink in the closed-gate path. 9 of 19 daily haul weight
   (food/water/fuel/parts) has no sink at all (SWARM1 issue 3, still true).
3. **Catalog/cap exhaustion is fictional progression.** All 8 pieces are
   palette-available D1 (afford-only gate); six are mechanically inert
   (SWARM3-baseprog gap 2: no cook/rest/storage/craft/yield code). The
   64-piece cap (`base.js:18`) can be reached only by buying useless fences —
   a wallet sink with no game meaning, never a goal a player aims at.
4. **Time and session structure flatline with it.** 120 s days forever
   (`:98-105`), same deterministic route nodes (`scavenge.js:109-177`
   day-locked refill), no finale (design's Day-10 win unimplemented), no
   season/prestige, death −1 and steal ≤2 are rounding errors against
   +10 wallet units/day. Day 120 ≡ Day 16 with bigger numbers.
5. **Degenerate lock-in.** Optimal play is frozen by ~Day 2–4: closed gate +
   4 perimeter pieces anywhere wins every raid math forever; site choice is
   mechanical no-op (SWARM3-baseprog gap 4); light-damage rebuild beats flat
   repair (gap 3). The tail rewards the D2 build and punishes experimentation
   with nothing — there is no reason to relocate, rebuild, or re-enter build
   mode after the starter set.

## Options considered (decision deferred to owner)

- **A. Tuning-only uncap** (raise S cap, keep Mk1): S8 gate damage =
  round(45·8/3) = **120 = full gate hp** — destroys a repaired gate, breaking
  the shipped invariant (`:4712-4713`); flat repair means the bill doesn't
  even rise. Rejected standalone.
- **B. Prestige-only** (30-day reset, no tiers): restarts into the identical
  D1–13 curve; SUV re-lock to D8 is felt as loss, not reward, and cloth
  surplus merely resets. Rejected standalone; kept as L3 *after* tiers exist.
- **C. Tiered ceiling + optional prestige (Recommended):** S/M/L below —
  Mk2 makes uncap safe, Beacon gives the tail a finish line, prestige is a
  voluntary proportional sink for the residual surplus. Trade-off: two save
  fields (tier, season) vs A's zero — accepted, both follow the hp precedent.

## S slices — tuning only, no new save fields (ship first, in order)

### S1 — Pro-rata-capped repair (one function, `repairCostOf :4648`)

$repair_r = \min\left(\lceil C_r \cdot (1 - hp/maxHp) \rceil,\ \lceil C_r/2 \rceil\right)$, min 1 if damaged.

| Symbol | Type | Range | Description |
|---|---|---|---|
| C_r | int | 2–8 | Build cost of piece in resource r (`base_pieces.json`) |
| hp, maxHp | int | 0–120 | Current / catalog hp |
| repair_r | int | 1–4 | Repair bill per resource, full restore |

Output range: bounded 1..ceil(C_r/2); never exceeds today's flat bill or
rebuild-net except rounding ties; rubble = today's half-cost. Worked example
(S5 night): gate 120→45 hp → wood min(ceil(6·0.625),3)=**3w**, metal
min(ceil(2·0.625),1)=**1m** (unchanged); fence chip 80→63 → min(ceil(4·0.2125),2)=**1w** (was 2w).

### S2 — Defense floor + dawn upkeep levy (two one-liners)

Breach factor `max(0.25, 1 − 0.25·intactPerimeter)` (`:4883`) — 4 fences cut
75%, never 100%; breach at S7 vs stash ≈58 → 15 hp, not 0. Upkeep at dawn:
**1 food + 1 water/day** from haul (design `SURVIVAL_DESIGN.md:168`, keys exist
`scavenge.js:41`); k10 haul food1/water2 exactly covers it, so a missed node
is a deficit. This is the first recurring sink for stranded haul (9→7 weight/day).

### S3 — Guardrail: S stays capped at 7 until Mk2 exists

`raidStrength` (`:4716`) unchanged in S phase. Uncap is M4, gated on Mk2 —
never ship in S. Acceptance: closed-gate days 4/7/10/13/16 damage unchanged
45/60/90/105/105; breach stash damage > 0 at 4 perimeter.

## M slices — Day 13–30: tiers make the tail a loop

### M1 — Safehouse gate at the campfire

One-time **12w·6m** at an intact campfire unlocks Tier-1 pieces and Mk2
upgrades (persisted per site, gate-state precedent `:4474`). At k10 metal
2/day → ~3 metal-days; lands ≈Day 4–7 cumulative, making metal — today's
surplus — the progression currency. Palette refuses with reason instead of
offering all 8 from Day 1.

### M2 — Mk2 tiers (formula; catalog stays 8 types, tier is a field)

$Cost_{r,Mk2} = \lceil 1.5 \cdot C_r \rceil + 2\ parts$; $\quad maxHp_{Mk2} = \lceil 1.8 \cdot maxHp \rceil$, requires intact workbench + Safehouse.

| Symbol | Type | Range | Description |
|---|---|---|---|
| C_r | int | 2–8 | Mk1 cost per resource |
| parts | int | 2/upgrade | Haul `parts` debit (first sink for that key) |
| maxHp_Mk2 | int | 72–216 | Upgraded hp (bedroll 72 … gate 216) |

Output range: bounded one-time per piece. Worked example: gate Mk2 =
**9w·3m + 2 parts, 216 hp** — survives two unrepaired S7 raids (105+105<216)
and one S11 raid (165, M4) leaving 51; fence Mk2 6w, 144 hp. Interior Mk2:
workbench 12w·6m/180, collector 5c·3m/126, garden 6w/90, campfire 8w/108,
bedroll 6c/72, stash 9w/144. Save-shape: additive `tier:1` default, hp precedent.

### M3 — Production pays upkeep (designed pair, `SURVIVAL_DESIGN.md:168-174`)

Dawn, intact + active site only: garden **+2 food**, collector **+2 water**;
vehicle fuel levy **2 fuel/day on Day 5+** (car-tier days, `dayLengthFor`
band). Per 3 days at k10: haul f3·w6·fu9·p9 + production f6·w6 − upkeep
f3·w3 − fuel fu6 = net **f+6, w+9, fu+3, p+9** — food/water/fuel now circulate;
parts sink via M2 costs, residual parts handled by L3 forfeit.

### M4 — Slow S uncap behind Mk2 (the scaling curve)

$S_{eff}(d) = \min(11,\ 3 + \lfloor (d-4)/2 \rfloor)$ if active site has intact Mk2 gate, else $\min(7, \cdots)$ (current `:4716`).

| Symbol | Type | Range | Description |
|---|---|---|---|
| d | int | 1–∞ | Persisted survival day (`raidDayNow :4718`) |
| S_eff | int | 3–11 | Raid tier; gate dmg = 15·S_eff |
| gate dmg | int | 45–165 | `round(45·S/3)` closed-gate hit |

Output range: bounded 3–11 (power ceiling). Worked example: D20 without Mk2
gate → S7, 105 dmg (unchanged); with Mk2 gate → S11, 165 dmg vs 216 hp
(survives, 51 left); Mk1 gate at S8+ takes 120+ = destroyed — intentional
pressure, half-cost/Mk2 repair path exists, telegraphed at Golden (`:4917-4922`).
Repair at ceiling (S1+M2): gate missing 165/216 → min(ceil(9·0.764),5)=5w,
metal min(ceil(3·0.764),2)=2m; fence chip 37/144 → 2w. **Bill 7w·2m/raid**
vs today's 5w·1m — threat now prices repairs.

## L slices — Day 30+: finish line, Mk3 ceiling, optional prestige

### L1 — Beacon win sink

**20w·12c·30m** at campfire (Safehouse precedent) + survive its powered night
at S11 → campaign win via dawn report/objective completion, then free
continue-endless. Metal-bound ≈15 earning-days from zero — sized to absorb
the D8–30 metal surplus (+39m). Homestead ending additionally needs Mk2
garden + Mk2 walls + intact bedroll, so L1 only closes loops M1–M3 open.

### L2 — Mk3 ceiling tier

$Cost_{r,Mk3} = \lceil 2.25 \cdot C_r \rceil$; $\quad maxHp_{Mk3} = \lceil 2.4 \cdot maxHp \rceil$, requires workbench Mk2.

| Symbol | Type | Range | Description |
|---|---|---|---|
| C_r | int | 2–8 | Mk1 cost per resource |
| maxHp_Mk3 | int | 96–288 | Gate 288, fence 192, bedroll 96 |

Output range: bounded, max tier (power ceiling vs S11). Worked example:
gate Mk3 = **14w·5m, 288 hp** takes S11's 165 → 123 left (survives one, dies
on second unrepaired: 330 > 288) — pressure preserved at ceiling, unlike a
3.24× hp multiplier which would trivialize S11. Ceiling steady-state per
3 days (Mk3 gate+fence, S1 repair): faucet 12w·12c·6m − repair 9w·3m =
**+3w·+12c·+3m** — wood/metal solvent, cloth residual is L3's job (below),
stated openly rather than tuned away.

### L3 — Seasonal prestige (optional, voluntary, after Beacon)

At any Day-30+ dawn, pay season fee and forfeit fraction of stock to restart
the day curve with permanent head-starts (all existing tables):

$unlock'_t = \max(1,\ unlock_t - (season-1))$; $\quad carry_r = \lfloor stock_r / 2 \rfloor$; fee = 10w·10c·10m + 6 parts.

| Symbol | Type | Range | Description |
|---|---|---|---|
| unlock_t | int | 1–8 | Vehicle day-gate (`:3884`), bike 2 … SUV 8 |
| season | int | 1–∞ | Prestige count, persisted in survival store |
| carry_r | int | 0–∞ | Wallet/haul-parts stock kept; rest forfeited (proportional sink) |

Output range: unlocks bounded below by Day 1; carry bounded by stock.
Worked example: Season 2 at Day 30 with stock 50w·80c·34m → keep
25w·40c·17m, pay 10w·10c·10m → start 15w·30c·7m; SUV unlocks Day 7 (was 8),
bike Day 1. Base pieces/tier persist (no rebuild punishment); S curve
restarts but M4's Mk2 gate means S_eff starts at the player's tier ceiling —
season 2 is a faster, richer loop, not a punishing reset. Proportional
forfeit is the *only* recurring cloth/parts sink proposed: +120c/season
gain vs 50% stock forfeit equilibrates cloth stock instead of growing forever.
Players who never prestige keep the Mk3-endgame sandbox — prestige is a
loop for loop-seekers, not a tax on sandbox players.

## Proof bar

**Analytic sim (primary; deterministic, no browser needed).** A table/script
over the shipped constants — `lootFor` indices 0–9 (`scavenge.js:187-196`),
raid calendar D4+3n, S curves current vs M4, allocation `:4871-4893`, repair
S1 — for three archetypes (repaired-starter, unrepaired, Mk1-holdout vs
Mk2/Mk3 adopter) at Days 8/13/16/20/30/60/120. Pass requires: (i) repaired
gate never one-shot below its tier ceiling (Mk1 105<120, Mk2 165<216,
Mk3 165<288, second-hit death intended and telegraphed); (ii) 3-day solvency
at ceiling — faucet ≥ repair + upkeep + fuel levy per resource, or deficit
named with ≥2-raid buffer; (iii) cumulative D8→30 wallet printed for
current vs proposed (current +57w·+92c·+39m must shrink to ≈0 wood/metal
under M2+M4+L1 sinks, cloth residual explicitly assigned to L3); (iv)
time-to-exhaustion recomputed (starter ≈D9 today; Beacon ≈D30 proposed);
(v) headless unit checks via existing probes (`__rsw.repairCostOf`,
`dayLengthFor`, `:5238,5253`): S1 table 8 types × hp {0,.25,.5,.75,.9,1}
≤ rebuild-net, rubble = today; M4 damage table days 4–31 closed-gate.

**Save/back-compat:** tier/season fields default Mk1/season-1 on old
`rsw.base.v1`/survival saves; round-trip preserves tier, season, carry math;
dawn report lines (`:4901-4902`) match palette labels post-S1.

**Phone soak (acceptance, not desktop evidence).** Real phone Safari
portrait (~390×844, touch targets ≥44px): (1) live 3-dawn soak at a Day-30
fixture (120 s days, build mode at 64-piece cap): no console errors, raid
banner readable, build/repair/upgrade flows tappable, fpsEma recorded vs
Day-8 baseline save (no sustained regression); (2) day-jump fixture via
existing `__rsw.survivalDay` probe (`:4719`) to D60/D120 — resolve 3 raids,
save/reload, verify day/tier/wallet/season persist (fixture labeled as such,
never presented as earned play); (3) prestige flow on phone: fee deducts
exactly once, carry = floor(stock/2), reload mid-season-start loses nothing
or reverts whole (D6 precedent `:4668-4678`). A 30-day live soak is 60+
minutes of minimum play — the fixture path above is the honest substitute,
and is named as fixture wherever used.

Skipped: browser/phone verification and any code change (cloud/light brief);
Mk3/season numbers are proposals pending owner pick between B/C framing.
Risk the owner must know: every day-gate above assumes the post-crate-fix
k10 faucet (4w·4c·2m/day); if metal/cloth income is retuned first, M1/L1/L3
day-gates shift day-for-day, and M4's S8 destruction of Mk1 gates is a
deliberate pressure choice, not a bug to be surprised by.
