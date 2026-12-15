# SWARM3 — Failure Modes + Error HUD (2026-12-14)

Scope: WebGL unavailable, GLB/texture load fail/slow, localStorage
full/unavailable, pointer lock/touch edge cases, resize/orientation, tab
visibility suspend/resume, governor thrash — against the repo rule
(`AGENTS.md`, "The game"): *playable with no console; every failure goes to
the HUD; audio is always optional.* Code-only audit at junction HEAD
`85415a4` (docs-only commit over the stated `9a35bbd`). Evidence refs are
`web/game.js` / `web/base.js` / `index.html` unless noted. No browser run;
storage depth is in `SWARM3_20261214_saves.md` and is cited, not repeated.

## Verdict

**Not compliant for loader/display failures; compliant for audio.**
In-frame exceptions, visibility pause, and build-economy refusals do reach
the HUD. But the main loader paths write their errors to `hudSpeed` /
`hudVeh`, which `updateHud()` overwrites **every frame**
(`game.js:5485-5487`) — Blender-map, instancing, and parked-car errors and
progress live for ≤1 frame. Boot failures (WebGL, module import, `town.json`,
storage reference) land behind the open title overlay and the Play buttons
then fail silently. Governor steps are `console.log`-only. Audio is the
model citizen: created only on a user gesture, every failure swallowed,
gameplay never depends on it (`game.js:5581-5627, 5802, 5980`).

## Glossary

- **Clobbered HUD write** — assigning `hudVeh`/`hudSpeed` from an async
  loader while `updateHud()` rewrites both lines next frame.
- **Dead title** — boot failed before `state.mode='title'`, so the title
  panel is open, its buttons look live, and taps silently no-op.
- **Fail-soft fallback** — degraded substitute kept playable (procedural
  town/rigs, DEM sampler); correct strategy, currently unannounced.
- **Stuck input** — `input.*` left `true` because the matching
  `keyup`/`pointerup` fired while hidden, unfocused, or paused.
- **Context lost** — WebGL context destroyed (GPU reset / iOS memory);
  Three logs it and suppresses rendering, game logic keeps running.
- **Governor latch** — quality only steps *down* during play (4 s < 28 fps
  per step) and only steps back up on vehicle change
  (`game.js:2176-2178, 2191-2199`): no oscillation by design, but the reset
  path can be spammed.

## Failure inventory

