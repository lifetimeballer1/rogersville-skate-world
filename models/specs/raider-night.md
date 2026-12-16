# raider-night

- **Ref:** `night_raid_sheet.webp` 06 Raiders approaching — **Raider A — Bat / Mask**. **Id:** `raider-night` (existing `MODEL_IDS.raiderNight` / `MODEL_IDS.raiders.night`; the first night raider, variant A). Replacement for `models/raider-night/raider-night.glb` (same id, nodes, rig and clip names).
- **One line:** Night raider A: hooded, masked scavenger in a long dark rain coat, mitts and boots, carrying a worn wooden bat at his right side.
- **Class:** rider
- **Ink thickness:** 0.012 m
- **Size (W × D × H):** 0.72 × 0.36 × 1.86 m
- **Bounds (x, y, z):** x -0.36..0.36, y 0.00..1.86, z -0.18..0.18 m
- **Collision box:** x -0.36..0.36, y 0.00..1.86, z -0.18..0.18 m
- **Waiver:** 5 draws / 2 materials: Body + 3 removable gear meshes (`RaiderNight_Gear_Coat`, `RaiderNight_Gear_Head` with hood + mask, `RaiderNight_Gear_Bat`) + one merged ink mesh, all paint on one atlas material. Draw count matches the existing raider-night file's 5 draws; needs the same gear-node/README waiver note as the existing file (outside this PR's files).

## Size, grid, origin

- W × D × H: 0.72 × 0.36 × 1.86 m (header = part-table bounds = collision box = Done-when bounds).
- Height: **1.86 m** to top of hood (existing GLB 1.862 m; the night raid placeholder is 1.85–1.9 m). Width **0.72 m** (sleeve outer faces at x ±0.36); depth from table bounds (boots toe z -0.18, coat back z +0.18). Sheet section 06 gives no dimensions; these follow the existing file scale and the game's raid fit.
- Origin: ground centre between the feet, front -Z (+Y up; Blender front +Y). Root node `RaiderNight_Root`. Table positions are model-space bind-pose rest metres.
- **Mesh nodes (5 draws):** `RaiderNight_Body`, `RaiderNight_Gear_Coat`, `RaiderNight_Gear_Head` (hood + mask), `RaiderNight_Gear_Bat`, `RaiderNight_ink`.
- **Rig (exact, same as the existing file):** skin `RaiderNight_Armature`, 19 bones — `hips, spine, chest, neck, head, shoulder.L, shoulder.R, upper_arm.L, upper_arm.R, lower_arm.L, lower_arm.R, hand.L, hand.R, upper_leg.L, upper_leg.R, lower_leg.L, lower_leg.R, foot.L, foot.R`. `.L` = -X, `.R` = +X. No other bones; no IK/constraints exported.
- **Clips (exact 17 names):** `Idle, Walk, SkatePush, SkateCruise, Ollie, Brake, Fall, BikePedal, Sit, CarDrive, SkateGlide, SkateOllie, Bail, IdleLook, EmoteWave, Point, Victory`. Used by raids: `Idle` (breathing, bat resting on shoulder), `Walk` (steady approach, ~1.1 m/s), `Point` (bat swing / attack one-shot, no jump). Other slots (includes the 12 `MODEL_PACK.riderClips` names and the legacy aliases) are short low-key reuse clips derived from Idle/Walk, present by name only.

## Parts (painted meshes `RaiderNight_Body`, `RaiderNight_Gear_Coat`, `RaiderNight_Gear_Head`, `RaiderNight_Gear_Bat`, one atlas `mat_raider-night`, 1024 px; hull rule in Ink)

### RaiderNight_Body

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Bone weight | Colour | Tris | Hull |
|---|---|---|---|---|---|---|---|
| Head | sphere-ish low-poly | 0.18 × 0.22 × 0.2 | 0, 1.66, -0.02 | head | #3B3F3D balaclava (only eye slit skin #B5805A) | 300 | hull |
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

