# base-board-rack

- **Ref:** `base_pieces_sheet.webp` 10 Board Rack. **Id:** `base-board-rack` — **new model slot, not wired yet**: piece type `board_rack` exists in `data/game/base_pieces.json` (w 1, d 1, h 1.2) and `web/base.js` BUILDERS, and the Lee Street house has an anchor + stand-in `board_rack` in `web/base_house_site.js`; `web/model_pack.js` has no `MODEL_IDS.base.board_rack` entry yet. **File:** `models/base-board-rack/base-board-rack.glb`.
- **One line:** 1 m A-frame board rack: two timber posts, top bar, shelf rails, two stored boards/scrap planks.

## Size, grid, origin

- W × D × H: 1.00 × 1.00 × 1.20 m. Existing stand-in is 1.08 × 0.16 × 1.20 (bar only); build the visible rack inside 1.00 × 1.00 m.
- 2 m grid: `data/game/base_pieces.json` footprint `w: 1, d: 1`; sits centred inside one 2 m tile (1 × 1 tile, 0.5 m quarter-cell snap). Sheet "1 m grid" does not apply.
- Origin: ground centre, front -Z (open front of rack faces -Z; +Y up; Blender front +Y). Root node `BaseBoardRack_Root`.

## Parts (painted mesh `BaseBoardRack_Paint`, atlas `mat_base-board-rack`)

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris |
|---|---|---|---|---|---|
| Post_L | box | 0.12 × 1.20 × 0.12 | -0.44, 0.60, 0 | #43332A | 12 |
| Post_R | box | 0.12 × 1.20 × 0.12 | 0.44, 0.60, 0 | #43332A | 12 |
| Top_Bar | box | 1.00 × 0.10 × 0.16 | 0, 1.15, 0 | #907060 | 12 |
| Mid_Rail | box | 0.88 × 0.08 × 0.10 | 0, 0.68, 0.04 | #6A5040 | 12 |
| Bottom_Rail | box | 0.96 × 0.08 × 0.20 | 0, 0.18, 0 | #6A5040 | 12 |
| Foot_L | box | 0.16 × 0.08 × 0.60 | -0.44, 0.04, 0 | #43332A | 12 |
| Foot_R | box | 0.16 × 0.08 × 0.60 | 0.44, 0.04, 0 | #43332A | 12 |
| Board_Deck_A | box | 0.24 × 1.02 × 0.05 | -0.14, 0.66, -0.05, rot Z 6° | #D6C3A3 | 12 |
| Board_Deck_B | box | 0.22 × 0.98 × 0.05 | 0.18, 0.65, 0.02, rot Z -5° | #B98854 | 12 |
| Plank_A | box | 0.16 × 0.92 × 0.04 | -0.32, 0.62, 0.00, rot Z 4° | #6A5040 | 12 |
| Plank_B | box | 0.16 × 0.88 × 0.04 | 0.34, 0.60, -0.02, rot Z -4° | #6A5040 | 12 |
| Nail_Caps | paint only | — | post/bar joints | #56606A | 0 |

**Budget:** atlas ≤ 1024 px. Paint tris ≤ 140 (ceiling 6,000). Ink tris ≤ paint. Total ≤ 280 (ceiling 20,000; `item` cap 3,000). Draws: 2 (paint + ink). GLB < 1.5 MB (aim < 400 KB).

## Ink (all parts)

- One shell `BaseBoardRack_ink`: duplicate of painted mesh, Solidify 0.012 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Material `ink`: #2A1C14, roughness 0.95, metallic 0, specular 0.10, emission 0, alpha 1.
- Vertex colour `Col` (Byte Color, Face Corner): light (1.00, 1.00, 1.00) d ≥ 0.20; mid (0.80, 0.75, 0.68) -0.25 ≤ d < 0.20; dark (0.56, 0.46, 0.38) d < -0.25; d = dot(face normal, normalize(0.4, 0.5, 0.75)).
- Painted material `mat_base-board-rack`: one 1024 px sRGB atlas, roughness 0.95, metallic 0, specular 0.10, no other maps.
- Hand rule: parts over 0.20 m are hulled; only ≤ 0.20 m parts (none here) stay paint only. Coverage ≤ 0.085 m. Overrides `STYLE_BLENDER.md` thickness table.

## Collision and use

- Game collision rect once wired: `w 1.0 × d 1.0 m` from `data/game/base_pieces.json`; mesh stays inside it. On the Lee Street house the existing land-side rack collider is the bar rect `x 0.54 × y 0.20 m` at the carport; the placed `board_rack` piece keeps the 1 × 1 m footprint. `solid: true` when placed.
- Player use: comfort piece (board comfort +1/+2). When placed under the carport anchor, keep the stored boards inside the 1 × 1 m cell; do not add loose boards outside.

## Sheet traps

- **Not wired:** `web/model_pack.js` has no `base.board_rack` id yet, so the game draws the old builder / stand-in until the code lane adds it. Do not edit `web/`.
- "Holds planks / scrap. Visual fill count." is game tint logic; build the full rack (2 boards + 2 planks) as one model, no fill variants.
- "All pieces snap to 1m grid" — game grid is 2.0 m; 1 × 1 m data footprint wins.
- Concept labels ("STORAGE / BUILD", "SIDE") are sheet chrome, not mesh text.

## Done when

- [ ] Bounds x ±0.50, z ±0.50, y 0.00–1.20; root `BaseBoardRack_Root`.
- [ ] Paint tris ≤ 140; ink ≤ paint; 2 draws; atlas ≤ 1024; GLB plain < 1.5 MB; `audit_model.py` passes.
- [ ] `BaseBoardRack_ink` 0.012 m, flipped, rim off, material checks pass; all parts > 0.20 m hulled; coverage ≤ 0.085 m.
- [ ] Rack free of readable text; board decks show no readable brand word.
