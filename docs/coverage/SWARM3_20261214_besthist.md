# SWARM3 2026-12-14 — Besthist append-path implementation spec

> Cloud/light lane: no browser, code, or Blender edits. Sources via junction
> at game HEAD `93fc92e` (verified `git rev-parse --short=7` → `93fc92e`;
> `rsw.best` scalar still live, no `e3`/history key exists):
> `web/game.js` (best store `:107-145`, inventory quarantine `:4244-4257`,
> photo loader `:1288-1305`, keys/buttons `:4000-4081`, run lifecycle
> `:5799-6060`, labels `:6141-6153`, timer `:6166-6188`, probes `:5353`,
> init `:6991-7012`), `index.html:149-164,166-218`. Lanes this spec sits on:
> `SWARM3_20261214_bestsplit.md` (e3 buckets, writer audit, slice order —
> **wins on bucket shape/order**), `SWARM3_20261214_recordhist.md` (hist
> schema/UI/proof H1–H9 — **wins on history shape/copy**). This doc covers
> only what those left imprecise: the exact append call sites, run-id
> dedupe, snapshot-at-start delta, corrupt-history quarantine, and
> private-mode behaviour. Diff snippets are **NOT applied**.

## Verdict: CONDITIONAL GO (append path only, bundled with bestsplit e3)

Ship `appendHistClose()` as **one runtime function, called at exactly the
three banking closes, reading only run-captured globals** — never deriving
bucket/score-context from live `state` at close time:

- **Three call sites:** `finishRun` timed branch (after the bucket bank,
  after the survival early-return), `startRun :5802` (adjacent to the
  existing `rememberBest()`, **before** `:5804/:5808/:5810`), and
  `quitToTitle :6010` (adjacent to `rememberBest()`, before survival is
  cleared `:6014-6018`). `pauseGame :5979` explicitly gets **no** append.
- **Run-id/dedupe:** a session-local monotonic `histRunSeq` minted in
  `startRun` *after* the outgoing append; `histAppendedRunId` marks the
  consumed run. Finish→Quit and finish→Skate-again double-banks collapse
  to one entry. Run-ids are never persisted (no run survives reload).
- **Snapshot-at-start:** `histRunStartBest = state.best[bucket]` minted
  after `:5808` *and* after outgoing banking — record/tie/delta judge
  against it, so pause-banking at `:5979` cannot poison the delta. This
  **supersedes** bestsplit's `prevBest = state.best[mode]` live read for
  the delta/record-announce only; bucket banking stays bestsplit's.
- **Quarantine:** corrupt/oversize/wrong-`v` history is copied verbatim
  (truncated at 4096 chars) to `rsw.besthist.e3.bad`, write-if-absent,
  once; the corrupt original is **not overwritten at boot** — the first
  real append is what replaces it with valid history. Serialized writes
  are kept ≤4096 chars by popping oldest entries.
- **Private mode:** history uses bestsplit's shared `storeGet`/`storeSet`
  + `bestPersist` flag (no second flag). A failed hist write never blocks,
  rolls back, or re-triggers the bucket bank in the same close.

No-go conditions: (a) shipping before/without the bestsplit e3 split
(entries would mix timed/free provenance permanently); (b) deriving any
close-time value (bucket, prev-best, score) from post-reassignment live
state; (c) ever deriving a best from history contents.

## Glossary (6)

- **Close** — a run ends: timer expiry (`finishRun :6028`), or banking on
  Restart/again/R/Enter (`startRun :5802`) or Quit (`quitToTitle :6010`).
  Pause (`:5979`) and resume are not closes.
- **Captured bucket** — `histRunBucket` (`'timed'|'free'|null`) frozen at
  run mint from the new run's mode; survival → `null`. Hist appends read
  this, never live `bestBucket()`.
- **Run-start snapshot** — `histRunStartBest`: the captured bucket's best
  at mint, after outgoing banking. Record/tie/delta are judged vs it.
- **Run-id / appended mark** — session-local `histRunId` (mint counter)
  and `histAppendedRunId` (last consumed id). Dedupe is `===` on these;
  neither is persisted.
- **Quarantine** — verbatim copy of corrupt raw history to
  `rsw.besthist.e3.bad` (write-if-absent, ≤4096 chars), preserving the
  evidence while the in-memory history restarts empty.
