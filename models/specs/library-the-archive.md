# library-the-archive

- **Ref:** `refs/roger-library-the-archive-ref-sheet.webp` (The Archive library sheet, Drive Refs); old planned id `public-library` in `concept_art/MODEL_LIST.md` (~16 × 12 m footprint). **Id:** `library-the-archive` — not wired: needs a placement row in `data/game/building_overrides.json` (see below). **File:** `models/library-the-archive/library-the-archive.glb`.
- **One line:** The Archive: red-brick single-storey library with sage-green standing-seam gable roof, pedimented stone entry with green double doors, transom and wall lantern, blank stone plaque, four boarded front windows, side windows, side door with concrete wheelchair ramp and green handrail, AC unit, ridge vent and overgrown bushes.
- **Class:** building
- **Ink thickness:** 0.03 m
- **Size (W × D × H):** 16 × 12 × 7 m
- **Bounds (x, y, z):** x -8..8, y 0..7, z -6..6 m
- **Collision box:** x -8..8, y 0..7, z -6..6 m

## Size, grid, origin

- W × D × H: 16 × 12 × 7 m (header = part-table bounds = collision box = Done-when bounds).
- Footprint 16 × 12 m from the old `public-library` concept brief; height 7.0 m to the ridge vent top (eaves 4.82 m, ridge 6.62 m).
- Building body 13.6 × 9.2 m (x ±6.8, z -4.2..5.0); front steps run to z -6.0; ramp and rail on the +X side within x 7.8.
- Origin: ground centre of the footprint, front -Z (+Y up; Blender front +Y). Root node `library-the-archive`. Entry steps, doors and pediment face -Z; wheelchair ramp is on the +X side.
- **Mesh nodes (2 draws):** `Library_Paint`, `Library_ink`. Node contract: root `library-the-archive`, paint mesh `Library_Paint`, ink mesh `Library_ink`; door nodes `Door_Leaf_L`, `Door_Leaf_R`, `Door_Transom`, `Door_Side`; window nodes `Win_Front_L1/L2/R1/R2`, `Win_Side_PosX_1/2`, `Win_Side_NegX_1/2`; ramp nodes `Ramp_Slab`, `Ramp_Rail`. No game code reads these nodes yet; keep these names.
- Game placement: not wired. Existing slot `public-library` (Rogersville Public Library, footprint `[16, 12]`) loads `models/public-library/public-library.glb`; the sheet id is `library-the-archive`, so the code lane adds a `building_overrides.json` row for `library-the-archive` (footprint `[16, 12]`, clear `[18, 18]`, pad 1, old null, collide true) or wires the sheet id to that slot. Keep out of `MODEL_IDS`.

## Parts (painted mesh `Library_Paint`, one atlas `mat_library-the-archive`, 1024 px; hull rule in Ink)

