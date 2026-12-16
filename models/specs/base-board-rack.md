# base-board-rack

- **Ref:** `base_pieces_sheet.webp` 10 Board Rack. **Id:** `base-board-rack` — **new model slot, not wired yet**: piece type `board_rack` exists in `data/game/base_pieces.json` (w 1, d 1, h 1.2) and `web/base.js` BUILDERS, and the Lee Street house has an anchor + stand-in `board_rack` in `web/base_house_site.js`; `web/model_pack.js` has no `MODEL_IDS.base.board_rack` entry yet. **File:** `models/base-board-rack/base-board-rack.glb`.
- **One line:** 1 m A-frame board rack: two timber posts, top bar, shelf rails, two stored boards/scrap planks.
- **Class:** base
- **Ink thickness:** 0.008 m
- **Size (W × D × H):** 1.00 × 1.00 × 1.20 m
- **Bounds (x, y, z):** x -0.50..0.50, y 0.00..1.20, z -0.50..0.50 m
- **Collision box:** x -0.50..0.50, y 0.00..1.20, z -0.50..0.50 m

## Size, grid, origin

- W × D × H: 1.00 × 1.00 × 1.20 m (header = part-table bounds = collision box = Done-when bounds).
- 2 m grid: `data/game/base_pieces.json` footprint `w: 1, d: 1`; sits centred inside one 2 m tile (1 × 1 tile, 0.5 m quarter-cell snap). Sheet "1 m grid" does not apply.
- Origin: ground centre, front -Z (open front of rack faces -Z; +Y up; Blender front +Y). Root node `BaseBoardRack_Root`.
- Visible rack fills 1.00 × 1.00 × 1.20 m; feet end at x ±0.50 and z ±0.50 (existing 1.08-wide stand-in is replaced).

## Parts (painted meshes `BaseBoardRack_Paint`, one atlas `mat_base-board-rack`, 1024 px; hull rule in Ink)

### BaseBoardRack_Paint

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| Foot_L | timber foot, chamfered | 0.16 × 0.08 × 1 | -0.42, 0.04, 0 | #43332A | 36 | hull |
| Foot_R | timber foot, chamfered | 0.16 × 0.08 × 1 | 0.42, 0.04, 0 | #43332A | 36 | hull |
| Post_FL | box | 0.12 × 0.96 × 0.12 | -0.42, 0.52, -0.1 | #43332A | 48 | hull |
| Post_FR | box | 0.12 × 0.96 × 0.12 | 0.42, 0.52, -0.1 | #43332A | 48 | hull |
| Post_BL | box | 0.12 × 1.12 × 0.12 | -0.42, 0.6, 0.1 | #43332A | 48 | hull |
| Post_BR | box | 0.12 × 1.12 × 0.12 | 0.42, 0.6, 0.1 | #43332A | 48 | hull |
| Top_Bar | box, chamfered | 1 × 0.1 × 0.16 | 0, 1.15, 0 | #907060 | 52 | hull |
| Mid_Rail | box | 0.88 × 0.08 × 0.12 | 0, 0.66, 0 | #6A5040 | 36 | hull |
| Bottom_Rail | box | 0.88 × 0.08 × 0.6 | 0, 0.14, 0 | #6A5040 | 36 | hull |
| Side_Rail_L | box | 0.08 × 0.08 × 0.44 | -0.42, 0.32, 0 | #6A5040 | 28 | hull |
| Side_Rail_R | box | 0.08 × 0.08 × 0.44 | 0.42, 0.32, 0 | #6A5040 | 28 | hull |
| Board_Deck_A | skate deck blank, rounded ends | 0.24 × 0.98 × 0.05 | -0.14, 0.64, 0 | #D6C3A3 | 60 | hull |
| Board_Deck_B | skate deck blank, rounded ends | 0.22 × 0.94 × 0.05 | 0.16, 0.62, 0 | #B98854 | 60 | hull |
| Plank_A | plank | 0.14 × 0.9 × 0.04 | -0.34, 0.6, 0 | #6A5040 | 44 | hull |
| Plank_B | plank | 0.14 × 0.86 × 0.04 | 0.34, 0.58, 0 | #6A5040 | 44 | hull |
| Rack_Slat | box | 0.84 × 0.06 × 0.06 | 0, 0.86, -0.1 | #6A5040 | 36 | hull |
| Hook_L | iron hook | 0.06 × 0.14 × 0.06 | -0.3, 1.06, -0.08 | #56606A | 16 | hull |
| Hook_R | iron hook | 0.06 × 0.14 × 0.06 | 0.3, 1.06, -0.08 | #56606A | 16 | hull |

