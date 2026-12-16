# raider-night-b

- **Ref:** `night_raid_sheet.webp` 06 Raiders approaching — **Raider B — Flashlight / Pack**. **Id:** `raider-night-b` — **new variant id, not in `web/model_pack.js` yet**. Convention: `MODEL_IDS.raiders.nightB`, file `models/raider-night-b/raider-night-b.glb`. Variant B shares the skeleton, clip names, height and budgets of `raider-night` (A). **File:** `models/raider-night-b/raider-night-b.glb`.
- **One line:** Night raider B: hooded, masked scavenger in a dark jacket with a large kit pack, flashlight beam in the right hand.

## Size, rig, origin

- Height: **1.86 m** to top of hood (same as raider A). Width 0.74 m, depth 0.72 m including the pack. Sheet section 06 gives no dimensions; follow raider A and the existing `raider-night.glb` scale.
- Origin: ground centre between the feet, front -Z (+Y up; Blender front +Y). Root node `RaiderNightB_Root`.
- **Rig (exact, same 19 bone names as raider A):** skin `RaiderNightB_Armature` — `hips, spine, chest, neck, head, shoulder.L, shoulder.R, upper_arm.L, upper_arm.R, lower_arm.L, lower_arm.R, hand.L, hand.R, upper_leg.L, upper_leg.R, lower_leg.L, lower_leg.R, foot.L, foot.R`. `.L` = -X, `.R` = +X. No other bones; no IK/constraints exported.
- **Clips (exact 17 names, same as raider A):** `Idle, Walk, SkatePush, SkateCruise, Ollie, Brake, Fall, BikePedal, Sit, CarDrive, SkateGlide, SkateOllie, Bail, IdleLook, EmoteWave, Point, Victory`. Used by raids: `Idle` (flashlight held low, scanning), `Walk` (steady approach ~1.1 m/s), `Point` (shove / light-in-face one-shot). Other slots (includes the 12 `MODEL_PACK.riderClips` names and the legacy aliases) are short low-key reuse clips present by name only.
- **Bind pose:** standing, flashlight held in `hand.R` at hip height, lens forward (-Z), pack on the back (static spawn reads as a searching raider). Nodes: `RaiderNightB_Root` → `RaiderNightB_Armature` (skin) → `RaiderNightB_Body`, `RaiderNightB_Gear_Jacket`, `RaiderNightB_Gear_Hood`, `RaiderNightB_Gear_Mask`, `RaiderNightB_Gear_Pack`, `RaiderNightB_Gear_Flashlight`, `RaiderNightB_ink`.

