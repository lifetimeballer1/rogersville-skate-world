# Rural tails audit — bare ribbon-only stretches in the built world

Read-only audit of `rogersville_skate_world.glb` (plain GLB, parsed directly) against
`data/rogersville_osm.json` roads. Question: which audited rural stretches are still
bare ribbon — road surface with no meaningful tree/house density beside it?

## Headline

- **Total bare: 11.25 km** of 24.07 km audited (sum of way lengths; the four short
  Rolling Brook ways overlap slightly, inflating the audited denominator by <0.7 km).
- Worst stretches are concentrated in three tails: Lauderdale County 55 north-west tail
  (way 7779012, 3.03 km at 0 trees/km), County 26 east (7784296, ~2.45 km at 0/km after
  the first 1 km), and County 559 north continuation (7778697, 1.44 km at 0/km).
- County 92 (both focus ways) and the southern 3 km of AL-207 are **tree-bare even where
  houses make them pass**: 0–4 trees/km along their whole audited length.
- Downtown controls are not bare: Dora Drive 72 trees/km, Mackey St 81/km, Pine Ridge
  Place 79–110/km, Rolling Brook Drive 71–205/km (short overlapping ways recount the
  same street trees).

## Method

- GLB scene frame is glTF Y-up; scene 2D used here is `(x, -z)`. Road lat/lon → scene
  metres with `geo.latlon_to_meters(lat, lon, origin)` from `src/rogersville_world/geo.py`
  (origin 34.848307, -87.319506 from the OSM file) — the same helper the build stages use.
- Trees: individual nodes whose name contains Tree/Oak/Cypress/Pine/Birch/Common/Dead
  (world translation; templates and `proc_*` prototypes excluded): 1,267 found.
  Species-merged meshes `Trees_gothic_oak` / `Trees_dark_cypress` / `Trees_dead_tree`
  were clustered into spatial islands (6 m cells linked at ≤9 m). A 5 m grid rounding was
  tested first and rejected: it splits each crown into 3–5 cells (1,284 clusters),
  whereas islands give 328 trees — matching an independent simulation of the tier-2
  placement loop (≤357 placements before pano/water guards; the 900 cap is never hit).
- Buildings: merged meshes `Tier2_*` archetypes and `Tier1_Rogersville_Buildings` clustered
  into spatial islands (6 m cells, ≤11 m link; `Tier2_metal_barn` 12 m/25 m because its
  scaled panels otherwise split — 278 clusters vs ~250 expected from the placement loop).
  Individual building-ish nodes (bbox height 2.5–25 m, footprint 12–3,000 m², name not
  tree/terrain/road/etc.) were deduplicated within 12 m so wall/roof/porch parts of one
  house count once (3,898 raw nodes → 1,686). Buildings/km is therefore a
  cluster-equivalent density, not a surveyed house count.
- Each way was split into 500 m chunks along its polyline (last chunk partial). Trees
  counted within 35 m of the centreline, buildings within 60 m, assigned to the chunk
  containing their nearest-point arc length. `Tier2_canopy_patch` (24 islands) has none
  within 70 m of any audited segment, so canopy patches mask nothing here.
- Verdict: **bare** if trees/km < 10 **and** buildings/km < 5; otherwise **ok**.

## Per-segment table

