# SWARM3 props.json — generation implementation spec, lamps lane (2026-12-14)

Scope: junction `rogersville-world` only, HEAD `93fc92e` (verified
`git rev-parse --short HEAD` this pass). **Design only**: no generator run, no
code edits, all diff snippets below are **proposed, not applied**. Counts were
replayed read-only from the committed `data/world/roads.json` / `town.json` at
HEAD. Builds on `SWARM3_20261214_lamps.md` (registry + rendering spec) — this
doc is only the `data/world/props.json` generation + consumer-alignment slice.
Naming collision warning: `build_stage_*_props` in Blender
(`scripts/build_in_blender.py:73-111`) are hand-built stage dressing, unrelated
to the `props` data collection below.

## Verdict

**GO, with two corrections to the inherited ~568 expectation and one boss
decision gate (S0).** The loader already anticipates the collection
(`world_data.py:28-31`) and skips it while absent (`:147-150`), so generation
needs no loader change. But replaying the rules at HEAD gives:

| Total | Arterial | +2 vintage +2 school | vs brief |
|---|---|---|---|
| Web today (replicated) | 564 | **568** | the brief's number |
| Generator rule, all-scope trunk | 479 | **483** | −85: Co. 572 substring artifact (§3) |
| Generator rule, corridor-only | 158 | **162** | repo backdrop rule (§3) |

568 is reachable only by copying the web `roadWidth` substring bug. The
generator must use `width_m >= 12` on road records (trunk only at HEAD), carry
per-record `scope`, and the S0 gate decides corridor-only (162, obeys
`town.json:31` "no props" backdrop rule) vs all-scope (483, parity with the
shipped web visual, needs a backdrop-rule carve-out for the US-72 lamp spine).

## Glossary (6)

| Term | Meaning here |
|---|---|
| Props collection | `data/world/props.json`, member of `world_data.COLLECTIONS` (`world_data.py:28-31`); v1 holds street lamps only. |
| Arm heading | The one heading definition: `arm_dir`/`heading` in the **UTM frame**, pointing from pole base toward the carriageway (over the road). Consumers derive their angle from it (§4.2). |
| Seen lamp | A lamp known to exist (Wheeler vintage ×2, HS school ×2): fixed scene-frame anchors converted to UTM at generation, `conf:"seen"`, requires a `photo` path (§4.3). |
| Scope | Per-record `corridor` \| `backdrop`, copied from its road record; the S0 policy knob consumers filter on. |
| Guard drop | An arterial station skipped because the base sits <11 m from a building footprint (§5.1); counted in generator stats, never silently merged into the expected count. |
| Lamp spine | The US-72 arterial rule output (station 14 m + 30 m steps, alternating side) — the only rule-derived lamps in v1. |

## 1. Current loader audit

| Fact | Evidence |
|---|---|
| `"props"` already in `COLLECTIONS`; `data/world/props.json` does not exist (nor do trees/driveways/lots) | `world_data.py:28-31`; `data/world/` listing this pass |
| Missing collection is skipped, present-but-broken raises; `crs` must be `EPSG:26916`/`EPSG:4326` | `world_data.py:133-163` (skip `:147-150`, crs gate `:153-154`) |
| Per-record contract enforced: `id`, `kind`, `conf ∈ CONF_LEVELS`, `src` list ⊆ `data/sources.json`, non-`unknown` needs ≥1 src, `unknown` needs `unknown` text | `world_data.py:27, 53-74` |
| Overrides apply by `props/<id>` target (first `/` partitions; ids may contain further `/` and `#`) | `world_data.py:89-110` (`:95`); repo rule `data/world/README.md:63-82` |
| Loader does **not** require `photo` on generated `seen` records — only on override items (`conf=seen` + no photo = problem). Spec adds a stricter test gate (§4.3) | `world_data.py:128-129`; `_check_record` `:70-71` |
| Point accessor exists: `record_xy()` prefers `xy`, then lat/lon, then geom centroid — spec stores `xy` and consumers must use this accessor, not hand-read `geom` | `world_data.py:168-179` |
| **No consumer exists**: `load_world` is called only by tests (`tests/test_world_data.py:123`); Blender reads `dressing.json` raw (`blender_scene.py:1013`), web reads `town.json` | grep this pass |
| Existing test auto-validates any present collection (crs + conf per record) — `props.json` is covered the moment it is committed; only businesses presence is asserted by name | `tests/test_world_data.py:118-130` |
| Promised content: "`props.json` … fences, poles + wires, mailboxes, culverts, signs, bins, lights", typical conf `measured / seen` | `data/world/README.md:58` |

