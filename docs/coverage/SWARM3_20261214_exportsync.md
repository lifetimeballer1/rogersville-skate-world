# SWARM3 exportsync — photo-spot exporter + CI sync integrity (2026-12-14, HEAD `93fc92e`)

> Read-only audit. No exporter/build run, no code edits. Current-sync claim verified by
> read-only parsing (JSON vs JS values) in a scratch-free shell probe; byte comparison
> done in memory. Lanes consumed: reaim §5 test 8 (`SWARM3_20261214_reaim.md:284`),
> pipeline R5 (`SWARM3_20261214_pipeline.md:165-174`), CI (`SWARM3_20261214_ci.md:58-60,68`),
> album slug migration (`SWARM3_20261214_album.md:42-44,68,194-202,238-240`).

## Verdict

**Green today, unguarded tomorrow — CONDITIONAL PASS (data), FAIL (sync system).**
`web/photo_spots.js` is semantically identical to `data/photo_spots.json` stations right
now (10 stations, `n` 1–10, `EYE_HEIGHT_M` 1.65; probe: `stations_equal True`).
But nothing fails when they drift: no sync test exists in `tests/`, no workflow runs
pytest, and a JS-only hand edit does not even trigger the regenerating workflow.
Drift is corrected only as a side effect on paths that happen to trigger regen —
and silently masked on Pages, which regenerates in its own runner (`pages.yml:28`).

## Glossary (≤6)

| Term | Meaning here |
|---|---|
| Source of truth | `data/photo_spots.json` — the only hand-edited file in this lane |
| Generated module | `web/photo_spots.js` — committed, shipped, never hand-edited (`photo_spots.js:1-2`) |
| Exporter | `scripts/export_web_town.py:176-186` — JSON → JS module |
| Sync | Semantic equality of `PHOTO_SPOTS`↔`stations` and `EYE_HEIGHT_M`↔`eye_height_m` (not bytes) |
| Ordinal identity | Integer `n` as the lifetime stamp key (`web/game.js:1294,1315`); no `slug` today |
| Self-heal | CI regen overwriting a drifted generated file and bot-committing the fix |

## Export-flow audit

### The exporter (`scripts/export_web_town.py:176-186`)

- Reads the whole source doc (`:177`), writes `PHOTO_SPOTS = json.dumps(spots["stations"], indent=2)`
  verbatim (`:182`) and `EYE_HEIGHT_M = spots.get("eye_height_m", 1.65)` (`:183`), behind a
  "Generated… Do not edit by hand" banner (`:180-181` → `web/photo_spots.js:1-2`).
