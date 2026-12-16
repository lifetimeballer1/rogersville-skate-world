# base-campfire

- **Ref:** `base_pieces_sheet.webp` 04 Campfire. **Id:** `base-campfire` (game type `campfire`, `MODEL_IDS.base.campfire`). **File:** `models/base-campfire/base-campfire.glb` (replaces the old GLB).
- **One line:** 1 m stone-ring campfire with charred logs, low flame, tripod and hanging tin pot.
- **Class:** base
- **Ink thickness:** 0.008 m
- **Size (W × D × H):** 1.00 × 0.98 × 0.50 m
- **Bounds (x, y, z):** x -0.50..0.50, y 0.00..0.50, z -0.49..0.49 m
- **Collision box:** x -0.50..0.50, y 0.00..0.50, z -0.49..0.49 m

## Size, grid, origin

- W × D × H: 1.00 × 0.98 × 0.50 m (header = part-table bounds = collision box = Done-when bounds).
- 2 m grid: `data/game/base_pieces.json` footprint `w: 1, d: 1`; sits centred inside one 2 m tile (1 × 1 tile, 0.5 m quarter-cell snap). Sheet "1 m grid" does not apply.
- Origin: ground centre, front -Z (+Y up; Blender front +Y). Root node `BaseCampfire_Root`.
- Stone ring is Ø1.00 m (stones reach x ±0.50, z ±0.50); iron stand top is y 0.50; pot hangs at y 0.32..0.42 above the flame.

## Parts (painted meshes `BaseCampfire_Paint`, one atlas `mat_base-campfire`, 1024 px; hull rule in Ink)

### BaseCampfire_Paint

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| Stone_1 | ring stone, bevel | 0.18 × 0.14 × 0.16 | 0.41, 0.07, 0 | #9A9A90 / #6E6E66 | 40 | hull |
| Stone_2 | ring stone, bevel | 0.18 × 0.14 × 0.16 | -0.41, 0.07, 0 | #9A9A90 / #6E6E66 | 40 | hull |
| Stone_3 | ring stone, bevel | 0.18 × 0.14 × 0.16 | 0, 0.07, 0.41 | #9A9A90 / #6E6E66 | 40 | hull |
| Stone_4 | ring stone, bevel | 0.18 × 0.14 × 0.16 | 0, 0.07, -0.41 | #9A9A90 / #6E6E66 | 40 | hull |
| Stone_5 | ring stone, bevel | 0.18 × 0.14 × 0.16 | 0.29, 0.07, 0.29 | #9A9A90 / #6E6E66 | 40 | hull |
| Stone_6 | ring stone, bevel | 0.18 × 0.14 × 0.16 | -0.29, 0.07, 0.29 | #9A9A90 / #6E6E66 | 40 | hull |
| Stone_7 | ring stone, bevel | 0.18 × 0.14 × 0.16 | 0.29, 0.07, -0.29 | #9A9A90 / #6E6E66 | 40 | hull |
| Stone_8 | ring stone, bevel | 0.18 × 0.14 × 0.16 | -0.29, 0.07, -0.29 | #9A9A90 / #6E6E66 | 40 | hull |
| Ash_Bed | ash disc, 8-sided | 0.64 × 0.06 × 0.64 | 0, 0.03, 0 | #6A6560 | 36 | hull |
| Log_A | charred log, 8-sided | 0.5 × 0.1 × 0.1 | -0.08, 0.14, 0.02 | #2A1C14 ends #6A5040 | 44 | hull |
| Log_B | charred log, 8-sided | 0.1 × 0.1 × 0.5 | 0.08, 0.14, 0.04 | #2A1C14 ends #6A5040 | 44 | hull |
| Log_C | charred log, 8-sided | 0.44 × 0.1 × 0.1 | 0, 0.17, -0.06 | #2A1C14 ends #6A5040 | 44 | hull |
| Embers | ember bed | 0.28 × 0.05 × 0.28 | 0, 0.09, 0 | #C85A28 | 28 | hull |
| Flame_Base | low flame cone, 8-sided | 0.22 × 0.14 × 0.22 | 0, 0.17, 0 | #E8A43A, core #F2D08A paint | 24 | hull |
| Flame_Mid | flame cone, 8-sided | 0.14 × 0.1 × 0.14 | 0, 0.245, 0 | #E8A43A, core #F2D08A paint | 24 | hull |
| Flame_Tip | flame tip cone, 8-sided | 0.08 × 0.06 × 0.08 | 0, 0.3, 0 | #F2D08A | 24 | hull |
| Stand_Bar_X | iron bar | 0.56 × 0.04 × 0.04 | 0, 0.48, 0 | #56606A | 28 | hull |
| Stand_Bar_Z | iron bar | 0.04 × 0.04 × 0.56 | 0, 0.48, 0 | #56606A | 28 | hull |
| Stand_Leg_A | iron leg | 0.04 × 0.46 × 0.04 | 0.26, 0.23, 0 | #56606A | 28 | hull |
| Stand_Leg_B | iron leg | 0.04 × 0.46 × 0.04 | -0.26, 0.23, 0 | #56606A | 28 | hull |
| Stand_Leg_C | iron leg | 0.04 × 0.46 × 0.04 | 0, 0.23, 0.26 | #56606A | 28 | hull |
| Pot_Bail | pot bail handle | 0.2 × 0.04 × 0.04 | 0, 0.44, 0 | #56606A | 28 | hull |
| Pot_Body | tin pot, 8-sided | 0.2 × 0.1 × 0.2 | 0, 0.37, 0 | #8B939C | 60 | hull |

