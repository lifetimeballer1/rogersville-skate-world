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

`weapon-skateboard` was rebuilt in the ink-and-paint style
(`models/specs/weapon-skateboard.md`, `weapons_sheet.webp` 01 Skateboard —
Melee Weapon): worn 80 cm skateboard with re-taped grip, chipped sage paint
underside with a faded rust-orange wing graphic, steel trucks and scuffed cream
wheels. 12 parts (11 hull, 1 detail `Grip_Patch`), 528 paint tris + 516 ink
tris = 1,044, 2 draws, 2 materials (`mat_weapon-skateboard`, `ink`), one 1024
px hand-painted atlas (`models/weapon-skateboard/weapon-skateboard-paint.png`,
12 tiles, 3 value bands + hatching). Paint is one mesh `WeaponSkateboard_Paint`
plus one merged ink mesh `WeaponSkateboard_ink`; the deck is 0.014 m thick and
hulled, the 0.010 m grip patch is a painted detail on the deck.
`WeaponSkateboard_ink` covers the 11 hull parts at 0.004 m (item class). The
ink material follows the style/verifier rule (roughness 1.0, specular 0,
backface cull, no `COLOR_0`) instead of the 0.95 / 0.10 / `Col` text in the
spec; `Col` 3-step vertex colour is on the painted mesh only. Plain static
item: no empties (the grip point (0, 0.09, -0.10) is a spec number, not a
node). The weapons sheet `refs/weapons_sheet.webp` is not in the repo tree at
this base, so the build follows the spec part table literally. Builder scripts:
`models/weapon-skateboard/build/`. Editable source
`models/weapon-skateboard/weapon-skateboard.blend` (packed atlas); GLB 92,244
bytes, SHA-256
`68fc1a6ce098d2f92eb1a71e8bc144093c0c8eccdfafe5629a9a91218582b94f`.
`weapon-crowbar` was rebuilt in the ink-and-paint style
(`models/specs/weapon-crowbar.md`, `weapons_sheet.webp` 02 Crowbar): 60 cm
rusty steel crowbar with a bent, forked chisel tip at -Z and a flattened pry
end at +Z. 7 parts (7 hull, 0 detail), 312 paint tris + 312 ink tris = 624,
2 draws, 2 materials (`mat_weapon-crowbar`, `ink`), one 1024 px hand-painted
atlas (`models/weapon-crowbar/weapon-crowbar-paint.png`, 7 tiles, 3 value
bands + hatching). Paint is one mesh `WeaponCrowbar_Paint` plus one merged
ink mesh `WeaponCrowbar_ink`; the ink shell covers all 7 hull parts at
0.004 m (item class). The ink material follows the style/verifier rule
(roughness 1.0, specular 0, backface cull, no `COLOR_0`) instead of the
0.95 / 0.10 / `Col` text in the spec; `Col` 3-step vertex colour is on the
painted mesh only. Plain static item: no empties (the grip point
(0, 0.03, 0.18) is a spec number, not a node). The weapons sheet
`refs/weapons_sheet.webp` is not in the repo tree at this base, so the build
follows the spec part table literally. Builder scripts:
`models/weapon-crowbar/build/`. Editable source
`models/weapon-crowbar/weapon-crowbar.blend` (packed atlas); GLB 69,748
bytes, SHA-256
`1d7616b6ecd98a25672f6fd50bf6e23d1a49767d1007b9a22821e3aee6ee6657`.
`weapon-hammer-claw` was rebuilt in the ink-and-paint style
(`models/specs/weapon-hammer-claw.md`, `weapons_sheet.webp` 03 Hammer — Claw):
33 cm worn claw hammer with a wooden handle, tape wrap and a rusted steel head
with a chipped claw. 6 parts (6 hull, 0 detail), 308 paint tris + 308 ink tris
= 616, 2 draws, 2 materials (`mat_weapon-hammer-claw`, `ink`), one 1024 px
hand-painted atlas (`models/weapon-hammer-claw/weapon-hammer-claw-paint.png`,
6 tiles, 3 value bands + hatching). Paint is one mesh `WeaponHammerClaw_Paint`
plus one merged ink mesh `WeaponHammerClaw_ink`; the ink shell covers all 6
hull parts at 0.004 m (item class). The ink material follows the style/verifier
rule (roughness 1.0, specular 0, backface cull, no `COLOR_0`) instead of the
0.95 / 0.10 / `Col` text in the spec; `Col` 3-step vertex colour is on the
painted mesh only. Plain static item: no empties (the grip point
(0, 0.025, 0.09) is a spec number, not a node). The weapons sheet
`refs/weapons_sheet.webp` is not in the repo tree at this base, so the build
follows the spec part table literally. Builder scripts:
`models/weapon-hammer-claw/build/`. Editable source
`models/weapon-hammer-claw/weapon-hammer-claw.blend` (packed atlas); GLB 69,760
bytes, SHA-256
`cff9a55f377c3e606598e7d165da1e4f6424c121d85140891f22cddcebaeab31`.
`weapon-hatchet` was rebuilt in the ink-and-paint style
(`models/specs/weapon-hatchet.md`, `weapons_sheet.webp` 04 Hatchet): 45 cm camp
hatchet with a hickory handle, leather grip wrap and a worn steel head with a
bevelled edge and a notched poll. 7 parts (7 hull, 0 detail), 336 paint tris +
336 ink tris = 672, 2 draws, 2 materials (`mat_weapon-hatchet`, `ink`), one
1024 px hand-painted atlas (`models/weapon-hatchet/weapon-hatchet-paint.png`,
7 tiles, 3 value bands + hatching). Paint is one mesh `WeaponHatchet_Paint`
plus one merged ink mesh `WeaponHatchet_ink`; the ink shell covers all 7 hull
`weapon-kitchen-knife` was rebuilt in the ink-and-paint style
(`models/specs/weapon-kitchen-knife.md`, `weapons_sheet.webp` 05 Kitchen
Knife): 26 cm worn kitchen knife with a stained, sharpened steel blade and a
black polymer handle with three rivets. 8 parts (8 hull, 0 detail), 300 paint
tris + 300 ink tris = 600, 2 draws, 2 materials (`mat_weapon-kitchen-knife`,
`ink`), one 1024 px hand-painted atlas
(`models/weapon-kitchen-knife/weapon-kitchen-knife-paint.png`, 8 tiles, 3
value bands + hatching). Paint is one mesh `WeaponKitchenKnife_Paint` plus one
merged ink mesh `WeaponKitchenKnife_ink`; the ink shell covers all 8 hull
parts at 0.004 m (item class). The ink material follows the style/verifier
rule (roughness 1.0, specular 0, backface cull, no `COLOR_0`) instead of the
0.95 / 0.10 / `Col` text in the spec; `Col` 3-step vertex colour is on the
painted mesh only. Plain static item: no empties (the grip point
(0, 0.025, 0.02) is a spec number, not a node). The weapons sheet
`refs/weapons_sheet.webp` is not in the repo tree at this base, so the build
follows the spec part table literally. Builder scripts:
`models/weapon-hatchet/build/`. Editable source
`models/weapon-hatchet/weapon-hatchet.blend` (packed atlas); GLB 73,240 bytes,
SHA-256
`4777a2d9fa981f411e4c95dfd1cc2639342a36e742c7a22480e530092dcd6395`.
(0, 0.012, 0.075) is a spec number, not a node). The weapons sheet
`refs/weapons_sheet.webp` is not in the repo tree at this base, so the build
follows the spec part table literally. Builder scripts:
`models/weapon-kitchen-knife/build/`. Editable source
`models/weapon-kitchen-knife/weapon-kitchen-knife.blend` (packed atlas); GLB
74,384 bytes, SHA-256
`9abf48f266f2c4f7352409ea880341f50ee18d555eae9cd1a8b2cb1d78ab6110`.
`weapon-bat` was rebuilt in the ink-and-paint style
(`models/specs/weapon-bat.md`, night raid sheet 05 Player defending / 06
Raider A — Bat, also used on `raider-night`): 78 cm wooden baseball bat with a
worn tape grip, scuffs and a dark red paint smudge. 6 parts (6 hull, 0
detail), 328 paint tris + 328 ink tris = 656, 2 draws, 2 materials
(`mat_weapon-bat`, `ink`), one 1024 px hand-painted atlas
(`models/weapon-bat/weapon-bat-paint.png`, 6 tiles, 3 value bands +
hatching). Paint is one mesh `WeaponBat_Paint` plus one merged ink mesh
`WeaponBat_ink`; the ink shell covers all 6 hull parts at 0.004 m (item
class). The ink material follows the style/verifier rule (roughness 1.0,
specular 0, backface cull, no `COLOR_0`) instead of the 0.95 / 0.10 / `Col`
text in the spec; `Col` 3-step vertex colour is on the painted mesh only.
Plain static item: no empties (the grip point (0, 0.035, 0.22) is a spec
number, not a node). The 12-sided parts use closed dodec prisms: Barrel is
dodec 4 rings flat caps (92 tris, spec 88), Taper is dodec 3 rings flat caps
(68, spec 60), Handle is oct 3 rings fan caps (48, spec 60), so the paint
total stays the spec 328 (92+68+48+48+28+44); Grip_Tape 48, Tape_Wrap_B 28
and Knob 44 match the part table. The night raid sheet
`references/night_raid_sheet.webp` is not in the repo tree at this base, so
the build follows the spec part table literally. Builder scripts:
`models/weapon-bat/build/`. Editable source
`models/weapon-bat/weapon-bat.blend` (packed atlas); GLB 86,916 bytes, SHA-256
`cdbb43a58083a9b4cc9c0cd34710eb170d3fe679dce69c7c7b0b85a425e0f0b0`.
`weapon-rifle` was rebuilt in the ink-and-paint style
(`models/specs/weapon-rifle.md`, night raid sheet 06 Raider C — Rifle; the
owner allows guns): 95 cm scoped bolt-action rifle with a worn wood stock,
dark steel barrel and receiver, magazine and sling swivel. 16 parts (16 hull,
0 detail), 716 paint tris + 716 ink tris = 1432, 2 draws, 2 materials
(`mat_weapon-rifle`, `ink`), one 1024 px hand-painted atlas
(`models/weapon-rifle/weapon-rifle-paint.png`, 16 tiles, 3 value bands +
hatching). Paint is one mesh `WeaponRifle_Paint` plus one merged ink mesh
`WeaponRifle_ink`; the ink shell covers all 16 hull parts at 0.004 m (item
class). The ink material follows the style/verifier rule (roughness 1.0,
specular 0, backface cull, no `COLOR_0`) instead of the 0.95 / 0.10 / `Col`
text in the spec; `Col` 3-step vertex colour is on the painted mesh only.
Plain static item: no empties (the grip points (0, 0.05, 0.12) and
(0, 0.06, -0.20) are spec numbers, not nodes). Closed 8-sided prisms cannot
give 72 tris, so Barrel is oct 5 rings flat caps (76, spec 72) and Scope_Tube
is oct 4 rings flat caps (60, spec 64); the other 14 parts match the part
table, paint total 716. Paint x max is 0.0255 m (bolt handle at x 0.013 ±
0.0125), the spec 0.026 bound rounded to 3 decimals. The night raid sheet
`references/night_raid_sheet.webp` is not in the repo tree at this base, so
the build follows the spec part table literally. Builder scripts:
`models/weapon-rifle/build/`. Editable source
`models/weapon-rifle/weapon-rifle.blend` (packed atlas); GLB 153,132 bytes,
SHA-256 `a64e4b5a95de0d2fd4244759ed120a5de2ee6ace11a0ad6fa7a2f1bec12cb02d`.
`tool-wrench-adjustable` was rebuilt in the ink-and-paint style
(`models/specs/tool-wrench-adjustable.md`, weapons sheet 06 Wrench —
Adjustable): 20 cm adjustable wrench with a pitted steel jaw, knurled adjust
wheel and a hole in the handle end. 7 parts (7 hull, 0 detail), 324 paint tris
+ 324 ink tris = 648, 2 draws, 2 materials (`mat_tool-wrench-adjustable`,
`ink`), one 1024 px hand-painted atlas
(`models/tool-wrench-adjustable/tool-wrench-adjustable-paint.png`, 7 tiles, 3
value bands + hatching). Paint is one mesh `ToolWrenchAdjustable_Paint` plus
one merged ink mesh `ToolWrenchAdjustable_ink`; the ink shell covers all 7
hull parts at 0.004 m (item class). The ink material follows the
style/verifier rule (roughness 1.0, specular 0, backface cull, no `COLOR_0`)
instead of the 0.95 / 0.10 / `Col` text in the spec; `Col` 3-step vertex
colour is on the painted mesh only. Plain static item: no empties (the grip
point (0, 0.01, 0.05) is a spec number, not a node). All 7 parts hit their
spec tri counts (64+44+56+36+40+40+44 = 324). Paint bounds z -0.0995..0.10 m:
the spec -0.10 is the 3-decimal rounding of Jaw_Fixed at -0.077 ± 0.0225. The
weapons sheet `refs/weapons_sheet.webp` is not in the repo tree at this base,
so the build follows the spec part table literally. Builder scripts:
`models/tool-wrench-adjustable/build/`. Editable source
`models/tool-wrench-adjustable/tool-wrench-adjustable.blend` (packed atlas);
GLB 80,332 bytes, SHA-256
`44b789745d40a2d4df6e701b242fed401ce89f065f657c5d466b49a3c113dc48`.
`tool-flashlight` was rebuilt in the ink-and-paint style
(`models/specs/tool-flashlight.md`, weapons sheet 07 Flashlight): 15 cm
rubber-armoured flashlight with an olive-green body, ribbed grip ring, warm
paint-only lens (not emissive) and tail switch. 7 parts (6 hull, 1 detail),
308 paint tris + 284 ink tris = 592, 2 draws, 2 materials
(`mat_tool-flashlight`, `ink`), one 1024 px hand-painted atlas
(`models/tool-flashlight/tool-flashlight-paint.png`, 7 tiles, 3 value bands +
hatching). Paint is one mesh `ToolFlashlight_Paint` plus one merged ink mesh
`ToolFlashlight_ink`; the ink shell covers the 6 hull parts at 0.004 m (item
class); `Lens` is a 12-sided detail disc left as painted detail on the head
carrier. The ink material follows the style/verifier rule (roughness 1.0,
specular 0, backface cull, no `COLOR_0`) instead of the 0.95 / 0.10 / `Col`
text in the spec; `Col` 3-step vertex colour is on the painted mesh only.
Plain static item: no empties (the grip point (0, 0.025, 0.02) is a spec
number, not a node). Closed 12-sided prisms cannot give 60 tris, so Head is
dodec 3 rings flat caps (68, spec 60) and Bezel is rect 4 rings fan caps (32,
spec 40); the other 5 parts match the part table, paint total 308. The
weapons sheet `refs/weapons_sheet.webp` is not in the repo tree at this base,
so the build follows the spec part table literally. Builder scripts:
`models/tool-flashlight/build/`. Editable source
`models/tool-flashlight/tool-flashlight.blend` (packed atlas); GLB 77,688
bytes, SHA-256
`f54ffb4c4f0d1acc8cfde8a56dacde47c54e8a73bf1a641dad59e7528f876886`.
`tool-multi-tool` was rebuilt in the ink-and-paint style
(`models/specs/tool-multi-tool.md`, weapons sheet 08 Multi-Tool): 11 cm
folded multi-tool, closed, with steel plier jaws and two worn handles with a
folded tool stack. 8 parts (7 hull, 1 detail), 320 paint tris + 284 ink tris
= 604, 2 draws, 2 materials (`mat_tool-multi-tool`, `ink`), one 1024 px
hand-painted atlas (`models/tool-multi-tool/tool-multi-tool-paint.png`, 8
tiles, 3 value bands + hatching). Paint is one mesh `ToolMultiTool_Paint` plus
one merged ink mesh `ToolMultiTool_ink`; the ink shell covers the 7 hull parts
at 0.004 m (item class); `Tool_Stack` is a 0.008 m detail row left as painted
detail between the handles. Folded pose only (the 17 cm open pose is not
modelled). The ink material follows the style/verifier rule (roughness 1.0,
specular 0, backface cull, no `COLOR_0`) instead of the 0.95 / 0.10 / `Col`
text in the spec; `Col` 3-step vertex colour is on the painted mesh only.
Plain static item: no empties (the grip point (0, 0.012, 0.02) is a spec
number, not a node). Closed 8-sided prisms cannot give 40 or 56 tris, so the
handles are oct 4 rings flat caps (60 each, spec 56) and `Plier_Pivot` is an
oct column along Y, 2 rings, fan caps (32, spec 40); the other 6 parts match
the part table, paint total 320. The weapons sheet `refs/weapons_sheet.webp`
is not in the repo tree at this base, so the build follows the spec part
table literally. Builder scripts: `models/tool-multi-tool/build/`. Editable
source `models/tool-multi-tool/tool-multi-tool.blend` (packed atlas); GLB
83,040 bytes, SHA-256
`28d1314a9bb3439912d15ebbfb70a6e58045c4c0df2282a9c9364fdffbf22113`.
`tool-duct-tape` was rebuilt in the ink-and-paint style
(`models/specs/tool-duct-tape.md`, weapons sheet 09 Duct Tape): 11 cm roll of
grey duct tape standing on its base, with a worn edge and a short peeled tab
at the front. 6 parts (4 hull, 2 detail), 472 paint tris + 360 ink tris = 832,
2 draws, 2 materials (`mat_tool-duct-tape`, `ink`), one 1024 px hand-painted
atlas (`models/tool-duct-tape/tool-duct-tape-paint.png`, 6 tiles, 3 value
bands + hatching). Paint is one mesh `ToolDuctTape_Paint` plus one merged ink
mesh `ToolDuctTape_ink`; the ink shell covers the 4 hull parts at 0.004 m
(item class); `Roll_Top` (top lip) and `Peel_Tab` are detail rows left as
painted detail on the roll. The parts are the spec's closed solids: the core
is a solid 8-sided column inside the roll, and the top-view tile paints the
tape rings and the cardboard core hole. The ink material follows the
style/verifier rule (roughness 1.0, specular 0, backface cull, no `COLOR_0`)
instead of the 0.95 / 0.10 / `Col` text in the spec; `Col` 3-step vertex
colour is on the painted mesh only. Plain static item: no empties (the grip
point (0, 0.03, 0) is a spec number, not a node). Closed 24-sided prisms can
only give 48k or 48k−4 tris and closed 8-sided prisms 16k or 16k−4, so the
per-part table counts are not reachable; the sidedness is kept (24-gon roll,
8-gon core, rect tab) and the ring counts give the exact spec totals: paint
472 (Roll_Outer 96, Roll_Top 92, Core 76, Roll_Base_Ring 92, Tape_Edge 96,
Peel_Tab 20) and ink 360. The weapons sheet `refs/weapons_sheet.webp` is not
in the repo tree at this base, so the build follows the spec part table
literally. Builder scripts: `models/tool-duct-tape/build/`. Editable source
`models/tool-duct-tape/tool-duct-tape.blend` (packed atlas); GLB 99,660
bytes, SHA-256
`e5b6722a10c387efe79af36ce328f1b99a026af9b79def9349d7ca6d44612f65`.
`tool-rope-coiled` was rebuilt in the ink-and-paint style
(`models/specs/tool-rope-coiled.md`, weapons sheet 10 Rope — Coiled): 5 m
natural-fiber rope coiled to Ø 0.22 m, lying flat, with three stacked loops,
a centre wrap, a tie band, a loose end to +X and a frayed tip. 7 parts (7
hull, 0 detail), 388 paint tris + 388 ink tris = 776, 2 draws, 2 materials
(`mat_tool-rope-coiled`, `ink`), one 1024 px hand-painted atlas
(`models/tool-rope-coiled/tool-rope-coiled-paint.png`, 7 tiles, 3 value bands
+ hatching). Paint is one mesh `ToolRopeCoiled_Paint` plus one merged ink mesh
`ToolRopeCoiled_ink`; the ink shell covers all 7 parts at 0.004 m (item
class). The ink material follows the style/verifier rule (roughness 1.0,
specular 0, backface cull, no `COLOR_0`) instead of the 0.95 / 0.10 / `Col`
text in the spec; `Col` 3-step vertex colour is on the painted mesh only.
Plain static item: no empties (the grip point (0, 0.034, 0) is a spec number,
not a node). Torus grids (2nm tris) and closed prism counts (16k / 16k−4,
8k / 8k−4) cannot give the table's 72 / 56 torus rows, so the spec shapes are
kept with counts chosen to hit the exact spec totals: the 3 loops and
`Wrap_Mid` are torus 8 major × 4 minor (64 each), `Tie_Band` is a rect
6 rings flat (44), `Loose_End` and `Fray_Tip` are oct 3 rings flat (44 each);
paint 388 and ink 388. The weapons sheet `refs/weapons_sheet.webp` is not in
the repo tree at this base, so the build follows the spec part table. Builder
scripts: `models/tool-rope-coiled/build/`. Editable source
`models/tool-rope-coiled/tool-rope-coiled.blend` (packed atlas); GLB 108,440
bytes, SHA-256
`f8144aa648c6dc8505a18f256d1ad14840010a4505f5908e3aef9abeb977058d`.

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

