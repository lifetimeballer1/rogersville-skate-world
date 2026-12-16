# pickup

- **Ref:** `vehicles_sheet.webp` 03 Pickup Truck. **Id:** `pickup` (`MODEL_IDS.playerVehicles.pickup = 'pickup'`, `MODEL_IDS.parkedCars.truck = 'pickup'`). **File:** `models/pickup/pickup.glb` (replaces the old GLB in the new-model slot).
- **One line:** Single-cab, long-bed work pickup in faded cream: rusty hood chip, wood bed rails, faded door graphic, worn steel wheels.

## Size, grid, origin

- W × D × H: 2.02 × 5.90 × 1.90 m (sheet says ≈ 5.08 m long; game contract is 5.90 × 2.02 × 1.90, and it is a single cab, not the old crew cab). Wheel radius 0.40 m (Ø0.80), track 1.66 m, wheelbase 3.60 m.
- Origin: ground centre, front -Z (grille/bumper at -Z; +Y up; Blender front +Y). Root node `Pickup_Root` at scale 1, rotation 0.
- **Required nodes/materials:** `wheel_FL` (-0.83, 0.40, -1.78), `wheel_FR` (0.83, 0.40, -1.78), `wheel_RL` (-0.83, 0.40, 1.82), `wheel_RR` (0.83, 0.40, 1.82) — origins at hub centres, geometry centred on the node, wheels Ø0.80 × 0.26 m (axis X). Materials: `mat_pickup_paint` (name contains `paint`), `Pickup_glass` (contains `glass`), `Pickup_taillight` (contains `taillight`), `ink`.
- **Rider seat fit (hard-coded in `web/game.js`):** driver hip point (-0.38, 0.78, -1.03); seat cushion top y 0.76 m at z -1.03, driver x -0.38 (left-hand drive). Do not move the seat to fit a crew cab; this sheet is the single cab.

## Parts (painted body `Pickup_Paint`, atlas `mat_pickup_paint`)

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris |
|---|---|---|---|---|---|
| LowerBody | box | 1.92 × 0.44 × 5.60 | 0, 0.62, 0 | #E8DCC4 | 12 |
| Hood | box | 1.84 × 0.12 × 1.40 | 0, 0.94, -2.12 | #E8DCC4 | 12 |
| Front_Fascia | box | 1.88 × 0.38 × 0.10 | 0, 0.78, -2.86 | #E8DCC4 | 12 |
| Grille | box | 0.98 × 0.22 × 0.06 | 0, 0.82, -2.92 | #3B3F3D | 12 |
| Bumper_F | box | 1.98 × 0.18 × 0.16 | 0, 0.48, -2.92 | #6B6F6A | 12 |
| Bumper_R | box | 1.98 × 0.16 × 0.14 | 0, 0.52, 2.92 | #6B6F6A | 12 |
| Headlight_L/R | box ×2 | 0.32 × 0.18 × 0.06 | ±0.70, 0.92, -2.91 | #D6C3A3 | 24 |
| Mirror_L/R | box ×2 | 0.12 × 0.10 × 0.06 | ±0.99, 1.48, -1.62 | #2E2E2C | 24 |
| Cab | box | 1.82 × 0.80 × 1.50 | 0, 1.40, -1.10 | #E8DCC4 | 12 |
| Cab_Roof | box | 1.74 × 0.10 × 1.42 | 0, 1.85, -1.10 | #E8DCC4 | 12 |
| Door_L/R | box ×2 | 0.04 × 0.66 × 1.10 | ±0.92, 1.33, -1.10 | #E8DCC4 (faded graphic paint) | 24 |
| Seat_Bench | box | 1.30 × 0.16 × 0.50 | -0.10, 0.70, -1.03 | #3B3F3D | 12 |
| Seat_Backrest | box | 1.30 × 0.46 × 0.10 | -0.10, 1.00, -0.74 | #3B3F3D | 12 |
| Bed_Floor | box | 1.80 × 0.10 × 2.84 | 0, 0.92, 1.28 | #8C7A64 | 12 |
| Bed_Side_L/R | box ×2 | 0.08 × 0.46 × 2.84 | ±0.90, 1.18, 1.28 | #E8DCC4 | 24 |
| Bed_Rail_L/R | box ×2 | 0.12 × 0.10 × 2.84 | ±0.90, 1.44, 1.28 | #8C7A64 | 24 |
| Tailgate | box | 1.80 × 0.44 × 0.08 | 0, 1.18, 2.72 | #E8DCC4 | 12 |
| Tailgate_Latch | box | 0.16 × 0.06 × 0.06 | 0, 1.24, 2.78 | #6B6F6A | 12 |
| Hood_Rust | paint only | — | hood front edge/chip | #A65A3A | 0 |
| Door_Graphic | paint only | — | doors, faded lettering strokes | #8C7A64 | 0 |
| **Pickup_glass** (separate mesh node) | | | | | |
| Glass_Windshield | box | 1.62 × 0.52 × 0.03 | 0, 1.44, -1.78, rot X -22° | #B9C2B8 | 12 |
| Glass_Rear | box | 1.50 × 0.40 × 0.03 | 0, 1.48, -0.36 | #B9C2B8 | 12 |
| Glass_Side_L/R | box ×2 | 0.03 × 0.40 × 0.80 | ±0.88, 1.46, -1.10 | #B9C2B8 | 24 |
| **Pickup_taillight** (separate mesh node) | | | | | |
| Taillight_L/R | box ×2 | 0.22 × 0.30 × 0.05 | ±0.82, 1.02, 2.86 | #8A3A32 | 24 |
| **wheel_FL / wheel_FR / wheel_RL / wheel_RR** (4 nodes, hub origins) | | | | | |
| Tyre | cylinder Ø0.80 × 0.26, axis X | 0.26 × 0.80 × 0.80 | 0, 0, 0 local | #2E2E2E | 24 each |
| Hub | cylinder Ø0.42 × 0.27 | 0.27 × 0.42 × 0.42 | 0, 0, 0 local | #B9C2B8 | 12 each |

