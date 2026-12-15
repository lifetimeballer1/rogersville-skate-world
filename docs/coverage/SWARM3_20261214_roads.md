# SWARM3 2026-12-14 — Road surface + markings quality (cloud/light audit)

Scope: the surface itself — asphalt texture/tiling, lane markings, shoulders
vs sidewalks per corridor class, intersections, driveway flush, road–terrain
drape seams. Sign blades are covered by the signs lane; not repeated here.
No Blender, render, or code changes. Evidence: `road_mesh.py`,
`trim_atlas.py`, `terrain_math.py`, `geo.py` classifiers, stage-1 dispatch in
`blender_scene.py:1649-2080`, driveway builders `:715-887`,
`scripts/audit_road_terrain.py`, `FLOAT_ROAD_AUDIT.md`, `ROAD_CONNECT_AUDIT.md`,
`DOWNTOWN_ROADS.md`. Audits of shipped GLB are dated 2026-12-12; mechanisms
cited are present in current HEAD builders.

## Verdict

**CONDITIONAL FAIL for the generic road network; hero corridors pass only
because bespoke stages patch them.** Contact intent (grading, skirts,
clearance audits) is strong and measured. Surface treatment is not: every
road quad maps one whole atlas tile regardless of segment length or strip
width, so dashes, double-yellows, speckle, and slab seams change scale with
OSM node spacing and carriageway width. The builders already know this —
Co.91 is switched to plain asphalt with "true-scale dashes added in
downtown_props" (`blender_scene.py:2011-2013`), and junction markings,
edge lines, and crosswalks exist only as hand-built boxes on named hero
stretches. Off-hero generic roads (tier2 outer, most tier1 streets) get
whatever the tile stretch produces. Intersections have no junction surface
at all: ribbons overlap at independently-graded heights.

## Glossary (6)

- **Tile-locked UV** — each quad gets the full tile rect (`road_mesh.py:100-109`);
  texture scale = quad size, not metres.
- **Texel density** — px per metre on the surface; here it varies along and
  across the same road (see R1).
- **Drape** — terrain graded to hug the ribbon: cut-only ceiling
  (`terrain_math._grade_vertex`), clearance band, blend band, fine 6 m cells.
- **Skirt** — ribbon edge strip dropped to buried ground (`compute_skirt_drops`,
  0.85 m bury, cap 9 m); mat 7 = flat solid grass, untextured.
- **Corridor class** — builder dispatch: tier1 urban / tier1 trunk / rural
  ditch / tier2 generic / path / bridge deck (`geo.classify_road_tier`,
  `is_rural_road`, stage-1 branch order).
- **Mouth/apron** — where a side road or driveway meets the through road;
  curb taper and flush drive heighting live or fail here.

## Corridor-class surface audit

