# SWARM3 20261214 — Best-score split + era migration spec (results lane × downhill lane)

Sources read 2026-12-14 via junction, game HEAD `93fc92e` (verified
`git rev-parse`): `web/game.js` (best store `:107-145`, challenges
`:1271-1281,1348-1378`, run lifecycle `:5799-5864,5976-6059`, labels
`:6141-6153`, timer `:6166-6181`, buttons/keys `:4004-4011,4065-4073`,
init `:6991-6993`, probes `:5351-5363`), `index.html:149-164,206-218`;
lanes `SWARM3_20261214_results.md` (S slice :101-108),
`SWARM3_20261214_downhill.md` (era bump :186-191, S1 :154-162),
`SWARM3_20261214_archive.md` (M8 :181-185 — considered, not adopted, §Risks).
Cloud/light only: **no code changed, no browser run** — diffs below are
snippets for the boss, NOT applied.

## Verdict

**GO as one build with downhill S1: split `{timed,free}` + era suffix `e3`,
seeded from the legacy scalar, legacy key never written again and never
deleted.** Headline decisions, each forced by a lane conflict:

- **Keys:** `rsw.best.timed.e3` / `rsw.best.free.e3` (results wants
  `.timed`/`.free`; downhill wants `.e3` with S1 — suffix composes both,
  no second migration later). Companion: `rsw.challenges.e3` (downhill
  §Spec), archive copies `rsw.best.e2` / `rsw.challenges.e2`.
- **Never shrink beats era purity (brief requirement):** both E3 buckets
  seed from legacy `max(existing e3, legacy)` — even though legacy may be
  free-inflated and/or pre-batch1. Title timed line on first E3 boot is
  byte-identical to today's display. Fresh-zero E3 (downhill's implied
  "no longer displayed as current", :213-215) is **rejected** under this
  brief; the e2 archive copy preserves the number for a future heritage
  display (archive M8) without lying about provenance.
- **Two writers, one bucket rule:** `rememberBest` (:138) and the inline
  duplicate in `finishRun` (:6042-6045) both bank into
  `state.timed ? 'timed' : 'free'` (survival guard unchanged). Fixing only
  `rememberBest` leaves the bug alive on the timer path — the main path.
- **Labels:** title shows both buckets; results row names the bucket and
  the record line shows the delta. No free-session results screen in this
  slice (results M) — free best still banks silently via pause/quit, now
  into the right store.

## Glossary (6)

- **Timed best:** `rsw.best.timed.e3` — max score in a 120 s run
  (`startRun(true,false)`, `game.js:4066`). The prestige record.
- **Free best:** `rsw.best.free.e3` — max score in an untimed session
  (`startRun(false,false)`, `:4067`). Unbounded by design; not a record
  competitor to timed.
- **Era E3:** physics generation from downhill S1 onward (grade factor
  1.0, `game.js:6219` per downhill spec). E2 = everything before, by
  boss-declared boundary at the S1 build, *not* by when a score was set.
- **Legacy scalar:** today's `rsw.best` decimal string (`:123,132`) —
  provenance unknown (mixed timed/free, mixed pre/post batch1 drag).
  Read-only after migration; never deleted.
- **Archive key:** `rsw.best.e2` / `rsw.challenges.e2` — verbatim
  write-if-absent copy of the legacy value at first E3 boot. Evidence,
  never read by the E3 build (except as migration source via legacy).
- **Bucket:** the active store key for the current run, selected by
  `state.timed` at banking time. Survival has no bucket (guard `:139`).

## Current best-path audit (HEAD `93fc92e`, grep-verified)

Store primitives (`web/game.js`):

| Site | Today | Proposed |
|---|---|---|
| `loadBest()` `:121-128` — `parseInt(rsw.best)`, finite&>0 else 0 | one scalar | `loadBest(mode)` reads `bestKey(mode)`; same sanitiser |
| `saveBest()` `:130-136` — writes `rsw.best`, catch=comment | writers: `:143`, `:6045` only | `saveBest(mode)` + read-max guard (§Spec) |
| `rememberBest()` `:138-145` — guards `state.survival` only (`:139`) | banks **both modes into one key** | adds bucket select; guard unchanged |
| `state.best` scalar `:109`, init `:6991` | `state.best = loadBest()` after town load | `state.best = {timed:0, free:0}` (`:109`), both loaded at `:6991` |

