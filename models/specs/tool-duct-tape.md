# tool-duct-tape

- **Ref:** `weapons_sheet.webp` 09 Duct Tape. **Id:** `tool-duct-tape` — **new id, not in `web/model_pack.js` yet**. **File:** `models/tool-duct-tape/tool-duct-tape.glb`.
- **One line:** 11 cm roll of grey duct tape, worn edge, with a short peeled tab.
- **Class:** item
- **Ink thickness:** 0.004 m
- **Size (W × D × H):** 0.112 × 0.129 × 0.054 m
- **Bounds (x, y, z):** x -0.056..0.056, y 0.00..0.054, z -0.064..0.065 m
- **Collision box:** x -0.056..0.056, y 0.00..0.054, z -0.064..0.065 m

## Size, grid, origin

- W × D × H: 0.112 × 0.129 × 0.054 m (header = part-table bounds = collision box = Done-when bounds).
- No grid footprint (handheld pickup).
- Origin: ground centre, front -Z. **Rest pose: roll standing on its base, peeled tab at -Z.** Root node `ToolDuctTape_Root`. Grip point: (0, 0.03, 0) at the roll centre.
- Roll outer Ø0.11 m, height 0.054 m, core Ø0.04 m; peeled tab extends to z -0.064; bbox 0.112 × 0.128 × 0.054 m.

## Parts (painted meshes `ToolDuctTape_Paint`, one atlas `mat_tool-duct-tape`, 1024 px; hull rule in Ink)

### ToolDuctTape_Paint

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| Roll_Outer | tape roll, 24-sided | 0.11 × 0.048 × 0.11 | 0, 0.024, 0.009 | #7C8480 with #A2AAA4 edge wear paint | 160 | hull |
| Roll_Top | tape top lip, 24-sided | 0.11 × 0.01 × 0.11 | 0, 0.049, 0.009 | #8A928E | 72 | detail |
| Core | cardboard core, 8-sided | 0.04 × 0.052 × 0.04 | 0, 0.026, 0.009 | #B59E78 | 88 | hull |
| Roll_Base_Ring | tape base rim, 24-sided | 0.112 × 0.012 × 0.112 | 0, 0.006, 0.009 | #6E7672 | 56 | hull |
| Tape_Edge | tape edge rim, 24-sided | 0.112 × 0.012 × 0.112 | 0, 0.04, 0.009 | #8A928E | 56 | hull |
| Peel_Tab | peeled tape tab | 0.05 × 0.01 × 0.03 | 0, 0.024, -0.049 | #7C8480 with #B4B2A6 torn edge paint | 40 | detail |

## Ink (all hulled parts, class thickness 0.004 m)

- **Ink mesh:** `ToolDuctTape_ink`
- Solidify 0.004 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Class ink thickness from `models/STYLE_BLENDER.md` (item = 0.004 m).
- **Hull manifest:** 4 hull, 2 detail parts (6 rows). Hull: Roll_Outer, Core, Roll_Base_Ring, Tape_Edge. Detail: Roll_Top, Peel_Tab.
- Hull rule: every `hull` row has min dimension ≥ 0.012 m (2 × 0.004 m ink + 0.004 m painted core). `detail` rows are only sub-threshold small parts (max dimension ≤ 0.20 m) left as painted detail on their carrier.
- Ink material `ink`: base #2A1C14, roughness 0.95, metallic 0, specular 0.10, emission 0, alpha 1. Vertex colour `Col` (Byte Color, Face Corner): light (1.00, 1.00, 1.00) for d ≥ 0.20, mid (0.80, 0.75, 0.68) for -0.25 ≤ d < 0.20, dark (0.56, 0.46, 0.38) for d < -0.25, d = dot(face normal, normalize(0.4, 0.5, 0.75)).
- Painted material `mat_tool-duct-tape`: one 1024 px sRGB atlas, roughness 0.95, metallic 0, specular 0.10, no other maps.

## Collision and use

- Collision box: x -0.056..0.056, y 0.00..0.054, z -0.064..0.065 m — matches Bounds and part-table AABB.
- Collision: one box matching the visible mesh: 0.112 × 0.128 × 0.054 m centred on the origin. No invisible larger box.
- Player use: crafting/tool pickup; held at the roll centre in `hand.R`.

## Sheet traps

- "Origin at grip / center mass" — not used; origin is ground centre, front -Z.
- "Wear via trim + roughness map" — no roughness maps; fabric weave, torn edge and scuffs are atlas paint.
- Labels ("CONSUMABLE / CRAFT", "FRONT", "SIDE", "Ø 11cm", "Silver cloth tape", "Peel tab, worn edge") and the paper backing are sheet chrome, not mesh text.
- Sheet "Scale 1:1 at 100%" and ruler are sheet chrome; game metres only (0.11 m).
- Core bottom is at y 0.000 (not -0.002); peeled tab reaches z -0.064 (inside the stated bbox); roll top lip and peel tab are 0.010 m thick `detail` rows on the roll carrier.
- Core bottom is at y 0.000 (not -0.002); peeled tab reaches z -0.064 (inside the stated bbox); roll top lip and peel tab are 0.010 m thick `detail` rows on the roll carrier.
- Core bottom is at y 0.000 (not -0.002); peeled tab reaches z -0.064 (inside the stated bbox); roll top lip and peel tab are 0.010 m thick `detail` rows on the roll carrier.
- Core bottom is at y 0.000 (not -0.002); peeled tab reaches z -0.064 (inside the stated bbox); roll top lip and peel tab are 0.010 m thick `detail` rows on the roll carrier.
- Core bottom is at y 0.000 (not -0.002); peeled tab reaches z -0.064 (inside the stated bbox); roll top lip and peel tab are 0.010 m thick `detail` rows on the roll carrier.
- Core bottom is at y 0.000 (not -0.002); peeled tab reaches z -0.064 (inside the stated bbox); roll top lip and peel tab are 0.010 m thick `detail` rows on the roll carrier.

## Done when

- [ ] Bounds: x -0.056..0.056, y 0.00..0.054, z -0.064..0.065 m
- [ ] Collision box matches Bounds: x -0.056..0.056, y 0.00..0.054, z -0.064..0.065 m
- [ ] Budget: paint tris 472 / cap 1500; ink tris 360; total 832 / cap 3000; draws 2 / max 2; materials 2 / max 2; atlas 1024 px; GLB < 400 KB
- [ ] Hull manifest: 4 hull, 2 detail parts (see Ink)
