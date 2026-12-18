# farmhouse

- **Ref:** `concept_art/buildings/farmhouse.jpg`; `concept_art/models.json` `farmhouse`; `concept_art/MODEL_LIST.md` `farmhouse` (~13 m × 11 m footprint, two-storey); `src/rogersville_world/skate_kit.py` farmhouse archetype. **Id:** `farmhouse` (reserved; needs a placement row in `data/game/building_overrides.json` before it can swap). **File:** `models/farmhouse/farmhouse.glb`.
- **One line:** Two-storey white clapboard farmhouse: wraparound-style front porch with posts and rail, steep rusted corrugated tin gable roof, stone chimney, faded green shutters and boarded lower windows, kudzu climbing one rear corner.
- **Class:** building
- **Ink thickness:** 0.030 m
- **Size (W × D × H):** 13 × 11 × 8.5 m
- **Bounds (x, y, z):** x -6.5..6.5, y 0..8.5, z -5.5..5.5 m
- **Collision box:** x -6.5..6.5, y 0..8.5, z -5.5..5.5 m

## Size, grid, origin

- W × D × H: 13 × 11 × 8.5 m (header = part-table bounds = collision box = Done-when bounds).
- Footprint 13.0 × 11.0 m (concept brief ~13 m × 11 m); height 8.5 m to the roof ridge and chimney top (eaves 6.0 m, porch roof 3.4 m).
- Origin: ground centre of the footprint, front -Z (+Y up; Blender front +Y). Root node `farmhouse`. Porch and front door face -Z; chimney on the +X side wall; kudzu on the rear +X corner.
- **Mesh nodes (2 draws):** `Farmhouse_Paint`, `Farmhouse_ink`. Node contract: root `farmhouse`, paint mesh `Farmhouse_Paint`, ink mesh `Farmhouse_ink`; door node `Farmhouse_Door`; window nodes `Farmhouse_Win_Lower_L/R`, `Farmhouse_Win_Upper_L/R`, `Farmhouse_Win_Side_L/R`. No game code reads farmhouse nodes yet (reserved id); keep these names when the placement row is added.
- Existing map record: `models/farmhouse/farmhouse.glb` does not exist yet; the old procedural archetype covers the footprint until the model lands. Code lane adds a placement row (footprint `[13, 11]`, `collide: true`) first.

## Parts (painted mesh `Farmhouse_Paint`, one atlas `mat_farmhouse`, 1024 px; hull rule in Ink)
### Farmhouse_Paint

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| Farmhouse_Foundation | stone and concrete base + protruding front water-table band | 13 × 0.62 × 9.14 | 0, 0.31, 0.93 | #8C7A64 3 bands + #6A5A4A | 212 | hull |
| Farmhouse_House_Body | white clapboard box with 35 mm lap geometry, protruding corner boards and frieze bands | 12.16 × 5.4 × 8.6 | 0, 3.3, 0.78 | #D6C3A3 3 bands + #A8946F + #E8E1CF | 852 | hull |
| Farmhouse_Roof | steep tin gable roof prism with ridge cap and eave fascia lips | 13 × 2.5 × 9.4 | 0, 7.25, 0.8 | #8B939C 3 bands + #A6512A rust accents + #6E3320 | 676 | hull |
| Farmhouse_Chimney | stone chimney with raised cap lip | 0.9 × 8.5 × 0.9 | 5.85, 4.25, 1.5 | #7A756C 3 bands + #56606A + #5A7830 moss | 192 | hull |
| Farmhouse_Porch_Deck | timber porch deck with protruding front edge board | 13 × 0.32 × 1.64 | 0, 0.16, -4.22 | #907060 3 bands + #6A5040 | 172 | hull |
| Farmhouse_Porch_Roof | tin porch roof with front gutter and rear fascia lip | 13 × 0.2 × 2.2 | 0, 3.5, -4.3 | #8B939C 3 bands + #A6512A rust | 284 | hull |
| Farmhouse_Porch_Post_1 | porch post | 0.18 × 3.1 × 0.18 | -6.2, 1.85, -4.95 | #6A5040 | 36 | hull |
| Farmhouse_Porch_Post_2 | porch post | 0.18 × 3.1 × 0.18 | -2.2, 1.85, -4.95 | #6A5040 | 36 | hull |
| Farmhouse_Porch_Post_3 | porch post | 0.18 × 3.1 × 0.18 | 2.2, 1.85, -4.95 | #6A5040 | 36 | hull |
| Farmhouse_Porch_Post_4 | porch post | 0.18 × 3.1 × 0.18 | 6.2, 1.85, -4.95 | #6A5040 | 36 | hull |
| Farmhouse_Porch_Rail | broken porch rail (sag painted) | 12.4 × 0.18 × 0.18 | 0, 1.1, -4.95 | #907060 + #6A5040 | 60 | hull |
| Farmhouse_Porch_Steps | timber step + raised top apron pads | 2.4 × 0.17 × 0.6 | 0.8, 0.085, -5.2 | #907060 3 bands | 52 | hull |
| Farmhouse_Door | recessed front door inside raised frame, header and sill (frame on door part) | 1.1 × 2.2 × 0.28 | 0.8, 1.4, -3.54 | #6A5040 3 bands + #43332A panels + #56606A handle paint | 208 | hull |
| Farmhouse_Win_Lower_L | boarded lower window + shutters + raised sill/lintel | 1.52 × 1.8 × 0.28 | -3.2, 2.2, -3.54 | #6A5040 3 bands + #6E7048 shutters + #D6C3A3 trim | 184 | hull |
| Farmhouse_Win_Lower_R | boarded lower window + shutters + raised sill/lintel | 1.52 × 1.8 × 0.28 | 3.2, 2.2, -3.54 | #6A5040 3 bands + #6E7048 shutters + #D6C3A3 trim | 184 | hull |
| Farmhouse_Win_Upper_L | upper window + shutters + raised sill/lintel | 1.32 × 1.6 × 0.28 | -3.2, 4.8, -3.54 | #3B4A5A glass + #6E7048 shutters + #D6C3A3 trim | 184 | hull |
| Farmhouse_Win_Upper_R | upper window + shutters + raised sill/lintel | 1.32 × 1.6 × 0.28 | 3.2, 4.8, -3.54 | #3B4A5A glass + #6E7048 shutters + #D6C3A3 trim | 184 | hull |
| Farmhouse_Win_Side_L | side window + shutters + raised sill/lintel | 0.24 × 1.6 × 1.32 | -6.08, 4.8, 1 | #3B4A5A glass + #6E7048 shutters + #D6C3A3 trim | 164 | hull |
| Farmhouse_Win_Side_R | side window + shutters + raised sill/lintel | 0.24 × 1.6 × 1.32 | 6.08, 4.8, 1 | #3B4A5A glass + #6E7048 shutters + #D6C3A3 trim | 164 | hull |
| Farmhouse_Kudzu | kudzu mass, rear corner | 2 × 3 × 1.6 | 5.4, 1.5, 4.6 | #5A7830 + #384820 + #7C9648 | 300 | hull |

