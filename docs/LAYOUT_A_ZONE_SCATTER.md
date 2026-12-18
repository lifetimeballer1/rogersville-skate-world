# Layout A — Lane 2: zone density + scatter (new assets only)

Five Layout A zones, each with a prop-spacing band, a hard cap, and a
weighted pool of **modeled new-pack GLBs only** (`models/manifest.json`).
Ref-only ids (sheet, no GLB — see `docs/NEW_ASSETS.md`) spawn nothing and
are rejected by the runtime sanitizer; no old/procedural stand-ins.

| Zone | Spacing | Cap | Placed | Cluster |
|---|---|---|---|---|
| Turner Lindsey Homestead | 25–60 m | 180 | 180 | yard |
| South Farm Belt | 20–50 m | 160 | 160 | field-edge |
| US-72 Strip / Downtown | 8–15 m | 260 | 260 | frontage |
| East / Lake Shallows | 20–50 m | 120 | 120 | shore |
| North Woods / County 92 | 25–60 m | 180 | 180 | grove |

- Generator: `python3 tools/build_zone_scatter.py` → `data/game/zone_scatter.json`
  (900 placements, deterministic seed `layout-a-lane2-v1`). Slots walk the
  actual `town.json` roads (read-only, exact) at the zone spacing, offset
  9–14 m to the verge; caps fill near the Layout A corridor
  (1295 → 1205 → church → strip/downtown) first, seeded spread beyond.
- Guards: >8 m road centreline, >11 m building footprints, outside water,
  30 m clear of 1295 spawn / 1205 home, 15 m clear of the guided
  1295→1205 route, ≥6 m pairwise. Confidence: `estimated` dressing.
- Runtime: `web/zone_scatter.js` sanitizes (zone/pool/ref-only/keep-clear/
  cap), then clones GLBs only within 260 m of the player, ≤40 active,
  ground-authority seated, dropped as the player moves away. No colliders,
  so scatter can never block a route or create invisible walls. Wired in
  `web/game.js` beside the placement layer; hidden with it on the Blender
  map. Debug: `__rsw.zoneScatter.debug()`.
- Tests: `tests/test_zone_scatter.py`, `tests/js/zone_scatter_test.mjs`.

Not verified: real-phone look/perf (active cap + radius are the budget,
not a measurement), GLB ground-pivot fit per prop at phone scale.
