# SWARM3 2026-12-14 — Copy-diagnostics button: implementation spec (diagnostics S-slice)

Scope: junction `rogersville-world` only, HEAD `33ca7a0` (`git rev-parse --short`
verified this pass). **CLOUD/LIGHT: no browser, no code edits — diff snippets
NOT applied.** Builds on `SWARM3_20261214_bootmarks.md` (B0-instr allowlist +
`__rswBoot` shape), `SWARM3_20261214_watchdog.md` (S1 shim), and
`SWARM3_20261214_copyprobes.md` (OBSERVE-copy contract). This doc owns only the
pause-panel button, its payload schema v1, and the clipboard fallback chain.

## Verdict: **GO — one JS-built button + one pure payload builder, land after S1+B0**

1. **No copy-diagnostics exists today [C].** Grep `clipboard|execCommand|textarea`
   over `web/game.js`: 0 hits. No build-id/fingerprint constant exists either
   (`BUILD|fingerprint` 0 hits in `web/game.js`); the only download precedent is
   the photo shot (`saveShot` `:5399-5411`). Everything below is additive.
2. **The Rider pattern is the exact template [C].** `buildRiderMenu()` builds an
   `h2` + `.row` of buttons in JS (`index.html` untouched), guards re-entry,
   sets `aria-label`, and inherits the 46 px `.panel button` style
   (`web/game.js:1230-1263`, `index.html:91-92`). `buildChallengesMenu()`
   (`:1394-1422`) and `pauseBuildBtn` (`:5186-5196`) are the same shape a second
   and third time — the diag button is the fourth instance, not a new UI idiom.
3. **Payload is primitives-only, built at click time, read-only.** Schema v1
   (§Payload) copies numbers/strings/bools field-by-field — the copyprobes
   OBSERVE tier (`gateState` `:5335`, `photoTour` `:5431` precedents) — never
   live `__rsw` handles, never `renderer.info` object/array dumps.
4. **Copy chain is clipboard → `execCommand` textarea → visible textarea →
   download**, all synchronous-to-first-attempt inside the click handler
   (iOS user-gesture rule, §Clipboard). The visible-textarea leg is the real
   iPhone fallback, not an error state.
5. **Honest limits stated in the payload itself:** fps is labelled
   `optimistic EMA` (§Payload), the build fingerprint is best-effort
   resource-peek with `unknown` as a legal value, and the button is unreachable
   if `game.js` never evaluated — that death path belongs to the watchdog
   banner (S1), not this button (§Risks 7).

## Glossary (6)

| Term | Meaning here |
|---|---|
| Payload v1 | The `rsw-diag-v1` JSON built at click time (§Payload). Additive fields only within v1; removing/renaming is v2. |
| Raw-peek | `localStorage.getItem(key)` + minimal parse of an *allowlisted* key, in the builder. Never calls the game's loaders (§Stores), which may write. |
| Destructive loader | A loader with a write side-effect on a bad/empty store: `loadInventory` (`:4303` starter grant, `:4312` `.bak` quarantine), `loadBestBucket` (`:132` legacy seed write). Raw-peek exists to never invoke these. |
| Optimistic EMA | `fpsEma` (`:118-119`, updated `:7034`): 0.95/0.05 EMA of frame time capped at 0.5 s. "Optimistic" because it is a smoothed estimate updated only in `frame()`, stale while paused — labelled as such in every payload. |
| Boot block | The optional `boot` field: `__rswBoot`/`bootTimes.dump()` data if B0-instr has landed, else `null` (§Boot block). Diagbtn reads it; it never creates it. |
| Fallback chain | clipboard → textarea `execCommand` → visible selectable textarea → explicit download (§Clipboard). Each leg runs only on the previous leg's failure. |

## Pause-panel audit at `33ca7a0` (file:line)

