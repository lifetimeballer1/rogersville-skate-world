# raider-night

- **Ref:** Drive Refs `roger-night-raid-ref-sheet.webp` (ENV_04 / Cream House Base — Raid Moment, section 06 **Raiders approaching: RAIDER A — BAT / MASK**, palette section 08; with the Drive ref files `roger-raider-ref-sheet.webp` and `roger-raider-variants-ref-sheet.webp` as the gear/detail target). **Id:** `raider-night` (existing `MODEL_IDS.raiderNight` / `MODEL_IDS.raiders.night`; the first night raider, variant A). Replacement for `models/raider-night/raider-night.glb` (same id, nodes, rig and clip names).
- **One line:** Night raider A: hooded, masked scavenger in a long dark rain coat with a patched shoulder mantle, rust scarf, bedroll pack, knee pads and leg wraps, carrying a worn wooden bat at his right side.
- **Class:** rider
- **Ink thickness:** 0.012 m
- **Size (W × D × H):** 0.79 × 0.50 × 1.86 m
- **Bounds (x, y, z):** x -0.395..0.395, y 0.00..1.86, z -0.18..0.32 m
- **Collision box:** x -0.395..0.395, y 0.00..1.86, z -0.18..0.32 m
- **Waiver:** 5 draws / 2 materials: Body + 3 removable gear meshes (`RaiderNight_Gear_Coat`, `RaiderNight_Gear_Head` with hood + mask, `RaiderNight_Gear_Bat`) + one merged ink mesh, all paint on one atlas material. Draw count matches the existing raider-night file's 5 draws under the gear waiver.

## Size, grid, origin

- W × D × H: 0.79 × 0.50 × 1.86 m (header = part-table bounds = collision box = Done-when bounds).
- Height: **1.86 m** to top of hood; width **0.79 m** (sleeve outer faces at x ±0.395); depth from table bounds (boots toe z -0.18, pack back z +0.32). The Drive sheet section 06 gives no dimensions; these follow the existing file scale and the game's raid fit.
- Origin: ground centre between the feet, front -Z (+Y up; Blender front +Y). Root node `RaiderNight_Root`. Table positions are model-space bind-pose rest metres.
- **Mesh nodes (5 draws):** `RaiderNight_Body`, `RaiderNight_Gear_Coat`, `RaiderNight_Gear_Head` (hood + mask), `RaiderNight_Gear_Bat`, `RaiderNight_ink`.
- **Rig (exact, same as the existing file):** skin `RaiderNight_Armature`, 19 bones — `hips, spine, chest, neck, head, shoulder.L, shoulder.R, upper_arm.L, upper_arm.R, lower_arm.L, lower_arm.R, hand.L, hand.R, upper_leg.L, upper_leg.R, lower_leg.L, lower_leg.R, foot.L, foot.R`. `.L` = -X, `.R` = +X. No other bones; no IK/constraints exported.
- **Clips (exact 17 names):** `Idle, Walk, SkatePush, SkateCruise, Ollie, Brake, Fall, BikePedal, Sit, CarDrive, SkateGlide, SkateOllie, Bail, IdleLook, EmoteWave, Point, Victory`. Used by raids: `Idle` (breathing, bat resting at the side), `Walk` (steady approach, ~1.1 m/s; the lowest ink hull point is clamped to y = 0 each frame and half-cycle; the painted shell stays 1.62-10.22 mm above y = 0), `Point` (bat swing / attack one-shot, no jump, Body and ink stay on or above y = 0). Other slots (includes the 12 `MODEL_PACK.riderClips` names and the legacy aliases) are short low-key reuse clips derived from Idle/Walk, present by name only; every clip is grounded on or above y = 0.

## Parts (painted meshes `RaiderNight_Body`, `RaiderNight_Gear_Coat`, `RaiderNight_Gear_Head`, `RaiderNight_Gear_Bat`, one atlas `mat_raider-night`, 1024 px; hull rule in Ink)

