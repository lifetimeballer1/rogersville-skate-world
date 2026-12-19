# Blender style spec — ink + painted look on 3D models

Companion to `concept_art/REVIEW_STANDARD.md` (the 8/10 pass mark) and
`concept_art/STYLE_GUIDE.md`. Units: **1 Blender unit = 1 metre** (Scene
Properties → Units → Metric, Unit Scale 1.0). Target look: Telltale's *The
Walking Dead* — warm-black ink contours, flat painted colour with a strong dark
side, muted warm palette. Plain GLB only (no Draco, no meshopt).

---

## 1. Ink outline (inverted hull, baked into the GLB)

Blender's Freestyle, Line Art and Grease Pencil outlines do **not** export to
glTF. The outline must be real geometry: a flipped copy of the mesh pushed out
along its normals (an "inverted hull"), with backface culling on. It costs one
material, one draw call and about as many triangles as the body — cheap on a
weak PC, and every glTF viewer shows it.

### Steps (static models: props, items, vehicles, buildings)

1. Apply all transforms and modifiers on the finished body. Join the body into
   one mesh per material.
2. Select the body, `Shift+D`, `Esc` (duplicate in place). Name it
   `<model>_ink`.
3. On the copy add a **Solidify** modifier with these settings:
   - **Thickness:** `0.012` for a 1.8 m character (see the thickness table).
   - **Offset:** `1.0` (grows outward from the surface).
   - **Flip Normals:** ON.
   - **Rim → Fill Rim:** OFF (saves triangles, no flat border strip).
   - **Even Thickness:** ON.
   - **Material Index Offset:** `1` (or assign the ink material after apply).
4. **Apply only the Solidify modifier** (do not apply the Armature on rigged
   meshes). The copy now has its normals pointing inward.
5. Give the copy one material named `ink` (see settings below) and delete any
   loose/tiny parts from the copy (see "Leave out" below).
6. Put the normal body and `<model>_ink` in the same export collection and
   export one plain `.glb` (section 5).

### Steps for rigged characters

- Duplicate the skinned mesh. Put **Solidify above Armature** in the stack
  (Thickness `0.012`, Offset `1.0`, Flip Normals ON, Rim OFF). Apply only
  Solidify; keep the Armature modifier and vertex groups so the hull deforms
  with the rig. Join all hull pieces into one skinned mesh named
  `<rider>_ink` with material `ink` only.
- **Leave out of the hull:** parts thinner than 2× the thickness — fingers,
  laces, drawstrings, antenna, buckles, eyes, eye brows, eyelashes, teeth.
  Hull only the silhouette chunks: head, torso, pelvis, thighs, shins, upper
  arms, cap crown, hair mass, backpack. (Same list the game uses in
  `web/player_look.js`.)
- **Do not double the line.** The game already adds its own runtime hull to
  the player rider (`web/player_look.js` `addOutline`: colour `#2a1c14`,
  width 0.008 m, main parts only). Rule: **either** the GLB has the baked
  `_ink` mesh (then the engine hull is switched off for that model) **or** the
  rider ships clean for the engine hull. Never both. Default hand-off now:
  riders ship **without** a baked hull; vehicles, items, props, buildings and
  any non-player characters ship **with** a baked `_ink` mesh.

### Ink material `ink` (Principled BSDF)

| Setting | Value |
|---|---|
| Base Color | `#2A1C14` (warm black-brown; not `#000000`) |
| Metallic | `0.0` |
| Roughness | `1.0` |
| Specular IOR Level | `0.0` |
| Emission / Alpha | `0` / `1.0` (Opaque, blend mode Opaque) |
| Material → Settings → **Backface Culling** | **ON** (exports `doubleSided: false`) |

If Backface Culling is off, the hull covers the model as a black blob. Check
in Material Preview with a light background before export.

### Thickness table (metres, world space)

