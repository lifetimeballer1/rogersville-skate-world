# SWARM3 20261214 — Base-building progression loop

Sources read 2026-12-14 via junction (game code HEAD `9a35bbd` per brief):
`web/base.js` (full), `data/game/base_pieces.json`, `data/game/base_sites.json`,
targeted `web/game.js` (wallet/refund/repair/raid/site/palette/day-gates),
`web/scavenge.js:187-197`, `docs/SURVIVAL_BALANCE.md`,
`docs/coverage/SWARM_20261214_economy.md` (SWARM1), `docs/SURVIVAL_DESIGN.md`
§§3–4 (the intended tiers). Cloud/light only; no code changed, no browser run.
**Code governs where docs are stale.**

## Verdict

**FAIL as a progression loop; PASS as a placement sandbox.** The shell works —
grid validity, per-site persistence, hp/rubble, raid damage, steal cap, and
hp-scaled refund are all shipped and internally consistent. But there is
almost nothing to progress *through*: all 8 pieces are palette-available on
Day 1, six of them have no mechanical function, there are no tiers, upgrades,
or build gates, the mechanically optimal base is reachable by ~Day 2, and from
Day 13 (raid strength cap) to Day 16+ the game is a flat steady state with
uncapped wallet surplus. Two SWARM1 fixes have since landed and change the
faucet math below: crate `pick[0]` is now wood (`web/scavenge.js:190`,
`crate: ['wood','wood']`) and Days 2–4 are 210 s (`web/game.js:98-105`), so the
wallet faucet is now **k7 = 4w·1c·0m, k10 = 4w·4c·2m** (was 3w·1c·1m /
3w·4c·3m). All other SWARM1 economy findings stand.

## Glossary (1 line each)

- **Progression gate:** a condition (day, purchase, prerequisite piece) that must be met before content unlocks — in shipped code, pieces have none; only vehicles/day-lengths do.
- **Sink:** a destination that permanently removes currency from play — here piece costs, flat half-cost repair, breach steal (≤2), death (−1).
- **Territory control:** owning/using ground productively — here nominal only: walk into a 12×16 m site polygon to claim it, free switching, site metrics unused.
- **Upgrade path:** a way to spend on an existing piece for more capability (tier/hp) — none exists; pieces are single-tier.
- **Maintenance tax:** the recurring repair bill that prices keeping what you built — flat `ceil(cost/2)` per damaged piece, damage-independent.

## Current loop map, Day 1 → Day 16+

Kit on first run: **10w·6c·2m** (`web/game.js:4225`). Piece costs/hp:
campfire 5w/60, bedroll 4c/40, stash 6w/80, fence 4w/80, gate 6w·2m/120,
workbench 8w·4m/100, collector 3c·2m/70, garden 4w/50
(`data/game/base_pieces.json:4-11`); hard cap 64 pieces (`web/base.js:18,382`).
Faucet: transfer 1:1 wood→wood, scrap→metal, meds→cloth (`game.js:4350`),
day-locked node refill; k7 wallet 4w·1c·0m, k10 4w·4c·2m (crate fix above).
Raids: nights 4, 7, 10, 13, 16… (`game.js:4722-4724`, every 3rd from Day 4),
S = `min(7, 3+⌊(day−4)/2⌋)` (`:4714-4716`) → gate damage 45/60/90/105/105;
closed intact gate absorbs the raid, first fence chips 10·S/3, interior
untouched (`:4871-4873`). Repair today is flat `ceil(cost/2)`, full restore,
from anywhere (`:4648-4651,4653-4685`).

