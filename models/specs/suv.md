# suv

- **Ref:** Drive Refs `roger-suv-ref-sheet.jpg` (parent folder `1pbUri2_u2Q5wxWEZjxGklvCPQb1ky965`), five views: front, side-L, rear, rear 3/4, front 3/4; built model checked against all five views. **Id:** `suv` (`MODEL_IDS.playerVehicles.suv = 'suv'`; parked/traffic `suv` slot, old `luxury` slot also uses `suv`). **File:** `models/suv/suv.glb` (replaces the old 12-material build).
- **One line:** Faded sage-green boxy 4-door SUV to the sheet: long square cabin, flat roof with full-length dark roof rack carrying 2 tan cargo bags + 2 blue jerry cans, 23.1° raked windshield, dark bull bar, horizontal-slat grille, round-square headlights, small bumper-corner signals, 2 doors/side with shut lines, 3 side windows/side, black handles, dull-steel 5-spoke wheels, black rectangular arch trim, dark side steps, dark window frames, mirrors, flat tailgate with mounted 5-spoke spare tyre and tailgate handle, tall corner tail lights below the rear window, blank plates, rust/primer chips at arch lips and sill, no lettering.
- **Class:** car
- **Ink thickness:** 0.014 m
- **Size (W × D × H):** 2.05 × 5.20 × 1.90 m
- **Bounds (x, y, z):** x -1.025..1.025, y 0.00..1.90, z -2.60..2.60 m
- **Collision box:** x -1.025..1.025, y 0.00..1.90, z -2.60..2.60 m
- **Waiver:** Vehicle game-hook waiver (`models/STYLE_BLENDER.md`, 2026-12-19): 4 materials (`ink`, `mat_suv`, `mat_suv_glass`, `mat_suv_taillight`) and 8 draws (`Suv_ink` 1, `Suv_Paint` 1, `Suv_Glass` 1, `Suv_TailLight` 1, `wheel_FL/FR/RL/RR` 4 meshes). Non-hook vehicles stay 2 materials / 3 draws; this waiver is limited to drivable cars/taxis/cruisers/SUVs/pickups that the game animates and lights.

## Ref comparison (Drive Refs, checked before building)

Drive file `roger-suv-ref-sheet.jpg` shows the SUV in five views: front, side-L, rear, rear 3/4 and front 3/4.

- **Front:** flat grille with 5 horizontal dark bars, round-square headlights with an amber outer corner strip, dark bull bar across the bumper with two uprights crossing the grille and a top bar, small square amber turn signals in the bumper corners, blank front plate; roof rack with 2 tan bags visible over the cab.
- **Side-L:** long square 4-door cabin with 3 side windows (front door, rear door, small rear quarter), 2 doors per side with visible shut lines, black handles, small mirror on each front door, black rectangular wheel-arch trim, rocker/side step under the doors, steel 5-spoke wheels, faded sage paint with primer/rust chips at arch lips and sill, roof rack with tan bags + blue jerry cans.
- **Rear:** flat tailgate with a tall rear window (about 0.50 m) and a tailgate handle above the left plate, a mounted 5-spoke spare tyre (offset to the right, overlapping the lower-right of the rear window), rear plate on the left, tall corner tail lights below the window (amber upper lens, red lower lens), small bumper with tow point, roof rack cargo (tan bag + blue jerry cans).
- **Rear 3/4 / front 3/4:** boxy sage-green volume, full-length roof rack with 2 tan cargo bags and 2 blue jerry cans, black arches, steel wheels, bull bar and horizontal grille, muted palette.
- **Sheet chrome:** the `ROGERSVILLE RQ` front plate lettering is dropped per the no-lettering rule; sheet paint swatches/styling marks are not geometry.

Model match: sage body tiles use `73856B` base / `89987A` light / `55654F` dark (tile mean 115.9-117.6); hood, fascia, roof and tailgate bars share the same 3 sage bands. Worn steel `7E8280` / `A5A8A0` / `5A5E5C` is only on the bumpers; the spare rim and wheel rims use dull steel `5A5E5C` / `7E8280` / `A5A8A0` (5 dark-dish radial spokes, small highlights); dark rubber `5E5A52` / `7A756C` / `4A4640` is on the bull bar, roof rack, side steps, black arch trim, window pillars/frames, handles, mudflaps and tyres (tyre mean 89.8, darkest tile `Bullbar_Bar` mean 86.2); mirrors and grille bars use dark trim `6E665C` / `8A8174` / `524B43`; glass is muted grey-green `7C8A88` with lighter/darker bands; tail lights are amber/ochre `B58A46` upper and brick `8E4638` lower (sheet order); signals are ochre `B58A46`; grille `6B655C`; plates are `C8BCA2` with a 2 px border and two bolt dots only; cargo bags are tan `8C8068` with darker straps; jerry cans are muted blue `5E7A86` with cap and handle; primer `#8C8578` and rust `#9A5636` hard-edged chips sit at the arch lips, sill, door bottoms, hood and tailgate (no full-width rust band). Tile template: 3 flat horizontal value bands per tile, no diagonal wedges, no per-tile ink frames, no lettering/hatching/blobs/cracks/smear/`_filler`. Raised geometry carries the form: chamfered hood/fascia/roof, 8 dark pillars + 2 belt trims forming real window openings, 6 raised door seam strips, 4 handles, 2 mirrors on arms, 2 dark side steps, horizontal-slat grille with 5 bars, 2 round-square headlights with an amber outer corner strip, 2 detail turn signals, dark rubber bull bar (bar + 2 uprights at x ±0.30 + top bar at y 0.97..1.05, clear of grille slat 5 so all 5 bars read), 4-part tailgate frame around the tall rear window, tailgate handle, 2 tall corner tail light prisms (amber upper, red lower), rear spare tyre (z 2.47..2.59) + 5-spoke dull-steel rim (z 2.56..2.60) + mount, 2 blank plates, 4 black rectangular arch trim sets (top bar + 2 legs each), 4 axle mounts, 4 mudflaps, 4 dull-steel 5-spoke rims, 4 tyres, dark roof rack (2 rails, 4 cross bars, 4 legs), 2 cargo bags and 2 blue jerry cans. `Turn_Signal_L/R` are the 2 detail parts (0.03 m thick, max dimension <= 0.20 m); all other hull rows have min dimension >= 0.032 m. The 8 glass panes are separate real panes outside the hull.