Every `state.best` hit (11, grep): writes only `:142` (rememberBest) and
`:6044` (finishRun); reads `:132,141,5852,6025,6042,6053,6058,6993`. No
other writer exists — the split touches exactly these.

`rememberBest` call sites — which path banks where:

| Caller | Reachable from | Banks today | After split |
|---|---|---|---|
| `startRun` `:5802` (mode play/paused/over) | Restart btn `:4069`, `R` `:4004-06`, again `:4070`, Enter-on-over `:4009-11`, any mode button | outgoing run's score → shared key, **before** `state.timed` is reassigned (`:5808`) and score reset (`:5810`) | outgoing bucket — correct **only if** bucket is read inside `rememberBest` before `:5808` executes; moving the call after `:5808` banks a free score into timed (Risk 3) |
| `pauseGame` `:5979` | P/Esc `:4000-02`, pause btn `:4074-77`, `visibilitychange` `:4080` | live score → shared key, every pause (idempotent max) | active bucket; tab-switch pause of a free session now banks free only |
| `quitToTitle` `:6010` | quit btn `:4072` (pause), over-quit `:4073` (double-bank after finishRun, harmless) | shared key | active bucket |
| — `finishRun` inline `:6041-6046` (does **not** call rememberBest) | timer expiry `update :6178` only (timed branch `:6166`); survival death `:6187` returns earlier (`:6037-40`) | shared key; record test `score > state.best` (`:6042`) compares a timed score against a possibly free-inflated store — suppresses "New best" forever | `timed` bucket explicitly; prev-best captured for delta label |
| survival exits | `rememberBest` guard `:139`; `finishRun` early return `:6037-40` | never banks | unchanged — neither bucket |

Mode entry points fixing the bucket: play `:4066` → timed; free `:4067`
→ free; survive `:4065` → survival (timed forced false `:5808`, excluded
by guard); over-free `:4071` → free (from a survival results panel,
outgoing survival score correctly **not** banked: guard still sees
`state.survival` at `:5802`); restart/again/R/Enter-on-over →
`startRun(state.timed, state.survival)` (`:4006,4069-70`), same bucket.

Display sites: `titleBest` painted at `:5852` (startRun), `:6025`
(quit), `:6058` (finishRun), `:6993` (init, only after town.json loads —
title shows static `0` from `index.html:153` until then, pre-existing);
`overBest` at `:6053` (finishRun), overwritten for survival at
`:6092,6133` via `setOverLabels` (`:6141-45`) — untouched.

Adjacent stores (era copy only, **no mode split**): `rsw.challenges`
(`loadChalBest :1272-77`, `saveChalBest :1278-80`, banked per-id at
`:1354`) copies verbatim to `rsw.challenges.e2` and merges per-id-max
into `rsw.challenges.e3`. Challenge bests remain cross-mode (Risk 6) —
splitting them is a separate product decision, not bundled.
`rsw.photo.v1`, `rsw.rider`, `rsw.inventory.v1`, `rsw.base.*.v1`,
`rsw.survival.v1`: untouched (not records; downhill :190-191).

## Migration spec (exact — NOT applied)

**Keys.** Canonical E3: `rsw.best.timed.e3`, `rsw.best.free.e3`,
`rsw.challenges.e3`. Archives (write-if-absent, verbatim):
`rsw.best.e2`, `rsw.challenges.e2`. Frozen forever: `rsw.best`,
`rsw.challenges` — E3 build never writes or deletes them.

**Algorithm** (`migrateBestStores()`, run once at init `:6991` before
bucket loads; re-running it any number of times is a no-op — proven by
Fixtures):

1. `legacyRaw = getItem('rsw.best')`; if non-null and `rsw.best.e2`
   absent → `setItem('rsw.best.e2', legacyRaw)` **verbatim** (even
   garbage — it is evidence, not a number).
