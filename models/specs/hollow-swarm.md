# hollow-swarm

- **Ref:** `hollow_sheet.webp` (INFECTED ENEMY — Quiet Infected Townsfolk, Wanderer Variant A — Male Late 50s, REF ENEMY_QIT_01). **Id:** `hollow-swarm` (`MODEL_IDS.hollow`, item model `hollow-swarm`). Replacement for the existing `models/hollow-swarm/hollow-swarm.glb` (same id, nodes, skin and clip names).
- **One line:** Quiet infected townsman: hunched, head-down male in late 50s, torn sage/rust plaid shirt, dark canvas vest, stained work pants, worn boots, lanyard and belt.

## Size, rig, origin

- Height: **1.95 m at the top of the head in the bind/idle hunch** (game contract; existing GLB 1.946 m). Upright the rig would be ~2.15 m — never show it fully upright. Width 0.70 m, depth 0.45 m. (Sheet "1.72 m (hunched 1.58 m)" and "Average Townsfolk 1.80 m" are traps; do not use them.)
- Origin: ground centre between the feet, front -Z (+Y up; Blender front +Y). Root node `HollowSwarm_Root`.
- **Rig (exact, same as the existing file):** skin `HollowSwarm_Armature`, 19 bones — `hips, spine, chest, neck, head, shoulder.L, shoulder.R, upper_arm.L, upper_arm.R, lower_arm.L, lower_arm.R, hand.L, hand.R, upper_leg.L, upper_leg.R, lower_leg.L, lower_leg.R, foot.L, foot.R`. L = character's left = -X? **Convention: `.L` = -X (viewer-facing left of the model, matches `_L` = -X audit rule); `.R` = +X.** No twist/helper bones beyond the 19 (weights may only target these). Forward kinematics only; no IK/constraint export.
- **Clips (exact 17 names, must all exist with the same names as the existing file):** `Idle, Walk, SkatePush, SkateCruise, Ollie, Brake, Fall, BikePedal, Sit, CarDrive, SkateGlide, SkateOllie, Bail, IdleLook, EmoteWave, Point, Victory`. (The 12 names required by `MODEL_PACK.riderClips` are a subset; `SkateCruise`/`Ollie`/`Fall` are the legacy aliases present in the existing file — keep all 17.) Sheet mapping: `Idle` = sheet 01 Idle (subtle breathing, head sway, slow blink, weight shift; ~3 s loop, 30 fps); `Walk` = sheet 02 Shamble (0.6 m/s, dragging step, foot scuff, loose arm sway, head down; loop); **attack grab = `Point` slot** (sheet 03 Lunge: short reach + lean, no jump, 1.8 m range, grab and hold 1.2 s, quiet exhale, then slump back to idle in 0.8 s; one-shot). Fill the other 14 slots with short low-key reuse clips derived from Idle/Shamble (they are only required to exist by name; no skate/bike/car motion). All clips loop-clean except `Point`.
- Bind pose: relaxed hunched stand (arms hanging slightly forward, head down, knees soft) matching the sheet Idle so the static spawn in `web/game.js` (`makeHollow` clones the mesh, no mixer) reads correctly with no animation. Existing nodes: `HollowSwarm_Root` → `HollowSwarm_Armature` (skin) → `HollowSwarm_Body`, `HollowSwarm_Gear_Vest`, `HollowSwarm_Gear_Belt`, `HollowSwarm_Gear_Lanyard`, `HollowSwarm_ink` (all skinned).

