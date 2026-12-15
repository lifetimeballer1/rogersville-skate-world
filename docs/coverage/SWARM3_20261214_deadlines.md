# SWARM3 2026-12-14 — Watchdog deadline ratification design

Scope: ratify (or explicitly refuse to ratify) the boot-watchdog stage
deadlines spec'd in `SWARM3_20261214_modfail.md` + `SWARM3_20261214_watchdog.md`
(10 s soft / 25 s fatal at stage 0; 20 s soft / 60 s fatal at stage 1) and
amended in `SWARM3_20261214_townfatal.md`, against every measured load timing
prior lanes actually produced. Design only — no browser run, no code edits.
Junction `rogersville-world`; HEAD verified `726782d` at pass start, moved
mid-pass to `52dbde2` (inert census probe, `web/game.js` only) — all anchors
below re-grepped at `52dbde2` and unchanged. Watchdog S1 is **not implemented**
at HEAD: grep finds no `__rswBoot`/`__rswFatal` in `web/` or `index.html`
(the only `armed` in game code is the build-ghost local, `web/game.js:5138`).
Boss adopted townfatal §3.3 (`armed` flag) per brief; that adoption is a
decision recorded here, not landed code.

## Verdict

**Ratify 10/25 s and 20/60 s as provisional constants for Wi-Fi and good-4G+
loads; do not claim them for Slow-3G-class links, where stage 0 false-fatals
by arithmetic. Freeze only after the boss-phone checklist below.** The
numbers were spec'd from payload size, never measured (watchdog.md:207-214,
modfail.md:81-85). The single measured end-to-end run (perfarm0) calibrates
almost nothing about them: localhost SwiftShader title-playable at 2.9 s is
14% of the 20.6 s world-visible stamp, and the remaining 86% (GLB fetch +
decode + instancing) happens *after* stage 2 disarms the watchdog. The
deadlines' real basis is transfer arithmetic: a ~1.78 MB module shell needs
≥0.57 Mbps to evaluate inside 25 s; `town.json` (2.01 MB) needs ≥0.27 Mbps
inside 60 s. At a 1.6 Mbps throttled profile both hold with ~2.8×/3× headroom
on transfer alone. At 400 kbps Slow-3G the shell alone needs ~36 s — the
25 s fatal fires on a healthy-but-slow load, then auto-clears when stage 1/2
lands (watchdog poll, watchdog.md:187-201). That is survivable *only* if the
fatal copy tells the user to wait instead of tapping Retry (a reload restarts
the 36 s transfer). The 41 MB GLB must stay outside the watchdog entirely:
at 1.6 Mbps it needs ~206 s, at 400 kbps ~825 s; any fixed GLB-stage fatal
short enough to be useful false-fatals slow phones, and stretching the town
60 s to cover it would triple the wait on true town failures. GLB gets
loadflow progress + soft degradation (procedural town stays), never a banner.

## Glossary (6)

- **Stage 0 / 1 / 2** — watchdog progress: 0 = module graph not evaluated,
  1 = graph evaluated (set after imports), 2 = procedural town ready,
  title playable (`state.mode='title'`).
- **Armed** — townfatal §3.3 (boss-adopted): stage 1 **and** top-level body
  finished, fetches registered (`__rswBoot.armed=true` beside
  `web/game.js:7009`). Selects which stage-1 deadline branch applies.
- **Soft** — non-blocking "still loading" line (z 9, `pointer-events:none`),
  auto-clears on stage advance; asks the user to wait, offers no action.
- **Fatal** — blocking banner (z 40, above title z 8) + ≥44px Retry,
  first-wins; kind-driven headline (`files|town|error|webgl`).
- **Measured / derived / spec'd** — timing labels used below: **[M]** observed
  in a run, **[D]** arithmetic from sizes/rates in this doc, **[S]** asserted
  by a prior spec with no measurement behind it.
- **False fatal** — fatal banner on a slow-but-healthy load; benign only
  because late stage advance auto-hides it. The Slow-3G stage-0 case.

