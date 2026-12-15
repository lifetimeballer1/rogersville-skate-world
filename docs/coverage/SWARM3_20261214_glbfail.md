# SWARM3 2026-12-14 — loadBlenderMap failure modes: every GLB load path

Scope: failure behavior of **all three** shipped GLB load paths in `web/game.js`
(the Blender map, the parked-car fleet, the player rigs/riders) across
404/parse/decode/stall/WebGL-context/retry/watchdog axes. Code-read only at
junction HEAD `33ca7a0` (verified `git rev-parse --short`); no browser run, no
code edits. Builds on `surfaceprobe` (onError sets no flag), `townfatal`
(town catch = fatal `town` in spec, GLB errors soft by design), `loadflow`
(mid-run swap), `watchdog`/`deadlines` (watchdog **not implemented** at HEAD —
grep `__rswBoot|__rswFatal` over `web/`+`index.html` = 0 hits; GLB explicitly
excluded from its deadlines), `glbprogress`, and `failures`. Line refs are
`web/game.js` unless a vendored file is named. Prior lanes cited the map
onError at `:2407-2409`; at `33ca7a0` it is `:2422-2424` (batch drift, logic
unchanged).

## Verdict

**Every GLB failure today degrades to a playable procedural fallback — and
nearly every one is silent on a phone.** The map path writes its only error
text to `#hud-speed` (`game.js:2423`), which `updateHud()` rewrites with
speed/fps every frame (`:5558-5559`, called every frame at `:7041`): the
message lives ≤1 frame, and `onError` sets **no flag**, so *pending*, *error*,
and *never-called* are probe-identical (`blenderMap == null`). Cars resolve
their errors away (`:1598`); riders/vehicles swallow them empty
(`:1141,1145`). There is no timeout, no abort, no stall detector, no retry
API, and no WebGL-context listener in game code. Two sharper edges hide
underneath: (1) a throw inside the map `onLoad` *after* `scene.add` is routed
by the vendored parser's `.catch(onError)` (`GLTFLoader.js:2689`) into the
same error callback — the game reports "failed" for a map that is in the
scene, in a possibly *mixed* state; (2) an unguarded retry is unsafe — a
retry while pending double-adds via `FileLoader`'s duplicate-request queue
(`three.module.js:44391-44403`), and a retry after success (or after a
partially-failed instancing pass, whose undo record is only written at the
end, `web/instancing.js:229-230`) duplicates the whole map. Retry after a
clean pre-`onLoad` failure **is** mechanically sound (scene unmutated, hide
set intact) once pending/success guards exist — that guard + a persistent
error state is the S slice below.

## Glossary (6)

- **Settle** — the map load has resolved: `onLoad` ran to the hide loop, or
  `onError` ran. Before settle the surface is *pending*, never evidence.
- **Swap** — the one-frame replacement at `game.js:2371,2416-2418` (map added,
  procedural town + parked fleet hidden), after sync traverse + instancing.
- **Mixed state** — `blenderMap != null` but the hide loop has not run (or ran
  partially): GLB and procedural town drawn together. Reachable today via an
  `onLoad` throw (row M13).
- **Clobbered write** — a loader assigning `hudSpeed`/`hudVeh` from an async
  callback while `updateHud()` rewrites both lines next frame.
- **Soft fallback** — designed degraded substitute kept playable (procedural
  town/rigs/fleet-skip). Correct strategy; currently unannounced.
- **Pending guard** — the missing `if (pending || blenderMap) return`
  discipline that would make `loadBlenderMap()` idempotent and retryable.

## Load-path inventory (what exists to fail)

