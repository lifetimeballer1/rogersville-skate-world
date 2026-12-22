# Wave B — S8 phone composite + rider outline behind a boot frame probe

Branch `wave-b-phone-post-probe`, cut from `fix/swarm-polish-audit` at `5742ff8a`
(PR #397). Builds on the S8 one-composite phone pass (`web/visual_post.js`,
`web/visual_grade.js`) and PR #397's Q0 lamp cards / vignette-off changes.

## What changed

- **`web/phone_post_probe.js`** (new, pure, Node-importable): the boot-time
  frame probe.
  - `PHONE_POST_PROBE`: `windowMs: 1500`, `minFrames: 12`, `floorFps: 50`,
    `maxP95Ms: 34`, `warmupFrames: 2`, `maxGapMs: 2000`.
  - `parsePhonePostForce`: `?phonepost=1|on|pass|true` keeps Q1 without
    measuring; `?phonepost=0|off|fail|false` sheds to Q0; default runs the
    probe. Headless evidence only.
  - `evaluatePhonePostProbe`: mean fps >= 50 and p95 <= 34 ms over the window
    (after warmup) passes; too few frames, below-floor or p95-spike fails.
  - `createPhonePostProbe`: `begin(now)`, `sample(dtMs, now)`, `force(mode)`,
    `state()`, `isRunning()`, `result()`. A frame gap > 2 s (tab switch or
    multi-second stall) restarts the window instead of counting as a sample.
