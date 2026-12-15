# SWARM3 2026-12-14 — Procedural fallback town + GLB swap moment

Scope: `web/game.js` (+ `web/entrance.js` for the survival entrance), code-read at
HEAD `85415a4`. No browser run — this lane audits the fallback town's *own*
quality and the swap, not readiness honesty (see `SWARM3_20261214_loadflow.md`).

## Verdict: a real town, an abrupt handover, and two clocks that don't agree

The fallback is not a stub: `buildWorld()` builds a full-town procedural Rogersville
(DEM terrain, roads, water, ~1,500 classified buildings, trees, lights, signs,
storefronts) from `town.json` (`web/game.js:3338-3786`), and the game is playable
in it indefinitely if the Blender GLB never arrives (`web/game.js:2389-2391`).
But the handover is the roughest frame in the game: the GLB is added, a
synchronous instancing pass runs, then every procedural mesh is hidden in the
same callback with no fade, camera lock, or re-seating of the things that
deliberately survive the swap (`web/game.js:2350-2385`). Worse, building
*colliders* swap on a different schedule than building *visuals* — the rect
merge runs at build time (`web/game.js:6971`), the visual swap whenever the
41 MB GLB lands — so for a slow load the player can be inside procedural walls
that already collide (or don't) as Blender rects, and if the rect fetch loses
its 4 s race the OSM colliders stay under Blender visuals for the whole session.

## Glossary (≤6)

- **Fallback town** — the procedural town built by `buildWorld()` from
  `town.json`; shown before the Blender GLB arrives, and kept forever on GLB error.
- **Hide-set (`townMeshes`)** — scene children captured right after `buildWorld()`
  (`web/game.js:6964-6967`); everything in it is set `visible=false` at swap.
- **Swap pop-in** — the one-frame replacement of all hide-set meshes by the GLB map.
- **Rect merge** — `mergeBlenderCollision()` reconciling OSM footprints with
  Blender building rects for *collision only* (`web/game.js:2254-2325`).
- **Survivor props** — gameplay meshes excluded from the hide-set on purpose:
  skate `extrasMesh`, survival entrance, base/scavenge/swarm groups.
- **Drape** — procedural vertices offset by `groundHeight()` at build
  (`web/game.js:2451-2456`); nothing re-drapes on swap.

## Fallback-town inventory (file:line)

| Piece | What it is | Where |
|---|---|---|
| Terrain | DEM mesh over data bounds + 260 m pad, ~24 m grid capped 220×220 segs, grass texture repeat 9 m | `web/game.js:3340-3378` |
| Water | Closed polygons fan-triangulated at y 0.008, else 12 m ribbons | `web/game.js:3436-3456` |
| Roads | Ribbons (US-72 forced 17 m, `web/game.js:2734-2738`), centre dashes ≥9 m, downtown sidewalks 1.9 m both sides | `web/game.js:3458-3473` |
| Buildings | All `town.json` footprints: plinth + walls, window grid per facade, roofs (gable/hip/flat fan), storefront glass/awning/fascia + business board, benches (34%) and grind extras (16%) at street fronts | `web/game.js:3514-3688` |
| Building classification | Only ~87/1,518 buildings carry an OSM type; the rest inferred by area + road frontage (<55 m² garage, >120 m² on-strip retail, >900 m² civic, else house), then wall/roof/storey rules | `web/game.js:3531-3570` |
| Trim tiles | `TileSet` atlas paints (walls, roofs, windows) merged per tile into scene meshes | `web/game.js:3123-3146,3688-3689` |
| Vegetation | 3 procedural species (cypress/oak/dead tree, `web/game.js:2954-2980`) every 30 m on narrow roads, 34% skip, 11 m building guard; US-72 broadleaf row every 34 m at 1.5–2.2× scale | `web/game.js:3715-3724,3755-3775` |
| Street furniture | Lamp posts on wide roads (6.5 m), downtown street-name blades every 150 m (45% skip), benches — all in `props` paint, **no colliders** | `web/game.js:3725-3729,3734-3753,3777` |
| Signs | Canvas/PNG business boards + street signs via `addSigns()` group (in hide-set) | `web/game.js:3297-3316,3783` |
| Skate extras | Starter spot: up to 3 ledges/rail at ±11 m from spawn anchor, footprint-clearance checked; more at storefronts. Own mesh, HUD-switchable, **excluded from hide-set** | `web/game.js:3482-3505,3658-3668,3778-3779,6964` |
| Parked fleet | Web/Kenney cars + pads placed after cars load; hidden at swap (BLENDER carries its own parked cars), both completion orders guarded | `web/game.js:6985-6994,2336-2337,2384-2385` |
| Survival entrance | Town sign, quarantine barricade + burned car, BRIDGE OUT board at hardcoded west-limit coords; built in `initSurvival()`, excluded from hide-set, colliders pushed to `extraColliders` | `web/game.js:6858-6899`; `web/entrance.js:16-23,162-288` |
| Spawn (skate) | `findDowntown()`: wide-road point with most frontage buildings <18 m (Wheeler/Town Hall block); seeds spawn + storefront logic. Fallback: widest road nearest origin | `web/game.js:2826-2854,3429-3434,6675-6715` |
| Spawn (survival/title) | Entrance spawn (1500,−2405, heading 1.885) overrides `placePlayer()` for the title backdrop and survival start | `web/game.js:6973-6979,6679-6684`; `web/entrance.js:285` |
| Colliders (buildings) | OSM polygons → `town.buildings/buildingBB`; `pushOut()` circle-vs-polygon. Trees/lamps/signs/benches are **not** colliders | `web/game.js:3383-3393,3801-3830` |
| Colliders (swap) | `mergeBlenderCollision()` keeps/drops OSM footprints vs GLB rects (frontage-ghost + undrawn-parcel rules), appends all rects; runs once at build if rects arrived within 4 s, else never | `web/game.js:2254-2325,6954-6955,6971` |
| Colliders (entrance) | Only the 3 jersey barriers + burned car; sign posts, quarantine/bridge boards have none | `web/entrance.js:212,230`; `web/game.js:3835-3871,6898` |
| The swap | GLB traverse (static matrices, castShadow off), sync instancing pass, `scene.add`, then hide-set + parked fleet `visible=false`. No fade, no dispose, no re-drape | `web/game.js:2338-2391` |
| Determinism | Placement `rnd()` is a seeded LCG (seed 1) — same town every load, but any build-order change reshuffles all random placement | `web/game.js:2609-2613` |

Completeness positives worth keeping: whole-town extent (not a spawn vignette),
DEM-draped terrain/roads/water so hills and creek valleys read correctly,
downtown dressing radius 420 m around the anchor (`web/game.js:3433-3434`),
and the hide-set snapshot deliberately taken *before* `initSurvival()`/`initBase()`
so gameplay groups can never be hidden by accident (`web/game.js:6960-6967`).

## Top 5 first-impression / swap risks

1. **One-frame whole-town pop, mid-play, with a freeze in front of it.** The
   callback adds the map, runs instancing synchronously (`web/game.js:2372-2381`),
   then hides the hide-set (`:2383-2385`). No crossfade, no input/camera lock, no
   clock pause: if the player started a run, the town they memorized is replaced
   under them between two frames, shadows vanish (procedural `castShadow=true`
   at `:2473` vs GLB `castShadow=false` at `:2347`), and hidden meshes are never
   disposed, so both towns stay resident on a phone.
2. **Collider/visual desync — in both directions.** Rect merge happens at build
   (`:6971`) if `blender_buildings.json` beats the 4 s race (`:6954-6955`); the
   visual swap happens whenever the GLB lands (`:6995`). Slow load ⇒ Blender
   colliders under procedural walls: invisible walls where rects sit on
   procedural grass, walk-through procedural buildings whose OSM footprint was
   dropped. Rects late ⇒ `null`, merge never runs, OSM colliders persist under
   Blender visuals all session. `findDowntown` already previews the merged set
   for spawn seeding (`:3403-3419`), so the data path exists — it just isn't
   tied to the visual swap.
3. **Survivor props are draped once, to the pre-swap sampler, at hardcoded spots.**
   Entrance pieces sit at fixed map coords (`web/entrance.js:19-22,198`) with
   only 0.12 m ground skirts (`web/entrance.js:273-276`); skate extras likewise.
   Nothing in the swap callback (`web/game.js:2341-2385`) re-seats them, the
   player samples DEM/ground-bin heights rather than the baked Blender terrain,
   and the title backdrop is parked at this exact spot (`web/game.js:6974-6979`)
   — so float/sink or a barricade gap that no longer matches the Blender
   carriageway is the *first* thing the swap shows. If the GLB fails, the same
   class applies permanently when the ground-bin sampler arrives after draping.
4. **Pass-through dressing at the spawn the player opens on.** Trees, lamp
   posts, street signs and benches are drawn within metres of the downtown
   spawn (`web/game.js:3715-3729,3747-3751`) but no collider system knows about
   them — `pushOut` tests buildings only (`:3801-3830`), `pushOutExtra` only
   entrance barriers/car (`web/entrance.js:212,230`). Riding through a lamp post
   in the first 10 seconds teaches "the fallback is fake" before the real town
   even arrives; the entrance sign posts have the same hole.
5. **Heuristic buildings read generic where the eye lands first.** Downtown
   storefronts are classified by area/frontage, walled by cycling arrays
   (`web/game.js:3534-3540,3562-3567`), roofed by rule (`:3552-3556`), windowed
   by a uniform grid (`:3607-3619`) — fine at distance, flat and repetitive at
   spawn frontage distance, and the silhouette jump to the Blender masses at
   swap is largest exactly there. Tree placement is also purely periodic
   (30 m/34 m cadence, alternating sides, `:3713,3770`), so the opening view
   can look planted rather than grown.

## Slices

**S (small):**
- Tie rect merge to the visual swap: move/defer `mergeBlenderCollision()` into
  the GLB success callback (before hiding), and add a late-merge when
  `blenderRectsP` resolves after the 4 s timeout if the GLB hasn't swapped yet.
  Kills risk 2's long desync window with a move, not new machinery (spawn
  seeding already uses the merged preview at `web/game.js:3403-3419`).
