# SWARM 20261214 — Survival economy

Sources read 2026-12-14 via junction: `docs/SURVIVAL_BALANCE.md`,
`docs/SURVIVAL_PACING_AUDIT.md`, `docs/SURVIVAL_DESIGN.md` (planning spec),
`web/scavenge.js` (full), `web/base.js` (cost/cap targeted),
`data/game/base_pieces.json`, plus targeted `web/game.js` lines cited.
Cloud/light only; no code changed. **Code governs where docs are stale**
(see "Already fixed" below).

## Verdict

**CONDITIONAL PASS at Day 5+, FAIL Days 1–4 pacing.** The shipped
transfer conversion, hp-scaled refund, day-locked respawn, and raid cap 7
make the Day-5+ loop solvent (flat 5w·1m raid repair vs 9w·12c·9m per
3 days at k10). Two blockers remain: (1) the route sort shipped without
its paired crate fix, so wood arrives at the 6th node met and early
partial clears pay 0 wood; (2) the 120 s Day-2 clock makes the documented
k10 faucet physically unreachable on the bike. No upkeep sink exists, so
food/water/fuel/parts faucets are stranded and cloth/metal surplus
accumulates uncapped after the starter base.

## Glossary (1 line each)

- **Faucet:** a source that creates currency/items into the player economy.
- **Sink:** a destination that permanently removes currency/items from play.
- **Time-to-X:** expected time/actions to accumulate X at current faucet–sink rates.
- **Hard cap:** an absolute maximum that cannot be exceeded (here: 64 pieces, `web/base.js:18`).
- **Soft cap:** a threshold past which gains continue at reduced efficiency (none on wallet/stock today).
- **Diminishing returns:** each additional unit invested yields less benefit than the previous.
- **Opportunity cost:** the best alternative forgone when spending time/resources on X (e.g. a search stop that pays 0 wallet resources).
- **Rubber-band:** catch-up that narrows the gap between ahead/behind states (none in this economy; raid pressure is the only escalator and it is capped).

## Faucet / sink — Day 1 vs Day 5+ (current shipped code, pre-pairing-fix)

Loot is deterministic: kind cycles by index (`web/scavenge.js:14,172-176`),
amount `1+(i%3)` (`:188`), key = `pick[i % pick.length]` (`:189-196`).
Wallet conversion is 1:1 **transfer** wood→wood, scrap→metal, meds→cloth
(`web/game.js:4350`, decrement at `:4361,4369`). Nodes re-sort into travel
order before kind/index assignment (`web/scavenge.js:166-176`), so index
order = encounter order: k7 = nodes 0–6, wood at node 6 met (index 5, 3 wood).

| | Day 1 (240 s, skate) | Day 5+ (120 s, car unlocked) |
|---|---|---|
| Faucet — haul/day | k7 realistic (ideal ≈170 s, pacing §1.3): scrap 1, wood 3, food 1, water 2, meds 1, fuel 2, parts 3; weight 13 | k10 attainable (car ≈90.2 s ideal < 96 s safe window, pacing §2): scrap 3, wood 3, food 1, water 2, meds 4, fuel 3, parts 3; weight 19 |
| Faucet — wallet/day | **3w · 1c · 1m** (kit stock 10w·6c·2m on top) | **3w · 4c · 3m** |
| Sink — one-time | Kit buys exactly gate+fence (10w·2m) *or* campfire+bedroll (5w·4c), not both (balance §1.3) | Starter base from zero 41w·4c·6m = **14 days** wood-bound (ceil: w14/c1/m2) |
| Sink — recurring | None until night-4 raid; no upkeep drain in code | Raid repair **5w·1m per raid** (3-night cadence; `repairCostOf` = ceil(½·cost) flat, `web/game.js:4648-4651`) = 56% of 3-day wood, 11% of metal at k10 |
| Net | Kit-bound build choice on Day 1 | After starter base: surplus ≈ **+1.3w · +4c · +2.7m /day** uncapped (only breach steal ≤2 and death −1 as extra sinks) |