| Element | Site [C] | Consequence for this slice |
|---|---|---|
| Static panel | `index.html:166-204` (`#pause .panel`: Resume/Restart/Quit `:169-171`, vehicle rows `:172-191`, emotes `:192-196`, Extras/Photo `:197-200`, Credits `:201`, note `:202`) | Static HTML stays untouched (all three JS-built precedents keep it so). Diag button goes after Credits at panel end. |
| Panel CSS | `index.html:80-85` (max-height `100dvh-32px`, `overflow:auto`), `:91-92` (`.panel button` block, 46 px), `:95-97` (`.row`) | A plain JS-built `<button>` inherits ≥44 px touch target free. Panel scrolls — anything appended needs §Risks 8. |
| Rider menu (template) | `buildRiderMenu()` `web/game.js:1233-1263`: guard `panel.querySelector('[data-rider]')` `:1235`, `createElement` h2/row/buttons `:1236-1247`, `aria-label` `:1244`, anchor-after-vehicle-row else `appendChild` `:1248-1256`, called once `:1263` | Copy this skeleton verbatim; swap anchor + handler. Re-entry guard is load-bearing (script is a module, built once, but the guard is the house proof). |
| Challenges menu | `buildChallengesMenu()` `:1394-1422`, anchored after Rider row `:1412-1420`, called `:1422` | Second precedent for anchoring after the previous JS-built section. |
| Build-base entry | `pauseBuildBtn` `:5187-5196`: `createElement('button')`, click → `toggleBuildMode()`, `panel.appendChild(btn); panel.appendChild(hint)`; hint is `aria-live="polite"` `:5192` | **Creation site chosen here** (§Button): all closure state the payload needs (`govStep` `:2195`, `INV_KEY` `:4281`, `SURV_KEY` `:4314`, base keys `:4531`) is already defined by `:5196`, so no TDZ hazard. Status line copies the aria-live hint pattern. |
| Pause open/close | `pauseScreen` `:37`; `classList.add/remove('open')` `:2847,5912,6055,6069,6076,6093` | Button lives inside the panel; its handler must **not** call `resumeGame`/`toggleBuildMode` — copy only. |
| Governor state | `govStep/govLowT/govShadowOff/govPrSteps/govLampOff` `:2195-2196`; `govSteps()` `:2198-2206`; steps in `tickGovernor()` `:2219-2244` (pixelRatio rungs → lamp off → shadows off) | Payload reads these primitives + `renderer.getPixelRatio()` directly (same closure). `<28 fps for 4 s` threshold `:2223-2225` is documented in the payload label. |
| Renderer | created `:274-275` (pixelRatio capped 1.5 coarse / 2 fine), `window.__rsw={renderer,scene,camera}` `:286` with the comment "renderer.info gives submitted tris/calls" `:285` | `renderer.info.render/memory` are the payload source — primitives only (§Privacy). |
| fps EMA | decl `:118-119`; update in `frame()` `:7034` (`fpsTimeEma*0.95+m*0.05`, cap 0.5 s); HUD display `:5559`; governor consumes it `:2223` | At pause-open the EMA is the last *playing* estimate. Payload field is named `fpsEmaOptimistic` and carries `fpsLabel` + `state.mode` so a reader never mistakes it for a paused-state measurement. |
| World-load flags | rects race tags `window.__rswRectsSource` `:7080-7081`, copied into census meta `:3465`; `__rsw.blenderMap` `:2373`; `__rsw.instancing` `:2406-2414`; `__rsw.townMeshes` `:7096`; `__rsw.collisionDropped` `:2339`; guardCensus `:3833` | All boolean/length/string reads in payload. Objects themselves never serialised (copyprobes: most are live handles). |
| Stores (allowlist) | best `:121-122` (`rsw.best.<bucket>.e3`, legacy `rsw.best` `:130`); rider `:952`; challenges `:1289`; photo `:1305`; inventory `:4281` (+`.bak` `:4312`); survival `:4314`; base sites/gates `:4531-4532`; legacy base peek `:5344` | §Stores is built from exactly these keys. No `localStorage.length`/`key(i)` enumeration. |
| Download precedent | `saveShot()` `:5399-5411`: render, `a.download=…`, `body.appendChild`, `a.click()`, `a.remove()`, button text "Saved ✓" reverted after 1500 ms | Last-resort download leg + status-text revert timing copy this. |
| Bootmarks (not landed) | `__rswBoot`/`__rswMark`: 0 hits today [C]; spec'd shape bootmarks §Shim (`stage/armed/marks/dump()`) | Payload `boot` block is conditional (§Boot block); absent ⇒ `null`, never a fabricated object. |

