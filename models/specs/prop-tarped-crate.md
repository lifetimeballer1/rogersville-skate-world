# prop-tarped-crate

- **Ref:** `night_raid_sheet.webp` 10 — Props set dressing (tarped crate; also 01/02). **Id:** `prop-tarped-crate` — wired in base `web/model_pack.js:107` (`nightProps.tarped_crate: 'prop-tarped-crate'`, preloaded by `web/game.js`); not placed by game code yet. **File:** `models/prop-tarped-crate/prop-tarped-crate.glb`.
- **One line:** Low wooden crate draped under a sagging olive tarp, tied with rope, corners of crate showing.
- **Class:** prop
- **Ink thickness:** 0.008 m
- **Size (W × D × H):** 1.00 × 0.80 × 0.86 m
- **Bounds (x, y, z):** x -0.50..0.50, y 0.00..0.86, z -0.40..0.40 m
- **Collision box:** x -0.50..0.50, y 0.00..0.86, z -0.40..0.40 m

## Size, grid, origin

- W × D × H: 1.00 × 0.80 × 0.86 m (header = part-table bounds = collision box = Done-when bounds).
- No grid footprint (yard/road prop).
- Origin: ground centre, front -Z (flap side faces -Z; +Y up; Blender front +Y). Root node `PropTarpedCrate_Root`.
- 1.00 × 0.80 × 0.86 m: crate body 0.92 × 0.64 × 0.72 m, tarp top panel rests on the crate top (y 0.64..0.74), drapes hang to y 0.28 on the batten faces, ridge peaks at 0.86 m; ropes sit on the tarp top (y 0.740..0.776, z ±0.375) outside the ridge fold, not buried; the centred front flap (y 0.07..0.27) touches the hem band (y 0.27..0.33) at y 0.27 with no y overlap, and the hem is centred at z -0.3825 (z -0.400..-0.365).

## Parts (painted meshes `PropTarpedCrate_Paint`, one atlas `mat_prop-tarped-crate`, 1024 px; hull rule in Ink)

### PropTarpedCrate_Paint

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| Crate_Body | crate body, chamfered | 0.92 × 0.64 × 0.72 | 0, 0.32, 0 | #8C7A64 | 76 | hull |
| Crate_Batten_FL | corner batten, 5 mm proud | 0.07 × 0.62 × 0.07 | -0.43, 0.32, -0.33 | #6B4630 | 48 | hull |
| Crate_Batten_FR | corner batten, 5 mm proud | 0.07 × 0.62 × 0.07 | 0.43, 0.32, -0.33 | #6B4630 | 48 | hull |
| Crate_Batten_RL | corner batten, 5 mm proud | 0.07 × 0.62 × 0.07 | -0.43, 0.32, 0.33 | #6B4630 | 48 | hull |
| Crate_Batten_RR | corner batten, 5 mm proud | 0.07 × 0.62 × 0.07 | 0.43, 0.32, 0.33 | #6B4630 | 48 | hull |
| Tarp_Top | tarp top panel, sagging, on crate top | 0.964 × 0.1 × 0.77 | 0, 0.69, 0 | #6E7048 | 96 | hull |
| Tarp_Ridge | tarp ridge fold, on top panel | 0.24 × 0.12 × 0.77 | 0, 0.8, 0 | #5A5E3C | 72 | hull |
| Tarp_Front | tarp front drape | 1 × 0.4 × 0.03 | 0, 0.48, -0.38 | #6E7048 | 80 | hull |
| Tarp_Back | tarp back drape | 1 × 0.4 × 0.03 | 0, 0.48, 0.38 | #6E7048 | 80 | hull |
| Tarp_Side_L | tarp side drape | 0.035 × 0.4 × 0.8 | -0.4825, 0.48, 0 | #5A5E3C | 80 | hull |
| Tarp_Side_R | tarp side drape | 0.035 × 0.4 × 0.8 | 0.4825, 0.48, 0 | #5A5E3C | 80 | hull |
| Tarp_Flap_F | tarp hanging flap, centred | 0.5 × 0.2 × 0.03 | 0, 0.17, -0.383 | #6E7048 | 56 | hull |
| Tarp_Hem_F | tarp hem band, full width | 1 × 0.06 × 0.035 | 0, 0.3, -0.3825 | #5A5E3C | 56 | hull |
| Rope_Cross_A | tie rope, 8-sided | 0.036 × 0.036 × 0.75 | -0.18, 0.758, 0 | #B59E78 | 60 | hull |
| Rope_Cross_B | tie rope, 8-sided | 0.036 × 0.036 × 0.75 | 0.18, 0.758, 0 | #B59E78 | 60 | hull |

