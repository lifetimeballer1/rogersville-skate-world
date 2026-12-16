# prop-tarped-crate

- **Ref:** `night_raid_sheet.webp` 10 — Props set dressing (tarped crate; also 01/02). **Id:** `prop-tarped-crate` — **new prop id, not in `web/model_pack.js` yet**. **File:** `models/prop-tarped-crate/prop-tarped-crate.glb`.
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
- 1.00 × 0.80 × 0.86 m: crate body 0.92 × 0.64 × 0.72 m, tarp drapes to y 0.28 on the sides, ridge peaks at 0.86 m; ropes lie on top of the tarp (y 0.772..0.808) outside the ridge fold, not buried.

## Parts (painted meshes `PropTarpedCrate_Paint`, one atlas `mat_prop-tarped-crate`, 1024 px; hull rule in Ink)

### PropTarpedCrate_Paint

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| Crate_Body | crate body, chamfered | 0.92 × 0.64 × 0.72 | 0, 0.32, 0 | #8C7A64 | 84 | hull |
| Crate_Batten_FL | corner batten | 0.07 × 0.64 × 0.07 | -0.425, 0.32, -0.325 | #6B4630 | 48 | hull |
| Crate_Batten_FR | corner batten | 0.07 × 0.64 × 0.07 | 0.425, 0.32, -0.325 | #6B4630 | 48 | hull |
| Crate_Batten_RL | corner batten | 0.07 × 0.64 × 0.07 | -0.425, 0.32, 0.325 | #6B4630 | 48 | hull |
| Crate_Batten_RR | corner batten | 0.07 × 0.64 × 0.07 | 0.425, 0.32, 0.325 | #6B4630 | 48 | hull |
| Tarp_Top | tarp top panel, sagging | 1 × 0.1 × 0.8 | 0, 0.73, 0 | #6E7048 | 96 | hull |
| Tarp_Ridge | tarp ridge fold | 0.24 × 0.1 × 0.8 | 0, 0.81, 0 | #5A5E3C | 72 | hull |
| Tarp_Front | tarp front drape | 1 × 0.44 × 0.036 | 0, 0.5, -0.382 | #6E7048 | 80 | hull |
| Tarp_Back | tarp back drape | 1 × 0.44 × 0.036 | 0, 0.5, 0.382 | #6E7048 | 80 | hull |
| Tarp_Side_L | tarp side drape | 0.036 × 0.44 × 0.8 | -0.482, 0.5, 0 | #5A5E3C | 80 | hull |
| Tarp_Side_R | tarp side drape | 0.036 × 0.44 × 0.8 | 0.482, 0.5, 0 | #5A5E3C | 80 | hull |
| Tarp_Flap_F | tarp hanging flap | 0.5 × 0.2 × 0.036 | 0.2, 0.25, -0.382 | #6E7048 | 56 | hull |
| Tarp_Hem_F | tarp hem band | 0.8 × 0.06 × 0.036 | 0, 0.3, -0.382 | #5A5E3C | 56 | hull |
| Rope_Cross_A | tie rope, 8-sided | 0.036 × 0.036 × 0.8 | -0.18, 0.79, 0 | #B59E78 | 56 | hull |
| Rope_Cross_B | tie rope, 8-sided | 0.036 × 0.036 × 0.8 | 0.18, 0.79, 0 | #B59E78 | 56 | hull |

## Ink (all hulled parts, class thickness 0.008 m)

- **Ink mesh:** `PropTarpedCrate_ink`
- Solidify 0.008 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Class ink thickness from `models/STYLE_BLENDER.md` (prop = 0.008 m).
- **Hull manifest:** 15 hull, 0 detail parts (15 rows). Hull: Crate_Body, Crate_Batten_FL, Crate_Batten_FR, Crate_Batten_RL, Crate_Batten_RR, Tarp_Top, Tarp_Ridge, Tarp_Front, Tarp_Back, Tarp_Side_L, Tarp_Side_R, Tarp_Flap_F, Tarp_Hem_F, Rope_Cross_A, Rope_Cross_B. Detail: none.
- Hull rule: every `hull` row has min dimension ≥ 0.020 m (2 × 0.008 m ink + 0.004 m painted core). `detail` rows are only sub-threshold small parts (max dimension ≤ 0.20 m) left as painted detail on their carrier.
- Ink material `ink`: base #2A1C14, roughness 0.95, metallic 0, specular 0.10, emission 0, alpha 1. Vertex colour `Col` (Byte Color, Face Corner): light (1.00, 1.00, 1.00) for d ≥ 0.20, mid (0.80, 0.75, 0.68) for -0.25 ≤ d < 0.20, dark (0.56, 0.46, 0.38) for d < -0.25, d = dot(face normal, normalize(0.4, 0.5, 0.75)).
- Painted material `mat_prop-tarped-crate`: one 1024 px sRGB atlas, roughness 0.95, metallic 0, specular 0.10, no other maps.

## Collision and use

- Collision box: x -0.50..0.50, y 0.00..0.86, z -0.40..0.40 m — matches Bounds and part-table AABB.
- Collision: one box matching the visible mesh: 1.00 × 0.80 × 0.86 m centred on the origin; solid obstacle/cover.
- Player use: yard/road dressing; solid. Folds and dirt are paint only.

## Sheet traps

- Section 10 gives no dimensions: 1.00 × 0.80 × 0.86 m is this spec's value.
- The tarp is opaque painted geometry; no cloth simulation, no transparency, no wind animation.
- Palette from section 08: tarp uses sage/olive family (#6E7048 / #5A5E3C), rope #B59E78, crate weathered wood #8C7A64. Keep low saturation.
- No readable text on the tarp or crate.
- Tie ropes sit on top of the tarp top panel at x ±0.18 (outside the 0.24 m wide ridge fold) so they are visible; crate corners/battens show through at the base; no rope or batten is hidden inside another part's bounding box.
- Tie ropes sit on top of the tarp top panel at x ±0.18 (outside the 0.24 m wide ridge fold) so they are visible; crate corners/battens show through at the base; no rope or batten is hidden inside another part's bounding box.
- Tie ropes sit on top of the tarp top panel at x ±0.18 (outside the 0.24 m wide ridge fold) so they are visible; crate corners/battens show through at the base; no rope or batten is hidden inside another part's bounding box.
- Tie ropes sit on top of the tarp top panel at x ±0.18 (outside the 0.24 m wide ridge fold) so they are visible; crate corners/battens show through at the base; no rope or batten is hidden inside another part's bounding box.
- Tie ropes sit on top of the tarp top panel at x ±0.18 (outside the 0.24 m wide ridge fold) so they are visible; crate corners/battens show through at the base; no rope or batten is hidden inside another part's bounding box.
- Tie ropes sit on top of the tarp top panel at x ±0.18 (outside the 0.24 m wide ridge fold) so they are visible; crate corners/battens show through at the base; no rope or batten is hidden inside another part's bounding box.

## Done when

- [ ] Bounds: x -0.50..0.50, y 0.00..0.86, z -0.40..0.40 m
- [ ] Collision box matches Bounds: x -0.50..0.50, y 0.00..0.86, z -0.40..0.40 m
- [ ] Budget: paint tris 988 / cap 4000; ink tris 988; total 1976 / cap 8000; draws 2 / max 2; materials 2 / max 2; atlas 1024 px; GLB < 1024 KB
- [ ] Hull manifest: 15 hull, 0 detail parts (see Ink)
