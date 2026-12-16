# tool-flashlight

- **Ref:** `weapons_sheet.webp` 07 Flashlight. **Id:** `tool-flashlight` — **new id, not in `web/model_pack.js` yet**. **File:** `models/tool-flashlight/tool-flashlight.glb`.
- **One line:** 15 cm rubber-armoured flashlight: olive-green body, ribbed grip ring, lens and tail switch.
- **Class:** item
- **Ink thickness:** 0.004 m
- **Size (W × D × H):** 0.05 × 0.15 × 0.05 m
- **Bounds (x, y, z):** x -0.025..0.025, y 0.00..0.05, z -0.075..0.075 m
- **Collision box:** x -0.025..0.025, y 0.00..0.05, z -0.075..0.075 m

## Size, grid, origin

- W × D × H: 0.05 × 0.15 × 0.05 m (header = part-table bounds = collision box = Done-when bounds).
- No grid footprint (handheld pickup).
- Origin: ground centre, front -Z. **Rest pose: lying flat, length along Z, lens at -Z, tail switch at +Z.** Root node `ToolFlashlight_Root`. Grip point: (0, 0.025, 0.02) on the grip ring.
- Length 0.15 m (z ±0.075), head Ø0.05 m, body Ø0.038 m, height 0.05 m.

## Parts (painted meshes `ToolFlashlight_Paint`, one atlas `mat_tool-flashlight`, 1024 px; hull rule in Ink)

### ToolFlashlight_Paint

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| Head | head, 12-sided | 0.05 × 0.05 × 0.04 | 0, 0.025, -0.055 | #4A4E32 | 60 | hull |
| Lens | lens disc, 12-sided | 0.044 × 0.044 × 0.008 | 0, 0.025, -0.071 | #D6C3A3 | 24 | detail |
| Bezel | bezel ring | 0.05 × 0.012 × 0.05 | 0, 0.025, -0.043 | #2E2E2C | 40 | hull |
| Body | body, 8-sided | 0.038 × 0.038 × 0.11 | 0, 0.025, 0.01 | #5A5E3C | 64 | hull |
| Grip_Ring | grip ring, 8-sided | 0.042 × 0.042 × 0.03 | 0, 0.025, 0.02 | #2E2E2C | 48 | hull |
| Tail_Cap | tail cap, 8-sided | 0.036 × 0.036 × 0.02 | 0, 0.025, 0.065 | #2E2E2C | 44 | hull |
| Tail_Switch | tail switch | 0.014 × 0.014 × 0.02 | 0, 0.043, 0.065 | #6B6F6A | 28 | hull |

## Ink (all hulled parts, class thickness 0.004 m)

- **Ink mesh:** `ToolFlashlight_ink`
- Solidify 0.004 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Class ink thickness from `models/STYLE_BLENDER.md` (item = 0.004 m).
- **Hull manifest:** 6 hull, 1 detail parts (7 rows). Hull: Head, Bezel, Body, Grip_Ring, Tail_Cap, Tail_Switch. Detail: Lens.
- Hull rule: every `hull` row has min dimension ≥ 0.012 m (2 × 0.004 m ink + 0.004 m painted core). `detail` rows are only sub-threshold small parts (max dimension ≤ 0.20 m) left as painted detail on their carrier.
- Ink material `ink`: base #2A1C14, roughness 0.95, metallic 0, specular 0.10, emission 0, alpha 1. Vertex colour `Col` (Byte Color, Face Corner): light (1.00, 1.00, 1.00) for d ≥ 0.20, mid (0.80, 0.75, 0.68) for -0.25 ≤ d < 0.20, dark (0.56, 0.46, 0.38) for d < -0.25, d = dot(face normal, normalize(0.4, 0.5, 0.75)).
- Painted material `mat_tool-flashlight`: one 1024 px sRGB atlas, roughness 0.95, metallic 0, specular 0.10, no other maps.

## Collision and use

- Collision box: x -0.025..0.025, y 0.00..0.05, z -0.075..0.075 m — matches Bounds and part-table AABB.
- Collision: one box matching the visible mesh: 0.05 × 0.15 × 0.05 m centred on the origin. No invisible larger box.
- Player use: light pickup; held at the grip point in `hand.R`; lens is paint colour only (no emission).

## Sheet traps

- "Origin at grip / center mass" — not used; origin is ground centre, front -Z.
- "Wear via trim + roughness map" — no roughness maps; ribbing and scuffs are atlas paint.
- Labels ("UTILITY / LIGHT", "FRONT", "SIDE", "L 15cm", "Rubber grip ring", "Lens + tail switch") and the paper backing are sheet chrome, not mesh text.
- Sheet "Scale 1:1 at 100%" and ruler are sheet chrome; game metres only.
- Lens is a 0.008 m thick `detail` row on the head carrier; tail switch sits on top of the tail cap (y 0.036..0.050), not buried inside it; head, bezel, body, grip and tail cap are all hulled.
- Lens is a 0.008 m thick `detail` row on the head carrier; tail switch sits on top of the tail cap (y 0.036..0.050), not buried inside it; head, bezel, body, grip and tail cap are all hulled.
- Lens is a 0.008 m thick `detail` row on the head carrier; tail switch sits on top of the tail cap (y 0.036..0.050), not buried inside it; head, bezel, body, grip and tail cap are all hulled.
- Lens is a 0.008 m thick `detail` row on the head carrier; tail switch sits on top of the tail cap (y 0.036..0.050), not buried inside it; head, bezel, body, grip and tail cap are all hulled.
- Lens is a 0.008 m thick `detail` row on the head carrier; tail switch sits on top of the tail cap (y 0.036..0.050), not buried inside it; head, bezel, body, grip and tail cap are all hulled.
- Lens is a 0.008 m thick `detail` row on the head carrier; tail switch sits on top of the tail cap (y 0.036..0.050), not buried inside it; head, bezel, body, grip and tail cap are all hulled.

## Done when

- [ ] Bounds: x -0.025..0.025, y 0.00..0.05, z -0.075..0.075 m
- [ ] Collision box matches Bounds: x -0.025..0.025, y 0.00..0.05, z -0.075..0.075 m
- [ ] Budget: paint tris 308 / cap 1500; ink tris 284; total 592 / cap 3000; draws 2 / max 2; materials 2 / max 2; atlas 1024 px; GLB < 400 KB
- [ ] Hull manifest: 6 hull, 1 detail parts (see Ink)
