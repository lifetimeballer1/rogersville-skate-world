# SWARM3 batch2a proof — 2026-12-14 (single headless session)

Scope: HEAD `726782d` "boss batch2a: defense floor 0.25, pro-rata repair,
validate-first build entry + night-close A-strict (clock runs in build),
strict instancing parser+probe, pooled campfire light + governor lamp rung"
(`git show --stat HEAD`: `web/game.js` only, 81+/30−).

Runner: `%TEMP%\opencode\batch2proof_run.py`; evidence:
`%TEMP%\opencode\batch2proof\` (`results.json`, `runner.log`, 9 shots).
One Chromium session 390×844 (touch, iPhone Safari UA, SwiftShader),
one `python http.server` on 127.0.0.1:**8821** (free-checked before bind,
shutdown in `finally`, **port verified free after** — re-checked by socket
bind at closeout). **No init-script seeding anywhere** (runner grep:
no `add_init_script`; storage is fresh-context defaults + post-load
`evaluate` grants/probes only). **No code edits** — the only repo file
written by this lane is this doc. All fps/luma below are SwiftShader
software-render numbers, not phone numbers.

## Hash proof (start = end)

- HEAD start = end: `726782d9a734a597b7b73607b2a7d6f44e28b7a4`
- `web/game.js` SHA-256 start = end:
  `723633bde78d2a9a25bb6bfab236e6369ca9b15308213803c3dab314426df8fc`
  (recomputed after the run: identical).
- Dirty tree at runner start: 20 pre-existing untracked
  `docs/coverage/SWARM3_*` files from other lanes (recorded verbatim in
  `results.json:dirty_start`); untouched by this lane.

## Verdicts

| # | Check | Verdict |
|---|-------|---------|
| 1 | Instancing probe (4 arms, full reloads) | **PASS** |
| 2 | Defense floor 0.25 (raid vs ≥5 fences + stash) | **PASS** |
| 3 | Pro-rata repair (wallet delta vs `base_pieces.json`) | **PASS** |
| 4 | Night-build close + entry refusal; paused refusal | **PASS** functionally, **1 selector FAIL** (`#pause-build-hint` id does not exist — see below) |
| 5 | Campfire light visual glow pool | **FAIL** in this harness (occluded framing + governor lamp latch at SwiftShader fps; closure not probeable — device unverified) |
| 6 | Smoke timed/free/survival starts, 0 errors | **PASS** |

Raw script counts: 39 PASS / 1 FAIL / 0 UNVERIFIED recorded checks
(the 1 FAIL is the literal `#pause-build-hint` id check in #4; #5's
"shot taken" rows PASS as capture checks, its visual criterion FAILS —
distinguished explicitly below, not folded into the raw count).

## 1. Instancing probe — PASS

Full `page.goto` per arm (URL change ⇒ full reload), polling
`window.__rsw.instancing` (key `appliedOpts` present):

| Arm | source | fallback | parseError | enabled | appliedOpts | instanced / before→after |
|-----|--------|----------|------------|---------|-------------|--------------------------|
| default | `default` | false | null | true | `{cellSize:150, denseCellSize:100, denseMinCount:300}` | 19442 / 21874→4044 |
| `?inst=abc` | `default` | **true** | **`"abc"`** | true | = default object above | 19442 / 21874→4044 |
| `?inst=450:100` | **`url`** | false | null | true | `{cellSize:450, denseCellSize:100}` | 20139 / 21874→3200 |
| `?inst=off` | **`explicit-off`** | false | null | **false** | null | — |

Matches the spec exactly, including the oddity that a parse fallback
keeps `source:'default'` while setting `fallback:true`.

## 2. Defense floor — PASS

Setup (survival, placeholder site `us72-strip-placeholder`
polygon 2174..2186 × −2658..−2642; player teleported to (2180,−2656)
facing north): wallet granted to 70 wood / 16 cloth / 12 metal, then
**all 7 pieces placed by real touchscreen taps on the first attempt**
(ghost `valid:true` recorded before every tap; no drag/mouse/probe
fallback needed):

- campfire (2181,−2642.5) −5 wood; fence ×5 (2181,−2644 … −2646,
  cells [3,6.5]…[3,5.5]) −4 wood each; stash (2181,−2647) −6 wood.
- Pieces: campfire idx0 hp60, fences idx1–5 hp80, stash idx6 hp80. No gate.

Raid: `setSurvivalDay(4)` + `forceRaidNight=true`
(`isRaidNight()=true`), `runRaidNow()`:

