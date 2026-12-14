# Base-building module API (`web/base.js`)

Standalone survival-workstream module. **No `docs/SURVIVAL_DESIGN.md` existed**
when this was written, so the module follows the survival brief alone.
Scene-only: it owns no DOM, no pointer listeners and no inventory. The caller
(game or test harness) owns buttons/pointer and **must display every
`onMessage` on screen** — the module never writes to the console itself.

## Construction

```js
import { createBaseSystem } from './base.js'; // adjust path for the game

const base = createBaseSystem({
  THREE,                                   // the game's three module namespace
  scene,                                   // THREE.Scene to add meshes to
  sampleGround: (x, y) => zUp,             // REQUIRED, see "sampling adapter"
  storage: localStorage,                   // localStorage-like {getItem,setItem,removeItem}
  getPlayerPos: () => ({ x, y }) | null,   // optional, see below
  storageKey: 'rsw.base.v1',               // optional; this is the default
});
const ok = await base.ready;               // true = sites/pieces json loaded
base.onMessage((m) => showOnHud(m));       // {level:'error'|'info'|'ok', reason, message, ...}
```

- Constructor throws only when `{THREE, scene}` are missing. Storage and
  sampling failures are reported via `onMessage`, never thrown.
- Data files are fetched relative to the module URL
  (`../data/game/base_sites.json`, `../data/game/base_pieces.json`), so the
  game must be served from the repo root like `index.html` is. Fetch/parse
  failure → `onMessage` error (`reason: 'load'`), `ready` resolves `false`,
  and every placement is refused with `reason: 'not-ready'`.
- `sampleGround(x, y)` takes **scene metres** `(x east, y north)` and returns
  up-metres. This module maps to THREE `(x, up, -y)` internally.
- `getPlayerPos()` returns `{x, y}` in scene metres, or `null`. When it
  returns a point inside a candidate footprint, placement is refused
  (`player-in-footprint`). When absent/always null, that check is skipped.

### Sampling adapter for the main game

`web/game.js` keeps terrain height in the module-level `groundHeight(x, y)`
(scene metres in, up-metres out — see `sampleGroundGrid` /
`sampleElevation` there). **Do not wire `groundHeight` directly**: in the
game it falls back to the DEM sampler when the baked grid returns NaN
(`web/game.js:4793-96`), so outside-grid/sentinel samples come back finite
and the module's `no-ground` refusal never fires. Wire the grid sampler
directly instead (it returns NaN outside the grid and on sentinel cells,
`web/game.js:98-112`); the arrow reads the live binding, so creating the
system before the grid fetch resolves only yields early `no-ground`
refusals, which is the honest behaviour:

```js
const base = createBaseSystem({
  THREE, scene,
  sampleGround: (x, y) => sampleGroundGrid(x, y), // grid-only; NaN = no-ground
  storage: localStorage,
  getPlayerPos: () => ({ x: player.x, y: player.y }),
});
base.onMessage((m) => hudToast(m.message, m.level === 'error'));
```

The module treats non-finite samples as `no-ground` refusals, by design —
with the grid-only adapter that is exactly what sentinel/outside-grid
cells produce.

## Call order

```
const ok = await base.ready;
base.onMessage(cb);        // before enter(), so load errors are visible
base.load();               // restore save (no-arg) — see Persistence
base.enter();              // activates placement + ghost
// per frame: base.update(dt);
// pointer move: base.setGhostWorld(x, y)   (scene metres, from your raycast)
// click/tap:    base.tryPlaceAt(x, y)      (uses ghost type/rot)
// palette btn:  base.setGhostType('fence'); base.rotateGhost();
// select btns:  base.selectAt(x, y); base.removeSelected(); base.rotateSelected();
base.exit();               // hides ghost, refuses placement
```

`tryPlace`/`tryPlaceAt` refuse with `not-active` unless `enter()` was called
and `exit()` was not. `load()`/`serialize()` work in either state.

## Grid, sites, validity

