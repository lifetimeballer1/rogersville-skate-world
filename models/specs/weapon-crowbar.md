# weapon-crowbar

- **Ref:** `weapons_sheet.webp` 02 Crowbar. **Id:** `weapon-crowbar` — **new id, not in `web/model_pack.js` yet**. **File:** `models/weapon-crowbar/weapon-crowbar.glb`.
- **One line:** 60 cm rusty steel crowbar with bent, forked tip and a flattened pry end.

## Size, grid, origin

- W × D × H (rest pose): 0.10 × 0.60 × 0.04 m (sheet L 60 cm). Shaft Ø0.028 m.
- No grid footprint (handheld pickup).
- Origin: ground centre, front -Z. **Rest pose: lying flat, length along Z, forked chisel tip at -Z, flat pry end at +Z, bend up (+Y).** Root node `WeaponCrowbar_Root`. Grip point: (0, 0.03, 0.18) on the straight shaft.

## Parts (painted mesh `WeaponCrowbar_Paint`, atlas `mat_weapon-crowbar`)

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris |
|---|---|---|---|---|---|
| Shaft | cylinder Ø0.028 × 0.46, axis Z | 0.028 × 0.028 × 0.46 | 0, 0.014, 0.06 | #6E3320 core / #A6512A rust paint | 16 |
| Grip_Section | box | 0.034 × 0.034 × 0.16 | 0, 0.017, 0.20 | #2E2E2C (worn dark paint) | 12 |
| Tip_Chisel | box | 0.08 × 0.018 × 0.10 | 0.02, 0.03, -0.24, rot Z 12° | #56606A | 12 |
| Tip_Fork_A | box | 0.026 × 0.016 × 0.09 | -0.03, 0.03, -0.28, rot Y 10° | #56606A | 12 |
| Tip_Fork_B | box | 0.026 × 0.016 × 0.09 | 0.01, 0.03, -0.28, rot Y -10° | #56606A | 12 |
| Pry_Flat | box | 0.06 × 0.014 × 0.10 | 0, 0.02, 0.25, rot X 10° | #6E3320 | 12 |
| Rust_And_Pits | paint only | — | shaft | #A6512A / #56606A | 0 |

**Budget:** atlas ≤ 1024 px (512 px fine). Paint tris ≤ 90. Ink tris ≤ paint. Total ≤ 180 (ceilings 6,000 / 20,000; `item` cap 3,000). Draws: 2. GLB < 1.5 MB (aim < 400 KB).

## Ink (all parts)

- One shell `WeaponCrowbar_ink`: duplicate of painted mesh, Solidify 0.012 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Material `ink`: #2A1C14, roughness 0.95, metallic 0, specular 0.10, emission 0, alpha 1.
- Vertex colour `Col` (Byte Color, Face Corner): light (1.00, 1.00, 1.00) d ≥ 0.20; mid (0.80, 0.75, 0.68) -0.25 ≤ d < 0.20; dark (0.56, 0.46, 0.38) d < -0.25; d = dot(face normal, normalize(0.4, 0.5, 0.75)).
- Painted material `mat_weapon-crowbar`: one sRGB atlas, roughness 0.95, metallic 0, specular 0.10, no other maps.
- Hand rule: the shaft is 0.46 m > 0.20 m, so it is hulled; small tip/pry parts ≤ 0.20 m stay paint only. **At 0.012 m thickness the ink shell swallows a Ø0.028 m shaft visually — keep silhouette: scale ink thickness to exactly 0.012 m and keep shaft Ø ≥ 0.028 m so the painted core still reads; do not thin the shaft below 0.028 m.** Coverage ≤ 0.085 m. Overrides `STYLE_BLENDER.md` thickness table (0.008–0.010 m items).

## Collision and use

- Collision box: 0.10 × 0.04 × 0.60 m, exactly the visible bounds, centred on the origin (simple box proxy).
- Player use: pry tool and light melee pickup; pries crates/lockers (game interaction), held in the right hand at the grip point.

## Sheet traps

- "Origin at grip / center mass" — not used; origin is ground centre, front -Z; grip point is a number in this spec.
- "Wear via trim + roughness map" — no roughness maps; rust/speckle is atlas paint.
- Sheet "Scale 1:1 at 100%" and the 0–80 cm ruler are sheet chrome; game metres only (0.60 m).
- Labels ("MELEE / PRY TOOL", "FRONT", "SIDE", "L 60cm") and the paper backing are sheet chrome, not mesh.

## Done when

- [ ] Rest-pose bounds x ±0.05, y 0.00–0.04, z ±0.30; forked tip at -Z; root `WeaponCrowbar_Root`.
- [ ] Paint tris ≤ 90; ink ≤ paint; 2 draws; atlas ≤ 1024; one paint material + `ink`; GLB plain < 1.5 MB; `audit_model.py` passes.
- [ ] `WeaponCrowbar_ink` 0.012 m, flipped, rim off, material checks pass; shaft hulled; coverage ≤ 0.085 m.
- [ ] No readable text; collision box equals visible bounds.
