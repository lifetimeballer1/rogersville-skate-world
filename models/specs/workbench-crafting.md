# workbench-crafting

- **Ref:** `refs/roger-workbench-crafting-ref-sheet.webp` (Workbench Crafting prop sheet v1.2, Drive Refs; asset PROP_WRK_001, 180 cm wide × 85 cm deep + 200 cm lamp top, top 92 cm, pegboard 65 cm; sheet LOD0 18.4k tris, 2k PBR; lamp on the left, hanging apron/bag on the right in the back view, taller skateboard on the right, extra pegboard tools). **Id:** `workbench-crafting` — new prop id, not in `web/model_pack.js`; distinct from the buildable 2 × 1 m `base-workbench` base piece. **File:** `models/workbench-crafting/workbench-crafting.glb`.
- **One line:** Crafting workbench prop: 1.8 × 0.85 m heavy timber bench at 92 cm with four legs, front apron, lower shelf, perforated pegboard with hammer, wrenches, saw, pliers, screwdriver, tape measure plus chisel, file and small wrench, cast-iron bench vise, mug, rolled plans, rope coil, sage articulated work lamp moved to the left with warm lens, hanging apron/bag on the back-right, green metal toolbox and wooden parts bin on the shelf, and a taller skateboard leaning on the right side.
- **Class:** prop
- **Ink thickness:** 0.008 m
- **Size (W × D × H):** 1.8 × 0.85 × 2 m
- **Bounds (x, y, z):** x -0.9..0.9, y 0..2, z -0.425..0.425 m
- **Collision box:** x -0.9..0.9, y 0..2, z -0.425..0.425 m

## Size, grid, origin

- W × D × H: 1.8 × 0.85 × 2 m (header = part-table bounds = collision box = Done-when bounds).
- Sheet dimensions: 180 cm wide, 85 cm deep, 92 cm worktop, 200 cm to lamp top, pegboard 65 cm high. Header 1.8 × 0.85 × 2.0 m matches the sheet (including the taller leaning skateboard within the same depth and width). Bounds and collision box are unchanged from fix pass 2.
- No build grid footprint: this is a prop, not the 2 × 1 m base buildable. Bench top y 0.88..0.96 (surface 96 cm), pegboard y 0.995..1.645, lamp shade y 1.78..2.0, shelf y 0.31..0.39.
- Origin: ground centre of the prop footprint, front -Z (+Y up; Blender front +Y). Root node `Workbench_Crafting_Root`. Worker stands at -Z; pegboard and tool faces look -Z; lamp stands on the left (-X), hanging apron/bag is on the back-right (+X back face), skateboard leans on the +X side.
- **Mesh nodes (2 draws):** `WorkbenchCrafting_Paint`, `WorkbenchCrafting_ink`. No game code reads workbench-crafting nodes yet; keep these names.
- Game placement / wiring: prop id only; not in `MODEL_IDS` or `base_pieces.json`. It is not the buildable `base-workbench` piece (2 × 1 m, craft tier 1).

## Parts (painted mesh `WorkbenchCrafting_Paint`, one atlas `mat_workbench-crafting`, 1024 px; hull rule in Ink)

