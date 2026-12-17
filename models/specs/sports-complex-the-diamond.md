# sports-complex-the-diamond

- **Ref:** `refs/roger-sports-complex-the-diamond-ref-sheet.webp` (The Diamond sports complex sheet, Drive Refs); old planned id `sports-complex-fieldhouse` in `concept_art/MODEL_LIST.md`. **Id:** `sports-complex-the-diamond` — not wired: needs a placement row in `data/game/building_overrides.json` (see below). **File:** `models/sports-complex-the-diamond/sports-complex-the-diamond.glb`.
- **One line:** The Diamond baseball landmark module: mown grass field slab, dirt diamond infield with chalk lines, home plate and bases, pitcher mound, chain-link backstop, covered four-row bleachers, two roofed dugouts with benches, outfield fence with locked gate, blank scoreboard on posts and four four-lamp light poles.
- **Class:** building
- **Ink thickness:** 0.03 m
- **Size (W × D × H):** 40 × 40 × 9.2 m
- **Bounds (x, y, z):** x -20..20, y 0..9.2, z -20..20 m
- **Collision box:** x -20..20, y 0..9.2, z -20..20 m

## Size, grid, origin

- W × D × H: 40 × 40 × 9.2 m (header = part-table bounds = collision box = Done-when bounds).
- Sheet gives a full 90 ft diamond with 300–320 ft fences (~95 m fence to fence): that does not fit one swappable town model. This spec is the 40 × 40 m Diamond landmark module (about 1/3 sheet scale): infield diamond 12 m base paths, backstop, bleachers, two dugouts, outfield fence, scoreboard and four light poles.
- Height 9.2 m is the light-rack top (scoreboard top 6.9 m, backstop top 3.2 m, bleacher canopy 3.5 m). Field slab 40 × 40 m; infield dirt 20 × 20 m; backstop 10 m wide; bleachers 12 m wide; outfield fence 38 m along z 19.5.
- Origin: ground centre of the field footprint, front -Z (+Y up; Blender front +Y). Root node `sports-complex-the-diamond`. Home plate and backstop face -Z; outfield fence and scoreboard are at +Z.
- **Mesh nodes (2 draws):** `Diamond_Paint`, `Diamond_ink`. Node contract: root `sports-complex-the-diamond`, paint mesh `Diamond_Paint`, ink mesh `Diamond_ink`; notable nodes `Backstop_Fence`, `Bleacher_Base`, `Dugout_L_Wall`, `Dugout_R_Wall`, `Outfield_Fence_Main`, `Outfield_Gate`, `Scoreboard_Board`, `Light_Pole_1..4_Head`. No game code reads these nodes yet; keep these names.
- Game placement: not wired. Old planned slot `sports-complex-fieldhouse` is a different reserved id (no row); the code lane adds a `building_overrides.json` row for `sports-complex-the-diamond` (footprint `[40, 40]`, clear `[0, 0]`, pad 0, old null, collide false because the field is walkable; fence, backstop, bleachers and dugouts need per-part colliders game-side). Keep out of `MODEL_IDS`.

## Parts (painted mesh `Diamond_Paint`, one atlas `mat_sports-complex-the-diamond`, 1024 px; hull rule in Ink)

