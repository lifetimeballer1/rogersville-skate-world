# raider-night-c

- **Ref:** `night_raid_sheet.webp` 06 Raiders approaching — **Raider C — Rifle**. **Id:** `raider-night-c` — **new variant id, not in `web/model_pack.js` yet**. Convention: `MODEL_IDS.raiders.nightC`, file `models/raider-night-c/raider-night-c.glb`. Shares skeleton, clip names, height and budgets with `raider-night` (A). **File:** `models/raider-night-c/raider-night-c.glb`.
- **One line:** Night raider C: hooded, masked scavenger in a field jacket with a small pack, old scoped bolt-action rifle held low across the body.

## Size, rig, origin

- Height: **1.86 m** to top of hood (same as raider A). Width 0.74 m, depth 0.58 m including the pack; the rifle is held along the body (muzzle forward -Z, butt near right hip, within 0.62 m depth of the model's front). Sheet section 06 gives no dimensions; follow raider A.
- Origin: ground centre between the feet, front -Z (+Y up; Blender front +Y). Root node `RaiderNightC_Root`.
- **Rig (exact, same 19 bone names as raider A):** skin `RaiderNightC_Armature` — `hips, spine, chest, neck, head, shoulder.L, shoulder.R, upper_arm.L, upper_arm.R, lower_arm.L, lower_arm.R, hand.L, hand.R, upper_leg.L, upper_leg.R, lower_leg.L, lower_leg.R, foot.L, foot.R`. `.L` = -X, `.R` = +X. No other bones; no IK/constraints exported.
- **Clips (exact 17 names, same as raider A):** `Idle, Walk, SkatePush, SkateCruise, Ollie, Brake, Fall, BikePedal, Sit, CarDrive, SkateGlide, SkateOllie, Bail, IdleLook, EmoteWave, Point, Victory`. Used by raids: `Idle` (rifle held low, muzzle down-forward), `Walk` (cautious approach ~1.0 m/s), `Point` (aim / fire one-shot). Other slots (includes the 12 `MODEL_PACK.riderClips` names and the legacy aliases) are short low-key reuse clips present by name only.
- **Bind pose:** standing, rifle held across the body with `hand.R` at the stock wrist and `hand.L` under the fore-end; both hands and the whole rifle skinned to the bones so the static spawn reads as an armed raider. Nodes: `RaiderNightC_Root` → `RaiderNightC_Armature` (skin) → `RaiderNightC_Body`, `RaiderNightC_Gear_Jacket`, `RaiderNightC_Gear_Hood`, `RaiderNightC_Gear_Mask`, `RaiderNightC_Gear_Pack`, `RaiderNightC_Gear_Rifle`, `RaiderNightC_ink`.

## Parts (painted meshes, one atlas `mat_raider-night-c`, 1024 px; all skinned to the 19 bones)

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Bone weight | Colour | Tris |
|---|---|---|---|---|---|---|
| **RaiderNightC_Body** | | | | | | |
| Head | sphere-ish low-poly | 0.18 × 0.22 × 0.20 | 0, 1.70, -0.01 | head | #3B3F3D balaclava, eye slit skin #B5805A | 280 |
| Neck | cylinder Ø 0.11 × 0.10 | 0.11 × 0.10 × 0.11 | 0, 1.56, 0 | neck | #2E2E2C | 40 |
| Torso | box-ish | 0.42 × 0.48 × 0.25 | 0, 1.26, 0 | spine 0.4, chest 0.6 | #2E2E2C | 200 |
| Trousers_Waist | box | 0.36 × 0.16 × 0.23 | 0, 0.96, 0 | hips | #3A4448 | 140 |
| Thigh_L/R | tapered box | 0.15 × 0.44 × 0.17 each | ±0.10, 0.70, 0 | upper_leg.L/R | #3A4448 | 120 |
| Shin_L/R | tapered box | 0.12 × 0.40 × 0.14 each | ±0.10, 0.27, 0 | lower_leg.L/R | #3A4448, knee patch #6E7048 paint | 120 |
| Boot_L/R | box + toe box | 0.12 × 0.18 × 0.28 each | ±0.10, 0.09, -0.04 | foot.L/R | #2E2E2E, sole #1E2A32 | 160 |
| Mits_L/R | box + thumb | 0.09 × 0.15 × 0.06 each | ±0.28, 0.84, 0.03 (pose: on rifle) | hand.L/R | #6E7048 wool | 100 |
| **RaiderNightC_Gear_Jacket** | | | | | | |
| Jacket_Body | box shell | 0.47 × 0.54 × 0.29 | 0, 1.24, 0.01 | spine 0.5, chest 0.5 | #8C7A64 with #6E7048 pocket paint | 300 |
| Jacket_Hem | box | 0.46 × 0.12 × 0.29 | 0, 0.92, 0.01 | hips 0.6, spine 0.4 | #7A6A56 | 48 |
| Jacket_Sleeve_Upper_L/R | tapered box | 0.12 × 0.32 × 0.13 each | ±0.27, 1.36, 0.01 | upper_arm.L/R | #8C7A64 | 96 |
| Jacket_Sleeve_Fore_L/R | tapered box | 0.10 × 0.28 × 0.11 each | ±0.28, 1.06, 0.02 | lower_arm.L/R | #8C7A64, cuff #6E7048 | 96 |
| **RaiderNightC_Gear_Hood** | | | | | | |
| Hood_Crown | box-ish low dome | 0.24 × 0.20 × 0.26 | 0, 1.80, 0.02 | head | #2E2E2C | 120 |
| Hood_Collar | box | 0.30 × 0.14 × 0.26 | 0, 1.62, 0.05 | chest 0.5, neck 0.5 | #2A343A | 36 |
| **RaiderNightC_Gear_Mask** | | | | | | |
| Mask_Face | box, flat front | 0.17 × 0.16 × 0.04 | 0, 1.68, -0.11 | head | #E8DFC8 with #B15E3A stripe paint | 24 |
| Mask_Strap | 2 boxes | 0.02 × 0.04 × 0.22 | ±0.095, 1.68, 0.0 | head | #2E2E2C | 24 |
| **RaiderNightC_Gear_Pack** | | | | | | |
| Pack_Body | rounded box | 0.30 × 0.36 × 0.18 | 0, 1.28, 0.24 | chest 0.8, spine 0.2 | #6E7048 | 140 |
| Pack_Straps_L/R | 2 boxes over shoulders | 0.05 × 0.04 × 0.34 | ±0.12, 1.40, 0.07 | chest | #2E2E2C | 24 |
| **RaiderNightC_Gear_Rifle** (= `weapon-rifle.glb` dims 0.06 × 0.17 × 0.96 m, held) | | | | | | |
| R_Butt_Stock | box, tapered | 0.045 × 0.13 × 0.28 | local, see pose | hips 0.5, hand.R 0.5 | #6B4630 | 12 |
| R_Stock_Wrist | box | 0.04 × 0.07 × 0.16 | local | hand.R | #6B4630 | 12 |
| R_Fore_End | box | 0.045 × 0.055 × 0.36 | local | hand.L | #6B4630 | 12 |
| R_Receiver | box | 0.045 × 0.07 × 0.22 | local | spine 0.4, chest 0.6 | #3B3F3D | 12 |
| R_Barrel | cylinder Ø 0.022 × 0.56 | 0.022 × 0.022 × 0.56 | local | chest 0.6, hand.L 0.4 | #56606A | 16 |
| R_Muzzle | cylinder Ø 0.028 × 0.03 | 0.028 × 0.028 × 0.03 | local, at -Z end | chest | #2E2E2C | 12 |
| R_Magazine | box | 0.035 × 0.06 × 0.08 | local | chest | #2E2E2C | 12 |
| R_Scope | cylinder Ø 0.035 × 0.28 | 0.035 × 0.035 × 0.28 | local, above receiver | chest | #2E2E2C | 16 |
| R_Scope_Bell | cylinder Ø 0.048 × 0.05 | 0.048 × 0.048 × 0.05 | local | chest | #2E2E2C | 12 |

**Budget:** one 1024 px atlas (1 atlas, `mat_raider-night-c`). Paint tris: budget ≤ 2,500, ceiling 6,000. Ink tris ≤ paint. Total ≤ 5,000 (ceilings 20,000; `audit_model.py` rider/enemy cap 12,000). Draws: 7 paint meshes + `ink` = 8 (character budget ≤ 8). GLB < 1.5 MB.

## Ink (all parts)

- One shell `RaiderNightC_ink`: duplicate of `Body`, `Gear_Jacket`, `Gear_Hood`, `Gear_Pack` (exclude thin `Gear_Mask` and the `Gear_Rifle` barrel/scope from the hull to keep the gun reading clean; stock and fore-end may stay paint only), joined into one mesh, skinned with the same weights, Solidify 0.012 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Material `ink`: #2A1C14, roughness 0.95, metallic 0, specular 0.10, emission 0, alpha 1.
- Vertex colour `Col` (Byte Color, Face Corner): light (1.00, 1.00, 1.00) d ≥ 0.20; mid (0.80, 0.75, 0.68) -0.25 ≤ d < 0.20; dark (0.56, 0.46, 0.38) d < -0.25; d = dot(face normal, normalize(0.4, 0.5, 0.75)).
- Painted material `mat_raider-night-c`: one 1024 px sRGB atlas, roughness 0.95, metallic 0, specular 0.10, no other maps.
- Hand rule: every body/jacket/pack part over 0.20 m is hulled; the rifle is the exception noted above. Coverage ≤ 0.085 m. Overrides `STYLE_BLENDER.md` thickness table.

## Collision and use

- Game collision: raider capsule (radius ≈ 0.32 m, height 1.86 m) from enemy stats; mesh fits inside it (rifle muzzle is within 0.62 m forward of origin, inside the capsule's forward reach used for hits); feet at y 0. No invisible larger box.
- Player use: night raid attacker C — the ranged member who hangs back while A and B close in. **Gun combat is approved by the owner** (see Sheet traps). Model only; the code lane wires aim/fire and the muzzle position (rifle muzzle node/bone at the -Z end of the barrel).

## Sheet traps

- **Rule change:** old docs (`docs/SWARM_CONTRACTS.md` line 658, `web/siege.js` line 9, `docs/SURVIVAL_DESIGN.md` lines 16/530/538) say "no guns". The owner now wants guns and weapons; raider C's rifle is allowed and expected.
- **Old brief superseded:** the old `raider-night` brief had a pipe club and no gun; the current sheet arms C with a rifle.
- Section 06 shows the rifle only small and oblique; no dimensions or palette are given. Use the `weapon-rifle.md` dimensions and the colours in the table; scoped bolt-action only, no assault-rifle or shotgun variants.
- The rifle inside the model matches `weapon-rifle.glb` but is a separate skinned mesh in this file; do not reference the weapon file.
- Sheet text ("RAIDER C — RIFLE", "SILHOUETTE FIRST", "HOODS + MASKS") is sheet chrome, not mesh text. No readable text, serials or brand marks on stock, receiver or scope.

## Done when

- [ ] Nodes exactly: `RaiderNightC_Root`, `RaiderNightC_Armature` (skin, 19 bones), `RaiderNightC_Body`, `RaiderNightC_Gear_Jacket`, `RaiderNightC_Gear_Hood`, `RaiderNightC_Gear_Mask`, `RaiderNightC_Gear_Pack`, `RaiderNightC_Gear_Rifle`, `RaiderNightC_ink`; no other meshes.
- [ ] Bind pose: top of hood y = 1.86 m, feet at y 0, bounds x ±0.37, z −0.62…+0.36; front -Z; rifle muzzle forward (-Z), hands on stock wrist and fore-end.
- [ ] 17 clips exist with the exact names; `Idle`, `Walk`, `Point` (aim/fire) usable; all skinned only to the 19 bones.
- [ ] Paint tris ≤ 2,500; ink ≤ paint; total ≤ 5,000; draws ≤ 8; atlas ≤ 1024; one `mat_raider-night-c` + `ink`.
- [ ] `RaiderNightC_ink` 0.012 m, flipped, rim off, material checks pass; parts > 0.20 m hulled (except the rifle note); coverage ≤ 0.085 m.
- [ ] Plain GLB, no Draco/meshopt, < 1.5 MB; `audit_model.py` passes; no readable text on the rifle.
