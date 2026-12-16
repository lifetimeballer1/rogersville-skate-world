# raider-night-c

- **Ref:** `night_raid_sheet.webp` 06 Raiders approaching — **Raider C — Rifle**. **Id:** `raider-night-c` — **new variant id, not in `web/model_pack.js` yet**. Convention: `MODEL_IDS.raiders.nightC`, file `models/raider-night-c/raider-night-c.glb`. Shares skeleton, clip names, height and budgets with `raider-night` (A). **File:** `models/raider-night-c/raider-night-c.glb`.
- **One line:** Night raider C: hooded, masked scavenger in a field jacket with a small pack, old scoped bolt-action rifle held low across the body.
- **Class:** rider
- **Ink thickness:** 0.012 m
- **Size (W × D × H):** 0.74 × 1.115 × 1.86 m
- **Bounds (x, y, z):** x -0.37..0.37, y 0.00..1.86, z -0.785..0.33 m
- **Collision box:** x -0.37..0.37, y 0.00..1.86, z -0.785..0.33 m
- **Waiver:** 5 draws / 2 materials: Body + 3 removable gear meshes (`RaiderNightC_Gear_Hood` with mask, `RaiderNightC_Gear_Pack`, `RaiderNightC_Gear_Rifle`) + one merged ink mesh, all paint on one atlas material. Draw count matches the existing raider A file's 5 draws; needs the README/AUDIT gear-node note (outside this PR's files).

## Size, grid, origin

- W × D × H: 0.74 × 1.115 × 1.86 m (header = part-table bounds = collision box = Done-when bounds).
- Height: **1.86 m** to top of hood (same as raider A). Width **0.74 m** (sleeve outer faces at x ±0.37); table depth includes the rifle (held across the front: butt near the right hip at z +0.33, muzzle forward at z -0.785; boots toe at z -0.18, pack back at z +0.32). Sheet section 06 gives no dimensions; follow raider A and the existing `raider-night.glb` scale.
- Origin: ground centre between the feet, front -Z (+Y up; Blender front +Y). Root node `RaiderNightC_Root`. Table positions are model-space bind-pose rest metres (rifle slung diagonally down-forward from the right hip in the rest pose).
- **Mesh nodes (5 draws):** `RaiderNightC_Body`, `RaiderNightC_Gear_Hood` (hood + mask), `RaiderNightC_Gear_Pack`, `RaiderNightC_Gear_Rifle`, `RaiderNightC_ink`.
- **Rig (exact, same 19 bone names as raider A):** skin `RaiderNightC_Armature` — `hips, spine, chest, neck, head, shoulder.L, shoulder.R, upper_arm.L, upper_arm.R, lower_arm.L, lower_arm.R, hand.L, hand.R, upper_leg.L, upper_leg.R, lower_leg.L, lower_leg.R, foot.L, foot.R`. `.L` = -X, `.R` = +X. No other bones; no IK/constraints exported.
- **Clips (exact 17 names, same as raider A):** `Idle, Walk, SkatePush, SkateCruise, Ollie, Brake, Fall, BikePedal, Sit, CarDrive, SkateGlide, SkateOllie, Bail, IdleLook, EmoteWave, Point, Victory`. Used by raids: `Idle` (rifle held low, muzzle down-forward), `Walk` (cautious approach ~1.0 m/s), `Point` (aim / fire one-shot). Other slots (includes the 12 `MODEL_PACK.riderClips` names and the legacy aliases) are short low-key reuse clips present by name only.

## Parts (painted meshes `RaiderNightC_Body`, `RaiderNightC_Gear_Hood`, `RaiderNightC_Gear_Pack`, `RaiderNightC_Gear_Rifle`, one atlas `mat_raider-night-c`, 1024 px; hull rule in Ink)

### RaiderNightC_Body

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
| Jacket_Body | box shell, field jacket | 0.47 × 0.54 × 0.26 | 0, 1.22, 0.06 | spine 0.5, chest 0.5 | #8C7A64 with #6E7048 pocket paint | 320 | hull |
| Jacket_Hem | box | 0.46 × 0.12 × 0.26 | 0, 0.9, 0.06 | hips 0.6, spine 0.4 | #7A6A56 | 48 | hull |
| Jacket_Sleeve_Upper_L | tapered sleeve | 0.12 × 0.32 × 0.13 | -0.31, 1.3, 0.02 | upper_arm.L | #8C7A64 | 120 | hull |
| Jacket_Sleeve_Upper_R | tapered sleeve | 0.12 × 0.32 × 0.13 | 0.31, 1.3, 0.02 | upper_arm.R | #8C7A64 | 120 | hull |
| Jacket_Sleeve_Fore_L | tapered sleeve + cuff | 0.1 × 0.28 × 0.11 | -0.31, 0.98, 0.02 | lower_arm.L | #8C7A64, cuff #6E7048 | 110 | hull |
| Jacket_Sleeve_Fore_R | tapered sleeve + cuff | 0.1 × 0.28 × 0.11 | 0.31, 0.98, 0.02 | lower_arm.R | #8C7A64, cuff #6E7048 | 110 | hull |

