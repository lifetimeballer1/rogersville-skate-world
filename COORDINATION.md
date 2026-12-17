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
- Spec fix wave (branch `specs/model-specs-fix-wave`, off `f8151dd`, own PR): rewrites all 38 `models/specs/*.md` to the fixed contract template (class-table ink, hull manifest, consistent bounds/collision/done-when, real budgets, waivers), adds `tools/check_model_spec.py` and `tests/test_model_specs.py` (38/38 pass), updates `models/specs/QUEUE.md` and this line; no Blender, `web/`, `data/` or town data; buildings wave follows as a second PR.
- Buildings spec wave (branch `specs/model-specs-buildings`, off `12a4f26`, own PR): adds 7 building specs (`town-hall`, `country-church`, `redrock-fuel`, `survivor-camp`, `base-house`, `farmhouse`, `lakeside-cabin`) on the fixed template (class ink 0.030 m, hull manifest per part, header = part table = collision = done-when, paint 2,516–5,620 tris, 2 draws, 1024 atlas) and lists them in `models/specs/QUEUE.md`; `tools/check_model_spec.py` and pytest pass 45/45; only `models/specs/` and this line touched; no Blender, `web/`, `data/` or town data.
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

## Model id and slot wiring (branch feat/model-slot-wiring)

- Branch: `feat/model-slot-wiring`, started from `feat/rogersville-skate-world` at `984a90c`.
- PR opens against `feat/rogersville-skate-world`; never pushed to the base branch, never self-merged.
- Real base house check on `984a90c`: `models/base-house/base-house.glb` is present, so the GLB
  node-name test runs (no skip) and passes; the live game swaps the house in through
  `useModelTemplate` (`baseHouse` = `new:base-house`, all 15 node names found, stand-in hidden,
  colliders equal the authored rects).
- `MODEL_IDS` now lists every new spec id: `base.beacon`, `base.board_rack`, `base.barricade`,
  `weapons.*` (7), `tools.*` (5), `raiders.night/nightB/nightC`, `nightProps.*` (7) and
  `items.skateboard`. All preload softly in `game.js`; missing files keep the old asset.
- Tier variants (`base-barricade-t2/-t3`) load through `loadTier/peekTier`; the base piece
  `barricade` picks its tier model and falls back to tier 1 or the old builder.
- New buildable pieces: `beacon` and `barricade` in `data/game/base_pieces.json`, `web/base.js`
  builders, `web/base_build.js` tile art, and siege/night-raid barrier lists.
- Lee Street house: `useBoardRackTemplate()` and `useBarricadeTemplate()` swap the stand-in board
  rack and opening barricade tiers to `base-board-rack` / `base-barricade` when present; colliders,
  anchors and opening state stay authored. Night raid actors use `raider-night` / `-b` / `-c` GLBs
  when present and keep the placeholder figure as fallback.
- Exact files touched: `web/model_pack.js`, `web/game.js`, `web/base.js`, `web/base_build.js`,
  `web/base_house_site.js`, `web/night_raid.js`, `web/siege.js`, `data/game/base_pieces.json`,
  `tests/js/model_slots_test.mjs` (new), `tests/test_model_slots.py` (new), `COORDINATION.md`.
- Not touched: `models/`, town layout and placement data, `index.html`, `web/survival_hud.js`.
- Tests: `pytest -q` 67 passed, 1 skipped (Kenney pack); `tests/test_model_slots.py` 3 passed;
  `tests/test_base_house_gaps.py` 6 passed; survival HUD self-check 28 assertions passed.

## Model agent: Lee Street base house (`model/base-house`)

