# Survival balance model — faucets, sinks, progression (Phase E2 numbers)

Design only; no code changes. Every number is tagged:
**[CODE]** verified in shipped code (cite) · **[SPEC]** taken from
`docs/SURVIVAL_PHASE_E_SPEC.md` (Phase E raid/damage numbers, not yet implemented)
· **[REC]** my tuning recommendation — owner knob, flagged where it lands.

Reference player (assumptions for all "days-of-earnings" math):
Day 1 = 240 s clock [CODE `web/game.js:90`], first-run clear ≈ first 7 route
nodes; Day 2+ = 120 s clock [SPEC §3.1] but bike unlocks Day 2 [design
`SURVIVAL_DESIGN.md:192`], so a perfect 10-node clear is attainable ≈100 s
(route 817 m at 11 m/s = 74 s + 10×1.2 s searches [CODE `web/scavenge.js:42`]
+ detours). Two faucet columns are carried: **k7** (first-7-nodes, the
realistic early day) and **k10** (perfect day ceiling).

## 1. Faucets

### 1.1 Scavenge yields [CODE]

Route: `planRouteNodes` max 10, spacing 55 m, (1500,−2420)→(2280,−2665)
≈817 m (`web/game.js:5891-97`, `web/scavenge.js:109-170`). Node `i` (0–9):
kind cycles crate/fridge/toolbox/duffel/fuelcan (`scavenge.js:14,169`),
amount `1+(i%3)` (`scavenge.js:182`), key = pick-table by kind/index
(`scavenge.js:183-190`). Deterministic — worst nodes are fixed, no RNG.

| i | Kind | Yields | i | Kind | Yields |
|---|---|---|---|---|---|
| 0 | crate | 1 scrap | 5 | crate | 3 wood |
| 1 | fridge | 2 water | 6 | fridge | 1 food |
| 2 | toolbox | 3 parts | 7 | toolbox | 2 scrap |
| 3 | duffel | 1 meds | 8 | duffel | 3 meds |
| 4 | fuelcan | 2 fuel | 9 | fuelcan | 1 fuel |

| Clear | scrap | wood | food | water | meds | fuel | parts | Weight |
|---|---|---|---|---|---|---|---|---|
| k5 (nodes 0–4) | 1 | 0 | 0 | 2 | 1 | 2 | 3 | 9 |
| k7 (nodes 0–6) | 1 | 3 | 1 | 2 | 1 | 2 | 3 | 13 |
| k10 perfect | 3 | 3 | 1 | 2 | 4 | 3 | 3 | 19 |

Design intent check: "a good run banks 15 weight" (`SURVIVAL_DESIGN.md:171`) —
k10=19 is over, k7=13 under; fine as ceiling/early-day pair. **[REC] knob:**
node 5 is the *only* wood node (i=5, 3 wood) — clears of <6 nodes earn
**zero wood**, so a cautious Day-1 player cannot repair a fence (2 wood).
If E2 wants Day-1 forgiveness, swap node 0's scrap→wood or add wood to
crate pick[0]; do not widen the route.

Respawn: nodes are single-use within a run (`scavenge.js:298,322`), but
`loot.reset()` at every survival start refills all (`web/game.js:5208`,
`scavenge.js:394-401`) — see §4.1 for the loop this creates.

### 1.2 Haul → build-wallet conversion

Today [CODE]: copy semantics, live during the run, 1:1 —
wood→wood, scrap→metal, meds→cloth (`web/game.js:4038-4053`, called per
frame `game.js:5628`). Haul is **not** decremented; the same meds are both
haul-meds and wallet-cloth. Perfect-day faucet into wallet: **+3w · +4c · +3m**;
k7 day: **+3w · +1c · +1m** [CODE-derived from §1.1].

**[REC] Recommendation: keep 1:1 rates, change copy→transfer + day-locked
respawn (§4.1).** Reasoning: (a) scarcity already binds via route order/clock,
not via the rate — a haircut (e.g. 2 scrap→1 metal) makes metal the hard wall
(gate needs 2m = 2 perfect days) without teaching anything; (b) copy
double-dips when meds/food persist later (E-D6) — transfer fixes that at the
sync site (decrement haul key when granting). Rates stay owner-tunable in
`HAUL_TO_BUILD` (`game.js:4040`); if E2 playtests show wallet inflation,
first knob is scrap→metal 2:1, not wood.

### 1.3 Starting kit adequacy [CODE]

Kit 10 wood · 6 cloth · 2 metal (`web/game.js:3995`, D4). It buys exactly
one of: gate+fence (6w2m + 4w = 10w2m, cloth untouched), or campfire+bedroll
(5w4c) with 5w2c2m spare — but **not** campfire+bedroll+stash (11w4c, short
1 wood). Verdict: adequate as designed — one perimeter mouth or most of the
interior trio on Day 1, completed by first k7 earnings (+3w1c1m). **[REC]**
Keep 10/6/2; do not raise (kit+Day-1 wood buys gate+fence+campfire, skipping
the first earnings decision).

## 2. Sinks

### 2.1 Piece costs + repair [CODE `data/game/base_pieces.json:4-11`; repair `web/game.js:4281-83`]