## Size, grid, origin

- W × D × H: 2.05 × 5.20 × 1.90 m (header = part-table bounds = collision box = Done-when bounds).
- Height **1.90 m** to the roof rack cargo top; width **2.05 m** across the mirrors; depth **5.20 m** from the front bull bar/plate z -2.60 to the rear spare rim z 2.60. Sheet length is about 4.6 m; the game contract 5.20 × 2.05 × 1.90 m is kept.
- Origin: ground centre, front -Z (+Y up; Blender front +Y). Root node `Suv_Root` at scale 1, rotation 0. No road grid footprint (vehicle). Table positions are model-space rest metres.
- **Nodes (9):** `Suv_Root` (only empty), child meshes `Suv_Paint`, `Suv_ink`, `Suv_Glass`, `Suv_TailLight`, `wheel_FL`, `wheel_FR`, `wheel_RL`, `wheel_RR`. **4 materials / 8 draws:** `Suv_ink` (`ink`), `Suv_Paint` (`mat_suv`), `Suv_Glass` (`mat_suv_glass`), `Suv_TailLight` (`mat_suv_taillight`) and 4 wheel meshes (`mat_suv`), 1 draw each. Glass and tail lights are real separate meshes so `web/game.js` clears the glass for the seated driver and lights the tail lights for brake glow. The 4 wheels are real meshes named `wheel_FL/FR/RL/RR` attached at the hub origins: `wheel_FL` (-0.85, 0.38, -1.70), `wheel_FR` (0.85, 0.38, -1.70), `wheel_RL` (-0.85, 0.38, 1.70), `wheel_RR` (0.85, 0.38, 1.70); wheel radius 0.38 m (Ø0.76), track 1.70 m, wheelbase 3.40 m. Wheel node origins are the hub centres; tyre and rim vertices are local to the hub so `addGlbWheel` spins and steers them. Wheel parts are not in the ink hull; a dark comic ink ring is painted in the tyre tile and five spoke wedges in the rim tile. There are no wheel empties.
- **Rider seat fit (hard-coded in `web/game.js`):** `GLB_RIDER_OFFSET.suv = [-0.38, 0.28, -0.93]` (driver hip point x -0.38, y 0.78, z -0.93; seat cushion top about y 0.76 m at z -0.93, left-hand drive). **Headroom (live probe, posed cap):** the posed cap centre is at (-0.404, 1.601, -1.049) and the posed cap bbox is x -0.535..-0.288, y 1.548..1.665, z -1.225..-0.908 (0.118 m tall, top y 1.665); the roof underside is y 1.64, so the cap centre is 0.039 m below the roof underside and the cap top sits 0.025 m into the roof slab (hidden above the 1.64 m glass line, roof paint top y 1.70); windshield and side glass tops are y 1.64 and the rear window top is y 1.60, and the cap sees glass first from the front, side and rear. **Windshield clearance (live probe rule `minGap >= 0.10`):** the windshield is 23.1° raked (0.26 m over 0.61 m, zf_bottom -1.62, zf_top -1.36, thick 0.05); the cap centre is 0.327 m behind the windshield front face along z (0.301 m perpendicular to the plane; 0.323-0.327 / 0.297-0.301 across the four pins) and the cap front (z -1.225, y 1.571) clears the windshield back face by 0.1149 m (0.1149-0.122 across the four pins; at cap centre y 1.601 the back face is z -1.3266). No seat geometry is built because it would sit inside the closed body shell.
- Long square cabin layout: lower body 1.60 m wide (`x ±0.80`); pillars and side glass reach x ±0.835; A-pillars are raked slabs x ±0.68..0.887 (outer face 3.2 cm proud of the glass at ±0.855, so the dark pillar reads in front of the glass in the side silhouette; inner edge meets the windshield edge); the front side panes (`Glass_Front_L/R`) are raked to follow the A-pillar back face (front edge z -1.516 at y 1.04 to z -1.26 at y 1.64, vertical rear edge z -0.302), so there is no glass tab ahead of the pillar and the pane top tucks under the roof (roof front z -1.36); roof 1.64 m wide (z -1.36..2.36, widest ring in the 4 mm gap between front and rear-door panes so no roof ink vertex enters a pane AABB); black arch trim reaches x ±0.93; mirrors reach x ±1.025 at z -1.42; bumpers 1.86 m wide; roof top y 1.70 with rack rails at y 1.76 (top 1.79) and cargo top y 1.90. Cabin front: windshield z -1.62 bottom / -1.36 top (23.1° rake), cowl at z -1.53, hood z -2.38..-1.46, front side panes z -1.516..-1.26 front edge.

## Parts (painted meshes: Suv_Paint, Suv_Glass, Suv_TailLight, wheel_FL/FR/RL/RR; one atlas; hull rule in Ink)