2. `legacy = sanitize(legacyRaw)` = today's rule (`:123-124`):
   `parseInt`, finite and `>0` else `0`.
3. If `legacyRaw` non-null: for each mode,
   `setItem(bestKey, max(sanitize(getItem(bestKey)), legacy))`.
   Every-boot max-merge (not once-only): legacy is static under the E3
   build, so this converges after boot 1 and additionally absorbs a
   downgrade-era legacy write (Fixture G). E4 must explicitly retire
   this rule.
4. Challenges: same shape — verbatim `rsw.challenges.e2` write-if-absent;
   parse legacy object (bad JSON → `{}`), per-id `max` into parsed
   `rsw.challenges.e3`, write back. Unknown ids ride along verbatim
   (sanitisation is archive S3, not here).
5. **Never throws.** Every get/set individually caught; any failure sets
   `bestPersist=false` (§Private mode). Load-bearing: init sits inside
   the town.json `.then` — a throw would land in the `:7010` catch and
   be misreported as "Could not load the town map".

**Invariants.** (i) Displayed timed best never shrinks across the
migration: first-boot timed bucket `= max(0, legacy) ≥` today's
displayed value, always. (ii) No key is ever written with a lower value
than it held (max-merge + `saveBest` read-max guard). (iii) Legacy and
archive keys are write-once/read-only. (iv) Idempotent: boot 2+ rewrites
identical values.

**Worked store examples** (relevant keys only; `—` = absent):

