# Base-building module API (`web/base.js`)

Standalone survival-workstream module. The survival design lives in
`docs/SURVIVAL_DESIGN.md`; this module was written first and the shell design
is in `docs/SURVIVAL_SHELL_DESIGN.md`. Scene-only: it owns no DOM, no pointer
listeners and no inventory. The caller (game or test harness) owns
buttons/pointer and **must display every `onMessage` on screen** — the module
never writes to the console itself.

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

- One active site at a time. `listSites()` returns every record; `selectSite(id)`
  switches the active site and clears the current layout (archive it first with
  `serialize()` if you need it). A save whose `siteId` differs is rejected by
  `load()`. The shipped site is a 12×16 m rectangle around scene metres
  **(2180, −2650)** (US-72 strip), `"conf": "estimated"`,
  `"note": "placeholder, needs visual approval"` — never treat it as
  checked/measured; the shell labels it `preview`.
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

After every successful place/remove/rotate/reset/gate change the module saves
to `storage` under `rsw.base.v1` (exceptions → `onMessage` `storage` error,
game continues in-memory). Save shape — nothing else is stored:

```json
{ "version": 1, "siteId": "us72-strip-placeholder",
  "pieces": [ { "type": "gate", "cell": [1, 2], "rot": 0, "hp": 120, "open": false } ] }
```

- `serialize()` returns exactly that shape (deep copy). Every piece has
  `open`; only gates use it. An old save without `open` loads as closed.
- `load()` (no arg) reads storage; `load(data)` accepts a `serialize()` shape
  for the active site. `selectSite(id)` switches sites; it saves an empty
  layout for the new site, so the caller must archive the old layout before
  switching and call `load(archive)` then `save()` after restoring one.
  Data whose `siteId` differs from the active site is rejected (`bad-data`,
  layout unchanged). Wrong version/shape/site → `onMessage` `bad-data` error,
  no throw, current layout unchanged. Unknown types / malformed cells /
  over-cap entries are skipped and reported once. Corrupt JSON in storage →
  `bad-data` error. `SAVE_MIGRATIONS` is the version-bump shim; it is empty
  at version 1.
- `reset()` clears all pieces and saves the empty layout.
- Gate state is a piece field: `listPieces()` and `getSelected()` expose
  `open`. `setGateOpen(index, open)` and `toggleGate(index)` change it, save,
  rebuild the meshes and emit `info`/`ok`. A non-gate index returns
  `not-gate`; an out-of-range index returns `no-selection`.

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
| `selectAt(x, y)` / `getSelected()` / `clearSelection()` | topmost piece whose footprint contains the point; clear the selection after a palette choice |
| `listSites()` / `selectSite(id)` | site list; switch the active site (clears that site's live layout) |
| `removeSelected()` / `removeAt(x, y)` / `removeLast()` | removal; saves |
| `rotateSelected()` / `rotateAt(x, y)` | rotate placed piece in place if still valid |
| `setGateOpen(index, open)` / `toggleGate(index)` | change a gate, save, rebuild; `{ok,index,open}` |
| `serialize()` / `load(data?)` / `save()` / `reset()` | persistence |
| `getDrawCalls()` / `getMeshCount()` | tracked merged meshes, ghost excluded |
| `onMessage(cb)` → unsubscribe | all errors/info/results; shapes below |

Messages: `{level, reason, message, type?, cell?, rot?, index?, open?, ghost?, slope_m?, conflictsWith?}`.
Reasons enum (also exported as `BASE_REASONS`):
`ok, not-ready, not-active, unknown-type, outside-site, overlap, slope,
no-ground, player-in-footprint, cap, no-selection, not-gate, bad-data, storage, load`.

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
   are the usual calls. For a selected gate, call `toggleGate(index)` and
   update the button from its `open` result. Show every `onMessage` (the game
   already has a toast/HUD pattern) — failures must never be console-only.
4. Call `load()` once after `ready`, `enter()`/`exit()` with your build-mode
   toggle, and `update(dt)` in the main loop.
5. `renderer.info` will include ≤5 extra calls from this module (plus the
   ghost while aiming); budget accordingly on the phone target.

## Known limits

- One layout is live at a time; the caller owns per-site archives. `selectSite`
  clears the new site's live layout and saves it empty, so archive first.
- Axis-aligned footprints only (90° rotation); overlap is AABB, so rotated
  pieces are exact but diagonal placement is impossible.
- Ground slope is sampled at corners+centre only; a spike between samples
  is missed. Pieces sit at centre height −0.03 m.
- No damage/decay: `hp` is stored and restored, never changed by the module.
- No collision registration inside this module. The shell's
  `web/base_colliders.js` appends solid pieces to `town.buildings`; an open
  gate is skipped there. The module only renders the open gate.
- Storage failure (private mode/quota) keeps the base in memory only and
  reports `storage` errors; it does not retry.
- Fractions: `cell` values from pointer placement are multiples of 0.25
  (0.5 m); API callers may pass any finite numbers.