### Diamond_Paint

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| Field_Slab | mown grass and dirt field slab with raised front edge curb strip | 40 × 0.28 × 40 | 0, 0.14, 0 | #6E7048 + #384820 mowing paint + #8C8F63 | 316 | hull |
| Infield_Dirt | diamond infield dirt slab with raised base-path edge band, chalk lines paint | 20 × 0.14 × 20 | 0, 0.27, 1 | #A6512A + #C97A3F + #D6C3A3 chalk + #8C7A64 | 156 | hull |
| Home_Plate | home plate | 0.5 × 0.08 × 0.5 | 0, 0.32, -7.5 | #D6C3A3 + #A8946F | 40 | hull |
| Base_First | first base | 0.4 × 0.08 × 0.4 | 8.49, 0.32, 0.99 | #E8E1CF + #A8946F | 40 | hull |
| Base_Second | second base | 0.4 × 0.08 × 0.4 | 0, 0.32, 9.48 | #E8E1CF + #A8946F | 40 | hull |
| Base_Third | third base | 0.4 × 0.08 × 0.4 | -8.49, 0.32, 0.99 | #E8E1CF + #A8946F | 40 | hull |
| Pitcher_Mound | raised pitcher mound, 8-sided, with raised rim strips | 2.6 × 0.16 × 2.6 | 0, 0.36, -0.4 | #A6512A + #C97A3F + #D6C3A3 rubber paint | 84 | hull |
| Backstop_Fence | chain-link backstop panel with raised plinth band | 10 × 2.8 × 0.16 | 0, 1.6, -11.5 | #8B939C + #56606A diamond paint + #A6512A rust | 256 | hull |
| Backstop_Post_L | steel backstop post | 0.12 × 3 × 0.12 | -5, 1.7, -11.5 | #56606A + #8B939C | 40 | hull |
| Backstop_Post_R | steel backstop post | 0.12 × 3 × 0.12 | 5, 1.7, -11.5 | #56606A + #8B939C | 40 | hull |
| Backstop_TopRail | steel backstop top rail | 10.2 × 0.12 × 0.12 | 0, 3.06, -11.5 | #56606A + #8B939C | 50 | hull |
| Bleacher_Base | concrete bleacher plinth | 12 × 0.4 × 3.4 | 0, 0.4, -14.2 | #B4B2A6 + #8C7A64 | 120 | hull |
| Bleacher_Step_1 | weathered bleacher row | 12 × 0.25 × 1 | 0, 0.725, -13.2 | #6E7048 seat + #56606A frame + #A6512A rust | 90 | hull |
| Bleacher_Step_2 | weathered bleacher row | 12 × 0.5 × 1 | 0, 0.85, -14.2 | #6E7048 seat + #56606A frame | 90 | hull |
| Bleacher_Step_3 | weathered bleacher row | 12 × 0.75 × 1 | 0, 0.975, -15.2 | #6E7048 seat + #56606A frame | 90 | hull |
| Bleacher_Step_4 | weathered bleacher row | 12 × 1 × 0.8 | 0, 1.1, -16.1 | #6E7048 seat + #56606A frame | 90 | hull |
| Bleacher_Canopy | standing-seam bleacher canopy roof with ridge cap and gutter | 12.4 × 0.33 × 3.72 | 0, 3.365, -14.2 | #8B939C + #56606A + #A6512A rust accents | 390 | hull |
| Bleacher_Post_1 | bleacher canopy post | 0.14 × 2.7 × 0.14 | -5.9, 1.95, -12.7 | #56606A | 40 | hull |
| Bleacher_Post_2 | bleacher canopy post | 0.14 × 2.7 × 0.14 | 5.9, 1.95, -12.7 | #56606A | 40 | hull |
| Bleacher_Post_3 | bleacher canopy post | 0.14 × 2.7 × 0.14 | -5.9, 1.95, -15.7 | #56606A | 40 | hull |
| Bleacher_Post_4 | bleacher canopy post | 0.14 × 2.7 × 0.14 | 5.9, 1.95, -15.7 | #56606A | 40 | hull |
| Dugout_L_Wall | dugout back wall with raised plinth band and floor slab lip | 0.58 × 2.2 × 4.6 | -16.85, 1.3, 1 | #6E7048 + #D6C3A3 + #43332A | 168 | hull |
| Dugout_L_Roof | standing-seam dugout roof with ridge cap, fascia and gutter | 2.52 × 0.37 × 5 | -15.8, 2.445, 1 | #8B939C + #56606A + #A6512A rust accents | 388 | hull |
| Dugout_L_Post_1 | dugout front post | 0.14 × 2.2 × 0.14 | -14.7, 1.3, -1.3 | #6A5040 | 40 | hull |
| Dugout_L_Post_2 | dugout front post | 0.14 × 2.2 × 0.14 | -14.7, 1.3, 3.3 | #6A5040 | 40 | hull |
| Dugout_L_Bench | dugout bench | 0.5 × 0.5 × 4 | -16.4, 0.45, 1 | #6A5040 + #907060 | 100 | hull |
| Dugout_R_Wall | dugout back wall with raised plinth band and floor slab lip | 0.58 × 2.2 × 4.6 | 16.85, 1.3, 1 | #6E7048 + #D6C3A3 + #43332A | 168 | hull |
| Dugout_R_Roof | standing-seam dugout roof with ridge cap, fascia and gutter | 2.52 × 0.37 × 5 | 15.8, 2.445, 1 | #8B939C + #56606A + #A6512A rust accents | 388 | hull |
| Dugout_R_Post_1 | dugout front post | 0.14 × 2.2 × 0.14 | 14.7, 1.3, -1.3 | #6A5040 | 40 | hull |
| Dugout_R_Post_2 | dugout front post | 0.14 × 2.2 × 0.14 | 14.7, 1.3, 3.3 | #6A5040 | 40 | hull |
| Dugout_R_Bench | dugout bench | 0.5 × 0.5 × 4 | 16.4, 0.45, 1 | #6A5040 + #907060 | 100 | hull |
| Outfield_Fence_Main | outfield chain-link fence panel with raised top rail | 38 × 2.72 × 0.16 | 0, 1.56, 19.5 | #8B939C + #56606A diamond paint + #6E7048 wall pad paint + #A6512A rust | 416 | hull |
| Outfield_Post_1 | outfield fence post | 0.2 × 2.9 × 0.2 | -18.9, 1.65, 19.5 | #56606A + #A6512A | 44 | hull |
| Outfield_Post_2 | outfield fence post | 0.2 × 2.9 × 0.2 | -9.5, 1.65, 19.5 | #56606A + #A6512A | 44 | hull |
| Outfield_Post_3 | outfield fence post | 0.2 × 2.9 × 0.2 | 9.5, 1.65, 19.5 | #56606A + #A6512A | 44 | hull |
| Outfield_Post_4 | outfield fence post | 0.2 × 2.9 × 0.2 | 18.9, 1.65, 19.5 | #56606A + #A6512A | 44 | hull |
| Outfield_Gate | outfield gate with double recessed leaves in raised frame, inset vision glass, sill, lintel, handle and lock | 3 × 2.4 × 0.16 | 0, 1.4, 19.64 | #56606A + #8B939C + #C9AA56 lock paint | 318 | hull |
| Scoreboard_Post_L | scoreboard steel post with raised base collar | 0.28 × 4.5 × 0.28 | -2.4, 2.45, 18.7 | #56606A | 56 | hull |
| Scoreboard_Post_R | scoreboard steel post with raised base collar | 0.28 × 4.5 × 0.28 | 2.4, 2.45, 18.7 | #56606A | 56 | hull |
| Scoreboard_Board | blank scoreboard panel with painted grid, no text | 6 × 2.4 × 0.3 | 0, 5.7, 18.7 | #6E7048 frame + #56606A board + #D6C3A3 blank panel lines | 420 | hull |
| Light_Pole_1_Shaft | steel light pole, 8-sided, raised base collar | 0.28 × 8.4 × 0.28 | -16, 4.4, 12 | #56606A + #8B939C + #A6512A rust | 106 | hull |
| Light_Pole_1_Head | four-lamp rack, warm lens paint | 1.8 × 0.6 × 0.24 | -16, 8.9, 12 | #8B939C + #56606A + #D6C3A3 / #E8A43A lamps paint | 130 | hull |
| Light_Pole_2_Shaft | steel light pole, 8-sided, raised base collar | 0.28 × 8.4 × 0.28 | 16, 4.4, 12 | #56606A + #8B939C + #A6512A rust | 106 | hull |
| Light_Pole_2_Head | four-lamp rack, warm lens paint | 1.8 × 0.6 × 0.24 | 16, 8.9, 12 | #8B939C + #56606A + #D6C3A3 / #E8A43A lamps paint | 130 | hull |
| Light_Pole_3_Shaft | steel light pole, 8-sided, raised base collar | 0.28 × 8.4 × 0.28 | -16, 4.4, -12 | #56606A + #8B939C + #A6512A rust | 106 | hull |
| Light_Pole_3_Head | four-lamp rack, warm lens paint | 1.8 × 0.6 × 0.24 | -16, 8.9, -12 | #8B939C + #56606A + #D6C3A3 / #E8A43A lamps paint | 130 | hull |
| Light_Pole_4_Shaft | steel light pole, 8-sided, raised base collar | 0.28 × 8.4 × 0.28 | 16, 4.4, -12 | #56606A + #8B939C + #A6512A rust | 106 | hull |
| Light_Pole_4_Head | four-lamp rack, warm lens paint | 1.8 × 0.6 × 0.24 | 16, 8.9, -12 | #8B939C + #56606A + #D6C3A3 / #E8A43A lamps paint | 130 | hull |

