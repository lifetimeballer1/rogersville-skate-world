# rider-a-slate

- **Ref:** `player_sheet.webp` (SURVIVAL GAME — PLAYER MODEL — COURIER / SKATEBOARD, DEV REFERENCE SHEET v1.2). **Id:** `rider-a-slate` (`MODEL_IDS.riders.A = 'rider-a-slate'`; the player's courier). Replacement for the existing `models/rider-a-slate/rider-a-slate.glb` (same id, nodes, rig and clip names).
- **One line:** The courier / skateboard player: young rider in trucker cap, cream jacket with rust panels, sage backpack with rolled blanket, chest radio, denim jeans, cream/rust sneakers and fingerless gloves.
- **Class:** hero
- **Ink thickness:** 0.012 m
- **Size (W × D × H):** 1.751 × 0.592 × 1.80 m
- **Bounds (x, y, z):** x -0.875..0.875, y 0.00..1.80, z -0.22..0.372 m
- **Collision box:** x -0.875..0.875, y 0.00..1.80, z -0.22..0.372 m
- **Waiver:** 5 draws / 2 materials: Body + 3 removable gear meshes (`RiderASlate_Gear_Cap`, `RiderASlate_Gear_Backpack` with blanket roll, `RiderASlate_Gear_Radio`) + one merged ink mesh, all paint on one atlas material. Draw count matches the existing file's 5 draws; needs the same gear-node/README waiver note as the existing rider (outside this PR's files).

## Size, grid, origin

- W × D × H: 1.751 × 0.592 × 1.80 m (header = part-table bounds = collision box = Done-when bounds).
- Height: **1.75 m** to top of head; cap top is 1.80 m (≤ 1.81 m cap; header H is the cap top). **T-pose arm span = 1.75 m** (fingertips at x ±0.875, arms straight out along X at shoulder height y 1.38 m). Body depth 0.28 m; pack and webbing reach z +0.372; cap brim reaches z -0.22; feet at y 0.
- Origin: ground centre between the feet, front -Z (+Y up; Blender front +Y). Root node `RiderASlate_Root`. Table positions are model-space T-pose rest metres.
- **Mesh nodes (5 draws):** `RiderASlate_Body`, `RiderASlate_Gear_Cap`, `RiderASlate_Gear_Backpack`, `RiderASlate_Gear_Radio`, `RiderASlate_ink`; no `Gear_Satchel`/`Gear_Watch`/`Gear_Blanket` nodes (the blanket roll lives in `RiderASlate_Gear_Backpack`).
- **Rig (exact, same as the existing file):** skin `RiderASlate_Armature`, 19 bones — `hips, spine, chest, neck, head, shoulder.L, shoulder.R, upper_arm.L, upper_arm.R, lower_arm.L, lower_arm.R, hand.L, hand.R, upper_leg.L, upper_leg.R, lower_leg.L, lower_leg.R, foot.L, foot.R`. `.L` = -X, `.R` = +X. No other bones; no IK/constraints exported.
- **Clips (exact 17 names):** `Idle, Walk, SkatePush, SkateCruise, Ollie, Brake, Fall, BikePedal, Sit, CarDrive, SkateGlide, SkateOllie, Bail, IdleLook, EmoteWave, Point, Victory`. The 12 names in `MODEL_PACK.riderClips` are a subset of the 17; the legacy alias pairs must both exist with identical motion: `SkateCruise` = `SkateGlide`, `Ollie` = `SkateOllie`, `Fall` = `Bail`. `IdleLook` is a subtle head/weight look loop (≥ 3 s). `CarDrive`, `BikePedal`, `Sit` must be seated/riding loops — the game's seat offsets: sedan hip (-0.35, 0.52, -0.35), pickup hip (-0.38, 0.78, -1.03), bike saddle (0, 0.97, +0.30), so the hip bone in each clip sits at the clip's local rest with no extra root offset.

