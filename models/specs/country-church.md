# country-church

- **Ref:** `concept_art/buildings/country-church.jpg` (First Community Church / First Light); `concept_art/models.json` `country-church`; `models/README.md` batch 2; `data/game/building_overrides.json` `country-church`. **Id:** `country-church` (wired, footprint 15 × 22 m). **File:** `models/country-church/country-church.glb` (replaces the old GLB).
- **One line:** White clapboard country church: rectangular nave with solid gable roof resting on the walls, white steeple on the ridge with a louvered belfry and a cross finial (painted motif), tall narrow windows (some boarded), solid front steps, blank sign board in front of two posts and kudzu masses hugging two outer corners.
- **Class:** building
- **Ink thickness:** 0.018 m
- **Size (W × D × H):** 15 × 22 × 12 m
- **Bounds (x, y, z):** x -7.5..7.5, y 0..12, z -11..11 m
- **Collision box:** x -7.5..7.5, y 0..12, z -11..11 m

## Size, grid, origin

- W × D × H: 15 × 22 × 12 m (header = part-table bounds = collision box = Done-when bounds).
- Footprint 15.0 × 22.0 m (`building_overrides.json` footprint `[15, 22]`); height 12.0 m to the cross top (nave eaves 5.6 m, ridge 8.6 m, steeple base 9.2 m, belfry 10.6 m, spire 11.5 m).
- Origin: ground centre of the footprint, front -Z (+Y up; Blender front +Y). Root node `country-church`. Front steps, doors and steeple face -Z; the rear gable faces +Z.
- **Mesh nodes (2 draws):** `CountryChurch_Paint`, `CountryChurch_ink`. Node contract: root `country-church`, paint mesh `CountryChurch_Paint`, ink mesh `CountryChurch_ink`; door nodes `CountryChurch_Door_Leaf_L`, `CountryChurch_Door_Leaf_R`, `CountryChurch_Door_Threshold`; window nodes `CountryChurch_Window_Front_L/R`, `CountryChurch_Window_NegX_1..3`, `CountryChurch_Window_PosX_1..3`, `CountryChurch_Window_Rear_1..2`. No game code reads church door/window nodes yet; keep these names.
- Existing GLB baseline: paint 5,866 tris, ink 5,866, total 11,732, 52/52 hull parts, 0 skipped, 1 dropped (`Kudzu_Leaves_RearR`), 1024 atlas, 985 KB, paint bounds 14.77 × 12.15 × 22.26 m (z centre -0.63). This spec re-centres the footprint to x ±7.5, z ±11.0 and sets the paint budget to 5,620 tris.