| Path | Loader / decoder | Call site | Files (verified on disk) |
|---|---|---|---|
| **Map** `loadBlenderMap()` `:2359-2425` | `GLTFLoader` + `setMeshoptDecoder(MeshoptDecoder)` `:2360-2361` — the **only** meshopt-wired loader | `:7121`, once, after `state.mode='title'` `:7108`, rAF starts `:7123` regardless | `assets/imported/rogersville_blender.glb` 41,255,320 B; `EXT_meshopt_compression` (+`KHR_mesh_quantization`) in **both** `extensionsUsed` and `extensionsRequired`; 689 meshes / 10,410 nodes / 35 embedded images; header buffers 38.8 MB plain + 133.4 MB meshopt-decoded |
| **Parked cars** `loadCars()` `:1589-1601` | `GLTFLoader`, **no decoder set** `:1590` | `:7111` (`.then` places fleet + traffic) | 6 Kenney GLBs 172–208 KB, plain (`KHR_texture_transform` only) — decoder absence latent, not current |
| **Riders + player vehicles** `initPlayerVehicles()` `:1130-1167` | `GLTFLoader.loadAsync`, **no decoder set** `:1132` | `:7122` | 5 rider GLBs 295–326 KB + 12 vehicle GLBs 51–185 KB, all plain (no extensions) — decoder absence latent |

Non-GLB loader note: sign textures use `TextureLoader` (`:3292`), outside
this audit's GLB scope except where noted in `failures.md` row 11.

## Failure inventory (current behavior, per failure)

### Map path (`loadBlenderMap`)

