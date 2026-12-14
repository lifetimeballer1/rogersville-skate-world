# Survival Phase E2 spec — anti-degenerate fixes + raid/day tuning

Design only; no code. Inputs: `docs/SURVIVAL_BALANCE.md` (rates, [REC]s adopted
below unless noted), `docs/SURVIVAL_PHASE_E_SPEC.md` §§2–5, and the **E1
in-progress diff** read 2026-12-14 (`web/game.js` +265, `web/base.js` +4,
uncommitted at read time — E1 lane mid-flight). Line refs are to that on-disk
shape; E1 may still move them — **implementer re-greps every symbol** (§5).

## 0. E1 as-found (variances from PHASE_E_SPEC — spec against these)

| # | E1 reality | vs spec | E2 consequence |
|---|---|---|---|
| V1 | No module `applyDamage`/`setPieceHp`; shell uses Phase-D `serialize→load` round-trip, batched, D6-gated (`game.js:4352ff` `applyBaseDamage`) | §2.6 proposed [BASE] API | Accept round-trip (proven); **no base.js change in E2**. Revisit only if per-hit actor damage needs sub-frame batching |
| V2 | `RAID_S = 3` const, `raidScaled(a)=round(a·S/3)` (`:4342-44`); breach-path interior amounts are **not** scaled (only gate/fence via `raidScaled`) | §2.3 scale ×S/3 all shares | T5 must scale interior too; identical at S=3 today |
| V3 | `isRaidNight() = forceRaidNight \|\| day>=4` — **nightly from day 4** (`:4348ff`) | design cadence every 3rd night (`SURVIVAL_DESIGN.md:320`) | T5 changes cadence (§2.2); probe override stays |
| V4 | Steal = `min(2, largest)` (`stealFromWallet :4421ff`) | balance §4.4 cap recommended | T4 |
| V5 | Day counter = in-memory `survivalDay` + `__rsw.survivalDay` bridge, **not persisted**; `hud.setDay(survivalDay)` (`:5422ff`) | E3 owns persistence (§3.1) | T2 keys node-refill off the bridge value now; E3 replaces bridge with store (§4) |
| V6 | Rubble: collider+gate-panel skip at hp≤0 ✓ (`rebuildBaseColliders :4195`, `rebuildGateVisuals`); **merged mesh still draws rubble full-height** (base.js untouched there) | §2.5 left owner-pick open | Out of E2 scope; flag only (§6) |
| V7 | hp≤0 clamp fix landed in `base.js` `normalizePiece` (explicit hp clamped 0..max) | §6.7 closed ✓ | Refund-at-0-hp (§1.3) now well-defined |
| V8 | Telegraphs Golden/Dusk ✓, text hardcodes "3 raiders, strength 90" (`raidTelegraphTick :4493ff`); dawn report via `hud.intro` ✓ | §2.4 | T5 dynamizes text from S |

## 1. Anti-degenerate fixes (balance doc §4, adopted verbatim)

### 1.1 (a) Restart farm — day-locked scavenge nodes [T2]

Today: `survival.loot.reset()` at every `startSurvivalMode` (`game.js:5426`)
refills all 10 nodes; quit-to-title never advances the day [SPEC §3.1], so
clear→quit→restart farms the wallet forever.

Spec: shell persists emptied node **indices** in new key `rsw.survival.v1`
(§4). Persist on **any haul change** (not only convertible gains — a fridge
food/water pickup must also lock its node): in `syncHaulToInventory`
(`:4042`, called per survival frame `:5866`) compare full haul dict vs
`lastHaulSeen`; on any delta, snapshot `loot.serialize().empty`
(`scavenge.js:371-75`) and write the key (try/catch, `saveBest` pattern).
Restore in `startSurvivalMode` **after** existing `loot.reset()` (`:5426`):
`loot.load({inventory: loot.inventory(), empty: stored})` re-applies empties
(`scavenge.js:376-93` repaints; inventory arg = current zeros post-reset).
Refill (clear stored empties + `loot.reset()` state) **only** on: timer-end
`finishSurvival` (`:5554`, the day boundary available pre-E3), or stored
`day < raidDayNow()`. Quit-to-title / death-restart same day: **no refill**.
Indices assume `planRouteNodes` order stability (same town data → same route);
a town-data rebuild may remap empties onto different buildings — acceptable
(one-day anomaly), noted §6.

