# Doors contract — audit report

Brief: `workspace/proactivity/roger-water-doors-swarm-brief.md` (doors lane).
Rule: every **enterable** new-asset building gets a functional door belonging
to that asset — leaf/pivot in the asset contract, Use prompt in range,
open/close animation around the hinge, collision follows the leaf, state
persists per building, boarded/locked variants distinct. Buildings that are
not enterable must be reported as texture/merged-door only, not silently
left looking enterable.

## Enterable assets: functional doors

Contract data lives in `web/doors.js` (`DOOR_CONTRACTS`); acceptance tests in
`tests/js/doors_functional_test.mjs` + `tests/test_doors_functional.py`.

| Asset | Hinge | Leaf | Swing / open angle | Prompt | Collision | Persists |
|---|---|---|---|---|---|---|
| `base-door` (buildable door, tiers 1-3) | +X jamb (asset x = +0.5) | 0.94 x 1.98 m in a 1.2 x 2.2 m frame, fitted to the 2 x 0.3 m edge | toward +Z (inside), 1.85 rad, ~0.6 s swing | context Use / E within 2.4 m, "Open door" / "Close door" | closed blocks the 2 m edge, open clears it | per site + piece cell/rot (saved gate state) |
| `base-house` front door | south jamb (local z = +0.58) | ~1.16 x 1.9 m in the authored east-wall opening | outward to street, 1.15 rad, ~0.4 s swing | context Use / E within 2.4 m, "Open front door" / "Close front door" | closed/barricaded blocks the door rect, open clears it | `doorOpen` + barricade tier/hp (saved house state) |

Notes:

- The `base-house` GLB has no separable door node: the leaf is baked into
  the merged `BaseHouse_Paint`/`BaseHouse_ink` meshes (247 triangles in the
  leaf box). The game extracts those triangles into a hinge pivot at swap
  time (`splitMergedLeaf` in `web/doors.js`), so the asset's own leaf swings
  — no floating prop, no painted-on door. A future split GLB with leaf
  children under `front_door` is used directly.
- The `base-door` GLB is part-mesh authored; frame nodes stay, leaf nodes
  hinge. If the GLB is absent/drifted, the hinged placeholder door (same
  footprint and swing) is used instead.
- Boarded variant: house barricade tiers 1-3 are distinct from a working
  door — the prompt offers no toggle while boarded and `setDoorOpen` is
  refused until the boards break. Buildable doors have no boarded variant
  (barricade is a separate piece).
- Prompt UI reuses the existing context-Use button label (no new HUD
  element, so no new HUD overlap). Phone check on the 1295 -> 1205 route is
  still outstanding: no phone/browser verification was available in this
  lane. The 1205 white house itself is currently a claim site over the
  existing town building (solid, not enterable); the enterable house asset
  is `base-house`. Swapping `base-house` in at 1205 is a separate known gap.

## Placed new-asset buildings: not enterable (texture/merged doors)

These placements (`data/game/building_overrides.json`) are solid footprints
with no interior and no enterable designation in the game. Their doors are
visual only and must not be read as enterable until a lane gives them an
interior, an opening in the collider, and a door contract like the table
above. Door-node counts are from the shipped GLBs.