## Parts (painted mesh `CountryChurch_Paint`, one atlas `mat_country-church`, 1024 px; hull rule in Ink)
### CountryChurch_Paint

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| CountryChurch_Base_Piers | cinder-block piers + skirting | 10 × 0.6 × 16 | 0, 0.3, 0.5 | #8C7A64 + #6A5A4A | 180 | hull |
| CountryChurch_Nave_Body | white clapboard box with 12 mm lap geometry, protruding corner boards, sill band + raised door/window frames | 10.16 × 5 × 16.79 | 0, 3.1, 0.345 | #D6C3A3 3 bands + #A8946F trim | 920 | hull |
| CountryChurch_Roof | steep gable roof prism with 12 mm raised standing seams, 10-gon gable ends, ridge cap and eave gutters | 11.12 × 3.18 × 17 | 0, 7.09, 0.5 | #8B939C 3 bands + #A6512A rust accents | 736 | hull |
| CountryChurch_Steeple_Base | square tower base on the ridge | 3.2 × 3.6 × 3.2 | 0, 7.4, -6.4 | #D6C3A3 + #A8946F | 260 | hull |
| CountryChurch_Steeple_Belfry | closed louvered belfry tower (clean 3-band slats, no bell) | 2.6 × 1.4 × 2.6 | 0, 9.9, -6.4 | #D6C3A3 + #43332A louver shadow | 240 | hull |
| CountryChurch_Steeple_Spire | steeple spire, 8-sided | 1.8 × 0.9 × 1.8 | 0, 11.05, -6.4 | #8B939C + #A6512A rust | 140 | hull |
| CountryChurch_Steeple_Cross | cross finial (post + painted motif) | 0.14 × 0.5 × 0.14 | 0, 11.75, -6.4 | #6A5040 | 36 | hull |
| CountryChurch_Steps_Lower | stone step + raised top tread pad | 4.6 × 0.22 × 1 | 0, 0.11, -10.5 | #B4B2A6 3 bands | 48 | hull |
| CountryChurch_Steps_Upper | solid stone step block + raised nosing | 4.2 × 0.45 × 1.04 | 0, 0.225, -9.72 | #B4B2A6 3 bands | 48 | hull |
| CountryChurch_Steps_Landing | solid stone landing block (riser to ground) + raised nosing | 4 × 0.65 × 1.74 | 0, 0.325, -8.37 | #B4B2A6 3 bands | 60 | hull |
| CountryChurch_Door_Leaf_L | recessed double door leaf, half of one shared pointed arch | 1.1 × 2.6 × 0.2 | -0.55, 1.98, -7.86 | #6A5040 3 bands + #43332A panels | 150 | hull |
| CountryChurch_Door_Leaf_R | recessed double door leaf, mirrored half of one shared pointed arch | 1.1 × 2.6 × 0.2 | 0.55, 1.98, -7.86 | #6A5040 3 bands + #43332A panels | 150 | hull |
| CountryChurch_Door_Threshold | worn threshold on the landing under the doors | 2.6 × 0.08 × 0.25 | 0, 0.64, -7.945 | #907060 | 28 | hull |
| CountryChurch_Window_Front_L | tall narrow window, glass + trim, raised sill and lintel | 1.56 × 3.06 × 0.3 | -3.2, 3.33, -7.9 | #3B4A5A glass + #D6C3A3 trim | 224 | hull |
| CountryChurch_Window_Front_R | tall narrow window, glass + trim, raised sill and lintel | 1.56 × 3.06 × 0.3 | 3.2, 3.33, -7.9 | #3B4A5A glass + #D6C3A3 trim | 224 | hull |
| CountryChurch_Window_NegX_1 | tall narrow window, glass + trim, raised sill | 0.3 × 2.9 × 1.52 | -5.15, 3.25, -4 | #3B4A5A glass + #D6C3A3 trim | 212 | hull |
| CountryChurch_Window_NegX_2 | tall narrow window, glass + trim, raised sill | 0.3 × 2.9 × 1.52 | -5.15, 3.25, 0.5 | #3B4A5A glass + #D6C3A3 trim | 212 | hull |
| CountryChurch_Window_NegX_3 | tall narrow window, glass + trim, raised sill | 0.3 × 2.9 × 1.52 | -5.15, 3.25, 5 | #3B4A5A glass + #D6C3A3 trim | 212 | hull |
| CountryChurch_Window_PosX_1 | tall narrow window, glass + trim, raised sill | 0.3 × 2.9 × 1.52 | 5.15, 3.25, -4 | #3B4A5A glass + #D6C3A3 trim | 212 | hull |
| CountryChurch_Window_PosX_2 | tall narrow window, boarded, raised sill | 0.3 × 2.9 × 1.52 | 5.15, 3.25, 0.5 | #6A5040 boards + #D6C3A3 trim | 212 | hull |
| CountryChurch_Window_PosX_3 | tall narrow window, glass + trim, raised sill | 0.3 × 2.9 × 1.52 | 5.15, 3.25, 5 | #3B4A5A glass + #D6C3A3 trim | 212 | hull |
| CountryChurch_Window_Rear_1 | tall narrow window, boarded, raised sill and lintel | 1.56 × 3.06 × 0.3 | -2.4, 3.33, 8.65 | #6A5040 boards + #D6C3A3 trim | 224 | hull |
| CountryChurch_Window_Rear_2 | tall narrow window, glass + trim, raised sill and lintel | 1.56 × 3.06 × 0.3 | 1.0, 3.33, 8.65 | #3B4A5A glass + #D6C3A3 trim | 224 | hull |
| CountryChurch_Sign_Board | blank sign board | 1.4 × 0.8 × 0.14 | -2.62, 1, -8.35 | #6A5040 + #D6C3A3 blank face | 60 | hull |
| CountryChurch_Sign_Post_L | sign post (behind the board) | 0.14 × 1 × 0.14 | -3.15, 0.5, -8.21 | #6A5040 | 28 | hull |
| CountryChurch_Sign_Post_R | sign post (behind the board) | 0.14 × 1 × 0.14 | -2.1, 0.5, -8.21 | #6A5040 | 28 | hull |
| CountryChurch_Kudzu_Rear | kudzu mass hugging the rear wall (z 8.5..11) | 5 × 4 × 2.5 | 5, 2, 9.75 | #5A7830 + #384820 + #7C9648 | 380 | hull |
| CountryChurch_Kudzu_Front | kudzu mass hugging the west wall (x -7.5..-5) | 2.5 × 3 × 3 | -6.25, 1.5, -2 | #5A7830 + #384820 + #7C9648 | 320 | hull |

