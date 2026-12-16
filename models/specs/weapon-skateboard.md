# weapon-skateboard

- **Ref:** `weapons_sheet.webp` 01 Skateboard — Melee Weapon. **Id:** `weapon-skateboard` — **new id, not in `web/model_pack.js` yet**. Distinct from the ride item `skateboard` (`MODEL_IDS.items.skateboard`); this is the throwable melee pickup the sheet calls "Skateboard — Melee Weapon". **File:** `models/weapon-skateboard/weapon-skateboard.glb`.
- **One line:** Worn 80 cm skateboard with re-taped grip, chipped paint underside, steel trucks and scuffed cream wheels.
- **Class:** item
- **Ink thickness:** 0.004 m
- **Size (W × D × H):** 0.21 × 0.80 × 0.12 m
- **Bounds (x, y, z):** x -0.105..0.105, y 0.00..0.12, z -0.40..0.40 m
- **Collision box:** x -0.105..0.105, y 0.00..0.12, z -0.40..0.40 m

## Size, grid, origin

- W × D × H: 0.21 × 0.80 × 0.12 m (header = part-table bounds = collision box = Done-when bounds).
- No grid footprint (handheld pickup).
- Origin: ground centre, front -Z. **Rest pose: lying flat on its wheels, grip tape up (+Y), length along Z, nose at -Z.** Not "origin at grip" (sheet dev note) — the grip point is given below for the hand attach instead of an empty node.
- Root node `WeaponSkateboard_Root`. Grip point (for hand attach, not a node): (0, 0.09, -0.10) — front truck area, centred on the deck.
- Deck is 0.014 m thick (above the 0.012 m item hull minimum); truck base sits on the axle (0.046 m) and the deck sits on the truck base (0.096 m), so nothing floats.

## Parts (painted meshes `WeaponSkateboard_Paint`, one atlas `mat_weapon-skateboard`, 1024 px; hull rule in Ink)

### WeaponSkateboard_Paint

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| Deck | deck, rounded ends, bevelled | 0.21 × 0.014 × 0.8 | 0, 0.103, 0 | #8A9A84 underside + #C05A32 graphic; top grip #2E2E2C | 60 | hull |
| Grip_Patch | grip tape patch | 0.14 × 0.01 × 0.2 | 0.02, 0.115, 0.22 | #1E1E1C | 12 | detail |
| Truck_F_Base | truck baseplate | 0.07 × 0.05 × 0.08 | 0, 0.071, -0.26 | #8C949C | 28 | hull |
| Truck_F_Hanger | truck hanger | 0.1 × 0.026 × 0.05 | 0, 0.06, -0.26 | #56606A | 28 | hull |
| Truck_F_Axle | truck axle | 0.18 × 0.022 × 0.022 | 0, 0.035, -0.26 | #56606A | 28 | hull |
| Truck_R_Base | truck baseplate | 0.07 × 0.05 × 0.08 | 0, 0.071, 0.26 | #8C949C | 28 | hull |
| Truck_R_Hanger | truck hanger | 0.1 × 0.026 × 0.05 | 0, 0.06, 0.26 | #56606A | 28 | hull |
| Truck_R_Axle | truck axle | 0.18 × 0.022 × 0.022 | 0, 0.035, 0.26 | #56606A | 28 | hull |
| Wheel_FL | wheel, 12-sided | 0.036 × 0.072 × 0.072 | -0.085, 0.036, -0.26 | #C8B48A | 72 | hull |
| Wheel_FR | wheel, 12-sided | 0.036 × 0.072 × 0.072 | 0.085, 0.036, -0.26 | #C8B48A | 72 | hull |
| Wheel_RL | wheel, 12-sided | 0.036 × 0.072 × 0.072 | -0.085, 0.036, 0.26 | #C8B48A | 72 | hull |
| Wheel_RR | wheel, 12-sided | 0.036 × 0.072 × 0.072 | 0.085, 0.036, 0.26 | #C8B48A | 72 | hull |

## Ink (all hulled parts, class thickness 0.004 m)

