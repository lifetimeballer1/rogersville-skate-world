# SWARM3 2026-12-14 — Junction clearing: implementation spec for Blender builders (cloud/light)

Scope: **exact builder changes** to generalise the one junction-aware guard
(`_dt_clear`, downtown only) into per-arm sight-leg triangles town-wide, in
the Blender builder only. Diagnosis is the sightlines lane
(`SWARM3_20261214_sightlines.md`); junction inventory/denominator is the
junctions lane (`SWARM3_20261214_junctions.md`). No Blender, render, or code
edits; diff snippets below are **design, NOT applied**. Line refs are
`src/rogersville_world/blender_scene.py` unless named (HEAD `80d325f`).

## Verdict

**SPEC READY; build in S→M→L order.** S/M need no new map data: every stage
already loads `osm["roads"]` via `_load_project_data` (`:683-686`), road
classes/widths already exist (`geo.py:391-402`), and the triangle test is
~30 pure lines. Put the junction graph + triangle math in `geo.py` (pure,
pytest-able without Blender, importable by an offline audit script —
`blender_scene.py` imports `bpy` at `:18`, so nothing there can be unit
tested headless). One load-bearing plumbing gap blocks only L (building
trims): Blender reads the snapshot `data/rogersville_osm.json`, which
`scripts/fetch_map_data.py:242` overwrites from raw OSM and never applies
`overrides.json` — so a canonical-data trim does not reach Blender until
that writer learns to apply it (see §Corner trims).

## Glossary (6)

- **Junction graph (Blender)** — scene-frame junction nodes + arms derived
  from `osm["roads"]` by `geo.junction_graph` (§Data). The builders'
  denominator; may drift slightly from the traffic graph's 408 nodes.
- **Sight leg** — clear distance along a cross arm, measured from that
  arm's stop line; class-scaled (15–45 m, §Radii), never a fixed offset.
- **Sight triangle** — per ordered arm pair (i→k): eye/stop point on i,
  stop point and far sight point on k; the corner-quadrant area between
  them that must stay clear of occluders.
- **Clearing circle** — the existing `_dt_clear` proxy (radius from
  junction centre). Retained in S as broadphase/fallback; replaced by the
  triangle in M (circles over-clear behind the waiting driver,
  under-clear down a trunk cross arm).
- **Crown expansion r** — radius a point test grows by per occluder kind
  (tree crown, canopy half-extent, fence segment, pole 0); the guard tests
  the occluder's *body*, not its trunk point.
- **Corner trim** — a measured cut of one building corner along a sight
  triangle hypotenuse, carried as a `geom` override (§Corner trims);
  report-only until L plumbing lands.

## Data needed (junction nodes/arms from town data)

No new data files for S/M. One pure helper in `geo.py`, fed the same
records every stage already loads:

| Junction-graph field | Source (existing) |
|---|---|
| Road polylines, scene frame | `osm["roads"]`: `id`, `name`, `highway`, `coords` (lat/lon) → `latlon_to_meters(c, osm["origin"])`, pattern at `:2362` |
| Arm width / class | `road_width_for_highway(highway, classify_road_tier(...))` (`geo.py:391-402`), pattern at `:2365-2366` |
| Centre | mean of coincident vertices in the cluster (pattern `:10065`) |
| Arms | per incident road at the junction vertex: unit vector **away** from centre to neighbour vertex, `terminus` if vertex is polyline end (pattern `:10076-10083`, generalised) |
| Junction class | max arm highway class; `trunk` if any arm width > 9.5 m (existing stop-line rule, `:10098`) |
| Stop distance | 13.5 m if trunk else 8.0 m, per junction (`:10098`) |

Clustering rules (the exactness that matters):

1. Cluster vertices from **different** road ids within 2 m (traffic-graph
   snap). Same-road vertex pairs are bends, not junctions.
2. Require ≥3 arm stubs after merging opposite stubs of a pass-through
   road; a 2-stub cluster is a bend — drop it.
3. Dedupe clusters <25 m apart, merging arm lists (rule exists at
   `:10066`); this also fuses the divided-US-72 carriageway pairs
   (~22–26 m centres, `:106-122`) into single trunk junctions.
4. Fallback for mid-segment crossings with no shared vertex: segment
   intersection via `geo._seg_intersection_point` (`geo.py:427`, already
   in the module) between roads whose endpoints are not clustered. Needed
   rarely (OSM nodes are usually shared); if V7 shows this misses a named
   hero junction, extend here, not at call sites.
