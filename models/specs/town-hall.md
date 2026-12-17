# town-hall

- **Ref:** `concept_art/buildings/town-hall.jpg` (Rogersville Town Hall / The Ledger); `concept_art/models.json` `town-hall`; `docs/SURVIVAL_DESIGN.md` POI 1. **Id:** `town-hall` (reserved; needs a placement row in `data/game/building_overrides.json` before it can swap). **File:** `models/town-hall/town-hall.glb`.
- **One line:** Two-storey 1930s red-brick civic hall: columned entrance portico, tall steps, double doors, belt course, flat roof with cornice, flagpole stump, notice board and sandbag-and-plank entrance fortifications.
- **Class:** building
- **Ink thickness:** 0.030 m
- **Size (W × D × H):** 20 × 14 × 9 m
- **Bounds (x, y, z):** x -10..10, y 0..9, z -7..7 m
- **Collision box:** x -10..10, y 0..9, z -7..7 m

## Size, grid, origin

- W × D × H: 20 × 14 × 9 m (header = part-table bounds = collision box = Done-when bounds).
- Footprint 20.0 × 14.0 m from the concept brief (~20 m × 14 m); height 9.0 m to the flagpole stump top (cornice 8.0 m, roof slab 8.2 m).
- Origin: ground centre of the footprint, front -Z (+Y up; Blender front +Y). Root node `town-hall`. Front facade with portico and steps faces -Z; the rear stoop faces +Z.
- **Mesh nodes (2 draws):** `TownHall_Paint`, `TownHall_ink`. Node contract: root `town-hall`, paint mesh `TownHall_Paint`, ink mesh `TownHall_ink`; door nodes `Door_Leaf_L`, `Door_Leaf_R`, `Door_Threshold`; window nodes `Win_Front_L1/L2/R1/R2`, `Win_Side_L1/L2/R1/R2`. No game code reads town-hall door/window nodes yet (only `base-house` has a code-read node set); keep these names when the placement row is added.
- Game placement: reserved id, no `building_overrides.json` row yet; the code lane adds one (footprint `[20, 14]`, `collide: true`) before the model swaps in.

