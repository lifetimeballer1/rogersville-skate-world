# sedan

- **Ref:** `vehicles_sheet.webp` 02 Sedan. **Id:** `sedan` (`MODEL_IDS.playerVehicles.car = 'sedan'`, `MODEL_IDS.parkedCars.sedan = 'sedan'`). **File:** `models/sedan/sedan.glb` (replaces the old GLB in the new-model slot).
- **One line:** Late-90s faded sage 4-door sedan: weathered paint, rusty arches, dirty glass, worn steel wheels.

## Size, grid, origin

- W × D × H: 1.85 × 4.90 × 1.44 m (sheet says ≈ 4.62 m long; game contract is 4.90 × 1.85 × 1.44). Wheel radius 0.33 m (Ø0.66), track 1.60 m, wheelbase 2.70 m.
- Origin: ground centre, front -Z (headlights/grille at -Z; +Y up; Blender front +Y). Root node `Sedan_Root` at scale 1, rotation 0.
- **Required nodes/materials:** `wheel_FL` (-0.80, 0.33, -1.35), `wheel_FR` (0.80, 0.33, -1.35), `wheel_RL` (-0.80, 0.33, 1.35), `wheel_RR` (0.80, 0.33, 1.35) — origins at hub centres, geometry centred on the node, wheels Ø0.66 × 0.20 m (axis X). Materials: `mat_sedan_paint` (name contains `paint` so parked cars recolour it), `Sedan_glass` (name contains `glass`; game makes it see-through for the rider), `Sedan_taillight` (name contains `taillight`; game lights it on braking), `ink`.
- **Rider seat fit (hard-coded in `web/game.js`):** driver hip point (-0.35, 0.52, -0.35); seat cushion top y 0.50 m at z -0.35, x -0.35 (left-hand drive).

## Parts (painted body `Sedan_Paint`, atlas `mat_sedan_paint`)

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris |
|---|---|---|---|---|---|
| LowerBody | box | 1.80 × 0.42 × 4.60 | 0, 0.56, 0 | #8A9A84 | 12 |
| Hood | box | 1.72 × 0.10 × 1.10 | 0, 0.84, -1.72 | #8A9A84 | 12 |
| Trunk | box | 1.72 × 0.10 × 0.85 | 0, 0.84, 1.88 | #8A9A84 | 12 |
| Beltline | box | 1.72 × 0.26 × 2.30 | 0, 0.92, 0.20 | #6F7F6B | 12 |
| Roof | box | 1.52 × 0.08 × 1.70 | 0, 1.40, 0.20 | #6F7F6B | 12 |
| Pillar_A_L/R | box ×2 | 0.08 × 0.44 × 0.10 | ±0.76, 1.17, -0.52, rot X -32° | #6F7F6B | 24 |
| Pillar_B_L/R | box ×2 | 0.08 × 0.44 × 0.10 | ±0.76, 1.17, 0.20 | #6F7F6B | 24 |
| Pillar_C_L/R | box ×2 | 0.08 × 0.44 × 0.10 | ±0.76, 1.17, 0.92, rot X 32° | #6F7F6B | 24 |
| Bumper_F | box | 1.82 × 0.16 × 0.14 | 0, 0.36, -2.40 | #6B6F6A | 12 |
| Bumper_R | box | 1.82 × 0.16 × 0.14 | 0, 0.36, 2.40 | #6B6F6A | 12 |
| Grille | box | 0.86 × 0.16 × 0.06 | 0, 0.66, -2.32 | #3B3F3D | 12 |
| Headlight_L/R | box ×2 | 0.28 × 0.14 × 0.06 | ±0.62, 0.70, -2.31 | #D6C3A3 | 24 |
| Mirror_L/R | box ×2 | 0.10 × 0.08 × 0.06 | ±0.90, 0.98, -0.75 | #2E2E2C | 24 |
| Door_Seam | paint only | — | both sides | #56606A | 0 |
| Arch_Rust | paint only | — | wheel arches/sills | #A65A3A | 0 |
| Seat_Front_Bench | box | 1.50 × 0.16 × 0.48 | -0.05, 0.42, -0.35 | #3B3F3D | 12 |
| Seat_Backrest | box | 1.50 × 0.44 × 0.10 | -0.05, 0.68, -0.10 | #3B3F3D | 12 |
| Seat_Rear | box | 1.40 × 0.44 × 0.50 | 0, 0.64, 0.85 | #3B3F3D | 12 |
| **Sedan_glass** (separate mesh node) | | | | | |
| Glass_Windshield | box | 1.48 × 0.44 × 0.03 | 0, 1.16, -0.55, rot X -35° | #B9C2B8 | 12 |
| Glass_Rear | box | 1.44 × 0.40 × 0.03 | 0, 1.16, 0.98, rot X 32° | #B9C2B8 | 12 |
| Glass_Side_L/R | box ×2 | 0.03 × 0.34 × 1.80 | ±0.78, 1.15, 0.20 | #B9C2B8 | 24 |
| **Sedan_taillight** (separate mesh node) | | | | | |
| Taillight_L/R | box ×2 | 0.30 × 0.14 × 0.05 | ±0.62, 0.74, 2.33 | #8A3A32 | 24 |
| **wheel_FL / wheel_FR / wheel_RL / wheel_RR** (4 nodes, hub origins) | | | | | |
| Tyre | cylinder Ø0.66 × 0.20, axis X | 0.20 × 0.66 × 0.66 | 0, 0, 0 local | #2E2E2E | 24 each |
| Hubcap | cylinder Ø0.36 × 0.21 | 0.21 × 0.36 × 0.36 | 0, 0, 0 local | #B9C2B8 | 12 each |