## Parts (painted meshes `RiderASlate_Body`, `RiderASlate_Gear_Cap`, `RiderASlate_Gear_Backpack`, `RiderASlate_Gear_Radio`, one atlas `mat_rider-a-slate`, 1024 px; hull rule in Ink)

### RiderASlate_Body

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Bone weight | Colour | Tris | Hull |
|---|---|---|---|---|---|---|---|
| Head | sphere-ish low-poly, 2 loops | 0.17 × 0.2 × 0.19 | 0, 1.65, -0.02 | head | #C99A72 skin, eyes #2E2E2C paint, mouth #8B5A44 paint | 320 | hull |
| Hair | 5 low-poly caps | 0.19 × 0.1 × 0.2 | 0, 1.7, -0.03 | head | #3B2E24 | 120 | hull |
| Neck | cylinder Ø 0.10 × 0.09 | 0.1 × 0.09 × 0.1 | 0, 1.505, 0 | neck | #C99A72 | 48 | hull |
| Torso_Shirt | box-ish, open jacket front | 0.34 × 0.42 × 0.16 | 0, 1.27, -0.04 | spine 0.4, chest 0.6 | #E8DFC8 cream tee | 260 | hull |
| Jacket_Body | box shell, open front | 0.42 × 0.46 × 0.2 | 0, 1.27, 0.04 | spine 0.4, chest 0.6 | #E8DFC8 with #C05A32 shoulder/panel paint | 400 | hull |
| Jacket_Collar | box | 0.24 × 0.07 × 0.12 | 0, 1.51, 0.02 | chest | #C05A32 | 32 | hull |
| Jacket_Rust_Panel_L | box, front panel | 0.08 × 0.16 × 0.028 | -0.13, 1.18, -0.126 | spine | #C05A32 | 32 | hull |
| Jacket_Rust_Panel_R | box, front panel | 0.08 × 0.16 × 0.028 | 0.13, 1.18, -0.126 | spine | #C05A32 | 32 | hull |
| Sleeve_Upper_L | tapered sleeve, T-pose along X | 0.31 × 0.11 × 0.12 | -0.365, 1.38, 0 | upper_arm.L | #E8DFC8, rust stripe #C05A32 paint | 120 | hull |
| Sleeve_Upper_R | tapered sleeve, T-pose along X | 0.31 × 0.11 × 0.12 | 0.365, 1.38, 0 | upper_arm.R | #E8DFC8, rust stripe #C05A32 paint | 120 | hull |
| Sleeve_Fore_L | tapered sleeve + cuff, T-pose along X | 0.24 × 0.1 × 0.11 | -0.64, 1.38, 0 | lower_arm.L | #E8DFC8, cuff #C05A32 | 120 | hull |
| Sleeve_Fore_R | tapered sleeve + cuff, T-pose along X | 0.24 × 0.1 × 0.11 | 0.64, 1.38, 0 | lower_arm.R | #E8DFC8, cuff #C05A32 | 120 | hull |
| Glove_L | fingerless glove + finger stubs, T-pose | 0.115 × 0.085 × 0.06 | -0.818, 1.38, 0 | hand.L | #2E2E2C, fingers #C99A72 | 200 | hull |
| Glove_R | fingerless glove + finger stubs, T-pose | 0.115 × 0.085 × 0.06 | 0.818, 1.38, 0 | hand.R | #2E2E2C, fingers #C99A72 | 200 | hull |
| Jeans_Waist | box | 0.34 × 0.16 × 0.21 | 0, 0.99, 0 | hips | #5B6B7A | 160 | hull |
| Jeans_Thigh_L | tapered box | 0.15 × 0.44 × 0.17 | -0.095, 0.72, 0 | upper_leg.L | #5B6B7A, knee patch #7A8565 paint | 150 | hull |
| Jeans_Thigh_R | tapered box | 0.15 × 0.44 × 0.17 | 0.095, 0.72, 0 | upper_leg.R | #5B6B7A, knee patch #7A8565 paint | 150 | hull |
| Jeans_Shin_L | tapered box | 0.12 × 0.4 × 0.14 | -0.095, 0.3, 0 | lower_leg.L | #5B6B7A | 150 | hull |
| Jeans_Shin_R | tapered box | 0.12 × 0.4 × 0.14 | 0.095, 0.3, 0 | lower_leg.R | #5B6B7A | 150 | hull |
| Sneaker_L | box + toe box | 0.11 × 0.12 × 0.27 | -0.095, 0.06, -0.03 | foot.L | #F2EDE0 with #C05A32 panels, sole #2E2E2C | 200 | hull |
| Sneaker_R | box + toe box | 0.11 × 0.12 × 0.27 | 0.095, 0.06, -0.03 | foot.R | #F2EDE0 with #C05A32 panels, sole #2E2E2C | 200 | hull |