| Way | Road | Segment (m along way) | Trees/km | Buildings/km | Verdict |
|---|---|---|---:|---:|---|
| 607799628 | Lauderdale County 92 | 0–500 | 0.0 | 0.0 | bare |
| 607799628 | Lauderdale County 92 | 500–1000 | 0.0 | 0.0 | bare |
| 607799628 | Lauderdale County 92 | 1000–1500 | 0.0 | 22.0 | ok |
| 607799628 | Lauderdale County 92 | 1500–2000 | 0.0 | 10.0 | ok |
| 607799628 | Lauderdale County 92 | 2000–2500 | 2.0 | 6.0 | ok |
| 607799628 | Lauderdale County 92 | 2500–3000 | 2.0 | 10.0 | ok |
| 607799628 | Lauderdale County 92 | 3000–3327 | 3.1 | 0.0 | bare |
| 1540085623 | Lauderdale County 92 | 0–500 | 2.0 | 4.0 | bare |
| 1540085623 | Lauderdale County 92 | 500–1000 | 2.0 | 4.0 | bare |
| 1540085623 | Lauderdale County 92 | 1000–1500 | 0.0 | 4.0 | bare |
| 1540085623 | Lauderdale County 92 | 1500–1705 | 4.9 | 19.5 | ok |
| 96663508 | Alabama Highway 207 (southernmost 3 km to Wheeler junction) | 0–500 (from Wheeler Jct, heading N) | 2.0 | 22.0 | ok |
| 96663508 | Alabama Highway 207 (southernmost 3 km to Wheeler junction) | 500–1000 (from Wheeler Jct, heading N) | 2.0 | 10.0 | ok |
| 96663508 | Alabama Highway 207 (southernmost 3 km to Wheeler junction) | 1000–1500 (from Wheeler Jct, heading N) | 4.0 | 12.0 | ok |
| 96663508 | Alabama Highway 207 (southernmost 3 km to Wheeler junction) | 1500–2000 (from Wheeler Jct, heading N) | 0.0 | 24.0 | ok |
| 96663508 | Alabama Highway 207 (southernmost 3 km to Wheeler junction) | 2000–2500 (from Wheeler Jct, heading N) | 0.0 | 10.0 | ok |
| 96663508 | Alabama Highway 207 (southernmost 3 km to Wheeler junction) | 2500–3000 (from Wheeler Jct, heading N) | 0.0 | 22.0 | ok |
| 7784296 | Lauderdale County 26 (east) | 0–500 | 4.0 | 0.0 | bare |
| 7784296 | Lauderdale County 26 (east) | 500–1000 | 6.0 | 0.0 | bare |
| 7784296 | Lauderdale County 26 (east) | 1000–1500 | 0.0 | 0.0 | bare |
| 7784296 | Lauderdale County 26 (east) | 1500–2000 | 0.0 | 0.0 | bare |
| 7784296 | Lauderdale County 26 (east) | 2000–2500 | 0.0 | 0.0 | bare |
| 7784296 | Lauderdale County 26 (east) | 2500–3000 | 0.0 | 0.0 | bare |
| 7784296 | Lauderdale County 26 (east) | 3000–3446 | 0.0 | 0.0 | bare |
| 7775804 | County Road 26 (east stub) | 0–116 | 25.8 | 0.0 | ok |
| 7778696 | Lauderdale County 559 | 0–500 | 30.0 | 56.0 | ok |
| 7778696 | Lauderdale County 559 | 500–1000 | 8.0 | 8.0 | ok |
| 7778696 | Lauderdale County 559 | 1000–1500 | 10.0 | 4.0 | ok |
| 7778696 | Lauderdale County 559 | 1500–1590 | 11.1 | 11.1 | ok |
| 7778697 | Lauderdale County 559 | 0–500 | 2.0 | 10.0 | ok |
| 7778697 | Lauderdale County 559 | 500–1000 | 0.0 | 0.0 | bare |
| 7778697 | Lauderdale County 559 | 1000–1500 | 0.0 | 0.0 | bare |
| 7778697 | Lauderdale County 559 | 1500–1941 | 0.0 | 0.0 | bare |
| 7779002 | Lauderdale County 55 | 0–500 | 10.0 | 10.0 | ok |
| 7779002 | Lauderdale County 55 | 500–1000 | 78.0 | 118.0 | ok |
| 7779002 | Lauderdale County 55 | 1000–1500 | 6.0 | 4.0 | bare |
| 7779002 | Lauderdale County 55 | 1500–2000 | 12.0 | 30.0 | ok |
| 7779002 | Lauderdale County 55 | 2000–2500 | 12.0 | 8.0 | ok |
| 7779002 | Lauderdale County 55 | 2500–3000 | 8.0 | 28.0 | ok |
| 7779002 | Lauderdale County 55 | 3000–3025 | 40.3 | 40.3 | ok |
| 7779012 | Lauderdale County 55 | 0–500 | 0.0 | 0.0 | bare |
| 7779012 | Lauderdale County 55 | 500–1000 | 0.0 | 0.0 | bare |
| 7779012 | Lauderdale County 55 | 1000–1500 | 0.0 | 0.0 | bare |
| 7779012 | Lauderdale County 55 | 1500–2000 | 0.0 | 0.0 | bare |
| 7779012 | Lauderdale County 55 | 2000–2500 | 0.0 | 0.0 | bare |
| 7779012 | Lauderdale County 55 | 2500–3000 | 0.0 | 0.0 | bare |
| 7779012 | Lauderdale County 55 | 3000–3033 | 0.0 | 0.0 | bare |
| 7775233 | Lauderdale County 55 | 0–420 | 7.1 | 9.5 | ok |
| 7779885 | Dora Drive (downtown) | 0–500 | 72.0 | 50.0 | ok |
| 7779885 | Dora Drive (downtown) | 500–565 | 107.9 | 46.2 | ok |
| 7779605 | Mackey Street | 0–457 | 81.0 | 124.8 | ok |
| 1540069856 | Pine Ridge Place | 0–500 | 90.0 | 22.0 | ok |
| 1540069856 | Pine Ridge Place | 500–615 | 78.6 | 0.0 | ok |
| 1540069857 | Pine Ridge Place | 0–183 | 109.5 | 10.9 | ok |
| 607799631 | Rolling Brook Drive | 0–337 | 77.1 | 71.1 | ok |
| 727843893 | Rolling Brook Drive | 0–64 | 203.8 | 125.4 | ok |
| 727843894 | Rolling Brook Drive | 0–63 | 205.3 | 126.3 | ok |
| 1061403940 | Rolling Brook Drive | 0–184 | 70.7 | 21.8 | ok |

