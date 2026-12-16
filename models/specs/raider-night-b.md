# raider-night-b

- **Ref:** `night_raid_sheet.webp` 06 Raiders approaching — **Raider B — Flashlight / Pack**. **Id:** `raider-night-b` — **new variant id, not in `web/model_pack.js` yet**. Convention: `MODEL_IDS.raiders.nightB`, file `models/raider-night-b/raider-night-b.glb`. Variant B shares the skeleton, clip names, height and budgets of `raider-night` (A). **File:** `models/raider-night-b/raider-night-b.glb`.
- **One line:** Night raider B: hooded, masked scavenger in a dark jacket with a large kit pack, flashlight beam in the right hand.
- **Class:** rider
- **Ink thickness:** 0.012 m
- **Size (W × D × H):** 0.74 × 0.62 × 1.86 m
- **Bounds (x, y, z):** x -0.37..0.37, y 0.00..1.86, z -0.19..0.43 m
- **Collision box:** x -0.37..0.37, y 0.00..1.86, z -0.19..0.43 m
- **Waiver:** 5 draws / 2 materials: Body + 3 removable gear meshes (`RaiderNightB_Gear_Jacket`, `RaiderNightB_Gear_Head` with hood + mask, `RaiderNightB_Gear_Pack` with roll and flashlight) + one merged ink mesh, all paint on one atlas material. Draw count matches the existing raider A file's 5 draws; needs the README/AUDIT gear-node note (outside this PR's files).

## Size, grid, origin

- W × D × H: 0.74 × 0.62 × 1.86 m (header = part-table bounds = collision box = Done-when bounds).
- Height: **1.86 m** to top of hood (same as raider A). Width **0.74 m** (sleeve outer faces at x ±0.37); depth from table bounds (boots toe z -0.18, pack flap z +0.43). Sheet section 06 gives no dimensions; follow raider A and the existing `raider-night.glb` scale.
- Origin: ground centre between the feet, front -Z (+Y up; Blender front +Y). Root node `RaiderNightB_Root`. Table positions are model-space bind-pose rest metres.
- **Mesh nodes (5 draws):** `RaiderNightB_Body`, `RaiderNightB_Gear_Jacket`, `RaiderNightB_Gear_Head` (hood + mask), `RaiderNightB_Gear_Pack` (pack + roll + straps + buckles + flashlight), `RaiderNightB_ink`.
- **Rig (exact, same 19 bone names as raider A):** skin `RaiderNightB_Armature` — `hips, spine, chest, neck, head, shoulder.L, shoulder.R, upper_arm.L, upper_arm.R, lower_arm.L, lower_arm.R, hand.L, hand.R, upper_leg.L, upper_leg.R, lower_leg.L, lower_leg.R, foot.L, foot.R`. `.L` = -X, `.R` = +X. No other bones; no IK/constraints exported.
- **Clips (exact 17 names, same as raider A):** `Idle, Walk, SkatePush, SkateCruise, Ollie, Brake, Fall, BikePedal, Sit, CarDrive, SkateGlide, SkateOllie, Bail, IdleLook, EmoteWave, Point, Victory`. Used by raids: `Idle` (flashlight held low, scanning), `Walk` (steady approach ~1.1 m/s), `Point` (shove / light-in-face one-shot). Other slots (includes the 12 `MODEL_PACK.riderClips` names and the legacy aliases) are short low-key reuse clips present by name only.

## Parts (painted meshes `RaiderNightB_Body`, `RaiderNightB_Gear_Jacket`, `RaiderNightB_Gear_Head`, `RaiderNightB_Gear_Pack`, one atlas `mat_raider-night-b`, 1024 px; hull rule in Ink)