### RiderASlate_Gear_Cap

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Bone weight | Colour | Tris | Hull |
|---|---|---|---|---|---|---|---|
| Cap_Crown | box-ish low dome | 0.19 × 0.09 × 0.2 | 0, 1.755, -0.03 | head | #7A8565 with #C05A32 front panel paint | 120 | hull |
| Cap_Brim | brim, thick | 0.17 × 0.028 × 0.1 | 0, 1.72, -0.17 | head | #5B6650 | 32 | hull |

### RiderASlate_Gear_Backpack

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Bone weight | Colour | Tris | Hull |
|---|---|---|---|---|---|---|---|
| Pack_Body | rounded box | 0.32 × 0.4 × 0.18 | 0, 1.28, 0.22 | chest 0.7, spine 0.3 | #7A8565 | 260 | hull |
| Pack_Pocket | box | 0.24 × 0.18 × 0.06 | 0, 1.2, 0.32 | chest | #6B7658 | 60 | hull |
| Pack_Webbing | box strap | 0.05 × 0.3 × 0.032 | 0, 1.28, 0.356 | chest | #8B6E4E | 48 | hull |
| Pack_Straps_L | box over shoulder | 0.05 × 0.04 × 0.34 | -0.12, 1.4, 0.06 | chest | #C05A32 | 32 | hull |
| Pack_Straps_R | box over shoulder | 0.05 × 0.04 × 0.34 | 0.12, 1.4, 0.06 | chest | #C05A32 | 32 | hull |
| Blanket_Roll | rolled blanket, 12-sided, axis X | 0.36 × 0.11 × 0.11 | 0, 1.05, 0.22 | chest | #E8DFC8 with #8B6E4E ties paint | 72 | hull |

### RiderASlate_Gear_Radio

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Bone weight | Colour | Tris | Hull |
|---|---|---|---|---|---|---|---|
| Radio_Body | box | 0.07 × 0.13 × 0.04 | -0.13, 1.34, -0.125 | chest | #2E2E2C | 32 | hull |
| Radio_Antenna | box | 0.028 × 0.14 × 0.028 | -0.155, 1.465, -0.125 | chest | #2E2E2C | 16 | hull |
| Radio_Speaker | box grille | 0.04 × 0.05 × 0.012 | -0.13, 1.37, -0.147 | chest | #6B6F6A | 12 | detail |
| Radio_Clip | box belt clip | 0.06 × 0.02 × 0.03 | -0.13, 1.43, -0.12 | chest | #8B6F4E (tan), chest strap #8B6E4E | 16 | detail |

## Ink (all hulled parts, class thickness 0.012 m)

