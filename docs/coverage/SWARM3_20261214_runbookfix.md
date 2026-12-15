# SWARM3 — REBUILD_RUNBOOK fix implementation spec (design only, NOT applied)

Scope: doc-fix design for `docs/coverage/REBUILD_RUNBOOK.md` at game HEAD
`726782d` (verified `git rev-parse --short HEAD` this pass, rogersville-world
junction only). **No edit to REBUILD_RUNBOOK.md, no build, no Blender, no tool
change.** Prior audit lane: `SWARM3_20261214_runbook.md` (drift table at
`93fc92e`); sibling specs: `SWARM3_20261214_trio.md` (manifest 6b),
`SWARM3_20261214_packrep.md` (pack pinning). This file is the replacement-text
spec an applier executes; it does not itself fix the runbook.

## Verdict

**FAIL as a copy-paste procedure; PASS as an operator mnemonic. Do not run an
unmodified publishable rebuild from the current runbook.** Command strings are
mostly right; acceptance prose is not safe to trust. Twelve `file:line`
citations are stale at `726782d` (table §Per-section fix), the header truth
claim (`REBUILD_RUNBOOK.md:5-6`, "checked against the cited source line on
2026-12-14") is false, and every step's green light is currently an eyeball
judgment over exit-0-with-warning output. The spec below is doc-only and
small (one editing pass + one tripwire test); tool exit-code fixes are named
as follow-on slices, never silently bundled into the doc pass.

Design principles (apply to every section):

1. **Symbol citations, never line numbers.** Cite `def export_world_glbs`
   (`src/rogersville_world/blender_scene.py`), `SPAN_THRESHOLD`
   (`tools/chunk_glb.py`), `EXCLUDE_RE` (`tools/extract_blender_buildings.py`),
   `flags: -c -vpf -vtf -kn -km` (canonical block, §6). Line numbers rot within
   hours — proven this pass: `web/game.js` `setMeshoptDecoder` was `:2341` at
   `93fc92e`, is `:2346` at `726782d`; the runbook cites `:2073`.
2. **Exit-code bar per step.** Each step gains a `MUST` block: exact literal
   output substring(s), `$LASTEXITCODE` expectation, and numeric thresholds
   promoted from `docs/REBUILD4_QA_CHECKLIST.md`. "Looks fine" is banned.
3. **Backup before overwrite, generation-kept.** §0 backs up every
   pipeline-writable path into a timestamped generation dir; §9 restores the
   same set by explicit `git add <paths>`.
4. **Tripwire, not trust.** A test fails the suite when a runbook citation
   rots (see Slice R1). No future "checked on <date>" claim without it green.

## Glossary (6)

- **Exit-code lie** — tool prints a failure/warning but exits 0, so
  `$LASTEXITCODE`/`&&` reports success. Known instances: Blender step 2,
  `chunk_glb.py` `preserved=False`, bake/extract warnings, `curl` w/o `--fail`.
- **Symbol citation** — reference by symbol name (`export_world_glbs`,
  `run_all`, `NODE_NAME=Terrain_Rogersville_5Mi`), resolvable by grep after
  any line drift. Replaces every `file:line` in the runbook.
- **Preserved bar** — literal `preserved=True` in chunk/merge logs
  (`tools/chunk_glb.py` print in `main`; `tools/merge_chunks.py` print in
  `main`). Merge *enforces* it (refuses to write); chunk only *reports* it.
  Prune never prints it.
- **Trio / manifest 6b** — shipped set (packed GLB, rects
  `web/blender_buildings.json`, ground pair `web/ground.*`) plus proposed
  hash-manifest step between pack and verify. Tool + file do not exist at HEAD.
- **Rollback generation** — one timestamped, complete backup set under
  `_rollback_backup\<stamp>\`. Replaces today's single-generation overwrite.
- **Tripwire** — `tests/test_runbook_citations.py` (proposed): parses the
  runbook, fails if any bare `file:line` remains or any cited symbol is
  missing from its named file.

## Per-section fix table (replacement structure + exit-code bar)

Legend: § = runbook section as-is today. "Evidence" = actual location at
`726782d`. Replacement text is structure + MUST literals for the applier to
paste verbatim (adjusting only the `<...>` slots).

| Runbook § | flaw @726782d (evidence) | replacement structure / MUST text | exit-code bar |
|---|---|---|---|
| Header `:3-7` | "checked … on 2026-12-14" false; ≥10 stale cites (rows below) | Replace with: "Checked at commit `<HEAD>` on `<date>` by `tests/test_runbook_citations.py` (tripwire). Pipeline: Blender build → ground bake → chunk → prune → merge → [6b manifest] → extract → pack → verify → deploy → phone-load." Keep `$R` block. | N/A (prose). Tripwire must be green before this header may claim "checked". |
| Contradiction 1 `:16-21` | `web/game.js:2073` stale (real `setMeshoptDecoder` `web/game.js:2346`); `AGENTS.md` plain rule scope correct | Symbol cite: "`setMeshoptDecoder` in `web/game.js` (three.js loader). `AGENTS.md` bans meshopt only for the Godot importer; web pack is meshopt by design — do not 'fix' to plain." | N/A |
| Contradiction 2 `:22-25` | 5.2 pin ✓ (`tools/build_player_variants.py` docstring); no assert command | Keep pin text; add assert: MUST show `Blender 5.2.x` from `--version` output and stop otherwise. Symbol-cite the docstring, drop `:4`. | Preflight §0 (below) |
| Contradiction 3 `:26-32` | Flags `-c -vpf -vtf -kn -km` canonical ✓ vs `tools/merge_chunks.py` header flag string; 48.2/63.3 MB t12 figures unsourced elsewhere; `-cc` drift in `PERF_MERGE_PROTO.md`, `-kn -km` only in `WEB_PERF.md` | One canonical flag block (single source; §6 cites it, drift docs get "historical trial — not pipeline" annotation). Strike 48.2/63.3 until sourced with commit+command. Each flag glossed once here, not repeated. | §6 bar |
| Contradiction 4 `:33-37` | Interiors vs collision caveat ✓ substance | Keep; symbol-cite `_add_oriented_building_open` (`blender_scene.py`), note rects are filled hulls. | N/A |
| Contradiction 5 `:38-40` | Bake-before-chunk ✓ (`NODE_NAME` `tools/bake_blender_ground.py`; chunk rewrites node to tiles) | Keep order warning; symbol-cite `NODE_NAME="Terrain_Rogersville_5Mi"`. Add: "Running bake on chunked input raises node-not-found — expected signature, not a pass." | §3 bar |
| §0 Preflight+backup `:42-56` | Eyeball `--version`; existence-only `Test-Path gltfpack.exe`; backup 5 paths, omits `.blend`, `data/world/**`, `businesses.json`; single-generation dir, not gitignored (`.gitignore` has no `_rollback_backup` entry); silent Copy-Item failures proceed | **New §0 structure:** (a) asserts: `python --version` + `python -c "import numpy"` MUST succeed (four tools `import numpy`; `pyproject.toml:1-8` declares no deps — state this); Blender `--version` MUST match `5.2`; gltfpack version + sha256 captured vs pin (packrep S1 — until pinned, record both, do not assert); `git status --porcelain` recorded (clean or record HEAD); one-Blender check (`Get-Process blender` count == 0 before build); free disk ≥ 3× intermediates. (b) **Backup set (see §Backup set below)** into `_rollback_backup\<yyyyMMdd-HHmmss>\` with per-file `Test-Path` + `Get-FileHash` verify; any missing copy = STOP. (c) Add `_rollback_backup/` to `.gitignore`. | Every assert nonzero ⇒ STOP before §1. Backup incomplete ⇒ STOP. |
| §1 Data refresh `:58-62` | Cite `:250` stale (real argparse `scripts/build_world_data.py:830`, `--osm` default dated snapshot `:831`); silently rewrites `businesses.json` in place; always returns 0; **no local `export_web_town.py` follow-on** (CI does it in `pages.yml`) | Conditional block: symbol-cite `main` argparse in `build_world_data.py`, name the dated `--osm` default explicitly ("reused silently unless inputs changed — confirm snapshot date"). **Insert step 1b:** `python scripts/export_web_town.py` MUST run after any §1 refresh so local `town.json` matches new `data/world/` before §5 cross-checks it. Note `businesses.json` is overwritten here (covered by §0 backup). | §1 exit 0 is meaningless alone; MUST confirm `town.json` mtime > §1 start and `build_report.json` written. Business-issue warnings in log = STOP-and-review, not pass. |
| §2 Blender build `:64-81` | `run_all :56-112` ≈ (real `def run_all` `scripts/build_in_blender.py:57`, return dict `:99-114`); save `:95` ≈ (`save_compressed_world(ROOT)` call, def `blender_scene.py` `save_compressed_world`); export cite `:17758-17762` stale (real `def export_world_glbs` `blender_scene.py:18947`); remedy imprecise: `visual_bytes` nested under `glbs` (`build_in_blender.py` return `"glbs": glbs`; `blender_scene.py:18951`), `collision_bytes` absent when collection empty (`:18978`) yet runbook never requires it; relative path contradicts "invoke from anywhere" | Symbol cites throughout (`run_all`, `save_compressed_world`, `export_world_glbs`). Command uses absolute `$R\scripts\build_in_blender.py`. **MUST (replace log-check paragraph):** "Log MUST contain `'glbs': {'visual_bytes': <n>0, 'collision_bytes': <m>0}` (nested — a bare `visual_bytes` substring is NOT sufficient) and MUST NOT contain `Traceback`. Spot stage counts MUST be non-zero. `$LASTEXITCODE` is ignored (Blender exits 0 on Python exceptions) — the dict check above is the gate." | Exit code: always 0, **never sufficient**. Gate = nested-dict + no-Traceback + nonzero stage counts. |
| §3 Ground bake `:83-93` | Cites ≈ (`GLB_PATH/OUT_DIR` defaults, `sys.argv` positional `:263-264`, writes `:316-321`); log lines exist (coverage `:308-309`, validation err `:338-339`, road delta `:365`) but **no numeric bar, exit 0** on low coverage; overwrites shipped `web/ground.*` pre-verify | Keep positional-only note + "no `--help` exists". **MUST:** "Accept only if `coverage:` line shows ≥ `<bar>%` cells valid AND `validation … max_abs_err=` ≤ `<bar> m` AND zero `Traceback`. Bars copied from `REBUILD4_QA_CHECKLIST.md` at fix time; if checklist and bake disagree, STOP (`bake_blender_ground.py` prints, never gates). Bake MUST run on plain GLB (§ Contradiction 5)." | Exit 0 always; gate = two numeric bars above. Tool-side nonzero exit = follow-on slice M3, not this doc pass. |
| §4 Chunk `:98-100` | Args ✓ (`--input/--output/--span`, `SPAN_THRESHOLD=800.0` `tools/chunk_glb.py:31`); **gate ✗:** `preserved=` line is NOT last (unchunkable list follows, `main` prints `:541-545`); `preserved=False` still writes output + exits 0 (bare `main()` `:548-549`) | Symbol-cite `SPAN_THRESHOLD`. **MUST:** "Chunk log MUST contain literal `preserved=True`. `preserved=False` = STOP even though exit code is 0 and output was written (discard output; root-cause before re-run). Unchunkable list MUST be reviewed (count + reasons printed after preserved line — preserved is not the last line)." | `$LASTEXITCODE==0` necessary, **not sufficient**. Gate = `preserved=True` literal. (M3 follow-on: nonzero exit on False.) |
| §4 Prune `:101-103` | Positional ✓ (`sys.argv[1], sys.argv[2]` `tools/prune_glb.py:3`); asserts no skins/animations in header; drops only unreachable nodes/meshes, BIN verbatim; **prints no `preserved=`** | Keep positional note; add "no `--help`; missing argv = IndexError". **MUST:** "Prune has no preserved line — gate is its kept-counts output line + output file exists + nonzero size. Do not expect `preserved=` here." | Nonzero size + counts line. |
| §4 Merge `:104-107` | Args cite `:236-240` stale (real argparse `tools/merge_chunks.py:247-257`; default input chunked-not-pruned `:248`; `--reuse-max 4` default `:254` undocumented); packed-input refusal ✓ (`:261-263`); conservation enforced | Symbol-cite `main` argparse; document `--cell 750` + `--reuse-max` default explicitly. **MUST:** "Merge log MUST contain `preserved=True` (`main` print). False is impossible — refusal precedes print (`SystemExit` on packed input, on conservation failure) — so absence of the line = failure. Exclusion counts MUST be recorded." | Nonzero on refusal ✓. Gate = `preserved=True` present. |
| §4 Checks `:109-111` | "chunk log ends `preserved=True`" false for chunk (above) and merge (draw-call line follows) | Delete "ends" wording. Replace with per-tool MUSTs from rows above (chunk: contains + not-last; prune: counts line; merge: contains). | — |
| §5 Extract `:113-124` | Args cite `:254-256` stale (real `:458-462`); **default `--glb` is PLAIN `:458` vs runbook-mandated merged `:116-117`**; `--buildings/--roads` `:461-462` undocumented; no packed-input guard (only merge guards); merged node names `merged_c{cell}_m{mat}` (`merge_chunks.py`) evade `EXCLUDE_RE` (`tools/extract_blender_buildings.py:51`, applied `:232`) that filters trees/terrain/roads on plain; warnings exit 0; "most matched" has no numeric bar | **MUST:** "Always pass `--glb rogersville_skate_world_merged.glb` explicitly — the default (plain GLB, `main` argparse `--glb`) is a different classification path (`EXCLUDE_RE` name filter applies on plain, evaded by `merged_c…` names on merged). Never run bare. Never run on packed GLB (garbage rects, no guard). Accept only if cross-check matched ratio ≥ `<bar>` AND rect count in `<band>` (promote band from `REBUILD4_QA_CHECKLIST.md`, e.g. 2,390–2,488 at audit HEAD — re-measure at fix time) AND zero `Traceback`." Document `--town/--buildings/--roads` defaults. | Exit 0 even on out-of-band counts; gate = ratio + band numerics. (M3 follow-on: default flip or packed-input refusal.) |
| §6 Pack `:126-131` | Command canonical ✓ (flags match `tools/merge_chunks.py` header string); binary from mutable `%TEMP%\opencode\gltfpack.exe`, preflight existence-only; writes directly over shipped file; expected extensions never stated (shipped carries `KHR_mesh_quantization` + `EXT_meshopt_compression`) | Keep command; cite canonical flag block (Contradiction 3). **MUST:** "`$LASTEXITCODE==0` AND output exists AND nonzero size AND (record gltfpack version + exe sha256; packrep pin pending — record, don't assert). State expected `extensionsUsed` ⊇ {`EXT_meshopt_compression`} (+ `KHR_mesh_quantization` as shipped today). Pack to scratch + move is follow-on M2/M4; until then §0 backup is the only rollback for this overwrite." | Nonzero ⇒ STOP. Existence-only preflight replaced by §0 version+hash capture. |
| **§6b Manifest (NEW)** | Absent. Neither `tools/build_manifest.py` nor `web/build_manifest.json` exists at HEAD; `tools/verify_rebuild.py` checks (a)–(e) only (header + `main`) | **Insert placeholder step now, tool follow-on M1:** "`python tools/build_manifest.py --write` then `--check` (trio spec). Until M1 lands this step reads: STOP — packs are unbound; record sha256+bytes of packed GLB / rects / ground pair in the rebuild log manually (see Proof bar)." Do not describe 6b as existing. | When M1 lands: `--check` nonzero = STOP. Until then: manual hash log is the bar. |
| §7 Verify `:133-145` | Exit contract ✓ (`return 1 if fails` `tools/verify_rebuild.py:350`); check list omits rows; frontage cites stale (symbol-cite instead: `PULL_TO_SIDEWALK_IDS`, `_sidewalk_pull`, `_footprint_box_params` in `blender_scene.py`; verify carries replica logic that can rot independently); **baseline stale** (runbook 7/5/2 exit 1 vs measured 14/0/0 exit 0 at `93fc92e`); bare command checks **default paths** (`--packed/--plain/--chunked/--merged/…` argparse `:323-334`) — stale intermediates PASS `nodes>0`, absent ones WARN-pass exit 0 | **MUST:** explicit paths: `python tools/verify_rebuild.py --packed assets\imported\rogersville_blender.glb --plain … --chunked … --merged …` (this run's outputs, full flag list from argparse). Delete/rename stale intermediates before §4 so WARN-pass is meaningful. Define acceptable WARN list explicitly (default: none for shipped files). Replace baseline with dated, commit-stamped line re-measured per rebuild: "Baseline at `<commit>` on shipped tree: `<n> PASS / 0 FAIL / 0 WARN`, exit 0 — re-measure, never copy forward." Keep pytest line. | Exit nonzero on FAIL ✓. Gate = all-PASS (or named-WARN list) on **explicit** paths + pytest green. |
| §8 Deploy `:147-166` | Triggers/export/staging/gate ≈ (symbol-cite `pages.yml` steps, drop line ranges; staging list omits `storyboard.html` etc. — cite by step name, not enumeration); **CI runs no verify/pytest** (unstated); `curl` without `--fail` exits 0 on 404 (`:163-166`); MD5 spot-check ✓ but no rect-count assert; **no phone-load step** | Keep trigger/gate prose with symbol cites. **MUST:** all probes `curl.exe --fail` (or `-f`); assert HTTP 200 each; live rect count == local count (`web/blender_buildings.json` length); sha256 local==live for packed GLB (MD5 retained only if sha256 unavailable — prefer sha256). State: "CI does not run verify — §7 green is the only gate." **Insert 8b phone-load:** "Deploy is not done at curl. On phone (primary target): open deployed URL, reach spawn, screenshot. Desktop curl never substitutes." | `--fail` nonzero on 404/500 = STOP. Phone-load FAIL = rollback §9. |
| §9 Rollback `:173-177` | Restores 4 of 5 backed-up paths (plain GLB backed up, never restored); `.blend`/`data/world`/`businesses.json` unrecoverable (never backed up); `town.json` restore nullified by CI regeneration from `data/world/` (`pages.yml` export step) unless `data/world` also restored; bare "commit, push" invites `git add -A` sweeping backup dir; (post-M1) manifest must roll back with trio | **MUST:** restore full §0 generation set (incl. plain GLB, `.blend` if §2 ran, `data/world/` + `businesses.json` if §1 ran); explicit `git add <each restored path>` list (never `-A`); note town rollback requires `data/world` restore (else CI regenerates). Post-M1: manifest rolls back atomically with trio. | Post-restore: re-run §7 verify (explicit paths) MUST be all-PASS before push. |
| Dressing `:179-203` | Substance ✓ (982 = 978 driveways + 4 fences, 15 `extended:true`, 963 derived — re-counted prior lane); cite `_add_drive_ribbon blender_scene.py:729` stale (real `:785` prior lane) | Keep substance; symbol-cite `_add_drive_ribbon` (`blender_scene.py`). Re-count at fix time; stamp counts with commit+date like header. | N/A |

### Backup set (§0 replacement — normative)

Generation dir `_rollback_backup\<stamp>\` (timestamped; keep last-good,
never overwrite prior generation). Every entry MUST `Test-Path` after copy;
incomplete ⇒ STOP. `.gitignore` gains `_rollback_backup/`.

| Path | Why (overwritten by) | §9 restore |
|---|---|---|
| `assets\imported\rogersville_blender.glb` | §6 pack direct-overwrite | always |
| `rogersville_skate_world.glb`, `rogersville_collision.glb` | §2 export; §5/§4 provenance | always (fixes today's unrestored plain) |
| `rogersville_skate_world.blend` (+ existing `*.bak-*` untouched) | §2 `save_compressed_world` in-place | if §2 ran |
| `web\ground.json`, `web\ground.bin` | §3 bake | always |
| `web\blender_buildings.json` | §5 extract | always |
| `town.json` | §1b local export; CI regen | only with `data/world/` (below) |
| `data\world\` (at minimum `buildings.json`, `roads.json`, `businesses.json`, `dressing.json`; full dir if §1 will run) | §1 refresh | if §1 ran |
| `web\build_manifest.json` | §6b (once M1 lands) | with trio, atomically |
| rebuild log: HEAD sha, gltfpack version+exe sha256, python/numpy versions | provenance for §7 baseline | record only |

### Tripwire test design (Slice R1 — the anti-rot mechanism)

New `tests/test_runbook_citations.py` (doc-fix slice; no tool dependency):

1. Parse `docs/coverage/REBUILD_RUNBOOK.md`; collect every `` `file.py:N` `` /
   `file.py:N-M` citation. **Fail if any bare line citation remains** outside
   an explicit allowlist (historical notes). This forces symbol citations.
2. Collect every symbol citation of form `` `symbol` in `file.py` `` /
   `(file.py, symbol)`; assert via `ast` (py) or grep (js/yml) that the symbol
   exists in that file. Missing ⇒ fail naming section + symbol.
3. Assert canonical flag string occurs exactly once as definition; other
   occurrences must be references ("see Contradiction 3"), not copies.
4. Assert §7 baseline line contains a 7-hex commit + date (staleness visible).
5. Assert §0 backup list ⊇ normative backup-set table (paths compare).

Pass bar: `python -m pytest tests/test_runbook_citations.py -q` green.
Until R1 exists, header "checked" claim stays struck (see Header row).

## Top risks

1. **Mixed trio, green by default (highest).** §§3/5/6 overwrite shipped files
   one at a time; §7 on bare defaults verifies whatever stale intermediates
   are on disk (`nodes>0` PASS, absent = WARN-pass exit 0). No manifest 6b
   binds the set. Silent wrong-world deploy; CI runs no verify. Mitigated by
   §7 explicit-paths MUST + §6b placeholder; closed only by M1+M4.
2. **Exit-code lie chain.** Only Blender's is documented today; chunk
   `preserved=False`, bake/extract warnings, §1 business issues, `curl` 404
   all exit 0. Pipeline's natural failure mode = publish degraded world with
   all shells green. Mitigated per-step MUSTs above; closed by M3 tool fixes.
3. **Rollback that isn't.** `.blend` / `data/world` / `businesses.json`
   overwritten with no backup; `town.json` restore nullified by CI regen;
   single-generation backup + unignored dir risks committing ~300 MB or
   losing the only fallback. Worst case = source-world loss. Fixed by §0
   backup set + §9 explicit restore (doc-only, do first).
4. **Extractor input ambiguity.** Default plain vs mandated merged are
   different classification paths (`EXCLUDE_RE` vs `merged_c…` evasion);
   forgotten flag still yields plausible rects passing eyeball cross-check.
   Doc MUST (always explicit `--glb`) mitigates; M3 (refuse/default-flip) closes.
5. **Citation rot recurs.** Symbol citations + tripwire (R1) are the only
   durable fix; prose "recheck annually" already failed same-day. §7 baseline
   and dressing counts must be commit-stamped or struck.

## Slice order (applier executes in order; each independently landable)

**Doc-only (this spec's scope — hours, one editing pass):**

- **R0 — Header + contradictions.** Strike false "checked" claim; insert
  tripwire-gated wording; symbol-cite Contradictions 1–5; canonicalize flags;
  strike/source 48.2/63.3 MB. (§Header, Contradiction rows.)
- **R1 — Tripwire test.** `tests/test_runbook_citations.py` per design above;
  must go green against the R0-fixed runbook before R2–R4 text is trusted.
  (If R1 cannot go green without tool changes, STOP and escalate — do not
  weaken the test to pass.)
- **R2 — Exit-code bars.** Per-step MUST blocks for §§1–8 incl. nested
  `glbs` dict (§2), `preserved=True` literals (§4), bake numerics (§3),
  extract ratio+band (§5), explicit verify paths + WARN policy + restamped
  baseline (§7), `curl --fail` + rect-count + sha256 (§8).
- **R3 — Backup + preflight.** §0 asserts (python/numpy/Blender-version/
  git/process/disk), normative backup set, timestamped generations,
  `.gitignore` entry; §9 full-restore + explicit `git add` + town caveat.
- **R4 — Missing steps.** §1b `export_web_town.py`; §5 conditional sign-texture
  remedy reference; §6b placeholder (manual hash log until M1); §8b
  phone-load acceptance. Promote QA-checklist numerics into runbook; fix
  checklist Pack/Extract order swap (`REBUILD4_QA_CHECKLIST.md` gate order).

**Follow-on tool slices (NOT in doc pass; boss slot required to prove):**

- **M1 — Manifest 6b** (trio S1): `tools/build_manifest.py --write|--check`,
  `web/build_manifest.json`, verify check (f). Replaces §6b placeholder.
- **M2 — Pack entrypoint** (packrep): canonical flags once, version+hash pin,
  scratch double-pack. Runbook §6 cites it.
- **M3 — Honest exit codes:** chunk nonzero on `preserved=False`; bake/extract
  threshold flags; packed-input refusal in extract/chunk/bake (merge pattern);
  extractor default flip or explicit refusal. Runbook MUSTs then simplify to
  `$LASTEXITCODE` — update tripwire expectations in same commit.
- **M4 — Atomic publish + verify --strict:** scratch-dir build, verify there,
  single copy-over; explicit paths required, no WARN-pass.

## Proof bar (dry-run checklist — specified, NOT run in this lane)

0. **Tripwire green + citation sweep.** `pytest tests/test_runbook_citations.py`
   PASS; grep finds zero bare `file.py:\d+` in runbook outside allowlist;
   every symbol citation resolves. (Today: ≥12 stale line cites — table above.)
1. **Argparse sweep.** `--help` for chunk/merge/extract/verify/build_world_data
   vs runbook commands. Record: prune + bake have no argparse (positional-only)
   — runbook must say "no `--help` exists" (R2).
2. **Preflight dry-run (fresh shell, no build).** Python+numpy smoke; Blender
   5.2 assert; gltfpack version+sha256 recorded; disk ≥ 3× intermediates;
   `git status` recorded; one-Blender check; backup-completeness matrix:
   every pipeline-writable path backed up or named accepted-loss.
3. **Fault drills (scratch copies only).** (a) Chunk edited copy →
   `preserved=False` exit code observed (today: 0 — write observed value into
   §4). (b) Extract packed GLB to scratch → garbage vs refusal recorded.
   (c) Bake chunked GLB → node-not-found raise signature recorded.
   (d) `curl --fail` bogus Pages path → nonzero. Each observed code lands in
   the runbook next to its step (R2 evidence).
4. **Double-pack proof:** same merged plain packed twice to scratch, canonical
   flags; sha256+bytes identical. Also pack drift variants to scratch to
   measure (not assert) the `-cc` delta.
5. **Manifest 6b drill (post-M1):** `--write` twice byte-identical; flip one
   rect byte in scratch → `--check` exit 1 naming file.
6. **Full boss rebuild with evidence log.** Per step: command,
   `$LASTEXITCODE`, in/out mtime+sha256, exact MUST literal checked. §7
   explicit paths; intermediates cleared before §4. Pass = verify all-PASS
   (or named WARNs), pytest green, live `curl --fail` 200s + live rect count
   == local + sha256 local==live, **phone loads deployed build to spawn**
   (screenshot).
7. **Rollback drill (scratch clone):** restore generation, re-verify, confirm
   deployed set == pre-rebuild set; record town.json/CI-regen caveat.

## Limits

Static design lane at `726782d` (read-only; runbook untouched). Line numbers
in the evidence column are audit-time facts for the applier's verification —
the fixed runbook itself must contain none. Numeric bars (bake coverage/err,
extract ratio/band, WARN policy) are placeholders to be filled from
`REBUILD4_QA_CHECKLIST.md` + a measured rebuild at fix time, not invented
here. gltfpack pinning, manifest schema, and tool exit-code changes are
owned by packrep/trio/M-slices; this spec only guarantees the runbook text
stops lying about them.
