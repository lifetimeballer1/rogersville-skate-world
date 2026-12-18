# prop-steel-drum

- **Ref:** `night_raid_sheet.webp` 10 — Props set dressing (steel drums / barrels; also 01/04/07). **Id:** `prop-steel-drum` — wired in base `web/model_pack.js` (`nightProps.steel_drum: 'prop-steel-drum'`), not placed by game code yet. **File:** `models/prop-steel-drum/prop-steel-drum.glb`.
- **One line:** Upright 200 L steel drum, blue-grey with ribbed hoops, lid with paint-only dents, crisp rust paint patches and a blank sage label plate.
- **Class:** prop
- **Ink thickness:** 0.008 m
- **Size (W × D × H):** 0.58 × 0.58 × 0.93 m
- **Bounds (x, y, z):** x -0.29..0.29, y 0.00..0.93, z -0.29..0.29 m
- **Collision box:** x -0.29..0.29, y 0.00..0.93, z -0.29..0.29 m

## Size, grid, origin

- W × D × H: 0.58 × 0.58 × 0.93 m (header = part-table bounds = collision box = Done-when bounds).
- No grid footprint (yard/road prop).
- Origin: ground centre, front -Z (label side faces -Z; +Y up; Blender front +Y). Root node `PropSteelDrum_Root`.
- Upright 200 L drum: body Ø0.56 m × 0.80 m, rims/hoops Ø0.58 m (max radius 0.29 m), lid top at 0.90 m; bung cap and lid handles on the lid at y 0.90..0.93; label plate blank between Hoop_Upper and Rim_Top (y 0.61..0.82).

## Parts (painted meshes `PropSteelDrum_Paint`, one atlas `mat_prop-steel-drum`, 1024 px; hull rule in Ink)

### PropSteelDrum_Paint

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| Drum_Body | drum shell, 24-sided | 0.56 × 0.8 × 0.56 | 0, 0.42, 0 | #3A4448 with #A6512A rust paint | 188 | hull |
| Rim_Bottom | rolled rim, 24-sided | 0.58 × 0.04 × 0.58 | 0, 0.02, 0 | #56606A | 92 | hull |
| Hoop_Lower | rib hoop, 24-sided | 0.58 × 0.03 × 0.58 | 0, 0.25, 0 | #6B6F6A | 92 | hull |
| Hoop_Mid | rib hoop, 24-sided | 0.58 × 0.04 × 0.58 | 0, 0.42, 0 | #6B6F6A | 92 | hull |
| Hoop_Upper | rib hoop, 24-sided | 0.58 × 0.03 × 0.58 | 0, 0.59, 0 | #6B6F6A | 92 | hull |
| Rim_Top | rolled rim, 24-sided | 0.58 × 0.04 × 0.58 | 0, 0.84, 0 | #56606A | 92 | hull |
| Lid | lid disc, 24-sided | 0.52 × 0.04 × 0.52 | 0, 0.88, 0 | #56606A | 96 | hull |
| Bung_Cap | bung cap, 8-sided | 0.06 × 0.03 × 0.06 | 0.14, 0.915, 0.1 | #2E2E2C | 44 | hull |
| Label_Plate | label plate, blank | 0.2 × 0.21 × 0.02 | 0, 0.715, -0.278 | #8A9B8B blank label | 64 | hull |
| Lid_Handle_A | lid handle | 0.14 × 0.03 × 0.04 | -0.1, 0.915, 0.16 | #56606A | 52 | hull |
| Lid_Handle_B | lid handle | 0.14 × 0.03 × 0.04 | 0.1, 0.915, -0.16 | #56606A | 52 | hull |

## Ink (all hulled parts, class thickness 0.008 m)

- **Ink mesh:** `PropSteelDrum_ink`
- Solidify 0.008 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Class ink thickness from `models/STYLE_BLENDER.md` (prop = 0.008 m).
- **Hull manifest:** 11 hull, 0 detail parts (11 rows). Hull: Drum_Body, Rim_Bottom, Hoop_Lower, Hoop_Mid, Hoop_Upper, Rim_Top, Lid, Bung_Cap, Label_Plate, Lid_Handle_A, Lid_Handle_B. Detail: none.
- Hull rule: every `hull` row has min dimension ≥ 0.020 m (2 × 0.008 m ink + 0.004 m painted core). `detail` rows are only sub-threshold small parts (max dimension ≤ 0.20 m) left as painted detail on their carrier.
- Ink material `ink`: base #2A1C14, roughness 1.0, metallic 0, specular 0, emission 0, alpha 1, backface culling ON, no `COLOR_0`; the ink mesh has no `Col` attribute.
- Painted material `mat_prop-steel-drum`: one 1024 px sRGB atlas, roughness 0.95, metallic 0, specular 0.10, no other maps. Vertex colour `Col` (Byte Color, Face Corner) is on the painted mesh only: light (1.00, 1.00, 1.00) for d ≥ 0.20, mid (0.80, 0.75, 0.68) for -0.25 ≤ d < 0.20, dark (0.56, 0.46, 0.38) for d < -0.25, d = dot(face normal, normalize(0.4, 0.5, 0.75)).

## Collision and use

