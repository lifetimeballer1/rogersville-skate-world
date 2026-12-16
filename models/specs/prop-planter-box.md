# prop-planter-box

- **Ref:** `night_raid_sheet.webp` 10 — Props set dressing (stone box / planter with shrub). **Id:** `prop-planter-box` — **new prop id, not in `web/model_pack.js` yet**. **File:** `models/prop-planter-box/prop-planter-box.glb`.
- **One line:** Low weathered timber/stone planter box with dry soil and a low overgrown shrub.

## Size, grid, origin

- W × D × H: 0.90 × 0.60 × 0.62 m. Planter box 0.90 × 0.60 × 0.44 m; shrub tips at y 0.62 m.
- No build-grid footprint (scene prop; fits inside one 2 m tile if placed on the yard grid).
- Origin: ground centre, front -Z (+Y up; Blender front +Y). Root node `PropPlanterBox_Root`.

## Parts (painted mesh `PropPlanterBox_Paint`, atlas `mat_prop-planter-box`)

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris |
|---|---|---|---|---|---|
| Box_Front | box | 0.90 × 0.40 × 0.08 | 0, 0.20, -0.26 | #8C7A64 | 12 |
| Box_Back | box | 0.90 × 0.40 × 0.08 | 0, 0.20, 0.26 | #8C7A64 | 12 |
| Box_L | box | 0.08 × 0.40 × 0.44 | -0.41, 0.20, 0 | #6B4630 | 12 |
| Box_R | box | 0.08 × 0.40 × 0.44 | 0.41, 0.20, 0 | #6B4630 | 12 |
| Corner_FL/FR/BL/BR | box ×4 | 0.10 × 0.44 × 0.10 | ±0.40, 0.22, ±0.25 | #56606A (stone) | 48 |
| Soil | box | 0.74 × 0.04 × 0.44 | 0, 0.40, 0 | #5C4A3A | 12 |
| Shrub_1 | cone Ø 0.40 × 0.22 | 0.40 × 0.22 × 0.40 | -0.14, 0.53, 0 | #5A7830 | 16 |
| Shrub_2 | cone Ø 0.34 × 0.26 | 0.34 × 0.26 × 0.34 | 0.16, 0.55, 0.04 | #6E7048 | 16 |
| Dry_Stem_1..3 | box ×3 | 0.02 × 0.20 × 0.02 | ±0.28, 0.50, ±0.10 | #8C7A64 | 36 |
| Moss_And_Stain | paint only | — | box faces | #5A7830 / #A6512A | 0 |

**Budget:** atlas ≤ 1024 px (512 px fine). Paint tris ≤ 170 (ceiling 6,000). Ink tris ≤ paint. Total ≤ 340 (ceiling 20,000; `prop` cap 8,000). Draws: 2 (ceiling 3). GLB < 1.5 MB (aim < 1 MB).

## Ink (all parts)

- One shell `PropPlanterBox_ink`: duplicate of painted mesh, Solidify 0.012 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Material `ink`: #2A1C14, roughness 0.95, metallic 0, specular 0.10, emission 0, alpha 1.
- Vertex colour `Col` (Byte Color, Face Corner): light (1.00, 1.00, 1.00) d ≥ 0.20; mid (0.80, 0.75, 0.68) -0.25 ≤ d < 0.20; dark (0.56, 0.46, 0.38) d < -0.25; d = dot(face normal, normalize(0.4, 0.5, 0.75)).
- Painted material `mat_prop-planter-box`: one sRGB atlas, roughness 0.95, metallic 0, specular 0.10, no other maps.
- Hand rule: box walls and corner posts exceed 0.20 m and are hulled; shrubs, soil and dry stems ≤ 0.20 m stay paint only. Coverage ≤ 0.085 m. Overrides `STYLE_BLENDER.md` thickness table.

## Collision and use

- Collision: one box matching the visible mesh: 0.90 × 0.60 × 0.62 m centred on the origin. No invisible larger box.
- Player use: yard/porch dressing and low solid obstacle. Not the buildable `base-garden-plot` (different file, 2 × 2 m).

## Sheet traps

- Section 10 gives no dimensions: 0.90 × 0.60 × 0.62 m is this spec's value.
- Section 08 has no stone swatch; the "cream stucco" and "weed/overgrowth" reference swatches are the closest paint references (stone corners #56606A, shrub greens #5A7830 / #6E7048).
- No readable text; overgrowth is paint and the listed low-poly cones only — no grass blades or extra foliage outside the 0.90 × 0.60 m rect.

## Done when

- [ ] Bounds x ±0.45, z ±0.30, y 0.00–0.62; root `PropPlanterBox_Root`.
- [ ] Paint tris ≤ 170; ink ≤ paint; 2 draws; atlas ≤ 1024; one paint material + `ink`; GLB plain < 1.5 MB; `audit_model.py` `prop` passes.
- [ ] `PropPlanterBox_ink` 0.012 m, flipped, rim off, material checks pass; coverage ≤ 0.085 m.
- [ ] Collision box equals visible bounds; no readable text.