| Model class | Ink thickness | Notes |
|---|---|---|
| Characters (1.70–1.95 m tall) | **0.012 m** | range 0.010–0.014; Hollow 0.013 |
| Vehicles (cars, pickups, SUV, bikes, ATV) | **0.014 m** | range 0.010–0.018 |
| Skateboards, longboards, small items, loot | **0.004 m** | range 0.003–0.006 |
| Base pieces and entrance props | **0.008 m** | range 0.006–0.010 |
| Ordinary buildings | **0.030 m** | range 0.020–0.040 |
| Large / landmark buildings | **0.050 m** | range 0.040–0.060 |

Keep one thickness per model. At gameplay size 0.012 m on a 1.8 m character
reads as about 1.6–3 px of ink on a 120–200 px figure. Thicker than 0.020 m on
a character looks like a rubber suit; thinner than 0.008 m disappears.

The hull counts in the triangle budget (section 5). If the hull pushes the
model over its cap, remove small non-silhouette pieces from the hull first —
never increase the cap.

---

## 2. Painted material (matte, never plastic)

One material per model (`mat_<name>`), Principled BSDF, no gloss maps:

| Input | Value | Why |
|---|---|---|
| Base Color | sRGB painted atlas × `Col` attribute (section 4) | hand-painted colour + hard dark side |
| **Roughness** | **0.95** (keep 0.90–1.00, constant) | matte; zero plastic sheen |
| **Metallic** | **0.0** (constant) | metal is painted, not mirrored |
| **Specular IOR Level** | **0.10** (keep 0.00–0.20, constant) | kills the white specular dot |
| Coat, Sheen, Subsurface, Transmission, Emission | 0 | no plastic layers, no glow |
| Alpha | 1.0 | opaque only |
| Texture | **one base-colour atlas only** (sRGB). No normal, roughness or metallic maps | cheap, flattens PBR shine |

- Paint the colour in **2–3 flat value steps** with hard brush edges (light,
  base, dark) plus ink lines and hatching in the texture. That is the
  "hand-painted" part. Subtle hue shift inside a band is fine; a smooth
  gradient is not.
- **Flat colour for small props is allowed:** skip the atlas, set Base Color to
  a palette hex, keep `Col` for the dark side. Same roughness/metallic values.
- **Avoid (this is what makes plastic):** Principled defaults (Roughness 0.5,
  Specular 0.5); any Metallic above 0; clearcoat, sheen or subsurface; glossy
  "wet" highlights; photo textures; emission to fake brightness; unlit
  materials (`KHR_materials_unlit`); per-part materials.
- **glTF export:** Principled exports to metallic-roughness as
  `baseColorTexture`, `roughnessFactor: 0.95`, `metallicFactor: 0`. Do not plug
  images into Roughness/Metallic/Normal — that would add maps and file size.

---

## 3. Palette (muted warm; sRGB hex)

| Material | Base | Shadow / dark | Light / worn | Notes |
|---|---|---|---|---|
| **Ink** | `#2A1C14` | `#1E1712` | — | outlines, deep accents, hatching |
| **Skin** | `#B5805A` | `#7A5138` | `#D2A37C` | weathered warm tan; no pink, no orange |
| **Denim** | `#3B4A5A` | `#26313D` | `#6D7B86` | faded blue, never bright blue |
| **Canvas** | `#B59E78` | `#7C6A4E` | `#D6C3A3` | olive canvas: `#6E7048` / `#4E5434` / `#8C8F63` |
| **Leather** | `#6B4630` | `#3E281B` | `#94684A` | boots, straps, satchels |
| **Rust** | `#A6512A` | `#6E3320` | `#C97A3F` | painted rust blooms, streaks |
| **Wood** | `#6A5040` | `#43332A` | `#907060` | weathered timber |
| **Metal** | `#8B939C` | `#56606A` | `#B4B2A6` | dull galvanized steel; no mirror look |
| **Rubber** | `#2B2A28` | `#1E1712` | `#4A4744` | tyres, soles, grips |
| Accent: teal | `#1F6F73` | `#154B4E` | `#4F7C82` | faded painted metal, cans |
| Accent: ochre | `#C9AA56` | `#8A7238` | `#D9A441` | faded hazard yellow |
| Accent: moss | `#5A7830` | `#384820` | `#7C9648` | kudzu, moss |
| Accent: brick | `#984436` | `#6A2E25` | `#B8664F` | brick, faded red paint |
| Bone / cream | `#D6C3A3` | `#A8946F` | `#E8E1CF` | "white" is always bone or cream |