### Suv_Paint

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| Lower_Body | lower body shell, bevelled prism with painted door seams + crease | 1.6 × 0.6 × 4.86 | 0, 0.7, 0 | #73856B | 144 | hull |
| Hood | hood panel, chamfered | 1.48 × 0.1 × 0.92 | 0, 0.99, -1.92 | #73856B | 60 | hull |
| Front_Fascia | front fascia, chamfered | 1.62 × 0.42 × 0.1 | 0, 0.76, -2.46 | #73856B | 56 | hull |
| Cowl | cowl panel | 1.56 × 0.1 × 0.22 | 0, 1.01, -1.53 | #6E665C | 24 | hull |
| Roof | flat long roof, chamfered | 1.64 × 0.06 × 3.72 | 0, 1.67, 0.5 | #73856B | 72 | hull |
| Pillar_A_L | dark window pillar / frame post | 0.207 × 0.61 × 0.36 | -0.7835, 1.335, -1.44 | #5E5A52 | 12 | hull |
| Pillar_A_R | dark window pillar / frame post | 0.207 × 0.61 × 0.36 | 0.7835, 1.335, -1.44 | #5E5A52 | 12 | hull |
| Pillar_B_L | dark window pillar / frame post | 0.08 × 0.6 × 0.12 | -0.8, 1.34, -0.34 | #5E5A52 | 12 | hull |
| Pillar_B_R | dark window pillar / frame post | 0.08 × 0.6 × 0.12 | 0.8, 1.34, -0.34 | #5E5A52 | 12 | hull |
| Pillar_C_L | dark window pillar / frame post | 0.08 × 0.6 × 0.2 | -0.8, 1.34, 0.96 | #5E5A52 | 12 | hull |
| Pillar_C_R | dark window pillar / frame post | 0.08 × 0.6 × 0.2 | 0.8, 1.34, 0.96 | #5E5A52 | 12 | hull |
| Pillar_D_L | dark window pillar / frame post | 0.08 × 0.64 × 0.46 | -0.8, 1.32, 2.145 | #5E5A52 | 12 | hull |
| Pillar_D_R | dark window pillar / frame post | 0.08 × 0.64 × 0.46 | 0.8, 1.32, 2.145 | #5E5A52 | 12 | hull |
| Belt_Trim_L | thin side belt trim strip | 0.08 × 0.07 × 4.7 | -0.8, 1.005, 0.05 | #6E665C | 12 | hull |
| Belt_Trim_R | thin side belt trim strip | 0.08 × 0.07 × 4.7 | 0.8, 1.005, 0.05 | #6E665C | 12 | hull |
| Door_Seam_A_L | raised door shut line strip | 0.05 × 0.58 × 0.04 | -0.82, 0.71, -1.12 | #6E665C | 12 | hull |
| Door_Seam_A_R | raised door shut line strip | 0.05 × 0.58 × 0.04 | 0.82, 0.71, -1.12 | #6E665C | 12 | hull |
| Door_Seam_B_L | raised door shut line strip | 0.05 × 0.58 × 0.04 | -0.82, 0.71, -0.32 | #6E665C | 12 | hull |
| Door_Seam_B_R | raised door shut line strip | 0.05 × 0.58 × 0.04 | 0.82, 0.71, -0.32 | #6E665C | 12 | hull |
| Door_Seam_C_L | raised door shut line strip | 0.05 × 0.58 × 0.04 | -0.82, 0.71, 0.92 | #6E665C | 12 | hull |
| Door_Seam_C_R | raised door shut line strip | 0.05 × 0.58 × 0.04 | 0.82, 0.71, 0.92 | #6E665C | 12 | hull |
| Door_Handle_FL | black door handle | 0.05 × 0.04 × 0.16 | -0.845, 0.94, -0.46 | #5E5A52 | 12 | hull |
| Door_Handle_FR | black door handle | 0.05 × 0.04 × 0.16 | 0.845, 0.94, -0.46 | #5E5A52 | 12 | hull |
| Door_Handle_RL | black door handle | 0.05 × 0.04 × 0.16 | -0.845, 0.94, 0.58 | #5E5A52 | 12 | hull |
| Door_Handle_RR | black door handle | 0.05 × 0.04 × 0.16 | 0.845, 0.94, 0.58 | #5E5A52 | 12 | hull |
| Mirror_L | rectangular mirror housing | 0.15 × 0.12 × 0.08 | -0.95, 1.22, -1.42 | #6E665C | 12 | hull |
| Mirror_R | rectangular mirror housing | 0.15 × 0.12 × 0.08 | 0.95, 1.22, -1.42 | #6E665C | 12 | hull |
| Mirror_Arm_L | mirror arm | 0.14 × 0.04 × 0.04 | -0.86, 1.2, -1.42 | #6E665C | 16 | hull |
| Mirror_Arm_R | mirror arm | 0.14 × 0.04 × 0.04 | 0.86, 1.2, -1.42 | #6E665C | 16 | hull |
| Side_Step_L | dark rocker side step | 0.12 × 0.07 × 2.7 | -0.86, 0.36, 0.05 | #5E5A52 | 12 | hull |
| Side_Step_R | dark rocker side step | 0.12 × 0.07 × 2.7 | 0.86, 0.36, 0.05 | #5E5A52 | 12 | hull |
| Bumper_Front | octagonal bumper beam | 1.86 × 0.18 × 0.12 | 0, 0.52, -2.52 | #7E8280 | 64 | hull |
| Grille | horizontal-slat grille panel, chamfered | 0.78 × 0.26 × 0.06 | 0, 0.82, -2.52 | #6B655C | 40 | hull |
| Grille_Slat_1 | horizontal dark grille bar | 0.7 × 0.033 × 0.045 | 0, 0.7065, -2.555 | #6E665C | 12 | hull |
| Grille_Slat_2 | horizontal dark grille bar | 0.7 × 0.033 × 0.045 | 0, 0.7632, -2.555 | #6E665C | 12 | hull |
| Grille_Slat_3 | horizontal dark grille bar | 0.7 × 0.033 × 0.045 | 0, 0.82, -2.555 | #6E665C | 12 | hull |
| Grille_Slat_4 | horizontal dark grille bar | 0.7 × 0.033 × 0.045 | 0, 0.8768, -2.555 | #6E665C | 12 | hull |
| Grille_Slat_5 | horizontal dark grille bar | 0.7 × 0.033 × 0.045 | 0, 0.9335, -2.555 | #6E665C | 12 | hull |
| Headlight_L | round-square headlight bezel | 0.26 × 0.2 × 0.06 | -0.59, 0.84, -2.54 | #C8BCA2 | 44 | hull |
| Headlight_R | round-square headlight bezel | 0.26 × 0.2 × 0.06 | 0.59, 0.84, -2.54 | #C8BCA2 | 44 | hull |
| Turn_Signal_L | amber bumper-corner turn signal lens | 0.1 × 0.09 × 0.03 | -0.83, 0.51, -2.58 | #B58A46 | 12 | detail |
| Turn_Signal_R | amber bumper-corner turn signal lens | 0.1 × 0.09 × 0.03 | 0.83, 0.51, -2.58 | #B58A46 | 12 | detail |
| Bullbar_Bar | dark rubber bull bar rail / upright / top bar | 1.9 × 0.09 × 0.08 | 0, 0.64, -2.56 | #5E5A52 | 16 | hull |
| Bullbar_Upright_L | dark rubber bull bar rail / upright / top bar | 0.07 × 0.4 × 0.07 | -0.3, 0.8, -2.56 | #5E5A52 | 12 | hull |
| Bullbar_Upright_R | dark rubber bull bar rail / upright / top bar | 0.07 × 0.4 × 0.07 | 0.3, 0.8, -2.56 | #5E5A52 | 12 | hull |
| Bullbar_Top | dark rubber bull bar rail / upright / top bar | 0.7 × 0.08 × 0.07 | 0, 1.01, -2.56 | #5E5A52 | 12 | hull |
| License_Plate_Front | blank plate, 2 px border + 2 bolt dots | 0.34 × 0.14 × 0.04 | 0, 0.5, -2.58 | #C8BCA2 | 12 | hull |
| Tailgate_Lower | tailgate frame bar around rear window opening | 1.58 × 0.12 × 0.1 | 0, 1.04, 2.39 | #73856B | 48 | hull |
| Tailgate_Top | tailgate frame bar around rear window opening | 1.58 × 0.04 × 0.1 | 0, 1.62, 2.39 | #73856B | 48 | hull |
| Tailgate_L | tailgate frame bar around rear window opening | 0.14 × 0.54 × 0.1 | -0.72, 1.37, 2.39 | #73856B | 48 | hull |
| Tailgate_R | tailgate frame bar around rear window opening | 0.14 × 0.54 × 0.1 | 0.72, 1.37, 2.39 | #73856B | 48 | hull |
| Tailgate_Handle | black door handle | 0.26 × 0.04 × 0.05 | -0.42, 1.05, 2.45 | #5E5A52 | 12 | hull |
| Spare_Tyre | rear-mounted spare tyre, 16-sided ring | 0.64 × 0.64 × 0.12 | 0.36, 0.98, 2.53 | #5E5A52 | 64 | hull |
| Spare_Rim | rear spare 5-spoke dull-steel rim, 16-sided | 0.38 × 0.38 × 0.04 | 0.36, 0.98, 2.58 | #7E8280 | 64 | hull |
| Spare_Mount | axle carrier / spare mount, octagonal | 0.18 × 0.18 × 0.08 | 0.36, 0.98, 2.42 | #6E665C | 12 | hull |
| Rear_Plate | blank plate, 2 px border + 2 bolt dots | 0.34 × 0.15 × 0.04 | -0.42, 0.94, 2.44 | #C8BCA2 | 12 | hull |
| Bumper_Rear | octagonal bumper beam | 1.86 × 0.16 × 0.12 | 0, 0.44, 2.51 | #7E8280 | 64 | hull |
| Tow_Hook_Rear | rear tow point, box | 0.1 × 0.1 × 0.1 | -0.34, 0.36, 2.54 | #6E665C | 12 | hull |
| Rack_Rail_L | dark roof rack rail / cross bar / leg | 0.06 × 0.06 × 3.2 | -0.72, 1.76, 0.6 | #5E5A52 | 12 | hull |
| Rack_Rail_R | dark roof rack rail / cross bar / leg | 0.06 × 0.06 × 3.2 | 0.72, 1.76, 0.6 | #5E5A52 | 12 | hull |
| Rack_Cross_1 | dark roof rack rail / cross bar / leg | 1.48 × 0.05 × 0.06 | 0, 1.76, -0.9 | #5E5A52 | 12 | hull |
| Rack_Cross_2 | dark roof rack rail / cross bar / leg | 1.48 × 0.05 × 0.06 | 0, 1.76, -0.1 | #5E5A52 | 12 | hull |
| Rack_Cross_3 | dark roof rack rail / cross bar / leg | 1.48 × 0.05 × 0.06 | 0, 1.76, 0.7 | #5E5A52 | 12 | hull |
| Rack_Cross_4 | dark roof rack rail / cross bar / leg | 1.48 × 0.05 × 0.06 | 0, 1.76, 1.5 | #5E5A52 | 12 | hull |
| Rack_Leg_FL | dark roof rack rail / cross bar / leg | 0.06 × 0.04 × 0.06 | -0.72, 1.72, -0.85 | #5E5A52 | 12 | hull |
| Rack_Leg_FR | dark roof rack rail / cross bar / leg | 0.06 × 0.04 × 0.06 | 0.72, 1.72, -0.85 | #5E5A52 | 12 | hull |
| Rack_Leg_RL | dark roof rack rail / cross bar / leg | 0.06 × 0.04 × 0.06 | -0.72, 1.72, 1.6 | #5E5A52 | 12 | hull |
| Rack_Leg_RR | dark roof rack rail / cross bar / leg | 0.06 × 0.04 × 0.06 | 0.72, 1.72, 1.6 | #5E5A52 | 12 | hull |
| Cargo_Bag_L | tan roof cargo bag, chamfered with straps | 0.6 × 0.11 × 0.68 | -0.32, 1.845, 0.05 | #8C8068 | 32 | hull |
| Cargo_Bag_R | tan roof cargo bag, chamfered with straps | 0.6 × 0.11 × 0.68 | 0.32, 1.845, 0.05 | #8C8068 | 32 | hull |
| Jerry_Can_L | blue jerry can, chamfered with cap + handle | 0.24 × 0.11 × 0.42 | -0.24, 1.845, 1.42 | #5E7A86 | 32 | hull |
| Jerry_Can_R | blue jerry can, chamfered with cap + handle | 0.24 × 0.11 × 0.42 | 0.24, 1.845, 1.42 | #5E7A86 | 32 | hull |
| Arch_Top_FL | black rectangular wheel-arch trim bar | 0.12 × 0.08 × 0.86 | -0.87, 0.84, -1.7 | #5E5A52 | 12 | hull |
| Arch_Top_FR | black rectangular wheel-arch trim bar | 0.12 × 0.08 × 0.86 | 0.87, 0.84, -1.7 | #5E5A52 | 12 | hull |
| Arch_Top_RL | black rectangular wheel-arch trim bar | 0.12 × 0.08 × 0.86 | -0.87, 0.84, 1.7 | #5E5A52 | 12 | hull |
| Arch_Top_RR | black rectangular wheel-arch trim bar | 0.12 × 0.08 × 0.86 | 0.87, 0.84, 1.7 | #5E5A52 | 12 | hull |
| Arch_LegF_FL | black rectangular wheel-arch trim bar | 0.12 × 0.48 × 0.08 | -0.87, 0.6, -2.09 | #5E5A52 | 12 | hull |
| Arch_LegF_FR | black rectangular wheel-arch trim bar | 0.12 × 0.48 × 0.08 | 0.87, 0.6, -2.09 | #5E5A52 | 12 | hull |
| Arch_LegR_FL | black rectangular wheel-arch trim bar | 0.12 × 0.48 × 0.08 | -0.87, 0.6, -1.31 | #5E5A52 | 12 | hull |
| Arch_LegR_FR | black rectangular wheel-arch trim bar | 0.12 × 0.48 × 0.08 | 0.87, 0.6, -1.31 | #5E5A52 | 12 | hull |
| Arch_LegF_RL | black rectangular wheel-arch trim bar | 0.12 × 0.48 × 0.08 | -0.87, 0.6, 1.31 | #5E5A52 | 12 | hull |
| Arch_LegF_RR | black rectangular wheel-arch trim bar | 0.12 × 0.48 × 0.08 | 0.87, 0.6, 1.31 | #5E5A52 | 12 | hull |
| Arch_LegR_RL | black rectangular wheel-arch trim bar | 0.12 × 0.48 × 0.08 | -0.87, 0.6, 2.09 | #5E5A52 | 12 | hull |
| Arch_LegR_RR | black rectangular wheel-arch trim bar | 0.12 × 0.48 × 0.08 | 0.87, 0.6, 2.09 | #5E5A52 | 12 | hull |
| Axle_Mount_FL | axle carrier / spare mount, octagonal | 0.12 × 0.16 × 0.16 | -0.74, 0.38, -1.7 | #6E665C | 44 | hull |
| Axle_Mount_FR | axle carrier / spare mount, octagonal | 0.12 × 0.16 × 0.16 | 0.74, 0.38, -1.7 | #6E665C | 44 | hull |
| Axle_Mount_RL | axle carrier / spare mount, octagonal | 0.12 × 0.16 × 0.16 | -0.74, 0.38, 1.7 | #6E665C | 44 | hull |
| Axle_Mount_RR | axle carrier / spare mount, octagonal | 0.12 × 0.16 × 0.16 | 0.74, 0.38, 1.7 | #6E665C | 44 | hull |
| Mudflap_FL | mudflap | 0.24 × 0.26 × 0.06 | -0.84, 0.26, -1.2 | #5E5A52 | 12 | hull |
| Mudflap_FR | mudflap | 0.24 × 0.26 × 0.06 | 0.84, 0.26, -1.2 | #5E5A52 | 12 | hull |
| Mudflap_RL | mudflap | 0.24 × 0.26 × 0.06 | -0.84, 0.26, 2.2 | #5E5A52 | 12 | hull |
| Mudflap_RR | mudflap | 0.24 × 0.26 × 0.06 | 0.84, 0.26, 2.2 | #5E5A52 | 12 | hull |