| # | Trigger | Current behavior | Evidence |
|---|---|---|---|
| 1 | WebGL unavailable at boot | `new THREE.WebGLRenderer` unguarded at module top level; throw aborts the whole module (no wiring, no loop). Index shim may catch it into `hudVeh`, but the title overlay (z 8) covers the HUD and module-load errors don't reliably fire `window.onerror`. No "WebGL unavailable" text, no retry. | `game.js:258`; `index.html:73-78,130,149,232-247` |
| 2 | WebGL context lost/restored mid-run | No game listener. Vendored Three `preventDefault()`s (restore possible) but only `console.log`s; while lost, rendering no-ops and `update()` keeps simulating invisibly. No HUD, no pause, no reload prompt. | `web/three.module.js:28962,29380-29386`; no `webglcontextlost` in `game.js` |
| 3 | Module/import failure (`three`, `game.js` deps, `credits.js`) | Static imports; a 404 aborts before any game code. Title buttons (wired in `game.js:4064-4072`) stay dead; credits buttons dead separately. Shim coverage browser-dependent; HUD still says "Loading town…" behind the overlay. | `game.js:16-27`; `index.html:256-285` |
| 4 | `town.json` slow / 404 | No timeout, no progress in the title panel. HUD gets "Building the town…" before fetch (`:6928`) but the overlay hides it; Play taps hit `state.mode==='loading'` and silently return. On 404 the catch writes `hudVeh` — behind the still-open title — and the game is a dead title forever. | `game.js:6950-7002, 5796`; `index.html:149` |
| 5 | `blender_buildings.json` slow/fail | Silent: `.catch(() => null)` and a 4 s race, then OSM-only collision/downtown anchor. Plausible invisible-wall difference, never announced. | `game.js:6933-6935, 6954-6957` |
| 6 | `ground.json`/`ground.bin` fail | Silent DEM-sampler fallback (by design). Heights change under built meshes with no notice. | `game.js:6937-6948` |
| 7 | Blender GLB slow/fail | Progress + error write `hudSpeed` (`:2387-2391`) → clobbered by `updateHud` next frame. Procedural town stays (good fallback) but the player is never told which map is live. No timeout. | `game.js:2338-2392, 5486-5487` |
| 8 | Instancing pass throws | Error → `hudSpeed.textContent` (`:2378-2380`) → clobbered same way. Map still loads uninstanced, silently slower. | `game.js:2372-2381` |
| 9 | Player/rider/ped GLBs fail | Per-asset `.catch(() => {})`; procedural rigs/rider remain. Only trace: rider buttons `disabled` in pause (`:1209-1210`). No toast; `initPedestrians` failure likewise silent. | `game.js:1114-1151, 1147` |
| 10 | Parked-car GLBs fail | Loader `onError` resolves the promise (`:1582`), so `placeCars` just skips missing templates (`:1592`) and the `hudSpeed` catch in the boot chain (`:6992-6994`) is dead code for this path. Empty parking, no notice. | `game.js:1573-1585, 6985-6994` |
| 11 | Sign textures fail | `TextureLoader.load` with no error callback (`:3248`); failed signs render blank. (Business boards are canvas-drawn and unaffected.) No HUD. | `game.js:3241-3253` |
| 12 | Base data (`base_sites/pieces.json`) fail/slow | `base.js` emits a load error → boot toast for 3 s (`:625`; wired `:5226-5229`), then Build forever says "Base data still loading…" (`:5147`) — a permanent wrong diagnosis. | `web/base.js:605-628`; `game.js:5147, 5226-5229` |
| 13 | `base_sites.json` (shell fetch) fail | Silent fallback to `base.getSite()` line. Acceptable, unannounced. | `game.js:5215-5218` |
| 14 | `localStorage` reference itself throws | `storage: localStorage` is evaluated unguarded; where access is blocked this throws inside `initBase()`, aborting the whole town-boot `.then` (rAF never starts) and surfacing as the misleading "Could not load the town map". | `game.js:5223, 6969-7002` |
| 15 | Storage quota/write fail — economy | Best-in-class: wallet/survival saves return `false` + `noteSaveOutcome` ("✗ Not saved", `:4232-4241`); place/remove/repair/death paths toast "not saved — not charged" (`:4404, 4433, 4672, 4851`). Caveat: the persistent line lives inside the build palette (`:5016-5045`, initial text optimistically "Base autosaves automatically", `:5018`), invisible outside build mode. | `game.js:4232-4242, 5016-5045` |
| 16 | Storage quota/write fail — cosmetic/profile | `rsw.best :129-135`, `rsw.rider :941`, `rsw.challenges :1278`, `rsw.photo.v1 :1303`, site archives `:4503-4505` swallow throws with **no HUD at all** — silent session-only loss (see saves audit risks 1–5). | `game.js:129-135, 941, 1278, 1303, 4504` |
| 17 | Audio unavailable / suspended / interrupted | Compliant: `AudioContext` created only from `startRun`/`resumeGame` gestures; constructor and `resume()` failures swallowed (`audio=null`), per-frame and one-shot sounds catch-all silent. iOS interruption → silently no sound, game unaffected. This is the "audio always optional" rule working as intended. | `game.js:5581-5627, 5718-5720, 5790-5792, 5802, 5980` |
| 18 | Pointer lock denied / unavailable | **N/A by design** — no `requestPointerLock` anywhere (grep: zero); look is drag/pinch (`:4082-4158`). Nothing to fail. | `game.js:4088-4158` |
| 19 | Touch edge: stuck pad/canvas input | Pads handle `pointerdown/up/cancel/leave` (`:4017-4034`); canvas handles `pointerup/cancel` + capture (`:4088-4154`). But no `lostpointercapture` and no blur/hide clearing: capture loss without a following up/cancel leaves `dragAt`/`activePointers` stale; `setPointerCapture` itself is unguarded (`:4099`). | `game.js:4017-4034, 4088-4154` |
| 20 | Stuck keyboard input across suspend | `keydown/keyup` set/clear `input` (`:3976-4015`); `pauseGame()` never calls the existing `zeroInput()` (`:5134`, used only on build enter/exit `:5151,5162`). Release a key while hidden/paused → keyup missed → phantom throttle on resume. Same for a pad held through `visibilitychange`. | `game.js:3976-4015, 4078-4080, 5134, 5966-5976` |
| 21 | Resize / orientation / URL-bar | `resize()` on `window.resize` only, from `innerWidth/Height`, no 0-size guard (`aspect = w/h` → Infinity/NaN frame possible), no `visualViewport`/`orientationchange` listener (grep: zero). Canvas CSS is `100vh` while the panel already documents the mobile-Safari `100vh`-under-toolbar problem and uses `dvh` — canvas didn't get the same fix, so toolbar transitions can stretch briefly. Rotation generally fires `resize`, so this is transient, not fatal. | `game.js:314-322`; `index.html:13,79-82` |
| 22 | Tab hidden → suspend/resume | Good core: `visibilitychange` pauses play (`:4078-4080`); `update()` early-returns when not `play` (`:6146-6149`); sim dt capped 0.05 s and run-clock credit capped 0.5 s per frame (`:6904-6906`) so the first frame back can't jump the clock. Governor clock is likewise clamped and reset when not playing (`:2204-2206`). Gaps: no `window blur` pause (desktop overlap alt-tab keeps running, rAF-throttled), no `pagehide/pageshow`/bfcache handling (audio ctx and pointers can be stale after a bfcache restore). | `game.js:4078-4080, 6146-6149, 6902-6910, 2202-2206` |
| 23 | Governor step-down (low fps) | Steps pixelRatio then shadows after 4 s < 28 fps — but every step is `console.log`-only (`:2215-2221`). The fps number itself is in the HUD speed line (`:5487`), so degradation is inferable, never explained. | `game.js:2176-2223, 5487` |
| 24 | Governor thrash via vehicle cycling | Down-steps can't oscillate (latch), but **every** `setVeh` calls `resetGovernor()` (`:3930-3932`) restoring max pixelRatio + shadows and reallocating the framebuffer (`:2191-2199`). Rapidly cycling vehicles in the pause menu (or Shift+digit) re-triggers full-quality reallocations with no cooldown and no HUD note; cached step list (`:2181-2189`) also goes stale across DPR-only changes. | `game.js:2181-2200, 3930-3932` |
| 25 | Exception inside the frame loop | Caught → `hudVeh = 'Game error: …'` → rethrown, killing rAF (`:6921-6925`): the message sticks because the loop is dead — but in survival `#hud` is `display:none`, so the fatal error is invisible exactly in that mode. No reload affordance. | `game.js:6911-6925`; `index.html:110-114` |

