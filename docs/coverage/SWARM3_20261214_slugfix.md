# SWARM3 2026-12-14 — Station Slug Passthrough: Implementation Spec

> CLOUD/LIGHT, read-only: no exporter run, no code edits — diff snippets below are
> **spec, not applied**. Source: junction HEAD `93fc92e` (verified `git rev-parse`).
> Consumes: exportsync M5/M6 (`SWARM3_20261214_exportsync.md:172-183`), album lane
> migration slices (`SWARM3_20261214_album.md:192-227,238-251`), archive risk 2
> (`SWARM3_20261214_archive.md:90-104`). This doc is the join between them: the
> exporter lane proves slug can *reach* the browser; the album lane proves the
> store can *keep* it. Neither alone is shippable.

## Verdict: CONDITIONAL GO — zero plumbing, all risk is sequencing + permanence

The passthrough itself already works: `scripts/export_web_town.py:182` dumps
`spots["stations"]` verbatim, so a station-level `slug` reaches
`web/photo_spots.js` with **no exporter change** (exportsync `:37-41`). Top-level
fields (`schema`, `built`, `note`, `drive_videos`, `data/photo_spots.json:2-4,18-23`)
are dropped by design boundary (`:182-183` reads only `stations`/`eye_height_m`) —
keep them dropped, make the boundary loud. The exporter work is therefore
**validation only**. The real hazards are order and irreversibility: (1) slugs
must be in the shipped JS *before* any v2 store code reads them, and (2) once a
slug ships it is permanent identity — a later rename orphans stamps to vintage
with no error anywhere. Both are controllable by slice order (below); neither
needs new infrastructure. Effort: **M** (one data commit, one exporter guard,
one `game.js` store rewrite, browser-seeded fixtures — no JS test harness exists
to reuse).

## Glossary (6)

| Term | Meaning here |
|---|---|
| Slug | Permanent kebab-case station identity inside each station dict (`data/photo_spots.json` → `PHOTO_SPOTS`); the v2 stamp key |
| Ordinal `n` | Today's stamp key (`web/game.js:1294,1315`), 1–10 display order; demoted to display-only after migration |
| Dual-read | Loader accepts numeric v1 `visited`, transition `slugs`, and v2 slug `visited`, and unions them |
| Dual-write | Transition-release writes *both* numeric `visited` (old builds survive) and `slugs` (new builds read) — dropped next release |
| Vintage | Stamps whose spot/slug no longer exists: preserved, displayed as retired, never deleted, never transferred |
| Transition release | The one release that dual-writes; the release after drops numeric writes but keeps dual-read forever |

## Current-state audit (@ `93fc92e`, file:line)

### Exporter (`scripts/export_web_town.py:176-186`)

- `:177` loads the whole source doc; `:182` writes `PHOTO_SPOTS =
  json.dumps(spots["stations"], indent=2)` verbatim; `:183` writes
  `EYE_HEIGHT_M = spots.get("eye_height_m", 1.65)`; banner `:180-181`.
- **No validation of any kind in this block**: station order/`n` are whatever the
  JSON says; duplicate `n` passes silently; missing `stations` raises `KeyError`
  (loud, but after `town.json` was already written at `:172` — a half-updated
  tree); missing `eye_height_m` silently defaults (`:183`).
- Any station-level key ships automatically; any top-level key is silently
  dropped (exportsync risk 5). `ensure_ascii` defaults True here (`:182`, cf.
  businesses `:203` False) — harmless for ASCII slugs.
- CI already covers this lane's triggers: `town-data.yml:16` (JSON), `:20`
  (exporter), regen `:48`, commit-back includes `web/photo_spots.js` (`:59,88`);
  `pages.yml:28` regenerates in-runner. A validation failure therefore fails
  both workflows *before* any slug-less JS can ship — fail-safe if validation
  lands in the same commit as the slugs (risk 5 below).

### Source data + generated module

- `data/photo_spots.json:2` `schema: 1`; `:6-17` ten stations
  `{n,name,x,y,lat,lon,yaw,face,shoot}` — **no slug anywhere** (grep `slug` in
  `data/`, `web/photo_spots.js`, `scripts/export_web_town.py`: zero hits).
