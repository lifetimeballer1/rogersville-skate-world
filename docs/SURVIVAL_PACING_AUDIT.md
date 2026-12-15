# Survival pacing audit — clock, route times, raid solvency (analytic)

**Method: analytic only, no browser/playtest run.** Every constant below is
read from shipped code/data and cited `file:line`. Travel times come from
integrating the shipped vehicle equations over route polylines built from
code coordinates (objectives, replicated `planRouteNodes` output on
`town.json` building pts). Ideal-player bounds: flat grade, no collisions,
no bails, perfect braking into each node. Real players are slower — the
margins quoted are therefore ceilings, not expectations.

Resume note: at audit start this file did not exist; `web/game.js` carried
unrelated uncommitted edits. All line citations were re-grepped against the
working tree at writing time.

---

## 0. Constants on disk today

| Constant | Value | Cite |
|---|---|---|
| Day 1 length | 240 s | `web/game.js:97` `SURVIVAL_DAY1_SECONDS` |
| Day 2+ length | 120 s | `web/game.js:98` `SURVIVAL_DAY2_SECONDS`; `dayLengthFor` `:99-102` |
| Swarm + raid trigger | day01 ≥ 0.8 | `web/game.js:103` `SWARM_NIGHT_AT`; raid auto-resolve `:6449`, swarm gate `:6764` |
| Cycle phases | 0 dawn · 0.25 noon · 0.5 golden · 0.75 dusk · 1 night | `web/daynight.js:3`, presets `:17,23,29,35,43`; progress set `web/game.js:6446-6447` |
| Skate | maxV 8, accel 3.2, brake 7.0, drag 0.55 | `web/game.js:194` (VEH table `:193-220`) |
| Bike | maxV 11, accel 2.6, brake 8.0, drag 0.35 | `web/game.js:196` |
| Car / pickup / SUV | 22/5.2/13/0.16 · 21/4.8/12/0.17 · 20/4.6/12/0.18 | `web/game.js:198,200,202` |
| E-bike / ATV | 12/3.4/8/0.35 · 18/3.6/12/0.18 | `web/game.js:216,218` |
| Vehicle unlocks | skate 1, bike 2, car 5, pickup 7, SUV 8 | `web/game.js:3878-3885` |
| Physics | gas `v += accel·dt`; drag `v -= drag·v·dt`; clamp `maxV·1.25` | `web/game.js:6195,6200,6202` |
| Node search | 1.2 s stationary, reach 2.5 m | `web/scavenge.js:42-43` |
| Route call | (1500,−2420)→(2280,−2665), max 10, spacing 55 m | `web/game.js:6854-6860` |
| Raid damage (S=3 base) | gate 45, fence 30, chip 10, stash 25, workbench 20, collector 15, campfire/garden 10, bedroll 5 | `web/game.js:4703` |
| Raid scaling | `S = min(9, 3+⌊(day−4)/2⌋)`, dmg = round(base·S/3) | `web/game.js:4706-4708,4723` |
| Raid cadence | nights 4, 7, 10, 13, 16… `(d−4)%3==0` | `web/game.js:4714-4717` |
| Repair cost | flat ceil(½·build cost), restores full hp at any hp incl. 0 | `web/game.js:4642-4644,4659` |
| Haul→wallet | wood→wood, scrap→metal, meds→cloth, 1:1 transfer | `web/game.js:4344,4361-4364` |
| Piece hp/cost | gate 120hp 6w2m · fence 80hp 4w · stash 80hp 6w · workbench 100hp 8w4m | `data/game/base_pieces.json:6-9` |
| Build pauses clock | cycle + swarm frozen in build mode | `web/game.js:6412,6416` |

**The single most important mechanic:** cruise speed is not `maxV`.
With gas held, `dv/dt = accel − drag·v` (`web/game.js:6195,6200`), so flat
cruise = `min(accel/drag, 1.25·maxV)` (`:6202`):

| Vehicle | accel/drag | 1.25·maxV | Actual cruise | vs nominal maxV |
|---|---|---|---|---|
| Skate | 3.2/0.55 = **5.82** | 10.0 | **5.82 m/s** | −27% |
| Bike | 2.6/0.35 = **7.43** | 13.75 | **7.43 m/s** | −32% |
| E-bike | 3.4/0.35 = 9.71 | 15.0 | 9.71 m/s | −19% |
| Car | 5.2/0.16 = 32.5 | 27.5 | **27.5 m/s** (cap) | +25% |
| Pickup | 28.2 | 26.25 | 26.25 m/s (cap) | +25% |
| SUV | 25.6 | 25.0 | 25.0 m/s (cap) | +25% |
| ATV | 20.0 | 22.5 | 20.0 m/s | +11% |

