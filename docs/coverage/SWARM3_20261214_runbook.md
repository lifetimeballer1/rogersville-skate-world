# SWARM3 — Rebuild runbook accuracy audit: `REBUILD_RUNBOOK.md` vs the actual tools (2026-12-14)

Scope: read-only audit via junction `rogersville-world` only, game HEAD
`93fc92e` (verified `git rev-parse --short HEAD`). **No build, Blender,
gltfpack, or code edit was run.** One read-only execution was made and it is
labelled where used: `python tools/verify_rebuild.py` against the on-disk
tree (reads only; output quoted in §Step-by-step, step 7). Sibling lanes:
`SWARM3_20261214_packrep.md` (binary pinning / double-pack proof) and
`SWARM3_20261214_trio.md` (hash-manifest spec, proposed step 6b). This lane
audits the runbook itself, step by step, against `chunk_glb.py`,
`prune_glb.py`, `merge_chunks.py`, `extract_blender_buildings.py`,
`bake_blender_ground.py`, `verify_rebuild.py`, `build_in_blender.py`,
`build_world_data.py`, and `.github/workflows/pages.yml`.

## Verdict

**CONDITIONAL FAIL — do not run an unmodified publishable rebuild from this
runbook until the S-slice doc fixes land. The command strings are mostly
right; the acceptance prose around them is not.**

What survives audit: the pipeline order (header `REBUILD_RUNBOOK.md:3-5`),
the explicit-arg invocations in steps 3–6, the canonical pack-flag string
`-c -vpf -vtf -kn -km` (`:129-130`, matching `tools/merge_chunks.py:5`), and
the dressed-record facts in the closing section (982 records, 15
`extended:true`, 963 derived driveways, 4 fences — re-counted read-only this
pass). An experienced boss who already knows the pipeline can follow it.

What fails:

1. **The header's truth claim is already false.**
   `REBUILD_RUNBOOK.md:5-6` asserts *"Every command/flag below was checked
   against the cited source line on 2026-12-14."* At `93fc92e` on that same
   date, at least ten citations point at the wrong lines (drift table below:
   `build_world_data.py:250` vs real `:830`; merge args `:236-240` vs real
   `tools/merge_chunks.py:247-257`; extract args `:254-256` vs real
   `tools/extract_blender_buildings.py:458-462`; Blender export
   `blender_scene.py:17758-17762` vs real `:18947-18979`;
   `web/game.js:2073` vs real `:2341`). The commands were evidently checked
   against an earlier same-day tree; the citation layer rotted within hours.
   A reader who trusts "checked" will follow dead refs and, worse, trust the
   stale baseline (§7 claims 7 PASS / 5 FAIL / 2 WARN exit 1; measured today
   on the shipped tree: **14 PASS / 0 FAIL / 0 WARN, exit 0**).
2. **Exit-code lies are deeper than the one the runbook names.** The runbook
   correctly warns that Blender exits 0 on Python exceptions (`:77-81`) but
   misses the same class everywhere else: `chunk_glb.py` prints
   `preserved=False` and unchunkable occurrences yet writes output and exits
   0 (`tools/chunk_glb.py:541-545,548-549`); bake and extract print warnings
   with no numeric bar and exit 0 (`bake_blender_ground.py:308-309,369-371`;
   `extract_blender_buildings.py:587-590,612-613`); `curl` probes in step 8
   lack `--fail`, so a 404 exits 0 (`REBUILD_RUNBOOK.md:163-166`); and the
   step-2 remedy itself is imprecise — `visual_bytes` is nested under
   `glbs` (`scripts/build_in_blender.py:99,114`;
   `blender_scene.py:18951`), and a build whose collision collection is
   empty emits no `collision_bytes` at all (`blender_scene.py:18954,18978`)
   while still passing the runbook's log check.
