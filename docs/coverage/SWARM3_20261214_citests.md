# SWARM3 — CI Test Workflow Design (2026-12-14)

Scope: read-only design at junction HEAD `93fc92e`, branch
`feat/rogersville-skate-world`. Companion audit: `SWARM3_20261214_ci.md`
(split-brain pages/town-data, dressing commit gap, purge defects) — this doc
does not repeat it; it designs the missing **test** lane and how its failures
may gate deploys. Basis peeked, per brief: offline lane
`SWARM3_20261214_offline.md` S1 (build-hash stamps, `:159-166`) and M2
(provenance manifest emitted into `_site/version.json`, `:194-197`).
Cloud/light brief honoured: no workflow run, no pytest, no code edited; the
only file written is this one. YAML below is a **sketch, not applied**.

## Verdict

Feasible as an hours-scale, YAML-plus-manifest change (slice S); the hard
parts are semantics, not syntax. **Recommended failure policy: test failures
block the Pages deploy; drift and lint failures block the PR merge but not
the deploy.** Concretely:

- `pytest`, web syntax check, and the trio hash gate run as a `verify` job
  that `pages.yml`'s build job `needs` — a red verify means the last good
  deploy stays live and nothing broken reaches the phone.
- Generated-file drift (`git diff --exit-code` after regen, incl.
  `dressing.json`) and `actionlint` run on `pull_request` as required checks
  once branch protection is set (boss-side setting, M slice). They do **not**
  gate Pages: a workflow-lint nit should not freeze the preview, and drift
  does not corrupt the deploy if Pages mirrors the generators in-runner
  (ci.md slice S2) — if that mirror is rejected, drift *must* join the
  deploy gate instead. The two choices are a pair; do not pick half.
- Roll out advisory first (`push` runs show red visibly but Pages gate lands
  in the same S slice only after proof-bar step 2 passes locally once):
  the 11 tests have never run on Ubuntu, so the first CI run will likely be
  red for environment reasons. Blocking Pages on an unproven lane trades
  "ships unchecked" for "ships never."

Prerequisite outside this lane's scope: the generator nonzero-exit fix for
override/business problems (overridefix lane; ci.md risk 4). Until a bad
override exits ≠0, no CI design can turn it red — the drift/tests jobs below
only inherit that exit code. Likewise `dressing.json` must enter both
`git add` lists in `town-data.yml` (ci.md S1) or the push-branch auto-fix
keeps missing the one file this design's drift check newly watches.

## Glossary (6)

- **Blocking gate** — a job in the `needs` chain of the deploy job; red ⇒
  nothing deploys, previous Pages artifact stays live.
- **Advisory/required check** — a PR check that can block merge (once
  required via branch protection) without ever touching Pages.
- **Drift** — committed generated file ≠ generator output from committed
  inputs, measured by regen + `git diff --exit-code`.
- **Trio** — the three hand-derived shipped artifacts that must agree:
  packed GLB `assets/imported/rogersville_blender.glb`, collision rects
  `web/blender_buildings.json`, ground pair `web/ground.json`+`web/ground.bin`.
- **Hash manifest** — a committed JSON of sha256(+size) per trio file;
  CI recomputes and compares. Binds files to the manifest, *not* to a
  correct derivation (see Risks).
- **ESM parse check** — `node --check` on a `.mjs` copy; parses import/export
  without executing or resolving bare specifiers like `'three'`.

## Current test inventory (tests/ listing only)

`tests/` contains `__pycache__/` and exactly **11 test files**. Per brief,
contents were not read in this lane — names only; coverage, count, duration
and dependencies per file are unknown here and are proof-bar items, not
claims:

| # | File | # | File |
|---|---|---|---|
| 1 | `test_data_files.py` | 7 | `test_skate_kit.py` |
| 2 | `test_geo.py` | 8 | `test_terrain_math.py` |
| 3 | `test_geodesy.py` | 9 | `test_trim_atlas.py` |
| 4 | `test_placement_templates.py` | 10 | `test_vehicles.py` |
| 5 | `test_player_transport.py` | 11 | `test_world_data.py` |
| 6 | `test_road_mesh.py` | | |

Config evidence (read separately): `pyproject.toml:4-8` declares
`requires-python >=3.11`, `pythonpath=["src"]`, `testpaths=["tests"]`, and
**no dependencies** — so the pytest job needs only `pip install pytest`
unless a first run surfaces undeclared imports (proof bar 2). None of the
11 files runs in any of the 3 existing workflows (`.github/workflows/` =
`pages.yml`, `town-data.yml`, `purge-history.yml`; zero `pull_request`
triggers, zero pytest/lint steps — ci.md §"Ships unchecked").

## Workflow spec (sketch — NOT applied)

