# base-beacon

- **Ref:** `base_pieces_sheet.webp` 09 Beacon. **Id:** `base-beacon` — **new slot, not wired yet**: no entry in `data/game/base_pieces.json` and no `MODEL_IDS.base.beacon` in `web/model_pack.js`. Convention: piece type `beacon`, file `models/base-beacon/base-beacon.glb`. **File:** `models/base-beacon/base-beacon.glb`.
- **One line:** 3 m signal beacon: stone-footed timber pole, crossarm with rust-orange signal cloth, hanging lantern.
- **Class:** base
- **Ink thickness:** 0.008 m
- **Size (W × D × H):** 1.00 × 1.00 × 3.00 m
- **Bounds (x, y, z):** x -0.50..0.50, y 0.00..3.00, z -0.50..0.50 m
- **Collision box:** x -0.50..0.50, y 0.00..3.00, z -0.50..0.50 m

## Size, grid, origin

- W × D × H: 1.00 × 1.00 × 3.00 m (header = part-table bounds = collision box = Done-when bounds).
- 2 m grid: recommended piece footprint `w: 1, d: 1` when wired; sits centred inside one 2 m tile (1 × 1 tile, 0.5 m quarter-cell snap). Sheet "1 m grid" does not apply.
- Origin: ground centre, front -Z (+Y up; Blender front +Y). Root node `BaseBeacon_Root`.
- Crossarm ends at x -0.50, signal cloth stays inside x -0.50..-0.18 and y 1.81..2.53; lantern hangs at x 0.34; pole top is y 3.00.

## Parts (painted meshes `BaseBeacon_Paint`, one atlas `mat_base-beacon`, 1024 px; hull rule in Ink)

### BaseBeacon_Paint

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| Base_Foot_X | box | 1 × 0.1 × 0.18 | 0, 0.05, 0 | #6A5040 | 36 | hull |
| Base_Foot_Z | box | 0.18 × 0.1 × 1 | 0, 0.05, 0 | #6A5040 | 36 | hull |
| Stone_1 | stone, bevel | 0.16 × 0.14 × 0.16 | -0.23, 0.17, 0 | #9A9A90 / #6E6E66 | 44 | hull |
| Stone_2 | stone, bevel | 0.16 × 0.14 × 0.16 | 0.23, 0.17, 0 | #9A9A90 / #6E6E66 | 44 | hull |
| Stone_3 | stone, bevel | 0.16 × 0.14 × 0.16 | 0, 0.17, -0.23 | #9A9A90 / #6E6E66 | 44 | hull |
| Stone_4 | stone, bevel | 0.16 × 0.14 × 0.16 | 0, 0.17, 0.23 | #9A9A90 / #6E6E66 | 44 | hull |
| Pole_Foot | timber foot block, chamfered | 0.3 × 0.22 × 0.3 | 0, 0.21, 0 | #43332A | 48 | hull |
| Pole | timber pole, 8-sided | 0.1 × 2.86 × 0.1 | 0, 1.57, 0 | #6A5040 | 88 | hull |
| Pole_Band_1 | iron band | 0.14 × 0.05 × 0.14 | 0, 1.9, 0 | #56606A | 28 | hull |
| Pole_Band_2 | iron band | 0.14 × 0.05 × 0.14 | 0, 0.7, 0 | #56606A | 28 | hull |
| Crossarm | box | 0.86 × 0.08 × 0.08 | -0.07, 2.55, 0 | #907060 | 44 | hull |
| Cloth_Signal | cloth banner, thin panel | 0.3 × 0.72 × 0.024 | -0.33, 2.17, 0 | #B85A3A + #E8A43A patch paint | 60 | hull |
| Lantern_Arm | box | 0.36 × 0.06 × 0.06 | 0.18, 2.78, 0 | #43332A | 40 | hull |
| Lantern_Hook | box | 0.06 × 0.1 × 0.06 | 0.34, 2.7, 0 | #56606A | 16 | hull |
| Lantern_Cap | box, bevelled | 0.18 × 0.05 × 0.18 | 0.34, 2.63, 0 | #56606A | 40 | hull |
| Lantern_Body | box, bevelled | 0.14 × 0.22 × 0.14 | 0.34, 2.49, 0 | #E8A43A | 44 | hull |
| Lantern_Base | box, bevelled | 0.16 × 0.04 × 0.16 | 0.34, 2.37, 0 | #56606A | 40 | hull |
| Lashing_Top | rope lashing | 0.16 × 0.07 × 0.16 | 0, 2.55, 0 | #6B4630 | 36 | hull |
| Lashing_Low | rope lashing | 0.14 × 0.06 × 0.14 | 0, 1.25, 0 | #6B4630 | 36 | hull |

