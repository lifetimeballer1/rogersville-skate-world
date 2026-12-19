# raider-night-c

- **Ref:** Drive Refs `roger-night-raid-ref-sheet.webp` section 06 **RAIDER C — RIFLE** plus palette section 08; gear/detail cross-check against Drive ref files `roger-raider-variants-ref-sheet.webp` and `roger-raider-ref-sheet.webp`. **Id:** `raider-night-c` — new variant id, convention `MODEL_IDS.raiders.nightC`, file `models/raider-night-c/raider-night-c.glb`; not wired in `web/model_pack.js` yet. Shares the 19-bone skeleton, 17 clip names, 1.86 m height and 33-part contract (32 hull + detail lens) with raider A and B. **File:** `models/raider-night-c/raider-night-c.glb`.
- **One line:** Night raider C: cap-wearing, cloth-masked scavenger in a dark slate-blue hooded jacket with an olive rucksack, leather trim, brown boots and a scoped bolt-action rifle slung vertically on the right side of the pack.
- **Class:** rider
- **Ink thickness:** 0.012 m
- **Size (W × D × H):** 0.74 × 0.61 × 1.86 m
- **Bounds (x, y, z):** x -0.37..0.37, y 0.00..1.86, z -0.19..0.42 m
- **Collision box:** x -0.37..0.37, y 0.00..1.86, z -0.19..0.42 m
- **Waiver:** 5 draws / 2 materials: Body + 3 removable gear meshes (`RaiderNightC_Gear_Hood`, `RaiderNightC_Gear_Pack`, `RaiderNightC_Gear_Rifle`) + one merged ink mesh, all paint on one atlas material. Draw count matches the rider gear waiver (5 draws) and raider A/B.

## Ref comparison (Drive Refs, checked before building)

Drive file `roger-night-raid-ref-sheet.webp` (1792×1344) section 06 and palette section 08 show Raider C as:

- **Head:** dark baseball cap with a flat front brim; dark cloth mask over nose and mouth; warm tan skin visible around the eyes; dark hair at the sides/back.
- **Neck:** hood of the jacket bunched behind and around the neck (no long scarf tail).
- **Body:** dark slate-blue/teal hooded rain jacket with zip front, pockets and dark cuffs; dark slate trousers; bare tan hands; scuffed brown/tan boots with light tan/cream soles.
- **Pack:** olive/grey-green rucksack with brown leather bottom and pocket outline, leather over-shoulder straps and metal buckles.
- **Rifle:** old scoped bolt-action rifle slung vertically along the right side of the pack: barrel up above the right shoulder, wood stock down to the waist, steel barrel, dark receiver and scope. The sheet shows no baton on Raider C; no baton is built. The boss decision stands: no baton geometry.
- **Palette section 08:** cream house `#E8DFC8`, ink night `#1E2A32`, sage fog `#8A9B8B`, rust `#B15E3A`, weathered wood `#8C7A64`, wet asphalt `#3A4448`, floodlight warm `#F5D9A0`.

