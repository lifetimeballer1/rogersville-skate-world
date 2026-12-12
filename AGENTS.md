# Rogersville skate world — agent onboarding

Stylized 3D Rogersville, AL (focus rect around Turner Lindsey Rd / US-72 / downtown).
Blender is a **procedural world/asset factory** that exports GLBs; Godot is the runtime (later).
Everything modeled must trace to Street View imagery, satellite, or OSM. No invented objects.

**Scope: this world only.** Do not copy, port or integrate anything into Midnight Manor 2
without an explicit request.

## Build

```powershell
# code checks (fast, always run these)
python -m py_compile src/rogersville_world/blender_scene.py
python -m pytest tests -q            # currently 37 passing

# full world rebuild (headless, ~90 s, writes GLB + .blend)
& "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" --background --python scripts/build_in_blender.py
```

Inside a *live* Blender session, purge the `rogersville_world` modules **in a separate call**
before `runpy.run_path("scripts/build_in_blender.py")["run_all"]()`, and reload `geo` before
`blender_scene`. Stale modules silently revert work — verify stage return dicts show the new counts.

Audit (pure-Python stage-1 mirror of road/terrain decisions; rerun after any road/terrain change):

```powershell
python scripts/audit_road_terrain.py    # writes data/road_terrain_audit_failures.csv
```

## Hard invariants

- **Plain GLB only.** Draco / `EXT_meshopt_compression` are broken in the Godot 4.7.2 importer.
- **One live Blender at a time.** A single `.blend` is the working world; serialize every write.
  Code-only agents never call Blender — the boss/integration slot owns the live session.
- **Render evidence, not counts.** Placement counts are python-simulated; a view only passes when
  a render (`audit_renders/bl_*.png`) matches the Street View partner (`sv_*.png`) at ≥7/10.
- `_add_box` takes z as a **base**, not a centre. Imported Quaternius materials need alpha = 1.
- Placement guards: >8 m from road centreline, >11 m from building footprint, pairwise spacing per
  pass (5–9 m). Corridor rules: county-road shoulders are rural (grass + ditch, no concrete walk);
  downtown Lee / US-72 / Co.91 keep tier1 sidewalks.

## Layout

- `src/rogersville_world/blender_scene.py` — all build stages (~14k lines), the main file.
- `src/rogersville_world/{geo,terrain_math,road_mesh,skate_kit}.py` — geo helpers, elevation,
  road cross-sections, named archetypes.
- `scripts/build_in_blender.py` — stage registration (s15–s24) and `run_all` order.
- `docs/ASSET_FEEDBACK.md` — AF work-order ledger (action ladder RECOLOR > RESCALE > REDESIGN > NEW).
- `docs/RECONSTRUCTION_CONFIDENCE.md` — per-spot confidence.
- `assets/imported/*.zip` — CC0 packs (Quaternius nature, Kenney suburbia) kept on disk, not
  tracked (the web preview refuses `.zip`); extract them into `extracted/`, which is gitignored.
- `web/game.js` — the browser test build (third person, three.js); its player kit is the
  Blender kit ported number for number. `web/three.module.js` is vendored three.js r169 (MIT,
  `web/three.LICENSE.txt`) — do not edit it.

## Not in the repo (regenerable / local evidence)

`rogersville_skate_world.glb`, `rogersville_collision.glb`, `*.blend` and `audit_renders/`
(Street View thumbnails) are gitignored. Rebuild the first three with the command above; Street View
thumbnails are fetched by `scripts/fetch_streetview_us72.py`.

## Workflow

Boss reviews evidence and commits; code-only slices run in parallel; one serialized Blender
rebuild+render slot; a critic scores every view against Street View and issues AF orders for <7.
Do not commit, push or deploy unless asked.
