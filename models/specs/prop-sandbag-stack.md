# prop-sandbag-stack

- **Ref:** `night_raid_sheet.webp` 10 — Props set dressing (sandbag stack, and sections 01/02/07). **Id:** `prop-sandbag-stack` — wired in base `web/model_pack.js` (`nightProps.sandbag_stack: 'prop-sandbag-stack'`), not placed by game code yet. **File:** `models/prop-sandbag-stack/prop-sandbag-stack.glb`.
- **One line:** Low cream-tan sandbag wall: 3 courses of stacked filled bags on the ground.
- **Class:** prop
- **Ink thickness:** 0.008 m
- **Size (W × D × H):** 1.20 × 0.61 × 0.48 m
- **Bounds (x, y, z):** x -0.60..0.60, y 0.00..0.48, z -0.305..0.305 m
- **Collision box:** x -0.60..0.60, y 0.00..0.48, z -0.305..0.305 m

## Size, grid, origin

- W × D × H: 1.20 × 0.61 × 0.48 m (header = part-table bounds = collision box = Done-when bounds).
- No grid footprint (yard/road prop).
- Origin: ground centre, front -Z (+Y up; Blender front +Y). Root node `PropSandbagStack_Root`.
- Three courses × 2 bags wide × 2 bags deep, running bond: courses 1 and 3 use 0.58 × 0.16 × 0.28 m bags; course 2 uses 0.70 + 0.46 m bags per row so its seams stagger to x +0.12 (front) and x -0.12 (back). Course 1 and course 2 centre seams overlap 10 mm; course 3 uses two 0.58 m bags at x ±0.29 that butt edge to edge at x 0 (0 mm overlap; fix pass 2 removed the exposed coplanar top seam). All rows sit at z ±0.135 and front/back rows overlap 10 mm in z. Wall 1.20 m wide (ties reach x ±0.60), 0.61 m deep (ties reach z ±0.305), 0.48 m high. Each bag is a 7-ring oct pillow prism (112 tris, not 12-tri boxes): flat bottom, full-height ends, middle ring top sags 6–11 mm (shapes A–D: 9.6 / 8.0 / 11.2 / 6.4 mm).

## Parts (painted meshes `PropSandbagStack_Paint`, one atlas `mat_prop-sandbag-stack`, 1024 px; hull rule in Ink)

### PropSandbagStack_Paint

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| Bag_1_1 | sandbag, oct pillow | 0.58 × 0.16 × 0.28 | -0.285, 0.08, -0.135 | #B59E78 | 112 | hull |
| Bag_1_2 | sandbag, oct pillow | 0.58 × 0.16 × 0.28 | 0.285, 0.08, -0.135 | #A58E68 | 112 | hull |
| Bag_1_3 | sandbag, oct pillow | 0.58 × 0.16 × 0.28 | -0.285, 0.08, 0.135 | #A58E68 | 112 | hull |
| Bag_1_4 | sandbag, oct pillow | 0.58 × 0.16 × 0.28 | 0.285, 0.08, 0.135 | #B59E78 | 112 | hull |
| Bag_2_1 | sandbag, oct pillow | 0.70 × 0.16 × 0.28 | -0.225, 0.24, -0.135 | #A58E68 | 112 | hull |
| Bag_2_2 | sandbag, oct pillow | 0.46 × 0.16 × 0.28 | 0.345, 0.24, -0.135 | #B59E78 | 112 | hull |
| Bag_2_3 | sandbag, oct pillow | 0.46 × 0.16 × 0.28 | -0.345, 0.24, 0.135 | #B59E78 | 112 | hull |
| Bag_2_4 | sandbag, oct pillow | 0.70 × 0.16 × 0.28 | 0.225, 0.24, 0.135 | #A58E68 | 112 | hull |
| Bag_3_1 | sandbag, oct pillow | 0.58 × 0.16 × 0.28 | -0.29, 0.4, -0.135 | #B59E78 | 112 | hull |
| Bag_3_2 | sandbag, oct pillow | 0.58 × 0.16 × 0.28 | 0.29, 0.4, -0.135 | #A58E68 | 112 | hull |
| Bag_3_3 | sandbag, oct pillow | 0.58 × 0.16 × 0.28 | -0.29, 0.4, 0.135 | #A58E68 | 112 | hull |
| Bag_3_4 | sandbag, oct pillow | 0.58 × 0.16 × 0.28 | 0.29, 0.4, 0.135 | #B59E78 | 112 | hull |
| Bag_Tie_L | bag tie knot | 0.04 × 0.05 × 0.05 | -0.58, 0.4, 0.28 | #8C7A64 | 36 | hull |
| Bag_Tie_R | bag tie knot | 0.04 × 0.05 × 0.05 | 0.58, 0.4, -0.28 | #8C7A64 | 36 | hull |

## Ink (all hulled parts, class thickness 0.008 m)

