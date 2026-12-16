# prop-steel-drum

- **Ref:** `night_raid_sheet.webp` 10 — Props set dressing (steel drums / barrels; also 01/04/07). **Id:** `prop-steel-drum` — **new prop id, not in `web/model_pack.js` yet**. **File:** `models/prop-steel-drum/prop-steel-drum.glb`.
- **One line:** Upright 200 L steel drum, blue-grey with ribbed hoops, dented lid and rust streaks.

## Size, grid, origin

- W × D × H: 0.58 × 0.58 × 0.90 m (drum Ø 0.58 m, height 0.90 m).
- No build-grid footprint (scene prop; fits inside one 2 m tile if placed on the yard grid).
- Origin: ground centre, front -Z (+Y up; front = rust-streak/blank-label side; Blender front +Y). Root node `PropSteelDrum_Root`.

## Parts (painted mesh `PropSteelDrum_Paint`, atlas `mat_prop-steel-drum`)

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris |
|---|---|---|---|---|---|
| Drum_Body | cylinder Ø 0.58 × 0.86 | 0.58 × 0.86 × 0.58 | 0, 0.45, 0 | #3A4448 with #A6512A rust paint | 24 |
| Rim_Top | cylinder Ø 0.60 × 0.04 | 0.60 × 0.04 × 0.60 | 0, 0.88, 0 | #56606A | 24 |
| Rim_Bottom | cylinder Ø 0.60 × 0.04 | 0.60 × 0.04 × 0.60 | 0, 0.02, 0 | #56606A | 24 |
| Hoop_Mid | cylinder Ø 0.59 × 0.03 | 0.59 × 0.03 × 0.59 | 0, 0.45, 0 | #6B6F6A | 24 |
| Lid | cylinder Ø 0.56 × 0.02 | 0.56 × 0.02 × 0.56 | 0, 0.90, 0 | #56606A | 16 |
| Bung_Cap | cylinder Ø 0.05 × 0.02 | 0.05 × 0.02 × 0.05 | 0.16, 0.91, 0.10 | #2E2E2C | 12 |
| Dents_And_Label | paint only | — | body side | #8A9B8B blank label / #1E2A32 dents | 0 |

**Budget:** atlas ≤ 1024 px (512 px fine). Paint tris ≤ 130 (ceiling 6,000). Ink tris ≤ paint. Total ≤ 260 (ceiling 20,000; `prop` cap 8,000). Draws: 2 (ceiling 3). GLB < 1.5 MB (aim < 1 MB).

## Ink (all parts)

- One shell `PropSteelDrum_ink`: duplicate of painted mesh, Solidify 0.012 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Material `ink`: #2A1C14, roughness 0.95, metallic 0, specular 0.10, emission 0, alpha 1.
- Vertex colour `Col` (Byte Color, Face Corner): light (1.00, 1.00, 1.00) d ≥ 0.20; mid (0.80, 0.75, 0.68) -0.25 ≤ d < 0.20; dark (0.56, 0.46, 0.38) d < -0.25; d = dot(face normal, normalize(0.4, 0.5, 0.75)).
- Painted material `mat_prop-steel-drum`: one sRGB atlas, roughness 0.95, metallic 0, specular 0.10, no other maps.
- Hand rule: body and rims exceed 0.20 m and are hulled. Coverage ≤ 0.085 m. Overrides `STYLE_BLENDER.md` thickness table.

## Collision and use

- Collision: one box matching the visible mesh: 0.58 × 0.90 × 0.58 m centred on the origin (a 0.29 m radius cylinder is an acceptable substitute). No invisible larger box.
- Player use: yard/road dressing and solid obstacle; can be knocked or used as cover (game-side).

## Sheet traps

- Section 10 gives no dimensions: Ø 0.58 × 0.90 m (standard 200 L drum) is this spec's value.
- Blank label/stencil areas stay blank paint — no readable text, no fuel branding.
- Palette from section 08: wet asphalt #3A4448 (drum blue-grey), rust #B15E3A/#A6512A, weathered wood #8C7A64, ink night #1E2A32.
- Do not model a leaking liquid or fire; rust and dents are paint only.

## Done when

- [ ] Bounds x ±0.29, z ±0.29, y 0.00–0.92 (lid/bung inside 0.92; drum 0.90); root `PropSteelDrum_Root`.
- [ ] Paint tris ≤ 130; ink ≤ paint; 2 draws; atlas ≤ 1024; one paint material + `ink`; GLB plain < 1.5 MB; `audit_model.py` `prop` passes.
- [ ] `PropSteelDrum_ink` 0.012 m, flipped, rim off, material checks pass; coverage ≤ 0.085 m.
- [ ] Collision box equals visible bounds; no readable text.
