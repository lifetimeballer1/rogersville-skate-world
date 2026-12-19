# trail-suv

- **Ref:** Drive Refs `roger-trail-suv-ref-sheet.jpg` (Drive file id `1A143P7qB1kEyLNIOpAYZEXrS5ZJmgtga`, local copy `models/trail-suv/roger-trail-suv-ref-sheet.jpg`), five views: front, side-L, rear, side-R, front 3/4; built model checked against all five views. **Id:** `trail-suv` (game key `trail`, `model_pack.js` `trail: 'trail-suv'`, play key Shift+Digit4). **File:** `models/trail-suv/trail-suv.glb` (replaces the old 13-material 226-mesh build).
- **One line:** Faded olive-green Defender-style 4x4 station wagon to the sheet: tall boxy cabin with a cream hardtop roof, dark basket roof rack over the rear 2/3 carrying 2 rust-red jerry cans (front-right) and a dark striped roll bag (rear), 13.6° raked windshield with the front side panes raked to match, A-pillars outboard of the side panes, left A-pillar snorkel, 6-slat dark grille, round cream headlights in dark rounded bezels with small amber indicators, weathered steel bumpers, squared dark arch flares, khaki 5-slot steel wheels on large tyres, 2 doors/side with shut lines, black handles, round fuel cap, mudflaps, rear door window with 2 tall narrow corner windows in a 4-bar frame, big rear spare (khaki 5-slot rim) offset 8 cm right of centre, small amber-over-red corner tail light prisms, rear indicators, blank plates, rust/primer chips, no lettering.
- **Class:** car
- **Ink thickness:** 0.014 m
- **Size (W × D × H):** 2.05 × 5.20 × 2.32 m
- **Bounds (x, y, z):** x -1.025..1.025, y 0.00..2.32, z -2.60..2.60 m
- **Collision box:** x -1.025..1.025, y 0.00..2.32, z -2.60..2.60 m
- **Waiver:** Vehicle game-hook waiver (`models/STYLE_BLENDER.md`, 2026-12-19): 4 materials (`ink`, `mat_trail-suv`, `mat_trail-suv_glass`, `mat_trail-suv_taillight`) and 8 draws (`TrailSuv_ink` 1, `TrailSuv_Paint` 1, `TrailSuv_Glass` 1, `TrailSuv_TailLight` 1, `wheel_FL/FR/RL/RR` 4 meshes). Non-hook vehicles stay 2 materials / 3 draws; this waiver is limited to drivable cars/taxis/cruisers/SUVs/pickups that the game animates and lights.

## Ref comparison (Drive Refs, checked before building)

Drive file `roger-trail-suv-ref-sheet.jpg` shows the trail-suv in five views: panel 1 front, panel 2 side-L, panel 3 rear, panel 4 side-R and panel 5 front 3/4.

- **Front:** flat olive face with a 6-slat dark grille between two round cream headlights in dark rounded bezels (small amber indicator dot under each lamp), weathered steel bumper with amber corner signals and a blank plate, left A-pillar snorkel rising past the windshield to roof height, cream roof band above the windshield, roof rack with 2 rust-red jerry cans and the dark roll bag visible over the cabin.
- **Side-L / side-R (panels 2 and 4):** tall boxy 4-door station-wagon cabin, long side glazing split into front door window, long sliding rear window and a tall narrow rear corner window; 3 shut lines with black handles, small mirrors on arms, round fuel cap behind the rear door; squared dark arch flares over 4 large tyres on khaki 5-slot steel wheels, mudflaps behind each wheel; faded olive paint with rust/primer chips at the sill, arch lips and door bottoms; cream hardtop roof with the dark basket rack over the rear 2/3, roll bag on the rear, snorkel on the A-pillar, spare tyre on the tailgate.
- **Rear:** 4-bar tailgate frame around the rear door window (about 0.66 m tall) with a tall narrow corner window each side, big spare tyre mounted on the tailgate a little right of centre (covering the lower window), khaki 5-slot spare rim, small vertical amber-over-red tail light prisms low on each corner, rear indicators in the bumper, blank rear plate, tow point, roof rack cargo (roll bag + red cans).
- **Front 3/4:** round headlights, 6-slat grille, snorkel on the left A-pillar, cream roof with dark rack and red cans, flat olive hood with a raised centre crease, steel bumper, khaki wheels; boxy Defender-like proportions.
- **Sheet chrome:** the front plate lettering is dropped per the no-lettering rule; sheet paint swatches/styling marks are not geometry. The spare sits at the sheet's centre position in the drawing; it is shifted 8 cm right (x +0.08) so the driver sees the rear window clear from the left of centre (see Sheet traps).

Model match: olive body tiles use `77855F` base / `8D9A74` light / `586546` dark (tile mean 116.1-118.1); hood, fascia, wings, quarter panels and tailgate bars share the same 3 olive bands. Cream hardtop `C4BDA6` uses cream_lt `D6CFB8` / base `C4BDA6` / cream_dk `A69E8A` (roof tile mean 175.4, brightest tile); weathered steel `7C7A70` / `9A978A` / `5C5A52` is only on the bumpers; khaki rims and the spare use `8E8A76` (5 dark slots, small highlights); dark rubber `5E5A52` / `7A756C` / `4A4640` is on the pillars, headers, belt trims, handles, snorkel, rack, arches, mudflaps, fuel cap and tyres (tyre mean 89.8, darkest tile `Snorkel_Head` mean 85.6); mirrors and grille slats use dark trim `6A6258` / `857C6E` / `504A42`; glass is muted grey-green `7C8A88` with lighter/darker bands; tail light prisms are ochre `B58A46` upper and brick `8E4638` lower; front/rear signals are ochre `B58A46`; grille `6B655C`; plates are `C8BCA2` with a 2 px border and two bolt dots only; roll bag is dark olive-brown `6E6557` with darker straps; jerry cans are rust red `A2543F` with cap and handle; primer `#8C8578` and rust `#9A5636` hard-edged chips sit at the arch lips, sill, door bottoms, hood and tailgate (no full-width rust band). Tile template: 3 flat horizontal value bands per tile, no diagonal wedges, no per-tile ink frames, no lettering/hatching/blobs/cracks/smear/`_filler`. Raised geometry carries the form: chamfered hood/fascia/roof, 6 dark pillars + 2 belt trims + 2 window headers forming real window openings, 6 raised door seam strips, 4 door handles + tailgate handle, 2 mirrors on arms, left A-pillar snorkel (pipe + head + base), 6-slat dark grille with 6 bars, 2 round headlights in dark bezels, 2 detail front turn signals + 2 detail rear signals, steel bumpers front/rear, 4-bar tailgate frame around the tall rear window, 2 corner outer panels + 2 corner posts + 2 corner headers around the 2 narrow rear corner windows, 2 tail light prisms (ochre upper, red lower), rear spare tyre (z 2.45..2.56) + khaki spare rim (z 2.56..2.60) + mount, 2 blank plates, 4 squared arch flare sets (top bar + 2 legs each), 4 axle mounts, 4 mudflaps, 4 khaki 5-slot rims, 4 tyres, dark roof rack basket (2 rails, 4 cross bars, 4 legs), 1 roll bag and 2 red jerry cans. `Turn_Signal_L/R` and `Rear_Signal_L/R` are the 4 detail parts (0.03 m thick, max dimension <= 0.20 m); all other hull rows have min dimension >= 0.032 m. The 8 glass panes are separate real panes outside the hull.