- **Ink mesh:** `WeaponSkateboard_ink`
- Solidify 0.004 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Class ink thickness from `models/STYLE_BLENDER.md` (item = 0.004 m).
- **Hull manifest:** 11 hull, 1 detail parts (12 rows). Hull: Deck, Truck_F_Base, Truck_F_Hanger, Truck_F_Axle, Truck_R_Base, Truck_R_Hanger, Truck_R_Axle, Wheel_FL, Wheel_FR, Wheel_RL, Wheel_RR. Detail: Grip_Patch.
- Hull rule: every `hull` row has min dimension ≥ 0.012 m (2 × 0.004 m ink + 0.004 m painted core). `detail` rows are only sub-threshold small parts (max dimension ≤ 0.20 m) left as painted detail on their carrier.
- Ink material `ink`: base #2A1C14, roughness 0.95, metallic 0, specular 0.10, emission 0, alpha 1. Vertex colour `Col` (Byte Color, Face Corner): light (1.00, 1.00, 1.00) for d ≥ 0.20, mid (0.80, 0.75, 0.68) for -0.25 ≤ d < 0.20, dark (0.56, 0.46, 0.38) for d < -0.25, d = dot(face normal, normalize(0.4, 0.5, 0.75)).
- Painted material `mat_weapon-skateboard`: one 1024 px sRGB atlas, roughness 0.95, metallic 0, specular 0.10, no other maps.

## Collision and use

- Collision box: x -0.105..0.105, y 0.00..0.12, z -0.40..0.40 m — matches Bounds and part-table AABB.
- Collision: one box matching the visible mesh: 0.21 × 0.80 × 0.12 m centred on the origin. No invisible larger box.
- Player use: throwable melee pickup; held at the grip point in `hand.R`; distinct from the ride item `skateboard`.

## Sheet traps

- "Origin at grip / center mass" is not the game convention: origin is ground centre, front -Z; grip point is given in this spec as a number, no extra empty node (plain GLB static items carry no empties).
- "ROGERSVILLE" graphic on the sheet is a branding mock: paint a faded wing/tree shape with **no readable text**, no lettering geometry.
- Sheet says "L 80cm"; game uses metres — 0.80 m.
- "Wear via trim + roughness map" — no roughness map exists in this pipeline; wear is atlas paint, single matte material.
- Concept labels ("MELEE / BLUNT", "FRONT", "SIDE", "L 80cm") and the paper backing are sheet chrome, not mesh.
- Do not confuse with the ride skateboard (`skateboard.glb`); this is a separate pickup.
- Grip_Patch is 0.010 m thick and 0.20 m long, so it is a `detail` row on the deck carrier (not hulled); the deck itself is 0.014 m thick and hulled.
- Grip_Patch is 0.010 m thick and 0.20 m long, so it is a `detail` row on the deck carrier (not hulled); the deck itself is 0.014 m thick and hulled.
- Grip_Patch is 0.010 m thick and 0.20 m long, so it is a `detail` row on the deck carrier (not hulled); the deck itself is 0.014 m thick and hulled.
- Grip_Patch is 0.010 m thick and 0.20 m long, so it is a `detail` row on the deck carrier (not hulled); the deck itself is 0.014 m thick and hulled.
- Grip_Patch is 0.010 m thick and 0.20 m long, so it is a `detail` row on the deck carrier (not hulled); the deck itself is 0.014 m thick and hulled.
- Grip_Patch is 0.010 m thick and 0.20 m long, so it is a `detail` row on the deck carrier (not hulled); the deck itself is 0.014 m thick and hulled.

## Done when

- [ ] Bounds: x -0.105..0.105, y 0.00..0.12, z -0.40..0.40 m
- [ ] Collision box matches Bounds: x -0.105..0.105, y 0.00..0.12, z -0.40..0.40 m
- [ ] Budget: paint tris 528 / cap 1500; ink tris 516; total 1044 / cap 3000; draws 2 / max 2; materials 2 / max 2; atlas 1024 px; GLB < 400 KB
- [ ] Hull manifest: 11 hull, 1 detail parts (see Ink)
