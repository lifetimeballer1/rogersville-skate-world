# SWARM3 2026-12-14 — ES-module load-failure resilience (boot watchdog design)

Scope: what happens on a phone when any part of the module graph 404s,
errors, or arrives stale-mismatched — specifically the new
`survival_steps.js` extraction proposed in
`SWARM3_20261214_stepsmodule.md` (its risk 1: a 404 there blanks the whole
game). Targeted audit of current boot/loading only at junction HEAD
`726782d` (verified `git rev-parse`); no browser run, no code edits.
Builds on `SWARM3_20261214_failures.md` rows 1/3/4 and
`SWARM3_20261214_offline.md` risks 1–2, which this doc narrows to the
module-graph/boot slice.

## Verdict

**Not resilient today; one small inline slice fixes the silent part.**
A single 404/syntax/MIME failure anywhere in `game.js`'s static graph
(incl. the proposed `survival_steps.js`) aborts the graph before any game
code runs, and the only existing error shim writes to `#hud-veh` —
underneath the title overlay, which is open from first paint. The player
sees a normal title with dead buttons and no explanation. The fix needs
no architecture: an inline classic-script **watchdog** in `index.html`
(deadline + pre-rendered fatal banner with Retry, z-index above the
title overlay) plus two stage flags set by `game.js`. That watchdog must
land **before** the steps extraction ships, and the extraction itself
should use a dynamic import with an inline fallback so a steps 404
degrades survival objectives instead of blanking skate mode. Cache-skew
pairing (stale trio) is *detected* by the watchdog but only *cured* by
build stamps / the versioned service worker in the offline lane.

## Glossary (6)

- **Module graph** — `game.js` plus everything it statically imports,
  evaluated all-or-nothing before the first line of `game.js` runs.
- **Watchdog** — inline classic script in `index.html` (runs before any
  module) holding boot deadlines; the backstop when no game code runs.
- **Stage** — boot progress the watchdog waits on: 0=nothing loaded,
  1=module evaluated, 2=town ready (title playable).
- **Fatal banner** — pre-rendered DOM in `index.html`, shown by the
  watchdog above the title overlay, with a ≥44px Retry (`location.reload()`).
- **Culprit** — best-effort failing URL captured by a capture-phase error
  listener; diagnostic only, never the trigger (Safari often gives none).
- **Build stamp** — one hash naming a paired release set (offline S1);
  makes a stale/mixed shell identifiable instead of silently wrong.

## Boot-failure audit (HEAD 726782d, file:line)

