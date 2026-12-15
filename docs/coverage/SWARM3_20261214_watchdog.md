# SWARM3 2026-12-14 — Boot watchdog inline shim: implementation spec

Scope: diff-ready spec (snippets **NOT applied**) for extending the
`index.html` inline shim into a boot watchdog. Builds on
`SWARM3_20261214_modfail.md` (design lane); this doc is the implement-it
lane: exact insertion points, state machine, copy, and proof bar.
Verified at junction HEAD `726782d` (`git rev-parse --short`). No
browser run, no code edits.

## Verdict

**Spec implementable as-is in one slice (S1); current HEAD is not
resilient.** A static-import 404/syntax/MIME failure anywhere in
`game.js`'s graph aborts before line 1 of game code runs, and the only
existing shim (`index.html:232-247`) writes to `#hud-veh` underneath
the title overlay that is open from first paint (`index.html:149`).
Result today: a normal-looking title with dead buttons. The fix is
contained: extend that shim in place (deadlines + pre-rendered fatal
banner + capture culprit), plus 2 stage-flag lines and 2 fatal-call
lines in `web/game.js`. Deadline-on-stage is the trigger; error
events are diagnostic only, because Safari module-failure events are
unreliable (unknowns § below) and `web/credits.js` is an independent
graph whose failure must never fatal the game.

## Glossary (6)

- **Module graph** — `game.js` plus everything it statically imports;
  evaluated all-or-nothing before the first line of `game.js` runs.
- **Watchdog** — inline classic script in `index.html` (runs before
  any module); holds boot deadlines. The backstop when no game code runs.
- **Stage** — boot progress the watchdog waits on: 0=nothing loaded,
  1=game graph evaluated, 2=town ready (title playable).
- **Fatal banner** — pre-rendered DOM in `index.html`, shown above
  the title overlay (`z-index > 8`), with a ≥44px Retry button.
- **Culprit** — best-effort failing URL from a capture-phase error
  listener; diagnostic suffix only, never the trigger.
- **Soft/fatal** — soft = non-blocking "still loading" line that
  auto-clears on late success; fatal = banner + Retry, first-wins.

## Shim / boot audit (HEAD 726782d, file:line)

| # | Finding | Evidence |
|---|---------|----------|
| 1 | Title overlay open at first paint, `z-index: 8` (`index.html:73-78`), covering the HUD. The only other explicit z is `#use-btn` at 7 (`:115-119`). Anything written to `#hud-veh` ("Loading town…", `:130`) is invisible during boot. | `index.html:149,130,73-78,115-119` |
| 2 | Existing shim is the right placement, wrong sink, no teeth: classic inline script after the DOM, before both modules (modules are deferred, so it does run first). `error` + `unhandledrejection` → text into `#hud-veh` only. No capture phase (resource 404s surface only in capture), no deadline, no banner, no retry. | `index.html:232-247`; importmap `:248-255`; modules `:256-285` |
| 3 | Two independent module entries share one importmap. Credits module imports only `web/credits.js` (`:258`, generated file `web/credits.js:1-3`) and wires its buttons (`:278-283`); it does not import `three`. Either graph can die alone — credits dead while the game boots, or game dead while Credits still opens. | `index.html:256-284` vs `:285` |
| 4 | `game.js` graph is all-or-nothing: 12 static edges (`three`, GLTFLoader, MeshoptDecoder, photo_spots, businesses, entrance, survival_hud, daynight, scavenge, objectives, instancing, base — `web/game.js:16-27`), plus transitive edges (daynight/entrance/scavenge/instancing import `three` again: `web/daynight.js:13`, `web/entrance.js:14`, `web/scavenge.js:12`, `web/instancing.js:28`; GLTFLoader → `BufferGeometryUtils.js`, `web/examples/jsm/loaders/GLTFLoader.js:67-68`). No in-module try/catch can catch its own imports. `web/survival_steps.js` does not exist at HEAD (verified `Test-Path` = False). | `web/game.js:16-27` |
| 5 | Only early "alive" signal, `window.__rsw`, is created *after* `new THREE.WebGLRenderer` — a WebGL throw and a module 404 both show no signal, and `__rsw` proves neither town-ready nor playability. Do not reuse it as the stage signal. | `web/game.js:259,271` |
| 6 | Town is a second failure stage with no timeout: `fetch('town.json')` (`:7011`; the 4 s race at `:7015-7016` bounds only the rects fetch, itself null-caught at `:6994-6996`). Success sets `state.mode='title'` (`:7043`) and starts rAF (`:7058`); failure writes `#hud-veh` behind the open title (`:7061-7063`, caught — no throw to the shim). Until then `startRun` silently returns (`:5827-5828`, initial mode `'loading'` at `:107-108`): dead title buttons, no explanation. The parallel `ground.json` fetch (`:6998-7009`) is non-fatal by design (silent catch) and must stay out of the watchdog. | `web/game.js:7011-7063,5827-5828` |
| 7 | No pairing protection: no service worker, no manifest, no `?v=` stamps, no `__rswBoot`/`__rswFatal` anywhere (grep-verified `web/` + `index.html`). Per-URL cache expiry can serve a mixed-age set. Watchdog makes skew *visible*; pairing is offline-lane work (S3/S4). | grep, HEAD `726782d` |
| 8 | Shell scale justifying deadlines: `game.js` ≈310 KB, `town.json` ≈2.0 MB on disk (verified). A 25 s budget to first module execution is already generous on any real connection. | `Get-Item` sizes |

