# prop-board-stack

- **Ref:** `night_raid_sheet.webp` 10 — Props set dressing (planks / corrugated sheets, bottom right of the panel). **Id:** `prop-board-stack` — **new prop id, not in `web/model_pack.js` yet**. **File:** `models/prop-board-stack/prop-board-stack.glb`.
- **One line:** Stack of weathered planks and two leaning corrugated sheets with a couple of loose boards.
- **Class:** prop
- **Ink thickness:** 0.008 m
- **Size (W × D × H):** 1.60 × 0.60 × 0.70 m
- **Bounds (x, y, z):** x -0.80..0.80, y 0.00..0.70, z -0.30..0.30 m
- **Collision box:** x -0.80..0.80, y 0.00..0.70, z -0.30..0.30 m

## Size, grid, origin

- W × D × H: 1.60 × 0.60 × 0.70 m (header = part-table bounds = collision box = Done-when bounds).
- No grid footprint (yard/road prop).
- Origin: ground centre, front -Z (+Y up; Blender front +Y). Root node `PropBoardStack_Root`.
- 1.60 × 0.60 × 0.70 m: 6 weathered planks (1.60 × 0.036 × 0.44 m) stacked on two bearers, two corrugated sheets stood on edge behind/atop the stack (tops at y 0.70 m), two shims, and one loose board resting on the ground against the front bearer.

## Parts (painted meshes `PropBoardStack_Paint`, one atlas `mat_prop-board-stack`, 1024 px; hull rule in Ink)

### PropBoardStack_Paint

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| Bearer_A | timber bearer, chamfered | 0.08 × 0.08 × 0.48 | -0.5, 0.04, 0.06 | #43332A | 64 | hull |
| Bearer_B | timber bearer, chamfered | 0.08 × 0.08 × 0.48 | 0.5, 0.04, 0.06 | #43332A | 64 | hull |
| Plank_1 | plank, bevelled | 1.6 × 0.036 × 0.44 | 0, 0.098, 0.08 | #8C7A64 | 60 | hull |
| Plank_2 | plank, bevelled | 1.6 × 0.036 × 0.44 | 0, 0.134, 0.08 | #8C7A64 | 60 | hull |
| Plank_3 | plank, bevelled | 1.6 × 0.036 × 0.44 | 0, 0.17, 0.08 | #6B4630 | 60 | hull |
| Plank_4 | plank, bevelled | 1.6 × 0.036 × 0.44 | 0, 0.206, 0.08 | #8C7A64 | 60 | hull |
| Plank_5 | plank, bevelled | 1.6 × 0.036 × 0.44 | 0, 0.242, 0.08 | #8C7A64 | 60 | hull |
| Plank_6 | plank, bevelled | 1.6 × 0.036 × 0.44 | 0, 0.278, 0.08 | #6B4630 | 60 | hull |
| Sheet_A | corrugated sheet, ribbed | 1.3 × 0.46 × 0.036 | 0, 0.47, 0.22 | #7E8890 with #A6512A rust paint | 112 | hull |
| Sheet_Rim_A | sheet folded rim | 1.32 × 0.04 × 0.04 | 0, 0.68, 0.22 | #8E969E | 48 | hull |
| Sheet_B | corrugated sheet, ribbed | 1.2 × 0.4 × 0.036 | 0.06, 0.44, 0.256 | #8C949C with #A6512A rust paint | 112 | hull |
| Sheet_Rim_B | sheet folded rim | 1.22 × 0.04 × 0.04 | 0.06, 0.62, 0.256 | #9AA2AA | 48 | hull |
| Loose_Board | loose board, chamfered | 0.9 × 0.036 × 0.24 | -0.22, 0.018, -0.18 | #8C7A64 | 72 | hull |
| Shim_A | stack shim | 0.4 × 0.036 × 0.16 | -0.3, 0.314, 0.1 | #6B4630 | 40 | hull |
| Shim_B | stack shim | 0.4 × 0.036 × 0.16 | 0.3, 0.314, 0.1 | #6B4630 | 40 | hull |

## Ink (all hulled parts, class thickness 0.008 m)

