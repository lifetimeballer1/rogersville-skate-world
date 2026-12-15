# SWARM3 2026-12-14 — Sightlines at junctions + vegetation occlusion (cloud/light audit)

Scope: **what blocks the view into a junction** — trees, canopy, poles,
fences, signs, and corner buildings sitting in a driver's or pedestrian's
line of sight on the cross arm. Junction *driving* (lanes, yield, turn
radius, camera) is `SWARM3_20261214_junctions.md` §R3, which flagged this
in one paragraph; this lane audits every placement guard in both world
builders against junction geometry. No Blender, browser, render, or code
edits. Evidence: `blender_scene.py` guards/pole lines/downtown stage,
`web/game.js` dressing loops, `geo.py` road widths, current
`data/world/` contents, junction inventory in the junctions lane.

## Verdict

**FAIL town-wide, PARTIAL downtown.** The one junction-aware guard in the
repo — downtown `_dt_clear` (12 m for props, 14 m for poles, from junction
centres) — covers only mailbox/trash/hydrant/pole placements on 20 named
downtown streets. Every other placed occluder in both builders (Tier2
trees, canopy patches, hero-stage yard trees, three pole lines, fences,
web trees/lights/signs) is governed by *perpendicular distance to one
road* or by evidence-camera keep-out radii, neither of which knows a
junction exists. A placement can pass every current guard and still sit
squarely in a sight triangle. Corner buildings (OSM footprints, both
builds) are the largest occluders and are never trimmed. The fix pattern
already exists downtown; it needs generalising per road class, then
replacing circles with per-arm triangles.

## Glossary (6)

- **Sight triangle** — per corner quadrant: stop line on arm A → clear
  sight distance back along arm B → the hypotenuse between them. Anything
  tall inside it hides cross traffic from a driver waiting/entering at A
  (and vice-versa).
- **Sight leg** — the distance along the cross arm that must stay visible
  from the stop line; speed-scaled, not a fixed offset (junctions lane
  Glossary). Stop line here: 8 m from junction centre, 13.5 m at trunk
  mouths (`blender_scene.py:10098`).
- **Occluder, area vs point** — area: tree canopy, building corner,
  fence run, canopy patch (hides a whole approach). Point: pole, sign
  post, light pole (thin; masks a ped/vehicle only at exact alignment,
  but at a corner alignment is exactly when it masks).
- **Clearing radius** — plain circle around a junction centre kept free
  of placed props. Crude proxy for the triangle: over-clears behind the
  waiting driver, under-clears far down a trunk cross arm.
- **Corner quadrant** — the lot between two arms at a junction. The
  triangle lives in the quadrant; the same tree 10 m further along the
  arm behind the driver is harmless.
- **Eye height** — driver ≈1.2 m, ped ≈1.6 m, phone chase camera higher.
  Occluders between ground and ~2.5 m (fences, low canopy, parked-mass
  substitutes) hit peds; canopies and buildings hit everyone. Web sign
  boards (z≈2.35) and street lights (6.5 m heads on 1.5 m-offset poles)
  are mostly above ped eye — their *posts* are the point occluders.

## Junction context (denominator)

From the junctions lane's recomputation of current `town.json` (2 m-snap
traffic graph): **408 junction nodes** (372×deg3, 35×deg4, 1×deg5), 66
within 420 m of Town Hall, 120 involving trunk/primary/secondary, 30
acute (<45° min angle). Carriageway widths: Blender `geo.py:391-402`
(trunk 14 tier1/12 tier2, primary/secondary 9.5/8, tertiary/residential
7.2/6.2, service 4.5); web `ROAD_W` (`game.js:235-238`, US-72 forced
17 m, `:2736`). Hero corners for proof: Wheeler×US-72 (2285,−1692),
Bank×Lee (2518.9,−2559.8), Lee×Rose (739,−1660, 25° skew), Coleman×TL,
Haraway×TL (706,−841), Ada×Church×College (2702,−2326), US-72 kink
(1117,−2287), AF-035 corner (3112,−2925).

## Guard-rule audit (evidence)

