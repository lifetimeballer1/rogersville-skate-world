# SWARM3 — REBUILD_RUNBOOK §3/§5 numeric exit-bars fill-in spec (runbars lane, spec only)

Scope: exact numeric exit-bar text for `docs/coverage/REBUILD_RUNBOOK.md`
§§2–7, filling the `<bar>` placeholders left by `SWARM3_20261214_runrewrite.md`
(§Exit-code bars, its §3/§5 bullets) and the unfilled numerics in
`SWARM3_20261214_runbookfix.md` (§3/§5 rows), at HEAD `726782d` (per brief;
junction read-only). **No runbook or checklist edit, no tool run, no Blender
in this lane.** Diff snippets below are PROPOSED TEXT for the T2 applier
(runrewrite slice order); nothing is applied here. Every literal was
re-read in its tool this pass; `file:line` cites inside this spec are
audit-time evidence only (this spec, like its siblings, sits outside the
runtrip tripwire scope).

## Verdict

**READY to fold into T2, with 4 numerics flagged PROPOSED (below).** The
checklist already supplies measured bands for §5 rect count (2,390–2,488),
§6 pack size (39.8–45 MB), and §7 verify (14 PASS); chunk/merge `preserved=`
literals and prune's counts line are exact tool prints. What neither prior
lane could fill — bake `max_abs_err`, bake road-delta limits, extract
matched ratio — has no threshold inside any tool (all three tools print
and exit 0; see table sources), so those values are anchored to the
nearest measured logs on record (checkpoint median/coverage, FLOAT_ROAD
terrain-only coverage, slice-6 matched count, widened-footprint ghost
rate) and labelled PROPOSED. A proposed bar that the first measured boss
rebuild misses is a STOP-and-escalate, never a bar edited to fit
(runrewrite Risk 5) — that confirmation rebuild is in the proof bar, not
optional. One inherited band is suspect for the merged pipeline: the
39.8–45 MB pack band descends from the unmerged-era #3 baseline (40.3 MB);
the merged pack must be re-measured at that same rebuild before T3
(Risk 2). The QA checklist's own stale gate phrasing (its :42–43 "each log
ends `preserved=True` … all three preserved") is replaced in §Stale-phrase
replacements, alongside the runbook's identical error at its :109.

## Glossary (6)

- **Exit-bar** — per-step MUST: literal log substring(s) + `$LASTEXITCODE`
  expectation + numeric threshold(s). "Looks fine" / "most" / "shows lines"
  are banned phrasings, not bars.
- **Measured bar** — threshold copied from a checklist band or a recorded
  measured log at a named commit. Ready to paste as-is.
- **Proposed bar** — threshold with no tool/checklist precedent, anchored
  to the nearest measured log and labelled PROPOSED wherever it appears.
  Needs the first-rebuild confirmation in the proof bar before T3.
- **Record-only field** — a printed numeric the operator must transcribe
  into the rebuild log but which has no PASS/FAIL threshold (e.g. bake
  `[old]` road delta, merge draw-call estimate).
- **Stale phrase** — acceptance prose that is false of the tool prints
  today ("ends `preserved=True`", "most rects matched", "7 PASS / 5 FAIL"
  baseline). Replacements in §Stale-phrase replacements.
- **Outer sanity band** — a wide warning range inside a tool (extract
  100–4000 rects). Absence of its WARNING is never the gate; the tighter
  exit-bar band inside it is.

## Per-step exit-bar table (file:line = tool print checked this pass)

Status: **MEAS** = measured-sourced, paste as-is · **PROP** = proposed
fill-in (proof-bar confirmation required) · **REC** = record-only.