- **Ink mesh:** `RiderASlate_ink`
- Solidify 0.012 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Class ink thickness from `models/STYLE_BLENDER.md` (hero = 0.012 m).
- **Hull manifest:** 31 hull, 2 detail parts (33 rows). Hull: Head, Hair, Neck, Torso_Shirt, Jacket_Body, Jacket_Collar, Jacket_Rust_Panel_L, Jacket_Rust_Panel_R, Sleeve_Upper_L, Sleeve_Upper_R, Sleeve_Fore_L, Sleeve_Fore_R, Glove_L, Glove_R, Jeans_Waist, Jeans_Thigh_L, Jeans_Thigh_R, Jeans_Shin_L, Jeans_Shin_R, Sneaker_L, Sneaker_R, Cap_Crown, Cap_Brim, Pack_Body, Pack_Pocket, Pack_Webbing, Pack_Straps_L, Pack_Straps_R, Blanket_Roll, Radio_Body, Radio_Antenna. Detail: Radio_Speaker, Radio_Clip.
- Hull rule: every `hull` row has min dimension ≥ 0.028 m (2 × 0.012 m ink + 0.004 m painted core). `detail` rows are only sub-threshold small parts (max dimension ≤ 0.20 m) left as painted detail on their carrier.
- Ink material `ink`: base #2A1C14, roughness 0.95, metallic 0, specular 0.10, emission 0, alpha 1. Vertex colour `Col` (Byte Color, Face Corner): light (1.00, 1.00, 1.00) for d ≥ 0.20, mid (0.80, 0.75, 0.68) for -0.25 ≤ d < 0.20, dark (0.56, 0.46, 0.38) for d < -0.25, d = dot(face normal, normalize(0.4, 0.5, 0.75)).
- Painted material `mat_rider-a-slate`: one 1024 px sRGB atlas, roughness 0.95, metallic 0, specular 0.10, no other maps.

## Collision and use

- Collision box: x -0.875..0.875, y 0.00..1.80, z -0.22..0.372 m — matches Bounds and part-table AABB.
- Game collision: rider capsule (radius ≈ 0.30 m, height 1.75 m) from the player controller, not the mesh; T-pose arms are bind-only. Feet at y 0. Hand grip points for held items: right hand at (0.8175, 1.38, 0) in bind, on the `hand.R` bone in animation; the game folds the arms down for gameplay poses.
- Player use: the player's third-person rider in all states (on foot, skateboard, bicycle, car, pickup), plus the cutscene/emote and defence poses. The night raid sheet's "Player defending (baseball bat)" uses this model with `weapon-bat` in `hand.R` — not a second player model.

## Sheet traps

