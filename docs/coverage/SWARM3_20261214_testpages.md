# SWARM3 2026-12-14 — Synthetic test-page revival design (`*_test.html`)

Scope: design only, no browser run, no code edits. Verified at junction HEAD
`93fc92e` (branch `feat/rogersville-skate-world` implied by `pages.yml:5`):
all 7 tracked `web/*_test.html` pages, their target modules
(`instancing/base/scavenge/entrance/daynight/objectives/survival_hud.js`),
`web/game.js` call sites, `.github/workflows/{pages,town-data}.yml`,
`tests/` (11 pytest files), `pyproject.toml:6-8`, prior lanes
`SWARM3_20261214_insttest.md` (A4), `SWARM3_20261214_ci.md:105-106`,
`SWARM2_20261214_qasuite.md:3-13`, `PLAYTHROUGH_AUDIT.md:4-6`.
**[C]** code-evident at HEAD unless noted.

## Verdict

**GO for a committed sequential headless runner (slice S, §5) — NO-GO for
claiming any page "covers" its module until slice M.** Today exactly 2 of 7
pages produce a machine-readable verdict in-page (`instancing_test`,
`survival_hud_test`); 4 produce honest statistics/DOM but assert nothing
(`entrance`, `daynight`, `scavenge`, `objectives`); 1 asserts only on its
*second* load (`base_test` persistence). Nothing executes any of them: no
workflow, no pytest, no `tools/` consumer (grep: only self-references and
later swarm *docs*), while `pages.yml:33` ships the whole `web/` tree —
test pages included — to the public Pages site unexecuted
(`SWARM3_20261214_ci.md:105`). The pages have already rotted in at least
four verifiable places (§2, objectives steps, HUD count, base draw-call
budget, instancing opts). The good news: 6 of 7 already expose a
`window.__*` hook clearly built for a headless driver
(`__instancingTest`, `__baseTest`, `__scavTest`, `__entranceTest`,
`__daynight`, `__testSay`), and the proven local pattern (one
`ThreadingHTTPServer` on repo root + Playwright Chromium/SwiftShader,
killed in `finally`, `PLAYTHROUGH_AUDIT.md:4-6`) needs no new invention —
it was only ever ephemeral `%TEMP%` (`SWARM2_20261214_qasuite.md:6-12`).

## Glossary (6)

- **Synthetic page** — a `web/*_test.html` that builds its own tiny scene/DOM
  around one module; it never loads `town.json`, the GLB, or `game.js`, so
  it can prove module behaviour but never game integration.
- **Hook** — the `window.__*` object a page publishes for an external driver
  (e.g. `__baseTest` `base_test.html:262`); the only contract a runner may
  depend on.
- **Fresh context** — one isolated Playwright `BrowserContext` per page, so
  `localStorage` (notably the shared `rsw.base.v1`) cannot leak between
  pages or into a real save on the same origin.
- **Verdict** — a page's pass/fail evidence: in-page assertion text, DOM
  state (`#check.ok`), or hook fields; the runner must never infer PASS
  from "page loaded without throwing" alone.
- **Drift** — page copy/coords/budgets ≠ shipped module/`game.js` at HEAD;
  undetectable while nothing runs the page.
- **Evidence screenshot** — a PNG saved for a human; explicitly *not* a
  gate (cross-machine SwiftShader pixels are not reproducible, §4 R3).

## 1. How every page is invoked today

All pages are ES modules behind an importmap to `./three.module.js`
(e.g. `instancing_test.html:65-74`, `base_test.html:26-52`), so `file://`
cannot work. Correct manual invocation at HEAD — undocumented in README —
is:

```
python -m http.server <port>        # from repo ROOT, not from web/
open http://127.0.0.1:<port>/web/<page>.html
```

Repo-root serving is load-bearing only for `base_test.html`: `base.js:600-611`
fetches `../data/game/base_sites.json` + `base_pieces.json` relative to
`import.meta.url`, i.e. `/data/game/...` — serving `web/` alone 404s it.
The other six are self-contained under `/web/`. On the deployed site the
same pages are reachable at `/web/*_test.html` (`pages.yml:32-35` stages
`index.html`, whole `web/`, and `data/game/*.json`).

## 2. Page-by-page audit

