# SWARM3 2026-12-14 — First-load / readiness flow

Scope: `index.html` + `web/game.js` boot only, code-read at HEAD `85415a4`.
No browser run; timings below are file sizes + sequencing, not measured phone times.

## Verdict: playable early by accident, honest nowhere

The procedural town is correctly gated (`state.mode==='loading'` blocks `startRun`),
but everything the player *sees* claims readiness long before that gate opens, and
"title" does **not** mean "world ready": the 41 MB Blender GLB, parked-car/traffic
GLBs and player-rig GLBs all start fetching only *after* the title state is set,
fire-and-forget. A player can start a timed 2:00 run in the procedural town and have
the world swap to the Blender map mid-run. The one progress signal that exists is
written to a HUD line that `updateHud()` overwrites every frame, and a town-load
failure is reported behind the title overlay with no retry.

Payload on the critical path (local sizes): `three.module.js` 1,358,975 B +
`game.js` 306,244 B + 9 local modules (~120 KB) → `town.json` 2,010,306 B,
`web/blender_buildings.json` 193,063 B, `web/ground.json` 98 B → `ground.bin`
12,131,682 B, then `assets/imported/rogersville_blender.glb` 41,255,320 B
(meshopt; decoder wasm is embedded base64 in the decoder module, no extra fetch).

## Glossary (≤6)

- **Perceived performance** — how ready/fast the first screen *feels*, which here is
  decoupled from actual readiness (title panel paints at HTML parse).
- **Skeleton screen** — placeholder shaped like the coming UI/content. Absent: the
  player gets a flat `#9db2bd` canvas (`index.html:10`) under the real title panel.
- **Readiness gate** — the state check that blocks Play until a defined asset set is
  in. Exists for town.json only (`game.js:5796`), not for the GLB phase.
- **Waterfall** — sequential fetch chain where step N+1 starts only after N finishes
  (modules → town → build → GLB), so total first-load is a sum, not a max.
- **Graceful degradation** — designed fallback that keeps the game playable
  (procedural town/rigs, DEM heights). Present, but silent: player is never told.
- **Pop-in** — visible one-frame appearance/replacement of world content
  (Blender swap, rig swap, sampler swap).

## Boot sequence map (file:line)

| # | Phase | Where | Notes |
|---|-------|-------|-------|
| 0 | HTML paint: title overlay rendered `open`, buttons enabled-looking; `Loading town…` HUD text sits *behind* it; global `window.error` trap writes to that same hidden HUD line | `index.html:130,149-156,232-247` | No preload/modulepreload for GLB or modules; no disabled state, no progress element anywhere in the DOM |
| 1 | Module graph fetch+eval: three (1.36 MB), GLTFLoader, MeshoptDecoder, 9 local modules; procedural rigs built; click handlers wired; `state.mode='loading'` | `web/game.js:16-27,107-113,4064-4072` | Until eval completes, Play taps hit buttons with no listener at all |
| 2 | Parallel data fetches start: rects (193 KB), `ground.json`→`ground.bin` (12.1 MB, fire-and-forget), `town.json` (2.0 MB) | `web/game.js:6933-6951` | Rects chain swallows failure → `null`; ground chain swallows failure → DEM stays |
| 3 | `town.json` waits for rects **or a hard 4 s timeout**, whichever first | `web/game.js:6954-6955` | Slow phone ⇒ rects silently lost for the whole session (no late merge; `mergeBlenderCollision` runs once at build, `:6971`) |
| 4 | Synchronous `buildWorld()` CPU build (all procedural meshes draped via current `groundHeight`); DEM assignment `demHeight = groundHeight = …` at `:3358` | `web/game.js:6959,3338-3378,2451-2456` | **Race:** if `ground.bin` already arrived, `:3358` clobbers the bin sampler with DEM-only forever; if bin arrives after, sampler swaps under meshes already draped to DEM |
| 5 | `initSurvival()` + `initBase()`, conditional rect-merge, `placePlayer()`, then title backdrop repositioned to survival spawn | `web/game.js:6968-6979` | Title backdrop ≠ timed-run spawn (`placePlayer` downtown, `:6686-6691`) ⇒ hard cut on Play |
| 6 | **`state.mode='title'` set; render loop starts; only now do GLB/cars/rigs start loading** — `loadCars()`, `loadBlenderMap()` (41 MB fetch begins here), `initPlayerVehicles()`, all fire-and-forget | `web/game.js:6980-6998` | The waterfall's longest leg starts after the game looks ready |
| 7 | Blender callback: traverse + synchronous instancing pass, then hide all procedural town meshes + parked fleet in one frame | `web/game.js:2341-2385` | One-frame world replacement + main-thread freeze, possibly mid-run |
| 8 | Play gate: `startRun` returns silently only when `mode==='loading'`; on start the timed clock begins immediately (`state.time=120`, decremented by real elapsed capped 0.5 s/frame) | `web/game.js:5795-5805,6156-6159,6906` | No gate/feedback for GLB/rigs/traffic still in flight; clock runs through the swap freeze |

Failure legs: town.json failure → `hudVeh` text only, loop never starts, state stuck
in `loading` (`web/game.js:6999-7002`, behind overlay `index.html:73-78` z-index 8).
GLB failure → procedural town stays (by design, `:2337`), message to `hudSpeed`
(`:2390`). Cars/rigs/ground/rects failures are per-asset silent catches
(`:1582,1125,1129,6948,6935`) with procedural/DEM fallbacks.

## Top 5 readiness traps

1. **Dead-tap title (looks ready, does nothing).** Overlay is `open` and buttons are
   visually live from first paint (`index.html:149-156`), but taps before module eval
   have no listener, and taps during `loading` hit the silent `return` at
   `web/game.js:5796` — no disabled style, no "Loading…" feedback, no queued intent.
   On throttled phone data this window is most of the wait.
