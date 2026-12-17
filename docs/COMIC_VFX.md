# Comic-book VFX pass

Two new modules and one lab page. Nothing existing was edited, so this lands
beside the current `visual_post.js` chain rather than replacing it: the switch
is one line in `game.js` when the look is approved.

| File | What it is |
|---|---|
| `web/comic_look.js` | Telltale-style ink + cel shading post chain. Same API as `visual_post.js`. |
| `web/vfx.js` | Physics-driven particles and drawn impact rings. |
| `web/comic_vfx_test.html` | Lab page: a street corner, every look, every effect, live sliders. |

Open the lab at `/web/comic_vfx_test.html` on the deployed site (or from a
local static server at the repo root — the import map points at
`/web/three.module.js`).

## The look

`comic_look.js` keeps the filmic chain's structure — HDR scene target, bright
pass, separable blur, one composite that owns ACES and sRGB — and adds:

- **Ink from a normal + depth prepass.** A second render of the scene at half
  resolution with three's own `MeshNormalMaterial` as `scene.overrideMaterial`,
  into a target that also carries a `DepthTexture`. Depth breaks give
  silhouettes; normal breaks give folds, corners and awning edges. Using three's
  material rather than a hand-written override shader is deliberate: it keeps
  skinning and morph targets, so characters pass through the prepass correctly.
- **Cel bands.** The composite quantises value into 2–6 bands with a
  controllable edge softness, then re-applies the hue, so the image reads as
  drawn without going posterised.
- **Hatching and print halftone.** Screen-space line families and a rotated dot
  lattice, both driven by the toned value, both off at zero.
- **Hand-drawn wobble.** The ink lookups are sampled through a slow noise field,
  so lines drift like a brush. The scene itself is never offset.
- **Comic impact.** `comic.impact(x, y, strength)` draws a hard ring and a
  two-frame white flash at a screen point — the landing beat.

Five starting points ship in `STYLES`: `telltale` (the default), `inked`,
`halftone`, `noir`, `clean`. Every term is still overridable per call.

### Quality tiers

| Tier | What runs |
|---|---|
| 2 (high) | prepass ink, bloom, cel bands, hatch, halftone, wobble, 4x MSAA |
| 1 (low) | luma-only ink from the colour buffer, no prepass, no bloom, 2x MSAA |
| 0 (off) | `renderer.render(scene, camera)` — a true off path |

Tier 1 is the safety net for the existing auto-quality governor: it keeps the
drawn look at a fraction of the cost.

## The particles

`vfx.js` is a fixed-pool, GPU-instanced system. Particles are records in
parallel typed arrays; nothing is allocated in the frame loop. Three pools —
additive cards, alpha cards, additive streaks — plus a small ring pool, so the
whole system is about four draw calls.

Motion is real: gravity, frame-rate-independent exponential drag, ground
bounce on the spot's own plane, and a cheap swirl field (three sines, no
texture fetch) for air drift. The art is drawn-by-script to match the rest of
the game: firm-edged daub cards, not airbrushed blobs, and rings with a
hatching band and an uneven radius so they read as ink on paper.

Emitters: `dust`, `sparks`, `gravel`, `splash`, `embers`, `smoke`, `ring`, and
`impact(point, { kind })` which picks the right mix for `ground`, `metal` or
`water`. `embers` and `smoke` return a handle with `update(dt)` and `stop()`.

`setPreset(name)` retints per time of day, matching the game's existing
`Dawn / Noon / Golden / Dusk / Night` presets.

## Wiring it into `game.js`

The comic chain is a drop-in for the post chain. `game.js` already does:

```js
try { post = createVisualPost({ renderer, scene, camera }); }
catch (err) { window.__rsw.visualError = 'post: ' + err.message; }
```

Swap the factory, and `post.render()` / `post.setSize()` / `post.setQuality()`
at lines 471–476, 2849, 7723 and 10375 keep working unchanged:

```js
import { createComicLook } from './comic_look.js';
import { createEffects } from './vfx.js';

// replace the createVisualPost line
try { post = createComicLook({ renderer, scene, camera }); }
catch (err) { window.__rsw.visualError = 'post: ' + err.message; }

// after the town's ground sampler exists, so particles land on real ground
const vfx = createEffects({ scene, camera, ground: (x, z) => groundHeight(x, z) });
post.setPrepassHidden([vfx.group]);   // keep translucent cards out of the ink
```

Then, in `applyVisualQuality()` (line 2847), step the effects with the same
tier the post chain gets:

```js
if (vfx) vfx.setQuality(q);
```

and in `setTimeOfDay` (line 7670), follow the preset:

```js
if (vfx) vfx.setPreset(name);
```

In `frame()` (line 10375), before the render:

```js
if (vfx) vfx.update(dt, t * 0.001);
```

### The gameplay hooks worth wiring

Each is one call at a site the game already has:

| Moment | Call |
|---|---|
| Landing, hard landing | `vfx.impact(point, { kind: 'ground', power: speed / 8 })` + `post.impact(0.5, 0.45, 0.5)` |
| Grind start, rail contact | `vfx.impact(point, { kind: 'metal', power: 0.8 })` |
| Bail | `vfx.gravel(point, { count: 26, power: 3.4 })` + `vfx.dust(point, { count: 26, power: 1.7 })` |
| Wheel spray on asphalt | `vfx.dust(point, { count: 6, power: 0.5 })` |
| Riding into the creek | `vfx.impact(point, { kind: 'water' })` |
| Campfire (survival) | `const fire = vfx.embers(point, { rate: 14 })` then `fire.update(dt)` |
| Burning crate | `vfx.smoke(point, { rate: 7, scale: 1.4 })` |

`vfx.cameraWall(camera, dt)` is available for the camera-jam case, but it is
the one hook that guesses: it fires when the camera drops into the ground
plane, which is a proxy for being jammed. Wire it only if the camera pop is
worth chasing.

## What was and was not verified

- Both modules were parsed by `node --check` in CI (see the run on the
  `vfx-check` branch), and the lab page's module script with them.
- Nothing here has been rendered. The composite shader, the prepass and the
  particle shaders have not run on a GPU in this environment, so the first look
  in the lab is the real first look. Expect to tune `inkWidth`, `inkDepth` and
  `inkNormal` per scene: they are the three terms that decide whether the line
  work reads as drawn or as noise.
- The lab page is the place to do that tuning. It exposes every term as a
  slider and prints the live pool counts and prepass size.
