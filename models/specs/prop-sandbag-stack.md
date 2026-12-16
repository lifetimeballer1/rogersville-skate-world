# prop-sandbag-stack

- **Ref:** `night_raid_sheet.webp` 10 — Props set dressing (sandbag stack, and sections 01/02/07). **Id:** `prop-sandbag-stack` — **new prop id, not in `web/model_pack.js` yet**. **File:** `models/prop-sandbag-stack/prop-sandbag-stack.glb`.
- **One line:** Low cream-tan sandbag wall: 3 courses of stacked filled bags on the ground.
- **Class:** prop
- **Ink thickness:** 0.008 m
- **Size (W × D × H):** 1.20 × 0.61 × 0.48 m
- **Bounds (x, y, z):** x -0.60..0.60, y 0.00..0.48, z -0.305..0.305 m
- **Collision box:** x -0.60..0.60, y 0.00..0.48, z -0.305..0.305 m

## Size, grid, origin

- W × D × H: 1.20 × 0.61 × 0.48 m (header = part-table bounds = collision box = Done-when bounds).
- No grid footprint (yard/road prop).
- Origin: ground centre, front -Z (+Y up; Blender front +Y). Root node `PropSandbagStack_Root`.
- Three courses × 2 bags wide × 2 bags deep: each bag 0.58 × 0.16 × 0.28 m; wall 1.20 m wide (ties reach x ±0.60), 0.60 m deep (ties reach z ±0.30), 0.48 m high; bags have real chamfered faces (72 tris each, not 12-tri boxes).

## Parts (painted meshes `PropSandbagStack_Paint`, one atlas `mat_prop-sandbag-stack`, 1024 px; hull rule in Ink)

### PropSandbagStack_Paint

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| Bag_1_1 | sandbag, soft chamfer | 0.58 × 0.16 × 0.28 | -0.3, 0.08, -0.145 | #B59E78 | 72 | hull |
| Bag_1_2 | sandbag, soft chamfer | 0.58 × 0.16 × 0.28 | 0.3, 0.08, -0.145 | #A58E68 | 72 | hull |
| Bag_1_3 | sandbag, soft chamfer | 0.58 × 0.16 × 0.28 | -0.3, 0.08, 0.145 | #A58E68 | 72 | hull |
| Bag_1_4 | sandbag, soft chamfer | 0.58 × 0.16 × 0.28 | 0.3, 0.08, 0.145 | #B59E78 | 72 | hull |
| Bag_2_1 | sandbag, soft chamfer | 0.58 × 0.16 × 0.28 | -0.3, 0.24, -0.145 | #A58E68 | 72 | hull |
| Bag_2_2 | sandbag, soft chamfer | 0.58 × 0.16 × 0.28 | 0.3, 0.24, -0.145 | #B59E78 | 72 | hull |
| Bag_2_3 | sandbag, soft chamfer | 0.58 × 0.16 × 0.28 | -0.3, 0.24, 0.145 | #B59E78 | 72 | hull |
| Bag_2_4 | sandbag, soft chamfer | 0.58 × 0.16 × 0.28 | 0.3, 0.24, 0.145 | #A58E68 | 72 | hull |
| Bag_3_1 | sandbag, soft chamfer | 0.58 × 0.16 × 0.28 | -0.3, 0.4, -0.145 | #B59E78 | 72 | hull |
| Bag_3_2 | sandbag, soft chamfer | 0.58 × 0.16 × 0.28 | 0.3, 0.4, -0.145 | #A58E68 | 72 | hull |
| Bag_3_3 | sandbag, soft chamfer | 0.58 × 0.16 × 0.28 | -0.3, 0.4, 0.145 | #A58E68 | 72 | hull |
| Bag_3_4 | sandbag, soft chamfer | 0.58 × 0.16 × 0.28 | 0.3, 0.4, 0.145 | #B59E78 | 72 | hull |
| Bag_Tie_L | bag tie knot | 0.04 × 0.05 × 0.05 | -0.58, 0.4, 0.28 | #8C7A64 | 36 | hull |
| Bag_Tie_R | bag tie knot | 0.04 × 0.05 × 0.05 | 0.58, 0.4, -0.28 | #8C7A64 | 36 | hull |

