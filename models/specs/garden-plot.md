# garden-plot

- **Ref:** `refs/roger-garden-plot-ref-sheet.webp` (Garden Plot prop sheet v1.2, Drive Refs; asset GDN_PLOT_01, 240 × 120 cm bed, 45 cm bed, 95 cm stake, watering can; poly target 2.5k tris full plot). **Id:** `garden-plot` — new prop id, not in `web/model_pack.js` or `data/game/base_pieces.json`; distinct from the buildable 2 × 2 m `base-garden-plot` base piece. **File:** `models/garden-plot/garden-plot.glb`.
- **One line:** Mature Garden Plot prop: 240 × 120 cm weathered timber raised bed at 45 cm with chamfered corner posts and metal brackets, tilled soil rows, four 95 cm stakes, two staked tomato plants, leafy greens row and low herb row, plus a sage metal watering can on the ground beside the bed.
- **Class:** prop
- **Ink thickness:** 0.008 m
- **Size (W × D × H):** 2.9 × 1.2 × 0.95 m
- **Bounds (x, y, z):** x -1.45..1.45, y 0..0.95, z -0.6..0.6 m
- **Collision box:** x -1.45..1.45, y 0..0.95, z -0.6..0.6 m

## Size, grid, origin

- W × D × H: 2.9 × 1.2 × 0.95 m (header = part-table bounds = collision box = Done-when bounds).
- Sheet dimensions: raised bed 240 × 120 cm, bed board 45 cm high, stakes 95 cm, watering can about 35 cm tall. Header 2.9 × 1.2 × 0.95 m includes the watering can beside the +X end of the bed; bed alone is x -1.45..0.95, z ±0.6.
- No build grid footprint: this is a prop, not a base piece (do not snap or squeeze to the 2 × 2 m base grid). Collision is one box matching bounds, or per-part bed + can game-side.
- Origin: ground centre of the full prop footprint, front -Z (+Y up; Blender front +Y). Root node `Garden_Plot_Root`. Front long board faces -Z; watering can stands on the ground at +X.
- **Mesh nodes (2 draws):** `GardenPlot_Paint`, `GardenPlot_ink`. No game code reads garden-plot nodes yet; keep these names.
- Game placement / wiring: prop id only; not in `MODEL_IDS` or `base_pieces.json`. It is not the buildable `base-garden-plot` piece (2 × 2 m, food garden in the base).

## Parts (painted mesh `GardenPlot_Paint`, one atlas `mat_garden-plot`, 1024 px; hull rule in Ink)

### GardenPlot_Paint

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| Frame_Front | raised-bed front board | 2.4 × 0.42 × 0.1 | -0.25, 0.21, -0.55 | #6A5040 + #43332A grain + #907060 worn | 68 | hull |
| Frame_Back | raised-bed back board | 2.4 × 0.42 × 0.1 | -0.25, 0.21, 0.55 | #6A5040 + #43332A grain + #907060 worn | 68 | hull |
| Frame_L | raised-bed left board | 0.1 × 0.42 × 1 | -1.4, 0.21, 0 | #6A5040 + #43332A grain + #907060 worn | 68 | hull |
| Frame_R | raised-bed right board | 0.1 × 0.42 × 1 | 0.9, 0.21, 0 | #6A5040 + #43332A grain + #907060 worn | 68 | hull |
| Corner_FL | chamfered corner post | 0.12 × 0.46 × 0.12 | -1.39, 0.23, -0.54 | #43332A + #56606A bracket paint | 44 | hull |
| Corner_FR | chamfered corner post | 0.12 × 0.46 × 0.12 | 0.89, 0.23, -0.54 | #43332A + #56606A bracket paint | 44 | hull |
| Corner_BL | chamfered corner post | 0.12 × 0.46 × 0.12 | -1.39, 0.23, 0.54 | #43332A + #56606A bracket paint | 44 | hull |
| Corner_BR | chamfered corner post | 0.12 × 0.46 × 0.12 | 0.89, 0.23, 0.54 | #43332A + #56606A bracket paint | 44 | hull |
| Soil | tilled soil bed, 10 mm below the board tops | 2.2 × 0.1 × 1 | -0.25, 0.35, 0 | #5C4A3A + #43332A furrows + #6A5040 | 120 | hull |
| Stake_FL | plant stake, through the front tomato mass | 0.06 × 0.95 × 0.06 | -0.75, 0.475, -0.3 | #B98854 + #907060 | 36 | hull |
| Stake_FR | plant stake, through the front tomato mass | 0.06 × 0.95 × 0.06 | 0.1, 0.475, -0.3 | #B98854 + #907060 | 36 | hull |
| Stake_BL | plant stake, through the rear tomato mass | 0.06 × 0.95 × 0.06 | -0.75, 0.475, 0 | #B98854 + #907060 | 36 | hull |
| Stake_BR | plant stake, through the rear tomato mass | 0.06 × 0.95 × 0.06 | 0.1, 0.475, 0 | #B98854 + #907060 | 36 | hull |
| Tomato_Plant_1 | staked tomato foliage mass with fruit paint | 0.5 × 0.47 × 0.4 | -0.75, 0.635, -0.15 | #5A7830 + #7C9648 + #A6512A tomatoes + #384820 | 132 | hull |
| Tomato_Plant_2 | staked tomato foliage mass with fruit paint | 0.5 × 0.47 × 0.4 | 0.1, 0.635, -0.15 | #5A7830 + #7C9648 + #A6512A tomatoes + #384820 | 132 | hull |
| Greens_Row | leafy greens row mass | 1.8 × 0.2 × 0.35 | -0.25, 0.5, 0.25 | #5A7830 + #7C9648 + #8C8F63 | 140 | hull |
| Herbs_Row | low herb row mass | 0.8 × 0.18 × 0.3 | -0.25, 0.49, -0.3 | #6E7048 + #8C8F63 + #384820 | 108 | hull |
| Watering_Can_Body | sage metal watering can body, 10-sided | 0.3 × 0.35 × 0.3 | 1.3, 0.175, 0 | #6E7048 + #4E5434 + #A6512A rust bloom | 116 | hull |
| Watering_Can_Spout | watering can spout, reaches the right bed board | 0.26 × 0.1 × 0.1 | 1.08, 0.3, 0 | #6E7048 + #4E5434 | 44 | hull |
| Watering_Can_Handle | watering can top handle bar | 0.24 × 0.036 × 0.06 | 1.3, 0.387, 0 | #6E7048 + #4E5434 | 36 | hull |
| Watering_Can_Handle_Post_A | watering can handle post | 0.06 × 0.025 × 0.06 | 1.22, 0.3625, 0 | #6E7048 + #4E5434 | 20 | hull |
| Watering_Can_Handle_Post_B | watering can handle post | 0.06 × 0.025 × 0.06 | 1.38, 0.3625, 0 | #6E7048 + #4E5434 | 20 | hull |