Model match: `Hood_Crown` is a cap crown + flat front brim (132 tris) with 3 hard value bands, 3 vertical panel seams at u 0.25 / 0.50 / 0.75 and one brim/cuff band line at v ~0.78 (no plaid grid, plain bottom strip, no ticks); `Mask_Face` is dark cloth `#405661` with 3 rules + 5 ticks + 3 strokes (top lift 0, no steel studs, no cream/rust stripe); `Head` front has a warm tan `#C9936B` eye band under the brim with dark brow `#4A3628` and two clear eye slots `#352A22`; `Hood_Collar` is the bunched dark teal hood `#405661`; `Jacket_Body` is dark slate-blue `#48606D` with open zip front, pocket outlines and dark cloth buttons (no steel on cloth); trousers are wet-asphalt `#55636A` with sage-dark `#6E786C` knee patches; `Mits_L/R` are bare tan hands `#C9936B` with `#405661` cuffs; boots are brown `#6B5A48` with light tan `#E2D0AA` soles and dark lace eyelets; `Pack_Body` is olive `#758776` with leather `#7A6650` bottom band, pocket outline and 2 dark-framed buckle bars with steel bars (no seam grid); vertical over-shoulder leather chest straps `#7A6650` carry steel `#B9C0C8` buckles `Strap_Buckle_1/2`; the rifle has a tapered wood `#7A5A3E` stock with a dark butt pad, dark gunmetal `#526069` receiver, dark scope `#48545C` shifted 0.01 m outboard of the receiver, steel `#B9C0C8` barrel and a matte cool `#6C8CA0` scope lens detail. Steel appears only on real hardware: `Strap_Buckle_1/2`, the `Pack_Body` buckle bars, `R_Barrel` and the scope hardware. The top value band on dark cloth is lifted for the 390x844 night read; the mask top lift is 0. Distinct silhouette from A/B: cap + brim, bunched hood, pack + slung rifle instead of hood + long coat + bat or beanie + hand flashlight.

## Size, grid, origin

- W × D × H: 0.74 × 0.61 × 1.86 m (header = part-table bounds = collision box = Done-when bounds).
- Height: **1.86 m** to top of cap crown and rifle barrel (same as raider A/B). Width **0.74 m** (sleeve outer faces at x ±0.37). Depth **0.61 m** (strap buckles front z -0.19, pack/stock back z +0.42). Sheet section 06 gives no dimensions; follow raider A/B scale.
- Origin: ground centre between the feet, front -Z (+Y up; Blender front +Y). Root node `RaiderNightC_Root`. Table positions are model-space bind-pose rest metres.
- **Mesh nodes (5 draws):** `RaiderNightC_Body`, `RaiderNightC_Gear_Hood` (cap + brim, bunched hood, mask, 2 straps), `RaiderNightC_Gear_Pack` (pack body, 2 over-shoulder straps, 2 buckles), `RaiderNightC_Gear_Rifle` (stock, receiver, scope, barrel, scope lens detail), `RaiderNightC_ink`.
- **Rig (exact, same 19 bone names as raider A/B):** skin `RaiderNightC_Armature` — `hips, spine, chest, neck, head, shoulder.L, shoulder.R, upper_arm.L, upper_arm.R, lower_arm.L, lower_arm.R, hand.L, hand.R, upper_leg.L, upper_leg.R, lower_leg.L, lower_leg.R, foot.L, foot.R`. `.L` = -X, `.R` = +X. No other bones; no IK/constraints exported.
- **Clips (exact 17 names, same as raider A/B):** `Idle, Walk, SkatePush, SkateCruise, Ollie, Brake, Fall, BikePedal, Sit, CarDrive, SkateGlide, SkateOllie, Bail, IdleLook, EmoteWave, Point, Victory`. Used by raids: `Idle` (rifle slung, relaxed breathing scan), `Walk` (cautious approach ~1.1 m/s, relaxed opposite arm swing), `Point` (aim / point-forward one-shot, no jump). Other slots (includes the 12 `MODEL_PACK.riderClips` names and the legacy aliases) are short low-key reuse clips present by name only.

## Parts (painted meshes `RaiderNightC_Body`, `RaiderNightC_Gear_Hood`, `RaiderNightC_Gear_Pack`, `RaiderNightC_Gear_Rifle`, one atlas `mat_raider-night-c`, 1024 px; hull rule in Ink)

