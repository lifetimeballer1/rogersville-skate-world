# Coordination

Base: feat/rogersville-skate-world (head b8e1b6a, PR #7+#12 merged; owner base moved ahead to 097440f while this slice ran, and this branch is rebased onto it)
Merged: PR #3 sink/stuck, PR #4 HUD, PR #6 invisible walls, PR #7 collider slide/first loot
Open: PR #5 ground authority REBASED onto e9ae1ac (Muse; web/game.js, web/ground_authority.js, web/ground_authority_test.html, COORDINATION.md (layout audit superseded by PR #12)) — ready for user merge; hazard slice B rebases after this
Model agent current: base house model, assets/, lot (2196,-2446) — do not touch
Muse current: PR #5 rebase (layout-ground-authority); loop slices hazard/map/sound/layout in own branches, rebase after PR #5
Files this slice: web/game.js, web/ground_authority.js, web/ground_authority_test.html, COORDINATION.md (layout audit superseded by PR #12)
House lot (2196,-2446): model agent only until house PR merges
Shared-file lock: PR #5 has web/game.js until user merges it; other Muse slices rebase onto it after

## Model agent batch 3
- Spec writer (branch `specs/model-specs`, own PR): `models/specs/*.md` + `models/specs/QUEUE.md` — 38 build-ready specs (base pieces, vehicles, weapons/tools, hollow, player, night raid raiders/props); only `models/specs/` and this line touched, no Blender, `web/`, `tools/` or town data.
- Main branch: `model/batch-3-buildings`; PR #19 was merged by the owner at `5c147b1` (head `d06c97e`).
- Follow-up branch: `model/batch-3-audit-fixes`, off `feat/rogersville-skate-world` at `097440f`.
- Follow-up PR: carries the post-audit README/COORDINATION corrections, reframed batch 3 captures,
  high-school close-up and palette-compressed screenshots. Do not merge; owner merges.
- Follow-up files touched: `COORDINATION.md`, `models/README.md`, `models/screenshots/*.png`
  (all 31 captures palette-compressed; `high-school-close-390x844.png` added; commercial, pinewood
  and high-school reframed).
- Main PR files touched (already in base): `COORDINATION.md`, `models/README.md`, `models/manifest.json`,
  the six batch 3 GLBs, `models/sunshine-car-wash/skip-list.md` (deleted), and `models/screenshots/*.png`.
- Files touched: `COORDINATION.md`, `models/README.md`, `models/manifest.json`,
  `models/high-school/high-school.glb`, `models/apartment-block/apartment-block.glb`,
  `models/commercial-storefront/commercial-storefront.glb`,
  `models/pinewood-outlet/pinewood-outlet.glb`, `models/self-storage/self-storage.glb`,
  `models/police-cruiser/police-cruiser.glb`,
  `models/sunshine-car-wash/skip-list.md` (deleted in the maintenance commit),
  and `models/screenshots/*.png` (batch 1-2 retakes plus batch 3 noon, dawn and night).
- Not touched: `web/`, `tools/`, `index.html`, `data/game/building_overrides.json`, town placement data,
  `layout-ground-authority`.
- Shared model tooling lives outside this repo in the model workspace (`models/_lib/`):
  `building_specs.py`, `vehicle_specs.py`, `style_building.py`, `style_vehicle.py`,
  `verify_game_glb.py`, `test_building_part_accounting.py`.
- Batch 3 verifier: all six GLBs PASS (`verify_game_glb.py`); styled-vehicle checks added for
  `police-cruiser`; negative part-accounting test passes. The style/verifier tooling lives in the
  model workspace `models/_lib/` (outside this repo).
- Muse follow-up: `data/game/building_overrides.json` still has self-storage footprint `[56, 30]`
  while the visible rows are 41.3 x 21.1 m; model agent did not edit town placement data.
- Self-storage: all 30 door node names kept. No self-storage door-opening/blocking code exists in the
  repo at this base, so the game closes 0 of 30. The source paints 9 doors differently
  (`A_02`, `A_05`, `A_07`, `A_09`, `A_12`, `B_01`, `B_04`, `B_08`, `B_11`), but that is paint only.
- `police-cruiser`: 8 draws (paint, ink, glass, taillight, four wheel meshes) because the game needs
  four spinning wheel nodes and separate glass/taillight materials; differs from the static-building
  3-draw gate and needs owner/audit acceptance.
- Not verified: live Pages deploy was not checked, phone ride spawn-to-base on batch 3,
  collision/invisible walls, sinking/floating under the player, touch-target sizes. Night captures use
  the Night sky/lighting preset with exposure lifted to 2.2 for review (game Night exposure is 0.86).

## Current job: boarded base house on Lee Street

- Branch: `feat/base-house-lee-st` (started at `e9ae1ac`, rebased onto `097440f`; PR opens against `feat/rogersville-skate-world`; never pushed directly, never self-merged).
- Owner: game code lane for the Lee Street base house. `web/game.js` and `index.html` — `web/game.js` **is** touched (imports, house init/save/load, colliders, undo, barricades, raid/weather/comfort, guided options, probes, lot tree cleanup); `index.html` is **not** touched.
- Model agent (Blender, owner PC): `models/base-house/base-house.glb`, `assets/`, and the Lee Street lot `(2196,-2446)` until this PR merges. The game uses a stand-in mesh with the same footprint/node names until the GLB lands; `useModelTemplate()` swaps it in and keeps authored collision/openings/anchors.
- Muse: `web/` + `tools/` outside this slice's files. Town layout outside the Lee Street lot is untouched; no other buildings, props, trees or placement tables were changed.
- QA agent: `docs/qa-log.md` only.

### Exact files touched in this job

- `web/game.js` — shared: base house creation, `validateExtra` wrapper, house colliders, undo stack/full base-phase refund, barricade/repair/door actions, raid targets, weather wear, comfort board buff, Dusk Interest scaling, guided start options/road router, probes. Lee Street lot only: procedural roadside tree guard and removal of 17 Blender-map tree meshes (trunk world position inside the lot, before instancing); all other trees/props/buildings untouched.
- `web/base_house_site.js` — new: stand-in house + GLB swap hook, exact collision rects, barricade tiers/HP/costs, anchors, placement validation, terrain reseating, serialization.
- `web/road_route.js` — new: road-first router for the guided "start your base" arrow.
- `web/base_build.js` — house opening row (3 buttons >= 44 px), undo button, drag-paint, anchor snapping, house actions.
- `web/guided_start.js` — Lee Street house objective text/target, road-route waypoint arrow, barricaded-opening completion.
- `web/base.js` — 64-piece cap, `board_rack` piece builder/HP.
- `web/base_tiers.js` — unchanged (uses existing `totalInvested` for base-phase refund).
- `web/survival_save.js` — 64-piece normalize cap, default site `lee-st-house`.
- `web/model_pack.js` — `MODEL_IDS.baseHouse = 'base-house'` and item model preload.
- `web/ids.js` — added site id `lee-st-house`.
- `data/game/base_sites.json` — added `lee-st-house` site first (16x16 m, centre `[2196,-2446]`).
- `data/game/base_pieces.json` — added buildable `board_rack` piece for the carport anchor.
- `COORDINATION.md` — this file.

### Shared-file lock

`web/game.js` is touched by this branch in the base/survival regions listed above. `web/survival_hud_test.html` is untouched and stays passing.

## Placement consumer (lane slice B, branch placement-consumer)

- Base: feat/rogersville-skate-world at a3ed61d (PR #25, then #21 hooks,
  #20, #11 merged while this slice ran; rebased onto it). Only hooks-file
  change: driveway detail.road_end in tools/placement_hooks.py.
- New: tools/build_placement_data.py generates data/game/placement.json
  from the 1589 hooks (scene metres via geo.utm_to_scene): 184 street
  signs, 196 parked cars (1 excluded within 30 m of base lot 2196,-2446),
  374 driveway aprons (connected only; road_to_road/stubs/orphans none).
- New: web/placement_consumer.js renders it instanced (6 meshes), seats
  and reseats via groundAuthority, car colliders = visible body footprint
  and exist only while visible (hidden with Blender map). web/game.js
  wiring only: import, non-blocking fetch, hide site, town-mesh exclusion.
- Tests: tools/test_build_placement_data.py, tools/test_placement_consumer.mjs,
  web/placement_consumer_test.html. No assets, no data/world edits.

Muse urgent: highway-crash-rebase (web/game.js, web/visual_atmosphere.js, tools/test_highway_crash.py) — far plane 6000->950, sky radii inside it, frame loop survives errors; recreated onto a3ed61d (supersedes PR #22)

## Base house slice 2: gaps A-E

- Branch: `feat/base-house-gaps`, rebased onto `feat/rogersville-skate-world` at `a4cc444` (includes PR #25, #30 sound/weather and later merges).
- PR opens against `feat/rogersville-skate-world`; never pushed directly, never self-merged.
- Town layout and placement data untouched; `models/` untouched. Owner HUD redesign, `isConcaveGhost`, `contactWas` and the `groundHeight` wrapper intact. `web/survival_hud_test.html` untouched.

### Exact files touched in this slice

- `index.html` — phone and short-landscape button heights at least 44 px; credit link hit area 44 px.
- `web/guided_start.js` — guide help button 44 x 44 px; HUD box height stays 46 px.
- `web/base_house_site.js` — barricade upgrade next tier text/cost; expected GLB node names and drift rejection; house raid pseudo-pieces, approach points and path obstacles.
- `web/night_raid.js` — four-side pathing around obstacles, gate/door pass rules, fallback targets and window barriers.
- `web/siege.js` — window barrier type and raid hit damage curve (night 10 finale).
- `web/game.js` — raid bridge for house openings, model swap source update, guide route probes, route through entrance gap, camera/ground probes.
- `web/road_route.js` — final off-road next waypoint fix.
- `tests/js/base_house_barricade_test.mjs` — new barricade upgrade test.
- `tests/js/base_house_raid_test.mjs` — new four-side/fence/balance raid test.
- `tests/js/base_house_glb_swap_test.mjs` — new GLB swap and node drift test.
- `tests/test_base_house_gaps.py` — new pytest wrapper and GLB node-name check.
- `COORDINATION.md` — this entry.
