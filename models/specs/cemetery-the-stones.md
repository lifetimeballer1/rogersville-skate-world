# cemetery-the-stones

- **Ref:** `refs/roger-cemetery-the-stones-ref-sheet.webp` (The Stones cemetery sheet, Drive Refs; plan 28 × 22 m, gate 3.2 m / 2.1 m, fence 1.4 m, headstones 42+); old planned id `cemetery-gate` in `concept_art/MODEL_LIST.md`. **Id:** `cemetery-the-stones` — not wired: needs a placement row in `data/game/building_overrides.json` (see below). **File:** `models/cemetery-the-stones/cemetery-the-stones.glb`.
- **One line:** The Stones cemetery grounds module: 28 × 22 m overgrown yard with gravel path, stone-pillar iron gate with blank arch panel and lantern, iron perimeter fence and posts, stone chapel shed with brown shingle roof, door, window and cross, old oak with canopy, 12 weathered headstones and 2 stone crosses, two benches, blank notice board and bush clumps.
- **Class:** building
- **Ink thickness:** 0.03 m
- **Size (W × D × H):** 28 × 22 × 8.6 m
- **Bounds (x, y, z):** x -14..14, y 0..8.6, z -11..11 m
- **Collision box:** x -14..14, y 0..8.6, z -11..11 m

## Size, grid, origin

- W × D × H: 28 × 22 × 8.6 m (header = part-table bounds = collision box = Done-when bounds).
- Plan footprint 28 × 22 m from the sheet; height 8.6 m is the old oak canopy top (chapel cross 5.1 m, gate arch 2.6 m, fence 1.6 m, headstones 0.9–1.3 m).
- Front gate is centred on z -10.45: pillars at x ±2.1 (3.2 m opening), arch y 2.1..2.6, gate leaves y 0.2..1.9; fence panels y 0.2..1.6 with posts to y 1.9; gravel path 3 m wide from the gate to the chapel axis.
- Origin: ground centre of the cemetery footprint, front -Z (+Y up; Blender front +Y). Root node `cemetery-the-stones`. Gate, fence front and gravel path face -Z; chapel shed and old oak sit in the +Z half.
- **Mesh nodes (2 draws):** `Cemetery_Paint`, `Cemetery_ink`. Node contract: root `cemetery-the-stones`, paint mesh `Cemetery_Paint`, ink mesh `Cemetery_ink`; notable nodes `Gate_Pillar_L/R`, `Gate_Arch`, `Gate_Leaf_L/R`, `Fence_Front_L/R`, `Fence_Back`, `Fence_Left_X`, `Fence_Right_X`, `Chapel_Body`, `Chapel_Roof`, `Oak_Trunk`, `Oak_Canopy`, `Headstone_1..12`, `Cross_1/2`. No game code reads these nodes yet; keep these names.
- Game placement: not wired. Old planned slot `cemetery-gate` (reserved, needs row) is a different id; the code lane adds a `building_overrides.json` row for `cemetery-the-stones` (footprint `[28, 22]`, clear `[0, 0]`, pad 0, old null, collide false because the grounds are walkable; fence, gate pillars and chapel need per-part colliders game-side). Keep out of `MODEL_IDS`.

## Parts (painted mesh `Cemetery_Paint`, one atlas `mat_cemetery-the-stones`, 1024 px; hull rule in Ink)

