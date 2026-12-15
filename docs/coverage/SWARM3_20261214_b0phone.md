# SWARM3 2026-12-14 — B0 phone baseline protocol (owner-executable design)

Scope: junction `rogersville-world` only, game HEAD `33ca7a0` verified this
pass (`git log` + `git rev-parse --short HEAD` = `33ca7a0`). CLOUD/LIGHT:
**protocol design only — no browser, no code edits, no phone run.** Parents:
`SWARM3_20261214_bootmarks.md` (≤14-mark allowlist GO, dual endpoints
`T_title`+`T_peds`, B0-instr vs B0-baseline naming ban),
`SWARM3_20261214_bootcost.md` (same-device interleaved A/B, never hardcode
3665-style counts, §3 budget table, §4 gate method),
`SWARM3_20261214_deadlines.md` (10/25 s + 20/60 s provisional **[S]**, P0–P3
ratification checklist), `SWARM3_20261214_diagnostics.md` (pause-panel Copy
diagnostics proposal, ≤4 KB paste, textarea/download fallbacks),
`SWARM3_20261214_offline.md` (no SW/manifest, Pages `max-age=600` assumption,
Safari-tab vs home-screen storage partition). This doc owns only the
**owner-on-phone execution protocol** those lanes assume but never spell out.

## Prerequisites (hard gate — protocol cannot run until both hold)

1. **B0-instr landed + deployed**: bootmarks §Mark spec (14 marks,
   `__rsw.bootTimes.dump()`) in the build the phone loads. At `33ca7a0` grep
   over `web/game.js`+`index.html` finds **0** `performance.mark` calls **[M]**;
   `index.html:232-247` is still the old error→`#hud-veh` shim **[M]**. Until
   S1+B0-instr lands (bootmarks slice order 1/1′), there is nothing to copy.
2. **Diagnostics boot block landed**: the pause-panel Copy diagnostics button
   (diagnostics lane S-slice, proposal **[S]** — grep `clipboard` in
   `web/game.js` = 0 **[M]**) carrying the §Capture format block below,
   including `guardCensus.meta` validity fields. The fields already exist in
   game state at `33ca7a0`: `fcMeta {rectsLoaded, rectsN, rectsSource,
   osmN, bGridN}` frozen at `web/game.js:3465`, published as
   `window.__rsw.guardCensus` at `:3833` **[M]** — the S-slice only has to
   print them.
3. **Boss dispatch message** naming: Pages URL, HEAD short SHA it was built
   from, deploy time. Owner never guesses which build a paste came from
   (diagnostics lane: `build: unknown` until the M-slice stamp lands).

## Verdict: **PROTOCOL READY — owner phone session (~25 min) is the long pole; no baseline, budget, or ≤10% claim exists until it runs**

1. **B0-baseline does not exist [U].** No phone timing of any boot stage has
   ever been recorded (audit below). Every absolute ms budget in bootcost §3
   stays **[T]/provisional** and every deadline stays **[S]** until this
   protocol produces same-device medians. That is the design intent of both
   parent lanes, restated here so the protocol is not quoted as a measurement.
2. **Safari tab only — PWA/home-screen arm is invalid for B0.** No service
   worker, no manifest, no `apple-touch-icon`/`theme-color` at HEAD (grep
   0 hits) **[M]**; iOS keeps a home-screen app's storage separate from the
   Safari tab's, so its cache/saves are a different context entirely
   (offline lane Risk 5). B0 runs in a normal Safari tab (warm arm) or a
   private tab (cold arm). If an installed icon exists on the phone, it is
   simply not used for B0 — never mixed into an arm.
