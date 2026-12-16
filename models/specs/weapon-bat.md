# weapon-bat

- **Ref:** `night_raid_sheet.webp` 05 Player defending (baseball bat) and 06 Raider A — Bat. **Id:** `weapon-bat` — **new id, not in `web/model_pack.js` yet**. **File:** `models/weapon-bat/weapon-bat.glb`.
- **One line:** 78 cm wooden baseball bat with worn tape grip, scuffs and a dark red paint smudge.

## Size, grid, origin

- W × D × H (rest pose): 0.07 × 0.78 × 0.07 m. Handle Ø 0.028 m, barrel Ø 0.065 m, knob Ø 0.045 m.
- No grid footprint (handheld pickup); the same file is reused by raider A (held at the grip point, barrel forward).
- Origin: ground centre, front -Z. **Rest pose: lying flat, length along Z, barrel end at -Z, knob at +Z.** Root node `WeaponBat_Root`. Grip point: (0, 0.033, 0.22) on the taped handle.

## Parts (painted mesh `WeaponBat_Paint`, atlas `mat_weapon-bat`)

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris |
|---|---|---|---|---|---|
| Handle | cylinder Ø 0.028 × 0.24, tapered | 0.028 × 0.028 × 0.24 | 0, 0.033, 0.23 | #907060 | 16 |
| Grip_Tape | box wrap | 0.034 × 0.034 × 0.12 | 0, 0.033, 0.27 | #2E2E2C with #6B6F6A worn edge paint | 12 |
| Taper | cylinder Ø 0.04 × 0.14 | 0.04 × 0.04 × 0.14 | 0, 0.033, 0.06 | #907060 | 16 |
| Barrel | cylinder Ø 0.065 × 0.36 | 0.065 × 0.065 × 0.36 | 0, 0.033, -0.17 | #B98854 | 16 |
| Barrel_End | cylinder Ø 0.066 × 0.01 | 0.066 × 0.066 × 0.01 | 0, 0.033, -0.355 | #8B6E4E | 12 |
| Knob | cylinder Ø 0.045 × 0.022 | 0.045 × 0.045 × 0.022 | 0, 0.033, 0.36 | #8B6E4E | 12 |
| Scuffs_And_Smear | paint only | — | barrel | #6A5040 / #8A3A32 | 0 |

**Budget:** atlas ≤ 1024 px (512 px fine). Paint tris ≤ 100. Ink tris ≤ paint. Total ≤ 200 (ceilings 6,000 / 20,000; `item` cap 3,000). Draws: 2. GLB < 1.5 MB (aim < 400 KB).

## Ink (all parts)

- One shell `WeaponBat_ink`: duplicate of painted mesh, Solidify 0.012 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Material `ink`: #2A1C14, roughness 0.95, metallic 0, specular 0.10, emission 0, alpha 1.
- Vertex colour `Col` (Byte Color, Face Corner): light (1.00, 1.00, 1.00) d ≥ 0.20; mid (0.80, 0.75, 0.68) -0.25 ≤ d < 0.20; dark (0.56, 0.46, 0.38) d < -0.25; d = dot(face normal, normalize(0.4, 0.5, 0.75)).
- Painted material `mat_weapon-bat`: one sRGB atlas, roughness 0.95, metallic 0, specular 0.10, no other maps.
- Hand rule: handle, taper and barrel exceed 0.20 m and are hulled; only the knob/tape band ≤ 0.20 m stay paint only. Keep handle Ø ≥ 0.028 m so the painted core survives the 0.012 m shell. Coverage ≤ 0.085 m. Overrides `STYLE_BLENDER.md` thickness table.

## Collision and use

- Collision box: 0.07 × 0.07 × 0.78 m, exactly the visible bounds, centred on the origin (simple box proxy).
- Player use: melee pickup (the "player defending on skateboard with baseball bat" pose in the night raid sheet, 1.75 m player). Raider A holds the same model by the grip point during raids (game side).

## Sheet traps

- The night raid sheet is an environment/mood sheet, not a weapon sheet: it gives no bat dimensions. This spec sets 0.78 m so weapon tri/tex budgets and the rest pose stay consistent with the weapons sheet; do not scale from the picture.
- Origin is ground centre, front -Z (not the weapons sheet's "origin at grip").
- Sheet 05 height note "height ~1.75m" is the player, not the bat.
- No logos, brand names or lettering on the barrel; wear and smudge are atlas paint.

## Done when

- [ ] Rest-pose bounds x ±0.035, y 0.00–0.07, z ±0.39; barrel at -Z, knob at +Z; root `WeaponBat_Root`.
- [ ] Paint tris ≤ 100; ink ≤ paint; 2 draws; atlas ≤ 1024; one paint material + `ink`; GLB plain < 1.5 MB; `audit_model.py` passes.
- [ ] `WeaponBat_ink` 0.012 m, flipped, rim off, material checks pass; handle/barrel hulled; coverage ≤ 0.085 m.
- [ ] No readable text; collision box equals visible bounds.