- **Ink mesh:** `PropSandbagStack_ink`
- Solidify 0.008 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Class ink thickness from `models/STYLE_BLENDER.md` (prop = 0.008 m).
- **Hull manifest:** 14 hull, 0 detail parts (14 rows). Hull: Bag_1_1, Bag_1_2, Bag_1_3, Bag_1_4, Bag_2_1, Bag_2_2, Bag_2_3, Bag_2_4, Bag_3_1, Bag_3_2, Bag_3_3, Bag_3_4, Bag_Tie_L, Bag_Tie_R. Detail: none.
- Hull rule: every `hull` row has min dimension ≥ 0.020 m (2 × 0.008 m ink + 0.004 m painted core). `detail` rows are only sub-threshold small parts (max dimension ≤ 0.20 m) left as painted detail on their carrier.
- Ink material `ink`: base #2A1C14, roughness 1.0, metallic 0, specular 0, emission 0, alpha 1, backface culling ON, no `COLOR_0`; the ink mesh has no `Col` attribute.
- Painted material `mat_prop-sandbag-stack`: one 1024 px sRGB atlas, roughness 0.95, metallic 0, specular 0.10, no other maps. Vertex colour `Col` (Byte Color, Face Corner) is on the painted mesh only: light (1.00, 1.00, 1.00) for d ≥ 0.20, mid (0.80, 0.75, 0.68) for -0.25 ≤ d < 0.20, dark (0.56, 0.46, 0.38) for d < -0.25, d = dot(face normal, normalize(0.4, 0.5, 0.75)).

## Collision and use

- Collision box: x -0.60..0.60, y 0.00..0.48, z -0.305..0.305 m — matches Bounds and part-table AABB.
- Collision: one box matching the visible mesh: 1.20 × 0.60 × 0.48 m centred on the origin; solid cover.
- Player use: low cover prop; seams, folds and dirt are paint only; no readable text.

## Sheet traps

- Section 10 is a visual set-dressing panel with no dimensions or turntable: dimensions are this spec's values, not from the picture.
- Palette from section 08 (cream house #E8DFC8, weathered wood #8C7A64, rust #B15E3A, wet asphalt #3A4448); bags are canvas cream/tan variants (#B59E78 / #A58E68), no bright accents.
- No readable text; seams, folds, blank patches and dirt are paint only.
- Sandbag stack is *not* a buildable piece; `base-barricade` is the buildable tiered wall (different file).
- All bags stay inside x ±0.58 and z ±0.275; tie knots reach x ±0.60 / z ±0.305; each bag is a 7-ring oct pillow prism (112 tris), flat bottom, full-height ends.

## Atlas (fix pass 3)

- One 1024 px sRGB atlas, 14 rectangular face-band tiles (12 bag tiles width 224 px, 2 tie tiles width 128 px; height = width × face-band ratio, 2 px pad, packed max y 450, tile area 327,552 px, no filler waste).
- Every bag tile: 3 hard value bands, crisp top hem and end seams with stitch ticks, one crisp fold line, at most one clean blank patch box (on alternate bags), 5-6 colours per bag tile; 4 colours per tie tile. Tie tiles: 3 hard bands + 4 crisp twine wraps. No weave dashes, hatching, blobs, wear, zig-zag creases or random marks; no lettering.
- PIL convert("L") min 67, max 201 (Rec.601 min 67.41; floor 44+; no lift needed).
- Box UV v is normalized by layout.UV_BAND so each rectangular tile is the exact face band.

## Done when

- [ ] Bounds: x -0.60..0.60, y 0.00..0.48, z -0.305..0.305 m
- [ ] Collision box matches Bounds: x -0.60..0.60, y 0.00..0.48, z -0.305..0.305 m
- [ ] Budget: paint tris 1416 / cap 4000; ink tris 1416; total 2832 / cap 8000; draws 2 / max 2; materials 2 / max 2; atlas 1024 px; GLB < 1024 KB
- [ ] Hull manifest: 14 hull, 0 detail parts (see Ink)

<!-- fixpass2-prop-sandbag-stack-top-seam -->

## fix pass 3 (judge FAIL)

- All 14 tiles repainted clean: bag tiles have 3 hard bands, crisp hem/end seams with stitch ticks, one crisp fold line and at most one clean blank patch box; tie tiles have 3 bands + 4 crisp twine wraps. No weave dashes, hatching, blobs, wear, zig-zag creases or random marks; colour set measured at 5-6 colours per bag tile and 4 per tie tile.
- Filler dropped; atlas repacked into 14 rectangular face-band tiles (max y 450, tile area 327,552 px, 2 px pad); build assign_uv normalizes box UV v by UV_BAND.
- Luma floor 44.5; PIL min 67, Rec.601 min 67.41 (no lift needed).
- Geometry: course 3 back row moved from z 0.14 to z 0.135 so all rows are symmetric at z ±0.135; course 3 bags stay at x ±0.29 (butt at x 0, no overlap) and the spec overlap/bounds claims are corrected (bags inside x ±0.58 / z ±0.275; courses 1-2 overlap 10 mm, course 3 butts).
- Spec: 6 duplicate Sheet traps bullets removed, x bounds ±0.58 and overlap text corrected, ink material rule fixed (roughness 1.0, specular 0, backface cull, no COLOR_0; Col on paint only).
- Counts unchanged: 14 parts (14 hull), 1416 paint + 1416 ink = 2832 tris, 2 draws, 2 materials, 1024 px atlas; bounds x -0.60..0.60, y 0.00..0.48, z -0.305..0.305; ink 0.008 m nominal / 0.0115 m max.
- GLB 226,172 B, SHA-256 `4d5d99d61479c4909b717c4093f052e2e72a92a03c89d086dba13ae3c674fd2a`; precheck_layout.py PRECHECK_OK; built live in the open Blender window on Air12_Lite (MCP).

<!-- fixpass3-prop-sandbag-stack -->
