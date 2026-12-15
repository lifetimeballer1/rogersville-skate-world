# SWARM3 rectsgate — RECTS-RACE VALIDITY GATE implementation spec (2026-12-14)

Scope: junction `rogersville-world` only. **Spec only: no code edits, no
browser run; all snippets are proposed diffs, NOT applied.** HEAD verified
`726782d` (git, junction) at pass start. Parent lanes:
`SWARM3_20261214_guardcensus.md` (S0 census harness; its §3.2 validity gate
is driver-side only), `SWARM3_20261214_loadflow.md` (readiness honesty;
its trap #5 is this same race seen from the player side). This doc designs
the **in-page** counterpart: the game itself detects a lost rects race at
build time, reloads once, and — if it loses again — proceeds degraded with
an honest on-screen notice instead of silently playing the OSM-only town.
Offline re-verified this pass over committed data: `rectsN=2439`,
`osmN=2557`, kept-OSM 1226 → predicted merged `bGridN=3665` (replicating
`web/game.js:3421-3438` in Python, same result as guardcensus §3.2).

## Verdict

**Put the gate inside `buildWorld`, immediately after the `bGrid` fill
(`web/game.js:3438`) — the single point where both counts already exist —
with reload-once semantics and a degraded-proceed fallback; expose counts
on `window.__rsw` from the fetch start onward.** Three facts force the
placement: (1) at `:3438` the gate is free — `rects.length` is O(1) and
`gridBBs.length` is the already-built merged-set array, zero extra scans;
a boot-side gate before `buildWorld` (`:7017-7020`) can check `rectsN`
only, and checking `bGridN` there means duplicating the `:3434-3435`
kept-OSM filter (O(2557×2439) worst case) a second time. (2) `:3438` is
the last line before every consumer of the set — `findDowntown(bGrid)`
(`:3448`, spawn anchor), starter extras (`:3512`), generic loop (`:3737`),
frontage loop (`:3791`), and boot's `mergeBlenderCollision(rects)`
(`:7032`) — so an abort there wastes no placement work and leaves no
half-placed town; ground mesh (`:3396`) and `town.*` assignments
(`:3399-3411`) already done are discarded by the reload anyway.
(3) Reload is the *only* recovery: `buildWorld` is called exactly once
per page load (`:3356` def, `:7020` sole call — verified), so a lost race
is frozen for the session; "wait longer in-page" cannot fix a finished
build (guardcensus §Verdict). Second failure must NOT loop: proceed
OSM-only (the pre-rects playable fallback) with the degradation visible
in the title panel — measurement validity and game degradation are
separate contracts (Risks R5, §Gate spec).

## Glossary (6)

| Term | Meaning here |
|---|---|
| Rects race | `Promise.race([blenderRectsP, 4 s → null])` at `web/game.js:7015-7016`; losing it (or `file://`, or fetch error `:6996`) yields `rects=null` for the whole load. |
| Valid load | `rects` present with `rectsN=2439` **and** merged `bGridN=3665` (both recomputed offline per data generation, §Gate spec). Anything else is invalid for measurement, whatever the game does next. |
| Degraded load | Invalid load that has used its one reload (or cannot reload): game proceeds on the OSM-only set, title panel says so, `__rsw.rectsGate.status='degraded'`. Playable, never census-valid. |
| Gate point | `web/game.js:3438`, immediately after `for (const bb of gridBBs) bGrid.add(…)`; shared with guardcensus S0's `fcMeta` stash (§3.1b there). |
| Reload-once marker | `sessionStorage['rsw.rectsRetry']='1'` **or** `?rectsRetry=1` in the URL (either counts as tried) — belt-and-braces so Safari private mode / storage denial cannot loop (§Reload semantics). |
| Census freeze | Guardcensus §3.1d: `__rsw.guardCensus={complete:true,…}` written at `buildWorld` end (`:3803` return). The gate abort path must never let a `complete:true` freeze happen on an invalid build (§Probe exposure). |

## Load-flow audit (HEAD `726782d`, `web/game.js` unless named)

| Step | Where | Gate-relevant fact |
|---|---|---|
| 0. Title overlay paints `open`, buttons look live; `#hud-veh` "Loading town…" sits *behind* it (`index.html:130,149-156`; overlay z-index 8, `index.html:73-78`) | parse | Player sees a ready-looking panel throughout the wait. No status element exists inside the panel today. |
| 1. Module eval; `window.__rsw={renderer,scene,camera}` (`:271`); `state.mode='loading'` (`:107-108`); element refs incl. `titleBest` (`:36,44`) | eval | Earliest probe home; `__rsw` recreated on every reload. |
| 2. `hudVeh='Building the town…'` (`:6989`) — behind overlay, and `updateHud` rewrites `hudVeh` per frame once the loop runs (`:5515`) | boot tail | Any gate text routed to `hudVeh` is invisible then clobbered (loadflow trap #3). Gate needs its own panel element. |
| 3. Rects + ground fetches start in parallel; rects chain `.catch→null` (`:6994-6996`, throws on HTTP error `:6995` then swallows) | `:6994-7009` | Fetch-error, HTTP-error and timeout all collapse to `null` downstream — gate needs the `rectsSource` tag (§Gate spec) to distinguish "served wrong" from "never arrived". |
| 4. `town.json` fetch; **timer starts only after town arrives**: `.then(data => Promise.all([data, Promise.race([blenderRectsP, 4000ms→null])]))` (`:7011-7016`) | race | Effective rects budget = town-fetch time + 4 s (fetches run parallel from step 3). Still losable on slow/contended links and always lost on `file://`. |
| 5. `rects = rectsData?.rects ?? null`; `buildWorld(data, rects)` (`:7017-7020`) | handoff | Sole `buildWorld` call site. Return value currently ignored — gate sentinel hooks here. |
| 6. Inside `buildWorld`: `town.buildingBB` OSM set (`:3402-3411`); `bGrid` fill — rects present: kept-OSM filter + rectBBs (`:3421-3438`), absent: OSM as-is (`:3420`) | gate point | **The gate site.** `gridBBs.length` is `bGridN` (3665 valid / 2557 OSM-only); `rects?.length` is `rectsN`. |
| 7. Consumers: `findDowntown(bGrid)` anchor (`:3448`, comment `:3413-3418` warns OSM-only picks a spawn 490 m south), starter extras (`:3512`), generic guard 11 m (`:3737`), frontage guard 9 m (`:3791`) | build body | All downstream of `:3438`; aborting at the gate point prevents every wrong-set placement in one cut. |
| 8. Boot continues: `initSurvival()`, `initBase()`, `if (rects) mergeBlenderCollision(rects)` (mutates `town.buildingBB`, `:7032`, `:2325-2330`), `placePlayer()`, `state.mode='title'` (`:7043`), rAF starts (`:7058`) | `:7029-7059` | Gate-abort must short-circuit before `:7029`; sentinel return checked at `:7020`. |
| 9. Play gate: `startRun` silently returns while `loading` (`:5827-5828`) | play | Title buttons are dead taps during the whole wait today (loadflow trap #1) — gate spec adds panel text; disabling buttons stays the loadflow S-slice's job (non-goal here). |

## Gate spec (proposed diffs, NOT applied)

### Constants + source tag (boot tail, beside `:6994`)

```js
// Validity counts for the committed data generation; recompute both when
// town.json or web/blender_buildings.json regenerates (guardcensus §3.2).
const EXPECTED_RECTS_N = 2439, EXPECTED_BGRID_N = 3665;
let rectsSource = 'timeout'; // snapshot at gate time; a late fetch may flip it after
const blenderRectsP = fetch('web/blender_buildings.json')
  .then(r => { if (!r.ok) throw new Error('HTTP ' + r.status); return r.json(); })
  .then(j => { rectsSource = 'loaded'; return j; })
  .catch(() => { rectsSource = 'fetch-error'; return null; });
```

And at fetch start (`:6994`, before the fetch): expose pending state +
honest panel text (see §User-visible state):

```js
window.__rsw.rectsLoaded = 0;
window.__rsw.rectsGate = { status: 'pending', rectsLoaded: false, rectsSource,
  rectsN: 0, expectedRectsN: EXPECTED_RECTS_N, osmN: 0,
  bGridN: 0, expectedBGridN: EXPECTED_BGRID_N };
```

### Gate block (inside `buildWorld`, immediately after `:3438`)

```js
for (const bb of gridBBs) bGrid.add((bb[0] + bb[1]) / 2, (bb[2] + bb[3]) / 2, bb);
// Rects-race validity gate: counts already computed above — zero extra scans.
const gateN = rects ? rects.length : 0;
const gateOk = gateN === EXPECTED_RECTS_N && gridBBs.length === EXPECTED_BGRID_N;
window.__rsw.rectsLoaded = gateN;
Object.assign(window.__rsw.rectsGate, { rectsLoaded: !!rects, rectsSource,
  rectsN: gateN, osmN: town.buildingBB.length, bGridN: gridBBs.length,
  status: gateOk ? 'valid' : 'invalid' });
if (!gateOk && !rectsRetryTried()) {
  window.__rsw.rectsGate.status = 'reload-pending';
  setLoadStatus('Detailed map data was incomplete — refreshing once…');
  markRectsRetry();
  window.__rsw.guardCensus = { complete: false, aborted: 'rects-gate',
    meta: { rectsLoaded: !!rects, rectsSource, rectsN: gateN,
            osmN: town.buildingBB.length, bGridN: gridBBs.length } };
  location.reload();
  return { cx, cy, rectsGate: 'reload' };
}
if (!gateOk) { // already retried (or marker mechanisms unavailable): degrade honestly
  window.__rsw.rectsGate.status = 'degraded';
  setLoadStatus('Detailed buildings unavailable here — playing the simpler map.');
}
```

Notes: `cx/cy` are in scope (`:3363-3364`); normal return shape `{cx,cy}`
(`:3803`) is preserved plus flag. `rectsSource` is a module-scope `let`
declared at the boot tail — `buildWorld` only *runs* after module eval
reaches it and fetches resolve, so no TDZ hazard; snapshot the string
into the gate object at decision time (a fetch resolving after a timeout
win flips the variable later and must not rewrite history).

### Boot sentinel (replaces `:7020`)

```js
const built = buildWorld(data, rects);
if (built && built.rectsGate === 'reload') return; // reloading: no init/title/frame
```

Placement rationale vs alternatives: pre-`buildWorld` boot gate (`:7017`)
was rejected — `bGridN` needs `town.buildingBB` (`:3402-3411`) + the
`:3434` filter, i.e. a duplicate O(n·m) pass before the real one; and a
post-build gate (at census freeze, `:3803`) was rejected — it wastes the
full build and lets wrong-set placements exist (harmless after reload,
but a degraded-continue decision there is too late to be honest about).
Raising the 4 s timeout alone was rejected: it lengthens the dead-tap
wait for everyone (loadflow trap #1) and still loses eventually; late
in-page merge was rejected: placements/anchor are already baked.
`location.reload()` (soft) is deliberate — no cache-busting URL games;
a cache-skewed pair that survives one soft reload degrades visibly
instead of looping (R2/R6).

### Reload-once semantics

```js
// Either marker counts as tried; both are set. URL param is the backstop
// for Safari private mode where storage setItem can throw (cf. try/catch
// precedent :123-134); sessionStorage keeps the URL clean in normal mode.
function rectsRetryTried() {
  try { if (sessionStorage.getItem('rsw.rectsRetry') === '1') return true; } catch (e) { /* fall through */ }
  return new URLSearchParams(location.search).has('rectsRetry');
}
function markRectsRetry() {
  try { sessionStorage.setItem('rsw.rectsRetry', '1'); } catch (e) { /* param below still lands */ }
  const u = new URL(location.href); u.searchParams.set('rectsRetry', '1');
  history.replaceState(null, '', u);
}
```

Semantics, exhaustively: gate runs **once per page load** (sole call
site `:7020`); first invalid load → mark → `location.reload()` →
advance control never runs past the `return`. Second load: marker
present → invalid ⇒ `status='degraded'`, build continues, **no second
reload ever**. Valid load: marker untouched (no cleanup needed;
`sessionStorage` dies with the tab, param only ever appears after a
failed first attempt). Manual user reloads without the marker reset
nothing — they re-enter as a first attempt, which is correct (fresh
network conditions). Invariant: gate code executes only during boot,
before `state.mode='title'`; there is no in-play reload path, and no
save data is at risk (all stores are `localStorage`, durable across
reload; nothing writable has run yet — `initSurvival`/`initBase` are
downstream of the sentinel).

Edge — probe/harness navigations: a fresh driver navigation carries no
marker, so each driver attempt gets its one in-page retry (total loads
per attempt ≤ 2). Guardcensus §3.2's "≤3 retries then stop" remains the
driver-side cap on *its own* navigations; the driver must count in-page
reloads as sub-steps, not reset its attempt counter on navigation
(§Slice order).

### User-visible state during the wait (loadflow honesty)

Today the wait is silent: title panel open and live-looking
(`index.html:149-156`), "Building the town…" written behind it (`:6989`).
Minimal honest surface, owned by this gate (not `hudVeh`, which
`updateHud` clobbers at `:5515`):

1. `index.html`, inside the title panel after `#title-best` (`:153`):
   `<p class="small" id="load-status" role="status">Loading town…</p>` —
   text in HTML so it is truthful even before module eval (phase 0).
2. `web/game.js` beside `:44`: `const loadStatusEl = document.getElementById('load-status');`
   plus `function setLoadStatus(s){ if (loadStatusEl) loadStatusEl.textContent = s; }`
3. Writes: fetch start → `'Loading town…'` (unchanged truth);
   `reload-pending` → `'Detailed map data was incomplete — refreshing once…'`
   (visible only until reload lands — honest, ephemeral);
   `degraded` → `'Detailed buildings unavailable here — playing the simpler map.'`
   (persists in the panel until Play hides it; probe remains the durable record);
   `valid` → clear to `''` (nothing to announce).
   The CPU build itself is synchronous (`:7020` blocks), so no spinner
   semantics are promised — text only describes data state, never progress %.

Explicit non-goals: disabling title buttons during `loading`
(loadflow S-slice), any GLB-phase status (post-title, `:7056`), toast on
Play for degraded loads (panel + probe suffice for this slice).

### Probe exposure + census-freeze interaction

Driver-visible surface, set synchronously at the moments named (never
lazily — post-build reads of `town.buildingBB` reflect
`mergeBlenderCollision`'s different set, `:2325-2330`):

| Surface | Set when | Shape |
|---|---|---|
| `__rsw.rectsGate.status` | fetch start `'pending'` (`:6994`); gate point `'valid' \| 'reload-pending' \| 'degraded'` | string enum |
| `__rsw.rectsLoaded` | fetch start `0`; gate point = count | **number** (2439 valid / 0 absent) — the brief's "rectsLoaded count" |
| `__rsw.rectsGate.{rectsLoaded,rectsSource,rectsN,expectedRectsN,osmN,bGridN,expectedBGridN}` | gate point snapshot | booleans/counts; `rectsSource ∈ {loaded, fetch-error, timeout}` |

Interaction with guardcensus S0 (its §3.1b stash and §3.1d freeze):
the stash point is **the same line** (`:3438`) — S0's `fcMeta` and this
gate read the same already-computed values; whichever lands first
creates the snapshot, the other reuses it. Freeze rules after both land:
(1) `guardCensus.complete=true` may only be written at `:3803` on a build
that passed the gate point without aborting — i.e. `status` is `'valid'`
or `'degraded'`; (2) the abort path writes the skeleton
`{complete:false, aborted:'rects-gate', meta:{…}}` *before*
`location.reload()` (above) so a poller that catches the dying page sees
an explicit abort, never a stale/absent freeze; (3) after the reload,
`__rsw` is recreated (`:271`) and `guardCensus` is `undefined` again —
pollers must treat "execution context destroyed" / missing keys during
navigation as *attempt sub-step*, keep polling the new page, and count
total loads driver-side. Guardcensus §3.2 step 3 (poll
`guardCensus?.complete`, 250 ms, ≤60 s) is amended accordingly: poll
`rectsGate.status !== 'pending' && guardCensus?.complete` and fail fast
on `status==='degraded'` (discard immediately; the census will still
freeze on the degraded build, but the driver must not wait for it, and
must never accept `degraded` as valid even if `complete` arrives).
Driver validity remains its own recomputation (§3.2(4)) — page constants
are the gate's, never the driver's source of truth.

## Top risks

| # | Risk | Mitigation |
|---|---|---|
| R1 | **Stale expected counts after data regeneration.** New `town.json`/`blender_buildings.json` with old constants ⇒ every load invalid ⇒ one wasted reload + permanent degraded mode + census never valid. Detectable in probe (`rectsSource='loaded'` yet count mismatch). | Constants live beside the fetch with a recompute comment; recomputation procedure is guardcensus §3.2 step 4 (Python replica, this pass: 2557/2439→3665). Proof bar P7 re-derives both counts at landing HEAD. Treat count-mismatch-with-`loaded` as a data-release bug, not a network symptom. |
| R2 | **Reload loop if both markers fail** (storage throws *and* a proxy/host strips `?rectsRetry` on redirect). | Both mechanisms set; param is set via `history.replaceState` on the current URL, so a plain soft reload preserves it without any server round-trip rewriting. Residual loop requires active URL stripping — accepted, logged in proof bar P5 (private-mode boot). |
| R3 | **Gate aborts a build the census needed.** S0 baseline capture on a slow machine: page reloads mid-poll; naive driver waits 60 s on a dead context or discards a good run. | Abort skeleton + §Probe exposure poll amendment; driver counts loads, budget is per-attempt wall-clock across sub-steps. Lands *before* S0c so the protocol is amended once, not twice (§Slice order). |
| R4 | **Degraded-mode differences mistaken for regressions.** OSM-only builds differ legitimately: spawn anchor can shift (`:3413-3418`), guard set is 2557 not 3665, frontage pass counts change. | `status='degraded'` is probe-visible and panel-visible; proof bar requires degraded screenshots/probe dumps be labelled, never diffed against valid baselines. Pre-existing behavior (was silent until now) — gate adds honesty, not the divergence. |
| R5 | **Degraded-proceed conflated with validity.** If any consumer reads `guardCensus.complete` alone after a degraded build, it ingests an invalid census as baseline (perishable, guardcensus R5). | Freeze rule (1) + driver fail-fast on `degraded`; S0 proof bar #1 already requires `rectsLoaded && rectsN && bGridN` — gate makes that checkable *before* freeze completes. |
| R6 | **Version-skewed cache pair reloads identically.** Soft reload can re-serve the same stale `town.json` with fresh rects (or vice versa); gate sees same mismatch, degrades. | Accepted by design (no cache-bust URLs): outcome is honest degraded play, not a loop. Real fix belongs to hosting/cache headers (loadflow L-slice), out of scope. |
| R7 | **`file://` always invalid** (rects and town fetches fail) — every `file://` attempt burns one reload then degrades/sticks at town-load catch (`:7061-7063`) exactly as today. | No behavior change vs HEAD (game already cannot boot from `file://`); http(s) serving is already the documented run protocol (guardcensus §3.2 step 1). |

## Slice order vs guardcensus S0

| Slice | Work | Exit evidence |
|---|---|---|
| **G1 stash+exposure** | Constants, `rectsSource` tag, pending exposure at `:6994`, gate-point snapshot at `:3438` (no abort yet — `status` reports only; panel element + `setLoadStatus` writes for pending/degraded-text paths). This is also S0 §3.1b's `fcMeta` source. | Probe-on boot (valid data): `rectsLoaded=2439`, `status='valid'`, `bGridN=3665`; zero placement diff vs HEAD on valid path. |
| **G2 reload-once** | Abort block + sentinel at `:7020` + retry markers + abort skeleton (§Gate spec). | Proof bar P1–P5. |
| **S0a probe** | Guardcensus §3.1 (a,c,d): `clearDist`, frontage counters, freeze — freeze gated on gate status per §Probe exposure rule (1). Lands after G2 so freeze logic is written once. | Diff confined to guardcensus §3.1 sites; `clearDist` equivalence asserted there. |
| **S0b calibration** | Guardcensus §3.2/§3.4: LCG draw-count, station counts 421/75, predicted meta. amended poll (context-destroyed = sub-step). | Assertions pass. |
| **S0c census ×2** | Two valid fresh-load runs, hash-equal pair (**gate: no F1 before this exits** — guardcensus §5). In-page retries now make invalid first loads self-recover at most once; driver still discards any run whose final meta is invalid. | Guardcensus proof bar (all 6). |
| **F1 / S1–S2** | Parent frontguard lane; probe + gate stay permanently (inert on valid path). | Per guardcensus §5. |

Why gate before S0, not after: same stash line, smaller diff first, and
the player-facing fix (silent OSM-only town) should not wait on a
measurement harness. Cost accepted: S0 driver poll protocol is amended
once (above) instead of inheriting guardcensus §3.2 step 3 verbatim.
Perishability guard: G1/G2 change nothing on the valid path (read-only
counts, exposure writes, panel text) and touch neither F1 site
(`:2754,:3775`) — a baseline captured post-G2 on valid loads is the
same baseline as HEAD. G1/G2 must never land interleaved with F1.

## Proof bar (gate done = all of)

All on http(s) serving (never `file://`), phone Safari primary per repo
rules, desktop/headless as supporting evidence. Observables:
`__rsw.rectsGate`, `__rsw.rectsLoaded`, `__rsw.guardCensus` (post-S0a),
`#load-status` text, `state.mode`.

1. **P1 valid path unchanged:** unthrottled load → `status='valid'`,
   `rectsLoaded=2439`, `bGridN=3665`, `rectsSource='loaded'`; title
   reached; placements/anchor identical to HEAD (post-S0c: census hash
   equals the pre-gate baseline hash).
2. **P2 timeout path:** delay `blender_buildings.json` >4 s past town
   arrival (request interception) → first load `status='reload-pending'`
   + abort skeleton (pre-reload), exactly one reload, second load (delay
   removed) `valid`; total loads = 2; no manual intervention.
3. **P3 fetch-error path:** block rects (404) → same single reload, then
   `status='degraded'`, `rectsSource='fetch-error'`, panel text
   "…playing the simpler map." visible at title, game playable to
   title/play; **no second reload** (load counter = 2 exactly).
4. **P4 count-skew path:** serve rects truncated/old-count (length ≠2439,
   source `loaded`) → invalid ⇒ reload once ⇒ degraded; probe shows
   `rectsSource='loaded'` with `rectsN≠expected` (R1 signature), distinct
   from P3's network signature.
5. **P5 storage-denied path:** private mode / storage stubbed to throw →
   `?rectsRetry=1` marker alone prevents looping: invalid-data boot ends
   degraded with loads = 2; valid-data boot shows no marker regression.
6. **P6 census interplay (post-S0a):** P3 conditions with S0 probe →
   driver poll sees `degraded` and discards without waiting for freeze;
   no run ever yields `guardCensus.complete=true` with
   `status='degraded'` accepted as valid; two valid runs after P2-style
   recovery hash-equal (guardcensus ×2 bar intact).
7. **P7 constants audit:** offline Python replica (guardcensus §3.2
   step 4) at landing HEAD recomputes 2439/3665; constants in code match;
   zero console errors on valid + degraded paths; `file://` boot behavior
   unchanged from HEAD (R7).

> Skipped: browser run, all code edits (brief: cloud/light spec lane;
> boss heavy lane lands G1→G2→S0). Verified this pass: HEAD `726782d`;
> sole `buildWorld` call site (`:7020`); gate-point consumers and line
> refs re-grepped at HEAD; counts 2439/2557/1226→3665 recomputed offline
> from committed `town.json` + `web/blender_buildings.json`. Risk the
> implementer must know: **the gate is only as good as its constants —
> regenerate data without recomputing 2439/3665 and every player pays
> one reload into permanent degraded mode; and a degraded load is
> playable-but-never-valid, so no census baseline may ever be taken
> from one.**
