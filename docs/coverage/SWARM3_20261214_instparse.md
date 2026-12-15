# SWARM3 2026-12-14 — `?inst=` parser hardening spec

Scope: design only. No browser run, no code edits, no GLB parse. Verified at
junction HEAD `93fc92e`: `web/game.js` loader parser + HUD/toast paths,
`web/instancing.js` opt sanitizers, `index.html` toast/overlay stacking,
prior `SWARM3_20261214_cellsweep.md` (sweep design) and
`SWARM3_20261214_failures.md` (HUD rules). Legacy parser behaviour below was
also reproduced by executing the HEAD branch logic verbatim under node
(logic replica in §1, not a browser load).

Labels: **[M]** measured, **[C]** code-evident at HEAD, **[I]** inferred,
**[U]** unknown, **[T]** proposed threshold/spec value.

## Verdict

**GO for slice S1 (strict parse + fallback-to-default + probe + warn) and
S2 (`denseMinCount` as optional 3rd part), in that order. NO-GO for any
default-value or bucketing change in this lane.**

Today every invalid explicit `?inst=` value (`abc`, `0`, `450:0`,
`450:100:x`, …) silently disables the instancing pass — indistinguishable
from `off` and from a still-loading map (§1). That is the worst of the
three possible behaviours for a sweep knob: a typo'd cellsweep arm runs
the *no-instancing floor* and can be misread as a candidate result. The
fix is small and loader-only: validate strictly at the URL boundary in
`game.js`, fall back to `INSTANCING_DEFAULT_OPTS` on any invalid explicit
value, record requested-vs-applied in `window.__rsw.instancing`, and warn
through `toast()` (deferred to first play — a load-time toast dies behind
the title overlay, §3). `instancing.js` bucketing, defaults, and the GLB
are untouched.

## Glossary (6)