### RaiderNight_Body

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Bone weight | Colour | Tris | Hull |
|---|---|---|---|---|---|---|---|
| Head | sphere-ish low-poly | 0.19 × 0.23 × 0.21 | 0, 1.65, -0.02 | head | #575B55 lifted balaclava, 3 clean bands + two narrow split skin eye slits #B5805A (no visor, no goggles) | 300 | hull |
| Neck | cylinder Ø 0.11 × 0.10 | 0.11 × 0.1 × 0.11 | 0, 1.51, 0 | neck | #55554E charcoal | 52 | hull |
| Torso | box-ish, chest plane | 0.4 × 0.46 × 0.24 | 0, 1.22, 0 | spine 0.4, chest 0.6 | #55554E charcoal, crisp seam + 2 square fasteners | 220 | hull |
| Trousers_Waist | box | 0.36 × 0.16 × 0.23 | 0, 0.94, 0 | hips | #505A5E asphalt, crisp joint line + square laces | 160 | hull |
| Thigh_L | tapered box | 0.14 × 0.44 × 0.16 | -0.1, 0.68, 0 | upper_leg.L | #505A5E asphalt, crisp joint lines + square laces | 140 | hull |
| Thigh_R | tapered box | 0.14 × 0.44 × 0.16 | 0.1, 0.68, 0 | upper_leg.R | #505A5E asphalt, crisp joint lines + square laces | 140 | hull |
| Shin_L | tapered box | 0.12 × 0.4 × 0.14 | -0.1, 0.26, 0 | lower_leg.L | #505A5E asphalt, knee patch #6E7048 | 130 | hull |
| Shin_R | tapered box | 0.12 × 0.4 × 0.14 | 0.1, 0.26, 0 | lower_leg.R | #505A5E asphalt, knee patch #6E7048 | 130 | hull |
| Boot_L | box + toe box + heel | 0.15 × 0.22 × 0.28 | -0.1, 0.11, -0.04 | foot.L | #4C4C4A boot, sole #3E4A54, crisp laces | 170 | hull |
| Boot_R | box + toe box + heel | 0.15 × 0.22 × 0.28 | 0.1, 0.11, -0.04 | foot.R | #4C4C4A boot, sole #3E4A54, crisp laces | 170 | hull |
| Mits_L | box + thumb | 0.11 × 0.18 × 0.09 | -0.335, 0.87, 0.02 | hand.L | #6E7048 wool, crisp cuff + stud | 120 | hull |
| Mits_R | box + thumb | 0.11 × 0.18 × 0.09 | 0.335, 0.87, 0.02 | hand.R | #6E7048 wool, crisp cuff + stud | 120 | hull |
| Knee_Pad_L | domed pad | 0.13 × 0.16 × 0.1 | -0.1, 0.46, -0.09 | lower_leg.L | #6E7048, crisp rim + square stud | 64 | hull |
| Knee_Pad_R | domed pad | 0.13 × 0.16 × 0.1 | 0.1, 0.46, -0.09 | lower_leg.R | #6E7048, crisp rim + square stud | 64 | hull |
| Leg_Wrap_L | wound wrap | 0.14 × 0.18 × 0.16 | -0.1, 0.19, 0 | lower_leg.L | #D6C3A3 canvas, crisp wrap stripes + rim + stud | 80 | hull |
| Leg_Wrap_R | wound wrap | 0.14 × 0.18 × 0.16 | 0.1, 0.19, 0 | lower_leg.R | #D6C3A3 canvas, crisp wrap stripes + rim + stud | 80 | hull |