| Page (lines) | Module under test | Asserts today (file:line) | Machine hook today | Drift vs HEAD `93fc92e` |
|---|---|---|---|---|
| `instancing_test.html` (255) | `instancing.js` | Real assertions: `diff===0` pixel-identity (`:151-175,203-211`), `callDrop>0` (`:206-211`), restore `ok && calls===baseline && diff===0` on manual Restore click (`:224-239`). Auto-runs once on load (`:245-252`); Restore does **not** auto-run. | `window.__instancingTest{baseline,after,result,diff,scene}` (`:220`), `.restored{calls,diff}` after Restore (`:237`) | Calls `instanceRepeatedMeshes(scene)` with **no opts** (`:195`) = legacy global grouping; shipped default is `{cellSize:150,denseCellSize:100,denseMinCount:300}` (`game.js:2333,2372-2375`) — cell/dense/tile bucketing (`instancing.js:108-163`) untested. Signature table only shows `signatures.slice(0,10)` (`instancing.js:241`) of 12 sigs (`:104-116`). API otherwise exact: page reads `s.key/count/triangles` (`:214-215`) = agg shape (`instancing.js:174,177-178`). |
| `base_test.html` (286) | `base.js` | **One conditional assert:** persistence PASS/FAIL text comparing reload-restored `serialize()` to a prior-load expectation (`:245-256`); first-ever load prints "no prior layout recorded" (`:250`) — never PASS. Everything else is manual: palette/rotate/remove/reset buttons (`:34-43,166-172`), synthetic-slope + player toggles (`:41-42,173-181`). Stats DOM shows pieces/draw-calls/ghost/site (`:131-140`), asserts none of them. | `window.__baseTest{base,sampleGround,setSlope,setPlayer,sceneToClient,renderer}` (`:262-273`) — explicitly "for automated tests" (`:261`) | Hardcodes `SITE_C {2180,-2650}` (`:54`) = `sites[0]` placeholder centre in `data/game/base_sites.json`; `base.js` is now multi-site (`listSites/selectSite`, `:660-671`) and the page silently tests site[0] only. Draw-call budget: module comment is intact+rubble **≤10** (`base.js:690-692`); page displays `getDrawCalls()` (`:135`) but asserts nothing (the old ≤5 claim survives only in `storyboard.html:157`). **Storage hazard:** page passes real `localStorage` with no `storageKey` override (`:141`) → binds the game's `rsw.base.v1` (`base.js:17,219`); QA on the same origin can clobber a real save (also `SWARM3_20261214_saves.md:55`). |
| `scavenge_test.html` (207) | `scavenge.js` | **One assert-shaped line:** `say(nodes.length ? '' : 'planRouteNodes returned no nodes')` (`:113`). Search/save/load/reset are manual WASD + hold-E + buttons (`:32,146-160`); the saved blob is a closure variable (`:147`), invisible externally. Stats/inventory DOM refresh only (`:162-168`). | `window.__scavTest{scene,camera,renderer,scav,nodes,player,marker,buildings}` (`:202`, comment "Exposed for the headless check" `:201`); setting `__scavTest.freeze` stops the follow-camera (`:186-189`) | Synthetic fixture (9 fake buildings, route `[0,0]→[360,0]`, `max:9, spacing:35`, `:98-112`) vs shipped route (`game.js:6872-6878`: town buildings, `[1500,-2420]→[2280,-2665]`, `max:10, spacing:55`). Prompt text matches module (`'Search the '+kind` `scavenge.js:279-280`); inventory keys dynamic (`scavenge.js:41` incl. `wood`) so page display (`:166-167`) tracks. |
| `entrance_test.html` (188) | `entrance.js` | **No assertions.** Only an error banner (`fail()` `:39-44`) and a `console.log` of spawn/colliders/draw-calls (`:115`). Stats line reports counts (`:158-169`), asserts none. Drag-yaw manual look (`:135-141`). | `__entranceTest{drawCalls,entranceCalls,colliders,spawn}` refreshed every 30 frames (`:163-182`), `__renderOnce()` (`:176`, comment `:171-172` headless-RAF workaround), `__scene/__camera/__THREE/__entranceGroup` (`:119-122`) | Imports `ENTRANCE` (`:35`) and never uses it (sole occurrence) — eye/target are hardcoded (`:59,143`) instead of deriving from `ENTRANCE{x:1500,y:-2405,h:1.885}` (`entrance.js:16-19`). Returned shape matches module (`entrance.js:282-287`). Road ribbon points hardcoded (`:87`). |
| `daynight_test.html` (202) | `daynight.js` | **No assertions.** Slider/preset buttons drive `setProgress` (`:30-37,173-182`); readout shows phase/progress/sun/hemi/exposure/calls (`:162-171`). | `window.__daynight` (`:160`) = module return `{setProgress,getProgress,getPhase,getIcon,update,apply,list,_keys}` (`daynight.js:160-170`) | Per-frame `dayNight.update(dt,0,0)` (`:192`) pins sun-follow at origin; shipped call passes the player (`game.js:6471` `update(dt,player.x,player.y)`, module sig `daynight.js:138-148`). Preset buttons `0/.25/.5/.75/1` still match `PRESETS` (`daynight.js:15-48`). Page builds its own sun/hemi/sky — by design, not the shipped scene. |
| `objectives_test.html` (258) | `objectives.js` | **No assertions, no hook.** Chain advances visually via `onUpdate` (`:115-131`), completion text (`:123`), distance in DOM. Manual WASD or click-to-teleport (`:36-37,52,243-251`). Dead helper `stepAt()` defined (`:145-151`), never called. | **None.** No `window.__*` anywhere in the page. | **Concrete drift:** page `STEPS` (`:60-64`) ≠ shipped `SURVIVAL_STEPS` (`game.js:6854-6864`) on every step — sign `(1560,-2422,r22,"Leave…")` vs `(1536,-2430,r16,"Pass…")`; strip `(2250,-2680,r35)` vs `(2255,-2655,r45)`; hall text/`y:-2540,r26` vs `"…: Town Hall",y:-2568,r24`. Module API itself matches (`onUpdate{step,index,total,distance}` `objectives.js:38-46` = page `:115`). |
| `survival_hud_test.html` (266) | `survival_hud.js` | **14 real DOM assertions** in a try/catch self-check: root exists, `show/hide/isVisible`, `setDay→'DAY 7'`, `setClock(240)→'4:00'`, `setPhase→'Dusk'`, health/stamina bar widths, `setHaul`, `setObjective`, `prompt`, `intro` + 2 lines (`:217-241`); verdict to `#check.ok/.bad` (`:119-126,259-263`), errors to `#err` (`:94-108`). Buttons for destroy/recreate/toast etc. (`:59-88,190-206`) are manual, unasserted. | DOM only: `#check` class/text (`:92,259`), `#err`; early classic script publishes `window.__testSay` (`:106`). No result object. `?clean=1` hides controls (`:131-133`) — screenshot mode. | **Stale count:** success text claims "18 API assertions" (`:259`); the file contains 14 `assert(...)` calls (+1 definition). Haul fixture uses 4 keys (`:150,229`) while module ships 6 (`scrap/food/water/meds/fuel/parts`, `survival_hud.js:270-271`) — passes only because scrap is still `.sh-v[0]` (`:230`); brittle ordering assumption. Phase list hardcoded (`:147`) still matches `PHASES` (`survival_hud.js:25-31`). |

