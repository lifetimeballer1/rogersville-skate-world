# garden-plot

- **Ref:** `refs/roger-garden-plot-ref-sheet.webp` (Garden Plot prop sheet v1.2, Drive Refs; asset GDN_PLOT_01, 240 × 120 cm bed, 45 cm bed, 95 cm stake, watering can at the front-left corner, three planting columns tomato / greens / herbs; poly target 2.5k tris full plot). **Id:** `garden-plot` — new prop id, not in `web/model_pack.js` or `data/game/base_pieces.json`; distinct from the buildable 2 × 2 m `base-garden-plot` base piece. **File:** `models/garden-plot/garden-plot.glb`.
- **One line:** Mature Garden Plot prop: 240 × 120 cm weathered timber raised bed at 45 cm with chamfered corner posts and metal brackets, tilled soil rows, four 95 cm stakes, two staked tomato plants in the left column, a leafy greens column in the middle and a low herb column on the right, plus a sage metal watering can with rose head, top handle and side handle on the ground at the front-left corner.
- **Class:** prop
- **Ink thickness:** 0.008 m
- **Size (W × D × H):** 2.9 × 1.2 × 0.95 m
- **Bounds (x, y, z):** x -1.45..1.45, y 0..0.95, z -0.6..0.6 m
- **Collision box:** x -1.45..1.45, y 0..0.95, z -0.6..0.6 m

## Size, grid, origin

- W × D × H: 2.9 × 1.2 × 0.95 m (header = part-table bounds = collision box = Done-when bounds).
- Sheet dimensions: raised bed 240 × 120 cm, bed board 45 cm high, stakes 95 cm, watering can about 35 cm tall. Header 2.9 × 1.2 × 0.95 m includes the watering can at the front-left corner; the bed alone is x -0.95..1.45, z ±0.6 (shifted +0.50 in x from the old +X-can layout so the can fits inside the same overall footprint).
- No build grid footprint: this is a prop, not a base piece (do not snap or squeeze to the 2 × 2 m base grid). Collision is one box matching bounds, or per-part bed + can game-side.
- Origin: ground centre of the full prop footprint, front -Z (+Y up; Blender front +Y). Root node `Garden_Plot_Root`. Front long board faces -Z; watering can stands on the ground at the front-left corner (x -1.45..-1.15, z -0.50..-0.20).
- **Mesh nodes (2 draws):** `GardenPlot_Paint`, `GardenPlot_ink`. No game code reads garden-plot nodes yet; keep these names.
- Game placement / wiring: prop id only; not in `MODEL_IDS` or `base_pieces.json`. It is not the buildable `base-garden-plot` piece (2 × 2 m, food garden in the base).

## Parts (painted mesh `GardenPlot_Paint`, one atlas `mat_garden-plot`, 1024 px; hull rule in Ink)

