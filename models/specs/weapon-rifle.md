# weapon-rifle

- **Ref:** `night_raid_sheet.webp` 06 Raiders approaching — Raider C — Rifle. **Id:** `weapon-rifle` — **new id, not in `web/model_pack.js` yet**. **File:** `models/weapon-rifle/weapon-rifle.glb`.
- **One line:** 95 cm scoped bolt-action rifle with worn wood stock, dark steel barrel and receiver, magazine and sling swivel.

## Size, grid, origin

- W × D × H (rest pose): 0.06 × 0.96 × 0.17 m. Barrel Ø 0.022 m, stock height 0.13 m, scope Ø 0.035 m. Overall length 0.96 m.
- No grid footprint (handheld pickup; held by raider C in the game).
- Origin: ground centre, front -Z. **Rest pose: lying flat on its right side, length along Z, muzzle at -Z, buttplate at +Z, scope up (+Y).** Root node `WeaponRifle_Root`. Grip point: (0, 0.05, 0.12) at the wrist of the stock; fore-end grip at (0, 0.06, -0.20).

## Parts (painted mesh `WeaponRifle_Paint`, atlas `mat_weapon-rifle`)

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris |
|---|---|---|---|---|---|
| Butt_Stock | box, tapered | 0.045 × 0.13 × 0.28 | 0, 0.065, 0.36 | #6B4630 | 12 |
| Buttplate | box | 0.05 × 0.14 × 0.02 | 0, 0.065, 0.505 | #2E2E2C | 12 |
| Stock_Wrist | box | 0.04 × 0.07 × 0.16 | 0, 0.06, 0.16 | #6B4630 | 12 |
| Fore_End | box | 0.045 × 0.055 × 0.36 | 0, 0.065, -0.18 | #6B4630 | 12 |
| Receiver | box | 0.045 × 0.07 × 0.22 | 0, 0.085, 0.02 | #3B3F3D | 12 |
| Bolt_Handle | box | 0.05 × 0.025 × 0.025 | 0.035, 0.10, 0.06, rot 20° | #56606A | 12 |
| Trigger_Guard | box | 0.025 × 0.045 × 0.09 | 0, 0.04, 0.03 | #3B3F3D | 12 |
| Magazine | box | 0.035 × 0.06 × 0.08 | 0, 0.04, -0.02 | #2E2E2C | 12 |
| Barrel | cylinder Ø 0.022 × 0.56, axis Z | 0.022 × 0.022 × 0.56 | 0, 0.085, -0.44 | #56606A | 16 |
| Muzzle | cylinder Ø 0.028 × 0.03 | 0.028 × 0.028 × 0.03 | 0, 0.085, -0.72 | #2E2E2C | 12 |
| Scope_Tube | cylinder Ø 0.035 × 0.28, axis Z | 0.035 × 0.035 × 0.28 | 0, 0.145, 0.00 | #2E2E2C | 16 |
| Scope_Bell | cylinder Ø 0.048 × 0.05 | 0.048 × 0.048 × 0.05 | 0, 0.145, -0.11 | #2E2E2C | 12 |
| Scope_Mount_A/B | box ×2 | 0.02 × 0.04 × 0.03 | 0, 0.115, -0.06 / 0.07 | #56606A | 24 |
| Sling_Swivel | box | 0.04 × 0.02 × 0.02 | 0, 0.03, 0.42 | #6B6F6A | 12 |
| Wood_Wear_And_Rust | paint only | — | stock, barrel, receiver | #907060 / #A6512A | 0 |

**Budget:** atlas ≤ 1024 px (512 px fine). Paint tris ≤ 200. Ink tris ≤ paint. Total ≤ 400 (ceilings 6,000 / 20,000; `item` cap 3,000). Draws: 2. GLB < 1.5 MB (aim < 400 KB).

## Ink (all parts)

- One shell `WeaponRifle_ink`: duplicate of painted mesh, Solidify 0.012 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Material `ink`: #2A1C14, roughness 0.95, metallic 0, specular 0.10, emission 0, alpha 1.
- Vertex colour `Col` (Byte Color, Face Corner): light (1.00, 1.00, 1.00) d ≥ 0.20; mid (0.80, 0.75, 0.68) -0.25 ≤ d < 0.20; dark (0.56, 0.46, 0.38) d < -0.25; d = dot(face normal, normalize(0.4, 0.5, 0.75)).
- Painted material `mat_weapon-rifle`: one sRGB atlas, roughness 0.95, metallic 0, specular 0.10, no other maps.
- Hand rule: stock, fore-end, receiver, barrel and scope exceed 0.20 m and are hulled; small parts ≤ 0.20 m stay paint only. **Barrel Ø 0.022 m is thinner than the 0.024 m that the 0.012 m shell leaves visible: keep the barrel Ø 0.022 m and accept the ink fill, or reduce ink thickness on no part — check the barrel silhouette reads from the side and thicken to Ø 0.026 m only if the painted core disappears.** Coverage ≤ 0.085 m. Overrides `STYLE_BLENDER.md` thickness table.

## Collision and use

- Collision box: 0.06 × 0.17 × 0.96 m, exactly the visible bounds, centred on the origin (simple box proxy; for a long gun the game may use a 0.06 × 0.96 m capsule lying on the ground).
- Player use: ranged weapon pickup and raider C's held weapon. Ranged combat is a new game system the owner approved (see Sheet traps). One file, no separate raider variant.

## Sheet traps

- **Owner rule change:** pre-existing docs (`docs/SWARM_CONTRACTS.md` line 658, `web/siege.js` line 9, `docs/SURVIVAL_DESIGN.md` lines 16/530/538) say "no guns"; the owner now wants guns and weapons in the game. This rifle is allowed and is the first gun model. The code lane owns combat stats; the mesh carries no logic.
- Do not copy the old `raider-night` brief ("pipe club, no gun"): that brief is superseded. Raider C carries this rifle; raider A carries `weapon-bat`.
- The night raid sheet gives no dimensions or palette swatch for the rifle (it is small in section 06): use the weapon palette from `weapons_sheet.webp` (worn wood #8B6E4E, black polymer #2E2E2C, steel #8C949C) and the colours in the table. Do not trace the picture's scope/no-scope ambiguity: build the scoped variant listed here only.
- Origin is ground centre, front -Z (not the weapons sheet's "origin at grip").
- No readable text, serial numbers or brand marks on stock, receiver or scope; wear is atlas paint.

## Done when

- [ ] Rest-pose bounds x ±0.03, y 0.00–0.17, z ±0.48; muzzle at -Z, scope up; root `WeaponRifle_Root`.
- [ ] Paint tris ≤ 200; ink ≤ paint; 2 draws; atlas ≤ 1024; one paint material + `ink`; GLB plain < 1.5 MB; `audit_model.py` passes.
- [ ] `WeaponRifle_ink` 0.012 m, flipped, rim off, material checks pass; stock/barrel/scope hulled; coverage ≤ 0.085 m.
- [ ] No readable text; collision box equals visible bounds; barrel silhouette reads in side view.
