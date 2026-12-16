# rider-a-slate

- **Ref:** `player_sheet.webp` (SURVIVAL GAME — PLAYER MODEL — COURIER / SKATEBOARD, DEV REFERENCE SHEET v1.2). **Id:** `rider-a-slate` (`MODEL_IDS.riders.A = 'rider-a-slate'`; the player's courier). Replacement for the existing `models/rider-a-slate/rider-a-slate.glb` (same id, nodes, rig and clip names).
- **One line:** The courier / skateboard player: young rider in trucker cap, cream jacket with rust panels, sage backpack with rolled blanket, chest radio, denim jeans, cream/rust sneakers and fingerless gloves.

## Size, rig, origin

- Height: **1.75 m** top of head to ground (and top of cap ≈ 1.80 m); arm span = height ≈ 1.75 m; 7 heads tall. Width (T-pose fingertip to fingertip) 1.75 m; body depth 0.28 m, backpack to 0.45 m. Existing GLB is 0.724 × 0.406 × 1.762 in T-pose bind.
- Origin: ground centre between the feet, front -Z (+Y up; Blender front +Y). Root node `RiderASlate_Root`.
- **Rig (exact, same as the existing file):** skin `RiderASlate_Armature`, 19 bones — `hips, spine, chest, neck, head, shoulder.L, shoulder.R, upper_arm.L, upper_arm.R, lower_arm.L, lower_arm.R, hand.L, hand.R, upper_leg.L, upper_leg.R, lower_leg.L, lower_leg.R, foot.L, foot.R`. `.L` = -X, `.R` = +X. No other bones; no IK/constraints exported.
- **Clips (exact 17 names):** `Idle, Walk, SkatePush, SkateCruise, Ollie, Brake, Fall, BikePedal, Sit, CarDrive, SkateGlide, SkateOllie, Bail, IdleLook, EmoteWave, Point, Victory`. The 12 names in `MODEL_PACK.riderClips` are a subset of the 17; the legacy alias pairs must both exist with identical motion: `SkateCruise` = `SkateGlide`, `Ollie` = `SkateOllie`, `Fall` = `Bail`. `IdleLook` is a subtle head/weight look loop (≥ 3 s). `CarDrive`, `BikePedal`, `Sit` must be seated/riding loops — the game's seat offsets: sedan hip (-0.35, 0.52, -0.35), pickup hip (-0.38, 0.78, -1.03), bike saddle (0, 0.97, +0.30), so the hip bone in each clip sits at the clip's local rest with no extra root offset.
- **Bind pose: T-pose** (arms straight out along ±X, palms down, legs together, looking -Z) per the sheet; the existing GLB is T-pose. Existing nodes: `RiderASlate_Root` → `RiderASlate_Armature` (skin) → `RiderASlate_Body`, `RiderASlate_Gear_Backpack`, `RiderASlate_Gear_Blanket`, `RiderASlate_Gear_Radio`, `RiderASlate_Gear_Cap`, `RiderASlate_ink` (all skinned).

## Parts (painted meshes, one atlas `mat_rider-a-slate`, 1024 px; all skinned to the 19 bones)

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Bone weight | Colour | Tris |
|---|---|---|---|---|---|---|
| **RiderASlate_Body** | | | | | | |
| Head | sphere-ish low-poly | 0.17 × 0.22 × 0.19 | 0, 1.62, -0.02 | head | #C99A72 skin, eyes #2E2E2C paint, mouth #8B5A44 paint | 280 |
| Hair (messy fringe) | 5 caps | 0.19 × 0.10 × 0.20 | 0, 1.69, -0.03 | head | #3B2E24 | 100 |
| Neck | cylinder Ø 0.10 × 0.09 | 0.10 × 0.09 × 0.10 | 0, 1.48, 0 | neck | #C99A72 | 40 |
| Torso_Shirt | box-ish | 0.36 × 0.42 × 0.20 | 0, 1.28, 0 | spine 0.4, chest 0.6 | #E8DFC8 (cream tee) | 200 |
| Jacket_Body | box shell, open front | 0.42 × 0.46 × 0.24 | 0, 1.28, 0.005 | spine 0.4, chest 0.6 | #E8DFC8 with #C05A32 shoulder/panel paint | 320 |
| Jacket_Collar | box | 0.24 × 0.08 × 0.12 | 0, 1.50, 0.02 | chest | #C05A32 | 24 |
| Jacket_Rust_Panel_L/R | box ×2 on front lower | 0.08 × 0.16 × 0.02 | ±0.13, 1.16, -0.125 | spine | #C05A32 | 24 |
| Sleeve_Upper_L/R | tapered box | 0.11 × 0.30 × 0.12 each | ±0.27, 1.38, 0 | upper_arm.L/R | #E8DFC8, rust stripe #C05A32 paint | 96 |
| Sleeve_Fore_L/R | tapered box with cuff | 0.10 × 0.26 × 0.11 each | ±0.27, 1.08, 0 | lower_arm.L/R | #E8DFC8, cuff #C05A32 | 96 |
| Glove_L/R (fingerless) | box + 4 finger stubs | 0.09 × 0.16 × 0.05 each | ±0.27, 0.86, 0 | hand.L/R | #2E2E2C, fingers #C99A72 | 160 |
| Jeans_Waist | box | 0.34 × 0.16 × 0.21 | 0, 0.98, 0 | hips | #5B6B7A | 140 |
| Jeans_Thigh_L/R | tapered box | 0.15 × 0.44 × 0.17 each | ±0.095, 0.72, 0 | upper_leg.L/R | #5B6B7A, knee patch #7A8565 paint | 120 |
| Jeans_Shin_L/R | tapered box | 0.12 × 0.42 × 0.14 each | ±0.095, 0.28, 0 | lower_leg.L/R | #5B6B7A | 120 |
| Sneaker_L/R | box + toe box | 0.11 × 0.12 × 0.27 each | ±0.095, 0.06, -0.04 | foot.L/R | #F2EDE0 with #C05A32 panels, sole #2E2E2C | 160 |
| Patch_Stitches | paint only | — | elbows, knees | — | #E8DFC8 / #7A8565 | 0 |
| **RiderASlate_Gear_Cap** | | | | | | |
| Cap_Crown | box-ish low dome | 0.19 × 0.09 × 0.20 | 0, 1.785, -0.03 | head | #7A8565 with #C05A32 front panel paint | 100 |
| Cap_Brim | box | 0.17 × 0.02 × 0.10 | 0, 1.75, -0.15 | head | #5B6650 | 24 |
| **RiderASlate_Gear_Backpack** | | | | | | |
| Pack_Body | rounded box | 0.32 × 0.40 × 0.18 | 0, 1.30, 0.22 | chest 0.7, spine 0.3 | #7A8565 | 200 |
| Pack_Pocket | box | 0.24 × 0.18 × 0.06 | 0, 1.22, 0.33 | chest | #6B7658 | 48 |
| Pack_Straps_L/R | 2 boxes over shoulders | 0.05 × 0.04 × 0.34 | ±0.12, 1.40, 0.06 | chest | #C05A32 | 24 |
| Pack_Webbing | box | 0.05 × 0.30 × 0.02 | 0, 1.30, 0.365 | chest | #8B6E4E | 12 |
| **RiderASlate_Gear_Blanket** | | | | | | |
| Blanket_Roll | cylinder Ø 0.11 × 0.36, axis X | 0.36 × 0.11 × 0.11 | 0, 1.10, 0.24 | chest | #E8DFC8 with #8B6E4E ties paint | 48 |
| **RiderASlate_Gear_Radio** | | | | | | |
| Radio_Body | box | 0.07 × 0.13 × 0.04 | 0.13, 1.34, -0.135 | chest | #2E2E2C | 20 |
| Radio_Antenna | box | 0.012 × 0.14 × 0.012 | 0.155, 1.47, -0.135 | chest | #2E2E2C | 12 |
| Radio_Speaker | box | 0.04 × 0.05 × 0.005 | 0.13, 1.37, -0.158 | chest | #6B6F6A | 12 |
| Radio_Clip | box | 0.06 × 0.02 × 0.03 | 0.13, 1.43, -0.12 | chest | #8B6F4E (tan), chest strap #8B6E4E | 12 |

**Budget:** one 1024 px atlas (1 atlas, `mat_rider-a-slate`). Paint tris: budget ≤ 2,700, ceiling 6,000. Ink tris ≤ paint. Total ≤ 5,400 (ceilings 20,000; `audit_model.py` rider cap 12,000; hero-rider cap 16,000). Draws: 6 paint meshes + `ink` = 7. GLB < 1.5 MB.

## Ink (all parts)

- One shell `RiderASlate_ink`: duplicate of `RiderASlate_Body`, `Gear_Backpack`, `Gear_Blanket`, `Gear_Cap` and `Gear_Radio` (exclude thin `Radio_Antenna`, `Pack_Webbing` and cap brim from the hull; keep them paint), joined into one mesh, skinned with the same weights, Solidify 0.012 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Material `ink`: #2A1C14, roughness 0.95, metallic 0, specular 0.10, emission 0, alpha 1.
- Vertex colour `Col` (Byte Color, Face Corner): light (1.00, 1.00, 1.00) d ≥ 0.20; mid (0.80, 0.75, 0.68) -0.25 ≤ d < 0.20; dark (0.56, 0.46, 0.38) d < -0.25; d = dot(face normal, normalize(0.4, 0.5, 0.75)).
- Painted material `mat_rider-a-slate`: one 1024 px sRGB atlas, roughness 0.95, metallic 0, specular 0.10, no other maps.
- Hand rule: every body/limb/pack part over 0.20 m is hulled; only ≤ 0.20 m parts (hands, radio, blanket roll, brim) may stay paint only. Coverage ≤ 0.085 m. Overrides `STYLE_BLENDER.md` thickness table.

## Collision and use

- Game collision: rider capsule (radius ≈ 0.30 m, height 1.75 m) from the player controller, not the mesh; T-pose arms are bind-only. Feet at y 0. Hand grip points for held items: right hand at (0.27, 0.86, 0) in bind, on the `hand.R` bone in animation.
- Player use: the player's third-person rider in all states (on foot, skateboard, bicycle, car, pickup), plus the cutscene/emote and defence poses. The night raid sheet's "Player defending (baseball bat)" uses this model with `weapon-bat` in `hand.R` — not a second player model.

## Sheet traps

- **Atlas size:** sheet top-right says "UNREAL LOD0 BASE + 2048 MAPS". Game rule: painted atlas ≤ 1024 px. Use 1024.
- "INK-AND-PAINT STYLIZED / UNREAL LOD0 BASE" is engine-neutral sheet chrome; the model goes into the three.js game as plain GLB.
- The sheet's skateboard (bottom, top/bottom graphic) is **not** part of this model: the ride board is `skateboard.glb` and the melee pickup is `weapon-skateboard.glb`. Do not attach a board to the rig.
- **Old brief superseded:** the existing `rider-a-slate.glb` was a different design (satchel, watch, radio, no cap/backpack). This sheet is the owner's current look: trucker cap, sage backpack + rolled blanket, radio on chest strap, fingerless gloves. Gear nodes follow the sheet (`Gear_Cap`, `Gear_Backpack`, `Gear_Blanket`, `Gear_Radio`); drop `Gear_Satchel` and `Gear_Watch`.
- Sheet text ("FRONT T-POSE", "7 HEADS TALL", "T-POSE ARM SPAN = HEIGHT", "DETAIL — BACKPACK + RADIO", palette names) is sheet chrome, never mesh text.
- Face/shoe detail insets are paint references; no geometry for stitches, laces, face features.
- Palette: use the sheet hexes (#E8DFC8 cream, #C05A32 rust, #7A8565 sage, #5B6B7A denim, #2E2E2C charcoal, #F2EDE0 off-white) — they differ slightly from the night raid palette; this sheet wins for the player.

## Done when

- [ ] Nodes exactly: `RiderASlate_Root`, `RiderASlate_Armature` (skin, 19 bones), `RiderASlate_Body`, `RiderASlate_Gear_Backpack`, `RiderASlate_Gear_Blanket`, `RiderASlate_Gear_Radio`, `RiderASlate_Gear_Cap`, `RiderASlate_ink`; no `Gear_Satchel`/`Gear_Watch`.
- [ ] Bind pose T-pose; height 1.75 m to head top (cap ≤ 1.81 m); arm span 1.75 m; feet at y 0; bounds z −0.20…+0.45; front -Z.
- [ ] 17 clips exist with the exact names, alias pairs identical (`SkateCruise`=`SkateGlide`, `Ollie`=`SkateOllie`, `Fall`=`Bail`); `CarDrive`/`BikePedal`/`Sit` are seated loops; only the 19 bones are animated.
- [ ] Paint tris ≤ 2,700; ink ≤ paint; total ≤ 5,400; draws ≤ 7; atlas ≤ 1024; one `mat_rider-a-slate` + `ink`.
- [ ] `RiderASlate_ink` 0.012 m, flipped, rim off, material checks pass; parts > 0.20 m hulled; coverage ≤ 0.085 m.
- [ ] Plain GLB, no Draco/meshopt, < 1.5 MB; `audit_model.py` passes (`rider` class); game loads `new:rider-a-slate` with no missing-bone/clip warning.
