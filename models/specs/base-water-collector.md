# base-water-collector

- **Ref:** `base_pieces_sheet.webp` 08 Water Collector. **Id:** `base-water-collector` (game type `water_collector`, `MODEL_IDS.base.water_collector`). **File:** `models/base-water-collector/base-water-collector.glb` (replaces the old GLB).
- **One line:** 1 m rain collector: blue-grey barrel on a low stand, tarp funnel, pipe spigot, tin cup and small filter can.

## Size, grid, origin

- W × D × H: 1.00 × 1.00 × 1.10 m. Barrel Ø0.62 m, funnel Ø0.74 m, spigot/cup to z -0.46 (inside 1.00 × 1.00 m). Existing GLB is 0.981 × 0.897 × 1.187: keep the new top ≤ 1.10 m.
- 2 m grid: `data/game/base_pieces.json` footprint `w: 1, d: 1`; sits centred inside one 2 m tile (1 × 1 tile, 0.5 m quarter-cell snap). Sheet "1 m grid" does not apply.
- Origin: ground centre, front -Z (spigot/cup side faces -Z; +Y up; Blender front +Y). Root node `BaseWaterCollector_Root`.

## Parts (painted mesh `BaseWaterCollector_Paint`, atlas `mat_base-water-collector`)

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris |
|---|---|---|---|---|---|
| Stand_FL/FR/RL/RR | box ×4 | 0.10 × 0.16 × 0.10 | ±0.26, 0.08, ±0.26 | #6A5040 | 48 |
| Barrel | cylinder Ø0.62 × 0.86 | 0.62 × 0.86 × 0.62 | 0, 0.47, 0 | #6F7E86 + rust #A6512A paint | 24 |
| Hoop_Lower | cylinder Ø0.64 × 0.05 | 0.64 × 0.05 × 0.64 | 0, 0.26, 0 | #56606A | 24 |
| Hoop_Upper | cylinder Ø0.64 × 0.05 | 0.64 × 0.05 × 0.64 | 0, 0.68, 0 | #56606A | 24 |
| Funnel | cone Ø0.74 × 0.22 | 0.74 × 0.22 × 0.74 | 0, 0.94, 0 | #B59E78 | 24 |
| Funnel_Hoop | cylinder Ø0.76 × 0.04 | 0.76 × 0.04 × 0.76 | 0, 1.05, 0 | #8B939C | 24 |
| Spigot | box | 0.06 × 0.08 × 0.18 | 0, 0.30, -0.34 | #8B939C | 12 |
| Spigot_Handle | box | 0.04 × 0.04 × 0.08 | 0, 0.36, -0.38 | #56606A | 12 |
| Tin_Cup | cylinder Ø0.10 × 0.12 | 0.10 × 0.12 × 0.10 | 0, 0.06, -0.42 | #8B939C | 16 |
| Filter_Can | cylinder Ø0.26 × 0.42 | 0.26 × 0.42 × 0.26 | 0.30, 0.21, 0.28 | #708089 | 20 |
| Filter_Lid | box | 0.28 × 0.04 × 0.28 | 0.30, 0.44, 0.28 | #56606A | 12 |
| Rope_Tie | box | 0.42 × 0.03 × 0.03 | 0, 0.88, -0.10, rot Z 0 | #B59E78 | 12 |
| Moss | paint only | — | base/stand | #5A7830 | 0 |
| Drip | paint only | — | spigot to cup | #B9C2B8 | 0 |

**Budget:** atlas ≤ 1024 px. Paint tris ≤ 280 (ceiling 6,000). Ink tris ≤ paint. Total ≤ 560 (ceiling 20,000; `item` cap 3,000). Draws: 2 (paint + ink). GLB < 1.5 MB (aim < 400 KB).

## Ink (all parts)

- One shell `BaseWaterCollector_ink`: duplicate of painted mesh, Solidify 0.012 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Material `ink`: #2A1C14, roughness 0.95, metallic 0, specular 0.10, emission 0, alpha 1.
- Vertex colour `Col` (Byte Color, Face Corner): light (1.00, 1.00, 1.00) d ≥ 0.20; mid (0.80, 0.75, 0.68) -0.25 ≤ d < 0.20; dark (0.56, 0.46, 0.38) d < -0.25; d = dot(face normal, normalize(0.4, 0.5, 0.75)).
- Painted material `mat_base-water-collector`: one 1024 px sRGB atlas, roughness 0.95, metallic 0, specular 0.10, no other maps.
- Hand rule: parts over 0.20 m are hulled; only parts ≤ 0.20 m (spigot, handle, cup) stay paint only. Coverage ≤ 0.085 m. Overrides `STYLE_BLENDER.md` thickness table.

## Collision and use

- Game collision rect: `w 1.0 × d 1.0 m` from `data/game/base_pieces.json`; mesh stays inside it. `solid: true`: blocks the player and enemies.
- Player use: survival water facility; needs sky exposure (game checks the cell, not the mesh). Keep the funnel open top inside the rect.

## Sheet traps

- "Needs sky exposure" is a game placement rule, not a mesh feature.
- "All pieces snap to 1m grid" — game grid is 2.0 m.
- Concept labels ("SURVIVAL / WATER", "SIDE") are sheet chrome, not mesh text.
- Rust streaks, moss, drip line and water in the cup are paint only; no transparent liquid mesh or emission.

## Done when

- [ ] Bounds x ±0.50, z ±0.50, y 0.00–1.10; spigot/cup face -Z; root `BaseWaterCollector_Root`.
- [ ] Paint tris ≤ 280; ink ≤ paint; 2 draws; atlas ≤ 1024; GLB plain < 1.5 MB; `audit_model.py` passes.
- [ ] `BaseWaterCollector_ink` 0.012 m, flipped, rim off, material checks pass; parts > 0.20 m hulled; coverage ≤ 0.085 m.
- [ ] Game loads `new:base-water-collector` with no warning.