- S(day 4) = min(7, 3+⌊(4−4)/2⌋) = **3**; `raidScaled(25)` = round(25·3/3) = **25**
- intactPerim = 5 ⇒ factor = max(0.25, 1−0.25·5) = **0.25**
- expected stash drop = round(25 · 0.25) = round(6.25) = **6**
- **actual: stash 80 → 74, drop = 6 > 0, exactly expected** (pre-fix factor 0 ⇒ drop 0)
- Report corroborates: fence idx1 −30 (80→50, breach share, no spill),
  stash −6 (74/80), campfire −3 (57/60, = round(10·0.25)); stolen 2 wood
  (wallet 39→37 wood). No gate ⇒ closed-gate branch not taken.

Shot: `02_setup_placed.png` (palette + pieces at site).

## 3. Pro-rata repair — PASS

`data/game/base_pieces.json` fence record: cost `{wood:4}`, hp 80.
Expected per resource = `min(ceil(C·missing), ceil(C/2))` (code also
applies `max(1, …)`; identical in both rows below), computed in Python
from the data file. Targets selected in build mode via
`base.selectAt(footprint centre)`; fenceA repaired via the palette
Repair button, fenceB via `repairSelectedPiece()` probe (see deviation).

| Target | hp/maxHp (before) | missing | Expected wood | Wallet before→after | Spent | hp after | Result |
|--------|-------------------|---------|---------------|---------------------|-------|----------|--------|
| fence idx1 (raid −30) | 50/80 | 0.375 | min(ceil(1.5)=2, ceil(2)=2) = **2** | 37/16/12 → 35/16/12 | wood 2, cloth 0, metal 0 | **80** | PASS |
| fence idx2 (probe −16 via `applyDamage`) | 64/80 | 0.200 | min(ceil(0.8)=1, 2) = **1** | 35/16/12 → 34/16/12 | wood 1, cloth 0, metal 0 | **80** | PASS |

The idx2 row is the discriminating one: old flat half-cost would charge
2 wood; pro-rata charges **1** — observed 1. `__rsw.repairCostOf(type,hp,maxHp)`
probe agreed in both rows (2 and 1).

