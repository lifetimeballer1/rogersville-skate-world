# prop-wood-crate

- **Ref:** `night_raid_sheet.webp` 10 — Props set dressing (wooden crate). **Id:** `prop-wood-crate` — **new prop id, not in `web/model_pack.js` yet**. **File:** `models/prop-wood-crate/prop-wood-crate.glb`.
- **One line:** Weathered 0.8 m slatted wooden shipping crate with corner battens and faded stencil rectangle.

## Size, grid, origin

- W × D × H: 0.80 × 0.80 × 0.80 m (cube crate, open slat sides, lid boards).
- No build-grid footprint (scene prop; fits inside one 2 m tile if placed on the yard grid).
- Origin: ground centre, front -Z (+Y up; Blender front +Y). Root node `PropWoodCrate_Root`.

## Parts (painted mesh `PropWoodCrate_Paint`, atlas `mat_prop-wood-crate`)

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris |
|---|---|---|---|---|---|
| Body_Core | box (slat look via paint) | 0.74 × 0.74 × 0.74 | 0, 0.40, 0 | #8C7A64 | 12 |
| Batten_FL/FR/RL/RR | box ×4 | 0.07 × 0.80 × 0.07 | ±0.365, 0.40, ±0.365 | #6B4630 | 48 |
| Top_Rail_F/B | box ×2 | 0.80 × 0.07 × 0.07 | 0, 0.765, ±0.365 | #6B4630 | 24 |
| Top_Rail_L/R | box ×2 | 0.07 × 0.07 × 0.66 | ±0.365, 0.765, 0 | #6B4630 | 24 |
| Bottom_Rail_F/B | box ×2 | 0.80 × 0.06 × 0.06 | 0, 0.03, ±0.37 | #43332A | 24 |
| Nail_Caps | paint only | — | batten joints | #3B3F3D | 0 |
| Slat_Gaps_And_Rust | paint only | — | body faces | #43332A / #56606A | 0 |

**Budget:** atlas ≤ 1024 px (512 px fine). Paint tris ≤ 140 (ceiling 6,000). Ink tris ≤ paint. Total ≤ 280 (ceiling 20,000; `prop` cap 8,000). Draws: 2 (ceiling 3). GLB < 1.5 MB (aim < 1 MB).

## Ink (all parts)

- One shell `PropWoodCrate_ink`: duplicate of painted mesh, Solidify 0.012 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Material `ink`: #2A1C14, roughness 0.95, metallic 0, specular 0.10, emission 0, alpha 1.
- Vertex colour `Col` (Byte Color, Face Corner): light (1.00, 1.00, 1.00) d ≥ 0.20; mid (0.80, 0.75, 0.68) -0.25 ≤ d < 0.20; dark (0.56, 0.46, 0.38) d < -0.25; d = dot(face normal, normalize(0.4, 0.5, 0.75)).
- Painted material `mat_prop-wood-crate`: one sRGB atlas, roughness 0.95, metallic 0, specular 0.10, no other maps.
- Hand rule: body and all rails/battens exceed 0.20 m and are hulled. Coverage ≤ 0.085 m. Overrides `STYLE_BLENDER.md` thickness table.

## Collision and use

- Collision: one box matching the visible mesh: 0.80 × 0.80 × 0.80 m centred on the origin. No invisible larger box.
- Player use: road and yard dressing; solid obstacle/lootable cover (loot is game-side). Solid when placed.

## Sheet traps

- Section 10 gives no dimensions: 0.80 m cube is this spec's value.
- Any stencil on the crate is left as a blank faded rectangle (paint only) — no readable text, no brand.
- Palette from section 08 (weathered wood #8C7A64, ink night #1E2A32); keep it low-saturation.
- The buildable storage piece is `base-stash` (locked crate with hasp); this is an open scenery crate, different file.

## Done when

- [ ] Bounds x ±0.40, z ±0.40, y 0.00–0.80; root `PropWoodCrate_Root`.
- [ ] Paint tris ≤ 140; ink ≤ paint; 2 draws; atlas ≤ 1024; one paint material + `ink`; GLB plain < 1.5 MB; `audit_model.py` `prop` passes.
- [ ] `PropWoodCrate_ink` 0.012 m, flipped, rim off, material checks pass; coverage ≤ 0.085 m.
- [ ] Collision box equals visible bounds; no readable text.
