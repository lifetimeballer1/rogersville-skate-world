# SWARM3 20261214 — Grind-spot placement density design (grindplace)

> Cloud/light: no browser, no code edits. Sources via junction only,
> `web/game.js` at HEAD `93fc92e` (extras `:3479-3506,3659-3669`, props
> `:2997-3008`, detection `:6374-6422`), `web/photo_spots.js`,
> `data/world/roads.json` (queried: records within 600 m of photo #10),
> `docs/coverage/SWARM3_20261214_grind.md`, `..._grindfix.md`,
> `..._challenges.md`, `DOWNTOWN_ROADS.md`. Companion mechanics fixes
> (kind/lift, extras gate, per-metre pricing, cooldown) are specified in
> `grindfix.md` and **assumed, not duplicated, here** — this doc is only
> *where and how many*.

## Verdict

**CONCERNS — placement is downtown-only, 4 m everywhere, and the one
guaranteed cluster teaches backwards.** Today there are exactly two
placement sources: a capped 3-prop cluster at the downtown spawn anchor
(`game.js:3486-3506`) and an uncounted `rnd() < 0.16` roll on eligible
downtown/retail storefronts (`:3659-3669`). Turner Lindsey, US-72 and
every photo spot have no lane (photo #10/Wheeler is the spawn block
itself, so it is the exception that proves the rule). Every spot is
4.0 m: usable grounded window ≈3.45 m, so at skate terminal speed
(~5.8 m/s flat, cap 8 at `:198`) a pass lasts 0.43–0.59 s and **never
reaches the 1.2 s periodic combo tick** (`:6419`) — the grind combo
loop is decorative at the speed the game is actually played at.

The fix is density, not volume: one re-ordered spawn teaching cluster,
two further guaranteed downtown clusters on proven tier-1 streets, and
a small number of 6–8 m anchor ledges spaced 60–100 m apart as a lane.
Total spot count stays in the low teens; clutter is controlled by a
ceiling and a clearance rule, not by hoping the seeded roll behaves.

## Glossary (6)

- **Spot:** one record in `grindSpots` (`game.js:2426`); today
  `{x,y,ang,dx,dy,len,lift}`, `len` always 4.0, no `kind` (`grindfix` D2 adds it).
- **Cluster:** 2–3 spots within one block (~32 m), repositioning on foot
  between them. The spawn block is the only cluster today.
- **Lane:** clusters/anchors spaced 60–100 m apart along a street so a
  rider can chain spot → run-up → spot inside one 120 s run/combo.
  The town has a cluster; it has no lane.
- **Anchor ledge:** the one 6–8 m ledge per lane cluster (vs 4 m flavour
  props). Long enough that a terminal-speed pass crosses the 1.2 s tick.
- **Traverse:** grounded distance actually paid per pass ≈ `len − 0.55`
  (entry `|along| ≤ len/2−0.3` `:6382`, exit `> len/2−0.25` `:6398`).
- **Proof traverse count:** passes needed for the 50 m grind challenge
  (`:1261`) at a given `len` — the number every density claim below is
  checked against (§Proof bar).

## Current placement audit (file:line, HEAD 93fc92e)

### Source 1 — spawn cluster, guaranteed 0–3 (`game.js:3486-3506`)

- Anchor = `findDowntown` (`:2833-2854`): widest-road point (width ≥9)
  with most building footprints within 18 m; per its own comment
  (`:2831-2832`) the Wheeler St storefront block by Town Hall wins.
  `town.spawn = anchor` (`:3431-3432`); player spawns there facing
  road heading `h` (`:6696-6699`, forward = `(sin h, cos h)`).
- Candidates: `along ∈ {−16,−6,6,16}` × `side ∈ {+1,−1}` at ±11.0 m
  lateral (`:3490-3494`), gated only by `clearOfBuildings(bGrid,x,y,3.0)`
  at the prop **centre** (`:3495`; helper `:2646-2650`). Cap `placed>=3`
  (`:3492`): first placed is a rail, other two ledges (`:3496-3497`),
  all `len:4.0, lift:0.47` (`:3498-3502`).
- **Teaching order is inverted.** Iteration is `along` ascending, so
  the cap fills from **behind** the spawn (`−16`, then `−6`) before the
  `+6/+16` ahead-of-player candidates are ever reached. The comment
  claim "something to grind in sight" (`:3483-3485`) holds only if the
  behind candidates fail the clearance gate. A new player facing `h`
  may have all 3 props behind them.
- **Axis skew (verify before reordering).** Recorded spot direction is
  `(cos h, sin h)` (`:3500`) but the road/spawn forward frame is
  `(sin h, cos h)` (`:3487,2854`). Mesh and spot agree with each other
  (both via `ang=h`, `lbox`/`at` `:2858-2867`), so grinding works, but
  spot-to-road angle is bearing-dependent — parallel only on exact
  diagonals (full analysis `grind.md:65-73`). Any "parallel to road"
  teaching claim must be checked against the live Wheeler bearing.
- **Offset vs road.** Wheeler St is 9.5 m wide (`roads.json`
  osm/way/7783606, tier1); ±11.0 m lateral puts props ~6 m beyond the
  carriageway edge — sidewalk/frontage/lot, not roadside. No
  road-distance or sidewalk check exists, only the 3 m building gate
  at centre (a 4 m ledge's ends are unchecked).

### Source 2 — storefront scatter, ~16% roll (`game.js:3659-3669`)

- Eligible buildings only: detected street front, `(downtown || retail)`
  and `area > 70`, road within 42 m (`:3601-3605`). One seeded roll per
  eligible building: `rnd() < 0.16` (`:3659`, LCG `:2609-2613` — set is
  deterministic for a given data/call order, size is data-dependent and
  **counted nowhere**; runtime total is readable only via
  `__rsw.grindSpots` `:5353`).
- Position: facade midpoint + outward normal × 2.6 m (`:3660`), angle
  parallel to frontage (`:3661`), second 50/50 roll rail-vs-ledge
  (`:3662-3663`), same `len:4.0, lift:0.47` (`:3664-3668`).
- **No clearance check at all** — not buildings, not benches. A bench
  is placed at the same facade midpoint × 2.3 m on a 34% roll
  (`:3655-3657`); when both rolls hit (~5% of eligible buildings) the
  bench and the ledge/rail occupy the same midpoint 0.3 m apart.
  Doorways and sidewalk edges are likewise unchecked.
- Downtown-only by construction (`downtownAt`, 420 m radius around the
  anchor, `:3434-3435`): nothing on Turner Lindsey, US-72, or rural
  roads — consistent with `challenges.md:25-31,122-136`.

### What every spot costs the player (traverse math)

Entry needs skate category, grounded, `v > 2.0`, `|across| ≤ 0.9`,
`|along| ≤ len/2−0.3`, `|alongV| ≥ 1.4` (`:6375-6384` — aligned roll-on
only, no ollie drop-in, no perpendicular boardslide). Hold pays
16 pts/s + exit lump today (`:6399,6417`; per-metre pricing is
`grindfix` D4). Combo: +1 at exit only if `timer > 0.6` (`:6405`),
periodic +1 every 1.2 s (`:6419`).

| len | Usable traverse | @2.2 m/s | @4 m/s | @5.8 m/s (terminal) | @8 m/s (cap) | 1.2 s tick? | Passes to 50 m |
|---|---|---|---|---|---|---|---|
| 4.0 m (today, all spots) | 3.45 m | 1.57 s | 0.86 s | 0.59 s | 0.43 s | only <2.9 m/s | ≥15 |
| 6.0 m | 5.45 m | 2.48 s | 1.36 s | 0.94 s | 0.68 s | ≤4.5 m/s | ≥10 |
| 8.0 m | 7.45 m | 3.39 s | 1.86 s | 1.28 s | 0.93 s | ≤6.2 m/s; 2 ticks <3.1 m/s | ≥7 |

(skate `maxV:8` `game.js:198`; terminal ≈5.8 m/s is the challenges
lane's flat-ground figure, `challenges.md:76,128-131`.) Read: a 4 m
spot at terminal speed pays its exit combo (+1, timer>0.6 barely
failed at 0.59 s — in fact it *fails* too) and zero periodic ticks.
An 8 m anchor is the shortest length that ticks at terminal speed.
6 m ticks only for a rider who deliberately scrubs speed — a real
skill trade-off, worth having as the mid tier.

### Visibility of what exists

Minimap draws a cyan dot per spot for **every** vehicle/extras state
(`:2121-2127`); the HUD "m to a ledge" arrow is skate-only
(`:5520-5525`). Density on the minimap is currently the *only* map of
grind provision, and it advertises spots to riders who cannot use
them (`grindfix` D1/D3 own the gating fix; placement must not rely on
the dots being correct).

## Proposal — downtown lane, proven roads only (records only)

Rules for every row: street must be a tier-1 record in
`data/world/roads.json` within the downtown corridor; exact XY is
**unknown until derived at build time** from that record's `geom`
(offset from centreline to sidewalk/frontage line, then
`clearOfBuildings` at centre **and both ends**, bench/doorway exclusion
— §Risks 2). No row places a prop at a photo-spot coordinate, on
Turner Lindsey, or on US-72 — those stay grind-dead by design (rural
shoulder rule, `AGENTS.md`; unreachable in a 120 s skate run,
`challenges.md:163-170`). Roads below are from the `roads.json` query
around photo #10 (2294.6,−2539.8): Wheeler St primary tier1 w9.5
(osm/way/7783606, 968 m, 6 m away); Lee Street residential tier1
(7785033, 24 m); Lauderdale Co. 91 secondary tier1 w9.5 (7779687,
133 m); College Street tier1 (7778571, 141 m); Patton Street tier1
(7778141, 144 m); Spring Street tier1 (7774645, 206 m); Bank Street
tier1 (7752395, 221 m).

| # | Road (record) | Type | Len | Why here |
|---|---|---|---|---|
| A1 | Wheeler St (spawn block) | ledge ×1 (teaching #1) | 4.0 m | First prop in the player's facing direction, aligned to spawn heading — the sight-line grind. Replaces the behind-first fill order (§Spawn layout). |
| A2 | Wheeler St (spawn block, opposite side) | rail ×1 (teaching #2) | 4.0 m | Second prop, other sidewalk, same block: teaches side-switch + the kind/lift difference (rail 0.79 once `grindfix` D2 lands). |
| A3 | Wheeler St (spawn block, ahead) | ledge ×1 (teaching #3) | 6.0 m | Third prop 16 m ahead: first length where scrubbing to ≤4.5 m/s earns the 1.2 s tick — introduces the tick inside the first minute. |
| B1 | Lee Street, first segment east of Wheeler junction | anchor ledge ×1 | 8.0 m | Lane anchor: 7.45 m traverse ticks once even at terminal 5.8 m/s (1.28 s). Lee is the long tier-1 record leaving downtown (4,729 m record; only the first ~300 m is lane). |
| B2 | Lee Street (same segment) | ledge ×1 flank | 4.0 m | Run-up/retry prop paired with B1, 15–25 m apart: fail B1, loop, retry without backtracking to Wheeler. |
| C1 | College Street | anchor ledge ×1 | 8.0 m | Second cluster, ~140 m from Town Hall — a full block away from spawn, inside one 120 s run at skate speed. College is a dedicated tier-1 downtown street (`DOWNTOWN_ROADS.md:31-36`). |
| C2 | College Street | rail ×1 flank | 4.0 m | Kind variety at the second cluster so the lane is not ledge-only. |
| D1 | Co. 91 / Patton St corner block | ledge ×1 | 6.0 m | Third cluster terminus (~130–145 m from photo #10): closes a Wheeler→Lee→College→Co.91 loop the minimap can show as a circuit. Pick whichever of the two records has the longer straight frontage at build time — **unknown until measured**. |
| — | Turner Lindsey / US-72 / photo spots #1–#9 | none | — | Deliberately excluded: rural shoulders, hero-shot integrity, and >2 km from spawn. Free-skate grind provision there is `challenges.md` L2, a separate owner call. |

Net new guaranteed surface: **5 spots** (B1,B2,C1,C2,D1) on top of the
3 spawn props, of which 3 are ≥6 m. The 16% storefront roll keeps
running for flavour but is **capped** (below) — the guaranteed lane
must be legible even if the roll happens to roll low.

### Spawn-area teaching layout (replaces `:3490-3504` fill order)

Keep the candidate geometry, change only *which* candidates win and
in what teaching order: **ahead-first**. Priority: `+6 ahead` (A1,
spawn-side, in the facing sight-line) → `+16 ahead, opposite side`
(A2) → `−6 behind, spawn side` (A3, the "turn around and come back"
prop). `−16` is dropped from the teaching set (farthest, behind,
never seen first). Each candidate keeps the `clearOfBuildings` gate;
A3 gets `len:6.0`, A1/A2 stay 4.0 so the first two grinds are
forgiving. **Prerequisite check:** confirm the live Wheeler bearing
makes the spot axis (`:3500`) parallel to the road before calling A1
"aligned with the street" — if skewed, A1 teaches the *spot's*
bearing, which is still consistent (mesh = spot), but the copy and
this layout's "parallel" claim must say so.

### Density vs clutter budget

| Budget line | Limit | Rationale |
|---|---|---|
| Guaranteed lane spots | 8 (3 spawn + 5 cluster) | Enough for a 50 m challenge in 7–10 anchor-led passes instead of ≥15; a loop a player can memorise. |
| Total `grindSpots.length` (incl. 16% roll) | **≤ 18**, asserted by probe | Roll is uncounted today; cap = "stop adding roll spots once guaranteed lane exists in that block" (build-time count check), not a runtime behaviour change. |
| ≥6 m spots | ≤ 3 (A3, B1, C1) + D1 | Long ledges are the reward tier; making everything 8 m inflates every pass and erases the 4 m/6 m skill steps. |
| Min spacing | ≥15 m edge-to-edge between spots; ≥25 m between anchors | 15 m ≈ 2–3 s repositioning at skate speed — chainable, not overlapping sight-lines. Clusters B/C/D are one per block, never two anchors on one frontage. |
| Poly cost | negligible, do not spend here | Ledge = 2 boxes, rail = 3 boxes (`:2998-3008`) ≈ 24–36 tris/prop into the separate `extras` Paint buffer (`:3482,3779`); 18 spots < 700 tris. The budget that matters is *visual*: one prop per facade bay, never on a bench/doorway midpoint (§Risks 2). |
| Exclusions | 0 spots on Turner Lindsey, US-72, photo-spot points, bridges, junctions (within 10 m of centreline intersection) | Protects hero shots and the rural-shoulder rule; junctions are where traffic/bail risk concentrates. |

## Spawn layout (diagram, facing = spawn heading h)

```
        A2 rail 4m (+16, far side)
           \
  ──────────┴────────────────  road centreline, facing →
        A1 ledge 4m (+6, near side) ·
  · spawn (anchor)            A3 ledge 6m (−6, near side, behind)
```

(A1/A2 ahead in the facing sight-line, A3 behind: turn-around prop.)

## Top risks

1. **The roll may already exceed the budget.** Total count today is
   unknown (no enumeration anywhere; only a runtime probe can read
   it). If the 16% roll already yields ≥15 downtown spots, adding 5
   guaranteed ones without the cap creates the clutter this doc
   exists to prevent — and minimap dots (`:2122`) become noise.
   Measure first (§Proof bar 1); the cap slice is a prerequisite,
   not an optional extra.
2. **Unchecked overlaps multiply with density.** Scatter has *no*
   clearance check (`:3659-3669`) and sits 0.3 m from the bench
   midpoint (`:3655-3660`); spawn props check only their centre
   (`:3495`). Every new guaranteed spot must pass centre + both-ends
   building clearance and must not share a facade midpoint with a
   bench (2.3 m) — otherwise the lane visually merges ledge+bench
   into one unreadable prop. This check is build-time placement
   logic, not a mechanics change.
3. **Spawn axis skew may make "teaching" props diagonal.** If the
   `:3500` vs `:3487` frame mismatch is live on Wheeler's bearing,
   A1–A3 are not parallel to the street the player is facing down;
   the first grind then demands a bearing change the tutorial
   layout did not teach. Verify the bearing (one runtime probe) and
   either fix the axis in the `grindfix` pass or re-aim the layout
   copy. Do not place A3 at 6 m until this is resolved — a longer
   diagonal is a longer wrong lesson.
4. **Longer spots + no cooldown = bigger farm.** An 8 m anchor at
   terminal speed pays a full pass every ~8 s of loop time; with
   today's immutable spots (`grind.md:164-170`) and tick+lump
   pricing (`:6399,6417`) that is a strictly better farm than any
   4 m spot. The 6–8 m proposals are only safe **after**
   `grindfix` D4/D5 (per-metre pricing + 8 s cooldown) — sequence
   matters: mechanics slices first, length second.
5. **Ghost spots advertise the lane when Extras are off.** Until
   `grindfix` D1 lands, an Extras-off player still grinds invisibly
   (`:4052-4058` vs `:6375`) and the minimap still points at the
   lane (`:2122`). Placement density makes the ghost state *more*
   visible, not less — do not ship the lane before the gate.

## S / M / L slices

- **S1 — Count and cap (½ day, measurement + one guard).** Probe dump
  of `__rsw.grindSpots.length` + coords at HEAD; pin the number in a
  test. Add the build-time cap: guaranteed lane spots (spawn +
  B/C/D clusters) are placed first, the 16% roll only fills up to
  the ≤18 ceiling. No new props yet. *Gate: §Proof 1.*
- **S2 — Spawn teaching reorder (hours, `grindfix` step 1 companion).**
  Ahead-first candidate priority + A3 at `len:6.0` (the `len`
  parameter already exists in both prop builders and the spot
  record, `:2998,3003,3501` — this is data, not new code paths).
  Axis-bearing verification (§Risks 3) is part of this slice.
  *Gate: §Proof 2, 3.*
- **S3 — Two downtown clusters B + C (½–1 day after S1).** Anchors B1
  (Lee, 8 m) + B2 (4 m), C1 (College, 8 m) + C2 (4 m), placed from
  road records with centre+ends clearance and bench exclusion.
  Depends on `grindfix` D2 (kind/lift) so rails land at 0.79.
  *Gate: §Proof 2–4.*
- **M1 — D1 terminus + loop legibility (1 day).** Co.91/Patton 6 m
  ledge; confirm minimap dots + HUD nearest-ledge arrow (`:5520`)
  present the loop as a circuit. Includes the D1-record choice
  (measure both frontages, pick the straighter). *Gate: §Proof 4.*
- **M2 — Placement registry (1–2 days, overlaps `grind.md` M2).**
  One builder for all sources emitting
  `{kind,len,lift,road,cluster,approach}` with the shared
  clearance/bench/junction rules — replaces the two ad-hoc push
  sites (`:3498,3664`) so density rules live in one place.
- **L1 — Turner Lindsey / US-72 free-skate provision (owner call,
  multi-day).** Explicitly out of scope here; if ever built, it is
  free-skate-only, labelled as such, and must not touch photo-spot
  sight-lines (`challenges.md` L2 owns the design).

## Proof bar (traverse counts + approach runs)

No browser was run for this design (cloud/light). Acceptance for
S1–M1, using the existing probes (`__rsw.grindSpots/player/state`,
`__rsw.grind` getter, `__rsw.chalRun()` — `game.js:2419-2422,5353-5356`;
harness shape per `grindfix` §Proof bar):

1. **Counts first.** Dump `grindSpots.length` + every `{x,y,len}` at
   HEAD and after each slice. Assert after S1: total ≤18, ≥6 m spots
   ≤4, zero spots with `x,y` within 10 m of any `PHOTO_SPOTS` point
   (`photo_spots.js:3-114`, #10 spawn block excepted by the existing
   cluster) or on Turner Lindsey/US-72 records (road-name check
   against `roads.json` records). Fail = the cap is fiction.
2. **Traverse counts (the density claim).** Scripted aligned passes
   at v=3, 5.8, 8 m/s on one spot of each length (4/6/8 m): assert
   `chalRun.grind` delta ≈ 3.45 / 5.45 / 7.45 m (± one frame,
   `v·dt`), passes-to-50 m = 15 / 10 / 7, and periodic combo ticks
   per pass: 4 m → 0 at v≥2.9; 6 m → 1 at v≤4.5; 8 m → 1 at v=5.8,
   0 at v=8. Screenshot each length once at phone viewport — a long
   ledge must read as one prop, not a wall.
3. **Approach runs (teaching claim).** Fresh spawn, no input for
   2 s: A1 (and its minimap dot) inside the facing sight-line;
   scripted straight-ahead run at v=5 locks A1 without steering;
   A2 locks on the return leg; A3 locks only after a turn-around.
   Repeat with the player spawned facing the *other* legal heading
   if `findDowntown` bearing ever flips — layout must degrade to
   "3 props on the block", never to "props behind a wall".
4. **Lane run.** One timed 120 s scripted/manual run chaining
   spawn → B1 → C1 → D1: ≥3 distinct anchors hit (`state.spots`),
   50 m grind challenge completes within the run on the lane
   (today: ≥15 passes on 4 m spots), zero locks while Extras off
   (requires `grindfix` D1), zero prop/building/bench intersections
   in a top-down screenshot of each cluster.
5. **Negative checks.** Perpendicular and v=1.5 approaches never
   lock (pins `:6375-6384`); a bench-midpoint facade (34% roll hit,
   `:3655`) hosts no spot after S3; toggling Extras mid-lane voids
   the grind within one frame with no completion pay.

Cases 2 (4 m row) and 5 pin current-correct behaviour; the 6/8 m
rows, counts ceiling, and approach order in 3 are the acceptance
gate for S1–S3. Desktop/headless evidence is supporting only —
the phone viewport is the acceptance target (repo rule).
