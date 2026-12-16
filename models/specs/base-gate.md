# base-gate

- **Ref:** `base_pieces_sheet.webp` 02 Gate. **Id:** `base-gate` (game type `gate`, `MODEL_IDS.base.gate`). **File:** `models/base-gate/base-gate.glb` (replaces the old GLB).
- **One line:** 2 m closed hinged yard gate: two posts, plank-and-tin leaf, diagonal brace, hinges, latch, padlock.
- **Class:** base
- **Ink thickness:** 0.008 m
- **Size (W × D × H):** 2.00 × 0.30 × 1.20 m
- **Bounds (x, y, z):** x -1.00..1.00, y 0.00..1.20, z -0.15..0.15 m
- **Collision box:** x -1.00..1.00, y 0.00..1.20, z -0.15..0.15 m

## Size, grid, origin

- W × D × H: 2.00 × 0.30 × 1.20 m (header = part-table bounds = collision box = Done-when bounds).
- 2 m grid: `data/game/base_pieces.json` footprint `w: 2, d: 0.3`; one tile edge on the 2 m grid (1 × 1 tile, 0.5 m quarter-cell snap). Sheet "1 m grid" does not apply.
- Origin: ground centre, front -Z (+Y up; Blender front +Y). Root node `BaseGate_Root`. **This file is the closed gate only** (game hides it and draws its own posts + open leaf when the player opens the gate).
- Visible mesh fills 2.00 × 0.30 × 1.20 m: posts reach x ±1.00, hinges/padlock stay inside z ±0.15, caps top at 1.20 m. Planks and tin are 0.05/0.036 m thick.

## Parts (painted meshes `BaseGate_Paint`, one atlas `mat_base-gate`, 1024 px; hull rule in Ink)

### BaseGate_Paint

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| Post_L | box, chamfered | 0.16 × 1.14 × 0.16 | -0.92, 0.57, 0 | #6A5040 | 64 | hull |
| Post_R | box, chamfered | 0.16 × 1.14 × 0.16 | 0.92, 0.57, 0 | #6A5040 | 64 | hull |
| Post_Cap_L | post cap | 0.16 × 0.06 × 0.16 | -0.92, 1.17, 0 | #56606A | 32 | hull |
| Post_Cap_R | post cap | 0.16 × 0.06 × 0.16 | 0.92, 1.17, 0 | #56606A | 32 | hull |
| Leaf_Rail_Top | box | 1.68 × 0.13 × 0.05 | 0, 0.97, 0.03 | #907060 | 36 | hull |
| Leaf_Rail_Mid | box | 1.68 × 0.12 × 0.05 | 0, 0.62, 0.03 | #6A5040 | 36 | hull |
| Leaf_Rail_Bottom | box | 1.68 × 0.13 × 0.05 | 0, 0.28, 0.03 | #907060 | 36 | hull |
| Leaf_Plank_A | plank, chamfered | 0.26 × 0.92 × 0.05 | -0.57, 0.62, -0.02 | #907060 | 36 | hull |
| Leaf_Plank_B | plank, chamfered | 0.26 × 0.92 × 0.05 | -0.19, 0.62, -0.02 | #907060 | 36 | hull |
| Leaf_Plank_C | plank, chamfered | 0.26 × 0.92 × 0.05 | 0.19, 0.62, -0.02 | #907060 | 36 | hull |
| Leaf_Plank_D | plank, chamfered | 0.26 × 0.92 × 0.05 | 0.57, 0.62, -0.02 | #907060 | 36 | hull |
| Leaf_Tin | corrugated tin, ribbed | 0.86 × 0.56 × 0.036 | 0.28, 0.61, 0.08 | #7E8890 + rust paint #A6512A | 60 | hull |
| Leaf_Brace | box | 1.4 × 0.1 × 0.04 | 0, 0.62, 0.13 | #6A5040 | 36 | hull |
| Hinge_1 | strap hinge | 0.1 × 0.12 × 0.08 | -0.82, 0.3, 0.02 | #56606A | 32 | hull |
| Hinge_2 | strap hinge | 0.1 × 0.12 × 0.08 | -0.82, 0.64, 0.02 | #56606A | 32 | hull |
| Hinge_3 | strap hinge | 0.1 × 0.12 × 0.08 | -0.82, 0.98, 0.02 | #56606A | 32 | hull |
| Hinge_Pin_1 | hinge pin | 0.05 × 0.05 × 0.05 | -0.82, 0.3, -0.045 | #8B939C | 16 | hull |
| Hinge_Pin_2 | hinge pin | 0.05 × 0.05 × 0.05 | -0.82, 0.64, -0.045 | #8B939C | 16 | hull |
| Hinge_Pin_3 | hinge pin | 0.05 × 0.05 × 0.05 | -0.82, 0.98, -0.045 | #8B939C | 16 | hull |
| Latch_Bar | latch bar | 0.16 × 0.1 × 0.1 | 0.8, 0.7, 0 | #8B939C | 28 | hull |
| Padlock_Body | padlock body | 0.1 × 0.1 × 0.07 | 0.74, 0.62, -0.06 | #8B939C | 28 | hull |
| Padlock_Shackle | padlock shackle | 0.05 × 0.07 × 0.04 | 0.74, 0.7, -0.06 | #56606A | 16 | hull |
| Latch_Plate | latch backing plate | 0.1 × 0.12 × 0.08 | 0.74, 0.66, -0.11 | #56606A | 28 | hull |
| Kick_Plate_L | tin kick plate | 0.2 × 0.14 × 0.036 | -0.57, 0.2, 0.08 | #7E8890 | 28 | hull |
| Kick_Plate_R | tin kick plate | 0.2 × 0.14 × 0.036 | 0.57, 0.2, 0.08 | #7E8890 | 28 | hull |