Segment ranges run in OSM way order except AL-207, whose slice is measured from the
Wheeler junction (its southern terminus in way 96663508) heading north. Co. 26 east is
way 7784296 (Lauderdale County 26, x≈3900→6033); the 116 m stub 7775804 (County Road 26)
joins it at its west end. Co. 55 rows are the exact-name `Lauderdale County 55` ways
(7779002, 7779012, 7775233) only — not the 550/551/559 series.

## Bare kilometres, worst first

Grouped consecutive bare chunks; trees/km and buildings/km are the grouped values.

| Rank | Stretch | Bare km | Trees/km | Buildings/km |
|---:|---|---:|---:|---:|
| 1 | Lauderdale County 55 — way 7779012, entire way | 3.03 | 0.0 | 0.0 |
| 2 | Lauderdale County 26 (east) — way 7784296, 1000–3446 m (plus 4–6 trees/km, 0 bldg/km over 0–1000 m) | 2.45 | 0.0 | 0.0 |
| 3 | Lauderdale County 559 — way 7778697, 500–1941 m | 1.44 | 0.0 | 0.0 |
| 4 | Lauderdale County 92 — way 607799628, 0–1000 m (east end) | 1.00 | 0.0 | 0.0 |
| 5 | Lauderdale County 92 — way 1540085623, 1000–1500 m | 0.50 | 0.0 | 4.0 |
| 6 | Lauderdale County 92 — way 1540085623, 0–1000 m (1–2 trees/km, 4 bldg/km) | 1.00 | 2.0 | 4.0 |
| 7 | Lauderdale County 92 — way 607799628, 3000–3327 m (west end) | 0.33 | 3.1 | 0.0 |
| 8 | Lauderdale County 55 — way 7779002, 1000–1500 m | 0.50 | 6.0 | 4.0 |

Total bare: **11.25 km**. Note the tree-only picture is worse than the verdict
picture: AL-207 south slice (0–4 trees/km over 3 km, but 10–24 buildings/km) and the
middle of Co. 92 way 607799628 (0–2 trees/km over 1000–3000 m, 6–22 buildings/km) hold
houses but essentially no roadside trees.

## Why these stretches are bare (build-code evidence)

All in `build_stage_tier2_instances` (`src/rogersville_world/blender_scene.py:1663`),
section 2, the roadside-tree loop at lines 1879–1939, plus the buildings loop above it:

1. **Odd-road parity skip.** Line 1883 skips every second OSM road outright
   (`if r_idx % 2 != 0: continue`). Focus ways and their parity in `data/rogersville_osm.json`:
   even (planted) — 7778696 Co.559 S, 7779002 Co.55, 7775233 Co.55, 7775804 Co.26 stub,
   7784296 Co.26 E, 7779605 Mackey, 7779885 Dora, 1540069856 Pine Ridge;
   **odd (skipped)** — **96663508 AL-207 (idx 391), 607799628 Co.92 (463),
   1540085623 Co.92 (741), 7778697 Co.559 N (193), 7779012 Co.55 NW tail (203)**.
   Those five skipped ways account for nearly all zero-tree chunks above.