## Timing-basis audit (what is actually known, file:line)

| # | Timing / size | Value | Label + source |
|---|---|---|---|
| 1 | HTML shell `load` event, localhost | 489 ms from nav start | **[M]** perfarm0.md:94 (Navigation Timing) |
| 2 | `window.__rsw` set (post-renderer proxy for stage 1; real stage-1 flag does not exist yet) | 516 ms | **[M]** perfarm0.md:95; `web/game.js:259,271` |
| 3 | Title playable = stage 2 (`state.mode='title'`, town built, rAF starting) | 2,891 ms | **[M]** perfarm0.md:96, poll ±250 ms upper bound (`:88-90`) |
| 4 | World visible (`blenderMap` set + instancing stats) | 20,609 ms; Δ after stage 2 = 17.7 s | **[M]** perfarm0.md:97 — localhost transfer ≈ 0, so this Δ is meshopt decode + sync instancing on SwiftShader CPU, **not** network and not phone |
| 5 | Click→`mode=='play'` 16,687 ms | — | **[M]-contaminated, excluded**: queued behind screenshot stalls (perfarm0.md:99-102). Not usable as calibration |
| 6 | Module shell payload | `three.module.js` 1,358,975 B + `game.js` ≈310 KB + 9 siblings ≈101 KB ≈ **1.78 MB** | **[M]** sizes via `Get-Item` this pass; cf. loadflow.md:17-21 (1.36 MB + 306 KB + ~120 KB at older HEAD), offline.md:181-182 "~1.9 MB" |
| 7 | `town.json` | 2,010,306 B | **[M]** `Get-Item` this pass; watchdog.md:51 |
| 8 | Blender GLB | 41,255,320 B (41.26 MB) | **[M]** perfarm0.md:13-14; fetched only after stage 2 (`web/game.js:7077`, after `:7064`) |
| 9 | `ground.bin` 12.13 MB, `blender_buildings.json` 193 KB | parallel, non-fatal; rects bounded by existing 4 s race | **[M]** loadflow.md:19-20; `web/game.js:7014-7037` (`:7037` = 4000 ms race) |
| 10 | Deadlines 10/25 s (stage 0), 20/60 s (stage 1) | — | **[S]** watchdog.md:207-214, modfail.md:72-85. Rationale there is size-based ("25 s … already generous on any real connection"), explicitly "starting values to ratify", never measured |
| 11 | Unarmed branch 25 s (stage 1, `!armed` → `error` fatal) | — | **[S]** townfatal.md:151-152 (§3.3, boss-adopted). Reuses stage-0 budget; no measurement |
| 12 | Poll cadence 250 ms; deadlines fire late never early (background throttling) | — | **[S]** watchdog.md:109-112,282-283; townfatal.md:205-206 |
| 13 | Any phone timing (stage 1, stage 2, parse/`buildWorld` CPU, Safari event delivery) | — | **[U]** no `performance.mark` in game code (perfarm0.md:88); perfarm0 is desktop Chromium 151 SwiftShader, 390×844 (`:15-17`), and warns it is "NOT phone fps" (`:3-6`) |

Audit findings that constrain ratification:

- **Stage 1 has never been observed.** perfarm0's 516 ms is `__rsw` after
  renderer construction, on localhost. The watchdog's stage-1 line (after
  imports, watchdog.md:233-235) fires earlier than `__rsw` by the whole
  DOM/scene/wiring body — unmeasured on any device.
- **Stage 1→2 interval is the only watchdog-relevant measured interval**,
  and only as ≤2.9 s localhost (516 ms→2,891 ms includes body + town fetch +
  `buildWorld`/`initSurvival`/`initBase` sync chain, `web/game.js:7038-7064`).
  Phone CPU cost of that chain is **[U]**; the 60 s fatal absorbs it if
  transfer fits, which is the strongest argument for keeping 60 s rather
  than tightening.