## Ink (all hulled parts, class thickness 0.008 m)

- **Ink mesh:** `BaseGate_ink`
- Solidify 0.008 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Class ink thickness from `models/STYLE_BLENDER.md` (base = 0.008 m).
- **Hull manifest:** 25 hull, 0 detail parts (25 rows). Hull: Post_L, Post_R, Post_Cap_L, Post_Cap_R, Leaf_Rail_Top, Leaf_Rail_Mid, Leaf_Rail_Bottom, Leaf_Plank_A, Leaf_Plank_B, Leaf_Plank_C, Leaf_Plank_D, Leaf_Tin, Leaf_Brace, Hinge_1, Hinge_2, Hinge_3, Hinge_Pin_1, Hinge_Pin_2, Hinge_Pin_3, Latch_Bar, Padlock_Body, Padlock_Shackle, Latch_Plate, Kick_Plate_L, Kick_Plate_R. Detail: none.
- Hull rule: every `hull` row has min dimension ≥ 0.020 m (2 × 0.008 m ink + 0.004 m painted core). `detail` rows are only sub-threshold small parts (max dimension ≤ 0.20 m) left as painted detail on their carrier.
- Ink material `ink`: base #2A1C14, roughness 0.95, metallic 0, specular 0.10, emission 0, alpha 1. Vertex colour `Col` (Byte Color, Face Corner): light (1.00, 1.00, 1.00) for d ≥ 0.20, mid (0.80, 0.75, 0.68) for -0.25 ≤ d < 0.20, dark (0.56, 0.46, 0.38) for d < -0.25, d = dot(face normal, normalize(0.4, 0.5, 0.75)).
- Painted material `mat_base-gate`: one 1024 px sRGB atlas, roughness 0.95, metallic 0, specular 0.10, no other maps.

## Collision and use

- Collision box: x -1.00..1.00, y 0.00..1.20, z -0.15..0.15 m — matches Bounds and part-table AABB.
- Game collision rect: `w 2.0 × d 0.3 m`, centred on the piece origin, axis-aligned; built from `data/game/base_pieces.json` (`gate`), not from the mesh. Blocks the player and Hollow/raider movement; `solid: true`.
- Player use: place on a 2 m tile edge for a closed yard gate; game swaps to its open-gate visual for the open state.

## Sheet traps

- "Same fence height" contradicts the game: gate is 1.20 m high, fence is 1.10 m.
- "All pieces snap to 1m grid" — game grid is 2.0 m; footprint comes from `base_pieces.json`.
- Concept labels ("DEFENSE / ENTRY", "Latch interaction", "FRONT") are sheet chrome, not mesh text.
- Hazard paint, padlock rust, plank grain are paint only.
- Do not build the leaf swung open; the leaf is the closed state only.
- Tin sheet and brace sit at different Z planes (tin 0.054..0.090, brace 0.092..0.132) so nothing z-fights; hinges and padlock are hulled (all parts exceed 2 × 0.008 + 0.004 m).
- Tin sheet and brace sit at different Z planes (tin 0.062..0.098, brace 0.110..0.150) so nothing z-fights; hinges, latch plate and padlock are hulled (all parts exceed 2 × 0.008 + 0.004 m).
- Tin sheet and brace sit at different Z planes (tin 0.062..0.098, brace 0.110..0.150) so nothing z-fights; hinges, latch plate and padlock are hulled (all parts exceed 2 × 0.008 + 0.004 m).
- Tin sheet and brace sit at different Z planes (tin 0.062..0.098, brace 0.110..0.150) so nothing z-fights; hinges, latch plate and padlock are hulled (all parts exceed 2 × 0.008 + 0.004 m).
- Tin sheet and brace sit at different Z planes (tin 0.062..0.098, brace 0.110..0.150) so nothing z-fights; hinges, latch plate and padlock are hulled (all parts exceed 2 × 0.008 + 0.004 m).
- Tin sheet and brace sit at different Z planes (tin 0.062..0.098, brace 0.110..0.150) so nothing z-fights; hinges, latch plate and padlock are hulled (all parts exceed 2 × 0.008 + 0.004 m).
- Tin sheet and brace sit at different Z planes (tin 0.062..0.098, brace 0.110..0.150) so nothing z-fights; hinges, latch plate and padlock are hulled (all parts exceed 2 × 0.008 + 0.004 m).
- Tin sheet and brace sit at different Z planes (tin 0.062..0.098, brace 0.110..0.150) so nothing z-fights; hinges, latch plate and padlock are hulled (all parts exceed 2 × 0.008 + 0.004 m).

## Done when

- [ ] Bounds: x -1.00..1.00, y 0.00..1.20, z -0.15..0.15 m
- [ ] Collision box matches Bounds: x -1.00..1.00, y 0.00..1.20, z -0.15..0.15 m
- [ ] Budget: paint tris 840 / cap 1500; ink tris 840; total 1680 / cap 3000; draws 2 / max 2; materials 2 / max 2; atlas 1024 px; GLB < 400 KB
- [ ] Hull manifest: 25 hull, 0 detail parts (see Ink)