Days 2–4 (bike, 120 s) are the broken middle: bike k10 ≈167.8 s ideal and
k5 ≈137 s (pacing §2), so the documented "4 cloth/day from Day 2" faucet
is unreachable until the Day-5 car; realistic bike earning is a ≤3-stop
dash. Piece costs (the only wallet sinks): campfire 5w, bedroll 4c, stash
6w, fence 4w, gate 6w·2m, workbench 8w·4m, collector 3c·2m, garden 4w
(`data/game/base_pieces.json:4-11`); hard cap 64 pieces (`web/base.js:18,382`).

## Top 5 issues

1. **Sort shipped, pairing fix did not — early clears pay 0 wood.**
   Re-sort at `web/scavenge.js:166-170` landed (pacing R3), but crate
   `pick[0]` is still `'scrap'` (`web/scavenge.js:190`), so the only wood
   node is index 5 — the 6th node met. A first-5-node clear post-sort pays
   wallet 0w·1c·1m (nodes 0–4: scrap/water/parts/meds/fuel), vs 3w·3c·2m
   for the pre-sort spatial first-5. This is exactly the wood-starvation
   the balance doc warned about (`SURVIVAL_BALANCE.md:42-45`) and pacing
   R3 paired against sorting (`SURVIVAL_PACING_AUDIT.md:346-349`).
   Opportunity cost is now inverted: the first five search stops
   (1.2 s each, `web/scavenge.js:42`) buy no buildable wood.
2. **Day-2 120 s clock prices a k10 faucet the bike cannot reach.**
   Cloth is the documented Day-2 gate (bedroll 4c = 4 k7-days but 1
   k10-day, balance §2.3), yet at 120 s the far meds node (index 8) and
   index 3 are off the bike menu; realistic cloth is 0–3/day depending on
   stopping at index 8 (pacing §2). The balance doc's 11 m/s bike
   assumption is stale — shipped cruise is accel/drag 7.43 m/s
   (pacing §4.1). Fix per pacing R1: Days 2–4 = 210 s, Day 5+ keep 120 s.
3. **Four of seven resources have no sink.** Haul keys are 7
   (`web/scavenge.js:41`) but conversion covers 3 (`web/game.js:4350`) and
   all piece costs are wood/cloth/metal only
   (`data/game/base_pieces.json:4-11`). Food 1 + water 2 + fuel 3 +
   parts 3 = 9 of 19 k10 weight (47%) is stranded daily; design upkeep
   1 food + 1 water/day (`SURVIVAL_DESIGN.md:168`) is not implemented
   (balance §2.4). Either ship upkeep paid from haul, or stop paying
   wallet-dead resources on prime route nodes.
4. **Flat repair + finite catalog = late-game surplus inflation.**
   Repair is damage-independent ceil(½·cost) (`web/game.js:4650`), so
   burden is 56% of wood every raid but ~0% of cloth and 11% of metal at
   k10; with only 8 piece types (`data/game/base_pieces.json:4-11`) and
   the 64-piece hard cap (`web/base.js:18`), recurring sinks saturate
   while faucets run forever (day-locked refill, not per-start). Net
   ≈ +1.3w·+4c·+2.7m/day after the starter base. Needs a repeatable sink
   (upkeep, consumable upgrades, or pro-rata repair) — a cap on pieces is
   not a sink for currency.
5. **Day 1 is perfect-line only.** Skate drag-cruise 5.82 m/s makes even
   the ideal k10+chain ≈189.9 s against the 192 s pre-swarm wall
   (pacing §1.3), and a new player's realistic first-5 clear
   (post-sort wallet 0w·1c·1m, issue 1) cannot finish any build the kit
   didn't already buy. Pacing R4 (drag 0.55→0.45, cruise 7.11 m/s, k10
   ≈168 s) or Day 1 = 300 s restores a learner margin.

**Already fixed in code (docs stale — do not re-tune):** haul copy→transfer
(`web/game.js:4352-4370`, contra balance §1.2/§4.2); remove refund is
hp-scaled `⌊cost×hp/maxHp⌋` (`web/game.js:4417-4418`, 4437-4438), not full
(contra balance §4.3); raid strength already capped at 7
(`Math.min(7, …)`, `web/game.js:4716`) so max gate damage is
round(45·7/3)=105 < 120 hp (`data/game/base_pieces.json:8`) — the Day-16
one-shot in pacing §3/§4.6 no longer exists; restart farm closed by
dawn-tied refill (pacing §4.3). `web/base.js` itself holds no refund/repair
math — `removeSelected` just splices (`web/base.js:518-528`); the wallet
legs live in `game.js` callers.

