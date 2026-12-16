# hollow-swarm

- **Ref:** `hollow_sheet.webp` (INFECTED ENEMY — Quiet Infected Townsfolk, Wanderer Variant A — Male Late 50s, REF ENEMY_QIT_01). **Id:** `hollow-swarm` (`MODEL_IDS.hollow`, item model `hollow-swarm`). Replacement for the existing `models/hollow-swarm/hollow-swarm.glb` (same id, nodes, skin and clip names).
- **One line:** Quiet infected townsman: hunched, head-down male in late 50s, torn sage/rust plaid shirt, dark canvas vest, stained work pants, worn boots, lanyard and belt.
- **Class:** rider
- **Ink thickness:** 0.012 m
- **Size (W × D × H):** 0.70 × 0.345 × 1.95 m
- **Bounds (x, y, z):** x -0.35..0.35, y 0.00..1.95, z -0.215..0.13 m
- **Collision box:** x -0.35..0.35, y 0.00..1.95, z -0.215..0.13 m
- **Waiver:** 4 draws / 2 materials: Body + 2 removable gear meshes (`HollowSwarm_Gear_Belt`, `HollowSwarm_Gear_Lanyard`) + one merged ink mesh, all paint on one atlas material. Draw count matches the existing file's 4 draws; the old separate `Gear_Vest` mesh is folded into `HollowSwarm_Body` (same material/atlas). Needs the README/AUDIT gear-node note (outside this PR's files).

## Size, grid, origin

- W × D × H: 0.70 × 0.345 × 1.95 m (header = part-table bounds = collision box = Done-when bounds).
- Height: **1.95 m at the top of the hair/head in the bind/idle hunch** (game contract; existing GLB 1.946 m). Upright the rig would be ~2.15 m — never show it fully upright. Width **0.70 m** (arm/hand outer faces at x ±0.35); depth from table bounds (head down-forward, toes at z -0.20, vest back at z +0.13); hunch is modelled by the low head/neck and dropped shoulders, not by rotating the bind pose.
- Origin: ground centre between the feet, front -Z (+Y up; Blender front +Y). Root node `HollowSwarm_Root`. Table positions are model-space bind-pose rest metres (arms hanging slightly forward, head down, knees soft).
- **Mesh nodes (4 draws):** `HollowSwarm_Body` (includes the vest), `HollowSwarm_Gear_Belt`, `HollowSwarm_Gear_Lanyard`, `HollowSwarm_ink`; the old `Gear_Vest` mesh is folded into `HollowSwarm_Body`.
- **Rig (exact, same as the existing file):** skin `HollowSwarm_Armature`, 19 bones — `hips, spine, chest, neck, head, shoulder.L, shoulder.R, upper_arm.L, upper_arm.R, lower_arm.L, lower_arm.R, hand.L, hand.R, upper_leg.L, upper_leg.R, lower_leg.L, lower_leg.R, foot.L, foot.R`. L = character's left = -X? **Convention: `.L` = -X (viewer-facing left of the model, matches `_L` = -X audit rule); `.R` = +X.** No twist/helper bones beyond the 19 (weights may only target these). Forward kinematics only; no IK/constraint export.
- **Clips (exact 17 names, must all exist with the same names as the existing file):** `Idle, Walk, SkatePush, SkateCruise, Ollie, Brake, Fall, BikePedal, Sit, CarDrive, SkateGlide, SkateOllie, Bail, IdleLook, EmoteWave, Point, Victory`. (The 12 names required by `MODEL_PACK.riderClips` are a subset; `SkateCruise`/`Ollie`/`Fall` are the legacy aliases present in the existing file — keep all 17.) Sheet mapping: `Idle` = sheet 01 Idle (subtle breathing, head sway, slow blink, weight shift; ~3 s loop, 30 fps); `Walk` = sheet 02 Shamble (0.6 m/s, dragging step, foot scuff, loose arm sway, head down; loop); **attack grab = `Point` slot** (sheet 03 Lunge: short reach + lean, no jump, 1.8 m range, grab and hold 1.2 s, quiet exhale, then slump back to idle in 0.8 s; one-shot). Fill the other 14 slots with short low-key reuse clips derived from Idle/Shamble (they are only required to exist by name; no skate/bike/car motion). All clips loop-clean except `Point`.
- Bind pose: relaxed hunched stand (arms hanging slightly forward, head down, knees soft) matching the sheet Idle so the static spawn in `web/game.js` (`makeHollow` clones the mesh, no mixer) reads correctly with no animation. Existing nodes: `HollowSwarm_Root` → `HollowSwarm_Armature` (skin) → `HollowSwarm_Body`, `HollowSwarm_Gear_Vest`, `HollowSwarm_Gear_Belt`, `HollowSwarm_Gear_Lanyard`, `HollowSwarm_ink` (all skinned).

