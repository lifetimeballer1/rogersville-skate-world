# SWARM3 2026-12-14 — Instancing test-assertion design (Arm0b / cellsweep harness)

Scope: design only. No browser run, no code edits. Verified at junction HEAD
`93fc92e`: `web/game.js` loader parser, `web/instancing.js`,
`web/instancing_test.html`, `tests/`, `tools/`, prior lanes
`SWARM3_20261214_cellsweep.md`, `SWARM3_20261214_instparse.md` (probe S1 spec),
`SWARM3_20261214_perfarm0.md` (Arm0 anchors).

Labels: **[M]** measured, **[C]** code-evident at HEAD, **[I]** inferred,
**[U]** unknown, **[T]** proposed threshold (needs first-run calibration).

## Verdict

**NO-GO for running Arm0b/cellsweep as evidence until the per-arm probe
assertion exists; GO for the two small slices in §5 (S: probe contract,
M: committed headless harness).** Today the only instancing signal is
`window.__rsw.instancing = stats` on success (`game.js:2376`); `off`, invalid
`?inst=`, a pass throw, and still-loading are one indistinguishable state —
`undefined` (`:2366-2382`). A typo'd sweep arm therefore runs the
no-instancing floor and can be filed as a candidate result (instparse risk 1).
Post-S1 the assertion is one line — `requested === expectedRaw && !fallback
&& enabled` per arm — but it must be *committed harness code*, not a
protocol paragraph: the Arm0 probe that happened to check stats presence
lived in `%TEMP%\opencode\perfarm0\probe.py` (`perfarm0.md:21-23`), is not in
the repo, and asserted nothing about which mode actually ran.

## Glossary (6)

- **Arm** — one full page load with one `?inst=` value; instancing runs once,
  synchronously in the GLB-load callback (`game.js:2373-2376`), so arms
  cannot share a session (cellsweep §2).
- **Probe contract** — `__rsw.instancing{requested,source,fallback,appliedOpts}`
  set *before* the pass, stats merged in on success (instparse §2).
- **Wrong-arm failure** — harness records numbers for a mode other than the
  one labelled (typo → silent-off pre-S1, → default post-S1).
- **Invariant field** — `before`/`skipped`: GLB-determined, must be identical
  across every arm of one sweep (cellsweep §2.1).
- **A/B pixel gate** — candidate vs S0 screenshots at identical
  camera/governor state; correct result is bit-identical (cellsweep §4).
- **Fence** — a loose absolute range whose job is only to catch gross
  wrong-arm/governor errors, never to accept a candidate (§3).

## 1. Current probe/test audit [C unless noted]