## Size, grid, origin

- W × D × H: 2.05 × 5.20 × 2.32 m (header = part-table bounds = collision box = Done-when bounds).
- Height **2.32 m** to the top of the jerry cans on the roof rack; width **2.05 m** across the mirrors; depth **5.20 m** from the front bumper/plate z -2.60 to the rear spare rim z 2.60. Sheet length is about 4.6 m; the game vehicle contract 5.20 × 2.05 m is kept, with height 2.32 m (roof rack cargo top; audit R07 contract height 2.28 m, +1.8% within the 10% tolerance).
- Origin: ground centre, front -Z (+Y up; Blender front +Y). Root node `TrailSuv_Root` at scale 1, rotation 0. No road grid footprint (vehicle). Table positions are model-space rest metres.
- **Nodes (9):** `TrailSuv_Root` (only empty), child meshes `TrailSuv_Paint`, `TrailSuv_ink`, `TrailSuv_Glass`, `TrailSuv_TailLight`, `wheel_FL`, `wheel_FR`, `wheel_RL`, `wheel_RR`. **4 materials / 8 draws:** `TrailSuv_ink` (`ink`), `TrailSuv_Paint` (`mat_trail-suv`), `TrailSuv_Glass` (`mat_trail-suv_glass`), `TrailSuv_TailLight` (`mat_trail-suv_taillight`) and 4 wheel meshes (`mat_trail-suv`), 1 draw each. Glass and tail lights are real separate meshes so `web/game.js` clears the glass for the seated driver and lights the tail lights for brake glow. The 4 wheels are real meshes named `wheel_FL/FR/RL/RR` attached at the hub origins: `wheel_FL` (-0.82, 0.40, -1.70), `wheel_FR` (0.82, 0.40, -1.70), `wheel_RL` (-0.82, 0.40, 1.30), `wheel_RR` (0.82, 0.40, 1.30); wheel radius 0.40 m (Ø0.80), track 1.64 m, wheelbase 3.00 m, front overhang 0.90 m, rear overhang 1.30 m. Wheel node origins are the hub centres; tyre and rim vertices are local to the hub so `addGlbWheel` spins and steers them. Wheel parts are not in the ink hull; a dark comic ink ring is painted in the tyre tile and 5 slot wedges in the rim tile. There are no wheel empties.
- **Rider seat fit:** the committed game rider offset for `trail` is `[-0.38, 0.28, -0.93]` (driver hip point x -0.38, y 0.78, z -0.93; left-hand drive; `CAT_OF.trail = 'suv'` so glass opacity is 0.55, as recorded by the real-game probe). The offset is unchanged: the model was re-laid around it. **Headroom:** the seated driver cap centre is at y 1.601 with the cap top at y 1.665; the roof underside is y 1.78, the windshield and front side pane tops are y 1.78 and 1.76 and the rear window top is y 1.76, so the cap centre clears the roof underside by 0.179 m (cap top clears it by 0.115 m) and sees glass first from the front, side and rear. **Windshield clearance:** the windshield is 13.6° raked (0.16 m over 0.66 m; front face zf_bottom -1.50, zf_top -1.34, back face -1.45 / -1.29, thick 0.05; pane y 1.12..1.78); the cap centre (probe: x -0.399, y 1.601, z -1.051) is 0.334 m behind the windshield front face along z (0.325 m perpendicular to the pane) and the cap front (z -1.225 at y 1.57) is 0.116 m clear of the back face (real-game probe log `renders/trail-suv/trail_suv_glass_probe.log`; probe rule `minGap >= 0.10`). No seat geometry is built because it would sit inside the closed body shell.
- Tall boxy cabin layout: lower body 1.72 m wide (`x ±0.86`); pillars, belt trim and headers reach x ±0.915; side panes sit at x ±0.855..0.895, so `Pillar_A`, `Pillar_B`, `Pillar_D` and the belt trim sit 2 cm outboard of the glass (0.07 m thick, x ±0.845..0.915 for the side bars). Roof 1.80 m wide, y 1.78..1.90, z -1.33..2.25 (12-sided rounded plan, rings at z -1.33 / 0.46 / 2.25; the middle ring at z 0.46 sits above the mid pane span) plus `Roof_Rear` rear header, x ±0.90, y 1.78..1.86, z 2.25..2.41. Squared arch flares reach x ±0.975; mirrors reach x ±1.025 at z -1.42..-1.34; bumpers 1.88 m wide; roof underside y 1.78 with rack legs at z 0.16 / 2.14, rails z 0.10..2.20 at y 1.94..2.02, roll bag z 1.00..2.10 top y 2.27, jerry cans z 0.12..0.48 top y 2.32. Cabin front: windshield front face z -1.50 bottom / -1.34 top (back face -1.45 / -1.29; 13.6° rake), cowl z -1.74..-1.54, hood z -2.36..-1.42, front wings z -2.36..-1.56, `Pillar_A` z -1.50..-1.22 (outer face x ±0.915, inner edge x ±0.72 meets the windshield edge), front side panes `Glass_Front_L/R` are `pane` prisms raked on the front edge (zf_bottom -1.38, zf_top -1.22, rear edge z -0.45, y 1.12..1.76, 24 tris each) matching the pillar back face. Side glazing: front pane z -1.38..-0.45, `Pillar_B` z -0.45..-0.35, mid pane z -0.35..2.01 (y 1.12..1.76), `Pillar_D` z 2.01..2.05, rear quarter `Quarter_Panel` z 2.05..2.30; axles at z -1.70 / +1.30.

## Parts (painted meshes: TrailSuv_Paint, TrailSuv_Glass, TrailSuv_TailLight, wheel_FL/FR/RL/RR; one atlas; hull rule in Ink)