| # | Before | After migration | Displayed |
|---|---|---|---|
| A fresh | `{}` | `{}` (no legacy key → no seeds written; buckets lazily created by first `saveBest`) | timed 0 · free 0 — same as today |
| B typical | `rsw.best="18400"`, `rsw.challenges='{"grind":42}'` | `rsw.best` untouched; `rsw.best.e2="18400"`; `timed.e3="18400"`; `free.e3="18400"`; `challenges` untouched; `challenges.e2` verbatim; `challenges.e3='{"grind":42}'` | Best (2:00) **18,400 — unchanged ✓**; Free best 18,400 (grandfathered, declared) |
| C crash mid-migration | `rsw.best="18400"`, `timed.e3="12000"`, free.e3 `—` (e2 already written) | `timed.e3=max(12000,18400)="18400"`; `free.e3="18400"` | never shrinks ✓ |
| D garbage | `rsw.best="abc"` | `e2="abc"` verbatim; both e3 `"0"` | 0/0 — identical to today's `loadBest` catch-path |
| E legacy zero | `rsw.best="0"` | `e2="0"`; both e3 `"0"` | 0/0 ✓ |
| F downgrade→re-upgrade | E3 ran (buckets 18400), old build then banked `rsw.best="19000"` | next E3 boot: both buckets `max(18400,19000)="19000"` | grows only ✓ (old build's own display may shrink vs e3 — old-build problem, accepted) |

## Labels + private mode

**Title** (`index.html:153`): `Best score: N` →
`Best (2:00): <timed> · Free best: <free>`, keeping `#title-best` on the
timed value and adding `#title-best-free`. Both numbers always shown
(honest at 0). One `paintBest()` helper replaces the four scattered
`titleBest.textContent` writes (`:5852,6025,6058,6993`) so no site can
render the scalar shape after the refactor.

**Results** (`setOverLabels :6145`): row 2 label `'Best'` →
`state.timed ? 'Best (2:00)' : 'Free best'` (today only the timed branch
is reachable; the free case future-proofs the results-M summary).
Record line (`:6049`): `'New best score.'` → `` `New best (2:00)! +${score-prevBest}` ``
with prev captured before overwrite; tie (`score === prevBest > 0`) →
`'Tied your best (2:00).'` (closes results Gap 4 cheaply). Session
target row (`index.html:213`) stays timed-only — unchanged here.

**Private mode / quota** (today: `loadBest` catch→0 `:125-127`,
`saveBest` catch comment-only `:133-135`, in-memory best still rises and
displays, lost on reload, undisclosed): preserved, plus disclosure.
`bestPersist` starts true; any caught get/set failure flips it.
`paintBest()` appends ` (not saved this session)` to the title line when
false (small span, snippet below). Migration failure degrades to
Fixture F-in-memory: buckets show legacy-if-readable else 0, boot
succeeds, next reload retries migration from the untouched legacy key.
No other behaviour change — challenges/photo already behave this way
(`:1279,1304`).

## Diff snippets (NOT applied — boss applies)

```diff
--- state init :109
-  comboTimer: 0, spots: new Set(), best: 0, messageTimer: 0, frames: 0,
+  comboTimer: 0, spots: new Set(), best: { timed: 0, free: 0 }, messageTimer: 0, frames: 0,
```

```diff
--- replace loadBest/saveBest/rememberBest :121-145
-function loadBest() {
-  try {
-    const n = parseInt(localStorage.getItem('rsw.best') || '0', 10);
-    return Number.isFinite(n) && n > 0 ? n : 0;
-  } catch (e) { return 0; }
-}
-function saveBest() {
-  try { localStorage.setItem('rsw.best', String(Math.round(state.best))); }
-  catch (e) { /* private mode: the best score simply does not persist */ }
-}
-function rememberBest() {
-  if (state.survival) return;
-  const score = Math.round(state.score);
-  if (score > state.best) { state.best = score; saveBest(); }
-}
+// Best split + era E3: see docs/coverage/SWARM3_20261214_bestsplit.md
+const BEST_ERA = 'e3';
+let bestPersist = true;
+const bestKey = mode => 'rsw.best.' + mode + '.' + BEST_ERA;
+const bestBucket = () => (state.timed ? 'timed' : 'free');
+function sanitizeBest(raw) {
+  const n = parseInt(raw || '0', 10);
+  return Number.isFinite(n) && n > 0 ? n : 0;
+}
+function storeGet(k) {
+  try { return localStorage.getItem(k); } catch (e) { bestPersist = false; return null; }
+}
+function storeSet(k, v) {
+  try { localStorage.setItem(k, v); } catch (e) { bestPersist = false; }
+}
+function migrateBestStores() { // idempotent, merge-never-shrink, never throws
+  const legacyRaw = storeGet('rsw.best');
+  if (legacyRaw !== null && storeGet('rsw.best.e2') === null)
+    storeSet('rsw.best.e2', legacyRaw);
+  const legacy = sanitizeBest(legacyRaw);
+  if (legacyRaw !== null) for (const mode of ['timed', 'free']) {
+    const merged = Math.max(sanitizeBest(storeGet(bestKey(mode))), legacy);
+    storeSet(bestKey(mode), String(merged));
+  }
+  const chalRaw = storeGet('rsw.challenges');
+  if (chalRaw !== null) {
+    if (storeGet('rsw.challenges.e2') === null) storeSet('rsw.challenges.e2', chalRaw);
+    const parseObj = s => { try { const o = JSON.parse(s || '{}'); return o && typeof o === 'object' ? o : {}; } catch (e) { return {}; } };
+    const cur = parseObj(storeGet('rsw.challenges.' + BEST_ERA));
+    for (const [id, v] of Object.entries(parseObj(chalRaw))) {
+      const n = +v;
+      if (Number.isFinite(n) && n > Math.max(0, +cur[id] || 0)) cur[id] = n;
+    }
+    storeSet('rsw.challenges.' + BEST_ERA, JSON.stringify(cur));
+  }
+}
+function loadBest(mode) { return sanitizeBest(storeGet(bestKey(mode))); }
+function saveBest(mode) {
+  state.best[mode] = Math.max(state.best[mode], sanitizeBest(storeGet(bestKey(mode)))); // multi-tab guard
+  storeSet(bestKey(mode), String(Math.round(state.best[mode])));
+}
+function rememberBest() {
+  if (state.survival) return; // survival tracks the haul, not the trick score (unchanged)
+  const mode = bestBucket(); // read NOW: startRun reassigns state.timed after banking (:5802 < :5808)
+  const score = Math.round(state.score);
+  if (score > state.best[mode]) { state.best[mode] = score; saveBest(mode); }
+}
+function paintBest() {
+  if (titleBest) titleBest.textContent = Math.round(state.best.timed).toLocaleString();
+  const tf = document.getElementById('title-best-free');
+  if (tf) tf.textContent = Math.round(state.best.free).toLocaleString();
+  const ns = document.getElementById('best-nosave');
+  if (ns) ns.hidden = bestPersist;
+}
```

```diff
--- challenge keys :1274,:1279 (and init :6991, finishRun :6041-58, labels :6145, title paints)
-    const o = JSON.parse(localStorage.getItem('rsw.challenges') || '{}');
+    const o = JSON.parse(storeGet('rsw.challenges.' + BEST_ERA) || '{}');
-  try { localStorage.setItem('rsw.challenges', JSON.stringify(chalBest)); } catch (e) { /* private mode */ }
+  storeSet('rsw.challenges.' + BEST_ERA, JSON.stringify(chalBest));
```
```diff
--- init :6991-6993
-    state.best = loadBest();
+    migrateBestStores();
+    state.best.timed = loadBest('timed'); state.best.free = loadBest('free');
     state.mode = 'title';
-    if (titleBest) titleBest.textContent = Math.round(state.best).toLocaleString();
+    paintBest();
```
```diff
--- finishRun :6041-6053 (route through the bucket; capture prev for delta)
   const score = Math.round(state.score);
-  const record = score > state.best;
-  if (record) { state.best = score; saveBest(); }
+  const mode = bestBucket(), prevBest = state.best[mode];
+  const record = score > prevBest;
+  if (record) { state.best[mode] = score; saveBest(mode); }
   setOverLabels(false);
   overTitle.textContent = score >= RUN_TARGET ? 'Session made!' : 'Run over';
-  overLine.textContent = record ? 'New best score.' : ...
+  overLine.textContent = record ? 'New best (' + (mode === 'timed' ? '2:00' : 'free') + ')! +'
+      + (score - prevBest).toLocaleString()
+    : score === prevBest && score > 0 ? 'Tied your best.' : ...
-  overBest.textContent = Math.round(state.best).toLocaleString();
+  overBest.textContent = Math.round(state.best[mode]).toLocaleString();
```
Plus: replace `titleBest.textContent = …` at `:5852,6025,6058` with
`paintBest();`; `setOverLabels :6145` →
`: ['Score', state.timed ? 'Best (2:00)' : 'Free best', 'Skate spots hit']`;
`index.html:153` →
`Best (2:00): <strong id="title-best">0</strong> · Free best: <strong id="title-best-free">0</strong><span id="best-nosave" hidden> (not saved this session)</span>`.
Downhill S1 (`game.js:6219`, `0.85*` → unscaled, per downhill spec) lands
in the **same build** — that is what makes the suffix `e3` true.

Explicitly not in this slice: free-session results screen (results M),
challenge mode-split, archive M8 `rsw.best.v2` history object (incompatible
shape — the per-era keys here *are* the history, cheaper), heritage
display of the e2 value, title Enter-starts-Survival (`:4009-11`).

## Top risks

1. **Grandfathered inflation is permanent in `timed.e3` (by design).**
   If legacy was free-farmed, the seeded timed best may take many real
   runs to beat, and "New best" stays suppressed until then — the exact
   symptom being fixed, now frozen at the legacy value instead of
   growing. Never-shrink was chosen over purity; the boss should state
   this trade aloud. Escape hatch if it bites: a future E4 fresh start
   (explicit, announced) — the e2 archive keeps the old number provable.
2. **Era labels are approximate.** `rsw.best.e2` mixes pre-batch1 (drag
   0.55) and batch1 (drag 0.40, HEAD) scores; seeded `e3` values may
   predate S1. Cross-boundary comparisons are invalid until records are
   re-beaten under E3. If S1 slips out of the build, `e3` becomes a lie —
   either delay the split or explicitly re-declare the boundary.
3. **Bucket-capture ordering at `startRun :5802` vs `:5808` (implementer
   trap).** `rememberBest` must read the *outgoing* `state.timed`. Any
   refactor moving banking after the reassignment reintroduces
   cross-mode banking on the Restart path. Proof P3 below exists solely
   to catch this.
4. **The second writer (`finishRun :6044`).** It duplicates rememberBest
   inline and is the only path that announces records. A fix applied to
   `rememberBest` alone passes casual free-skate testing and ships the
   bug on the timed path. Grep `state.best[` after applying: writes must
   exist at exactly the two sites, both bucketed.
5. **Multi-tab lost update (pre-existing, mostly fixed here).** Two tabs
   share one localStorage; the stale tab's `saveBest` could overwrite a
   higher banked value. Today's code has this bug; the snippet's
   read-max guard in `saveBest(mode)` closes it for bests (challenges
   `:1354` still racy — out of scope, noted).
6. **Challenges ride along cross-mode.** `rsw.challenges.e3` is verbatim
   era copy: First Blood etc. can still be banked in free skate and now
   carry an `e3` label. Declared residual; splitting challenges by mode
   needs its own product call (challenges are completionist, not records).

## Slice order

1. **One build: downhill S1 + this spec** (era suffix true from boot 1).
   Intra-build order: store primitives + migration → `rememberBest`
   bucket → `finishRun` bucket → `paintBest`/labels → challenge key swap.
   If S1 is >1 build away, boss chooses: delay split (preferred — one
   migration total) or ship split on `e3` keys with Risk 2 declared.
2. **Proof bar below, same session** — fixtures are deterministic and
   cheap; do not merge on eyeball.
3. Later, separate: results-M free-session summary reusing the free
   bucket (`'Free best'` label already wired in `setOverLabels`);
   archive heritage line ("Best before the '26 scoring: N" from
   `rsw.best.e2`); challenges mode-split decision; E4 policy note.

Never ship the era bump *after* S1 in a separate build: scores banked on
the un-split legacy key between the two builds would need a second
migration and would re-mix modes into the `e3` seed.

## Proof bar (fixtures first, then live repro)

Fixtures run by preset-localStorage → reload → dump. No JS test harness
exists in `tests/` (grep: no `localStorage`/`__rsw` hits) — execute via
browser console/probe page or a throwaway harness page; the probe handle
`window.__rsw.state` (`:5353`) is live for score injection. Old-build
expectation given for the repro that proves the bug existed.

| # | Fixture / repro | Assert |
|---|---|---|
| F1 | Presets A–G from §Migration (fresh; legacy 18400; partial `timed.e3=12000`; `"abc"`; `"0"`; private-mode stub `setItem` throws; downgrade legacy 19000) | Exact store dumps per table; legacy key byte-identical after; boot 2 produces byte-identical stores (idempotent); private boot reaches title (no town-load error), title shows `(not saved this session)`, in-memory buckets still seeded |
| P1 | **Free-bank repro (the bug):** timed.e3 preset `"1200"`; free skate, inject score 5000 via `__rsw.state.score`, pause → Quit to title (`:6010`) | `timed.e3` still `"1200"`; `free.e3="5000"`; title: Best (2:00) 1,200 · Free best 5,000. (HEAD code: `rsw.best="5000"` — inflation reproduced) |
| P2 | Timed expiry: timed.e3 `"1200"`, score 1500 at `0:00` (`:6178`→finishRun) | `timed.e3="1500"`, free untouched; results line `New best (2:00)! +300`, row label `Best (2:00)`, Best cell 1,500 |
| P3 | **Ordering trap:** free run score 900 → pause → Restart button (`:4069`→`:5802`) | `free.e3="900"`, timed unchanged. Fails iff bucket read after `:5808` |
| P4 | Survival: quit/death from survival run with score >0 | Neither bucket moves (guard `:139`) |
| P5 | Visibility pause: free run tab-hidden (`:4080`→`:5979`) | banks free bucket only |
| P6 | Phone (390×844): title both lines legible; timed golden path to results (delta line, ≥44px buttons); zero console errors (HUD surface) | screenshots; `index.html:153` new copy fits the panel without overflow |

Skipped by construction (cloud/light): no browser/phone run this pass;
multi-tab race (P5-adjacent) asserted by code inspection of the read-max
guard, not exercised; survival pacing re-audit stays downhill's follow-up.
