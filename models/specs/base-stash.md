# base-stash

- **Ref:** `base_pieces_sheet.webp` 06 Stash. **Id:** `base-stash` (game type `stash`, `MODEL_IDS.base.stash`). **File:** `models/base-stash/base-stash.glb` (replaces the old GLB).
- **One line:** 1 m pallet-board storage crate with metal corner brackets, hasp/padlock and half tarp.
- **Class:** base
- **Ink thickness:** 0.008 m
- **Size (W × D × H):** 1.00 × 1.00 × 0.80 m
- **Bounds (x, y, z):** x -0.50..0.50, y 0.00..0.80, z -0.50..0.50 m
- **Collision box:** x -0.50..0.50, y 0.00..0.80, z -0.50..0.50 m

## Size, grid, origin

- W × D × H: 1.00 × 1.00 × 0.80 m (header = part-table bounds = collision box = Done-when bounds).
- 2 m grid: `data/game/base_pieces.json` footprint `w: 1, d: 1`; sits centred inside one 2 m tile (1 × 1 tile, 0.5 m quarter-cell snap). Sheet "1 m grid" does not apply.
- Origin: ground centre, front -Z (hasp/lock side faces -Z; +Y up; Blender front +Y). Root node `BaseStash_Root`.
- Visible mesh fills 1.00 × 1.00 × 0.80 m: handles reach x ±0.50, padlock front reaches z -0.50, tarp ridge top is 0.80 m; crate body is 0.94 × 0.88 m.

## Parts (painted meshes `BaseStash_Paint`, one atlas `mat_base-stash`, 1024 px; hull rule in Ink)

### BaseStash_Paint

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| Crate_Body | plank crate, chamfered | 0.94 × 0.56 × 0.88 | 0, 0.34, 0 | #B98854 | 60 | hull |
| Foot_FL | foot block | 0.12 × 0.06 × 0.12 | -0.39, 0.03, -0.36 | #43332A | 28 | hull |
| Foot_FR | foot block | 0.12 × 0.06 × 0.12 | 0.39, 0.03, -0.36 | #43332A | 28 | hull |
| Foot_RL | foot block | 0.12 × 0.06 × 0.12 | -0.39, 0.03, 0.36 | #43332A | 28 | hull |
| Foot_RR | foot block | 0.12 × 0.06 × 0.12 | 0.39, 0.03, 0.36 | #43332A | 28 | hull |
| Crate_Lid | lid, chamfered | 0.98 × 0.08 × 0.92 | 0, 0.66, 0 | #907060 | 60 | hull |
| Corner_1 | iron corner bracket | 0.1 × 0.12 × 0.1 | -0.44, 0.66, -0.41 | #56606A | 36 | hull |
| Corner_2 | iron corner bracket | 0.1 × 0.12 × 0.1 | 0.44, 0.66, -0.41 | #56606A | 36 | hull |
| Corner_3 | iron corner bracket | 0.1 × 0.12 × 0.1 | -0.44, 0.66, 0.41 | #56606A | 36 | hull |
| Corner_4 | iron corner bracket | 0.1 × 0.12 × 0.1 | 0.44, 0.66, 0.41 | #56606A | 36 | hull |
| Tarp_Half | tarp sheet, folded edge | 0.46 × 0.036 × 1 | -0.25, 0.72, 0 | #6E7048 | 48 | hull |
| Tarp_Ridge | tarp ridge fold | 0.3 × 0.08 × 1 | -0.25, 0.76, 0 | #5A5E3C | 44 | hull |
| Hasp | hasp plate | 0.14 × 0.16 × 0.04 | 0, 0.6, -0.47 | #8B939C | 28 | hull |
| Padlock | padlock | 0.1 × 0.12 × 0.06 | 0, 0.52, -0.47 | #8B939C | 28 | hull |
| Handle_L | carry handle | 0.06 × 0.1 × 0.1 | -0.47, 0.42, 0 | #6B4630 | 28 | hull |
| Handle_R | carry handle | 0.06 × 0.1 × 0.1 | 0.47, 0.42, 0 | #6B4630 | 28 | hull |
| Batten_L | front batten | 0.08 × 0.5 × 0.036 | -0.3, 0.34, -0.455 | #6A5040 | 36 | hull |
| Batten_R | front batten | 0.08 × 0.5 × 0.036 | 0.3, 0.34, -0.455 | #6A5040 | 36 | hull |

