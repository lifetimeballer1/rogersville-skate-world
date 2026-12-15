# SWARM3 — `tests/test_runbook_citations.py` implementation spec (runbookfix tripwire lane, spec only)

Scope: design for the tripwire test proposed in
`SWARM3_20261214_runbookfix.md` §Tripwire (Slice R1), at stated game HEAD
`726782d`, rogersville-world junction only. **No test file created, no runbook
edit, no test run, no Blender in this lane.** Diff snippets below are NOT
applied; this file is the implementable spec an applier executes.
Prior lanes: `SWARM3_20261214_runbook.md` (accuracy audit),
`SWARM3_20261214_runbookfix.md` (fix spec incl. R1 outline, lines 109–125).

## Verdict

**READY TO IMPLEMENT — as one combined slice (test + runbook citation rewrite
in the same commit). FAIL to land the test alone against today's runbook.**
The test is designed to go red on the current runbook (that is its job), so a
test-only commit would leave `python -m pytest tests -q` red by design.
Symbol citations are the right mechanism and are cheap here: every symbol
this pass spot-checked still exists in its file, while 9 line-number clusters
have already rotted (audit below). Implementation is stdlib-only
(`ast`/`re`/`pathlib`), text-parse only (never imports target code), fits the
existing `tests/` conventions exactly, and needs no config change
(`pyproject.toml` already sets `testpaths = ["tests"]`).

## Glossary (6)

- **Bare line citation** — any `file.ext:NN` / `file.ext:NN-MM` reference, e.g.
  `web/game.js:2073`. Banned in the fixed runbook everywhere, incl. comments
  inside fenced PowerShell blocks.
- **Anaphoric citation** — a bare line with no filename, relying on context:
  `(:33)`, `` `:56-112` ``, `(:31-43)`. Also banned; the rewrite must repeat
  file + symbol.
- **Symbol citation** — the one canonical replacement form:
  `` `SYMBOL` in `relative/path.ext` `` (leaf symbol name only, never
  `module.symbol`). Resolvable by grep/AST after any line drift.
- **Allowlist entry** — one exact bare-citation string, frozen in the test
  file with a reason comment, for verbatim historical quotes only.
- **Seeded stale citation** — a deliberately wrong synthetic citation fed to
  the test's own parser helpers, proving the tripwire can fail. Never seeded
  into the real runbook.
- **Tripwire** — `tests/test_runbook_citations.py` (proposed): fails the suite
  if a bare line citation appears in `REBUILD_RUNBOOK.md` or a cited symbol
  no longer exists in its named file.

## Current runbook citation audit

Method this pass (read-only grep, no runs): extracted every `:<digit>`
citation from `docs/coverage/REBUILD_RUNBOOK.md` (24 runbook lines match),
then re-grepped each cited anchor in its target file at `726782d`. Line
numbers in the "real anchor" column are audit evidence for the applier —
they belong in this spec, never in the fixed runbook. This spec file is
outside tripwire scope (see Risks); the test scans the runbook only.

