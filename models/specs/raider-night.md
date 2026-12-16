# raider-night

- **Ref:** `night_raid_sheet.webp` 06 Raiders approaching — **Raider A — Bat / Mask**. **Id:** `raider-night` (existing `MODEL_IDS.raiderNight` / `MODEL_IDS.raiders.night`; the first night raider, variant A). Replacement for `models/raider-night/raider-night.glb` (same id, nodes, rig and clip names).
- **One line:** Night raider A: hooded, masked scavenger in a long dark rain coat, mitts and boots, carrying a worn wooden bat over the shoulder.

## Size, rig, origin

- Height: **1.86 m** to top of hood (existing GLB 1.862 m; the night raid placeholder is 1.85–1.9 m). Width 0.72 m, depth 0.55 m including hood and pack. Sheet section 06 gives no dimensions; these follow the existing file and the 1.75 m player for scale contrast.
- Origin: ground centre between the feet, front -Z (+Y up; Blender front +Y). Root node `RaiderNight_Root`.
- **Rig (exact, same as the existing file):** skin `RaiderNight_Armature`, 19 bones — `hips, spine, chest, neck, head, shoulder.L, shoulder.R, upper_arm.L, upper_arm.R, lower_arm.L, lower_arm.R, hand.L, hand.R, upper_leg.L, upper_leg.R, lower_leg.L, lower_leg.R, foot.L, foot.R`. `.L` = -X, `.R` = +X. No other bones; no IK/constraints exported.
- **Clips (exact 17 names):** `Idle, Walk, SkatePush, SkateCruise, Ollie, Brake, Fall, BikePedal, Sit, CarDrive, SkateGlide, SkateOllie, Bail, IdleLook, EmoteWave, Point, Victory`. Used by raids: `Idle` (breathing, bat resting on shoulder), `Walk` (steady approach, ~1.1 m/s), `Point` (bat swing / attack one-shot, no jump). Other slots (includes the 12 `MODEL_PACK.riderClips` names and the legacy aliases) are short low-key reuse clips derived from Idle/Walk, present by name only.
- **Bind pose: standing, bat held in `hand.R` resting on the right shoulder** (so a static spawn reads as an armed raider; the mesh node `RaiderNightA_Bat` is skinned 100% to `hand.R`). Existing nodes: `RaiderNight_Root` → `RaiderNight_Armature` (skin) → `RaiderNight_Body`, `RaiderNight_Gear_Coat`, `RaiderNight_Gear_Hood`, `RaiderNight_Gear_Mask`, `RaiderNight_Gear_Bat`, `RaiderNight_ink`.

## Parts (painted meshes, one atlas `mat_raider-night`, 1024 px; all skinned to the 19 bones)

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Bone weight | Colour | Tris |
|---|---|---|---|---|---|---|
| **RaiderNight_Body** | | | | | | |
| Head | sphere-ish low-poly | 0.18 × 0.22 × 0.20 | 0, 1.70, -0.01 | head | #3B3F3D balaclava (only eye slit skin #B5805A) | 280 |
| Neck | cylinder Ø 0.11 × 0.10 | 0.11 × 0.10 × 0.11 | 0, 1.56, 0 | neck | #2E2E2C | 40 |
| Torso | box-ish | 0.42 × 0.48 × 0.25 | 0, 1.26, 0 | spine 0.4, chest 0.6 | #2E2E2C | 200 |
| Trousers_Waist | box | 0.36 × 0.16 × 0.23 | 0, 0.96, 0 | hips | #3A4448 | 140 |
| Thigh_L/R | tapered box | 0.15 × 0.44 × 0.17 each | ±0.10, 0.70, 0 | upper_leg.L/R | #3A4448 | 120 |
| Shin_L/R | tapered box | 0.12 × 0.40 × 0.14 each | ±0.10, 0.27, 0 | lower_leg.L/R | #3A4448, knee patch #6E7048 paint | 120 |
| Boot_L/R | box + toe box | 0.12 × 0.18 × 0.28 each | ±0.10, 0.09, -0.04 | foot.L/R | #2E2E2E, sole #1E2A32 | 160 |
| Mits_L/R | box + thumb | 0.09 × 0.15 × 0.06 each | ±0.28, 0.84, 0.03 | hand.L/R | #6E7048 wool | 100 |
| **RaiderNight_Gear_Coat** | | | | | | |
| Coat_Body | long box shell, open front | 0.48 × 0.86 × 0.30 | 0, 0.92, 0.01 | chest 0.4, spine 0.4, hips 0.2 | #2E2E2C | 320 |
| Coat_Skirt_L/R | box ×2 lower flaps | 0.18 × 0.42 × 0.26 | ±0.16, 0.48, 0.01 | upper_leg.L/R 0.6, hips 0.4 | #2E2E2C with #3A4448 wear paint | 48 |
| Coat_Sleeve_Upper_L/R | tapered box | 0.12 × 0.32 × 0.13 each | ±0.27, 1.36, 0.01 | upper_arm.L/R | #2E2E2C | 96 |
| Coat_Sleeve_Fore_L/R | tapered box | 0.10 × 0.28 × 0.11 each | ±0.28, 1.06, 0.02 | lower_arm.L/R | #2E2E2C, cuff #3A4448 | 96 |
| Coat_Buttons | paint only | — | front placket | — | #56606A | 0 |
| **RaiderNight_Gear_Hood** | | | | | | |
| Hood_Crown | box-ish low dome | 0.24 × 0.20 × 0.26 | 0, 1.80, 0.02 | head | #2E2E2C | 120 |
| Hood_Collar | box | 0.30 × 0.14 × 0.26 | 0, 1.62, 0.05 | chest 0.5, neck 0.5 | #2A343A | 36 |
| **RaiderNight_Gear_Mask** | | | | | | |
| Mask_Face | box, flat front | 0.17 × 0.16 × 0.04 | 0, 1.68, -0.11 | head | #E8DFC8 with #B15E3A stripe and #8C7A64 stitch paint | 24 |
| Mask_Strap | 2 boxes | 0.02 × 0.04 × 0.22 | ±0.095, 1.68, 0.0 | head | #2E2E2C | 24 |
| **RaiderNight_Gear_Bat** (= `weapon-bat.glb` dims 0.07 × 0.78 m, held) | | | | | | |
| Bat_Handle | cylinder Ø 0.028 × 0.24 | 0.028 × 0.028 × 0.24 | local to hand.R | hand.R | #907060 with #2E2E2C tape | 16 |
| Bat_Barrel | cylinder Ø 0.065 × 0.50 | 0.065 × 0.065 × 0.50 | local to hand.R | hand.R | #B98854, scuffs | 16 |
| Bat_End | cylinder Ø 0.066 × 0.02 | 0.066 × 0.066 × 0.02 | local to hand.R | hand.R | #8B6E4E | 12 |

