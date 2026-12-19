# raider-night-b

- **Ref:** Drive Refs `roger-night-raid-ref-sheet.webp` section 06 **Raider B — Flashlight / Pack** plus palette section 08; gear/detail cross-check against `roger-raider-variants-ref-sheet.webp` and `roger-raider-ref-sheet.webp`. **Id:** `raider-night-b` — **new variant id, wired as `MODEL_IDS.raiders.nightB`**. Convention: `MODEL_IDS.raiders.nightB`, file `models/raider-night-b/raider-night-b.glb`. Variant B shares the skeleton, clip names, height and budgets of `raider-night` (A). **File:** `models/raider-night-b/raider-night-b.glb`.
- **One line:** Night raider B: knit-beanie, cloth-masked scavenger in a dark green/charcoal rain jacket and grey-olive scarf, olive kit pack with tan bedroll and a flashlight in the right hand.
- **Class:** rider
- **Ink thickness:** 0.012 m
- **Size (W × D × H):** 0.74 × 0.62 × 1.86 m
- **Bounds (x, y, z):** x -0.37..0.37, y 0.00..1.86, z -0.19..0.43 m
- **Collision box:** x -0.37..0.37, y 0.00..1.86, z -0.19..0.43 m
- **Waiver:** 5 draws / 2 materials: Body + 3 removable gear meshes (`RaiderNightB_Gear_Jacket`, `RaiderNightB_Gear_Head` with beanie + scarf + mask, `RaiderNightB_Gear_Pack` with pack, roll, straps, buckles and flashlight) + one merged ink mesh, all paint on one atlas material. Draw count matches the rider gear waiver (5 draws) and raider A's 5 draws.

## Ref comparison (Drive Refs, checked before building)

Drive file `roger-night-raid-ref-sheet.webp` (1792×1344) section 06 and its palette strip section 08 show Raider B with:

- **Head:** dark olive/charcoal knit beanie (folded cuff, vertical knit folds), dark cloth face mask covering nose and mouth, grey-olive scarf wrap around the neck.
- **Body:** dark green/charcoal open rain jacket over an olive underlayer, dark cargo trousers with knee patches, dark boots.
- **Pack:** olive/khaki backpack with a tan/khaki bedroll across the top, leather straps and steel buckles.
- **Flashlight:** olive flashlight body with a warm matte lens held in one hand. The illustration also shows a dark baton in the other hand; the branch contract (33 parts, same as raider A's flashlight/pack variant) keeps the flashlight in `hand.R` (x +0.30) and has no baton part. Do not add geometry outside the 33-part sheet/branch contract.
- **Palette section 08:** cream house `#E8DFC8`, ink night `#1E2A32`, sage fog `#8A9B8B`, rust `#B15E3A`, weathered wood `#8C7A64`, wet asphalt `#3A4448`, floodlight warm `#F5D9A0`.

Model match: `Hood_Crown` is a 3-band knit beanie with 6 narrow knit ribs and one cuff line at v ~0.78 (no plaid grid, no V stroke); `Hood_Collar` is the grey-olive scarf wrap; `Mask_Face` is a dark cloth mask with one fold seam and 3 dark-thread ticks (no steel studs, no stripe, no orange visor); `Head` has a warm tan `#B5805A` brow/eye skin band above the mask with a dark brow `#4A3628` and two clear dark eye slots `#352A22`; jacket is charcoal with sage-dark underlayer paint, sleeves and hem plus dark cloth buttons (no steel on cloth); legs/boots are wet-asphalt/dark boot values with sage-dark `#6E786C` knee patches and dark lace eyelets; pack is sage `#8A9B8B` with sage-dark flap (steel fasteners kept), tan `#D6C3A3` bedroll with leather ties and steel buckles, vertical over-shoulder leather straps `#7A6650` on the chest with steel `#8B939C` buckles; flashlight is olive with a warm matte floodlight lens `#F5D9A0` (paint only, no emission). Steel `#8B939C` appears only on `Strap_Buckle_1/2`, `Pack_Roll` ties, `Pack_Flap` and `Flash_Body`. The top value band on the dark cloth parts is lifted for the 390x844 night read. Distinct silhouette from raider A: beanie + pack + flashlight instead of hood brim + long coat + bat.

## Size, grid, origin

- W × D × H: 0.74 × 0.62 × 1.86 m (header = part-table bounds = collision box = Done-when bounds).
- Height: **1.86 m** to top of beanie (same as raider A). Width **0.74 m** (sleeve outer faces at x ±0.37); depth from table bounds (pack straps front z -0.19, pack flap back z +0.43). Sheet section 06 gives no dimensions; follow raider A and the existing `raider-night.glb` scale.
- Origin: ground centre between the feet, front -Z (+Y up; Blender front +Y). Root node `RaiderNightB_Root`. Table positions are model-space bind-pose rest metres.
- **Mesh nodes (5 draws):** `RaiderNightB_Body`, `RaiderNightB_Gear_Jacket`, `RaiderNightB_Gear_Head` (beanie + scarf + mask), `RaiderNightB_Gear_Pack` (pack + roll + straps + buckles + flashlight), `RaiderNightB_ink`.
- **Rig (exact, same 19 bone names as raider A):** skin `RaiderNightB_Armature` — `hips, spine, chest, neck, head, shoulder.L, shoulder.R, upper_arm.L, upper_arm.R, lower_arm.L, lower_arm.R, hand.L, hand.R, upper_leg.L, upper_leg.R, lower_leg.L, lower_leg.R, foot.L, foot.R`. `.L` = -X, `.R` = +X. No other bones; no IK/constraints exported.
- **Clips (exact 17 names, same as raider A):** `Idle, Walk, SkatePush, SkateCruise, Ollie, Brake, Fall, BikePedal, Sit, CarDrive, SkateGlide, SkateOllie, Bail, IdleLook, EmoteWave, Point, Victory`. Used by raids: `Idle` (flashlight held low, scanning), `Walk` (steady approach ~1.1 m/s), `Point` (shove / light-in-face one-shot). Other slots (includes the 12 `MODEL_PACK.riderClips` names and the legacy aliases) are short low-key reuse clips present by name only.

## Parts (painted meshes `RaiderNightB_Body`, `RaiderNightB_Gear_Jacket`, `RaiderNightB_Gear_Head`, `RaiderNightB_Gear_Pack`, one atlas `mat_raider-night-b`, 1024 px; hull rule in Ink)

### RaiderNightB_Body

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Bone weight | Colour | Tris | Hull |
|---|---|---|---|---|---|---|---|
| Head | sphere-ish low-poly | 0.18 × 0.22 × 0.2 | 0, 1.66, -0.02 | head | #555A54 balaclava, warm tan #B5805A brow/eye skin with dark brow #4A3628 and two clear eye slots #352A22 (no visor) | 300 | hull |
| Neck | cylinder Ø 0.11 × 0.10 | 0.11 × 0.1 × 0.11 | 0, 1.51, 0 | neck | #55554E charcoal | 52 | hull |
| Torso | box-ish | 0.42 × 0.48 × 0.25 | 0, 1.22, 0 | spine 0.4, chest 0.6 | #55554E charcoal with dark cloth buttons (no steel, no olive paint) | 220 | hull |
| Trousers_Waist | box | 0.36 × 0.16 × 0.23 | 0, 0.94, 0 | hips | #505A5E wet asphalt | 160 | hull |
| Thigh_L | tapered box | 0.15 × 0.44 × 0.17 | -0.1, 0.68, 0 | upper_leg.L | #505A5E wet asphalt | 140 | hull |
| Thigh_R | tapered box | 0.15 × 0.44 × 0.17 | 0.1, 0.68, 0 | upper_leg.R | #505A5E wet asphalt | 140 | hull |
| Shin_L | tapered box | 0.12 × 0.4 × 0.14 | -0.1, 0.26, 0 | lower_leg.L | #505A5E wet asphalt, knee patch #6E786C sage-dark paint | 130 | hull |
| Shin_R | tapered box | 0.12 × 0.4 × 0.14 | 0.1, 0.26, 0 | lower_leg.R | #505A5E wet asphalt, knee patch #6E786C sage-dark paint | 130 | hull |
| Boot_L | box + toe box | 0.12 × 0.18 × 0.28 | -0.1, 0.09, -0.04 | foot.L | #4C4844 dark boot, sole #3E4A54 paint | 170 | hull |
| Boot_R | box + toe box | 0.12 × 0.18 × 0.28 | 0.1, 0.09, -0.04 | foot.R | #4C4844 dark boot, sole #3E4A54 paint | 170 | hull |
| Mits_L | box + thumb | 0.09 × 0.15 × 0.06 | -0.3, 0.87, 0.02 | hand.L | #6E786C sage-dark wool | 120 | hull |
| Mits_R | box + thumb | 0.09 × 0.15 × 0.06 | 0.3, 0.87, 0.02 | hand.R | #6E786C sage-dark wool | 120 | hull |

### RaiderNightB_Gear_Jacket

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Bone weight | Colour | Tris | Hull |
|---|---|---|---|---|---|---|---|
| Jacket_Body | box shell | 0.47 × 0.52 × 0.26 | 0, 1.22, 0.06 | spine 0.5, chest 0.5 | #55554E charcoal with #6E786C sage-dark underlayer paint, dark cloth buttons | 320 | hull |
| Jacket_Hem | box | 0.46 × 0.12 × 0.26 | 0, 0.9, 0.06 | hips 0.6, spine 0.4 | #4C5450 collar | 48 | hull |
| Jacket_Sleeve_Upper_L | tapered sleeve | 0.16 × 0.32 × 0.13 | -0.29, 1.3, 0.02 | upper_arm.L | #55554E charcoal | 120 | hull |
| Jacket_Sleeve_Upper_R | tapered sleeve | 0.16 × 0.32 × 0.13 | 0.29, 1.3, 0.02 | upper_arm.R | #55554E charcoal | 120 | hull |
| Jacket_Sleeve_Fore_L | tapered sleeve + cuff | 0.12 × 0.28 × 0.11 | -0.28, 1.0, 0.02 | lower_arm.L | #55554E charcoal, cuff #505A5E | 110 | hull |
| Jacket_Sleeve_Fore_R | tapered sleeve + cuff | 0.12 × 0.28 × 0.11 | 0.28, 1.0, 0.02 | lower_arm.R | #55554E charcoal, cuff #505A5E | 110 | hull |

### RaiderNightB_Gear_Head

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Bone weight | Colour | Tris | Hull |
|---|---|---|---|---|---|---|---|
| Hood_Crown | box-ish low dome | 0.24 × 0.18 × 0.26 | 0, 1.77, 0.02 | head | #575D52 knit beanie, 3 value bands + 6 narrow knit ribs + one cuff line at v ~0.78 (no plaid grid) | 140 | hull |
| Hood_Collar | box | 0.3 × 0.16 × 0.26 | 0, 1.6, 0.05 | chest 0.5, neck 0.5 | #70766B grey-olive scarf wrap | 48 | hull |
| Mask_Face | box, flat front | 0.17 × 0.16 × 0.04 | 0, 1.565, -0.11 | head | #4E5650 dark cloth mask, fold seam + 3 dark-thread ticks (no steel studs, no stripe, no orange) | 36 | hull |
| Mask_Strap_L | box strap | 0.03 × 0.04 × 0.22 | -0.095, 1.6, 0 | head | #55554E charcoal (no steel stud) | 24 | hull |
| Mask_Strap_R | box strap | 0.03 × 0.04 × 0.22 | 0.095, 1.6, 0 | head | #55554E charcoal (no steel stud) | 24 | hull |

### RaiderNightB_Gear_Pack

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Bone weight | Colour | Tris | Hull |
|---|---|---|---|---|---|---|---|
| Pack_Body | rounded box | 0.36 × 0.5 × 0.24 | 0, 1.2, 0.3 | chest 0.8, spine 0.2 | #8A9B8B sage fog | 240 | hull |
| Pack_Flap | box | 0.36 × 0.12 × 0.26 | 0, 1.42, 0.3 | chest | #6E786C sage-dark, 2 steel fasteners | 48 | hull |
| Pack_Roll | cylinder Ø 0.12, axis X | 0.38 × 0.12 × 0.12 | 0, 1.52, 0.3 | chest | #D6C3A3 tan bedroll | 72 | hull |
| Pack_Straps_L | box over-shoulder vertical chest strap | 0.05 × 0.42 × 0.065 | -0.13, 1.25, -0.1425 | chest | #7A6650 leather (no steel stud) | 32 | hull |
| Pack_Straps_R | box over-shoulder vertical chest strap | 0.05 × 0.42 × 0.065 | 0.13, 1.25, -0.1425 | chest | #7A6650 leather (no steel stud) | 32 | hull |
| Strap_Buckle_1 | box buckle | 0.04 × 0.05 × 0.03 | -0.13, 1.34, -0.175 | chest | #8B939C steel | 24 | hull |
| Strap_Buckle_2 | box buckle | 0.04 × 0.05 × 0.03 | 0.13, 1.34, -0.175 | chest | #8B939C steel | 24 | hull |
| Flash_Body | flashlight body, 8-sided | 0.04 × 0.04 × 0.11 | 0.3, 0.86, -0.06 | hand.R | #5F6348 olive | 48 | hull |
| Flash_Head | flashlight head, 8-sided | 0.05 × 0.05 × 0.04 | 0.3, 0.86, -0.135 | hand.R | #52563C olive dark | 28 | hull |
| Flash_Lens | flashlight lens disc | 0.044 × 0.044 × 0.012 | 0.3, 0.86, -0.161 | hand.R | #F5D9A0 warm matte lens (no emission) | 24 | detail |

## Atlas

- One 1024 px sRGB hand-painted atlas `models/raider-night-b/raider-night-b-paint.png` (19,548 bytes), 33 square tiles, used height 784 px, canvas `#4C4238`; stale `models/raider-night-b/build/raider-night-b-paint.png` was deleted.
- Layout: per-tile 2x2 quadrants plus per-tile top + bottom strips at v 0.93-0.99, UV fractions: front `(0.02,0.02,0.46,0.44)`, back `(0.54,0.02,0.98,0.44)`, left `(0.02,0.48,0.46,0.90)`, right `(0.54,0.48,0.98,0.90)`, top `(0.02,0.93,0.48,0.99)`, bottom `(0.52,0.93,0.98,0.99)`. Tile sizes: 256×1, 224×1, 192×3, 176×2, 160×4, 128×6, 112×2, 96×7, 64×7.
- Clean paint: 3 hard value bands on every part plus crisp seams, small stitches, dark cloth buttons and steel only on buckles, pack flap and flashlight; no hatching/grid, blobs, smears, wear, cracks, random ellipses or lettering, no near-black, no orange visor-like eye panel. Beanie 6 narrow knit ribs and one cuff line at v ~0.78 (no plaid grid, no V stroke); dark cloth mask with one fold seam and 3 dark-thread ticks (no steel studs); `Head` warm tan #B5805A brow/eye skin band with dark brow and two clear eye slots; sage pack with crisp pocket/flap seam, tie straps and square buckles; vertical leather over-shoulder straps with steel buckles on the chest; asphalt legs/boots with crisp joint lines, sage-dark knee patches and dark lace eyelets; flashlight grip rings/bezel and warm matte lens. Top band on `Jacket_Body`, `Hood_Crown`, `Hood_Collar`, `Thigh_L/R`, `Shin_L/R`, `Trousers_Waist` (+10 luma) and `Pack_Body` (+8 luma) lifted for the 390x844 night read.
- Saved-PNG asserts in `paint_atlas.py` and `precheck_layout.py`: lift floor 48.5; PIL `convert("L")` min >= 44.5 per tile, Rec.709 min >= 44.0 per tile, dark parts PIL min >= 48.0. Actual saved PNG: PIL min 49, Rec.709 min 48.56 (worst tile Head 49.00/48.76, dark parts PIL min 49).

## Ink (all hulled parts, class thickness 0.012 m)

- **Ink mesh:** `RaiderNightB_ink`
- Solidify 0.012 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Class ink thickness from `models/STYLE_BLENDER.md` (rider = 0.012 m). Ink material `ink`: base `#2A1C14`, roughness 1.0, metallic 0, specular 0, backface culling ON, no `COLOR_0` on the ink primitive.
- **Hull manifest:** 32 hull, 1 detail parts (33 rows). Hull: Head, Neck, Torso, Trousers_Waist, Thigh_L, Thigh_R, Shin_L, Shin_R, Boot_L, Boot_R, Mits_L, Mits_R, Jacket_Body, Jacket_Hem, Jacket_Sleeve_Upper_L, Jacket_Sleeve_Upper_R, Jacket_Sleeve_Fore_L, Jacket_Sleeve_Fore_R, Hood_Crown, Hood_Collar, Mask_Face, Mask_Strap_L, Mask_Strap_R, Pack_Body, Pack_Flap, Pack_Roll, Pack_Straps_L, Pack_Straps_R, Strap_Buckle_1, Strap_Buckle_2, Flash_Body, Flash_Head. Detail: Flash_Lens.
- Hull rule: every `hull` row has min dimension ≥ 0.028 m (2 × 0.012 m ink + 0.004 m painted core). `detail` rows are only sub-threshold small parts (max dimension ≤ 0.20 m) left as painted detail on their carrier.
- Painted material `mat_raider-night-b`: one 1024 px sRGB atlas, roughness 0.95, metallic 0, Specular IOR Level 0.10 -> exported GLB `KHR_materials_specular.specularFactor` 0.2 (hard assert in build and `precheck_layout.py`), backface culling OFF, no other maps. `Col` 3-step vertex colour (Byte Color, Face Corner) is on the painted mesh only: light (1.00, 1.00, 1.00) for d ≥ 0.20, mid (0.80, 0.75, 0.68) for -0.25 ≤ d < 0.20, dark (0.56, 0.46, 0.38) for d < -0.25, d = dot(face normal, normalize(0.4, 0.5, 0.75)).

## Clips and ground contact

- 17 clips: `Idle` (3 s loop, flashlight held low and scanning), `Walk` (0.8 s steady approach loop, ~1.1 m/s), `Point` (shove / light-in-face one-shot, no jump), 14 low-key fill clips, legacy aliases `SkateCruise`<-`SkateGlide`, `Ollie`<-`SkateOllie`, `Fall`<-`Bail`.
- Ground contact is measured in Blender (dense subframe sampling) and again from the exported GLB with glTF LINEAR quaternion slerp; `clip_check.json` and `clip_check_slerp.json` hold the numbers and `precheck_layout.py` asserts them.
- **Walk:** the ink hull is clamped to y = 0 with 0.3 mm clearance using quarter-frame grounded keys (no mid-frame dip), the half-cycle samples read 0.0003 m, and the final eighth-frame audit minZ is 0.00010 m; the painted shell stays above the ground (glTF slerp Walk paint min 0.002119 m, ink min 0.000105 m). Sparse keys without subframe grounding dipped 2.8 mm mid-frame under slerp; the dense quarter-frame keys fix that.
- **Point:** stays above ground with margin: Blender minZ 0.00100 m (paint 0.00137 m, ink 0.00100 m), glTF slerp minZ 0.000931 m (paint 0.001000 m, ink 0.000931 m).
- **All 17 clips:** Blender minZ >= 0.00010 m and glTF-slerp minZ >= 0.000105 m; none below y = 0.

## Collision and use

- Collision box: x -0.37..0.37, y 0.00..1.86, z -0.19..0.43 m — matches Bounds and part-table AABB.
- Game collision: raider capsule from the controller (not the mesh); height 1.86 m to the beanie top; feet at y 0, forward -Z.
- Player use: night raid enemy B (flashlight/pack variant); flashlight sits in the right hand pointing -Z, lens is warm matte paint only (no emission).

## Sheet traps

- Raider B appears once in section 06 with no turnaround, no dimensions and no per-character palette; palette section 08 gives the shared night-raid hexes. Use raider A dimensions/rig and the ref gear list above; do not scale from the picture.
- The sheet's group note "SILHOUETTE FIRST — HOODS + MASKS — 2–4 GROUP" is art direction; the pack and flashlight keep raider B distinct from raider A without exceeding the width/depth limits.
- Sheet text ("RAIDER B — FLASHLIGHT PACK", "FRONT") is sheet chrome, not mesh text. No readable marks or lettering on pack, mask, beanie or flashlight.
- The sheet illustration shows a dark baton in the other hand; the branch/sheet 33-part contract is flashlight + pack only, so no baton geometry is added. Report the difference honestly.
- Flashlight inside the model is a separate skinned part in this file; do not reference `tool-flashlight.glb`.
- Beanie top is y 1.86 m; pack hangs behind the jacket (z 0.18..0.42) and the flashlight (z -0.167..-0.005) overlaps the right mitt (no floating hand gear).
- Five gear groups are merged into 3 removable gear meshes (beanie + scarf + mask in `Gear_Head`, flashlight in `Gear_Pack`), so Body + 3 gear + ink = 5 draws. Only the 0.012 m flashlight lens is a `detail` row.
- The flashlight lens is painted matte, not emissive (`mat_raider-night-b` is one matte material like every other model).
- Dark cloth is lifted for the atlas luma floor; no near-black pixels and no orange visor/eye panel.

## Fix pass notes

- `models/fixpass/raider-night-b/apply2.py` and `apply3.py`: earlier pass fixes kept for history (luma floor lift and buckle cleanup); their markers remain.
- This pass (rebased on `43aebce`, PR #93): clean atlas rewrite (`# raider-night-b-clean-paint-luma-48` in `paint_atlas.py`), per-tile 2x2 quadrants + top/bottom strips at v 0.93-0.99, saved-PNG luma asserts, painted specular IOR 0.10 -> GLB factor 0.2 check, ink roughness 1.0 / specular 0 / no `COLOR_0`, quarter-frame Walk grounding, `clip_check.json`, `clip_check_slerp.json`, `precheck_layout.py`, real Drive refs and docs. `models/fixpass/raider-night-b/apply4.py` re-runs the paint, precheck and spec checks idempotently.
- Finish pass 5 (judge 8/10 borderline, before merge): `Mask_Face` steel studs removed, front has one fold seam + 3 dark-thread ticks; `Head` warm tan #B5805A brow/eye skin with dark brow #4A3628 and two clear eye slots #352A22; `Mask_Strap_L/R` stud removed; `Hood_Crown` 6 narrow knit ribs + one cuff line at v ~0.78 (no plaid grid); steel removed or darkened on all cloth parts (cloth buttons, dark lace eyelets, dark mitt/waist patches; steel kept on `Strap_Buckle_1/2`, `Pack_Roll` ties, `Pack_Flap`, `Flash_Body`); `Pack_Straps_L/R` reworked to vertical over-shoulder chest straps (0.05 × 0.42 × 0.065 at ±0.13, 1.25, -0.1425) with buckles at ±0.13, 1.34, -0.175; top band lifted +8-10 luma on 9 dark cloth parts; lit front night shot `raider_b_fp5_night_front.png`; `in_game_run.log` uses repo-relative paths; docs match paint (`#6E786C` sage-dark knee patches and jacket underlayer, no olive on `Torso`; per-tile top + bottom strips). `models/fixpass/raider-night-b/apply5.py` re-runs the paint, precheck and spec checks idempotently.

## Done when

- [ ] Bounds: x -0.37..0.37, y 0.00..1.86, z -0.19..0.43 m
- [ ] Collision box matches Bounds: x -0.37..0.37, y 0.00..1.86, z -0.19..0.43 m
- [ ] Budget: paint tris 3524 / cap 6000; ink tris 3500; total 7024 / cap 12000; draws 5 / max 5; materials 2 / max 2; atlas 1024 px; GLB < 1400 KB
- [ ] Hull manifest: 32 hull, 1 detail parts (see Ink); 33 parts per the sheet/branch contract
- [ ] Nodes: `RaiderNightB_Root`, `RaiderNightB_Armature` (skin, 19 bones), `RaiderNightB_Body`, `RaiderNightB_Gear_Jacket`, `RaiderNightB_Gear_Head`, `RaiderNightB_Gear_Pack`, `RaiderNightB_ink`.
- [ ] 17 clips exist with the exact names above; height 1.86 m to beanie top, width 0.74 m, feet at y 0, front -Z; `clip_check.json` + glTF slerp check all 17 minZ >= 0, Walk ink hull clamped at y = 0 with painted shell above, Point above ground with margin.
- [ ] Atlas luma: saved-PNG PIL min 49 >= 44.5 (per tile), Rec.709 min 48.56 >= 44.0, dark parts PIL min 49 >= 48.0 (worst tile Head 49.00/48.76); clean paint with no hatching/blobs/smears/cracks/ellipses/lettering/near-black/orange visor.
- [ ] Painted GLB `KHR_materials_specular` specularFactor 0.2 (roughness 0.95) checked by `precheck_layout.py`; ink `#2A1C14` 0.012 m, roughness 1.0, specular 0, backface cull, no `COLOR_0`.
- [ ] `precheck_layout.py` -> PRECHECK_OK; `tools/check_model_spec.py models/specs/raider-night-b.md` -> PASS; GLB plain, 558,472 bytes, embedded texture, no Draco/meshopt.
- [ ] Renders in `renders/raider-night-b/`: `raider_b_fp5_{front,back,side,three_quarter,head,head_side,night_front}.png`, `raider_b_fp5_pose_{idle,walk,point}.png`, `raider_b_fp5_ingame_front_left_390x844.png`, `raider_b_fp5_ingame_front_right_390x844.png`, `in_game_run.log` (repo-relative paths); viewer uses committed `renders/raider-night/in_game_viewer.html?char=raider-night-b`.
- [ ] No `tools/verify_game_glb.py` created; other models untouched; local `web/game.js` and `web/weapons.js` stay uncommitted.

<!-- fixpass5-raider-night-b-pass -->