## Parts (painted meshes `HollowSwarm_Body`, `HollowSwarm_Gear_Belt`, `HollowSwarm_Gear_Lanyard`, one atlas `mat_hollow-swarm`, 1024 px; hull rule in Ink)

### HollowSwarm_Body

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Bone weight | Colour | Tris | Hull |
|---|---|---|---|---|---|---|---|
| Head | sphere-ish low-poly, 2 loops | 0.19 × 0.24 × 0.21 | 0, 1.74, -0.08 | head | #C8C4B0, eye sockets #6E6658 paint | 320 | hull |
| Hair | 6 low-poly caps | 0.2 × 0.12 × 0.21 | 0, 1.89, -0.05 | head | #6E6658 | 140 | hull |
| Neck | cylinder Ø 0.11 × 0.10 | 0.11 × 0.1 × 0.11 | 0, 1.61, -0.03 | neck, head 0.5 | #BEB9A3 | 56 | hull |
| Shirt_Torso | box-ish, tattered hem | 0.42 × 0.5 × 0.25 | 0, 1.35, -0.02 | spine 0.4, chest 0.6 | #8A9A7B with #A65A3A plaid lines paint | 420 | hull |
| Shirt_Tatter_Hem | jagged hem band | 0.44 × 0.06 × 0.26 | 0, 1.1, -0.02 | spine | #8A9A7B | 32 | hull |
| Vest_Body | box shell over torso, no back gap | 0.46 × 0.46 × 0.29 | 0, 1.36, -0.015 | spine 0.4, chest 0.6 | #4A463E | 260 | hull |
| Vest_Lapel_L | box, lapel | 0.09 × 0.3 × 0.032 | -0.11, 1.42, -0.176 | chest | #3B3F3D | 32 | hull |
| Vest_Lapel_R | box, lapel | 0.09 × 0.3 × 0.032 | 0.11, 1.42, -0.176 | chest | #3B3F3D | 32 | hull |
| UpperArm_L | tapered box, hanging forward | 0.1 × 0.32 × 0.11 | -0.3, 1.44, -0.02 | upper_arm.L | #8A9A7B plaid | 110 | hull |
| UpperArm_R | tapered box, hanging forward | 0.1 × 0.32 × 0.11 | 0.3, 1.44, -0.02 | upper_arm.R | #8A9A7B plaid | 110 | hull |
| ForeArm_L | tapered box, rolled cuff | 0.085 × 0.3 × 0.09 | -0.3, 1.12, -0.06 | lower_arm.L | sleeve #8A9A7B, forearm skin #C8C4B0 | 110 | hull |
| ForeArm_R | tapered box, rolled cuff | 0.085 × 0.3 × 0.09 | 0.3, 1.12, -0.06 | lower_arm.R | sleeve #8A9A7B, forearm skin #C8C4B0 | 110 | hull |
| Hand_L | box + finger block | 0.085 × 0.17 × 0.05 | -0.3, 0.94, -0.09 | hand.L | #C8C4B0, nails #6E6658 paint | 120 | hull |
| Hand_R | box + finger block | 0.085 × 0.17 × 0.05 | 0.3, 0.94, -0.09 | hand.R | #C8C4B0, nails #6E6658 paint | 120 | hull |
| Trousers_Waist | box | 0.38 × 0.18 × 0.24 | 0, 1.02, 0 | hips | #5C5A54 with #5C4A3A soil paint | 180 | hull |
| Thigh_L | tapered box, torn knee hole | 0.15 × 0.44 × 0.16 | -0.105, 0.76, 0 | upper_leg.L | #5C5A54, knee skin patch #C8C4B0 paint | 150 | hull |
| Thigh_R | tapered box, torn knee hole | 0.15 × 0.44 × 0.16 | 0.105, 0.76, 0 | upper_leg.R | #5C5A54, knee skin patch #C8C4B0 paint | 150 | hull |
| Shin_L | tapered box, ragged hem | 0.12 × 0.4 × 0.13 | -0.105, 0.34, 0 | lower_leg.L | #5C5A54, soil #5C4A3A | 150 | hull |
| Shin_R | tapered box, ragged hem | 0.12 × 0.4 × 0.13 | 0.105, 0.34, 0 | lower_leg.R | #5C5A54, soil #5C4A3A | 150 | hull |
| Boot_L | box + toe box, loose laces | 0.12 × 0.16 × 0.28 | -0.105, 0.08, -0.06 | foot.L | #5C4A3A, sole #3B3F3D | 170 | hull |
| Boot_R | box + toe box, loose laces | 0.12 × 0.16 × 0.28 | 0.105, 0.08, -0.06 | foot.R | #5C4A3A, sole #3B3F3D | 170 | hull |