## Crate pick[0] scrap→wood — verdict: APPLY (prior recommendation stands, intent confirmed by code)

Code confirms the pairing warning is live: sort is in, pairing is not
(`web/scavenge.js:166-170` vs `:190`). Apply it as a **replacement**,
`crate: ['scrap','wood'] → ['wood','wood']` at `web/scavenge.js:190`
(node 0: scrap 1→wood 1; node 5 stays wood 3). Reject the order-swap
reading `['wood','scrap']`: k10 wood would collapse 3→1 (starter base
14→41 days) — not what either doc asks.

Exact consequences (amounts unchanged, only node-0 key changes):

| Faucet (wallet/day) | Now | After fix |
|---|---|---|
| k7 (nodes 0–6) | 3w·1c·1m | **4w·1c·0m** (wood at node 1 met *and* node 6) |
| k10 (all) | 3w·4c·3m | **4w·4c·2m** |

Time-to-X (ceil of bottleneck; current → after):

| Target | k7 now → after | k10 now → after |
|---|---|---|
| Gate 6w·2m | 2d → wood 2d, metal ∞ k7-only (kit 2m covers first gate) | 2d → 2d (w2/m1) |
| Fence line ×4 (16w) | 6d → **4d** | 6d → **4d** |
| Workbench 8w·4m | 4d (metal) → ∞ k7-only | 3d → **2d** |
| Starter 41w·4c·6m | 14d → ∞ k7-only | 14d → **11d** (w11/c1/m3) |
| Raid repair 5w·1m /3d | wood 56% → 42% of 3d wood; 1m unpayable from k7-only income | wood 56%→42%, metal 11%→17% |

Trade-off is explicit: the fix buys early wood (the Day-1/Day-2 binding
constraint) at the price of k7 metal going to zero — acceptable because
the starting kit carries exactly the first gate's 2m and Day-5+ k10 metal
(2/day) still funds repairs/workbench. If the owner wants k7 metal
preserved in the same slice, the compensating one-liner is toolbox
`pick[0]` parts→scrap (`web/scavenge.js:192`; parts currently have no sink
at all): k7 would become 4w·1c·3m and k10 4w·4c·5m, at the cost of the
parts faucet (3/day → 0). Recommendation: ship the crate swap alone first;
take the toolbox compensation only if playtests show metal starvation on
partial clears. **Do not ship the sort without the crate fix in any
future route change** — that combination is the current bug.

## Exact next tuning slice (one slice, in order)

1. `web/scavenge.js:190` crate pick[0] scrap→wood (above). Acceptance:
   node 1 met pays wood 1, node 6 pays wood 3, k7 wallet 4w·1c·0m,
   k10 wallet 4w·4c·2m, haul weight unchanged (13 k7 / 19 k10).
2. Then pacing R1: Days 2–4 day length 120→210 s in `dayLengthFor`
   (acceptance: bike k10 167.8 s < 210 s cycle, 0.8·210=168 s safe window
   ≈ clear time; cloth faucet reaches the documented 4/day).
   Do not retune raid cap (already 7), refund (already hp-scaled), or
   conversion (already transfer 1:1) — all shipped.

## Proof bar

- Headless loot-table check: `lootFor(kind, index)` for indices 0–9
  pre/post slice 1 — keys, amounts, k7/k10 wallet totals exactly as
  tabled; no other pick changes.
- Route check: first-encountered node pays wood (index 0 after
  `scavenge.js:166-176` sort); first-5 clear wallet = 1w·1c·0m after fix
  (was 0w·1c·1m).
- Pacing re-sim or playtest: Day-1 k7 completion inside 192 s safe window
  for a non-perfect line; Day-2 bike k10 inside 210 s.
- Solvency re-run: raid repair 5w·1m vs 3-day income at post-fix k10
  (12w·12c·6m) = 42% wood / 17% metal, no day where a full-hp gate is
  one-shot (max 105 < 120 hp).