### RaiderNightC_Body

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Bone weight | Colour | Tris | Hull |
|---|---|---|---|---|---|---|---|
| Head | sphere-ish low-poly | 0.18 × 0.22 × 0.20 | 0, 1.66, -0.02 | head | #4E4236 dark hair, warm tan #C9936B eye band, dark brow #4A3628, two eye slots #352A22 | 300 | hull |
| Neck | cylinder Ø 0.11 × 0.10 | 0.11 × 0.10 × 0.11 | 0, 1.51, 0 | neck | #405661 hood cloth | 52 | hull |
| Torso | box-ish | 0.42 × 0.48 × 0.25 | 0, 1.22, 0 | spine 0.4, chest 0.6 | #46545C dark shirt, dark cloth buttons (no steel) | 220 | hull |
| Trousers_Waist | box | 0.36 × 0.16 × 0.23 | 0, 0.94, 0 | hips | #55636A wet asphalt lifted, dark belt line | 160 | hull |
| Thigh_L | tapered box | 0.15 × 0.44 × 0.17 | -0.1, 0.68, 0 | upper_leg.L | #55636A wet asphalt lifted | 140 | hull |
| Thigh_R | tapered box | 0.15 × 0.44 × 0.17 | 0.1, 0.68, 0 | upper_leg.R | #55636A wet asphalt lifted | 140 | hull |
| Shin_L | tapered box | 0.12 × 0.40 × 0.14 | -0.1, 0.26, 0 | lower_leg.L | #55636A wet asphalt lifted, knee patch #6E786C sage-dark paint | 130 | hull |
| Shin_R | tapered box | 0.12 × 0.40 × 0.14 | 0.1, 0.26, 0 | lower_leg.R | #55636A wet asphalt lifted, knee patch #6E786C sage-dark paint | 130 | hull |
| Boot_L | box + toe box | 0.12 × 0.18 × 0.28 | -0.1, 0.09, -0.04 | foot.L | #6B5A48 brown boot, light tan sole #E2D0AA, dark lace eyelets | 170 | hull |
| Boot_R | box + toe box | 0.12 × 0.18 × 0.28 | 0.1, 0.09, -0.04 | foot.R | #6B5A48 brown boot, light tan sole #E2D0AA, dark lace eyelets | 170 | hull |
| Mits_L | box + thumb | 0.09 × 0.15 × 0.06 | -0.30, 0.87, 0.02 | hand.L | #C9936B bare tan hand, #405661 cuff | 120 | hull |
| Mits_R | box + thumb | 0.09 × 0.15 × 0.06 | 0.30, 0.87, 0.02 | hand.R | #C9936B bare tan hand, #405661 cuff | 120 | hull |
| Jacket_Body | box shell, hooded rain jacket | 0.47 × 0.54 × 0.26 | 0, 1.22, 0.06 | spine 0.5, chest 0.5 | #48606D dark slate-blue, open shirt front #46545C, pocket outlines, dark cloth buttons | 320 | hull |
| Jacket_Hem | box | 0.46 × 0.12 × 0.26 | 0, 0.90, 0.06 | hips 0.6, spine 0.4 | #3E525C dark hem | 48 | hull |
| Jacket_Sleeve_Upper_L | tapered sleeve | 0.16 × 0.32 × 0.13 | -0.29, 1.30, 0.02 | upper_arm.L | #48606D dark slate-blue | 120 | hull |
| Jacket_Sleeve_Upper_R | tapered sleeve | 0.16 × 0.32 × 0.13 | 0.29, 1.30, 0.02 | upper_arm.R | #48606D dark slate-blue | 120 | hull |
| Jacket_Sleeve_Fore_L | tapered sleeve + cuff | 0.12 × 0.28 × 0.11 | -0.28, 1.00, 0.02 | lower_arm.L | #48606D, cuff #405661 | 110 | hull |
| Jacket_Sleeve_Fore_R | tapered sleeve + cuff | 0.12 × 0.28 × 0.11 | 0.28, 1.00, 0.02 | lower_arm.R | #48606D, cuff #405661 | 110 | hull |