- `web/photo_spots.js:1-2` "Generated… Do not edit by hand"; `:3` `PHOTO_SPOTS`
  array mirrors the JSON stations (exportsync verified semantic equality).
- Source test `tests/test_world_data.py:91-101` asserts: ≥10 stations, unique
  `n`, yaw/lat/lon ranges, non-empty `face`/`shoot`, eye height in [1.0, 2.0].
  It does **not** assert contiguity/order of `n`, any slug, or JS sync
  (exportsync `:60-64`).

### Stamp store + consumers (`web/game.js`)

| Site | Behaviour @93fc92e | Lines |
|---|---|---|
| Lifetime store | `rsw.photo.v1 = {visited:number[], tourRuns, cosmeticUnlocked}`; version only in key name | `:1285-1286` (key), `:1304` (write) |
| Load | Keeps only integers matching a *current* `n`; unknown ordinals silently dropped **and persisted away on next save**; reconstruction `:1296-1300` drops unknown fields | `:1288-1302` |
| Stamp write | `photoRunVisited` (per-run `Set` of `n`) + push `s.n` to lifetime, save immediately | `:1312-1321` |
| ★ latch | `cosmeticUnlocked` when `visited.length >= PHOTO_SPOTS.length` (derived — good); trusted forever after | `:1317-1319` |
| Compare banner | `photoLife.visited.includes(spot.n)` → `✓ stamped` | `:2821` |
| Landmark | Hard-coded `PHOTO_SPOTS.find(s => s.n === 8)` for the US-72 strip label — renumbering breaks it silently | `:2086` |
| Hint arrow | `photoRunVisited.has(s.n)` skip; label `Photo spot n · run/10` (literal `10`) | `:5512-5518` |
| Results fragment | `Photo Tour run/10` literal | `:77-78` |
| Challenge def | label/target hardcode `10` | `:1266` |
| Probe | `__rsw.photoTour()` returns `{run:[n…], life:{…}}` — QA scripts assert `run:[1]` shape (SWARM2 qasuite) | `:5361` |

Gate unchanged by this design: play-only, non-survival, non-compare, ≤25 m
(`:1310-1313`), one stamp/frame. No new stamp sources.

## Spec — per file

### 1. `data/photo_spots.json` (source of truth; hand edit lives here only)

- Add `"slug"` per station (place it after `n` so the generated diff reads
  cleanly), bump `"schema": 1 → 2` at `:2` (metadata only — top-level, never
  reaches JS, needs no consumer). Proposed list (album `:195-200`, **boss
  ratifies before this lands** — renaming later is risk 4):
  `turner-lindsey-south-end`, `turner-lindsey-1205-frontage`,
  `turner-lindsey-1295-coleman-drive`, `turner-lindsey-s1-west-yard`,
  `turner-lindsey-mid-south-bend`, `turner-lindsey-east-cluster`,
  `turner-lindsey-north-settlement`, `us72-strip-16060`,
  `us72-fuel-forecourt`, `downtown-wheeler-town-hall`.
- **Freeze `n` values from this commit until Phase B ships** (see §Regen safety).
- This commit alone is shippable: game still stamps by `n`, zero behaviour change.

```diff
-    {"n": 1, "name": "Turner Lindsey south end (Turner Lane)", ...
+    {"n": 1, "slug": "turner-lindsey-south-end", "name": "Turner Lindsey south end (Turner Lane)", ...
```

### 2. `scripts/export_web_town.py` (validation only — passthrough untouched)

Extract one pure helper next to the photo block and call it *before*
`PHOTO_JS.write_text` (`:179`); hoist the `spots` load + validation above
`OUT.write_text` (`:172`) so a bad source writes **nothing** (today a missing
`stations` key leaves a fresh `town.json` beside stale JS). Rules, fail-loud
with the offending station named:

- `stations` present, a non-empty list.
- Per station: `slug` required, matches `^[a-z0-9]+(-[a-z0-9]+)*$`, ≤64 chars.
- Slugs unique across stations; `n` unique (existing implicit invariant,
  now exporter-enforced).
- Unknown **top-level** keys: print a warning naming them (exporter stays
  warn-only; the hard fail lives in the pytest whitelist, §Tests). Known
  top-level set: `{schema, built, note, eye_height_m, stations, drive_videos}`.