### TrailSuv_Paint

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| Lower_Body | lower body shell, bevelled rrect prism with painted door seams + crease | 1.72 × 0.6 × 4.82 | 0, 0.72, 0 | #77855F | 144 | hull |
| Hood | hood panel, chamfered | 1.54 × 0.1 × 0.94 | 0, 1.15, -1.89 | #77855F | 60 | hull |
| Front_Fascia | front fascia, chamfered | 1.68 × 0.52 × 0.12 | 0, 0.84, -2.4 | #77855F | 56 | hull |
| Front_Wing_L | front wing top rail beside the hood | 0.12 × 0.1 × 0.8 | -0.8, 1.07, -1.96 | #77855F | 12 | hull |
| Front_Wing_R | front wing top rail beside the hood | 0.12 × 0.1 × 0.8 | 0.8, 1.07, -1.96 | #77855F | 12 | hull |
| Cowl | cowl panel | 1.56 × 0.1 × 0.2 | 0, 1.15, -1.64 | #6A6258 | 24 | hull |
| Roof | flat cream hardtop roof, rounded long plan, chamfered | 1.8 × 0.12 × 3.58 | 0, 1.84, 0.46 | #C4BDA6 | 72 | hull |
| Roof_Rear | flat cream hardtop roof, rounded long plan, chamfered | 1.8 × 0.08 × 0.16 | 0, 1.82, 2.33 | #C4BDA6 | 48 | hull |
| Pillar_A_L | dark window pillar / frame post / header bar | 0.195 × 0.68 × 0.28 | -0.8175, 1.44, -1.36 | #5E5A52 | 12 | hull |
| Pillar_A_R | dark window pillar / frame post / header bar | 0.195 × 0.68 × 0.28 | 0.8175, 1.44, -1.36 | #5E5A52 | 12 | hull |
| Pillar_B_L | dark window pillar / frame post / header bar | 0.07 × 0.68 × 0.1 | -0.88, 1.44, -0.4 | #5E5A52 | 12 | hull |
| Pillar_B_R | dark window pillar / frame post / header bar | 0.07 × 0.68 × 0.1 | 0.88, 1.44, -0.4 | #5E5A52 | 12 | hull |
| Pillar_D_L | dark window pillar / frame post / header bar | 0.07 × 0.7 × 0.04 | -0.88, 1.45, 2.03 | #5E5A52 | 12 | hull |
| Pillar_D_R | dark window pillar / frame post / header bar | 0.07 × 0.7 × 0.04 | 0.88, 1.45, 2.03 | #5E5A52 | 12 | hull |
| Quarter_Panel_L | olive quarter panel / corner outer panel | 0.07 × 0.82 × 0.25 | -0.88, 1.39, 2.175 | #77855F | 12 | hull |
| Quarter_Panel_R | olive quarter panel / corner outer panel | 0.07 × 0.82 × 0.25 | 0.88, 1.39, 2.175 | #77855F | 12 | hull |
| Window_Header_L | dark window pillar / frame post / header bar | 0.07 × 0.06 × 3.74 | -0.88, 1.77, 0.54 | #5E5A52 | 12 | hull |
| Window_Header_R | dark window pillar / frame post / header bar | 0.07 × 0.06 × 3.74 | 0.88, 1.77, 0.54 | #5E5A52 | 12 | hull |
| Belt_Trim_L | thin side belt trim strip | 0.07 × 0.08 × 3.68 | -0.88, 1.06, 0.46 | #6A6258 | 12 | hull |
| Belt_Trim_R | thin side belt trim strip | 0.07 × 0.08 × 3.68 | 0.88, 1.06, 0.46 | #6A6258 | 12 | hull |
| Door_Seam_A_L | raised door shut line strip | 0.05 × 0.56 × 0.04 | -0.875, 0.72, -0.84 | #6A6258 | 12 | hull |
| Door_Seam_A_R | raised door shut line strip | 0.05 × 0.56 × 0.04 | 0.875, 0.72, -0.84 | #6A6258 | 12 | hull |
| Door_Seam_B_L | raised door shut line strip | 0.05 × 0.56 × 0.04 | -0.875, 0.72, -0.4 | #6A6258 | 12 | hull |
| Door_Seam_B_R | raised door shut line strip | 0.05 × 0.56 × 0.04 | 0.875, 0.72, -0.4 | #6A6258 | 12 | hull |
| Door_Seam_C_L | raised door shut line strip | 0.05 × 0.56 × 0.04 | -0.875, 0.72, 1.22 | #6A6258 | 12 | hull |
| Door_Seam_C_R | raised door shut line strip | 0.05 × 0.56 × 0.04 | 0.875, 0.72, 1.22 | #6A6258 | 12 | hull |
| Door_Handle_FL | black door / tailgate handle | 0.05 × 0.04 × 0.16 | -0.885, 0.96, -0.56 | #5E5A52 | 12 | hull |
| Door_Handle_FR | black door / tailgate handle | 0.05 × 0.04 × 0.16 | 0.885, 0.96, -0.56 | #5E5A52 | 12 | hull |
| Door_Handle_RL | black door / tailgate handle | 0.05 × 0.04 × 0.16 | -0.885, 0.96, 0.66 | #5E5A52 | 12 | hull |
| Door_Handle_RR | black door / tailgate handle | 0.05 × 0.04 × 0.16 | 0.885, 0.96, 0.66 | #5E5A52 | 12 | hull |
| Mirror_L | rectangular mirror housing | 0.1 × 0.12 × 0.08 | -0.975, 1.3, -1.38 | #6A6258 | 12 | hull |
| Mirror_R | rectangular mirror housing | 0.1 × 0.12 × 0.08 | 0.975, 1.3, -1.38 | #6A6258 | 12 | hull |
| Mirror_Arm_L | mirror arm | 0.14 × 0.04 × 0.04 | -0.86, 1.28, -1.38 | #6A6258 | 16 | hull |
| Mirror_Arm_R | mirror arm | 0.14 × 0.04 × 0.04 | 0.86, 1.28, -1.38 | #6A6258 | 16 | hull |
| Fuel_Cap | round fuel filler cap | 0.04 × 0.14 × 0.14 | -0.875, 0.94, 1.48 | #5E5A52 | 12 | hull |
| Snorkel_Pipe | left A-pillar snorkel pipe / base | 0.09 × 0.92 × 0.1 | -0.935, 1.44, -1.48 | #5E5A52 | 12 | hull |
| Snorkel_Head | snorkel head | 0.12 × 0.12 × 0.24 | -0.935, 1.96, -1.5 | #5E5A52 | 12 | hull |
| Snorkel_Base | left A-pillar snorkel pipe / base | 0.2 × 0.1 × 0.12 | -0.86, 1.07, -1.54 | #5E5A52 | 12 | hull |
| Bumper_Front | weathered steel bumper beam | 1.88 × 0.2 × 0.16 | 0, 0.56, -2.51 | #7C7A70 | 64 | hull |
| Grille | 6-slat dark grille panel, chamfered | 0.76 × 0.3 × 0.06 | 0, 0.86, -2.44 | #6B655C | 40 | hull |
| Grille_Slat_1 | horizontal dark grille bar | 0.66 × 0.033 × 0.045 | 0, 0.74, -2.475 | #6A6258 | 12 | hull |
| Grille_Slat_2 | horizontal dark grille bar | 0.66 × 0.033 × 0.045 | 0, 0.788, -2.475 | #6A6258 | 12 | hull |
| Grille_Slat_3 | horizontal dark grille bar | 0.66 × 0.033 × 0.045 | 0, 0.836, -2.475 | #6A6258 | 12 | hull |
| Grille_Slat_4 | horizontal dark grille bar | 0.66 × 0.033 × 0.045 | 0, 0.884, -2.475 | #6A6258 | 12 | hull |
| Grille_Slat_5 | horizontal dark grille bar | 0.66 × 0.033 × 0.045 | 0, 0.932, -2.475 | #6A6258 | 12 | hull |
| Grille_Slat_6 | horizontal dark grille bar | 0.66 × 0.033 × 0.045 | 0, 0.98, -2.475 | #6A6258 | 12 | hull |
| Headlight_L | round cream headlight in dark bezel | 0.34 × 0.34 × 0.06 | -0.63, 0.87, -2.455 | #C8BCA2 | 44 | hull |
| Headlight_R | round cream headlight in dark bezel | 0.34 × 0.34 × 0.06 | 0.63, 0.87, -2.455 | #C8BCA2 | 44 | hull |
| Turn_Signal_L | amber turn signal lens | 0.1 × 0.09 × 0.03 | -0.8, 0.56, -2.585 | #B58A46 | 12 | detail |
| Turn_Signal_R | amber turn signal lens | 0.1 × 0.09 × 0.03 | 0.8, 0.56, -2.585 | #B58A46 | 12 | detail |
| License_Plate_Front | blank plate, 2 px border + 2 bolt dots | 0.34 × 0.14 × 0.04 | 0.1, 0.52, -2.58 | #C8BCA2 | 12 | hull |
| Tailgate_Lower | tailgate frame bar around rear window opening | 1.72 × 0.1 × 0.1 | 0, 1.05, 2.36 | #77855F | 48 | hull |
| Tailgate_Top | tailgate frame bar around rear window opening | 1.72 × 0.06 × 0.1 | 0, 1.79, 2.36 | #77855F | 48 | hull |
| Tailgate_L | tailgate frame bar around rear window opening | 0.1 × 0.66 × 0.1 | -0.51, 1.43, 2.36 | #77855F | 48 | hull |
| Tailgate_R | tailgate frame bar around rear window opening | 0.1 × 0.66 × 0.1 | 0.51, 1.43, 2.36 | #77855F | 48 | hull |
| Corner_Post_L | dark window pillar / frame post / header bar | 0.05 × 0.7 × 0.1 | -0.585, 1.45, 2.36 | #5E5A52 | 12 | hull |
| Corner_Post_R | dark window pillar / frame post / header bar | 0.05 × 0.7 × 0.1 | 0.585, 1.45, 2.36 | #5E5A52 | 12 | hull |
| Corner_Outer_L | olive quarter panel / corner outer panel | 0.11 × 0.72 × 0.1 | -0.845, 1.46, 2.36 | #77855F | 12 | hull |
| Corner_Outer_R | olive quarter panel / corner outer panel | 0.11 × 0.72 × 0.1 | 0.845, 1.46, 2.36 | #77855F | 12 | hull |
| Corner_Header_L | dark window pillar / frame post / header bar | 0.2 × 0.06 × 0.1 | -0.7, 1.75, 2.36 | #5E5A52 | 12 | hull |
| Corner_Header_R | dark window pillar / frame post / header bar | 0.2 × 0.06 × 0.1 | 0.7, 1.75, 2.36 | #5E5A52 | 12 | hull |
| Tailgate_Handle | black door / tailgate handle | 0.24 × 0.04 × 0.05 | -0.56, 1.05, 2.43 | #5E5A52 | 12 | hull |
| Rear_Signal_L | amber turn signal lens | 0.1 × 0.08 × 0.03 | -0.7, 0.5, 2.545 | #B58A46 | 12 | detail |
| Rear_Signal_R | amber turn signal lens | 0.1 × 0.08 × 0.03 | 0.7, 0.5, 2.545 | #B58A46 | 12 | detail |
| Spare_Tyre | rear-mounted spare tyre, 16-sided ring | 0.72 × 0.72 × 0.11 | 0.08, 0.98, 2.505 | #5E5A52 | 64 | hull |
| Spare_Rim | rear spare khaki 5-slot steel rim, 16-sided | 0.4 × 0.4 × 0.04 | 0.08, 0.98, 2.58 | #8E8A76 | 64 | hull |
| Spare_Mount | axle carrier / spare mount, octagonal | 0.18 × 0.16 × 0.1 | 0.08, 0.94, 2.41 | #6A6258 | 12 | hull |
| Rear_Plate | blank plate, 2 px border + 2 bolt dots | 0.34 × 0.15 × 0.04 | 0, 0.5, 2.545 | #C8BCA2 | 12 | hull |
| Bumper_Rear | weathered steel bumper beam | 1.88 × 0.18 × 0.14 | 0, 0.47, 2.46 | #7C7A70 | 64 | hull |
| Tow_Hook_Rear | rear tow point, box | 0.1 × 0.1 × 0.1 | -0.44, 0.38, 2.55 | #6A6258 | 12 | hull |
| Rack_Rail_L | dark roof rack basket rail / cross bar / leg | 0.06 × 0.08 × 2.1 | -0.78, 1.98, 1.15 | #5E5A52 | 12 | hull |
| Rack_Rail_R | dark roof rack basket rail / cross bar / leg | 0.06 × 0.08 × 2.1 | 0.78, 1.98, 1.15 | #5E5A52 | 12 | hull |
| Rack_Cross_1 | dark roof rack basket rail / cross bar / leg | 1.56 × 0.05 × 0.06 | 0, 1.955, 0.16 | #5E5A52 | 12 | hull |
| Rack_Cross_2 | dark roof rack basket rail / cross bar / leg | 1.56 × 0.05 × 0.06 | 0, 1.955, 0.82 | #5E5A52 | 12 | hull |
| Rack_Cross_3 | dark roof rack basket rail / cross bar / leg | 1.56 × 0.05 × 0.06 | 0, 1.955, 1.48 | #5E5A52 | 12 | hull |
| Rack_Cross_4 | dark roof rack basket rail / cross bar / leg | 1.56 × 0.05 × 0.06 | 0, 1.955, 2.14 | #5E5A52 | 12 | hull |
| Rack_Leg_FL | dark roof rack basket rail / cross bar / leg | 0.06 × 0.07 × 0.08 | -0.7, 1.935, 0.16 | #5E5A52 | 12 | hull |
| Rack_Leg_FR | dark roof rack basket rail / cross bar / leg | 0.06 × 0.07 × 0.08 | 0.7, 1.935, 0.16 | #5E5A52 | 12 | hull |
| Rack_Leg_RL | dark roof rack basket rail / cross bar / leg | 0.06 × 0.07 × 0.08 | -0.7, 1.935, 2.14 | #5E5A52 | 12 | hull |
| Rack_Leg_RR | dark roof rack basket rail / cross bar / leg | 0.06 × 0.07 × 0.08 | 0.7, 1.935, 2.14 | #5E5A52 | 12 | hull |
| Cargo_Roll | dark striped roll bag, chamfered | 0.52 × 0.28 × 1.1 | 0, 2.13, 1.55 | #6E6557 | 32 | hull |
| Jerry_Can_1 | rust-red jerry can, chamfered with cap + handle | 0.22 × 0.34 × 0.36 | 0.3, 2.15, 0.3 | #A2543F | 32 | hull |
| Jerry_Can_2 | rust-red jerry can, chamfered with cap + handle | 0.22 × 0.34 × 0.36 | 0.54, 2.15, 0.3 | #A2543F | 32 | hull |
| Arch_Top_FL | squared dark wheel-arch flare bar | 0.14 × 0.1 × 0.96 | -0.905, 0.9, -1.7 | #5E5A52 | 12 | hull |
| Arch_Top_FR | squared dark wheel-arch flare bar | 0.14 × 0.1 × 0.96 | 0.905, 0.9, -1.7 | #5E5A52 | 12 | hull |
| Arch_Top_RL | squared dark wheel-arch flare bar | 0.14 × 0.1 × 0.96 | -0.905, 0.9, 1.3 | #5E5A52 | 12 | hull |
| Arch_Top_RR | squared dark wheel-arch flare bar | 0.14 × 0.1 × 0.96 | 0.905, 0.9, 1.3 | #5E5A52 | 12 | hull |
| Arch_LegF_FL | squared dark wheel-arch flare bar | 0.14 × 0.48 × 0.1 | -0.905, 0.62, -2.19 | #5E5A52 | 12 | hull |
| Arch_LegF_FR | squared dark wheel-arch flare bar | 0.14 × 0.48 × 0.1 | 0.905, 0.62, -2.19 | #5E5A52 | 12 | hull |
| Arch_LegR_FL | squared dark wheel-arch flare bar | 0.14 × 0.48 × 0.1 | -0.905, 0.62, -1.21 | #5E5A52 | 12 | hull |
| Arch_LegR_FR | squared dark wheel-arch flare bar | 0.14 × 0.48 × 0.1 | 0.905, 0.62, -1.21 | #5E5A52 | 12 | hull |
| Arch_LegF_RL | squared dark wheel-arch flare bar | 0.14 × 0.48 × 0.1 | -0.905, 0.62, 0.81 | #5E5A52 | 12 | hull |
| Arch_LegF_RR | squared dark wheel-arch flare bar | 0.14 × 0.48 × 0.1 | 0.905, 0.62, 0.81 | #5E5A52 | 12 | hull |
| Arch_LegR_RL | squared dark wheel-arch flare bar | 0.14 × 0.48 × 0.1 | -0.905, 0.62, 1.79 | #5E5A52 | 12 | hull |
| Arch_LegR_RR | squared dark wheel-arch flare bar | 0.14 × 0.48 × 0.1 | 0.905, 0.62, 1.79 | #5E5A52 | 12 | hull |
| Axle_Mount_FL | axle carrier / spare mount, octagonal | 0.12 × 0.16 × 0.16 | -0.72, 0.4, -1.7 | #6A6258 | 44 | hull |
| Axle_Mount_FR | axle carrier / spare mount, octagonal | 0.12 × 0.16 × 0.16 | 0.72, 0.4, -1.7 | #6A6258 | 44 | hull |
| Axle_Mount_RL | axle carrier / spare mount, octagonal | 0.12 × 0.16 × 0.16 | -0.72, 0.4, 1.3 | #6A6258 | 44 | hull |
| Axle_Mount_RR | axle carrier / spare mount, octagonal | 0.12 × 0.16 × 0.16 | 0.72, 0.4, 1.3 | #6A6258 | 44 | hull |
| Mudflap_FL | mudflap | 0.26 × 0.28 × 0.06 | -0.82, 0.3, -1.21 | #5E5A52 | 12 | hull |
| Mudflap_FR | mudflap | 0.26 × 0.28 × 0.06 | 0.82, 0.3, -1.21 | #5E5A52 | 12 | hull |
| Mudflap_RL | mudflap | 0.26 × 0.28 × 0.06 | -0.82, 0.3, 1.79 | #5E5A52 | 12 | hull |
| Mudflap_RR | mudflap | 0.26 × 0.28 × 0.06 | 0.82, 0.3, 1.79 | #5E5A52 | 12 | hull |

