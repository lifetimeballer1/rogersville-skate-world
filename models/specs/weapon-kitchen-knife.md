# weapon-kitchen-knife

- **Ref:** `weapons_sheet.webp` 05 Kitchen Knife. **Id:** `weapon-kitchen-knife` — **new id, not in `web/model_pack.js` yet**. **File:** `models/weapon-kitchen-knife/weapon-kitchen-knife.glb`.
- **One line:** 26 cm worn kitchen knife: stained, sharpened steel blade and black polymer handle with rivets.
- **Class:** item
- **Ink thickness:** 0.004 m
- **Size (W × D × H):** 0.045 × 0.261 × 0.028 m
- **Bounds (x, y, z):** x -0.022..0.022, y 0.00..0.028, z -0.131..0.13 m
- **Collision box:** x -0.022..0.022, y 0.00..0.028, z -0.131..0.13 m

## Size, grid, origin

- W × D × H: 0.045 × 0.261 × 0.028 m (header = part-table bounds = collision box = Done-when bounds).
- No grid footprint (handheld pickup).
- Origin: ground centre, front -Z. **Rest pose: lying flat, length along Z, blade tip at -Z, cutting edge to -X (flat of blade down), handle to +Z.** Root node `WeaponKitchenKnife_Root`. Grip point: (0, 0.012, 0.075) on the handle.
- Blade is 0.045 × 0.012 × 0.145 m (0.012 m thick so it keeps a painted core in the 0.004 m ink); handle 0.032 × 0.022 × 0.115 m; rivets protrude to y 0.028; total length 0.26 m (z ±0.13).

## Parts (painted meshes `WeaponKitchenKnife_Paint`, one atlas `mat_weapon-kitchen-knife`, 1024 px; hull rule in Ink)

### WeaponKitchenKnife_Paint

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| Blade | blade, thick plate, bevel edge | 0.045 × 0.012 × 0.145 | 0, 0.008, -0.058 | #B4B2A6 with #6E3320 stain paint | 60 | hull |
| Blade_Heel | blade heel block | 0.03 × 0.014 × 0.03 | 0, 0.008, 0.005 | #B4B2A6 | 32 | hull |
| Bolster | bolster | 0.032 × 0.02 × 0.02 | 0, 0.01, 0.017 | #6B6F6A | 36 | hull |
| Handle | handle, rounded | 0.032 × 0.022 × 0.115 | 0, 0.014, 0.072 | #2E2E2C | 64 | hull |
| Rivet_1 | rivet | 0.012 × 0.028 × 0.012 | 0, 0.014, 0.04 | #B4B2A6 | 24 | hull |
| Rivet_2 | rivet | 0.012 × 0.028 × 0.012 | 0, 0.014, 0.075 | #B4B2A6 | 24 | hull |
| Rivet_3 | rivet | 0.012 × 0.028 × 0.012 | 0, 0.014, 0.11 | #B4B2A6 | 24 | hull |
| Handle_Cap | handle end cap | 0.034 × 0.024 × 0.012 | 0, 0.014, 0.124 | #2E2E2C | 36 | hull |

## Ink (all hulled parts, class thickness 0.004 m)

- **Ink mesh:** `WeaponKitchenKnife_ink`
- Solidify 0.004 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Class ink thickness from `models/STYLE_BLENDER.md` (item = 0.004 m).
- **Hull manifest:** 8 hull, 0 detail parts (8 rows). Hull: Blade, Blade_Heel, Bolster, Handle, Rivet_1, Rivet_2, Rivet_3, Handle_Cap. Detail: none.
- Hull rule: every `hull` row has min dimension ≥ 0.012 m (2 × 0.004 m ink + 0.004 m painted core). `detail` rows are only sub-threshold small parts (max dimension ≤ 0.20 m) left as painted detail on their carrier.
- Ink material `ink`: base #2A1C14, roughness 0.95, metallic 0, specular 0.10, emission 0, alpha 1. Vertex colour `Col` (Byte Color, Face Corner): light (1.00, 1.00, 1.00) for d ≥ 0.20, mid (0.80, 0.75, 0.68) for -0.25 ≤ d < 0.20, dark (0.56, 0.46, 0.38) for d < -0.25, d = dot(face normal, normalize(0.4, 0.5, 0.75)).
- Painted material `mat_weapon-kitchen-knife`: one 1024 px sRGB atlas, roughness 0.95, metallic 0, specular 0.10, no other maps.

## Collision and use

- Collision box: x -0.022..0.022, y 0.00..0.028, z -0.131..0.13 m — matches Bounds and part-table AABB.
- Collision: one box matching the visible mesh: 0.045 × 0.26 × 0.028 m centred on the origin. No invisible larger box.
- Player use: melee pickup; held at the grip point in `hand.R`.

## Sheet traps

- "Origin at grip / center mass" — not used; origin is ground centre, front -Z.
- "Wear via trim + roughness map" — no roughness maps; stains, scratches and sharpened edge are atlas paint.
- Labels ("MELEE / BLADE", "FRONT", "SIDE", "L 26cm", "Black polymer handle", "Stained, sharpened edge") and the paper backing are sheet chrome, not mesh text.
- Sheet "Scale 1:1 at 100%" and ruler are sheet chrome; game metres only.
- Blade thickness is 0.012 m (not 0.003/0.004 m) and handle is 0.022 m thick, so both are hulled with a painted core; rivets are 0.028 m tall and protrude past the handle faces (not buried).
- Blade thickness is 0.012 m (not 0.003/0.004 m) and handle is 0.022 m thick, so both are hulled with a painted core; rivets are 0.028 m tall and protrude past the handle faces (not buried).
- Blade thickness is 0.012 m (not 0.003/0.004 m) and handle is 0.022 m thick, so both are hulled with a painted core; rivets are 0.028 m tall and protrude past the handle faces (not buried).
- Blade thickness is 0.012 m (not 0.003/0.004 m) and handle is 0.022 m thick, so both are hulled with a painted core; rivets are 0.028 m tall and protrude past the handle faces (not buried).
- Blade thickness is 0.012 m (not 0.003/0.004 m) and handle is 0.022 m thick, so both are hulled with a painted core; rivets are 0.028 m tall and protrude past the handle faces (not buried).
- Blade thickness is 0.012 m (not 0.003/0.004 m) and handle is 0.022 m thick, so both are hulled with a painted core; rivets are 0.028 m tall and protrude past the handle faces (not buried).

## Done when

- [ ] Bounds: x -0.022..0.022, y 0.00..0.028, z -0.131..0.13 m
- [ ] Collision box matches Bounds: x -0.022..0.022, y 0.00..0.028, z -0.131..0.13 m
- [ ] Budget: paint tris 300 / cap 1500; ink tris 300; total 600 / cap 3000; draws 2 / max 2; materials 2 / max 2; atlas 1024 px; GLB < 400 KB
- [ ] Hull manifest: 8 hull, 0 detail parts (see Ink)