- Station-level unknown keys: pass through silently — that is the feature.

```python
# spec snippet, NOT applied — scripts/export_web_town.py photo block
import re
SLUG_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
def _validate_stations(spots):
    stations = spots.get("stations") or []
    if not stations: raise SystemExit("photo_spots: stations missing/empty")
    seen_slug, seen_n = {}, {}
    for s in stations:
        slug = s.get("slug") or ""
        if not SLUG_RE.match(slug) or len(slug) > 64:
            raise SystemExit(f"photo_spots: bad slug {slug!r} at n={s.get('n')}")
        if slug in seen_slug: raise SystemExit(f"photo_spots: slug {slug} dup n={s.get('n')}/{seen_slug[slug]}")
        seen_slug[slug] = s.get("n")
        if s.get("n") in seen_n: raise SystemExit(f"photo_spots: dup n={s.get('n')}")
        seen_n[s.get("n")] = slug
    return stations
```

Do **not** validate yaw/lat/lon/face here — `tests/test_world_data.py:91-101`
owns those; duplicating them in the exporter is two places to drift.

### 3. `web/photo_spots.js` (generated — never hand-edited)

Shape v2 is just the array with `slug` fields plus the unchanged
`EYE_HEIGHT_M` export (`export_web_town.py:183`). No new exports, no lookup
tables in the generated file — derived maps belong in `game.js` (§4). Regen
diff for slice S1 must be exactly +10 `slug` lines; anything else means the
source edit carried unintended changes.

### 4. `web/game.js` (stamp store dual-read / dual-write)

**Derived lookups** (once, after import `:19`):

```js
// spec snippet, NOT applied
const spotBySlug = new Map(PHOTO_SPOTS.filter(s => s.slug).map(s => [s.slug, s]));
const spotByN = new Map(PHOTO_SPOTS.filter(s => s.slug).map(s => [s.n, s]));
const lifeHas = s => !!s.slug && photoLife.visited.includes(s.slug);
```

**Store shape** (key `rsw.photo.v1` unchanged — renaming strands players):

```json
{ "v": 2,
  "visited": [1, 3],                                   // v1 mirror — TRANSITION RELEASE ONLY
  "slugs":   ["turner-lindsey-south-end", "turner-lindsey-1295-coleman-drive"],
  "stamps":  {"turner-lindsey-south-end": "2026-12-14T…"},   // omitted, never invented, for migrated v1 stamps
  "vintage": [{"n": 99}, {"slug": "old-spot", "at": "…"}],
  "tourRuns": 2, "cosmeticUnlocked": false, "completedAt": "2026-12-14" }
```

Why not album's `visited:[slug…]` immediately: a pre-v2 build reads `visited`
expecting integers (`:1293-1294`), drops every slug string, and its next save
(`:1304`) **wipes the album to its filtered subset**. Keeping numeric `visited`
as the mirror for one release makes downgrade lossless for current spots
(old build stamps by `n` → mirror stays true → re-upgrade unions, §Loader).
Phase B (next release) flips `visited` to slugs and stops writing the mirror;
the loader keeps reading numeric forever for players who skip the transition
release. In-memory `photoLife.visited` becomes **slugs** from day one of the
transition release; only the persisted mirror stays numeric.

**Loader** (`loadPhotoTour` `:1288-1302`, rewritten): parse raw string; keep it
for the one-time backup (below); build effective set by **union**:

1. String entries in `o.visited`/`o.slugs` that exist in `spotBySlug` → visited.
2. Integer entries in `o.visited` whose `n` maps via `spotByN` → that slug.
3. Integers with no current spot → `vintage.push({n})`; strings with no current
   slug → `vintage.push({slug})` (stamps date carried over if present).
   **Nothing is dropped** — this fixes today's filter-then-save wipe (`:1294`).
4. Vintage entries whose slug/n exists again in current data → promote back to
   visited (a retired station returning reactivates its stamp).
5. `stamps`: keep entries for visited slugs and vintage slugs only.
6. Unknown top-level fields preserved: start from `{...o}` and overwrite only
   the known keys (today's reconstruction `:1296-1300` drops them — a
   downgrade→save round-trip must stop being lossy for fields it *does* read).