## Ink (all hulled parts, class thickness 0.03 m)

- **Ink mesh:** `Diamond_ink`
- Solidify 0.03 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Class ink thickness from `models/STYLE_BLENDER.md` (building = 0.03 m).
- **Hull manifest:** 48 hull, 0 detail parts (48 rows). Hull: Field_Slab, Infield_Dirt, Home_Plate, Base_First, Base_Second, Base_Third, Pitcher_Mound, Backstop_Fence, Backstop_Post_L, Backstop_Post_R, Backstop_TopRail, Bleacher_Base, Bleacher_Step_1, Bleacher_Step_2, Bleacher_Step_3, Bleacher_Step_4, Bleacher_Canopy, Bleacher_Post_1, Bleacher_Post_2, Bleacher_Post_3, Bleacher_Post_4, Dugout_L_Wall, Dugout_L_Roof, Dugout_L_Post_1, Dugout_L_Post_2, Dugout_L_Bench, Dugout_R_Wall, Dugout_R_Roof, Dugout_R_Post_1, Dugout_R_Post_2, Dugout_R_Bench, Outfield_Fence_Main, Outfield_Post_1, Outfield_Post_2, Outfield_Post_3, Outfield_Post_4, Outfield_Gate, Scoreboard_Post_L, Scoreboard_Post_R, Scoreboard_Board, Light_Pole_1_Shaft, Light_Pole_1_Head, Light_Pole_2_Shaft, Light_Pole_2_Head, Light_Pole_3_Shaft, Light_Pole_3_Head, Light_Pole_4_Shaft, Light_Pole_4_Head. Detail: none.
- Hull rule: every `hull` row has min dimension ≥ 0.064 m (2 × 0.03 m ink + 0.004 m painted core). `detail` rows are only sub-threshold small parts (max dimension ≤ 0.20 m) left as painted detail on their carrier.
- Ink material `ink`: base #2A1C14, roughness 1.0, metallic 0, specular 0, emission 0, alpha 1, backface culling ON, no `COLOR_0`. Paint `Col` (Byte Color, Face Corner) holds the 3 value steps: light (1.00, 1.00, 1.00) for d ≥ 0.20, mid (0.80, 0.75, 0.68) for -0.25 ≤ d < 0.20, dark (0.56, 0.46, 0.38) for d < -0.25, d = dot(face normal, normalize(0.4, 0.5, 0.75)).
- Painted material `mat_sports-complex-the-diamond`: one 1024 px sRGB hand-painted atlas (2–3 flat value steps, hard brush edges, ink hatching on the dark step), roughness 0.95, metallic 0, specular 0.10, doubleSided true, atlas multiplied by paint `Col`, no other maps. Ink growth cap 0.045 m, ink top clamped at 9.230 m; UVs aspect-fit per face.

