# base-bedroll

- **Ref:** `base_pieces_sheet.webp` 05 Bedroll. **Id:** `base-bedroll` (game type `bedroll`, `MODEL_IDS.base.bedroll`). **File:** `models/base-bedroll/base-bedroll.glb` (replaces the old GLB).
- **One line:** 2 × 1 m bedroll on a low frame: olive blanket, cream pillow, pack and lantern.

## Size, grid, origin

- W × D × H: 2.00 × 1.00 × 0.45 m. Mat/bedding top at 0.25 m; pack/lantern rise to 0.45 m (existing GLB is 1.96 × 1.00 × 0.45).
- 2 m grid: `data/game/base_pieces.json` footprint `w: 2, d: 1`; one 2 m tile × half tile (0.5 m quarter-cell snap). Sheet "1 m grid" does not apply.
- Origin: ground centre, front -Z (+Y up; Blender front +Y). Head end at -X, foot end at +X. Root node `BaseBedroll_Root`.

## Parts (painted mesh `BaseBedroll_Paint`, atlas `mat_base-bedroll`)

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris |
|---|---|---|---|---|---|
| Frame_Skirt | box | 1.90 × 0.10 × 0.90 | 0, 0.05, 0 | #6A5040 | 12 |
| Foam_Pad | box | 1.84 × 0.12 × 0.88 | 0, 0.16, 0 | #B59E78 | 12 |
| Mattress | box | 1.76 × 0.10 × 0.84 | 0.02, 0.27, 0 | #D6C3A3 | 12 |
| Blanket_Main | box | 1.06 × 0.10 × 0.90 | 0.34, 0.33, 0 | #6E7048 | 12 |
| Blanket_Roll | box | 0.30 × 0.14 × 0.82 | 0.82, 0.31, 0 | #5A5E3C | 12 |
| Pillow | box | 0.36 × 0.15 × 0.62 | -0.66, 0.31, 0 | #D6C3A3 | 12 |
| Pack | box | 0.32 × 0.30 × 0.40 | -0.82, 0.26, 0.24 | #B59E78 | 12 |
| Pack_Flap | box | 0.34 × 0.08 × 0.42 | -0.82, 0.40, 0.24 | #6B4630 | 12 |
| Lantern_Base | box | 0.14 × 0.06 × 0.14 | -0.84, 0.22, -0.26 | #56606A | 12 |
| Lantern_Globe | box | 0.10 × 0.12 × 0.10 | -0.84, 0.31, -0.26 | #E8A43A | 12 |
| Strap_A | box | 0.06 × 0.04 × 0.92 | 0.14, 0.38, 0 | #6B4630 | 12 |
| Strap_B | box | 0.06 × 0.04 × 0.92 | 0.62, 0.38, 0 | #6B4630 | 12 |
| Dirt_Patch | paint only | — | outer frame corners | #5C4A3A | 0 |

**Budget:** atlas ≤ 1024 px. Paint tris ≤ 150 (ceiling 6,000). Ink tris ≤ paint. Total ≤ 300 (ceiling 20,000; `item` cap 3,000). Draws: 2 (paint + ink). GLB < 1.5 MB (aim < 400 KB).

## Ink (all parts)

- One shell `BaseBedroll_ink`: duplicate of painted mesh, Solidify 0.012 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Material `ink`: #2A1C14, roughness 0.95, metallic 0, specular 0.10, emission 0, alpha 1.
- Vertex colour `Col` (Byte Color, Face Corner): light (1.00, 1.00, 1.00) d ≥ 0.20; mid (0.80, 0.75, 0.68) -0.25 ≤ d < 0.20; dark (0.56, 0.46, 0.38) d < -0.25; d = dot(face normal, normalize(0.4, 0.5, 0.75)).
- Painted material `mat_base-bedroll`: one 1024 px sRGB atlas, roughness 0.95, metallic 0, specular 0.10, no other maps.
- Hand rule: parts over 0.20 m are hulled; only parts ≤ 0.20 m stay paint only. Coverage ≤ 0.085 m. Overrides `STYLE_BLENDER.md` thickness table.

## Collision and use

- Game collision rect: `w 2.0 × d 1.0 m` from `data/game/base_pieces.json`. `bedroll` is a walkthrough type (`web/base.js`), so the rect does not block movement; it reserves the cell and blocks overlapping builds.
- Player use: rest/spawn piece. "Owned / guest tint" is applied by the game to the whole piece; do not bake owner/guest variants.

## Sheet traps

- "Owned / guest tint" is a game tint, not paint variants or extra meshes.
- "All pieces snap to 1m grid" — game grid is 2.0 m; the 2 × 1 m data footprint wins.
- Concept labels ("REST / SPAWN", "SIDE", "FRONT") are sheet chrome, not mesh text.
- Blanket folds, stitches, dirt and lantern glass are paint only; lantern is not emissive.

## Done when

- [ ] Bounds x ±1.00, z ±0.50, y 0.00–0.45; root `BaseBedroll_Root`.
- [ ] Paint tris ≤ 150; ink ≤ paint; 2 draws; atlas ≤ 1024; GLB plain < 1.5 MB; `audit_model.py` passes.
- [ ] `BaseBedroll_ink` 0.012 m, flipped, rim off, material checks pass; parts > 0.20 m hulled; coverage ≤ 0.085 m.
- [ ] Head end at -X; game loads `new:base-bedroll` with no warning.