## Ink (all hulled parts, class thickness 0.008 m)

- **Ink mesh:** `BaseCampfire_ink`
- Solidify 0.008 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Class ink thickness from `models/STYLE_BLENDER.md` (base = 0.008 m).
- **Hull manifest:** 23 hull, 0 detail parts (23 rows). Hull: Stone_1, Stone_2, Stone_3, Stone_4, Stone_5, Stone_6, Stone_7, Stone_8, Ash_Bed, Log_A, Log_B, Log_C, Embers, Flame_Base, Flame_Mid, Flame_Tip, Stand_Bar_X, Stand_Bar_Z, Stand_Leg_A, Stand_Leg_B, Stand_Leg_C, Pot_Bail, Pot_Body. Detail: none.
- Hull rule: every `hull` row has min dimension ≥ 0.020 m (2 × 0.008 m ink + 0.004 m painted core). `detail` rows are only sub-threshold small parts (max dimension ≤ 0.20 m) left as painted detail on their carrier.
- Ink material `ink`: base #2A1C14, roughness 0.95, metallic 0, specular 0.10, emission 0, alpha 1. Vertex colour `Col` (Byte Color, Face Corner): light (1.00, 1.00, 1.00) for d ≥ 0.20, mid (0.80, 0.75, 0.68) for -0.25 ≤ d < 0.20, dark (0.56, 0.46, 0.38) for d < -0.25, d = dot(face normal, normalize(0.4, 0.5, 0.75)).
- Painted material `mat_base-campfire`: one 1024 px sRGB atlas, roughness 0.95, metallic 0, specular 0.10, no other maps.

## Collision and use

- Collision box: x -0.50..0.50, y 0.00..0.50, z -0.49..0.49 m — matches Bounds and part-table AABB.
- Game collision rect: `w 1.0 × d 1.0 m`, centred on the piece origin, axis-aligned; built from `data/game/base_pieces.json` (`campfire`), not from the mesh. Mesh stays inside it.
- Player use: base warmth/cooking spot; blocking piece. Flame is paint colour only (no emission, no particle mesh); smoke is game-side.

## Sheet traps

- "Warm light radius" is game logic, not mesh geometry or emission.
- "All pieces snap to 1m grid" — game grid is 2.0 m; the 1 × 1 m footprint is the data footprint.
- Concept labels ("SURVIVAL / LIGHT", "SIDE", "FRONT") are sheet chrome, not mesh text.
- Do not model smoke, glow sprites or ash decals outside the 1 × 1 m rect.
- Flame is three stacked cones (base, mid, tip), not one tall cone; no part sits inside another's bounding box.
- Flame is three stacked cones (base, mid, tip), not one tall cone; no part sits inside another's bounding box.
- Flame is three stacked cones (base, mid, tip), not one tall cone; no part sits inside another's bounding box.
- Flame is three stacked cones (base, mid, tip), not one tall cone; no part sits inside another's bounding box.
- Flame is three stacked cones (base, mid, tip), not one tall cone; no part sits inside another's bounding box.
- Flame is three stacked cones (base, mid, tip), not one tall cone; no part sits inside another's bounding box.
- Flame is three stacked cones (base, mid, tip), not one tall cone; no part sits inside another's bounding box.
- Flame is three stacked cones (base, mid, tip), not one tall cone; no part sits inside another's bounding box.

## Done when

- [ ] Bounds: x -0.50..0.50, y 0.00..0.50, z -0.49..0.49 m
- [ ] Collision box matches Bounds: x -0.50..0.50, y 0.00..0.50, z -0.49..0.49 m
- [ ] Budget: paint tris 816 / cap 1500; ink tris 816; total 1632 / cap 3000; draws 2 / max 2; materials 2 / max 2; atlas 1024 px; GLB < 400 KB
- [ ] Hull manifest: 23 hull, 0 detail parts (see Ink)
