# base-workbench

- **Ref:** `base_pieces_sheet.webp` 03 Workbench. **Id:** `base-workbench` (game type `workbench`, `MODEL_IDS.base.workbench`). **File:** `models/base-workbench/base-workbench.glb` (replaces the old GLB).
- **One line:** 2 × 1 m heavy timber workbench with vise, pegboard tools, shelf crate and lantern.
- **Class:** base
- **Ink thickness:** 0.008 m
- **Size (W × D × H):** 2.00 × 1.00 × 1.40 m
- **Bounds (x, y, z):** x -1.00..1.00, y 0.00..1.40, z -0.50..0.50 m
- **Collision box:** x -1.00..1.00, y 0.00..1.40, z -0.50..0.50 m

## Size, grid, origin

- W × D × H: 2.00 × 1.00 × 1.40 m (header = part-table bounds = collision box = Done-when bounds).
- 2 m grid: `data/game/base_pieces.json` footprint `w: 2, d: 1`; one 2 m tile × half tile (0.5 m quarter-cell snap). Sheet "1 m grid" does not apply.
- Origin: ground centre, front -Z (+Y up; Blender front +Y). Root node `BaseWorkbench_Root`.
- Visible mesh fills 2.00 × 1.00 × 1.40 m: bench top surface at y 0.95 m, pegboard rail top and lantern bail reach 1.40 m; saw blade is 0.036 m thick (not 0.02 m).

## Parts (painted meshes `BaseWorkbench_Paint`, one atlas `mat_base-workbench`, 1024 px; hull rule in Ink)

### BaseWorkbench_Paint

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| Top | thick bench top, chamfered | 2 × 0.1 × 1 | 0, 0.9, 0 | #907060 | 60 | hull |
| Apron_Front | box | 1.76 × 0.12 × 0.04 | 0, 0.79, -0.44 | #6A5040 | 36 | hull |
| Apron_Back | box | 1.76 × 0.12 × 0.04 | 0, 0.79, 0.44 | #6A5040 | 36 | hull |
| Leg_FL | leg, chamfered | 0.12 × 0.85 × 0.12 | -0.88, 0.425, -0.4 | #43332A | 44 | hull |
| Leg_FR | leg, chamfered | 0.12 × 0.85 × 0.12 | 0.88, 0.425, -0.4 | #43332A | 44 | hull |
| Leg_RL | leg, chamfered | 0.12 × 0.85 × 0.12 | -0.88, 0.425, 0.4 | #43332A | 44 | hull |
| Leg_RR | leg, chamfered | 0.12 × 0.85 × 0.12 | 0.88, 0.425, 0.4 | #43332A | 44 | hull |
| Shelf | box | 1.76 × 0.06 × 0.8 | 0, 0.3, 0 | #6A5040 | 44 | hull |
| Pegboard | plank board, bevelled | 1.6 × 0.42 × 0.04 | 0, 1.16, 0.46 | #B98854 | 60 | hull |
| Peg_Post_L | box | 0.08 × 0.44 × 0.08 | -0.82, 1.16, 0.46 | #43332A | 36 | hull |
| Peg_Post_R | box | 0.08 × 0.44 × 0.08 | 0.82, 1.16, 0.46 | #43332A | 36 | hull |
| Peg_Hook_Rail | tool rail | 1.64 × 0.06 × 0.06 | 0, 1.37, 0.44 | #6B4630 | 36 | hull |
| Hammer_Handle | tool handle, 8-sided | 0.05 × 0.3 × 0.036 | 0.55, 1.17, 0.42 | #8B6E4E | 28 | hull |
| Hammer_Head | hammer head | 0.16 × 0.07 × 0.05 | 0.55, 1.3, 0.42 | #56606A | 36 | hull |
| Saw_Blade | saw blade, thick plate | 0.42 × 0.12 × 0.036 | 0.05, 1.2, 0.42 | #8B939C | 48 | hull |
| Saw_Handle | saw handle | 0.12 × 0.1 × 0.06 | 0.3, 1.26, 0.41 | #8B6E4E | 28 | hull |
| Vise_Body | vise body, chamfered | 0.28 × 0.18 × 0.22 | -0.58, 1.04, -0.22 | #6F7A84 | 44 | hull |
| Vise_Jaw | vise jaw | 0.12 × 0.07 × 0.08 | -0.58, 1.165, -0.28 | #8B939C | 28 | hull |
| Vise_Screw | vise screw, 8-sided | 0.05 × 0.05 × 0.12 | -0.58, 1.04, -0.36 | #56606A | 28 | hull |
| Shelf_Wood | stack of shelf boards | 0.7 × 0.14 × 0.5 | -0.34, 0.37, 0.04 | #6A5040 | 60 | hull |
| Toolbox | toolbox, chamfered | 0.48 × 0.22 × 0.24 | 0.46, 0.44, 0.04 | #6E7048 | 60 | hull |
| Toolbox_Handle | toolbox handle | 0.2 × 0.05 × 0.05 | 0.46, 0.575, 0.04 | #56606A | 24 | hull |
| Lantern_Body | lantern body, 8-sided | 0.14 × 0.2 × 0.14 | 0.86, 1.05, 0.3 | #E8A43A | 44 | hull |
| Lantern_Cap | lantern cap | 0.16 × 0.04 × 0.16 | 0.86, 1.17, 0.3 | #56606A | 28 | hull |
| Lantern_Bail | lantern bail | 0.04 × 0.14 × 0.04 | 0.86, 1.26, 0.3 | #56606A | 28 | hull |
| Top_Bolt_1 | bolt head | 0.06 × 0.036 × 0.06 | -0.88, 0.968, -0.4 | #56606A | 16 | hull |
| Top_Bolt_2 | bolt head | 0.06 × 0.036 × 0.06 | 0.88, 0.968, -0.4 | #56606A | 16 | hull |
| Top_Bolt_3 | bolt head | 0.06 × 0.036 × 0.06 | -0.88, 0.968, 0.4 | #56606A | 16 | hull |
| Top_Bolt_4 | bolt head | 0.06 × 0.036 × 0.06 | 0.88, 0.968, 0.4 | #56606A | 16 | hull |

