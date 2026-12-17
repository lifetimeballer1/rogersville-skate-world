# prop-planter-box

- **Ref:** `night_raid_sheet.webp` 10 — Props set dressing (stone box / planter with shrub). **Id:** `prop-planter-box` — wired in base `web/model_pack.js` (`nightProps.planter_box`, preloaded by `web/game.js`); no game code places night props yet. **File:** `models/prop-planter-box/prop-planter-box.glb`.
- **One line:** Low weathered timber/stone planter box with dry soil and a low overgrown shrub.
- **Class:** prop
- **Ink thickness:** 0.008 m
- **Size (W × D × H):** 0.90 × 0.60 × 0.62 m
- **Bounds (x, y, z):** x -0.45..0.45, y 0.00..0.62, z -0.30..0.30 m
- **Collision box:** x -0.45..0.45, y 0.00..0.62, z -0.30..0.30 m

## Size, grid, origin

- W × D × H: 0.90 × 0.60 × 0.62 m (header = part-table bounds = collision box = Done-when bounds).
- No grid footprint (yard/road prop).
- Origin: ground centre, front -Z (+Y up; Blender front +Y). Root node `PropPlanterBox_Root`.
- 0.90 × 0.60 × 0.62 m: planter box 0.90 × 0.60 × 0.44 m with stone corners and top rim boards between the corners (boards and rim boards 0.70 m long), soil mound y 0.38..0.44 (top level with the rim tops), five shrub cones rooted at y 0.42 and three dry stems (y 0.40..0.62); highest shrub tip is y 0.62 m.

## Parts (painted meshes `PropPlanterBox_Paint`, one atlas `mat_prop-planter-box`, 1024 px; hull rule in Ink)

### PropPlanterBox_Paint

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| Box_Front | planter board, chamfered, between corners | 0.7 × 0.4 × 0.08 | 0, 0.2, -0.26 | #8C7A64 | 60 | hull |
| Box_Back | planter board, chamfered, between corners | 0.7 × 0.4 × 0.08 | 0, 0.2, 0.26 | #8C7A64 | 60 | hull |
| Box_L | planter board, chamfered | 0.08 × 0.4 × 0.52 | -0.41, 0.2, 0 | #6B4630 | 60 | hull |
| Box_R | planter board, chamfered | 0.08 × 0.4 × 0.52 | 0.41, 0.2, 0 | #6B4630 | 60 | hull |
| Corner_FL | stone corner block, bevelled | 0.1 × 0.44 × 0.1 | -0.4, 0.22, -0.25 | #56606A | 56 | hull |
| Corner_FR | stone corner block, bevelled | 0.1 × 0.44 × 0.1 | 0.4, 0.22, -0.25 | #56606A | 56 | hull |
| Corner_BL | stone corner block, bevelled | 0.1 × 0.44 × 0.1 | -0.4, 0.22, 0.25 | #56606A | 56 | hull |
| Corner_BR | stone corner block, bevelled | 0.1 × 0.44 × 0.1 | 0.4, 0.22, 0.25 | #56606A | 56 | hull |
| Lid_F | top rim board, between corner caps | 0.7 × 0.04 × 0.06 | 0, 0.42, -0.27 | #6B4630 | 40 | hull |
| Lid_B | top rim board, between corner caps | 0.7 × 0.04 × 0.06 | 0, 0.42, 0.27 | #6B4630 | 40 | hull |
| Soil | soil fill, mounded dome (axis y, 8 rings) | 0.74 × 0.06 × 0.44 | 0, 0.41, 0 | #5C4A3A | 64 | hull |
| Shrub_1 | shrub cone, 8-sided | 0.36 × 0.18 × 0.36 | -0.14, 0.51, 0 | #5A7830 | 80 | hull |
| Shrub_2 | shrub cone, 8-sided | 0.3 × 0.18 × 0.3 | 0.16, 0.51, 0.04 | #6E7048 | 64 | hull |
| Shrub_3 | shrub cone, 8-sided | 0.24 × 0.18 × 0.24 | 0.06, 0.51, -0.06 | #4F5F4A | 64 | hull |
| Shrub_4 | shrub cone, 8-sided | 0.2 × 0.14 × 0.2 | -0.24, 0.49, -0.08 | #5A7830 | 48 | hull |
| Shrub_Top | shrub tip cone, 8-sided | 0.14 × 0.1 × 0.14 | -0.1, 0.57, 0 | #6E7048 | 32 | hull |
| Dry_Stem_1 | dry stem, 6-sided | 0.024 × 0.22 × 0.024 | -0.28, 0.51, 0.06 | #8C7A64 | 32 | hull |
| Dry_Stem_2 | dry stem, 6-sided | 0.024 × 0.22 × 0.024 | 0.28, 0.51, -0.06 | #8C7A64 | 32 | hull |
| Dry_Stem_3 | dry stem, 6-sided | 0.024 × 0.22 × 0.024 | 0.3, 0.51, 0.12 | #8C7A64 | 32 | hull |