## Top 5 silent-failure risks

1. **Clobbered HUD writes (rows 7, 8, 10, 23).** Any loader that reports
   via `hudSpeed`/`hudVeh` is racing `updateHud()` (rewrites both every
   frame, `game.js:5485-5487`) — and in survival the whole `#hud` is
   hidden (`index.html:110-113`). Blender-map failure, instancing failure,
   car failure, governor steps: all effectively console-only on a phone.
   *This single pattern breaks the repo rule most often.*
2. **Dead title on boot failure (rows 1, 3, 4, 14).** WebGL throw, module
   404, `town.json` 404, and the unguarded `localStorage` reference all
   abort boot before `state.mode='title'`; the error text (if any) sits
   behind the z-8 title overlay while Play taps silently return
   (`game.js:5796`). User symptom: "buttons do nothing," no console on a
   phone. Worst-case mislabel: storage-blocked reads as "Could not load
   the town map" (`:7000-7002`).
3. **Context lost = invisible simulation (row 2).** After a GPU reset the
   canvas freezes but physics, timers, and input keep running
   (`update()` has no render-health check). The player can drive blind,
   lose a timed run, or raid-resolve off-screen. Three's own handler is
   `console.log` + `preventDefault` (`three.module.js:29380-29386`).
4. **Stuck input after suspend/blur (rows 19, 20).** `pauseGame()` doesn't
   zero input, there's no `blur`/`lostpointercapture` clearing, and a
   key/pad released while hidden is never seen again — resume starts with
   phantom gas/steer. `zeroInput()` already exists (`:5134`); it's just
   not called on the suspend paths.
