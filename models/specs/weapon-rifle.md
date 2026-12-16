# weapon-rifle

- **Ref:** `night_raid_sheet.webp` 06 Raiders approaching — Raider C — Rifle. **Id:** `weapon-rifle` — **new id, not in `web/model_pack.js` yet**. **File:** `models/weapon-rifle/weapon-rifle.glb`.
- **One line:** 95 cm scoped bolt-action rifle with worn wood stock, dark steel barrel and receiver, magazine and sling swivel.
- **Class:** item
- **Ink thickness:** 0.004 m
- **Size (W × D × H):** 0.051 × 0.96 × 0.17 m
- **Bounds (x, y, z):** x -0.025..0.026, y 0.00..0.17, z -0.48..0.48 m
- **Collision box:** x -0.025..0.026, y 0.00..0.17, z -0.48..0.48 m

## Size, grid, origin

- W × D × H: 0.051 × 0.96 × 0.17 m (header = part-table bounds = collision box = Done-when bounds).
- No grid footprint (handheld pickup; held by raider C in the game).
- Origin: ground centre, front -Z. **Rest pose: lying flat on its right side, length along Z, muzzle at -Z, buttplate at +Z, scope up (+Y).** Root node `WeaponRifle_Root`. Grip point: (0, 0.05, 0.12) at the wrist of the stock; fore-end grip at (0, 0.06, -0.20).
- Overall length 0.96 m (z ±0.48), width 0.05 m (x ±0.025), height 0.17 m (scope bell top); barrel Ø0.024 m, stock height 0.13 m, scope Ø0.035 m.

## Parts (painted meshes `WeaponRifle_Paint`, one atlas `mat_weapon-rifle`, 1024 px; hull rule in Ink)

### WeaponRifle_Paint

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| Butt_Stock | stock, tapered | 0.045 × 0.13 × 0.28 | 0, 0.065, 0.34 | #6B4630 | 60 | hull |
| Buttplate | buttplate | 0.05 × 0.13 × 0.02 | 0, 0.065, 0.47 | #2E2E2C | 40 | hull |
| Stock_Wrist | stock wrist | 0.04 × 0.07 × 0.16 | 0, 0.06, 0.12 | #6B4630 | 48 | hull |
| Fore_End | fore-end, bevelled | 0.045 × 0.055 × 0.36 | 0, 0.06, -0.18 | #6B4630 | 60 | hull |
| Fore_End_Cap | fore-end cap | 0.05 × 0.06 × 0.02 | 0, 0.06, -0.37 | #6B4630 | 32 | hull |
| Receiver | receiver, bevelled | 0.045 × 0.07 × 0.22 | 0, 0.07, 0 | #3B3F3D | 56 | hull |
| Trigger_Guard | trigger guard | 0.025 × 0.045 × 0.09 | 0, 0.035, 0.02 | #3B3F3D | 40 | hull |
| Magazine | box magazine | 0.035 × 0.06 × 0.08 | 0, 0.035, -0.02 | #2E2E2C | 44 | hull |
| Bolt_Handle | bolt handle | 0.025 × 0.025 × 0.025 | 0.013, 0.085, 0.06 | #56606A | 32 | hull |
| Barrel | barrel, 8-sided | 0.024 × 0.024 × 0.52 | 0, 0.07, -0.22 | #56606A | 72 | hull |
| Muzzle | muzzle, 8-sided | 0.03 × 0.03 × 0.03 | 0, 0.07, -0.465 | #2E2E2C | 32 | hull |
| Scope_Tube | scope tube, 8-sided | 0.035 × 0.035 × 0.28 | 0, 0.145, 0 | #2E2E2C | 64 | hull |
| Scope_Bell | scope bell, 8-sided | 0.048 × 0.048 × 0.05 | 0, 0.146, -0.12 | #2E2E2C | 44 | hull |
| Scope_Mount_A | scope mount | 0.02 × 0.04 × 0.03 | 0, 0.115, -0.06 | #56606A | 32 | hull |
| Scope_Mount_B | scope mount | 0.02 × 0.04 × 0.03 | 0, 0.115, 0.07 | #56606A | 32 | hull |
| Sling_Swivel | sling swivel | 0.05 × 0.02 × 0.02 | 0, 0.03, 0.4 | #6B6F6A | 28 | hull |

## Ink (all hulled parts, class thickness 0.004 m)