## Spec per file (diff-ready, NOT applied)

### `index.html` — CSS (insert after `.overlay.open`, line 78)

```diff
+  /* Boot watchdog: z 9 soft line (non-blocking), z 40 fatal above title (z 8). */
+  #boot-status { position: fixed; top: calc(10px + env(safe-area-inset-top, 0px));
+    left: 50%; transform: translateX(-50%); z-index: 9; pointer-events: none;
+    max-width: 86vw; text-align: center; font-size: 14px; font-weight: 700;
+    color: var(--ink); background: rgba(6,9,12,.72); border-radius: 10px;
+    padding: 9px 14px; text-shadow: 0 1px 3px rgba(0,0,0,.7); }
+  #boot-fatal { position: fixed; inset: 0; display: none; align-items: center;
+    justify-content: center; z-index: 40; box-sizing: border-box;
+    padding: calc(16px + env(safe-area-inset-top, 0px)) 16px
+      calc(16px + env(safe-area-inset-bottom, 0px)) 16px;
+    background: rgba(6,9,12,.72); }
+  #boot-fatal.open { display: flex; }
+  #boot-fatal .panel button { min-height: 48px; height: auto; }
```

(z 40 clears both `.overlay` z 8 and `#use-btn` z 7. Retry ≥44px:
48px min-height; `.panel button` already sets 46px at `:91-92` —
the explicit rule keeps it true if the banner markup changes.)

### `index.html` — banner DOM (insert before the shim `<script>`, after `#credits` at line 230)

```diff
+<div id="boot-status" role="status" hidden></div>
+<div id="boot-fatal" role="alert">
+  <div class="panel">
+    <h1>Game didn't start</h1>
+    <p id="boot-fatal-text">Something failed to load.</p>
+    <p class="small" id="boot-fatal-hint" hidden></p>
+    <button class="big" id="boot-retry">Retry</button>
+  </div>
+</div>
```

Pre-rendered in DOM from parse: appearing needs no game code (and no
shim-created DOM). Do not reuse class `overlay` — its z-index is 8.

### `index.html` — replace shim body (lines 232-247), ES5, never throws

Rules the snippet encodes:

- **Deadline is the only trigger.** Capture-phase errors record a
  culprit; they never show the banner (credits/favicon noise, finding 3).
- **Bubble `error`** pre-ready records the message; at stage 1 it
  fatals immediately (game graph evaluated, so a synchronous top-level
  throw — e.g. renderer at `game.js:259` — is game's, and waiting 60 s
  for the town deadline would hide it). At stage 0 it records only:
  a credits-module throw must not fatal before the game graph even ran
  (credits module executes before `game.js` in document order, so by
  stage 1 it has already run or failed).
- **`unhandledrejection`** records only (async game catches already
  HUD their own errors, e.g. town `:7061-7063`, frame `:6982-6984`).
- **Poll every 250 ms** computes deadlines from stage-entry times and
  owns `stage1At`; `game.js` only sets `.stage`. Late stage 2 hides
  both elements and clears the interval — a slow-but-successful load
  clears its own alarm, including a fatal raced at the boundary.
- **First-wins fatal** (`fatalShown` guard); all user/culprit text via
  `textContent`, never `innerHTML` (filenames/messages are untrusted).