## Parts (painted meshes, one atlas `mat_hollow-swarm`, 1024 px; all skinned to the 19 bones)

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Bone weight | Colour | Tris |
|---|---|---|---|---|---|---|
| **HollowSwarm_Body** | | | | | | |
| Head (skull + jaw) | sphere-ish low-poly, 2 loops | 0.19 × 0.24 × 0.21 | 0, 1.80, -0.06 | head | #C8C4B0, eye sockets #6E6658 paint | 320 |
| Hair (thin, stringy) | 6 low-poly caps | 0.20 × 0.12 × 0.21 | 0, 1.90, -0.02 | head | #6E6658 | 120 |
| Neck | cylinder Ø 0.11 × 0.10 | 0.11 × 0.10 × 0.11 | 0, 1.67, -0.03 | neck, head 0.5 | #BEB9A3 | 48 |
| Shirt_Torso | box-ish, tattered hem | 0.42 × 0.50 × 0.25 | 0, 1.36, 0 | spine 0.4, chest 0.6 | #8A9A7B with #A65A3A plaid lines paint | 420 |
| Shirt_Tatter_Hem | 5 triangles | 12 tris | along y 1.12 | spine | #8A9A7B | 12 |
| UpperArm_L/R | tapered box | 0.10 × 0.34 × 0.11 each | ±0.27, 1.40, 0 | upper_arm.L/R | #8A9A7B plaid | 96 |
| ForeArm_L/R (rolled cuff) | tapered box | 0.085 × 0.30 × 0.09 each | ±0.275, 1.08, -0.04 | lower_arm.L/R | sleeve #8A9A7B, forearm skin #C8C4B0 | 96 |
| Hand_L/R | box + finger block | 0.08 × 0.17 × 0.045 each | ±0.275, 0.82, -0.08 | hand.L/R | #C8C4B0, nails #6E6658 paint | 120 |
| Trousers_Waist | box | 0.38 × 0.18 × 0.24 | 0, 0.96, 0 | hips | #5C5A54 with #5C4A3A soil paint | 160 |
| Thigh_L/R | tapered box, torn knee hole | 0.15 × 0.44 × 0.16 each | ±0.105, 0.70, 0 | upper_leg.L/R | #5C5A54, knee skin patch #C8C4B0 paint | 140 |
| Shin_L/R | tapered box, ragged hem | 0.12 × 0.40 × 0.13 each | ±0.105, 0.28, 0 | lower_leg.L/R | #5C5A54, soil #5C4A3A | 140 |
| Boot_L/R | box + toe box, loose laces | 0.12 × 0.16 × 0.27 each | ±0.105, 0.08, -0.04 | foot.L/R | #5C4A3A, sole #3B3F3D | 160 |
| Vein_And_Mottle | paint only | — | forearms, hands, face | — | #8A9A7B / #5C6B58 | 0 |
| **HollowSwarm_Gear_Vest** | | | | | | |
| Vest_Body | box shell over torso (no back panel gap) | 0.46 × 0.46 × 0.29 | 0, 1.36, 0.005 | spine 0.4, chest 0.6 | #4A463E | 220 |
| Vest_Lapel_L/R | box ×2 | 0.09 × 0.30 × 0.03 | ±0.11, 1.44, -0.15 | chest | #3B3F3D | 24 |
| Vest_Tear_Bottom | paint only + 3 jagged tris | — | hem y 1.12–1.20 | spine | #3B3F3D | 12 |
| **HollowSwarm_Gear_Belt** | | | | | | |
| Belt | box ring | 0.40 × 0.06 × 0.26 | 0, 1.02, 0 | hips | #3B3F3D | 48 |
| Buckle | box | 0.07 × 0.08 × 0.03 | 0, 1.02, -0.135 | hips | #6E3320 | 12 |
| Key_Ring | box | 0.02 × 0.06 × 0.02 | 0.14, 0.97, -0.12 | hips | #56606A | 12 |
| **HollowSwarm_Gear_Lanyard** | | | | | | |
| Lanyard_Cord | 2 thin boxes | 0.02 × 0.34 × 0.02 | ±0.07, 1.44, -0.15, rot Z ±14° | chest | #A65A3A | 24 |
| ID_Card | box | 0.07 × 0.10 × 0.01 | 0, 1.25, -0.17 | chest | #E8E0CC with blank #8A9A7B stripe paint | 12 |

**Budget:** one 1024 px atlas (1 atlas, `mat_hollow-swarm`). Paint tris: budget ≤ 2,500, ceiling 6,000. Ink tris ≤ paint. Total ≤ 5,000 (ceilings 20,000; `audit_model.py` rider/enemy cap 12,000). Draws: 2 per mesh node (5 paint meshes + ink = 6; ≤ 6). GLB < 1.5 MB.

## Ink (all parts)