### WorkbenchCrafting_Paint

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| Bench_Top | thick timber workbench top, clean painted planks | 1.8 × 0.08 × 0.85 | 0, 0.92, 0 | #8B6B4A + #6A5040 joints + #907060 light + #A6512A rust patch | 108 | hull |
| Leg_FL | timber leg | 0.12 × 0.88 × 0.12 | -0.82, 0.44, -0.36 | #6A5040 + #43332A | 44 | hull |
| Leg_FR | timber leg | 0.12 × 0.88 × 0.12 | 0.82, 0.44, -0.36 | #6A5040 + #43332A | 44 | hull |
| Leg_BL | timber leg | 0.12 × 0.88 × 0.12 | -0.82, 0.44, 0.36 | #6A5040 + #43332A | 44 | hull |
| Leg_BR | timber leg | 0.12 × 0.88 × 0.12 | 0.82, 0.44, 0.36 | #6A5040 + #43332A | 44 | hull |
| Apron_Front | front apron board, recessed 5 mm behind the legs | 1.7 × 0.12 × 0.08 | 0, 0.82, -0.375 | #6A5040 + #43332A | 44 | hull |
| Hanging_Apron | hanging apron/bag on the back-right, back view right | 0.24 × 0.42 × 0.04 | 0.64, 0.67, 0.405 | #7A8468 canvas + #4E5434 dark + #43332A lines | 28 | hull |
| Lower_Shelf | lower shelf board between the leg rows | 1.6 × 0.08 × 0.6 | 0, 0.35, 0 | #6A5040 + #43332A joints | 56 | hull |
| Pegboard | perforated tool pegboard, square hole grid paint | 1.7 × 0.65 × 0.04 | 0, 1.32, 0.395 | #B98854 + #6A5040 frame + #43332A hole paint | 92 | hull |
| Peg_Post_L | pegboard support post | 0.08 × 0.74 × 0.06 | -0.8, 1.27, 0.39 | #6A5040 | 36 | hull |
| Peg_Post_R | pegboard support post | 0.08 × 0.74 × 0.06 | 0.8, 1.27, 0.39 | #6A5040 | 36 | hull |
| Hammer_Head | hammer head, flush on the pegboard | 0.16 × 0.07 × 0.05 | -0.55, 1.45, 0.35 | #56606A + #8B939C face | 36 | hull |
| Hammer_Handle | hammer handle, flush on the pegboard | 0.05 × 0.34 × 0.04 | -0.55, 1.25, 0.355 | #907060 + #6B4630 grip | 28 | hull |
| Wrench_1 | large wrench, flush on the pegboard | 0.06 × 0.34 × 0.04 | -0.25, 1.32, 0.355 | #8B939C + #56606A | 36 | hull |
| Wrench_2 | small wrench, flush on the pegboard | 0.07 × 0.28 × 0.04 | -0.08, 1.3, 0.355 | #8B939C + #56606A | 32 | hull |
| Saw | hand saw, flush on the pegboard | 0.14 × 0.42 × 0.04 | 0.18, 1.34, 0.355 | #8B939C + #43332A handle + #A6512A rust patch | 48 | hull |
| Pliers | pliers, flush on the pegboard | 0.08 × 0.22 × 0.04 | 0.42, 1.3, 0.355 | #56606A + #A6512A grip paint | 32 | hull |
| Screwdriver | screwdriver, flush on the pegboard | 0.05 × 0.26 × 0.04 | 0.6, 1.3, 0.355 | #C9AA56 handle + #8B939C shaft | 28 | hull |
| Tape_Measure | tape measure, clear of Peg_Post_R | 0.1 × 0.08 × 0.05 | 0.685, 1.52, 0.35 | #C9AA56 + #43332A + #8B939C clip | 24 | hull |
| Peg_Chisel | extra pegboard chisel, flush on the pegboard | 0.04 × 0.3 × 0.04 | -0.74, 1.32, 0.355 | #8B939C + #56606A + #907060 handle | 36 | hull |
| Peg_File | extra pegboard file, flush on the pegboard | 0.04 × 0.28 × 0.04 | -0.38, 1.31, 0.355 | #8B939C + #56606A + #907060 handle | 36 | hull |
| Peg_Small_Wrench | extra small wrench, flush on the pegboard | 0.06 × 0.26 × 0.04 | 0.03, 1.31, 0.355 | #8B939C + #56606A | 36 | hull |
| Vise_Body | cast-iron bench vise on the left top | 0.28 × 0.2 × 0.22 | -0.7, 1.06, -0.28 | #6B4630 + #56606A steel + #A6512A rust patch | 60 | hull |
| Vise_Jaw | vise jaw and screw | 0.2 × 0.1 × 0.18 | -0.7, 1.21, -0.28 | #56606A + #8B939C | 36 | hull |
| Lamp_Base | work lamp base, moved to the left | 0.18 × 0.06 × 0.18 | -0.7, 0.99, 0.22 | #6E7048 + #4E5434 | 32 | hull |
| Lamp_Arm | lamp arm bar through the joint knob, left | 0.06 × 0.76 × 0.06 | -0.7, 1.4, 0.22 | #6E7048 + #56606A joint paint | 24 | hull |
| Lamp_Joint | lamp arm joint knob, left | 0.12 × 0.08 × 0.12 | -0.7, 1.4, 0.22 | #56606A + #6E7048 | 32 | hull |
| Lamp_Shade | sage metal lamp shade with warm lens paint, left | 0.32 × 0.22 × 0.28 | -0.62, 1.89, 0.22 | #6E7048 + #4E5434 + #D6C3A3 / #C9AA56 warm lens paint | 80 | hull |
| Mug | enamel mug | 0.1 × 0.12 × 0.1 | -0.32, 1.02, -0.2 | #D6C3A3 + #56606A rim | 32 | hull |
| Plans_Paper | shop plans sheet, clear of the rope coil | 0.5 × 0.04 × 0.35 | 0.05, 0.98, -0.14 | #D6C3A3 + #A8946F + #43332A line paint | 28 | hull |
| Rope_Coil | coiled rope | 0.3 × 0.1 × 0.3 | 0.44, 1.01, 0.2 | #B59E78 + #7C6A4E + #6B4630 | 60 | hull |
| Toolbox | sage metal toolbox | 0.65 × 0.32 × 0.4 | -0.35, 0.55, 0.04 | #6E7048 + #4E5434 + #A6512A rust patch + #C9AA56 latch paint | 92 | hull |
| Toolbox_Handle | toolbox handle | 0.3 × 0.06 × 0.06 | -0.35, 0.74, 0.04 | #56606A | 28 | hull |
| Parts_Bin | wooden parts crate | 0.55 × 0.28 × 0.4 | 0.35, 0.53, 0.04 | #8C7A64 + #6A5040 + #D6C3A3 blank label paint | 68 | hull |
| Skateboard | taller skateboard deck standing on the ground at the +X side, touching Leg_BR and the bench top underside | 0.04 × 0.88 × 0.22 | 0.87, 0.44, 0.19 | #8C7A64 deck + #43332A grip + #56606A trucks + #B59E78 wheels | 160 | hull |

