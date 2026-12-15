# SWARM3 2026-12-14 — Survival Mobility Progression

Cloud/light pass only: targeted audit of survival movement + route code at
briefed HEAD `85415a4` — `web/game.js` (VEH table, day bands, vehicle gates,
movement integration, swarm/raid, route call), `web/scavenge.js` (full),
`docs/SURVIVAL_DESIGN.md`, `docs/SURVIVAL_BALANCE.md`. No browser, no code
edits, no Blender. All times below are analytic lower bounds derived from
the shipped integration equations, not playtest measurements (see Proof bar).

## Verdict

**NEEDS REVISION — the day-gating skeleton works, but vehicles are not yet
a progression *system*.** Unlock days (bike Day 2, cars Day 5+, pickup Day 7,
SUV Day 8) and banded day lengths (240 s / 210 s / 120 s) are implemented
and internally consistent (`web/game.js:98-105`, `:3884-3908`). But tier
choice currently changes only top-end speed on one fixed 817 m, 10-node
route — there is no haul capacity, load penalty, fuel, noise, parking or
swap cost, and no farther zone for car speed to unlock. Net effect by tier:

- **Day 1 (skate): tight but viable.** Drag-cruise 5.82 m/s (not the
  documented 8 m/s) makes a perfect 10-node clear ≈154 s of the 240 s day
  before detours, braking, grade or learning — workable for a first run
  that stops at ~7 nodes, punishing if the design numbers are trusted.
- **Days 2–4 (bike): comfortable.** 7.43 m/s cruise clears ≈125 s of 210 s.
- **Day 5+ (cars): speed is wasted.** A sedan clears the same fixed route
  in ≈46 s of a 120 s day, after which there is nothing farther to drive
  to; pickup (Day 7) and SUV (Day 8) are strictly *slower* than the
  Day-5 sedan with no compensating capacity, off-road or defense trait.
- **Free instant hot-swap** (keys 1–5 / pause panel, no cost, no parking)
  lets a Day-5+ player take the best vehicle for every moment, quietly
  deleting the tier trade-offs the unlock curve is supposed to create.

The math is fixable with small, mostly data-side changes (S slices below);
the missing capacity/fuel/zone layer is the M/L work.

## Glossary (6 terms, this audit's usage)

- **Drag-cruise** — steady speed where throttle accel balances linear drag,
  `v = accel/drag` (`web/game.js:6203,6208`), further limited by the
  `maxV*1.25` clamp (`:6210`). It, not `maxV`, is the flat-ground speed.
- **Hop** — one ~55 m node-to-node leg (`spacing: 55`, `:6867`;
  `web/scavenge.js:109,144`), timed from rest to rest.
- **Reach bubble** — the 2.5 m radius around a loot node inside which the
  1.2 s search can run (`web/scavenge.js:43,300-309`).
- **Day band** — the day-length tier by unlock stage: 240 s (Day 1),
  210 s (Days 2–4), 120 s (Day 5+) (`web/game.js:98-105`).
- **Haul weight** — sum of inventory counts (`web/scavenge.js:376`);
  design intent was a capped carry (`docs/SURVIVAL_DESIGN.md:130`), code
  has no cap.
- **Hot-swap** — switching vehicle in place via keys 1–5/buttons
  (`web/game.js:3978-3987,4036`), gated only by unlock day (`:3898-3908`).

## Time-to-node table (per vehicle tier)

Route geometry: spawn ≈ route start (`web/entrance.js:16-19`, 1500,−2405)
to route end (2280,−2665) = **817 m** (`web/game.js:6862-6867`), ≤10 nodes,
55 m spacing floor; node 1 ≈55 m along, node 5 ≈275 m, node 10/end ≈817 m
(idealised even spacing — building candidates and the 90%-of-segment fill
cap in `web/scavenge.js:141-163` shift exact positions). Times are flat,
straight-line, no grade/steering-scrub/traffic: travel from rest under
`v̇ = accel − drag·v` (clamped at `maxV*1.25`), plus 1.2 s search per node
counted (`web/scavenge.js:42`). Full-stop-per-node reality sits between the
continuous column and 10× the hop + 12 s search (skate ≈125 s, bike ≈114 s,
sedan ≈65 s); add braking time, the 9.5–14.5 m off-centreline
node detour (`web/scavenge.js:131-133,157`), and re-acceleration.

