# weapon-crowbar

- **Ref:** `weapons_sheet.webp` 02 Crowbar. **Id:** `weapon-crowbar` — **new id, not in `web/model_pack.js` yet**. **File:** `models/weapon-crowbar/weapon-crowbar.glb`.
- **One line:** 60 cm rusty steel crowbar with bent, forked tip and a flattened pry end.
- **Class:** item
- **Ink thickness:** 0.004 m
- **Size (W × D × H):** 0.10 × 0.60 × 0.04 m
- **Bounds (x, y, z):** x -0.05..0.05, y 0.00..0.04, z -0.30..0.30 m
- **Collision box:** x -0.05..0.05, y 0.00..0.04, z -0.30..0.30 m

## Size, grid, origin

- W × D × H: 0.10 × 0.60 × 0.04 m (header = part-table bounds = collision box = Done-when bounds).
- No grid footprint (handheld pickup).
- Origin: ground centre, front -Z. **Rest pose: lying flat, length along Z, forked chisel tip at -Z, flat pry end at +Z, bend up (+Y).** Root node `WeaponCrowbar_Root`. Grip point: (0, 0.03, 0.18) on the straight shaft.
- Shaft is 0.032 m thick (above the 0.012 m item hull minimum); fork prongs end at z -0.30 and the pry end at z +0.30 (0.60 m total).

## Parts (painted meshes `WeaponCrowbar_Paint`, one atlas `mat_weapon-crowbar`, 1024 px; hull rule in Ink)

### WeaponCrowbar_Paint

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| Shaft | shaft, 8-sided | 0.032 × 0.032 × 0.44 | 0, 0.016, 0.04 | #6E3320 core / #A6512A rust paint | 64 | hull |
| Grip_Section | grip sleeve, 8-sided | 0.036 × 0.036 × 0.16 | 0, 0.018, 0.18 | #2E2E2C worn dark paint | 48 | hull |
| Tip_Pivot | bent neck block | 0.05 × 0.036 × 0.05 | 0, 0.018, -0.195 | #56606A | 36 | hull |
| Tip_Chisel | chisel tip, bevelled | 0.1 × 0.02 × 0.1 | 0, 0.018, -0.24 | #56606A | 48 | hull |
| Tip_Fork_A | fork prong | 0.026 × 0.02 × 0.09 | -0.03, 0.018, -0.255 | #56606A | 36 | hull |
| Tip_Fork_B | fork prong | 0.026 × 0.02 × 0.09 | 0.03, 0.018, -0.255 | #56606A | 36 | hull |
| Pry_Flat | flattened pry end | 0.06 × 0.028 × 0.1 | 0, 0.026, 0.25 | #6E3320 | 44 | hull |

## Ink (all hulled parts, class thickness 0.004 m)

- **Ink mesh:** `WeaponCrowbar_ink`
- Solidify 0.004 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Class ink thickness from `models/STYLE_BLENDER.md` (item = 0.004 m).
- **Hull manifest:** 7 hull, 0 detail parts (7 rows). Hull: Shaft, Grip_Section, Tip_Pivot, Tip_Chisel, Tip_Fork_A, Tip_Fork_B, Pry_Flat. Detail: none.
- Hull rule: every `hull` row has min dimension ≥ 0.012 m (2 × 0.004 m ink + 0.004 m painted core). `detail` rows are only sub-threshold small parts (max dimension ≤ 0.20 m) left as painted detail on their carrier.
- Ink material `ink`: base #2A1C14, roughness 0.95, metallic 0, specular 0.10, emission 0, alpha 1. Vertex colour `Col` (Byte Color, Face Corner): light (1.00, 1.00, 1.00) for d ≥ 0.20, mid (0.80, 0.75, 0.68) for -0.25 ≤ d < 0.20, dark (0.56, 0.46, 0.38) for d < -0.25, d = dot(face normal, normalize(0.4, 0.5, 0.75)).
- Painted material `mat_weapon-crowbar`: one 1024 px sRGB atlas, roughness 0.95, metallic 0, specular 0.10, no other maps.

## Collision and use

- Collision box: x -0.05..0.05, y 0.00..0.04, z -0.30..0.30 m — matches Bounds and part-table AABB.
- Collision: one box matching the visible mesh: 0.10 × 0.60 × 0.04 m centred on the origin. No invisible larger box.
- Player use: melee/pry pickup; held at the grip point in `hand.R`.

## Sheet traps

- "Origin at grip / center mass" — not used; origin is ground centre, front -Z; grip point is a number in this spec.
- "Wear via trim + roughness map" — no roughness maps; rust/speckle is atlas paint.
- Sheet "Scale 1:1 at 100%" and the 0–80 cm ruler are sheet chrome; game metres only (0.60 m).
- Labels ("MELEE / PRY TOOL", "FRONT", "SIDE", "L 60cm") and the paper backing are sheet chrome, not mesh.
- Fork prongs and chisel tip stay inside z ±0.30 (old fork reached -0.325); shaft Ø0.032 m keeps a 24 mm painted core inside the 0.004 m ink.
- Fork prongs and chisel tip stay inside z ±0.30 (old fork reached -0.325); shaft Ø0.032 m keeps a 24 mm painted core inside the 0.004 m ink.
- Fork prongs and chisel tip stay inside z ±0.30 (old fork reached -0.325); shaft Ø0.032 m keeps a 24 mm painted core inside the 0.004 m ink.
- Fork prongs and chisel tip stay inside z ±0.30 (old fork reached -0.325); shaft Ø0.032 m keeps a 24 mm painted core inside the 0.004 m ink.
- Fork prongs and chisel tip stay inside z ±0.30 (old fork reached -0.325); shaft Ø0.032 m keeps a 24 mm painted core inside the 0.004 m ink.
- Fork prongs and chisel tip stay inside z ±0.30 (old fork reached -0.325); shaft Ø0.032 m keeps a 24 mm painted core inside the 0.004 m ink.

## Done when

- [ ] Bounds: x -0.05..0.05, y 0.00..0.04, z -0.30..0.30 m
- [ ] Collision box matches Bounds: x -0.05..0.05, y 0.00..0.04, z -0.30..0.30 m
- [ ] Budget: paint tris 312 / cap 1500; ink tris 312; total 624 / cap 3000; draws 2 / max 2; materials 2 / max 2; atlas 1024 px; GLB < 400 KB
- [ ] Hull manifest: 7 hull, 0 detail parts (see Ink)
