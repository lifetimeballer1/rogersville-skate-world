# New 3D models

Drop each finished model into its own folder:

```
models/<id>/<id>.glb
```

`<id>` is the model id from `concept_art/models.json` (for example
`models/rider-a-slate/rider-a-slate.glb`). Use the same name for the folder and
the `.glb` file. No game code edit is needed for a model that already has a
slot below.

After adding a model locally, refresh the list the game reads:

```
python3 scripts/update_models_manifest.py
```

The GitHub Pages workflow also runs that command on `_site/models` on every
deploy, so a pushed folder is picked up even if `models/manifest.json` was not
updated by hand.

## How the swap works

- At boot the game reads `models/manifest.json`. It loads a new `.glb` only when
  its id is listed. If the manifest is missing, it tries the known URLs directly.
- If the new model is absent, unlisted, or fails to load, the game keeps the old
  asset. One bad file never stops boot.
- `window.__rsw.modelSources` shows which asset each slot uses
  (`new:<id>`, `old`, or `missing`).
- `window.__rsw.modelPack.report()` lists loaded, absent and failed models plus
  warnings (for example, a new rider with no animation clips).
- Parked and traffic cars reuse the `sedan`, `pickup` and `suv` models. The old
  `truck` slot uses `pickup`; the old `luxury` slot uses `suv`.

## Common geometry contract

- **Units:** metres, true real-world size. Do not rely on the loader to rescale.
- **Up:** glTF +Y. In Blender this is +Z up.
- **Front:** glTF -Z. In Blender model the front toward +Y, then export with the
  normal glTF +Y-up conversion.
- **Origin:** ground centre. Feet, tyre bottoms or the base of the prop sit at
  Y = 0; X/Z is centred on the footprint.
- **Format:** plain `.glb`, textures embedded. Do not use Draco or
  `EXT_meshopt_compression`.
- **Scale/rotation:** apply scale and rotation to the meshes/nodes before
  export; leave the scene root at scale 1, rotation 0.

## Characters

| Game slot | Folder / file id | Size | Notes |
|---|---|---|---|
| Rider A — Slate | `rider-a-slate` | ~1.75 m tall | Player + pedestrian |
| Rider B — Flannel | `rider-b-flannel` | ~1.80 m tall | Player + pedestrian |
| Rider C — Hoodie | `rider-c-hoodie` | ~1.72 m tall | Player + pedestrian |
| Rider D — Workwear | `rider-d-workwear` | ~1.78 m tall | Player + pedestrian |
| Rider E — Summer | `rider-e-summer` | ~1.70 m tall | Player + pedestrian |
| Hollow | `hollow-swarm` | ~1.95 m tall | Night swarm enemy; rigged with the same 19 bones and 17 clips |

Riders must be skinned and must carry these animation clips, with the same
names and timing as the old rider GLBs:

`Bail`, `BikePedal`, `CarDrive`, `EmoteWave`, `Idle`, `IdleLook`, `Point`,
`SkateGlide`, `SkateOllie`, `SkatePush`, `Victory`, `Walk`.

A new rider is still used when clips are missing, but it holds its rest pose
and the status report adds a warning. New riders keep their own materials; the
old face/cloth add-ons in `web/player_look.js` are not applied to them.

All seven character ids are rigged with 19 bones and these 17 clips:
`rider-a-slate`, `rider-b-flannel`, `rider-c-hoodie`, `rider-d-workwear`,
`rider-e-summer`, `hollow-swarm` and `raider-night` (1.85 m, reserved for the
night raiders; not used by the current game yet). Each has its own fitted bone
heights and weights; the `Fall` and `Bail` clips end face-down on the ground.

### Ink-and-paint style pass

All seven riders use the ink-and-paint layout from `STYLE_BLENDER.md`:

- One merged painted body node `<Prefix>_Body` and up to three grouped,
  separately removable gear nodes `<Prefix>_Gear_*` (see table below).
