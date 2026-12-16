# prop-sandbag-stack

- **Ref:** `night_raid_sheet.webp` 10 — Props set dressing (sandbag stack, and sections 01/02/07). **Id:** `prop-sandbag-stack` — **new prop id, not in `web/model_pack.js` yet**. **File:** `models/prop-sandbag-stack/prop-sandbag-stack.glb`.
- **One line:** Low cream-tan sandbag wall: 3 courses of stacked filled bags on the ground.

## Size, grid, origin

- W × D × H: 1.20 × 0.60 × 0.48 m. Bags ≈ 0.52 × 0.16 × 0.30 m each, 2 per course, 3 courses, slight stagger.
- No build-grid footprint (scene prop; 0.60 m deep, fits one 2 m tile if placed on the yard grid).
- Origin: ground centre, front -Z (+Y up; Blender front +Y). Root node `PropSandbagStack_Root`.

## Parts (painted mesh `PropSandbagStack_Paint`, atlas `mat_prop-sandbag-stack`)

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris |
|---|---|---|---|---|---|
| Bag_1_1 | box, soft chamfer | 0.56 × 0.16 × 0.30 | -0.30, 0.08, 0 | #B59E78 | 12 |
| Bag_1_2 | box, soft chamfer | 0.56 × 0.16 × 0.30 | 0.30, 0.08, 0 | #A58E68 | 12 |
| Bag_2_1 | box, soft chamfer | 0.56 × 0.16 × 0.30 | -0.24, 0.24, 0.02 | #A58E68 | 12 |
| Bag_2_2 | box, soft chamfer | 0.56 × 0.16 × 0.30 | 0.34, 0.24, -0.02 | #B59E78 | 12 |
| Bag_3_1 | box, soft chamfer | 0.56 × 0.16 × 0.30 | -0.28, 0.40, -0.01 | #B59E78 | 12 |
| Bag_3_2 | box, soft chamfer | 0.56 × 0.16 × 0.30 | 0.30, 0.40, 0.01 | #A58E68 | 12 |
| Bag_Tie_L/R | box ×2 | 0.04 × 0.05 × 0.05 | ±0.60, 0.40, 0 | #8C7A64 | 24 |
| Seam_And_Dirt | paint only | — | bag sides | #8C7A64 / #5C4A3A | 0 |

**Budget:** atlas ≤ 1024 px (512 px fine). Paint tris ≤ 100 (ceiling 6,000). Ink tris ≤ paint. Total ≤ 200 (ceiling 20,000; `prop` cap 8,000). Draws: 2 (ceiling 3). GLB < 1.5 MB (aim < 1 MB).

## Ink (all parts)

- One shell `PropSandbagStack_ink`: duplicate of painted mesh, Solidify 0.012 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Material `ink`: #2A1C14, roughness 0.95, metallic 0, specular 0.10, emission 0, alpha 1.
- Vertex colour `Col` (Byte Color, Face Corner): light (1.00, 1.00, 1.00) d ≥ 0.20; mid (0.80, 0.75, 0.68) -0.25 ≤ d < 0.20; dark (0.56, 0.46, 0.38) d < -0.25; d = dot(face normal, normalize(0.4, 0.5, 0.75)).
- Painted material `mat_prop-sandbag-stack`: one sRGB atlas, roughness 0.95, metallic 0, specular 0.10, no other maps.
- Hand rule: all 6 bags exceed 0.20 m and are hulled; ties stay paint only. Coverage ≤ 0.085 m. Overrides `STYLE_BLENDER.md` thickness table.

## Collision and use

- Collision: one box matching the visible mesh: 1.20 × 0.60 × 0.48 m centred on the origin. No invisible larger box.
- Player use: yard cover/scatter dressing behind the gate and near the road; blocks movement, optional low cover for raid line-of-sight (code lane).

## Sheet traps

- Section 10 is a visual set-dressing panel with no dimensions or turntable: dimensions are this spec's values, not from the picture.
- Palette from section 08 (cream house #E8DFC8, weathered wood #8C7A64, rust #B15E3A, wet asphalt #3A4448); bags are canvas cream/tan variants, no bright accents.
- No readable text; seams, folds and dirt are paint only.
- Sandbag stack is *not* a buildable piece; `base-barricade` is the buildable tiered wall (different file).

## Done when

- [ ] Bounds x ±0.60, z ±0.30, y 0.00–0.48; root `PropSandbagStack_Root`.
- [ ] Paint tris ≤ 100; ink ≤ paint; 2 draws; atlas ≤ 1024; one paint material + `ink`; GLB plain < 1.5 MB; `audit_model.py` `prop` passes.
- [ ] `PropSandbagStack_ink` 0.012 m, flipped, rim off, material checks pass; all bags hulled; coverage ≤ 0.085 m.
- [ ] Collision box equals visible bounds; no readable text.