Cars are the only tested vehicles whose cruise is *faster* than the table
value. Skate and bike — the two vehicles the early game actually runs on —
are 27–32% slower than their nominal maxV everywhere below.

Assumptions excluded (all make real runs slower): grade term
`−9.81·grade·0.85·dt` (`web/game.js:6201`, sampled DEM), steering scrub up
to ~9% `v` loss while turning (`web/game.js:6215-6217`), collisions, bails,
route-finding, node detours beyond the through-node polyline.

---

## 1. DAY 1 REALITY — 240 s, skate-only

### 1.1 Objective chain distance (verify ~946 m claim: **not reproduced**)

Spawn (1500,−2405) `web/entrance.js:19,285`; steps
`web/game.js:6836-6846`; completion = entering each step radius
(`web/objectives.js:64`).

| Leg | Centre dist | Enter-radius dist | Radius |
|---|---|---|---|
| spawn → sign (1536,−2430) | 43.8 m | 27.8 m | 16 (`web/game.js:6839`) |
| sign → strip (2255,−2655) | 753.4 m | 708.4 m | 45 (`:6842`) |
| strip → hall (2318,−2568) | 107.4 m | 83.4 m | 24 (`:6845`) |
| **Total** | **904.6 m** | **819.6 m** | |

The often-quoted ~946 m does not come out of the step coordinates:
904.6 m centre-to-centre, 819.6 m to first enter each circle. 946 m is
presumably a road-polyline estimate; the straight route segment alone is
817.6 m (`web/game.js:6856-6857` endpoints). Planning range: **820–905 m**.

### 1.2 Node route (replicated from code)

`initSurvival()` runs on raw `town.buildings` pts (`web/game.js:3377`)
before `mergeBlenderCollision` (`:6960-6963`), so replicating
`planRouteNodes` (`web/scavenge.js:109-171`) on `town.json` pts with the
`:6854-6860` call reproduces the shipped nodes exactly:

| Encounter # | Node idx | Position | Leg from previous |
|---|---|---|---|
| 1 | 4 | (1555.3,−2427.4) | 59.7 m from spawn |
| 2 | 5 | (1602.1,−2462.0) | 58.2 m |
| 3 | 6 | (1660.3,−2460.4) | 58.2 m |
| 4 | 7 | (1707.0,−2495.0) | 58.1 m |
| 5 | 8 | (1765.2,−2493.3) | 58.2 m |
| 6 | 9 | (1812.0,−2528.0) | 58.3 m |
| 7 | 0 | (1874.5,−2547.6) | 65.5 m |
| 8 | 1 | (2007.2,−2600.0) | 142.7 m |
| 9 | 2 | (2072.2,−2624.7) | 69.5 m |
| 10 | 3 | (2212.4,−2674.1) | 148.6 m |

Spawn→all nodes = 777.1 m; → hall (enter r24) = **902.7 m path**.
Last node → strip site centre (2180,−2650) (`data/game/base_sites.json:9`)
is only ~40 m; → hall enter ~126 m. The downtown survey site centre
(2306,−2572) (`base_sites.json:19`) sits 12.6 m from the hall step centre,
inside its 24 m radius — hall arrival ≈ site arrival.

**Order bug (affects every faucet below):** building candidates are
sorted by route position (`web/scavenge.js:138`), but roadside *fill*
nodes are **appended after** them and never re-sorted (`:150-164`), then
kind/index are assigned by list position (`:166-170`). Result: the six
nearest nodes are indices 4–9 and the four farthest are 0–3 (table above).
Loot kind/amount/yield is keyed to that scrambled index
(`web/scavenge.js:181-191`), so *spatial* clears do not pay what an
index-ordered table predicts. Totals for a full k10 clear are unaffected.

Spatial wallet faucets actually paid (haul transfer `web/game.js:4344`):

