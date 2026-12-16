# base-stash

- **Ref:** `base_pieces_sheet.webp` 06 Stash. **Id:** `base-stash` (game type `stash`, `MODEL_IDS.base.stash`). **File:** `models/base-stash/base-stash.glb` (replaces the old GLB).
- **One line:** 1 m pallet-board storage crate with metal corner brackets, hasp/padlock and half tarp.

## Size, grid, origin

- W × D × H: 1.00 × 1.00 × 0.80 m. Crate body 0.94 × 0.88 m, lid top 0.69 m, lock/hasp top 0.80 m (existing GLB is 1.014 × 0.923 × 0.793).
- 2 m grid: `data/game/base_pieces.json` footprint `w: 1, d: 1`; sits centred inside one 2 m tile (1 × 1 tile, 0.5 m quarter-cell snap). Sheet "1 m grid" does not apply.
- Origin: ground centre, front -Z (hasp/lock side faces -Z; +Y up; Blender front +Y). Root node `BaseStash_Root`.

## Parts (painted mesh `BaseStash_Paint`, atlas `mat_base-stash`)

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris |
|---|---|---|---|---|---|
| Crate_Body | box | 0.94 × 0.58 × 0.88 | 0, 0.32, 0 | #B98854 | 12 |
| Crate_Lid | box | 0.98 × 0.10 × 0.92 | 0, 0.66, 0 | #907060 | 12 |
| Foot_FL/FR/RL/RR | box ×4 | 0.12 × 0.06 × 0.12 | ±0.39, 0.03, ±0.36 | #43332A | 48 |
| Corner_1..4 | box ×4 | 0.10 × 0.12 × 0.10 | ±0.45, 0.62, ±0.42 | #56606A | 48 |
| Tarp_Half | box | 0.48 × 0.04 × 0.94 | -0.24, 0.73, 0 | #6E7048 | 12 |
| Hasp | box | 0.14 × 0.16 × 0.05 | 0, 0.60, -0.47 | #8B939C | 12 |
| Padlock | box | 0.09 × 0.10 × 0.06 | 0, 0.53, -0.50 | #8B939C | 12 |
| Handle_L | box | 0.05 × 0.10 × 0.06 | -0.47, 0.46, 0 | #6B4630 | 12 |
| Handle_R | box | 0.05 × 0.10 × 0.06 | 0.47, 0.46, 0 | #6B4630 | 12 |
| Plank_Lines | paint only | — | crate body faces | #6A5040 | 0 |
| Stencil_Mark | paint only | — | body front, blank rectangle | #6A5040 | 0 |

**Budget:** atlas ≤ 1024 px. Paint tris ≤ 190 (ceiling 6,000). Ink tris ≤ paint. Total ≤ 380 (ceiling 20,000; `item` cap 3,000). Draws: 2 (paint + ink). GLB < 1.5 MB (aim < 400 KB).

## Ink (all parts)

- One shell `BaseStash_ink`: duplicate of painted mesh, Solidify 0.012 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Material `ink`: #2A1C14, roughness 0.95, metallic 0, specular 0.10, emission 0, alpha 1.
- Vertex colour `Col` (Byte Color, Face Corner): light (1.00, 1.00, 1.00) d ≥ 0.20; mid (0.80, 0.75, 0.68) -0.25 ≤ d < 0.20; dark (0.56, 0.46, 0.38) d < -0.25; d = dot(face normal, normalize(0.4, 0.5, 0.75)).
- Painted material `mat_base-stash`: one 1024 px sRGB atlas, roughness 0.95, metallic 0, specular 0.10, no other maps.
- Hand rule: parts over 0.20 m are hulled; only parts ≤ 0.20 m stay paint only. Coverage ≤ 0.085 m. Overrides `STYLE_BLENDER.md` thickness table.

## Collision and use

- Game collision rect: `w 1.0 × d 1.0 m` from `data/game/base_pieces.json`; mesh stays inside it (handles end at x ±0.495). `solid: true`: blocks the player and enemies.
- Player use: stores loot; tap to open the stash summary. A closed/blocked stash is a raid target. Do not add a hinge; the lid stays closed.

## Sheet traps

- "Lockable crate / trunk. Visual loot tier glow." — no glow mesh/emissive; game owns any highlight.
- "All pieces snap to 1m grid" — game grid is 2.0 m; 1 × 1 m data footprint wins.
- The sheet's blank stencil marks stay blank paint; no readable text or glyph geometry.
- Corner brackets, hasp, padlock and plank lines are paint/geometry as listed; no chain links as extra loose parts outside the 1 × 1 m rect.

## Done when

- [ ] Bounds x ±0.50, z ±0.50, y 0.00–0.80; hasp/padlock face -Z; root `BaseStash_Root`.
- [ ] Paint tris ≤ 190; ink ≤ paint; 2 draws; atlas ≤ 1024; GLB plain < 1.5 MB; `audit_model.py` passes.
- [ ] `BaseStash_ink` 0.012 m, flipped, rim off, material checks pass; parts > 0.20 m hulled; coverage ≤ 0.085 m.
- [ ] Game loads `new:base-stash` with no warning.