5. **Governor is console-only and reset-spammable (rows 23, 24).** Quality
   drops are never explained on the HUD, and `setVeh → resetGovernor`
   (`:3932`) restores full pixelRatio/shadows on every vehicle change —
   cycling vehicles during a low-fps stretch repeatedly reallocates the
   drawing buffer (visible hitch) and restarts the 4 s step-down ladder,
   with only `console.log` as evidence (`:2199`).

Honorable mention: base-data failure permanently misdiagnosed as "still
loading" (row 12), and the storage reference throw (row 14) — both one-line
fixes in the S slice below.

## Hardening slices

### S — hours, each independently shippable

1. **One error surface that `updateHud` can't clobber.** Route loader/
   governor/context errors to `toast()` (already survival-visible,
   `index.html:105-114`) or a dedicated `#err` line, with de-dupe. Swap
   the `hudSpeed` writes at `game.js:2376-2390, 6993` and governor logs at
   `:2199, 2215, 2220` to `toast(msg, 3)`. Fixes risks 1, 5 (announce half).
2. **Live title status + disabled Play until ready.** Put the boot status
   inside the title panel (the overlay is what's visible), set
   `play/free/survive` disabled while `state.mode==='loading'`, and make
   the `town.json` catch (`:7000-7002`) write there with a Retry (reload)
   button. Fixes the dead-title half of risk 2.
3. **Guard the two unguarded boot throws.** Wrap `new THREE.WebGLRenderer`
   (`:258`) with a feature-detect + try/catch that reports "WebGL
   unavailable — try another browser" to the title status; pass storage
   via a safe getter (`try { return localStorage } catch { null }`)
   instead of the bare reference at `:5223`.
4. **Context-lost handling.** `canvas.addEventListener('webglcontextlost')`
   → pause + toast/banner "Display lost — tap to reload";
   `webglcontextrestored` → resume prompt. Stop `update()` while lost.
   Fixes risk 3.
5. **Zero input on every suspend path.** Call `zeroInput()` in
   `pauseGame()` (`:5966`), on `visibilitychange`-hide, on `window blur`,
   and add `lostpointercapture` → same clearing for pads and canvas.
   Fixes risk 4.
6. **Governor reset cooldown.** In `resetGovernor()` (`:2191`), ignore
   resets < 3 s after the last one (and don't reset from pause-menu
   cycling more than once per pause open). Fixes risk 5 (thrash half).
7. **Fix the two mislabels.** Base-ready failure → distinct toast/state
   ("Base data failed to load — build unavailable") instead of eternal
   "still loading" (`:5147` vs `base.js:625`); frame-error surface →
   `toast()` so it's visible in survival (row 25).

### M — a day or so

8. **Load state machine with timeouts.** `town.json` and the Blender GLB
   get explicit status in the title panel / toast: progress %, then on
   settle either "Blender map loaded" or "procedural town (map failed to
   load)". Add AbortController timeouts so slow networks degrade
   announced, not indefinite-loading. Covers rows 4–8.
9. **Texture load errors → canvas fallback.** `signTexture` (`:3245-3253`)
   passes an `onError` that swaps in `signTextTexture`-style canvas
   texture; same treatment for any future `TextureLoader` use.
