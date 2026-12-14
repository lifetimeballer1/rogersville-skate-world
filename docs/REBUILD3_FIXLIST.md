# Rebuild #3 fixlist — from MAP_COMPLETENESS_AUDIT (rebuild #2 artifacts)

Evidence: `scripts/audit_map_completeness.py` re-run 2026-12-14 against the
rebuild-#2 plain GLB (12:01) and current `web/blender_buildings.json`
(extracted 12:05 from that GLB — the audit doc's "rects predate GLB" caveat
no longer applies). Headlines unchanged: buildings 78.5% covered,
corridor roads 74.9%, ghosts 488/1,878. This doc groups the gaps into
fix batches for the MODELS lane; nothing here is fixed yet.

## Frontage residual (slice-6 pull, current verifier state)

Tier2 pull (slice-13, `blender_scene.py:3218-20`) landed before rebuild #2:
masses for 181/182/183/189 **are** at their pulled centres in the GLB
(kenney piece centroids within ~2–6m of predicted pulled centres).
Remaining failures are extractor-side, not builder-side:

- **642668949 PASS** (rect front 6.4m, target 6.55m).
- **642669181 PASS (borderline)** — front 7.5m (+1.0m, at tolerance edge).
- **642669183 FAIL by 1.2m** — front 7.7m vs 6.55m target: Kenney template
  base dims differ from footprint-box dims, so the pulled face lands ~1.2m
  behind the sidewalk line. Decision (MODELS/owner): widen verifier
  tolerance to ±1.5m or pull by template dims, not footprint dims.
- **642669182 FAIL** — mass pulled (kenney_g pieces cen 1.9m from predicted
  centre, mostly flat h≈0 pieces + one h=2.51 strip), but the extractor's
  frontage-union intersect test uses the *unpulled* footprint bbox, which
  the pulled mass (49.8m away) does not intersect; only the overlay strip
  rect survives (pred_in=False, area ratio 0.09).
- **642669189 FAIL** — mass pulled (kenney_a pieces cen 3.1m from predicted
  centre, heights 1.89–1.95m rejected by `HEIGHT_MIN=2.2` in normal
  classify); union step again keys off the unpulled footprint.

Fix batch F0 (extractor lane): in the frontage union step, test clusters
against the **pulled** footprint (footprint shifted by a replicated
`_sidewalk_pull`, as `tools/verify_rebuild.py` now does), not the original.

## Missing buildings inside the terrain extent (200)

By stage filter (replicated Tier1/Tier2 gates on OSM data): **191 of 200 are
outside `FOCUS_RECT`** (`blender_scene.py:105`, x[-700,3900] y[-3500,1900])
— Tier2 loop skips them unless they qualify as tail buildings
(`:3205-10`: outside focus but inside `TERRAIN_RECT` and <62m from a tail
line). 196/200 classify tier2 (`geo.py:369-388` zones at `:274-277`), so the
Tier1 loop never sees them (`:2754`). Only 3 are pano-guarded.

Clusters (150m linkage, ranked by distance to spawn/downtown = visibility):

| # | n | centre | dSpawn | cause hypothesis |
|---|---|---|---|---|
| C1 | 84 | (4211,-3199) | 1.9km | East US-72 corridor, outside FOCUS xmax=3900; 40 are US-72 frontage by the <62m rule but Tier2 tail gate (`:3206-08`) still skips most — tail lines don't cover this stretch |
| C2 | 27 | (5090,-3313) | 2.8km | Same east tail, farther out (backdrop) |
| C3 | 5 | (2259,-3045) | 21m | Downtown frontage cluster around spawn pano: 3 of 5 **pano-guarded** (`_pano_in_footprint :173-186`, pad 12m) — skipped by Tier1 (`:2760`), Tier2 (`:3216`) and overlay (`:9285`), so they have no mass anywhere; the other 2 are 182/189 (pulled, see F0) |
| C4 | ~55 in 8 clusters | north y>1900 (x -600…5400) | 5–8km | Outside FOCUS ymax=1900; Tier2 tail gate only. Includes the Co92 north-terminus neighbourhood (player-visible from spot 7) |
| C5 | 4 singles | (1867,-2569), (3169,-2864), (2663,-2162), (1047,-1767) | 0.6–1.8km | Tier1-classified, in-focus, not pano-guarded. 642670833 is the known nave-vs-big-polygon centroid artifact (not a real miss). The other 3 are likely audit-centroid vs builder box-centre divergence on irregular polygons — verify by render before treating as gaps |