- **Seed entry** — `[0, legacy, 'e2', 4]`, at most one per bucket, only
  when no valid history ever loaded and sanitized legacy `rsw.best > 0`.
  Provenance label, never dated, never reseeded over valid history.

## Append-path audit (HEAD `93fc92e`, grep-verified)

All line numbers are **pre-edit HEAD anchors**; bestsplit's replacement of
`:121-145` shifts everything below it. Re-grep by function name when
applying. `rememberBest` callers (grep, exhaustive): `:5802`, `:5979`,
`:6010` — plus the inline duplicate in `finishRun :6041-6046`.

| Path | Trigger chain | Banks today | Append site (spec) |
|---|---|---|---|
| **Timer expiry** | `update :6178` (`state.timed` && `time<=0 :6166-6180`) → `finishRun('timer') :6028` | Inline `:6041-6046`: `record = score > state.best`, `saveBest()`; survival returns earlier `:6037-6039` | After timed bank, before `setOverLabels :6047` — reachable only past the survival return |
| **Pause→Restart / play Restart / again** | `restart-btn :4069`, `again-btn :4070`, `over-free-btn :4071`, `R :4004-4006`, Enter-on-over `:4009-4011` → `startRun :5799`; banking guarded by mode ∈ {play,paused,over} `:5802` | `rememberBest()` **before** `state.timed` reassigned `:5808` and `state.score=0 :5810` | Adjacent second statement at `:5802`, inside the same condition, before `:5804` survival reassignment |
| **Quit (pause or over)** | `quit-btn :4072` (paused), `over-quit-btn :4073` (over, post-finish double-bank) → `quitToTitle :6008` | `rememberBest() :6010`, then survival cleared `:6014-6018` | Adjacent second statement at `:6010`, before survival clear |
| **Pause (NOT a close)** | `P/Esc :4000-4002`, pause btn `:4074-4077`, `visibilitychange :4080` → `pauseGame :5976` | `rememberBest() :5979` — banks **live** score into the bucket every pause; poisons any live prev-best read | **None.** No append, no mint, no snapshot touch. Bank-only (bucketed by bestsplit) |
| **Survival closes** | `finishRun('death') :6187,:6833` → early return `:6037-6039`; survival quit/restart/again pass `rememberBest` guard `:139` / `over-free :4071` swaps mode | Never banks | None reachable: captured bucket is `null`, append returns before anything |
| **Title entry** | Play/free/survive buttons `:4065-4067` → `startRun` with `mode==='title'` | `:5802` condition false — nothing outgoing | No append; mint only (below) |
| **Resume** | `resumeGame :5988` | — | None. Snapshot/mint untouched |
| **Boot** | town.json `.then :6991-6993`, inside the `:7010` catch that misreports throws as map-load failure | `state.best = loadBest()` | Hist load after bestsplit migration + bucket loads; must never throw |

Exhaustiveness check: `startRun(` callers are exactly `:4006,:4010-4011,
:4065-4071`; `quitToTitle()` callers exactly `:4072-4073`; `finishRun(`
callers exactly `:6178` (timer) and `:6187,:6833` (survival death).
Every session-ending route funnels through one of the three sites above —
there is no fourth close to discover.

Two orderings inside `startRun` are load-bearing and both are invisible
to casual testing:

1. **Append-outgoing before mint-new.** At `:5802` the globals
   (`histRunBucket/StartBest/Id`) still describe the *outgoing* run.
   Minting first would overwrite them with the incoming run's bucket
   (read after `:5808`) and append the old score into the wrong bucket
   with the wrong snapshot — bestsplit Risk 3, recreated for history.
2. **Snapshot after outgoing banking (same-bucket restart).** Mint reads
   `state.best[newBucket]` *after* `:5802` banked the outgoing run. A
   timed restart that banked 1,500 must snapshot the new run at 1,500,
   or finishing the new run at 1,500 falsely announces `+300 — was 1,200`
   against a best that already stood at 1,500 before the run began.

## Spec per site (exact, NOT applied)

### Shared runtime (defs ride with bestsplit's primitives at `:121-145`)