- **The 20.6 s world stamp must not be used to justify or attack any
  watchdog number.** It is post-disarm, localhost, SwiftShader. Quoting
  "world loads in 20.6 s < 60 s town deadline" would be a category error
  (loadflow.md:48-49: the GLB leg starts after title is set).
- Line drift since the source specs: townfatal's `:7043` stage-2 anchor is
  now `web/game.js:7064`, its `:7011` town fetch is `:7031`, its `:7061`
  catch is `:7082-7084`; §3.3's "beside :6989" is now beside `:7009`
  ("Building the town…"). Specs' logic unaffected; implementer must use
  grep anchors, not copied numbers.

## Deadline table (ratified values + rationale)

One clock per stage, measured from stage entry (`stage1At` owned by the
watchdog poll, watchdog.md:191,216-218); `armed` selects the stage-1 branch
only and does not reset the clock (see §Armed interaction).

| Branch | Stuck at | Soft | Fatal | Kind / headline | Rationale |
|---|---|---|---|---|---|
| Stage 0 | graph not evaluated | 10 s | 25 s | `files` "Game files didn't load." | Shell 1.78 MB **[M]**: 10 s soft ≈ 1.43 Mbps breach point, 25 s fatal ≈ 0.57 Mbps **[D]**. At 1.6 Mbps throttled-4G, transfer ≈8.9 s **[D]** + parse/eval on phone CPU **[U]** — soft may legitimately fire, fatal needs parse to eat >16 s to false-fire. At 400 kbps, transfer ≈35.8 s **[D]** → **false fatal guaranteed**; accepted only with auto-clear + "wait" copy (§Copy). Lowering fatal below ~15 s would false-fire good-4G with slow parse; raising it delays every true graph 404 (the common case) by the same amount |
| Stage 1, armed | town fetch/build/init (`web/game.js:7031-7084`) | 20 s from stage-1 entry | 60 s from stage-1 entry | `town` "The town didn't finish loading." | `town.json` 2.01 MB **[D]**: 20 s ≈ 0.80 Mbps, 60 s ≈ 0.27 Mbps. At 1.6 Mbps transfer ≈10.1 s, leaving ~50 s for JSON parse + sync `buildWorld` chain on a slow phone CPU **[U]** — the headroom is for CPU, not network. At 400 kbps transfer ≈40.2 s: soft fires correctly, fatal breach needs parse/build >~20 s on top — possible on low-end CPU, so Slow-3G town false-fatal is *possible*, not guaranteed. 60 s (not 25 s) because this stage legitimately contains the only heavy sync CPU work before playability |
| Stage 1, unarmed | body threw/stall­ed after imports, before fetches registered | (none — no soft) | 25 s from stage-1 entry | `error` "Game didn't start." | §3.3 adopted: a stalled body does no network work, so no transfer budget is owed; 25 s reuses the stage-0 budget as "something is wrong" bound. Immediate via bubble rule if Safari delivers the event (townfatal A3); deadline is the backstop for silent throws. No soft line: soft copy would claim "town still loading" for a town fetch that was never registered — a lie |
| WebGL ctor throw | `web/game.js:259` | — | immediate | `webgl` "WebGL unavailable on this device." | No deadline involved; kind-driven copy (townfatal.md:65). Deadline must never be the only messenger here |
| Town catch throw | `web/game.js:7082-7084` | — | immediate | `town` | HTTP/parse/build failure reports at once, not at 60 s; 60 s exists only for hangs with no throw |
| **GLB / world** | after stage 2 (`web/game.js:7077`) | n/a | **none — explicitly out of watchdog** | — | 41.26 MB **[D]**: 400 kbps ≈825 s, 1.6 Mbps ≈206 s, 5 Mbps ≈66 s, 10 Mbps ≈33 s, 25 Mbps ≈13 s (transfer only; decode+instancing added 17.7 s localhost-SwiftShader **[M] perfarm0:97**, phone CPU **[U]**). No fixed clock separates "slow" from "stuck" across a 30× rate range. Procedural town is playable meanwhile by design (townfatal B5); GLB progress belongs to loadflow's status line, GLB failure to a toast — never a fatal banner over a playable game |