| Class | Cross-section (stage-1) | Surface/markings | Shoulder vs walk | Evidence |
|---|---|---|---|---|
| Tier1 urban (non-rural, non-trunk) | curb 0.15 m, sidewalk 1.5 m (builder default 3.0), skirt +1.2 | width ≥11 m double-yellow, ≥8.5 m dashed, else plain; Wheeler forced double; Co.91 plain + bespoke dashes | Concrete walk both sides; curb tapers to 0.02 only at way endpoints | `road_mesh.py:113-156`; dispatch `:2010-2018` |
| Tier1 trunk (town US-72) | 17 m via tier2 builder, no curb/walk | plain if divided US72_W else double-yellow; shoulder tile `asphalt_white_edge` (white stripes at both tile edges) on 0.8 m shoulder | Asphalt shoulder w/ edge stripes; no sidewalk | `:2028-2035` |
| Rural ditch (TL north, Coleman, Lauderdale Co. outside downtown, Lee Rose→Bank, Comer 7779309, McLean SW piece) | 6.2 m (Coleman 4.8), shoulder 0.6, swale −0.04→−0.16 at +2.2 m, skirt +2.5 | double-yellow only if name contains "turner", else plain (Coleman correctly unmarked); shoulder tile `asphalt_plain` | Grass swale, no walk — matches AGENTS corridor rule | `road_mesh.py:186-224`; `:2019-2027`; `geo.py:280-366` |
| Tier2 generic outer | shoulder 1.5 m, skirt +1.5 | dashed <10 m, double ≥10 m (tile defaults) | **Default shoulder tile is `curb_concrete`** — concrete-coloured strip on rural outer roads unless a branch overrides | `road_mesh.py:162-204`; `:2036-2040` |
| Path (e.g. Jimmy Sims) | 1.8 m, shoulder 0.3 | `asphalt_plain` centre + shoulder | Plain tread, flush over culverts (no deck) | `:1973-1980` |
| Bridge decks / subspan decks | deck width +1.0 / +0.8, parapets | double ≥10 m else dashed — same tile-lock | Concrete parapet, no shoulder | `road_mesh.py:239-272`; `:2042-2064` |
| Driveways (authored TL corridors ~36 + 978 dressing + downtown service) | 2 m stations, 0.3 m skirts | UV always `sidewalk_concrete` rect, full tile per ~2 m quad; material varies by caller (mostly gravel) | Flush 0.06 m over base for first 3 m at road, 0.16 m after; terrain graded −0.10 under ribbon | `:785-887`, `:715-737`, `:1723-1785` |

Positive findings worth keeping: rural swale replaced the V-ditch
(`road_mesh.py:209-212`, `terrain_math.py:319-327`); per-side skirt drops with
±2-sample neighbour-max (`terrain_math.py:583-624`); cut-only grading so
terrain never fills up to bury drives (`:381-424`); flush-pavement lifts
(+0.08 trunk / +0.05 tier1) mirrored in `audit_road_terrain.py` (clearance
0.03 m, skirt-gap tol. 0.15 m, 2 m sampling). `crosswalk` and `parking_stall`
tiles exist in the atlas (`trim_atlas.py:22-23`) but are never used by
`road_mesh.py` — only bespoke pads/boxes (`blender_scene.py:3340-3368`,
`:10091-10118`).

## Top 5 risks (visual / gameplay)

**R1 — Tile-locked UVs: marking and texture scale follow node spacing, not metres.**
`_extrude_profile` assigns the full tile rect to every quad
(`road_mesh.py:106-108`); Blender copies UVs verbatim (`:664-670`); profiles
resample to ≤25 m (TL 10 m) but never decimate dense OSM nodes
(`terrain_math.py:96-112,198`). Consequences, computable from the atlas:
dashed tile = 8 dashes per segment → at 25 m segments paint/gap ≈3.1/3.1 m,
at 3 m junction nodes ≈0.4 m blobs (the AF-054 "~0.8 m-wide yellow rectangles
at segment scale" on 9.5 m Co.91, `:2011-2013`, is this defect observed and
patched for one road). Asphalt texels: across 6.2 m width the 64 px tile
height = 9.7 cm/px vs 4.9 cm/px along a 25 m segment; on 17 m trunk,
26.6 vs 4.9 cm/px — aggregate smears longitudinally, stains/cracks repeat
every 10 m on TL vs 25 m elsewhere. Tests assert only UV bounds, not scale
(`tests/test_road_mesh.py:29-36,50-60`).

**R2 — Marking geometry scales with carriageway width.**
Because V spans the tile height across the whole carriageway, the
double-yellow pair (2 px lines at tile y 156–165 of 128–192,
`trim_atlas.py:174-176`) is 0.19 m lines with ~0.48 m separation on 6.2 m
rural, but 0.53 m lines ~1.5 m apart (centres ≈7.4 m and 9.0 m from edge) on
17 m US-72. Dashed centreline paint is 6/64 of width across: 0.84 m wide on
9 m roads. There are no generic edge lines: `asphalt_white_edge` appears only
as the trunk shoulder tile; tier1/tier2 carriageways have no white edge
strip at all. Hero stretches add true-scale paint as boxes (6 m paint/6 m
gap `_strip_run`, `:12989-13026`; junction ladders/stop bars `:10091-10118`)
— proof of the intended look, and of its absence generically.