- One merged skinned ink hull `<Prefix>_ink`: a duplicate shell of the main
  silhouette parts only (head, torso, pelvis, legs, arms, cap/hair/backpack;
  rider-b-flannel: every visible chunk, see below), flipped normals,
  backface culling on, rim off, offset 0.012 m (Hollow 0.013 m), material
  `ink` (#2A1C14, specular 0, roughness 1.0).
- One painted material `mat_<slug>`: base colour is a single embedded atlas
  multiplied by the `Col` vertex colour, which holds three value steps
  (light/mid/dark) per face. Roughness 0.95, metallic 0, specular 0.10.
  Flat-colour riders use a 512 px swatch atlas; `rider-b-flannel` uses one
  1024 px baked atlas (indexed 128-colour PNG) instead of its old 17 textures.
- Same 19 bones, same 17 clips and the same rest pose/seat height as the rigged
  builds; rider-b's paint weights are renormalised after its decimation.

| Rider | Gear nodes (removable groups) | Tris (paint + ink) | Draw calls |
|---|---|---|---|
| `rider-a-slate` | `Gear_Radio`, `Gear_Satchel`, `Gear_Watch` | 6228 + 2696 = 8924 | 5 |
| `rider-b-flannel` | `Gear_Backpack` (pack + bedroll), `Gear_Belt` (belt + canteen), `Gear_Gloves` | 9777 + 8680 = 18457 | 5 |
| `rider-c-hoodie` | `Gear_Bag`, `Gear_Headphones`, `Gear_MusicPlayer` | 6210 + 2024 = 8234 | 5 |
| `rider-d-workwear` | `Gear_Belt` (belt + pouch), `Gear_Tape`, `Gear_Wrench` | 9700 + 1904 = 11604 | 5 |
| `rider-e-summer` | `Gear_Belt` (belt, buckle, pouch, canteen), `Gear_Sunglasses`, `Gear_Wrist` | 8504 + 1788 = 10292 | 5 |
| `hollow-swarm` | `Gear_Belt`, `Gear_Lanyard` | 9556 + 2096 = 11652 | 4 |
| `raider-night` | `Gear_Pack` (backpack, straps, sign, flashlight), `Gear_Belt` (belt + club), `Gear_Head` (bandanna + goggles) | 6610 + 1516 = 8126 | 5 |

Node names carry the rider prefix, for example `RiderASlate_Body`,
`RiderASlate_Gear_Radio` and `RiderASlate_ink`.

`rider-b-flannel` is the full-hull rider: its paint mesh was rebuilt to 9,777
tris and its ink covers every visible chunk - head, hair, neck, nose, ears,
collar, torso, sleeves, cuffs, forearms, hands, pelvis, legs, boots, backpack
(body, flap, pockets, straps), bedroll, belt, rope, canteen and gloves. Only
parts thinner than 2x the 0.012 m thickness stay bare paint per
`STYLE_BLENDER.md` (eyes, eyebrows, mouth, stubble, buttons, buckle plates,
shirt pockets, placket, chest opening, jean tears/back pockets, sleeve patch,
logo). The 1024 px atlas is an indexed 128-colour PNG and the GLB is
1,467,020 bytes (1.40 MiB). `verify_game_glb.py` checks full-hull riders:
every painted vertex must be within 0.05 m of the ink surface, the ink hull
must carry at least 88% of the painted triangles, and the ink mesh carries a
part-ID UV plus a 44-part manifest in its node extras so the verifier counts
ink triangles per part. A missing hair, boot, backpack, bedroll or even the
52-triangle canteen cap fails the build. The hull displacement is capped at
2.5x thickness at folded seams and kept on or above the ground plane (y >= 0).

This is an explicit exception to `STYLE_BLENDER.md`'s 12,000-triangle / 3-draw
"other riders" cap: the requested budget is ~10k paint plus a full hull on
every visible chunk, so rider-b ships 18,457 tris / 5 draws under the project's
45,000-triangle / 6-draw styled-rider budget.

## Vehicles

| Game type | Folder / file id | Size (metres) |
|---|---|---|
| `skate` | `skateboard` | 0.88 × 0.26 |
| `longboard` | `longboard` | 1.00 × 0.27 |
| `bike` | `bicycle` | 1.72 × 0.70 |
| `ebike` | `ebike` | 1.72 × 0.70 |
| `atv` | `atv` | 2.10 × 1.15 |
| `car` | `sedan` | 4.90 × 1.85 × 1.44 |
| `police` | `police-cruiser` | 4.90 × 1.85 |
| `taxi` | `taxi` | 4.90 × 1.85 |
| `pickup` | `pickup` | 5.90 × 2.02 × 1.90 |
| `farm` | `farm-pickup` | 5.90 × 2.02 |
| `suv` | `suv` | 5.20 × 2.05 |
| `trail` | `trail-suv` | 5.20 × 2.05 |

Player vehicles must use the same node names as the old ones so wheels, steering
and cranks animate. Nodes need their origin at the hub / bottom bracket; keep
the vehicle root at the origin:

- Cars, SUV, ATV: `wheel_FL`, `wheel_FR`, `wheel_RL`, `wheel_RR`.
- Bicycle, e-bike: `wheel_F`, `wheel_R`, `crank_L`, `crank_R`.
- Skateboards: `wheel_FL`, `wheel_FR`, `wheel_RL`, `wheel_RR`.

Missing nodes do not block the swap, but those parts stay fixed and
`modelPack.report()` adds a warning. A glass material must have `glass` in its
name (the game makes it see-through for the seated rider). A car tail lamp
material must have `taillight` in its name (the game lights it while braking).

Parked and traffic cars use `sedan`, `pickup` and `suv`; they are fitted to the
road-car lengths automatically. Their body materials should have `body` or
`paint` in the name because only those materials get the parked car's colour.
Other materials (glass, tyres, racks, cargo) keep their authored look.

## Items

All item models are static meshes, origin at ground centre, front -Z. Width runs
along X and depth along Z.

| Slot | Folder / file id | Base size |
|---|---|---|
| Loot crate | `loot-crate` | 0.78 × 0.56 × 0.62 m |
| Loot fridge | `loot-fridge` | 0.72 × 1.52 × 0.66 m |
| Loot toolbox | `loot-toolbox` | 0.56 × 0.30 × 0.34 m |
| Loot duffel | `loot-duffel` | 0.72 × 0.36 × 0.36 m |
| Loot fuel can | `loot-fuelcan` | 0.28 m across × 0.56 m tall |
| Campfire | `base-campfire` | 1 × 1 m footprint, 0.5 m high |
| Bedroll | `base-bedroll` | 2 × 1 m footprint, 0.25 m high |
| Stash | `base-stash` | 1 × 1 m footprint, 0.8 m high |
| Fence | `base-fence` | 2 × 0.3 m footprint, 1.1 m high |
| Gate (closed) | `base-gate` | 2 × 0.3 m footprint, 1.2 m high |
| Workbench | `base-workbench` | 2 × 1 m footprint, 0.95 m high |
| Water collector | `base-water-collector` | 1 × 1 m footprint, 1.1 m high |
| Garden plot | `base-garden-plot` | 2 × 2 m footprint, 0.35 m high |
| House floor | `base-floor` | 4 × 4 m footprint, deck top 0.25 m (0.26 m with bolt heads), on low posts |
| House wall | `base-wall` | 4.0 m wide × 2.4 m tall × 0.22 m thick |
| House door | `base-door` | 1.2 m wide × 2.2 m tall × 0.20 m thick, in its frame |
| House roof | `base-roof` | 4 × 4 m footprint, 0.13 m at the front eave to 0.58 m at the back beam (shallow 5.7° slope) |
| Town sign | `prop-town-sign` | ~4.7 m wide, ~2.7 m tall |
| Quarantine barricade | `prop-quarantine-barricade` | ~5–6 m wide, ~1.2 m high |
| Burned car | `prop-burned-car` | ~4.4 m long, 1.8 m wide shell |
| Bridge-out board | `prop-bridge-out-board` | ~1.8 m wide, ~1.56 m tall |

Base pieces must fit their footprint in `data/game/base_pieces.json`; collision
uses that footprint, not the mesh. A new gate model is shown closed. When the
gate is opened, the game hides the new gate model for that piece and draws the
old posts and open leaf, so the opening stays real.

### House pieces and material tiers

The four house kit pieces (`base-floor`, `base-wall`, `base-door`, `base-roof`)
form a 4 m modular survivor set: floor 4 × 4 m, wall 4 × 2.4 m, door 1.2 × 2.2 m
in its own frame, roof 4 × 4 m sloping up from the front eave to the back beam.
They are 4 m kit pieces, not the smaller placeholder grid currently listed in
`data/game/base_pieces.json`. Front is -Z: the door latch, hinges and barred
window face the front, and the roof's low eave is at the front.

Each piece has material-only tier variants beside the main file, built from the
same mesh with no geometry change:

| Tier | Files | Look |
|---|---|---|
| 1 | `<id>.glb` | Weathered survivors' timber and galvanized sheet (the base `build(P, tier=1)` look) |
| 2 | `<id>-t2.glb` | Scrap metal patchwork: mismatched rust, steel, blue and cream scrap panels on scrap iron |
| 3 | `<id>-t3.glb` | Painted steel: teal painted panels and steel sheet with cream/ochre trim on steel frame |

Tier files have the same node names, geometry, bounds and triangle count as the
tier-1 file; only material names (`T2_*`, `T3_*`) and colours differ. The
manifest lists them under the model's `variants` array. The current game still
draws placeholder shapes for the base house pieces, so it does not load these
yet.

The six resource items (`item-scrap`, `item-wood`, `item-food`, `item-water`,
`item-meds`, `item-fuel`, `item-parts`) are reserved ids. The current game shows
them only as HUD counts, so there is no world mesh to swap yet. A model dropped
into those folders is listed in the manifest but not drawn.

## Buildings

The 23 building models with concept art in `concept_art/buildings/` have
placements in `data/game/building_overrides.json`. Drop a model in its folder:

```
models/<id>/<id>.glb
```

Then run `python3 scripts/update_models_manifest.py`. The game loads the new
model and replaces one old building at a time. A missing, unlisted or broken
file leaves the old building in place, so the town always loads.

How the swap works (`web/building_overrides.js`):

- The old building is skipped in the procedural town fallback and removed from
  the merged `assets/imported/rogersville_blender.glb` map: building-layer
  triangles inside the placement's `clear` box are cut, and shared-geometry
  instances (for example archetype houses and steeples) are hidden. Roads,
  terrain, water and vegetation are never cut.
- Old building collision is kept, so the player still walks around the same
  footprint. A collider from `footprint` is added only when `collide` is true
  and no old collider already covers the spot (pier and pavilion have
  `collide: false`).
- The new model is cloned at `anchor` and `yaw`, at the ground height for that
  spot. Scale and rotation from the model file are kept as authored.
- `window.__rsw.buildingOverrides.report()` shows active slots, model sizes,
  warnings, removed triangles and hidden meshes. `window.__rsw.buildingRemoval`
  has the merged-map result; `window.__rsw.buildingColliders` lists added
  colliders; `window.__rsw.modelSources['building.<id>']` is `new:<id>` or
  `old`.

### Placement fields (`data/game/building_overrides.json`)

- `anchor`: `[x, y]` in the `town.json` scene frame (metres; x east, y north).
- `yaw`: degrees around the up axis. `0` faces map north (`+y`); `90` faces
  map west (`-x`). This matches Three `rotation.y = yaw`.
- `footprint`: `[width, depth]` in metres, along the model's local X and Z.
  Also used for the optional collider and for size warnings.
- `clear`: `[width, depth]` of the old-building box removed from the merged map.
  `[0, 0]` removes nothing. `pad` adds metres on every side (default 0 for no
  clear box, otherwise set in the file).
- `old`: old `town.json` building id to skip in the procedural fallback
  (`null` when there is no old record).
- `collide`: `true` adds a footprint collider only if no old collider is in the
  clear box; `false` never adds one.
- `yOffset`: optional lift above the anchor ground height (default `0`).

To tune a placement, edit `anchor`, `yaw`, `footprint`, `clear` or `pad` in
that file. Increase `clear` or `pad` if old pieces remain; decrease it if
neighbouring geometry is cut.

### Building model contract

- **Name:** folder `models/<id>/`, file `<id>.glb`, root node `<id>`, where
  `<id>` is the exact id in the table below.
- **Units and size:** metres, real-world scale. Width runs along local X and
  depth along local Z. Stay within the table footprint (about ±10%) and height.
  Do not rely on the loader to rescale.
- **Origin:** base centre. X/Z are centred on the footprint and the ground
  contact is at Y = 0. Do not put the origin at the ground corner or at the
  building mid-height.
- **Up:** glTF +Y. In Blender this is +Z up.
- **Facing:** glTF front is -Z. In Blender model the front toward +Y, then
  export with the normal glTF +Y-up conversion. The front faces the street for
  each placement in the file.
- **Format:** plain `.glb`, textures embedded. Do not use Draco or
  `EXT_meshopt_compression`. Apply scale and rotation to nodes; leave the root
  at scale 1, rotation 0.
- **Content:** one building per model. Do not include terrain, roads, trees,
  neighbouring buildings, or a large ground pad outside the footprint. Roofs,
  signs, towers and canopies must stay inside the footprint; collision comes
  from the old building or the `footprint` field, not from the mesh.

### Batch 1 ink-and-paint style

The first six building models (`sombrero-express`, `char-and-grill`,
`sunshine-car-wash`, `deli-mile`, `cypress-savings-bank`,
`shoals-tire-and-wheel`) use the `create-game-assets` skill and
`models/STYLE_BLENDER.md`:

- one 1024 px hand-painted sRGB atlas per building (4x4 tiles, one tile per
  source material, broad brush marks and hard value blocks, warm muted palette,
  no photographic detail, textless signs);
- one painted mesh `<Prefix>_Paint` with one `mat_<id>` material and the
  standard `Col` light/mid/dark face-corner steps;
- one merged ink shell `<Prefix>_ink` (0.030 m Solidify, offset 1, flip normals,
  rim off, even thickness, inward normals) with one `ink` material. Two draw
  calls per building, two materials, one embedded atlas;
- paint mesh at or below 6,000 triangles, total at or below 20,000, GLB below
  1.5 MB;
- every original mesh node name is kept as an empty at its bbox centre. That
  includes every door and window name the game contract needs. This is an
  explicit exception to the "no empties in static models" line in
  `STYLE_BLENDER.md`; the empties cost no draw call and keep the old node names
  available to the game;
- `verify_game_glb.py` checks the paint cap, draw cap, atlas size, materials,
  ink normals, ink coverage (0.085 m), the exact per-part hull manifest, the
  complete paint/hull/skip/drop accounting, preserved node names and positions,
  unchanged paint bounds, front/back direction and GLB size.
  `models/_lib/test_building_part_accounting.py` in the model workspace proves
  that omitting a wall, awning or roof from the hull and manifest fails, and
  that a large part with a detail token (awning bracket, door planks) cannot
  hide behind that token. The style and verifier tooling live in the model
  workspace (`models/_lib/`, the folder that holds `models/` and this repo
  checkout as `skate-refs/`), not in this repo.

| Model | Paint tris | Ink tris | Total | Hull parts | Skipped | Dropped | Atlas | GLB |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `sombrero-express` | 3,390 | 3,390 | 6,780 | 64/64 | 0 | 0 | 1024 | 548 KB |
| `char-and-grill` | 5,034 | 5,034 | 10,068 | 171/171 | 0 | 0 | 1024 | 853 KB |
| `sunshine-car-wash` | 5,990 | 5,690 | 11,680 | 213/226 | 13 | 0 | 1024 | 1,006 KB |
| `deli-mile` | 5,670 | 5,586 | 11,256 | 73/76 | 3 | 0 | 1024 | 942 KB |
| `cypress-savings-bank` | 5,940 | 5,940 | 11,880 | 60/60 | 0 | 11 | 1024 | 953 KB |
| `shoals-tire-and-wheel` | 2,272 | 2,272 | 4,544 | 43/43 | 0 | 0 | 1024 | 395 KB |

A skipped detail must be no bigger than a hand on the real thing (0.20 m).
Any thin or flat part bigger than that is forced into the hull. The verifier
rejects any skip over 0.201 m (0.20 m plus rounding), and a detail token never
waives that limit. The car wash keeps 13 small parts: six 0.16 m soap
nozzles, three 0.076 m coin knobs, three 0.10 m coin slots and one 0.14 m trash
handle. Deli Mile keeps three: two 0.18 m meter dials and one 0.14 m trash
handle. The style tool prints the full 91-row car-wash list on demand; there is no
static copy. From the model workspace (not from inside this repo):
`blender --background --factory-startup --python models/_lib/style_building.py -- sunshine-car-wash --skip-list`.

The bank drops 11 thin/decal parts (1,022 tris: window bars, door panels and
handles, door transom and bar, one bin lid, barrel hoops, AC grilles, barricade
stripes, camp-tarp rope, wall streaks) to reach 5,940 paint tris. It keeps the
bin lid and cornice dentils that define the footprint; the paint bounds are
unchanged from the source model.

### Batch 2 ink-and-paint style

The second six building models (`country-church`, `garage-shed`,
`lakeside-cabin`, `metal-barn`, `mobile-home`, `park-pavilion`) use the same
`create-game-assets` skill, `STYLE_BLENDER.md` rules and verifier gate: one
1024 px hand-painted atlas, one painted mesh, one merged ink shell with inward
normals, two draw calls, paint at or below 6,000 tris, total at or below 20,000,
GLB below 1.5 MB, full part accounting and preserved node names.

| Model | Paint tris | Ink tris | Total | Hull parts | Skipped | Dropped | Atlas | GLB | Worst ink gap |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `country-church` | 5,866 | 5,866 | 11,732 | 52/52 | 0 | 1 | 1024 | 985 KB | 0.048 m |
| `garage-shed` | 3,844 | 3,808 | 7,652 | 98/101 | 3 | 0 | 1024 | 614 KB | 0.031 m |
| `lakeside-cabin` | 5,418 | 5,390 | 10,808 | 159/160 | 1 | 0 | 1024 | 862 KB | 0.031 m |
| `metal-barn` | 5,398 | 5,386 | 10,784 | 79/80 | 1 | 0 | 1024 | 862 KB | 0.030 m |
| `mobile-home` | 3,172 | 3,160 | 6,332 | 68/69 | 1 | 0 | 1024 | 534 KB | 0.037 m |
| `park-pavilion` | 5,026 | 5,026 | 10,052 | 136/136 | 0 | 0 | 1024 | 764 KB | 0.032 m |

The church starts at 6,506 tris. It drops the rear kudzu leaf cluster
`Kudzu_Leaves_RearR` (640 tris) to reach 5,866. The front kudzu, steeple,
belfry, louvered openings, spire and cross stay and are hulled, so the steeple
is a separate readable shape from far away. The barn keeps the front and top
hayloft vents (`Loft_*`, `Loft_Top_*`) and the rear loft hatch
(`LoftDoor_Back_*`) in the hull, so the hayloft vent stays a separate readable
shape. The barn and the open park pavilion have no window node names in the
source; the barn has doors, and the pavilion has neither doors nor windows. The
verifier allows those two source-true exceptions.

The hand rule applies here too: any skipped detail is 0.20 m or less, and the
verifier rejects any skip over 0.201 m, detail token or not. Garage skips two
0.05 m back bolts and one 0.16 m side-door handle. Lakeside skips one 0.07 m
door knob. The barn skips one 0.16 m back-door handle. The mobile home skips
one 0.16 m door handle.

For styled buildings the footprint check now uses the painted bounds, not the
ink shell. The ink adds up to 0.03 m per side and does not change the model
footprint. The mobile home paint depth is 4.4 m against the 4.0 m README body
footprint (+10%); the extra 0.4 m is the existing porch and steps, unchanged
from the source. The garage shed height is 3.98 m against 3.6 m (+10%); that is
also unchanged from the source. Sombrero Express and Char & Grill keep their
pre-existing source/README height differences.

### Batch 3 ink-and-paint style

The third batch (`high-school`, `apartment-block`, `commercial-storefront`,
`pinewood-outlet`, `self-storage`) and the styled `police-cruiser` vehicle use
the same `create-game-assets` skill, `STYLE_BLENDER.md` rules and verifier gate:
one 1024 px hand-painted atlas, one painted mesh, one merged ink shell with
inward normals, 6,000 paint tris or less, 20,000 total tris or less, GLB below
1.5 MB, full part accounting, preserved node names and positions, and an exact
per-part hull manifest. Every building uses two draws and two materials.

| Model | Paint tris | Ink tris | Total | Hull parts | Skipped | Dropped | Draws | Atlas | GLB |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `high-school` | 5,744 | 5,744 | 11,488 | 96/96 | 0 | 4 | 2 | 1024 | 965 KB |
| `apartment-block` | 5,716 | 5,716 | 11,432 | 41/41 | 0 | 9 | 2 | 1024 | 931 KB |
| `commercial-storefront` | 4,472 | 4,376 | 8,848 | 191/193 | 2 | 0 | 2 | 1024 | 772 KB |
| `pinewood-outlet` | 5,906 | 5,882 | 11,788 | 195/197 | 2 | 0 | 2 | 1024 | 1,013 KB |
| `self-storage` | 5,916 | 5,916 | 11,832 | 94/94 | 0 | 6 | 2 | 1024 | 993 KB |
| `police-cruiser` | 5,854 | 5,454 | 11,308 | 64/64 | 0 | 1 | 8 | 1024 | 901 KB |

Notes:

- **High school:** starts at 9,728 tris. It drops four window-frame groups
  (`Win_Gym_Frames` 840, `Win_Main_Front_Frames` 1,584, `Win_Main_Rear_Frames`
  1,200, `Win_Main_West_Frames` 360) to reach 5,744 paint tris. All 96 remaining
  parts are hulled. Paint bounds are 120.7 x 49.2 m against the 126 x 52 m
  README footprint (-4% / -5%). The 14.97 m height against README 9.5 m is the
  source radio mast and main massing; the verifier reports height as DIFF only.
- **Apartment block:** drops nine thin/decal groups (`AC_Grilles` 180,
  `Brick_Course_Lines` 144, `Brick_Patches` 72, `Door_Panels_Handles` 312,
  `Gable_Vent_Slats` 96, `Rear_Balusters` 528, `Siding_Lines_FrontBack` 192,
  `Siding_Lines_Sides` 192, `Window_Boards` 96) to reach 5,716 paint tris. All 41
  remaining parts are hulled. Paint bounds 19.3 x 13.1 m vs 18 x 12 m
  (+7% / +8%); height 7.92 m vs 7.5 m.
- **Commercial storefront:** skips two 0.10 m door knobs (`Alley_Door_Knob`,
  `Back_Door_Knob`); all other 191 parts are hulled. Paint bounds 16.9 x 13.1 m
  vs 16 x 12 m (+6% / +9%).
- **Pinewood Outlet:** skips two 0.06 m sign bolts (`Sign_Bolt_A`,
  `Sign_Bolt_B`); all other 195 parts are hulled. Paint bounds 29.2 x 22.0 m vs
  28 x 20 m (+4% / +10%).
- **Self-storage:** drops six groups (`Fence_Wires` 2,040, `Gate_Mesh` 216,
  `Row_A_DoorGrooves` 552, `Row_A_DoorHandles` 276, `Row_B_DoorGrooves` 552,
  `Row_B_DoorHandles` 276) to reach 5,916 paint tris. All 94 remaining parts are
  hulled. All 30 door node names are kept: 24 `Door_*_Panel`, 2
  `Door_*_Opening`, 2 `Row_*_DoorGrooves` and 2 `Row_*_DoorHandles`. Paint
  bounds 41.3 x 21.1 m vs README 56 x 30 m, height 3.66 m vs 4.5 m; these are
  the source two-row footprint and the verifier reports them as DIFF only. The
  placement footprint `[56, 30]` in `data/game/building_overrides.json` is
  Muse-owned town data and was not edited; it is larger than the visible rows.
- **Self-storage door finding:** no self-storage door-opening or door-blocking
  code exists in the repo at `d39c794` (or in the other branches at that base).
  The game therefore closes **0 of 30** self-storage doors; this PR adds no door
  logic. The source paints 9 of the 30 doors differently: `A_02`, `A_05`,
  `A_07`, `A_09`, `A_12`, `B_01`, `B_04`, `B_08`, `B_11` (five on row A, four on
  row B). That is paint only, not collision or opening logic.
- **Police cruiser:** vehicle ink-and-paint pass. It keeps all 74 source mesh
  names as empties at their bbox centres, including `PoliceCruiser_Grime_Patches`;
  that part's mesh is dropped (176 tris) and only its empty remains.
  `wheel_FL/FR/RL/RR` are pivots around the four wheel meshes, and
  `crank_L/R` are inert empties. Painted surface is 5,854 tris (4,958 body paint
  + 496 wheel + 312 glass + 88 taillight), with 5,454 ink tris. Materials are
  `mat_police-cruiser_paint`, `ink`, `PoliceCruiser_glass` and
  `PoliceCruiser_taillight`. The 64 hull parts cover all 52 body and 12 wheel
  parts; 8 glass parts and 1 taillight part stay separate. The 8 draws are the
  minimum for the required 4 spinning wheel meshes, glass, taillight, paint and
  ink; this differs from the static-building 3-draw gate and needs owner/audit
  acceptance.

### Live screenshots by batch

390 x 844 captures, HUD hidden. Batch 1 and 2 are live in-game captures; batch 3
is captured from this branch on a local server because the branch is not
deployed yet. Walk them in batch order:

**Batch 1**
- [sombrero-express](screenshots/sombrero-express-390x844.png)
- [char-and-grill](screenshots/char-and-grill-390x844.png)
- [sunshine-car-wash](screenshots/sunshine-car-wash-390x844.png)
- [deli-mile](screenshots/deli-mile-390x844.png)
- [cypress-savings-bank](screenshots/cypress-savings-bank-390x844.png)
- [shoals-tire-and-wheel](screenshots/shoals-tire-and-wheel-390x844.png)

**Batch 2**
- [country-church](screenshots/country-church-390x844.png)
- [garage-shed](screenshots/garage-shed-390x844.png)
- [lakeside-cabin](screenshots/lakeside-cabin-390x844.png)
- [metal-barn](screenshots/metal-barn-390x844.png)
- [mobile-home](screenshots/mobile-home-390x844.png)
- [park-pavilion](screenshots/park-pavilion-390x844.png)

**Batch 3 (noon, dawn, night)**
- [high-school](screenshots/high-school-390x844.png) · [close-up](screenshots/high-school-close-390x844.png) · [dawn](screenshots/high-school-dawn-390x844.png) · [night](screenshots/high-school-night-390x844.png)
- [apartment-block](screenshots/apartment-block-390x844.png) · [dawn](screenshots/apartment-block-dawn-390x844.png) · [night](screenshots/apartment-block-night-390x844.png)
- [commercial-storefront](screenshots/commercial-storefront-390x844.png) · [dawn](screenshots/commercial-storefront-dawn-390x844.png) · [night](screenshots/commercial-storefront-night-390x844.png)
- [pinewood-outlet](screenshots/pinewood-outlet-390x844.png) · [dawn](screenshots/pinewood-outlet-dawn-390x844.png) · [night](screenshots/pinewood-outlet-night-390x844.png)
- [self-storage](screenshots/self-storage-390x844.png) · [dawn](screenshots/self-storage-dawn-390x844.png) · [night](screenshots/self-storage-night-390x844.png)
- [police-cruiser](screenshots/police-cruiser-390x844.png) · [dawn](screenshots/police-cruiser-dawn-390x844.png) · [night](screenshots/police-cruiser-night-390x844.png)

The batch 3 captures were taken from a local server on this branch at 390 x 844
with the building loaded as `new:<id>` and the cruiser loaded as
`playerVehicle.police = new:police-cruiser`; `modelPack.report()` showed no
failed models and no warnings. Night captures use the game's Night sky and
lighting preset with exposure lifted to 2.2 so the painted model is readable
(the game's own Night exposure is 0.86). This is a model review capture, not a
claim that the branch is deployed. The branch was not merged or deployed, and
the phone ride from spawn to base, collision/invisible walls, sinking/floating
under the player, and touch-target sizes were not re-verified in this pass.

### Lee Street base house (`base-house`)

The boarded cream house on the Lee Street base lot `(2196, -2446)` for
`web/base_house_site.js` (PR #25, plus the PR #32 GLB swap hook and node-drift
check). It uses the `create-game-assets` skill,
`STYLE_BLENDER.md` rules and the same ink-and-paint gate as the building
batches: one 1024 px hand-painted atlas, one painted mesh, one merged ink shell
with inward normals, 6,000 paint tris or less, 20,000 total tris or less, GLB
below 1.5 MB, full part accounting, preserved node names and positions, and an
exact per-part hull manifest.

| Paint tris | Ink tris | Total | Hull parts | Skipped | Dropped | Draws | Atlas | GLB |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2,468 | 2,368 | 4,836 | 74/79 | 5 | 0 | 2 | 1024 | 429 KB |

- **Verifier:** `PASS base-house buildings 429KB nodes=82 mats=2 tris=4836 W=7.26 D=13.56 H=3.47 minY=+0.000 foot(paint) ok 7.2x13.5 hgt ok 3.47/3.2 (+9%) bdraws=2 paint=2468 ink=2368 steps=2376/92/2364 hullcov=0.030m/95.9% hullparts=74/74 partacc=79/74/5 bhcontract=ok`; `VERIFY_DONE fails=0`.
- **Part accounting:** `TEST_OK part accounting: real pass, 3 omissions/moves fail, large skips fail, detail-token large skips fail`.
- **GLB swap hook (base PR #32):** `EXPECTED_GLB_NODE_NAMES` (15 names: root `base-house` plus the 14 contract nodes) are all present in the GLB; `tests/js/base_house_glb_swap_test.mjs` PASS (`PASS GLB swap hook: accepted swap keeps 12 colliders and 15 node names; drift rejected`); the `test_glb_node_names_match_source_when_model_present` check finds 0 missing names.
- **Skipped hull parts (5):** `front_door_handle` (0.07 m) and `front_window_1_nail_1..4` (0.044 m each); all 74 other parts are hulled. No parts are dropped.
- **GLB:** 439,968 bytes, 82 nodes, 2 meshes (`BaseHouse_Paint`, `BaseHouse_ink`), 2 materials (`mat_base-house`, `ink`), one embedded 1024 px PNG atlas, 2 draws. Root `base-house` extras: `style=painted-ink-v1`, `source_mesh_count=79`, `source_tris=2468`, `source_bounds=[-3.0, 0.0, -5.5, 4.2, 3.4425, 8.0]`, `hull_skips`, `dropped_parts=[]`, `preserved_nodes` (a JSON string of 79 `[name, x, y, z]` rows).
- **Axes and fit:** authored directly in game-local axes (+X east/front, +Y up, +Z south), so `building_specs['base-house']['rotate_z'] = False` (no pi Z rotation). Root node `base-house`; the game places it at scene `(2192, -2446)`. Paint bounds are x `-3.0..4.2`, z `-5.5..8.0` (7.2 x 13.5 m compound), so `useModelTemplate()` centring `(0.6, 1.25)` and scale stay 1:1. Height is 3.47 m with ink vs the 3.2 m ridge spec (+9%; chimney stovepipe top 3.44 m).
- **Node contract:** all 79 source mesh names are kept as empties at their bbox centres. The nodes `web/base_house_site.js` looks up are present: `house_body`, `roof`, `front_door`, `front_window_1`, `front_window_2`, `steps`, `carport`, `carport_post_1`, `carport_post_2`, `carport_post_3`, `carport_post_4`, `woodpile`, `board_rack`, `chimney`. Local glTF positions: `front_door (3.03, 1.18, 0)`, `front_window_1 (2.90, 1.50, 2.20)`, `front_window_2 (2.90, 1.50, -2.20)`, `steps (3.60, 0.14, 0)`, `carport (0, 2.15, 6.00)`, posts `(+-2.80, 1.16/1.09, 4.20/7.80)` (actual y 1.1565 for posts 1/2 and 1.0935 for posts 3/4), `woodpile (-2.25, 0.45, -4.72)`, `board_rack (-2.00, 0.59, 6.50)`, `chimney (-1.40, 3.11, -1.50)`.
- **Layout follows the game code, not the sheet where they differ:** body 6 x 8 m (x 2189..2195, y -2450..-2442) vs the sheet's 6.0 x 8.4 m; carport on the south side (x 2189..2195, y -2454..-2450) with 4 posts at local x +-2.8, z 4.2/7.8; woodpile NW (x 2189..2190.5, y -2442..-2440.5); board rack at local (-2.0, 6.5) matching the collider x -2.54..-1.46, z 6.4..6.6; steps local x 3..4.2, z +-0.8. Roof ridge runs along X (gables east/west); chimney is a small stovepipe at local (-1.4, -1.5).
- **Piers and terrain:** concrete carport piers are 0.34 m tall (0.38 x 0.38 m) instead of 0.18 m so the east/street posts are not buried where the lot drops ~0.4 m. House ground is -9.0418; body corners range -8.687 (SW, +0.354) to -9.252 (NE, -0.210), steps outer -9.239 (-0.197), carport SW -8.639 (+0.402). `useModelTemplate()` sets the clone bbox minY to the house ground, so geometry cannot extend below root ground; gaps on the downhill NE/steps side (<=0.21 m) and SW burial are inherent to the web fit and were not changed (models-only scope).
- **Lighting note:** the game's Noon sun offset `[-105, 82, 44]` lights west and south, so the front (east) facade is shaded at Noon; Dawn `[125, 36, 48]` lights the front. Night captures use the Night sky/lighting preset with exposure lifted to 2.2 for review (game Night exposure is 0.86), same convention as batch 3.
- **Live build in the Blender window:** the model was built in the open Blender window on the owner PC (Air12_Lite) through Blender MCP `execute_blender_code` / `look`, not headless. The default cube, light and camera were cleared first, then seven stages were built one at a time so the house visibly grew: foundation (5 meshes / 336 tris), walls (28 / 1,008), roof (47 / 1,464), carport (63 / 1,752), steps (64 / 1,776), boards (74 / 1,964), woodpile (79 / 2,468). The pre-style blend/GLB were saved, then the style pass ran in the same live window (`STYLE_OK base-house | paint=2468 ink=2368 total=4836 draws=2 mats=2 atlas=1024 | 205 KB blend, 429 KB glb`), and the viewport was left framed on the styled house in Material Preview. After the audit, the live build was re-run in the same window to capture the NW side at the boards and woodpile stages (the front camera hid the woodpile behind the house): `06-boards-nw` shows the NW corner before the woodpile and `07-woodpile` shows the woodpile, tarp and frame appear; the styled blend was reopened and left framed in Material Preview. The live-window driver (`models/base-house/base_house_live.py`) and staged builder (`models/base-house/build_base-house.py`) live in the model workspace outside this repo, with the shared tooling in `models/_lib/` (`building_specs.py`, `style_building.py`, `verify_game_glb.py`, `test_building_part_accounting.py`). The driver uses `temp_override` for join/modifier/export operators after `open_mainfile`, Material Preview for the painted atlas, and strips the MCP addon's `blendermcp_server_running` scene flag from the GLB scene extras (BIN chunk untouched).
- **Live build screenshots:** [01 foundation window](screenshots/base-house-build-01-foundation-window.png) / [view](screenshots/base-house-build-01-foundation-view.png); [02 walls window](screenshots/base-house-build-02-walls-window.png) / [view](screenshots/base-house-build-02-walls-view.png); [03 roof window](screenshots/base-house-build-03-roof-window.png) / [view](screenshots/base-house-build-03-roof-view.png); [04 carport window](screenshots/base-house-build-04-carport-window.png) / [view](screenshots/base-house-build-04-carport-view.png); [05 steps window](screenshots/base-house-build-05-steps-window.png) / [view](screenshots/base-house-build-05-steps-view.png); [06 boards window](screenshots/base-house-build-06-boards-window.png) / [view](screenshots/base-house-build-06-boards-view.png) / [NW window](screenshots/base-house-build-06-boards-nw-window.png) / [NW view](screenshots/base-house-build-06-boards-nw-view.png); [07 woodpile NW window](screenshots/base-house-build-07-woodpile-window.png) / [NW view](screenshots/base-house-build-07-woodpile-view.png); [08 pre-style window](screenshots/base-house-build-08-prestyle-window.png); [09 styled window](screenshots/base-house-build-09-styled-window.png) / [view](screenshots/base-house-build-09-styled-view.png). Window shots are the live Blender window (3840 x 1949, reduced to 1280 px wide); view shots are clean viewport renders (1280 x 720).
- **In-game verification (local server, 390 x 844, base `ae08928`):** `modelSources['baseHouse'] = 'new:base-house'`, `modelPack.report()` loaded `base-house` (42 loaded, 0 failed, 0 warnings), the stand-in is hidden and the new visual is visible, and all 14 contract nodes were found. Walk probes with `setVeh('walk')`: front wall blocked at x 2195.91 from 2201.0 (dx -5.09); east side clear 6.57 m; carport pass between posts 7.68 m west at y -2451.4; both east posts deflect the player sideways (dx -3.19/dy +0.93 and dx -3.52/dy -1.20); woodpile deflects (dx -2.80/dy +1.52); south side clear 6.63 m; north side clear 7.61 m; west side clear 6.57 m (one timing-sensitive run; a rerun gave different distances but the same blocked/deflected/clear outcomes). No page or console errors.
- **In-game screenshots (390 x 844):** [hero Noon](screenshots/base-house-390x844.png) / [hero Dawn](screenshots/base-house-dawn-390x844.png) / [hero Night](screenshots/base-house-night-390x844.png) / [front Dawn](screenshots/base-house-front-390x844.png) / [front detail Dawn](screenshots/base-house-front-detail-390x844.png) / [carport Dawn](screenshots/base-house-carport-390x844.png) / [woodpile Noon](screenshots/base-house-woodpile-390x844.png) / [back Noon](screenshots/base-house-back-390x844.png) / [north Noon](screenshots/base-house-north-390x844.png) / [in-game front with HUD](screenshots/base-house-ingame-front-390x844.png) / [in-game carport with HUD](screenshots/base-house-ingame-carport-390x844.png). All eleven captures were retaken on base `ae08928` after the rebase. The nine photo-mode captures hide the HUD; the two HUD shots are live walk-mode frames.
- **Not verified:** live Pages deploy (branch not merged), phone ride from spawn to the base, touch-target sizes (not re-measured after base PR #32 changed HUD button sizes), real-device frame rate, and any change to terrain fit or collision code (models-only scope; collision comes from `web/base_house_site.js`). The Blender window was driven through MCP only; no manual mouse or keyboard input was tested.

### Scrap-and-wire fence (`base-fence`)

The 2 m scrap-and-wire fence panel for `MODEL_IDS.base.fence` (`web/model_pack.js` line 62) and the `fence` entry in `data/game/base_pieces.json` (line 91: w 2, d 0.3, h 1.1, cost wood 4, hp 80). Built to `models/specs/base-fence.md` with the `create-game-assets` skill and the same ink-and-paint gate as base-house. The spec's ink rules override `STYLE_BLENDER.md`: one shell, Solidify 0.012 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON, and the spec's own `ink` material values (#2A1C14, roughness 0.95, metallic 0, specular 0.10, emission 0, alpha 1).

| Paint tris | Ink tris | Total | Hull parts | Skipped | Dropped | Draws | Atlas | GLB |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 192 | 192 | 384 | 12/12 | 0 | 0 | 2 | 1024 | 45 KB |

- **Verifier:** `VERIFY_OK base-fence | checks=58 fails=0` (`models/base-fence/verify_base_fence.py`, pure Python): plain GLB, 1024 px indexed PNG atlas with the eight spec colours, 2 materials and PBR values, 16 nodes, 2 meshes (192 tris each), bounds, three Col steps, UV tiles, paint normals match winding, 36/36 corrugated box normals outward, root extras, 12-row ink hull manifest.
- **`audit_model.py`:** PASS 11/11 on `base-fence-styled.blend` with `--class item --size 2.00,0.16,1.10 --expected BaseFence_Paint` (AUDIT_RC 0; R06 tris=384, R07 2.000/0.160/1.100, R09 mats=2, R10 45,808 B). The pre-style `base-fence.blend` passes 10/11; only R09 fails (5 flat source materials before the style pass).
- **GLB:** 45,808 bytes, 16 nodes, 2 meshes (`BaseFence_Paint`, `BaseFence_ink`), 2 materials (`mat_base-fence`, `ink`), one embedded 1024 px indexed PNG atlas (104 palette colours, 12 KB), 2 draws, `KHR_materials_specular` only, no Draco/meshopt. Root `BaseFence_Root` extras: `style=painted-ink-v1`, `source_mesh_count=12`, `source_tris=192`, `source_bounds=[-1.0, 0.0, -0.08, 1.0, 1.10, 0.08]`, `paint_parts`, `hull_skips=[]`, `dropped_parts=[]`, `preserved_nodes` (13 rows), `max_coverage=0.012`, `ink_thickness=0.012`, `hazard_stripe`; `BaseFence_ink` extras: `hull_parts` (12 rows).
- **Paint and ink:** all 12 parts are over 0.20 m, so all 12 are hulled (`BaseFence_ink`: 120 source verts -> 120 shell verts, 192 tris, max displacement 0.0208 m, 0 clamped, 14 grounded verts, 104 inner faces dropped). Coverage max 0.012 m (limit 0.085 m). `Col` (Byte Color, Face Corner, on the painted mesh, as in base-house): 54 light / 2 mid / 48 dark using `d = dot(face normal, normalize(0.4, 0.5, 0.75))`. Atlas tiles: WoodPost, WoodRail, Tin + rust #A6512A, Wire, Moss, PostFrontHazard (hazard band for y 0.55-0.75 m on Post_L front, #E8A43A / #D6C3A3). Paint material roughness 0.95, metallic 0, specular 0.10, no other maps.
- **Axes, bounds, origin:** authored in Blender with front +Y (glTF front -Z), no pi Z rotation. Painted bounds x -1.00..1.00, y 0.00..1.10, z -0.08..+0.08 (2.00 x 0.16 x 1.10 m); ink bounds x +-1.012, y 0..1.112, z +-0.092. Root at ground centre origin; hazard post side (Post_L front) faces -Z.
- **Node names:** root `BaseFence_Root`; meshes `BaseFence_Paint`, `BaseFence_ink`; 12 part empties `Post_L`, `Post_R`, `Rail_Top`, `Rail_Mid`, `Rail_Bottom`, `Corrugated`, `Wire_Row_1`, `Wire_Row_2`, `Wire_Row_3`, `Wire_Post_A`, `Wire_Post_B`, `Moss_Foot`; paint-only `Hazard_Stripe` at (-0.93, 0.65, -0.07). All positions follow the spec table except `Moss_Foot` (see below).
- **Game wiring (already present, no code change needed):** `MODEL_IDS.base.fence = 'base-fence'` (`web/model_pack.js` line 62); `data/game/base_pieces.json` fence entry (line 91); `web/game.js` `basePieceTemplate(type)` line 6896 resolves `modelPack.peek('base-fence')` and `modelSources['base.' + slot]` line 8032 reports `new:base-fence`. No missing model id or slot for the code lane to add.
- **Spec deviations / notes:** (1) The spec header says W x D x H 2.00 x 0.30 x 1.10 with the mesh inside 2.00 x 0.30, but the parts table gives 0.16 m mesh depth (z -0.07..+0.08 before style, painted bounds z +-0.08). Followed the parts table; the mesh stays inside the game's 2.00 x 0.30 collision rect (`base_pieces.json`). Verifier and audit ran with `--size 2.00,0.16,1.10`. (2) The table puts `Moss_Foot` at x -0.93 with width 0.28, which reaches x -1.07 and violates the x +-1.00 bounds and the collision rect. Shifted to x -0.86 (same 0.28 x 0.06 x 0.16 size, bounds x -1.00..-0.72); node `Moss_Foot` translation is (-0.86, 0.03, 0). (3) `Corrugated` (z +0.06) and the wire rows (z +0.04) sit on the +Z (back) side and the hazard stripe on Post_L front (z -0.07), as the table says. (4) Sheet traps avoided: no 3 m segment / 1 m grid, no mesh text; rust, moss, wire ties and hazard stripe are paint only.
- **Live build in the Blender window:** built in the open Blender window on the owner PC (Air12_Lite) through Blender MCP `execute_blender_code` / `look`, not headless. Scene cleared first, then one stage at a time: posts (3 meshes / 60 tris), rails (6 / 96), corrugated (7 / 132), wires (12 / 192, 5 materials). `finalize()` saved the pre-style `base-fence.blend` and `base-fence.glb` (dims 2.00 x 0.16 x 1.10, z 0..1.10), then the style pass ran in the same window (`STYLE_OK base-fence | paint=192 ink=192 total=384 draws=2 mats=2 atlas=1024 | 109 KB blend, 45 KB glb`) and saved `base-fence-styled.blend`, `base-fence-paint.png` and `models/base-fence/base-fence.glb`. The viewport was left framed on the styled fence in Material Preview. Workspace tooling outside this repo: `models/base-fence/build_base-fence.py` (4 stages), `models/base-fence/base_fence_live.py` (live-window driver), `models/base-fence/verify_base_fence.py`, `models/_lib/style_base_fence.py`.
- **Live build screenshots:** [01 posts window](screenshots/base-fence-build-01-posts-window.png) / [view](screenshots/base-fence-build-01-posts-view.png); [02 rails window](screenshots/base-fence-build-02-rails-window.png) / [view](screenshots/base-fence-build-02-rails-view.png); [03 corrugated window](screenshots/base-fence-build-03-corrugated-window.png) / [view](screenshots/base-fence-build-03-corrugated-view.png); [04 wires window](screenshots/base-fence-build-04-wires-window.png) / [view](screenshots/base-fence-build-04-wires-view.png); [05 pre-style window](screenshots/base-fence-build-05-prestyle-window.png) / [view](screenshots/base-fence-build-05-prestyle-view.png); [06 styled front window](screenshots/base-fence-build-06-styled-front-window.png) / [view](screenshots/base-fence-build-06-styled-front-view.png); [07 styled back window](screenshots/base-fence-build-07-styled-back-window.png) / [view](screenshots/base-fence-build-07-styled-back-view.png). Window shots are the live Blender window reduced to 1280 px wide; view shots are 1280 x 720 viewport renders.
- **In-game verification (local server on 127.0.0.1:8765, 390 x 844, branch base `984a90c`):** `modelSources['base.fence'] = 'new:base-fence'`; `modelPack.report()` loaded `base-fence` (59 loaded, 0 failed, 0 warnings); the template exposes 17 nodes (`Scene` wrapper, `BaseFence_Root`, 2 meshes, 13 empties) with meshes `BaseFence_Paint:mat_base-fence` and `BaseFence_ink:ink`, bbox min [-1.012, 0, -0.092], max [1.012, 1.112, 0.092]. After `#survive-btn` entered play and `base.enter()` was called, `basePlaceAt` placed 4 fences: 3 at map cells (7,2), (7,3), (7,4) (rot 1; centres (2203, -2449/-2447/-2445)) and 1 at cell (5,7) (rot 0; centre (2199, -2439)); all `ok:true`, wood 80 -> 64, `base.listPieces()` 4. Collision rects returned solid `{w:0.3, d:2}` for the three rot 1 pieces and `{w:2, d:0.3}` for the rot 0 piece, matching the 2.0 x 0.3 m fence footprint. Scene clones: 4 x (`BaseFence_Paint` + `BaseFence_ink`) visible, baseDraws 4, baseMeshes 4. Walk probes with `setVeh('walk')`: east fence blocked from (2201.2, -2449) at (2202.55, -2446.35), dx +1.35 / dy +2.65 (slid along the fence, did not cross x 2202.85); clear control at y -2452 moved dx +4.67 across the fence line; north fence blocked from (2199, -2440.6) at (2201.91, -2439.45), dx +2.91 / dy +1.15 (slid east, did not cross y -2439.15); clear control at x 2201.6 moved dy +4.76 across the fence line. No page or console errors.
- **In-game screenshots (390 x 844):** [hero Noon](screenshots/base-fence-390x844.png) / [hero Dawn](screenshots/base-fence-dawn-390x844.png) / [hero Night](screenshots/base-fence-night-390x844.png) / [front post Noon](screenshots/base-fence-front-390x844.png) / [back Noon](screenshots/base-fence-back-390x844.png) / [yard Dawn](screenshots/base-fence-yard-dawn-390x844.png) / [in-game front with HUD Noon](screenshots/base-fence-ingame-front-390x844.png) / [in-game Dawn with HUD](screenshots/base-fence-ingame-dawn-390x844.png). The six photo-mode captures hide the HUD; the two HUD shots are live walk-mode frames. Night capture uses the Night preset with exposure lifted to 2.2 for review (game Night exposure 0.86).
- **Not verified:** live Pages deploy (branch not merged), touch placement of the fence on a real phone, Hollow/raider pathing against the fence in a live raid (colliders are solid; no raid simulation was run), real-device frame rate, terrain slope fit on every lot cell (the 4 test pieces sat on the Lee Street lot ground), and manual mouse/keyboard input in the Blender window (driven by MCP only).

### The 23 building slots

| Model id | Building | Footprint W x D (m) | Height (m) | Anchor `(x, y)`, yaw |
|---|---|---|---|---|
| `apartment-block` | Small-town apartments | 18 x 12 | 7.5 | (3823.3, -3034.1), 358.8 deg |
| `char-and-grill` | Char & Grill | 13 x 9 | 5.0, pylon sign to 8.0 | (2254.3, -2592.9), 267.6 deg |
| `commercial-storefront` | Commercial storefront | 16 x 12 | 5.5 | (2484.6, -2522.8), 75.9 deg |
| `country-church` | Country church | 15 x 22 | nave 6.0, steeple 12.0 | (2503.6, -2430.6), 88.4 deg |
| `cypress-savings-bank` | Cypress Savings Bank | 24 x 14 | 6.5 | (2531.5, -2691.8), 108 deg |
| `deli-mile` | Deli Mile | 7 x 9 | 5.0 | (2200.2, -2692.6), 87.8 deg |
| `fire-station` | Fire station | 16 x 12 | 5.5, hose tower 9.0 | (2347.6, -2595), 33.9 deg |
| `fishing-pier` | The Shallows fishing pier | 2.5 x 18 | 2.2 | (1622, -2374), 90 deg |
| `garage-shed` | Garage / tool shed | 6 x 5 | 3.6 | (5424.9, 3316.7), 179.6 deg |
| `high-school` | Lauderdale County High School | 126 x 52 | 9.5 | (2782.9, -2121.8), 197.3 deg |
| `lakeside-cabin` | Lakeside cabin | 10 x 8 | 4.5 | (1521.1, -2376), 160.5 deg |
| `metal-barn` | Metal barn | 18 x 12 | 4.5 eaves, 6.5 ridge | (2348.6, 4149.9), 268 deg |
| `mobile-home` | Mobile home | 16 x 4 | 3.6 | (5434, 3200.2), 244.7 deg |
| `orchard-coop-stand` | The Orchard farm co-op stand | 8 x 6 | 4.0 | (2200, 4050), 183.1 deg |
| `park-pavilion` | Park pavilion | 8 x 5 | 4.0 | (2255.9, -2497.8), 325.4 deg |
| `pinewood-outlet` | Pinewood Outlet | 28 x 20 | 6.5 | (2109.7, -2690.2), 179.2 deg |
| `public-library` | Rogersville Public Library | 16 x 12 | 6.0 | (2528.1, -2612.1), 83.3 deg |
| `ranch-house` | Ranch house | 15 x 11 | 4.5 | (2567.5, -2320.1), 0 deg |
| `redrock-fuel` | Redrock Fuel | 24 x 16 | canopy 5.5, kiosk 3.5 | (2476.8, -2668.4), 258.4 deg |
| `self-storage` | Cypress Mini Storage | 56 x 30 | 4.5 | (2245.2, -3044.8), 266.3 deg |
| `shoals-tire-and-wheel` | Shoals Tire & Wheel | 15 x 11 | 5.5 | (2374.4, -2641.3), 252.6 deg |
| `sombrero-express` | Sombrero Express | 11 x 9 | 5.0, tower sign to 8.0 | (2572.3, -2691.7), 158.8 deg |
| `sunshine-car-wash` | Sunshine Car Wash | 16 x 9 | 5.0 | (2266.2, -2746.9), 270.7 deg |

Other building ids in `concept_art/models.json` (`farmhouse`, `town-hall`,
`sports-complex-fieldhouse`, `hometown-fuel`, `bluebird-fuel-and-mart`,
`route-72-grill`, `hearthstone-pizza`, `casa-rosita`,
`corner-pocket-billiards`, `shoals-family-dental`, `creekbank-winery`,
`auto-parts-store`, `broken-span-bridge`, `north-gate-checkpoint`,
`cemetery-gate`) stay reserved. A model for one of those needs a new placement
row in `data/game/building_overrides.json` before it can swap.

`raider-night` is also reserved (not used by the current game).
