# base-barricade

- **Ref:** `base_pieces_sheet.webp` 11 Barricade — Tiers. **Id:** `base-barricade` — **new piece, not wired yet**: no `barricade` entry in `data/game/base_pieces.json` or `MODEL_IDS.base`; the tier names Makeshift / Mended / Proper match `web/mend_building.js` (`MEND_PIECES.barricade`, edge piece on one 2 m tile edge) and `web/base_house_site.js` (`BARRICADE_TIER_NAMES`). **Files (one per tier, same geometry/nodes, material colours only):** `models/base-barricade/base-barricade.glb` (tier 1 Makeshift), `base-barricade-t2.glb` (tier 2 Mended), `base-barricade-t3.glb` (tier 3 Proper). Variant naming matches the house kit and `scripts/update_models_manifest.py` (`-t2`, `-t3`).
- **One line:** 2 m barricade panel in three material tiers: Makeshift scrap boards, Mended patchwork + straps, Proper squared timber + steel sheet.
- **Class:** base
- **Ink thickness:** 0.008 m
- **Size (W × D × H):** 2.00 × 0.40 × 1.20 m
- **Bounds (x, y, z):** x -1.00..1.00, y 0.00..1.20, z -0.20..0.20 m
- **Collision box:** x -1.00..1.00, y 0.00..1.20, z -0.20..0.20 m

## Size, grid, origin

- W × D × H: 2.00 × 0.40 × 1.20 m (header = part-table bounds = collision box = Done-when bounds).
- 2 m grid: one tile edge × 0.4 m deep (1 × 1 tile, 0.5 m quarter-cell snap). Sheet "1 m grid" does not apply.
- Origin: ground centre, front -Z (+Y up; Blender front +Y). Root node `BaseBarricade_Root`.
- Three tier files share this geometry, node names and tri count; only atlas colours change (t1 Makeshift / t2 Mended / t3 Proper).

## Parts (painted meshes `BaseBarricade_Paint`, one atlas `mat_base-barricade`, 1024 px; hull rule in Ink)

### BaseBarricade_Paint

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| Post_L | box, chamfered | 0.14 × 1.15 × 0.14 | -0.86, 0.575, 0 | #6A5040 / #6A5040 / #6A5040 | 56 | hull |
| Post_R | box, chamfered | 0.14 × 1.15 × 0.14 | 0.86, 0.575, 0 | #6A5040 / #6A5040 / #6A5040 | 56 | hull |
| Post_Cap_L | box, cap | 0.18 × 0.05 × 0.18 | -0.86, 1.175, 0 | #6A5040 / #6A5040 / #8B939C | 20 | hull |
| Post_Cap_R | box, cap | 0.18 × 0.05 × 0.18 | 0.86, 1.175, 0 | #6A5040 / #6A5040 / #8B939C | 20 | hull |
| Foot_L | box | 0.24 × 0.1 × 0.4 | -0.88, 0.05, 0 | #43332A / #43332A / #43332A | 36 | hull |
| Foot_R | box | 0.24 × 0.1 × 0.4 | 0.88, 0.05, 0 | #43332A / #43332A / #43332A | 36 | hull |
| Leaf_Board_A | plank, chamfered ends | 0.52 × 0.82 × 0.05 | -0.52, 0.62, 0.03 | #B98854 / #907060 / #907060 | 60 | hull |
| Leaf_Board_B | plank, chamfered ends | 0.52 × 0.82 × 0.05 | 0, 0.62, 0.03 | #6A5040 / #B98854 / #907060 | 60 | hull |
| Leaf_Board_C | plank, chamfered ends | 0.52 × 0.82 × 0.05 | 0.52, 0.62, 0.03 | #B98854 / #907060 / #907060 | 60 | hull |
| Leaf_Rail_Top | box | 1.7 × 0.12 × 0.05 | 0, 0.98, 0.085 | #6A5040 / #6A5040 / #7E8890 | 28 | hull |
| Leaf_Rail_Bottom | box | 1.7 × 0.12 × 0.05 | 0, 0.3, 0.085 | #6A5040 / #6A5040 / #7E8890 | 28 | hull |
| Leaf_TinPatch | corrugated sheet | 0.62 × 0.52 × 0.03 | 0.3, 0.62, 0.07 | #A6512A / #7E8890 / #6F7A84 | 48 | hull |
| Leaf_Brace | box | 1.5 × 0.1 × 0.05 | 0, 0.62, 0.115 | #6A5040 / #6A5040 / #6A5040 | 28 | hull |
| Leaf_Strap_L | strap | 0.08 × 0.86 × 0.04 | -0.36, 0.62, 0.15 | #6A5040 / #56606A / #56606A | 28 | hull |
| Leaf_Strap_R | strap | 0.08 × 0.86 × 0.04 | 0.36, 0.62, 0.15 | #6A5040 / #56606A / #56606A | 28 | hull |
| Bolt_1 | bolt head | 0.06 × 0.06 × 0.06 | -0.36, 0.98, 0.135 | #6A5040 / #8B939C / #8B939C | 16 | hull |
| Bolt_2 | bolt head | 0.06 × 0.06 × 0.06 | 0.36, 0.98, 0.135 | #6A5040 / #8B939C / #8B939C | 16 | hull |
| Bolt_3 | bolt head | 0.06 × 0.06 × 0.06 | -0.36, 0.26, 0.135 | #6A5040 / #8B939C / #8B939C | 16 | hull |
| Bolt_4 | bolt head | 0.06 × 0.06 × 0.06 | 0.36, 0.26, 0.135 | #6A5040 / #8B939C / #8B939C | 16 | hull |
| Rope_Lash | rope wrap | 0.18 × 0.08 × 0.18 | 0, 0.98, 0 | #6B4630 / #6B4630 / #8B939C | 76 | hull |

