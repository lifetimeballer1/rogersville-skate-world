# Rebuild #4 QA checklist (boss, one pass post-build)

Executable after the §1 pipeline. Every item is PASS/FAIL observable; tick in
order, stop at first FAIL in §1–2. References: `REBUILD_RUNBOOK.md` (R),
`MAP_COMPLETENESS_AUDIT.md` rebuild‑#3 section (A), boss script
`%TEMP%\opencode\models\qa_rebuild3.py` (Q). Baselines from #3: packed
40.3 MB, plain GLB 259.7 MB, 2,439 rects, verify 14/14 (A:105-123, commit
b9c0972). Since #3 landed: slice‑19 vegetation (8662e14, **not** in #3,
A:181-185), slice‑18 verified‑already‑fixed (dd2ff24), Survival Phases C/D +
D‑tail (b441bd7, f034bbf, c6fc65d), Phase E **spec only** (ed0ecd3).

**Runtime branches — resolve before §1:**
- [ ] `git status --porcelain`: at checklist time `scripts/build_world_data.py`
      was modified uncommitted. If still dirty and it lands before build →
      runbook §1 refresh is mandatory, not conditional.
- [ ] E1 landed? `git log --oneline -5` + `grep applyDamage web/base.js`.
      Absent → §3 raid item = SKIPPED (expected unless boss lands E1 first).

## 1. Pipeline gates (in order, R §§0-7)

- [ ] **Preflight:** Blender 5.2 `--version` OK; `gltfpack.exe` exists;
      `_rollback_backup\` holds prior GLB + `ground.*` +
      `blender_buildings.json` + `town.json` (R §0). PASS = all present.
- [ ] **Record baselines:** sizes of packed/plain GLB, `ground.bin`,
      rect count (`len(json.load(blender_buildings)["rects"])` = 2439).
- [ ] **Build log:** `build.log` contains `run_all` dict with
      `visual_bytes` > 0, **no `Traceback`** (Blender exits 0 on Python
      exceptions, R §2). Spot stage counts non-zero.
- [ ] **Slice‑19 counts (the #4 delta):** log/stage dict shows Tier2 tree
      placements **989** (was 810; cap 1000, +179 net: 132 east + 48 north,
      −1 at (2575,−3533)), dressing driveways Phase B **812** with
      `tagged_skip_service_B` including the 3 newly skipped north tags
      (886977481/482, 895116722). PASS = 989 and no `budget_skips` spike.
- [ ] **Stage‑1 grading time watch:** stage‑1 now grades all TERRAIN_RECT
      corridors (+57,188 m ribbon vs #3 scope, MODEL_LOOP_BRIEF:549-554).
      PASS = stage‑1 completes; record its wall time from log timestamps.
      FAIL = >2× the #3 stage‑1 duration (from #3 build log if kept) or
      stage‑1 errors — investigate before continuing (grading hang risk).
- [ ] **Bake:** `bake_blender_ground.py` log shows coverage % + road‑delta
      lines, no Traceback; `web/ground.bin`+`ground.json` mtimes updated
      (R §3 — bake **before** chunk).
- [ ] **Chunk→prune→merge:** each log ends `preserved=True`; merge per-reason
      exclusions printed, no refusal (R §4). PASS = all three preserved.
- [ ] **Pack:** flags exactly `-c -vpf -vtf -kn -km` (R §6). Packed size:
      PASS = 39.8–45 MB **and** delta vs #3 40.3 MB reconciles with verify
      `tris_est` change (expected ≈ +130k tree tris − ~0.7k dressing,
      8662e14). FAIL = <39.8 MB (content lost) or >45 MB unexplained.
- [ ] **Extract (plain merged GLB only, R §5):** cross-check line reports
      most rects matched. Rect count PASS = 2,390–2,488 (≈2439 ±2%) or
      delta explained by extractor exclusion log; frontage union intact
      is gated by verify below, not by count alone.
- [ ] **Verify:** `python tools/verify_rebuild.py` → **0 FAIL, exit 0**
      (14 PASS expected as in #3; WARN allowed only for absent intermediate
      GLBs, `verify_rebuild.py:125-130`). Must include `glb.packed`
      (meshopt ext present, `:119-122`), all 5 `frontage.*`, `ground.*`,
      `signs.resolve`, `dressing.schema`.
- [ ] **Pytest:** `python -m pytest tests -q` → all pass (52 at slice‑19).

## 2. Visual QA shots (960×600 EEVEE, Q pattern)

Run Q as-is for the 6 reused views (do not edit the temp script; if adding
views, copy it). Convention: yaw 0=N(+y), 90=E(+x); qa3 eye = ground+1.65 m,
lens 18 (Q:37-45). PASS for reused = each `qa3_<name>.png` exists, non-blank,
and side-by-side vs #3 PNG shows no missing masses/roads/signs/black frames.

| view | eye (x,y) | target (x,y) | lens | eye_h | yaw | PASS observable |
|---|---|---|---|---|---|---|
| downtown_949 (reuse) | 2264.8,−3012.9 | 2288.7,−3015.2 | 18 | 1.65 | ~95 | pulled face + sign legible |
| lot1205 (reuse) | 152.4,−736 | 152.4,−701.7 | 18 | 1.65 | 0 | kit house present |
| se_tail (reuse) | 4308,−3291 | 4346,−3241 | 18 | 1.65 | 37 | SE Tier2 cluster present |
| leemid_crepe (reuse) | 1623.5,−2066.5 | 1743.5,−2066.5 | 18 | 1.65 | 90 | crepe canopy present |
| church_us72e_yaw0 (reuse) | 3097.1,−2921.5 | 3097.1,−2801.5 | 18 | 1.65 | 0 | church + strip vista |
| us72_vista (reuse) | 3097.1,−2921.5 | 3397.1,−2881.5 | 18 | 1.65 | 71 | US‑72 east vista |

Added views (coords derived from prove scripts/logs; per-view eye_h — prove
values, not qa3's global 1.65):

| view | eye (x,y) | target (x,y) | lens | eye_h | yaw | source | PASS observable |
|---|---|---|---|---|---|---|---|
| qa4_veg_east19 | 4169,−3254 | 4211,−3199 | 18 | 9 | 37.4 | prove19 window east (4211,−3199), eye=gained‑centroid−(42,55) (prove19.py:303); s19 log after=3 in 120 m (was 0) | ≥1 oak/dead tree canopy/trunk in frame; bare verge = FAIL |
| qa4_veg_north19 | 1937,4287 | 1979,4342 | 18 | 9 | 37.4 | prove19 north densest gained (1979,4342); s19 log after=2 in 120 m (was 0) | ≥1 gained tree visible; bare = FAIL |
| qa4_aged_tl17 | −86,1213 | −67,1238 | 28 | 5.5 | 37.2 | prove17 TLHOUSE aged+boarded at (−67.4,1237.6) (s17.log); eye=house−(19,25) (prove17.py:278) | faded (non‑white) siding **and** plank boards over windows |
| qa4_dress_tailB | 383,2805 | 352,2812 | 18 | 2.1 | 282.5 | prove_dressing SITE tail pts (372.4,2811.4)→(334.9,2812.5), Co55 way 7779012 (s15.log); cam formula prove_dressing.py:165-169 | gravel driveway ribbon continuous road→house, flush, no float/gap |

## 3. Functional smoke (live page, probes = `window.__rsw`)

One scenario each; PASS/FAIL as written. Console: 0 errors throughout.

- [ ] **Title entries:** `play-btn` (timed skate), `free-btn`, and
      `survive-btn` (`game.js:3834-36`) all start; `state.mode==='play'`
      after each (`__rsw.state`, `game.js:4712`).
- [ ] **Timed run:** clock counts 2:00→0 from wall time; at 0 result screen
      shows **Tricks list** rows landed that run (`#trick-log` visible,
      `game.js:65-76`); ollie probe: set `__rsw.input.ollie`, land, trickLog
      length >0 (`game.js:4752`).
