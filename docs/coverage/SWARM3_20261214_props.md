# SWARM3 20261214 — Street props as gameplay

Sources read 2026-12-14 via junction (prompt-named game HEAD `85415a4`;
junction HEAD at write time `80d325f`; `git diff 85415a4..HEAD` over every
cited file below is empty): `data/world/dressing.json` (counted, not dumped),
`tools/extract_blender_buildings.py`, `src/rogersville_world/blender_scene.py`
(dressing pass + mailbox/pole/parked builders), `web/game.js` (parked fleet
`:1518-1617`, prop builders `:2952-3007`, placement `:3338-3786`, collision
`:3801-3871`, hit response `:6335-6413`, map-mode hide `:2383-85,6964-89`),
`web/entrance.js:153-229`, `web/blender_buildings.json` (keys counted).
Cloud/light only; no browser, no code changed.

## Verdict

**FAIL as a gameplay surface; PASS as visual dressing — and the pass-through
is contractual, not accidental.** Every street prop is pass-through in every
collision lane today, by two explicit bans: the Blender dressing output is
"Visual only — never collision (name-excluded by the extractor)"
(`blender_scene.py:893-894,1525-27`), and the web collision extractor's
`EXCLUDE_RE` bans `tree|pole|fence|sign|dressing|…` outright
(`extract_blender_buildings.py:51-55`) behind a 2.2 m height gate (`:57`);
the emitted `web/blender_buildings.json` has exactly one key, `rects`
(2,439 building polygons, no prop key). The only collided props in the game
are the entrance set pieces (barricades + burned car, `entrance.js:212`,
wired at `game.js:6898`), and the only interactive props are the invented
skate extras (rails/ledges in `grindSpots`). Should they collide / grind /
cover / hazard? **Collide: yes, cheaply, for cars, trunks, poles, fences.
Grind: only where a spot is registered (rails, ledges, plausibly benches) —
never by texture. Cover: not yet — that is a swarm-lane decision, not a
player-lane one. Hazard: only after the slide-aware hit response lands,
otherwise every new collider is a bail machine** (§Top 5, risk 2).

## Glossary (6)

- **Prop lane** — the collision list a prop is registered in; today only `extraColliders` exists for non-buildings, and only the player tests it.
- **Pass-through** — a visible mesh with no collider in any lane; the current state of every street prop.
- **Cheap collider** — a trunk circle, pole square, or car OBB derived from placement numbers already computed, with no new geometry.
- **Grind spot** — a registered `{x,y,ang,dx,dy,len,lift}` record in `grindSpots` (`game.js:2423-25`); unregistered props can never be ground.
- **Cover** — a prop that blocks the night swarm's movement/line to the player; requires the swarm lane, which today tests buildings only.
- **Hazard-by-accident** — a prop that bails the player purely because the shared hit response halves speed and bails over 4.2 m/s (`game.js:6344-47`).

## Collision lanes today (the yardstick for every row below)

| Lane | Tests | Props included |
|---|---|---|
| Player (skate/bike/car, 3 sample circles) | `pushOut` buildings `:6337`, then `pushOutExtra` `:6352` | entrance barricades/burned car only (`extraColliders`, `:2408,6898`) |
| Night swarm (Hollow) | `pushOut` only (`:6764` spawn, `:6809` chase) | none — not even `extraColliders` |
| Traffic cars | road graph + oriented-box snap vs player (`:1634-`, `:1873-82` per collisionfeel audit) | none; parked cars are not graph obstacles |
| Camera | building AABB clamp | none |

## Prop inventory by type