## Ink (all hulled parts, class thickness 0.008 m)

- **Ink mesh:** `BaseBarricade_ink`
- Solidify 0.008 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Class ink thickness from `models/STYLE_BLENDER.md` (base = 0.008 m).
- **Hull manifest:** 20 hull, 0 detail parts (20 rows). Hull: Post_L, Post_R, Post_Cap_L, Post_Cap_R, Foot_L, Foot_R, Leaf_Board_A, Leaf_Board_B, Leaf_Board_C, Leaf_Rail_Top, Leaf_Rail_Bottom, Leaf_TinPatch, Leaf_Brace, Leaf_Strap_L, Leaf_Strap_R, Bolt_1, Bolt_2, Bolt_3, Bolt_4, Rope_Lash. Detail: none.
- Hull rule: every `hull` row has min dimension ≥ 0.020 m (2 × 0.008 m ink + 0.004 m painted core). `detail` rows are only sub-threshold small parts (max dimension ≤ 0.20 m) left as painted detail on their carrier.
- Ink material `ink`: base #2A1C14, roughness 0.95, metallic 0, specular 0.10, emission 0, alpha 1. Vertex colour `Col` (Byte Color, Face Corner): light (1.00, 1.00, 1.00) for d ≥ 0.20, mid (0.80, 0.75, 0.68) for -0.25 ≤ d < 0.20, dark (0.56, 0.46, 0.38) for d < -0.25, d = dot(face normal, normalize(0.4, 0.5, 0.75)).
- Painted material `mat_base-barricade`: one 1024 px sRGB atlas, roughness 0.95, metallic 0, specular 0.10, no other maps.

## Collision and use

- Collision box: x -1.00..1.00, y 0.00..1.20, z -0.20..0.20 m — matches Bounds and part-table AABB.
- Game collision rect: `w 2.0 × d 0.4 m`, centred on the piece origin, axis-aligned; built from `data/game/base_pieces.json` (`barricade`), not from the mesh. Mesh stays inside it.
- Player use: place on a 2 m tile edge to block a yard line; solid. Upgrades swap the tier file (same nodes).

## Sheet traps

- **Not wired:** `barricade` is not yet a `base_pieces.json` piece or a `MODEL_IDS.base` entry; `web/mend_building.js` is not wired into the live game. Build the files now; code lane adds the slot.
- "Upgrade in place. Same footprint, material language changes." — enforce identical geometry, node names and tri count across t1/t2/t3; only atlas colours differ, like `base-floor`/`base-wall` tiers in `models/README.md`.
- "Damage states: add cracks / lean, not new mesh." — cracks and lean are paint only; no extra damage meshes.
- "All pieces snap to 1m grid" — game grid is 2.0 m; edge piece on one 2 m tile edge.
- Concept labels ("DEFENSE / WALL", "TIER 1 — MAKESHIFT", "FRONT", "SIDE", "TOP") are sheet chrome, not mesh text.
- Each table colour cell lists t1 / t2 / t3 in order; all three tiers use the same atlas UVs and tri count.
- Each table colour cell lists t1 / t2 / t3 in order; all three tiers use the same atlas UVs and tri count.
- Each table colour cell lists t1 / t2 / t3 in order; all three tiers use the same atlas UVs and tri count.
- Each table colour cell lists t1 / t2 / t3 in order; all three tiers use the same atlas UVs and tri count.
- Each table colour cell lists t1 / t2 / t3 in order; all three tiers use the same atlas UVs and tri count.
- Each table colour cell lists t1 / t2 / t3 in order; all three tiers use the same atlas UVs and tri count.
- Each table colour cell lists t1 / t2 / t3 in order; all three tiers use the same atlas UVs and tri count.
- Each table colour cell lists t1 / t2 / t3 in order; all three tiers use the same atlas UVs and tri count.

## Done when

- [ ] Bounds: x -1.00..1.00, y 0.00..1.20, z -0.20..0.20 m
- [ ] Collision box matches Bounds: x -1.00..1.00, y 0.00..1.20, z -0.20..0.20 m
- [ ] Budget: paint tris 732 / cap 1500; ink tris 732; total 1464 / cap 3000; draws 2 / max 2; materials 2 / max 2; atlas 1024 px; GLB < 400 KB
- [ ] Hull manifest: 20 hull, 0 detail parts (see Ink)
