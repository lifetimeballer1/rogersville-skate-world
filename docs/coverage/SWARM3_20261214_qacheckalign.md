# SWARM3 — REBUILD QA checklist alignment spec (qacheckalign lane, spec only)

Scope: exact replacement text for `docs/REBUILD4_QA_CHECKLIST.md` at game HEAD
`52dbde2` (`.git/refs/heads/feat/rogersville-skate-world` = `52dbde2e…`, read
via junction only). **No checklist or runbook edit, no tool run, no Blender in
this lane.** Diff snippets below are PROPOSED TEXT for the T2 applier
(runrewrite slice order); nothing is applied here. Bar sources:
`SWARM3_20261214_runbars.md` per-step table (R-rows cited as `runbars:LL`),
canonical pipeline `docs/coverage/REBUILD_RUNBOOK.md`, trio manifest
`SWARM3_20261214_trio.md`, symbol-citation forms `SWARM3_20261214_runrewrite.md`.

## Verdict

**READY TO FOLD INTO T2, with one ordering discrepancy the applier must not
paper over (Risk 1).** The checklist's §1 gate order disagrees with the
runbook pipeline (Pack `:44` ticked before Extract `:48` under an "in order"
heading `:19`), its chunk gate `:42-43` ("each log ends `preserved=True` …
PASS = all three preserved") is false of all three tools, its bake item
`:39-41` and extract item `:48-51` ("most rects matched") carry no numeric
bar, and its header baselines `:6-8` are copied-forward #3 figures. The
replacement §1 below follows the brief's execution order — bake → chunk →
prune → merge → pack → extract → verify, with the trio manifest 6b hook after
both pack and extract — because pack and extract are sibling derivations from
the same merged plain GLB (pack input `REBUILD_RUNBOOK.md:129-130`, extract
input `:116-117`), so their relative order changes no output provided 6b and
verify run after both. Runbook numbering (Extract §5, Pack §6) is referenced
by step *name* only, never asserted as checklist numbering (see Risk 1).
Every numeric bar is copied from runbars; the four PROPOSED values
(runbars:168-175) keep their PROPOSED label and need the proof-bar rebuild
before T3. Checklist `§7`/verify baseline: the runbook's pre-slice-6
**7 PASS / 5 FAIL / 2 WARN** picture (`REBUILD_RUNBOOK.md:143-145`) is stale;
the measured shipped tree is **14 PASS / 0 FAIL / 0 WARN**, exit 0
(runbars:76,150-159) — the replacement pins the exact summary string
`14 checks: 14 PASS, 0 FAIL, 0 WARN` on explicit paths instead.

## Glossary (6)

- **Exit-bar** — per-step MUST: literal log substring(s) + `$LASTEXITCODE`
  expectation + numeric threshold(s). "Looks fine" / "most" / "shows lines"
  are banned phrasings, not bars (runbars:37-39).
- **Measured bar** — threshold copied from a checklist band or a recorded
  measured log at a named commit. Paste as-is.
- **Proposed bar** — threshold with no tool/checklist precedent, anchored to
  the nearest measured log, labelled PROPOSED wherever it appears (bake
  err cuts, road-delta cuts, matched ≥95.00%, coverage floor 99.90%).
- **Sibling derivations** — pack and extract: two independent consumers of
  the merged plain GLB. Neither feeds the other; both must finish before
  6b/verify. Their tick order is presentation, not derivation.
- **Symbol citation** — `` `SYMBOL` in `relative/path.ext` ``, the only cite
  form in replacement text (runrewrite:46-49). Bare `file:NN` cites rot;
  symbols resolve by grep after drift.
- **6b hook** — trio manifest step between pack/extract and verify
  (trio:193-209): first moment all four trio files are final. Tool
  `tools/build_manifest.py` does not exist at `52dbde2` (no file found this
  pass) — until M1 lands the hook is a manual sha256+bytes log, never
  described as existing.

## Checklist audit (file:line; checklist = `docs/REBUILD4_QA_CHECKLIST.md`)

| # | Location | Defect | Replacement (§ below) |
|---|---|---|---|
| A1 | `:3-10` header | Baselines are copied-forward #3 figures (packed 40.3 MB, plain 259.7 MB, 2,439 rects, verify 14/14 @ `b9c0972`) + slice-history prose; no restamp rule, so #5 will inherit #4 numbers as truth | §Header |
| A2 | `:19` + `:44-51` | "in order" heading, but Pack (`:44`) is ticked before Extract (`:48`) — swapped vs runbook §§5–6 (runbars R6, :160-164) | §1 order ruling + items 1.6/1.7 |
| A3 | `:21-23` preflight | Existence-only checks; single-generation `_rollback_backup\` (overwrites prior fallback); no gltfpack version/hash record | §1 item 1.0 (generation dir, record-don't-assert pin) |
| A4 | `:24-25` baselines | Rect baseline hardcodes `= 2439` as if a pass condition; it is a recount method, not a bar | §1 item 1.0 (REC; recount must equal extract R) |
| A5 | `:26-28` build log | Bare `` `visual_bytes` > 0 `` substring passes even if the nested `glbs` dict / `collision_bytes` is absent (runbars §2 row) | §1 item 1.1 |
| A6 | `:29-38` slice-19 + stage-1 | One-off #4 delta counts (989 / 812) and a `>2× #3 duration` watch with no timestamp source — stale-by-design in any successor checklist | §1 appendix ruling |
| A7 | `:39-41` bake | "coverage % + road-delta lines, no Traceback" — no numeric bar; tool prints and exits 0 (runbars §3 rows) | §1 item 1.2 |
| A8 | `:42-43` chunk→prune→merge | **Load-bearing stale phrase:** "each log ends `preserved=True`; PASS = all three preserved" — chunk line is followed by the unchunkable list (`tools/chunk_glb.py:542` print, list after), merge's is followed by draw-calls (`tools/merge_chunks.py:785-786`), prune prints **no** preserved line (`tools/prune_glb.py:48` sole counts print). False of "ends" for 2/3, false of prune entirely (runbars R2) | §1 item 1.3 |
| A9 | `:44-47` pack | Band 39.8–45 MB descends from unmerged-era #3 (40.3 MB, `:7`); no merged-remeasure caveat, no exit-0-not-sufficient wording (runbars Risk 2) | §1 item 1.6 |
| A10 | `:48-51` extract | "most rects matched" is not a bar; "(plain merged GLB only)" omits the real trap — tool default `--glb` is the *plain* GLB (`tools/extract_blender_buildings.py:458`), bare run = different `EXCLUDE_RE` path; no WARNING=STOP rule | §1 item 1.7 |
| A11 | `:52-57` verify | "14 PASS expected; WARN allowed for absent intermediates" — on explicit paths (this run's outputs) WARN-pass is meaningless; no exact summary string, no 12-flag explicit-path rule; pytest "52 at slice-19" count will rot | §1 item 1.9 |
| A12 | `:125-135` §4 publish | Live checks lack `curl --fail` (a 404 exits 0); MD5-only spot-check; **no phone-load step** — deploy can pass every desktop probe and still fail on the acceptance device (runbookfix §8 row) | §4 (adds `--fail`, sha256, phone-load item) |
| A13 | `:63,91-118` §§2–3 | Bare cites throughout (`Q:37-45`, `game.js:3834-36`, `:4712`, `:4548`, `:1701`, `:1721-28`, `:4665`) — same rot as runbook C1–C24; substance is fine, cites are not | §2/§3 ruling below (migrate at T2, no bar change) |

## Replacement spec (exact text, NOT applied)

### §Header + §1 heading (replaces `:1-19` preamble)

```
-# Rebuild #4 QA checklist (boss, one pass post-build)
+# Rebuild QA checklist (boss, one pass post-build) — <rebuild-id, date>

-Executable after the §1 pipeline. Every item is PASS/FAIL observable; tick in
-order, stop at first FAIL in §1–2. References: `REBUILD_RUNBOOK.md` (R),
-`MAP_COMPLETENESS_AUDIT.md` rebuild‑#3 section (A), boss script
-`%TEMP%\opencode\models\qa_rebuild3.py` (Q). Baselines from #3: packed
-40.3 MB, plain GLB 259.7 MB, 2,439 rects, verify 14/14 (A:105-123, commit
-b9c0972). Since #3 landed: slice‑19 vegetation (8662e14, **not** in #3,
-A:181-185), slice‑18 verified‑already‑fixed (dd2ff24), Survival Phases C/D +
-D‑tail (b441bd7, f034bbf, c6fc65d), Phase E **spec only** (ed0ecd3).
+Executable after the §1 pipeline. Every item is PASS/FAIL observable with a
+numeric bar; tick in order, stop at first FAIL in §1–2. "Looks fine" / "most"
+is not a pass. Baseline (restamp at every rebuild, NEVER copy forward):
+at `<commit>`: packed `<size>` MB, rects `<R>`, summary `14 checks: 14 PASS,
+0 FAIL, 0 WARN`, exit 0. (The runbook's old "7 PASS / 5 FAIL / 2 WARN" line
+is the pre-slice-6 picture — struck; measured shipped tree is 14/0/0.)
+§1 order: build → bake → chunk → prune → merge → pack → extract →
+[6b manifest] → verify → pytest → publish → phone-load. Pack and extract
+are sibling derivations off the merged plain GLB; runbook step names are
+cited by name, not by number, so checklist order asserts no runbook
+numbering. 6b runs only after BOTH pack and extract are green.
```

Runtime-branch items (`:12-17`): keep, but symbol-cite — `` `applyDamage` in
`web/base.js` `` replaces bare `grep applyDamage web/base.js` as the E1 probe.

### §1 Pipeline gates (replaces `:19-57` items; bars per runbars table)

```
-## 1. Pipeline gates (in order, R §§0-7)
+## 1. Pipeline gates (in order; stop at first FAIL)
+
+- [ ] **1.0 Preflight + baselines (REC unless STOP noted):** Blender `--version`
+      MUST show 5.2.x; gltfpack version + exe sha256 RECORDED (pin pending —
+      record, don't assert); `python -c "import numpy"` OK; zero running
+      `blender` processes; `_rollback_backup\<yyyyMMdd-HHmmss>\` generation
+      holds prior packed GLB + plain/collision GLB + `.blend` (if §2 will run)
+      + `ground.*` + `blender_buildings.json` + `town.json` (+ `data/world\`
+      if §1 refresh will run), each `Test-Path`-verified — incomplete = STOP.
+      Baselines RECORDED, not asserted: packed/plain sizes, `ground.bin`
+      bytes, rect recount `len(json["rects"])` (= R after extract; item 1.7
+      recount must equal R). "2439" is the old ±2% anchor only — never a gate.
+- [ ] **1.1 Build log:** MUST contain nested `'glbs': {'visual_bytes': <n>0,
+      'collision_bytes': <m>0}` (`run_all` in `scripts/build_in_blender.py`;
+      `export_world_glbs`, `visual_bytes`, `collision_bytes` in
+      `src/rogersville_world/blender_scene.py`) — bare `visual_bytes`
+      substring insufficient; `collision_bytes` absent = STOP-investigate.
+      MUST NOT contain `Traceback`; spot stage counts ≠ 0. `$LASTEXITCODE`
+      always 0 on Python exceptions — ignored, never sufficient.
+- [ ] **1.2 Bake (plain GLB only, before chunk):** `GLB_PATH`, `NODE_NAME`,
+      `ROAD_POINTS`, `main` in `tools/bake_blender_ground.py`. Accept only if
+      BOTH `coverage:` lines agree ≥ 99.90% cells valid (PROPOSED floor);
+      `validation vertices: n=300` with `max_abs_err=` ≤ 0.5000 m and
+      `mean_abs_err=` ≤ 0.0500 m (PROPOSED); `road delta [new]:` n>0, median
+      within ±0.050 m, p90 ≤ 0.500 m, `>0.5m=` ≤ 1.00% (PROPOSED; `[old]`
+      line REC only); no `new=…sentinel` road point; `ground.bin` bytes ==
+      cols×rows×2; zero `Traceback`. Exit 0 necessary, never sufficient —
+      the tool prints, never gates. Any breach = STOP before 1.3.
+- [ ] **1.3 Chunk→prune→merge (contains, never "ends"):**
+      *Chunk* (`SPAN_THRESHOLD`, `main` in `tools/chunk_glb.py`): log MUST
+      contain `preserved=True` (unchunkable count + per-node reasons FOLLOW
+      it — transcribe/review). `preserved=False` = STOP, discard output,
+      despite exit 0. *Prune* (`unexpected skins/animations` assert in
+      `tools/prune_glb.py`; positional src dst, no `--help`): NO preserved
+      line exists — gate = sole counts print `nodes <K> kept (of <T>),
+      meshes <M> kept, wrote <dst> <bytes> bytes`, K ≤ T, bytes > 0 and ==
+      dst file size (K/T/M REC). *Merge* (`main` in
+      `tools/merge_chunks.py`): log MUST contain `preserved=True`
+      (draw-call line follows, REC both) with per-reason `excluded nodes:`
+      counts transcribed; absence = FAIL (False is impossible — refusals
+      precede the print). PASS = chunk True + prune counts line + merge True.
+- [ ] **1.4 … (reserved — see Order ruling: pack is 1.6, extract is 1.7)**
+- [ ] **1.6 Pack:** flags exactly `-c -vpf -vtf -kn -km` (canonical block,
+      defined once in the runbook pack contradiction — if the two disagree,
+      STOP). `$LASTEXITCODE==0` AND output exists/nonzero AND packed size
+      39.8–45.0 MB (decimal MB) AND `tris_est` delta vs stamped baseline
+      reconciles; <39.8 MB = content-lost FAIL, >45 MB unexplained = FAIL
+      (explained = tris-conserved merged-pack variance — escalate, never
+      silently widen; band is unmerged-era, re-measure at first rebuild).
+      `extensionsUsed` ⊇ {`EXT_meshopt_compression`}. gltfpack stdout
+      transcribed verbatim; gate is exit + size + verify only.
+- [ ] **1.7 Extract (merged plain GLB, explicit):** ALWAYS pass
+      `--glb rogersville_skate_world_merged.glb` (`--glb`, `EXCLUDE_RE`,
+      `FRONTAGE_IDS` in `tools/extract_blender_buildings.py`) — never bare
+      (default is the plain GLB, a different `EXCLUDE_RE` path), never the
+      packed GLB (no guard; garbage rects). Accept only if rects-kept R in
+      2,390–2,488 (2,439 ±2%, restamp at measured rebuild) AND cross-check
+      M+U == R with M/(M+U) ≥ 95.00% (PROPOSED; "most" is banned) AND
+      exactly 5 `FRONTAGE … -> union rect` lines, zero `no component
+      cluster` / `skipped` frontage lines, zero `WARNING:` lines (tool
+      still exits 0; its 100–4000 WARNING band is outer sanity, not the
+      gate), recount `len(json["rects"])` == R. Document `--town`/
+      `--buildings`/`--roads` defaults in the rebuild log (REC).
+- [ ] **1.8 Trio manifest 6b hook (after BOTH 1.6 and 1.7 green):** until
+      slice M1 lands (`tools/build_manifest.py` + `web/build_manifest.json`
+      do not exist — do not describe 6b as existing): record sha256+bytes
+      of packed GLB / `blender_buildings.json` / `ground.json` /
+      `ground.bin` in the rebuild log manually; missing entry = STOP.
+      After M1: `python tools/build_manifest.py --write` then `--check`;
+      `--check` nonzero = STOP. Any later trio-file commit MUST include
+      the manifest in the same commit.
+- [ ] **1.9 Verify + pytest:** `python tools/verify_rebuild.py` with ALL 12
+      flags explicit this run's paths (`--packed/--plain/--chunked/--merged/
+      --collision-glb/--collision/--ground/--buildings/--roads/--businesses/
+      --dressing/--signs-dir`; `main`, `check_frontage`, `PULL_TARGET_M`,
+      `CO91_WAY` in `tools/verify_rebuild.py`). Summary MUST read exactly
+      `14 checks: 14 PASS, 0 FAIL, 0 WARN`, exit 0 (14 = glbs 5 + frontage 5
+      + ground 2 + signs 1 + dressing 1; total ≠14 = early-return STOP).
+      WARN on explicit paths = STOP (absent-intermediate WARN-pass is a
+      bare-default-only artifact — bare runs banned here). Then
+      `python -m pytest tests -q` → all pass (count RECORDED, never asserted).
```

Item 1.4/1.5 numbering: intentionally reserved so the Pack=1.6 / Extract=1.7
labels survive a future Extract-first renumbering without breaking cites in
rebuild logs (see Risk 1). If the boss rules Extract-first at T2, swap the
1.6/1.7 blocks wholesale — bars unchanged — and delete this note.

Appendix ruling (replaces `:29-38` in §1; keep substance dated, out of gates):
dated `#4-only deltas (historical, not gates): slice-19 Tier2 989, dressing
812; stage-1 watch REC wall time` — a successor rebuild stamps its own delta
row; copied counts must never gate a later rebuild.

### §§2–3 ruling (no text replacement in this spec; T2 migration rule)

Keep §§2–3 substance (views, functional probes) unchanged. At T2 the applier
migrates every bare cite to symbol form (`` `SYMBOL` in `path` ``) — e.g.
`Q:37-45` → the boss script's eye/lens assignments by name, `game.js:NNN` →
the named function/identifier in `web/game.js` — or drops the cite where no
symbol resolves (runrewrite DROP rule). Sweep: `rg ':\d' docs/REBUILD4_QA_CHECKLIST.md`
reviewed line-by-line at land; quotes/URLs/times are the only legitimate hits.
No bar in §§2–3 changes in this alignment.

### §4 Publish / phone-load / rollback (replaces `:120-135` tail; adds phone-load)

```
 - [ ] **Publish:** commit built assets + push; Pages gate
-      `enabled=true` green …
+      (`` `Check that GitHub Pages deploys from Actions` `` +
+      `` `Export browser town data` `` in `.github/workflows/pages.yml`).
+      CI runs no verify — §1.9 green is the only gate. PASS = deploy job ran,
+      not skipped (silent skip if Pages source ≠ "GitHub Actions").
-- [ ] **Live checks (`$B` = live base, R §8): `200` for `/`, …
+- [ ] **Live checks (`$B` = live base): ALL probes `curl.exe --fail`** —
+      200 for `/`, `assets/imported/rogersville_blender.glb`
+      (Content-Length ≈ local packed ±0.1 MB), `web/ground.json` (bounds ==
+      local), `web/blender_buildings.json` (rect count == local R),
+      `assets/textures/signs/discount_store.png`,
+      `data/game/base_pieces.json`, `data/game/base_sites.json` (== local).
+      Any `--fail` nonzero = STOP. **sha256** local == live packed GLB
+      (MD5 retained only if sha256 unavailable; never MD5-and-done).
+- [ ] **Phone-load (acceptance, not optional):** open the DEPLOYED URL on
+      the phone (primary test target), reach spawn/title playable, save a
+      screenshot to the rebuild record. Desktop curl / headless / local-host
+      loads never substitute. FAIL (blank/black frame, never reaches spawn,
+      console-fatal) = rollback below — do not re-attempt publish first.
 - [ ] **MD5:** …  *(struck — superseded by sha256 above)*
 - [ ] **Rollback if any live check or phone-load FAILs:** restore
-      `_rollback_backup\` (GLB, `ground.*`, `blender_buildings.json`, `town.json`) …
+      the full preflight generation set incl. plain GLB (`.blend` +
+      `data/world\` if those steps ran; `town.json` only with `data/world\` —
+      CI regenerates town from data), manifest with the trio atomically
+      (post-M1), explicit `git add <each path>` (never `-A`), re-run 1.9
+      verify all-PASS + live checks + phone-load before re-attempting.
```

## Top risks

1. **Order-numbering disagreement (brief vs runworkers).** Brief orders
   pack→extract; runbook numbers Extract §5 → Pack §6 and runbars R6 swaps
   the checklist to match (runbars:160-164). Both orders are derivation-safe
   (sibling derivations, 6b+verify last), but a T2 applier who mixes brief
   order with runbook numbers re-creates the confusion this spec removes.
   Mitigation in replacement text: local item numbers, runbook steps cited
   by name only, 1.4/1.5 reserved, swap-instruction included. Boss picks
   ONE order at T2 and the header records it.
2. **Proposed bars miss on first measurement.** Bake mean-err 0.05 m,
   road-delta p90/>0.5% cuts, matched ≥95.00%, coverage 99.90% have no tool
   precedent (runbars Risks 1,5). Missed proposed bar = STOP + escalate with
   the actual log; boss owns any bar change. Editing a bar to fit the log in
   the same commit re-creates "most matched" in cleaner type.
3. **Pack band is unmerged-era.** 39.8–45.0 MB descends from #3's 40.3 MB;
   a tris-conserved merged pack >45 MB with §1.9 green makes the band, not
   the pack, the suspect (runbars Risk 2). Restamp needs boss sign-off with
   commit+command, recorded in the header baseline — never silently widened.
4. **6b masquerade.** `tools/build_manifest.py` / `web/build_manifest.json`
   absent at `52dbde2`. If checklist text ever reads as if `--check` exists
   pre-M1, operators will tick a gate nobody ran. Replacement keeps the
   manual-hash placeholder normative until M1 replaces it in its own commit.
5. **"14" is brittle by construction.** Ground/dressing/Co91 early returns
   shrink the row count below 14; a future check grows it (runbars Risk 4).
   The bar pins the summary string *at this HEAD*; if verify changes, the
   decomposition (5+5+2+1+1) is re-derived in the same commit, not edited
   to fit a drifted total.
6. **Matched-ratio false-fire on stale town.** ≥95.00% assumes §1b
   `export_web_town.py` re-ran after any data refresh; against a stale
   `town.json` the bar fires falsely — by design (§1b detector). T2 applier
   must not "fix" it by lowering the bar; fix the town file (runbars Risk 3).

## Slice order vs runbook T2 (unchanged; this spec is a T2 input, not a slice)

**T1** branch-only red capture of `tests/test_runbook_citations.py`
(runtrip grammar) → **T2** doc pass: runbook rewrite (runrewrite C1–C24/N1–N2,
header, §0 backup set, §1b/§6b/§8b, runbars §§2–7 exit-bar block, R1–R6
replacements) **plus this spec's checklist replacement (§Header, §1 items,
§4 phone-load, §§2–3 cite migration) in the same commit** — the two files
cite each other, so landing one without the other leaves a cross-file lie.
→ boss measured rebuild between T2-draft and T3-land (proof bar 3 below;
restamps header baseline, pack band, rect anchor, coverage floor) → **T3**
land T1+T2 together, full pytest once. Follow-ons separate: runtrip T4
asserts (incl. checklist symbol sweep), trio M1 (real 6b tool), packrep pin,
M3 honest exit codes (bars then simplify to `$LASTEXITCODE` in that commit).

## Proof bar (specified, NOT run in this lane)

1. **Stale-phrase sweep (zero hits, checklist + runbook only):**
   `rg 'ends `preserved=True`|all three preserved|most rects matched|7 PASS / 5 FAIL|52 at slice-19' docs/REBUILD4_QA_CHECKLIST.md docs/coverage/REBUILD_RUNBOOK.md`
   returns nothing; `rg 'preserved=True'` hits only contains-not-ends wording
   with prune explicitly named as having none.
2. **Symbol re-grep at land commit:** every `` `SYMBOL` in `file` `` in the
   replacement text resolves at `52dbde2`-successor HEAD (symbols spot-verified
   this pass: `GLB_PATH`/`NODE_NAME`/`ROAD_POINTS`/`main` bake :31-41,261;
   `SPAN_THRESHOLD` chunk :31; `unexpected skins/animations` prune :11, counts
   :48; `main` merge :246, prints :772,785-786; `--glb`/`EXCLUDE_RE`/
   `FRONTAGE_IDS` extract :41,51,458; `main`/`check_frontage`/
   `PULL_TARGET_M`/`CO91_WAY` verify :31-33,197,321; 12 flags :323-334;
   summary :348-350). Zero drift tolerated without re-anchoring the item.
3. **First measured rebuild (boss slot, pre-T3):** per §1 item: command,
   `$LASTEXITCODE`, actual vs bar for every MEAS/PROP row, REC fields
   transcribed. Pass = all MEAS green; PROP green *or* STOP-escalated with
   actuals (never silently relaxed). Restamp header baseline + pack/rect/
   coverage anchors from this run's logs.
4. **Fault drills (scratch copies):** chunk edited copy → `preserved=False`
   exit 0 observed; extract on packed input → signature recorded (garbage,
   no refusal); bake on chunked GLB → node-not-found. Each signature matches
   the §1 item that claims it.
5. **Phone-load drill (acceptance device):** deployed Pages build opened on
   phone reaches spawn/title playable, screenshot recorded; tampered-trio
   scratch copy (post-M1) produces the named mismatch warning with play
   continuing. Desktop/headless evidence never substitutes.
6. **T1–T3 land gate:** `python -m pytest tests/test_runbook_citations.py -q`
   red→green; bare-citation grep (`rg ':\d'`) clean outside allowlist in
   runbook *and* checklist; full `python -m pytest tests -q` once at land.

## Limits

Static read-only lane at `52dbde2`; no checklist/runbook text changed, no
tool executed, no log produced. Historical anchors (bake median/coverage,
slice-6 matched 97.4%, ghost residual 66/2,439) are checkpoint/audit
measurements at their named states via runbars, not fresh runs. The four
PROPOSED numerics are exactly as strong as those anchors — proof-bar item 3
promotes them to measured. §§2–3 cite migration is specified as a rule, not
a per-cite table (that table is T2 applier work under runrewrite's method).
