# SWARM3 20261214 — Vehicle cargo traits (design spec)

Sources read via junction, game HEAD `a2ffe75` (as briefed): `web/game.js`
(VEH `:196-223`, unlocks `:3884-3908`, wallet/transfer `:4224-4381`, site
gate `:5135-5145`, dawn `:6426-6433`, route call `:6862-6868`),
`web/scavenge.js` (full), `docs/SURVIVAL_DESIGN.md:125-132`,
`docs/SURVIVAL_BALANCE.md`, and lanes `mobility`, `handling`, `routes`,
`haulux`, `SWARM_20261214_economy`. Cloud/light only; no code changed.
**Code governs** — balance-doc faucet tables are stale (see Audit 5).

Mobility-lane constraint kept throughout: pickup/SUV stay **strictly
slower** than the Day-5 sedan (`maxV` 21/20 vs 22, `game.js:201-206`;
cruise ordering identical under either clamp reading). Handling-lane
constraint kept: variants stay stat clones of their category — cargo
differentiates the 5 categories only, and buys **no** speed, handling,
or absorb trait.

## Verdict

**NEEDS REVISION — cargo is designable today, but only as a
pre-wallet load cap with a base deposit; a cap on today's haul would
never bite.** CONVERTIBLE haul (wood/scrap/meds) is drained into the
uncapped build wallet the same frame it is earned (`game.js:4352-4370`,
synced every frame at `:6415-6417`), so the residue a naive
`haulWeight()` cap would see is only unconverted junk
(food/water/fuel/parts: max 9 of a perfect day's 19). The spec below
therefore caps **load = every unit searched since the last deposit**,
deposited by entering the active base site (the polygon that already
gates building, `:5135-5145` — routes-lane M2 made concrete), and
recommends category caps **skate 12 · bike 18 · car 20 · SUV 24 ·
pickup 30** (ATV/police/taxi inherit car=20, farm=pickup, trail=SUV,
ebike=bike, longboard=skate).

Worked bite on today's single route (Route 1): skate's cap bites in
wallet terms **today** (perfect-day attempt banks the k7 wallet,
4w·1c·0m, losing 2m+3c); bike's bites only on loot that never converts
(1 fuel); all car caps (20/24/30) exceed the perfect day's 19, so cars
bite only when load carries across a day/leg without depositing, or on
routes yielding >19 — the trait is real but its car tier is latent
until routes-lane chains land. That latency is stated, not hidden: if
the owner wants a Day-5 sedan bite on Route 1 itself, the sedan cap
must drop to 16 (knob table in §Proposal), breaking monotonicity
against the Day-2 bike's 18.

## Glossary (6)

- **Load** — units searched since last deposit, 1 per item count (the
  `haulWeight()` unit, `scavenge.js:376`), all 7 haul keys counted.
- **Capacity** — per-category max load before searches refuse/partial;
  a property of the category, inherited verbatim by its variants.
- **Deposit** — entering the active site polygon (`game.js:5135-5139`):
  resets load (S) / converts physical haul to wallet (M).
- **Throughput cap** — the S-slice form: wallet still auto-fills live,
  but the load counter stops searches at capacity until deposit.
- **Wallet** — the uncapped persistent build stock (`rsw.inventory.v1`,
  `game.js:4224-4225`); a bank, not a trunk. Capacity never caps it.
- **Partial take** — at capacity, a search grants `min(amount, free)`
  and still empties the node; the remainder is lost (see Risks).

## Current capacity audit (targeted, file:line)

| # | Finding | Evidence |
|---|---|---|
| 1 | **No capacity exists anywhere.** VEH rows have no load field; `complete()` adds yield unchecked; `load()` accepts any positive inventory (seeded/old saves bypass any future cap unless clamped). | `game.js:197-222`; `scavenge.js:325-329`, `:382-389` |
| 2 | **Live transfer makes a naive haul cap dead.** Wood/scrap/meds (`HAUL_TO_BUILD`, 1:1) are granted then decremented same-frame, every frame; only save-failure rollback (`:4371-4375`) leaves them visible. Unconverted residue on a perfect day = food1+water2+fuel3+parts3 = **9**, below every proposed car cap. | `game.js:4350-4381`, `:6415-6417` |
| 3 | **Wallet is uncapped and must stay so.** Starter 10w·6c·2m; load/save has no max; `grantResources` adds unbounded. Capping the wallet would break refunds, raid-repair math and the starter kit — capacity belongs pre-wallet. | `game.js:4225`, `:4239-4254`, `:4334-4339` |
| 4 | **Haul lifecycle is incoherent for a trunk.** Dawn keeps haul in hand; re-enter resets it (`loot.reset()`, `banked=0`) while emptied nodes stay day-locked — unconverted items silently vanish, converted survive in wallet. A load counter must choose persistence explicitly (S: session, M: stored). | `game.js:6431-6433`, `:5869-5872`, `:5902`, `:4380` |
| 5 | **Route 1 faucet, code-derived (docs stale).** `planRouteNodes(max:10, spacing:55)`; amounts `1+(i%3)`; crate pick is now `['wood','wood']` (economy crate fix shipped), so node 0 pays wood 1, not scrap 1 as `SURVIVAL_BALANCE.md:26-38` tables (3w·1c·1m / 3w·4c·3m). **Current wallets: k7 = 4w·1c·0m at weight 13; k10 = 4w·4c·2m at weight 19.** Node order/cumulative load: n0 wood1(1) n1 water2(3) n2 parts3(6) n3 meds1(7) n4 fuel2(9) n5 wood3(12) n6 food1(13=k7) n7 scrap2(15) n8 meds3(18) n9 fuel1(19=k10). | `game.js:6862-6868`; `scavenge.js:14,41,172-176,187-197`; economy doc `:111-153` |
| 6 | **Design intent was specified, never built:** carry 12 foot / 18 bike / 24–30 car; −3% speed per unit over 10, capped −30%. Mobility lane confirms absence in code. | `SURVIVAL_DESIGN.md:130-132` |
| 7 | **Size today is collision-only; there is no absorb.** Sedan 4.9×1.85 m, pickup 5.9×2.02, SUV 5.2×2.05; collision radius `w/2`, 3-point body, hit >4.2 m/s = bail + `v×0.5`. No vehicle damage, no ram damage. Search reach is a 2.5 m bubble from the player centre, independent of body size — a pickup searches no worse (or better) than a sedan. Cargo ordering below is therefore *cargo-volume reasoning* (open bed > enclosed bay > trunk), not an absorb stat. | `game.js:201-206`, `:6332-6347`; `scavenge.js:43,300-309` |
| 8 | **Deposit does not exist; its trigger does.** Haul is kept wherever the player stands at dawn; no ride-home/deposit (mobility Risk 1, routes M2). But build-mode already requires inside the active site polygon in survival — the natural deposit surface, already computed every frame. | `game.js:5135-5145`, `:6431-6432`; routes doc `:227-229` |
| 9 | **Free hot-swap would route around any cap.** `setVeh` swaps rig/params in place (speed clamped to new `maxV`), keys 1–5 anytime, gated only by unlock day. | `game.js:3930-3937`, `:3978-3987` |

## Proposal — per-category trait table (worked numbers)

Capacities keyed by **rig category** (`VEH_CAT`, `game.js:228-232`),
one field per category; variants inherit automatically. No VEH
handling number changes. Sedan 20 splits the design's unified car
range (24–30): SUV takes the design floor 24, pickup the design
ceiling 30, trunk-only sedan sits below both but above bike 18 —
monotonic order preserved at every unlock.

| Category (variants) | Unlock | Capacity | maxV (unchanged) | Rationale |
|---|---|---|---|---|
| skate (longboard) | D1 | **12** | 8 | Design foot cap verbatim (`SURVIVAL_DESIGN.md:130`) |
| bike (ebike) | D2 | **18** | 11 | Design bike cap verbatim |
| car (sedan, police, taxi, atv) | D5 | **20** | 22 (ATV 18) | Trunk only; = k10 (19) + 1 slack |
| pickup (farm) | D7 | **30** | 21 | Open bed; design car ceiling |
| suv (trail) | D8 | **24** | 20 | Enclosed bay; design car floor |

### Where it bites — Route 1, deposit at start, partial take

Cumulative load by node: 1, 3, 6, 7, 9, 12, **13 (k7)**, 15, 18, **19 (k10)**.

| Category | k7 attempt (nodes 0–6) | k10 attempt wallet | vs perfect k10 (4w·4c·2m) | Slack after k10 |
|---|---|---|---|---|
| skate 12 | 4w·1c·0m — n6 food refused, wallet-neutral | **4w·1c·0m** (stops at n5; n7 scrap2, n8 meds3 refused) | **−2m −3c** (banks k7 wallet on a perfect line) | — (full at n5) |
| bike 18 | perfect 4w·1c·0m | **4w·4c·2m** perfect; n9 fuel1 refused | wallet-neutral (1 fuel lost) | 0 |
| car 20 | perfect | **4w·4c·2m** perfect | — | 1 |
| suv 24 | perfect | **4w·4c·2m** perfect | — | 5 |
| pickup 30 | perfect | **4w·4c·2m** perfect | — | 11 |

Founding consequence to state plainly: at skate cap the Day-1 wallet
ceiling **is** the k7 faucet — metal stays 0/day (already true at k7),
so cloth (bedroll 4c) remains 4 days at skate-only pace, exactly the
balance doc's Day-2-bike-gates-cloth reading. Capacity does not change
that curve; it makes the deposit loop the way past it.

### Where it bites — no deposit (persistent load into a 2nd perfect day)

Load carried = 19 (18 for bike: n9 refused). Free space next day:
car 1 → n0 wood partial1 = **+1w**; suv 5 → n0 wood1, n1 water2,
n2 parts partial2 = **+1w**; pickup 11 → n0–n4 full + n5 wood
partial2 = **+3w·1c·0m**; bike/skate 0 → nothing until deposit.
Deposit cadence this creates: skate/bike deposit daily, sedan daily
(its perfect day nearly fills it), SUV/pickup stretch a day-and-a-half
— pickup's trait is *deposit-skip range*, exercised on routes-lane
Route 2's spine (north→TL→town segments, routes doc `:143-148`) where
a mid-route site deposit may be a day apart. On Route 1 all cars fit
one load; anyone selling pickup-30 on Route 1 alone is selling slack.

### Owner knob (rejected recommendation, priced)

Sedan **16** instead of 20 makes the bite wallet-visible on Route 1:
k10 wallet falls to **4w·2c·2m** (n8 meds partial 1/3 → cloth 2
instead of 4), and SUV 24 becomes a same-day upgrade instead of
deposit-range. Cost: sedan (D5) carries less than bike (D2, 18) —
reads as a downgrade at unlock. Ship only if playtests show cars
never depositing.

Mechanics (both slices): check at search completion — `free =
capacity − load`; `free ≤ 0` → refuse with "Cargo full — deposit at
base" and **node not emptied**; `0 < free < amount` → partial take,
node empties, toast names the split. Load counts parts/food/water/
fuel too (they occupy the trunk; parts3 at n2 is the skate player's
first skip-or-carry decision). Deposit fires on entering the active
site polygon / opening build mode there, toast "+N deposited — cargo
empty". Swapping to a smaller-capacity category with load above its
cap spills nothing: searches simply refuse until deposit.

## Top risks

1. **Hot-swap arbitrage (load-bearing).** Free instant swap
   (`game.js:3930,3978-3987`) lets a Day-7+ player transit in the
   sedan and search in the pickup — capacity becomes a stationary
   stat, speed penalty never paid. Any cargo ship must land with
   mobility S4 pricing (near-stop swap / mount channel / site-only
   swap) or accept pickup-always as the dominant Day-7+ strategy.
2. **S-proxy confusion.** Throughput mode raises the wallet while
   "cargo full" — players will read full + wallet-rising as a bug
   unless the HUD meter shows load against capacity and the deposit
   toast names the reset. Haulux lane already documents converted
   haul vanishing same-frame (`game.js:4367-4370`); cargo inherits
   that invisibility problem at higher stakes.
3. **Persistence fork.** Session-only load (S) resets on re-enter
   while wallet gains persist — a quit/re-enter load-reset exploit,
   bounded today only by day-locked emptied nodes (`:4380,5902`).
   Physical persistence (M) needs a new additive field in the
   survival store; `loot.serialize()` already emits inventory
   (`scavenge.js:377-381`) but no store field reads it back today.
4. **Partial-take loss feel.** Remainder lost when a node empties on
   partial take (n8 meds 1-of-3 under sedan-16 knob) can read as
   theft. All-or-nothing refusal is worse (whole node skipped at
   free<amount). Either way the toast must name taken/lost counts.
5. **Junk occupies trunk.** 9 of 19 perfect-day units never convert
   (parts has no sink at all today). Skate players optimally skip
   toolboxes/fridges — intended choice depth, or felt as punishment
   for searching? Needs a phone playtest read, not a fixture.
6. **Car-tier demand is unproven.** Caps 24/30 are sized for
   >19-unit loads that no shipped route produces; routes-lane proof
   bar (planner truth per segment) is a precondition for claiming
   pickup/SUV cargo *earns* anything. Route 2's sparse 2b segment
   may yield transit, not loads.
7. **Load-penalty trap (L only).** Design's −3%/unit over 10 must be
   per absolute unit, never % of capacity — otherwise pickup's bigger
   trunk becomes a handling compensation, violating the mobility
   lane's strictly-slower constraint.

## Slices

### S — throughput cap + deposit reset (no conversion change)
- `capacity` per category (5 constants, beside VEH or keyed via
  `rigCat`); `loadSinceDeposit` counter in the game shell;
  `createScavenge` gains a cap callback so `complete()` can
  refuse/partial (`scavenge.js:325-337`).
- Deposit = `playerInActiveSite()` true (`game.js:5135`) → reset +
  toast. HUD cargo meter (`load/capacity`) beside haul panel; full
  toast at refusal. No save change (session counter; Risk 3 noted).
- Headless cumulative-yield + cap-outcome table (§Proof).

### M — physical haul + persisted deposit (routes M2)
- Survival stops live-draining convertible haul; deposit at the
  active site converts haul→wallet through the existing
  grant/rollback pattern (`game.js:4334-4375`), so build spends
  (already site-only, `:5143-5145`) see deposited stock only.
- Persist load+haul additively in `rsw.survival.v1` (serialize exists,
  `scavenge.js:377-399`); clamp loaded inventory to capacity.
- Lands with hot-swap pricing (mobility S4) and routes-lane chained
  segments, where deposit-per-site makes Route 2's spine runnable.

### L — weight + load penalty (only if S/M playtest shows no bite)
- Per-kind weights (water/fuel heavy) replacing count=1; design load
  penalty −3%/unit over 10 capped −30%, absolute units only (Risk 7);
  per-route kind tables (routes L3) once weights make kind choice real.

## Proof bar

This spec is proven only when:

1. **Headless loot/cap matrix:** indices 0–9 code-derived yields
   (k7 4w·1c·0m/13, k10 4w·4c·2m/19 — not the stale balance tables);
   per-category outcomes exactly as §Proposal (skate k10 attempt
   4w·1c·0m; bike loses only n9 fuel; cars perfect); edges: free=0
   refuse+node kept, partial take empties node, load>cap after
   down-swap spills nothing, deposit resets only inside the active
   site polygon (never in free skate / timed).
2. **Variant inheritance:** all 12 types resolve to their category
   cap (police/taxi/atv=20, farm=30, trail=24, ebike=18,
   longboard=12); handling numbers byte-identical to today —
   cruise ordering sedan > pickup > suv preserved on the mobility
   lanes' own instrumented runs.
3. **Phone 390×844:** cargo meter legible in survival HUD, full and
   partial-take toasts name counts, deposit toast fires at site
   entry, a search at full capacity loses nothing silently; zero
   console errors. (Not proof: fixture-only cap checks.)
4. **Economy re-run:** days-to-X recomputed with deposit cadence —
   sedan+deposit daily = crate-fix curve unchanged (economy doc
   `:127-135`); skate-only ceiling 4w·1c·0m/day stated in HUD/onboard
   copy so Day-1 metal starvation is taught, not discovered.
5. **No regression:** existing saves boot (over-cap loads clamped or
   grandfathered, never deleted silently); wallet stays uncapped
   for refunds/repairs; Route 1 node set, kinds, day-lock and
   dawn refill unchanged; M-slice survival store loads pre-M saves.