## Spec per piece

### 1. Button creation site (after `pauseBuildBtn`, `:5196`)

```diff
   const panel = pauseScreen.querySelector('.panel');
   if (panel) { panel.appendChild(pauseBuildBtn); panel.appendChild(pauseBuildHint); }
 }
 
+// Copy-diagnostics (diagbtn S): JS-built pause entry after Build base, like
+// the Rider menu (:1233) — index.html untouched, .panel button styles apply.
+// Click builds the payload and copies it; it never resumes or toggles play.
+function buildDiagButton() {
+  const panel = pauseScreen ? pauseScreen.querySelector('.panel') : null;
+  if (!panel || panel.querySelector('[data-diagbtn]')) return;
+  const btn = document.createElement('button');
+  btn.dataset.diagbtn = '1';
+  btn.textContent = 'Copy diagnostics';
+  btn.setAttribute('aria-label', 'Copy diagnostics to clipboard');
+  btn.addEventListener('click', copyDiagPayload);
+  const status = document.createElement('div');
+  status.id = 'diag-status';
+  status.className = 'small';
+  status.setAttribute('aria-live', 'polite');
+  panel.appendChild(btn);
+  panel.appendChild(status);
+}
+buildDiagButton();
+window.__rsw.diagPayload = buildDiagPayload; // OBSERVE copy probe (copyprobes C-tier)
```

Notes: placement after `:5196` (not after Rider `:1263`) is deliberate — every
closure variable the builder reads (`govStep`, store keys) is initialised by
then, and `pauseBuildBtn` already establishes "appended at panel end" as the
late-section precedent. The `__rsw.diagPayload` export is one named *observe*
function (fresh object per call, primitives only); it must be added to the
copyprobes classification table in the same diff or that tripwire goes red by
design [copyprobes §Slices S].

### 2. Payload builder — schema v1

`buildDiagPayload()` is called **synchronously inside the click handler**
(§Clipboard) and returns a fresh plain object. Each section is wrapped so one
unavailable source contributes `{…:'unavailable'}` instead of throwing the
whole copy. Size target < 8 KB JSON (marks ≤14 + summaries keep it there).

