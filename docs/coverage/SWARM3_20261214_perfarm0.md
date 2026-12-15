# SWARM3 2026-12-14 — Perf Arm 0 baseline (software-render only)

**This is a SwiftShader (CPU software WebGL) baseline. It is NOT phone fps
and must never be quoted as such** — prior headless SwiftShader runs read
~1–2 fps where the phone is unmeasured (`WEB_PERF.md`, spike §5). Every fps
below is honest rAF counting in that software renderer.

Arms per `SWARM2_20261214_perf_spike.md` §2.1: **Arm 0 run** (current shipped
pack, instancing default). **Arm 0b NOT run**: link below — the brief allowed
exactly one headless session, and each `?inst=` variant needs its own full
~21 s-to-world load, so the sweep is deferred, not silently dropped.

- Tree: junction `rogersville-world`, HEAD `80d325f`, GLB
  `assets/imported/rogersville_blender.glb` = 41,255,320 B (rebuild #5 size).
- One session: Chromium 151.0.7922.34 headless, `--enable-unsafe-swiftshader
  --use-angle=swiftshader-webgl`, viewport 390×844 DPR 2, mobile/touch
  context (coarse pointer ⇒ boot pixelRatio cap 1.5, `game.js:259`).
  One local server on 127.0.0.1:18741 (first free port), killed in `finally`,
  port re-verified free afterwards. **No init-script, no storage clobber**
  (no `add_init_script` at all; fresh ephemeral context only), no code edits.
- Probe script + raw JSON + 4 shots: `%TEMP%\opencode\perfarm0\`
  (`probe.py`, `results.json`, `01_title.png` … `04_turner_lindsey.png`).
  Session wall 138.5 s.

## Freeze proof (SHA-256, start = end)

| file | SHA-256 (both reads identical) |
|---|---|
| `web/game.js` | `86759BA6C56D581AF558A025466740B4DD75CB7014D7C250D63D927E914433B9` |
| `web/scavenge.js` | `39285589F52C188510E90FFC72299C957863175E230C433482E221B814CC1A8E` |

`git status --porcelain -- web/game.js web/scavenge.js` empty before and after.

## Instancing state — toggle is real, Arm 0b deferred

`?inst=` exists in the shipped loader (`game.js:2361`, read via
`URLSearchParams`): `off`, `tile`/`1`, `global`, `<metres>`,
`<cell>:<dense>`; no param ⇒ `INSTANCING_DEFAULT_OPTS` 150 m / 100 m dense
≥300 (`game.js:2332,2371`). This run used **no param ⇒ default 150/100 (Arm 0)**.
Live proof from `__rsw.instancing`: 21,874 → 4,044 mesh calls map-wide,
19,442 meshes instanced into 1,612 `InstancedMesh` groups over 458 cells
(8 dense signatures); map after pass: 13,141 descendants, 3,934 meshes.
Arm 0b (`off`/`tile`/`150:100`/`150:50`) remains **[U]** — needs its own
session(s); do not extrapolate the proto's instancing-off numbers.

## Baseline table (method per number)

`renderer.info` method (all rows): synchronous in-page
`info.reset(); info.autoReset=false; renderer.render(scene,camera); read
info.render` — one forced render at the then-current camera/state, taken
**outside** RAF windows so it cannot skew them. Caveat: with shadows on
(title row) that single render's count includes the shadow-map pass; with
shadows off (all play rows — governor had already stepped down, see below)
it is the main pass only.
RAF method (all rows): own `requestAnimationFrame` counter installed in-page;
fps = Δframes / Δ`performance.now()` over the window. HUD EMA never used.

| View | Calls | Triangles | Honest RAF (10 s wall window) | Governor state at read | Notes / method |
|---|---:|---:|---:|---|---|
| Title (entrance overlook, player at survival spawn 1500,−2405) | 1,186 | 1,846,644 | — (no window) | pixelRatio 1.5, sun shadow **on** | Actual title camera, not downtown. Info read before any window. |
| Downtown spawn, stationary (Free skate, skate; player ≈2279.0,−3050.1 after window) | 1,052 | 3,174,108 | **0.57 fps** (6 frames / 10.49 s, 1,748 ms/frame) | pixelRatio **1.0**, shadows **off** | Gameplay camera behind player. HUD showed "2 fps" — that is the EMA floor (dt capped 0.5 s, `game.js:6909`), not the true rate. |
| Downtown driving (car, W held 10 s wall from spawn) | 900 | 3,146,641 | **0.73 fps** (8 frames / 10.89 s, 1,361 ms/frame) | pixelRatio 1.0, shadows off (after a reset on vehicle change, below) | **Creep, not cruise**: game dt clamped 0.05 s/frame (`game.js:6905`) ⇒ 8 frames ≈ 0.4 s game time; displacement 0.92 m, v 0.14→2.67 m/s. |
| Turner Lindsey mid-route (TL688 point 684.3,−834.5, car) | 81 | 428,479 | **0.77 fps** (8 frames / 10.44 s, 1,305 ms/frame) | pixelRatio 1.0, shadows off | Teleported (see caveats), nearest "Turner Lindsey Road" segment 1.8 m away (687.6,−836.5)→(683.2,−835.4), heading along it; camera polled to <30 m of player before the window. |

Quantization warning: 6–8 frames per window ⇒ ±1 frame ≈ ±12–17% on fps.
These are order-of-magnitude software baselines, not precision timings.

Not comparable 1:1 to `WEB_PERF.md` pinned-camera tables (954 calls /
1,744,634 tris at downtown spawn): different camera (gameplay chase vs
pinned eye-6 m probe), different governor state (PR 1.0/shadows off here),
and rebuild #5 pack vs the pack behind that table. Re-base any merge/LOD
prediction on this Arm 0 row set, not on the older table.

## Governor readouts

`govStep`/`govLowT` are **not exposed** on `window.__rsw` (module-local,
`game.js:2179`); readouts here = `renderer.getPixelRatio()` + directional-
light `castShadow` traverse + the governor's own console logs.
Sequence observed: in play at spawn it stepped 1.5 → 1.25 → 1.0 → shadows
off (console: `[rsw] auto-quality: fps 2 <28 for 4s, pixelRatio -> …` ×3);
vehicle change to car reset it (`pixelRatio=1.5 shadows on`, `game.js:2191`)
and it re-exhausted to 1.0 + shadows off before the TL read.
At every play snapshot after settling: pixelRatio 1.0, shadows off.
(The "fps 2" inside those log lines is the same capped EMA as the HUD.)

## Load timing (no performance marks exist in game code — polled states)

No `performance.mark` calls in `game.js`; transitions were polled every
0.25 s wall from navigation start, so each stamp is an upper bound
(poll granularity + main-thread blockage during decode/instancing):

| Milestone | ms from nav start | Method |
|---|---:|---|
| responseStart / DOMContentLoaded / load (HTML shell only) | 161 / 436 / 489 | Navigation Timing entries (in-page clock) |
| `window.__rsw` exists | 516 | 0.25 s poll |
| Title playable (`state.mode=='title'`, town built, rAF loop starting) | 2,891 | 0.25 s poll |
| World visible (`__rsw.blenderMap` set **and** instancing stats present) | 20,609 | 0.25 s poll; both stamps identical — instancing runs synchronously in the GLB-load callback right after `scene.add` (`game.js:2350-2375`), no poll can land between them |

Contaminated stamp, reported for completeness only: click→`mode=='play'`
read 16,687 ms, but the title info-render + title screenshot (ReadPixels
stalls, below) ran immediately before the click and Playwright's click +
poll evaluates queue behind ~1.7 s frames — **not** a clean click latency.

## Console errors

- Page errors: **none**. Failed requests: **none**. Console `error` type: **none**.
- 4 × WebGL warnings: `GPU stall due to ReadPixels` (GL_CLOSE_PATH_NV,
  Performance) — SwiftShader screenshot/readback stalls around the shots.
- Info logs only otherwise: pedestrians, ambient traffic, governor (above).
- Probe housekeeping: the script's redundant second `browser.close()` in
  `finally` logged "Event loop is closed" after Playwright had already
  closed it — harness noise, browser/server verified gone (server exit,
  port 18741 free on re-bind).

## Caveats (load-bearing)

1. **SwiftShader ≠ phone.** 0.6–0.8 fps here says the software renderer is
   slow at 3.17 M submitted tris downtown; it says nothing about phone fps,
   which remains **[U]** until the spike §5 phone discriminator runs.
2. **Driving windows are creep** (dt clamp 0.05 s): at software speeds a
   10 s wall window is ~0.4 s of game time. TL was reached by teleport +
   camera-settle poll, not by driving 1.6 km at 0.7 fps.
3. **Governor had already degraded every play read** to pixelRatio 1.0 /
   shadows off — call/tri counts are main-pass-only there, and filling
   cost in these rows is below boot state. Title row is the only
   shadows-on read (and includes the shadow pass).
4. Single session, single run per view, 6–8-frame windows: treat deltas
   < ~20% as noise. Re-run Arm 0b in its own session before any go/no-go.

Skipped / not checked: Arm 0b sweep (`?inst=off/tile/150:50` — toggle
verified in code only), phone fps of any kind, decoded-memory/GPU timing,
any GLB recount (rebuild #5 prim counts still [U] per spike §1.3).
