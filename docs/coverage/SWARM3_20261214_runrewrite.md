# SWARM3 — REBUILD_RUNBOOK symbol-citation rewrite spec (runrewrite lane, spec only)

Scope: per-citation replacement design for `docs/coverage/REBUILD_RUNBOOK.md`
at game HEAD `726782d` (verified `git rev-parse --short HEAD`, junction only).
**No runbook edit, no test file, no build, no Blender in this lane.** The
applier executes this spec in T1–T3 (§Slice order); until then the runbook
text is unchanged and still wrong where §Table says STALE.
Prior lanes (read, unchanged): `SWARM3_20261214_runbook.md` (drift audit),
`SWARM3_20261214_runbookfix.md` (§0 backup set + per-step exit-code bars,
§Header row, R0–R4) and `SWARM3_20261214_runtrip.md` (tripwire grammar,
allowlist, example test, T1 outline). This lane supplies the one thing both
left as "applier converts": the citation-by-citation replacement table,
every replacement symbol re-grepped at `726782d` this pass, plus the
runbookfix backup/exit-bar text folded in as T2 requirements.

## Verdict

**READY TO EXECUTE as T1–T3 in ONE commit (test + rewrite together).**
The runbook has 24 cited lines; 9 clusters are materially stale today
(header claim "checked against the cited source line", runbook line 5–6, is
therefore false at HEAD), 6 more are approximate/current-but-banned, and
every replacement symbol below was verified present in its named file at
`726782d` — symbols alive, lines dead, same headline as runtrip. Two
corrections to runtrip's migration mapping fall out of this pass's greps
and are load-bearing for T3 green:

1. **Cite the definition file, never the caller/importer.** Runtrip's AST
   collector (`FunctionDef`/`ClassDef`/assignment-target/string-constant)
   does not collect `ImportFrom` aliases, so `save_compressed_world` /
   `export_world_glbs` cited "in `scripts/build_in_blender.py`" would be
   unresolved (they are only imported there, defined in
   `src/rogersville_world/blender_scene.py`). All blender_scene symbols
   below cite the definition file.
2. **Fragments of a docstring do not resolve.** No string constant equals
   "Blender 5.2" as a standalone value in
   `tools/build_player_variants.py` (it occurs only inside the module
   docstring), so that citation is *dropped*, not converted — the claim
   moves to the §0 `--version` MUST assert (runbookfix Contradiction-2 row).
   Same treatment for prune's positional-argv half (C17).

## Glossary (6)

- **Bare line citation** — `file.ext:NN[-MM]` or an anaphoric `(:NN)` /
  `` `:NN` `` with no filename. Banned everywhere in the fixed runbook,
  including PowerShell comments inside fenced blocks.
- **Symbol citation** — the only replacement form: `` `SYMBOL` in
  `relative/path.ext` `` (leaf name only, repo-relative path). Resolvable
  by grep/AST after line drift; per runtrip grammar (.py: def/class/
  assignment/string-constant; .js: identifier; .yml/.md: literal substring).
- **Stale cluster** — one citation (or a repeated pair, e.g. the
  `export_world_glbs` lines) whose anchor has materially moved at HEAD.
  9 today; current-but-banned lines still migrate (correctness is not the
  criterion, rot-resistance is).
- **Anaphoric citation** — bare `:NN` relying on the preceding filename;
  the rewrite repeats file + symbol every time (C6, C10, C15, C21–C23).
- **Exit-code bar** — per-step MUST block from runbookfix: literal log
  substring(s) + `$LASTEXITCODE` expectation + numeric threshold. "Looks
  fine" is banned; bars below are T2 text requirements, not new test asserts.