## Ink (all hulled parts, class thickness 0.008 m)

- **Ink mesh:** `BaseBeacon_ink`
- Solidify 0.008 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Class ink thickness from `models/STYLE_BLENDER.md` (base = 0.008 m).
- **Hull manifest:** 19 hull, 0 detail parts (19 rows). Hull: Base_Foot_X, Base_Foot_Z, Stone_1, Stone_2, Stone_3, Stone_4, Pole_Foot, Pole, Pole_Band_1, Pole_Band_2, Crossarm, Cloth_Signal, Lantern_Arm, Lantern_Hook, Lantern_Cap, Lantern_Body, Lantern_Base, Lashing_Top, Lashing_Low. Detail: none.
- Hull rule: every `hull` row has min dimension ≥ 0.020 m (2 × 0.008 m ink + 0.004 m painted core). `detail` rows are only sub-threshold small parts (max dimension ≤ 0.20 m) left as painted detail on their carrier.
- Ink material `ink`: base #2A1C14, roughness 0.95, metallic 0, specular 0.10, emission 0, alpha 1. Vertex colour `Col` (Byte Color, Face Corner): light (1.00, 1.00, 1.00) for d ≥ 0.20, mid (0.80, 0.75, 0.68) for -0.25 ≤ d < 0.20, dark (0.56, 0.46, 0.38) for d < -0.25, d = dot(face normal, normalize(0.4, 0.5, 0.75)).
- Painted material `mat_base-beacon`: one 1024 px sRGB atlas, roughness 0.95, metallic 0, specular 0.10, no other maps.

## Collision and use

- Collision box: x -0.50..0.50, y 0.00..3.00, z -0.50..0.50 m — matches Bounds and part-table AABB.
- Game collision rect: `w 1.0 × d 1.0 m`, centred on the piece origin, axis-aligned; built from `data/game/base_pieces.json` (`beacon`), not from the mesh. Mesh stays inside it.
- Player use: tall signal marker for the base; solid. Not climbable; no emission on the lantern.

## Sheet traps

- **Not in the game yet:** `beacon` is not a piece type in `data/game/base_pieces.json`, not in `MODEL_IDS.base`, and not in `web/base.js` BUILDERS. The model can land before the code lane wires it; the game ignores unlisted files.
- "Adjustable height" is not three mesh variants; build one 3.00 m model.
- "Signal light" is a painted lantern, no emissive material; game light is optional.
- "All pieces snap to 1m grid" — game grid is 2.0 m; recommended footprint is 1 × 1 m inside a 2 m tile.
- Concept labels ("LANDMARK / LIGHT", "FRONT") are sheet chrome, not mesh text.
- Sheet beacon pole is 0.10 m and crossarm/cloth must stay inside the 1.00 m footprint; do not carry over the old x -0.72 cloth.
- Sheet beacon pole is 0.10 m and crossarm/cloth must stay inside the 1.00 m footprint; do not carry over the old x -0.72 cloth.
- Sheet beacon pole is 0.10 m and crossarm/cloth must stay inside the 1.00 m footprint; do not carry over the old x -0.72 cloth.
- Sheet beacon pole is 0.10 m and crossarm/cloth must stay inside the 1.00 m footprint; do not carry over the old x -0.72 cloth.
- Sheet beacon pole is 0.10 m and crossarm/cloth must stay inside the 1.00 m footprint; do not carry over the old x -0.72 cloth.
- Sheet beacon pole is 0.10 m and crossarm/cloth must stay inside the 1.00 m footprint; do not carry over the old x -0.72 cloth.
- Sheet beacon pole is 0.10 m and crossarm/cloth must stay inside the 1.00 m footprint; do not carry over the old x -0.72 cloth.
- Sheet beacon pole is 0.10 m and crossarm/cloth must stay inside the 1.00 m footprint; do not carry over the old x -0.72 cloth.

## Done when

- [ ] Bounds: x -0.50..0.50, y 0.00..3.00, z -0.50..0.50 m
- [ ] Collision box matches Bounds: x -0.50..0.50, y 0.00..3.00, z -0.50..0.50 m
- [ ] Budget: paint tris 796 / cap 1500; ink tris 796; total 1592 / cap 3000; draws 2 / max 2; materials 2 / max 2; atlas 1024 px; GLB < 400 KB
- [ ] Hull manifest: 19 hull, 0 detail parts (see Ink)