## 2. Current generator audit (`scripts/build_world_data.py`)

| Fact | Evidence |
|---|---|
| `collections` dict builds only town_limits/roads/buildings/water; loop applies overrides → validates → writes compact JSON | `:863-898` |
| `props.json` explicitly listed unfilled: "filled by NAIP/lidar collectors; they stay absent (not guessed)" | `:933-935`; `build_report.json` this pass |
| Roads are the input lamps need: `width_m` + `field_conf`, `scope` corridor/backdrop ("no detail, no props" outside corridor), ids `osm/way/<id>[#k]` per clipped run | `:102-115` (widths), `:137-145` (scope/ids), `:161` |
| Width table: US-72 name → 17/12 `measured`; else `geo.road_width_for_highway` (trunk 14/12, primary 9.5/8, secondary 9.5/8, tertiary/residential 7.2/6.2, service 4.5…) | `:109-115`; `geo.py:391-402` |
| Precedent for point props in UTM: tagged OSM nodes (mailbox/hydrant/bin) in the **dressing** builder — scene-frame output, `osm/node/<id>`, stats counter | `:543-558, 761-782`; dressing bypasses `validate_collection` because scene-frame (`:900-912`) |
| Near-neighbour machinery reusable in-file: `_SegGrid` 100 m buckets + `_pt_seg`/`_seg_seg`; dressing builds building-edge grid the same way (§5.1 guard copies this) | `:492-540, 618-643` |
| Corridor geometry: `TownCorridor.contains/clip` (Census polygon + buffered roads); US-72 is **not** in the corridor road list — its corridor pieces come from the Census polygon, the rest are backdrop | `world_data.py:225-322`; `data/world/town.json:15` |
| Backdrop rule lamps would break if all-scope: "outside the corridor only … no per-building detail, no props" | `data/world/town.json:30-31`; echoed `build_world_data.py:139-141` |

Web/Blender placement today (what generation replaces — audit from
`SWARM3_20261214_lamps.md §1`, re-verified this pass):

| Fact | Evidence |
|---|---|
| Web `streetLight()`: base+pole+arm+head boxes; head colour only, no emissive/light | `web/game.js:2984-2989` |
| Web rule: station 14 m, step 30 m, `side=((along/30)\|0)%2?−1:1`, offset `width/2+1.5`, heading `atan2(-nx*side,-ny*side)`, height 6.5; runs <40 m skipped; **no building guard** | `web/game.js:3703-3730` |
| Effective web gate is width ≥12 (`plant=width<12` wins over `lit=width>=9`); width from `roadWidth()` name-substring table | `web/game.js:236-239, 2735-2739, 3704-3705` |
| Web local frame: `at()` maps local +x to `(cos ang, sin ang)` in scene metres — the formula both consumers must reproduce from `arm_dir` | `web/game.js:2858-2861` |
| Blender `build_light_pole(height=6.5)`: base+pole+arm, **no head**; placed twice at HS lot | `skate_kit.py:186-192`; `blender_scene.py:3309, 3352-3353` |
| Blender Wheeler vintage posts: 2 hardcoded scene tuples, 4 boxes, glass `Mat_Wheeler_LampGlass` (no emission) | `blender_scene.py:7833-7839, 7607` |
| OSM snapshot carries zero lamp features — arterial positions cannot be `measured` | `data/rogersville_osm.json` (per lamps.md §1.3) |

## 3. Record-count expectations by road class (replayed at HEAD, pre-guard)

Replay: per road record, length ≥40 m, stations `14, 44, 74, … < length`,
generator `width_m` (roads.json) vs web `roadWidth()` (town.json). Guard drops
unknown until S1 runs — these are upper bounds; S1 stats must print drops.