| # | Surface | Evidence | Gap |
|---|---|---|---|
| A1 | `__rsw.instancing = stats` only `if (instOpts)` after a successful pass | `game.js:2373-2376` | Absent for `off` (`:2366`), every invalid value (`:2368-2370` guards), and pass throw (catch writes only `hudSpeed`, `:2379-2381`, rewritten every frame `:5486-5489` ⇒ ≤1 frame lived) |
| A2 | Stats shape: `{groups,instanced,removed,before,after,skipped,cells,denseSignatures,signatures[0..9]}`; zero-object guard returns all-zero shape | `instancing.js:99-102,232-242` | No `requested/source/fallback/appliedOpts/enabled/passError` — harness cannot tell *which* opts produced the numbers |
| A3 | Defaults `{cellSize:150,denseCellSize:100,denseMinCount:300}` passed **by reference** | `game.js:2333,2372` | Probe (post-S1) must clone; harness deep-compares the clone |
| A4 | `web/instancing_test.html` — synthetic 800-box page, not the game: asserts in-page `callDrop>0 && diff===0` (`:206-211`), restore `calls===baseline && diff===0` (`:233`), exposes `window.__instancingTest{baseline,after,result,diff,scene}` (`:220,237`) | `instancing_test.html:142-149,185-237` | Real bucketing/restore evidence, but zero in-repo consumers: no test, harness, or CI loads it (grep: only self-references). Auto-runs on load (`:245-252`) so a headless load *could* read it — nobody does |
| A5 | `tests/` — zero hits for `instancing`/`__rsw`/`?inst=` (grep) | `tests/*.py` (11 files, pytest, no Blender per AGENTS.md) | Parser + probe have no fast-lane regression coverage at all |
| A6 | `tools/` — zero instancing-probe consumers (only `merge_chunks.py:284-322` GLB-extension warnings) | `tools/` listing | No committed headless harness exists; perfarm0's probe was ephemeral `%TEMP%` (`perfarm0.md:21-23`) |
| A7 | Arm0 read stats existence only, as a *load-completion* poll (`blenderMap` set **and** stats present, `perfarm0.md:97`); numbers quoted: 21,874→4,044, 19,442 instanced / 1,612 groups / 458 cells / 8 dense [M] | `perfarm0.md:40-44,97` | Presence ≠ correct mode: that check passes identically for default, `450:100`, and any other enabled arm |
| A8 | `renderer.info` reads: forced render outside RAF, `info.reset(); autoReset=false` (`perfarm0.md:48-54`); governor had stepped to PR 1.0 / shadows off before all play rows, title row includes shadow pass (`:51-54,79-83`) | `perfarm0.md:58-63` | Calls/tris are state-dependent; no committed harness records PR/shadow state per read [gap → §3 fence G3] |
| A9 | No `package.json`, no node test runner; `instancing.js:28` top-level `import * as THREE from 'three'` | repo root, `pyproject.toml:6-8` (`testpaths=["tests"]`) | A node-side parser unit test cannot import `instancing.js` without an importmap/stub — parser fuzz must run in-page or post-extraction (§4) |

Net: assertions exist in exactly one place — DOM text inside a synthetic
demo page (A4) that nothing runs. The shipped game exposes numbers
nobody checks against the requested mode (A1/A2/A7).

## 2. Probe contract (post-S1 — the assertion surface)

Adopt instparse §2 verbatim; harness depends only on this shape. Set
**before** the pass (survives a throw), stats `Object.assign`-merged on
success, `passError` recorded in catch:

```js
// ILLUSTRATIVE — NOT APPLIED (instparse §2)
window.__rsw.instancing = {
  requested,          // raw string | null (verbatim, duplicates → 'duplicate' parseError)
  source,             // absent | off | keyword | cells | invalid-fallback  [T enum]
  fallback,           // bool — true iff source==='invalid-fallback'
  parseError,         // string | null
  appliedOpts,        // cloned opts handed to the pass, null iff 'off'
  enabled,            // bool
  // on success: groups, instanced, removed, before, after, skipped,
  //             cells, denseSignatures, signatures[0..9]   (instancing.js:232-242)
  // on throw:   passError
};
```

Harness rules that fall out of the contract:

- **Object must exist for every arm**, including `off` — pre-S1 absence is
  itself the failure signal, post-S1 absence means still-loading or a
  crashed loader; either way the arm is discarded, never recorded.
- `appliedOpts` is compared **deep-equal** to expectation with defaults
  materialized (`?inst=450:100` ⇒ `denseMinCount:300` present) — this is
  what catches a second silent layer (instparse A7: `Infinity` passing
  `Number()>0` at `game.js:2370` then being dropped by the finite-check at
  `instancing.js:110-111`).
- `fallback:true` ⇒ arm **fails**, full stop — post-S1 a typo runs default
  instancing, whose numbers look plausible; only the probe distinguishes
  them from the labelled candidate.

## 3. Assertion spec (per Arm0b/cellsweep run)

One session per arm (cellsweep §2). Order matters: contract (C) → invariant
(I) → fence (F) → relative bars (R, cellsweep §4) → pixel gate (P). A failed
C/I/F discards the arm before any R/P number is read. All `[T]` ranges are
re-pinned from the first clean S0+off pair and then frozen for the sweep —
never edited mid-sweep to make an arm pass.

### C — contract (every arm, fail = discard arm)

