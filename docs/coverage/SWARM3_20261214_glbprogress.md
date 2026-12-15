# SWARM3 2026-12-14 — GLB long-load progress honesty design

Scope: the post-title 41.26 MB detailed-map (GLB) load only — its progress
source, where that progress is shown, what the copy may honestly claim, and
the swap moment. Design only, diff snippets **NOT applied**; no browser run,
no code edits. Junction `rogersville-world`, HEAD verified `52dbde2`
(`git rev-parse --short`, pass start). Inputs: `SWARM3_20261214_loadflow.md`
(S-slice in-panel status, title≠world-ready, mid-run swap),
`SWARM3_20261214_deadlines.md` (GLB excluded from watchdog: 206 s @1.6 Mbps,
825 s @400 kbps, no fixed clock) and `SWARM3_20261214_watchdog.md` (fatal/
soft banner ownership). All anchors below re-grepped at `52dbde2`.

## Verdict

**The bytes already report progress; the game throws it away.** `GLTFLoader`
forwards `FileLoader` reader events (`loaded`/`total`) to the callback at
`web/game.js:2404-2406`, which writes `"Blender map N%"` into `#hud-speed` —
the same element `updateHud()` rewrites with speed/fps every frame
(`web/game.js:5534-5537`, called `:6997`), in title too. Net visible progress
during the longest load in the game: effectively none, and the load starts
only after `state.mode='title'` (`:7064`, `:7077`), so the title, the
playable procedural town, and the eventual one-frame Blender swap
(`:2401-2403`) all arrive with no honest narration.

Fix in two small slices, no fetch rewrite needed for the first: **(S1)**
route the existing `ev.loaded/ev.total` (with an explicit unknown-total mode)
to a dedicated writer that owns two sinks loadflow already calls for — a
status line *inside* the title panel and a persistent in-play chip — never
`#hud-speed`/`#hud-veh`, never the single-slot toast. **(S2)** relabel the
post-100% phase ("downloaded — building…", brief freeze expected) and the
swap frame, and set slow-connection expectations in static title copy
*before* stage 2, so no claim is made before it can be true. The GLB stays
outside the watchdog (deadlines lane): stall/ETA copy is soft and
informational only, never a fatal, never an auto-retry. A fetch-reader
rewrite and chunked/streamed GLB are later options (§Spec, future) — they
change the progress *source*, not the sink contract defined here.

## Glossary (6)

- **Standard town** — the procedural `town.json` build, playable from stage 2
  (`state.mode='title'`, `web/game.js:7064`). The GLB is an upgrade to it,
  not a prerequisite for play.
- **Swap** — the one-frame replacement at `web/game.js:2401-2403` (procedural
  meshes + parked fleet hidden, Blender map shown), after sync traverse +
  instancing (`:2349-2399`).
- **Fetch phase / build phase** — fetch = bytes arriving (progress events
  exist); build = parse + meshopt decode + instancing after the last byte,
  synchronous on the main thread (no progress events exist).
- **Computable total** — `ev.total > 0`, from `Content-Length`/`X-File-Size`
  (`web/three.module.js:44453-44455`). Absent ⇒ `total=0`,
  `lengthComputable=false`; a `%` must not be fabricated.
- **Stall** — no new bytes for a sustained interval during fetch. Soft copy
  only; the watchdog owns fatals and it disarms at stage 2 (deadlines).
- **Manifest total** — future denominator for a chunked GLB: sum of chunk
  sizes/counts from a versioned manifest, replacing `Content-Length`. Not
  available today; the state shape below reserves it.

## Current load-progress audit (HEAD 52dbde2, file:line)