- Branch: `model/base-house`, rebased onto `feat/rogersville-skate-world` at `ae08928` (includes PR #25 and the PR #32 GLB swap hook). PR opened from `model/base-house` against `feat/rogersville-skate-world`; never pushed to base, never merged by the model agent.
- Files touched: `COORDINATION.md`, `models/README.md`, `models/manifest.json`, `models/base-house/base-house.glb`, and `models/screenshots/base-house-*.png` (live Blender-window build stages, game captures at 390 x 844, and two walk-mode HUD shots).
- Not touched: `web/`, `tools/`, `index.html`, `data/game/`, town placement data, `assets/`, `models/_lib/audit_model.py`.
- Model workspace (outside this repo): `models/base-house/build_base-house.py` (7-stage builder), `models/base-house/base_house_live.py` (live Blender-window driver), `models/base-house/base-house.blend`, `base-house-styled.blend`, `base-house-paint.png`; shared tooling in `models/_lib/` (`building_specs.py`, `style_building.py`, `verify_game_glb.py`, `test_building_part_accounting.py`).
- Built in the open Blender window on the owner PC (Air12_Lite) through Blender MCP, not headless: default cube/light/camera cleared, then foundation, walls, roof, carport, steps, boards, woodpile built one stage at a time; pre-style blend/GLB saved; style pass ran in the same live window; viewport left framed on the styled house in Material Preview. After the audit, the live build was re-run in the same window to capture the NW side at the boards and woodpile stages (`base-house-build-06-boards-nw-*`, `base-house-build-07-woodpile-*`), so the woodpile visibly appears; the styled blend was reopened and left framed in Material Preview.
- Gate: `verify_game_glb.py base-house` PASS (`paint=2468 ink=2368 total=4836 hullparts=74/74 partacc=79/74/5 bdraws=2 bhcontract=ok`, 429 KB GLB, 82 nodes, 2 materials, 1024 atlas); `test_building_part_accounting.py` PASS. All 15 names in `EXPECTED_GLB_NODE_NAMES` (root `base-house` plus `house_body`, `roof`, `front_door`, `front_window_1`, `front_window_2`, `steps`, `carport`, `carport_post_1..4`, `woodpile`, `board_rack`, `chimney`) are present in the GLB; `tests/js/base_house_glb_swap_test.mjs` PASS (`PASS GLB swap hook: accepted swap keeps 12 colliders and 15 node names; drift rejected`).
- Layout follows `web/base_house_site.js` (body 6 x 8 m, carport south, woodpile NW, board rack local (-2.0, 6.5), steps local x 3..4.2, z +-0.8, posts local x +-2.8, z 4.2/7.8) where the house sheet differs (sheet body 6.0 x 8.4 m). Carport piers raised to 0.34 m so the street posts are not buried on the sloped lot.
- Local game check (390 x 844, server on 127.0.0.1:8765, base `ae08928`): `modelSources['baseHouse'] = 'new:base-house'`, `modelPack.report()` loaded `base-house` (42 loaded, 0 failed, 0 warnings), stand-in hidden, all 14 contract nodes found; walk probes show the front wall blocked at x 2195.91, both east posts deflecting (dx -3.19/dy +0.93 and dx -3.52/dy -1.20), woodpile deflecting (dx -2.80/dy +1.52), carport pass between posts 7.68 m, and clear walks on the east (6.57 m), south (6.63 m), north (7.61 m) and west (6.57 m) sides (one timing-sensitive run; a rerun gave different distances but the same blocked/deflected/clear outcomes). No page or console errors. All eleven 390 x 844 captures were retaken on this base.
- Not verified: live Pages deploy (branch not merged), phone ride from spawn to base, touch-target sizes, real-device frame rate, terrain fit changes (models-only scope). Night captures use the Night preset with exposure lifted to 2.2 for review (game Night exposure 0.86). The Blender window was driven through MCP only; no manual mouse/keyboard input was tested.

Critic review: new assets + model workflow (`critic/new-assets-review`) — docs-only `docs/critic-new-assets.md` + this line; base house 4/10 FAIL, 38 specs 33 FAIL / 5 RISK, ranked workflow fixes; no `models/`, `web/`, `data/`, `assets/` edits; PR against `feat/rogersville-skate-world`, owner merges, items 7+8 stay on hold.

## Weapons in hand (`feat/held-weapons`)

- Branch: `feat/held-weapons` off `feat/rogersville-skate-world` at `f8151dd` (after PR #35 `c99b732` and PR #36). Own PR against `feat/rogersville-skate-world`; never pushed to base, never merged by the agent.
- Files: `web/weapons.js` (new: 12 spec weapon/tool defs with spec dims/grips, nights 1-10 enemy HP + damage/hit timing/knockback, deterministic loot spots + raider drops, 3-slot strip, pickup/swap, one held mesh on `rig.rider` with soft-fail stand-in, swing/shot timing, hit stop + trauma shake, tracer/muzzle flash, DOM weapon strip + Attack button + ammo count), `web/game.js` (additive wiring: createWeaponSystem, melee/gun strike callbacks against Hollow and raiders, E/Use swing, Q attack, X swap, raider drops, hit-stop sim freeze in `frame`, HUD hide rules, sound kinds), `web/night_raid.js` (raider hp/maxHp, `listActors()`, `hurtAt()` with knockback, `onActorDown` drops, `slain` report "You drove the raiders off."), `tests/js/weapons_test.mjs` (new), `tests/test_weapons.py` (new), `COORDINATION.md`.
- Balance: Hollow HP `26 + min(10, day)*4`, Raider HP `45 + min(10, day)*5`; skateboard default; melee 16-36 (tools 7-18); rifle 55 damage, 6-round magazine, 32 m range, one target per shot.
- Loot: deterministic ground spots from `lootDirector.listPlaces()` (route fallback line spawn to strip); raider drops cycle `weapon-bat`, `tool-flashlight`, `weapon-rifle` (3 rounds). All 12 GLBs are still absent from `models/`, so held/pickup visuals use spec-sized stand-ins with the same soft-fail pattern.
- Skills: `game-feel` (hit stop, trauma shake, swing/recoil timing), `game-ui-ux` (>=44 px weapon strip, Attack button, ammo count), `level-design` (loot spots on the route), `performance-optimization` (one held mesh at a time, no per-frame allocations, DOM only on change).
- Not touched: `models/`, town layout/placement data, `index.html`, `web/survival_hud.js`.
- Tests: `tests/js/weapons_test.mjs` and `tests/test_weapons.py` added; full `pytest -q` result reported on the PR.
- Not verified: live GLB held/pickup visuals (no weapon/tool GLBs yet, stand-in path only), real phone touch targets/frame rate, live deploy (branch not merged).

## Model agent: scrap-and-wire fence (`model/base-fence`)

- Branch: `model/base-fence`, created off `feat/rogersville-skate-world` at `984a90c` (after the base-house merge, PR #33). PR opened from `model/base-fence` against `feat/rogersville-skate-world`; never pushed to base, never merged by the model agent.
- Files touched: `COORDINATION.md`, `models/README.md`, `models/manifest.json`, `models/base-fence/base-fence.glb`, and `models/screenshots/base-fence-*.png` (14 live Blender-window build/viewport shots, 6 photo-mode game captures at 390 x 844, and 2 walk-mode HUD shots).
- Not touched: `web/`, `tools/`, `index.html`, `data/game/`, town placement data, `assets/`, `models/_lib/audit_model.py`.
- Model workspace (outside this repo): `models/base-fence/build_base-fence.py` (4-stage builder), `models/base-fence/base_fence_live.py` (live Blender-window driver), `models/base-fence/verify_base_fence.py`, `models/_lib/style_base_fence.py`; outputs `base-fence.blend`, `base-fence-styled.blend`, `base-fence-paint.png`.
- Built in the open Blender window on the owner PC (Air12_Lite) through Blender MCP, not headless: scene cleared, then posts, rails, corrugated, wires built one stage at a time; pre-style blend/GLB saved; style pass ran in the same window; viewport left framed on the styled fence in Material Preview. Uses the `create-game-assets` skill.
- Gate: `models/base-fence/verify_base_fence.py` PASS (`VERIFY_OK base-fence | checks=58 fails=0`: paint 192 + ink 192 = 384 tris, 12/12 hull parts, 0 skipped, 0 dropped, 2 draws, 2 materials, 1024 atlas, 45,808 B GLB, 16 nodes, paint normals match winding and 36/36 corrugated box normals outward); `audit_model.py` PASS 11/11 on the styled blend with `--class item --size 2.00,0.16,1.10 --expected BaseFence_Paint` (pre-style blend passes 10/11; only R09 fails on 5 flat source materials).
- Spec deviations: mesh depth follows the parts table (0.16 m inside the 2.00 x 0.30 m game collision rect from `data/game/base_pieces.json`) instead of the 0.30 m mesh depth in the spec header; `Moss_Foot` shifted from x -0.93 to x -0.86 (same size) so it stays inside x +-1.00 and the collision rect.
- Game wiring already exists: `MODEL_IDS.base.fence = 'base-fence'` (`web/model_pack.js` line 62), `data/game/base_pieces.json` fence entry (line 91, w 2, d 0.3, h 1.1), `web/game.js` `basePieceTemplate(type)` line 6896 and `modelSources['base.' + slot]` line 8032. No missing model id or slot.
- Local game check (390 x 844, server on 127.0.0.1:8765, base `984a90c`): `modelSources['base.fence'] = 'new:base-fence'`, `modelPack.report()` loaded `base-fence` (59 loaded, 0 failed, 0 warnings); 4 fences placed via `base.enter()` + `basePlaceAt` at cells (7,2)/(7,3)/(7,4) rot 1 and (5,7) rot 0, colliders solid `w 0.3 x d 2` (rot 1) and `w 2 x d 0.3` (rot 0), scene clones visible (2 meshes each); walk probes blocked/slid at the east and north fences and passed clear controls; no page or console errors.
- Not verified: live Pages deploy (branch not merged), phone touch placement, Hollow/raider pathing against the fence in a live raid, real-device frame rate, terrain fit on every lot cell, manual mouse/keyboard in the Blender window (MCP only). Night capture uses the Night preset with exposure lifted to 2.2 for review (game Night exposure 0.86).

## Wave-2 building placements (`feat/building-placement-wave2`)

- Branch: `feat/building-placement-wave2` off `feat/rogersville-skate-world` at `9809900` (after PR #40). Own PR against `feat/rogersville-skate-world`; never pushed to base, never merged by the agent.
- Files touched: `data/game/building_overrides.json`, `tests/test_building_placements.py` (new), `COORDINATION.md`. Not touched: `models/specs/`, `web/model_pack.js` `MODEL_IDS`, `web/`, `index.html`, town placement data.
- Placement rows added in `data/game/building_overrides.json`:
  - `town-hall`: anchor `[2318.0, -2554.0]`, yaw `90.0` (front faces west to Wheeler Street), footprint `[20, 14]`, clear `[32, 30]`, pad `1.0`, old `osm/way/454893077`, collide `true`.
  - `farmhouse`: anchor `[876.9, -927.6]`, yaw `0.0` (front faces north to the Turner Lindsey drive), footprint `[13, 11]`, clear `[32, 16]`, pad `1.0`, old `osm/way/648215737`, collide `true`.
  - `survivor-camp`: new slot `survivor-camp`, anchor `[2180.0, -2600.0]`, yaw `163.5` (gate faces US-72), footprint `[14, 12]`, clear `[0, 0]`, pad `0`, old `null`, collide `true`.
- Soft-fail: no GLBs exist in `models/` for these three. They load only through `building_overrides.js` (`modelPack.ensure` on the placement ids), not `MODEL_IDS`; `tests/test_model_slots.py` stays at 24 unwired wave-1 ids. Missing models keep the three rows inactive with reason `new model not loaded; old building kept`; old town records/colliders stay, and no model or collider is added for `survivor-camp`.
- Live check on the signed preview at 390 x 844 (`feat/building-placement-wave2`, `9809900` + this change): `buildingOverrides.report()` shows the three rows inactive with that reason, 0 warnings; `buildingColliders.added` has no new ids; `buildingOverrides.group` has the 23 active models only; `modelSources['building.town-hall' / 'building.farmhouse' / 'building.survivor-camp'] = 'old'`; `modelPack.report()` has 0 failed and the three ids absent; town collision keeps the old hall/farmhouse polygons and adds no polygon at the camp anchor; no page or console errors from the new rows.
- Weapons hand-off: `models/weapon-*` and `models/tool-*` folders are still absent at `9809900`; held weapon/tool models still run on stand-ins only.
- Skills: `level-design` (road-facing anchors, clear boxes cover only the old footprint, collider follows the active model), `game-ui-ux` (no HUD or marker changes), `performance-optimization` (no new preloads or draw calls while models are absent), `pstack-agent-direction` (plan, placement geometry checks, run tests).
- Tests: `python3 -m pytest tests -q` -> 87 passed, 1 skipped (Kenney pack); `tests/test_building_placements.py` 4 passed; `tests/test_model_slots.py` 3 passed and still expects 24 unwired wave-1 ids.
- Not verified: live GLB swaps for the three buildings (no model files exist), live Pages deploy, real phone.

## Model agent: base-house repaint (`model/base-house-repaint`)

- Branch: `model/base-house-repaint`, created off `feat/rogersville-skate-world` at `e6a40f6` (after PR #37 base-fence merge) and synced with base `8123a5e` (PRs #39-#41) by merge before hand-off. PR opened from `model/base-house-repaint` against `feat/rogersville-skate-world`; never pushed to base, never merged by the model agent.
- Files touched: `COORDINATION.md`, `models/README.md`, `models/manifest.json`, `models/base-house/base-house.glb`, and `models/screenshots/base-house-repaint-*.png` (9 repaint game views at 390 x 844, 2 walk-mode HUD shots, the atlas + wireframe sheet).
- Not touched: `web/`, `tools/`, `index.html`, `data/game/`, town placement data, collision or anchor code in `web/base_house_site.js`, `models/showroom.blend`, other models.
- Model workspace (outside this repo): `models/base-house/build_base-house.py` (7-stage builder with repaint geometry), `models/base-house/base_house_live.py` (live Blender-window driver), `models/_lib/base_house_style.py` (new: 9 tile painters, fixed tile rects, `Col` step fix), `models/_lib/style_building.py` (per-slug 3 x 3 grid + `Col` step hook); outputs `base-house.blend`, `base-house-styled.blend`, `base-house-paint.png`. Uses the `create-game-assets` skill; built and styled live in the open Blender window through MCP, not headless.
- Repaint (critic 4/10 FAIL follow-up): atlas 9 tiles x 341 px (was 14 near-flat source materials), 3 hard value bands + ink hatch + brush marks + sepia shadow per tile; clay splash, rust streaks, damp band, chipped cream; back/south walls lifted from the dark `Col` step to mid so all four walls read cream (steps 2,744 / 882 / 1,974); roof lightened weathered shingle (188 / 162 / 134 sRGB), fascia/rake 0.18 m, overhang 0.45 m, 6 raised courses x 0.045 m, 3 lifted shingles, tar patch; carport tin roof with dark-band Timber ribs (9) and outer fascia, mid-band Timber beams (2), rafters, ledger and vertical-grain posts; window sills/headers + 0.04 m recessed sepia glass; door panels raised to z 0.56..1.06 m on dark gaps, 0.22 m steel kick plate (z 0.32..0.54 m, 9 mm proud of the panels), lantern 1.2x; posts 0.24 m square (old/spec 0.22 m; task asked 0.16-0.18 m while also asking for thicker posts, kept 0.24 m) + caps, steps block + stringers + nosings, foundation cracks, 3 protruding logs, short tarp flap + lifted corner, broken rack board + 3 nails. Kick plate, side framing and HUD framing were refined in a follow-up commit after the audit.
- Gate: `verify_game_glb.py base-house` PASS (`paint=2868 ink=2708 total=5576 hullparts=97/97 partacc=105/97/8 bdraws=2 steps=2744/882/1974 hullcov=0.041m/94.4% bhcontract=ok`, 478 KB, 490,468 B, SHA-256 `49616a73cd2fd5dbd4c29b3de54cbca6b44f20312db700b4caf20e5226324928`); `tests/js/base_house_glb_swap_test.mjs` PASS (12 colliders, 15 node names); `pytest tests/test_base_house_gaps.py -q` 6 passed; `audit_model.py --class building --size 7.2,13.5,3.2 --expected BaseHouse_Paint` PASS 11/11 (`SUMMARY: PASS - 11 of 11 rules passed`). Caps: paint 2,868 / 6,000, total 5,576 / 20,000, draws 2 / 3, GLB 478 KB < 1,500 KB, one 1024 atlas, one ink shell 0.030 m.
- Node names / anchors: 108 nodes = root `base-house` + 105 preserved empties + 2 meshes; all 14 contract nodes present; geometry edits kept node centres inside verifier tolerances (windows -0.04 m x, roof bbox +0.05 / +0.02 m; largest non-contract drift 0.122 m `roof_shingle_patch`, then 0.096 m `woodpile_tarp`, 0.084 m `roof_rake_trim`, 0.070 m `downpipe`); collision and anchors in `web/base_house_site.js` unchanged; 8 skipped hull parts (`front_door_handle`, 4 `front_window_1_nail_*`, 3 `board_rack_nail_*`), 0 dropped.
- Evidence (game shots 390 x 844 on the final GLB `49616a73`, Noon 0.97 / Dawn 0.94 / Night 0.86, no exposure lift): `models/screenshots/base-house-repaint-{front,back,side,north,woodpile,detail}-390x844.png`, `-dawn-390x844.png`, `-night-0.86-390x844.png`, `-night-front-0.86-390x844.png`, `-ingame-1-390x844.png` (Dawn, HUD), `-ingame-2-390x844.png` (Noon, HUD, player offset right via `camLook.yaw` so the house is clear), `base-house-repaint-atlas-wireframe.png` (atlas + paint-only wireframes). Night sample points at 0.86: four wall points median luma 43.6-67.4, shaded south roof plane 1.3-5.0 with rows/trim about 55-70 (mean contrast 16.9x; roof plane is dark at night and reads through course lines and trim); shots were retaken only on the final GLB hash. Capture logs record GLB bytes + SHA-256 for both photo and HUD runs. In-game info: `modelSource=new:base-house`, loaded, 14/14 contract nodes, 2 visual meshes, 5,576 visual tris, 0 errors.
- Not verified: critic re-score, live Pages deploy (branch not merged), phone touch/frame rate, terrain fit on the lot (web fit unchanged), manual mouse/keyboard in the Blender window (MCP only). `plans/model-lane-rules.md` named in the task is not in this repo, refs or the workspace; the pass followed the task rules, the critic doc and `STYLE_BLENDER.md`.
## Model agent: base-fence rebuild (`model/base-fence-rebuild`)

- Branch: `model/base-fence-rebuild`, created off `feat/rogersville-skate-world` at `9048b75` (after PR #42 base-house repaint). PR opened from `model/base-fence-rebuild` against `feat/rogersville-skate-world`; never pushed to base, never merged.
- Files touched: `COORDINATION.md`, `models/README.md`, `models/manifest.json`, `models/base-fence/base-fence.glb`, `models/specs/base-fence.md` (deduplicated the repeated wire/corrugated trap bullet, 8 -> 1), and `models/screenshots/base-fence-rebuild-*.png` (26 files: 9 live build stage pairs, 5 game views at 390 x 844, 2 walk-mode HUD shots, atlas + wireframe sheet). Removed the 22 stale `models/screenshots/base-fence-*.png` files from the old GLB.
- Not touched: `web/`, `tools/`, `index.html`, `data/game/`, collision or anchor code, `models/showroom.blend`, other models.
- Model workspace (outside this repo): `models/base-fence/build_base-fence.py` (6-stage builder, 17 parts, 608 tris, exact spec table sizes/positions), `models/base-fence/base_fence_live.py` (live Blender-window driver), `models/_lib/style_base_fence.py` (3x3 341 px atlas, 8 painted tiles, 0.008 m ink, back-face Col lift), `models/_lib/verify_game_glb.py` (workspace verifier extended with `STYLED_ITEMS = {'base-fence'}`).
- Rebuild: fixed spec `models/specs/base-fence.md` (class base, ink 0.008 m, 17 parts: posts, caps, rails, corrugated, 4 wire rows, 2 wire posts, moss foot, 2 iron foot plates). The task line said "building class ink 0.030 m"; the fixed spec sets class base and 0.008 m ink (0.030 m would swallow the 0.022 m wires and 0.036 m corrugated sheet, and `tools/check_model_spec.py` enforces the class table), so the spec was followed. Atlas: 3x3 tiles of 341 px, 3 hard value bands + hatching + brush marks per tile, light weathered wood (no near-black), hazard stripe paint on the Rail_Top front face (#E8A43A / #D6C3A3), no `Hazard_Stripe` node. 48 vertical back faces lifted from the dark Col step to mid so the back view reads light wood/tin. Ink material roughness 1.0 / specular 0 per the shared style gate (spec text says 0.95 / 0.10).
- Gate: `verify_game_glb.py base-fence` PASS (`paint=608 ink=608 total=1216 hullparts=17/17 partacc=17/17/0 bdraws=2 steps=431/264/214 hullcov=0.014m/100.0% size=111KB`, 114,004 B, SHA-256 `dc8ce1744de7b9643a76e5b1511003680b67b97af63588ba38c8a2b2d079496c`); `audit_model.py --class item --size 2.04,0.30,1.10 --expected BaseFence_Paint` PASS 11/11 (R06 tris=1216 cap 3000, R07 2.040/0.300/1.100, R09 mats=2, R10 114,004 B); `tools/check_model_spec.py models/specs/base-fence.md` PASS 1/1. Caps: paint 608 / 1,500, total 1,216 / 3,000, draws 2 / 2, materials 2 / 2, GLB 111 KB < 400 KB.
- Node names / anchors: 20 nodes = root `BaseFence_Root` + 17 preserved part empties at bbox centres + 2 meshes (`BaseFence_Paint`, `BaseFence_ink`); all 17 parts match the spec table size and position; painted bounds x -1.02..1.02, y 0..1.10, z -0.15..0.15; game wiring and collision rect unchanged.
- Evidence (390 x 844 game shots on the final GLB `dc8ce174`, Noon 0.97 / Dawn 0.95 / Night 0.86, no exposure lift): `models/screenshots/base-fence-rebuild-{front,back,side}-390x844.png`, `-dawn-390x844.png`, `-night-0.86-390x844.png`, `-ingame-1-noon-390x844.png`, `-ingame-2-dawn-390x844.png`, `base-fence-rebuild-atlas-wireframe.png`, plus 9 live build stage pairs `base-fence-rebuild-build-01..09-{window,view}.png`. Night shot is the north fence front (moonlit side) at 0.86; the west-facing front of the east row is in shadow at night. In-game info: `base-fence` loaded, 21 template nodes, 2 meshes, 4 fences placed, 0 errors.
- Not verified: live Pages deploy (branch not merged), touch placement on a real phone, Hollow/raider pathing against the fence in a live raid (colliders unchanged; no raid simulation), real-device frame rate, manual mouse/keyboard in the Blender window (MCP only). `plans/model-lane-rules.md` named in the task is not in this repo or the workspace; the pass followed the task's evidence list and `STYLE_BLENDER.md`.

## Base-piece drop-in contracts (`feat/base-piece-dropin`)

- Branch: `feat/base-piece-dropin` off `feat/rogersville-skate-world` at `2f149d6` (after PR #44 `base-fence` and PR #41 wave-2 placements). Own PR against `feat/rogersville-skate-world`; never pushed to base, never merged by the agent.
- Audit: all 11 base ids (`campfire`, `bedroll`, `stash`, `fence`, `gate`, `workbench`, `water_collector`, `garden_plot`, `beacon`, `board_rack`, `barricade`) already have `MODEL_IDS.base`, `base_pieces.json` entries, `base.js` builders and the `basePieceTemplate` / `baseHouse` swap hooks. What was missing: a node-name contract check per base GLB, a drop-in load for a folder that lands before `models/manifest.json` is refreshed, and tests proving present vs absent for every id.
- Files: `web/base_piece_models.js` (new: 11 spec node contracts = root `<Prefix>_Root`, painted mesh `<Prefix>_Paint`, ink mesh `<Prefix>_ink` from `models/specs/base-*.md`; `resolveBasePieceTemplate` rejects a drifted/legacy GLB and warns, keeps the old stand-in); `web/model_pack.js` (`loadDirect` / `loadTierDirect`: one quiet cached direct probe when the manifest does not list a base id yet; misses are not `failed`); `web/game.js` (boot direct-probes unlisted base ids + barricade `-t2/-t3`, validates `basePieceTemplate`, base-house board rack and barricade templates, reports `modelSources` from accepted templates); `tests/js/base_piece_dropin_test.mjs` and `tests/test_base_piece_dropin.py` (new).
- Contract behaviour: conforming GLB with root + Paint + ink swaps in (2 meshes, 2 draws per placed piece); a drifted GLB or the old pre-spec multi-material GLBs (no Paint/ink merged meshes) are rejected so the merged box stand-in stays (<=5 draws across all pieces) and `modelPack.report()` names the missing nodes. `base-fence` (`models/base-fence/base-fence.glb`, merged #44) passes the contract and stays `new:base-fence`. Board rack and barricade tier hooks in `base_house_site.js` get the same validated templates; colliders and anchors unchanged.
- GLB status at this base: `base-fence` has the new contract GLB; `gate`, `workbench`, `garden-plot`, `campfire`, `bedroll`, `stash`, `water-collector` have old pre-spec GLBs that fail the contract until overwritten; `base-board-rack`, `base-barricade` (t1/t2/t3) and `base-beacon` have no GLB folder yet. No placeholder models added. The Blender lane can drop new files at `models/<id>/<id>.glb` without a code edit; the Pages workflow regenerates the manifest, and the game direct-loads an unlisted base folder.
- Skills: `pstack-agent-direction` (audit existing wiring before code, small slices, proof by running, no invented names: contract copied from specs + merged `base-fence.glb`); `performance-optimization` (contract requires the 2-mesh Paint+ink GLB; old multi-draw GLBs are rejected to the merged stand-in; direct probes are one-time and cached, zero extra per-frame work/draws).
- Not touched: `data/game/base_pieces.json`, `data/game/building_overrides.json`, HUD positions/files, `models/` and `models/specs/`, jesce's commits.
- Check: `python3 -m pytest tests -q` (full result on the PR).
- Not verified: live new-batch GLB swaps for ids whose files are not present yet; live browser frame-rate/draw-call measurement; live Pages deploy (branch not merged); real-phone touch/frame rate.

## Critic pre-flight: base pieces batch (`preflight/base-pieces-batch`)

- Branch `preflight/base-pieces-batch`, created off `feat/rogersville-skate-world` at `2f149d6`; merged base `89a6f2c` (PR #44 base-fence + PR #45 base-piece drop-in contracts) before handoff. Our diff vs base `89a6f2c` is docs-only: `docs/critic-new-assets.md` (new `Pre-flight: base pieces batch` section + top update note) and this `COORDINATION.md` line. No `models/`, `models/specs/`, `web/`, `data/`, `tools/` or Blender edits; PR opened from this branch against `feat/rogersville-skate-world`; never pushed to base, never merged.
- Result: **ISSUES — 4 GO, 6 NO-GO.** `python3 tools/check_model_spec.py` -> 45/45 specs pass (all 10 batch specs PASS). Ink 0.008 m base class, explicit hull manifests and tri sums are real for all 10. GO: `base-board-rack`, `base-campfire`, `base-barricade` (t1/t2/t3), `base-beacon`. NO-GO until spec geometry fixes: `base-gate`, `base-workbench`, `base-garden-plot`, `base-bedroll`, `base-stash`, `base-water-collector` (coplanar faces / buried parts; exact fixes and shared ink/atlas/wiring fixes listed in the doc). All 11 base types are wired at base `89a6f2c`, and `web/base_piece_models.js` now enforces the 3 nodes `<Prefix>_Root`, `<Prefix>_Paint`, `<Prefix>_ink` per GLB (including barricade tier files); beacon/board-rack/barricade spec text and QUEUE still say not wired.
- Not verified: sheet match (`refs/base_pieces_sheet.webp` and `plans/model-lane-rules.md` are not in the repo/workspace), Blender build, new GLBs, in-game placement, pytest (`No module named pytest`; checker was run directly). Proposed spec fixes were applied only to a temporary copy and checked with `tools/check_model_spec.py` (PASS, bounds unchanged); repo specs were not edited.
- Wave 3 remaining sheet specs (branch `specs/model-specs-remaining`, PR off `e75249f`): added 12 specs (10 building: lake-the-shallows, farm-the-orchard, storage-units-the-lockers, library-the-archive, sports-complex-the-diamond, cemetery-the-stones, bridge-broken-span, school-gym-the-gym, bank-the-vault, beacon-tower; 2 prop: garden-plot, workbench-crafting), 12 reference sheets committed in `refs/`, QUEUE rows 46–57; `tools/check_model_spec.py` 57/57 PASS, `tests/test_model_specs.py` 13 passed, full pytest 90 passed 1 skipped; `plans/model-lane-rules.md` not in repo/workspace (followed task rules + `STYLE_BLENDER.md` + `docs/critic-new-assets.md`); no Blender/web/data/tools files edited; not verified: Blender build of the new specs, in-game placement/wiring.
- Base-piece pre-flight fixes (branch `specs/base-pieces-preflight-fixes`, PR off `3d7c881`): applied the critic's 6 NO-GO geometry fixes in `base-gate` (Latch_Plate X 0.12, stale tin/brace trap bullet removed), `base-workbench` (apron z ±0.43, peg post Z 0.06, rail 1.40 / bail 1.33 and pegboard trap text), `base-garden-plot` (frames 1.72, runners 1.19), `base-bedroll` (pillow Z 0.32, pack/flap/lantern on mattress, 1 cm pillow-pack gap), `base-stash` (corners 0.12 cube 1 cm proud, tarp ridge Z 0.96), `base-water-collector` (cup y 0.10 on tray, filter can 0.20 at 0.39/0.20/0.39, lid 0.22 at 0.39/0.42/0.39); shared text across the 10 batch specs and base-fence: ink material roughness 1.0 / specular 0.0, duplicate Sheet traps deduped, stale wiring notes replaced with wired at `89a6f2c` in `base-beacon`/`base-board-rack`/`base-barricade` and QUEUE rows 9-11 (21 wired / 36 unwired; `tests/test_model_slots.py` still covers all 24 new ids incl. the 3 wired base ids), `STYLE_BLENDER.md` base atlas row aligned to 1024; GO-piece geometry untouched; `tools/check_model_spec.py` 57/57 PASS, `pytest -q` 90 passed 1 skipped; not verified: Blender build, in-game placement/wiring, `plans/model-lane-rules.md` still absent.

## Critic pre-flight re-check: base pieces batch (`preflight/base-pieces-recheck`)

- Re-checked the 6 NO-GO base-piece specs at base `13b7d6d` (branch `preflight/base-pieces-recheck`, docs-only): all 6 now **GO**; **10/10 GO** for the batch. `python3 tools/check_model_spec.py` -> 57/57 pass; table AABBs, tri sums, hull manifests and the exact fix values re-parsed (26/26 assertions pass); shared fixes verified in all 10 specs (`STYLE_BLENDER.md` base atlas 1024, ink roughness 1.0 / specular 0.0, wired notes in beacon/board-rack/barricade + QUEUE, node names match `web/base_piece_models.js`). Note appended to `docs/critic-new-assets.md`; no specs/models/web/tools edits; PR against `feat/rogersville-skate-world`, never pushed to base, never merged. Not verified: ref-sheet match (`refs/base_pieces_sheet.webp` and `plans/model-lane-rules.md` still absent), Blender build, new GLBs, in-game placement, `pytest` (not installed here; checker run directly).

## Model agent: base house fix pass (`model/base-house-fix`)

- Branch: `model/base-house-fix`, created off `feat/rogersville-skate-world` at `2f149d6` (after PR #44 base-fence rebuild). PR opened from `model/base-house-fix` against `feat/rogersville-skate-world`; never pushed to base, never merged by the model agent.
- Files touched: `COORDINATION.md`, `models/README.md`, `models/manifest.json`, `models/base-house/base-house.glb`, and `models/screenshots/base-house-fix-*.png` (5 game views at 390 x 844, 1 supporting night-front shot, 2 walk-mode HUD shots, the atlas + wireframe sheet); removed the 12 stale `models/screenshots/base-house-repaint-*.png` files.
- Not touched: `web/`, `tools/`, `index.html`, `data/game/`, town placement data, collision or anchor code in `web/base_house_site.js`, `models/showroom.blend`, other models.
- Model workspace (outside this repo): `models/base-house/build_base-house.py` (post/beam/X-board geometry), `models/base-house/base_house_live.py` (`run_style_live()` reloads the style modules before the style pass), `models/_lib/base_house_style.py` (Shingle/SidingCream/TrimCream/Timber/MetalTin tile retune, roof UV map, `ROOF_INK_DROP`), `models/_lib/style_building.py` (base-house UV branch, roof `Col` step, roof hull-copy drop); outputs `base-house.blend`, `base-house-styled.blend`, `base-house-paint.png`. Built and styled live in the open Blender window through MCP, not headless.
- Fix pass (critic 6/10 FAIL follow-up, `docs/critic-new-assets.md` line 267+): P0-1 roof Shingle bands 214/194/170, 184/166/144, 150/132/114 sRGB, 20 staggered courses + 12-18 tabs/row (2x the old tile), warm brown `#43332A` lines ~1/3 width, tar strip v 0..0.10, roof top faces mapped across the roof (`u` across width, `v` up slope), roof faces `Col` (1,1,1), roof hull copies dropped 0.060-0.110 m inside the ink shell so ink no longer shadows the roof at night (worst drop 0.080 m, inside the 0.085 m tolerance), no emission; P0-2 carport rib crests MetalTin light band, rib sides mid Timber, `carport_fascia_outer` mid Timber (`#6A5040` base, `#907060` light), beams/rafters/ledger one value step up (light Timber), only soffit dark, carport sheet/rib hull copies dropped 0.060/0.085 m inside the ink shell and carport frame faces lifted off the dark `Col` step to mid (side-noon carport roof plane median 133.1 sRGB, was 51.7 with ink over it); P0-3 SidingCream blotches ~50% smaller and ~40% fewer, no large rectangular dabs, 2-3 px nail heads at board ends, thin dry-brush strokes parallel to clapboards, clay/damp only bottom 0.35 m, TrimCream low-contrast strokes with no ink hatching; P1-4 posts 0.18 m square, caps 0.24 m, footings 0.38 m kept, beams 5.94 m (0.08 m overhang past post face), node names unchanged; P1-5 `front_window_1_plank_a` skewed 37 deg (was 32, +5 deg), +y end split jagged and shortened 0.06 m, 2 painted nail heads on the Timber X-board strip, X still reads at 390 px.
- Gate: `verify_game_glb.py base-house` PASS (`paint=2888 ink=2728 total=5616 hullparts=97/97 partacc=105/97/8 bdraws=2 steps=2757/1014/1859 hullcov=0.080m/94.5% bhcontract=ok`, 480 KB, 492,236 B, SHA-256 `5c678738cbf17666a08b72c76b2fc29f15d209b6900982994816494ab3f23b73`); `tests/js/base_house_glb_swap_test.mjs` PASS (12 colliders, 15 node names); `pytest tests/test_base_house_gaps.py -q` 6 passed; `audit_model.py --class building --size 7.2,13.5,3.44 --expected BaseHouse_Paint` PASS 11/11 (`SUMMARY: PASS - 11 of 11 rules passed`). Caps: paint 2,888 / 6,000, total 5,616 / 20,000, draws 2 / 3, GLB 480 KB < 1,500 KB, one 1024 atlas, one ink shell 0.030 m.
- Node names / anchors: 108 nodes = root `base-house` + 105 preserved empties + 2 meshes; all 14 contract nodes present; collision and anchors in `web/base_house_site.js` unchanged; 8 skipped hull parts (`front_door_handle`, 4 `front_window_1_nail_*`, 3 `board_rack_nail_*`), 0 dropped.
- Evidence (game shots 390 x 844 on the final GLB `5c678738`, Noon 0.97 / Dawn 0.94 / Night 0.86, no exposure lift): `models/screenshots/base-house-fix-{front,back,side}-390x844.png`, `-dawn-390x844.png`, `-night-0.86-390x844.png`, supporting `-night-front-0.86-390x844.png`, `-ingame-1-390x844.png` (Dawn, HUD), `-ingame-2-390x844.png` (Noon, HUD, house clear), `base-house-fix-atlas-wireframe.png` (atlas + paint-only wireframes). Night roof sample at 0.86: south roof plane median 20.1 sRGB (mean 18.5, p90 31.2, 57.9% of samples > 18), south slope from the front camera median 21.2 (mean 24.4, 55.3% > 18), walls 32.9 / 35.2, gable end wall 3.0 / 2.0. Shots were retaken only on the final GLB hash. Capture logs record GLB bytes + SHA-256 for both photo and HUD runs. In-game info: `modelSource=new:base-house`, loaded, 14/14 contract nodes, 2 visual meshes, 5,616 visual tris, 0 errors.
- Not verified: critic re-score, live Pages deploy (branch not merged), phone touch/frame rate, terrain fit on the lot (web fit unchanged), manual mouse/keyboard in the Blender window (MCP only). `plans/model-lane-rules.md` named in the task is not in this repo, refs or the workspace; the pass followed the task rules, the critic doc and `STYLE_BLENDER.md`.

## Critic re-score: base house fix pass (`rescore/base-house-fix`)

- Re-scored the merged base house fix pass (PR #49, base `4683b57`) against the P0/P1 list in `docs/critic-new-assets.md`: **7/10 FAIL** (was 6/10; pass mark 8). P0-1 roof and P0-3 walls fixed, P0-2 carport partly fixed (roof plane 113.7 sRGB median vs 18.8 old; fascia/soffit band still 3.1 sRGB), P1-4 posts 0.18 m and P1-5 X board fixed (measured from the GLB and pixels). GLB SHA-256 `5c678738…`, 492,236 B, 2,888 paint + 2,728 ink tris, 2 draws, 1024 atlas all match PR #49. Remaining: uniform 0.030 m ink weight on interior parts, dark carport frame band in side view, day roof value too close to/bright over walls, missing in-game night and close-up evidence. Docs only: `docs/critic-new-assets.md` + this entry.
- Base pieces batch (branch `model/base-pieces-batch`, base 4683b57, one PR): 10 base pieces (`base-campfire`, `base-bedroll`, `base-stash`, `base-water-collector`, `base-gate`, `base-workbench`, `base-garden-plot`, `base-board-rack`, `base-beacon`, `base-barricade` + `-t2`/`-t3`) built in ONE live Blender session on Air12_Lite (Blender MCP `execute_blender_code`, not headless) with one config-driven staged builder (`models/base-pieces/build_base_pieces.py`, `models/_lib/base_piece_specs.py`, `base_piece_geo.py`), live driver `models/base-pieces/base_pieces_live.py` and `models/_lib/style_base_piece.py`; 12 GLBs (9 single files + 3 barricade tier files) under `models/<id>/` with root `<Prefix>_Root` + `<Prefix>_Paint` + `<Prefix>_ink` (+ part empties), ink 0.008 m, paint 0.95/0.10, ink 1.0/0.0, one 1024 indexed atlas each; `python models/_lib/verify_game_glb.py <all 10 ids>` -> `VERIFY_DONE fails=0`, `python tools/check_model_spec.py models/specs/base-*.md` -> 10/10 PASS; paint 600-1,222 tris (cap 1,500 / spec 6,000), total 1,200-2,444 (cap 3,000 / spec 20,000), draws 2, materials 2, GLB 127,208-241,904 B (spec < 400 KB, batch < 1.5 MB); `base-barricade` t1 Makeshift / t2 Mended / t3 Proper share nodes, positions, UVs, COLOR_0 and indices (only the atlas colours differ, `barricade_tier_issues()` PASS); evidence `models/screenshots/<id>-batch-{front,back,side,dawn,night-0.86}-390x844.png`, `-batch-atlas-wireframe.png`, `-batch-ingame-{1,2}-390x844.png` (+ barricade `-t2`/`-t3` shots and `-ingame-t2`), 390 x 844 game shots on the final GLBs, night at exposure 0.86 with no lift; `models/manifest.json` bytes updated + `base-barricade` (with t2/t3 variants), `base-board-rack`, `base-beacon` added; `web/`, `data/`, `MODEL_IDS` untouched; NOT verified: `refs/base_pieces_sheet.webp` is absent (look match skipped), in-game shots are `modelPack` template spawns in the base house front yard with the survival HUD (not a played base-build/placement session), live Pages deploy, phone frame rate, manual mouse/keyboard in Blender (MCP only).

## Critic audit: base pieces batch (`rescore/base-pieces-audit`)

- Audited the merged base pieces batch (PR #52, base `03c690f`): **6/10 FAIL** (pass mark 8; lowest area 6). P0: `base-water-collector` `Funnel` is an apex-up cone (y 0.86–1.06) with the Ø0.78 m `Funnel_Hoop` ring balanced at its apex (y 1.06–1.10), floating above the barrel in front/side/night shots; build the funnel rim-up and seat the hoop, and close the 10 mm `Spigot_Handle` gap. P1: 10/10 pieces' tri counts disagree with specs/Done-when (campfire 874 vs 816, gate 728 vs 840, garden 1222 vs 1120, etc.) though `models/README.md:590` says they match; bedroll/workbench/garden heights exceed `data/game/base_pieces.json` h (0.45 vs 0.25, 1.40 vs 0.95, 0.95 vs 0.35; ghost uses `rec.h`); hand-painted craft below the Telltale bar (34–59 colours/atlas, shared 17-painter tiles, primitive forms); uniform 0.008 m ink on every part; barricade t2→t3 read weak; bedroll straps float 12 mm. Verified directly: all 12 GLB bytes/SHA match PR #52, paint bounds = spec and ≤ data footprint, minY 0, centred origin, 2 draws/materials, one 1024 indexed atlas, 0.0074–0.0083 m inward ink, honest hull manifests (names/tri sums/spatial), exact t1/t2/t3 geometry parity, contract nodes, manifest bytes, 85 distinct screenshots, `check_model_spec.py` 10/10 PASS; night 0.86 own medians: campfire 27.2, bedroll 28.0, stash 19.5, gate 25.8, beacon 74.5 sRGB (all identifiable; gate dim). Docs only: `docs/critic-new-assets.md` + this entry. Not verified: `refs/base_pieces_sheet.webp` absent, played build-mode placement/tier swap, `verify_game_glb.py` absent, `audit_model.py` needs Blender 5.2, pytest absent.

## Base piece height data fix (`data/base-piece-heights`)

- Branch `data/base-piece-heights` off `feat/rogersville-skate-world` at `ff3a24a` (after PR #53 base pieces batch audit). Own PR against `feat/rogersville-skate-world`; never pushed to base, never merged by the agent.
- Fix: `data/game/base_pieces.json` `h` now matches the shipped mesh heights (critic audit P1-2): `bedroll` 0.25 -> 0.45, `workbench` 0.95 -> 1.40, `garden_plot` 0.35 -> 0.95. `w` and `d` unchanged; other piece rows unchanged.
- Where `h` is read: only `web/base.js` `refreshGhost` (`ghostMesh.scale.y = rec.h || 0.5`, `ghostMesh.position.y = ground + ghostLift + rec.h / 2`), so the placement ghost box now matches the real mesh height for all three pieces. Collision (`getCollisionRects`, `validate`) uses the w/d footprint only; selection/interaction (`findPieceAt`, `selectAt`, `player-in-footprint`) uses the w/d footprint only; save/load (`serializePiece`, `normalizePiece`, `load`) stores `{t,x,y,r,hp,tier}` and does not store `h`; `base_build.js` and `game.js` `listTypes()` readers use label/cost/hp/tier only; no test hard-codes the old heights (`tests/test_economy_data.py` checks `h > 0` only). `web/base.js`, `web/game.js`, `index.html`, `models/` and `models/README.md` were not edited.
- Skills: `pstack-agent-direction` (read critic P1-2, grep every height consumer before editing, data-only fix, proof by running tests); `game-ui-ux` not triggered because the ghost shape/size logic is unchanged (only the data value changes).
- Tests: `python3 -m pytest tests -q` -> 90 passed, 1 skipped (Kenney pack).
- Not verified: live browser placement ghost height for the three pieces; real-phone frame rate; live Pages deploy (branch not merged); the mesh heights were taken from the critic audit P1-2 (GLBs/specs not modified by this branch).

## Spec fix: `base-water-collector` funnel P0 + spigot gap (branch `model/spec-water-collector-fix`)

- Branch `model/spec-water-collector-fix`, created off `feat/rogersville-skate-world` at `ff3a24a`; one PR against `feat/rogersville-skate-world`; never pushed to base, never merged. Files: `models/specs/base-water-collector.md` + this `COORDINATION.md` line only. No tri-count table or Done-when Budget line edits, no `models/README.md`, `data/` or builder edits.
- `Funnel` row is now rim-up: `0.78 × 0.24 × 0.78` at `0, 0.98, 0` (Ø0.78 m open rim at y 1.06–1.10, Ø0.14 m throat at y 0.86 entering the barrel top at y 0.90). `Funnel_Hoop` row stays `0.78 × 0.04 × 0.78` at `0, 1.08, 0` and is now seated on the rim edge (same Ø0.78 m radius, y 1.06–1.10, no gap/background under it). `Spigot_Handle` moved to `0, 0.36, -0.44` (y 0.34–0.38) so its bottom touches the spigot top at y 0.34. Header Bounds/Collision/Done-when stay `x -0.50..0.50, y 0.00..1.10, z -0.50..0.50 m`; tri sums stay 804 paint / 804 ink / 1,608 total (18 hull, 0 detail). Size, Collision/use, Sheet traps and Done-when text updated; palette/chrome lines kept.
- Proof: `python3 tools/check_model_spec.py models/specs/base-water-collector.md` -> `PASS base-water-collector` / `1/1 specs pass`; full checker `57/57 specs pass`. Not verified: Blender rebuild/GLB/render (owned by the Blender lane), in-game placement, sheet match (`refs/base_pieces_sheet.webp` absent).