### TrailSuv_Glass

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| Windshield | raked windshield pane (Glass mesh) | 1.44 × 0.66 × 0.21 | 0, 1.45, -1.395 | #7C8A88 | 12 | glass |
| Glass_Front_L | side window pane (Glass mesh) | 0.04 × 0.64 × 0.93 | -0.875, 1.44, -0.915 | #7C8A88 | 24 | glass |
| Glass_Front_R | side window pane (Glass mesh) | 0.04 × 0.64 × 0.93 | 0.875, 1.44, -0.915 | #7C8A88 | 24 | glass |
| Glass_Mid_L | side window pane (Glass mesh) | 0.04 × 0.64 × 2.36 | -0.875, 1.44, 0.83 | #7C8A88 | 24 | glass |
| Glass_Mid_R | side window pane (Glass mesh) | 0.04 × 0.64 × 2.36 | 0.875, 1.44, 0.83 | #7C8A88 | 24 | glass |
| Glass_Corner_L | rear window / corner pane in the frame opening (Glass mesh) | 0.17 × 0.62 × 0.04 | -0.7, 1.41, 2.39 | #7C8A88 | 24 | glass |
| Glass_Corner_R | rear window / corner pane in the frame opening (Glass mesh) | 0.17 × 0.62 × 0.04 | 0.7, 1.41, 2.39 | #7C8A88 | 24 | glass |
| Glass_Rear | rear window / corner pane in the frame opening (Glass mesh) | 0.92 × 0.66 × 0.04 | 0, 1.43, 2.39 | #7C8A88 | 24 | glass |