One new file `.github/workflows/ci.yml`, five independent jobs (parallel =
fast feedback, granular gating later), Python 3.12 to match the existing
workflows, `timeout-minutes` everywhere (absent today, ci.md cross-cutting).
Action versions below mirror the repo's current mutable tags as a starting
point; pin to full SHAs before merge (ci.md M4) — actionlint's job is partly
to catch exactly that.

```yaml
name: CI tests
on:
  pull_request:
  push:
    branches: [feat/rogersville-skate-world, main]
permissions: { contents: read }
concurrency:
  group: ci-${{ github.ref }}
  cancel-in-progress: true
jobs:
  workflow-lint:                      # advisory on push, required on PR (M)
    runs-on: ubuntu-latest
    timeout-minutes: 5
    steps:
      - uses: actions/checkout@v4
      - uses: rhysd/action-setup-actionlint@v1   # PIN SHA before merge
      - run: actionlint -color=false
  pytest:
    runs-on: ubuntu-latest
    timeout-minutes: 15
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with: { python-version: "3.12" }
      - run: pip install pytest
      - run: python -m pytest tests -q
  web-syntax:                         # first-party only; vendored excluded
    runs-on: ubuntu-latest
    timeout-minutes: 5
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with: { node-version: "22" }
      - name: Parse-check web JS as ES modules (no exec, no resolution)
        run: |
          for f in web/game.js web/base.js web/businesses.js web/credits.js \
                   web/daynight.js web/entrance.js web/instancing.js \
                   web/objectives.js web/photo_spots.js web/scavenge.js \
                   web/survival_hud.js; do
            cp "$f" "$RUNNER_TEMP/check.mjs" && node --check "$RUNNER_TEMP/check.mjs"
          done
  drift:                              # PR-only in S: see Failure semantics
    if: github.event_name == 'pull_request'
    runs-on: ubuntu-latest
    timeout-minutes: 15
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with: { python-version: "3.12" }
      - run: |
          python scripts/build_world_data.py
          python scripts/export_web_town.py
          python scripts/generate_credits.py
          git diff --exit-code -- town.json web/photo_spots.js web/credits.js \
            web/businesses.js CREDITS.md data/world/roads.json \
            data/world/buildings.json data/world/water.json \
            data/world/town_limits.json data/world/dressing.json \
            data/world/build_report.json
  trio:                               # hash manifest vs committed trio (S)
    runs-on: ubuntu-latest
    timeout-minutes: 5
    steps:
      - uses: actions/checkout@v4
      - run: python3 - <<'PY'
          import hashlib, json, pathlib, sys
          m = json.loads(pathlib.Path("web/build_manifest.json").read_text())
          bad = [p for p, h in m["files"].items()
                 if hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest() != h]
          print("trio mismatch:", bad) if bad else print("trio hashes OK")
          sys.exit(1 if bad else 0)
        PY
```

Notes the sketch encodes:

- **node --check needs the `.mjs` copy.** Every first-party web file is an
  ES module (`web/game.js:16-27` bare `'three'` imports; `export` in
  `base.js`, `credits.js`, …). Plain `node --check web/game.js` parses as
  CommonJS (no `package.json` type field) and false-reds on `import`.
  Copying to `.mjs` parses as ESM; resolution is not attempted, so the
  `'three'` import map is irrelevant. Vendored `web/three.module.js` and
  `web/examples/**` are excluded — syntax-checking 54k vendored lines buys
  nothing and would red on upstream style. Generated `businesses.js` /
  `credits.js` / `photo_spots.js` stay in: parse-checking generator output
  is cheap drift-adjacent evidence. This form is proof-bar 1, not yet run.
- **Drift set** = town-data's committed set (`town-data.yml:59-62`) **plus
  `data/world/dressing.json`** — the one generated, tracked file its two
  `git add` lists omit (ci.md §1). `build_report.json` is included
  provisionally: if proof-bar 3 shows it embeds timestamps, exclude it
  explicitly with a comment rather than letting it false-red forever.
- **Trio manifest** (`web/build_manifest.json`, new, committed beside the
  files it binds; `cp -r web` ships it for free): `files` maps the five
  paths — packed GLB, rects, `ground.json`, `ground.bin` — to sha256.
  Name the packed GLB explicitly; `assets/imported/*.glb` also matches the
  ~6 car GLBs, which are fallback-tolerant and out of the trio (offline S1
  makes the same carve-out). The root source GLB/`.blend` are gitignored
  (`AGENTS.md` "Not in the repo"), so the manifest binds the shipped trio
  **to each other**, never to the absent source — provenance to source
  stays local-rebuild evidence until L1.