### 1.2 (b) Copy → transfer conversion [T1]

Rates unchanged, 1:1: wood→wood, scrap→metal, meds→cloth (`HAUL_TO_BUILD :4040`).
In `syncHaulToInventory`: compute mapped gains as today, `grantResources(gain)`,
then **decrement those haul keys** by the granted amounts. No scavenge API
exists for spend — shell-side via `loot.load({inventory: haul−gain,
empty: loot.serialize().empty})` (capture empties first; load repaints all,
≤10 nodes/search — trivial). Then set `lastHaulSeen` = post-transfer
`loot.inventory()` re-read, so next frame's delta can't double-count.
Conservation invariant (proof): `haul[k] + wallet[map(k)]` increases by
exactly each search's yield, never more. (Cleaner alternative if the scavenge
lane agrees: `spend(key,n)` — not required; don't block E2 on it.)
Unconverted haul (food/water/fuel/parts) still resets next start — unchanged.

### 1.3 (c) Refund scaling — `⌊cost × hp/maxHp⌋` per resource [T3]

Replace full refund in `baseRefundRemoved` (`:4090-4104`; refund line `:4099`)
with `refundOf(piece)`: for each `[res, cost]`, `⌊cost × piece.hp / maxHp⌋`
(maxHp from `listTypes()` rec, as `maxHpOf :4349` pattern). `piece.hp` is on
the removed return (`base.js` removeSelected). Gate open/closed irrelevant —
state is not part of cost. D6 path unchanged (no refund when save failed).
This is D5 revisited: shipped full-refund (design said 50%,
`SURVIVAL_DESIGN.md:277`) makes remove+replace free at any damage.

Dominance arithmetic (rebuild net = cost − refund vs flat repair):

| Piece (cost, hp) | Repair | hp 100% refund→net | hp 50% refund→net | hp 25% refund→net | hp 0 refund→net |
|---|---|---|---|---|---|
| gate (6w2m,120) | 3w1m | 6w2m→0 | 3w1m→3w1m | 1w0m→5w2m | 0→6w2m |
| fence (4w,80) | 2w | 4w→0 | 2w→2w | 1w→3w | 0→4w |
| workbench (8w4m,100) | 4w2m | 8w4m→0 | 4w2m→4w2m | 2w1m→6w3m | 0→8w4m |

Repair ≤ rebuild-net for hp ≤50% (strictly < below ~35% after floors);
above 50% (chip damage) rebuild is cheaper — both verbs viable, neither
strictly dominated. Rubble: refund 0, half-cost repair-from-rubble wins.
Optional: toast the refund breakdown (module msg is generic) — shell toast
in `baseRefundRemoved` when refund > 0.

### 1.4 (d) Steal cap [T4]

`stealFromWallet` (`:4421ff`): replace `min(2, largest)` with balance §4.4:
`amt = min(2, ⌊largest/2⌋, ⌊walletTotal/10⌋)`, and never below 1 remaining
(the `⌊largest/2⌋` term already guarantees ≥1 left when largest ≥1).
Cases: kit wallet (10w6c2m, total 18) → min(2,5,1)=**1**; total 9 → **0**;
rich wallet (40w…) → **2**. D6 wallet-save guard in current code stays.

## 2. Damage / repair tuning

### 2.1 S formula — pick: `S(day) = min(9, 3 + ⌊(day−4)/2⌋)` [adopted from balance §2.2]

Cap **9, not 7**. Reasoning: cap 7 freezes raids from day 13 (identical
forever — no endless ramp); cap 9's only one-shot is gate-at-S9 (day ≥16,
135 dmg) and rebuild ≈2 days' earnings, so it's pressure, not a wipe.
Cap 7 remains a one-constant owner flip if playtests say otherwise.
Implement: replace `RAID_S` const (`:4342`) with `raidStrength(day)`;
`raidScaled(a, day) = round(a × S / 3)`; **scale interior shares too** (V2).
Defense factor (§2.2.5, shipped: interior ×max(0, 1−0.25×intactPerim)) applies
after scaling, as today.

| Raid day | 4 | 7 | 10 | 13 | 16+ |
|---|---|---|---|---|---|
| S | 3 | 4 | 6 | 7 | 9 (cap) |
| Gate dmg | 45 | 60 | 90 | 105 | 135 ☠ |
| Fence main / chip | 30/10 | 40/13 | 60/20 | 70/23 | 90/30 ☠main |