| Guard | Where | Rule | Junction-aware? |
|---|---|---|---|
| `_road_edge_dist` ≥8 m | `blender_scene.py:2352-2377`; 11 tree/prop call sites (`:4141,4490,4780,4986,5682,6090,6501,7528,15742,18280,18300`) | ≥8 m beyond nearest carriageway **edge** (centreline dist − per-class half-width, tier-aware via `geo.py:391`) | **No.** Min over *all* segments helps diagonally at the corner itself, but a tree 9 m off arm A's edge and 30 m down arm B from the junction passes — and is inside B's sight triangle for a driver on A. No height/canopy-radius term. |
| AGENTS.md invariant | `AGENTS.md` Hard invariants | ">8 m from road centreline, >11 m from building footprint, pairwise 5–9 m" | Stated ≠ coded. Code is edge-based (stricter on roads). Building guard: web trees only (`clearOfBuildings`, below); Blender Tier2 trees check buildings only for tail ways and only *inside* footprint (`_in_t2_footprint`, `:3685,3733` — no 11 m pad, non-tail trees unchecked). Pairwise spacing in code is station arithmetic (30–48 m) + 75 m cell dedupe (`:3710`), not 5–9 m. |
| Web tree placement | `game.js:3715-3724`; US-72 row `:3763-3774` | Offset `width/2 + 4.2…10.2` m (edge +4.2…10.2), every 30 m alternating, 34% random skip; rejected only if <11 m from a building bbox (`:2644-2649`). US-72: edge +3.5 m, building guard 9 m | **No.** Own-road offset only; the crossing road is never consulted. 4.2 m off-edge is *less* than Blender's 8 m floor. |
| Web lights & signs | `game.js:3725-3729` (lights), `:3734-3753` (downtown blades) | Lights at edge +1.5 m every 30 m on ≥9 m roads; blades at edge +1.2 m, stations from 30 m along | **No guards at all** — not even the building check. A station can land on a corner quadrant. |
| `_dt_clear` | `blender_scene.py:10086-10089`, used `:10150,10162,10171,10216` | Not inside building bbox (+1.5 m pad, `:10016-10025`) **and** >12 m (props) />14 m (poles) from every junction centre + 4 hero points | **Yes — the only one.** But scope: `_dt_streets` (20 named streets, `:9977-9982`) clipped to rect (600…3400, −3300…−1400, `:9976`); junctions = vertex pairs <7 m among those + US-72/Wheeler/Lurleen partners, deduped 25 m (`:10027-10084`). Serves only that stage's mailboxes/trash/hydrants/poles. Trees, canopy, and all hero stages never call it. |
| Pano keep-outs | `_near_pano` `:169-170` (7 points, `:164-166`), used at 15 m; species swaps 60 m (`:3747-3762`); canopy half-diag +120 m (`:3810-3813`); TL pole/fence skips 45–60 m (`:6202,6238-6247`) | No placement near an *evidence camera* | **No — protection for photo spots, not drivers.** Incidentally clears 7 spots; says nothing about the other 401 junctions. Must not be counted as sightline coverage. |
| US-72 median guard | `_in_us72_median` `:151-160` | <13 m from *both* divided centrelines ⇒ reject | Road-class-specific precedent (band derived from paved edges 9.3/6.8 m), but median-only; junction ends of the divided extent are where it matters most and it does not special-case them. |
| Market-sign corridor | `:3726-3727,3799-3800` | Reject trees/canopy inside rect x1980–2200, y−2850…−2620 | Bespoke *sign-visibility* rectangle — proof the team clears sight corridors ad hoc, one at a time, for cameras. No driver-sightline analogue exists. |
| Entrance skips | TL poles `:6208` (10 m), fences `:6248` (7 m) | Skip near driveway mouths | Closest existing analogue to junction-mouth clearing — driveway-scale, TL streetscape only. |
| Hand fixes | AF-035 (`:3719-3720`): junction-corner tree at (3112,−2925) "stood on the US-72 pavement edge", shifted 18 m into the yard; AF-017/053 species swaps | One-off nudges/swaps after a render failed | **Symptoms, not system.** AF-035 is the documented case of a guard-legal tree blocking a corner. |
| Hand-placed hero sets | TL-1205 poles (`:4055-4071`, 5 m off centreline, 30 m spacing); TL streetscape poles (`:6198`, 7.5 m) & fences (±8 m, `:6227`); US-72 poles (`:7283`, 12 m, 48 m); Wheeler poles (`:7865`); Bank×Lee poles/signs (`:8379+`); TL junction signs (`:6348-6349`) | Fixed coords / station phase; checks = pano, median, entrance, building-centre radius (US-72 `:7293`) | **No junction check anywhere.** Station phase decides whether a pole lands on the corner. |
| Buildings | OSM footprints in both builds; Tier2 `_pano_in_footprint` skip (`:3592`); downtown `PULL_TO_SIDEWALK_IDS` pull faces to ~6.55 m from Co.91 centreline (`:2136`) | Footprint as-is | **Never sightline-checked.** The pull actively moves downtown corner faces *closer* to the road box. |
| Exported placements | `data/world/dressing.json` = 978 driveways + 4 fences (records inventoried 2026-12-14); `build_world_data.py:933` lists trees/props as unfilled | — | Placed trees/poles/signs exist only inside builder loops (merged Blender meshes / web runtime). **No placement list to audit offline** — every count below is code-traced, not measured. |

