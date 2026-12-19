# prop-board-stack

- **Ref:** `night_raid_sheet.webp` 10 — Props set dressing (planks / corrugated sheets, bottom right of the panel). **Id:** `prop-board-stack` — wired in base `web/model_pack.js:108` (`board_stack: 'prop-board-stack'`). **File:** `models/prop-board-stack/prop-board-stack.glb`.
- **One line:** Stack of weathered planks and two leaning corrugated sheets with a couple of loose boards.
- **Class:** prop
- **Ink thickness:** 0.008 m
- **Size (W × D × H):** 1.60 × 0.60 × 0.70 m
- **Bounds (x, y, z):** x -0.80..0.80, y 0.00..0.70, z -0.30..0.30 m
- **Collision box:** x -0.80..0.80, y 0.00..0.70, z -0.30..0.30 m

## Size, grid, origin

- W × D × H: 1.60 × 0.60 × 0.70 m (header = part-table bounds = collision box = Done-when bounds).
- No grid footprint (yard/road prop).
- Origin: ground centre, front -Z (+Y up; Blender front +Y). Root node `PropBoardStack_Root`.
- 1.60 × 0.60 × 0.70 m: 6 weathered planks (1.56 × 0.036 × 0.44 m, staggered in x by 0..±0.02 inside x ±0.80) stacked on two bearers (z -0.06..0.30), two corrugated sheets standing on Plank_6 (y 0.296) behind the stack with folded rims (tops at y 0.70 m), two shims, and one loose board resting on the ground against the front bearer (its back face touches the bearer front at z -0.06).

## Parts (painted meshes `PropBoardStack_Paint`, one atlas `mat_prop-board-stack`, 1024 px; hull rule in Ink)

### PropBoardStack_Paint

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| Bearer_A | timber bearer, chamfered | 0.08 × 0.08 × 0.36 | -0.5, 0.04, 0.12 | #43332A | 64 | hull |
| Bearer_B | timber bearer, chamfered | 0.08 × 0.08 × 0.36 | 0.5, 0.04, 0.12 | #43332A | 64 | hull |
| Plank_1 | plank, bevelled, staggered | 1.56 × 0.036 × 0.44 | 0, 0.098, 0.08 | #8C7A64 | 60 | hull |
| Plank_2 | plank, bevelled, staggered | 1.56 × 0.036 × 0.44 | 0.02, 0.134, 0.08 | #8C7A64 | 60 | hull |
| Plank_3 | plank, bevelled, staggered | 1.56 × 0.036 × 0.44 | -0.02, 0.17, 0.08 | #6B4630 | 60 | hull |
| Plank_4 | plank, bevelled, staggered | 1.56 × 0.036 × 0.44 | 0.01, 0.206, 0.08 | #8C7A64 | 60 | hull |
| Plank_5 | plank, bevelled, staggered | 1.56 × 0.036 × 0.44 | -0.01, 0.242, 0.08 | #8C7A64 | 60 | hull |
| Plank_6 | plank, bevelled, staggered | 1.56 × 0.036 × 0.44 | 0, 0.278, 0.08 | #6B4630 | 60 | hull |
| Sheet_A | corrugated sheet, ribbed, on Plank_6 | 1.3 × 0.384 × 0.036 | 0, 0.488, 0.22 | #7E8890 with #A6512A rust paint | 112 | hull |
| Sheet_Rim_A | sheet folded rim | 1.32 × 0.04 × 0.04 | 0, 0.68, 0.22 | #8E969E | 48 | hull |
| Sheet_B | corrugated sheet, ribbed, on Plank_6 | 1.2 × 0.324 × 0.036 | 0.06, 0.458, 0.256 | #8C949C with #A6512A rust paint | 112 | hull |
| Sheet_Rim_B | sheet folded rim | 1.22 × 0.04 × 0.04 | 0.06, 0.62, 0.256 | #9AA2AA | 48 | hull |
| Loose_Board | loose board, chamfered | 0.9 × 0.036 × 0.24 | -0.22, 0.018, -0.18 | #8C7A64 | 72 | hull |
| Shim_A | stack shim | 0.4 × 0.036 × 0.16 | -0.3, 0.314, 0.1 | #6B4630 | 40 | hull |
| Shim_B | stack shim | 0.4 × 0.036 × 0.16 | 0.3, 0.314, 0.1 | #6B4630 | 40 | hull |