| Piece | Cost | hp | Repair (ceil ½ cost) |
|---|---|---|---|
| campfire | 5 wood | 60 | 3 wood |
| bedroll | 4 cloth | 40 | 2 cloth |
| stash | 6 wood | 80 | 3 wood |
| fence | 4 wood | 80 | 2 wood |
| gate | 6 wood · 2 metal | 120 | 3 wood · 1 metal |
| workbench | 8 wood · 4 metal | 100 | 4 wood · 2 metal |
| water_collector | 3 cloth · 2 metal | 70 | 2 cloth · 1 metal |
| garden_plot | 4 wood | 50 | 2 wood |

Remove refund today = **full** cost regardless of damage
(`web/game.js:4099`, D5) — see §4.3, this dominates repair.

### 2.2 Raid scaling [SPEC §2.2–2.3; S formula REC]

SPEC base (S=3): gate 45, fence-main 30, fence-chip 10 (gate absorbs),
stash 25 + steal, workbench 20, collector 15, chips 5–10; scale ×S/3 rounded.
**[REC] S(day) = min(9, 3 + ⌊(day−4)/2⌋)** — raid cadence itself (night 4,
then every 3rd night, `SURVIVAL_DESIGN.md:320`) is an owner knob; the table
below is indexed by day-of-raid so it holds under either cadence.

| Raid day | S | Gate dmg | Fence main | Fence chip | Stash* | Workbench* | Collector* |
|---|---|---|---|---|---|---|---|
| 4 | 3 | 45 | 30 | 10 | 25 | 20 | 15 |
| 6 | 4 | 60 | 40 | 13 | 33 | 27 | 20 |
| 8 | 5 | 75 | 50 | 17 | 42 | 33 | 25 |
| 10 | 6 | 90 | 60 | 20 | 50 | 40 | 30 |
| 12 | 7 | 105 | 70 | 23 | 58 | 47 | 35 |
| 14 | 8 | 120 ☠ | 80 ☠ | 27 | 67 | 53 | 40 |

\* interior only (gate open / perimeter breached). ☠ = destroyed in one event.

**Headline (night 8, S=5), reference base = 1 closed gate + 4 fences + stash
+ workbench:** gate takes 75 (120→45 hp, survives), nearest fence chips 17
(→63/80), interior untouched, no steal. Repair bill if both repaired:
**5 wood · 1 metal** (flat half-costs — identical at S=3…S=7, only the
rebuild-vs-repair choice changes). Unrepaired, the gate dies on the **2nd**
night-8-class raid (45−75 ≤0); at spec S=3 it dies on the 3rd (120→75→30→gone).

Breached/open-gate raid instead: fence-main + stash share + steal 2 units
from largest wallet stock [SPEC §2.2.4]. Expected bill ≈ fence repair 2w +
stash 3w + (workbench 4w2m if hit) + steal — roughly double the closed-gate
bill, which is the intended price of an open gate.

### 2.3 Days-of-earnings to replace (from zero stock, bottleneck resource)

| Target | Cost | k7 days (3w·1c·1m) | k10 days (3w·4c·3m) |
|---|---|---|---|
| Gate | 6w · 2m | 2 | 2 |
| Fence line ×4 (8 m) | 16w | 6 | 6 |
| Workbench | 8w · 4m | 4 (cloth-bound) | 3 |
| One raid repair cycle (gate+fence) | 5w · 1m | 2 | 2 |
| Starter base† | 41w · 4c · 6m | 14 | 14 |

† campfire+bedroll+stash+gate+4×fence+workbench, from zero; from starting
kit (−10w−6c−2m) net ≈31w → **11 days** at either faucet (wood-bound).
Cloth is the k7 bottleneck only for workbench-adjacent goals (bedroll 4c =
4 k7-days but 1 k10-day) — the Day-2 bike thus gates cloth, not wood.

### 2.4 Other sinks

- Repair-after-raid: 5w1m per raid night [SPEC §4] vs 3-day income 9w3c3m
  (k7) / 9w12c9m (k10) → 56% of wood income at k7. Sustainable, felt.

- **Not in code** (exclude from E2 math until built): hunger/thirst upkeep
  1 food+1 water/day [design `:168`] — needs never drain today [SPEC §1];
  night salvage 2–4 scrap, garden/collector daily yields [design `:172-73`];
  campfire upkeep [SPEC E-D3, recommended against]. If upkeep ships, it is
  paid from haul food/water (k10 faucet has food 1/water 2 — exactly 1 day
  of upkeep at perfect clear, deficit at k7 food=1/water=2 → food-bound).

## 3. Progression curve, Days 1–14

Assumptions: faucet k7 on Day 1, k10 from Day 2 (bike) [REC planning values];
raids on nights 4/7/10/13 [design `:320` cadence, owner knob]; S per §2.2;
earnings = convertible wallet only (§1.2). Maintenance burden = that raid's
repair bill (closed-gate reference base), as % of the preceding 3 days'
earnings.