## Ink (all hulled parts, class thickness 0.030 m)

- **Ink mesh:** `Farmhouse_ink`
- Solidify 0.030 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Class ink thickness from `models/STYLE_BLENDER.md` (building = 0.030 m).
- **Hull manifest:** 20 hull, 0 detail parts (20 rows). Hull: Farmhouse_Foundation, Farmhouse_House_Body, Farmhouse_Roof, Farmhouse_Chimney, Farmhouse_Porch_Deck, Farmhouse_Porch_Roof, Farmhouse_Porch_Post_1, Farmhouse_Porch_Post_2, Farmhouse_Porch_Post_3, Farmhouse_Porch_Post_4, Farmhouse_Porch_Rail, Farmhouse_Porch_Steps, Farmhouse_Door, Farmhouse_Win_Lower_L, Farmhouse_Win_Lower_R, Farmhouse_Win_Upper_L, Farmhouse_Win_Upper_R, Farmhouse_Win_Side_L, Farmhouse_Win_Side_R, Farmhouse_Kudzu. Detail: none.
- Hull rule: every `hull` row has min dimension ≥ 0.064 m (2 × 0.030 m ink + 0.004 m painted core). `detail` rows are only sub-threshold small parts (max dimension ≤ 0.20 m) left as painted detail on their carrier.
- Ink material `ink`: base #2A1C14, roughness 1.0, metallic 0, specular 0, emission 0, alpha 1, backface culling ON, no `COLOR_0`. Paint `Col` (Byte Color, Face Corner) holds the 3 value steps: light (1.00, 1.00, 1.00) for d ≥ 0.20, mid (0.80, 0.75, 0.68) for -0.25 ≤ d < 0.20, dark (0.56, 0.46, 0.38) for d < -0.25, d = dot(face normal, normalize(0.4, 0.5, 0.75)).
- Painted material `mat_farmhouse`: one 1024 px sRGB hand-painted atlas (2–3 flat value steps, hard brush edges, ink hatching on the dark step), roughness 0.95, metallic 0, specular 0.10, doubleSided true, atlas multiplied by paint `Col`, no other maps. Ink growth cap 0.045 m, ink top clamped at 8.530 m.

## Collision and use

- Collision box: x -6.5..6.5, y 0..8.5, z -5.5..5.5 m — matches Bounds and part-table AABB.
- Game collision: footprint rect 13.0 × 11.0 m from the new placement row (`collide: true`); mesh stays inside it.
- Player use: rural farmhouse archetype; porch and front door face -Z, chimney on +X, kudzu rear +X corner.

## Sheet traps

- No lettering or house numbers; shutters, peeling paint, rust streaks and kudzu leaves are paint, not geometry.
- Class ink is 0.030 m: every hulled part is at least 0.064 m thick (door 0.16 m, windows 0.16 m, porch posts 0.18 m, rail 0.18 m, porch steps 0.15 m).
- The porch roof (3.4 m) and main roof (eaves 6.0 m) do not float: 4 posts run from the deck (y 0.3) to the porch roof (y 3.4), and the roof sits on the body at y 6.0.
- Chimney runs from ground (y 0) to 8.5 m and overlaps the +X wall; it is not a floating stack on the roof.