- **Pages gate (second sketch, 4 lines in `pages.yml`)**: add a `verify`
  job running the pytest + web-syntax + trio steps above, and
  `build.needs: verify`. Deliberate duplication of ~20 YAML lines vs. a
  reusable-workflow (`workflow_call`) refactor: the duplicate is the
  smaller S diff and keeps same-SHA semantics obvious; unification is M4.
  `workflow_run`-triggered Pages was rejected for S — its `head_sha`
  checkout footguns and default-branch workflow-version rule are exactly
  the surprises a first gate does not need.

### Failure semantics (the blocking question, answered per lane)

| Failure | PR merge | Pages deploy | Why |
|---|---|---|---|
| pytest red | block (required, M) | **block** (`needs`) | broken data/logic must not reach the phone; last good deploy stays |
| web syntax red | block | **block** | a syntax-broken `game.js` is a dead title screen, not a cosmetic bug |
| trio hash mismatch | block | **block** | mismatched GLB/rects/ground = invisible walls / wrong terrain; no in-runner regen fallback in S/M |
| drift (`git diff --exit-code` ≠ 0) | **block** (required, M) | advisory only* | on `push` it races town-data's bot commit (token pushes don't retrigger, ci.md §1), so gating Pages on the pre-bot SHA false-reds; on PR it is a true "you forgot to regen" |
| actionlint red | block for workflow-touching PRs | never | lint of CI config must not freeze the game preview |
| generator exits ≠0 (bad override) | block via drift/tests inheritance | block via verify inheritance | only once the overridefix exit-code prerequisite lands |

\* paired decision: advisory-on-Pages is safe **only if** Pages mirrors the
generators in-runner before staging (ci.md S2), shipping town-data's output
for that SHA regardless of committed drift. Reject the mirror ⇒ drift joins
the `needs` gate. Either way the PR gate stands.

Deliberately **no force-deploy escape hatch in S** (YAGNI): the recovery
story is fix-forward or revert, same as town-data's loud-fail after 3
attempts. If blocking ever strands a phone test the boss wants to run
anyway, that is an M conversation with evidence, not a pre-built bypass.

## Top risks

1. **Red on arrival.** 11 tests have only ever run (if at all) on the
   local Windows box. Ubuntu may surface path-separator, absolute-path,
   or undeclared-dependency failures unrelated to code quality — and the
   first red `verify` job then blocks Pages entirely. Mitigation is the
   rollout order in the proof bar: local-equivalent green first, gate
   second. Never land S4 (Pages gate) before proof 2.
2. **Hash manifest false assurance.** The S gate proves the trio matches
   a manifest a human could have re-hashed after forgetting to re-extract
   rects from a rebuilt GLB — green, still mismatched in content. Only
   re-derivation (M2: rerun `tools/extract_blender_buildings.py` +
   `tools/bake_blender_ground.py` in scratch and diff; ci.md M2 says both
   are pure file reads, no Blender) closes this. S buys tamper/swap
   detection and a tripwire, not provenance. Say so wherever the gate is
   described.
3. **Drift false-reds from nondeterminism.** If `build_report.json` (or
   float formatting anywhere in the set) is not byte-stable across runs,
   `git diff --exit-code` reds on a clean tree and trains everyone to
   ignore the lane. Proof 3 (regen ×2, hash-compare) must run *before*
   the drift job is made required; an unstable file gets excluded with a
   written reason or normalized in M, never silently dropped.
4. **Push-branch drift race.** On `push`, the human SHA's drift check runs
   before town-data's bot commit fixes it, and the bot commit cannot
   retrigger checks (token-push rule). Hence drift is PR-only in S;
   anyone tempted to "also run it on push for safety" reintroduces
   guaranteed reds on every source-touching push.
5. **node --check proves parse, not play.** Bare-specifier resolution,
   import-map correctness, and runtime errors are untouched; the
   `web/*_test.html` pages ship but nothing executes them. This lane is a
   cheap syntax tripwire. Headless-browser smoke is L3, and the phone
   Pages load remains the acceptance device regardless.
