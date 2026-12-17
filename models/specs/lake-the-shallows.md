# lake-the-shallows

- **Ref:** `refs/roger-lake-the-shallows-ref-sheet.webp` (The Shallows camp sheet, Drive Refs); old planned id `fishing-pier` in `concept_art/MODEL_LIST.md`. **Id:** `lake-the-shallows` — not wired: needs a placement row in `data/game/building_overrides.json` (see below). **File:** `models/lake-the-shallows/lake-the-shallows.glb`.
- **One line:** The Shallows lakeside survivor camp: 6 m timber dock with piles and lantern, beached wooden rowboat, olive and rust canvas tents, tarp lean-to, stone fire ring with tripod pot, four log benches, split-rail fence, cattail clumps, lily pads, shore rocks and a supply crate on a matte painted lake-and-bank slab.
- **Class:** building
- **Ink thickness:** 0.03 m
- **Size (W × D × H):** 18 × 14 × 2.5 m
- **Bounds (x, y, z):** x -9..9, y 0..2.5, z -7..7 m
- **Collision box:** x -9..9, y 0..2.5, z -7..7 m

## Size, grid, origin

- W × D × H: 18 × 14 × 2.5 m (header = part-table bounds = collision box = Done-when bounds).
- Sheet has no dimensions for the camp scene (location ref sheet). This spec builds an 18 × 14 m camp module with a 2.5 m tent ridge top.
- Dock: 2.6 × 6.0 m deck reaching z -7.0 to the bank at z -1.0, deck top y 0.71; water slab top y 0.20; bank top y 0.30; rowboat 4.2 m long.
- Origin: ground centre of the camp footprint, front -Z (+Y up; Blender front +Y). Root node `lake-the-shallows`. Lake/dock/boat face -Z; bank, tents, fire and fence face +Z.
- **Mesh nodes (2 draws):** `Shallows_Paint`, `Shallows_ink`. No game code reads lake-the-shallows nodes yet; keep these names.
- Game placement: not wired. Related existing rows at The Shallows are `fishing-pier` (footprint `[2.5, 18]`, collide false) and `lakeside-cabin` (`[10, 8]`); `lake-the-shallows` needs its own `building_overrides.json` row (footprint `[18, 14]`, clear `[0, 0]`, pad 0, old null, collide false for a walkable camp).

## Parts (painted mesh `Shallows_Paint`, one atlas `mat_lake-the-shallows`, 1024 px; hull rule in Ink)

