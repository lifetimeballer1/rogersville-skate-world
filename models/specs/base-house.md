# base-house

- **Ref:** `models/base-house/base-house.glb` (existing Lee Street base house, PR #33); `models/README.md` section `Lee Street base house (base-house)`; `web/base_house_site.js` (`EXPECTED_GLB_NODE_NAMES`, `HOUSE_SPEC`); `docs/critic-new-assets.md` (base house 4/10 FAIL, repaint notes). **Id:** `base-house` (wired, `MODEL_IDS.baseHouse`, Lee Street lot `(2196, -2446)`). **File:** `models/base-house/base-house.glb` (existing model; the Blender lane is repainting it from the critic notes).
- **One line:** Boarded cream clapboard house on the Lee Street base lot: gable roof, front door and two front windows with X boards, back window, steps, south carport with four posts, woodpile, board rack and stovepipe chimney.
- **Class:** building
- **Ink thickness:** 0.030 m
- **Size (W × D × H):** 7.2 × 13.5 × 3.44 m
- **Bounds (x, y, z):** x -3.6..3.6, y 0..3.44, z -6.75..6.75 m
- **Collision box:** x -3.6..3.6, y 0..3.44, z -6.75..6.75 m

## Size, grid, origin

- W × D × H: 7.2 × 13.5 × 3.44 m (header = part-table bounds = collision box = Done-when bounds).
- Compound footprint 7.2 × 13.5 m (paint bounds of the existing GLB: x -3.0..4.2, z -5.5..8.0 in game-local axes); height 3.44 m to the roof ridge and stovepipe top. This spec uses the compound-centre origin: x -3.6..3.6, z -6.75..6.75; `useModelTemplate()` centring (0.6, 1.25) and scale 1:1 stay unchanged.
- Origin: ground centre of the compound, front -Z (+Y up; Blender front +Y). Root node `base-house`. Front wall, door and front windows face -Z; carport on the +Z (south) side; woodpile on the -X, -Z (NW) corner.
- **Mesh nodes (2 draws):** `BaseHouse_Paint`, `BaseHouse_ink`. Node contract (15 names read by `web/base_house_site.js` `EXPECTED_GLB_NODE_NAMES`): root `base-house`, `house_body`, `roof`, `front_door`, `front_window_1`, `front_window_2`, `steps`, `carport`, `carport_post_1`, `carport_post_2`, `carport_post_3`, `carport_post_4`, `woodpile`, `board_rack`, `chimney`. Keep all 15 names and positions.
- Existing GLB baseline (do not invent new art numbers; the Blender lane owns the repaint): 79 source parts, 74 hull + 5 skipped (`front_door_handle`, `front_window_1_nail_1..4`), paint 2,468 tris, ink 2,368, total 4,836, 2 draws, 2 materials, 1024 atlas, 429 KB. This spec adds the critic's two front-window sills and two header blocks (+48 paint tris) so the building floor of 2,500 paint tris is met: paint 2,516, ink 2,416, total 4,932. The repaint changes the atlas and roof/carport paint only; it does not add nodes or triangles beyond this table.

## Parts (painted mesh `BaseHouse_Paint`, one atlas `mat_base-house`, 1024 px; hull rule in Ink)
### BaseHouse_Paint

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| foundation | concrete block foundation + vents | 6 × 0.5 × 8 | -0.6, 0.25, -1.25 | #8C7A64 + #6A5A4A + #43332A vents | 336 | hull |
| house_body | cream clapboard walls + corner trim + water table + gable vents | 6 × 2.4 × 8 | -0.6, 1.7, -1.25 | #D6C3A3 + #A8946F peeling + #E8E1CF trim | 348 | hull |
| roof | gable roof, shingle rows + eave fascia + rake trim | 6 × 0.54 × 8 | -0.6, 3.17, -1.25 | #5C5147 + #463D35 + #6A5040 trim | 416 | hull |
| front_door | door leaf + frame + panels + threshold | 0.16 × 2.1 × 1.3 | 2.43, 1.55, -1.25 | #6A5040 + #43332A panels + #56606A handle paint | 96 | hull |
| front_window_1 | window frame + mullion + glass + X boards | 0.16 × 1.2 × 1.5 | 2.43, 1.65, 0.95 | #3B4A5A glass + #D6C3A3 frame + #6A5040 boards | 62 | hull |
| front_window_2 | window frame + mullion + glass + X boards | 0.16 × 1.2 × 1.5 | 2.43, 1.65, -3.45 | #3B4A5A glass + #D6C3A3 frame + #6A5040 boards | 62 | hull |
| back_window | back window frame + mullion + glass | 0.16 × 1 × 1.2 | -3.52, 2.1, -0.8 | #3B4A5A glass + #D6C3A3 frame | 52 | hull |
| front_window_1_sill | window sill (critic fix) | 0.12 × 0.08 × 1.7 | 2.44, 1.01, 0.95 | #D6C3A3 + #A8946F | 12 | hull |
| front_window_1_header | window header block (critic fix) | 0.12 × 0.1 × 1.7 | 2.44, 2.3, 0.95 | #D6C3A3 + #A8946F | 12 | hull |
| front_window_2_sill | window sill (critic fix) | 0.12 × 0.08 × 1.7 | 2.44, 1.01, -3.45 | #D6C3A3 + #A8946F | 12 | hull |
| front_window_2_header | window header block (critic fix) | 0.12 × 0.1 × 1.7 | 2.44, 2.3, -3.45 | #D6C3A3 + #A8946F | 12 | hull |
| front_window_1_boards | rough X boards, chipped ends | 0.08 × 1.3 × 1.6 | 2.46, 1.65, 0.95 | #6A5040 + #43332A grain + #907060 chips | 40 | hull |
| front_window_2_boards | rough X boards, chipped ends | 0.08 × 1.3 × 1.6 | 2.46, 1.65, -3.45 | #6A5040 + #43332A grain + #907060 chips | 40 | hull |
| board_rack | board rack with 3 boards | 1.1 × 1.05 × 0.3 | -2.6, 0.525, 5.25 | #6A5040 + #B59E78 boards | 60 | hull |
| steps | front steps, two treads | 1.2 × 0.28 × 1.6 | 3, 0.14, -1.25 | #B4B2A6 + #7A756C dirt | 24 | hull |
| carport | carport roof + beams + fascia | 5.6 × 0.2 × 3.85 | -0.6, 2.25, 4.825 | #7E8890 + #A6512A rust + #6A5040 beams | 156 | hull |
| carport_pad | concrete carport pad | 6 × 0.1 × 4 | -0.6, 0.05, 4.75 | #B4B2A6 + #7A756C cracks | 36 | hull |
| carport_post_1 | carport post + pier | 0.22 × 2.15 × 0.22 | -3.4, 1.075, 2.95 | #6A5040 + #8C7A64 pier | 24 | hull |
| carport_post_2 | carport post + pier | 0.22 × 2.15 × 0.22 | 2.2, 1.075, 2.95 | #6A5040 + #8C7A64 pier | 24 | hull |
| carport_post_3 | carport post + pier | 0.22 × 2.15 × 0.22 | -3.4, 1.075, 6.55 | #6A5040 + #8C7A64 pier | 24 | hull |
| carport_post_4 | carport post + pier | 0.22 × 2.15 × 0.22 | 2.2, 1.075, 6.55 | #6A5040 + #8C7A64 pier | 24 | hull |
| woodpile | woodpile + tarp + frame | 1.5 × 1 × 1.5 | -2.85, 0.5, -6 | #6A5040 + #43332A ends + #6E7048 tarp | 504 | hull |
| chimney | stovepipe + cap + collar | 0.3 × 0.88 × 0.3 | -2, 3, -2.75 | #56606A + #2E2E2C cap | 40 | hull |
| front_door_handle | door handle | 0.05 × 0.07 × 0.07 | 2.53, 1.55, -1.4 | #56606A | 52 | detail |
| front_window_1_nail_1 | nail head | 0.05 × 0.05 × 0.05 | 2.52, 1.13, 0.35 | #43332A | 12 | detail |
| front_window_1_nail_2 | nail head | 0.05 × 0.05 × 0.05 | 2.52, 1.13, 1.55 | #43332A | 12 | detail |
| front_window_1_nail_3 | nail head | 0.05 × 0.05 × 0.05 | 2.52, 2.17, 0.35 | #43332A | 12 | detail |
| front_window_1_nail_4 | nail head | 0.05 × 0.05 × 0.05 | 2.52, 2.17, 1.55 | #43332A | 12 | detail |

## Ink (all hulled parts, class thickness 0.030 m)

- **Ink mesh:** `BaseHouse_ink`
- Solidify 0.030 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Class ink thickness from `models/STYLE_BLENDER.md` (building = 0.030 m).
- **Hull manifest:** 23 hull, 5 detail parts (28 rows). Hull: foundation, house_body, roof, front_door, front_window_1, front_window_2, back_window, front_window_1_sill, front_window_1_header, front_window_2_sill, front_window_2_header, front_window_1_boards, front_window_2_boards, board_rack, steps, carport, carport_pad, carport_post_1, carport_post_2, carport_post_3, carport_post_4, woodpile, chimney. Detail: front_door_handle, front_window_1_nail_1, front_window_1_nail_2, front_window_1_nail_3, front_window_1_nail_4.
- Hull rule: every `hull` row has min dimension ≥ 0.064 m (2 × 0.030 m ink + 0.004 m painted core). `detail` rows are only sub-threshold small parts (max dimension ≤ 0.20 m) left as painted detail on their carrier.
- Ink material `ink`: base #2A1C14, roughness 0.95, metallic 0, specular 0.10, emission 0, alpha 1. Vertex colour `Col` (Byte Color, Face Corner): light (1.00, 1.00, 1.00) for d ≥ 0.20, mid (0.80, 0.75, 0.68) for -0.25 ≤ d < 0.20, dark (0.56, 0.46, 0.38) for d < -0.25, d = dot(face normal, normalize(0.4, 0.5, 0.75)).
- Painted material `mat_base-house`: one 1024 px sRGB hand-painted atlas (2–3 flat value steps, hard brush edges, ink hatching on the dark step), roughness 0.95, metallic 0, specular 0.10, no other maps. Ink coverage max 0.030 m (limit 0.085 m).

## Collision and use

- Collision box: x -3.6..3.6, y 0..3.44, z -6.75..6.75 m — matches Bounds and part-table AABB.
- Game collision: authored rects in `web/base_house_site.js` (`house_body` walls with a real door gap, 4 carport posts, woodpile, board rack); the mesh stays inside the 7.2 × 13.5 m compound bounds.
- Player use: Lee Street base house; `front_door`, `front_window_1` and `front_window_2` are the three barricade openings (`OPENING_IDS`), `steps` are walkable, `carport` holds the workbench and board rack anchors.

## Sheet traps

- Do not invent new base-house art numbers: the Blender lane is repainting the existing model from `docs/critic-new-assets.md` (atlas value bands, roof/carport read, back-face UV). This spec records the existing 79-part contract plus the critic's two sills and two header blocks.
- No lettering, house number or sign; grime, rust streaks, damp band, red-clay splash, chipped paint and X-board grain are atlas paint only.
- Class ink is 0.030 m: every hulled part is at least 0.064 m thick (sills 0.08 m, headers 0.10 m, boards 0.08 m, door 0.16 m, posts 0.22 m). Only the 0.07 m door handle and four 0.05 m nail heads are `detail` rows (the same 5 skipped parts as the existing GLB).
- Existing GLB is authored in game-local axes (paint bounds x -3.0..4.2, z -5.5..8.0); this spec shifts to the compound-centre origin (x -3.6..3.6, z -6.75..6.75). Keep the 15 `EXPECTED_GLB_NODE_NAMES` and the `useModelTemplate()` centring (0.6, 1.25).

## Done when

- [ ] Bounds: x -3.6..3.6, y 0..3.44, z -6.75..6.75 m
- [ ] Collision box matches Bounds: x -3.6..3.6, y 0..3.44, z -6.75..6.75 m
- [ ] Budget: paint tris 2516 / cap 6000; ink tris 2416; total 4932 / cap 20000; draws 2 / max 3; materials 2 / max 2; atlas 1024 px; GLB < 1536 KB
- [ ] Hull manifest: 23 hull, 5 detail parts (see Ink)
- [ ] All 15 `EXPECTED_GLB_NODE_NAMES` present (`base-house`, `house_body`, `roof`, `front_door`, `front_window_1`, `front_window_2`, `steps`, `carport`, `carport_post_1..4`, `woodpile`, `board_rack`, `chimney`); `tests/js/base_house_glb_swap_test.mjs` passes.
- [ ] `models/_lib/audit_model.py` passes (`building` class, 2 draws, 2 materials, 1024 atlas, GLB < 512 KB); `modelPack.report()` loads `base-house` with 0 failed and 0 warnings.
