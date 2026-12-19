# prop-planter-box

- **Ref:** Drive `roger-night-raid-ref-sheet.webp` section 10 — Props set dressing (timber planter box with shrub); no separate planter sheet exists. **Id:** `prop-planter-box` — wired in base `web/model_pack.js:109` (`nightProps.planter_box: 'prop-planter-box'`, preloaded by `web/game.js`); no game code places night props yet. **File:** `models/prop-planter-box/prop-planter-box.glb`.
- **One line:** Low weathered timber planter box with dry soil and a low overgrown shrub spilling over the rim.
- **Class:** prop
- **Ink thickness:** 0.008 m
- **Size (W × D × H):** 0.90 × 0.60 × 0.62 m
- **Bounds (x, y, z):** x -0.45..0.45, y 0.00..0.62, z -0.30..0.30 m
- **Collision box:** x -0.45..0.45, y 0.00..0.62, z -0.30..0.30 m

## Size, grid, origin

- W × D × H: 0.90 × 0.60 × 0.62 m (header = part-table bounds = collision box = Done-when bounds).
- No grid footprint (yard/road prop).
- Origin: ground centre, front -Z (+Y up; Blender front +Y). Root node `PropPlanterBox_Root`.
- 0.90 × 0.60 × 0.62 m: planter box 0.90 × 0.60 × 0.44 m with 4 timber corner posts flush with the boards (0.08 m square, same wood palette #6B4630), front/back boards 0.74 m long and side boards 0.44 m long between the corner inner faces, top rim boards 0.74 m long between the corner posts, soil mound y 0.38..0.44 (top level with the rim tops), five shrub cones rooted at y 0.42 whose bases overhang the rim inner edge, and three dry stems (y 0.40..0.62) rising over the corner tops; highest tip is y 0.62 m (height cap and collision box).

## Parts (painted meshes `PropPlanterBox_Paint`, one atlas `mat_prop-planter-box`, 1024 px; hull rule in Ink)

### PropPlanterBox_Paint

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| Box_Front | planter board, chamfered, between corner posts | 0.74 × 0.4 × 0.08 | 0, 0.2, -0.26 | #8C7A64 | 60 | hull |
| Box_Back | planter board, chamfered, between corner posts | 0.74 × 0.4 × 0.08 | 0, 0.2, 0.26 | #8C7A64 | 60 | hull |
| Box_L | planter board, chamfered, between corner posts | 0.08 × 0.4 × 0.44 | -0.41, 0.2, 0 | #6B4630 | 60 | hull |
| Box_R | planter board, chamfered, between corner posts | 0.08 × 0.4 × 0.44 | 0.41, 0.2, 0 | #6B4630 | 60 | hull |
| Corner_FL | timber corner post, flush with boards | 0.08 × 0.44 × 0.08 | -0.41, 0.22, -0.26 | #6B4630 | 56 | hull |
| Corner_FR | timber corner post, flush with boards | 0.08 × 0.44 × 0.08 | 0.41, 0.22, -0.26 | #6B4630 | 56 | hull |
| Corner_BL | timber corner post, flush with boards | 0.08 × 0.44 × 0.08 | -0.41, 0.22, 0.26 | #6B4630 | 56 | hull |
| Corner_BR | timber corner post, flush with boards | 0.08 × 0.44 × 0.08 | 0.41, 0.22, 0.26 | #6B4630 | 56 | hull |
| Lid_F | top rim board, between corner posts | 0.74 × 0.04 × 0.06 | 0, 0.42, -0.27 | #6B4630 | 40 | hull |
| Lid_B | top rim board, between corner posts | 0.74 × 0.04 × 0.06 | 0, 0.42, 0.27 | #6B4630 | 40 | hull |
| Soil | soil fill, mounded dome (axis y, 8 rings) | 0.74 × 0.06 × 0.44 | 0, 0.41, 0 | #5C4A3A | 64 | hull |
| Shrub_1 | shrub cone, 8-sided, overhangs rim | 0.5 × 0.18 × 0.5 | -0.14, 0.51, 0 | #5A7830 | 80 | hull |
| Shrub_2 | shrub cone, 8-sided, overhangs rim | 0.46 × 0.18 × 0.46 | 0.16, 0.51, 0.04 | #6E7048 | 64 | hull |
| Shrub_3 | shrub cone, 8-sided, overhangs rim | 0.38 × 0.18 × 0.38 | 0.06, 0.51, -0.06 | #4F5F4A | 64 | hull |
| Shrub_4 | shrub cone, 8-sided, overhangs rim | 0.32 × 0.14 × 0.32 | -0.24, 0.49, -0.1 | #5A7830 | 48 | hull |
| Shrub_Top | shrub tip cone, 8-sided | 0.18 × 0.1 × 0.18 | -0.1, 0.57, 0 | #6E7048 | 32 | hull |
| Dry_Stem_1 | dry stem, 6-sided, over corner top | 0.024 × 0.22 × 0.024 | -0.42, 0.51, 0.26 | #8C7A64 | 32 | hull |
| Dry_Stem_2 | dry stem, 6-sided, over corner top | 0.024 × 0.22 × 0.024 | 0.42, 0.51, -0.26 | #8C7A64 | 32 | hull |
| Dry_Stem_3 | dry stem, 6-sided, over corner top | 0.024 × 0.22 × 0.024 | 0.42, 0.51, 0.26 | #8C7A64 | 32 | hull |

## Ink (all hulled parts, class thickness 0.008 m)

- **Ink mesh:** `PropPlanterBox_ink`
- Solidify 0.008 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Class ink thickness from `models/STYLE_BLENDER.md` (prop = 0.008 m).
- **Hull manifest:** 19 hull, 0 detail parts (19 rows). Hull: Box_Front, Box_Back, Box_L, Box_R, Corner_FL, Corner_FR, Corner_BL, Corner_BR, Lid_F, Lid_B, Soil, Shrub_1, Shrub_2, Shrub_3, Shrub_4, Shrub_Top, Dry_Stem_1, Dry_Stem_2, Dry_Stem_3. Detail: none.
- Hull rule: every `hull` row has min dimension ≥ 0.020 m (2 × 0.008 m ink + 0.004 m painted core). `detail` rows are only sub-threshold small parts (max dimension ≤ 0.20 m) left as painted detail on their carrier.
- Ink material `ink`: base #2A1C14, roughness 1.0, metallic 0, specular 0, emission 0, alpha 1, backface culling ON, no `COLOR_0` (style/verifier rule).
- Painted material `mat_prop-planter-box`: one 1024 px sRGB atlas, roughness 0.95, metallic 0, specular 0.10, no other maps. Vertex colour `Col` (Byte Color, Face Corner) is on the painted mesh only: light (1.00, 1.00, 1.00) for d ≥ 0.20, mid (0.80, 0.75, 0.68) for -0.25 ≤ d < 0.20, dark (0.56, 0.46, 0.38) for d < -0.25, d = dot(face normal, normalize(0.4, 0.5, 0.75)).

## Collision and use

- Collision box: x -0.45..0.45, y 0.00..0.62, z -0.30..0.30 m — matches Bounds and part-table AABB.
- Collision: one box matching the visible mesh: 0.90 × 0.60 × 0.62 m centred on the origin; solid obstacle/cover.
- Player use: yard/road set dressing; solid. Moss, leaves and dry soil colour are paint only.

## Sheet traps

- Ref: Drive `roger-night-raid-ref-sheet.webp` section 10 (no separate planter sheet exists). Section 10 gives no dimensions: 0.90 × 0.60 × 0.62 m is this spec's value.
- Ref decision (fix pass 3): the 4 corners are timber posts flush with the boards (same wood palette #6B4630 as the sides/rim), not stone; the weeds spill over the rim (shrub bases overhang the rim inner edge, dry stems rise over the corner tops). Section 08 has no stone swatch; the "weed/overgrowth" reference swatches are the closest paint references (shrub greens #5A7830 / #6E7048 / #4F5F4A).
- No readable text; overgrowth is paint and the listed low-poly cones and stems only — no grass blades or extra foliage outside the 0.90 × 0.60 m rect.
- 4 timber corner posts 0.08 m square, y 0..0.44, flush with the boards: outer faces x ±0.45, z ±0.30; inner faces x ±0.37, z ±0.22. Front/back boards 0.74 m long meet the corner inner faces at x ±0.37; side boards 0.44 m long meet them at z ±0.22; rim boards 0.74 m long sit between the corner posts.
- Weeds spill over the rim: shrub bases overhang the rim inner edge (x ±0.37, z ±0.22) and dry stems rise over the corner tops; highest tip is y 0.62 m (height cap and collision box). Shrubs are rooted in the soil at y 0.42 m; stems start at y 0.40 m inside the corner tops.

## Atlas

- One 1024 px sRGB atlas `models/prop-planter-box/prop-planter-box-paint.png` (12,094 B), 19 rectangular face-band tiles, 2 px pad, NO `_filler` and no empty background (unused area filled with mid tone RGB 112,98,80).
- Tile width = `TILE_PX`; tile height = `round(width × UV_BAND)` except lids and dry stems, which use a fixed 24 px strip height because their face band would be only 10 px / 7 px tall. Packed max y 374, tile area 282,240 px.
  - Soil 256×152; Box_Front/Back 192×104; Box_L/R 192×175; Shrub_1 192×192; Shrub_2/3 160×160; Shrub_4 128×128; Shrub_Top 96×96; Corner_FL/FR/BL/BR 128×23; Lid_F/B 128×24; Dry_Stem_1/2/3 64×24.
- Box UVs: `assign_uv.put()` divides v by `UV_BAND` so the face band fills the rectangular tile (u unchanged).
- Clean flat paint, no hatching, wear, grain dashes, knot blobs, moss/mud blobs, leaf-blob fields, twig dashes, clod blobs, straw dashes, speckles, cracks or mottling:
  - Soil: 3 hard bands, crisp edge lines, 4 crisp square pebble marks, 1 crisp crack line.
  - Shrub_1..4, Shrub_Top: 3 hard bands down the cone, crisp facet lines, 5 crisp angular leaf shapes per tile.
  - Box_Front/Back/L/R: 3 hard bands, 2 crisp joint lines, square nail heads in 2 pairs (4 nails), 1 crisp moss edge band.
  - Corner_FL/FR/BL/BR: timber matching the boards, 3 hard bands, crisp bevel lines, 1 crisp joint line, 3 crisp chip marks, 1 crisp moss base band.
  - Lid_F/B: 3 bands, crisp lip and shadow lines, 2 crisp square nails, 1 crisp moss patch.
  - Dry_Stem_1/2/3: 3 bands, 1 crisp node line, 1 split-end line.
- Luma: lift on the real PIL `convert("L")` value (floor 45.5) and Rec.709 (floor 45.0); asserts PIL ≥ 44.5 and Rec.709 ≥ 44 on the saved PNG (also per tile). Saved PNG PIL min 46, max 161, Rec.709 min 45.34, 0 px under 44.

## Done when

- [ ] Bounds: x -0.45..0.45, y 0.00..0.62, z -0.30..0.30 m
- [ ] Collision box matches Bounds: x -0.45..0.45, y 0.00..0.62, z -0.30..0.30 m
- [ ] Budget: paint tris 992 / cap 4000; ink tris 992; total 1984 / cap 8000; draws 2 / max 2; materials 2 / max 2; atlas 1024 px; GLB < 1024 KB
- [x] Current pass gates: paint tris 992 <= 6,000; total tris 1,984 <= 20,000; draws 2 <= 3; GLB 161,684 B < 1.5 MB
- [ ] Hull manifest: 19 hull, 0 detail parts (see Ink)

## Fix pass 3 (judge FAIL)

- Judge scored 2/10 FAIL: hard gate fail was PIL `convert("L")` min 41 with 11,642 px below 44; the luma lift was too weak.
- Ref: Drive `roger-night-raid-ref-sheet.webp` section 10 (no separate planter sheet exists). Per the ref decision: 4 timber corner posts flush with the boards (same wood palette #6B4630, 0.08 m square, outer faces x ±0.45 / z ±0.30, inner faces x ±0.37 / z ±0.22); front/back boards 0.74 m, side boards 0.44 m, rim boards 0.74 m meet the corner inner faces; weeds spill over the rim (shrub bases overhang the rim inner edge, dry stems rise over the corner tops) with bounds height still 0.62 m and the same collision box.
- All 19 tiles repainted clean (no hatch, wear, grain dashes, knot blobs, moss/mud blobs, leaf-blob fields, twig dashes, clod blobs, straw dashes, speckles, cracks or mottling); see Atlas for the per-tile clean features.
- Atlas repacked: `_filler` deleted, 19 rectangular face-band tiles (height = round(width × UV_BAND), 2 px pad; lids and stems fixed 24 px strip height), UV v scaled by `UV_BAND`, unused background filled with mid tone.
- Luma gate fixed: real PIL `convert("L")` lift floor 45.5 plus Rec.709 floor 45.0; asserts PIL ≥ 44.5 and Rec.709 ≥ 44 on the saved PNG (also per tile). Saved PIL min 46 (was 41), Rec.709 min 45.34; 0 px under 44.
- Docs: ref cited as Drive `roger-night-raid-ref-sheet.webp` section 10; 5 duplicate "Shrub tips stop at y 0.62 m" bullets removed; ink material text corrected (roughness 1.0, specular 0, backface cull, no `COLOR_0`; `Col` on the painted mesh only); current gate caps recorded; Atlas section added; README bytes/SHA and true luma values updated; manifest bytes 161,684; missing COORDINATION line for eb73af1 added.
- Checks: `python models/prop-planter-box/build/precheck_layout.py` -> `PRECHECK_OK` (19 parts tris/volume/AABB ok, bounds, contacts, timber corners flush with boards, shrubs overhang rim, stems over corner tops, tile pack, saved PNG PIL min 46, Rec.709 min 45.34). `python tools/check_model_spec.py models/specs/prop-planter-box.md` -> `PASS prop-planter-box` (1/1 specs pass).
- Renders and 390x844 shot: not done (no prop render path in the repo; `tools/render_spots.py` renders world spots only).

<!-- fixpass3-prop-planter-box -->