| Day | Earnings (wallet) | Raid? S | Expected damage | Repair bill | Burden |
|---|---|---|---|---|---|
| 1 | +3w1c1m (k7) | — | — | — | kit built: gate+fence or campfire+bedroll |
| 2 | +3w4c3m (k10) | — | — | — | bike day [design] |
| 3 | +3w4c3m | — | — | — | cloth surplus starts |
| 4 | +3w4c3m | S3 | gate −45, fence −10 | 5w1m | 56% of 3-day wood |
| 5–6 | +3w4c3m/day | — | — | — | rebuild buffer accrues |
| 7 | +3w4c3m | S4 | gate −60, fence −13 | 5w1m | gate survives 2 unrepaired raids total (105 cum.) |
| 8–9 | +3w4c3m/day | — | — | — | — |
| 10 | +3w4c3m | S6 | gate −90, fence −20 | 5w1m | 3rd unrepaired raid destroys gate; design campaign win night [design `:215`] |
| 11–12 | +3w4c3m/day | — | — | — | endless mode beyond design's 10 |
| 13 | +3w4c3m | S7 | gate −105 (15 left), fence −23 | 5w1m | last survivable gate hit |
| 14 | +3w4c3m | — (next 16) | — | — | Day-16 raid S9 = 135 → gate one-shot unless S capped lower |

Reading: the curve is flat faucets vs rising raid *damage*, but flat repair
*bills* (half-cost is damage-independent) — pressure comes from destruction
risk and rebuild costs at S≥8, not from upkeep creep. **[REC]** If E2 wants
rising burden before Day 16, scale repair by damage fraction (pro-rata)
rather than raising S — pro-rata also fixes §4.3's dominance cleanly.

## 4. Anti-degenerate checks

### 4.1 Restart farm (infinite faucet) — REAL TODAY
Nodes reset every survival start (`game.js:5208`) and conversion grants
live during the run (`game.js:5628`); quit-to-title does not advance the
day [SPEC §3.1]. Loop: start → clear k7/k10 → quit mid-run (wallet keeps
gains) → repeat = unbounded wallet, zero day progress.
**[REC] fix (pick one, both cheap):** persist emptied node indices in
`rsw.survival.v1`, refill only when the day counter advances (E3); or grant
conversion only at timer-end banking. Day-lock alone closes the loop even
with live transfer conversion.

### 4.2 Copy-semantics → free-skate spend — REAL, but bounded
Shared wallet is D2 world state (`SURVIVAL_SHELL_DESIGN.md:180-81`): survival
earnings spent in free skate is the designed sandbox, and free skate has no
sinks to exploit beyond full-refund churn (net-zero, §4.3). The genuine
exploit is only via §4.1's farm. **[REC]** Do not split wallets; day-lock
nodes and accept sandbox spending. Probe-only `grantResources` is not
player-reachable.

### 4.3 Repair-vs-rebuild dominance — REAL TODAY
Remove refunds **full** cost at any hp (`game.js:4099`), so remove+replace
nets 0 resources and strictly dominates repair (½ cost) — with E1 damage,
rational play never repairs. Design text said 50% refund
(`SURVIVAL_DESIGN.md:277`); shipped D5 chose full.
**[REC] fix:** refund = ⌊cost × hp/maxHp⌋ per resource. At hp ≥50% rebuild
net ≥ repair cost; at rubble (hp 0) refund 0 and half-cost repair-from-rubble
[SPEC §2.5] becomes the cheap path — both verbs stay alive. Owner knob: D5
revisit, must land with/before E1 damage.

### 4.4 Stash-steal frustration cap
Steal = 2 units, largest stock, breach/open-gate raids only, floored at 0
[SPEC §2.2.4]. At early wallet sizes (≈18 units total) 2 units ≈ 11% — fine
once, corrosive if it can take a stock to 0 the night before a build goal.
**[REC] cap:** steal = min(2, ⌊largestStock/2⌋, ⌊walletTotal/10⌋), never
below 1 remaining in the hit stock; dawn report itemizes it [SPEC §2.4].
At walletTotal <10 → steal 0 (Day-1 wallet is steal-proof).

## Owner knobs (one-line each)

| Knob | Current | Recommendation |
|---|---|---|
| Conversion mode/rates | copy 1:1 live [CODE] | transfer 1:1 live; scrap→metal 2:1 only if inflation seen |
| Node respawn | reset every start [CODE] | day-locked refill on day advance |
| Raid cadence | design: night 4, then /3 [design `:320`] | keep; heat-forced raids are E2's call (E-D4) |
| S scaling | SPEC base S=3, ×S/3 | S=min(9, 3+⌊(day−4)/2⌋); consider cap 7 so gate never one-shots |
| Remove refund (D5) | full [CODE] | hp-scaled ⌊cost×hp/max⌋ — required before E1 damage |
| Steal cap | 2 units [SPEC] | min(2, ⌊largest/2⌋, ⌊total/10⌋), floor 1 remaining |
| Starting kit (D4) | 10w6c2m [CODE] | keep |
| Day length | 240 s always [CODE] | 240 s Day 1 → 120 s after [SPEC §3.1] |
| Upkeep (food/water) | not implemented | ship only with haul persistence decision (E-D6) |