### TrailSuv_TailLight

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| Tail_Light_L | tail light prism, amber upper + red lower | 0.1 × 0.36 × 0.06 | -0.82, 0.86, 2.43 | #8E4638 | 12 | hull |
| Tail_Light_R | tail light prism, amber upper + red lower | 0.1 × 0.36 × 0.06 | 0.82, 0.86, 2.43 | #8E4638 | 12 | hull |

### wheel_FL

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| Tyre_FL | tyre, 36-segment ring, dark ink ring in tile | 0.28 × 0.8 × 0.8 | -0.82, 0.4, -1.7 | #5E5A52 | 252 | wheel |
| Rim_FL | khaki 5-slot steel wheel rim, 16-sided | 0.08 × 0.42 × 0.42 | -0.945, 0.4, -1.7 | #8E8A76 | 128 | wheel |

### wheel_FR

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| Tyre_FR | tyre, 36-segment ring, dark ink ring in tile | 0.28 × 0.8 × 0.8 | 0.82, 0.4, -1.7 | #5E5A52 | 252 | wheel |
| Rim_FR | khaki 5-slot steel wheel rim, 16-sided | 0.08 × 0.42 × 0.42 | 0.945, 0.4, -1.7 | #8E8A76 | 128 | wheel |

### wheel_RL

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| Tyre_RL | tyre, 36-segment ring, dark ink ring in tile | 0.28 × 0.8 × 0.8 | -0.82, 0.4, 1.3 | #5E5A52 | 252 | wheel |
| Rim_RL | khaki 5-slot steel wheel rim, 16-sided | 0.08 × 0.42 × 0.42 | -0.945, 0.4, 1.3 | #8E8A76 | 128 | wheel |