- One site at a time (first record in `base_sites.json`). The shipped site is
  a 12×16 m rectangle around scene metres **(2180, −2650)** (US-72 strip),
  `"conf": "estimated"`, `"note": "placeholder, needs visual approval"` —
  never treat it as checked/measured.
- Grid: 2.0 m cells local to the site origin (polygon min corner). A piece
  `cell` is its centre in grid units: `centre = origin + (cell + 0.5) * 2.0`.
  Integer cells are coarse 2 m cell centres; pointer placement
  (`cellAt`/`setGhostWorld`) snaps to quarter-cells (0.5 m) so 1×1 pieces and
  fences can share a coarse cell. Rotation is 90° only (`rot` 0 or 1).
- Validity, checked in this order (`validate()` returns the first failure):
  1. `not-ready` — data not loaded.
  2. `unknown-type` — no json record or no builder for the type.
  3. `bad-data` — malformed `cell`.
  4. `cap` — 64 pieces already placed.
  5. `outside-site` — any footprint corner outside the site polygon
     (boundary counts as inside).
  6. `overlap` — footprint rect intersects a placed piece (edge-touching OK).
  7. `no-ground` — no `sampleGround`, or it returned NaN/non-finite at a
     footprint corner/centre.
  8. `slope` — ground height range over corners+centre > 0.6 m.
  9. `player-in-footprint` — `getPlayerPos()` inside the footprint.

Ghost: one transparent box sized to the footprint — green when valid, red
when blocked, with the short reason delivered via `onMessage`
(`{ghost: true, type, cell, rot}`) whenever the state changes. The ghost is
**excluded from the draw-call count below**.

## Rendering / draw calls

Geometry is merged **per material** (palette: wood, cloth, metal, stone,
soil — 5 `MeshLambertMaterial`s) and rebuilt only on change.
`getDrawCalls()` returns the **tracked number of merged system meshes in the
scene graph** (≤5, ghost excluded) — it is *not* `renderer.info.render.calls`,
which counts the whole scene. Hard cap: 64 pieces.

## Persistence

After every successful place/remove/rotate/reset the module saves to
`storage` under `rsw.base.v1` (exceptions → `onMessage` `storage` error,
game continues in-memory). Save shape — nothing else is stored:

```json
{ "version": 1, "siteId": "us72-strip-placeholder",
  "pieces": [ { "type": "fence", "cell": [1, 2], "rot": 0, "hp": 80 } ] }
```

- `serialize()` returns exactly that shape (deep copy).
- `load()` (no arg) reads storage; `load(data)` accepts a `serialize()` shape.
  **Site switching is not supported**: the active site is always the first
  record in `base_sites.json`, and data whose `siteId` differs from it is
  rejected (`bad-data`, layout unchanged). Switching sites needs a
  `selectSite`-style extension — it does not exist today.
  Wrong version/shape/site → `onMessage` `bad-data` error, no throw, current
  layout unchanged. Unknown types / malformed cells / over-cap entries are
  skipped and reported once. Corrupt JSON in storage → `bad-data` error.
- `reset()` clears all pieces and saves the empty layout.

## Methods

| method | notes |
|---|---|
| `ready` (Promise\<boolean\>) | resolves when sites/pieces load (false on failure) |
| `isLoaded()`, `getSite()`, `listTypes()`, `listPieces()`, `getPieceCount()` | data listings (copies) |
| `enter()` / `exit()` / `isActive()` | placement gate; exit hides ghost |
| `update(dt)` | per-frame; re-validates ghost at last pointer position |
| `setGhostType(type)` / `getGhostType()` | palette selection (module owns no buttons) |
| `setGhostWorld(x, y)` / `clearGhost()` / `getGhost()` | scene-metre pointer position → snapped cell + validity |
| `rotateGhost()` (alias `rotate()`) | 90° ghost rotation |
| `validate(type, cell, rot, ignoreIndex?)` | pure check → `{ok, reason, message, ...}` |
| `footprint(type, cell, rot)` / `cellAt(x, y)` (alias `worldToCell`) | geometry helpers |
| `tryPlace(type, cell, rot)` / `tryPlaceAt(x, y)` | place; saves; `onMessage` result |
| `selectAt(x, y)` / `getSelected()` | topmost piece whose footprint contains the point |
| `removeSelected()` / `removeAt(x, y)` / `removeLast()` | removal; saves |
| `rotateSelected()` / `rotateAt(x, y)` | rotate placed piece in place if still valid |
| `serialize()` / `load(data?)` / `save()` / `reset()` | persistence |
| `getDrawCalls()` / `getMeshCount()` | tracked merged meshes, ghost excluded |
| `onMessage(cb)` → unsubscribe | all errors/info/results; shapes below |