6. **Gate duplication drift.** `verify` steps copy-pasted between
   `ci.yml` and `pages.yml` will diverge (one gets a fix, the other
   doesn't) until M4 unifies them. Acceptable for S only because the
   unification slice is named now, not later.

## Slices

### S — hours: ci.yml + manifest + Pages gate (YAML + one JSON)

- **S1** Add `ci.yml` as sketched: actionlint, pytest, web-syntax jobs on
  `pull_request` + `push`; timeouts set; actions SHA-pinned at landing.
- **S2** Add PR-only drift job (set incl. `dressing.json`); land the
  ci.md S1 town-data fixes (dressing in both `git add` lists — cross-lane
  prerequisite, one line ×2) and the ci.md S2 pages generator-mirror (the
  paired decision above) in the same change, or promote drift into the
  Pages gate if the mirror is declined.
- **S3** Commit `web/build_manifest.json` (hashes computed by the same
  inline script the trio job runs — one definition, reused) + trio job.
- **S4** Add `verify` job + `build.needs: verify` to `pages.yml` —
  **only after proof-bar 2 is green**. Override nonzero-exit prerequisite
  tracked to the overridefix lane; until it lands, the "bad override"
  row of the semantics table is aspirational and the doc says so.

### M — a day: make the gates mean more

- **M1** Pages emits `_site/version.json` from the manifest + staged
  hashes (offline M2), reusing offline S1's stamp hash — one hash
  computation feeding cache-stamps, device comparison, and this gate.
- **M2** Trio re-derivation diff in CI scratch (extract + bake tools vs
  committed rects/ground; reject Draco/`EXT_meshopt_compression` in
  shipped GLBs per the plain-GLB invariant, ci.md M2). Upgrades the
  manifest wire-trip to a derivation gate; needs proof-3-style
  determinism evidence for both tools first.
- **M3** Boss sets branch protection: pytest/web-syntax/trio/drift
  required on PRs to the feat branch and `main`. (Settings change, not
  code — listed so it is not forgotten in the YAML.)
- **M4** Unify the duplicated verify steps (reusable workflow or single
  pipeline), SHA-pin remaining actions, add staging smoke (ci.md S4:
  JSON loads, GLB magic, `ground.json` dims vs `ground.bin` size).

### L — only if the proof bar keeps failing

- **L1** CI re-derives the packed GLB itself (offline L1): manifest
  becomes output, not a committed input; provenance becomes structural.
- **L2** Town-data switches from auto-commit to `--check` mode
  (ci.md M1/L1): one writer, drift gate needs no bot-commit race carve-out.
- **L3** Headless load smoke of staged `_site` (supporting evidence only;
  phone remains arbiter, per repo rules).

## Proof bar (local dry checks specified — none run in this lane)

Boss runs serially; this lane ran nothing by design.

0. **Lint the sketch before applying it:** install/run `actionlint` on the
   new `ci.yml` + edited `pages.yml` (and re-lint the existing three);
   `yaml.safe_load` parse as a floor. Pass = actionlint exit 0; every
   `uses:` a full SHA.
1. **node form experiment (2 min, settles the `.mjs` question):** on a
   clean checkout run `node --check web/game.js` (expected: fail on
   `import`) vs the `.mjs`-copy loop from the sketch over all 11
   first-party files (expected: pass). If `.mjs` also fails on this Node
   version, stop and pick the alternative the experiment proves — do not
   ship the unproven form.
2. **pytest equivalence + timing:** `python -m pytest tests -q` locally,
   once, timed. Record duration (sets the 15-min timeout honestly) and
   triage every failure as environment (path/deps/Blender import) vs
   real before S4. This is the gate-ordering evidence for Risk 1.
3. **Drift determinism:** scratch copy; run the 3 generators twice;
   sha256-compare run1 == run2 per generated file, then vs committed.
   Pass = stable set identified (incl. the `build_report.json` verdict)
   and clean-tree `git diff --exit-code -- <set>` exits 0; then flip one
   data value in scratch → diff exits ≠0 naming that file. Expected
   first-run exception: the reviewed first-CI `dressing.json` diff
   (ci.md proof 2) — landed deliberately, not waved through.
4. **Trio drills:** compute manifest in scratch → trio job exits 0;
   flip one byte in a *copy* of rects → exits ≠0 naming the path;
   (M2) stale one rect → re-derivation diff ≠0. Each failure must occur
   before any `upload-pages-artifact` step.
5. **Failure-semantics drill on a throwaway branch:** break `web/game.js`
   syntax → web-syntax red **and** Pages build never starts (last deploy
   unchanged); break an override value → generator exit (post-fix) red
   via drift; revert both. Also confirm empirically that town-data's bot
   commit produces no follow-up Pages/CI run (the assumption Risk 4 and
   the PR-only drift scope rest on).
6. **Supporting evidence only:** a green laptop pytest never substitutes
   for the phone loading the deployed Pages build — the repo's standing
   rule, unchanged by this lane.

## Limits of this design

Read-only lane: no workflow was created or run, no test executed, no
manifest computed. Test-file contents, generator determinism, tool
re-derivation stability, and the `.mjs` parse trick are all stated as
specified-but-unproven and pinned to proof-bar steps 1–4 above; if any
fails, the corresponding slice changes shape (timeout, exclusion, or
gate scope) rather than the claim being quietly weakened. The
override-exit and dressing-commit prerequisites belong to sibling lanes
(overridefix, ci.md S1) — this design inherits their exit codes and
commit lists, it does not fix them. Untracked SWARM3 reports are not in
CI checkouts, so nothing here depends on them at runtime.