### RaiderNight_Gear_Coat

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Bone weight | Colour | Tris | Hull |
|---|---|---|---|---|---|---|---|
| Coat_Body | long box shell, open front | 0.48 × 0.86 × 0.26 | 0, 0.9, 0.05 | chest 0.4, spine 0.4, hips 0.2 | #2E2E2C | 360 | hull |
| Coat_Skirt_L | lower coat flap | 0.18 × 0.42 × 0.26 | -0.16, 0.44, 0.04 | upper_leg.L 0.6, hips 0.4 | #2E2E2C with #3A4448 wear paint | 48 | hull |
| Coat_Skirt_R | lower coat flap | 0.18 × 0.42 × 0.26 | 0.16, 0.44, 0.04 | upper_leg.R 0.6, hips 0.4 | #2E2E2C with #3A4448 wear paint | 48 | hull |
| Coat_Sleeve_Upper_L | tapered sleeve | 0.12 × 0.32 × 0.13 | -0.3, 1.3, 0.01 | upper_arm.L | #2E2E2C | 120 | hull |
| Coat_Sleeve_Upper_R | tapered sleeve | 0.12 × 0.32 × 0.13 | 0.3, 1.3, 0.01 | upper_arm.R | #2E2E2C | 120 | hull |
| Coat_Sleeve_Fore_L | tapered sleeve + cuff | 0.1 × 0.28 × 0.11 | -0.3, 0.98, 0.02 | lower_arm.L | #2E2E2C, cuff #3A4448 | 110 | hull |
| Coat_Sleeve_Fore_R | tapered sleeve + cuff | 0.1 × 0.28 × 0.11 | 0.3, 0.98, 0.02 | lower_arm.R | #2E2E2C, cuff #3A4448 | 110 | hull |

### RaiderNight_Gear_Head

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Bone weight | Colour | Tris | Hull |
|---|---|---|---|---|---|---|---|
| Hood_Crown | box-ish low dome | 0.24 × 0.2 × 0.26 | 0, 1.76, 0.02 | head | #2E2E2C | 140 | hull |
| Hood_Collar | box | 0.3 × 0.14 × 0.26 | 0, 1.58, 0.05 | chest 0.5, neck 0.5 | #2A343A | 48 | hull |
| Mask_Face | box, flat front | 0.17 × 0.16 × 0.04 | 0, 1.64, -0.11 | head | #E8DFC8 with #B15E3A stripe and #8C7A64 stitch paint | 36 | hull |
| Mask_Strap_L | box strap | 0.03 × 0.04 × 0.22 | -0.095, 1.64, 0 | head | #2E2E2C | 24 | hull |
| Mask_Strap_R | box strap | 0.03 × 0.04 × 0.22 | 0.095, 1.64, 0 | head | #2E2E2C | 24 | hull |

### RaiderNight_Gear_Bat

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Bone weight | Colour | Tris | Hull |
|---|---|---|---|---|---|---|---|
| Bat_Handle | handle, 8-sided | 0.034 × 0.42 × 0.034 | 0.3, 0.98, -0.04 | hand.R | #907060 with #2E2E2C tape | 44 | hull |
| Bat_Knob | knob, 8-sided | 0.04 × 0.03 × 0.04 | 0.3, 0.755, -0.04 | hand.R | #8B6E4E | 28 | hull |
| Bat_Taper | taper, 8-sided | 0.044 × 0.16 × 0.044 | 0.3, 1.27, -0.04 | hand.R | #907060 | 40 | hull |
| Bat_Barrel | barrel, 12-sided | 0.07 × 0.42 × 0.07 | 0.3, 1.49, -0.04 | hand.R | #B98854, scuffs | 72 | hull |

## Ink (all hulled parts, class thickness 0.012 m)

- **Ink mesh:** `RaiderNight_ink`
- Solidify 0.012 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Class ink thickness from `models/STYLE_BLENDER.md` (rider = 0.012 m).
- **Hull manifest:** 28 hull, 0 detail parts (28 rows). Hull: Head, Neck, Torso, Trousers_Waist, Thigh_L, Thigh_R, Shin_L, Shin_R, Boot_L, Boot_R, Mits_L, Mits_R, Coat_Body, Coat_Skirt_L, Coat_Skirt_R, Coat_Sleeve_Upper_L, Coat_Sleeve_Upper_R, Coat_Sleeve_Fore_L, Coat_Sleeve_Fore_R, Hood_Crown, Hood_Collar, Mask_Face, Mask_Strap_L, Mask_Strap_R, Bat_Handle, Bat_Knob, Bat_Taper, Bat_Barrel. Detail: none.
- Hull rule: every `hull` row has min dimension ≥ 0.028 m (2 × 0.012 m ink + 0.004 m painted core). `detail` rows are only sub-threshold small parts (max dimension ≤ 0.20 m) left as painted detail on their carrier.
- Ink material `ink`: base #2A1C14, roughness 0.95, metallic 0, specular 0.10, emission 0, alpha 1. Vertex colour `Col` (Byte Color, Face Corner): light (1.00, 1.00, 1.00) for d ≥ 0.20, mid (0.80, 0.75, 0.68) for -0.25 ≤ d < 0.20, dark (0.56, 0.46, 0.38) for d < -0.25, d = dot(face normal, normalize(0.4, 0.5, 0.75)).
- Painted material `mat_raider-night`: one 1024 px sRGB atlas, roughness 0.95, metallic 0, specular 0.10, no other maps.

## Collision and use