- **Silent-off** — `instOpts` stays `null`, no pass runs, no probe field,
  no message (today's invalid-input behaviour).
- **Fallback-to-default** — an invalid *explicit* value runs
  `INSTANCING_DEFAULT_OPTS` instead of nothing, marked `fallback:true`.
- **Requested** — the raw first `?inst=` string as written (or `null`
  when absent), preserved verbatim in the probe.
- **Applied opts** — the exact opts object handed to
  `instanceRepeatedMeshes`, cloned into the probe (defaults materialized
  for omitted trailing fields).
- **Probe** — `window.__rsw.instancing`: stats fields when a pass ran,
  plus `requested/source/fallback/parseError/appliedOpts` always (§2).
- **Dense threshold** — `denseMinCount`: global per-signature count at or
  above which a signature buckets at `denseCellSize` (`instancing.js:150`).

## 1. Current parser audit [C unless noted]

All in the GLB-load callback, `web/game.js:2361-2383`; defaults at
`:2333` (`{cellSize:150, denseCellSize:100, denseMinCount:300}`).

| # | Behaviour | Evidence |
|---|---|---|
| A1 | Absent (`mode===null`) → default opts. Reaches the *last* `else if` (`:2372`) only because the `:2366` guard excludes null. | `game.js:2362-2372` |
| A2 | Exact `off` → `instOpts` stays null → no pass, no probe, no message. Intended, but indistinguishable from A5/A6/pending-load (one signal, five states). | `:2366,2373` |
| A3 | Exact `global` → `{}`; exact `tile`/`1` → `{cellTiles:true}`. Case-sensitive: `GLOBAL`/`Off` fall through to silent-off. | `:2364-2365` |
| A4 | `<n>` with `Number(mode) > 0` → `{cellSize:n}` uniform (dense routing off). `Number()` also admits `1e3`→1000, `0x96`→150, ` 150 `/`+150`→150, `150.5`, `0.001`, `1e9`. | `:2370`; node replica |
| A5 | `<n>:<m>` both `Number()>0`, `parts.length===2` → `{cellSize,denseCellSize}`. Any 3-part value (`450:100:x`, `450:100:100`) fails the length guard, then `Number(mode)` is NaN → silent-off. `450:0`, `450:`, `:100` likewise. | `:2367-2370`; node replica |
| A6 | `abc`, `0`, `-150`, `NaN`, empty `?inst=` (`mode===''`) → silent-off, **not** default. Only absence defaults. | `:2366-2372`; node replica |
| A7 | Second silent layer: `Infinity` passes `>0` (`?inst=Infinity` → `{cellSize:Infinity}`), then `instancing.js:110` finite-check drops it to `cell=null` ⇒ whole-map groups; `450:Infinity` ⇒ dense silently 0. No trace in stats. | `game.js:2370`; `instancing.js:110-111` |
| A8 | `denseCellSize > cellSize` (`100:450`) is accepted; harmless (routing is `denseSize>0 && count>=denseMinCount`, `instancing.js:150`) but unnamed. | `:2368-2369` |
| A9 | Duplicates: `URLSearchParams.get` returns the first `?inst=`; later values silently ignored. | `:2362` |
| A10 | On success, stats → `__rsw.instancing` + `hudSpeed` line; on throw, only `hudSpeed` (`:2380`). `hudSpeed` is rewritten every frame by `updateHud()` (`:5486-5489`, called `:6926`) ⇒ both messages live ≤1 frame (failures.md row 8 / risk 1). | `:2373-2382,5486-5489` |
| A11 | `denseMinCount`/`minCount` not URL-exposed: hardcoded in the pass (`instancing.js:112` default 300, `:106` default 2, both clamped `>=2`). Cellsweep's `denseMinCount∈{100,600}` / `minCount=3` arms are correctly flagged [needs-code] there. | `instancing.js:106,112` |
| A12 | `INSTANCING_DEFAULT_OPTS` is passed by reference (not cloned). Safe today (`instanceRepeatedMeshes` only reads opts, `:106-112`) but the probe must clone before publishing. | `game.js:2333,2372` |

No tests reference the parser (`grep` over `tests/`: zero hits for
`inst=`/`INSTANCING`/`__rsw.instancing`) [C]. All documented sweep URLs in
cellsweep/drawcalls use plain-decimal forms (`450:100`, `150`, `off`, …),
so strict rejection of `1e3`/`0x96`/space forms breaks no in-repo usage
known at HEAD [C; external bookmarks U].

## 2. Hardening spec

### Grammar (single param, backward compatible)

```
?inst= off | global | tile | 1 | cell [ : dense [ : denseMinCount ] ]
cell, dense      := ^\d+(\.\d+)?$   metres, finite, 10..5000 inclusive [T]
denseMinCount    := ^\d+$           integer, 2..100000 inclusive [T]   (S2)
(absent)         := default opts, source:'absent', no warn
```

- Keywords are exact lowercase only, checked before numerics (`1` = tile
  legacy alias, `game.js:2365`, must precede the range check, since 1 <
  cell minimum). `global`/`tile`/`off` with `:…` suffixes are invalid.
- Regex-first, `Number()` second: rejects exponent, hex, `Infinity`,
  signs, whitespace (incl. `+`→space decoding), trailing dots — all the
  A4/A7 coercions — before any range check. Leading zeros stay legal.
- **Anything else explicit-but-invalid ⇒ fallback-to-default** (cloned
  `INSTANCING_DEFAULT_OPTS`), `source:'invalid-fallback'`,
  `fallback:true`, `parseError:<code>`, one warn (§3). Never silent-off.
  Only exact `off` disables. Empty string (`?inst=`/`?inst`) is
  explicit-invalid, distinct from absent.
- Duplicates (`getAll('inst').length > 1`) ⇒ invalid-fallback
  (`parseError:'duplicate'`), replacing today's silent first-wins (A9).
- `dense > cell` stays **allowed** (A8): recorded in `appliedOpts`, no
  warn. `denseMinCount` without a dense size is unrepresentable by
  position (strict: no empty parts) — deliberate.
- Bounds are [T] review values, not measurements: 10 m floor blocks the
  group-explosion end of A4 (`0.001` ⇒ a cell per origin); 5000 m ceiling
  ≈ global over the ~6.8×8.0 km tile extent (`instancing.js:82-83`) —
  use `global` there. Cellsweep's widest planned arms (900 sparse / 50
  dense) sit well inside [C cellsweep §3].
