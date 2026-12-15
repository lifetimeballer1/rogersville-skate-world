# SWARM3 2026-12-14 — data/sources.json accuracy fix spec (creditsmgr C6)

Scope: junction `rogersville-world` only. Game HEAD `726782d` (verified:
`git rev-parse --short HEAD` → `726782d boss batch2a …` 2026-12-14).
CLOUD/LIGHT: **design only — no code/data edits, no regen run by this
lane.** Every replacement text below is apply-ready for the boss.
Input: `SWARM3_20261214_creditsmgr.md` §1-C6 + §4-risk 6 (content stale,
boss-owned data edit). This spec resolves its open question — the
`used`-flag semantics (§2) — and gives exact texts per field (§3–§4).

## Verdict

**SPEC READY — content FAIL today, fix is one boss data edit + regen.**
Mechanically the pipeline is sound: `scripts/generate_credits.py`
(`:28–78`) writes `CREDITS.md` (all rows) + `web/credits.js` (`used`
carried, `:64`) from `data/sources.json`; the screen filters `!used`
(`index.html:262`); CI regens on `sources.json` push
(`.github/workflows/town-data.yml:17,50`). Semantically the file lies
in five places, all fixed by §3–§4:

1. `hard_rules[0]` (`data/sources.json:6`, shipped verbatim to
   `CREDITS.md:12` + `web/credits.js:109`, rendered `index.html:272–276`)
   still imposes the pre-2026-12-13 blanket ban that `AGENTS.md:24–29`
   explicitly vetoes. Regen reproduces the lie faithfully.
2. The generator's own MD intro (`scripts/generate_credits.py:35–37` →
   `CREDITS.md:6–8`) claims no Google imagery "anywhere in this
   repository" — false repo-wide since the owner decision (gitignored
   audit thumbnails are allowed; git history still holds old files,
   `AGENTS.md:126–129`). Needs a 2-line generator edit in the same
   commit, or regen re-emits it above the corrected rule.