## Ink (all hulled parts, class thickness 0.008 m)

- **Ink mesh:** `GardenPlot_ink`
- Solidify 0.008 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Class ink thickness from `models/STYLE_BLENDER.md` (prop = 0.008 m).
- **Hull manifest:** 22 hull, 0 detail parts (22 rows). Hull: Frame_Front, Frame_Back, Frame_L, Frame_R, Corner_FL, Corner_FR, Corner_BL, Corner_BR, Soil, Stake_FL, Stake_FR, Stake_BL, Stake_BR, Tomato_Plant_1, Tomato_Plant_2, Greens_Row, Herbs_Row, Watering_Can_Body, Watering_Can_Spout, Watering_Can_Handle, Watering_Can_Handle_Post_A, Watering_Can_Handle_Post_B. Detail: none.
- Hull rule: every `hull` row has min dimension ≥ 0.020 m (2 × 0.008 m ink + 0.004 m painted core). `detail` rows are only sub-threshold small parts (max dimension ≤ 0.20 m) left as painted detail on their carrier.
- Ink material `ink`: base #2A1C14, roughness 0.95, metallic 0, specular 0.10, emission 0, alpha 1. Vertex colour `Col` (Byte Color, Face Corner): light (1.00, 1.00, 1.00) for d ≥ 0.20, mid (0.80, 0.75, 0.68) for -0.25 ≤ d < 0.20, dark (0.56, 0.46, 0.38) for d < -0.25, d = dot(face normal, normalize(0.4, 0.5, 0.75)).
- Painted material `mat_garden-plot`: one 1024 px sRGB hand-painted atlas (2–3 flat value steps, hard brush edges, ink hatching on the dark step), roughness 0.95, metallic 0, specular 0.10, no other maps. Ink coverage max 0.008 m (limit 0.085 m).

## Collision and use

- Collision box: x -1.45..1.45, y 0..0.95, z -0.6..0.6 m — matches Bounds and part-table AABB.
- Collision box matches the visible mesh footprint; if used as set dressing, one box for the bed (2.4 × 1.2 × 0.45 m) and one for the watering can is enough game-side.
- Player use: mature planted garden prop for yards and camps; front board faces -Z, tomato/soil rows read from above, watering can on the +X side.

## Sheet traps

- Sheet is a kit/modular set (raised bed, small fence section, watering can, rain barrel, compost bin, tilled soil): this spec is the full planted plot only (bed + plants + stakes + watering can). No fence, rain barrel, compost bin or loose soil swatch geometry.
- Sheet 'growth stages — 4 stages' and 'modular pieces snap to 20 cm grid' do not apply: this is the mature stage (stage 3) as one static prop; no growth-stage variants, no 20 cm snap.
- Sheet poly target 2.5k tris (full plot): this spec uses 1,428 paint + 1,428 ink = 2,856 total, close to the sheet target and inside the prop gate (paint cap 4,000, total cap 8,000).
- Prop class ink is 0.008 m: every hulled part is at least 0.020 m thick (stake 0.06 m, handle 0.08 m, boards 0.10 m, spout 0.10 m, can body 0.3 m, soil 0.12 m).
- No readable labels, seed-packet text or logos; soil rows, furrows, tomato fruit, leaf texture and rust are paint only. No lettering on the watering can.
- Everything sits on ground y 0: bed boards and corner posts touch y 0, stakes run y 0..0.95 through the soil, plants sit on soil top y 0.42 (not buried, not floating), watering can body sits on y 0 and its spout touches the bed end board; handle overlaps the can body.

## Done when

- [ ] Bounds: x -1.45..1.45, y 0..0.95, z -0.6..0.6 m
- [ ] Collision box matches Bounds: x -1.45..1.45, y 0..0.95, z -0.6..0.6 m
- [ ] Budget: paint tris 1460 / cap 4000; ink tris 1460; total 2920 / cap 8000; draws 2 / max 2; materials 2 / max 2; atlas 1024 px; GLB < 1024 KB
- [ ] Hull manifest: 22 hull, 0 detail parts (see Ink)
