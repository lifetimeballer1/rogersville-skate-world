# country-church

- **Ref:** `concept_art/buildings/country-church.jpg` (First Community Church / First Light); `concept_art/models.json` `country-church`; `models/README.md` batch 2; `data/game/building_overrides.json` `country-church`. **Id:** `country-church` (wired, footprint 15 × 22 m). **File:** `models/country-church/country-church.glb` (replaces the old GLB).
- **One line:** White clapboard country church: rectangular nave with steep gable roof, white bell steeple with plain cross, tall narrow windows (some boarded), front steps, blank sign board on posts and kudzu on two corners.
- **Class:** building
- **Ink thickness:** 0.030 m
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
| CountryChurch_Nave_Body | white clapboard box | 10 × 5 × 16 | 0, 3.1, 0.5 | #D6C3A3 + #A8946F peeling paint | 800 | hull |
| CountryChurch_Roof | steep gable roof prism + gable ends | 11 × 3 × 17 | 0, 7.1, 0.5 | #8B939C + #A6512A rust streaks | 700 | hull |
| CountryChurch_Steeple_Base | square tower base | 3.2 × 3.6 × 3.2 | 0, 7.4, -8.5 | #D6C3A3 + #A8946F | 260 | hull |
| CountryChurch_Steeple_Belfry | open belfry with louver paint | 2.6 × 1.4 × 2.6 | 0, 9.9, -8.5 | #D6C3A3 + #43332A louver shadow | 240 | hull |
| CountryChurch_Steeple_Spire | steeple spire, 8-sided | 1.8 × 0.9 × 1.8 | 0, 11.05, -8.5 | #8B939C + #A6512A rust | 140 | hull |
| CountryChurch_Steeple_Cross | plain cross | 0.14 × 0.5 × 0.14 | 0, 11.75, -8.5 | #6A5040 | 36 | hull |
| CountryChurch_Steps_Lower | stone step | 4.6 × 0.2 × 1 | 0, 0.1, -10.5 | #B4B2A6 | 36 | hull |
| CountryChurch_Steps_Upper | stone step | 4.2 × 0.2 × 1 | 0, 0.3, -9.7 | #B4B2A6 | 36 | hull |
| CountryChurch_Steps_Landing | stone landing | 4 × 0.2 × 1.7 | 0, 0.5, -8.35 | #B4B2A6 | 48 | hull |
| CountryChurch_Door_Leaf_L | double door leaf | 1.1 × 2.6 × 0.2 | -0.56, 1.9, -7.6 | #6A5040 + #43332A panels | 150 | hull |
| CountryChurch_Door_Leaf_R | double door leaf | 1.1 × 2.6 × 0.2 | 0.56, 1.9, -7.6 | #6A5040 + #43332A panels | 150 | hull |
| CountryChurch_Door_Threshold | worn threshold | 2.6 × 0.1 × 0.3 | 0, 0.65, -7.6 | #907060 | 28 | hull |
| CountryChurch_Window_Front_L | tall narrow window, glass + trim | 1.4 × 2.8 × 0.18 | -3.2, 3.3, -7.6 | #3B4A5A glass + #D6C3A3 trim | 200 | hull |
| CountryChurch_Window_Front_R | tall narrow window, glass + trim | 1.4 × 2.8 × 0.18 | 3.2, 3.3, -7.6 | #3B4A5A glass + #D6C3A3 trim | 200 | hull |
| CountryChurch_Window_NegX_1 | tall narrow window, glass + trim | 0.18 × 2.8 × 1.4 | -5.07, 3.3, -4 | #3B4A5A glass + #D6C3A3 trim | 200 | hull |
| CountryChurch_Window_NegX_2 | tall narrow window, glass + trim | 0.18 × 2.8 × 1.4 | -5.07, 3.3, 0.5 | #3B4A5A glass + #D6C3A3 trim | 200 | hull |
| CountryChurch_Window_NegX_3 | tall narrow window, glass + trim | 0.18 × 2.8 × 1.4 | -5.07, 3.3, 5 | #3B4A5A glass + #D6C3A3 trim | 200 | hull |
| CountryChurch_Window_PosX_1 | tall narrow window, glass + trim | 0.18 × 2.8 × 1.4 | 5.07, 3.3, -4 | #3B4A5A glass + #D6C3A3 trim | 200 | hull |
| CountryChurch_Window_PosX_2 | tall narrow window, boarded | 0.18 × 2.8 × 1.4 | 5.07, 3.3, 0.5 | #6A5040 boards + #D6C3A3 trim | 200 | hull |
| CountryChurch_Window_PosX_3 | tall narrow window, glass + trim | 0.18 × 2.8 × 1.4 | 5.07, 3.3, 5 | #3B4A5A glass + #D6C3A3 trim | 200 | hull |
| CountryChurch_Window_Rear_1 | tall narrow window, boarded | 1.4 × 2.8 × 0.18 | -2.4, 3.3, 8.6 | #6A5040 boards + #D6C3A3 trim | 200 | hull |
| CountryChurch_Window_Rear_2 | tall narrow window, glass + trim | 1.4 × 2.8 × 0.18 | 2.4, 3.3, 8.6 | #3B4A5A glass + #D6C3A3 trim | 200 | hull |
| CountryChurch_Sign_Board | blank sign board | 1.4 × 0.8 × 0.14 | -2.62, 1, -8.35 | #6A5040 + #D6C3A3 blank face | 60 | hull |
| CountryChurch_Sign_Post_L | sign post | 0.14 × 1 × 0.14 | -3.15, 0.5, -8.35 | #6A5040 | 28 | hull |
| CountryChurch_Sign_Post_R | sign post | 0.14 × 1 × 0.14 | -2.1, 0.5, -8.35 | #6A5040 | 28 | hull |
| CountryChurch_Kudzu_Rear | kudzu mass, rear corner | 3 × 4 × 3 | 6, 2, 9.5 | #5A7830 + #384820 + #7C9648 | 380 | hull |
| CountryChurch_Kudzu_Front | kudzu mass, front corner | 3 × 3 × 2 | -6, 1.5, -2 | #5A7830 + #384820 + #7C9648 | 320 | hull |

## Ink (all hulled parts, class thickness 0.030 m)

- **Ink mesh:** `CountryChurch_ink`
- Solidify 0.030 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Class ink thickness from `models/STYLE_BLENDER.md` (building = 0.030 m).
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

## Done when

- [ ] Bounds: x -7.5..7.5, y 0..12, z -11..11 m
- [ ] Collision box matches Bounds: x -7.5..7.5, y 0..12, z -11..11 m
- [ ] Budget: paint tris 5620 / cap 6000; ink tris 5620; total 11240 / cap 20000; draws 2 / max 3; materials 2 / max 2; atlas 1024 px; GLB < 1536 KB
- [ ] Hull manifest: 28 hull, 0 detail parts (see Ink)