### RaiderNight_Gear_Coat

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Bone weight | Colour | Tris | Hull |
|---|---|---|---|---|---|---|---|
| Coat_Body | long box shell, open front | 0.44 × 0.84 × 0.25 | 0, 0.92, 0.04 | chest 0.4, spine 0.4, hips 0.2 | #55554E charcoal, crisp seam/lapel/hem lines + 4 square fasteners (no white patch) | 360 | hull |
| Coat_Skirt_L | lower coat tail | 0.13 × 0.4 × 0.22 | -0.175, 0.42, 0.07 | upper_leg.L 0.6, hips 0.4 | #55554E charcoal, crisp hem line + fastener | 48 | hull |
| Coat_Skirt_R | lower coat tail | 0.13 × 0.4 × 0.22 | 0.175, 0.42, 0.07 | upper_leg.R 0.6, hips 0.4 | #55554E charcoal, crisp hem line + fastener | 48 | hull |
| Coat_Sleeve_Upper_L | tapered sleeve | 0.16 × 0.32 × 0.13 | -0.315, 1.3, 0.01 | upper_arm.L | #55554E charcoal, crisp seam/cuff lines + fastener | 120 | hull |
| Coat_Sleeve_Upper_R | tapered sleeve | 0.16 × 0.32 × 0.13 | 0.315, 1.3, 0.01 | upper_arm.R | #55554E charcoal, crisp seam/cuff lines + fastener | 120 | hull |
| Coat_Sleeve_Fore_L | tapered sleeve + cuff | 0.12 × 0.28 × 0.11 | -0.335, 1, 0.02 | lower_arm.L | #55554E charcoal, cuff #505A5E | 110 | hull |
| Coat_Sleeve_Fore_R | tapered sleeve + cuff | 0.12 × 0.28 × 0.11 | 0.335, 1, 0.02 | lower_arm.R | #55554E charcoal, cuff #505A5E | 110 | hull |
| Coat_Shoulder_L | shoulder mantle | 0.12 × 0.1 × 0.2 | -0.18, 1.41, 0.02 | chest | #55554E charcoal, crisp seam + 2 square fasteners | 48 | hull |
| Coat_Shoulder_R | shoulder mantle | 0.12 × 0.1 × 0.2 | 0.18, 1.41, 0.02 | chest | #55554E charcoal, crisp seam + 2 square fasteners | 48 | hull |
| Coat_Lapel_L | front lapel strip | 0.05 × 0.46 × 0.035 | -0.08, 1.1, -0.115 | chest | #55554E charcoal, crisp edge lines + 2 square fasteners | 48 | hull |
| Coat_Lapel_R | front lapel strip | 0.05 × 0.46 × 0.035 | 0.08, 1.1, -0.115 | chest | #55554E charcoal, crisp edge lines + 2 square fasteners | 48 | hull |
| Scarf_Wrap | neck wrap | 0.26 × 0.1 × 0.25 | 0, 1.47, 0 | neck 0.5, chest 0.5 | #B85E3A rust, crisp wrap lines + knot | 72 | hull |
| Scarf_Tail | hanging scarf end | 0.08 × 0.24 × 0.04 | -0.115, 1.3, -0.11 | chest 0.6, spine 0.4 | #B85E3A rust, crisp wrap lines + knot | 60 | hull |
| Pack_Body | pack box | 0.3 × 0.34 × 0.16 | 0, 1.24, 0.24 | chest 0.8, spine 0.2 | #8A9A6B sage, crisp flap + leather straps + square steel buckles | 120 | hull |
| Pack_Roll | bedroll cylinder, axis X | 0.36 × 0.13 × 0.13 | 0, 1.47, 0.2 | chest | #E8DFC8 canvas, crisp tie straps + square steel buckles | 48 | hull |
| Pack_Strap_L | strap over shoulder | 0.05 × 0.36 × 0.3 | -0.12, 1.36, 0 | chest | #6B4630 leather, crisp edges + square steel buckle | 40 | hull |
| Pack_Strap_R | strap over shoulder | 0.05 × 0.36 × 0.3 | 0.12, 1.36, 0 | chest | #6B4630 leather, crisp edges + square steel buckle | 40 | hull |
| Belt | waist belt over coat | 0.46 × 0.07 × 0.26 | 0, 0.9, 0 | hips | #6B4630 leather, #8B939C square buckle | 60 | hull |
| Hip_Pouch | belt pouch, left hip | 0.1 × 0.13 × 0.08 | -0.2, 0.84, -0.06 | hips | #6B4630 leather, crisp flap + square buckle | 24 | hull |

### RaiderNight_Gear_Head

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Bone weight | Colour | Tris | Hull |
|---|---|---|---|---|---|---|---|
| Hood_Crown | box-ish low cowl, front edge above the eye slit | 0.25 × 0.19 × 0.24 | 0, 1.765, 0.05 | head | #55554E charcoal, 3 bands + crisp folds (no arch blob, no V stroke) | 140 | hull |
| Hood_Brim | brim ledge over the mask | 0.2 × 0.04 × 0.08 | 0, 1.72, -0.07 | head | #55554E charcoal, crisp rim line | 40 | hull |
| Hood_Collar | box | 0.3 × 0.14 × 0.26 | 0, 1.57, 0.04 | chest 0.5, neck 0.5 | #434D54 lifted collar, crisp fold lines | 48 | hull |
| Mask_Face | box, flat front | 0.18 × 0.12 × 0.05 | 0, 1.57, -0.125 | head | #E8DFC8 cream bands + #B85E3A rust stripe, crisp stitches + 2 small top fasteners, lower corner stitches | 36 | hull |
| Mask_Nose | nose ridge wedge | 0.05 × 0.06 × 0.05 | 0, 1.545, -0.15 | head | #E8DFC8 cream bands + #B85E3A rust stripe, crisp stitches | 24 | hull |
| Mask_Strap_L | box strap | 0.03 × 0.04 × 0.22 | -0.1, 1.59, 0 | head | #E8DFC8 cream bands + #B85E3A rust stripe, crisp stitches + fastener | 24 | hull |
| Mask_Strap_R | box strap | 0.03 × 0.04 × 0.22 | 0.1, 1.59, 0 | head | #E8DFC8 cream bands + #B85E3A rust stripe, crisp stitches + fastener | 24 | hull |

