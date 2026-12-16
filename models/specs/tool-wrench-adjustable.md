# tool-wrench-adjustable

- **Ref:** `weapons_sheet.webp` 06 Wrench — Adjustable. **Id:** `tool-wrench-adjustable` — **new id, not in `web/model_pack.js` yet**. **File:** `models/tool-wrench-adjustable/tool-wrench-adjustable.glb`.
- **One line:** 20 cm adjustable wrench: pitted steel jaw, knurled adjust wheel, hole in the handle end.

## Size, grid, origin

- W × D × H (rest pose): 0.07 × 0.20 × 0.02 m (sheet L 20 cm).
- No grid footprint (handheld pickup).
- Origin: ground centre, front -Z. **Rest pose: lying flat, length along Z, jaws at -Z, handle hole at +Z.** Root node `ToolWrenchAdjustable_Root`. Grip point: (0, 0.012, 0.04) on the handle.

## Parts (painted mesh `ToolWrenchAdjustable_Paint`, atlas `mat_tool-wrench-adjustable`)

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris |
|---|---|---|---|---|---|
| Handle | box | 0.024 × 0.014 × 0.16 | 0, 0.008, 0.02 | #8C949C with #6E3320 pitting paint | 12 |
| Handle_End | box | 0.032 × 0.014 × 0.04 | 0, 0.008, 0.08 | #6B6F6A | 12 |
| Head_Body | box | 0.05 × 0.016 × 0.05 | -0.004, 0.009, -0.055 | #8C949C | 12 |
| Jaw_Fixed | box | 0.02 × 0.016 × 0.045 | -0.022, 0.009, -0.075 | #6B6F6A | 12 |
| Jaw_Slide | box | 0.02 × 0.016 × 0.035 | 0.012, 0.009, -0.078 | #6B6F6A | 12 |
| Adjust_Wheel | cylinder Ø0.018 × 0.022, axis X | 0.022 × 0.018 × 0.018 | 0.0, 0.016, -0.04 | #56606A | 12 |
| Handle_Hole | paint only | — | handle end | #43332A | 0 |

**Budget:** atlas ≤ 1024 px (512 px fine). Paint tris ≤ 80. Ink tris ≤ paint. Total ≤ 160 (ceilings 6,000 / 20,000; `item` cap 3,000). Draws: 2. GLB < 1.5 MB (aim < 400 KB).

## Ink (all parts)

- One shell `ToolWrenchAdjustable_ink`: duplicate of painted mesh, Solidify 0.012 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Material `ink`: #2A1C14, roughness 0.95, metallic 0, specular 0.10, emission 0, alpha 1.
- Vertex colour `Col` (Byte Color, Face Corner): light (1.00, 1.00, 1.00) d ≥ 0.20; mid (0.80, 0.75, 0.68) -0.25 ≤ d < 0.20; dark (0.56, 0.46, 0.38) d < -0.25; d = dot(face normal, normalize(0.4, 0.5, 0.75)).
- Painted material `mat_tool-wrench-adjustable`: one sRGB atlas, roughness 0.95, metallic 0, specular 0.10, no other maps.
- Hand rule: the handle is 0.16 m and the whole tool 0.20 m — **no part exceeds 0.20 m, so no part must be hulled by the length rule**; hull the whole tool anyway as one silhouette (the 0.20 m length still reads). **Make the handle 0.016 m thick and the head 0.018 m thick (paint surfaces at ±0.008–0.009 m) so the painted core survives the 0.012 m ink expansion.** Coverage ≤ 0.085 m. Overrides `STYLE_BLENDER.md` thickness table.

## Collision and use

- Collision box: 0.07 × 0.02 × 0.20 m, exactly the visible bounds, centred on the origin (simple box proxy).
- Player use: repair/craft tool pickup (fixes workbench, vehicles, base pieces through the crafting UI); held in the right hand at the grip point.

## Sheet traps

- "Origin at grip / center mass" is not used; origin is ground centre, front -Z; grip point is a number in this spec.
- "Wear via trim + roughness map" — no roughness maps; pitting and rust are atlas paint.
- Labels ("TOOL / REPAIR", "FRONT", "SIDE", "L 20cm", "Knurled adjust wheel", "Pitted steel") and the paper backing are sheet chrome, not mesh.
- Sheet "Scale 1:1 at 100%" and ruler are sheet chrome; game metres only (0.20 m).

## Done when

- [ ] Rest-pose bounds x ±0.035, y 0.00–0.02, z ±0.10; jaws at -Z; root `ToolWrenchAdjustable_Root`.
- [ ] Paint tris ≤ 80; ink ≤ paint; 2 draws; atlas ≤ 1024; one paint material + `ink`; GLB plain < 1.5 MB; `audit_model.py` passes.
- [ ] `ToolWrenchAdjustable_ink` 0.012 m, flipped, rim off, material checks pass; coverage ≤ 0.085 m.
- [ ] No readable text; collision box equals visible bounds.
