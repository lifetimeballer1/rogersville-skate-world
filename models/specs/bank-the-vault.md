# bank-the-vault

- **Ref:** `refs/roger-bank-the-vault-ref-sheet.webp` (The Vault bank sheet, Drive Refs; bank 11.0 m front, 4.6 m eaves, 5.5 m ridge, canopy 8.0 m wide / 2.4 m lane / 3.2 m clearance); old planned id `cypress-savings-bank` in `concept_art/MODEL_LIST.md`. **Id:** `bank-the-vault` — not wired: needs a placement row in `data/game/building_overrides.json` (see below). **File:** `models/bank-the-vault/bank-the-vault.glb`.
- **One line:** The Vault: small pale-limestone bank with sage-grey hipped metal roof and two stone chimneys, projecting stone entry surround with green door, brass handle, blank stone plaque, wall lanterns and three stone steps, barred front and side windows, green back service door with concrete step, and a side drive-through canopy on two stone columns.
- **Class:** building
- **Ink thickness:** 0.03 m
- **Size (W × D × H):** 15.4 × 10 × 5.6 m
- **Bounds (x, y, z):** x -7.7..7.7, y 0..5.6, z -5..5 m
- **Collision box:** x -7.7..7.7, y 0..5.6, z -5..5 m

## Size, grid, origin

- W × D × H: 15.4 × 10 × 5.6 m (header = part-table bounds = collision box = Done-when bounds).
- Sheet dimensions: bank 11.0 m wide × 8.0 m deep, wall 4.6 m, ridge 5.5 m, chimneys to 5.6 m; drive-through canopy on the +X side, 3.2 m underside clearance, 2.4 m lane between the bank wall and canopy columns. Header 15.4 × 10 m includes the lot slab, front steps and canopy.
- Bank body x -7.5..3.5, z -4.0..4.0; front entry steps reach z -4.98; canopy x 3.5..7.7, z -3.5..3.5 on columns at x 7.0; slab 15.4 × 10 m; canopy x 3.5..7.7.
- Origin: ground centre of the lot footprint, front -Z (+Y up; Blender front +Y). Root node `bank-the-vault`. Entry, plaque, lanterns and steps face -Z; drive-through canopy is on the +X side; back service door at z +4.0.
- **Mesh nodes (2 draws):** `Vault_Paint`, `Vault_ink`. Node contract: root `bank-the-vault`, paint mesh `Vault_Paint`, ink mesh `Vault_ink`; every part node is `Vault_<Part>` (25 preserved empties); door nodes `Vault_Door`, `Vault_Back_Door`; window nodes `Vault_Win_Front_L`, `Vault_Win_Front_R`, `Vault_Win_Side`, `Vault_Win_Back`; canopy nodes `Vault_Canopy`, `Vault_Canopy_Column_1`, `Vault_Canopy_Column_2`. No game code reads bank nodes yet; keep these names.
- Game placement: not wired. Existing slot `cypress-savings-bank` (footprint `[24, 14]`, different 18 × 12 bank + canopy concept) is separate; the sheet id is `bank-the-vault`, so the code lane adds a `building_overrides.json` row for `bank-the-vault` (footprint `[15.4, 10]`, clear `[0, 0]`, pad 0, old null, collide true). Keep out of `MODEL_IDS`.

## Parts (painted mesh `Vault_Paint`, one atlas `mat_bank-the-vault`, 1024 px; hull rule in Ink)