### Cemetery_Paint

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| Ground_Slab | overgrown grass and gravel cemetery grounds slab | 28 × 0.2 × 22 | 0, 0.1, 0 | #6E7048 + #384820 weeds + #8C7A64 gravel paint | 460 | hull |
| Gravel_Path | gravel path strip | 3 × 0.08 × 12 | 0, 0.24, -3 | #B4B2A6 + #A8946F + #8C7A64 | 80 | hull |
| Gate_Pillar_L | stone gate pillar | 1 × 1.9 × 1 | -2.1, 1.15, -10.45 | #B4B2A6 + #8C7A64 + #5A7830 moss | 200 | hull |
| Gate_Pillar_R | stone gate pillar | 1 × 1.9 × 1 | 2.1, 1.15, -10.45 | #B4B2A6 + #8C7A64 + #5A7830 moss | 200 | hull |
| Gate_Arch | iron gate arch with blank name panel | 4.4 × 0.5 × 0.35 | 0, 2.35, -10.45 | #43332A + #A6512A rust + #D6C3A3 blank panel | 130 | hull |
| Gate_Lantern | lantern on left pillar | 0.3 × 0.4 × 0.3 | -2.4, 2.3, -10.45 | #E8A43A warm lens paint + #43332A frame | 60 | hull |
| Gate_Leaf_L | iron gate leaf with scroll paint | 1.6 × 1.7 × 0.1 | -0.8, 1.05, -10.45 | #43332A + #A6512A rust + #56606A | 160 | hull |
| Gate_Leaf_R | iron gate leaf with scroll paint | 1.6 × 1.7 × 0.1 | 0.8, 1.05, -10.45 | #43332A + #A6512A rust + #56606A | 160 | hull |
| Fence_Front_L | iron fence panel, painted pickets | 11.3 × 1.4 × 0.1 | -8.25, 0.9, -10.45 | #43332A + #A6512A rust + #56606A | 180 | hull |
| Fence_Front_R | iron fence panel, painted pickets | 11.3 × 1.4 × 0.1 | 8.25, 0.9, -10.45 | #43332A + #A6512A rust + #56606A | 180 | hull |
| Fence_Back | iron fence panel, painted pickets | 27.8 × 1.4 × 0.1 | 0, 0.9, 10.75 | #43332A + #A6512A rust + #56606A | 200 | hull |
| Fence_Left_X | iron fence panel, painted pickets | 0.1 × 1.4 × 21.2 | -13.9, 0.9, 0.15 | #43332A + #A6512A rust + #56606A | 150 | hull |
| Fence_Right_X | iron fence panel, painted pickets | 0.1 × 1.4 × 21.2 | 13.9, 0.9, 0.15 | #43332A + #A6512A rust + #56606A | 150 | hull |
| Fence_Post_1 | iron fence post with finial | 0.14 × 1.7 × 0.14 | -12, 1.05, -10.45 | #43332A + #A6512A | 40 | hull |
| Fence_Post_2 | iron fence post with finial | 0.14 × 1.7 × 0.14 | -6.5, 1.05, -10.45 | #43332A + #A6512A | 40 | hull |
| Fence_Post_3 | iron fence post with finial | 0.14 × 1.7 × 0.14 | 6.5, 1.05, -10.45 | #43332A + #A6512A | 40 | hull |
| Fence_Post_4 | iron fence post with finial | 0.14 × 1.7 × 0.14 | 12, 1.05, -10.45 | #43332A + #A6512A | 40 | hull |
| Fence_Post_5 | iron fence post with finial | 0.14 × 1.7 × 0.14 | -13.9, 1.05, -5 | #43332A + #A6512A | 40 | hull |
| Fence_Post_6 | iron fence post with finial | 0.14 × 1.7 × 0.14 | 13.9, 1.05, 5 | #43332A + #A6512A | 40 | hull |
| Fence_Post_7 | iron fence post with finial | 0.14 × 1.7 × 0.14 | -9, 1.05, 10.75 | #43332A + #A6512A | 40 | hull |
| Fence_Post_8 | iron fence post with finial | 0.14 × 1.7 × 0.14 | 9, 1.05, 10.75 | #43332A + #A6512A | 40 | hull |
| Chapel_Body | stone chapel shed box | 4.2 × 2.8 × 3.6 | -6.5, 1.6, 6.2 | #B4B2A6 + #8C7A64 + #5A7830 moss | 420 | hull |
| Chapel_Roof | stone-brown shingle gable roof | 4.8 × 1.4 × 4.2 | -6.5, 3.7, 6.2 | #6A5040 + #43332A + #907060 + #A6512A rust | 380 | hull |
| Chapel_Door | timber chapel door | 1 × 2 × 0.14 | -6.5, 1.2, 4.35 | #6A5040 + #43332A + #C9AA56 handle paint | 90 | hull |
| Chapel_Window | chapel small window, sepia glass | 0.16 × 0.8 × 0.8 | -4.34, 1.9, 6.2 | #3B4A5A glass + #D6C3A3 trim | 60 | hull |
| Chapel_Lantern | wall lantern by chapel door | 0.2 × 0.3 × 0.16 | -5.8, 2.2, 4.34 | #E8A43A warm lens paint + #43332A frame | 50 | hull |
| Chapel_Cross | plain roof cross | 0.14 × 0.7 × 0.14 | -6.5, 4.75, 6.2 | #6A5040 + #43332A | 40 | hull |
| Oak_Trunk | old oak trunk, 10-sided | 1.4 × 4 × 1.4 | 4.2, 2.2, 3.4 | #6A5040 + #43332A bark + #5A7830 moss | 260 | hull |
| Oak_Canopy | old oak canopy mass with hanging moss paint | 7.6 × 4.4 × 7 | 4.2, 6.4, 3.4 | #5A7830 + #384820 + #7C9648 + #8C8F63 moss | 620 | hull |
| Headstone_1 | weathered headstone | 0.8 × 1.1 × 0.18 | -11, 0.75, -7.5 | #B4B2A6 + #8C7A64 + #5A7830 moss + #43332A blank lines | 50 | hull |
| Headstone_2 | weathered headstone | 0.8 × 1.1 × 0.18 | -8.5, 0.75, -8 | #B4B2A6 + #8C7A64 + #5A7830 moss | 50 | hull |
| Headstone_3 | weathered headstone | 0.7 × 1 × 0.16 | -5.8, 0.7, -7.2 | #B4B2A6 + #8C7A64 + #43332A blank lines | 50 | hull |
| Headstone_4 | weathered headstone | 0.8 × 1.2 × 0.18 | 3.2, 0.8, -7.5 | #B4B2A6 + #8C7A64 + #5A7830 moss | 50 | hull |
| Headstone_5 | weathered headstone | 0.7 × 0.9 × 0.16 | 5.6, 0.65, -8.2 | #B4B2A6 + #8C7A64 | 50 | hull |
| Headstone_6 | weathered headstone | 0.8 × 1.1 × 0.18 | 9, 0.75, -7.4 | #B4B2A6 + #8C7A64 + #43332A blank lines | 50 | hull |
| Headstone_7 | weathered headstone | 0.7 × 1 × 0.16 | -10.8, 0.7, -3.6 | #B4B2A6 + #8C7A64 + #5A7830 moss | 50 | hull |
| Headstone_8 | weathered headstone | 0.7 × 0.9 × 0.16 | -7.8, 0.65, -3 | #B4B2A6 + #8C7A64 | 50 | hull |
| Headstone_9 | weathered headstone | 0.8 × 1.1 × 0.18 | 6.4, 0.75, -2.4 | #B4B2A6 + #8C7A64 + #5A7830 moss | 50 | hull |
| Headstone_10 | weathered headstone | 0.7 × 1 × 0.16 | 9.8, 0.7, -3.2 | #B4B2A6 + #8C7A64 + #43332A blank lines | 50 | hull |
| Headstone_11 | weathered headstone | 0.8 × 1.1 × 0.18 | -3.4, 0.75, 2.6 | #B4B2A6 + #8C7A64 | 50 | hull |
| Headstone_12 | weathered headstone | 0.7 × 0.9 × 0.16 | 10.4, 0.65, 4 | #B4B2A6 + #8C7A64 + #5A7830 moss | 50 | hull |
| Cross_1 | stone cross headstone | 0.5 × 1.2 × 0.16 | -10.2, 0.8, 1.6 | #B4B2A6 + #8C7A64 | 46 | hull |
| Cross_2 | stone cross headstone | 0.5 × 1.1 × 0.16 | 8.6, 0.75, 7.4 | #B4B2A6 + #8C7A64 + #5A7830 moss | 46 | hull |
| Bench_1 | timber memorial bench | 1.8 × 0.8 × 0.6 | -4, 0.6, 1.2 | #6A5040 + #907060 | 100 | hull |
| Bench_2 | timber memorial bench | 1.8 × 0.8 × 0.6 | 6, 0.6, 8.8 | #6A5040 + #907060 | 100 | hull |
| Notice_Board | blank cemetery notice board | 1.2 × 0.8 × 0.12 | -4.2, 0.9, -10.38 | #6A5040 + #D6C3A3 blank panel | 44 | hull |
| Bush_Gate | overgrown bush mass by gate | 2.2 × 0.9 × 1.4 | -9.5, 0.65, -10 | #5A7830 + #384820 + #7C9648 | 160 | hull |
| Bush_Chapel | overgrown bush mass by chapel | 1.8 × 0.8 × 1.6 | -4, 0.6, 8.8 | #5A7830 + #384820 + #7C9648 | 160 | hull |