Deviation/limit noted: the palette Repair **label** was stale at capture
after probe-`selectAt` (fenceA read `Repair 3 wood · hp 74/80` — the
previous stash selection; fenceB read `Undamaged…` so the button-text
lookup failed and the probe path was used). `selectAt` bypasses the
shell's `refreshPalette()`, so this is a probe-selection artefact;
wallet deduction and hp restore (the asserted quantities) are exact.
Whether tap-selection in real play refreshes the label was not re-proven
here (prior lanes' tap-selection drove gate toggles correctly).

## 4. Night-build + paused refusal — PASS w/ 1 selector FAIL

### Night-build (survival, site, day 4, len 210 s)

- Entry at p≈0.79: cycle set to 0.785·len, progress polled to **0.787**,
  `toggleBuild()` ⇒ buildMode **true**, palette `display:''` (visible).
  Try 1 of 1.
- Advance in build: cycle → 0.82·len while buildMode ⇒ **auto-exit**
  (buildMode false), palette `style.display='none'`, computed `none`.
  (Clock runs in build — the batch2a change under test.)
- Entry at p≥0.8: progress refreshed to **0.825**, `toggleBuild()` ⇒
  buildMode **false**, toast captured verbatim:
  `"Night is here — building closed until dawn"` (shot
  `03_nightbuild_refused.png` shows the toast over the dusk site).

### Paused refusal (timed run)

Timed run entered, paused with **P** (`#pause.open`, mode `paused`):

- Pre-trigger hint: `''` (pause entry already cleared it).
- **B key** ⇒ still `paused`, pause open, buildMode false, hint text
  **`"Building is free-skate only"`** (non-empty). PASS.
- **Pause "Build base" button** (DOM click; the button is
  `display:none` in timed runs per `refreshBuildBtn` — recorded) ⇒
  still paused, hint unchanged non-empty. PASS.
- Resume (Resume button) ⇒ mode `play`; pause again ⇒ mode `paused`,
  hint **`''`** — cleared via `pauseGame() → clearTransientOverlays()`
  on (re-)entry. PASS.

**FAIL (selector only):** `#pause-build-hint` does **not exist** in the
DOM (`byIdExists:false` in every sample). `game.js` creates the hint as
`document.createElement('div')` with only `aria-live="polite"` set — no
`id`. Adapted selector used throughout: `#pause .panel div[aria-live="polite"]`
(exactly 1 element; its text is the asserted quantity above). Functionally
the hint works; the literal id contract in the batch spec is unmet — a
one-line code fix (`pauseBuildHint.id='pause-build-hint'`) would close it,
not made here (no-code-edits lane).

Screenshot limit: `04_paused_build_hint.png` shows the pause panel but
the hint div sits below the fold (appended after Credits at panel end) —
DOM text, not the shot, is the evidence.

## 5. Campfire light — FAIL (harness visual; device unverified)

What ran correctly: campfire from #2 persisted (hp 57/60 after raid);
pre-place control shot at the site spot (player 2180,−2655.97) at
progress **0.505** taken before any placement (`01_camplight_control_p50.png`,
full-frame luma 103.9 / centre-200 99.1 — golden afternoon).
Night attempts: cycle → 0.85·len (day 4, len 210), player teleported
4 m south of the campfire footprint (2181,−2643), three shots with a
vehicle-key governor reset (`1`) before each.

What the shots show: **no warm glow pool**. All three night frames are
dominated by a near-black slab filling the frame (centre-200 luma
4.2 / 3.5 / 3.5; full 18.4 / 15.8 / 14.0; progress drifted
0.887→0.930→0.969 across tries as the real-time cycle ran during slow
captures). Warm-pixel share ≤0.33% (HUD/static only; identical lower-centre
counts across tries 2–3). Two compounding harness causes, both evidenced:

1. **Occlusion**: placements stacked in a column at x=2181 (campfire →
   5 fences → stash southward). The "4 m south of campfire" viewpoint
   lands inside the stash footprint; the player was pushed to
   (2181,−2647.94) and the camera faces the stash/fence backs with the
   campfire behind them. Control and night framings are therefore also
   not pixel-identical (adaptation: same site spot/player heading, but
   night viewpoint re-anchored to the actual campfire footprint).
2. **Governor lamp latch**: console `[rsw] auto-quality` log (captured,
   not an error) shows SwiftShader fps 2–5 (<28) tripping the new rung:
   `22:02:08 … campfire light off`, then for each reset attempt
   (`22:04:34` / `22:05:02` / `22:05:31` resets via key `1`) lamp-off
   recurs ~5 s later (`22:04:39` / `22:05:07` / `22:05:37`). With
   `govLampOff` latched, `campLight.intensity` is forced 0 in the update
   branch regardless of ramp. The ~4 s post-reset window plus multi-second
   SwiftShader screenshot capture is not reliably hittable — and was
   occluded anyway (#1).

**Limit stated as instructed:** `campLight` is a closure variable, not
probe-exposed; intensity/position cannot be read directly, so this check
rests on visual + 0-error evidence only. Verdict: **FAIL to evidence a
glow pool under this harness**; the ramp/lamp logic itself is
device-unverified (on a ≥28 fps device the governor rung would not latch
and the pool should appear — needs a device or ≥28 fps run with an
unoccluded viewpoint, e.g. campfire placed clear of other pieces).
Not claimed as a code defect in the light itself.

## 6. Smoke — PASS

- Timed start (`#play-btn` ⇒ play, timed, not survival) PASS,
  shot `00_smoke_timed.png`.
- Free start (`#free-btn` ⇒ play, untimed) PASS, shot `00_smoke_free.png`.
- Survival start (`#survive-btn` ⇒ play, survival) PASS.
- **Console/page/request/HTTP≥400 errors: 0 across the whole session**
  (instancing arms, all phases, closeout). Server log suppressed;
  no `ConnectionResetError` noise recorded this run.

## Deviations adapted (complete list)

1. **Drag-release placement omitted** — prior lanes (SWARM2 qasuite D/G)
   proved drag >10 px never commits (`game.js` tap gate ≤10 px/≤350 ms);
   taps landed 7/7 first-try, so mouse/probe fallbacks were never needed.
2. **Cycle resets during placement** (`ensure_build` sets cycle=2 s):
   necessary because the batch2a clock now runs in build mode and the
   placement sequence takes tens of wall-seconds; recorded here rather
   than hidden. The deliberate night-build test (#4) does the opposite.
3. **Repair selection via `selectAt` probe**; fenceB repair via
   `repairSelectedPiece()` probe after the palette label read stale
   (see #3 note). Wallet/hp assertions unaffected.
4. **Camplight framing** not pixel-identical control-vs-night (see #5.1);
   night progress drifted 0.887→0.969 over the three tries.
5. **Paused hint selector** adapted to `div[aria-live="polite"]` — the
   `#pause-build-hint` id does not exist in code (the 1 FAIL).
6. **Pause Build button** is `display:none` in timed pause; triggered by
   DOM click in addition to the real **B** key (both asserted separately).

## Evidence manifest

- `%TEMP%\opencode\batch2proof\results.json` — 40 recorded checks
  (39 PASS / 1 FAIL), hashes, auto-quality log, cleanup/port facts.
- `%TEMP%\opencode\batch2proof\runner.log` — full stdout.
- Shots: `00_smoke_{timed,free}.png`, `01_camplight_control_p50.png`,
  `02_setup_placed.png`, `02_camplight_night_p85_try{1,2,3}.png`,
  `03_nightbuild_refused.png`, `04_paused_build_hint.png`.
- Runner: `%TEMP%\opencode\batch2proof_run.py` (one session; browser +
  server closed in `finally`; port 8821 verified free after).
- This doc is the lane's only repo write (via the rogersville-world junction).