### Shallows_Paint

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| Ground_Bank | earth and grass bank slab, shoreline curb, dock approach pad, campfire pad | 18 × 0.3 × 8 | 0, 0.15, 3 | #6A5040 + #6E7048 + #8C8F63 | 456 | hull |
| Water_Slab | shallow lake surface slab, front lip, shore strip, dock apron | 18 × 0.2 × 6 | 0, 0.1, -4 | #4F7C82 + #3B4A5A ripples + #6A5040 shallows | 356 | hull |
| Shore_Rock_1 | shoreline rock cluster | 1.6 × 0.5 × 0.9 | -6.6, 0.45, -1.25 | #8C7A64 + #56606A | 70 | hull |
| Shore_Rock_2 | shoreline rock cluster | 1.2 × 0.4 × 0.8 | -0.4, 0.4, -1.2 | #8C7A64 + #56606A | 60 | hull |
| Shore_Rock_3 | shoreline rock cluster | 1 × 0.36 × 0.9 | 2, 0.38, -1.15 | #8C7A64 + #56606A | 55 | hull |
| Reeds_1 | cattail and reed clump mass | 1.6 × 1.5 × 1.2 | -7.6, 1.05, -0.3 | #6E7048 + #8C8F63 + #43332A seed heads | 100 | hull |
| Reeds_2 | cattail and reed clump mass | 1.4 × 1.3 × 1 | -5.6, 0.95, -0.7 | #6E7048 + #8C8F63 | 90 | hull |
| Reeds_3 | cattail and reed clump mass | 1.4 × 1.3 × 1 | 6.8, 0.95, -0.5 | #6E7048 + #8C8F63 | 90 | hull |
| Reeds_4 | cattail and reed clump mass | 1.2 × 1.2 × 0.9 | 8.2, 0.9, 1.2 | #6E7048 + #8C8F63 | 80 | hull |
| Dock_Deck | timber plank dock deck, raised rim boards | 2.6 × 0.18 × 6 | -2, 0.62, -4 | #907060 + #6A5040 + #5A7830 moss | 284 | hull |
| Dock_Post_1 | dock pile, 8-sided | 0.24 × 1.05 × 0.24 | -3.1, 0.525, -6.5 | #6A5040 + #43332A | 56 | hull |
| Dock_Post_2 | dock pile, 8-sided | 0.24 × 1.05 × 0.24 | -0.9, 0.525, -6.5 | #6A5040 + #43332A | 56 | hull |
| Dock_Post_3 | dock pile, 8-sided | 0.24 × 1.05 × 0.24 | -3.1, 0.525, -3.5 | #6A5040 + #43332A | 56 | hull |
| Dock_Post_4 | dock pile, 8-sided | 0.24 × 1.05 × 0.24 | -0.9, 0.525, -3.5 | #6A5040 + #43332A | 56 | hull |
| Dock_Lantern | lantern on dock post | 0.16 × 0.24 × 0.16 | -3.1, 1.17, -6.5 | #E8A43A warm lens paint + #56606A frame | 70 | hull |
| Rowboat_Hull | wooden rowboat hull | 2 × 0.55 × 4.2 | -6, 0.475, -4.2 | #6A5040 + #43332A + #8C7A64 | 380 | hull |
| Rowboat_Seat_1 | boat thwart board | 1.8 × 0.1 × 0.3 | -6, 0.8, -3.4 | #907060 | 32 | hull |
| Rowboat_Seat_2 | boat thwart board | 1.8 × 0.1 × 0.3 | -6, 0.8, -2.5 | #907060 | 32 | hull |
| Rowboat_Oar | wooden oar | 0.14 × 0.1 × 2.2 | -5.1, 0.8, -4.6 | #907060 + #6A5040 | 40 | hull |
| Tent_Green | olive canvas ridge tent, ridge cap, hem lips, front door casing | 3.2 × 2.2 × 3.06 | -4.8, 1.4, 2.17 | #6E7048 + #4E5434 + #8C8F63 | 504 | hull |
| Tent_Rust | rust canvas ridge tent, ridge cap, hem lips, front door casing | 2.8 × 1.9 × 2.66 | -1.2, 1.25, 2.57 | #A6512A + #6E3320 + #C97A3F | 444 | hull |
| Tarp_Canopy | canvas tarp lean-to roof, fascia lips, ridge batten | 3 × 0.12 × 2.2 | 4.2, 2.04, 3.6 | #B59E78 + #7C6A4E + #6E7048 | 236 | hull |
| Tarp_Post_1 | lean-to timber post, cap block, base cleat | 0.14 × 1.72 × 0.14 | 2.85, 1.16, 2.6 | #6A5040 | 64 | hull |
| Tarp_Post_2 | lean-to timber post, cap block, base cleat | 0.14 × 1.72 × 0.14 | 5.55, 1.16, 2.6 | #6A5040 | 64 | hull |
| Tarp_Post_3 | lean-to timber post, cap block, base cleat | 0.14 × 1.72 × 0.14 | 2.85, 1.16, 4.6 | #6A5040 | 64 | hull |
| Tarp_Post_4 | lean-to timber post, cap block, base cleat | 0.14 × 1.72 × 0.14 | 5.55, 1.16, 4.6 | #6A5040 | 64 | hull |
| Campfire_Ring | stone fire ring | 1.3 × 0.34 × 1.3 | 1.2, 0.47, 0.8 | #8C7A64 + #56606A | 160 | hull |
| Campfire_Logs | crossed fire logs | 0.9 × 0.26 × 0.9 | 1.2, 0.77, 0.8 | #43332A + #6A5040 + #E8A43A ember paint | 90 | hull |
| Campfire_Tripod | iron tripod, 8-sided poles | 0.9 × 1.3 × 0.9 | 1.2, 1.55, 0.8 | #56606A + #43332A | 100 | hull |
| Campfire_Pot | hanging cooking pot | 0.42 × 0.36 × 0.42 | 1.2, 2.13, 0.8 | #43332A + #56606A | 70 | hull |
| Log_Bench_1 | half-log bench | 1.6 × 0.42 × 0.5 | -0.4, 0.51, 1.4 | #6A5040 + #907060 | 64 | hull |
| Log_Bench_2 | half-log bench | 1.6 × 0.42 × 0.5 | 2.6, 0.51, 1 | #6A5040 + #907060 | 64 | hull |
| Log_Bench_3 | half-log bench | 1.6 × 0.42 × 0.5 | 1, 0.51, -0.3 | #6A5040 + #907060 | 64 | hull |
| Log_Bench_4 | half-log bench | 1.6 × 0.42 × 0.5 | 1.2, 0.51, 2.7 | #6A5040 + #907060 | 64 | hull |
| Supply_Crate | timber supply crate, raised lid rim, front latch | 0.9 × 0.7 × 0.8 | -2.9, 0.65, 4.9 | #8C7A64 + #43332A + #6E7048 tarp corner | 168 | hull |
| Fence_Post_1 | split-rail fence post, cap block, base cleat | 0.16 × 1.1 × 0.16 | 0.6, 0.85, 6.6 | #6A5040 | 68 | hull |
| Fence_Post_2 | split-rail fence post, cap block, base cleat | 0.16 × 1.1 × 0.16 | 3.4, 0.85, 6.6 | #6A5040 | 68 | hull |
| Fence_Post_3 | split-rail fence post, cap block, base cleat | 0.16 × 1.1 × 0.16 | 6.2, 0.85, 6.6 | #6A5040 | 68 | hull |
| Fence_Rail_Top | split-rail top rail, end collars | 6.2 × 0.16 × 0.16 | 3.4, 1.05, 6.6 | #907060 + #6A5040 | 84 | hull |
| Fence_Rail_Low | split-rail low rail, end collars | 6.2 × 0.16 × 0.16 | 3.4, 0.8, 6.6 | #907060 + #6A5040 | 84 | hull |
| Lily_Pads_1 | floating lily pad mass | 1.6 × 0.09 × 1.4 | 4.2, 0.245, -4.6 | #5A7830 + #7C9648 + #E8E1CF bloom paint | 90 | hull |
| Lily_Pads_2 | floating lily pad mass | 1.2 × 0.09 × 1 | 6.4, 0.245, -5.8 | #5A7830 + #7C9648 | 60 | hull |

