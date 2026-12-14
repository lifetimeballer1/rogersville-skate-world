# Survival shell integration design — base module into game.js

Spec only (no code yet). Module API: `docs/BASE_MODULE_API.md` + `web/base.js`
(frozen contract; extensions flagged where needed). `docs/SURVIVAL_DESIGN.md`
does **not** exist (verified 2026-12-14) — this document is the first design
doc for the shell side; the module lane wrote against the brief alone
(`BASE_MODULE_API.md:3-4`).

## 1. Mode/state integration

**Decision: build mode is an overlay flag inside free-skate `play`, not a new
`state.mode`.** The state machine is `loading -> title -> play <-> paused ->
over` (`web/game.js:45-52`); dozens of guards key on those exact strings
(e.g. `pauseGame` requires `play`, `:4270-71`; compare refuses unless
play/paused/title/over, `:2504-13`). A new mode value would have to be
taught to every guard. Instead: `let buildMode = false` in game.js, only
meaningful while `state.mode === 'play' && !state.timed`.

**Entry.** A "Build" HUD corner button (44px pattern, `cornerButton`
`game.js:3767-79`) plus a pause-menu button following the existing
`[data-cmp]` wiring (`:3650-52`). Entry sequence, mirroring the emote
buttons' resume-first pattern (`:3644-48`):

1. If paused: `resumeGame()` (`:4281-88`) first.
2. Guards: refuse (toast) unless `state.mode==='play'` and **free skate**
   (`!state.timed`) — building during a timed run would pause the clock by
   ambush; timed runs keep the button hidden.
3. `buildMode = true; document.body.classList.add('build-mode')`;
   `base.enter()` (`base.js:608-14`); freeze the player (`player.v = 0`,
   clear `input.*` pad flags).
4. Exit (same button toggles, or II/pause): `base.exit()` (`base.js:615-20`,
   hides ghost) → `buildMode = false` → refresh colliders (§4).

**Call order vs existing states**

| Transition | Rule |
|---|---|
| pause (`P`/II, `pauseGame :4270`) while building | `base.exit()` first, then pause; resume does **not** re-enter build |
| photo mode (`togglePhotoMode :3821`, CSS-only `:3756-64`) | Mutually exclusive: entering build calls `setPhotoMode(false)`; `togglePhotoMode` refuses (toast) while `buildMode` |
| compare/photo spots (`compareSpot :2504ff`) | Refuses while `buildMode` (same guard slot as `loading`) |
| run end (`state.mode='over'`, `:4306`) / quit to title (`:4290`) | `base.exit()` + `buildMode=false`; base layout persists (§4, owner decision D2) |
| `visibilitychange` auto-pause (`:3681-83`) | Exits build via the pause path above |

**Pointer conflicts — resolution rule.** Today the canvas pointer handlers
own drag-look and pinch-zoom (`game.js:3690-3729`) and the `[data-k]` pads
set `input.*` (`:3631-38`). In build mode, by precedence:

1. **Palette/HUD buttons** (DOM, ≥44px) — always win (they are not canvas).
2. **Two-finger pinch** — keeps existing zoom behaviour (`camLook.zoom`).
3. **Single pointer drag** — moves the aim point: raycast march (below) →
   `base.setGhostWorld(x, y)` (`base.js:556-59`); look-orbit disabled.
4. **Tap** (up within 10px / 300ms of down) — `base.tryPlaceAt(x, y)` when a
   palette type is armed, else `base.selectAt(x, y)`.
5. **Touch pads** — hidden by `body.build-mode` CSS (same mechanism as
   photo-mode hiding `#pad`, `:3757`) and `input` flags zeroed on enter/exit,
   so a held pad can never drive the player while building.
6. Mouse: move = aim, click = place, wheel = zoom (existing `:3726-29`),
   right-drag = look orbit (fallback only).

Ground aiming without a mesh raycast: march the camera ray in 2m steps
(max 60), comparing ray y against `groundHeight(x, -z)` (three z → scene
y = −z), refine by bisection — same convention as the compare camera
(`game.js:4659-60`). `base.update(dt)` joins the frame loop next to
`updateCamera` (`:4763-65`).

## 2. Grounding adapter + site claiming

**Convention (pinned).** Everywhere in this doc, scene metres = game.js
`player.x` east, `player.y` north (three.js position is `(x, up, -y)`;
compare camera at `game.js:4659-60` uses exactly this). The module expects
the same frame (`BASE_MODULE_API.md:33-34`, mapped internally at
`base.js:296,545`).

**Adapter.** Do *not* wire the doc's snippet literally: game.js
`groundHeight` falls back to the DEM sampler when the baked grid returns
NaN (`game.js:4793-96`), which would silently defeat the module's
`no-ground` refusal (`base.js:377`). Wire grid-only sampling, created
lazily after the grid fetch resolves (`game.js:4788-98`):

```js
sampleGround: (x, y) => sampleGroundGrid(x, y)   // NaN on sentinel/outside (game.js:98-112)
getPlayerPos: () => ({ x: player.x, y: player.y })
```