| # | Finding | Evidence |
|---|---|---|
| 1 | Shipped GLB is `assets/imported/rogersville_blender.glb`, **41,255,320 B** (verified `Get-Item` this pass). The 268 MB root `rogersville_skate_world.glb` and 508 MB `*_chunked.glb` are intermediates, not the served path — do not quote them as load size. | `web/game.js:2347`; deadlines.md:68 |
| 2 | Load starts **after** title: `loadBlenderMap()` called at `:7077`, after `state.mode='title'` (`:7064`), `updateHud()` (`:7066`) and rAF start (`:7079`). Title ⇒ standard town playable, GLB not started. | `web/game.js:7064-7079` |
| 3 | The only GLB progress signal: onProgress writes `'Blender map ' + pct + '%'` to `hudSpeed`, gated on `if (ev.total)` — unknown-total loads show nothing at all. | `web/game.js:2404-2406` |
| 4 | That sink is clobbered every frame: `updateHud()` sets `hudSpeed` to speed/fps (`:5536-5537`) and `hudVeh` to vehicle name (`:5535`); called from the frame loop (`:6997`) in every mode including title. Loadflow's `:5486` cite is now `:5534-5537` at this HEAD. | `web/game.js:5534-5537,6997` |
| 5 | Same clobbered sink carries every other GLB outcome: instanced-stats `:2392-2393`, instancing error `:2397`, map-load error `:2408`, cars error `:7075`. None survives one frame. `hudVeh` likewise carries town failure `:7083` (behind the open title overlay, `index.html:73-78,149`) and frame errors `:7003`. | `web/game.js:2392,2397,2408,7003,7075,7083` |
| 6 | Progress plumbing already exists below the game: `GLTFLoader.load` (`web/examples/jsm/loaders/GLTFLoader.js:186,234-259`) passes `onProgress` straight to `FileLoader.load`; `FileLoader` reads via `response.body.getReader()`, accumulates `loaded += value.byteLength` per chunk and emits `ProgressEvent{lengthComputable, loaded, total}` (`web/three.module.js:44449-44484`). No new fetch machinery is needed to get bytes. | `GLTFLoader.js:241-259`; `three.module.js:44453-44476` |
| 7 | Two `FileLoader` paths emit **no** progress: no `ReadableStream`/no `body.getReader` ⇒ whole-response fallback (`three.module.js:44442-44445`); cache hit ⇒ immediate `onLoad` via `setTimeout 0` (`:44371-44385`). UI must handle "fetching, no events" and "instantly ready" without a stuck 0%. | `three.module.js:44371-44445` |
| 8 | `total` is header-derived (`X-File-Size` \|\| `Content-Length`, `:44453`); absent ⇒ `0`. Under chunked transfer encoding, gzip/decoded-length mismatch, or HTTP/2 the header total can be missing or diverge from decoded reader bytes — `%` can exceed 100 or stall below it. Unobserved on the deployed host this pass; design must clamp and degrade, not assume. | `three.module.js:44453-44455` |
| 9 | 100% bytes ≠ ready. `onLoad` then runs traverse (`:2349-2355`), adds the map (`:2356`), sync `instanceRepeatedMeshes` (`:2390`) and the hide-swap (`:2401-2403`) in one main-thread block. The one measured interval (localhost, SwiftShader) is Δ17.7 s stage-2→world-visible (deadlines.md:64) — mostly this build phase + decode, phone CPU **[U]**. | `web/game.js:2347-2403` |
| 10 | Swap can land mid-run: `startRun` gates only on `mode==='loading'` (`:5848`); a timed run started pre-swap (`state.time=RUN_SECONDS`, `:5857`) eats the build freeze and the pop with the clock running (loadflow trap 2). No warning copy exists at `play` start or at swap. | `web/game.js:5848,5857,2401-2403` |
| 11 | Other loads have no progress at all and are *not* this slice's subject: `town.json` `.json()` (`:7031-7032`), `ground.bin` `.arrayBuffer()` (`:7020-7021`, 12.1 MB), rects (`:7014-7015`), cars/rigs via `loadAsync` with no callback (`:1121,1129,1577`; each ≤~200 KB, but rig swaps pop at `:1142-1149`). | `web/game.js:1115-1152,1574-1586,7014-7032` |
| 12 | Toast is not a progress sink: single element, `toast()` sets text+`messageTimer` (`:5419-5423`), `tickUi` fades it (`:5613-5615`), and trick awards reuse it (`:5445`). A % routed there expires in ~1.7 s and is stolen by the next grind. It remains usable for the one-shot swap notice only. | `web/game.js:5419-5423,5445,5612-5616` |
| 13 | Title copy sets no load expectation: intro sells skating (`index.html:151-152`), buttons at `:154-156`, provenance at `:162`; no size, no "detailed map still arriving", no slow-connection line. The only pre-stage-2 text, `#hud-veh` "Loading town…"/"Building the town…" (`index.html:130`; `web/game.js:7009`), sits under the `z-index:8` overlay. | `index.html:73-78,130,149-162`; `web/game.js:7009` |