### Suv_Glass

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| Windshield | raked windshield pane (Glass mesh) | 1.36 × 0.61 × 0.31 | 0, 1.335, -1.465 | #7C8A88 | 12 | glass |
| Glass_Front_L | side window pane (Glass mesh) | 0.04 × 0.6 × 1.2137 | -0.835, 1.34, -0.9089 | #7C8A88 | 24 | glass |
| Glass_Front_R | side window pane (Glass mesh) | 0.04 × 0.6 × 1.2137 | 0.835, 1.34, -0.9089 | #7C8A88 | 24 | glass |
| Glass_RearDoor_L | side window pane (Glass mesh) | 0.04 × 0.6 × 1.156 | -0.835, 1.34, 0.28 | #7C8A88 | 24 | glass |
| Glass_RearDoor_R | side window pane (Glass mesh) | 0.04 × 0.6 × 1.156 | 0.835, 1.34, 0.28 | #7C8A88 | 24 | glass |
| Glass_Quarter_L | side window pane (Glass mesh) | 0.04 × 0.6 × 1.078 | -0.835, 1.34, 1.401 | #7C8A88 | 24 | glass |
| Glass_Quarter_R | side window pane (Glass mesh) | 0.04 × 0.6 × 1.078 | 0.835, 1.34, 1.401 | #7C8A88 | 24 | glass |
| Glass_Rear | rear tailgate window pane in the frame opening (Glass mesh) | 1.3 × 0.5 × 0.04 | 0, 1.35, 2.42 | #7C8A88 | 24 | glass |