### RaiderNightC_Gear_Hood

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Bone weight | Colour | Tris | Hull |
|---|---|---|---|---|---|---|---|
| Hood_Crown | box-ish low dome | 0.24 × 0.2 × 0.26 | 0, 1.76, 0.02 | head | #2E2E2C | 140 | hull |
| Hood_Collar | box | 0.3 × 0.14 × 0.26 | 0, 1.58, 0.05 | chest 0.5, neck 0.5 | #2A343A | 48 | hull |
| Mask_Face | box, flat front | 0.17 × 0.16 × 0.04 | 0, 1.64, -0.11 | head | #E8DFC8 with #B15E3A stripe paint | 36 | hull |
| Mask_Strap_L | box strap | 0.03 × 0.04 × 0.22 | -0.095, 1.64, 0 | head | #2E2E2C | 24 | hull |
| Mask_Strap_R | box strap | 0.03 × 0.04 × 0.22 | 0.095, 1.64, 0 | head | #2E2E2C | 24 | hull |

### RaiderNightC_Gear_Pack

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Bone weight | Colour | Tris | Hull |
|---|---|---|---|---|---|---|---|
| Pack_Body | rounded box | 0.3 × 0.36 × 0.18 | 0, 1.26, 0.23 | chest 0.8, spine 0.2 | #6E7048 | 160 | hull |
| Pack_Straps_L | box over shoulder | 0.05 × 0.04 × 0.44 | -0.12, 1.38, 0.03 | chest | #2E2E2C | 32 | hull |
| Pack_Straps_R | box over shoulder | 0.05 × 0.04 × 0.44 | 0.12, 1.38, 0.03 | chest | #2E2E2C | 32 | hull |

### RaiderNightC_Gear_Rifle

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Bone weight | Colour | Tris | Hull |
|---|---|---|---|---|---|---|---|
| R_Butt_Stock | box, tapered | 0.045 × 0.13 × 0.26 | 0.26, 0.95, 0.2 | hips 0.5, hand.R 0.5 | #6B4630 | 48 | hull |
| R_Stock_Wrist | box | 0.04 × 0.07 × 0.16 | 0.23, 0.99, 0.03 | hand.R | #6B4630 | 40 | hull |
| R_Receiver | box, bevelled | 0.045 × 0.07 × 0.22 | 0.19, 1.04, -0.12 | spine 0.4, chest 0.6 | #3B3F3D | 56 | hull |
| R_Fore_End | box | 0.045 × 0.055 × 0.3 | 0.15, 1.08, -0.36 | hand.L | #6B4630 | 60 | hull |
| R_Barrel | cylinder Ø 0.03 × 0.30 | 0.03 × 0.03 × 0.3 | 0.11, 1.11, -0.62 | chest 0.6, hand.L 0.4 | #56606A | 64 | hull |
| R_Muzzle | cylinder Ø 0.036 × 0.03 | 0.036 × 0.036 × 0.03 | 0.1, 1.12, -0.77 | chest | #2E2E2C | 32 | hull |
| R_Magazine | box | 0.035 × 0.06 × 0.08 | 0.19, 0.98, -0.1 | chest | #2E2E2C | 40 | hull |
| R_Scope | cylinder Ø 0.035 × 0.20 | 0.035 × 0.035 × 0.2 | 0.19, 1.095, -0.12 | chest | #2E2E2C | 48 | hull |

## Ink (all hulled parts, class thickness 0.012 m)

- **Ink mesh:** `RaiderNightC_ink`
- Solidify 0.012 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Class ink thickness from `models/STYLE_BLENDER.md` (rider = 0.012 m).
- **Hull manifest:** 34 hull, 0 detail parts (34 rows). Hull: Head, Neck, Torso, Trousers_Waist, Thigh_L, Thigh_R, Shin_L, Shin_R, Boot_L, Boot_R, Mits_L, Mits_R, Jacket_Body, Jacket_Hem, Jacket_Sleeve_Upper_L, Jacket_Sleeve_Upper_R, Jacket_Sleeve_Fore_L, Jacket_Sleeve_Fore_R, Hood_Crown, Hood_Collar, Mask_Face, Mask_Strap_L, Mask_Strap_R, Pack_Body, Pack_Straps_L, Pack_Straps_R, R_Butt_Stock, R_Stock_Wrist, R_Receiver, R_Fore_End, R_Barrel, R_Muzzle, R_Magazine, R_Scope. Detail: none.
- Hull rule: every `hull` row has min dimension ≥ 0.028 m (2 × 0.012 m ink + 0.004 m painted core). `detail` rows are only sub-threshold small parts (max dimension ≤ 0.20 m) left as painted detail on their carrier.
- Ink material `ink`: base #2A1C14, roughness 0.95, metallic 0, specular 0.10, emission 0, alpha 1. Vertex colour `Col` (Byte Color, Face Corner): light (1.00, 1.00, 1.00) for d ≥ 0.20, mid (0.80, 0.75, 0.68) for -0.25 ≤ d < 0.20, dark (0.56, 0.46, 0.38) for d < -0.25, d = dot(face normal, normalize(0.4, 0.5, 0.75)).
- Painted material `mat_raider-night-c`: one 1024 px sRGB atlas, roughness 0.95, metallic 0, specular 0.10, no other maps.

