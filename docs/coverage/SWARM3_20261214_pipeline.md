# SWARM3 2026-12-14 — World data pipeline integrity

Read-only audit (no fetch/build/Blender run). Repo HEAD `93fc92e`. All line refs
verified by targeted reads on 2026-12-14.

## Verdict: FAIL for the stated invariant, sound skeleton underneath

`AGENTS.md:7-10` claims one generator feeds Blender + web, one loader reads them,
and hand fixes in `data/world/overrides.json` survive rebuilds. That holds only
on one lane: `build_world_data.py` → `data/world/*.json` → `export_web_town.py`
(web). It is false for Blender (reads the raw snapshot directly, never the loader
or overrides) and false around `fetch_map_data.py` (unconditionally overwrites
the Blender lane's snapshot from live Overpass; it does not even feed the
generator's primary input). `overrides.json` currently has `items: []`
(`overrides.json:5`; only `examples`), so the override path is unexercised in
production data — `build_report.json` says `overrides_applied: 0`.

## Glossary (6)

- **Provenance** — per-record `src` (allow-listed source ids) + `conf`
  (`measured|seen|estimated|unknown`, `world_data.py:27,53-74`).
- **Override** — one hand fix `{target, field, value, src, conf, photo?}`
  targeting `collection/record-id` (`overrides.json:6-32`, applied
  `world_data.py:89-110`).
- **Idempotence** — applying a stage twice gives the result of once (byte- or
  value-level); the override applier fails this for its own bookkeeping (§R3).
- **Snapshot** — ambiguous in this repo: the *frozen extract*
  (`data/raw/osm_rogersville_2026-12-12.osm`, generator input) vs the *live
  snapshot* (`data/rogersville_osm.json`, fetch output / Blender input).
- **Reproducibility** — same inputs → byte-identical outputs; requires *all*
  inputs to be enumerated, not just the primary one.
- **Drift** — committed generated file no longer equals what its generator
  would produce from committed inputs (CI's `git diff --cached` is the only
  drift detector, and it misses files — §R5).

## Pipeline map (actual, not intended)

```
data/raw/osm_rogersville_2026-12-12.osm ─┐  (frozen, tracked)
data/raw/census_place_0166216.geojson ───┤
data/world/town.json (corridor rule) ────┤  TownCorridor.load world_data.py:239-262
data/world/businesses.json (authored) ───┤
web/blender_buildings.json (GLB-derived)─┤
assets/textures/signs/*.png (glob) ──────┘
        │ scripts/build_world_data.py:829-941
        │  parse raw XML :60-95,831 · corridor clip :851-853,120-164
        │  + snapshot-only buildings :239-276 (see below)
        │  + GLB-rect buildings :343-441
        │  overrides applied :886-898 (4 collections only) → validate → write compact
        │  dressing built AFTER, from overridden roads/buildings :900-912 (no validate/override)
        ▼
data/world/{town_limits,roads,buildings,water,dressing,build_report}.json
        │ scripts/export_web_town.py:78-207
        │  world records preferred :85-114 (src/conf stripped, see §fields)
        │  else fallback: data/rogersville_osm.json :115-145
        ▼
town.json (root) + web/photo_spots.js + web/businesses.js
        ▲
        │ scripts/fetch_map_data.py:236-254
        │  live Overpass (3 mirrors :15-19,71-78) + Open-Meteo elevation :184-233
        │  :242 write_text(data/rogersville_osm.json)  ← UNCONDITIONAL OVERWRITE
        │  :250 write_text(data/rogersville_elevation.json) (2nd writer: fetch_dem_tiles.py:118)
        ▼
data/rogersville_osm.json ──┬─► blender_scene.py:683-686 _load_project_data
                            │     (ALL stage geometry; loader/overrides bypassed)
                            ├─► build_world_data.py:246-250 snapshot-building append
                            ├─► export_web_town.py:79,116-145 fallback + corridor roads :38-41
                            └─► audits (audit_road_terrain.py:104, audit_geodesy.py:31, …)
src/rogersville_world/world_data.py:133-163 load_world — strict (unmatched ⇒ raise
  :159-162) but its only caller is tests/test_world_data.py:123. No prod caller.
.github/workflows/pages.yml:27-28     export only; uses committed data/world as-is
.github/workflows/town-data.yml:45-62 build+export+credits, bot-commits generated set
                                      (dressing.json written :910 but NEVER git-added :59-62)
```

Blender partially touches generated data in exactly two places: road widths from
`data/world/roads.json` with silent `except: pass` fallback to snapshot+geo
(`blender_scene.py:961-981`) and `data/world/dressing.json` records (`:1013`).
Everything else — footprints, road centrelines, water, origin — comes from the
live snapshot via `latlon_to_meters` in the snapshot's own origin frame
(`blender_scene.py:684-685,691,994-995`; `AGENTS.md:67-71` frames rule).

### Where hand fixes get lost (each overwrite is unconditional `write_text`, no backup/diff)

| # | Writer | Victim | Notes |
|---|---|---|---|
| L1 | `fetch_map_data.py:242,250` | `data/rogersville_osm.json`, `..._elevation.json` | Any hand edit to the snapshot (the file Blender reads) is destroyed; overrides.json untouched but irrelevant to this lane. Fetch does **not** write the raw `.osm` the generator uses — running it does not refresh `build_world_data`'s primary input. |
| L2 | `build_world_data.py:897-898,910-911` | `data/world/{roads,buildings,water,town_limits,dressing}.json` | By design (`data/world/README.md:61`); safe only if fix lives in overrides. |
| L3 | `export_web_town.py:172,179-185,200-205` | `town.json`, `web/photo_spots.js`, `web/businesses.js` | Same discipline required; undocumented for `town.json` root file. |
| L4 | `town-data.yml:84` `git reset --hard FETCH_HEAD` + regenerate | bot's own generated commit | Intentional race fix; generated files win, human edits to them lose. |
| L5 | Shadow channel: hardcoded constants in `blender_scene.py` (hero coords, `DRIVE_CORRIDORS`) and `build_world_data.py:285-290` `GLB_AUTHORED` | — | Hand-authored geometry that never passes through overrides/validation, contradicting "only hand-edited file" in spirit. |

### Confidence/source survival

- **Live snapshot** (`fetch_map_data.py:101-166`): records carry `id/name/kind/`
  `coords` only — **no `src`, no `conf` at all**. Everything downstream of it
  (Blender main lane, export fallback) is unvalidatable by construction.
  `parks`/`woods` are fetched (`:137-152`) then dropped by every consumer.
  Snapshot building `levels` provenance is captured at fetch (`:123-133`) then
  discarded: `build_snapshot_buildings` hardcodes `levels_src:"default"` (`:265`).
- **`data/world/*.json`**: `src`/`conf` present and validated
  (`world_data.py:53-86`, called `build_world_data.py:896`). Caveats: roads are
  blanket `conf:"measured"` even when width is estimated (`:160-162`, only
  `field_conf.width_m` downgrades); buildings likewise `measured` with
  `roof_conf/appearance_conf:"unknown"` sub-fields (`:193-200`). The 2
  `src:[]`/`conf:"unknown"` GLB records (`:432-437`) are the validator's legal
  exception (`world_data.py:70-73`). Dressing carries `src/conf` but bypasses
  `validate_collection` entirely (`build_world_data.py:900-901`).
- **`town.json` (web)**: provenance fully stripped — roads keep
  `name/highway/pts` (`export_web_town.py:97-99`), water bare point lists
  (`:103`), buildings `id/name/kind/levels/pts` (`:108-114`). Overrides to
  exported fields (geom/width/kind/levels) survive; overrides to
  conf/src/roof/wall do not. Web cannot gate `unknown` records (except
  businesses, filtered at `:198`).
- **Override bookkeeping**: `apply_overrides` appends the whole item (incl.
  `src/photo/why`) to `record["overrides"]` (`world_data.py:107`) — survives in
  `data/world/*.json`, stripped by export, ignored by Blender. Item `src` is
  validated (`:125-127`) but never merged into `record["src"]`.

## Top 5 integrity risks

**R1 — Blender lane bypasses generator + overrides (critical).** A hand fix to
a footprint/width/name applied via overrides reaches the web build but never
the GLB; conversely a fetch (L1) silently moves the Blender world — its origin
is recomputed as the mean of Turner Lindsey coords on every fetch
(`fetch_map_data.py:99-100,168-175`), shifting the legacy scene frame. The two
builds can disagree while both look "current" (`town.json` today: 510 roads /
2557 buildings from world; snapshot: 803 / 6949 pre-clip).

**R2 — Two divergent OSM inputs, fetch disconnected from generator.** Raw
`.osm` (frozen 2026-12-12) feeds roads/buildings/water; live snapshot feeds
Blender/export-fallback and *appends* buildings missing from raw
(`build_world_data.py:250-254`), but snapshot versions of raw-present buildings
are silently discarded (existing-id skip `:252`). Parks/woods from fetch go
nowhere. Operator running fetch expects a refresh the generator never sees.

**R3 — Override system unexercised, silently lossy, non-idempotent.** Items
list empty; generator prints unmatched overrides but exits 0 (`:888-895`);
`load_world`'s strict raise (`world_data.py:159-162`) guards nothing in prod.
Field-less items silently skipped (`world_data.py:102-104`, not flagged by
`load_overrides:118-130`). Generator bakes overrides in (`:892`), loader applies
again (`world_data.py:156`): values idempotent, but `overrides` list grows on
every load — write-back would balloon. Targets outside the 4 generated
collections (e.g. `dressing/...`, `businesses/...`) are never even checked for
match. Validation in `load_world` runs pre-override (`:155` before `:156`), so
an override cannot rescue an invalid file there.

**R4 — Reproducibility is conditional on unenumerated inputs.** Given identical
*all* inputs, build+export are byte-stable in practice: compact
`json.dumps(separators=...)`, input-order records (only dressing `:784` and
GLB buildings `:440` sorted), fixed rounding, hardcoded `BUILT="2026-12-12"`
(`:48` — stable bytes, dishonest date). But outputs also depend on snapshot
(`:246`), `web/blender_buildings.json` (`:353`, itself GLB-derived — a circular
dependency), `data/world/town.json` (`world_data.py:244`), authored
`businesses.json` (`:920`) and a signs-directory glob (`:805`) — none hashed or
counted in `build_report.json` (`:922-936`: counts only, no input hashes, no
git sha). Missing optional inputs degrade silently: snapshot missing → `[]`
(`:247-248`), rects missing → `[]` (`:354-355`), census missing in export →
`FOCUS_RECT` fallback with a stdout note (`export_web_town.py:40-44`). Fetch is
inherently non-reproducible (live Overpass mirrors + Open-Meteo, no
timestamp/version/hash stamped `:174-181,225-233`). Minor: `_SegGrid.candidates`
iterates a `set` (`build_world_data.py:535-540`); nearest-neighbour ties are
first-wins, so tie outcomes ride on set order.

**R5 — CI split-brain.** `pages.yml:28` runs export only — Pages serves
whatever `data/world` was committed, racing `town-data.yml`'s bot commit on the
same push. `town-data.yml` trigger paths (`:12-25`) omit
`data/rogersville_elevation.json` (export terrain, `export_web_town.py:155`),
`data/world/businesses.json`, and `web/blender_buildings.json`; its `git add`
(`:59-62,88-91`) omits generated `data/world/dressing.json` — so committed
dressing (Blender input, `blender_scene.py:1013`) can drift from the
roads/buildings committed beside it, undetected. Neither workflow has a
`--check`/drift-verdict step; town-data's `git diff --cached --quiet` (`:63`)
is the only one, and it cannot see files it never adds.

## Slices (fix order matters — override writer first)

**S — stop the silent losses (days):**
1. *Single-writer fix for overrides:* make `build_world_data` the sole applier —
   `load_world` gains `apply=False` default for already-baked files (or strips
   baked `overrides` before re-applying); dedupe by `(target,field)`; merge item
   `src` into `record["src"]`; unmatched or field-less items ⇒ nonzero exit in
   generator (keep print). Reject dressing/businesses targets explicitly until
   supported.
2. `town-data.yml`: add `data/world/dressing.json` to both `git add` lists;
   add elevation/businesses/blender_buildings paths to triggers.
3. `build_report.json`: record sha256+size of every input enumerated in R4.
4. Fetch guardrail: write to temp, print counts + origin delta, require
   explicit flag to replace; stamp `fetched_at`/query/element counts into
   snapshot meta. Document in `AGENTS.md` Build that fetch ≠ raw refresh.

**M — unify the lanes (one focused pass):**
5. Blender `_load_project_data` consumes `data/world` records (via
   `load_world`) for roads/buildings/water; snapshot retained only for
   terrain-backdrop/elevation. Add a parity test: world geom → scene frame ==
   `town.json` pts.
6. One OSM input: fetch writes a dated raw extract (Overpass XML) into
   `data/raw/`; snapshot JSON becomes a derived cache with a converter;
   retire `build_snapshot_buildings` once raw is complete (or invert: snapshot
   JSON primary, raw retired).
7. Export carries minimal provenance (`id` on roads/water too; `conf`/`src`
   per record or a sidecar manifest) so web can gate `unknown`.

**L — content-addressed pipeline:**
8. `manifest.json` hash chain fetch→world→town→GLB-rects; `--check` dry-rebuild
   mode (write to temp dir, diff, exit code) used by both workflows; pages runs
   build+check before export. Reproducibility harness: two clean-tree rebuilds
   byte-compared. Move `GLB_AUTHORED`/`DRIVE_CORRIDORS` hero constants into
   validated authored collections.

## Proof bar (specified, NOT run in this audit)

1. **Rebuild-from-clean ×2:** in a scratch copy, delete generated outputs
   (`data/world/{roads,buildings,water,town_limits,dressing,build_report}.json`,
   `town.json`, `web/{photo_spots,businesses}.js`), run
   `build_world_data.py` + `export_web_town.py` twice; sha256 of every output
   identical across runs and vs committed copies (except any file S2 adds).
2. **Override canary (scratch copy only):** add items targeting a road width, a
   building `levels`, and a bogus `dressing/...` target; assert world records +
   `town.json` reflect the first two, generator exits nonzero on the bogus
   one, and a second `load_world` does not grow `overrides` lists.
3. **Fetch dry fixture:** canned Overpass JSON through the parser asserts
   origin/counts; assert no live calls in tests.
4. **CI simulation:** verify `git add` list ⊇ generator outputs (dressing
   included) and trigger paths ⊇ all inputs in R4.
5. **Parity sample:** N=50 world records round-tripped UTM→scene vs `town.json`
   pts equal to 0.1 m; until M5 lands, document Blender↔web divergence as a
   known FAIL with the sampled deltas attached.