### RaiderNight_Gear_Bat

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Bone weight | Colour | Tris | Hull |
|---|---|---|---|---|---|---|---|
| Bat_Handle | handle, 8-sided, in the right mitten grip | 0.034 × 0.55 × 0.034 | 0.335, 1.045, 0 | hand.R | #94745C wood, crisp grain + #55554E tape bands | 44 | hull |
| Bat_Knob | knob | 0.04 × 0.03 × 0.04 | 0.335, 0.755, 0 | hand.R | #8C6E50 wood, crisp grain + #55554E tape band | 28 | hull |
| Bat_Taper | taper | 0.044 × 0.24 × 0.044 | 0.335, 1.38, 0 | hand.R | #94745C wood, crisp grain + #55554E tape band | 40 | hull |
| Bat_Barrel | barrel, 8-sided | 0.07 × 0.42 × 0.07 | 0.335, 1.49, 0 | hand.R | #B0855A wood, crisp grain + #55554E tape band | 72 | hull |

## Ink (all hulled parts, class thickness 0.012 m)

- **Ink mesh:** `RaiderNight_ink`
- Solidify 0.012 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Class ink thickness from `models/STYLE_BLENDER.md` (rider = 0.012 m).
- **Hull manifest:** 46 hull, 0 detail parts (46 rows). Hull: Head, Neck, Torso, Trousers_Waist, Thigh_L, Thigh_R, Shin_L, Shin_R, Boot_L, Boot_R, Mits_L, Mits_R, Knee_Pad_L, Knee_Pad_R, Leg_Wrap_L, Leg_Wrap_R, Coat_Body, Coat_Skirt_L, Coat_Skirt_R, Coat_Sleeve_Upper_L, Coat_Sleeve_Upper_R, Coat_Sleeve_Fore_L, Coat_Sleeve_Fore_R, Coat_Shoulder_L, Coat_Shoulder_R, Coat_Lapel_L, Coat_Lapel_R, Scarf_Wrap, Scarf_Tail, Pack_Body, Pack_Roll, Pack_Strap_L, Pack_Strap_R, Belt, Hip_Pouch, Hood_Crown, Hood_Brim, Hood_Collar, Mask_Face, Mask_Nose, Mask_Strap_L, Mask_Strap_R, Bat_Handle, Bat_Knob, Bat_Taper, Bat_Barrel. Detail: none.
- Hull rule: every `hull` row has min dimension ≥ 0.028 m (2 × 0.012 m ink + 0.004 m painted core). `detail` rows are only sub-threshold small parts (max dimension ≤ 0.20 m) left as painted detail on their carrier.
- Ink material `ink`: base #2A1C14, roughness 1.0, metallic 0, specular 0, emission 0, alpha 1, backface culling ON, no `COLOR_0` (the 3-step `Col` vertex colour is on the painted mesh only).
- Painted material `mat_raider-night`: one 1024 px sRGB atlas, roughness 0.95, metallic 0, specular 0.10 (GLB KHR_materials_specular specularFactor 0.2), backface culling OFF, no other maps; `Col` 3-step vertex colour (light/mid/dark) is on the painted mesh only. Ink coverage max 0.012 m (12 mm, limit 45 mm).

## Atlas

