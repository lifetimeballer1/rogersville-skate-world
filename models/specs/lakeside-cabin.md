# lakeside-cabin

- **Ref:** `concept_art/buildings/lakeside-cabin.jpg`; `concept_art/models.json` `lakeside-cabin`; `models/README.md` batch 2; `data/game/building_overrides.json` `lakeside-cabin`. **Id:** `lakeside-cabin` (wired, footprint 10 × 8 m). **File:** `models/lakeside-cabin/lakeside-cabin.glb` (replaces the old GLB).
- **One line:** Small lakeside fishing cabin: one room on cinder blocks with weathered brown wood siding, rusted tin roof, covered porch with a sagging screen door, firewood stack, paddle, fishing net, rain barrel, moss and reeds.
- **Class:** building
- **Ink thickness:** 0.030 m
- **Size (W × D × H):** 10 × 8 × 4.5 m
- **Bounds (x, y, z):** x -5..5, y 0..4.5, z -4..4 m
- **Collision box:** x -5..5, y 0..4.5, z -4..4 m

## Size, grid, origin

- W × D × H: 10 × 8 × 4.5 m (header = part-table bounds = collision box = Done-when bounds).
- Footprint 10.0 × 8.0 m (`building_overrides.json` footprint `[10, 8]`); height 4.5 m to the stovepipe top (eaves 2.9 m, ridge 4.3 m).
- Origin: ground centre of the footprint, front -Z (+Y up; Blender front +Y). Root node `lakeside-cabin`. Porch and door face -Z; the rear wall faces +Z.
- **Mesh nodes (2 draws):** `LakesideCabin_Paint`, `LakesideCabin_ink`. Node contract: root `lakeside-cabin`, paint mesh `LakesideCabin_Paint`, ink mesh `LakesideCabin_ink`; door nodes `LakesideCabin_Door_Slab`, `LakesideCabin_Door_Threshold`, `LakesideCabin_Door_Knob`; window nodes `LakesideCabin_Win_Front_L`, `LakesideCabin_Win_Front_R`, `LakesideCabin_Win_Side_R`. No game code reads cabin door/window nodes yet; keep these names.
- Existing GLB baseline: paint 5,418 tris, ink 5,390, total 10,808, 159/160 hull parts, 1 skipped (`Door_Knob`, 0.07 m), 0 dropped, 1024 atlas, 862 KB, paint bounds 9.08 × 4.89 × 8.07 m. This spec sets the footprint to 10.0 × 8.0 m, height 4.5 m and paint budget 4,470 tris (4,446 hull + 24 detail).

## Parts (painted mesh `LakesideCabin_Paint`, one atlas `mat_lakeside-cabin`, 1024 px; hull rule in Ink)
### LakesideCabin_Paint

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| LakesideCabin_Foundation | cinder-block piers + skirting | 6 × 0.5 × 4 | 0, 0.25, 0.8 | #8C7A64 + #5A7830 moss | 180 | hull |
| LakesideCabin_Cabin_Body | weathered wood siding box | 6 × 2.4 × 4 | 0, 1.7, 0.8 | #6A5040 + #43332A + #907060 | 780 | hull |
| LakesideCabin_Main_Roof | rusted tin gable roof prism | 7 × 1.4 × 5 | 0, 3.6, 0.8 | #8B939C + #A6512A rust streaks | 640 | hull |
| LakesideCabin_Chimney | stovepipe, 8-sided | 0.16 × 0.7 × 0.16 | 1.6, 4.15, 1.2 | #56606A | 60 | hull |
| LakesideCabin_Porch_Deck | timber porch deck | 6 × 0.24 × 2.4 | 0, 0.12, -2.4 | #907060 + #6A5040 | 160 | hull |
| LakesideCabin_Porch_Post_L | porch post | 0.16 × 2 × 0.16 | -2.8, 1.24, -3.5 | #6A5040 | 48 | hull |
| LakesideCabin_Porch_Post_R | porch post | 0.16 × 2 × 0.16 | 2.8, 1.24, -3.5 | #6A5040 | 48 | hull |
| LakesideCabin_Porch_Beam | porch beam | 6 × 0.18 × 0.18 | 0, 2.33, -3.5 | #6A5040 | 48 | hull |
| LakesideCabin_Porch_Roof | sagging tin porch roof | 6.2 × 0.16 × 3 | 0, 2.5, -2.3 | #8B939C + #A6512A | 320 | hull |
| LakesideCabin_Porch_Step | timber step | 1.8 × 0.16 × 0.5 | 0.4, 0.08, -3.75 | #907060 | 28 | hull |
| LakesideCabin_Door_Slab | screen door slab | 1 × 2 × 0.14 | -1.4, 1.24, -1.2 | #6A5040 + #B59E78 screen paint | 180 | hull |
| LakesideCabin_Door_Threshold | worn threshold | 1.2 × 0.1 × 0.22 | -1.4, 0.19, -1.2 | #907060 | 24 | hull |
| LakesideCabin_Door_Knob | door knob | 0.06 × 0.06 × 0.06 | -1, 1.15, -1.3 | #56606A | 24 | detail |
| LakesideCabin_Win_Front_L | window, glass + frame | 0.9 × 1.2 × 0.14 | -2.4, 1.7, -1.2 | #3B4A5A glass + #D6C3A3 frame | 160 | hull |
| LakesideCabin_Win_Front_R | window, glass + frame | 1.4 × 1.2 × 0.14 | 0.9, 1.7, -1.2 | #3B4A5A glass + #D6C3A3 frame | 200 | hull |
| LakesideCabin_Win_Side_R | window, glass + frame | 0.14 × 1.2 × 1.2 | 3, 1.7, 0 | #3B4A5A glass + #D6C3A3 frame | 160 | hull |
| LakesideCabin_Paddle | canoe paddle leaning by door | 0.18 × 1.6 × 0.14 | 2.2, 1.04, -1.27 | #907060 + #B59E78 blade | 90 | hull |
| LakesideCabin_Firewood | stacked firewood under lean-to | 2 × 1.6 × 2 | -4, 0.8, 1 | #6A5040 + #43332A ends | 420 | hull |
| LakesideCabin_RainBarrel | rain barrel, 12-sided | 0.8 × 1 × 0.8 | 3.4, 0.5, 2.2 | #56606A + #A6512A hoops | 180 | hull |
| LakesideCabin_FishingNet | hanging fishing net | 0.2 × 1.4 × 1.4 | 3.9, 1.6, 2.2 | #B59E78 + #7C6A4E | 240 | hull |
| LakesideCabin_Reeds | reed clump | 1 × 1 × 1.2 | 4.5, 0.5, 2 | #6E7048 + #8C8F63 | 260 | hull |
| LakesideCabin_Moss | moss clump at rear base | 1.6 × 0.5 × 1.2 | -1.5, 0.25, 3.4 | #5A7830 + #384820 | 220 | hull |