| # | Failure | Current behavior | Evidence |
|---|---|---|---|
| M1 | **404 / 403 / 500 / offline** | `FileLoader` throws `HttpError` (`three.module.js:44505`) → its catch fans out to `onError` (`:44573-44598`) → vendored `_onError` (`GLTFLoader.js:217-232`) → game `onError` writes `'Blender map: fetch for "…rogersville_blender.glb" responded with 404…'` to `hudSpeed` (`game.js:2422-2424`). Clobbered by `updateHud` next frame. **No flag set**; `blenderMap` stays `null`, identical to still-loading. Procedural town stays (by design, header comment `:2355-2358`). No retry. | `three.module.js:44505,44592`; `GLTFLoader.js:217-221`; `game.js:2423,5558-5559` |
| M2 | **HTTP 200 but wrong body** (HTML error page, empty file, swapped asset) | Magic ≠ `glTF` → falls to `JSON.parse(decode(data))` (`GLTFLoader.js:340`) → `SyntaxError` caught by `load()`'s try (`:243-257`) → `_onError` → same clobbered `hudSpeed` write; message is parser gibberish (`Unexpected token '<'…`). | `GLTFLoader.js:238-342` |
| M3 | **Bad GLB header / truncated header** | `GLTFBinaryExtension` ctor throws `Unsupported glTF-Binary header` / `Legacy binary…` / `JSON content not found` (`:1863,1867,1903`), caught at parse entry (`:325-334`) → `onError` → same sink. | `GLTFLoader.js:1855-1907,325-334` |
| M4 | **Truncated mid-body** (connection drop) | `reader.read()` rejects (`three.module.js:44489-44493`) → `controller.error` → `response.arrayBuffer()` rejects → `FileLoader` catch → `onError`. Same sink, no flag. | `three.module.js:44466-44499,44573-44598` |
| M5 | **Meshopt decoder unsupported** (no `WebAssembly`) | Decoder module returns `{supported:false}` (`meshoptimizer_decoder.module.js:20-24`). `loadBufferView`: `!decoder.supported` + extension in `extensionsRequired` (true for the shipped pack) → **throws** `setMeshoptDecoder must be called…` (`GLTFLoader.js:1624-1628`) → parser `.catch(onError)` (`:2689`) → game `onError`. All-or-nothing: no partial map. | decoder `:20-24`; `GLTFLoader.js:1622-1636,2689` |
| M6 | **Meshopt WASM instantiate rejects** | `ready` promise rejects (`decoder:30-33`, instantiation starts at import time); `decodeGltfBufferAsync` chains `ready.then(...)` (`:187-191`) → rejects → parser catch → `onError`. If the fetch 404s first, the orphaned `ready` rejection surfaces only as `unhandledrejection` → hidden shim write (`index.html:242-245`). | decoder `:28-33,182-192`; `index.html:242-245` |
| M7 | **Meshopt decode fail** (corrupt compressed buffer) | `decode()` throws `Malformed buffer data: <code>` (`decoder:61-63`). Decode runs **on the main thread** — `useWorkers` is exported (`decoder:167-169`) but game code never calls it (grep: only `setMeshoptDecoder` at `game.js:2361`), so no worker isolation and no progress during decode. Rejection → parser catch → `onError`; decoded buffers discarded, scene unmutated. | decoder `:48-64,182-192`; `GLTFLoader.js:1649-1655,2689` |
| M8 | **One embedded texture fails to decode** (35 images, all `bufferView`) | `loadTexture` logs `Couldn't load texture` and **rethrows** (`GLTFLoader.js:3327-3332`) → texture/material dependency rejects → scene `Promise.all` rejects (`:2649-2689`) → `onError`. **All-or-nothing**: one bad image kills the entire 41 MB map despite sound geometry. | `GLTFLoader.js:3288-3336,2643-2689`; header read this pass |
| M9 | **External buffer/texture URI 404** | Latent: shipped pack is fully embedded (buffers have no `uri`, images are `bufferView`s — verified). If a repack externalizes, buffer reject `Failed to load buffer` (`:3003-3005`) / texture reject (`:3307`) → same all-or-nothing `onError`. | `GLTFLoader.js:2988-3005,3307` |
| M10 | **Stall / slow drip** | **No timeout, no abort, no stall detector anywhere**: `FileLoader` has no AbortController (vendored comment `three.module.js:44418`); the game records no last-byte time. Progress writes only `if (ev.total)` (`game.js:2420`) — a header-less drip shows *nothing*, not even transiently. State stays *pending* forever; probe cannot distinguish drip from dead. Transfer arithmetic (deadlines.md): 41.26 MB ≈ 825 s @400 kbps, 206 s @1.6 Mbps. | `three.module.js:44415-44426,44453-44476`; `game.js:2419-2421` |
| M11 | **Huge / OOM / build freeze** | Fetch completes → parse + meshopt decode (sync, M7) + traverse + sync `instanceRepeatedMeshes` in one main-thread block (`game.js:2364-2415`). Measured localhost-SwiftShader stage-2→visible Δ17.7 s (deadlines.md row 4); phone CPU **[U]**. Decoded buffers ≈172 MB + geometries — a tab OOM-kill fires **no** handler (browser discards the page; nothing to catch). During the freeze rAF, HUD, and any future watchdog poll are all blocked equally. | `game.js:2362-2418`; deadlines.md:64 |
| M12 | **Instancing pass throws** | Caught internally (`game.js:2409-2413`): probe records `passError`, HUD write clobbered — **and the map still swaps**: the hide loop at `:2416-2418` runs unconditionally after the try block. Worse, the pass mutates as it goes: sources are `remove()`d per bucket (`web/instancing.js:204`) before their `InstancedMesh` is added (`:222`), and the undo record `RECORD_KEY` is written only at the end (`:229-230`). A mid-pass throw (OOM in `setMatrixAt`/`computeBoundingSphere`) leaves a **partially stripped map on screen** with `restoreInstancing` (`instancing.js:247-276`) unable to undo (no record). | `game.js:2402-2418`; `instancing.js:191-230,247-276` |
| M13 | **Throw in `onLoad` outside the instancing try** (traverse `:2364`, `scene.add` `:2371`, hide loop `:2416`) | The vendored parser invokes the game's `onLoad` inside its promise chain (`GLTFLoader.js:2685`); a throw there is caught by the chain's `.catch(onError)` (`:2689`) → **game `onError` fires saying the map failed, after the map was already added** and `blenderMap` set (`game.js:2371-2373`). Depending on throw point: town partially hidden → *mixed state*, plus a false error line. No code distinguishes this from M1. | `GLTFLoader.js:2677-2689`; `game.js:2362-2424` |
| M14 | **Progress lies / vanishes** | `%` derives from `X-File-Size`/`Content-Length` (`three.module.js:44453-44455`); absent ⇒ `total=0` ⇒ game shows nothing (`game.js:2420`). Chunked/gzip divergence can exceed 100% (game does not clamp: `Math.round(ev.loaded/ev.total*100)` `:2421`). `THREE.Cache` is disabled by default (`three.module.js:44094,44100-44110`), so no cache-hit instant path; duplicate in-flight requests queue callbacks instead (retry hazard, §Retry). | `three.module.js:44092-44111,44371-44455`; `game.js:2419-2421` |