## Ink (all hulled parts, class thickness 0.008 m)

- **Ink mesh:** `PropBoardStack_ink`
- Solidify 0.008 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Class ink thickness from `models/STYLE_BLENDER.md` (prop = 0.008 m).
- **Hull manifest:** 15 hull, 0 detail parts (15 rows). Hull: Bearer_A, Bearer_B, Plank_1, Plank_2, Plank_3, Plank_4, Plank_5, Plank_6, Sheet_A, Sheet_Rim_A, Sheet_B, Sheet_Rim_B, Loose_Board, Shim_A, Shim_B. Detail: none.
- Hull rule: every `hull` row has min dimension ≥ 0.020 m (2 × 0.008 m ink + 0.004 m painted core). `detail` rows are only sub-threshold small parts (max dimension ≤ 0.20 m) left as painted detail on their carrier.
- Ink material `ink`: base #2A1C14, roughness 1.0, metallic 0, specular 0, emission 0, alpha 1, backface culling ON, no `COLOR_0` (style/verifier rule).
- Painted material `mat_prop-board-stack`: one 1024 px sRGB atlas, roughness 0.95, metallic 0, specular 0.10, no other maps. Vertex colour `Col` (Byte Color, Face Corner) is on the painted mesh only: light (1.00, 1.00, 1.00) for d ≥ 0.20, mid (0.80, 0.75, 0.68) for -0.25 ≤ d < 0.20, dark (0.56, 0.46, 0.38) for d < -0.25, d = dot(face normal, normalize(0.4, 0.5, 0.75)).

## Collision and use

- Collision box: x -0.80..0.80, y 0.00..0.70, z -0.30..0.30 m — matches Bounds and part-table AABB.
- Collision: one box matching the visible mesh: 1.60 × 0.60 × 0.70 m centred on the origin; solid obstacle/cover.
- Player use: yard/road set dressing; solid. Corrugation ridges, rust and nail heads are paint only.

## Sheet traps

- Section 10 gives no dimensions: 1.60 × 0.60 × 0.70 m is this spec's value.
- Sheets stand on Plank_6 (bottom y 0.296) and end inside the folded rims (Sheet_A top 0.68 inside Rim_A 0.66..0.70; Sheet_B top 0.62 inside Rim_B 0.60..0.64); the loose board lies at z -0.30..-0.06 on the ground and its back face touches the bearer fronts at z -0.06.
- Sheet_A z 0.202..0.238 and Sheet_B z 0.238..0.274 stay inside z ±0.30.
- Corrugated ridges, rust and nail heads are paint only; keep the corrugation to a painted stripe pattern on flat boxes.
- Palette from section 08: weathered wood #8C7A64, wet asphalt #3A4448, rust #B15E3A/#A6512A. No readable text on planks.
- The dry corrugated sheet colours in section 08 (corrugated rust swatch) are paint references, not separate materials.

## Atlas

- One 1024 px sRGB atlas `models/prop-board-stack/prop-board-stack-paint.png` (8,300 B), 15 rectangular face-band tiles, 2 px pad, NO `_filler` and no empty background (unused area filled with mid tone RGB 112,98,80).
- Tile width = `TILE_PX`; tile height = `round(width × UV_BAND)` except the two rims, which use a fixed 24 px strip height because their face band would be only 3 px tall. Packed max y 174, tile area 128,192 px.
  - Sheet_A 256×76, Sheet_B 256×69; Plank_1..6 192×54; Loose_Board 192×51; Bearer_A/B 128×28; Shim_A/B 96×38; Sheet_Rim_A/B 96×24.