5. Cache like `_ROAD_EDGE_CACHE` (`:2349`, keyed `id(osm)`); broadphase
   grid cell 60 m (max reach = trunk leg 45 + stop 13.5 = 58.5 m) so the
   per-candidate test touches ≤ a few junctions. `_road_edge_dist`
   (`:2352-2377`) stays **unchanged** — perpendicular semantics, 11
   callers, do not overload it.

Output per junction: `(cx, cy, arms=[(ux, uy, highway, width_m, road_id,
terminus), ...], stop_d, legs_per_arm)`. Point test per ordered pair
(i≠k): triangle `(C+u_i·stop_d, C+u_k·stop_d, C+u_k·(stop_d+leg_k))`,
expanded by the caller's `r`. ~408 expected; V7 compares denominators and
reports drift instead of hiding it.

## Radii per road class (proposals to tune at the proof bar)

Sightlines-lane numbers, keyed to widths already in code
(`geo.py:391-402`) and traffic cruise 7–12 m/s. Legs are by the **cross
arm's** class (the arm being sighted along); the circle is by the
junction's max arm class.

| Arm / junction class | Sight leg (from stop line) | Clearing circle (S fallback) |
|---|---|---|
| service / track / path / footway | 15 m | 12 m (today's `_dt_clear` value) |
| residential / tertiary | 20 m | 15 m |
| secondary | 30 m | 20 m |
| primary | 35 m | 20 m |
| trunk / US-72 | 45 m | 25 m (30 m at divided merge/kink) |

## Per-loop change table

One new guard everywhere: `if not sight_clear(graph, x, y, r): continue`
(+ counter), inserted **after** each loop's existing guards so pano/median/
entrance behaviour is unchanged. No loop's spacing, phase, or cap changes.

| # | Loop / stage | file:line | Change | Test shape (r / segment) |
|---|---|---|---|---|
| 1 | Shared helpers (new) | `geo.py` (near `:427`); cache beside `:2349` | Add `junction_graph(osm)`, `sight_clear(...)`, `segment_sight_clear(...)`; Blender-side cached accessor next to `_road_edge_dist` (`:2352`) | — |
| 2 | Tier2 trees | loop `:3693-3782`, insert after `:3734` | Sight check before species swaps (`:3735`); delete AF-035 hand nudge (`:3719-3720`) — the rule must clear that corner (V5 regression) | point + crown r (source-buffer bbox × `sc`; `sc` computed `:3767`, hoist above insert) |
| 3 | Tier2 canopy patches | `:3791-3821`, insert after `:3813` | Reject patch if centre or any scaled-footprint corner (`_csc` `:3803`, half-extents `:3810`) is in a triangle | 4 corners + centre, r=0 |
| 4 | Lakeside canopy masses | `:3824-3837` | Same corner test (broadphase skips almost all — far south of any junction) | 4 corners + centre |
| 5 | Hero lot `tree_jobs` ×6 (1205/1295/infill/TL-east/TL-south/TL-remaining) | `:4141, 4490, 4780, 4986, 5682, 6090` | One-liner after each `_road_edge_dist < 8.0` check | point + crown r from `tscale[0]` × proto bbox |
| 6 | Downtown trees (generated + explicit + TLBend) | generated append `:10631-10632`; placement loop `:10674` | **Single choke point**: check in the final loop `:10674` only (covers explicit appends `:10639-10668` and `_tlb_tree_jobs` `:10670`); do not also patch `:10631`. Slice-7 road-guard exemption (`:10674` comment) stays for roads, **not** for junctions | point + crown r from `tscale[0]` × `t_obj` bbox |
| 7 | Imported trees `_place_tree`, `_us72_tree` | `:6499-6503`, `:7526-7530` | Sight check after edge guard; explicit coord lists (`:6553-6609`, `:7563-7586`) drop with no backfill | point + r = 2.0·`scale` (proposal; FBX crown unmeasured pre-import — tune at V1/V4) |
| 8 | SWWest trees `_sw_tree` | `:11682-11700` | Check inside `_sw_tree` before copy (this helper currently has **no** road guard at all — only a pano species swap `:11683`) | point + crown r from `tscale[0]` |
| 9 | JimmySims `_jt_ok` | `:14798-14810` | Add sight term to the guard (callers unchanged) | point + crown r (pass `tscale` or fixed per-row r) |
| 10 | US72Tails `_ut_ok` | `:15729-15747` | Add sight term after building check (`:15744`) | point + crown r |
| 11 | LeeMid `_lm_ok`, `_lm_bush_ok` | `:18273-18285`, `:18289-18305` | Add sight term to **both** (bushes are ped-height occluders, not exempt) | point + crown r |
| 12 | Downtown props+poles `_dt_clear` | def `:10086-10089`; uses `:10150` (mailbox), `:10162` (trash), `:10171` (hydrant), `:10216` (poles 14 m) | Replace circle half with `sight_clear`, keep `_dt_in_bldg` half; retire `junc_r`. Keep `_dt_junctions` detection (`:10027-10084`) — it still drives junction **markings** (`:10094-10118`, hero-skip `:10046-10047` unchanged); only `_dt_clear` stops using it | point, r=0 all four (pole=prop triangle; hydrants/mailboxes are sub-eye-height but ped-height — kept in test) |
| 13 | TL streetscape poles | `:6191-6215`, insert after `:6208` | Sight check; existing >70 m wire-gap rule (`:6217`) drops wires across the gap automatically | point, r=0 |
| 14 | TL streetscape fences | `:6227-6263` | Segment test prev→cur per post step; on hit set `prev=None` and skip (existing entrance pattern `:6248-6251`) | segment vs triangle (`geo._segments_intersect` `geo.py:405` + endpoint tests) |
| 15 | Lot1205 poles | `:4055-4071`, insert before `:4066` | Sight check **plus** wire-gap skip >45 m in `:4072-4076` (this loop has no gap rule today — a rejected pole would otherwise leave one long wire over the junction) | point, r=0 |
| 16 | US-72 hero poles | `:7279-7309`, insert after `:7292` (median/AF-035/pano checks stay) | Sight check before building check (`:7293`) | point, r=0 |
| 17 | Wheeler hero poles | hand loop `:7861-7866` | Sight check per station (range y −2620…−2470 is far south of Wheeler×US-72; only unnamed Wheeler junctions in-range can reject) | point, r=0 |
| 18 | Dressing fences | `build_stage_dressing` `:1522+` (`_dressing_driveways` `:1561`) | Segment test per fence run; skip crossing segments, count skips in stage stats | segment vs triangle |
| 19 | Hand-placed hero props (Bank×Lee poles/signs ~`:8379,8502`; TL junction signs `:6348-6349`; `_sv_fence_run` `:8337`) | scattered fixed coords | **Audit-only in M** — no refactor of set-piece code; L dump lists any in a triangle, fixed by coordinate edit + comment like AF-035's predecessors | listed, not guarded |
| 20 | Buildings Tier1/Tier2 | `:3093-3125`, `:3580-3634` | M: report-only — flag OBB (`_obb_corners` `:2187`) corners inside triangles, count in return dict, draw unchanged. L: trims (§below). PULL ids (`:2131,3096,3594`) flagged on the **pulled** box | OBB corners, r=0 |

Counters: every touched stage adds `"junction_rejects": n` to its existing
return dict (pattern: Tier2 `:3842-3849`, downtown `:10694-10706`); fence
and pole stages count segment/station rejects under the same key. This is
the V7 delta evidence — no silent stripping.

### Diff snippets (NOT applied — design only)

```python
# geo.py — pure helpers (sketch)
def sight_clear(graph, x, y, r=0.0):
    for (cx, cy, arms, stop_d) in graph.nearby(x, y):          # 60 m grid
        for i, (uxi, ...) in enumerate(arms):
            for k, (uxk, uyk, legk, ...) in enumerate(arms):
                if i == k: continue
                A = (cx + uxi*stop_d, cy + uyi*stop_d)
                B = (cx + uxk*stop_d, cy + uyk*stop_d)
                D = (cx + uxk*(stop_d+legk), cy + uyk*(stop_d+legk))
                if point_in_triangle_expanded(x, y, A, B, D, r):
                    return False
    return True
```

```python
# blender_scene.py Tier2 trees, after :3734 (sketch)
_jt2_rejects = 0
...
if not sight_clear(_junction_graph(osm), ox, oy, _crown_r):
    _jt2_rejects += 1
    continue
# AF-035 nudge at :3719-3720 deleted in M (V5 proves the rule)
```

```python
# blender_scene.py _dt_clear, replacing :10086-10089 (sketch)
def _dt_clear(x_, y_, junc_r=None):  # junc_r retired; kept arg unused one round
    return not _dt_in_bldg(x_, y_) and sight_clear(_junction_graph(osm), x_, y_)
```

## Corner trims for buildings (L only)

- **Schema** (canonical data, hand-pasted after human review):
  `{"target": "buildings/osm/way/<id>", "field": "geom", "value": [[x,y],…],
  "src": ["osm"], "conf": "estimated", "why": "corner cut by sight triangle
  at junction (<x>,<y>), leg <L>; SWARM3 clearing audit"}` in
  `data/world/overrides.json` (only hand-edited file,
  `data/world/README.md:65`; applied by `world_data.apply_overrides`
  `world_data.py:105-106`; geom is UTM project frame, `:13-14`).
- **Compute**: offline audit script (new, L) clips the footprint polygon
  by the triangle hypotenuse half-plane and emits the override JSON for
  review — never auto-applied. Clipping the *polygon* (not the OBB chamfer
  param, `_add_chamfer_box` `:2699`, which cuts all corners and would
  leave gable/flat roof slabs `:2753-2757` floating over a wall cut) keeps
  Tier1, Tier2, and overlay masses consistent because all re-derive
  `_footprint_box_params` (`:2097`) from the clipped polygon.
- **Plumbing gap (must fix in L, in this order)**: (1) add
  `geo.meters_to_latlon` (inverse of `geo.py:26`); (2) in
  `scripts/fetch_map_data.py` `main()` (`:241-242`), after fetch and
  before write, apply `geom` overrides from `load_world(...)["buildings"]`
  records, matched by way id, converted UTM→latlon into the snapshot.
  Until then trims are report-only in Blender — **never hand-edit the
  snapshot** (next fetch overwrites it, `:242`).
- **PULL conflict**: pulled downtown ids sit 6.55 m from the Co.91
  centreline (`_sidewalk_pull` `:2136`); if a pulled id is flagged, the
  trim wins and that id leaves `PULL_TO_SIDEWALK_IDS` handling for the
  trimmed corner (mass/overlay sync comment `:2249-2250` must hold —
  apply the flag inside `_drawn_boxes` `:2228` consumers, not at one site).

## Expected placement-count deltas (reasons only — no counts invented)

| Loop | Expected delta direction | Reason (mechanism in code) |
|---|---|---|
| Tier2 trees (`:3693`) | ≈0 if the 1000-cap (`:3779-3782`) binds, else down by rejects | Rejected candidates are skipped and later roads backfill to the cap; composition shifts even when the total does not |
| Tier2 canopy (`:3791`) | Down, few patches but large area each | Whole-patch reject on any corner hit (`_csc` up to 4× `:3803`) |
| Hero `tree_jobs` ×6 (`:4141…`) | Down by rejects | Fixed lists, no backfill stations |
| Downtown trees (`:10674`) | Down 1:1 with rejects | Final-loop check over fixed/generated jobs; generated row rejections are not re-stationed |
| Imported trees (`:6499,:7526`) | Down by explicit-coord rejects | Fixed coords, no backfill |
| `_sw_tree/_jt_ok/_ut_ok/_lm_ok` rows | Down by rejects; pairwise lists shrink | Guard-level reject before `_accepted.append` |
| Poles (TL/US-72/downtown/lot1205) | Down by corner stations; **wires down more than poles** | Gap rules drop wire spans across rejected stations (TL `:6217`; downtown zip-pairs `:10234`) |
| Fences (TL `:6227`, dressing `:1522`) | Posts roughly unchanged; **rails down disproportionately** | `prev=None` reset breaks the rail run at each rejected segment |
| `_dt_clear` props (`:10150…`) | Mixed: some props return, some deepen | Triangle frees the behind-driver arc the 12/14 m circle killed, but reaches 28–58 m down cross arms the circle never covered |
| Buildings | Count unchanged; footprint area down on trimmed corners only (L) | Report-only in M |

## S / M / L order

- **S — plumbing + smoke test (one rebuild).** `geo.junction_graph` +
  `sight_clear` (circle mode via legs=0 fallback is *not* needed — ship
  triangles directly), counters, wired into **only** Tier2 trees (row 2)
  and downtown final tree loop (row 6). Proof: V5 (AF-035 by rule) + V2
  partial. Purpose: validate the graph/clustering against one known
  offender before touching 20 loops — cheapest graph-debugging surface.
- **M — triangles everywhere.** Rows 3–5, 7–18, 20 (report-only);
  `_dt_clear` circle retired (row 12); AF-035 nudge deleted (row 2);
  lot1205 wire-gap companion (row 15). Proof: V1–V6 renders + V7 counters.
- **L — buildings + audit.** Offline sightline audit script over
  `town.json` footprints, override trims for flagged corners only,
  `fetch_map_data` plumbing + `meters_to_latlon`, hero hand-props fixed by
  coord edit (row 19). Proof: V7 full (0 placed-occluder intersections,
  building flags = trim list) + V8 phone.

## Risks

- **Downtown density loss (the big one).** Downtown generated trees run
  18 m stations at 8.5 m offset (`:10610-10637`) — the densest candidate
  field in town, closest to junction boxes, inside 20 m residential legs
  most often. Explicit shade oaks (`:10639-10668`, e.g. playground/College
  sets placed for pano framing) have no backfill: a reject removes the
  pano foreground the round-2 renders required (`:10621-10623`). Mitigation
  in-spec: reject-only in S/M, measure at V2; only if V2/V7 show stripped
  streets, add station-shift (advance `_d` to next station outside the
  triangle) for the *generated* downtown row — not for explicit hero trees.
- **False junctions** from stage-clipped pieces/segment crossings inflate
  the graph and clear harmless spots; clustering rules 1–3 are the guard,
  V7 denominator comparison is the check.
- **Acute junctions** (Lee×Rose 25°): the quadrant triangle is a long
  skinny wedge; leg-along-arm may over-clear the far corner. V3 tunes.
- **Short service-lane blocks**: leg 15 + stop 8 = 23 m reach can consume
  a whole 4.5 m lane's frontage near a junction — accept (service lanes
  carry no through sight need beyond pedestrians) or shrink leg at V7.