Net: 2 pages assert in-page (instancing, survival_hud), 1 asserts across a
reload (base), 4 assert nothing (scavenge beyond non-empty nodes).
Zero in-repo/external consumers for any hook (grep over the junction:
self-references only; `SWARM3_20261214_insttest.md:50` A4 says the same
for instancing). Ephemeral `%TEMP%` harnesses *did* drive the real game
(`qasuite_run.py` `SWARM2_20261214_qasuite.md:6-13`) but never these pages
as a suite, and are not committed.

## 3. Runner design spec (candidate, slice S)

One committed file: **`tools/run_testpages.py`** (Python stdlib +
Playwright-python, matching the two proven ephemeral harnesses;
`pyproject.toml:6-8` stays pytest-only — the browser lane is separate).

### 3.1 Transport & execution model

- **One server for the whole run:** `ThreadingHTTPServer(("127.0.0.1", 0),
  handler)` rooted at the **repo root** (required by `base_test.html`,
  §1), started before the first page, killed in `finally`, ephemeral port
  read back from `server_address` — never a hardcoded port to collide
  with parallel lanes (pattern: `SWARM2_20261214_qasuite.md:5-6`).
- **One browser, sequential pages, fresh context per page.** Parallel
  pages would race WebGL contexts and RAM on SwiftShader; fresh contexts
  give each page a clean `localStorage` (the base-page hazard, §2) while
  *within* a page a bare `page.reload()` must preserve storage — that is
  exactly the base persistence check. No `add_init_script` anywhere
  (house rule, `SWARM2_20261214_qasuite.md:9-12`); seed only via
  post-load `evaluate`.