| Day | Faucet / gate | Base milestone | Pressure |
|---|---|---|---|
| 1 (240 s, skate) | k7 +4w·1c·0m; palette = all 8 pieces, afford-only gate (`:5071,5120`) | Kit buys gate+fence **or** campfire+bedroll; after k7, the campfire path also affords the gate same day (5w4c + 6w2m ≤ kit+k7) | None. First build choice is the only "progression" decision |
| 2–3 (210 s, bike; bike Day 2 or Town-Hall objective, `:3884-3907`) | k10 +4w·4c·2m/day | **Minimum defended base done:** gate+fence (kit) + stash 6w on Day 2. Closed-gate raid hits nothing else | None until night 4 |
| 4 | S3 raid: gate −45, fence −10 | Repair bill 5w·1m (flat) = 42% of 3-day wood at k10 | First maintenance tax; unrepaired gate survives 2 more raids |
| 5–6 (120 s, car Day 5; pickup 7, SUV 8) | k10/day | Spending completion continues: extra fences, workbench 8w·4m (metal-bound, ~Day 5–7 cumulative) | None |
| 7 | S4 raid: gate −60, chip −13 | — | Unrepaired-since-Day-4 gate at 15 hp |
| 8–9 | k10/day | **Full starter set affordable** (campfire+bedroll+stash+gate+4 fences+workbench = 41w·4c·6m; net of kit 31w ≈ 8 earnings-days, wood-bound) | Capability has not changed since Day 2 |
| 10 | S6 raid: gate −90, chip −20 | Design's campaign-win night (`SURVIVAL_DESIGN.md:215`) — no win in code | 3rd unrepaired raid kills the gate |
| 11–12 | k10/day | Surplus begins: no remaining one-time sinks except collector/garden (3c·2m / 4w) | — |
| 13 | S7 raid: gate −105 (15 hp left if full), chip −23 | Last survivable repaired-gate hit | — |
| 14–15 | k10/day | Net ≈ **+7w·+12c·+5m per 3 days** after starter+repairs; wallet uncapped | Inflation |
| 16+ | S capped at 7 forever; day length 120 s forever | Identical to Day 13, repeated | Flatline: faucet flat, damage flat, bills flat |

Two structural facts the table hides: (a) a *full* perimeter enclosure of a
12×16 m site is 56 m ≈ 28 fence/gate pieces ≈ 114w ≈ 29 earnings-days — never
rational, because (b) breach defense counts *pieces*, not enclosure:
interior damage factor `max(0, 1 − 0.25·intactPerimeter)` (`:4882-4883`), so
4 intact fences/gates *anywhere* reduce breach interior damage to zero, and a
closed gate makes all other perimeter pieces raid-irrelevant. Sites: 9 records
(1 placeholder + 8 surveyed), all 12×16 m, walk-to claim and free unlimited
switching (`:4967,4984-4994`), per-site archives; the surveyed metrics
(loot/250 m 0–61, water 9–196 m, road 2.9–102 m) are used nowhere in `web/`.

## Top 5 gaps

1. **No progression gates or tiers for pieces.** All 8 types are buildable
   Day 1 if affordable; the only gate is `canAfford` (`:4396,5071,5120`).
   The design's Tier 0 Camp → Tier 1 Safehouse → Tier 2 Compound → Tier 3
   Settlement, campfire-as-upgrade-point (`SURVIVAL_DESIGN.md:288-297`), and
   ten-day unlock curve (`:197-208`) are unimplemented for building. The
   workbench — designed as "craft and repair" (`:259`) — gates nothing and
   crafts nothing. The only day gates in survival are vehicles, day-length
   bands, and raid nights.
2. **Six of eight pieces are mechanically inert.** Campfire, bedroll, stash,
   workbench, water_collector, garden_plot have no cook/rest/respawn,
   storage, craft, yield, or harvest code (grep: only walkthrough set
   `:4472`, raid target list `:4887-4892`, and stash's steal-eligibility
   `:4893`). Their design roles (`SURVIVAL_DESIGN.md:254-261`) — cook,
   respawn at bedroll (`:329`), 20-slot stash, +2 water/day, garden food —
   do not exist. Today the player buys raid sponges; interior pieces are
   strictly negative value except as steal bait-shield.
3. **Flat repair economy inverts the repair/rebuild choice.** Repair is
   `ceil(cost/2)` regardless of missing hp (`:4648-4651`); refund is
   `⌊cost·hp/maxHp⌋` (`:4418-4426`). For a fence at 75% hp: rebuild net =
   4−3 = **1w**, repair = **2w** — rebuild wins. At 25% hp: rebuild net 3w,
   repair 2w — repair wins. At rubble: refund 0, repair 2w resurrects at full
   hp, and rubble still blocks the footprint (overlap includes hp≤0 pieces,
   `web/base.js:387-391`) and counts toward the 64 cap until removed
   (refund 0) or repaired. Rational play: rebuild light damage, repair only
   rubble — and a 1-chip tear costs the same 2w as a resurrection. Repair
   also needs no workbench/campfire proximity.
4. **Territory control is nominal.** Claim = stand in polygon (`:4967`),
   switch = free cycle (`:4984-4994`), cost = 0, upkeep = 0, site metrics
   unused, default active site is the "estimated/dev placeholder" record
   (`web/base.js:615`, sites[0]). Choosing the downtown-edge site (58 loot
   buildings, creek 50 m) over the zero-loot LeeMid field changes nothing
   mechanical. Defense rewards piece count anywhere, not held ground.