| Type | Where it lives (counts) | Collision / interaction today |
|---|---|---|
| **Parked cars** | Blender GLB fleet is the shipped path (`:2336-37` "the Blender map carries its own parked cars"; downtown-lot fleet `blender_scene.py:7465-91`). Web fallback: `svCars()` **45** cars (8 Turner Lindsey + 26 US-72 stall rows + 11 singles, `:1518-58`), Kenney GLBs in 6 models (`CAR_LEN` 4.5–5.9 m, `:1511-15`), placed with heading + a 5.4×2.7 m stall pad (`placeCars`, `:1588-1617`). Hidden when the GLB map loads (`:2384-85,6987-89`). | **Pass-through all lanes.** No OBB anywhere; driving/skating through a parked car is fully visible (collisionfeel risk 4). Exception that proves the pattern: the entrance burned car has a real box collider (`entrance.js:215-29`). Not grindable (no spot, no roof logic); not cover (swarm ignores it). |
| **Utility + street-light poles** | Blender: stage-literal pole lines (Turner Lindsey `:4047-73` returns `utility_poles` count; US-72 `:7221`, Wheeler `:7858`, Lee `:10803`, Comer `:17401`, downtown interior `:9974,10229`). Web fallback: `streetLight()` every 30 m on roads ≥9 m wide, offset `width/2+1.5` (`:3725-29`), builder `:2983-88` (0.26 m base box, arm at 6.5 m). | **Pass-through all lanes.** `pole` is name-banned in the extractor (`EXCLUDE_RE:53`). No hazard, no grind. Placement guard keeps them off the carriageway centre but the arm/base sit at the road edge where cars run. |
| **Trees (oak / cypress / dead)** | Blender: CC0 templates instanced town-wide (heavy signature ≥300 uses, 100 m cells, `:2327-32`); GLB node names are template/merged, so no honest per-instance census from names alone. Web fallback: every 30 m on roads <12 m wide, offset `width/2+4.2+rnd·6`, `clearOfBuildings(…,11)` (`:3715-24`), plus the US-72 frontage row at offset 12 m / guard 9 m (`:3755-76`). Trunk visual radius 0.11–0.14·s (`:2956,2966,2973`). | **Pass-through all lanes.** Trunk, canopy, `Dressing_Details` all excluded (`tree|trunk|canopy`, extractor `:52-53`). Guards (>11 m from buildings, >4 m off centreline) hide most of it over lawns — off-road driving through trunks is still routine. No cover semantics. |
| **Fences** | **Records exist for exactly 4**: `data/world/dressing.json` = 978 driveways + 4 fences (all OSM; fences `measured`, median length 92.7 m, max 298.8 m). Blender builds them post-and-rail (0.16 m posts @ ≤4 m, rails at 0.55/1.0 m) into `Dressing_Details` (`blender_scene.py:1579-1603`). Many additional stage-literal fences in `blender_scene.py` (31 `fence` tokens) are GLB-only. Web fallback builds **no fences at all** (no fence builder in `buildWorld`). | **Pass-through all lanes, by contract** ("below its 2.2 m height gate", `:1526-27`; `fence` in `EXCLUDE_RE:53`). ⚠ Name collision: survival **base** fences are a different system entirely — player-built pieces appended to `town.buildings` (`game.js:4541-42`) that *do* collide and take raid damage (`RAID_DMG.fence`, `:4709`). Street fences share the word, nothing else. |
| **Mailboxes** | **Blender only.** 4 `_mailbox` defs, ~26 calls (`blender_scene.py:4601,4886,5416,5799` et seq.); typical build: 0.12 m post ×1.05 m + 0.58×0.28×0.30 m box at 1.0 m (`:5419-22`). Downtown stage counts them (`_dt_counts:9974,10160`). Web fallback: **no mailbox builder exists** — the word appears once, in a comment claiming props hide "without hiding benches, lights or mailboxes" (`game.js:3480`). | **Absent in fallback, pass-through in GLB mode.** The 0.58 m box sits at road/drive mouths — exactly where a skater lines up a driveway. No collider, no knock-over, no interaction. |
| **Benches** | Web fallback: `benchProp()` (1.8×0.5 m seat at 0.41 m + back, `:2990-94`) at 34% of downtown/retail frontages, 2.3 m off the facade (`:3654-57`). Blender: a handful of `Prop_Bench_*` nodes in the GLB. | **Pass-through; not grindable** (never pushed to `grindSpots`, unlike its neighbour rail/ledge at the same site, `:3661-67`). Seat height 0.41–0.45 m is within 2 cm of the registered ledge lift 0.47 — the cheapest grind candidate in the game. |
| **Signs (blades, stop, fascia)** | Web: downtown street blades on 0.06 m poles every ~150 m (`:3734-53`, 7 textures `:2605-07`), fascia boards on buildings (`:3646-52`). Blender: stop signs per stage (e.g. `:10712` return dict). | **Pass-through all lanes** (`sign` banned, extractor `:53`). Blade poles at `width/2+1.2` are the closest-to-traffic props in the fallback. Fascia boards are on walls (building rects already cover the wall plane). |
| **Hydrants, trash cans** | Blender downtown dressing only, counted in `_dt_counts` (`blender_scene.py:9974,10168-99,10700-01`). **No web builder** (zero matches in `game.js`). | **Absent in fallback, pass-through in GLB mode.** Small (≲0.8 m), curb-side — classic cheap-square-collider candidates, but GLB-extraction-bound (see slice M). |
| **Driveways / dressing ribbons** | The other 978 dressing records (963 derived `estimated`, 15 tagged; median length 21.4 m), built as gravel ribbons in `Dressing_Details` under a 150k-tri cap (`blender_scene.py:891-99,1561-77`). | **Ground-level, correctly non-colliding** — but also gameplay-neutral: no surface/speed difference vs lawn is recorded anywhere in `game.js` (ground is DEM-only, `:2420`). A *surface* opportunity (gravel drag), not a collider one. |
| **Rails & ledges (the extras)** | Invented gameplay props, separate toggleable mesh (`:3481,3778-79,4053-55`): 3 starter spots at spawn + 16% of downtown/retail frontages, all 4.0 m, lift 0.47 (`:3485-3504,3658-68`). `extrasMesh` is deliberately excluded from the Blender-map hide set (`:6964`), so these stay grindable over the GLB. Blender GLB also contains `Prop_Handrail_*` visual nodes — **not registered** as spots. | **The only interactive props in the game.** Grind trigger: skate only, grounded, `v>2`, `|across|≤0.9`, `|along|≤len/2−0.3` (`:6364-83`); pays `10+20·t`, combo after 0.6 s (`:6384-6410`). Everything else in this table lacks the one registration line these get. |