## Ink (all hulled parts, class thickness 0.008 m)

- **Ink mesh:** `WorkbenchCrafting_ink`
- Solidify 0.008 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Class ink thickness from `models/STYLE_BLENDER.md` (prop = 0.008 m).
- **Hull manifest:** 35 hull, 0 detail parts (35 rows). Hull: Bench_Top, Leg_FL, Leg_FR, Leg_BL, Leg_BR, Apron_Front, Hanging_Apron, Lower_Shelf, Pegboard, Peg_Post_L, Peg_Post_R, Hammer_Head, Hammer_Handle, Wrench_1, Wrench_2, Saw, Pliers, Screwdriver, Tape_Measure, Peg_Chisel, Peg_File, Peg_Small_Wrench, Vise_Body, Vise_Jaw, Lamp_Base, Lamp_Arm, Lamp_Joint, Lamp_Shade, Mug, Plans_Paper, Rope_Coil, Toolbox, Toolbox_Handle, Parts_Bin, Skateboard. Detail: none.
- Hull rule: every `hull` row has min dimension ≥ 0.020 m (2 × 0.008 m ink + 0.004 m painted core). `detail` rows are only sub-threshold small parts (max dimension ≤ 0.20 m) left as painted detail on their carrier.
- Ink material `ink`: base #2A1C14, roughness 1.0, metallic 0, specular 0, emission 0, alpha 1, backface culling ON, no `COLOR_0` (the 3-step `Col` vertex colour is on the painted mesh only).
- Painted material `mat_workbench-crafting`: one 1024 px sRGB hand-painted atlas (3 flat value steps, hard edges, crisp lines and square marks, no hatching/wear/blob fields), roughness 0.95, metallic 0, specular 0.10, backface culling OFF, no other maps; `Col` 3-step vertex colour on the painted mesh only. Ink coverage max 0.008 m (limit 0.085 m).

## Atlas