- **Ink mesh:** `WeaponRifle_ink`
- Solidify 0.004 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Class ink thickness from `models/STYLE_BLENDER.md` (item = 0.004 m).
- **Hull manifest:** 16 hull, 0 detail parts (16 rows). Hull: Butt_Stock, Buttplate, Stock_Wrist, Fore_End, Fore_End_Cap, Receiver, Trigger_Guard, Magazine, Bolt_Handle, Barrel, Muzzle, Scope_Tube, Scope_Bell, Scope_Mount_A, Scope_Mount_B, Sling_Swivel. Detail: none.
- Hull rule: every `hull` row has min dimension ≥ 0.012 m (2 × 0.004 m ink + 0.004 m painted core). `detail` rows are only sub-threshold small parts (max dimension ≤ 0.20 m) left as painted detail on their carrier.
- Ink material `ink`: base #2A1C14, roughness 0.95, metallic 0, specular 0.10, emission 0, alpha 1. Vertex colour `Col` (Byte Color, Face Corner): light (1.00, 1.00, 1.00) for d ≥ 0.20, mid (0.80, 0.75, 0.68) for -0.25 ≤ d < 0.20, dark (0.56, 0.46, 0.38) for d < -0.25, d = dot(face normal, normalize(0.4, 0.5, 0.75)).
- Painted material `mat_weapon-rifle`: one 1024 px sRGB atlas, roughness 0.95, metallic 0, specular 0.10, no other maps.

## Collision and use

- Collision box: x -0.025..0.026, y 0.00..0.17, z -0.48..0.48 m — matches Bounds and part-table AABB.
- Collision: one box matching the visible mesh: 0.05 × 0.96 × 0.17 m centred on the origin. No invisible larger box.
- Player use: long-gun pickup (owner now allows guns); held by raider C across the body.

## Sheet traps

- **Owner rule change:** pre-existing docs (`docs/SWARM_CONTRACTS.md` line 658, `web/siege.js` line 9, `docs/SURVIVAL_DESIGN.md` lines 16/530/538) say "no guns"; the owner now wants guns and weapons in the game. This rifle is allowed and is the first gun model. The code lane owns combat stats; the mesh carries no logic.
- Do not copy the old `raider-night` brief ("pipe club, no gun"): that brief is superseded. Raider C carries this rifle; raider A carries `weapon-bat`.
- The night raid sheet gives no dimensions or palette swatch for the rifle (it is small in section 06): use the weapon palette from `weapons_sheet.webp` (worn wood #8B6E4E, black polymer #2E2E2C, steel #8C949C) and the colours in the table. Do not trace the picture's scope/no-scope ambiguity: build the scoped variant listed here only.
- Origin is ground centre, front -Z (not the weapons sheet's "origin at grip").
- No readable text, serial numbers or brand marks on stock, receiver or scope; wear is atlas paint.
- All parts stay inside z ±0.48 (old table spanned 1.25 m); barrel Ø0.024 m and bolt handle 0.025 m are above the 0.012 m item hull minimum.
- All parts stay inside z ±0.48 (old table spanned 1.25 m); barrel Ø0.024 m and bolt handle 0.025 m are above the 0.012 m item hull minimum.
- All parts stay inside z ±0.48 (old table spanned 1.25 m); barrel Ø0.024 m and bolt handle 0.025 m are above the 0.012 m item hull minimum.
- All parts stay inside z ±0.48 (old table spanned 1.25 m); barrel Ø0.024 m and bolt handle 0.025 m are above the 0.012 m item hull minimum.
- All parts stay inside z ±0.48 (old table spanned 1.25 m); barrel Ø0.024 m and bolt handle 0.025 m are above the 0.012 m item hull minimum.
- All parts stay inside z ±0.48 (old table spanned 1.25 m); barrel Ø0.024 m and bolt handle 0.025 m are above the 0.012 m item hull minimum.

## Done when

- [ ] Bounds: x -0.025..0.026, y 0.00..0.17, z -0.48..0.48 m
- [ ] Collision box matches Bounds: x -0.025..0.026, y 0.00..0.17, z -0.48..0.48 m
- [ ] Budget: paint tris 716 / cap 1500; ink tris 716; total 1432 / cap 3000; draws 2 / max 2; materials 2 / max 2; atlas 1024 px; GLB < 400 KB
- [ ] Hull manifest: 16 hull, 0 detail parts (see Ink)
