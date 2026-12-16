# workbench-crafting

- **Ref:** `refs/roger-workbench-crafting-ref-sheet.webp` (Workbench Crafting prop sheet v1.2, Drive Refs; asset PROP_WRK_001, 180 cm wide × 85 cm deep + 200 cm lamp top, top 92 cm, pegboard 65 cm; sheet LOD0 18.4k tris, 2k PBR). **Id:** `workbench-crafting` — new prop id, not in `web/model_pack.js`; distinct from the buildable 2 × 1 m `base-workbench` base piece. **File:** `models/workbench-crafting/workbench-crafting.glb`.
- **One line:** Crafting workbench prop: 1.8 × 0.85 m heavy timber bench at 92 cm with four legs, front apron, lower shelf, perforated pegboard with hammer, wrenches, saw, pliers, screwdriver and tape measure, cast-iron bench vise, mug, rolled plans, rope coil, sage articulated work lamp with warm lens, green metal toolbox and wooden parts bin on the shelf, and a skateboard leaning on the right side.
- **Class:** prop
- **Ink thickness:** 0.008 m
- **Size (W × D × H):** 1.8 × 0.85 × 2 m
- **Bounds (x, y, z):** x -0.9..0.9, y 0..2, z -0.425..0.425 m
- **Collision box:** x -0.9..0.9, y 0..2, z -0.425..0.425 m

## Size, grid, origin

- W × D × H: 1.8 × 0.85 × 2 m (header = part-table bounds = collision box = Done-when bounds).
- Sheet dimensions: 180 cm wide, 85 cm deep, 92 cm worktop, 200 cm to lamp top, pegboard 65 cm high. Header 1.8 × 0.85 × 2.0 m matches the sheet (including the leaning skateboard within the same depth).
- No build grid footprint: this is a prop, not the 2 × 1 m base buildable. Bench top y 0.88..0.96 (surface 96 cm), pegboard y 0.995..1.645, lamp shade y 1.78..2.0, shelf y 0.31..0.39.
- Origin: ground centre of the prop footprint, front -Z (+Y up; Blender front +Y). Root node `Workbench_Crafting_Root`. Worker stands at -Z; pegboard and tool faces look -Z; skateboard leans on the +X side.
- **Mesh nodes (2 draws):** `WorkbenchCrafting_Paint`, `WorkbenchCrafting_ink`. No game code reads workbench-crafting nodes yet; keep these names.
- Game placement / wiring: prop id only; not in `MODEL_IDS` or `base_pieces.json`. It is not the buildable `base-workbench` piece (2 × 1 m, craft tier 1).

## Parts (painted mesh `WorkbenchCrafting_Paint`, one atlas `mat_workbench-crafting`, 1024 px; hull rule in Ink)