### wheel_RR

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| Tyre_RR | tyre, 36-segment ring, dark ink ring in tile | 0.28 × 0.8 × 0.8 | 0.82, 0.4, 1.3 | #5E5A52 | 252 | wheel |
| Rim_RR | khaki 5-slot steel wheel rim, 16-sided | 0.08 × 0.42 × 0.42 | 0.945, 0.4, 1.3 | #8E8A76 | 128 | wheel |

## Ink (all hulled parts, class thickness 0.014 m)

- **Ink mesh:** `TrailSuv_ink`
- Solidify 0.014 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Ink thickness from the `models/STYLE_BLENDER.md` Vehicles row (0.014 m). Displacement is clamped to 2.5 × 0.014 = 0.035 m (0 clamped) and ink vertices sourced at or above ground are clamped to y >= 0 (0 grounded); measured max displacement 0.0264 m. Inner faces are deleted after Solidify; output has 2184 tris (same as the 101 hull rows).
- **Hull manifest:** 101 hull, 4 detail parts (121 rows). Hull: Lower_Body, Hood, Front_Fascia, Front_Wing_L, Front_Wing_R, Cowl, Roof, Roof_Rear, Pillar_A_L, Pillar_A_R, Pillar_B_L, Pillar_B_R, Pillar_D_L, Pillar_D_R, Quarter_Panel_L, Quarter_Panel_R, Window_Header_L, Window_Header_R, Belt_Trim_L, Belt_Trim_R, Door_Seam_A_L, Door_Seam_A_R, Door_Seam_B_L, Door_Seam_B_R, Door_Seam_C_L, Door_Seam_C_R, Door_Handle_FL, Door_Handle_FR, Door_Handle_RL, Door_Handle_RR, Mirror_L, Mirror_R, Mirror_Arm_L, Mirror_Arm_R, Fuel_Cap, Snorkel_Pipe, Snorkel_Head, Snorkel_Base, Bumper_Front, Grille, Grille_Slat_1, Grille_Slat_2, Grille_Slat_3, Grille_Slat_4, Grille_Slat_5, Grille_Slat_6, Headlight_L, Headlight_R, License_Plate_Front, Tailgate_Lower, Tailgate_Top, Tailgate_L, Tailgate_R, Corner_Post_L, Corner_Post_R, Corner_Outer_L, Corner_Outer_R, Corner_Header_L, Corner_Header_R, Tailgate_Handle, Tail_Light_L, Tail_Light_R, Spare_Tyre, Spare_Rim, Spare_Mount, Rear_Plate, Bumper_Rear, Tow_Hook_Rear, Rack_Rail_L, Rack_Rail_R, Rack_Cross_1, Rack_Cross_2, Rack_Cross_3, Rack_Cross_4, Rack_Leg_FL, Rack_Leg_FR, Rack_Leg_RL, Rack_Leg_RR, Cargo_Roll, Jerry_Can_1, Jerry_Can_2, Arch_Top_FL, Arch_Top_FR, Arch_Top_RL, Arch_Top_RR, Arch_LegF_FL, Arch_LegF_FR, Arch_LegR_FL, Arch_LegR_FR, Arch_LegF_RL, Arch_LegF_RR, Arch_LegR_RL, Arch_LegR_RR, Axle_Mount_FL, Axle_Mount_FR, Axle_Mount_RL, Axle_Mount_RR, Mudflap_FL, Mudflap_FR, Mudflap_RL, Mudflap_RR. Detail: Turn_Signal_L, Turn_Signal_R, Rear_Signal_L, Rear_Signal_R.
- The 8 wheel rows (`Tyre_FL/FR/RL/RR`, `Rim_FL/FR/RL/RR`) are separate spinning wheel meshes and the 8 glass rows (`Windshield`, `Glass_Front_L/R`, `Glass_Mid_L/R`, `Glass_Corner_L/R`, `Glass_Rear`) are `TrailSuv_Glass` panes; both carry **no ink hull** (`Hull` column `wheel` / `glass`), so no ink box covers any window. The tailgate is four hull frame parts (`Tailgate_Lower`, `Tailgate_Top`, `Tailgate_L`, `Tailgate_R`) around a real 0.92 × 0.66 m rear window opening (x ±0.46, y 1.10..1.76); `Glass_Rear` sits in that opening at z 2.37..2.41 (0.04 m thick, flush with the tailgate frame rear face), so the pane reads as a window from the back and there is no solid panel behind it. Each rear corner window is a real opening between `Corner_Post`, `Corner_Outer`, `Corner_Header` and `Tailgate_Lower/Top` with `Glass_Corner_L/R` (0.17 × 0.62 m, y 1.10..1.72) at z 2.37..2.41. Side windows are real openings between the pillars, belt trim and window headers, with the 4 side panes at x ±0.855..0.895 (pillars 2 cm outboard, x ±0.845..0.915); the front panes are raked `pane` prisms that follow the A-pillar back face. Each glass row matches exactly one welded GLB glass pane (AABB ±0.03 m, equal Tris, 1:1: 12 + 24 + 24 + 24 + 24 + 24 + 24 + 24 = 180). They are excluded from the 2184 ink triangles. The exported GLB is checked by `precheck_layout.py`: 0 ink vertices inside any pane AABB and glass 1:1 rows out of the hull.
- Hull rule: every `hull` row has min dimension >= 0.032 m (2 × 0.014 m ink + 0.004 m painted core). `detail` rows are only sub-threshold small parts (max dimension <= 0.20 m) left as painted detail on their carrier.
- Ink material `ink`: base `#2A1C14`, roughness 1.0, metallic 0, specular 0, emission 0, alpha 1, backface culling ON, unused UV `HullPart` collapsed to (0, 0), no `COLOR_0`; one merged shell over the 101 hull parts (2184 tris).
- Painted meshes: `TrailSuv_Paint` 103 parts / 2208 tris (`mat_trail-suv`); `TrailSuv_Glass` 8 parts / 180 tris (`mat_trail-suv_glass`); `TrailSuv_TailLight` 2 parts / 24 tris (`mat_trail-suv_taillight`); `wheel_FL/FR/RL/RR` 2 parts / 380 tris each (`mat_trail-suv`). Total paint triangles 3932. All share one 1024 px sRGB atlas (`models/trail-suv/trail-suv-paint.png`, 12910 bytes, 121 square tiles, used height 982 px, 3 clean horizontal value bands per tile, crisp seams/hardware/rust chips, no diagonal wedges, no per-tile ink frames, no lettering/hatching/blobs/cracks/smear/`_filler`). Vertex colour `Col` (Byte Color, Face Corner) is set on every painted mesh from the face normal: light (1.00, 1.00, 1.00) for d >= 0.20, mid (0.80, 0.75, 0.68) for -0.25 <= d < 0.20, dark (0.56, 0.46, 0.38) for d < -0.25, d = dot(face normal, normalize(0.4, 0.5, 0.75)) (3 steps on the body and wheel meshes; glass and tail light panes fall in 2 of the 3 bands).
- Atlas luma: saved PNG PIL `convert("L")` min 50 (floor 44+), Rec.709 min 49.76 (floor 40+), whole-atlas mean Rec.709 105.76 (target 105-115; PIL `convert("L")` mean 105.38), pixels 80-160 75.9% (target >= 60%), < 80 18.8% (target <= 20%), > 160 5.3% (target <= 12%). Darkest tile `Snorkel_Head` mean 85.6 (target >= 85), p10 70.4 / p90 117.4; olive tiles mean 116.1-118.1 (target 110-122); brightest tile `Roof` mean 175.4. No near-black pixels.
- Painted materials `mat_trail-suv`, `mat_trail-suv_glass`, `mat_trail-suv_taillight`: one base-colour atlas only, roughness 0.95, metallic 0, Specular IOR Level 0.10 (GLB `KHR_materials_specular` specularFactor 0.2), backface culling ON (single-sided), no normal/roughness/metallic maps, alpha 1.0. Material names include `glass` and `taillight` for the game hooks; `mat_trail-suv_glass` is opaque in the GLB and the committed game sets its opacity to 0.55 for `trail` (`CAT_OF.trail = 'suv'`) in `web/game.js` at load.