### GardenPlot_Paint

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| Frame_Front | raised-bed front board | 2.4 × 0.42 × 0.1 | 0.25, 0.21, -0.55 | #6A5040 + #43332A joints + #907060 light | 68 | hull |
| Frame_Back | raised-bed back board | 2.4 × 0.42 × 0.1 | 0.25, 0.21, 0.55 | #6A5040 + #43332A joints + #907060 light | 68 | hull |
| Frame_L | raised-bed left board | 0.1 × 0.42 × 1 | -0.9, 0.21, 0 | #6A5040 + #43332A joints + #907060 light | 68 | hull |
| Frame_R | raised-bed right board | 0.1 × 0.42 × 1 | 1.4, 0.21, 0 | #6A5040 + #43332A joints + #907060 light | 68 | hull |
| Corner_FL | chamfered corner post | 0.12 × 0.46 × 0.12 | -0.89, 0.23, -0.54 | #43332A + #56606A bracket paint | 44 | hull |
| Corner_FR | chamfered corner post | 0.12 × 0.46 × 0.12 | 1.39, 0.23, -0.54 | #43332A + #56606A bracket paint | 44 | hull |
| Corner_BL | chamfered corner post | 0.12 × 0.46 × 0.12 | -0.89, 0.23, 0.54 | #43332A + #56606A bracket paint | 44 | hull |
| Corner_BR | chamfered corner post | 0.12 × 0.46 × 0.12 | 1.39, 0.23, 0.54 | #43332A + #56606A bracket paint | 44 | hull |
| Soil | tilled soil bed, 20 mm below the board tops | 2.2 × 0.1 × 1 | 0.25, 0.35, 0 | #5C4A3A + #43332A furrows + #6A5040 | 120 | hull |
| Stake_FL | plant stake, front-left of the front tomato mass | 0.06 × 0.95 × 0.06 | -0.57, 0.475, -0.25 | #B98854 + #907060 | 36 | hull |
| Stake_FR | plant stake, front-right of the front tomato mass | 0.06 × 0.95 × 0.06 | -0.33, 0.475, -0.25 | #B98854 + #907060 | 36 | hull |
| Stake_BL | plant stake, back-left of the rear tomato mass | 0.06 × 0.95 × 0.06 | -0.57, 0.475, 0.25 | #B98854 + #907060 | 36 | hull |
| Stake_BR | plant stake, back-right of the rear tomato mass | 0.06 × 0.95 × 0.06 | -0.33, 0.475, 0.25 | #B98854 + #907060 | 36 | hull |
| Tomato_Plant_1 | staked tomato foliage mass, front of the left column | 0.5 × 0.47 × 0.4 | -0.45, 0.635, -0.25 | #5A7830 + #7C9648 + #A6512A tomatoes + #384820 | 132 | hull |
| Tomato_Plant_2 | staked tomato foliage mass, back of the left column | 0.5 × 0.47 × 0.4 | -0.45, 0.635, 0.25 | #5A7830 + #7C9648 + #A6512A tomatoes + #384820 | 132 | hull |
| Greens_Row | leafy greens column, middle | 0.65 × 0.2 × 0.9 | 0.375, 0.5, 0 | #5A7830 + #7C9648 + #8C8F63 | 140 | hull |
| Herbs_Row | low herb column, right | 0.45 × 0.18 × 0.9 | 1.025, 0.49, 0 | #6E7048 + #8C8F63 + #384820 | 108 | hull |
| Watering_Can_Body | sage metal watering can body, 10-sided, front-left | 0.3 × 0.35 × 0.3 | -1.3, 0.175, -0.35 | #6E7048 + #4E5434 + #A6512A rust patch | 116 | hull |
| Watering_Can_Spout | watering can spout, reaches the left bed board | 0.2 × 0.1 × 0.1 | -1.11, 0.3, -0.35 | #6E7048 + #4E5434 | 44 | hull |
| Watering_Can_Rose | octagonal rose (spout head) at the left bed board | 0.06 × 0.14 × 0.14 | -0.98, 0.3, -0.35 | #6E7048 + #4E5434 | 44 | hull |
| Watering_Can_Handle | watering can top handle bar | 0.24 × 0.036 × 0.06 | -1.3, 0.387, -0.35 | #6E7048 + #4E5434 | 36 | hull |
| Watering_Can_Handle_Post_A | watering can top handle post | 0.06 × 0.025 × 0.06 | -1.38, 0.3625, -0.35 | #6E7048 + #4E5434 | 20 | hull |
| Watering_Can_Handle_Post_B | watering can top handle post | 0.06 × 0.025 × 0.06 | -1.22, 0.3625, -0.35 | #6E7048 + #4E5434 | 20 | hull |
| Watering_Can_Side_Handle | watering can side handle bar on the front face | 0.06 × 0.22 × 0.04 | -1.3, 0.21, -0.16 | #6E7048 + #4E5434 | 36 | hull |
| Watering_Can_Side_Handle_Post_A | side handle lower post | 0.04 × 0.04 × 0.06 | -1.3, 0.12, -0.19 | #6E7048 + #4E5434 | 20 | hull |
| Watering_Can_Side_Handle_Post_B | side handle upper post | 0.04 × 0.04 × 0.06 | -1.3, 0.3, -0.19 | #6E7048 + #4E5434 | 20 | hull |