**R3 — Intersections have no junction surface.**
`road_mesh.py` has no pad/trim builder. Ribbons cross at independently
smoothed profiles with different lifts (trunk +0.08, tier1 +0.05, TL +0.00,
`:1701-1708`), so overlaps step or z-fight; markings paint straight through
the box; tier1 sidewalk/curb strips cross the through road except where
hand-cut (Comer/Civitan 10 m back from US-72, AF-037 `:1982-2009`). Curb
taper exists only at whole-way endpoints (`road_mesh.py:141-142`), not at
mid-way mouths. Scale of exposure: 899 geometric junctions, 280 in the built
rect, 191 touched by a terminating tier1 way (`ROAD_CONNECT_AUDIT.md:101-116`).
Gameplay: 3–8 cm lips and 0.15 m curb faces at mouths are skate-bait bumps
exactly where players cross traffic.

**R4 — Drape seams: skirt material and chord-vs-terrain mismatch stay visible.**
Grading is cut-only with a 0.10 m ceiling and 14 m blend (26 m rural), fine
cells 6 m within 8 m of pavement (`terrain_math.py:310-328,627-689`) — sound
intent, audited pre-build. But the ribbon skirt is mat 7 flat grass against
textured terrain (28 m world-XY tile, `:1840-1848`), so every exposed skirt
reads as a smooth band; rural shoulder sits 0.06–0.14 m above its terrain
slope (`road_mesh.py:213-224` vs `terrain_math.py:399-409`), a visible seam
line. Shipped-GLB measurement (2026-12-12): road−terrain median +0.19 m,
p95 +1.21 m, 17.4 % of horizontal triangles >0.5 m, worst cluster +4.54 m on
service way 808828450 (`ROAD_CONNECT_AUDIT.md:28-38,53-79`;
`FLOAT_ROAD_AUDIT.md:18-19,93-129`). Those numbers predate current lifts, so
treat as baseline-to-re-measure, not current state — but the chord-cutting
mechanism (25 m ribbon chords on curves vs 6 m terrain) is unchanged.

**R5 — Driveway mouths: repeat reset every 2 m + a height lip at 3 m.**
Ribbons station every ~2 m and give each quad the full
`sidewalk_concrete` rect (`:822,867-887`): slab seams land every ~width/8
across and repeat along every 2 m; entrance flare tapers over only 2 m
(`:831-832`). Height steps at the flush boundary: top offset 0.06 m for
along <3 m, then 0.16 m, and `_drive_base_z` switches formula at the same
station (`:838-841,732-737`) — up to ~10 cm lip one quad past the road edge.
Beyond 25 m from the TL profile, drives fall back to raw DEM −0.04
(`:730-731`), so downtown/dressing mouths (978 of them, `:891-894`) depend
entirely on the stage-1 corridor grading (`:1773-1785`) having graded their
exact path; authored corridors win within 10 m and skip neighbours. A
grass wedge or lip at a mouth is the single most-visible surface defect in
pano/drive views, per the builders' own comments (`:1723-1728`).

## Slices

**S (small, targeted)**
1. Arc-length UVs in `_extrude_profile`: scale U by cumulative segment
   length ÷ a per-tile length (e.g. dashed period 12 m ⇒ tile = 96 m? no —
   choose tile length so paint = 3 m: dashed tile has 8 dashes/period-pair,
   so tile = 48 m at 3/3… pick metre-true constants per tile and document).
   Guard atlas bleed: clamp-repeat inside the tile rect with the 2 px pad;
   asphalt speckle is not tileable, so record the seam as accepted at tile
   length. Add a UV-scale assertion test (dash length in metres) to
   `test_road_mesh.py`.