### Suv_TailLight

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| Tail_Light_L | tall rear tail light prism, amber upper + brick lower | 0.1 × 0.5 × 0.06 | -0.745, 0.86, 2.44 | #8E4638 | 12 | hull |
| Tail_Light_R | tall rear tail light prism, amber upper + brick lower | 0.1 × 0.5 × 0.06 | 0.745, 0.86, 2.44 | #8E4638 | 12 | hull |

### wheel_FL

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| Tyre_FL | tyre, 36-segment ring, dark ink ring in tile | 0.27 × 0.76 × 0.76 | -0.85, 0.38, -1.7 | #5E5A52 | 252 | wheel |
| Rim_FL | dull-steel 5-spoke wheel rim, 16-sided | 0.08 × 0.4 × 0.4 | -0.975, 0.38, -1.7 | #5A5E5C | 128 | wheel |

### wheel_FR

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| Tyre_FR | tyre, 36-segment ring, dark ink ring in tile | 0.27 × 0.76 × 0.76 | 0.85, 0.38, -1.7 | #5E5A52 | 252 | wheel |
| Rim_FR | dull-steel 5-spoke wheel rim, 16-sided | 0.08 × 0.4 × 0.4 | 0.975, 0.38, -1.7 | #5A5E5C | 128 | wheel |

