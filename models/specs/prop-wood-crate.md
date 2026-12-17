# prop-wood-crate

- **Ref:** `night_raid_sheet.webp` 10 — Props set dressing (wooden crate). **Id:** `prop-wood-crate` — wired in base `web/model_pack.js` (`nightProps.wood_crate: 'prop-wood-crate'`), not placed by game code yet. **File:** `models/prop-wood-crate/prop-wood-crate.glb`.
- **One line:** Weathered 0.8 m slatted wooden shipping crate with corner battens and faded stencil rectangle.
- **Class:** prop
- **Ink thickness:** 0.008 m
- **Size (W × D × H):** 0.80 × 0.80 × 0.80 m
- **Bounds (x, y, z):** x -0.40..0.40, y 0.00..0.80, z -0.40..0.40 m
- **Collision box:** x -0.40..0.40, y 0.00..0.80, z -0.40..0.40 m

## Size, grid, origin

- W × D × H: 0.80 × 0.80 × 0.80 m (header = part-table bounds = collision box = Done-when bounds).
- No grid footprint (yard/road prop).
- Origin: ground centre, front -Z (stencil face to -Z; +Y up; Blender front +Y). Root node `PropWoodCrate_Root`.
- 0.80 × 0.80 × 0.80 m slatted crate: four corner battens (full oct section, ends inside the rails), 4 horizontal slats per side at y 0.13 / 0.31 / 0.49 / 0.66 (gaps 0.04 / 0.04 / 0.03 m; bottom row rests on the bottom rails, top row meets the top rails; slat ends meet the batten inner faces at x/z ±0.33), top and bottom rails forming closed frames (rail ends meet the batten inner faces), three lid boards (Lid_A / Lid_C shortened to 0.644 with ends inside the side rails) and three floor boards along Z on the bottom rails at y 0.06..0.096; open slat sides (no solid core box).

## Parts (painted meshes `PropWoodCrate_Paint`, one atlas `mat_prop-wood-crate`, 1024 px; hull rule in Ink)

### PropWoodCrate_Paint

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| Batten_FL | corner batten, chamfered | 0.068 × 0.78 × 0.068 | -0.364, 0.4, -0.364 | #6B4630 | 48 | hull |
| Batten_FR | corner batten, chamfered | 0.068 × 0.78 × 0.068 | 0.364, 0.4, -0.364 | #6B4630 | 48 | hull |
| Batten_BL | corner batten, chamfered | 0.068 × 0.78 × 0.068 | -0.364, 0.4, 0.364 | #6B4630 | 48 | hull |
| Batten_BR | corner batten, chamfered | 0.068 × 0.78 × 0.068 | 0.364, 0.4, 0.364 | #6B4630 | 48 | hull |
| Slat_F1 | front slat, bevelled | 0.66 × 0.14 × 0.036 |0, 0.13, -0.382| #8C7A64 | 36 | hull |
| Slat_F2 | front slat, bevelled | 0.66 × 0.14 × 0.036 |0, 0.31, -0.382| #8C7A64 | 36 | hull |
| Slat_F3 | front slat, bevelled | 0.66 × 0.14 × 0.036 |0, 0.49, -0.382| #8C7A64 | 36 | hull |
| Slat_F4 | front slat, bevelled | 0.66 × 0.14 × 0.036 |0, 0.66, -0.382| #8C7A64 | 36 | hull |
| Slat_B1 | back slat, bevelled | 0.66 × 0.14 × 0.036 |0, 0.13, 0.382| #8C7A64 | 36 | hull |
| Slat_B2 | back slat, bevelled | 0.66 × 0.14 × 0.036 |0, 0.31, 0.382| #8C7A64 | 36 | hull |
| Slat_B3 | back slat, bevelled | 0.66 × 0.14 × 0.036 |0, 0.49, 0.382| #8C7A64 | 36 | hull |
| Slat_B4 | back slat, bevelled | 0.66 × 0.14 × 0.036 |0, 0.66, 0.382| #8C7A64 | 36 | hull |
| Slat_L1 | side slat, bevelled | 0.036 × 0.14 × 0.66 |-0.382, 0.13, 0| #8C7A64 | 36 | hull |
| Slat_L2 | side slat, bevelled | 0.036 × 0.14 × 0.66 |-0.382, 0.31, 0| #8C7A64 | 36 | hull |
| Slat_L3 | side slat, bevelled | 0.036 × 0.14 × 0.66 |-0.382, 0.49, 0| #8C7A64 | 36 | hull |
| Slat_L4 | side slat, bevelled | 0.036 × 0.14 × 0.66 |-0.382, 0.66, 0| #8C7A64 | 36 | hull |
| Slat_R1 | side slat, bevelled | 0.036 × 0.14 × 0.66 |0.382, 0.13, 0| #8C7A64 | 36 | hull |
| Slat_R2 | side slat, bevelled | 0.036 × 0.14 × 0.66 |0.382, 0.31, 0| #8C7A64 | 36 | hull |
| Slat_R3 | side slat, bevelled | 0.036 × 0.14 × 0.66 |0.382, 0.49, 0| #8C7A64 | 36 | hull |
| Slat_R4 | side slat, bevelled | 0.036 × 0.14 × 0.66 |0.382, 0.66, 0| #8C7A64 | 36 | hull |
| Rail_TF | top rail | 0.8 × 0.07 × 0.07 | 0, 0.765, -0.365 | #6B4630 | 40 | hull |
| Rail_TB | top rail | 0.8 × 0.07 × 0.07 | 0, 0.765, 0.365 | #6B4630 | 40 | hull |
| Rail_TL | top rail | 0.07 × 0.07 × 0.66 | -0.365, 0.765, 0 | #6B4630 | 40 | hull |
| Rail_TR | top rail | 0.07 × 0.07 × 0.66 | 0.365, 0.765, 0 | #6B4630 | 40 | hull |
| Rail_BF | bottom rail | 0.8 × 0.06 × 0.06 | 0, 0.03, -0.37 | #43332A | 32 | hull |
| Rail_BB | bottom rail | 0.8 × 0.06 × 0.06 | 0, 0.03, 0.37 | #43332A | 32 | hull |
| Rail_BL | bottom rail | 0.06 × 0.06 × 0.66 | -0.37, 0.03, 0 | #43332A | 32 | hull |
| Rail_BR | bottom rail | 0.06 × 0.06 × 0.66 | 0.37, 0.03, 0 | #43332A | 32 | hull |
| Lid_A | lid board, bevelled | 0.24 × 0.036 × 0.644 | -0.26, 0.75, 0 | #8C7A64 | 40 | hull |
| Lid_B | lid board, bevelled | 0.24 × 0.036 × 0.66 | 0, 0.75, 0 | #8C7A64 | 40 | hull |
| Lid_C | lid board, bevelled | 0.24 × 0.036 × 0.644 | 0.26, 0.75, 0 | #8C7A64 | 40 | hull |
| Floor_A | floor board | 0.21 × 0.036 × 0.69 | -0.22, 0.078, 0 | #8C7A64 | 36 | hull |
| Floor_B | floor board | 0.21 × 0.036 × 0.69 | 0, 0.078, 0 | #8C7A64 | 36 | hull |
| Floor_C | floor board | 0.21 × 0.036 × 0.69 | 0.22, 0.078, 0 | #8C7A64 | 36 | hull |

