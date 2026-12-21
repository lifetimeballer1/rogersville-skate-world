# Skater in three.js — evidence and decision log

The player skater for Rogersville: After the Quiet, built entirely in code.
No Blender, no GLB. Only `web/three.module.js` (r169, vendored).

- `web/skater_three.js` — `createSkater(options)` → `THREE.Group`;
  `setSkaterPose(group, 'stand' | 'skate' | 'push')`; `getSkaterStats(group)`.
- `web/skater_preview.html` — standalone phone preview (390x844). Query params:
  `view=sheet|front|side|back|q34`, `pose=stand|skate|push`, `zoom=face|waist|feet`.
- `tests/js/skater_three_test.mjs` — Node test, 185 checks.

## Measured (stand pose, outline on)

| metric | value |
|---|---|
| triangles | 24,380 (body 13,806 + ink hull 10,574), budget 30,000 |
| draw calls | 36 (18 parts × body mesh + ink hull); 37 with the preview ground shadow |
| vertices | 20,464 |
| parts | 18 named nodes: head, torso, pelvis, backpack, bedroll, canteen, upper/lower arm L/R, hand L/R, upper/lower leg L/R, foot L/R |
| atlas | 256×256 `DataTexture`, 9 zones (plaid 128², canvas, denim, leather, hair, skin, flat, metal, rope) |
| lighting | `MeshToonMaterial` + 3-texel gradient map (0.30 / 0.62 / 1.0), no specular |
| per-frame cost | none: nothing runs until `setSkaterPose` is called, and it allocates nothing |

## Look locks (create-game-assets)

Reference: the concept sheet attached to the request (front, side, back, 3/4, 3/4 back).

- Palette: muted and warm; ink `#1d1411` (not `#000`); atlas peaks at channel 249 (no `#fff`).
- Plaid: red ground `#a33e2d`, charcoal bands `#382d2b`, tan pin lines `#c6945a`; on the shirt the
  tile is about 0.137 m so the checks stay readable at phone size.
- 3 value bands from the gradient map; flat matte materials only.
- Ink: inverted-hull outline per part (inward-facing, welded normals, 6.5 mm base; 3.6 mm hands,
  4.9 mm canteen) plus ink seam geometry. Thin details (brows, eyes, buttons, laces, threads,
  buckle inlays, hem seams) are excluded from the hull so the hull does not swallow them.
- Sheet features: short brown swept hair, stubble + short beard, red/dark plaid flannel with rolled
  grey-tan cuffs and torn hem, tan canvas backpack with flap, diamond patch, two buckled straps and
  side pockets, bedroll with spiral ends on top, metal canteen in the left side pocket, belt with
  buckle, rope at the right hip, faded blue jeans with rolled cuffs and knee rips, brown work boots
  with laces, work glove on the left hand.

## Evidence (390×844, device scale 1, SwiftShader WebGL)

| file | what |
|---|---|
| `stand_front_390x844.png` | stand pose, front |
| `stand_side_390x844.png` | stand pose, side (bedroll spiral, canteen) |
| `stand_back_390x844.png` | stand pose, back (pack, flap, straps, buckles) |
| `stand_3q_390x844.png` | stand pose, 3/4 front-left |
| `skate_3q_390x844.png` | skate pose, 3/4 front-right (both arms in view) |
| `skate_front_390x844.png` | skate pose, front |
| `push_3q_390x844.png` | push pose, 3/4 |
| `sheet_stand_390x844.png` | 2×2 sheet (front, side, back, 3/4), stand |
| `sheet_skate_390x844.png` | 2×2 sheet, skate |

Checked in headless Chromium at 390×844 with touch on: taps on the pose button cycle
stand → skate → push → stand and the view chips switch views; no console errors or warnings.

## Decision log

| step | decision | why |
|---|---|---|
| 1 | Loft generator (superellipse rings) as the one shape primitive | most shapes (torso, limbs, head, boots, pack, roll, canteen, buttons) come from one code path with analytic normals and UVs |
| 2 | One 256² `DataTexture` atlas, UV-tiled inside zones | one material for every part; no DOM/canvas needed, so the module builds in Node |
| 3 | Plaid in the atlas, hue from vertex colours for other zones | plaid reads as plaid; vertex paint carries folds, shade and stubble |
| 4 | Bake the inverted hull per part at build time | silhouette ink for ~0 per-frame cost, no skinning shaders |
| 5 | Drop the hull on thin details (first face test) | hull swallowed brows/buttons into hollow dark bars |
| 6 | 3/4 view flips to front-right for skate/push | lead arm and trail arm both stay in the 390 px frame |
| 7 | Preview grid leaves 156 px under the sheet | bottom row was covered by the stats line and buttons |
| 8 | Legs solved by 2-bone IK in `setSkaterPose` | feet stay planted when the root drops into a crouch |

## Known gaps

- Static poses only (stand, skate, push). No clip cycles, no ollie/bail/walk, no skinning.
- Face is stylized geometry: reads at phone size, but the hairline is a simple cap and the quiff is
  a wedge, not the sheet's loose strands.
- Push pose is the least polished pose: the pushing foot sits directly behind the front leg in 3/4.
- Not compared against the current rider inside the game: `web/game.js` is untouched by design.