### RaiderNightB_Body

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Bone weight | Colour | Tris | Hull |
|---|---|---|---|---|---|---|---|
| Head | sphere-ish low-poly | 0.18 × 0.22 × 0.2 | 0, 1.66, -0.02 | head | #3B3F3D balaclava, eye slit skin #B5805A | 300 | hull |
| Neck | cylinder Ø 0.11 × 0.10 | 0.11 × 0.1 × 0.11 | 0, 1.51, 0 | neck | #2E2E2C | 52 | hull |
| Torso | box-ish | 0.42 × 0.48 × 0.25 | 0, 1.22, 0 | spine 0.4, chest 0.6 | #2E2E2C | 220 | hull |
| Trousers_Waist | box | 0.36 × 0.16 × 0.23 | 0, 0.94, 0 | hips | #3A4448 | 160 | hull |
| Thigh_L | tapered box | 0.15 × 0.44 × 0.17 | -0.1, 0.68, 0 | upper_leg.L | #3A4448 | 140 | hull |
| Thigh_R | tapered box | 0.15 × 0.44 × 0.17 | 0.1, 0.68, 0 | upper_leg.R | #3A4448 | 140 | hull |
| Shin_L | tapered box | 0.12 × 0.4 × 0.14 | -0.1, 0.26, 0 | lower_leg.L | #3A4448, knee patch #6E7048 paint | 130 | hull |
| Shin_R | tapered box | 0.12 × 0.4 × 0.14 | 0.1, 0.26, 0 | lower_leg.R | #3A4448, knee patch #6E7048 paint | 130 | hull |
| Boot_L | box + toe box | 0.12 × 0.18 × 0.28 | -0.1, 0.09, -0.04 | foot.L | #2E2E2E, sole #1E2A32 | 170 | hull |
| Boot_R | box + toe box | 0.12 × 0.18 × 0.28 | 0.1, 0.09, -0.04 | foot.R | #2E2E2E, sole #1E2A32 | 170 | hull |
| Mits_L | box + thumb | 0.09 × 0.15 × 0.06 | -0.3, 0.87, 0.02 | hand.L | #6E7048 wool | 120 | hull |
| Mits_R | box + thumb | 0.09 × 0.15 × 0.06 | 0.3, 0.87, 0.02 | hand.R | #6E7048 wool | 120 | hull |

### RaiderNightB_Gear_Jacket

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Bone weight | Colour | Tris | Hull |
|---|---|---|---|---|---|---|---|
| Jacket_Body | box shell | 0.47 × 0.52 × 0.26 | 0, 1.22, 0.06 | spine 0.5, chest 0.5 | #2E2E2C with #6E7048 lining paint | 320 | hull |
| Jacket_Hem | box | 0.46 × 0.12 × 0.26 | 0, 0.9, 0.06 | hips 0.6, spine 0.4 | #2A343A | 48 | hull |
| Jacket_Sleeve_Upper_L | tapered sleeve | 0.12 × 0.32 × 0.13 | -0.31, 1.3, 0.02 | upper_arm.L | #2E2E2C | 120 | hull |
| Jacket_Sleeve_Upper_R | tapered sleeve | 0.12 × 0.32 × 0.13 | 0.31, 1.3, 0.02 | upper_arm.R | #2E2E2C | 120 | hull |
| Jacket_Sleeve_Fore_L | tapered sleeve + cuff | 0.1 × 0.28 × 0.11 | -0.31, 0.98, 0.02 | lower_arm.L | #2E2E2C, cuff #3A4448 | 110 | hull |
| Jacket_Sleeve_Fore_R | tapered sleeve + cuff | 0.1 × 0.28 × 0.11 | 0.31, 0.98, 0.02 | lower_arm.R | #2E2E2C, cuff #3A4448 | 110 | hull |

### RaiderNightB_Gear_Head

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Bone weight | Colour | Tris | Hull |
|---|---|---|---|---|---|---|---|
| Hood_Crown | box-ish low dome | 0.24 × 0.2 × 0.26 | 0, 1.76, 0.02 | head | #2E2E2C | 140 | hull |
| Hood_Collar | box | 0.3 × 0.14 × 0.26 | 0, 1.58, 0.05 | chest 0.5, neck 0.5 | #2A343A | 48 | hull |
| Mask_Face | box, flat front | 0.17 × 0.16 × 0.04 | 0, 1.64, -0.11 | head | #E8DFC8 with #B15E3A stripe paint | 36 | hull |
| Mask_Strap_L | box strap | 0.03 × 0.04 × 0.22 | -0.095, 1.64, 0 | head | #2E2E2C | 24 | hull |
| Mask_Strap_R | box strap | 0.03 × 0.04 × 0.22 | 0.095, 1.64, 0 | head | #2E2E2C | 24 | hull |