| Road class (generator records) | Width rule | Web lamps today | Generator lamps |
|---|---|---|---|
| `trunk` tier1 corridor (US-72, 6 rec, 4 780 m) | 17 m | 158 | **158** |
| `trunk` tier1 backdrop (US-72, 7 rec, 2 153 m) | 17 m | 72 | **72** |
| `trunk` tier2 backdrop (US-72, 6 rec, 7 505 m) | 12 m | 249 | **249** |
| `residential` Lauderdale Co. 572 (2 rec, 2 543 m) | 6.2 m; web name contains `"72"` → 17 m | 85 | **0** |
| `primary` tier1 (9.5 m), `secondary` (8–9.5 m) | <12 both tables | 0 | 0 |
| `tertiary`/`residential`/`unclassified` (5.8–7.2 m), `service`/`track`/`path`/`footway`/`living_street` (≤6.5 m) | <12 | 0 | 0 |
| **Arterial subtotal** | | **564** | **479 all-scope / 158 corridor-only** |
| Vintage (Wheeler, seen) + school pole (HS, seen) | fixed anchors | — | +2 +2 |
| **Total** | | **568** | **483 / 162** |

Two traps the spec must not inherit: (1) `name.indexOf('72')` matches
"Lauderdale County **572**" (`game.js:2737`) — 85 phantom lamps, and the same
bug widens Co. 572's web ribbon (separate fix, §6 S3 note); (2) web spawns
lamps on backdrop records because `export_web_town.py:94-99` exports every
road record unfiltered — shipped-visual parity vs the written backdrop rule.

## 4. Schema spec (`data/world/props.json`)

### 4.1 Document

```json
{"crs": "EPSG:26916", "built": "2026-12-12", "generator": "scripts/build_world_data.py",
 "origin": {"utm_e": 470790.79, "utm_n": 3856267.63}, "records": [ ... ]}
```

`crs`/`records` are loader-enforced (`world_data.py:153-155`); `origin` mirrors
roads.json (`build_world_data.py:869`) since coordinates are project-relative
(`geo.py:118-127`, `data/world/README.md:11-15`). **EPSG:26916 always** — never
scene metres (the dressing exception, `build_world_data.py:787`, does not apply:
props is a loader collection, and Blender converts once via `geo.utm_to_scene`,
`geo.py:150-153`).

### 4.2 Record fields

| Field | Type | Rule |
|---|---|---|
| `id` | string, required | Arterial: `lamp/<road-record-id>@<station_m>` using the **full** road record id incl. `#k` run suffix (`build_roads:145`) — station resets per run, so way-only ids would collide. Seen: stable slugs `lamp/seen/wheeler_south`, `…/wheeler_north`, `…/hs_west`, `…/hs_east`. Collection prefix in overrides: `props/lamp/…` (`world_data.py:95`). |
| `kind` | `"street_lamp"` (all v1) | Loader-required (`world_data.py:59-60`). |
| `type` | `arterial_arm` \| `vintage_post` \| `school_pole` | Consumer dispatch key (§6). |
| `xy` | `[E, N]` rounded 2 dp | UTM project metres, pole **base**. Read via `record_xy()` (`world_data.py:168-171`). |
| `heading` | rad, round 4 dp, or `null` | **Defined once**: CCW from +E (UTM east) in the UTM frame; `arm_dir = [cos, sin]`. Arterial: toward carriageway. `vintage_post`: `null` (square lantern, rotationally symmetric — Blender builds it at rot 0, `blender_scene.py:7836-7839`). |
| `arm_dir` | `[ux, uy]` round 4 dp, or `null` | Unit vector, derived from the same computation as `heading`; on mismatch `heading` wins (test asserts consistency). |
| `height_m` | number | Arterial/school 6.5 (web `:3729`, `skate_kit.py:186`); vintage 4.2 (builder stack `:7836-7839`). |
| `road` | road record id or `null` | Arterial only. |
| `side` | `1` \| `-1` \| `null` | Arterial only; `side=+1` stations 14, 74, 134… (web parity `:3714`). |
| `station_m` | int or `null` | Arterial only; arc length along its road record's geom. |
| `scope` | `corridor` \| `backdrop` | Copied from road record; seen lamps `corridor`. |
| `src` | list of source ids | Arterial `["osm"]`; seen `["user_photos"]` (§4.3). |
| `conf` | AGENTS vocab | Arterial **`estimated`** (rule-derived from OSM road; no lamp source exists). Seen lamps **`seen`**. Never `measured` in v1. |
| `photo` | path string, seen only | Required by spec test (§4.3), mirroring override rule (`world_data.py:128-129`). |
| `field_conf` | object, optional | e.g. `{"height_m": "estimated"}` on arterial (6.5 is kit/web convention, not read from imagery) — roads.json precedent `:161`. |