## Ink (all hulled parts, class thickness 0.008 m)

- **Ink mesh:** `PropPlanterBox_ink`
- Solidify 0.008 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Class ink thickness from `models/STYLE_BLENDER.md` (prop = 0.008 m).
- **Hull manifest:** 19 hull, 0 detail parts (19 rows). Hull: Box_Front, Box_Back, Box_L, Box_R, Corner_FL, Corner_FR, Corner_BL, Corner_BR, Lid_F, Lid_B, Soil, Shrub_1, Shrub_2, Shrub_3, Shrub_4, Shrub_Top, Dry_Stem_1, Dry_Stem_2, Dry_Stem_3. Detail: none.
- Hull rule: every `hull` row has min dimension ≥ 0.020 m (2 × 0.008 m ink + 0.004 m painted core). `detail` rows are only sub-threshold small parts (max dimension ≤ 0.20 m) left as painted detail on their carrier.
- Ink material `ink`: base #2A1C14, roughness 0.95, metallic 0, specular 0.10, emission 0, alpha 1. Vertex colour `Col` (Byte Color, Face Corner): light (1.00, 1.00, 1.00) for d ≥ 0.20, mid (0.80, 0.75, 0.68) for -0.25 ≤ d < 0.20, dark (0.56, 0.46, 0.38) for d < -0.25, d = dot(face normal, normalize(0.4, 0.5, 0.75)).
- Painted material `mat_prop-planter-box`: one 1024 px sRGB atlas, roughness 0.95, metallic 0, specular 0.10, no other maps.

## Collision and use

- Collision box: x -0.45..0.45, y 0.00..0.62, z -0.30..0.30 m — matches Bounds and part-table AABB.
- Collision: one box matching the visible mesh: 0.90 × 0.60 × 0.62 m centred on the origin; solid obstacle/cover.
- Player use: yard/road set dressing; solid. Moss, stains and dry soil colour are paint only.

## Sheet traps

- Section 10 gives no dimensions: 0.90 × 0.60 × 0.62 m is this spec's value.
- Section 08 has no stone swatch; the "cream stucco" and "weed/overgrowth" reference swatches are the closest paint references (stone corners #56606A, shrub greens #5A7830 / #6E7048).
- No readable text; overgrowth is paint and the listed low-poly cones only — no grass blades or extra foliage outside the 0.90 × 0.60 m rect.
- Shrub tips stop at y 0.62 m (old Shrub_1/2 reached 0.64/0.68 m); shrubs and stems sit on the soil top (y 0.42 m), none half-buried or floating.
- Shrub tips stop at y 0.62 m (old Shrub_1/2 reached 0.64/0.68 m); shrubs and stems sit on the soil top (y 0.42 m), none half-buried or floating.
- Shrub tips stop at y 0.62 m (old Shrub_1/2 reached 0.64/0.68 m); shrubs and stems sit on the soil top (y 0.42 m), none half-buried or floating.
- Shrub tips stop at y 0.62 m (old Shrub_1/2 reached 0.64/0.68 m); shrubs and stems sit on the soil top (y 0.42 m), none half-buried or floating.
- Shrub tips stop at y 0.62 m (old Shrub_1/2 reached 0.64/0.68 m); shrubs and stems sit on the soil top (y 0.42 m), none half-buried or floating.
- Shrub tips stop at y 0.62 m (old Shrub_1/2 reached 0.64/0.68 m); shrubs and stems sit on the soil top (y 0.42 m), none half-buried or floating.

## Done when

- [ ] Bounds: x -0.45..0.45, y 0.00..0.62, z -0.30..0.30 m
- [ ] Collision box matches Bounds: x -0.45..0.45, y 0.00..0.62, z -0.30..0.30 m
- [ ] Budget: paint tris 992 / cap 4000; ink tris 992; total 1984 / cap 8000; draws 2 / max 2; materials 2 / max 2; atlas 1024 px; GLB < 1024 KB
- [ ] Hull manifest: 19 hull, 0 detail parts (see Ink)