```js
// Besthist append path: see docs/coverage/SWARM3_20261214_besthist.md
// INVARIANT: history NEVER feeds best computation. Buckets are truth;
// history is display-only evidence and may lag or lose entries.
const HIST_KEY = 'rsw.besthist.e3', HIST_BAD = HIST_KEY + '.bad';
const HIST_MAX = 10, HIST_MAX_CHARS = 4096, HIST_SCORE_MAX = 99999999;
let bestHist = { v: 1, timed: [], free: [] };
let histRunSeq = 0, histRunId = 0, histRunBucket = null;
let histRunStartBest = 0, histAppendedRunId = 0;

function mintHistRun() { // call ONLY in startRun, after :5808 (see §Site 2)
  histRunId = ++histRunSeq;
  histRunBucket = state.survival ? null : (state.timed ? 'timed' : 'free');
  histRunStartBest = histRunBucket ? Math.round(state.best[histRunBucket] || 0) : 0;
}
function appendHistClose() { // returns flags; 0 = appended-plain / no-op
  if (state.survival || !histRunBucket) return 0;
  if (histAppendedRunId === histRunId) return 0; // finish→quit/again dedupe
  const score = Math.min(HIST_SCORE_MAX, Math.max(0, Math.round(state.score) || 0));
  const record = score > histRunStartBest;
  const tie = !record && score === histRunStartBest && score > 0;
  const flags = record ? 1 : tie ? 2 : 0;
  histAppendedRunId = histRunId; // BEFORE save: a failed save must not re-append on the next close of this run
  bestHist[histRunBucket].unshift([Date.now(), score, BEST_ERA, flags]);
  bestHist[histRunBucket] = bestHist[histRunBucket].slice(0, HIST_MAX);
  saveBestHist();
  return flags;
}
```

Design notes, each forced:

- **No parameters.** Bucket/snapshot/id come from the captured globals;
  score from `state.score` *at the call site*, which is still the
  outgoing/finishing score at all three sites (pre-`:5810` reset in
  `startRun`; never reset in `quitToTitle`/`finishRun`). A parameterised
  helper invites a caller to pass post-reassignment values.
- **Captured bucket vs bestsplit's live `bestBucket()`.** Banking keeps
  bestsplit's live derivation (correct at all three sites by ordering).
  History uses the capture, so even a future refactor that moves banking
  cannot silently re-bucket a history entry — proof H5 asserts the two
  agree at every close today.
- **Score 0 still appends** (plain flag `0`), including an accidental
  tap-start→quit free close. Cap absorbs it; suppressing zeros would
  need a per-site judgement call and would break "last N closes" honesty
  for timed expiries. (Recordhist §Schema 4, adopted.)
- **`histAppendedRunId` is set before `saveBestHist()`**, and the
  in-memory `unshift` happens regardless of save outcome. In private
  mode the entry lives for the session, the run is still marked
  consumed, and a later Quit/again of the same run cannot double it.
- **Session-local ids only.** Nothing survives reload: boot lands in
  `title` mode with `histRunId = 0`, `:5802` does not bank from title,
  and `appendHistClose` returns on `!histRunBucket`. Persisting the id
  would add a schema field for an impossible case (no run-resume exists).

### Site 1 — `finishRun` timer path (`:6028-6060`, timed branch only)

```diff
   if (state.survival) { … return; }              // :6037-6039 — append unreachable for survival
   const score = Math.round(state.score);
-  const record = score > state.best;
-  if (record) { state.best = score; saveBest(); }
+  const mode = bestBucket();                    // bestsplit: 'timed' on this path
+  if (score > state.best[mode]) { state.best[mode] = score; saveBest(mode); } // bank vs LIVE bucket (bestsplit)
+  const flags = appendHistClose();              // record/tie vs SNAPSHOT (histRunStartBest)
+  const record = !!(flags & 1), tie = !!(flags & 2), prevBest = histRunStartBest;
   setOverLabels(false);
   …
-  overLine.textContent = record ? 'New best score.' : …
+  overLine.textContent = record ? (prevBest > 0
+      ? `New best (2:00)! +${(score - prevBest).toLocaleString()} — was ${prevBest.toLocaleString()}` // recordhist copy
+      : `First best (2:00): ${score.toLocaleString()}`)
+    : tie ? `Tied your best (2:00): ${score.toLocaleString()}` : …; // existing coaching lines otherwise
```

- Placement is **after the survival return and after the bank**, before
  `setOverLabels :6047`. Placing it above `:6037` would append survival
  deaths before the guard could stop it (the `state.survival` check in
  the helper is belt-and-braces, not the primary defence).
- `record` for copy **comes from the returned flags**, not a second
  local computation — one definition of record, in the helper.