- **Rollback generation** — one timestamped, complete backup set under
  `_rollback_backup\<stamp>\` (runbookfix §0 replacement). §9 restores the
  same set; `town.json` only together with `data/world/`.

## Citation replacement table (24 cited lines + 2 normalizations)

"Runbook" = line(s) in today's `REBUILD_RUNBOOK.md`. "Verified @726782d" =
this pass's grep evidence (audit line numbers live here only — they rot by
design and must never be copied into the fixed runbook). Status: **STALE** =
in the 9 stale clusters; **CUR** = correct today, still banned; **≈** =
approximate, must migrate; **DROP** = no resolvable symbol, cite removed.

| # | Runbook | Current cite → replacement (verbatim form for T2) | Status | Verified symbol @726782d |
|---|---|---|---|---|
| C1 | 16 | `AGENTS.md:56` → `` `Plain GLB only` in `AGENTS.md` `` | CUR | literal heading bullet, AGENTS.md |
| C2 | 18 | `web/game.js:2073` → `` `setMeshoptDecoder` in `web/game.js` `` | **STALE** | `loader.setMeshoptDecoder(...)` call, web/game.js |
| C3 | 23 | `tools/build_player_variants.py:4` → **DROP cite**; text becomes the §0 assert "`--version` MUST show Blender 5.2.x, stop otherwise" (runbookfix Contradiction-2) | CUR, unresolvable | 5.2 path occurs only inside module docstring — no standalone string constant; a fragment cite would fail runtrip's AST check |
| C4 | 26 | `docs/coverage/WEB_PERF.md:180` → `` `-kn -km` in `docs/coverage/WEB_PERF.md` `` | CUR | literal `(8de926f, gltfpack -kn -km)` in WEB_PERF.md |
| C5 | 38 | `tools/bake_blender_ground.py:31,263` → `` `GLB_PATH` in `tools/bake_blender_ground.py` `` + `` `main` in `tools/bake_blender_ground.py` `` (positional argv lives in `main`) | CUR | `GLB_PATH = ROOT / "rogersville_skate_world.glb"` assignment; `def main` reads `sys.argv[1]/[2]` else `GLB_PATH`/`OUT_DIR` |
| C6 | 39–40 | `Terrain_Rogersville_5Mi` node + anaphoric `(:33)` → `` `NODE_NAME` in `tools/bake_blender_ground.py` `` (value `Terrain_Rogersville_5Mi` may stay as prose gloss) | CUR/≈ | `NODE_NAME = "Terrain_Rogersville_5Mi"` assignment |
| C7 | 44 | `AGENTS.md:58` → `` `One live Blender at a time` in `AGENTS.md` `` | CUR | literal bullet, AGENTS.md |
| C8 | 47 | `blender_scene.py:1793-1800` → `` `save_compressed_world` in `src/rogersville_world/blender_scene.py` `` | **STALE** | `def save_compressed_world(project_root)` in blender_scene.py (definition file — see Verdict 1) |
| C9 | 62 | `scripts/build_world_data.py:250` → `` `--osm` in `scripts/build_world_data.py` `` (+ `` `--census` ``, `` `--out` `` same file if named) | **STALE** | argparse: `--osm` (default = dated snapshot `osm_rogersville_2026-12-12.osm` — T2 names the dated default explicitly per runbookfix §1), `--census`, `--out` string constants |
| C10 | 67 | anaphoric `` `:56-112` `` + `` `(:95)` `` → `` `run_all` in `scripts/build_in_blender.py` `` … `save_compressed_world` per C8 (definition file) | ≈ | `def run_all()` in build_in_blender.py; save call is `out = save_compressed_world(ROOT)` inside it — cite the def, not the call site/`out` |
| C11 | 69 | `blender_scene.py:17758-17762` → `` `export_world_glbs` in `src/rogersville_world/blender_scene.py` `` | **STALE** | `def export_world_glbs(project_root)` in blender_scene.py |
| C12 | 70 | `build_in_blender.py:8` → `` `ROOT` in `scripts/build_in_blender.py` `` | CUR | `ROOT = Path(r"C:\Users\Bubs\.gemini\...\rogersville-skate-world")` assignment |
| C13 | 78 | `build_in_blender.py:115-116` → `` `run_all` in `scripts/build_in_blender.py` ``; the dict shape is stated as bar text (see §Exit-code bars), not a citation | **STALE** | `print(run_all())` under `__main__` in build_in_blender.py; return dict carries `"glbs": glbs` key |
| C14 | 80 | `blender_scene.py:17762` → `` `visual_bytes` in `src/rogersville_world/blender_scene.py` `` (+ `` `collision_bytes` `` same file in the bar text) | **STALE** (same cluster as C11) | `"visual_bytes"` dict key in `export_world_glbs`; `"collision_bytes"` set only when collision collection non-empty — bar must say so |
| C15 | 88 | `tools/bake_blender_ground.py:263-264` + anaphoric `(:316-321)` → `` `main` in `tools/bake_blender_ground.py` `` + `` `ground.bin` in `tools/bake_blender_ground.py` `` + `` `ground.json` in `tools/bake_blender_ground.py` `` | CUR/≈ | argv handling in `main`; `bin_path = out_dir / "ground.bin"`, `json_path = out_dir / "ground.json"`, meta `{"file": "ground.bin"}` — all string constants in `main` |
| C16 | 100 | `tools/chunk_glb.py:267-270` → `` `--span` in `tools/chunk_glb.py` `` + `` `SPAN_THRESHOLD` in `tools/chunk_glb.py` `` | CUR | `--span` constant (default `SPAN_THRESHOLD`); `SPAN_THRESHOLD = 800.0` assignment |
| C17 | 103 | `tools/prune_glb.py:3` + anaphoric `(:11)` → assert half: `` `unexpected skins/animations` in `tools/prune_glb.py` ``; positional half: **DROP cite**, keep prose "positional src dst; no `--help` exists" | CUR/≈ | assert message is an exact string constant in prune_glb.py; `src, dst = sys.argv[1], sys.argv[2]` targets exist but are meaningless cites — dropped per blind-spot acceptance (runtrip Risk 1) |
| C18 | 106 | `tools/merge_chunks.py:236-240` → `` `--cell` in `tools/merge_chunks.py` `` (+ `` `--reuse-max` `` same file; `--reuse-max 4` default documented in text) | **STALE** | `--cell` constant (default 750.0), `--reuse-max` constant (default 4); packed/quantized refusal is `SystemExit` in `main` |
| C19 | 118 | `tools/extract_blender_buildings.py:254-256` → `` `--glb` in `tools/extract_blender_buildings.py` `` + `` `EXCLUDE_RE` in `tools/extract_blender_buildings.py` `` | **STALE** | `--glb` constant (default plain GLB — T2 MUST always pass merged explicitly, §Exit-code bars); `EXCLUDE_RE = re.compile(...)` assignment; `--town/--out/--buildings/--roads` constants also present if named |
| C20 | 142 | `blender_scene.py:1805-1814,2226-2243` → `` `PULL_TO_SIDEWALK_IDS` in `src/rogersville_world/blender_scene.py` `` + `` `_sidewalk_pull` in `src/rogersville_world/blender_scene.py` `` + `` `_footprint_box_params` in `src/rogersville_world/blender_scene.py` ``; verify-side values: `` `PULL_TARGET_M` in `tools/verify_rebuild.py` `` + `` `CO91_WAY` in `tools/verify_rebuild.py` `` + `` `check_frontage` in `tools/verify_rebuild.py` `` | **STALE** | all five names grepped: defs/assignments in blender_scene.py; `CO91_WAY = "7783603"`, `PULL_TARGET_M = 6.55`, replica `_footprint_box_params`/`_sidewalk_pull`, `def check_frontage` in verify_rebuild.py (values 6.55 m / way 7783603 stay as prose, cited via these) |
| C21 | 150 | `.github/workflows/pages.yml` `` `:4-5` `` + `` `:28` `` → `` `feat/rogersville-skate-world` in `.github/workflows/pages.yml` `` (triggers) + `` `Export browser town data` in `.github/workflows/pages.yml` `` | CUR | literal branch name in `on.push.branches`; step name `Export browser town data` |
| C22 | 155 | `` `:31-43` `` (staging enumeration) → `` `Stage the web build (page, town data, three.js, signs, base data and car models)` in `.github/workflows/pages.yml` ``; enumeration rewritten from that step's `cp` block (includes `storyboard.html` + three `docs/coverage/` files the current runbook omits) | ≈ | step name literal; staging `cp` block under that step |
| C23 | 156 | `` `:44-63` `` (`enabled=true` gate) → `` `Check that GitHub Pages deploys from Actions` in `.github/workflows/pages.yml` `` (optionally + `` `enabled=true` `` same file) | ≈ | step name literal; `enabled=true` written to `$GITHUB_OUTPUT` inside that step |
| C24 | 192 | `blender_scene.py:729` → `` `_add_drive_ribbon` in `src/rogersville_world/blender_scene.py` `` | **STALE** | `def _add_drive_ribbon(...)` in blender_scene.py |

Normalizations (not bare-line cites today, still converted in T2):
**N1** runbook line 34 area — bare `_add_oriented_building_open`, blender_scene
→ `` `_add_oriented_building_open` in `src/rogersville_world/blender_scene.py` ``
(def grepped present). **N2** line 31 bare `PERF_MERGE_PROTO.md` mention +
unsourced 48.2/63.3 MB figures → strike the figures until sourced with
commit+command (runbookfix Contradiction-3); if the `-cc` trial claim stays,
cite `` `-cc` in `docs/coverage/PERF_MERGE_PROTO.md` `` (literal present) and
mark it "historical trial — not pipeline". Bare filename mentions with no
claim attached (e.g. command lines) are outside tripwire scope by design.

### Header claim (runbook lines 3–6) — corrected text

Strike "checked against the cited source line on 2026-12-14" entirely.
Replacement (runbookfix §Header row, `<...>` filled at land time only):

> Checked at commit `<HEAD>` on `<date>` by
> `tests/test_runbook_citations.py` (tripwire). Pipeline: Blender build →
> ground bake → chunk → prune → merge → [6b manifest] → extract → pack →
> verify → deploy → phone-load.

No "checked" wording may land before T3 is green on the same commit; the
canonical flag block `-c -vpf -vtf -kn -km` is defined once (Contradiction
3) and referenced, not recopied, in §6 (text requirement; the occurs-once
*test assert* stays a follow-on, §Slice order note).

## T2 text requirements integrated from runbookfix (not optional polish)

These are part of the same T2 doc pass — a citation-clean runbook that
keeps eyeball gates still fails this spec.

### Backup set (§0 replacement — normative, runbookfix §Backup set)

Generation dir `_rollback_backup\<yyyyMMdd-HHmmss>\` (never overwrite a
prior generation; `_rollback_backup/` added to `.gitignore` — verified
absent today). Every copy followed by `Test-Path` + `Get-FileHash` verify;
any missing copy = STOP before §1. Preflight asserts (each nonzero = STOP):
`python --version` + `python -c "import numpy"` (four tools import numpy;
`pyproject.toml` declares no deps — say so), Blender `--version` matches
5.2, gltfpack version + exe sha256 recorded (pin pending packrep S1 —
record, don't assert), `git status --porcelain` recorded, zero running
`blender` processes, free disk ≥ 3× intermediates.

| Backed-up path | Overwritten by | §9 restore |
|---|---|---|
| `assets\imported\rogersville_blender.glb` | §6 pack | always |
| `rogersville_skate_world.glb`, `rogersville_collision.glb` | §2 export | always (fixes today's unrestored plain GLB) |
| `rogersville_skate_world.blend` (+ existing `*.bak-*` untouched) | §2 `save_compressed_world` | if §2 ran |
| `web\ground.json`, `web\ground.bin` | §3 bake | always |
| `web\blender_buildings.json` | §5 extract | always |
| `town.json` | §1b local export; CI regen | only with `data/world/` (below) |
| `data\world\` (full dir if §1 will run) | §1 refresh | if §1 ran |
| `web\build_manifest.json` | §6b once M1 lands | with trio, atomically |
| rebuild log (HEAD sha, gltfpack version+sha256, python/numpy) | provenance | record only |

§9 MUST: restore the full generation set (incl. plain GLB; `.blend` if §2
ran; `data/world/` + `businesses.json` if §1 ran), explicit
`git add <each restored path>` (never `-A`), town.json caveat (CI
regenerates it from `data/world/`), re-run §7 verify on explicit paths
all-PASS before push.

### Exit-code bars per step (runbookfix per-section table, condensed)

- **§1 refresh:** exit 0 meaningless alone — MUST confirm `town.json` mtime
  > §1 start and `build_report.json` written; business-issue warnings =
  STOP-and-review. **Insert §1b:** `python scripts/export_web_town.py`
  MUST run after any §1 refresh (CI does it in `Export browser town data`;
  locally it is currently missing).
- **§2 Blender build:** Blender exits 0 on Python exceptions — `$LASTEXITCODE`
  ignored. Gate: log MUST contain nested `'glbs': {'visual_bytes': <n>0,
  'collision_bytes': <m>0}` (bare substring insufficient; `collision_bytes`
  absent ⇒ investigate, C14) AND no `Traceback` AND spot stage counts ≠ 0.
  Command uses absolute `$R\scripts\build_in_blender.py` (`` `ROOT` ``, C12).
- **§3 bake:** exit 0 always; gate = `coverage:` line ≥ `<bar>%` AND
  `max_abs_err=` ≤ `<bar> m` AND zero `Traceback`; plain GLB only (C6).
  `<bar>` placeholders MUST be filled from `docs/REBUILD4_QA_CHECKLIST.md`
  at fix time — if checklist and tool disagree, STOP (tool prints, never
  gates). Do not copy the checklist's own stale "each log ends
  `preserved=True`" phrasing (see §4).
- **§4 chunk:** `$LASTEXITCODE==0` necessary, not sufficient. MUST contain
  literal `preserved=True` (it is *not* the last line — unchunkable list
  follows). `preserved=False` = STOP, discard output, despite exit 0.
  **Prune:** no preserved line exists — gate is kept-counts line + output
  exists + nonzero size. **Merge:** MUST contain `preserved=True` (False
  impossible — `SystemExit` refusals precede the print; absence = failure);
  exclusion counts recorded.
- **§5 extract:** MUST always pass `--glb rogersville_skate_world_merged.glb`
  explicitly (default plain GLB is a different `EXCLUDE_RE` path; merged
  `merged_c{cell}_m{mat}` names evade it). Never bare, never packed (no
  guard). Accept only if matched ratio ≥ `<bar>` AND rect count in `<band>`
  (checklist band 2,390–2,488 at its HEAD — re-measure at fix time) AND zero
  `Traceback`. Document `--town/--buildings/--roads` defaults.
- **§6 pack:** `$LASTEXITCODE==0` AND output exists AND nonzero size AND
  gltfpack version+sha256 recorded (pin pending). Expected
  `extensionsUsed` ⊇ {`EXT_meshopt_compression`} (+ `KHR_mesh_quantization`
  as shipped). **§6b placeholder inserted now:** "STOP — packs are unbound;
  record sha256+bytes of packed GLB / rects / ground pair manually" until
  trio M1 (`tools/build_manifest.py`) lands — never describe 6b as existing.
- **§7 verify:** explicit paths for every flag (`--packed/--plain/--chunked/
  --merged/--collision-glb/--collision/--ground/--buildings/--roads/
  --businesses/--dressing/--signs-dir`, constants grepped in
  `tools/verify_rebuild.py` `main`); stale intermediates deleted before §4
  so WARN-pass is meaningful; acceptable-WARN list defined (default: none
  for shipped files); baseline line restamped "at `<commit>` on shipped
  tree: `<n> PASS / 0 FAIL / 0 WARN`, exit 0 — re-measure, never copy
  forward" (today's 7/5/2 baseline is stale). pytest line kept.
- **§8 deploy:** all probes `curl.exe --fail` (nonzero on 404 = STOP);
  live rect count == local count; sha256 local==live for packed GLB (MD5
  only if sha256 unavailable); state "CI does not run verify — §7 is the
  only gate". **Insert §8b phone-load:** open deployed URL on phone,
  reach spawn, screenshot — desktop curl never substitutes.

## Top risks

1. **Unresolvable-fragment trap (new in this pass).** Converting C3/C17 (or
   citing C8/C11 symbols in the importer file) produces citations the
   runtrip AST parser cannot resolve — T3 red through no fault of the
   rewrite. Mitigated by the DROP/definition-file rulings above; the T1 red
   capture (§Slice order) is where any remaining slip surfaces, via
   `test_valid_symbol_citations_pass` going unexpectedly red.
2. **Split landing.** Test-only commit = red suite by design; rewrite-only
   = unguarded rot window. One commit (T3) is the mitigation.
3. **Existence ≠ correctness.** AST string constants (`--span`, `ground.bin`)
   resolve if the string survives anywhere; JS identifier search passes in
   comments. Green proves "symbol still present", not "still does what the
   runbook claims" (runtrip Risk 2, accepted for v1).
4. **Parser blind spot.** Bare filename/symbol mentions outside canonical
   form evade the tripwire (command lines must pass). Editorial discipline
   in T2, not code — this table is that discipline, applied once.
5. **Unfilled bars.** §3/§5 numeric placeholders copied blindly from
   `REBUILD4_QA_CHECKLIST.md` (which itself says "each log ends
   `preserved=True`" — false for chunk and merge) would re-encode a lie in
   cleaner type. T2 fills bars from the checklist *and* the tool prints
   named in §Exit-code bars; disagreement = STOP, escalate, don't average.
6. **Scope creep.** Flag-once assert, §7-baseline stamp assert, backup-set
   ⊇ assert (runbookfix R1 items 3–5) are real but separate test logic;
   folding them into the citation tripwire delays the rot fix. They remain
   a follow-on spec/commit after T3 (runtrip T4), explicitly not in T1–T3.

## Slice order (T1–T3, one land)

1. **T1 — Branch-only red capture.** Add `tests/test_runbook_citations.py`
   exactly per runtrip §Tripwire spec (helpers + 4 tests, allowlist empty
   or header-note-only). Run standalone on the branch: seeded/valid tests
   green, both real-runbook tests red with the full failure list. That list
   must cover C1–C24 (9 stale clusters + current bare lines + anaphorics);
   save it as the T2 checklist. Do not merge in this state.
2. **T2 — Runbook rewrite (doc-only, same branch).** Apply §Table (incl.
   DROPs and N1–N2), the corrected header, Contradictions 1–5 symbol cites
   with the canonical flag block defined once, §0 backup set + preflight,
   §1b/§6b/§8b insertions, and every exit-code bar above. No tool code, no
   command changes beyond those bars name. Final manual sweep:
   `rg ':\d' docs/coverage/REBUILD_RUNBOOK.md` reviewed line by line
   (URLs/paths/times are the only legitimate hits).
3. **T3 — Land T1+T2 together.** Proof bar below green; full
   `python -m pytest tests -q` once at land time. Follow-on (separate
   spec/commit, not blocking): runtrip T4 asserts (flag-once, baseline
   stamp, backup ⊇) and runbookfix M1–M4 tool slices.

## Proof bar (specified, NOT run in this lane)

1. **Tripwire green on rewritten text.** `python -m pytest
   tests/test_runbook_citations.py -q` PASS — both real-runbook tests
   (`test_runbook_has_no_bare_line_citations`,
   `test_runbook_symbol_citations_resolve`) against the T2 runbook, plus
   the in-file seeded/valid tests proving the helpers can fail and pass
   (in-memory only; real runbook never seeded). Red-then-green: before T2
   both real-runbook tests fail covering C1–C24; after T2, zero failures.
2. **Independent grep cross-check.**
   `rg '\.(py|js|md|yml|yaml):\d|\(\s*:\d|`:\d' docs/coverage/REBUILD_RUNBOOK.md`
   returns only allowlisted/pinned hits (expected: zero).
3. **Symbol spot-audit.** Every §Table replacement greps in its named file
   at the land commit (reviewer re-greps the 28 symbols; definition-file
   rule for C8/C10/C11/C14; C3/C17-positional confirmed absent-as-cites).
4. **Full suite once.** `python -m pytest tests -q` green (AGENTS.md gate;
   no Blender needed). No claim beyond that: green proves citations
   resolve and bars are *stated* — it does not prove the pipeline runs.
   That remains the boss-slot rebuild + runbookfix proof items 1–7.

## Limits

Static spec lane at `726782d` (read-only greps; runbook untouched). Audit
line numbers in §Table are HEAD-time evidence for the applier's T1 check
and will rot here by design — unlike the runbook, this spec is outside
tripwire scope. Symbol verification this pass: all 28 replacement symbols
grepped present in their named files (defs/assignments/string constants/
literals as tabled); two cites ruled unresolvable-as-written (C3,
C17-positional) with DROP replacements. Numeric bar placeholders (§3, §5)
are intentionally unfilled here — filling them needs the fix-time
checklist + a measured rebuild, per runbookfix Limits. Tool slices
M1–M4 and the CLI pinning of gltfpack are unchanged by this spec.