| Tier (unlock) | accel/drag → cruise (cap) | Node 1 (~55 m) | Node 5 (~275 m) | Node 10 / route end (817 m) | Full clear vs day band |
|---|---|---|---|---|---|
| Skate / longboard (Day 1) | 3.2/0.55 = **5.82 m/s** (cap 10) | 11.3 s hop | 49 s | 142 s | **154 s / 240 s = 64%** |
| Bicycle (Day 2; or Town Hall) | 2.6/0.35 = **7.43 m/s** (cap 13.8) | 10.2 s | 40 s | 113 s | **125 s / 210 s = 60%** |
| E-bike variant (Day 2) | 3.4/0.35 = **9.71 m/s** (cap 15) | 8.4 s | 31 s | 87 s | **99 s / 210 s = 47%** |
| Sedan / police / taxi (Day 5) | 5.2/0.16 = 32.5 → **27.5 m/s clamp** (22 nominal) | 5.3 s | 14 s | 34 s | **46 s / 120 s = 38%** |
| Pickup / farm (Day 7) | 4.8/0.17 = 28.2 → **26.3 m/s clamp** | 5.5 s | 15 s | 36 s | **48 s / 120 s = 40%** |
| SUV / trail (Day 8) | 4.6/0.18 = 25.6 → **25.0 m/s clamp** | 5.7 s | 16 s | 38 s | **50 s / 120 s = 42%** |
| ATV (Day 5) | 3.6/0.18 = **20.0 m/s** (cap 22.5) | 6.6 s | 19 s | 46 s | **58 s / 120 s = 49%** |

Params: `web/game.js:197-222`; unlocks `:3884-3891`; early bike
`:3897-3907` (`or-complete` objective chain). Node columns include
cumulative search time (1.2 s × nodes reached). Notes:

- **On-foot does not exist in code.** No walk/dismount mode was found; the
  Day-1 floor is the skateboard itself. Any "on-foot → skate" staging in
  design text is unbuilt — if wanted, it is a new tier, not a tuning knob.
- **Cars win far less per hop than at cruise.** Sedan cruise is 4.7× skate,
  but a 55 m stop-to-stop hop is only ~2.1× faster (5.3 s vs 11.3 s)
  because accel dominates short legs. The car's real gift is the long
  empty straights — which the fixed route barely has.
- **Day bands over-compensate.** Shortening the day 210 s → 120 s on
  Day 5 while route time falls 113 s → 34 s still leaves the car player
  finishing at 38% of day with nowhere farther to go (Risk 1).

## Top 5 mobility pacing risks

### 1. Car speed buys nothing: one fixed route, shorter day, no return leg

The whole survival run is the single ingress segment
(`web/game.js:6862-6867`), nodes refill at dawn (`:6432`), and the haul is
kept wherever the player stands (`:6431-6432`) — there is no ride-home,
depot deposit, or second zone. Design intent was speed-as-map-access
(downtown ~500 m needs the bike, 1,000–1,200 m needs the car,
`docs/SURVIVAL_DESIGN.md:143-146`), but no zone past 817 m is gated or
rewarded, and building pauses the day clock entirely (`web/game.js:6419-6420`),
so a fast car finish becomes idle/stall time, not range. Pickup Day 7 and
SUV Day 8 are slower than sedan with no trait to justify them — a strictly
dominated choice is a false choice (SDT Autonomy violation).

### 2. Free instant hot-swap deletes tier identity

`setVeh` (`web/game.js:3930-3937`) swaps rig/params in place, retaining
`min(v, maxV)`, callable any time via keys 1–5 (`:3978-3987`) and pause
buttons (`:4036`), gated only by unlock day (`:3898-3908`). Day 5+ play
degenerates to: skate/bike for nimble node work (turn 2.7/1.9 rad/s,
`:197-199`), sedan for transit, swap again for the swarm. Any future
capacity/fuel design must first price the swap (parked-only, mount time,
or per-swap cost) or the prices will be routed around.

### 3. No haul capacity, load penalty, fuel or noise — the designed trade-offs are absent

Design: carry 12 on foot / 18 bike / 24–30 car, −3% speed per unit over 10
(capped −30%), cars "fast, loud and thirsty" (`docs/SURVIVAL_DESIGN.md:130-132,192-193`).
Code: `haulWeight()` is an uncapped sum (`web/scavenge.js:376`), `complete()`
never checks a cap (`:325-337`), VEH has no capacity/fuel/noise fields
(`web/game.js:197-222`), and convertible haul drains live into the build
wallet (`:4350-4370`). A perfect skate clear banks 19 weight — over the
design's *car* floor and 58% over the foot cap — at zero speed cost. Until
caps exist, "vehicle choice for scavenge" has no scavenge axis at all.

### 4. Skate drag-cruise (5.8 m/s) silently breaks the Day-1 numbers — and manual drag-quartering breaks them back

Every planning doc assumes `maxV`: skate 8 m/s (`docs/SURVIVAL_DESIGN.md:139-141`),
bike 11 m/s (`:145`, `docs/SURVIVAL_BALANCE.md:12`). Shipped flat cruise is
accel/drag: skate 5.82, bike 7.43 (`web/game.js:197-199,6203-6210`). Day-1
consequence: route budget shrinks ~40 s vs the 8 m/s assumption (154 s vs
~114 s clear), before grade — uphill equilibrium `v=(accel−8.34·grade)/drag`
(`:6209`) drops skate to ~4.3 m/s on a 10% grade and stalls it near 38%.
Counter-exploit: holding manual cuts drag to ×0.25 (`:6208`, wanted-state
`:6192-6193`), lifting skate toward the 10 m/s clamp until pitch bail
(`:6274`) — expert Day-1 route-running at bike+ speed, invisible to the
balance docs. Decide deliberately: document drag-cruise as the tuning
number, and either bless, cap (survival speed clamp at `maxV`, not ×1.25),
or disable the manual drag bonus in survival.