- One shell `HollowSwarm_ink`: duplicate of all painted meshes **without** `HollowSwarm_Gear_Lanyard` and `HollowSwarm_Gear_Belt` buckles/ID card (keep vest and belt in), joined into one mesh, skinned with the same weights, Solidify 0.012 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Material `ink`: #2A1C14, roughness 0.95, metallic 0, specular 0.10, emission 0, alpha 1.
- Vertex colour `Col` (Byte Color, Face Corner): light (1.00, 1.00, 1.00) d ≥ 0.20; mid (0.80, 0.75, 0.68) -0.25 ≤ d < 0.20; dark (0.56, 0.46, 0.38) d < -0.25; d = dot(face normal, normalize(0.4, 0.5, 0.75)).
- Painted material `mat_hollow-swarm`: one 1024 px sRGB atlas, roughness 0.95, metallic 0, specular 0.10, no other maps.
- Hand rule: every body/limb/vest part over 0.20 m longest side is hulled; only parts ≤ 0.20 m (ID card, key ring, small buckles) may stay paint only. Coverage ≤ 0.085 m. Overrides `STYLE_BLENDER.md` thickness table.

## Collision and use

- Game collision: capsule from `web/game.js`/enemy stats (radius ≈ 0.30 m, height 1.95 m), not from the mesh; the mesh fits inside it (shoulder width 0.70 m = capsule width at the arms; no invisible larger box). Feet at y 0 on ground plane.
- Player use: common enemy in the Hollow swarm (`makeHollow` clones the model as a static mesh per spawn, no mixer, holder rotation PI so front faces its walk direction). Attack: lunge grab — reach 1.8 m, grab hold 1.2 s, no roar/scream; recovery 0.8 s back to idle. Head never fully upright, hands low in idle.

## Sheet traps

- **Height:** sheet "SCALE: 1.72m (hunched 1.58m)" and the scale panel "Infected (hunched) 1.58m vs Average Townsfolk 1.80m" contradict the game contract 1.95 m. Use 1.95 m.
- **Typo:** sheet says "Vest – drk dark – charcoal-brown" — read as dark charcoal-brown #4A463E / #3B3F3D, not two colours.
- "Townsfolk, not military / creature", "no gore / extra limbs — read as hollow, not monster": no blood decals, no extra limbs, no glowing eyes.
- Skin "pale grey-green" is #C8C4B0 (infected pale) with #8A9A7B mottling paint; not a separate material.
- Sheet "INK-AND-PAINT" label boxes, silhouette panel, ruler, title block are sheet chrome, not mesh text; the ID card has no readable name.
- Do not copy the existing GLB's gear nodes (`Gear_Satchel`, `Gear_Watch` from the old brief); this sheet's gear is vest, belt, lanyard.
- Variant B/C Hollows (`roger-hollow-variants-ref-sheet.webp`) are not in this wave.

## Done when

- [ ] Nodes exactly: `HollowSwarm_Root`, `HollowSwarm_Armature` (skin, 19 bones, names listed), `HollowSwarm_Body`, `HollowSwarm_Gear_Vest`, `HollowSwarm_Gear_Belt`, `HollowSwarm_Gear_Lanyard`, `HollowSwarm_ink`; no other meshes.
- [ ] Bind pose hunched, top of head y = 1.94–1.95 m, feet at y 0, bounds x ±0.35, z −0.30…+0.25; front -Z.
- [ ] 17 clips exist with the exact names; `Idle` is the sheet Idle loop; `Walk` is the 0.6 m/s shamble loop; `Point` is the lunge-grab one-shot; all skinned only to the 19 bones.
- [ ] Paint tris ≤ 2,500; ink ≤ paint; total ≤ 5,000; draws ≤ 6; atlas ≤ 1024; one `mat_hollow-swarm` + `ink`.
- [ ] `HollowSwarm_ink` 0.012 m, flipped, rim off, material checks pass; parts > 0.20 m hulled; coverage ≤ 0.085 m.
- [ ] Plain GLB, no Draco/meshopt, < 1.5 MB; `audit_model.py` passes; game loads `new:hollow-swarm` with no missing-bone/clip warning.