3. **Backup/rollback do not cover what the pipeline overwrites.** Step 0
   backs up the shipped packed GLB, plain GLB, `ground.*`,
   `blender_buildings.json`, `town.json` (`REBUILD_RUNBOOK.md:52-55`) — but
   step 2 overwrites `rogersville_skate_world.blend` in place
   (`blender_scene.py:18987-18989`, no backup anywhere in step 0), step 1
   overwrites all of `data/world/` plus `businesses.json` in place
   (`scripts/build_world_data.py:897,910-911,920-921,937`), and steps 3/5/6
   overwrite the shipped trio files one at a time before step 7 verifies
   anything. Rollback (§9, `:173-177`) then restores `town.json` — a file
   Pages regenerates from `data/world/` on every deploy
   (`pages.yml:27-28`) — so a rollback after a bad step-1 data refresh
   quietly does nothing for the town data. The backup directory is also
   single-generation (re-running step 0 overwrites the only fallback) and is
   **not gitignored** (`.gitignore:1-36` has no `_rollback_backup` entry), so
   the §9 instruction to "commit, push" risks committing ~300 MB of backups
   under a careless `git add`.
4. **Step 5's mandated input contradicts the tool's default — and the two
   inputs are not algorithmically equivalent.** The runbook mandates
   `--glb rogersville_skate_world_merged.glb` (`:116-117`); the extractor's
   default is the pre-chunk plain GLB (`extract_blender_buildings.py:458`),
   and its docstring describes only the plain input (`:2,18`). On the merged
   file, merge-created nodes are named `merged_c{cell}_m{mat}`
   (`merge_chunks.py:723-725`), which evade the extractor's name-based
   exclusion regex (`extract_blender_buildings.py:51-55,232-234`) that
   filters trees/terrain/roads/dressing wholesale on the plain file. Extract
   on the wrong input (or a forgotten flag) therefore runs a different
   classification path and can still produce plausible rects. Trio Risk 4
   (`SWARM3_20261214_trio.md:302-309`) flagged the commander-dependence; the
   name-filter interaction makes it worse than "same geometry, either file."
5. **Missing steps:** the trio manifest step 6b (trio `:193-202` — neither
   `tools/build_manifest.py` nor `web/build_manifest.json` exists at HEAD,
   and `verify_rebuild.py` has no manifest check, header `:4-18` lists only
   (a)–(e)); Python/numpy prerequisites (four tools `import numpy` —
   `chunk_glb.py:28`, `merge_chunks.py:57`, `bake_blender_ground.py:28`,
   `extract_blender_buildings.py:28` — while `pyproject.toml:1-8` declares
   no dependencies and the runbook never checks Python at all); a local
   `scripts/export_web_town.py` run after step 1 (CI runs it,
   `pages.yml:28`; without it the extractor cross-checks against a stale
   local `town.json`, `extract_blender_buildings.py:605-613`); sign-texture
   generation after a data refresh that adds businesses (verify check (d)
   would FAIL with no remedy step, `verify_rebuild.py:289-295`); explicit
   verify arguments tying step 7 to step 6's output (bare defaults check
   whatever stale intermediates are on disk, `verify_rebuild.py:323-334`);
   and a phone-load acceptance step (§8 ends at `curl`/MD5,
   `REBUILD_RUNBOOK.md:161-171`).

**Bottom line:** treat the runbook today as an experienced operator's
mnemonic, not as a checked procedure. The S-slice below is doc-only and
small; until it lands, every green light along the pipeline is an eyeball
judgment over exit-0-with-warning output, and the first failure mid-pipeline
leaves a mixed trio (new ground or rects, old packed GLB) on disk with no
mechanical way to tell.

## Glossary (6)

- **Exit-code lie** — tool prints a failure (or warning) but exits 0, so
  shell chaining `&&` / eyeballing `$LASTEXITCODE` reports success. Blender
  step 2, chunk `preserved=False`, bake/extract warnings, `curl` without
  `--fail`.
- **Preserved=** — the triangle-conservation line chunk and merge print
  (`chunk_glb.py:541-542`, `merge_chunks.py:785`). Merge *enforces* it
  (refuses to write, `:482-484,733-735`); chunk only *reports* it. Prune
  never prints it (`prune_glb.py:48`).
- **WARN-pass** — `verify_rebuild.py` reports an absent intermediate as WARN
  and still exits 0 (`:128-130,350`). "All PASS" (runbook `:133`) is
  stricter than the tool's exit contract; the runbook never defines which
  WARNs are acceptable.
- **Trio / manifest 6b** — the three hand-derived shipped artifacts (packed
  GLB, rects, ground pair) and the proposed hash-manifest step between pack
  and verify (trio `:193-202`). Neither the tool nor the manifest exists at
  HEAD; this lane audits its absence, not its design.