## Parts (painted mesh `TownHall_Paint`, one atlas `mat_town-hall`, 1024 px; hull rule in Ink)
### TownHall_Paint

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| Foundation | concrete pad base with stone edge band, skirt line, front walkway, joints, drain grate and utility cover | 19.72 × 0.6 × 12.84 | 0, 0.3, -0.56 | #8C7A64 + #6A5A4A damp band | 288 | hull |
| Body | red-brick box with corner boards, plinth and eave fascia trim | 19.632 × 7 × 11.632 | 0, 4.1, 0 | #984436 + #6A2E25 brick courses | 624 | hull |
| Belt_Course | stone belt course between floors (below all windows) | 19.8 × 0.24 × 11.8 | 0, 1.32, 0 | #D6C3A3 | 96 | hull |
| Cornice | cornice + parapet cap with fascia and gutter lips | 20 × 0.46 × 12 | 0, 7.83, 0 | #B8664F + #6A2E25 shadow | 368 | hull |
| Roof_Flat | standing-seam ribbed roof with ridge cap and 4 vents | 19.2 × 0.42 × 11.2 | 0, 8.21, 0 | #56606A | 344 | hull |
| Flagpole_Stump | flagpole stump, 8-sided | 0.16 × 0.8 × 0.16 | 0, 8.6, 0 | #8B939C | 40 | hull |
| Notice_Board | blank notice board slab, seated on the roof top | 1.6 × 0.8 × 0.14 | 3.5, 8.6, -3 | #6A5040 + #D6C3A3 blank paper | 60 | hull |
| Portico_Floor | stone portico floor block (stylobate) | 6.4 × 0.6 × 0.5 | 0, 0.3, -6.05 | #B4B2A6 | 96 | hull |
| Portico_Roof | portico gable pediment with ridge cap and gutter lip | 7 × 0.48 × 1.2 | 0, 3.62, -6.4 | #D6C3A3 + #984436 | 212 | hull |
| Steps_Lower | stone step with raised top tread | 4.4 × 0.22 × 0.35 | 0, 0.11, -6.825 | #B4B2A6 | 60 | hull |
| Steps_Upper | stone step with raised top tread | 3.6 × 0.42 × 0.35 | 0, 0.21, -6.475 | #B4B2A6 | 60 | hull |
| Rear_Stoop | concrete stoop with raised top tread | 4 × 0.42 × 1.2 | 0, 0.21, 6.4 | #8C7A64 | 48 | hull |
| Col_L1 | column, 8-sided, raised base and capital | 0.36 × 2.8 × 0.36 | -2.7, 2, -6.05 | #D6C3A3 | 84 | hull |
| Col_L2 | column, 8-sided, raised base and capital | 0.36 × 2.8 × 0.36 | -1.9, 2, -6.05 | #D6C3A3 | 84 | hull |
| Col_R1 | column, 8-sided, raised base and capital | 0.36 × 2.8 × 0.36 | 1.9, 2, -6.05 | #D6C3A3 | 84 | hull |
| Col_R2 | column, 8-sided, raised base and capital | 0.36 × 2.8 × 0.36 | 2.7, 2, -6.05 | #D6C3A3 | 84 | hull |
| Door_Leaf_L | recessed double door leaf with frame jamb, head and handle | 1.42 × 2.82 × 0.22 | -0.71, 2.11, -5.91 | #43332A + #907060 panels | 176 | hull |
| Door_Leaf_R | recessed double door leaf with frame jamb, head and handle | 1.42 × 2.82 × 0.22 | 0.71, 2.11, -5.91 | #43332A + #907060 panels | 176 | hull |
| Door_Threshold | stone threshold on the portico floor | 2.8 × 0.1 × 0.42 | 0, 0.65, -6.01 | #B4B2A6 | 24 | hull |
| Win_Front_L1 | inset tall window with frame, sill and lintel | 1.56 × 2.66 × 0.26 | -4.2, 4.61, -5.93 | #3B4A5A glass + #D6C3A3 frame | 180 | hull |
| Win_Front_L2 | inset tall window with frame, sill and lintel | 1.56 × 2.66 × 0.26 | -6.8, 4.61, -5.93 | #3B4A5A glass + #D6C3A3 frame | 180 | hull |
| Win_Front_R1 | inset tall window with frame, sill and lintel | 1.56 × 2.66 × 0.26 | 4.2, 4.61, -5.93 | #3B4A5A glass + #D6C3A3 frame | 180 | hull |
| Win_Front_R2 | inset tall window with frame, sill and lintel | 1.56 × 2.66 × 0.26 | 6.8, 4.61, -5.93 | #3B4A5A glass + #D6C3A3 frame | 180 | hull |
| Win_Side_L1 | inset tall window with frame, sill and lintel | 0.2 × 2.26 × 1.36 | -9.9, 4.61, -2.6 | #3B4A5A glass + #D6C3A3 frame | 168 | hull |
| Win_Side_L2 | inset tall window with frame, sill and lintel | 0.2 × 2.26 × 1.36 | -9.9, 4.61, 2.6 | #3B4A5A glass + #D6C3A3 frame | 168 | hull |
| Win_Side_R1 | inset tall window with frame, sill and lintel | 0.2 × 2.26 × 1.36 | 9.9, 4.61, -2.6 | #3B4A5A glass + #D6C3A3 frame | 168 | hull |
| Win_Side_R2 | inset tall window with frame, sill and lintel | 0.2 × 2.26 × 1.36 | 9.9, 4.61, 2.6 | #3B4A5A glass + #D6C3A3 frame | 168 | hull |
| Sandbags_L | stacked sandbag wall | 2.4 × 0.5 × 0.6 | -4.4, 0.25, -6.6 | #B59E78 + #7C6A4E | 120 | hull |
| Sandbags_R | stacked sandbag wall | 2.4 × 0.5 × 0.6 | 4.4, 0.25, -6.6 | #B59E78 + #7C6A4E | 120 | hull |

## Ink (all hulled parts, class thickness 0.030 m)

- **Ink mesh:** `TownHall_ink`
- Solidify 0.030 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Class ink thickness from `models/STYLE_BLENDER.md` (building = 0.030 m).
- Town-hall build shell: `layout.py` sets `INK_T = 0.018` with solidify displace cap `2.5 * INK_T = 0.045 m` (hard gate ink max 45 mm); class table header stays 0.030 m.
- **Hull manifest:** 29 hull, 0 detail parts (29 rows). Hull: Foundation, Body, Belt_Course, Cornice, Roof_Flat, Flagpole_Stump, Notice_Board, Portico_Floor, Portico_Roof, Steps_Lower, Steps_Upper, Rear_Stoop, Col_L1, Col_L2, Col_R1, Col_R2, Door_Leaf_L, Door_Leaf_R, Door_Threshold, Win_Front_L1, Win_Front_L2, Win_Front_R1, Win_Front_R2, Win_Side_L1, Win_Side_L2, Win_Side_R1, Win_Side_R2, Sandbags_L, Sandbags_R. Detail: none.
- Hull rule: every `hull` row has min dimension ≥ 0.064 m (2 × 0.030 m ink + 0.004 m painted core). `detail` rows are only sub-threshold small parts (max dimension ≤ 0.20 m) left as painted detail on their carrier.
- Ink material `ink`: base #2A1C14, roughness 0.95, metallic 0, specular 0.10, emission 0, alpha 1. Vertex colour `Col` (Byte Color, Face Corner): light (1.00, 1.00, 1.00) for d ≥ 0.20, mid (0.80, 0.75, 0.68) for -0.25 ≤ d < 0.20, dark (0.56, 0.46, 0.38) for d < -0.25, d = dot(face normal, normalize(0.4, 0.5, 0.75)).
- Painted material `mat_town-hall`: one 1024 px sRGB hand-painted atlas (2–3 flat value steps, hard brush edges, ink hatching on the dark step), roughness 0.95, metallic 0, specular 0.10, no other maps. Ink coverage max 0.018 m build shell (hard gate limit 0.045 m).