- Collision box: x -0.29..0.29, y 0.00..0.93, z -0.29..0.29 m — matches Bounds and part-table AABB.
- Collision: one box matching the visible mesh: 0.58 × 0.58 × 0.93 m centred on the origin; solid obstacle/cover.
- Player use: yard/road dressing; solid. No leaking liquid or fire (dents, rust and label are paint/plate only).

## Sheet traps

- Section 10 gives no dimensions: Ø 0.58 × 0.90 m (standard 200 L drum) is this spec's value.
- Blank label/stencil areas stay blank paint — no readable text, no fuel branding.
- Palette from section 08: wet asphalt #3A4448 (drum blue-grey), rust #B15E3A/#A6512A, weathered wood #8C7A64, ink night #1E2A32.
- Do not model a leaking liquid or fire; rust and dents are paint only.
- Every rim and hoop is Ø0.58 m (not 0.60/0.59) so the drum stays inside x/z ±0.29 and the 0.58 m collision box; the lid is 0.04 m thick (hulled) and sits on the top rim, not inside it.

## Atlas (fix pass 2)

- One 1024 px sRGB atlas, 11 rectangular face-band tiles (width TILE_PX, height round(width x UV_BAND), 2 px pad; tile area 344,448 px; max y 516; no filler): Drum_Body 384 x 384, Lid 256 x 256, Label_Plate 192 x 183, Rim_Bottom / Rim_Top / Hoop_Lower / Hoop_Mid / Hoop_Upper 128 x 128, Bung_Cap 96 x 96, Lid_Handle_A / Lid_Handle_B 96 x 27.
- Clean flat paint, 4-10 colours per tile: Drum_Body 3 hard value bands, 2 clean shade strips, 2 crisp rust patches; Lid 3 bands, 1 crisp rim line, 2 crisp dark seat circles; Label_Plate 3 bands, crisp frame, blank bars, 4 rivet dots; rims/hoops 3 clean bands plus crisp rolled-lip lines; Bung_Cap 3 bands plus 1 crisp ring; handles 3 bands, strap edges, 2 rivets. No hatching, wear, scratches, dent rings, rust streaks or blobs; no lettering.
- Luma floor 45.5 on the real PIL convert("L") value, asserted >= 44.5 and >= 44 in paint_atlas.py. Saved PNG: PIL convert("L") min 46, max 209, 0 pixels under 44.5; Rec.601 min 45.52; Rec.709 min 45.65.
- Box UV v is divided by layout.UV_BAND so each rectangular tile is the exact face band; cylinder UV (body/rims/hoops) stays full square.

## Done when

- [ ] Bounds: x -0.29..0.29, y 0.00..0.93, z -0.29..0.29 m
- [ ] Collision box matches Bounds: x -0.29..0.29, y 0.00..0.93, z -0.29..0.29 m
- [ ] Budget: paint tris 956 / cap 4000; ink tris 956; total 1912 / cap 8000; draws 2 / max 2; materials 2 / max 2; atlas 1024 px; GLB < 1024 KB
- [x] Current pass gates: paint tris 956 <= 6,000; total tris 1,912 <= 20,000; draws 2 <= 3; GLB 139,768 B < 1.5 MB
- [ ] Hull manifest: 11 hull, 0 detail parts (see Ink)

## fix pass 2 (judge FAIL)

- All 11 tiles repainted clean: no hatching, wear, scratches, dent rings, rust streak strips or blobs; hard value bands and crisp edges. Drum_Body has 3 hard bands, 2 clean shade strips and at most 2 crisp rust patches; Lid has 3 bands, 1 crisp rim line and 2 crisp dark seat circles; Label_Plate has 3 bands, crisp frame, blank bars and 4 rivet dots; rims/hoops have 3 clean bands plus crisp rolled-lip lines; Bung_Cap has 3 bands and 1 crisp ring; handles have clean bands, strap edges and rivets.
- `_filler` deleted; atlas repacked into 11 rectangular face-band tiles with 2 px pad (tile area 344,448 px, max y 516); build `assign_uv.put()` normalises box UV v by `UV_BAND`.
- Luma: floor 45.5 on the real PIL convert("L") value (was lift_luma 40 / assert 36; old min 40 with 76,905 pixels under 44), asserted >= 44.5 and >= 44 in paint_atlas.py on the saved PNG. Saved PNG: PIL min 46, max 209, 0 pixels under 44.5; Rec.601 min 45.52; Rec.709 min 45.65.
- Spec: ink material text corrected (roughness 1.0, metallic 0, specular 0, backface cull ON, no COLOR_0; Col 3-step on painted mesh only); global gate caps 6,000 paint / 20,000 total / 3 draws / 1.5 MB recorded (the Budget line keeps the class checker caps 4,000 / 8,000 / 2 / 1024 KB); "dented lid" wording now says paint-only dents; Atlas and fix pass notes added.
- Counts unchanged: 11 parts (11 hull, 0 detail), 956 paint + 956 ink = 1,912 tris, 2 draws, 2 materials, bounds x -0.29..0.29, y 0.00..0.93, z -0.29..0.29; ink 0.008 m nominal / 0.0114 m max.
- GLB 139,768 B, SHA-256 `997f948174b8da85c460b6248c958175f3edcf495e7fc612b7a84bc9f517644e`; precheck_layout.py PRECHECK_OK; built live in the open Blender window on Air12_Lite (MCP).

<!-- fixpass2-prop-steel-drum -->
