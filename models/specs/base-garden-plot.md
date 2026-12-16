# base-garden-plot

- **Ref:** `base_pieces_sheet.webp` 07 Garden Plot. **Id:** `base-garden-plot` (game type `garden_plot`, `MODEL_IDS.base.garden_plot`). **File:** `models/base-garden-plot/base-garden-plot.glb` (replaces the old GLB).
- **One line:** 2 × 2 m raised timber garden bed with soil, three plant rows, stakes, marigolds and a trowel.

## Size, grid, origin

- W × D × H: 2.00 × 2.00 × 0.95 m. Bed frame top 0.32 m, data height 0.35 m; plant tips and stakes reach 0.95 m. **Stay inside 2.00 × 2.00 m** — `web/game.js` `fitBaseTemplate` only auto-fits this piece by squeezing it, so do not rely on that (existing GLB is 2.53 × 2.61 × 1.03 and gets squeezed to 2 × 2).
- 2 m grid: `data/game/base_pieces.json` footprint `w: 2, d: 2`; one full 2 m tile (1 × 1 tile). Sheet "1 m grid" does not apply.
- Origin: ground centre, front -Z (+Y up; Blender front +Y). Root node `BaseGardenPlot_Root`.

## Parts (painted mesh `BaseGardenPlot_Paint`, atlas `mat_base-garden-plot`)

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris |
|---|---|---|---|---|---|
| Soil | box | 1.76 × 0.26 × 1.76 | 0, 0.17, 0 | #5C4A3A | 12 |
| Frame_Front | box | 2.00 × 0.32 × 0.12 | 0, 0.16, -0.94 | #6A5040 | 12 |
| Frame_Back | box | 2.00 × 0.32 × 0.12 | 0, 0.16, 0.94 | #6A5040 | 12 |
| Frame_L | box | 0.12 × 0.32 × 1.76 | -0.94, 0.16, 0 | #6A5040 | 12 |
| Frame_R | box | 0.12 × 0.32 × 1.76 | 0.94, 0.16, 0 | #6A5040 | 12 |
| Corner_FL/FR/BL/BR | box ×4 | 0.14 × 0.38 × 0.14 | ±0.93, 0.19, ±0.93 | #43332A | 48 |
| Stake_FL/FR/BL/BR | box ×4 | 0.04 × 0.85 × 0.04 | ±0.62, 0.43, ±0.62 | #B98854 | 48 |
| Plant_1..9 | cone Ø0.18 × 0.28 on leaf box | 0.18 × 0.34 × 0.18 each | grid x -0.58 / 0 / 0.58, z -0.58 / 0 / 0.58, y 0.47 | #7C9648 / #5A7830 alternate | 144 |
| Marigold_1..2 | cone Ø0.12 × 0.14 | 0.12 × 0.14 × 0.12 | -0.75, 0.30, 0.75 and 0.75, 0.30, -0.75 | #E8A43A | 24 |
| Trowel_Blade | box | 0.06 × 0.03 × 0.24 | 0.70, 0.33, 0.70 | #8B939C | 12 |
| Trowel_Handle | box | 0.05 × 0.04 × 0.10 | 0.70, 0.34, 0.86 | #6B4630 | 12 |
| Twine | paint only | — | stake-to-stake lines | #B59E78 | 0 |
| Growth_Stages | paint only | — | sprout colour on plants | #7C9648 | 0 |

**Budget:** atlas ≤ 1024 px. Paint tris ≤ 340 (ceiling 6,000). Ink tris ≤ paint. Total ≤ 680 (ceiling 20,000; `item` cap 3,000). Draws: 2 (paint + ink). GLB < 1.5 MB (aim < 400 KB).

## Ink (all parts)

- One shell `BaseGardenPlot_ink`: duplicate of painted mesh, Solidify 0.012 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Material `ink`: #2A1C14, roughness 0.95, metallic 0, specular 0.10, emission 0, alpha 1.
- Vertex colour `Col` (Byte Color, Face Corner): light (1.00, 1.00, 1.00) d ≥ 0.20; mid (0.80, 0.75, 0.68) -0.25 ≤ d < 0.20; dark (0.56, 0.46, 0.38) d < -0.25; d = dot(face normal, normalize(0.4, 0.5, 0.75)).
- Painted material `mat_base-garden-plot`: one 1024 px sRGB atlas, roughness 0.95, metallic 0, specular 0.10, no other maps.
- Hand rule: parts over 0.20 m are hulled (stakes 0.85 m, frame, soil); only ≤ 0.20 m parts (trowel, marigolds) stay paint only. Coverage ≤ 0.085 m. Overrides `STYLE_BLENDER.md` thickness table.

## Collision and use

- Game collision rect: `w 2.0 × d 2.0 m` from `data/game/base_pieces.json`; mesh stays inside it. `solid: true`: blocks the player and enemies.
- Player use: food/grow facility. Growth stages (sprout/leaf/fruit) are paint swaps on the atlas, not extra geometry; "soil + sprout colour" is paint only. Place on a full 2 m tile.

## Sheet traps

- Existing GLB is 2.53 × 2.61 m and only survives because `web/game.js` `fitBaseTemplate` squeezes it; the new mesh must be authored inside 2.00 × 2.00 m so no squeeze is needed.
- "Growth stages by soil + sprout colour" is paint only.
- "All pieces snap to 1m grid" — game grid is 2.0 m.
- Concept labels ("FOOD / GROW", "SIDE") are sheet chrome, not mesh text.
- No dirt patch outside the 2 × 2 m rect.

## Done when

- [ ] Bounds x ±1.00, z ±1.00, y 0.00–0.95; root `BaseGardenPlot_Root`.
- [ ] Paint tris ≤ 340; ink ≤ paint; 2 draws; atlas ≤ 1024; GLB plain < 1.5 MB; `audit_model.py` passes.
- [ ] `BaseGardenPlot_ink` 0.012 m, flipped, rim off, material checks pass; parts > 0.20 m hulled; coverage ≤ 0.085 m.
- [ ] Game loads `new:base-garden-plot` with no warning and no visible scale change.