Consumer angle derivation (the only sanctioned conversion): transform base
and base+1 m·`arm_dir` UTM→scene (`geo.utm_to_scene`), then
`ang = atan2(scene_dy, scene_dx)`; web passes it to `streetLight(…, ang, …)`
(`at()` local +x, `game.js:2858-2861`), Blender uses it as `rot_z`
(`skate_kit` arm is local +x, `_place_prop` `blender_scene.py:3319-3325`).
Measured frame skew at HEAD: UTM heading vs scene angle differ ≈0.002 rad —
small, but the two-point transform is exact and removes the mirror-risk class
entirely. Head world offset for pools (lamps.md §2.3) = base + 1.1 m·`arm_dir`
at `height_m − 0.27` (web head box, `game.js:2988`).

### 4.3 Source/confidence per AGENTS vocab

Vocabulary (`data/world/README.md:35-44`, `world_data.py:27`): `measured` /
`seen` / `estimated` / `unknown`; never upgrade an estimate by repetition.

- **Arterial = `estimated`, `src:["osm"]`.** Position derives from the OSM road
  record it hangs on (width for US-72 itself is `measured`, `field_conf` on the
  road, `:113-114,161`); lamp existence/spacing is a placement rule, not an OSM
  lamp feature (none exist in the snapshot). Not `naip`: spacing was not read
  from imagery.
- **Wheeler + HS = `seen`, `src:["user_photos"]`, `photo:"reference/photos/…"`**
  naming the author's photo evidencing each post. Caveat (risk R4): the Blender
  anchors are SV-derived hero constants (`blender_scene.py:7833`); SV is
  reference-only under AGENTS, so `seen` stands only if the local names an
  author photo per record. If none exists, downgrade that record to
  `estimated` with `src:["osm"]` replaced by `[]`+`unknown` text (GLB-authored
  precedent, `build_world_data.py:432-436`) — generator S1 must fail its test
  until S0 names the photos. Never cite a source id absent from
  `data/sources.json` (`osm`, `user_photos` both present).

### 4.4 Example records (coordinates computed at HEAD, not invented)

Arterial, first corridor station pair on `osm/way/7778466` (US-72, 17 m):

```json
{"id": "lamp/osm/way/7778466@14", "kind": "street_lamp", "type": "arterial_arm",
 "xy": [5556.91, -3730.96], "heading": 1.2510, "arm_dir": [0.3144, 0.9493],
 "height_m": 6.5, "road": "osm/way/7778466", "side": 1, "station_m": 14,
 "scope": "corridor", "src": ["osm"], "conf": "estimated",
 "field_conf": {"height_m": "estimated"}}
{"id": "lamp/osm/way/7778466@44", "kind": "street_lamp", "type": "arterial_arm",
 "xy": [5534.71, -3702.54], "heading": -1.8906, "arm_dir": [-0.3144, -0.9493],
 "height_m": 6.5, "road": "osm/way/7778466", "side": -1, "station_m": 44,
 "scope": "corridor", "src": ["osm"], "conf": "estimated",
 "field_conf": {"height_m": "estimated"}}
```

Seen vintage, Wheeler south post (scene anchor `(2300, −2548)`,
`blender_scene.py:7834`, converted via `geo.scene_to_utm` `geo.py:144-147`):

```json
{"id": "lamp/seen/wheeler_south", "kind": "street_lamp", "type": "vintage_post",
 "xy": [2294.10, -2562.41], "heading": null, "arm_dir": null, "height_m": 4.2,
 "road": null, "side": null, "station_m": null, "scope": "corridor",
 "src": ["user_photos"], "conf": "seen",
 "photo": "reference/photos/<S0 names the real file>"}
```

Seen school pole, HS west (scene `(2425, −2250)`, `rot_z=0` →
`blender_scene.py:3352`): `xy:[2420.09,-2263.92]`, `heading:-0.0029`,
`arm_dir:[1.0,-0.0029]`, `height_m:6.5`, `type:"school_pole"`, conf/src/photo as
above. HS east: `xy:[2490.31,-2213.98]`, `heading:3.1387`. Wheeler north:
`xy:[2281.21,-2519.25]`, vintage fields as south.

## 5. Generator design (`scripts/build_world_data.py`, proposed diff — NOT applied)