```js
buildDiagPayload() -> {
  schema: 'rsw-diag-v1',
  t: <ms since nav start, performance.now() rounded>,      // no wall clock/TZ
  build: {
    three: THREE.REVISION,                                  // :286-era vendored r169
    era: BEST_ERA,                                          // 'e3', :121
    id: window.__rswBuildId || null,                        // future stamp if ever added; absent today
    resources: [{file:'game.js', bytes}, …],                // resource-peek, below
    instParam: <URLSearchParams(location.search).get('inst') || null>,  // :2382 precedent; values of other params NEVER copied
    hasQuery: <bool> },
  device: {
    uaFamily: 'ios-safari'|'android'|'desktop'|'other',     // derived locally; raw UA never copied
    coarsePointer: matchMedia('(pointer: coarse)').matches, // :275
    maxTouchPoints: navigator.maxTouchPoints || 0,
    hardwareConcurrency: navigator.hardwareConcurrency || null,  // null on Safari — legal
    deviceMemoryMb: navigator.deviceMemory || null,              // null on Safari — legal
    dpr: window.devicePixelRatio || 1,
    viewport: [innerWidth, innerHeight],
    visualViewport: [vv.width, vv.height, vv.scale] or null,
    screen: [screen.width, screen.height],
    standalone: matchMedia('(display-mode: standalone)').matches },
  perf: {
    fpsEmaOptimistic: Math.round(fpsEma) || null,           // :7034 EMA
    fpsTimeEmaMs: Math.round(fpsTimeEma*1000) || null,
    fpsLabel: 'optimistic EMA (0.95 frame-time, cap 0.5s); not a paused measurement',
    mode: state.mode, timed: state.timed, survival: state.survival },  // :107-113
  governor: {
    step: govStep, pixelRatio: renderer.getPixelRatio(),   // :2195, :2219-2244
    steps: govSteps(), shadowOff: govShadowOff, lampOff: govLampOff, lowT: +govLowT.toFixed(2) },
  renderer: {
    pixelRatio: renderer.getPixelRatio(),
    drawCalls: renderer.info.render.calls, triangles: renderer.info.render.triangles,
    lines: renderer.info.render.lines, points: renderer.info.render.points,
    geometries: renderer.info.memory.geometries, textures: renderer.info.memory.textures,
    programs: renderer.info.programs ? renderer.info.programs.length : null },
                                     // count only — never the programs array itself
  world: {
    rectsSource: window.__rswRectsSource || 'unknown',      // :7080-7081
    blenderMap: !!window.__rsw.blenderMap,                   // :2373
    instancing: <primitives copied from __rsw.instancing fields, or null>,
    townMeshes: townMeshes.length,                           // :7096
    collisionDropped: (window.__rsw.collisionDropped||[]).length,  // :2339
    guardCensus: window.__rsw.guardCensus ? { rectsLoaded, rectsN, osmN, bGridN } : null },  // :3465/:3833 meta primitives
  boot: <§Boot block, or null>,
  stores: <§Stores allowlist summaries>,
  vehicle: { type: player.type, vehType: player.vehType, rider: currentRider, buildMode: !!buildMode }
}
```

Resource-peek fingerprint: `performance.getEntriesByType('resource')` in
try/catch, filtered to basenames in `{game.js, three.module.js, credits.js,
town.json, blender_buildings.json, ground.json}`, `bytes = decodedBodySize ||
transferSize || 0`, URL reduced to basename (query stripped). Best-effort by
construction: iOS may report 0 — `0` means "unseen", never "0-byte file", and
`build.id:null` is the honest default until a stamp exists. No hash is
invented client-side.

### 3. Stores — raw-peek allowlist (summaries only)

Helper contract: `peek(key)` = try `localStorage.getItem`, return
`{present, bytes: raw.length, json: 'ok'|'bad'|'n/a'}`; SecurityError ⇒
`{present:'unavailable'}`. **Never** `setItem`/`removeItem`, never
`localStorage.length`/`key(i)`, never any `load*`/`save*` function.

| Key (site) | Payload summary |
|---|---|
| `rsw.best.timed.e3` / `.free.e3` / legacy `rsw.best` (`:121-130`) | `{present, value:<int\|'bad'>}` via `parseInt` on the raw string only — **not** `loadBestBucket` (writes seed `:132`) |
| `rsw.rider` (`:952`) | `{present, value: <A–E\|'other'>}` |
| `rsw.challenges` (`:1289`) | `{present, bytes, keys:<n>, max:<largest numeric value or null>}` |
| `rsw.photo.v1` (`:1305`) | `{visited:<n>, tourRuns, cosmeticUnlocked:<bool>}` — counts/flags, not the raw object |
| `rsw.inventory.v1` (`:4281`) | if parseable && `version===1`: `{version:1, wood, cloth, metal}` (own-save numbers, the corrupt-save diagnostic); else `{present, bytes, corrupt:true}` |
| `rsw.inventory.v1.bak` (`:4312`) | `{present, bytes}` only |
| `rsw.survival.v1` (`:4314`) | if parseable: `{version, day, emptied:<n>, objIndex, lastReport:{reason:<≤32c>, day}\|null}` — **not** `loadSurvivalStore()` (`:4355`, synthesises a default day via the `survivalDay` bridge `:4780`) |
| `rsw.base.sites.v1` (`:4531`) | `{sites:<n>}` (key count of parsed object; ids not copied) |
| `rsw.base.gates.v1` (`:4532`) | `{sites:<n>, gates:<total key count>}` |
| `rsw.base.v1` (`:5344`) | `{present, bytes, json}` only |