## Done when

- [ ] Bounds: x -6.5..6.5, y 0..8.5, z -5.5..5.5 m
- [ ] Collision box matches Bounds: x -6.5..6.5, y 0..8.5, z -5.5..5.5 m
- [ ] Budget: paint tris 4216 / cap 6000; ink tris 4216; total 8432 / cap 20000; draws 2 / max 3; materials 2 / max 2; atlas 1024 px; GLB < 1536 KB
- [ ] Hull manifest: 20 hull, 0 detail parts (see Ink)

<!-- fixpass1-farmhouse-spec -->

## Roof pass (pass 5)

- Roof has a raised ridge cap and both eave fascia lips (676 tris); Porch_Roof has a front gutter and rear fascia lip (284 tris); Chimney has a raised cap lip (192 tris). Roof, porch roof and chimney tiles use 3 clean value bands, crisp seams and fastener marks.

<!-- FARMHOUSE-ROOF-5 -->

## Doors and windows pass (pass 6)

- Door is recessed behind a raised frame, header and sill on the `Farmhouse_Door` part (208 tris). Front windows carry their raised sills/lintels on their own parts (184 tris each); side windows carry theirs on their own tiles (164 tris each). Door, shutter and window tiles use 3 clean value bands, crisp seams and fastener marks.

<!-- FARMHOUSE-DOORS-6 -->

## Walls and trim pass (pass 7)

- `Farmhouse_House_Body` gets 4 raised corner boards and front/rear frieze bands (852 tris); body AABB z -3.40..5.00. Body, foundation, post and rail tiles use 3 clean value bands, crisp seam/joint lines and fastener marks.

<!-- FARMHOUSE-WALLS-7 -->

## Ground and pad pass (pass 8)

- Foundation gets a front water-table band (212 tris), Porch_Deck a raised front edge board (172 tris), Porch_Steps side apron pads (52 tris). Porch deck and step tiles use 3 clean value bands, crisp board seams and fastener marks.

<!-- FARMHOUSE-GROUND-8 -->

## Doors fix round 2 (pass 9)

- Removed duplicate `_shutter` definition so the clean shutter tile is used. Moved door frame/header/sill boxes onto `Farmhouse_Door` (208 tris) and front-window sill/lintel boxes onto each window part (184 tris each). `House_Body` AABB returns to z -3.40..5.00 (12.16 × 5.4 × 8.4, 852 tris) with corner boards and frieze bands seated proud of the shrunken body prism.

<!-- DOORS-R2-9 -->

## Doors fix round 2b (pass 10)

- House_Body prism is 11.84 × 5.4 × 8.4 at z 0.80 (x ±5.92, z -3.40..5.00); corner boards and frieze bands protrude 0.08-0.16 m. Door leaf and front window prisms sit at their original z -3.48 centre (front 0.16 m proud of the wall face); frames/sills/lintels protrude 0.28 m.

<!-- DOORS-R2-10 -->

## Walls fix round 2 (pass 11)

- House_Body prism shrunk to x ±5.92, z -3.40..5.00 (11.84 × 5.4 × 8.4 at z 0.80). Corner boards protrude to x ±6.08 and front z -3.48/rear z 5.08; frieze bands protrude front z -3.52 and rear z 5.08 at y 5.80..5.96. Body AABB 12.16 × 5.4 × 8.6 at (0, 3.3, 0.78). Wall tiles clean.

<!-- WALLS-R2-11 -->

## Ground fix round 2 (pass 12)

- Foundation water-table band raised/protruded to y 0.46..0.62, z -3.64..-3.52. Porch_Deck front edge board to y 0.18..0.32, z -5.04..-4.96. Porch_Steps apron pads moved onto the step top front corners at y 0.15..0.17 (x -0.40..0.10 / 1.50..2.00, z -5.50..-5.30). All extras sit proud of their parent faces; tiles clean.

<!-- GROUND-R2-12 -->

## Doors fix round 4 (pass 13)

- Door leaf prism shrunk to 0.86 × 2.0 × 0.16 at (0.8, 1.38, -3.48) inside the 0.12 m frame reveal (no coplanar jamb/lintel/sill faces). Side window prisms set to 0.20 × 1.40 × 1.28 at (±6.08, 4.80, 1.0), so Win_Side rails stand 20 mm proud on x and z. AABBs, tris and asserts unchanged.

<!-- DOORS-R4-13 -->

## Walls fix round 4 (pass 14)

- Frieze bands narrowed to x -5.92..5.92 so they butt the corner boards with no overlap or shared outer faces. Kudzu tile repainted clean: 3 flat value bands, crisp leaf-cluster polygons and outlines, vine stems; no blobs, hatch, wear, grain or cracks.

<!-- WALLS-R4-14 -->