| # | Finding | Evidence |
|---|---------|----------|
| 1 | Title overlay is open at first paint, `z-index: 8`, covering the HUD — any boot error written to the HUD is invisible. | `index.html:149` (`class="overlay open"`), `:73-78` (`.overlay` z 8), `:130` (`#hud-veh` "Loading town…") |
| 2 | Existing shim is the right idea, wrong sink and no teeth: classic inline script after the DOM, before modules; `error` + `unhandledrejection` → text into `#hud-veh` only. No capture phase (resource 404 events don't bubble to `window`), no deadline, no banner, no retry. A static-import failure commonly fires no useful `window` error at all (empty/"Script error." message, no URL), so often nothing is written even to the hidden HUD. | `index.html:232-247`; modules at `:256-285` (deferred, so the shim does run first) |
| 3 | Two independent module entries share one importmap: an inline credits module and `game.js`. Either graph can die alone — credits dead while the game boots, or the game dead while Credits still opens (half-alive title). | `index.html:248-255` importmap (`three`, `three/addons/`); `:256-284` credits module (imports `web/credits.js:258`, wires its buttons `:278-283`); `:285` `<script type="module" src="./web/game.js">` |
| 4 | `game.js` graph is all-or-nothing: 12 static edges (`three`, GLTFLoader, MeshoptDecoder, photo_spots, businesses, entrance, survival_hud, daynight, scavenge, objectives, instancing, base), more transitive (`three` again in daynight/entrance/scavenge/instancing; GLTFLoader→BufferGeometryUtils). Any 404/syntax/MIME error aborts before line 29 (first DOM ref) — no in-module try/catch can catch its own imports. | `web/game.js:16-27`; e.g. `web/daynight.js:13`, `web/instancing.js:28` |
| 5 | `survival_steps.js` does not exist at HEAD (`Test-Path` false). The chain is still a local const (`web/game.js:6903`, clamp `:4312`, consumers `:5913-5916,6934`). The stepsmodule spec's static import (§2.2) would promote a new file to a **total-failure point** — its own risk 1 says exactly this. Acceptable only behind this watchdog + its boot-smoke gate. | stepsmodule spec §2.2, risk 1 (lines 163–165); audit above |
| 6 | The only early "alive" signal, `window.__rsw`, is created *after* `new THREE.WebGLRenderer` — a WebGL throw and a module 404 look identical (no signal), and `__rsw` appearing proves neither town-ready nor playability. | `web/game.js:259` renderer, `:271` `window.__rsw = …` |
| 7 | Town boot is a second, separate failure stage with no timeout: `fetch('town.json')` (the 4 s race at `:7015-7016` bounds only the rects fetch), success path sets `state.mode='title'` and starts rAF; failure writes `#hud-veh` behind the still-open title and the game never starts. Play wiring (`:4082` onward) exists but `startRun` silently returns while `state.mode==='loading'` (`:108` initial). | `web/game.js:7011-7063`, `7043`, `7058`, `7061-7063` |
| 8 | No pairing protection exists: no service worker, no manifest, no `?v=` stamping anywhere; every URL unversioned under Pages' short cache freshness. Mixed-age sets are possible — the dangerous case for this lane is new `game.js` + missing/stale `survival_steps.js` (or old shell + new three), each URL expiring independently. | offline spec lines 14–23, 109–123 (grep-verified there); no `serviceWorker` in `web/` |
| 9 | The credits graph failing must **not** fatal the game (finding 3) — so "any resource error → banner" would false-alarm. Detection must be deadline-on-stage, with resource errors as diagnostic detail only. | `index.html:256-284` vs `:285` |

## Watchdog spec (the design)

### What must be inline vs module

| Inline classic script in `index.html` (no imports, no deps, never throws) | Module side (`game.js`, 2–4 lines) |
|---|---|
| Extend the existing shim at `index.html:232-247` (already classic, already before both modules — modules are deferred, so this placement is early enough; do not move it into a module). | First statement after imports: `window.__rswBoot.stage = 1` (object pre-created inline; guard `if (window.__rswBoot)`). Imports evaluate *before* the body, so stage 1 ⟺ whole graph evaluated. |
| Pre-rendered hidden `#fatal` banner div + CSS in `index.html`: `position:fixed`, top safe-area, **`z-index` above 8** (e.g. 40; `#use-btn` sits at 7, `:115-119`), `role="alert"`, Retry button ≥44px tall (precedent `:91-92`), text set by the watchdog. Exists in DOM from parse — needs no game code to appear. | At `web/game.js:7043` (beside `state.mode='title'`): `stage = 2`. |
| State: `window.__rswBoot = { t0, stage:0, culprit:null, fatal:null }`, `window.__rswFatal(kind,msg)` (first-wins, idempotent). Poll stage every 250 ms (cheap; survives any missed callback). | Town catch `:7061-7063` and a new try/catch around the renderer `:259`: call `__rswFatal('town'|'webgl', err.message)` then existing behavior. Immediate, precise — instead of waiting for a deadline. |
| Capture-phase `window` error listener records `e.target.src/href` as culprit (resource 404s only fire in capture); existing `error`/`unhandledrejection` handlers are rerouted: pre-ready → `__rswFatal`, post-ready → leave to the game HUD/toast paths (watchdog disarms at stage 2). | Nothing else. No imports of the watchdog, no exports — one shared global object, written from both sides. |
| Deadlines → banner copy (ratify numbers on the phone; starting values below). Late stage advance (poll sees stage 2) auto-hides the banner and disarms timers — a slow-but-successful load must clear its own alarm. | — |
| Retry: `location.reload()` only. Tally attempts in `sessionStorage` (try/catch); 2nd failure appends "a stale copy may be cached — wait a minute, then retry" (honest: JS cannot purge the HTTP cache). **No auto-reload loop, ever.** | — |

### Deadlines (two stages, soft-then-fatal)

| Deadline | Stage stuck at | UI |
|---|---|---|
| 10 s soft | 0 (module graph) | Non-blocking status line above title: "Still loading game files…" |
| 25 s fatal | 0 | Fatal banner: "Game files didn't load"+ culprit filename if captured + build stamp if present + Retry (≥44px) |
| 20 (stage1) s soft | 1 (town fetch/init) | "Modules loaded — town still loading…" |
| 60 s fatal | 1 | Fatal banner: "Town didn't load" + `__rswFatal` message if any + Retry |

Rationale: the shell is ~1.9 MB (offline spec) — 25 s to first module
execution already means something is wrong on any real connection,
while 10 s soft avoids alarming a legitimately slow phone. Town stage
gets longer (2 MB `town.json` + build/init on-device). These are
starting values to ratify in the proof bar, not constants to trust.

### The steps file: static vs dynamic (recommendation)

- **Shipped game (`game.js`): dynamic import with inline fallback.**
  `const { SURVIVAL_STEPS } = await import('./survival_steps.js').catch(() => ({ SURVIVAL_STEPS: FALLBACK_STEPS }))`
  — with `FALLBACK_STEPS` the current frozen 3-step chain kept inline
  (`:6903` values). A steps 404 then degrades to identical behavior in
  skate *and* survival; only a future divergence between fallback and
  file is a (visible, testable) bug, not a blank game. `initSurvival`
  is already post-town-load/async-friendly (`:7029` neighborhood).
- **Test page (`objectives_test.html`): static import is fine** —
  dev-only surface; a failure there is loud in a desktop console.
- If the boss prefers the spec's plain static import in `game.js`
  anyway: S1 watchdog lands first, and proof scenario 1 below is the
  merge gate. Do not ship the static import without one or the other.

### Cache-stale trio (skew) handling

Watchdog makes skew *visible* (stage-0 fatal + culprit + stamp), it
does not *pair* the set. Pairing belongs to the offline lane, in order:
(1) build stamps — note stamping only the entry `game.js` URL does
**not** stamp its internal relative imports, so either rewrite staged
JS imports in CI or accept stamps on data/GLB only (offline S1) plus
the dynamic-fallback rule above for new sibling modules; (2) the
versioned runtime-cache SW (offline M1) is the only mechanism that
makes `index.html`+graph+data atomic per load — the watchdog stays as
the last resort for a stale shell the SW served. Retry-after-stale
within the cache window may refetch the same copy; the 2nd-failure
copy says so instead of promising a fix.

## Top risks

1. **Graph all-or-nothing × new file.** Every future sibling module
   added by static import is a new way to blank the game (steps is the
   first). Mitigation: watchdog (visibility) + dynamic-with-fallback
   for non-core modules (survival of the failure). Core three/game
   stay static — there is no degraded three.js.
2. **Silent dead title.** Overlay open at `:149` + dead buttons is the
   current failure *appearance*; users report "game doesn't work", not
   "objectives.js 404". Anything that writes only to `#hud-veh` does
   not fix this.
3. **False fatal.** A naive `onerror → banner` fires for the credits
   graph (finding 9), favicon-class noise, and legitimately slow
   phones. Deadline-on-stage + soft/fatal split + auto-clear on late
   success are load-bearing, not polish.
4. **Skew the watchdog can't cure.** New `game.js` + absent steps file
   from per-URL cache expiry/deploy partiality (finding 8). Dynamic
   fallback covers steps specifically; general pairing needs offline
   S1/M1. Retry copy must not overpromise.
5. **Diagnostic opacity.** Safari/phone gives no console and often no
   URL for graph failures; culprit capture is best-effort. Spec copy
   promises stage + (maybe) culprit, never culprit-guaranteed.
   Pre-watchdog cached `index.html` copies have no watchdog at all
   until they expire — deploy-window risk, accepted, bounded by the
   same freshness window.
6. **Watchdog self-harm.** The inline script must never throw (wrap
   body in try/catch, `sessionStorage` guarded); a broken watchdog
   that breaks parse would be worse than none. Keep it ES5-simple,
   matching the existing shim's style (`index.html:234-246`).

## Slice order (smallest shippable first)

- **S1 — Watchdog + banner + stage flags (hours).** `index.html`
  (banner div/CSS, extend shim `:232-247`, capture listener, timers,
  retry) + `game.js` (~4 lines: stage 1 after imports, stage 2 at
  `:7043`, `__rswFatal` in town catch `:7061` and renderer guard
  `:259`). No new files. Gate for everything below.
- **S2 — Steps extraction, safe form (S).** `web/survival_steps.js`
  per stepsmodule §2.1; `game.js` dynamic import + inline frozen
  fallback + clamp tie (`:4312`); test page static import (stepsmodule
  §2.3). Gate: proof scenarios 1 + 9.
- **S3 — Pairing stamps (S, offline S1 scope).** Stamp in staged
  `index.html`/CI output; banner displays the stamp when present.
  Decide staged-JS-rewrite vs data-only stamps explicitly (above).
- **S4 — Versioned SW (M, offline M1).** Runtime cache keyed by build
  stamp; watchdog unchanged, still the stale-shell backstop. No
  `skipWaiting` ambush — update prompt on user tap (offline M1).

## Proof bar (404-injection matrix — none run here, per brief)

Route interception on a phone-feeling profile (throttled network,
phone Safari final; desktop headless supporting only). Pass = banner
stage/copy/timing as stated; **no scenario may present a silent dead
title**.

| # | Injection | Pass iff |
|---|-----------|----------|
| 1 | `survival_steps.js` → 404 (post-S2) | Game boots to playable title; survival uses fallback chain (probe: `__rsw.survivalSteps` equals fallback; objectives work). No fatal banner. (Static-import variant instead: stage-0 fatal banner ≤25 s naming the stage, Retry visible, zero silent taps.) |
| 2 | One existing dep → 404 (e.g. `web/objectives.js` or `web/base.js`) | Stage-0 fatal banner ≤25 s, above title, culprit shown *if* captured; Play taps never silently no-op without the banner on screen. |
| 3 | `web/three.module.js` → 404 | As #2. |
| 4 | `three/addons/loaders/GLTFLoader.js` → 404 | As #2 (transitive addon edge). |
| 5 | `web/game.js` → 404 | As #2 (watchdog is inline; needs no game file). |
| 6 | `web/credits.js` → 404 | **No fatal banner.** Game boots and plays; Credits button alone is dead. (Guards risk 3.) |
| 7 | `town.json` → 404; and separately delayed 30 s | 404: stage-1 fatal "Town didn't load" + Retry. Delay: soft status at 20 s, then **auto-clears** when town lands; no fatal if it arrives before 60 s. |
| 8 | Any dep served syntax-broken / as HTML (MIME failure) | As #2 — route by stage, not by error type. |
| 9 | Skew drill: fresh `game.js`, steps route → 404 (simulates new-shell/stale-graph cache mix) | Identical to #1 pass. Plus: stamp shown in banner (post-S3) matches served shell; two tabs never show different stamps mid-session. |
| 10 | WebGL context creation blocked | Immediate `__rswFatal('webgl',…)` banner "WebGL unavailable…"; stage never reaches 1, deadline must not be the only messenger. |
| 11 | Slow shell: delay all modules 12 s | Soft line at 10 s; banner auto-clears on stage 1/2; **no** fatal, no reload needed. |
| 12 | Retry tap with fault cleared / fault persisting | Cleared: reload boots normal title, banner gone. Persisting: banner returns, 2nd-failure copy mentions possible stale cache; exactly one reload per tap, no loop. |

Suggested ratification before S1 merges: confirm the 10/25 s and
20/60 s numbers against a cold-load timing on the test phone
(offline proof step 1); adjust once, then freeze as constants in the
watchdog.

## Limits of this audit

Static, targeted reads only (index.html, game.js boot/imports/tail,
the three sibling SWARM3 specs); no browser, network, or device run —
banner timing, Safari's exact module-failure event behavior, and the
late-success race are spec'd from platform behavior and must be
confirmed by the proof bar on the phone. Line refs at HEAD `726782d`;
the failures spec's older line numbers differ where game.js has grown.
`web/*_test.html` pages have their own minimal shims and are out of
scope except as stepsmodule §2.3 consumers.