### 4. Clipboard fallback chain (iOS Safari user-gesture rules)

`copyDiagPayload()` — the click handler. Rule zero: **build + `JSON.stringify`
synchronously, before any `await`/promise**, so transient activation is spent
on the copy attempt, not on payload construction.

```js
function copyDiagPayload() {
  const btn = …; const status = document.getElementById('diag-status');
  let text = '';
  try { text = JSON.stringify(buildDiagPayload()); } catch (e) { /* status: 'Diagnostics unavailable' */ return; }
  const done = msg => { if (status) status.textContent = msg;
    const old = btn.textContent; btn.textContent = 'Copied ✓';
    setTimeout(() => { btn.textContent = old; }, 1500); };   // :5409-5410 precedent
  // Leg 1: async clipboard, attempted immediately inside the gesture.
  if (window.isSecureContext && navigator.clipboard && navigator.clipboard.writeText) {
    navigator.clipboard.writeText(text).then(() => done('Diagnostics copied'),
      () => textareaFallback(text, done, status, btn));
  } else textareaFallback(text, done, status, btn);
}
function textareaFallback(text, done, status, btn) {
  const ta = document.createElement('textarea');
  ta.readOnly = true; ta.value = text;
  ta.style.cssText = 'position:fixed;left:-9999px;top:0;font-size:16px;opacity:0.01;';
      // off-screen but NOT display:none (iOS refuses hidden selects); 16px stops zoom
  document.body.appendChild(ta);
  let ok = false;
  try { ta.focus(); ta.select(); ta.setSelectionRange(0, text.length);
        ok = document.execCommand('copy'); } catch (e) { ok = false; }
  ta.remove();
  if (ok) { done('Diagnostics copied'); return; }
  // Leg 3: leave the text selectable in the panel — long-press copy is the iPhone path.
  const ta2 = …; // same element, appended into the panel, visible, readonly
  if (status) status.textContent = 'Copy blocked — long-press the text to copy it';
  // Leg 4: explicit download affordance appears only in this state (saveShot pattern :5402-5407)
}
```

Download leg: created only after legs 1–3 fail, as a second tap target under
the visible textarea — `Blob([text],{type:'text/plain'})`,
`a.download='rsw-diag.txt'`, append/click/remove (`:5405-5407`). iOS Safari may
open it in a share/preview sheet instead of saving silently; that is accepted
and stated in the status line. No leg ever retries on a timer: a delayed retry
has no user gesture and will fail the same way, slower.

### 5. Boot block inclusion (B0 lane)

```js
boot: (window.__rswBoot && typeof window.__rswBoot.dump === 'function')
  ? (() => { try { const d = window.__rswBoot.dump();
      return { stage: window.__rswBoot.stage, armed: !!window.__rswBoot.armed,
               endpoints: d.endpoints, measures: d.measures,
               marks: d.marks.length }; } catch (e) { return { unavailable: true }; } })()
  : null,
```

Contract: diagbtn **reads** `__rswBoot` (or its `__rsw.bootTimes` alias,
bootmarks §Measures) and never creates, marks, or resets it — the shim owns
that object (watchdog S1). `dump()` is lazy by spec (0 boot cost), so calling
it at click time is the sanctioned read. Free-text `culprit`/`msg` fields are
deliberately **excluded** (error strings can carry URLs); `stage`/`armed`/
endpoints/measures are the diagnostic payload. If B0 has not landed, `boot`
is `null` and the rest of v1 is unchanged — additive within v1, schema string
stays `rsw-diag-v1`.