- **Canopy holes**: one corner hit rejects a 220×128 m patch wholesale —
  correct for sightlines, visible as woodland gaps near town edges.
- **Wire spans**: lot1205 loop has no gap rule (`:4072-4076`) — without
  row 15's companion change, wires would span rejected poles over corners.
- **Trim/overlay desync**: trimming at only one of Tier1/Tier2/overlay
  sites splits masses (sync invariant `:2249-2250`); polygon-level trims
  avoid this, chamfer-param trims do not — rejected for that reason.
- **Snapshot divergence**: until L plumbing, canonical trims and the
  Blender snapshot disagree by design; V7 must list both sides explicitly
  so nobody mistakes report-only for built.

## Proof bar (rebuild views V1–V8)

Reuse the sightlines lane's named views, reframed as Blender rebuild
evidence: driver eye 1.2 m at each stop line looking along both cross
arms; ped eye 1.6 m at crosswalk ends. One serialized rebuild+render slot;
stage return dicts must show the new `junction_rejects` counters (counts
traced: a view with rejects>0 and a visible occluder in the triangle is a
fail of the test, not of the counter).

| # | Junction (town coords) | Views / checks | Pass bar |
|---|---|---|---|
| V1 | Wheeler×US-72 (2285,−1692) trunk cross | Driver eye Wheeler stop lines → both US-72 directions; ped eye SE crosswalk | No placed occluder in any 45 m leg; building occluders named in V7 list |
| V2 | Bank×Lee (2518.9,−2559.8) hero tee, pull zone | All 3 stop lines; ped eye at ladder crosswalk; downtown pano regressions (round-2 framing `:10621`) | Tier2/downtown trees+canopy now guarded (today only `_dt_clear` props are); no pano foreground lost without a V7-listed reason |
| V3 | Lee×Rose (739,−1660) 25° acute tee | Driver eye on skew arm → both directions | Leg measured along the acute opening; zero placed occluders in wedge |
| V4 | Haraway×TL (706,−841) + Coleman×TL | Driver eye both arms; ped across TL | No fence segment/pole in any quadrant; TL pole/fence counters explain every gap |
| V5 | AF-035 corner (3112,−2925) | Driver eye US-72 both directions | Corner clear by the **general rule** with the `:3719-3720` nudge deleted (S exit bar) |
| V6 | Ada×Church×College (2702,−2326); US-72 kink (1117,−2287) | All arms, driver + ped eye | Zero placed occluders; kink treated trunk (45 m leg / 30 m circle) |
| V7 | Inventory pass (counters + offline audit) | All stage `junction_rejects` from the rebuild; Blender graph denominator vs 408; building flags | 0 placed-occluder/triangle intersections by counter+code trace; per-stage delta vs pre-change rebuild reported with reasons (§deltas); building flag list = L trim list, nothing silently present |
| V8 | Phone acceptance (web build, unchanged by this spec) | 390×844 portrait drive-through incl. V1+V2, screen-recorded | Cross-arm traffic visible ≥1.5 s before entry at cruise (junctions lane T8); zero console errors; desktop/headless = supporting evidence only |

Skipped: live renders, Blender runs, and any placed-occluder measurement
(cloud/light) — every "today" claim is code-traced at the lines cited; no
placement counts are asserted because no placement list is exported yet
(L closes that). Risk untouched by this spec: web-builder guards
(`game.js` trees/lights/signs) are out of scope — the GLB-side clearing
does not clear web runtime dressing.