## Collision and use

- Collision box: x -0.37..0.37, y 0.00..1.86, z -0.785..0.33 m — matches Bounds and part-table AABB.
- Game collision: raider capsule from the controller (not the mesh); height 1.86 m in the hood; feet at y 0, forward -Z (the rifle is skinned to the body/arm bones, not a collider).
- Player use: night raid enemy C (rifle variant); rifle dims match `weapon-rifle` (0.96 m long, muzzle forward -Z), held in `RaiderNightC_Gear_Rifle`.

## Sheet traps

- **Rule change:** old docs (`docs/SWARM_CONTRACTS.md` line 658, `web/siege.js` line 9, `docs/SURVIVAL_DESIGN.md` lines 16/530/538) say "no guns". The owner now wants guns and weapons; raider C's rifle is allowed and expected.
- **Old brief superseded:** the old `raider-night` brief had a pipe club and no gun; the current sheet arms C with a rifle.
- Section 06 shows the rifle only small and oblique; no dimensions or palette are given. Use the `weapon-rifle.md` dimensions and the colours in the table; scoped bolt-action only, no assault-rifle or shotgun variants.
- The rifle inside the model matches `weapon-rifle.glb` but is a separate skinned mesh in this file; do not reference the weapon file.
- Sheet text ("RAIDER C — RIFLE", "SILHOUETTE FIRST", "HOODS + MASKS") is sheet chrome, not mesh text. No readable text, serials or brand marks on stock, receiver or scope.
- Hood crown top is y 1.86 m (old 1.90 m was over the contract height); the rifle is within the model's own bounds (muzzle z -0.785, butt z +0.33; header depth includes it, no phantom 1.25 m rifle from the old weapon spec).
- Five gear pieces are merged into 3 removable gear meshes (mask into `Gear_Hood`, straps into `Gear_Pack`), so Body + 3 gear + ink = 5 draws. Every part is ≥ 0.028 m, so all rows are hulled (Detail: none).
- Hood crown top is y 1.86 m (old 1.90 m was over the contract height); the rifle is within the model's own bounds (muzzle z -0.785, butt z +0.33; header depth includes it, no phantom 1.25 m rifle from the old weapon spec).
- Five gear pieces are merged into 3 removable gear meshes (mask into `Gear_Hood`, straps into `Gear_Pack`), so Body + 3 gear + ink = 5 draws. Every part is ≥ 0.028 m, so all rows are hulled (Detail: none).
- Hood crown top is y 1.86 m (old 1.90 m was over the contract height); the rifle is within the model's own bounds (muzzle z -0.785, butt z +0.33; header depth includes it, no phantom 1.25 m rifle from the old weapon spec).
- Five gear pieces are merged into 3 removable gear meshes (mask into `Gear_Hood`, straps into `Gear_Pack`), so Body + 3 gear + ink = 5 draws. Every part is ≥ 0.028 m, so all rows are hulled (Detail: none).
- Hood crown top is y 1.86 m (old 1.90 m was over the contract height); the rifle is within the model's own bounds (muzzle z -0.785, butt z +0.33; header depth includes it, no phantom 1.25 m rifle from the old weapon spec).
- Five gear pieces are merged into 3 removable gear meshes (mask into `Gear_Hood`, straps into `Gear_Pack`), so Body + 3 gear + ink = 5 draws. Every part is ≥ 0.028 m, so all rows are hulled (Detail: none).

## Done when

- [ ] Bounds: x -0.37..0.37, y 0.00..1.86, z -0.785..0.33 m
- [ ] Collision box matches Bounds: x -0.37..0.37, y 0.00..1.86, z -0.785..0.33 m
- [ ] Budget: paint tris 3564 / cap 6000; ink tris 3564; total 7128 / cap 12000; draws 5 / max 5; materials 2 / max 2; atlas 1024 px; GLB < 1400 KB
- [ ] Hull manifest: 34 hull, 0 detail parts (see Ink)
- [ ] Nodes: `RaiderNightC_Root`, `RaiderNightC_Armature` (skin, 19 bones), `RaiderNightC_Body`, `RaiderNightC_Gear_Hood`, `RaiderNightC_Gear_Pack`, `RaiderNightC_Gear_Rifle`, `RaiderNightC_ink`.
- [ ] 17 clips exist with the exact names above; height 1.86 m to hood top, width 0.74 m, feet at y 0, front -Z.
- [ ] GLB plain, embedded texture, no Draco/meshopt; `models/_lib/audit_model.py` passes (`rider` class; waiver in header for the 5-draw gear layout); game loads `new:raider-night-c` with no missing-bone/clip warning.
