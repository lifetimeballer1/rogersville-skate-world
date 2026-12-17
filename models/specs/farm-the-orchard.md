# farm-the-orchard

- **Ref:** `refs/roger-farm-the-orchard-ref-sheet.webp` (The Orchard farm sheet, Drive Refs); old planned id `orchard-coop-stand` in `concept_art/MODEL_LIST.md`. **Id:** `farm-the-orchard` — not wired: needs a placement row in `data/game/building_overrides.json` (see below). **File:** `models/farm-the-orchard/farm-the-orchard.glb`.
- **One line:** The Orchard farmstead: cream board-and-batten barn with rust-red tin gable roof and braced double doors, tall ribbed silo with rust dome and ladder, open tool shed, four apple trees, orange tractor, fruit crates and barrel, pallets, three tilled soil rows, split-rail fence.
- **Class:** building
- **Ink thickness:** 0.03 m
- **Size (W × D × H):** 24 × 18 × 9 m
- **Bounds (x, y, z):** x -12..12, y 0..9, z -9..9 m
- **Collision box:** x -12..12, y 0..9, z -9..9 m

## Size, grid, origin

- W × D × H: 24 × 18 × 9 m (header = part-table bounds = collision box = Done-when bounds).
- Sheet has no dimension labels for the farmstead; this spec builds a 24 × 18 m farm module. Height 9.0 m is the silo cap top (barn ridge 6.7 m, shed roof 3.1 m, tree tops 4.9 m).
- Barn body 12 × 4.2 × 8 m (x -10.5..1.5, z -1.5..6.5); silo 3.2 m diameter; shed 5 × 2.6 × 3.8 m; tractor 1.4 × 2.6 m body with 1.1 m rear wheels.
- Origin: ground centre of the farmstead footprint, front -Z (+Y up; Blender front +Y). Root node `farm-the-orchard`. Barn doors, shed opening and tractor face -Z; silo sits rear-right (+X, +Z).
- **Mesh nodes (2 draws):** `Farm_Paint`, `Farm_ink`. No game code reads farm-the-orchard nodes yet; keep these names.
- Game placement: not wired. Existing slot `orchard-coop-stand` (footprint `[8, 6]`, the open co-op stand) is separate; `farm-the-orchard` needs its own `building_overrides.json` row (footprint `[24, 18]`, clear `[0, 0]`, pad 0, old null, collide false for a walkable farmstead).

## Parts (painted mesh `Farm_Paint`, one atlas `mat_farm-the-orchard`, 1024 px; hull rule in Ink)