## Ink (all hulled parts, class thickness 0.008 m)

- **Ink mesh:** `GardenPlot_ink`
- Solidify 0.008 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Class ink thickness from `models/STYLE_BLENDER.md` (prop = 0.008 m).
- **Hull manifest:** 26 hull, 0 detail parts (26 rows). Hull: Frame_Front, Frame_Back, Frame_L, Frame_R, Corner_FL, Corner_FR, Corner_BL, Corner_BR, Soil, Stake_FL, Stake_FR, Stake_BL, Stake_BR, Tomato_Plant_1, Tomato_Plant_2, Greens_Row, Herbs_Row, Watering_Can_Body, Watering_Can_Spout, Watering_Can_Rose, Watering_Can_Handle, Watering_Can_Handle_Post_A, Watering_Can_Handle_Post_B, Watering_Can_Side_Handle, Watering_Can_Side_Handle_Post_A, Watering_Can_Side_Handle_Post_B. Detail: none.
- Hull rule: every `hull` row has min dimension ≥ 0.020 m (2 × 0.008 m ink + 0.004 m painted core). `detail` rows are only sub-threshold small parts (max dimension ≤ 0.20 m) left as painted detail on their carrier.
- Ink material `ink`: base #2A1C14, roughness 1.0, metallic 0, specular 0, emission 0, alpha 1, backface culling ON, no `COLOR_0` (the 3-step `Col` vertex colour is on the painted mesh only).
- Painted material `mat_garden-plot`: one 1024 px sRGB hand-painted atlas (3 flat value steps, hard edges, crisp lines and square marks, no hatching/wear/blob fields), roughness 0.95, metallic 0, specular 0.10, backface culling OFF, no other maps; `Col` 3-step vertex colour on the painted mesh only. Ink coverage max 0.008 m (limit 0.085 m).

## Atlas

- One 1024 × 1024 sRGB atlas `models/garden-plot/garden-plot-paint.png`, 26 rectangular face-band tiles: width = `TILE_PX`, height = `round(width × UV_BAND)` (stakes fixed 64 × 24), 2 px pad on every side (4 px gap), no `_filler`, background mid tone (112, 98, 80). Packed max y = 407.
- Tile widths: frames and soil 256 px; Frame_L/R, both tomatoes, greens column and can body 192 px; herb column 160 px; corner posts 128 px; spout, top handle, rose and side handle 96 px; handle posts, side handle posts and stakes 64 px.
- Box UV v is normalised by `UV_BAND` in `build_garden_plot.py` so the face band fills the rectangular tile; u runs along the long face axis.
- Saved-PNG luma asserts in `paint_atlas.py` and `precheck_layout.py`: PIL `convert("L")` min ≥ 44.5 and Rec.709 min ≥ 44.0 globally and per tile; watering-can tiles PIL min ≥ 48.0. Actual saved PNG: PIL min 47, Rec.709 min 46.69, worst tile Soil 47.00 / 46.69.
- Paint rules: frames 3 hard bands, 2 crisp plank joint lines, crisp edge lines, square nails in 2 pairs, at most 1 crisp moss edge band; corners 3 bands, crisp bevel lines, steel bracket band with 2 square bolts, 1 joint line, 3 crisp chips, 1 crisp moss base band; soil 3 bands, 4 crisp straight furrow lines, 4 crisp square pebble marks, 1 crisp crack; tomatoes 3 bands, crisp facet lines, 5 crisp angular leaves, 3 flat 2-tone fruit with crisp calyx marks; greens/herbs 3 bands, crisp row/facet lines, 5 crisp angular leaves; can body 3 bands, crisp vertical rib lines, crisp top/bottom rim lines, 1 crisp rust patch; can metal parts 3 bands plus crisp edge lines; stakes 3 bands plus 1 crisp node line and 1 crisp soil line. No hatching, wear, blob fields, grain dashes, knots or round nails.

## Collision and use