**Worked example (placeholder site, computed from `web/ground.bin`):**
site centre scene (2180, −2650) → three (2180, −9.725, +2650);
`groundHeight(2180,-2650) = -9.725`. Corners (2174,-2658)=-9.745,
(2186,-2658)=-9.714, (2186,-2642)=-9.783, (2174,-2642)=-9.710 —
slope range 0.072m, well under the module's 0.6m limit (`base.js:20,380`),
so the placeholder site is buildable as-is.

**Claiming.** Today the module always activates `sites[0]`
(`base.js:593`) and `load()` rejects a save whose `siteId` differs
(`base.js:438-41`) — there is no site-switch API (doc comment at
`base.js:233` claiming otherwise is wrong; see Contradictions). Phase C
adds, as a module extension (owner approval): `opts.siteId` +
`selectSite(id)` (rebuild meshes, keep pieces in memory per site is *not*
possible — module holds one layout). Shell-side claim flow:

1. Candidate sites come from `data/game/base_sites.json` records with
   `conf` measured/seen (placeholder `conf:"estimated"` is dev-only and
   must not ship as claimable).
2. Claim = player walks within the site polygon (shell checks
   `getPlayerPos()` against `getSite()`-style polygon copies — needs the
   sites list exposed; `getSite()` only returns the active one, so Phase C
   also exports `listSites()`), taps Claim (≥44px).
3. Persistence across sites: on switch, shell archives
   `base.serialize()` under `rsw.base.archive.<siteId>` in its own key
   `rsw.base.sites.v1` (`{siteId: serializeShape}`), then
   `selectSite(newId)` + `load(archive[newId] ?? empty)`; the module's own key
   `rsw.base.v1` (`base.js:17`) always holds the *active* site's layout.

## 3. Economy hooks

Inventory lives in the **shell**, never the module (module contract,
`BASE_MODULE_API.md:169-71`). New localStorage key alongside the existing
ones (`rsw.best` `game.js:61`, `rsw.rider` `:874`, `rsw.challenges` `:1210`):

```json
// rsw.inventory.v1
{ "version": 1, "wood": 0, "cloth": 0, "metal": 0 }
```

Same try/catch private-mode pattern as `saveBest` (`game.js:68-74`):
write failures keep the in-memory wallet and continue.

**Deduct-on-ok contract.** Do not deduct from `onMessage` alone: place,
remove and rotate all emit `reason:'ok'` (`base.js:475,504,526`) with
distinguishable-but-fragile fields. The shell wraps the *return values*:

1. Affordability pre-check from `listTypes()` costs (`base.js:633`):
   unaffordable → button disabled style + tap still toasts
   `"<label> needs <n> <resource>"` (≥44px palette buttons show
   label + cost; insufficient resources never silently no-op).
2. Affordable → `tryPlaceAt`; deduct **only** on returned `ok:true`
   (cost from the type record), persist inventory.
3. Refund symmetric on `removeSelected/removeAt/removeLast` return
   `ok:true` (full refund — owner may tune, D5). `reset()` refunds nothing
   unless the shell wraps it (spec: wrap = refund all placed pieces).
4. All module messages surface via existing `toast()` (`game.js:3868-72`)
   through one `base.onMessage(m => toast(m.message, m.level==='error' ? 3 : 1.7))`
   registration before `enter()` (call order, `BASE_MODULE_API.md:60-71`).

Note the ordering hazard: the module saves *before* emitting ok
(`base.js:474-75`), so deduct-on-ok can charge for a piece that failed to
persist (storage-quota/private mode). Accept and document, or deduct only
when a following `save()` probe succeeds — owner choice (D6); default:
deduct anyway, module keeps the piece in memory by design (`:399-408`).

Earning resources is out of scope for Phase B beyond a starting grant
(owner-decided amounts, D4); the hook is a shell-internal `grantResources()`.

## 4. Colliders, persistence, migration

**Route:** `pushOut` (`game.js:3516-45`) iterates `town.buildings` polygons
(scene `[x,y]`, prefiltered by `town.buildingBB`). The shell maintains
`baseColliders`: on every layout change (place/remove/rotate/load/reset/
site switch) it rebuilds the tail of `town.buildings`/`town.buildingBB` —
built-in entries keep their indices, base rects are appended after them —
one polygon per piece from `base.footprint(type, cell, rot).corners`
(`base.js:325-338`, axis-aligned scene rects, directly pushOut-compatible).

**Shape per type** (from `data/game/base_pieces.json` dims): solid for
fence, stash, workbench, water_collector; walkthrough props recommended for
campfire (1×1), bedroll (2×1), garden_plot (2×2) — owner decision D3.
**Gate is the flagged unknown:** gate is 2×0.3m like fence (`base_pieces.json:8`);
open = no rect (passable, 2m opening — skate r≈0.3 `game.js:4505` fits,
cars w=1.85 barely), closed = solid rect. No open-state exists in the
module today (pieces are `{type,cell,rot,hp}` only); Phase C adds a
shell-side gate-state map keyed by piece index if the owner wants toggling,
or a module `open` flag in Phase C scope (decision D1).

