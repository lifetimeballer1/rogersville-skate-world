# weapon-bat

- **Ref:** `night_raid_sheet.webp` 05 Player defending (baseball bat) and 06 Raider A — Bat. **Id:** `weapon-bat` — **new id, not in `web/model_pack.js` yet**. **File:** `models/weapon-bat/weapon-bat.glb`.
- **One line:** 78 cm wooden baseball bat with worn tape grip, scuffs and a dark red paint smudge.
- **Class:** item
- **Ink thickness:** 0.004 m
- **Size (W × D × H):** 0.07 × 0.78 × 0.07 m
- **Bounds (x, y, z):** x -0.035..0.035, y 0.00..0.07, z -0.39..0.39 m
- **Collision box:** x -0.035..0.035, y 0.00..0.07, z -0.39..0.39 m

## Size, grid, origin

- W × D × H: 0.07 × 0.78 × 0.07 m (header = part-table bounds = collision box = Done-when bounds).
- No grid footprint (handheld pickup); the same file is reused by raider A (held at the grip point, barrel forward).
- Origin: ground centre, front -Z. **Rest pose: lying flat, length along Z, barrel end at -Z, knob at +Z.** Root node `WeaponBat_Root`. Grip point: (0, 0.035, 0.22) on the taped handle.
- Barrel Ø0.070 m, taper Ø0.044 m, handle Ø0.030 m, knob Ø0.044 m; total length 0.78 m (z ±0.39).

## Parts (painted meshes `WeaponBat_Paint`, one atlas `mat_weapon-bat`, 1024 px; hull rule in Ink)

### WeaponBat_Paint

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| Barrel | barrel, 12-sided | 0.07 × 0.07 × 0.36 | 0, 0.035, -0.21 | #B98854 | 88 | hull |
| Taper | taper, 12-sided | 0.044 × 0.044 × 0.14 | 0, 0.035, 0.01 | #907060 | 60 | hull |
| Handle | handle, 8-sided | 0.03 × 0.03 × 0.3 | 0, 0.035, 0.22 | #907060 | 60 | hull |
| Grip_Tape | tape grip, 8-sided | 0.034 × 0.034 × 0.12 | 0, 0.035, 0.23 | #2E2E2C with #6B6F6A worn edge paint | 48 | hull |
| Tape_Wrap_B | tape end wrap | 0.036 × 0.036 × 0.03 | 0, 0.035, 0.31 | #2E2E2C | 28 | hull |
| Knob | knob, 8-sided | 0.044 × 0.044 × 0.024 | 0, 0.035, 0.378 | #8B6E4E | 44 | hull |

## Ink (all hulled parts, class thickness 0.004 m)

- **Ink mesh:** `WeaponBat_ink`
- Solidify 0.004 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Class ink thickness from `models/STYLE_BLENDER.md` (item = 0.004 m).
- **Hull manifest:** 6 hull, 0 detail parts (6 rows). Hull: Barrel, Taper, Handle, Grip_Tape, Tape_Wrap_B, Knob. Detail: none.
- Hull rule: every `hull` row has min dimension ≥ 0.012 m (2 × 0.004 m ink + 0.004 m painted core). `detail` rows are only sub-threshold small parts (max dimension ≤ 0.20 m) left as painted detail on their carrier.
- Ink material `ink`: base #2A1C14, roughness 0.95, metallic 0, specular 0.10, emission 0, alpha 1. Vertex colour `Col` (Byte Color, Face Corner): light (1.00, 1.00, 1.00) for d ≥ 0.20, mid (0.80, 0.75, 0.68) for -0.25 ≤ d < 0.20, dark (0.56, 0.46, 0.38) for d < -0.25, d = dot(face normal, normalize(0.4, 0.5, 0.75)).
- Painted material `mat_weapon-bat`: one 1024 px sRGB atlas, roughness 0.95, metallic 0, specular 0.10, no other maps.

## Collision and use

- Collision box: x -0.035..0.035, y 0.00..0.07, z -0.39..0.39 m — matches Bounds and part-table AABB.
- Collision: one box matching the visible mesh: 0.07 × 0.78 × 0.07 m centred on the origin. No invisible larger box.
- Player use: melee pickup (also the night raider A weapon); held at the grip point in `hand.R`.

## Sheet traps

- The night raid sheet is an environment/mood sheet, not a weapon sheet: it gives no bat dimensions. This spec sets 0.78 m so weapon tri/tex budgets and the rest pose stay consistent with the weapons sheet; do not scale from the picture.
- Origin is ground centre, front -Z (not the weapons sheet's "origin at grip").
- Sheet 05 height note "height ~1.75m" is the player, not the bat.
- No logos, brand names or lettering on the barrel; wear and smudge are atlas paint.
- Barrel end is at z -0.39 and knob at z +0.39 (0.78 m total, not the old 0.731 m); handle Ø0.030 m keeps a 22 mm painted core inside the 0.004 m ink.
- Barrel end is at z -0.39 and knob at z +0.39 (0.78 m total, not the old 0.731 m); handle Ø0.030 m keeps a 22 mm painted core inside the 0.004 m ink.
- Barrel end is at z -0.39 and knob at z +0.39 (0.78 m total, not the old 0.731 m); handle Ø0.030 m keeps a 22 mm painted core inside the 0.004 m ink.
- Barrel end is at z -0.39 and knob at z +0.39 (0.78 m total, not the old 0.731 m); handle Ø0.030 m keeps a 22 mm painted core inside the 0.004 m ink.
- Barrel end is at z -0.39 and knob at z +0.39 (0.78 m total, not the old 0.731 m); handle Ø0.030 m keeps a 22 mm painted core inside the 0.004 m ink.
- Barrel end is at z -0.39 and knob at z +0.39 (0.78 m total, not the old 0.731 m); handle Ø0.030 m keeps a 22 mm painted core inside the 0.004 m ink.

## Done when

- [ ] Bounds: x -0.035..0.035, y 0.00..0.07, z -0.39..0.39 m
- [ ] Collision box matches Bounds: x -0.035..0.035, y 0.00..0.07, z -0.39..0.39 m
- [ ] Budget: paint tris 328 / cap 1500; ink tris 328; total 656 / cap 3000; draws 2 / max 2; materials 2 / max 2; atlas 1024 px; GLB < 400 KB
- [ ] Hull manifest: 6 hull, 0 detail parts (see Ink)