### Cars path (`loadCars` / `placeCars`)

| # | Failure | Current behavior | Evidence |
|---|---|---|---|
| C1 | **Any car GLB 404/parse/decode** | Per-car `onError → resolve()` (`game.js:1598`): the promise *succeeds*. `placeCars` skips missing templates (`:1608-1609`, sedan is the fallback; if sedan also failed, spot renders nothing). Zero HUD anywhere — the boot `.catch` at `:7118-7120` (`'Cars: …'` to clobbered `hudSpeed`) is reachable only from a sync throw in `placeCars`/`initTraffic`, never from a loader failure. | `game.js:1589-1601,1603-1633,7111-7120` |
| C2 | **One car GLB stalls** | `loadCars` returns `Promise.all(jobs)` (`:1600`); `.then` (`:7111`) — `placeCars` **and `initTraffic()`** — never runs. One hung 200 KB file silently removes the parked fleet *and* all ambient traffic for the session, while the game otherwise plays normally. | `game.js:1600,7111-7117` |
| C3 | **Repack cars as meshopt** (latent) | This loader never calls `setMeshoptDecoder` (`:1590`). A meshopt-required pack would throw at `GLTFLoader.js:1628` → C1's silent `resolve()`. Same latent class for rider/vehicle loader (R4). | `game.js:1590`; `GLTFLoader.js:1624-1628` |

### Riders / player vehicles (`initPlayerVehicles`)

| # | Failure | Current behavior | Evidence |
|---|---|---|---|
| R1 | **Rider variant 404/parse** | `loadAsync(...).catch(() => {})` — empty swallow, no HUD (`game.js:1141`). Fallback chain A→B→C→D→E in memory only, persisted choice preserved (`:1148-1154`). Sole trace: that variant's pause-menu button disables (`updateRiderButtons` `:1226`). | `game.js:1134-1154,1220-1228` |
| R2 | **Vehicle GLB 404/parse** | Same empty swallow (`:1145`); procedural rig kept (`:1155-1161` — a `makeGlbRig` throw is separately caught `:1161`). Player simply never gets that vehicle model; no notice. | `game.js:1143-1162` |
| R3 | **Every rider GLB fails** | `riderTpl` undefined ⇒ procedural rider path (`:1113-1121`); `initPedestrians()` still attempted and separately caught (`:1163`). Game fully playable, player-visible difference only. | `game.js:1111-1125,1163` |
| R4 | **One asset stalls** | `await Promise.all(jobs)` (`:1147`) gates *everything* after it: successful rig swaps (`:1155-1162`), `initPedestrians`, button states, `setVeh` re-call. One hung variant freezes all other assets in procedural form for the session — silently, since successes are also unannounced. | `game.js:1147-1167` |

### Module-level / WebGL-context failures (map never attempted)

