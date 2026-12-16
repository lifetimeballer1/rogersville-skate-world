# prop-steel-drum

- **Ref:** `night_raid_sheet.webp` 10 — Props set dressing (steel drums / barrels; also 01/04/07). **Id:** `prop-steel-drum` — **new prop id, not in `web/model_pack.js` yet**. **File:** `models/prop-steel-drum/prop-steel-drum.glb`.
- **One line:** Upright 200 L steel drum, blue-grey with ribbed hoops, dented lid and rust streaks.
- **Class:** prop
- **Ink thickness:** 0.008 m
- **Size (W × D × H):** 0.58 × 0.58 × 0.90 m
- **Bounds (x, y, z):** x -0.29..0.29, y 0.00..0.90, z -0.29..0.29 m
- **Collision box:** x -0.29..0.29, y 0.00..0.90, z -0.29..0.29 m

## Size, grid, origin

- W × D × H: 0.58 × 0.58 × 0.90 m (header = part-table bounds = collision box = Done-when bounds).
- No grid footprint (yard/road prop).
- Origin: ground centre, front -Z (label side faces -Z; +Y up; Blender front +Y). Root node `PropSteelDrum_Root`.
- Upright 200 L drum: body Ø0.56 m × 0.80 m, rims/hoops Ø0.58 m (max radius 0.29 m), lid top at 0.90 m; label plate blank.

## Parts (painted meshes `PropSteelDrum_Paint`, one atlas `mat_prop-steel-drum`, 1024 px; hull rule in Ink)

### PropSteelDrum_Paint

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| Drum_Body | drum shell, 24-sided | 0.56 × 0.8 × 0.56 | 0, 0.42, 0 | #3A4448 with #A6512A rust paint | 200 | hull |
| Rim_Bottom | rolled rim, 24-sided | 0.58 × 0.04 × 0.58 | 0, 0.02, 0 | #56606A | 96 | hull |
| Hoop_Lower | rib hoop, 24-sided | 0.58 × 0.03 × 0.58 | 0, 0.25, 0 | #6B6F6A | 72 | hull |
| Hoop_Mid | rib hoop, 24-sided | 0.58 × 0.04 × 0.58 | 0, 0.42, 0 | #6B6F6A | 96 | hull |
| Hoop_Upper | rib hoop, 24-sided | 0.58 × 0.03 × 0.58 | 0, 0.59, 0 | #6B6F6A | 72 | hull |
| Rim_Top | rolled rim, 24-sided | 0.58 × 0.04 × 0.58 | 0, 0.84, 0 | #56606A | 96 | hull |
| Lid | lid disc, 24-sided | 0.52 × 0.04 × 0.52 | 0, 0.88, 0 | #56606A | 112 | hull |
| Bung_Cap | bung cap, 8-sided | 0.06 × 0.03 × 0.06 | 0.14, 0.885, 0.1 | #2E2E2C | 44 | hull |
| Label_Plate | label plate, blank | 0.2 × 0.26 × 0.03 | 0, 0.56, -0.27 | #8A9B8B blank label | 64 | hull |
| Lid_Handle_A | lid handle | 0.14 × 0.03 × 0.04 | -0.12, 0.885, 0.18 | #56606A | 52 | hull |
| Lid_Handle_B | lid handle | 0.14 × 0.03 × 0.04 | 0.12, 0.885, -0.18 | #56606A | 52 | hull |

## Ink (all hulled parts, class thickness 0.008 m)

- **Ink mesh:** `PropSteelDrum_ink`
- Solidify 0.008 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Class ink thickness from `models/STYLE_BLENDER.md` (prop = 0.008 m).
- **Hull manifest:** 11 hull, 0 detail parts (11 rows). Hull: Drum_Body, Rim_Bottom, Hoop_Lower, Hoop_Mid, Hoop_Upper, Rim_Top, Lid, Bung_Cap, Label_Plate, Lid_Handle_A, Lid_Handle_B. Detail: none.
- Hull rule: every `hull` row has min dimension ≥ 0.020 m (2 × 0.008 m ink + 0.004 m painted core). `detail` rows are only sub-threshold small parts (max dimension ≤ 0.20 m) left as painted detail on their carrier.
- Ink material `ink`: base #2A1C14, roughness 0.95, metallic 0, specular 0.10, emission 0, alpha 1. Vertex colour `Col` (Byte Color, Face Corner): light (1.00, 1.00, 1.00) for d ≥ 0.20, mid (0.80, 0.75, 0.68) for -0.25 ≤ d < 0.20, dark (0.56, 0.46, 0.38) for d < -0.25, d = dot(face normal, normalize(0.4, 0.5, 0.75)).
- Painted material `mat_prop-steel-drum`: one 1024 px sRGB atlas, roughness 0.95, metallic 0, specular 0.10, no other maps.

## Collision and use

- Collision box: x -0.29..0.29, y 0.00..0.90, z -0.29..0.29 m — matches Bounds and part-table AABB.
- Collision: one box matching the visible mesh: 0.58 × 0.58 × 0.90 m centred on the origin; solid obstacle/cover.
- Player use: yard/road dressing; solid. No leaking liquid or fire (dents, rust and label are paint/plate only).

## Sheet traps

- Section 10 gives no dimensions: Ø 0.58 × 0.90 m (standard 200 L drum) is this spec's value.
- Blank label/stencil areas stay blank paint — no readable text, no fuel branding.
- Palette from section 08: wet asphalt #3A4448 (drum blue-grey), rust #B15E3A/#A6512A, weathered wood #8C7A64, ink night #1E2A32.
- Do not model a leaking liquid or fire; rust and dents are paint only.
- Every rim and hoop is Ø0.58 m (not 0.60/0.59) so the drum stays inside x/z ±0.29 and the 0.58 m collision box; the lid is 0.04 m thick (hulled) and sits on the top rim, not inside it.
- Every rim and hoop is Ø0.58 m (not 0.60/0.59) so the drum stays inside x/z ±0.29 and the 0.58 m collision box; the lid is 0.04 m thick (hulled) and sits on the top rim, not inside it.
- Every rim and hoop is Ø0.58 m (not 0.60/0.59) so the drum stays inside x/z ±0.29 and the 0.58 m collision box; the lid is 0.04 m thick (hulled) and sits on the top rim, not inside it.
- Every rim and hoop is Ø0.58 m (not 0.60/0.59) so the drum stays inside x/z ±0.29 and the 0.58 m collision box; the lid is 0.04 m thick (hulled) and sits on the top rim, not inside it.
- Every rim and hoop is Ø0.58 m (not 0.60/0.59) so the drum stays inside x/z ±0.29 and the 0.58 m collision box; the lid is 0.04 m thick (hulled) and sits on the top rim, not inside it.
- Every rim and hoop is Ø0.58 m (not 0.60/0.59) so the drum stays inside x/z ±0.29 and the 0.58 m collision box; the lid is 0.04 m thick (hulled) and sits on the top rim, not inside it.

## Done when

- [ ] Bounds: x -0.29..0.29, y 0.00..0.90, z -0.29..0.29 m
- [ ] Collision box matches Bounds: x -0.29..0.29, y 0.00..0.90, z -0.29..0.29 m
- [ ] Budget: paint tris 956 / cap 4000; ink tris 956; total 1912 / cap 8000; draws 2 / max 2; materials 2 / max 2; atlas 1024 px; GLB < 1024 KB
- [ ] Hull manifest: 11 hull, 0 detail parts (see Ink)
