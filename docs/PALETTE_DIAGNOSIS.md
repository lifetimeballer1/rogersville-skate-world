# Downtown facade palette shift — diagnosis (read-only)

Date: 2026-12-14 · HEAD at diagnosis: `a7668fb` · GLB under test: rebuild #3
(`rogersville_skate_world.glb`, 259.7 MB) · Line numbers are HEAD-current
(`src/rogersville_world/blender_scene.py` unless noted). No code was edited
for this diagnosis; probe scripts/outputs live in
`C:\Users\Bubs\AppData\Local\Temp\opencode\ghost1\` (`palette_probe2.py` …
`palette_probe5.py`).

## Top line

There is **no atlas/UV/material-slot bug** behind the blue-grey downtown
facades. The shift is **prove-vs-stage branch divergence**: the mini-scene
proves (`prove3.py`, temp) hardcode one massing/material path, while the
stage builders ship a different one (different tile, different archetype,
different footprint length). The GLB data for 949 is internally correct —
its walls really are `siding_white`, and the QA frame is dominated by
overlay glass/sign solids at full-footprint length overhanging a rescaled
shell. For 183/189 the prove uses the procedural ranch archetype (pale
walls) while the stage pool rotation ships grey-blue Kenney colormap
houses. Green kit roofs in the SE tail are a **different** mechanism:
incomplete colour-keyed roof remap on the Tier-2 GLB loader path.

## Evidence renders

| render | path (temp `models/`) | what it shows |
|---|---|---|
| `qa3_downtown_949.png` | rebuild-#3 GLB import, `qa_rebuild3.py` cam (2264.8,−3012.9)→(2288.7,−3015.2) | flat slate-blue facade band, navy sign, red awning, dark pitched roof centre |
| `s7r1_downtown_949.png` | `prove3.py` ROUND=1 mini-scene, same front cam family | tan brick-block wall with courses, dark sign/glass panels, green awning |
| `s7r1_downtown_183/189.png` | prove3 fronts | white procedural ranch walls, blue windows, dark roofs |
| `qa3_se_tail.png` | rebuild-#3 GLB, SE cluster (4346,−3241) | white/pale walls, several **mint-green roofs**, one black roof, one tan roof |
| `s16_se_after.png` | slice-16 prove (OBJ archetype path) | same cluster family: roofs tan/brown/pale/dark — **no green** |
| `qa3_lot1205.png` | rebuild-#3 GLB hero lot | white siding walls read pale with courses under the same QA lighting — control case |

## 1. 949 (642668949): prove path ≠ stage path

**Prove** (`C:\Users\Bubs\AppData\Local\Temp\opencode\models\prove3.py:193-196`):

```python
bs._add_oriented_building(masses, _cx, _cy, _zz, _sx, _sy, _sh, _ang,
    "brick_tan", "roof_metal", pitched=False, chamfer=0.12)