### Vault_Paint

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| Ground_Slab | flat concrete slab 15.4 × 0.15 × 10 (y 0..0.15) with raised front/+X curbs, 0.04 m gravel apron, step pad and 4 low faceted weed clumps | 15.4 × 0.23 × 10 | 0, 0.115, 0 | #B4B2A6 + #8C7A64 gravel + #6E7048 weeds | 188 | hull |
| Foundation | stone foundation course with raised 0.04 m water-table ledge | 11 × 0.35 × 8.2 | -2, 0.325, 0 | #8C7A64 + #6A5040 | 24 | hull |
| Body | pale limestone bank box with raised plinth, cornice, corner pilasters and belt course | 11 × 4.1 × 8 | -2, 2.55, 0 | #D6C3A3 + #A8946F stone courses | 168 | hull |
| Roof | sage-grey metal hipped roof | 11 × 0.9 × 8.2 | -2, 5.05, 0 | #8B939C + #56606A seams + clip marks | 520 | hull |
| Chimney_L | stone chimney with raised 0.96 m cap collar | 0.96 × 5.6 × 0.96 | -6.6, 2.8, 2 | #B4B2A6 + #8C7A64 + #43332A cap | 148 | hull |
| Chimney_R | stone chimney with raised 0.96 m cap collar | 0.96 × 5.6 × 0.96 | 2.6, 2.8, 2 | #B4B2A6 + #8C7A64 + #43332A cap | 148 | hull |
| Entry_Surround | stone entry surround with raised pilasters, raised lintel and recessed door opening | 2.6 × 3.1 × 0.485 | -2, 2.3, -4.1875 | #D6C3A3 + #A8946F + #984436 shadow | 48 | hull |
| Door | green bank entrance door with raised stiles/rails, two blank raised panel slabs and a 3D brass handle bar on the right | 1.4 × 2.5 × 0.27 | -2, 2, -4.365 | #4E5434 + #6E7048 panels + #C9AA56 handle | 132 | hull |
| Step_1 | stone entrance step with 0.03 m tread nosing and riser relief | 3.2 × 0.2 × 0.8 | -2, 0.25, -4.58 | #B4B2A6 + #8C7A64 | 36 | hull |
| Step_2 | stone entrance step with 0.03 m tread nosing and riser relief | 3 × 0.2 × 0.6 | -2, 0.45, -4.4 | #B4B2A6 + #8C7A64 | 36 | hull |
| Step_3 | stone entrance step with 0.03 m tread nosing and riser relief | 2.8 × 0.2 × 0.5 | -2, 0.65, -4.28 | #B4B2A6 + #8C7A64 | 36 | hull |
| Lantern_L | wall lantern left of entry with backplate, 4 frame bars + mullion, top hood and inset warm lens panes | 0.26 × 0.40 × 0.26 | -4, 2.92, -4.09 | #E8A43A warm lens paint + #43332A frame | 96 | hull |
| Lantern_R | wall lantern right of entry with backplate, 4 frame bars + mullion, top hood and inset warm lens panes | 0.26 × 0.40 × 0.26 | 0, 2.92, -4.09 | #E8A43A warm lens paint + #43332A frame | 96 | hull |
| Plaque | blank stone name plaque with raised stone border around the blank face | 2.4 × 0.45 × 0.20 | -2, 4.075, -4.10 | #D6C3A3 blank + #A8946F edge | 60 | hull |
| Win_Front_L | barred front window with recessed glass, raised frame, mullions, stone sill and 3+1 iron bars | 1.2 × 1.7 × 0.16 | -5.6, 2.4, -4.08 | #3B4A5A sepia glass + #43332A bars + #D6C3A3 stone sill | 132 | hull |
| Win_Front_R | barred front window with recessed glass, raised frame, mullions, stone sill and 3+1 iron bars | 1.2 × 1.7 × 0.16 | 1.6, 2.4, -4.08 | #3B4A5A sepia glass + #43332A bars + #D6C3A3 stone sill | 132 | hull |
| Win_Side | barred side window with recessed glass, raised frame, mullions, stone sill and 3+1 iron bars | 0.16 × 1.5 × 1.1 | -7.58, 2.4, 0 | #3B4A5A sepia glass + #43332A bars + #D6C3A3 stone sill | 132 | hull |
| Win_Back | back window with recessed glass, raised frame, mullions and stone sill | 1 × 1.3 × 0.16 | -2, 2.4, 4.08 | #3B4A5A glass + #D6C3A3 trim | 84 | hull |
| Back_Door | green back service door with raised stiles/rails, two blank raised panel slabs and a 3D handle bar on the left | 1 × 2.2 × 0.27 | 1.2, 1.75, 4.135 | #4E5434 + #6E7048 + #C9AA56 handle | 132 | hull |
| Back_Step | concrete back door step with 0.03 m tread nosing and riser relief | 1.4 × 0.5 × 0.5 | 1.2, 0.4, 4.3 | #B4B2A6 + #8C7A64 | 36 | hull |
| Canopy | drive-through metal canopy with raised standing-seam ribs, timber fascia boards, drip edge and 2 brackets | 4.2 × 0.35 × 7 | 5.6, 3.35, 0 | #8B939C + #56606A + #6A5040 timber fascia | 156 | hull |
| Canopy_Column_1 | stone canopy column with 9-sided shaft, square base plinth and square capital | 0.6 × 3.05 × 0.6 | 7, 1.675, -2.8 | #D6C3A3 + #A8946F | 114 | hull |
| Canopy_Column_2 | stone canopy column with 9-sided shaft, square base plinth and square capital | 0.6 × 3.05 × 0.6 | 7, 1.675, 2.8 | #D6C3A3 + #A8946F | 114 | hull |
| Bush_L | weed clump at left front, 5 overlapping faceted lobes | 1.2 × 0.7 × 1.4 | -6.7, 0.5, -4.2 | #5A7830 + #384820 + #7C9648 | 100 | hull |
| Bush_R | weed clump at right front, 5 overlapping faceted lobes | 1.2 × 0.7 × 1.2 | 6.6, 0.5, -4.3 | #5A7830 + #384820 + #7C9648 | 100 | hull |