### HollowSwarm_Gear_Belt

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Bone weight | Colour | Tris | Hull |
|---|---|---|---|---|---|---|---|
| Belt | box ring | 0.4 × 0.06 × 0.26 | 0, 1.02, 0 | hips | #3B3F3D | 48 | hull |
| Buckle | box | 0.07 × 0.08 × 0.03 | 0, 1.02, -0.14 | hips | #6E3320 | 24 | hull |
| Key_Ring | box | 0.03 × 0.06 × 0.03 | 0.14, 0.965, -0.125 | hips | #56606A | 28 | hull |

### HollowSwarm_Gear_Lanyard

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Bone weight | Colour | Tris | Hull |
|---|---|---|---|---|---|---|---|
| Lanyard_Cord_L | thin box | 0.03 × 0.34 × 0.03 | -0.07, 1.42, -0.195 | chest | #A65A3A | 36 | hull |
| Lanyard_Cord_R | thin box | 0.03 × 0.34 × 0.03 | 0.07, 1.42, -0.195 | chest | #A65A3A | 36 | hull |
| ID_Card | box | 0.07 × 0.1 × 0.03 | 0, 1.22, -0.2 | chest | #E8E0CC with blank #8A9A7B stripe paint | 32 | hull |

## Ink (all hulled parts, class thickness 0.012 m)

- **Ink mesh:** `HollowSwarm_ink`
- Solidify 0.012 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Class ink thickness from `models/STYLE_BLENDER.md` (rider = 0.012 m).
- **Hull manifest:** 27 hull, 0 detail parts (27 rows). Hull: Head, Hair, Neck, Shirt_Torso, Shirt_Tatter_Hem, Vest_Body, Vest_Lapel_L, Vest_Lapel_R, UpperArm_L, UpperArm_R, ForeArm_L, ForeArm_R, Hand_L, Hand_R, Trousers_Waist, Thigh_L, Thigh_R, Shin_L, Shin_R, Boot_L, Boot_R, Belt, Buckle, Key_Ring, Lanyard_Cord_L, Lanyard_Cord_R, ID_Card. Detail: none.
- Hull rule: every `hull` row has min dimension ≥ 0.028 m (2 × 0.012 m ink + 0.004 m painted core). `detail` rows are only sub-threshold small parts (max dimension ≤ 0.20 m) left as painted detail on their carrier.
- Ink material `ink`: base #2A1C14, roughness 0.95, metallic 0, specular 0.10, emission 0, alpha 1. Vertex colour `Col` (Byte Color, Face Corner): light (1.00, 1.00, 1.00) for d ≥ 0.20, mid (0.80, 0.75, 0.68) for -0.25 ≤ d < 0.20, dark (0.56, 0.46, 0.38) for d < -0.25, d = dot(face normal, normalize(0.4, 0.5, 0.75)).
- Painted material `mat_hollow-swarm`: one 1024 px sRGB atlas, roughness 0.95, metallic 0, specular 0.10, no other maps.

## Collision and use

- Collision box: x -0.35..0.35, y 0.00..1.95, z -0.215..0.13 m — matches Bounds and part-table AABB.
- Game collision: Hollow capsule from the controller (not the mesh); height 1.95 m in the hunch; feet at y 0, forward -Z. The static spawn clones the mesh with no mixer, so the bind pose must already read as the hunched idle.
- Player use: enemy/ambient infected (`hollow-swarm`); walks/attacks via the existing 17 clips; vest, belt and lanyard are one-atlas paint (2 materials total).