### RaiderNightC_Gear_Hood

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Bone weight | Colour | Tris | Hull |
|---|---|---|---|---|---|---|---|
| Hood_Crown | cap crown + flat brim | 0.25 × 0.16 × 0.30 | 0, 1.78, -0.01 | head | #43545B dark cap, 3 value bands + 3 panel seams at u 0.25 / 0.50 / 0.75 + one brim/cuff band line at v ~0.78 (no plaid grid, plain bottom strip) | 132 | hull |
| Hood_Collar | box, bunched hood | 0.30 × 0.16 × 0.26 | 0, 1.60, 0.05 | chest 0.5, neck 0.5 | #405661 dark teal hood, crisp fold lines | 48 | hull |
| Mask_Face | box, flat front | 0.17 × 0.16 × 0.04 | 0, 1.565, -0.11 | head | #405661 dark cloth mask, 3 rules + 5 ticks + 3 strokes (top lift 0, no steel studs, no stripe) | 36 | hull |
| Mask_Strap_L | box strap, tucked flush | 0.03 × 0.04 × 0.22 | -0.075, 1.60, 0 | head | #405661 dark cloth, no tick rows on front/back keys (no steel stud) | 24 | hull |
| Mask_Strap_R | box strap, tucked flush | 0.03 × 0.04 × 0.22 | 0.075, 1.60, 0 | head | #405661 dark cloth, no tick rows on front/back keys (no steel stud) | 24 | hull |

### RaiderNightC_Gear_Pack

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Bone weight | Colour | Tris | Hull |
|---|---|---|---|---|---|---|---|
| Pack_Body | rounded box, rucksack | 0.34 × 0.44 × 0.22 | 0, 1.22, 0.29 | chest 0.8, spine 0.2 | #758776 olive pack, leather #7A6650 bottom, pocket outline, 2 dark-framed buckles with steel bars (no seam grid) | 240 | hull |
| Pack_Straps_L | box over-shoulder vertical chest strap | 0.05 × 0.42 × 0.065 | -0.13, 1.25, -0.1425 | chest | #7A6650 leather, stitch rows (no steel stud) | 32 | hull |
| Pack_Straps_R | box over-shoulder vertical chest strap | 0.05 × 0.42 × 0.065 | 0.13, 1.25, -0.1425 | chest | #7A6650 leather, stitch rows (no steel stud) | 32 | hull |
| Strap_Buckle_1 | box buckle | 0.04 × 0.05 × 0.03 | -0.13, 1.34, -0.175 | chest | #B9C0C8 steel | 24 | hull |
| Strap_Buckle_2 | box buckle | 0.04 × 0.05 × 0.03 | 0.13, 1.34, -0.175 | chest | #B9C0C8 steel | 24 | hull |

### RaiderNightC_Gear_Rifle

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Bone weight | Colour | Tris | Hull |
|---|---|---|---|---|---|---|---|
| R_Butt_Stock | tapered box, wood stock | 0.055 × 0.30 × 0.09 | 0.205, 1.11, 0.375 | chest 0.7, spine 0.3 | #7A5A3E wood, tapered to the wrist, dark butt pad | 48 | hull |
| R_Receiver | box, bevelled | 0.05 × 0.28 × 0.07 | 0.205, 1.40, 0.38 | chest 0.7, spine 0.3 | #526069 gunmetal, ejection port + bolt handle marks (no text) | 56 | hull |
| R_Scope | cylinder Ø 0.046 × 0.23 | 0.046 × 0.23 × 0.046 | 0.257, 1.44, 0.38 | chest 0.7, spine 0.3 | #48545C dark scope, steel mount bands | 48 | hull |
| R_Barrel | cylinder Ø 0.032 × 0.32 | 0.032 × 0.32 × 0.032 | 0.208, 1.70, 0.385 | chest 0.7, spine 0.3 | #B9C0C8 steel, dark bore | 64 | hull |
| R_Scope_Lens | disc Ø 0.032 × 0.012 | 0.032 × 0.012 × 0.032 | 0.257, 1.561, 0.38 | chest 0.7, spine 0.3 | #6C8CA0 matte cool lens (no emission) | 24 | detail |

## Atlas

