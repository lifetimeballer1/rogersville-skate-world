# tool-rope-coiled

- **Ref:** `weapons_sheet.webp` 10 Rope — Coiled. **Id:** `tool-rope-coiled` — **new id, not in `web/model_pack.js` yet**. **File:** `models/tool-rope-coiled/tool-rope-coiled.glb`.
- **One line:** 5 m natural-fiber rope coiled to Ø 22 cm with a tied loop, coil bands and a frayed loose end.

## Size, grid, origin

- W × D × H (rest pose): 0.22 × 0.22 × 0.07 m (sheet L 5 m, coil Ø 22 cm). Rope Ø 0.024 m.
- No grid footprint (handheld pickup).
- Origin: ground centre, front -Z. **Rest pose: coil lying flat on the ground (stacked rings, axis vertical +Y), loose frayed end at -Z.** Root node `ToolRopeCoiled_Root`. Grip point: coil centre band (0, 0.04, 0).

## Parts (painted mesh `ToolRopeCoiled_Paint`, atlas `mat_tool-rope-coiled`)

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris |
|---|---|---|---|---|---|
| Loop_Big_A | torus, major Ø0.17, rope Ø0.024, low-poly 8×4 | 0.194 × 0.024 × 0.194 | 0, 0.018, 0 | #B59E78 | 32 |
| Loop_Big_B | torus, major Ø0.17, rope Ø0.024 | 0.194 × 0.024 × 0.194 | 0, 0.044, 0 | #A58E68 | 32 |
| Wrap_Mid | torus, major Ø0.05, rope Ø0.024 | 0.074 × 0.024 × 0.074 | 0, 0.034, 0 | #8B7452 | 24 |
| Tie_Band | box | 0.03 × 0.06 × 0.05 | 0.045, 0.034, 0 | #6B4630 | 12 |
| Loose_End | box | 0.024 × 0.022 × 0.07 | 0, 0.016, -0.085, rot Y -18° | #B59E78 | 12 |
| Fray_Tip | cone Ø0.03 × 0.04 | 0.03 × 0.04 × 0.03 | 0.012, 0.016, -0.115, rot X 90° | #D6C3A3 | 12 |
| Fiber_Twist | paint only | — | all rope surfaces | #8B7452 | 0 |

**Budget:** atlas ≤ 1024 px (512 px fine). Paint tris ≤ 130. Ink tris ≤ paint. Total ≤ 260 (ceilings 6,000 / 20,000; `item` cap 3,000). Draws: 2. GLB < 1.5 MB (aim < 400 KB).

## Ink (all parts)

- One shell `ToolRopeCoiled_ink`: duplicate of painted mesh, Solidify 0.012 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Material `ink`: #2A1C14, roughness 0.95, metallic 0, specular 0.10, emission 0, alpha 1.
- Vertex colour `Col` (Byte Color, Face Corner): light (1.00, 1.00, 1.00) d ≥ 0.20; mid (0.80, 0.75, 0.68) -0.25 ≤ d < 0.20; dark (0.56, 0.46, 0.38) d < -0.25; d = dot(face normal, normalize(0.4, 0.5, 0.75)).
- Painted material `mat_tool-rope-coiled`: one sRGB atlas, roughness 0.95, metallic 0, specular 0.10, no other maps.
- Hand rule: no part exceeds 0.20 m, so none must be hulled by the length rule; hull the coil silhouette. Rope Ø 0.024 m is thick enough for a painted core inside the 0.012 m shell. Coverage ≤ 0.085 m. Overrides `STYLE_BLENDER.md` thickness table.

## Collision and use

- Collision box: 0.22 × 0.07 × 0.22 m, exactly the visible bounds (the loose end stays within the Ø 0.22 m disc), centred on the origin (simple box proxy).
- Player use: utility/craft pickup (climbing, tying, traps, repair wraps). No held pose needed.

## Sheet traps

- "Origin at grip / center mass" — not used; origin is ground centre, front -Z.
- "Wear via trim + roughness map" — no roughness maps; fiber twist and fray are atlas paint/geometry as listed.
- Labels ("UTILITY / CRAFT", "FRONT", "SIDE", "L 5m (coil Ø 22cm)", "Natural fiber, frayed end", "Tied loop, coil") and the paper backing are sheet chrome, not mesh text.
- Sheet "Scale 1:1 at 100%" and ruler are sheet chrome; game metres only (0.22 m coil).

## Done when

- [ ] Rest-pose bounds x ±0.11, z ±0.11, y 0.00–0.07; loose end at -Z; root `ToolRopeCoiled_Root`.
- [ ] Paint tris ≤ 130; ink ≤ paint; 2 draws; atlas ≤ 1024; one paint material + `ink`; GLB plain < 1.5 MB; `audit_model.py` passes.
- [ ] `ToolRopeCoiled_ink` 0.012 m, flipped, rim off, material checks pass; coverage ≤ 0.085 m.
- [ ] No readable text; collision box equals visible bounds.