Net: road-class awareness exists for *perpendicular* distance (half-width
subtraction, tier widths, median band) and nowhere for *junction*
distance except `_dt_clear`. Speed is never an input: the same 8 m edge
clearance serves a 4.5 m service lane and 17 m US-72, at traffic cruise
7–12 m/s and player 22 m/s (junctions lane §R1/R3).

## Top 5 occlusion risks

**R1 — Sight triangles are unguarded town-wide (408 junctions, 1 downtown
exception).** `_dt_clear` protects mailboxes and poles on 20 streets;
the 372 deg-3 nodes outside that rect/street list — rural tails, TL
corridor, US-72 east/west, residential grid — have no junction term in
any builder. Web build: no junction term anywhere, on any road. This is
the junctions lane §R3 finding, now pinned to the exact functions: the
generalisation it proposed (12 m rejection, its S3) is still unimplemented
in both builders.

**R2 — Legal-but-blocking vegetation (perpendicular-only guards).** A
Blender tree at edge+8 m or a web tree at edge+4.2 m on road A can sit
20–40 m *along* road B from the junction, dead centre in the sight
triangle for a driver on A — and canopy radius/scale (Tier2 ×1.4–2.15,
web US-72 row ×1.5–2.2) reaches metres further than the trunk point the
guard tests. Canopy patches are worse: centres are checked (market rect,
pano) but patches scale to 4× (220×128 m footprint, `:3803-3806`), so an
unguarded edge can swallow a corner whole. Tier2 non-tail trees also
skip the building check entirely (audit table), so "guarded" overstates
even the perpendicular case.

**R3 — Corner buildings: the permanent area occluder.** OSM footprints
untrimmed in both builds; nothing records leg length vs footprint, so no
one knows which of the 120 trunk/primary/secondary junctions a building
blinds. Downtown pull-to-sidewalk (face at 6.55 m from Co.91 centreline)
tightens corners further. On the phone (portrait hFOV 28.7° car, junctions
lane §R3) a corner building + off-frame side arm = entry is a guess at
exactly the speeds above. Peds get the same treatment: no crossing
movement exists (junctions §R4), but a ped stepping from behind a corner
tree/building into a driver's corridor is a point-occlusion event the
current placement rules do nothing to prevent.

**R4 — Pole and fence lines run through corners by station phase.** TL
poles at 5 m (`:4063`) and 7.5 m (`:6198`) off centreline, US-72 at 12 m
(`:7283`), fences at ±8 m — spacings 30/45/48/8 m with skips only for
entrances (7–10 m) and panos. Wherever the phase lands near a junction,
a 9–10 m pole or a 1.15 m fence run stands in the corner quadrant;
fences are the worst ped-height occluders (continuous, at eye height for
a child/driver). Wires sag to ~8 m — above eye height, minor; the posts
are the risk. Hero hand-placed pairs (Bank×Lee, Wheeler, Cherry SW
corner) bypass even the phase logic.

**R5 — Signs and lights: unguarded in web, hand-placed in Blender.**
Web street lights (edge+1.5 m) and downtown blades (edge+1.2 m) have no
rejection rule at all; Blender junction signs are fixed coords
(`:6348-6349`, Bank×Lee set) — correct by eye in hero views, unchecked
as a class. Individually thin (point occluders), but a sign post at a
corner masks a ped or an approaching car's nose at the exact alignment
the driver is scanning. The AF-035 corner tree (`:3720`) is the proven
instance of the class: guard-legal, render-blocking, fixed by hand.

## Slices (reuse `_dt_clear` pattern; per-class radii)

Radii below are *proposals to tune against the proof bar*, keyed to the
widths already in code (`geo.py:391-402`, `ROAD_W`) and traffic cruise
7–12 m/s. Sight legs use stop line 8 m / 13.5 m trunk (`:10098`) plus leg
length by class.

### S — one circle per junction, generalised (the `_dt_clear` move)
Precompute junction centres town-wide in each builder (Blender: lift the
`:10048-10084` vertex-pair detection out of the downtown stage to all
`osm["roads"]`; web: from `town.roads` at the traffic graph's 2 m snap —
no new data). Reject placed trees/poles/signs/lights/fences within a
clearing radius by **max road class at the junction**:

| Junction class (max arm) | Clearing radius from centre | Applies to |
|---|---|---|
| service/track/path | 12 m (existing `_dt_clear` value) | all placed props |
| residential/tertiary | 15 m | trees, poles, fences, signs |
| secondary/primary | 20 m | trees, poles, fences, signs, lights |
| trunk / US-72 | 25 m (30 m at divided merge/kink) | all, incl. canopy-patch *edges* |