### 6. Privacy no-leak rules (binding on the builder)

- **Allowlist, never enumerate:** only the §Stores keys and §Payload fields
  above. No `localStorage` enumeration, no `document.cookie`, no other origin
  data. A future secret-bearing key cannot leak through a builder that never
  lists keys.
- **No raw UA, no full URL:** UA reduced to `uaFamily` locally; `location`
  contributes only the `inst` param value + `hasQuery` bool (`:2382`
  precedent). Query values, fragments, and paths are never copied.
- **No position/score/save dumps:** player x/y, score, health, base layouts,
  gate keys, site ids, and `lastReport.lines` (free text) are excluded;
  counts/flags/numbers that diagnose corruption are included.
- **No network, ever:** builder reads memory + `getItem` + resource entries
  already loaded. No `fetch`/XHR/beacon at build or click time. The button
  **never auto-sends** — the user's paste into chat/mail is the only egress,
  and the tap is the consent.
- **Time is relative:** `t` is ms-since-navigation, not wall clock — no
  timezone or locale leak. (`t0` epoch mixing across bootmarks clocks is a
  B0-instr concern; diagbtn only forwards `dump()` output as-is.)

## Top risks

1. **iOS gesture loss.** Building the payload after an `await`, or retrying
   `writeText` on a timer, spends/dies without transient activation — Safari
   rejects. Mitigation: synchronous build-first (§Clipboard rule zero) +
   visible-textarea leg that needs no permission at all.
2. **`execCommand('copy')` is deprecated and flaky on iOS.** It may return
   false or throw despite correct selection. Mitigation: it is leg 2 of 4,
   never the only path; leg 3 (visible selectable textarea) is the proof path.
3. **fps misread as measurement.** `fpsEma` is stale-at-pause by construction
   (`:7034` only in `frame()`; governor already treats it as a playing signal
   `:2223`). Mitigation: field name `fpsEmaOptimistic` + `fpsLabel` + `mode`
   in every payload — a reader who quotes the number without the label has
   been warned in-band.
4. **Renderer.info staleness.** Values are from the last completed render
   (three resets per render); while paused they describe the frozen frame,
   not live load. Same in-band honesty: `mode` field sits next to them.
5. **Fingerprint false precision.** Resource sizes are 0/opaque on some iOS
   paths; presenting them as a build hash would manufacture mismatches.
   Mitigation: `unknown`/`0` semantics stated (§Payload), `id:null` default,
   no client-side hash invented.
