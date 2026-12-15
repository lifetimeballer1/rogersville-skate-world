# SWARM 20261214 — VISUALS: lighting, materials, post-apocalyptic aging

Scope: read-only targeted grep of `src/rogersville_world/blender_scene.py`
(material/palette/lighting builders), `web/game.js` (+ `web/daynight.js`, which
it imports) time-of-day/golden-hour/lighting, and the tail of
`docs/coverage/MODEL_LOOP_BRIEF.md`. No Blender, no browser, no GLB parse, no
renders were run for this lane; every claim below is code evidence, and the
proof bar at the end names the renders a fix must produce.

## Verdict

**FAIL for the shipped phone look; CONDITIONAL PASS for the Blender audit
look.** The Blender build is a coherent albedo+scalar-PBR Principled setup
under a physical Nishita sky, and the recent palette-fix work (emerald Kenney
roofs → dark/pale/brown, 949 brick_tan) is real. But the shipped three.js
scene is a different lighting model that was never matched to it: the GLB
buildings cast **no shadows at all**, there is **no environment image-based
lighting** for the metallic/glass/water materials the Blender build authors,
two divergent time-of-day preset tables drive the same lights, and aging is
an albedo tint swap rather than surface wear. The brief tail itself admits
the gap: *"QA-sky parity (doc fix 5) untouched."* Ray tracing does not fix
any of this in the phone build — see below.

## Glossary (10)

1. **PBR** — physically based rendering: energy-conserving shading from
   albedo/roughness/metallic (and normal/AO) so one material responds
   plausibly to any light and view angle.
2. **Albedo (Base Color)** — the surface's diffuse reflectance colour (sRGB
   texture or flat value); it modulates diffuse light, it is not lit colour.
3. **Roughness** — 0 = mirror-sharp specular highlight, 1 = fully diffuse
   spread; in glTF it is packed in the G channel of metallicRoughnessTexture,
   here it is a per-material scalar only.
4. **Metallic** — 0 = dielectric (glass/paint/wood: white-ish F0 specular),
   1 = metal (tinted reflection, no diffuse); metals are black without an
   environment to reflect.
5. **Global illumination (GI)** — secondary light transport: bounces,
   ambient occlusion and sky irradiance lighting surfaces indirectly;
   three.js has no true GI — hemisphere light is a 2-colour fake.
6. **Baked light** — light transport precomputed offline (lightmap,
   baked AO/vertex AO, PMREM environment) and sampled at runtime for ~free.
7. **Dynamic light** — lights evaluated per frame (here: 1 directional sun +
   1 hemisphere + a 1024² shadow map); flexible with time-of-day, pays per-pixel every frame.
8. **Ray-traced reflections/bounces/refraction** — per-pixel rays against
   scene geometry for mirror reflections (1+ bounce), indirect GI
   (bounce rays), and bent-through-surface refraction (transmission); a
   path tracer's core cost, not a rasterizer feature.
9. **Tonemapping** — compressing HDR linear values to display range
   (Blender: exposure −0.25 set, transform/look never set in-builder;
   three.js: ACESFilmic, exposure 0.92–1.12 per preset) — different curves
   will not match even at equal exposure.
10. **Specular / Fresnel rim** — view-angle-dependent reflection: grazing
    angles reflect more (Fresnel), so silhouettes/edges rim-light; needs an
    environment or direct-light GGX to be visible at all on metals/glass.

## Top 5 visual issues

### 1. Shipped buildings and trees cast no shadows (sun is decorative for the town)

Evidence: `web/game.js:2347-2349` sets every GLB mesh `castShadow = false;
receiveShadow = true`; on GLB load the procedural town is hidden
(`:2383` `townMeshes.visible = false`), and the instancer preserves the flag
(`web/instancing.js:184`). Procedural trees were already `castShadow = false`
(`game.js:3781`). Only vehicles/rider cast (`:1018-1019`, `:975`). Result:
at Noon there is no grounding shadow under any house/tree, and at
Golden/Dusk — where `sunPos` drops to y=78/18 (`:4173-4178`) — the signature
long shadows simply do not exist; only tint/fog change. The 96 m / 1024²
shadow camera (`:300-308`, ~9 cm texels, follows the player `:6670`) exists
but town geometry never enters it. Worse, the governor kills shadows
entirely after 4 s under 28 fps (`:2217-2221`) with no blob-shadow/AO
fallback, so on a struggling phone the scene pops from shadowed to flat.

### 2. No environment lighting — Blender's metals/glass/water go black in three.js