- **Retry**: one `location.reload()` per tap, attempt tallied in
  guarded `sessionStorage`; a repeat fatal appends the stale-cache
  hint. No auto-reload loop, ever. Honest copy: reload cannot purge
  the HTTP cache.

```diff
 <script>
-  // No console is visible on a phone, so any failure says so in the HUD instead of going blank.
+  // Boot watchdog: no console is visible on a phone, and a module-graph
+  // failure may fire no useful error event at all — so deadlines on boot
+  // stage are the trigger, error events are diagnostic only. ES5 on
+  // purpose; this script must never throw.
   (function () {
-    var head = document.getElementById('hud-veh');
-    function say(what) {
-      if (head) head.textContent = what;
-    }
-    window.addEventListener('error', function (e) {
-      say('Game error: ' + (e.message || 'script failed'));
+    try {
+    var statusEl = document.getElementById('boot-status');
+    var fatalEl = document.getElementById('boot-fatal');
+    var fatalText = document.getElementById('boot-fatal-text');
+    var fatalHint = document.getElementById('boot-fatal-hint');
+    var boot = window.__rswBoot = { t0: Date.now(), stage: 0, stage1At: 0,
+      culprit: '', msg: '', fatalShown: false };
+    var tries = 0;
+    try { tries = parseInt(window.sessionStorage.getItem('rswBootTries') || '0', 10) || 0; } catch (e) {}
+    function base(u) { var p = String(u).split(/[?#]/)[0].split('/'); return p[p.length - 1] || u; }
+    function hideSoft() { if (statusEl) statusEl.hidden = true; }
+    function showSoft(t) { if (statusEl && boot.stage < 2) { statusEl.textContent = t; statusEl.hidden = false; } }
+    function showFatal(title) {
+      if (boot.fatalShown || boot.stage >= 2 || !fatalEl) return;
+      boot.fatalShown = true; hideSoft();
+      var t = title;
+      if (boot.msg) t += ' (' + boot.msg + ')';
+      if (fatalText) fatalText.textContent = t;
+      if (fatalHint) {
+        var h = '';
+        if (boot.culprit) h += 'Last failed file: ' + boot.culprit + ' (may be unrelated). ';
+        if (tries > 0) h += 'A stale copy may be cached — wait a minute, then retry.';
+        fatalHint.textContent = h; fatalHint.hidden = !h;
+      }
+      fatalEl.classList.add('open');
+    }
+    window.__rswFatal = function (kind, msg) {
+      if (msg) boot.msg = String(msg);
+      showFatal(kind === 'town' ? "Town didn't load." :
+        kind === 'webgl' ? 'WebGL unavailable on this device.' : "Game files didn't load.");
+    };
+    // Capture: resource 404s only fire here. Diagnostic only — never fatal.
+    window.addEventListener('error', function (e) {
+      var t = e.target, u = t && (t.src || t.href);
+      if (u && boot.stage < 2) boot.culprit = base(u);
+    }, true);
+    // Bubble: script errors. Stage 1 = game graph already evaluated
+    // (credits module ran first), so a sync throw here is the game's.
+    window.addEventListener('error', function (e) {
+      if (boot.stage >= 2) return;
+      if (e.message) boot.msg = e.message;
+      if (boot.stage === 1) window.__rswFatal('error', e.message || 'script failed');
+    });
+    window.addEventListener('unhandledrejection', function (e) {
+      var r = e.reason;
+      if (boot.stage < 2) boot.msg = (r && r.message) ? r.message : String(r);
+    });
+    var retryBtn = document.getElementById('boot-retry');
+    if (retryBtn) retryBtn.addEventListener('click', function () {
+      tries++;
+      try { window.sessionStorage.setItem('rswBootTries', String(tries)); } catch (e) {}
+      window.location.reload();
+    });
+    var poll = window.setInterval(function () {
+      if (boot.stage >= 2) { window.clearInterval(poll); hideSoft();
+        if (fatalEl) fatalEl.classList.remove('open'); return; }
+      var now = Date.now();
+      if (boot.stage >= 1 && !boot.stage1At) boot.stage1At = now;
+      if (boot.stage === 0) {
+        var el = now - boot.t0;
+        if (el > 25000) showFatal("Game files didn't load.");
+        else if (el > 10000) showSoft('Still loading game files…');
+      } else if (boot.stage === 1 && boot.stage1At) {
+        var e1 = now - boot.stage1At;
+        if (e1 > 60000) showFatal("Town didn't load.");
+        else if (e1 > 20000) showSoft('Game files loaded — town still loading…');
+      }
+    }, 250);
+    } catch (e) { /* watchdog must never break the page */ }
   })();
 </script>
```