Wire the radius into the existing call sites: `_road_edge_dist` loops
(11 Blender sites), `_tail_stations`/Tier2 trees (`:3666+`), pole loops
(`:4055,6191,7279`), web loops (`game.js:3705,3735,3763`). Constants +
one precomputed set; this is the junctions lane S3 with class radii
instead of a flat 12 m.

### M — per-arm sight triangles (quadrant test, still 2D)
Replace the circle with the triangle: for each junction, per quadrant,
legs from the stop line along each arm — service 15 m, residential 20 m,
secondary 30 m, primary 35 m, trunk 45 m of *clear sight* (tune by proof
bar; legs measured from stop line, so total reach ≈ leg + 8/13.5 m from
centre). Point-in-triangle test per placement (canopy tested by its
scaled footprint corners/edge, not centre). Fences: reject the *segment*
crossing a triangle, not just posts. Buildings: report-only flag (see L)
— no footprint edits here. This catches what circles miss: the tree
30 m down the cross arm (R2) and spares the harmless tree behind the
driver that a 25 m circle would kill.

### L — pipeline audit + corner trims (data-side)
Export placements: builders dump tree/pole/sign/fence coords (trunk
point + canopy radius/scale, footprint box) to `dressing.json`-style
records — today they exist only in-loop (audit table). Offline audit per
junction×arm: clear sight distance from stop line vs building footprints
(`town.json`) and placed occluders; flag arms below class braking/gap
distance (junctions lane L10 numbers). Fixes via `overrides.json` corner
trims/footprint insets for flagged buildings only — measured trims, not
blanket setbacks. Re-run audit on every `build_world_data.py` export;
counts drift with the map, so the audit, not a frozen list, is the guard.

## Proof bar (named junction views; no new map data)

Prereq for L-counts: placement dump (M/L). Until then, proof is visual +
code-traced, per the studio render-evidence rule. Views at **driver eye
(1.2 m) at each stop line, looking left and right along the cross arm**,
plus **ped eye (1.6 m) at each crosswalk end looking along both arms**,
phone portrait for the web build:

| # | Junction (town coords) | Views | Pass bar |
|---|---|---|---|
| V1 | Wheeler×US-72 (2285,−1692) — signalised cross, trunk arms | Driver eye on Wheeler NB stop line → left/right along US-72; ped eye at SE crosswalk | No placed tree/pole/sign/fence intersects either sight leg (45 m class); building occluders inventoried by name, not silently present |
| V2 | Bank×Lee (2518.9,−2559.8) — hero tee, downtown pull zone | All 3 stop lines → cross arms; ped eye at ladder crosswalk | `_dt_clear` coverage confirmed *and* Tier2 trees/canopy/buildings checked (today: only downtown props are) |
| V3 | Lee×Rose (739,−1660) — 25° acute tee | Driver eye on the skew arm → both directions | Sight leg measured along the acute opening (not nominal width); zero placed occluders in triangle |
| V4 | Haraway×TL (706,−841) + Coleman×TL — TL corridor fences/poles | Driver eye both arms; ped eye across TL | No fence segment or pole in any quadrant triangle; TLmids pano view unchanged (regression) |
| V5 | AF-035 corner (3112,−2925) — proven offender | Driver eye on US-72 both directions | The hand-shifted tree stays out under the *general* rule (regression: rule, not nudge, clears it) |
| V6 | Ada×Church×College (2702,−2326) — skew cross + US-72 kink (1117,−2287) | All arms, driver + ped eye | Zero placed occluders in triangles; kink counts as trunk class (30 m) |
| V7 | Inventory pass (scripted, post-S) | All 408 nodes, placement dump × triangle test | 0 placed-occluder intersections town-wide (S) / per-arm legs met (M); building flags listed for L; placement-count delta per stage reported (clearing must not silently strip streets) |
| V8 | Phone acceptance | 390×844 portrait, drive-through incl. V1+V2, screen-recorded | Cross-arm vehicle/ped enters frame ≥1.5 s before junction entry at cruise (junctions lane T8 bar); driver reports seeing the approach at every named junction; zero console errors; desktop/headless = supporting evidence only |

Skipped: live renders and placement measurement (cloud/light) — every
"today" claim is code-traced or recomputed from data; no tree/pole was
counted in situ because no placement list is exported. Risk: radii/legs
above are proposals from cruise speeds and existing stop-line constants,
not measured standards — V1–V6 views are the measurement; if a leg reads
empty on too narrow a road (service lanes are 4.5 m), shrink the leg,
not the standard, and record it as a known limit.
