# SWARM3 — Player needs + dawn upkeep (design spec, no code)

Scope: hunger/thirst bars that never drain; food/water loot with no sink
(flagged by economy/endless/baseprog lanes). Design only — no browser or code
changes. Game code audited at `a2ffe75` (repo HEAD at audit time `80d325f`,
docs-only on top).

## Verdict

**Conditionally ready — ship S only with persistence; it is not a one-liner.**
The original design numbers (`docs/SURVIVAL_DESIGN.md:113-123,168`) are
adoptable almost verbatim, and the dawn transaction belongs in the existing
cycle-dawn block (`web/game.js:6426-6452`). But needs and haul currently reset
on every run start/reload, so a dawn levy charged from haul without persisting
both would be unfair and exploitable (quit-to-title refills hunger to 80).
S = persistence + one dawn transaction + dawn-report lines + low-tier bar
state. Continuous per-second drain, eat/drink prompts, and garden/collector
production are M, not S.

## Glossary (6)

| Term | Meaning |
|---|---|
| Dawn levy | The single dawn transaction: drain meters, consume 1 food + 1 water from haul, restore meters if paid |
| Meal / Drink | 1 haul `food` → +40 hunger; 1 haul `water` → +50 thirst, capped 100 (design `:117-118`) |
| Low | Meter 1–29: soft penalties only (stamina cap), dawn toast naming the deficit |
| Empty | Meter 0: stamina cap 50 + −10 health at dawn, floored — starvation alone never kills |
| Faucet k7/k10 | Deterministic daily haul: first-7-nodes food1·water2, perfect-10 food1·water2 (`docs/SURVIVAL_BALANCE.md:34-38`) |
| Haul vs wallet | Scavenge inventory (`web/scavenge.js:41`) vs persisted build wallet; food/water live only in haul today |

## 1. Current needs-state audit [CODE]

| Fact | Evidence |
|---|---|
| Hunger/thirst init 80, health/stamina 100 | `web/game.js:111` (`state = { …, hunger: 80, thirst: 80 }`) |
| **Only other writes are the run-start reset to 80** | `web/game.js:5815-5816`, inside `startRun` (health/stamina reset `:5813-5814` alongside) |
| **No decrement anywhere** — grep `hunger\|thirst` over `web/game.js` returns only init, reset, and the two `setNeeds` pushes | `web/game.js:5551-5552` (per-HUD-tick), `:5929-5930` (survival start) |
| Stamina is the only need that moves: grind −3/s, idle regen +4/s | `web/game.js:6173-6175`; bail −15 `:5412`; ollie −4 (survival) `:6301` |
| HUD bars are honest renderers of static values: width + number, no low/threshold state, no eat/drink affordance | `web/survival_hud.js:24` (`NEED_KEYS`), `:95-118` (bar CSS), `:287` (labels), `:371-380` (`setNeeds`); the only "low" styling is the clock at ≤30 s (`:353`) |
| HUD default is also 80/80 | `web/survival_hud.js:465` |
| Food/water faucet is deterministic, fridge-only | `web/scavenge.js:187-197` (`lootFor`: fridge → `['food','water']` by parity); node 1 → 2 water, node 6 → 1 food (`SURVIVAL_BALANCE.md:26-32`) |
| **Food/water have no sink**: `HAUL_TO_BUILD` converts only wood→wood, scrap→metal, meds→cloth (transfer semantics); food/water/fuel/parts stay in haul forever, contributing only to score weight | `web/game.js:4350`, `web/scavenge.js:376` (`haulWeight`) |
| Dawn exists and keeps haul, but charges nothing | `web/game.js:6426-6452`; `:6431-6433` reloads loot with inventory preserved, empties cleared |
| Day-length bands | `web/game.js:98-105`: Day 1 = 240 s skate, Days 2–4 = 210 s bike, Day 5+ = 120 s car; cycle freezes in build mode `:6420` |
| **Nothing persists**: needs reset every `startRun`; haul wiped by `loot.reset()` at survival start (`:5871`); store is `{version, day, emptied, lastReport, objIndex}` only | `web/game.js:4256-4332` (sanitizers `:4306-4311`), `:5891-5905` |
| Garden/water_collector are visual pieces only — no yield code | `web/base.js:133-155` (geometry builders); design yield `+2/day` is unbuilt (`SURVIVAL_DESIGN.md:172-173`) |
| Design intent already on the books | `SURVIVAL_DESIGN.md:98` (morning: "eat, drink"), `:113-123` (drain table, "drain at day end, not during the run"), `:168` (upkeep 1 food + 1 water/survivor/day); balance doc excludes it from E2 math until built (`SURVIVAL_BALANCE.md:147-152`) |