## Ink (all hulled parts, class thickness 0.008 m)

- **Ink mesh:** `BaseBoardRack_ink`
- Solidify 0.008 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Class ink thickness from `models/STYLE_BLENDER.md` (base = 0.008 m).
- **Hull manifest:** 18 hull, 0 detail parts (18 rows). Hull: Foot_L, Foot_R, Post_FL, Post_FR, Post_BL, Post_BR, Top_Bar, Mid_Rail, Bottom_Rail, Side_Rail_L, Side_Rail_R, Board_Deck_A, Board_Deck_B, Plank_A, Plank_B, Rack_Slat, Hook_L, Hook_R. Detail: none.
- Hull rule: every `hull` row has min dimension ≥ 0.020 m (2 × 0.008 m ink + 0.004 m painted core). `detail` rows are only sub-threshold small parts (max dimension ≤ 0.20 m) left as painted detail on their carrier.
- Ink material `ink`: base #2A1C14, roughness 0.95, metallic 0, specular 0.10, emission 0, alpha 1. Vertex colour `Col` (Byte Color, Face Corner): light (1.00, 1.00, 1.00) for d ≥ 0.20, mid (0.80, 0.75, 0.68) for -0.25 ≤ d < 0.20, dark (0.56, 0.46, 0.38) for d < -0.25, d = dot(face normal, normalize(0.4, 0.5, 0.75)).
- Painted material `mat_base-board-rack`: one 1024 px sRGB atlas, roughness 0.95, metallic 0, specular 0.10, no other maps.

## Collision and use

- Collision box: x -0.50..0.50, y 0.00..1.20, z -0.50..0.50 m — matches Bounds and part-table AABB.
- Game collision rect: `w 1.0 × d 1.0 m`, centred on the piece origin, axis-aligned; built from `data/game/base_pieces.json` (`board_rack`), not from the mesh. Mesh stays inside it.
- Player use: stores boards/planks at the base; solid. No interaction animation on the rack itself.

## Sheet traps

- **Not wired:** `web/model_pack.js` has no `base.board_rack` id yet, so the game draws the old builder / stand-in until the code lane adds it. Do not edit `web/`.
- "Holds planks / scrap. Visual fill count." is game tint logic; build the full rack (2 boards + 2 planks) as one model, no fill variants.
- "All pieces snap to 1m grid" — game grid is 2.0 m; 1 × 1 m data footprint wins.
- Concept labels ("STORAGE / BUILD", "SIDE") are sheet chrome, not mesh text.
- Feet, posts and boards all stay inside x ±0.50 and z ±0.50; nothing is inside another part's bounding box.
- Feet, posts and boards all stay inside x ±0.50 and z ±0.50; nothing is inside another part's bounding box.
- Feet, posts and boards all stay inside x ±0.50 and z ±0.50; nothing is inside another part's bounding box.
- Feet, posts and boards all stay inside x ±0.50 and z ±0.50; nothing is inside another part's bounding box.
- Feet, posts and boards all stay inside x ±0.50 and z ±0.50; nothing is inside another part's bounding box.
- Feet, posts and boards all stay inside x ±0.50 and z ±0.50; nothing is inside another part's bounding box.
- Feet, posts and boards all stay inside x ±0.50 and z ±0.50; nothing is inside another part's bounding box.
- Feet, posts and boards all stay inside x ±0.50 and z ±0.50; nothing is inside another part's bounding box.

## Done when

- [ ] Bounds: x -0.50..0.50, y 0.00..1.20, z -0.50..0.50 m
- [ ] Collision box matches Bounds: x -0.50..0.50, y 0.00..1.20, z -0.50..0.50 m
- [ ] Budget: paint tris 720 / cap 1500; ink tris 720; total 1440 / cap 3000; draws 2 / max 2; materials 2 / max 2; atlas 1024 px; GLB < 400 KB
- [ ] Hull manifest: 18 hull, 0 detail parts (see Ink)
