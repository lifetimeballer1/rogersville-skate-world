# bicycle

- **Ref:** `vehicles_sheet.webp` 01 Bicycle. **Id:** `bicycle` (`MODEL_IDS.playerVehicles.bike = 'bicycle'`; player ride `bike`). **File:** `models/bicycle/bicycle.glb` (replaces the old GLB in the game's new-model slot).
- **One line:** Worn single-speed town bike: faded green step-through frame, wire front basket, rear rack, cream-brown tyres, brown saddle.

## Size, grid, origin

- W × D × H: 0.70 × 1.72 × 1.16 m (sheet says ≈ 1.78 m long; game contract is 1.72 × 0.70 m). Wheels Ø0.68 m (game wheel radius 0.34 m).
- Origin: ground centre, front -Z (front wheel and basket at -Z; +Y up; Blender front +Y). Root node `Bicycle_Root` at scale 1, rotation 0. No road grid footprint (vehicle).
- **Required animated nodes:** `wheel_F`, `wheel_R`, `crank_L`, `crank_R` (the game's bike contract in `web/game.js` `warnVehicleNodes`; NOT `wheel_FL/FR/RL/RR`). Node origins: `wheel_F` (0, 0.34, -0.52), `wheel_R` (0, 0.34, 0.52) at the hub centres; `crank_L` and `crank_R` both at the bottom bracket (0, 0.27, 0.05). Wheel and crank geometry is centred on its node origin so spin around X (wheels) and X? — wheels spin around their axle (local X), cranks orbit the bottom bracket around X. Crank_L is the -X arm, crank_R the +X arm.
- **Rider fit (hard-coded in `web/game.js`):** saddle top y ≈ 0.97 m at z ≈ +0.30; bottom bracket at (0, 0.27, 0.05).

## Parts (painted mesh `Bicycle_Paint`; material `mat_bicycle_paint`)

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris |
|---|---|---|---|---|---|
| Frame_DownTube | box | 0.055 × 0.055 × 0.84 | 0, 0.60, -0.10, rot X 58° | #7E9078 | 12 |
| Frame_SeatTube | box | 0.055 × 0.70 × 0.055 | 0, 0.62, 0.28, rot X -15° | #5C6B58 | 12 |
| Frame_ChainStay | box | 0.05 × 0.05 × 0.50 | 0, 0.34, 0.30 | #5C6B58 | 12 |
| Frame_SeatStay | box | 0.045 × 0.045 × 0.62 | 0, 0.55, 0.36, rot X 20° | #5C6B58 | 12 |
| HeadTube | box | 0.07 × 0.18 × 0.07 | 0, 0.90, -0.42 | #7E9078 | 12 |
| Fork_L | box | 0.045 × 0.62 × 0.045 | -0.05, 0.62, -0.50, rot X -12° | #5C6B58 | 12 |
| Fork_R | box | 0.045 × 0.62 × 0.045 | 0.05, 0.62, -0.50, rot X -12° | #5C6B58 | 12 |
| Stem | box | 0.04 × 0.04 × 0.16 | 0, 1.00, -0.40, rot X 20° | #6B6F6A | 12 |
| Handlebar | box | 0.60 × 0.04 × 0.04 | 0, 1.10, -0.36 | #6B6F6A | 12 |
| Grip_L | box | 0.11 × 0.045 × 0.045 | -0.25, 1.10, -0.36 | #8B6E4E | 12 |
| Grip_R | box | 0.11 × 0.045 × 0.045 | 0.25, 1.10, -0.36 | #8B6E4E | 12 |
| SeatPost | box | 0.04 × 0.22 × 0.04 | 0, 0.86, 0.30 | #6B6F6A | 12 |
| Saddle | box | 0.22 × 0.08 × 0.28 | 0, 0.97, 0.30 | #8B6E4E | 12 |
| RearRack | box | 0.28 × 0.04 × 0.42 | 0, 0.78, 0.62 | #6B6F6A | 12 |
| ChainGuard | box | 0.03 × 0.12 × 0.52 | 0.09, 0.30, 0.22 | #5C6B58 | 12 |
| Fender_F_A | box | 0.08 × 0.03 × 0.30 | 0, 0.62, -0.66, rot X 35° | #7E9078 | 12 |
| Fender_F_B | box | 0.08 × 0.03 × 0.30 | 0, 0.62, -0.36, rot X -35° | #7E9078 | 12 |
| Fender_R_A | box | 0.08 × 0.03 × 0.30 | 0, 0.62, 0.64, rot X -35° | #7E9078 | 12 |
| Fender_R_B | box | 0.08 × 0.03 × 0.30 | 0, 0.62, 0.34, rot X 35° | #7E9078 | 12 |
| Basket_Front | box | 0.34 × 0.22 × 0.02 | 0, 0.88, -0.78 | #6B6F6A | 12 |
| Basket_Back | box | 0.34 × 0.22 × 0.02 | 0, 0.88, -0.50 | #6B6F6A | 12 |
| Basket_L | box | 0.02 × 0.22 × 0.28 | -0.16, 0.88, -0.64 | #6B6F6A | 12 |
| Basket_R | box | 0.02 × 0.22 × 0.28 | 0.16, 0.88, -0.64 | #6B6F6A | 12 |
| Basket_Bottom | box | 0.34 × 0.02 × 0.28 | 0, 0.77, -0.64 | #6B6F6A | 12 |
| Cargo_Bottle | cylinder Ø0.07 × 0.20 | 0.07 × 0.20 × 0.07 | -0.07, 0.97, -0.64 | #B9C2B8 | 12 |
| Kickstand | box | 0.03 × 0.36 × 0.03 | 0.08, 0.18, 0.12, rot Z -15° | #6B6F6A | 12 |
| Reflector | box | 0.05 × 0.08 × 0.02 | 0, 0.72, 0.86 | #A65A3A | 12 |
| Rust_And_Tape | paint only | — | frame/chain/spokes | #A65A3A / #2E2E2C | 0 |
| **wheel_F** (node at 0, 0.34, -0.52) | | | | | |
| Tyre_F | cylinder Ø0.68 × 0.06, axis X | 0.06 × 0.68 × 0.68 | 0, 0, 0 local | #C9B89A / tread #2E2E2E | 24 |
| Spokes_F (4 bars) | box ×4 | 0.02 × 0.60 × 0.02 | 0, 0, 0 local, rot X 0/45/90/135° | #6B6F6A | 48 |
| Hub_F | cylinder Ø0.08 × 0.10 | 0.10 × 0.08 × 0.08 | 0, 0, 0 local | #6B6F6A | 12 |
| **wheel_R** (node at 0, 0.34, 0.52) | | | | | |
| Tyre_R | cylinder Ø0.68 × 0.06, axis X | 0.06 × 0.68 × 0.68 | 0, 0, 0 local | #C9B89A / tread #2E2E2E | 24 |
| Spokes_R (4 bars) | box ×4 | 0.02 × 0.60 × 0.02 | 0, 0, 0 local, rot X 0/45/90/135° | #6B6F6A | 48 |
| Hub_R | cylinder Ø0.08 × 0.10 | 0.10 × 0.08 × 0.08 | 0, 0, 0 local | #6B6F6A | 12 |
| **crank_L** (node at 0, 0.27, 0.05) | | | | | |
| Arm_L | box | 0.03 × 0.20 × 0.03 | -0.06, 0, 0 local | #6B6F6A | 12 |
| Pedal_L | box | 0.10 × 0.03 × 0.08 | -0.10, -0.12, 0 local | #2E2E2E | 12 |
| **crank_R** (node at 0, 0.27, 0.05) | | | | | |
| Arm_R | box | 0.03 × 0.20 × 0.03 | 0.06, 0, 0 local | #6B6F6A | 12 |
| Pedal_R | box | 0.10 × 0.03 × 0.08 | 0.10, 0.12, 0 local | #2E2E2E | 12 |

**Budget:** atlas ≤ 1024 px (1 atlas). Paint tris ≤ 900 (ceiling 6,000; bike class target 3,000–6,000, hard cap 8,000 total). Ink tris ≤ paint. Total ≤ 1,800. **Draws: 6** (paint body, wheel_F, wheel_R, crank_L, crank_R, ink; ceiling 8). GLB < 1.5 MB. Plain GLB only.

## Ink (all parts)

- One shell `Bicycle_ink`: duplicate of the painted body (`Bicycle_Paint`) and the four wheel/crank nodes at rest (not the separate materials — there are none here), joined into one mesh; Solidify 0.012 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Material `ink`: #2A1C14, roughness 0.95, metallic 0, specular 0.10, emission 0, alpha 1.
- Vertex colour `Col` (Byte Color, Face Corner): light (1.00, 1.00, 1.00) d ≥ 0.20; mid (0.80, 0.75, 0.68) -0.25 ≤ d < 0.20; dark (0.56, 0.46, 0.38) d < -0.25; d = dot(face normal, normalize(0.4, 0.5, 0.75)).
- Painted material `mat_bicycle_paint`: one 1024 px sRGB atlas, roughness 0.95, metallic 0, specular 0.10, no other maps.
- Hand rule: every part over 0.20 m is in the hull (frame tubes, forks, rack, basket sides, rims/spokes, cranks); only ≤ 0.20 m parts may stay paint only. Coverage ≤ 0.085 m. Overrides `STYLE_BLENDER.md` thickness table (0.014 m vehicles).

## Collision and use

- Game collision: no mesh-derived collider for player rides; the rig uses `rigs.bike` capsule/box footprint (0.70 × 1.72 m, height 1.16 m) and a single ground contact. Rider capsule width 0.70 m; nothing invisible beyond the handlebar/basket extents.
- Player use: rideable (`bike` type), entered from the side; wheels spin via `wheel_F`/`wheel_R` around local X, cranks via `crank_L`/`crank_R` at (0, 0.27, 0.05). Also usable as a parked prop (same file).

## Sheet traps

- Sheet length ≈ 1.78 m contradicts the game contract 1.72 × 0.70 m; use the game numbers.
- The general rule mentions `wheel_FL/FR/RL/RR` and `crank_L/R`; for bicycles the game requires `wheel_F`, `wheel_R`, `crank_L`, `crank_R` (`web/game.js` line 1433). No wheel_FL/FR/RL/RR.
- Sheet "SCALE 1:1 • GRID = 0.5m" is sheet chrome; game vehicles are not grid-snapped.
- "ROGERSVILLE" water tower, labels ("FRONT", "REAR", "SIDE — L (drive)", "grip, worn", "wire basket") are sheet chrome, not mesh text or decals. No brand badges.
- Mud, chain rust, taped grip, dented basket, faded paint are paint only (no second roughness map; sheet says "2–4% roughness variation" — skip it, single matte material).
- Notes say "keep silhouettes readable — quiet, lived-in, not apocalyptic"; no baked grime geometry beyond the listed parts.

## Done when

- [ ] Nodes `wheel_F`, `wheel_R`, `crank_L`, `crank_R` exist with origins at the stated points; wheels Ø0.68 m; saddle top ≈ 0.97 m at z +0.30; bounds W 0.70, L 1.72, H 1.16.
- [ ] Paint tris ≤ 900; ink ≤ paint; total ≤ 1,800; draws ≤ 6; atlas ≤ 1024; one `mat_bicycle_paint` + `ink`.
- [ ] `Bicycle_ink` 0.012 m, flipped, rim off, material checks pass; parts > 0.20 m hulled; coverage ≤ 0.085 m.
- [ ] GLB plain, embedded, < 1.5 MB; `audit_model.py` `bike` passes; game reports `playerVehicle.bike = new:bicycle` with no missing-node warning.
