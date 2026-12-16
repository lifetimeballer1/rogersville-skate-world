# prop-tarped-crate

- **Ref:** `night_raid_sheet.webp` 10 — Props set dressing (tarped crate; also 01/02). **Id:** `prop-tarped-crate` — **new prop id, not in `web/model_pack.js` yet**. **File:** `models/prop-tarped-crate/prop-tarped-crate.glb`.
- **One line:** Low wooden crate draped under a sagging olive tarp, tied with rope, corners of crate showing.

## Size, grid, origin

- W × D × H: 1.00 × 0.80 × 0.86 m. Crate body 0.92 × 0.72 × 0.62 m; tarp drapes to y 0.30 on the sides and peaks at 0.86 m.
- No build-grid footprint (scene prop; fits inside one 2 m tile if placed on the yard grid).
- Origin: ground centre, front -Z (+Y up; Blender front +Y). Root node `PropTarpedCrate_Root`.

## Parts (painted mesh `PropTarpedCrate_Paint`, atlas `mat_prop-tarped-crate`)

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris |
|---|---|---|---|---|---|
| Crate_Body | box | 0.92 × 0.60 × 0.72 | 0, 0.30, 0 | #8C7A64 | 12 |
| Crate_Batten_FL/FR | box ×2 | 0.07 × 0.60 × 0.07 | ±0.425, 0.30, -0.325 | #6B4630 | 24 |
| Tarp_Top | box, sagging ridge | 1.00 × 0.10 × 0.80 | 0, 0.74, 0 | #6E7048 | 12 |
| Tarp_Ridge | box, soft | 0.24 × 0.10 × 0.80 | 0, 0.81, 0 | #5A5E3C | 12 |
| Tarp_Front | box, sloped | 1.00 × 0.44 × 0.03 | 0, 0.52, -0.385, rot X 10° | #6E7048 | 12 |
| Tarp_Back | box, sloped | 1.00 × 0.44 × 0.03 | 0, 0.52, 0.385, rot X -10° | #6E7048 | 12 |
| Tarp_Side_L | box, sloped | 0.03 × 0.44 × 0.80 | -0.485, 0.52, 0 | #5A5E3C | 12 |
| Tarp_Side_R | box, sloped | 0.03 × 0.44 × 0.80 | 0.485, 0.52, 0 | #5A5E3C | 12 |
| Tarp_Flap_F | box, hanging | 0.50 × 0.20 × 0.02 | 0.20, 0.34, -0.40 | #6E7048 | 12 |
| Rope_Cross_A | box | 0.03 × 0.03 × 0.84 | -0.18, 0.755, 0 | #B59E78 | 12 |
| Rope_Cross_B | box | 0.03 × 0.03 × 0.84 | 0.18, 0.80, 0 | #B59E78 | 12 |
| Folds_And_Dirt | paint only | — | tarp | #4A4E32 / #8C7A64 | 0 |

**Budget:** atlas ≤ 1024 px (512 px fine). Paint tris ≤ 170 (ceiling 6,000). Ink tris ≤ paint. Total ≤ 340 (ceiling 20,000; `prop` cap 8,000). Draws: 2 (ceiling 3). GLB < 1.5 MB (aim < 1 MB).

## Ink (all parts)

- One shell `PropTarpedCrate_ink`: duplicate of painted mesh, Solidify 0.012 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Material `ink`: #2A1C14, roughness 0.95, metallic 0, specular 0.10, emission 0, alpha 1.
- Vertex colour `Col` (Byte Color, Face Corner): light (1.00, 1.00, 1.00) d ≥ 0.20; mid (0.80, 0.75, 0.68) -0.25 ≤ d < 0.20; dark (0.56, 0.46, 0.38) d < -0.25; d = dot(face normal, normalize(0.4, 0.5, 0.75)).
- Painted material `mat_prop-tarped-crate`: one sRGB atlas, roughness 0.95, metallic 0, specular 0.10, no other maps.
- Hand rule: crate, tarp panels and rope lines over 0.20 m are hulled; no part ≤ 0.20 m is exempted except paint details. Coverage ≤ 0.085 m. Overrides `STYLE_BLENDER.md` thickness table.

## Collision and use

- Collision: one box matching the visible mesh: 1.00 × 0.80 × 0.86 m centred on the origin. No invisible larger box.
- Player use: yard dressing beside the porch/road; solid obstacle; may hide loot (game-side).

## Sheet traps

- Section 10 gives no dimensions: 1.00 × 0.80 × 0.86 m is this spec's value.
- The tarp is opaque painted geometry; no cloth simulation, no transparency, no wind animation.
- Palette from section 08: tarp uses sage/olive family (#6E7048 / #5A5E3C), rope #B59E78, crate weathered wood #8C7A64. Keep low saturation.
- No readable text on the tarp or crate.

## Done when

- [ ] Bounds x ±0.50, z ±0.40, y 0.00–0.86; root `PropTarpedCrate_Root`.
- [ ] Paint tris ≤ 170; ink ≤ paint; 2 draws; atlas ≤ 1024; one paint material + `ink`; GLB plain < 1.5 MB; `audit_model.py` `prop` passes.
- [ ] `PropTarpedCrate_ink` 0.012 m, flipped, rim off, material checks pass; coverage ≤ 0.085 m.
- [ ] Collision box equals visible bounds; no readable text.