- **Ink mesh:** `PropBoardStack_ink`
- Solidify 0.008 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Class ink thickness from `models/STYLE_BLENDER.md` (prop = 0.008 m).
- **Hull manifest:** 15 hull, 0 detail parts (15 rows). Hull: Bearer_A, Bearer_B, Plank_1, Plank_2, Plank_3, Plank_4, Plank_5, Plank_6, Sheet_A, Sheet_Rim_A, Sheet_B, Sheet_Rim_B, Loose_Board, Shim_A, Shim_B. Detail: none.
- Hull rule: every `hull` row has min dimension ≥ 0.020 m (2 × 0.008 m ink + 0.004 m painted core). `detail` rows are only sub-threshold small parts (max dimension ≤ 0.20 m) left as painted detail on their carrier.
- Ink material `ink`: base #2A1C14, roughness 0.95, metallic 0, specular 0.10, emission 0, alpha 1. Vertex colour `Col` (Byte Color, Face Corner): light (1.00, 1.00, 1.00) for d ≥ 0.20, mid (0.80, 0.75, 0.68) for -0.25 ≤ d < 0.20, dark (0.56, 0.46, 0.38) for d < -0.25, d = dot(face normal, normalize(0.4, 0.5, 0.75)).
- Painted material `mat_prop-board-stack`: one 1024 px sRGB atlas, roughness 0.95, metallic 0, specular 0.10, no other maps.

## Collision and use

- Collision box: x -0.80..0.80, y 0.00..0.70, z -0.30..0.30 m — matches Bounds and part-table AABB.
- Collision: one box matching the visible mesh: 1.60 × 0.60 × 0.70 m centred on the origin; solid obstacle/cover.
- Player use: yard/road set dressing; solid. Corrugation ridges, rust and nail heads are paint only.

## Sheet traps

- Section 10 gives no dimensions: 1.60 × 0.60 × 0.70 m is this spec's value.
- Corrugated ridges, rust and nail heads are paint only; keep the corrugation to a painted stripe pattern on flat boxes.
- Palette from section 08: weathered wood #8C7A64, wet asphalt #3A4448, rust #B15E3A/#A6512A. No readable text on planks.
- The dry corrugated sheet colours in section 08 (corrugated rust swatch) are paint references, not separate materials.
- Sheets stay inside z ±0.30 (Sheet_A z 0.202..0.238, Sheet_B z 0.238..0.274); the loose board lies at z -0.30..-0.06 on the ground and overlaps the front bearer (not floating).
- Sheets stay inside z ±0.30 (Sheet_A z 0.202..0.238, Sheet_B z 0.238..0.274); the loose board lies at z -0.30..-0.06 on the ground and overlaps the front bearer (not floating).
- Sheets stay inside z ±0.30 (Sheet_A z 0.202..0.238, Sheet_B z 0.238..0.274); the loose board lies at z -0.30..-0.06 on the ground and overlaps the front bearer (not floating).
- Sheets stay inside z ±0.30 (Sheet_A z 0.202..0.238, Sheet_B z 0.238..0.274); the loose board lies at z -0.30..-0.06 on the ground and overlaps the front bearer (not floating).
- Sheets stay inside z ±0.30 (Sheet_A z 0.202..0.238, Sheet_B z 0.238..0.274); the loose board lies at z -0.30..-0.06 on the ground and overlaps the front bearer (not floating).
- Sheets stay inside z ±0.30 (Sheet_A z 0.202..0.238, Sheet_B z 0.238..0.274); the loose board lies at z -0.30..-0.06 on the ground and overlaps the front bearer (not floating).

## Done when

- [ ] Bounds: x -0.80..0.80, y 0.00..0.70, z -0.30..0.30 m
- [ ] Collision box matches Bounds: x -0.80..0.80, y 0.00..0.70, z -0.30..0.30 m
- [ ] Budget: paint tris 960 / cap 4000; ink tris 960; total 1920 / cap 8000; draws 2 / max 2; materials 2 / max 2; atlas 1024 px; GLB < 1024 KB
- [ ] Hull manifest: 15 hull, 0 detail parts (see Ink)