| ID | Assertion |
|---|---|
| C1 | `__rsw.instancing` is an object within the load poll (absent ⇒ discard; poll timeout = loader failure, record separately) |
| C2 | `requested === <exact raw string the harness put in the URL>` (`null` for absent) |
| C3 | `!fallback && parseError === null` for every *labelled* arm (valid modes + `off`); negative-control arms (§3.1) must show `fallback:true` |
| C4 | `appliedOpts` deep-equals expected clone: absent→`{150,100,300}`; `450:100`→`{cellSize:450,denseCellSize:100,denseMinCount:300}`; `150`→`{cellSize:150}`; `global`→`{}`; `tile`/`1`→`{cellTiles:true}`; `off`→`null` |
| C5 | `enabled === (requested !== 'off')`; `passError` absent |
| C6 | On enabled arms: `before>0 && instanced>0 && groups>0` (guards the all-zero guard-shape at `instancing.js:101` being filed as a result) |

### I — invariants (same GLB SHA across the sweep; drift ⇒ discard whole sweep)

| ID | Assertion |
|---|---|
| I1 | `before` identical across all enabled arms (Arm0 anchor 21,874 [M], rebuild-dependent — assert equality within sweep, not the absolute) |
| I2 | `skipped` identical across all enabled arms (transparent/invisible are outside bucketing, `instancing.js:133-134`) |
| I3 | `signatures[0..9]` + `denseSignatures` recorded per arm (catches the 299/300 cliff flip, cellsweep §5) |
| I4 | GLB + `game.js` SHA-256 unchanged start→end (perfarm0 freeze pattern `:25-32`) |

### F — fences (gross-error catchers only)

| ID | Assertion | Anchor |
|---|---|---|
| F1 | Enabled-arm V1 calls ≤ 0.35 × `off`-arm V1 calls [T] | map-wide ceiling 4,044/21,874 ≈ 0.18 [M perfarm0:40]; V1 ratio [U] until Arm0b `off` runs — calibrate, then freeze |
| F2 | Enabled-arm V1 tris within 0.9–1.1 × `off`-arm V1 tris [T] | same camera/frustum ⇒ same submitted instances downtown [I]; corridor arms exempt (coarse spheres legitimately raise tris — hence R-bars, not fences, there) |
| F3 | Governor state recorded per read (`getPixelRatio()`, shadow on/off) and **equal** across A/B arms being compared; mismatch ⇒ discard pair, re-settle | perfarm0:79-83 — a shadows-on read includes the shadow pass (`:51-54`) and is not comparable |
| F4 | Determinism: 3 forced reads in **one** in-page `evaluate()` (single JS turn) identical exact | cellsweep §2.3 — split across polls, ambient traffic/peds animate between reads and legitimately change counts [risk §6.3] |

### R — relative bars vs in-sweep S0 (cellsweep §4 [T], restated as assertions)

Views: V1 downtown spawn (Arm0 anchor 1,052 calls / 3,174,108 tris [M]),
V2 spawn reversed, V3 TL688 (anchor 81 / 428,479 [M]), V4 TL688 reversed.

| ID | View | Assertion vs S0 |
|---|---|---|
| R1 | V1 | candidate calls ≥12% below S0 to proceed (≥20% strong); tris ≤ +5% |
| R2 | V3 | calls ≤ +10%; tris ≤ +15% |
| R3 | V2/V4 | calls and tris each ≤ +10% |
| R4 | plateau | winner = smallest sparse size within 2% of best V1 calls (cellsweep §4) |
| R5 | kill | `450:100` saves <5% V1 calls ⇒ stop sweep, no code slice |

### P — pixel A/B gate (before any R claim is quoted)

| ID | Assertion |
|---|---|
| P1 | S0 vs candidate at V1–V4, identical camera + F3 state: **0 differing pixels** passes; ≤0.05% of pixels differing ≤1 LSB = note-and-investigate; structural diff = fail arm (cellsweep §4 [T]) |
| P2 | Screenshot hashes + diff counts stored with the arm JSON (evidence travels with numbers) |
| P3 | Synthetic gate (cheap, no GLB): `instancing_test.html` load ⇒ `__instancingTest.diff === 0 && after.calls < baseline.calls` and restored parity (A4) — run once per harness change, not per arm |