Insert `build_props()` after `build_water` (`:444-469`), call it **after** the
collections loop (post-override roads/buildings, dressing-shaped insertion
`:900-912`), apply props overrides + `validate_collection` explicitly, write
compact JSON, fold count into `build_report` and remove `"props.json"` from
`unfilled` (`:933-935`).

```python
# --- street lamps (data/world/props.json, EPSG:26916) -----------------------
LAMP_WIDTH_MIN = 12.0      # trunk-class only at HEAD; web effective gate game.js:3704
LAMP_FIRST_M, LAMP_STEP_M, LAMP_MIN_RUN_M = 14.0, 30.0, 40.0   # game.js:3703,3706
LAMP_OFFSET_EXTRA_M, LAMP_GUARD_M = 1.5, 11.0                  # game.js:3727; AGENTS guard

# Seen anchors: scene-frame (x, y, rot_z|None) as authored today; converted to
# UTM here so no consumer ever hand-copies legacy numbers. rot_z is the Blender
# placement (blender_scene.py:3352-3353); vintage posts are rotationally symmetric.
SEEN_LAMPS = (
    # (slug, type, scene_x, scene_y, rot_z, height_m, photo)  photo named in S0
    ("wheeler_south", "vintage_post", 2300.0, -2548.0, None, 4.2, PHOTO_WHEELER_S),
    ("wheeler_north", "vintage_post", 2287.0, -2505.0, None, 4.2, PHOTO_WHEELER_N),
    ("hs_west", "school_pole", 2425.0, -2250.0, 0.0, 6.5, PHOTO_HS_W),
    ("hs_east", "school_pole", 2495.0, -2200.0, math.pi, 6.5, PHOTO_HS_E),
)

def build_props(road_records, building_records, stats) -> list[dict]:
    """Lamp spine + seen anchors in UTM project metres. One placement rule,
    consumed by both builders (no rule copies in web/Blender after S3/S4)."""
    grid = _SegGrid()  # building-edge guard, dressing pattern :620-631
    for rec in building_records:
        ring = [tuple(p) for p in rec["geom"]]
        for a, b in zip(ring, ring[1:]):
            grid.add(a, b, rec["id"])
    records = []
    for rec in road_records:  # post-override records, cf. dressing call :907-909
        if float(rec.get("width_m") or 0) < LAMP_WIDTH_MIN:
            stats[f"arterial_skip_width_{rec.get('highway')}"] += 1
            continue
        pts = [tuple(p) for p in rec["geom"]]
        lengths, total = [], 0.0
        for a, b in zip(pts, pts[1:]):
            total += math.hypot(b[0]-a[0], b[1]-a[1]); lengths.append(total)
        if total < LAMP_MIN_RUN_M:
            stats["arterial_skip_short_run"] += 1
            continue
        off = float(rec["width_m"]) / 2 + LAMP_OFFSET_EXTRA_M
        station = LAMP_FIRST_M
        while station < total:  # arc-length walk, pointAt parity game.js:3707
            (cx, cy), (dx, dy) = _point_at(pts, lengths, station)  # seg dir unit
            nx, ny = -dy, dx
            side = 1 if int(station // LAMP_STEP_M) % 2 == 0 else -1  # :3714
            bx, by = cx + nx*off*side, cy + ny*off*side
            if _grid_min_dist(grid, bx, by) < LAMP_GUARD_M:  # new guard, §6 S1
                stats["lamps_guard_dropped"] += 1; station += LAMP_STEP_M; continue
            ux, uy = -nx*side, -ny*side  # arm points over the carriageway
            records.append({
                "id": f"lamp/{rec['id']}@{int(station)}", "kind": "street_lamp",
                "type": "arterial_arm", "xy": [round(bx, 2), round(by, 2)],
                "heading": round(math.atan2(uy, ux), 4),
                "arm_dir": [round(ux, 4), round(uy, 4)], "height_m": 6.5,
                "road": rec["id"], "side": side, "station_m": int(station),
                "scope": rec.get("scope") or "corridor",
                "src": ["osm"], "conf": "estimated",
                "field_conf": {"height_m": "estimated"}})
            stats[f"arterial_{rec.get('scope')}"] += 1
            station += LAMP_STEP_M
    for slug, typ, sx, sy, rot, height, photo in SEEN_LAMPS:
        bx, by = geo.scene_to_utm(sx, sy)
        arm = None
        if rot is not None:  # scene arm (cos,sin) -> UTM vector, two-point transform
            hx, hy = geo.scene_to_utm(sx + math.cos(rot), sy + math.sin(rot))
            vx, vy = hx-bx, hy-by; n = math.hypot(vx, vy); arm = [round(vx/n, 4), round(vy/n, 4)]
        records.append({
            "id": f"lamp/seen/{slug}", "kind": "street_lamp", "type": typ,
            "xy": [round(bx, 2), round(by, 2)],
            "heading": round(math.atan2(arm[1], arm[0]), 4) if arm else None,
            "arm_dir": arm, "height_m": height, "road": None, "side": None,
            "station_m": None, "scope": "corridor",
            "src": ["user_photos"], "conf": "seen", "photo": photo})
        stats[f"seen_{typ}"] += 1
    records.sort(key=lambda r: r["id"])
    return records
```

