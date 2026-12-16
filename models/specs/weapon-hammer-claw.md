# weapon-hammer-claw

- **Ref:** `weapons_sheet.webp` 03 Hammer — Claw. **Id:** `weapon-hammer-claw` — **new id, not in `web/model_pack.js` yet**. **File:** `models/weapon-hammer-claw/weapon-hammer-claw.glb`.
- **One line:** 33 cm worn claw hammer: wooden handle with tape wrap, rusted steel head with chipped claw.
- **Class:** item
- **Ink thickness:** 0.004 m
- **Size (W × D × H):** 0.15 × 0.33 × 0.05 m
- **Bounds (x, y, z):** x -0.075..0.075, y 0.00..0.05, z -0.165..0.165 m
- **Collision box:** x -0.075..0.075, y 0.00..0.05, z -0.165..0.165 m

## Size, grid, origin

- W × D × H: 0.15 × 0.33 × 0.05 m (header = part-table bounds = collision box = Done-when bounds).
- No grid footprint (handheld pickup).
- Origin: ground centre, front -Z. **Rest pose: lying flat on its side, length along Z, head at -Z (claw to -X, striking face to +X), handle to +Z.** Root node `WeaponHammerClaw_Root`. Grip point: (0, 0.025, 0.09) on the handle.
- Head is 0.15 m wide (x ±0.075) and 0.05 m tall; handle Ø0.034 m; total length 0.33 m (z ±0.165).

## Parts (painted meshes `WeaponHammerClaw_Paint`, one atlas `mat_weapon-hammer-claw`, 1024 px; hull rule in Ink)

### WeaponHammerClaw_Paint

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| Handle | handle, 8-sided | 0.034 × 0.034 × 0.27 | 0, 0.025, 0.03 | #8B6E4E | 64 | hull |
| Handle_Tape | tape wrap, 8-sided | 0.04 × 0.04 × 0.12 | 0, 0.025, 0.09 | #6B4630 | 48 | hull |
| Handle_Knob | handle end knob | 0.042 × 0.042 × 0.03 | 0, 0.025, 0.15 | #8B6E4E | 40 | hull |
| Head_Body | hammer head, bevelled | 0.1 × 0.05 × 0.06 | 0, 0.025, -0.135 | #56606A + #A6512A rust paint | 60 | hull |
| Head_Face | striking face | 0.04 × 0.05 × 0.05 | 0.055, 0.025, -0.135 | #6B6F6A | 48 | hull |
| Head_Claw | claw, bevelled | 0.05 × 0.04 × 0.05 | -0.05, 0.025, -0.135 | #56606A | 48 | hull |

## Ink (all hulled parts, class thickness 0.004 m)

- **Ink mesh:** `WeaponHammerClaw_ink`
- Solidify 0.004 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Class ink thickness from `models/STYLE_BLENDER.md` (item = 0.004 m).
- **Hull manifest:** 6 hull, 0 detail parts (6 rows). Hull: Handle, Handle_Tape, Handle_Knob, Head_Body, Head_Face, Head_Claw. Detail: none.
- Hull rule: every `hull` row has min dimension ≥ 0.012 m (2 × 0.004 m ink + 0.004 m painted core). `detail` rows are only sub-threshold small parts (max dimension ≤ 0.20 m) left as painted detail on their carrier.
- Ink material `ink`: base #2A1C14, roughness 0.95, metallic 0, specular 0.10, emission 0, alpha 1. Vertex colour `Col` (Byte Color, Face Corner): light (1.00, 1.00, 1.00) for d ≥ 0.20, mid (0.80, 0.75, 0.68) for -0.25 ≤ d < 0.20, dark (0.56, 0.46, 0.38) for d < -0.25, d = dot(face normal, normalize(0.4, 0.5, 0.75)).
- Painted material `mat_weapon-hammer-claw`: one 1024 px sRGB atlas, roughness 0.95, metallic 0, specular 0.10, no other maps.

## Collision and use

- Collision box: x -0.075..0.075, y 0.00..0.05, z -0.165..0.165 m — matches Bounds and part-table AABB.
- Collision: one box matching the visible mesh: 0.15 × 0.33 × 0.05 m centred on the origin. No invisible larger box.
- Player use: melee pickup; held at the grip point in `hand.R`.

## Sheet traps

- "Origin at grip / center mass" — not used; origin is ground centre, front -Z.
- "Wear via trim + roughness map" — no roughness maps; rust and tape wear are atlas paint.
- Labels ("MELEE / TOOL", "FRONT", "TOP", "L 33cm") and the paper backing are sheet chrome, not mesh.
- Sheet "Scale 1:1 at 100%" and ruler are sheet chrome; game metres only.
- Head overlaps the handle end (no floating head); head, face and claw are all hulled (each ≥ 0.012 m in every dimension) so the whole silhouette gets an ink outline.
- Head overlaps the handle end (no floating head); head, face and claw are all hulled (each ≥ 0.012 m in every dimension) so the whole silhouette gets an ink outline.
- Head overlaps the handle end (no floating head); head, face and claw are all hulled (each ≥ 0.012 m in every dimension) so the whole silhouette gets an ink outline.
- Head overlaps the handle end (no floating head); head, face and claw are all hulled (each ≥ 0.012 m in every dimension) so the whole silhouette gets an ink outline.
- Head overlaps the handle end (no floating head); head, face and claw are all hulled (each ≥ 0.012 m in every dimension) so the whole silhouette gets an ink outline.
- Head overlaps the handle end (no floating head); head, face and claw are all hulled (each ≥ 0.012 m in every dimension) so the whole silhouette gets an ink outline.

## Done when

- [ ] Bounds: x -0.075..0.075, y 0.00..0.05, z -0.165..0.165 m
- [ ] Collision box matches Bounds: x -0.075..0.075, y 0.00..0.05, z -0.165..0.165 m
- [ ] Budget: paint tris 308 / cap 1500; ink tris 308; total 616 / cap 3000; draws 2 / max 2; materials 2 / max 2; atlas 1024 px; GLB < 400 KB
- [ ] Hull manifest: 6 hull, 0 detail parts (see Ink)
