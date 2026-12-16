# base-garden-plot

- **Ref:** `base_pieces_sheet.webp` 07 Garden Plot. **Id:** `base-garden-plot` (game type `garden_plot`, `MODEL_IDS.base.garden_plot`). **File:** `models/base-garden-plot/base-garden-plot.glb` (replaces the old GLB).
- **One line:** 2 × 2 m raised timber garden bed with soil, three plant rows, stakes, marigolds and a trowel.
- **Class:** base
- **Ink thickness:** 0.008 m
- **Size (W × D × H):** 2.00 × 2.00 × 0.95 m
- **Bounds (x, y, z):** x -1.00..1.00, y 0.00..0.95, z -1.00..1.00 m
- **Collision box:** x -1.00..1.00, y 0.00..0.95, z -1.00..1.00 m

## Size, grid, origin

- W × D × H: 2.00 × 2.00 × 0.95 m (header = part-table bounds = collision box = Done-when bounds).
- 2 m grid: `data/game/base_pieces.json` footprint `w: 2, d: 2`; one full 2 m tile (1 × 1 tile). Sheet "1 m grid" does not apply.
- Origin: ground centre, front -Z (+Y up; Blender front +Y). Root node `BaseGardenPlot_Root`.
- Visible mesh fills 2.00 × 2.00 × 0.95 m: frame reaches x ±1.00 and z ±1.00, stakes top at 0.95 m, plants sit on the soil top (y 0.30). **Stay inside 2.00 × 2.00 m** — `web/game.js` `fitBaseTemplate` only auto-fits this piece by squeezing it, so do not rely on that (existing GLB is 2.53 × 2.61 × 1.03).

## Parts (painted meshes `BaseGardenPlot_Paint`, one atlas `mat_base-garden-plot`, 1024 px; hull rule in Ink)