| Clear (encounter order) | wood | cloth (meds) | metal (scrap) | Notes |
|---|---|---|---|---|
| first 5 (idx 4–8) | 3 | 3 | 2 | wood+cloth arrive nodes 2 and 5 |
| first 7 (idx 4–9,0) | 3 | 3 | 3 | |
| k10 (all) | 3 | 4 | 3 | same totals as balance doc k10 |

Balance doc k7 (3w·1c·1m, `docs/SURVIVAL_BALANCE.md:37`) is the
*index-order* clear — it is not what a west→east rider receives. Contradiction flagged in §4.

### 1.3 Timed legs at skate cruise (5.82 m/s, accel/drag integrated, 1.2 s stops)

Ideal simulation (flat, perfect braking, search pauses included):

| Day-1 line | Distance | Time | vs 192 s safe* | vs 240 s dawn |
|---|---|---|---|---|
| Objectives only, no stops | ~858 m polyline | ~149 s | ✓ | ✓ |
| First 5 nodes + hall | 836 m | 162.0 s | ✓ margin 30 s | ✓ |
| First 7 nodes + hall | 844 m | 170.0 s | ✓ margin 22 s | ✓ |
| k10 + hall | 903 m | 189.9 s | ≈ 192 s (margin ~2 s) | ✓ margin 50 s |
| Hall → spawn (return west) | 834 m | 145.2 s | ✗ (needs its own day) | ✗ |

\* Safe = before `SWARM_NIGHT_AT` 0.8 (`web/game.js:103,6764`): 0.8·240 =
**192 s**. Dusk warnings fire at 0.75 = 180 s (`web/game.js:4909,4917`
telegraphs; `web/daynight.js:35`).

**Where the clock binds:** the sign→strip leg. 708 m enter-radius at
5.82 m/s ≈ 122 s of the 192 s safe window (64%) before a single search.
The nominal "8 m/s skate" (`web/game.js:194`) would price that leg at
89 s — the drag terminal (`:6200`) silently removes ~33 s there alone.
Each node stop costs 1.2 s search (`web/scavenge.js:42`) plus
brake/re-accelerate loss; k10 stops add ~25 s over the no-stop line.

**Verdict Day 1: completable only in the ideal limit, and only eastbound.**
k7 + chain lands ~170 s < 192 s for a flawless rider; k10 is 189.9 s
against a 192 s wall — zero margin for grade (`:6201`), steering scrub
(`:6215`), a missed turn, or a second search attempt. A new player will
routinely cross into swarm time (Hollow speed Day 1 = 2.6+0.12 ≈ 2.72 m/s,
cap `min(18, 3+2·day)` = 5 — slower than cruise while moving, dangerous
only while stopped searching). "Return to a site" works only if the site
is the east-end Town Hall/downtown site (arrival ≈ hall step, and build
mode then pauses the clock, `web/game.js:6412,5127-5131`); a return to the
west spawn costs another 145 s and is impossible inside Day 1.
**Headline: Day 1 completable Y/N = N for a new player (Y only for a
perfect-line speedrun; k10 effectively impossible on first run).**

---

## 2. DAY 2+ — 120 s cycles

Daily structure differs from Day 1 in two load-bearing ways:

- **Respawn is always the west entrance** (`web/game.js:6671-6676`), but
  **objective progress is banked** and replayed (`:5873-5878`), so the
  820–905 m chain is *not* re-run. The daily loop is
  spawn → ride/scavenge east → arrive site (~723 m straight to the strip
  site) → build (clock paused, `:6412`).
- Safe window in 120 s: swarm/raid at 0.8·120 = **96 s** (`:103,6449,6764`);
  full cycle/dawn at 120 s.

Ideal-simulated route times (same model as §1.3, through-node polyline):

| Vehicle (unlock) | k10 + hall | vs 96 s safe | vs 120 s dawn | Spawn→site, no stops |
|---|---|---|---|---|
| Bike, Day 2 (`:3885`) | 167.8 s | ✗ | ✗ | ~100 s |
| E-bike, Day 2 (`:3880`) | 139.9 s | ✗ | ✗ | ~82 s |
| Car, Day 5 (`:3881`) | 90.2 s | ✓ (barely) | ✓ | ~35 s |
| Pickup, Day 7 (`:3882`) | 94.6 s | ≈ | ✓ | ~37 s |
| SUV, Day 8 (`:3883`) | 97.2 s | ✗ (by ~1 s) | ✓ | ~38 s |