## Top 5 risks / opportunities (evidence-backed)

1. **Risk — the shipped path ignores fallback fixes.** Default play is the
   Blender GLB (`:2334-37`); on load it hides the procedural town *and* the
   web parked fleet (`:2383-85`, re-asserted `:6987-89`). A prop-collider
   slice written only into `buildWorld`/`placeCars` would fix the fallback
   the player never sees, while the GLB's own cars/poles/trees stay ghosts.
   The single leverage point is the extractor: `EXCLUDE_RE` + `HEIGHT_MIN`
   (`extract_blender_buildings.py:51-57`) is *why* props have no rects, and
   a sibling prop file from that same pass is the only fix that reaches the
   shipped map. (Opportunity inside the risk: `extrasMesh` already survives
   the hide set at `:6964` — precedent for gameplay geometry over the GLB.)
2. **Risk — bail coupling makes every new collider a hazard.** Any contact
   halves speed per frame and bails over 4.2 m/s while not grinding
   (`:6344-47`), and the extra-collider block reuses the same `hitAny`
   flag, double-penalising (`:6350-62`; collisionfeel risk 2). Trunks and
   poles are *thin and numerous*: at skate/car speed each placement-site
   collider added today becomes a random bail, and a 0.06–0.3 m pole square
   can tunnel at the 0.05 s dt cap anyway (collisionfeel frame-step audit).
   Sequencing constraint: slide-aware (normal-component) hit response
   first, or props ship as punishment, not obstacles.
3. **Risk — perf of the naive lane.** `pushOutExtra` recomputes each
   collider's bbox on every call and scans linearly (`:3835-48`), invoked
   per player sample (3/frame). Buildings already pay an unindexed
   `pushOut` (`:3803`). Fallback trees/poles number in the hundreds-to-low-
   thousands (every-30 m placement, `:3705`); GLB trees are a heavy
   signature (`≥300` uses, `:2328`). Without cached bboxes or the existing
   placement `Grid` (`:2616-36`, currently placement-only), prop colliders
   tax the exact frame budget the governor is already defending.
4. **Risk — the premise "from dressing data" is false for point props.**
   `dressing.json` holds driveways + 4 fences and nothing else; the builder
   says so plainly: "No point props (zero source records)"
   (`blender_scene.py:892-893`). Poles, trees, mailboxes, parked cars are
   stage-literal coordinates inside a 19k-line `blender_scene.py` and the
   merged GLB — not records with `src`/`conf`. Copying those literals into
   a web collider list would fork the map data against the repo's
   data-first rule (AGENTS.md: hand fixes belong in `overrides.json`).
   Honest sources for slice M are the GLB itself (extractor) and the 4
   fence polylines that *are* records.
5. **Opportunity — placement already computes everything a cheap collider
   needs, and cover is one lane-decision away.** Every fallback prop site
   has exact `x,y,ang,s` in hand (`:3656,3717-24,3727,3745-47`), `svCars()`
   has `x,y,heading,model→CAR_LEN` (`:1591-1611`), and the
   register-at-build pattern is proven twice over (`grindSpots.push`
   `:3497,3663`; entrance `boxCollider` `entrance.js:153-60,212`). The
   inverse is the trap: player-only prop colliders + swarm buildings-only
   (`:6764,6809`) means the player is blocked by a car the Hollow walks
   through — cover inverted into a trap. Per-type lane intent (player-only
   vs swarm-blocking vs neither) must be decided *before* slice S ships,
   or survival inherits an exploit-shaped bug.

## Recommended slices (cheap colliders first; owner picks)