Messages: `{level, reason, message, type?, cell?, rot?, index?, ghost?, slope_m?, conflictsWith?}`.
Reasons enum (also exported as `BASE_REASONS`):
`ok, not-ready, not-active, unknown-type, outside-site, overlap, slope,
no-ground, player-in-footprint, cap, no-selection, bad-data, storage, load`.

## Adding a piece type

1. Add a record to `data/game/base_pieces.json`:
   `{type, label, w, d, h, cost:{wood|cloth|metal:n}, hp}` (metres; `h` is
   only the ghost height).
2. Add a builder in `base.js` `BUILDERS` keyed by the same `type`, returning
   flat parts `{mat, kind:'box'|'cyl'|'cone', size, pos:[a, baseUp, b], rot?}`
   in local metres (`a` along `w`, `b` along `d`) using only the 5 palette
   materials — a sixth material raises the ≤5 draw-call ceiling.
3. Records without a builder are ignored with an `unknown-type` message;
   builders without a record cannot be placed either.

Costs/HP live only in the json; the module does **not** charge inventory —
the caller checks affordability (e.g. `listTypes()` costs) before offering a
type, and deducts/refunds on the **`tryPlace*`/`remove*` return values**
(`ok:true`), not on `onMessage` `ok` alone: place, remove and rotate all
emit `reason:'ok'`, and `tryPlace` saves *before* its ok message fires, so
a storage failure still returns ok — deducting on the message would charge
for a piece that only exists in memory (private-mode/quota case). Refund
symmetrically on a successful remove return.

## Integration notes for the game.js owner

1. Create the system after the terrain sampler exists (see adapter above);
   pass `getPlayerPos` from the live player state.
2. Route pointer: your raycast gives a ground point — convert to scene
   metres `(x, y)` (game already works in that frame: `pos.y` is the scene
   north coordinate) and call `setGhostWorld` on move, `tryPlaceAt` on
   tap/click, `selectAt` on tap without a ghost type.
3. Palette/buttons stay in the game's HUD; `setGhostType` + `rotateGhost`
   are the only calls needed. Show every `onMessage` (the game already has a
   toast/HUD pattern) — failures must never be console-only.
4. Call `load()` once after `ready`, `enter()`/`exit()` with your build-mode
   toggle, and `update(dt)` in the main loop.
5. `renderer.info` will include ≤5 extra calls from this module (plus the
   ghost while aiming); budget accordingly on the phone target.

## Known limits

- Single active site (first in file); no multi-site switching API yet.
- Axis-aligned footprints only (90° rotation); overlap is AABB, so rotated
  pieces are exact but diagonal placement is impossible.
- Ground slope is sampled at corners+centre only; a spike between samples
  is missed. Pieces sit at centre height −0.03 m.
- No damage/decay: `hp` is stored and restored, never changed by the module.
- No collision registration with the skate physics — fences/gates are visual
  until the game adds colliders from `listPieces()`.
- Storage failure (private mode/quota) keeps the base in memory only and
  reports `storage` errors; it does not retry.
- Fractions: `cell` values from pointer placement are multiples of 0.25
  (0.5 m); API callers may pass any finite numbers.