## Ink (all hulled parts, class thickness 0.008 m)

- **Ink mesh:** `PropTarpedCrate_ink`
- Solidify 0.008 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Class ink thickness from `models/STYLE_BLENDER.md` (prop = 0.008 m).
- **Hull manifest:** 15 hull, 0 detail parts (15 rows). Hull: Crate_Body, Crate_Batten_FL, Crate_Batten_FR, Crate_Batten_RL, Crate_Batten_RR, Tarp_Top, Tarp_Ridge, Tarp_Front, Tarp_Back, Tarp_Side_L, Tarp_Side_R, Tarp_Flap_F, Tarp_Hem_F, Rope_Cross_A, Rope_Cross_B. Detail: none.
- Hull rule: every `hull` row has min dimension ≥ 0.020 m (2 × 0.008 m ink + 0.004 m painted core). `detail` rows are only sub-threshold small parts (max dimension ≤ 0.20 m) left as painted detail on their carrier.
- Ink material `ink`: base #2A1C14, roughness 1.0, metallic 0, specular 0, emission 0, alpha 1, backface culling ON, no `COLOR_0`; the ink mesh has no `Col` attribute.
- Painted material `mat_prop-tarped-crate`: one 1024 px sRGB atlas, roughness 0.95, metallic 0, specular 0.10, no other maps. Vertex colour `Col` (Byte Color, Face Corner) is on the painted mesh only: light (1.00, 1.00, 1.00) for d ≥ 0.20, mid (0.80, 0.75, 0.68) for -0.25 ≤ d < 0.20, dark (0.56, 0.46, 0.38) for d < -0.25, d = dot(face normal, normalize(0.4, 0.5, 0.75)).

## Collision and use

- Collision box: x -0.50..0.50, y 0.00..0.86, z -0.40..0.40 m — matches Bounds and part-table AABB.
- Collision: one box matching the visible mesh: 1.00 × 0.80 × 0.86 m centred on the origin; solid obstacle/cover.
- Player use: yard/road dressing; solid. Folds and dirt are paint only.

## Sheet traps