Bike partial clears (to hall): first-5-encountered 137.0 s, first-7
146.8 s — both already past dawn. Even the no-stop bike ride to the site
(~100 s) crosses the 96 s swarm line; it fits the 120 s cycle only with
~20 s of ideal margin, i.e. **1–3 early stops max** (nodes idx 4/5/6 at
55/110/165 m along-route — the fill nodes the scramble bug puts first).

**Cloth/day reality on the bike:** the two meds nodes are idx 8 (3 meds,
5th encountered, 275 m along) and idx 3 (1 med, 10th encountered, 756 m
along, behind a 148.6 m leg). Reaching idx 8 and continuing to site/box
the bike at ~117 s ideal — borderline past the cycle for anyone slower.
Documented "k10 from Day 2" faucet (4 cloth/day,
`docs/SURVIVAL_BALANCE.md:11-14,165`) is therefore **unreachable on Days
2–4 at 120 s**: realistic bike faucet is ~3w·0–3c·0–2m/day depending
whether the rider stops at idx 8, and the far-east nodes 1–3 (2 water,
3 parts, 1 meds) are simply not on the Day-2 menu. Wood survives (idx 5
is the 2nd node met, 3 wood) — metal and cloth starve first.

**Cars change the regime:** Day 5 car does k10 in ~90 s ideal
(cap-cruise 27.5 m/s, `web/game.js:198,6202`), inside both 96 s and 120 s;
pickup Day 7 ≈ 94.6 s (inside 120, at the swarm edge), SUV Day 8 ≈ 97.2 s
(inside 120, just past safe). From Day 5 the documented k10 faucet
(3w·4c·3m/day) is honest. E-bike does **not** rescue Days 2–4 for k10
(139.9 s > 120 s) despite the objective-complete early unlock
(`web/game.js:3891-3898`).

**Verdict Day 2 at 120 s: viable N** for the designed full route/faucet;
viable only as a stripped spawn→site dash with ≤3 early stops, arriving
after swarm-start but before dawn if the line is perfect.

---

## 3. RAID PRESSURE — solvency by day

Reference base: 1 closed gate + fences + stash + workbench (closed-gate
path `web/game.js:4863-4865`: gate takes scaled 45, first fence chips
scaled 10, nothing interior, no steal). Cadence nights 4/7/10/13/16
(`:4716`); `S(day)=min(9,3+⌊(day−4)/2⌋)` (`:4708`); dmg =
round(base·S/3) (`:4723`); hp gate 120 / fence 80
(`data/game/base_pieces.json:7-8`).

| Raid day | S | Gate dmg | Fence chip | Fence main (breach) | Stash* | Workbench* | Gate hp if repaired each raid |
|---|---|---|---|---|---|---|---|
| 4 | 3 | 45 | 10 | 30 | 25 | 20 | full |
| 7 | 4 | 60 | 13 | 40 | 33 | 27 | full |
| 10 | 6 | 90 | 20 | 60 | 50 | 40 | full |
| 13 | 7 | 105 | 23 | 70 | 58 | 47 | full |
| 16 | 9 | **135 ☠** | 30 | 90 ☠ | 75 | 60 | **destroyed in one event** |

\* Interior only on breach/open gate, scaled by intact-perimeter factor
`max(0, 1−0.25·intactPerim)` (`web/game.js:4874-4875`). ☠ = ≥ maxHp.

**Repair bill is flat by construction:** repair = ceil(½·cost) at any hp
(`web/game.js:4642-4644`) — gate 3w·1m, fence 2w — so a closed-gate raid
repair is **5w·1m at S=3 and at S=7 alike**. Against the 3-day faucet
between raids (spatial k10: 9w·12c·9m; spatial k-enc7/day: 9w·9c·9m):

- Wood: 5/9 = **56% of 3-day wood income** — solvent but felt, every raid.
- Metal: 1/9 = 11% — trivial at k10 metal; at the realistic Day 2–4 bike
  faucet (0–2m/day, §2) a 3-day interval banks 0–6m, so the 1m gate repair
  is affordable but competes with any workbench (4m) ambition.

**Destruction is where the curve breaks, not upkeep:**

- *Unrepaired gate:* cumulative closed-gate damage 45 (d4) → 105 (d7,
  15 hp left) → **195 at d10: gate destroyed**. Earliest practical
  death-spiral entry: skip repairs twice, eat the Day-10 kill, then the
  Day-13 raid goes through the breach path (`:4866-4885`).
