# prop-floodlight

- **Ref:** `night_raid_sheet.webp` 03 — Fence + Gate / Floodlight (and 01 Hero view, 09 lighting mood). **Id:** `prop-floodlight` — **new prop id, not in `web/model_pack.js` yet**. **File:** `models/prop-floodlight/prop-floodlight.glb`.
- **One line:** 4 m steel mast on a small base with twin warm floodlight heads, aimed down-forward over the yard gate.

## Size, grid, origin

- W × D × H: 0.60 × 0.60 × 4.00 m. Base plate 0.50 × 0.50 m, lamp head 0.50 × 0.12 × 0.30 m at y 3.85 m.
- No build-grid footprint (scene prop; it sits next to the gate, inside one 2 m tile when placed on the yard grid: 1 × 1 tile).
- Origin: ground centre of the base, front -Z (lamps face -Z and tilt 30° down; +Y up; Blender front +Y). Root node `PropFloodlight_Root`.

## Parts (painted mesh `PropFloodlight_Paint`, atlas `mat_prop-floodlight`)

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris |
|---|---|---|---|---|---|
| Base_Plate | box | 0.50 × 0.06 × 0.50 | 0, 0.03, 0 | #3A4448 | 12 |
| Base_Bolts | box ×4 | 0.04 × 0.04 × 0.04 | ±0.20, 0.08, ±0.20 | #56606A | 48 |
| Mast_Lower | cylinder Ø 0.075 × 2.00 | 0.075 × 2.00 × 0.075 | 0, 1.06, 0 | #56606A | 16 |
| Mast_Upper | cylinder Ø 0.055 × 1.95 | 0.055 × 1.95 × 0.055 | 0, 2.95, 0 | #6B6F6A | 16 |
| Mast_Collar | cylinder Ø 0.09 × 0.10 | 0.09 × 0.10 × 0.09 | 0, 2.02, 0 | #3A4448 | 12 |
| Yoke_Bar | box | 0.50 × 0.05 × 0.05 | 0, 3.86, 0 | #3A4448 | 12 |
| Yoke_Neck | box | 0.06 × 0.10 × 0.06 | 0, 3.80, 0 | #3A4448 | 12 |
| Lamp_Case_L/R | box ×2 | 0.22 × 0.12 × 0.14 | ±0.14, 3.88, -0.10, rot X -30° | #8C7A64 (rusty housing) | 24 |
| Lamp_Lens_L/R | box ×2 | 0.19 × 0.09 × 0.02 | ±0.14, 3.92, -0.165, rot X -30° | #F5D9A0 paint only | 24 |
| Lamp_Visor_L/R | box ×2 | 0.24 × 0.02 × 0.10 | ±0.14, 3.95, -0.19, rot X -30° | #3A4448 | 24 |
| Cable | box | 0.02 × 0.02 × 1.90 | 0.04, 1.40, 0.045 | #2E2E2C | 12 |
| Conduit_Box | box | 0.14 × 0.22 × 0.08 | 0.07, 0.60, 0.04 | #56606A | 12 |
| Rust_Streaks | paint only | — | mast/base | #A6512A | 0 |

**Budget:** atlas ≤ 1024 px (512 px fine). Paint tris ≤ 230 (ceiling 6,000). Ink tris ≤ paint. Total ≤ 460 (ceiling 20,000; `audit_model.py` `prop` cap 8,000). Draws: 2 (paint + ink; ceiling 3). GLB < 1.5 MB (aim < 1 MB `prop` cap).

## Ink (all parts)

- One shell `PropFloodlight_ink`: duplicate of painted mesh, Solidify 0.012 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Material `ink`: #2A1C14, roughness 0.95, metallic 0, specular 0.10, emission 0, alpha 1.
- Vertex colour `Col` (Byte Color, Face Corner): light (1.00, 1.00, 1.00) d ≥ 0.20; mid (0.80, 0.75, 0.68) -0.25 ≤ d < 0.20; dark (0.56, 0.46, 0.38) d < -0.25; d = dot(face normal, normalize(0.4, 0.5, 0.75)).
- Painted material `mat_prop-floodlight`: one sRGB atlas, roughness 0.95, metallic 0, specular 0.10, no other maps.
- Hand rule: mast, cable, yoke exceed 0.20 m and are hulled; only small parts (bolts, lenses, visors, conduit box) stay paint only. Coverage ≤ 0.085 m. Overrides `STYLE_BLENDER.md` thickness table.

## Collision and use

- Collision: **one box that matches the visible mesh: 0.50 × 0.50 m footprint × 4.00 m tall** at the base (the only part a character can touch is the base; the mast is thin so no wider invisible box). Game may substitute a 0.12 m radius cylinder for the mast if it adds one — not larger than the base.
- Player use: yard light at the base gate. **Light itself is a game spotlight (warm 3000 K pool, hard shadow, `#F5D9A0`); the lamp lenses are painted and must not be emissive.** It is also a landmark that marks the yard gate for raiders.

## Sheet traps

- "FLOODLIGHT — WARM 3000K POOL, HARD SHADOW" is a lighting description, not mesh emission or baked light geometry. No cone/beam mesh, no lens glow.
- The sheet's floodlight leans off a chain-link fence post; this is a **standalone mast**, because the chain-link fence/gate in section 03 is a separate, not-yet-specced model (see `QUEUE.md`).
- Palette hexes in section 08: cream house #E8DFC8, ink night #1E2A32, sage fog #8A9B8B, rust #B15E3A, weathered wood #8C7A64, wet asphalt #3A4448, floodlight warm #F5D9A0. The lamp lens uses #F5D9A0 as paint only.
- "SCALE 1:1" on the sheet is chrome; the sheet gives no floodlight height — 4.00 m is the spec value.
- Section labels ("03 — FENCE + GATE FLOODLIGHT", arrows, notes) are sheet chrome, not mesh text.

## Done when

- [ ] Bounds x ±0.30, z ±0.30, y 0.00–4.00; lamps face -Z and tilt down; root `PropFloodlight_Root`.
- [ ] Paint tris ≤ 230; ink ≤ paint; 2 draws; atlas ≤ 1024; one paint material + `ink`; GLB plain < 1.5 MB; `audit_model.py` `prop` passes.
- [ ] `PropFloodlight_ink` 0.012 m, flipped, rim off, material checks pass; mast/yoke hulled; coverage ≤ 0.085 m.
- [ ] No emissive material, no beam/cone mesh, no readable text.