Cellular worst-case summary **[D]** (bytes×8÷rate, cold cache, no compression
credit — Pages serves these uncompressed-ish; treat as ±20%):

| Payload | 400 kbps Slow-3G | 1.6 Mbps Slow-4G | 5 Mbps 4G | 10 Mbps | 25 Mbps |
|---|---:|---:|---:|---:|---:|
| Shell 1.78 MB (stage 0) | 35.8 s → **false-fatal at 25 s** | 8.9 s ✓ | 2.9 s ✓ | 1.4 s ✓ | 0.6 s ✓ |
| `town.json` 2.01 MB (stage 1) | 40.2 s → soft ✓, fatal at risk w/ slow CPU | 10.1 s ✓ | 3.2 s ✓ | 1.6 s ✓ | 0.6 s ✓ |
| `ground.bin` 12.13 MB (parallel, no deadline) | 242.6 s | 60.7 s | 19.4 s | 9.7 s | 3.9 s |
| GLB 41.26 MB (post-stage-2, no deadline) | 825 s | 206 s | 66 s | 33 s | 13.2 s |

`ground.bin` is the cautionary row: it is *not* watchdog-gated (townfatal B2,
soft by design), and at Slow-3G it lands ~4 minutes late — yet the game is
playable on DEM meanwhile. The GLB row is the same shape with a bigger
number. Any future proposal to add a stage-3 "world fatal" must answer this
table first.

## Soft-vs-fatal copy differences (pinned)

Adopt townfatal §1 exact headlines as the surviving contract; watchdog.md's
shorter inline strings (`:162-163,194,198` — "Town didn't load." etc.) are
superseded where they differ. One amendment proposed here, marked †:

| | Soft (stage 0) | Soft (stage 1 armed) | Fatal `files` | Fatal `town` | Fatal `error` (unarmed) | Fatal `webgl` |
|---|---|---|---|---|---|---|
| Exact text | "Still loading game files…" | "Game files loaded — town still loading…" | "Game files didn't load." | "The town didn't finish loading." | "Game didn't start." | "WebGL unavailable on this device." |
| Claim | work in progress | work in progress, stage named | failure, stage named | failure, chain-neutral (catch also covers build/init throws, townfatal.md:43) | failure, no stage claim beyond boot | device/browser limit |
| Action offered | none (`pointer-events:none`) | none | Retry ≥44px, reload-only | Retry ≥44px, reload-only | Retry ≥44px, reload-only | Retry ≥44px, reload-only |
| User instruction | wait | wait | † "On a slow connection, wait — this clears itself when loading finishes." + Retry | † same slow-connection sentence | stale-cache hint on repeat | "Try another browser, or close other graphics-heavy tabs/apps…" — **no** stale-cache hint (townfatal.md:65) |
| Diagnostic suffix | none | none | culprit filename hedged "(may be unrelated)" + err msg in parentheses, `textContent` only | err msg suffix | err msg suffix | err msg suffix |
| Auto-clears | yes, on stage advance | yes, on stage 2 | yes, if stage 2 lands after (poll, watchdog.md:188-189) | yes, same | yes, same | no-op once shown unless stage 2 lands over dead canvas (§3.4 optional) |
| z-index / blocking | z 9, non-blocking | z 9, non-blocking | z 40, blocking overlay | z 40 | z 40 | z 40 |

Differences that are load-bearing, not style: soft never claims failure and
never offers Retry (a reload mid-transfer is pure loss); fatal never claims
progress and never auto-retries (no reload loop, ever — townfatal.md:58);
`webgl` is the only kind whose hint must not mention stale cache; culprit is
diagnostic suffix only, never headline (Safari often supplies none,
townfatal.md:193-195). † The slow-connection sentence is what makes the
accepted Slow-3G false fatal honest: without it, the banner instructs the
one action (immediate Retry) that guarantees a second 36 s transfer.