### WorkbenchCrafting_Paint

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| Bench_Top | thick worn workbench top | 1.8 × 0.08 × 0.85 | 0, 0.92, 0 | #8B6B4A + #6A5040 grain + #907060 worn edges + #A6512A rust stain paint | 110 | hull |
| Leg_FL | timber leg | 0.12 × 0.88 × 0.12 | -0.82, 0.44, -0.36 | #6A5040 + #43332A | 44 | hull |
| Leg_FR | timber leg | 0.12 × 0.88 × 0.12 | 0.82, 0.44, -0.36 | #6A5040 + #43332A | 44 | hull |
| Leg_BL | timber leg | 0.12 × 0.88 × 0.12 | -0.82, 0.44, 0.36 | #6A5040 + #43332A | 44 | hull |
| Leg_BR | timber leg | 0.12 × 0.88 × 0.12 | 0.82, 0.44, 0.36 | #6A5040 + #43332A | 44 | hull |
| Apron_Front | front apron board | 1.7 × 0.12 × 0.08 | 0, 0.82, -0.38 | #6A5040 + #43332A | 44 | hull |
| Lower_Shelf | lower shelf board | 1.6 × 0.08 × 0.55 | 0, 0.35, 0.02 | #6A5040 + #43332A grain | 56 | hull |
| Pegboard | perforated tool pegboard, holes paint | 1.7 × 0.65 × 0.04 | 0, 1.32, 0.4 | #B98854 + #6A5040 frame + #43332A hole paint | 90 | hull |
| Peg_Post_L | pegboard support post | 0.08 × 0.74 × 0.06 | -0.8, 1.27, 0.39 | #6A5040 | 36 | hull |
| Peg_Post_R | pegboard support post | 0.08 × 0.74 × 0.06 | 0.8, 1.27, 0.39 | #6A5040 | 36 | hull |
| Hammer_Head | steel hammer head | 0.16 × 0.07 × 0.05 | -0.55, 1.45, 0.35 | #56606A + #8B939C | 36 | hull |
| Hammer_Handle | hammer wood handle | 0.05 × 0.34 × 0.04 | -0.55, 1.25, 0.35 | #907060 + #6A5040 | 28 | hull |
| Wrench_1 | large wrench | 0.06 × 0.34 × 0.03 | -0.25, 1.32, 0.35 | #8B939C + #56606A | 36 | hull |
| Wrench_2 | small wrench | 0.07 × 0.28 × 0.03 | -0.08, 1.3, 0.35 | #8B939C + #56606A | 32 | hull |
| Saw | handsaw blade and handle paint | 0.14 × 0.42 × 0.03 | 0.18, 1.34, 0.35 | #8B939C blade + #6B4630 handle + #A6512A rust | 50 | hull |
| Pliers | pliers | 0.08 × 0.22 × 0.03 | 0.42, 1.3, 0.35 | #56606A + #A6512A grip paint | 32 | hull |
| Screwdriver | screwdriver | 0.04 × 0.26 × 0.03 | 0.6, 1.3, 0.35 | #C9AA56 handle + #8B939C shaft | 28 | hull |
| Tape_Measure | tape measure | 0.1 × 0.08 × 0.05 | 0.75, 1.52, 0.35 | #C9AA56 + #43332A + #8B939C clip | 24 | hull |
| Vise_Body | cast-iron bench vise | 0.28 × 0.2 × 0.22 | -0.7, 1.06, -0.28 | #6B4630 rust + #56606A steel + #A6512A rust bloom | 60 | hull |
| Vise_Jaw | vise jaw and screw | 0.2 × 0.1 × 0.18 | -0.7, 1.21, -0.28 | #56606A + #8B939C | 36 | hull |
| Lamp_Base | work lamp base | 0.18 × 0.06 × 0.18 | 0.7, 0.99, 0.22 | #6E7048 + #4E5434 | 30 | hull |
| Lamp_Arm | articulated lamp arm | 0.06 × 0.76 × 0.06 | 0.7, 1.4, 0.22 | #6E7048 + #56606A joint paint | 24 | hull |
| Lamp_Shade | sage metal lamp shade with warm lens paint | 0.32 × 0.22 × 0.28 | 0.62, 1.89, 0.22 | #6E7048 + #4E5434 + #D6C3A3 / #C9AA56 warm lens paint | 80 | hull |
| Mug | enamel mug | 0.1 × 0.12 × 0.1 | -0.25, 1.02, -0.18 | #D6C3A3 + #56606A rim + #A6512A rust | 32 | hull |
| Plans_Paper | rolled shop plans sheet | 0.5 × 0.04 × 0.35 | 0.1, 0.98, -0.1 | #D6C3A3 + #A8946F + #43332A line paint | 28 | hull |
| Rope_Coil | coiled rope | 0.3 × 0.1 × 0.3 | 0.35, 1.01, 0.16 | #B59E78 + #7C6A4E + #6B4630 | 60 | hull |
| Toolbox | sage metal toolbox | 0.65 × 0.32 × 0.4 | -0.35, 0.55, 0.04 | #6E7048 + #4E5434 + #A6512A rust + #C9AA56 latch paint | 90 | hull |
| Toolbox_Handle | toolbox handle | 0.3 × 0.06 × 0.06 | -0.35, 0.74, 0.04 | #56606A | 28 | hull |
| Parts_Bin | wooden parts crate | 0.55 × 0.28 × 0.4 | 0.35, 0.53, 0.04 | #8C7A64 + #6A5040 + #D6C3A3 blank label paint | 70 | hull |
| Skateboard | skateboard deck leaning on bench right side | 0.14 × 1.05 × 0.75 | 0.83, 0.525, 0.02 | #8C7A64 deck + #43332A grip + #56606A trucks + #B59E78 wheels + #A6512A rust paint | 160 | hull |

## Ink (all hulled parts, class thickness 0.008 m)

