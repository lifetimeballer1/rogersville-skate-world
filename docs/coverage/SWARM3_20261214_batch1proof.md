# Batch1 proof — SWARM3 2026-12-14 (commit 93fc92e)

Headless Edge/SwiftShader verification of batch1 only: survival sun ownership,
skate/longboard drag 0.40, honest fps (time-EMA), inventory quarantine,
`clearTransientOverlays` on exits, audio compressor. No repo code edited
(this report is the only repo write). Harness + shots + raw JSON in
`%TEMP%\opencode\batch1proof\` (`proof.py`, `proof_speed.py`, `results.json`,
`results_speed.json`, shots 01–11).

## Freeze / hygiene

- `web/game.js` SHA-256 start = end (all runs):
  `40c115ae077b6a78dbaca2f91e4957cc197b3f192c4237ea7272c2ae2a4f19ec`
- One server at a time on a free-checked port (ephemeral bind-0 port), killed
  in `finally`; port verified free after kill (attempt2 port 64456,
  attempt3 port 54873).
- No init-script storage seeding anywhere. Inventory fault injected only via
  `evaluate` + `reload`.
- Console/page errors: **0 in every completed run** (attempt2 `errors_all=[]`,
  attempt3 `errors=[]`), including boot, Play tap, M toggles, photo finish,
  free-skate and survival starts.

## Deviations adapted (read before trusting the numbers)

1. **Attempt 1 (no checks ran):** launched with legacy `--use-gl=swiftshader`;
   boot timed out at 120 s waiting for title (WebGL never came up). Adapted to
   the current probe args `--use-angle=swiftshader --enable-unsafe-swiftshader`
   (qasuite/emote pattern). Port freed, hash unchanged.
2. **Attempt 2 (1280×800, full suite):** checks 2–5, 7 completed. Checks 1/6
   inconclusive there: SwiftShader ran ≈0.3–2 fps, and sim `dt` is capped at
   0.05 s/frame, so 8 s wall ≈ <1 s sim (v only 0.35 m/s).
3. **Attempt 3 (390×844 phone viewport, speed-only):** held W until v > 6.5 and
   6-sample range < 0.25 — triggered at 6.63 m/s while still creeping
   +0.03/sample (≈0.85 fps ⇒ sim runs ≈0.04× wall). Plateau below is therefore
   the **exponential-fit asymptote** of the full v(t) series, not a directly
   observed flat plateau. Two independent vehicles gave the same answer.
4. `#over` visibility: `offsetParent` is null for the fixed overlay, so the
   assert used `.open` class + `display:flex` + screenshot.
5. Sun handle: no `__rsw.sun`; found the sole `DirectionalLight` by scene
   traverse via `__rsw.scene`.

## Results

### 1. Timed skate (+ longboard) top speed — PASS (adapted, fitted plateau)

Physics: equilibrium v = accel/drag = 3.2/0.40 = **8.0 m/s flat** (pre-fix
0.55 ⇒ 5.82). Spawn grade was −1.0…−1.7 % (aids ≈ +0.08…0.14 m/s²).

- Skate: hold W 106 s wall, 96 samples, v 0.014 → **6.63 m/s observed, still
  rising** +0.03/sample (already above the pre-fix ceiling 5.82 flat / ≈6.0
  on this grade). Exponential fit v(t)=v_eq−A·e^(−kt): **v_eq = 8.01 m/s =
  17.9 mph**, k=0.0162/wall-s, RMSE 0.066; implied drag (grade-mean corrected)
  0.41. Profile RMSE at v_eq 7.8/8.0/8.2 = 0.070/0.066/0.069.
  HUD at observed max: `15 mph · 2 fps`.
- Longboard (free skate via over-screen, Shift+Digit5, same road): 103
  samples, v 0 → 6.63 observed rising; fit **v_eq = 8.14 m/s = 18.2 mph**,
  RMSE 0.035; implied drag 0.41.
- Verdict: plateau ≈8.0–8.2 m/s / ≈18 mph with drag 0.40 — PASS, with the
  fitted-asymptote caveat above (a direct flat plateau was not reachable in
  wall time under SwiftShader sim-crawl).

### 2. Photo trap — PASS

In timed play: F → `__rsw.photoMode=true`, body `photo-mode`, photo button
`on` (shot 05: HUD hidden, Save shot shown). Forced `__rsw.state.time=0.05`
(live ref confirmed) → `state.mode='over'`, `#over.open`, display flex
(shot 06: Run-over panel, no photo UI), **`photoMode=false` and body class
cleared**.

### 3. Survival sun ownership — PASS

Survival start (stationary player ≈(1500, −2405), `survival.cycle` skipped,
1 s settle each):

| target | progress/phase | sun.position | intensity |
|---|---|---|---|
| 0.25 | 0.252 Noon | [1429.6, **117.39**, 2460.0] | 3.098 |
| 0.75 | 0.752 Dusk | [1629.6, **18.35**, 2434.4] | 1.295 |

Player moved <0.02 m between samples, so the y change (117.4 → 18.4) is the
night offset, **not** constant `SUN_OFFSET.y`=118. Dawn start sample y=38.
Shots 08/09.

### 4. Inventory quarantine — PASS

Clean boot wrote starter grant `{10,6,2}`. Then via evaluate+reload only:

- `setItem(INV_KEY,'{corrupt')` → reload ⇒ `INV_KEY+'.bak' === '{corrupt'`,
  `INV_KEY` **unchanged** (`'{corrupt'`), in-memory starter kept but not
  persisted over the corrupt copy.
- `setItem(INV_KEY,{version:1,wood:7,cloth:3,metal:2})` → reload ⇒
  `__rsw.inventory = {7,3,2}` and storage key intact.

### 5. Audio — PASS (with stated limit)

Real click on Play (→ `initAudio` with compressor, batch1) then keyboard
M ×2: toast `Sound off (M)` → `Sound on (M)`; **0 console/page errors**
before, during and after (whole session). Limit: the audio graph is a
module closure (`audio`/`muted` not exposed on `__rsw`), so the compressor
node itself is **not probeable** — evidence is tap+toggle behaviour and the
absence of errors only.

### 6. FPS honesty — FAIL in this environment (software-render floor)

Same-window honest rAF vs HUD text (SwiftShader software rendering throughout;
**not** hardware/phone evidence):

- Phone viewport: **3 frames / 3541 ms = 0.85 fps** vs HUD `2 fps`.
- Desktop viewport: 1 frame / 3125 ms = 0.32 fps vs HUD `2 fps`.

HUD is finite but saturates at its 2 fps floor: the time-EMA input is capped
(`m = min(rawDt, 0.5)` in `frame()`), so `fpsEma ≥ 2.0` by construction no
matter how slow the render. Batch1's time-EMA is in place, but below 2 fps
the HUD cannot be "sane vs RAF" — reported FAIL, root-caused, not hidden.

### 7. Smoke — PASS

Free skate from over-screen: `mode=play, timed=false, survival=false`.
Survival: `mode=play, survival=true, timed=false`, day 1. Both error-free;
quit-to-title via pause also clean (`mode=title`).

## Console errors

None. Attempt 2 `errors_all = []`; attempt 3 `errors = []` (console `error`
+ `pageerror` listeners for the full session, including both reloads).

## Skipped / not checked

- Direct (unfitted) speed plateau and >2 fps HUD behaviour — unreachable under
  SwiftShader here; needs hardware-GPU or on-device run.
- Compressor node graph internals — closure-private, see check 5 limit.
- No other modes/vehicles, no Blender, no code changes.