## Ink (all hulled parts, class thickness 0.03 m)

- **Ink mesh:** `Vault_ink`
- Solidify 0.03 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Class ink thickness from `models/STYLE_BLENDER.md` (building = 0.03 m).
- **Hull manifest:** 25 hull, 0 detail parts (25 rows). Hull: Ground_Slab, Foundation, Body, Roof, Chimney_L, Chimney_R, Entry_Surround, Door, Step_1, Step_2, Step_3, Lantern_L, Lantern_R, Plaque, Win_Front_L, Win_Front_R, Win_Side, Win_Back, Back_Door, Back_Step, Canopy, Canopy_Column_1, Canopy_Column_2, Bush_L, Bush_R. Detail: none.
- Hull rule: every `hull` row has min dimension ≥ 0.064 m (2 × 0.03 m ink + 0.004 m painted core). `detail` rows are only sub-threshold small parts (max dimension ≤ 0.20 m) left as painted detail on their carrier.
- Ink material `ink`: base #2A1C14, roughness 1.0, metallic 0, specular 0, emission 0, alpha 1, backface culling ON, no `COLOR_0`. Paint `Col` (Byte Color, Face Corner) holds the 3 value steps: light (1.00, 1.00, 1.00) for d ≥ 0.20, mid (0.80, 0.75, 0.68) for -0.25 ≤ d < 0.20, dark (0.56, 0.46, 0.38) for d < -0.25, d = dot(face normal, normalize(0.4, 0.5, 0.75)).
- Painted material `mat_bank-the-vault`: one 1024 px sRGB hand-painted atlas (2–3 flat value steps, hard brush edges, crisp seams, joints and fastener marks, no hatching), roughness 0.95, metallic 0, specular 0.10, doubleSided true, atlas multiplied by paint `Col`, no other maps. Ink growth cap 0.030 m (gate 0.045 m), ink top clamped at 5.630 m; UVs aspect-fit per face except Roof (uniform world UVs, 2x ping-pong across the 11 m width, same px/m in u and v, seams at 16ths aligned with every 2nd rib).

## Collision and use

- Collision box: x -7.7..7.7, y 0..5.6, z -5..5 m — matches Bounds and part-table AABB.
- Game collision: footprint rect 15.4 × 10.0 m from the placement row (`collide: true`); mesh stays inside it.
- Player use: bank landmark / vault POI; entrance faces -Z, drive-through canopy and lane on +X, back service door on +Z.

## Sheet traps

