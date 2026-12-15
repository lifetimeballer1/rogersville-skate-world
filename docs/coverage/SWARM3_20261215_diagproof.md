# Diagnostics button + boot marks — landed and proven — 2026-12-15 05:5x

Runner: `%TEMP%\opencode\diagproof_run.py`; evidence
`%TEMP%\opencode\diagproof\` (`results.json`, `01_pause_panel.png`,
`02_diagnostics_text.png`). One Chromium session 390x844 (touch, iPhone UA,
**SwiftShader**), `python http.server` on a free port. Start HEAD `e2b0cca`;
`web/game.js` was the only file under test.

## Verdict: 19 PASS / 0 FAIL / 0 console+page errors

This is the prerequisite the owner's B0-baseline phone protocol has been
blocked on (`SWARM3_20261214_b0phone.md` §prerequisites: "boot marks + the
diagnostics button do not exist at HEAD"). Both now exist and are proven
headless; what is still missing is only the **phone** run itself.

| Arm | Check | Verdict | Evidence |
|---|---|---|---|
| 1 | Title reached | PASS | `mode=title` |
| 1 | Boot shim + `dump()` | PASS | `schema:1` |
| 1 | `T_title` positive | PASS | 1,101 ms |
| 1 | `T_world` recorded | PASS | 11,799 ms |
| 1 | `T_peds` recorded | PASS | 3,708 ms |
| 1 | Mark order shim → glb-instanced | PASS | `shim 0, title 1101, peds-done 3708, glb-instanced 11799` |
| 2 | Button present in the pause panel | PASS | `[data-diag="copy"]` |
| 2 | Paste rendered in the textarea | PASS | 2,815 chars, visible |
| 3 | Paste parses as JSON | PASS | len 2,815 |
| 3 | `schema 1`, `build unknown` | PASS | honest label, no fake stamp |
| 3 | Under 4 KB | PASS | 2,815 B |
| 3 | Viewport reported | PASS | `[390, 844]` |
| 3 | Boot block carries `T_title` | PASS | 1,101 |
| 3 | World validity fields | PASS | `rectsLoaded:true rectsSource:'loaded' rectsN:2439 osmN:2557 bGridN:3665` |
| 3 | fps labelled smoothed | PASS | `fps_ema: 3` (SwiftShader) |
| 3 | No store key names in the paste | PASS | checked 5 keys |
| 4 | No network on tap | PASS | 96 requests before, 96 after, 0 new |
| 4 | No store key added or resized | PASS | `rsw.inventory.v1` (43 B) unchanged |
| Z | Console/page errors | PASS | 0 |

SwiftShader stages are **not** phone stages: 1.1 s / 3.7 s / 11.8 s on software
rendering say nothing about an iPhone. The point of this slice is that the
instrument exists, is honest (`build: unknown`, `fps_ema` labelled smoothed),
and leaks nothing.

## What landed (`web/game.js`, 111 added lines)

1. **Boot shim** — `window.__rswBoot` (alias `__rsw.bootTimes`) with `t0`,
   `wall0`, first-occurrence `marks[]`, and a lazy `dump()` that derives
   `T_title` / `T_peds` / `T_world` on demand. `window.__rswMark(name)` is the
   call-site helper; four marks so far: `rsw:shim`, `rsw:title`,
   `rsw:peds-done`, `rsw:glb-instanced`.
2. **Diagnostics payload (schema 1)** — fixed allowlist: build (unknown),
   device/viewport/screen/cores/memory/touch, `fps_ema` (labelled smoothed),
   governor (step/shadow/lamp/pixelRatio), renderer calls/tris/programs, world
   block (mode, survival, day, census meta, instancing counters, GLB + collision
   flags), boot block, and up to 5 in-memory window errors. No store JSON, no
   identifiers, no `clipboard.readText`, never sent.
3. **Pause-panel section** — `Diagnostics` heading + full-width 46 px
   `Copy diagnostics` button following the Rider-menu pattern, plus a readonly
   textarea that always shows the paste (iOS long-press fallback). Chain on tap:
   `navigator.clipboard.writeText` → `execCommand('copy')` → visible textarea.
   Exposed as `__rsw.diagnostics()`.

Deliberately **not** included: the download-`.txt` fallback (the textarea covers
the private-mode case; add it if the owner reports a device where long-press
copy fails), the `build:` stamp (diagnostics M-slice), and the full 14-mark
allowlist (only the three endpoints the B0 gate consumes are marked). Boot cost
added: four `performance.mark`-guarded pushes, nothing on the frame path.

## Next gate

The owner can now take the B0-baseline phone run per
`SWARM3_20261214_b0phone.md`: open the Pages build, wait 30 s past the title,
tap pause → **Copy diagnostics** → paste one block with the owner header line.
Until that lands, every timing in this repo stays desktop/SwiftShader evidence.