- Announce-vs-bank divergence is intended: pause-banked 1,500 (prev
  1,200), finish at 1,400 → no new bank (1,500 stands), but flags say
  record and the line announces `+200 — was 1,200`, while the Best cell
  (`overBest :6053`, live bucket per bestsplit) shows 1,500. See Risk 4.
- Layer-1 dedupe already exists here: `mode === 'over'` guard `:6029`.
  The run-id mark is layer 2, for the Quit/again that follow.

### Site 2 — `startRun` pause-restart (`:5799-5810`) + mint

```diff
 function startRun(timed, survivalMode) {
   if (state.mode === 'loading') return;         // :5800 — no append, no mint (run never existed)
   clearTransientOverlays();
-  if (state.mode === 'play' || state.mode === 'paused' || state.mode === 'over') rememberBest();
+  if (state.mode === 'play' || state.mode === 'paused' || state.mode === 'over') {
+    rememberBest();      // OUTGOING run banks (bestsplit bucket read NOW, pre-:5808)
+    appendHistClose();   // OUTGOING run appends — globals still describe it; do not move below :5808
+  }
   const isSurvival = survivalMode === true && !!survival;
   state.survival = isSurvival;                  // :5804
   …
   state.mode = 'play';
   state.timed = isSurvival ? false : timed !== false;   // :5808
+  mintHistRun();       // NEW run: bucket + snapshot AFTER outgoing bank and mode assignment
   state.time = …; state.score = 0;              // :5809-5810
```

- This one site closes **four** user gestures: pause→Restart (`:4069`),
  play→`R` (`:4006`), over→Skate again (`:4070`), over→Enter (`:4010`),
  plus over→Free skate (`:4071`) when the outgoing run was timed (already
  appended by Site 1; dedupe makes this call a no-op) or survival
  (captured bucket `null`; no-op by guard — the outgoing survival score
  must never land in the incoming `free` bucket).
- From title (`:4065-4067`) the append branch is skipped by the existing
  mode condition and only `mintHistRun()` runs — correct: there is no
  outgoing run, and the new run still needs its snapshot.
- `mintHistRun()` after `:5808` but before `:5810` is arbitrary w.r.t.
  the score reset (snapshot reads `state.best`, not score); the binding
  constraints are *after* `:5802` banking and *after* `:5808` mode
  assignment. The comment at the call must say so.

### Site 3 — `quitToTitle` (`:6008-6026`)

```diff
 function quitToTitle() {
   clearTransientOverlays();
-  rememberBest();
+  rememberBest();      // bank outgoing bucket (survival guard inside)
+  appendHistClose();   // before survival cleared :6014-6018 / mode='title' :6019
   grind = null; manual = null; leaveCompare();
   if (state.survival) { … }
```

- Covers pause→Quit (`:4072`, first append for that run) and
  over→Quit (`:4073`, deduped no-op if Site 1 already appended).
- Pre-`:6014` placement matters only for the helper's `state.survival`
  belt-check; the captured bucket already encodes it. Keep the ordering
  anyway so the helper's contract ("call while the run is still live")
  holds uniformly at all three sites.

### Non-site — `pauseGame :5976-5986` (explicitly unchanged)

`rememberBest()` at `:5979` stays bank-only. It must not append, mint,
or touch the snapshot — that is the entire defence against the delta
poison: pause banks the *bucket* (bestsplit semantics, unchanged) while
`histRunStartBest` keeps the run-start value that Site 1 judges against.
`resumeGame :5988` likewise touches nothing hist-related.

### Loader / quarantine / 4096 guard / private mode