### BaseGardenPlot_Paint

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| Soil | soil bed, 2 loops | 1.76 × 0.26 × 1.76 | 0, 0.17, 0 | #5C4A3A | 60 | hull |
| Frame_Front | timber board, chamfered | 2 × 0.32 × 0.12 | 0, 0.16, -0.94 | #6A5040 | 36 | hull |
| Frame_Back | timber board, chamfered | 2 × 0.32 × 0.12 | 0, 0.16, 0.94 | #6A5040 | 36 | hull |
| Frame_L | timber board, chamfered | 0.12 × 0.32 × 1.76 | -0.94, 0.16, 0 | #6A5040 | 36 | hull |
| Frame_R | timber board, chamfered | 0.12 × 0.32 × 1.76 | 0.94, 0.16, 0 | #6A5040 | 36 | hull |
| Corner_FL | corner post, chamfered | 0.14 × 0.38 × 0.14 | -0.93, 0.19, -0.93 | #43332A | 36 | hull |
| Corner_FR | corner post, chamfered | 0.14 × 0.38 × 0.14 | 0.93, 0.19, -0.93 | #43332A | 36 | hull |
| Corner_BL | corner post, chamfered | 0.14 × 0.38 × 0.14 | -0.93, 0.19, 0.93 | #43332A | 36 | hull |
| Corner_BR | corner post, chamfered | 0.14 × 0.38 × 0.14 | 0.93, 0.19, 0.93 | #43332A | 36 | hull |
| Stake_FL | plant stake | 0.05 × 0.95 × 0.05 | -0.62, 0.475, -0.62 | #B98854 | 32 | hull |
| Stake_FR | plant stake | 0.05 × 0.95 × 0.05 | 0.62, 0.475, -0.62 | #B98854 | 32 | hull |
| Stake_BL | plant stake | 0.05 × 0.95 × 0.05 | -0.62, 0.475, 0.62 | #B98854 | 32 | hull |
| Stake_BR | plant stake | 0.05 × 0.95 × 0.05 | 0.62, 0.475, 0.62 | #B98854 | 32 | hull |
| Plant_1 | leaf rosette + sprout cone | 0.18 × 0.28 × 0.18 | -0.55, 0.45, -0.55 | #7C9648 / #5A7830 | 40 | hull |
| Plant_2 | leaf rosette + sprout cone | 0.18 × 0.28 × 0.18 | 0, 0.45, -0.55 | #5A7830 / #7C9648 | 40 | hull |
| Plant_3 | leaf rosette + sprout cone | 0.18 × 0.28 × 0.18 | 0.55, 0.45, -0.55 | #7C9648 / #5A7830 | 40 | hull |
| Plant_4 | leaf rosette + sprout cone | 0.18 × 0.28 × 0.18 | -0.55, 0.45, 0 | #5A7830 / #7C9648 | 40 | hull |
| Plant_5 | leaf rosette + sprout cone | 0.18 × 0.28 × 0.18 | 0, 0.45, 0 | #7C9648 / #5A7830 | 40 | hull |
| Plant_6 | leaf rosette + sprout cone | 0.18 × 0.28 × 0.18 | 0.55, 0.45, 0 | #5A7830 / #7C9648 | 40 | hull |
| Plant_7 | leaf rosette + sprout cone | 0.18 × 0.28 × 0.18 | -0.55, 0.45, 0.55 | #7C9648 / #5A7830 | 40 | hull |
| Plant_8 | leaf rosette + sprout cone | 0.18 × 0.28 × 0.18 | 0, 0.45, 0.55 | #5A7830 / #7C9648 | 40 | hull |
| Plant_9 | leaf rosette + sprout cone | 0.18 × 0.28 × 0.18 | 0.55, 0.45, 0.55 | #7C9648 / #5A7830 | 40 | hull |
| Marigold_1 | marigold bloom cone, 8-sided | 0.14 × 0.14 × 0.14 | -0.78, 0.37, 0.78 | #E8A43A | 32 | hull |
| Marigold_2 | marigold bloom cone, 8-sided | 0.14 × 0.14 × 0.14 | 0.78, 0.37, -0.78 | #E8A43A | 32 | hull |
| Runner_X_F | runner pole | 1.4 × 0.05 × 0.05 | 0, 0.86, -0.62 | #B98854 | 28 | hull |
| Runner_X_B | runner pole | 1.4 × 0.05 × 0.05 | 0, 0.86, 0.62 | #B98854 | 28 | hull |
| Runner_Z_L | runner pole | 0.05 × 0.05 × 1.4 | -0.62, 0.86, 0 | #B98854 | 28 | hull |
| Runner_Z_R | runner pole | 0.05 × 0.05 × 1.4 | 0.62, 0.86, 0 | #B98854 | 28 | hull |
| Trowel_Blade | trowel blade, thick plate | 0.06 × 0.036 × 0.24 | 0.7, 0.318, 0.7 | #8B939C | 28 | hull |
| Trowel_Handle | trowel handle | 0.055 × 0.05 × 0.12 | 0.7, 0.325, 0.87 | #6B4630 | 24 | hull |
| Soil_Mound_A | soil mound, low | 0.36 × 0.04 × 0.36 | 0.3, 0.32, 0.3 | #5C4A3A | 28 | hull |
| Soil_Mound_B | soil mound, low | 0.36 × 0.04 × 0.36 | -0.3, 0.32, -0.3 | #5C4A3A | 28 | hull |

## Ink (all hulled parts, class thickness 0.008 m)

