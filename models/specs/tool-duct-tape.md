# tool-duct-tape

- **Ref:** `weapons_sheet.webp` 09 Duct Tape. **Id:** `tool-duct-tape` — **new id, not in `web/model_pack.js` yet**. **File:** `models/tool-duct-tape/tool-duct-tape.glb`.
- **One line:** 11 cm roll of grey duct tape, worn edge, with a short peeled tab.

## Size, grid, origin

- W × D × H (rest pose): 0.11 × 0.11 × 0.055 m (sheet Ø 11 cm). Roll outer Ø 0.11 m, height 0.05 m, core Ø 0.04 m, peeled tab extends to z -0.085.
- No grid footprint (handheld pickup).
- Origin: ground centre, front -Z. **Rest pose: roll lying flat on its side (cylinder axis vertical +Y), peel tab at -Z.** Root node `ToolDuctTape_Root`. Grip point: roll rim (0, 0.03, -0.045); it is a roll, not a gripped tool.

## Parts (painted mesh `ToolDuctTape_Paint`, atlas `mat_tool-duct-tape`)

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris |
|---|---|---|---|---|---|
| Roll_Outer | cylinder Ø0.11 × 0.05 | 0.11 × 0.05 × 0.11 | 0, 0.025, 0 | #7C8480 with #A2AAA4 edge wear paint | 24 |
| Roll_Top | disc Ø0.11 × 0.004 (flat ring via painted core) | 0.11 × 0.004 × 0.11 | 0, 0.052, 0 | #8A928E | 12 |
| Core | cylinder Ø0.04 × 0.056 | 0.04 × 0.056 × 0.04 | 0, 0.026, 0 | #B59E78 | 16 |
| Core_Hole | paint only | — | core top | #3B3F3D | 0 |
| Peel_Tab | box | 0.05 × 0.004 × 0.03 | 0, 0.026, -0.07, rot Y 15° | #7C8480 with #B4B2A6 torn edge paint | 12 |

**Budget:** atlas ≤ 1024 px (512 px fine). Paint tris ≤ 75. Ink tris ≤ paint. Total ≤ 150 (ceilings 6,000 / 20,000; `item` cap 3,000). Draws: 2. GLB < 1.5 MB (aim < 400 KB).

## Ink (all parts)

- One shell `ToolDuctTape_ink`: duplicate of painted mesh, Solidify 0.012 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Material `ink`: #2A1C14, roughness 0.95, metallic 0, specular 0.10, emission 0, alpha 1.
- Vertex colour `Col` (Byte Color, Face Corner): light (1.00, 1.00, 1.00) d ≥ 0.20; mid (0.80, 0.75, 0.68) -0.25 ≤ d < 0.20; dark (0.56, 0.46, 0.38) d < -0.25; d = dot(face normal, normalize(0.4, 0.5, 0.75)).
- Painted material `mat_tool-duct-tape`: one sRGB atlas, roughness 0.95, metallic 0, specular 0.10, no other maps.
- Hand rule: no part exceeds 0.20 m, so none must be hulled by the length rule; hull the roll silhouette. The 0.05 m roll is deep enough for a painted core inside the 0.012 m shell. Coverage ≤ 0.085 m. Overrides `STYLE_BLENDER.md` thickness table.

## Collision and use

- Collision box: 0.11 × 0.055 × 0.17 m, exactly the visible bounds including the peel tab (roll body 0.11 × 0.11 m), centred on the origin (simple box proxy).
- Player use: consumable/craft pickup (repair wraps, barricade tiers, weapon wraps). No held pose needed.

## Sheet traps

- "Origin at grip / center mass" — not used; origin is ground centre, front -Z.
- "Wear via trim + roughness map" — no roughness maps; fabric weave, torn edge and scuffs are atlas paint.
- Labels ("CONSUMABLE / CRAFT", "FRONT", "SIDE", "Ø 11cm", "Silver cloth tape", "Peel tab, worn edge") and the paper backing are sheet chrome, not mesh text.
- Sheet "Scale 1:1 at 100%" and ruler are sheet chrome; game metres only (0.11 m).

## Done when

- [ ] Rest-pose bounds x ±0.055, z −0.085…+0.055, y 0.00–0.055; peel tab at -Z; root `ToolDuctTape_Root`.
- [ ] Paint tris ≤ 75; ink ≤ paint; 2 draws; atlas ≤ 1024; one paint material + `ink`; GLB plain < 1.5 MB; `audit_model.py` passes.
- [ ] `ToolDuctTape_ink` 0.012 m, flipped, rim off, material checks pass; coverage ≤ 0.085 m.
- [ ] No readable text; collision box equals visible bounds.
