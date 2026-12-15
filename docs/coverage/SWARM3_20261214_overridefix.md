# SWARM3 2026-12-14 — Override single-writer fix spec

Read-only design (no fetch/build/Blender/code edits; diffs below are
**proposed, NOT applied**). Repo: rogersville-world junction, HEAD `93fc92e`
(verified). Companion audit: `SWARM3_20261214_pipeline.md` (R1–R5) — this doc
turns its slices S1/S2/S4/M5 into a per-file spec for the override lane only.

## Verdict: FAIL today; fix is small and safe if phased (A then B)

The stated invariant — one generator, one loader, hand fixes in
`data/world/overrides.json` survive rebuilds (`AGENTS.md:7-10`,
`data/world/README.md:3-7,65-82`) — fails on three counts:

1. Blender never reads the loader or overrides: `_load_project_data`
   (`src/rogersville_world/blender_scene.py:683-686`) reads the raw live
   snapshot `data/rogersville_osm.json` + elevation directly. ~40 stage call
   sites consume that dict (`:1542,1629,3036,…`); the generated world is
   touched only for road widths (`:961-981`, silent `except: pass` at
   `:968-969`) and `dressing.json` records (`:1013`).
2. `scripts/fetch_map_data.py:242,250` unconditionally overwrites that same
   snapshot (and elevation) from live Overpass/Open-Meteo — and does **not**
   feed the generator's primary input (frozen raw extract,
   `scripts/build_world_data.py:831`). Running fetch silently moves the
   Blender world but refreshes nothing the generator reads first.
3. Overrides are currently inert and lossy: `items: []`
   (`data/world/overrides.json:5`, only `examples` at `:6-32`;
   `data/world/build_report.json:18` `overrides_applied: 0`), unmatched items
   warn but exit 0 (`build_world_data.py:888-895,942`), field-less items are
   silently skipped (`world_data.py:102-104`), and the applier is
   non-idempotent (see L4).

**Design in one line:** frozen snapshot(s) → `build_world_data.py` (sole
override applier/writer, idempotent, hard-fail on unmatched) →
`data/world/*.json` (baked) → both loaders read baked files with
`apply_overrides=False` (Blender via a transitional snapshot-shaped adapter,
web via `load_world`). Phase A (single-writer + hard fail + CI dressing +
fetch staging) is byte-identical for today's data; Phase B (Blender cutover)
is an intentional, render-gated GLB diff.

## Glossary (6)

- **Frozen snapshot** — the tracked, dated inputs: primarily
  `data/raw/osm_rogersville_2026-12-12.osm` (+ Census geojson). Distinct from
  the *live snapshot* `data/rogersville_osm.json` (fetch output / Blender
  input today). This spec freezes the latter too (see `fetch_map_data.py`).
- **Single writer** — exactly one code path may bake a generated file;
  readers never write back and never re-apply.
- **Bake / apply** — `apply_overrides` mutating records in-memory before the
  generator writes them ("baked" files on disk).
- **Idempotent apply** — applying overrides twice yields the same records
  (values *and* bookkeeping) as once.
- **Provenance (`src`/`conf`)** — per-record allow-listed source ids and
  confidence (`world_data.py:27,53-74`), plus per-field `field_conf`.
- **Loader** — `world_data.load_world` (`world_data.py:133-163`), today
  called only by `tests/test_world_data.py:123`.

## Current flow: loss-points (file:line verified 2026-12-14)

```
data/raw/osm_rogersville_2026-12-12.osm ─┐
data/rogersville_osm.json (supplement) ──┤ build_world_data.py:829-941
  overrides ─────────────────────────────┘  apply :892 → validate :896 → write :897-898 (warn-only :888-895)
        ▼ data/world/{town_limits,roads,buildings,water,dressing,build_report}.json
        ├─► export_web_town.py:85-114 (world preferred; snapshot fallback :115-145)
        └─► Blender: roads widths :965-967, dressing :1013 ONLY
data/rogersville_osm.json ──► blender_scene.py:683-686 (all stage geometry; loader/overrides bypassed)
data/rogersville_osm.json ◄── fetch_map_data.py:242 (UNCONDITIONAL live overwrite)
```