## Ink (all hulled parts, class thickness 0.03 m)

- **Ink mesh:** `Shallows_ink`
- Solidify 0.03 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Class ink thickness from `models/STYLE_BLENDER.md` (building = 0.03 m).
- **Hull manifest:** 42 hull, 0 detail parts (42 rows). Hull: Ground_Bank, Water_Slab, Shore_Rock_1, Shore_Rock_2, Shore_Rock_3, Reeds_1, Reeds_2, Reeds_3, Reeds_4, Dock_Deck, Dock_Post_1, Dock_Post_2, Dock_Post_3, Dock_Post_4, Dock_Lantern, Rowboat_Hull, Rowboat_Seat_1, Rowboat_Seat_2, Rowboat_Oar, Tent_Green, Tent_Rust, Tarp_Canopy, Tarp_Post_1, Tarp_Post_2, Tarp_Post_3, Tarp_Post_4, Campfire_Ring, Campfire_Logs, Campfire_Tripod, Campfire_Pot, Log_Bench_1, Log_Bench_2, Log_Bench_3, Log_Bench_4, Supply_Crate, Fence_Post_1, Fence_Post_2, Fence_Post_3, Fence_Rail_Top, Fence_Rail_Low, Lily_Pads_1, Lily_Pads_2. Detail: none.
- Hull rule: every `hull` row has min dimension ≥ 0.064 m (2 × 0.03 m ink + 0.004 m painted core). `detail` rows are only sub-threshold small parts (max dimension ≤ 0.20 m) left as painted detail on their carrier.
- Ink material `ink`: base #2A1C14, roughness 1.0, metallic 0, specular 0, emission 0, alpha 1, backface culling ON, no `COLOR_0`. Paint `Col` (Byte Color, Face Corner) holds the 3 value steps: light (1.00, 1.00, 1.00) for d ≥ 0.20, mid (0.80, 0.75, 0.68) for -0.25 ≤ d < 0.20, dark (0.56, 0.46, 0.38) for d < -0.25, d = dot(face normal, normalize(0.4, 0.5, 0.75)).
- Painted material `mat_lake-the-shallows`: one 1024 px sRGB hand-painted atlas (2–3 flat value steps, hard brush edges, ink hatching on the dark step), roughness 0.95, metallic 0, specular 0.10, doubleSided true, atlas multiplied by paint `Col`, no other maps. Ink growth cap 0.045 m, ink top clamped at 2.530 m.