```js
function sanitizeHistEntry(e) {
  if (!Array.isArray(e) || e.length < 4) return null;
  const ts = Math.round(Number(e[0])); if (!Number.isFinite(ts) || ts < 0) return null;
  const score = Math.min(HIST_SCORE_MAX, Math.max(0, Math.round(Number(e[1])) || 0));
  const era = /^[a-z0-9]{1,8}$/.test(e[2]) ? e[2] : BEST_ERA;
  const flags = Number.isFinite(Number(e[3])) ? Math.round(Number(e[3])) & 7 : 0;
  return [ts, score, era, flags];
}
const sanitizeHistList = a => (Array.isArray(a) ? a : []).map(sanitizeHistEntry).filter(Boolean).slice(0, HIST_MAX);
function quarantineHist(raw) {
  if (storeGet(HIST_BAD) === null) // write-if-absent, once: first corruption is the evidence
    storeSet(HIST_BAD, raw.length > HIST_MAX_CHARS ? raw.slice(0, HIST_MAX_CHARS) : raw);
}
function seedHist() {
  const legacy = sanitizeBest(storeGet('rsw.best'));
  if (legacy > 0) for (const b of ['timed', 'free']) bestHist[b].unshift([0, legacy, 'e2', 4]);
}
function loadBestHist() { // NEVER throws (boot sits in the :7010 town-load catch)
  try {
    bestHist = { v: 1, timed: [], free: [] };
    const raw = storeGet(HIST_KEY);
    if (raw === null) { seedHist(); saveBestHist(); return; }        // absent (or get-threw → private): create
    if (raw.length > HIST_MAX_CHARS) { quarantineHist(raw); seedHist(); return; } // oversize: no boot write (below)
    let p = null; try { p = JSON.parse(raw); } catch (e) { /* fall through */ }
    if (!p || typeof p !== 'object' || p.v !== 1) { quarantineHist(raw); seedHist(); return; }
    bestHist = { v: 1, timed: sanitizeHistList(p.timed), free: sanitizeHistList(p.free) }; // valid: no reseed, no boot rewrite
  } catch (e) { bestPersist = false; bestHist = { v: 1, timed: [], free: [] }; }
}
function saveBestHist() {
  let s = JSON.stringify(bestHist);
  while (s.length > HIST_MAX_CHARS && (bestHist.timed.length || bestHist.free.length)) {
    if (bestHist.timed.length >= bestHist.free.length) bestHist.timed.pop(); else bestHist.free.pop();
    s = JSON.stringify(bestHist);
  }
  storeSet(HIST_KEY, s); // bestsplit helper: catch flips bestPersist, never throws, never rolls back the bank
}
```

Init wiring (after bestsplit's `:6991` migration + bucket loads):

```diff
     migrateBestStores();
     state.best.timed = loadBest('timed'); state.best.free = loadBest('free');
+    loadBestHist();
     state.mode = 'title';
```

Decisions, each worth stating because the precedents pull both ways:

- **Quarantine key `.bad`, write-if-absent** (recordhist §Migration). This
  deliberately differs from inventory's `INV_KEY + '.bak'`
  overwrite-each-time copy (`:4256`): hist is display-only evidence, and
  the *first* corruption is the diagnostically useful one. Inventory's
  load-bearing rule is kept where it matters — **never destroy the only
  copy before a replacement exists** — see next bullet.
- **Corrupt original survives boot.** On the corrupt/oversize paths
  `loadBestHist` does **not** write at boot (unlike the absent path,
  which creates the key). The corrupt raw stays in `rsw.besthist.e3`
  untouched, the `.bad` copy holds the evidence, and the first real
  `appendHistClose()` save overwrites the corrupt original with valid
  history (seed included). Until then, every boot re-derives the same
  in-memory seed deterministically from legacy — display-identical,
  nothing persisted, no duplicate seeds possible. If the quarantine
  write itself failed (quota), the original is still the sole copy and
  is still preserved at boot; the first append then overwrites it —
  accepted here (unlike inventory grants) because buckets, not history,
  carry the player's record.
- **Entry-level vs store-level corruption.** Unparseable JSON, non-object,
  `v !== 1`, or `raw.length > 4096` → store-level quarantine + empty.
  Individual bad entries inside a valid store are dropped by
  `sanitizeHistEntry` without quarantining the whole list. Unknown
  top-level fields ride along in memory? No — they are dropped on the
  next save (same accepted tradeoff as photo `:1296-1300`; `v` gates
  future shapes).
- **4096 guard, both sides.** Load-side: oversize raw is quarantined
  (truncated copy) instead of parsed, bounding parse cost and the
  evidence copy. Save-side: while serialized > 4096 chars, pop the
  oldest entry (array tail) from the longer bucket. At `HIST_MAX = 10`
  per bucket with whitelisted eras the expected size is <1.5 KB, so the
  save-side loop is defence-in-depth against future schema growth —
  proof H6 asserts the bound, not that the loop fires at current caps.
- **Private mode, exactly.** `storeGet` conflates "absent" and "get
  threw" (both `null`, with `bestPersist` flipped on throw — bestsplit
  design). Consequences accepted: in private mode every boot takes the
  absent path, re-seeds in memory from legacy-if-readable, and attempts
  a creating save that fails harmlessly. Boot reaches title, Records
  shows session runs, title gains `(not saved this session)` via
  `paintBest()`. A `setItem` throw mid-session flips the same flag; the
  in-memory entry and the bucket bank both stand. No hist failure path
  may throw into `:7010`'s catch and masquerade as a map failure.