| # | Loss-point | Evidence |
|---|---|---|
| L1 | Fetch overwrites Blender's input; origin recomputed as mean of Turner Lindsey coords (`:99-100,168-175`) shifts the legacy scene frame | `fetch_map_data.py:241-250` |
| L2 | Blender bypasses generator+overrides; a hand fix reaches web but never the GLB, and vice versa | `blender_scene.py:683-686` vs `:961-981,1013` |
| L3 | Unmatched/field-less overrides warn-or-silently-skip, exit 0; files written per-collection inside the loop (`:897-898`), so a later failure leaves a half-updated world | `build_world_data.py:888-898,942`; `world_data.py:102-104` |
| L4 | Double-apply non-idempotence: generator bakes (`:892`), `load_world` re-applies (`world_data.py:156`); values stable but `record["overrides"]` grows on every apply (`world_data.py:107`) — write-back would balloon | `world_data.py:89-110,156` |
| L5 | Item validation gaps: no `field` check, no duplicate `(target,field)` check (`:118-130` checks target/conf/src/photo only) | `world_data.py:113-130` |
| L6 | Targets outside the 4 generated collections (`town_limits,roads,buildings,water`, `build_world_data.py:863-884`) are never match-checked; `dressing/...` and `businesses/...` targets vanish silently. Dressing itself is built after overrides, unvalidated (`:900-912`) | `build_world_data.py:863-912` |
| L7 | Item `src` validated (`world_data.py:125-127`) but never merged into `record["src"]`; item `conf` lands in `field_conf` only when ≠ record conf (`:108-109`) — undocumented either way | `world_data.py:107-109` |
| L8 | Export bypasses the loader (raw `json.loads` `_world_records`, no crs/validate/strictness) and silently falls back to the live snapshot when world files are absent | `export_web_town.py:66-70,115-145,150` |
| L9 | CI never commits `dressing.json`: generator writes it (`build_world_data.py:910-911`), both `git add` lists omit it; triggers omit `data/rogersville_elevation.json`, `data/world/businesses.json`, `web/blender_buildings.json`. Drift in dressing is undetectable (`git diff --cached` can't see un-added files) | `town-data.yml:12-25,59-62,88-91` |
| L10 | Shadow writer: `fetch_dem_tiles.py` is a second elevation writer (per pipeline audit); elevation exception must be named, not discovered | see pipeline R4 |

## Fix design per file (proposed diffs, NOT applied)

### 1. `src/rogersville_world/world_data.py` — idempotent applier, baked-reader default

`apply_overrides` (`:89-110`): strip prior bookkeeping for the same
`(target, field)` before appending; merge item `src` (append-order, deduped);
keep the existing `conf` guard (decision D2 below).

```python
# PROPOSED (not applied) — world_data.py apply_overrides loop body
record[field] = item["value"]                       # already idempotent
prior = record.get("overrides", [])
record["overrides"] = [o for o in prior
                       if not (o.get("target") == target and o.get("field") == field)]
record["overrides"].append(item)
for s in item.get("src") or []:                     # merge provenance (fixes L7)
    if s not in record.setdefault("src", []):
        record["src"].append(s)
if item.get("conf") in CONF_LEVELS and item["conf"] != record.get("conf"):
    record.setdefault("field_conf", {})[field] = item["conf"]   # unchanged guard
```

`load_overrides` (`:113-130`): add problems for missing `field`, missing
`value` key when `field` is a value-field (keep `value: null` legal — the
example at `overrides.json:27` relies on it), and duplicate
`(target, field)` pairs. Field-less items currently skipped at `:102-104`
become a hard problem here instead.

`load_world` (`:133-163`): new keyword `apply_overrides: bool = False`
(baked files are already applied + validated post-override by the generator;
validate-on-load stays). `apply_overrides=True` preserves today's strict
unmatched raise (`:159-162`) for tests/fixtures on unbaked files. Default
False also makes the double-apply (L4) impossible in production readers.

### 2. `scripts/build_world_data.py` — sole applier, preflight-then-write, hard fail

Restructure `main` (`:886-898`): (a) load overrides, collect
`override_problems`; (b) apply to all 4 collections **in memory**, collecting
every `missing` plus items whose collection ∉ served set
`{town_limits,roads,buildings,water}` (fixes L6 — `dressing/…`,
`businesses/…` targets fail loudly until supported; dressing derivation
already consumes overridden roads/buildings at `:905-909`, but dressing
records themselves stay untargetable); (c) if any problem/missing/unserved →
print all, `return 1` **writing nothing** (two-phase: apply-all → check →
validate-all → write-all; today writes happen per-collection at `:897-898`
inside the loop); (d) else validate + write as today. `sys.exit(main())`
(`:945-946`) already propagates the code, and CI's plain `run:` steps
(`town-data.yml:46,85`) fail on nonzero. `overrides_applied` count (`:893,930`)
unchanged. Input-hash stamps in `build_report.json` (`:922-936`) are
**deferred** — adding them is a deliberate one-file byte diff, not smuggled
into Phase A (see Migration).

```python
# PROPOSED (not applied) — build_world_data.py main(), replacing :888-898 loop
problems = list(override_problems)
for name, doc in collections.items():
    doc["records"], missing = wd.apply_overrides(doc["records"], items, name)
    problems += [f"{name}: override {m} names no record" for m in missing]
served = {"town_limits", "roads", "buildings", "water"}
unserved = sorted({i["target"] for i in items
                   if i["target"].partition("/")[0] not in served})
problems += [f"unsupported override collection: {t}" for t in unserved]
if problems:
    print("override problems:\n  " + "\n  ".join(problems))
    return 1                      # nothing written yet
for name, doc in collections.items():
    wd.validate_collection(doc, name, source_ids)
    (out / f"{name}.json").write_text(json.dumps(doc, separators=(",", ":")), encoding="utf-8")
```

Frozen-snapshot supplement (`build_snapshot_buildings :239-276`, called
`:858`): keep, but treat `data/rogersville_osm.json` as a frozen tracked
input (see §4); its silent `[]` when missing (`:247-248`) stays Phase A, hash
later. Do not invert inputs in this fix.

### 3. `src/rogersville_world/blender_scene.py` — baked world via transitional adapter (Phase B)

Keep `_load_project_data`'s call shape (40 sites) but build the snapshot-
shaped dict **from baked world records**, so stages keep `osm["roads"]` etc.:

```python
# PROPOSED (not applied) — blender_scene.py:683-686 replacement sketch
def _load_project_data(project_root):
    world = wd.load_world(project_root, names=("roads", "buildings", "water"),
                          apply_overrides=False)
    osm = {"origin": {"lat": geo.PROJECT_ORIGIN_LAT, "lon": geo.PROJECT_ORIGIN_LON},
           "roads": [...], "buildings": [...], "water": [...],
           "parks": _frozen_snapshot_parks, "woods": _frozen_snapshot_woods}
    elev = json.loads(...rogersville_elevation.json...)
    return osm, elev, ElevationSampler(elev)
```

Adapter mapping (per record): `id` → `int(rid.rsplit("/",1)[-1].split("#")[0])`
(road segments `osm/way/7752163#0` in world vs bare int in snapshot — stages
do `int(r["id"])`, e.g. `:131,7692,18003`); `coords` → `[geo.utm_unproject(x,y)
for x,y in geom]` (`geo.py:130-132`; stages then apply
`latlon_to_meters(..., origin)` in the fixed project frame, fixing L1's
origin drift); carry `name/highway/bridge/lanes/kind/levels/is_polygon`
fields stages read. **Named exceptions (read-only, frozen):** elevation
sampler, `parks` (`:3374`) and `woods` (`:3791`) — the generator emits no
parks/woods collections yet; adapter sources those two keys from the frozen
snapshot and logs it. Phase C (later): emit `parks.json`/`woods.json` from
the generator and delete the exception. Remove the silent width fallback's
`except: pass` (`:968-969`) once widths come from the same baked records —
missing world file must fail loudly, not fall back. Roll out per stage-family
behind the parity harness (Proof bar §5); do not big-bang all 40 sites.

### 4. `scripts/fetch_map_data.py` — staging by default, explicit promotion

`main()` (`:236-254`): write to a staging dir (`data/staging/` or `--out-dir`),
print counts + origin delta vs the frozen snapshot, and require `--replace`
to overwrite `data/rogersville_osm.json`/`..._elevation.json`. Stamp
`fetched_at`/mirror/counts to **stdout + a sidecar** (`*.meta.json`), not
inside the snapshot JSON (in-file stamps would churn the supplement input's
bytes). Promotion of a new live snapshot is a reviewed commit that updates
the frozen file(s) and, separately, a dated raw extract in `data/raw/` —
never one silent `write_text` (`:242`). Document "fetch ≠ raw refresh" in
`AGENTS.md` Build.

```python
# PROPOSED (not applied) — fetch_map_data.py main() guard sketch
ap.add_argument("--out-dir", default="data/staging")
ap.add_argument("--replace", action="store_true",
                help="overwrite the frozen snapshots (reviewed promotion only)")
# ...fetch as today; write to out_dir; if --replace: also write canonical paths
```

### 5. `scripts/export_web_town.py` — baked reader, no snapshot fallback

Replace `_world_records` (`:66-70`) with
`wd.load_world(ROOT, names=("roads","buildings","water"), apply_overrides=False)`
(validates crs/schema; baked ⇒ no re-apply). Delete the snapshot fallback
branch (`:115-145`) and the `"source": "osm"` payload value (`:150`): world
missing ⇒ raise. Safe because both workflows guarantee baked data first
(`town-data.yml:46→48`; `pages.yml:27-28` exports the committed world).
`TownCorridor.load` (`world_data.py:239-262`) still wants lat/lon road lines
for buffers (`:259` `utm_project(c[0],c[1])`): add an optional UTM-points
parameter (`roads_utm=[(name, pts)]`) fed from baked road records, keeping
the generator's raw-extract call (`build_world_data.py:851-853`) unchanged.
Elevation read (`:155-170`) stays the named exception (frozen file, §4).

**`src`/`conf` preservation decision (D1, for this file):** `town.json`
keeps stripping provenance — roads `name/highway/pts` (`:97-99`), water bare
pts (`:103`), buildings `id/name/kind/levels/pts` (`:108-114`) — **unchanged
in Phase A/B**. Rationale: provenance's home is `data/world/*.json`
(preserved and now src-merged there, §1–2); no current web consumer reads
`conf` per record, and adding fields to every record is a permanent size +
byte-diff change that needs its own schema decision (Phase C option: sidecar
manifest, not inline fields). Preserving ≠ exporting.

### 6. `.github/workflows/town-data.yml` — close the dressing gap

- Add `data/world/dressing.json` to both `git add` lists (`:59-62`, `:88-91`).
- Add trigger paths (`:12-25`): `data/rogersville_elevation.json`,
  `data/world/businesses.json`, `web/blender_buildings.json`.
- No new `--check` step in Phase A: the generator's nonzero exit (§2) already
  fails the job; town-data's `git diff --cached --quiet` (`:63`) becomes a
  real drift detector once dressing is added. (Pages/build+check hardening is
  pipeline-doc slice L8, out of scope here.)

### 7. Tests + docs (specify, don't smuggle)

`tests/test_world_data.py`: extend `:82-88` schema test is not enough — add
unit tests for idempotent double-apply (bookkeeping length + `src` stable),
field-less/duplicate problems from `load_overrides`, and
`load_world(apply_overrides=True)` unmatched raise; plus a generator
preflight test on a scratch tree (bogus target ⇒ exit≠0, outputs untouched).
Update the two doc claims that currently overpromise: `AGENTS.md:7-10` and
`data/world/README.md:79-80` ("reported, not ignored" → "fails the build").

## Decisions locked by this spec

- **D1 `src`/`conf`:** preserved + merged in `data/world/` (item `src`
  appended to record `src`; record `conf` never overwritten by an override);
  stripped in `town.json` as today (no schema change in this fix).
- **D2 `field_conf` guard:** keep `world_data.py:108` semantics (set only
  when item conf ≠ record conf) — byte-minimal, and the `unknown`-field
  example (`overrides.json:24-31`) still lands correctly.
- **D3 Unsupported targets hard-fail** (`dressing/…`, `businesses/…`, …)
  rather than being silently ignored, until a collection joins the served set.
- **D4 No `overrides.json` schema bump** (stays `schema: 1`); semantics
  tighten only. No new generated files in Phase A.

## Migration safety — byte-diff expectations

Phase A touches no record content when `items: []` (today's data), so with
identical frozen inputs the following must stay **sha256-identical** — any
diff is a regression, not a migration artifact:

| Output | Phase A expectation |
|---|---|
| `data/world/{roads,buildings,water,town_limits}.json` | byte-identical (idempotent applier is a no-op on `items: []`; collector code untouched) |
| `data/world/dressing.json` | byte-identical locally; **first CI bot commit may diff** if committed dressing has drifted (L9) — review that diff (record count/ids) before merging, it is the gap closing, not breakage |
| `data/world/build_report.json` | byte-identical (hash stamps deferred, §2) |
| `town.json` (root) + `web/{photo_spots,businesses}.js` | byte-identical (export fields unchanged, D1; baked records unchanged) |
| `data/rogersville_osm.json`, `..._elevation.json` | untouched (staging default, §4) |

Canary expectations (scratch only, Proof bar §2): a `width_m` override
changes only that road record in `roads.json` (`width_m` + `overrides[]` +
`src` union + maybe `field_conf`) and **not** `town.json` (width isn't
exported, `export_web_town.py:97-99`); a building `levels` override changes
that record and the corresponding `town.json` building entry (`:112`); a
`geom` override would change both files' geometry.

Phase B (Blender adapter cutover) is **not** byte-identical by design: baked
world records are corridor/terrain-scoped (split road segments, supplements
appended) where the live snapshot is unclipped — the GLB/.blend will diff.
Gate it with renders + parity counts, never hashes. Rollback for Phase A is
a single revert (generated files unchanged); Phase B rollback is per
stage-family (adapter is the only seam).

## Proof bar (specified, NOT run in this lane)

1. **Rebuild-from-clean ×2 (Phase A gate).** Scratch copy; delete
   `data/world/{roads,buildings,water,town_limits,dressing,build_report}.json`,
   `town.json`, `web/{photo_spots,businesses}.js`; run
   `python scripts/build_world_data.py && python scripts/export_web_town.py`
   twice; sha256 every output: run1 == run2 == committed (sole allowed
   exception: a reviewed first-CI `dressing.json` diff, §Migration).
2. **Override canary (scratch tree only).** Items: road `width_m`, building
   `levels`, bogus `buildings/osm/way/0`, field-less item, duplicate
   `(target,field)`, `dressing/…` target. Assert: good items land per
   Migration table; each bad item ⇒ generator exit≠0 with **zero files
   written** (pre/post sha256 of `data/world/*` equal); double
   `apply_overrides`/`load_world(apply_overrides=True)` leaves `overrides`
   lists and `src` unchanged (idempotence).
3. **Fetch fixture.** Canned Overpass JSON through the parser (origin/counts
   asserted, no live calls in tests); assert canonical snapshots untouched
   without `--replace`, staging written with sidecar meta.
4. **CI simulation (static).** Assert both `git add` lists ⊇ generator
   outputs (dressing included) and trigger paths ⊇ all enumerated inputs
   (raw osm, census, frozen snapshot+elevation, town/businesses/blender
   buildings, sources, overrides, both scripts, `geo.py`, `world_data.py`).
5. **Blender parity (Phase B gate, needs a Blender slot — not this lane).**
   Shadow-adapter diff report per stage-family (world vs snapshot record
   ids/geometry), N=50 baked records round-tripped UTM→scene vs `town.json`
   pts ≤0.1 m, contact-sheet renders reviewed before each family cut over.

Status: design only — nothing above was implemented or executed here.