- **Chromium flags:** `--use-angle=swiftshader
  --enable-unsafe-swiftshader` (proven `PLAYTHROUGH_AUDIT.md:5`), headless
  new mode, viewport fixed at 800×600 (pages are desktop harnesses;
  `survival_hud_test.html:131` `?clean=1` for its screenshot).
- **Waits are polls on hooks, never sleeps:** `page.wait_for_function`
  on each page's readiness predicate (§3.3), timeout 30 s/page; collect
  `console`/`pageerror`/`requestfailed`/HTTP≥400 on every page — any hit
  fails that page regardless of its verdict text.
- **Screenshots are evidence, not gates:** save `shots/testpages/<page>.png`
  into the run dir; assert only non-blank variance if at all (R3).

### 3.2 Output contract

Stdout: one line per page (`PASS web/instancing_test.html (0.8s)`) plus a
final summary. Machine file (default `testpages_results.json` in CWD or
`--out`): 

```json
{ "head": "93fc92e", "started": "<iso>", "duration_s": 0.0,
  "server": "127.0.0.1:<port>",
  "pages": [ { "name": "instancing_test.html", "url": "/web/instancing_test.html",
               "status": "pass|fail|timeout",
               "duration_ms": 0, "console_errors": ["..."],
               "checks": [ {"name": "pixel_diff_0", "pass": true, "detail": "diff=0"} ],
               "screenshot": "shots/testpages/instancing_test.png" } ],
  "summary": {"pass": 7, "fail": 0} }
```

Exit code `0` iff every page `pass`; `1` on any fail/timeout/console-error;
`2` on harness errors (server didn’t start, browser missing). HEAD recorded
via `git rev-parse --short HEAD` when available, else `"unknown"` — never
fabricated.

### 3.3 Per-page driver spec (existing hooks only; slice S changes no page)

| Page | Readiness predicate | Runner-driven checks (via `evaluate`/DOM, no page edits) |
|---|---|---|
| instancing | `window.__instancingTest?.after` | `diff===0`; `after.calls<baseline.calls`; `result.before===800`; then **click `#restore`** (auto-run never restores, `:245-252`) → `.restored.diff===0 && restored.calls===baseline.calls`. |
| survival_hud | `#check` text ≠ "Self-check pending…" | `#check.className==="ok"`; `#err` hidden; click `#destroy` → `#rsw-survival-hud` gone; click `#recreate` → root back + `sh-on`. (Count claim at `:259` not trusted — R2.) |
| base | `window.__baseTest?.base && base.isLoaded()` (after `ready`) | `listTypes().length===8` (builders in `base_pieces.json`); place one piece at site centre via `base.setGhostType/tryPlaceAt` + `sceneToClient` aim; assert `getPieceCount()>=1`; **bare `page.reload()`** → `#shi` contains `PASS` (`:251-253`) and serialized piece set identical. Fresh context ⇒ starting storage empty, defined behaviour. |
| scavenge | `window.__scavTest?.scav` | `nodes.length>0`; set `__scavTest.freeze=true`, teleport exposed `player` to `nodes[0]`, `scav.update(2,player,true)` (channel is 1.2 s, `scavenge.js:352`) → inventory sum >0; second `update` at same node → sum unchanged (emptied); `serialize→reset→load` round-trip deep-equals. |
| entrance | `window.__entranceTest` after `__renderOnce()` | call `__renderOnce()` (RAF may be throttled headless, `:171-176`); `colliders.length>0`; `spawn` deep-equals `{x:1500,y:-2405,h:1.885}` (`entrance.js:16-19,285`); `entranceCalls>0`; `#err` hidden. |
| daynight | `window.__daynight` | for each `p∈{0,.25,.5,.75,1}`: `setProgress(p)` → `getPhase()` ∈ `[Dawn,Noon,Golden,Dusk,Night]` and sun/hemi/exposure equal `_keys` preset values (`daynight.js:169`); `update(0,100,-100)` moves `sun.position` to `(100+offset.x, offset.y, 100+offset.z)` per `daynight.js:139-140`. |
| objectives | `#objective` text ≠ "Loading…" | **No hook exists.** Drive the shipped UI: dispatch `pointerdown` on `#map` at each step's screen point (runner re-derives `toWorld/toScreen` from the page's own `STEPS`+bounds math `:81-108` — flagged R2) inside its radius → `#objective` advances per step → final `"All objectives complete"` (`:123`). Keyboard driving deliberately rejected (slow/flaky under SwiftShader). |