| # | Failure | Current behavior | Evidence |
|---|---|---|---|
| X1 | **`MeshoptDecoder`/`GLTFLoader` module 404** (or any static-import edge) | Static imports (`game.js:17-18`): graph abort before line 1 of game code; `loadBlenderMap` never exists. Today: dead title (shim writes hidden `#hud-veh`, `index.html:235-241`). Spec'd watchdog stage-0 fatal would cover it (25 s) — **not implemented**. | `game.js:16-27`; `index.html:232-247` |
| X2 | **WebGL context creation fails** | `new THREE.WebGLRenderer` unguarded at `:274` throws → module abort, same dead title. No GLB attempt, no "WebGL unavailable" copy (townfatal A1 spec, unimplemented). | `game.js:272-274` |
| X3 | **Context lost *during* fetch/parse/decode** | Fetch/decode are CPU/network and unaffected; `onLoad` still adds the map and hides the town. Rendering then no-ops: vendored handler `preventDefault()`s + `console.log` only (`three.module.js:29380-29388`); **no game listener exists** (grep `webglcontextlost` in `game.js` = 0). Sim, HUD DOM writes, and the run clock keep running blind — a timed run burns invisibly. | `three.module.js:29380-29388`; `game.js:7028-7051` |
| X4 | **Context lost, then restored, during load** | The one self-healing case: Three re-initializes GL state on restore (`three.module.js:29390-29410`); geometries/textures re-upload lazily on next render. Visual gap only during the lost window (X3). No game code needed or present. | `three.module.js:29390-29410` |
| X5 | **Context-creation-error event** | `console.error` only (`three.module.js:29412-29414`). If it fires after ctor succeeded (resource exhaustion), nothing surfaces it. | `three.module.js:29412-29414` |

## Retry analysis (post-procedural-init)

**Question:** after the procedural town is built (`buildWorld` `:7085`,
hide-set snapshot `townMeshes` `:7090-7093`, survival/base init `:7094-7095`),
can a failed map load be retried in place? **Answer by failure point:**

| State | Scene mutated by map path? | `townMeshes` hide applied? | In-place retry today |
|---|---|---|---|
| Pre-`onLoad` failure (M1–M10) | **No.** `scene.add(map)` is the first mutation (`game.js:2371`) and lives inside `onLoad`. A rejected parse/decode/fetch discards its buffers; nothing entered the scene. | No — still visible. Survival/base groups were never in the hide set (`:7090-7093` exclusions), so they are correctly untouched either way. | **Mechanically safe to re-call** `loadBlenderMap()` — fresh fetch+parse, idempotent hide loop (`:2416-2418`). `THREE.Cache` is disabled (`three.module.js:44094`), so no stale-error caching; `loading[url]` entry is deleted on settle (`:44587`), so a *settled* failure does not poison a retry. **But today there is nothing to call**: no retry UI, and `loadBlenderMap` is not exposed on `__rsw` (only `__rsw.blenderMap`, set on success `:2373`). Only remedy is full page reload (whole boot re-runs). |
| Retry **while still pending** | First load in flight. | No. | **Unsafe.** `FileLoader` dedups by URL: the second `loader.load` queues a second callback set on the same fetch (`three.module.js:44391-44403`). Both parses run; both `onLoad`s fire → `scene.add` twice, `blenderMap` overwritten, duplicate geometry in scene, instancing runs twice. No pending guard exists in game code. |
| After **successful** swap | Map in scene, `blenderMap` set. | Yes, applied. | **Unsafe as-is.** Re-calling adds a *second* map (no remove/dispose of the old one anywhere — grep `scene.remove` touches only rigs `:1159`). Duplicate roads/buildings, z-fighting, doubled draw. |
| After **instancing throw** (M12) | Map in scene, partially stripped (sources removed, record unwritten). | Yes, applied. | **Unsafe as-is.** Retry adds a second full map beside the husk; `restoreInstancing` cannot undo the husk (no record, `instancing.js:247-249`). Correct retry = `scene.remove(blenderMap)` (discard whole object; fresh parse replaces it) + re-show `townMeshes`, *then* re-load. |
| After **`onLoad` throw** (M13, mixed) | Map in scene. | Partial/unknown. | Same discard-and-reshow prerequisite, plus the game must *know* it is mixed — today `onError` cannot distinguish M13 from M1. |
| Mid-run retry (any) | — | — | Lands whenever bytes+decode finish: pop-in swap mid-run (loadflow trap 2). The run clock is largely shielded at HEAD — `state.time -= clockDt` with `clockDt = min(rawDt, 0.5)` per frame (`game.js:7031,6242`), so a sync freeze costs ≤0.5 s of timed clock, not its full duration — but input freezes for the whole decode+instancing block and wall-clock timers (hints, survival ticks driven by `dt` capped 0.05 `:7030`) still advance on their own paths. Deferring retry-swap to title/paused frames is a sequencing choice (loadflow M), not a retry blocker. |

