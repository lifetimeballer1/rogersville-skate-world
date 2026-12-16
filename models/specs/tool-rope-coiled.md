# tool-rope-coiled

- **Ref:** `weapons_sheet.webp` 10 Rope — Coiled. **Id:** `tool-rope-coiled` — **new id, not in `web/model_pack.js` yet**. **File:** `models/tool-rope-coiled/tool-rope-coiled.glb`.
- **One line:** 5 m natural-fiber rope coiled to Ø 22 cm with a tied loop, coil bands and a frayed loose end.
- **Class:** item
- **Ink thickness:** 0.004 m
- **Size (W × D × H):** 0.207 × 0.194 × 0.068 m
- **Bounds (x, y, z):** x -0.104..0.103, y 0.00..0.068, z -0.097..0.097 m
- **Collision box:** x -0.104..0.103, y 0.00..0.068, z -0.097..0.097 m

## Size, grid, origin

- W × D × H: 0.207 × 0.194 × 0.068 m (header = part-table bounds = collision box = Done-when bounds).
- No grid footprint (handheld pickup).
- Origin: ground centre, front -Z. **Rest pose: coil lying flat, loose end to +X.** Root node `ToolRopeCoiled_Root`. Grip point: (0, 0.034, 0) at the tie band.
- Coil Ø0.194 m (rope Ø0.024 m), 3 stacked loops, height 0.068 m; loose end and frayed tip reach x +0.103; bbox 0.207 × 0.194 × 0.068 m.

## Parts (painted meshes `ToolRopeCoiled_Paint`, one atlas `mat_tool-rope-coiled`, 1024 px; hull rule in Ink)

### ToolRopeCoiled_Paint

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| Loop_Big_A | rope coil loop, torus 8×6 | 0.194 × 0.024 × 0.194 | -0.007, 0.016, 0 | #B59E78 | 72 | hull |
| Loop_Big_B | rope coil loop, torus 8×6 | 0.194 × 0.024 × 0.194 | -0.007, 0.042, 0 | #A58E68 | 72 | hull |
| Loop_Big_C | rope coil loop, torus 8×6 | 0.194 × 0.024 × 0.194 | -0.007, 0.056, 0 | #B59E78 | 72 | hull |
| Wrap_Mid | centre wrap, torus 8×6 | 0.074 × 0.024 × 0.074 | -0.007, 0.034, 0 | #8B7452 | 56 | hull |
| Tie_Band | tie band | 0.036 × 0.062 × 0.05 | 0.038, 0.031, 0 | #6B4630 | 44 | hull |
| Loose_End | loose rope end, 8-sided | 0.09 × 0.022 × 0.022 | 0.058, 0.016, 0 | #B59E78 | 40 | hull |
| Fray_Tip | frayed tip, 8-sided | 0.03 × 0.03 × 0.03 | 0.088, 0.016, 0 | #D6C3A3 | 32 | hull |

## Ink (all hulled parts, class thickness 0.004 m)

- **Ink mesh:** `ToolRopeCoiled_ink`
- Solidify 0.004 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Class ink thickness from `models/STYLE_BLENDER.md` (item = 0.004 m).
- **Hull manifest:** 7 hull, 0 detail parts (7 rows). Hull: Loop_Big_A, Loop_Big_B, Loop_Big_C, Wrap_Mid, Tie_Band, Loose_End, Fray_Tip. Detail: none.
- Hull rule: every `hull` row has min dimension ≥ 0.012 m (2 × 0.004 m ink + 0.004 m painted core). `detail` rows are only sub-threshold small parts (max dimension ≤ 0.20 m) left as painted detail on their carrier.
- Ink material `ink`: base #2A1C14, roughness 0.95, metallic 0, specular 0.10, emission 0, alpha 1. Vertex colour `Col` (Byte Color, Face Corner): light (1.00, 1.00, 1.00) for d ≥ 0.20, mid (0.80, 0.75, 0.68) for -0.25 ≤ d < 0.20, dark (0.56, 0.46, 0.38) for d < -0.25, d = dot(face normal, normalize(0.4, 0.5, 0.75)).
- Painted material `mat_tool-rope-coiled`: one 1024 px sRGB atlas, roughness 0.95, metallic 0, specular 0.10, no other maps.

## Collision and use

- Collision box: x -0.104..0.103, y 0.00..0.068, z -0.097..0.097 m — matches Bounds and part-table AABB.
- Collision: one box matching the visible mesh: 0.207 × 0.194 × 0.068 m centred on the origin. No invisible larger box.
- Player use: crafting/tool pickup; held at the tie band in `hand.R`.

## Sheet traps

- "Origin at grip / center mass" — not used; origin is ground centre, front -Z.
- "Wear via trim + roughness map" — no roughness maps; fiber twist and fray are atlas paint/geometry as listed.
- Labels ("UTILITY / CRAFT", "FRONT", "SIDE", "L 5m (coil Ø 22cm)", "Natural fiber, frayed end", "Tied loop, coil") and the paper backing are sheet chrome, not mesh text.
- Sheet "Scale 1:1 at 100%" and ruler are sheet chrome; game metres only (0.22 m coil).
- Rope Ø0.024 m is hulled (above the 0.012 m item minimum at 0.004 m ink); frayed tip ends at x +0.103 (inside the stated bbox, not -0.135).
- Rope Ø0.024 m is hulled (above the 0.012 m item minimum at 0.004 m ink); frayed tip ends at x +0.103 (inside the stated bbox, not -0.135).
- Rope Ø0.024 m is hulled (above the 0.012 m item minimum at 0.004 m ink); frayed tip ends at x +0.103 (inside the stated bbox, not -0.135).
- Rope Ø0.024 m is hulled (above the 0.012 m item minimum at 0.004 m ink); frayed tip ends at x +0.103 (inside the stated bbox, not -0.135).
- Rope Ø0.024 m is hulled (above the 0.012 m item minimum at 0.004 m ink); frayed tip ends at x +0.103 (inside the stated bbox, not -0.135).
- Rope Ø0.024 m is hulled (above the 0.012 m item minimum at 0.004 m ink); frayed tip ends at x +0.103 (inside the stated bbox, not -0.135).

## Done when

- [ ] Bounds: x -0.104..0.103, y 0.00..0.068, z -0.097..0.097 m
- [ ] Collision box matches Bounds: x -0.104..0.103, y 0.00..0.068, z -0.097..0.097 m
- [ ] Budget: paint tris 388 / cap 1500; ink tris 388; total 776 / cap 3000; draws 2 / max 2; materials 2 / max 2; atlas 1024 px; GLB < 400 KB
- [ ] Hull manifest: 7 hull, 0 detail parts (see Ink)
