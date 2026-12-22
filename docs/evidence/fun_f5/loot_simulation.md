# F5 loot table simulation

How much a player gets per hour from the **real loot rolls** on day 1, day 3 and day 7, and whether one hour of loot can pay for one door barricade and one light.

- Script: `scripts/sim_loot_tables.mjs` (ESM, Node only). Rerun: `node scripts/sim_loot_tables.mjs` (about 6 s).
- Full printed output: `loot_simulation.txt`; the same numbers as JSON: `loot_simulation.json`.
- This is a table model, not playtest evidence. The browser run is in `docs/evidence/fun_f5/`.

## What is real, what is assumed

Real (no reimplementation): `createLootDirector` + `search()` from `web/loot_director.js`; `data/game/loot_tables.json` (version 1, identical to the embedded `DEFAULT_TABLES` the game runs on); odds, bundles, pity, tilt, jackpot, keys, respawn days and `onDawn()` refills; `sellPrice()` from `web/economy.js`; piece costs from `data/game/base_pieces.json`.

Place mix: the real planner ran in Node — `planLootPlaces` on `town.json` + `data/game/base_sites.json`, 60 places: container 24 (40%), store 9 (15%), shed 18 (30%), wreck 8 (13%), house 1 (2%). **The fallback weights were not used.**

Seeds: 300 runs per scenario, `seed_i = 0x1295 + i` for `i = 0..299` (full list in `loot_simulation.txt`). Same seeds for every scenario.

Assumptions (stated in the output):

- Waking day = 16 h. Searches per waking hour: day 1 = 6, day 3 = 8, day 7 = 10. A playthrough that leads to a recorded day uses 8/h on days 2–3 and 10/h on days 4–7.
- Needs tilt is off (a rested player, deficits 0). Keys are never held (locked places are skipped). No broadcast drops.
- The map caps searches: 60 places; container/wreck refill at dawn, house/store/shed after 3 days. Hours with no place left are "dry hours" and are counted. Per-hour figures are averages over looting hours (hours with at least one search).
- "Chits per hour" = chit value of the loot at `sellPrice()` (loot drops no chits; selling is the only loot-to-chit path).
- "Ammo per hour" = 0. Guns and ammo stay out of the loot table (Jesce rule). Ammo is bought with chits at the Field Kit (6 chits for 8 rounds).
- First-hour check: door barricade `{wood:3, metal:1}` + one light (campfire `{wood:5}`) = **8 wood + 1 metal**. Starting kit = `{wood:10, metal:2, cloth:6}`.

## Per looting hour (300 runs × 16 h per scenario)

| Day | Rate/h | Searches/h | wood | metal | cloth | parts | food | water | fuel | junk | chits | ammo |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 6 | 6.0 | 4.94 | 5.15 | 3.80 | 1.81 | 1.71 | 1.41 | 1.61 | 2.19 | 42.04 | 0 |
| 3 | 8 | 8.0 | 6.41 | 6.82 | 4.85 | 2.36 | 2.22 | 1.85 | 3.04 | 3.08 | 57.84 | 0 |
| 7 | 10 | 10.0 | 8.23 | 8.57 | 6.40 | 3.14 | 2.92 | 2.42 | 2.74 | 3.66 | 71.11 | 0 |

Per search the yield is flat across days: about 0.82 wood, 0.86 metal, 0.63 cloth, 0.30 parts, 7.0 chits (about 7 chits per search). Day 3 and day 7 are higher per hour only because the assumed search rate is higher; the tables do not scale by day.

Map cap (dry hours): day 1 — 3000 looting hours of 4800 (37.5% dry), 60 searches per player that day. Day 3 — 1200 of 4800 (75.0% dry; the house/store/shed places were searched on day 1 and refill on day 4). Day 7 — 1800 of 4800 (62.5% dry).

## Expected resources from one search, per place kind (odds × bundles)

