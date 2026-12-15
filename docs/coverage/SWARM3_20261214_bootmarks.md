# SWARM3 2026-12-14 — Boot stage marks (B0) implementation spec

Scope: junction `rogersville-world` only, HEAD `33ca7a0` "boss batch2:
dawnorder S0 … + paintBest/delta …" (`git log` verified this pass; past
bootcost's `52dbde2`, so its line refs are superseded by §Audit below).
CLOUD/LIGHT: **no browser, no code edits — every diff snippet NOT applied.**
Builds on `SWARM3_20261214_bootcost.md` (gate method, dual endpoints,
phone-baseline design — not re-litigated here), `SWARM3_20261214_watchdog.md`
(S1 shim/stage machine), `SWARM3_20261214_townfatal.md` (fatal contract,
§3.3 `armed`), `SWARM3_20261214_deadlines.md` (10/25 s, 20/60 s ratification
status). This doc owns only the **mark allowlist + exposure shape** that the
bootcost S-slice ("≤14 one-line marks", bootcost §2) leaves to pin down.

## Verdict: **GO — diff-ready, exactly 14 marks, zero behaviour change; land with watchdog S1, not instead of it**

1. **Zero marks exist today [C].** Grep `performance.mark|performance.measure`
   over `web/` + `index.html`: **0 hits**. `performance.now()` exists only at
   governor/input/swarm sites (`web/game.js:2220,4154,4190,5615,6579,6937`).
   No `__rswBoot`/`__rswFatal` anywhere; `index.html:232-247` is still the
   old error→`#hud-veh` shim. Everything below is additive instrumentation.
2. **The 14-mark allowlist (§Mark spec) covers every stage the brief names** —
   shim stage 0, module graph, town fetch, `buildWorld` bGrid/rGrid/merge,
   GLB fetch/build/instancing, peds init — and both gated endpoints
   `T_title` + `T_peds`. Bootcost §2 listed ~19 candidate marks (renderer,
   ground-done, bw-census, cars/traffic, first-frame, …); the cap forces
   named drops (§Mark spec, "Dropped"), each interval then honestly
   labelled as a lump rather than silently untimed-unknown.