## Collision and use

- Collision box: x -1.025..1.025, y 0.00..2.32, z -2.60..2.60 m — matches Bounds and part-table AABB.
- Game collision: no mesh-derived collider for player rides; the rig uses the vehicle box/capsule footprint (2.05 × 5.20 m, height 2.32 m) and a single ground contact. Nothing invisible beyond the bumpers/spare.
- Player use: drivable trail-suv (`trail` type; play key Shift+Digit4, plain 4 is pickup; `model_pack.js` maps `trail: 'trail-suv'`). Game hooks work with the merged game without a web PR: `mat_trail-suv_glass` matches `glass` (seated driver visible through tinted glazing), `mat_trail-suv_taillight` matches `taillight` (brake light glow feeds `brakeLightMats`), and `wheel_FL/FR/RL/RR` are real mesh children at the hub origins (spin and steer). The model uses the vehicle hook waiver (4 materials / 8 draws); non-hook vehicles remain 2 materials / 3 draws. No game code is edited in this PR; local `web/game.js` and `web/weapons.js` edits stay uncommitted.

## Sheet traps

- Sheet length ≈ 4.6 m contradicts the game vehicle contract 5.20 × 2.05 m; the contract is kept, with height 2.32 m to the roof rack cargo top. Front bumper/plate reaches z -2.60 and the rear spare rim z 2.60; mirrors reach x ±1.025.
- Front plate lettering is omitted: no lettering allowed; both plates carry only a 2 px border and two corner bolt dots.
- Sheet paint swatches, hatching and styling marks are sheet chrome, not geometry; rust/primer chips are clean hard-edged paint patches on arch lips, sill, door bottoms, hood and tailgate tiles (no full-width rust band).
- Sheet spare is centred on the tailgate; the model spare sits at x +0.08 so the driver's rear glass sight line (offset left of centre) passes beside the spare and the spare ink shell stays out of the rear pane AABB. It still covers the lower-right part of the rear window from the rear view.
- Sheet reads the side sliding rear window as one long pane: built as one long `Glass_Mid_L/R` pane per side (z -0.35..2.01, 2.36 m) between `Pillar_B` (z -0.45..-0.35) and `Pillar_D` (z 2.01..2.05), followed by the olive `Quarter_Panel` z 2.05..2.30 (side glass ends 0.59 m before the body rear z 2.60).
- Sheet side vs fixed game seat: the sheet's windscreen base z -0.65 / roof front -0.49 (at 5.20 m) cannot hold with the committed `GLB_RIDER_OFFSET.trail` z -0.93. The seated cap centre sits at vehicle-local z -1.049 and the cap front at z -1.225; a windscreen base at z -0.65 would place the cap 0.36 m ahead of the glass, outside the cab, and fail the cap-to-windshield clearance rule. The model follows the fixed seat: cabin front moved forward so the windscreen back face clears the cap front by 0.116 m (rule >= 0.10 m); roof z -1.33..2.25 (2.71 m of the 5.20 body) plus `Roof_Rear` 2.25..2.41, windscreen base -1.50, roof front -1.33, side glass to 2.01, axles -1.70 / +1.30, front overhang 0.90 m. A full sheet front position needs the rider offset moved back in `web/game.js`, which is outside this model PR.
- Rear window must not be buried in a solid tailgate: the tailgate is four separate hull bars (`Tailgate_Lower/Top/L/R`) plus `Corner_Post/Outer/Header` around the real openings, with `Glass_Rear` (0.92 × 0.66, 0.04 m thick) and `Glass_Corner_L/R` (0.17 × 0.62, 0.04 m thick) at z 2.37..2.41 flush with the frame rear face; the spare tyre (z 2.45..2.56) clears the pane slab in z (no spare ink inside the pane AABB). Side glass panes sit between pillars, belt trim and headers, outside the ink hull; no solid panel is placed behind any pane.
- Glass panes (`Windshield`, 4 side panes, 2 corner panes, `Glass_Rear`) are `TrailSuv_Glass` rows excluded from the ink hull; each matches exactly one welded GLB pane 1:1 in AABB (±0.03 m) and Tris (Windshield 12, each side pane 24, each corner pane 24, rear 24; total 180 tris).
- Ink-in-pane clearance drove layout choices: cowl moved forward to z -1.74..-1.54 (ink stays ahead of the windshield pane), mirrors moved outboard to x ±0.925..1.025 at z -1.42..-1.34, front wings shortened to z -2.36..-1.56, spare moved back to z 2.45..2.56; `Window_Header_L/R` and `Corner_Header_L/R` close the glass-top slots. The exported GLB is checked: 0 ink vertices in any pane AABB.
- Tail light prisms are 0.06 m thick hull rows (above the 0.032 m hull minimum); wheel geometry is not in the ink hull (it spins) and the dark ring/slots are painted in the tyre/rim tiles. The old wheel empties and old fused 13-material build are removed.
- The two front turn signals and two rear indicators are the only detail rows (0.03 m thick, max dimension 0.10 m); all other parts are hull, glass or wheel rows.
- No interior seats: they would be hidden geometry inside the closed shell and fail the hidden-part check; the hip-point fit only needs the cab volume.