- Brief swap cover: fade a full-screen overlay (or hold the last frame) across
  the hide-set flip and skip the flip entirely while `state.mode==='play'` —
  defer to title/paused, clock paused. Turns the pop into a deliberate cut.
- Re-seat survivor props on swap: after `scene.add(map)`, offset the entrance
  group and `extrasMesh` Y by (Blender terrain height − sampler height) sampled
  at their anchors; entrance children are absolute-positioned, so a single
  group `position.y` delta suffices.
- Add the missing cheap colliders: entrance sign posts/boards and lamp/tree
  positions within ~120 m of spawn into `extraColliders` (boxes already exist
  as `boxCollider` in `web/entrance.js`).

**M (medium):**
- Dispose hide-set geometries/materials after the first post-swap render
  (keep until then for a one-frame rollback), and log `townMeshes` count /
  `collisionDropped` into the swap status line for capture comparison.
- Single height authority: install the ground-bin sampler *before* `buildWorld`
  drapes (await or force DEM until swap), so fallback meshes, player and
  survivor props can never disagree; re-drape via the S-slice offset on swap.
- Spawn-view dressing pass: guarantee lamp/tree/sign colliders and a clear
  sight-line along the downtown heading (`findDowntown` h) in the first 60 m;
  validate with the proof-bar captures below.