## Armed-flag interaction (townfatal §3.3, boss-adopted)

- **Placement**: one guarded line beside "Building the town…"
  (`web/game.js:7009` at `52dbde2`): `if (window.__rswBoot) window.__rswBoot.armed = true;`
  Fetches are registered immediately below (`:7014-7031`), so `armed` ⟹ town
  fetch in flight. Guard keeps pre-watchdog cached shells bootable.
- **Branch selection, one clock**: poll keeps a single `stage1At`. At
  stage 1: `!armed && elapsed > 25 s` → `error` fatal; `armed && elapsed >
  20 s` → town soft; `armed && elapsed > 60 s` → `town` fatal. `armed` does
  **not** reset `stage1At`: body execution between imports and `:7009` is
  synchronous wiring (sub-second on any CPU that evaluated the graph), so a
  reset would buy nothing and would let a stall extend total boot to
  25 s + 60 s. Consequence, accepted: a body that stalls 24 s then arms
  leaves town 36 s of its 60 s budget.
- **Disarm unchanged**: stage 2 (`:7064`, beside `state.mode='title'`) hides
  soft + fatal and clears the interval regardless of `armed`; post-stage-2
  errors belong to game HUD lanes (townfatal §2.C). `armed` is never read
  after disarm.
- **Failure the adoption closes**: silent top-level body throw (no Safari
  `window` event) previously waited out the mislabelled 60 s town banner;
  now it fatals at 25 s as `error` "Game didn't start." (townfatal.md:141-155).
  Proof expectation flips from townfatal §6 #12 "without §3.3" to "with §3.3".
- **Name collision**: none. `window.__rswBoot.armed` is a watchdog property;
  `web/game.js:5138` `armed` is a build-ghost local. Grep-verified distinct.
- **Status at HEAD**: adopted-by-decision, **not in code** (`52dbde2` grep:
  zero `__rswBoot` hits). Ratification below therefore gates S1-as-amended
  (watchdog + A1/A2 + §3.3 in one slice, townfatal.md:231-235), not a
  hypothetical watchdog-only build.

## Ratification checklist (boss phone test — freeze gate)

Run **before** S1 merges; adjust constants once from these numbers, then
freeze. Desktop Chrome throttling is supporting evidence only; the phone is
the arbiter (repo rule: user tests on phone Safari, portrait ~390×844).

Profiles (cold cache each run — disable cache / fresh tab; record which):

- **P0** phone Wi-Fi, unthrottled (control: expect no soft, no fatal)
- **P1** phone on good cellular (5G/strong 4G, no throttle available on iOS —
  record carrier/signal honestly as [U]-rate)
- **P2** throttled Slow-4G: 1.6 Mbps ↓, 750 kbps ↑, 150 ms RTT (DevTools
  "Slow 4G" preset, desktop or CDP-emulated 390×844)
- **P3** throttled Slow-3G: 400 kbps ↓, 400 ms RTT ×2 stalls (DevTools legacy
  preset ≈50 KB/s) — expected false-fatal at stage 0; this run *records
  acceptance or rejection*, it does not pass/fail the build

Per profile, cold load ×3, record from reload tap (stopwatch + screen
recording; `__rswBoot.stage/stage1At` timestamps if remote-debug available):

- [ ] t(stage 1) and t(stage 2) per run; report median + max per profile
- [ ] Did soft fire? At what elapsed? (P2 shell ≈8.9 s transfer **[D]** —
  soft at 10 s firing occasionally is acceptable; firing on P0/P1 is a reject)
- [ ] Did fatal fire on any healthy load? (P0/P1/P2: **reject** — raise that
  stage's fatal to ≥2× worst healthy observed, re-run once, freeze. P3
  stage-0: expected; record boss accept/reject of false-fatal-with-autoclear)