### Library_Paint

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| Ground_Slab | concrete walk and weeds slab | 16 × 0.12 × 12 | 0, 0.06, 0 | #B4B2A6 + #6E7048 weeds + #8C7A64 | 320 | hull |
| Foundation | stone foundation course | 14 × 0.5 × 9.6 | 0, 0.37, 0.4 | #8C7A64 + #6A5040 damp band | 160 | hull |
| Body | red-brick library box | 13.6 × 4.2 × 9.2 | 0, 2.72, 0.4 | #984436 + #6A2E25 brick courses + #B8664F worn | 820 | hull |
| Roof | sage-green metal gable roof prism | 14.6 × 1.8 × 10.2 | 0, 5.72, 0.4 | #6E7048 + #4E5434 + #8C8F63 seams + #A6512A rust | 620 | hull |
| Roof_Vent | ridge vent box | 1.2 × 0.4 × 1 | 0, 6.8, 0.4 | #8B939C + #56606A louver paint | 60 | hull |
| Step_Lower | stone step | 3.6 × 0.18 × 1 | 0, 0.21, -5.5 | #B4B2A6 | 60 | hull |
| Step_Upper | stone step | 3.2 × 0.18 × 0.575 | 0, 0.39, -5.3625 | #B4B2A6 | 60 | hull |
| Landing | stone entry landing | 3.8 × 0.50 × 0.675 | 0, 0.37, -4.7375 | #B4B2A6 + #8C7A64 | 60 | hull |
| Column_L | stone portico column, 8-sided | 0.28 × 2.86 × 0.28 | -1.6, 2.05, -4.6 | #D6C3A3 + #A8946F | 90 | hull |
| Column_R | stone portico column, 8-sided | 0.28 × 2.86 × 0.28 | 1.6, 2.05, -4.6 | #D6C3A3 + #A8946F | 90 | hull |
| Pediment | stone entry pediment | 3.8 × 0.35 × 1 | 0, 3.65, -4.7 | #D6C3A3 + #984436 + #6A2E25 shadow | 180 | hull |
| Door_Leaf_L | green double door leaf | 0.95 × 2.5 × 0.16 | -0.5, 1.87, -4.28 | #4E5434 + #6E7048 panels + #C9AA56 handle paint | 150 | hull |
| Door_Leaf_R | green double door leaf | 0.95 × 2.5 × 0.16 | 0.5, 1.87, -4.28 | #4E5434 + #6E7048 panels + #C9AA56 handle paint | 150 | hull |
| Door_Transom | glass transom over doors | 2 × 0.32 × 0.16 | 0, 3.28, -4.28 | #3B4A5A glass + #D6C3A3 trim | 90 | hull |
| Door_Lantern | wall lantern by door | 0.18 × 0.3 × 0.16 | 1.35, 2.3, -4.28 | #D6C3A3 warm lens paint + #43332A frame | 60 | hull |
| Plaque | blank stone name plaque | 2.4 × 0.5 × 0.14 | 0, 4, -4.27 | #D6C3A3 blank + #A8946F edge | 44 | hull |
| Win_Front_L1 | boarded window with X boards | 1.3 × 2 × 0.16 | -5.8, 2.4, -4.28 | #6A5040 boards + #43332A brace + #D6C3A3 trim | 150 | hull |
| Win_Front_L2 | boarded window with X boards | 1.3 × 2 × 0.16 | -3.6, 2.4, -4.28 | #6A5040 boards + #43332A brace + #D6C3A3 trim | 150 | hull |
| Win_Front_R1 | boarded window with X boards | 1.3 × 2 × 0.16 | 3.6, 2.4, -4.28 | #6A5040 boards + #43332A brace + #D6C3A3 trim | 150 | hull |
| Win_Front_R2 | boarded window with X boards | 1.3 × 2 × 0.16 | 5.8, 2.4, -4.28 | #6A5040 boards + #43332A brace + #D6C3A3 trim | 150 | hull |
| Win_Side_PosX_1 | side window, glass + trim | 0.16 × 1.8 × 1.2 | 6.88, 2.4, -2.6 | #3B4A5A glass + #D6C3A3 trim | 140 | hull |
| Win_Side_PosX_2 | side window, glass + trim | 0.16 × 1.8 × 1.2 | 6.88, 2.4, 0.6 | #3B4A5A glass + #D6C3A3 trim | 140 | hull |
| Door_Side | green side access door | 0.16 × 2.2 × 1 | 6.88, 1.72, 2.6 | #4E5434 + #6E7048 + #C9AA56 handle paint | 120 | hull |
| Ramp_Slab | concrete wheelchair ramp | 1.04 × 0.5 × 4.8 | 7.48, 0.37, 0.70 | #B4B2A6 + #8C7A64 edge | 160 | hull |
| Ramp_Rail | green ramp handrail | 0.14 × 0.20 × 4.8 | 7.93, 1.51, 0.70 | #6E7048 + #4E5434 | 100 | hull |
| Ramp_Post_1 | ramp rail post | 0.14 × 1.3 × 0.18 | 7.93, 0.77, -1.5 | #6E7048 | 36 | hull |
| Ramp_Post_2 | ramp rail post | 0.14 × 1.3 × 0.18 | 7.93, 0.77, 2.7 | #6E7048 | 36 | hull |
| Win_Side_NegX_1 | boarded side window | 0.16 × 1.8 × 1.2 | -6.88, 2.4, -2.2 | #6A5040 boards + #D6C3A3 trim | 140 | hull |
| Win_Side_NegX_2 | side window, glass + trim | 0.16 × 1.8 × 1.2 | -6.88, 2.4, 1.8 | #3B4A5A glass + #D6C3A3 trim | 140 | hull |
| AC_Unit | concrete pad air-conditioner unit | 1.2 × 0.9 × 0.8 | -6.6, 0.57, 5.6 | #8B939C + #56606A grille + #A6512A rust | 110 | hull |
| Bush_Front | overgrown bush mass | 1.6 × 1.2 × 1.2 | -7.2, 0.72, -5 | #5A7830 + #384820 + #7C9648 | 180 | hull |
| Bush_Rear | overgrown bush mass | 1 × 1.5 × 0.8 | 7.4, 0.87, 5.6 | #5A7830 + #384820 + #7C9648 | 180 | hull |