- [ ] **Free skate build:** Build button visible only in free skate
      (`game.js:4548`); `__rsw.toggleBuild()` → place fence via
      `__rsw.basePlaceAt` at site → `__rsw.base.listPieces()` count +1 and
      wallet deducted once (`__rsw.inventory`); place gate, `__rsw.toggleGateAt`
      flips (`__rsw.gateState()`), gate visual count changes
      (`__rsw.gateVisualCount()`). Reload page → pieces + wallet persist.
- [ ] **Survival Day 1:** `survive-btn` → HUD DAY 1, 4:00 clock, spawn at
      entrance, `__rsw.survival.loot` nodes visible; hold use at a node →
      haul >0 (`survival_hud.js` haul panel); timer end → result shows haul
      weight + stops/3, trick log **hidden** (`game.js:65`).
- [ ] **Nightfall raid (BRANCH):** if E1 landed (see top): on a raid night,
      Golden/Dusk toasts appear and perimeter hp drops per spec table
      (`__rsw.base.listPieces()` hp); repair restores. If E1 absent → SKIPPED.
- [ ] **Traffic:** timed run, `__rsw.trafficCars.length > 0` (`game.js:1701`);
      sample a car position twice 2 s apart → moved; no car–player overlap
      pass-through (braking profile gaps 1.2 m veh / 2.0 m rider,
      `game.js:1721-28`).
- [ ] **Camera:** drive toward a downtown building and orbit 360° →
      `__rsw.camera.position` never inside any `__rsw.town.buildingBB`
      box (clamp, commit 434faa0); open-road framing unchanged.
- [ ] **Golden (TOD):** press T / `__rsw.timeOfDay` cycles to Golden preset,
      exposure/warm fog visibly applied, no error (`game.js:4665`); in
      survival, T disabled and daynight phase drives light instead.

## 4. Publish / rollback (R §§8-9)

- [ ] Commit built assets + push to `feat/rogersville-skate-world` (or main);
      Pages gate `enabled=true` green — silent skip if source ≠
      "GitHub Actions" (R §8). PASS = deploy job ran, not skipped.
- [ ] Live checks (`$B` = live base, R §8): `200` for `/`,
      `assets/imported/rogersville_blender.glb` (Content-Length ≈ local
      packed size ±0.1 MB), `web/ground.json` (bounds match local),
      `web/blender_buildings.json` (rect count = local count),
      `assets/textures/signs/discount_store.png`,
      `data/game/base_pieces.json` (200), `data/game/base_sites.json`
      (site records = local count, 8 at checklist time).
- [ ] **MD5:** local vs live packed GLB MD5 identical (R §8 snippet).
- [ ] **Rollback if any live check FAILs:** restore `_rollback_backup\`
      (GLB, `ground.*`, `blender_buildings.json`, `town.json`), commit, push
      (R §9); re-run live checks above before re-attempting publish.