Rules: no `#FFFFFF`, no `#000000`. Accents stay small (≤ 10% of the surface).
Shadows shift warm sepia-brown, never grey-blue. Pull saturation down before
export; the game's sun will saturate it again.

---

## 4. Shading trick: flat colour + strong dark side (no airbrush)

Bake a 3-step value band into the mesh through **vertex colours**, so the
"painted dark side" survives glTF with zero custom shader and zero runtime
cost.

1. On the body mesh add a colour attribute named `Col`: type **Byte Color**,
   domain **Face Corner** (so every face gets one flat colour — hard band edge,
   no blend).
2. Pick one light direction in the rest pose (front = +Y, up = +Z):
   `L = normalize(0.4, 0.5, 0.75)` — light from upper-left/front.
3. For each face compute `d = dot(face_normal, L)` and fill all its corners
   with one step:

| Step | Condition | `Col` (sRGB multiplier) | Use |
|---|---|---|---|
| Light | `d ≥ 0.20` | `(1.00, 1.00, 1.00)` | top / front faces: texture colour as painted |
| Mid | `-0.25 ≤ d < 0.20` | `(0.80, 0.75, 0.68)` | side faces: one clean step darker |
| Dark | `d < -0.25` | `(0.56, 0.46, 0.38)` | back / under faces: strong warm dark side |

For two-step small props use only Light and Dark. The dark step is both darker
and warmer (red > green > blue) — that is the sepia shadow, not grey.

4. In the shader: Image Texture (Base Color) → **Mix Color (Multiply, Factor
   1.0)** with **Color Attribute `Col`** → Principled **Base Color**. Leave
   Roughness `0.95`, Metallic `0.0`.
5. Export with **Vertex Colors: Active** (or "Material"), so the GLB carries
   `COLOR_0`. The web build's GLTFLoader turns on vertex colours
   automatically and multiplies them over the base colour.
6. Keep face size fairly even on visible forms: a big flat quad gets one step.
   On big surfaces (vehicle panels, building walls, decks) add a few cuts or
   paint the step in the texture instead. Use `Shade Smooth` with sharp edges
   by angle 40° so rounded forms stay smooth but corners read as planes.

Inside the texture itself: paint the same 2–3 value steps with hard brush
edges and **hatch the dark step with ink lines**. No airbrush gradients, no
soft drop shadows, no smooth photo shading. That plus the matte material is
the whole comic look.

---

## 5. Pass checklist and exact numbers

Every model must pass all lines before hand-off (review score is out of 10
per rule in `REVIEW_STANDARD.md`; below 8 fails).

**Ink look**
- [ ] Baked `_ink` hull (or clean rider for the engine hull — never both).
  One `ink` material: `#2A1C14`, roughness 1.0, metallic 0, **Backface
  Culling ON**. Thickness from the table (0.012 m for a 1.8 m character).
- [ ] Hull skips parts thinner than 2× thickness; rim off; one hull mesh.
- [ ] Outline visible and unbroken in all 5 views; does not swallow eyes,
  laces, fingers or buckles; no speckle or z-fighting.
- [ ] Painted ink lines and hatching in the texture, dark accents under brim,
  chin, hood, gear, wheel wells.

**Paint and material**
- [ ] One matte painted material: roughness 0.95 (0.90–1.00), metallic 0.0,
  specular 0.10 (0.00–0.20), alpha 1.0, no coat/sheen/subsurface/emission.
- [ ] Base-colour atlas only (sRGB); no normal/roughness/metallic maps.
- [ ] 2–3 hard value steps + `Col` light/mid/dark steps; no airbrush
  gradient; dark step (0.56, 0.46, 0.38) present on every model.
