# school-gym-the-gym

- **Ref:** `refs/roger-school-gym-the-gym-ref-sheet.webp` (The Gym school sheet, Drive Refs; 64'-0" × 28'-0" = 19.5 × 8.5 m, eaves 22'-6", ridge 28'-0"); old planned id `high-school` in `concept_art/MODEL_LIST.md`. **Id:** `school-gym-the-gym` — not wired: needs a placement row in `data/game/building_overrides.json` (see below). **File:** `models/school-gym-the-gym/school-gym-the-gym.glb`.
- **One line:** The Gym: small-town Alabama red-brick school gymnasium with sage-grey arched barrel roof and gable vent, projecting brick entry bay with stone pediment, blank name tablet, green double doors with warm wall lanterns, three stone steps, five tall arched windows on each long side, green back exit door and small back window, weeds on an asphalt apron with painted court lines.
- **Class:** building
- **Ink thickness:** 0.03 m
- **Size (W × D × H):** 9 × 21.2 × 8.55 m
- **Bounds (x, y, z):** x -4.5..4.5, y 0..8.55, z -10.6..10.6 m
- **Collision box:** x -4.5..4.5, y 0..8.55, z -10.6..10.6 m

## Size, grid, origin

- W × D × H: 9 × 21.2 × 8.55 m (header = part-table bounds = collision box = Done-when bounds).
- Sheet dimensions: 64'-0" × 28'-0" = 19.5 × 8.5 m body, eaves 22'-6" (6.85 m), ridge 28'-0" (8.55 m). Header 9 × 21.2 m includes the concrete apron, front steps and back margin; body is 8.1 × 18.4 m.
- Barrel roof ridge runs along Z: front entry on -Z, back exit on +Z, five arched windows near each long side (±X) at x ±4.11. Entry steps reach z -10.6, slab reaches z +10.6.
- Origin: ground centre of the apron footprint, front -Z (+Y up; Blender front +Y). Root node `school-gym-the-gym`. Entry doors, pediment and steps face -Z.
- **Mesh nodes (2 draws):** `Gym_Paint`, `Gym_ink`. Node contract: root `school-gym-the-gym`, paint mesh `Gym_Paint`, ink mesh `Gym_ink`; door nodes `Door_Leaf_L`, `Door_Leaf_R`, `Door_Lantern_L`, `Door_Lantern_R`, `Back_Door`; window nodes `Win_PosX_1..5`, `Win_NegX_1..5`, `Back_Window`. No game code reads gym nodes yet; keep these names.
- Game placement: not wired. Existing slot `high-school` (Lauderdale County High School, footprint `[126, 52]`) is the whole school campus; the sheet id is `school-gym-the-gym`, so the code lane adds a `building_overrides.json` row for `school-gym-the-gym` (footprint `[9, 21.2]`, clear `[0, 0]`, pad 0, old null, collide true). Keep out of `MODEL_IDS`.

## Parts (painted mesh `Gym_Paint`, one atlas `mat_school-gym-the-gym`, 1024 px; hull rule in Ink)

### Gym_Paint

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| Ground_Slab | asphalt court apron and weeds slab | 9 × 0.15 × 21.2 | 0, 0.075, 0 | #7A756C asphalt + #D6C3A3 faded court lines + #56606A cracks + #6E7048 weeds | 340 | hull |
| Foundation | stone foundation course | 8.3 × 0.5 × 18.8 | 0, 0.4, 0.2 | #8C7A64 + #6A5040 damp band | 150 | hull |
| Body | red-brick gymnasium box | 8.1 × 6.2 × 18.4 | 0, 3.75, 0.2 | #984436 + #6A2E25 brick courses + #B8664F worn + #D6C3A3 stone base paint | 780 | hull |
| Roof | sage-grey arched barrel roof | 8.9 × 1.7 × 19.2 | 0, 7.7, 0.2 | #8B939C + #6E7048 sage + #56606A seams + #A6512A rust streaks | 640 | hull |
| Entry_Block | projecting brick entry bay | 4.6 × 4.8 × 0.6 | 0, 3.05, -9.3 | #984436 + #6A2E25 + #D6C3A3 stone trim | 260 | hull |
| Entry_Pediment | stone entry pediment | 5.2 × 0.5 × 1 | 0, 5.7, -9.3 | #D6C3A3 + #A8946F + #984436 shadow | 150 | hull |
| Door_Leaf_L | green gym double door leaf | 1.1 × 2.6 × 0.16 | -0.58, 2.05, -9.64 | #4E5434 + #6E7048 panels + #3B4A5A glass panes + #C9AA56 handle paint | 150 | hull |
| Door_Leaf_R | green gym double door leaf | 1.1 × 2.6 × 0.16 | 0.58, 2.05, -9.64 | #4E5434 + #6E7048 panels + #3B4A5A glass panes + #C9AA56 handle paint | 150 | hull |
| Step_1 | entry step lower | 3.6 × 0.2 × 0.8 | 0, 0.25, -10.2 | #B4B2A6 + #8C7A64 | 60 | hull |
| Step_2 | entry step middle | 3.4 × 0.2 × 0.6 | 0, 0.45, -9.9 | #B4B2A6 + #8C7A64 | 60 | hull |
| Step_3 | entry step upper | 3.2 × 0.2 × 0.5 | 0, 0.65, -9.75 | #B4B2A6 + #8C7A64 | 60 | hull |
| Door_Lantern_L | wall lantern left of doors | 0.2 × 0.32 × 0.16 | -2, 3, -9.64 | #D6C3A3 warm lens paint + #43332A frame | 50 | hull |
| Door_Lantern_R | wall lantern right of doors | 0.2 × 0.32 × 0.16 | 2, 3, -9.64 | #D6C3A3 warm lens paint + #43332A frame | 50 | hull |
| Name_Tablet | blank stone name tablet | 2.6 × 0.5 × 0.12 | 0, 3.75, -9.62 | #D6C3A3 blank + #A8946F edge | 44 | hull |
| Win_PosX_1 | tall arched window, sepia glass + stone arch | 0.18 × 2.6 × 1.1 | 4.11, 3.4, -6 | #3B4A5A glass + #D6C3A3 arch + #A8946F sill | 120 | hull |
| Win_PosX_2 | tall arched window, sepia glass + stone arch | 0.18 × 2.6 × 1.1 | 4.11, 3.4, -3 | #3B4A5A glass + #D6C3A3 arch + #A8946F sill | 120 | hull |
| Win_PosX_3 | tall arched window, sepia glass + stone arch | 0.18 × 2.6 × 1.1 | 4.11, 3.4, 0 | #3B4A5A glass + #D6C3A3 arch + #A8946F sill | 120 | hull |
| Win_PosX_4 | tall arched window, sepia glass + stone arch | 0.18 × 2.6 × 1.1 | 4.11, 3.4, 3 | #3B4A5A glass + #D6C3A3 arch + #A8946F sill | 120 | hull |
| Win_PosX_5 | tall arched window, sepia glass + stone arch | 0.18 × 2.6 × 1.1 | 4.11, 3.4, 6 | #3B4A5A glass + #D6C3A3 arch + #A8946F sill | 120 | hull |
| Win_NegX_1 | tall arched window, sepia glass + stone arch | 0.18 × 2.6 × 1.1 | -4.11, 3.4, -6 | #3B4A5A glass + #D6C3A3 arch + #A8946F sill | 120 | hull |
| Win_NegX_2 | tall arched window, sepia glass + stone arch | 0.18 × 2.6 × 1.1 | -4.11, 3.4, -3 | #3B4A5A glass + #D6C3A3 arch + #A8946F sill | 120 | hull |
| Win_NegX_3 | tall arched window, sepia glass + stone arch | 0.18 × 2.6 × 1.1 | -4.11, 3.4, 0 | #3B4A5A glass + #D6C3A3 arch + #A8946F sill | 120 | hull |
| Win_NegX_4 | tall arched window, sepia glass + stone arch | 0.18 × 2.6 × 1.1 | -4.11, 3.4, 3 | #3B4A5A glass + #D6C3A3 arch + #A8946F sill | 120 | hull |
| Win_NegX_5 | tall arched window, sepia glass + stone arch | 0.18 × 2.6 × 1.1 | -4.11, 3.4, 6 | #3B4A5A glass + #D6C3A3 arch + #A8946F sill | 120 | hull |
| Back_Door | green back exit door | 1.1 × 2.75 × 0.16 | 2.2, 1.525, 9.43 | #4E5434 + #6E7048 + #C9AA56 handle paint | 100 | hull |
| Back_Window | back small window, sepia glass | 1.2 × 1.6 × 0.16 | -2.2, 2.4, 9.43 | #3B4A5A glass + #D6C3A3 trim | 100 | hull |
| Gable_Vent | gable louver vent | 1 × 0.8 × 0.14 | 0, 6.3, -9.06 | #D6C3A3 frame + #43332A slat paint | 70 | hull |
| Weed_Front | weed clump at front corner | 0.8 × 0.5 × 1 | -3.8, 0.4, -9.7 | #5A7830 + #384820 + #7C9648 | 120 | hull |
| Weed_Rear | weed clump at rear corner | 0.8 × 0.5 × 1 | 3.8, 0.4, 10.1 | #5A7830 + #384820 + #7C9648 | 120 | hull |

## Ink (all hulled parts, class thickness 0.03 m)

- **Ink mesh:** `Gym_ink`
- Solidify 0.03 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Class ink thickness from `models/STYLE_BLENDER.md` (building = 0.03 m).
- **Hull manifest:** 29 hull, 0 detail parts (29 rows). Hull: Ground_Slab, Foundation, Body, Roof, Entry_Block, Entry_Pediment, Door_Leaf_L, Door_Leaf_R, Step_1, Step_2, Step_3, Door_Lantern_L, Door_Lantern_R, Name_Tablet, Win_PosX_1, Win_PosX_2, Win_PosX_3, Win_PosX_4, Win_PosX_5, Win_NegX_1, Win_NegX_2, Win_NegX_3, Win_NegX_4, Win_NegX_5, Back_Door, Back_Window, Gable_Vent, Weed_Front, Weed_Rear. Detail: none.
- Hull rule: every `hull` row has min dimension ≥ 0.064 m (2 × 0.03 m ink + 0.004 m painted core). `detail` rows are only sub-threshold small parts (max dimension ≤ 0.20 m) left as painted detail on their carrier.
- Ink material `ink`: base #2A1C14, roughness 1.0, metallic 0, specular 0, emission 0, alpha 1, backface culling ON, no `COLOR_0`. Paint `Col` (Byte Color, Face Corner) holds the 3 value steps: light (1.00, 1.00, 1.00) for d ≥ 0.20, mid (0.80, 0.75, 0.68) for -0.25 ≤ d < 0.20, dark (0.56, 0.46, 0.38) for d < -0.25, d = dot(face normal, normalize(0.4, 0.5, 0.75)).
- Painted material `mat_school-gym-the-gym`: one 1024 px sRGB hand-painted atlas (2–3 flat value steps, hard brush edges, ink hatching on the dark step), roughness 0.95, metallic 0, specular 0.10, doubleSided true, atlas multiplied by paint `Col`, no other maps. Ink growth cap 0.045 m, ink top clamped at 8.580 m; UVs aspect-fit per face.

## Collision and use

- Collision box: x -4.5..4.5, y 0..8.55, z -10.6..10.6 m — matches Bounds and part-table AABB.
- Game collision: footprint rect 9.0 × 21.2 m from the placement row (`collide: true`); mesh stays inside it.
- Player use: school gymnasium landmark / indoor court POI; entry bay faces -Z, long window walls on ±X, back exit on +Z.

## Sheet traps

- No lettering, school name, mascot, logo or banner: the stone name tablet and doors are blank; the sheet banner is omitted. No readable text on the court apron (faded line paint only).
- Sheet shows the outdoor basketball hoop, court markings and surrounding grass: the hoop is outside the 9 × 21.2 m model footprint and is omitted; court markings are painted on the apron.
- Class ink is 0.030 m: every hulled part is at least 0.064 m thick (roof vent 0.14 m, window rows 0.16 m, doors 0.16 m, tablet 0.12 m, lanterns 0.16 m, steps 0.2 m).
- Barrel roof is sage-grey (#8B939C / #6E7048 / #56606A with rust streaks), mid-value, not near-black; windows are sepia painted glass, not transparent planes; lantern lenses are warm paint, no emission.
- Entry pediment sits on the entry block top y 5.45; tablet touches the entry face; doors sit on step 3 top y 0.75 and overlap the entry bay; windows overlap the brick wall by 3 cm; back door/window overlap the back wall; gable vent touches the front wall above the pediment; weeds sit on the apron at y 0.15; steps stack y 0.15..0.75.

## Done when

- [ ] Bounds: x -4.5..4.5, y 0..8.55, z -10.6..10.6 m
- [ ] Collision box matches Bounds: x -4.5..4.5, y 0..8.55, z -10.6..10.6 m
- [ ] Budget: paint tris 4654 / cap 6000; ink tris 4654; total 9308 / cap 20000; draws 2 / max 3; materials 2 / max 2; atlas 1024 px; GLB < 1536 KB
- [ ] Hull manifest: 29 hull, 0 detail parts (see Ink)

<!-- fixpass1-school-gym-the-gym-spec -->

## roof fix round 1 (SG4)

- roof tiles repainted clean: 3 flat value bands, crisp seams/joints and fastener marks; hatch, blobs, wear, ellipses and cracks removed. Raised geometry: Gable_Vent moved to z -9.10 (proud 0.17 m, overlaps front wall 0.03 m). Counts unchanged: paint 4654, ink 4654, total 9308.

<!-- SG4-spec -->

## doors fix round 1 (SG5)

- doors tiles repainted clean: 3 flat value bands, crisp seams/joints and fastener marks; hatch, blobs, wear, ellipses and cracks removed. Raised geometry: door leaves and lanterns 0.20 m deep at z -9.68 (proud 0.18 m, overlap 0.02 m); tablet 0.16 m deep at z -9.66; back door 0.20 m deep at z 9.48 (overlap 0.02 m). Counts unchanged: paint 4654, ink 4654, total 9308.

<!-- SG5-spec -->

## walls fix round 1 (SG6)

- walls tiles repainted clean: 3 flat value bands, crisp seams/joints and fastener marks; hatch, blobs, wear, ellipses and cracks removed. Raised geometry: side windows moved to x +-4.13 (proud 0.17 m, overlap 0.01 m); back window moved to z 9.45 (overlap 0.03 m). Counts unchanged: paint 4654, ink 4654, total 9308.

<!-- SG6-spec -->

## ground fix round 1 (SG7)

- ground tiles repainted clean: 3 flat value bands, crisp seams/joints and fastener marks; hatch, blobs, wear, ellipses and cracks removed. Raised geometry: weeds overlap the foundation corners by 0.02 m (Weed_Front z -9.68, Weed_Rear z 10.08); steps stay stacked on the apron. Counts unchanged: paint 4654, ink 4654, total 9308.

<!-- SG7-spec -->