Transfer arithmetic (deadlines.md, bytes×8÷rate, cold cache, transfer only):
41.26 MB ≈ **825 s @400 kbps · 206 s @1.6 Mbps · 66 s @5 Mbps · 33 s @10 Mbps ·
13 s @25 Mbps**. Any copy, ETA, or deadline that ignores this range is a lie
on some profile in the proof bar.

## Spec

### Principles (binding on any implementation)

1. Never display a `%` whose denominator is not known. Unknown total ⇒
   bytes-downloaded + indeterminate styling, never a % against a hardcoded
   41,255,320 (the file is repacked; size band already moves,
   `SWARM3_20261214_runbars.md:75`).
2. Never claim "ready" at 100% bytes. Fetch-complete ⇒ "building" phase;
   ready ⇒ after the swap block returns.
3. One writer, two sinks. A single `renderGlbProgress()` updates the title
   panel line and the in-play chip from one state object. `updateHud()`
   must never write either sink; remove the `hudSpeed` GLB writes
   (`:2392,2397,2405-2408`). No ad-hoc writes to either element elsewhere.
4. Standard-town framing is the default claim: while `phase != ready` the
   copy says the player is in / will get the standard town and does not need
   to wait. The GLB is background enhancement, never a gate (deadlines:
   "GLB gets loadflow progress + soft degradation… never a banner").
5. No GLB deadline, no auto-reload, no abort-and-retry from progress code.
   A stall is copy; a failure is copy; the watchdog (pre-stage-2 only) and
   the user own everything else.
6. Phase changes are announced (`aria-live`); percent ticks are not.
   Throttle text updates (≥1% change or ≥500 ms) — reader events can fire
   per network chunk.

### State shape (the contract future sources plug into)

```js
// Proposal — NOT applied. One object, written only by the GLB load path.
const glbProgress = {
  phase: 'queued' | 'fetch' | 'build' | 'ready' | 'failed',
  loadedBytes: 0,
  totalBytes: null,      // null = unknown (no header) — never 0-as-known
  pct: null,             // null when totalBytes is null; else clamp(0..100)
  chunksDone: null,      // chunked future only (manifest), null today
  chunksTotal: null,     // chunked future only (manifest), null today
  lastAt: 0,             // performance.now() of last byte — stall detection
  startedAt: 0,
  error: null,
};
window.__rsw.glbProgress = glbProgress; // read-only probe for proof runs
```

Renderer maps state → copy (pinned strings, §Copy). A future fetch-reader or
chunked source replaces only the producer of this object; sinks, copy
contract, and proof probe are unchanged.

### Progress source decision