```

Full footprint (39.6×9.8 m, `_footprint_box_params`), solid box,
`brick_tan` walls (mat_idx 1), flat roof slab. This is the tan block in
`s7r1_downtown_949.png`.

**Stage** (`blender_scene.py:3002-3021`, the `elif int(b["id"]) == 642668949`
enterable-shop branch):

```python
_ssx9, _ssy9 = min(sx, 14.5), min(sy, 10.0)
_stile9 = ("siding_white", "siding_gray", "brick_tan")[int(b["id"]) % 3]  # 642668949 % 3 == 0 → siding_white
_add_oriented_building_open(..., _ssx9, _ssy9, wall_h, ang, _stile9, "roof_shingle", pitched=True, door_face=_sdoor9)
```

Rescaled open shell (14.5×9.8 m), `siding_white` walls, pitched
`roof_shingle` gable, plus shop interior. The prove never exercises this
branch — it substitutes its own mass. Every element that reads different
in QA (tile, roof form, mass length) differs by this substitution, not by
a sampling error downstream.

**GLB ground truth** (triangle-level probe of the exported file,
`palette_probe2.py`/`palette_probe4.py`, UVs un-flipped from glTF V):

- 949 shell faces: `Mat_Trim_Arch` + `siding_white` tile (158 tris),
  bbox x[2287.9,2299.2] y[−3023.4,−3007.8] (11.3×15.7 m — the rescale);
  `roof_shingle` slopes (4 tris), `window_residential` windows (72 tris);
  interior mats inside the same bbox. **No** `siding_gray`, **no**
  `brick_tan`, **no** `Mat_ArchWallW_*` (faded) faces at 949.
- Embedded GLB `trim_arch` texture tile means are correct:
  siding_white (221,219,213), siding_gray (142,150,158),
  brick_tan (186,163,130) — identical to `assets/textures/trim_arch.png`.
- No `COLOR_0` attribute on Tier1 prims (POSITION/NORMAL/TEXCOORD_0 only).

### Why the QA frame reads blue-grey anyway

1. **Overlay/shell length mismatch (known, documented in-code).** The
   downtown overlay (`build_stage_downtown_props`, loop at
   `blender_scene.py:10118+`, pull handling 10130-10134) positions the
   overlay at the pulled centre but keeps **full-footprint dims**
   (`_ssx/_ssy`): sign board 27.6 m long (GLB bbox y[−3029,−3001.4]),
   three glass bays spanning ±13 m, red canvas awning (949 is odd →
   `Mat_Downtown_CanvasRed`, :10140). The shell behind it is only
   15.7 m long, so most of the QA facade band is overlay solids:
   navy sign texture, `Mat_Downtown_GlassA/B` (0.10,0.16,0.22) /
   (0.16,0.22,0.28), and the dark `roof_shingle` slope above the sign —
   all blue-grey/dark by material. The stage comment at :3009-3011
   already flags this: *"overlay band (original-footprint dims) …
   alignment with this rescaled shell is a known mismatch."*
   In the prove, the same overlay layout sits on a full-length tan
   wall, so the tan fills every gap; in QA the gaps are glass/void.
2. **Lighting tilt (secondary).** QA renders use `qa_rebuild3.py:57-73`
   flat sky (0.50,0.62,0.78) strength 1.1 + NW sun; proves use
   `_setup_sky_and_sun` (`blender_scene.py:529-569`, Nishita strength
   0.18, exposure −0.25). Pale neutrals tint blue-grey under the QA sky
   (cf. `s17_tail.png`: neutral faded tone (0.42,0.43,0.40) renders
   pale blue-grey in the prove lighting too). But lighting alone does
   not explain 949: `qa3_lot1205.png` siding stays pale under the same
   QA sky. Rank: contributing, not root.

### Suspects ruled out for 949

| suspect | verdict | evidence |
|---|---|---|
| Wrong atlas tile (roof-metal UV analog) | **No** | GLB faces classify `siding_white` after V-unflip; embedded atlas correct; church `brick_red` reads correct in `qa3_us72_vista.png` |
| Vertex-colour tint | **No** | no `COLOR_0` on Tier1 prims |
| Material slot remap in merged buffer | **No** | mat_idx 1 = `Mat_Trim_Arch` in both prove (`prove3.py:21-23`) and stage (`blender_scene.py:2834-2837`); GLB prim material name confirms |
| Faded-tile remap (`_T1_FADED`, :3068-3072) | **No** | 949 takes the `elif` shop branch, bypassing the else-branch remap; no `Mat_ArchWallW_*` faces at 949 in GLB |
| Stale atlas in GLB | **No** | embedded tile means == repo file (above) |

## 2. 183 / 189 (+181/182): same class, Tier-2 pool divergence

**Prove** (`prove3.py:195-196`): every non-949 pulled mass is the
procedural `ranch_house` buffer from `build_tier2_archetypes()`
(`skate_kit.py:201-202`: `window_residential` pale walls + `roof_shingle`),
scaled to full footprint. Hence the white masses in `s7r1_downtown_183/189`.

**Stage** (`blender_scene.py:3420-3441`): pool rotation
`_idx = int(b["id"]) % len(_pool)` over
`[ranch_house(proc), kenney_n, kenney_g, kenney_a, kenney_m, kenney_h]`
(pool assembly :3236-3239 + `KENNEY_TIER2_PICKS` appends, `skate_kit.py:257-264`):

| id | id % 6 | shipped archetype | GLB node at pulled centre |
|---|---|---|---|
| 642669181 | 1 | kenney_n | `Tier2_kenney_n` / `colormap.006` |
| 642669182 | 2 | kenney_g | `Tier2_kenney_g` / `colormap.007` |
| 642669183 | 3 | kenney_a | `Tier2_kenney_a` / `colormap.008` |
| 642669189 | 3 | kenney_a | `Tier2_kenney_a` / `colormap.008` |

Kenney colormap wall bodies are grey-blue by design — compare
`_weather_archetype_house` (:2284, :2316: *"grey-blue wall bodies"*,
detected at b−r 0.04–0.20 and remapped to faded solids only on the
weathered subset). Unweathered Kenney masses therefore read blue-grey
in QA (e.g. the blue fuel-store mass at the left edge of
`qa3_downtown_949.png`).

**Overlay fronts are not shifted.** Downtown overlay elements
(`Downtown_Details`: `Mat_Sign_*` textures, `Mat_Downtown_GlassA/B`,
canvas, plank) follow the identical path in prove and stage, and read
correctly in QA (signs legible, canvas red/green correct). The shift for
183/189 is **mass-only**, exactly as for 949.

## 3. Kit houses / SE tail: different mechanism (remap coverage)

`qa3_se_tail.png` mint-green roofs are Kenney colormap roof faces that
survived the colour-keyed remap. `_remap_kenney_roofs`
(`blender_scene.py:2208-2237`) reassigns only faces whose **centre-UV**
texel satisfies `g > r+0.12 and g > b+0.05` (:2234) to per-code solid
tones (dark/pale/brown, :2213). Build-log counts show it fires on a
minority of polys (a 296/1174, g 334/1067, h 80/770, m 235/1112,
n 281/1612, u 236/1332), and the GLB SE-cluster probe
(`palette_probe5.py`, 95 m box at (4346,−3241)) counts roofish
(normal-y > 0.45) tris still on colormap per code: h 1024, m 897,
n 777, g 739, a 699 — vs `Mat_ArchRoof_n` only 242 (other codes' remapped
roofs are scarce/absent in this cluster). After the desaturation bake
(`_tint_kenney_material`, :3280-3304; 70% luminance + warm multiply on
the shared colormap), surviving green texels render mint/sage — the QA
green roofs.

Why the prove looked clean: `s16_se_after.png` used the OBJ archetype
loader (`_load_archetype_mesh`, :2411-2412), a different import path
than the Tier-2 GLB pool loader (:3321-3322). Ranked miss mechanisms
for the fix lane to confirm with per-code logging:

1. Centre-texel test misses faces whose centre lands off the saturated
   swatch (large quads, swatch-boundary centres) — consistent with the
   partial counts in both paths; GLB pool faces are more subdivided.
2. Bake ordering on the shared colormap: `_tint_kenney_material` bakes
   the single shared datablock once (:3278-3304); codes remapped after
   the first bake test desaturated pixels (g−r shrinks toward the 0.12
   threshold), while the loader remaps+tints per code in sequence
   (:3321-3334). The `h` code's low count (80/770) is consistent with a
   late-code effect — verify by logging remap counts per code in a
   fresh session with tint disabled.
3. GLB-vs-OBJ UV/image differences between the two loaders.

Not caused by the downtown atlas path: Tier-2 Kenney meshes carry their
own `colormap.*` materials (no `trim_arch` sampling), and Tier-1 kit /
hero-lot walls read correctly pale in QA (`qa3_lot1205.png`).

## Affected scope

- **949 only** (unique Tier-1 shop `elif`): tile + rescale + roof form.
- **181/182/183/189**: Tier-2 pool archetype ≠ prove archetype (mass only).
- **All Tier-2 Kenney-roof instances map-wide** where the remap missed
  (green/mint roofs; + any other colormap-green faces the centre test
  missed on walls/accessories — probe5-style counts per cluster).
- Faded procedural fallbacks (slice-17 tones, :2245): neutral solids,
  no hue bug; they only read cooler under blue skies.

## Minimal fix proposal (for the fix lane, after the blender lane lands)

Boss decision first: which palette is *intended* for the pulled row —
prove palette (tan 949, pale ranch 183/189) or shipped palette
(siding_white shell, Kenney grey-blue)? The code fixes are one-liners
either way; do not change atlas generation.

1. **949 mass palette** — `blender_scene.py:3013`: set
   `_stile9 = "brick_tan"` for 949 (or accept `siding_white` and change
   `prove3.py:194` to exercise the real `elif` branch). Expected: walls
   match the tan prove if brick is intended.
2. **949 overlay/shell length** — pick one: (a) downtown overlay loop
   (:10118+) special-case 949 to the rescaled `_ssx9/_ssy9` dims, or
   (b) shop branch uses full footprint (mirror the Tier-2 pulled rule at
   :3434) and accept the larger enterable shell. Expected: sign/glass
   band ends on the mass; no floating cantilevers; QA band reads as one
   facade instead of an overlay strip over void.
3. **183/189/181/182 mass palette** — either force pool[0] for pulled
   ids by extending the forced-ranch exemption at :3422-3424 to
   `PULL_TO_SIDEWALK_IDS` (matches proves), or update `prove3.py:195-196`
   to select `_t2bufs` by the stage rotation (`id % 6`) if Kenney
   grey-blue is intended.
4. **Kenney green roofs** — strengthen `_remap_kenney_roofs` (:2234):
   test **all loop-UV texels** of the polygon (any-corner green) instead
   of the centre texel only; and in the Tier-2 loader (:3311-3358) run
   all remaps **before** the first `_tint_kenney_material` bake (or
   snapshot pre-bake pixels). Expected: mint roofs → `Mat_ArchRoof_*`
   tones (dark/pale/brown per code).
5. **QA lighting parity (process, optional)** — `qa_rebuild3.py` `_sky()`
   (:57-73) differs from `bs._setup_sky_and_sun()`; switching QA renders
   to the stage sky makes prove/QA comparisons same-lighting.

## Verification render/probe list for the fix lane

1. `qa3_downtown_949` (same `qa_rebuild3.py` camera) — after fixes 1+2:
   wall palette = intended tile full-length behind sign/glass; no
   floating board ends; compare vs `s7r1_downtown_949`.
2. Front cams for 183/189 (prove3 `_front_cam` coords, GLB import or
   stage scene) — after fix 3: wall palette = intended archetype;
   overlay sign/glass unchanged.
3. `qa3_se_tail` (same view) — after fix 4: zero mint roofs;
   re-run `palette_probe5.py`: roofish tris on `Mat_ArchRoof_*`,
   colormap roofish ≈ 0.
4. Regression: `qa3_lot1205` (siding stays pale), `qa3_us72_vista`
   (church brick unchanged), `s17_tail` equivalent.
5. GLB probes: re-run `palette_probe2.py` (949 tile = intended tile,
   shell/overlay lengths aligned) on the new plain GLB before publish.