- **Ink mesh:** `BaseGardenPlot_ink`
- Solidify 0.008 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Class ink thickness from `models/STYLE_BLENDER.md` (base = 0.008 m).
- **Hull manifest:** 32 hull, 0 detail parts (32 rows). Hull: Soil, Frame_Front, Frame_Back, Frame_L, Frame_R, Corner_FL, Corner_FR, Corner_BL, Corner_BR, Stake_FL, Stake_FR, Stake_BL, Stake_BR, Plant_1, Plant_2, Plant_3, Plant_4, Plant_5, Plant_6, Plant_7, Plant_8, Plant_9, Marigold_1, Marigold_2, Runner_X_F, Runner_X_B, Runner_Z_L, Runner_Z_R, Trowel_Blade, Trowel_Handle, Soil_Mound_A, Soil_Mound_B. Detail: none.
- Hull rule: every `hull` row has min dimension ≥ 0.020 m (2 × 0.008 m ink + 0.004 m painted core). `detail` rows are only sub-threshold small parts (max dimension ≤ 0.20 m) left as painted detail on their carrier.
- Ink material `ink`: base #2A1C14, roughness 0.95, metallic 0, specular 0.10, emission 0, alpha 1. Vertex colour `Col` (Byte Color, Face Corner): light (1.00, 1.00, 1.00) for d ≥ 0.20, mid (0.80, 0.75, 0.68) for -0.25 ≤ d < 0.20, dark (0.56, 0.46, 0.38) for d < -0.25, d = dot(face normal, normalize(0.4, 0.5, 0.75)).
- Painted material `mat_base-garden-plot`: one 1024 px sRGB atlas, roughness 0.95, metallic 0, specular 0.10, no other maps.

## Collision and use

- Collision box: x -1.00..1.00, y 0.00..0.95, z -1.00..1.00 m — matches Bounds and part-table AABB.
- Game collision rect: `w 2.0 × d 2.0 m`, centred on the piece origin, axis-aligned; built from `data/game/base_pieces.json` (`garden_plot`), not from the mesh. Mesh stays inside it.
- Player use: food garden bed in the base; solid. Growth stages are paint colour only (green sprouts to amber dry leaves); harvesting is game-side.

## Sheet traps

- Existing GLB is 2.53 × 2.61 m and only survives because `web/game.js` `fitBaseTemplate` squeezes it; the new mesh must be authored inside 2.00 × 2.00 m so no squeeze is needed.
- "Growth stages by soil + sprout colour" is paint only.
- "All pieces snap to 1m grid" — game grid is 2.0 m.
- Concept labels ("FOOD / GROW", "SIDE") are sheet chrome, not mesh text.
- No dirt patch outside the 2 × 2 m rect.
- Marigolds and trowel sit on the soil top y 0.30 (not buried, not floating); plants start at y 0.31; stakes carry the runner poles at y 0.86 and reach the 0.95 m height.
- Marigolds and trowel sit on the soil top y 0.30 (not buried, not floating); plants start at y 0.31; stakes carry the runner poles at y 0.86 and reach the 0.95 m height.
- Marigolds and trowel sit on the soil top y 0.30 (not buried, not floating); plants start at y 0.31; stakes carry the runner poles at y 0.86 and reach the 0.95 m height.
- Marigolds and trowel sit on the soil top y 0.30 (not buried, not floating); plants start at y 0.31; stakes carry the runner poles at y 0.86 and reach the 0.95 m height.
- Marigolds and trowel sit on the soil top y 0.30 (not buried, not floating); plants start at y 0.31; stakes carry the runner poles at y 0.86 and reach the 0.95 m height.
- Marigolds and trowel sit on the soil top y 0.30 (not buried, not floating); plants start at y 0.31; stakes carry the runner poles at y 0.86 and reach the 0.95 m height.
- Marigolds and trowel sit on the soil top y 0.30 (not buried, not floating); plants start at y 0.31; stakes carry the runner poles at y 0.86 and reach the 0.95 m height.
- Marigolds and trowel sit on the soil top y 0.30 (not buried, not floating); plants start at y 0.31; stakes carry the runner poles at y 0.86 and reach the 0.95 m height.

## Done when

- [ ] Bounds: x -1.00..1.00, y 0.00..0.95, z -1.00..1.00 m
- [ ] Collision box matches Bounds: x -1.00..1.00, y 0.00..0.95, z -1.00..1.00 m
- [ ] Budget: paint tris 1120 / cap 1500; ink tris 1120; total 2240 / cap 3000; draws 2 / max 2; materials 2 / max 2; atlas 1024 px; GLB < 400 KB
- [ ] Hull manifest: 32 hull, 0 detail parts (see Ink)