- Box UVs: `assign_uv.put()` divides v by `UV_BAND` so the face band fills the rectangular tile (u unchanged).
- Clean flat paint, no hatching, wear, scratch/grain dashes, knot blobs, mud blobs, dent arcs or random rust streaks:
  - Sheet_A/B: 3 hard bands, 14 crisp rib stripes, crisp top/bottom fold lines, 3 crisp square nail heads, 2 crisp rust patches.
  - Plank_1..6: 3 hard bands, crisp edge lines, 2 crisp bearer nail pairs (4 square nails).
  - Loose_Board: 3 hard bands, 2 crisp edge lines, 2 square nail heads, 1 crisp mud edge band.
  - Bearer_A/B: raised base, 3 bands, crisp end lines, 1 crisp nail pair (2 square nails).
  - Sheet_Rim_A/B: 3 bands, crisp top lip and bottom line, 14 clean vertical corrugation bars.
  - Shim_A/B: raised base, 3 bands, 2 crisp end lines, 1 nail dot.
- Luma: lift on the real PIL `convert("L")` value (floor 45.5) and Rec.709 (floor 45.0); asserts PIL ≥ 44.5 and Rec.709 ≥ 44 on the saved PNG. Saved PNG PIL min 47, max 210, Rec.709 min 45.53, 0 px under 44. Bearer_A/B PIL min 49 and Shim_A/B PIL min 64 (raised base, lifted to ≥ 48).

## Done when

- [ ] Bounds: x -0.80..0.80, y 0.00..0.70, z -0.30..0.30 m
- [ ] Collision box matches Bounds: x -0.80..0.80, y 0.00..0.70, z -0.30..0.30 m
- [ ] Budget: paint tris 960 / cap 4000; ink tris 960; total 1920 / cap 8000; draws 2 / max 2; materials 2 / max 2; atlas 1024 px; GLB < 1024 KB
- [x] Current pass gates: paint tris 960 <= 6,000; total tris 1,920 <= 20,000; draws 2 <= 3; GLB 142,428 B < 1.5 MB
- [ ] Hull manifest: 15 hull, 0 detail parts (see Ink)

## Fix pass 3 (judge FAIL)

- Judge scored 2/10 FAIL: hard gate fail was PIL `convert("L")` min 41 with 4,689 px below 44; `lift_luma(IMG, 41)` with `assert >= 36` was too weak.
- All 15 tiles repainted clean (no hatch, wear, scratch/grain dashes, knot blobs, mud blobs, dent arcs, random rust streaks or round nail blobs); see Atlas for the per-tile clean features.
- Atlas repacked: `_filler` deleted, 15 rectangular face-band tiles (height = round(width × UV_BAND), 2 px pad; rims fixed 24 px strip height), UV v scaled by `UV_BAND`, unused background filled with mid tone.
- Luma gate fixed: real PIL `convert("L")` lift floor 45.5 plus Rec.709 floor 45.0; asserts PIL ≥ 44.5 and Rec.709 ≥ 44 on the saved PNG. Saved PIL min 47 (was 41), Rec.709 min 45.53. Bearer_A/B and Shim_A/B base colours raised; their tile PIL min is 49 and 64 (≥ 48).
- Geometry unchanged from fix pass 2 (loose board on the ground touching the bearer front at z -0.06, inside z ±0.30; sheets on Plank_6 inside the folded rims; bounds x -0.80..0.80, y 0.00..0.70, z -0.30..0.30).
- Docs: header wiring fixed to base `web/model_pack.js:108`; ink material text corrected (roughness 1.0, specular 0, backface cull, no `COLOR_0`; `Col` on the painted mesh only); current gate caps recorded; Atlas section added; README bytes/SHA and true luma values updated; manifest bytes 142,428 (actual new GLB; was 170,120 at 32505d2); missing COORDINATION line for 32505d2 added.
- Checks: `python models/prop-board-stack/build/precheck_layout.py` -> `PRECHECK_OK` (15 parts tris/volume/AABB ok, bounds, contacts, tile pack, saved PNG PIL min 47, Rec.709 min 45.53, Bearer/Shim tile min 49/64). `python tools/check_model_spec.py models/specs/prop-board-stack.md` -> `PASS prop-board-stack` (1/1 specs pass).
- Renders and 390x844 shot: not done (no prop render path in the repo; `tools/render_spots.py` renders world spots only).

<!-- fixpass3-prop-board-stack -->