## Ink (all hulled parts, class thickness 0.03 m)

- **Ink mesh:** `Cemetery_ink`
- Solidify 0.03 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Class ink thickness from `models/STYLE_BLENDER.md` (building = 0.03 m).
- **Hull manifest:** 48 hull, 0 detail parts (48 rows). Hull: Ground_Slab, Gravel_Path, Gate_Pillar_L, Gate_Pillar_R, Gate_Arch, Gate_Lantern, Gate_Leaf_L, Gate_Leaf_R, Fence_Front_L, Fence_Front_R, Fence_Back, Fence_Left_X, Fence_Right_X, Fence_Post_1, Fence_Post_2, Fence_Post_3, Fence_Post_4, Fence_Post_5, Fence_Post_6, Fence_Post_7, Fence_Post_8, Chapel_Body, Chapel_Roof, Chapel_Door, Chapel_Window, Chapel_Lantern, Chapel_Cross, Oak_Trunk, Oak_Canopy, Headstone_1, Headstone_2, Headstone_3, Headstone_4, Headstone_5, Headstone_6, Headstone_7, Headstone_8, Headstone_9, Headstone_10, Headstone_11, Headstone_12, Cross_1, Cross_2, Bench_1, Bench_2, Notice_Board, Bush_Gate, Bush_Chapel. Detail: none.
- Hull rule: every `hull` row has min dimension ≥ 0.064 m (2 × 0.03 m ink + 0.004 m painted core). `detail` rows are only sub-threshold small parts (max dimension ≤ 0.20 m) left as painted detail on their carrier.
- Ink material `ink`: base #2A1C14, roughness 1.0, metallic 0, specular 0, emission 0, alpha 1, backface culling ON, no `COLOR_0`. Paint `Col` (Byte Color, Face Corner) holds the 3 value steps: light (1.00, 1.00, 1.00) for d ≥ 0.20, mid (0.80, 0.75, 0.68) for -0.25 ≤ d < 0.20, dark (0.56, 0.46, 0.38) for d < -0.25, d = dot(face normal, normalize(0.4, 0.5, 0.75)).
- Painted material `mat_cemetery-the-stones`: one 1024 px sRGB hand-painted atlas (2–3 flat value steps, hard brush edges, ink hatching on the dark step), roughness 0.95, metallic 0, specular 0.10, doubleSided true, atlas multiplied by paint `Col`, no other maps. Ink growth cap 0.045 m, ink top clamped at 8.630 m; UVs aspect-fit per face.