2. **FOCUS_RECT gate.** Trees (line 1887) and tier-2 buildings (line 1816) are gated to
   `FOCUS_RECT = (-700, 3900, -3500, 1900)` (line 103; trees get +30 m). Everything east
   of x≈3900 or north of y≈1900 gets no tier-2 trees or houses: Co. 26 east beyond its
   first kilometre, Co. 92 east end (x→4788), and most of Co. 55 way 7779012 (y→3463).
   Scene-wide, the GLB contains no tree points beyond y≈1884 or x≈4305, consistent with
   the gate. OSM footprints exist on the bare tails (30 building centres ≤60 m from
   Co. 26 east, 22 from Co. 55 NW) — they are simply never built.
3. **Vertex-density sampling + 75 m cell dedupe + axis offsets.** The loop takes
   `coords[::3]` (line 1885) and one tree per 75 m cell (lines 1889–1892), offset ±14 m
   on x/y by index parity (lines 1894–1895) rather than perpendicular to the road —
   so even planted rural roads thin out and can land on the carriageway diagonal.
   The 900-tree cap (lines 1932–1935) is not the binding constraint (simulated
   placements: 357 before guards, 328 found in the GLB).
4. **AL-207 direction note.** Way 96663508 runs north→south in OSM order; Wheeler Street
   (498636170) meets it at its southern terminus (2278, -1179). There is no AL-207
   south of that junction, so the audited slice is the southernmost 3 km approaching
   it from the north. The remaining ~10.4 km of the way (to x≈7285, y≈9823) lies
   outside FOCUS_RECT and is odd-indexed, so it should be read as bare too — it is
   outside the requested slice and excluded from the total above.

## Cheapest planting approach (fits existing stage patterns)

Extend **section 2 of `build_stage_tier2_instances`** — the existing merged-tree loop
(`merged_trees` per prototype, `_append_transformed`, `mesh_buffer_to_object(f"Trees_{t_name}"…)`) —
rather than adding a new stage or per-lot tree objects. No new meshes, materials or
collections are needed; the same three prototypes (`gothic_oak`, `dark_cypress`,
`dead_tree`, lines 1873–1876) merge into the same three GLB meshes.

Concrete minimal change shape:

1. Add a way-id allowlist for the audited tails — 607799628, 1540085623, 96663508,
   7784296, 7778697, 7779012 (and 7779002's 1000–1500 m chunk comes free) — and for those
   ways only, bypass the parity skip (line 1883) and the FOCUS_RECT gate (line 1887).
2. For allowlisted ways, walk the polyline by arc length every ~35–45 m with a true
   perpendicular offset alternating ±12–18 m (replacing `coords[::3]` + axis ±14 m),
   keeping the existing guards: `sampler.sample` height / water cut-off (line 1900–1902),
   `_in_us72_median` (1898), `_near_pano` (1908). Run this pass before/alongside the
   generic loop into the same `merged_trees` dicts; ~400 trees cover the 11.25 bare km
   plus the tree-bare AL-207/Co.92 housing stretches, well under the existing 900 cap
   logic if the cap is shared (328 generic + ~400 allowlist).
3. For houses on the same tails, apply the same allowlist bypass to the tier-2 buildings
   loop's FOCUS_RECT gate (line 1816) — OSM footprints are already in the data
   (see counts above), so Co. 26 east and Co. 55 NW gain real houses, not invented ones.
4. Optional one-line species tweak: the `(r_idx + pt_idx) % len` cycle (line 1910) makes
   a third of roadside trees leafless `dead_tree`; for the allowlist pass, weight toward
   `gothic_oak`/`dark_cypress` to avoid a dotted line of snags.

What not to do: hand-placed per-lot stages (`_place_tree` / `Lot*_Tree_*` duplicates)
would add ~400–800 GLB nodes for the same coverage; the merged tier-2 path adds zero
nodes (three meshes total) and reuses the guards that keep trees off pavement,
medians and pano foregrounds.

## Caveats

- Buildings/km mixes merged-mesh clusters and deduplicated individual nodes; treat it
  as density evidence (zero vs present), not a house census. Downtown controls
  (Mackey 124.8/km) partly reflect panel splitting in `Tier1_Rogersville_Buildings`.
- Tree counts within 35 m miss yard trees set back >35 m on housed stretches; the bare
  verdicts above are all at 0–6 trees/km, far below any plausible setback effect.
- Rolling Brook Drive's four ways overlap; their per-km figures recount the same trees.
- Props (poles, signs, fences) were not audited; "bare" here means the tree/building
  density the brief asked for. Road ribbon, terrain and markings exist on all audited ways.

