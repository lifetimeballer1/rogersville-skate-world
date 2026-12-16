# weapon-kitchen-knife

- **Ref:** `weapons_sheet.webp` 05 Kitchen Knife. **Id:** `weapon-kitchen-knife` — **new id, not in `web/model_pack.js` yet**. **File:** `models/weapon-kitchen-knife/weapon-kitchen-knife.glb`.
- **One line:** 26 cm worn kitchen knife: stained, sharpened steel blade and black polymer handle with rivets.

## Size, grid, origin

- W × D × H (rest pose): 0.045 × 0.26 × 0.02 m (sheet L 26 cm). Blade 0.145 × 0.003 × 0.045 m, handle 0.11 × 0.022 × 0.032 m.
- No grid footprint (handheld pickup).
- Origin: ground centre, front -Z. **Rest pose: lying flat, length along Z, blade tip at -Z, cutting edge to -X (flat of blade down), handle to +Z.** Root node `WeaponKitchenKnife_Root`. Grip point: (0, 0.012, 0.075) on the handle.

## Parts (painted mesh `WeaponKitchenKnife_Paint`, atlas `mat_weapon-kitchen-knife`)

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris |
|---|---|---|---|---|---|
| Blade | box, bevel edge | 0.045 × 0.004 × 0.145 | 0, 0.014, -0.058 | #B4B2A6 with #6E3320 stain paint | 12 |
| Bolster | box | 0.032 × 0.02 × 0.02 | 0, 0.012, 0.015 | #6B6F6A | 12 |
| Handle | box, rounded | 0.032 × 0.022 × 0.11 | 0, 0.011, 0.075 | #2E2E2C | 12 |
| Rivet_1..3 | box ×3 | 0.012 × 0.024 × 0.012 | 0, 0.011, 0.04 / 0.075 / 0.11 | #B4B2A6 | 36 |
| Edge | paint only | — | cutting edge | #D6D2C4 | 0 |

**Budget:** atlas ≤ 1024 px (512 px fine). Paint tris ≤ 80. Ink tris ≤ paint. Total ≤ 160 (ceilings 6,000 / 20,000; `item` cap 3,000). Draws: 2. GLB < 1.5 MB (aim < 400 KB).

## Ink (all parts)

- One shell `WeaponKitchenKnife_ink`: duplicate of painted mesh, Solidify 0.012 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Material `ink`: #2A1C14, roughness 0.95, metallic 0, specular 0.10, emission 0, alpha 1.
- Vertex colour `Col` (Byte Color, Face Corner): light (1.00, 1.00, 1.00) d ≥ 0.20; mid (0.80, 0.75, 0.68) -0.25 ≤ d < 0.20; dark (0.56, 0.46, 0.38) d < -0.25; d = dot(face normal, normalize(0.4, 0.5, 0.75)).
- Painted material `mat_weapon-kitchen-knife`: one sRGB atlas, roughness 0.95, metallic 0, specular 0.10, no other maps.
- Hand rule: blade 0.145 m and handle 0.11 m are both ≤ 0.20 m, so **no part needs hulling by the length rule**; hull the blade and handle anyway as one silhouette so the 0.26 m knife still reads at distance. **Make the handle 0.024 m thick and blade 0.006 m thick (paint surfaces at ±0.003 m) so a painted core survives the 0.012 m ink expansion.** Coverage ≤ 0.085 m. Overrides `STYLE_BLENDER.md` thickness table.

## Collision and use

- Collision box: 0.045 × 0.02 × 0.26 m, exactly the visible bounds, centred on the origin (simple box proxy; for a knife the game may use a 0.045 × 0.26 m capsule).
- Player use: fast light melee / kitchen pickup; held in the right hand at the grip point.

## Sheet traps

- "Origin at grip / center mass" — not used; origin is ground centre, front -Z.
- "Wear via trim + roughness map" — no roughness maps; stains, scratches and sharpened edge are atlas paint.
- Labels ("MELEE / BLADE", "FRONT", "SIDE", "L 26cm", "Black polymer handle", "Stained, sharpened edge") and the paper backing are sheet chrome, not mesh text.
- Sheet "Scale 1:1 at 100%" and ruler are sheet chrome; game metres only.

## Done when

- [ ] Rest-pose bounds x ±0.0225, y 0.00–0.02, z ±0.13; blade tip at -Z, edge to -X; root `WeaponKitchenKnife_Root`.
- [ ] Paint tris ≤ 80; ink ≤ paint; 2 draws; atlas ≤ 1024; one paint material + `ink`; GLB plain < 1.5 MB; `audit_model.py` passes.
- [ ] `WeaponKitchenKnife_ink` 0.012 m, flipped, rim off, material checks pass; coverage ≤ 0.085 m.
- [ ] No readable text; collision box equals visible bounds.
