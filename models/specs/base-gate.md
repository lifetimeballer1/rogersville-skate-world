# base-gate

- **Ref:** `base_pieces_sheet.webp` 02 Gate. **Id:** `base-gate` (game type `gate`, `MODEL_IDS.base.gate`). **File:** `models/base-gate/base-gate.glb` (replaces the old GLB).
- **One line:** 2 m closed hinged yard gate: two posts, plank-and-tin leaf, diagonal brace, hinges, latch, padlock.

## Size, grid, origin

- W × D × H: 2.00 × 0.30 × 1.20 m. Visible mesh must stay inside the 2.00 × 0.30 m footprint (existing GLB is 1.99 × 0.264 × 1.20).
- 2 m grid: `data/game/base_pieces.json` footprint `w: 2, d: 0.3`; one tile edge on the 2 m grid (1 × 1 tile, 0.5 m quarter-cell snap). Sheet "1 m grid" does not apply.
- Origin: ground centre, front -Z (+Y up; Blender front +Y). Root node `BaseGate_Root`. **This file is the closed gate only** (game hides it and draws its own posts + open leaf when the player opens the gate).

## Parts (painted mesh `BaseGate_Paint`, atlas `mat_base-gate`)

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris |
|---|---|---|---|---|---|
| Post_L | box | 0.16 × 1.20 × 0.16 | -0.91, 0.60, 0 | #6A5040 | 24 |
| Post_R | box | 0.16 × 1.20 × 0.16 | 0.91, 0.60, 0 | #6A5040 | 24 |
| Post_Cap_L | box | 0.20 × 0.06 × 0.20 | -0.91, 1.23, 0 | #56606A | 12 |
| Post_Cap_R | box | 0.20 × 0.06 × 0.20 | 0.91, 1.23, 0 | #56606A | 12 |
| Leaf_Rail_Top | box | 1.62 × 0.13 × 0.05 | 0, 0.97, 0 | #907060 | 12 |
| Leaf_Rail_Mid | box | 1.62 × 0.12 × 0.05 | 0, 0.62, 0 | #6A5040 | 12 |
| Leaf_Rail_Bottom | box | 1.62 × 0.13 × 0.05 | 0, 0.28, 0 | #907060 | 12 |
| Leaf_Plank_A | box | 0.22 × 0.92 × 0.05 | -0.54, 0.62, 0 | #907060 | 12 |
| Leaf_Plank_B | box | 0.22 × 0.92 × 0.05 | 0, 0.62, 0 | #907060 | 12 |
| Leaf_Plank_C | box | 0.22 × 0.92 × 0.05 | 0.54, 0.62, 0 | #907060 | 12 |
| Leaf_Tin | box | 0.78 × 0.58 × 0.03 | 0.26, 0.60, 0.055 | #7E8890 + rust paint #A6512A | 24 |
| Leaf_Brace | box | 1.50 × 0.10 × 0.04 | 0, 0.62, 0.075, rot Y 0 / X 0 / Z 32° | #6A5040 | 12 |
| Hinge_1..3 | box ×3 | 0.08 × 0.10 × 0.08 | -0.80, 0.32 / 0.66 / 1.00, 0.02 | #56606A | 36 |
| Latch_Bar | box | 0.16 × 0.10 × 0.12 | 0.80, 0.70, 0 | #8B939C | 12 |
| Padlock_Body | box | 0.09 × 0.10 × 0.06 | 0.70, 0.62, -0.08 | #8B939C | 12 |
| Leaf_Face_Brace2 | box | 0.08 × 1.30 × 0.04 | -0.30, 0.62, -0.06, rot Z -28° | #6A5040 | 12 |
| Rust_Foot_L/R | paint only | — | post feet y 0.00–0.15 | #A6512A | 0 |

**Budget:** atlas ≤ 1024 px. Paint tris ≤ 280 (ceiling 6,000). Ink tris ≤ paint. Total ≤ 560 (ceiling 20,000; `item` cap 3,000). Draws: 2 (paint + ink). GLB < 1.5 MB (aim < 400 KB).

## Ink (all parts)

- One shell `BaseGate_ink`: duplicate of the painted mesh, Solidify 0.012 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. One material `ink`: base #2A1C14, roughness 0.95, metallic 0, specular 0.10, emission 0, alpha 1.
- Vertex colour `Col` (Byte Color, Face Corner): light (1.00, 1.00, 1.00) d ≥ 0.20; mid (0.80, 0.75, 0.68) -0.25 ≤ d < 0.20; dark (0.56, 0.46, 0.38) d < -0.25; d = dot(face normal, normalize(0.4, 0.5, 0.75)).
- Painted material `mat_base-gate`: one 1024 px sRGB atlas, roughness 0.95, metallic 0, specular 0.10, no other maps.
- Hand rule: every part over 0.20 m longest side is hulled; only parts ≤ 0.20 m stay paint only. Coverage: every painted vertex within 0.085 m of the ink shell. Overrides `STYLE_BLENDER.md` thickness table.

## Collision and use

- Game collision rect: `w 2.0 × d 0.3 m` centred on the origin, from `data/game/base_pieces.json` (`web/base.js` footprint); mesh stays inside it. Closed gate blocks the player and enemies; open gate rect is skipped (`isOpen`).
- Player use: tap Open/Close on the selected piece. The game hides this model when open and draws its own posts + open leaf over the same opening. Keep the two posts at x ±0.91 so the hidden-model posts line up visually.

## Sheet traps

- "Same fence height" contradicts the game: gate is 1.20 m high, fence is 1.10 m.
- "All pieces snap to 1m grid" — game grid is 2.0 m; footprint comes from `base_pieces.json`.
- Concept labels ("DEFENSE / ENTRY", "Latch interaction", "FRONT") are sheet chrome, not mesh text.
- Hazard paint, padlock rust, plank grain are paint only.
- Do not build the leaf swung open; the leaf is the closed state only.

## Done when

- [ ] Closed leaf fills the opening between posts; bounds x ±1.00, z ±0.15, y 0.00–1.20; root `BaseGate_Root`.
- [ ] Paint tris ≤ 280; ink ≤ paint; 2 draws; atlas ≤ 1024; GLB plain < 1.5 MB; `audit_model.py` passes.
- [ ] Ink shell `BaseGate_ink` 0.012 m, flipped, rim off, material checks pass; every part > 0.20 m hulled; coverage ≤ 0.085 m.
- [ ] No readable text; game shows it closed and hides it cleanly when opened.