3. **Pages-only, never localhost/LAN.** The phone must load the boss-supplied
   GitHub Pages URL (`.github/workflows/pages.yml` deploys
   `feat/rogersville-skate-world`/`main` pushes, artifact staged from one
   commit **[M]**). Desktop `localhost` numbers are supporting evidence only
   (different origin, cache, storage partition, secure-context clipboard
   behaviour) — bootcost's standing no-SwiftShader-gating rule applies to
   localhost too. **Airplane mode is not a cold arm**: with no SW, an
   airplane load fails by construction (offline Risk 1) **[M]**; toggling
   airplane off/on between runs only adds radio variance. Airplane runs, if
   ever recorded, are a separate failure-mode note, never B0 data.
4. **Two arms, per-arm medians, per-arm gates**: warm (primary — repeat-load
   CPU stages, most repeatable) and cold-private (fresh private tab per run).
   iOS gives the owner no per-tab "purge HTTP cache" switch that spares
   saves, so the cold arm is honestly labelled **cold-private**, never bare
   "cold" — its exact cache-eviction semantics on the owner's iOS version
   are **[U]** and the arm name must carry that.
5. **Validity before arithmetic**: a run counts only if `rectsLoaded=true`
   and `rectsSource='loaded'` with counts boss-recomputed from the served
   bytes (§Validity). A rects-lost run builds a smaller, cheaper town and
   would fake a pass against any endpoint gate (bootcost Risk 2).

## Glossary (6)

| Term | Meaning here |
|---|---|
| B0-baseline | The frozen same-phone measurement set this protocol produces (per-arm medians + raw pastes + recomputed expectations). Distinct from B0-instr (the landed marks). Bare "B0" banned in tables (bootmarks). |
| Arm | One cache condition, always named in full: `warm` (normal Safari tab, reload) or `cold-private` (fresh Safari private tab per run). Arms are never pooled. |
| Valid run | A run passing every §Validity gate. Invalid runs are discarded and retried (bounded), never averaged or compared. |
| Endpoints | `T_title` (shim→`rsw:title`, gated ≤1.10×) and `T_peds` (shim→`rsw:peds-done`, gated ≤1.10×); `T_world` (shim→`rsw:glb-instanced`) reported always. Absent mark = `null`, never 0 (bootmarks). |
| Noise floor | Split-half median spread of the baseline itself (bootcost B−B leg). If warm split-half `T_title`/`T_peds` medians differ by >5%, the harness is invalid — stop, fix environment, re-run; do not freeze. |
| Freeze | Boss publishes per-arm stage budgets derived from B0 medians (endpoint ≤1.10× median; sync stages ≤1.25× or +100 ms, whichever larger — bootcost §3 **[T]**) and archives the raw pastes beside this doc. After freeze, candidates are judged against these numbers only. |

## Current timing-evidence audit (labels [M]/[D]/[S]/[U] only)