## Collision and use

- Collision box: x -10..10, y 0..9, z -7..7 m — matches Bounds and part-table AABB.
- Game collision: footprint rect 20.0 × 14.0 m from the placement row (`collide: true`); mesh stays inside it (no invisible larger footprint).
- Player use: civic landmark / survivor fortification POI (The Ledger); portico and steps are visible front detail, the body is solid.

## Sheet traps

- No lettering on the notice board, frieze or doors: blank paper and blank panels only (paint, not geometry).
- The notice board is a single slab seated on the roof slab top (no post geometry): the sheet trap above wins over the older "on posts" wording.
- Sandbags, brick courses, rust streaks and soot are paint; only the sandbag stacks are geometry (2 rows).
- Class ink is 0.030 m, so every hulled part is at least 0.064 m thick: the threshold is 0.10 m, the flagpole stump 0.16 m, the notice board 0.14 m. No thin 0.04 m sills or 0.02 m boards.
- Height 9.0 m is the flagpole stump top; the cornice is 8.0 m and the roof slab 8.2 m, so the roof does not float above the walls.

## Fix pass 1 (critic audit, PR #126)

- Atlas: `lift_luma(IMG, 40)` before save + assert min luma >= 40 (was min 24.34, 9,234 px under 30). Now min luma 40.19 (82,379 B); door leaf darks lifted too.
- Portico_Roof: convex 10-point gable with flat soffit at y 3.40 (was concave gable with 5/10 flipped fan caps); trimmed to z -7.0..-5.8 so it butts the body front wall and does not pass through it. Column tops (y 3.4) touch the soffit.
- Steps and floor: solid stack in front of the wall - Steps_Lower y 0..0.2, z -7.0..-6.65; Steps_Upper y 0..0.4, z -6.65..-6.3; Portico_Floor y 0..0.6, z -6.3..-5.8 - flat rings, no grooves, full face contact at z -6.65 and -6.3. Columns moved to z -6.05 (x -2.7, -1.9, 1.9, 2.7) so all four stand on the floor top (y 0.6) in front of the doors.
- Doors: Door_Leaf_L/R butt at x 0 (centres -0.64 / +0.64, 0 mm slit); y 0.7..3.4 rests on the threshold (y 0.6..0.7, z -6.22..-5.8, on the floor top) and its head touches the portico soffit; threshold no longer embeds in Body.
- Sandbags: flat bases - bottom vertices compressed to y 0, 99% contact (was ends up to 7.5 cm).
- Belt_Course: moved from y 3.74..3.98 (through all 8 windows and their muntins) to y 1.20..1.44 between the storeys; clear of every window.
- Windows: front windows z -5.88 (flush with wall z -5.8), side windows x ±9.88 (flush with wall x ±9.8); no 2 cm wall embed.
- Notice_Board: flat framed relief removed on the prism rings, bottom face y 8.2 flat on the roof slab top (no float, full support); spec wording updated (slab on the roof, no posts).
- Rear_Stoop: flat block z 5.8..7.0, y 0..0.4, butts the foundation rear wall at z 5.8 (was 5.75, 3 cm gap/embed).
- UVs: `face_uv` aspect-true mapping - full tile within 3x aspect, otherwise isotropic sub-rect centred on the projection (kills 24x foundation / 76-82x belt stretch).
- Ink: flat rings on Foundation, Body, Roof_Flat, Portico_Floor, Steps, Notice_Board, Rear_Stoop and Portico_Roof remove the groove cap bloat on those parts; Cornice keeps its relief (dentil rings clamp at the 0.045 m cap, 0.018 m build shell ink thick).

## Done when

- [ ] Bounds: x -10..10, y 0..9, z -7..7 m
- [ ] Collision box matches Bounds: x -10..10, y 0..9, z -7..7 m
- [ ] Budget: paint tris 4640 / cap 6000; ink tris 4640; total 9280 / cap 20000; draws 2 / max 3; materials 2 / max 2; atlas 1024 px; GLB < 1536 KB
- [ ] Hull manifest: 29 hull, 0 detail parts (see Ink)

<!-- ROOF-PASS-5-town-hall -->

<!-- DOORS-PASS-6-town-hall -->

<!-- ASSERTS-PASS-7-town-hall -->

<!-- WALLS-PASS-8-town-hall -->

<!-- GROUND-PASS-9-town-hall -->

<!-- R2-TOWNHALL-INK-FIX -->
