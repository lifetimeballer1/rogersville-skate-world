# weapon-hammer-claw

- **Ref:** `weapons_sheet.webp` 03 Hammer — Claw. **Id:** `weapon-hammer-claw` — **new id, not in `web/model_pack.js` yet**. **File:** `models/weapon-hammer-claw/weapon-hammer-claw.glb`.
- **One line:** 33 cm worn claw hammer: wooden handle with tape wrap, rusted steel head with chipped claw.

## Size, grid, origin

- W × D × H (rest pose): 0.15 × 0.33 × 0.05 m (sheet L 33 cm). Head 0.15 × 0.05 × 0.05 m, handle Ø0.03 m.
- No grid footprint (handheld pickup).
- Origin: ground centre, front -Z. **Rest pose: lying flat on its side, length along Z, head at -Z (claw to -X, striking face to +X), handle to +Z.** Root node `WeaponHammerClaw_Root`. Grip point: (0, 0.025, 0.09) on the handle.

## Parts (painted mesh `WeaponHammerClaw_Paint`, atlas `mat_weapon-hammer-claw`)

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris |
|---|---|---|---|---|---|
| Handle | cylinder Ø0.03 × 0.28, axis Z | 0.03 × 0.03 × 0.28 | 0, 0.025, 0.08 | #8B6E4E | 16 |
| Handle_Tape | box | 0.036 × 0.036 × 0.12 | 0, 0.025, 0.13 | #6B4630 | 12 |
| Head_Body | box | 0.12 × 0.05 × 0.05 | 0, 0.03, -0.13 | #56606A with #A6512A rust paint | 12 |
| Head_Face | box | 0.04 × 0.055 × 0.055 | 0.075, 0.03, -0.13 | #6B6F6A | 12 |
| Head_Claw | box | 0.06 × 0.03 × 0.04 | -0.08, 0.03, -0.13, rot Z 20° | #56606A | 12 |
| Claw_Notch | paint only | — | claw tip | #43332A | 0 |

**Budget:** atlas ≤ 1024 px (512 px fine). Paint tris ≤ 80. Ink tris ≤ paint. Total ≤ 160 (ceilings 6,000 / 20,000; `item` cap 3,000). Draws: 2. GLB < 1.5 MB (aim < 400 KB).

## Ink (all parts)

- One shell `WeaponHammerClaw_ink`: duplicate of painted mesh, Solidify 0.012 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Material `ink`: #2A1C14, roughness 0.95, metallic 0, specular 0.10, emission 0, alpha 1.
- Vertex colour `Col` (Byte Color, Face Corner): light (1.00, 1.00, 1.00) d ≥ 0.20; mid (0.80, 0.75, 0.68) -0.25 ≤ d < 0.20; dark (0.56, 0.46, 0.38) d < -0.25; d = dot(face normal, normalize(0.4, 0.5, 0.75)).
- Painted material `mat_weapon-hammer-claw`: one sRGB atlas, roughness 0.95, metallic 0, specular 0.10, no other maps.
- Hand rule: handle 0.28 m > 0.20 m is hulled; head pieces ≤ 0.15 m stay paint only. Keep handle Ø ≥ 0.03 m (0.036 m at the tape) so the 0.012 m shell leaves a painted core. Coverage ≤ 0.085 m. Overrides `STYLE_BLENDER.md` thickness table.

## Collision and use

- Collision box: 0.15 × 0.05 × 0.33 m, exactly the visible bounds, centred on the origin (simple box proxy).
- Player use: melee/tool pickup (hammer/claw for opening crates); held in the right hand at the grip point. The hammer-claw in the night raid sheet's "Raider A — bat / mask" is a raider weapon; this pickup is the player-side tool.

## Sheet traps

- "Origin at grip / center mass" — not used; origin is ground centre, front -Z.
- "Wear via trim + roughness map" — no roughness maps; rust and tape wear are atlas paint.
- Labels ("MELEE / TOOL", "FRONT", "TOP", "L 33cm") and the paper backing are sheet chrome, not mesh.
- Sheet "Scale 1:1 at 100%" and ruler are sheet chrome; game metres only.

## Done when

- [ ] Rest-pose bounds x ±0.075, y 0.00–0.05, z ±0.165; head at -Z, claw to -X; root `WeaponHammerClaw_Root`.
- [ ] Paint tris ≤ 80; ink ≤ paint; 2 draws; atlas ≤ 1024; one paint material + `ink`; GLB plain < 1.5 MB; `audit_model.py` passes.
- [ ] `WeaponHammerClaw_ink` 0.012 m, flipped, rim off, material checks pass; handle hulled; coverage ≤ 0.085 m.
- [ ] No readable text; collision box equals visible bounds.
