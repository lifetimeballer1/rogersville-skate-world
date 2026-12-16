# base-fence

- **Ref:** `base_pieces_sheet.webp` 01 Fence. **Id:** `base-fence` (game type `fence`, `MODEL_IDS.base.fence`). **File:** `models/base-fence/base-fence.glb` (replaces the old GLB).
- **One line:** 2 m scrap-and-wire fence panel: two weathered posts, three rails, corrugated patch, chain-link wires.
- **Class:** base
- **Ink thickness:** 0.008 m
- **Size (W × D × H):** 2.04 × 0.30 × 1.10 m
- **Bounds (x, y, z):** x -1.02..1.02, y 0.00..1.10, z -0.15..0.15 m
- **Collision box:** x -1.02..1.02, y 0.00..1.10, z -0.15..0.15 m

## Size, grid, origin

- W × D × H: 2.04 × 0.30 × 1.10 m (header = part-table bounds = collision box = Done-when bounds).
- 2 m grid: `data/game/base_pieces.json` footprint is `w: 2, d: 0.3`. That rect is the collision footprint; it covers one tile edge on the 2 m grid (1 × 1 tile, snapped to 0.5 m quarter-cells). The sheet's "1 m grid" and "3m segment" do not apply.
- Origin: ground centre, front -Z (+Y up; Blender front +Y). Root node `BaseFence_Root`.
- Visible mesh fills 2.00 × 0.30 × 1.10 m: posts reach x ±1.00, rails/corrugated reach z ±0.086, post caps top at 1.10 m. Wires are 0.022 m bars (above the 0.020 m base-piece hull minimum).

## Parts (painted meshes `BaseFence_Paint`, one atlas `mat_base-fence`, 1024 px; hull rule in Ink)

### BaseFence_Paint

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| Post_L | box, chamfered | 0.14 × 1.1 × 0.14 | -0.93, 0.55, 0 | #6A5040 | 48 | hull |
| Post_R | box, chamfered | 0.14 × 1.1 × 0.14 | 0.93, 0.55, 0 | #6A5040 | 48 | hull |
| Post_Cap_L | post cap | 0.18 × 0.05 × 0.18 | -0.93, 1.075, 0 | #907060 | 36 | hull |
| Post_Cap_R | post cap | 0.18 × 0.05 × 0.18 | 0.93, 1.075, 0 | #907060 | 36 | hull |
| Rail_Top | box | 1.72 × 0.12 × 0.06 | 0, 0.93, 0.02 | #907060 | 36 | hull |
| Rail_Mid | box | 1.72 × 0.12 × 0.06 | 0, 0.63, 0.02 | #6A5040 | 36 | hull |
| Rail_Bottom | box | 1.72 × 0.12 × 0.06 | 0, 0.34, 0.02 | #907060 | 36 | hull |
| Corrugated | corrugated sheet, ribbed | 1 × 0.66 × 0.036 | 0.32, 0.64, 0.068 | #7E8890 + #A6512A rust paint | 96 | hull |
| Wire_Row_1 | wire, 6-sided | 0.76 × 0.022 × 0.022 | -0.52, 0.82, 0.06 | #8B939C | 24 | hull |
| Wire_Row_2 | wire, 6-sided | 0.76 × 0.022 × 0.022 | -0.52, 0.68, 0.06 | #8B939C | 24 | hull |
| Wire_Row_3 | wire, 6-sided | 0.76 × 0.022 × 0.022 | -0.52, 0.54, 0.06 | #8B939C | 24 | hull |
| Wire_Row_4 | wire, 6-sided | 0.76 × 0.022 × 0.022 | -0.52, 0.42, 0.06 | #8B939C | 24 | hull |
| Wire_Post_A | wire, 6-sided | 0.022 × 0.62 × 0.022 | -0.82, 0.62, 0.06 | #8B939C | 24 | hull |
| Wire_Post_B | wire, 6-sided | 0.022 × 0.62 × 0.022 | -0.22, 0.62, 0.06 | #8B939C | 24 | hull |
| Moss_Foot | moss clump, low | 0.14 × 0.06 × 0.16 | -0.93, 0.03, 0 | #5A7830 | 36 | hull |
| Foot_Plate_L | iron ground plate | 0.2 × 0.04 × 0.3 | -0.9, 0.02, 0 | #56606A | 28 | hull |
| Foot_Plate_R | iron ground plate | 0.2 × 0.04 × 0.3 | 0.9, 0.02, 0 | #56606A | 28 | hull |

## Ink (all hulled parts, class thickness 0.008 m)