### 5. Search geometry punishes cars, rolling favours light vehicles — and vehicles don't fight

Search can channel at any speed (`web/scavenge.js:339-358`, no speed gate),
but only inside the 2.5 m reach bubble (`:43`): at cruise you cross it in
~0.9 s on skate, ~0.7 s on bike, ~0.18 s in a sedan — so cars must brake
(~29 m from clamp speed at brake 13, `web/game.js:201,6206`), creep, and
turn (radius ~26 m at cruise, `:6219-6222`) to nodes sitting ≥14.5 m off
the centreline or 9.5 m roadside (`web/scavenge.js:131-133,157`), while a
skate can snake-search at a crawl. Meanwhile defense gives vehicles no
role: Hollow speed 2.6–3.8 m/s (`web/game.js:6802`) never catches anything
rolling, ramming does no damage (only the 2.4 m E-swing kills, `:6787-6800`),
and the night raid resolver is abstract/base-only (`:4693-4695,4857-4905`).
There is currently no scavenge-vs-raid-defense vehicle trade-off to tune —
only escape, which every tier already has.

## Slices

### S — data/small code, do first (no new systems)

- **S1. One-source speed truth.** Derive and publish per-tier drag-cruise
  next to the VEH table; fix `docs/SURVIVAL_DESIGN.md:139-146` and
  `docs/SURVIVAL_BALANCE.md:12` figures (8/11/22 → 5.8/7.4/27.5-clamp, or
  change the clamp to `maxV` and re-derive). Owner picks the clamp intent.
- **S2. Speed-gate the search** (channel only below ~1.5 m/s, or widen the
  bubble per vehicle width) so stop-and-search is honest for cars and
  rolling-search is a deliberate skate/bike trait, not an accident.
- **S3. Manual-in-survival ruling:** cap survival speed at `maxV` or remove
  the ×0.25 drag factor in survival; whichever is chosen, playtest the
  Day-1 route with it (Risk 4).
- **S4. Price the hot-swap minimally:** swap only when near-stop, or add a
  2–3 s mount channel; show cruise + capacity-to-be in the vehicle panel.

### M — one new system each

- **M1. Haul capacity + load penalty** per design (`SURVIVAL_DESIGN.md:130-132`):
  capacity field per VEH type (skate 12 / bike 18 / car 24–30), soft-stop
  at cap with HUD reason, speed penalty curve as an explicit knob. This
  single change makes pickup/SUV viable (cargo) and Day-1 skate routing a
  real choice (k7 vs k10).
- **M2. Second range tier:** a car-distance loop (downtown/north,
  ~1,000–1,200 m per design) with its own nodes, so Day-5+ speed buys
  *access*, plus a return-to-base banking moment so range has risk.
- **M3. Vehicle defense/noise role:** ram damage above a speed threshold,
  car noise drawing Hollow vs quiet bike/skate (design `:192-193`), so
  scavenge-vs-defense is a choosable axis before raid nights.

### L — later / only if M proves the costs bite

- **L1. Fuel economy** (faucet = fuelcan nodes/dawn cache, sink = distance
  driven per tier; cars thirsty, bikes free) with the sink/faucet sized
  against the 120 s car day.
- **L2. Surface speeds:** asphalt/shoulder/sidewalk/dirt multipliers per
  category (cars road-bound, bike shoulder, skate sidewalk), turning the
  map itself into the tier trade-off.
- **L3. Vehicle condition:** tyre/damage state from bails and collisions
  (traffic hits already bail at >3 m/s, `web/game.js:1874-1882`), repair
  sink at the workbench.

## Proof bar

Not met by this light pass. To call mobility progression *done*:

1. **Instrumented clears:** scripted/player runs spawn → node 1/5/10 per
   tier on the real route (owner phone build, `__rsw` probes logging
   timestamps), reporting median vs the table above; Day-1 first-run
   (naive player) must reach node ~7 (the wood node,
   `docs/SURVIVAL_BALANCE.md:36-43`) inside 240 s with ≥30 s to build.
2. **No dominated tier:** each unlockable type wins on at least one
   measured axis (clear time, nodes/day, haul banked, raid outcome) —
   today pickup/SUV/ATV win none.
3. **Exploits measured, then closed or priced:** manual drag-quartering
   top speed sustained in survival; hot-swap frequency per run; search
   channel completed while rolling >2 m/s, per tier.
4. **Day-band feel:** Day-5+ runs must spend their 120 s * travelling*,
   not waiting out the clock/build-pause — route+search utilisation
   ≥60% of band, or M2's extra range has landed.