- **`web/game.js`**:
  - `PHONE_POST_BOOT = true`; `PHONE_POST_FORCE` parsed from `?phonepost`;
    `phonePostProbe` created and exposed on `window.__rsw.phonePostProbe`.
  - `visualQualityLevel()`: `postShed` -> 0; on `PHONE_SUSTAINED` returns 1
    until `govStep >= 2` (and 0 if `PHONE_POST_BOOT` is false); desktop logic
    unchanged.
  - `postShed` starts true only for `?phonepost=0`. `applyPhonePostProbeResult`
    keeps Q1 on pass and sets `postShed = true` + `applyVisualQuality()` on
    fail (the same Q0 direct-render path as the governor's post rung).
  - `beginPhonePostProbe()` runs right after `loadScreen.ready()` /
    `rsw:phone-ready`; `tickPhonePostProbe(t, rawDt)` runs in the frame loop
    after the fps EMA update.
  - `resetGovernor()` preserves `atmosphereShed` / `postShed` (and skips
    `post.resetShed()`) on `PHONE_SUSTAINED`, so a vehicle change cannot put
    Q1 back after the probe or governor shed it. Desktop still resets.
  - Diagnostics gain a `phonePost` block: `boot`, `forced`, `probe`,
    `visualQuality`, `filmic { quality, phonePost, passes, msaa, hdr,
    fbFallback }`.
  - Rider outline: `applyVisualQuality()` still calls
    `setRiderOutline(activeRig.riderClone, q >= 1)`. Live riders are the
    new-model GLBs from PR #391, whose ink hull is baked into the GLB as a
    `*_ink` mesh (material `ink`); `setRiderOutline` toggles the legacy
    runtime hulls (`__rswOutlineMeshes`) and is a no-op on new-model riders.
    The probe therefore reports both `legacy` and `baked` ink meshes.
- **`sw.js`**: `./web/phone_post_probe.js` added to `MODULES`; cache bumped to
  `rsw-runtime-v4`.
- **Tests**:
  - `tests/js/phone_post_probe_test.mjs` (new, 90 checks): config, force
    parsing, pure decisions (60 fps pass, 30 fps shed, too-few-frames,
    15%/30% dropped frames, p95 spike, invalid samples, percentiles), state
    machine, warmup, gap restart, forced results, mid-window `force()`.
  - `tests/js/vfx_screen_pass_test.mjs` (99 checks): replaced the old
    `PHONE_POST_BOOT = false` guard with Wave B guards (boot true, import,
    probe creation, Q1 until `postShed`, begin/tick wiring, probe fail sheds,
    `resetGovernor` preserves phone look state, reset log, outline q >= 1,
    diagnostics).
  - `tests/test_phone_post_probe.py`: runs both JS suites under pytest.

## Evidence

Headless Microsoft Edge on this Windows device, 390x844 CSS pixels, DPR 3,
iPhone Safari 17 UA (`--headless=new`, `--ignore-gpu-blocklist`,
`--enable-unsafe-swiftshader`). **Not a real iPhone**; the owner's iPhone 14
frame-time confirmation is the post-merge step.

Probe: `headless-edge-probe-wave-b.mjs` -> `wave_b_probe.json`.
Final run 2026-12-22T17:18:47Z–17:23:04Z: **42 checks passed, 0 failed**,
0 console errors, 0 page errors, 0 log errors, 0 HTTP errors, no frame/visual
errors.

### Screenshots (390x844 PNG, HUD on)

| File | View | What it shows |
|---|---|---|
| `spawn_1295_q0_before_390x844.png` | Spawn 1295, Day 1 Dawn, Q0 forced-fail | Flat direct render: no ink/paper/bands/vignette; rider on foot (guided step 0) |
| `spawn_1295_q1_after_390x844.png` | Same spawn, Day 1 Dawn, Q1 forced-pass | S8 composite: ink contours, value bands, paper tooth, vignette, grade; rider ink hull visible |
| `downtown_q0_before_390x844.png` | Downtown strip, Day 1 Dawn, Q0 | Flat direct render |
| `downtown_q1_after_390x844.png` | Same downtown view, Q1 | S8 composite look |
| `raid_night_q0_before_390x844.png` | Raid night at the base, Day 4 Night, Q0 | Flat direct render; radio card/banner closed for an unobstructed view |
| `raid_night_q1_after_390x844.png` | Same raid night view, Q1 | S8 composite look |

Both runs clear storage before loading (navigate to `about:blank`, CDP
`Storage.clearDataForOrigin`, plus a new-document `localStorage.clear()`), so
Q0 and Q1 spawn on the same Day 1 Dawn clock (06:07 vs 06:08; cycle 2.9 vs
3.0 s). The fresh survival start's guided step 0 intentionally puts the rider
on foot (`web/guided_start.js:751-753`), so the spawn/downtown shots show the
walk rig; the ink hull is visible on it. `qa.nightRaid()` forces Day 4 Night
and starts the raid.

### Probe stats (final run)

| Check | Q1 forced-pass | Q0 forced-fail |
|---|---|---|
| Boot `visualQuality` | 1 | 0 |
| `filmic.phonePost` | true | false |
| `filmic.passes` | `["scene-hdr","composite-phone"]` | `["scene-direct"]` |
| `filmic.msaa` / `hdr` / `fbFallback` | 0 / true / null | (direct) |
| `filmic.width x height` | 487 x 1055 | (direct) |
| `bandCount` / `bandSoftness` / `vignetteMax` | 4 / 0.75 / 0.36 | — |
| `grainActive` / `depthActive` / `inkFrom` | 0 / false / `luma` | — |
| Boot frame `calls` / `sceneCalls` / `compositeCalls` | 188 / 187 / **1** | 148 / 148 / **0** |
| Spawn frame `compositeCalls` | 1 | 0 |
| Downtown frame `compositeCalls` | 1 | 0 |
| Raid frame `compositeCalls` | 1 | 0 |
| Rider ink at boot | baked `RiderASlate_ink` visible 1, legacy 0 | baked `RiderASlate_ink` visible 1, legacy 0 |
| Governor flags at boot | `postShed: false`, `atmosphereShed: false` | `postShed: true` |
| Probe result | `forced-pass` | `forced-fail` |

The composite adds exactly **+1 draw call** over the same frame's scene pass
(`compositeCalls` 1 vs 0). Total boot calls differ between the two runs
because the boot trickle had loaded different amounts of title content when
each boot frame was measured; the composite delta is measured against each
frame's own `sceneCalls`.

- **Natural boot probe (no `?phonepost`):** booted Q1, probe ran 1.5 s,
  decided in 1235 ms wall clock, result `{pass: true, reason: 'holds-budget',
  samples: 83, fps: 55.9, p50_ms: 18, p95_ms: 18.1, max_ms: 18.5}`, kept Q1
  (`visualQuality: 1`, `phonePost: true`, passes `scene-hdr` +
  `composite-phone`, ink visible). Across repeated runs on this headless
  device the natural probe kept Q1 at 52.4–55.9 fps and shed to Q0 once at
  47.8 fps (p95 36.3 ms, `below-floor`), which is the intended auto-shed
  behavior on a borderline machine.
- **Governor shed path (Q1 run):** releasing `atmosphere.force({holdQuality:
  false})` on the loaded machine logged `fps 33 <28 for 4s, atmosphere shed
  first` then `fps 10 <28 for 4s, post shed second`; `visualQuality` went
  1 -> 0, `phonePost` false, passes `["scene-direct"]`, `postShed: true`.
  A vehicle change after the shed kept Q0 (`postShed` preserved); a vehicle
  change while Q1 kept Q1.
- **Rider outline caveat:** the live rider is the new-model GLB (PR #391)
  whose ink hull is baked as `RiderASlate_ink` (material `ink`). It is
  visible at Q1 and stays visible at Q0 because it is part of the authored
  model; `setRiderOutline` only toggles the legacy runtime hulls, which are
  off at Q0. If the owner wants Q0 to hide the new-model baked ink as well,
  that is a separate change to the new-model look path, not part of Wave B.

### Headless caveats

- Not a real iPhone: headless Edge on this Windows device; frame times are
  not iPhone 14 numbers. The natural probe passing here only shows the probe
  and auto-shed wiring work; the owner's real-device frame time is still the
  gate for keeping Q1 on iPhone.
- The probe window is boot/title frames, not a 10-minute soak; the governor's
  atmosphere/post rungs remain the in-session safety net.
- The 30 s load-screen watchdog can trip on slow headless boots; the probe
  retries the load up to 3 times and only accepts `state === 'ready'`.
- The probe cleans up its own `rsw-roge9-edge-<pid>` user-data-dir and kills
  its Edge child in `finally`.

## Tests

- `python -m pytest tests -q` -> 197 passed, 1 skipped.
- `node tests/js/phone_post_probe_test.mjs` -> PASS (90 checks).
- `node tests/js/vfx_screen_pass_test.mjs` -> PASS (99 checks).

## Rerun

```powershell
node docs/evidence/phone_post_boot/headless-edge-probe-wave-b.mjs . docs/evidence/phone_post_boot/wave_b_probe.json docs/evidence/phone_post_boot
```

Runs three loads in one headless Edge instance (Q1 forced-pass, Q0
forced-fail, natural probe), captures the six 390x844 screenshots and writes
`wave_b_probe.json`. Takes ~2–4 minutes on this device; run one probe at a
time and clean up any `rsw-roge9*` Edge processes if a run is interrupted.