## Top risks

1. **Mint-before-append overwrite — HIGH.** Moving `mintHistRun()` above
   the `:5802` append (e.g. "tidy-up" during the bestsplit edit) makes
   every restart/again close append the outgoing score into the
   *incoming* bucket against the *incoming* snapshot. One-line move,
   passes casual play. Mitigation: the two blocks carry comments naming
   each other's ordering constraint; H5 exists solely for this.
2. **Snapshot-before-bank same-bucket false record — HIGH.** Minting
   before `:5802` banking snapshots a same-mode restart at the
   pre-bank best, so re-finishing at the just-banked value announces a
   phantom record. Mitigation: mint strictly after `:5808`; H3b.
3. **Implementing delta from bestsplit's live `prevBest` — HIGH.**
   Bestsplit's finishRun snippet (`prevBest = state.best[mode]`) is
   correct for banking and wrong for the announce line: any pause
   (`:5979`) before the finish poisons it (recordhist's 1,500→1,400
   case). This spec supersedes that one read; say so in the commit/PR
   text so a reviewer doesn't "fix" it back. H3.
4. **Announce/Best-cell mismatch after pause-banking — MEDIUM.**
   `+200 — was 1,200` above a Best cell reading 1,500 looks broken even
   though both numbers are correct (delta vs snapshot; best vs live
   bucket). Accepted in S (recordhist copy); if playtest flags it, the
   fix is copy ("was 1,200 at run start"), never re-deriving from live.
5. **Corrupt-path seed flicker — MEDIUM.** A corrupt store with no
   subsequent close re-derives the seed in memory on every boot and
   never persists anything; a downgrade-era legacy bump in that window
   changes the displayed seed. Display-only, self-heals on first append.
   Documented here so it isn't filed as a reseed bug. H1/H8.
6. **Multi-tab read-modify-write loss — MEDIUM (accepted).** Two tabs,
   one `localStorage`: concurrent closes can lose an entry to
   last-writer-wins. Run-ids do not collide harmfully (each tab's run is
   its own; dedupe is intra-tab). History is non-authoritative by
   design — provided no future code derives best from it (invariant
   comment at the key, §Shared runtime).
7. **4096 guard false confidence — LOW.** At current caps the save-side
   loop can never fire (era whitelist + score clamp + 10/bucket ≪ 4096);
   it only earns its keep if a future schema grows entries. Keep it as
   a bound, assert it as a bound (H6), don't claim it as exercised logic.

## Slice order (reconciled with bestsplit)

One build, intra-build order — each step depends on the previous, none
ships alone (bestsplit §Slice order 1–2, recordhist Risk 1):

0. **Downhill S1** (drag unscale) — makes the `e3` suffix true from boot 1.
1. **Bestsplit primitives + migration** (`:121-145` replacement:
   `BEST_ERA`, `storeGet/storeSet`, `bestPersist`, `migrateBestStores()`,
   `sanitizeBest`, bucketed `loadBest/saveBest`, `state.best` object
   `:109`, init `:6991`) including the `HIST_*` constants/globals above —
   constants only, no behaviour yet.
2. **Bestsplit `rememberBest` bucket** (`:138-145`) — `pauseGame :5979`
   behaviour changes here (banks active bucket); hist still inert.
