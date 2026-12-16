# tool-multi-tool

- **Ref:** `weapons_sheet.webp` 08 Multi-Tool. **Id:** `tool-multi-tool` — **new id, not in `web/model_pack.js` yet**. **File:** `models/tool-multi-tool/tool-multi-tool.glb`.
- **One line:** 11 cm folding multi-tool, closed: steel plier jaws and two worn handles with a folded tool stack.

## Size, grid, origin

- W × D × H (rest pose, folded): 0.04 × 0.11 × 0.024 m (sheet L 11 cm folded; 17 cm open is **not** modelled — one folded pose only).
- No grid footprint (handheld pickup).
- Origin: ground centre, front -Z. **Rest pose: lying flat on its side, length along Z, plier jaws at -Z, handle butt at +Z.** Root node `ToolMultiTool_Root`. Grip point: (0, 0.012, 0.02).

## Parts (painted mesh `ToolMultiTool_Paint`, atlas `mat_tool-multi-tool`)

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris |
|---|---|---|---|---|---|
| Plier_Upper | box, tapered | 0.022 × 0.01 × 0.05 | -0.008, 0.014, -0.03 | #8C949C | 12 |
| Plier_Lower | box, tapered | 0.022 × 0.01 × 0.05 | 0.008, 0.010, -0.03 | #8C949C | 12 |
| Plier_Pivot | cylinder Ø0.016 × 0.024 | 0.016 × 0.024 × 0.016 | 0, 0.012, -0.005 | #56606A | 12 |
| Handle_L | box, rounded | 0.018 × 0.022 × 0.085 | -0.011, 0.012, 0.03 | #2E2E2C with #8C949C wear edges paint | 12 |
| Handle_R | box, rounded | 0.018 × 0.022 × 0.085 | 0.011, 0.012, 0.03 | #2E2E2C with #8C949C wear edges paint | 12 |
| Tool_Stack | box | 0.006 × 0.016 × 0.06 | 0, 0.012, 0.04 | #6B6F6A | 12 |
| Lanyard_Loop | box | 0.016 × 0.022 × 0.012 | 0, 0.012, 0.088 | #8C949C | 12 |

**Budget:** atlas ≤ 1024 px (512 px fine). Paint tris ≤ 80. Ink tris ≤ paint. Total ≤ 160 (ceilings 6,000 / 20,000; `item` cap 3,000). Draws: 2. GLB < 1.5 MB (aim < 400 KB).

## Ink (all parts)

- One shell `ToolMultiTool_ink`: duplicate of painted mesh, Solidify 0.012 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Material `ink`: #2A1C14, roughness 0.95, metallic 0, specular 0.10, emission 0, alpha 1.
- Vertex colour `Col` (Byte Color, Face Corner): light (1.00, 1.00, 1.00) d ≥ 0.20; mid (0.80, 0.75, 0.68) -0.25 ≤ d < 0.20; dark (0.56, 0.46, 0.38) d < -0.25; d = dot(face normal, normalize(0.4, 0.5, 0.75)).
- Painted material `mat_tool-multi-tool`: one sRGB atlas, roughness 0.95, metallic 0, specular 0.10, no other maps.
- Hand rule: no part exceeds 0.20 m, so none must be hulled by the length rule; hull the folded silhouette. **Handles are 0.022 m thick and 0.018 m wide; widen each handle to 0.020 m and keep the 0.022 m thickness so a painted core survives the 0.012 m ink expansion.** Coverage ≤ 0.085 m. Overrides `STYLE_BLENDER.md` thickness table.

## Collision and use

- Collision box: 0.04 × 0.024 × 0.11 m, exactly the visible bounds, centred on the origin (simple box proxy).
- Player use: craft/utility tool pickup. One pose only (closed); the game does not open it, so do not model the 17 cm open state.

## Sheet traps

- "L 11cm (open 17cm)" — build **folded 0.11 m only**; the open state is a sheet extra the game never shows.
- "Origin at grip / center mass" — not used; origin is ground centre, front -Z.
- "Wear via trim + roughness map" — no roughness maps; wear edges and rust are atlas paint.
- Labels ("UTILITY / CRAFT", "FRONT", "SIDE", "Folded (front)", "Open — pliers, blade, driver, saw") and the paper backing are sheet chrome, not mesh text.

## Done when

- [ ] Rest-pose bounds x ±0.02, y 0.00–0.024, z ±0.055; plier jaws at -Z; root `ToolMultiTool_Root`.
- [ ] Paint tris ≤ 80; ink ≤ paint; 2 draws; atlas ≤ 1024; one paint material + `ink`; GLB plain < 1.5 MB; `audit_model.py` passes.
- [ ] `ToolMultiTool_ink` 0.012 m, flipped, rim off, material checks pass; coverage ≤ 0.085 m.
- [ ] No readable text; collision box equals visible bounds.
