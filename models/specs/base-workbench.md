# base-workbench

- **Ref:** `base_pieces_sheet.webp` 03 Workbench. **Id:** `base-workbench` (game type `workbench`, `MODEL_IDS.base.workbench`). **File:** `models/base-workbench/base-workbench.glb` (replaces the old GLB).
- **One line:** 2 × 1 m heavy timber workbench with vise, pegboard tools, shelf crate and lantern.

## Size, grid, origin

- W × D × H: 2.00 × 1.00 × 1.40 m. Bench top surface at y = 0.95 m; pegboard/tools rise to 1.40 m. Visible mesh must stay inside 2.00 × 1.00 m (existing GLB is 2.00 × 0.973 × 1.411).
- 2 m grid: `data/game/base_pieces.json` footprint `w: 2, d: 1`; one 2 m tile × half tile (0.5 m quarter-cell snap). Sheet "1 m grid" does not apply.
- Origin: ground centre, front -Z (+Y up; Blender front +Y). Root node `BaseWorkbench_Root`.

## Parts (painted mesh `BaseWorkbench_Paint`, atlas `mat_base-workbench`)

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris |
|---|---|---|---|---|---|
| Top | box | 2.00 × 0.10 × 1.00 | 0, 0.90, 0 | #907060 | 12 |
| Apron_Front | box | 1.76 × 0.12 × 0.04 | 0, 0.80, -0.44 | #6A5040 | 12 |
| Apron_Back | box | 1.76 × 0.12 × 0.04 | 0, 0.80, 0.44 | #6A5040 | 12 |
| Leg_FL | box | 0.12 × 0.85 × 0.12 | -0.88, 0.425, -0.40 | #43332A | 12 |
| Leg_FR | box | 0.12 × 0.85 × 0.12 | 0.88, 0.425, -0.40 | #43332A | 12 |
| Leg_RL | box | 0.12 × 0.85 × 0.12 | -0.88, 0.425, 0.40 | #43332A | 12 |
| Leg_RR | box | 0.12 × 0.85 × 0.12 | 0.88, 0.425, 0.40 | #43332A | 12 |
| Shelf | box | 1.76 × 0.06 × 0.80 | 0, 0.32, 0 | #6A5040 | 12 |
| Pegboard | box | 1.60 × 0.42 × 0.04 | 0, 1.17, 0.46 | #B98854 | 12 |
| Peg_Post_L | box | 0.08 × 0.45 × 0.08 | -0.82, 1.17, 0.46 | #43332A | 12 |
| Peg_Post_R | box | 0.08 × 0.45 × 0.08 | 0.82, 1.17, 0.46 | #43332A | 12 |
| Vise_Body | box | 0.30 × 0.18 × 0.24 | -0.58, 1.04, -0.20 | #6F7A84 | 12 |
| Vise_Jaw | box | 0.12 × 0.07 × 0.07 | -0.58, 1.15, -0.26 | #8B939C | 12 |
| Hammer_Handle | box | 0.05 × 0.28 × 0.05 | 0.55, 1.17, 0.40 | #8B6E4E | 12 |
| Hammer_Head | box | 0.16 × 0.07 × 0.07 | 0.55, 1.32, 0.40 | #56606A | 12 |
| Saw_Blade | box | 0.42 × 0.12 × 0.02 | 0.05, 1.24, 0.41 | #8B939C | 12 |
| Shelf_Wood | box | 0.70 × 0.14 × 0.50 | -0.34, 0.43, 0.02 | #6A5040 | 12 |
| Toolbox | box | 0.48 × 0.22 × 0.24 | 0.46, 0.47, 0.02 | #6E7048 | 12 |
| Lantern_Body | box | 0.14 × 0.20 × 0.14 | 0.86, 1.05, 0.28 | #8B939C | 12 |
| Lantern_Lamp | box | 0.10 × 0.10 × 0.10 | 0.86, 1.05, 0.28 | #E8A43A | 12 |
| Top_Bolt_1..4 | box ×4 | 0.06 × 0.03 × 0.06 | ±0.88, 0.965, ±0.40 | #56606A | 48 |
| Peg_Holes | paint only | — | pegboard front | #43332A | 0 |

**Budget:** atlas ≤ 1024 px. Paint tris ≤ 340 (ceiling 6,000). Ink tris ≤ paint. Total ≤ 680 (ceiling 20,000; `item` cap 3,000). Draws: 2 (paint + ink). GLB < 1.5 MB (aim < 400 KB).

## Ink (all parts)

- One shell `BaseWorkbench_ink`: duplicate of painted mesh, Solidify 0.012 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Material `ink`: #2A1C14, roughness 0.95, metallic 0, specular 0.10, emission 0, alpha 1.
- Vertex colour `Col` (Byte Color, Face Corner): light (1.00, 1.00, 1.00) d ≥ 0.20; mid (0.80, 0.75, 0.68) -0.25 ≤ d < 0.20; dark (0.56, 0.46, 0.38) d < -0.25; d = dot(face normal, normalize(0.4, 0.5, 0.75)).
- Painted material `mat_base-workbench`: one 1024 px sRGB atlas, roughness 0.95, metallic 0, specular 0.10, no other maps.
- Hand rule: parts over 0.20 m are hulled; only parts ≤ 0.20 m stay paint only. Coverage ≤ 0.085 m. Overrides `STYLE_BLENDER.md` thickness table.

## Collision and use

- Game collision rect: `w 2.0 × d 1.0 m` from `data/game/base_pieces.json`; mesh stays inside it. Blocks the player and enemies (`solid: true`).
- Player use: walk to it to open the workbench recipes (game UI); the bench is not walkthrough. Place on a full 2 m tile (front facing the player).

## Sheet traps

- "Flat surface + vise. 2x1 footprint. Tools stay on top." — fit the exact 2 × 1 m rect; tools are fixed geometry ≤ 0.20 m or paint.
- "All pieces snap to 1m grid" — game grid is 2.0 m.
- Concept labels ("CRAFT", "FRONT", "TOP") are sheet chrome, not mesh text.
- Tool shapes (wrench, hammer, saw, lantern) are ≤ 0.20 m parts: keep them low-poly; do not add readable labels or tool brand marks.
- Lantern glow is a painted lamp colour, not an emissive material.

## Done when

- [ ] Bench top at y 0.95; max height ≤ 1.40; bounds inside x ±1.00, z ±0.50, y 0.00–1.40; root `BaseWorkbench_Root`.
- [ ] Paint tris ≤ 340; ink ≤ paint; 2 draws; atlas ≤ 1024; GLB plain < 1.5 MB; `audit_model.py` passes.
- [ ] `BaseWorkbench_ink` 0.012 m, flipped, rim off, material checks pass; parts > 0.20 m hulled; coverage ≤ 0.085 m.
- [ ] Front (vise side) faces -Z; game loads `new:base-workbench` with no warning.