Main wiring (proposed, after the collections loop `:891-898`, beside dressing):

```python
    props_records, missing = wd.apply_overrides(
        build_props(collections["roads"]["records"],
                    collections["buildings"]["records"], props_stats),
        items, "props")                      # items loaded :887
    props_doc = {"crs": geo.PROJECT_CRS, "built": BUILT, "generator": GENERATOR,
                 "origin": {"utm_e": geo.PROJECT_ORIGIN_UTM[0],
                            "utm_n": geo.PROJECT_ORIGIN_UTM[1]},
                 "records": props_records}
    wd.validate_collection(props_doc, "props", source_ids)
    (out / "props.json").write_text(json.dumps(props_doc, separators=(",", ":")), encoding="utf-8")
    print("props:", dict(sorted(props_stats.items())))
```

Plus: report `counts["props"]` (`:928-929`) and delete `"props.json"` from
`unfilled` (`:933`) with note text updated (`:934-935`). Helpers `_point_at` /
`_grid_min_dist` wrap existing `_pt_seg`/`_seg_seg`/`_SegGrid` (`:492-540`) —
no new index code. Determinism: records sorted by id (dressing pattern `:784`),
2 dp rounding like other collections.

## 6. Consumer alignment (proposed diffs — NOT applied)

### 6.1 `scripts/export_web_town.py` → `town.json["lamps"]`

Reuse `_world_records` (`:66-70`) + `_scene_geom` (`:73-75`); emit inside the
`from_world` branch (`:93-114`), add key to payload (`:148-151`) and count to
the print (`:173-174`). Absent `props.json` ⇒ `lamps: []` (legacy town.json
tolerated by `data.lamps || []` in S3). Policy knob: `LAMP_SCOPES` (S0) filters
`scope` here — the single place the corridor/backdrop decision takes effect
for web parity.

```python
    world_props = _world_records(ROOT, "props")
    ...
    lamps = []
    for record in world_props or []:
        if record.get("scope") not in LAMP_SCOPES: continue
        (sx, sy), = _scene_geom([record["xy"]])
        heading_scene = None
        if record.get("arm_dir"):
            (tx, ty), = _scene_geom([[record["xy"][0] + record["arm_dir"][0],
                                      record["xy"][1] + record["arm_dir"][1]]])
            heading_scene = round(math.atan2(ty - sy, tx - sx), 4)
        lamps.append({"id": record["id"], "type": record["type"],
                      "pts": _round_pts([(sx, sy)])[0], "heading": heading_scene,
                      "height_m": record["height_m"]})
    payload = {..., "lamps": lamps, ...}
```

### 6.2 Web loader/builder (`web/game.js`)

`town.json` already fetched whole (`:6960-6969`) and passed to `buildWorld` —
no loader change, just consume `data.lamps`. Delete the inline `lit` placement
(`:3726-3730`); trees loop (`plant` branch `:3716-3725`) untouched. Rendering
(heads split/emissive/pools) is lamps.md S-slice; generation slice only swaps
the placement source and dispatches by `type` (vintage needs its lantern
builder — `streetLight` always draws an arm):

```js
  // lamps: registry from town.json (props.json), one generator rule.
  // No procedural fallback: a missing/empty list means no lamps, by design.
  for (const l of data.lamps || []) {
    if (l.type === 'vintage_post') vintageLight(props, l.pts[0], l.pts[1], l.height_m);
    else streetLight(props, l.pts[0], l.pts[1], l.heading || 0, l.height_m);
  }
```

Note (separate bug, not this slice): `roadWidth()` substring `'72'` (`:2737`)
also widens Co. 572's ribbon web-side; fix with a word-boundary match when
touched, but generator widths must never copy it.

