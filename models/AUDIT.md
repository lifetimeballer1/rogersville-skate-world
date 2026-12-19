# Model audit — numeric pass rules (no pictures needed)

Automatic check for every 3D model. Rules are numbers only; no renders, no
images, no internet. Companion to `REVIEW_STANDARD.md` (8/10 pass mark) and
`models/STYLE_BLENDER.md`.

- Script: `models/_lib/audit_model.py` (runs inside Blender, self-contained).
- Input: one `.blend` (opened by the script). Optional: the exported `.glb`
  for rules R10 and R11.
- Output: one `PASS` or `FAIL` line per rule with the numbers, then a summary.
- Exit code: `0` = all rules pass, `1` = at least one rule fails,
  `2` = blocked (file missing, script not run inside Blender, bad arguments).

## How to run

```text
blender --background --python models/_lib/audit_model.py -- path/to/model.blend
```

Optional flags (they override the values stored in the `.blend`):

```text
--glb path/to/model.glb     exported GLB to check (default: same folder, same name, .glb)
--class CLASS               model class (table below)
--size X,Y,Z                expected sheet size in metres (0 skips an axis)
--expected a,b,c            expected part names, comma separated
```

**Apply all modifiers and apply object transforms before the audit.** The
script reads mesh data + object transforms; unapplied modifiers are ignored.

## Values stored in the `.blend` (scene custom properties)

Set them on the scene (Scene Properties → Custom Properties). Flags above
override them.

| Property | Type | Example | Meaning |
|---|---|---|---|
| `audit_class` | text | `rider` | model class for R06 and R10 |
| `audit_size_m` | 3 floats | `0, 0, 1.75` or `1.85, 4.90, 1.44` | expected sheet size in metres: **X = width, Y = length/depth, Z = height**; `0` skips that axis |
| `audit_expected_parts` | text list / comma text | `head,torso,arm,hand,foot` or `head,torso,arm_L,arm_R` | parts that must exist (R03) |

Naming rules the script relies on:

- Body parts are **mesh objects**. An object is the **ink hull** (skipped by
  part rules) when its name ends with `_ink` or it has custom property
  `audit_role = "ink"`. Everything else mesh is a body part.
- Side suffix is `_L` (model's left, `-X`) or `_R` (model's right, `+X`).
  Blender's numeric copy suffix (`.001`) is ignored when matching names.
- An expected name without a side (`arm`) matches `arm`, `arm_L` or `arm_R`.
  An expected name with a side (`arm_L`) needs that exact part.

## Part rules (R01–R05)

| Rule | PASS when | Numbers / tolerance |
|---|---|---|
| **R01_symmetry_sides** | Every `_L` part has a `_R` twin and every `_R` has an `_L` twin; `_L` centroid X < 0; `_R` centroid X > 0; twin is the X-mirror of the part; same triangle count. No pair on the same side. | centroid X sign: `_L` < 0, `_R` > 0; mirrored world bounding-box error ≤ **0.010 m**; triangle counts equal; missing or wrong-side parts = **0** |
| **R02_no_duplicate_parts** | No two body parts on the same side (or both centre) share a normalised name, and no two same-side body parts are identical copies. | normalised name equal (`.NNN` ignored) = duplicate; identical copy = same triangle count and world bounding box differs by ≤ **0.010 m**; duplicates = **0** |
| **R03_expected_parts** | Every name in `audit_expected_parts` exists as a body part. | missing = **0**; empty expected list = FAIL |
| **R04_no_floating_parts** | Every body part touches or overlaps the main body group (directly or through other parts). | world AABB gap ≤ **0.020 m** links two parts; every part in the largest connected group (by triangles); floating parts = **0** |
| **R05_no_zero_area_faces** | No face has zero area, on body or ink hull. | world face area ≤ **0.00000001 m²** (1e-8) = zero area; count = **0** |

## Fit rules (R06–R09)