Prior lanes agree with the shape above: dawn upkeep 1f+1w in endless S2
(`SWARM3_20261214_endless.md:126-132`), production-pays-upkeep in its M3
(`:166-172`) / baseprog M3 (`SWARM3_20261214_baseprog.md:186-197`), and
weather sequencing a needs tick before any thirst-rate claim
(`SWARM3_20261214_weather.md:122-127`).

## 2. Proposed model [REC — owner knobs flagged]

### 2.1 One transaction at dawn (S)

At the existing cycle dawn (`game.js:6426`), in this order, once per day
number (idempotent — same guard pattern as `raidAutoResolved`):

1. **Drain:** `hunger −20`, `thirst −30`, clamped ≥0. (Design `:117-118`.)
2. **Pay:** if haul `food ≥1` and `water ≥1`, consume 1 each and restore
   `hunger +40`, `thirst +50`, clamped ≤100. Partial pay allowed: food paid
   → hunger restored, thirst just drained (and vice versa) — never all-or-nothing.
3. **Deficit:** unpaid side stays drained; tier effects (§2.3) apply; dawn
   report/toast names it: `No food — hunger 60. Find a fridge.` etc.
4. **Report:** dawn intro lines (same channel as raid report `:6444-6452`)
   itemize before→after for both meters and haul counts, so the sink is visible.