- [ ] Palette from section 3; no pure white/black; accents ≤ 10%; shadows
  sepia.

**Exact limits (including the ink hull)**

| Class | Target triangles | Hard cap (fail above) | Atlas max | Max materials / draw calls | GLB size |
|---|---|---|---|---|---|
| Hero rider (Rider A) | 6,000–12,000 | 16,000 | 2048 | 2 / 3 (gear waiver 2 / 5) | ≤ 1.5 MB |
| Other riders, Hollow, Raider | 4,000–9,000 | 12,000 | 1024 | 2 / 3 (gear waiver 2 / 5) | ≤ 1.5 MB |
| Skateboard, longboard | 800–2,000 | 3,000 | 512 | 2 / 2 | ≤ 1.5 MB |
| Bicycle, e-bike, ATV | 3,000–6,000 | 8,000 | 1024 | 2 / 3 (wheels fused) | ≤ 1.5 MB |
| Cars, taxi, cruiser, SUVs, pickups | 4,000–9,000 | 12,000 | 1024 | 4 / 8 (vehicle hook waiver: ink, paint, glass, taillight, 4 wheel meshes; non-hook vehicles 2 / 3) | ≤ 1.5 MB |
| Small items, loot, base pieces | 300–2,000 | 3,000 | 1024 | 2 / 2 | ≤ 400 KB |
| Entrance props (sign, barricade, car, board) | 1,500–6,000 | 8,000 | 1024 | 2 / 3 | ≤ 1 MB |
| Ordinary buildings | 2,000–10,000 | 15,000 | 1024 | 2 / 3 | ≤ 2.5 MB |
| Large / landmark buildings | 6,000–20,000 | 30,000 | 2048 | 2 / 3 | ≤ 2.5 MB |

- **Materials and draw calls:** 1 painted material + 1 ink = 2 materials,
  **3 draws or fewer** by default for every new build. Non-hook vehicles
  (bicycle, e-bike, ATV, skateboard, longboard and cars with no game hooks)
  fuse wheels and small parts into the same two materials: no per-wheel or
  per-part draw, no extra glass or taillight material.
- **Vehicle hook waiver (2026-12-19):** drivable cars, taxi, cruiser, SUVs and
  pickups that the game animates and lights may use **4 materials** (`ink`,
  `mat_<name>`, `mat_<name>_glass`, `mat_<name>_taillight`) and **8 draws**:
  ink hull 1, paint hull 1, glass mesh 1, taillight mesh 1, and four real wheel
  meshes named `wheel_FL`, `wheel_FR`, `wheel_RL`, `wheel_RR` attached at the
  hub origins (one draw each, each using `mat_<name>` only; paint the dark ink
  ring in the tyre tile because the merged ink hull cannot spin). Do not use
  empty wheel nodes. Record the waiver in the spec header and `models/README.md`.
  Non-hook vehicles stay at 2 materials / 3 draws.
- **Gear waiver:** characters (Rider A, other riders, Hollow, raiders) may use
  **5 draws / 2 materials** for gear parts. The gear waiver and the vehicle
  hook waiver are the only exceptions; 3 draws / 2 materials is the fail gate
  for every other class.
- **Texture size:** 512 px = small items/boards (skateboards, weapons, tools,
  loot); 1024 px = base pieces and standard models; 2048 px only for Rider A
  and the largest landmark buildings.
- **Export:** glTF Binary `.glb`, +Y up, transforms applied (scale 1, rotation
  0), modifiers applied, Normals ON, UVs ON, **Vertex Colors: Active**,
  Tangents OFF, Compression: **OFF** (no Draco/meshopt), Materials: Export.
  No cameras, lights or animations. Static models have a root node only;
  wheel nodes on hook vehicles are real meshes, not empties.
- **Check before hand-off:** count triangles in the exported GLB (not in
  Blender), render day and night in the game, confirm ink edge, painted bands
  and colours still read, no plastic shine, no console error.