## Ink (all hulled parts, class thickness 0.030 m)

- **Ink mesh:** `CountryChurch_ink`
- Solidify 0.018 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Class ink thickness from `models/STYLE_BLENDER.md` (building = 0.030 m).
- **Hull manifest:** 28 hull, 0 detail parts (28 rows). Hull: CountryChurch_Base_Piers, CountryChurch_Nave_Body, CountryChurch_Roof, CountryChurch_Steeple_Base, CountryChurch_Steeple_Belfry, CountryChurch_Steeple_Spire, CountryChurch_Steeple_Cross, CountryChurch_Steps_Lower, CountryChurch_Steps_Upper, CountryChurch_Steps_Landing, CountryChurch_Door_Leaf_L, CountryChurch_Door_Leaf_R, CountryChurch_Door_Threshold, CountryChurch_Window_Front_L, CountryChurch_Window_Front_R, CountryChurch_Window_NegX_1, CountryChurch_Window_NegX_2, CountryChurch_Window_NegX_3, CountryChurch_Window_PosX_1, CountryChurch_Window_PosX_2, CountryChurch_Window_PosX_3, CountryChurch_Window_Rear_1, CountryChurch_Window_Rear_2, CountryChurch_Sign_Board, CountryChurch_Sign_Post_L, CountryChurch_Sign_Post_R, CountryChurch_Kudzu_Rear, CountryChurch_Kudzu_Front. Detail: none.
- Hull rule: every `hull` row has min dimension ≥ 0.064 m (2 × 0.030 m ink + 0.004 m painted core). `detail` rows are only sub-threshold small parts (max dimension ≤ 0.20 m) left as painted detail on their carrier.
- Ink material `ink`: base #2A1C14, roughness 0.95, metallic 0, specular 0.10, emission 0, alpha 1. Vertex colour `Col` (Byte Color, Face Corner): light (1.00, 1.00, 1.00) for d ≥ 0.20, mid (0.80, 0.75, 0.68) for -0.25 ≤ d < 0.20, dark (0.56, 0.46, 0.38) for d < -0.25, d = dot(face normal, normalize(0.4, 0.5, 0.75)).
- Painted material `mat_country-church`: one 1024 px sRGB hand-painted atlas (2–3 flat value steps, hard brush edges, ink hatching on the dark step), roughness 0.95, metallic 0, specular 0.10, no other maps. Ink coverage max 0.030 m (limit 0.085 m).

## Collision and use

- Collision box: x -7.5..7.5, y 0..12, z -11..11 m — matches Bounds and part-table AABB.
- Game collision: footprint rect 15.0 × 22.0 m from `building_overrides.json` (`collide: true`); mesh stays inside it.
- Player use: First Community Church (First Light) landmark; front steps and doors face -Z, steeple is the tall silhouette from the road.

## Sheet traps

- No lettering on the sign board: blank face only.
- Kudzu is one hulled mass per corner (not leaf cards); the rear-right leaf cluster dropped in the old build is not a separate part.
- Class ink is 0.030 m: every hulled part is at least 0.064 m thick (cross 0.14 m, sign posts 0.14 m, window rows 0.18 m).
- Header depth 22.0 m includes the front steps (z -11.0) and the rear kudzu (z +11.0); origin is the footprint centre, not the old GLB's z -0.63 offset.

## Fix pass 1 notes

