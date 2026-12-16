# base-bedroll

- **Ref:** `base_pieces_sheet.webp` 05 Bedroll. **Id:** `base-bedroll` (game type `bedroll`, `MODEL_IDS.base.bedroll`). **File:** `models/base-bedroll/base-bedroll.glb` (replaces the old GLB).
- **One line:** 2 × 1 m bedroll on a low frame: olive blanket, cream pillow, pack and lantern.
- **Class:** base
- **Ink thickness:** 0.008 m
- **Size (W × D × H):** 2.00 × 1.00 × 0.45 m
- **Bounds (x, y, z):** x -1.00..1.00, y 0.00..0.45, z -0.50..0.50 m
- **Collision box:** x -1.00..1.00, y 0.00..0.45, z -0.50..0.50 m

## Size, grid, origin

- W × D × H: 2.00 × 1.00 × 0.45 m (header = part-table bounds = collision box = Done-when bounds).
- 2 m grid: `data/game/base_pieces.json` footprint `w: 2, d: 1`; one 2 m tile × half tile (0.5 m quarter-cell snap). Sheet "1 m grid" does not apply.
- Origin: ground centre, front -Z (+Y up; Blender front +Y). Head end at -X, foot end at +X. Root node `BaseBedroll_Root`.
- Mat/bedding top at 0.30 m; pillow, roll, pack flap and lantern rise to 0.45 m. Mesh stays inside 2.00 × 1.00 × 0.45 m.

## Parts (painted meshes `BaseBedroll_Paint`, one atlas `mat_base-bedroll`, 1024 px; hull rule in Ink)

### BaseBedroll_Paint

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| Frame_Skirt | box, chamfered | 2 × 0.12 × 1 | 0, 0.06, 0 | #6A5040 | 60 | hull |
| Foam_Pad | box, quilted | 1.88 × 0.1 × 0.92 | 0, 0.17, 0 | #B59E78 | 44 | hull |
| Mattress | box, quilted, 2 loops | 1.74 × 0.08 × 0.84 | 0.02, 0.26, 0 | #D6C3A3 | 72 | hull |
| Blanket_Main | draped box, folded edge | 1.04 × 0.06 × 0.9 | 0.36, 0.33, 0 | #6E7048 | 96 | hull |
| Blanket_Roll | rolled blanket, 12-sided | 0.24 × 0.14 × 0.82 | 0.86, 0.36, 0 | #5A5E3C | 96 | hull |
| Pillow | pillow, beveled | 0.36 × 0.13 × 0.62 | -0.68, 0.31, 0 | #D6C3A3 | 84 | hull |
| Pack | canvas pack, beveled | 0.3 × 0.3 × 0.4 | -0.84, 0.28, 0.25 | #B59E78 | 84 | hull |
| Pack_Flap | box, curved flap | 0.32 × 0.08 × 0.42 | -0.84, 0.41, 0.25 | #6B4630 | 36 | hull |
| Lantern_Base | box, beveled | 0.14 × 0.06 × 0.14 | -0.86, 0.15, -0.3 | #56606A | 28 | hull |
| Lantern_Globe | lantern globe, 8-sided | 0.1 × 0.12 × 0.1 | -0.86, 0.25, -0.3 | #E8A43A | 48 | hull |
| Strap_A | leather strap | 0.06 × 0.036 × 0.9 | 0.16, 0.39, 0 | #6B4630 | 44 | hull |
| Strap_B | leather strap | 0.06 × 0.036 × 0.9 | 0.66, 0.39, 0 | #6B4630 | 44 | hull |
| Buckle_A | buckle | 0.09 × 0.06 × 0.1 | 0.16, 0.39, 0.28 | #8B939C | 16 | hull |
| Buckle_B | buckle | 0.09 × 0.06 × 0.1 | 0.66, 0.39, 0.28 | #8B939C | 16 | hull |

## Ink (all hulled parts, class thickness 0.008 m)

- **Ink mesh:** `BaseBedroll_ink`
- Solidify 0.008 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Class ink thickness from `models/STYLE_BLENDER.md` (base = 0.008 m).
- **Hull manifest:** 14 hull, 0 detail parts (14 rows). Hull: Frame_Skirt, Foam_Pad, Mattress, Blanket_Main, Blanket_Roll, Pillow, Pack, Pack_Flap, Lantern_Base, Lantern_Globe, Strap_A, Strap_B, Buckle_A, Buckle_B. Detail: none.
- Hull rule: every `hull` row has min dimension ≥ 0.020 m (2 × 0.008 m ink + 0.004 m painted core). `detail` rows are only sub-threshold small parts (max dimension ≤ 0.20 m) left as painted detail on their carrier.
- Ink material `ink`: base #2A1C14, roughness 0.95, metallic 0, specular 0.10, emission 0, alpha 1. Vertex colour `Col` (Byte Color, Face Corner): light (1.00, 1.00, 1.00) for d ≥ 0.20, mid (0.80, 0.75, 0.68) for -0.25 ≤ d < 0.20, dark (0.56, 0.46, 0.38) for d < -0.25, d = dot(face normal, normalize(0.4, 0.5, 0.75)).
- Painted material `mat_base-bedroll`: one 1024 px sRGB atlas, roughness 0.95, metallic 0, specular 0.10, no other maps.

## Collision and use

- Collision box: x -1.00..1.00, y 0.00..0.45, z -0.50..0.50 m — matches Bounds and part-table AABB.
- Game collision rect: `w 2.0 × d 1.0 m`, centred on the piece origin, axis-aligned; built from `data/game/base_pieces.json` (`bedroll`), not from the mesh. Mesh stays inside it.
- Player use: sleeper/rest spot in the base; solid, low enough to step over visually but treated as a blocking piece by the footprint.

## Sheet traps

- "Owned / guest tint" is a game tint, not paint variants or extra meshes.
- "All pieces snap to 1m grid" — game grid is 2.0 m; the 2 × 1 m data footprint wins.
- Concept labels ("REST / SPAWN", "SIDE", "FRONT") are sheet chrome, not mesh text.
- Blanket folds, stitches, dirt and lantern glass are paint only; lantern is not emissive.
- Pack, straps and lantern sit on the frame volume (no hidden parts); the lantern globe is paint colour only (no emission).
- Pack, straps and lantern sit on the frame volume (no hidden parts); the lantern globe is paint colour only (no emission).
- Pack, straps and lantern sit on the frame volume (no hidden parts); the lantern globe is paint colour only (no emission).
- Pack, straps and lantern sit on the frame volume (no hidden parts); the lantern globe is paint colour only (no emission).
- Pack, straps and lantern sit on the frame volume (no hidden parts); the lantern globe is paint colour only (no emission).
- Pack, straps and lantern sit on the frame volume (no hidden parts); the lantern globe is paint colour only (no emission).
- Pack, straps and lantern sit on the frame volume (no hidden parts); the lantern globe is paint colour only (no emission).
- Pack, straps and lantern sit on the frame volume (no hidden parts); the lantern globe is paint colour only (no emission).

## Done when

- [ ] Bounds: x -1.00..1.00, y 0.00..0.45, z -0.50..0.50 m
- [ ] Collision box matches Bounds: x -1.00..1.00, y 0.00..0.45, z -0.50..0.50 m
- [ ] Budget: paint tris 768 / cap 1500; ink tris 768; total 1536 / cap 3000; draws 2 / max 2; materials 2 / max 2; atlas 1024 px; GLB < 400 KB
- [ ] Hull manifest: 14 hull, 0 detail parts (see Ink)