### 3.4 CI placement

New workflow **`.github/workflows/testpages.yml`** (do not bolt onto
`town-data.yml` — it is a `contents:write` generator-commit lane with no
browser deps — and do not gate `pages.yml` deploy on day one):

1. **Phase 1 (slice S):** `workflow_dispatch` + `push` with `paths:
   [web/**, tools/run_testpages.py, .github/workflows/testpages.yml]`.
   Job: `actions/setup-python` → `pip install playwright==<pinned>` →
   `playwright install --with-deps chromium` → `python
   tools/run_testpages.py --out testpages_results.json` →
   `actions/upload-artifact` (JSON + screenshots) → `timeout-minutes: 10`.
   Non-required; its job is calibration (SwiftShader/CI-Chromium drift).
2. **Phase 2 (slice M):** add `pull_request` trigger on the same paths and
   make it a required check once two consecutive clean dispatches exist.
3. **Phase 3 (only if requested):** `pages.yml` `build` job `needs` the
   testpages job before `upload-pages-artifact` (`pages.yml:71-74`), so a
   red page cannot deploy. Until then Pages keeps shipping the pages
   unexecuted — stated, not hidden.

Local invocation mirrors CI: `python tools/run_testpages.py [--only
instancing,base]`. Playwright is **not** a repo dependency today (no
`package.json`; `pyproject.toml` declares none) — the workflow pins and
installs it; locally it already exists (proven ephemeral harnesses).

## 4. Top risks

1. **False confidence from load-only PASS.** 4 pages assert nothing; a
   naive "no console error = pass" runner would certify entrance colliders,
   day/night presets, scavenge loot, and the objective chain while testing
   none of them. Mitigation is §3.3's explicit checks + slice M's in-page
   `__testResult` — until M, the report must label those pages
   `runner-asserted`, not `page-asserted`.
2. **Runner-side expectations drift exactly like the pages did.** §3.3
   re-derives objectives screen coords and entrance spawn from copies of
   page/module constants; the HUD "18 assertions" (`:259` vs 14 actual)
   shows even in-page text rots. Mitigation (M): pages publish
   `window.__testResult={pass,checks:[{name,pass,detail}]}` computed from
   *their own* constants; the runner only transports it. Objectives needs
   a hook (`__objectivesTest{objectives,player,STEPS}`) — today it has none.
3. **WebGL/SwiftShader non-determinism across machines.** The instancing
   pixel gate is same-page/same-browser before-vs-after (`:151-175`) and
   is the one robust pixel check; any cross-machine golden screenshot
   will flake. Screenshots stay evidence-only (§3.1); CI-Chromium version
   skew is why Phase 1 is non-required.
4. **`localStorage` contamination (real user risk, not just test hygiene).**
   `base_test.html:141` binds the game's `rsw.base.v1` on the same origin,
   and the page is publicly deployed (`pages.yml:33`). A visitor opening
   `/web/base_test.html` on the Pages origin can clobber their game save.
   Slice M fixes with a test-only `storageKey` (`base.js:219` already
   supports it) — until then the runner's fresh contexts contain the
   blast radius locally only.
5. **Headless RAF throttling.** `base/scavenge/daynight/objectives` loops
   are RAF-driven (`base_test.html:276-283`, `scavenge_test.html:171-194`,
   `daynight_test.html:188-199`, `objectives_test.html:217-235`);
   entrance already works around it (`:171-176`). §3.3 therefore polls
   hooks and drives APIs via `evaluate` instead of waiting N frames;
   remaining risk is a page whose *readiness* itself needs a frame —
   entrance's 30-frame `report()` refresh (`:182`) is the known case,
   handled by calling `__renderOnce()` first.