### 2.2 Cadence — pick: night 4, then every 3rd night (4, 7, 10, 13, 16…)

Design/SPEC intent (`SURVIVAL_DESIGN.md:320`); E1's nightly-from-4 (V3) was a
no-day-counter bridge, not a tuning decision. `isRaidNight(day) = day>=4 &&
(day−4)%3==0`, probe override `forceRaidNight` unchanged. Heat-forced extra
raids stay out (no heat state; E-D4 future). Note balance doc's day-indexed
table (nights 4/6/8/12) reads identically under this cadence at raid days.

### 2.3 Repair costs — flat half-cost ceil, recomputed (all 8) [CODE `game.js:4282-83`]

| Piece | campfire | bedroll | stash | fence | gate | workbench | water_coll. | garden |
|---|---|---|---|---|---|---|---|---|
| Repair | 3w | 2c | 3w | 2w | 3w1m | 4w2m | 2c1m | 2w |

Unchanged from shipped `repairCostOf` — E2 spec-confirms, no code change.
Damage-independent flat rate is what makes §2.1's S-ramp pressure come from
destruction risk, not bill creep (balance §3). Pro-rata repair was rejected
here: with hp-scaled refunds (§1.3) the two-verb equilibrium already holds.

### 2.4 Telegraphs — timings unchanged, text dynamized