5. **No upgrade path and a flat endgame.** No tier/upgrade/reinforce code
   exists (`BUILDERS` are flat single-tier, `web/base.js:70-156`); S caps at
   7 on Day 13 (`:4716`) so Day 16 = Day 13 = Day 100; faucets never decay
   and sinks saturate at 8 types/64 pieces, hence the post-starter surplus
   above. No Beacon/Homestead win (`SURVIVAL_DESIGN.md:215-219`), and
   food/water/fuel/parts (9 of 19 k10 haul weight) still have no sink
   (SWARM1 issue 3, still true).

## Prioritized next slices (S/M/L, with numbers)

### S1 — Pro-rata-capped repair (fixes gap 3; one function)

**repairCost(piece, resource r) = min( ceil(C_r · (1 − hp/maxHp)),  ceil(C_r / 2) )**, minimum 1 per resource if damaged.

| Symbol | Type | Range | Description |
|---|---|---|---|
| C_r | int | 2–8 | Build cost of the piece in resource r (`base_pieces.json`) |
| hp, maxHp | int | 0–120 | Current / catalog hp |
| result | int | 1–4 per resource | Repair bill to fully restore |

Output range: bounded 1..ceil(C_r/2) per resource; never exceeds today's flat
bill, never exceeds rebuild-net (`C_r − ⌊C_r·hp/maxHp⌋`) except rounding ties,
and rubble (hp=0) lands exactly on today's half-cost. Why the cap: without it
rubble repair becomes full cost and the half-cost salvage path dies.
Worked example (night-8-class raid, S5): gate 120→45 hp — wood
min(ceil(6·0.625),3)=**3w**, metal min(ceil(2·0.625),1)=**1m** (unchanged);
fence chip 80→63 hp — min(ceil(4·0.2125),2)=**1w** (was 2w). Total 4w·1m vs
today's 5w·1m; a 10-hp Day-4 chip drops 2w·→1w. Change site: `repairCostOf`
only (`game.js:4648`) — palette label (`:5114`) and dawn report (`:4901`)
already consume it. Acceptance: table test over all 8 types × hp fractions
{0, .25, .5, .75, .9, 1.0} asserting repair ≤ rebuild-net and rubble = today.

### S2 — Defense floor (fixes gap 4's exploit; one line)

Breach interior factor `max(0.25, 1 − 0.25·intactPerimeter)` (`:4883`):
four fences cut interior damage 75%, never to zero. Numbers: breach raid at
S7 vs stash (25·7/3 ≈ 58) → 15 hp instead of 0; breach still roughly doubles
the closed-gate bill, preserving the price of an open gate. Acceptance:
headless raid sim, 4-perimeter breach, stash damage = round(scaled·0.25) > 0.

### S3 — Bedroll wake-point (gives an inert piece its design verb; small)

On death, if an intact (hp>0) bedroll exists at the active site, respawn at
its footprint centre instead of the entrance spawn (`:6680`), keeping the
−1 wallet death penalty (`:4842`). Numbers: zero economy change; converts
bedroll 4c from raid sponge to the Day-1 interior choice it was costed as.
Acceptance: death with/without intact bedroll → spawn position differs;
rubble bedroll falls back to entrance.

### M1 — Safehouse gate at the campfire (fixes gap 1; the first real gate)

Tier-1 pieces (workbench, water_collector, garden_plot) locked until a
one-time **Safehouse upgrade bought at an intact campfire: 12w·6m**
(persisted shell-side per site, like gate state `:4474`). Numbers at k10
(4w·4c·2m/day): wood 3 days, metal 3 days → unlock ≈ Day 4–5 cumulative,
landing exactly on first raid (Day 4) / car (Day 5) and making metal — today
a pure surplus — the progression currency. Palette shows "Safehouse — hold
at campfire" instead of silently offering all 8. This is the design's own
Tier 0→1 step (`SURVIVAL_DESIGN.md:288-290,296-297`) with wallet-unit costs.

### M2 — Mk2 perimeter upgrades behind the workbench (fixes gaps 1+5)

**upgradeCost_r = ceil(1.5 · C_r)**, **maxHp_Mk2 = ceil(1.8 · maxHp)**, requires
an intact workbench at the active site (workbench finally gates something).

| Symbol | Type | Range | Description |
|---|---|---|---|
| C_r | int | 4–6 (fence/gate) | Mk1 build cost per resource |
| result cost | int | fence 6w; gate 9w·3m | Mk2 upgrade bill |
| maxHp_Mk2 | int | fence 144; gate 216 | Upgraded hp |

