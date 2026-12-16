# tool-wrench-adjustable

- **Ref:** `weapons_sheet.webp` 06 Wrench — Adjustable. **Id:** `tool-wrench-adjustable` — **new id, not in `web/model_pack.js` yet**. **File:** `models/tool-wrench-adjustable/tool-wrench-adjustable.glb`.
- **One line:** 20 cm adjustable wrench: pitted steel jaw, knurled adjust wheel, hole in the handle end.
- **Class:** item
- **Ink thickness:** 0.004 m
- **Size (W × D × H):** 0.07 × 0.20 × 0.016 m
- **Bounds (x, y, z):** x -0.035..0.035, y 0.00..0.016, z -0.10..0.10 m
- **Collision box:** x -0.035..0.035, y 0.00..0.016, z -0.10..0.10 m

## Size, grid, origin

- W × D × H: 0.07 × 0.20 × 0.016 m (header = part-table bounds = collision box = Done-when bounds).
- No grid footprint (handheld pickup).
- Origin: ground centre, front -Z. **Rest pose: lying flat, length along Z, jaws at -Z, handle end at +Z.** Root node `ToolWrenchAdjustable_Root`. Grip point: (0, 0.01, 0.05) on the handle.
- Length 0.20 m (z ±0.10), width 0.07 m (x ±0.035), height 0.016 m; handle 0.024 × 0.014 m, head 0.05 × 0.016 m.

## Parts (painted meshes `ToolWrenchAdjustable_Paint`, one atlas `mat_tool-wrench-adjustable`, 1024 px; hull rule in Ink)

### ToolWrenchAdjustable_Paint

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| Handle | handle, bevelled | 0.024 × 0.014 × 0.16 | 0, 0.007, 0.02 | #8C949C with #6E3320 pitting paint | 64 | hull |
| Handle_End | handle end | 0.032 × 0.016 × 0.04 | 0, 0.008, 0.08 | #6B6F6A | 44 | hull |
| Head_Body | head body, bevelled | 0.05 × 0.016 × 0.05 | 0, 0.008, -0.055 | #8C949C | 56 | hull |
| Head_Neck | head neck | 0.036 × 0.016 × 0.024 | 0, 0.008, -0.02 | #8C949C | 36 | hull |
| Jaw_Fixed | fixed jaw | 0.02 × 0.016 × 0.045 | -0.025, 0.008, -0.077 | #6B6F6A | 40 | hull |
| Jaw_Slide | sliding jaw | 0.02 × 0.016 × 0.035 | 0.025, 0.008, -0.077 | #6B6F6A | 40 | hull |
| Adjust_Wheel | adjust wheel, 8-sided, axis X | 0.024 × 0.016 × 0.016 | -0.015, 0.008, -0.04 | #56606A | 44 | hull |

## Ink (all hulled parts, class thickness 0.004 m)

- **Ink mesh:** `ToolWrenchAdjustable_ink`
- Solidify 0.004 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Class ink thickness from `models/STYLE_BLENDER.md` (item = 0.004 m).
- **Hull manifest:** 7 hull, 0 detail parts (7 rows). Hull: Handle, Handle_End, Head_Body, Head_Neck, Jaw_Fixed, Jaw_Slide, Adjust_Wheel. Detail: none.
- Hull rule: every `hull` row has min dimension ≥ 0.012 m (2 × 0.004 m ink + 0.004 m painted core). `detail` rows are only sub-threshold small parts (max dimension ≤ 0.20 m) left as painted detail on their carrier.
- Ink material `ink`: base #2A1C14, roughness 0.95, metallic 0, specular 0.10, emission 0, alpha 1. Vertex colour `Col` (Byte Color, Face Corner): light (1.00, 1.00, 1.00) for d ≥ 0.20, mid (0.80, 0.75, 0.68) for -0.25 ≤ d < 0.20, dark (0.56, 0.46, 0.38) for d < -0.25, d = dot(face normal, normalize(0.4, 0.5, 0.75)).
- Painted material `mat_tool-wrench-adjustable`: one 1024 px sRGB atlas, roughness 0.95, metallic 0, specular 0.10, no other maps.

## Collision and use

- Collision box: x -0.035..0.035, y 0.00..0.016, z -0.10..0.10 m — matches Bounds and part-table AABB.
- Collision: one box matching the visible mesh: 0.07 × 0.20 × 0.016 m centred on the origin. No invisible larger box.
- Player use: repair/tool pickup; held at the grip point in `hand.R`.

## Sheet traps

- "Origin at grip / center mass" is not used; origin is ground centre, front -Z; grip point is a number in this spec.
- "Wear via trim + roughness map" — no roughness maps; pitting and rust are atlas paint.
- Labels ("TOOL / REPAIR", "FRONT", "SIDE", "L 20cm", "Knurled adjust wheel", "Pitted steel") and the paper backing are sheet chrome, not mesh.
- Sheet "Scale 1:1 at 100%" and ruler are sheet chrome; game metres only (0.20 m).
- Handle (0.014 m), head (0.016 m) and jaws (0.016 m) are all above the 0.012 m item hull minimum; adjust wheel top is y 0.016 (not 0.025) and stays inside the collision height.
- Handle (0.014 m), head (0.016 m) and jaws (0.016 m) are all above the 0.012 m item hull minimum; adjust wheel top is y 0.016 (not 0.025) and stays inside the collision height.
- Handle (0.014 m), head (0.016 m) and jaws (0.016 m) are all above the 0.012 m item hull minimum; adjust wheel top is y 0.016 (not 0.025) and stays inside the collision height.
- Handle (0.014 m), head (0.016 m) and jaws (0.016 m) are all above the 0.012 m item hull minimum; adjust wheel top is y 0.016 (not 0.025) and stays inside the collision height.
- Handle (0.014 m), head (0.016 m) and jaws (0.016 m) are all above the 0.012 m item hull minimum; adjust wheel top is y 0.016 (not 0.025) and stays inside the collision height.
- Handle (0.014 m), head (0.016 m) and jaws (0.016 m) are all above the 0.012 m item hull minimum; adjust wheel top is y 0.016 (not 0.025) and stays inside the collision height.

## Done when

- [ ] Bounds: x -0.035..0.035, y 0.00..0.016, z -0.10..0.10 m
- [ ] Collision box matches Bounds: x -0.035..0.035, y 0.00..0.016, z -0.10..0.10 m
- [ ] Budget: paint tris 324 / cap 1500; ink tris 324; total 648 / cap 3000; draws 2 / max 2; materials 2 / max 2; atlas 1024 px; GLB < 400 KB
- [ ] Hull manifest: 7 hull, 0 detail parts (see Ink)
