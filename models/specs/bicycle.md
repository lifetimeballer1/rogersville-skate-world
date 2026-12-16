# bicycle

- **Ref:** `vehicles_sheet.webp` 01 Bicycle. **Id:** `bicycle` (`MODEL_IDS.playerVehicles.bike = 'bicycle'`; player ride `bike`). **File:** `models/bicycle/bicycle.glb` (replaces the old GLB in the game's new-model slot).
- **One line:** Worn single-speed town bike: faded green step-through frame, wire front basket, rear rack, cream-brown tyres, brown saddle.
- **Class:** bike
- **Ink thickness:** 0.014 m
- **Size (W × D × H):** 0.70 × 1.72 × 1.165 m
- **Bounds (x, y, z):** x -0.35..0.35, y 0.00..1.165, z -0.86..0.86 m
- **Collision box:** x -0.35..0.35, y 0.00..1.165, z -0.86..0.86 m
- **Waiver:** 6 draws / 2 materials: the game's bike contract needs animated nodes `wheel_F`, `wheel_R`, `crank_L`, `crank_R` (web/game.js `warnVehicleNodes`), so paint is 5 meshes + one merged ink mesh. Same exception pattern as the README `police-cruiser` 8-draw case; needs the matching README/AUDIT entry (outside this PR's files).

## Size, grid, origin

