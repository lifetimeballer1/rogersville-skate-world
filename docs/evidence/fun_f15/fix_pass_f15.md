# F15 fix pass — the risk-2 route cache on the road

**Finding fixed:** `f15-route-cache` (the boss's call from F12) was declared
`kind: 'house'`, so the boot pipeline
`planLootPlaces({ fixedPlaces })` → `relocateLootIndoors(...)` moved it into
building 370 as an interior cupboard (`Check Cupboard` at 110.33, −675.48,
`access: 'interior'`, plus child `f15-route-cache:c1`). No scavenge prompt
existed at (88, −657).

## Root cause

`web/loot_interiors.js` `relocateLootIndoors` relocates every place of kind
`house` / `store` / `shed` into the nearest building footprint; it had no guard
for fixed places, and the route cache was a `house` kind.

## Fix

- `web/loot_interiors.js`: `relocateLootIndoors` skips any place with
  `fixed: true` ("Never relocate a fixed place indoors"). Narrow: other
  house/shed places still go indoors (`shed:f35722da` at 108.72, −675.48).
- `web/f15_pacing.js`: `ROUTE_CACHE` kind `house` → `container`, label
  `The Leaning Oak cache` → `Leaning Oak cache` so the loot prompt reads
  "Search the Leaning Oak cache · LOUD 15 m" (it was "Search the The …").
  Risk 2, noise 15 and the spot stay as declared (fixed place honours them).
- `docs/design/F15_UNLOCK_TABLE.md`: row updated to kind `container` (ground),
  label, and the relocation guard.
- Tests: `tests/js/f15_pacing_test.mjs` 609 → **615 checks** (kind assertion +
  full pipeline `planLootPlaces` → `relocateLootIndoors` regression: cache stays
  at (88, −657), ground, risk 2, noise 15, label, fixed, no buildingIndex /
  container / door, no `:c1` child, other places still relocate, source guard).
  `tests/js/fun_smoke_test.mjs` `f15-route-cache-landmark` extended (kind,
  coords, `place.fixed` guard in `loot_interiors.js`, regression present in the
  f15 test, relocation call present) → **70 checks, 0 failed**.

## Live re-check (390×844, coarse-pointer probe, fresh profile, day 1)

- `lootDirector().listPlaces()`: `{id:'f15-route-cache', x:88, y:-657,
  access:'ground', risk:2, noiseRadius:15, label:'Leaning Oak cache',
  visualKind:'duffel', fixed:true}`, no `buildingIndex`, no `container`, no
  child ids.
- Prompt at (88, −657): `Search the Leaning Oak cache · LOUD 15 m · find
  metal, wood, cloth` (Use orb `#rsw-use` 328,658 48×48).
- Taken with `__rsw.pressUse()` (the handler behind the `#rsw-use` orb; a raw
  mouse click in the cloud rig did not reach the iframe orb): toast
  `Found 1 parts, 2 fuel · Rare` after the 0.4 s search; `nearby()` then null
  and the prompt back to `Use`.
- Shots: `f15_fix_route_cache_prompt.png`, `f15_fix_route_cache_taken.png`,
  `f15_fix_leaning_oak.png` (taken beside the oak at 86, −650; framing not
  re-judged without an image viewer — `f15_landmark_leaning_oak.png` stays the
  verified prop shot).