- Roof is a solid convex gable prism with a flat soffit at y 5.6 seated on the nave top; gable caps are convex 10-point fans (no flipped/overlapping cap tris).
- Steeple sits on the ridge at z -6.4 (base z -8.0..-4.8) instead of a 2.1 m cantilever in front of the gable.
- Nave wall sides are flat at x ±5.0 / z -7.5..8.5; front/rear windows sit on z -7.5 and 8.5, side windows on x ±5.0, door leaves butt at x 0 with bottom on the threshold (y 0.68) and back on the wall, threshold sits on the landing.
- Steps are solid blocks to the ground; landing and upper step bear face-to-face on the lower step and the ground; no void under the landing.
- Sign posts stand behind the board (front face on the board back z -8.28); kudzu masses lie outside the wall planes (rear z >= 8.5, front x <= -5.0) and touch them at their full rings.
- Door leaves are two mirrored halves of one shared pointed arch.
- Faces whose box mapping would stretch more than 3x use an isotropic sub-rect of their tile (no stretched texels); mild faces keep the full tile.
- Atlas luma floor 40 hard gate (lift_luma); ink material follows the shared style rule (roughness 1.0, specular 0, no `COLOR_0`).
- Honest shapes: the belfry is a closed louvered tower (painted slats, no bell); the cross is a cross finial (post + painted motif) inside its 0.14 x 0.5 x 0.14 AABB.

## Done when

- [ ] Bounds: x -7.5..7.5, y 0..12, z -11..11 m
- [ ] Collision box matches Bounds: x -7.5..7.5, y 0..12, z -11..11 m
- [ ] Budget: paint tris 5980 / cap 6000; ink tris 5980; total 11960 / cap 20000; draws 2 / max 3; materials 2 / max 2; atlas 1024 px; GLB < 1536 KB
- [ ] Hull manifest: 28 hull, 0 detail parts (see Ink)

## Roof pass (pass 5)

- Roof seams are 12 mm raised geometry; ridge cap and both eave gutters are real boxes on `CountryChurch_Roof` (11.12 x 3.18 x 17 m, 736 tris). Roof/spire/belfry tiles use 3 clean value bands, crisp seam lines and fastener marks (no hatch, blobs or wear smears).

<!-- ROOF-PASS-5-country-church -->

## Doors and windows pass (pass 6)

- Doors sit 60 mm recessed behind a raised frame, header and lintel cap on `CountryChurch_Nave_Body` (848 tris). All 10 windows get a raised stone sill; the 4 front/rear windows also a raised lintel. Door, threshold and window tiles use 3 clean value bands, crisp pane/panel seams and fastener marks.

<!-- DOORS-PASS-6-country-church -->

## Walls and trim pass (pass 7)

- `CountryChurch_Nave_Body` carries 12 mm sawtooth clapboard lap geometry in its profile rings, 4 raised corner boards and a split raised sill band (920 tris). Nave, piers, clapboard and sign tiles use 3 clean value bands, crisp seam/joint lines and fastener marks.

<!-- WALLS-PASS-7-country-church -->

## Ground and pad pass (pass 8)

- `CountryChurch_Steps_Lower` gets a concrete apron slab, and `Steps_Upper` / `Steps_Landing` get raised stone nosings (48/48/60 tris). Stone tile uses 3 clean value bands, crisp block joints and dowel marks.

<!-- GROUND-PASS-8-country-church -->

## Roof fix round 2 (pass 9)

- Gate ink cap 45 mm: layout `INK_T` set to 0.018 m (cap 2.5*INK_T = 45 mm). `Steeple_Cross` tile rewritten clean (3 value bands, crisp cross motif, fasteners; hatch and wear removed).

<!-- ROOF-R2-9 -->

## Doors fix round 2 (pass 10)

- Nave_Body prism front face is z -7.74. Door leaves moved to z -7.96..-7.76 (centre -7.86) and threshold to z -7.945. Raised door frame, header and lintel cap moved to z -8.02..-7.74 (protruding from the wall face); door leaves sit 60 mm recessed inside the frame. Front windows and sill/lintel frames moved to z centre -7.90 (frames z -8.05..-7.75).

<!-- DOORS-R2-10 -->

## Walls fix round 2 (pass 11)

- Corner boards and sill band moved out of the wall body: front boards and sill band to z -7.90..-7.74, rear boards to z 8.58..8.74. Nave_Body AABB z -8.05..8.74. Kudzu tile rewritten clean (3 value bands, crisp diamond leaf clusters and vine stems; hatch, blobs and wear removed).

<!-- WALLS-R2-11 -->

## Ground fix round 2 (pass 12)

- Steps_Lower apron replaced by a raised top tread pad (y 0.20..0.22, x -2.3..2.3, z -11.0..-10.6). Steps_Upper nosing moved to y 0.42..0.45, z -10.24..-10.02; Steps_Landing nosing moved to y 0.62..0.65, z -9.24..-9.02. All step extras now sit proud of their blocks.

<!-- GROUND-R2-12 -->
