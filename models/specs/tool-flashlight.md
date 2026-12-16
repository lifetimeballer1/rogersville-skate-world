# tool-flashlight

- **Ref:** `weapons_sheet.webp` 07 Flashlight. **Id:** `tool-flashlight` — **new id, not in `web/model_pack.js` yet**. **File:** `models/tool-flashlight/tool-flashlight.glb`.
- **One line:** 15 cm rubber-armoured flashlight: olive-green body, ribbed grip ring, lens and tail switch.

## Size, grid, origin

- W × D × H (rest pose): 0.05 × 0.15 × 0.05 m (sheet L 15 cm). Head Ø0.05 m, body Ø0.036 m.
- No grid footprint (handheld pickup).
- Origin: ground centre, front -Z. **Rest pose: lying flat on its side, length along Z, lens at -Z, tail switch at +Z.** Root node `ToolFlashlight_Root`. Grip point: (0, 0.025, 0.03).

## Parts (painted mesh `ToolFlashlight_Paint`, atlas `mat_tool-flashlight`)

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris |
|---|---|---|---|---|---|
| Body | cylinder Ø0.038 × 0.11, axis Z | 0.038 × 0.038 × 0.11 | 0, 0.025, 0.01 | #5A5E3C | 16 |
| Grip_Ring | cylinder Ø0.042 × 0.03 | 0.042 × 0.042 × 0.03 | 0, 0.025, 0.02 | #2E2E2C | 16 |
| Head | cylinder Ø0.05 × 0.04 | 0.05 × 0.05 × 0.04 | 0, 0.025, -0.055 | #4A4E32 | 16 |
| Lens | cylinder Ø0.044 × 0.004 | 0.044 × 0.044 × 0.004 | 0, 0.025, -0.076 | #D6C3A3 | 12 |
| Tail_Cap | cylinder Ø0.034 × 0.02 | 0.034 × 0.034 × 0.02 | 0, 0.025, 0.075 | #2E2E2C | 12 |
| Tail_Switch | box | 0.02 × 0.012 × 0.012 | 0, 0.034, 0.075 | #6B6F6A | 12 |
| Rib_Lines | paint only | — | body | #3B3F2A | 0 |

**Budget:** atlas ≤ 1024 px (512 px fine). Paint tris ≤ 90. Ink tris ≤ paint. Total ≤ 180 (ceilings 6,000 / 20,000; `item` cap 3,000). Draws: 2. GLB < 1.5 MB (aim < 400 KB).

## Ink (all parts)

- One shell `ToolFlashlight_ink`: duplicate of painted mesh, Solidify 0.012 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Material `ink`: #2A1C14, roughness 0.95, metallic 0, specular 0.10, emission 0, alpha 1.
- Vertex colour `Col` (Byte Color, Face Corner): light (1.00, 1.00, 1.00) d ≥ 0.20; mid (0.80, 0.75, 0.68) -0.25 ≤ d < 0.20; dark (0.56, 0.46, 0.38) d < -0.25; d = dot(face normal, normalize(0.4, 0.5, 0.75)).
- Painted material `mat_tool-flashlight`: one sRGB atlas, roughness 0.95, metallic 0, specular 0.10, no other maps.
- Hand rule: no part exceeds 0.20 m, so none must be hulled by the length rule; hull the whole tool as one silhouette. **Body Ø0.038 m and head Ø0.05 m leave a painted core inside the 0.012 m shell; do not shrink them.** Coverage ≤ 0.085 m. Overrides `STYLE_BLENDER.md` thickness table.

## Collision and use

- Collision box: 0.05 × 0.05 × 0.15 m, exactly the visible bounds, centred on the origin (simple box proxy).
- Player use: light tool pickup (night light source) and utility item; held in the right hand at the grip point. **Lens is painted, not emissive**; the game adds its own spotlight. The night raid "Raider B — flashlight / pack" uses the same family look but is part of the raider model, not this pickup.

## Sheet traps

- "Origin at grip / center mass" — not used; origin is ground centre, front -Z.
- "Wear via trim + roughness map" — no roughness maps; ribbing and scuffs are atlas paint.
- Labels ("UTILITY / LIGHT", "FRONT", "SIDE", "L 15cm", "Rubber grip ring", "Lens + tail switch") and the paper backing are sheet chrome, not mesh text.
- Sheet "Scale 1:1 at 100%" and ruler are sheet chrome; game metres only.

## Done when

- [ ] Rest-pose bounds x ±0.025, y 0.00–0.05, z ±0.075; lens at -Z; root `ToolFlashlight_Root`.
- [ ] Paint tris ≤ 90; ink ≤ paint; 2 draws; atlas ≤ 1024; one paint material + `ink`; GLB plain < 1.5 MB; `audit_model.py` passes.
- [ ] `ToolFlashlight_ink` 0.012 m, flipped, rim off, material checks pass; coverage ≤ 0.085 m.
- [ ] No emissive material, no readable text; collision box equals visible bounds.