### Farm_Paint

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| Ground_Slab | grass and dirt farmyard slab | 24 × 0.3 × 18 | 0, 0.15, 0 | #6E7048 + #7A6A4E dirt + #8C8F63 | 400 | hull |
| Barn_Body | cream board-and-batten barn box | 12 × 4.2 × 8 | -4.5, 2.4, 2.5 | #D6C3A3 + #A8946F peeling + #B98854 | 680 | hull |
| Barn_Roof | rust-red corrugated gable roof prism | 12.8 × 2.2 × 8.8 | -4.5, 5.6, 2.5 | #A6512A + #6E3320 + #C97A3F streaks | 500 | hull |
| Barn_Door | double barn door with X brace | 2.4 × 2.8 × 0.16 | -4.5, 1.7, -1.58 | #6A5040 + #43332A brace + #D6C3A3 trim | 150 | hull |
| Barn_Win_L | loft window, glass + trim | 1 × 1 × 0.16 | -8.2, 3.4, -1.58 | #3B4A5A glass + #D6C3A3 trim | 70 | hull |
| Barn_Win_R | loft window, glass + trim | 1 × 1 × 0.16 | -0.8, 3.4, -1.58 | #3B4A5A glass + #D6C3A3 trim | 70 | hull |
| Silo_Body | cream ribbed silo cylinder, 12-sided | 3.2 × 8 × 3.2 | 4.2, 4.3, 4.6 | #D6C3A3 + #A8946F bands + #A6512A rust | 390 | hull |
| Silo_Cap | rust-red domed silo cap | 3.4 × 0.7 × 3.4 | 4.2, 8.65, 4.6 | #A6512A + #6E3320 | 170 | hull |
| Silo_Ladder | silo ladder with rungs | 0.5 × 8 × 0.2 | 4.2, 4.3, 2.95 | #6A5040 + #56606A | 120 | hull |
| Shed_Body | open tool shed, dark interior paint | 5 × 2.6 × 3.8 | 8, 1.6, -2.5 | #D6C3A3 + #A8946F + #43332A interior + #56606A tools paint | 340 | hull |
| Shed_Roof | rust-red tin lean-to roof | 5.6 × 0.2 × 4.4 | 8, 3, -2.5 | #A6512A + #6E3320 + #8C7A64 | 230 | hull |
| Shed_Post_L | shed front post | 0.14 × 2.6 × 0.14 | 5.7, 1.6, -4.35 | #6A5040 | 40 | hull |
| Shed_Post_R | shed front post | 0.14 × 2.6 × 0.14 | 10.3, 1.6, -4.35 | #6A5040 | 40 | hull |
| Tree1_Trunk | old apple tree trunk | 0.5 × 1.8 × 0.5 | -7.4, 1.2, -7.2 | #6A5040 + #43332A bark | 70 | hull |
| Tree1_Canopy | apple tree canopy mass | 3.8 × 2.8 × 3.6 | -7.4, 3.5, -7.2 | #5A7830 + #384820 + #C97A3F apples + #7C9648 | 360 | hull |
| Tree2_Trunk | apple tree trunk | 0.4 × 1.4 × 0.4 | -2, 1, -5.8 | #6A5040 | 50 | hull |
| Tree2_Canopy | apple tree canopy mass | 2.6 × 2 × 2.4 | -2, 2.7, -5.8 | #5A7830 + #384820 + #C97A3F apples | 240 | hull |
| Tree3_Trunk | young apple tree trunk | 0.34 × 1.2 × 0.34 | 2.2, 0.9, -6.4 | #6A5040 | 44 | hull |
| Tree3_Canopy | young apple tree canopy mass | 2 × 1.8 × 2 | 2.2, 2.4, -6.4 | #5A7830 + #384820 + #7C9648 | 190 | hull |
| Tree4_Trunk | small fruit tree trunk | 0.3 × 1 × 0.3 | 10.2, 0.8, -6.6 | #6A5040 | 40 | hull |
| Tree4_Canopy | small fruit tree canopy mass | 1.8 × 1.6 × 1.8 | 10.2, 2.1, -6.6 | #5A7830 + #384820 + #C97A3F apples | 160 | hull |
| Tractor_Body | rust-orange tractor body and hood | 1.4 × 0.9 × 2.6 | 1.4, 1.25, -2.4 | #C97A3F + #A6512A + #56606A grille | 230 | hull |
| Tractor_Wheel_RL | rear tractor wheel, 12-sided | 0.34 × 1.1 × 1.1 | 0.62, 0.85, -1.6 | #2B2A28 + #43332A + #907060 hub | 90 | hull |
| Tractor_Wheel_RR | rear tractor wheel, 12-sided | 0.34 × 1.1 × 1.1 | 2.18, 0.85, -1.6 | #2B2A28 + #43332A + #907060 hub | 90 | hull |
| Tractor_Wheel_FL | front tractor wheel, 10-sided | 0.26 × 0.8 × 0.8 | 0.72, 0.7, -3.2 | #2B2A28 + #43332A | 70 | hull |
| Tractor_Wheel_FR | front tractor wheel, 10-sided | 0.26 × 0.8 × 0.8 | 2.08, 0.7, -3.2 | #2B2A28 + #43332A | 70 | hull |
| Tractor_Seat | tractor seat and steering wheel | 0.6 × 0.5 × 0.6 | 1.4, 1.95, -1.9 | #43332A + #6B4630 | 70 | hull |
| Crate_1 | wooden crate | 1 × 0.8 × 1 | -8.8, 0.7, -2.6 | #8C7A64 + #43332A | 90 | hull |
| Crate_2 | wooden crate | 0.9 × 0.7 × 0.9 | -7.6, 0.65, -2.5 | #8C7A64 + #43332A | 80 | hull |
| Fruit_Crate_1 | fruit crate with apples paint | 1.2 × 0.7 × 0.9 | -4, 0.65, -2.6 | #8C7A64 + #C97A3F + #6E7048 | 100 | hull |
| Fruit_Crate_2 | fruit crate with apples paint | 1.2 × 0.7 × 0.9 | -4, 1.35, -2.6 | #8C7A64 + #C97A3F + #6E7048 | 100 | hull |
| Barrel | wooden barrel, 10-sided | 0.8 × 1 × 0.8 | -10.6, 0.8, -2.4 | #6A5040 + #56606A hoops | 100 | hull |
| Pallet_1 | wooden pallet | 1.4 × 0.16 × 1.2 | 3.8, 0.38, -2.9 | #907060 + #6A5040 | 60 | hull |
| Pallet_2 | wooden pallet, stacked | 1.4 × 0.16 × 1.2 | 3.9, 0.54, -2.9 | #907060 + #6A5040 | 60 | hull |
| Tilled_Row_1 | tilled orchard soil row | 5.4 × 0.16 × 1 | 9, 0.38, 1 | #5C4A3A + #43332A furrows | 60 | hull |
| Tilled_Row_2 | tilled orchard soil row | 5.4 × 0.16 × 1 | 9, 0.38, 2.6 | #5C4A3A + #43332A furrows | 60 | hull |
| Tilled_Row_3 | tilled orchard soil row | 5.4 × 0.16 × 1 | 9, 0.38, 4.2 | #5C4A3A + #43332A furrows | 60 | hull |
| Fence_Post_1 | split-rail fence post | 0.16 × 1.1 × 0.16 | 5, 0.85, 8.6 | #6A5040 | 44 | hull |
| Fence_Post_2 | split-rail fence post | 0.16 × 1.1 × 0.16 | 8.2, 0.85, 8.6 | #6A5040 | 44 | hull |
| Fence_Post_3 | split-rail fence post | 0.16 × 1.1 × 0.16 | 11.4, 0.85, 8.6 | #6A5040 | 44 | hull |
| Fence_Rail_Top | split-rail top rail | 7 × 0.16 × 0.16 | 8.2, 1, 8.6 | #907060 + #6A5040 | 60 | hull |
| Fence_Rail_Low | split-rail low rail | 7 × 0.16 × 0.16 | 8.2, 0.72, 8.6 | #907060 + #6A5040 | 60 | hull |