10. **Resize hardening.** Guard `w/h > 0` in `resize()` (`:314-320`),
    listen to `visualViewport.resize` as well as `window.resize`, and
    align canvas CSS with the panel's `dvh` approach (`index.html:13`
    vs `:79-82`). Recompute governor steps when DPR changes.
11. **Boot watchdog.** A `setTimeout` in `index.html`'s shim: if
    `window.__rsw` never appears, write "failed to start — check
    connection / try again" into the title panel. Covers module-import
    failure (row 3) without touching game code.
12. **Boot storage probe** (joins saves-audit S5): one try/set/remove at
    boot; on throw, one-time toast "storage unavailable — progress won't
    persist this session". Makes row 16 honest at boot; per-store
    quarantine/atomicity stays with the saves M-slice.

### L — deliberate

13. **Central `reportError(context, err)` bus**: de-dupe + rate-limit +
    toast + `console` (dev evidence), used by every catch site above.
    Replaces ~25 ad-hoc `catch {}` / `hudSpeed` writes with one policy:
    nothing user-visible fails silently; dev-only fallbacks stay silent
    by explicit choice.
14. **Fault-injection CI lane** (proof bar below as a script): headless
    route interception (404/delay per asset), `WEBGL_lose_context`
    forcing, fake throwing/quota Storage, visibility/blur simulation.
    Asserts HUD text per scenario. This is what stops regressions of
    rows 1–25.
15. **bfcache/`pageshow` recovery**: on `pageshow` with `persisted`,
    re-check audio ctx state, canvas context, and input; re-init or
    prompt reload. Covers row 22's remaining gap.

## Proof bar (fault-injection steps)

Each step: inject → observe → pass iff the stated HUD/behavior appears.
Desktop/headless evidence is supporting only; final lane is the phone
build (the repo's primary test target).

1. **WebGL off** (block context creation / remove SwiftShader): title
   panel shows "WebGL unavailable", Play buttons disabled or explain on
   tap, zero silent taps. 
2. **Context loss mid-run**: `WEBGL_lose_context.loseContext()` during
   play → within a frame: banner/toast "display lost", clock frozen
   (compare `state.time` before/after 5 s), input zeroed;
   `restoreContext()` (or reload button) returns to a live frame.
3. **Slow/404 `town.json`**: intercept → delay 10 s: title status shows
   loading, Play disabled; then 404: status shows failure + Retry,
   no dead buttons.
4. **Blender GLB 404 and sign-texture 404**: game starts on procedural
   town; a toast naming the fallback persists ≥ 3 s (not one frame);
   signs show fallback art, not blank boards.
5. **Storage blocked/quota**: throwing fake `localStorage` → boot toast
   "storage unavailable"; quota-throw on place → "not saved — not
   charged" toast visible **outside** build mode; reload → no crash,
   in-memory session intact.
6. **Suspend with held input**: hold Gas/W, hide tab (and separately
   blur the window), release while hidden, return + resume → player
   velocity stays 0 until a fresh press. Repeat with a touch pad held.
7. **Resize/orientation**: rotate phone and toggle the Safari URL bar
   repeatedly → no stretched frame after settle, no NaN aspect
   (probe `camera.aspect` finite), HUD/pads stay ≥ 44 px targets.
8. **Governor**: throttle CPU to force < 28 fps sustained → one toast
   per quality step ("quality reduced for smoothness"), fps still in
   HUD; then cycle vehicles 10× in 2 s → at most one quality reset
   (probe `renderer.getPixelRatio()` transitions), no per-tap realloc.
9. **Audio blocked**: deny/`undefined` `AudioContext` → run starts,
   plays, and ends normally; at most one subtle notice. (Rule: audio
   failures must never gate play.)
10. **Regressions green**: `python -m pytest tests -q` plus the existing
    headless probes (`window.__rsw` checks in `game.js`) still pass;
    no new `console`-only user-visible event in `grep -n "console\."`
    over `web/game.js` outside dev probes.