Deadlines (ratify on the phone in the proof bar, then freeze):

| Bound | Stuck at | UI |
|---|---|---|
| 10 s soft | stage 0 (module graph) | status line: "Still loading game files…" |
| 25 s fatal | stage 0 | banner "Game files didn't load." + msg/culprit/hint + Retry |
| 20 s soft (from stage-1 entry) | stage 1 (town) | status line: "Game files loaded — town still loading…" |
| 60 s fatal (from stage-1 entry) | stage 1 | banner "Town didn't load." + msg/culprit/hint + Retry |

Stage-relative, not page-relative: a 12 s module load must not eat
the town budget. Post-stage-2 the watchdog disarms entirely — later
runtime errors stay with the game's own HUD paths (`game.js:6982-6984`).

**Credits independence:** `credits.js` failing records a culprit at
most; it cannot fatal (capture never fatals; stage-0 bubble never
fatals; deadline reads only `game.js` stages). If the game reaches
stage 2 the recorded culprit is discarded with the disarm. The only
visible effect is dead Credits buttons — acceptable degradation,
explicitly not a banner. Do not display the culprit as *the* cause:
copy says "(may be unrelated)".

### `web/game.js` — stage flags + fatal calls (~4 call sites, NOT applied)

```diff
 import { createBaseSystem } from './base.js';
 
+// Boot watchdog (index.html): imports evaluated => stage 1. Guarded:
+// a missing watchdog (e.g. cached old shell) must not break boot.
+if (window.__rswBoot) window.__rswBoot.stage = 1;
 const hudVeh = document.getElementById('hud-veh');
```

```diff
     state.mode = 'title';
+    if (window.__rswBoot) window.__rswBoot.stage = 2;
```

```diff
   .catch(err => {
+    if (window.__rswFatal) window.__rswFatal('town', err && err.message);
     hudVeh.textContent = 'Could not load the town map: ' + err.message;
   });
```

Renderer (recommended, +3 net lines at the site; without it the
stage-1 bubble rule above covers the throw generically):

```diff
-const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance' });
+let renderer;
+try { renderer = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance' }); }
+catch (e) { if (window.__rswFatal) window.__rswFatal('webgl', e.message); throw e; }
```

Invariants: stage 1 line sits after all imports (`:16-27`) so it
proves the whole graph evaluated; stage 2 sits beside
`state.mode='title'` (`:7043`) — the same transition that makes
`startRun` stop no-opping (`:5828`). No imports/exports added; one
shared global object written from both sides. `window.__rsw`
(`:271`) untouched.

### Safari module-failure unknowns (flagged, not assumed)

