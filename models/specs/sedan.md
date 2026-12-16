# sedan

- **Ref:** `vehicles_sheet.webp` 02 Sedan. **Id:** `sedan` (`MODEL_IDS.playerVehicles.car = 'sedan'`, `MODEL_IDS.parkedCars.sedan = 'sedan'`). **File:** `models/sedan/sedan.glb` (replaces the old GLB in the new-model slot).
- **One line:** Late-90s faded sage 4-door sedan: weathered paint, rusty arches, dirty glass, worn steel wheels.
- **Class:** vehicle
- **Ink thickness:** 0.014 m
- **Size (W × D × H):** 1.85 × 4.90 × 1.44 m
- **Bounds (x, y, z):** x -0.925..0.925, y 0.00..1.44, z -2.45..2.45 m
- **Collision box:** x -0.925..0.925, y 0.00..1.44, z -2.45..2.45 m
- **Waiver:** 4 materials / 8 draws: game code reads material names containing `glass` (transparent cabin for the rider) and `taillight` (brake glow), and animated wheel nodes `wheel_FL/FR/RL/RR`; paint is 3 meshes (`Sedan_Paint`, `Sedan_glass`, `Sedan_taillight`) + 4 wheel meshes + one merged ink mesh. Matches the README-documented `police-cruiser` 8-draw exception; needs the matching README/AUDIT entry (outside this PR's files).

## Size, grid, origin

- W × D × H: 1.85 × 4.90 × 1.44 m (header = part-table bounds = collision box = Done-when bounds).
- Origin: ground centre, front -Z (+Y up; Blender front +Y). Root node `Sedan_Root` at scale 1, rotation 0. No road grid footprint (vehicle).
- **Required nodes/materials:** `wheel_FL` (-0.80, 0.33, -1.35), `wheel_FR` (0.80, 0.33, -1.35), `wheel_RL` (-0.80, 0.33, 1.35), `wheel_RR` (0.80, 0.33, 1.35) — origins at hub centres, geometry centred on the node, wheel radius 0.33 m (Ø0.66). `Sedan_glass` carries material `mat_sedan_glass` (name contains `glass`); `Sedan_taillight` carries `mat_sedan_taillight` (name contains `taillight`). Table positions are model-space rest-pose metres.
- **Rider seat fit (hard-coded in `web/game.js`):** driver hip point (-0.35, 0.52, -0.35); seat cushion top y 0.50 m at z -0.35, x -0.35 (left-hand drive). No separate seat geometry is listed because it would sit inside the closed body shell; the cabin interior is painted dark on the beltline/floor pan.
- Track 1.60 m, wheelbase 2.70 m, wheels Ø0.66 m; lower body is 1.40 m wide so all four wheels sit outside the body side (no clipping) under 1.84 m wide fender flares/arch lips; mirrors set the 1.85 m width; bumpers set the 4.90 m length; roof top is 1.44 m.

## Parts (painted meshes `Sedan_Paint`, `Sedan_glass`, `Sedan_taillight`, `wheel_FL`, `wheel_FR`, `wheel_RL`, `wheel_RR`, one atlas `mat_sedan`, 1024 px; hull rule in Ink)

### Sedan_Paint

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| Floor_Pan | floor shell, chamfered | 1.4 × 0.1 × 4.4 | 0, 0.38, 0 | #8A9A84 | 60 | hull |
| Lower_Body | body shell, chamfered | 1.4 × 0.34 × 4.56 | 0, 0.56, 0 | #8A9A84 | 96 | hull |
| Sill_L | rocker sill | 0.12 × 0.14 × 2.2 | -0.74, 0.42, 0 | #6F7F6B | 48 | hull |
| Sill_R | rocker sill | 0.12 × 0.14 × 2.2 | 0.74, 0.42, 0 | #6F7F6B | 48 | hull |
| Hood | hood panel, bevelled | 1.36 × 0.08 × 1 | 0, 0.78, -1.72 | #8A9A84 | 60 | hull |
| Trunk | trunk lid, bevelled | 1.36 × 0.08 × 0.86 | 0, 0.78, 1.78 | #8A9A84 | 48 | hull |
| Beltline | beltline band, chamfered | 1.4 × 0.24 × 2.1 | 0, 0.85, 0.2 | #6F7F6B | 72 | hull |
| Roof | roof panel, chamfered | 1.3 × 0.08 × 1.5 | 0, 1.4, 0.2 | #6F7F6B | 72 | hull |
| Pillar_A_L | A pillar | 0.07 × 0.44 × 0.1 | -0.66, 1.18, -0.62 | #6F7F6B | 40 | hull |
| Pillar_A_R | A pillar | 0.07 × 0.44 × 0.1 | 0.66, 1.18, -0.62 | #6F7F6B | 40 | hull |
| Pillar_B_L | B pillar | 0.07 × 0.44 × 0.1 | -0.66, 1.18, 0.2 | #6F7F6B | 40 | hull |
| Pillar_B_R | B pillar | 0.07 × 0.44 × 0.1 | 0.66, 1.18, 0.2 | #6F7F6B | 40 | hull |
| Pillar_C_L | C pillar | 0.07 × 0.44 × 0.1 | -0.66, 1.18, 0.92 | #6F7F6B | 40 | hull |
| Pillar_C_R | C pillar | 0.07 × 0.44 × 0.1 | 0.66, 1.18, 0.92 | #6F7F6B | 40 | hull |
| Fender_FL | fender flare, arch | 0.26 × 0.1 × 0.76 | -0.79, 0.75, -1.35 | #8A9A84 | 56 | hull |
| Fender_FR | fender flare, arch | 0.26 × 0.1 × 0.76 | 0.79, 0.75, -1.35 | #8A9A84 | 56 | hull |
| Fender_RL | fender flare, arch | 0.26 × 0.1 × 0.76 | -0.79, 0.75, 1.35 | #8A9A84 | 56 | hull |
| Fender_RR | fender flare, arch | 0.26 × 0.1 × 0.76 | 0.79, 0.75, 1.35 | #8A9A84 | 56 | hull |
| Arch_Lip_FL | arch trim lip | 0.1 × 0.04 × 0.74 | -0.87, 0.68, -1.35 | #6F7F6B | 40 | hull |
| Arch_Lip_FR | arch trim lip | 0.1 × 0.04 × 0.74 | 0.87, 0.68, -1.35 | #6F7F6B | 40 | hull |
| Arch_Lip_RL | arch trim lip | 0.1 × 0.04 × 0.74 | -0.87, 0.68, 1.35 | #6F7F6B | 40 | hull |
| Arch_Lip_RR | arch trim lip | 0.1 × 0.04 × 0.74 | 0.87, 0.68, 1.35 | #6F7F6B | 40 | hull |
| Axle_Mount_FL | axle carrier | 0.1 × 0.12 × 0.12 | -0.75, 0.33, -1.35 | #3B3F3D | 44 | hull |
| Axle_Mount_FR | axle carrier | 0.1 × 0.12 × 0.12 | 0.75, 0.33, -1.35 | #3B3F3D | 44 | hull |
| Axle_Mount_RL | axle carrier | 0.1 × 0.12 × 0.12 | -0.75, 0.33, 1.35 | #3B3F3D | 44 | hull |
| Axle_Mount_RR | axle carrier | 0.1 × 0.12 × 0.12 | 0.75, 0.33, 1.35 | #3B3F3D | 44 | hull |
| Front_Fascia | front fascia | 1.5 × 0.34 × 0.1 | 0, 0.6, -2.31 | #8A9A84 | 56 | hull |
| Rear_Fascia | rear fascia | 1.5 × 0.3 × 0.1 | 0, 0.6, 2.31 | #8A9A84 | 52 | hull |
| Bumper_F | bumper, bevelled | 1.85 × 0.16 × 0.14 | 0, 0.36, -2.38 | #6B6F6A | 64 | hull |
| Bumper_R | bumper, bevelled | 1.85 × 0.16 × 0.14 | 0, 0.36, 2.38 | #6B6F6A | 64 | hull |
| Grille | grille, slat detail | 0.86 × 0.16 × 0.04 | 0, 0.64, -2.37 | #3B3F3D | 44 | hull |
| Headlight_L | headlight bezel | 0.28 × 0.14 × 0.04 | -0.6, 0.68, -2.37 | #D6C3A3 | 32 | hull |
| Headlight_R | headlight bezel | 0.28 × 0.14 × 0.04 | 0.6, 0.68, -2.37 | #D6C3A3 | 32 | hull |
| Mirror_L | mirror housing, bevelled | 0.08 × 0.08 × 0.06 | -0.885, 1, -0.62 | #2E2E2C | 36 | hull |
| Mirror_R | mirror housing, bevelled | 0.08 × 0.08 × 0.06 | 0.885, 1, -0.62 | #2E2E2C | 36 | hull |
| Mirror_Arm_L | mirror stalk | 0.2 × 0.04 × 0.04 | -0.78, 1, -0.62 | #2E2E2C | 32 | hull |
| Mirror_Arm_R | mirror stalk | 0.2 × 0.04 × 0.04 | 0.78, 1, -0.62 | #2E2E2C | 32 | hull |
| Door_L | door skin panel | 0.036 × 0.24 × 1.9 | -0.72, 0.85, 0.2 | #8A9A84 | 48 | hull |
| Door_R | door skin panel | 0.036 × 0.24 × 1.9 | 0.72, 0.85, 0.2 | #8A9A84 | 48 | hull |

### Sedan_glass

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| Glass_Windshield | glass pane, thick | 1.24 × 0.4 × 0.036 | 0, 1.18, -0.6 | #B9C2B8 | 60 | hull |
| Glass_Rear | glass pane, thick | 1.2 × 0.36 × 0.036 | 0, 1.17, 1 | #B9C2B8 | 56 | hull |
| Glass_Side_L | glass pane, thick | 0.036 × 0.36 × 1.4 | -0.66, 1.18, 0.2 | #B9C2B8 | 60 | hull |
| Glass_Side_R | glass pane, thick | 0.036 × 0.36 × 1.4 | 0.66, 1.18, 0.2 | #B9C2B8 | 60 | hull |

### Sedan_taillight

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| Taillight_L | taillight lens | 0.28 × 0.14 × 0.04 | -0.6, 0.68, 2.37 | #8A3A32 | 32 | hull |
| Taillight_R | taillight lens | 0.28 × 0.14 × 0.04 | 0.6, 0.68, 2.37 | #8A3A32 | 32 | hull |

### wheel_FL

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| Tyre_FL | tyre, 24-sided ring | 0.16 × 0.66 × 0.66 | -0.815, 0.33, -1.35 | #2E2E2E | 168 | hull |
| Hubcap_FL | steel hubcap, 12-sided | 0.07 × 0.34 × 0.34 | -0.89, 0.33, -1.35 | #B9C2B8 | 72 | hull |

### wheel_FR

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| Tyre_FR | tyre, 24-sided ring | 0.16 × 0.66 × 0.66 | 0.815, 0.33, -1.35 | #2E2E2E | 168 | hull |
| Hubcap_FR | steel hubcap, 12-sided | 0.07 × 0.34 × 0.34 | 0.89, 0.33, -1.35 | #B9C2B8 | 72 | hull |

### wheel_RL

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| Tyre_RL | tyre, 24-sided ring | 0.16 × 0.66 × 0.66 | -0.815, 0.33, 1.35 | #2E2E2E | 168 | hull |
| Hubcap_RL | steel hubcap, 12-sided | 0.07 × 0.34 × 0.34 | -0.89, 0.33, 1.35 | #B9C2B8 | 72 | hull |

### wheel_RR

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| Tyre_RR | tyre, 24-sided ring | 0.16 × 0.66 × 0.66 | 0.815, 0.33, 1.35 | #2E2E2E | 168 | hull |
| Hubcap_RR | steel hubcap, 12-sided | 0.07 × 0.34 × 0.34 | 0.89, 0.33, 1.35 | #B9C2B8 | 72 | hull |

## Ink (all hulled parts, class thickness 0.014 m)

- **Ink mesh:** `Sedan_ink`
- Solidify 0.014 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Class ink thickness from `models/STYLE_BLENDER.md` (vehicle = 0.014 m).
- **Hull manifest:** 53 hull, 0 detail parts (53 rows). Hull: Floor_Pan, Lower_Body, Sill_L, Sill_R, Hood, Trunk, Beltline, Roof, Pillar_A_L, Pillar_A_R, Pillar_B_L, Pillar_B_R, Pillar_C_L, Pillar_C_R, Fender_FL, Fender_FR, Fender_RL, Fender_RR, Arch_Lip_FL, Arch_Lip_FR, Arch_Lip_RL, Arch_Lip_RR, Axle_Mount_FL, Axle_Mount_FR, Axle_Mount_RL, Axle_Mount_RR, Front_Fascia, Rear_Fascia, Bumper_F, Bumper_R, Grille, Headlight_L, Headlight_R, Mirror_L, Mirror_R, Mirror_Arm_L, Mirror_Arm_R, Door_L, Door_R, Glass_Windshield, Glass_Rear, Glass_Side_L, Glass_Side_R, Taillight_L, Taillight_R, Tyre_FL, Hubcap_FL, Tyre_FR, Hubcap_FR, Tyre_RL, Hubcap_RL, Tyre_RR, Hubcap_RR. Detail: none.
- Hull rule: every `hull` row has min dimension ≥ 0.032 m (2 × 0.014 m ink + 0.004 m painted core). `detail` rows are only sub-threshold small parts (max dimension ≤ 0.20 m) left as painted detail on their carrier.
- Ink material `ink`: base #2A1C14, roughness 0.95, metallic 0, specular 0.10, emission 0, alpha 1. Vertex colour `Col` (Byte Color, Face Corner): light (1.00, 1.00, 1.00) for d ≥ 0.20, mid (0.80, 0.75, 0.68) for -0.25 ≤ d < 0.20, dark (0.56, 0.46, 0.38) for d < -0.25, d = dot(face normal, normalize(0.4, 0.5, 0.75)).
- Painted material `mat_sedan`: one 1024 px sRGB atlas, roughness 0.95, metallic 0, specular 0.10, no other maps.

## Collision and use

- Collision box: x -0.925..0.925, y 0.00..1.44, z -2.45..2.45 m — matches Bounds and part-table AABB.
- Game collision: no mesh-derived collider for player rides; the rig uses `rigs.car` box/capsule footprint (1.85 × 4.90 m, height 1.44 m) and a single ground contact. Nothing invisible beyond the bumpers.
- Player use: drivable 4-door sedan (`car` type), entered from the driver side; wheels spin via `wheel_FL/FR/RL/RR` around local X; the rear glass reads as dirty; brake state swaps `Sedan_taillight` to glow (game-side).

## Sheet traps

- Sheet length ≈ 4.62 m contradicts game contract 4.90 × 1.85 × 1.44 m; use the game numbers and keep the driver hip at (-0.35, 0.52, -0.35).
- Sheet says "4-door, late-90s, faded sage / cream"; the old concept brief had a roof rack, tarp and jugs. Do **not** add a roof rack/cargo: the sheet shows a clean roof and the 1.44 m height has no roof-rack room.
- "ROGERSVILLE RQ" license plate and all text are paint only; keep plates as blank/faded rectangles, no readable glyph geometry, no real brands.
- "2–4% roughness variation" and "mud/leaf/rust are decals, not geometry" — single matte material, no second roughness map, all mud/rust/paint chalk is atlas paint.
- Sheet "SCALE 1:1 • GRID = 0.5m" is sheet chrome; vehicles are not grid-snapped.
- Material swatches and "WEATHERING GUIDE" panels are sheet chrome, not mesh parts.
- Wheel arches: the body shell is 1.40 m wide (±0.70) and the wheels sit outside it at x ±0.73..0.895, held by axle carriers (±0.70..0.80); fender flares reach x ±0.92 above the wheels and arch lips touch the tyre tops — no wheel is buried in or flush with the body.
- No interior seats: seats inside the closed body shell would be hidden geometry and fail the hidden-part check; the game's hip-point fit only needs the glass/beltline volume.
- All glass panes and lenses are 0.036–0.04 m thick (above the 0.032 m vehicle hull minimum); hubcaps protrude to x ±0.925 past the tyres (not hidden inside the tyre AABB).
- Wheel arches: the body shell is 1.40 m wide (±0.70) and the wheels sit outside it at x ±0.73..0.895, held by axle carriers (±0.70..0.80); fender flares reach x ±0.92 above the wheels and arch lips touch the tyre tops — no wheel is buried in or flush with the body.
- No interior seats: seats inside the closed body shell would be hidden geometry and fail the hidden-part check; the game's hip-point fit only needs the glass/beltline volume.
- All glass panes and lenses are 0.036–0.04 m thick (above the 0.032 m vehicle hull minimum); hubcaps protrude to x ±0.925 past the tyres (not hidden inside the tyre AABB).
- Wheel arches: the body shell is 1.40 m wide (±0.70) and the wheels sit outside it at x ±0.73..0.895, held by axle carriers (±0.70..0.80); fender flares reach x ±0.92 above the wheels and arch lips touch the tyre tops — no wheel is buried in or flush with the body.
- No interior seats: seats inside the closed body shell would be hidden geometry and fail the hidden-part check; the game's hip-point fit only needs the glass/beltline volume.
- All glass panes and lenses are 0.036–0.04 m thick (above the 0.032 m vehicle hull minimum); hubcaps protrude to x ±0.925 past the tyres (not hidden inside the tyre AABB).
- Wheel arches: the body shell is 1.40 m wide (±0.70) and the wheels sit outside it at x ±0.73..0.895, held by axle carriers (±0.70..0.80); fender flares reach x ±0.92 above the wheels and arch lips touch the tyre tops — no wheel is buried in or flush with the body.
- No interior seats: seats inside the closed body shell would be hidden geometry and fail the hidden-part check; the game's hip-point fit only needs the glass/beltline volume.
- All glass panes and lenses are 0.036–0.04 m thick (above the 0.032 m vehicle hull minimum); hubcaps protrude to x ±0.925 past the tyres (not hidden inside the tyre AABB).
- Wheel arches: the body shell is 1.40 m wide (±0.70) and the wheels sit outside it at x ±0.73..0.895, held by axle carriers (±0.70..0.80); fender flares reach x ±0.92 above the wheels and arch lips touch the tyre tops — no wheel is buried in or flush with the body.
- No interior seats: seats inside the closed body shell would be hidden geometry and fail the hidden-part check; the game's hip-point fit only needs the glass/beltline volume.
- All glass panes and lenses are 0.036–0.04 m thick (above the 0.032 m vehicle hull minimum); hubcaps protrude to x ±0.925 past the tyres (not hidden inside the tyre AABB).
- Wheel arches: the body shell is 1.40 m wide (±0.70) and the wheels sit outside it at x ±0.73..0.895, held by axle carriers (±0.70..0.80); fender flares reach x ±0.92 above the wheels and arch lips touch the tyre tops — no wheel is buried in or flush with the body.
- No interior seats: seats inside the closed body shell would be hidden geometry and fail the hidden-part check; the game's hip-point fit only needs the glass/beltline volume.
- All glass panes and lenses are 0.036–0.04 m thick (above the 0.032 m vehicle hull minimum); hubcaps protrude to x ±0.925 past the tyres (not hidden inside the tyre AABB).
- Wheel arches: the body shell is 1.40 m wide (±0.70) and the wheels sit outside it at x ±0.73..0.895, held by axle carriers (±0.70..0.80); fender flares reach x ±0.92 above the wheels and arch lips touch the tyre tops — no wheel is buried in or flush with the body.
- No interior seats: seats inside the closed body shell would be hidden geometry and fail the hidden-part check; the game's hip-point fit only needs the glass/beltline volume.
- All glass panes and lenses are 0.036–0.04 m thick (above the 0.032 m vehicle hull minimum); hubcaps protrude to x ±0.925 past the tyres (not hidden inside the tyre AABB).

## Done when

- [ ] Bounds: x -0.925..0.925, y 0.00..1.44, z -2.45..2.45 m
- [ ] Collision box matches Bounds: x -0.925..0.925, y 0.00..1.44, z -2.45..2.45 m
- [ ] Budget: paint tris 3140 / cap 6000; ink tris 3140; total 6280 / cap 12000; draws 8 / max 8; materials 4 / max 4; atlas 1024 px; GLB < 1400 KB
- [ ] Hull manifest: 53 hull, 0 detail parts (see Ink)
- [ ] Nodes `wheel_FL`, `wheel_FR`, `wheel_RL`, `wheel_RR` exist at the stated origins, wheels Ø0.66 m; material names contain `glass` and `taillight`; front -Z.
- [ ] GLB plain, embedded texture, no Draco/meshopt; `models/_lib/audit_model.py` `car` passes (waiver in header for the game-named materials and animated wheels).