Evidence: no `scene.environment`, `PMREMGenerator` or `envMap` use anywhere
in `web/*.js` (grep hits only inside vendored `three.module.js`). The
Blender build authors strong metals: `Mat_Metal_Rail` metallic 0.85 /
roughness 0.28 (`blender_scene.py:510`), `Mat_US72_Chrome` 0.7/0.3
(`:6748`), downtown/glass/lot glass 0.1–0.35 roughness solids (`:10286-10288`,
`:3886`), `Mat_Water` roughness 0.08 (`:521`); the web fallback water is
`metalness 0.4, roughness 0.14` (`game.js:2488-2489`). Metallic surfaces
reflect an environment, not a hemisphere light: with only a directional +
hemisphere rig, rails/chrome/glass/water render near-black except in the
narrow sun-specular lobe — no sky reflection, no Fresnel rim on window
edges, no water sky-sheen. The gradient sky sphere (`:290-291`) is
`MeshBasicMaterial`, i.e. visible but never sampled as IBL.

### 3. Albedo-only materials: scalar roughness/metallic, no wear maps survive export

Evidence: `_make_image_material`/`_make_tiled_material` wire only
`Color → Base Color` with a constant roughness (`blender_scene.py:389-405`,
`:455-479`); `_make_solid_material` is flat colour + scalar
roughness/metallic (`:410-430`); `_fix_imported_materials` actively deletes
orphan normal maps (`:587-593`) and no builder ever links a roughness,
metalness, normal or AO map. The GLB export passes only
`filepath/format` (`:18950`) — defaults, no light/env bake. So every surface
in the shipped game has one roughness for all texels: clean-shiny rail
(0.28) and chrome in a post-apocalyptic town, same 0.95 for faded wall and
boarded plank (`:2444-2450`), flat-solid dirt everywhere
(`Mat_Lot_Dirt (0.14,0.12,0.08) rough 1.0`, `:4840`). Detail that does exist
is albedo-only atlas painting (trim roads/arch/signs `:507-509`); at phone
distance there is no normal relief on brick/siding/asphalt to catch the sun.

### 4. Two lighting models, two time-of-day truths; audit renders don't predict the phone