### RaiderNightB_Gear_Pack

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Bone weight | Colour | Tris | Hull |
|---|---|---|---|---|---|---|---|
| Pack_Body | rounded box | 0.36 × 0.5 × 0.24 | 0, 1.2, 0.3 | chest 0.8, spine 0.2 | #6E7048 | 240 | hull |
| Pack_Flap | box | 0.36 × 0.12 × 0.26 | 0, 1.42, 0.3 | chest | #56583A | 48 | hull |
| Pack_Roll | cylinder Ø 0.12, axis X | 0.38 × 0.12 × 0.12 | 0, 1.52, 0.3 | chest | #B59E78 | 72 | hull |
| Pack_Straps_L | box over shoulder | 0.05 × 0.04 × 0.44 | -0.13, 1.38, 0.03 | chest | #2E2E2C | 32 | hull |
| Pack_Straps_R | box over shoulder | 0.05 × 0.04 × 0.44 | 0.13, 1.38, 0.03 | chest | #2E2E2C | 32 | hull |
| Strap_Buckle_1 | box buckle | 0.04 × 0.05 × 0.03 | -0.13, 1.32, -0.14 | chest | #56606A | 24 | hull |
| Strap_Buckle_2 | box buckle | 0.04 × 0.05 × 0.03 | 0.13, 1.32, -0.14 | chest | #56606A | 24 | hull |
| Flash_Body | flashlight body, 8-sided | 0.04 × 0.04 × 0.11 | 0.3, 0.86, -0.06 | hand.R | #5A5E3C | 48 | hull |
| Flash_Head | flashlight head, 8-sided | 0.05 × 0.05 × 0.04 | 0.3, 0.86, -0.135 | hand.R | #4A4E32 | 28 | hull |
| Flash_Lens | flashlight lens disc | 0.044 × 0.044 × 0.012 | 0.3, 0.86, -0.161 | hand.R | #D6C3A3 paint (no emission) | 24 | detail |

## Ink (all hulled parts, class thickness 0.012 m)

- **Ink mesh:** `RaiderNightB_ink`
- Solidify 0.012 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Class ink thickness from `models/STYLE_BLENDER.md` (rider = 0.012 m).
- **Hull manifest:** 32 hull, 1 detail parts (33 rows). Hull: Head, Neck, Torso, Trousers_Waist, Thigh_L, Thigh_R, Shin_L, Shin_R, Boot_L, Boot_R, Mits_L, Mits_R, Jacket_Body, Jacket_Hem, Jacket_Sleeve_Upper_L, Jacket_Sleeve_Upper_R, Jacket_Sleeve_Fore_L, Jacket_Sleeve_Fore_R, Hood_Crown, Hood_Collar, Mask_Face, Mask_Strap_L, Mask_Strap_R, Pack_Body, Pack_Flap, Pack_Roll, Pack_Straps_L, Pack_Straps_R, Strap_Buckle_1, Strap_Buckle_2, Flash_Body, Flash_Head. Detail: Flash_Lens.
- Hull rule: every `hull` row has min dimension ≥ 0.028 m (2 × 0.012 m ink + 0.004 m painted core). `detail` rows are only sub-threshold small parts (max dimension ≤ 0.20 m) left as painted detail on their carrier.
- Ink material `ink`: base #2A1C14, roughness 0.95, metallic 0, specular 0.10, emission 0, alpha 1. Vertex colour `Col` (Byte Color, Face Corner): light (1.00, 1.00, 1.00) for d ≥ 0.20, mid (0.80, 0.75, 0.68) for -0.25 ≤ d < 0.20, dark (0.56, 0.46, 0.38) for d < -0.25, d = dot(face normal, normalize(0.4, 0.5, 0.75)).
- Painted material `mat_raider-night-b`: one 1024 px sRGB atlas, roughness 0.95, metallic 0, specular 0.10, no other maps.

## Collision and use