## Ink (all hulled parts, class thickness 0.030 m)

- **Ink mesh:** `LakesideCabin_ink`
- Solidify 0.030 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Class ink thickness from `models/STYLE_BLENDER.md` (building = 0.030 m).
- **Hull manifest:** 21 hull, 1 detail parts (22 rows). Hull: LakesideCabin_Foundation, LakesideCabin_Cabin_Body, LakesideCabin_Main_Roof, LakesideCabin_Chimney, LakesideCabin_Porch_Deck, LakesideCabin_Porch_Post_L, LakesideCabin_Porch_Post_R, LakesideCabin_Porch_Beam, LakesideCabin_Porch_Roof, LakesideCabin_Porch_Step, LakesideCabin_Door_Slab, LakesideCabin_Door_Threshold, LakesideCabin_Win_Front_L, LakesideCabin_Win_Front_R, LakesideCabin_Win_Side_R, LakesideCabin_Paddle, LakesideCabin_Firewood, LakesideCabin_RainBarrel, LakesideCabin_FishingNet, LakesideCabin_Reeds, LakesideCabin_Moss. Detail: LakesideCabin_Door_Knob.
- Hull rule: every `hull` row has min dimension ≥ 0.064 m (2 × 0.030 m ink + 0.004 m painted core). `detail` rows are only sub-threshold small parts (max dimension ≤ 0.20 m) left as painted detail on their carrier.
- Ink material `ink`: base #2A1C14, roughness 0.95, metallic 0, specular 0.10, emission 0, alpha 1. Vertex colour `Col` (Byte Color, Face Corner): light (1.00, 1.00, 1.00) for d ≥ 0.20, mid (0.80, 0.75, 0.68) for -0.25 ≤ d < 0.20, dark (0.56, 0.46, 0.38) for d < -0.25, d = dot(face normal, normalize(0.4, 0.5, 0.75)).
- Painted material `mat_lakeside-cabin`: one 1024 px sRGB hand-painted atlas (2–3 flat value steps, hard brush edges, ink hatching on the dark step), roughness 0.95, metallic 0, specular 0.10, no other maps. Ink coverage max 0.030 m (limit 0.085 m).

## Collision and use

- Collision box: x -5..5, y 0..4.5, z -4..4 m — matches Bounds and part-table AABB.
- Game collision: footprint rect 10.0 × 8.0 m from `building_overrides.json` (`collide: true`); mesh stays inside it.
- Player use: lakeside fishing cabin landmark; porch and door face -Z, firewood lean-to on the -X side, rain barrel/net/reeds on the +X side.

## Sheet traps

- No lettering or signs; the screen door is painted, not transparent geometry.
- Class ink is 0.030 m: every hulled part is at least 0.064 m thick (stovepipe 0.16 m, porch posts 0.16 m, paddle 0.14 m). Only the 0.06 m door knob is a `detail` row.
- The firewood stack, rain barrel, net and reeds are hulled masses, not thin cards; moss is a low hulled clump.
- Header depth 8.0 m runs from the porch step (z -4.0) to the rear moss (z +4.0); origin is the footprint centre.

## Done when

- [ ] Bounds: x -5..5, y 0..4.5, z -4..4 m
- [ ] Collision box matches Bounds: x -5..5, y 0..4.5, z -4..4 m
- [ ] Budget: paint tris 4470 / cap 6000; ink tris 4446; total 8916 / cap 20000; draws 2 / max 3; materials 2 / max 2; atlas 1024 px; GLB < 1536 KB
- [ ] Hull manifest: 21 hull, 1 detail parts (see Ink)