Evidence: Blender audit lighting is `_setup_sky_and_sun` (`:529-573`):
Nishita `MULTIPLE_SCATTERING`, elevation 0.92 rad, world strength 0.18, sun
energy 3.0 / angle 0.01, `view_settings.exposure = -0.25` — and no
`view_transform`/`look` assignment anywhere in the builder. Web lighting is
ACESFilmic exposure 0.95, HemisphereLight 0.5 + DirectionalLight 3.1
(`game.js:262-263, 295-298`) over a 4×256 canvas-gradient sky
(`:272-291`) whose per-preset `sky` colour simply multiplies the gradient
(`:5300`) — golden hour tints the zenith peach instead of warming only the
horizon, and there is no sun disc/glow in the sky at any hour. On top of
that, `TOD_PRESETS.Golden` in `game.js:4173-4175` (sunPos y=78, sunI 3.1,
hemiI 0.72) disagrees with `daynight.js:30-32` Golden (y=42, sunI 2.85,
hemiI 0.42), and survival mode drives `night.setProgress()` continuously
(`game.js:6455`) from the daynight table while manual `T` cycling uses the
game.js table — same light, two different goldens. The brief's prove renders
are 960×600 EEVEE frames; they prove the Blender image, not the phone image
(the tail's own residual: *"QA-sky parity (doc fix 5) untouched"*).

### 5. Post-apocalyptic aging is a tint swap + plank boxes on a subset — no surface wear

Evidence: aging = `_aged_house_mats` three faded linear tones
(0.46/0.44/0.38, 0.42/0.43/0.40, 0.48/0.42/0.35 — nearly indistinguishable)
at roughness 0.95 (`:2434-2450`), applied to a hash subset
(`seed % 10 < 7`, `:4902, :5460, :5843`), plus `_weather_archetype_house`
plank boxes over detected glazing clusters (`:2476+`) and the Kenney
colormap desaturation baked into albedo pixels (70% toward luminance, warm
×0.92/0.88/0.80) explicitly because *"a Mix-node multiply does not survive
glTF export"* (`:3463-3498`). That is palette aging, not wear: no
bottom-up grime gradient, no rust streaks under fixtures, no moss/dust in
roughness, no peeling (normal/roughness channels would carry it but don't
exist, issue 3), glass stays opaque clean-dark on lots (boarded only on
archetype glazing), and the shiny-clean metals of issue 3 actively fight
the apocalypse read. Recent tail work fixed *wrong* colours (emerald
roofs, 949 siding→brick_tan) — correct palette, still unworn surfaces.

## Ray tracing: offline-only as a bake, never in the phone web build

**Verdict: never ray-trace at runtime in the phone build; ray tracing
belongs offline (Blender Cycles) solely as a way to *bake* cheap runtime
assets. EEVEE (rasterized, screen-space tricks) is fine for audit renders.**

Why, per term:

- **Three.js/WebGL is a rasterizer, not a path tracer.** It shades
  fragments with baked-into-shader approximations: direct GGX specular from
  the one directional light, hemisphere irradiance as fake GI, shadow-map
  visibility. There is no BVH, no bounce rays, no refraction rays; adding
  them means a custom WebGL compute path-tracer with denoising — orders of
  magnitude over the budget this game already fails gracefully at: the
  governor steps pixelRatio down then disables shadows when fpsEma < 28 for
  4 s (`game.js:2178-2221`), and phones are capped at pixelRatio 1.5
  (`:259`). One bounce per pixel against a ~10⁶-tri town at 390×844 is not
  a tuning problem, it is a different renderer.
- **WebGPU/RT hardware does not rescue the shipping target.** WebGL exposes
  no ray-tracing cores, and the primary test target is phone Safari; a
  WebGPU path-tracer fallback would be a second renderer to maintain for a
  stylized low-poly look that does not need it.
- **What offline ray tracing *is* good for here (bake targets, GLB/uniform
  friendly):** (a) a PMREM environment captured from the Nishita sky per
  time-of-day — that is precomputed ray-traced reflection, sampled for
  free, and it single-handedly fixes issue 2; (b) baked AO / vertex AO /
  lightmap-style occlusion per chunk if soak tests show eave/interior
  mush — sampled for free; (c) gorgeous Cycles hero renders for art
  direction only, never shipped as the look reference for phone parity
  (issue 4).
- **Refraction (glass/water): fake it or keep it opaque.** `transmission`
  in three.js renders a transmission render-target pass — another full
  scene render, unaffordable next to the shadow pass on the governor's
  budget. Stylized opaque glass + env-map Fresnel rim reads correctly at
  this scale and matches the current solid-glass builds.
- **Bounces/GI:** hemisphere light + baked AO + PMREM irradiance is the
  standard raster approximation stack; true bounce GI is what the offline
  bake (a)/(b) purchases cheaply. Dynamic per-frame GI belongs to no
  phone rasterizer.

Budget tie: PMREM env ≈ one small cube render at load (or one generated
equirect texture, ~512×256), zero per-frame cost beyond the existing GGX
eval; baked AO = vertex colours, zero extra passes. Both *reduce* reliance
on the shadow pass that the governor currently sacrifices.

## Prioritized fixes (S ≤ ~½ day · M ≤ ~2 days · L = project)

| # | Fix | Size | Serves | Notes / cost |
|---|-----|------|--------|--------------|
| S1 | Enable `castShadow=true` on GLB building/tree meshes (exclude terrain/roads/water by name), keep instancing preserving it | S | Issue 1 | Shadow camera already culls to 96 m around player; must re-prove phone fps — if the governor trips, fall back to S5. No rebuild: one web-side flag. |
| S2 | Downgrade clean-shiny apoc metals in builder: rail rough 0.28→~0.5, chrome 0.3→~0.45 (keep metallic, S3 gives them something to reflect) | S* | Issues 3, 5 | Code-trivial; *rides next world rebuild/re-export. |
| S3 | PMREM environment from a small per-TOD equirect gradient (zenith/horizon/sun-blob), `scene.environment`, low intensity (~0.35–0.5, verify visually) | S–M | Issue 2 | Fixes metals/glass/water specular + Fresnel rim at ~zero frame cost. Regenerate/blend per TOD preset switch. |
| S4 | Single TOD source of truth: merge `game.js` presets and `daynight.js` keys (agree Golden sunPos/sunI/hemiI), one apply path for manual + survival | S | Issue 4 | Removes manual-vs-survival golden mismatch; keep continuous survival lerp, manual T snaps to same keys. |
| S5 | Cheap grounding fallback if/when governor disables shadows: baked dark gradient decals/blob shadows under buildings+vehicles, or vertex-AO darkening at bases | S–M | Issues 1, 5 | Prevents the flat-pop at <28 fps; decals = few draws if merged into extras mesh. |
| M1 | Roughness/metalness variation maps for trim atlas + lot hero materials (worn roads, peeling signs, rusty metal), wired Principled→glTF metallicRoughnessTexture (G=rough, B=metal) | M | Issues 3, 5 | Offline texture gen + builder node work + re-export; channel packing must be verified in a prove render, not assumed. |
| M2 | Baked wear in albedo/vertex space: bottom grime gradient, streaks under signs/fixtures, moss tint — via atlas painting and/or COLOR_0 vertex AO baked in Blender | M | Issue 5 | Vertex AO also fixes eave/ground contact mush from hemisphere light leaking everywhere. Verify three.js enables vertex colours from GLB COLOR_0 before committing to it. |
| M3 | Sky rework: per-TOD gradient stops (lerp zenith+horizon, don't multiply-tint), plus a sun-glow sprite/disc aligned to `SUN_OFFSET` direction | M | Issue 4 | Canvas-texture redraw on TOD change is cheap; sprite must track sun dir in `applyTimeOfDay`/`night.update`. |
| M4 | Normal maps for hero surfaces only (brick/siding/asphalt tiles from existing atlas art) | M | Issue 3 | Only pays on close lot/street views; phone-minification may make it invisible beyond ~30 m — prove before rolling wide. |
| L1 | Full per-chunk lightmap bake (Cycles → lightmap UVs + `lightMap` in three.js), ×4 TOD variants or noon-only + dynamic sun compromise | L | Issues 4, 5 | Storage, UV2 generation, bleed management, and TOD inflexibility fight the dynamic sun; only justified if M2+S3 still read flat. |
| L2 | Per-district reflection probes (PMREM cubemaps blended by position in a custom shader patch) | L | Issue 2 (residual) | Only if the single global env (S3) visibly lies in enclosed streets; likely unnecessary for this art style. |
| L3 | Transmission/refraction glass+water shader | L | — | **Recommend against** on the phone budget; opaque+env Fresnel (S3) is the stylized answer. |

Explicit non-goal: do not chase Cycles-vs-EVEE parity in proves. Pick the
web captures (proof bar) as the look authority; Blender renders become
composition/geometry checks.

## Proof bar (named in-world views; all must pass before "done")

Existing prove cameras from the brief tail plus three new web-only framings.
Each view: Blender prove frame **and** a web `saveShot` capture
(`game.js:5320-5336`, `rogersville-<tod>.png`) at phone viewport
(390×844-class, coarse pointer pixelRatio), same TOD both sides.

1. **`downtown_949`** (existing qa_rebuild4 cam, brief tail) — Noon +
   Golden: 949 brick_tan shell casts a readable shadow on the sidewalk/sign
   shadow present; rail/glass show sky sheen, not black; no emerald/pale
   regressions from palette-fix.
2. **`roadside`** (existing pine prove cam) — Noon: trees ground with cast
   or blob shadows; canopy two-tone tiers read against sky gradient.
3. **`pullguard_*_square/oblique`** (existing slot cams) — Noon: building
   separation slot is shadow-darkened on its west wall at Golden (sun in
   the west), proving long shadows exist, not just tint.
4. **`golden_us72_westbound`** (new, street-level facing the sun's Golden
   preset direction) — Golden: zenith stays blue-ish while horizon warms,
   long building/tree shadows rake the road, metals rim-light, fog colour
   matches sky horizon.
5. **`lot_yard_close_noon`** (new, Turner Lindsey-class hero lot at ~8 m) —
   siding/brick relief or wear gradient visible, boarded glazing reads as
   wood (roughness/plank tonal separation), base contact darkening present,
   no flat mint/white blowout under ACES 0.95.
6. **`dusk_downtown_street`** (new, survival Dusk/Night key via
   `daynight.js`) — scene still readable (hemi floor), glass env reflection
   present, no pure-black metal crush, HUD-less photo capture matches
   manual-T Dusk (single TOD truth, S4).

Pass criteria per view: (a) shadow direction consistent with the preset's
`sunPos` in both Blender and web frames; (b) no crushed-black metal/glass
regions at grazing angles in web capture; (c) governor log shows no
shadow-off step during a 60 s phone-viewport soak of views 4–6, or S5
fallback is visibly active instead; (d) TOD values read back from
`window.__rsw.timeOfDay` match the named preset in both manual and survival
paths.

## Unverified / risks

- glTF exporter defaults (lights off, scalar→factor mapping, COLOR_0 →
  three.js `vertexColors`) were **not** re-verified against the pinned
  Blender 5.x reference in this lane — the builder passes no export args
  (`:18950`), so behaviour is whatever the default exporter does; M1/M2
  must include a one-material round-trip prove before mass conversion.
- Whether S1 (building casters in a 96 m shadow frustum) survives the
  <28 fps governor on a real phone is unmeasured — desktop/headless fps is
  not evidence (project rule). S5 is the pre-planned fallback, not an
  afterthought.
- `daynight.js` vs `game.js` sun-position write order per frame
  (survival `night.update` vs play-loop `SUN_OFFSET` application) was not
  traced beyond the preset-value divergence; S4 should resolve it by
  construction, not by ordering luck.
