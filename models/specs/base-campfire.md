# base-campfire

- **Ref:** `base_pieces_sheet.webp` 04 Campfire. **Id:** `base-campfire` (game type `campfire`, `MODEL_IDS.base.campfire`). **File:** `models/base-campfire/base-campfire.glb` (replaces the old GLB).
- **One line:** 1 m stone-ring campfire with charred logs, low flame, tripod and hanging tin pot.

## Size, grid, origin

- W × D × H: 1.00 × 1.00 × 0.50 m. Visible mesh must stay inside 1.00 × 1.00 m (existing GLB is 0.973 × 0.961 × 0.507).
- 2 m grid: `data/game/base_pieces.json` footprint `w: 1, d: 1`; sits centred inside one 2 m tile (1 × 1 tile, 0.5 m quarter-cell snap). Sheet "1 m grid" does not apply.
- Origin: ground centre, front -Z (+Y up; Blender front +Y). Root node `BaseCampfire_Root`.

## Parts (painted mesh `BaseCampfire_Paint`, atlas `mat_base-campfire`)

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris |
|---|---|---|---|---|---|
| Stone_1..8 | box ×8, on Ø0.72 ring | 0.18 × 0.14 × 0.16 each | ring radius 0.36, y 0.07, every 45° | #9A9A90 / #6E6E66 alternate | 96 |
| Ash_Bed | cylinder Ø0.60 × 0.06 | 0.60 × 0.06 × 0.60 | 0, 0.03, 0 | #6A6560 | 16 |
| Log_A..C | box ×3, 120° apart | 0.48 × 0.10 × 0.10 each | 0, 0.13, 0, rot Y 0 / 60 / 120° | #2A1C14 ends #6A5040 | 36 |
| Embers | box | 0.26 × 0.05 × 0.26 | 0, 0.11, 0 | #C85A28 | 12 |
| Flame | cone Ø0.22 × 0.34 | 0.22 × 0.34 × 0.22 | 0, 0.31, 0 | #E8A43A, core #F2D08A paint | 16 |
| Tripod_Leg_A..C | box ×3, splayed | 0.04 × 0.52 × 0.04 each | base radius 0.26, y 0.25; tops meet at 0, 0.50, 0 | #56606A | 36 |
| Tripod_Bar | box | 0.10 × 0.05 × 0.10 | 0, 0.49, 0 | #A6512A | 12 |
| Pot_Body | cylinder Ø0.22 × 0.16 | 0.22 × 0.16 × 0.22 | 0, 0.40, 0 | #8B939C | 20 |
| Pot_Bail | box | 0.20 × 0.02 × 0.02 | 0, 0.49, 0 | #56606A | 12 |

**Budget:** atlas ≤ 1024 px. Paint tris ≤ 280 (ceiling 6,000). Ink tris ≤ paint. Total ≤ 560 (ceiling 20,000; `item` cap 3,000). Draws: 2 (paint + ink). GLB < 1.5 MB (aim < 400 KB).

## Ink (all parts)

- One shell `BaseCampfire_ink`: duplicate of painted mesh, Solidify 0.012 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Material `ink`: #2A1C14, roughness 0.95, metallic 0, specular 0.10, emission 0, alpha 1.
- Vertex colour `Col` (Byte Color, Face Corner): light (1.00, 1.00, 1.00) d ≥ 0.20; mid (0.80, 0.75, 0.68) -0.25 ≤ d < 0.20; dark (0.56, 0.46, 0.38) d < -0.25; d = dot(face normal, normalize(0.4, 0.5, 0.75)).
- Painted material `mat_base-campfire`: one 1024 px sRGB atlas, roughness 0.95, metallic 0, specular 0.10, no other maps.
- Hand rule: parts over 0.20 m are hulled (flame 0.34 m is hulled); only parts ≤ 0.20 m stay paint only. Coverage ≤ 0.085 m. Overrides `STYLE_BLENDER.md` thickness table.

## Collision and use

- Game collision rect: `w 1.0 × d 1.0 m` from `data/game/base_pieces.json`. `campfire` is a walkthrough type (`WALKTHROUGH_TYPES` in `web/base.js`), so the rect does not stop the player or enemies; it only reserves the cell and blocks overlapping builds.
- Player use: warmth/light piece; the game adds its own fire light. Keep the flame as painted geometry with no emissive material.

## Sheet traps

- "Warm light radius" is game logic, not mesh geometry or emission.
- "All pieces snap to 1m grid" — game grid is 2.0 m; the 1 × 1 m footprint is the data footprint.
- Concept labels ("SURVIVAL / LIGHT", "SIDE", "FRONT") are sheet chrome, not mesh text.
- Do not model smoke, glow sprites or ash decals outside the 1 × 1 m rect.

## Done when

- [ ] Bounds x ±0.50, z ±0.50, y 0.00–0.50; root `BaseCampfire_Root`.
- [ ] Paint tris ≤ 280; ink ≤ paint; 2 draws; atlas ≤ 1024; GLB plain < 1.5 MB; `audit_model.py` passes.
- [ ] `BaseCampfire_ink` 0.012 m, flipped, rim off, material checks pass; parts > 0.20 m hulled; coverage ≤ 0.085 m.
- [ ] No emissive material; game loads `new:base-campfire` with no warning.
