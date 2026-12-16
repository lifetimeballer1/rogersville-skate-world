# pickup

- **Ref:** `vehicles_sheet.webp` 03 Pickup Truck. **Id:** `pickup` (`MODEL_IDS.playerVehicles.pickup = 'pickup'`, `MODEL_IDS.parkedCars.truck = 'pickup'`). **File:** `models/pickup/pickup.glb` (replaces the old GLB in the new-model slot).
- **One line:** Single-cab, long-bed work pickup in faded cream: rusty hood chip, wood bed rails, faded door graphic, worn steel wheels.
- **Class:** vehicle
- **Ink thickness:** 0.014 m
- **Size (W × D × H):** 2.02 × 5.90 × 1.90 m
- **Bounds (x, y, z):** x -1.01..1.01, y 0.00..1.90, z -2.95..2.95 m
- **Collision box:** x -1.01..1.01, y 0.00..1.90, z -2.95..2.95 m
- **Waiver:** 4 materials / 8 draws: game code reads material names containing `glass` (transparent cabin for the rider) and `taillight` (brake glow), and animated wheel nodes `wheel_FL/FR/RL/RR`; paint is 3 meshes (`Pickup_Paint`, `Pickup_glass`, `Pickup_taillight`) + 4 wheel meshes + one merged ink mesh. Matches the README-documented `police-cruiser` 8-draw exception; needs the matching README/AUDIT entry (outside this PR's files).

## Size, grid, origin

- W × D × H: 2.02 × 5.90 × 1.90 m (header = part-table bounds = collision box = Done-when bounds).
- Origin: ground centre, front -Z (+Y up; Blender front +Y). Root node `Pickup_Root` at scale 1, rotation 0. No road grid footprint (vehicle).
- **Required nodes/materials:** `wheel_FL` (-0.83, 0.40, -1.78), `wheel_FR` (0.83, 0.40, -1.78), `wheel_RL` (-0.83, 0.40, 1.82), `wheel_RR` (0.83, 0.40, 1.82) — origins at hub centres, geometry centred on the node, wheel radius 0.40 m (Ø0.80), track 1.66 m, wheelbase 3.60 m. `Pickup_glass` carries material `mat_pickup_glass` (name contains `glass`); `Pickup_taillight` carries `mat_pickup_taillight` (name contains `taillight`). Table positions are model-space rest-pose metres.
- **Rider seat fit (hard-coded in `web/game.js`):** driver hip point (-0.38, 0.78, -1.03); seat cushion top y 0.76 m at z -1.03, driver x -0.38 (left-hand drive). No separate seat geometry is listed because it would sit inside the closed body shell; the cabin interior is painted dark on the floor pan/cab back.
- Single-cab long-bed work pickup (not the old crew cab): lower body 1.50 m wide so all four wheels sit outside the body side under 2.02 m wide fender flares; mirrors set the 2.02 m width; bumpers set the 5.90 m length; cab roof top is 1.90 m.

## Parts (painted meshes `Pickup_Paint`, `Pickup_glass`, `Pickup_taillight`, `wheel_FL`, `wheel_FR`, `wheel_RL`, `wheel_RR`, one atlas `mat_pickup`, 1024 px; hull rule in Ink)

### Pickup_Paint

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| Lower_Body | body shell, chamfered | 1.5 × 0.44 × 5.4 | 0, 0.66, 0 | #E8DCC4 | 96 | hull |
| Bed_Floor | bed floor, bevelled | 1.44 × 0.1 × 2.84 | 0, 0.88, 1.28 | #8C7A64 | 60 | hull |
| Bed_Side_L | bed side, chamfered | 0.08 × 0.46 × 2.84 | -0.68, 1.14, 1.28 | #E8DCC4 | 56 | hull |
| Bed_Side_R | bed side, chamfered | 0.08 × 0.46 × 2.84 | 0.68, 1.14, 1.28 | #E8DCC4 | 56 | hull |
| Bed_Rail_L | timber bed rail | 0.12 × 0.1 × 2.84 | -0.68, 1.42, 1.28 | #8C7A64 | 48 | hull |
| Bed_Rail_R | timber bed rail | 0.12 × 0.1 × 2.84 | 0.68, 1.42, 1.28 | #8C7A64 | 48 | hull |
| Tailgate | tailgate, bevelled | 1.36 × 0.44 × 0.08 | 0, 1.14, 2.7 | #E8DCC4 | 56 | hull |
| Tailgate_Latch | tailgate latch | 0.16 × 0.06 × 0.06 | 0, 1.28, 2.75 | #6B6F6A | 24 | hull |
| Front_Clip | front clip, chamfered | 1.5 × 0.36 × 1.1 | 0, 0.7, -2.15 | #E8DCC4 | 72 | hull |
| Hood | hood panel, bevelled | 1.44 × 0.08 × 1.1 | 0, 0.92, -2.15 | #E8DCC4 | 60 | hull |
| Front_Fascia | front fascia | 1.62 × 0.44 × 0.12 | 0, 0.7, -2.72 | #E8DCC4 | 56 | hull |
| Grille | grille, slat detail | 0.94 × 0.24 × 0.04 | 0, 0.74, -2.78 | #3B3F3D | 40 | hull |
| Bumper_F | bumper, bevelled | 1.94 × 0.18 × 0.16 | 0, 0.46, -2.87 | #6B6F6A | 64 | hull |
| Bumper_R | bumper, bevelled | 1.94 × 0.18 × 0.16 | 0, 0.5, 2.87 | #6B6F6A | 64 | hull |
| Rear_Valance | rear valance panel | 1.44 × 0.24 × 0.14 | 0, 0.62, 2.78 | #8C7A64 | 40 | hull |
| Headlight_L | headlight bezel | 0.3 × 0.18 × 0.04 | -0.6, 0.86, -2.78 | #D6C3A3 | 32 | hull |
| Headlight_R | headlight bezel | 0.3 × 0.18 × 0.04 | 0.6, 0.86, -2.78 | #D6C3A3 | 32 | hull |
| Cab_Roof | cab roof, chamfered | 1.66 × 0.1 × 1.44 | 0, 1.85, -1.08 | #E8DCC4 | 72 | hull |
| Cab_Back | cab back panel | 1.66 × 0.92 × 0.08 | 0, 1.34, -0.4 | #E8DCC4 | 60 | hull |
| Cab_Side_L | cab side panel | 0.08 × 0.92 × 1.44 | -0.79, 1.34, -1.08 | #E8DCC4 | 64 | hull |
| Cab_Side_R | cab side panel | 0.08 × 0.92 × 1.44 | 0.79, 1.34, -1.08 | #E8DCC4 | 64 | hull |
| Pillar_A_L | A pillar | 0.08 × 0.92 × 0.1 | -0.79, 1.34, -1.74 | #E8DCC4 | 40 | hull |
| Pillar_A_R | A pillar | 0.08 × 0.92 × 0.1 | 0.79, 1.34, -1.74 | #E8DCC4 | 40 | hull |
| Mirror_L | mirror housing, bevelled | 0.1 × 0.1 × 0.06 | -0.96, 1.48, -1.62 | #2E2E2C | 36 | hull |
| Mirror_R | mirror housing, bevelled | 0.1 × 0.1 × 0.06 | 0.96, 1.48, -1.62 | #2E2E2C | 36 | hull |
| Mirror_Arm_L | mirror stalk | 0.16 × 0.04 × 0.04 | -0.86, 1.48, -1.62 | #2E2E2C | 32 | hull |
| Mirror_Arm_R | mirror stalk | 0.16 × 0.04 × 0.04 | 0.86, 1.48, -1.62 | #2E2E2C | 32 | hull |
| Fender_FL | fender flare, arch | 0.32 × 0.12 × 0.86 | -0.85, 0.86, -1.78 | #E8DCC4 | 56 | hull |
| Fender_FR | fender flare, arch | 0.32 × 0.12 × 0.86 | 0.85, 0.86, -1.78 | #E8DCC4 | 56 | hull |
| Fender_RL | fender flare, arch | 0.32 × 0.12 × 0.86 | -0.85, 0.86, 1.82 | #E8DCC4 | 56 | hull |
| Fender_RR | fender flare, arch | 0.32 × 0.12 × 0.86 | 0.85, 0.86, 1.82 | #E8DCC4 | 56 | hull |
| Arch_Lip_FL | arch trim lip | 0.1 × 0.04 × 0.84 | -0.96, 0.8, -1.78 | #8C7A64 | 40 | hull |
| Arch_Lip_FR | arch trim lip | 0.1 × 0.04 × 0.84 | 0.96, 0.8, -1.78 | #8C7A64 | 40 | hull |
| Arch_Lip_RL | arch trim lip | 0.1 × 0.04 × 0.84 | -0.96, 0.8, 1.82 | #8C7A64 | 40 | hull |
| Arch_Lip_RR | arch trim lip | 0.1 × 0.04 × 0.84 | 0.96, 0.8, 1.82 | #8C7A64 | 40 | hull |
| Axle_Mount_FL | axle carrier | 0.1 × 0.14 × 0.14 | -0.7, 0.4, -1.78 | #3B3F3D | 44 | hull |
| Axle_Mount_FR | axle carrier | 0.1 × 0.14 × 0.14 | 0.7, 0.4, -1.78 | #3B3F3D | 44 | hull |
| Axle_Mount_RL | axle carrier | 0.1 × 0.14 × 0.14 | -0.7, 0.4, 1.82 | #3B3F3D | 44 | hull |
| Axle_Mount_RR | axle carrier | 0.1 × 0.14 × 0.14 | 0.7, 0.4, 1.82 | #3B3F3D | 44 | hull |

### Pickup_glass

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| Glass_Windshield | glass pane, thick | 1.5 × 0.56 × 0.04 | 0, 1.48, -1.7 | #B9C2B8 | 60 | hull |
| Glass_Rear | glass pane, thick | 1.4 × 0.4 × 0.04 | 0, 1.52, -0.42 | #B9C2B8 | 56 | hull |
| Glass_Side_L | glass pane, thick | 0.04 × 0.4 × 0.9 | -0.835, 1.48, -1.08 | #B9C2B8 | 56 | hull |
| Glass_Side_R | glass pane, thick | 0.04 × 0.4 × 0.9 | 0.835, 1.48, -1.08 | #B9C2B8 | 56 | hull |

### Pickup_taillight

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| Taillight_L | taillight lens | 0.24 × 0.3 × 0.04 | -0.62, 1.08, 2.76 | #8A3A32 | 32 | hull |
| Taillight_R | taillight lens | 0.24 × 0.3 × 0.04 | 0.62, 1.08, 2.76 | #8A3A32 | 32 | hull |

### wheel_FL

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| Tyre_FL | tyre, 24-sided ring | 0.24 × 0.8 × 0.8 | -0.85, 0.4, -1.78 | #2E2E2E | 168 | hull |
| Hubcap_FL | steel hubcap, 12-sided | 0.08 × 0.42 × 0.42 | -0.96, 0.4, -1.78 | #B9C2B8 | 72 | hull |

### wheel_FR

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| Tyre_FR | tyre, 24-sided ring | 0.24 × 0.8 × 0.8 | 0.85, 0.4, -1.78 | #2E2E2E | 168 | hull |
| Hubcap_FR | steel hubcap, 12-sided | 0.08 × 0.42 × 0.42 | 0.96, 0.4, -1.78 | #B9C2B8 | 72 | hull |

### wheel_RL

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| Tyre_RL | tyre, 24-sided ring | 0.24 × 0.8 × 0.8 | -0.85, 0.4, 1.82 | #2E2E2E | 168 | hull |
| Hubcap_RL | steel hubcap, 12-sided | 0.08 × 0.42 × 0.42 | -0.96, 0.4, 1.82 | #B9C2B8 | 72 | hull |

### wheel_RR

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| Tyre_RR | tyre, 24-sided ring | 0.24 × 0.8 × 0.8 | 0.85, 0.4, 1.82 | #2E2E2E | 168 | hull |
| Hubcap_RR | steel hubcap, 12-sided | 0.08 × 0.42 × 0.42 | 0.96, 0.4, 1.82 | #B9C2B8 | 72 | hull |

## Ink (all hulled parts, class thickness 0.014 m)

- **Ink mesh:** `Pickup_ink`
- Solidify 0.014 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Class ink thickness from `models/STYLE_BLENDER.md` (vehicle = 0.014 m).
- **Hull manifest:** 53 hull, 0 detail parts (53 rows). Hull: Lower_Body, Bed_Floor, Bed_Side_L, Bed_Side_R, Bed_Rail_L, Bed_Rail_R, Tailgate, Tailgate_Latch, Front_Clip, Hood, Front_Fascia, Grille, Bumper_F, Bumper_R, Rear_Valance, Headlight_L, Headlight_R, Cab_Roof, Cab_Back, Cab_Side_L, Cab_Side_R, Pillar_A_L, Pillar_A_R, Mirror_L, Mirror_R, Mirror_Arm_L, Mirror_Arm_R, Fender_FL, Fender_FR, Fender_RL, Fender_RR, Arch_Lip_FL, Arch_Lip_FR, Arch_Lip_RL, Arch_Lip_RR, Axle_Mount_FL, Axle_Mount_FR, Axle_Mount_RL, Axle_Mount_RR, Glass_Windshield, Glass_Rear, Glass_Side_L, Glass_Side_R, Taillight_L, Taillight_R, Tyre_FL, Hubcap_FL, Tyre_FR, Hubcap_FR, Tyre_RL, Hubcap_RL, Tyre_RR, Hubcap_RR. Detail: none.
- Hull rule: every `hull` row has min dimension ≥ 0.032 m (2 × 0.014 m ink + 0.004 m painted core). `detail` rows are only sub-threshold small parts (max dimension ≤ 0.20 m) left as painted detail on their carrier.
- Ink material `ink`: base #2A1C14, roughness 0.95, metallic 0, specular 0.10, emission 0, alpha 1. Vertex colour `Col` (Byte Color, Face Corner): light (1.00, 1.00, 1.00) for d ≥ 0.20, mid (0.80, 0.75, 0.68) for -0.25 ≤ d < 0.20, dark (0.56, 0.46, 0.38) for d < -0.25, d = dot(face normal, normalize(0.4, 0.5, 0.75)).
- Painted material `mat_pickup`: one 1024 px sRGB atlas, roughness 0.95, metallic 0, specular 0.10, no other maps.

## Collision and use

- Collision box: x -1.01..1.01, y 0.00..1.90, z -2.95..2.95 m — matches Bounds and part-table AABB.
- Game collision: no mesh-derived collider for player rides; the rig uses `rigs.truck` box/capsule footprint (2.02 × 5.90 m, height 1.90 m) and a single ground contact. Nothing invisible beyond the bumpers.
- Player use: drivable work pickup (`pickup` type) and parked cars (`parkedCars.truck`); wheels spin via `wheel_FL/FR/RL/RR` around local X; brake state swaps `Pickup_taillight` to glow (game-side).

## Sheet traps

- Sheet length ≈ 5.08 m contradicts game contract 5.90 × 2.02 × 1.90 m; use the game numbers. The old concept brief was a crew cab; this sheet is a single cab with the driver hip at (-0.38, 0.78, -1.03).
- "ROGERSVILLE HARDWARE & FEED" door graphic and "ROGERSVILLE RQ" plate are paint only — paint faded lettering strokes, not readable text or geometry, and no real brand.
- "Mud/leaf litter and surface rust are decals, not geometry"; "2–4% roughness variation" — single matte material, no extra maps, all weathering in the atlas.
- Sheet "SCALE 1:1 • GRID = 0.5m" is sheet chrome; vehicles are not grid-snapped.
- Material swatches and "WEATHERING GUIDE" panels are sheet chrome, not mesh parts.
- Wheel arches: the body shell is 1.50 m wide (±0.75) and the wheels sit outside it at x ±0.73..0.97, held by axle carriers; fender flares reach x ±1.01 above the wheels and arch lips touch the tyre tops — no wheel is buried in or flush with the body.
- No interior seats: seats inside the closed body shell would be hidden geometry and fail the hidden-part check; the game's hip-point fit only needs the glass/cab volume.
- All glass panes and lenses are 0.04 m thick (above the 0.032 m vehicle hull minimum); hubcaps protrude to x ±1.00 past the tyres (not hidden inside the tyre AABB).
- Wheel arches: the body shell is 1.50 m wide (±0.75) and the wheels sit outside it at x ±0.73..0.97, held by axle carriers; fender flares reach x ±1.01 above the wheels and arch lips touch the tyre tops — no wheel is buried in or flush with the body.
- No interior seats: seats inside the closed body shell would be hidden geometry and fail the hidden-part check; the game's hip-point fit only needs the glass/cab volume.
- All glass panes and lenses are 0.04 m thick (above the 0.032 m vehicle hull minimum); hubcaps protrude to x ±1.00 past the tyres (not hidden inside the tyre AABB).
- Wheel arches: the body shell is 1.50 m wide (±0.75) and the wheels sit outside it at x ±0.73..0.97, held by axle carriers; fender flares reach x ±1.01 above the wheels and arch lips touch the tyre tops — no wheel is buried in or flush with the body.
- No interior seats: seats inside the closed body shell would be hidden geometry and fail the hidden-part check; the game's hip-point fit only needs the glass/cab volume.
- All glass panes and lenses are 0.04 m thick (above the 0.032 m vehicle hull minimum); hubcaps protrude to x ±1.00 past the tyres (not hidden inside the tyre AABB).
- Wheel arches: the body shell is 1.50 m wide (±0.75) and the wheels sit outside it at x ±0.73..0.97, held by axle carriers; fender flares reach x ±1.01 above the wheels and arch lips touch the tyre tops — no wheel is buried in or flush with the body.
- No interior seats: seats inside the closed body shell would be hidden geometry and fail the hidden-part check; the game's hip-point fit only needs the glass/cab volume.
- All glass panes and lenses are 0.04 m thick (above the 0.032 m vehicle hull minimum); hubcaps protrude to x ±1.00 past the tyres (not hidden inside the tyre AABB).
- Wheel arches: the body shell is 1.50 m wide (±0.75) and the wheels sit outside it at x ±0.73..0.97, held by axle carriers; fender flares reach x ±1.01 above the wheels and arch lips touch the tyre tops — no wheel is buried in or flush with the body.
- No interior seats: seats inside the closed body shell would be hidden geometry and fail the hidden-part check; the game's hip-point fit only needs the glass/cab volume.
- All glass panes and lenses are 0.04 m thick (above the 0.032 m vehicle hull minimum); hubcaps protrude to x ±1.00 past the tyres (not hidden inside the tyre AABB).
- Wheel arches: the body shell is 1.50 m wide (±0.75) and the wheels sit outside it at x ±0.73..0.97, held by axle carriers; fender flares reach x ±1.01 above the wheels and arch lips touch the tyre tops — no wheel is buried in or flush with the body.
- No interior seats: seats inside the closed body shell would be hidden geometry and fail the hidden-part check; the game's hip-point fit only needs the glass/cab volume.
- All glass panes and lenses are 0.04 m thick (above the 0.032 m vehicle hull minimum); hubcaps protrude to x ±1.00 past the tyres (not hidden inside the tyre AABB).
- Wheel arches: the body shell is 1.50 m wide (±0.75) and the wheels sit outside it at x ±0.73..0.97, held by axle carriers; fender flares reach x ±1.01 above the wheels and arch lips touch the tyre tops — no wheel is buried in or flush with the body.
- No interior seats: seats inside the closed body shell would be hidden geometry and fail the hidden-part check; the game's hip-point fit only needs the glass/cab volume.
- All glass panes and lenses are 0.04 m thick (above the 0.032 m vehicle hull minimum); hubcaps protrude to x ±1.00 past the tyres (not hidden inside the tyre AABB).

## Done when

- [ ] Bounds: x -1.01..1.01, y 0.00..1.90, z -2.95..2.95 m
- [ ] Collision box matches Bounds: x -1.01..1.01, y 0.00..1.90, z -2.95..2.95 m
- [ ] Budget: paint tris 3192 / cap 6000; ink tris 3192; total 6384 / cap 12000; draws 8 / max 8; materials 4 / max 4; atlas 1024 px; GLB < 1400 KB
- [ ] Hull manifest: 53 hull, 0 detail parts (see Ink)
- [ ] Nodes `wheel_FL`, `wheel_FR`, `wheel_RL`, `wheel_RR` exist at the stated origins, wheels Ø0.80 m; material names contain `glass` and `taillight`; front -Z.
- [ ] GLB plain, embedded texture, no Draco/meshopt; `models/_lib/audit_model.py` `car` passes (waiver in header for the game-named materials and animated wheels).