| # | Timing / size | Value | Label + source |
|---|---|---|---|
| 1 | Shell `load` event, desktop localhost | 489 ms from nav start | **[M]** perfarm0 (Navigation Timing), stale HEAD `80d325f`, desktop Chromium — supporting only |
| 2 | `window.__rsw` set (renderer constructed) | 516 ms | **[M]** perfarm0; localhost SwiftShader, not a phone stage-1 observation (deadlines lane) |
| 3 | Title playable (`state.mode='title'`) | 2,891 ms | **[M]** perfarm0, 0.25 s poll upper bound (±250 ms); SwiftShader ≠ phone |
| 4 | World visible (GLB + instancing) | 20,609 ms; Δ after title ≈17.7 s | **[M]** perfarm0; localhost transfer ≈0, so Δ is decode+instancing on SwiftShader CPU. Must never be quoted as a phone budget or compared to any town deadline |
| 5 | Payloads on disk at `33ca7a0` | `three.module.js` 1,358,975 B; `game.js` 314,008 B; `town.json` 2,010,306 B; `blender_buildings.json` 193,063 B; `ground.bin` 12,131,682 B; GLB 41,255,320 B | **[M]** `Get-Item`/Python sizes this pass |
| 6 | Served counts at `33ca7a0` | buildings 2,557 records / roads 510 in `town.json`; rects 2,439 in `blender_buildings.json` | **[M]** recomputed over shipped bytes this pass. (Not `osmN`/`bGridN` — those are runtime `buildingBB`/`gridBBs` lengths, `game.js:3465` **[M]**; boss recomputes expectations at gate time, §Validity) |
| 7 | bGrid inserts 3,665 (rects-loaded) vs 2,557 (OSM-only); rGrid 12,109; merge scan 6,236,523; rect filter ≈5.90M compares | at `52dbde2` | **[D]** bootcost §1 arithmetic over then-shipped data. At `33ca7a0` these are **[U]** until boss recomputes from current served bytes — the standing example of why no count is ever hardcoded |
| 8 | Transfer times (shell 1.78 MB, `town.json` 2.01 MB, GLB 41.26 MB at 400 kbps / 1.6 / 5 / 10 / 25 Mbps) | e.g. shell 35.8 s @400k, 8.9 s @1.6M; GLB 825 s @400k, 206 s @1.6M | **[D]** bytes×8÷rate, cold cache, ±20% (deadlines lane table); arithmetic, not observed loads |
| 9 | Watchdog deadlines 10/25 s stage-0, 20/60 s stage-1 armed, 25 s unarmed; 250 ms poll | — | **[S]** spec'd from payload sizes, never measured (deadlines lane). Provisional until its P0–P3 phone checklist runs; B0 Wi-Fi medians feed profile P0 only (§Boss consumption) |
| 10 | Boot marks / `__rswBoot` existence | absent at `33ca7a0` | **[M]** grep this pass: 0 `performance.mark` calls in game code; `performance.now()` only at governor/input/swarm sites (`game.js:2220,4154,4190,5615,6579,6937`) |
| 11 | Pages `Cache-Control: max-age=600` | 10 min freshness | **[S]** corroborated from GitHub community reports, never live-`curl`ed (offline lane proof-bar step 0 still open). Warm-arm <10 min reload timing therefore carries this uncertainty — record actual gap per run (§Protocol) |
| 12 | Any phone stage timing; Safari `performance.mark` behaviour; noise floor; private-tab cache semantics; parse/`buildWorld` CPU on the owner's phone | — | **[U]** no phone run exists; desktop/headless is supporting evidence only (repo rule, bootmarks proof #7) |

## Protocol steps (owner-executable, one sitting ≈25 min)

Boss sends one dispatch message first: **Pages URL + HEAD SHA + deploy time**.
Owner runs exactly what follows; no math on the phone, no editing numbers.

**0. Setup (once)**
1. Charge the phone or plug it in (battery >50% preferred); turn **Low
   Power Mode OFF** (it throttles CPU/network and would poison every arm);
   portrait orientation; close other tabs/apps; stay on the same Wi-Fi for
   the whole session (note only "Wi-Fi" in the header line — no network
   name needed).
2. Open the Pages URL in a **normal Safari tab**. Confirm the town builds
   and title appears (this smoke load is **run 0 — discard it**, it warms
   the phone/JIT and may hit a stale deployed artifact).
3. Between every run: wait ~30 s (thermal spacing), keep the phone on the
   same surface/network. Never toggle airplane mode mid-session.

**1. Warm arm ×7 target (≥5 valid required)** — same normal tab
1. Tap reload. Start timing mentally only to know when title appears — all
   numbers come from the paste, not a stopwatch.
2. When the title screen appears, **wait 30 s on the title screen** (GLB
   and peds legs start at `game.js:7121-7122` right after title; the
   capture must happen after they finish or `T_peds`/`T_world` read null).
3. Enter play, open **pause**, tap **Copy diagnostics**. If the toast says
   copied, paste into the boss thread as its own message with the §Capture
   header line prefixed. If clipboard is denied (private quirks), use the
   on-screen textarea long-press copy instead (diagnostics lane fallback).
4. Check the paste contains a `boot:` block with non-null `T_title` and
   `T_peds`. If `T_peds`/`T_world` is null, wait another 30 s in play,
   re-open pause, copy again — use the **last complete paste** for that
   run, note `recopy=1` in the header. Three recopies max, then label the
   run `incomplete` and move on (boss discards it).
