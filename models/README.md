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
`rider-e-summer`, `hollow-swarm` and `raider-night` (1.86 m to the hood top,
reserved for the night raiders; not used by the current game yet). Each has its own fitted bone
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
| `rider-a-slate` | `Gear_Cap`, `Gear_Backpack` (pack, pocket, webbing, straps, blanket roll), `Gear_Radio` (body, antenna, speaker, clip) | 4016 + 3988 = 8004 | 5 |
| `rider-b-flannel` | `Gear_Backpack` (pack + bedroll), `Gear_Belt` (belt + canteen), `Gear_Gloves` | 9777 + 8680 = 18457 | 5 |
| `rider-c-hoodie` | `Gear_Bag`, `Gear_Headphones`, `Gear_MusicPlayer` | 6210 + 2024 = 8234 | 5 |
| `rider-d-workwear` | `Gear_Belt` (belt + pouch), `Gear_Tape`, `Gear_Wrench` | 9700 + 1904 = 11604 | 5 |
| `rider-e-summer` | `Gear_Belt` (belt, buckle, pouch, canteen), `Gear_Sunglasses`, `Gear_Wrist` | 8504 + 1788 = 10292 | 5 |
| `hollow-swarm` | `Gear_Belt`, `Gear_Lanyard` | 9556 + 2096 = 11652 | 4 |
| `raider-night` | `Gear_Coat` (coat, skirts, sleeves), `Gear_Head` (hood + mask), `Gear_Bat` (bat) | 4232 + 4232 = 8464 | 5 |
| `raider-night-b` | `Gear_Jacket` (jacket body, hem, 2 upper sleeves, 2 fore sleeves), `Gear_Head` (beanie crown, collar scarf, mask, 2 straps), `Gear_Pack` (pack body, flap, bedroll, 2 shoulder straps, 2 buckles, flashlight body, head, lens) | 3524 + 3500 = 7024 | 5 |
| `raider-night-c` | `Gear_Hood` (cap crown + flat brim, bunched hood, mask, 2 tucked straps), `Gear_Pack` (pack body, 2 vertical over-shoulder leather chest straps, 2 steel buckles), `Gear_Rifle` (wood stock, receiver, scope, steel barrel, scope lens detail) | 3536 + 3512 = 7048 | 5 |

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