7. If input was legacy (no `v`, or numeric `visited`, or `slugs` present),
   persist the migrated v2 immediately (once — second load is a no-op,
   fixture F8). Before that first persist, copy the raw string verbatim to
   `rsw.photo.v1.bak-pre-v2` **once** (only if that key is absent; never
   overwritten, never auto-read — rollback is a human copy-paste).
8. Corrupt/unparseable → empty v2, no throw (today's `:1301` semantics kept);
   do not overwrite the corrupt raw until the first real stamp save.

**Saver** (`savePhotoTour` `:1303-1305`): transition release writes
`{...photoLife, visited: slugs→current n[] (sorted, current spots only),
slugs: [...visited]}`; Phase B writes `visited: [...slugs]` and no mirror.
Vintage/tourRuns/completedAt/unknown fields ride along via the spread —
the saver must never reconstruct-and-drop.

**Stamp path** (`photoTourStampCheck` `:1309-1336`): switch both sets to slug —
`photoRunVisited.has(s.slug)` (`:1312`), add `s.slug` (`:1314`), lifetime push
`s.slug` (`:1315`), record `photoLife.stamps[s.slug] = new Date().toISOString()`
on **lifetime-new** stamps only. ★ latch (`:1317`) unchanged logic; on first
latch also set `completedAt` (day granularity ISO slice). Toasts: keep `s.n`
display (`:1333`) for this slice — name-in-toast is album S3, not this spec.
One-line guard: a station without `slug` (stale JS slipping past CI) never
writes lifetime identity — `if (!s.slug) continue` after the run-set add
still credits the run challenge but persists nothing (safe degradation,
never an invented `n<N>` key).

**Consumers to flip in the same commit:** compare banner `:2821` →
`lifeHas(spot)`; hint `:5514` → `photoRunVisited.has(s.slug)`;
landmark `:2086` → `spotBySlug.get('us72-strip-16060')`; probe `:5361` returns
`run:[slug…]` (shape change — QA probe scripts asserting `run:[1]` must be
updated or they false-fail, risk 6). Totals: challenge `:1266` target/label and
toasts `:1331-1333`, hints `:5518`, results `:77-78` derive from
`PHOTO_SPOTS.length` instead of literal `10` (album S3 — cheap, do it here so
an 11th spot doesn't half-work).

## Migration fixtures (seed → load → save → reload; assert via `__rsw.photoTour()` :5361)

| # | Seeded `rsw.photo.v1` | Expected effective state after load+save |
|---|---|---|
| F1 | absent / `null` | empty v2; `visited:[]`, `slugs:[]`, `vintage:[]` |
| F2 | `{"visited":[1,3,10],"tourRuns":2,"cosmeticUnlocked":false}` | slugs `[…south-end, …1295…, …wheeler…]`; mirror `visited:[1,3,10]` (transition); `stamps:{}` (no invented dates); `tourRuns:2` kept |
| F3 | `{"visited":[1,99],"tourRuns":0,"cosmeticUnlocked":true}` | visited=`[south-end]`; `vintage:[{"n":99}]` **survives the save** (regression test for `:1294` wipe); ★ stays true though visited shrank |
| F4 | `{"visited":[1..10],"cosmeticUnlocked":false}` | all 10 slugs; ★ still false on load (latch fires only in stamp path `:1317`); next run-repeat stamp latches + sets `completedAt` |
| F5 | `{"v":2,"visited":[1,2],"slugs":["…east-cluster"],"…":…}` (downgrade stamped n=2, new build stamped slug) | union = n1+n2+east-cluster slugs; persisted mirror and `slugs` both re-derived consistently |
| F6 | `{"v":2,"visited":["retired-spot-x"],"stamps":{"retired-spot-x":"2026-01-01T00:00:00Z"}}` | `visited:[]`; `vintage:[{"slug":"retired-spot-x","at":"2026-01-01T00:00:00Z"}]` |
| F7 | `"not json{{"` | empty v2, no throw, no crash-toast; raw preserved until first stamp save |
| F8 | F2 seeded → load → save → reload ×2 | byte-stable from 2nd load onward (idempotent); `rsw.photo.v1.bak-pre-v2` holds the original F2 string verbatim, unchanged on later saves |
| F9 | F2 plus `"futureField":{"x":1}` | `futureField` survives load→save→reload (spread preservation) |
| F10 | `{"visited":["FAKE-UPPER","…south-end"]}` | uppercase junk → vintage slug entry (never normalised into a match); south-end stamped |

Renumber proof (the core promise): in a scratch build only, swap `n` 1↔2 in
both JSON and JS, regen, seed F2 — stamps must follow the **slugs**
(south-end + 1295 stamped), not positions 1/3/10. Never run this on the real
branch; it is a fixture, not a content edit.

## Tests

- **Python (extend `tests/test_world_data.py:91-101`)**: slug present on every
  station, kebab regex, unique; frozen slug set == ratified list (a rename must
  be a deliberate test edit — this is the only mechanical guard against risk 4);
  `n` == `1..len` in order (until Phase B, then drop the contiguity assert);
  unknown top-level key fails (whitelist, §2). Plus exportsync S1 sync test:
  parse `PHOTO_SPOTS`/`EYE_HEIGHT_M` out of `web/photo_spots.js`, assert
  semantic equality with the JSON (parse, never byte-compare — CRLF + number
  re-rendering, exportsync `:45-49,108-116`).
- **Exporter unit**: import `_validate_stations` and assert dup slug, dup `n`,
  missing slug, bad kebab (`Turner_Lindsey`, `-x`, `x--y`, `x-`) each raise
  naming the station. No subprocess, no town-export run needed.
- **JS**: no harness exists and none is invented here — F1–F10 run as seeded-
  `localStorage` browser fixtures asserting `__rsw.photoTour()` output (§Proof
  bar). A node harness would first have to stub the whole DOM surface
  `game.js` touches at import; out of scope for an M slice.
- **Regression**: `python -m pytest tests -q` green; stamp earn → toast →
  pause row → reload still stamped; compare-teleport still stamps nothing.

## Top risks

1. **Ship-order inversion (highest).** v2 loader landing before slugs are in
   the shipped JS maps every v1 stamp to nothing. Guard: slice order is
   mandatory (S1 data+regen ships first, alone), exporter validation makes a
   slug-less regen impossible, sync test catches a hand-committed stale JS.
   A stale *cached* JS beside new `game.js` on a player's device degrades
   safely per the `!s.slug` guard — no invented keys.
2. **Renumbering `n` before the mapping is captured.** The n→slug table is
   only truthful while `n` means what it means today. Any renumber/delete/
   insert before S1 silently re-points stamps, unrecoverably. Freeze `n`
   now; after Phase B renumbering is free (display only) — except the
   `:2086` landmark, which moves to slug in S3 regardless.
3. **Downgrade save is lossy for v2-only fields.** A pre-v2 build's loader
   drops unknown fields (`:1296-1300`): `stamps` dates, `completedAt`, and
   vintage entries die on a downgrade→save, though current stamps survive
   via the numeric mirror and union on re-upgrade (F5). Accepted and
   documented, not fixable client-side; the `.bak-pre-v2` copy is the
   human recovery path. Never promise losslessness across a downgrade.
4. **Slug rename/typo = permanent identity break.** Once shipped, a slug is
   forever; a "cleanup" rename orphans stamps to vintage silently. Guard:
   ratified list frozen in the Python test (rename = deliberate, reviewed
   test edit), kebab validation at export. Boss ratifies names *before* S1.
5. **Validation and slugs in different commits.** Exporter validation without
   slugs in JSON → every regen (both workflows) fails red until data lands;
   slugs without validation → the unguarded window risk 1 needs. S1+S2 land
   together (data, validation, tests, regenerated JS in one commit).
6. **Probe/QA shape break.** `__rsw.photoTour().run` changes `[1]` → slugs
   (`:5361`); existing QA scripts and SWARM2-style assertions false-fail
   until updated. Call it out in the S3 commit message; grep probes first.
7. **Half-written trees on validation failure.** Today `town.json` writes
   (`:172`) before the photo block can raise. §2 hoists validation above all
   writes; CI ordering (test before regen, exportsync S2) is the second belt.

## Slice order (each shippable alone; do not reorder S1→S3)

- **S1 — data only:** ratified slugs into `data/photo_spots.json`
  (`schema: 2`), regen `web/photo_spots.js`, verify diff = +10 slug lines.
  Game behaviour identical (still stamps by `n`). `n` frozen from here.
- **S2 — guards:** `_validate_stations` in `export_web_town.py` (hoisted
  above writes, warn-on-unknown-top-level), Python slug/freeze/sync tests,
  `.gitattributes` LF pin for `web/photo_spots.js` + `data/photo_spots.json`
  (exportsync S3). Red/green: delete one slug → export exits nonzero writing
  nothing; restore → green, diff only slug lines.
- **S3 — store migration (transition release):** `game.js` dual-read loader,
  backup-once, dual-write saver, slug stamp path + `stamps`/`completedAt`,
  consumer flips (`:2821`, `:5514`, `:2086`, `:5361`), derived totals
  (`:1266`, `:77-78`, `:1331-1333`, `:5518`). F1–F10 pass. Old builds remain
  safe against this writer; new builds are safe against old writers (F5).
- **M — Phase B (next release):** saver drops numeric mirror
  (`visited` becomes slugs); loader dual-read and vintage handling stay
  permanently. `n`-contiguity test assert dropped; renumbering now legal
  (display-only) — landmark already slug-keyed.
- **L — consumers:** album viewer/export envelope (album lane) reads slugs
  directly; this spec's `stamps` dates feed its per-stamp display. No store
  change needed downstream.

## Regen safety (applies to every slice)

- `web/photo_spots.js` is never hand-edited; every JS change is a regen whose
  diff is reviewed line-by-line (S1: only slug lines).
- Place `slug` second in each station object in the JSON so regenerated
  diffs stay minimal and stable (`json.dumps` preserves insertion order, `:182`).
- Validation runs before any output write (§2) — a bad source leaves the tree
  byte-identical, and both CI workflows fail before shipping anything.
- `town-data.yml` commit-back already includes `web/photo_spots.js`
  (`:59,88`) and triggers on the JSON (`:16`): no workflow edit needed for
  S1/S2. Adding `web/photo_spots.js` to trigger paths + pre-regen pytest is
  exportsync S2 — recommended with S2, not required by this spec.
- Two consecutive clean-tree regens produce identical `photo_spots.js`
  (sha256) — the determinism check that makes bot commit-back a no-op.

## Proof bar (specified, NOT run — CLOUD/LIGHT per brief)

1. **Passthrough:** S1 regen diff = exactly 10 added `slug` lines in
   `web/photo_spots.js`; semantic sync test green; `grep -c slug
   web/photo_spots.js` = 10.
2. **Validation red/green:** remove/duplicate/de-kebab one slug in a scratch
   copy → exporter exits nonzero naming the station and `git status` shows
   **no** modified outputs; restore → clean regen, sha256 stable ×2.
3. **Migration fixtures F1–F10** (§ above) via seeded `localStorage` +
   `__rsw.photoTour()` assertions, each load→save→reload ×2; F3 vintage
   survival and F8 idempotence/backup are the two assertions that must not
   be skipped. Renumber simulation (scratch build only) proves stamps
   follow slugs.
4. **Live path unchanged:** unaided ride-in stamps (toast + lifetime 1/N),
   reload retains, compare at a stamped spot reads `✓ stamped`
   (`:2821` via `lifeHas`), spot hint still names the nearest unstamped
   spot, pause row ★ count agrees. 390×844 touch pass on the boss lane;
   desktop probe does not substitute.
5. **Downgrade drill:** S3 build stamps a new spot → load same storage in a
   pre-S3 build → its stamp visible there (numeric mirror) → back in S3 →
   union intact (F5 live). `stamps`/vintage loss across the downgrade save
   is observed and recorded, per risk 3 — not asserted away.
6. **Full suite:** `python -m pytest tests -q` green including new
   slug/freeze/sync tests; no exporter/CI run was part of this audit.

*Skipped (per brief): no exporter run, no browser run, no code edits — every
claim is code-traced at `93fc92e`; re-grep cited symbols before implementing
(`game.js` lines drift fast, cf. `find s.n === 8`). Risk the user must
know: S1's slug list is proposed, not ratified — once it ships it is
permanent player identity, so ratification is a boss decision, not an
implementer detail.*