- Collision box: x -1.45..1.45, y 0..0.95, z -0.6..0.6 m — matches Bounds and part-table AABB (unchanged from the old +X-can layout).
- Collision box matches the visible mesh footprint; if used as set dressing, one box for the bed (2.4 × 1.2 × 0.45 m) and one for the watering can is enough game-side.
- Player use: mature planted garden prop for yards and camps; front board faces -Z, three planting columns read from above (tomato left, greens middle, herbs right), watering can at the front-left corner.

## Sheet traps

- Sheet is a kit/modular set (raised bed, small fence section, watering can, rain barrel, compost bin, tilled soil): this spec is the full planted plot only (bed + plants + stakes + watering can). No fence, rain barrel, compost bin or loose soil swatch geometry.
- Sheet 'growth stages — 4 stages' and 'modular pieces snap to 20 cm grid' do not apply: this is the mature stage (stage 3) as one static prop; no growth-stage variants, no 20 cm snap.
- Sheet poly target 2.5k tris (full plot): this spec uses 1,580 paint + 1,580 ink = 3,160 total, inside the prop gate (paint cap 4,000, total cap 8,000) and the current pass gates (paint ≤ 6,000, total ≤ 20,000, draws ≤ 3, GLB < 1.5 MB).
- Prop class ink is 0.008 m: every hulled part is at least 0.020 m thick (stake 0.06 m, handle 0.06 m, side handle bar 0.04 m, side handle posts 0.04 m, rose 0.06 m, boards 0.10 m, spout 0.10 m, can body 0.30 m, soil 0.10 m).
- No readable labels, seed-packet text or logos; soil rows, furrows, tomato fruit, leaf shapes and rust are paint only. No lettering on the watering can.
- Everything sits on ground y 0: bed boards and corner posts touch y 0, stakes run y 0..0.95 through the soil, plants sit on soil top y 0.40 (soil 20 mm below the board tops, not buried, not floating), watering can body sits on y 0 at the front-left corner, its spout meets the rose at x -1.01 and the rose touches the left bed board at x -0.95; top handle overlaps the can body via two posts; side handle bar sits on two posts that touch the can body.

## Fix pass notes

- Fix pass 1 (head 874a9d5): 22 parts, 1,460 paint + 1,460 ink tris, 2 draws, 265,796 B; judge 2/10 FAIL (PIL luma min 41, 18,704 px under 44, wavy tiles, `_filler` on 20 tiles, no precheck, stale README/manifest/PR, wrong spec ink text and Soil row).
- Fix pass 3 (this pass, ref sheet follow): moved the watering can to the front-left corner, added `Watering_Can_Rose` and `Watering_Can_Side_Handle` plus two side-handle posts, shifted the bed +0.50 in x, set three side-by-side planting columns (tomato left, greens middle, herbs right) and removed the Herbs_Row overlap with the tomato masses. Bounds and collision box are unchanged (x -1.45..1.45, y 0..0.95, z -0.60..0.60 m) because the bed shift and can move stay inside the same 2.90 × 1.20 m footprint. 26 parts, 1,580 paint + 1,580 ink = 3,160 tris, 2 draws, 2 materials, GLB 236,644 B, SHA-256 `9821f60cab75c8f1fddd925d9e417a30b1012c3924a0709097d877be41000613`. Clean paint (no hatch/wear/blobs), rectangular atlas tiles with no filler, saved-PNG luma asserts, `precheck_layout.py` PRECHECK_OK.

## Done when

- [ ] Bounds: x -1.45..1.45, y 0..0.95, z -0.6..0.6 m
- [ ] Collision box matches Bounds: x -1.45..1.45, y 0..0.95, z -0.6..0.6 m
- [ ] Budget: paint tris 1580 / cap 4000; ink tris 1580; total 3160 / cap 8000; draws 2 / max 2; materials 2 / max 2; atlas 1024 px; GLB < 1024 KB
- [ ] Current pass gates: paint <= 6,000; total <= 20,000; draws <= 3; GLB < 1.5 MB; one 1024 atlas; PIL luma floor >= 44.5; ink <= 45 mm; no lettering
- [ ] Hull manifest: 26 hull, 0 detail parts (see Ink)