**Budget:** atlas ≤ 1024 px. Paint tris ≤ 700 (ceiling 6,000; car class target 4,000–9,000, cap 12,000 total). Ink tris ≤ paint. Total ≤ 1,400. **Draws: 8** (paint body, glass, taillight, wheel_FL, wheel_FR, wheel_RL, wheel_RR, ink; ceiling 8). GLB < 1.5 MB. Plain GLB only.

## Ink (all parts)

- One shell `Sedan_ink`: duplicate of `Sedan_Paint` body + the four wheels at rest, joined into one mesh (glass and taillight stay separate, not hulled). Solidify 0.012 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Material `ink`: #2A1C14, roughness 0.95, metallic 0, specular 0.10, emission 0, alpha 1.
- Vertex colour `Col` (Byte Color, Face Corner): light (1.00, 1.00, 1.00) d ≥ 0.20; mid (0.80, 0.75, 0.68) -0.25 ≤ d < 0.20; dark (0.56, 0.46, 0.38) d < -0.25; d = dot(face normal, normalize(0.4, 0.5, 0.75)).
- Painted material `mat_sedan_paint`: one 1024 px sRGB atlas, roughness 0.95, metallic 0, specular 0.10, no other maps. Glass and taillight materials also roughness 0.95, metallic 0, specular 0.10, no textures, alpha 1.
- Hand rule: every part over 0.20 m is hulled (body panels, pillars, bumpers, wheels); taillights/glass excluded by design as above. Coverage ≤ 0.085 m. Overrides `STYLE_BLENDER.md` thickness table (0.014 m vehicles).

## Collision and use

- Player ride: no mesh collider; `rigs.car` uses the car body rect 1.85 × 4.90 m and wheel contact points at the four hubs. Parked/traffic cars: game fits them to road-car lengths; the visible body must fill the 1.85 × 4.90 m rect (no invisible larger box).
- Player use: drive (`car` type), enter from either side; front wheels steer around Y through the hub nodes, all wheels spin around X; glass turns transparent for the seated rider; taillight glows when braking. Also parked prop: `mat_sedan_paint` is recoloured by the parked-car system.

## Sheet traps

- Sheet length ≈ 4.62 m contradicts game contract 4.90 × 1.85 × 1.44 m; use the game numbers and keep the driver hip at (-0.35, 0.52, -0.35).
- Sheet says "4-door, late-90s, faded sage / cream"; the old concept brief had a roof rack, tarp and jugs. Do **not** add a roof rack/cargo: the sheet shows a clean roof and the 1.44 m height has no roof-rack room.
- "ROGERSVILLE RQ" license plate and all text are paint only; keep plates as blank/faded rectangles, no readable glyph geometry, no real brands.
- "2–4% roughness variation" and "mud/leaf/rust are decals, not geometry" — single matte material, no second roughness map, all mud/rust/paint chalk is atlas paint.
- Sheet "SCALE 1:1 • GRID = 0.5m" is sheet chrome; vehicles are not grid-snapped.
- Material swatches and "WEATHERING GUIDE" panels are sheet chrome, not mesh parts.

## Done when

- [ ] Bounds W 1.85, L 4.90, H 1.44; wheels Ø0.66 m at the four stated hub points; driver hip fit (-0.35, 0.52, -0.35); root `Sedan_Root`.
- [ ] Nodes `wheel_FL/FR/RL/RR`, meshes `Sedan_Paint`, `Sedan_glass`, `Sedan_taillight`, `Sedan_ink`; material names contain `paint`, `glass`, `taillight`; 8 draws max.
- [ ] Paint tris ≤ 700; ink ≤ paint; total ≤ 1,400; atlas ≤ 1024; GLB plain < 1.5 MB; `audit_model.py` `car` passes.
- [ ] `Sedan_ink` 0.012 m, flipped, rim off, material checks pass; coverage ≤ 0.085 m; no extra maps.
- [ ] Game reports `playerVehicle.car = new:sedan` with no missing-node warning; parked cars recolour only the paint surface; glass is see-through in play.