**Persistence/migration:** module owns `rsw.base.v1`
(`{version,siteId,pieces[]}`, `base.js:392-98`); shell owns
`rsw.inventory.v1` and `rsw.base.sites.v1` (archives). Rules: additive
fields only within a version; any shape break bumps `BASE_VERSION`
(`base.js:16`) with a `load()` migration shim *in base.js* (today wrong
version = `bad-data`, layout unchanged, `base.js:434-36` — a bump without a
shim silently wipes bases, so the shim is mandatory, not optional).
Run-end/death: base + inventory persist across runs and title returns
(default; only `reset()` clears) — decision D2.

## 5. Phased implementation plan

**Phase A — shell wiring.** Files: `web/game.js` (import `createBaseSystem`,
buildMode flag, enter/exit guards, pointer routing, raycast march,
`base.update(dt)` in `frame()` `:4763`), `index.html` (build button +
palette DOM/CSS, `body.build-mode` rules mirroring photo-mode `:3756-64`),
`.github/workflows/pages.yml` (**must stage `data/game/base_sites.json` +
`base_pieces.json`** — currently absent from `:31-41`, live fetch would 404
and `ready` resolves false). Proof: headless 390×844 — enter build in free
skate, ghost follows aim, place a fence via probe, screenshot; timed run
shows no Build button; photo/compare refuse while building; 0 console errors
(except none). Risk: pointer precedence bugs on touch (pads hidden, but
canvas drag vs tap threshold is the fiddly bit).

**Phase B — economy.** Files: `web/game.js` (inventory key, palette costs/
disabled/toast, deduct/refund wrappers, starting grant). Proof: headless —
grant, place (deduct once), insufficient-funds tap (toast, no placement),
remove (refund), reload persists wallet. Risk: deduct-on-ok after failed
save (documented above).

**Phase C — colliders + claiming.** Files: `web/base.js` (`selectSite`/
`listSites` extension — API change, needs module owner sign-off),
`web/game.js` (collider tail rebuild, gate state per D1, claim flow +
archives), `data/game/base_sites.json` (measured candidate sites replace
placeholder). Proof: headless drive — fence blocks `pushOut`, gate
open/closed per D1, switch site ⇒ both layouts restore, old-site pieces do
not collide at the new site. Risk: `town.buildings` index churn vs
`mergeBlenderCollision` (`game.js:2036ff`) ordering — rebuild tail only,
never mutate built-in entries.

**Phase D — polish.** Decay/repair (module stores `hp` but never changes
it, `BASE_MODULE_API.md:196` — needs a module tick or shell-side
`load(serialize())` round-trips; defer), sounds on place/remove, autosave
indicator, palette icons. Proof: headless soak (enter/exit ×20, no leaked
ghost/meshes; `getDrawCalls() ≤ 5`).

## Owner decisions needed

- **D1 Gate behaviour:** always-solid, always-open, or toggleable (and with
  what input)? Recommendation: toggleable closed-by-default, tap gate in
  build mode flips it (shell-side state map, no module change for Phase C).
- **D2 Death/run-end:** base + inventory persist across timed-run end and
  quit-to-title (recommended yes — it is world state, not run state).
- **D3 Walkthrough props:** campfire/bedroll/garden_plot non-colliding
  (recommended), others solid.
- **D4 Starting inventory + earning:** grant amounts per resource and
  whether challenges/skills can pay out (hook exists via `chalAdd`-style
  patterns, `game.js:3854`).
- **D5 Refunds:** full refund on remove/reset (recommended) vs partial/none.
- **D6 Deduct when the piece failed to persist** (storage error): charge
  anyway (recommended, matches module's in-memory contract).

## Contradictions with BASE_MODULE_API.md / base.js

1. **Pages staging gap (integration blocker):** doc assumes data files load
   (`BASE_MODULE_API.md:28-32`), but `pages.yml:31-41` never copies
   `data/game/*.json` — live `ready` would resolve false. Fix is Phase A.
2. **Adapter semantics:** doc snippet (`:45-52`) wires `groundHeight`
   directly, but game.js's current `groundHeight` falls back to DEM
   (`:4793-96`), so the doc's "NaN outside the grid" behaviour (`:55-56`)
   does not occur with that wiring. This design wires `sampleGroundGrid`
   directly instead.
3. **Site switching:** doc says single site, no switching API (`:191`), yet
   `base.js:233` comments "first in file unless load() picks another" —
   `load()` never switches (`:438-41` rejects mismatched siteId). Multi-site
   claiming needs the Phase C extension above.
4. **Deduct-on-ok is under-specified:** place/remove/rotate share
   `reason:'ok'` with differing fields (`base.js:475,504,526`), and the ok
   fires after `save()` (`:474`) — the sandbox doc's "deducts on the ok
   message" (`:170-71`) needs the return-value contract in §3 to be safe.
5. **Shadow/render budget:** doc notes ≤5 extra calls (`:186-87`); game.js
   traverse sets `castShadow=false` on map meshes (`:2080`) but base meshes
   are created in-module with default castShadow=false in three (Mesh
   default) — consistent, no budget surprise beyond the ghost.