- One 1024 × 1024 sRGB atlas `models/workbench-crafting/workbench-crafting-paint.png`, 35 rectangular face-band tiles: width = `TILE_PX`, height = `max(24, round(width × UV_BAND))`, 2 px pad on every side (4 px gap), no `_filler`, no bleed strips outside tile rects, background mid tone (112, 98, 80). Packed max y = 424.
- Tile widths: bench top, pegboard and skateboard 256 px; lamp shade, lower shelf, parts bin and toolbox 192 px; apron front and vise body 160 px; plans, rope coil, saw and hanging apron 128 px; hammer head, lamp base, legs, mug, toolbox handle and vise jaw 96 px; small tools, lamp arm, lamp joint, peg posts, chisel, file and small wrench 64 px (thin strips fixed at 24 px high).
- Box UV v is normalised by `UV_BAND` in `build_workbench_crafting.py` so the face band fills the rectangular tile; u runs along the long face axis.
- Saved-PNG luma asserts in `paint_atlas.py` and `precheck_layout.py`: PIL `convert("L")` min ≥ 44.5 and Rec.709 min ≥ 44.0 globally and per tile; vise body, legs and peg posts PIL min ≥ 48.0. Actual saved PNG: PIL min 47, Rec.709 min 46.69, worst tile Lamp_Shade 47.00 / 48.28.
- Clean paint rules: bench top 3 hard bands, 2 crisp plank joint lines, crisp edge lines, 4 square nail heads, 1 crisp rust patch, 1 crisp saw cut; pegboard 3 bands, crisp frame lines, regular grid of square hole dots, 2 square fasteners; skateboard 3 bands, crisp deck edge lines, 2 crisp truck bars with 4 flat wheels, 1 crisp grip band; lamp shade 3 bands, crisp vertical rib lines, crisp rim line, 1 crisp warm lens band; lower shelf 3 bands, 2 crisp joint lines, 2 square fasteners, 1 crisp dust band; parts bin 3 bands, 2 crisp plank joint lines, 1 crisp blank label rectangle, 2 square nails; toolbox 3 bands, crisp lid seam line, 2 crisp square latches, 1 crisp rust patch; apron front 3 bands, 1 crisp joint line, 2 square fasteners; vise body 3 bands, crisp jaw/body seam lines, 1 crisp rust patch; plans 3 bands, crisp paper edge lines, 3 crisp straight palette lines, 1 crisp fold line; rope coil 3 bands, crisp flat concentric coil rings, 1 crisp end line; saw 3 bands, crisp blade edge, crisp tooth row, crisp handle shape, 1 crisp rust patch; tools 3 bands plus crisp edge lines plus 1 crisp grip/face band each; legs/peg posts 3 bands plus 1 crisp joint line plus 1 crisp base band; lamp base/arm/joint, mug, toolbox handle and vise jaw 3 bands plus crisp edge lines (mug rim line, vise jaw line plus screw circle, lamp joint knob circle). No hatching, wear, blob fields, scratches, smear marks or grain dashes.

## Collision and use

- Collision box: x -0.9..0.9, y 0..2, z -0.425..0.425 m — matches Bounds and part-table AABB (unchanged from fix pass 2).
- Collision box matches the visible mesh footprint: one 1.8 × 0.85 × 2.0 m box; solid crafting station / cover.
- Player use: crafting / repair / skateboard station prop for yards, garages and camps; front working face -Z, lamp on the left, hanging apron/bag on the back-right, toolbox and parts bin on the lower shelf, taller skateboard rack on +X.

## Sheet traps