## Ink (all hulled parts, class thickness 0.03 m)

- **Ink mesh:** `Library_ink`
- Solidify 0.03 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Class ink thickness from `models/STYLE_BLENDER.md` (building = 0.03 m).
- **Hull manifest:** 32 hull, 0 detail parts (32 rows). Hull: Ground_Slab, Foundation, Body, Roof, Roof_Vent, Step_Lower, Step_Upper, Landing, Column_L, Column_R, Pediment, Door_Leaf_L, Door_Leaf_R, Door_Transom, Door_Lantern, Plaque, Win_Front_L1, Win_Front_L2, Win_Front_R1, Win_Front_R2, Win_Side_PosX_1, Win_Side_PosX_2, Door_Side, Ramp_Slab, Ramp_Rail, Ramp_Post_1, Ramp_Post_2, Win_Side_NegX_1, Win_Side_NegX_2, AC_Unit, Bush_Front, Bush_Rear. Detail: none.
- Hull rule: every `hull` row has min dimension ≥ 0.064 m (2 × 0.03 m ink + 0.004 m painted core). `detail` rows are only sub-threshold small parts (max dimension ≤ 0.20 m) left as painted detail on their carrier.
- Ink material `ink`: base #2A1C14, roughness 1.0, metallic 0, specular 0, emission 0, alpha 1, backface culling ON, no `COLOR_0`. Paint `Col` (Byte Color, Face Corner) holds the 3 value steps: light (1.00, 1.00, 1.00) for d ≥ 0.20, mid (0.80, 0.75, 0.68) for -0.25 ≤ d < 0.20, dark (0.56, 0.46, 0.38) for d < -0.25, d = dot(face normal, normalize(0.4, 0.5, 0.75)).
- Painted material `mat_library-the-archive`: one 1024 px sRGB hand-painted atlas (2–3 flat value steps, hard brush edges, crisp seams, joints and fastener marks, no hatching), roughness 0.95, metallic 0, specular 0.10, doubleSided true, atlas multiplied by paint `Col`, no other maps. Ink growth cap 0.033 m, ink top clamped at 7.030 m.

## Collision and use

- Collision box: x -8..8, y 0..7, z -6..6 m — matches Bounds and part-table AABB.
- Game collision: footprint rect 16.0 × 12.0 m from the placement row (`collide: true`); mesh stays inside it.
- Player use: civic landmark / archive POI; steps and doors face -Z, wheelchair ramp and side door on +X, AC unit and bush at the rear-left (-X) corner.

## Sheet traps