### wheel_RL

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| Tyre_RL | tyre, 36-segment ring, dark ink ring in tile | 0.27 × 0.76 × 0.76 | -0.85, 0.38, 1.7 | #5E5A52 | 252 | wheel |
| Rim_RL | dull-steel 5-spoke wheel rim, 16-sided | 0.08 × 0.4 × 0.4 | -0.975, 0.38, 1.7 | #5A5E5C | 128 | wheel |

### wheel_RR

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| Tyre_RR | tyre, 36-segment ring, dark ink ring in tile | 0.27 × 0.76 × 0.76 | 0.85, 0.38, 1.7 | #5E5A52 | 252 | wheel |
| Rim_RR | dull-steel 5-spoke wheel rim, 16-sided | 0.08 × 0.4 × 0.4 | 0.975, 0.38, 1.7 | #5A5E5C | 128 | wheel |

## Ink (all hulled parts, class thickness 0.014 m)

- **Ink mesh:** `Suv_ink`
- Solidify 0.014 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Ink thickness from the `models/STYLE_BLENDER.md` Vehicles row (0.014 m). Displacement is clamped to 2.5 × 0.014 = 0.035 m (0 clamped) and ink vertices sourced at or above ground are clamped to y >= 0 (0 grounded); measured max displacement 0.0285 m. Inner faces are deleted after Solidify; output has 2064 tris (same as the 92 hull rows).
- **Hull manifest:** 92 hull, 2 detail parts (110 rows). Hull: Lower_Body, Hood, Front_Fascia, Cowl, Roof, Pillar_A_L, Pillar_A_R, Pillar_B_L, Pillar_B_R, Pillar_C_L, Pillar_C_R, Pillar_D_L, Pillar_D_R, Belt_Trim_L, Belt_Trim_R, Door_Seam_A_L, Door_Seam_A_R, Door_Seam_B_L, Door_Seam_B_R, Door_Seam_C_L, Door_Seam_C_R, Door_Handle_FL, Door_Handle_FR, Door_Handle_RL, Door_Handle_RR, Mirror_L, Mirror_R, Mirror_Arm_L, Mirror_Arm_R, Side_Step_L, Side_Step_R, Bumper_Front, Grille, Grille_Slat_1, Grille_Slat_2, Grille_Slat_3, Grille_Slat_4, Grille_Slat_5, Headlight_L, Headlight_R, Bullbar_Bar, Bullbar_Upright_L, Bullbar_Upright_R, Bullbar_Top, License_Plate_Front, Tailgate_Lower, Tailgate_Top, Tailgate_L, Tailgate_R, Tailgate_Handle, Tail_Light_L, Tail_Light_R, Spare_Tyre, Spare_Rim, Spare_Mount, Rear_Plate, Bumper_Rear, Tow_Hook_Rear, Rack_Rail_L, Rack_Rail_R, Rack_Cross_1, Rack_Cross_2, Rack_Cross_3, Rack_Cross_4, Rack_Leg_FL, Rack_Leg_FR, Rack_Leg_RL, Rack_Leg_RR, Cargo_Bag_L, Cargo_Bag_R, Jerry_Can_L, Jerry_Can_R, Arch_Top_FL, Arch_Top_FR, Arch_Top_RL, Arch_Top_RR, Arch_LegF_FL, Arch_LegF_FR, Arch_LegR_FL, Arch_LegR_FR, Arch_LegF_RL, Arch_LegF_RR, Arch_LegR_RL, Arch_LegR_RR, Axle_Mount_FL, Axle_Mount_FR, Axle_Mount_RL, Axle_Mount_RR, Mudflap_FL, Mudflap_FR, Mudflap_RL, Mudflap_RR. Detail: Turn_Signal_L, Turn_Signal_R.
- The 8 wheel rows (`Tyre_FL/FR/RL/RR`, `Rim_FL/FR/RL/RR`) are separate spinning wheel meshes and the 8 glass rows (`Windshield`, `Glass_Front_L/R`, `Glass_RearDoor_L/R`, `Glass_Quarter_L/R`, `Glass_Rear`) are `Suv_Glass` panes; both carry **no ink hull** (`Hull` column `wheel` / `glass`), so no ink box covers any window. The tailgate is four hull frame parts (`Tailgate_Lower`, `Tailgate_Top`, `Tailgate_L`, `Tailgate_R`) around a real 1.30 × 0.50 m rear window opening (x ±0.65, y 1.10..1.60); `Glass_Rear` sits in that opening at z 2.40..2.44 (0.04 m thick, flush with the tailgate frame rear face), so the pane reads as a window from the back and there is no solid panel behind it. Side windows are real openings between the pillars and belt trim, with the 6 side panes at x ±0.815..0.855. Each glass row matches exactly one welded GLB glass pane (AABB ±0.03 m, equal Tris, 1:1). They are excluded from the 2064 ink triangles.
- Hull rule: every `hull` row has min dimension >= 0.032 m (2 × 0.014 m ink + 0.004 m painted core). `detail` rows are only sub-threshold small parts (max dimension <= 0.20 m) left as painted detail on their carrier.
- Ink material `ink`: base `#2A1C14`, roughness 1.0, metallic 0, specular 0, emission 0, alpha 1, backface culling ON, unused UV `HullPart` collapsed to (0, 0), no `COLOR_0`; one merged shell over the 92 hull parts (2064 tris).
- Painted meshes: `Suv_Paint` 92 parts / 2064 tris (`mat_suv`); `Suv_Glass` 8 parts / 180 tris (`mat_suv_glass`); `Suv_TailLight` 2 parts / 24 tris (`mat_suv_taillight`); `wheel_FL/FR/RL/RR` 2 parts / 380 tris each (`mat_suv`). Total paint triangles 3788. All share one 1024 px sRGB atlas (`models/suv/suv-paint.png`, 10370 bytes, 110 square tiles, used height 982 px, 3 clean horizontal value bands per tile, crisp seams/hardware/rust chips, no diagonal wedges, no per-tile ink frames, no lettering/hatching/blobs/cracks/smear/`_filler`). Vertex colour `Col` (Byte Color, Face Corner) is set on every painted mesh from the face normal: light (1.00, 1.00, 1.00) for d >= 0.20, mid (0.80, 0.75, 0.68) for -0.25 <= d < 0.20, dark (0.56, 0.46, 0.38) for d < -0.25, d = dot(face normal, normalize(0.4, 0.5, 0.75)) (3 steps on the body and wheel meshes; glass and tail light panes fall in 2 of the 3 bands).
- Atlas luma: saved PNG PIL `convert("L")` min 50 (floor 44+), Rec.709 min 49.76 (floor 40+), whole-atlas mean Rec.709 105.61 (target 105-115; PIL `convert("L")` mean 105.20), pixels 80-160 76.9% (target >= 60%), < 80 17.7% (target <= 20%), > 160 5.4% (target <= 12%). Darkest tile `Bullbar_Bar` mean 86.2 (target >= 85), p10 70.4 / p90 117.4; sage tiles mean 115.9-117.6 (target 110-122). No near-black pixels.
- Painted materials `mat_suv`, `mat_suv_glass`, `mat_suv_taillight`: one base-colour atlas only, roughness 0.95, metallic 0, Specular IOR Level 0.10 (GLB `KHR_materials_specular` specularFactor 0.2), backface culling ON (single-sided), no normal/roughness/metallic maps, alpha 1.0. Material names include `glass` and `taillight` for the game hooks; `mat_suv_glass` is opaque in the GLB and the committed game sets its opacity to 0.55 for SUV in `web/game.js` at load (see Sheet traps for the brief conflict).