- [ ] t(stage 2) on P1/P2 vs deadlines: healthy stage-1→2 must be ≤20 s
  median or town soft copy is noise on normal loads
- [ ] Warm-cache repeat load: no soft/fatal, sequence visibly compresses
- [ ] Lock phone / background tab mid-load once: deadlines fire late, never
  early; on return, load completes and any soft/fatal auto-clears
- [ ] Safari private mode once: `sessionStorage` tally degrades silently,
  Retry still reloads exactly once per tap
- [ ] Decision pre-registered **before** running: thresholds above are the
  freeze rule; no post-hoc constant shopping. If P3 rejection wins, the
  fallback constants are stage-0 fatal 45 s (covers 35.8 s transfer + parse)
  with soft raised to 20 s — accept the slower true-404 detection in writing

## Top risks

1. **False fatal on Slow-3G stage 0 is certain, not possible** (35.8 s
   transfer > 25 s **[D]**). Mitigated only by auto-clear + "wait" copy †;
   a user who taps Retry restarts a 36 s download and may loop manually.
   If the boss rejects this at P3, constants change (checklist fallback) —
   do not ship claiming Slow-3G support under 25 s.
2. **Phone parse/CPU times are [U] and could dominate transfer.** Stage-0
   fatal at 25 s leaves ~16 s for parse/eval at 1.6 Mbps; a low-end phone
   parsing 1.36 MB three.js + 310 KB game.js under thermal throttling could
   eat that. Only P1/P2 healthy runs retire this; localhost 516 ms says
   nothing.
3. **Stage-1→2 CPU chain (`buildWorld` et al., `:7041-7064`) is sync and
   uninterruptible** — the watchdog poll cannot fire during it, so a 25 s
   main-thread block delays soft/fatal alike. Deadlines are lower bounds on
   *detection* time, not guarantees.
4. **GLB scope creep**: any future "stage 3 world deadline" re-opens the
   table above. At 1.6 Mbps the GLB transfer alone is 206 s **[D]**; a
   fatal under ~4 minutes false-fires throttled-4G users who are playing
   the procedural town fine. Keep GLB soft-only (loadflow), revisit only
   with chunked/streamed GLB.
5. **Adopted-but-unlanded gap**: §3.3 adoption exists only as a decision +
   these specs. If S1 lands watchdog-only (no `armed`), the silent-body-throw
   case regresses to the 60 s mislabelled town banner — visible, never
   silent, but proof row #12's expectation must be flipped back in the
   same commit that drops the flag.
6. **Numbers quoted without labels**: the failure mode of prior lanes is
   **[S]** constants hardening into "[M]" by repetition. Every future cite
   of 10/25/20/60 must carry its profile (P0–P3) and label until the
   checklist above produces real phone medians.

## Proof bar (throttled 404-injection matrix — none run here)

Route interception / response rewriting; final pass on iPhone Safari,
desktop headless supporting only. Every row runs at **P2** (1.6 Mbps) minimum
unless stated; P3 variants only where noted. Global pass: **no silent dead
title**, healthy control at the same profile shows no banner and no soft
line before its deadline, and timing assertions carry ±1 s poll tolerance
(250 ms poll + main-thread blockage). Rows merge watchdog.md §Proof (12),
townfatal.md §6 (15), and modfail.md §Proof (12), deduped, plus deadline-
specific rows marked ◆.