- **Radio side (spec fix, v1.2 sheet):** the four Radio rows above were moved from +X to −X: `.L` is −X and the sheet, the brief and the DETAIL — BACKPACK + RADIO inset all put the radio on the character's LEFT shoulder strap (viewer's right in the front view), antenna over the left shoulder. Bounds, sizes and tri counts are unchanged.
- **Atlas size:** sheet top-right says "UNREAL LOD0 BASE + 2048 MAPS". Game rule: painted atlas ≤ 1024 px. Use 1024.
- "INK-AND-PAINT STYLIZED / UNREAL LOD0 BASE" is engine-neutral sheet chrome; the model goes into the three.js game as plain GLB.
- The sheet's skateboard (bottom, top/bottom graphic) is **not** part of this model: the ride board is `skateboard.glb` and the melee pickup is `weapon-skateboard.glb`. Do not attach a board to the rig.
- **Old brief superseded:** the existing `rider-a-slate.glb` was a different design (satchel, watch, radio, no cap/backpack). This sheet is the owner's current look: trucker cap, sage backpack + rolled blanket, radio on chest strap, fingerless gloves. Gear nodes follow the sheet (`Gear_Cap`, `Gear_Backpack`, `Gear_Blanket`, `Gear_Radio`); drop `Gear_Satchel` and `Gear_Watch`.
- Sheet text ("FRONT T-POSE", "7 HEADS TALL", "T-POSE ARM SPAN = HEIGHT", "DETAIL — BACKPACK + RADIO", palette names) is sheet chrome, never mesh text.
- Face/shoe detail insets are paint references; no geometry for stitches, laces, face features.
- Palette: use the sheet hexes (#E8DFC8 cream, #C05A32 rust, #7A8565 sage, #5B6B7A denim, #2E2E2C charcoal, #F2EDE0 off-white) — they differ slightly from the night raid palette; this sheet wins for the player.
- Arms are in a true T-pose along X (upper arm x 0.21..0.52, forearm x 0.52..0.76, glove x 0.76..0.875) so the 1.75 m arm span matches the height; do not model the arms hanging at the sides.
- Cap crown top is y 1.80 m (old 1.83 m was over the 1.81 m cap); pack webbing ends at z +0.372 (bounds z -0.22..+0.372, not +0.45).
- Radio antenna is 0.028 m thick (hulled); only the 0.012 m speaker grille and 0.02 m belt clip are `detail` rows. The open jacket leaves the tee front visible (no hidden inner torso box).
- Arms are in a true T-pose along X (upper arm x 0.21..0.52, forearm x 0.52..0.76, glove x 0.76..0.875) so the 1.75 m arm span matches the height; do not model the arms hanging at the sides.
- Cap crown top is y 1.80 m (old 1.83 m was over the 1.81 m cap); pack webbing ends at z +0.372 (bounds z -0.22..+0.372, not +0.45).
- Radio antenna is 0.028 m thick (hulled); only the 0.012 m speaker grille and 0.02 m belt clip are `detail` rows. The open jacket leaves the tee front visible (no hidden inner torso box).
- Arms are in a true T-pose along X (upper arm x 0.21..0.52, forearm x 0.52..0.76, glove x 0.76..0.875) so the 1.75 m arm span matches the height; do not model the arms hanging at the sides.
- Cap crown top is y 1.80 m (old 1.83 m was over the 1.81 m cap); pack webbing ends at z +0.372 (bounds z -0.22..+0.372, not +0.45).
- Radio antenna is 0.028 m thick (hulled); only the 0.012 m speaker grille and 0.02 m belt clip are `detail` rows. The open jacket leaves the tee front visible (no hidden inner torso box).
- Arms are in a true T-pose along X (upper arm x 0.21..0.52, forearm x 0.52..0.76, glove x 0.76..0.875) so the 1.75 m arm span matches the height; do not model the arms hanging at the sides.
- Cap crown top is y 1.80 m (old 1.83 m was over the 1.81 m cap); pack webbing ends at z +0.372 (bounds z -0.22..+0.372, not +0.45).
- Radio antenna is 0.028 m thick (hulled); only the 0.012 m speaker grille and 0.02 m belt clip are `detail` rows. The open jacket leaves the tee front visible (no hidden inner torso box).

## Done when

- [ ] Bounds: x -0.875..0.875, y 0.00..1.80, z -0.22..0.372 m
- [ ] Collision box matches Bounds: x -0.875..0.875, y 0.00..1.80, z -0.22..0.372 m
- [ ] Budget: paint tris 4016 / cap 8000; ink tris 3988; total 8004 / cap 16000; draws 5 / max 5; materials 2 / max 2; atlas 1024 px; GLB < 1400 KB
- [ ] Hull manifest: 31 hull, 2 detail parts (see Ink)
- [ ] Nodes exactly: `RiderASlate_Root`, `RiderASlate_Armature` (skin, 19 bones), `RiderASlate_Body`, `RiderASlate_Gear_Cap`, `RiderASlate_Gear_Backpack`, `RiderASlate_Gear_Radio`, `RiderASlate_ink`; no `Gear_Satchel`/`Gear_Watch`/`Gear_Blanket`.
- [ ] Bind pose T-pose; height 1.75 m to head top (cap top 1.80 m ≤ 1.81 m); arm span 1.75 m; feet at y 0; front -Z; 17 clips exist with the exact names above (alias pairs identical: `SkateCruise`=`SkateGlide`, `Ollie`=`SkateOllie`, `Fall`=`Bail`).
- [ ] GLB plain, embedded texture, no Draco/meshopt; `models/_lib/audit_model.py` passes (`rider`/hero class; waiver in header for the existing 5-draw gear layout); game loads `new:rider-a-slate` with no missing-bone/clip warning.