- **S — fallback cheap colliders at existing placement sites (no Blender
  rebuild).** Where the numbers already exist, push boundary polygons into
  `extraColliders` with cached bboxes (extend the `entrance.js` pattern):
  trunk octagons `r = max(0.18, 0.15·s)` at `:3719-24` + US-72 row `:3774`
  (canopy explicitly pass-through); street-light base squares 0.3 m at
  `:3727`; blade-pole squares 0.16 m at `:3747`; bench OBBs 1.8×0.5 at
  `:3656`; parked-car OBBs `CAR_LEN × 1.9` from heading in `placeCars`
  (`:1607-08` — **not** the 5.4×2.7 stall pad paint, `:1611`, which is
  stall marking, not bodywork). Lane: player only, documented. Explicit
  non-goals: mailboxes/hydrants/trash (absent in fallback — nothing to
  collide), fences (absent in fallback), swarm/traffic/camera lanes
  unchanged. **Prerequisite:** the slide-aware hit response + `hitAny`
  reset (collisionfeel slice S) — ship S without it and every trunk is a
  bail magnet (risk 2). Also add the `Grid`/cached-bbox guard (risk 3)
  in the same slice; it is ~20 lines against `pushOutExtra`'s current form.
- **M — extractor v2: sibling `prop_colliders.json` for the GLB map.**
  Extend `extract_blender_buildings.py`'s connected-component pass
  (`:10-16`) with a second output keyed by type: parked-car OBBs (hull
  PCA orientation, archetype fleet `blender_scene.py:7465-91`), trunk
  circles (lowest component centroid + radius from template scale),
  pole squares (component-split the merged `LotUS72_Poles`-style nodes),
  and fence segment rects built **from the 4 `dressing.json` polylines**
  (records exist; segment at the builder's own ≤4 m post spacing,
  `blender_scene.py:1584`). Load into the same `extraColliders` lane via
  the proven `extrasMesh` hide-set exemption pattern (`game.js:6964`).
  This is the only slice that fixes the shipped map (risk 1); S is its
  fallback-mode mirror, and both must land or be explicitly scoped apart.
- **L — prop semantics: grind, cover, hazards (decide lanes per type).**
  (a) *Grind:* register benches (seat 0.41–0.45 m ≈ ledge lift 0.47,
  `:2992,3500`) and GLB `Prop_Handrail_*` nodes as `grindSpots` from the
  M-pass; car roofs/hoods stay air/manual surface, not grind spots.
  (b) *Cover:* add a swarm prop lane (cars + fences block Hollow movement
  via the same `pushOutExtra` test at `:6809`; trees/poles do not) — this
  converts slice-S/M colliders from trap-risk into survival cover, and
  must be playtested at night-spawn counts before it is called done.
  (c) *Hazards:* with slide-aware response in place, pole/car impacts
  scale by normal velocity (graze = scrape, head-on = bail); mailboxes
  and hydrants (0.58×0.28 m box, `blender_scene.py:5421`) become
  knock-over points props only if a destructible registry is wanted —
  otherwise they are plain cheap squares and stay unglamorous on purpose.

## Proof bar

- **Drive-through regression (the headline bug):** scripted straight lines
  at dt = 1/60 and 1/20 (the 0.05 cap) through one fallback `svCars` car,
  one GLB parked car, one trunk, one pole, one bench, one dressing-fence
  segment — skate 8 m/s and car 22 m/s, head-on and 45°. Pass: stops or
  slides per the *decided* lane table, zero clean tunnelling, residual
  penetration ≤2 cm, bail only where normal impact speed exceeds the
  agreed threshold (post-slide-response numbers, before/after table).
- **Lane separation proof:** with the GLB map loaded (fallback fleet
  hidden, `:6987-89`), prop collider count >0 and the GLB car line still
  blocks — catches an S-only ship masquerading as fixed. Swarm actor
  driven at a car/fence: passes through pre-L, blocks post-L, per the
  recorded decision — either way measured, not assumed.
- **Grind regression:** existing starter/frontage spots still grind
  (`:6364-83` trigger unchanged); bench/handriail spots (post-L) grind at
  seat lift with no floor-clip; non-skate vehicles never enter grind.
- **Perf:** collider counts + `pushOutExtra` ms/frame at spawn and
  downtown, Grid/cached-bbox vs current linear scan; phone
  390×844 spot-check with zero console errors, FPS governor not stepping
  down sooner than baseline on the same route.
- **Data honesty:** every collider traces to a placement site (S), a GLB
  component (M), or a `dressing.json` record (fences) — no hand-copied
  coordinate lists; `blender_buildings.json` building rects unchanged
  (2,439, keys still `rects`-only unless the sibling file is versioned).
