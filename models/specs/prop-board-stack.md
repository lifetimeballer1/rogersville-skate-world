# prop-board-stack

- **Ref:** `night_raid_sheet.webp` 10 — Props set dressing (planks / corrugated sheets, bottom right of the panel). **Id:** `prop-board-stack` — **new prop id, not in `web/model_pack.js` yet**. **File:** `models/prop-board-stack/prop-board-stack.glb`.
- **One line:** Stack of weathered planks and two leaning corrugated sheets with a couple of loose boards.

## Size, grid, origin

- W × D × H: 1.60 × 0.60 × 0.70 m. Plank stack 1.50 × 0.50 × 0.22 m on two bearers; two corrugated sheets lean on the stack at the back, tops at y 0.70 m.
- No build-grid footprint (scene prop; fits inside one 2 m tile if placed on the yard grid).
- Origin: ground centre, front -Z (+Y up; leaning sheets at the back +Z; Blender front +Y). Root node `PropBoardStack_Root`.

## Parts (painted mesh `PropBoardStack_Paint`, atlas `mat_prop-board-stack`)

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris |
|---|---|---|---|---|---|
| Bearer_A | box | 0.08 × 0.08 × 0.56 | -0.50, 0.04, 0 | #43332A | 12 |
| Bearer_B | box | 0.08 × 0.08 × 0.56 | 0.50, 0.04, 0 | #43332A | 12 |
| Plank_1 | box | 1.50 × 0.04 × 0.20 | 0, 0.10, -0.15 | #8C7A64 | 12 |
| Plank_2 | box | 1.48 × 0.04 × 0.20 | 0.02, 0.14, -0.13 | #8C7A64 | 12 |
| Plank_3 | box | 1.50 × 0.04 × 0.20 | -0.01, 0.18, -0.14 | #6B4630 | 12 |
| Plank_4 | box | 1.46 × 0.04 × 0.18 | 0.03, 0.22, -0.12 | #8C7A64 | 12 |
| Sheet_A | box | 1.30 × 0.012 × 0.68 | 0, 0.34, 0.20, rot X -18° | #7E8890 with #A6512A rust paint | 12 |
| Sheet_B | box | 1.20 × 0.012 × 0.62 | 0.06, 0.31, 0.24, rot X -14° | #8C949C with #A6512A rust paint | 12 |
| Loose_Board | box | 0.90 × 0.04 × 0.14 | -0.22, 0.04, 0.46, rot Y 8° | #8C7A64 | 12 |
| Nail_Heads | paint only | — | planks | #3B3F3D | 0 |

**Budget:** atlas ≤ 1024 px (512 px fine). Paint tris ≤ 130 (ceiling 6,000). Ink tris ≤ paint. Total ≤ 260 (ceiling 20,000; `prop` cap 8,000). Draws: 2 (ceiling 3). GLB < 1.5 MB (aim < 1 MB).

## Ink (all parts)

- One shell `PropBoardStack_ink`: duplicate of painted mesh, Solidify 0.012 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Material `ink`: #2A1C14, roughness 0.95, metallic 0, specular 0.10, emission 0, alpha 1.
- Vertex colour `Col` (Byte Color, Face Corner): light (1.00, 1.00, 1.00) d ≥ 0.20; mid (0.80, 0.75, 0.68) -0.25 ≤ d < 0.20; dark (0.56, 0.46, 0.38) d < -0.25; d = dot(face normal, normalize(0.4, 0.5, 0.75)).
- Painted material `mat_prop-board-stack`: one sRGB atlas, roughness 0.95, metallic 0, specular 0.10, no other maps.
- Hand rule: planks, sheets and loose board exceed 0.20 m and are hulled; bearers ≤ 0.20 m stay paint only. Coverage ≤ 0.085 m. Overrides `STYLE_BLENDER.md` thickness table.

## Collision and use

- Collision: one box matching the visible mesh: 1.60 × 0.60 × 0.70 m centred on the origin. No invisible larger box.
- Player use: yard/worksite dressing next to the house and gate; solid obstacle.

## Sheet traps

- Section 10 gives no dimensions: 1.60 × 0.60 × 0.70 m is this spec's value.
- Corrugated ridges, rust and nail heads are paint only; keep the corrugation to a painted stripe pattern on flat boxes.
- Palette from section 08: weathered wood #8C7A64, wet asphalt #3A4448, rust #B15E3A/#A6512A. No readable text on planks.
- The dry corrugated sheet colours in section 08 (corrugated rust swatch) are paint references, not separate materials.

## Done when

- [ ] Bounds x ±0.80, z ±0.30, y 0.00–0.70; root `PropBoardStack_Root`.
- [ ] Paint tris ≤ 130; ink ≤ paint; 2 draws; atlas ≤ 1024; one paint material + `ink`; GLB plain < 1.5 MB; `audit_model.py` `prop` passes.
- [ ] `PropBoardStack_ink` 0.012 m, flipped, rim off, material checks pass; coverage ≤ 0.085 m.
- [ ] Collision box equals visible bounds; no readable text.