## Collision and use

- Collision box: x -1.025..1.025, y 0.00..1.90, z -2.60..2.60 m — matches Bounds and part-table AABB.
- Game collision: no mesh-derived collider for player rides; the rig uses the SUV box/capsule footprint (2.05 × 5.20 m, height 1.90 m) and a single ground contact. Nothing invisible beyond the bumpers/spare.
- Player use: drivable SUV (`suv` type, `trail` parked/traffic slot; old `luxury` slot uses `suv`). Game hooks work with the merged game without a web PR: `mat_suv_glass` matches `glass` (seated driver visible through tinted glazing), `mat_suv_taillight` matches `taillight` (brake light glow feeds `brakeLightMats`), and `wheel_FL/FR/RL/RR` are real mesh children at the hub origins (spin and steer). The model uses the vehicle hook waiver (4 materials / 8 draws); non-hook vehicles remain 2 materials / 3 draws. No game code is edited in this PR; local `web/game.js` and `web/weapons.js` edits stay uncommitted.

## Sheet traps

- Sheet length ≈ 4.6 m, width 1.85 m, height 1.8 m including rack contradicts the game SUV contract 5.20 × 2.05 × 1.90 m; the game contract is kept. Front bull bar/plate reaches z -2.60 and the rear spare rim z 2.60; mirrors reach x ±1.025; cargo top reaches y 1.90.
- \"ROGERSVILLE RQ\" front plate text is omitted: no lettering allowed; both plates carry only a 2 px border and two corner bolt dots. Plate text is a code job later; the model keeps both plates blank.
- Sheet paint swatches, hatching and styling marks are sheet chrome, not geometry; rust/primer chips are clean hard-edged paint patches on arch lips, sill, door bottoms, hood and tailgate tiles (no full-width rust band).
- The brief wording says key 4 and glass opacity 0.38; the committed game actually maps key 4 → pickup and key 5 → `suv` (`web/game.js` `if (e.key === '5') setVeh('suv')`) and sets SUV glass opacity to 0.55 (`g.opacity = cat === 'suv' ? 0.55 : 0.38`). The real-game probe therefore uses key 5 and records the actual 0.55 opacity; no game code is changed here.
- Rear window must not be buried in a solid tailgate: the tailgate is four separate hull bars (`Tailgate_Lower/Top/L/R`) around the real 1.30 × 0.50 m opening (y 1.10..1.60), with `Glass_Rear` (1.30 × 0.50, 0.04 m thick) at z 2.40..2.44 flush with the frame rear face; the spare tyre (z 2.47..2.59, still overlapping the lower-right of the window from the rear view) sits to the right and clears the pane slab by 0.016 m in z (no spare ink inside the pane AABB). Side glass panes sit between pillars and belt trim, outside the ink hull; no solid panel is placed behind any pane.
- Glass panes (`Windshield`, 6 side panes, `Glass_Rear`) are `Suv_Glass` rows excluded from the ink hull; each matches exactly one welded GLB pane 1:1 in AABB (±0.03 m) and Tris (Windshield 12, each side pane 24, rear 24; total 180 tris).
- Tail light prisms are 0.06 m thick hull rows (above the 0.032 m hull minimum); wheel geometry is not in the ink hull (it spins) and the dark ring/spokes are painted in the tyre/rim tiles. The old wheel empties and old fused 12-material build are removed.
- The two bumper-corner turn signals are the only detail rows (0.03 m thick, max dimension 0.10 m); all other parts are hull, glass or wheel rows.
- No interior seats: they would be hidden geometry inside the closed shell and fail the hidden-part check; the hip-point fit only needs the cab volume.

