# weapon-skateboard

- **Ref:** `weapons_sheet.webp` 01 Skateboard — Melee Weapon. **Id:** `weapon-skateboard` — **new id, not in `web/model_pack.js` yet**. Distinct from the ride item `skateboard` (`MODEL_IDS.items.skateboard`); this is the throwable melee pickup the sheet calls "Skateboard — Melee Weapon". **File:** `models/weapon-skateboard/weapon-skateboard.glb`.
- **One line:** Worn 80 cm skateboard with re-taped grip, chipped paint underside, steel trucks and scuffed cream wheels.

## Size, grid, origin

- W × D × H (rest pose): 0.21 × 0.80 × 0.12 m (sheet L 80 cm). Deck 0.21 × 0.012 × 0.80 m; wheels Ø0.072 m.
- No grid footprint (handheld pickup).
- Origin: ground centre, front -Z. **Rest pose: lying flat on its wheels, grip tape up (+Y), length along Z, nose at -Z.** Not "origin at grip" (sheet dev note) — the grip point is given below for the hand attach instead of an empty node.
- Root node `WeaponSkateboard_Root`. Grip point (for hand attach, not a node): (0, 0.09, -0.10) — front truck area, centered on the deck.

## Parts (painted mesh `WeaponSkateboard_Paint`, atlas `mat_weapon-skateboard`)

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris |
|---|---|---|---|---|---|
| Deck | box, rounded ends via chamfer | 0.21 × 0.014 × 0.80 | 0, 0.106, 0 | underside #8A9A84 + graphic #C05A32; top grip #2E2E2C | 24 |
| Grip_Patch | box | 0.14 × 0.004 × 0.22 | 0.02, 0.114, 0.22 | #1E1E1C | 12 |
| Truck_F_Base | box | 0.07 × 0.025 × 0.08 | 0, 0.086, -0.26 | #8C949C | 12 |
| Truck_F_Axle | box | 0.18 × 0.022 × 0.022 | 0, 0.036, -0.26 | #56606A | 12 |
| Truck_R_Base | box | 0.07 × 0.025 × 0.08 | 0, 0.086, 0.26 | #8C949C | 12 |
| Truck_R_Axle | box | 0.18 × 0.022 × 0.022 | 0, 0.036, 0.26 | #56606A | 12 |
| Wheel_FL/FR/RL/RR | cylinder Ø0.072 × 0.036, axis X | 0.036 × 0.072 × 0.072 each | ±0.085, 0.036, ±0.26 | #C8B48A | 24 each |
| Scuff_And_Chip | paint only | — | deck nose/tail, wheel faces | #D6C3A3 / #E8DCC4 | 0 |

**Budget:** atlas ≤ 1024 px (512 px fine). Paint tris ≤ 180 (sheet dev note LOD0 800–2,500 tris is a whole-set guide; `audit_model.py` `item` cap is 3,000; ceiling 6,000). Ink tris ≤ paint. Total ≤ 360 (ceiling 20,000). Draws: 2 (paint + ink). GLB < 1.5 MB (aim < 400 KB).

## Ink (all parts)

- One shell `WeaponSkateboard_ink`: duplicate of painted mesh, Solidify 0.012 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Material `ink`: #2A1C14, roughness 0.95, metallic 0, specular 0.10, emission 0, alpha 1.
- Vertex colour `Col` (Byte Color, Face Corner): light (1.00, 1.00, 1.00) d ≥ 0.20; mid (0.80, 0.75, 0.68) -0.25 ≤ d < 0.20; dark (0.56, 0.46, 0.38) d < -0.25; d = dot(face normal, normalize(0.4, 0.5, 0.75)).
- Painted material `mat_weapon-skateboard`: one sRGB atlas, roughness 0.95, metallic 0, specular 0.10, no other maps.
- Hand rule: every part over 0.20 m (deck only) is hulled; trucks/wheels/patch stay paint only. Coverage ≤ 0.085 m. Overrides `STYLE_BLENDER.md` thickness table.

## Collision and use

- Collision box: 0.21 × 0.12 × 0.80 m, exactly the visible bounds, centred on the origin (simple box proxy as the sheet asks). Items use a small pickup radius in game, no larger footprint.
- Player use: throwable blunt melee pickup; held in the right hand at the grip point, swings along -Z. Same physics proxy whether lying, held or thrown.

## Sheet traps

- "Origin at grip / center mass" is not the game convention: origin is ground centre, front -Z; grip point is given in this spec as a number, no extra empty node (plain GLB static items carry no empties).
- "ROGERSVILLE" graphic on the sheet is a branding mock: paint a faded wing/tree shape with **no readable text**, no lettering geometry.
- Sheet says "L 80cm"; game uses metres — 0.80 m.
- "Wear via trim + roughness map" — no roughness map exists in this pipeline; wear is atlas paint, single matte material.
- Concept labels ("MELEE / BLUNT", "FRONT", "SIDE", "L 80cm") and the paper backing are sheet chrome, not mesh.
- Do not confuse with the ride skateboard (`skateboard.glb`); this is a separate pickup.

## Done when

- [ ] Rest-pose bounds x ±0.105, y 0.00–0.12, z ±0.40; nose at -Z; root `WeaponSkateboard_Root`.
- [ ] Paint tris ≤ 180; ink ≤ paint; 2 draws; atlas ≤ 1024; one paint material + `ink`; GLB plain < 1.5 MB; `audit_model.py` passes.
- [ ] `WeaponSkateboard_ink` 0.012 m, flipped, rim off, material checks pass; deck hulled; coverage ≤ 0.085 m.
- [ ] No readable text; collision box equals visible bounds.
