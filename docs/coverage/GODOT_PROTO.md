# Godot 4 web prototype — evidence and verdict

Prototype (text files in `tools/godot_proto/`): `project.godot` (gl_compatibility),
`main.tscn` (player box + camera + ground plane body), `main.gd` (WASD move,
gravity, downward raycast ground snap), `export_presets.cfg` (Web, single-threaded:
`variant/thread_support=false`, so it runs on GitHub Pages without COOP/COEP).
Tested with Godot 4.7.2.stable (`--headless --editor --quit` import, then run/export).

## Import A/B (the gating question)

| input | result | time | artifacts |
|---|---|---|---|
| shipped meshopt pack (`rogersville_blender.glb`, 16.3 MB, EXT_meshopt_compression) | **IMPORT FAILED** — `Error importing 'res://packed.glb'`, `gltf_document append_from_file err != OK` | 4.5 s | `.md5` stub only |
| plain Blender GLB (106 MB) | imported OK | 16.2 s | `.scn` 50.9 MB + 36 textures |

Godot's glTF importer does not accept the meshopt-compressed pack that the
three.js build ships. A Godot build must use the plain GLB (or a Draco pack,
which Godot 4.7.2 also handles poorly per project experience).

## Player proof (headless run, plain-GLB project)

```
PROTO_OK ready, player at (0.0, 3.0, 0.0)
PROTO_LANDED at y=0.0 frame=1
```
Fall + raycast snap + WASD movement pattern works in ~45 lines of GDScript.
That is the *movement kernel* only — the shipped game additionally has five
animated vehicle rigs, grade physics, ollie/spin/grind scoring, camera work,
photo spots, HUD/title/pause flow and save-best (~3,050 lines in `web/game.js`),
all of which a Godot port rewrites from scratch. Collision at runtime would
re-use the same baked data files (`web/ground.bin`, `web/blender_buildings.json`)
ported to GDScript; generating trimesh collision from the 345k-tri terrain
mesh at load is the slow path and was not attempted.

## Web export

`--export-release Web` succeeded (single-threaded preset, templates 4.7.2.stable
present locally):

| output | size |
|---|---|
| index.pck (includes imported plain GLB) | 52.16 MB |
| index.wasm | 37.68 MB |
| total first download | **~90 MB** |

three.js build for comparison: page + three.module.js ~1.4 MB, packed GLB
16.3 MB, town/ground data ~6 MB → ~24 MB, and the GLB is already proven to
render, ground-snap and collide (see WEB_PERF.md runtime tests).

## Browser run of the Web export

Served `web_export/` locally to headless Chromium (SwiftShader): the
single-threaded build boots without COOP/COEP headers (GitHub Pages viable),
`PROTO_OK` and `PROTO_LANDED` appear in the console within ~2 s of page
load (localhost), zero console errors, and a screenshot shows the rendered
frame (clear colour + player box; the proto's hand-placed camera aims too
high — the box sits at the top edge. Cosmetic proto flaw, not an engine
failure; a real port uses look_at).

## Verdict

Godot web is *feasible* (import of plain GLB + export both work) but strictly
worse for this game today: incompatible with the optimized meshopt asset,
~90 MB download vs ~24 MB, and a full gameplay rewrite for no measured
fps/collision gain. Keep three.js. Revisit only if a future requirement
needs the Godot runtime itself (e.g. Midnight Manor integration), using the
plain GLB pipeline proven here.
