# weapon-hatchet

- **Ref:** `weapons_sheet.webp` 04 Hatchet. **Id:** `weapon-hatchet` — **new id, not in `web/model_pack.js` yet**. **File:** `models/weapon-hatchet/weapon-hatchet.glb`.
- **One line:** 45 cm camp hatchet: curved hickory handle with leather grip wrap, worn steel head with bevel edge and notched poll.
- **Class:** item
- **Ink thickness:** 0.004 m
- **Size (W × D × H):** 0.14 × 0.45 × 0.04 m
- **Bounds (x, y, z):** x -0.07..0.07, y 0.00..0.04, z -0.225..0.225 m
- **Collision box:** x -0.07..0.07, y 0.00..0.04, z -0.225..0.225 m

## Size, grid, origin

- W × D × H: 0.14 × 0.45 × 0.04 m (header = part-table bounds = collision box = Done-when bounds).
- No grid footprint (handheld pickup).
- Origin: ground centre, front -Z. **Rest pose: lying flat on its side, length along Z, head at -Z (edge to +X, poll to -X), handle to +Z.** Root node `WeaponHatchet_Root`. Grip point: (0, 0.025, 0.02) below the head.
- Head is 0.14 m wide (x ±0.07) and 0.04 m tall; handle Ø0.036 m (0.042 m at the wrap); total length 0.45 m (z ±0.225).

## Parts (painted meshes `WeaponHatchet_Paint`, one atlas `mat_weapon-hatchet`, 1024 px; hull rule in Ink)

### WeaponHatchet_Paint

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| Handle | handle, 8-sided | 0.036 × 0.032 × 0.42 | 0, 0.018, 0.015 | #B98854 | 60 | hull |
| Grip_Wrap | leather grip wrap, 8-sided | 0.042 × 0.038 × 0.18 | 0, 0.019, 0.11 | #6B4630 | 48 | hull |
| Handle_Swell | handle end swell | 0.042 × 0.036 × 0.04 | 0, 0.018, 0.205 | #B98854 | 36 | hull |
| Head_Eye | head eye block | 0.06 × 0.04 × 0.07 | -0.01, 0.02, -0.19 | #6B6F6A | 52 | hull |
| Head_Cheek | head cheek | 0.06 × 0.032 × 0.06 | 0.01, 0.02, -0.19 | #56606A | 44 | hull |
| Blade | blade, bevel edge | 0.03 × 0.038 × 0.07 | 0.055, 0.02, -0.19 | #8B939C | 52 | hull |
| Poll | poll, notched | 0.03 × 0.034 × 0.05 | -0.055, 0.02, -0.19 | #6E3320 | 44 | hull |

## Ink (all hulled parts, class thickness 0.004 m)

- **Ink mesh:** `WeaponHatchet_ink`
- Solidify 0.004 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Class ink thickness from `models/STYLE_BLENDER.md` (item = 0.004 m).
- **Hull manifest:** 7 hull, 0 detail parts (7 rows). Hull: Handle, Grip_Wrap, Handle_Swell, Head_Eye, Head_Cheek, Blade, Poll. Detail: none.
- Hull rule: every `hull` row has min dimension ≥ 0.012 m (2 × 0.004 m ink + 0.004 m painted core). `detail` rows are only sub-threshold small parts (max dimension ≤ 0.20 m) left as painted detail on their carrier.
- Ink material `ink`: base #2A1C14, roughness 0.95, metallic 0, specular 0.10, emission 0, alpha 1. Vertex colour `Col` (Byte Color, Face Corner): light (1.00, 1.00, 1.00) for d ≥ 0.20, mid (0.80, 0.75, 0.68) for -0.25 ≤ d < 0.20, dark (0.56, 0.46, 0.38) for d < -0.25, d = dot(face normal, normalize(0.4, 0.5, 0.75)).
- Painted material `mat_weapon-hatchet`: one 1024 px sRGB atlas, roughness 0.95, metallic 0, specular 0.10, no other maps.

## Collision and use

- Collision box: x -0.07..0.07, y 0.00..0.04, z -0.225..0.225 m — matches Bounds and part-table AABB.
- Collision: one box matching the visible mesh: 0.14 × 0.45 × 0.04 m centred on the origin. No invisible larger box.
- Player use: melee/woodcutting pickup; held at the grip point in `hand.R`.

## Sheet traps

- "Origin at grip / center mass" — not used; origin is ground centre, front -Z.
- "Wear via trim + roughness map" — no roughness maps; edge wear and rust are atlas paint.
- Labels ("MELEE / CHOP", "FRONT", "TOP", "L 45cm") and the paper backing are sheet chrome, not mesh.
- Sheet "Scale 1:1 at 100%" and ruler are sheet chrome; game metres only.
- Blade, cheek, eye and poll are all hulled (≥ 0.012 m in every dimension) so the whole head gets an ink outline; blade stays inside x +0.07.
- Blade, cheek, eye and poll are all hulled (≥ 0.012 m in every dimension) so the whole head gets an ink outline; blade stays inside x +0.07.
- Blade, cheek, eye and poll are all hulled (≥ 0.012 m in every dimension) so the whole head gets an ink outline; blade stays inside x +0.07.
- Blade, cheek, eye and poll are all hulled (≥ 0.012 m in every dimension) so the whole head gets an ink outline; blade stays inside x +0.07.
- Blade, cheek, eye and poll are all hulled (≥ 0.012 m in every dimension) so the whole head gets an ink outline; blade stays inside x +0.07.
- Blade, cheek, eye and poll are all hulled (≥ 0.012 m in every dimension) so the whole head gets an ink outline; blade stays inside x +0.07.

## Done when

- [ ] Bounds: x -0.07..0.07, y 0.00..0.04, z -0.225..0.225 m
- [ ] Collision box matches Bounds: x -0.07..0.07, y 0.00..0.04, z -0.225..0.225 m
- [ ] Budget: paint tris 336 / cap 1500; ink tris 336; total 672 / cap 3000; draws 2 / max 2; materials 2 / max 2; atlas 1024 px; GLB < 400 KB
- [ ] Hull manifest: 7 hull, 0 detail parts (see Ink)