- Sheet says LOD0 18.4k tris and 2k PBR: do not follow that. This spec is 1,680 paint + 1,680 ink = 3,360 total, one 1024 px matte painted atlas, 2 draws, 2 materials, GLB < 1,024 KB (prop gate).
- Sheet 'INTERACT: craft / repair point', 'LIGHT: lamp can toggle ON/OFF', 'skateboard rack repair slot' are game-side labels: no interact UI, no emissive lamp, no separate toggling lamp or rack node; the lamp lens is warm paint only.
- No readable text, labels, part numbers, plans drawing, mug logo or paper text: the pegboard tool outlines are geometry/paint only, the plans sheet is blank with palette lines, the parts bin label is blank.
- Prop class ink is 0.008 m: every hulled part is at least 0.020 m thick (tools 0.03–0.05 m, pegboard 0.04 m, hanging apron 0.04 m, plans 0.04 m, handle 0.06 m, legs 0.12 m, top 0.08 m, toolbox 0.32 m, skateboard 0.04 m thick).
- Tools hang on the front of the pegboard (z 0.335..0.375, pegboard z 0.375..0.415) and touch the pegboard front face; they are separate hulled rows. The extra tools (Peg_Chisel x -0.76..-0.72, Peg_File x -0.40..-0.36, Peg_Small_Wrench x 0.00..0.06) are clear of the existing tools and posts.
- Fix pass 1/2 kept: shelf spans z -0.30..0.30 between the leg rows; apron is recessed 5 mm behind the leg fronts; tool cross-sections are at least 32 mm; Tape_Measure is clear of Peg_Post_R.
- Fix pass 3 (ref follow): lamp moved to the left (base/arm/joint at x -0.70, shade at x -0.62, y 1.78..2.00); hanging apron/bag added on the back-right (+X back face, x 0.52..0.76, y 0.46..0.88, z 0.385..0.425) so it is on the right in the back view; skateboard raised from y 0..0.78 to y 0..0.88 (top touches the bench top underside at y 0.88, still against Leg_BR); extra pegboard tools added. Bounds and collision box are unchanged (x -0.90..0.90, y 0..2.00, z -0.425..0.425 m).
- Everything touches its carrier: legs y 0..0.88 meet the top y 0.88; apron y 0.76..0.88 meets top and legs; hanging apron y 0.46..0.88 meets the bench top underside and Leg_BR side; shelf y 0.31..0.39 meets the back legs; toolbox and parts bin sit on shelf top y 0.39; toolbox handle sits on toolbox top y 0.71; peg posts y 0.90..1.64 meet the top; vise, mug, plans, rope and lamp base sit on top y 0.96; lamp arm meets base and shade; skateboard stands on y 0 and touches Leg_BR and the bench top underside.
- Lamp, top and toolbox stay mid-value (#8B6B4A, #6E7048, #8C7A64, #B98854), not near-black; skateboard grip is #43332A warm dark brown, not pure black.

## Fix pass notes

- Fix pass 1 (head 50101fd): 31 parts, 1,544 paint + 1,544 ink tris, 2 draws, 270,032 B live; judge 2/10 FAIL (PIL luma min 41, 9,886 px under 44, wavy tiles, `_filler` on 27 tiles, 45.8% atlas empty below y 686 plus bleed strips, no precheck, stale README/manifest 270016 vs 270032/PR #111, wrong spec ink text and trap count).
- Fix pass 3 (this pass, ref sheet follow): lamp moved left, hanging apron/bag added on the back-right, skateboard raised to y 0..0.88, extra pegboard tools added (Peg_Chisel, Peg_File, Peg_Small_Wrench). 35 parts, 1,680 paint + 1,680 ink = 3,360 tris, 2 draws, 2 materials, GLB 256,316 B, SHA-256 `89ac203ac8d542eacbabcaadeb58a99ab39e2dcfe2850b35e849c83a208290cb`. Clean paint, 35 rectangular atlas tiles with no filler and no bleed strips, saved-PNG luma asserts (PIL min 47, Rec.709 min 46.69), `precheck_layout.py` PRECHECK_OK. Bounds and collision box unchanged.

## Done when

- [ ] Bounds: x -0.9..0.9, y 0..2, z -0.425..0.425 m
- [ ] Collision box matches Bounds: x -0.9..0.9, y 0..2, z -0.425..0.425 m
- [ ] Budget: paint tris 1680 / cap 4000; ink tris 1680; total 3360 / cap 8000; draws 2 / max 2; materials 2 / max 2; atlas 1024 px; GLB < 1024 KB
- [ ] Current pass gates: paint <= 6,000; total <= 20,000; draws <= 3; GLB < 1.5 MB; one 1024 atlas; PIL luma floor >= 44.5; ink <= 45 mm; no lettering
- [ ] Hull manifest: 35 hull, 0 detail parts (see Ink)
