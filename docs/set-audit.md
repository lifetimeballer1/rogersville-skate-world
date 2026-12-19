# Whole-set model audit - base `42ee02f9`

Base: `feat/rogersville-skate-world` @ `42ee02f9909594985185e49d99865679cbdc3809` (PR #95, raider-night-c merged).  
Date: 2026-12-19. Branch: `audit/set-audit`. Docs and renders only; no model or web file changed.
Decisions update 2026-12-19: branch `docs/set-audit-decisions` off base `dccb1232b635793d9e3d7520b606a1ce68524b99` (PR #257 merged). Section 7 records the owner decisions; the prop count (9), the ref-sheet rule, the STYLE draw-call rule, the T2 list and the tier cells are updated. No GLB changed.

Skills used: **gamedev-craft-visual-readability** (phone-scale day/night contact sheets, value bands, silhouette and outline reads), **create-game-assets** (GLB structure, atlas, ink hull, palette and ref-sheet checks), **pstack-agent-direction** (one named owner per redo, evidence before verdict, redo order in the report).

## 0. Short answer

- The 91-model set splits into **62 new repaint GLBs** (ink hull `#2A1C14`, one painted atlas, roughness 0.95, specular 0.20, 3-step `Col`) and **29 older builds** (flat multi-material colour, no atlas, no ink hull, specular 0.44, double-sided, 26-253 draws). The old builds are the blend break, not the ink-and-paint set.
- The 28 finished assets (16 buildings, 9 props/placeables, 3 raiders) hold together in day and night. The first break is **everything the player rides**: 11 of 12 vehicles are old builds (only `police-cruiser` is new style). Then the **base house kit** (4 old pieces with red/blue-grey stripe art), then **5 old stock buildings**, **4 old entrance props** and **5 old loot containers**.
- **T1 = 24, T2 = 14, T3 = 53** (91 models), plus the 7 `item-*` pickups in T2 (21 entries in T2 in total). First asset the worker should rebuild: **`pickup`**.

## 1. Method and limits

- Numbers come from parsing every GLB on base `42ee02f9` (`models/<id>/<id>.glb`): bytes, SHA-256 prefix, triangles (paint + ink), draw calls (mesh primitives), materials, ink material colour (linear `#060302` = sRGB `#2A1C14`), roughness, metallic, `KHR_materials_specular`, `doubleSided`, `COLOR_0` steps, and the embedded PNG atlas (PIL luma over alpha>8 pixels, mean RGB, saturation, hue mix).
- Lineup renders load the real GLBs in three.js r169 + GLTFLoader from `web/` (`renders/set-audit/harness.html`, asset list in `renders/set-audit/sheets.json`). Light is the in-game grade from `web/visual_grade.js`: **day = Noon** (sun `#ffd2a0` 3.25, hemi `#aeb8b8`/`#6f6758` 0.48, sky `#d8cdb2`, exposure 0.94), **night = Night** (sun `#b4c6da` 1.74, hemi `#6d8098`/`#47545f` 1.26, sky `#10202f`, exposure 0.97), ACESFilmic tone mapping as in `web/game.js`. Camera is 3/4 front-left; the sun key is placed front-left-high so the sheet reads the front. The world post stack (saturation, vignette, bloom, grain, fog) is **not** applied.
- Every sheet is a 390 px wide PNG at `renders/set-audit/<group>-{day,night}.png`: buildings, props, raiders, stock-buildings, riders, base, base-kit, vehicles, loot, old-props, items.
- Not measured from the GLB: ink hull thickness in metres (a baked inverted hull carries no thickness value). Thickness is checked against the class tables in `models/STYLE_BLENDER.md` and the per-model specs, not re-derived here. No Blender exists in this VM, so no armature pose or 390x844 in-game HUD capture was taken; the raider verdicts stay as merged (10/10, 10/10, 8/10 merged).
- Ref sheets: repo `refs/` holds 13 `.webp` sheets. Drive Refs holds the `roger-*-ref-sheet.webp` set; sheets were checked by exact file name in Drive, and four were downloaded and viewed (`roger-vehicles`, `roger-loot-containers`, `roger-base-pieces`, `roger-bank-the-vault`).

## 2. Inventory of all models on base `42ee02f9`

The manifest holds 98 entries = 91 models (buildings, props, placeables, raiders, riders, base, base kit, vehicles, loot, entrance props) + 7 `item-*` pickups. 108 GLB files exist on base (98 primary + 10 tier variant GLBs: `base-barricade-t2/t3` and `base-door/floor/roof/wall-t2/t3`).

### Buildings rebuilt against ref sheets (16)

| # | id | GLB path | bytes | tris | draws / mats | atlas luma (PIL) | atlas / mat colour | build | last pass | tier |
|---|---|---|---:|---:|---|---:|---|---|---|---|
| 1 | `bank-the-vault` | `models/bank-the-vault/bank-the-vault.glb` | 492,732 | 5,936 | 2 / 2 | 107.1 | RGB 113/107/93, S 0.24 | new repaint | ref rebuild 2026-12-18 | **T3** |
| 2 | `beacon-tower` | `models/beacon-tower/beacon-tower.glb` | 697,464 | 8,216 | 2 / 2 | 88.5 | RGB 99/86/74, S 0.29 | new repaint | ref rebuild 2026-12-17 | **T3** |
| 3 | `bridge-broken-span` | `models/bridge-broken-span/bridge-broken-span.glb` | 712,224 | 8,708 | 2 / 2 | 101.9 | RGB 109/101/88, S 0.28 | new repaint | ref rebuild 2026-12-17 | **T3** |
| 4 | `cemetery-the-stones` | `models/cemetery-the-stones/cemetery-the-stones.glb` | 959,552 | 11,612 | 2 / 2 | 92.5 | RGB 100/93/73, S 0.30 | new repaint | ref rebuild 2026-12-17 | **T3** |
| 5 | `country-church` | `models/country-church/country-church.glb` | 978,240 | 11,960 | 2 / 2 | 101.1 | RGB 106/101/88, S 0.28 | new repaint | ref rebuild 2026-12-17 | **T3** |
| 6 | `farm-the-orchard` | `models/farm-the-orchard/farm-the-orchard.glb` | 990,440 | 11,996 | 2 / 2 | 98.4 | RGB 114/96/72, S 0.38 | new repaint | ref rebuild 2026-12-17 | **T3** |
| 7 | `farmhouse` | `models/farmhouse/farmhouse.glb` | 690,816 | 8,432 | 2 / 2 | 87.0 | RGB 94/86/74, S 0.27 | new repaint | ref rebuild 2026-12-17 | **T3** |
| 8 | `lake-the-shallows` | `models/lake-the-shallows/lake-the-shallows.glb` | 877,284 | 10,484 | 2 / 2 | 86.7 | RGB 97/85/69, S 0.34 | new repaint | ref rebuild 2026-12-17 | **T3** |
| 9 | `library-the-archive` | `models/library-the-archive/library-the-archive.glb` | 837,952 | 10,192 | 2 / 2 | 105.6 | RGB 115/104/86, S 0.31 | new repaint | ref rebuild 2026-12-18 | **T3** |
| 10 | `redrock-fuel` | `models/redrock-fuel/redrock-fuel.glb` | 754,784 | 10,336 | 2 / 2 | 93.3 | RGB 101/91/85, S 0.25 | new repaint | ref rebuild 2026-12-17 | **T2** |
| 11 | `school-gym-the-gym` | `models/school-gym-the-gym/school-gym-the-gym.glb` | 756,568 | 9,308 | 2 / 2 | 90.0 | RGB 95/89/82, S 0.29 | new repaint | ref rebuild 2026-12-17 | **T3** |
| 12 | `sports-complex-the-diamond` | `models/sports-complex-the-diamond/sports-complex-the-diamond.glb` | 1,003,188 | 11,980 | 2 / 2 | 95.7 | RGB 101/95/84, S 0.27 | new repaint | ref rebuild 2026-12-17 | **T3** |
| 13 | `storage-units-the-lockers` | `models/storage-units-the-lockers/storage-units-the-lockers.glb` | 594,380 | 7,220 | 2 / 2 | 101.6 | RGB 108/101/87, S 0.27 | new repaint | ref rebuild 2026-12-17 | **T3** |
| 14 | `survivor-camp` | `models/survivor-camp/survivor-camp.glb` | 671,920 | 7,976 | 2 / 2 | 86.2 | RGB 95/85/72, S 0.29 | new repaint | ref rebuild 2026-12-17 | **T3** |
| 15 | `town-hall` | `models/town-hall/town-hall.glb` | 665,772 | 9,280 | 2 / 2 | 107.1 | RGB 117/104/95, S 0.29 | new repaint | ref rebuild 2026-12-17 | **T3** |
| 16 | `base-house` | `models/base-house/base-house.glb` | 492,468 | 5,616 | 2 / 2 | 137.4 | RGB 150/136/112, S 0.28 | new repaint | ref rebuild 2026-12-16 | **T3** |

### Props and placeables rebuilt against ref sheets (9)

| # | id | GLB path | bytes | tris | draws / mats | atlas luma (PIL) | atlas / mat colour | build | last pass | tier |
|---|---|---|---:|---:|---|---:|---|---|---|---|
| 1 | `garden-plot` | `models/garden-plot/garden-plot.glb` | 236,644 | 3,160 | 2 / 2 | 98.7 | RGB 109/98/75, S 0.33 | new repaint | ref rebuild 2026-12-18 | **T3** |
| 2 | `workbench-crafting` | `models/workbench-crafting/workbench-crafting.glb` | 256,316 | 3,360 | 2 / 2 | 102.1 | RGB 114/100/81, S 0.30 | new repaint | ref rebuild 2026-12-18 | **T3** |
| 3 | `prop-board-stack` | `models/prop-board-stack/prop-board-stack.glb` | 142,428 | 1,920 | 2 / 2 | 101.8 | RGB 114/100/82, S 0.29 | new repaint | ref rebuild 2026-12-18 | **T3** |
| 4 | `prop-wood-crate` | `models/prop-wood-crate/prop-wood-crate.glb` | 210,040 | 2,568 | 2 / 2 | 118.6 | RGB 134/116/94, S 0.30 | new repaint | ref rebuild 2026-12-18 | **T3** |
| 5 | `prop-tarped-crate` | `models/prop-tarped-crate/prop-tarped-crate.glb` | 160,712 | 1,976 | 2 / 2 | 106.9 | RGB 111/111/73, S 0.35 | new repaint | ref rebuild 2026-12-18 | **T3** |
| 6 | `prop-sandbag-stack` | `models/prop-sandbag-stack/prop-sandbag-stack.glb` | 226,172 | 2,832 | 2 / 2 | 162.3 | RGB 182/160/124, S 0.32 | new repaint | ref rebuild 2026-12-18 | **T2** |
| 7 | `prop-steel-drum` | `models/prop-steel-drum/prop-steel-drum.glb` | 139,768 | 1,912 | 2 / 2 | 77.2 | RGB 71/80/83, S 0.18 | new repaint | ref rebuild 2026-12-18 | **T2** |
| 8 | `prop-floodlight` | `models/prop-floodlight/prop-floodlight.glb` | 161,196 | 1,912 | 2 / 2 | 93.3 | RGB 90/95/95, S 0.17 | new repaint | ref rebuild 2026-12-18 | **T3** |
| 9 | `prop-planter-box` | `models/prop-planter-box/prop-planter-box.glb` | 161,684 | 1,984 | 2 / 2 | 99.3 | RGB 110/98/76, S 0.32 | new repaint | ref rebuild 2026-12-18 | **T3** |

### Night raiders (3)

| # | id | GLB path | bytes | tris | draws / mats | atlas luma (PIL) | atlas / mat colour | build | last pass | tier |
|---|---|---|---:|---:|---|---:|---|---|---|---|
| 1 | `raider-night` | `models/raider-night/raider-night.glb` | 636,532 | 8,464 | 5 / 2 | 86.8 | RGB 93/86/75, S 0.21 | new repaint | raider pass 2026-12-18 | **T3** |
| 2 | `raider-night-b` | `models/raider-night-b/raider-night-b.glb` | 558,472 | 7,024 | 5 / 2 | 81.3 | RGB 84/81/73, S 0.19 | new repaint | raider pass 2026-12-18 | **T3** |
| 3 | `raider-night-c` | `models/raider-night-c/raider-night-c.glb` | 564,880 | 7,048 | 5 / 2 | 82.6 | RGB 83/83/78, S 0.28 | new repaint | raider pass 2026-12-18 | **T3** |

### Stock buildings styled but not ref-rebuilt, plus old builds (21)

| # | id | GLB path | bytes | tris | draws / mats | atlas luma (PIL) | atlas / mat colour | build | last pass | tier |
|---|---|---|---:|---:|---|---:|---|---|---|---|
| 1 | `apartment-block` | `models/apartment-block/apartment-block.glb` | 953,472 | 11,432 | 2 / 2 | 107.2 | RGB 122/104/86, S 0.31 | new repaint | style pass 2026-12-16 | **T3** |
| 2 | `char-and-grill` | `models/char-and-grill/char-and-grill.glb` | 873,636 | 10,068 | 2 / 2 | 110.5 | RGB 134/103/85, S 0.36 | new repaint | style pass 2026-12-15 | **T2** |
| 3 | `commercial-storefront` | `models/commercial-storefront/commercial-storefront.glb` | 791,232 | 8,848 | 2 / 2 | 114.7 | RGB 133/110/92, S 0.32 | new repaint | style pass 2026-12-16 | **T3** |
| 4 | `cypress-savings-bank` | `models/cypress-savings-bank/cypress-savings-bank.glb` | 976,756 | 11,880 | 2 / 2 | 113.1 | RGB 129/110/87, S 0.34 | new repaint | style pass 2026-12-15 | **T3** |
| 5 | `deli-mile` | `models/deli-mile/deli-mile.glb` | 965,320 | 11,256 | 2 / 2 | 122.1 | RGB 130/122/104, S 0.26 | new repaint | style pass 2026-12-15 | **T3** |
| 6 | `garage-shed` | `models/garage-shed/garage-shed.glb` | 629,476 | 7,652 | 2 / 2 | 116.8 | RGB 130/114/98, S 0.26 | new repaint | style pass 2026-12-15 | **T3** |
| 7 | `high-school` | `models/high-school/high-school.glb` | 988,824 | 11,488 | 2 / 2 | 102.6 | RGB 121/97/82, S 0.33 | new repaint | style pass 2026-12-16 | **T3** |
| 8 | `lakeside-cabin` | `models/lakeside-cabin/lakeside-cabin.glb` | 882,920 | 10,808 | 2 / 2 | 112.0 | RGB 126/109/91, S 0.31 | new repaint | style pass 2026-12-15 | **T3** |
| 9 | `metal-barn` | `models/metal-barn/metal-barn.glb` | 883,544 | 10,784 | 2 / 2 | 105.1 | RGB 121/101/84, S 0.34 | new repaint | style pass 2026-12-15 | **T3** |
| 10 | `mobile-home` | `models/mobile-home/mobile-home.glb` | 547,736 | 6,332 | 2 / 2 | 113.3 | RGB 124/112/91, S 0.30 | new repaint | style pass 2026-12-15 | **T3** |
| 11 | `orchard-coop-stand` | `models/orchard-coop-stand/orchard-coop-stand.glb` | 416,236 | 9,018 | 253 / 11 | none (flat) | mats RGB 143/117/88, S 0.41 | older build | older build (2026-12-15) | **T1** |
| 12 | `park-pavilion` | `models/park-pavilion/park-pavilion.glb` | 782,468 | 10,052 | 2 / 2 | 119.1 | RGB 132/117/96, S 0.32 | new repaint | style pass 2026-12-15 | **T3** |
| 13 | `pinewood-outlet` | `models/pinewood-outlet/pinewood-outlet.glb` | 1,038,052 | 11,788 | 2 / 2 | 107.2 | RGB 119/105/87, S 0.30 | new repaint | style pass 2026-12-16 | **T3** |
| 14 | `self-storage` | `models/self-storage/self-storage.glb` | 1,017,328 | 11,832 | 2 / 2 | 112.2 | RGB 123/109/98, S 0.28 | new repaint | style pass 2026-12-16 | **T3** |
| 15 | `shoals-tire-and-wheel` | `models/shoals-tire-and-wheel/shoals-tire-and-wheel.glb` | 405,020 | 4,544 | 2 / 2 | 109.9 | RGB 123/107/91, S 0.25 | new repaint | style pass 2026-12-15 | **T3** |
| 16 | `sombrero-express` | `models/sombrero-express/sombrero-express.glb` | 561,824 | 6,780 | 2 / 2 | 113.2 | RGB 131/109/87, S 0.31 | new repaint | style pass 2026-12-15 | **T3** |
| 17 | `sunshine-car-wash` | `models/sunshine-car-wash/sunshine-car-wash.glb` | 1,030,428 | 11,680 | 2 / 2 | 130.2 | RGB 144/128/105, S 0.28 | new repaint | style pass 2026-12-15 | **T2** |
| 18 | `fire-station` | `models/fire-station/fire-station.glb` | 349,856 | 4,964 | 155 / 10 | none (flat) | mats RGB 137/102/89, S 0.33 | older build | older build (2026-12-15) | **T1** |
| 19 | `fishing-pier` | `models/fishing-pier/fishing-pier.glb` | 277,260 | 4,980 | 56 / 11 | none (flat) | mats RGB 126/114/89, S 0.30 | older build | older build (2026-12-15) | **T1** |
| 20 | `public-library` | `models/public-library/public-library.glb` | 461,848 | 7,182 | 210 / 11 | none (flat) | mats RGB 113/97/78, S 0.35 | older build | older build (2026-12-15) | **T1** |
| 21 | `ranch-house` | `models/ranch-house/ranch-house.glb` | 264,060 | 3,780 | 151 / 11 | none (flat) | mats RGB 136/111/96, S 0.34 | older build | older build (2026-12-15) | **T1** |

### Riders and Hollow (6)

| # | id | GLB path | bytes | tris | draws / mats | atlas luma (PIL) | atlas / mat colour | build | last pass | tier |
|---|---|---|---:|---:|---|---:|---|---|---|---|
| 1 | `rider-a-slate` | `models/rider-a-slate/rider-a-slate.glb` | 1,377,152 | 8,004 | 5 / 2 | 118.7 | RGB 130/116/100, S 0.27 | new repaint | fix pass 1 2026-12-17 | **T3** |
| 2 | `rider-b-flannel` | `models/rider-b-flannel/rider-b-flannel.glb` | 1,467,020 | 18,457 | 5 / 2 | 84.5 | RGB 103/79/62, S 0.49 | new repaint | style pass 2026-12-15 | **T2** |
| 3 | `rider-c-hoodie` | `models/rider-c-hoodie/rider-c-hoodie.glb` | 875,596 | 8,234 | 5 / 2 | 106.6 | RGB 120/103/92, S 0.32 | new repaint | style pass 2026-12-15 | **T3** |
| 4 | `rider-d-workwear` | `models/rider-d-workwear/rider-d-workwear.glb` | 1,203,024 | 11,604 | 5 / 2 | 116.9 | RGB 136/113/86, S 0.36 | new repaint | style pass 2026-12-15 | **T3** |
| 5 | `rider-e-summer` | `models/rider-e-summer/rider-e-summer.glb` | 1,169,056 | 10,292 | 5 / 2 | 132.6 | RGB 145/130/109, S 0.38 | new repaint | style pass 2026-12-15 | **T2** |
| 6 | `hollow-swarm` | `models/hollow-swarm/hollow-swarm.glb` | 1,300,472 | 11,652 | 4 / 2 | 105.0 | RGB 122/101/83, S 0.31 | new repaint | style pass 2026-12-15 | **T3** |

### Base pieces (11)

| # | id | GLB path | bytes | tris | draws / mats | atlas luma (PIL) | atlas / mat colour | build | last pass | tier |
|---|---|---|---:|---:|---|---:|---|---|---|---|
| 1 | `base-barricade` | `models/base-barricade/base-barricade.glb` | 136,780 | 1,424 | 2 / 2 | 98.9 | RGB 122/92/71, S 0.41 | new repaint | base batch 2026-12-16 | **T3** |
| 2 | `base-beacon` | `models/base-beacon/base-beacon.glb` | 162,072 | 1,600 | 2 / 2 | 110.5 | RGB 131/105/85, S 0.37 | new repaint | base batch 2026-12-16 | **T3** |
| 3 | `base-bedroll` | `models/base-bedroll/base-bedroll.glb` | 138,324 | 1,328 | 2 / 2 | 123.3 | RGB 139/122/89, S 0.38 | new repaint | base batch 2026-12-16 | **T3** |
| 4 | `base-board-rack` | `models/base-board-rack/base-board-rack.glb` | 134,152 | 1,296 | 2 / 2 | 105.2 | RGB 123/100/83, S 0.35 | new repaint | base batch 2026-12-16 | **T3** |
| 5 | `base-campfire` | `models/base-campfire/base-campfire.glb` | 173,420 | 1,748 | 2 / 2 | 107.3 | RGB 122/104/85, S 0.33 | new repaint | base batch 2026-12-16 | **T3** |
| 6 | `base-fence` | `models/base-fence/base-fence.glb` | 114,004 | 1,216 | 2 / 2 | 149.9 | RGB 160/150/124, S 0.31 | new repaint | base batch 2026-12-16 | **T2** |
| 7 | `base-garden-plot` | `models/base-garden-plot/base-garden-plot.glb` | 241,904 | 2,444 | 2 / 2 | 108.1 | RGB 122/108/70, S 0.45 | new repaint | base batch 2026-12-16 | **T3** |
| 8 | `base-gate` | `models/base-gate/base-gate.glb` | 142,868 | 1,456 | 2 / 2 | 102.0 | RGB 114/98/90, S 0.30 | new repaint | base batch 2026-12-16 | **T3** |
| 9 | `base-stash` | `models/base-stash/base-stash.glb` | 127,208 | 1,200 | 2 / 2 | 96.9 | RGB 109/95/77, S 0.35 | new repaint | base batch 2026-12-16 | **T3** |
| 10 | `base-water-collector` | `models/base-water-collector/base-water-collector.glb` | 155,680 | 1,600 | 2 / 2 | 116.0 | RGB 120/115/109, S 0.25 | new repaint | base batch 2026-12-16 | **T3** |
| 11 | `base-workbench` | `models/base-workbench/base-workbench.glb` | 191,164 | 2,000 | 2 / 2 | 111.5 | RGB 128/109/83, S 0.37 | new repaint | base batch 2026-12-16 | **T3** |

### Base house kit, old builds (4)

| # | id | GLB path | bytes | tris | draws / mats | atlas luma (PIL) | atlas / mat colour | build | last pass | tier |
|---|---|---|---:|---:|---|---:|---|---|---|---|
| 1 | `base-door` | `models/base-door/base-door.glb` | 93,728 | 1,474 | 38 / 12 | none (flat) | mats RGB 111/94/74, S 0.35 | older build | older build (2026-12-15) | **T1** |
| 2 | `base-floor` | `models/base-floor/base-floor.glb` | 171,100 | 2,794 | 39 / 12 | none (flat) | mats RGB 118/99/78, S 0.36 | older build | older build (2026-12-15) | **T1** |
| 3 | `base-roof` | `models/base-roof/base-roof.glb` | 79,232 | 1,192 | 26 / 11 | none (flat) | mats RGB 131/121/106, S 0.33 | older build | older build (2026-12-15) | **T1** |
| 4 | `base-wall` | `models/base-wall/base-wall.glb` | 79,632 | 1,200 | 26 / 12 | none (flat) | mats RGB 118/99/78, S 0.36 | older build | older build (2026-12-15) | **T1** |

### Vehicles (12)

| # | id | GLB path | bytes | tris | draws / mats | atlas luma (PIL) | atlas / mat colour | build | last pass | tier |
|---|---|---|---:|---:|---|---:|---|---|---|---|
| 1 | `pickup` | `models/pickup/pickup.glb` | 305,576 | 6,220 | 69 / 15 | none (flat) | mats RGB 137/97/81, S 0.45 | older build | older build (2026-12-15) | **T1** |
| 2 | `sedan` | `models/sedan/sedan.glb` | 244,208 | 4,412 | 107 / 12 | none (flat) | mats RGB 145/122/101, S 0.37 | older build | older build (2026-12-15) | **T1** |
| 3 | `suv` | `models/suv/suv.glb` | 336,020 | 5,934 | 175 / 12 | none (flat) | mats RGB 110/102/95, S 0.33 | older build | older build (2026-12-15) | **T1** |
| 4 | `taxi` | `models/taxi/taxi.glb` | 289,388 | 5,162 | 70 / 12 | none (flat) | mats RGB 147/115/84, S 0.38 | older build | older build (2026-12-15) | **T1** |
| 5 | `trail-suv` | `models/trail-suv/trail-suv.glb` | 457,976 | 7,928 | 226 / 13 | none (flat) | mats RGB 121/100/78, S 0.36 | older build | older build (2026-12-15) | **T1** |
| 6 | `farm-pickup` | `models/farm-pickup/farm-pickup.glb` | 433,616 | 7,958 | 83 / 14 | none (flat) | mats RGB 134/114/86, S 0.36 | older build | older build (2026-12-15) | **T1** |
| 7 | `police-cruiser` | `models/police-cruiser/police-cruiser.glb` | 922,912 | 11,308 | 8 / 4 | 106.7 | RGB 125/102/85, S 0.37 | new repaint | style pass 2026-12-16 | **T2** |
| 8 | `bicycle` | `models/bicycle/bicycle.glb` | 212,108 | 4,944 | 96 / 12 | none (flat) | mats RGB 124/118/100, S 0.32 | older build | older build (2026-12-15) | **T1** |
| 9 | `ebike` | `models/ebike/ebike.glb` | 258,372 | 5,774 | 122 / 12 | none (flat) | mats RGB 114/106/91, S 0.30 | older build | older build (2026-12-15) | **T1** |
| 10 | `atv` | `models/atv/atv.glb` | 229,316 | 4,270 | 109 / 13 | none (flat) | mats RGB 116/88/67, S 0.41 | older build | older build (2026-12-15) | **T1** |
| 11 | `longboard` | `models/longboard/longboard.glb` | 171,608 | 3,672 | 69 / 12 | none (flat) | mats RGB 139/107/80, S 0.43 | older build | older build (2026-12-15) | **T1** |
| 12 | `skateboard` | `models/skateboard/skateboard.glb` | 151,836 | 3,010 | 57 / 12 | none (flat) | mats RGB 128/111/88, S 0.40 | older build | older build (2026-12-15) | **T1** |

### Loot containers, old builds (5)

| # | id | GLB path | bytes | tris | draws / mats | atlas luma (PIL) | atlas / mat colour | build | last pass | tier |
|---|---|---|---:|---:|---|---:|---|---|---|---|
| 1 | `loot-crate` | `models/loot-crate/loot-crate.glb` | 218,120 | 3,920 | 91 / 11 | none (flat) | mats RGB 136/119/88, S 0.37 | older build | older build (2026-12-15) | **T2** |
| 2 | `loot-duffel` | `models/loot-duffel/loot-duffel.glb` | 132,396 | 2,788 | 52 / 10 | none (flat) | mats RGB 127/109/78, S 0.38 | older build | older build (2026-12-15) | **T2** |
| 3 | `loot-fridge` | `models/loot-fridge/loot-fridge.glb` | 137,252 | 1,988 | 74 / 12 | none (flat) | mats RGB 165/143/121, S 0.29 | older build | older build (2026-12-15) | **T2** |
| 4 | `loot-fuelcan` | `models/loot-fuelcan/loot-fuelcan.glb` | 98,808 | 1,576 | 40 / 12 | none (flat) | mats RGB 147/102/81, S 0.49 | older build | older build (2026-12-15) | **T2** |
| 5 | `loot-toolbox` | `models/loot-toolbox/loot-toolbox.glb` | 82,304 | 1,132 | 38 / 9 | none (flat) | mats RGB 137/97/79, S 0.41 | older build | older build (2026-12-15) | **T2** |

### Entrance props, old builds (4)

| # | id | GLB path | bytes | tris | draws / mats | atlas luma (PIL) | atlas / mat colour | build | last pass | tier |
|---|---|---|---:|---:|---|---:|---|---|---|---|
| 1 | `prop-bridge-out-board` | `models/prop-bridge-out-board/prop-bridge-out-board.glb` | 83,552 | 1,408 | 53 / 10 | none (flat) | mats RGB 157/131/99, S 0.39 | older build | older build (2026-12-15) | **T1** |
| 2 | `prop-burned-car` | `models/prop-burned-car/prop-burned-car.glb` | 254,180 | 4,010 | 106 / 12 | none (flat) | mats RGB 110/85/68, S 0.32 | older build | older build (2026-12-15) | **T1** |
| 3 | `prop-quarantine-barricade` | `models/prop-quarantine-barricade/prop-quarantine-barricade.glb` | 217,448 | 3,326 | 101 / 12 | none (flat) | mats RGB 142/127/108, S 0.25 | older build | older build (2026-12-15) | **T1** |
| 4 | `prop-town-sign` | `models/prop-town-sign/prop-town-sign.glb` | 182,152 | 2,960 | 104 / 11 | none (flat) | mats RGB 130/122/93, S 0.35 | older build | older build (2026-12-15) | **T1** |

### Item pickups on base, outside the 91 (7); in T2 by owner decision (section 7)

| # | id | GLB path | bytes | tris | draws / mats | atlas luma (PIL) | atlas / mat colour | build | last pass | tier |
|---|---|---|---:|---:|---|---:|---|---|---|---|
| 1 | `item-food` | `models/item-food/item-food.glb` | 87,992 | 2,308 | 44 / 12 | none (flat) | mats RGB 167/142/118, S 0.29 | older build | older build (2026-12-15) | **T2** |
| 2 | `item-fuel` | `models/item-fuel/item-fuel.glb` | 67,420 | 1,020 | 31 / 8 | none (flat) | mats RGB 135/119/88, S 0.39 | older build | older build (2026-12-15) | **T2** |
| 3 | `item-meds` | `models/item-meds/item-meds.glb` | 82,824 | 1,766 | 45 / 12 | none (flat) | mats RGB 134/125/96, S 0.34 | older build | older build (2026-12-15) | **T2** |
| 4 | `item-parts` | `models/item-parts/item-parts.glb` | 92,764 | 2,134 | 44 / 11 | none (flat) | mats RGB 121/102/91, S 0.33 | older build | older build (2026-12-15) | **T2** |
| 5 | `item-scrap` | `models/item-scrap/item-scrap.glb` | 64,568 | 1,804 | 32 / 11 | none (flat) | mats RGB 132/110/90, S 0.41 | older build | older build (2026-12-15) | **T2** |
| 6 | `item-water` | `models/item-water/item-water.glb` | 65,532 | 1,900 | 41 / 12 | none (flat) | mats RGB 133/124/113, S 0.28 | older build | older build (2026-12-15) | **T2** |
| 7 | `item-wood` | `models/item-wood/item-wood.glb` | 85,956 | 1,948 | 36 / 9 | none (flat) | mats RGB 143/122/96, S 0.32 | older build | older build (2026-12-15) | **T2** |

### Variant GLBs (not separate assets)

| id | GLB path | bytes | tris | draws / mats | atlas luma | build |
|---|---|---:|---:|---|---:|---|
| `base-barricade-t2` | `models/base-barricade/base-barricade-t2.glb` | 137,332 | 1,424 | 2 / 2 | 106.4 | new repaint |
| `base-barricade-t3` | `models/base-barricade/base-barricade-t3.glb` | 137,348 | 1,424 | 2 / 2 | 115.2 | new repaint |
| `base-door-t2` | `models/base-door/base-door-t2.glb` | 93,900 | 1,474 | 38 / 12 | none (flat) | older build |
| `base-door-t3` | `models/base-door/base-door-t3.glb` | 93,896 | 1,474 | 38 / 12 | none (flat) | older build |
| `base-floor-t2` | `models/base-floor/base-floor-t2.glb` | 171,288 | 2,794 | 39 / 12 | none (flat) | older build |
| `base-floor-t3` | `models/base-floor/base-floor-t3.glb` | 171,280 | 2,794 | 39 / 12 | none (flat) | older build |
| `base-roof-t2` | `models/base-roof/base-roof-t2.glb` | 79,292 | 1,192 | 26 / 11 | none (flat) | older build |
| `base-roof-t3` | `models/base-roof/base-roof-t3.glb` | 79,292 | 1,192 | 26 / 11 | none (flat) | older build |
| `base-wall-t2` | `models/base-wall/base-wall-t2.glb` | 79,820 | 1,200 | 26 / 12 | none (flat) | older build |
| `base-wall-t3` | `models/base-wall/base-wall-t3.glb` | 79,812 | 1,200 | 26 / 12 | none (flat) | older build |

## 3. Lineup sheets (390 px wide, in-game light, day and night)

All files are on the branch under `renders/set-audit/`. Labels show `N` = new repaint or `OLD`, draws, and atlas luma `L`.

### Buildings rebuilt against ref sheets (16)

Day: ![buildings day](renders/set-audit/buildings-day.png)

Night: ![buildings night](renders/set-audit/buildings-night.png)

### Props and placeables rebuilt against ref sheets (9)

Day: ![props day](renders/set-audit/props-day.png)

Night: ![props night](renders/set-audit/props-night.png)

### Night raiders (3)

Day: ![raiders day](renders/set-audit/raiders-day.png)

Night: ![raiders night](renders/set-audit/raiders-night.png)

### Stock buildings styled but not ref-rebuilt, plus old builds (21)

Day: ![stock-buildings day](renders/set-audit/stock-buildings-day.png)

Night: ![stock-buildings night](renders/set-audit/stock-buildings-night.png)

### Riders and Hollow (6)

Day: ![riders day](renders/set-audit/riders-day.png)

Night: ![riders night](renders/set-audit/riders-night.png)

### Base pieces (11)

Day: ![base day](renders/set-audit/base-day.png)

Night: ![base night](renders/set-audit/base-night.png)

### Base house kit, old builds (4)

Day: ![base-kit day](renders/set-audit/base-kit-day.png)

Night: ![base-kit night](renders/set-audit/base-kit-night.png)

### Vehicles (12)

Day: ![vehicles day](renders/set-audit/vehicles-day.png)

Night: ![vehicles night](renders/set-audit/vehicles-night.png)

### Loot containers, old builds (5)

Day: ![loot day](renders/set-audit/loot-day.png)

Night: ![loot night](renders/set-audit/loot-night.png)

### Entrance props, old builds (4)

Day: ![old-props day](renders/set-audit/old-props-day.png)

Night: ![old-props night](renders/set-audit/old-props-night.png)

### Item pickups (outside the 91; now in T2 redo program)

Day: ![items day](renders/set-audit/items-day.png)

Night: ![items night](renders/set-audit/items-night.png)

Reproduce: serve the repo root over HTTP and open `renders/set-audit/harness.html`; in the console run `window.__render("buildings","buildings")` (same for each group key in `sheets.json`).

## 4. Palette, value, ink, material and light drift

### 4.1 Build split (measured)

- **62 new repaint**: 61 with 2 draws / 2 materials (`ink` + `mat_<id>`), 1024 atlas, roughness 0.95, metallic 0, specular 0.20, `doubleSided: false`, 3-step `Col` (1.0,1.0,1.0 / 0.80,0.75,0.68 / 0.56,0.46,0.38). Plus `police-cruiser` (new pipeline, 8 draws / 4 materials: adds glass and taillight), and the 9 rigged characters (raiders, riders, hollow-swarm: 4-5 draws, 1024 or 512 atlas, 19 bones, 17 clips).
- **29 older builds** in the 91: 11 vehicles, 4 base-kit pieces, 5 stock buildings, 4 entrance props, 5 loot containers. All have **no ink hull, no atlas, no `COLOR_0`**, **specular 0.44**, `doubleSided: true`, per-part materials (9-15 mats), roughness 0.74-0.97, 26-253 draws. Draw counts alone: these 29 GLBs cost **2,796 draws**; as new repaints at 2 draws each they would cost 58.
- **7 `item-*` pickups** (outside the 91) are also older builds (31-45 draws, 8-12 mats, specular 0.44, no ink). By owner decision (section 7) they join the redo program at the start of T2, under the same new-repaint rules.

### 4.2 Ink

- Every new repaint GLB carries `ink` with base colour linear `(0.023, 0.012, 0.007)` = sRGB **`#2A1C14`**, roughness 1.0, specular 0, `doubleSided: false`. No new GLB deviates.
- **29 of 91 GLBs have no ink hull at all** (the older builds). This is the largest single break of the style: `models/STYLE_BLENDER.md` requires a baked `_ink` hull on vehicles (0.014 m), buildings (0.030 m, landmarks 0.050 m), entrance props (0.008 m) and loot (0.004 m).
- Character rule 0.012 m: raiders hold the 0.012 m hull (prior audits), riders ship with a baked hull on the new-model path (`enhanceModelLook` adds rim/lift only, no second outline).

### 4.3 Value band (atlas luma, PIL)

- 61 two-draw new assets: min **77.2** (`prop-steel-drum`), median **106.6**, max **162.3** (`prop-sandbag-stack`).

| Asset | Atlas luma | Read | Fix |
|---|---:|---|---|
| `prop-sandbag-stack` | 162.3 | Washed near-white bags (RGB 182/160/124); brightest prop, reads as a light block beside `garden-plot` (98.7) and `workbench-crafting` (102.1); at night it stays the brightest thing in the props line | Paint bags in canvas `#B59E78` / dark `#7C6A4E` / cream `#D6C3A3`; target atlas luma 120-130; keep ink on bag seams and folds |
| `base-fence` | 149.9 | Palest base piece by 27+ luma (RGB 160/150/124); top rail reads cream in night sheet while all other base pieces sit at 96.9-123.3 | Darken posts and rails to weathered timber (`#6A5040` / `#43332A` lightened to planks); target luma 112-120; keep the black patch and wire |
| `prop-steel-drum` | 77.2 | Darkest new asset; RGB 71/80/83; at night it reads near-black next to `prop-wood-crate` (119) and `prop-tarped-crate` (107) | Lift blue-grey metal about +16 luma (target 92-96) toward `#8B939C`/`#56606A`; keep ribs and label plate readable |
| `sunshine-car-wash` | 130.2 | Brightest building (RGB 144/128/105); pale walls glow at night while neighbours hold blue-grey | Tone wall paint and trim down about 10% to luma 115-118; keep roof edge and sign light |
| `char-and-grill` | 110.5 | Atlas has **31% saturated pixels (S>0.55), 100% in the red band**; red roof and awning read loud at night beside `deli-mile` (122.1) and `cypress-savings-bank` (113.1) | Move walls and roof to wood/brick base tones; keep saturated red on awnings, sign and trim only (accents <= 10%) |
| `redrock-fuel` | 93.3 | Atlas is in band, but the 24 x 16 m concrete apron is the largest pale slab in the set and reads bright blue-white in the night sheet | Drop apron concrete about 12-15% (weathered concrete, luma ~100) and keep the canopy/pumps light |
| `rider-b-flannel` | 84.5 | Darkest rider (RGB 103/79/62), S 0.49, 19% near-black atlas pixels, 35% saturated pixels; big red pack reads loud next to Riders A/C/D | Rebuild on the rider-a ink-and-paint base: lift the dark side, move pack to rust/brick `#984436`/`#6A2E25`, keep flannel pattern as 2-step red/ink bands; target luma 100-110 |
| `rider-e-summer` | 132.6 | Palest rider (RGB 145/130/109); shirt reads near-white next to Rider A (118.7) | Lower shirt and shorts to canvas/denim mid steps; target luma 115-120 |

Other new assets inside the band (T3): done buildings 86-137 (`base-house` 137.4 is the intentional cream landmark; `survivor-camp` 86.2, `farmhouse` 87.0 the low end), stock buildings 102.6-130.2, base pieces 96.9-149.9, raiders 81.3-86.8 (approved), riders a/c/d 106.6-118.7, `hollow-swarm` 105.

### 4.4 Older builds: flat colour and saturation drift

- Vehicle material base colours (linear converted to sRGB): `pickup` body `#3E6B8C` with rust `#B45F49`, `suv` `#5E7482`/`#435661` with `#A15E38`, `taxi` `#C9993E` with `#8A4A3A`, `farm-pickup` `#5C7350`/`#6E8660`, `atv` `#A94A30`, `longboard` `#A45A3A`, `skateboard` `#C46B3D`. Mean material saturation is 0.30-0.45, each part is one flat colour, and with no atlas, no vertex-colour dark step and specular 0.44 the fills render as flat plastic blocks. They do not match the muted palette in STYLE section 3 or `roger-vehicles-ref-sheet.webp` (muted cream pickup, sage sedan, olive bicycle, rust accents).
- The **vehicles ref sheet** itself is ink-and-paint (ink outlines, matte, palette swatches `#E9E1CF`, `#B8864A`, `#5D5643`, `#C8694A`, `#26231F`). The 11 old vehicle GLBs do not follow it. `police-cruiser` is the only vehicle that does.
- Base kit `base-roof` and `base-wall` use saturated red, cream and blue-grey stripes that exist nowhere in the new palette (`#8B959A` light, `#5E6A70`, red `#8A4026`).
- Old stock buildings carry flat cream/red fills without ink or painted value steps: `fire-station` (cream), `ranch-house` (red/cream), `orchard-coop-stand` (red/yellow), `public-library` (pale columns), `fishing-pier` (dark flat brown). In the night sheet all five hold harder, brighter fills than the new buildings and no dark contour.
- Old entrance props split the value range: `prop-quarantine-barricade` (mat mean V 144, pale cream) and `prop-town-sign` (136) are the palest large props; `prop-burned-car` (111, 106 draws) reads as a near-black shape.

### 4.5 Materials, specular, draw calls, vertex colour

- New paint material: roughness 0.95, metallic 0, `KHR_materials_specular` 0.20 (= Specular IOR 0.10), single-sided, one atlas. No new GLB deviates.
- Old builds: **specular 0.44** (all 29), metallic 0, roughness 0.74-0.97 per part, `doubleSided: true` on every material, no texture. The 0.44 specular is the plastic sheen that STYLE section 2 forbids and is visible as hard highlights on old vehicles in the night sheet.
- Draw call / material limits (STYLE section 5, updated 2026-12-19 by owner decision): every new build gates at **3 draws / 2 materials**; vehicles fuse wheels and small parts into the same two materials. Characters (riders, raiders, Hollow) have a written **gear waiver: 5 draws / 2 materials** (raiders and riders ship 5 draws / 2 materials; `hollow-swarm` ships 4 draws / 2 materials). `police-cruiser` measures **8 draws / 4 materials** (extra glass and taillight materials, four wheel nodes): it **fails** the gate and moves to T2 for a draw-fusion pass.
- `COLOR_0` present on every new repaint (3 steps after full-vertex check; `base-*` and buildings included). Old builds have no vertex colour attribute.

### 4.6 Lighting that makes one asset stand out

- **Night is the harsh test**: at Night (hemi 1.26, moon 1.74, exposure 0.97) the old builds stay saturated (taxi yellow, suv blue, pickup red, farm-pickup green, atv red-orange) and the flat pale fills glow (`fire-station`, `public-library`, `orchard-coop-stand`, `prop-quarantine-barricade`, `prop-town-sign`).
- New assets with large pale ground slabs (`redrock-fuel` apron, `sunshine-car-wash` bay, `base-house` cream walls) read brightest at night; `base-house` is intended as the lit home, the other two are not.
- The three raiders stay in a tight band (atlas luma 81.3-86.8) and read as one group at night. Raider A carries slightly warmer accents (lamp, mitts) - P3 only, already logged.
- Dark assets (`prop-steel-drum`, `prop-burned-car`, `rider-b-flannel` pack) lose form at night on this light; lifting their mid step is enough, do not change the light presets.

## 5. Ref-sheet check

Owner decision 2026-12-19: every model uses its own reference sheet from the Drive Refs folder. Any sheet that exists for a model may be used, and it is cited in that model's spec when used.

| Asset group | Ref sheet found | Check |
|---|---|---|
| Done buildings (16) | 11 repo `refs/` (bank-the-vault, beacon-tower, bridge-broken-span, cemetery-the-stones, farm-the-orchard, lake-the-shallows, library-the-archive, school-gym-the-gym, sports-complex-the-diamond, storage-units-the-lockers) + base-house; country-church, farmhouse, lakeside-cabin, redrock-fuel, town-hall, survivor-camp use concept art or a Drive sheet | Built and reviewed in their own rounds; values and ink hold together in the buildings sheets. Country-church, farmhouse, lakeside-cabin, redrock-fuel, town-hall, survivor-camp have no repo ref sheet; Drive sheets exist for redrock-fuel, town-hall, survivor-camp, and church-first-light (not cited by the specs) |
| Props/placeables (9) | garden-plot, workbench-crafting repo `refs/`; 7 `prop-*` from Drive `roger-night-raid-ref-sheet.webp` §03/§10 | Match the sheets in shape and palette; value outliers are `prop-sandbag-stack` and `prop-steel-drum` (section 4.3) |
| Raiders (3) | Drive `roger-night-raid-ref-sheet.webp` §06, `roger-raider-ref-sheet.webp`, `roger-raider-variants-ref-sheet.webp` | Hold their refs and the 10/10, 10/10, 8/10 verdicts; P3 items only |
| Riders (5), Hollow (1) | rider-a-slate: repo `refs/roger-player-model-ref-sheet.webp`; hollow-swarm: Drive hollow sheets; rider-b..e: **no own sheet** | rider-a and hollow hold; rider-b (too dark, loud pack) and rider-e (too pale) drift in value; rider-c/d read fine |
| Stock new buildings (16) | only high-school, apartment-block, mobile-home, shoals-tire-and-wheel, sunshine-car-wash, redrock-fuel, town-hall have a matching Drive sheet; **no sheet found** for char-and-grill, commercial-storefront (strip sheet only), deli-mile, garage-shed, lakeside-cabin, metal-barn, park-pavilion, pinewood-outlet, self-storage, sombrero-express | These 16 were styled, not rebuilt against a sheet. 10 have concept art only. They hold the ink-and-paint look; value outliers in section 4.3 |
| Old stock buildings (5) | fire-station: Drive `roger-fire-station-ref-sheet.webp`; **no sheet** for fishing-pier, public-library, ranch-house, orchard-coop-stand | All five fail their own look rule: no ink hull, flat fills, no painted steps. `cypress-savings-bank` is a superseded id for The Vault |
| Base pieces (11) | Drive `roger-base-pieces-ref-sheet.webp` (repo `refs/base_pieces_sheet.webp` is absent) | Shape and ink match; `base-fence` is too pale |
| Base kit (4) | **no sheet found** (house kit is not on the base-pieces sheet) | Old builds; no ink or atlas; stripe art does not match base-house or the base-pieces sheet |
| Vehicles (12) | Drive `roger-vehicles-ref-sheet.webp` (+ `roger-pickup-trucks-ref-sheet.webp`); police-cruiser: Drive `roger-police-car-ref-sheet.webp` | police-cruiser matches; the 11 old vehicles do not (section 4.4) |
| Loot (5) | Drive `roger-loot-containers-ref-sheet.webp` | Old flat builds; palette close to the sheet (cream/brick/olive/rust), ink and painted steps missing |
| Entrance props (4) | prop-town-sign: Drive `roger-welcome-town-sign-ref-sheet.webp`; **no sheet** for bridge-out-board, burned-car, quarantine-barricade | Old builds; no ink; washed pale (barricade, sign, board) or near-black (burned car) |

### Assets with no ref sheet found (repo `refs/` or Drive Refs)

- **In the 91 (25):** `base-door`, `base-floor`, `base-house`, `base-roof`, `base-wall`, `char-and-grill`, `cypress-savings-bank`, `deli-mile`, `fishing-pier`, `garage-shed`, `metal-barn`, `orchard-coop-stand`, `park-pavilion`, `pinewood-outlet`, `prop-bridge-out-board`, `prop-burned-car`, `prop-quarantine-barricade`, `public-library`, `ranch-house`, `rider-b-flannel`, `rider-c-hoodie`, `rider-d-workwear`, `rider-e-summer`, `self-storage`, `sombrero-express`.
- **Item pickups (outside the 91, in T2):** all 7 `item-*` pickups have no sheet found.
- Near misses that exist but are not a sheet for the asset: `roger-storefront-strip-ref-sheet.webp` (strip, not `commercial-storefront`), `roger-orchard-ref-sheet.webp` and `roger-chicken-coop-goats-ref-sheet.webp` (not `orchard-coop-stand`), `roger-abandoned-farmhouse-ref-sheet.webp` (different asset from `farmhouse`), `roger-library-interior-ref-sheet.webp` (interior).
- Several have concept art jpgs in `concept_art/` (e.g. `concept_art/buildings/*.jpg`); concept art is not a turnaround sheet.

## 6. Tier list in redo order

Tier rule: **T1** breaks the shared look badly, **T2** noticeable, **T3** fine. Redo order = player exposure first, then blend severity.

### T1 - 24 assets (rebuild first)

| Redo order | Asset | Exact defect | Fix |
|---:|---|---|---|
| 1 | `pickup` | Old build: 69 draws, 15 flat materials, no ink hull, no atlas, no Col, specular 0.44, double-sided; saturated blue/rust body against the muted cream pickup on `roger-vehicles-ref-sheet.webp` and `roger-pickup-trucks-ref-sheet.webp` | Rebuild from the vehicle sheet: 1 atlas 1024, ink hull 0.014 m `#2A1C14`, roughness 0.95, specular 0.20, 3-step Col, <= 2 mats / 3 draws, <= 12k tris. Use as the template for all vehicles |
| 2 | `sedan` | Old build: 107 draws, 12 flat materials, no ink/atlas/Col, specular 0.44; sage hatch on sheet vs flat saturated body in GLB | Rebuild from `roger-vehicles-ref-sheet.webp` §02 in the pickup template |
| 3 | `suv` | Old build: 175 draws, 12 mats, no ink/atlas/Col, specular 0.44; bright blue body, loud at night | Rebuild from `roger-vehicles-ref-sheet.webp` in the pickup template |
| 4 | `trail-suv` | Old build: 226 draws, 13 mats, no ink/atlas/Col, specular 0.44; flat olive/brown | Rebuild from `roger-vehicles-ref-sheet.webp` in the pickup template |
| 5 | `taxi` | Old build: 70 draws, 12 mats, no ink/atlas/Col, specular 0.44; flat yellow, brightest vehicle at night | Rebuild from `roger-vehicles-ref-sheet.webp`; keep yellow to the body band and sign only |
| 6 | `farm-pickup` | Old build: 83 draws, 14 mats, no ink/atlas/Col, specular 0.44; flat green | Rebuild from `roger-pickup-trucks-ref-sheet.webp` in the pickup template |
| 7 | `bicycle` | Old build: 96 draws, 12 mats, no ink/atlas/Col, specular 0.44; flat colours, no ink on frame/tubes | Rebuild from `roger-vehicles-ref-sheet.webp` §01: ink 0.014 m, <= 8k tris, <= 2 mats / 3 draws |
| 8 | `ebike` | Old build: 122 draws, 12 mats, no ink/atlas/Col, specular 0.44 | Rebuild from `roger-vehicles-ref-sheet.webp`; match bicycle palette |
| 9 | `atv` | Old build: 109 draws, 13 mats, no ink/atlas/Col, specular 0.44; flat red-orange, loud at night | Rebuild from `roger-vehicles-ref-sheet.webp`; muted rust/cream, ink 0.014 m |
| 10 | `skateboard` | Old build: 57 draws, 12 mats, no ink/atlas/Col, specular 0.44; class cap is 3000 tris / 2 mats / 2 draws, GLB has 3010 tris / 12 mats | Rebuild on ink + 512 atlas, 0.004 m ink, <= 2 mats / 2 draws, <= 3k tris |
| 11 | `longboard` | Old build: 69 draws, 12 mats, no ink/atlas/Col, specular 0.44 | Rebuild on ink + 512 atlas, 0.004 m ink, <= 2 mats / 2 draws |
| 12 | `base-wall` | Old build: 26 draws, 12 flat mats, no ink/atlas/Col, specular 0.44, double-sided; red/cream/blue-grey stripe art matches neither base-house nor the palette. Tier GLBs `base-wall-t2/t3` are the same old build | Rebuild the 3-tier kit (wall, floor, door, roof) as one set against the base-house palette: 1024 atlas, ink 0.008 m, 3-step Col, <= 2 mats / 3 draws; ship primary, -t2, -t3 |
| 13 | `base-floor` | Old build: 39 draws, 12 mats, no ink/atlas/Col, specular 0.44; flat brown slab; t2/t3 variants old | Rebuild with the base kit (see base-wall) |
| 14 | `base-door` | Old build: 38 draws, 12 mats, no ink/atlas/Col, specular 0.44; flat frame; t2/t3 variants old | Rebuild with the base kit (see base-wall) |
| 15 | `base-roof` | Old build: 26 draws, 11 mats, no ink/atlas/Col, specular 0.44; red/cream/blue-grey stripe roof; t2/t3 variants old | Rebuild with the base kit (see base-wall) |
| 16 | `public-library` | Old build: 210 draws, 11 mats, no ink/atlas/Col, specular 0.44; pale flat columns glow at night | Rebuild from concept art + ref pass: atlas 1024, ink 0.050 m landmark, Col, <= 2 mats / 3 draws. No sheet exists: commission one first if the redo needs a sheet |
| 17 | `fire-station` | Old build: 155 draws, 10 mats, no ink/atlas/Col, specular 0.44; flat cream walls read bright at night | Rebuild from `roger-fire-station-ref-sheet.webp` (Drive): atlas 1024, ink 0.050 m, Col, <= 2 mats / 3 draws |
| 18 | `ranch-house` | Old build: 151 draws, 11 mats, no ink/atlas/Col, specular 0.44; flat saturated red/cream | Rebuild from concept art + ref pass; ink 0.030 m, atlas 1024, Col. No sheet found |
| 19 | `orchard-coop-stand` | Old build: 253 draws (highest in the set), 11 mats, no ink/atlas/Col, specular 0.44; flat red/yellow, bright at night | Rebuild from `roger-orchard-ref-sheet.webp` / concept art; ink 0.030 m, atlas 1024, Col |
| 20 | `fishing-pier` | Old build: 56 draws, 11 mats, no ink/atlas/Col, specular 0.44; dark flat brown, no ink on posts/rails | Rebuild from concept art + ref pass; ink 0.030 m, atlas 1024, Col |
| 21 | `prop-quarantine-barricade` | Old build: 101 draws, 12 mats, no ink/atlas/Col, specular 0.44; palest large prop (mat mean V 144), reads washed at night | Rebuild: entrance prop class (<= 8k tris, <= 2 mats / 3 draws, ink 0.008 m, atlas 1024, Col). No sheet found |
| 22 | `prop-town-sign` | Old build: 104 draws, 11 mats, no ink/atlas/Col, specular 0.44; pale flat boards | Rebuild from `roger-welcome-town-sign-ref-sheet.webp` (Drive): ink 0.008 m, atlas 1024, Col |
| 23 | `prop-burned-car` | Old build: 106 draws, 12 mats, no ink/atlas/Col, specular 0.44; near-black shape with almost no readable form at night | Rebuild: ink 0.008 m hull plus painted burn bands (charcoal `#2B2A28`, rust `#A6512A`, cream ash `#D6C3A3`), atlas 1024. No sheet found |
| 24 | `prop-bridge-out-board` | Old build: 53 draws, 10 mats, no ink/atlas/Col, specular 0.44; pale flat boards | Rebuild: entrance prop class, ink 0.008 m, atlas 1024, Col. No sheet found |

**First asset the worker should rebuild: `pickup`.** It is the starter vehicle and on screen most of the play time; it is the worst visible old build; it has a Drive sheet; and its rebuild sets the vehicle template (atlas, 0.014 m ink, 3-step Col, <= 3 draws) for the other ten old vehicles.

### T2 - 21 entries (redo after T1): 7 item-* pickups, police-cruiser, then the 13 earlier T2 assets
| Redo order | Asset | Exact defect | Fix |
|---:|---|---|---|
| 1 | `item-food` | Old build: 44 draws, 12 flat materials, no ink/atlas/Col, specular 0.44; join the redo program after T1 | Rebuild as new repaint: ink 0.004 m, 512 atlas, 3-step Col, roughness 0.95, specular 0.20, <= 2 mats / 2 draws, <= 3k tris. No sheet found |
| 2 | `item-fuel` | Old build: 31 draws, 8 mats, no ink/atlas/Col, specular 0.44 | Rebuild as new repaint: ink 0.004 m, 512 atlas, 3-step Col, <= 2 mats / 2 draws, <= 3k tris. No sheet found |
| 3 | `item-meds` | Old build: 45 draws, 12 mats, no ink/atlas/Col, specular 0.44; brightest item (mat mean V 167) | Rebuild as new repaint: ink 0.004 m, 512 atlas, 3-step Col, <= 2 mats / 2 draws; keep cream in the bone range. No sheet found |
| 4 | `item-parts` | Old build: 44 draws, 11 mats, no ink/atlas/Col, specular 0.44 | Rebuild as new repaint: ink 0.004 m, 512 atlas, 3-step Col, <= 2 mats / 2 draws. No sheet found |
| 5 | `item-scrap` | Old build: 32 draws, 11 mats, no ink/atlas/Col, specular 0.44 | Rebuild as new repaint: ink 0.004 m, 512 atlas, 3-step Col, <= 2 mats / 2 draws. No sheet found |
| 6 | `item-water` | Old build: 41 draws, 12 mats, no ink/atlas/Col, specular 0.44 | Rebuild as new repaint: ink 0.004 m, 512 atlas, 3-step Col, <= 2 mats / 2 draws. No sheet found |
| 7 | `item-wood` | Old build: 36 draws, 9 mats, no ink/atlas/Col, specular 0.44 | Rebuild as new repaint: ink 0.004 m, 512 atlas, 3-step Col, <= 2 mats / 2 draws. No sheet found |
| 8 | `police-cruiser` | New repaint, but **8 draws / 4 materials** (glass + taillight materials, four wheel nodes) fails the 3 draws / 2 materials gate | Draw-fusion pass: fuse wheels and small parts into the 2 existing materials (paint atlas + ink); remove the separate glass/taillight materials or paint them into the atlas; target 2 mats / 3 draws, keep ink 0.014 m and atlas luma 106.7 |
| 9 | `loot-crate` | Old build: 91 draws, 11 mats, no ink/atlas/Col, specular 0.44 | Rebuild to `roger-loot-containers-ref-sheet.webp`: 512 atlas, ink 0.004 m, 3-step Col, <= 2 mats / 2 draws, <= 3k tris |
| 10 | `loot-duffel` | Old build: 52 draws, 10 mats, no ink/atlas/Col, specular 0.44; dark olive with loud rust strap | Rebuild to the loot sheet: ink 0.004 m, 512 atlas, muted rust strap |
| 11 | `loot-fridge` | Old build: 74 draws, 12 mats, no ink/atlas/Col, specular 0.44; brightest loot (mat mean V 165) | Rebuild to the loot sheet; cream door in bone/cream range, ink 0.004 m |
| 12 | `loot-fuelcan` | Old build: 40 draws, 12 mats, no ink/atlas/Col, specular 0.44; saturated red, S 0.49 | Rebuild to the loot fuel-can tile (brick red, not bright red), ink 0.004 m |
| 13 | `loot-toolbox` | Old build: 38 draws, 9 mats, no ink/atlas/Col, specular 0.44; saturated red | Rebuild to the loot toolbox tile, ink 0.004 m |
| 14 | `prop-sandbag-stack` | New repaint but atlas luma 162.3 (RGB 182/160/124): washed near-white, brightest prop in day and night | Repaint bags in canvas range; target atlas luma 120-130; add ink on bag seams |
| 15 | `prop-steel-drum` | New repaint but atlas luma 77.2 (RGB 71/80/83): darkest new asset, loses form at night | Lift blue-grey metal to luma 92-96; keep hoops and label readable |
| 16 | `base-fence` | New repaint but atlas luma 149.9: palest base piece, cream rail in night sheet | Darken timber to weathered wood, target luma 112-120 |
| 17 | `char-and-grill` | New repaint but 31% saturated pixels, all red hue; loud red at night; accents exceed 10% | Limit saturated red to awning/sign/trim; walls and roof to wood/brick base tones. Also has no ref sheet: get or make one |
| 18 | `sunshine-car-wash` | New repaint but atlas luma 130.2: brightest building, pale walls glow at night | Tone walls/trim down about 10% to luma 115-118 |
| 19 | `redrock-fuel` | New repaint, atlas in band, but the 24 x 16 m apron reads bright white-blue at night | Tone apron concrete down 12-15%; keep pumps and canopy light |
| 20 | `rider-b-flannel` | Darkest rider (luma 84.5, 19% near-black, S 0.49, 35% saturated), loud red pack; not rebuilt since 12-15; no own sheet | Rebuild on the rider-a ink-and-paint base; lift dark step, pack to rust/brick; target luma 100-110; use `roger-player-model-ref-sheet.webp` |
| 21 | `rider-e-summer` | Palest rider (luma 132.6); shirt reads near-white next to Rider A | Lower shirt/shorts one value step; target luma 115-120 |

### T3 - 53 assets (fine, hold)

- **Buildings rebuilt (15 here; `redrock-fuel` is T2 for its apron):** bank-the-vault, beacon-tower, bridge-broken-span, cemetery-the-stones, country-church, farm-the-orchard, farmhouse, lake-the-shallows, library-the-archive, school-gym-the-gym, sports-complex-the-diamond, storage-units-the-lockers, survivor-camp, town-hall, base-house. All hold in day and night.
- **Props rebuilt:** garden-plot, workbench-crafting, prop-board-stack, prop-floodlight, prop-planter-box, prop-tarped-crate, prop-wood-crate.
- **Raiders (3):** raider-night (10/10), raider-night-b (10/10), raider-night-c (8/10 merged; P3 only: accent brightness vs A/B, scope bands). Hold.
- **Stock buildings already in the ink-and-paint repaint (same build, no sheet redo needed for blend):** apartment-block, commercial-storefront, cypress-savings-bank, deli-mile, garage-shed, high-school, lakeside-cabin, metal-barn, mobile-home, park-pavilion, pinewood-outlet, self-storage, shoals-tire-and-wheel, sombrero-express (note: no sheet found for most; see section 5).
- **Riders / Hollow:** rider-a-slate, rider-c-hoodie, rider-d-workwear, hollow-swarm (5 draws / 2 materials for the riders under the character gear waiver; `hollow-swarm` 4 draws / 2 materials).
- **Base pieces:** base-barricade (L 98.9; tier GLBs t2 106.4 / t3 115.2 - watch tier spread), base-beacon, base-bedroll, base-board-rack, base-campfire, base-garden-plot, base-gate, base-stash, base-water-collector, base-workbench.
- **Vehicles:** none in T3 (the 11 old vehicles are T1; `police-cruiser` is T2 for its draw-fusion pass).

## 7. Owner decisions on the open questions (2026-12-19)

1. **Props count:** the prop family is **9 ids** (7 `prop-*` + `garden-plot` + `workbench-crafting`). "8 props" was the old `prop-*` count only. All 9 were audited, and 9 is the count used in this doc.
2. **Ref sheets:** yes, the Drive sheets found but not cited by the specs may be used. Jesce's rule: every model uses its own reference sheet from the Drive Refs folder. Any sheet that exists for a model is allowed and must be cited in that model's spec when used.
3. **Draw-call cap:** **3 draws / 2 materials** stays the gate for all new builds. Vehicles get there by fusing wheels and small parts into the same two materials. The character gear waiver stays as a written exception: raiders and riders **5 draws / 2 materials**. `police-cruiser` (8 draws / 4 materials) is a fail and moves to **T2** for a draw-fusion pass. Recorded in `models/STYLE_BLENDER.md` section 5.
4. **Item pickups:** the 7 `item-*` pickups join the redo program after T1, under the same new-repaint rules, at the **start of T2**.
