# SWARM3 2026-12-14 — Alternate Survival Routes (design only)

Cloud/light pass, junction `rogersville-world`, game-code HEAD `85415a4`
(briefed; `web/game.js:6862-6867`, `web/scavenge.js:109-177`, VEH
`web/game.js:196-222` read directly). No browser, code, data or Blender
edits. Sources: `data/game/base_sites.json` (8 sites),
`data/photo_spots.json` (stations + drive-video records V1–V4),
`web/blender_buildings.json` rects (2439, proxy only — see Method),
`docs/coverage/SWARM3_20261214_mobility.md` (tier times/day bands),
`docs/coverage/SWARM_20261214_level.md` (disconnection finding).
**No invented coordinates:** every endpoint below is a record centre,
station, or QA eye already in the repo; anything not in a record is
marked `unknown`.

## Verdict

**NEEDS REVISION — two alternate routes are designable today from
records alone, but neither is one straight `planRouteNodes` segment.**
The current route is a single fixed 817.6 m straight segment
`[1500,−2420]→[2280,−2665]` (`game.js:6864-6865`), ≤10 nodes at 55 m
spacing. The planner (`scavenge.js:109-114`) takes exactly one straight
`from→to` — so a real second/third route must be a *chain* of planner
segments between existing anchors, with per-segment node caps summing
to a day's budget. On that basis:

- **Route 2 — North / Turner Lindsey return** (car-gated escape/feed
  line): north-terminus site → photo #7 → photo #5 bend → Turner
  Lindsey site → photo #1 → town-sign spawn. Recorded road length
  (V2, County 92→Turner Lane) = **3,900 m**; straight-sum of the chain
  = 5,146 m is *not* used (it double-counts the photo#1→spawn leg,
  which is off that road). Full-length is impossible inside any day
  band below Day 5+ car (see tables) — it works only as a segmented,
  multi-base route, which is precisely the progression it should name.
- **Route 3 — East US-72 approach** (bike/car): east-church QA eye
  (3097,−2921) → strip-east site (2232,−2482) → downtown-edge site
  (2306,−2572) → Town Hall photo #10 (2294.6,−2539.8). Straight chain
  = **1,121 m** (lower bound; road-real length `unknown` — V4's 3,200 m
  covers all of US-72 and must not be substituted). Fits Day-1 skate
  budget on paper (≈203 s incl. 10 searches vs 240 s band) and leaves
  cars idle again unless a farther east anchor is added later.

Both fix the level-lane defect (survival corridor disconnected from 7
of 8 base sites, §Anatomy) without new geometry. Neither may be called
shippable until the real `planRouteNodes(town.buildings)` — not the
rect proxy used here — returns node sets on each segment (Proof bar).

## Glossary (6)

- **Ingress route** — the `from→to` segment(s) survival loot is planned
  along (`game.js:6862-6868`); today exactly one, fixed.
- **Planner segment** — one `planRouteNodes` call: straight line,
  buildings ≤35 m off-line become nodes 6 m off-wall, else roadside
  fill at 9.5 m to 90% of segment (`scavenge.js:109-164`).
- **Anchor** — an endpoint that already exists as a record (base-site
  centre, photo station, entrance sign, named QA eye). New routes may
  only chain anchors; intermediate invented points are out of scope.
- **Chain** — a route made of ≥2 planner segments joined at anchors;
  node budget and kind cycle are per-route, not per-segment (design
  decision, §Slices M).
- **Day band** — usable day length by unlock stage: 240 s (Day 1) /
  210 s (Days 2–4) / 120 s (Day 5+) (`game.js:98-105`, mobility doc).
- **Drag-cruise** — flat steady speed `accel/drag` clamped at
  `maxV×1.25` (`game.js:6203-6210`); the speed all times below use.

## Current route anatomy