- W × D × H: 0.70 × 1.72 × 1.165 m (header = part-table bounds = collision box = Done-when bounds).
- Origin: ground centre, front -Z (front wheel and basket at -Z; +Y up; Blender front +Y). Root node `Bicycle_Root` at scale 1, rotation 0. No road grid footprint (vehicle).
- **Required animated nodes:** `wheel_F`, `wheel_R`, `crank_L`, `crank_R` (the game's bike contract in `web/game.js` `warnVehicleNodes`; NOT `wheel_FL/FR/RL/RR`). Node origins: `wheel_F` (0, 0.34, -0.52), `wheel_R` (0, 0.34, 0.52) at the hub centres; `crank_L` and `crank_R` both at the bottom bracket (0, 0.27, 0.05). Wheel and crank geometry is centred on its node origin so it spins around X; table positions are model-space rest-pose metres.
- Wheels Ø0.68 m (game wheel radius 0.34 m), wheelbase 1.04 m; saddle top 0.97 m at z +0.30; bottom bracket at (0, 0.27, 0.05); bbox width 0.70 m from the grips (x ±0.35), length 1.72 m from the two tyres (z ±0.86), height 1.16 m at the handlebar top.

## Parts (painted meshes `Bicycle_Paint`, `wheel_F`, `wheel_R`, `crank_L`, `crank_R`, one atlas `mat_bicycle`, 1024 px; hull rule in Ink)

### Bicycle_Paint

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| HeadTube | tube, chamfered | 0.07 × 0.2 × 0.07 | 0, 0.9, -0.42 | #7E9078 | 48 | hull |
| Head_Badge | head badge plate | 0.09 × 0.09 × 0.04 | 0, 0.9, -0.465 | #B9C2B8 | 28 | hull |
| DownTube | tube, chamfered | 0.05 × 0.05 × 0.8 | 0, 0.62, -0.12 | #7E9078 | 60 | hull |
| TopTube | tube, chamfered | 0.045 × 0.045 × 0.62 | 0, 0.88, -0.1 | #7E9078 | 56 | hull |
| SeatTube | tube, chamfered | 0.05 × 0.66 × 0.05 | 0, 0.62, 0.24 | #5C6B58 | 60 | hull |
| ChainStay | tube, chamfered | 0.05 × 0.05 × 0.5 | 0, 0.34, 0.3 | #5C6B58 | 52 | hull |
| SeatStay | tube, chamfered | 0.045 × 0.56 × 0.045 | 0, 0.62, 0.5 | #5C6B58 | 48 | hull |
| Fork_L | tapered blade, 8-sided | 0.04 × 0.6 × 0.04 | -0.055, 0.62, -0.5 | #5C6B58 | 64 | hull |
| Fork_R | tapered blade, 8-sided | 0.04 × 0.6 × 0.04 | 0.055, 0.62, -0.5 | #5C6B58 | 64 | hull |
| Stem | tube, 8-sided | 0.04 × 0.14 × 0.04 | 0, 1.06, -0.42 | #6B6F6A | 36 | hull |
| Handlebar | bar, 8-sided | 0.64 × 0.04 × 0.04 | 0, 1.14, -0.42 | #6B6F6A | 64 | hull |
| Grip_L | grip, 8-sided | 0.05 × 0.05 × 0.05 | -0.325, 1.14, -0.42 | #8B6E4E | 32 | hull |
| Grip_R | grip, 8-sided | 0.05 × 0.05 × 0.05 | 0.325, 1.14, -0.42 | #8B6E4E | 32 | hull |
| Bell | bell dome | 0.06 × 0.06 × 0.06 | 0.12, 1.11, -0.42 | #B9C2B8 | 36 | hull |
| SeatPost | tube, 8-sided | 0.04 × 0.16 × 0.04 | 0, 0.88, 0.28 | #6B6F6A | 32 | hull |
| Seat_Clamp | clamp collar | 0.07 × 0.05 × 0.07 | 0, 0.955, 0.28 | #56606A | 28 | hull |
| Saddle | saddle, sculpted | 0.24 × 0.08 × 0.28 | 0, 0.93, 0.3 | #8B6E4E | 96 | hull |
| RearRack | tube rack | 0.3 × 0.04 × 0.44 | 0, 0.8, 0.56 | #6B6F6A | 52 | hull |
| Rack_Strut_L | rack stay | 0.04 × 0.44 × 0.04 | -0.13, 0.6, 0.74 | #6B6F6A | 32 | hull |
| Rack_Strut_R | rack stay | 0.04 × 0.44 × 0.04 | 0.13, 0.6, 0.74 | #6B6F6A | 32 | hull |
| ChainGuard | guard plate, bevelled | 0.04 × 0.12 × 0.48 | 0.06, 0.31, 0.24 | #5C6B58 | 48 | hull |
| Chain | chain run | 0.034 × 0.06 × 0.44 | 0.045, 0.33, 0.26 | #2E2E2C | 44 | hull |
| Chainring | chainring, 12-sided | 0.036 × 0.22 × 0.22 | 0.07, 0.27, 0.05 | #6B6F6A | 96 | hull |
| Fender_F_A | fender arch, bevelled | 0.1 × 0.04 × 0.3 | 0, 0.7, -0.7 | #7E9078 | 64 | hull |
| Fender_F_B | fender arch, bevelled | 0.1 × 0.04 × 0.3 | 0, 0.7, -0.4 | #7E9078 | 64 | hull |
| Fender_R_A | fender arch, bevelled | 0.1 × 0.04 × 0.3 | 0, 0.7, 0.7 | #7E9078 | 64 | hull |
| Fender_R_B | fender arch, bevelled | 0.1 × 0.04 × 0.3 | 0, 0.7, 0.4 | #7E9078 | 64 | hull |
| Basket_Bottom | wire basket base | 0.36 × 0.036 × 0.28 | 0, 0.8, -0.68 | #6B6F6A | 64 | hull |
| Basket_Front | wire basket wall | 0.36 × 0.22 × 0.036 | 0, 0.91, -0.8 | #6B6F6A | 64 | hull |
| Basket_Back | wire basket wall | 0.36 × 0.22 × 0.036 | 0, 0.91, -0.56 | #6B6F6A | 64 | hull |
| Basket_L | wire basket wall | 0.036 × 0.22 × 0.28 | -0.162, 0.91, -0.68 | #6B6F6A | 64 | hull |
| Basket_R | wire basket wall | 0.036 × 0.22 × 0.28 | 0.162, 0.91, -0.68 | #6B6F6A | 64 | hull |
| Basket_Rib_FL | basket rib | 0.034 × 0.22 × 0.044 | -0.09, 0.91, -0.8 | #6B6F6A | 40 | hull |
| Basket_Rib_FR | basket rib | 0.034 × 0.22 × 0.044 | 0.09, 0.91, -0.8 | #6B6F6A | 40 | hull |
| Basket_Rib_BL | basket rib | 0.034 × 0.22 × 0.044 | -0.09, 0.91, -0.56 | #6B6F6A | 40 | hull |
| Basket_Rib_BR | basket rib | 0.034 × 0.22 × 0.044 | 0.09, 0.91, -0.56 | #6B6F6A | 40 | hull |
| Basket_Strut_L | basket stay | 0.04 × 0.3 × 0.04 | -0.1, 0.72, -0.52 | #6B6F6A | 32 | hull |
| Basket_Strut_R | basket stay | 0.04 × 0.3 × 0.04 | 0.1, 0.72, -0.52 | #6B6F6A | 32 | hull |
| Cargo_Bottle | bottle, 8-sided | 0.08 × 0.2 × 0.08 | -0.06, 0.92, -0.68 | #B9C2B8 | 64 | hull |
| Kickstand | kickstand, 8-sided | 0.04 × 0.34 × 0.04 | 0.055, 0.19, 0.14 | #6B6F6A | 32 | hull |
| Reflector | reflector, bevelled | 0.05 × 0.08 × 0.04 | 0, 0.7, 0.84 | #A65A3A | 28 | hull |

### wheel_F

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| Tyre_F | tyre, 24-sided ring | 0.06 × 0.68 × 0.68 | 0, 0.34, -0.52 | #C9B89A / tread #2E2E2E | 180 | hull |
| Hub_F | hub, 8-sided, axis X | 0.1 × 0.12 × 0.12 | 0, 0.34, -0.52 | #6B6F6A | 60 | hull |
| Axle_F | axle nut | 0.18 × 0.04 × 0.04 | 0, 0.34, -0.52 | #8B939C | 32 | hull |

### wheel_R

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| Tyre_R | tyre, 24-sided ring | 0.06 × 0.68 × 0.68 | 0, 0.34, 0.52 | #C9B89A / tread #2E2E2E | 180 | hull |
| Hub_R | hub, 8-sided, axis X | 0.1 × 0.12 × 0.12 | 0, 0.34, 0.52 | #6B6F6A | 60 | hull |
| Axle_R | axle nut | 0.18 × 0.04 × 0.04 | 0, 0.34, 0.52 | #8B939C | 32 | hull |

### crank_L

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| Arm_L | crank arm, bevelled | 0.034 × 0.2 × 0.034 | -0.06, 0.27, 0.05 | #6B6F6A | 52 | hull |
| Pedal_L | pedal, bevelled | 0.1 × 0.036 × 0.08 | -0.1, 0.15, 0.05 | #2E2E2E | 40 | hull |

### crank_R

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| Arm_R | crank arm, bevelled | 0.034 × 0.2 × 0.034 | 0.06, 0.27, 0.05 | #6B6F6A | 52 | hull |
| Pedal_R | pedal, bevelled | 0.1 × 0.036 × 0.08 | 0.1, 0.39, 0.05 | #2E2E2E | 40 | hull |

## Ink (all hulled parts, class thickness 0.014 m)

- **Ink mesh:** `Bicycle_ink`
- Solidify 0.014 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Class ink thickness from `models/STYLE_BLENDER.md` (bike = 0.014 m).
- **Hull manifest:** 51 hull, 0 detail parts (51 rows). Hull: HeadTube, Head_Badge, DownTube, TopTube, SeatTube, ChainStay, SeatStay, Fork_L, Fork_R, Stem, Handlebar, Grip_L, Grip_R, Bell, SeatPost, Seat_Clamp, Saddle, RearRack, Rack_Strut_L, Rack_Strut_R, ChainGuard, Chain, Chainring, Fender_F_A, Fender_F_B, Fender_R_A, Fender_R_B, Basket_Bottom, Basket_Front, Basket_Back, Basket_L, Basket_R, Basket_Rib_FL, Basket_Rib_FR, Basket_Rib_BL, Basket_Rib_BR, Basket_Strut_L, Basket_Strut_R, Cargo_Bottle, Kickstand, Reflector, Tyre_F, Hub_F, Axle_F, Tyre_R, Hub_R, Axle_R, Arm_L, Pedal_L, Arm_R, Pedal_R. Detail: none.
- Hull rule: every `hull` row has min dimension ≥ 0.032 m (2 × 0.014 m ink + 0.004 m painted core). `detail` rows are only sub-threshold small parts (max dimension ≤ 0.20 m) left as painted detail on their carrier.
- Ink material `ink`: base #2A1C14, roughness 0.95, metallic 0, specular 0.10, emission 0, alpha 1. Vertex colour `Col` (Byte Color, Face Corner): light (1.00, 1.00, 1.00) for d ≥ 0.20, mid (0.80, 0.75, 0.68) for -0.25 ≤ d < 0.20, dark (0.56, 0.46, 0.38) for d < -0.25, d = dot(face normal, normalize(0.4, 0.5, 0.75)).
- Painted material `mat_bicycle`: one 1024 px sRGB atlas, roughness 0.95, metallic 0, specular 0.10, no other maps.

## Collision and use

- Collision box: x -0.35..0.35, y 0.00..1.165, z -0.86..0.86 m — matches Bounds and part-table AABB.
- Game collision: no mesh-derived collider for player rides; the rig uses `rigs.bike` capsule/box footprint (0.70 × 1.72 m, height 1.16 m) and a single ground contact. Rider capsule width 0.70 m; nothing invisible beyond the handlebar/basket extents.
- Player use: rideable (`bike` type), entered from the side; wheels spin via `wheel_F`/`wheel_R` around local X, cranks via `crank_L`/`crank_R` at (0, 0.27, 0.05). Also usable as a parked prop (same file).

## Sheet traps

- Sheet length ≈ 1.78 m contradicts the game contract 1.72 × 0.70 m; use the game numbers.
- The general rule mentions `wheel_FL/FR/RL/RR` and `crank_L/R`; for bicycles the game requires `wheel_F`, `wheel_R`, `crank_L`, `crank_R` (`web/game.js` line 1433). No wheel_FL/FR/RL/RR.
- Sheet "SCALE 1:1 • GRID = 0.5m" is sheet chrome; game vehicles are not grid-snapped.
- "ROGERSVILLE" water tower, labels ("FRONT", "REAR", "SIDE — L (drive)", "grip, worn", "wire basket") are sheet chrome, not mesh text or decals. No brand badges.
- Mud, chain rust, taped grip, dented basket, faded paint are paint only (no second roughness map; sheet says "2–4% roughness variation" — skip it, single matte material).
- Notes say "keep silhouettes readable — quiet, lived-in, not apocalyptic"; no baked grime geometry beyond the listed parts.
- Spokes are painted (light/dark stripes on the tyre sidewall and hub face), not separate thin boxes, so no spoke sits inside the tyre's bounding box; hubs and axle nuts protrude past the tyre width (x ±0.09) and stay hulled.
- Every tube/fender/basket panel is at least 0.036 m thick, above the 0.032 m bike hull minimum (2 × 0.014 + 0.004 m).
- Spokes are painted (light/dark stripes on the tyre sidewall and hub face), not separate thin boxes, so no spoke sits inside the tyre's bounding box; hubs and axle nuts protrude past the tyre width (x ±0.09) and stay hulled.
- Every tube/fender/basket panel is at least 0.036 m thick, above the 0.032 m bike hull minimum (2 × 0.014 + 0.004 m).
- Spokes are painted (light/dark stripes on the tyre sidewall and hub face), not separate thin boxes, so no spoke sits inside the tyre's bounding box; hubs and axle nuts protrude past the tyre width (x ±0.09) and stay hulled.
- Every tube/fender/basket panel is at least 0.036 m thick, above the 0.032 m bike hull minimum (2 × 0.014 + 0.004 m).
- Spokes are painted (light/dark stripes on the tyre sidewall and hub face), not separate thin boxes, so no spoke sits inside the tyre's bounding box; hubs and axle nuts protrude past the tyre width (x ±0.09) and stay hulled.
- Every tube/fender/basket panel is at least 0.036 m thick, above the 0.032 m bike hull minimum (2 × 0.014 + 0.004 m).
- Spokes are painted (light/dark stripes on the tyre sidewall and hub face), not separate thin boxes, so no spoke sits inside the tyre's bounding box; hubs and axle nuts protrude past the tyre width (x ±0.09) and stay hulled.
- Every tube/fender/basket panel is at least 0.036 m thick, above the 0.032 m bike hull minimum (2 × 0.014 + 0.004 m).
- Spokes are painted (light/dark stripes on the tyre sidewall and hub face), not separate thin boxes, so no spoke sits inside the tyre's bounding box; hubs and axle nuts protrude past the tyre width (x ±0.09) and stay hulled.
- Every tube/fender/basket panel is at least 0.036 m thick, above the 0.032 m bike hull minimum (2 × 0.014 + 0.004 m).
- Spokes are painted (light/dark stripes on the tyre sidewall and hub face), not separate thin boxes, so no spoke sits inside the tyre's bounding box; hubs and axle nuts protrude past the tyre width (x ±0.09) and stay hulled.
- Every tube/fender/basket panel is at least 0.036 m thick, above the 0.032 m bike hull minimum (2 × 0.014 + 0.004 m).

## Done when

- [ ] Bounds: x -0.35..0.35, y 0.00..1.165, z -0.86..0.86 m
- [ ] Collision box matches Bounds: x -0.35..0.35, y 0.00..1.165, z -0.86..0.86 m
- [ ] Budget: paint tris 2792 / cap 4000; ink tris 2792; total 5584 / cap 8000; draws 6 / max 6; materials 2 / max 2; atlas 1024 px; GLB < 1024 KB
- [ ] Hull manifest: 51 hull, 0 detail parts (see Ink)
- [ ] Nodes `wheel_F`, `wheel_R`, `crank_L`, `crank_R` exist with origins at the stated points; wheels Ø0.68 m; saddle top 0.97 m at z +0.30; front -Z.
- [ ] GLB plain, embedded texture, no Draco/meshopt; `models/_lib/audit_model.py` `bike` passes (waiver in header for the animated-node draws).