## Done when

- [ ] Bounds: x -1.025..1.025, y 0.00..1.90, z -2.60..2.60 m
- [ ] Collision box matches Bounds: x -1.025..1.025, y 0.00..1.90, z -2.60..2.60 m
- [ ] Budget: paint tris 3788 / cap 6000; ink tris 2064; total 5852 / cap 12000; draws 8 / max 8; materials 4 / max 4; atlas 1024 px; GLB < 1536 KB
- [ ] Hull manifest: 92 hull, 2 detail, 8 glass parts (110 rows) (see Ink; 8 wheel rows have no hull)
- [ ] Nodes (9): `Suv_Root`, `Suv_Paint`, `Suv_ink`, `Suv_Glass`, `Suv_TailLight`, `wheel_FL`, `wheel_FR`, `wheel_RL`, `wheel_RR`; front -Z; all child nodes are meshes; wheel meshes at (-0.85, 0.38, -1.70), (0.85, 0.38, -1.70), (-0.85, 0.38, 1.70), (0.85, 0.38, 1.70), wheel radius 0.38 m; 4 materials / 8 draws (vehicle hook waiver: `mat_suv_glass` has `glass`, `mat_suv_taillight` has `taillight`; wheels use `mat_suv`).
- [ ] GLB plain, embedded texture, no Draco/meshopt; `models/_lib/audit_model.py` class car passes 11/11 (R01-R11, R09 via scene `audit_vehicle_hook_waiver=vehicle-hooks-v1`); `tools/check_model_spec.py models/specs/suv.md` PASS; `models/suv/build/precheck_layout.py` PRECHECK_OK.
- [ ] Atlas luma: saved PNG PIL `convert("L")` min 50 >= 44, Rec.709 min 49.76 >= 40, whole-atlas mean Rec.709 105.61 (PIL `L` mean 105.20), 80-160 share 76.9%, <80 share 17.7%, >160 share 5.4% (darkest tile `Bullbar_Bar` 86.2 / p10 70.4 / p90 117.4; sage tiles 115.9-117.6); clean 3 bands; no near-black/lettering/hatching/blobs/cracks/smear/`_filler`.
- [ ] Ink hull `#2A1C14` 0.014 m, roughness 1.0, specular 0, single-sided, no `COLOR_0`, UVs zeroed; painted materials roughness 0.95, Specular IOR Level 0.10 -> GLB `KHR_materials_specular` specularFactor 0.2, doubleSided false, `Col` vertex colour + `TEXCOORD_0`; glass material name includes `glass`, tail light material name includes `taillight`.
- [ ] Renders in `renders/suv/`: `suv_final_{front,back,side,three_quarter,night_front}.png`, probe shots `suv_glass_{front,side,side_sun,rear}_390x844.png` (side_sun = sunlit side, whole SUV in frame), day lineup `suv_final_in_set_lineup_day_390x844.png` (suv beside pickup and sedan), probe script/log `suv_glass_probe.py` + `suv_glass_probe.log`; built live in the open Blender 5.3.1 window on Air12_Lite (MCP, default `Scene` kept) and new scene `Suv` added.
- [ ] Real-game proof (`renders/suv/suv_glass_probe.log`): real `index.html` + `web/game.js`, 390x844 play mode, load screen dismissed (`web/load_screen.js`), key 5 -> `suv` (actual committed mapping; brief said key 4), glass opacity 0.55 (actual committed SUV value; brief said 0.38), fetched GLB URL + byte length + SHA-256 of the fetched bytes, GLB SHA recorded, 0 errors; driver visible through windshield, side windows and rear window; capped driver head glass-first from front, side and rear; cap-to-windshield check from the live mesh: cap centre >= 0.10 m behind the windshield front face (perp) and cap front >= 0.10 m clear of the back face (`minGap >= 0.10`), with the posed cap bounding box and top y logged; backface-culled pane-centre clear/ink counts per pin, 0 ink-before-glass to rider centres and a no-glass-hit count per rider mesh.
- [ ] GLB 416620 bytes, SHA-256 `ec7500fe3e2a9bc9e9df7cd777a5a04d6512739f04fed1cee4e9672440633c06`; editable source `models/suv/suv.blend` (186482 bytes, packed atlas, 110 separate parts + ink + root, no wheel empties); builder scripts in `models/suv/build/`.
- [ ] Local `web/game.js` and `web/weapons.js` edits stay uncommitted; other models untouched.