- No readable lettering: 'THE VAULT' on the plaque and doors is sheet chrome; plaque and door panels are blank. No '$' sign, no bank logo, no opening-hours text.
- Sheet shows a separate open vault door, combination dial and interior detail: this is the exterior building model only. No vault door geometry; if a loot/barricade interaction is needed it is game-side.
- Class ink is 0.030 m: every hulled part is at least 0.064 m thick (roof vent 0.14 m, plaque 0.20 m, window rows 0.16 m, doors 0.27 m, lanterns 0.26 m, canopy columns 0.6 m, chimneys 0.8 m).
- Canopy is supported: canopy touches the body +X wall (x 3.5) and column tops y 3.2 (overlap canopy 3.175..3.525); columns stand on slab top y 0.15; 3.175 m underside clearance matches the sheet's 3.2 m.
- Steps stack y 0.15..0.35..0.55..0.75; upper step meets the door bottom y 0.75; back step y 0.15..0.65 meets the back door bottom y 0.65; chimneys run from ground y 0 to y 5.6 through the roof (not floating on the roof).
- Roof is mid sage-grey metal (#8B939C / #56606A, 3 clean value bands + clip marks, no rust blotches, not near-black); window glass is sepia paint, bars are paint, lantern lenses are warm paint with no emission; ivy/moss is paint, bushes sit on the slab.

## Done when

- [ ] Bounds: x -7.7..7.7, y 0..5.6, z -5..5 m
- [ ] Collision box matches Bounds: x -7.7..7.7, y 0..5.6, z -5..5 m
- [ ] Budget: paint tris 2968 / cap 6000; ink tris 2968; total 5936 / cap 20000; draws 2 / max 3; materials 2 / max 2; atlas 1024 px; GLB < 1536 KB
- [ ] Hull manifest: 25 hull, 0 detail parts (see Ink)

<!-- fixpass4-bank-the-vault-roof -->

## doors fix round 1 (fixpass5)

- Door-region tiles repainted clean (Entry_Surround, Door, Step_1..3, Lantern_L/R, Plaque, Back_Door, Back_Step): 3 flat value bands, crisp joints/panel borders, no hatch, wear, cracks, blobs or ellipses; plaque face stays blank (no lettering). Raised geometry: Door raised outer stiles/rails, two blank raised panel slabs, 3D handle bar on the right; Entry_Surround raised side pilasters and lintel (door recessed 0.04 m behind the pilaster faces); Plaque raised stone border around the blank face; Lantern_L/R wall backplate, 4 frame bars + mullion, top hood and inset warm lens panes (no emission); Back_Door raised stiles/rails, two blank panel slabs, 3D handle bar on the left; Step_1..3 and Back_Step 0.03 m tread nosing and riser relief within the same AABB. Ink cap lowered to 0.030 m. Counts: paint 3944, ink 3944, total 7888 (under 6000 paint cap).

<!-- fixpass5-bank-the-vault-doors -->

## walls fix round 1 (fixpass6)

- Wall-region tiles repainted clean (Body, Foundation, Win_Front_L/R, Win_Side, Win_Back, Canopy, Canopy_Column_1/2, Bush_L/R): 3 clean value bands, crisp joints/panels/leaves, no hatch, wear, cracks, blobs, ellipses, glare, rust or leaf smears; PIL luma floor 45 kept.
- Raised geometry, all inside the same part AABBs and contacts: Body compound boxes replace the rib rings (recessed wall field with raised plinth, cornice, corner pilasters and belt course); Foundation adds a 0.04 m proud water-table ledge; windows have recessed glass, raised frame and mullions, raised stone sill and raised 3+1 iron bars on the three barred windows; Canopy has 7 raised standing-seam ribs at k/8 aligned to the painted seams, timber fascia boards on both edges, drip edge and 2 brackets (column overlap 0.025 m kept); canopy columns merge the 9-sided shaft with a square base plinth and square capital; bushes merge 5 overlapping faceted pent-prism lobes.
- Counts: paint 3040, ink 3040, total 6080 (under 6000 paint cap).

<!-- fixpass6-bank-the-vault-walls -->

## ground fix round 1 (fixpass7)

- Ground_Slab rebuilt as a flat slab 15.4 × 0.15 × 10 at (0, 0.075, 0) (bottom y 0, top y 0.15 over the whole footprint; rib-ring prism removed) plus raised detail: concrete curbs 0.15 m wide (top y 0.22) along the front edge (entry kept clear x -3.8..-0.2) and +X edge; 0.04 m gravel apron strips around the foundation base; concrete step pad under Step_1; 4 low faceted weed clumps at corners/joints. AABB y 0..0.23 at (0, 0.115, 0). Foundation, Step_1, Back_Step, canopy columns and bushes still sit on flat top y 0.15.
- Ground_Slab tile repainted clean: 3 clean value bands, crisp 6 x 4 joint grid, clean curb border and edge gravel strip, 5 angular gravel patches, 5 crisp angular leaf weed clumps, panel tone variation; no ellipses, hatching, wear or cracks. PIL luma floor 45 kept.
- Counts: paint 2968, ink 2968, total 5936 (under 6000 paint cap).

<!-- fixpass7-bank-the-vault-ground -->
<!-- fixpass1-bank-the-vault-spec -->

## roof region rebuild (stage 1, base `97863056`, branch `model/bank-the-vault`)

- Roof region BV-01..BV-12 rebuilt fresh to the new bar (ledger `docs/audits/bank-the-vault-ledger.md`), live in Blender stages 0-4. Old pass roof rows above are superseded.
- Stage 1 parts (15): Ground_Slab, Foundation, Body, Roof, Roof_Seams, Chimney_R, Chimney_Cap, Chimney_Pot, Canopy, Canopy_Seams, Canopy_Fascia, Canopy_Bracket_1, Canopy_Bracket_2, Canopy_Column_1, Canopy_Column_2.
- Bounds x -7.70..+7.70, y 0..5.60, z -5.00..+5.00. Body centre x +2.00; canopy on -X; chimney at x +5.20, z +1.60, top 5.60.
- Paint 1,060 tris, ink 1,060 tris, total 2,120; 2 materials, 2 draws; GLB 197,788 B < 1.2 MB; ink `#2A1C14`, growth <= 0.0212 m on bounds (max displacement 0.0300 m).
- Atlas 1024 sRGB, 11 tiles; atlas L min 59.6, mean 108.57; Roof tile L min 71.7, mean 124.81, 3 bands + ordered hatch on the dark band only.
- Open: placement row `bank-the-vault` in `data/game/building_overrides.json` (code lane) for E3/E6 and the G9 night gate; remaining regions (doors, walls, ground) are not built in this stage. See `models/README.md` bank section for full measured numbers.