## Ink (all hulled parts, class thickness 0.008 m)

- **Ink mesh:** `PropSandbagStack_ink`
- Solidify 0.008 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Class ink thickness from `models/STYLE_BLENDER.md` (prop = 0.008 m).
- **Hull manifest:** 14 hull, 0 detail parts (14 rows). Hull: Bag_1_1, Bag_1_2, Bag_1_3, Bag_1_4, Bag_2_1, Bag_2_2, Bag_2_3, Bag_2_4, Bag_3_1, Bag_3_2, Bag_3_3, Bag_3_4, Bag_Tie_L, Bag_Tie_R. Detail: none.
- Hull rule: every `hull` row has min dimension ≥ 0.020 m (2 × 0.008 m ink + 0.004 m painted core). `detail` rows are only sub-threshold small parts (max dimension ≤ 0.20 m) left as painted detail on their carrier.
- Ink material `ink`: base #2A1C14, roughness 0.95, metallic 0, specular 0.10, emission 0, alpha 1. Vertex colour `Col` (Byte Color, Face Corner): light (1.00, 1.00, 1.00) for d ≥ 0.20, mid (0.80, 0.75, 0.68) for -0.25 ≤ d < 0.20, dark (0.56, 0.46, 0.38) for d < -0.25, d = dot(face normal, normalize(0.4, 0.5, 0.75)).
- Painted material `mat_prop-sandbag-stack`: one 1024 px sRGB atlas, roughness 0.95, metallic 0, specular 0.10, no other maps.

## Collision and use

- Collision box: x -0.60..0.60, y 0.00..0.48, z -0.305..0.305 m — matches Bounds and part-table AABB.
- Collision: one box matching the visible mesh: 1.20 × 0.60 × 0.48 m centred on the origin; solid cover.
- Player use: low cover prop; seams, folds and dirt are paint only; no readable text.

## Sheet traps

- Section 10 is a visual set-dressing panel with no dimensions or turntable: dimensions are this spec's values, not from the picture.
- Palette from section 08 (cream house #E8DFC8, weathered wood #8C7A64, rust #B15E3A, wet asphalt #3A4448); bags are canvas cream/tan variants, no bright accents.
- No readable text; seams, folds and dirt are paint only.
- Sandbag stack is *not* a buildable piece; `base-barricade` is the buildable tiered wall (different file).
- All bags stay inside x ±0.59 and z ±0.285; tie knots reach exactly x ±0.60 / z ±0.30; each bag mesh is a chamfered 72-tri block.
- All bags stay inside x ±0.59 and z ±0.285; tie knots reach exactly x ±0.60 / z ±0.30; each bag mesh is a chamfered 72-tri block.
- All bags stay inside x ±0.59 and z ±0.285; tie knots reach exactly x ±0.60 / z ±0.30; each bag mesh is a chamfered 72-tri block.
- All bags stay inside x ±0.59 and z ±0.285; tie knots reach exactly x ±0.60 / z ±0.30; each bag mesh is a chamfered 72-tri block.
- All bags stay inside x ±0.59 and z ±0.285; tie knots reach exactly x ±0.60 / z ±0.30; each bag mesh is a chamfered 72-tri block.
- All bags stay inside x ±0.59 and z ±0.285; tie knots reach exactly x ±0.60 / z ±0.30; each bag mesh is a chamfered 72-tri block.

## Done when

- [ ] Bounds: x -0.60..0.60, y 0.00..0.48, z -0.305..0.305 m
- [ ] Collision box matches Bounds: x -0.60..0.60, y 0.00..0.48, z -0.305..0.305 m
- [ ] Budget: paint tris 936 / cap 4000; ink tris 936; total 1872 / cap 8000; draws 2 / max 2; materials 2 / max 2; atlas 1024 px; GLB < 1024 KB
- [ ] Hull manifest: 14 hull, 0 detail parts (see Ink)