**Budget:** atlas ≤ 1024 px. Paint tris ≤ 620 (ceiling 6,000; car class cap 12,000 total). Ink tris ≤ paint. Total ≤ 1,240. **Draws: 8** (paint body, glass, taillight, wheel_FL, wheel_FR, wheel_RL, wheel_RR, ink; ceiling 8). GLB < 1.5 MB. Plain GLB only.

## Ink (all parts)

- One shell `Pickup_ink`: duplicate of `Pickup_Paint` body + the four wheels at rest, joined into one mesh (glass and taillight stay separate, not hulled). Solidify 0.012 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Material `ink`: #2A1C14, roughness 0.95, metallic 0, specular 0.10, emission 0, alpha 1.
- Vertex colour `Col` (Byte Color, Face Corner): light (1.00, 1.00, 1.00) d ≥ 0.20; mid (0.80, 0.75, 0.68) -0.25 ≤ d < 0.20; dark (0.56, 0.46, 0.38) d < -0.25; d = dot(face normal, normalize(0.4, 0.5, 0.75)).
- Painted material `mat_pickup_paint`: one 1024 px sRGB atlas, roughness 0.95, metallic 0, specular 0.10, no other maps. Glass and taillight materials also matte, alpha 1.
- Hand rule: every part over 0.20 m is hulled (body, cab, bed, rails, wheels); glass/taillight excluded as above. Coverage ≤ 0.085 m. Overrides `STYLE_BLENDER.md` thickness table (0.014 m vehicles).

## Collision and use

- Player ride: no mesh collider; `rigs.pickup` uses the body rect 2.02 × 5.90 m and the four wheel hubs. Parked/traffic: game fits road-car length from the visible body; mesh must stay inside 2.02 × 5.90 m (no invisible larger box).
- Player use: drive (`pickup` type), enter from either side; front wheels steer around Y through the hub nodes, all wheels spin around X; glass turns transparent; taillight glows on braking; paint surface recolours as a parked car.

## Sheet traps

- Sheet length ≈ 5.08 m contradicts game contract 5.90 × 2.02 × 1.90 m; use the game numbers. The old concept brief was a crew cab; this sheet is a single cab with the driver hip at (-0.38, 0.78, -1.03).
- "ROGERSVILLE HARDWARE & FEED" door graphic and "ROGERSVILLE RQ" plate are paint only — paint faded lettering strokes, not readable text or geometry, and no real brand.
- "Mud/leaf litter and surface rust are decals, not geometry"; "2–4% roughness variation" — single matte material, no extra maps, all weathering in the atlas.
- Sheet "SCALE 1:1 • GRID = 0.5m" is sheet chrome; vehicles are not grid-snapped.
- Material swatches and "WEATHERING GUIDE" panels are sheet chrome, not mesh parts.

## Done when

- [ ] Bounds W 2.02, L 5.90, H 1.90; wheels Ø0.80 m at the four stated hub points; driver hip fit (-0.38, 0.78, -1.03); root `Pickup_Root`.
- [ ] Nodes `wheel_FL/FR/RL/RR`, meshes `Pickup_Paint`, `Pickup_glass`, `Pickup_taillight`, `Pickup_ink`; material names contain `paint`, `glass`, `taillight`; 8 draws max.
- [ ] Paint tris ≤ 620; ink ≤ paint; total ≤ 1,240; atlas ≤ 1024; GLB plain < 1.5 MB; `audit_model.py` `car` passes.
- [ ] `Pickup_ink` 0.012 m, flipped, rim off, material checks pass; coverage ≤ 0.085 m; no extra maps.
- [ ] Game reports `playerVehicle.pickup = new:pickup` with no missing-node warning; parked pickups recolour only paint; glass is see-through; tailgate closes the bed.