### 3.1 Failure examples (what each looks like in harness output)

| # | Scenario | Pre-S1 signal | Post-S1 assertion that catches it |
|---|---|---|---|
| E1 | Typo `?inst=450:1000` intended / `?inst=45O:100` shipped (letter O) | `__rsw.instancing === undefined` forever → poll timeout, arm silently dropped or, worse, read against stale state | C2/C3: `requested:'45O:100'`, `fallback:true` → **fail arm** |
| E2 | Duplicate `?inst=150&inst=off` | first wins silently (`game.js:2362`) → uniform-150 numbers filed as `off` | C3: `parseError:'duplicate'`, `fallback:true` → fail |
| E3 | `off` control mislabelled as S2 | `undefined` ≡ typo ≡ pending — indistinguishable | C2 `requested:'off'` ≠ `'450:100'`; C5 `enabled:false` → fail |
| E4 | GLB rebuilt between S0 and S3 | nothing checks | I1/I2 `before`/`skipped` drift → discard sweep |
| E5 | A/B screenshots taken across a governor step (PR 1.5→1.0) | pixel diff + calls delta blamed on instancing | F3 state mismatch → discard pair before P1 |
| E6 | Pass throws (future bucketing bug) | only `hudSpeed` ≤1 frame (A1) | C5 `passError` present → fail arm, probe retained |
| E7 | Negative control (deliberate `?inst=abc` once per harness change) | silent-off floor numbers | Must trip C3 `fallback:true` **and** run default opts (C4) — proves the tripwire itself works; harness self-test, never a sweep arm |

## 4. Where assertions live