## Ink (all hulled parts, class thickness 0.03 m)

- **Ink mesh:** `Farm_ink`
- Solidify 0.03 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Class ink thickness from `models/STYLE_BLENDER.md` (building = 0.03 m).
- **Hull manifest:** 42 hull, 0 detail parts (42 rows). Hull: Ground_Slab, Barn_Body, Barn_Roof, Barn_Door, Barn_Win_L, Barn_Win_R, Silo_Body, Silo_Cap, Silo_Ladder, Shed_Body, Shed_Roof, Shed_Post_L, Shed_Post_R, Tree1_Trunk, Tree1_Canopy, Tree2_Trunk, Tree2_Canopy, Tree3_Trunk, Tree3_Canopy, Tree4_Trunk, Tree4_Canopy, Tractor_Body, Tractor_Wheel_RL, Tractor_Wheel_RR, Tractor_Wheel_FL, Tractor_Wheel_FR, Tractor_Seat, Crate_1, Crate_2, Fruit_Crate_1, Fruit_Crate_2, Barrel, Pallet_1, Pallet_2, Tilled_Row_1, Tilled_Row_2, Tilled_Row_3, Fence_Post_1, Fence_Post_2, Fence_Post_3, Fence_Rail_Top, Fence_Rail_Low. Detail: none.
- Hull rule: every `hull` row has min dimension ≥ 0.064 m (2 × 0.03 m ink + 0.004 m painted core). `detail` rows are only sub-threshold small parts (max dimension ≤ 0.20 m) left as painted detail on their carrier.
- Ink material `ink`: base #2A1C14, roughness 1.0, metallic 0, specular 0, emission 0, alpha 1, backface culling ON, no `COLOR_0`. Paint `Col` (Byte Color, Face Corner) holds the 3 value steps: light (1.00, 1.00, 1.00) for d ≥ 0.20, mid (0.80, 0.75, 0.68) for -0.25 ≤ d < 0.20, dark (0.56, 0.46, 0.38) for d < -0.25, d = dot(face normal, normalize(0.4, 0.5, 0.75)).
- Painted material `mat_farm-the-orchard`: one 1024 px sRGB hand-painted atlas (2–3 flat value steps, hard brush edges, ink hatching on the dark step), roughness 0.95, metallic 0, specular 0.10, doubleSided true, atlas multiplied by paint `Col`, no other maps. Ink growth cap 0.045 m, ink top clamped at 9.030 m.

