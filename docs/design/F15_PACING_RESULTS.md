# F15 pacing results — the measured ten-day curve

Scripted day-step sim: `web/f15_sim.js`. It drives the REAL night raid
(`web/night_raid.js`) with the real night plan (`nightSpawnPlan` + `night_ramp`)
and real piece HP (base HP × tier multiplier from `web/base_tiers.js`), and a
scripted player: asleep out of sight, wakes when the first barrier hit lands,
waits the wake window of **8 s**, steps out to the fence line
1.9 m from the attacker and swings the best melee unlocked that day. No dodge,
no healing, no gun (ammo spent is always 0). The roaming Hollow swarm from
`siege.js` is not part of this sim; the numbers are the night raid the base has
to hold.

Yard tiers:

- **fresh** — barricade T1 + campfire (the day-1 yard)
- **fence** — barricade T1 + 4-fence ring T1 + campfire
- **prepared** — barricade T3 + 4-fence ring T2 + campfire

## The fresh curve (night 1 → 10)

| Night | Kind | Wave | Yard | Blade | HP lost | Ammo spent | Survived | Held | Reason | Kills | Piece HP lost |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | hallow | 1 | fresh | skateboard | 0 | 0 | yes | yes | held | 0 | 6 |
| 2 | hallow | 1 | fresh | crowbar | 0 | 0 | yes | yes | slain | 1 | 16 |
| 3 | hallow | 1 | fresh | crowbar | 0 | 0 | yes | yes | slain | 1 | 16 |
| 4 | raider | 1 | fence | crowbar | 0 | 0 | yes | yes | slain | 1 | 48 |
| 5 | raider | 1 | fence | hatchet | 0 | 0 | yes | yes | slain | 1 | 48 |
| 6 | raider | 2 | fence | hatchet | 9 | 0 | yes | yes | slain | 2 | 96 |
| 7 | raider | 2 | fence | hatchet | 9 | 0 | yes | yes | slain | 2 | 96 |
| 8 | raider | 3 | prepared | hatchet | 45 | 0 | yes | yes | slain | 3 | 144 |
| 9 | raider | 3 | prepared | hatchet | 45 | 0 | yes | yes | slain | 3 | 144 |
| 10 | raider | 4 | prepared | hatchet | 90 | 0 | yes | yes | slain | 4 | 384 |

## Baselines that prove the tiers

**noFence**

| Set | Night | Yard | Blade | Held | Reason | Piece HP lost |
|---|---|---|---|---|---|---|
| noFence | 4 | fresh | crowbar | no | breach | 45 |
| noFence | 5 | fresh | hatchet | no | breach | 45 |
| noFence | 6 | fresh | hatchet | no | breach | 45 |
| noFence | 7 | fresh | hatchet | no | breach | 45 |

**noPlan**

| Set | Night | Yard | Blade | Held | Reason | Piece HP lost |
|---|---|---|---|---|---|---|
| noPlan | 4 | fence | none | no | breach | 80 |
| noPlan | 5 | fence | none | no | breach | 80 |
| noPlan | 6 | fence | none | no | breach | 152 |
| noPlan | 7 | fence | none | no | breach | 152 |

**fenceT1Hard**

| Set | Night | Yard | Blade | Held | Reason | Piece HP lost |
|---|---|---|---|---|---|---|
| fenceT1Hard | 8 | fence | hatchet | yes | slain | 144 |
| fenceT1Hard | 9 | fence | hatchet | yes | slain | 144 |
| fenceT1Hard | 10 | fence | hatchet | no | breach | 296 |

**freshOut**

| Set | Night | Yard | Blade | Held | Reason | Piece HP lost |
|---|---|---|---|---|---|---|
| freshOut | 4 | fresh | crowbar | no | breach | 45 |
| freshOut | 5 | fresh | hatchet | no | breach | 45 |
| freshOut | 6 | fresh | hatchet | no | breach | 45 |
| freshOut | 7 | fresh | hatchet | no | breach | 45 |
| freshOut | 8 | fresh | hatchet | no | breach | 45 |
| freshOut | 9 | fresh | hatchet | no | breach | 45 |
| freshOut | 10 | fresh | hatchet | no | breach | 45 |

## Verdicts (from `tierVerdicts()`)

- fresh player holds nights 1–3 with a barricade and one blade: **PASS**
- nights 4–7 need a fence and a plan (fence ring + wake/step out/fight holds; the same plan on a bare barricade breaks every night 4–7; a fence ring with no plan breaks every night 4–7): **PASS**
- nights 8–10 need a prepared yard (prepared holds 8–10; a T1 fence ring breaks on night 10; a fresh yard breaks every night 8–10): **PASS**

## What the sim changed (numbers only; no prices, no rewards, no loot table)

Before the tune, a fresh yard + blade held nights 4–9 with only the finale
breaking, and a T1 fence ring held the night-10 finale — so the fence and the
prepared yard were not needed in the measured curve. Changed in
`nightSpawnPlan` (`web/f7_nights.js`) so the raid hits barriers harder and
the fence does its real job (all raiders on one bare barricade, split across
the fence ring, and the wake window is the same for every yard):

- raider barrier hit damage: 12 from night 4, **24 on the night-10 finale**
  (was 3–5, finale 12, from `raidHitDamage`). `interval` stays 2.5 s.
- wake window `WAKE_WINDOW_S` = 8 s (exported for the sim and the docs).

Result: the fresh barricade (45 hp) breaks during the wake window from night 4
on; the T1 fence ring (80 hp a side) holds 4–9 and breaks on the finale; the
prepared yard (T2 ring, 120 hp a side, T3 barricade 135 hp) holds all ten
nights. The night-10 finale is the tightest night: 90 HP lost, 10 HP left.

Not measured: the roaming Hollow swarm, dodging, healing, guns, a real player's
aim, and a human reaction time (the sim's wake window stands in for it).