- Section 10 gives no dimensions: 1.00 × 0.80 × 0.86 m is this spec's value.
- The tarp is opaque painted geometry; no cloth simulation, no transparency, no wind animation.
- Palette from section 08: tarp uses sage/olive family (#6E7048 / #5A5E3C), rope #B59E78, crate weathered wood #8C7A64. Keep low saturation.
- No readable text on the tarp or crate.
- Corner battens are 5 mm proud of the crate faces (x ±0.465, z ±0.365) over y 0.01..0.63; the tarp drapes rest on the batten faces (inner x ±0.465, z ±0.365), the top panel rests on the crate top at y 0.64, and the ridge rests on the top panel at y 0.74.
- Tie ropes sit on the tarp top at x ±0.18 (y 0.740..0.776, z ±0.375, ends 10 mm inside the panel edge), bottom face on the top panel at y 0.74; the front flap is centred (x ±0.25, y 0.07..0.27) and the hem band runs full width (x ±0.50, y 0.27..0.33, z -0.400..-0.365 centred -0.3825), both 5 mm proud of the front drape; flap and hem touch at y 0.27 with no y overlap.

## Atlas (fix pass 3)

- One 1024 px sRGB atlas, 15 rectangular face-band tiles (width TILE_PX, height round(width x UV_BAND), 2 px pad; tile area 223,616 px; max y 323; no filler): Crate_Body 256 x 200, Tarp_Top 256 x 204, Tarp_Front 256 x 102, Tarp_Back 192 x 77, Tarp_Ridge 192 x 60, Tarp_Side_L / Tarp_Side_R 224 x 112, Tarp_Flap_F 160 x 64, Tarp_Hem_F 160 x 10, 4 battens 96 x 11, Rope_Cross_A / Rope_Cross_B 128 x 6.
- Clean flat paint: Crate_Body 3 crisp plank bands, 2 clean plank seams, 6 square nail heads, one blank panel; battens 3 bands, 2 end lines, 2 nail dots; Tarp_Top 3 hard bands, 3 crisp fold lines on the sag rings, one crisp seam box; Tarp_Ridge 3 bands, 1 crisp top crest line, 2 crisp end pinch lines; Tarp_Front / Tarp_Back / Tarp_Side_L / Tarp_Side_R 3 bands, 4 crisp fold lines matched to fold rings, one crisp hem line with 7 stitch ticks; Tarp_Flap_F 3 bands, crisp hem/edge stitches, 2 rivets; Tarp_Hem_F 3 bands, edge stitch lines with 8 ticks, 2 rivets; ropes 3 bands plus 4 crisp twisted-strand lines. No hatching, wear, scrub marks, mud blobs or fibre dashes; no lettering.
- Luma: lift on the real PIL convert("L") value (floor 45.5; Rec.709 floor 45.0; 344 pixels lifted), asserted PIL >= 44.5 and Rec.709 >= 44 on the saved PNG. Saved PNG: PIL convert("L") min 47, max 198, 0 pixels under 44.5; Rec.601 min 46.64; Rec.709 min 45.53.
- Box UV v is divided by layout.UV_BAND so each rectangular tile is the exact face band.

## Done when

- [ ] Bounds: x -0.50..0.50, y 0.00..0.86, z -0.40..0.40 m
- [ ] Collision box matches Bounds: x -0.50..0.50, y 0.00..0.86, z -0.40..0.40 m
- [ ] Budget: paint tris 988 / cap 4000; ink tris 988; total 1976 / cap 8000; draws 2 / max 2; materials 2 / max 2; atlas 1024 px; GLB < 1024 KB
- [x] Current pass gates: paint tris 988 <= 6,000; total tris 1,976 <= 20,000; draws 2 <= 3; GLB 160,712 B < 1.5 MB
- [ ] Hull manifest: 15 hull, 0 detail parts (see Ink)

## fix pass 3 (judge FAIL)

- All 15 tiles repainted clean: no hatching, wear, scratches, mud blobs, round nail blobs or fibre dashes. Hard bands and crisp edges; Crate_Body 3 plank bands, clean seams, square nails, one blank panel; battens 3 bands, 2 end lines, 2 nail dots; Tarp_Top 3 bands, 3 crisp fold lines on the sag rings, one crisp seam box; Tarp_Ridge 3 bands, 1 top crest line, 2 end pinch lines; four drapes 3 bands, 4 crisp fold lines matched to fold rings, one crisp hem line with 7 stitch ticks; flap clean bands, crisp hem/edge stitches, 2 rivets; hem 3 bands plus edge stitches, 2 rivets; ropes 3 bands plus 4 crisp twisted-strand lines.
- `_filler` deleted; atlas repacked into 15 rectangular face-band tiles with 2 px pad (tile area 223,616 px, max y 323); build `assign_uv.put()` normalises UV v by `UV_BAND`.
- Luma: real PIL convert("L") lift floor 45.5 (Rec.709 floor 45.0), asserted PIL >= 44.5 and Rec.709 >= 44 on the saved PNG. Saved PNG: PIL min 47, max 198, 0 pixels under 44.5; Rec.601 min 46.64; Rec.709 min 45.53 (was PIL min 41 with 1,625 pixels under 44; old lift_luma(IMG, 41) / assert 36).
- Geometry: ropes raised to y 0.740..0.776 (bottom sits on Tarp_Top top y 0.74); flap moved to y 0.07..0.27 so flap and hem touch at y 0.27 with no y overlap; hem centred at z -0.3825 with thickness 0.035 (z -0.400..-0.365), bounds stay x -0.50..0.50, y 0.00..0.86, z -0.40..0.40.
- Spec: header wiring now base `web/model_pack.js:107`; ink material text corrected (roughness 1.0, metallic 0, specular 0, backface cull ON, no COLOR_0; Col on paint only); global gate caps 6,000 paint / 20,000 total / 3 draws / 1.5 MB recorded while the checker Budget line keeps class caps 4,000 / 8,000 / 2 / 1024 KB; Atlas section added.
- Counts unchanged: 15 parts (15 hull, 0 detail), 988 paint + 988 ink = 1,976 tris, 2 draws, 2 materials; ink 0.008 m nominal / 0.0119 m max, 4 grounded, 0 clamped, 550 inner dropped.
- GLB 160,712 B, SHA-256 `35151cc3d8545d335cfd5c8aae6af0e90e73e21100a77a0d469edfe93c60ca78`; precheck_layout.py PRECHECK_OK; built live in the open Blender window on Air12_Lite (MCP).

<!-- fixpass3-prop-tarped-crate -->