- One 1024 px sRGB hand-painted atlas `models/raider-night-c/raider-night-c-paint.png` (19,377 bytes), 33 square tiles, used height 736 px, canvas `#4C4238`, paint seam-line ink `#4A3B30` (painted detail lines only; the 3D ink material is `#2A1C14`); the stale `models/raider-night-c/build/raider-night-c-paint.png` was deleted.
- Layout: per-tile 2x2 quadrants for front/back/left/right plus per-tile top + bottom strips at v 0.93-0.99, UV fractions: front `(0.02,0.02,0.46,0.44)`, back `(0.54,0.02,0.98,0.44)`, left `(0.02,0.48,0.46,0.90)`, right `(0.54,0.48,0.98,0.90)`, top `(0.02,0.93,0.48,0.99)`, bottom `(0.52,0.93,0.98,0.99)`. Tile sizes: 256×1, 224×1, 192×3, 176×2, 160×4, 128×6, 112×2, 96×8, 64×7.
- Clean paint: 3 hard value bands on every part plus crisp seams, small stitches, dark cloth buttons and hardware marks only. No hatching, blobs, smears, wear, cracks, random ellipses, `_filler`, lettering or near-black. Cap 3 panel seams at u 0.25 / 0.50 / 0.75 and one brim/cuff band line at v ~0.78 (no plaid grid, plain bottom strip, no ticks); dark cloth mask #405661 with 3 rules + 5 ticks + 3 strokes (top lift 0, no steel studs, no stripe); `Head` warm tan #C9936B eye band with dark brow #4A3628 and two clear eye slots #352A22; bare tan hands #C9936B with #405661 cuffs; olive pack with crisp leather bottom, pocket outline and 2 dark-framed buckle bars (no seam grid); vertical leather over-shoulder chest straps with steel buckles; wet-asphalt legs with sage-dark #6E786C knee patches; brown boots with light tan #E2D0AA soles and dark lace eyelets; tapered wood stock with dark butt pad, gunmetal receiver, dark scope 0.01 m outboard with steel mount bands, steel #B9C0C8 barrel and matte cool scope lens. Steel appears only on real hardware: `Strap_Buckle_1/2`, the `Pack_Body` buckle bars, `R_Barrel`, and the scope hardware (`R_Scope` mount bands, `R_Scope_Lens` rim). Top band on `Jacket_Body`, `Jacket_Hem`, `Hood_Crown`, `Hood_Collar`, `Thigh_L/R`, `Shin_L/R`, `Trousers_Waist` (+16 luma), `Pack_Body` (+12), `Jacket_Sleeve_Upper_L/R`, `Jacket_Sleeve_Fore_L/R`, `Boot_L/R` (+24), `Mits_L/R` (+18) and `Head` (+8) lifted for the 390x844 night read; `Mask_Face` top lift 0.
- Saved-PNG asserts in `paint_atlas.py` and `precheck_layout.py`: lift floor 48.5; PIL `convert("L")` min >= 49.0 per tile, Rec.709 min >= 48.56 per tile, dark parts PIL min >= 48.0. Actual saved PNG: PIL min 49, Rec.709 min 48.68 (worst tile Head 49.00/48.68, dark parts PIL min 49). 390x844 front-left night shot (in-game viewer): 436 px > 120, 86 px > 160, figure median 57.3 (Raider B level 323 / 78 / 56.3); front-right 3377 / 383 / 51.8.

## Ink (all hulled parts, class thickness 0.012 m)