Golden p=0.5 / Dusk p=0.75 crossings (`raidTelegraphTick :4493`, driven at
`:5870`) stay. Golden text: `"Tonight: {S} raiders, strength {30×S}. Repair
or run."` (strength 90 at S=3 preserves today's string). Dusk text unchanged
(per-piece hp list). Repair window = p0.75→1.0 of the day length (§3).

## 3. Day length — pick: 240 s Day 1, then 120 s **gated on bike-in-survival**

Analysis (balance §1.1/§2.3): route 817 m one-way. Skate 8 m/s [CODE VEH]
= 102 s riding + 12 s searches + detours ≈ 130–150 s for k10 — **fits 240 s,
misses 120 s**. At 120 s skate-only clears regress to ≈k6–k7, and cloth
faucet is 1/day (duffel i=3 only until i=8) → bedroll (4c) = 4 days,
workbench cloth-bound at 4 days. With bike (11 m/s, design Day-2 unlock)
k10 ≈100 s fits 120 s and cloth returns to 4/day. But survival currently
forces skate (`setVeh(isSurvival ? 'skate' : …)` `game.js:5403`) — 120 s
without the bike gate starves cloth. **Recommendation: Day 1 = 240 s;
Day 2+ = 120 s in the same change that allows bike in survival from Day 2;
if the bike gate slips, hold 240 s.** Never 120 s skate-only.

What breaks at 120 s (all caller-side; `daynight.js` is progress-based
0/.25/.5/.75/1 and unaffected — `daynight.js:3,8-11`):
`SURVIVAL_SECONDS` const (`:90`) → per-day `dayLengthFor(survivalDay)`;
three consumers hardcode the const: `startRun` clock (`:5366`), survival
wall-clock recompute (`:5603`), `day01` progress (`:5868`) and
`hud.setClock(SURVIVAL_SECONDS)` (`:5443`). Telegraph windows halve in real
seconds (Dusk→night repair window 60 s→30 s) — at-site build (§0/V-build)
must stay reachable in that window; phone tap-repair was proven in Phase D
probes at similar budgets. Sequencing: day counter persistence is E3 —
if E3 lands first, E2's length table keys off the store; until then key off
the `survivalDay` bridge (V5). Do not ship length change before T1/T2
(transfer + day-lock), or the shorter day masks the farm instead of fixing it.

## 4. Save shapes / migrations

| Key | Change in E2 | Versioning |
|---|---|---|
| `rsw.base.v1` | none (hp clamp already E1) | stays v1 |
| `rsw.inventory.v1` | none (ints) | stays v1 |
| `rsw.base.gates.v1`, `rsw.base.sites.v1` | none | stays v1 |
| `rsw.survival.v1` **new** | `{version:1, day, emptied:[i…]}` — E3 extends same key additively (lastReport etc.); no bump needed if E2 writes v1 now | v1 |

Missing/corrupt `rsw.survival.v1` → treated as `{day: current, emptied:[]}`
(never throws; same try/catch pattern as inventory load `:4013ff`).

## 5. Ordered tasks (implementer re-greps each symbol first)

| # | Task | Site (re-grep) | Proof (headless 390×844) |
|---|---|---|---|
| T1 | Transfer conversion: decrement haul in `syncHaulToInventory`, preserve empties through `loot.load`, re-read baseline | `game.js:4042-54` | Conservation: search duffel(+1 meds) → wallet cloth +1 **and** haul meds −1; haul+wallet mapped sum increases only by yield; objectives/HUD haul unchanged otherwise |
| T2 | Day-locked nodes: persist `emptied` on any haul delta; restore after `loot.reset()` in `startSurvivalMode`; refill only on timer-end `finishSurvival` or stored-day mismatch | `:5422-26`, `:5554`, `syncHaul…` | **Restart-farm attempt:** clear 3 nodes → quit-to-title → restart survival same day → nodes still empty, wallet unchanged by restart; finish day by timer → next start nodes refilled; reload mid-day preserves empties |
| T3 | hp-scaled refunds in `baseRefundRemoved` (+`refundOf`), D6 path untouched | `:4090-4104` | Math cases gate hp120/60/30/0 → refund 6w2m/3w1m/1w0m/0 (remove-oracle via probe hp-set + Remove); undamaged remove+replace net 0 (relocation unchanged) |
| T4 | Steal cap formula in `stealFromWallet` | `:4421ff` | Wallet cases: kit(18)→1, total 9→0, rich→2; dawn-report line matches; never below 1 in hit stock |
| T5 | S scaling + cadence + interior scaling + dynamic telegraph text | `:4342-44` (RAID_S), `isRaidNight`, `resolveRaidNight :4441`, `raidTelegraphTick :4493` | `setSurvivalDay(8)`+`forceRaidNight` → gate 120→45 (S5=75); day 16 → gate destroyed (135); non-raid day 5 → no resolve at timer 0; Golden text shows computed S/strength |
| T6 | Objectives predicates `built:<type>>=n`, `repaired:any` (SPEC §3.4): optional ctx in `objectives.update`, predicate field in `normalize` — **cross-lane: `objectives.js` is SHELL-owned** | `objectives.js:16-36,55`; `game.js:5903ff` steps | Place 2 fences at site (probe) → step completes without movement; damage→repair → repaired step completes; Day-1 chain regression-clean |
| T7 | Day length 240→120 @Day2+ **with** bike-in-survival gate (§3) | `:90,:5366,:5403,:5443,:5603,:5868` | Day2 start: clock 120, bike selectable, k10 route completable in-budget (probe ride or timing assertion); Day1 unchanged 240; telegraphs fire at p.5/.75 of new length |

Order: T1→T2 (same function/loop; T2's persist-on-delta rides T1's rewrite),
T3, T4 independent; T5 independent; T6 independent; T7 last (depends on
bridge/store day value + bike gate; ideally lands with E3's counter).

## 6. Risks / owner knobs remaining

- **Emptied-index stability:** indices assume deterministic route order;
  town-data rebuild remaps some empties for one day. Accept or store node
  positions (bigger shape — owner call).
- **Rubble visuals (V6):** destroyed pieces still render full-height merged
  mesh. Needs base-lane call (skip in `rebuildMeshes` vs shell fade) — E2
  flags, doesn't fix.
- **Module `applyDamage` (V1):** round-trip load() during damage clears
  selection (E1 re-selects after) and emits skipped-piece warnings on
  corrupt saves mid-raid (revert path covers). Fine at raid granularity;
  per-hit actor damage in a future phase should re-open §2.6.
- **Knobs:** S cap 9 (flip to 7 one-constant) · cadence /3 nights · steal
  formula constants (2, ½, 1/10) · scrap→metal 2:1 if T1 playtests inflate ·
  day-length pair (240/120) + bike gate · refund floor→round variant (`⌊⌋`
  chosen; `Math.round` shifts gate hp60 refund metal 1→1, wood 3→3 — same
  here, differs on odd costs, owner's pick stays ⌊⌋ per balance doc).
- **E-D4 heat** remains out of scope (no heat state; cadence is the raid-size
  governor until then).