3. **Bestsplit `finishRun` bucket bank** (`:6041-6046`) — bank vs live
   bucket only; the snapshot-based announce line waits for step 5. This
   intermediate state is known-wrong for H3 and must not ship if the
   build is split (it won't be — one build).
4. **Bestsplit `paintBest`/labels + challenge key swap** — title two-bucket
   line, `setOverLabels` bucket label. (Records panel DOM is recordhist
   UI lane, same build, after this.)
5. **Hist load**: `sanitizeHistEntry/List`, `quarantineHist`, `seedHist`,
   `loadBestHist`, `saveBestHist`; init call after bucket loads.
6. **Hist run tracking**: `mintHistRun()` in `startRun` after `:5808`;
   `appendHistClose()` definition.
7. **Append hooks + delta copy**: Site 1 (finishRun flags-driven line),
   Site 2 (`:5802` adjacent), Site 3 (`:6010` adjacent). `pauseGame`
   explicitly untouched.
8. **Proof bar below, same session** — fixtures + live phone repro, plus
   bestsplit F1/P1–P6 regression. Do not merge on eyeball.

If S1 slips >1 build: delay besthist with bestsplit (recordhist Risk 1) —
an `e3` history written on pre-S1 physics would need relabelling that
buckets-as-ints survive but dated entries do not.

## Proof bar (H1–H9 adapted)

Fixtures via preset-localStorage → reload → dump (bestsplit method;
`window.__rsw.state :5353` for score injection), then live phone repro.
Extends bestsplit F1/P1–P6; none of this ships on code inspection alone.

| # | Case | Assert |
|---|---|---|
| H1 | Boot fixtures: fresh `{}`; legacy `18400`; garbage legacy `"abc"`; hist = invalid JSON; hist `v:2`; hist raw 5000 chars; hist valid JSON with junk entries; hist `.bad` pre-seeded; private-mode stub with `getItem` throwing; stub with `setItem` throwing | Store dumps per §Loader: `.bad` = verbatim raw (truncated ≤4096 only for the oversize case), pre-seeded `.bad` untouched; corrupt original **byte-identical after boot** (no boot write), replaced only by first append; junk entries dropped, valid kept; boot 2 display byte-identical (idempotent, no duplicate seeds); private boots reach title (no town-load error), show `(not saved…)`, buckets still bank in-memory |
| H2 | Dedupe: timed finish → Quit; timed finish → Skate again; timed finish → `R`; pause → Quit; pause → Restart | Exactly **one** entry per run in every sequence; bucket banked once (value-wise); `histAppendedRunId` consumed per run |
| H3 | Pause-bank poison (a): timed best 1,200 → pause at 1,500 (banks bucket, appends nothing) → resume → finish 1,400. (b) Same-bucket restart: best 1,200, outgoing 1,500 via pause→Restart, new run finishes at exactly 1,500 | (a) One entry, flag record, line `+200 — was 1,200`, Best cell 1,500 (live), pause appended 0 entries. (b) New run flagged **tie** (snapshot 1,500 taken after outgoing bank), not record vs 1,200 |
| H4 | Tie & first: score == snapshot (>0); fresh profile first timed run; score 0 expiry | `Tied your best…` / `First best…` copy; flags `2` / `1` (+no `+0`); zero close appends plain `0` in `timed` |
| H5 | Ordering trap: free 900 → pause → Restart (incoming timed); then finish incoming timed run at its own snapshot; sub-case: survival run → over → Free skate (`:4071`) with score >0 | Outgoing entry in `free` only, timed bucket/snapshot minted for the new run post-`:5808`; survival sub-case appends **nothing** until the free run itself closes. Fails iff bucket/snapshot read after reassignment or mint precedes append |
| H6 | Cap & bound: 12 closes per bucket (scripted via probe reload cycles or direct appends in harness) | Lists length 10, oldest dropped incl. seed eviction only by real closes, serialized hist < 4096 chars (expected <1.5 KB); save-side pop loop asserted by bound, load-side oversize asserted in H1 |
| H7 | Survival: death, quit-from-pause, restart, over→again — all with score >0 | No entry in either bucket from any survival close; subsequent non-survival run appends normally (mint recovered) |
| H8 | Downgrade round-trip: e3 build with valid hist → old build banks `rsw.best` bump → e3 boot; plus corrupt-hist variant with no append since corruption | Buckets max-merged (bestsplit F); valid hist **unchanged, no reseed** (legacy bump does not resurrect/augment rows); corrupt variant displays re-derived seed only, persists nothing; title renders bucket > hist max gracefully, no throw |
| H9 | Phone 390×844 Safari: timed record after a pause (H3a shape) → delta line legible against Best cell; finish → Quit (no duplicate on next title visit); fresh profile Records empty states; ≥44 px targets; zero console errors (HUD surface) | Screenshots/recorded taps; desktop evidence does not substitute (repo AGENTS phone rule) |

Skipped by construction (cloud/light): no browser/phone run this pass;
multi-tab race asserted by the read-modify-write reasoning (Risk 6), not
exercised; vehicle dimension excluded (recordhist: vehicle is not part of
a record's identity today).