Branch `model/base-house-fix2` (off `feat/rogersville-skate-world` at `03c690f`, after PR #52)
closes the P0/P1 list from the "Re-score: base house fix pass" critic note
(`docs/critic-new-assets.md` line 446+). Geometry and the node contract are kept
except `carport_fascia_outer`, moved 0.13 m in and 0.023 m down to sit flush on the
outer beam face (P0-2); the 9 tile painters in `models/_lib/base_house_style.py`
(3 x 3 grid of 341 px tiles) are kept and retuned. The ink shell is now one merged
`BaseHouse_ink` mesh built from three thickness groups (P0-1).

| Paint tris | Ink tris | Total | Hull parts | Skipped | Dropped | Draws | Atlas | GLB |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2,888 | 2,728 | 5,616 | 97/105 | 8 | 0 | 2 | 1024 | 480 KB |

- **Verifier:** `PASS base-house buildings 480KB nodes=108 mats= 2 tris= 5616 W=7.25 D=13.55 H=3.46 minY=+0.000 foot(paint) ok: 7.2x13.5 vs 7.2x13.5 (-0%/-0%) hgt ok 3.46/3.2 (+8%)   bdraws=2 paint=2888 ink=2728 steps=2845/1030/1755 hullcov=0.080m/94.5% hullparts=97/97 partacc=105/97/8 size=480KB bhcontract=ok`; `VERIFY_DONE fails=0`.
- **Tests and audit:** `node tests/js/base_house_glb_swap_test.mjs` PASS (`PASS GLB swap hook: accepted swap keeps 12 colliders and 15 node names; drift rejected`); `python tools/check_model_spec.py models/specs/base-house.md` PASS (`PASS base-house`, 1/1); `audit_model.py --class building --size 7.2,13.5,3.44 --expected BaseHouse_Paint` on `base-house-styled.blend` with the exported GLB beside it PASS 11/11 (`SUMMARY: PASS - 11 of 11 rules passed`; R06 tris=5616, R07 7.200/13.500/3.442, R09 mats=2, R10 492,468 B). `pytest` is not installed in this workspace; `tests/test_base_house_gaps.py` was not re-run.
- **Skipped hull parts (8):** unchanged: `front_door_handle` (0.07 m), `front_window_1_nail_1..4` (0.044 m each), `board_rack_nail_1..3`; all 97 other parts are hulled, none dropped.
- **GLB:** 492,468 bytes (SHA-256 `4b74c2967a88507618eedfa9ef390bbd3504b28e012aab54b771ec44770b8262`), 108 nodes (root `base-house`, 105 preserved empties, 2 meshes `BaseHouse_Paint`, `BaseHouse_ink`), 2 materials (`mat_base-house`, `ink`), one embedded 1024 px PNG atlas, 2 draws. Root extras unchanged (`style=painted-ink-v1`, `source_mesh_count=105`, `source_tris=2888`, `source_bounds=[-3.0, 0.0, -5.5, 4.2, 3.4425, 7.9998]`, `hull_skips`, `dropped_parts=[]`, `preserved_nodes`); `BaseHouse_ink` extras: `hull_parts` (97 rows) and `ink_groups` (`heavy` 0.030 m / 15 parts, `thin` 0.016 m / 80 parts, `edge` 0.010 m / 2 parts).
- **Axes and fit:** unchanged: +X east/front, +Y up, +Z south, `rotate_z = False`, game placement `(2192, -2446)`; paint bounds x `-3.0..4.2`, z `-5.5..8.0` (7.2 x 13.5 m), height 3.46 m with ink vs 3.2 m ridge spec (+8%; chimney top 3.44 m). Collision and anchors in `web/base_house_site.js` are untouched.
- **Node contract:** all 14 contract nodes plus all 105 source mesh names are kept; node centres stay inside verifier tolerances. Largest non-contract centre drift is 0.132 m (`carport_fascia_outer`, moved flush on the beam); roof bbox overhang centres +0.05 / +0.02 m and `roof_shingle_patch` 0.122 m are unchanged; steps centre x 3.60 is unchanged.
- **Fix pass 2 — ink weight hierarchy (P0-1):** `style_building.build_ink_shell_weighted()` builds the ink shell per thickness group from the hull copies and joins them into one `BaseHouse_ink` mesh (2,728 tris, 1 draw, same hull manifest 97/97, hullcov 0.080 m / 94.5% inside the 0.085 m tolerance): heavy 0.030 m on the 15 silhouette parts (`house_body`, `foundation`, `house_corner_trim`, `house_water_table`, `roof`, `roof_shingle_rows`, `roof_shingle_patch`, `roof_shingle_lift_1..3`, `roof_ridge_cap`, `roof_rake_trim`, `roof_eave_fascia`, `carport`, `carport_roof_ribs`); thin 0.016 m on the 80 other hulled interior/small parts (window frames, headers, sills, mullions, glass, door, door planks, X boards, steps, posts, caps, footings, beams, ledger, rafters, downpipe, vents, chimney, woodpile, board rack, trim); 0.010 m edge line on `carport_fascia_outer` and `carport_beam_outer`. At 390 px the 0.030 m contour reads ~3-4 px, the 0.016 m line ~2 px on frames/planks/steps, and the 0.010 m edge line ~1 px on the carport band edges (see the close-up shots).
- **Fix pass 2 — carport frame band (P0-2):** root cause found: the `col_steps()` frame lift tested `c.y <= 4.0` (the rotated-layout building sign), but the base-house carport sits at Blender y < -4.0, so no carport frame face had ever left the dark `Col` step; fixed to `c.y >= -4.0: continue`. `carport_fascia_outer` moved from `(0, -7.97, 2.04)` to `(0, -7.84, 2.017)` so the fascia sits flush on the outer beam face at y = -7.87 (fascia face z 1.947..2.087, beam face z 1.827..1.947) under a 0.13 m tin roof overhang. Sunlit south faces of the fascia, the outer beam and the carport roof edge (tin sheet + rib end faces) are on `Col (1,1,1)`; other vertical carport roof edge faces go to mid. Timber light band lifted from `#907060` to `#A88A76` (168/138/118) with lighter strokes; fascia and beam ink are the 0.010 m edge group. Side-noon sample (390 x 844, surface points on the band): fascia + beam band median **46.4 sRGB** (mean 41.1, p10 4.6, p90 67.0, 75.7% > 20; was 3.1 median in the critic re-score), fascia face 44.7, beam face 48.5, tin roof edge 119.9, tin edge + fascia + beam 57.5; with the ink hidden the band reads 46.2, so the ink shell is no longer what darkens the band. Side-noon carport roof plane median 59.5; only the soffit stays dark (6.7).
- **Fix pass 2 — day roof vs walls (P1-3):** SidingCream lifted: base `242/232/212`, light `252/244/229`, dark `208/193/168` sRGB (was 233/220/196 base). Same-sampler medians: front-noon east wall 111.7 sRGB (pass 1: 104.4), back-noon west wall 180.2 (172.2), back-noon north roof slope 175.6 (178.1), front-noon south roof slope 180.5 (180.5). Shingle light band 218/198/174 (from 214/194/170). The Shingle light band was first dropped 4% (206/187/164) to lower the day roof; at Night 0.86 the grade is steep in the dark range and the shaded south roof plane median fell from 20.1 to 17.8 sRGB (41.6% > 20), so that drop was reverted and the walls were lifted instead. Result: the roof is a little under the sunlit walls in the back-noon view (175.6 vs 180.2) and stays at the night floor: Night 0.86 south roof plane median **20.1 sRGB** (mean 18.8, p10 0.6, p90 32.5, 50.5% > 20; pass 1: 20.1 / 51.4%), course lines and tabs readable, no emission. In the front-noon view the sunlit roof top (180.5) stays brighter than the shaded front wall (111.7): the noon sun hits the roof while the east front wall is in shade, so "roof under wall" cannot be met there without bleaching the walls (about +40 sRGB on the east wall, which would push the sunlit west wall towards clipping) or dropping the roof below the Night 0.86 floor; this is not claimed as fixed and needs an owner ruling if the front-noon relation is required.
- **Fix pass 2 — evidence (P1-4):** [front Noon](screenshots/base-house-fix2-front-noon-390x844.png) / [back Noon](screenshots/base-house-fix2-back-noon-390x844.png) / [side Noon](screenshots/base-house-fix2-side-noon-390x844.png) / [close-up front](screenshots/base-house-fix2-closeup-front-noon-390x844.png) / [close-up carport](screenshots/base-house-fix2-closeup-carport-noon-390x844.png) / [dawn](screenshots/base-house-fix2-dawn-390x844.png) / [night 0.86](screenshots/base-house-fix2-night-0.86-390x844.png) / [night front 0.86](screenshots/base-house-fix2-night-front-0.86-390x844.png) / [in-game walk Noon HUD, front-lit](screenshots/base-house-fix2-ingame-noon-390x844.png) / [in-game walk Night 0.86 HUD](screenshots/base-house-fix2-ingame-night-390x844.png) / [atlas + wireframe sheet](screenshots/base-house-fix2-atlas-wireframe.png). The 9 superseded `models/screenshots/base-house-fix-*.png` files were removed. All shots were retaken only on the final GLB hash (`4b74c296`).
- **Lighting and night shots:** photo captures use the real game presets and exposures on the game canvas (Noon 0.97, Dawn 0.94, Night 0.86, no exposure lift). The two HUD shots are walk mode in survival at 390 x 844 with the HUD on: Noon shot from the south-west (sunlit south wall, carport and tin roof; player offset via `camLook.yaw`), Night shot at survival night progress 0.983 (HUD phase Night; daynight key blend f=0.93 Dusk->Night at that progress: moon colour 93% Night, sunI about 0.94, tone-mapping exposure 0.86) from the front/east side; the photo night 0.86 and night-front 0.86 shots use the pure Night key (sunI 0.86, exposure 0.86). In-game check from the capture log: `modelSource=new:base-house`, loaded, 14/14 contract nodes, 2 visual meshes, 5,616 visual tris, 0 page/console errors; capture logs (`meta-photo.json`, `meta-ingame.json`) in the workspace record the GLB bytes + SHA-256 (`492,468 B`, `4b74c296…`).
- **Layout, piers and terrain (unchanged):** body 6 x 8 m, carport south with 4 posts, woodpile NW, board rack at local (-2.0, 6.5), steps local x 3..4.2, z +-0.8; roof ridge along X; concrete piers 0.34 m; house ground -9.0418; terrain gaps on the downhill NE/steps side (<=0.21 m) and SW burial come from the web fit and were not changed.
- **Live build and style pass:** run in the open Blender window on the owner PC (Air12_Lite) through Blender MCP, not headless. All 7 stages + finalize were re-run for the fascia move (105 meshes, 2,888 tris, dims 7.20 x 13.50 x 3.44) and the style pass was re-run in the same window (`run_style_live()`, style modules reloaded): paint=2888, ink=2728, total=5616, draws=2, mats=2, atlas=1024, 480 KB GLB; `models/base-house/base-house.glb` was updated from the live export. Workspace files (outside this repo): `models/base-house/build_base-house.py`, `base_house_live.py`, `base_house.blend`, `base-house-styled.blend`, `base-house-paint.png`, `models/_lib/base_house_style.py`, `style_building.py`.
- **Not verified:** critic re-score (the 7/10 FAIL was not re-judged by a reviewer), live Pages deploy (branch not merged), phone touch/frame rate, terrain fit on the lot (web fit unchanged), manual mouse/keyboard in the Blender window (MCP only), `pytest tests/test_base_house_gaps.py` (pytest not installed in this workspace), sheet/atmosphere match (`house_sheet` absent).

### Scrap-and-wire fence (`base-fence`)

The 2 m scrap-and-wire fence panel for `MODEL_IDS.base.fence` (`web/model_pack.js` line 62) and the `fence` entry in `data/game/base_pieces.json` (line 91: w 2, d 0.3, h 1.1, cost wood 4, hp 80). Rebuilt to the fixed `models/specs/base-fence.md` (class base, ink 0.008 m, 17 parts, 608 paint tris) with the `create-game-assets` skill and the same ink-and-paint gate as base-house. The task line said "building class ink 0.030 m", but the fixed spec sets class base and 0.008 m ink (0.030 m would swallow the 0.022 m wires and 0.036 m corrugated sheet, and `tools/check_model_spec.py` enforces the class table); the spec was followed. The spec's ink material line says roughness 0.95 / specular 0.10, but the shared style gate (`style_rider.make_ink_material`, `verify_game_glb.py`) requires roughness 1.0 / specular 0 and that is what the GLB carries (same as base-house).

| Paint tris | Ink tris | Total | Hull parts | Skipped | Dropped | Draws | Atlas | GLB |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 608 | 608 | 1,216 | 17/17 | 0 | 0 | 2 | 1024 | 111 KB |

- **Spec doc fix:** `models/specs/base-fence.md` had the wire/corrugated trap bullet repeated 8 times in `## Sheet traps`; deduplicated to 1 (same PR). `python tools/check_model_spec.py models/specs/base-fence.md` -> `PASS base-fence / 1/1 specs pass`.
- **Gate:** `python models/_lib/verify_game_glb.py base-fence` PASS (`paint=608 ink=608 total=1216 hullparts=17/17 partacc=17/17/0 bdraws=2 steps=431/264/214 hullcov=0.014m/100.0% size=111KB`, 114,004 B, SHA-256 `dc8ce1744de7b9643a76e5b1511003680b67b97af63588ba38c8a2b2d079496c`); `audit_model.py --class item --size 2.04,0.30,1.10 --expected BaseFence_Paint` PASS 11/11 on `base-fence-styled.blend` (R06 tris=1216 cap 3000, R07 2.040/0.300/1.100, R09 mats=2, R10 114,004 B cap 409,600). Caps: paint 608 / 1,500, total 1,216 / 3,000, draws 2 / 2, materials 2 / 2, GLB 111 KB < 400 KB.
- **GLB:** 114,004 bytes, 20 nodes (root `BaseFence_Root` + 17 part empties + 2 meshes), 2 meshes (`BaseFence_Paint`, `BaseFence_ink`), 2 materials (`mat_base-fence`, `ink`), one embedded 1024 px indexed PNG atlas (73 palette colours, 26 KB), 2 draws, `KHR_materials_specular` only, no Draco/meshopt. Root extras: `style=painted-ink-v1`, `source_mesh_count=17`, `source_tris=608`, `source_bounds=[-1.02, 0.0, -0.15, 1.02, 1.10, 0.15]`, `paint_parts`, `hull_skips=[]`, `dropped_parts=[]`, `preserved_nodes` (17 rows), `max_coverage=0.008`, `ink_thickness=0.008`, `hazard_stripe` (paint only, no node); `BaseFence_ink` extras: `hull_parts` (17 rows).
- **Parts (17, all hulled, exact spec table sizes/positions):** Post_L/R 48 tris each (octagonal post, chamfered top), Post_Cap_L/R 36 (hexagonal cap), Rail_Top/Mid/Bottom 36 (box, 4 X segments), Corrugated 96 (4x4 grid, ribbed south face, 1.0 x 0.66 x 0.036 at (0.32, 0.64, 0.068)), Wire_Row_1..4 24 each (6-sided, 0.76 x 0.022 x 0.022), Wire_Post_A/B 24 each (6-sided, 0.022 x 0.62 x 0.022), Moss_Foot 36 (0.14 x 0.06 x 0.16 at (-0.93, 0.03, 0)), Foot_Plate_L/R 28 each (octagonal plate 0.2 x 0.04 x 0.3 at (+-0.9, 0.02, 0)). Painted bounds x -1.02..1.02, y 0..1.10, z -0.15..0.15 (2.04 x 0.30 x 1.10 m); ink bounds +-0.008 m more (W 2.06, D 0.32, H 1.11 in the verifier).
- **Paint and ink:** `BaseFence_ink`: 338 source verts -> 338 shell verts, 608 tris, Solidify 0.008 m offset 1.0 flip normals rim off even thickness, max displacement 0.0140 m, 0 clamped, 44 grounded verts, 380 inner faces dropped. Coverage max 0.008 m (limit 0.085 m). `Col` (Byte Color, Face Corner): 186 light / 30 mid / 164 dark from `add_col_steps`, then 48 vertical back (-Y) faces lifted from the dark step to mid so the back view reads light weathered wood/tin (same fix as base-house back walls); GLB steps 431/264/214. Atlas: 3x3 tiles of 341 px (was 4x4 of 256 px): WoodPost, WoodRail, Tin, Wire, Moss, FootIron, WoodEnd, HazardRail, Spare. Every tile has 3 hard value bands, ink hatching on the dark band, broad brush marks and sepia shadow; wood/tin/wire/moss/iron colours are lifted so no face is near-black. Hazard stripe (#E8A43A / #D6C3A3) is paint on the Rail_Top front face (+Y, glTF -Z), worn/chipped; no `Hazard_Stripe` node (dropped with the old spec). Paint material roughness 0.95, metallic 0, specular 0.10, no other maps.
- **Axes, bounds, origin:** authored in Blender with front +Y (glTF front -Z), no pi Z rotation. Root at ground centre origin; hazard rail front faces -Z. The spec header sets Bounds = Collision box = x -1.02..1.02, while `data/game/base_pieces.json` keeps the 2.0 x 0.3 m footprint: the painted mesh overhangs that 2.0 m game rect by 0.02 m per side (0.03 m with the 0.008 m ink), as the fixed spec's own bounds require; the game collision rect was not changed.
- **Node names:** root `BaseFence_Root`; meshes `BaseFence_Paint`, `BaseFence_ink`; 17 part empties `Post_L`, `Post_R`, `Post_Cap_L`, `Post_Cap_R`, `Rail_Top`, `Rail_Mid`, `Rail_Bottom`, `Corrugated`, `Wire_Row_1..4`, `Wire_Post_A`, `Wire_Post_B`, `Moss_Foot`, `Foot_Plate_L`, `Foot_Plate_R` at their bbox centres. All positions follow the spec table exactly (checked in the builder).
- **Game wiring (already present, no code change needed):** `MODEL_IDS.base.fence = 'base-fence'` (`web/model_pack.js` line 62); `data/game/base_pieces.json` fence entry (line 91); `web/game.js` `basePieceTemplate(type)` resolves `modelPack.peek('base-fence')`. No missing model id or slot for the code lane to add.
- **Live build in the Blender window:** built in the open Blender window on the owner PC (Air12_Lite) through Blender MCP `execute_blender_code`, not headless. Scene cleared first, then one stage at a time: posts (3 meshes / 132 tris), caps (5 / 204), foot plates (7 / 260), rails (10 / 368), corrugated (11 / 464), wires (17 / 608, 6 materials). `finalize()` saved the pre-style `base-fence.blend` and `base-fence.glb` (dims 2.04 x 0.30 x 1.10, z 0..1.10), then the style pass ran in the same window (`STYLE_OK base-fence | paint=608 ink=608 total=1216 draws=2 mats=2 atlas=1024 | 134 KB blend, 111 KB glb`) and saved `base-fence-styled.blend`, `base-fence-paint.png` and the repo `models/base-fence/base-fence.glb` (the workspace `models/base-fence/base-fence.glb` is the pre-style export). The viewport was left framed on the styled fence in Material Preview. Workspace tooling outside this repo: `models/base-fence/build_base-fence.py` (6 stages), `models/base-fence/base_fence_live.py`, `models/_lib/style_base_fence.py`; the workspace `models/_lib/verify_game_glb.py` was extended with `STYLED_ITEMS = {'base-fence'}` so the styled item is checked with the same rules as styled buildings (atlas, ink, hull parts, part accounting, preserved nodes).
- **Live build screenshots:** [01 posts window](screenshots/base-fence-rebuild-build-01-posts-window.png) / [view](screenshots/base-fence-rebuild-build-01-posts-view.png); [02 caps window](screenshots/base-fence-rebuild-build-02-caps-window.png) / [view](screenshots/base-fence-rebuild-build-02-caps-view.png); [03 foot plates window](screenshots/base-fence-rebuild-build-03-foot-plates-window.png) / [view](screenshots/base-fence-rebuild-build-03-foot-plates-view.png); [04 rails window](screenshots/base-fence-rebuild-build-04-rails-window.png) / [view](screenshots/base-fence-rebuild-build-04-rails-view.png); [05 corrugated window](screenshots/base-fence-rebuild-build-05-corrugated-window.png) / [view](screenshots/base-fence-rebuild-build-05-corrugated-view.png); [06 wires window](screenshots/base-fence-rebuild-build-06-wires-window.png) / [view](screenshots/base-fence-rebuild-build-06-wires-view.png); [07 pre-style window](screenshots/base-fence-rebuild-build-07-prestyle-window.png) / [view](screenshots/base-fence-rebuild-build-07-prestyle-view.png); [08 styled front window](screenshots/base-fence-rebuild-build-08-styled-front-window.png) / [view](screenshots/base-fence-rebuild-build-08-styled-front-view.png); [09 styled back window](screenshots/base-fence-rebuild-build-09-styled-back-window.png) / [view](screenshots/base-fence-rebuild-build-09-styled-back-view.png). Window shots are the live Blender window reduced to 1280 px wide; view shots are 1280 x 720 viewport renders.
- **In-game verification (local server on 127.0.0.1:8765, 390 x 844):** `modelPack.report()` loaded `base-fence` (0 failed, 0 warnings); template 21 nodes (`Scene` wrapper, `BaseFence_Root`, 2 meshes, 17 empties) with meshes `BaseFence_Paint:mat_base-fence` and `BaseFence_ink:ink`, bbox min [-1.03, 0, -0.159], max [1.03, 1.108, 0.159]. After `#survive-btn` entered play and `base.enter()` was called, `basePlaceAt` placed 4 fences: 3 at (2203, -2449/-2447/-2445) rot 1 and 1 at (2199, -2439) rot 0; all `ok:true`, wood 80 -> 64, `base.listPieces()` 4. No page or console errors. GLB fetched in game: 114,004 B, SHA-256 `dc8ce1744de7b9643a76e5b1511003680b67b97af63588ba38c8a2b2d079496c`.
- **Evidence (390 x 844 game shots on the final GLB `dc8ce174`, Noon 0.97 / Dawn 0.95 / Night 0.86, no exposure lift):** [front Noon](screenshots/base-fence-rebuild-front-390x844.png) / [back Noon](screenshots/base-fence-rebuild-back-390x844.png) / [side Noon](screenshots/base-fence-rebuild-side-390x844.png) / [dawn](screenshots/base-fence-rebuild-dawn-390x844.png) / [night 0.86](screenshots/base-fence-rebuild-night-0.86-390x844.png); [in-game HUD 1 Noon](screenshots/base-fence-rebuild-ingame-1-noon-390x844.png) / [in-game HUD 2 Dawn](screenshots/base-fence-rebuild-ingame-2-dawn-390x844.png); [atlas + wireframe sheet](screenshots/base-fence-rebuild-atlas-wireframe.png). The night shot is the north fence front (moonlit side) at exposure 0.86: the fence reads through its hazard top rail, tin ribs and wires; the west-facing front of the east row is in shadow at night. Old `base-fence-*.png` screenshots were removed (they showed the old GLB).
- **Not verified:** live Pages deploy (branch not merged), touch placement on a real phone, Hollow/raider pathing against the fence in a live raid (colliders unchanged; no raid simulation), real-device frame rate, manual mouse/keyboard in the Blender window (MCP only). `plans/model-lane-rules.md` named in the task is not in this repo or the workspace; the pass followed the task's evidence list and `STYLE_BLENDER.md`.

### Base pieces batch (`base-campfire` ... `base-barricade`)

Ten base pieces built in ONE live Blender session on Air12_Lite (open Blender window, Blender MCP `execute_blender_code`, not headless) with one config-driven staged builder and one live driver, from the fixed tables in `models/specs/<id>.md`. One PR (`model/base-pieces-batch`, base `4683b57`). `web/`, `data/` and `MODEL_IDS` were not edited: all 10 slots already exist (`MODEL_IDS.base.*` in `web/model_pack.js`, `data/game/base_pieces.json`); `base-board-rack`, `base-beacon` and `base-barricade` are new files for existing slots; `base-campfire`, `base-bedroll`, `base-stash`, `base-water-collector`, `base-gate`, `base-workbench` and `base-garden-plot` replace the old GLBs.

Contract on every file: root `<Prefix>_Root` (`BaseCampfire_Root` ... `BaseBarricade_Root`), `<Prefix>_Paint` + `<Prefix>_ink` meshes, 1 root + part empties + 2 meshes, ink shell 0.008 m, paint roughness 0.95 / specular 0.10, ink roughness 1.0 / specular 0.0, one 1024 indexed PNG atlas (256 colours) with 3 value bands + hatching + brush marks per tile, no flat swatches, no near-black, one shared tile logic on all four sides (dark `Col` faces on -X/-Y outer faces lifted to step mid so back/side views do not read as flat dark timber).

| # | Model id | Paint tris | Ink tris | Total | Hulled parts | Draws | Atlas | GLB bytes | SHA-256 (12) |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---|
| 1 | `base-campfire` | 874 | 874 | 1,748 | 23/23 | 2 | 1024 | 173,420 | `d7288750e1dd` |
| 2 | `base-bedroll` | 664 | 664 | 1,328 | 14/14 | 2 | 1024 | 138,324 | `2a77a41d88b5` |
| 3 | `base-stash` | 600 | 600 | 1,200 | 18/18 | 2 | 1024 | 127,208 | `45528e047d02` |
| 4 | `base-water-collector` | 800 | 800 | 1,600 | 18/18 | 2 | 1024 | 155,680 | `224807fa2196` |
| 5 | `base-gate` | 728 | 728 | 1,456 | 25/25 | 2 | 1024 | 142,868 | `122e40038330` |
| 6 | `base-workbench` | 1,000 | 1,000 | 2,000 | 29/29 | 2 | 1024 | 191,164 | `ad6d3417e7f7` |
| 7 | `base-garden-plot` | 1,222 | 1,222 | 2,444 | 32/32 | 2 | 1024 | 241,904 | `260d6ba18d2f` |
| 8 | `base-board-rack` | 648 | 648 | 1,296 | 18/18 | 2 | 1024 | 134,152 | `c18221e50eb9` |
| 9 | `base-beacon` | 800 | 800 | 1,600 | 19/19 | 2 | 1024 | 162,072 | `ca6643c4cce2` |
| 10 | `base-barricade` | 712 | 712 | 1,424 | 20/20 | 2 | 1024 | 136,780 (+ t2 137,332 / t3 137,348) | `71d5417718be` / `b454475a4867` / `58cba2d138f2` |

- **Gate (all 10):** `python models/_lib/verify_game_glb.py base-campfire base-bedroll base-stash base-water-collector base-gate base-workbench base-garden-plot base-board-rack base-beacon base-barricade` -> `VERIFY_DONE fails=0` (10/10 PASS: nodes, 2 materials, 2 bdraws, one 1024 atlas, 3 Col steps, hull coverage 0.011-0.020 m / 100.0%, 0 stray parts, sizes, contract nodes, root `<Prefix>_Root`; barricade line also `t2=134KB/1424tr t3=134KB/1424tr`). `python tools/check_model_spec.py models/specs/base-*.md` -> 10/10 specs PASS. `audit_model.py --class item --size W,D,H --expected <Prefix>_Paint` (headless Blender 5.2, on the styled blends) -> `SUMMARY: PASS - 11 of 11 rules passed` for every piece. Caps: paint 600-1,222 / 6,000 (batch cap 1,500), total 1,200-2,444 / 20,000 (batch cap 3,000), draws 2 / 2-3, materials 2, GLB 127,208-241,904 B < 400 KB (spec Done-when; batch cap 1.5 MB).
- **Verified numbers (`verify_game_glb.py` line per piece):** `base-campfire` paint=874 ink=874 steps=671/585/376 hullcov=0.020m/100.0% hullparts=23/23 nodes=26; `base-bedroll` 664/664 steps=482/466/260 hullcov=0.014m/100.0% hullparts=14/14 nodes=17; `base-stash` 600/600 steps=496/380/324 hullcov=0.011m/100.0% hullparts=18/18 nodes=21; `base-water-collector` 800/800 steps=627/510/303 hullcov=0.020m/100.0% hullparts=18/18 nodes=21; `base-gate` 728/728 steps=590/461/316 hullcov=0.014m/100.0% hullparts=25/25 nodes=28; `base-workbench` 1000/1000 steps=791/681/490 hullcov=0.018m/100.0% hullparts=29/29 nodes=32; `base-garden-plot` 1222/1222 steps=947/952/589 hullcov=0.020m/100.0% hullparts=32/32 nodes=35; `base-board-rack` 648/648 steps=543/458/287 hullcov=0.014m/100.0% hullparts=18/18 nodes=21; `base-beacon` 800/800 steps=609/587/342 hullcov=0.020m/100.0% hullparts=19/19 nodes=22; `base-barricade` 712/712 steps=526/424/264 hullcov=0.014m/100.0% hullparts=20/20 nodes=23. All 12 GLBs (10 pieces, barricade t1/t2/t3) have `minY=+0.000`; measured W x D x H = spec + 0.01-0.02 m ink shell (e.g. campfire 1.02 x 1.00 x 0.51, barricade 2.01 x 0.41 x 1.21).
- **Builder and style pass (workspace, outside this repo):** `models/_lib/base_piece_specs.py` (spec tables parsed from `models/specs/<id>.md`, part tri sums match the specs exactly), `models/_lib/base_piece_geo.py` (closed manifold solids with exact AABB: box, bevel/chamfer boxes, cylinders, cones, discs, plate+ear-clip, plant, frustum12; tested manifold, positive volume, exact AABB), `models/base-pieces/build_base_pieces.py` (`stages_for`, `build_stage`, `finalize`: names, AABB +-1e-4, manifold, volume, min part dim 0.020 m, tri caps), `models/base-pieces/base_pieces_live.py` (`reset(slug)` -> `stage(...)` -> `finalize()` -> `run_style_live()`, reloads the style module in the open window, exports the GLB, saves `<id>.blend` / `<id>-styled.blend` / `<id>-paint.png`), `models/_lib/style_base_piece.py` (17 tile painters: wood_v, wood_h, wood_end, metal, tin, stone, cloth, tarp, leather, soil, leaf, flame, ember, ash, rope, glass; 3 x 3 341 px grid for 9 pieces; barricade 4 x 3 256 px, 12 tiles). All 10 pieces ran through the SAME driver in the single live session, piece after piece in the task order.
- **Barricade tiers:** `models/base-barricade/base-barricade.glb` (t1 Makeshift), `-t2.glb` (Mended), `-t3.glb` (Proper), material `mat_base-barricade`; same nodes, positions, UVs, `COLOR_0` and indices, only the embedded atlas colours differ (`barricade_tier_issues()` in the workspace verifier PASS; each file < 400 KB: 136,780 / 137,332 / 137,348 B).
- **Evidence (390 x 844 game shots on the final GLBs, local server 127.0.0.1:8765):** per piece `models/screenshots/<id>-batch-{front,back,side,dawn,night-0.86}-390x844.png`, `-batch-ingame-{1,2}-390x844.png` (walk mode, survival HUD, `modelPack` template spawned in the base house front yard at map (2201.5, -2443.0)), `-batch-atlas-wireframe.png` (atlas + paint-only wireframes + counts); barricade adds `-batch-t2-front/back-390x844.png`, `-batch-t3-front/back-390x844.png`, `-batch-ingame-t2-390x844.png`. Night uses the game Night preset at exposure 0.86 (no lift), Noon 1.0, Dawn 1.0. The in-game shots show the real `modelPack` templates loaded from `models/manifest.json` (`window.__rsw.modelPack.peek(id)`, `peekTier(id, tier)`) placed in the game scene with the survival HUD; all 21 HUD shots are distinct. The committed evidence pack is on the final GLB hashes (hashes did not change after the first export of each piece; barricade was restyled after the UV fix before evidence); the HUD shots were re-framed once on the same hashes (walk-mode shot 2 moved off a bush), so no evidence was retaken for a model change. Night 0.86 is the true game exposure with no lift: the campfire, bedroll and stash night panels read dark (dark wood and cloth in moonlight) but stay identifiable.
- **Not verified:** `refs/base_pieces_sheet.webp` (Drive Refs / base pieces sheet) is absent from the repo, so the look match against the reference sheet was skipped; in-game shots are template spawns in the base house front yard with the HUD, not a played base-build/placement session (colliders, `data/game/base_pieces.json` costs and footprints unchanged); live Pages deploy (branch not merged); phone touch/frame rate; manual mouse/keyboard in the Blender window (MCP only).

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