## Ink (all hulled parts, class thickness 0.008 m)

- **Ink mesh:** `PropWoodCrate_ink`
- Solidify 0.008 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Class ink thickness from `models/STYLE_BLENDER.md` (prop = 0.008 m).
- **Hull manifest:** 34 hull, 0 detail parts (34 rows). Hull: Batten_FL, Batten_FR, Batten_BL, Batten_BR, Slat_F1, Slat_F2, Slat_F3, Slat_F4, Slat_B1, Slat_B2, Slat_B3, Slat_B4, Slat_L1, Slat_L2, Slat_L3, Slat_L4, Slat_R1, Slat_R2, Slat_R3, Slat_R4, Rail_TF, Rail_TB, Rail_TL, Rail_TR, Rail_BF, Rail_BB, Rail_BL, Rail_BR, Lid_A, Lid_B, Lid_C, Floor_A, Floor_B, Floor_C. Detail: none.
- Hull rule: every `hull` row has min dimension ≥ 0.020 m (2 × 0.008 m ink + 0.004 m painted core). `detail` rows are only sub-threshold small parts (max dimension ≤ 0.20 m) left as painted detail on their carrier.
- Ink material `ink`: base #2A1C14, roughness 0.95, metallic 0, specular 0.10, emission 0, alpha 1. Vertex colour `Col` (Byte Color, Face Corner): light (1.00, 1.00, 1.00) for d ≥ 0.20, mid (0.80, 0.75, 0.68) for -0.25 ≤ d < 0.20, dark (0.56, 0.46, 0.38) for d < -0.25, d = dot(face normal, normalize(0.4, 0.5, 0.75)).
- Painted material `mat_prop-wood-crate`: one 1024 px sRGB atlas, roughness 0.95, metallic 0, specular 0.10, no other maps.

## Collision and use

- Collision box: x -0.40..0.40, y 0.00..0.80, z -0.40..0.40 m — matches Bounds and part-table AABB.
- Collision: one box matching the visible mesh: 0.80 × 0.80 × 0.80 m centred on the origin; solid obstacle/cover.
- Player use: road and yard dressing; solid obstacle/lootable cover (loot is game-side). Any stencil is a blank faded rectangle (paint only) — no readable text or brand.

## Sheet traps

- Section 10 gives no dimensions: 0.80 m cube is this spec's value.
- Any stencil on the crate is left as a blank faded rectangle (paint only) — no readable text, no brand.
- Palette from section 08 (weathered wood #8C7A64, ink night #1E2A32); keep it low-saturation.
- The buildable storage piece is `base-stash` (locked crate with hasp); this is an open scenery crate, different file.
- Open slat sides are real geometry: 16 slats + 4 corner battens + rails + 3 lid boards, no solid `Body_Core` box; slat gaps are 0.04 m.

## Done when

- [ ] Bounds: x -0.40..0.40, y 0.00..0.80, z -0.40..0.40 m
- [ ] Collision box matches Bounds: x -0.40..0.40, y 0.00..0.80, z -0.40..0.40 m
- [ ] Budget: paint tris 1284 / cap 4000; ink tris 1284; total 2568 / cap 8000; draws 2 / max 2; materials 2 / max 2; atlas 1024 px; GLB < 1024 KB
- [ ] Hull manifest: 34 hull, 0 detail parts (see Ink)