- One 1024 × 1024 sRGB atlas `models/raider-night/raider-night-paint.png`, 46 square tiles, shelf-packed to used height 912 px (3 × 256, 1 × 224, 2 × 176, 5 × 160, 11 × 128, 2 × 112, 12 × 96, 10 × 64), canvas background #4C4238. Each tile is laid out as 2x2 quadrants for the four side faces (front/back/left/right) plus a bottom strip for the top/bottom cap faces; every tile is painted on its own sub-image, so nothing bleeds between tiles. The stale `models/raider-night/build/raider-night-paint.png` was deleted; the build reads the root atlas.
- Clean paint: 3 hard value bands with crisp boundaries plus crisp edge lines on every part; part-specific crisp marks only: Head clean 3-band balaclava with two narrow split skin eye slits #B5805A and no visor lenses; hood 3 bands + crisp folds/rim with no V stroke; mask cream bands + rust stripe + crisp stitches + 2 small top fasteners and lower corner stitches; coat 3 hard bands, crisp lapel/seam/cuff/hem lines and square fasteners, no white patch; scarf rust 3 bands + crisp wrap lines + knot; pack crisply outlined flap, tie straps and square buckles, no pale square; boots/legs asphalt 3 bands + crisp joint lines + square laces; mitts/leg wraps/knee pads crisp cuff, wrap stripes, rim and stud; bat 3 wood bands + crisp grain + tape band. No hatch/grid/plaid, wear blobs, dust blobs, scratches, smear marks, grain dashes or random shapes.
- Saved-PNG luma asserts in `paint_atlas.py` and `precheck_layout.py`: lift floor 48.5 on both Rec.601 and Rec.709; saved PNG PIL `convert("L")` min ≥ 44.5 and Rec.709 min ≥ 44.0 globally and per tile, dark cloth/vise/leg tiles PIL min ≥ 48.0. Actual saved PNG: PIL min 49, Rec.709 min 48.86, worst tile Boot_L 49.00/48.86, dark parts PIL min 49. `precheck_layout.py` prints the `LUMA` line; `build.log` records it.

## Collision and use

- Collision box: x -0.395..0.395, y 0.00..1.86, z -0.18..0.32 m — matches Bounds and part-table AABB.
- Game collision: raider capsule from the controller (not the mesh); height 1.86 m in the hood; feet at y 0, forward -Z.
- Player use: night raid enemy A (bat variant); weapon bat is held at his right side in `RaiderNight_Gear_Bat` (hand.R), dims match `weapon-bat` (0.78 m long, barrel down).

## Sheet traps

- **Old brief superseded:** `models/README.md` / `models.json` describe `raider-night` as "pipe club, no gun". The owner's current Drive ref sheet shows Raider A with a **baseball bat** and a mask, and allows guns (Raider C has the rifle, in `raider-night-c.md`). Build the sheet look.
- The Drive `roger-night-raid-ref-sheet.webp` is an environment sheet: no turnaround dimensions and no raider palette of its own; section 08 palette hexes are: cream house #E8DFC8, ink night #1E2A32, sage #8A9A6B, rust #B85E3A, weathered wood #8C7A64, wet asphalt #3A4448, floodlight warm #F5D9A0. Painted dark cloth values are lifted (#575B55 balaclava, #55554E charcoal, #505A5E asphalt, #4C4C4A boot, #3E4A54 sole, #434D54 collar) to meet the PIL luma floor; do not scale from the picture.
- The Drive ref files `roger-raider-ref-sheet.webp` and `roger-raider-variants-ref-sheet.webp` are the gear/detail target: patched jacket, rust scarf, backpack + bedroll, knee pads, leg wraps. A crowbar is NOT adopted — the Drive night raid sheet and this spec define the bat.
- `RaiderNight_Bat` inside the model uses the same dimensions as `weapon-bat.glb` but is a separate skinned mesh in this file (plain GLB, no external links). Do not reference `weapon-bat.glb`.
- Sheet text ("RAIDER A — BAT / MASK", "SILHOUETTE FIRST", "HOODS + MASKS", "2–4 GROUP") is sheet chrome, not mesh text.
- No readable text, lettering or logos on mask, coat, pack or bat.
- Hood crown top is y 1.86 m; bat is held at his right side (handle y 0.77..1.19, barrel y 1.28..1.70) and stays inside the 0.79 m width (barrel x 0.30..0.37).
- 4 gear pieces are merged into 3 removable gear meshes (hood + mask in `Gear_Head`), so Body + 3 gear + ink = 5 draws matching the existing file under the gear waiver. Every part is ≥ 0.028 m, so all rows are hulled (Detail: none).
- Clip ground contact: `Walk` clamps the lowest ink hull point to y = 0 on every frame (half-cycle checks at frames 0, 6, 12, 18, 24 are 0.0, -0.0, 0.0, -0.0, 0.0 m); the painted shell stays 1.62-10.22 mm above y = 0 (measured per-frame paint min); `Point` keeps Body paint and ink on or above y = 0 (min z 0.00020 m, paint 0.00299 m, ink 0.00020 m); all 17 clips have min z >= 0 in `build/clip_check.json` and `precheck_layout.py`.

## Fix pass notes