- *Repaired gate:* survives indefinitely **until S=8** (dmg 120 = hp 120,
  formula day 14) — under the shipped cadence the first S=8+ raid is
  **Day 16 at S=9 (135 ≥ 120): gate one-shot even from full hp**.
  Repair-from-0-hp still costs the same flat 3w·1m (`:4659` restores
  full hp), so Day 16 is solvent *iff* repaired that morning; left
  broken into Day 19, the breach raid at S=9 kills a fence outright
  (90 ≥ 80) and the combined repair bill (gate 3w1m + fence 2w + stash
  3w + workbench 4w2m + collector 2c1m + … ≈ 17–19w) exceeds the entire
  3-day wood faucet (9w) — **first structurally insolvent day: 16**
  (one-shot), **first breach-insolvent raid: 19**.

Steal is negligible (`web/game.js:4820`: min(2, ⌊largest/2⌋,
⌊total/10⌋) ≤ 2 units, breach-only). Death penalty 1 unit
(`web/game.js:4834-4844`) is likewise noise against faucet/day.

**Verdict:** solvent Days 8 and 12 (flat 5w·1m vs 9w/3d faucet);
**first insolvent day = 16** (S=9 gate one-shot); a player who stops
repairing becomes insolvent earlier, **Day 10** (unrepaired gate death).

---

## 4. Contradictions with docs/SURVIVAL_BALANCE.md

Flagged where the balance doc and shipped constants disagree (the doc is
design-stage; code numbers above govern):

1. **Bike cruise assumed 11 m/s** (`docs/SURVIVAL_BALANCE.md:11-13`:
   "route 817 m at 11 m/s = 74 s… perfect clear ≈100 s"). Shipped bike
   cruise is accel/drag = 7.43 m/s (`web/game.js:196,6200`). The doc
   overstates Day-2 speed by 48%; its k10-from-Day-2 faucet assumption
   (§3 table, `:165`) is unreachable at 120 s (§2 above).
2. **k7 faucet is index-ordered in the doc** (`:37` 3w·1c·1m;
   `:42-45` "only wood node is i=5, clears <6 earn zero wood"). The
   unsorted fill (`web/scavenge.js:150-170`) makes the spatial
   first-7 clear worth 3w·3c·3m, with wood at the 2nd node met. The
   doc's Day-1 wood-starvation warning is inverted in practice.
3. **Restart farm "REAL TODAY"** (`:184-192`) is **fixed in shipped
   code**: nodes refill only at cycle dawn (`web/game.js:6422-6424`);
   same-day restart/death re-applies emptied locks
   (`web/game.js:5863,5893-5894`; death path `:6087-6113`). No action.
4. **Raid table rows vs cadence** (`:104-111` lists raid days 6/8): under
   the shipped cadence (`web/game.js:4716`) those are non-raid days; the
   doc's own §3 cadence table (`:167-174`) is the correct indexing.
   S=5 never occurs on a raid night (formula `:4708` skips it: raid S
   sequence is 3,4,6,7,9).
5. **~946 m chain** (assignment/balance folklore): step coordinates give
   904.6 m centre / 819.6 m enter-radius (§1.1). Use 820–905 m.
6. Stale line cites in the balance doc (e.g. day length at
   `web/game.js:90`, repair at `:4281`) — values at `:97-98,4642-4644`
   today are as tabled in §0. The doc's own owner-knob table (`:227`)
   already recommends "consider cap 7 so gate never one-shots" — shipped
   cap is still 9 (`web/game.js:4708`).

---

## 5. Recommendations, ranked

### R1. Band the Day-2 length by vehicle tier — `SURVIVAL_DAY2_SECONDS` 120 → 210 (Days 2–4)
`dayLengthFor` (`web/game.js:99-102`) returns one value for all Day 2+.
Change: Days 2–4 (bike tier) = **210 s**; Day 5+ (car tier) keep 120 s.
- *Number it moves:* bike k10 line 167.8 s vs cycle 120 s → fits 210 s
  with the pre-swarm window at 0.8·210 = 168 s ≈ the clear time itself;
  cloth faucet 0–3c/day → 4c/day (idx 3 reachable).
- *Failure it prevents:* the entire Days 2–4 economy being priced on a
  k10 faucet the 120 s clock makes physically unreachable (§2).
- 180 s is the minimum viable variant (fits the cycle, crosses swarm
  during final searches); 210 s is the "finish before dark" variant.