6. **Accidental destructive load.** The obvious implementation — call
   `loadSurvivalStore()`/`loadInventory()` for "current values" — writes
   (starter grant `:4303`, `.bak` `:4312`, best-seed `:132`) or synthesises
   defaults that then get saved by the next real save. Mitigation: raw-peek
   only (§Stores) + tripwire (#2 proof) + corrupt-store before/after proof.
7. **Unreachable exactly when most wanted.** If `game.js` dies at graph/fetch
   stage, there is no pause panel and no button — the watchdog banner (S1)
   owns that path and must carry its own boot dump. Diagbtn v1 covers the
   alive-game failures (governor, world flags, corrupt stores). Do not sell
   it as a boot-failure tool.
8. **Below the fold.** Panel scrolls (`index.html:80-81`); an end-appended
   button + status may sit off-screen at 390×844 until scrolled, and the
   "Copied ✓" flash could be missed. Mitigation: status is `aria-live` and
   persists (not only the 1.5 s button flash); proof requires the full
   pause→scroll→tap→paste flow on the phone, not a desktop shortcut.
9. **Mixed-age cache skew.** Watchdog §7: per-URL cache expiry can pair old
   `game.js` with new data. The resource-peek fingerprint makes skew visible
   but cannot fix it (pairing is offline-lane work) — payload readers must
   treat a skew signature as "reload/redeploy", not a game bug.

## Slice order vs bootmarks/watchdog

| Order | Slice | Content | Exit |
|---|---|---|---|
| 1 (together) | **S1+B0-instr** (bootmarks §Slice order) | Watchdog shim owns `__rswBoot`; B0 marks + lazy `dump()`. Diagbtn then reads real boot data from day one. | Bootmarks proof bar; healthy boot unaffected. |
| 2 | **Diagbtn S (this spec)** | Button + builder + fallback chain + `__rsw.diagPayload` probe, one `game.js` block after `:5196` + tripwire test. Reads `boot` if present, `null` otherwise. | §Proof bar. |
| 2′ (fallback) | Diagbtn before B0 | Lands §1–§6 with `boot:null` branch only. Acceptable, but the iPhone paste proof must be **re-run** after B0 lands (payload shape grows). | Same proof bar, boot leg marked absent. |

Order rule: diagbtn never creates `__rswBoot`, never calls `__rswMark`, never
competes with the shim for the object (bootmarks §Slice-order rule). It is a
pure consumer — which is why 2′ is safe and 2 is preferred.

## Proof bar (binding unless marked)

1. **No-leak (static tripwire, `tests/test_diagbtn.py`, new):** payload-builder
   region contains no `userAgent` value copy (only the family derivation), no
   `location.href`, no `document.cookie`, no `localStorage.length`/`.key(`,
   no `fetch(`/`XMLHttpRequest`/`sendBeacon`; every `getItem` key is in the
   §Stores allowlist; schema string `rsw-diag-v1` and `fpsLabel` present.
2. **No-destruction (static + run):** builder region contains no
   `setItem`/`removeItem`/`clear()`, no `loadInventory`/`loadSurvivalStore`/
   `loadSiteArchives`/`loadBest`/`loadGateState` calls. Run control: seed
   corrupt `rsw.inventory.v1` + valid-but-odd `rsw.survival.v1` in a scratch
   profile → build payload ×3 → both raw strings byte-identical after, no
   `.bak` created, no starter grant written.
3. **No-network (run):** network log across build+click is empty (zero
   requests); static grep from #1 is the standing guard.
4. **Copy semantics (copyprobes proof #1):** mutate every field/array of a
   `__rsw.diagPayload()` return → next call byte-identical structure, game
   state unchanged; payload is primitives-only (no `Three`/DOM refs survive
   `JSON.stringify` round-trip — asserted by the round-trip itself).
5. **iPhone paste (primary target, boss device Safari 390×844):** pause →
   scroll → tap "Copy diagnostics" → paste into Notes/Messages contains
   `rsw-diag-v1` with `boot` block (post-B0) or `boot:null` (pre-B0, stated).
   With clipboard denied/non-secure context: visible textarea appears,
   long-press copy + paste works. Download leg (forced-failure control)
   opens/saves `rsw-diag.txt`. Desktop/headless copy success is supporting
   evidence only, never the verdict (repo phone rule).
6. **No regression:** pause panel fully usable (Resume/Restart/Quit, vehicle
   rows, Rider, Challenges, Build base all still work); healthy boot has zero
   console errors with the button built; payload JSON < 8 KB; button is
   46 px (`.panel button`) and the re-entry guard means a second
   `buildDiagButton()` call adds nothing.
7. **Negative control:** throwaway build with the builder mutated to call
   `loadInventory()` on a corrupt store **must FAIL** #2 (raw string changed /
   `.bak` appears). A tripwire that passes this proves nothing. Control
   tree discarded, uncommitted.

## Limits of this audit

Static reads only at `33ca7a0` (`index.html` panel/shim/CSS, `web/game.js`
Rider/Challenges/Build menus, governor, renderer, fps EMA, boot tail,
store loaders, `saveShot`); no browser, network, or phone run. Clipboard
leg behaviour on current iOS Safari, `performance.mark` variance, and
resource-entry sizes remain [U] until the §Proof #5 phone pass. Diff
snippets NOT applied.