6. **Unpinned browser dependency cost.** Playwright+Chromium in CI is a
   ~150 MB download and a supply-chain surface the repo has never carried
   (all current actions are floating majors too — `SWARM3_20261214_ci.md:84`).
   Pin the Python package; accept one-job-per-run cost (pages are
   GLB-free, target <2 min wall excluding install).

## 5. Slices

| Slice | Size | Content | Gate |
|---|---|---|---|
| **S — runner only** | M (one file + one workflow) | `tools/run_testpages.py` per §3 (one root server, sequential fresh contexts, hook polls, console collectors, JSON, exit codes, screenshots-as-evidence); `.github/workflows/testpages.yml` Phase 1 (dispatch + path-push, artifact upload). **Zero page edits.** | Proof bar §6.1–6.3 on a clean tree; negative controls §6.4 fail loud. |
| **M — in-page verdicts + drift fixes** | M | Additive `window.__testResult` on all 7 pages (runner prefers it when present); objectives hook + `STEPS` re-synced to `game.js:6854-6864` (or generated from it); survival_hud count computed from the assert list, haul fixture covering all 6 keys by name not index; base page passes test-only `storageKey`; instancing page gains a second pass with shipped `{cellSize,denseCellSize,denseMinCount}` opts; CI Phase 2 (PR-required). | Proof bar §6.5; pages assert with their own constants. |
| **L — golden/phone lanes (optional)** | L | Screenshot-diff gates only where same-machine determinism holds; a *separate* `index.html` load-gate lane (the `PLAYTHROUGH_AUDIT.md:8-10` pattern) in the same runner file but a distinct page list — never conflated with synthetic-page verdicts; manual phone spot-check remains the acceptance device for anything visual (`SWARM3_20261214_ci.md:224-226`). | Explicit user request; not implied by S/M green. |

Deliberately out of scope: converting pages to a JS test framework
(no `package.json` exists; the pages *are* the fixtures), running the
game GLB through these pages, and touching `tests/` pytest lane beyond
optionally (M) a static tripwire asserting the 7 filenames match the
runner manifest.

## 6. Proof bar (specified, NOT run in this lane — cloud/light brief)

1. **Clean-tree run:** `python tools/run_testpages.py` at HEAD exits 0,
   JSON shows 7/7 `pass`, zero `console_errors` across all pages, HEAD
   recorded = checkout HEAD, server port free at exit, browser closed in
   `finally` (pattern `SWARM2_20261214_qasuite.md:5-6,12-13`).
2. **Determinism:** two consecutive runs give identical per-page statuses
   (durations may vary); instancing `diff===0` on both.
3. **Isolation:** seeding `rsw.base.v1` with a sentinel in the base
   page's context survives the scavenge/entrance pages untouched
   (fresh-context proof); within the base page, plant→bare-reload→`PASS`
   (§3.3) reproduces.
4. **Negative controls (each must FAIL its page, exit 1, JSON named):**
   (a) scratch-copy `instancing.js` perturbing one instance matrix →
   instancing pixel/`restored` check fails; (b) `survival_hud.js`
   `setDay` writing wrong text → `#check.bad`; (c) delete
   `data/game/base_pieces.json` in scratch → base page `ready===false`
   path, not a hang; (d) break an import in `entrance.js` → pageerror
   captured, page `fail` (not runner crash).
5. **Slice-M bar:** with `__testResult` present, the runner reports the
   page's own checks verbatim; deliberately re-drifting objectives
   `STEPS` copy vs `game.js` is caught by the sync check, and the HUD
   success text equals the real assert count.
6. **CI bar:** Phase-1 dispatch on a clean tree is green, artifact JSON
   attached to the run, wall time (excluding browser install) <2 min;
   a red dispatch blocks nothing until Phase 2 is explicitly promoted.

Skipped / not checked: no page was executed in this lane (design only,
per brief); no Playwright availability was assumed beyond the proven
ephemeral harnesses cited; `objectives_test` screen-coord re-derivation
in §3.3 is specified, not exercised; whether CI Ubuntu SwiftShader
supports `--enable-unsafe-swiftshader` identically to the local
ephemeral harnesses is a Phase-1 calibration item, flagged not asserted.