Output range: bounded, one-time per piece. Worked example: gate Mk2 at S7
takes 105 → 111 hp left, surviving **two** unrepaired S7 raids (Mk1 gate dies
on the second: 120−105−105 < 0). That headroom is what lets raid strength
safely uncap to 9 on Day 16+ (gate damage 135: one-shots Mk1 120, leaves Mk2
at 81) — upgrade pressure replaces the Day-13 flatline. Cost check: 9w·3m ≈
2–3 earnings-days from post-starter surplus. Save-shape note: tier must
persist (additive field defaulting to Mk1, following the hp precedent in
`web/base.js:434-437`; `BUILDERS` alias per type).

### M3 — Production pays upkeep (fixes gaps 2+5; the loop becomes a loop)

Ship the designed pair together (`SURVIVAL_DESIGN.md:168-174`): dawn upkeep
1 food + 1 water per survivor (1 survivor), paid from haul; garden_plot
**+2 food/day**, water_collector **+2 water/day** at dawn (only if intact and
at the active site). Numbers: k10 haul food 1 + water 2 exactly covers upkeep
with zero base; k7 food 1/water 2 also exactly covers — so a missed node is a
deficit until production exists, and garden+collector together net
+1 food·+1 water/day surplus, finally giving food/water a sink *and* a
base-built faucet. Collector yield then has a site hook for L2. Needs the
needs-drain decision (hunger/thirst state exists at `game.js:111` but never
drains); without it, upkeep is a dawn haul levy only.

### L1 — Compound/Beacon tiers + win (fixes gap 5's end)

Recalibrated design tiers (`SURVIVAL_DESIGN.md:189-190,215-219`) in wallet
units, gated at the campfire like M1: **Compound 24w·12m** (unlocks Mk2
without workbench? no — unlocks second-site outposts, below), **Beacon
20w·30m** + survive the night it is powered. Days-of-earnings at k10:
Beacon metal-bound = ceil(30/2) = **15 days** from zero metal — intended as
the Day-16+ sink that absorbs the +5m/3d surplus. Homestead ending needs
Mk2 garden + Mk2 walls + intact bedroll (the M2/M3 pieces), so L1 only
closes a loop M1–M3 open.

### L2 — Mechanical territory (fixes gap 4)

Make surveyed metrics pay: collector yield scales with the site's
`water_dist_m` (≤25 m → +2/day, 26–120 m → +1/day, >120 m → 0 — downtown-edge
50 m and Wheeler-shore 9 m gain, LeeMid 185 m does not), garden yield scales
with `loot_250m` tiers, and claiming a *second* site costs
20w·5m × 2^(sitesHeld−1) while a held second site pays a bounded trickle
(design: outposts). Territory then means: pick wet ground to farm, dry rich
ground to loot, pay metal to hold both. All inputs already exist in
`base_sites.json` metrics.

## Proof bar

- **S1:** headless `repairCostOf` table, 8 types × hp {0,.25,.5,.75,.9,1}:
  equals the formula, ≤ rebuild-net everywhere, rubble identical to today;
  dawn-report repair lines match palette labels.
- **S2:** raid sim — closed-gate days 4/7/10/13/16 damage unchanged
  (45/60/90/105/105, gate never one-shot at 120 hp); 4-perimeter breach
  leaves interior factor 0.25, stash damage > 0.
- **S3/M1:** build-mode check (phone, ≥44 px targets): Tier-1 buttons refuse
  with the Safehouse reason pre-purchase, upgrade deducts 12w·6m exactly
  once, persists across reload, and per-site (switching sites re-locks).
  Death respawn lands on intact bedroll, entrance otherwise.
- **M2:** save/load round-trip preserves tier; Mk2 gate survives 2× S7 and
  the S9 test raid (135 < 216) while Mk1 does not; upgrade refused without
  intact workbench.
- **M3/L:** 3-dawn soak simulation: wallet+haul never goes negative on
  upkeep; garden+collector surplus is exactly +1 food·+1 water/day;
  collector yield matches the active site's water tier after a site switch.
- **Solvency re-run (all slices):** post-starter net per 3 days at k10 with
  S1+S2+M1 sinks active: faucet 12w·12c·6m vs repair ≤5w·1m + Beacon saving —
  wood stays the pacing resource, cloth/metal surplus is absorbed by
  Safehouse (6m), Mk2 (3m/gate), and Beacon (30m) instead of accumulating.

Skipped: browser/phone verification and any code change (cloud/light brief);
raid-strength uncap to 9 is proposed inside M2, not recommended standalone.
Risk the owner must know: every number above assumes the post-crate-fix
faucet (k10 metal 2/day); if metal income is retuned first, M1/L1 day-gates
shift day-for-day.
