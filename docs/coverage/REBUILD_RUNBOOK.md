# World rebuild runbook (boss slot)

Ordered, copy-paste pipeline for rebuilding the shipped web world on this
Windows box: Blender build → ground bake → chunk → prune → merge → collision
extract → gltfpack → verify → deploy. Every command/flag below was checked
against the cited source line on 2026-12-14. Repo root for processes is the
real path (the junction path is the same tree):

```powershell
$R = "C:\Users\Bubs\.gemini\antigravity\scratch\rogersville-skate-world"
Set-Location $R
```

## Contradictions found while verifying (read first)

1. **"Plain GLB only" vs meshopt web pack.** `AGENTS.md:56` bans
   `EXT_meshopt_compression` because it breaks the *Godot* importer. The web
   game is three.js and decodes meshopt natively (`web/game.js:2073`
   `setMeshoptDecoder`), and the shipped `assets/imported/rogersville_blender.glb`
   is meshopt-packed. The plain rule applies to Godot assets, not this pack —
   do not "fix" the web GLB to plain.
2. **Blender version.** Studio docs reference Blender 5.3 (baku lane), but the
   build tooling docstrings pin 5.2 (`tools/build_player_variants.py:4`) and
   only 5.2 is installed here (`C:\Program Files\Blender Foundation\Blender
   5.2\blender.exe`, verified; no 5.3 directory). This runbook pins 5.2.
3. **Pack flags.** `docs/coverage/WEB_PERF.md:180` documents only `-kn -km`
   for the per-node pack. The boss pipeline flags are the superset
   `-c -vpf -vtf -kn -km` (each verified in `gltfpack -h`: `-c` compressed
   output, `-vpf` float positions, `-vtf` float texcoords, `-kn` keep named
   nodes, `-km` keep named materials/meshes). Byte counts in
   `PERF_MERGE_PROTO.md` used `-cc` trials — do not reuse them for this pack;
   at boss flags the t12 subset measured orig 48.2MB vs merged-750 63.3MB.
4. **Interiors vs collision.** The rebuild will contain the open church/shop
   shells (`_add_oriented_building_open`, blender_scene), but collision rects
   extracted in step 7 are filled hulls, so doorways stay blocked in-game
   until the stopped interiors-collision lane resumes. Visual entry ≠ playable
   entry yet.
5. **Ground bake input.** `tools/bake_blender_ground.py:31,263` defaults to
   the pre-chunk plain GLB and reads the `Terrain_Rogersville_5Mi` node
   (`:33`). Bake **before** chunking rewrites that node into tiles.

## 0. Preflight + rollback backup

One live Blender at a time (`AGENTS.md:58`); the build runs in its own
background process. Never overwrite the original Game Assets blend (that rule
is for the player-asset lane; this pipeline writes `rogersville_skate_world.blend`
via `save_compressed_world`, blender_scene.py:1793-1800).

```powershell
& "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" --version
Test-Path "$env:TEMP\opencode\gltfpack.exe"
$BK = "$R\_rollback_backup"; New-Item -ItemType Directory -Force $BK | Out-Null
Copy-Item assets\imported\rogersville_blender.glb $BK\
Copy-Item rogersville_skate_world.glb $BK\ -ErrorAction SilentlyContinue
Copy-Item web\ground.json,web\ground.bin,web\blender_buildings.json,town.json $BK\
```

## 1. (Conditional) refresh world data

Only if `data/world/` inputs changed: `python scripts/build_world_data.py`
(regenerates collections + `dressing.json` + `build_report.json`;
`scripts/build_world_data.py:250` argparse, `--osm/--census/--out`).

## 2. Headless Blender build

Entrypoint `scripts/build_in_blender.py` runs all stages in order
(`run_all`, `:56-112`), saves the compressed blend (`:95`), exports the plain
visual GLB `rogersville_skate_world.glb` plus `rogersville_collision.glb`
(blender_scene.py:17758-17762). The script hardcodes the real repo ROOT
(`build_in_blender.py:8`), so invoke it from anywhere.

```powershell
& "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" --background `
  --python scripts/build_in_blender.py 2>&1 | Tee-Object -FilePath build.log
```

**Log check (exit code lies — Blender exits 0 on Python exceptions):**
the run must print the `run_all()` dict (`build_in_blender.py:115-116`)
containing `'visual_bytes': <n>` (from `export_world_glbs`,
blender_scene.py:17762) and must contain **no `Traceback`**. Spot-check a
few stage counts in the dict are non-zero.

## 3. Ground bake (before chunking — see contradiction 5)

```powershell
python tools/bake_blender_ground.py
# positional args: [glb] [out_dir], defaults rogersville_skate_world.glb + web/
# (tools/bake_blender_ground.py:263-264); writes web/ground.bin + ground.json (:316-321)
```

Needed whenever terrain/roads geometry changed — i.e. every full rebuild
(stage 1 reruns terrain+roads). Accept when the log shows coverage % and
road-delta lines with no Traceback.

## 4. Chunk → prune → merge (plain GLBs only)

```powershell
python tools/chunk_glb.py --input rogersville_skate_world.glb `
  --output rogersville_skate_world_chunked.glb
# args: tools/chunk_glb.py:267-270 (--span defaults 800 m)
python tools/prune_glb.py rogersville_skate_world_chunked.glb `
  rogersville_skate_world_chunked.pruned.glb