## Done when

- [ ] Bounds: x -1.025..1.025, y 0.00..2.32, z -2.60..2.60 m
- [ ] Collision box matches Bounds: x -1.025..1.025, y 0.00..2.32, z -2.60..2.60 m
- [ ] Budget: paint tris 3932 / cap 6000; ink tris 2184; total 6116 / cap 12000; draws 8 / max 8; materials 4 / max 4; atlas 1024 px; GLB < 1536 KB
- [ ] Hull manifest: 101 hull, 4 detail, 8 glass parts (121 rows) (see Ink; 8 wheel rows have no hull)
- [ ] Nodes (9): `TrailSuv_Root`, `TrailSuv_Paint`, `TrailSuv_ink`, `TrailSuv_Glass`, `TrailSuv_TailLight`, `wheel_FL`, `wheel_FR`, `wheel_RL`, `wheel_RR`; front -Z; all child nodes are meshes; wheel meshes at (-0.82, 0.40, -1.70), (0.82, 0.40, -1.70), (-0.82, 0.40, 1.30), (0.82, 0.40, 1.30), wheel radius 0.40 m; 4 materials / 8 draws (vehicle hook waiver: `mat_trail-suv_glass` has `glass`, `mat_trail-suv_taillight` has `taillight`; wheels use `mat_trail-suv`).
- [ ] GLB plain, embedded texture, no Draco/meshopt; `models/_lib/audit_model.py` class car passes 11/11 (R01-R11, R09 via scene `audit_vehicle_hook_waiver=vehicle-hooks-v1`); `tools/check_model_spec.py models/specs/trail-suv.md` PASS; `models/trail-suv/build/precheck_layout.py` PRECHECK_OK.
- [ ] Atlas luma: saved PNG PIL `convert("L")` min 50 >= 44, Rec.709 min 49.76 >= 40, whole-atlas mean Rec.709 105.76 (PIL `L` mean 105.38), 80-160 share 75.9%, <80 share 18.8%, >160 share 5.3% (darkest tile `Snorkel_Head` 85.6 / p10 70.4 / p90 117.4; olive tiles 116.1-118.1; brightest tile `Roof` 175.4); clean 3 bands; no near-black/lettering/hatching/blobs/cracks/smear/`_filler`.
- [ ] Ink hull `#2A1C14` 0.014 m, roughness 1.0, specular 0, single-sided, no `COLOR_0`, UVs zeroed; painted materials roughness 0.95, Specular IOR Level 0.10 -> GLB `KHR_materials_specular` specularFactor 0.2, doubleSided false, `Col` vertex colour + `TEXCOORD_0`; glass material name includes `glass`, tail light material name includes `taillight`.
- [ ] Renders in `renders/trail-suv/`: `trail-suv_final_{front,back,side,side_left,three_quarter,night_front}.png` (`side` = right side +x, `side_left` = left side with snorkel), probe shots `trail_suv_glass_{front,side,side_sun,side_right,rear}_390x844.png` (side = driver side close-up, side_sun = sunlit side whole vehicle, side_right = right side whole vehicle), before-fix copies in `renders/trail-suv/before_fix/`, day lineup `trail-suv_final_in_set_lineup_day_390x844.png` (trail-suv beside pickup, sedan and suv), probe script/log `trail_suv_probe.py` + `trail_suv_glass_probe.log`; built live in the open Blender 5.3.1 window on Air12_Lite (MCP, `Scene` and `Suv` kept) and new scene `TrailSuv` added.
- [ ] Real-game proof (`renders/trail-suv/trail_suv_glass_probe.log`): real `index.html` + `web/game.js`, 390x844 play mode, Shift+Digit4 -> `trail`, `modelSources['playerVehicle.trail'] = 'new:trail-suv'`, glass opacity 0.55 (`CAT_OF.trail = 'suv'`), fetched GLB URL + byte length + SHA-256 of the fetched bytes, GLB SHA recorded, 0 errors; driver visible through windshield, side windows and rear window (probe shots front, side, side_sun, side_right, rear); capped driver head, backpack and radio glass-first from the pins and all 5 rider meshes glass-first from the rear pin; 0 ink-in-front-of-glass in all pins; cap-to-windshield rule `minGap >= 0.10`: cap centre 0.334 m behind the windshield front face (0.325 m perpendicular), cap front 0.116 m clear of the back face, posed cap bounding box x -0.535..-0.288, y 1.548..1.665, z -1.225..-0.908, cap top y 1.665; 600 interior rays per pin: 486 visible / 1 ink-before / 113 paint / 0 open.
- [ ] GLB 441288 bytes, SHA-256 `52f34a9fa2210f8d705d4ad2296e6e69d20be74c48f23ad747b2272d09b5c7e4`; editable source `models/trail-suv/trail-suv.blend` (196500 bytes, packed atlas, 121 separate parts + ink + root, no wheel empties); builder scripts in `models/trail-suv/build/`.
- [ ] Local `web/game.js` and `web/weapons.js` edits stay uncommitted; other models untouched.