| Building | GLB form | Collider | Door nodes | Door status |
|---|---|---|---|---|
| `apartment-block` | merged Paint/ink (door nodes are markers, leaf baked in) | solid footprint | 3 | not enterable — texture/merged door only |
| `bank-the-vault` | merged Paint/ink (door nodes are markers, leaf baked in) | solid footprint | 2 | not enterable — texture/merged door only |
| `char-and-grill` | merged Paint/ink (door nodes are markers, leaf baked in) | solid footprint | 8 | not enterable — texture/merged door only |
| `commercial-storefront` | merged Paint/ink (door nodes are markers, leaf baked in) | solid footprint | 15 | not enterable — texture/merged door only |
| `country-church` | merged Paint/ink (door nodes are markers, leaf baked in) | solid footprint | 5 | not enterable — texture/merged door only |
| `cypress-savings-bank` | merged Paint/ink (door nodes are markers, leaf baked in) | solid footprint | 9 | not enterable — texture/merged door only |
| `deli-mile` | merged Paint/ink (door nodes are markers, leaf baked in) | solid footprint | 15 | not enterable — texture/merged door only |
| `farmhouse` | no GLB yet (ref-only) | solid footprint | — | not enterable |
| `fire-station` | part meshes (separable door parts) | solid footprint | 9 | not enterable — texture/merged door only |
| `fishing-pier` | part meshes (separable door parts) | no collider (open structure) | 0 | not enterable — texture/merged door only |
| `garage-shed` | merged Paint/ink (door nodes are markers, leaf baked in) | solid footprint | 21 | not enterable — texture/merged door only |
| `high-school` | merged Paint/ink (door nodes are markers, leaf baked in) | solid footprint | 14 | not enterable — texture/merged door only |
| `lakeside-cabin` | merged Paint/ink (door nodes are markers, leaf baked in) | solid footprint | 8 | not enterable — texture/merged door only |
| `metal-barn` | merged Paint/ink (door nodes are markers, leaf baked in) | solid footprint | 18 | not enterable — texture/merged door only |
| `mobile-home` | merged Paint/ink (door nodes are markers, leaf baked in) | solid footprint | 5 | not enterable — texture/merged door only |
| `orchard-coop-stand` | part meshes (separable door parts) | solid footprint | 2 | not enterable — texture/merged door only |
| `park-pavilion` | merged Paint/ink (door nodes are markers, leaf baked in) | no collider (open structure) | 0 | not enterable — texture/merged door only |
| `pinewood-outlet` | merged Paint/ink (door nodes are markers, leaf baked in) | solid footprint | 23 | not enterable — texture/merged door only |
| `public-library` | part meshes (separable door parts) | solid footprint | 14 | not enterable — texture/merged door only |
| `ranch-house` | part meshes (separable door parts) | solid footprint | 18 | not enterable — texture/merged door only |
| `redrock-fuel` | part meshes (separable door parts) | solid footprint | 7 | not enterable — texture/merged door only |
| `school-gym-the-gym` | merged Paint/ink (door nodes are markers, leaf baked in) | solid footprint | 3 | not enterable — texture/merged door only (baked front double and back single door; no functional door) |
| `self-storage` | merged Paint/ink (door nodes are markers, leaf baked in) | solid footprint | 30 | not enterable — texture/merged door only |
| `shoals-tire-and-wheel` | merged Paint/ink (door nodes are markers, leaf baked in) | solid footprint | 7 | not enterable — texture/merged door only |
| `sombrero-express` | merged Paint/ink (door nodes are markers, leaf baked in) | solid footprint | 8 | not enterable — texture/merged door only |
| `sunshine-car-wash` | merged Paint/ink (door nodes are markers, leaf baked in) | solid footprint | 10 | not enterable — texture/merged door only |
| `survivor-camp` | no GLB yet (ref-only) | solid footprint | — | not enterable |
| `town-hall` | no GLB yet (ref-only) | solid footprint | — | not enterable |

`fishing-pier` and `park-pavilion` are open structures (no door, no
collider). `farmhouse`, `survivor-camp` and `town-hall` placements have no
GLB yet (ref-only), so no door exists at all.

## Acceptance checklist (enterable assets)

- [x] Door present and belongs to the asset (leaf extracted/posed from the
      asset's own geometry, seated in its opening)
- [x] Prompt shows within range (context Use label + E key), none when
      barricaded or out of reach
- [x] Opens with hinge animation; player can pass (collider cleared)
- [x] Closes with hinge animation; collision correct in both states
- [x] State persists per building/piece across save/load
- [x] No new HUD element (existing Use button), so no new prompt overlap
- [ ] Phone check 1295 -> 1205 route, then strip buildings — **not done**,
      needs a real phone/browser pass