**L (large):**
- Chunked/progressive Blender streaming (near-spawn chunk first) so replacement
  happens per-chunk at distance instead of whole-town in one frame — also fixes
  the freeze; root constraint is the single 41 MB GLB (`web/game.js:2341`).
- Per-building crossfade: keep procedural masses as swap LODs and fade them out
  per footprint as their GLB counterpart streams in — needs chunking first.

## Proof bar (slow-load capture, before calling any fix done)

Real phone Safari (390×844) with cache disabled; desktop throttling is
supporting evidence only. Instrument: delay `assets/imported/rogersville_blender.glb`
by 20–30 s (throttle or route delay), keep `town.json`/`blender_buildings.json` fast.

1. **Opening frame (×2 modes).** Screenshot the title backdrop (survival
   entrance) and the first skate spawn. Pass: sign/barricade/car feet contact
   the ground (no float/sink), starter grind spot visible and reachable, no
   lamp/tree inside the first sight-line without a collider.
2. **Fallback honesty shots.** Ride into the nearest tree, lamp post and bench
   near spawn; ride into one downtown building. Pass: solid props stop the
   player; the building wall matches its collider edge in a still frame.
3. **Collider-timing shot.** With rects fast and GLB delayed, press against a
   procedural building whose footprint the rect merge drops (pick one from
   `window.__rsw.collisionDropped`). Pass after fix: either it still collides
   (merge deferred to swap) or the drop is visibly impossible to reach —
   record pre/post-swap behaviour at the same probe position.
4. **Swap clip.** Screen-record ±3 s around GLB arrival at spawn, player moving.
   Pass: no one-frame whole-town pop (fade/cut covered), run clock does not
   jump, FPS dip from instancing is during cover, and the entrance/extras sit
   on the Blender road with skirt contact in the post-swap still.
5. **Late-rects variant.** Delay `blender_buildings.json` past 4 s, GLB fast.
   Pass: post-swap wall test at the same building collides as Blender rects
   (late merge) — no permanent OSM colliders under Blender visuals.
6. **GLB-blocked variant.** Block the GLB entirely. Pass: fallback town stays
   playable at the same viewpoints, sampler-vs-drape float test at spawn passes
   (player z equals visible ground), and a visible notice says the detailed
   map fell back.
7. **Memory check.** After swap, `window.__rsw.townMeshes.every(m=>!m.visible)`
   and renderer info shows hide-set geometries released (if M-slice dispose
   lands); no FPS regression vs pre-swap in the same spot after 10 s.

Skipped/not checked: no live slow-load run performed (code audit only, per
brief); actual Blender-vs-procedural footprint deltas at the entrance anchor
and the size of the sampler/terrain height gap were reasoned from code, not
measured; traffic/pedestrian behaviour over the swapped roads was out of this
lane. Risk: deferring the rect merge to swap changes spawn-area collision
during the (now longer) fallback window — re-shoot proof steps 2–3 after it.