| Rule | PASS when | Numbers / tolerance |
|---|---|---|
| **R06_triangle_cap** | Total triangles of all meshes (body + ink hull) ≤ hard cap of the class. | class table below; count = `loop_triangles` per mesh; above cap = FAIL |
| **R07_size_within_10pct** | Every checked axis (X width, Y length, Z height) is within 10% of the sheet size. | `abs(measured − expected) / expected` ≤ **0.10** on each checked axis; measured on body meshes only, world bounding box; expected `0` skips the axis; no size given = FAIL |
| **R08_ground_contact_zero** | Lowest body vertex sits on the ground plane Z = 0. | `abs(min world Z)` ≤ **0.010 m** (body meshes only; ink hull sits one thickness lower by design) |
| **R09_materials_max_2** | Faces use 2 materials or fewer (painted material + ink) and no face lacks a material. Vehicle hook waiver: car class with scene property `audit_vehicle_hook_waiver` set and exactly `ink`, `mat_<name>`, one `*glass*` material and one `*taillight*` material may use 4. | unique materials used by polygons (body + ink, unused slots ignored) ≤ **2** (or ≤ **4** with the validated vehicle hook waiver); faces with no material = **0** |

## File rules (R10–R11)

GLB path: `--glb`, else the sibling file `<blend name>.glb` in the same
folder. If the GLB is missing, R10 and R11 are FAIL.

| Rule | PASS when | Numbers / tolerance |
|---|---|---|
| **R10_glb_file_size** | Exported `.glb` file size ≤ class cap. | 1.5 MB = **1,572,864 B** (hero rider, other riders, boards, bikes/ATV, cars, pickups); 400 KB = **409,600 B** (small items, loot, base pieces); 1 MB = **1,048,576 B** (entrance props); 2.5 MB = **2,621,440 B** (all buildings) |
| **R11_plain_glb_no_draco** | File is a valid glTF 2.0 binary; no forbidden extension; no external file reference. | `KHR_draco_mesh_compression` and `EXT_meshopt_compression` absent from `extensionsUsed` and `extensionsRequired`; external buffer/image `uri` count = **0** |

## Class table (R06 triangle cap, R10 file cap)

| Class key (`audit_class`) | Model class | Target triangles | Hard cap (FAIL above) | GLB cap |
|---|---|---|---|---|
| `hero_rider` | Hero rider (Rider A, player) | 6,000–12,000 | **16,000** | 1.5 MB |
| `rider` | Other riders, Hollow, Raider | 4,000–9,000 | **12,000** | 1.5 MB |
| `board` | Skateboard, longboard | 800–2,000 | **3,000** | 1.5 MB |
| `bike` | Bicycle, e-bike, ATV | 3,000–6,000 | **8,000** | 1.5 MB |
| `car` | Sedan, taxi, cruiser, SUV, pickups | 4,000–9,000 | **12,000** | 1.5 MB |
| `item` | Small items, loot, base pieces | 300–2,000 | **3,000** | 400 KB |
| `prop` | Entrance props (sign, barricade, burned car, board) | 1,500–6,000 | **8,000** | 1 MB |
| `building` | Ordinary buildings | 2,000–10,000 | **15,000** | 2.5 MB |
| `landmark` | Large / landmark buildings | 6,000–20,000 | **30,000** | 2.5 MB |

Aliases accepted by the script: `hero`, `rider_a` → `hero_rider`;
`character`, `rider_b`…`rider_e`, `hollow`, `raider` → `rider`;
`skateboard`, `longboard` → `board`; `bicycle`, `ebike`, `e-bike`, `atv` →
`bike`; `vehicle`, `sedan`, `taxi`, `police-cruiser`, `suv`, `trail-suv`,
`pickup`, `farm-pickup` → `car`; `loot`, `base` → `item`; `entrance` →
`prop`; `high-school`, `town-hall`, `school` → `landmark`.

## What the script counts, and what it skips

- **Counted in R05, R06, R09:** every mesh object in the file (body + ink hull).
- **Part rules R01–R04:** body meshes only (ink hull skipped).
- **R07 and R08:** body meshes only (ink hull skipped).
- **Ignored:** non-mesh objects (armature, empties, cameras, lights).
- Bounding boxes are world-space AABB from mesh vertices in the saved pose.
- The script needs only the `.blend`; it opens no images and makes no network
  calls. It reads the `.glb` only for R10 and R11.

## What this audit does NOT prove

The script proves the numbers above. It cannot judge the painted look, ink
line quality, colour match or silhouette. Those stay with the critic renders
and `REVIEW_STANDARD.md`.