| Property | Value (record/code) |
|---|---|
| Segment | `[1500,−2420] → [2280,−2665]`, straight **817.6 m** (computed) |
| Planner call | `max:10, spacing:55` (`game.js:6866-6867`); spawn ≈ entrance sign (1500,−2405) (`entrance.js:18-19`) |
| Node rule | building ≤35 m off-line → node 6 m off wall (skipped if `<8.5 m` clearance); fill alternates sides at 9.5 m, only to 90% of segment (`scavenge.js:121-164`) |
| Kinds / yield | fixed cycle by index (`:172-176`); amount `1+(i%3)` (`:188`) — same every day, every route today |
| Search | 1.2 s hold inside 2.5 m reach (`scavenge.js:42-43`); refill at dawn (`game.js:6430-6433`) |
| Objectives | sign→strip→Town Hall on the same line (level doc) — no second objective chain exists |
| Full-clear time | skate ≈154 s / bike ≈125 s / sedan ≈46 s incl. search (mobility doc table, reused verbatim) |

**Disconnection from base choice** (distance from site centre to the
current segment, computed from `base_sites.json` centres):

| Site | Centre | loot/250 m | Road / water (m) | Dist. to current segment |
|---|---|---|---|---|
| us72-strip-placeholder | (2180,−2650) | — (no metrics) | — | 16 m (on-route, the boot default) |
| survey-downtown-edge | (2306,−2572) | 58 | 5.5 / 49.9 | 97 m |
| survey-us72-strip-east | (2232,−2482) | 61 | 6.1 / 166.4 | 160 m |
| survey-wheeler-lake-shore | (1714.7,−2242.9) | 34 | 101.8 / 9.0 | 233 m |
| survey-leemid | (1198,−3334) | 0 | 3.2 / 185.4 | 963 m |
| survey-us72-strip-west | (−224,−1718) | 0 | 9.1 / 95.4 | 1,861 m |
| survey-turner-lindsey | (128,−614) | 19 | 2.9 / 120.3 | 2,268 m |
| survey-north-terminus | (−70,1604) | 14 | 8.4 / 195.6 | 4,319 m |

Five of eight sites sit ≥963 m off the only loot line; two have zero
loot within 250 m and no route at all. Picking any site other than the
placeholder changes nothing about ingress, loot or objectives.

## Method & honesty limits (read before the tables)

- **Times** are analytic, same model as the mobility doc: from rest,
  `v̇=accel−drag·v` clamped at `maxV×1.25`, flat, no grade/steering/
  braking; `+1.2 s × nodes` search included where stated. Real runs
  sit above these numbers (stop-to-stop hops: mobility doc).
- **Distances:** straight-line between anchors is a *lower bound* on
  road distance. Where a drive-video record covers the same roads
  (V2 = Turner Lindsey full length, 3,900 m; V1 = Turner Lane→Lee→
  Wheeler→Town Hall, 2,300 m; V4 = US-72, 3,200 m) it is cited as the
  road-real figure for that extent — never stretched over a different
  extent. Anything else: `unknown`.
