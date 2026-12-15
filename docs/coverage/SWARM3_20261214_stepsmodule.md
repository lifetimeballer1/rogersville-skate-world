# SWARM3 2026-12-14 — survival_steps.js extraction spec (objhook slice 0/1)

> Spec only: no code applied, no browser run. Parent lane:
> `SWARM3_20261214_objhook.md` §2 + §3.2 (this doc is its diff-ready
> extraction slice; objhook's page-hook/distance/runner slices stay out).
> Line numbers verified by read/grep at the junction working tree. **HEAD
> discrepancy, stated plainly:** the brief says `93fc92e`, but
> `.git/HEAD` → `refs/heads/feat/rogersville-skate-world` reads
> `55f367b2…` (`.git/refs/heads/feat/rogersville-skate-world:1`); reflog
> (`.git/logs/HEAD:326-328`) shows `93fc92e` is two commits back and both
> intervening commits are docs-only. Every line cited below was re-read in
> the current tree and matches the `93fc92e` audit, so the diff applies as
> written; re-verify `:6854`/`:4297` before applying if HEAD moves again.

## Verdict

**GO — extract `SURVIVAL_STEPS` verbatim to a new pure frozen
`web/survival_steps.js`, import it in both `web/game.js` and
`web/objectives_test.html`, tie `sanitizeObjIndex` to `.length`, expose
`__rsw.survivalSteps`, gated on a boot/import-order smoke.** Both importers
are already ES modules, so this is a move, not a rewiring (see audit). The
only behaviour change is on the test page, whose private copy has drifted
from the shipped chain on all 3 steps — that is the fix, not a side effect.
Do not also do objhook slices 1–3 (page hook, distance HUD, runner) here.

## Glossary (5)

- **Single source** — the one literal table both shipped game and test page
  execute; "copy + reminder" is how the current drift happened.
- **Bank** — persisted chain progress: `objIndex` in `rsw.survival.v1`,
  written on advance, replay-restored muted at survival start.
- **Probe** — a `window.__rsw.*` field an external driver may read; here
  `__rsw.survivalSteps`, set only when `initSurvival()` runs.
- **Boot smoke** — load `index.html` and prove the whole module graph
  evaluated (no 404, no TDZ, no freeze throw), not merely that the new file
  parses alone.
- **Freeze** — `Object.freeze` on the array *and* each step object (steps
  are flat, so this is deep enough): mutation throws in module strict mode
  instead of silently corrupting the shared chain.

## 1. Current steps audit (HEAD tree, re-read)

| Fact | Evidence |
|---|---|
| Shipped chain (3 steps) | `SURVIVAL_STEPS` `web/game.js:6854-6864`: `sign (1536,-2430,r16)`, `strip (2255,-2655,r45)`, `hall (2318,-2568,r24)`; comment `:6852-6853` already (falsely, for the page) claims "single source". Local `const`, no export anywhere. |
| Shipped consumers (3 reads, no writes) | Passed to `createObjectives({steps})` `web/game.js:6884-6885`; replay clamp `Math.min(SURVIVAL_STEPS.length, objIndex)` + centres `:5885-5888`. Grep over `web/` finds no other reads and no mutation of the array or its steps. |
| Hardcoded clamp (the lie that breaks on extension) | `sanitizeObjIndex` `web/game.js:4295-4298`: `Math.max(0, Math.min(3, n))`; comment `:4292-4293` admits "0..3 (chain length today)". Callers: load `:4309`, save `:4329`. A 4th step tomorrow would bank but never restore past 3. |
| `game.js` **is** a module → import is free | `index.html:285` `<script type="module" src="./web/game.js">`; static imports `web/game.js:16-27` (incl. `createObjectives` from `./objectives.js` `:25`, the pattern to copy). No importmap entry needed for a sibling file (importmap `index.html:248-255` covers only `three`). |
| Test page copy (drifted) | `web/objectives_test.html:60-64` private `STEPS`: `sign (1560,-2422,r22)`, `strip (2250,-2680,r35)`, `hall (2318,-2540,r26)` — every centre/text/radius differs from shipped (objhook §1). Page script is already `type="module"` `:56` importing `./objectives.js` `:57`; everything downstream (`:83,110,138,145-203`) reads `STEPS.length`/fields, so swapping the binding needs no other edit. |
| Freeze is safe for the only consumer | `createObjectives.normalize` copies fields into fresh objects (`web/objectives.js:26-33`) and drops non-finite/`radius<=0` steps (`:24-25`); it never writes back to the source array/steps. Replay reads only `x/y` (`game.js:5888`); HUD reads the tracker's copies, not the source. Precedent for frozen exports: `BASE_REASONS` `web/base.js:23`. |
| Probe surface today | `window.__rsw` created `web/game.js:271`; `__rsw.survival` set in `initSurvival` `:6909`; `__rsw.survivalStore()` `:5248`. Grep: **no** `survivalSteps` anywhere yet — the probe is purely additive. |

## 2. Extraction spec (diff-ready, NOT applied)

### 2.1 New file `web/survival_steps.js` (whole file)

```js
// Survival objective chain: the single source for the shipped steps.
// Pure data — no three/DOM/storage (same contract as objectives.js:3-4).
// Imported by game.js (shipped chain + bank clamp) and objectives_test.html.
// Frozen: array and each (flat) step; mutation throws instead of drifting.
export const SURVIVAL_STEPS = Object.freeze([
  Object.freeze({ id: 'sign', text: 'Pass the Rogersville town sign',
    hint: 'The board is still standing on the south shoulder.',
    x: 1536, y: -2430, radius: 16 }),
  Object.freeze({ id: 'strip', text: 'Reach the US-72 strip',
    hint: 'Follow US-72 east. Search what you pass.',
    x: 2255, y: -2655, radius: 45 }),
  Object.freeze({ id: 'hall', text: 'Find a place to hole up: Town Hall',
    hint: 'North of the strip, on Wheeler Street.',
    x: 2318, y: -2568, radius: 24 }),
]);
```

Named export only (matches `./photo_spots.js`/`./businesses.js` shape,
`game.js:19-20`); no default export, no helpers, no `sanitizeObjIndex`
move (keeping it in `game.js` avoids a cycle and keeps the store lane
untouched). Values verbatim from `game.js:6855-6863` — re-copy from the
tree at apply time, do not transcribe from this doc.

### 2.2 `web/game.js` — import beside `:25`, delete `:6852-6864`, tie clamp, add probe

```diff
 import { createObjectives } from './objectives.js';
+import { SURVIVAL_STEPS } from './survival_steps.js';
```

```diff
-// Survival objective chain (single source: passed to createObjectives and
-// replayed at startSurvivalMode to restore banked progress, spec §2.3).
-const SURVIVAL_STEPS = [ /* :6855-6863 verbatim, now in survival_steps.js */ ];
+// Survival objective chain lives in ./survival_steps.js (single source:
+// createObjectives below, muted replay-restore, and objectives_test.html).
```

```diff
-// Objective-chain progress (OBJECTIVES_DAYGATING_SPEC §2.3): banked step
-// index 0..3 (chain length today; restore clamps to the live step list).
+// Objective-chain progress (OBJECTIVES_DAYGATING_SPEC §2.3): banked step
+// index 0..SURVIVAL_STEPS.length (restore clamps to the same bound).
 function sanitizeObjIndex(v) {
   const n = Math.round(Number(v));
-  return Number.isFinite(n) ? Math.max(0, Math.min(3, n)) : 0;
+  return Number.isFinite(n) ? Math.max(0, Math.min(SURVIVAL_STEPS.length, n)) : 0;
 }
```

```diff
   window.__rsw.survival = survival;
+  window.__rsw.survivalSteps = SURVIVAL_STEPS; // objhook slice-0 probe
```

(`:6908-6909` context.) Binding name stays `SURVIVAL_STEPS`, so consumers
at `:5885-5888`/`:6885` need **zero** edits. TDZ: ESM evaluates imports
before the module body, so `sanitizeObjIndex` (only ever called from
load/save at runtime, `:4309`/`:4329`, never during top-level evaluation)
always sees an initialised binding — this ordering is exactly what the
boot smoke proves.

### 2.3 `web/objectives_test.html` — import beside `:57`, delete `:59-64`

```diff
 <script type="module">
 import { createObjectives } from './objectives.js';
+import { SURVIVAL_STEPS } from './survival_steps.js';

-// Day-1 route: west town-limit sign, the strip, then Town Hall.
-const STEPS = [ /* :61-63 drifted literals */ ];
+// Day-1 route: the shipped chain (web/survival_steps.js) — one source.
+const STEPS = SURVIVAL_STEPS;
```

Nothing else in the page changes: bounds (`:81-91`), start offset (`:110`,
still outside even the smaller shipped sign radius: offset distance
≈134 m > 16), draw and `stepAt` all derive from `STEPS`. Note the manual
feel tightens (shipped radii 16/45/24 vs page 22/35/26) — intended.

### 2.4 Freeze semantics (normative)

- `Object.freeze(array)` blocks push/pop/splice/length/index writes;
  per-step `Object.freeze` blocks field writes. Steps are flat
  (string/number fields only), so this pair is a complete freeze — no
  recursive helper needed.
- Modules are strict mode: a stray mutation attempt elsewhere throws
  `TypeError` at the mutating line instead of corrupting both importers.
  That loud failure is the point; do not wrap consumers to swallow it.
- `createObjectives` is freeze-agnostic (copies at `objectives.js:26-33`),
  and `setSteps` (`:112-117`) re-normalizes, so a future chain swap must
  pass a *new* array — which is the correct forcing function.

### 2.5 Rollback

Single revert, no data migration: delete `web/survival_steps.js`, restore
the `game.js:6852-6864` const, restore `Math.min(3, n)`, restore the page
literal, drop the probe line. `rsw.survival.v1` format is untouched and
`objIndex ∈ 0..3` means the same thing on both sides of the revert, so
existing saves stay valid either way. Rollback is only semantics-safe
*before* anyone extends the chain past 3 steps — after that, the old
hardcoded clamp would silently truncate restores (restore §2.2 tie first).

## 3. Top risks

1. **Module-graph break = blank game.** A wrong relative path or a 404 on
   `survival_steps.js` kills the entire `game.js` module, not just
   objectives. Both importers sit in `web/`, so `./survival_steps.js` is
   correct for both; Pages ships the `web/` tree (objhook §2). Mitigation
   is the mandatory boot smoke (§4.1), run before the test-page half lands.
2. **Freeze vs an unseen mutator.** Grep at HEAD shows reads only
   (`:5885-5888,6885`), but a future edit that annotates steps in place
   will now throw. Accepted: loud-at-apply-time beats silent drift; the
   fix then is to copy in `normalize`, not to unfreeze.
3. **Clamp tie silently follows a broken module.** If the extracted table
   were ever empty, `sanitizeObjIndex` clamps everything to 0 and the
   chain vanishes without an error. The drift test asserts
   `length >= 1` + finite fields (§4.2) as the tripwire.
4. **Probe timing misread.** `__rsw.survivalSteps` exists only after
   `initSurvival()` (`game.js:6909` neighbourhood, i.e. after town load).
   Drivers must poll; asserting it right after module load will flake.
   (If a pre-init readiness flag is ever needed, set it beside
   `__rsw` creation `:271` instead — separate decision, not this slice.)
5. **Test-page behaviour change mistaken for regression.** Smaller radii
   and shifted centres make manual WASD runs reach steps at different
   spots. In-page geometry is auto-derived; only the feel changes, by
   design (shipped truth wins).
6. **HEAD drift.** Brief HEAD ≠ tree HEAD (header note). Re-read
   `:4295-4298` + `:6854-6864` at apply time; if either moved, re-derive
   the diff hunks rather than force-applying this doc.

## 4. Proof bar (implementing slices must pass all)

1. **Boot/import-order smoke (mandatory, gate for §2.2 before §2.3):**
   serve the repo root, load `index.html` headless → zero console/page
   errors, `window.__rsw.survivalSteps` present, deep-equal to the 3
   shipped tuples `(id,x,y,radius,text,hint)`, `Object.isFrozen` true for
   the array and every step, and survival start still replay-restores a
   seeded `objIndex` (3 → complete, 99 → clamped to 3, −5 → 0).
2. **Drift test:** grep shows exactly one `SURVIVAL_STEPS` definition
   (`web/survival_steps.js`); `game.js` and `objectives_test.html` import
   it; drifted page literals (`1560`, `2250`, `-2540` page values) absent
   from the page; a scratch copy with one centre moved 500 m fails the
   tuple deep-equal (negative control), and a `radius: 0` scratch step
   fails the `total === steps.length` check via `normalize` drop
   (`objectives.js:25`).
3. **Node-level import check:** `node -e` dynamic-import of
   `web/survival_steps.js` succeeds standalone (proves purity: no
   three/DOM/storage pulled in), asserts length ≥ 1, unique ids, finite
   `x/y`, `radius > 0`.
4. **Test-page smoke:** `web/objectives_test.html` loads with zero console
   errors, canvas bounds derive from shipped centres, steps render in
   order, and the in-page `STEPS` is the imported frozen array
   (identity/log check; full self-check hook is objhook slice 1, out here).
5. **No save-format change:** existing `rsw.survival.v1` fixture loads
   identically pre/post; `sanitizeObjIndex` output unchanged for all
   inputs while `length === 3`.

## 5. Slice order

| Step | Content | Gate |
|---|---|---|
| **A — module + game** (S) | `web/survival_steps.js`; `game.js` import + delete local const + `sanitizeObjIndex` tie + `__rsw.survivalSteps` probe (§2.1–2.2, 2.4). | Proof 1 (boot smoke) before B; rollback §2.5 touches only these two files. |
| **B — test page** (S) | `objectives_test.html` import + delete literal (§2.3). | Proof 2, 3, 4. |
| **Out of scope** | objhook slice 1 page hook (`__objectivesTest`/`__testResult`), slice 2 distance HUD (`objDistance` both sites), slice 3 runner; filling the post-chain void; any chain extension. | — |

Skipped / not checked: no page or game was executed in this lane (spec
only, per brief); `pages.yml` web-tree shipping taken from objhook §2, not
re-read; whether any tooling enumerates `web/*.js` by filename (none found
in `index.html`/imports at HEAD) not exhaustively searched beyond grep.