**Race-cover that already works:** parked cars landing after the swap are
re-hidden by the `if (blenderMap)` check in `loadCars().then` (`:7113-7116`),
and cars landing before are hidden by the swap's own loop (`:2417-2418`) —
both orders covered, so a retry inherits correct parked-fleet behavior in
either order with no extra code.

## Watchdog interaction

- **Today: none.** The shipped shim (`index.html:232-247`) writes window
  `error`/`unhandledrejection` into `#hud-veh` under the open title overlay
  (`.overlay` z-index 8, `index.html:73-78,149`). GLB failures never reach
  it: map errors are *handled* by `onError` callbacks, car errors are
  resolved, rider/vehicle errors are caught-empty — no window event fires for
  any of M1–M14/C1–C3/R1–R4.
- **As spec'd (townfatal B5 + deadlines row 16): still none, by design.**
  The watchdog disarms at stage 2 (`state.mode='title'` `:7108`), and
  `loadBlenderMap()` starts *after* that (`:7121`). The town catch's spec'd
  `__rswFatal('town', …)` covers only a **synchronous** throw from the call
  itself (M15-class: practically unreachable — `new GLTFLoader()` +
  `setMeshoptDecoder` + `itemStart` do not throw) and would mislabel it
  "town" while also skipping `requestAnimationFrame` (`:7123`). Async map
  failure is soft-class: announce via a persistent status/toast, **never**
  resurrect the fatal banner over a playable procedural town. A future
  stage-3 "world fatal" must answer deadlines.md's arithmetic first
  (825 s @400 kbps — any useful-looking fixed deadline false-fatals slow
  phones who are playing fine on the procedural town).
- **Freeze caveat:** the spec'd 250 ms watchdog poll cannot fire during the
  sync decode/instancing block (M11) — deadlines are lower bounds on
  detection, and GLB-phase freezes delay even a stage-2 landing's poll.
  GLB soft copy (`glbprogress.md`) already accepts this; failure copy must
  not claim the warning was seen before a freeze.

## Top 5 silent risks

1. **Pending = error = never-called (M1–M4, M10).** `onError` sets no flag
   (`game.js:2422-2424`) and its only write is clobbered within a frame
   (`:5558-5559`). A phone player, and any capture/probe, cannot tell
   "detailed map failed" from "still downloading" — shots can be signed off
   on the polygon surface believing them GLB (surfaceprobe/surfacelog both
   flag this; still unfixed at HEAD).
2. **All-or-nothing parse kills a healthy map (M5–M9).** One corrupt
   meshopt buffer-view or one undecodable embedded texture rejects the
   entire scene dependency graph (`GLTFLoader.js:2689`). The fallback town
   is correct; the silence is the bug — repo rule is *every failure goes to
   the HUD*, and on a phone there is no console to catch `console.error`
   (`GLTFLoader.js:3329`).
3. **Retry is a footgun without guards (M12–M14 + §Retry).** No pending
   flag → duplicate-request double-add (`three.module.js:44391-44403`); no
   success gate → duplicate map; partial instancing → husk + duplicate,
   with no undo record (`instancing.js:229-230`). Any future "Retry map"
   button shipped without the S-slice guards trades a silent fallback for
   visible corruption.