# positional src dst (tools/prune_glb.py:3); asserts no skins/animations (:11)
python tools/merge_chunks.py --input rogersville_skate_world_chunked.pruned.glb `
  --output rogersville_skate_world_merged.glb --cell 750
# args: tools/merge_chunks.py:236-240; refuses packed/quantized input
```

Checks: chunk log ends `preserved=True`; merge log `preserved=True` with
per-reason exclusion counts. Merge orphans the merged source nodes in JSON;
gltfpack drops unreferenced data at pack time.

## 5. Collision re-extract (on the merged PLAIN glb)

```powershell
python tools/extract_blender_buildings.py `
  --glb rogersville_skate_world_merged.glb --out web/blender_buildings.json
# args: tools/extract_blender_buildings.py:254-256 (defaults: plain visual
# GLB, town.json, web/blender_buildings.json)
```

The extractor reads accessor BIN directly, so it must run on a plain GLB —
running it on the packed file produces garbage rects. Accept when the
cross-check line reports most rects matched to town bboxes.

## 6. Pack (meshopt, pipeline flags)

```powershell
& "$env:TEMP\opencode\gltfpack.exe" -i rogersville_skate_world_merged.glb `
  -o assets\imported\rogersville_blender.glb -c -vpf -vtf -kn -km
```

## 7. Verify (must be all PASS before publish)

```powershell
python tools/verify_rebuild.py
python -m pytest tests -q
```

`verify_rebuild.py` exits nonzero on any FAIL: packed GLB counts/size,
slice-6 frontage rects at the pulled face (6.55 m from Co91 way 7783603,
`blender_scene.py:1805-1814,2226-2243`), ground bounds covering the chunk
union, sign PNG resolution, dressing schema. Baseline on the pre-slice-6
shipped assets (2026-12-14): 7 PASS / **5 FAIL (all frontage)** / 2 WARN,
exit 1 — that red frontage block is the expected pre-rebuild picture.

## 8. Deploy + live verification

Pushing to `feat/rogersville-skate-world` or `main` triggers
`.github/workflows/pages.yml` (`:4-5`), which re-exports town data (`:28`)
and stages exactly: `index.html`, `town.json`, `web/`, `data/game/base_sites.json` +
`data/game/base_pieces.json` (base module data, fetched by `web/base.js` as
`/data/game/*.json` from the site root), `assets/textures/signs/`,
`assets/textures/trim_*.png`, `assets/imported/*.glb`, `assets/imported/Textures/`,
`assets/player/*.glb`, `assets/player/vehicles/*.glb` (`:31-43`). First
confirm the Pages-source gate goes green (`enabled=true`, `:44-63`); if
Pages source is not "GitHub Actions" the deploy job is skipped silently.
Base URL: `https://lifetimeballer1.github.io/rogersville-skate-world/`
(repo remote `lifetimeballer1/rogersville-skate-world`).

```powershell
$B = "https://lifetimeballer1.github.io/rogersville-skate-world"
curl.exe -sI "$B/" ; curl.exe -sI "$B/assets/imported/rogersville_blender.glb"
curl.exe -s "$B/web/ground.json" ; curl.exe -sI "$B/web/blender_buildings.json"
curl.exe -sI "$B/assets/textures/signs/discount_store.png"
curl.exe -s "$B/data/game/base_sites.json" ; curl.exe -sI "$B/data/game/base_pieces.json"
# md5 spot-check (local vs live must match):
Get-FileHash assets\imported\rogersville_blender.glb -Algorithm MD5
curl.exe -s "$B/assets/imported/rogersville_blender.glb" -o "$env:TEMP\live.glb"
Get-FileHash "$env:TEMP\live.glb" -Algorithm MD5
```

## 9. Rollback

Restore from `_rollback_backup\` (step 0): copy back
`rogersville_blender.glb`, `web/ground.*`, `web/blender_buildings.json`,
`town.json`, commit, push — Pages redeploys the previous asset set.

## Dressing consumption (next Blender pass)

`data/world/dressing.json` (982 records) is scene-frame and schema-ready:

- **Driveways, tagged** (`src:["osm"]`, conf measured/estimated): real OSM
  geometry. The 15 emitted records carry `extended:true` — the OSM way
  stopped short of the footprint and the builder extended the nearer end to
  the footprint edge; treat the extension segment as estimated, the rest as
  measured.
- **Driveways, derived** (`derived:true`, conf estimated): 2-point straight
  connectors from footprint edge to road centreline (shortest-distance rule,
  2–40m). These are centreline *hints*, not surveyed edges — they can cross
  neighbouring parcels/fences. Place as flat ribbons reusing
  `_add_drive_ribbon` (blender_scene.py:729) at the hinted width/material
  (default gravel), flush like the existing driveway corridors.
- **Fences** (4): tagged polylines, measured.
- **Mailbox/hydrant/bin**: zero records — the OSM snapshot has no tagged
  mailboxes or hydrants and its only 2 waste baskets fall outside the town
  corridor. Do not scatter invented props; new tags can appear here later
  via the same builder rules.
- **No collision:** dressing carries none by design — place it in visual
  collections only, never the collision collection or rect extraction.
- **Merge-friendly:** keep dressing geometry static and on existing atlas
  materials; the merge step absorbs static prims by material at packing
  time (transparent materials would be excluded there — keep dressing opaque).