## Sheet traps

- **Height:** sheet "SCALE: 1.72m (hunched 1.58m)" and the scale panel "Infected (hunched) 1.58m vs Average Townsfolk 1.80m" contradict the game contract 1.95 m. Use 1.95 m.
- **Typo:** sheet says "Vest – drk dark – charcoal-brown" — read as dark charcoal-brown #4A463E / #3B3F3D, not two colours.
- "Townsfolk, not military / creature", "no gore / extra limbs — read as hollow, not monster": no blood decals, no extra limbs, no glowing eyes.
- Skin "pale grey-green" is #C8C4B0 (infected pale) with #8A9A7B mottling paint; not a separate material.
- Sheet "INK-AND-PAINT" label boxes, silhouette panel, ruler, title block are sheet chrome, not mesh text; the ID card has no readable name.
- Do not copy the existing GLB's gear nodes (`Gear_Satchel`, `Gear_Watch` from the old brief); this sheet's gear is vest, belt, lanyard.
- Variant B/C Hollows (`roger-hollow-variants-ref-sheet.webp`) are not in this wave.
- Forearm bottom is y 0.97 and hand top is y 1.025 (overlap, not the old 0.025 m gap); shirt torso bottom y 1.10 overlaps waist top y 1.11 via the tatter hem (no 0.06 m torso-waist gap).
- Vest is folded into `HollowSwarm_Body` (no separate `Gear_Vest` node): Body + 2 gear + ink = 4 draws, matching the existing file. Every part is ≥ 0.028 m in every dimension, so all rows are hulled (Detail: none).
- Forearm bottom is y 0.97 and hand top is y 1.025 (overlap, not the old 0.025 m gap); shirt torso bottom y 1.10 overlaps waist top y 1.11 via the tatter hem (no 0.06 m torso-waist gap).
- Vest is folded into `HollowSwarm_Body` (no separate `Gear_Vest` node): Body + 2 gear + ink = 4 draws, matching the existing file. Every part is ≥ 0.028 m in every dimension, so all rows are hulled (Detail: none).
- Forearm bottom is y 0.97 and hand top is y 1.025 (overlap, not the old 0.025 m gap); shirt torso bottom y 1.10 overlaps waist top y 1.11 via the tatter hem (no 0.06 m torso-waist gap).
- Vest is folded into `HollowSwarm_Body` (no separate `Gear_Vest` node): Body + 2 gear + ink = 4 draws, matching the existing file. Every part is ≥ 0.028 m in every dimension, so all rows are hulled (Detail: none).
- Forearm bottom is y 0.97 and hand top is y 1.025 (overlap, not the old 0.025 m gap); shirt torso bottom y 1.10 overlaps waist top y 1.11 via the tatter hem (no 0.06 m torso-waist gap).
- Vest is folded into `HollowSwarm_Body` (no separate `Gear_Vest` node): Body + 2 gear + ink = 4 draws, matching the existing file. Every part is ≥ 0.028 m in every dimension, so all rows are hulled (Detail: none).

## Done when

- [ ] Bounds: x -0.35..0.35, y 0.00..1.95, z -0.215..0.13 m
- [ ] Collision box matches Bounds: x -0.35..0.35, y 0.00..1.95, z -0.215..0.13 m
- [ ] Budget: paint tris 3296 / cap 6000; ink tris 3296; total 6592 / cap 12000; draws 4 / max 5; materials 2 / max 2; atlas 1024 px; GLB < 1400 KB
- [ ] Hull manifest: 27 hull, 0 detail parts (see Ink)
- [ ] Nodes: `HollowSwarm_Root`, `HollowSwarm_Armature` (skin, 19 bones), `HollowSwarm_Body`, `HollowSwarm_Gear_Belt`, `HollowSwarm_Gear_Lanyard`, `HollowSwarm_ink`; old `Gear_Vest` removed (vest geometry lives in Body).
- [ ] 16 clips exist with the exact names above; height 1.95 m to hair top, width 0.70 m, feet at y 0, front -Z.
- [ ] GLB plain, embedded texture, no Draco/meshopt; `models/_lib/audit_model.py` passes (`rider` class; waiver in header for the existing 4-draw gear layout); game loads `new:hollow-swarm` with no missing-bone/clip warning.