### 6.3 Blender consumer (new stage, loader-aligned)

No Blender code reads `load_world` today (dressing reads raw scene-frame JSON,
`blender_scene.py:1013`). Props is a UTM loader collection, so the stage loads
through `world_data` (validation + overrides included) — the dressing bypass
(`build_world_data.py:900-901`) is the documented exception, not the pattern:

```python
def build_stage_props(project_root: Path) -> dict[str, int]:
    """Street lamps from data/world/props.json (loader: validate+overrides)."""
    from . import world_data as wd
    doc = wd.load_world(project_root, names=("props",))["props"]
    placed = {"arterial_arm": 0, "vintage_post": 0, "school_pole": 0}
    for rec in doc["records"]:
        x, y = geo.utm_to_scene(*wd.record_xy(rec))
        rot = 0.0
        if rec.get("arm_dir"):
            tx, ty = geo.utm_to_scene(rec["xy"][0] + rec["arm_dir"][0],
                                      rec["xy"][1] + rec["arm_dir"][1])
            rot = math.atan2(ty - y, tx - x)
        _place_lamp(rec["type"], x, y, rot, rec["height_m"])  # dispatch below
        placed[rec["type"]] += 1
    return placed
```

Dispatch owners: `arterial_arm`/`school_pole` → existing template
`Prop_LightPole` (`blender_scene.py:3309`) placed at `(x, y, sampler z, rot)`,
after `build_light_pole` gains its missing head box in a shared lamp-glass
material (`skate_kit.py:186-192`; lamps.md §2.4); `vintage_post` → generalize
the 4-box builder (`blender_scene.py:7836-7839`) behind `height_m`. Register
after dressing in `run_all` (`scripts/build_in_blender.py:69`, return dict
`:100-101` pattern), and **delete** the hardcoded Wheeler tuples (`:7834`) and
HS placements (`:3352-3353`) in the same slice — no fallback copies (one
generator, two readers). Tri cost is trivial at 483 records and needs no cap
analogue to dressing's (`blender_scene.py:1605`), but arterial poles entering
the GLB for the first time is a deliberate visual change: render-checked in S4.

### 6.4 CI commit gap (dressing precedent) — `.github/workflows/town-data.yml`

Same proven bug as dressing: generator outputs tracked in git but absent from
both `git add` lists, so `git diff --cached --quiet` cannot see drift
(`town-data.yml:59-66`). Fix both lists in one edit (`:59-62` and retry loop
`:88-91`); triggers already cover the generator (`:21,24`):

```yaml
          git add town.json web/photo_spots.js web/credits.js web/businesses.js CREDITS.md \
                  data/world/roads.json data/world/buildings.json \
                  data/world/water.json data/world/town_limits.json \
                  data/world/build_report.json \
                  data/world/dressing.json data/world/props.json
```

First bot commit will diff on both files — that reviewed diff is the gap
closing, not breakage (precedent: SWARM3 ci/pipeline reports). Optional S5:
add a `--props` schema/count check to `tools/verify_rebuild.py` beside the
dressing check (`:14,36-37` pattern).

## 7. Top risks

| # | Risk | Mitigation in spec |
|---|---|---|
| R1 | **Count/scope contract wrong**: 568 needs the Co. 572 bug + backdrop lamps; corridor law says no backdrop props (`town.json:31`) | §3 replay table is the contract; S0 boss gate picks scope policy; records carry `scope` so policy is data, not code |
| R2 | **Heading/frame mirror**: UTM↔scene skew or sign flip puts arms over the wrong carriageway side | `arm_dir` defined once in UTM (§4.2); both consumers use the two-point transform; §8 shoots stations 14 vs 44 from both headings |
| R3 | **Guard drops shrink the spine unevenly**: US-72 frontage is built out — 11 m guard (web trees use it, `game.js:3720,2646-2650`; lamps today have none) may drop many arterial lamps | `lamps_guard_dropped` stat printed (§5); proof bar compares pre/post guard counts and shots the worst frontage stretch before accepting the guard radius |
| R4 | **False `seen`**: Wheeler/HS anchors are SV-era constants; loader alone won't catch a `seen` claim with no author photo | S0 names a `photo` per seen record; new test asserts `conf=seen ⇒ photo` (stricter than loader `:70-71`); fallback is honest `unknown`+text (§4.3) |
| R5 | **CI invisibility**: `props.json` generated but never committed (dressing precedent) → Blender lane reads a stale/absent file, drift undetectable | §6.4 both `git add` lists + first-CI diff review in proof bar |
| R6 | **Transition divergence**: until S3/S4 land, web deleted-rule lamps and Blender hardcoded poles disagree with the registry (GLB mode hides procedural heads, lamps.md §1.4) | Slice order §8: S1–S3 land together; doc'd interim state, no fallback copies kept |
| R7 | **Run-boundary clustering**: stations reset per clipped `#k` run (`build_roads:145`), so lamp spacing breaks at corridor-boundary pieces exactly as web does today | Parity is intentional (web resets per town road too); ids carry `#k` so overrides stay unambiguous; noted, not "fixed" silently |