- No lettering on the plaque or above the doors ('THE ARCHIVE' title is sheet chrome): blank stone plaque and blank door panels only (paint, not geometry).
- Class ink is 0.030 m: every hulled part is at least 0.064 m thick (roof vent 0.4 m, ramp rail and posts 0.14 m, plaque 0.14 m, door/window rows 0.16 m, columns 0.28 m).
- The wheelchair ramp is supported: ramp slab touches the side door and walk slab, rail runs on two posts from the walk (y 0.12) to the rail (y 1.42); no floating rail or ramp.
- Steps stack: lower step (y 0.12..0.30, 0.18 m thick at y 0.21), upper step (y 0.30..0.48), landing (y 0.12..0.62, top y 0.62); the landing meets the foundation and the doors start at landing top y 0.62.
- Windows are hulled frames with painted X boards or sepia glass; no transparent planes. Roof is mid sage-green metal (#6E7048 / #4E5434 / #8C8F63, not near-black); lantern lens is warm paint, no emission.
- Plaque sits on the front wall above the pediment (y 3.75..4.25) and the lantern touches the brick wall at y 2.15..2.45; bushes sit on the walk slab at the corners, not inside the brick body.

## Done when

- [ ] Bounds: x -8..8, y 0..7, z -6..6 m
- [ ] Collision box matches Bounds: x -8..8, y 0..7, z -6..6 m
- [ ] Budget: paint tris 5096 / cap 6000; ink tris 5096; total 10192 / cap 20000; draws 2 / max 3; materials 2 / max 2; atlas 1024 px; GLB < 1536 KB
- [ ] Hull manifest: 32 hull, 0 detail parts (see Ink)

<!-- fixpass1-library-the-archive-spec -->

## roof fix round 1 (LB4)

- roof tiles repainted clean: 3 flat value bands, crisp standing seams/joints and fastener marks; hatch, blobs, wear, ellipses, grain and cracks removed. Raised geometry: Roof raised to y 4.82..6.72; Roof_Vent trimmed to y 6.68..7.00. Counts unchanged: paint 5096, ink 5096, total 10192 (under the 6000 paint cap).

<!-- LB4-spec -->

## doors fix round 1 (LB5)

- door tiles repainted clean: 3 flat value bands, crisp panels, frames and fastener marks; hatch, blobs, wear, ellipses, grain and cracks removed. Raised geometry: Door_Leaf_L/R, Door_Transom, Door_Lantern, Plaque and Door_Side deepened 0.04 m proud of their faces. Counts unchanged: paint 5096, ink 5096, total 10192 (under the 6000 paint cap).

<!-- LB5-spec -->

## walls fix round 1 (LB6)

- wall, window, column, pediment, AC and bush tiles repainted clean: 3 flat value bands, crisp courses, boards, muntins and fastener marks; hatch, blobs, wear, ellipses, grain and cracks removed. Raised geometry: columns 0.04 m wider, Pediment, front windows and side windows 0.04 m deeper, front windows/side windows proud by 0.18 m, AC and bushes raised 0.04 m. Counts unchanged: paint 5096, ink 5096, total 10192 (under the 6000 paint cap).

<!-- LB6-spec -->

## ground fix round 1 (LB7)

- ground, step, landing and ramp tiles repainted clean: 3 flat value bands, crisp slab joints, block joints and fastener marks; hatch, blobs, wear, ellipses, grain and cracks removed. Raised geometry: steps and landing raised (Step_Lower y 0.12..0.30, Step_Upper y 0.30..0.48, Landing then y 0.48..0.68 before LB8; current stack in LB8), Ramp_Rail 0.02 m thicker and posts 0.04 m deeper. Counts unchanged: paint 5096, ink 5096, total 10192 (under the 6000 paint cap).

<!-- LB7-spec -->

## ground fix round 2 (LB8)

- ground fix round 2 (LB8): Landing set to 3.8 x 0.50 x 0.675 at (0, 0.37, -4.7375) (y 0.12..0.62, z -5.075..-4.400) so it closes the Foundation gap, removes the 0.425 m overhang and meets the door/column bottoms at y 0.62; Step_Upper trimmed to 3.2 x 0.18 x 0.575 at (0, 0.39, -5.3625) to butt the landing; Ramp_Slab set to 1.04 x 0.50 x 4.8 at (7.48, 0.37, 0.70) (x 6.96..8.00, z -1.70..3.10) to meet Door_Side and cover the full door width; Ramp_Rail length 4.8 at z 0.70. Ground_Slab tile redrawn: inset fill first, joint grid on top, varied corner/joint weed clumps, panel tone variation. Safe margin: chamfer profiles were rejected because oct doubles tris (over the exact row counts); ink growth clamp lowered from 0.045 m to 0.033 m. Counts unchanged: paint 5096, ink 5096, total 10192 (under 6000 paint cap).

<!-- LB8-spec -->

## ground fix round 3 (LB9)

- Ground_Slab tile: inset fill removed so the 6x8 panel tone variation stays visible over the whole tile; 4 interior weed clumps added at joint crossings (u = 2/8, 5/8, 3/8, 6/8; v = 2/6, 1/6, 4/6, 5/6); atlas luma floor raised to 45 on the PIL convert("L") formula so PIL L min >= 44. Spec table fixed: Step_Lower 3.6 x 0.18 x 1 at (0, 0.21, -5.5); Ramp_Post_1/2 depth 0.18; step-stack trap line matches the built stack. Roof, doors and walls tiles not repainted; no geometry change. Counts unchanged: paint 5096, ink 5096, total 10192 (under 6000 paint cap).

<!-- LB9-spec -->