## Parts (painted meshes, one atlas `mat_raider-night-b`, 1024 px; all skinned to the 19 bones)

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Bone weight | Colour | Tris |
|---|---|---|---|---|---|---|
| **RaiderNightB_Body** | | | | | | |
| Head | sphere-ish low-poly | 0.18 × 0.22 × 0.20 | 0, 1.70, -0.01 | head | #3B3F3D balaclava, eye slit skin #B5805A | 280 |
| Neck | cylinder Ø 0.11 × 0.10 | 0.11 × 0.10 × 0.11 | 0, 1.56, 0 | neck | #2E2E2C | 40 |
| Torso | box-ish | 0.42 × 0.48 × 0.25 | 0, 1.26, 0 | spine 0.4, chest 0.6 | #2E2E2C | 200 |
| Trousers_Waist | box | 0.36 × 0.16 × 0.23 | 0, 0.96, 0 | hips | #3A4448 | 140 |
| Thigh_L/R | tapered box | 0.15 × 0.44 × 0.17 each | ±0.10, 0.70, 0 | upper_leg.L/R | #3A4448 | 120 |
| Shin_L/R | tapered box | 0.12 × 0.40 × 0.14 each | ±0.10, 0.27, 0 | lower_leg.L/R | #3A4448, knee patch #6E7048 paint | 120 |
| Boot_L/R | box + toe box | 0.12 × 0.18 × 0.28 each | ±0.10, 0.09, -0.04 | foot.L/R | #2E2E2E, sole #1E2A32 | 160 |
| Mits_L/R | box + thumb | 0.09 × 0.15 × 0.06 each | ±0.28, 0.84, 0.03 | hand.L/R | #6E7048 wool | 100 |
| **RaiderNightB_Gear_Jacket** | | | | | | |
| Jacket_Body | box shell | 0.47 × 0.52 × 0.29 | 0, 1.24, 0.01 | spine 0.5, chest 0.5 | #2E2E2C with #6E7048 lining paint | 300 |
| Jacket_Hem | box | 0.46 × 0.12 × 0.29 | 0, 0.92, 0.01 | hips 0.6, spine 0.4 | #2A343A | 48 |
| Jacket_Sleeve_Upper_L/R | tapered box | 0.12 × 0.32 × 0.13 each | ±0.27, 1.36, 0.01 | upper_arm.L/R | #2E2E2C | 96 |
| Jacket_Sleeve_Fore_L/R | tapered box | 0.10 × 0.28 × 0.11 each | ±0.28, 1.06, 0.02 | lower_arm.L/R | #2E2E2C, cuff #3A4448 | 96 |
| **RaiderNightB_Gear_Hood** | | | | | | |
| Hood_Crown | box-ish low dome | 0.24 × 0.20 × 0.26 | 0, 1.80, 0.02 | head | #2E2E2C | 120 |
| Hood_Collar | box | 0.30 × 0.14 × 0.26 | 0, 1.62, 0.05 | chest 0.5, neck 0.5 | #2A343A | 36 |
| **RaiderNightB_Gear_Mask** | | | | | | |
| Mask_Face | box, flat front | 0.17 × 0.16 × 0.04 | 0, 1.68, -0.11 | head | #E8DFC8 with #B15E3A stripe paint | 24 |
| Mask_Strap | 2 boxes | 0.02 × 0.04 × 0.22 | ±0.095, 1.68, 0.0 | head | #2E2E2C | 24 |
| **RaiderNightB_Gear_Pack** | | | | | | |
| Pack_Body | rounded box | 0.36 × 0.50 × 0.26 | 0, 1.22, 0.29 | chest 0.8, spine 0.2 | #6E7048 | 220 |
| Pack_Flap | box | 0.36 × 0.12 × 0.28 | 0, 1.44, 0.29 | chest | #56583A | 24 |
| Pack_Roll | cylinder Ø 0.12 × 0.38, axis X | 0.38 × 0.12 × 0.12 | 0, 1.52, 0.29 | chest | #B59E78 | 32 |
| Pack_Straps_L/R | 2 boxes over shoulders | 0.05 × 0.04 × 0.36 | ±0.13, 1.38, 0.08 | chest | #2E2E2C | 24 |
| Strap_Buckle_1..2 | box ×2 | 0.04 × 0.05 × 0.02 | ±0.13, 1.32, -0.135 | chest | #56606A | 24 |
| **RaiderNightB_Gear_Flashlight** (= `tool-flashlight.glb` look: Ø 0.05, L 0.15 m, held) | | | | | | |
| Flash_Body | cylinder Ø 0.038 × 0.11, axis Z | 0.038 × 0.038 × 0.11 | local to hand.R | hand.R | #5A5E3C | 16 |
| Flash_Head | cylinder Ø 0.05 × 0.04 | 0.05 × 0.05 × 0.04 | local to hand.R, lens at -Z | hand.R | #4A4E32, lens #D6C3A3 paint (no emission) | 16 |

**Budget:** one 1024 px atlas (1 atlas, `mat_raider-night-b`). Paint tris: budget ≤ 2,700, ceiling 6,000. Ink tris ≤ paint. Total ≤ 5,400 (ceilings 20,000; `audit_model.py` rider/enemy cap 12,000). Draws: 7 paint meshes + `ink` = 8 (character budget ≤ 8). GLB < 1.5 MB.