## Collision and use

- Collision box: x -20..20, y 0..9.2, z -20..20 m — matches Bounds and part-table AABB.
- Game collision: field is walkable (placement row `collide: false`); solid backstop, bleachers, dugouts, outfield fence and light poles need per-part colliders game-side. Mesh stays inside 40.0 × 40.0 × 9.2 m.
- Player use: sports complex landmark; infield and home plate on -Z, outfield and scoreboard on +Z, dugouts on the -X and +X baselines, four light poles mark the corners of the infield/outfield.

## Sheet traps

- Sheet dimensions are a full 90 ft diamond with 300–320 ft fences: this spec is a 40 × 40 m landmark module, not a 95 m field. Base paths are 12 m; do not scale geometry to the sheet's feet.
- No readable text or logos: 'ROGERSVILLE / THE DIAMOND' scoreboard is a blank panel with painted grid lines only; wall ads on the outfield fence are blank muted paint patches; no brand names, no team marks.
- Field lines, chalk, mowing stripes, dirt wear, rust streaks and weeds are atlas paint only; bases and home plate are the only raised field markers (0.08 m hulled slabs).
- Class ink is 0.030 m: every hulled part is at least 0.064 m thick (backstop/fence panels 0.10–0.12 m, light pole shafts 0.2 m, bleacher and canopy posts 0.14 m, gate 0.16 m, scoreboard 0.3 m).
- Chain-link backstop, outfield fence and gate are solid hulled panels with painted diamond mesh (0.10–0.12 m thick), not transparent cards or wire tubes; outfield gate touches the fence and carries a painted lock.
- Bleacher steps stack on the plinth (y 0.6 base) and touch each other row to row; canopy posts run from plinth top y 0.6 to canopy y 3.3; dugout roofs rest on wall top y 2.4 and posts; benched sit on the slab; light heads sit on shaft tops y 8.6. Nothing floats or is half buried.
- Light lenses are warm bone/ochre paint, not emissive; no transparent or emissive material; roof and steel stay mid-value (#8B939C / #56606A / #6E7048), not near-black.

## Done when

- [ ] Bounds: x -20..20, y 0..9.2, z -20..20 m
- [ ] Collision box matches Bounds: x -20..20, y 0..9.2, z -20..20 m
- [ ] Budget: paint tris 5990 / cap 6000; ink tris 5990; total 11980 / cap 20000; draws 2 / max 3; materials 2 / max 2; atlas 1024 px; GLB < 1536 KB
- [ ] Hull manifest: 48 hull, 0 detail parts (see Ink)

<!-- fixpass1-sports-complex-the-diamond-spec -->

<!-- ROOF-PASS-5-sports-complex-the-diamond -->

<!-- ROOF-PASS-6-sports-complex-the-diamond -->

<!-- DOORS-PASS-6-sports-complex-the-diamond -->

<!-- WALLS-PASS-7-sports-complex-the-diamond -->

<!-- GROUND-PASS-8-sports-complex-the-diamond -->