4. **One hung asset blocks unrelated systems (C2, R4, M10).** `Promise.all`
   gating means a stalled car GLB removes traffic, a stalled rider blocks
   vehicle swaps and pedestrians — each silent, each session-permanent.
   The map stall (M10) has the same shape with no detector at all.
5. **Context-lost blind simulation + mixed-state false errors (X3, M13).**
   While the context is lost the game simulates and burns timed runs with a
   black canvas and no HUD; and an `onLoad` throw reports "failed" for a
   map already on screen — the two states most likely to be misdiagnosed
   from a phone screenshot alone.

## Slices

**S — retryable map load, honest state (~1 file, `web/game.js`):**
- Persistent map state object on `__rsw` (pending/fetch/build/ready/failed +
  error message), written only by the map path — the `surfaceState`/
  `glbProgress` shapes already specced in surfaceprobe/glbprogress; route
  the one-line writes at `:2420-2424` to it and to a dedicated non-clobbered
  status element (title-panel line + in-play chip per glbprogress §Sinks).
  Deletes the pending=error ambiguity (risk 1) with zero behavior change on
  the happy path.
- Pending + success guards at `loadBlenderMap` entry
  (`if (mapPending || blenderMap) return`), and a re-entry path for the
  mixed/partial states: `scene.remove(blenderMap)`, re-show `townMeshes` +
  parked fleet (refs retained `:7090-7096`), clear `blenderMap`, then load.
  Makes retry idempotent in all five §Retry states.
- Persistent failure copy + user-gesture Retry button (≥44px) in the title
  panel / pause menu wired to the guarded re-entry; reload remains the
  nuclear option, never required. Gate: proof rows F1–F4, F13–F16.

**M — isolation + stall honesty:**
- Stall detector on the map path: last-byte timestamp from `onProgress`
  (also record bytes when `ev.total` is 0), soft "stalled — standard town
  meanwhile" copy after ~15 s quiet; user-gesture abort+retry only (no
  auto-retry, no fatal — deadlines ratification). Needs the own-fetch
  `parse()` variant or an AbortController wrapper if true abort is wanted
  (`FileLoader` offers none, `three.module.js:44418`).
- De-gate `Promise.all`: cars place + traffic init per settled car (or on
  any-settle), rider/vehicle swaps apply per-asset as each job lands
  (`allSettled`-style) — removes C2/R4 session-permanent collateral.
- Meshopt workers: `MeshoptDecoder.useWorkers(n)` (`decoder:167-169`,
  never called today) moves decode off the main thread; decode throws then
  arrive as worker rejects (`decoder:158-160`) on the same `onError` path —
  freeze shrinks, failure semantics unchanged. Texture all-or-nothing
  (M8) has **no** game-side tolerance without editing vendored
  `GLTFLoader.js` (forbidden by AGENTS.md) — accept-and-announce, or a
  texture-stripped repack fallback asset; decide explicitly, don't patch
  vendored code.

**L — structural:**
- Chunked/progressive GLB with a versioned manifest (near-spawn chunk
  first): per-chunk retry, partial swap, manifest-total progress; revisit
  the watchdog GLB exclusion only with chunk-first evidence (deadlines
  risk 4). Service-worker/Cache-Storage pairing for shell+GLB so repeat
  visits skip the 41 MB fetch; `THREE.Cache` enablement is the cheap
  in-between (currently disabled, `three.module.js:44094`) but its
  plain-dictionary store holds the 41 MB buffer per session — measure
  phone memory before flipping it.

## Proof bar (fault injection — none run here)

Route interception / response rewriting / test-build patches; final pass on
phone Safari 390×844, desktop headless supporting only. Global pass: **no
row presents a silent wrong-surface**, the procedural town stays playable in
every map row, and no row ever raises the watchdog fatal banner over a
playable town (GLB is soft-class by ratified design).