**Now (S1): keep `GLTFLoader.load` + its `onProgress`.** It already emits
reader-based `loaded`/`total` (audit #6) including the `total=0` unknown
case (`loaded` still accumulates, `three.module.js:44474`). Cost: one
callback reroute. Rejected for S1: `LoadingManager.onProgress` (counts
*items*, polluted by cars/rigs, not bytes); XHR (same total problem, new
code path); animated fake % (dishonest by construction).

**Later (M, only with loadflow sequencing): own fetch + reader →
`loader.parse(buffer, path, onLoad, onError)`** (`GLTFLoader.js:308,437`
`parseAsync`). Justified only if we also start the fetch before stage 2
(loadflow M) or aggregate across assets — and even then, render GLB as its
own line, never blended into a weighted super-% with `town.json` (a blended
number hides which leg is slow and breaks once chunks land at different
times). Costs to accept explicitly: duplicating `FileLoader`'s
no-`ReadableStream` fallback, holding chunk arrays on phone Safari (GC
pressure; the full buffer is still needed before parse), and losing
`THREE.Cache` hit behaviour (`three.module.js:44371-44385`) unless recreated.

**Chunked future (L):** denominator becomes manifest bytes/chunk-count;
near-spawn chunk first (offline.md L3, loadflow L). Progress semantics gain
`chunksDone/chunksTotal` and copy becomes "4 of 9 areas" (§Copy). Per-chunk
retry becomes possible; until then a failed fetch is all-or-nothing and copy
must not imply resume. The watchdog exclusion (deadlines) is revisited
only then — a chunk-first world has a meaningful soft target, a 41 MB
monolith does not.

### Sinks

- **Title panel line** — inside `.panel` (`index.html:150-163`), e.g.
  `<p class="small" id="title-map-status" role="status">…</p>`. This is
  loadflow S's in-panel status element; build it once, GLB is one producer
  (town/building phases are earlier producers of the same line pre-stage-2).
  Visible from stage 2 onward while `phase != ready`; a static expectation
  sentence (§Copy) is present in the HTML from first paint, before any JS.
- **In-play chip** — dedicated `#glb-status`, fixed, `pointer-events:none`,
  z below the title overlay's successors but above canvas (watchdog soft
  line is z 9, fatal z 40; chip must never cover either — after stage 2 the
  watchdog is disarmed, but if loadflow M starts GLB fetch pre-stage-2 the
  chip yields to z 9/z 40). Hidden when `phase==='ready'` (after the ready
  notice timeout) and never written by `updateHud()`.
- Both sinks are written only by `renderGlbProgress()`. Implementers must
  not "also update it in `updateHud` for convenience" — that is audit #4
  recurring.

### Copy (pinned; implement verbatim, adjust only via this doc)

Static title expectation (in HTML, present before module eval — this is
where slow-connection expectations are set, per brief):

> "First load brings in the town, then a large detailed map downloads in the
> background. You're playable in the standard town while it arrives — on a
> slow connection the detailed map can take several minutes."