- **Node counts** below are a rect-centre proxy
  (`blender_buildings.json`, centres ≤35 m off-segment, ≥55 m spacing)
  standing in for `planRouteNodes`. **The proxy fails its control:**
  on the current route it returns **0** nodes where the shipped
  planner returns ≤10. Counts are therefore indicative of density
  only, never proof a segment will yield nodes. Proof requires the
  real planner on `town.buildings` (Proof bar #1).

## Proposal — Route 2 (North / Turner Lindsey return)

Purpose: give the north-terminus and Turner Lindsey sites a fed route
and a different way *out* (escape) than the west ingress; car-tier
range made meaningful. Anchors are existing records only.

| Seg | From → To (anchor records) | Straight | Rect-proxy nodes* | Feeds |
|---|---|---|---|---|
| 2a | survey-north-terminus (−70,1604) → photo #7 (−49.5,1586.1) | 27 m | 1 | north site ↔ its station |
| 2b | photo #7 → photo #5 bend (−235.8,−581.6) | 2,176 m | 3 (sparse) | Turner Lindsey north half |
| 2c | photo #5 → survey-turner-lindsey (128,−614) | 365 m | 2 | TL site (19 loot/250 m) |
| 2d | TL site → photo #1 Turner Lane (1109.9,−899.2) | 1,022 m | 3 | TL south half |
| 2e | photo #1 → spawn sign (1500,−2405) | 1,556 m | 8 | rejoins current ingress |

\* proxy only — see Method. Road-real length for 2a–2d extent:
**V2 = 3,900 m** (County 92→Turner Lane, recorded). 2e road length:
part of V1 extent, exact sub-length `unknown`.

Full-length times (3,900 m road-real; travel + 12 s for 10 searches):

| Tier (unlock) | Cruise | Full Route 2 | vs day band | Verdict |
|---|---|---|---|---|
| Skate (D1) | 5.8 m/s | ≈684 s | 240 s | impossible — segment-only |
| Bike (D2) | 7.4 m/s | ≈540 s | 210 s | impossible — segment-only |
| E-bike (D2) | 9.7 m/s | ≈416 s | 210 s | impossible |
| Sedan (D5) | 27.5 m/s | ≈160 s | 120 s | **over band** — two-day run |
| Pickup (D7) / SUV (D8) | 26.2 / 25.0 | ≈167 / 174 s | 120 s | over band |

Design reading: Route 2 is not a day route, it is a *progression
spine*: north base (Day 1 feasible only for 2a+first nodes of 2b) →
TL site → town. Each segment is a plausible partial run; the full
spine needs car + a mid-route base deposit (M2 in mobility doc). Its
sparse 2b proxy (3 nodes / 2,176 m) predicts roadside-fill nodes —
acceptable for a transit/escape leg, dishonest if sold as a loot run.

## Proposal — Route 3 (East US-72 approach)

Purpose: feed the two richest surveyed sites (strip-east 61/250 m,
downtown-edge 58/250 m) from the east the current route never visits,
and give Day-5+ cars a second, longer inbound. East-church eye is a
named QA view in the level doc (3097,−2921), not a new coordinate.

| Seg | From → To (anchor records) | Straight | Rect-proxy nodes* | Feeds |
|---|---|---|---|---|
| 3a | east-church QA (3097,−2921) → survey-us72-strip-east (2232,−2482) | 970 m | 5 | east approach |
| 3b | strip-east → survey-downtown-edge (2306,−2572) | 117 m | 1 | richest-site pair |
| 3c | downtown-edge → photo #10 Town Hall (2294.6,−2539.8) | 34 m | 1 | objective terminus |

Chain straight total **1,121 m**; road-real length `unknown` (V4's
3,200 m spans all US-72, both directions — a superset, not this chain).

Times (straight lower bound; add road-real excess when measured):

| Tier (unlock) | Cruise | Route 3 @1,121 m (+12 s search) | vs day band |
|---|---|---|---|
| Skate (D1) | 5.8 m/s | ≈203 s | 240 s — fits, ~37 s slack before detours |
| Bike (D2) | 7.4 m/s | ≈163 s | 210 s — fits |
| E-bike (D2) | 9.7 m/s | ≈128 s | 210 s — fits |
| Sedan (D5) | 27.5 m/s | ≈58 s | 120 s — fits with 52% slack (car speed wasted again) |
| Pickup (D7) / SUV (D8) | 26.2 / 25.0 | ≈60 / 62 s | 120 s — fits, still dominated by sedan |

Rejected candidates (evidence, not preference): Wheeler-lake-shore →
downtown-edge straight 677 m has 4 proxy nodes but the shore site is
101.8 m from its nearest road — no record shows a rideable segment;
LeeMid → placeholder (1,197 m) and US-72-west → TL site (1,159 m)
return 0–1 proxy nodes and both sites survey loot/250 m = 0. Keep
those three as quiet-camp flavour, explicitly off-route.

## Top risks

1. **Planner is single-segment.** Chaining needs a route record
   (ordered segments, shared node budget/kind cycle, per-segment
   `max`/`spacing`) — without it, kind/yield assignment (`i%3`) resets
   per segment and day budgets double-count.
2. **Proxy ≠ planner.** Rect-centre counts failed the current-route
   control (0 vs ≤10). Segment 2b and all sparse counts may be
   emptier (or fuller) under `town.buildings` polys + wall-offset rule.
3. **Straight ≠ road.** Segments cut corners off the carriageway;
   fill nodes at 9.5 m off a straight line may land off-road or in
   buildings where the road bends (worst: 2b, 2,176 m straight).
   Road-real lengths for Route 3 and seg 2e are `unknown`.
4. **Day-band overflow is the design, not a bug — but only if segmented
   runs are supported**: overnight/base-deposit on Route 2 does not
   exist today (haul is kept wherever the player stands, mobility
   Risk 1). Shipping Route 2 without deposit = a route nobody can finish.
5. **Car tiers still dominated.** Route 3 fits cars at ~50% of band;
   pickup/SUV remain slower with no trait. Routes alone don't fix
   tier identity (mobility M1/M3 dependencies) — don't let new routes
   paper over it.
6. **All anchors are `survey-estimated` / QA-grade**, none visually
   approved (level doc). Route endpoints inherit that status.

## Slices

### S — data records first, no new systems
- **S1. Route record schema in `data/game/`**: `routes.json` with
  ordered segments per route (anchor ids, not raw coords), per-route
  `maxNodes`/`spacing`, terminus objective step. Current route becomes
  route 1 unchanged — regression guard for saves/objectives.
- **S2. Planner dry-run harness** (headless, existing test pattern):
  run real `planRouteNodes(town.buildings)` per segment, print node
  counts/positions; a segment yielding <3 building nodes is marked
  transit-only. This replaces every proxy number above with truth.
- **S3. Road-real lengths**: measure chain lengths on the road graph
  in scene frame (or extend drive-video records); until then Route 3
  distances stay labelled lower bounds in any player-facing text.

### M — one system each
- **M1. Chained route runtime**: `initSurvival` iterates route
  segments, one shared `createScavenge` node list, kind cycle and
  `i%3` yields assigned across the whole chain; per-route objective
  steps (Route 2: north→TL→sign; Route 3: church→strip→hall).
- **M2. Base deposit / route banking**: deposit haul at the site a
  route feeds, so Route 2's multi-day spine and remote sites
  (north 4,319 m, TL 2,268 m off current line) become viable.
- **M3. Route select at run start** (pause/HUD, survives hot-swap
  rules from mobility S4): ingress choice is a run identity, not a
  mid-run teleport.

### L — later
- **L1. Ring route** joining Routes 1–3 + V3 north connector once a
  Co55/AL-207 anchor pair is surveyed (level M3/L1 dependency).
- **L2. East extension anchor** beyond the church (recorded site/eye)
  so Day-5+ cars gain >120 s of road on Route 3 instead of slack.
- **L3. Per-route kind tables** (north = wood/meds weight, east =
  parts/fuel) replacing the single fixed cycle — only after haul
  caps exist to make weights choices (mobility M1).

## Proof bar

This design is **not proven** by straight-line math or proxy counts.
A route ships only when:

1. **Planner truth:** headless dry-run (S2) on `town.buildings` returns
   ≥3 building-derived nodes per loot segment (2b waived as transit),
   positions off-road per `scavenge.js:131` rule, kinds/yields sane
   across the chain.
2. **Road truth:** every segment's rideable path follows built corridor
   roads end-to-end (no straight-line corner-cut across unbuilt
   ground); road-real lengths recorded, times re-derived, and each
   route's headline segment fits its intended day band at drag-cruise
   with ≥30 s slack for a naive player (phone build, 390×844).
3. **Connection proof:** booting each fed base site renders stop,
   prompt, search and dawn-refill behaving identically on Routes 2/3
   as on Route 1; minimap shows the active route's nodes/objective
   (level S3 dependency).
4. **No-regression:** Route 1 clears unchanged (node set, objective
   chain, save keys); existing survival saves still boot.
5. **Tier honesty:** published per-tier times for Routes 2/3 match
   instrumented runs within the mobility doc's stop-to-stop envelope;
   no tier is marketed for a route it cannot finish inside its band.

Not proof: rect-proxy counts, straight-line distances presented as
road lengths, or counts of nodes without a ground-level phone view.