- **Ink mesh:** `RaiderNightC_ink`
- Solidify 0.012 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Class ink thickness from `models/STYLE_BLENDER.md` (rider = 0.012 m). Ink material `ink`: base #2A1C14, roughness 1.0, metallic 0, specular 0, backface culling ON, no `COLOR_0` on the ink primitive.
- **Hull manifest:** 32 hull, 1 detail parts (33 rows). Hull: Head, Neck, Torso, Trousers_Waist, Thigh_L, Thigh_R, Shin_L, Shin_R, Boot_L, Boot_R, Mits_L, Mits_R, Jacket_Body, Jacket_Hem, Jacket_Sleeve_Upper_L, Jacket_Sleeve_Upper_R, Jacket_Sleeve_Fore_L, Jacket_Sleeve_Fore_R, Hood_Crown, Hood_Collar, Mask_Face, Mask_Strap_L, Mask_Strap_R, Pack_Body, Pack_Straps_L, Pack_Straps_R, Strap_Buckle_1, Strap_Buckle_2, R_Butt_Stock, R_Receiver, R_Scope, R_Barrel. Detail: R_Scope_Lens.
- Hull rule: every `hull` row has min dimension >= 0.028 m (2 x 0.012 m ink + 0.004 m painted core). `detail` rows are only sub-threshold small parts (max dimension <= 0.20 m) left as painted detail on their carrier. `R_Scope_Lens` is 0.012 m thick and paint-only.
- Painted material `mat_raider-night-c`: one 1024 px sRGB atlas, roughness 0.95, metallic 0, Specular IOR Level 0.10 -> exported GLB `KHR_materials_specular.specularFactor` 0.2 (hard assert in build and `precheck_layout.py`), backface culling OFF, no other maps. `Col` 3-step vertex colour (Byte Color, Face Corner) is on the painted mesh only: light (1.00, 1.00, 1.00) for d >= 0.20, mid (0.80, 0.75, 0.68) for -0.25 <= d < 0.20, dark (0.56, 0.46, 0.38) for d < -0.25, d = dot(face normal, normalize(0.4, 0.5, 0.75)).

## Clips and ground contact

- 17 clips: `Idle` (3 s loop, rifle slung, relaxed breathing scan), `Walk` (0.8 s steady approach loop, ~1.1 m/s), `Point` (aim / point-forward one-shot, no jump), 14 low-key fill clips, legacy aliases `SkateCruise`<-`SkateGlide`, `Ollie`<-`SkateOllie`, `Fall`<-`Bail`.
- Ground contact is measured in Blender (dense subframe sampling) and again from the exported GLB with glTF LINEAR quaternion slerp; `clip_check.json` and `clip_check_slerp.json` hold the numbers and `precheck_layout.py` asserts them.
- **Walk:** the ink hull is clamped to y = 0 with 0.3 mm clearance using quarter-frame grounded keys (no mid-frame dip); final eighth-frame audit minZ 0.00010 m (paint shell 0.00853 m), glTF-slerp minZ 0.000105 m (paint shell 0.002119 m); grounded half-cycle keys all 0.0003 m.
- **Point:** Blender minZ 0.00100 m (paint 0.00137 m), glTF-slerp minZ 0.000931 m (paint 0.001000 m); all 17 clips minZ >= 0 in both files (lowest slerp 0.000105 m, Walk ink).
- **GLB:** 564,880 bytes (551.6 KB), SHA-256 `0ad838c9c7630e4b53914377c7d3e6c6409dcf1b66fd458d45663c70346d8820`.

## Collision and use

- Collision box: x -0.37..0.37, y 0.00..1.86, z -0.19..0.42 m — matches Bounds and part-table AABB.
- Game collision: raider capsule from the controller (not the mesh); height 1.86 m to cap/barrel top; feet at y 0, forward -Z.
- Player use: night raid enemy C (rifle variant); scoped bolt-action rifle is slung on the pack right side (separate skinned mesh in this file; do not reference `weapon-rifle.glb`).

## Sheet traps