### R2. Cap raid strength at 7 — `min(9, …)` → `min(7, …)` (`web/game.js:4708`)
- *Number it moves:* max gate damage 135 → **105** (< 120 hp,
  `data/game/base_pieces.json:8`); gate can never be one-shot from full.
  Matches the balance doc's existing recommendation ("consider cap 7 so
  gate never one-shots", `docs/SURVIVAL_BALANCE.md:227`).
- *Failure it prevents:* Day-16 structural breach (§3) and the Day-19
  repair bill (≈17–19w) exceeding the 9w/3-day faucet — i.e. the only
  hard insolvency in the current curve. Late pressure plateaus at S=7
  from Day 14; if rising pressure is wanted, scale repair pro-rata by
  damage fraction instead (balance doc `:178-180` already argues this).

### R3. Sort fill nodes onto the route before assigning kind/index (`web/scavenge.js:149-170`)
Sort the combined node list by along-route distance before the
`map((p,i) => kind: wrappingText(LOOT_KINDS, i))` at `:166-170`.
- *Number it moves:* spatial k7 faucet 3w·3c·3m → documented 3w·1c·1m;
  wood arrival moves from node #2 met to node #6 met.
- *Failure it prevents:* silent faucet scramble — designers tuning
  index-keyed yields (`web/scavenge.js:181-191`) against a spatial
  reality that pays different resources at different distances.
  **Pairing warning:** sorting alone makes early spatial clears
  wood-poor exactly as the balance doc feared (`:42-45`); ship it with
  the doc's own fix (crate pick[0] scrap→wood, `:44-45`) so node #1 met
  pays wood. Do not sort silently.

### R4. Skate drag 0.55 → 0.45 (terminal 5.82 → 7.11 m/s) (`web/game.js:194`)
- *Number it moves:* Day-1 k10 line 189.9 s → ~168 s; pre-swarm margin
  ~2 s → ~24 s; sign→strip leg 122 s → ~100 s.
- *Failure it prevents:* Day 1 being completable only by a perfect-line
  run (§1.3). Cheaper than lengthening Day 1 and keeps the 240 s clock
  meaningful. Alternative with the same effect: Day 1 = 300 s
  (`web/game.js:97`); drag fix preferred — it also speeds every
  skate fallback day, not just Day 1.

### R5. Keep day-locked respawn; do not reintroduce per-start reset
Verified fixed (§4.3): dawn-only refill (`web/game.js:6422-6424`),
same-day locks re-applied (`:5893-5894`). No constant change. The
remaining interplay to watch: because refill is dawn-tied to the
*120 s* cycle either way, R1's longer Days 2–4 also lengthen the farm
interval — correct behaviour (faucet is per-day, not per-minute).

---

## Headline verdicts

- **Day 1 completable: N** (new player). Ideal-line k7+chain ≈170 s and
  k10 ≈190 s against a 192 s pre-swarm wall; the 708 m sign→strip leg at
  drag-cruise 5.82 m/s is 64% of the budget. Only eastbound-to-Town-Hall
  counts; return-to-spawn is impossible same-day.
- **Day 2 at 120 s viable: N** for the designed route. Bike k10 ≈168 s
  ideal; even k5 ≈137 s. Viable only as a ≤3-stop dash to site, and the
  documented 4-cloth/day faucet is unreachable until the Day-5 car
  (k10 ≈90 s at 120 s ✓; pickup Day 7 ≈95 s, SUV Day 8 ≈97 s ✓ cycle).
- **First insolvent day: 16** (S=9, gate 135 ≥ 120 hp one-shot from
  full; unrepaired-gate players insolvent from Day 10). Closed-gate
  solvency itself is flat and fine: 5w·1m repair vs 9w/3-day faucet
  (56% wood) at every S that doesn't destroy the gate.

**Top-3 constants:** (1) `SURVIVAL_DAY2_SECONDS` Days 2–4: 120 → **210**
(in `dayLengthFor`, `web/game.js:99-102`); (2) raid cap `min(9,…)` →
**`min(7,…)`** (`web/game.js:4708`); (3) sort fill nodes before
kind/index assignment (`web/scavenge.js:166-170`, paired with crate
pick[0]→wood) — or, if a pure-constant change is preferred, skate
drag 0.55 → **0.45** (`web/game.js:194`).