5. Repeat reload→wait→copy for runs 1–7. Reloads back-to-back land inside
   the Pages 10-min freshness window **[S]** — that is the warm arm by
   definition; the boss records the inter-run gaps from paste timestamps.

**2. Cold-private arm ×5 valid required** — fresh private tab per run
1. Open a **new Safari private tab**, load the Pages URL, close the tab
   after capture. Never reuse a private tab for a second run.
2. Same wait-30 s + pause + Copy steps as warm §1.2–1.4.
3. Label every paste `arm=cold-private`. Do **not** clear Website Data to
   force a colder cache — that deletes saves for no protocol gain; the
   arm is private-tab semantics as-is **[U]**, named honestly.

**3. Future candidate A/B (not part of creating B0)** — when a candidate
build exists, alternate strictly `ABABAB…` (baseline, candidate, …) run by
run on the same phone/arm/network, never all-A-then-all-B (bootcost §4).
Each build gets its own tab/URL from the boss; owner labels the arm letter
in the header. `?grid=off`-style toggles measure instrument overhead only,
never a substitute arm.

**Repetition summary**: warm n=7 target / ≥5 valid; cold-private n=5 valid;
invalid runs retried up to 3 per arm, then stop and report to boss (a
systematic invalid = environment bug, not more retries). Owner never
averages, never picks the "best" run — boss computes medians from all
valid pastes.

## Data capture format (one paste per run, unedited)

Owner adds **one header line** above the game's paste (the game cannot know
the arm/run/retry state):

```
B0 arm=warm run=3 net=wifi lowpower=off recopy=0 head=33ca7a0
<game diagnostics paste verbatim below>
```

Expected game-side content (diagnostics lane schema v1 + boot block this
protocol requires; values shown are shape, not predictions):

```
RSW-DIAG rsw-diag/1 2026-12-14 21:40 local
build: <stamp or unknown>
viewport: 390x844 dpr=3.00 orient=portrait coarse=1 touch=5
ua: Mozilla/5.0 (iPhone; CPU iPhone OS …) Safari/…   (≤120 ch)
renderer: pixelRatio=… canvas=… shadows=…
governor: step=… pr=… shadowOff=…
world: rects=2439 merged=yes            # or rects=absent
world: glb=loaded instancing=…          # or glb=fallback
boot: T_title=… T_peds=… T_world=…      # ms since shim; null if absent
bootmarks: rsw:shim=0.0 rsw:graph=… rsw:fetch-start=… rsw:town-ready=…
  rsw:bgrid-done=… rsw:rgrid-done=… rsw:bw-end=… rsw:merge-done=…
  rsw:title=… rsw:glb-start=… rsw:glb-loaded=… rsw:glb-built=…
  rsw:glb-instanced=… rsw:peds-done=…   # all 14; null never 0
bootmeasures: fetch=… bw-to-bgrid=… rgrid=… rgrid-to-bwend=…
  bwend-to-merge=… glb-fetch=… glb-build=… glb-inst=… title-to-peds=…
validity: rectsLoaded=true rectsSource=loaded rectsN=2439 osmN=… bGridN=…
  guardCensus.complete=true
errors: … (≤5 lines, per diagnostics lane; watchdog soft/fatal shown?)
```

Privacy rules carry over verbatim from the diagnostics lane: built only on
tap, local-only, no save contents, no client ID, timestamp to the minute,
in-world coordinates only. Owner inspects the text before pasting (§4.5).
If the boot block is missing from a paste, that build is not B0-instr —
stop and tell the boss; do not improvise numbers from a stopwatch.

## Validity gates (boss applies before any comparison)

A run is **valid** iff every row passes; otherwise discard + retry (bounded):