| kind | wood | metal | cloth | parts | food | water | fuel | junk | rare+ |
|---|---|---|---|---|---|---|---|---|---|
| container | 0.72 | 0.74 | 0.55 | 0.16 | 0.25 | 0.22 | 0.08 | 0.36 | 8.0% |
| house | 0.80 | 0.84 | 0.63 | 0.29 | 0.28 | 0.24 | 0.13 | 0.35 | 14.0% |
| store | 0.82 | 0.89 | 0.66 | 0.38 | 0.30 | 0.24 | 0.15 | 0.34 | 19.0% |
| shed | 0.77 | 0.80 | 0.60 | 0.24 | 0.27 | 0.23 | 0.11 | 0.35 | 12.0% |
| wreck | 0.79 | 0.82 | 0.61 | 0.28 | 0.28 | 0.24 | 1.12 | 0.36 | 13.0% |

The wreck row includes the table's `kindBonuses.wreck.fuel: +1` (a little less after the common/uncommon fuel bundle roll is shared with other items).

## Rare+, pity and special drops (of all searches)

| Day | rare+ | legendary | jackpot | key | rare+ count | pity `sinceRare` resets |
|---|---|---|---|---|---|---|
| 1 | 14.94% | 2.88% | 4.09% | 2.37% | 2690 / 18000 | 2690 |
| 3 | 13.77% | 2.82% | 4.08% | 2.04% | 5330 / 37200 | 5330 |
| 7 | 15.23% | 2.99% | 4.20% | 2.58% | 13467 / 92400 | 13467 |

`sinceRare` resets exactly once per rare+ search, so the pity counter does what the table says: a rare+ search resets it, and misses build the bounded boost (`rareBoostPerMiss 0.02`, max `0.15`).

## First-hour affordability (day 1, 3000 looting hours)

- Starting kit + 1 looting hour: **100.0%** of hours can pay 8 wood + 1 metal (the kit alone is wood 10, metal 2).
- Loot only (no starting kit), 1 looting hour: **18.2%** of hours can pay.
- Cumulative loot only: after 2 looting hours 55.0%, after 3 hours 82.0%, after 4 hours **95.3%**, after 5 hours 99.0%, after 10 hours 100.0%.

So the 90% single-hour loot-only bar is **not** met with the base table. The binding limit is metal: only 78.4% of single loot hours contain any metal, because one bundle is rolled per search and only 1 of the 5 common bundles has metal (wood is the same).

### Proposal (not applied; `data/game/loot_tables.json` is not edited)

In-memory bundle variants, same seeds, day 1:

| Variant | Loot-only can pay (1 h) | wood/h | metal/h | cloth/h | parts/h | chits/h |
|---|---|---|---|---|---|---|
| base table | 18.2% | 4.94 | 5.15 | 3.80 | 1.81 | 42.04 |
| V1 every common bundle carries wood ≥ 1 and metal ≥ 1 | 55.5% | 8.50 | 8.02 | 3.80 | 1.81 | 51.34 |
| V2 V1 + every uncommon bundle carries wood ≥ 1 and metal ≥ 1 | 84.6% | 10.79 | 9.47 | 3.80 | 1.81 | 56.53 |
| V3 V2 + more wood (common wood 3→5, uncommon wood 2→3, wood bundle 5→8) | **92.0%** | 14.28 | 9.47 | 3.80 | 1.81 | 60.03 |

V1 and V2 add no new bundle lines: they add wood and metal counts to the bundles that already exist. V3 is the smallest change tested that meets the 90% single-hour bar, and it is expensive: wood/h +189%, metal/h +84%, chits/h +43%. It also flattens the gamble (almost every search would give both wood and metal).

Recommendation: **no drop change for the first-night goal.** The starting kit pays for the door and the light in 100% of hours, and loot alone pays for them by looting hour 4 (95.3%). Apply V1 (the smallest step, 55.5% single-hour loot-only, wood/h +72%) only if the design wants loot alone to carry a barricade and a light inside one hour; V3 only if the 90% single-hour bar is a hard rule.