- Collision box: x -0.37..0.37, y 0.00..1.86, z -0.19..0.43 m — matches Bounds and part-table AABB.
- Game collision: raider capsule from the controller (not the mesh); height 1.86 m in the hood; feet at y 0, forward -Z.
- Player use: night raid enemy B (flashlight/pack variant); flashlight sits in the right hand pointing -Z, lens is paint colour only (no emission).

## Sheet traps

- "Raider B — Flashlight / Pack" appears once in section 06 with no turnaround, no dimensions, no palette. Use the raider A conventions and the colours in the table. Do not scale from the picture.
- **Flashlight lens is painted, not emissive** (`mat_raider-night-b` is one matte material like every other model).
- The sheet's group note "SILHOUETTE FIRST — HOODS + MASKS — 2–4 GROUP" is art direction; the pack must still keep the raider silhouette distinct from A (bigger back profile) without exceeding the width/depth limits.
- Sheet text ("RAIDER B — FLASHLIGHT PACK", "FRONT") is sheet chrome, not mesh text. No readable marks on pack, mask or flashlight.
- Flashlight inside the model uses the same look as `tool-flashlight.glb` but is a separate skinned mesh in this file; do not reference the tool file.
- Hood crown top is y 1.86 m (old 1.90 m was over the contract height); pack hangs behind the jacket (z 0.18..0.42) and the flashlight (z -0.167..-0.005) overlaps the right mitt (no floating hand gear).
- Five gear pieces are merged into 3 removable gear meshes (hood + mask in `Gear_Head`, flashlight in `Gear_Pack`), so Body + 3 gear + ink = 5 draws. Only the 0.012 m flashlight lens is a `detail` row.
- Hood crown top is y 1.86 m (old 1.90 m was over the contract height); pack hangs behind the jacket (z 0.18..0.42) and the flashlight (z -0.167..-0.005) overlaps the right mitt (no floating hand gear).
- Five gear pieces are merged into 3 removable gear meshes (hood + mask in `Gear_Head`, flashlight in `Gear_Pack`), so Body + 3 gear + ink = 5 draws. Only the 0.012 m flashlight lens is a `detail` row.
- Hood crown top is y 1.86 m (old 1.90 m was over the contract height); pack hangs behind the jacket (z 0.18..0.42) and the flashlight (z -0.167..-0.005) overlaps the right mitt (no floating hand gear).
- Five gear pieces are merged into 3 removable gear meshes (hood + mask in `Gear_Head`, flashlight in `Gear_Pack`), so Body + 3 gear + ink = 5 draws. Only the 0.012 m flashlight lens is a `detail` row.
- Hood crown top is y 1.86 m (old 1.90 m was over the contract height); pack hangs behind the jacket (z 0.18..0.42) and the flashlight (z -0.167..-0.005) overlaps the right mitt (no floating hand gear).
- Five gear pieces are merged into 3 removable gear meshes (hood + mask in `Gear_Head`, flashlight in `Gear_Pack`), so Body + 3 gear + ink = 5 draws. Only the 0.012 m flashlight lens is a `detail` row.

## Done when

- [ ] Bounds: x -0.37..0.37, y 0.00..1.86, z -0.19..0.43 m
- [ ] Collision box matches Bounds: x -0.37..0.37, y 0.00..1.86, z -0.19..0.43 m
- [ ] Budget: paint tris 3524 / cap 6000; ink tris 3500; total 7024 / cap 12000; draws 5 / max 5; materials 2 / max 2; atlas 1024 px; GLB < 1400 KB
- [ ] Hull manifest: 32 hull, 1 detail parts (see Ink)
- [ ] Nodes: `RaiderNightB_Root`, `RaiderNightB_Armature` (skin, 19 bones), `RaiderNightB_Body`, `RaiderNightB_Gear_Jacket`, `RaiderNightB_Gear_Head`, `RaiderNightB_Gear_Pack`, `RaiderNightB_ink`.
- [ ] 17 clips exist with the exact names above; height 1.86 m to hood top, width 0.74 m, feet at y 0, front -Z.
- [ ] GLB plain, embedded texture, no Draco/meshopt; `models/_lib/audit_model.py` passes (`rider` class; waiver in header for the 5-draw gear layout); game loads `new:raider-night-b` with no missing-bone/clip warning.