## Collision and use

- Collision box: x -14..14, y 0..8.6, z -11..11 m — matches Bounds and part-table AABB.
- Game collision: grounds are walkable (placement row `collide: false`); fence, gate pillars, chapel and oak need per-part colliders game-side. Mesh stays inside 28.0 × 22.0 × 8.6 m.
- Player use: overgrown cemetery landmark; main gate and gravel path face -Z, chapel shed on the rear-left (-X, +Z), old oak on the rear-right (+X, +Z), headstones in rows either side of the path.

## Sheet traps

- No readable lettering: 'THE STONES' gate arch is a blank rusted arch panel, headstone inscriptions are blank weathered lines (paint only), the notice board is blank; no names, dates or crosses-as-text geometry.
- Sheet lists 42+ headstones: this spec places 12 headstones and 2 stone crosses (14 raised markers), the rest of the cemetery is painted grass/gravel and stone-marker paint on the atlas; do not add 42 separate parts.
- Class ink is 0.030 m: every hulled part is at least 0.064 m thick (fence and gate panels 0.10 m, posts 0.14 m, headstones 0.16–0.18 m, chapel cross 0.14 m, path 0.08 m).
- Iron fence, gate leaves, pickets and scrolls are solid hulled panels with painted picket pattern (0.10 m thick), not transparent cards or thin bars; fence panels meet posts and pillars, gate leaves meet the pillars (3.2 m opening).
- Gate arch sits on pillar tops y 2.1, lantern sits on the left pillar top y 2.1, chapel roof sits on chapel body top y 3.0, cross sits on roof top y 4.4, oak canopy touches trunk top y 4.2; all headstones, crosses and benches sit on the slab top y 0.2; bushes sit on the slab. Nothing floats or is half buried.
- Roof shingles are mid brown (#6A5040 / #907060 with rust streaks), not near-black; lanterns are warm paint, no emission; no transparent glass (sepia painted glass).

## Done when

- [ ] Bounds: x -14..14, y 0..8.6, z -11..11 m
- [ ] Collision box matches Bounds: x -14..14, y 0..8.6, z -11..11 m
- [ ] Budget: paint tris 5806 / cap 6000; ink tris 5806; total 11612 / cap 20000; draws 2 / max 3; materials 2 / max 2; atlas 1024 px; GLB < 1536 KB
- [ ] Hull manifest: 48 hull, 0 detail parts (see Ink)

<!-- fixpass1-cemetery-the-stones-spec -->

## roof fix round 1 (CM4)

- roof tiles repainted clean: 3 flat value bands, crisp seams/joints and fastener marks; hatch, blobs, wear, ellipses, grain and cracks removed. Raised geometry: Chapel_Cross raised to y 4.4..5.25 (0.15 m taller). Counts unchanged: paint 5806, ink 5806, total 11612.

<!-- CM4-spec -->

## doors fix round 1 (CM5)

- doors tiles repainted clean: 3 flat value bands, crisp seams/joints and fastener marks; hatch, blobs, wear, ellipses, grain and cracks removed. Raised geometry: gate arch/lantern/leaves moved 0.03-0.04 m forward; chapel door and lantern moved 0.01-0.02 m proud; notice board moved 0.06 m forward. Counts unchanged: paint 5806, ink 5806, total 11612.

<!-- CM5-spec -->

## walls fix round 1 (CM6)

- walls tiles repainted clean: 3 flat value bands, crisp seams/joints and fastener marks; hatch, blobs, wear, ellipses, grain and cracks removed. Raised geometry: chapel window moved 0.01 m proud; fence posts raised to y 0.2..2.0 (0.1 m taller). Counts unchanged: paint 5806, ink 5806, total 11612.

<!-- CM6-spec -->

## ground fix round 1 (CM7)

- ground tiles repainted clean: 3 flat value bands, crisp seams/joints and fastener marks; hatch, blobs, wear, ellipses, grain and cracks removed. Raised geometry: headstones, crosses, benches and bushes raised 0.1 m taller from the same base y 0.2. Counts unchanged: paint 5806, ink 5806, total 11612.

<!-- CM7-spec -->