1. Whether a static-import fetch failure fires any `window` error at
   all on iOS Safari, and if so `e.target`, `e.message` ("Script
   error." / empty / "Load failed"), or filename — **unknown**.
2. Whether capture-phase delivery covers transitive importmap
   failures (bare `three`, addons) or only the entry `<script src>` —
   **unknown**. Culprit may legitimately stay empty.
3. Syntax-error / wrong-MIME transitive deps may be completely
   silent to page listeners — deadline is the only messenger.
4. Module-graph failures do not surface as `unhandledrejection`
   (no page-visible promise) — do not rely on it.
5. `sessionStorage` may throw (private mode/quota) — guarded; retry
   tally degrades to plain reload.
6. Background-tab timer throttling can delay the 250 ms poll;
   deadlines then fire late, never early. Acceptable.
7. A cached pre-watchdog `index.html` has no watchdog until it
   expires — deploy-window risk, bounded by cache freshness.

Consequence: proof must run on real iPhone Safari; desktop Chrome
evidence is supporting only.

## Top risks

1. **Silent module failure is the default on Safari** (unknowns 1-3):
   the deadline, not the event, must carry detection. Any variant
   that fatals on `error` events will both miss real failures and
   (via credits) false-alarm.
2. **False fatal on slow phones:** soft/fatal split, stage-relative
   town budget, and auto-clear on late stage 2 are load-bearing.
   Ratify 10/25 s and 20/60 s against a cold load on the test phone
   before freezing.
3. **Credits-graph coupling:** any "resource error → banner" rule
   fatals the game for a credits 404 (finding 3). Capture = record
   only; headline copy is stage-driven.
4. **Race at the deadline boundary:** fatal shown, then town lands.
   Poll auto-hides on stage 2; first-wins prevents copy thrash.
   Must be exercised (proof #8/#9 sub-cases).
5. **Skew the watchdog cannot cure:** mixed-age sets and stale
   shells without the watchdog stay silent until expiry. Retry copy
   must not promise a fix; pairing belongs to S3/S4 (offline lane).
6. **Watchdog self-harm:** a syntax error in the inline script would
   blank the *only* reporter. ES5, whole-body try/catch, no imports,
   same placement as today's shim (`:232-247`).

## Slice order

- **S1 — Watchdog + banner + flags (this spec).** `index.html` CSS/DOM/
  shim replacement + `game.js` 2 stage lines, town-catch fatal line,
  renderer guard. Gate: proof #1-#12 rows for graph/town; normal boot
  shows no banner and no soft line. Ship before any new static sibling
  module (e.g. the proposed `survival_steps.js` extraction) — that
  extraction must use dynamic-import-with-fallback or land behind S1.
- **S2 — Deadline/culprit hardening on device.** Ratify constants on
  the test phone; adjust culprit copy if Safari yields none; confirm
  credits-dead degradation (#6) and boundary auto-clear (#8/#9).
- **S3 — Pairing stamps (offline lane).** Build stamp displayed in
  banner/hint when present; does not change watchdog logic.
- **S4 — Versioned service worker (offline lane).** Atomic shell+graph
  caching; watchdog remains the stale-shell backstop, unchanged.

## Proof bar (12-scenario 404-injection matrix — none run here)

Route interception / response rewriting on a phone-feeling profile;
final pass on iPhone Safari, desktop headless supporting only.
Global pass condition: **no scenario presents a silent dead title**,
and a healthy load in every scenario's control shows no banner.

| # | Injection | Pass iff |
|---|-----------|----------|
| 1 | `web/game.js` → 404 | Stage-0 fatal ≤25 s, above title, Retry ≥44px tappable; Play taps never silently no-op without the banner on screen. |
| 2 | `web/three.module.js` → 404 | As #1 (bare-specifier edge; culprit may be absent on Safari — deadline must still fire). |
| 3 | `three/addons/loaders/GLTFLoader.js` → 404 | As #1 (transitive addon edge). |
| 4 | One local sibling (e.g. `web/objectives.js`) → 404 | As #1. |
| 5 | Future sibling module → 404 (simulate with a temporary broken static import standing in for `survival_steps.js`) | Static form: as #1. Dynamic-with-fallback form: game boots playable, fallback chain in use, no banner. Either way never silent. |
| 6 | `web/credits.js` → 404 | **No fatal, no soft line.** Game boots and plays; Credits button alone dead. (Guards risk 3.) |
| 7 | `town.json` → 404 | Stage-1 fatal "Town didn't load." immediately via town catch (not the 60 s deadline), Retry visible. |
| 8 | `town.json` delayed 30 s; sub-case delayed 65 s | 30 s: soft line at stage1+20 s, auto-clears on arrival, no fatal. 65 s: fatal at stage1+60 s; if town then lands before Retry, banner auto-hides (boundary race). |
| 9 | All modules delayed 12 s | Soft line at 10 s; auto-clears at stage 1/2; no fatal; town budget measured from stage-1 entry (no 60 s false fatal). |
| 10 | A dep served syntax-broken / as HTML (MIME failure) | As #1 — routed by stage/deadline, *even if Safari fires no window error at all*. This is the scenario desktop-only testing cannot prove. |
| 11 | WebGL context creation blocked | Immediate "WebGL unavailable…" fatal (renderer guard / stage-1 bubble rule), not a 60 s wait; copy names WebGL. |
| 12 | Retry with fault cleared, then fault persisting | Cleared: exactly one reload, normal playable title, banner gone. Persisting: banner returns with stale-cache hint (tally ≥1); one reload per tap, no loop. |

## Limits of this audit

Static reads only (`index.html`, `web/game.js` boot/tail, sibling
specs); no browser, network, or device run. Banner timing, Safari's
exact module-failure event behavior, and the late-success race are
spec'd from platform behavior and must be confirmed by the proof bar
on the phone. Line refs at HEAD `726782d`. Diff snippets NOT applied.