- **Ink mesh:** `BaseFence_ink`
- Solidify 0.008 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Class ink thickness from `models/STYLE_BLENDER.md` (base = 0.008 m).
- **Hull manifest:** 17 hull, 0 detail parts (17 rows). Hull: Post_L, Post_R, Post_Cap_L, Post_Cap_R, Rail_Top, Rail_Mid, Rail_Bottom, Corrugated, Wire_Row_1, Wire_Row_2, Wire_Row_3, Wire_Row_4, Wire_Post_A, Wire_Post_B, Moss_Foot, Foot_Plate_L, Foot_Plate_R. Detail: none.
- Hull rule: every `hull` row has min dimension ≥ 0.020 m (2 × 0.008 m ink + 0.004 m painted core). `detail` rows are only sub-threshold small parts (max dimension ≤ 0.20 m) left as painted detail on their carrier.
- Ink material `ink`: base #2A1C14, roughness 0.95, metallic 0, specular 0.10, emission 0, alpha 1. Vertex colour `Col` (Byte Color, Face Corner): light (1.00, 1.00, 1.00) for d ≥ 0.20, mid (0.80, 0.75, 0.68) for -0.25 ≤ d < 0.20, dark (0.56, 0.46, 0.38) for d < -0.25, d = dot(face normal, normalize(0.4, 0.5, 0.75)).
- Painted material `mat_base-fence`: one 1024 px sRGB atlas, roughness 0.95, metallic 0, specular 0.10, no other maps.

## Collision and use

- Collision box: x -1.02..1.02, y 0.00..1.10, z -0.15..0.15 m — matches Bounds and part-table AABB.
- Game collision rect: `w 2.0 × d 0.3 m`, centred on the piece origin, axis-aligned; game builds it from `data/game/base_pieces.json` (`web/base.js` footprint), not from the mesh. Mesh stays inside it (no invisible larger footprint). Blocks the player and Hollow/raider movement; `solid: true`.
- Player use: place on a 2 m tile edge to close a yard line. Opening a fence is not supported; remove or upgrade the piece.

## Sheet traps

- "3m segment, snaps to grid" contradicts the game: fence is 2.0 m wide (`base_pieces.json w=2`).
- "All pieces snap to 1m grid" is wrong: game grid is 2.0 m (`BASE_GRID_M`), footprints come from `base_pieces.json`.
- Header/footer concept text ("GRID ICONS", "DEFENSE / WALL", "Tier language", "DO NOT USE FINAL TEXTURES") is sheet chrome, never mesh text.
- Hazard stripe, rust streaks, moss patches, wire ties are paint, not geometry.
- Wire rows and verticals are 0.022 m thick so each keeps a 6 mm painted core inside the 0.008 m base-piece ink; corrugated sheet is 0.036 m thick (not 0.03 m) and sits proud of the rails at z 0.05..0.086.
- Wire rows and verticals are 0.022 m thick so each keeps a 6 mm painted core inside the 0.008 m base-piece ink; corrugated sheet is 0.036 m thick (not 0.03 m) and sits proud of the rails at z 0.05..0.086.
- Wire rows and verticals are 0.022 m thick so each keeps a 6 mm painted core inside the 0.008 m base-piece ink; corrugated sheet is 0.036 m thick (not 0.03 m) and sits proud of the rails at z 0.05..0.086.
- Wire rows and verticals are 0.022 m thick so each keeps a 6 mm painted core inside the 0.008 m base-piece ink; corrugated sheet is 0.036 m thick (not 0.03 m) and sits proud of the rails at z 0.05..0.086.
- Wire rows and verticals are 0.022 m thick so each keeps a 6 mm painted core inside the 0.008 m base-piece ink; corrugated sheet is 0.036 m thick (not 0.03 m) and sits proud of the rails at z 0.05..0.086.
- Wire rows and verticals are 0.022 m thick so each keeps a 6 mm painted core inside the 0.008 m base-piece ink; corrugated sheet is 0.036 m thick (not 0.03 m) and sits proud of the rails at z 0.05..0.086.
- Wire rows and verticals are 0.022 m thick so each keeps a 6 mm painted core inside the 0.008 m base-piece ink; corrugated sheet is 0.036 m thick (not 0.03 m) and sits proud of the rails at z 0.05..0.086.
- Wire rows and verticals are 0.022 m thick so each keeps a 6 mm painted core inside the 0.008 m base-piece ink; corrugated sheet is 0.036 m thick (not 0.03 m) and sits proud of the rails at z 0.05..0.086.

## Done when

- [ ] Bounds: x -1.02..1.02, y 0.00..1.10, z -0.15..0.15 m
- [ ] Collision box matches Bounds: x -1.02..1.02, y 0.00..1.10, z -0.15..0.15 m
- [ ] Budget: paint tris 608 / cap 1500; ink tris 608; total 1216 / cap 3000; draws 2 / max 2; materials 2 / max 2; atlas 1024 px; GLB < 400 KB
- [ ] Hull manifest: 17 hull, 0 detail parts (see Ink)