| # | Injection | Pass iff |
|---|---|---|
| 1 | `web/game.js` → 404 (P2) | Stage-0 fatal `files` at 25 s ±1 s, z 40 above title, Retry ≥44px; culprit shown iff captured (may be absent), hedged |
| 2 | `web/three.module.js` → 404 (P2) | As #1 |
| 3 | `GLTFLoader.js` → 404, one sibling (`web/objectives.js`) → 404 (P2) | As #1 (transitive/sibling edges) |
| 4 | Any dep syntax-broken / served as HTML (P2) | As #1 — routed by stage/deadline even if Safari fires no window event |
| 5 ◆ | All modules delayed 12 s, then released (P2) | Soft stage-0 line at 10 s; auto-clears at stage 1/2; **no fatal**; town budget measured from stage-1 entry (no 60 s false fatal) |
| 6 ◆ | All modules delayed 30 s (P3-shaped stall, P2 profile) | Fatal `files` at 25 s; on release, stage 1/2 auto-hide the banner, game playable without tapping Retry (false-fatal benign path) |
| 7 | `web/credits.js` → 404 (P2) | **No fatal, no soft.** Game boots, plays; Credits button alone dead |
| 8 | WebGL context creation blocked | Immediate `webgl` fatal (≤~1 s, renderer guard A1 `web/game.js:259`), headline "WebGL unavailable…", browser/tabs hint, no stale-cache hint |
| 9 | `town.json` → 404; malformed JSON; valid JSON wrong shape (P2) | Immediate `town` fatal via catch (`:7082`), not the 60 s deadline; msg suffix visible |
| 10 ◆ | `town.json` delayed 30 s (stage-1 relative) | Town soft at stage1+20 s, auto-clears, no fatal |
| 11 ◆ | `town.json` delayed 65 s (stage-1 relative) | `town` fatal at stage1+60 s; town lands after → banner auto-hides, playable without Retry |
| 12 ◆ | Injected top-level body throw after stage 1, before `:7009` (test-build patch) | **Adopted §3.3 expectation:** `error` fatal "Game didn't start." at stage1+25 s (or immediate via bubble rule), explicitly **not** town copy, never silent. If `armed` was dropped in S1, expectation flips to 60 s `town` — record which build ran |
| 13 | `localStorage` throws at boot (getter sabotage) | S1-as-amended: immediate `town` fatal via A2 mislabel (accepted); post-failures-S3: no banner, session-only storage. Record phase asserted |
| 14 | `ground.bin` 404 fast **and** delayed past town build; `ground.json` 404 (P2) | **No banner either ordering**; DEM/bin sampler playable; spawn contact correct (no float/sink). Guards false-fatal over soft legs |
| 15 | `blender_buildings.json` 404 / delayed >4 s (P2) | No banner; boots OSM-only (existing 4 s race `:7037`), playable |
| 16 ◆ | GLB (`rogersville_blender.glb`) delayed 90 s past stage 2 (P2) | **No fatal, ever** (watchdog disarmed at stage 2, `:7064`); procedural town playable throughout; GLB lands → swap, or 404s → toast-class notice only. This row is the GLB-out-of-scope proof |
| 17 | Retry with fault cleared / persisting (`files` + `webgl` separately) | Cleared: exactly 1 reload → normal title, banner gone. Persisting: banner returns; `files`/`town`/`error` gain stale-cache hint on repeat, `webgl` does not; navigations per window = taps, no auto-loop |
| 18 ◆ | Healthy cold control per profile P0/P1/P2/P3 (checklist above) | P0/P1/P2: no fatal; soft only if measured stage time genuinely exceeds soft bound. P3: stage-0 false fatal at 25 s with auto-clear is the *recorded* expectation — boss accept/reject logged before freeze |

## Limits of this audit

Static, targeted reads only (watchdog/modfail/townfatal/loadflow/perfarm0/
offline specs + `index.html`/`web/game.js` boot anchors + on-disk sizes);
no browser, network, or device run. Transfer times are arithmetic **[D]**
(bytes×8÷rate, cold cache, ±20% for headers/RTT/compression), not observed
loads; parse/build CPU on any phone is **[U]**. HEAD moved `726782d`→
`52dbde2` mid-pass (concurrent boss probe commit); anchors re-verified at
`52dbde2`, but a hot tree may drift again before S1 — grep, don't copy.
Deadlines 10/25/20/60 and unarmed-25 remain **[S]** until the checklist's
P0–P3 phone medians exist; this doc's contribution is the basis table, the
slow-link arithmetic, the GLB exclusion proof, and a pre-registered freeze
rule — not a measurement.
