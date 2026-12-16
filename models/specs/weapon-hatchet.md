# weapon-hatchet

- **Ref:** `weapons_sheet.webp` 04 Hatchet. **Id:** `weapon-hatchet` — **new id, not in `web/model_pack.js` yet**. **File:** `models/weapon-hatchet/weapon-hatchet.glb`.
- **One line:** 45 cm camp hatchet: curved hickory handle with leather grip wrap, worn steel head with bevel edge and notched poll.

## Size, grid, origin

- W × D × H (rest pose): 0.14 × 0.45 × 0.04 m (sheet L 45 cm). Head 0.14 × 0.04 × 0.07 m, handle Ø0.035 m (0.042 m at the wrap).
- No grid footprint (handheld pickup).
- Origin: ground centre, front -Z. **Rest pose: lying flat on its side, length along Z, head at -Z (edge to +X, poll to -X), handle to +Z.** Root node `WeaponHatchet_Root`. Grip point: (0, 0.025, 0.02) below the head.

## Parts (painted mesh `WeaponHatchet_Paint`, atlas `mat_weapon-hatchet`)

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris |
|---|---|---|---|---|---|
| Handle | box, slight curve | 0.036 × 0.032 × 0.44 | 0, 0.025, 0.005 | #B98854 | 12 |
| Grip_Wrap | box | 0.042 × 0.038 × 0.18 | 0, 0.025, 0.10 | #6B4630 | 12 |
| Head_Eye | box | 0.06 × 0.04 × 0.07 | 0, 0.03, -0.185 | #6B6F6A | 12 |
| Head_Cheek | box | 0.07 × 0.032 × 0.06 | 0.055, 0.03, -0.185 | #56606A | 12 |
| Blade | box, bevel | 0.03 × 0.038 × 0.08 | 0.095, 0.03, -0.185 | #8B939C | 12 |
| Poll | box, notched | 0.03 × 0.034 × 0.05 | -0.04, 0.03, -0.185 | #6E3320 | 12 |
| Edge_And_Rust | paint only | — | blade edge, head | #B4B2A6 / #A6512A | 0 |

**Budget:** atlas ≤ 1024 px (512 px fine). Paint tris ≤ 80. Ink tris ≤ paint. Total ≤ 160 (ceilings 6,000 / 20,000; `item` cap 3,000). Draws: 2. GLB < 1.5 MB (aim < 400 KB).

## Ink (all parts)

- One shell `WeaponHatchet_ink`: duplicate of painted mesh, Solidify 0.012 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Material `ink`: #2A1C14, roughness 0.95, metallic 0, specular 0.10, emission 0, alpha 1.
- Vertex colour `Col` (Byte Color, Face Corner): light (1.00, 1.00, 1.00) d ≥ 0.20; mid (0.80, 0.75, 0.68) -0.25 ≤ d < 0.20; dark (0.56, 0.46, 0.38) d < -0.25; d = dot(face normal, normalize(0.4, 0.5, 0.75)).
- Painted material `mat_weapon-hatchet`: one sRGB atlas, roughness 0.95, metallic 0, specular 0.10, no other maps.
- Hand rule: handle 0.44 m > 0.20 m is hulled; head parts ≤ 0.14 m stay paint only. Keep handle ≥ 0.032 m thick so a painted core remains inside the 0.012 m shell. Coverage ≤ 0.085 m. Overrides `STYLE_BLENDER.md` thickness table.

## Collision and use

- Collision box: 0.14 × 0.04 × 0.45 m, exactly the visible bounds, centred on the origin (simple box proxy).
- Player use: chopping/melee pickup (wood, brush, enemies); held in the right hand at the grip point.

## Sheet traps

- "Origin at grip / center mass" — not used; origin is ground centre, front -Z.
- "Wear via trim + roughness map" — no roughness maps; edge wear and rust are atlas paint.
- Labels ("MELEE / CHOP", "FRONT", "TOP", "L 45cm") and the paper backing are sheet chrome, not mesh.
- Sheet "Scale 1:1 at 100%" and ruler are sheet chrome; game metres only.

## Done when

- [ ] Rest-pose bounds x ±0.07, y 0.00–0.04, z ±0.225; head at -Z, blade edge to +X; root `WeaponHatchet_Root`.
- [ ] Paint tris ≤ 80; ink ≤ paint; 2 draws; atlas ≤ 1024; one paint material + `ink`; GLB plain < 1.5 MB; `audit_model.py` passes.
- [ ] `WeaponHatchet_ink` 0.012 m, flipped, rim off, material checks pass; handle hulled; coverage ≤ 0.085 m.
- [ ] No readable text; collision box equals visible bounds.