- **Canonical pack flags** — `-c -vpf -vtf -kn -km`
  (`REBUILD_RUNBOOK.md:28-30,129-130`; third copy at `merge_chunks.py:5`).
  Drift copies: `-cc` prototype trials (`PERF_MERGE_PROTO.md:33,75,111`) and
  `-kn -km`-only per-node pack (`WEB_PERF.md:180`). Packrep lane owns the
  pinning analysis; here it is a runbook-accuracy item.
- **Rollback generation** — one complete backup set in `_rollback_backup\`.
  Step 0 overwrites the previous generation in place (`:52-55`); there is
  no timestamping, no keep-last-good, and the directory is not gitignored.

## Step-by-step drift table (HEAD `93fc92e`, file:line)

Legend: ✓ correct · ≈ claim right, citation/wording off · ✗ wrong or missing.

| Runbook step | Claim | Actual tool/script | Verdict |
|---|---|---|---|
| Header `:3-6` | pipeline order; *"every command/flag checked against cited source line on 2026-12-14"* | Order matches tools; ≥10 citations stale same-day (rows below) | ✗ claim false at HEAD |
| Contradiction 1 `:16-21` | meshopt web pack OK; `web/game.js:2073` `setMeshoptDecoder` | Decoder wired at `web/game.js:2341` (import `:18`); `AGENTS.md:56` plain-GLB ban confirmed | ≈ |
| Contradiction 2 `:22-25` | Blender 5.2 pinned; `tools/build_player_variants.py:4` | `:4` shows 5.2 path ✓; 5.2 exe exists on this box (Test-Path only this pass; no version run) | ✓ |
| Contradiction 3 `:26-32` | boss flags superset `-c -vpf -vtf -kn -km`, verified in `gltfpack -h`; t12 orig 48.2 MB vs merged-750 63.3 MB at boss flags | Flag string matches `merge_chunks.py:5`; `-cc` drift at `PERF_MERGE_PROTO.md:33,111-113`, `-kn -km` at `WEB_PERF.md:180`; 48.2/63.3 figures appear **nowhere else in repo** (unsourced); no `-h` output captured | ≈ (flags ✓, proof ✗) |
| Contradiction 5 `:38-40` | bake defaults plain GLB (`bake_blender_ground.py:31,263`), node `:33`; bake before chunk | `:31-32` GLB/OUT defaults, `:263-264` argv, `NODE_NAME :33` ✓; chunking rewrites node to tiles (`chunk_glb.py:2-15`) | ✓ |
| §0 preflight `:49-56` | Blender `--version` (eyeball), `Test-Path` gltfpack, backup 5 paths into `_rollback_backup\` | No version *assert*, no python/numpy check, no gltfpack version/hash, no disk/git-clean/process check; backup omits `.blend`, `data/world/**`, `businesses.json`; dir not in `.gitignore`; missing-file copies are non-terminating in PowerShell (build proceeds on incomplete backup); `AGENTS.md:58` one-Blender rule cited `:44` with no enforcement command | ✗ incomplete |
| §1 data refresh `:58-62` | conditional; `build_world_data.py:250` argparse `--osm/--census/--out` | Argparse at `scripts/build_world_data.py:830-834`; defaults pin a **dated snapshot** `osm_rogersville_2026-12-12.osm` (`:831`) silently reused; also rewrites `businesses.json` in place (`:920-921`) and always `return 0` (`:942`) even with business issues (`:939-940`); **no local `export_web_town.py` step follows** (CI does it, `pages.yml:28`) | ✗ citation + missing follow-on |
| §2 Blender build `:64-81` | `run_all :56-112`, saves `:95`, exports plain+collision `blender_scene.py:17758-17762`; log must contain `visual_bytes`, no Traceback; exits 0 on exceptions | `run_all` def `:57`, return `:99-114`; save at `:97` (`save_compressed_world` real location `blender_scene.py:18982-18989`); export def `:18947-18979`, `visual_bytes` nested `:18951` under `glbs` (`build_in_blender.py:114`), printed by `print(run_all())` `:117-118`; `collision_bytes` absent if collection empty (`:18954,18978`) — runbook never requires it; relative script path in shown command contradicts "invoke from anywhere" (`:70` vs `:73-74`); no `$LASTEXITCODE`/grep commands given | ≈ commands ✓, checks ✗ |
| §3 ground bake `:83-93` | bare `python tools/bake_blender_ground.py`; positional `[glb] [out_dir]` defaults `:263-264`; writes `:316-321`; accept on coverage % + road-delta lines | Citations ✓ (`:31-32,263-264,316-321`); log lines exist (`:308-309` coverage, `:364-366` road delta) but **no numeric bar and no nonzero exit** on low coverage/validation error (`:338-339` max err printed only); missing `Terrain_Rogersville_5Mi` on chunked input raises (`:123,141-142`) exit 1 — runbook doesn't state the signature; overwrites shipped `web/ground.*` before any verify | ≈ |
| §4 chunk `:98-100` | `--input/--output`, args `:267-270`, span default 800 m | ✓ (`chunk_glb.py:267-270`, `SPAN_THRESHOLD=800.0 :31`); unchunkable/skinned/etc. left in place (`:12-15`) and only *listed* (`:543-545`) | ✓ args, ✗ gate (below) |
| §4 prune `:101-103` | positional src dst (`prune_glb.py:3`); asserts no skins/animations (`:11`) | ✓ (`:3,11`); but prune drops only unreachable **nodes/meshes**, BIN verbatim (`:24-26,34-46`) — accepts no `--help`, IndexError on missing argv; prints no `preserved=` (`:48`) | ≈ |
| §4 merge `:104-107` | `--cell 750`, args `:236-240`; refuses packed/quantized | Args real at `merge_chunks.py:247-257` (default input is **chunked, not pruned** `:248`; `--reuse-max 4` default `:254` undocumented in runbook); refusal ✓ `:261-263`; triangle conservation enforced `:482-484,733-735` | ≈ |
| §4 checks `:109-111` | *"chunk log ends `preserved=True`; merge log `preserved=True`"* | Chunk: preserved line is **not last** (unchunkable count+list follow, `chunk_glb.py:541-545`) and `preserved=False` still exits 0 and writes output (`:548-549` bare `main()`); merge: preserved at `:785` followed by draw-call line `:786-787`, and False is impossible (refusal precedes print); prune: no preserved line at all | ✗ |
| §5 extract `:113-124` | `--glb …_merged.glb --out web/blender_buildings.json`; args `:254-256`; must be plain; accept on cross-check line | Args real at `extract_blender_buildings.py:458-462` — **default `--glb` is the plain GLB `:458`** (trio Risk 4), and `--buildings/--roads` (`:461-462`) that feed the frontage union are undocumented in runbook; no packed-input guard (no `extensionsUsed` check anywhere in tool — grep 0 hits; only merge guards, `merge_chunks.py:261-263`); merged-input node names `merged_c…` (`merge_chunks.py:723-725`) evade `EXCLUDE_RE` (`extract…:51-55,232`); warnings exit 0 (`:473-474` no footprints, `:587-590` rect count outside 100–4000, `:612-613` unmatched count); runbook's "most matched" has no numeric bar (QA checklist `REBUILD4_QA_CHECKLIST.md:48-51` supplies 2,390–2,488 rects — runbook doesn't) | ✗ |
| §6 pack `:126-131` | `gltfpack -i …_merged.glb -o assets/imported/rogersville_blender.glb -c -vpf -vtf -kn -km` | Command string canonical ✓ (packrep `:113-129`); binary from mutable `%TEMP%\opencode\gltfpack.exe`, preflight existence-only (`:51`); no version/hash capture, no `$LASTEXITCODE` check, writes **directly over shipped file** (no scratch+rename, no double-pack); shipped pack today carries `KHR_mesh_quantization` alongside meshopt (verify output below) — runbook never says what extensions to expect | ≈ command, ✗ provenance |
| §6b manifest | — *(absent)* | Proposed between pack and verify (trio `:193-202`). At HEAD neither `tools/build_manifest.py` nor `web/build_manifest.json` exists; `verify_rebuild.py` header `:4-18` lists checks (a)–(e) only, `main :337-341` calls five checks | ✗ missing step |
| §7 verify `:133-145` | bare `verify_rebuild.py` + pytest; exits nonzero on FAIL; baseline *"7 PASS / 5 FAIL (all frontage) / 2 WARN, exit 1"* on pre-slice-6 assets | Exit contract ✓ (`verify_rebuild.py:17,350`); check list ≈ header `:4-18` (runbook omits plain/chunked/merged/collision rows `:125-137` and ground.bin size `:280-286`); frontage citations `blender_scene.py:1805-1814,2226-2243` stale — real `PULL_TO_SIDEWALK_IDS :2131`, `_sidewalk_pull :2134-2168`, `_footprint_box_params :2097` (verify carries *replica* logic `:140-194` that can rot independently); **baseline stale**: read-only run this pass on shipped tree → `14 checks: 14 PASS, 0 FAIL, 0 WARN`, exit 0 (packed 41.3 MB, ext=`KHR_mesh_quantization,EXT_meshopt_compression,…`); bare command checks **default paths** (`:323-334`) — stale intermediates from a previous build PASS with `nodes>0` (`:133`), absent ones WARN-pass (`:128-130`) | ✗ baseline + ✗ path binding |
| §8 deploy `:147-166` | push triggers `pages.yml:4-5`; re-export `:28`; stages list `:31-43`; Pages gate `:44-63`; curl checks + MD5 | Triggers `:4-6` (+dispatch `:6`); export `:27-28` ✓; staging real `:29-45` — runbook omits `storyboard.html` (`:32`) and `docs/coverage/{EXTERNAL_REVIEW_QUEUE,MODEL_LOOP_BRIEF,PERF_MERGE_PROTO}.md` (`:36-37`), cites player copies at `:44-45` outside its range; gate real `:46-68` (+outputs `:20-21`, deploy `needs :76-78`); **CI never runs verify/pytest** (build job `:18-74` has no such step); `curl -sI/-s` without `--fail` (`:163-166`) exits 0 on 404; no rect-count/live-vs-local content assert (QA checklist `:127-128` has both); **no phone-load step** | ≈ triggers, ✗ checks |
| §9 rollback `:173-177` | restore packed GLB, `ground.*`, rects, `town.json` from backup; commit, push | Restores 4 of 5 backed-up paths (plain GLB backed up `:54` never restored — harmless for deploy, breaks next rebuild provenance); `.blend`/`data/world`/`businesses.json` unrecoverable (never backed up); `town.json` restore **ineffective vs CI regeneration** (`pages.yml:28`) unless `data/world` also restored; no explicit `git add <paths>` (bare "commit" invites `-A` sweeping `_rollback_backup\`); manifest must roll back with trio once 6b lands (trio `:210-212`) — absent here | ✗ |
| Dressing § `:179-203` | 982 records; 15 extended; derived 2–40 m hints; fences 4; zero mailbox/hydrant/bin; `_add_drive_ribbon` `blender_scene.py:729` | Counts re-verified read-only: 982 = 978 driveway + 4 fence, 15 extended, 963 derived ✓; ribbon def real at `blender_scene.py:785` (citation stale); opaque-only merge warning matches `merge_chunks.py:30-31` exclusions ✓ | ✓ substance, ≈ citation |

Positive control: the QA checklist that consumes this runbook
(`REBUILD4_QA_CHECKLIST.md:19-57`) already compensates for several gaps —
numeric rect band (`:48-51`), packed-size band (`:44-47`), "WARN only for
absent intermediates" (`:52-56`), live rect-count asserts (`:127-128`) — but
it also inherits one error: its gate order lists Pack (`:44`) before Extract
(`:48`) under an "in order" heading (`:19`), swapped vs runbook §§5–6
(harmless only because both read the merged plain). A runbook fix should
promote the checklist's numeric bars into the runbook itself so the two
stop diverging.

## Top 5 risks

1. **Mixed trio on disk, green by default.** Steps 3, 5, 6 overwrite
   `web/ground.*`, `web/blender_buildings.json`, and the packed GLB in
   place, one at a time; step 7 then verifies *default paths*
   (`verify_rebuild.py:323-334`), so a forgotten re-pack (or a stale
   `*_merged.glb` from last month) still reports PASS on `nodes>0`
   (`:133-135`). With no manifest 6b, nothing binds the four files to each
   other or to their inputs. Failure mode is silent: new collision under
   old visuals ships, Pages deploys it (CI runs no verify,
   `pages.yml:18-74`), phone loads a consistent-looking wrong world.
2. **Exit-code lie chain (only the first link is documented).** Blender
   exit-0-on-exception is warned (`REBUILD_RUNBOOK.md:77`) but its remedy is
   a nested-key substring (`visual_bytes` under `glbs`,
   `build_in_blender.py:114`; `blender_scene.py:18951`) with no
   `collision_bytes` requirement (`blender_scene.py:18954`). Chunk exits 0
   on `preserved=False` (`chunk_glb.py:541-545,548-549`). Bake/extract have
   no thresholds (`bake_blender_ground.py:308-309`;
   `extract_blender_buildings.py:587-590,612-613`). Step-1 data refresh
   returns 0 despite business issues (`build_world_data.py:939-942`).
   `curl` probes lack `--fail` (`REBUILD_RUNBOOK.md:163-166`). Every link
   defaults to "continue" — the pipeline's natural failure mode is
   publishing a degraded world with all shells green.
3. **Rollback that isn't.** No `.blend` backup before step 2 overwrites it
   (`blender_scene.py:18987-18989`); no `data/world`/`businesses.json`
   backup before steps 1 (`build_world_data.py:897,910,920-921,937`);
   `town.json` restore nullified by CI regeneration (`pages.yml:28`);
   single-generation backup overwritten by the next run's step 0
   (`REBUILD_RUNBOOK.md:52-55`); backup dir unignored (`.gitignore:1-36`)
   inside a repo the runbook tells the operator to commit+push (`:175-177`).
   Worst case is unrecoverable source-world loss, not a bad deploy.
4. **Extractor input ambiguity (plain default vs merged mandate).** Default
   `--glb` is plain (`extract_blender_buildings.py:458`); runbook mandates
   merged (`REBUILD_RUNBOOK.md:116-117`); merged node names evade the
   name-exclusion filter (`merge_chunks.py:723-725` vs
   `extract_blender_buildings.py:51-55,232-234`); no packed-input guard in
   extract/bake/chunk (only merge refuses, `merge_chunks.py:261-263`).
   Rects extracted from the wrong intermediate still pass the cross-check
   eyeball (`extract…:612-613`) and only the five frontage ids are gated
   downstream (`verify_rebuild.py:31,219-264`). This is trio Risk 4 with
   the mechanism named.
5. **Pack provenance is folklore (packrep lane, runbook surface).**
   Binary unpinned in mutable TEMP, existence-only preflight
   (`REBUILD_RUNBOOK.md:51,129`); flag string exists in three unlinked
   copies (`:129-130`, `merge_chunks.py:5`, plus drift copies
   `PERF_MERGE_PROTO.md:33,111` `-cc` and `WEB_PERF.md:180` `-kn -km`);
   verify checks only `EXT_meshopt_compression` presence + counts>0
   (`verify_rebuild.py:119-122`), never flags/version/input-hash. A wrong
   flag or new binary produces a different shipped file that every gate
   passes and the MD5 live-check (`REBUILD_RUNBOOK.md:167-170`) then
   faithfully confirms against the deployed wrong file. (Citation rot —
   §header claim vs ten stale refs, §7 baseline vs measured 14/0/0 — is the
   same disease in the documentation layer; fix mechanism in S4/L3 below.)

## Doc-fix slices

### S — doc-only corrections (hours; no tool changes)

- **S1. Re-pin every citation + stamp the claim.** Update the ten stale refs
  in the drift table to HEAD lines (or better, cite symbol names —
  `def export_world_glbs` — which survive line drift). Replace header
  `:5-6` "checked … on 2026-12-14" with `checked at <commit> on <date>` plus
  a recheck command (the grep set in Proof bar 0). Fix `visual_bytes` →
  require `'glbs': {'visual_bytes': >0, 'collision_bytes': >0}` nested
  (`build_in_blender.py:99,114`; `blender_scene.py:18951,18978`).
- **S2. Make every prose check mechanical.** Chunk: require literal
  `preserved=True` *and* stop on exit-0-with-False (note preserved line is
  not last, `chunk_glb.py:541-545`); prune: check its single kept-counts
  line (`prune_glb.py:48`); merge: preserved=True guaranteed-by-refusal
  (`merge_chunks.py:785`). Bake: numeric bars (coverage %, max err from
  `:338-339`). Extract: rect band + matched ratio from
  `REBUILD4_QA_CHECKLIST.md:48-51`. Step 8: `curl --fail`, assert 200s,
  live rect count == local count. Add `$LASTEXITCODE` asserts after steps
  2 and 6. Promote QA-checklist numeric bars into the runbook.
- **S3. Complete preflight + backup.** Add: `python --version` + `import
  numpy` smoke; Blender version *assert* (not eyeball); gltfpack version +
  exe sha256 pin (packrep S1); free-disk check (intermediates measured
  269 MB plain / 508 MB chunk / 689 MB merged this pass); `git status`
  clean-or-record-HEAD; single-Blender process check. Backup: add
  `.blend` (timestamped `*.bak-*`, already gitignored pattern
  `.gitignore:8,31`), `businesses.json`, and — if step 1 will run —
  `data/world/`; make backup dir timestamped+generation-kept; verify each
  copy exists after Copy-Item; add `_rollback_backup/` to `.gitignore`.
- **S4. Insert missing steps.** (a) After §1: `python
  scripts/export_web_town.py` (mirrors `pages.yml:28`) so local `town.json`
  matches new `data/world` before extract cross-checks it. (b) Conditional
  sign generation when verify (d) would fail (`verify_rebuild.py:289-295`)
  — name the script `scripts/generate_sign_textures.py` or state owner.
  (c) §7: pass explicit `--packed/--plain/--chunked/--merged` = this run's
  outputs; delete/rename stale intermediates before §4 so WARN-pass
  (`verify_rebuild.py:128-130`) is meaningful; define acceptable WARNs;
  replace §7 baseline with measured-at-HEAD line (14/0/0 @ `93fc92e`,
  re-measure per rebuild). (d) §8: add phone-load step (spawn, screenshot)
  after curl; state CI runs no verify. (e) §9: explicit `git add <paths>`
  list; state town rollback requires `data/world` restore; restore plain
  GLB too or say why not.
- **S5. Flag hygiene (doc half).** One canonical block; annotate the two
  drift docs (`WEB_PERF.md:180`, `PERF_MERGE_PROTO.md:33,111`) "historical
  trial flags — not the pipeline pack" or link them to the canonical line;
  source or strike the 48.2/63.3 MB t12 figures (`REBUILD_RUNBOOK.md:32`).

### M — small tool/runbook wiring (one focused pass each; needs boss slot to prove)

- **M1. Manifest step 6b (trio S1).** `tools/build_manifest.py --write|
  --check`, `web/build_manifest.json`, runbook step between §6 and §7,
  `verify_rebuild.py` check (f) with `derived_from` (`verify_rebuild.py`
  header `:4-18` gains (f); trio `:191-215` is the spec). Until this lands,
  Risk 1 stands.
- **M2. Pack entrypoint (packrep M).** `tools/pack_world.py`: canonical
  flags once, version+exe-hash pin assert, double-pack to scratch, refuse
  overwrite on mismatch. Runbook §6 and `merge_chunks.py:5` then cite it.
- **M3. Honest exit codes.** Chunk: exit nonzero on `preserved=False` (or
  `--allow-unchunkable` opt-in) (`chunk_glb.py:541-549`). Bake/extract:
  threshold flags with nonzero exit. Extract/chunk/bake: refuse
  `EXT_meshopt_compression`/`KHR_mesh_quantization` inputs like merge does
  (`merge_chunks.py:261-263` pattern). Fix extractor default `--glb` to the
  merged file or refuse non-merged inputs explicitly
  (`extract_blender_buildings.py:458`) — one of the two, named in runbook.
- **M4. Atomic-ish publish.** Build ground/rects/packed into a scratch dir,
  verify there, then copy over shipped paths in one step (closes the
  mixed-trio window between §§3–7). Verify gains a `--strict` mode:
  intermediates required, explicit paths required, no WARN-pass.
- **M5. Citation-rot tripwire.** A tiny checker (script or test) that every
  `file:line` in the runbook resolves to a line containing the claimed
  symbol — or an ADR to cite symbols not lines. Either kills the class
  that produced the false header claim.

### L — structural (with trio/packrep L slices)

- **L1. CI verify + Pages gate.** Run `verify_rebuild.py` + manifest
  `--check` in CI and gate Pages on it (trio S2/S4; today `pages.yml:18-74`
  runs neither). Advisory first, gating after proof drills pass.
- **L2. CI re-derivation.** Re-run bake/extract (and eventually pack with a
  checksum-pinned gltfpack) in CI scratch and diff vs committed files —
  upgrades checks from binding to derivation (trio M2/L1, packrep L6).
- **L3. End-to-end reproducibility.** Two-clean-rebuild byte comparison
  through Blender→pack (packrep proof 7) — settles whether the plain stage,
  not just pack, is deterministic; runbook then gains golden hashes/sizes
  per stage instead of prose spot-checks.

## Proof bar (dry-run checklist — specified, NOT run in this lane except 7-baseline)

0. **Citation sweep.** Scripted: extract every `path:line` from the fixed
   runbook, assert the line contains the claimed symbol/flag. Pass = 0
   stale. (This pass's manual result at HEAD: ≥10 stale — table above.)
1. **Argparse sweep.** `--help` for chunk/merge/extract/verify/
   build_world_data vs runbook commands. Expected discoveries to record:
   prune and bake have **no argparse** (`prune_glb.py:3` bare argv;
   `bake_blender_ground.py:263-264` bare argv) — runbook must state
   positional-only explicitly (it does for both, `:87,101-103` — keep, and
   add "no --help exists").
2. **Preflight dry-run (fresh shell, no build).** Python version + numpy
   import; Blender `--version` assert = 5.2; gltfpack version+sha256 vs pin;
   disk free ≥ 3× measured intermediates; `git status` recorded; one-Blender
   check; backup-completeness matrix: every pipeline-writable path
   (`.blend`, plain/chunked/pruned/merged GLBs, `web/ground.*`, rects,
   packed GLB, `data/world/**`, `businesses.json`, `town.json` locally)
   is either backed up or named accepted-loss.
3. **Fault drills (scratch copies only).** (a) Chunk a truncated/edited
   copy → observe `preserved=False` exit code (expected today: 0 — drill
   documents the lie; after M3: nonzero). (b) Extract with `--out` to
   scratch from packed GLB → record garbage-vs-refusal (today: no guard).
   (c) Bake the chunked GLB → expect node-not-found raise
   (`bake_blender_ground.py:123`). (d) `curl --fail` a bogus Pages path →
   nonzero. Each drill's *observed* exit code is written into the runbook
   next to the step.
4. **Double-pack proof** (packrep Proof 0): same merged plain input packed
   twice to scratch paths with canonical flags; sha256+bytes identical.
   Also pack with `-cc` and `-kn -km` only to scratch to *measure* the
   drift delta the docs claim (`PERF_MERGE_PROTO.md:111-113`).
5. **Manifest 6b drill** (needs M1; trio Proof 0–2): `--write` twice
   byte-identical; flip one rect byte in scratch → `--check` exit 1 naming
   the file; touch merged plain without re-extract → verify (f) FAILs
   locally while CI `--check` passes (documents trio Risk 1 honestly).
6. **Full boss rebuild with per-step evidence log.** Per step record:
   command, `$LASTEXITCODE`, input/output mtime+sha256, the exact log line
   checked (not "looks fine"). Step 7 with explicit paths; intermediates
   deleted before §4 so WARN cannot hide staleness. Pass = verify all-PASS
   (or named-WARN list), pytest green, live `curl --fail` 200s + live rect
   count == local + sha256 local==live, **phone loads deployed build and
   reaches spawn** (screenshot; desktop curl never substitutes).
7. **Rollback drill (scratch clone).** Restore from backup generation,
   re-run verify + manifest check, push to a throwaway branch: confirm
   deployed set == pre-rebuild set, and record the town.json caveat
   (staged town == regenerated-from-current-`data/world`, `pages.yml:28`).
   *Baseline measured in this lane (read-only, shipped tree @ `93fc92e`):*
   `verify_rebuild.py` → 14 PASS / 0 FAIL / 0 WARN, exit 0 — replace the
   runbook's 7/5/2 baseline with a dated, commit-stamped one via S4.

## Limits of this audit

Static, read-only lane: no Blender build, bake, chunk/prune/merge, extract,
pack, pytest, browser, or phone run was executed. The single execution
(`verify_rebuild.py`, reads only) is labelled and its full output is
summarized in step 7 / Proof 7; it proves the baseline drift, not rebuild
correctness. `gltfpack -h` semantics, the 48.2/63.3 MB t12 figures, Blender
5.2-vs-5.3 install state beyond file existence, and whether today's shipped
packed GLB was produced with canonical flags are **unverified claims carried
from the runbook/packrep lane**, flagged where they occur. Line numbers are
HEAD `93fc92e` facts and will themselves rot — that is the S1/M5 point, not
a defect of this table. If Proof 3(a) shows chunk *does* exit nonzero on
some path this static read missed, the table's chunk row flips to ✓ and the
runbook's §4 wording still needs the "not last line" fix.