## Ink (all parts)

- One shell `RaiderNightB_ink`: duplicate of `Body`, `Gear_Jacket`, `Gear_Hood`, `Gear_Pack` (exclude thin `Gear_Mask`, `Gear_Flashlight` and pack straps from the hull; they stay paint only), joined into one mesh, skinned with the same weights, Solidify 0.012 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Material `ink`: #2A1C14, roughness 0.95, metallic 0, specular 0.10, emission 0, alpha 1.
- Vertex colour `Col` (Byte Color, Face Corner): light (1.00, 1.00, 1.00) d ≥ 0.20; mid (0.80, 0.75, 0.68) -0.25 ≤ d < 0.20; dark (0.56, 0.46, 0.38) d < -0.25; d = dot(face normal, normalize(0.4, 0.5, 0.75)).
- Painted material `mat_raider-night-b`: one 1024 px sRGB atlas, roughness 0.95, metallic 0, specular 0.10, no other maps.
- Hand rule: every body/jacket/pack part over 0.20 m is hulled; only ≤ 0.20 m parts (mits, boots, mask, flashlight) may stay paint only. Coverage ≤ 0.085 m. Overrides `STYLE_BLENDER.md` thickness table.

## Collision and use

- Game collision: raider capsule (radius ≈ 0.34 m, height 1.86 m) from enemy stats, includes the pack depth; mesh fits inside; feet at y 0. No invisible larger box.
- Player use: night raid attacker B; searches with a flashlight cone, flanks the player while A presses with the bat and C holds back with the rifle. Model only — the code lane wires it; the flashlight beam is a game spotlight, not mesh.

## Sheet traps

- "Raider B — Flashlight / Pack" appears once in section 06 with no turnaround, no dimensions, no palette. Use the raider A conventions and the colours in the table. Do not scale from the picture.
- **Flashlight lens is painted, not emissive** (`mat_raider-night-b` is one matte material like every other model).
- The sheet's group note "SILHOUETTE FIRST — HOODS + MASKS — 2–4 GROUP" is art direction; the pack must still keep the raider silhouette distinct from A (bigger back profile) without exceeding the width/depth limits.
- Sheet text ("RAIDER B — FLASHLIGHT PACK", "FRONT") is sheet chrome, not mesh text. No readable marks on pack, mask or flashlight.
- Flashlight inside the model uses the same look as `tool-flashlight.glb` but is a separate skinned mesh in this file; do not reference the tool file.

## Done when

- [ ] Nodes exactly: `RaiderNightB_Root`, `RaiderNightB_Armature` (skin, 19 bones), `RaiderNightB_Body`, `RaiderNightB_Gear_Jacket`, `RaiderNightB_Gear_Hood`, `RaiderNightB_Gear_Mask`, `RaiderNightB_Gear_Pack`, `RaiderNightB_Gear_Flashlight`, `RaiderNightB_ink`; no other meshes.
- [ ] Bind pose: top of hood y = 1.86 m, feet at y 0, bounds x ±0.37, z −0.30…+0.42; front -Z; flashlight in `hand.R` pointed -Z.
- [ ] 17 clips exist with the exact names; `Idle`, `Walk`, `Point` usable; all skinned only to the 19 bones.
- [ ] Paint tris ≤ 2,700; ink ≤ paint; total ≤ 5,400; draws ≤ 8; atlas ≤ 1024; one `mat_raider-night-b` + `ink`.
- [ ] `RaiderNightB_ink` 0.012 m, flipped, rim off, material checks pass; parts > 0.20 m hulled; coverage ≤ 0.085 m.
- [ ] Plain GLB, no Draco/meshopt, < 1.5 MB; `audit_model.py` passes; no emissive material.