2. **"Title" ≠ world ready; Play enters the wrong world on a running clock.** GLB,
   cars, traffic and rigs load after `mode='title'` (`:6982-6996`); a timed run
   started then plays the procedural town, eats the meshopt-decode + instancing
   freeze mid-run, and gets the one-frame Blender swap (`:2383`) with 120 s ticking.
   Rig swap (`:1142-1149`) and traffic pop-in (`:6991`) can likewise land mid-run.
3. **Progress is written, then immediately overwritten.** The only % (Blender GLB,
   `:2386-2388`) and all load errors go to `#hud-speed`/`#hud-veh`, which
   `updateHud()` rewrites every frame (`:5485-5487`, called `:6916`) — in title too.
   Town/ground/rects fetches have no progress at all (`r.json()`/`arrayBuffer()`,
   `:6934-6940`). Net player-visible progress during the longest phases: none.
4. **Town failure is invisible and unretryable.** `hudVeh` (`:7001`) is under the
   open title overlay; the render loop never starts; buttons stay silently dead;
   the only remedy is an undiscoverable manual reload. The phase-0 error trap
   (`index.html:239-245`) has the same invisibility. (GLB failure is the honourable
   exception: playable fallback, just unannounced.)
5. **Ground-height race both ways.** Only two sampler assignments exist (`:3358`,
   `:6943`), unordered vs the parallel 12.1 MB bin fetch: early bin ⇒ permanently
   DEM heights; late bin ⇒ player/cars sample bin heights while procedural meshes
   stay draped to DEM (float/sink until/unless the Blender swap hides it; permanent
   if the GLB fails). The 4 s rects race (`:6954`) is the same class: silent,
   session-permanent degradation with no late repair.

Positive notes (keep): loading gate exists at all; GLB/rig/car failures degrade to
procedural instead of blanking; audio init waits for the Play tap (`:5802`, iOS-safe);
parked-car hide is handled in both completion orders (`:6987-6990` vs `:2384-2385`).

## Slices

**S (small, honesty + safety):**
- Disable the three title buttons in HTML; enable them (and swap the title status
  line) only when `state.mode` leaves `loading` (`:6982`); make loading-phase taps
  show that status instead of silently returning.
- Put a real status line *inside* the title panel (not behind it): phase text
  (modules → town → world) replacing `hudVeh` writes; stop routing load errors to
  lines `updateHud` clobbers — dedicate one element the HUD loop doesn't own.
- Town-fetch failure: visible error in the title panel + a Reload button
  (`location.reload()`); same surface for the phase-0 trap.
- One-line race fix: at `:3358` assign only `demHeight`, then (re)install the
  bin-preferring sampler if `groundGrid` exists — sampler choice becomes
  order-independent.

**M (medium, sequencing):**
- Start the GLB fetch at module top (transfer overlaps town/build) while keeping the
  parse/swap on load-complete; or explicitly gate a "final world" sub-state and show
  "Finishing the town…" on the title panel with the GLB % routed to the new status
  line. Decide product-wise: early-playable-procedural (current accident, made
  honest + pause the run clock during swap) vs wait-for-Blender gate.
- Aggregated weighted progress for town.json + ground.bin + GLB (fetch readers with
  known totals), shown in the title panel; retry only the failed leg (rects late
  merge, ground re-apply) instead of session-permanent loss.
- Defer instancing/rig/traffic swaps to title/paused frames, or fade through the swap.

**L (large, structural):**
- Chunked/progressive GLB (near-spawn chunk first, rest streamed) — the packed
  41 MB single file is the root constraint; revisit meshopt chunking noted in
  `docs/coverage/WEB_PERF.md`.
- Service-worker / Cache Storage for modules + GLB + bin so repeat visits skip the
  waterfall; `Cache-Control`/immutable versioning on the GLB URL.

## Proof bar (throttled-network, before calling any fix done)

On a real phone Safari (primary target; desktop DevTools throttling is supporting
evidence only), cache disabled, Slow-3G-equivalent throttle, 390×844:

1. Record four timestamps: first paint → buttons visibly respond to tap → procedural
   town visible behind title → Blender swap frame. Pass: taps during phase 1–2 give
   immediate visible feedback (disabled/status), never silent dead taps.
2. Tap Play the instant buttons enable under throttle. Pass: either it waits/gates
   with a stated reason, or the run starts in the procedural town *with the clock
   paused during the swap freeze* (screenshot the swap frame; timer must not jump).
3. Block `town.json` (request blocking). Pass: title panel itself shows the failure
   + a working Reload/tap-to-retry; no invisible-state dead end.
4. Block `rogersville_blender.glb`. Pass: procedural town playable, and a visible
   (not clobbered) notice that the detailed map fell back.
5. Block/delay `ground.bin` past town build (both orders). Pass: player stands on
   the visible ground at spawn in a screenshot — no float/sink in either ordering.
6. Delay `blender_buildings.json` past 4 s. Pass: either collision still merges late
   or the degradation is at least surfaced; `window.__rsw.collisionDropped` unchanged.
7. Repeat visit (warm cache). Pass: status sequence visibly compresses; no stale
   "Building the town…" hang.

Skipped/not checked: no live throttled run performed (code audit only, per brief);
real Safari module-failure surfacing and GLTFLoader `ev.total` behaviour under
gzip/HTTP-2 were reasoned from code, not observed; `WEB_PERF.md` GLB sizes predate
the current 41 MB file and were not re-measured. Risk: S-slice sampler fix changes
heights on the early-bin path — re-shoot spawn/road contact shots after it.