- **Verbatim passthrough is the slug story:** any new key *inside a station dict* (e.g. the
  album lane's proposed `slug`, `SWARM3_20261214_album.md:194-202`) reaches the JS with zero
  exporter change. Any new *top-level* key is silently dropped: `schema`, `built`, `note`
  (`data/photo_spots.json:2-4`) and `drive_videos` (`:18-23`) never reach the web build —
  by design today, a trap tomorrow.
- No validation, sorting, dedupe or renumbering: station order and `n` values are whatever
  the JSON array says (`:182`). `spots["stations"]` missing raises `KeyError` (loud);
  `eye_height_m` missing silently defaults to 1.65 (`:183`); duplicate `n` passes silently.
- Deterministic formatting: `json.dumps(indent=2)`, insertion-order keys, default
  `ensure_ascii=True` (`:182`, cf. businesses `ensure_ascii=False` at `:203` — harmless for
  today's ASCII names, still valid JS if accents appear). Numbers re-render numerically:
  source `-87.296730` ships as `-87.29673` (`web/photo_spots.js:87`) — semantic equality
  holds, string equality does not. A sync test must parse, not diff text.
- Side outputs in the same run: root `town.json` (`:172`) and `web/businesses.js` (`:200-205`),
  with the same "generated, do not hand-edit" discipline and the same CI treatment below.

### The consumer (`web/game.js`)

- Imports `{PHOTO_SPOTS, EYE_HEIGHT_M}` (`:19`); Compare parks at array position
  (`compare.index % PHOTO_SPOTS.length`, `:2805`, seeded `:2749`) but stamps by `n`:
  lifetime load filters saved stamps to currently-existing `n` (`:1294`), stamp write pushes
  `s.n` (`:1315`), ★ latch derives from `PHOTO_SPOTS.length` (`:1317`). A hard-coded
  `s.n === 8` consumer exists at `:2086` — renumbering #8 breaks it silently.
- Existing test coverage guards only the *source*: uniqueness of `n`, yaw range, lat/lon
  box, eye range, non-empty `face`/`shoot` (`tests/test_world_data.py:91-101`). It never
  opens `web/photo_spots.js` (grep: only match for `photo_spots.js` in `tests/` is none;
  the single hit is the JSON read at `:92`). It does not assert `n` contiguity (1..10),
  ordering, or stability across edits.

### CI: two workflows, asymmetric coverage

| | `town-data.yml` | `pages.yml` |
|---|---|---|
| Trigger | Push to `feat/rogersville-skate-world`/`main`, 14-path allowlist (`:10-25`); includes `data/photo_spots.json` (`:16`), exporter (`:20`), `geo.py`/`world_data.py` (`:23-24`); `workflow_dispatch` (`:26`) | Same branches, **no path filter** (`:4-6`) |
| Regen steps | `build_world_data.py` (`:46`) → `export_web_town.py` (`:48`) → `generate_credits.py` (`:50`) | Export only (`:27-28`) — no world-data rebuild, no credits |
| Commit-back | `git add town.json web/photo_spots.js web/credits.js web/businesses.js CREDITS.md data/world/{roads,buildings,water,town_limits,build_report}.json` (`:59-62`, repeated `:88-91`), `diff --cached --quiet` no-change exit (`:63-66`), bot push with 3-attempt reset-and-regen race fix (`:71-98`, reset `:84`, regen `:85-87`) | None — regenerated files ship in the artifact only |
| Ship path | Bot commit lands the corrected generated files in-repo | `cp town.json _site/` + `cp -r web _site/web` (`:32-33`) — ships the runner-regenerated `photo_spots.js` |

Consequences, per lane:

1. **JSON edited, JS not regenerated (committed stale JS):** `town-data` triggers (`:16`),
   regenerates, bot-commits the corrected JS. Pages independently regenerates from the JSON,
   so the deployed site is correct even before the bot commit lands. Self-heals — at the cost
   of an extra bot commit and a window where the checked-out repo is internally inconsistent.
2. **JS hand-edited only:** `web/photo_spots.js` is **not in the `:12-25` allowlist**, so
   `town-data` never runs; no test runs anywhere (no workflow executes pytest — grep of
   `.github/` for `pytest|test_world_data` is empty). Pages regenerates and ships the
   *correct* JS, masking the drift completely: the committed file and every local/`file://`
   checkout keep the hand edit indefinitely, and the deployed artifact disagrees with the repo.
3. **Both edited inconsistently:** same as (1) — regen wins, silently. Nobody is told their
   JS edit was discarded.
4. **Bot-commit retrigger:** the bot push uses `GITHUB_TOKEN`, which does not fire new
   workflow runs (`SWARM3_20261214_ci.md:60`). For photo spots this is mostly harmless
   (Pages already regenerated from source), but it is why the split-brain in `town.json`/
   `credits.js` (CI lane `:68`) persists — pages ships export-from-committed-`data/world`,
   not export-from-regenerated-`data/world`.
5. **The `town.json` mirror:** root `town.json` is both committed and CI-regenerated
   (`town-data.yml:59`), and Pages regenerates it in-runner (`pages:28,32`) — so deployed
   `town.json` can differ from tracked `town.json` at the same SHA. Same class, same fix.

### The `dressing.json` precedent (why "just trust the add list" fails)

`data/world/dressing.json` is generated (`scripts/build_world_data.py:910-911`), tracked,
and consumed by the Blender lane — but absent from **both** `git add` lists
(`town-data.yml:59-62,88-91`), so the `diff --cached --quiet` drift detector (`:63`) is
blind to it (pipeline R5, `SWARM3_20261214_pipeline.md:170-172`; CI lane
`SWARM3_20261214_ci.md:58`). `photo_spots.js` *is* in both lists today — the risk is that
the list is hand-maintained in two places (plus a third implicit list: `pages.yml`'s `cp`
block, `:29-45`), with no inventory test asserting list ⊇ generator outputs. The next
generated file added to the exporter has a proven path to silently escape commit-back.

### Byte-level finding: CRLF

Semantic sync holds, byte sync does not *on this checkout*: in-memory regeneration differs
from the working-tree file at byte 70 onward solely by line endings — working tree is
CRLF (115 `\r\n`), git index is LF (`git ls-files --eol`: `i/lf w/crlf`), and there is **no
`.gitattributes`** anywhere in the repo. Cause: `Path.write_text` (`:179-185`) opens text
mode, so `\n` becomes `\r\n` on Windows and stays `\n` on the Linux CI runner. Git's
normalisation makes this invisible to `diff --cached` in CI, but any naive byte-compare
sync test is flaky by OS, and `git status` noise depends on local `core.autocrlf`.

## Top 5 drift risks

1. **JS-only hand edit is invisible (highest).** Not in `town-data` paths (`:12-25`), no
   pytest in CI, Pages regenerates and masks it. Committed `web/photo_spots.js` can diverge
   from `data/photo_spots.json` forever with every workflow green. This is exactly the case
   reaim's proposed `test_photo_spots_js_in_sync` (`SWARM3_20261214_reaim.md:284`) exists
   for — and it is spec-only today: implemented nowhere in `tests/`.
2. **Ordinal identity remaps saved stamps.** `n` is both display order and the persistent
   key (`game.js:1294,1315`). Renumbering, deleting, or inserting a middle station silently
   re-points or deletes players' lifetime stamps (load filters unknowns out, next save at
   `:1304` persists the loss), and breaks the hard-coded `s.n === 8` consumer (`:2086`).
   The exporter passes `n` through unchecked (`:182`); the source test asserts uniqueness
   only (`test_world_data.py:95`) — not contiguity, order stability, or never-reuse.
3. **Hand-maintained generated-file inventories.** Two `git add` lists in `town-data.yml`
   (`:59-62,88-91`) + the `pages.yml` `cp` block (`:29-45`) must each ⊇ every generator
   output and every real input. Already breached: `dressing.json` omitted from commit-back;
   `data/rogersville_elevation.json`, `data/world/businesses.json`,
   `web/blender_buildings.json`, `data/rogersville_osm.json` omitted from triggers
   (CI lane `:59`). Photo spots are covered *today by luck of enumerate-and-remember*.
4. **CRLF / no `.gitattributes`.** Export bytes are OS-dependent (verified above); a future
   byte-equality check in CI will spuriously fail (or spuriously pass) depending on runner
   checkout settings, and local regen produces whole-file-diff noise that trains people to
   ignore diffs — the precondition for risk 1 going unnoticed in review.
5. **Silent field-drop on schema evolution.** Adding a top-level field to
   `data/photo_spots.json` (e.g. a future `schema: 2` contract, per-station metadata block,
   or album-lane top-level slug table) ships nothing to the web build with no warning
   (`:182-183` reads only `stations`/`eye_height_m`); conversely a station-level field
   ships automatically. The boundary is implicit and undocumented in the exporter
   docstring (`:9-10` says only "as a JS module"). The album `slug` works *only* because
   it is station-level (`SWARM3_20261214_album.md:200-202`).

## Slices

### S — make drift loud (smallest complete fix)

1. **Implement `test_photo_spots_js_in_sync`** (reaim §5 test 8, `SWARM3_20261214_reaim.md:284`)
   in `tests/test_world_data.py` beside `:91-101`: parse `PHOTO_SPOTS`/`EYE_HEIGHT_M` out of
   `web/photo_spots.js` (regex-extract the JSON array, `json.loads` — no JS runtime needed),
   assert exact equality with `stations` + `eye_height_m`. Semantic, not byte, comparison
   (numbers re-render, CRLF ignored). Also assert `n` is exactly `1..len` in order — cheap
   now, and it makes renumbering a deliberate, visible test edit.
2. **Run it in CI, before regen.** Add `web/photo_spots.js` and `tests/test_world_data.py`
   to `town-data.yml` paths (`:12-25`), and a `python -m pytest tests/test_world_data.py -q`
   step *before* `build_world_data.py`/`export_web_town.py` (`:45-48`). Order is the policy:
   test-first turns silent self-heal into a red run demanding a committed regen; test-after-
   regen is vacuous (always green). Keep the bot commit-back as the repair path for the
   *JSON-edited* case, but a JS hand edit should fail, not be silently overwritten.
3. **Pin line endings:** `.gitattributes` with `web/photo_spots.js text eol=lf` and
   `data/photo_spots.json text eol=lf` (and ideally `town.json`, `web/*.js`). One file,
   kills risk 4 at the git layer regardless of exporter platform.
4. **Close the proven inventory gaps in the same edit:** add `data/world/dressing.json` to
   both `git add` lists (`:59-62,88-91`); add the four missing trigger inputs (CI lane `:59`).
   Both are one-line YAML changes next to the ones above.

### M — stable identity + exporter guards

5. **Slug groundwork (album S2, `SWARM3_20261214_album.md:238-240`):** add permanent
   station-level `slug` to `data/photo_spots.json`; exporter needs no change (`:182`
   passthrough). Extend the sync/source tests: slug present, unique, `[a-z0-9-]`, never
   reused after retirement. `n` demoted to display order in tests' naming, not yet in the
   lifetime store — that migration (photo v2, dual-write) is the album lane's M slice
   (`SWARM3_20261214_album.md:203-227`), and this lane's contribution is ensuring the
   *export* carries slug losslessly before any store migration ships.
6. **Exporter validation, fail-loud:** assert `stations` present, `n` unique, `eye_height_m`
   in [1.0, 2.0] (mirroring `test_world_data.py:100`), and warn-or-error on unknown
   top-level keys — converting risk 5's silent drop into a deliberate choice per field.
7. **Kill the Pages split-brain for this lane's neighbours:** `pages.yml` runs
   `build_world_data.py` + `generate_credits.py` before export (`:27-28` gains the two
   missing steps), so the artifact is built from the same regenerated inputs `town-data`
   commits. (Pipeline M5/M7, `SWARM3_20261214_pipeline.md:192-202`.)

### L — inventory-proof pipeline

8. **Generated-output inventory test:** a test (or CI step) that enumerates exporter +
   generator outputs (`town.json`, `web/{photo_spots,businesses,credits}.js`, `CREDITS.md`,
   `data/world/*.json` incl. `dressing.json`, `build_report.json`) and asserts each appears
   in **both** `town-data.yml` `git add` lists and the `pages.yml` staging block — the test
   that would have caught the `dressing.json` omission mechanically.
9. **`export_web_town.py --check` mode:** render all outputs in memory, compare semantically
   (photo spots) / byte-exact under pinned LF (town.json), exit nonzero on drift; both
   workflows call it pre-deploy/pre-commit. Plus the pipeline lane's hash manifest
   (`SWARM3_20261214_pipeline.md:204-209`) so a future schema bump is content-addressed
   rather than remembered.

## Proof bar (specified, NOT run in this audit — read-only by instruction)

1. **Sync test red/green:** hand-edit one `yaw` in `web/photo_spots.js` only → new
   `test_photo_spots_js_in_sync` fails with the station named; regen
   (`python scripts/export_web_town.py`) → passes; diff shows only that station's lines.
   Repeat with a JSON-only `yaw` edit → test fails pre-regen, passes post-regen.
2. **CI trigger simulation:** confirm a JS-only push now matches `town-data.yml` paths and
   the pre-regen pytest step runs (workflow file inspection + one manual dispatch on a
   scratch branch with a deliberately drifted JS, expecting a red run — never on the
   default branch without approval).
3. **CRLF:** after `.gitattributes`, `git ls-files --eol web/photo_spots.js` shows `w/lf` on
   both Windows and Linux checkouts; two clean-tree regens (one per OS) produce identical
   sha256 for `web/photo_spots.js`.
4. **Inventory:** grep both `git add` lists ⊇ S8's output inventory, `dressing.json`
   included; trigger paths ⊇ exporter inputs (`photo_spots.json`, elevation, businesses,
   snapshot, `blender_buildings.json`).
5. **Slug passthrough (when M5 lands):** add `slug` to one station in JSON → regen → slug
   present verbatim in JS, sync test green, no exporter diff; rename a slug → source test
   fails (uniqueness/stability guard) until the rename is an explicit, reviewed test change.
6. **Existing suites stay green:** `python -m pytest tests -q` (source-side checks at
   `test_world_data.py:91-101` unchanged in behaviour).

*Skipped (per brief): no exporter/CI execution, no browser run — sync verdict is from
read-only parsing at HEAD `93fc92e`; `web/game.js` line numbers are junction-accurate today
but drift-prone (`find s.n === 8` before acting). Risk the user must know: the fix in S2
deliberately converts silent self-heal into red CI for JS edits — anyone with a pending
hand-edited `photo_spots.js` will hit a failing run until they regen.*
