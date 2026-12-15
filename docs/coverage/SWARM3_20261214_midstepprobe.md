# SWARM3 — Mid-step snapshot probe additions spec (`__rsw.compareState()`)

Date: 2026-12-14 · Junction `rogersville-world` only · Game HEAD `52dbde2`
(verified at authoring: `git rev-parse --short HEAD` = `52dbde2`, "guard
census probe (inert)"). **Spec only — no browser, no code edits; all
snippets NOT applied.** Parent lanes: `SWARM3_20261214_forbidwrite.md`
(`saved`/`origin` not probe-readable mid-step, exit-based asserts only,
`:29-35` + runtime snap `:337-355`), `SWARM3_20261214_showstation.md`
(display-only `showStationAt()` contract, S→M→L), `SWARM3_20261214_cmpadvance.md`
(state audit + invariants I1–I9), `SWARM3_20261214_testpages.md` §3
(real-game harness lane is separate from synthetic pages).

## Verdict

**GO for a pre-S probe slice P (one assignment + one small static test);
NO-GO for any live-reference exposure, NO-GO for bundling P into the S
extraction commit, NO-GO for new funnel state.** At HEAD `52dbde2`
`compareState` has **0 hits** in `web/` (grep-verified, with
`showStationAt`/`compareStep`), and the only compare-adjacent probe is
`__rsw.photoTour()` (`web/game.js:5409`). Mid-step, a harness today can
read `state.mode` and stamp state but **cannot** read `compare.saved`
(pose `:2811`) or `compare.origin` (`:2814`) — the two fields the S
extraction must not overwrite — so forbidwrite's runtime layer asserts
them only at exit (pose restore + origin screen reopen). P closes
exactly that hole with one copy-returning function next to
`photoTour()`:

```js
window.__rsw.compareState = () => ({ active, saved, origin, index, pos, len, spot, stamp });
```

every nested object freshly copied, primitives elsewhere, zero writes,
zero game-code callers, zero per-frame cost when uncalled. Landing P
**before** S (not with/after it) gives S a bisectable baseline: today's
advance is first proven mid-step at HEAD, then the extraction must
preserve the same snapshot invariants (only the raw `index` invariant
changes era, §Schema). The static forbidwrite scan and the runtime
snapshot stay separate layers — P does not weaken the display-only
contract, because the forbidden-write scan is scoped to the helper
body, while the probe legitimately *reads* `compare.saved` outside it.

## Glossary (6)

| Term | Meaning here |
|---|---|
| Snapshot | One `__rsw.compareState()` call result: a fresh plain object graph describing `compare` + stamp at that instant; discarded copies mutate nothing |
| Anchor | Pre-entry expected values captured by the harness *before* first entry (`saved` = pre-entry player pose, `origin` = entry mode, stamp, stored bytes); every mid-step snapshot is compared to the anchor, never merely to the previous snapshot |
| Funnel state | The post-`leaveCompare()` tuple readable from existing fields (`active:false, saved:null, origin:null`, `index`/`spot` retained) — derived, no new exit counters/state |
| Era | Pre-S (unbounded `index`, `:2829-2830`) vs post-S (normalised `index=(pos+1)%len`); all fields except `index` have era-invariant semantics |
| Mutation handle | Any returned reference aliasing live game state (`compare`, `compare.saved`, `compare.spot`, `photoLife`); P must return none at any depth |
| Inert | Uncalled: one closure assignment at load, no per-frame work, no rnd draws, no DOM/storage reads; called: allocation only, still zero writes/draws |

## Probe audit (HEAD `52dbde2`, grep/read-verified)

### What the harness can read today vs the mid-step gap

| Surface | Evidence | Mid-step value |
|---|---|---|
| `window.__rsw = {renderer, scene, camera}` | `web/game.js:271` | probe root only |
| Live refs `player, town, rigs, state, input, …` | `web/game.js:2436-2439` (`Object.assign`) | `state.mode` + player pose readable (and already mutable — pre-existing accepted probe power, not P's to widen) |
| Probe block: live `state` re-assign, `manual`/`grind` live getters | `web/game.js:5401-5403` | pattern precedent for *live* getters — explicitly unsuitable here (§Rejected) |
| `chalRun()` returns live object; `chalDone()` copies array | `web/game.js:5404-5406` | mixed precedent; `chalRun` shows why "function returning object" alone is not copy-safe |
| `photoTour()` → `{run:[...photoRunVisited], life: JSON deep copy}` | `web/game.js:5409` | **stamp-state read already exists and is copy-safe** — P reuses it verbatim as nested `stamp`, never re-derives it |
| `gateState()` → JSON deep copy | `web/game.js:5320` | closest precedent for P's copy-returning shape |
| `buildMode()` getter | `web/game.js:5288` | harness composite snap reads it outside P (P carries no mode/build fields) |
| `compare` / `saved` / `origin` / `index` / `spot` on `__rsw` | **absent** (grep: no `__rsw.compare*` in `web/`) | the gap P fills — forbidwrite `:352-355` exit-only asserts are the workaround today |

### Compare state P would expose (sources, writers, funnel)

| Field (source) | Written | Cleared / retained | Read by game |
|---|---|---|---|
| `compare` init `{active:false,index:0,spot:PHOTO_SPOTS[0],saved:null,origin:null}` `:2773` | — | `index`/`spot` never cleared (survive exit) | — |
| `saved` (pose copy `{x,y,h}`, fresh object) | `:2811` only under `if (!compare.active)` `:2810` | `null` at `:2788` inside funnel `if (compare.saved)` `:2782` | restore `:2783-2785` |
| `origin` (entry `mode` string) | `:2814`, same guard | `null` at `:2781` (unconditional once active) | `resumeGame` capture `:6042` **before** funnel `:6043`, routing `:6044-6054` |
| `active` | `true` every entry `:2831`; `false` sole site `:2780` | funnel `leaveCompare()` `:2778-2800`; callers `resumeGame` `:6043`, `startRun` `:5886` (restore-then-`placePlayer` `:5887`), `quitToTitle` `:6062`, drive-input wake `:6240` (dead while paused) | stamp gate `:1310`, camera `:6640`, build gate `:5185` |
| `index` (raw) | `+= 1` unbounded `:2830`; pick `index % len` `:2829` | never reset | next entry picks `:2829` |
| `spot` (live `PHOTO_SPOTS` entry ref) | `:2832` every entry | retained after exit | camera derefs `spot.x/y/yaw` every frame `:6641-6646` — a live spot ref in a snapshot = camera-input mutation handle |
| Stamp: `photoLife`/`photoRunVisited` (init `:1286-1287`, load `:1296-1300`) | own-motion only, triple gate `:1310`, writes `:1314-1327`, persist `rsw.photo.v1` `:1304`, per-run reset `:1372` | lifetime never resets | caption suffix read `photoLife.visited.includes(spot.n)` `:2845`; probe read `:5409` |
| Entry refusals before any mutation (`loading` `:2806`, `buildMode` `:2807`) | — | — | P is how T8 proves "zero delta" incl. `index` |
| `PHOTO_SPOTS` shape/len | generated `web/photo_spots.js:3-114` (`n,name,x,y,lat,lon,yaw,face,shoot`), len **10** (count-verified) | — | `spot.n` passthrough absorbs any future slug migration verbatim |

## Snapshot schema spec (diff-ready, NOT applied)

### P-slice diff (the whole game-code change)

Placement: immediately after `photoTour()` in the probe block
(`web/game.js:5409`, block `:5401-5411`) — same neighbourhood, same
conventions, far from the guard block `:2805-2849` and the funnel
`:2778-2800`, which P must not touch.

```js
window.__rsw.photoTour = () => ({ run: [...photoRunVisited], life: JSON.parse(JSON.stringify(photoLife)) }); // :5409 existing
// Read-only compare snapshot for headless probes: fresh copies only, no live handles.
window.__rsw.compareState = () => ({
  active: compare.active,
  saved: compare.saved ? { x: compare.saved.x, y: compare.saved.y, h: compare.saved.h } : null,
  origin: compare.origin,
  index: compare.index,
  pos: PHOTO_SPOTS.indexOf(compare.spot),
  len: PHOTO_SPOTS.length,
  spot: compare.spot ? { n: compare.spot.n, name: compare.spot.name, x: compare.spot.x, y: compare.spot.y, yaw: compare.spot.yaw } : null,
  stamp: window.__rsw.photoTour(),
});
```

Notes the patcher must keep: (1) `stamp` calls `photoTour()` at *call*
time, so definition order vs `:5409` is irrelevant after load — but
keep the line adjacent anyway; (2) `spot`/`saved` are **picked-field
copies**, not `{...compare}` shallow spreads (a shallow copy would
alias the nested `saved`/`spot` objects — the exact mutation handle
this spec forbids) and not `{...compare.spot}` (would also leak
`lat/lon/face/shoot` generator fields the snapshot does not need);
(3) the ternary guards mean the probe **cannot throw on a poisoned
`spot`** (`undefined` from a bare-`%` Prev bug): it reports
`spot:null, pos:-1` as diagnostic evidence instead of masking the real
crash at `:6641-6646` with a probe TypeError; (4) no `v` version
field — match `photoTour()` precedent; the contract is additive-only
(see Risks).

### Field table

| Field | Type / copy semantics | Source | Mid-step invariant (harness asserts vs anchor) |
|---|---|---|---|
| `active` | boolean primitive | `:2773/:2831/:2780` | `true` after entry, stays `true` across every advance/step |
| `saved` | `{x,y,h}` **fresh copy** or `null` | `:2811` | deep-equal to anchor (pre-entry pose) after every step — the assert impossible today |
| `origin` | string \| `null` primitive | `:2814` | unchanged across steps; ∈ `{play,title,paused,over}` while active |
| `index` | number primitive, **raw verbatim** | `:2830` (pre-S) | era-dependent only: pre-S monotonic `+1`/step, unbounded; post-S `index === (pos+1)%len`. Probe must never modulo it — normalising in the probe would hide the S off-by-one it exists to catch |
| `pos` | derived `indexOf(compare.spot)`, `-1` if poisoned | `:2832` ref | the station actually shown; era-invariant anchor alongside `spot.n` (reorder-robust pair) |
| `len` | number primitive | `PHOTO_SPOTS.length` | prevents harness hardcoding `10` at wrap asserts |
| `spot` | `{n,name,x,y,yaw}` **fresh picked copy** or `null` | `:2832` | `n`/`pos` advance/wrap per step; `x/y/yaw` cross-check vs player teleport `:2833-2835` |
| `stamp` | `photoTour()` shape, already deep-copied | `:5409` over `:1286-1327` | deep-equal to anchor across all steps; changes **only** on own-motion stamp (positive control) |

Funnel state needs **no extra field**: post-exit, the same snapshot
must read `{active:false, saved:null, origin:null}` with
`index`/`pos`/`spot`/`len`/`stamp` retained from the last mid-step
snapshot (`leaveCompare()` never touches `index`/`spot`, `:2778-2800`).
Exit *reason* (resume vs restart vs quit vs drive-wake) is test input
the harness itself drove, not game state — P records none of it.

### Explicitly out of the snapshot (minimal surface)

- No `mode`, screens, `body` class, `buildMode`: already readable via
  `__rsw.state` (`:2437/:5401`), DOM, `__rsw.buildMode()` (`:5288`);
  forbidwrite's composite `snap()` (`:338-348`) keeps composing them.
  Duplicating them into P would create a second, drifting read path.
- No `localStorage` read: stored-bytes compare stays harness-side
  (`rsw.photo.v1`); P reads in-memory state only, like `photoTour()`.
- No DOM (`cmp-info` text): L-slice caption furniture, not state;
  screenshots + DOM reads remain the visual layer.
- No `lastExit`/`exitCount`/`enteredAt`: would require writes inside
  the sole funnel `:2778-2800` (forbidwrite `[funnel]` territory) and
  a clock — new behaviour to save harness bookkeeping it already has.
- No mutation helpers of any kind (`setSaved`, `forceStation`, …):
  `__rsw.player`/`state` already grant raw power (`:2436-2439`); P adds
  zero new write capability, so a passing traverse cannot have been
  faked through the probe itself.

### Rejected alternatives

| Alternative | Why rejected |
|---|---|
| `__rsw.compare = compare` (shortest, 1 line) | live handle at every depth: harness (or a stray assignment) can rewrite `saved`/`origin`/`spot` and fake or corrupt the very invariants under test; `spot` alias feeds the camera `:6641-6646` |
| `Object.defineProperty` getter returning `compare` (manual/grind precedent `:5402-5403`) | same live-ref problem; a getter returning the live object is a handle with extra steps |
| Getter returning a copy per access | copy-safe, but breaks the `photoTour()`/`chalDone()` call-pattern harness code already uses, and hides *when* the snapshot was taken; explicit call = snapshot moment |
| `{...compare}` shallow copy | aliases nested `saved` and `spot` — mutation at depth 2 reaches live state (Risk 2) |
| `JSON.parse(JSON.stringify(compare))` | silently drops an `undefined` poisoned `spot` key instead of reporting it; copies unneeded generator fields; picked copy + guards above are explicit |
| `Object.freeze`d copy | unnecessary (fresh graph already cannot reach internals) and hostile: harness cannot annotate its snapshot copies; freeze adds per-call cost for no isolation gain |
| Calling `photoTour()` separately instead of nested `stamp` | workable (no frame can interleave a synchronous evaluate pair, and the stamp gate `:1310` is shut while active) but two calls = two moments; nested `stamp` makes one call one atomic snapshot for one extra field |

### Inert cost

- Uncalled: exactly one function assignment during module evaluation
  in the `:5401-5411` block. No per-frame, per-step, or per-render
  work; game code never calls it (census proof below).
- Called: three small object allocations + `photoTour()`'s copies
  (~`len` integers) + one `indexOf` over `len`=10. No DOM, no storage,
  no toast, **no rnd draws** — the HEAD `52dbde2` census discipline
  ("zero rnd draws") is untouched however often a harness polls, and
  two fresh-context traverses must yield identical snapshot sequences.

## Harness consumption (testpage boundary)

- **Synthetic pages cannot consume P and should not gain it.** The 7
  `web/*_test.html` pages never load `game.js` (testpages glossary:
  own scene/DOM around one module), so `compareState` does not exist
  there; adding a fixture for it would test a copy, not the game.
- **Real-game harness** (Playwright against `index.html`, repo-root
  server, the testpages §3 transport pattern adapted to its separate
  real-game lane): poll `typeof window.__rsw.compareState === 'function'`
  as the readiness predicate (never sleep-based), then read snapshots
  synchronously at step boundaries — `compareSpot()`/the future
  `showStationAt()` are synchronous, so the snapshot immediately after
  the triggering `evaluate`/tap is the mid-step state, no RAF wait,
  no per-frame polling.
- Composite mid-step assert upgrades forbidwrite's `snap()` by
  replacing its exit-only `saved`/`origin` gap:

```js
const snap = () => ({
  cmp: window.__rsw.compareState(),               // P: active/saved/origin/index/pos/len/spot/stamp
  mode: window.__rsw.state.mode,                  // :5401 live state, read-only use here
  body: document.body.className,
  screens: ['title', 'pause', 'over'].map(id => document.getElementById(id).classList.contains('open')),
  pauseHidden: document.getElementById('pause-btn').hidden,
  stored: localStorage.getItem('rsw.photo.v1'),   // byte-compare stays harness-side
  build: window.__rsw.buildMode(),                // :5288
});
```

Exit asserts (pose restored `dx,dy,dh < 0.01`, origin screen reopens)
are **retained, demoted from sole evidence to corroboration**: the
probe proves `saved`/`origin` were preserved mid-step; the exit
proves `leaveCompare()` actually consumed them.

## Top risks

1. **Era confusion on `index`.** Pre-S `index` is an unbounded counter
   (`:2830`, wraps only via `% len` at pick `:2829`); post-S it is
   `(pos+1)%len`. A harness asserting the wrong era for the slice
   under test false-reds (or worse, a modulo-happy probe/spec
   false-greens the S off-by-one). Mitigation: `index` raw, `pos` +
   `spot.n` as era-invariant anchors, era column in the proof bar;
   the patcher states the era in the run report.
2. **Copy too shallow.** `{...compare}` or returning `photoLife`
   directly aliases depth-2 state: `snap.saved.x = …` or
   `snap.stamp.life.visited.push(…)` would write live state and could
   both corrupt the game under test and fake a pass. Mitigation is
   the picked-copy construction above plus the depth-mutation
   negative control in the proof bar; the static test asserts the
   guard/copy needles are present.
3. **Self-consistency instead of anchor.** Comparing each snapshot to
   the *previous* snapshot passes slow drift (e.g. `saved` rewritten
   once at step 3 then stable). Every mid-step assert must compare
   `saved`/`origin`/`stamp` to the **pre-entry anchor**, and exit
   pose-restore remains mandatory corroboration.
4. **Poisoned-spot crash masking.** Post-M, a bare-`%` Prev bug makes
   `compare.spot === undefined`; an unguarded probe (`compare.spot.n`)
   throws inside the harness evaluate and hides the real fault
   (`spot.x` at the helper / camera `:6641`). The guards returning
   `spot:null, pos:-1` are load-bearing — do not "simplify" them away.
5. **Public-surface permanence.** `__rsw` ships on the public Pages
   site; probe names become de-facto API (cf. `photoTour()` shape
   consumers in the slugs lane). Additive-only evolution: never
   rename/retype a field (`spot.n` passes through verbatim, slug-safe);
   a breaking change lands with its harness updates in the same diff.

## Slice order vs showstation S

| Slice | Contents | Depends on |
|---|---|---|
| **P (this spec, first)** | `web/game.js` probe-block line(s) above + new `tests/test_compare_probe.py` (census `compareState` == 1 in `web/game.js` — definition only, game never calls it; body needles: picked `saved`/`spot` copies, `photoTour()` reuse, zero write patterns `compare.\w+\s*=`, `localStorage`, `document.`, `Math.random`). Runtime: C-only traverse rows vs anchor at HEAD (pre-S era table) | — |
| **S** | `showStationAt()` extraction (showstation §S) + `tests/test_showstation_forbidwrite.py` landing with it, its runtime `snap()` upgraded to the composite above. Guard block `:2806-2828` byte-present as before; `index` invariant flips to post-S era | P |
| **M** | `compareStep()` + nested `Shift+C`/repeat (showstation §M); T8 refusals now assert full-snapshot equality incl. `index`; Prev wrap rows assert `pos`/`spot` mid-step | S |
| **L** | cmpchrome remainder (bar, two-span caption, `body.cmp-mode`); probe untouched and unedited — DOM/class asserts stay harness-side; re-run P + forbidwrite statics because the helper body changes | M |

Why P before S, not bundled or after: bundled, a failing traverse
cannot attribute `saved` corruption to extraction-vs-probe, and the
S diff review (guard-block byte-presence) gains an unrelated hunk at
`:5409`; after S, the riskiest slice (guard migration) would land
proving `saved`/`origin` only at exit — exactly the weakness
forbidwrite flagged. P-first costs one extra tiny commit and buys a
HEAD baseline (`saved`/`origin` preservation is cmpadvance's
code-read PASS today; P makes it a measured one).

Diff hygiene: P = `web/game.js` probe block + the one test file only.
Funnel `:2778-2800`, entry block `:2806-2828`, stamp gate `:1310`,
camera branch `:6640-6651` byte-untouched by P.

## Proof bar (patcher runs; phone 390×844 headless Chromium, fresh context)

1. **Static:** `python -m pytest tests/test_compare_probe.py -q` green
   at P, then full `python -m pytest tests -q` green (no Blender). At
   S+, forbidwrite's test is additionally green with the upgraded
   runtime snap. Local mutation check (not committed): temporarily
   replace the picked `saved` copy with the live ref → depth-mutation
   runtime control (row 4) must go red; revert.
2. **P-at-HEAD runtime (pre-S era):** fresh profile
   (`localStorage` incl. `rsw.photo.v1` cleared), zero console/page
   errors. Init snapshot exactly `{active:false, saved:null,
   origin:null, index:0, pos:0, len:10, spot.n:1, stamp:{run:[],
   life:{visited:[],tourRuns:0,cosmeticUnlocked:false}}}`. Per entry
   origin (title/play/paused/over): capture anchor (`__rsw.player`
   pose via `:2437` read, entry mode, stamp, stored bytes), then
   after every `C` step assert `cmp.saved`/`cmp.origin`/`cmp.stamp`
   deep-equal anchor, `active===true`, `spot.n`/`pos` advance and
   wrap, `index` raw `+1` per step (pre-S), composite `snap()`
   unchanged in `mode/body/screens/pauseHidden/stored/build`.
   Screenshot each station ≥3.5 s after last tap.
3. **Funnel rows:** exit via resume / `R` restart (`startRun` `:5886`)
   / quit / drive-wake where reachable: post-exit snapshot
   `{active:false, saved:null, origin:null}` with `index/pos/spot`
   retained from last mid-step snapshot, stamp frozen; pose restored
   to anchor (`dx,dy,dh < 0.01`) and origin screen behaviour per
   showstation T1–T11.
4. **Copy-isolation negative control:** mutate a returned snapshot at
   depth (`saved.x`, `spot.x`, `stamp.life.visited.push(99)`), then
   re-read: next snapshot and live player pose byte-identical to
   before — any leak fails P regardless of traverse results.
5. **Refusal + positive controls:** `loading`/`buildMode` entry
   attempts leave the *full* snapshot deep-equal (incl. `index`);
   own-motion ride-in stamp **does** change `stamp` (and stored
   bytes), compare steps never do (showstation T9/T10 rows).
6. **Inertness:** `compareState()` called 1000× between steps →
   identical snapshots, zero console errors; two fresh-context
   traverses produce identical snapshot sequences (zero-rnd /
   determinism evidence); `grep -c compareState web/game.js` == 1.
   Fail any row ⇒ slice stops; fix only what the failure shows.

Skipped this lane (by brief): browser runs, any code edit, on-device
verification. Risk the boss must know: `compareState` does not exist
at HEAD `52dbde2`, so every mid-step `saved`/`origin` assert above is
red-by-design until P lands — and P proves preservation only when
asserted against the pre-entry anchor plus exit corroboration, never
snapshot-vs-snapshot alone.