| § | Bar (exact, paste-ready form) | Source print / band | Status |
|---|---|---|---|
| §2 Blender build | Log MUST contain nested `'glbs': {'visual_bytes': <n>0, 'collision_bytes': <m>0}` (bare substring insufficient; `collision_bytes` absent ⇒ STOP-investigate, collection is non-empty at HEAD), MUST NOT contain `Traceback`; spot stage counts ≠ 0. `$LASTEXITCODE` always 0, ignored. (Unchanged from runrewrite C13/C14 — restated so §3's plain-GLB input is gated here.) | `print(run_all())` + return dict `"glbs"` (`scripts/build_in_blender.py` `run_all`); `"visual_bytes"`/`"collision_bytes"` keys in `export_world_glbs` (`src/rogersville_world/blender_scene.py`) | REC (n,m transcribed) |
| §3 Bake — input | Plain GLB only, before chunking (Contradiction 5). `GLB:` line MUST name `rogersville_skate_world.glb`, size > 0 MB; `terrain:` verts/tris > 0; `road/bridge nodes used (N)` N > 0 and `roads:` tris > 0. Node-not-found on chunked input = expected raise signature, not a pass. | `tools/bake_blender_ground.py:265` GLB line, `:287-290` terrain, `:295-297` road nodes/tris; `NODE_NAME` `:33` | MEAS (structure) |
| §3 Bake — coverage | BOTH `coverage:` lines (write-time and validation-4) MUST agree and show **≥ 99.90%** cells valid. Below 99.90% = STOP. | Prints `bake_blender_ground.py:308-309` and `:369-371` (`{valid}/{size} cells ({pct:.2f}%)` + `ground.bin` bytes). Measured floor: terrain-only raster 99.94% (`docs/coverage/FLOAT_ROAD_AUDIT.md:157,199`); final max-blend grid measured "100% coverage" (`docs/coverage/CRITIC_CHECKPOINT_20261214-1024.md:38-39`). Bar sits 0.04pp under the terrain-only floor — final grid is terrain∪roads (`:300-305` fmax), so it cannot legitimately grade below its terrain component. | MEAS-anchored (99.90 derived, see Risks) |
| §3 Bake — validation verts | `validation vertices: n=300 … max_abs_err=` **≤ 0.5000 m** AND `mean_abs_err=` **≤ 0.0500 m**. `n<300` (sampler starved, `:328` tries<100000) = STOP, the err sample is not the designed 300. No `Traceback`. | Print `bake_blender_ground.py:338-339`; sample target `while len(sx) < 300` `:328`. 0.50 m anchor = the tool's own road-defect threshold (`>0.5m` pct, `:256-258,365-366`); grid is STEP 3.0 m / int16-cm (`:38,312-313`) and road max-blend knowingly grows terrain-vertex error near roads (`:11-12` header). | **PROP** (max anchored; mean has no log precedent) |
| §3 Bake — road delta [new] | `road delta [new]: n=<N> (>0)` AND `median=` within **±0.050 m** AND `p90=` **≤ 0.500 m** AND `>0.5m=` **≤ 1.00%**. Any breach = STOP. `[old]` line is comparison-only (REC; `no grid` acceptable when no matching-size previous grid, `:360-362`). | Print `bake_blender_ground.py:364-366`; stats def `:239-258` (median/p90 are signed deltas; >0.5m is the built-in defect cut). Measured anchor: median 0.006 m (`CRITIC_CHECKPOINT_20261214-1024.md:38-39`, same at `-1154.md:22`). | **PROP** anchored to measured median 0.006 |
| §3 Bake — road points + write | All 4 `road point (…)` lines MUST show a numeric `new=`, never `new=…sentinel` (sentinel fallback prints nearest cell `:352-354` = STOP). `wrote …ground.bin (<B> bytes)` B MUST equal `cols*rows*2` from the `grid:` line, `ground.json` written. `max-blend: coverage <before> -> <after>` MUST satisfy after ≥ before (fmax monotone), road-covered cells > 0. Exit 0 necessary, never sufficient — the tool prints, never gates. | Road points `ROAD_POINTS` `:41-42`, prints `:344-357`; write `:316-323`; blend `:298-305`; cols/rows `:271-274`; §7 re-checks bin size (`tools/verify_rebuild.py:282-284`). | MEAS (structure-equality) |
| §4 Chunk | Log MUST **contain** literal `preserved=True` on the `total tris (scene-reachable occurrences): in=<N> out=<N> preserved=<bool>` line — it is **not** the last line; `unchunkable occurrences: <U>` + per-node reason lines follow and MUST be transcribed/reviewed. `preserved=False` = STOP, discard output, despite exit 0 and a written file. `output:` bytes > 0; `chunked occurrences`/`tile meshes`/`max tile-bbox overshoot` REC. `$LASTEXITCODE==0` necessary, not sufficient. | `tools/chunk_glb.py:541-542` preserved print, `:543-545` unchunkable block follows, bare `main()` `:548-549` (exit-0-on-False), `:530-539` output/counts | MEAS |
| §4 Prune | **No `preserved=` line exists — do not expect one.** Gate = exact counts line `nodes <K> kept (of <T>), meshes <M> kept, wrote <dst> <bytes> bytes` with K ≤ T, bytes > 0 and equal to dst file size; REC K/T/M. Exit nonzero on `unexpected skins/animations` assert / missing argv. | `tools/prune_glb.py:48` sole print; assert `:11`; positional argv `:3` | MEAS |
| §4 Merge | Log MUST contain `preserved=True` on `total tris (scene-reachable): in=<N> out=<N> preserved=<bool>` — absence = FAIL (False is impossible: `SystemExit` refusals on packed input / conservation failure precede the print). NOT last line: `estimated draw calls … before=<A> after=<B>` follows (REC both). `excluded nodes: <n> tris <t> reasons: {…}` MUST be transcribed to the rebuild log. Output bytes > 0. | `tools/merge_chunks.py:785` preserved, `:786-787` draw calls follow, `:772` exclusions, refusals `:262,483,734` (grep this pass) | MEAS |
| §5 Extract — input | `--glb rogersville_skate_world_merged.glb` MUST be passed explicitly, every run. Never bare (default is the plain GLB, a different `EXCLUDE_RE` classification path), never the packed GLB (no guard in tool; garbage rects). `--town/--buildings/--roads` defaults documented in the step. | Argparse defaults `tools/extract_blender_buildings.py:458-462` (plain default `:458`); `EXCLUDE_RE` `:51-55` | MEAS |
| §5 Extract — counts | `included: … (rects kept after 3-6pt + exact-dup filter: <R>, dupes dropped: <D>)` MUST satisfy **2,390 ≤ R ≤ 2,488** (= 2,439 ±2%). `mesh nodes:` / `components examined` / `excluded by name` / `rejected by size/height` REC. `wrote … (<bytes> bytes)` > 0 and a recount `len(json["rects"])` == R. The tool's own `WARNING … outside expected 100..4000` (`:587-590`) is the outer sanity band only — its absence never substitutes for the 2,390–2,488 band; **any** `WARNING:` line (incl. no-frontage-footprints `:474`) = STOP-review, tool still exits 0. | Print `:594-596,603`; band `docs/REBUILD4_QA_CHECKLIST.md:48-51` at baseline 2,439 (`:7,25`); outer WARNING `:587-590` | MEAS (band) |
| §5 Extract — cross-check | `cross-check vs town.json (<B> building bboxes): matched=<M> unmatched=<U>` MUST satisfy M+U == R **and M/(M+U) ≥ 95.00%** (equivalently U ≤ 5% of R; at R=2,439, U ≤ 121). Record B, M, U. A ratio collapse with B at the pre-widening ~1,594-era town count is §1b-stale-town detector = STOP, do not relax the bar to "most". | Print `extract_blender_buildings.py:612-613` (centroid-in-bbox test `:606-611`); anchors: slice-6 measured 1,552/1,594 matched = 97.4% (`CRITIC_CHECKPOINT_20261214-1024.md:40`), widened-footprint residual ghosts 66/2,439 = 2.7% (`docs/coverage/MAP_COMPLETENESS_AUDIT.md:224`, `docs/GHOST_RESIDUAL_66.md:22-23,32-33`) → expected unmatched ≲2.7% + legit no-footprint masses; 95% leaves slack, "most" (>50%) is the banned reading | **PROP** anchored (see Risks) |
| §5 Extract — frontage | Exactly **5** `FRONTAGE <id>: cluster of … -> union rect … (dropped … fragment rects)` lines (one per `FRONTAGE_IDS` id). Zero `no component cluster intersects` and zero `union hull has … pts, skipped` lines. `old-footprint-touching … excluded` lines REC. | `FRONTAGE_IDS` `extract_blender_buildings.py:41`; union print `:584-585`; failure prints `:546-547,567`; stale line `:516-517`. Verify re-gates all 5 (§7 row). | MEAS |
| §6 Pack | `$LASTEXITCODE==0` AND output exists AND nonzero AND verify `glb.packed` size **39.8–45.0 MB** (decimal MB, `size/1e6`) AND `tris_est` delta vs the stamped baseline reconciles (checklist-era expectation ≈ +130k tree tris − ~0.7k dressing, `REBUILD4_QA_CHECKLIST.md:45-47`). <39.8 MB = content-lost FAIL; >45 MB unexplained = FAIL (explained = tris-conserved merged-pack variance, escalated per Risk 2, never silently widened). `extensionsUsed` ⊇ {`EXT_meshopt_compression`} (+`KHR_mesh_quantization` as shipped). gltfpack version+exe sha256 recorded (pin pending packrep — record, don't assert); flags `-c -vpf -vtf -kn -km` exactly, cited once from Contradiction 3. gltfpack's own stdout format is external-tool territory: transcribe verbatim, gate on exit+size+verify only. | Band `docs/REBUILD4_QA_CHECKLIST.md:44-47` (baseline 40.3 MB `:7`); size/ext/tris print `tools/verify_rebuild.py:119-122`; shipped ext set per `SWARM3_20261214_runbook.md:158` (packed 41.3 MB measured) | MEAS band, **merged-remeasure caveat** (Risk 2) |
| §7 Verify | Explicit paths for all 12 flags (`--packed/--plain/--chunked/--merged/--collision-glb/--collision/--ground/--buildings/--roads/--businesses/--dressing/--signs-dir`). Summary line MUST read exactly **`14 checks: 14 PASS, 0 FAIL, 0 WARN`**, exit 0. 14 decomposes as glbs 5 (packed + plain/chunked/merged/collision) + frontage 5 + ground 2 + signs 1 + dressing 1 — a total ≠14 means an early-return path fired (missing ground/dressing meta, missing Co91) and is itself a STOP. WARN-on-shipped-files = STOP (intermediates are this run's outputs on explicit paths; absent-intermediate WARN-pass `verify_rebuild.py:128-130` is only meaningful on bare-default runs, which this step bans). Frontage sub-bars already in-tool: \|rect-front − 6.55 m\| ≤ 1.0, pulled centre inside rect, area ratio ≥ 0.25. Baseline line restamped at land commit (see replacements R5); pytest line kept. | Summary/exit `tools/verify_rebuild.py:348-350`; decomposition `:112-137,197-264,267-286,289-295,298-318`; frontage cuts `:259`; flags `:323-334`; checklist gate `:52-56` | MEAS |

### §3 proposed paste text (for T2, NOT applied)

> **MUST (bake):** `$LASTEXITCODE==0` necessary, not sufficient — the tool
> prints, never gates. Accept only if BOTH `coverage:` lines agree at
> ≥99.90% cells valid; `validation vertices: n=300` with
> `max_abs_err=` ≤0.5000 m and `mean_abs_err=` ≤0.0500 m;
> `road delta [new]:` n>0, median within ±0.050 m, p90 ≤0.500 m,
> `>0.5m=` ≤1.00%; no `new=…sentinel` road point; `ground.bin` bytes ==
> cols×rows×2; zero `Traceback`. Any breach = STOP before §4 (shipped
> `web/ground.*` is already overwritten — §0 backup is the rollback).
> Plain GLB only; bake before chunking.

### §5 proposed paste text (for T2, NOT applied)

> **MUST (extract):** always `--glb rogersville_skate_world_merged.glb`
> (never bare, never packed). Accept only if rects-kept is in
> 2,390–2,488 (2,439 ±2%; restamp at measured rebuild), cross-check
> matched/(matched+unmatched) ≥95.00% with M+U == rects-kept, exactly 5
> FRONTAGE `-> union rect` lines and no `no component cluster` /
> `skipped` frontage lines, zero `WARNING:` lines, zero `Traceback`.
> The tool's 100–4000 WARNING band is an outer sanity check, not the
> gate. Exit 0 even on out-of-band counts — these numerics are the gate.

## Stale-phrase replacements (exact snippets, NOT applied)

Applier applies in T2 to BOTH files. `−` = today, `+` = proposed.

- **R1 — runbook §4 checks** (`REBUILD_RUNBOOK.md:109-111`, false for chunk
  *and* merge, silent on prune):
  ```
  -Checks: chunk log ends `preserved=True`; merge log `preserved=True` with
  -per-reason exclusion counts.
  +Checks (contains, never "ends"): chunk log MUST contain
  +`preserved=True` (unchunkable count + per-node reasons follow it);
  +prune prints NO preserved line — its `nodes … kept (of …), meshes …
  +kept` counts line is the gate; merge log MUST contain `preserved=True`
  +(draw-call line follows) with per-reason exclusion counts transcribed.
  +`preserved=False` or a missing line = STOP even on exit 0.
  ```
- **R2 — QA checklist §1 chunk gate** (`docs/REBUILD4_QA_CHECKLIST.md:42-43`,
  the lane-flagged self-stale phrasing; "all three preserved" is false of
  prune and of "ends" for chunk/merge):
  ```
  -- [ ] **Chunk→prune→merge:** each log ends `preserved=True`; merge per-reason
  -      exclusions printed, no refusal (R §4). PASS = all three preserved.
  +- [ ] **Chunk→prune→merge:** chunk log contains `preserved=True` (not
  +      last — unchunkable list follows); prune has no preserved line
  +      (kept-counts line + nonzero size is its gate); merge log contains
  +      `preserved=True` (draw-call line follows), per-reason exclusions
  +      transcribed, no refusal. PASS = chunk True + prune counts line +
  +      merge True. `preserved=False`/missing line = FAIL even on exit 0.
  ```
- **R3 — runbook §3 accept prose** (`REBUILD_RUNBOOK.md:91-93`):
  ```
  -Needed whenever … Accept when the log shows coverage % and
  -road-delta lines with no Traceback.
  +Needed whenever … Accept only per the §3 MUST numerics above
  +(coverage ≥99.90%, validation n=300 max/mean bars, road-delta [new]
  +bars); zero Traceback. "Shows coverage lines" alone is not a pass.
  ```
  Mirror-fix checklist bake item (`REBUILD4_QA_CHECKLIST.md:39-41`) to cite
  the same MUST ("coverage % + road-delta lines" → the §3 numerics).
- **R4 — runbook §5 accept prose** (`REBUILD_RUNBOOK.md:122-124`) +
  checklist extract item (`REBUILD4_QA_CHECKLIST.md:48-51` "most rects
  matched"):
  ```
  -running it on the packed file produces garbage rects. Accept when the
  -cross-check line reports most rects matched to town bboxes.
  +running it on the packed file produces garbage rects. Accept only per
  +the §5 MUST numerics above (rects 2,390–2,488; matched ≥95.00%;
  +5/5 FRONTAGE unions; zero WARNING/Traceback). "Most matched" is not a pass.
  ```
- **R5 — runbook §7 baseline** (`REBUILD_RUNBOOK.md:143-145`, pre-slice-6
  7/5/2 picture; measured shipped tree is 14/0/0, 41.3 MB —
  `SWARM3_20261214_runbook.md:158`):
  ```
  -Baseline on the pre-slice-6 shipped assets (2026-12-14): 7 PASS / **5 FAIL (all frontage)** / 2 WARN,
  -exit 1 — that red frontage block is the expected pre-rebuild picture.
  +Baseline at `<commit>` on the shipped tree: `14 checks: 14 PASS, 0 FAIL,
  +0 WARN`, exit 0 (packed `<size>` MB) — re-measure at every rebuild,
  +never copy forward. Any FAIL/WARN on explicit paths = STOP.
  ```
- **R6 — adjacent (not numeric, same T2 pass):** checklist lists Pack
  (`:44`) before Extract (`:48`) under an "in order" heading (`:19`),
  swapped vs runbook §§5–6 (already flagged `SWARM3_20261214_runbook.md:167-171`,
  runbookfix R4). Swap checklist items to Extract→Pack in T2 so gate order
  matches the pipeline the bars assume.

## Top risks

1. **Proposed bars miss on first measurement.** Bake mean-err (0.05 m),
   road-delta p90/>0.5% cuts, and matched ≥95% have no tool precedent;
   the bake's road max-blend deliberately raises terrain-vertex error
   (`bake_blender_ground.py:11-12`), so max_abs_err could legitimately
   exceed 0.50 m near roads. Mitigation is procedural, not numeric:
   missed proposed bar = STOP + escalate with the actual log; boss owns
   any bar change. Editing the bar to fit the log in the same commit
   re-creates the "most matched" failure in cleaner type.
2. **Pack band is unmerged-era.** 39.8–45 MB descends from #3's 40.3 MB
   (`REBUILD4_QA_CHECKLIST.md:7,44-47`); merged-pack history is worse
   (prototype merged packs ran far larger at other flags —
   `docs/coverage/PERF_MERGE_PROTO.md:132`, checkpoint merge-fix targets
   ≤~40 MB at 750 m). If the boss merged pack lands >45 MB with tris
   conserved and §7 green, the band — not the pack — is the suspect;
   restamp requires boss sign-off with commit+command, per R5 policy.
3. **Matched ratio is town.json-generation-sensitive.** ≥95% assumes §1b
   re-exported `town.json` from the widened 2,427-record
   `buildings.json` (`MAP_COMPLETENESS_AUDIT.md:206-207`). Against a
   stale pre-widening town file the same rects cross-check at the old
   ~63%-ghost regime and the bar fires falsely — by design (§1b
   detector), but the T2 applier must not "fix" it by lowering the bar.
4. **14 is brittle by construction.** Ground/dressing missing-file early
   returns (`verify_rebuild.py:269-271,300-302`) and the Co91 early
   return (`:205-207`) shrink the row count below 14 while still
   exiting 1; a future check addition grows it. The bar therefore pins
   the *summary string at this HEAD*, and runtrip T4 (not T1–T3) owns
   asserting the count decomposes as tabled if verify changes.
5. **Coverage ≥99.90% is derived, not printed anywhere.** It sits below
   both measured values (99.94% terrain-only floor; 100% final grid at
   checkpoints) precisely so print rounding (`%.2f`, `:309`) cannot
   flake it; a legit terrain-span change that re-derives grid bounds
   (`:268-274`) could still move the floor. First-rebuild actuals
   restamp it alongside R5.
6. **Bars stay prose until M3.** Every numeric above is operator-checked
   log scraping; tools still exit 0 (chunk False, bake/extract warnings).
   Tripwire T1–T3 guards citations only — a T4 follow-on asserting the
   bar literals exist in the runbook (e.g. `99.90%`, `2,390`,
   `14 checks:`) is recommended but explicitly out of T1–T3 scope.

## Slice order vs T1–T3 (runrewrite/runtrip, unchanged)

This spec is a **T2 input, not a new slice.** Order stands:
**T1** branch-only red capture of `tests/test_runbook_citations.py`
(runtrip grammar; bars add no test logic) → **T2** runbook rewrite
applying runrewrite's C1–C24/N1–N2 table + header + §0 backup set +
§1b/§6b/§8b **plus this spec's §3/§5 paste texts (full §§2–7 table as
the exit-bar block), R1–R6 replacements in runbook *and* checklist** →
**T3** land T1+T2 together, full pytest once. The boss measured rebuild
that confirms the PROPOSED bars sits between T2-draft and T3-land: run
the pipeline with this spec's bars as the log-audit checklist, restamp
R5 baseline + pack/rect anchors from its actuals, and only then land.
Follow-ons unchanged and separate: runtrip T4 asserts (incl. Risk 6
bar-literal assert), runbookfix M1 manifest / M2 pack entrypoint /
M3 honest exit codes / M4 atomic publish. M3, when it lands, makes the
tools gate themselves and this spec's MUSTs simplify to
`$LASTEXITCODE` — update bars in that commit, not before.

## Proof bar (specified, NOT run in this lane)

1. **Literal re-grep (static, applier at T2).** Every §table print
   re-greps at the land commit: bake `:265,287-297,304-323,338-366,369-371`;
   chunk `:530-545`; prune `:48`; merge `:772,785-787`; extract
   `:474,516-517,546-547,567,587-615`; verify `:112-137,205-207,259,267-318,348-350`.
   Zero drift tolerated without re-anchoring the table row.
2. **Stale-phrase sweep (zero hits, runbook + checklist only — this spec
   quotes them by design).**
   `rg 'ends `preserved=True`|all three preserved|most rects matched|7 PASS / 5 FAIL' docs/coverage/REBUILD_RUNBOOK.md docs/REBUILD4_QA_CHECKLIST.md`
   returns nothing; `rg 'preserved=True'` hits only contains-not-ends
   wording (prune explicitly named as having none).
3. **First measured rebuild (boss slot, pre-T3).** Per step: command,
   `$LASTEXITCODE`, actual vs bar for every MEAS/PROP row above,
   transcribed REC fields. Pass = all MEAS green; PROP rows green *or*
   STOP-escalated with actuals (never silently relaxed). Restamp R5
   baseline, pack size/tris, rect-band anchor (2,439 → measured R),
   coverage floor from this run's logs.
4. **Fault drills (scratch copies, from runbookfix proof item 3).**
   Chunk edited copy → `preserved=False` exit 0 observed; extract on
   packed and on chunked-bake inputs → signatures recorded; bake on
   chunked GLB → node-not-found. Each observed signature matches the
   table row that claims it.
5. **T1–T3 land gate (runrewrite proof bar, unchanged).**
   `python -m pytest tests/test_runbook_citations.py -q` PASS red→green;
   bare-citation grep zero hits; full `python -m pytest tests -q` once
   at land. Green proves citations resolve and bars are *stated* — the
   pipeline-run proof is item 3 above, and items 1–4 must precede T3.

## Limits

Static read-only lane at `726782d` (brief-stated HEAD); no tool executed,
no log produced, no runbook/checklist text changed. Historical anchors
are checkpoint/audit measurements at their named states, not fresh runs:
bake median/coverage (`CRITIC_CHECKPOINT_20261214-1024.md:38-40`,
`-1154.md:22`), terrain-only coverage floor
(`FLOAT_ROAD_AUDIT.md:157,199`), extract matched 97.4% at slice-6
(1024 checkpoint), ghost residual 66/2,439 post-widening
(`GHOST_RESIDUAL_66.md:22-23`). The 4 PROPOSED numerics (bake
max/mean-err cuts, road-delta p90/>0.5% cuts, matched ≥95.00%, derived
coverage floor 99.90%) are exactly as strong as those anchors — the
proof-bar rebuild is what promotes them to measured.