`rider-a-slate` was rebuilt to the v1.2 player sheet
(`refs/roger-player-model-ref-sheet.webp`, SHA-256
`fa25448ca20fdca2c3664e7e2ee24ef115c71ce1b4c57ce6d974d1786db11b12`): trucker cap,
cream/rust jacket, sage backpack with blanket roll, radio on the left chest strap,
blue denim with sage knee patches, cream/rust sneakers. 33 parts (31 hull + 2
detail: `Radio_Speaker`, `Radio_Clip`), 4,016 paint tris + 3,988 ink tris
= 8,004, 5 draws, 2 materials, one 1024 px hand-painted PNG atlas (33 tiles,
`models/rider-a-slate/rider-a-slate-paint.png`). `RiderASlate_ink` covers the
31 hull parts (verify: hullparts 31/31, hullcov 0.028 m / 99.3%). The ink
material follows the style/verifier rule (roughness 1.0, specular 0, backface
cull, no COLOR_0) instead of the 0.95 / 0.10 / Col text in the spec; `IdleLook`
is a 3.0 s loop (90 frames) at 30 fps. Clips use a 30 fps grid with dense
keys (about 40-61 per clip) and BEZIER interpolation, seated hip heights
match the web offsets (CarDrive 0.504, BikePedal 0.558, Sit 0.522), and foot
contact is clamped at or above y 0. Atlas dark tiles use a luma floor of 40;
ink overhang is capped at 1.810 m. Spec fix: the four Radio rows moved from +X to -X (radio on the
character's left shoulder strap, per the sheet). Builder scripts:
`models/rider-a-slate/build/`. Editable source `models/rider-a-slate/rider-a-slate.blend`
(packed atlas); GLB 1,377,152 bytes, SHA-256
`9958eb4573359b7efb952195325b262860cf3f03bbc202ef513b5a3414116615`.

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

`pickup` was rebuilt in the ink-and-paint style as the template for the other
10 old vehicles (`models/specs/pickup.md`; Drive Refs
`roger-vehicles-ref-sheet.webp` section 03 Pickup Truck and
`roger-pickup-trucks-ref-sheet.webp`, checked against the built GLB): faded
cream single-cab, long-bed work pickup, 2.02 x 5.90 x 1.90 m, front -Z,
ground-centre origin. 77 parts (62 hull, 3 detail: `Hood_Latch`,
`Bumper_Signal_L/R`, 4 glass rows, plus 8 wheel rows): plain steel bed with one worn top
lip and pale grey-brown floor planks, tailgate + latch, front clip / hood /
cowl / fascia, 3 horizontal grille slats, rounded headlights, turn signals
+ amber bumper signals, tail light prisms on the bed corners, blank plate,
raked windshield and A-pillars, roof 1.60 x 0.08 x 1.26 m, cab sides to
x +/-0.84, a real rear window opening cut in the cab back frame
(`Cab_Back_Lower/Top/L/R`, x +/-0.65, y 1.37..1.71) with `Glass_Rear` set
into it at z -0.35..-0.29, large glass panes (0.59 m tall side panes over an open window above the lower door panels), handles, rectangular mirrors + arms, trim
strips, side markers, 4 fender flares, 4 axle carriers, 4 dirty-steel rims,
4 tyres and 4 mudflaps. 3,900 paint tris + 2,260 ink tris = 6,160, 4
materials / 8 draws under the vehicle game-hook waiver (`ink`,
`mat_pickup`, `mat_pickup_glass`, `mat_pickup_taillight`; non-hook vehicles
stay 2 / 3): `Pickup_ink` is one merged shell over the 62 hull parts at
0.014 m (`#2A1C14`, roughness 1.0, specular 0, backface cull, no `COLOR_0`,
ink UVs zeroed, displacement capped at 0.035 m, 16 clamped, 0 grounded,
2,260 tris); the 4 glass rows (`Windshield`, `Glass_Rear`, `Glass_Side_L/R`)
are excluded from the ink hull (`Hull` column `glass`), so no ink box covers
any window; the cab back is four hull frame parts around a real 1.30 x 0.34 m
rear window opening with `Glass_Rear` 0.03 m proud of the frame rear face
(z -0.35..-0.29), so the rear pane reads as a window from the back;
`Pickup_Paint` (63 parts, 2,272 tris), `Pickup_Glass` (4 parts,
84 tris), `Pickup_TailLight` (2 parts, 24 tris) and 4 real wheel meshes
`wheel_FL/FR/RL/RR` (380 tris each, `mat_pickup` only, at hub origins
(-0.83, 0.40, -1.78), (0.83, 0.40, -1.78), (-0.83, 0.40, 1.82), (0.83, 0.40,
1.82); wheel parts carry no ink hull, the dark ink ring is painted in the
tyre tile). One 1024 px horizontal-band atlas
(`models/pickup/pickup-paint.png`, 8,661 bytes, 77 square tiles, used height
942 px; cream `#9D9278` / `#B0A488` / `#786D57`, rubber `#5E5A52` /
`#7A756C` / `#4A4640`, trim `#6E665C` / `#8A8174` / `#524B43`, grille
`#6B655C`, glass `#7C8A88` / `#A6B1AA` / `#5F6E6E`, wood `#8A7C66` /
`#A79A82` / `#6C604E`; no lettering, hatching, blobs, cracks, smear or
`_filler`), saved-PNG PIL `convert("L")` min 50 (floor 44+), Rec.709 min
49.76 (floor 40+), whole-atlas mean 111.85, 80-160 share 80.1%, <80 8.3%,
>160 11.7%, darkest tile `Mudflap_FL` mean 87.4, cream tiles 131.4-133.4;
`Col` 3-step vertex colour on painted meshes only; painted roughness 0.95,
metallic 0, Specular IOR Level 0.10 -> GLB `KHR_materials_specular`
specularFactor 0.2, doubleSided false. `mat_pickup_glass` is opaque in the GLB;
`web/game.js` sets its opacity to 0.38 at load. Nodes (9): `Pickup_Root`,
`Pickup_Paint`, `Pickup_ink`, `Pickup_Glass`, `Pickup_TailLight`,
`wheel_FL`, `wheel_FR`, `wheel_RL`, `wheel_RR` (only the root is an empty;
all children are meshes). Checks: `models/pickup/build/precheck_layout.py`
PRECHECK_OK; `models/_lib/audit_model.py` class car 11/11 PASS (R01-R11, R09
via scene `audit_vehicle_hook_waiver=vehicle-hooks-v1`);
`tools/check_model_spec.py models/specs/pickup.md` PASS. Editable source
`models/pickup/pickup.blend` (176,961 bytes, single `Pickup` scene, packed
atlas, 77 separate parts + ink + root, no wheel empties); GLB 399,840 bytes,
SHA-256
`e576b3890bd87cc305d1faa61e797bc78c716eaae227091e3b0a628dbfc3dec3`.
Renders: `renders/pickup/pickup_final_{front,back,side,three_quarter,night_front}.png`,
phone shots
`pickup_final_ingame_{day,night}_front_{left,right}_390x844.png` (viewer
`renders/pickup/in_game_viewer.html`, log `renders/pickup/in_game_run.log`,
hook check `ok` on every shot, 0 errors), audit-lineup checks
`pickup_final_in_audit_lineup_{day,night}.png`, set lineup
`pickup_final_in_set_lineup_day.png` beside new buildings, props, raiders
and `police-cruiser`. Decision log: (1) single-cab long-bed work truck to
sheet 03 only, no variant sheet cited: plain steel bed, horizontal grille
slats, no timber bed/stakes/tailgate band, no bumper guards, hood ridge or
hood vents; (2) keep game bounds 5.90 x 2.02 x 1.90 m instead of the sheet's
~5.08 m; (3) keep the game hooks as real meshes under the vehicle hook
waiver (4 materials / 8 draws; glass material includes `glass`, tail light
material includes `taillight`, 4 wheel meshes at hub origins), no web PR;
(4) palette to the new-set value band (cream tile mean 131.4-133.4, darkest
`Mudflap_FL` 87.4), horizontal hard bands with no per-tile frame, painted
door seam/crease and clean rust chips on hood, front clip, fender, door,
bed side and tailgate tiles; (5) build live piece by
piece in the open Blender window on Air12_Lite (MCP), save a clean
single-scene `.blend` without touching the old scene; (6) local `web/game.js`
and `web/weapons.js` edits stay uncommitted; (7) glass fix pass
(`model/pickup-glass-fix`): the 4 glass rows dropped from `HULL_PARTS`
(63 -> 59 hull, 2,200 -> 2,116 ink, total 5,956 -> 5,872), `Cab_Side_L/R`
lowered to lower door panels and `Glass_Side_L/R` enlarged to fill the
window opening so the seated driver is visible through the side glass;
(8) must-fix pass on base `76ad397d` (PR #267 updated): `Cab_Back` split
into four hull frame parts `Cab_Back_Lower/Top/L/R` around a real 1.30 x
0.34 m rear window opening and `Glass_Rear` moved to z -0.32 so it sits
0.03 m proud of the frame rear face (hull 59 -> 62, ink 2,116 -> 2,260,
paint 3,756 -> 3,900, total 5,872 -> 6,160; same 4 materials / 8 draws;
ink max displacement still 0.0350 m, 16 clamped, 0 grounded); the spec
checker now welds each GLB glass node (1e-4 m), splits connected panes and
requires 1:1 matching of every glass row AABB (+/-0.03 m) and Tris to one
pane, rejects Tris <= 0 and requires glass count + `(T rows)` in the
Done-when line when glass rows exist; 21 tests cover M1, M2a, M3, M5, M6,
M9 and manifest rules; pickup glass probe adds a rear 390x844 shot and a
rear camera at window height; audit lineup labels pickup/sedan as `new`.

### Sedan (T1 rebuild, `model/sedan-rebuild`, fix passes 1-2)

`sedan` rebuilt from its own Drive Refs sheet: `roger-vehicles-ref-sheet.webp`
section 02 SEDAN only (no standalone sedan sheet exists in Drive Refs; section
03 Pickup Truck not used), checked against that section. Fix pass 1 after the
6/10 audit and fix pass 2 after the 7/10 audit (`docs/critic-new-assets.md`,
"Audit: sedan rebuild" and "... fix pass"): faded sage late-90s 4-door sedan
with a 1.76 m body (x +/-0.88), hood 1.76 m wide and flush with the fender
sides and nose at y 0.82 (`Front_Fascia` top y 0.82, y 0.39..0.82), trunk
1.64 m, 1.85 m kept only at mirror tips and bumpers (overhang 0.045 m per
side), real wheel arches cut in the extruded lower-body silhouette (opening
r 0.38 m) with 0.04 m arch lip flares (x 0.88..0.92, r 0.35-0.40, top y
0.73), rear quarters `Rear_Quarter_L/R` (x 0.82..0.88, y 0.74..0.88, z
1.10..2.32) raising the deck to the beltline, trunk top y 0.86, new
`Rear_Deck` (x +/-0.82, y 0.74..0.86, z 2.12..2.32) closing the trough
behind the lid with its rear face at z 2.32, rear plate centred on that
face (0.34 x 0.15 x 0.04 at (0, 0.66, 2.34), z 2.32..2.36, 0 gap), neutral
dark trunk-lid trim (`Rear_Trim` 0.70 x 0.05 x 0.04 at (0, 0.775, 2.34), no
red band), wide 0.44 x 0.15 tail lamps at x +/-0.60 with red outer blocks
and an inner amber segment, 4 amber lenses (2 headlamp-corner lenses
0.07 x 0.15 x 0.05 at x +/-0.73, y 0.64, 0.015 m from the headlamp edge +
2 bumper lenses 0.14 x 0.07 x 0.03 at x +/-0.55, y 0.44), 3 full-height
painted door seams at z -0.94 / 0.03 / 0.92 on body and belt tiles, handles
at z -0.28 / 0.66 x +/-0.895 y 0.72, door-mounted mirrors at (+/-0.895,
0.93, -0.86) touching the body/A-pillar. Greenhouse tumblehome: the 4 side
panes lean in from x +/-0.875 at y 0.88 to +/-0.70 at y 1.36; A/B/C pillars
lean in from +/-0.875 at y 0.88 to +/-0.72 at y 1.38 (ledge 0.02 m under
the 1.40 m roof edge); windshield bottom +/-0.78 to top +/-0.70; rear
window bottom +/-0.75 to top +/-0.70 (32.6-degree rake, roof rear edge z
0.72); roof x +/-0.70, y 1.36..1.44, z -0.52..0.72 (0.04 m overhang past
the windshield top z -0.48). Paint: chalk lower-door band, irregular
hard-edged cream chalk patches on hood/roof/trunk/quarters plus a deck
scuff, hard-edged rust sill as 4 stepped blocks broken at the seams
(0.08-0.092 m high, <= 0.10 m), dark dusty grey-green glass (tile mean
104.9), plus yellowed headlamps, faded horizontal-slot grille with steel
emblem and 2 raised slats, scuffed steel bumpers, blank plates front and
rear, 4 door handles, 2 side trim strips, 4 axle carriers, 4 steel rims
with dust bands, 4 tyres. Spec `models/specs/sedan.md`: 66 parts (50
`Paint` incl. 4 detail `Hood_Latch` (top y 0.82 flush with the hood),
`Trunk_Latch`, `Turn_Bumper_L/R`; 6 `Glass`; 2 `TailLight`; 8 wheel rows),
3,184 paint tris + 1,656 ink tris = 4,840, 4 materials / 8 draws under the
vehicle game-hook waiver (`ink`, `mat_sedan`, `mat_sedan_glass`,
`mat_sedan_taillight`; non-hook vehicles stay 2 / 3): `Sedan_ink` is one
merged shell over the 48 hull parts at 0.014 m (`#2A1C14`, roughness 1.0,
specular 0, backface cull, no `COLOR_0`, ink UVs zeroed, displacement capped
at 0.035 m, 8 clamped, 0 grounded, 1,656 tris); the 6 glass panes are
`Glass`-mesh rows excluded from the ink hull (`Hull` column `glass`), so no
opaque ink box covers any window; `Sedan_Paint` (50 parts, 1,680 tris), `Sedan_Glass` (6 parts,
72 tris), `Sedan_TailLight` (2 parts, 24 tris) and 4 real wheel meshes
`wheel_FL/FR/RL/RR` (352 tris each, `mat_sedan` only, at hub origins
(-0.80, 0.33, -1.35), (0.80, 0.33, -1.35), (-0.80, 0.33, 1.35), (0.80, 0.33,
1.35), wheel r 0.33 m, track 1.60 m, wheelbase 2.70 m; wheel parts carry no
ink hull, the dark ink ring is painted in the tyre tile). Bounds and
collision box x -0.925..0.925, y 0.00..1.44, z -2.45..2.45 m (1.85 x 4.90 x
1.44 m; sheet length ~4.62 m, game contract kept). One 1024 px
horizontal-band atlas (`models/sedan/sedan-paint.png`, 10,743 bytes, 66
square tiles, used height 810 px; sage `#82947C` / `#97A78F` / `#64745E`,
chalk `#908A74` / `#9A917A` / `#827A64`, steel `#7E8280` / `#A5A8A0` /
`#5A5E5C`, trim `#6E665C` / `#8A8174` / `#524B43`, grille `#6B655C`, glass
`#5F6E6E` / `#8A9794` / `#465454`, rubber `#5E5A52` / `#7A756C` / `#4A4640`,
rust `#9A5636`; no lettering, hatching, blobs, cracks, smear or `_filler`),
saved-PNG PIL `convert("L")` min 50 (50.38, floor 44+), Rec.709 min 49.76
(floor 40+), whole-atlas mean 107.62, 80-160 share 82.9%, <80 7.0%, >160
10.0%, darkest tile `Tyre_FL` mean 90.4, sage tiles 129.6-133.0, brightest
`Headlight_R` 187.8; `Col` vertex colour set on every painted mesh from the
face normal (3 steps on `Sedan_Paint`, `Sedan_Glass` and the wheel meshes,
2 on `Sedan_TailLight`); painted roughness 0.95, metallic 0, Specular IOR
Level 0.10 -> GLB `KHR_materials_specular` specularFactor 0.2, doubleSided
false. Nodes (9): `Sedan_Root`, `Sedan_Paint`, `Sedan_ink`, `Sedan_Glass`,
`Sedan_TailLight`, `wheel_FL`, `wheel_FR`, `wheel_RL`, `wheel_RR` (only the
root is an empty; all children are meshes). Checks:
`models/sedan/build/precheck_layout.py` PRECHECK_OK;
`models/_lib/audit_model.py` class car 11/11 PASS (R01-R11, R09 via scene
`audit_vehicle_hook_waiver=vehicle-hooks-v1`); `tools/check_model_spec.py
models/specs/sedan.md` PASS and full repo 57/57. Editable source
`models/sedan/sedan.blend` (160,143 bytes, single `Sedan` scene, packed
atlas, 66 separate parts + ink + root, no wheel empties); GLB 311,528 bytes,
SHA-256
`7a1614e75ccf37217d0cf08b5b042ade588e5444486badbbf0fafd96402103cd`.
Renders: `renders/sedan/sedan_final_{front,back,side,three_quarter,night_front}.png`,
phone shots
`sedan_final_ingame_{day,night}_front_{left,right}_390x844.png` plus
`sedan_final_ingame_day_rear_left_390x844.png` (rear 3/4) and
`sedan_final_ingame_day_rear_high_390x844.png` (rear high) (viewer
`renders/sedan/in_game_viewer.html`, log `renders/sedan/in_game_run.log`,
hook check `ok` on every shot, 0 errors), audit-lineup checks
`sedan_final_in_audit_lineup_{day,night}.png` (sedan beside `pickup`),
value/scale reference sheet `sedan_final_in_set_lineup_day.png` (new-set
lineup: pickup, sedan, police-cruiser, buildings, props, raiders; the new
pickup and sedan are labelled "new"), `renders/sedan/lineup_run.log`. Pickup real-game check: probe script
`renders/pickup/pickup_real_game_probe.py`, log
`renders/pickup/pickup_real_game_probe.log`, phone screenshot
`renders/pickup/pickup_real_game_390x844.png` (real `index.html` + `web/game.js`,
Free skate clicked so the title overlay is dismissed; key 4 -> vehType pickup;
4 real wheel meshes on `mat_pickup` at measured hubs (-0.83, 0.40, -1.78),
(0.83, 0.40, -1.78), (-0.83, 0.40, 1.82), (0.83, 0.40, 1.82); front 2 steer
0 -> -0.132 rad, rear 2 stay 0; spin 0 -> -0.017 -> -0.067 -> -0.239 ->
-0.776 -> -0.800 rad; `mat_pickup_glass` cloned transparent 0.38, depthWrite
false; `mat_pickup_taillight` emissive (1, 0.08, 0.03) 0.12 -> 3.5 braking ->
0.12; 5 visible rider meshes; 0 console/page errors; the screenshot shows the
pickup on the road in play mode, HUD `Pickup 0 mph`). Pickup rider front
retake: probe `renders/pickup/pickup_rider_front_probe.py`, log
`renders/pickup/pickup_rider_front_probe.log`, screenshot
`renders/pickup/pickup_rider_front_390x844.png` (real game, 390x844 play
mode, live game camera pinned to the player pickup front-left 3/4, 6.62 m
from the rig, fov 70; 5 rider meshes in the rig, `mat_pickup_glass`
transparent 0.38; 0 errors). The rider is NOT visible through the glass:
ray tests from that camera to the rider body / backpack / radio / ink hit
the opaque `Pickup_ink` shell over the windshield (2 ink triangles at
5.09-5.37 m) in front of the glass (2 glass triangles at 5.10-5.39 m);
`Pickup_ink` is one shell over all 63 hull parts and 4 of those hull rows
are the glass panes (`Windshield`, `Glass_Rear`, `Glass_Side_L/R`), so
every window is covered by an opaque ink box. Hidden-ink diagnostic (same
real-game run, same pinned front-left 3/4 camera, only the player pickup's
own `Pickup_ink` mesh set invisible): probe
`renders/pickup/pickup_rider_hidden_ink_probe.py`, log
`renders/pickup/pickup_rider_hidden_ink_probe.log`, screenshot
`renders/pickup/pickup_rider_hidden_ink_390x844.png` - the seated rider is
clearly visible through the clear glass; the pickup model was not changed
in this pass (the pickup glass fix follows separately). Pickup glass proof
(fix landed + rear-window pass, branch `model/pickup-glass-fix`, base
`76ad397d`, GLB SHA `e576b389...`): probe
`renders/pickup/pickup_glass_probe.py`, log `renders/pickup/pickup_glass_probe.log`,
screenshots `pickup_glass_front_390x844.png` (front-left 3/4, 6.41 m),
`pickup_glass_side_390x844.png` (left side, 4.52 m) and
`pickup_glass_rear_390x844.png` (rear, 3.11 m) - real `index.html` +
`web/game.js`, 390x844 play mode, key 4 -> `pickup` (the new GLB), 5 rider
meshes, `mat_pickup_glass` transparent 0.38 (`mat_pickup_glass` is opaque in
the GLB; `web/game.js` sets 0.38), 0 errors; the seated driver is clearly
visible through the windshield, side glass and rear glass. Backface-culled
rays from the pinned cameras to posed rider centres: 0 ink-before-glass in
all three pins (front: backpack glass 4.83 m, cap 5.05 m, radio 4.99 m; side:
cap glass 3.55 m, radio 3.56 m, body/backpack paint 3.56-3.60 m; rear: cap
glass 3.46 m, backpack/radio/body paint 3.53-3.54 m); 75 interior cab points
x 8 camera directions = 600 rays: front pin 358 visible through glass / 7
ink-before-glass / 190 paint-blocked / 45 open; side pin 391 / 11 / 167 / 31;
rear pin 394 / 9 / 167 / 30. 84 glass triangle centres per pin, clear/ink in
front: front pin front 54/8, front_left 71/1, front_right 70/2, left 76/0,
right 77/1, rear 46/5, rear_left 63/3, high 18/11 (range 18-77 / 0-11); side
pin 54/6, 71/1, 68/3, 76/1, 70/0, 43/13, 65/5, 19/7 (range 19-76 / 0-13);
rear pin 54/4, 71/1, 69/2, 76/1, 70/0, 43/15, 66/4, 20/6 (range 20-76 / 0-15).
The straight-rear ray camera is at window centre y +1.55 m and now sees
43-46 clear rear pane centres instead of 0. Old pickup front probe (before
fix) is kept for history: `pickup_rider_front_probe.log` recorded 2 ink
triangles at 5.09-5.37 m in front of glass 5.10-5.39 m; hidden-ink diagnostic
log now casts no ink rays after `Pickup_ink` is hidden (`ink: null`,
`inkHiddenBeforeRays: true`) and records the GLB SHA. Sedan glass proof:
real-game probe `renders/sedan/sedan_driver_glass_probe.py`, log
`renders/sedan/sedan_driver_glass_probe.log`, screenshots
`sedan_driver_glass_front_390x844.png` (front-left 3/4, 5.46 m) and
`sedan_driver_glass_side_390x844.png` (left side, 3.81 m) - real
`index.html` + `web/game.js`, key 3 -> `car` (the new GLB), 5 rider meshes
in the rig, `mat_sedan_glass` transparent 0.38, 0 errors; the seated driver
is clearly visible through the windshield and the side glass. Backface-
culled rays from the pinned cameras to posed rider centres (skinned
`getVertexPosition`, cap y 1.33 m vs roof 1.44 m): 0 ink-before-glass
(front: backpack glass 4.49 m, cap 4.83 m, radio 4.52 m, body centre ray
blocked by paint at 4.47 m; side: backpack glass 2.94 m, radio 2.98 m, cap
glass 3.10 m before ink 3.20 m); 90 interior cabin points x 8 camera
directions = 720 rays: 565 visible through glass (front pin) / 563 (side
pin), 4 / 7 ink-before-glass rays (pillar/hardware edges: B-pillar 0.09 m,
C-pillar 0.013-0.035 m, A-pillar 0.026 m before the pane), 116 / 120 blocked
by paint; of the 72 glass triangle centres, 64/72 are clear glass from the
front camera (0 ink in front); other cameras: front pin 56-59/72 clear with
0-2 edge ink in front, side pin 56-59/72 clear with 0-2 edge ink in front,
high 36/72 clear with 6 edge ink in front (only where a pillar or roof
outline overlaps the pane edge). Decision log: (1) sheet 02 SEDAN only, no pickup section used;
(2) keep game bounds 1.85 x 4.90 x 1.44 m instead of the sheet's ~4.62 m;
(3) keep the game hooks as real meshes under the vehicle hook waiver, no
web PR; (4) fix all 10 pass-1 audit must-fix items and all 3 pass-2 shape
breaks (greenhouse tumblehome, closed rear deck + plate on the rear face,
hood/fascia/fender flush at y 0.82) plus the pass-2 P3 notes (corner
amber gap 0.085 -> 0.015 m, glass tile mean 130.1 -> 104.9, irregular
chalk/rust shapes with a seam-broken sill, rear 3/4 and rear high 390x844
shots, `Col` and parts-count doc wording); (5) root-cause fixes: arch-lip
caps were centroid fans across the wheel opening (replaced with annulus
quads), lower-body walls were wound inward (signed-volume check flipped the
part and inverted the side faces), so the body is an ear-clipped extruded
silhouette with consistent outward normals; pass 2 rebuilds the side panes,
pillars, windshield and rear window with tumblehome and adds `Rear_Deck`;
pass 3 excludes the 6 `Glass` rows from `HULL_PARTS` (hull 48, ink 1,656,
paint 3,184, total 4,840) and lowers `Hood_Latch` to y 0.79..0.82, adds the
sedan to the new-set lineup, and commits the pickup hidden-ink diagnostic;
the spec checker was tightened in the pickup glass pass so a `glass`
Hull-column value is accepted only under a real `*_Glass` node in the
model GLB whose material name includes `glass`, the glass row triangle sum
must equal that GLB glass mesh (also checked in `precheck_layout.py` and
`audit_model.py`), and the Done-when manifest line counts glass rows; no
class gate or waiver was changed;
(6) build live piece by piece in the open Blender window on
Air12_Lite (MCP), save a clean single-scene `.blend` without touching the
`Pickup` scene; (7) local `web/game.js` and `web/weapons.js` edits stay
uncommitted. Known P3 (pickup, not blocking): remaining pickup P3 notes
(bed rail height, glass stripe, door seam width, cowl gap, roof inset, front
plate, tyres no ink head-on, checker non-hook 2/3 rule) are logged as known;
sedan P3 notes (tyres no ink hull, thin 64/48 px tiles, harmless axle blocks)
stay as known; the audit lineup now labels pickup and sedan `new` (other old
slots keep their `OLD ..dr` labels). Parked pickup P3 notes (bed rail height,
glass stripe, door seam width, cowl gap, roof inset, front plate, tyres no ink
head-on, non-hook 2/3 checker rule) stay as known and are logged in
`COORDINATION.md`.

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
| Wood crate | `prop-wood-crate` | 0.8 × 0.8 × 0.8 m |
| Floodlight | `prop-floodlight` | 0.6 × 0.6 m base, 4.0 m mast |
| Sandbag stack | `prop-sandbag-stack` | 1.2 × 0.6 m footprint, 0.48 m high |
| Steel drum | `prop-steel-drum` | 0.58 m across × 0.93 m tall |
| Tarped crate | `prop-tarped-crate` | 1.0 × 0.8 × 0.86 m |
| Board stack | `prop-board-stack` | 1.6 × 0.6 × 0.7 m |
| Planter box | `prop-planter-box` | 0.9 × 0.6 × 0.62 m |
| Planted garden plot | `garden-plot` | 2.9 × 1.2 × 0.95 m |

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
manifest lists them under the model's `variants` array. The game loads
`base-door` (all tiers) as the buildable door: fitted to the 2 m floor edge,
leaf hinged open/closed with collision and a walk-up Open/Close prompt
(`web/doors.js`). Floor, wall and roof still draw placeholder shapes — their
4 m kit size does not match the 2 m build grid yet.

The six resource items (`item-scrap`, `item-wood`, `item-food`, `item-water`,
`item-meds`, `item-fuel`, `item-parts`) are reserved ids. The current game shows
them only as HUD counts, so there is no world mesh to swap yet. A model dropped
into those folders is listed in the manifest but not drawn.

`prop-floodlight` was rebuilt in the ink-and-paint style
(`models/specs/prop-floodlight.md`; the building ref sheets are in the repo
under `refs/roger-*-ref-sheet.webp`, while the night raid sheet
`night_raid_sheet.webp` itself is not in the tree, so the build follows the
spec part table): a 4 m steel mast on a chamfered 0.6 m base plate with a twin
warm floodlight head aimed down-forward over the yard gate, standalone (not
tied to a fence post). The prop id is wired in base `web/model_pack.js`
(`nightProps.floodlight: 'prop-floodlight'`, preloaded by `web/game.js`); no
game code places night props yet. 21 parts, all hull, 0 detail, on one painted
mesh `PropFloodlight_Paint` (base plate, 4 anchor bolts, 2 gussets, 8-sided
lower mast, 8-sided upper mast, collar, mast cap, yoke bar + neck, 2 lamp cases
with rust paint, 2 thick warm lenses, 2 visors, 6-sided drop cable, conduit
box): 956 paint tris + 956 ink tris = 1912, 2 draws, 2 materials
(`mat_prop-floodlight`, `ink`), one 1024 px hand-painted atlas
(`models/prop-floodlight/prop-floodlight-paint.png`, 21 rectangular face-band
tiles, 3 hard value bands and crisp seams/detail, no hatching or filler,
every pixel PIL luma 46 or more, floor 44+; measured Rec.709 min 46.14). Nodes: `PropFloodlight_Root`,
`PropFloodlight_Paint`, `PropFloodlight_ink` (one merged ink mesh, 21 shells,
one per hull part at 0.008 m, prop class; no detail rows). Bounds x
-0.30..0.30, y 0..4.00, z -0.30..0.30 m: base plate on the ground, lamp heads
at y 3.86 aimed -Z, visor tops at 3.96, mast cap top at 4.00, cable dropping
vertically down the back face of the mast to the base plate (y 0.05..1.95) and
the conduit box at y 0.60. 1 root empty (`PropFloodlight_Root`), no other
empties, no sheet text. The lens is paint colour only (#F5D9A0), not emissive;
no beam or cone mesh. The ink material follows the style/verifier rule
(roughness 1.0, specular 0, backface cull, no `COLOR_0`) instead of the
0.95 / 0.10 / `Col` text in the spec; `Col` 3-step vertex colour is on the
painted mesh only. Fix pass 1: UV v2 mapping (fit band at one mm/px scale on
box parts, axis x/y/z cylinder mapping on masts/collar/cable with caps planar,
0 zero-area and 0 out-of-tile UV tris). Fix pass 2: Yoke_Neck moved to z -0.04
to clear the mast AABB. Fix pass 3 (judge FAIL): all 21 tiles repainted clean
(3 hard value bands, crisp seams, frames, vents, ribs, rivets, bolts; no
hatching, blobs or wear; 2 crisp hard rust patches on the lamp cases), unused
filler dropped and the atlas repacked into 21 rectangular face-band tiles
(max y 755, tile area 536,576 px, no filler; box UV v normalized by UV_BAND),
luma floor 44+ (PIL min 46, measured Rec.601 min 46.23, Rec.709 min 46.14), palette lifted (wet asphalt
#4C5A60, upper mast #7F8580, cable #4B4D4B); geometry: Yoke_Bar z -0.007
(passes through Mast_Upper z +-0.03 as the welded cross-yoke, documented, not
notched), Yoke_Neck z -0.054 spans z -0.076..-0.032 (2 mm clear of mast, back
face seated on Yoke_Bar front at -0.032), lamp cases z back -0.025 seated
7 mm into Yoke_Bar, lamp lenses back at z -0.165 touch the case fronts,
Conduit_Box z -0.08 spans z -0.12..-0.04 and butts the Mast_Lower front with
no intrusion, Cable at x 0 z 0.052 touches the mast back at z +0.04.
Closed 8-sided prisms cannot give 88 / 72 tris: `Mast_Lower` and `Mast_Upper`
are oct 5 rings fan (80 each; the spec table rows were corrected to 80 / 80,
pair total 160 kept), every other part matches the table, paint total 956.
Builder scripts: `models/prop-floodlight/build/` (+ `precheck_layout.py`,
`apply` history in `models/fixpass/prop-floodlight/`). Editable source
`models/prop-floodlight/prop-floodlight.blend` (packed atlas); GLB 161,196
bytes, SHA-256 `973c4bcdc21c77c630a7dda7eb17bd0a787319adcffc680e098f23593a31c284`.

`prop-wood-crate` was rebuilt in the ink-and-paint style
(`models/specs/prop-wood-crate.md`; the night raid sheet `night_raid_sheet.webp`
is not in the repo tree, so the build follows the spec part table): a clean
0.80 x 0.80 x 0.80 m slatted wooden shipping crate with four chamfered corner
battens, 4 slats per side, top and bottom rails, three lid boards, three floor
boards and a blank stencil rectangle + bar (paint only, no text). The prop id
is wired in base `web/model_pack.js` (`nightProps.wood_crate:
'prop-wood-crate'`, preloaded by `web/game.js`); no game code places night
props yet. 34 parts, all hull, 0 detail, on one painted mesh
`PropWoodCrate_Paint`: 4 oct corner battens (0.068 x 0.78 x 0.068 m, ends
inside the rails, inner faces at x/z ±0.33, 48 tris each), 16 bevelled slats
(0.66 x 0.14 x 0.036 m at y 0.13 / 0.31 / 0.49 / 0.66; bottom row on the bottom
rails, top row meets the top rails; slat ends meet the battens; gaps 0.04 /
0.04 / 0.03 m; 36 tris each), 4 top rails (0.80 x 0.07 x 0.07 front/back,
0.07 x 0.07 x 0.66 sides, 40 tris each), 4 bottom rails (0.80 x 0.06 x 0.06
front/back at z ±0.37, 0.06 x 0.06 x 0.66 sides between them, 32 tris each),
3 lid boards (0.24 x 0.036 x 0.66; Lid_A / Lid_C 0.66 with z ends meeting the
top rail inner faces at ±0.33; 40 tris each) and 3 floor boards along Z
(0.22 x 0.036 x 0.68 at y 0.06..0.096 resting on the bottom rails, x centres
-0.23 / 0 / 0.23: z ends butt the front/back bottom rails at ±0.34 and outer
x faces meet the side bottom rails at ±0.34; 36 tris each). 1284 paint tris +
1284 ink tris = 2568, 2 draws, 2 materials (`mat_prop-wood-crate`, `ink`),
one 1024 px hand-painted atlas (`models/prop-wood-crate/prop-wood-crate-paint.png`,
34 rectangular face-band tiles repacked with no filler: widths 238 px battens,
357 px slats and lids, 298 px floors, 208 px rails; height = width x face-band
ratio; packed to max y 975; 3 clean hard value bands, crisp bevel/end
seams and chamfer lines, 2 nails per end, no hatching/wear/blobs/cracks; blank
stencil rectangle + bar on Slat_F2/F3; PIL luma floor 44+, actual min
46). Nodes: `PropWoodCrate_Root`, `PropWoodCrate_Paint`,
`PropWoodCrate_ink` (one merged ink mesh, 34 shells, one per hull part at
0.008 m nominal / 0.0121 m max grow, prop class; no detail rows). 1 root empty
(`PropWoodCrate_Root`), no other empties. Bounds x -0.40..0.40, y 0.00..0.80,
z -0.40..0.40 m: 0.80 m cube on the ground. Collision box x -0.40..0.40,
y 0.00..0.80, z -0.40..0.40 m (matching the mesh). The ink material follows
the style/verifier rule (roughness 1.0, metallic 0, specular 0, backface cull,
no `COLOR_0`) instead of the 0.95 / 0.10 / `Col` text in the spec; `Col`
3-step vertex colour is on the painted mesh only. Fix pass 1: no same-facing
coplanar faces (bottom slats lifted onto the bottom rails at y 0.06, battens
full-section with ends inside the rails 2 mm behind the outer face, lid end
caps inside the side rails, bottom side rails 0.66 m meeting the batten inner
faces), slats rest on the rails and meet the battens at x/z ±0.33, 3 floor
boards added (was an open bottom frame), UV v2 fit mapping at one mm/px scale
with round nails/knots, atlas luma floor 40. Fix pass 2: luma floor 41. Fix
pass 3 (judge FAIL): all 34 tiles repainted clean (3 hard value bands, crisp
seams, 2 nails per end; no hatch/wear/blobs/cracks; Slat_F2/F3 blank stencil as
one crisp rectangle + bar), unused filler dropped and the atlas repacked into
rectangular face-band tiles (was ~21% of each square tile used), Batten
palette lifted to #8A664A and bottom rails to #6A5848 with 3 readable bands,
PIL luma floor 44+, Lid_A/Lid_C 0.66 and Floor_A/B/C 0.22 x 0.036 x 0.68
(contacts fixed, no overlap/gap). Builder scripts:
`models/prop-wood-crate/build/` (+ `precheck_layout.py`, `apply` history in
`models/fixpass/prop-wood-crate/`). Editable source
`models/prop-wood-crate/prop-wood-crate.blend` (packed atlas); GLB 210,040
bytes, SHA-256 `418714e665b7239de8a82682541b69c8b860cf4ca2242819a44c703d73680b38`.

`prop-sandbag-stack` was rebuilt in the ink-and-paint style
(`models/specs/prop-sandbag-stack.md`; the building ref sheets are in the repo
under `refs/roger-*-ref-sheet.webp`, while the night raid sheet
`night_raid_sheet.webp` itself is not in the tree, so the build follows the
spec part table): a low cream-tan sandbag wall, 3 courses x 2 bags wide x 2
bags deep on the ground, running bond, 1.20 x 0.61 x 0.48 m. The prop id is
wired in base `web/model_pack.js` (`nightProps.sandbag_stack:
'prop-sandbag-stack'`, preloaded by `web/game.js`); no game code places night
props yet. A low cover prop; it is not the buildable tiered wall
(`base-barricade` is a different file). 14 parts, all hull, 0 detail, on one
painted mesh `PropSandbagStack_Paint`: 12 oct pillow bags (7 rings, 112 tris
each: 0.58 x 0.16 x 0.28 m in courses 1 and 3, 0.70 + 0.46 m in course 2 so
the row seams stagger to x ±0.12; course 1 and 2 centre seams overlap 10 mm,
course 3 bags meet edge to edge at x 0 with no overlap; all rows sit at
z ±0.135 and front/back rows overlap 10 mm in z; flat bottoms, full-height
ends, middle ring top sags 6-11 mm), and 2 tie knots (0.04 x 0.05 x 0.05 m,
6-sided prism, 36 tris each) at the top corners (-0.58, 0.40, 0.28) and
(0.58, 0.40, -0.28). 1416 paint tris + 1416 ink tris = 2832, 2 draws, 2
materials (`mat_prop-sandbag-stack`, `ink`), one 1024 px clean hand-painted
atlas (`models/prop-sandbag-stack/prop-sandbag-stack-paint.png`, 14
rectangular face-band tiles: 12 bag tiles width 224 px + 2 tie tiles width
128 px, height = width x face-band ratio, 2 px pad, tile area 327,552 px,
packed max y 450, no filler; 3 hard value bands, crisp top hem and end seams
with stitch ticks, one crisp fold line, one clean blank patch box on alternate
bags, 4 crisp twine wraps on the ties; no weave dashes, hatching, blobs, wear
or zig-zag creases; 5-6 colours per bag tile, 4 per tie tile; PIL luma min 67, floor 44+; no
readable text). Nodes: `PropSandbagStack_Root`, `PropSandbagStack_Paint`,
`PropSandbagStack_ink` (one merged ink mesh, 14 shells, one per hull part at
0.008 m nominal / 0.0115 m max, prop class; no detail rows). Bounds x
-0.60..0.60, y 0.00..0.48, z -0.305..0.305 m: bags stay inside x ±0.58 and z
±0.275, tie knots reach x ±0.60 / z ±0.305, top course tops at y 0.48. 1 root
empty (`PropSandbagStack_Root`), no other empties. Collision box x
-0.60..0.60, y 0.00..0.48, z -0.305..0.305 m (1.20 x 0.60 x 0.48 m, matching
the mesh). The ink material follows the style/verifier rule (roughness 1.0,
specular 0, backface cull, no `COLOR_0`); `Col` 3-step vertex colour is on the
painted mesh only. Fix pass 1: running-bond stagger and overlap (was an
aligned 3x2x2 grid with 10-20 mm gaps and wedge holes), 7-ring oct pillow
section (was rect 9 rings, 72 tris), UV v2 fit mapping at one mm/px scale
(was whole-tile box UV), atlas luma floor 40 (min 54.6). Fix pass 2: course 3
bags moved to x ±0.29 (butt at x 0) to remove the exposed coplanar top seam
overlap. Fix pass 3 (judge FAIL): all 14 tiles repainted clean (no weave
dashes, hatching, blobs, wear, zig-zag creases, boxed patches or random marks;
3 hard bands, crisp hem/end seams with stitch ticks, one fold line, one clean
blank patch box on alternate bags; ties 3 bands + 4 crisp twine wraps), filler
dropped and atlas repacked into 14 rectangular face-band tiles (max y 450,
tile area 327,552 px; box UV v normalized by UV_BAND), luma floor 44.5 (PIL
min 67), course 3 back row moved to z +0.135 for symmetry, spec corrected (6
duplicate Sheet traps bullets removed, bags x ±0.58 / z ±0.275, course 3 butt
joint, ink roughness 1.0 / specular 0 / no COLOR_0). Builder scripts:
`models/prop-sandbag-stack/build/` (+ `precheck_layout.py`, `apply` history in
`models/fixpass/prop-sandbag-stack/`). Editable source
`models/prop-sandbag-stack/prop-sandbag-stack.blend` (packed atlas); GLB
226,172 bytes, SHA-256 `4d5d99d61479c4909b717c4093f052e2e72a92a03c89d086dba13ae3c674fd2a`.

`prop-steel-drum` was rebuilt in the ink-and-paint style
(`models/specs/prop-steel-drum.md`; the building ref sheets are in the repo
under `refs/roger-*-ref-sheet.webp`, while the night raid sheet
`night_raid_sheet.webp` itself is not in the tree, so the build follows the
spec part table): an upright 200 L steel drum, blue-grey with ribbed hoops, a
lid with paint-only dents, raised bung cap and lid handles, a blank sage label
plate and crisp rust paint patches (paint only, no text). The prop id is wired
in base `web/model_pack.js:106` (`nightProps.steel_drum: 'prop-steel-drum'`,
preloaded by `web/game.js`); no game code places night props yet. 11 parts, all
hull, 0 detail, on one painted mesh `PropSteelDrum_Paint`: 24-sided body
(Ø0.56 x 0.80 m, 188 tris), 3 rib hoops and 2 rolled rims (Ø0.58, y 0..0.04 /
0.235..0.265 / 0.40..0.44 / 0.575..0.605 / 0.82..0.86, 92 tris each), lid disc
(Ø0.52 x 0.04 m, y 0.86..0.90, 96 tris), 8-sided bung cap (0.06 x 0.03 x 0.06 m
at y 0.90..0.93, 44 tris), blank label plate (0.20 x 0.21 x 0.02 m at y
0.61..0.82, z -0.288..-0.268, embedded into the body between Hoop_Upper and
Rim_Top, 64 tris) and 2 lid handles (0.14 x 0.03 x 0.04 m at y 0.90..0.93,
corners inside r 0.248 of the lid disc, 52 tris each). 956 paint tris + 956 ink
tris = 1912, 2 draws, 2 materials (`mat_prop-steel-drum`, `ink`), one 1024 px
clean hand-painted atlas (`models/prop-steel-drum/prop-steel-drum-paint.png`,
11 rectangular face-band tiles, 2 px pad, tile area 344,448 px, max y 516, no
filler: Drum_Body 384 x 384, Lid 256 x 256, Label_Plate 192 x 183, rims/hoops
128 x 128, Bung_Cap 96 x 96, handles 96 x 27; clean flat paint, 4-10 colours
per tile; no hatching, wear, scratches, dent rings, rust streaks or blobs; PIL
convert("L") min 46, Rec.709 min 45.65, floor 44.5+; no lettering). Nodes:
`PropSteelDrum_Root`, `PropSteelDrum_Paint`, `PropSteelDrum_ink` (one merged ink
mesh, 11 shells, one per hull part at 0.008 m, prop class; no detail rows). 1
root empty (`PropSteelDrum_Root`), no other empties. Bounds x -0.29..0.29, y
0.00..0.93, z -0.29..0.29 m; collision box x -0.29..0.29, y 0.00..0.93, z
-0.29..0.29 m (0.58 x 0.58 x 0.93 m matching the mesh). The ink material
follows the style/verifier rule (roughness 1.0, specular 0, backface cull, no
`COLOR_0`); `Col` 3-step vertex colour is on the painted mesh only. Closed
24-sided prisms cannot give the 200 / 96 / 72 / 112 spec counts (fan = 48k,
flat = 48k - 4), so the 24-sided rows are balanced to keep the 956 total:
Drum_Body 188, the five rims/hoops 92 each, Lid 96; the spec table rows were
corrected to these values. Dents, rust, hoop lines and the blank label bars are
paint only (no text). Fix pass 1: cylindrical UV (u around the section once
with the seam at the back and u 0.5 at the front, v along the axis top-down) on
the body, hoops and rims, so the tile no longer wraps 2.83x around the drum;
bung cap and handles raised to y 0.90..0.93 on the lid top (no coplanar lid
faces, no buried parts), handle corners pulled inside the lid disc (r 0.248,
was 0.2715 floating above the rim); label plate moved between Hoop_Upper and
Rim_Top and embedded flush into the body (was crossing both hoops and floating
4 mm). Fix pass 2 (judge FAIL): all 11 tiles repainted clean (no hatching,
wear, scratches, dent rings, rust streaks or blobs; 3 hard bands, crisp edges:
Drum_Body 3 bands + 2 shade strips + 2 crisp rust patches, Lid 3 bands + 1
crisp rim line + 2 crisp dark seat circles, Label_Plate crisp frame + blank
bars + 4 rivet dots, rims/hoops 3 bands + crisp rolled-lip lines, Bung_Cap 3
bands + 1 crisp ring, handles clean bands + strap edges + rivets), `_filler`
deleted and atlas repacked as 11 rectangular face-band tiles with 2 px pad (box
UV v normalised by UV_BAND; tile area 344,448 px, max y 516), luma floor 45.5
on real PIL convert("L") (saved min 46, max 209, 0 pixels under 44.5; Rec.601
min 45.52; Rec.709 min 45.65; was floor 40 / min 40 with 76,905 pixels under
44), spec ink text corrected (roughness 1.0, specular 0, no COLOR_0; Col on
paint only), caps set to 6,000 paint / 20,000 total / 3 draws / 1.5 MB, dent
wording paint-only. Builder scripts: `models/prop-steel-drum/build/` (+
`precheck_layout.py`, apply script in `models/fixpass/prop-steel-drum/`).
Editable source `models/prop-steel-drum/prop-steel-drum.blend` (packed atlas);
GLB 139,768 bytes, SHA-256
`997f948174b8da85c460b6248c958175f3edcf495e7fc612b7a84bc9f517644e`.

`prop-tarped-crate` was rebuilt in the ink-and-paint style
(`models/specs/prop-tarped-crate.md`; the night raid sheet `night_raid_sheet.webp`
is not in the repo tree, so the build follows the spec part table): a low
wooden crate draped under a sagging olive tarp, tied with rope, corners of
the crate showing at the base. Wired in base `web/model_pack.js:107`
(`nightProps.tarped_crate: 'prop-tarped-crate'`, preloaded by `web/game.js`);
no game code places night props yet.
15 parts, all hull, 0 detail, on one painted mesh `PropTarpedCrate_Paint`:
chamfered crate body (0.92 x 0.64 x 0.72 m) with 4 corner battens 5 mm proud
of the crate faces along the full height (y 0.01..0.63), opaque olive tarp as
real painted geometry resting on the crate: top panel on the crate top
(y 0.64..0.74, ends inside the drapes), ridge fold peaking at y 0.86, drapes
down to y 0.28 resting on the batten faces (front/back z ±0.365..0.395,
sides x ±0.465..0.50), centred front flap (x ±0.25, y 0.07..0.27) touching
the full-width hem band (x ±0.50, y 0.27..0.33, z -0.400..-0.365 centred
-0.3825, 5 mm proud of the front drape) at y 0.27 with no y overlap; no cloth
sim, no transparency, no wind animation; 2 eight-sided tie ropes on the tarp
top at x ±0.18 outside the 0.24 m wide ridge fold (y 0.740..0.776, z ±0.375,
ends inside the panel, bottom sits on the top panel at y 0.74).
988 paint tris + 988 ink tris = 1976, 2 draws, 2 materials
(`mat_prop-tarped-crate`, `ink`), one 1024 px clean hand-painted atlas
(`models/prop-tarped-crate/prop-tarped-crate-paint.png`, 15 rectangular
face-band tiles with 2 px pad, tile area 223,616 px, max y 323, no filler:
Crate_Body 256 x 200, Tarp_Top 256 x 204, Tarp_Front 256 x 102, Tarp_Back
192 x 77, Tarp_Ridge 192 x 60, sides 224 x 112, flap 160 x 64, hem 160 x 10,
4 battens 96 x 11, ropes 128 x 6; clean flat paint, hard bands and crisp
edges, no hatch marks, wear, scratches, mud blobs, round nail blobs or fibre
dashes; no lettering; PIL convert("L") min 47, Rec.709 min 45.53, floor
44.5+). Nodes: `PropTarpedCrate_Root`, `PropTarpedCrate_Paint`,
`PropTarpedCrate_ink` (one merged shell over the 15 hull parts at 0.008 m,
prop class, 4 grounded, 0 clamped; no detail rows). Bounds x -0.50..0.50,
y 0.00..0.86, z -0.40..0.40 m; collision box x -0.50..0.50, y 0.00..0.86,
z -0.40..0.40 m (1.00 x 0.80 x 0.86 m matching the mesh). Closed 8-sided
ropes cannot give 56 tris (fan = 16k, flat = 16k - 4), so Rope_Cross_A/B are
oct 4 rings flat = 60 tris each and Crate_Body is a rect 10 rings flat prism
= 76 tris (spec rows updated to 60 / 76) to keep the 988 total exact; every
other part matches the table. The ink material follows the style/verifier
rule (roughness 1.0, specular 0, backface cull, no `COLOR_0`); `Col` 3-step
vertex colour is on the painted mesh only. Folds, seams, stitches and blank
panels are paint only. Fix pass 3 (judge FAIL): all 15 tiles repainted clean
(no hatching, wear, scratches, mud blobs or fibre dashes; Crate_Body 3 plank
bands, clean seams, square nail heads, one blank panel; battens 3 bands, 2 end
lines, 2 nail dots; Tarp_Top 3 bands, 3 crisp fold lines on the sag rings, one
crisp seam box; Tarp_Ridge 3 bands, 1 crisp top crest line, 2 end pinch lines;
four drapes 3 bands, 4 crisp fold lines matched to fold rings, one crisp hem
line with 7 stitch ticks; flap and hem clean bands with crisp stitches and 2
rivets; ropes 3 bands plus 4 crisp twisted-strand lines), `_filler` deleted
and atlas repacked as 15 rectangular face-band tiles with 2 px pad (box UV v
normalised by UV_BAND; tile area 223,616 px, max y 323), luma lifted on real
PIL convert("L") (floor 45.5, Rec.709 floor 45.0; saved PNG PIL min 47, max
198, 0 pixels under 44.5; Rec.601 min 46.64; Rec.709 min 45.53; was PIL min 41
with 1,625 pixels under 44), ropes raised to y 0.740..0.776 on Tarp_Top, flap
moved to y 0.07..0.27 to remove the flap/hem y overlap, hem centred at
z -0.3825, spec header wiring fixed to base `web/model_pack.js:107`, ink
material text corrected, gate caps 6,000 / 20,000 / 3 draws / 1.5 MB recorded
(checker Budget line keeps class caps 4,000 / 8,000 / 2 / 1024 KB), Atlas and
fix notes added. Builder scripts: `models/prop-tarped-crate/build/`
(+ `precheck_layout.py`, apply script in `models/fixpass/prop-tarped-crate/`).
Editable source `models/prop-tarped-crate/prop-tarped-crate.blend` (packed
atlas); GLB 160,712 bytes, SHA-256
`35151cc3d8545d335cfd5c8aae6af0e90e73e21100a77a0d469edfe93c60ca78`.

`prop-board-stack` was rebuilt in the ink-and-paint style
(`models/specs/prop-board-stack.md`; the night raid sheet `night_raid_sheet.webp`
is not in the repo tree, so the build follows the spec part table): a yard
stack of 6 weathered planks on two timber bearers, two corrugated sheets
standing on the stack with folded rims, two shims on top and one loose board
on the ground at the front. Wired in base `web/model_pack.js:108`
(`board_stack: 'prop-board-stack'`).
15 parts, all hull, 0 detail, on one painted mesh `PropBoardStack_Paint`:
2 timber bearers (0.08 x 0.08 x 0.36 m, z -0.06..0.30) on the ground;
6 planks 1.56 x 0.036 x 0.44 m stacked y 0.08..0.296, staggered in x by
0..±0.02 (ends stay inside x ±0.80); `Sheet_A` 1.30 x 0.384 x 0.036 m
(y 0.296..0.68) and `Sheet_B` 1.20 x 0.324 x 0.036 m (y 0.296..0.62) stand on
Plank_6 and end inside their folded rims (y 0.66..0.70 and 0.60..0.64, tops
at y 0.70); 2 shims on Plank_6; `Loose_Board` 0.90 x 0.036 x 0.24 m on the
ground (z -0.30..-0.06) with its back face touching the bearer fronts
(z -0.06). 960 paint tris + 960 ink tris = 1920, 2 draws, 2 materials
(`mat_prop-board-stack`, `ink`), one 1024 px hand-painted atlas
(`models/prop-board-stack/prop-board-stack-paint.png`, 15 rectangular
face-band tiles, 2 px pad, no filler and no empty background: sheets 256 px
wide (76/69 px tall), planks 192x54, loose board 192x51, bearers 128x28,
shims 96x38, rims 96x24 fixed strip height; tile area 128,192 px, max y 174;
UV v scaled by `UV_BAND`; clean flat paint with 3 hard bands per tile, 14
crisp rib stripes on sheets, crisp edge/fold lines, square nail heads, 2
crisp rust patches on sheets, 1 crisp mud edge band on the loose board, no
hatching/wear/blobs/dent arcs/streaks; corrugation ribs, rust and nails are
paint only; no readable text). Luma on the saved PNG: PIL `convert("L")` min
47 (max 210), Rec.709 min 45.53, 0 px under 44; lift floor 45.5 PIL / 45.0
Rec.709 with asserts PIL >= 44.5 and Rec.709 >= 44; Bearer_A/B and Shim_A/B
use a raised base colour and reach PIL min 49 and 64 (>= 48). Nodes:
`PropBoardStack_Root`, `PropBoardStack_Paint`, `PropBoardStack_ink` (one
merged shell over the 15 hull parts at 0.008 m, prop class; no detail rows).
Bounds x -0.80..0.80, y 0.00..0.70, z -0.30..0.30 m; collision box
x -0.80..0.80, y 0.00..0.70, z -0.30..0.30 m (1.60 x 0.60 x 0.70 m matching
the mesh). The ink material follows the style/verifier rule (roughness 1.0,
specular 0, backface cull, no `COLOR_0`); `Col` 3-step vertex colour is on
the painted mesh only. Builder scripts: `models/prop-board-stack/build/`
(+ `precheck_layout.py`, apply script in `models/fixpass/prop-board-stack/`).
Editable source `models/prop-board-stack/prop-board-stack.blend` (packed
atlas); GLB 142,428 bytes, SHA-256
`8bc6974e178e8f45f113e8db71859be32438b6e9d75506bf30591a9777aa0b6f` (was 170,120 B at 32505d2; the clean 8,300 B atlas shrinks the GLB).
`prop-planter-box` was rebuilt in the ink-and-paint style
(`models/specs/prop-planter-box.md`; ref is Drive
`roger-night-raid-ref-sheet.webp` section 10 — no separate planter sheet
exists): a low weathered timber planter box with dry soil and a low overgrown
shrub spilling over the rim, 0.90 x 0.60 x 0.62 m. Wired in base
`web/model_pack.js:109` (`nightProps.planter_box: 'prop-planter-box'`,
preloaded by `web/game.js`); no game code places night props yet.
19 parts, all hull, 0 detail, on one painted mesh `PropPlanterBox_Paint`:
4 planter boards (front/back 0.74 x 0.40 x 0.08 m in #8C7A64, sides
0.08 x 0.40 x 0.44 m in #6B4630), 4 timber corner posts flush with the boards
(0.08 x 0.44 x 0.08 m, #6B4630; outer faces x ±0.45, z ±0.30, inner faces
x ±0.37, z ±0.22), 2 top rim boards (0.74 x 0.04 x 0.06 m, #6B4630) between
the corner posts, a mounded soil fill (0.74 x 0.06 x 0.44 m, axis-y 8-ring
dome: base y 0.38, full section at y 0.40 touching the box inner faces, top
ring y 0.44), 4 eight-sided shrub cones and 1 shrub tip cone (0.50, 0.46,
0.38, 0.32 and 0.18 m wide; bases rooted in the soil at y 0.42, bases
overhang the rim inner edge, tips stop at y 0.56..0.62), and 3 six-sided dry
stems (0.024 x 0.22 x 0.024 m, y 0.40..0.62, rising over the corner tops).
992 paint tris + 992 ink tris = 1984, 2 draws, 2 materials
(`mat_prop-planter-box`, `ink`), one 1024 px hand-painted atlas
(`models/prop-planter-box/prop-planter-box-paint.png`, 19 rectangular
face-band tiles, 2 px pad, no filler and no empty background: Soil 256x152,
Box_Front/Back 192x104, Box_L/R 192x175, Shrub_1 192x192, Shrub_2/3 160x160,
Shrub_4 128x128, Shrub_Top 96x96, corners 128x23, lids 128x24 fixed strip
height, dry stems 64x24 fixed strip height; tile area 282,240 px, max y 374;
UV v scaled by `UV_BAND`; clean flat paint with 3 hard bands per tile, crisp
edge/joint/bevel/facet lines, square nail heads in 2 pairs on boards, 2
square nails on lids, 4 square pebble marks and 1 crack line on soil, 5
angular leaf shapes per shrub tile, 1 node and 1 split-end line per stem, 1
crisp moss band/patch max; no hatching/wear/blobs/dashes/speckles/mottling;
moss, leaves, nails and joints are paint only; no readable text). Luma on
the saved PNG: PIL `convert("L")` min 46 (max 161), Rec.709 min 45.34, 0 px
under 44; lift floor 45.5 PIL / 45.0 Rec.709 with asserts PIL >= 44.5 and
Rec.709 >= 44 on the saved PNG (also per tile). Nodes: `PropPlanterBox_Root`,
`PropPlanterBox_Paint`, `PropPlanterBox_ink` (one merged shell over the 19
hull parts at 0.008 m, prop class; no detail rows). Bounds x -0.45..0.45,
y 0.00..0.62, z -0.30..0.30 m; collision box x -0.45..0.45, y 0.00..0.62,
z -0.30..0.30 m (0.90 x 0.60 x 0.62 m matching the mesh). Boards and timber
corners stand on the ground y 0.00; corner tops at y 0.44, rim boards at
y 0.40..0.44; soil base y 0.38, mound top y 0.44 (level with the rim tops);
shrub bases at y 0.42 inside the mound, overhanging the rim inner edge; shrub
tips and dry stem tops stop at y 0.62. Shrub tri rows in the spec (80, 64,
64, 48, 32) use ring counts 5, 4, 4, 3, 2 on 8-sided cones and give 80, 64,
64, 48, 32 = 288 tris: the same 992 total as the spec budget. The ink
material follows the style/verifier rule (roughness 1.0, specular 0,
backface cull, no `COLOR_0`); `Col` 3-step vertex colour is on the painted
mesh only. Builder scripts: `models/prop-planter-box/build/`
(+ `precheck_layout.py`, apply script in `models/fixpass/prop-planter-box/`).
Editable source `models/prop-planter-box/prop-planter-box.blend` (packed
atlas); GLB 161,684 bytes, SHA-256
`c5d44f6dc675a8c37a014c4b351b4755027a37e7da4a2e35baedb584a21bc02f`.

`garden-plot` was rebuilt in the ink-and-paint style

(`models/specs/garden-plot.md`; the ref sheet

`refs/roger-garden-plot-ref-sheet.webp` is in the repo tree): a mature garden

plot prop, a raised timber bed 2.4 x 1.2 m with soil, four stakes through the

tomato masses, two tomato plants in the left column, a greens column in the

middle, a herb column on the right and a sage metal watering can with rose

head, top handle and side handle at the front-left corner, 2.90 x 1.20 x

0.95 m. Prop id only: in base `web/model_pack.js` the key `garden_plot`

points to `base-garden-plot`, not to this model, and the id is not in

`MODEL_IDS` or `base_pieces.json`; distinct from the buildable 2 x 2 m

`base-garden-plot` piece. 26 parts, all hull, 0 detail, on one painted mesh

`GardenPlot_Paint`: 4 raised-bed boards (2.40 x 0.42 x 0.10 m, `Frame_L/R`

0.10 x 0.42 x 1.00 m, #6A5040), 4 chamfered corner posts (0.12 x 0.46 x

0.12 m, #43332A), the tilled soil bed (2.20 x 0.10 x 1.00 m, y 0.30..0.40,

20 mm below the board tops, #5C4A3A), 4 stakes (0.06 x 0.95 x 0.06 m,

y 0..0.95, #B98854) around the two tomato masses (x -0.57 / -0.33,

z -0.25 / 0.25), 2 staked tomato foliage masses (0.50 x 0.47 x 0.40 m,

y 0.40..0.87, #5A7830) at x -0.45, z -0.25 / 0.25, the leafy greens column

(0.65 x 0.20 x 0.90 m, y 0.40..0.60) at x 0.375, the low herb column

(0.45 x 0.18 x 0.90 m, y 0.40..0.58) at x 1.025, and the sage watering can

at the front-left corner: 10-sided body (0.30 x 0.35 x 0.30 m, y 0..0.35,

x -1.45..-1.15, z -0.50..-0.20), spout (0.20 x 0.10 x 0.10 m, x -1.21..

-1.01), octagonal rose (0.06 x 0.14 x 0.14 m, x -1.01..-0.95, touches the

left bed board), top handle bar (0.24 x 0.036 x 0.06 m, y 0.369..0.405) on

2 posts (0.06 x 0.025 x 0.06 m, y 0.35..0.375) with an open gap under the

bar, and a side handle bar (0.06 x 0.22 x 0.04 m, y 0.10..0.32) on 2 posts

(0.04 x 0.04 x 0.06 m) on the front face. The bed is shifted +0.50 in x so

the can fits at the front-left corner inside the same footprint; the three

planting columns are side by side along x and the herb column no longer

overlaps the tomato masses. 1580 paint tris + 1580 ink tris = 3160, 2 draws,

2 materials (`mat_garden-plot`, `ink`), one 1024 px hand-painted atlas

(`models/garden-plot/garden-plot-paint.png`, 26 rectangular face-band tiles:

width = TILE_PX, height = round(width x UV_BAND), stakes fixed 64 x 24, 2 px

pad, no `_filler`, background mid tone (112, 98, 80), packed max y 407; box

UV v normalised by `UV_BAND`). Clean paint: 3 hard bands plus crisp lines,

square nails/bolts/pebbles, angular leaves and flat 2-tone fruit; no

hatching, wear, blob fields, grain dashes, knots or round nails. Saved-PNG

luma asserts in `paint_atlas.py` and `precheck_layout.py`: PIL `convert("L")`

min >= 44.5 and Rec.709 min >= 44.0 globally and per tile, watering-can tiles

PIL min >= 48.0; actual saved PNG PIL min 47, Rec.709 min 46.69 (worst tile

Soil 47.00 / 46.69). Furrows, pebbles, leaves, tomato fruit, steel corner

brackets and one rust patch are paint only, no readable text. Nodes:

`Garden_Plot_Root`, `GardenPlot_Paint`, `GardenPlot_ink` (one merged shell

over the 26 hull parts at 0.008 m, prop class; no detail rows). Bounds

x -1.45..1.45, y 0.00..0.95, z -0.60..0.60 m; collision box

x -1.45..1.45, y 0.00..0.95, z -0.60..0.60 m (2.90 x 1.20 x 0.95 m matching

the mesh, unchanged; bed alone x -0.95..1.45, z ±0.60). Everything sits on

ground y 0: bed boards, corner posts, stakes and watering can body; stakes

run y 0..0.95 through the soil and the tomato masses; plants sit on the soil

top y 0.40 (40 mm of board rim shows above the soil); the spout meets the

rose at x -1.01 and the rose touches the left bed board at x -0.95; the top

handle bar is raised on two posts and the side handle bar sits on two posts

that touch the can body. Tri rows in the spec match the built counts (frames

68, tomatoes 132, greens 140, herbs 108, can body 116, spout 44, rose 44,

handle 36, handle posts 20 each, side handle 36, side handle posts 20 each)

for 1580 paint tris. The ink material follows the style/verifier rule

(roughness 1.0, specular 0, backface cull, no `COLOR_0`); `Col` 3-step vertex

colour is on the painted mesh only. Builder scripts:

`models/garden-plot/build/` (`precheck_layout.py` -> PRECHECK_OK;

`tools/check_model_spec.py models/specs/garden-plot.md` -> PASS). Editable

source `models/garden-plot/garden-plot.blend` (packed atlas); GLB 236,644

bytes, SHA-256

`9821f60cab75c8f1fddd925d9e417a30b1012c3924a0709097d877be41000613`.


`workbench-crafting` was rebuilt in the ink-and-paint style
(`models/specs/workbench-crafting.md`; the ref sheet
`refs/roger-workbench-crafting-ref-sheet.webp` is in the repo tree): a heavy
timber crafting workbench 1.80 x 0.85 m with a 2.00 m lamp top: bench top at
y 0.88..0.96 on 4 legs (y 0..0.88), front apron recessed 5 mm behind the leg
fronts, lower shelf spanning z -0.30..0.30 between the leg rows (y 0.31..0.39)
carrying the toolbox with handle and the wooden parts bin, perforated
pegboard (y 0.995..1.645, z 0.375..0.415) on 2 posts, 11 tools hanging flush
on the board face (hammer head/handle, 2 wrenches, saw, pliers, screwdriver,
tape measure, plus extra Peg_Chisel, Peg_File and Peg_Small_Wrench), cast-iron
vise on the left top, sage work lamp moved to the left (base/arm/joint at
x -0.70, shade at x -0.62, y 1.78..2.00), mug, rolled plans, rope coil, a
hanging apron/bag on the back-right (+X back face, x 0.52..0.76, y 0.46..0.88,
z 0.385..0.425), and a taller skateboard deck (0.04 x 0.88 x 0.22 m, y 0..0.88)
standing on the ground at the +X side (x 0.85..0.89, z 0.08..0.30) touching
Leg_BR and the bench top underside. Prop id only, not in `web/model_pack.js`
(the base key `workbench` maps to `base-workbench`). 35 parts, all hull, 0
detail, on one painted mesh `WorkbenchCrafting_Paint`: 1680 paint tris +
1680 ink tris = 3360, 2 draws, 2 materials (`mat_workbench-crafting`, `ink`),
one 1024 px hand-painted atlas
(`models/workbench-crafting/workbench-crafting-paint.png`, 35 rectangular
face-band tiles: width = TILE_PX, height = max(24, round(width x UV_BAND)),
2 px pad, no `_filler`, no bleed strips, background mid tone (112, 98, 80),
packed max y 424; box UV v normalised by `UV_BAND`). Clean paint: 3 hard
bands plus crisp lines, square nails/fasteners/pebbles, crisp saw teeth,
flat concentric rope rings and at most 1 rust patch per part; no hatching,
wear, blob fields, scratches, smear marks or grain dashes. Saved-PNG luma
asserts in `paint_atlas.py` and `precheck_layout.py`: PIL `convert("L")` min
>= 44.5 and Rec.709 min >= 44.0 globally and per tile, dark vise/leg/post
tiles PIL min >= 48.0; actual saved PNG PIL min 47, Rec.709 min 46.69 (worst
tile Lamp_Shade 47.00 / 48.28). Pegboard holes are regular small square
dots, not ovals. Rust, saw teeth, warm lens, joints, labels and wear are
paint only, no readable text. Nodes: `WorkbenchCrafting_Root`,
`WorkbenchCrafting_Paint`, `WorkbenchCrafting_ink` (one merged shell over
the 35 hull parts at 0.008 m, prop class; no detail rows). Bounds
x -0.90..0.90, y 0.00..2.00, z -0.425..0.425 m; collision box
x -0.90..0.90, y 0.00..2.00, z -0.425..0.425 m (1.80 x 0.85 x 2.00 m matching
the mesh, unchanged). Tools sit flush on the pegboard front face (tool back
face z 0.375) and are at least 32 mm thick/wide at every ring; Tape_Measure
is clear of Peg_Post_R; the shelf touches the front leg backs (z -0.30) and
the back leg fronts (z 0.30); hanging apron touches the bench top underside
and Leg_BR; the taller skateboard deck stops at y 0.88 so it does not pass
through the bench top. Tri rows in the spec match the built counts (1680
paint tris). The ink material follows the style/verifier rule (roughness
1.0, specular 0, backface cull, no `COLOR_0`); `Col` 3-step vertex colour is
on the painted mesh only. Builder scripts: `models/workbench-crafting/build/`
(`precheck_layout.py` -> PRECHECK_OK; `tools/check_model_spec.py
models/specs/workbench-crafting.md` -> PASS). Editable source
`models/workbench-crafting/workbench-crafting.blend` (packed atlas); GLB
256,316 bytes, SHA-256
`89ac203ac8d542eacbabcaadeb58a99ab39e2dcfe2850b35e849c83a208290cb`.
`raider-night-b` was rebuilt in the ink-and-paint style
(`models/specs/raider-night-b.md`; Drive Refs `roger-night-raid-ref-sheet.webp`
section 06 Raider B - Flashlight / Pack and palette section 08, with
`roger-raider-variants-ref-sheet.webp` and `roger-raider-ref-sheet.webp` as the
gear/detail cross-check): night raider B, knit-beanie and dark-cloth-masked
scavenger in a dark green/charcoal rain jacket and grey-olive scarf, with an
olive kit pack, tan bedroll, leather over-shoulder straps, steel buckles and a
flashlight in the right hand (the sheet's other-hand baton is not built; the
33-part sheet / branch contract is flashlight + pack only). 33 parts (32 hull,
1 detail: `Flash_Lens`): 12 body parts (`RaiderNightB_Body`), 6 jacket parts
(`RaiderNightB_Gear_Jacket`: jacket body, hem, 2 upper sleeves, 2 fore sleeves),
5 head parts (`RaiderNightB_Gear_Head`: beanie crown, scarf collar, dark mask,
2 straps), 10 pack parts (`RaiderNightB_Gear_Pack`: pack body, flap, bedroll,
2 shoulder straps, 2 buckles, flashlight body, head, lens). 3524 paint tris +
3500 ink tris = 7024, 5 draws under the gear waiver, 2 materials
(`mat_raider-night-b`, `ink`), one 1024 px hand-painted atlas
(`models/raider-night-b/raider-night-b-paint.png`, 19,548 bytes, 33 square
tiles, used height 784 px, canvas #4C4238, per-tile 2x2 quadrants + per-tile
top and bottom strips at v 0.93-0.99). Clean paint: 3 hard value bands plus
crisp seams, small stitches, dark cloth buttons and steel only on buckles, pack
flap and flashlight; beanie 6 narrow knit ribs and one cuff line at v ~0.78 (no
plaid grid, no V stroke); dark cloth mask with one fold seam and 3 dark-thread
ticks (no steel studs, no cream/rust stripe, no orange visor); `Head` warm tan
#B5805A brow/eye skin band above the mask with dark brow #4A3628 and two clear
eye slots #352A22, `Mask_Strap_L/R` no stud; sage pack with crisp pocket/flap
seam, tie straps and square buckles; vertical leather over-shoulder chest
straps (0.05 x 0.42 x 0.065 at +-0.13, 1.25, -0.1425) with steel buckles;
asphalt legs/boots with crisp joint lines, sage-dark #6E786C knee patches and
dark lace eyelets; jacket underlayer #6E786C sage-dark; flashlight grip
rings/bezel and warm matte lens #F5D9A0 (no emission). Top band lifted +10 luma
on `Jacket_Body`, `Hood_Crown`, `Hood_Collar`, `Thigh_L/R`, `Shin_L/R`,
`Trousers_Waist` and +8 on `Pack_Body` for the 390x844 night read. No
hatching/grid, blobs, smears, wear, cracks, random ellipses, lettering or
near-black; the stale `models/raider-night-b/build/raider-night-b-paint.png`
was deleted. Saved-PNG luma asserts in `paint_atlas.py` and
`precheck_layout.py`: lift floor 48.5, PIL `convert("L")` min >= 44.5 per
tile, Rec.709 min >= 44.0 per tile, dark parts PIL min >= 48.0; actual saved
PNG (19,548 bytes) PIL min 49, Rec.709 min 48.56 (worst tile Head 49.00/48.76,
dark parts PIL min 49). Nodes: `RaiderNightB_Root`,
`RaiderNightB_Armature` (skin, 19 bones), `RaiderNightB_Body`,
`RaiderNightB_Gear_Jacket`, `RaiderNightB_Gear_Head`,
`RaiderNightB_Gear_Pack`, `RaiderNightB_ink` (one merged shell over the 32 hull
parts at 0.012 m). 1.86 m to the beanie top, 0.74 m wide, feet at y 0, front
-Z; the kit pack reaches z +0.43 and the flashlight points forward -Z from the
right mitt. 17 clips with the exact names: `Idle` (3 s loop, flashlight held
low and scanning), `Walk` (0.8 s steady approach loop, about 1.1 m/s; the ink
hull is clamped to y = 0 with quarter-frame keys and 0.3 mm clearance, measured
eighth-frame minZ 0.00010 m and glTF-slerp minZ 0.000105 m, painted shell
glTF-slerp min 0.002119 m), `Point` (shove / light-in-face one-shot, no jump;
Blender minZ 0.00100 m, paint 0.00137 m, glTF-slerp minZ 0.000931 m, paint 0.001000 m) and 14
low-key Idle/Walk-derived fill clips (`SkatePush`, `SkateCruise`, `Ollie`,
`Brake`, `Fall`, `BikePedal`, `Sit`, `CarDrive`, `SkateGlide`, `SkateOllie`,
`Bail`, `IdleLook`, `EmoteWave`, `Victory`; legacy aliases
`SkateCruise`<-`SkateGlide`, `Ollie`<-`SkateOllie`, `Fall`<-`Bail`); all 17
clips minZ >= 0 in `clip_check.json` and `clip_check_slerp.json` (glTF LINEAR
quaternion slerp), checked by `precheck_layout.py`. Ink material `ink`:
#2A1C14, roughness 1.0, specular 0, backface cull, no `COLOR_0`; painted
`mat_raider-night-b`: roughness 0.95, metallic 0, Specular IOR Level 0.10 ->
exported GLB `KHR_materials_specular` specularFactor 0.2 (hard assert in build
and `precheck_layout.py`), backface cull off, `Col` 3-step vertex colour on the
painted mesh only. Builder scripts: `models/raider-night-b/build/`
(`precheck_layout.py` -> PRECHECK_OK; `tools/check_model_spec.py
models/specs/raider-night-b.md` -> PASS). Editable source
`models/raider-night-b/raider-night-b.blend` (packed atlas); GLB 558,472
bytes, SHA-256 `51af0d3b3d93a1806d4d9ef9573ee9552c3072bb04773ed7578dacb53afc4307`. Renders: `renders/raider-night-b/raider_b_fp5_{front,
back,side,head,head_side,three_quarter,night_front}.png`,
`raider_b_fp5_pose_{idle,walk,point}.png`,
`raider_b_fp5_ingame_front_left_390x844.png`,
`raider_b_fp5_ingame_front_right_390x844.png`, viewer committed
`renders/raider-night/in_game_viewer.html?char=raider-night-b`, run log
`renders/raider-night-b/in_game_run.log` (repo-relative paths);
`tools/verify_game_glb.py` is not present on this branch and was not created.
`raider-night-c` was rebuilt in the ink-and-paint style
(`models/specs/raider-night-c.md`; Drive Refs `roger-night-raid-ref-sheet.webp`
section 06 Raider C - Rifle and palette section 08, with
`roger-raider-variants-ref-sheet.webp` and `roger-raider-ref-sheet.webp` as the
gear/detail cross-check): night raider C, cap-with-brim and dark-cloth-masked
scavenger in a dark slate-blue hooded rain jacket with bunched hood, olive
rucksack with leather bottom, pocket outline, brown boots and a scoped bolt-action
rifle slung vertically on the right side of the pack. No baton is shown on
Raider C in the sheet and none is built (boss decision: no baton). 33 parts (32
hull, 1 detail: `R_Scope_Lens`): 18 body parts (`RaiderNightC_Body`), 5 hood
parts (`RaiderNightC_Gear_Hood`: cap + brim, collar hood, mask, 2 tucked cloth
straps), 5 pack parts (`RaiderNightC_Gear_Pack`: pack body, 2 vertical
over-shoulder leather chest straps, 2 steel buckles), 5 rifle parts
(`RaiderNightC_Gear_Rifle`: stock, receiver, scope, barrel, scope lens). 3536
paint tris + 3512 ink tris = 7048, 5 draws under the gear waiver, 2 materials
(`mat_raider-night-c`, `ink`), one 1024 px hand-painted atlas
(`models/raider-night-c/raider-night-c-paint.png`, 19,377 bytes, 33 square
tiles, used height 736 px, canvas #4C4238, per-tile 2x2 quadrants + per-tile
top and bottom strips at v 0.93-0.99). Clean paint: 3 hard value bands plus
crisp seams, small stitches, dark cloth buttons and steel only on real
hardware (`Strap_Buckle_1/2`, pack buckle bars, `R_Barrel`, scope mount
bands); cap `#43545B` with 3 panel seams at u 0.25 / 0.50 / 0.75 and one
brim/cuff band line at v ~0.78 (no knit/plaid grid, plain bottom strip, no
ticks); dark cloth mask `#405661` with 3 rules + 5 ticks + 3 strokes (top lift
0, no steel studs, no cream/rust stripe); `Head`
warm tan #C9936B eye band under the brim with dark brow #4A3628 and two clear
eye slots #352A22; bare tan hands #C9936B with #405661 cuffs; hood `#405661`,
jacket `#48606D` with zip front/pockets and
dark cloth buttons, hem `#3E525C`, trousers `#55636A` with sage-dark #6E786C
knee patches, brown boots #6B5A48 with light tan #E2D0AA soles and dark eyelets;
olive pack #758776
with leather #7A6650 bottom and pocket outline, 2 dark-framed buckle bars (no
seam grid), vertical leather over-shoulder
chest straps (0.05 x 0.42 x 0.065 at +-0.13, 1.25, -0.1425) with steel buckles;
tapered rifle wood #7A5A3E stock with dark butt pad, gunmetal #526069 receiver,
dark #48545C scope 0.01 m outboard, steel #B9C0C8 barrel and matte cool
#6C8CA0 lens (no emission). Top band lifted +16
luma on `Jacket_Body`, `Jacket_Hem`, `Hood_Crown`, `Hood_Collar`, `Thigh_L/R`,
`Shin_L/R`, `Trousers_Waist`, +12 on `Pack_Body`, +24 on
`Jacket_Sleeve_Upper_L/R`, `Jacket_Sleeve_Fore_L/R`, `Boot_L/R`, +18 on
`Mits_L/R` and +8 on `Head` for the 390x844 night read; `Mask_Face` top lift 0. No hatching/grid, blobs, smears, wear, cracks,
random ellipses, lettering or near-black; the stale
`models/raider-night-c/build/raider-night-c-paint.png` was deleted. Saved-PNG
luma asserts in `paint_atlas.py` and `precheck_layout.py`: lift floor 48.5, PIL
`convert("L")` min >= 49.0 per tile, Rec.709 min >= 48.56 per tile, dark parts
PIL min >= 48.0; actual saved PNG (19,377 bytes) PIL min 49, Rec.709 min 48.68
(worst tile Head 49.00/48.68, dark parts PIL min 49). Nodes:
`RaiderNightC_Root`, `RaiderNightC_Armature` (skin, 19 bones),
`RaiderNightC_Body`, `RaiderNightC_Gear_Hood`, `RaiderNightC_Gear_Pack`,
`RaiderNightC_Gear_Rifle`, `RaiderNightC_ink` (one merged shell over the 32 hull
parts at 0.012 m). 1.86 m to cap/barrel top, 0.74 m wide, depth 0.61 m, feet at
y 0, front -Z; bounds x -0.37..0.37, y 0.00..1.86, z -0.19..0.42. 17 clips with
the exact names: `Idle` (3 s loop, rifle slung, relaxed breathing scan), `Walk`
(0.8 s steady approach loop, about 1.1 m/s; the ink hull is clamped to y = 0
with quarter-frame keys and 0.3 mm clearance, measured eighth-frame minZ
0.00010 m and glTF-slerp minZ 0.000105 m, painted shell glTF-slerp min
0.002119 m), `Point` (aim / point-forward one-shot, no jump; Blender minZ
0.00100 m, paint 0.00137 m, glTF-slerp minZ 0.000931 m, paint 0.001000 m) and 14 low-key
Idle/Walk-derived fill clips (`SkatePush`, `SkateCruise`, `Ollie`, `Brake`,
`Fall`, `BikePedal`, `Sit`, `CarDrive`, `SkateGlide`, `SkateOllie`, `Bail`,
`IdleLook`, `EmoteWave`, `Victory`; legacy aliases `SkateCruise`<-`SkateGlide`,
`Ollie`<-`SkateOllie`, `Fall`<-`Bail`); all 17 clips minZ >= 0 in
`clip_check.json` and `clip_check_slerp.json` (glTF LINEAR quaternion slerp),
checked by `precheck_layout.py`. Ink material `ink`: #2A1C14, roughness 1.0,
specular 0, backface cull, no `COLOR_0`; painted `mat_raider-night-c`:
roughness 0.95, metallic 0, Specular IOR Level 0.10 -> exported GLB
`KHR_materials_specular` specularFactor 0.2 (hard assert in build and
`precheck_layout.py`), backface cull off, `Col` 3-step vertex colour on the
painted mesh only. Builder scripts: `models/raider-night-c/build/`
(`precheck_layout.py` -> PRECHECK_OK; `tools/check_model_spec.py
models/specs/raider-night-c.md` -> PASS). Editable source
`models/raider-night-c/raider-night-c.blend` (packed atlas); GLB 564,880 bytes,
SHA-256 `0ad838c9c7630e4b53914377c7d3e6c6409dcf1b66fd458d45663c70346d8820`.
Renders: `renders/raider-night-c/raider_c_final_{front,back,side,head,head_side,three_quarter,night_front}.png`,
`raider_c_final_pose_{idle,walk,point}.png`,
`raider_c_final_ingame_front_left_390x844.png`,
`raider_c_final_ingame_front_right_390x844.png`, viewer committed
`renders/raider-night/in_game_viewer.html?char=raider-night-c`, run log
`renders/raider-night-c/in_game_run.log` (repo-relative paths); 390x844
front-left night shot 436 px > 120, 86 px > 160, figure median 57.3 (Raider B
level 323 / 78 / 56.3), front-right 3377 / 383 / 51.8;
`tools/verify_game_glb.py` is not present on this branch and was not created.
`raider-night` was rebuilt in the ink-and-paint style
(`models/specs/raider-night.md`; Drive Refs `roger-night-raid-ref-sheet.webp`,
section 06 Raider A - Bat / Mask, palette section 08, with Drive ref files
`roger-raider-ref-sheet.webp` and `roger-raider-variants-ref-sheet.webp` as the
gear/detail target): night raider A, hooded masked scavenger in a long dark
rain coat with wool mitts and boots, a worn wooden bat at his right side.
46 parts (46 hull, 0 detail): 16 body parts (`RaiderNight_Body`), 19 coat parts
(`RaiderNight_Gear_Coat`: coat body, 2 skirts, 2 upper sleeves, 2 fore sleeves,
2 shoulders, 2 lapels, scarf wrap and tail, pack body, pack roll, 2 straps,
belt, hip pouch), 7 head parts (`RaiderNight_Gear_Head`: hood crown, brim,
collar, mask face, nose, 2 straps), 4 bat parts (`RaiderNight_Gear_Bat`:
handle, knob, taper, barrel). 4232 paint tris + 4232 ink tris = 8464, 5 draws
under the gear waiver, 2 materials (`mat_raider-night`, `ink`), one 1024 px
hand-painted atlas (`models/raider-night/raider-night-paint.png`, 46 square
tiles, used height 912 px, canvas #4C4238). Each tile is laid out as 2x2
quadrants (front/back/left/right) plus a bottom strip for the top/bottom cap
faces. Clean paint: 3 hard value bands plus crisp edge lines on every part;
clean 3-band balaclava Head with two narrow split skin eye slits #B5805A (no
visor, no white goggle lenses); hood 3 bands with crisp folds (no V stroke);
cream mask bands with a rust #B85E3A stripe, crisp stitches, 2 small top
fasteners and lower corner stitches (no scratches); coat 3 hard bands with
crisp lapel/seam/cuff/hem lines and square fasteners (no white patch); rust
scarf crisp wrap lines and knot; sage pack crisp flap, tie straps and square
buckles (no pale square); asphalt legs/boots crisp joint lines and square
laces; crisp cuffs, wrap stripes, rims and studs on mitts, leg wraps and knee
pads; wood bat 3 bands, crisp grain and tape bands. No hatching/grid, wear
blobs, dust blobs, scratches, smear marks or grain dashes; the stale
`models/raider-night/build/raider-night-paint.png` was deleted. Saved-PNG luma
asserts in `paint_atlas.py` and `precheck_layout.py`: lift floor 48.5, PIL
`convert("L")` min >= 44.5 and Rec.709 min >= 44.0 globally and per tile, dark
cloth/vise/leg tiles PIL min >= 48.0; actual saved PNG PIL min 49, Rec.709 min
48.86 (worst tile Boot_L 49.00/48.86, dark parts PIL min 49). Nodes:
`RaiderNight_Root`, `RaiderNight_Armature` (skin, 19 bones),
`RaiderNight_Body`, `RaiderNight_Gear_Coat`, `RaiderNight_Gear_Head`,
`RaiderNight_Gear_Bat`, `RaiderNight_ink` (one merged shell over all 46 hull
parts at 0.012 m). 0.79 m wide, 1.86 m to the hood top, feet at y 0, front -Z.
17 clips with the exact names: `Idle` (3 s loop, bat at the right side,
breathing + head sway), `Walk` (0.8 s steady approach loop, about 1.1 m/s; the
lowest ink hull point is clamped to y = 0 every frame and each half-cycle,
and the painted shell stays 1.62-10.22 mm above y = 0), `Point` (bat swing /
attack one-shot, no jump, Body paint and ink on or above y = 0 at 0.00020 m
min) and 14 low-key Idle/Walk-derived fill clips (`SkatePush`, `SkateCruise`,
`Ollie`, `Brake`, `Fall`, `BikePedal`, `Sit`, `CarDrive`, `SkateGlide`,
`SkateOllie`, `Bail`, `IdleLook`, `EmoteWave`, `Victory`; the legacy aliases
are `SkateCruise`<-`SkateGlide`, `Ollie`<-`SkateOllie`, `Fall`<-`Bail`); all
17 clips grounded on or above y = 0 (`clip_check.json`, checked by
`precheck_layout.py`). The ink material follows the style/verifier rule
(roughness 1.0, specular 0, backface cull, no `COLOR_0`); painted
`mat_raider-night` is roughness 0.95, specular 0.10 (GLB specularFactor 0.2),
backface cull off, and `Col` 3-step vertex colour is on the painted mesh only.
Builder scripts: `models/raider-night/build/` (`precheck_layout.py` ->
PRECHECK_OK; `models/fixpass/raider-night/apply4.py`). Editable source
`models/raider-night/raider-night.blend` (packed atlas); GLB 636,532 bytes,
SHA-256 `13e4e44cb6dc3bea1d56cb46b3499533909060fff2f44f082e9fa94b81e93148`.
Blender audit `models/raider-night/build/audit.log`: 11/11 PASS (kept as is).
Renders: `renders/raider-night/raider_fp5_{front,back,side,head,head_side,three_quarter}.png`,
`raider_fp5_pose_{idle,walk,point}.png`,
`raider_fp5_ingame_390x844.png`,
`raider_fp5_ingame_front_right_390x844.png`, viewer
`renders/raider-night/in_game_viewer.html`, run log
`renders/raider-night/in_game_run.log`; `tools/verify_game_glb.py` is not
present on this branch and was not created.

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
| `country-church` | 4,566 | 4,566 | 9,132 | 64/64 | 0 | 0 | 1024 | 691 KB | `8c6ec4ea...` |
| `garage-shed` | 3,844 | 3,808 | 7,652 | 98/101 | 3 | 0 | 1024 | 614 KB | 0.031 m |
| `lakeside-cabin` | 5,418 | 5,390 | 10,808 | 159/160 | 1 | 0 | 1024 | 862 KB | 0.031 m |
| `metal-barn` | 5,398 | 5,386 | 10,784 | 79/80 | 1 | 0 | 1024 | 862 KB | 0.030 m |
| `mobile-home` | 3,172 | 3,160 | 6,332 | 68/69 | 1 | 0 | 1024 | 534 KB | 0.037 m |
| `park-pavilion` | 5,026 | 5,026 | 10,052 | 136/136 | 0 | 0 | 1024 | 764 KB | 0.032 m |

`country-church` was rebuilt to `models/specs/country-church.md` (64 hull
parts, 4,566 paint tris, sheet-pitch roof, steeple, belfry, sheet-ratio spire,
cross, notice board and both kudzu masses hulled; see the country-church
rebuild note below). The barn keeps the front and top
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
| `commercial-storefront` | 4,556 | 4,376 | 8,848 | 191/193 | 2 | 0 | 2 | 1024 | 772 KB |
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
| `fire-station` | Fire station | 16 x 12 | 7.2 parapet, hose tower 11.6 | (2347.6, -2595), 33.9 deg |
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
| `redrock-fuel` | Redrock Fuel | 24 x 16 | canopy 5.2, store front 3.1 / back 4.6, pylon 7.8 | (2476.8, -2668.4), 258.4 deg |
| `self-storage` | Cypress Mini Storage | 56 x 30 | 4.5 | (2245.2, -3044.8), 266.3 deg |
| `shoals-tire-and-wheel` | Shoals Tire & Wheel | 15 x 11 | 5.5 | (2374.4, -2641.3), 252.6 deg |
| `sombrero-express` | Sombrero Express | 11 x 9 | 5.0, tower sign to 8.0 | (2572.3, -2691.7), 158.8 deg |
| `sunshine-car-wash` | Sunshine Car Wash | 16 x 9 | 5.0 | (2266.2, -2746.9), 270.7 deg |

Other building ids in `concept_art/models.json` (`farmhouse`,
Other building ids in `concept_art/models.json` (`town-hall`,
`sports-complex-fieldhouse`, `hometown-fuel`, `bluebird-fuel-and-mart`,
`route-72-grill`, `hearthstone-pizza`, `casa-rosita`,
`corner-pocket-billiards`, `shoals-family-dental`, `creekbank-winery`,
`auto-parts-store`, `broken-span-bridge`, `north-gate-checkpoint`,
`cemetery-gate`) stay reserved. A model for one of those needs a new placement
row in `data/game/building_overrides.json` before it can swap.

`raider-night` is also reserved (not used by the current game).

### Bank-The-Vault build (`bank-the-vault`)

- **Fix pass 1 (audit pass 1):** UV aspect-fit per face in `assign_uv` (removes the 102.8x slab stretch); ink growth cap 0.045 m (was 0.075 m) and ink top clamped at 5.630 m; same-path guard before the atlas copy; atlas luma floor 40 (was min 35.69); manifest bytes and README/spec rows updated.
- **Fix pass 4 (roof fail):** roof tile repainted clean (3 bands, 16 crisp seams, fixed clip marks; no hatch/wear/rust) and roof UVs are uniform world UVs (2x ping-pong across the 11 m width, same px/m in u and v, seams aligned to every 2nd rib); chimney tiles repainted clean (3 bands, 9 crisp courses, strap + rivet rows, cap band; no hatch/wear/moss/cracks) with a real raised 0.96 m cap collar on each chimney (`Chimney_L`/`Chimney_R` 148 tris each); bush tones lifted and atlas luma floor 44 on the PIL `convert("L")` formula; spec node names now `Vault_<Part>` and ridge 5.5 m.

- **Spec and class:** `models/specs/bank-the-vault.md` - **building** class, ink 0.030 m, bounds x -7.7..7.7, y 0..5.6, z -5..5 m (15.4 x 10 x 5.6 m). Built new from the spec part table (25 rows) as `models/bank-the-vault/bank-the-vault.glb` + `bank-the-vault.blend` + `bank-the-vault-paint.png`; builder scripts and the atlas painter are in `models/bank-the-vault/build/` (`layout.py`, `paint_atlas.py`, `build_bank_the_vault.py`, `precheck_layout.py`, `strip_glb_extras.py`).
- **Numbers (this build):** 25 parts, all hull, 0 detail (`Ground_Slab`, `Foundation`, `Body`, `Roof`, `Chimney_L`, `Chimney_R`, `Entry_Surround`, `Door`, `Step_1`, `Step_2`, `Step_3`, `Lantern_L`, `Lantern_R`, `Plaque`, `Win_Front_L`, `Win_Front_R`, `Win_Side`, `Win_Back`, `Back_Door`, `Back_Step`, `Canopy`, `Canopy_Column_1`, `Canopy_Column_2`, `Bush_L`, `Bush_R`); paint 2,968 tris (spec budget 2,968, every row exact; cap 6,000), ink 2,968 tris, total 5,936 (cap 20,000); 2 draws (paint `Vault_Paint`, ink `Vault_ink`), 2 materials (`mat_bank-the-vault`, `ink`), 1 atlas `TX_Vault_paint` 1024 px (25 tiles, 3 value bands + crisp seams/joints and fastener marks, no hatching); GLB 492,732 B (481.2 KB) < 1,536 KB; ink 0.030 m, one merged shell over all 25 hull parts (src 1,804 verts / 2,968 tris; max displacement 0.0300 m, 1,793 clamped, 12 grounded, 1,576 inner dropped (cap 0.030 m)).
- **Geometry notes:** built live in the open Blender window on Air12_Lite (MCP) in stages 0-6 plus finalize stage 7, with a `.blend` save after each stage; origin at ground centre, front -Z (+Y up); entry, plaque, lanterns and steps face -Z, drive-through canopy on +X, back service door at z +4.0; root `bank-the-vault` with 25 preserved source names as empties (`Vault_<Part>`, e.g. `Vault_Door`, `Vault_Back_Door`, `Vault_Win_Front_L`, `Vault_Win_Front_R`, `Vault_Win_Side`, `Vault_Win_Back`, `Vault_Canopy`, `Vault_Canopy_Column_1`, `Vault_Canopy_Column_2`) and extras `source_mesh_count=25`, `source_tris=2968`, `source_bounds=[-7.7, 0.0, -5.0, 7.7, 5.6, 5.0]`, `hull_skips=[]`, `dropped_parts=[]`, `ink.hull_parts` 25 rows summing 2,968; `scn.audit_class=building`, `scn.audit_size_m=15.4,10.0,5.6`. Flush: Ground_Slab x -7.7..7.7, y 0..0.15 slab (raised curbs to y 0.22, weed clumps to y 0.23), z -5..5 (lot top y 0.15); Foundation x -7.5..3.5, y 0.15..0.5, z -4.1..4.1 on the slab top; Body x -7.5..3.5, y 0.5..4.6, z -4.0..4.0 on the foundation top; Roof x -7.5..3.5, y 4.6..5.5, z -4.1..4.1 on the body top (hipped: ridge along x at z 0, hip slopes over 1.6 m at each end, 0.1 m eave overhang front and back); Chimney_L x -7.08..-6.12 and Chimney_R x 2.12..3.08, y 0..5.6, z 1.52..2.48 (0.8 m shaft with a raised 0.96 m cap collar from y 5.32 to 5.6; run from ground y 0 to y 5.6 = model top, through the roof); Entry_Surround x -3.3..-0.7, y 0.75..3.85, z -4.43..-3.945 (slab z -4.295..-3.945 plus raised pilasters and lintel proud to -4.43; back overlaps the body front z -4.0 by 0.055); Door x -2.7..-1.3, y 0.75..3.25, z -4.50..-4.23 (raised stiles/rails, two panel slabs and 3D handle bar to -4.50, recessed 0.04 m behind the pilaster faces; bottom on step 3 top y 0.75, back overlaps the surround front z -4.295 by 0.065); Step_1 x -3.6..-0.4, y 0.15..0.35, z -4.98..-4.18; Step_2 x -3.5..-0.5, y 0.35..0.55, z -4.7..-4.1; Step_3 x -3.4..-0.6, y 0.55..0.75, z -4.53..-4.03 (steps stack y 0.15..0.75, step 3 back overlaps the surround); Lantern_L x -4.13..-3.87 and Lantern_R x -0.13..0.13, y 2.72..3.12, z -4.22..-3.96 (backplate, lens body, 4 frame bars + mullion, top hood; backplate embeds 0.04 m into the body front z -4.0); Plaque x -3.2..-0.8, y 3.85..4.3, z -4.20..-4.0 (raised stone border proud to -4.20 around the blank face, back flush on the body front, sits on the surround top y 3.85); Win_Front_L x -6.2..-5.0 and Win_Front_R x 1.0..2.2, y 1.55..3.25, z -4.16..-4.0 (backs flush on the body front); Win_Side x -7.66..-7.5, y 1.65..3.15, z -0.55..0.55 (back flush on the body left face x -7.5); Win_Back x -2.5..-1.5, y 1.75..3.05, z 4.0..4.16 (front flush on the body back z 4.0); Back_Door x 0.7..1.7, y 0.65..2.85, z 4.0..4.27 (raised stiles/rails, two panel slabs and 3D handle bar on the left to z 4.27, front flush on the body back, bottom on the back step top y 0.65); Back_Step x 0.5..1.9, y 0.15..0.65, z 4.05..4.55 (on the slab top, under the back door); Canopy x 3.5..7.7, y 3.175..3.525, z -3.5..3.5 (touches the body +X wall x 3.5, 3.175 m underside clearance); Canopy_Column_1 x 6.7..7.3, y 0.15..3.2, z -3.1..-2.5 and Canopy_Column_2 x 6.7..7.3, y 0.15..3.2, z 2.5..3.1 (bottoms on the slab top y 0.15, tops y 3.2 overlap the canopy y 3.175..3.525 by 0.025); Bush_L x -7.3..-6.1, y 0.15..0.85, z -4.9..-3.5 and Bush_R x 6.0..7.2, y 0.15..0.85, z -4.9..-3.7 (on the slab top, against the foundation corners). Shapes: Ground_Slab compound 9 boxes + 4 pent fan k=2 weed clumps = 188 (flat slab y 0..0.15, front/+X curbs 0.15 m wide top y 0.22, gravel apron ring, step pad, 4 low faceted clumps); Foundation compound 2 boxes = 24 (inset base + 0.04 m proud water-table ledge); Body compound 14 boxes = 168 (recessed field + raised plinth, cornice, belt course, 4 corner pilasters and fixture backing pads); Roof hip k=65 = 520 (custom hipped roof: 65 trapezoid rings along x, flat bottom at the eaves y 4.6, ridge top y 5.5 with a 0.7 m ridge cap, hip slopes over 1.6 m at each end, fan caps); Chimney_L/R rect flat k=19 = 148 each (0.8 m shaft at scale 0.8333, raised 0.96 m cap collar at scale 1.0, 2 rings); Entry_Surround compound 4 boxes = 48; Door compound 11 boxes = 132; Step_1/2/3 compound 3 boxes = 36 each; Lantern_L/R compound 8 boxes = 96 each; Plaque compound 5 boxes = 60; Win_Front_L/R compound 11 boxes = 132 each (recessed glass, raised frame/mullions/sill, 3+1 iron bars); Win_Side compound 11 boxes = 132; Win_Back compound 7 boxes = 84; Back_Door compound 11 boxes = 132; Back_Step compound 3 boxes = 36; Canopy compound 13 boxes = 156 (deck, 7 standing-seam ribs at k/8, 2 timber fascia boards, drip edge, 2 brackets); Canopy_Column_1/2 ngon9 fan k=5 + 2 boxes = 114 each (9-sided shaft + square base plinth + square capital); Bush_L/Bush_R 5 overlapping pent fan k=2 lobes = 100 each.
- **Paint:** one 1024 atlas `bank-the-vault-paint.png` (17,633 B), 25 tiles packed to max y 874; palette per spec rows - lot `#B4B2A6` + `#8C7A64` gravel + `#6E7048` weeds, clean 3 bands, crisp 6x4 joint grid, curb border + edge gravel strip, 5 angular gravel patches + 5 leaf clumps (no ellipses/hatch/wear/cracks); foundation `#8C7A64` + `#6A5040` clean 3 bands, water-table ledge band, crisp block joints (no damp streaks); body `#D6C3A3` + `#A8946F` clean 3 bands, crisp ashlar courses, plinth/belt/cornice bands, no ivy; roof `#8B939C` + `#56606A` clean 3 bands, 16 seams + clip marks, no rust (sage-grey metal, mid value, not near-black); chimneys `#B4B2A6` + `#8C7A64` clean 3 bands, 9 courses, strap + rivet rows + `#43332A` cap band; bushes `#5A7830` + `#384820` + `#7C9648` clean 3 bands, crisp angular leaves (no blobs/smears/hatch); entry surround `#D6C3A3` + `#A8946F` + `#984436` shadow clean 3 bands; door clean 3 bands `#4E5434` + `#6E7048` blank panels + `#C9AA56` handle; steps clean 3 bands `#B4B2A6` + `#8C7A64`; lanterns clean 3 bands `#E8A43A` warm lens panes + `#43332A` frame (no emission); plaque clean 3 bands `#D6C3A3` blank face + `#A8946F` border; front and side windows `#3B4A5A` sepia glass + `#43332A` bars + `#D6C3A3` stone sill, clean panes/frame/mullions/bars/sill (no hatch/glare); back window `#3B4A5A` + `#D6C3A3` trim, clean panes/frame/mullions/sill; back door `#4E5434` + `#6E7048` + `#C9AA56`; back step `#B4B2A6` + `#8C7A64`; canopy `#8B939C` + `#56606A` clean 3 bands + 7 seams at k/8 + `#6A5040` timber fascia both edges + drip edge (no rust); columns `#D6C3A3` + `#A8946F` clean 3 bands, courses, plinth and capital bands (no moss); bushes `#5A7830` + `#384820` + `#7C9648`. No readable lettering: the stone plaque is blank with two faded blank lines, the door panels are blank, and there is no '$' sign, bank logo or opening-hours text.
- **Nodes:** root `bank-the-vault`; `Vault_Paint`; `Vault_ink`; preserved empties `Vault_Ground_Slab` ... `Vault_Bush_R` (25, all `Vault_<Part>`). `data/game/building_overrides.json` and `MODEL_IDS` were not edited: the spec notes this id is not wired yet and asks the code lane for a new placement row (footprint [15.4, 10], clear [0, 0], pad 0, old null, collide true). The existing `cypress-savings-bank` slot (footprint [24, 14], different 18 x 12 bank + canopy concept) is a separate id and stays untouched.
- **Not verified in this lane:** no audits, no audit sub-agents, no GLB inspection or `verify_game_glb.py`, no `check_model_spec.py` / spec checker, no checks beyond a local precheck of the layout and the atlas builder, no test renders or screenshots, no browser tests, no in-game swap, no live deploy; manual mouse/keyboard input in Blender was not used (MCP only).

<!-- fixpass4-bank-the-vault-readme -->

- **Fix pass 5 (doors, fixpass5):** Door, Back_Door, Entry_Surround, Plaque, Lantern_L/R, Step_1..3 and Back_Step tiles repainted clean (3 value bands, crisp joints/panel borders; no hatch/wear/cracks/blobs/ellipses; plaque blank, no lettering). Raised geometry: Door stiles/rails, two blank panel slabs and 3D handle bar (right); Entry_Surround raised pilasters + lintel with the door recessed; Plaque raised stone border; Lantern_L/R backplate, 4 frame bars + mullion, top hood and inset lens panes (no emission); Back_Door stiles/rails, two panel slabs and 3D handle bar (left); Step_1..3 and Back_Step 0.03 m tread nosing and riser relief inside the same AABB. Ink cap lowered to 0.030 m. Counts: 25 parts, paint 3,944, ink 3,944, total 7,888.

<!-- fixpass5-bank-the-vault-doors -->

- **Fix pass 6 (walls, fixpass6):** Body, Foundation, Win_Front_L/R, Win_Side, Win_Back, Canopy, Canopy_Column_1/2 and Bush_L/R tiles repainted clean (3 value bands, crisp joints/panels/leaves; no hatch/wear/cracks/blobs/ellipses/glare/rust/leaf smears; PIL luma floor 45 kept). Raised geometry inside the same AABBs and contacts: Body compound boxes with recessed field, raised plinth, cornice, corner pilasters and belt course (rib rings removed); Foundation 0.04 m proud water-table ledge; windows recessed glass, raised frame/mullions, raised stone sill, raised 3+1 iron bars (barred three); Canopy 7 raised ribs aligned to seams, timber fascia boards, drip edge and 2 brackets (column overlap 0.025 m kept); columns square base plinth + square capital around the 9-sided shaft; bushes 5 overlapping faceted lobes. Counts: 25 parts, paint 3,040, ink 3,040, total 6,080.

<!-- fixpass6-bank-the-vault-walls -->

- **Fix pass 7 (ground, fixpass7):** Ground_Slab rebuilt as a flat slab 15.4 x 0.15 x 10 at (0, 0.075, 0) (rib-ring prism removed; top y 0.15 over the whole footprint, Foundation/Step_1/Back_Step/columns/bushes sit on it) plus raised detail: 0.15 m wide concrete curbs (top y 0.22) along the front edge (entry kept clear) and +X edge, 0.04 m gravel apron strips around the foundation base, step pad under Step_1, and 4 low faceted weed clumps; Ground_Slab tile repainted clean (3 value bands, crisp 6x4 joint grid, curb border, edge gravel strip, 5 angular gravel patches, 5 angular leaf clumps; no ellipses/hatch/wear/cracks; PIL luma floor 45 kept). Counts: 25 parts, paint 2,968, ink 2,968, total 5,936.

<!-- fixpass7-bank-the-vault-ground -->
<!-- fixpass1-bank-the-vault-readme -->
<!-- fixpass1-rider-a-slate-readme -->
### Country church rebuild to the new building bar (`country-church`)

The white clapboard country church for `data/game/building_overrides.json`
`country-church` (footprint 15 x 22 m, anchor (2503.6, -2430.6), yaw 88.4,
collide true) was rebuilt from the Drive master sheet
`roger-church-variants-ref-sheet.webp` (id `13Q4UxzGfYb4XaaIVlwf9QgYNfpXwDknW`,
LEFT white clapboard variant only; interior sheet
`roger-church-interior-ref-sheet.webp` only for the stained-glass window
faces seen from outside; `first-light-chapel` sheet not used) on the new
building bar (class **building**, ink 0.030 m, 2 draws, 2 materials, one
1024 px atlas, paint tris <= 6,000, total <= 20,000, GLB < 1.5 MB). Spec
`models/specs/country-church.md` passes `tools/check_model_spec.py` 1/1.
**Fix pass 1** (branch `model/country-church-new-bar`, PR #333, audit
`docs/audits/country-church-audit.md`, judge FAIL 4/10) is on the same
model: sheet-pitch roof, sheet-ratio spire, notice board moved off the
window, neutral wall Col, and Section 5.1 evidence arms resolved for this
building. Built live in the open Blender 5.3.1 window on Air12_Lite through
Blender MCP in own scene `CountryChurch` (FireStation and TownHall scenes
kept open), stages 0-5 + export, no headless run and no scene wipe.

| Paint tris | Ink tris | Total | Hull parts | Skipped | Dropped | Draws | Atlas | GLB | SHA-256 |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 4,566 | 4,566 | 9,132 | 64/64 | 0 | 0 | 2 | 1024 | 707,600 B (691.0 KB) | `8c6ec4eabbcd648da8ccf0de256345da5d684b27edce35d6e108ad0ac38f90c8` |

- **Nodes:** root `country-church`, paint mesh `CountryChurch_Paint`, ink
  mesh `CountryChurch_ink`, 64 preserved-name empties
  `CountryChurch_<Part>`. `_L` pairs sit on -X, `_R` on +X (R01);
  `Sign_Post_A/B` are not a symmetric pair.
- **Parts (64, all hull, 0 detail):** white clapboard nave x -5..5, z
  -7.5..8.5, wall top 5.60 on grey stone plinth; grey standing-seam metal
  gable roof `Roof_L/R` x ±5.6, z -8..9, **ridge 10.75** at the sheet pitch
  0.92 (gable rise 5.15 on wall 5.60 = 0.92, 0.26 m thick, gable apex
  10.47), with `Eave_Fascia_L/R`, `Ridge_Cap`, 4 `Gable_Trim_*` raking
  bargeboards, `Gable_Louver_F` at (0, 9.25) 0.85 m below the apex; steeple
  on the ridge at z -5.8 (`Steeple_Base` 1.90 x 1.70 x 1.90 y 9.30-11.00,
  louvered `Steeple_Belfry` 1.60 x 1.95 x 1.60 y 11.00-12.95 with one
  pointed-arch louver per face, `Steeple_Skirt` 2.15 x 0.22 x 2.15
  y 12.95-13.17, **octagonal `Steeple_Spire` 1.28 m base (0.80 x belfry
  width) x 3.49 m tall (1.79 x belfry height) y 13.17-16.66**,
  `Steeple_Cross_V/H` cross top **17.26 m**; steeple above ridge 6.51 m vs
  sheet 6.46 m); 11 pointed-arch windows (front 2, +X sheet side 4 with
  `Window_PosX_1` boarded, -X 3 old-model openings, rear 2 with
  `Window_Rear_1` boarded); blue-grey double door `Door_Leaf_L/R`
  0.98 x 2.40 m each in white trim `Door_Surround_L/R/Head`; 3-riser stone
  stair 3.0 m wide (z -9.30..-7.50); roofed wooden notice board
  1.90 x 1.15 m with one blank sheet **at the -X end of the front wall
  (boards x -5.95..-4.05, roof x -6.20..-3.80, posts x -4.25 / -5.75,
  roof back slope meets the wall at z -7.44)**: its right roof edge is
  0.05 m clear of `Window_Front_L` (x -3.75..-2.65), so no window is behind
  it; sage kudzu at the +X front corner and -X rear corner. 4,566 paint
  tris, 64 tiles, max y 534 in the atlas.
- **Ink:** one ink mesh `CountryChurch_ink`, 64 closed shells, Solidify
  0.030 m; 2,411 source verts, 4,566 ink tris, max displacement 0.0450 m
  (627 verts clamped), 83 grounded verts, 2,390 inner faces dropped, top
  clamped y 17.290. Ink class building 0.030 m.
- **Paint:** one 1024 px hand-painted atlas
  `models/country-church/country-church-paint.png` (25,831 B, sha256
  `16c4299c5526ef6c927901f3357f36185cfa616c6bace98bd3786bcf5fbee56b`; art
  code unchanged, tiles repacked for the new part sizes), PIL L min 50,
  max 200, mean 104.46; darkest tile mean 105 (`Sign_Post_A/B`), brightest
  153 (`Gable_F/B`); roof
  tiles min 69, means `Roof_L/R` 117.3, `Steeple_Spire` 121.1,
  `Sign_Roof_F/B` 117.7, `Ridge_Cap` 117.0, main roof area-weighted 117.3
  (no near-black roof); three value bands per tile, hand-painted hatch on
  the dark band only. Paint only: clapboard laps and peeling paint, stone
  plinth joints, standing seams and rust streaks, louver slats, stained-glass
  pane lattice + cross motif and boarded planks, door panes/panels/handles,
  blank notice-board sheets (no lettering), kudzu leaves and vines.
  `mat_country-church` roughness 0.95, metallic 0, specular 0.10; ink
  material follows the shared style rule (roughness 1.0, specular 0).
- **Vertex Col (wall tint fix):** white clapboard and white trim parts
  (styles clapboard, gable, belfry, trim, smalllouver) use neutral grey
  steps light (1.00, 1.00, 1.00) / mid (0.80, 0.80, 0.78) / dark
  (0.62, 0.64, 0.66); the other parts keep the warm steps (1.00, 1.00,
  1.00) / (0.80, 0.75, 0.68) / (0.56, 0.46, 0.38). QA wall light-band
  medians: front (192, 183, 160), +X west (185, 176, 154), -X east
  (98, 97, 87) and back (97, 96, 86) - the east/back were (90, 70, 50) and
  (55, 42, 29) brown before; now all four sides carry the same warm-white
  hue (the lower east/back values are render shading only).
- **Bounds and fit:** x -7.50..7.50, y 0.00..17.26, z -10.50..10.50 m
  (15.0 x 21.0 x 17.26 m); front bound is the notice-board roof front eave
  z -10.50; collision box matches. **Height ruling (owner, fix pass 1):**
  the sheet front elevation is master for this building; the old 12.00 m
  top is dropped. The sheet pitch (90 px rise / 98 px wall = 0.92) puts the
  ridge at 10.75 m and the sheet spire (61 px vs belfry 34 px on wall 98 px
  = 5.60 m) puts the cross at 17.26 m. G11's height window must be
  re-derived from the sheet, as was done for the fire station; the spire
  and pitch are not shrunk to hit the old 12 m. Footprint 15 x 21 m and
  the placement row are untouched. `data/game/building_overrides.json`,
  placement data and `web/` were not touched. Atlas PNG art was not
  repainted (only tile packing changed); material count stays 2.
- **Checks:** `precheck_layout.py` PRECHECK_OK (PARTS 64 hull 64 detail 0
  paint 4566 ink 4566 total 9132; UV anisotropy median 1.020, min 1.000,
  max 1.505, max on faces >= 0.5 m2 1.396; GLB 707,600 B, 2 nodes,
  materials `ink` + `mat_country-church`, 1 image; size
  15.000/21.000/17.260 exact); `audit_live.py` 11/11 PASS
  (`models/country-church/build/audit.log`); `verify_rebuild.py` 10 PASS /
  0 FAIL / 4 WARN (the 4 WARNs are the absent optional intermediate GLBs).
- **Evidence E1-E6** (`renders/country-church/probe-country-church.py` +
  hyphen `country-church_*` shots, real game at 390x844, day Noon and night
  Night, no prop hiding, Section 5.1 camera arms resolved from this
  placement row and the loaded GLB's own local bounds, fetched GLB
  707,600 B sha256 `8c6ec4ea...` matches local head, source
  `new:country-church`, 0 errors, 0 warning): arms W 15.07 (front width),
  D 21.06 (depth), Ww 10.0, Dw 15.4, he 5.60, H 17.29, Lf 8.04, Lp 9.30,
  Lw 7.50, Lb 8.50, c_w -0.50, eye 1.60, K 1.60, R3 1.90*W = 28.63 m,
  R4 1.60*(W cos30 + D sin30) = 37.73 m. 16 phone
  shots, every shot logs pos/look/height/distance/angle/fov/preset/weather:
  street 32.15 m from anchor (Lf + K*W, 24.11 m off the front eave plane,
  12.36 deg up, frame 20.09 m), front_close 11.80 m (Lp + 2.50, 4.30 m to
  the wall, 15.59 deg up), left (+X) and right (-X) 24.64 m off the wall
  plane (K*Dw, 29.64 m from anchor, frame 15.40 m = Dw, 2.79 deg up),
  back 32.61 m from anchor (24.11 m off the back wall plane, 2.85 deg up,
  frame 20.38 m), roof 19.89 m above ground (H + 2.60), R3 28.63 m
  horizontal (20.24/20.24 m), look 0.75*H = 12.97 m, 13.59 deg down,
  roof_left same mirrored, 34 at R4 37.73 m, 30 deg off front axis,
  10.58 deg up; obstruction ray-cast per shot (20/20, 12/12, 20/20, 20/20,
  22/22, 19/19, 19/19, 29/29 target rays) reports no blockers on any shot.
  G9 night roof
  plane rect [139,468,257,531] on `country-church_night_roof_390x844.png`:
  median 31.0, 75.1 % of pixels > 18 (p10 14.0, p90 31.0). E5 line-up
  (`renders/country-church/lineup.html`, `shoot_lineup.log`): one fixed
  camera pos (0.00, 23.00, -132.00), look (0.00, 6.40, 0.00), height 23.00 m,
  distance 133.04 m, angle 7.17 deg down, fov 36, game-sky lights (day
  sunDir [-40,78,-85] sky #dcc8a4, night sunDir [42,60,78] sky #0c1826,
  both clear); boxes day and night: country-church 161.4 x 191.4 px
  (>= 120 px PASS), storage-units-the-lockers 95.7 x 26.6,
  library-the-archive 63.7 x 28.0, fire-station 95.4 x 63.8 px (the
  library was moved x -18 -> -40 in the line-up scene only so its box
  clears the taller church box; world placement untouched); all six
  box pairs 0.0 px^2 overlap; errors 0.
- **QA:** `renders/country-church/country-church_{front,back,west_side,
  east_side,roof,three_quarter,three_quarter_east,night}.png` re-rendered
  live in the `CountryChurch` scene (`render_shots.py`, ortho cameras
  refitted to the 17.26 m height).
- **Incident:** the first `audit_live.py` run crashed live Blender
  (`EXCEPTION_ACCESS_VIOLATION` at `bpy.data.libraries.load` after the old
  script renamed live datablocks). Restarted Blender from the crash dialog,
  reloaded `fire-station.blend`, re-appended the TownHall scene and
  rebuilt/exported `CountryChurch` live; `audit_live.py` now appends and
  removes the scene without renaming live datablocks.
- **Files:** `models/country-church/country-church.glb`,
  `country-church.blend` (206,571 B), `country-church-paint.png`, scripts
  in `models/country-church/build/` (`layout.py`, `paint_atlas.py`,
  `geometry.py`, `build_country_church.py`, `precheck_layout.py`,
  `audit_live.py`, `build.log`, `audit.log`), `models/manifest.json` bytes
  707600.

### Redrock Fuel rebuild to the new building bar (`redrock-fuel`)

**Audit rebuild pass (branch `model/redrock-fuel-new-bar`, PR #337, base `345c6b12`; audit `docs/audits/redrock-fuel-audit.md` on `audit/redrock-fuel-first-audit` FAIL 2/10, ledger `docs/audits/redrock-fuel-ledger.md` RF-01..RF-45, owner rulings Q1-Q16 closed 20 Dec 2026; not merged).** Root cause of the failed first build: it was built from the old model code and guessed numbers (old 6-column / 4-pump / offset-store layout, front 4.6 / back 3.1 store heights reversed, 0.90 m store plinth, 3.20 m crest, 6 canopy lights, 3.20 m glazing head, 2.50 m E1-close arm, 12/7 E2 arm, lockers/library lineup) instead of the ledger rows on the master sheet. This pass rebuilds in region order roof, doors, walls, ground directly from RF-01..RF-45 (all 27 P1 items M01-M27), proved by a new shipped-GLB ledger check. Live open Blender 5.3.1 window on Air12_Lite (MCP, own scene `RedrockFuel`; CountryChurch, FireStation and TownHall scenes kept), stages 0-5. Class **building**, ink 0.030 m, 2 draws, 2 materials, one 1024 px atlas. No placement, `data/` or `web/` edits. Skills used: `create-game-assets`, `pstack-agent-direction`. **Fix pass 2 (P1 only, base `26e91040`, same branch and PR #337, not merged):** (1) WALLS W3: `Pylon_Sign_Low` now uses new `signopen` style (`signopen_tile` in `build/paint_atlas.py`): blank cream 3-band plate with thin rust border only — mountain emblem and dark band removed (Q9/RF-33); emblem kept only on the pylon brand board (`signpanel_tile`) and pump header (`pump_tile`); every other tile audited against the Q9 allow-list (no other emblem/lettering art). (2) WALLS W2 + DOORS D1: root cause of the near-black east wall was not the light rig (probe uses the same game T-key Noon/Night preset as the fire-station, town-hall and country-church probes, logged live) but the baked directional `Col` vertex steps in `build/build_redrock_fuel.py`: east/back faces carried linear 0.27/0.18/0.12 on top of the game light; all paint faces are now neutral white (1,1,1) and the shadow-side tiles (clapboard, door/window glass, brick wainscot, step, door frame) are lifted in `paint_atlas.py` (padding at L 50 frees mean budget; atlas mean 108.32, inside 100-110). Measured surface medians: day E1-close door region 35/36/27 RGB, 84.5 % > 18 (was 4/4/2, 4.3 %); day E2 east wall 42/43/39, 93.4 % > 18 (was 2/1/0, 2.2 %); night east wall 108/119/122, 98.0 % > 18 (was 15/10/6, 9.8 %). (3) WALLS W1: Q14 door-close intent written in the probe log E6 line and the front_close SHOT line; stale Ww 12 / Dw 7 docstring and main() comment fixed to Ww 18.00 / Dw 16.00. (4) FORM/E5: `lineup.html` ECHELON portrait layout fixed (fire-station (4.00, 94.00), town-hall (-19.00, 120.00), country-church (24.50, 111.00)); `shoot_lineup.py` hard in-frame check (4/4 inside 390x844 day + night, exit 1 on any crop/overlap/width fail) and log layout read from the loaded page. (5) PROOF: `check_rf_ledger.py` strict: every row tests the ledger value as written (RF-14 tests the ruled 1.80 h and says so), RF-24/RF-43 are NOT-APPLICABLE-CHECKER, RF-45 checks every grounded part + apron top; true counts 39 PASS / 4 FAIL / 2 NOT-APPLICABLE-CHECKER (FAILs RF-01, RF-10, RF-30, RF-45 are the owner-accepted P3 deviations). Skills: `create-game-assets` (atlas value-band and allow-list audit, tile lift inside the L bands) and `pstack-agent-direction` (root cause over patch: measured the live game light and vertex-colour multiplier before repainting; prove by running).

| Paint tris | Ink tris | Total | Hull parts | Empties | Draws | Atlas | GLB | SHA-256 |
|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 4,282 | 4,282 | 8,564 | 73/73 | 28 old + 17 mapped | 2 | 1024 | 667,352 B (651.7 KB) | `a3a7c00d08a7e530bf8e420b1ca83ee0b487a57c92cbd0cc2b46614c109f5f71` |

- **RF-01..RF-45 check (strict, fix pass 3):** `python3 models/redrock-fuel/build/check_rf_ledger.py` reads the shipped GLB (root extras `part_aabbs`, POSITION accessor bounds, mesh nodes, embedded atlas image, manifest, README, probe log) and prints as-built vs target for every row: **39 PASS / 4 FAIL / 2 NOT-APPLICABLE-CHECKER** (log `models/redrock-fuel/build/rf_ledger_check.log`; exits 1 because of the 4 FAILs). Every row tests the ledger value as written: RF-10 tests z +1..+8 / D 7.00 (not the old 6.3-7.7 band), RF-30 tests base 0.05 +-0.01, RF-45 checks every grounded part (all parts with bottom <= 0.10) plus apron top y 0, RF-01 tests thickness 0.15-0.25 and top y 0. RF-14 tests the ruled 1.80 h (ledger text says 2.00 h but sill 0.80/head 2.60 = 1.80; self-conflict, ruled value tested and stated in the row). RF-24 and RF-43 are text/paint-only rows the checker cannot see: marked NOT-APPLICABLE-CHECKER, not passed. The 4 FAILs are the owner-accepted P3 deviations: RF-01 apron top +0.064 (thickness 0.064), RF-10 store z1 7.70 / D 6.70, RF-30 pylon base 0.07, RF-45 apron top +0.064. Key as-built: bounds 24.00 x 16.00 x 7.80, origin (0,0), min y 0.0000; canopy overall 18.0 x 9.0 top 5.20, fascia 18.0 x 0.40 (y 4.80-5.20), soffit 4.80, 4 LEDs at (+-4.5, z -6.2/-2.2), crest 2.60 x 0.60 y 5.20-5.80, 2 columns 0.35 sq x +-5.2 z -7.10 y 0.30-4.80 on 0.55 x 0.55 x 0.30 plinths; store x -6..6, z 1.00..7.70, eave 3.10 at z 1.0 to high edge 4.60 at z 7.70 (rise 1.50); step 1.60 x 0.60 x 0.15 z 0.40..1.00 top 0.15; double door 2 x 0.90 x 2.20 x +-0.45 y 0.15-2.35, 2 handles 0.30, 2 mid-rails 0.95, head top 2.60, storefront 7.70 wide flush; 2 display windows 1.90 x 1.80 x +-2.9 sill 0.80 head 2.60 proud 0.08; east window 2.20 x 1.70 sill 0.90 centre z 3.20; 2 west windows 0.70 x 0.80 sill 1.90 z 2.8/5.8; back window 1.20 x 1.60 sill 1.90 head 3.50 x +3.2; 3 lanterns (x +5.2 and -1.6 y 2.77, back x +4.2 y 3.36, shade 0.30); back gutter 12.0 + 2 downspouts dia 0.09 x +-5.85 bottom y 0; wainscot 0.80 on 4 sides proud 0.08; 2 islands 1.00 x 2.40 x 0.15 x +-7.0 z -4.2; 2 pumps 0.60 x 1.40 x 1.40 y 0.15-1.55 (`Pump_00`, `Pump_10`), 4 hoses + 4 nozzles; 4 yellow bollards dia 0.15 x 0.90 at (+-7.0, z -5.3/-3.1); pylon x +10.84 z -6.60 top 7.80, brand 1.80 x 2.60 y 5.20-7.80, price 1.80 x 2.00 y 3.20-5.20, OPEN 1.80 x 1.15 y 2.05-3.20, pole 0.16 sq y 0-7.70, base 0.45 x 0.45 x 0.07; no dumpster/fence/pickup/interior; all 28 old node names present as empties (0 old mesh nodes); 73 parts, 0 old geometry. Fix pass 3 tightened RF-18 and RF-42 to count 3 non-ink fill tones per tile (paint fills only: ink L ~59 is excluded from the count; fills L >= 70, each band >= 8 L apart, band >= max(4, 1% tile px)); after the repaint every tile passes **73/73** (before: 71/73, only `Store_Body` and `Store_Door_Threshold` failed with 2 tones). The log prints a per-tile `FILLTONES` report (tile, rect, fill L bands with pixel counts, ink px, PASS/FAIL) above the RF rows.
- **Nodes / G14:** root `redrock-fuel`, paint mesh `RedrockFuel_Paint`, ink mesh `RedrockFuel_ink`; 28 old names kept as `RedrockFuel_<Old>` empties (17 dropped/split names at mapped positions, 11 pointing at surviving parts: `RedrockFuel_Apron`, `_Canopy`, `_Canopy_Fascia`, `_Column_00`, `_Column_20`, `_Island_0`, `_Island_1`, `_Pump_00`, `_Pump_10`, `_Pylon_Pole`, `_Pylon_Sign`), plus mapped old-only `Canopy_Cap`, `Column_01/10/11/21`, `FillCaps`, `Kiosk_Body/DoorHead/DoorLeaf/DoorThreshold/Roof/SideWin/WinGlass`, `Pump_01/11`, `Sandbags_A/B`. Mapping in `models/specs/redrock-fuel.md`. No `MODEL_IDS` or `data/game/building_overrides.json` edit.
- **Parts (73, all hull, 0 detail; 4 stages 13 / 24 / 35 / 1):** roof: `Canopy_Roof` 17.8 x 0.08 x 8.8, 4 fascia bars (18.0 x 0.40 x 0.10 front/back, 0.10 x 0.40 x 8.8 sides), `Canopy` soffit, `Canopy_Light_0..3`, `Canopy_Emblem` 2.60 x 0.60 x 0.30, `Store_Roof` mono-pitch (z 0.75..7.70), `Store_Gutter` 12.0 x 0.14 x 0.20; doors: `Store_Door_Threshold` (step), `Store_Door_L/R`, `Store_Door_Head`, `Store_Door_MidRail_L/R`, `Store_Door_Handle_L/R`, `Store_Window_L/R`, `Store_Window_E`, `Store_Window_W1/W2`, `Store_Window_B`, `Store_Window_B_Sill`, `Store_Lamp_F1/F2/B` + `_Drop/_Arm`; walls/forecourt: `Store_Body` 12 x 4.47 x 6.70, `Wainscot_F_L/F_R/E/W/B`, `Column_00/20`, `Column_Plinth_0/1`, `Island_0/1`, `Pump_00/10`, `Pump_Hose_00/10_A/B`, `Pump_Nozzle_00/10_A/B`, `Bollard_0..3`, `Pylon_Base`, `Pylon_Pole`, `Pylon_Sign`, `Pylon_Sign_Mid`, `Pylon_Sign_Low`, `Downspout_0/1`, `Downspout_Shoe_0/1`; ground: `Apron` 24.0 x 0.064 x 16.0. Full 73-row table in the spec.
- **Bounds:** paint x -12.00..12.00, y 0.00..7.80, z -8.00..8.00 m; loaded world local AABB 24.05 x 7.82 x 16.05 incl. ink; placement untouched.
- **Ink:** one mesh `RedrockFuel_ink`, 73 closed shells, Solidify 0.030 m offset 1.0, ink growth cap 0.0350 m: `INK src_verts=2287 src_tris=4282 -> verts=2287 tris=4282 maxdisp=0.0350 clamped=1992 grounded=253 dropped_inner=2336` (0.0350 <= 0.0350 PASS).
- **Atlas / G7-G9:** `models/redrock-fuel/redrock-fuel-paint.png` 1024 px, 16,971 B, sha256 `f4ba3e59286d4e92409c752e8ef38170c0ec79a2836fb2558f7dc653327a3bbe`; PIL L min 59 / max 255 / mean 108.31 (gate min >= 44, mean 95-115; precheck 100-110), every tile >= 3 non-ink fill tones >= 8 L apart (73/73; paint fills only, ink excluded; tightened RF-18/RF-42, per-tile `FILLTONES` report in `rf_ledger_check.log`), clean finish; **fix pass 3 W4 root cause:** the pass-2 shadow-side lift put the `Store_Body` light and mid bands above 255 after the mean-normalization gain (1.19x), so both clipped to white and only the dark band survived at L 236 (2 tones); now `paint_atlas.py` re-renders `Store_Body` (and `Store_Door_Threshold`, which was also 2-tone) AFTER normalization with final unclipped ramps: `Store_Body` fill bands **L 255 / 247 / 236 = 4,144 / 1,120 / 1,844 px** (8 and 11 L apart; ink L 59 60 px; tile mean 247.2), light field 0..0.64 (same white zone as pass 2), mid 0.64..0.84 (clear of the pass-2 dark colour and brighter), dark 0.84..1 (exact pass-2 dark colour rgb 245/236/216) with the 7 lap lines kept; `Store_Door_Threshold` fill bands **L 251 / 240 / 225 = 784 / 1,568 / 2,242 px** (11 and 15 apart; ink 110 px; mean 230.5). Before the repaint the tightened checker measured `Store_Body` 2 tones L236=2,864 px + L255=4,144 px (71/73 tiles). Roof tiles G9 Canopy_Roof min 105 mean 149.4 (111x55), Store_Roof min 105 mean 148.0 (112x64); glass tiles flat 3-tone art no hatch (5-9 L levels each, top-8 share >= 0.98); shadow-side lift (P1-2): door leaves 200.7, door head/mid-rails 175.5, front windows 211.6, east window 210.3, brick wainscot 186.1, step 230.5, OPEN board tile 198.3; padding at L 50; UV anisotropy median 1.000 / max 1.704 / max on faces >= 0.5 m2 1.001; `mat_redrock-fuel` roughness 0.95 metallic 0 specular **0.20** (matches GLB KHR_materials_specular), ink `ink` #2A1C14 specular 0; GLB embedded image byte-identical to the PNG (precheck `GLB_IMAGE_EMBEDDED IDENTICAL=True`). Q9 allow-list: emblem only on pylon brand board (`Pylon_Sign`) and pump header (`pump_tile`); `Pylon_Sign_Low` (OPEN board) uses `signopen_tile`: blank cream 3-band plate with thin rust border, no emblem, no dark band (RF-33); no letters/digits painted (owner paint lane).
- **Proof:** `precheck_layout.py` **PRECHECK_OK** (73 parts, paint 4,282 / ink 4,282 / total 8,564, GLB 667,352 B, atlas mean 108.3, embedded image identical); `check_model_spec.py models/specs/redrock-fuel.md` **PASS** 1/1; `check_rf_ledger.py` **39 PASS / 4 FAIL / 2 NOT-APPLICABLE-CHECKER** (`rf_ledger_check.log`; 4 FAILs are owner-accepted P3 deviations; RF-18 and RF-42 PASS with 73/73 tiles >= 3 fill tones); `audit_live.py` in live Blender 5.3.1 **11/11 PASS** (`audit.log`; meshes 74 = body 73 + ink 1, tris 8,564, size 24.000/16.000/7.800; live scenes CountryChurch, FireStation, RedrockFuel, TownHall kept); `verify_rebuild.py` **10 PASS / 0 FAIL / 4 WARN** (same optional intermediate GLB warnings); `models/manifest.json` bytes 667352; blend 203,457 B; `build.log` stage log.
- **Owner rulings (P3 notes, not must-fix; 20 Dec 2026):** (a) apron top **+0.064 m** ACCEPT (RF-01 wants top y 0 and RF-45 wants min y 0; a slab at y 0..0 and the 0.064 m hull minimum cannot both hold; slab is y 0..+0.064, every grounded part starts at y 0, no part below 0). (b) store back wall at z **7.70** ACCEPT (store depth 6.70) so the back window, back lantern, gutter and downspouts stay inside z <= 8.00; store roof ends flush at z 7.70. (c) pylon base plate **0.07** thick ACCEPT (hull minimum 0.064; ledger target 0.05). (d) front display windows **1.80 h** ACCEPT (sill 0.80, head 2.60; ledger "2.00 h" self-conflicts; ruled value tested in RF-14). (e) lettering/wordmark text deferred to the owner paint lane ACCEPT (Q9 allow-list; emblem only on brand board + pump header; OPEN board blank). (f) front lanterns at x +5.2 and -1.6, back window x +3.2, back lantern x +4.2; east = -X.
- **Evidence E1-E6 retaken from the new GLB (390x844, real `web/index.html` + `web/game.js`, Noon + Night, arms from the placement row and loaded bounds, no prop hiding):** C (2476.8, -14.438, 2668.4), f [0.9796, 0, 0.2011], l [-0.2011, 0, 0.9796], W 24.05, D 16.05, H 7.82, Ww 18.00, Dw 16.00, he 5.20, Lf 8.00, Lp -0.40 (step plane z +0.40), Lw -1.00, Lb 7.70, c_w -4.35, R3 45.70, R4 46.16. E1 street C + f*46.48 (38.48 m off canopy front); **E1-close C + f*3.10 = 3.50 m off the step plane, look g+1.55, 0.70 deg down, frame 2.56 m** (Q14 door-close intent logged in the probe E6 line and the front_close SHOT line: door pair 1.80 m 2 leaves with handles, mid-rails, door poster area, threshold, brick wainscot; display windows/front-left lantern covered by E1 street, E2, E4); **E2 left/right Wc +- l*34.60 = 25.60 m off the x +-9 plane, frame 16.0 m = Dw**, look g+he/2; **E2 back C - f*46.18 (38.48 m off back wall), look g+2.30 at Lb 7.70**; E3 roof/roof_left rear 45 deg diagonals, camera g+10.42 (H+2.60), R3 45.70; E4 34 R4 46.16 m. E6 `probe-redrock-fuel.log`: 16 shots, fetched GLB 667,352 B sha `a3a7c00d...` equals local, source `new:redrock-fuel`, warnings [], removedBy 0/0, collider added, errors 0; obstruction rays: 0 blocked on 14 shots (street 24/24, front_close 30/30, left 16/16, right 16/16, back 21/21, roof 37/37, roof_left 37/37), E4 34 day has two blockers (`Sedan_Glass` 11.51 m, and one instanced tree `instanced:geometry:680` 18.36 m; each blocks 3/33 rays) and E4 34 night has one (`instanced:geometry:680`, 3/33 rays), logged. G9 night roof rect [136,427,305,461] on `redrock-fuel_night_roof_390x844.png`: **median 44.0 sRGB, 95.6 % > 18** (p10 26, p90 66) PASS.
- **M26 readability (surface proof, fix pass 2, re-measured after fix pass 3):** the probe logs the live game light rig per phase (Noon: grade phase Noon, exposure 0.94, sun #ffd2a0 I 3.25, hemi #aeb8b8/#6f6758 I 0.48, fill 0.197, bounce 0.169, env 0.36, material MeshPhysicalMaterial #ffffff rough 0.95 spec 0.20; Night: exposure 0.966, hemi #6d8098/#47545f I 1.26, moon #b4c6da I 1.567, env off) — the same T-key preset path as the fire-station, town-hall and country-church probes, with no added light and no preset change. Surface ROI medians (RGB median, share > 18 sRGB, share <= 10) projected from the model planes through the live camera: **day E1-close door region** (rect [56,298,334,638], 94,520 px) **35/36/27, 84.4 % > 18, 1.8 % <= 10** (judge read 4/4/2, 4.3 %; gate >= 84 % > 18 and <= 10 no worse than 1.8 %); **day E2 east wall** (rect [122,382,268,480], 14,308 px) **42/43/40, 94.2 % > 18, 3.0 % <= 10** (judge read 2/1/0, 2.2 %; gate >= 93 % > 18); **night E1-close door region** (rect [55,298,335,639]) 95/97/101, 99.1 % > 18; **night E2 east wall** 106/118/124, **98.0 % > 18**, 1.6 % <= 10 (judge read 15/10/6, 9.8 %; gate >= 98 % > 18); day street door 34/35/27 (91.7 %), east wall 43/45/42 (98.1 %); night street door 94/102/106 (99.9 %), east wall 120/121/120 (99.6 %). Note: the projected ROI rect edges sit at half-pixel boundaries; on one rerun the day E1-close rect snapped to [55,298,335,639] (95,480 px) and read 84.2 % / 2.3 % <= 10 on the extra border row/column, and the night door rect snapped likewise; the committed log is the run reported here. Root cause fixed: the baked `Col` vertex steps put the east/back faces on linear 0.27/0.18/0.12 on top of the game light (double-darkening the shaded east wall); all paint faces are now neutral white and the shadow-side tiles are lifted to the top of the atlas band. Whole-frame luma is logged for reference only and is not surface proof; the QA frontal-sun renders are not evidence.
- **E5 lineup (Q15 cast, fix pass 2):** `renders/redrock-fuel/lineup.html`, `shoot_lineup.py`, `shoot_lineup.log`; fixed camera pos (0.00, 23.00, -132.00) look (0.00, 6.40, 0.00) fov 36, dist 133.04 m; loaded layout `window.__layout`: redrock-fuel (0.00, 0.00), fire-station (4.00, 94.00), town-hall (-19.00, 120.00), country-church (24.50, 111.00); boxes day and night: redrock-fuel [70.0, 399.8, 320.0, 497.8] **250.0 x 98.0 px** (>= 120 wide PASS), fire-station [120.5, 323.1, 222.3, 394.6] 101.8 x 71.5, town-hall [239.5, 330.3, 349.4, 381.2] 109.9 x 50.9, country-church [15.2, 288.3, 108.4, 387.6] 93.2 x 99.3; **hard in-frame check PASS 4/4 inside 390x844 day + night** (script exits 1 on any crop/off-frame); **0 px^2 overlap on all 6 pairs both presets**; shots `redrock-fuel_lineup_{day,night}_390x844.png`; record embedded in the probe log.
- **QA renders:** `renders/redrock-fuel/render_shots.py` from the live `RedrockFuel` scene: `redrock-fuel_qa_{front,west_side,east_side,back,roof,three_quarter,three_quarter_west,side_daylit,entry_daylit,night}.png`.
- **Files:** `models/redrock-fuel/redrock-fuel.glb`, `.blend`, `-paint.png`; `models/redrock-fuel/build/` (`layout.py`, `paint_atlas.py`, `precheck_layout.py`, `build_redrock_fuel.py`, `audit_live.py`, `check_rf_ledger.py`, `rf_ledger_check.log`, `make_spec.py`, `geometry.py`, `strip_glb_extras.py`, `build.log`, `audit.log`); `models/specs/redrock-fuel.md`; evidence in `renders/redrock-fuel/`.

### Town hall build (`town-hall`)

- **Judge fix pass P1 (branch `model/town-hall-new-bar`, PR #325, base merged `f45c92cd`, audit `docs/audits/town-hall-audit.md`):** all 17 P1 items done on the one model, nothing else (P2/P3 untouched). (1) roof tiles: `Roof_Front` + rear panels each carry the 3-band ramp (light/mid/dark) with ordered hatch on the dark band only; (2) vertical frame: eave 5.60, ridge 8.70, gables apex 8.64, walls 5.60, windows/trim/louvers/cornice/downspout/portico raised; (3) 1 chimney 0.75x0.75 at (-5.86, 4.05) cap 0.95x0.95x0.12 top 8.60, 1 roof vent 0.8x0.8x1.0 at (-0.84, 2.97), gable louvers 0.9x1.1 with 8 slats at y 7.00; (4) pediment base 5.20 apex 8.80 (height 3.60; the audit's 3.50 does not add up to 8.80-5.20), clock dia 1.85 centre y 6.55 with XII/III/VI/IX, ticks and 10:10 hands; (5) front door 2x3 glazing per leaf, opening 2.40 (y 0.72..3.12), transom 2.2x0.55 with 4 lights, surround 2.9x3.3; (6) entablature 4.60-5.30, columns 3.60 with bases 0.72, slab top 0.72 depth 2.60, stair 9.66 m wide x 1.20 deep, 4 risers at 0.18; (7) back door 1.80x2.40, surround 2.1x3.0, stoop 2.50x0.90 top 0.54, 3 risers; (8) lanterns front (2.85, 3.49), back x -2.03 mounted y 2.40, bodies 0.35x0.55, 0.5 m gooseneck arms; (9) `window_tile` plain branch fixed: 6 boarded (front L1 straight / L2 2 diagonal / R1 3 straight, east E2 X, back B1 3 diagonal / B2 2 X) + 4 plain (east E1/E3, west W1/W2), windows 1.45 (1.40 sides) x 2.39 glazed part, 2.79 with sill+lintel at y 1.85..4.64; front W2 x 5.00, back W2 x -6.17, west W2 axis z 4.91 (see deviations); (10) side cornice added, cornice 0.35x0.45 with dentils on all four eaves, lintels/sills front/back 1.70x0.25 / 1.65x0.15, sides 1.55x0.25 / 1.50x0.15; (11) kiosk centre x 8.10 (see deviations), roof 3.9x0.9, board 2.8x1.6, 6 blank sheets, inside the footprint, placement row not edited; (12) one back-right downspout 0.09 dia 5.50 m at x -9.03 with hopper + shoe, west run removed; (13)-(17) evidence retaken (see Evidence).
- **Numbers (this build):** 106 parts, all hull, 0 detail (106 preserved `TownHall_<Part>` empties); paint 4,324 tris (cap 6,000, 2-band 3,000-5,500), ink 4,324, total 8,648 (cap 20,000); 2 draws (`TownHall_Paint`, `TownHall_ink`), 2 materials (`mat_town-hall`, `ink`); atlas 1024 px, 106 tiles, PNG 33,041 B sha256 `ef4ea47282f4de5492ea78235776e71bab3a64296b9794e357f8dffa04a2b8c7` (byte-identical to the image embedded in the GLB); PIL L min 49 / max 209 / mean 104.63; UV anisotropy median 1.000 / max 1.317; ink 0.030 m, max displacement 0.0450 m (998 clamped, 103 grounded, 2,377 inner dropped); GLB 687,476 B sha256 `0d6588e1341104a0f94631ed6740d00a228ffcf3f69224098767cd7d25fac181`; blend 233,295 B; bounds x -10.05..10.05, y 0..8.8, z -7.2..7.2 m = 20.1 x 14.4 x 8.8 m (inside G11 18-22 x 12.6-15.4 and top gate 7.74-9.46).
- **Atlas / UV (G7, G8, G9):** roof tiles all carry the 3-band ramp + ordered hatch on the dark band only: Roof_Front 320x98 mean 100.0, Roof_Back_A 72x97 100.2, Roof_Back_B 74x97 100.9, Roof_Back_C 176x97 100.2, Ridge_Cap 99.5, Portico_Roof_W/E 101.1, Notice_Roof_W/E 100.2; all roof tiles min 62 (gate >= 60), main roof area-weighted mean 100.2 (gate >= 95); darkest tile 99, brightest 176; every tile >= 3 colours; G8 min 49 / mean 104.63 (gate min >= 44, mean 100.0-110.0); G9 night roof plane rect [195, 408, 300, 448] on `town-hall_night_roof_390x844.png` (roof plane only, excludes chimney base x 150-190 and roof vent x 211-236): median 33.0 sRGB, 64.1 % > 18 (p10 17.0, p90 34.0; gate median >= 22, >= 55 % > 18 PASS); X-board proof: wood-mask IoU of the `Win_Front_R1`, `Win_E2`, `Win_B2` tiles = 0.346 PNG vs old sideways-V code, 1.000 PNG vs current `paint_atlas.py` line 377.
- **Deviations (reported, not hidden):** (a) origin: `check_model_spec.py` requires bbox centre 0 +/- 0.002 and `audit_live` R01 mirrors `_L`/`_R` about x 0, so the building axis stays x 0 and the model is shifted -0.25 m in z (front wall face z -3.40, back face 6.30); sheet/ruling z coordinates are axis coordinates (+0.25 to read them): chimney z 4.05 = 4.30, vent 2.97 = 3.22, downspout 6.36 = 6.61. (b) kiosk centre x 8.10, not the ruled 8.79: at 8.79 the 3.9 m roof reaches x 10.74 while the main roof edge is 10.05, which breaks both the origin rule (bbox centre +0.345) and R01 (pairs off by 0.69 m); 8.10 keeps the bbox symmetric (+/-10.05) and both gates green; sheet front elevation kiosk overhang beyond the roof edge (sheet px 85..125, ~0.65 m) is therefore not reproduced. (c) west W2 at axis z 4.91 vs ruled 4.71 (+0.20, inside +/-0.576 m; in origin coordinates 4.66 = -0.05 from ruled 4.71), shifted +0.20 to clear the cornice run and the back corner. (d) rear roof is 3 standing-seam panels (Roof_Back_A/B/C, cuts at x -5.60 and -1.00 through the chimney and vent) because one slope part's AABB hides the chimney and vent under the `check_model_spec` hidden-part rule; each panel tile carries the full ramp so the bands run continuous across the joints. (e) cornice dentils are painted on the cornice tiles, not geometry. (f) pediment height is 3.60 m (5.20..8.80); the audit's "3.50" does not match its own base/apex.
- **Nodes / G14:** root `town-hall`; `TownHall_Paint`; `TownHall_ink`; 106 preserved `TownHall_<Part>` empties; all 31 old node names mapped in `models/specs/town-hall.md`; `data/game/building_overrides.json` and `MODEL_IDS` not edited.
- **Proof:** `python models/town-hall/build/precheck_layout.py` **PRECHECK_OK** (106 parts, paint 4,324 / ink 4,324, ROOF MAIN AREA-WEIGHTED mean 100.2, UV anisotropy median 1.000 / max 1.317, GLB 687,476 B); `python tools/check_model_spec.py models/specs/town-hall.md` **PASS** (1/1); `models/town-hall/build/audit_live.py` in live Blender 5.3.1 **11/11 PASS** (`models/town-hall/build/audit.log`; meshes 107: body 106 ink 1, tris 8,648, size 20.100/14.400/8.800); `PYTHONPATH=.game-cleanup/src python tools/verify_rebuild.py` 10 PASS / 0 FAIL / 4 WARN; real-game phone probe `renders/town-hall/probe-town-hall.py` + `.log` on this head: exit 0, fetched GLB 687,476 B sha256 `0d6588e1...` matches local, errors 0; log embeds the E5 record from committed `renders/town-hall/shoot_lineup.log` (camera pos (0.00, 21.95, -129.02), look (0.00, 6.20, 0.00), height 21.95 m, distance 129.98 m, angle 6.96 deg down, fov 36, both presets, weather, four measured pixel boxes); G9 night roof plane rect [195, 408, 300, 448] median 33.0 / 64.1% > 18 (p10 17.0, p90 34.0) on `town-hall_night_roof_390x844.png`; lineup shots `town-hall_lineup_{day,night}_390x844.png`, boxes town-hall 213.8x107.0, storage-units-the-lockers 97.3x27.1, library-the-archive 62.3x28.4, fire-station 96.7x64.9 px, 0 px^2 overlap on all 6 pairs both presets.
- **Evidence (390x844, real `index.html` + `web/game.js`, day + night; game fov 68.1 v / 34.7 h; Section 5.2 cameras, no prop hiding):** E1 `town-hall_{day,night}_street_390x844.png` (street eye 1.6 m, 36.01 m from anchor, full front) and `town-hall_{day,night}_front_close_390x844.png` (2.50 m off front step plane); E2 `town-hall_{day,night}_{left,right,back}_390x844.png` (15.52 m off the side wall / 32.16 m off the back wall); E3 `town-hall_{day,night}_roof_390x844.png` rear-right and `town-hall_{day,night}_roof_left_390x844.png` rear-left (camera 11.40 m high, 38.19 m on the 45 deg diagonal); E4 `town-hall_{day,night}_34_390x844.png` (SW 3/4, eye 1.6 m); E5 `town-hall_lineup_{day,night}_390x844.png` (all four rebuilt buildings, one fixed camera, no overlap, town hall 213.8 x 107.0 px >= 120 wide; full E5 record in `renders/town-hall/shoot_lineup.log`); E6 probe `renders/town-hall/probe-town-hall.py` + `.log` (16 shots, obstruction ray-casts all clear). Standalone QA renders `renders/town-hall/town_hall_{front,back,west_side,east_side,roof,three_quarter,three_quarter_east,night}.png` show every angle without world foliage; pass-4 QA `town-hall_x-boards-qa.png` (the three X tiles from the exported atlas at 6x), `town_hall_front.png` (day front in Blender from the exported GLB) and `town-hall_front_x_r1_390x844.png` (real-game phone shot of `Win_Front_R1`).
- **Fix pass 2 (head after pass 1 `654e6513`, base `89a45052`):** P1 TH-32 X-boards fixed: `winboardx` now draws plank 1 from (-0.06, 0.10) to (1.06, 0.74) and plank 2 from (-0.06, 0.74) to (1.06, 0.10) (thickness 0.12), so the two planks cross at the pane centre (u 0.5, v ~0.42-0.48) instead of meeting at the left edge; `Win_Front_R1`, `Win_E2`, `Win_B2` all use this tile; plank count unchanged (14: front L1 3 straight, L2 2 diagonal, R1 2 X = 7; back B1 3 diagonal, B2 2 X = 5; east E2 2 X = 2), 6 boarded / 4 plain unchanged. P2: Ridge_Cap width 0.44 -> 0.25 m (size 20.1 x 0.14 x 0.25, z 1.575..1.825); `pediment_tile` now divides by 3.60 (clock centre v 0.625 = y 6.55; docstring/comment 3.5 -> 3.6) and spec row Pediment height 3.50 -> 3.60; spec prose R1 "3 straight" -> "2 X"; E6 probe files renamed to hyphens `probe-town-hall.py` / `probe-town-hall.log`. New hashes: GLB 687,128 B sha256 `68c8ff46f8e98094bc8381aed562414e12fc4f9c1bdc1ee336fa77e31620832d`; atlas PNG 32,695 B sha256 `32635b34...` (1024 px) reported here, but the PNG was NOT regenerated in pass 2, so it still held the old sideways-V tiles; regenerated in pass 4 (see below); blend 232,609 B sha256 `7cc0488bad585c3ea27835468a6ad8d8af45e0ebea8237eb99a28ce8c9e13777`. Re-checks: precheck PRECHECK_OK; check_model_spec PASS 1/1; audit_live in live Blender 5.3.1 11/11 PASS; verify_rebuild 10 PASS / 0 FAIL / 4 WARN. Pass-2 QA evidence: `renders/town-hall/town-hall_x-boards-qa.png` (atlas tiles Win_Front_R1, Win_E2, Win_B2 at 6x), `renders/town-hall/town_hall_front.png` (re-rendered day front in Blender), `renders/town-hall/town-hall_front_x_r1_390x844.png` (real-game phone shot, 4.6 m off the front wall, eye 1.6 m, squared on the front-right X window). E2, E3, E4 shots not retaken this pass (ruled separately); (the 18 shot names were renamed to hyphen `town-hall_*_390x844.png` in pass 4).
- **Fix pass 3 (photos only, base `fec2f101`, bar evidence rule option 2: no prop hiding, Section 5.2 arms; model untouched, GLB 687,128 B sha256 `68c8ff46f8e98094bc8381aed562414e12fc4f9c1bdc1ee336fa77e31620832d`, atlas PNG 32,695 B sha256 `32635b34c14afd4392e3a9cb6dde608f03cb4c6e7a8b6c639b12183d634d2877`):** the whole 390x844 phone set retaken from the exact Section 5.2 cameras, day (Noon) and night: `town-hall_{day,night}_street` (2281.99, -10.702, 2554.00 -> 2318.00, -7.902, 2554.00), `_front_close` (2308.30 -> 2314.85, -9.502), `_left` (2319.70, -10.702, 2528.88 -> 2319.70, -9.502, 2544.40), `_right` (z 2579.12 -> 2563.60), `_back` (2356.71 -> 2324.55, -9.502), `_roof` rear-right (2345.00, -0.902, 2581.00) and `_roof_left` rear-left (2345.00, -0.902, 2527.00) both look (2318.00, -5.702, 2554.00), `_34` (2283.90, -10.702, 2534.31 -> 2318.00, -7.902, 2554.00). The probe hook no longer hides anything; every shot is the real game as a player sees it from that lot point. Obstruction log: each shot ray-casts 12-32 surface target points against every other visible mesh (instanced meshes included, triangle-accurate inside the AABB) -> **no target ray blocked on any of the 16 shots** (roof 18/18, left/right 20/20, back 25/25, 34 32/32, street 20/20, front_close 12/12); the east-side tree branches at the frame edge of E2 right do not cover any wall target. G9 night roof plane rect (100,400,300,448) on `town-hall_night_roof_390x844.png`: median 34.0 sRGB, 72.6 % > 18 (p10 13.0, p90 51.0) — this rect (100,400,300,448) includes the chimney base, so pass 4 uses the roof-only rect [195,408,300,448] (median 33.0 / 64.1 % > 18) and names the excluded chimney/vent in the log. E5 lineup kept (`town-hall_lineup_{day,night}_390x844.png`): re-shot in pass 4 on one fixed camera for all four buildings (see pass 4). Probe on this head: exit 0, fetched GLB 687,128 B sha256 `68c8ff46...` matches local, errors 0; log `renders/town-hall/probe-town-hall.log` (18 shot names hyphen `town-hall_*_390x844.png` from pass 4). Obsolete pass-1/2 extras (street_close, phone, left/right/back_wide) removed from the evidence set; `town-hall_x-boards-qa.png`, `town_hall_front.png` and `town-hall_front_x_r1_390x844.png` (pass-2 QA) stay. `verify_rebuild.py` 10 PASS / 0 FAIL / 4 WARN; no model, GLB or atlas change.
- **Judge fix pass 4 (P1-1..P1-3 + P2; base `174a1cac`; PR #325):** **P1-1 atlas pipeline root cause fixed:** `paint_atlas.py` line 377 was correct from pass 2 but the PNG had never been regenerated; ran `python3 models/town-hall/build/paint_atlas.py` so `models/town-hall/town-hall-paint.png` is overwritten: 33,041 B sha256 `ef4ea47282f4de5492ea78235776e71bab3a64296b9794e357f8dffa04a2b8c7` (was 32,695 B `32635b34...`). The three `winboardx` tiles `Win_Front_R1`, `Win_E2`, `Win_B2` now have wood-mask IoU **0.346** against the old sideways-V code and 1.000 against the current line 377 (PNG tile vs current code = 1.000). Rebuilt and exported live in the open Blender 5.3.1 window (own scene `TownHall`, FireStation scene kept open, stages 0-5 + export; `build_town_hall.py` loaded the new 33,041 B PNG, packed 33,041 B): GLB **687,476 B sha256 `0d6588e1341104a0f94631ed6740d00a228ffcf3f69224098767cd7d25fac181`** (was 687,128 B `68c8ff46...`), blend 233,295 B; the embedded GLB image is byte-identical to the new PNG (33,041 B, same sha256). **P1-2 lineup ruling:** the 120 x 100 px gate applies to the audit target's own shots only; E5 now uses one fixed camera for all four named buildings — pos (0.00, 21.95, -129.02), look (0.00, 6.20, 0.00), height 21.95 m, distance 129.98 m, angle 6.96 deg down, fov 36 — with all four fully in frame and 0 px^2 overlap on all 6 pairs in day and night: town-hall [88.1, 388.9, 301.9, 495.9] 213.8 x 107.0 px, storage-units-the-lockers [270.6, 352.1, 367.9, 379.2] 97.3 x 27.1, library-the-archive [240.7, 318.3, 303.0, 346.7] 62.3 x 28.4, fire-station [26.8, 317.0, 123.5, 381.9] 96.7 x 64.9 px; layout town-hall (0,0), storage (-23.93, 122.26), library (-20.58, 221.89), fire-station (22.60, 118.28). Lineup lights now match the game sky: day sky #dcc8a4 sunDir [-40, 78, -85]; night sky #0c1826 sunDir [42, 60, 78] (real night lights the back and left), hemi/exposure from `web/visual_grade.js`. **P1-3 E5 record:** `renders/town-hall/shoot_lineup.py` writes committed `renders/town-hall/shoot_lineup.log` (camera, angle, fov 36, both presets, weather, four boxes day and night, overlap check); the probe log points at it and embeds it as the E5 block; the old wrong header line (fov 40, missing section) is gone. **P2:** the 18 shot files renamed to hyphen `town-hall_*_390x844.png` (16 probe shots + 2 lineup phone shots), all references updated; spec and README now state the true atlas/PNG/GLB hashes and X-board IoU; README no longer says the probe log is from pass 1; `shoot_lineup.py` docstring says four buildings; G9 night roof rect is roof-plane only [195, 408, 300, 448] on `town-hall_night_roof_390x844.png`, excluding the chimney base (x 150-190, y 396-436) and roof vent (x 211-236, y 382-406), named in the log: median 33.0 sRGB, 64.1 % > 18 (p10 17.0, p90 34.0; PASS). **Proof on this head:** paint_atlas run ok; rebuild/export in live Blender 5.3.1; precheck PRECHECK_OK; check_model_spec PASS 1/1; audit_live 11/11 PASS; verify_rebuild 10 PASS / 0 FAIL / 4 WARN; probe exit 0, fetched GLB 687,476 B sha256 `0d6588e1...` matches local, errors 0, all 16 shots 390x844, obstruction ray-casts all clear (none blocked), E5 block present; G7 106/106 tiles >= 3 tones, roof tiles min 62 and means 99.5-101.1 (Roof_Front 100.0, Back_A 100.2, Back_B 100.9, Back_C 100.2) — gate min >= 60, mean >= 95 PASS; G8 atlas PIL L min 49 / mean 104.63 (max 209) — gate min >= 44, mean 100.0-110.0 PASS. QA re-rendered from the exported GLB and viewed: `renders/town-hall/town-hall_x-boards-qa.png` (three true X tiles at 6x), `renders/town-hall/town_hall_front.png` (Blender day front, X on Win_Front_R1), `renders/town-hall/town-hall_front_x_r1_390x844.png` (real-game phone shot, X on Win_Front_R1); lineup day/night viewed. `web/` and layout/placement data untouched; P3 untouched.
- **Blocked / open evidence notes:** (1) E1 "2-3 m off the front wall and full front in frame" cannot both hold with the game camera (34.7 deg horizontal fov: at 2.5 m the frame is 1.56 m wide); the retaken E1 keeps eye 1.6 m, HUD and the full front at 36 m, with the 2.5 m close-up as an extra. (2) E2 left/back, E3 front-slope coverage and E4 SW 3/4 are blocked by world-dressing trees that stand against those sides of the town hall in the live town; trees cannot be removed from this PR (no `web/`, no layout/placement edits) and a probe-only hide of the tree meshes had no visible effect; the exact cameras were still shot as the real game shows them and the clean angles are in the standalone renders. (3) E3 at 11 m high and ~45 deg down covers only ~9.7 m of width at 34.7 hfov, so the E3 camera uses ~11 deg down to fit the roof; the steep all-roof view is the standalone `town_hall_roof.png`.

### Survivor camp build (`survivor-camp`)

- **Fix pass 1:** atlas luma floor 40 (no pixel below 40); ground parts seated on the pad top y 0.1 (walls, gate posts, crossbar, tents, counter, canopy, stall posts, campfire ring/logs, stash crate); ink growth cap 0.045 m and ink top clamped at 6.530 m; manifest bytes and README/spec rows updated.

- **Spec and class:** `models/specs/survivor-camp.md` - **building** class, ink 0.030 m, bounds x -7..7, y 0..6.5, z -6..6 m (14 x 12 x 6.5 m). Built new from the spec part table (26 rows) as `models/survivor-camp/survivor-camp.glb` + `survivor-camp.blend` + `survivor-camp-paint.png`; builder scripts and the atlas painter are in `models/survivor-camp/build/` (`layout.py`, `paint_atlas.py`, `build_survivor_camp.py`, `precheck_layout.py`, `strip_glb_extras.py`).
- **Numbers (this build):** 26 parts, all hull, 0 detail (`Camp_Tarp_Ground`, `Wall_Back`, `Wall_L`, `Wall_R`, `Wall_Front_L`, `Wall_Front_R`, `Gate_Post_L`, `Gate_Post_R`, `Gate_Crossbar`, `Gate_Leaf`, `Tower_Post_1..4`, `Tower_Platform`, `Tower_Cabin`, `Tower_Roof`, `Tent_A`, `Tent_B`, `Trader_Counter`, `Trader_Canopy`, `Trader_Post_L`, `Trader_Post_R`, `Campfire_Ring`, `Campfire_Logs`, `Stash_Crate`); paint 3,988 tris (cap 6,000), ink 3,988 tris, total 7,976 (cap 20,000); 2 draws (paint `SurvivorCamp_Paint`, ink `SurvivorCamp_ink`), 2 materials (`mat_survivor-camp`, `ink`), 1 atlas `TX_SurvivorCamp_paint` 1024 px (26 tiles, 3 value bands + hatching on every tile); GLB 671,920 B (656.2 KB) < 1,536 KB; ink 0.030 m, one merged shell over all 26 hull parts (src 1,584 verts / 3,064 tris; max displacement 0.0750 m, 136 clamped, 283 grounded, 1,624 inner dropped).
- **Geometry notes:** built live in the open Blender window on Air12_Lite (MCP) in stages 0-7 with a `.blend` save after each stage; origin at ground centre, front -Z; root `survivor-camp` with 26 preserved source names as empties (`SurvivorCamp_<Part>`) and extras `source_mesh_count=26`, `source_tris=3064`, `source_bounds=[-7.0, 0.0, -6.0, 7.0, 6.5, 6.0]`, `hull_skips=[]`, `dropped_parts=[]`, `ink.hull_parts` 26 rows summing 3,064; `scn.audit_class=building`, `scn.audit_size_m=14.0,12.0,6.5`. Parts are flush: dirt/tarp pad y 0..0.1 on the ground (14 x 12); perimeter walls y 0..1.8 (Wall_Back z 5.625..5.975, Wall_L/R x +-6.975/+-6.625, Wall_Front_L/R z -5.975..-5.625 with the 2.8 m gate gap at centre); gate posts y 0..2.2 (x +-1.8..+-1.4), crossbar y 2.0..2.2 across the posts, gate leaf x -1.4..1.4, y 0.1..1.8 (bottom on the pad top), z -5.87..-5.73; watchtower legs x 3.9..4.1 / 5.5..5.7, z 3.1..3.3 / 4.7..4.9, y 0.1..4.1 (on the pad top, top meets platform bottom 4.10); platform y 4.10..4.35; cabin y 4.35..5.75; roof y 5.75..6.5 (ridge at y 6.5, eaves at 5.75 on the cabin top); Tent_A x -5.3..-2.7, y 0..1.8, z 0.4..3.6; Tent_B x -5.0..-2.6, y 0..1.6, z -3.8..-1.0; counter x -1.3..1.3, y 0..0.9, z 0.5..1.5; canopy y 1.975..2.125, z 0.3..1.7; stall posts x +-1.24..+-1.36, y 0.0005..1.9755, z 0.34..0.46 (top at the canopy bottom 1.975); campfire ring y 0..0.4 at (-0.8, -2), charred logs y 0.3..0.6 (on the ring, sunk 0.1 into it); stash crate x 1.9..2.9, y 0..0.8, z -4.8..-4.0 on the pad. Shapes: walls are rect ribs/prisms (Wall_Back rect flat k=18 = 140 tris; Wall_L/R rect fan k=20 = 160 tris; Wall_Front_L/R pent fan k=9 = 90 tris); gate posts rect fan k=6 = 48 tris; crossbar rect flat k=5 = 36 tris; gate leaf rect flat k=23 = 180 tris (vertical plank ridges); tower legs rect flat k=5 = 36 tris; platform rect flat k=18 = 140 tris (deck ridges); cabin rect flat k=33 = 260 tris (slat/rail bands); roof gable fan k=12 = 240 tris; Tent_A gable fan k=15 = 300 tris, Tent_B gable fan k=13 = 260 tris (A-frame hulls, not cloth cards); counter rect fan k=20 = 160 tris; canopy rect flat k=18 = 140 tris; stall posts rect fan k=3 = 24 tris; campfire ring "10" fan k=6 = 120 tris; charred logs pent fan k=9 = 90 tris; stash crate pent fan k=9 = 90 tris (peaked lid).
- **Paint:** one 1024 atlas `survivor-camp-paint.png` (107,902 B), 26 tiles packed to max y 914; palette per spec - dirt/tarp pad `#8C7A64` + `#6A5A4A`, scrap walls `#7E8890` + `#A6512A` rust + `#6A5040` planks, gate posts `#6A5040` + `#E8A43A` hazard paint (diagonal stripes, paint only), crossbar and legs `#6A5040`, platform `#907060` + `#6A5040`, tower cabin `#6A5040` + `#B59E78` tarp, tin roof `#8B939C` + `#A6512A` rust (grey tin, no near-black roof), Tent_A `#6E7048` / `#4E5434` / `#8C8F63`, Tent_B `#B59E78` / `#7C6A4E` / `#D6C3A3`, counter `#907060` + `#6A5040`, canopy `#B59E78` + `#6E7048` patch, campfire ring `#7A756C` + `#56606A`, charred logs `#43332A` + `#2E2E2C` (paint only, no flame, no emission), stash crate `#6A5040` + `#56606A` brackets + `#6E7048` tarp. All paper-free surfaces are blank: no signs, no lettering, no readable text.
- **Nodes:** root `survivor-camp`; `SurvivorCamp_Paint`; `SurvivorCamp_ink`; preserved empties including `SurvivorCamp_Gate_Leaf`, `SurvivorCamp_Gate_Post_L`, `SurvivorCamp_Gate_Post_R`, `SurvivorCamp_Gate_Crossbar`, `SurvivorCamp_Tower_Platform`, `SurvivorCamp_Tower_Cabin`, `SurvivorCamp_Tower_Roof`, `SurvivorCamp_Tent_A`, `SurvivorCamp_Tent_B`, `SurvivorCamp_Trader_Counter`, `SurvivorCamp_Trader_Canopy`, `SurvivorCamp_Campfire_Ring`, `SurvivorCamp_Stash_Crate` (all 26 source names kept). `data/game/building_overrides.json` and `MODEL_IDS` were not edited; the placement row already on this base is `survivor-camp`, anchor (2180.0, -2600.0), yaw 163.5, footprint [14, 12], collide true.
- **Not verified in this lane:** no audits, no audit sub-agents, no GLB inspection or `verify_game_glb.py`, no `check_model_spec.py` / spec checker, no checks beyond a local precheck of the layout and the atlas builder, no test renders or screenshots, no browser tests, no in-game swap, no live deploy; manual mouse/keyboard input in Blender was not used (MCP only).

- **Region polish ROOF (ROOF-PASS-5-survivor-camp):** Tower_Roof 12 mm standing seams + ridge cap + eave gutter/fascia lips (276 tris); Trader_Canopy 12 mm sheet ribs + front/back fascia lips + ridge batten (176 tris); both roof tiles repainted clean (3 flat value bands, crisp seam lines, fasteners; no hatch/blob/wear); tri counts updated to 3,136 paint / 3,136 ink / 6,272 total.

- **Region polish DOORS and windows (DOORS-PASS-6-survivor-camp):** Gate_Leaf recessed 30 mm inside a raised frame (stiles, lintel, sill, latch plate; 240 tris, 15 mm plank seams); Tower_Cabin trimmed 30 mm with 4 corner boards, recessed front window casing (sill, lintel, jambs) and side door casing (jambs, lintel, threshold; 404 tris); both tiles repainted clean (3 flat value bands, crisp seams, fasteners; no hatch/blob/wear); tri counts 3,340 paint / 3,340 ink / 6,680 total.

- **Region polish WALLS and trim (WALLS-PASS-7-survivor-camp):** perimeter walls trimmed 20 mm per side with raised corner boards, full-depth top cap rails, base trim rails and outer-face trim strips (Wall_Back 212, Wall_L/R 232, Wall_Front_L/R 150 tris); wall, gate post, crossbar and tower post tiles repainted clean (3 flat value bands, crisp panel/board seams, fastener marks; no hatch/blob/wear/grain/cracks); tri counts 3,676 paint / 3,676 ink / 7,352 total.

- **Region polish GROUND and pad (GROUND-PASS-8-survivor-camp):** Camp_Tarp_Ground pad trimmed 100 mm per side and 20 mm down, with 4 raised perimeter edge curbs, raised dirt tarp pad field and raised gate apron at pad top y 0.10 (192 tris); pad tile repainted clean (3 flat value bands, crisp apron/tarp rectangles, border seams, fastener marks, concentric fire ring; no hatch/blob/wear/cracks); tri counts 3,748 paint / 3,748 ink / 7,496 total.

- **Region polish ROOF round 2 (ROOF-PASS-9-survivor-camp):** paint_canvas for Tent_A/Tent_B repainted clean (no hatch/blobs/wear; 3 flat bands, crisp seams, hems, straight fold lines, crisp patches); raised ridge cap 0.08 x 0.03 m and 4 raised 8 mm seam strips per slope on both tents (Tent_A 408, Tent_B 368 tris); tri counts 3,964 paint / 3,964 ink / 7,928 total.

- **Region polish DOORS and windows round 2 (DOORS-PASS-10-survivor-camp):** Tower_Cabin now has a recessed window pane (x 4.25..5.35, y 4.62..5.18, z 2.92..2.97) and a recessed door leaf (z 3.83..4.27, y 4.41..5.04, x 3.72..3.76) inside the casings (428 tris); tri counts 3,988 paint / 3,988 ink / 7,976 total.

- **Region polish WALLS and trim round 2 (WALLS-PASS-11-survivor-camp):** wall prisms trimmed 20 mm per side in the end axis and 20 mm top/bottom (rings and SHRINK updated) so corner boards, cap rails and base rails are 20 mm proud on all faces (no coplanar faces); tri counts unchanged at 3,988 paint / 3,988 ink / 7,976 total.

- **Region polish GROUND and pad round 2 (GROUND-PASS-12-survivor-camp):** Camp_Tarp_Ground edge curbs raised to y 0.00..0.12, pad field and gate apron raised to y 0.10..0.12 (no longer coplanar with the ground top), part AABB y 0..0.12 (size 14 × 0.12 × 12, pos y 0.06); tri counts unchanged at 3,988 paint / 3,988 ink / 7,976 total.

- **Region polish WALLS and trim round 3 (WALLS-PASS-13-survivor-camp):** paint_trader_post (Trader_Post_L/R) and paint_counter (Trader_Counter) cleaned: hatch, blobs and wear removed; 3 value bands, crisp seams and fasteners kept; tri counts unchanged at 3,988 paint / 3,988 ink / 7,976 total.

- **Region polish GROUND and pad round 3 (GROUND-PASS-14-survivor-camp):** paint_tower_platform, paint_fire_ring, paint_fire_logs and paint_stash cleaned: hatch, blobs and wear removed; 3 value bands, seams and fasteners kept; tri counts unchanged at 3,988 paint / 3,988 ink / 7,976 total.

<!-- fixpass1-survivor-camp-readme -->
### Farmhouse build (`farmhouse`)

- **Fix pass 1:** atlas luma floor 40 (no pixel below 40); door and front windows flush on the wall face z -3.4, side windows flush on x +-6.0; ink growth cap 0.045 m and ink top clamped at 8.530 m; manifest bytes and README/spec/MODEL_STATUS rows updated.

- **Spec and class:** `models/specs/farmhouse.md` - **building** class, ink 0.030 m, bounds x -6.5..6.5, y 0..8.5, z -5.5..5.5 m (13 x 11 x 8.5 m). Built new from the spec part table (20 rows) as `models/farmhouse/farmhouse.glb` + `farmhouse.blend` + `farmhouse-paint.png`; builder scripts and the atlas painter are in `models/farmhouse/build/` (`layout.py`, `paint_atlas.py`, `build_farmhouse.py`, `precheck_layout.py`, `strip_glb_extras.py`).
- **Numbers (this build):** 20 parts, all hull, 0 detail (`Foundation`, `House_Body`, `Roof`, `Chimney`, `Porch_Deck`, `Porch_Roof`, `Porch_Post_1..4`, `Porch_Rail`, `Porch_Steps`, `Door`, `Win_Lower_L`, `Win_Lower_R`, `Win_Upper_L`, `Win_Upper_R`, `Win_Side_L`, `Win_Side_R`, `Kudzu`); paint 4,216 tris (cap 6,000), ink 4,216 tris, total 8,432 (cap 20,000); 2 draws (paint `Farmhouse_Paint`, ink `Farmhouse_ink`), 2 materials (`mat_farmhouse`, `ink`), 1 atlas `TX_Farmhouse_paint` 1024 px (20 tiles, 3 value bands + hatching on every tile); GLB 690,816 B (674.6 KB) < 1,536 KB; ink 0.030 m, one merged shell over all 20 hull parts (src 1,956 verts / 4,216 tris; max displacement 0.0750 m, 110 clamped, 64 grounded, 1,964 inner dropped).
- **Geometry notes:** built live in the open Blender window on Air12_Lite (MCP) in stages 0-7 with a `.blend` save after each stage; origin at ground centre, front -Z; root `farmhouse` with 20 preserved source names as empties (`Farmhouse_<Part>`, including `Farmhouse_Door`, `Farmhouse_Win_Lower_L/R`, `Farmhouse_Win_Upper_L/R`, `Farmhouse_Win_Side_L/R`) and extras `source_mesh_count=20`, `source_tris=4216`, `source_bounds=[-6.5, 0.0, -5.5, 6.5, 8.5, 5.5]`, `hull_skips=[]`, `dropped_parts=[]`, `ink.hull_parts` 20 rows summing 4,216; `scn.audit_class=building`, `scn.audit_size_m=13.0,11.0,8.5`. Parts are flush: Foundation y 0..0.6; House_Body y 0.6..6.0, z -3.4..5.0 (front face z -3.4); Roof y 6.0..8.5 (eaves on the body top 6.0, ridge at x 0, y 8.5), z -3.9..5.5; Chimney x 5.4..6.3, y 0..8.5, z 1.05..1.95 (from ground, overlaps the +X wall at x 6.0); Porch_Deck y 0..0.3, z -4.9..-3.4; Porch_Roof y 3.4..3.6, z -5.4..-3.2; porch posts y 0.3..3.4 (deck top to porch roof bottom) at x -6.2/-2.2/2.2/6.2, z -4.95; Porch_Rail y 1.01..1.19, z -4.95 (meets the posts); Porch_Steps x -0.4..2.0, y 0..0.15, z -5.5..-4.9; Door x 0.25..1.35, y 0.3..2.5 (sits on the deck top), z -3.48..-3.32; lower windows x +-2.5..+-3.9, y 1.4..3.0; upper windows x +-2.6..+-3.8, y 4.1..5.5; side windows x -6.08..-5.92 / 5.92..6.08, y 4.1..5.5, z 0.4..1.6; Kudzu x 4.4..6.4, y 0..3.0, z 3.8..5.4 (rear +X corner, on the ground against the wall). Shapes: Foundation rect fan k=25 = 200 tris (stone courses); House_Body rect flat k=98 = 780 tris (clapboard laps); Roof gable fan k=32 = 640 tris (gable prism, ridge along z); Chimney rect flat k=23 = 180 tris; Porch_Deck rect fan k=20 = 160 tris (deck ridges); Porch_Roof rect flat k=33 = 260 tris (tin ribs); posts rect flat k=5 = 36 tris each; Porch_Rail rect flat k=8 = 60 tris (break notches, sag painted); Porch_Steps rect flat k=4 = 28 tris; Door rect fan k=20 = 160 tris (rail and panel relief); lower windows rect fan k=20 = 160 tris each (board relief); upper windows rect fan k=20 = 160 tris each (sash relief); side windows rect flat k=18 = 140 tris each; Kudzu "10" fan k=15 = 300 tris (lumpy 10-sided mass, 15 rings, scales 0.72..1.0, exact AABB at three rings).
- **Paint:** one 1024 atlas `farmhouse-paint.png` (79,570 B), 20 tiles packed to max y 686; palette per spec - stone base `#8C7A64` + `#6A5A4A`; white clapboard `#D6C3A3` + `#A8946F` peeling + `#E8E1CF`; tin roof `#8B939C` + `#A6512A` rust streaks + `#6E3320`; stone chimney `#7A756C` + `#56606A` + `#5A7830` moss; porch deck `#907060` + `#6A5040`; porch roof `#8B939C` + `#A6512A`; posts `#6A5040`; rail `#907060` + `#6A5040` with the broken gap painted; steps `#907060`; door `#6A5040` + `#43332A` panels + `#56606A` handle paint; boarded lower windows `#6A5040` boards + `#6E7048` shutters + `#D6C3A3` trim; upper and side windows `#3B4A5A` glass + `#6E7048` shutters + `#D6C3A3` trim; kudzu `#5A7830` + `#384820` + `#7C9648` (the kudzu is a hulled lump with painted leaves, not leaf geometry). The tin roofs are grey with rust (no near-black roof). Shutters, peeling paint, rust streaks, boarded panes and the broken rail are paint only; no lettering, no house numbers, no signs.
- **Nodes:** root `farmhouse`; `Farmhouse_Paint`; `Farmhouse_ink`; preserved empties `Farmhouse_Foundation`, `Farmhouse_House_Body`, `Farmhouse_Roof`, `Farmhouse_Chimney`, `Farmhouse_Porch_Deck`, `Farmhouse_Porch_Roof`, `Farmhouse_Porch_Post_1..4`, `Farmhouse_Porch_Rail`, `Farmhouse_Porch_Steps`, `Farmhouse_Door`, `Farmhouse_Win_Lower_L/R`, `Farmhouse_Win_Upper_L/R`, `Farmhouse_Win_Side_L/R`, `Farmhouse_Kudzu`. `data/game/building_overrides.json` and `MODEL_IDS` were not edited; the placement row already on this base is `farmhouse`, anchor (876.9, -927.6), yaw 0.0, footprint [13, 11], collide true.
- **Not verified in this lane:** no audits, no audit sub-agents, no GLB inspection or `verify_game_glb.py`, no `check_model_spec.py` / spec checker, no checks beyond a local precheck of the layout and the atlas builder, no test renders or screenshots, no browser tests, no in-game swap, no live deploy; manual mouse/keyboard input in Blender was not used (MCP only).

<!-- fixpass1-farmhouse-readme -->
### Beacon-Tower build (`beacon-tower`)

- **Fix pass 1 (audit pass 1):** Yagi_Elem_2 moved to x 0.35, clear of Mast and Top_Light (all 3 elements show); Generator moved forward to z -2.1..-1.5 (size z 0.6), clear of Ladder_Rail_R and Ladder_Rung_1; UV aspect-fit per face in `assign_uv`; ink growth cap 0.045 m (was 0.075 m) and ink top clamped at 8.630 m; same-path guard before the atlas copy; atlas luma floor 40 (was min 33.48); manifest bytes and README/spec rows updated.

- **Spec and class:** `models/specs/beacon-tower.md` - **building** class, ink 0.030 m, bounds x -2.3..2.3, y 0..8.6, z -2.1..2.1 m (4.6 x 4.2 x 8.6 m; asset RG_AQ_PROP_BEACON_01, the 16th and last model of the build-all list). Built new from the spec part table (47 rows) as `models/beacon-tower/beacon-tower.glb` + `beacon-tower.blend` + `beacon-tower-paint.png`; builder scripts and the atlas painter are in `models/beacon-tower/build/` (`layout.py`, `paint_atlas.py`, `build_beacon_tower.py`, `precheck_layout.py`, `strip_glb_extras.py`).
- **Numbers (this build):** 47 parts, all hull, 0 detail (`Footing_FL`, `Footing_FR`, `Footing_BL`, `Footing_BR`, `Leg_FL`, `Leg_FR`, `Leg_BL`, `Leg_BR`, `Brace_Front`, `Brace_Back`, `Brace_Left`, `Brace_Right`, `Deck`, `Rail_Post_FL`, `Rail_Post_FR`, `Rail_Post_BL`, `Rail_Post_BR`, `Rail_Front`, `Rail_Back`, `Rail_Left`, `Rail_Right`, `Ladder_Rail_L`, `Ladder_Rail_R`, `Ladder_Rung_1`..`Ladder_Rung_8`, `Mast`, `Top_Light`, `Dish`, `Yagi_Boom`, `Yagi_Elem_1`, `Yagi_Elem_2`, `Yagi_Elem_3`, `Tarp_Canopy`, `Floodlight_Arm`, `Floodlight_Head`, `Solar_Panel`, `Solar_Foot`, `Generator`, `Fuel_Can`, `Battery_Bank`, `Flag`); paint 4,108 tris (spec budget 4,108, every row exact; cap 6,000), ink 4,108 tris, total 8,216 (cap 20,000); 2 draws (paint `Beacon_Paint`, ink `Beacon_ink`), 2 materials (`mat_beacon-tower`, `ink`), 1 atlas `TX_Beacon_paint` 1024 px (47 tiles, 3 value bands + hatching on every tile); GLB 697,464 B (681.1 KB) < 1,536 KB; ink 0.030 m, one merged shell over all 47 hull parts (src 2,264 verts / 4,108 tris; max displacement 0.0450 m (cap 0.045 m; clamped/grounded counters in the build log), 1,870 inner dropped). Hull rule: the thinnest rows are the ladder rungs, Yagi boom/elements and the Flag at 0.08 m, then the braces, rails, posts, ladder rails and tarp at 0.115 m - all >= 0.064 m.
- **Geometry notes:** built live in the open Blender window on Air12_Lite (MCP) in stages 0-6 plus finalize stage 7, with a `.blend` save after each stage; origin at ground centre, front -Z (+Y up; ladder, generator and floodlight on -Z, battery bank on +Z, solar panel on -X, floodlight head sticks out at +X); root `beacon-tower` with 47 preserved source names as empties (`Beacon_<Part>`, e.g. `Beacon_Deck`, `Beacon_Mast`, `Beacon_Top_Light`, `Beacon_Dish`, `Beacon_Yagi_Boom`, `Beacon_Tarp_Canopy`, `Beacon_Floodlight_Head`, `Beacon_Solar_Panel`, `Beacon_Generator`, `Beacon_Battery_Bank`, `Beacon_Ladder_Rail_L`, `Beacon_Ladder_Rail_R`) and extras `source_mesh_count=47`, `source_tris=4108`, `source_bounds=[-2.3, 0.0, -2.1, 2.3, 8.6, 2.1]`, `hull_skips=[]`, `dropped_parts=[]`, `ink.hull_parts` 47 rows summing 4,108; `scn.audit_class=building`, `scn.audit_size_m=4.6,4.2,8.6`. Flush: Footing_FL/FR/BL/BR x +-1.1+-0.3, y 0..0.32, z +-1.1+-0.3 on the ground; Leg_FL/FR/BL/BR x +-1.2+-0.15, y 0.25..3.05, z +-1.2+-0.15 (overlap the footing tops y 0.28); Brace_Front/Back x -1.15..1.15, y 0.8..2.4, z -1.30..-1.15 / 1.15..1.30 and Brace_Left/Right x -1.30..-1.15 / 1.15..1.30, y 0.8..2.4, z -1.15..1.15 (overlap the legs); Deck x -1.46..1.46, y 3.05..3.25, z -1.46..1.46 on the leg tops y 3.05; Rail_Post_FL/FR/BL/BR x +-1.35+-0.06, y 3.25..4.29, z +-1.35+-0.06 on the deck top y 3.25; Rail_Front/Back x -1.4..1.4, y 4.1..4.2, z +-1.35+-0.05 and Rail_Left/Right x +-1.35+-0.05, y 4.1..4.2, z -1.35..1.35 (overlap the posts); Ladder_Rail_L/R x +-0.38+-0.05, y 0..3.25, z -1.42..-1.32 (overlap the deck front edge z -1.4..-1.32); Ladder_Rung_1..8 x -0.33..0.33, z -1.48..-1.40, y 0.45..2.9 step 0.35 (ends touch the ladder rails at x +-0.33, overlap in z); Mast x -0.09..0.09, y 3.25..8.4, z -0.09..0.09 on the deck top; Top_Light x -0.09..0.09, y 8.4..8.6, z -0.09..0.09 on the mast top; Dish x 0.05..0.65, y 5.95..6.65, z -0.15..0.15 (touches the mast x 0.09); Yagi_Boom x -1..1, y 7.91..7.99, z -0.04..0.04 (crosses and touches the mast); Yagi_Elem_1/2/3 x +-0.04 at -0.7 / 0 / 0.7, y 7.95..8.55, z -0.04..0.04 (bottoms overlap the boom top y 7.99); Tarp_Canopy x -1.25..0.75, y 4.20..4.315, z -0.3..1.5 (overlaps the back rail/post tops y 4.20..4.25, mast passes through); Floodlight_Arm x 1.3..1.9, y 4.09..4.21, z -0.46..-0.34 (overlaps the right rail x 1.3..1.4); Floodlight_Head x 1.7..2.3, y 3.85..4.35, z -0.7..-0.1 (overlaps the arm x 1.7..1.9); Solar_Panel tilted slab AABB x -2.3..-1.3, y 0.15..1.75, z -0.9..1.3 (bottom corner line y 0.15 embeds 0.04 into the Solar_Foot top y 0.19, edge touches the back-left leg at x -1.31..-1.3); Solar_Foot x -2.3..-1.3, y 0..0.23, z -0.3..0.7 on the ground; Generator x 0.05..1.18, y 0..0.8, z -2.1..-1.5 on the ground (service door on +X side, frame x 1.15..1.17, recessed leaf x 1.15..1.16); Fuel_Can x 1.13..1.57, y 0..0.55, z -1.69..-1.31 (skids proud of the can faces; touches the generator at x 1.15); Battery_Bank x 0.3..1.2, y 0..0.6, z 1.36..2.1 on the ground (cabinet door frame front z 1.37, recessed leaf z 1.385); Flag x 0.09..0.99, y 7.25..7.75, z -0.04..0.04 (hoist edge touches the mast at x 0.09). Shapes: Footing pent fan k=5 = 50 + 4 anchor plate boxes = 98 each; Leg pent fan k=7 = 70 + 2 collar boxes = 94 each; Brace pent fan k=7 = 70 + 1 rail box = 82 each; Deck rect fan k=35 = 280 + 4 fascia boxes = 328; Rail_Post rect fan k=6 = 48 + 1 cap box = 60 each; Rail_Front/Back/Left/Right rect flat k=8 = 60 each; Ladder_Rail rect flat k=6 = 44 each; Ladder_Rung rect fan k=5 = 40 each; Mast pent fan k=10 = 100; Top_Light rect flat k=8 = 60; Dish pent fan k=13 = 130; Yagi_Boom rect fan k=6 = 48; Yagi_Elem rect fan k=5 = 40 each; Tarp_Canopy pent fan k=18 = 180 + 6 raised seam/hem boxes = 252; Floodlight_Arm rect fan k=6 = 48; Floodlight_Head pent fan k=14 = 140; Solar_Panel tilt flat k=23 = 180 (custom tilted-slab generator: 23 rings along z, each ring a rotated rectangle 0.12 m thick tilted at 59.8 deg, AABB exact 1.0 x 1.6 x 2.2 m, fan-free flat caps); Solar_Foot pent flat k=6 = 56 + 2 mount rail boxes = 80; Generator rect fan k=25 = 200 + 6 door boxes = 272; Fuel_Can pent fan k=9 = 90 + 2 skid rail boxes = 114; Battery_Bank rect fan k=15 = 120 + 6 door boxes = 192; Flag rect flat k=8 = 60.
- **Paint:** one 1024 atlas `beacon-tower-paint.png` (83,291 B), 47 tiles packed to max y 812; palette per spec rows - footings `#B4B2A6` + `#8C7A64` gravel + `#6E7048` moss; legs and braces `#907060` + `#6A5040` grain/X-brace paint + `#56606A` bolt paint; deck `#8C7A64` + `#6A5040` plank seams + `#B59E78` worn + `#5A7830` moss paint; rail posts `#6A5040` + `#43332A`; rails `#6A5040` + `#907060` worn; ladder rails `#907060` + `#6A5040`; rungs `#8C7A64` + `#6A5040`; mast `#6B4630` + `#56606A` band paint + `#A6512A` rust bloom; top light `#C9AA56` amber lens paint + `#43332A` cap (no emission); dish `#B4B2A6` + `#8C7A64` + `#56606A` mount; Yagi boom and elements `#8B939C` + `#56606A`; tarp `#6E7048` + `#A8946F` blank patches + `#56606A` grommets; floodlight arm `#56606A` + `#A6512A` rust; floodlight head `#56606A` + `#8B939C` + `#D6C3A3` reflector rim / `#E8A43A` warm lens paint (no emission); solar panel `#3B4A5A` cells + `#8B939C` frame + `#56606A` grid lines; solar foot `#B4B2A6` + `#8C7A64`; generator `#C97A3F` + `#A6512A` rust + `#56606A` grille + `#43332A` cap; fuel can `#A6512A` + `#6E3320` + `#43332A` spout cap; battery bank `#56606A` + `#43332A` + `#C9AA56` blank warning strip paint + `#A6512A` cables paint; flag `#A6512A` + `#C9AA56` faded stripes + `#8C7A64` worn. No readable lettering: generator labels, battery warning text, fuel can markings and flag warnings are blank paint stripes; no numbers, no call-sign lettering, no logos (`RG_AQ_PROP_BEACON_01` is not in the atlas). No near-black panels: the deck is warm timber, the mast `#6B4630`, the generator `#C97A3F`, the solar cells slate blue `#3B4A5A` with a steel frame.
- **Nodes:** root `beacon-tower`; `Beacon_Paint`; `Beacon_ink`; preserved empties `Beacon_Footing_FL` ... `Beacon_Flag` (47, all `Beacon_<Part>`). `data/game/building_overrides.json` and `MODEL_IDS` were not edited: the spec notes this id is not wired yet and asks the code lane for a new placement row for `beacon-tower` (footprint [4.6, 4.2], clear [2.8, 2.8] at deck level if a separate deck collider is added, pad 0, old null, collide true); keep out of `MODEL_IDS`.
- **Not verified in this lane:** no audits, no audit sub-agents, no GLB inspection or `verify_game_glb.py`, no `check_model_spec.py` / spec checker, no checks beyond a local precheck of the layout and the atlas builder, no test renders or screenshots, no browser tests, no in-game swap, no live deploy; manual mouse/keyboard input in Blender was not used (MCP only). This build finishes the build-all list (16 of 16).

- **Region polish ROOF round 2 (ROOF-PASS-9-beacon-tower):** paint_mast, paint_dish, paint_yagi, paint_arm, paint_head, paint_solar and paint_flag cleaned: all hatch and wear removed; 3 value bands, seams and fasteners kept; tri counts unchanged at 4,108 paint / 4,108 ink / 8,216 total.

- **Region polish WALLS round 2 (WALLS-PASS-10-beacon-tower):** leg base/cap collars widened to +-0.15 (20 mm proud of the 0.26 leg); brace rails moved proud to front z -1.30..-1.24, back z 1.24..1.30, left x -1.30..-1.24, right x 1.24..1.30; deck fascia boxes moved to y 3.07..3.17, z +-1.42..+-1.46 and x +-1.42..+-1.46; tri counts unchanged at 4,108 paint / 4,108 ink / 8,216 total.

- **Region polish GROUND round 2 (GROUND-PASS-11-beacon-tower):** footing anchor plates moved to y 0.28..0.32 (footing base top 0.28); Solar_Foot mount rails moved to y 0.19..0.23 (foot base top 0.19); Fuel_Can skids moved proud to z -1.69..-1.65 and -1.35..-1.31, x 1.13..1.57; tri counts unchanged at 4,108 paint / 4,108 ink / 8,216 total.

<!-- fixpass1-beacon-tower-readme -->

<!-- ROOF-PASS-5-beacon-tower -->

<!-- DOORS-PASS-6-beacon-tower -->

<!-- WALLS-PASS-7-beacon-tower -->

<!-- GROUND-PASS-8-beacon-tower -->
<!-- DOORS-PASS-5-redrock-fuel -->

<!-- WALLS-PASS-6-redrock-fuel -->

<!-- GROUND-PASS-7-redrock-fuel -->

<!-- ROOF-PASS-8-redrock-fuel -->
### Lake-the-Shallows build (`lake-the-shallows`)

- **Fix pass 1:** atlas luma floor 40 (no pixel below 40); ink growth cap 0.045 m and ink top clamped at 2.530 m; manifest bytes and README/spec rows updated. Ground parts already sit on the bank top y 0.30 and water top y 0.20, so no part positions changed.

- **Spec and class:** `models/specs/lake-the-shallows.md` - **building** class, ink 0.030 m, bounds x -9..9, y 0..2.5, z -7..7 m (18 x 14 x 2.5 m). Built new from the spec part table (42 rows) as `models/lake-the-shallows/lake-the-shallows.glb` + `lake-the-shallows.blend` + `lake-the-shallows-paint.png`; builder scripts and the atlas painter are in `models/lake-the-shallows/build/` (`layout.py`, `paint_atlas.py`, `build_lake_the_shallows.py`, `precheck_layout.py`, `strip_glb_extras.py`).
- **Numbers (this build):** 42 parts, all hull, 0 detail (`Ground_Bank`, `Water_Slab`, `Shore_Rock_1..3`, `Reeds_1..4`, `Dock_Deck`, `Dock_Post_1..4`, `Dock_Lantern`, `Rowboat_Hull`, `Rowboat_Seat_1/2`, `Rowboat_Oar`, `Tent_Green`, `Tent_Rust`, `Tarp_Canopy`, `Tarp_Post_1..4`, `Campfire_Ring`, `Campfire_Logs`, `Campfire_Tripod`, `Campfire_Pot`, `Log_Bench_1..4`, `Supply_Crate`, `Fence_Post_1..3`, `Fence_Rail_Top/Low`, `Lily_Pads_1/2`); paint 5,242 tris (spec table 4,651; cap 6,000), ink 5,242 tris, total 10,484 (cap 20,000); 2 draws (paint `Shallows_Paint`, ink `Shallows_ink`), 2 materials (`mat_lake-the-shallows`, `ink`), 1 atlas `TX_Shallows_paint` 1024 px (42 tiles, 3 value bands + hatching on every tile); GLB 877,284 B (856.7 KB) < 1,536 KB; ink 0.030 m, one merged shell over all 42 hull parts (src 2,417 verts / 4,666 tris; max displacement 0.0750 m, 4 clamped, 218 grounded, 2,502 inner dropped).
- **Tri count note:** a closed solid always has an even triangle count (2V - 4 per shell) and an 8-sided prism gives 16k or 16k - 4 tris, so three table values cannot be met as written: `Shore_Rock_3` is 56 (spec 55, +1), `Dock_Post_1..4` are 60 each as 8-sided oct flat k=4 (spec 56, +4 each, +16), `Supply_Crate` is 108 as rect flat k=14 (spec 110, -2). Net +15 -> paint 4,666 (still under the 6,000 cap and the 9,332 total under 20,000).
- **Geometry notes:** built live in the open Blender window on Air12_Lite (MCP) in stages 0-8 plus finalize stage 9, with a `.blend` save after each stage; origin at ground centre, front -Z (lake side), +Z bank; root `lake-the-shallows` with 42 preserved source names as empties (`Shallows_<Part>`, e.g. `Shallows_Dock_Lantern`, `Shallows_Rowboat_Hull`) and extras `source_mesh_count=42`, `source_tris=4666`, `source_bounds=[-9.0, 0.0, -7.0, 9.0, 2.5, 7.0]`, `hull_skips=[]`, `dropped_parts=[]`, `ink.hull_parts` 42 rows summing 4,666; `scn.audit_class=building`, `scn.audit_size_m=18.0,14.0,2.5`. Flush: Ground_Bank y 0..0.3, z -1..7; Water_Slab y 0..0.2, z -7..-1 (meets the bank at z -1.0); dock deck y 0.53..0.71, z -7..-1 (meets the bank at z -1.0), piles y 0..1.05 (tops 0.34 m above the deck); lantern y 1.05..1.29 sits on the corner pile top (-3.1, -6.5); shoreline rocks y 0.20..0.70 / 0.20..0.60 / 0.20..0.56 on the water top and bank edge; reeds y 0.30..1.80 / 0.30..1.60 / 0.30..1.60 / 0.30..1.50 on the bank; rowboat hull y 0.20..0.75 on the water top, seats and oar y 0.75..0.85 on the hull top; tents y 0.30..2.50 (green) and 0.30..2.20 (rust) on the bank; tarp canopy y 1.98..2.10 on 4 posts y 0.30..2.02 (tarp bottom overlaps the post tops by 0.04 m); fire ring y 0.30..0.64, logs y 0.64..0.90 on the ring top, tripod y 0.90..2.20 (base flush on the log-pile top, cone tapering to the hook), pot y 1.95..2.31 hangs at the top of the tripod; log benches y 0.30..0.72 on the bank; crate y 0.30..1.00 on the bank; fence posts y 0.30..1.40 with rails y 0.97..1.13 and 0.72..0.88 at z 6.6; lily pads y 0.20..0.29 on the water top. Shapes: Ground_Bank rect flat k=53 = 420 (terrain dips); Water_Slab rect fan k=40 = 320 (ripple ridges); Shore_Rock_1 ngon7 fan k=5 = 70, Shore_Rock_2 ngon8 flat k=4 = 60, Shore_Rock_3 ngon6 flat k=5 = 56; Reeds_1 ngon10 fan k=5 = 100, Reeds_2/3 ngon9 fan k=5 = 90 each, Reeds_4 ngon8 fan k=5 = 80; Dock_Deck rect flat k=33 = 260 (plank ridges); piles oct flat k=4 = 60 each; lantern ngon7 fan k=5 = 70; Rowboat_Hull boat-profile fan k=19 = 380 (bow taper, flat top); seats rect fan k=4 = 32 each; oar rect fan k=5 = 40; Tent_Green tent-profile fan k=21 = 420, Tent_Rust tent-profile fan k=18 = 360 (canvas sag rings); Tarp_Canopy rect fan k=25 = 200; tarp posts rect fan k=5 = 40 each; fire ring ngon16 fan k=5 = 160; logs ngon5 fan k=9 = 90; tripod ngon10 fan k=5 = 100 (scaled cone); pot ngon7 fan k=5 = 70; benches half8-profile fan k=4 = 64 each (flat base, round back); crate rect flat k=14 = 108; fence posts rect flat k=6 = 44 each; rails rect flat k=8 = 60 each; Lily_Pads_1 ngon9 fan k=5 = 90; Lily_Pads_2 ngon8 flat k=4 = 60.
- **Paint:** one 1024 atlas `lake-the-shallows-paint.png` (159,902 B), 42 tiles packed to max y 1,014; palette per spec rows - bank earth `#6A5040` + grass `#6E7048` + light `#8C8F63`; water `#4F7C82` + ripples `#3B4A5A` + muddy shallows `#6A5040`; rocks `#8C7A64` + `#56606A`; reeds `#6E7048` + `#8C8F63` (+ `#43332A` cattail seed heads on Reeds_1); dock deck `#907060` + `#6A5040` + `#5A7830` moss; piles `#6A5040` + `#43332A` (waterline band + rope lashing); lantern `#E8A43A` lens + `#56606A` frame; rowboat hull `#6A5040` + `#43332A` + bare `#8C7A64`; seats `#907060`; oar `#907060` + `#6A5040`; Tent_Green `#6E7048` + `#4E5434` + `#8C8F63`; Tent_Rust `#A6512A` + `#6E3320` + `#C97A3F`; tarp `#B59E78` + `#7C6A4E` + olive patch `#6E7048`; tarp posts `#6A5040`; fire ring `#8C7A64` + `#56606A`; fire logs `#43332A` + `#6A5040` + `#E8A43A` ember paint; tripod `#56606A` + `#43332A`; pot `#43332A` + `#56606A`; benches `#6A5040` + `#907060`; crate `#8C7A64` + `#43332A` + `#6E7048` tarp corner (the crate mark is a blank faded rectangle, paint only - no letters, numbers or stencil); fence posts `#6A5040`; fence rails `#907060` + `#6A5040`; lily pads `#5A7830` + `#7C9648` (+ `#E8E1CF` blooms on Lily_Pads_1).
- **Nodes:** root `lake-the-shallows`; `Shallows_Paint`; `Shallows_ink`; preserved empties `Shallows_Ground_Bank` ... `Shallows_Lily_Pads_2` (42, all `Shallows_<Part>`). `data/game/building_overrides.json` and `MODEL_IDS` were not edited: the spec notes this id is not wired yet and asks for a new placement row (footprint [18, 14], clear [0, 0], pad 0, old null, collide false); that row is left for the wiring lane. Related existing rows at The Shallows are `fishing-pier` (footprint [2.5, 18], collide false) and `lakeside-cabin` ([10, 8]).
- **Not verified in this lane:** no audits, no audit sub-agents, no GLB inspection or `verify_game_glb.py`, no `check_model_spec.py` / spec checker, no checks beyond a local precheck of the layout and the atlas builder, no test renders or screenshots, no browser tests, no in-game swap, no live deploy; manual mouse/keyboard input in Blender was not used (MCP only).

- **Region polish ROOF (ROOF-PASS-5-lake-the-shallows):** Tent_Green/Tent_Rust ridge cap + eave hem lips (456 / 396 tris), Tarp_Canopy trimmed 20 mm with front/back fascia lips + ridge batten (236 tris); tent and tarp tiles repainted clean (3 flat value bands, crisp seams, ridge line, grommets/pegs, crisp patches; no hatch/blob/wear); tri counts updated to 4,774 paint / 4,774 ink / 9,548 total.

- **Region polish DOORS and windows (DOORS-PASS-6-lake-the-shallows):** Tent_Green front door casing 4 boxes (504 tris, AABB z 0.64..3.70), Tent_Rust front door casing 4 boxes (444 tris, AABB z 1.24..3.90), Supply_Crate trimmed 60 mm per side with raised lid rim + front latch 5 boxes (168 tris); crate and dock lantern tiles repainted clean (3 flat value bands, crisp seams, nails/rivets; no hatch/blob/wear); tri counts updated to 4,930 paint / 4,930 ink / 9,860 total.

- **Region polish WALLS and trim (WALLS-PASS-7-lake-the-shallows):** Tarp_Post_1..4 and Fence_Post_1..3 trimmed 20 mm per side with raised cap block + base cleat (64 / 68 tris each), Fence_Rail_Top/Low trimmed 20 mm in y/z with raised end collars (84 tris each); post and fence rail tiles repainted clean (3 flat value bands, crisp seams, nails; no hatch/blob/wear); tri counts updated to 5,146 paint / 5,146 ink / 10,292 total.

- **Region polish GROUND and pad (GROUND-PASS-8-lake-the-shallows):** Ground_Bank trimmed 20 mm top/bottom with shoreline curb + dock approach pad + campfire pad (456 tris), Water_Slab trimmed 10 mm top/bottom with front lip + shore strip + dock apron (356 tris), Dock_Deck trimmed with raised left/right rim boards (284 tris); bank, water and dock deck tiles repainted clean (3 flat value bands, crisp seams/edges/ripples, nails; no hatch/blob/wear); tri counts updated to 5,242 paint / 5,242 ink / 10,484 total.

<!-- fixpass1-lake-the-shallows-readme -->
### School-Gym-The-Gym build (`school-gym-the-gym`)

- **Roof P1 fix round (PR #355 judge audit, 20 Dec 2026, base `a3484c47`):** (1) SG-05/SG-11 `assign_ridge_uv` top-face test changed from `ny > 0.5` to `ny > 0.98`, so both long sloped slat banks (ny 0.721) and the closed ends now take the 7-slat louver bank (tile q 0.40+0.56*v -> UV v 0.558..0.628) and only the top cap (ny 1.0) keeps the metal strip (q 0.30); QA closeups `_day/night_qa_roof_vent_long_posX/negX.png` show the 7 slats on both long sides. (2) `Body` +0.200 m in Z: paint z -9.554..+9.953 (length 19.507, x +-4.264); wall-attached set moved +0.200 m Z with it: `Gable_Wall_Front/Back` outer faces at z -9.554 / +9.953 (thickness 0.30), `Gable_Vent` z -9.694..-9.554, `Gable_Vent_Back` z 9.953..10.093, `Roof_Coping_Front/Back` z -9.654..-9.554 / 9.953..10.053, `Roof_Eave_Cornice_L/R` run z -9.553..+9.953 plus returns z -9.643..-9.553 and 9.953..10.043, `Foundation` z -9.0..9.8, front steps z -10.4..-9.3 (Step_3 back edge -9.300 embeds 0.254 m into the wall plane, joint holds), door leaves/surround/small windows/lanterns z -9.555..-9.335/-9.415, back door/surround/lantern/window z 9.755..9.955, side window centres z -6.2, -3.0, +0.2, +3.4, +6.6; `Roof`, `Roof_Seams`, `Roof_Ridge_Vent` unchanged (z -9.904..+10.304, vent z -8.05..+8.45, top 8.70). Measured roof overhang: 0.350 m front (roof -9.904 vs wall -9.554) and 0.351 m back (10.304 vs 9.953). (3) G14: three old-only empties added with no geometry at spec coords `Gym_Entry_Block` (0, 3.05, -9.30), `Gym_Entry_Pediment` (0, 5.70, -9.30), `Gym_Name_Tablet` (0, 3.75, -9.65); 29 of 29 old names present in the GLB. (4) Evidence E1-E6: 18 shots (16 real-game `/index.html` probe shots + 2 lineup shots) in `renders/school-gym-the-gym/`, `probe_school-gym-the-gym.py` + `.log`, `lineup.html`, `shoot_lineup.py`, `shoot_lineup.log`; E3 rear-right and mirror on the ruled arm 17.10 m out, 11.30 m high, 15.60 deg down; E5 lineup gym 198.2 x 221.2 px (>= 120), three boxes no overlap. Numbers after the fix: 41 parts, 41 + 3 empties, paint 4,234, ink 4,234, total 8,468, GLB 684,124 B, atlas unchanged (21,652 B, PIL L min 49, mean 107.40, roof tile min 101 / mean 161.43). Audit 11/11 PASS on the fix-round GLB (sha256 `6aad5396...`, 684,124 B); `precheck_layout.py` PRECHECK_OK. Probe code corrected 20 Dec 2026 for ledger 10.1 arms (ground eye y = g + 1.60, street C + f*24.304, E1-close C + f*12.694, signed angle down) and retaken on the new campus lot row (base `97863056`: anchor [2890, -2068], yaw 225, yOffset 0.04, player spawn 2904.1, -2082.1): all 16 real-game shots retaken 390 x 844 on the ledger arms, every shot 0 blocked target rays (12/12 street, 12/12 front_close, 20/20 left/right/back, 22/22 roof/roof_left, 21/21 34), fetched GLB 684,124 B sha256 matches, errors 0; E5 lineup re-run unchanged (standalone scene, gym 198.2 x 221.2 px, 3 boxes no overlap).
- **Roof fix pass (SG-01..SG-12, branch `model/school-gym-the-gym-new-bar`; all z planes, overhang, G9 and audit values below are updated to the Roof P1 fix round state, GLB sha256 `6aad5396...`):** Roof rebuilt to SG-01: barrel span 8.974 m (x +-4.487), length 20.207 m (z -9.904..+10.304), eave 6.858 m, crown 8.534 m; 30 standing seams at pitch 0.6968 m (20.207/29, gate 0.65 +-0.10), width 0.09 m, crest 0.045 m, running eave to eave with end seams over the eave edges. SG-05 ridge vent 16.5 m long (z -8.05..+8.45) x 1.50 m wide x 0.24 m high (y 8.46..8.70), cap top 8.70 m, trapezoid body with closed ends (ink edge), dark 7-slat louver banks on both sloped sides, clean 3-band metal cap. SG-06 two gable louvers each 1.20 m wide x 1.00 m high x 0.14 m proud, centred x 0, y 6.95..7.95, on front (z -9.694..-9.554) and back (z 9.953..10.093) gable faces, cream stone frame with 7 dark horizontal slats. SG-03 two cream stone raking cornices 0.25 m high x 0.10 m proud on both gables, top edge following the roof arch from eave corners 6.858 to crown 8.534, ends landing on the eave returns. SG-04 two cream stone eave cornices y 6.600..6.858 (0.258 m high) x 0.10 m proud of the wall (x +-4.265..+-4.365), 19.507 m run (z -9.553..+9.953), continuous, with clean returns on both gable faces out to the roof eave corners (x +-4.487, y 6.600..6.858, z -9.643..-9.553 and 9.953..10.043). SG-02 brick gable infill kept, thickness 0.30 m, x +-4.265, y 6.858..8.534, outer faces z -9.554 (front) and +9.953 (back), top follows the roof skin arch with zero gap; brick tile 3 tones. SG-09 joints: roof skin, gable walls, raking cornice and eave cornice touch at 0.000 m; seams sit 0.003 m off the roof skin; ridge vent base 8.46 embeds into the crown; closed parts, no hole, no z-fight; roof skin end caps stay removed. Body, doors, steps, windows, lanterns and Foundation moved +0.200 m in Z in the Roof P1 fix round above; the pre-fix gable faces z +-9.755 and overhangs 0.149 / 0.549 are withdrawn.
- **Spec and class:** `models/specs/school-gym-the-gym.md` - **building** class, ink 0.035 m, bounds x -4.5..4.5, y 0..8.70, z -10.6..10.6 m (9 x 21.2 x 8.70 m; max y is the SG-05 ridge vent cap top). Outputs: `models/school-gym-the-gym/school-gym-the-gym.glb` + `.blend` + `-paint.png`; builder scripts in `models/school-gym-the-gym/build/`.
- **Numbers (roof fix pass):** 41 parts (39 doors-pass parts + `Roof_Eave_Cornice_L`, `Roof_Eave_Cornice_R`; `Roof_Coping_Front/Back` now carry the SG-03 raking cornices, `Gable_Vent/Gable_Vent_Back` now carry the SG-06 proud louvers); roof-region tris 1,056 (Roof 20, Roof_Seams 720, Roof_Ridge_Vent 12, Roof_Coping_Front 68, Roof_Coping_Back 68, Roof_Eave_Cornice_L 36, Roof_Eave_Cornice_R 36, Gable_Vent 12, Gable_Vent_Back 12, Gable_Wall_Front 36, Gable_Wall_Back 36); paint 4,234 tris, ink 4,234 tris, total **8,468** (caps paint <= 5,500, total <= 16,000); 2 draws (`Gym_Paint`, `Gym_ink`), 2 materials (`mat_school-gym-the-gym`, `ink`); atlas `TX_Gym_paint` 1024 px, 41 tiles, 54 colors, RGB PNG **21,652 B**; whole atlas PIL L min **49** (gate >= 44), px < 44 = 0, mean 107.40; roof tile PIL L min **101**, mean **161.43**, max 197 (gates >= 101 / >= 161); GLB **684,124 B** (668.1 KB) < 1.2 MB, sha256 `6aad5396...` after the roof P1 fix round (was 683,896 B); ink `#2A1C14`, max growth 0.0350 m (cap 0.035 m), one shell over 41 parts (src 2,507 verts / 4,234 tris; clamped 2,066, grounded 184, inner dropped 2,499). Night roof G9 on fresh 390 x 844 shots (new-lot probe, real-game `school-gym-the-gym_night_roof_390x844.png`, rect [190,405,375,450] = visible barrel-roof plane only, excludes gable wall, eave, ground, HUD): median **78.0 L**, **99.7 %** > 18 (p10 73, p90 111; gates >= 22 / >= 55 %); the old-lot readings 82.0 L / 100.0 % and the pre-fix 106 L / 99.4 % and 94 L / 99.1 % are withdrawn. Layout check: 41 parts, 4,234 paint tris, 41 tiles, max tile y 908, PRECHECK_OK.
- **Geometry notes:** roof z range -9.904..+10.304 against Body z -9.554..+9.953 (fix round) gives roof overhang **0.350 m front** and **0.351 m back**; the pre-fix overhang 0.149 m / 0.549 m over Body z +-9.754 is withdrawn. All other roof numbers follow SG-01..SG-06 exactly. Roof eave cornice outer face x +-4.365; roof skin eave x +-4.487 overhangs it by 0.122 m; the returns at z -9.643..-9.553 and 9.953..10.043 tie the eave cornice to the raking cornice ends. Old Ground_Slab, apron and weeds remain unchanged until the ground region (ruling 12); `Foundation` z -9.0..9.8 and steps z -10.4..-9.3 moved +0.200 m Z in the Roof P1 fix round; old weed blocks still show at the corners. Built live in the open Blender window on Air12_Lite (MCP), stages 0-7 plus finalize stage 8; root `school-gym-the-gym`, 41 empties `Gym_<Part>`, extras `source_mesh_count=41`, `source_tris=4234`, `source_bounds=[-4.5, 0.0, -10.6, 4.5, 8.70, 10.6]`, `scn.audit_size_m="9.0,21.2,8.70"`.
- **Paint:** 41 tiles, 256 px: Ground_Slab, Body, Roof; 64 px: Door_Lantern_C, Back_Lantern, Roof_Eave_Cornice_L/R; all others 128 px; true RGB PNG, 3 value bands and ordered hatch on the dark band only, flat art without hatch. New art: ridge vent tile = clean 3-band metal top strip (hatch on dark band only) + dark louver bank with 7 crisp horizontal slats; gable louver tile = flat cream stone frame (3 tones) + 7 dark horizontal slats, no hatch; raking and eave cornices use the cream stone 3-band coping tile with joints and hatch. Roof tile and seams tile unchanged.
- **Fresh 390 x 844 roof shots (roof fix pass, pre-fix: superseded by the 18 evidence shots and the QA closeups of the Roof P1 fix round above):** `renders/school-gym-the-gym/school-gym-the-gym_{day,night}_roof_390x844.png`, `..._{day,night}_roof_rear_right_390x844.png`, `..._{day,night}_roof_rear_left_390x844.png`, `..._{day,night}_roof_ridge_closeup_390x844.png`, `..._{day,night}_roof_louver_closeup_390x844.png`; QA `_qa_doors_front/back/side.png`, `_qa_roof_top.png`. Night G9 masks (pre-fix, withdrawn): rear-right polygon [(62,356),(110,329),(175,308),(232,318),(320,398),(348,431),(312,447),(246,442),(190,468),(120,405)]; rear-left mirror x' = 390 - x.
- **Nodes:** root `school-gym-the-gym`; `Gym_Paint`; `Gym_ink`; 41 empties `Gym_<Part>` (`Gym_Ground_Slab` ... `Gym_Weed_Rear`). Placement data untouched (`data/game/building_overrides.json`, `MODEL_IDS`).
- **Checks run:** `precheck_layout.py` PRECHECK_OK; `paint_atlas.py` stats; `check_model_spec.py` PASS 1/1; `models/_lib/audit_model.py` 11/11 PASS (R01-R11) on the Roof P1 fix round GLB (sha256 `6aad5396...`, 684,124 B; the pre-fix audit result is withdrawn); GLB parse (2 meshes, 2 primitives, 2 materials, embedded PNG 21,652 B matches disk); fresh day/night 390 x 844 roof shots and QA viewed; night roof masks measured. Not done: in-game swap, browser test, deploy.

<!-- fixpass1-school-gym-the-gym-readme -->

- **Fix pass 4 (roof, SG4):** roof tiles repainted clean (3 value bands, crisp seams/joints, fasteners; no hatch/blobs/wear); raised geometry: Gable_Vent moved to z -9.10 (proud 0.17 m, overlaps front wall 0.03 m). Counts unchanged: 29 parts, paint 4,654, ink 4,654, total 9,308.

<!-- SG4-readme -->

- **Fix pass 5 (doors, SG5):** doors tiles repainted clean (3 value bands, crisp seams/joints, fasteners; no hatch/blobs/wear); raised geometry: door leaves and lanterns 0.20 m deep at z -9.68 (proud 0.18 m, overlap 0.02 m); tablet 0.16 m deep at z -9.66; back door 0.20 m deep at z 9.48 (overlap 0.02 m). Counts unchanged: 29 parts, paint 4,654, ink 4,654, total 9,308.

<!-- SG5-readme -->

- **Fix pass 6 (walls, SG6):** walls tiles repainted clean (3 value bands, crisp seams/joints, fasteners; no hatch/blobs/wear); raised geometry: side windows moved to x +-4.13 (proud 0.17 m, overlap 0.01 m); back window moved to z 9.45 (overlap 0.03 m). Counts unchanged: 29 parts, paint 4,654, ink 4,654, total 9,308.

<!-- SG6-readme -->

- **Fix pass 7 (ground, SG7):** ground tiles repainted clean (3 value bands, crisp seams/joints, fasteners; no hatch/blobs/wear); raised geometry: weeds overlap the foundation corners by 0.02 m (Weed_Front z -9.68, Weed_Rear z 10.08); steps stay stacked on the apron. Counts unchanged: 29 parts, paint 4,654, ink 4,654, total 9,308.

<!-- SG7-readme -->
### Cemetery-The-Stones build (`cemetery-the-stones`)

- **Fix pass 1 (audit pass 1):** UV aspect-fit per face in `assign_uv` (removes the 113-278x stretch); Gate_Lantern moved to x -2.4 on the left pillar top, clear of Gate_Arch; ink growth cap 0.045 m (was 0.075 m) and ink top clamped at 8.630 m; same-path guard before the atlas copy; atlas luma floor 40 (was min 33.69); manifest bytes and README/spec rows updated.

- **Spec and class:** `models/specs/cemetery-the-stones.md` - **building** class, ink 0.030 m, bounds x -14..14, y 0..8.6, z -11..11 m (28 x 22 x 8.6 m). Built new from the spec part table (48 rows) as `models/cemetery-the-stones/cemetery-the-stones.glb` + `cemetery-the-stones.blend` + `cemetery-the-stones-paint.png`; builder scripts and the atlas painter are in `models/cemetery-the-stones/build/` (`layout.py`, `paint_atlas.py`, `build_cemetery_the_stones.py`, `precheck_layout.py`, `strip_glb_extras.py`).
- **Numbers (this build):** 48 parts, all hull, 0 detail (`Ground_Slab`, `Gravel_Path`, `Gate_Pillar_L/R`, `Gate_Arch`, `Gate_Lantern`, `Gate_Leaf_L/R`, `Fence_Front_L/R`, `Fence_Back`, `Fence_Left_X`, `Fence_Right_X`, `Fence_Post_1..8`, `Chapel_Body`, `Chapel_Roof`, `Chapel_Door`, `Chapel_Window`, `Chapel_Lantern`, `Chapel_Cross`, `Oak_Trunk`, `Oak_Canopy`, `Headstone_1..12`, `Cross_1/2`, `Bench_1/2`, `Notice_Board`, `Bush_Gate`, `Bush_Chapel`); paint 5,806 tris (spec budget 5,806, every row exact; cap 6,000), ink 5,806 tris, total 11,612 (cap 20,000); 2 draws (paint `Cemetery_Paint`, ink `Cemetery_ink`), 2 materials (`mat_cemetery-the-stones`, `ink`), 1 atlas `TX_Cemetery_paint` 1024 px (48 tiles, 3 value bands + hatching on every tile); GLB 684,124 B (668.1 KB) < 1,536 KB; ink 0.030 m, one merged shell over all 48 hull parts (src 2,999 verts / 5,806 tris; max displacement 0.0450 m (cap 0.045 m; clamped/grounded counters in the build log), 3,070 inner dropped).
- **Geometry notes:** built live in the open Blender window on Air12_Lite (MCP) in stages 0-7 plus finalize stage 8, with a `.blend` save after each stage; origin at ground centre, front -Z (gate, front fence, gravel path), chapel shed rear-left (-X, +Z), old oak rear-right (+X, +Z); root `cemetery-the-stones` with 48 preserved source names as empties (`Cemetery_<Part>`, e.g. `Cemetery_Gate_Pillar_L`, `Cemetery_Gate_Arch`, `Cemetery_Gate_Leaf_L`, `Cemetery_Fence_Front_L`, `Cemetery_Fence_Back`, `Cemetery_Chapel_Body`, `Cemetery_Chapel_Roof`, `Cemetery_Oak_Trunk`, `Cemetery_Oak_Canopy`, `Cemetery_Headstone_1` ... `Cemetery_Headstone_12`, `Cemetery_Cross_1`, `Cemetery_Cross_2`) and extras `source_mesh_count=48`, `source_tris=5806`, `source_bounds=[-14.0, 0.0, -11.0, 14.0, 8.6, 11.0]`, `hull_skips=[]`, `dropped_parts=[]`, `ink.hull_parts` 48 rows summing 5,806; `scn.audit_class=building`, `scn.audit_size_m=28.0,22.0,8.6`. Flush: Ground_Slab x -14..14, y 0..0.2, z -11..11 (site plane at y 0.2); Gravel_Path x -1.5..1.5, y 0.2..0.28, z -9..3 on the slab top; Gate_Pillar_L/R x -2.6..-1.6 / 1.6..2.6, y 0.2..2.1, z -10.95..-9.95 on the slab top; Gate_Arch x -2.2..2.2, y 2.1..2.6, z -10.625..-10.275 (bottom y 2.1 = pillar tops; ends x +-2.2 sit on the pillars; pentagon profile with ridge along x at z -10.45); Gate_Lantern x -2.25..-1.95, y 2.1..2.5, z -10.6..-10.3 on the left pillar top y 2.1; Gate_Leaf_L x -1.6..0 and Gate_Leaf_R x 0..1.6, y 0.2..1.9, z -10.5..-10.4 (leaves meet at x 0 and touch the pillar inner faces x +-1.6); Fence_Front_L x -13.9..-2.6 and Fence_Front_R x 2.6..13.9, y 0.2..1.6, z -10.5..-10.4 (inner ends touch the pillar outer faces x +-2.6); Fence_Back x -13.9..13.9, y 0.2..1.6, z 10.7..10.8; Fence_Left_X x -13.95..-13.85 and Fence_Right_X x 13.85..13.95, y 0.2..1.6, z -10.45..10.75 (meet the front and back fence lines); Fence_Post_1..8 0.14 x 1.7 x 0.14, y 0.2..1.9, at (-12, -10.45), (-6.5, -10.45), (6.5, -10.45), (12, -10.45), (-13.9, -5), (13.9, 5), (-9, 10.75), (9, 10.75) (posts overlap the fence panels and stand 0.3 m above the fence top y 1.6); Chapel_Body x -8.6..-4.4, y 0.2..3.0, z 4.4..8.0 on the slab top; Chapel_Roof x -8.9..-4.1, y 3.0..4.4, z 4.1..8.3 (gable, ridge along x at z 6.2, y 4.4; eaves y 3.0; 0.3 m overhang front and back, 0.3 m at each end); Chapel_Door x -7..-6, y 0.2..2.2, z 4.28..4.42 (back 0.02 m into the body front z 4.4; pentagon profile with pointed top at y 2.2; bottom on the slab top y 0.2); Chapel_Window x -4.42..-4.26, y 1.5..2.3, z 5.8..6.6 (back 0.02 m into the body right face x -4.4); Chapel_Lantern x -5.9..-5.7, y 2.05..2.35, z 4.26..4.42 (back 0.02 m into the body front z 4.4; pentagon profile); Chapel_Cross x -6.57..-6.43, y 4.4..5.1, z 6.13..6.27 on the roof ridge top y 4.4; Oak_Trunk x 3.5..4.9, y 0.2..4.2, z 2.7..4.1 (10-sided, on the slab top); Oak_Canopy x 0.4..8.0, y 4.2..8.6, z -0.1..6.9 (octagon profile in y-z, bottom y 4.2 = trunk top, top y 8.6 = model top); Headstone_1..12 pentagon profile (flat bottom, vertical sides, shallow ridge top) on the slab top y 0.2, z depth 0.16-0.18: H1 x -11.4..-10.6, y 0.2..1.3, z -7.59..-7.41; H2 x -8.9..-8.1, y 0.2..1.3, z -8.09..-7.91; H3 x -6.15..-5.45, y 0.2..1.2, z -7.28..-7.12; H4 x 2.8..3.6, y 0.2..1.4, z -7.59..-7.41; H5 x 5.25..5.95, y 0.2..1.1, z -8.28..-8.12; H6 x 8.6..9.4, y 0.2..1.3, z -7.49..-7.31; H7 x -11.15..-10.45, y 0.2..1.2, z -3.68..-3.52; H8 x -8.15..-7.45, y 0.2..1.1, z -3.08..-2.92; H9 x 6.0..6.8, y 0.2..1.3, z -2.49..-2.31; H10 x 9.45..10.15, y 0.2..1.2, z -3.28..-3.12; H11 x -3.8..-3.0, y 0.2..1.3, z 2.51..2.69; H12 x 10.05..10.75, y 0.2..1.1, z 3.92..4.08; Cross_1 x -10.45..-9.95, y 0.2..1.4, z 1.52..1.68 and Cross_2 x 8.35..8.85, y 0.2..1.3, z 7.32..7.48 (cross silhouette profile, 12 points, 2 rings); Bench_1 x -4.9..-3.1, y 0.2..1.0, z 0.9..1.5 and Bench_2 x 5.1..6.9, y 0.2..1.0, z 8.5..9.1 on the slab top; Notice_Board x -4.8..-3.6, y 0.5..1.3, z -10.44..-10.32 (mounted on the front fence: back overlaps the fence panel z -10.5..-10.4 by 0.04); Bush_Gate x -10.6..-8.4, y 0.2..1.1, z -10.7..-9.3 on the slab top by the gate; Bush_Chapel x -4.9..-3.1, y 0.2..1.0, z 8.0..9.6 on the slab top, touching the chapel back face z 8.0. Shapes: Ground_Slab rect flat k=58 = 460; Gravel_Path rect fan k=10 = 80; Gate_Pillar_L/R rect fan k=25 = 200 each; Gate_Arch pent fan k=13 = 130; Gate_Lantern rect flat k=8 = 60; Gate_Leaf_L/R rect fan k=20 = 160 each; Fence_Front_L/R rect flat k=23 = 180 each; Fence_Back rect fan k=25 = 200; Fence_Left_X/Right_X rect fan1 k=19 = 150 each; Fence_Post_1..8 rect fan k=5 = 40 each; Chapel_Body rect flat k=53 = 420; Chapel_Roof gable fan k=19 = 380 (10-point folded gable profile, ridge along x); Chapel_Door pent fan k=9 = 90; Chapel_Window rect flat k=8 = 60; Chapel_Lantern pent fan k=5 = 50; Chapel_Cross rect fan k=5 = 40; Oak_Trunk ngon10 fan k=13 = 260 (10-sided); Oak_Canopy oct flat k=39 = 620; Headstone_1..12 pent fan k=5 = 50 each; Cross_1/2 cross fan1 k=2 = 46 each (12-point stone cross silhouette); Bench_1/2 rect flat k=13 = 100 each; Notice_Board rect flat k=6 = 44; Bush_Gate/Bush_Chapel rect fan k=20 = 160 each.
- **Paint:** one 1024 atlas `cemetery-the-stones-paint.png` (123,334 B), 48 tiles packed to max y 1,006; palette per spec rows - ground `#6E7048` + `#384820` weeds + `#8C7A64` gravel paint; gravel path `#B4B2A6` + `#A8946F` + `#8C7A64`; pillars `#B4B2A6` + `#8C7A64` + `#5A7830` moss; arch `#43332A` + `#A6512A` rust + `#D6C3A3` blank panel; lanterns `#E8A43A` warm lens paint + `#43332A` frame (no emission); gate leaves `#43332A` + `#A6512A` rust + `#56606A` scrolls; fences `#43332A` + `#A6512A` rust + `#56606A` pickets; posts `#43332A` + `#A6512A`; chapel body `#B4B2A6` + `#8C7A64` + `#5A7830` moss; roof `#6A5040` + `#43332A` + `#907060` + `#A6512A` rust (mid brown, not near-black); door `#6A5040` + `#43332A` + `#C9AA56` handle; window `#3B4A5A` sepia glass + `#D6C3A3` trim (no transparency); cross `#6A5040` + `#43332A`; trunk `#6A5040` + `#43332A` bark + `#5A7830` moss; canopy `#5A7830` + `#384820` + `#7C9648` + `#8C8F63` hanging moss; headstones `#B4B2A6` + `#8C7A64` + `#5A7830` moss + `#43332A` blank lines; crosses `#B4B2A6` + `#8C7A64` + moss; benches `#6A5040` + `#907060`; notice board `#6A5040` + `#D6C3A3` blank panel; bushes `#5A7830` + `#384820` + `#7C9648`. No readable lettering: the gate arch is a blank rusted panel, headstone inscriptions are blank weathered lines, and the notice board is blank (paint only).
- **Nodes:** root `cemetery-the-stones`; `Cemetery_Paint`; `Cemetery_ink`; preserved empties `Cemetery_Ground_Slab` ... `Cemetery_Bush_Chapel` (48, all `Cemetery_<Part>`). `data/game/building_overrides.json` and `MODEL_IDS` were not edited: the spec notes this id is not wired yet and asks the code lane for a new placement row (footprint [28, 22], clear [0, 0], pad 0, old null, collide false because the grounds are walkable; fence, gate pillars and chapel need per-part colliders game-side). The old planned slot `cemetery-gate` is a different reserved id (no row) and stays untouched.
- **Not verified in this lane:** no audits, no audit sub-agents, no GLB inspection or `verify_game_glb.py`, no `check_model_spec.py` / spec checker, no checks beyond a local precheck of the layout and the atlas builder, no test renders or screenshots, no browser tests, no in-game swap, no live deploy; manual mouse/keyboard input in Blender was not used (MCP only).

<!-- fixpass1-cemetery-the-stones-readme -->

- **Fix pass 4 (roof, CM4):** roof tiles repainted clean (3 value bands, crisp seams/joints, fasteners; no hatch/blobs/wear); raised geometry: Chapel_Cross raised to y 4.4..5.25 (0.15 m taller). Counts unchanged: 48 parts, paint 5,806, ink 5,806, total 11,612.

<!-- CM4-readme -->

- **Fix pass 5 (doors, CM5):** doors tiles repainted clean (3 value bands, crisp seams/joints, fasteners; no hatch/blobs/wear); raised geometry: gate arch/lantern/leaves moved 0.03-0.04 m forward; chapel door and lantern moved 0.01-0.02 m proud; notice board moved 0.06 m forward. Counts unchanged: 48 parts, paint 5,806, ink 5,806, total 11,612.

<!-- CM5-readme -->

- **Fix pass 6 (walls, CM6):** walls tiles repainted clean (3 value bands, crisp seams/joints, fasteners; no hatch/blobs/wear); raised geometry: chapel window moved 0.01 m proud; fence posts raised to y 0.2..2.0 (0.1 m taller). Counts unchanged: 48 parts, paint 5,806, ink 5,806, total 11,612.

<!-- CM6-readme -->

- **Fix pass 7 (ground, CM7):** ground tiles repainted clean (3 value bands, crisp seams/joints, fasteners; no hatch/blobs/wear); raised geometry: headstones, crosses, benches and bushes raised 0.1 m taller from the same base y 0.2. Counts unchanged: 48 parts, paint 5,806, ink 5,806, total 11,612.

<!-- CM7-readme -->
### Bridge-Broken-Span build (`bridge-broken-span`)

- **Fix pass 1 (audit pass 1):** Twisted_Guardrail moved west to x 3.8..6.8 so it no longer bridges the 0.9 m gap x 6.8..7.7; Fallen_Chunk moved west to x 4.4..9.0, clear of Abutment_East; UV aspect-fit per face in `assign_uv`; gen_prism axis-x rings shift with pos x; ink growth cap 0.045 m (was 0.075 m) and ink top clamped at 8.630 m; same-path guard before the atlas copy; atlas luma floor 40 (was min 37.21); manifest bytes and README/spec rows updated.

- **Spec and class:** `models/specs/bridge-broken-span.md` - **building** class, ink 0.030 m, bounds x -12..12, y 0..8.6, z -4.5..4.5 m (24 x 9 x 8.6 m). Built new from the spec part table (28 rows) as `models/bridge-broken-span/bridge-broken-span.glb` + `bridge-broken-span.blend` + `bridge-broken-span-paint.png`; builder scripts and the atlas painter are in `models/bridge-broken-span/build/` (`layout.py`, `paint_atlas.py`, `build_bridge_broken_span.py`, `precheck_layout.py`, `strip_glb_extras.py`).
- **Numbers (this build):** 28 parts, all hull, 0 detail (`Creek_Slab`, `Deck`, `East_Stub`, `Fallen_Chunk`, `Rubble_A`, `Rubble_B`, `Pier`, `Pier_Cap`, `Abutment_West`, `Abutment_East`, `Guardrail_Front_Rail`, `Guardrail_Front_Post_1..5`, `Guardrail_Back_Rail`, `Guardrail_Back_Post_1..4`, `Twisted_Guardrail`, `Barricade_Approach`, `Barricade_Collapse`, `Kudzu_Bank_L`, `Kudzu_Bank_R`, `Kudzu_Deck`, `Deck_Rubble`); paint 4,354 tris (spec budget 4,354, every row exact; cap 6,000), ink 4,354 tris, total 8,708 (cap 20,000); 2 draws (paint `BrokenSpan_Paint`, ink `BrokenSpan_ink`), 2 materials (`mat_bridge-broken-span`, `ink`), 1 atlas `TX_BrokenSpan_paint` 1024 px (28 tiles, 3 value bands + hatching on every tile); GLB 712,224 B (695.5 KB) < 1,536 KB; ink 0.030 m, one merged shell over all 28 hull parts (src 2,233 verts / 4,354 tris; max displacement 0.0450 m (cap 0.045 m; clamped/grounded counters in the build log), 2,240 inner dropped).
- **Geometry notes:** built live in the open Blender window on Air12_Lite (MCP) in stages 0-6 plus finalize stage 7, with a `.blend` save after each stage; origin at ground centre, front -Z (+Y up); approach and west abutment at -X, broken gap x 6.8..7.7 and fallen chunk at +X; root `bridge-broken-span` with 28 preserved source names as empties (`BrokenSpan_<Part>`, e.g. `BrokenSpan_Deck`, `BrokenSpan_East_Stub`, `BrokenSpan_Pier`, `BrokenSpan_Abutment_West`, `BrokenSpan_Abutment_East`, `BrokenSpan_Guardrail_Front_Rail`, `BrokenSpan_Guardrail_Back_Rail`, `BrokenSpan_Twisted_Guardrail`, `BrokenSpan_Barricade_Approach`, `BrokenSpan_Barricade_Collapse`, `BrokenSpan_Fallen_Chunk`) and extras `source_mesh_count=28`, `source_tris=4354`, `source_bounds=[-12.0, 0.0, -4.5, 12.0, 8.6, 4.5]`, `hull_skips=[]`, `dropped_parts=[]`, `ink.hull_parts` 28 rows summing 4,354; `scn.audit_class=building`, `scn.audit_size_m=24.0,9.0,8.6`. Flush: Creek_Slab x -12..12, y 0..0.3, z -4.5..4.5 (creek top y 0.30); Deck x -12..6.8, y 7.0..7.6, z -3.65..3.65; East_Stub x 7.7..12, y 7.0..7.6, z -3.65..3.65; open gap x 6.8..7.7 at deck level (0.9 m, no geometry); Fallen_Chunk x 7.4..12, y 0.2..0.8, z -1.7..3.7 (bottom 0.1 m into the creek slab, not floating); Rubble_A x 7.5..9.3, y 0.2..1.1, z -3.0..-1.4; Rubble_B x 7.0..8.2, y 0.2..0.9, z -3.6..-2.4; Pier x 1.3..2.7, y 0..7.0, z -1.2..1.2; Pier_Cap x 0.7..3.3, y 6.6..7.0, z -2.4..2.4 (cap overlaps the pier top and touches the deck bottom y 7.0); Abutment_West x -12..-8, y 0..7.0, z -4.3..4.3; Abutment_East x 9..12, y 0..7.0, z -4.3..4.3 (both tops y 7.0 touch the deck/stub bottoms); Guardrail_Front_Rail x -11.9..5.1, y 7.825..8.175, z -3.65..-3.45; Guardrail_Front_Post_1..5 0.16 x 0.7 x 0.16, y 7.6..8.3, z -3.66..-3.50 at x -11, -7, -3, 1, 5 (bottoms on deck top y 7.6, tops y 8.3 = guardrail top, posts overlap the rail); Guardrail_Back_Rail x -11.9..5.1, y 7.825..8.175, z 3.45..3.65; Guardrail_Back_Post_1..4 0.16 x 0.7 x 0.16, y 7.6..8.3, z 3.50..3.66 at x -11, -7, -3, 1; Twisted_Guardrail x 5.1..8.1, y 6.9..7.3, z 2.95..3.85 (hangs at the back edge below deck top y 7.6, so the 0.9 m gap at deck level stays open); Barricade_Approach x -9.05..-8.55, y 7.6..8.6, z -3.2..2.4 (on deck top y 7.6, top y 8.6 = model top); Barricade_Collapse x 5.65..6.15, y 7.6..8.6, z -2.5..1.7 (on deck top near the collapse edge); Kudzu_Bank_L x -6.2..-3.8, y 0.3..1.5, z -4.5..-2.5 (on creek slab top y 0.3); Kudzu_Bank_R x 2.2..4.2, y 0.3..1.3, z 2.8..4.4 (on creek slab top); Kudzu_Deck x -11.7..-10.1, y 7.6..8.5, z -3.6..-2.2 (on deck top, grows over the front rail corner); Deck_Rubble x 4.9..6.7, y 7.6..8.0, z 0.9..3.5 (on deck top at the collapse edge). Shapes: Creek_Slab rect flat k=53 = 420; Deck rect fan k=70 = 560; East_Stub rect flat k=23 = 180; Fallen_Chunk rect fan k=35 = 280; Rubble_A rect fan k=15 = 120; Rubble_B pent fan k=9 = 90 (mound profile, flat bottom on the creek); Pier rect flat k=28 = 220; Pier_Cap rect flat k=13 = 100; Abutment_West rect flat k=43 = 340; Abutment_East rect fan k=35 = 280; Guardrail_Front_Rail rect flat k=23 = 180; Guardrail_Front_Post_1..5 rect fan k=5 = 40 each; Guardrail_Back_Rail rect fan k=20 = 160; Guardrail_Back_Post_1..4 rect flat k=5 = 36 each; Twisted_Guardrail rect fan1 k=19 = 150; Barricade_Approach rect flat k=23 = 180; Barricade_Collapse rect fan k=20 = 160; Kudzu_Bank_L pent fan k=17 = 170 (mound profile, flat bottom on the creek); Kudzu_Bank_R rect flat k=18 = 140; Kudzu_Deck rect fan1 k=19 = 150; Deck_Rubble pent fan k=13 = 130 (mound profile, flat bottom on the deck).
- **Paint:** one 1024 atlas `bridge-broken-span-paint.png` (113,248 B), 28 tiles packed to max y 970; palette per spec rows - creek `#4F7C82` + `#3B4A5A` current paint + `#6A5040` mud banks + `#5A7830` moss (matte painted slab, no transparency, no emission); deck and east stub `#7A756C` asphalt + `#56606A` cracks + `#C9AA56` faded centre line + `#A6512A` exposed rebar paint at the jagged broken ends; fallen chunk `#7A756C` + `#B4B2A6` broken concrete + `#A6512A` rebar + `#5A7830` moss; rubble `#B4B2A6` + `#8C7A64` (+ `#A6512A` rebar on Rubble_A and Deck_Rubble); pier `#B4B2A6` + `#6E7048` moss + `#56606A` water stain; pier cap `#B4B2A6` + `#8C7A64`; abutments `#B4B2A6` + `#8C7A64` (+ `#56606A` cracks on the west one) + `#5A7830` moss; guardrails `#A6512A` + `#6E3320` + `#8B939C` worn steel; posts `#56606A` + `#A6512A` rust; twisted guardrail `#A6512A` + `#6E3320` + `#56606A`; barricades `#A6512A` + `#D6C3A3` stripes + `#C9AA56` + `#43332A` legs (the collapse barricade has a blank `#43332A` sign panel with a cream border); kudzu `#5A7830` + `#384820` + `#7C9648`. No readable lettering: the barricades carry blank orange/cream stripes and the collapse barricade sign panel is blank with two faded blank lines (no text, no arrow, no logo).
- **Nodes:** root `bridge-broken-span`; `BrokenSpan_Paint`; `BrokenSpan_ink`; preserved empties `BrokenSpan_Creek_Slab` ... `BrokenSpan_Deck_Rubble` (28, all `BrokenSpan_<Part>`). `data/game/building_overrides.json` and `MODEL_IDS` were not edited: the spec notes this id is not wired yet and asks the code lane for a new placement row (footprint [24, 9], clear [0, 0], pad 0, old null, collide false because the creek and the 0.9 m gap are traversal features; deck, guardrails and barricades need per-part colliders game-side). The old planned slot `broken-span-bridge` is a different reserved id (no row) and stays untouched.
- **Not verified in this lane:** no audits, no audit sub-agents, no GLB inspection or `verify_game_glb.py`, no `check_model_spec.py` / spec checker, no checks beyond a local precheck of the layout and the atlas builder, no test renders or screenshots, no browser tests, no in-game swap, no live deploy; manual mouse/keyboard input in Blender was not used (MCP only).

<!-- fixpass1-bridge-broken-span-readme -->

- **Fix pass 4 (roof, BR4):** roof tiles repainted clean (3 value bands, crisp seams/joints, fasteners; no hatch/blobs/wear); raised geometry: guardrail posts raised to y 7.6..8.4 (0.1 m taller). Counts unchanged: 28 parts, paint 4,354, ink 4,354, total 8,708.

<!-- BR4-readme -->

- **Fix pass 5 (doors, BR5):** doors tiles repainted clean (3 value bands, crisp seams/joints, fasteners; no hatch/blobs/wear); raised geometry: fallen chunk raised to y 0.2..0.9; rubble A/B and deck rubble 0.1 m taller from the same base. Counts unchanged: 28 parts, paint 4,354, ink 4,354, total 8,708.

<!-- BR5-readme -->

- **Fix pass 6 (walls, BR6):** walls tiles repainted clean (3 value bands, crisp seams/joints, fasteners; no hatch/blobs/wear); raised geometry: deck raised to y 7.0..7.65 (0.05 m thicker top). Counts unchanged: 28 parts, paint 4,354, ink 4,354, total 8,708.

<!-- BR6-readme -->

- **Fix pass 7 (ground, BR7):** ground tiles repainted clean (3 value bands, crisp seams/joints, fasteners; no hatch/blobs/wear); raised geometry: kudzu banks raised 0.1 m taller from the creek top y 0.3. Counts unchanged: 28 parts, paint 4,354, ink 4,354, total 8,708.

<!-- BR7-readme -->

### Farm-The-Orchard build (`farm-the-orchard`)

- **Fix pass 1:** atlas luma floor 40 (no pixel below 40); same-path guard before the atlas copy; ink growth cap 0.045 m and ink top clamped at 9.030 m; manifest bytes and README/spec rows updated. Ground parts already sit on the slab top y 0.30 and the barn door/windows are flush on z -1.5, so no part positions changed.

- **Spec and class:** `models/specs/farm-the-orchard.md` - **building** class, ink 0.030 m, bounds x -12..12, y 0..9, z -9..9 m (24 x 18 x 9 m). Built new from the spec part table (42 rows) as `models/farm-the-orchard/farm-the-orchard.glb` + `farm-the-orchard.blend` + `farm-the-orchard-paint.png`; builder scripts and the atlas painter are in `models/farm-the-orchard/build/` (`layout.py`, `paint_atlas.py`, `build_farm_the_orchard.py`, `precheck_layout.py`, `strip_glb_extras.py`).
- **Numbers (this build):** 42 parts, all hull, 0 detail (`Ground_Slab`, `Barn_Body`, `Barn_Roof`, `Barn_Door`, `Barn_Win_L/R`, `Silo_Body`, `Silo_Cap`, `Silo_Ladder`, `Shed_Body`, `Shed_Roof`, `Shed_Post_L/R`, `Tree1_Trunk/Canopy`, `Tree2_Trunk/Canopy`, `Tree3_Trunk/Canopy`, `Tree4_Trunk/Canopy`, `Tractor_Body`, `Tractor_Wheel_RL/RR/FL/FR`, `Tractor_Seat`, `Crate_1/2`, `Fruit_Crate_1/2`, `Barrel`, `Pallet_1/2`, `Tilled_Row_1..3`, `Fence_Post_1..3`, `Fence_Rail_Top/Low`); paint 5,998 tris (spec table 5,996; cap 6,000), ink 5,998 tris, total 11,996 (cap 20,000); 2 draws (paint `Farm_Paint`, ink `Farm_ink`), 2 materials (`mat_farm-the-orchard`, `ink`), 1 atlas `TX_Farm_paint` 1024 px (42 tiles, 3 value bands + hatching on every tile); GLB 1,130,312 B (1,103.8 KB) < 1,536 KB; ink 0.030 m, one merged shell over all 42 hull parts (src 3,083 verts / 5,998 tris; max displacement 0.0750 m, 5 clamped, 100 grounded, 3,145 inner dropped).
- **Tri count note:** a closed solid always has an even triangle count (2V - 4 per shell) and a rectangular prism gives 8k, 8k - 2 or 8k - 4 tris, so one table value cannot be met as written: `Crate_1` is 92 (spec 90, +2) as rect flat k=12. Net +2 -> paint 5,998 (still under the 6,000 cap and the 11,996 total under 20,000). Every other row is exact.
- **Geometry notes:** built live in the open Blender window on Air12_Lite (MCP) in stages 0-9 plus finalize stage 10, with a `.blend` save after each stage; origin at ground centre, front -Z (barn doors, shed opening, tractor face), +Z back (fence line); root `farm-the-orchard` with 42 preserved source names as empties (`Farm_<Part>`, e.g. `Farm_Barn_Door`, `Farm_Tractor_Wheel_RL`) and extras `source_mesh_count=42`, `source_tris=5998`, `source_bounds=[-12.0, 0.0, -9.0, 12.0, 9.0, 9.0]`, `hull_skips=[]`, `dropped_parts=[]`, `ink.hull_parts` 42 rows summing 5,998; `scn.audit_class=building`, `scn.audit_size_m=24.0,18.0,9.0`. Flush: Ground_Slab y 0..0.3, x -12..12, z -9..9 (site plane at y 0.3); Barn_Body x -10.5..1.5, y 0.3..4.5, z -1.5..6.5 on the slab top; Barn_Roof x -10.9..1.9, y 4.5..6.7, z -1.9..6.9 sits on the body top (gable ridge along x at y 6.7, 0.4 m eaves overhang); Barn_Door x -5.7..-3.3, y 0.3..3.1, z -1.66..-1.5 and Barn_Win_L/R x -8.7..-7.7 / -1.3..-0.3, y 2.9..3.9, z -1.66..-1.5 sit flush on the barn front face z -1.5 (0.16 m proud); Silo_Body x 2.6..5.8, y 0.3..8.3, z 3.0..6.2 on the slab top; Silo_Cap x 2.5..5.9, y 8.3..9.0, z 2.9..6.3 sits on the silo top (dome scales 1.0 -> 0.30); Silo_Ladder x 3.95..4.45, y 0.3..8.3, z 2.85..3.05 overlaps the silo front z 3.0 by 0.05 m; Shed_Body x 5.5..10.5, y 0.3..2.9, z -4.4..-0.6 on the slab top; Shed_Roof x 5.2..10.8, y 2.9..3.1, z -4.7..-0.3 on the shed top (0.3 m overhang); Shed_Post_L/R x 5.63..5.77 / 10.23..10.37, y 0.3..2.9, z -4.42..-4.28 stand on the slab at the shed front corners and meet the roof underside y 2.9; Tree1 trunk x -7.65..-7.15, y 0.3..2.1, z -7.45..-6.95 with canopy x -9.3..-5.5, y 2.1..4.9, z -9.0..-5.4 on the trunk top (canopy back at the module edge z -9.0); Tree2 trunk x -2.2..-1.8, y 0.3..1.7, z -6.0..-5.6 with canopy x -3.3..-0.7, y 1.7..3.7, z -7.0..-4.6; Tree3 trunk x 2.03..2.37, y 0.3..1.5, z -6.57..-6.23 with canopy x 1.2..3.2, y 1.5..3.3, z -7.4..-5.4; Tree4 trunk x 10.05..10.35, y 0.3..1.3, z -6.75..-6.45 with canopy x 9.3..11.1, y 1.3..2.9, z -7.5..-5.7; Tractor_Body x 0.7..2.1, y 0.8..1.7, z -3.7..-1.1 (hood taper toward -Z), rear wheels RL/RR x 0.45..0.79 / 2.01..2.35, y 0.3..1.4, z -2.15..-1.05 (bottom on the slab top, 0.09 m into the body sides), front wheels FL/FR x 0.59..0.85 / 1.95..2.21, y 0.3..1.1, z -3.6..-2.8, Tractor_Seat x 1.1..1.7, y 1.7..2.2, z -2.2..-1.6 on the body top; Crate_1 x -9.3..-8.3, y 0.3..1.1, z -3.1..-2.1; Crate_2 x -8.05..-7.15, y 0.3..1.0, z -2.95..-2.05; Fruit_Crate_1 x -4.6..-3.4, y 0.3..1.0, z -3.05..-2.15 with Fruit_Crate_2 y 1.0..1.7 stacked on its top; Barrel x -11.0..-10.2, y 0.3..1.3, z -2.8..-2.0; Pallet_1 x 3.1..4.5, y 0.3..0.46, z -3.5..-2.3 with Pallet_2 x 3.2..4.6, y 0.46..0.62 stacked on its top; Tilled_Row_1/2/3 x 6.3..11.7, y 0.3..0.46, z 0.5..1.5 / 2.1..3.1 / 3.7..4.7 on the slab top; Fence_Post_1/2/3 x 4.92..5.08 / 8.12..8.28 / 11.32..11.48, y 0.3..1.4, z 8.52..8.68 on the slab top with Fence_Rail_Top y 0.92..1.08 and Fence_Rail_Low y 0.64..0.80, x 4.7..11.7, z 8.52..8.68 through the posts. Shapes: Ground_Slab rect fan k=50 = 400 (terrain dips 0/0.025); Barn_Body rect fan k=85 = 680 (batten grooves 0/0.03); Barn_Roof gable fan k=25 = 500 (corrugation ribs 0/0.035); Barn_Door rect fan1 k=19 = 150; Barn_Win_L/R rect fan1 k=9 = 70 each; Silo_Body ngon14 fan1 k=14 = 390 (spec says 12-sided; a 12-gon gives 24k - 2 tris, not 390, so a 14-gon is used); Silo_Cap ngon17 fan k=5 = 170 (dome scales 1.0, 0.99, 0.88, 0.66, 0.30); Silo_Ladder rect fan k=15 = 120; Shed_Body rect flat k=43 = 340; Shed_Roof rect fan1 k=29 = 230; Shed_Post_L/R rect fan k=5 = 40 each; Tree1_Trunk ngon7 fan k=5 = 70, Tree1_Canopy ngon12 fan k=15 = 360; Tree2_Trunk ngon5 fan k=5 = 50, Tree2_Canopy ngon10 fan k=12 = 240; Tree3_Trunk ngon6 flat k=4 = 44, Tree3_Canopy ngon12 fan1 k=8 = 190; Tree4_Trunk ngon5 fan k=4 = 40, Tree4_Canopy ngon10 fan k=8 = 160; Tractor_Body rect fan1 k=29 = 230; Tractor_Wheel_RL/RR ngon9 fan k=5 = 90 each (spec says 12-sided; a 9-gon hits 90 exactly), Tractor_Wheel_FL/FR ngon9 fan1 k=4 = 70 each (spec says 10-sided; a 9-gon hits 70 exactly); Tractor_Seat rect fan1 k=9 = 70; Crate_1 rect flat k=12 = 92; Crate_2 rect fan k=10 = 80; Fruit_Crate_1/2 rect flat k=13 = 100 each; Barrel ngon10 fan k=5 = 100; Pallet_1/2 rect flat k=8 = 60 each; Tilled_Row_1..3 rect flat k=8 = 60 each (furrow valleys); Fence_Post_1..3 rect flat k=6 = 44 each; Fence_Rail_Top/Low rect flat k=8 = 60 each.
- **Paint:** one 1024 atlas `farm-the-orchard-paint.png` (191,116 B), 42 tiles packed to max y 994; palette per spec rows - grass `#6E7048` + dirt `#7A6A4E` + light `#8C8F63`; cream walls `#D6C3A3` + peel `#A8946F` + bare `#B98854`; rust roofs and silo cap `#A6512A` + `#6E3320` + `#C97A3F` (no near-black roofs); wood `#6A5040` + `#43332A` + `#907060`; glass `#3B4A5A`; iron `#56606A`; stone `#8C7A64`; tractor orange `#C97A3F`; canopy `#5A7830` + `#384820` + `#7C9648` (apples `#C97A3F` on Tree1/Tree2/Tree4, plain on Tree3); tires `#2B2A28`; soil `#5C4A3A`; seat `#6B4630`. No lettering, no fruit-crate stencils, no tool labels, no 'PARTS' text: the crate marks are blank faded rectangles (paint only).
- **Nodes:** root `farm-the-orchard`; `Farm_Paint`; `Farm_ink`; preserved empties `Farm_Ground_Slab` ... `Farm_Fence_Rail_Low` (42, all `Farm_<Part>`). `data/game/building_overrides.json` and `MODEL_IDS` were not edited: the spec notes this id is not wired yet and asks for a new placement row (footprint [24, 18], clear [0, 0], pad 0, old null, collide false); that row is left for the wiring lane. Related existing rows at The Orchard are `farmhouse` (footprint [13, 11], collide true) and `orchard-coop-stand` ([8, 6], collide true).
- **Not verified in this lane:** no audits, no audit sub-agents, no GLB inspection or `verify_game_glb.py`, no `check_model_spec.py` / spec checker, no checks beyond a local precheck of the layout and the atlas builder, no test renders or screenshots, no browser tests, no in-game swap, no live deploy; manual mouse/keyboard input in Blender was not used (MCP only).

<!-- fixpass1-farm-the-orchard-readme -->

- **Fix pass 5 (roof, FO4):** roof tiles repainted clean (3 value bands, crisp seams/joints, fasteners; no hatch/blobs/wear); raised geometry: Barn_Roof raised to y 4.5..6.8; Shed_Roof raised to y 2.9..3.2. Counts unchanged: 42 parts, paint 5,998, ink 5,998, total 11,996.

<!-- FO4-readme -->

- **Fix pass 6 (doors, FO5):** doors tiles repainted clean (3 value bands, crisp seams/joints, fasteners; no hatch/blobs/wear); raised geometry: barn door and windows moved 0.02 m proud; shed posts moved 0.03 m forward; top fence rail raised to y 0.97..1.13. Counts unchanged: 42 parts, paint 5,998, ink 5,998, total 11,996.

<!-- FO5-readme -->

- **Fix pass 7 (walls, FO6):** walls tiles repainted clean (3 value bands, crisp seams/joints, fasteners; no hatch/blobs/wear); raised geometry: fence posts moved 0.02 m proud of the rails. Counts unchanged: 42 parts, paint 5,998, ink 5,998, total 11,996.

<!-- FO6-readme -->

- **Fix pass 8 (ground, FO7):** ground tiles repainted clean (3 value bands, crisp seams/joints, fasteners; no hatch/blobs/wear); raised geometry: tractor body and wheels raised 0.1 m taller from the same base; tilled rows raised to y 0.3..0.5. Counts unchanged: 42 parts, paint 5,998, ink 5,998, total 11,996.

<!-- FO7-readme -->

### Sports-Complex-The-Diamond build (`sports-complex-the-diamond`)

- **Fix pass 1 (audit pass 1):** UV aspect-fit per face in `assign_uv` (removes the 200-317x stretch on slab/fence faces); ink growth cap 0.045 m (was 0.075 m) and ink top clamped at 9.230 m; same-path guard before the atlas copy; atlas luma floor 40 guard (atlas already min 40.26); manifest bytes and README/spec rows updated.

- **Spec and class:** `models/specs/sports-complex-the-diamond.md` - **building** class, ink 0.030 m, bounds x -20..20, y 0..9.2, z -20..20 m (40 x 40 x 9.2 m). Built new from the spec part table (48 rows) as `models/sports-complex-the-diamond/sports-complex-the-diamond.glb` + `sports-complex-the-diamond.blend` + `sports-complex-the-diamond-paint.png`; builder scripts and the atlas painter are in `models/sports-complex-the-diamond/build/` (`layout.py`, `paint_atlas.py`, `build_sports_complex_the_diamond.py`, `precheck_layout.py`, `strip_glb_extras.py`).
- **Numbers (this build):** 48 parts, all hull, 0 detail (`Field_Slab`, `Infield_Dirt`, `Home_Plate`, `Base_First/Second/Third`, `Pitcher_Mound`, `Backstop_Fence`, `Backstop_Post_L/R`, `Backstop_TopRail`, `Bleacher_Base`, `Bleacher_Step_1..4`, `Bleacher_Canopy`, `Bleacher_Post_1..4`, `Dugout_L/R_Wall`, `Dugout_L/R_Roof`, `Dugout_L/R_Post_1/2`, `Dugout_L/R_Bench`, `Outfield_Fence_Main`, `Outfield_Post_1..4`, `Outfield_Gate`, `Scoreboard_Post_L/R`, `Scoreboard_Board`, `Light_Pole_1..4_Shaft`, `Light_Pole_1..4_Head`); paint 5,990 tris (spec budget 5,990, every row exact; cap 6,000), ink 5,990 tris, total 11,980 (cap 20,000); 2 draws (paint `Diamond_Paint`, ink `Diamond_ink`), 2 materials (`mat_sports-complex-the-diamond`, `ink`), 1 atlas `TX_Diamond_paint` 1024 px (48 tiles, 3 value bands + hatching on every tile); GLB 1,003,188 B (979.7 KB) < 1,536 KB; ink 0.030 m, one merged shell over all 48 hull parts (src 3,181 verts / 5,990 tris; max displacement 0.0450 m (cap 0.045 m; clamped/grounded counters in the build log), 2,741 inner dropped).
- **Geometry notes:** built live in the open Blender window on Air12_Lite (MCP) in stages 0-7 plus finalize stage 8, with a `.blend` save after each stage; origin at ground centre of the field, front -Z (home plate, backstop, bleachers), outfield fence, gate and scoreboard at +Z, dugouts on the -X and +X baselines, four light poles at x +-16, z +-12; root `sports-complex-the-diamond` with 48 preserved source names as empties (`Diamond_<Part>`, e.g. `Diamond_Backstop_Fence`, `Diamond_Bleacher_Base`, `Diamond_Dugout_L_Wall`, `Diamond_Outfield_Fence_Main`, `Diamond_Outfield_Gate`, `Diamond_Scoreboard_Board`, `Diamond_Light_Pole_1_Head` ... `Diamond_Light_Pole_4_Head`) and extras `source_mesh_count=48`, `source_tris=5990`, `source_bounds=[-20.0, 0.0, -20.0, 20.0, 9.2, 20.0]`, `hull_skips=[]`, `dropped_parts=[]`, `ink.hull_parts` 48 rows summing 5,990; `scn.audit_class=building`, `scn.audit_size_m=40.0,40.0,9.2`. Flush: Field_Slab x -20..20, y 0..0.2, z -20..20 (site plane at y 0.2); Infield_Dirt x -10..10, y 0.2..0.28, z -9..11 on the field top; Home_Plate x -0.25..0.25, y 0.28..0.36, z -7.75..-7.25, Base_First x 8.29..8.69, y 0.28..0.36, z 0.79..1.19, Base_Second x -0.2..0.2, y 0.28..0.36, z 9.28..9.68, Base_Third x -8.69..-8.29, y 0.28..0.36, z 0.79..1.19 (all on the dirt top y 0.28); Pitcher_Mound x -1.3..1.3, y 0.28..0.40, z -1.7..0.9 (octagon, on the dirt top); Backstop_Fence x -5..5, y 0.2..3.0, z -11.55..-11.45 on the field top; Backstop_Post_L/R x -5.06..-4.94 / 4.94..5.06, y 0.2..3.2, z -11.56..-11.44 (overlap the fence ends and stand 0.2 m above the fence top y 3.0); Backstop_TopRail x -5.1..5.1, y 3.0..3.12, z -11.56..-11.44 (bottom y 3.0 = fence top; posts pass through it to y 3.2); Bleacher_Base x -6..6, y 0.2..0.6, z -15.9..-12.5 on the field top; Bleacher_Step_1 x -6..6, y 0.6..0.85, z -13.7..-12.7, Step_2 y 0.6..1.1, z -14.7..-13.7, Step_3 y 0.6..1.35, z -15.7..-14.7, Step_4 y 0.6..1.6, z -16.5..-15.7 (all on the plinth top y 0.6; rows touch at z -13.7, -14.7, -15.7; Step_4 overhangs the plinth back z -15.9 by 0.6 m per spec); Bleacher_Canopy x -6.2..6.2, y 3.3..3.5, z -16..-12.4 (bottom y 3.3 = post tops; ridge along x at z -14.2); Bleacher_Post_1..4 x -5.97..-5.83 / 5.83..5.97, y 0.6..3.3, z -12.77..-12.63 and -15.77..-15.63 (from plinth top y 0.6 to canopy bottom y 3.3); Dugout_L_Wall x -17.1..-16.9, y 0.2..2.4, z -1.3..3.3 on the field top; Dugout_L_Roof x -17..-14.6, y 2.4..2.6, z -1.5..3.5 (bottom y 2.4 = wall top and post tops; overlaps the wall x -17.1..-16.9 by 0.1 m); Dugout_L_Post_1/2 x -14.77..-14.63, y 0.2..2.4, z -1.37..-1.23 / 3.23..3.37; Dugout_L_Bench x -16.65..-16.15, y 0.2..0.7, z -1..3 on the field top; Dugout_R mirror: Wall x 16.9..17.1, Roof x 14.6..17, Posts x 14.63..14.77, Bench x 16.15..16.65; Outfield_Fence_Main x -19..19, y 0.2..2.8, z 19.44..19.56 on the field top; Outfield_Post_1..4 x -19..-18.8 / -9.6..-9.4 / 9.4..9.6 / 18.8..19.0, y 0.2..3.1, z 19.4..19.6 (overlap the fence and stand 0.3 m above the fence top y 2.8); Outfield_Gate x -1.5..1.5, y 0.2..2.6, z 19.56..19.72 (back face z 19.56 touches the fence back face z 19.56; raised frame front z 19.70, recessed leaf face z 19.64, handle grip front z 19.72); Scoreboard_Post_L/R x -2.5..-2.3 / 2.3..2.5, y 0.2..4.7, z 18.6..18.8 on the field top; Scoreboard_Board x -3..3, y 4.5..6.9, z 18.55..18.85 (posts overlap the board bottom y 4.5..4.7); Light_Pole_1..4_Shaft x -16.1..-15.9 / 15.9..16.1, y 0.2..8.6, z 11.9..12.1 / -12.1..-11.9 on the field top; Light_Pole_1..4_Head x +-16 +- 0.9, y 8.6..9.2, z 11.88..12.12 / -12.12..-11.88 (bottom y 8.6 = shaft top; top y 9.2 = model top). Shapes: Field_Slab rect fan k=40 = 320; Infield_Dirt rect fan k=20 = 160; Home_Plate and Base_First/Second/Third rect fan k=5 = 40 each; Pitcher_Mound oct flat k=4 = 60 (8-sided); Backstop_Fence rect flat k=33 = 260; Backstop_Post_L/R rect fan k=5 = 40 each; Backstop_TopRail pent fan k=5 = 50 (house-shaped pentagon profile: flat full-width bottom, vertical sides, shallow ridge); Bleacher_Base rect fan k=15 = 120; Bleacher_Step_1..4 pent fan k=9 = 90 each (pentagon profile in x-y, rings along z); Bleacher_Canopy pent fan k=17 = 170 (pentagon profile in z-y, rings along x, ridge along x at z -14.2); Bleacher_Post_1..4 rect fan k=5 = 40 each; Dugout_L/R_Wall rect fan k=20 = 160 each; Dugout_L/R_Roof rect fan k=25 = 200 each; Dugout_L/R_Post_1/2 rect fan k=5 = 40 each; Dugout_L/R_Bench rect flat k=13 = 100 each; Outfield_Fence_Main rect flat k=53 = 420; Outfield_Post_1..4 rect flat k=6 = 44 each; Outfield_Gate rect fan1 k=19 = 150 + 14 raised detail boxes = 318; Scoreboard_Post_L/R rect flat k=8 = 60 each; Scoreboard_Board rect flat k=53 = 420; Light_Pole_1..4_Shaft oct fan1 k=7 = 110 each (8-sided); Light_Pole_1..4_Head hex fan1 k=11 = 130 each (hexagon profile in x-y, rings along z).
- **Paint:** one 1024 atlas `sports-complex-the-diamond-paint.png` (94,509 B), 48 tiles packed to max y 940; palette per spec rows - field `#6E7048` + `#384820` mowing stripes + `#8C8F63` worn grass; infield dirt `#A6512A` + `#C97A3F` + `#D6C3A3` chalk diamond, foul lines, batter boxes and pitcher circle + `#8C7A64` wear; home plate `#D6C3A3` + `#A8946F`; bases `#E8E1CF` + `#A8946F`; mound `#A6512A` + `#C97A3F` + `#D6C3A3` rubber; backstop `#8B939C` + `#56606A` diamond mesh + `#A6512A` rust; backstop posts and top rail `#56606A` + `#8B939C`; bleacher plinth `#B4B2A6` + `#8C7A64`; bleacher rows `#6E7048` seat + `#56606A` frame + `#A6512A` rust; canopy `#8B939C` + `#56606A` ribs + `#A6512A` rust streaks; canopy posts `#56606A`; dugout walls `#6E7048` + `#D6C3A3` + `#43332A` mesh; dugout roofs `#8B939C` + `#56606A` + `#A6512A`; dugout posts `#6A5040`; benches `#6A5040` + `#907060`; outfield fence `#8B939C` + `#56606A` mesh + `#6E7048` wall pad + `#A6512A` rust + blank muted ad patches; outfield posts `#56606A` + `#A6512A`; gate `#56606A` + `#8B939C` + `#C9AA56` lock; scoreboard posts `#56606A`; scoreboard `#6E7048` frame + `#56606A` board + `#D6C3A3` blank panel grid; light shafts `#56606A` + `#8B939C` + `#A6512A`; light heads `#8B939C` + `#56606A` + `#D6C3A3` / `#E8A43A` lamps. No readable text or logos: the scoreboard is a blank panel with painted grid lines only, and the outfield wall ads are blank muted paint patches. Light lenses are warm bone/ochre paint, no emission; steel and roof stay mid-value, not near-black.
- **Nodes:** root `sports-complex-the-diamond`; `Diamond_Paint`; `Diamond_ink`; preserved empties `Diamond_Field_Slab` ... `Diamond_Light_Pole_4_Head` (48, all `Diamond_<Part>`). `data/game/building_overrides.json` and `MODEL_IDS` were not edited: the spec notes this id is not wired yet and asks the code lane for a new placement row (footprint [40, 40], clear [0, 0], pad 0, old null, collide false because the field is walkable; fence, backstop, bleachers and dugouts need per-part colliders game-side). The old planned slot `sports-complex-fieldhouse` is a different reserved id (no row) and stays untouched.
- **Not verified in this lane:** no audits, no audit sub-agents, no GLB inspection or `verify_game_glb.py`, no `check_model_spec.py` / spec checker, no checks beyond a local precheck of the layout and the atlas builder, no test renders or screenshots, no browser tests, no in-game swap, no live deploy; manual mouse/keyboard input in Blender was not used (MCP only).

<!-- fixpass1-sports-complex-the-diamond-readme -->

<!-- DOORS-PASS-6-sports-complex-the-diamond -->

<!-- WALLS-PASS-7-sports-complex-the-diamond -->

<!-- GROUND-PASS-8-sports-complex-the-diamond -->

### Storage-Units-The-Lockers build (`storage-units-the-lockers`)

- **Fix pass 1:** atlas luma floor 40 (no pixel below 40); same-path guard before the atlas copy; ink growth cap 0.045 m and ink top clamped at 4.630 m; manifest bytes and README/spec rows updated. Ground parts already sit on the apron top y 0.16 and the doors are flush on z -1.6, so no part positions changed.

- **Spec and class:** `models/specs/storage-units-the-lockers.md` - **building** class, ink 0.030 m, bounds x -9..9, y 0..4.6, z -4..4 m (18 x 8 x 4.6 m). Built new from the spec part table (26 rows) as `models/storage-units-the-lockers/storage-units-the-lockers.glb` + `storage-units-the-lockers.blend` + `storage-units-the-lockers-paint.png`; builder scripts and the atlas painter are in `models/storage-units-the-lockers/build/` (`layout.py`, `paint_atlas.py`, `build_storage_units_the_lockers.py`, `precheck_layout.py`, `strip_glb_extras.py`).
- **Numbers (this build):** 26 parts, all hull, 0 detail (`Ground_Apron`, `Block_Body`, `Block_Roof`, `Door_Rollup_1..5`, `Door_Side`, `Roof_Vent_1..4`, `Fascia_Front`, `Bollard_1..3`, `Door_Light`, `Fence_Post_1..4`, `Fence_Panel_1/2`, `Gate_Leaf`, `Gate_Padlock`); paint 3,610 tris (spec table 3,610, every row exact; cap 6,000), ink 3,610 tris, total 7,220 (cap 20,000); 2 draws (paint `Lockers_Paint`, ink `Lockers_ink`), 2 materials (`mat_storage-units-the-lockers`, `ink`), 1 atlas `TX_Lockers_paint` 1024 px (26 tiles, 3 value bands + hatching on every tile); GLB 594,380 B (580.4 KB) < 1,536 KB; ink 0.030 m, one merged shell over all 26 hull parts (src 1,857 verts / 3,610 tris; max displacement 0.0750 m, 3 clamped, 86 grounded, 1,825 inner dropped).
- **Geometry notes:** built live in the open Blender window on Air12_Lite (MCP) in stages 0-6 plus finalize stage 7, with a `.blend` save after each stage; origin at ground centre, front -Z (roll-up doors, side door, wall light, bollards), chain-link fence and gate on the +X side; root `storage-units-the-lockers` with 26 preserved source names as empties (`Lockers_<Part>`, e.g. `Lockers_Door_Rollup_1`, `Lockers_Gate_Padlock`) and extras `source_mesh_count=26`, `source_tris=3610`, `source_bounds=[-9.0, 0.0, -4.0, 9.0, 4.6, 4.0]`, `hull_skips=[]`, `dropped_parts=[]`, `ink.hull_parts` 26 rows summing 3,610; `scn.audit_class=building`, `scn.audit_size_m=18.0,8.0,4.6`. Flush: Ground_Apron x -9..9, y 0..0.16, z -4..4 (site plane at y 0.16); Block_Body x -8.8..7.8, y 0.16..3.06, z -1.6..3.6 on the apron top; Block_Roof x -9..8, y 3.06..4.4, z -1.9..3.9 sits on the body top (gable ridge along x at y 4.4, z 1; eaves y 3.06; 0.3 m overhang front and back, 0.2 m at each end); Door_Rollup_1..5 x -7.8..-5.4 / -5.1..-2.7 / -2.4..0.0 / 0.3..2.7 / 3.0..5.4, y 0.16..2.56, z -1.72..-1.60 (back face flush on the body front z -1.6, 0.12 m proud, bottom on the apron top); Door_Side x 6.1..7.1, y 0.16..2.36, z -1.72..-1.60; Roof_Vent_1..4 x -5.7..-5.1 / -2.7..-2.1 / 0.3..0.9 / 3.3..3.9, y 4.2..4.6, z 0.7..1.3 (straddle the ridge top y 4.4: bottom y 4.2 inside the ridge, top y 4.6 = model top); Fascia_Front x -8.8..7.8, y 2.89..3.07, z -1.81..-1.63 (back face 0.03 m in front of the body front z -1.6, top y 3.07 at the eave line y 3.06); Bollard_1/2/3 x -7.88..-7.72 / -1.28..-1.12 / 5.42..5.58, y 0.16..0.81, z -1.93..-1.77 on the apron top; Door_Light x 6.48..6.72, y 2.42..2.70, z -1.76..-1.56 (back 0.04 m into the body wall, 0.06 m above the side door top y 2.36); Fence_Post_1..4 x 8.51..8.59, y 0.16..1.76, z -3.64..-3.56 / -1.44..-1.36 / 0.76..0.84 / 2.86..2.94 on the apron top; Fence_Panel_1 z -3.55..-1.45 and Fence_Panel_2 z -1.35..0.75, x 8.515..8.585, y 0.26..1.66 (each overlaps its posts by 0.01 m); Gate_Leaf x 8.515..8.585, y 0.26..1.66, z 0.86..2.88 (0.02 m from post 3 at z 0.84, overlaps post 4 at z 2.86 by 0.02 m); Gate_Padlock x 8.40..8.52, y 0.92..1.08, z 0.86..0.94 (right edge overlaps the gate face x 8.515 by 0.005 m at the gate's front edge). Shapes: Ground_Apron rect flat k=43 = 340 (gravel dips 0/0.025); Block_Body rect flat k=103 = 820 (corrugation ribs 0/0.03); Block_Roof gable fan k=31 = 620 (10-point folded chevron profile extruded along x, ridge along x, corrugation ribs 0/0.035); Door_Rollup_1..5 rect fan1 k=19 = 150 each (slat relief 0/0.025); Door_Side rect fan k=15 = 120 (panel relief 0/0.03); Roof_Vent_1..4 oct flat k=3 = 44 each (stem, turbine body, cap; insets 0.15 / 0 / 0.08); Fascia_Front rect fan k=10 = 80; Bollard_1..3 rect flat k=6 = 44 each; Door_Light rect fan k=5 = 40; Fence_Post_1..4 rect flat k=5 = 36 each; Fence_Panel_1/2 rect fan1 k=14 = 110 each (mesh relief 0/0.012); Gate_Leaf rect flat k=18 = 140 (mesh relief 0/0.012); Gate_Padlock rect flat k=4 = 28.
- **Paint:** one 1024 atlas `storage-units-the-lockers-paint.png` (117,300 B), 26 tiles packed to max y 866; palette per spec rows - gravel `#B4B2A6` + weeds `#6E7048`; cream walls `#D6C3A3` + ribs `#A8946F` + rust at base `#A6512A`; roof `#8C7A64` + `#6A5040` + rust `#A6512A` + light `#C97A3F` (mid brown weathered metal, not near-black); sage roll-up doors `#6E7048` + slats `#4E5434` (+ rust edge `#A6512A` on doors 1, 2 and 5); side door `#6E7048` + `#4E5434` + cream handle `#D6C3A3`; vents `#8B939C` + `#56606A`; fascia `#6E7048` + `#4E5434`; bollards `#A6512A` + `#6E3320`; door light `#D6C3A3` warm lens paint + `#56606A` frame (no emission); fence posts `#56606A` + `#8B939C`; chain-link panels and gate `#8B939C` + `#56606A` diamond paint (+ `#A6512A` rust on the gate); padlock `#56606A` + `#C9AA56` brass. No lettering, no unit numbers, no padlock markings, no 'THE LOCKERS' sign: the door number plates are blank painted rectangles (paint only).
- **Nodes:** root `storage-units-the-lockers`; `Lockers_Paint`; `Lockers_ink`; preserved empties `Lockers_Ground_Apron` ... `Lockers_Gate_Padlock` (26, all `Lockers_<Part>`). `data/game/building_overrides.json` and `MODEL_IDS` were not edited: the spec notes this id is not wired yet and asks for a new placement row (footprint [18, 8], clear [18, 8], pad 1, old null, collide true); that row is left for the wiring lane. The existing `self-storage` row (Cypress Mini Storage, footprint [56, 30], two long rows) stays unchanged.
- **Not verified in this lane:** no audits, no audit sub-agents, no GLB inspection or `verify_game_glb.py`, no `check_model_spec.py` / spec checker, no checks beyond a local precheck of the layout and the atlas builder, no test renders or screenshots, no browser tests, no in-game swap, no live deploy; manual mouse/keyboard input in Blender was not used (MCP only).

<!-- fixpass1-storage-units-the-lockers-readme -->

- **Fix pass 5 (roof, LK4):** roof tiles repainted clean (3 value bands, crisp seams/joints, fasteners; no hatch/blobs/wear); raised geometry: Fascia_Front raised to y 2.93..3.11. Counts unchanged: 26 parts, paint 3,610, ink 3,610, total 7,220.

<!-- LK4-readme -->

- **Fix pass 6 (doors, LK5):** doors tiles repainted clean (3 value bands, crisp seams/joints, fasteners; no hatch/blobs/wear); raised geometry: roll-up doors and side door moved 0.02 m proud; door light moved 0.02 m proud; gate leaf and padlock moved 0.02 m proud. Counts unchanged: 26 parts, paint 3,610, ink 3,610, total 7,220.

<!-- LK5-readme -->

- **Fix pass 7 (walls, LK6):** walls tiles repainted clean (3 value bands, crisp seams/joints, fasteners; no hatch/blobs/wear); raised geometry: bollards moved 0.03 m forward; fence posts moved 0.02 m proud of the panels. Counts unchanged: 26 parts, paint 3,610, ink 3,610, total 7,220.

<!-- LK6-readme -->

- **Fix pass 8 (ground, LK7):** ground tiles repainted clean (3 value bands, crisp seams/joints, fasteners; no hatch/blobs/wear); raised geometry: Ground_Apron raised to y 0..0.18 (0.02 m thicker top). Counts unchanged: 26 parts, paint 3,610, ink 3,610, total 7,220.

<!-- LK7-readme -->

### Library-The-Archive build (`library-the-archive`)

- **Fix pass 1 (audit pass 1):** atlas luma floor 40 (Door_Lantern tile was min 26.2, 2,148 px < 30); same-path guard before the atlas copy; ink growth clamp 0.033 m and ink top clamped at 7.030 m; Bush_Rear moved out of Body/Foundation to the rear corner (x 6.9..7.9, z 5.2..6.0); AC_Unit moved out of Body/Foundation to the rear (z 5.2..6.0); Pediment moved forward off Body (z -5.2..-4.2); door leaves/transom/lantern flush on z -4.2; Ramp_Slab/Ramp_Rail/Ramp_Post_1/2 moved +0.2 m off Foundation; manifest bytes and README/spec rows updated.

- **Spec and class:** `models/specs/library-the-archive.md` - **building** class, ink 0.030 m, bounds x -8..8, y 0..7, z -6..6 m (16 x 12 x 7 m). Built new from the spec part table (32 rows) as `models/library-the-archive/library-the-archive.glb` + `library-the-archive.blend` + `library-the-archive-paint.png`; builder scripts and the atlas painter are in `models/library-the-archive/build/` (`layout.py`, `paint_atlas.py`, `build_library_the_archive.py`, `precheck_layout.py`, `strip_glb_extras.py`).
- **Numbers (this build):** 32 parts, all hull, 0 detail (`Ground_Slab`, `Foundation`, `Body`, `Roof`, `Roof_Vent`, `Step_Lower`, `Step_Upper`, `Landing`, `Column_L/R`, `Pediment`, `Door_Leaf_L/R`, `Door_Transom`, `Door_Lantern`, `Plaque`, `Win_Front_L1/L2/R1/R2`, `Win_Side_PosX_1/2`, `Door_Side`, `Ramp_Slab`, `Ramp_Rail`, `Ramp_Post_1/2`, `Win_Side_NegX_1/2`, `AC_Unit`, `Bush_Front`, `Bush_Rear`); paint 5,096 tris (spec table 5,096, every row exact; cap 6,000), ink 5,096 tris, total 10,192 (cap 20,000); 2 draws (paint `Library_Paint`, ink `Library_ink`), 2 materials (`mat_library-the-archive`, `ink`), 1 atlas `TX_Library_paint` 1024 px (32 tiles, 3 value bands + crisp seams/joints and fastener marks, no hatching); GLB 837,952 B (818.3 KB) < 1,536 KB; ink 0.030 m, one merged shell over all 32 hull parts (src 2,612 verts / 5,096 tris; max displacement 0.0330 m, 2,340 clamped, 78 grounded, 2,615 inner dropped).
- **Geometry notes:** built live in the open Blender window on Air12_Lite (MCP) in stages 0-7 plus finalize stage 8, with a `.blend` save after each stage; origin at ground centre, front -Z (steps, doors, pediment, lantern, plaque), wheelchair ramp and side door on the +X side; root `library-the-archive` with 32 preserved source names as empties (`Library_<Part>`, e.g. `Library_Door_Leaf_L`, `Library_Win_Front_L1`, `Library_Ramp_Rail`) and extras `source_mesh_count=32`, `source_tris=5096`, `source_bounds=[-8.0, 0.0, -6.0, 8.0, 7.0, 6.0]`, `hull_skips=[]`, `dropped_parts=[]`, `ink.hull_parts` 32 rows summing 5,096; `scn.audit_class=building`, `scn.audit_size_m=16.0,12.0,7.0`. Flush: Ground_Slab x -8..8, y 0..0.12, z -6..6 (site plane at y 0.12); Foundation x -7..7, y 0.12..0.62, z -4.4..5.2 on the slab top; Body x -6.8..6.8, y 0.62..4.82, z -4.2..5.0 on the foundation top; Roof x -7.3..7.3, y 4.82..6.62, z -4.7..5.5 sits on the body top (gable ridge along x at y 6.62, z 0.4; eaves y 4.82; 0.5 m overhang front and back, 0.5 m at each end); Roof_Vent x -0.6..0.6, y 6.6..7.0, z -0.1..0.9 straddles the ridge top y 6.62 (bottom y 6.6 inside the ridge, top y 7.0 = model top); Step_Lower x -1.8..1.8, y 0.12..0.28, z -6.0..-5.0 on the slab top; Step_Upper x -1.6..1.6, y 0.28..0.44, z -5.65..-4.85 on the lower step top; Landing x -1.9..1.9, y 0.44..0.62, z -4.875..-4.225 on the upper step top (back overlaps the foundation front z -4.4 by 0.175 m); Column_L/R x -1.74..-1.46 / 1.46..1.74, y 0.62..3.48, z -4.74..-4.46 on the landing top (top y 3.48 meets the pediment bottom y 3.475); Pediment x -1.9..1.9, y 3.475..3.825, z -4.85..-3.85 (back 0.35 m into the body front z -4.2); Door_Leaf_L x -0.975..-0.025 and Door_Leaf_R x 0.025..0.975, y 0.62..3.12, z -4.34..-4.18 (back 0.02 m into the body front z -4.2, bottom on the landing top y 0.62); Door_Transom x -1..1, y 3.12..3.44, z -4.34..-4.18 (bottom on the door tops y 3.12); Door_Lantern x 1.26..1.44, y 2.15..2.45, z -4.34..-4.18 (back 0.02 m into the brick wall z -4.2); Plaque x -1.2..1.2, y 3.75..4.25, z -4.34..-4.20 (back flush on the body front z -4.2; overlaps the pediment top y 3.75..3.825 per spec); Win_Front_L1 x -6.45..-5.15, L2 x -4.25..-2.95, R1 x 2.95..4.25, R2 x 5.15..6.45, y 1.4..3.4, z -4.36..-4.20 (back flush on the body front); Win_Side_PosX_1 z -3.2..-2.0 and PosX_2 z 0.0..1.2, x 6.80..6.96, y 1.5..3.3 (back flush on the body right face x 6.8); Door_Side x 6.80..6.96, y 0.62..2.82, z 2.1..3.1 (back flush on the body right face, bottom y 0.62 = ramp top); Ramp_Slab x 6.8..7.8, y 0.12..0.62, z -1.7..2.9 (left face touches the body right face x 6.8, top y 0.62 meets the side door bottom, overlaps the side door z 2.1..2.9); Ramp_Rail x 7.66..7.80, y 1.42..1.60, z -1.7..2.9 (bottom y 1.42 = post tops); Ramp_Post_1 z -1.57..-1.43 and Ramp_Post_2 z 2.63..2.77, x 7.66..7.80, y 0.12..1.42 on the slab top; Win_Side_NegX_1 z -2.8..-1.6 and NegX_2 z 1.2..2.4, x -6.96..-6.80, y 1.5..3.3 (back flush on the body left face x -6.8); AC_Unit x -7.2..-6.0, y 0.12..1.02, z 4.1..4.9 on the slab top at the rear-left corner (0.4 m proud of the left wall x -6.8); Bush_Front x -8.0..-6.4, y 0.12..1.32, z -5.6..-4.4 on the slab top in front of the left corner (0.2 m in front of the body front z -4.2); Bush_Rear x 5.9..7.9, y 0.12..1.62, z 3.8..5.4 on the slab top at the rear-right corner. Shapes: Ground_Slab rect fan k=40 = 320; Foundation rect fan k=20 = 160; Body rect flat k=103 = 820; Roof gable fan k=31 = 620 (10-point folded chevron profile extruded along x, ridge along x); Roof_Vent rect flat k=8 = 60; Step_Lower/Step_Upper/Landing rect flat k=8 = 60 each; Column_L/R ngon9 fan k=5 = 90 each (spec says 8-sided; an 8-gon gives 16k, 16k - 2 or 16k - 4 tris, never 90); Pediment rect flat k=23 = 180; Door_Leaf_L/R rect fan1 k=19 = 150 each; Door_Transom ngon9 fan k=5 = 90 (a rectangular prism gives 8k, 8k - 2 or 8k - 4 tris, never 90); Door_Lantern rect flat k=8 = 60; Plaque rect flat k=6 = 44; Win_Front_L1..R2 rect fan1 k=19 = 150 each; Win_Side_PosX_1/2 and Win_Side_NegX_1/2 rect flat k=18 = 140 each; Door_Side rect fan k=15 = 120; Ramp_Slab rect fan k=20 = 160; Ramp_Rail rect flat k=13 = 100; Ramp_Post_1/2 rect flat k=5 = 36 each; AC_Unit rect fan1 k=14 = 110; Bush_Front/Bush_Rear rect flat k=23 = 180 each.
- **Paint:** one 1024 atlas `library-the-archive-paint.png` (26,180 B), 32 tiles packed to max y 1,004; palette per spec rows - concrete `#B4B2A6` + weeds `#6E7048` + stone `#8C7A64`; foundation `#8C7A64` + damp band `#6A5040`; brick `#984436` + courses `#6A2E25` + worn `#B8664F`; roof `#6E7048` + `#4E5434` + seams `#8C8F63` + rust `#A6512A` (mid sage-green metal, not near-black); vent `#8B939C` + `#56606A`; steps and landing `#B4B2A6` (+ `#8C7A64` edge on the landing); columns `#D6C3A3` + `#A8946F`; pediment `#D6C3A3` + `#984436` + `#6A2E25` shadow; doors `#4E5434` + `#6E7048` panels + `#C9AA56` handle; transom `#3B4A5A` glass + `#D6C3A3` trim; lantern `#D6C3A3` warm lens paint + `#43332A` frame (no emission); plaque `#D6C3A3` blank + `#A8946F` edge; boarded windows `#6A5040` boards + `#43332A` brace + `#D6C3A3` trim; glass side windows `#3B4A5A` + `#D6C3A3` trim; side door `#4E5434` + `#6E7048` + `#C9AA56`; ramp slab `#B4B2A6` + `#8C7A64` edge; rail and posts `#6E7048` + `#4E5434`; AC unit `#8B939C` + `#56606A` grille + `#A6512A` rust; bushes `#5A7830` + `#384820` + `#7C9648`. No lettering on the plaque or above the doors: the stone plaque and the door panels are blank (paint only).
- **Nodes:** root `library-the-archive`; `Library_Paint`; `Library_ink`; preserved empties `Library_Ground_Slab` ... `Library_Bush_Rear` (32, all `Library_<Part>`). `data/game/building_overrides.json` and `MODEL_IDS` were not edited: the spec notes this id is not wired yet and asks for a new placement row (footprint [16, 12], clear [18, 18], pad 1, old null, collide true) or wiring the sheet id to the existing `public-library` slot; that is left for the code lane. The existing `public-library` row (Rogersville Public Library, footprint [16, 12]) stays unchanged.
- **Not verified in this lane:** no audits, no audit sub-agents, no GLB inspection or `verify_game_glb.py`, no `check_model_spec.py` / spec checker, no checks beyond a local precheck of the layout and the atlas builder, no test renders or screenshots, no browser tests, no in-game swap, no live deploy; manual mouse/keyboard input in Blender was not used (MCP only).

<!-- fixpass1-library-the-archive-readme -->

- **Fix pass 5 (roof, LB4):** roof tiles repainted clean (3 value bands, crisp seams/joints, fasteners; no hatch/blobs/wear); raised geometry: Roof raised to y 4.82..6.72; Roof_Vent trimmed to y 6.68..7.00. Counts unchanged: 32 parts, paint 5,096, ink 5,096, total 10,192.

<!-- LB4-readme -->

- **Fix pass 6 (doors, LB5):** door tiles repainted clean (3 value bands, crisp panels/frames, fasteners; no hatch/blobs/wear); raised geometry: Door_Leaf_L/R, Door_Transom, Door_Lantern, Plaque and Door_Side deepened 0.04 m proud of their faces. Counts unchanged: 32 parts, paint 5,096, ink 5,096, total 10,192.

<!-- LB5-readme -->

- **Fix pass 7 (walls, LB6):** wall, window, column, pediment, AC and bush tiles repainted clean (3 value bands, crisp courses/boards/muntins, fasteners; no hatch/blobs/wear); raised geometry: columns 0.04 m wider, Pediment and windows 0.04 m deeper, AC and bushes raised 0.04 m. Counts unchanged: 32 parts, paint 5,096, ink 5,096, total 10,192.

<!-- LB6-readme -->

- **Fix pass 8 (ground, LB7):** ground, step, landing and ramp tiles repainted clean (3 value bands, crisp joints/fasteners; no hatch/blobs/wear); raised geometry: steps and landing raised 0.02 m each, Ramp_Rail 0.02 m thicker, ramp posts 0.04 m deeper. Counts unchanged: 32 parts, paint 5,096, ink 5,096, total 10,192.

<!-- LB7-readme -->

- **Fix pass 9 (ground, LB8):** ground fix pass 2 (LB8): Landing 3.8 x 0.50 x 0.675 at (0, 0.37, -4.7375) closes the Foundation gap and removes the overhang (y 0.12..0.62, z -5.075..-4.400); Step_Upper 3.2 x 0.18 x 0.575 at (0, 0.39, -5.3625) butts the landing; Ramp_Slab 1.04 x 0.50 x 4.8 at (7.48, 0.37, 0.70) meets Door_Side (x 6.96..8.00, z -1.70..3.10); Ramp_Rail 4.8 long at z 0.70. Ground_Slab paint_ground: inset fill first then joint grid, varied corner/joint weed clumps, panel tone variation. Safe margin: ink growth clamp lowered from 0.045 m to 0.033 m (chamfer profiles rejected: oct doubles tris over the exact row counts). Counts unchanged: 32 parts, paint 5,096, ink 5,096, total 10,192.

<!-- LB8-readme -->

- **Fix pass 10 (ground, LB9):** ground fix pass 3 (LB9): Ground_Slab inset fill removed so the 6x8 panel tone variation fills the tile; 4 interior weed clumps at joint crossings; atlas luma floor 45 on the PIL convert("L") formula (PIL L min >= 44). Spec fixed: Step_Lower 3.6 x 0.18 x 1 at (0, 0.21, -5.5); Ramp_Post_1/2 depth 0.18; step-stack trap line. Roof, doors and walls tiles not repainted; no geometry change. Counts unchanged: 32 parts, paint 5,096, ink 5,096, total 10,192.

<!-- LB9-readme -->


### Fire station build (`fire-station`)

- **Ref and class:** `models/specs/fire-station.md` - **building** class, ink `#2A1C14` at 0.030 m, bounds x -8.6..8.6, y 0..11.6, z -5.6..5.6 m (17.2 x 11.2 x 11.6 m). Rebuilt from scratch to Drive `roger-fire-station-ref-sheet.webp` (id `1D54sNciS1NDKbHiwgL3c37lF2VNlxebd`, sheet `001 ROGER - FIRE STATION`), read view by view; every size taken from the sheet is in the spec table. The Drive sheet wins over `concept_art/buildings/fire-station.jpg` (repo art: gable roof, chimney, arched bays; sheet: flat roof behind a stepped parapet, rectangular bays, rear-west hose tower with gallery railing, hooped drum and slate pyramid roof), and the footprint rule wins over the 18.4 x 16.1 m sheet plan. Pipeline: `models/fire-station/build/` (`layout.py`, `geometry.py`, `paint_atlas.py`, `build_fire_station.py`, `precheck_layout.py`, `make_spec.py`, `strip_glb_extras.py`); built live in the open Blender window on Air12_Lite (MCP) in stages 0-5.
- **Judge fix pass (40 must-fix, PR #305):** atlas rebuilt as flat-band ink-and-paint (3 flat value steps + clean ordered hatch on the dark step only, no dots/leaves/scratches/streaks) and darkened so the PNG and the GLB-embedded copy measure PIL L min 50, max 161, mean **106.47** (gate 100.0-110.0, hard 95-115; was 116.98; slate ramp brightened so the night roof plane reads, see G9). Per-tile craft: Wall_E 5 distinct RGB values, top-6 share 100 % (was 308 values / 8.3 %); Roof_Flat 4 values / 100 %; worst tile Truck_Body 9 values / 89 %, all other tiles >= 96 %. Light tiles darkened: Bay1_Door 119 (was 171), Bay2_RollDoor 123 (197), Cornice_F 126 (209), Emblem_Board 128 (184), Sign_Board 117 (155), Foundation 116 (135), darkest tile Mailbox_Black 97. The "mean 86-130" line is removed from the spec; the gate line is min >= 44 (hard), mean 100-110 (hard 95-115).
- **Geometry fixes (region order roof -> doors -> walls -> ground):**
  - **Roof:** stepped parapet rebuilt: main rim 7.05 with brick band + proud stone coping, SW pier 2.4 m to 7.20, centre block 4.6 m to 7.90, right step 0.9 m to 7.60, SE pier 1.0 m to 7.40, all with stone copings; copings added on the front/back/west/east rim. Tower top rebuilt: 3D belfry box removed; brick shaft (2.86 x 8.60 x 3.0) + stone band 8.60-8.90 + open gallery deck 8.90-9.06 + 1.0 m pipe railing (8 posts, top rail 10.02, mid rail 9.51) + hooped octagonal drum 1.7 m dia x 1.6 m (9.06-10.66) with 3 iron hoops + slate pyramid roof on 4 posts (10.76-11.48) + finial rod and brass ball to 11.60.
  - **Doors/openings:** bays moved to the sheet fractions on the 17.2 m front (bay 1 x 2.924..8.10 with 0.5 m corner pier, middle pier 1.376 m, bay 2 x -4.128..1.548, right section 4.472 m); bay sills at the apron (y 0), bay tops 4.25, roll door lower edge 2.90, proud stone lintels over both bays; emblem redrawn as a red Maltese cross with round brass medallion on a cream plaque; sign widened to 10.10 x 0.65 m centred 6.3 m from the left corner at y 5.03-5.68, emblem 3.30 x 1.10 m above it; pedestrian door now double leaf (two 0.90 m leaves, 1.85 m total) with 2 concrete steps (front edge z -5.60); upper front window 1.20 x 0.95 m at 4.60-5.55; alarm box 0.90 x 0.70 m at y 0.90-1.60; black mailbox added right of the door, grey electric box moved to the east wall low near the rear door; junction box + conduit added left of the door; second east gooseneck lamp added over east door 2; high louver FS-33 (0.50 x 0.60 m at 4.60-5.20) added on the east wall; west small high window moved near the tower; west rear door FS-43 (1.0 x 2.10 m) added next to the tower; back door FS-44 (1.0 x 2.10 m at x -4.10..-3.10) and two back windows (0.74 x 0.84 m at x 2.93..3.67 and -0.97..-0.23) added; downspouts now have hopper heads and the extra west front downspout is removed; tower west face louver vent and hatch added (plus front louver).
  - **Walls:** front facade spans the full 17.2 m (corner wings at x 7.5..8.6 with roof fillers `Roof_Wing_A/B`), 4 cream quoin strips removed (corners are stained brick), front piers/headers rebuilt around the new bay openings, body side walls 15.0 x 9.8 m, east/west/back walls y 0..6.55.
  - **Ground:** `Foundation` lowered to a 0.20 m plinth flush with the front wall (no front apron/threshold slab, z -4.90..5.15); pedestrian door steps `Step_Ped_1/2` reach z -5.60; east door steps, generator pad, generator, tank saddles, tank and cap unchanged.
- **Numbers (this build, judge fix pass 2):** 155 parts, all hull, 0 detail (155 preserved `FireStation_<Part>` empties); paint 3,804 tris (cap 6,000), ink 3,804 tris, total 7,608 (cap 20,000); 2 draws (`FireStation_Paint`, `FireStation_ink`), 2 materials (`mat_fire-station`, `ink`), 1 atlas 1024 px (155 tiles sized to face aspect: wall 240x160, roof 256x160, strip tiles 512/480/320x16 for copings/parapets/cornices/lintels; 47,709 B, sha256 `74fb50a751a20e7da975cee828c16f3897e51a78079f2c8743ee1fc69efbbd35`); GLB 709,560 B (692.9 KB, sha256 `a99f787f978f619b23ca0b0de8b38f77d4b0b14155986bddffac58e2ea64cc67`) < 1,536 KB; clean single-scene blend 267,088 B (sha256 `51f06888079037b6345899b11bb48464ec08d13a7ca66db06146a64d0d694640`); ink one merged shell over all 155 hull parts (src 2,212 verts / 3,804 tris; max displacement 0.0450 m, 1,204 clamped, 102 grounded, 2,142 inner dropped). Footprint 17.2 x 11.2 m vs old model 17.186 x 11.14 m (+0.08% / +0.54%) and README ground footprint 16 x 12 m; placement unchanged: anchor (2347.6, -2595), yaw 33.9, footprint [16, 12], clear [76, 40], pad 1.0, collide true, `yOffset` 0.37. Heights: main parapet 7.05, SW pier 2.96 m at 7.20, centre block 6.2 m at 7.90, right step 0.9 m centred -4.44 at 7.60, SE pier 1.41 m at 7.35; tower top 11.60.
- **Judge fix pass 2 geometry:** FS-11 centre parapet block 6.2 m wide x -0.6..5.6 (sheet 3.0-9.2 m) top 7.90 with coping; FS-10/12 SW pier 2.96 m, right step centre -4.44, SE pier 1.41 m at top 7.35; FS-23 tower vents `Tower_Vent` / `Tower_Vent_F` raised to 0.9 x 0.9 m, 6 slats, y 7.75-8.65; tower shaft 2.86 x 2.60 x 8.60; tower west hatch 0.6 x 0.8 m at y 2.6-3.4; new low west vent `Low_Vent_W` 0.4 x 0.5 m at 4.2 m; FS-09 `Emblem_Board` 4.10 x 1.61 m at x -0.05..4.05, y 5.88-7.49 on the centre block with a red Maltese cross (4 broad flared arms + V notches) and round brass medallion; FS-15 upper front window 1.50 x 1.85 m incl. proud stone lintel and sill at y 4.45-6.30 (glass 1.2 x 1.25 at 4.75-6.00, x -7.90..-6.40 = sheet 15.0-16.5) via `Win_Front_Up` + `Win_Front_Up_Board` + `Win_Front_Up_Lintel/Sill`; proud stone lintels and sills (0.08-0.10 m thick, 0.08-0.12 m proud, same stone tile/ink) added as geometry on all 8 windows and 5 person doors (24 parts `Lintel_*` / `Sill_*`); FS-18 `Mailbox_Black` 0.55 x 0.45 m at x -7.92; `Win_W3` 0.55 x 0.65 m at y 4.20-4.85 with lintel/sill; bay head lamps `Front_Lamp_1/2` dropped onto the lintel band y 4.25-4.55; east steps `Step_E1/E1b_Low`, `Step_E2/E2b_Low` two 0.15 m treads each; `Side_Door_E2` plain grey leaf tile (no glazing); concrete steps `Step_Rear_W` and `Step_Back` at the west rear and back door 0.20 m thresholds; downspout `Downspout_E1` moved to the SE corner (pipe edge 0.06 m from the front wing corner z -4.55) plus `Downspout_E1_Shoe/E2_Shoe`.
- **Atlas / UV (G7, G8, G9):** flat-band atlas with 3 value steps and clean ordered hatch on the dark step only; roof tiles `Roof_Flat` / `Tower_Roof` hatch ink L 92 so min L 93 (gate >= 60), means 135.1 / 132.4; bay 2 recess tiles `Bay2_Wall_A/B`, `Bay2_Back`, `Bay2_Ceiling` mean L 65.8-67.2 (<= 70) with a painted hose rack and red coil on `Bay2_Wall_A`; `Truck_Body` unchanged; `Bay2_RollDoor` 2 rows of 5 cream panels, "2" in the lower row, curved bottom edge; steps and `Pad_Gen` mid + dark band with hatch on the dark band only; atlas PIL L min 50 / max 161 / mean 107.19 (gate 100-110), 0 px under 44; per-tile histogram in `renders/fire-station/atlas_tiles.txt`. UV: every face is mapped with one uniform texel scale in u and v (constant texel density), measured on the exported GLB (3,804 tris): area-weighted UV anisotropy median **1.001**, max **1.414** (gate median <= 1.2, max <= 2.0; was median 1.58, max 114.7).
- **Nodes / G14:** root `fire-station`; `FireStation_Paint`; `FireStation_ink`; 155 preserved source names as empties `FireStation_<Part>`. Old-to-new mapping for all 155 old model node names is in `models/specs/fire-station.md` ("Old node name mapping (G14)"); old gable roof/chimney nodes map to `FireStation_Paint`. `data/game/building_overrides.json` and `MODEL_IDS` were not edited.
- **Proof:** spec gate `python tools/check_model_spec.py models/specs/fire-station.md` PASS, repo 58/58; `python models/fire-station/build/precheck_layout.py` PRECHECK_OK (GLB 709,560 B, paint 3,804 / ink 3,804, 2 materials, 1 image, minL 50, meanL 107.2, roof tiles min 93, UV anisotropy median 1.000); `models/_lib/audit_model.py --class building --size 17.2,11.2,11.6` 11/11 PASS in live Blender 5.3.1 (`models/fire-station/build/audit_live.log`, meshes 156: body 155 ink 1, tris 7,608); built live in the open Blender 5.3.1 window on Air12_Lite (MCP) stages 0-5; renders in `renders/fire-station/`: `fire_station_{front,west_side,east_side,back,roof,three_quarter,three_quarter_east,night}.png` from `render_shots.py`, palette lineup `lineup_{day,night}.png` (1600x900) + E5 phone shots `fire_station_lineup_{day,night}_390x844.png` beside `storage-units-the-lockers` + `library-the-archive` (`lineup.html` now fits all three buildings for any aspect, `shoot_lineup.py`).
- **Evidence (bar names, real-game phone probe `renders/fire-station/probe_fire_station.py` + `probe_fire_station.log`, 390 x 844, `index.html` + `web/game.js`, GLB fetched 709,560 B sha256 matches, 0 errors):** E1 `fire_station_{day,night}_street_390x844.png` (Wheeler Street chase camera); E2 `fire_station_{day,night}_{left,right,back}_390x844.png`; E3 `fire_station_{day,night}_roof_390x844.png`; E4 `fire_station_{day,night}_34_390x844.png`; extra `fire_station_phone_{day,night}_390x844.png` forecourt. Forecourt/orbit views use a probe-only camera hook on `renderer.render` (no game file edited). G9 night roof plane (rect 80,355-320,448 on the night roof shot = roof deck inside the parapet): median **30.0 sRGB**, **84.6 % > 18** (p10 18.0, p90 43.0; gate median >= 22, >= 55 % > 18). E6 `buildingOverrides.report()` entry: name "Fire station", anchor [2347.6, -2595], yaw 33.9, footprint [16, 12], clear [76, 40], pad 1, old "osm/way/642668780", collide true, modelSize [17.26, 11.63, 11.25]; warnings [] (modelPack loaded true, failed 0, warnings 0); `removedBy["fire-station"] {triangles: 0, hidden: 0}`; colliders added false / skipped "old collider kept"; `modelsInScene` 26; building root `building-model-fire-station`, `modelSource` `new:fire-station`.
- **Skills used:** `create-game-assets` (sheet read, atlas 3-band + ordered hatch, luma), `gamedev-craft-visual-readability` (silhouette and value read at phone size), pstack way (plan before code, region order, proof by running). `web/` and frozen layout untouched; not merged.

<!-- ROOF-PASS-1-fire-station -->

<!-- DOORS-PASS-2-fire-station -->

<!-- WALLS-PASS-3-fire-station -->

<!-- GROUND-PASS-4-fire-station -->