Headline finding: **symbols alive, lines dead.** All six sampled symbols
still exist (`setMeshoptDecoder`, `run_all`, `export_world_glbs`,
`save_compressed_world`, `_add_drive_ribbon`, `_add_oriented_building_open`),
while 9 citation clusters point at wrong lines today. The header claim
(`REBUILD_RUNBOOK.md:5-6`, "checked against the cited source line on
2026-12-14") is therefore false at HEAD. Counting note: the prior lane
counted 12 stale tokens (`SWARM3_20261214_runbookfix.md:15`); this pass
counts 9 material clusters below plus 6 approximate ones — token-vs-cluster
counting, same verdict.

Verified stale (real anchor differs materially):

| Runbook cite (as written) | Real anchor @ `726782d` | Symbol that survives |
|---|---|---|
| `web/game.js:2073` | `setMeshoptDecoder` at `web/game.js:2346` | `setMeshoptDecoder` |
| `blender_scene.py:1793-1800` (`save_compressed_world`) | `def save_compressed_world` at `blender_scene.py:18982` | `save_compressed_world` |
| `scripts/build_world_data.py:250` (argparse) | argparse at `:830-831` (`--osm` default dated snapshot) | `--osm` |
| `blender_scene.py:17758-17762`, `:17762` (`export_world_glbs`) | `def export_world_glbs` at `:18947` | `export_world_glbs` |
| `build_in_blender.py:115-116` (`run_all()` dict print) | `print(run_all())` at `:118`; `def run_all` at `:57` | `run_all` |
| `tools/merge_chunks.py:236-240` (args) | argparse at `:247-257` (`--cell` `:250`, `--reuse-max` `:254`) | `--cell`, `--reuse-max` |
| `tools/extract_blender_buildings.py:254-256` (args) | argparse at `:458-462` | `--glb`, `EXCLUDE_RE` (`:51`) |
| `blender_scene.py:1805-1814,2226-2243` (frontage) | `_footprint_box_params` `:2097`, `PULL_TO_SIDEWALK_IDS` `:2131`, `_sidewalk_pull` `:2134` | those three names |
| `blender_scene.py:729` (`_add_drive_ribbon`) | `def _add_drive_ribbon` at `:785` | `_add_drive_ribbon` |

Verified current today (still banned by the new rule — correctness is not
the criterion, rot-resistance is): `AGENTS.md:56` (Plain GLB only),
`AGENTS.md:58` (one live Blender), `tools/build_player_variants.py:4`
(Blender 5.2 docstring), `docs/coverage/WEB_PERF.md:180` (`-kn -km` trial),
`tools/bake_blender_ground.py:31,263` + anaphoric `(:33)` (`GLB_PATH`,
argv, `NODE_NAME`), `tools/bake_blender_ground.py:263-264`,
`tools/chunk_glb.py:267-270` (`--span`, `SPAN_THRESHOLD=800.0` at `:31`),
`tools/prune_glb.py:3`, `.github/workflows/pages.yml:4-5` (triggers),
`:28` (export step).

Approximate / borderline (must migrate; "close" is how `2073` happened):
anaphoric `` `run_all`, `:56-112` `` and `(:95)` in `scripts/build_in_blender.py`
(def at `:57`); `tools/bake_blender_ground.py:316-321` (writes);
`tools/prune_glb.py:11` (assert); `pages.yml:31-43` (staging step actually
`:29-45`, and the runbook's enumeration omits `storyboard.html` etc.);
`pages.yml:44-63` (Pages gate step actually named `Check that GitHub Pages
deploys from Actions`, `:48-68`).

Already in target form (normalize only): `_add_oriented_building_open`,
blender_scene (runbook line 34 area — no line number, symbol exists at
`blender_scene.py:2815`); `` `Terrain_Rogersville_5Mi` `` node name (line 39).

## Tripwire spec

### Conventions (from `tests/` listing + `test_data_files.py` style)

`tests/` holds 11 `test_*.py` files (`test_data_files`, `test_geo`,
`test_geodesy`, `test_placement_templates`, `test_player_transport`,
`test_road_mesh`, `test_skate_kit`, `test_terrain_math`, `test_trim_atlas`,
`test_vehicles`, `test_world_data`) and no `conftest.py`. House style:
module-level `ROOT = Path(__file__).resolve().parents[1]`, plain
`def test_*()` functions with bare `assert`, no classes/shared fixtures.
The new test follows exactly: stdlib only, no import of `src/` code (parse,
don't import — so it runs under the AGENTS.md "`pytest tests -q` # no
Blender needed" gate), auto-discovered by existing `testpaths`, no config
edit.

### What it checks (v1 scope, deliberately small)

1. **No bare line citations** in `docs/coverage/REBUILD_RUNBOOK.md` —
   explicit (`file.ext:NN[-MM]`, incl. comma ranges and forms outside
   backticks like `blender_scene.py:1793-1800`) and anaphoric (`(:NN`,
   `` `:NN` ``). Whole file scanned, fenced code blocks included (runbook
   comments like `# args: tools/chunk_glb.py:267-270` are citations too).
2. **Every symbol citation resolves** — canonical form only:
   `` `SYMBOL` in `relative/path.ext` ``. One grammar, no alternates
   (`(file, symbol)` form from the prior outline is rejected to keep the
   parser to one regex). Per extension:
   - `.py`: `ast.parse`; symbol must be a `FunctionDef`/`AsyncFunctionDef`/
     `ClassDef` name, an assignment target name, or a string constant
     (covers `--span`, `--osm`, step/help strings). Function arguments are
     deliberately NOT collected (too generic to mean anything).
   - `.js`: word-boundary identifier search (`setMeshoptDecoder`).
   - `.yml`/`.yaml`/`.md`: literal substring (step names like
     `` `Export browser town data` in `.github/workflows/pages.yml` ``,
     heading fragments like `` `Plain GLB only` in `AGENTS.md` ``).
   Missing file ⇒ unresolved. `SyntaxError` in a `.py` target ⇒ unresolved
   (fail closed, named in the message).
3. **Synthetic seeded tests** — same `_failures(text)` helper fed in-memory
   strings; proves failure without ever touching the real runbook.

Explicit non-goals for v1 (follow-on slices, not this test): canonical flag
string occurs-once check, §7 baseline commit-stamp check, backup-set
⊇ check (runbookfix items 3–5). One parser, one job.

False-positive guards built into the regexes: a citation needs a file
extension before the colon (so URLs like the Pages base URL, Windows paths
`C:\...\blender.exe`, times, and versions never match); symbol form needs
a path ending in a known extension inside backticks (so command lines like
`` `python tools/chunk_glb.py --span` `` are not citations — see Risk 1).

### Allowlist format (historical refs)

Exact-match only, in the test file, each entry with a reason comment:

```python
# Exact citation text only; add a reason per entry. Never substrings/globs.
ALLOWLISTED = frozenset({
    # "web/game.js:2073",  # verbatim rot example quoted in header note;
                            # delete when that note is rewritten
})
```

Rules: (a) match is the normalized matched text (backticks/spaces
stripped) — no substring, prefix, or regex entries, so a new stale line
can never ride an old entry; (b) allowlisted lines are *not* revalidated
(their line numbers are frozen history — that is the accepted cost, and
the reason comment must say why the quote must stay verbatim);
(c) preferred historical form is still a symbol citation plus a commit in
prose — `` `setMeshoptDecoder` in `web/game.js` (at 8de926f) `` — the
allowlist is only for when the old `file:line` string itself is the
subject of the sentence; (d) commit-pinned citations
(`web/game.js@8de926f:2073`, `@[0-9a-f]{7,40}:`) are exempt from the bare
check (frozen by sha; file-existence in HEAD tree still required by the
symbol check if cited in symbol form) — pinned cite must be the only
citation on its line, because the skip is line-level (documented limit).

### Failure messages

All failures collected and reported in one assert, sorted by runbook line
(the test's own messages may use `file:line` — they describe the runbook,
they are not citations in it):

```
REBUILD_RUNBOOK.md:18: bare line citation 'web/game.js:2073' - rewrite as `symbol` in `file`
REBUILD_RUNBOOK.md:47: bare line citation 'blender_scene.py:1793-1800' - rewrite as `symbol` in `file`
REBUILD_RUNBOOK.md:69: unresolved symbol 'export_world_glbs' in 'src/rogersville_world/blender_scene.py'
```

### Example test code (NOT applied — applier pastes, then rewrites runbook)

```python
import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUNBOOK = ROOT / "docs" / "coverage" / "REBUILD_RUNBOOK.md"

BARE_LINE_RE = re.compile(
    r"[\w./-]+\.(?:py|js|md|yml|yaml)(?::\d+(?:-\d+)?)+"
    r"|\(\s*:\d+(?:-\d+)?"
    r"|`:\d+(?:-\d+)?`"
)
SYMBOL_RE = re.compile(
    r"`(?P<sym>[^`]+)`\s+in\s+`(?P<path>[\w./-]+\.(?:py|js|md|yml|yaml))`"
)
PINNED_RE = re.compile(r"@[0-9a-f]{7,40}:\d")
# Exact citation text only; add a reason per entry. Never substrings/globs.
ALLOWLISTED = frozenset({
    # "web/game.js:2073",  # verbatim rot example; delete when note rewritten
})


def _py_symbols(path: Path) -> set[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    names: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            names.add(node.name)
        elif isinstance(node, ast.Assign):
            for target in node.targets:
                names.update(n.id for n in ast.walk(target) if isinstance(n, ast.Name))
        elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
            names.add(node.target.id)
        elif isinstance(node, ast.Constant) and isinstance(node.value, str):
            names.add(node.value)
    return names


def _resolves(rel: str, sym: str) -> bool:
    path = ROOT / rel
    if not path.is_file():
        return False
    text = path.read_text(encoding="utf-8", errors="replace")
    if rel.endswith(".py"):
        try:
            return sym in _py_symbols(path)
        except SyntaxError:
            return False
    if sym.isidentifier():
        return re.search(rf"\b{re.escape(sym)}\b", text) is not None
    return sym in text


def _failures(text: str) -> list[str]:
    failures: list[str] = []
    for lineno, line in enumerate(text.splitlines(), 1):
        for match in BARE_LINE_RE.finditer(line):
            cite = match.group(0).strip("` ")
            if cite in ALLOWLISTED or PINNED_RE.search(line):
                continue
            failures.append(
                f"REBUILD_RUNBOOK.md:{lineno}: bare line citation {cite!r}"
                " - rewrite as `symbol` in `file`"
            )
        for m in SYMBOL_RE.finditer(line):
            if not _resolves(m.group("path"), m.group("sym")):
                failures.append(
                    f"REBUILD_RUNBOOK.md:{lineno}: unresolved symbol"
                    f" {m.group('sym')!r} in {m.group('path')!r}"
                )
    return failures


def test_runbook_has_no_bare_line_citations():
    failures = [f for f in _failures(RUNBOOK.read_text(encoding="utf-8")) if "bare" in f]
    assert not failures, "\n".join(failures)


def test_runbook_symbol_citations_resolve():
    failures = [f for f in _failures(RUNBOOK.read_text(encoding="utf-8")) if "unresolved" in f]
    assert not failures, "\n".join(failures)


def test_seeded_stale_citations_fail():
    seeded = (
        "`web/game.js:2073` was the old meshopt cite\n"
        "`definitely_missing_symbol_xyz` in `web/game.js`\n"
        "`run_all` in `scripts/nope_missing.py`\n"
    )
    failures = _failures(seeded)
    assert any("bare" in f and "2073" in f for f in failures)
    assert any("definitely_missing_symbol_xyz" in f for f in failures)
    assert any("nope_missing.py" in f for f in failures)


def test_valid_symbol_citations_pass():
    good = (
        "`setMeshoptDecoder` in `web/game.js`\n"
        "`run_all` in `scripts/build_in_blender.py`\n"
        "`--span` in `tools/chunk_glb.py`\n"
    )
    assert _failures(good) == []
```

Shortcut note for the applier: `_resolves` re-reads/re-parses the target
per citation (~30 citations over ~18 files — trivial). Add an
`lru_cache` on `_py_symbols` only if a future runbook grows past ~200
citations.

Migration mapping for the rewrite (one line each, from the audit table):
`` `setMeshoptDecoder` in `web/game.js` ``;
`` `save_compressed_world` in `src/rogersville_world/blender_scene.py` ``;
`` `--osm` in `scripts/build_world_data.py` ``;
`` `export_world_glbs` in `src/rogersville_world/blender_scene.py` ``;
`` `run_all` in `scripts/build_in_blender.py` ``;
`` `--cell` in `tools/merge_chunks.py` ``;
`` `--glb` in `tools/extract_blender_buildings.py` `` (+ `EXCLUDE_RE` same file);
`` `PULL_TO_SIDEWALK_IDS` in `src/rogersville_world/blender_scene.py` ``
(+ `_sidewalk_pull`, `_footprint_box_params`);
`` `_add_drive_ribbon` in `src/rogersville_world/blender_scene.py` ``;
`` `NODE_NAME` in `tools/bake_blender_ground.py` ``;
`` `SPAN_THRESHOLD` in `tools/chunk_glb.py` ``;
`` `Plain GLB only` in `AGENTS.md` ``;
`` `Export browser town data` in `.github/workflows/pages.yml` ``.
Paths in symbol citations are repo-relative from ROOT (note
`src/rogersville_world/blender_scene.py`, not bare `blender_scene.py` —
the bare form is ambiguous and remains a bare-citation smell even without
a line number; the applier normalizes all of them).

## Top risks

1. **Parser blind spot (highest, accepted).** Only the canonical
   `` `symbol` in `file` `` form is checked. A claim cited as a bare
   filename in prose, or a symbol named with no file at all, evades the
   tripwire (command lines like `python tools/chunk_glb.py` must pass, so
   file-only mentions cannot be banned). Mitigation is editorial during
   the R0/R2 rewrite, not code. The tripwire guarantees *cited* symbols
   live; it cannot guarantee every claim is cited.
2. **Existence ≠ correctness.** AST string constants make `--span`
   resolve if the string survives anywhere (dead code, help text); JS
   word search passes if the identifier survives in a comment. v1 checks
   "symbol still present", not "symbol still does what the runbook
   claims". Semantic staleness (renamed behavior, same name) passes.
3. **Allowlist creep.** Each entry freezes an unverifiable line number.
   Exact-match-only + reason comment + review keeps it small; any entry
   without a verbatim-quote reason should be deleted, not added.
4. **Split landing.** Test-only commit = permanently red suite (by
   design, but blocks everyone); rewrite-only commit = rot window with
   no guard. Same commit is the mitigation (see Slice order).
5. **Doc-comment drift in code blocks.** PowerShell comments inside
   fenced blocks (`# args: tools/merge_chunks.py:236-240`) are scanned
   like prose — easy to miss in the rewrite, and they are exactly what
   an operator copies. Applier greps the runbook for `:\d` as the final
   manual cross-check (Proof bar).
6. **Scope creep temptation.** Flag-once, baseline-stamp, and backup-set
   checks (runbookfix R1 items 3–5) are real but separate; folding them
   into v1 makes the rewrite bigger than the tripwire. Deferred
   explicitly, not forgotten (see Limits).

## Slice order

1. **T1 — Branch-only red capture.** Add `tests/test_runbook_citations.py`
   exactly as specced (helpers + 4 tests). Run it standalone on the
   branch: expect `test_seeded_stale_citations_fail` and
   `test_valid_symbol_citations_pass` green, both real-runbook tests red
   with the full failure list. Save that list — it is the rewrite
   checklist. Do not merge in this state.
2. **T2 — Runbook citation rewrite (doc-only, same branch).** Convert
   every citation per the migration mapping above: explicit and
   anaphoric lines → symbol form; fenced-block comments included; header
   "checked" claim reworded to credit the tripwire (wording per
   runbookfix §Header row — no "checked on <date>" claim until T3 is
   green). No command, flag, or procedure changes in this slice.
3. **T3 — Land T1+T2 together.** `pytest tests/test_runbook_citations.py -q`
   green; full `python -m pytest tests -q` green once at land time.
4. **T4 (follow-on, separate spec/commit) — runbookfix R1 remainder:**
   canonical-flag-once assert, §7 baseline commit+date assert, §0
   backup-set ⊇ assert, if still wanted after R0–R4 doc pass lands.

## Proof bar (specified, NOT run in this lane)

1. **Seeded stale citation fails (in-file synthetic tests).**
   `test_seeded_stale_citations_fail` must pass as a test (i.e. the
   helpers must flag all three seeded faults: bare `web/game.js:2073`,
   missing symbol `definitely_missing_symbol_xyz` in `web/game.js`,
   missing file `scripts/nope_missing.py`), and
   `test_valid_symbol_citations_pass` must pass against the known-good
   trio (`setMeshoptDecoder`/`web/game.js`, `run_all`/`build_in_blender.py`,
   `--span`/`chunk_glb.py`). Seeding is in-memory via `_failures(text)` —
   the real runbook is never mutated, not even temporarily. (An optional
   scratch-copy drill — copy runbook to `%TEMP%`, seed it, point a
   throwaway `_failures` call at the copy — adds nothing over the
   in-memory tests; skip it.)
2. **Red-then-green on the real runbook.** Before T2: both real-runbook
   tests fail and the failure list covers every audit-table row
   (9 stale clusters + currently-correct bare lines + anaphorics).
   After T2: `python -m pytest tests/test_runbook_citations.py -q` green.
3. **Independent grep cross-check.** `rg '\.(py|js|md|yml|yaml):\d|\(\s*:\d|`:\d' docs/coverage/REBUILD_RUNBOOK.md`
   returns only allowlisted/pinned hits (expected: zero).
4. **Full suite once.** `python -m pytest tests -q` green (applicable
   gate per AGENTS.md; no Blender needed).
5. **No-claim boundary.** Green proves citations resolve; it does not
   prove runbook commands still run. That remains the boss-slot rebuild
   + runbookfix proof bar, explicitly out of this lane.

## Limits

Static spec lane at `726782d` (read-only greps; no git command, test run,
or file edit beyond this document). Real-anchor line numbers above are
audit-time facts at HEAD and will themselves rot — by design they live
here, not in the runbook. Symbol existence was spot-checked for the
anchors named; the applier's T1 red capture is the exhaustive check.
The example code is written to the existing `tests/` style but has not
been executed in this lane; T1's standalone run is its first execution
and the right place to catch regex/AST slips (expected slips would show
as unexpected failures in `test_valid_symbol_citations_pass`, which is
why that test exists). Runbookfix items R0/R2–R4 (exit-code bars, backup
set, missing steps) and M1–M4 tool slices are owned by
`SWARM3_20261214_runbookfix.md` and unchanged by this spec.
