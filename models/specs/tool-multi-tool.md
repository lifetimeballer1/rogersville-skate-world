# tool-multi-tool

- **Ref:** `weapons_sheet.webp` 08 Multi-Tool. **Id:** `tool-multi-tool` — **new id, not in `web/model_pack.js` yet**. **File:** `models/tool-multi-tool/tool-multi-tool.glb`.
- **One line:** 11 cm folding multi-tool, closed: steel plier jaws and two worn handles with a folded tool stack.
- **Class:** item
- **Ink thickness:** 0.004 m
- **Size (W × D × H):** 0.04 × 0.11 × 0.024 m
- **Bounds (x, y, z):** x -0.02..0.02, y 0.00..0.024, z -0.055..0.055 m
- **Collision box:** x -0.02..0.02, y 0.00..0.024, z -0.055..0.055 m

## Size, grid, origin

- W × D × H: 0.04 × 0.11 × 0.024 m (header = part-table bounds = collision box = Done-when bounds).
- No grid footprint (handheld pickup).
- Origin: ground centre, front -Z. **Rest pose: lying flat, folded, length along Z, plier jaws at -Z, lanyard loop at +Z.** Root node `ToolMultiTool_Root`. Grip point: (0, 0.012, 0.02) across both handles.
- Folded length 0.11 m (z ±0.055), width 0.04 m (x ±0.02), height 0.024 m; handles 0.018 m wide each.

## Parts (painted meshes `ToolMultiTool_Paint`, one atlas `mat_tool-multi-tool`, 1024 px; hull rule in Ink)

### ToolMultiTool_Paint

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| Handle_L | handle, rounded | 0.018 × 0.022 × 0.07 | -0.011, 0.011, 0.02 | #2E2E2C with #8C949C wear edges paint | 56 | hull |
| Handle_R | handle, rounded | 0.018 × 0.022 × 0.07 | 0.011, 0.011, 0.02 | #2E2E2C with #8C949C wear edges paint | 56 | hull |
| Tool_Stack | folded tool stack | 0.008 × 0.016 × 0.06 | 0, 0.011, 0.02 | #6B6F6A | 36 | detail |
| Plier_Pivot | plier pivot, 8-sided | 0.016 × 0.024 × 0.016 | 0, 0.012, -0.015 | #56606A | 40 | hull |
| Plier_Upper | plier jaw, upper | 0.022 × 0.014 × 0.04 | -0.008, 0.015, -0.035 | #8C949C | 40 | hull |
| Plier_Lower | plier jaw, lower | 0.022 × 0.014 × 0.04 | 0.008, 0.009, -0.035 | #8C949C | 40 | hull |
| Plier_Jaw_Tip | jaw tip | 0.03 × 0.012 × 0.012 | 0, 0.015, -0.049 | #8C949C | 20 | hull |
| Lanyard_Loop | lanyard loop | 0.016 × 0.022 × 0.012 | 0, 0.012, 0.049 | #8C949C | 32 | hull |

## Ink (all hulled parts, class thickness 0.004 m)

- **Ink mesh:** `ToolMultiTool_ink`
- Solidify 0.004 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Class ink thickness from `models/STYLE_BLENDER.md` (item = 0.004 m).
- **Hull manifest:** 7 hull, 1 detail parts (8 rows). Hull: Handle_L, Handle_R, Plier_Pivot, Plier_Upper, Plier_Lower, Plier_Jaw_Tip, Lanyard_Loop. Detail: Tool_Stack.
- Hull rule: every `hull` row has min dimension ≥ 0.012 m (2 × 0.004 m ink + 0.004 m painted core). `detail` rows are only sub-threshold small parts (max dimension ≤ 0.20 m) left as painted detail on their carrier.
- Ink material `ink`: base #2A1C14, roughness 0.95, metallic 0, specular 0.10, emission 0, alpha 1. Vertex colour `Col` (Byte Color, Face Corner): light (1.00, 1.00, 1.00) for d ≥ 0.20, mid (0.80, 0.75, 0.68) for -0.25 ≤ d < 0.20, dark (0.56, 0.46, 0.38) for d < -0.25, d = dot(face normal, normalize(0.4, 0.5, 0.75)).
- Painted material `mat_tool-multi-tool`: one 1024 px sRGB atlas, roughness 0.95, metallic 0, specular 0.10, no other maps.

## Collision and use

- Collision box: x -0.02..0.02, y 0.00..0.024, z -0.055..0.055 m — matches Bounds and part-table AABB.
- Collision: one box matching the visible mesh: 0.04 × 0.11 × 0.024 m centred on the origin. No invisible larger box.
- Player use: repair/tool pickup; held at the grip point in `hand.R`; folded pose only (17 cm open pose is not modelled).

## Sheet traps

- "L 11cm (open 17cm)" — build **folded 0.11 m only**; the open state is a sheet extra the game never shows.
- "Origin at grip / center mass" — not used; origin is ground centre, front -Z.
- "Wear via trim + roughness map" — no roughness maps; wear edges and rust are atlas paint.
- Labels ("UTILITY / CRAFT", "FRONT", "SIDE", "Folded (front)", "Open — pliers, blade, driver, saw") and the paper backing are sheet chrome, not mesh text.
- Folded tool stack is a 0.008 m thick `detail` row between the two handles; handles, pivot, jaws and lanyard loop are hulled (≥ 0.012 m).
- Folded tool stack is a 0.008 m thick `detail` row between the two handles; handles, pivot, jaws and lanyard loop are hulled (≥ 0.012 m).
- Folded tool stack is a 0.008 m thick `detail` row between the two handles; handles, pivot, jaws and lanyard loop are hulled (≥ 0.012 m).
- Folded tool stack is a 0.008 m thick `detail` row between the two handles; handles, pivot, jaws and lanyard loop are hulled (≥ 0.012 m).
- Folded tool stack is a 0.008 m thick `detail` row between the two handles; handles, pivot, jaws and lanyard loop are hulled (≥ 0.012 m).
- Folded tool stack is a 0.008 m thick `detail` row between the two handles; handles, pivot, jaws and lanyard loop are hulled (≥ 0.012 m).

## Done when

- [ ] Bounds: x -0.02..0.02, y 0.00..0.024, z -0.055..0.055 m
- [ ] Collision box matches Bounds: x -0.02..0.02, y 0.00..0.024, z -0.055..0.055 m
- [ ] Budget: paint tris 320 / cap 1500; ink tris 284; total 604 / cap 3000; draws 2 / max 2; materials 2 / max 2; atlas 1024 px; GLB < 400 KB
- [ ] Hull manifest: 7 hull, 1 detail parts (see Ink)