## Collision and use

- Collision box: x -9..9, y 0..2.5, z -7..7 m — matches Bounds and part-table AABB.
- Game collision: placement row decides collision; the camp is a walkable landmark module (tents, dock, boat and fence need per-part colliders game-side). Mesh stays inside 18.0 × 14.0 × 2.5 m.
- Player use: lakeside survivor camp landmark at The Shallows; dock and boat on -Z, tents and campfire on the bank (+Z).

## Sheet traps

- Sheet is a location reference and shows more camp props than one mesh needs: this spec covers the dock, rowboat, two ridge tents, tarp lean-to, fire ring with tripod pot, four log benches, split-rail fence, four cattail clumps, two lily pad masses, three shore rocks and one supply crate. No people, no loose planks, no extra lanterns.
- No lettering, crate stencils or labels; any crate mark is a blank faded rectangle (paint only).
- Class ink is 0.030 m: every hulled part is at least 0.064 m thick (lily pad mass 0.09 m, tarp 0.12 m, fence rails 0.16 m, dock deck 0.18 m, boat 0.55 m, reeds 0.9–1.5 m).
- Reeds, cattails and lily pads are hulled masses, not thin cards; water is one solid matte slab (no transparency, no emission).
- Dock deck meets the bank at z -1.0, piles rise from y 0 and the lantern sits on the corner pile top y 1.05; boat and lily pads sit on the water top y 0.20; fire ring, logs, benches and tents sit on the bank top y 0.30. Nothing floats or is half buried.
- Tripod pot hangs at the top of the tripod (y 1.95..2.31) so it is not hidden inside the tripod bounding box; dock pile tops (y 1.05) stand above the deck.

## Done when

- [ ] Bounds: x -9..9, y 0..2.5, z -7..7 m
- [ ] Collision box matches Bounds: x -9..9, y 0..2.5, z -7..7 m
- [ ] Budget: paint tris 5242 / cap 6000; ink tris 5242; total 10484 / cap 20000; draws 2 / max 3; materials 2 / max 2; atlas 1024 px; GLB < 1536 KB
- [ ] Hull manifest: 42 hull, 0 detail parts (see Ink)

<!-- fixpass1-lake-the-shallows-spec -->

<!-- ROOF-PASS-5-lake-the-shallows -->

<!-- DOORS-PASS-6-lake-the-shallows -->

<!-- WALLS-PASS-7-lake-the-shallows -->

<!-- GROUND-PASS-8-lake-the-shallows -->

## Ground fix round 2 (pass 9)

- Dirty ground tiles cleaned: helpers `_rock`, `_reeds`, `_lily` and painters rowboat hull, seat, oar, fire ring, fire logs, tripod, pot and bench rewritten with 3 flat value bands, crisp seams/facet outlines and fastener marks; hatch, blobs, wear, ellipses and cracks removed. Budget row: ink 5242, total 10484.

<!-- GROUND-R2-LS9 -->
