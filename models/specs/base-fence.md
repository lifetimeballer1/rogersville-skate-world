# base-fence

- **Ref:** `base_pieces_sheet.webp` 01 Fence. **Id:** `base-fence` (game type `fence`, `MODEL_IDS.base.fence`). **File:** `models/base-fence/base-fence.glb` (replaces the old GLB).
- **One line:** 2 m scrap-and-wire fence panel: two weathered posts, three rails, corrugated patch, chain-link wires.

## Size, grid, origin

- W × D × H: 2.00 × 0.30 × 1.10 m. Visible mesh must stay inside the 2.00 × 0.30 m footprint (existing GLB is 2.00 × 0.204 × 1.106).
- 2 m grid: `data/game/base_pieces.json` footprint is `w: 2, d: 0.3`. That rect is the collision footprint; it covers one tile edge on the 2 m grid (1 × 1 tile, snapped to 0.5 m quarter-cells). The sheet's "1 m grid" and "3m segment" do not apply.
- Origin: ground centre, front -Z (+Y up; Blender front +Y). Root node `BaseFence_Root`.

## Parts (painted mesh `BaseFence_Paint`, atlas `mat_base-fence`)

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris |
|---|---|---|---|---|---|
| Post_L | box | 0.14 × 1.10 × 0.14 | -0.93, 0.55, 0 | #6A5040 | 24 |
| Post_R | box | 0.14 × 1.10 × 0.14 | 0.93, 0.55, 0 | #6A5040 | 24 |
| Rail_Top | box | 1.88 × 0.13 × 0.05 | 0, 0.93, 0 | #907060 | 12 |
| Rail_Mid | box | 1.88 × 0.12 × 0.05 | 0, 0.63, 0 | #6A5040 | 12 |
| Rail_Bottom | box | 1.88 × 0.13 × 0.05 | 0, 0.34, 0 | #907060 | 12 |
| Corrugated | box | 1.20 × 0.66 × 0.03 | 0.27, 0.64, 0.06 | #7E8890 + rust #A6512A paint | 36 |
| Wire_Row_1 | box | 0.78 × 0.02 × 0.02 | -0.52, 0.78, 0.04 | #8B939C | 12 |
| Wire_Row_2 | box | 0.78 × 0.02 × 0.02 | -0.52, 0.56, 0.04 | #8B939C | 12 |
| Wire_Row_3 | box | 0.78 × 0.02 × 0.02 | -0.52, 0.34, 0.04 | #8B939C | 12 |
| Wire_Post_A | box | 0.02 × 0.56 × 0.02 | -0.82, 0.56, 0.04 | #8B939C | 12 |
| Wire_Post_B | box | 0.02 × 0.56 × 0.02 | -0.22, 0.56, 0.04 | #8B939C | 12 |
| Moss_Foot | box | 0.28 × 0.06 × 0.16 | -0.93, 0.03, 0 | #5A7830 | 12 |
| Hazard_Stripe | paint only | — | on Post_L front, y 0.55–0.75 | #E8A43A / #D6C3A3 | 0 |

**Budget:** atlas ≤ 1024 px (1 atlas). Paint tris ≤ 320 (ceiling 6,000). Ink tris ≤ paint. Total ≤ 640 (ceiling 20,000; `audit_model.py` `item` cap 3,000). Draws: 2 (paint + ink; ceiling 3). GLB < 1.5 MB (aim < 400 KB for `audit_model.py`).

## Ink (all parts)

- One shell `BaseFence_ink`: duplicate of the painted mesh, Solidify 0.012 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. One material `ink`: base #2A1C14, roughness 0.95, metallic 0, specular 0.10, emission 0, alpha 1.
- Vertex colour `Col` (Byte Color, Face Corner): light (1.00, 1.00, 1.00) for d ≥ 0.20; mid (0.80, 0.75, 0.68) for -0.25 ≤ d < 0.20; dark (0.56, 0.46, 0.38) for d < -0.25; d = dot(face normal, normalize(0.4, 0.5, 0.75)).
- Painted material `mat_base-fence`: one 1024 px sRGB atlas, roughness 0.95, metallic 0, specular 0.10, no other maps.
- Hand rule: every part over 0.20 m longest side is in the hull; only parts ≤ 0.20 m may stay paint only. Coverage: every painted vertex within 0.085 m of the ink shell. These numbers override `STYLE_BLENDER.md`'s per-class thickness table.

## Collision and use

- Game collision rect: `w 2.0 × d 0.3 m`, centred on the piece origin, axis-aligned; game builds it from `data/game/base_pieces.json` (`web/base.js` footprint), not from the mesh. Mesh stays inside it (no invisible larger footprint). Blocks the player and Hollow/raider movement; `solid: true`.
- Player use: place on a 2 m tile edge to close a yard line. Opening a fence is not supported; remove or upgrade the piece.

## Sheet traps

- "3m segment, snaps to grid" contradicts the game: fence is 2.0 m wide (`base_pieces.json w=2`).
- "All pieces snap to 1m grid" is wrong: game grid is 2.0 m (`BASE_GRID_M`), footprints come from `base_pieces.json`.
- Header/footer concept text ("GRID ICONS", "DEFENSE / WALL", "Tier language", "DO NOT USE FINAL TEXTURES") is sheet chrome, never mesh text.
- Hazard stripe, rust streaks, moss patches, wire ties are paint, not geometry.

## Done when

- [ ] `BaseFence_Paint` bounds inside x ±1.00, z ±0.15, y 0.00–1.10; root `BaseFence_Root` at origin.
- [ ] Parts table built; paint tris ≤ 320; ink tris ≤ paint; 2 draws; atlas ≤ 1024; one `mat_base-fence` + `ink`.
- [ ] Ink shell `BaseFence_ink` one mesh, 0.012 m, flipped normals, rim off, material settings checked; coverage ≤ 0.085 m; every part > 0.20 m hulled.
- [ ] GLB plain, embedded texture, no Draco/meshopt, < 1.5 MB; `models/_lib/audit_model.py` passes.
- [ ] Front (hazard post side) faces -Z; no readable text; game loads it as `new:base-fence` with no warning.