142 further missing buildings lie **outside the terrain extent** entirely
(x>6100 / y<−3512 / y>4500): no GLB is built there by design; the question
is whether `buildings.json` should keep corridor records the terrain never
covers (data-lane decision, not MODELS).

Fix batches for MODELS: **F1** east tail extension (C1: extend Tier2 tail
lines along US-72 east or raise FOCUS xmax for the Tier2 gate — highest
visibility of the outside-focus groups); **F2** north clusters (raise FOCUS
ymax for Tier2 gate or add Co92 tail line); **F3** pano-guarded downtown
holes (owner decision: build with pano-safe massing at ≥12m setback, or
accept the R23 keep-out holes); **F4** verify C5 singles by render, likely
no-ops.

## Corridor roads missing (68 of 271; backdrop 188 more are data-only)

By class: residential 34, service 18, tertiary 12, living_street 1,
trunk 1, unclassified 1, primary 1. Root cause is the stage-1 clip:
`clip_polyline_to_rect(pts, *FOCUS_RECT)` (`blender_scene.py:1641`) — every
missing corridor record's centroid sits outside FOCUS_RECT (east x>3900
pieces of Lee St/Don Hatch/Co165, north y>1900 Co92/53/55/96/119/123/51/76,
west x<−700 Co92), so no road job is ever created. Nearest built alternative
is 13m away for the Lee St east piece (`osm/way/7785030`, ribbon ends at the
rect edge) and 50–175m for the Don Hatch/east cluster — i.e. the built road
network visibly stops at the rect boundary. One finite near-miss:
`osm/way/1540085624` tertiary Co92 at (1468,1670), max sample distance
12.9m vs 6.1m tolerance — ribbon likely exists in a non-"Roads"-named mesh
or offset; check before rebuild #3.

Fix batch F5 (with F1/F2): widen the stage-1 clip rect (or clip to
`TERRAIN_RECT` for road jobs) so corridor pieces east/north/west of
FOCUS_RECT get ribbons into the empty terrain the stages already grade.

## Ghost rects (488/1,878 >10m from any footprint)

Top-10 largest, classified against current GLB components (all from the
current build — no stale rects in the top 10):

- **Legit GLB-only masses (6):** ghosts 1–4 are `Tier2_metal_barn` masses
  (431–796m² components at (294…359,−2683…−2660) and (483…519,−2231…−2166))
  — Tier2 tail buildings built outside the corridor polygon that
  `buildings.json` filters by (`build_buildings` corridor check), so they
  have collision but no data footprint. Correct collision; data-side fix is
  to let `buildings.json` include tail buildings (data lane).
- **Questionable (2):** ghosts 5–6 are `Tier1_Skate_Plazas_And_Pads` pieces
  (243m² rects inside a 1,656m² plaza pad at (1101…1119,−1101…−1075)) —
  flat skateable pads emitting collision rects is wrong; extractor should
  exclude them (name token or height — they pass `HEIGHT_MIN` via raised
  pad edges). Extractor-lane fix, batch F6.
- **Legit masses, offset footprints (4):** ghosts 7–10 are
  `Tier1_Rogersville_Buildings` masses (103–195m²) whose OSM polygons sit
  >10m away — footprint-box recentring on irregular polygons. Collision
  matches the visible mass; accept.

The remaining ~478 ghosts follow the same three patterns at smaller sizes
(metal-barn/tail masses, plaza pieces, offset Tier1 masses); re-running
`audit_map_completeness.py` after F6 will recount.

## Suggested rebuild-#3 order

F0 (extractor pulled-footprint union) → F6 (plaza exclusion) → F1/F2/F5
(FOCUS/tail extensions, MODELS) → F3 owner call on pano holes → F4 verify
singles by render. Re-run `verify_rebuild.py` + this audit after each batch;
frontage should read 5/5 PASS once F0 lands, with 183's +1.2m template-dims
offset either accepted by tolerance or fixed by pulling on template dims.