3. **Exposure is one object, two names, no second global:** the shim owns
   `window.__rswBoot` (watchdog S1's object); `web/game.js:286` aliases it as
   `window.__rsw.bootTimes` (same reference). Probes read `__rsw.bootTimes`;
   the watchdog reads `__rswBoot.stage/armed`. Marks never fatal, never
   banner, never extend a deadline (§Watchdog reuse).
4. **Overhead bound: ≤14 guarded calls, arithmetic ≪1 ms total [A]** — one
   `performance.now()` + one best-effort `performance.mark` + one small
   array push per site, all derived differences computed lazily in
   `dump()`, never at boot (§Overhead). The binding proof is the tripwire +
   guardCensus-hash leg, not the arithmetic (§Proof bar).
5. **Naming collision flagged up front:** this spec's "B0" = the marks
   *instrument*. Bootcost's "B0 baseline" = the frozen *phone measurements*
   taken with it. Bare "B0" is banned in proof tables — say `B0-instr` or
   `B0-baseline` (Glossary). Conflating them is how a marks-only landing
   gets quoted as a ≤10% proof that was never run.

## Glossary (6)

| Term | Meaning here |
|---|---|
| Mark | One allowlisted boot timestamp: `performance.mark('rsw:…')` (enhancement) + an entry in the shim-owned array (primary store, works if `performance.mark` is absent/silent on Safari). |
| Watchdog stage | S1's progress flag only: 0=graph not evaluated, 1=graph evaluated, 2=town ready/title. *Not* a boot interval — marks measure intervals stage flags only bracket. |
| `T_title` / `T_peds` | Gated endpoints (bootcost §3): shim→`rsw:title` (`state.mode='title'`) and shim→`rsw:peds-done` (peds init attempted). Both ≤1.10× vs B0-baseline medians once that baseline exists. |
| `__rswBoot` = `__rsw.bootTimes` | The single shim object (alias assigned at `game.js:286`); `bootTimes` is the probe-facing name, `__rswBoot` the watchdog-facing name. Same live reference. |
| B0-instr / B0-baseline | B0-instr = this spec (marks). B0-baseline = bootcost's frozen same-phone measurement set. Never bare "B0" in a gate table. |
| Lumped interval | A measure whose endpoints bracket extra untimed work (named in §Measures). Reported as-is; never renamed to pretend purity. |

## Boot-stage audit at `33ca7a0` (file:line) — where a mark can sit, and what is lumped

| Stage | Sites [C] | Mark placement consequence |
|---|---|---|
| Shim (stage 0 entry) | `index.html:232-247` classic script (runs before deferred modules `:256-285`, importmap `:248-255`) | The only clock start available before the graph. Creates `__rswBoot` + `__rswMark` + `rsw:shim`. |
| Module graph | imports `web/game.js:16-27`; renderer `:274-286` (`__rsw` at `:286`, past bootcost's `:271`) | `rsw:graph` after `:27` = watchdog stage-1 line. Everything `:29→7053` (DOM/scene/rigs/wiring top-level body) is one lump between graph and fetch-start — no mark budgeted to split renderer out. |
| Fetches registered | "Building the town…" `:7053`; rects `:7058-7060`; ground `:7062-7073` (non-fatal, no mark); town `:7075-7081` raced vs rects **or 4 s timeout → null** (`:7079-7081`, source tagged `__rswRectsSource`) | `rsw:fetch-start` at `:7053` doubles as the watchdog `armed` site (townfatal §3.3). Ground leg gets no mark — its cost rides inside fetch-start→town-ready contention, labelled. |
| Town fetch done | race settles `:7082`; `buildWorld(data, rects)` called `:7085` | `rsw:town-ready` at `:7082` entry = bw-enter in effect. Includes JSON parse + rects race (timeout case included; validity read from `__rswRectsSource`, not the mark). |
| `buildWorld` → bGrid | def `:3382`; terrain `:3406-3422`; buildingBB `:3428-3437`; `bGrid` fill `:3445-3464` (rect filter `.some` at `:3460-3461`) | **Lump:** town-ready→bgrid-done contains terrain mesh + bbox pass + the O(n·m) rect filter + fill. Name says so (§Measures). |
| bGrid → rGrid | `rGrid` fill `:3467-3473` | Clean split: `rsw:rgrid-done` after `:3473`. The one pure grid interval. |
| rGrid → bw-end | `findDowntown :3476`; water/roads/buildings/props loops; guardCensus freeze `window.__rsw.guardCensus` `:3833`; signs `:3840`; `return` `:3842` | **Lump:** census + all mesh loops inside rgrid-done→bw-end. No separate census mark (cap); guardCensus is already scan-identical by design. |
| bw-end → merge | caller `:7084-7097`: townMeshes filter `:7090-7093`, `initSurvival()` `:7094`, `initBase()` `:7095`, then `if (rects) mergeBlenderCollision(rects)` `:7097` (def `:2275-2346`, ends `:2345`) | **Lump:** bw-end→merge-done contains survival/base inits. Mark at the call site inside the `if (rects)` — absent mark ⇒ OSM-only run, never read as 0 ms. |
| Title (stage 2) | `state.mode='title'` `:7108`; rAF starts `:7123` | `rsw:title` beside `:7108` = watchdog stage-2 line (same edit). `T_title` endpoint. First *painted* frame is untracked (dropped mark) — title flip is the endpoint by bootcost §3, stated not hidden. |
| GLB fetch/build/instancing | `loadBlenderMap()` called `:7121`; loader `:2360-2362`; callback `:2363`; traverse+add→`__rsw.blenderMap` `:2364-2373`; instancing block `:2381-2414` (`instanceRepeatedMeshes :2405`); hide loop `:2416`; error callback `:2422-2424` | 4 marks split fetch+decode / build / instancing cleanly. On GLB error only `glb-start` exists — open interval is the diagnostic. Fetch+meshopt-decode are inseparable inside the callback; label says so. |
| Peds init (`T_peds`) | `initPlayerVehicles()` `:1130`; `Promise.all(jobs) :1147` (rider+vehicle GLBs); rig swaps `:1155-1162`; `initPedestrians()` `:1163` (def `:1997`, `buildPedPaths :1927`); fire-and-forget from `:7122` | `rsw:peds-done` at the **caller** `:1163` (after the try/catch), not inside `initPedestrians`: early returns (`:1998` no templates, `:1999` no roads) must still stamp the endpoint or the gate hangs. Interval includes vehicle-GLB fetch — confound named in Risks. |
| Cars/traffic leg | `loadCars().then(…initTraffic()) :7111-7120` | **No mark (cap).** Untracked post-title leg; its cost can only surface inside `T_peds`/`T_world` overlap. Accepted gap, listed in Risks — bootcost's `cars`/`traffic` marks are the first restore candidates if the cap ever rises. |

## Mark spec table — the allowlist (14, exhaustive)

Helper contract (all sites identical): `if (window.__rswMark) window.__rswMark('rsw:<name>');`
— one guarded line, no imports/exports, no `rnd()`, no DOM reads, never throws.
`performance.measure` names are **derived on demand** in `dump()` (§Measures),
never called at boot.

| # | Mark (`performance.mark` name) | Site [C] | Splits / endpoint |
|---|---|---|---|
| 1 | `rsw:shim` | `index.html` shim, at creation | Clock zero. Stage-0 entry; graph-death diagnostic anchor. |
| 2 | `rsw:graph` | `web/game.js` after imports `:27` | Watchdog stage 1 (same line sets `.stage=1`). Shim→graph = graph fetch+eval. |
| 3 | `rsw:fetch-start` | `web/game.js:7053` ("Building the town…") | Watchdog `armed` line (same edit). Graph→fetch-start = top-level body lump. |
| 4 | `rsw:town-ready` | `web/game.js:7082` callback entry | Fetch+parse+race interval closed; buildWorld entry. |
| 5 | `rsw:bgrid-done` | `web/game.js` after bGrid fill `:3464` | Closes **bw-to-bgrid lump** (terrain+bBB+filter+fill). |
| 6 | `rsw:rgrid-done` | `web/game.js` after rGrid fill `:3473` | Pure rGrid interval (bgrid-done→rgrid-done). |
| 7 | `rsw:bw-end` | `web/game.js` before `return :3842` | Closes **rgrid-to-bwend lump** (downtown+meshes+census+signs). |
| 8 | `rsw:merge-done` | `web/game.js:7097`, inside `if (rects)` after the call | Closes **bwend-to-merge lump** (townMeshes+inits+merge scan). Absent ⇒ rects null. |
| 9 | `rsw:title` | `web/game.js` beside `state.mode='title' :7108` | Watchdog stage 2 (same line sets `.stage=2`). **`T_title` endpoint.** |
| 10 | `rsw:glb-start` | `web/game.js` at `loadBlenderMap` entry `:2360-2362` | GLB leg opens (post-title; watchdog already disarmed). |
| 11 | `rsw:glb-loaded` | `web/game.js` callback entry `:2363` | Fetch+meshopt-decode interval closed (inseparable pair, labelled). |
| 12 | `rsw:glb-built` | `web/game.js` after `__rsw.blenderMap :2373` | Traverse+`scene.add` interval closed. |
| 13 | `rsw:glb-instanced` | `web/game.js` after instancing block `:2414` | Instancing interval closed (fires also for `?inst=off`). `T_world` witness = this mark − shim. |
| 14 | `rsw:peds-done` | `web/game.js:1163`, after `initPedestrians()` try/catch | **`T_peds` endpoint.** Fires on early-return paths too (caller site). |

**Dropped under the cap (restore only by retiring another):** renderer
(graph→fetch-start lump covers it), ground-done (non-fatal leg), bw-census
(inside lump #7), town-built (inside lump #8), cars/traffic (untracked leg),
first-frame (title flip is the endpoint), vehicles-separate (inside
`T_peds`). Each drop is a labelled lump above, not a silent unknown.

### Shim snippet (extends `index.html:232-247`; S1 owns the object, B0 adds the store)

```diff
 <script>
   (function () {
+    // B0-instr: boot marks store. ES5, never throws. Dual clocks, labelled:
+    // t0 (performance.now epoch) times the marks; wall0 (Date.now) drives
+    // watchdog deadlines — never subtract across clocks.
+    var boot = window.__rswBoot = window.__rswBoot || {
+      t0: (window.performance && performance.now) ? performance.now() : Date.now(),
+      wall0: Date.now(), stage: 0, stage1At: 0, armed: false,
+      marks: [], culprit: '', msg: '', fatalShown: false };
+    window.__rswMark = function (name) {
+      try {
+        var now = (window.performance && performance.now) ? performance.now() : Date.now();
+        try { if (window.performance && performance.mark) performance.mark(name); } catch (e) {}
+        boot.marks.push({ name: name, t: Math.round((now - boot.t0) * 10) / 10, src: 'mark' });
+      } catch (e) {}
+    };
+    boot.dump = function () { /* lazy: measures/endpoints computed here, §Measures; zero boot cost */ };
+    window.__rswMark('rsw:shim');
     // … existing S1 watchdog body (banner/deadlines/poll) unchanged …
```

If S1 has not landed, the shim creates the object in exactly this shape and
S1 later only adds banner/poll — `stage`/`armed` fields pre-exist so the
landed S1 diff shrinks. If S1 landed first, `boot.t0` **must be re-based to
`performance.now()`** per the snippet (S1's spec used `Date.now()` for `t0`,
watchdog.md:139) — mixing epochs is the one breaking coordination point.

### `game.js` sites (grouped; all one guarded line each, NOT applied)

```diff
  import { createBaseSystem } from './base.js';
+ if (window.__rswBoot) window.__rswBoot.stage = 1;
+ if (window.__rswMark) window.__rswMark('rsw:graph');            // #2, after :27
```
```diff
  window.__rsw = { renderer, scene, camera };                     // :286
+ if (window.__rswBoot) window.__rsw.bootTimes = window.__rswBoot; // alias, same ref
```
```diff
+hudVeh.textContent = 'Building the town…';                        // :7053
+ if (window.__rswBoot) window.__rswBoot.armed = true;
+ if (window.__rswMark) window.__rswMark('rsw:fetch-start');       // #3
```
```diff
   .then(([data, rectsData]) => {
+    if (window.__rswMark) window.__rswMark('rsw:town-ready');     // #4, :7082
     const rects = …; buildWorld(data, rects);                     // :7083-7085
```
```diff
   for (const bb of gridBBs) bGrid.add(…);                         // :3464
+  if (window.__rswMark) window.__rswMark('rsw:bgrid-done');       // #5
   … rGrid fill loop …                                            // :3468-3473
+  if (window.__rswMark) window.__rswMark('rsw:rgrid-done');       // #6
   … census freeze :3833, props, signs …
+  if (window.__rswMark) window.__rswMark('rsw:bw-end');           // #7, before return :3842
```
```diff
-    if (rects) mergeBlenderCollision(rects);                      // :7097
+    if (rects) { mergeBlenderCollision(rects);
+      if (window.__rswMark) window.__rswMark('rsw:merge-done'); } // #8
     …
     state.mode = 'title';                                         // :7108
+    if (window.__rswBoot) window.__rswBoot.stage = 2;
+    if (window.__rswMark) window.__rswMark('rsw:title');          // #9
```
```diff
 function loadBlenderMap() {
+  if (window.__rswMark) window.__rswMark('rsw:glb-start');        // #10, :2360
   … loader.load(…, gltf => {
+    if (window.__rswMark) window.__rswMark('rsw:glb-loaded');     // #11, callback entry
     … traverse/add … window.__rsw.blenderMap = map;               // :2373
+    if (window.__rswMark) window.__rswMark('rsw:glb-built');      // #12
     … instancing block … :2414
+    if (window.__rswMark) window.__rswMark('rsw:glb-instanced');  // #13
```
```diff
-    try { initPedestrians(); } catch (err) { … }                  // :1163
+    try { initPedestrians(); } catch (err) { … }
+    if (window.__rswMark) window.__rswMark('rsw:peds-done');      // #14
```

## Measures + `__rsw.bootTimes` shape

`dump()` (on demand only) walks `marks` (first occurrence per name), then —
for readers that want User Timing entries — calls `performance.measure` per
row below and returns plain numbers. `bootTimes.marks` stays the live
primary; a probe that never calls `dump()` still reads every timestamp.

```js
__rsw.bootTimes === __rswBoot   // { t0, wall0, stage, stage1At, armed, marks[], dump() }
__rsw.bootTimes.dump() -> {
  marks:     [{name:'rsw:shim', t:0.0, src:'mark'}, …],        // t = ms since shim (perf clock), 0.1 ms grid
  endpoints: { T_title: <title.t>, T_peds: <peds-done.t|null>, T_world: <glb-instanced.t|null> },
  measures:  { 'rsw:graph': …, 'rsw:fetch': …, 'rsw:bw-to-bgrid': …, 'rsw:rgrid': …,
               'rsw:rgrid-to-bwend': …, 'rsw:bwend-to-merge': …, 'rsw:glb-fetch': …,
               'rsw:glb-build': …, 'rsw:glb-inst': …, 'rsw:title-to-peds': … }
}
```

Derivations (all first-occurrence diffs; missing mark ⇒ `null`, never 0):
`graph`=graph−shim · `fetch`=town-ready−fetch-start · `bw-to-bgrid`=
bgrid-done−town-ready (**lump**) · `rgrid`=rgrid-done−bgrid-done ·
`rgrid-to-bwend`=bw-end−rgrid-done (**lump**) · `bwend-to-merge`=
merge-done−bw-end (**lump**; `null` when rects null) · `glb-fetch`=
glb-loaded−glb-start (fetch+decode) · `glb-build`=glb-built−glb-loaded ·
`glb-inst`=glb-instanced−glb-built · `title-to-peds`=peds-done−title
(wall interval across concurrent legs — **never sum measures**; GLB and
peds legs overlap after title, `:7121-7122`). Watchdog poll stamps
(`stage1At`, wall clock) are reported by `dump()` under a separate
`poll` key, labelled — never mixed into measure arithmetic (deadlines.md
poll-tolerance rule).

## Overhead bound

Per mark: 1× `performance.now()`, 1× best-effort `performance.mark`,
1× push of a 3-field object, all in try/catch. 14 marks ⇒ 14 pushes, zero
DOM, zero layout, zero `rnd()` draws, zero `forNear` calls. Derived
measures: 0 at boot (`dump()` only). Stated bound **[A]**: total added boot
work <1 ms; the gate proof does not rest on this arithmetic — identical
instrumentation in both A/B arms cancels in the ratio (bootcost §3), and
§Proof bar #1/#2 verify inertness empirically (guardCensus hash, B−B noise
floor). A cached pre-B0 shell + new `game.js` (or inverse) degrades to
"no marks, boots as today" — every site is guarded, never a throw.

## Watchdog deadline reuse (no new clocks, no new fatals)

| Watchdog bound (deadlines.md, provisional [S] until phone P0–P3) | Mark relationship |
|---|---|
| Stage 0 soft 10 s / fatal 25 s (`files`) | Clock = `wall0`→`rsw:graph` *presence*, deadline math unchanged. Marks are diagnostic only: a missing graph mark at fatal time names the death interval in the banner suffix. |
| Stage 1 armed soft 20 s / fatal 60 s from `stage1At` (`town`) | `rsw:fetch-start` sets `armed`; `stage1At` still poll-owned. `town-ready`/`title` marks never extend or reset the budget. |
| Stage 1 unarmed fatal 25 s (`error`) | If `fetch-start` never fires, body died in the graph lump — the last mark proves it without touching the branch logic. |
| Post-stage-2 (GLB, peds, cars) | **No deadline, ever** (deadlines.md GLB exclusion). `glb-*`/`peds-done` marks measure and report; a stall there is loadflow/toast territory, never a `__rswBoot` fatal. |

Rule: marks feed *diagnosis and gates*; deadlines (`wall0`/`stage1At`,
250 ms poll) remain the only fatal trigger. A mark helper that threw,
blocked, or called `showFatal` would break S1 — hence ES5 try/catch around
the whole shim body (watchdog invariant) carries over verbatim.

## Top risks

1. **B0 naming collision (this spec vs bootcost baseline).** Landing marks
   ≠ measuring baseline. Mitigation: Glossary ban on bare "B0"; proof
   tables cite `B0-instr` landed + B0-baseline medians separately.
2. **Clock-epoch mix.** S1-as-spec'd stores `t0` as `Date.now()`; marks
   need `performance.now()`. Subtracting across epochs yields garbage that
   *looks* like timings. Mitigation: dual-clock shim snippet above; `dump()`
   labels `poll` vs `mark` rows; tripwire asserts `t0` source.
3. **Lumped intervals misread as pure stages.** `bw-to-bgrid` headlines the
   rect filter but contains terrain+bBB; `bwend-to-merge` contains
   survival/base init. A future grid landing *inside* terrain-time would
   hide. Mitigation: measure names carry the lump (`bw-to-bgrid`, not
   `bgrid`); per-stage soft gates (bootcost §3) apply to lump names.
4. **Absent mark read as zero.** Merge (rects null), GLB trio (error
   callback `:2422`), peds count-0 (early return still marks — count read
   from `__rsw.pedestrians`, not inferred). Mitigation: `null` semantics in
   `dump()`; validity gate (`rectsSource`, recomputed counts) precedes any
   comparison (bootcost §4.3).
5. **Concurrent-leg overlap.** GLB ∥ vehicles/peds ∥ cars all start
   post-title; wall measures overlap and contend. Summing them double-counts;
   gating any single leg wall is unfair. Mitigation: gate endpoints +
   sync pre-title stages; leg walls witnessed/reported only.
6. **`T_peds` confounded by vehicle GLBs.** `Promise.all :1147` gates
   `initPedestrians`; a slow vehicle fetch inflates `T_peds` though peds
   code is blameless (and vice versa: peds templates B/C ride the same
   jobs `:1140`). Mitigation: report `title-to-peds` alongside GLB marks;
   a `T_peds` breach localizes to the `:1130-1163` leg, then splits there
   in a follow-up spec — not by spending a 15th mark now.
7. **Safari `performance.mark` variance.** Availability/silence varies
   (watchdog unknowns); a mark-only store could read empty on the primary
   target device. Mitigation: array is primary, User Timing is enhancement;
   proof requires the array leg on iPhone Safari, desktop supporting only.
8. **Untracked cars/traffic leg.** Cost shifted there passes both endpoints
   legitimately until `T_world` reporting catches contention. Accepted
   under the cap (dropped-mark list); first restore candidate.

## Slice order vs watchdog S1

| Order | Slice | Content | Exit |
|---|---|---|---|
| **1 (together)** | **S1+B0-instr (preferred)** | One `index.html` slice: S1 banner/poll/deadlines **and** the §Shim store (`__rswMark`, dual clocks, `dump()` stub). `game.js`: watchdog stage/armed lines **shared** with marks #2/#3/#9 (one edit each), plus marks #4–#8, #10–#14. ~20 added lines total. | Tripwire green (§Proof #1); healthy boot: no banner/soft, marks 1–9+14 (or 10–13) present in order; watchdog proof rows unaffected. |
| 1′ (fallback) | B0-instr alone | §Shim creates `__rswBoot` in S1-compatible shape (fields above) with store only; S1 later adds banner/poll and must re-base `t0` (Risk 2). Shape-compat is the whole contract. | Same tripwire; S1 diff then touches shim poll/banner only. |
| 2 | Phone B0-baseline (bootcost M) | Same-device interleaved A/B per bootcost §4; freeze absolute stage bars from medians; ratify deadlines P0–P3 (deadlines checklist). | Noise floor ≤5%; B0-baseline table archived. **No ≤10% claim before this exists.** |
| 3 | Consumers | ClearGrid CG1/CG2, placementsnap P0 read `bootTimes` stages; their counters ride existing marks (build site pinning per bootcost §6). | Their proof bars (cleargrid §7.4 / placementsnap §5) close only against B0-baseline. |

Order rule: S1 and B0-instr land in **one shim edit or shape-compatible
sequence** — never two competing `__rswBoot` creators. Marks never block
S1: if S1 slips, 1′ keeps the instrument shippable; if B0 slips, S1 ships
alone and the alias line at `:286` is its only missing piece.

## Proof bar (binding unless marked)

1. **Tripwire** (`tests/test_bootmarks.py`, new, static): exactly the 14
   allowlisted `rsw:` names in `web/`+`index.html` (count ≤14, no others);
   helper body free of `rnd(`, `forNear`, DOM writes (`textContent`/
   `innerHTML`); every call site guarded (`__rswMark` check); `t0` from
   `performance.now()` when available. Red on any 15th mark.
2. **Inertness:** guardCensus canonical payload hash identical
   instrumented-vs-not (bootcost §6 S exit; rects-loaded, ×2 pattern);
   zero console errors on healthy boot; marks present in order, `T_title`
   and `T_peds` non-null, lump measures non-negative.
3. **Failure-path diagnostic:** module-graph 404 (watchdog proof pattern)
   ⇒ `__rswBoot` exists, `stage:0`, `rsw:shim` is the last mark, deadline
   fatal still fires at 25 s; town 404 ⇒ last mark names the fetch stage.
   Healthy control: no banner, no soft line.
4. **Phone B0-baseline** (bootcost §4 verbatim): same device Safari
   390×844, interleaved ABAB, validity fields equal per arm
   (`rectsSource`, recomputed `bGridN`, data SHA-256); B−B median
   `T_title`/`T_peds` within ±5% or the harness is invalid — stop.
5. **Candidate gate (consumers, later):** endpoints ≤1.10× B0-baseline
   medians; sync lump stages within ratified soft bars; `T_world`
   reported always.
6. **Negative control:** throwaway tree with a ~300 ms busy-loop inside
   the bGrid fill **must FAIL** with the `bw-to-bgrid` lump localized.
   A gate passing this proves nothing. Control tree discarded, uncommitted.
7. **No SwiftShader gating:** desktop/headless timings are supporting
   evidence only; verdicts cite same-device phone medians (repo rule).

## Limits of this audit

Static reads only at `33ca7a0` (`index.html` shim/boot tail, `web/game.js`
imports/renderer/boot tail/`buildWorld`/merge/GLB/peds sites, bootcost +
watchdog + deadlines + townfatal specs); no browser, network, or phone run.
All stage ms on any real device remain [U] until the phone B0-baseline;
deadlines 10/25/20/60 remain provisional [S] per deadlines.md until its
P0–P3 checklist runs. Line refs drift with every boss batch — grep anchors
(`rsw:`-site comments above name the construct, not just the number) before
applying. Diff snippets NOT applied.