## Ink (all hulled parts, class thickness 0.008 m)

- **Ink mesh:** `BaseStash_ink`
- Solidify 0.008 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Class ink thickness from `models/STYLE_BLENDER.md` (base = 0.008 m).
- **Hull manifest:** 18 hull, 0 detail parts (18 rows). Hull: Crate_Body, Foot_FL, Foot_FR, Foot_RL, Foot_RR, Crate_Lid, Corner_1, Corner_2, Corner_3, Corner_4, Tarp_Half, Tarp_Ridge, Hasp, Padlock, Handle_L, Handle_R, Batten_L, Batten_R. Detail: none.
- Hull rule: every `hull` row has min dimension ≥ 0.020 m (2 × 0.008 m ink + 0.004 m painted core). `detail` rows are only sub-threshold small parts (max dimension ≤ 0.20 m) left as painted detail on their carrier.
- Ink material `ink`: base #2A1C14, roughness 0.95, metallic 0, specular 0.10, emission 0, alpha 1. Vertex colour `Col` (Byte Color, Face Corner): light (1.00, 1.00, 1.00) for d ≥ 0.20, mid (0.80, 0.75, 0.68) for -0.25 ≤ d < 0.20, dark (0.56, 0.46, 0.38) for d < -0.25, d = dot(face normal, normalize(0.4, 0.5, 0.75)).
- Painted material `mat_base-stash`: one 1024 px sRGB atlas, roughness 0.95, metallic 0, specular 0.10, no other maps.

## Collision and use

- Collision box: x -0.50..0.50, y 0.00..0.80, z -0.50..0.50 m — matches Bounds and part-table AABB.
- Game collision rect: `w 1.0 × d 1.0 m`, centred on the piece origin, axis-aligned; built from `data/game/base_pieces.json` (`stash`), not from the mesh. Mesh stays inside it.
- Player use: base storage crate; solid. Loot/inventory is game-side; the hasp/padlock read as closed.

## Sheet traps

- "Lockable crate / trunk. Visual loot tier glow." — no glow mesh/emissive; game owns any highlight.
- "All pieces snap to 1m grid" — game grid is 2.0 m; 1 × 1 m data footprint wins.
- The sheet's blank stencil marks stay blank paint; no readable text or glyph geometry.
- Corner brackets, hasp, padlock and plank lines are paint/geometry as listed; no chain links as extra loose parts outside the 1 × 1 m rect.
- Tarp ridge sits on top of the tarp half (not buried); padlock front reaches exactly z -0.50 inside the 1.00 m footprint.
- Tarp ridge sits on top of the tarp half (not buried); padlock front reaches exactly z -0.50 inside the 1.00 m footprint.
- Tarp ridge sits on top of the tarp half (not buried); padlock front reaches exactly z -0.50 inside the 1.00 m footprint.
- Tarp ridge sits on top of the tarp half (not buried); padlock front reaches exactly z -0.50 inside the 1.00 m footprint.
- Tarp ridge sits on top of the tarp half (not buried); padlock front reaches exactly z -0.50 inside the 1.00 m footprint.
- Tarp ridge sits on top of the tarp half (not buried); padlock front reaches exactly z -0.50 inside the 1.00 m footprint.
- Tarp ridge sits on top of the tarp half (not buried); padlock front reaches exactly z -0.50 inside the 1.00 m footprint.
- Tarp ridge sits on top of the tarp half (not buried); padlock front reaches exactly z -0.50 inside the 1.00 m footprint.

## Done when

- [ ] Bounds: x -0.50..0.50, y 0.00..0.80, z -0.50..0.50 m
- [ ] Collision box matches Bounds: x -0.50..0.50, y 0.00..0.80, z -0.50..0.50 m
- [ ] Budget: paint tris 652 / cap 1500; ink tris 652; total 1304 / cap 3000; draws 2 / max 2; materials 2 / max 2; atlas 1024 px; GLB < 400 KB
- [ ] Hull manifest: 18 hull, 0 detail parts (see Ink)