| Tier | Home | Contents | Why there |
|---|---|---|---|
| 1 — fast contract | `tests/test_instancing_contract.py` (new, pytest) | Static wiring guards only: `game.js` sets `__rsw.instancing` *before* the pass call and writes `passError` in catch; `parseInstOpts` is exported from `instancing.js`; no `instOpts=null` fall-through besides exact `off`. String-level, admittedly brittle — labelled as tripwire, not behaviour proof | Runs in the existing `pytest tests -q` lane with zero new infra (A9); catches accidental probe deletion on refactor |
| 2 — headless harness | `tools/inst_probe.py` (new, committed; adapted from perfarm0's ephemeral probe) | Everything in §3 C/I/F/R/P per arm; parser fuzz rows (instparse §6, 26 rows) evaluated in-page via `parseInstOpts`; JSON per arm + SHA freeze + non-zero exit on any C/I/F fail | Only place `__rsw`, `renderer.info`, screenshots, and governor state coexist; SwiftShader numbers are relative-only by design (perfarm0:117-119) |
| 3 — synthetic smoke | `web/instancing_test.html` (existing, untouched) | P3 restore/pixel-identity of the bucketing helper itself | Already built (A4); harness loads it once per change — it is not sweep evidence |
| 4 — phone | manual protocol (cellsweep §4) | median ≥50 fps and ≥+5 vs S0, p95, time-to-world | No automation claim; desktop GO is explicitly not a ship decision (cellsweep §6.4) |

Deliberately **not** in `tests/`: parser behaviour fuzz. `instancing.js:28`
imports `three`, there is no node runner (A9), and re-implementing the
grammar in Python would test a copy. If S1 extracts `parseInstOpts` into a
dependency-free module (instparse §2 permits either home), Tier 1 may grow
real fuzz rows later — optional, not required for Arm0b.

## 5. Slices

| Slice | Size | Content | Gate |
|---|---|---|---|
| **S1 — probe contract** | S | instparse S1+S4: strict parse, fallback-to-default, set-before-pass probe `{requested,source,fallback,parseError,appliedOpts,enabled}`, deferred warn. No default/bucketing change | instparse §6 fuzz rows pass in-page; `?inst=abc` shows probe with `fallback:true` |
| **S2 — committed harness** | M | `tools/inst_probe.py` implementing §3 C/I/F/R/P + Tier-1 pytest tripwire + E7 negative control; first run = S0 + `off` only, calibrates F1/F2 fences [T→M], then freezes them | E1–E6 each demonstrably fail the harness; clean S0/off pair passes all C/I/F |
| **S3 — Arm0b + cellsweep** | M | cellsweep §3 matrix (S0–S4, C1/C2, D1–D4, X1) under §3; pixel gate per candidate | Proof bar §7 |
| **S4 — phone + default decision** | L | cellsweep §4 phone protocol; only then may `INSTANCING_DEFAULT_OPTS` change | Phone GO bar; desktop-only GO prohibited |

## 6. Top risks

1. **Wrong-arm data → wrong ship decision** (instparse risk 1, unchanged):
   S1 changes the failure shape (silent-off → silent-default) — without S2's
   C2/C3 assertions the typo is *less* visible, not more. S1 and S2 land
   together or not at all.
2. **Fence mis-calibration:** F1/F2 anchors are [U] — no `off`-arm V1 read
   exists. If the first S0/off pair is used to set them *and* judged by
   them, the gate is circular; freeze from that pair, judge only later arms.
3. **Animated scene vs F4:** traffic/pedestrians move between forced reads.
   Three reads in one JS turn (F4) bounds this; reads spread over polls
   (cellsweep §2.3 wording) would false-fail determinism. Residual: a
   vehicle crossing the frustum edge mid-turn — re-read, don't average.
4. **Governor drift between arms** (A8): step-down timing is fps-dependent,
   so two arms settle to different PR/shadow states at different wall
   times. F3 makes this a discard-and-resettle, costing a ~21 s reload
   (perfarm0:97) per occurrence — acceptable, budgeted in S3.
5. **Absolute anchors rot:** 21,874 / 1,052 / 81 are rebuild-#5 numbers [M].
   Any repack invalidates them; §3 asserts only in-sweep equality/ratios
   for exactly this reason (I1, R-bars vs in-sweep S0).
6. **Tier-1 string tests drift:** the pytest tripwire checks source text,
   not behaviour; a refactor that renames locals fails it spuriously.
   Keep it to ≤5 coarse checks (§4) so repair cost stays trivial.
7. **SwiftShader pixel determinism ≠ phone GPU:** P1's 0-diff bar is
   proven only on the harness renderer; a phone-GPU ≤1 LSB allowance is
   already in P1, structural diffs still fail on both.

## 7. Proof bar

1. **S1:** instparse §6 rows exact-match on `source/appliedOpts/parseError`
   (in-page until/unless the parser is dependency-free); E7 negative
   control trips C3.
2. **S2:** harness reproduces E1–E6 as failures and a clean S0+`off`
   session as passes; F1/F2 calibrated values recorded in the harness
   header with date + GLB SHA; Tier-1 pytest green under `pytest tests -q`.
3. **S3:** per-arm JSON (C/I/F/R/P results, governor state, SHAs,
   screenshot hashes) for the full cellsweep matrix; plateau-rule winner
   named; no arm quoted whose C-block failed.
4. **S4:** phone median/p95/time-to-world vs S0 per cellsweep §4 — required
   before any default change; absence = NO-GO, stated as such.

Skipped / not checked: no browser/phone run (design only, per brief); no
instancing_test.html execution (A4 read statically); whether perfarm0's
`%TEMP%` probe survives to be adapted (S2 rewrites if not); F1/F3 numeric
values uncalibrated until first `off` arm [U]; `parseInstOpts` home
(instancing.js vs new module) left to S1, either satisfies §2.

what you skipped: no browser run, no harness code (design only, per brief) — F1/F2 fences and the `off`-arm anchors remain [U] until S2's first session.
Risk: landing S1's probe without S2's harness changes the typo failure from silent-off to plausibly-looking default numbers.