## Collision and use

- Collision box: x -12..12, y 0..9, z -9..9 m — matches Bounds and part-table AABB.
- Game collision: placement row decides collision; farmstead is a landmark module (barn, silo and shed need per-part colliders game-side). Mesh stays inside 24.0 × 18.0 × 9.0 m.
- Player use: rural orchard landmark; barn and silo on the rear bank, orchard trees on -Z, tractor and fruit crates in the yard, tilled rows on +X.

## Sheet traps

- Sheet is a kit sheet of separate farm props (barn, silo, tool shed, orchard trees, tractor, crates, barrel, pallets, fence, tilled rows): this spec assembles one 24 × 18 m farmstead and does not add extra loose crates, a second tractor or the second silo.
- No lettering, fruit-crate stencils, tool labels or 'PARTS' text; any crate mark is a blank faded rectangle (paint only).
- Class ink is 0.030 m: every hulled part is at least 0.064 m thick (tilled rows 0.16 m, crates 0.16 m, pallets 0.16 m, fence rails 0.16 m, shed posts 0.14 m, ladder 0.2 m).
- Silo ladder sits on the silo front face (z 2.85..3.05, overlaps silo z 3.0) and runs from ground y 0.3 to y 8.3; no floating ladder or hanging lid.
- Pallets, crates, fruit crates, barrel and tractor wheels sit on ground slab top y 0.30; tractor body overlaps the wheel tops; stacked crates/pallets touch the crate/pallet below; tree trunks touch the ground and canopies touch the trunk tops.
- Silo cap, barn roof, shed roof and fence rails touch their structures; no near-black roofs — rust-red tin uses #A6512A / #6E3320 with #C97A3F light streaks.

## Done when

- [ ] Bounds: x -12..12, y 0..9, z -9..9 m
- [ ] Collision box matches Bounds: x -12..12, y 0..9, z -9..9 m
- [ ] Budget: paint tris 5996 / cap 6000; ink tris 5996; total 11992 / cap 20000; draws 2 / max 3; materials 2 / max 2; atlas 1024 px; GLB < 1536 KB
- [ ] Hull manifest: 42 hull, 0 detail parts (see Ink)

<!-- fixpass1-farm-the-orchard-spec -->

## roof fix round 1 (FO4)

- roof tiles repainted clean: 3 flat value bands, crisp seams/joints and fastener marks; hatch, blobs, wear, ellipses, grain and cracks removed. Raised geometry: Barn_Roof raised to y 4.5..6.8; Shed_Roof raised to y 2.9..3.2. Counts unchanged: paint 5998, ink 5998, total 11996.

<!-- FO4-spec -->

## doors fix round 1 (FO5)

- doors tiles repainted clean: 3 flat value bands, crisp seams/joints and fastener marks; hatch, blobs, wear, ellipses, grain and cracks removed. Raised geometry: barn door and windows moved 0.02 m proud; shed posts moved 0.03 m forward; top fence rail raised to y 0.97..1.13. Counts unchanged: paint 5998, ink 5998, total 11996.

<!-- FO5-spec -->

## walls fix round 1 (FO6)

- walls tiles repainted clean: 3 flat value bands, crisp seams/joints and fastener marks; hatch, blobs, wear, ellipses, grain and cracks removed. Raised geometry: fence posts moved 0.02 m proud of the rails. Counts unchanged: paint 5998, ink 5998, total 11996.

<!-- FO6-spec -->

## ground fix round 1 (FO7)

- ground tiles repainted clean: 3 flat value bands, crisp seams/joints and fastener marks; hatch, blobs, wear, ellipses, grain and cracks removed. Raised geometry: tractor body and wheels raised 0.1 m taller from the same base; tilled rows raised to y 0.3..0.5. Counts unchanged: paint 5998, ink 5998, total 11996.

<!-- FO7-spec -->