- Collision box: x -0.36..0.36, y 0.00..1.86, z -0.18..0.18 m — matches Bounds and part-table AABB.
- Game collision: raider capsule from the controller (not the mesh); height 1.86 m in the hood; feet at y 0, forward -Z.
- Player use: night raid enemy A (bat variant); weapon bat is held at its right side in `RaiderNight_Gear_Bat` (hand.R), dims match `weapon-bat` (0.78 m long, barrel down).

## Sheet traps

- **Old brief superseded:** `models/README.md` / `models.json` describe `raider-night` as "pipe club, no gun". The owner's current sheet shows Raider A with a **baseball bat** and a mask, and allows guns (Raider C has the rifle, in `raider-night-c.md`). Build the sheet look.
- The night raid sheet is an environment sheet: no dimensions, no turnaround, no palette for the raiders (section 08 palette is for the house/night scene). Use the colours in the table from section 08 (ink night #1E2A32, weathered wood #8C7A64, rust #B15E3A, wet asphalt #3A4448, cream #E8DFC8) plus charcoal #2E2E2C. Do not scale from the picture.
- `RaiderNight_Bat` inside the model uses the same dimensions as `weapon-bat.glb` but is a separate skinned mesh in this file (plain GLB, no external links). Do not reference `weapon-bat.glb`.
- Sheet text ("RAIDER A — BAT / MASK", "SILHOUETTE FIRST", "HOODS + MASKS", "2–4 GROUP") is sheet chrome, not mesh text.
- No readable text on mask, coat or bat.
- Hood crown top is y 1.86 m (old 1.90 m was over the contract height); bat is held at his right side (handle y 0.77..1.19, barrel y 1.28..1.70) and stays inside the 0.72 m width (barrel x 0.265..0.335).
- 4 gear pieces are merged into 3 removable gear meshes (hood + mask in `Gear_Head`), so Body + 3 gear + ink = 5 draws matching the existing file. Every part is ≥ 0.028 m, so all rows are hulled (Detail: none).
- Hood crown top is y 1.86 m (old 1.90 m was over the contract height); bat is held at his right side (handle y 0.77..1.19, barrel y 1.28..1.70) and stays inside the 0.72 m width (barrel x 0.265..0.335).
- 4 gear pieces are merged into 3 removable gear meshes (hood + mask in `Gear_Head`), so Body + 3 gear + ink = 5 draws matching the existing file. Every part is ≥ 0.028 m, so all rows are hulled (Detail: none).
- Hood crown top is y 1.86 m (old 1.90 m was over the contract height); bat is held at his right side in front of the sleeve (z -0.075..-0.005, handle y 0.77..1.19, barrel y 1.28..1.70) and stays inside the 0.72 m width (barrel x 0.265..0.335).
- 4 gear pieces are merged into 3 removable gear meshes (hood + mask in `Gear_Head`), so Body + 3 gear + ink = 5 draws matching the existing file. Every part is ≥ 0.028 m, so all rows are hulled (Detail: none).
- Hood crown top is y 1.86 m (old 1.90 m was over the contract height); bat is held at his right side in front of the sleeve (z -0.075..-0.005, handle y 0.77..1.19, barrel y 1.28..1.70) and stays inside the 0.72 m width (barrel x 0.265..0.335).
- 4 gear pieces are merged into 3 removable gear meshes (hood + mask in `Gear_Head`), so Body + 3 gear + ink = 5 draws matching the existing file. Every part is ≥ 0.028 m, so all rows are hulled (Detail: none).

## Done when

- [ ] Bounds: x -0.36..0.36, y 0.00..1.86, z -0.18..0.18 m
- [ ] Collision box matches Bounds: x -0.36..0.36, y 0.00..1.86, z -0.18..0.18 m
- [ ] Budget: paint tris 3224 / cap 6000; ink tris 3224; total 6448 / cap 12000; draws 5 / max 5; materials 2 / max 2; atlas 1024 px; GLB < 1400 KB
- [ ] Hull manifest: 28 hull, 0 detail parts (see Ink)
- [ ] Nodes: `RaiderNight_Root`, `RaiderNight_Armature` (skin, 19 bones), `RaiderNight_Body`, `RaiderNight_Gear_Coat`, `RaiderNight_Gear_Head`, `RaiderNight_Gear_Bat`, `RaiderNight_ink`.
- [ ] 17 clips exist with the exact names above; height 1.86 m to hood top, width 0.72 m, feet at y 0, front -Z.
- [ ] GLB plain, embedded texture, no Draco/meshopt; `models/_lib/audit_model.py` passes (`rider` class; waiver in header for the existing 5-draw gear layout); game loads `new:raider-night` with no missing-bone/clip warning.