| # | Injection | Pass iff |
|---|---|---|
| F1 | Map GLB → 404 | Persistent (≥10 s, survives frames) failure notice naming the detailed-map fallback; probe state = `failed`, not pending; town playable; no banner |
| F2 | Map GLB → HTTP 200 with HTML body; empty body | As F1 (parse-class), message sane (no raw `Unexpected token` as the only copy) |
| F3 | Map GLB truncated header (bad magic), and separately truncated mid-body (drop connection at ~50%) | As F1 in both sub-cases |
| F4 | Retry tap with fault cleared (after F1) | Exactly one map in scene (`scene.children` count / `blenderMap` singular), town hidden once, parked fleet correct in both completion orders (cars-before and cars-after) |
| F5 | Meshopt decode corrupt (flip bytes in one compressed buffer-view of a fixture pack) | F1 copy, verbatim class; no partial geometry visible; retry after clearing works (F4) |
| F6 | `WebAssembly` disabled / decoder module blocked at runtime (test build: stub `MeshoptDecoder.supported=false`) | F1 copy naming decode failure; module-blocked variant (static import 404) instead shows stage-0 watchdog fatal (spec) — never dead title |
| F7 | One embedded texture corrupted (fixture repack) | Documented behavior asserted either way: all-or-nothing with F1 copy (today), never silent partial-texture map sold as success |
| F8 | Map drip-stall 30 s past stage 2, then release | Soft stall copy (M slice) or at minimum persistent pending copy distinct from `failed`; no fatal at any point; swap lands clean on release |
| F9 | `WEBGL_lose_context.loseContext()` during map fetch | Swap still settles logically; display-loss notice appears (X3 fix) or [U] recorded; clock does not burn a timed run blind beyond one capped frame credit |
| F10 | Lose + `restoreContext()` mid-load | World visible after restore with no reload; no duplicate map |
| F11 | Instancing forced to throw mid-pass (test-build patch in `web/instancing.js` bucket loop) | Map either swaps fully uninstanced or is discarded whole — never a partially stripped map; probe records `passError`; retry (F4 shape) yields exactly one intact map |
| F12 | Throw injected in map `onLoad` traverse (test-build patch) | State reads *mixed/failed*, not success; error copy does not claim "map failed to load" while it is on screen; retry discards husk (one map after) |
| F13 | Retry double-tap while pending | Exactly one fetch, one parse, one map in scene (pending guard) |
| F14 | Retry tap after successful swap | No-op: still exactly one map, no re-fetch |
| F15 | All car GLBs → 404; separately one car stalls 60 s | 404: empty stalls acceptable **only** with notice; traffic still initializes. Stall: traffic/fleet appear without the hung asset (M slice) |
| F16 | One rider + one vehicle GLB → 404; separately one rider stalls | Procedural fallback for those only; other variants/vehicles swap in normally; buttons reflect state; stall does not block the rest (M slice) |
| F17 | Watchdog interaction: map delayed 90 s past title, then 404 | No fatal banner in either sub-case (disarmed at stage 2, GLB soft-class); persistent soft notice only; town-catch `fatal('town')` NOT observed for async GLB failure |
| F18 | Healthy cold control, phone Wi-Fi + throttled 1.6 Mbps | Swap settles to exactly one map, town hidden, parked fleet hidden; freeze duration recorded (not gated here); no soft/fatal copy on the healthy path |

Skipped/not checked: no browser, network, or device run (static audit per
brief); Safari's exact `WebAssembly.instantiate` rejection surface, iOS tab
OOM behavior at ≈172 MB decoded buffers, and phone decode/instancing CPU
remain **[U]** — F5/F11/F18 exist to retire them. Line refs at `33ca7a0`;
the tree is hot (batch2 just landed), so re-grep anchors before implementing.