## 8. Slice order

| Slice | Work | Exit evidence |
|---|---|---|
| **S0 decision + evidence** (boss/local) | Pick scope policy (all-scope + backdrop carve-out vs corridor-only); name `photo` for the 4 seen lamps or accept downgrades | Decision recorded; `SEEN_LAMPS` photos real files |
| **S1 generator** | `build_props` + wiring (§5), `unfilled` cleanup, unit tests: loader-validates props; arterial conf all `estimated`; seen ⇒ `photo`; `arm_dir`≡`heading` consistency; unique ids; every arterial joins a `width_m>=12` road; zero Co. 572 lamps; counts by scope printed | `props.json` written, stats incl. guard drops; counts match §3 minus drops, explained |
| **S2 export + CI** | `town.json["lamps"]` (§6.1) with `LAMP_SCOPES`; `town-data.yml` both `git add` lists incl. dressing+props (§6.4) | town.json lamp count == props count under policy; grep both lists |
| **S3 web consumer** | Delete `lit` branch, consume `data.lamps`, vintage dispatch (§6.2); heads/pools rendering per lamps.md S (separate lane) | Web lamp count printed == registry; no lamps when list empty (no fallback) |
| **S4 Blender consumer** | `build_stage_props` (§6.3) + `build_light_pole` head + vintage generalization; delete `:7834` tuples and `:3352-3353` placements; register stage | One serialized rebuild; stage return counts == registry by type |
| **S5 proof + CI land** | §9 bar; review first bot commit diff (`dressing.json` + `props.json` appearing) | All §9 items signed |

## 9. Proof bar (all required before "done")

**Data (S1/S2):**
1. Generator stats printed: arterial by scope, seen by type, `lamps_guard_dropped`
   — arterial corridor/backdrop within §3 replay (158/321 all-scope pre-guard)
   minus exactly the reported guard drops; total stated against the S0 policy
   (483 or 162 − drops), never silently "≈568".
2. `pytest tests/test_world_data.py` passes (loader validates props,
   `test_world_data.py:118-130`) plus the new props-specific tests (§8 S1).
3. `town.json` `lamps` length == policy-filtered props count; spot-check the
   §4.4 records round-trip (station 14/44 xy, opposite sides, headings differ
   by ≈π).

**Web (S3):** registry count logged at build == `town.lamps` length; US-72
shots from both directions show alternating sides correct (mirror = fail, R2);
Wheeler spot 10 shows 2 vintage lanterns (dispatch works, no arm boxes); GLB
on/off both shot (lamps.md §5.3 asymmetry documented until S4).

**Blender (S4):** one serialized rebuild; stage return
`{arterial_arm, vintage_post:2, school_pole:2}` == registry counts; renders:
US-72 stretch (poles + heads present, arms over carriageway) and Wheeler
sidewalk (2 vintage posts at the §4.4 positions), compared at photo spots.

**CI (S5):** bot commit's `git show --stat` includes `data/world/props.json`
(and the long-missing `dressing.json`); both `git add` lists grepped ⊇ outputs;
first-run diff reviewed for count sanity before merge.

> Skipped: generator run, browser, Blender (brief: design lane, read-only,
> diffs not applied). All counts/coords above are replayed/computed from
> committed data at `93fc92e` (`roads.json`/`town.json` widths and lengths;
> `geo.scene_to_utm` conversions of the four seen anchors). Risk the
> implementer must know: guard-drop volume (R3) and the S0 scope call (R1)
> can each move the shipped count by hundreds — neither is settled by this
> spec, both are made explicit and measurable by S1's stats.