| Gate | Pass condition | Source |
|---|---|---|
| Rects loaded | `rectsLoaded=true` **and** `rectsSource='loaded'` (`game.js:3465,7080-7081`); `fetch-error`/`timeout`/OSM-only ⇒ invalid. A rects-lost run builds a smaller town (drop of `mergeBlenderCollision`, `:7097`) and fakes a pass | paste `validity:` |
| Counts recomputed | `rectsN` equals `len(rects)` re-derived boss-side from the served `blender_buildings.json` at the run's HEAD; `bGridN`/`osmN` equal the boss driver's recomputation (guardcensus/placementsnap method) from served `town.json`+rects. **Never hardcode 3665 or any count** (bootcost) — HEAD drift voids copied expectations | boss recompute vs paste |
| Marks complete | `rsw:shim/graph/fetch-start/town-ready/title` non-null, in order, non-negative lumps; `T_peds` non-null for any `T_peds` claim (legit-null `T_world` only on GLB error — label run `glb-fallback`, still valid for `T_title`) | paste `bootmarks:` |
| Build identity | All runs in an arm share one HEAD/build fingerprint (stamp, or counts+flags fingerprint until the stamp lands). Mixed-build arm ⇒ split or discard the minority, boss's call recorded | paste header + dispatch |
| No boot fatal | No watchdog fatal fired before title on that run (soft line recorded if it appeared; fatal ⇒ invalid for timing — the run's stages are a failure diagnostic, not a baseline sample) | paste `errors:`/banner note |
| Census intact | `guardCensus.complete=true` (the freeze at `:3833` happened; an incomplete census means the run did not execute the same `buildWorld`) | paste `validity:` |

## How the boss consumes pasted numbers (freeze procedure)

1. **Parse, don't eyeball.** Extract header line + `boot:`/`bootmarks:`/
   `bootmeasures:`/`validity:` per paste into a per-run table (arm, run,
   gaps from timestamps, all marks/measures, validity fields). Raw pastes
   archived verbatim beside this doc — the table is derived, never a
   replacement.
2. **Recompute expectations** from served bytes at each run's HEAD
   (`rectsN`, `osmN`, `bGridN` driver recompute) and apply §Validity.
   Report discard count + reasons per arm; >3 discards/arm with one cause
   = environment bug (network losing the 4 s rects race at `:7079-7081`,
   stale cache pairing, wrong build) — stop and fix the environment, do
   not lower the gate.
3. **Medians per arm, never pooled.** For warm and cold-private separately:
   per-endpoint (`T_title`, `T_peds`, `T_world`) and per-measure median,
   min, max over valid runs. Cold-private medians are reported for fetch
   visibility; the binding regression gate for CPU-stage candidates is the
   **warm arm** (same-arm candidate-vs-baseline thereafter).
4. **Noise floor check.** Split warm valid runs into first-half/second-half
   (runs are timestamp-ordered); if endpoint medians differ by >5%, the
   harness is invalid at this n — collect more warm runs or fix
   environment (thermal, network, Low Power) before freezing anything.
5. **Freeze.** Publish the B0-baseline table: per-arm endpoint medians,
   stage medians, frozen per-stage bars (bootcost §3 **[T]** → frozen:
   endpoints ≤1.10× median; sync stages ≤1.25× or +100 ms whichever
   larger; `T_world` reported-always). From freeze onward, slices
   (ClearGrid CG1/CG2, pedside, placementsnap P0) claim ≤10% **only** via
   same-device interleaved A/B against this table (bootcost §4, bootmarks
   proof #4). A marks-only landing is never quoted as a baseline.
6. **Deadlines stay separate.** B0's Wi-Fi medians are deadlines-profile
   **P0 evidence only**; 10/25/20/60 freeze requires the deadlines lane's
   full P0–P3 checklist (cellular + throttled profiles this protocol does
   not run). If any healthy B0 run's stage time crosses a soft bound, boss
   flags it into that checklist — B0 numbers never silently ratify **[S]**
   constants.

## Top risks

1. **Protocol run before prerequisites land.** No marks + no boot block =
   stopwatch theatre. Mitigation: §Prerequisites dispatch gate; a paste
   without `boot:` aborts the session, boss fixes the build first.
2. **Cache-arm mislabelling.** Fresh tab ≠ cold (HTTP cache survives tabs);
   private tab ≠ guaranteed cacheless **[U]**; the 10-min Pages window
   **[S]** makes "warm" gap-dependent. Mitigation: arms named `warm` /
   `cold-private` only, inter-run gaps recorded, arms never pooled.
3. **Rects race manufactures the result.** Slow fetch loses the 4 s race
   (`:7079-7081`) → cheaper OSM-only town → fake pass. Mitigation:
   `rectsLoaded`/`rectsSource` + recomputed counts gate every run; public
   Wi-Fi congestion is the likeliest cause — re-run on a quiet network.
4. **Thermal/Low-Power drift across runs.** Back-to-back loads heat the
   phone; governor steps pixelRatio under load (confound recorded in the
   paste's `renderer:`/`governor:` lines). Mitigation: 30 s spacing,
   charger, Low Power OFF, run order preserved, noise-floor split-half
   check catches drift before freeze.
5. **Capture too early.** Copying before GLB/peds legs finish yields null
   endpoints read as failures (or worse, as 0). Mitigation: wait-30 s rule
   + recopy rule; `null` semantics are bootmarks' contract, boss discards
   incomplete runs rather than gating on them.
6. **Stale/mixed deploy pairing.** Unversioned URLs + 10-min cache can pair
   old shell with new data (offline Risk 2); before the build stamp lands,
   fingerprint-grade detection only. Mitigation: boss dispatch names HEAD +
   deploy time; validity counts must match recomputation for that HEAD;
   mismatched-count pastes are evidence of skew, labelled as such.
7. **Owner burden quietly degrades data.** 12 captures is the ask; fatigue
   edits headers or merges runs. Mitigation: one paste per run, header is
   one line, minimums (5+5 valid) defined so a short session still freezes
   warm honestly if cold-private is deferred — never the reverse.

## Proof bar (what "B0 baseline exists" requires — all binding)

1. **Archived raw evidence**: every valid run's verbatim paste + owner
   header, warm ≥5 and cold-private ≥5, one arm/build per table row.
2. **Validity**: every counted run passes §Validity, including
   boss-recomputed `rectsN`/`osmN`/`bGridN` from served bytes at that
   HEAD — no hardcoded count (3665 included) anywhere in the table.
3. **Noise floor**: warm split-half endpoint medians within ±5%; raw
   per-run table published beside medians so the spread is auditable.
4. **Frozen bars**: per-arm endpoint medians + per-stage medians published;
   §3-style bars marked frozen-with-date+HEAD. Until this row closes, no
   ≤10% claim by any slice, and deadlines 10/25/20/60 remain **[S]**.
5. **Negative control** (boots the gate, bootcost/bootmarks): a throwaway
   build with a ~300 ms busy-loop in the bGrid fill must FAIL against the
   frozen bars with `bw-to-bgrid` localized, run interleaved same-arm.
   Control tree discarded, uncommitted. A gate passing it proves nothing.
6. **No desktop gating**: localhost/SwiftShader numbers (audit rows 1–4)
   may appear as supporting/context rows, labelled **[M]**-desktop, never
   in a verdict. The freeze cites only same-phone pastes.

## Limits of this audit

Static reads only at `33ca7a0` (boot tail `:7053-7128`, `fcMeta`
`:3465`/`:3833`, `index.html:232-285`, `pages.yml`) + parent-lane specs +
file sizes/counts recomputed this pass; no browser, network, or phone
run. Private-tab and Pages-600s cache semantics are **[U]/[S]** as
labelled and are themselves measured only by running this protocol.
Diff snippets: none — B0-instr and the diagnostics boot block are
prerequisite slices owned by their lanes (bootmarks §Shim, diagnostics
§5-S); this doc specifies what the owner does once they land.