## Ink (all hulled parts, class thickness 0.008 m)

- **Ink mesh:** `BaseWorkbench_ink`
- Solidify 0.008 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Class ink thickness from `models/STYLE_BLENDER.md` (base = 0.008 m).
- **Hull manifest:** 29 hull, 0 detail parts (29 rows). Hull: Top, Apron_Front, Apron_Back, Leg_FL, Leg_FR, Leg_RL, Leg_RR, Shelf, Pegboard, Peg_Post_L, Peg_Post_R, Peg_Hook_Rail, Hammer_Handle, Hammer_Head, Saw_Blade, Saw_Handle, Vise_Body, Vise_Jaw, Vise_Screw, Shelf_Wood, Toolbox, Toolbox_Handle, Lantern_Body, Lantern_Cap, Lantern_Bail, Top_Bolt_1, Top_Bolt_2, Top_Bolt_3, Top_Bolt_4. Detail: none.
- Hull rule: every `hull` row has min dimension ≥ 0.020 m (2 × 0.008 m ink + 0.004 m painted core). `detail` rows are only sub-threshold small parts (max dimension ≤ 0.20 m) left as painted detail on their carrier.
- Ink material `ink`: base #2A1C14, roughness 0.95, metallic 0, specular 0.10, emission 0, alpha 1. Vertex colour `Col` (Byte Color, Face Corner): light (1.00, 1.00, 1.00) for d ≥ 0.20, mid (0.80, 0.75, 0.68) for -0.25 ≤ d < 0.20, dark (0.56, 0.46, 0.38) for d < -0.25, d = dot(face normal, normalize(0.4, 0.5, 0.75)).
- Painted material `mat_base-workbench`: one 1024 px sRGB atlas, roughness 0.95, metallic 0, specular 0.10, no other maps.

## Collision and use

- Collision box: x -1.00..1.00, y 0.00..1.40, z -0.50..0.50 m — matches Bounds and part-table AABB.
- Game collision rect: `w 2.0 × d 1.0 m`, centred on the piece origin, axis-aligned; built from `data/game/base_pieces.json` (`workbench`), not from the mesh. Mesh stays inside it.
- Player use: base crafting bench; solid. Crafting UI/inventory is game-side; lantern is paint colour only (no emission).

## Sheet traps

- "Flat surface + vise. 2x1 footprint. Tools stay on top." — fit the exact 2 × 1 m rect; tools are fixed geometry ≤ 0.20 m or paint.
- "All pieces snap to 1m grid" — game grid is 2.0 m.
- Concept labels ("CRAFT", "FRONT", "TOP") are sheet chrome, not mesh text.
- Tool shapes (wrench, hammer, saw, lantern) are ≤ 0.20 m parts: keep them low-poly; do not add readable labels or tool brand marks.
- Lantern glow is a painted lamp colour, not an emissive material.
- Saw blade is 0.036 m thick so it keeps a painted core in the 0.008 m hull; the lantern is a body + cap + bail (no lamp box hidden inside the body).
- Saw blade is 0.036 m thick so it keeps a painted core in the 0.008 m hull; the lantern is a body + cap + bail (no lamp box hidden inside the body).
- Saw blade is 0.036 m thick so it keeps a painted core in the 0.008 m hull; the lantern is a body + cap + bail (no lamp box hidden inside the body).
- Saw blade is 0.036 m thick so it keeps a painted core in the 0.008 m hull; the lantern is a body + cap + bail (no lamp box hidden inside the body).
- Saw blade is 0.036 m thick so it keeps a painted core in the 0.008 m hull; the lantern is a body + cap + bail (no lamp box hidden inside the body).
- Saw blade is 0.036 m thick so it keeps a painted core in the 0.008 m hull; the lantern is a body + cap + bail (no lamp box hidden inside the body).
- Saw blade is 0.036 m thick so it keeps a painted core in the 0.008 m hull; the lantern is a body + cap + bail (no lamp box hidden inside the body).
- Saw blade is 0.036 m thick so it keeps a painted core in the 0.008 m hull; the lantern is a body + cap + bail (no lamp box hidden inside the body).

## Done when

- [ ] Bounds: x -1.00..1.00, y 0.00..1.40, z -0.50..0.50 m
- [ ] Collision box matches Bounds: x -1.00..1.00, y 0.00..1.40, z -0.50..0.50 m
- [ ] Budget: paint tris 1068 / cap 1500; ink tris 1068; total 2136 / cap 3000; draws 2 / max 2; materials 2 / max 2; atlas 1024 px; GLB < 400 KB
- [ ] Hull manifest: 29 hull, 0 detail parts (see Ink)