No per-second drain in S. Design `:121` is explicit ("the two minutes stay
about skating"), and a dawn-event write cannot double-charge on same-day
death re-enter provided §2.4 persistence lands.

### 2.2 Rates per day-length band

Meter drain is **per survived day, not per real second** — constant totals
across bands; bands differ only in faucet attainability. If M later derives
the bars continuously from cycle progress, the equivalent per-second rates are:

| Band | Days | Day length | Hunger | Thirst | Per-second equiv. (M only) | Realistic faucet |
|---|---|---|---|---|---|---|
| Skate | 1 | 240 s (`:98`) | −20/day | −30/day | 0.083 /s · 0.125 /s | k7: food1·water2 |
| Bike | 2–4 | 210 s (`:99`) | −20/day | −30/day | 0.095 /s · 0.143 /s | k7–k10: food1·water2 |
| Car | 5+ | 120 s (`:100`) | −20/day | −30/day | 0.167 /s · 0.250 /s | k10: food1·water2 |

Scaling drain by seconds instead would punish the 120 s car day with the same
hunger in half the play time — rejected. The band table matters because the
faucet is fixed (food1·water2 ceiling) while search time shrinks.

Survivors: shipped game has 1 survivor; levy = 1f+1w × N with N=1 in S.
Design's Day-3/Day-7 survivor additions (`SURVIVAL_DESIGN.md:169`) are unbuilt;
N≥2 is infeasible on a food1/day faucet without production (M) — a hard gate,
not a formula tweak.

### 2.3 Starvation effects that don't break the core loop

| Tier | Condition | Effect |
|---|---|---|
| OK | meter ≥30 | none |
| Low | meter 1–29 | stamina regen cap 80 (tile ceiling, not a drain); dawn toast only |
| Empty | meter 0 | stamina cap 50; −10 health **at dawn only**, floored at 25 HP — starvation alone can never kill |
| Recovery | next paid dawn | +40/+50 restore returns both meters ≥30 within one paid day from empty (thirst: 0+50; hunger: 0+40) |

Deliberately excluded: speed penalties (design's stamina-at-zero −30% speed
`:116` stays a stamina stat, not a needs effect — speed is map access,
`SURVIVAL_DESIGN.md:145-149`), per-second health drain, ollie penalties, and
the design's "start stamina = 50 + 10 per filled bar" (`:122-123`) — it
conflicts with the shipped 100-reset and grind/bail tuning; drop it.

Grace built into the faucet math: from 80/80, a zero-loot player hits thirst
Empty on dawn 4 (80→50→20→0) and hunger Empty on dawn 5, but Low warnings
fire from dawn 3 (thirst 20) / dawn 4 (hunger 20) — two to three days of
named warning before any penalty beyond the stamina cap.

### 2.4 Persistence prerequisite (the actual S cost)

Additive fields on the existing v1 store (precedent: `objIndex`,
`game.js:4293-4296`): `hunger`, `thirst` (sanitized clamp 0–100, default 80),
and haul `food`/`water` counts (sanitized ≥0; `loot.serialize()` already
produces the shape, `scavenge.js:377-381`). Rules:

- `startRun`/same-day death re-enter **restore** persisted values; never reset
  to 80. Only a new/cleared store defaults to 80.
- Dawn transaction persists meters + haul counts in the same merge-write.
- Quit-to-title mid-day changes nothing (same anti-farm logic as day-locked
  nodes, `SURVIVAL_BALANCE.md:184-192`).
- Haul food/water loaded at survival start from the store (today `loot.reset()`
  at `:5871` wipes them — without this, a reload the night before dawn makes
  the levy unpayable through no player fault).

### 2.5 Worked numbers

**Day 1 (skate band, k7 perfect-ish clear: food1·water2).**
Start 80/80, haul 0. Dawn Day 2: drain → 60/50; pay 1f+1w → **100/100**;
haul left food0·water1. Day 2 starts full.

**Day 1 short clear (k5, nodes 0–4: food0·water2).**
Dawn Day 2: drain → 60/50; water paid only → thirst **100**, hunger **60**
(no tier effect yet); haul food0·water1. Player is told exactly why, and one
fridge (node 1 parity gives water, node 6 gives food) fixes it next day.
This is the knife-edge: node 6 is the *only* food node — k5 players miss food
by construction. Acceptable in S only because the consequence is a named
deficit + stamina cap later, never death or a blocked build (starting kit is
wallet wood/cloth/metal, untouched by the levy).

**Day 5 (car band, k10 Days 2–4 paid daily).**
Each paid dawn pins meters at 100/100; water surplus +1/day (faucet 2, levy 1)
accumulates: entering Day 5, haul ≈ food0·water3. Day-5 k10 adds food1·water2
→ food1·water5. Dawn Day 6 pays 1+1 → 100/100, haul food0·water4.
**Overflow warning:** water stockpile grows +1/day forever (Day 14 ≈ +9
stranded) unless M/L adds a sink (trade at design prices, `SURVIVAL_DESIGN.md:158-166`,
or a fuel/vehicle levy). Food is exactly balanced at perfect clear and
deficit at anything less — the binding constraint by design.

**Zero-loot spiral check:** dawns drain hunger 80→60→40→20→0, thirst
80→50→20→0. Worst case Day 5: both Empty, stamina cap 50, health floored at
25 from needs−10/day. Player can still skate, search, eat next fridge, and
recover in one paid dawn. No soft-lock.

## 3. UI honesty requirements

1. **Bars must move.** Dawn transaction + report lines are the minimum; a bar
   static at 80 for a whole session is the current defect
   (`game.js:5815-5816` is the only write).
2. **Low tier must be visible.** Add a low class to hunger/thirst fills
   (parallel to the clock's `sh-low`, `survival_hud.js:353`) at <30: colour
   shift + the number already rendered (`:371-380` needs no shape change).
3. **Dawn report itemizes the levy** like the raid report: `Ate 1 food
   (hunger 60→100) · Drank 1 water (50→100)`, or the deficit line. Counts in
   the haul panel (`survival_hud.js:270-276`) already show food/water — the
   report reconciles why they changed overnight.
4. **No fake promises elsewhere:** until M ships a tick, weather/heat must not
   claim thirst effects (weather §4.5), and garden/collector labels must not
   claim yield. If S slips, the honest interim is removing the two rows from
   `NEED_KEYS` (`survival_hud.js:24`) rather than showing inert bars — one
   line, decision gate for the owner.
5. Build-mode pause (`game.js:6420`) freezes the cycle, so dawn (and the levy)
   correctly waits; no wall-clock drain is ever implied.

## 4. Top design risks

1. **Food knife-edge on Day 1.** Only node 6 yields food; a cautious k5 first
   run guarantees a Day-2 food deficit. Mitigated by grace (no penalty at 60)
   and named deficits, but first-impression risk is real. Owner knob: swap a
   node-0/1 pick (balance §1.1 already flags node-5 wood fragility similarly).
2. **Persistence is the load-bearing piece.** Without §2.4, quit/reload resets
   needs to 80 (exploit) and wipes haul food/water (unfair levy). This is why
   S is not a one-liner.
3. **Water surplus has no sink.** +1/day at perfect clear, +2/day more with
   M production. Needs a trade/levy overflow in L or haul must cap — decide
   before M3 ships, not after.
4. **Double-charge surfaces.** Same-day death re-enter, reload at dawn,
   build-mode pause: the transaction must be keyed to the day number and
   persisted atomically with the day increment (`game.js:6428-6430`).
5. **Survivor scaling trap.** Design N=2 on Day 3 / N=3 on Day 7
   (`SURVIVAL_DESIGN.md:169`) is infeasible at food1/day — any future
   survivor system must ship with production or a bigger faucet.
6. **Static bars during the day (S).** Dawn-only movement can still read as
   "broken" mid-run; the dawn report + low class carry the explanation.
   M's derived continuous presentation fixes the feel, not the numbers.

## 5. Slices

### S — dawn levy + persistence (ships the sink, honest UI)

- Store: additive `hunger/thirst/haulFood/haulWater`, sanitized, defaults
  80/80/0/0; restore instead of reset at run start; haul loaded at survival
  start instead of wiped for those keys.
- Dawn transaction (§2.1) keyed to day number, inside the existing dawn block;
  partial pay; stamina-cap tiers (§2.3); health floor 25 for needs damage.
- Dawn report lines itemizing drain/pay/deficit; low class on hunger/thirst
  bars; interim honesty gate (§3.4) if S is deferred.
- **Proof bar:** headless dawn sim — start 80/80 × {k5, k7, k10} × 3 dawns
  reproduces §2.5 tables exactly; reload mid-day preserves meters+haul;
  same-day death re-enter neither resets nor double-charges; zero-loot 5-dawn
  soak never kills and recovers in one paid dawn; phone (390×844): dawn toast
  + report readable, bars visibly move, low tier visible; zero console errors.

### M — agency + production (bars move during the day)

- Continuous presentation derived from cycle progress (per-second rates in
  §2.2), frozen in build mode with the cycle; values persisted at dawn only.
- Eat/drink prompt at base (build mode / campfire proximity): spend haul food
  or water on demand between dawns — turns the stockpile into a decision.
- Production pays upkeep (endless M3 / baseprog M3): intact garden +2 food,
  collector +2 water at dawn, active site only. Net at k10 with both:
  food +1·water +2/day after levy — overflow sink (§4.3) becomes mandatory.
- Needs tick then exists for weather heat×thirst (weather §4.5 sequencing).
- **Proof bar:** probe reads meters at cycle 0/.5/1 matching §2.2 rates ±1;
  pause/build-mode freezes meters; eat prompt refused cleanly at 0 stock;
  3-dawn soak with garden+collector = exactly +1f·+2w net; ≥50 fps phone bar
  unchanged (no per-frame allocations in the tick).

### L — scaling sinks

- Multi-survivor upkeep N>1 gated on production coverage; trader overflow
  (sell surplus water/food at design chit prices) or vehicle fuel levy on
  car-band days (endless M3) to absorb the water surplus.
- Spoilage/rotation only on evidence of stockpile abuse; wounds interaction
  (design `:119`) only with a wounds system.
- **Proof bar:** 10-day soak at k10+N=2 with production never negative and
  never soft-locked; overflow sink measurably drains stockpile (≥ levy rate).

Skipped: browser/phone verification and any code change (cloud/light brief);
no playtest of the k5 Day-1 deficit feel — owner knob, flagged in §4.1.
