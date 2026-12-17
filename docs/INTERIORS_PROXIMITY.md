# Interiors proximity — Layout A

Lane: interiors proximity. Own PR, do not merge from the lane.
Base: `416a307` (Layout A #152 + visual consumer #158 merged).
Actual Rogersville roads are untouched; buildings are the Layout A
placements (close to real footprints, not exact); new assets only.

## What it does

`web/interiors_proximity.js` dresses the interiors of enterable Layout A
buildings with new-asset props, but only while the player is near:

- **Records, not meshes.** 2,423 of the 2,536 placements are enterable
  (dwelling 953: ranch-house/mobile-home/lakeside-cabin/apartment-block;
  shop 338: commercial-storefront/deli-mile; storage 1,132:
  garage-shed/metal-barn/self-storage). The 113 open orchard-coop-stands
  have no interior and are excluded. Landmarks (base-1205, church, …)
  stay owned by their own systems.
- **Proximity set.** Spatial hash over anchors; `update(x, y)` loads
  interiors within 45 m of the building edge, unloads past 60 m
  (hysteresis), caps at the 8 nearest. Each interior has 3–5 props, so
  at most 40 instances are ever submitted, in one `InstancedMesh` per
  prop model part. Small moves (<5 m) do not retoggle.
- **Deterministic plans.** Seeded from the placement id (`web/prng.js`):
  same house, same interior, every device and visit. Props sit against
  the room walls (room = footprint capped at 16 m, inset so props stay
  inside when the editable-fit scale clamped), centre door aisle kept
  clear, prop ids cycle a seeded pool shuffle (no three-fridge houses).
- **New assets only.** Pools are modeled ids from `models/manifest.json`:
  `loot-fridge`, `loot-duffel`, `loot-crate`, `base-bedroll`,
  `loot-toolbox`, `loot-fuelcan`, `base-workbench`. A missing prop GLB
  spawns nothing for that prop — no old procedural stand-in.
- **Only spawned buildings.** Wired with `activeIds:
  layoutVisual.activeIds`, so a building whose new model failed to load
  (old building stayed) gets no interior dressed inside it.
- **Ground authority.** Props seat at the anchor's ground height +0.04 m
  and reseat when the authority upgrades, like the visual consumer.

## Contract for the doors / loot lanes

- `nearest(x, y, maxEdgeM)` — nearest enterable interior by edge
  distance, for the walk-up prompt.
- `interiorAt(x, y)` — the interior whose room contains the point
  ("player is inside"), or null.
- `searchSpots()` — live prop positions inside loaded interiors.
  Deliberately **not** wired into loot yet: the door cache remains the
  search point until buildings are enterable, so loot is never doubled.
- `activeColliders()` — prop footprints as rotated rects. Exposed, not
  wired into `extraColliders`: building colliders are still the solid
  town footprints, so prop colliders would sit inside them.

## Honest limits

- Buildings are not enterable yet (solid colliders; the doors lane owns
  entry, starting with the base house). Today interiors are seen through
  openings and are ready the moment a door opens — that is the point of
  loading them at 45 m rather than on entry.
- Prop placement uses the placement footprint, not the GLB's interior
  walls; a model whose walls sit well inside its footprint could show a
  prop clipping a wall. The 16 m room cap + wall inset reduce this, but
  it needs a phone visual pass on the 1295→1205 route and downtown.
- No interior lighting/floor treatment in this lane; props receive
  shadows but do not cast (inside a building, saves the shadow pass).

## Tests

- `node tools/test_interiors_proximity.mjs` — real layout data:
  manifest-only prop ids, deterministic/aisle/separation plan checks,
  proximity load/hysteresis/unload, cap bounds, nearest/inside,
  ground reseat, activeIds gate, missing-GLB behaviour.
- `tests/test_interiors_proximity.py` — node suite + game wiring +
  new-assets-only pool check.