- Out-of-range counts reject rather than clamp (contrast
  `instancing.js:106,112`, which stay as the programmatic-API safety net
  — do **not** make `instanceRepeatedMeshes` throw; direct test-harness
  callers rely on its silent sanitizing [I]).

### Probe (`window.__rsw.instancing`, additive — no field moves)

Set **before** the pass runs (survives a pass throw, fixing A10's
nothing-on-throw hole), then merge stats in on success:

```js
// ILLUSTRATIVE — NOT APPLIED
const verdict = { requested: raw,            // string | null
  source, fallback, parseError,              // §grammar
  appliedOpts: instOpts ? {...instOpts} : null };   // clone (A12)
window.__rsw.instancing = instOpts
  ? { ...verdict, enabled: true }            // stats merged below
  : { ...verdict, enabled: false };          // 'off' only
try {
  Object.assign(window.__rsw.instancing,
    instanceRepeatedMeshes(map, instOpts), {source, fallback, parseError, appliedOpts});
} catch (err) { window.__rsw.instancing.passError = err.message; /* toast */ }
```

Harness assertion becomes (replacing cellsweep §2's existence-only check):
`requested === expectedRaw && !fallback && enabled !== false &&
stats.before/skipped invariant across arms`. A typo'd arm now fails
loudly instead of silently running default **or** off (Risk 1).

### Parser placement

Pure, dependency-free export in `web/instancing.js` (already imported at
`game.js:26` as `instanceRepeatedMeshes`); `game.js` calls it. It must
not touch `THREE` (keeps `instancing_test.html`/direct importers working) and
returns `{opts|null, source, parseError}` — `null` opts iff exact `off`.

```js
// ILLUSTRATIVE DIFF — NOT APPLIED (instancing.js, jsdoc elided)
+ export function parseInstOpts(raw) {          // raw: string|null, getAll-checked by caller
+   const DEFAULT = { cellSize: 150, denseCellSize: 100, denseMinCount: 300 };
+   const bad = parseError => ({ opts: {...DEFAULT}, source: 'invalid-fallback', parseError });
+   if (raw === null)      return { opts: {...DEFAULT}, source: 'absent', parseError: null };
+   if (raw === 'off')     return { opts: null, source: 'off', parseError: null };
+   if (raw === 'global')  return { opts: {}, source: 'keyword', parseError: null };
+   if (raw === 'tile' || raw === '1') return { opts: {cellTiles: true}, source: 'keyword', parseError: null };
+   const SIZE = /^\d+(\.\d+)?$/, COUNT = /^\d+$/;
+   const size = s => SIZE.test(s) && +s >= 10 && +s <= 5000 ? +s : NaN;   // [T] bounds §2
+   const parts = raw.split(':');
+   const cell = size(parts[0]);
+   if (parts.length > 3 || Number.isNaN(cell)) return bad('bad-cell');
+   if (parts.length === 1) return { opts: {cellSize: cell}, source: 'cells', parseError: null };
+   const dense = size(parts[1]);
+   if (Number.isNaN(dense)) return bad('bad-dense');
+   const opts = { cellSize: cell, denseCellSize: dense, denseMinCount: 300 };
+   if (parts.length === 2) return { opts, source: 'cells', parseError: null };
+   if (!COUNT.test(parts[2]) || +parts[2] < 2 || +parts[2] > 100000) return bad('bad-denseMinCount'); // S2 [T]
+   return { opts: {...opts, denseMinCount: +parts[2]}, source: 'cells', parseError: null };
+ }
```

## 3. Warn surface — yes, HUD-visible, but not via `hudSpeed` and not at load time

The failures rule is explicit: repo `AGENTS.md:113-114` ("playable with
no console: every failure goes to the HUD") + failures.md risk 1 / slice
S1. Console-only would repeat A10. But two timing facts make the naive
`toast()`-at-parse wrong [C]:

- `#toast` has no `z-index` (`index.html:35-38`) vs `.overlay` `z-index:8`
  (`:73-78`): on the title screen the toast renders **under** the overlay.
- `tickUi(dt)` decrements `state.messageTimer` every RAF frame regardless
  of mode (`game.js:6927,5564-5568`), so a load-time 3 s toast expires
  behind the title before Play.

Spec: on invalid-fallback, `console.warn('[inst] …')` immediately
(dev/harness evidence) **and** stash `pendingInstWarn`; fire
`toast('?inst=“…” ignored — default instancing', 3)` once on first entry
to play (existing `startRun` path, `game.js:5799`, `state.mode='play'`
`:5807`). One-shot, probe carries the permanent record. This lane does
**not** build failures.md's central `reportError` bus (their S13) — it
uses the existing `toast()` (`:5371-5375`) at this one site and defers to
that slice for policy.

## 4. Top risks

1. **Wrong-arm data → wrong ship decision (the bug this spec fixes).**
   Today a typo runs silent-off (cellsweep floor arm); after S1 it runs
   default. Either masquerades unless the harness asserts
   `requested && !fallback` per arm (§2). S4 (harness doc update) is not
   optional garnish — without it S1 changes the failure's shape, not its
   invisibility. Anchor: cellsweep §1 already documents asserting
   `__rsw.instancing` existence for exactly this reason.
2. **Load-time warn invisible** (§3): toast under z-8 overlay + timer
   ticking on title. Mitigated by defer-to-first-play; residual risk if
   the player never presses Play (probe + console remain) [U].
3. **Backward-compat breakage is intentional but must be inventoried:**
   `1e3`, `0x96`, ` 150`, `Infinity`-as-global, `0.001` cells, duplicate
   params all change meaning (→ default + warn). In-repo sweep URLs are
   plain-decimal [C]; external bookmarks/embeds U. Grep docs/scripts for
   `inst=` before landing S1; announce in the slice commit.
4. **Bounds are invented [T]:** 10..5000 m / count caps have no
   measurement behind them. Too tight rejects a legitimate future
   experiment; too loose admits A4 extremes. `appliedOpts` in the probe
   keeps every experiment auditable either way; revisit bounds only with
   cellsweep data.
5. **`denseMinCount` cliff sensitivity (S2):** exposing the threshold
   invites tuning to today's signature recount; the 299-vs-300 flip
   (cellsweep §5) means a tuned value can invert after any repack.
   Require `denseSignatures` + top-10 `signatures` recorded per S2 arm
   (existing cellsweep §2 protocol), and name the winner by the plateau
   rule there, not by a single arm.
6. **Coordination collision with failures-S1:** that slice also rewrites
   the `hudSpeed` writes at `:2376-2390`. Land S1's toast/probe first or
   sequence explicitly; do not build two error surfaces at the same site.

## 5. Slice order

| Slice | Content | Gate |
|---|---|---|
| **S1** | `parseInstOpts` (1–2-part grammar only) in `instancing.js`; `game.js` wiring: `getAll` duplicate check, fallback=clone of `INSTANCING_DEFAULT_OPTS`, probe set-before-pass, `console.warn` + deferred toast. All currently-valid plain-decimal URLs keep identical opts. | §6 rows 1–24 pass; `?inst=abc` phone spot-check shows one deferred toast, game playable |
| **S2** | 3rd part `denseMinCount` (+≤6 lines in the same validator, §2 snippet). `450:100` unchanged (materialized 300). | S1 landed; unblocks cellsweep [needs-code] row only as its own before/after |
| **S3** | 4th part `minCount` — **only if** cellsweep Stage 1–2 leaves money on the table (cellsweep §6.5 gate). Not bundled. | cellsweep verdict names the need |
| **S4** | Harness/docs: cellsweep §2 assertion → probe-based (§2); note in perfarm protocol. Coordinate with failures-S1 site edits (Risk 6). | With S1, same change set |

Explicitly out: `INSTANCING_DEFAULT_OPTS` values, any `instancing.js`
bucketing change, GLB, `restoreInstancing`, tile/global semantics.

## 6. Proof bar (parameter fuzz)

Fast lane: evaluate `parseInstOpts` directly (page or node import of the
pure export) over every row — assert `source/appliedOpts/parseError` and
warn-count (`warn ⇔ fallback`). Integration lane: full loads for the
marked ★ rows under the cellsweep §2 protocol (GLB SHA unchanged,
`before`/`skipped` invariant across arms, probe fields tabulated).
"Today" column = HEAD behaviour verified by logic replica (§1).

| # | `?inst=` | HEAD today | Required after S1/S2 |
|---|---|---|---|
| 1 ★ | *(absent)* | default 150/100/300 | `absent`, same opts, no warn |
| 2 ★ | `abc` | silent-off | invalid-fallback → default, warn |
| 3 | `0` | silent-off | invalid-fallback, warn |
| 4 ★ | `450:0` | silent-off | invalid-fallback, warn |
| 5 ★ | `450:100:x` | silent-off | invalid-fallback, warn |
| 6 | `` (empty) | silent-off | invalid-fallback (`parseError:'empty'`), warn |
| 7 ★ | `off` | silent-off (intended) | `off`, `enabled:false`, **no warn**, probe present |
| 8 | `OFF` / `Global` | silent-off | invalid-fallback, warn |
| 9 | `global` | `{}` global groups | unchanged, `keyword` |
| 10 | `tile`, `1` | `{cellTiles:true}` | unchanged, `keyword` |
| 11 | `global:100`, `tile:100` | silent-off | invalid-fallback, warn |
| 12 | `150` | uniform `{cellSize:150}` | unchanged |
| 13 | `450:100` | `{450,100}` (denseMin→300 downstream) | unchanged; `appliedOpts` shows `denseMinCount:300` |
| 14 | `150.5` | `{cellSize:150.5}` | unchanged (decimal sizes kept) |
| 15 | `1e3`, `0x96` | 1000, 150 (Number coercion) | invalid-fallback (regex), warn |
| 16 | ` 150`, `+150` (→space) | 150 | invalid-fallback, warn |
| 17 | `Infinity`, `450:Infinity` | global / uniform (A7 silent) | invalid-fallback, warn |
| 18 | `-150`, `NaN`, `450:` , `:100`, `150.` | silent-off | invalid-fallback, warn |
| 19 | `0.001` (below min) | cell 0.001 (group explosion) | invalid-fallback [T bound], warn |
| 20 | `999999999` (above max) | cell 1e9 (≈global, unnamed) | invalid-fallback [T bound], warn — use `global` |
| 21 | `100:450` (dense>cell) | accepted | accepted, recorded, no warn (A8) |
| 22 | `1:100` | cell 1 m | invalid-fallback (cell < min; `1` alone stays tile) |
| 23 ★ | `450:100:100` | silent-off (3-part guard) | **S2:** denseMinCount 100, valid |
| 24 | `450:100:1`, `450:100:1.5`, `450:100:` | silent-off | invalid-fallback, warn |
| 25 ★ | `?inst=150&inst=off` | first wins (150), silent | invalid-fallback (`duplicate`), warn |
| 26 | `450:100:100:3` | silent-off | S3 only: valid `minCount:3`; before S3 invalid-fallback |

Pass bar [T]: all rows exact-match on `source/appliedOpts/parseError`;
warn fires iff `fallback`; rows 1,2,4,5,7,23,25 full-loaded with stats
invariants; one `?inst=abc` phone run (Safari portrait): exactly one
deferred toast at first play, run proceeds at default instancing, zero
console errors. No fps claim (parser-only change, same load path).

Skipped / not checked: no browser or phone run (design only, per brief);
no inventory of external `?inst=` bookmarks (Risk 3 grep is an S1
pre-land step); bounds 10..5000 / 2..100000 are [T] proposals awaiting
cellsweep data; `restoreInstancing` round-trip unchanged by spec (probe
is additive) but unre-run here; whether `startRun` is the single funnel
for all play entries (`:4006-4071` callers) is an S1 implementation
check [U].