- Raider C appears in section 06 in side profile with a cap, dark mask, bunched hood, slate-blue jacket, olive pack with leather trim, brown boots and the scoped rifle slung vertically on the right side of the pack; no turnaround and no dimensions. Palette section 08 gives the shared night-raid hexes. Use raider A/B dimensions/rig; do not scale from the picture.
- The sheet's group note "SILHOUETTE FIRST — HOODS + MASKS — 2–4 GROUP" is art direction; the cap + brim, bunched hood, olive pack and slung rifle keep raider C distinct from A and B without exceeding the width/depth/height bounds.
- Sheet text ("RAIDER C — RIFLE", "SILHOUETTE FIRST", "HOODS + MASKS") is sheet chrome, not mesh text. No readable marks or lettering on mask, cap, pack, stock, receiver or scope.
- No baton is shown on Raider C in section 06 and none is built; the boss decision stands (no baton geometry).
- The rifle inside the model is a separate skinned part in this file; do not reference `weapon-rifle.glb`.
- The cap brim projects forward over the eye band; the warm tan eye band sits just below the brim (v 0.36-0.56 on the Head front tile) so the eyes stay readable at 390x844.
- The rifle is slung vertically along the right side of the pack (barrel up to y 1.86, stock down to y 0.96), matching the sheet rather than held low across the body.
- The scope lens is painted matte, not emissive (`mat_raider-night-c` is one matte material like every other model).
- Dark cloth is lifted for the atlas luma floor; no near-black pixels and no orange visor-like panel.

## Done when

- [ ] Bounds: x -0.37..0.37, y 0.00..1.86, z -0.19..0.42 m
- [ ] Collision box matches Bounds: x -0.37..0.37, y 0.00..1.86, z -0.19..0.42 m
- [ ] Budget: paint tris 3536 / cap 6000; ink tris 3512; total 7048 / cap 12000; draws 5 / max 5; materials 2 / max 2; atlas 1024 px; GLB < 1400 KB
- [ ] Hull manifest: 32 hull, 1 detail parts (see Ink); 33 parts per the raider-night contract
- [ ] Nodes: `RaiderNightC_Root`, `RaiderNightC_Armature` (skin, 19 bones), `RaiderNightC_Body`, `RaiderNightC_Gear_Hood`, `RaiderNightC_Gear_Pack`, `RaiderNightC_Gear_Rifle`, `RaiderNightC_ink`.
- [ ] 17 clips exist with the exact names above; height 1.86 m to cap/barrel top, width 0.74 m, feet at y 0, front -Z; `clip_check.json` + glTF slerp check all 17 minZ >= 0, Walk ink hull clamped at y = 0 with painted shell above, Point above ground with margin.
- [ ] Atlas luma: saved-PNG PIL min 49 >= 49.0 (per tile), Rec.709 min 48.68 >= 48.56, dark parts PIL min 49 >= 48.0 (worst tile Head 49.00/48.68); clean paint with no hatching/blobs/smears/cracks/ellipses/lettering/near-black/plaid grid; `Mask_Face` top lift 0; 390x844 front-left shot 436 px > 120, 86 px > 160, figure median 57.3.
- [ ] Painted GLB `KHR_materials_specular` specularFactor 0.2 (roughness 0.95) checked by `precheck_layout.py`; ink `#2A1C14` 0.012 m, roughness 1.0, specular 0, backface cull, no `COLOR_0`.
- [ ] `precheck_layout.py` -> PRECHECK_OK; `tools/check_model_spec.py models/specs/raider-night-c.md` -> PASS; GLB 564,880 bytes, SHA-256 `0ad838c9c7630e4b53914377c7d3e6c6409dcf1b66fd458d45663c70346d8820`, plain, embedded 19,377-byte 1024 px texture, no Draco/meshopt.
- [ ] Renders in `renders/raider-night-c/`: `raider_c_final_{front,back,side,three_quarter,head,head_side,night_front}.png`, `raider_c_final_pose_{idle,walk,point}.png`, `raider_c_final_ingame_front_left_390x844.png`, `raider_c_final_ingame_front_right_390x844.png`, `in_game_run.log` (repo-relative paths); viewer uses committed `renders/raider-night/in_game_viewer.html?char=raider-night-c`.
- [ ] No `tools/verify_game_glb.py` created; other models untouched; local `web/game.js` and `web/weapons.js` stay uncommitted.