- **Ink mesh:** `WorkbenchCrafting_ink`
- Solidify 0.008 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Class ink thickness from `models/STYLE_BLENDER.md` (prop = 0.008 m).
- **Hull manifest:** 30 hull, 0 detail parts (30 rows). Hull: Bench_Top, Leg_FL, Leg_FR, Leg_BL, Leg_BR, Apron_Front, Lower_Shelf, Pegboard, Peg_Post_L, Peg_Post_R, Hammer_Head, Hammer_Handle, Wrench_1, Wrench_2, Saw, Pliers, Screwdriver, Tape_Measure, Vise_Body, Vise_Jaw, Lamp_Base, Lamp_Arm, Lamp_Shade, Mug, Plans_Paper, Rope_Coil, Toolbox, Toolbox_Handle, Parts_Bin, Skateboard. Detail: none.
- Hull rule: every `hull` row has min dimension ≥ 0.020 m (2 × 0.008 m ink + 0.004 m painted core). `detail` rows are only sub-threshold small parts (max dimension ≤ 0.20 m) left as painted detail on their carrier.
- Ink material `ink`: base #2A1C14, roughness 0.95, metallic 0, specular 0.10, emission 0, alpha 1. Vertex colour `Col` (Byte Color, Face Corner): light (1.00, 1.00, 1.00) for d ≥ 0.20, mid (0.80, 0.75, 0.68) for -0.25 ≤ d < 0.20, dark (0.56, 0.46, 0.38) for d < -0.25, d = dot(face normal, normalize(0.4, 0.5, 0.75)).
- Painted material `mat_workbench-crafting`: one 1024 px sRGB hand-painted atlas (2–3 flat value steps, hard brush edges, ink hatching on the dark step), roughness 0.95, metallic 0, specular 0.10, no other maps. Ink coverage max 0.008 m (limit 0.085 m).

## Collision and use

- Collision box: x -0.9..0.9, y 0..2, z -0.425..0.425 m — matches Bounds and part-table AABB.
- Collision box matches the visible mesh footprint: one 1.8 × 0.85 × 2.0 m box; solid crafting station / cover.
- Player use: crafting / repair / skateboard station prop for yards, garages and camps; front working face -Z, toolbox and parts bin on the lower shelf, skateboard rack on +X.

## Sheet traps

- Sheet says LOD0 18.4k tris and 2k PBR: do not follow that. This spec is 1,482 paint + 1,482 ink = 2,964 total, one 1024 px matte painted atlas, 2 draws, 2 materials, GLB < 1,024 KB (prop gate).
- Sheet 'INTERACT: craft / repair point', 'LIGHT: lamp can toggle ON/OFF', 'skateboard rack repair slot' are game-side labels: no interact UI, no emissive lamp, no separate toggling lamp or rack node; the lamp lens is warm paint only.
- No readable text, labels, part numbers, plans drawing, mug logo or paper text: the pegboard tool outlines are geometry/paint only, the plans sheet is blank with palette lines, the parts bin label is blank.
- Prop class ink is 0.008 m: every hulled part is at least 0.020 m thick (tools 0.03–0.05 m, pegboard 0.04 m, plans 0.04 m, handle 0.06 m, legs 0.12 m, top 0.08 m, toolbox 0.32 m, skateboard 0.14 m).
- Tools hang on the front of the pegboard (z 0.33..0.375, pegboard z 0.38..0.42) and overlap the pegboard edge by 1–1.5 cm so they cannot be hidden inside it; they are separate hulled rows.
- Everything touches its carrier: legs y 0..0.88 meet the top y 0.88; apron y 0.76..0.88 meets top and legs; shelf y 0.31..0.39 meets the back legs; toolbox and parts bin sit on shelf top y 0.39; toolbox handle sits on toolbox top y 0.71; peg posts y 0.90..1.64 meet the top; vise, mug, plans, rope and lamp base sit on top y 0.96; lamp arm meets base and shade; skateboard stands on y 0 and touches the right legs.
- Lamp, top and toolbox stay mid-value (#8B6B4A, #6E7048, #8C7A64, #B98854), not near-black; skateboard grip is #43332A warm dark brown, not pure black.

## Done when

- [ ] Bounds: x -0.9..0.9, y 0..2, z -0.425..0.425 m
- [ ] Collision box matches Bounds: x -0.9..0.9, y 0..2, z -0.425..0.425 m
- [ ] Budget: paint tris 1512 / cap 4000; ink tris 1512; total 3024 / cap 8000; draws 2 / max 2; materials 2 / max 2; atlas 1024 px; GLB < 1024 KB
- [ ] Hull manifest: 30 hull, 0 detail parts (see Ink)