3. `user_photos` (`:21`) and `naip` (`:50`) are `used:false` (hidden on
   screen) while the shipped title prose claims both
   (`index.html:162` "the town is OSM, USGS lidar, Census and the
   local's photos"; NAIP evidence in records, §4 rows 1/4). Under the
   §2 definition both flip to `true`.
4. Kenney ×2 (`:102,158`) + Quaternius ×2 (`:111,167`) duplicate on
   screen; worse, the 2026-12-14 rows misstate adoption — Kenney
   Commercial "scouted and rejected" (`:162`) contradicts
   `assets/archetypes/SOURCES.md:22–23` + `blender_scene.py:2388`
   (adopted as stores), and the Quaternius barn
   (`blender_scene.py:2390`) has no row at all. Merge to one row per
   publisher (§4 rows 10–11), correcting both.
5. `updated:2026-12-12` (`:3`) predates its own 2026-12-14 rows
   (`:163,172`) → `CREDITS.md:139` footer is stale on arrival. Bump to
   `2026-12-14` in the same edit. No test guards any of this today
   (`tests/test_world_data.py:17–27` checks ids/fields/banned words in
   title+url only; zero hits for `hard_rules|generate_credits` in
   `tests/` — grep-verified).

Net screen effect: 17 rows → 15; shown 9 → 9 (lose 2 dupes, gain
`user_photos` + `naip`). No licence or URL of any retained row changes.

## Glossary (6)

1. **Used flag** — `used` per source row. Generator defaults missing →
   `true` (`generate_credits.py:64`); screen skips `false`
   (`index.html:262` "never claim a source not yet in the world");
   `CREDITS.md` ignores it and lists all rows, each labelled
   "**Used for:**" (`generate_credits.py:47`) — so a `false` row still
   reads as used in the MD. §2 fixes the definition; §5-S4 optionally
   fixes the MD label.
2. **Shipped world** — what the game displays: `index.html` +
   `web/game.js` + `town.json`/`web/*.js` + the Blender-built GLB.
   Evidence for a flag must trace to shipped data/code/assets, not to
   prose intent (README/AGENTS allowed-lists are permission, not use).
3. **Reference-only** — may be viewed/measured locally, never shipped
   or committed in pixel form. Applies to Google Street View
   (`AGENTS.md:24–29`), Mapillary, and NAIP-as-texture. Reference-only
   sources can still be `used:true` if they informed shipped geometry
   (§2) — NAIP is the case in point.
4. **Tier A / Tier B evidence** — A: a shipped record/code path names
   the source (`src` arrays in `data/world/*.json`, build inputs,
   runtime imports). B: builder-attested in build-stage docstrings/
   comments for shipped hero values, no record-level `src`. Used-flag
   calls below state their tier; Tier B is the boss's judgement call.
5. **Implicit-true** — rows with no `used` field (9 today) read as
   `true` by generator default. This spec makes every retained row
   explicit, so the default stops being load-bearing.
6. **Regen targets** — `CREDITS.md` + `web/credits.js`, both generated
   by `scripts/generate_credits.py` (run from repo root;
   `README.md:61`, CI `town-data.yml:50`). Never hand-edit either
   (`generate_credits.py:8–9`, `AGENTS.md:21–22`).

## 1. Top-level fields — audit

| Field | file:line | Fact |
|---|---|---|
| `updated` | `data/sources.json:3` | `2026-12-12`; rows at `:163,172` fetched 2026-12-14. Generator copies verbatim to MD footer (`generate_credits.py:52`). STALE. |
| `note` | `:4` | Correct on pipeline; silent on what `used` means — the ambiguity creditsmgr §1 flagged. Needs the §2 definition appended. |
| `hard_rules[0]` | `:6` | Blanket Google ban, superseded by `AGENTS.md:24–29` (owner decision 2026-12-13). Displayed verbatim on the credits screen. WRONG. |
| `hard_rules[1]` | `:7` | Bing/Apple/Esri ban. Matches `AGENTS.md:30`. KEEP. |
| `hard_rules[2]` | `:8` | Ripped assets/logos/murals/mascots. Matches `AGENTS.md:30–31`. KEEP. |
| `hard_rules[3]` | `:9` | Licence-shown rule. Matches `AGENTS.md:36` in weaker wording. Upgrade to AGENTS wording (§3). |
| `hard_rules[4]` | `:10` | Mapillary reference-only. Matches `AGENTS.md:19–20`. KEEP. |
| *(missing)* businesses rule | — | `AGENTS.md:32–34` (original name/mark; real name only with owner's written OK) has no counterpart in `hard_rules`. ADD (§3). |
| *(missing)* Google row | — | Correctly absent and must stay absent: `sources` is the allowed-source list; a Google row would trip the banned-word test (`test_world_data.py:21–27`) and imply shipped permission. The rule, not a row, carries the policy (§3). |

## 2. `used` semantics (proposed definition — boss confirms before §4 flips)

> `used: true` means the source **materially informed the shipped
> world** — measured into `data/world` records, consumed as a Blender
> build input (mesh/texture/height), or shipped as a runtime asset —
> **not** that its pixels are shipped verbatim. A reference-only source
> with no such footprint stays `used: false` (allowed ≠ used). Tier B
> (builder-attested hero-stage values) counts, and its `terms` must
> say so.

This matches both existing guard comments (`generate_credits.py:62–63`
"may only claim data that is actually in the world";
`index.html:262`) and how the true set already behaves (lidar/OSM count
via records, Kenney via meshes — none via raw pixels). Under it:
`naip` flips (Tier A), `user_photos` flips (Tier B — the one judgement
call, risk R1), everything else stands.

## 3. Replacement spec — top-level + generator intro (exact texts)

Apply S0 before S1 (§6). Quote-fidelity target: `AGENTS.md:24–36`.

**S0 — `scripts/generate_credits.py:35–37`** (the only code edit):

```python
        "Rogersville, Alabama, rebuilt from open data and the author's own",
        "photographs. No Google, Bing, Apple or Esri imagery is shipped in",
        "the game or committed to this repository. (Google Street View may be",
        "viewed locally for reference only — see Hard rules.)",
```

**`updated`** (`data/sources.json:3`): `"2026-12-14"`.

**`note`** (`:4`): keep the existing text verbatim, append:

```
 `used: true` means the source materially informed the shipped world (measured into data/world, a Blender build input, or a shipped runtime asset) — not that its pixels are shipped; reference-only sources with no such footprint stay `used: false`. Google Street View is not a source row: reference only under hard_rules[0], never added here.
```

**`hard_rules`** (`:5–11`) — replace the array with exactly:

```json
  "hard_rules": [
    "Google Maps / Street View / Earth: reference only, never shipped (owner decision 2026-12-13). Street View may be viewed locally — including gitignored audit thumbnails — to model buildings and score renders, but no Google imagery, screenshots, tiles or derived textures may be committed to the repo or shipped in the game. Everything the game displays must come from the allowed sources in this file.",
    "No Bing, Apple or Esri imagery.",
    "No ripped game assets, no real brand logos, no copies of murals, no school mascots.",
    "Businesses: real names are inventory facts; the game shows an original name and an original mark of the same type. A local business may use its real name only with the owner's written OK.",
    "Anything whose licence cannot be shown in data/sources.json is banned.",
    "Mapillary is reference only: credit it, never paste its pixels into a texture."
  ],
```

Rule [0] is `AGENTS.md:24–29` near-verbatim ("allowed sources above" →
"in this file"); rule [3] is `AGENTS.md:32–34` verbatim; rule [4] is
`AGENTS.md:36` verbatim. Rules [1],[2],[5] unchanged from today.

## 4. Field-by-field audit + replacement spec — every source row

KEEP = field unchanged verbatim. Evidence tiers per glossary 4.
Counts below from HEAD files (`data/world/*.json` parsed by script).

| # | id (lines) | used today | Evidence (file:line) | Verdict |
|---|---|---|---|---|
| 1 | `user_photos` (`:14–22`) | `false` | B: appearance "rebuilt from the author's photos" for shipped hero stages (`blender_scene.py:3858–3860`, `:7596`); override schema example `src:["user_photos"], conf:"seen"` with photo path (`data/world/overrides.json` examples[0]); photo-spot system ships (`web/game.js:19`, `data/photo_spots.json`). Against: `overrides.items` = 0 (examples unapplied); `reference/photos/` gitignored `.gitignore:24`, absent in this checkout (unverifiable here — owner's local dir). Title prose claims it (`index.html:162`). | **FLIP → `true`** (Tier B; risk R1). Terms KEEP + append reference-only clause. |
| 2 | `usgs_lidar_al17co2020` (`:24–31`) | implicit true | B: "USGS lidar heights" hero lots (`blender_scene.py:3856,7747`); metadata snapshot exists (`data/raw/usgs_lidar_AL_17Co_1_2020_ept.json`). Against town-wide: no collector script in `scripts/` (only `fetch_dem_tiles.py`, `fetch_map_data.py`); `build_report.json` note "driveways/trees/props/lots are filled by the NAIP and lidar collectors; they stay absent until those run"; buildings `unknown:"roof shape and colours need lidar + a photo"` ×2557 records (`build_world_data.py:200`). Footer+title claim lidar (`index.html:147,162`). | KEEP true, make explicit; QUALIFY terms (collectors pending town-wide). Boss confirms Tier B call stands (risk R1). |
| 3 | `usgs_3dep_dem` (`:33–41`) | `false` | A-negative: `scripts/fetch_dem_3dep.py` does not exist; shipped elevation source is terrarium (`data/rogersville_elevation.json` `"source":"terrarium z14 tiles via scripts/fetch_dem_tiles.py"`; `fetch_dem_tiles.py:33,116`). `fetched` honestly says "to fetch". BUT `data/world/town.json` backdrop `src` claims `usgs_3dep_dem` — stale provenance triangle (risk R3). | KEEP `false`; terms → conditional replacement text. |
| 4 | `naip` (`:43–51`) | `false` | A: 21 road records `src:["osm","naip"]` width `measured` (`build_world_data.py:159`; e.g. `roads.json` way/7774667 width 6.2); town backdrop `src` includes `naip`; shipped materials "ESTIMATED (NAIP roof tones…)" (`blender_scene.py:6798`); override example measured-in-NAIP. `fetched` lies: `scripts/fetch_naip.py` does not exist. | **FLIP → `true`**; terms KEEP + shipped-use clause; `fetched` corrected. |
| 5 | `osm` (`:53–60`) | implicit true | A: snapshot `data/raw/osm_rogersville_2026-12-12.osm` exists; 2555 building + 510 road records `src:["osm"]`. | KEEP; explicit `true`. |
| 6 | `census_tigerweb` (`:62–69`) | implicit true | A: `data/raw/census_place_0166216.geojson` exists; `town.json` place `src:"census_tigerweb"`. | KEEP; explicit `true`. |
| 7 | `microsoft_buildings` (`:71–79`) | `false` | A-negative: no `scripts/fetch_ms_buildings.py`, no raw snapshot, no record `src` (grep: credits files + README/AGENTS prose only). | KEEP `false`; terms → conditional. |
| 8 | `overture` (`:81–89`) | `false` | A-negative: same shape — no fetch script, no snapshot, no record `src`. | KEEP `false`; terms → conditional. |
| 9 | `mapillary` (`:91–99`) | `false` | A-negative: zero footprint in `src/ scripts/ web/` outside credits (grep). Terms already conditional ("where coverage exists"). | KEEP everything. |
| 10 | `kenney` (`:101–108`) + `kenney_city_suburban` (`:157–164`) | implicit + implicit true | A: suburban a/b/c OBJs tracked (`assets/archetypes/kenney_suburban/`, `git ls-files`); GLB tier-2 houses (`blender_scene.py:3505–3507`); Car Kit GLBs shipped (`blender_scene.py:6362,6528`; tracked `assets/imported/{sedan,suv,van,truck,…}.glb`); archetype map (`:2385–2388`). Row `:162` "Commercial kit scouted and rejected" CONTRADICTS `SOURCES.md:22–23` (adopted stores a/b/c) — but `assets/archetypes/kenney_commercial/` is absent from this checkout+repo; loader falls back to None (`blender_scene.py:2572–2574`). | **MERGE** into `kenney` (§4a); delete `:157–164` row. |
| 11 | `quaternius` (`:110–117`) + `quaternius_simple_nature_tree2` (`:166–173`) | implicit + implicit true | A: birch/willow/dead FBX templates (`blender_scene.py:1371–1376,1402`); Tree2 oak tracked (`assets/archetypes/quaternius_simple_nature_tree2.glb`, adopted `:1360,2391`). Stale in old row: pine/common claimed, but oak/pine/bush templates are now procedural (`:1347–1354`). Barn `quaternius_medieval_stable.glb` adopted per `SOURCES.md:40–41`, mapped `:2390`, file absent here. | **MERGE** into `quaternius` (§4a); delete `:166–173` row. |
| 12 | `ambientcg` (`:119–127`) | `false` | A-negative: zero footprint (grep `src/ scripts/`); only scout mention is a rejection comment (`blender_scene.py:2392`). | KEEP `false`; terms → conditional. |
| 13 | `polyhaven` (`:129–137`) | `false` | A-negative: scouted+rejected (`SOURCES.md:60–62`, `:51–54`). | KEEP `false`; terms → conditional + rejection note. |
| 14 | `threejs` (`:139–146`) | implicit true | A: `web/game.js:16` imports `three`; importmap `index.html:248–254` → vendored `web/three.module.js`. Terms "Browser test build only" understates shipped runtime. | KEEP true explicit; terms corrected. |
| 15 | `build_font` (`:148–155`) | implicit true | A: `scripts/generate_sign_textures.py:33–34` (system Arial paths); sign PNGs ship (guarded `test_world_data.py:38–47`). OPEN ITEM (OFL replacement) still open. | KEEP all; explicit `true`. |
| 16 | `kenney_city_suburban` (`:157–164`) | — | See row 10. | DELETE (merged). |
| 17 | `quaternius_simple_nature_tree2` (`:166–173`) | — | See row 11. | DELETE (merged). |

Surviving ids: keep the original `kenney` / `quaternius` (stable ids;
no `data/world` record references either new id — verified by parse:
record `src` values are only `osm|naip`, town `osm|usgs_3dep_dem|naip|
census_tigerweb`). 17 → 15 rows.

### 4a. Exact replacement rows (changed fields only; all other fields KEEP)

Row 1 `user_photos` — `used: true`; `terms` append:
`" Reference only: the photos themselves are never committed or shipped."`
(`title/license/url/fetched` KEEP.)

Row 2 `usgs_lidar_al17co2020` — add `"used": true`; `terms` append:
`" Town-wide collectors not yet run: shipped use so far is hero-lot heights in the Blender stages."`
(`fetched` KEEP `"2026-12-12 (metadata)"` — already honest.)

Row 3 `usgs_3dep_dem` — `used` KEEP `false`; `terms` REPLACE:
`"Allowed replacement for the terrarium z14 tiles (whose licence cannot be shown): ground elevations for the terrain grid and road profiles, once fetched. Not fetched as of 2026-12-14 — flip used only when scripts/fetch_dem_3dep.py exists and the grid is re-derived from it."`
(`fetched` KEEP.)

Row 4 `naip` — `used: true`; `terms` KEEP + append:
`" Shipped use: measured road widths and roof-tone/material estimates in the world data and Blender stages."`;
`fetched` REPLACE: `"in use by 2026-12-14 (measurements recorded in data/world)"`.

Rows 7/8 `microsoft_buildings` / `overture` — `used` KEEP `false`;
`terms` prefix `"Allowed, not fetched as of 2026-12-14. "` before the
existing text (Microsoft: `"Footprint gaps OSM leaves, measured. Never
overrides an OSM footprint."`; Overture: existing text verbatim).
Rationale: generator labels every MD row "**Used for:**" (`:47`), so
present-tense terms on `false` rows overclaim in `CREDITS.md` even
though the screen hides them.

Row 10 MERGED `kenney` — replace whole row:

```json
    {
      "id": "kenney",
      "title": "Kenney City Kit Suburban + Commercial + Car Kit (CC0)",
      "kind": "model",
      "license": "CC0 1.0",
      "url": "https://kenney.nl/assets",
      "terms": "Suburban house archetypes building-type a/b/c (~1.2-1.7k tris ea; OBJ in assets/archetypes/kenney_suburban/, GLB tier-2 houses from assets/imported/kenney_suburban/) and Car Kit vehicles (sedan/truck/SUV/van GLBs in assets/imported/), placed by footprint. Licence files travel with the packs; provenance: assets/archetypes/SOURCES.md. City Kit Commercial storefronts were adopted in the archetype scout (assets/archetypes/SOURCES.md) but their files are not tracked in this checkout — claim them here once tracked. Kenney Nature Kit trees scouted and rejected.",
      "fetched": "on disk; archetype additions 2026-12-14",
      "used": true
    }
```

Row 11 MERGED `quaternius` — replace whole row:

```json
    {
      "id": "quaternius",
      "title": "Quaternius nature and village packs (CC0)",
      "kind": "model",
      "license": "CC0 1.0",
      "url": "https://quaternius.com",
      "terms": "Birch/willow/dead tree templates (Ultimate Nature Pack FBX in assets/imported/quaternius_nature/) and the oak canopy archetype: Simple Nature Pack Tree2 (518 tris, assets/archetypes/quaternius_simple_nature_tree2.glb). Oak/pine/bush templates are otherwise procedural, not Quaternius. The Medieval Village barn was adopted in the archetype scout (assets/archetypes/SOURCES.md) but its file is not tracked in this checkout — claim it here once tracked. Licence per pack page / showcase LICENSES.md; provenance: assets/archetypes/SOURCES.md.",
      "fetched": "on disk; archetype additions 2026-12-14",
      "used": true
    }
```

Row 12 `ambientcg` — `used` KEEP `false`; `terms` REPLACE:
`"Allowed, not fetched as of 2026-12-14. Intended only if a generated tile is not enough: surface textures (asphalt, concrete, brick, shingle, grass)."`

Row 13 `polyhaven` — `used` KEEP `false`; `terms` REPLACE:
`"Allowed (CC0 only), not fetched as of 2026-12-14. HDRI sky / surface textures; Poly Haven models were scouted and rejected for this world (assets/archetypes/SOURCES.md). Their CC BY assets need a credit line here first."`

Row 14 `threejs` — add `"used": true`; `terms` REPLACE:
`"Shipped browser runtime: vendored web/three.module.js (imported by web/game.js), never edited. web/three.LICENSE.txt."`

Rows 5/6/15 (`osm`, `census_tigerweb`, `build_font`) — add
`"used": true` only; every other field KEEP byte-for-byte.

## 5. Test guard ideas (boss applies in S3, after regen)

One addition to `tests/test_world_data.py` beside
`test_sources_are_allowed_and_complete` (`:17–27`); no writes, no
subprocess (parse + compare):

- **T1 regen-drift:** every `hard_rules` string appears verbatim in
  `CREDITS.md` and in `web/credits.js`; every source `title`/`license`
  + `used` matches between `sources.json` and `web/credits.js` (in
  order); `CREDITS.md` ends with `_Last generated: {updated}._`. Kills
  hand-edited generated files and forgotten regens (CI backstops push,
  nothing guards a local commit).
- **T2 policy regression:** `hard_rules[0]` contains `"reference only,
  never shipped"`, `"2026-12-13"`, `"may be viewed locally"`; no rule
  contains `"in any form"` or `"just checking"`; some rule contains
  `"owner's written OK"`. The exact failure this spec fixes.
- **T4 explicit-used + expected set:** every row has a `used` bool
  (kills implicit-true reliance, glossary 5); the `used:true` id set
  equals the pinned expected set with a comment pointing here — a
  flip must be a deliberate edit to both.
- **T5 freshness:** `updated` ≥ every ISO date (`YYYY-MM-DD`) found in
  any `fetched` field. Would have caught `:3` vs `:163`.
- Optional **T3/T6**: no id contains `google` (extends `:21` banned
  list from title/url to ids); at most one row title starts with
  `Kenney` / `Quaternius` (dedupe guard). Cheap; include if boss wants
  the merge protected.

## 6. Slice order

- **S0** Generator intro 2-line edit (§3) — same commit as S1/S2 or
  before; never after (regen would re-emit the stale intro).
- **S1** Boss `data/sources.json` edit per §3–§4 (one diff; reviewable
  in field groups: top-level → flips/explicit → merges/terms).
  Confirm §2 semantics first (risk R1 gates the two flips).
- **S2** `python scripts/generate_credits.py` + proof bar (§7). Commit
  `data/sources.json` + `CREDITS.md` + `web/credits.js` (+ generator)
  together — never hand-edit generated files.
- **S3** Test guards T1/T2/T4/T5 (§5), separate commit after S2 green.
- **S4 (optional)** Generator MD label for `used:false` rows
  (`write_markdown` `:47`): `label = "Used for" if s.get("used", True)
  else "Allowed, not used"`. MD-only polish; if taken, fold into S0
  so only one extra regen exists.

Out of scope (adjacent stale text, other lanes): `town.json` backdrop
`src` claiming `usgs_3dep_dem` (risk R3); `blender_scene.py:5`
docstring "Street View and Google satellite are banned" (self-declared
HISTORICAL/VOID, `:6–9`); `README.md:48` "NAIP/3DEP fetch, lidar
collectors still open… not claimed" (stale vs records); hardcoded
footer attribution `index.html:147` (stays accurate — lidar kept
`true`, so no change needed); terrarium elevation provenance itself.

## 7. Top risks

1. **`used` semantics is a boss policy call (R1).** `naip` is Tier A —
   safe flip. `user_photos` (and kept-true `lidar`) are Tier B:
   builder-attested in stage docstrings, zero applied override items,
   photo dir unverifiable from this checkout. If the boss's semantics
   are record-applied-only, the coherent alternative is: keep both
   `false`, and instead fix the overclaiming prose (`index.html:162`,
   generator intro) — do not flip flags to match prose. §2's
   definition is the recommended middle; boss confirms before S1.
2. **Regen reproduces generator-held lies (S0 coupling).** Fixing
   `sources.json` alone leaves `CREDITS.md:6–8` contradicting the new
   `hard_rules[0]` on the same page, and the "**Used for:**" label
   (`generate_credits.py:47`) makes every `false` row read as used in
   MD. S0 (+S4) must ride the same commit.
3. **DEM provenance triangle (R3).** Row says `false`/not-fetched;
   `data/world/town.json` backdrop `src` claims `usgs_3dep_dem`;
   shipped grid is actually terrarium z14 (licence unshowable — that's
   why the row exists). This spec makes the sources row honest and
   thereby exposes the other two. Resolution belongs to the DEM lane
   (fetch 3DEP + re-derive, or correct town `src`); do not "fix" it by
   flipping this flag.
4. **Merge trades granularity for accuracy.** Pack-page URLs
   (Commercial, Medieval Village, Simple Nature) collapse to publisher
   indexes (`kenney.nl/assets`, `quaternius.com`); per-file provenance
   survives in `terms` + `assets/archetypes/SOURCES.md` (which remains
   authoritative). If the boss wants clickable pack URLs on screen,
   the alternative is keeping 4 rows retitled disambiguated — rejected
   here per the dedupe ask; screen shows title+licence only
   (`index.html:263–270`), so today's dupes buy nothing.
5. **Apply-time file-presence gate.** Commercial storefronts + medieval
   barn are claimed adopted in `SOURCES.md` but absent from this
   checkout and from `git ls-files` (loader silently falls back,
   `blender_scene.py:2572–2574`). Merged `terms` above therefore claim
   them only conditionally. Boss: `ls assets/archetypes` on the apply
   machine; if files are present+tracked there, strike the
   conditional clauses; if absent, keep — do not ship the claim.
6. **CI auto-regen race.** Push triggers `town-data.yml` (paths `:17`
   include `sources.json`; regen `:50`, bot commit `:59–69` with
   reset-retry `:71–98`). Applying S1+S2 locally then pushing is fine;
   pushing `sources.json` without regen lets the bot commit generated
   files — reviewable, but the boss should land the pair consciously,
   not discover a bot commit afterwards.

## 8. Proof bar (boss-applied — regen diff review)

1. Apply S0+S1 exactly (§3–§4); `python scripts/generate_credits.py`
   from repo root. Expected console: `15 sources -> CREDITS.md,
   credits.js`.
2. **Diff audit** (`git diff` — only these files may change:
   `scripts/generate_credits.py`, `data/sources.json`, `CREDITS.md`,
   `web/credits.js`):
   - `hard_rules[0]` blanket-ban text gone everywhere; new [0] +
     businesses rule present in all three files; no other rule text
     changed except [3]→AGENTS wording.
   - `updated`/MD footer `2026-12-14`; MD intro = S0 text.
   - `web/credits.js`: `user_photos` + `naip` `used:true`; Kenney/
     Quaternius each exactly once; 15 entries, 9 `used:true`
     (user_photos, lidar, naip, osm, census, kenney, quaternius,
     threejs, build_font).
   - No retained row's `license`/`url` changed (diff must be empty
     there); deleted rows' content survives inside merged `terms`.
3. **Idempotence:** run generator again → `git diff --exit-code --
   CREDITS.md web/credits.js` clean.
4. `python -m pytest tests -q` green (at minimum
   `test_sources_are_allowed_and_complete` + businesses/source tests
   `tests/test_world_data.py:17–68`; full suite per `AGENTS.md:42`).
   If S3 landed: T1/T2/T4/T5 pass.
5. **Screen check:** open credits overlay — 9 source lines, Kenney/
   Quaternius once each, Rules = 6 with reference-only [0] first
   (phone 390×844 scroll check optional, boss's device).
6. Grep proof: `just checking` → 0 hits in `CREDITS.md web/credits.js
   data/sources.json`; `No Google` → only the S0/reference-only forms.

*Skipped/not checked (light pass): no regen run, no browser/phone
screen check, no Blender rerun — by lane design. `reference/photos/`
contents unverifiable from this checkout (gitignored, absent here);
Tier B calls rest on in-repo builder attestations cited per row.
GLB-level asset provenance (which meshes/textures the shipped GLB
actually contains) not audited — evidence is code/data-record level,
which is what `used` claims. Risk the owner must know: flipping
`user_photos` credits the owner's photos on the strength of stage
docstrings + title prose, not applied records (R1) — confirm that is
the intended claim before S1; and the DEM row going honestly `false`
surfaces, but does not fix, the terrarium/town.json provenance gap
(R3).*