- Baseline live head `43121d2fb84e68a58ccc49fd6d0db9bdde18b7e9` (692,084 B): judge 1/10 FAIL (PIL min 42, 262,327 px under 44, 16 tiles under 45, canvas background under 44, weak lift floor 42 with no saved-PNG assert, no precheck, hatch/blobs on 20+ tiles, Walk hover 1.5–5.8 cm, Point -5.2 cm below ground at t 0.53, stale docs). Passes kept: node contract, 19 bones, 17 clips, weights/bind pose, 4,232 paint + 4,232 ink = 8,464 tris, 5 draws / 2 materials gear waiver, one 1024 atlas, 0.012 m ink, no lettering.
- This fix pass (fixpass4): clean 3-band/crisp-line paint on all 46 tiles (hatch/wear/blobs/scratches removed, stale build PNG deleted); palette/background lifted and saved-PNG assertions added (PIL min 49, Rec.709 min 48.86, per tile, dark >= 48); `precheck_layout.py` added (parts, tris, bounds, tiles, saved-PNG luma, GLB nodes/19 bones/17 clips, Walk/Point ground contact); build script clamps the Walk ink hull to y = 0 and clamps Point/all clips with `clip_check.json` and logs `CLIPCHECK`, `LUMA`, `PRECHECK_OK`; painted specular set to 0.10 (GLB specularFactor 0.2); ref sheet Drive citation and palette hexes updated; Head/Mask/Hood/coat/pack/boot/bat rows synced; Atlas and Current pass gates added. GLB 636,532 B, SHA-256 `13e4e44cb6dc3bea1d56cb46b3499533909060fff2f44f082e9fa94b81e93148`; bounds/collision unchanged. Blender audit log kept as is (`build/audit.log`, 11/11 PASS at the previous 636,752 B build); renders `renders/raider-night/raider_fp5_*` (front/back/side/head/head_side, Idle/Walk/Point poses, `raider_fp5_ingame_390x844.png`, `raider_fp5_ingame_front_right_390x844.png`, viewer `in_game_viewer.html`, run log `in_game_run.log`). `tools/verify_game_glb.py` is not present on this branch and was not created.
- Pre-merge fix pass 5: painted specular restored to 0.10 (GLB specularFactor 0.2); docs cite the real Drive ref files; Atlas text matches 2x2 quadrants + bottom strip; Walk text says ink hull clamped to 0, painted shell 1.62-10.22 mm above; Head split into two narrow eye slits; Hood_Crown stray V stroke dropped; Mask_Face reduced to 2 small top fasteners with lower corner stitches; viewer page committed and front-right 390x844 shot added; branch rebased on `2559df44ae5a8a7df8f9b8ac59b99b820f94fcba`.

## Done when

- [ ] Bounds: x -0.395..0.395, y 0.00..1.86, z -0.18..0.32 m
- [ ] Collision box matches Bounds: x -0.395..0.395, y 0.00..1.86, z -0.18..0.32 m
- [ ] Budget: paint tris 4232 / cap 6000; ink tris 4232; total 8464 / cap 12000; draws 5 / max 5; materials 2 / max 2; atlas 1024 px; GLB < 1400 KB
- [ ] Current pass gates: paint <= 6,000; total <= 20,000; draws <= 5 under gear waiver; GLB < 1.5 MB; one 1024 atlas; PIL luma floor >= 44.5; ink <= 45 mm; no lettering
- [ ] Hull manifest: 46 hull, 0 detail parts (see Ink)
- [ ] Nodes: `RaiderNight_Root`, `RaiderNight_Armature` (skin, 19 bones), `RaiderNight_Body`, `RaiderNight_Gear_Coat`, `RaiderNight_Gear_Head`, `RaiderNight_Gear_Bat`, `RaiderNight_ink`.
- [ ] 17 clips exist with the exact names above; height 1.86 m to hood top, width 0.79 m, feet at y 0, front -Z; Walk ink hull clamped to y = 0 (paint shell 1.62-10.22 mm above) and Point/ink on or above y = 0.
- [ ] GLB plain, embedded texture, no Draco/meshopt; `models/_lib/audit_model.py` passes 11/11 (`rider` class; waiver in header for the existing 5-draw gear layout); `precheck_layout.py` -> `PRECHECK_OK`.

<!-- fixpass10-raider-night-forms -->
<!-- fixpass4-raider-night-clean-paint-luma-48 -->
<!-- fixpass5-raider-night-premerge -->