**Budget:** one 1024 px atlas (1 atlas, `mat_raider-night`). Paint tris: budget ≤ 2,500, ceiling 6,000. Ink tris ≤ paint. Total ≤ 5,000 (ceilings 20,000; `audit_model.py` rider/enemy cap 12,000). Draws: 6 paint meshes + `ink` = 7. GLB < 1.5 MB.

## Ink (all parts)

- One shell `RaiderNight_ink`: duplicate of `Body`, `Gear_Coat`, `Gear_Hood`, `Gear_Bat` (exclude thin `Gear_Mask` and its strap from the hull; they stay paint only), joined into one mesh, skinned with the same weights, Solidify 0.012 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Material `ink`: #2A1C14, roughness 0.95, metallic 0, specular 0.10, emission 0, alpha 1.
- Vertex colour `Col` (Byte Color, Face Corner): light (1.00, 1.00, 1.00) d ≥ 0.20; mid (0.80, 0.75, 0.68) -0.25 ≤ d < 0.20; dark (0.56, 0.46, 0.38) d < -0.25; d = dot(face normal, normalize(0.4, 0.5, 0.75)).
- Painted material `mat_raider-night`: one 1024 px sRGB atlas, roughness 0.95, metallic 0, specular 0.10, no other maps.
- Hand rule: every body/coat/bat part over 0.20 m is hulled; only ≤ 0.20 m parts (mits, mask, boots) may stay paint only. Coverage ≤ 0.085 m. Overrides `STYLE_BLENDER.md` thickness table.

## Collision and use

- Game collision: raider capsule (radius ≈ 0.32 m, height 1.86 m) from enemy stats; mesh fits inside it; feet at y 0. No invisible larger box.
- Player use: night raid attacker A (`web/night_raid.js` currently spawns a placeholder box figure; this model replaces it — model only, code lane wires it). Raid role: bat melee; appears in a 2–4 raider group with B and C.

## Sheet traps

- **Old brief superseded:** `models/README.md` / `models.json` describe `raider-night` as "pipe club, no gun". The owner's current sheet shows Raider A with a **baseball bat** and a mask, and allows guns (Raider C has the rifle, in `raider-night-c.md`). Build the sheet look.
- The night raid sheet is an environment sheet: no dimensions, no turnaround, no palette for the raiders (section 08 palette is for the house/night scene). Use the colours in the table from section 08 (ink night #1E2A32, weathered wood #8C7A64, rust #B15E3A, wet asphalt #3A4448, cream #E8DFC8) plus charcoal #2E2E2C. Do not scale from the picture.
- `RaiderNight_Bat` inside the model uses the same dimensions as `weapon-bat.glb` but is a separate skinned mesh in this file (plain GLB, no external links). Do not reference `weapon-bat.glb`.
- Sheet text ("RAIDER A — BAT / MASK", "SILHOUETTE FIRST", "HOODS + MASKS", "2–4 GROUP") is sheet chrome, not mesh text.
- No readable text on mask, coat or bat.

## Done when

- [ ] Nodes exactly: `RaiderNight_Root`, `RaiderNight_Armature` (skin, 19 bones), `RaiderNight_Body`, `RaiderNight_Gear_Coat`, `RaiderNight_Gear_Hood`, `RaiderNight_Gear_Mask`, `RaiderNight_Gear_Bat`, `RaiderNight_ink`; no other meshes.
- [ ] Bind pose: top of hood y = 1.86 m, feet at y 0, bounds x ±0.36, z −0.30…+0.25; front -Z; bat held on the right shoulder in `hand.R`.
- [ ] 17 clips exist with the exact names; `Idle`, `Walk` and `Point` (bat swing) are usable; all skinned only to the 19 bones.
- [ ] Paint tris ≤ 2,500; ink ≤ paint; total ≤ 5,000; draws ≤ 7; atlas ≤ 1024; one `mat_raider-night` + `ink`.
- [ ] `RaiderNight_ink` 0.012 m, flipped, rim off, material checks pass; parts > 0.20 m hulled; coverage ≤ 0.085 m.
- [ ] Plain GLB, no Draco/meshopt, < 1.5 MB; `audit_model.py` passes; loads `new:raider-night` with no missing-bone/clip warning.