2. Width-independent double-yellow: move the pair toward centre in the tile
   is wrong direction — instead split carriageway into 3 strips (lane /
   centre-marking strip of fixed metres / lane) in tier1/tier2 profiles so
   V-mapping no longer scales paint with width. Same for dashed.
3. Cheapest drape patch: give skirt strips the terrain grass material with
   world-XY UVs (as terrain does) instead of mat 7, or accept and document
   the band. Re-run `audit_road_terrain.py` + GLB delta audit for a current
   baseline before/after.

**M (medium)**
4. Junction treatment in the builder: for each junction cluster, trim
   sidewalk/curb/shoulder strips at the crossing carriageway edge, taper
   curbs at mouths (generalise AF-037), and lay a plain-asphalt pad at the
   graded junction z (min of meeting profiles + lift). Suppress centreline
   tiles inside the box. Wire the existing downtown ladder/stop-bar boxes
   (`:10091-10118`) to all ≤9.5 m arms generically.
5. Generalise true-scale paint: promote `_strip_run` dash/edge-line boxes
   (`:12989-13026`) from hero stages to a dispatch-level pass driven by
   corridor class (edge lines on trunk/tier2 ≥8 m, dashed centre on tier2
   two-lane, none on rural plain/Coleman/path). Retire tile-painted dashes.
6. Driveways: arc-length UV along the ribbon (slab seam every 1.5 m),
   ramp top offset 0.06→0.16 over 3–6 m instead of a step, and grade
   corridor for every placed drive (already done for dressing; extend the
   authored-corridor skip radius check to assert coverage).

**L (large)**
7. Corridor-class surface sets: per class, fixed-metre cross-section strips
   (asphalt / edge line / shoulder treatment / walk / swale) with per-strip
   tiling lengths, so width changes never rescale paint. Includes trunk
   median/divided variants and a real junction-pad mesh type.
8. Terrain–ribbon co-drape: snap terrain verts on the skirt line to skirt
   drops during grid build (shared `GroundGrader` already computes both),
   replacing cut-only + buried-skirt hiding with an explicit seam stitch;
   re-audit RT p95 against the 2026-12-12 baseline.

## Proof bar (named drive views — renders, not counts)

Per repo rule, a view passes only when a render matches allowed evidence and
the local scores it; code counts alone never pass a surface change.

1. **TL rural double-yellow drive** — `bl_tlmids_yaw270` family: double-yellow
   pair reads fixed-metre (not width-scaled) at TL width, swale seam invisible.
2. **US-72E trunk junction** — `bl2_us72e_yaw270`: no sidewalk plates crossing
   the trunk, no step/z-fight in the box, edge lines continuous through mouth.
3. **Co.91 downtown** — pano at (2279.6,−3041.1): dashes 3 m paint / 9 m gap
   true-scale (or 6/6 if that is the adopted standard — state it), no dashes
   inside junction boxes, ladder crosswalks at arms.
4. **Lee mid rural split** — Rose→Bank stretch: sidewalks present west of
   Rose, absent mid-block, present east of Bank, transition at the junction
   vertices only.
5. **Bank × Lee junction** — hero junction: stop bar behind crosswalk, no
   centreline paint crossing the box.
6. **TL driveway mouth + lot 1205 drive** — entrance quad: flush lip <2 cm,
   no grass wedge, slab seams aligned along drive direction.
7. **Jimmy Sims path / McLean raise-zone shore** — plain tread, no dashed
   ghosts, no water streak along corridor (`RAISE_SWALE` zones).
8. **Worst-cluster re-check** — service way 808828450 vicinity (59,−1596):
   RT delta re-measured; target p95 <0.30 m network-wide on the GLB audit.

Skipped: live renders/GLB re-measure (cloud/light lane — no Blender), web
`game.js` ground-bake contact (GB metric already ≈0 by construction in
`ROAD_CONNECT_AUDIT.md:163-169`). Risk: R4 numbers are a 2026-12-12 baseline;
re-run audits before quoting them as current.