No megabyte figure in prose (repack-stale, audit #1); numbers live only in
the live line, from headers.

| Phase | Title panel line | In-play chip |
|---|---|---|
| queued (pre-fetch; only visible pre-stage-2 if loadflow M early-starts) | "Detailed map: downloading in the background…" | hidden (pre-play) |
| fetch, total known | `Detailed map · {pct}% ({loadedMB} of {totalMB} MB) — this is the standard town; no need to wait.` | `Detailed map {pct}% — standard town meanwhile` |
| fetch, total unknown | `Detailed map · {loadedMB} MB downloaded (total unknown on this connection) — standard town meanwhile, no need to wait.` | `Detailed map downloading ({loadedMB} MB) — standard town meanwhile` |
| fetch + ETA (only if total known, ≥5 s sampled, rate >0) | append `About {m} min left at the current speed.` — if ETA >3 min, say "several minutes" instead of a countdown | omit ETA in chip (space) |
| stalled (no byte >15 s, fetch phase) | `Detailed map download seems stalled ({pct or MB}) — you're still in the standard town.` | `Detailed map stalled — standard town meanwhile` |
| build (bytes complete, parse/instancing running) | `Detailed map downloaded — building it now; there may be a brief freeze.` | `Building the detailed map — brief freeze coming` |
| ready | `Detailed map ready.` then clear after ~6 s | toast-class one-shot via chip: `Detailed map is in` ~4 s, then hide |
| failed | `Detailed map couldn't load — playing the standard town. Reload the page to try again.` (persistent, no Retry button) | same sentence, persistent until next run start |

Notes: percent is clamped `0..100`; reaching 100 flips copy to *build*, not
ready. MB values derive only from `loadedBytes/totalBytes`. The build-phase
line is set from the progress callback at ≥99% *and* at `onLoad` entry —
best-effort, because the sync block that follows may freeze before paint
(audit #9); copy must not promise the freeze is already visible. Ready
auto-hide uses its own `setTimeout` (the `hint` pattern, `web/game.js:7080`),
not the toast `messageTimer` (audit #12).

### Swap-moment warning

Slices S1/S2 are copy-only; they do **not** fix the mid-run clock/swap
interaction (loadflow trap 2, audit #10) and must not claim to. What S2
adds: (a) build-phase copy above, shown *before* the swap block where paint
allows; (b) at the swap (`:2401`), if `state.mode==='play'`, the chip shows
`Detailed map is in` and, for timed runs, **no** claim about the clock.
Pausing the run clock during decode/instancing or deferring the swap to a
title/paused frame is loadflow M's decision (sequencing slice, §Order) —
if boss chooses clock-pause there, copy is amended in that slice's doc, not
here. Rig swaps (`:1142-1149`) and traffic pop-in (`:7073`) are the same
class, smaller stakes; out of scope, noted so nobody claims "no mid-run
pop-in" from this slice.

### Diff sketch (NOT applied — anchors only)

```diff
# index.html — inside title .panel, after #title-best (:153)
+ <p class="small" id="title-map-status" role="status">First load brings in
+   the town, then a large detailed map downloads in the background. You're
+   playable in the standard town while it arrives — on a slow connection
+   the detailed map can take several minutes.</p>
# index.html — after #hud (:132)
+ <div id="glb-status" role="status" hidden></div>

# web/game.js — const block (:29-34)
+ const titleMapStatus = document.getElementById('title-map-status');
+ const glbStatusEl = document.getElementById('glb-status');
+ const glbProgress = { phase:'queued', loadedBytes:0, totalBytes:null,
+   pct:null, chunksDone:null, chunksTotal:null, lastAt:0, startedAt:0, error:null };
+ window.__rsw.glbProgress = glbProgress;
+ function renderGlbProgress() { /* §Copy table; writes only the two sinks;
+   throttled; phase-change aria announcement; never called by updateHud */ }

# web/game.js — loadBlenderMap onProgress (:2404-2406) REPLACES hudSpeed write
-  }, ev => {
-    if (ev.total) hudSpeed.textContent =
-      'Blender map ' + Math.round(ev.loaded / ev.total * 100) + '%';
+  }, ev => {
+    glbProgress.phase = 'fetch';
+    glbProgress.loadedBytes = ev.loaded;
+    glbProgress.totalBytes = ev.total || null;         // 0/absent ⇒ unknown
+    glbProgress.pct = ev.total ? Math.min(100, Math.round(ev.loaded / ev.total * 100)) : null;
+    glbProgress.lastAt = performance.now();
+    if (glbProgress.pct !== null && glbProgress.pct >= 99) glbProgress.phase = 'build';
+    renderGlbProgress();
# web/game.js — onLoad entry (:2347) and swap (:2401-2403)
+    glbProgress.phase = 'build'; renderGlbProgress();   // before traverse/instancing
     // …existing traverse (:2349), instancing (:2390) unchanged…
-          hudSpeed.textContent = 'Instanced ' + stats.instanced + ' meshes: ' … // :2392-2393 → delete (probe keeps stats)
-          hudSpeed.textContent = 'Instancing: ' + err.message;                  // :2397 → glbProgress.error (phase stays build→ready path unchanged)
     for (const m of townMeshes) m.visible = false;                              // :2401 unchanged
+    glbProgress.phase = 'ready'; renderGlbProgress();
# web/game.js — onError (:2407-2409)
-    hudSpeed.textContent = 'Blender map: ' + err.message;
+    glbProgress.phase = 'failed'; glbProgress.error = err.message; renderGlbProgress();
# start: set phase='fetch', startedAt, renderGlbProgress() at loadBlenderMap entry (:2344)
# stall: one 5 s interval while phase==='fetch' → renderGlbProgress() (stalled copy if now-lastAt>15000); cleared on ready/failed
```

Instancing `catch` (`:2394-2398`) keeps today's behaviour (map still swaps,
probe records `passError`); the delete above only removes its HUD write —
record the error in `glbProgress.error` for the probe, do not change the
ready path.

## Top risks

1. **Header total lies or vanishes** (audit #8): chunked/gzip/HTTP-2
   divergence ⇒ % >100, stuck at 99, or `total=0`. Mitigations are built
   into the state shape (clamp, `null` total, build-phase at ≥99) — but the
   proof bar must include a stripped-header run, or this ships untested.
2. **100% ⇒ long freeze with no paint** (audit #9): localhost precedent is
   17.7 s on SwiftShader; phone CPU is **[U]**. The build-phase copy may
   never paint before the block. Honest ceiling for S-slices: label it,
   don't promise the warning was seen. True relief is loadflow M
   (yield/defer/clock-pause), not copy.
3. **Copy fixing the wrong trap**: S2's swap warning does not stop a timed
   run eating the freeze (audit #10). Reviewers must reject any "mid-run
   swap fixed" claim attached to a copy-only diff.
4. **Two-sink drift**: panel and chip written ad hoc in different callbacks
   ⇒ contradictory claims. Single-writer rule (§Principles 3) is the whole
   defence; grep for `titleMapStatus|glbStatusEl` writes outside
   `renderGlbProgress()` in review.
5. **Hardcoded size creep**: 41.26 MB in copy, `EXPECTED_TOTAL` in code, or
   a % denominator typed by hand — all stale at next repack and silently
   wrong. Headers now, manifest later; grep-provable.
6. **Safari no-reader fallback** (audit #7): some environments emit zero
   progress events until `onLoad`. State must leave `queued` on faith
   ("downloading…") at fetch start, or the UI shows nothing for the entire
   load — the original bug in a new sink.
7. **Watchdog/chip collision if loadflow M early-starts the fetch**:
   pre-stage-2, watchdog soft (z 9) and fatal (z 40) own the screen;
   GLB chip must yield, and its stall timer must not be mistaken for a
   watchdog deadline. GLB has no deadline (deadlines lane) at any stage.
8. **`aria-live` spam / layout thrash** from per-chunk events: throttle +
   announce phase changes only (§Principles 6). Unthrottled DOM writes on a
   41 MB reader stream are a self-inflicted frame cost on the test phone.

## Slice order vs loadflow / watchdog

1. **Watchdog S1** (watchdog.md + townfatal A1/A2 + §3.3 `armed`, per
   deadlines ratification) — independent of this doc; land first or in
   parallel. Its stage-2 disarm (`web/game.js:7064` anchor) is the moment
   GLB panel copy becomes the live status. No shared code beyond
   `index.html` insertion zones — keep z-order contract (§Sinks).
2. **Loadflow S** — creates the in-panel status element, disables title
   buttons while `mode==='loading'`, enables at stage 2, surfaces town
   failure in-panel. **Prerequisite surface for S1 below**: same element,
   earlier producers. If loadflow S slips, GLB S1 can still land alone
   (chip + panel line added together) — but do not build the element twice.
3. **GLB S1 (this doc)** — `glbProgress` state, `renderGlbProgress()`,
   reroute `:2404-2408`, delete GLB `hudSpeed` writes, unknown-total mode.
   Proof bar rows 1–5.
4. **GLB S2 (this doc)** — build/ready/failed copy, static title
   expectation, stall line, swap notice. Proof rows 6–9. (S1+S2 may merge
   into one commit; keep loadflow S separate for bisectability.)
5. **Loadflow M** — early GLB fetch start, gated "final world" sub-state,
   defer swap to title/paused or pause timed clock during build. Changes
   *when* phases occur; state/sinks/copy contract unchanged except the
   clock claim (§Swap-moment), amended there. Own-fetch reader (M option
   above) belongs to this slice if taken.
6. **Chunked GLB (L)** — manifest denominator, per-chunk progress/retry,
   partial swap. Revisit watchdog exclusion only with chunk-first evidence
   (deadlines risk 4). Offline SW/cache (offline.md M1/L2) is orthogonal:
   cache hits must still drive the same state machine (audit #7).

## Proof bar (throttled profiles — none run here)

Profiles per deadlines P0–P3 (cold cache unless stated): **P0** phone
Wi-Fi · **P1** good cellular · **P2** 1.6 Mbps ↓ / 150 ms RTT · **P3**
400 kbps ↓ / 400 ms RTT. Final pass on phone Safari 390×844; desktop
throttling supporting only. Probe: `window.__rsw.glbProgress` sampled by
the harness (add in S1, per sketch) — screenshots alone cannot prove
monotonicity or the unknown-total branch.

| # | Run | Pass iff |
|---|---|---|
| 1 | P2 cold, sit on title | Panel line (not `#hud-speed`) shows fetch % non-decreasing across ≥3 samples ≥5 s apart; matches probe `loadedBytes/totalBytes`; `updateHud` visibly owns speed/fps at the same moment (clobber gone) |
| 2 | P2, tap Play the instant stage 2 enables | Chip visible in-play with standard-town framing (`standard town meanwhile`); % keeps advancing behind play; no watchdog banner at any point (deadlines row 16) |
| 3 | P2, GLB blocked (404) | Persistent failed copy in panel **and** chip, verbatim §Copy; standard town playable; zero `hudSpeed` claims; no fatal |
| 4 | P2, `Content-Length` stripped (response rewrite) | MB-downloaded copy, **no % anywhere**, no div-by-zero/stuck-0%; completes to ready; probe `totalBytes=null, pct=null` throughout |
| 5 | P2, transfer halted mid-fetch 20 s, then released | Stalled copy appears (>15 s), % does not advance while halted, resumes on release; no reload, no abort, no fatal |
| 6 | P0 (fast), watch the swap | Build-phase copy precedes the freeze where paint allows (screenshot or probe phase log with timestamps); ready copy after; swap frame recorded. Timed-run clock jump during build is *recorded*, not passed/failed — S-slice makes no clock claim (loadflow M owns it) |
| 7 | P3 cold (abort after ~60 s of fetch — full 825 s not required) | % / MB advancing at Slow-3G pace vs the 206 s/825 s arithmetic; ETA copy, if shown, says "several minutes", never a precise countdown; standard town playable throughout |
| 8 | Warm-cache repeat (P0/P2) | Phase sequence compresses or completes via cache path (audit #7) with no hang at 0% and no false stall; ready copy correct |
| 9 | Static title, pre-module-eval (block `game.js`, screenshot first paint) | Expectation sentence present in panel before any JS runs; no % claim present (nothing known yet — honest empty) |
| 10 | Grep review (no device) | Zero writes to `titleMapStatus`/`glbStatusEl` outside `renderGlbProgress()`; zero remaining GLB writes to `hudSpeed` (`:2392,2397,2405-2408` gone); zero literal `41255320`/`41.26` in `web/`; `updateHud` body untouched |

Deferred proof (chunked future, not now): manifest-total % monotonicity,
per-chunk retry, partial-swap framing — requires its own bar when L lands.

Skipped/not checked: no throttled run performed (design pass per brief);
deployed-host header behaviour (does Pages send `Content-Length` for the
GLB? gzip?) is **[U]** — row 4 exists precisely because audit #8 is
reasoned, not observed; phone parse/build CPU remains **[U]** (deadlines
checklist P0–P3 owns those medians). Risk carried forward: if row 1 shows
the host strips `Content-Length`, S1 ships in unknown-total mode by
default and the manifest/expected-total question moves from L to M.
