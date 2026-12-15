# SWARM3 2026-12-14 — Record / achievement history UI design

> Cloud/light lane: no browser, code, or Blender edits. Sources via junction
> at game HEAD `93fc92e` (verified by grep: `rsw.best` scalar still live in
> `web/game.js:121-145`; no `e3` key, no history key exists yet):
> `web/game.js` (trick log `:54-87`, best store `:107-145`, challenges
> `:1257-1378`, run lifecycle `:5799-6059`, labels `:6141-6153`, init
> `:6991-6993`), `index.html` (`:80-100` panel CSS, title `:149-164`, pause
> `:166-204`, results `:206-218`); lanes `SWARM3_20261214_archive.md`
> (M8 era history `:181-185`, risk 3 `:106-117`),
> `SWARM3_20261214_results.md` (S slice `:101-108`, gaps 1/4 `:58-90`),
> `SWARM3_20261214_bestsplit.md` (e3 bucket spec, record delta `:163-169`,
> verdict `:16-38`). This doc is the history layer **on top of** bestsplit;
> where the lanes conflict, bestsplit wins (see §Schema → reconciliation).

## Verdict: CONDITIONAL GO (S only, bundled with bestsplit e3)

Ship a bounded, non-authoritative per-mode record history as an **additive
S slice in the same build as the bestsplit `{timed,free}.e3` split** —
never standalone on the legacy scalar, never as a full run log:

- **Store:** one new key `rsw.besthist.e3`, last **10 closed sessions per
  bucket** (`timed`/`free`, newest first), each `[ts, score, era, flags]`.
  The e3 best buckets remain the only source of truth for "best";
  history is display-only evidence and may lag or lose entries without
  ever changing a best (§Risks 5–7).
- **Where it lives:** delta at the emotional moment — results `#overLine`
  (`New best (2:00)! +820 — was 1,200`); the browsable list on **title**
  behind a full-width `Records` toggle (44 px+). **Not on pause** (pause
  banks mid-run at `game.js:5979`; a list there would conflate the live
  run with closed history, and the pause panel is already the most
  crowded surface, `index.html:166-204`).
- **Append rule:** exactly once per *closed* session — timed expiry,
  pause→Restart, pause→Quit (the same three paths that bank today) —
  deduplicated per run. Pause/resume is **not** a close and never
  appends. Record/tie flags are computed against a run-start snapshot
  of the active bucket's best, not against live `state.best`, because
  mid-run pause banking (`:5979`) otherwise poisons the delta (§Schema).
- **Era:** entries carry their era; the single e2 seed entry (carried-over
  legacy best, undated) is explained in place, never given a fake date.
  A future clean era break shows a self-clearing title notice derived
  from "heritage exists, current bucket empty" — zero extra storage.

No-go conditions: (a) landing before/without the mode split — entries
would permanently mix timed/free provenance, the exact bug bestsplit
exists to fix; (b) logging every run unbounded or per-pause snapshots;
(c) deriving best from history max (multi-tab/downgrade gaps would then
*shrink* a player's best, violating bestsplit's never-shrink invariant).

## Glossary (6)

- **Bucket** — active best store for a run, chosen by `state.timed`:
  `timed` (120 s) or `free` (untimed); survival has none (`game.js:139`).
- **Run entry** — one closed session appended to history:
  `[epochMs, score, era, flags]`, newest first, max 10 per bucket.
- **Close** — a session ends: timer expiry (`finishRun :6041`), or
  banking on Restart/Quit (`startRun :5802`, `quitToTitle :6010`).
  Pause (`:5979`) and resume are not closes.
- **Run-start snapshot** — `state.best[bucket]` captured just after the
  new run's mode is assigned (`:5808`); record/tie/delta are judged
  against it, immune to mid-run pause banking.
- **Seed entry** — at most one synthetic entry per bucket recording the
  pre-split legacy best (`era:'e2'`, `ts:0`, flag `seed`). Provenance
  label, not a played run; never dated.
- **Era** — boss-declared scoring/physics generation (`e2` legacy,
  `e3` from bestsplit+downhill S1). Player copy never shows the code:
  `e2` → "old scoring", `e3` → "'26 scoring" (mapping in §UI).

## Current record-display audit (HEAD `93fc92e`, grep-verified)

| Surface / site | Today | Gap for history |
|---|---|---|
| Store `loadBest/saveBest/rememberBest` `game.js:121-145`; `state.best` scalar `:109`; init `:6991-6993` | One unversioned int `rsw.best` (`:123,132`), no date/mode/era/vehicle (archive `:53`); rejects junk to 0 (`:124`) but no capsanity bound | Nothing to hang history on until buckets exist (bestsplit spec, unapplied) |
| Writers (3) | `rememberBest` from `startRun :5802` (outgoing run, before `state.timed` reassigned `:5808`), `pauseGame :5979` (live score, every pause), `quitToTitle :6010`; plus inline duplicate `finishRun :6041-6046` (the only record-announcing path) | Any history writer must hook the 3 closes, skip `:5979`, and dedupe the finish→quit/again double-bank (bestsplit `:80`) |
| Title `index.html:153` `#title-best`; painted `:5852,6025,6058,6993` | Static `0` until town.json loads (`:6993`); unqualified "Best score:" presenting a possibly free-inflated scalar (results Gap 1) | No date, no mode split, nowhere a list could attach without layout work |
| Results rows `index.html:210-213`; labels `game.js:6141-6153` | `Score / Best / Skate spots hit / 2,500`; `'Best'` hardcoded non-survival (`:6145`); survival overwrites value+labels (`:6092,6133`) | Relabel contract must survive any redesign (results `:48`) |
| Record line `game.js:6049-6051` | `record ? 'New best score.'` — strict `>` (`:6042`), no delta, no old-best, no tie acknowledgement; on a record Score row = Best row identical (results `:43,85-90`) | The `+N — was X` presentation has zero implementation today |
| Trick log `game.js:54-87`, inserted before `#again-btn` (`:60-62`) | Inner `max-height:150px; overflow-y:auto; font-size:12.5px` (`:58`) inside the scrolling panel (`index.html:80-85`) — nested scroll, ~6 rows visible (results Gap 3) | Hard placement constraint: history UI must not add a second scroll region |
| Panel/buttons CSS `index.html:80-100` | Panel `max-width:460px`, `overscroll-behavior:contain`, single scroll; buttons 46 px / 54 px `.big` (`:91-94`); `.stat` 15 px tabular (`:98-100`) | Reuse `.stat` idiom; anything interactive ≥44 px tall |
| Adjacent records: challenges `game.js:1342-1345,1354` | Per-id lifetime best shown only as `· best X` suffix on pause rows; written on improvement (`:1354`); no dates, completions per-run only | Out of scope here (bestsplit Risk 6) — noted so Records doesn't promise challenge history it doesn't have |
| Storage keys (grep `rsw.*` in `game.js`) | `rsw.best :123,132`; `rsw.challenges :1274,1279`; `rsw.photo.v1 :1290,1304`; `rsw.rider :937,942`. No history/era key | New key is downgrade-safe by construction: old builds ignore unknown keys entirely |

Free skate has no results screen at all (`finishRun` reachable only via
timer `:6178` / survival death) — free entries close silently via
Restart/Quit today and would surface only on the next title visit.
That is acceptable for S and stated in copy (§UI); fixing it is
results-M, not this slice.

## History schema spec (bounded, migration-safe, NOT applied)

### Reconciliation with the lanes

Archive M8 proposed `rsw.best.v2 = {current, history}` as the *replacement*
shape; bestsplit explicitly rejected it ("incompatible shape — the per-era
keys here *are* the history, cheaper", bestsplit `:304-307`). This spec
adopts bestsplit's verdict: **buckets stay plain ints; history is a
separate additive key that never feeds best computation.** Archive's
requirements (dated, era-labelled, capped, heritage shown) are met
without touching the bucket shape.

### Key and shape

```
rsw.besthist.e3  =  {"v":1,"timed":[[ts,score,era,flags],…],"free":[…]}
```

- Arrays, newest first — array order is authoritative (clock skew must
  never reorder history; `ts` is display-only).
- `ts` — epoch ms at close (not run start: a free session's date is when
  it was banked). `0` iff seed entry.
- `score` — `Math.round(state.score)` at close, sanitized `0…99,999,999`.
- `era` — `'e3'` for real entries written by this build; `'e2'` only on
  the seed. Whitelist `/^[a-z0-9]{1,8}$/`, else coerced to `'e3'`.
- `flags` — bit0 record, bit1 tie, bit2 seed. E.g. `1`=record, `2`=tie,
  `4`=seed, `0`=plain close.
- **Caps:** `HIST_MAX = 10` per bucket (drop oldest on append), plus a
  hard serialized guard — while `JSON.stringify(hist).length > 4096`,
  pop oldest from the longer bucket. Expected size at cap ≈ 20 entries ×
  ~35 B + overhead ≈ **<1.5 KB** (proof bar asserts it).

### Append / dedupe / snapshot (the load-bearing algorithm)

1. `startRun`: after outgoing banking (`:5802`) and mode assignment
   (`:5808`), capture `runStartBest = state.best[bucket]`,
   `runSeq++`, `histAppendedForRun = false`.
2. Append is called **only** at the three closes, always with the
   *outgoing* run's bucket/score/snapshot (read before `:5808` reassigns
   — same trap as bestsplit Risk 3): `finishRun` timed branch
   (`:6041-6046`, replacing the inline duplicate), and the banking
   moments in `startRun :5802` / `quitToTitle :6010`. `pauseGame :5979`
   banks the bucket as today but **never appends**.
3. Guard: if `histAppendedForRun === runSeq`, return (kills the
   finish→Quit and finish→Skate-again double-banks). Survival: return
   before anything (guard `:139` semantics).
4. Flags: `record = score > runStartBest`; `tie = score ===
   runStartBest && score > 0`. Append even for plain closes (history =
   last N runs, not only records) — including `score === 0` timed
   expiries (an honest recent-form list), but a free close with score 0
   from an accidental tap is still one entry; cap absorbs it.
5. Persist read-modify-write in one synchronous block (minimizes the
   multi-tab window; residual last-writer-wins is accepted — §Risks 5).

Why the snapshot matters: today `pauseGame :5979` banks a live 1,500
over best 1,200; resume, finish at 1,400 → `finishRun`'s live test says
"not a record" and the delta is lost forever. Against the snapshot
(1,200) the run correctly records `+200`. Pause banking itself is
pre-existing behaviour and stays (bestsplit scope).

### Migration (runs inside bestsplit's `migrateBestStores()` boot, after buckets)

Order at init (after `state.best` buckets load, `:6991`): bestsplit
migration first, then history init. Never throws (init sits in the
town.json `.then` whose catch misreports as map-load failure, `:7010`).

1. `raw = getItem('rsw.besthist.e3')`. Absent → start
   `{v:1,timed:[],free:[]}`, then seed (step 3), then write.
2. Present but unparseable/wrong-`v` → quarantine verbatim to
   `rsw.besthist.e3.bad` (write-if-absent, once), start empty, then seed
   step still applies only if no valid history existed (step 3's
   presence test is "a valid hist object was loaded").
3. **Seed-once:** iff no valid history existed *and* sanitized legacy
   `rsw.best > 0` (same sanitiser as bestsplit `:119-120`): prepend
   `[0, legacy, 'e2', 4]` to **both** buckets (mirrors bestsplit seeding
   both buckets from legacy — bestsplit `:24-28`). Garbage legacy
   (`"abc"`, `"0"`) → no seed row, identical display to today.
4. Existing valid history is **never reseeded** (prevents resurrection
   after a player… there is no delete UI, but a downgrade-era legacy
   bump must not rewrite history either — §Risks 7).
5. Loader sanitizes defensively like `loadPhotoTour :1288-1301`:
   non-array buckets → `[]`; entries failing type/finite checks dropped;
   scores clamped; lists truncated to 10 newest. Unknown top-level
   fields are dropped on rewrite (accepted: downgrade→save round-trip
   loses *future* hist fields — same known tradeoff as photo `:1295-1299`,
   archive `:55`; the `v` field gates future shapes instead).
6. Private mode/quota: any get/set failure flips the shared
   `bestPersist` flag (bestsplit `:171-180`); history degrades to
   in-memory only and the title line gains `(not saved this session)`.
   A failed history write must **never** block or roll back the bucket
   bank in the same close.

Worked cases: fresh `{}` → empty lists, no seed, title shows
`No runs yet` per bucket. Legacy `18400` (bestsplit Fixture B) → both
buckets `18400`, both lists `[[0,18400,'e2',4]]`, title timed line
byte-identical to pre-split display plus one explained seed row.
Corrupt hist + legacy `18400` → `.bad` quarantine + seed row (the number
survives; the corrupt list doesn't).

## UI placement spec (390×844 phone)

Viewport budget: overlay padding 16 px/side + safe areas
(`index.html:73-77`), panel content ≈326 px wide, panel scrolls as one
surface (`:80-85`). At 844 px tall the results panel already overflows
(stats + trick log + 3 buttons) — history must add **zero height** there
in S and no nested scroll anywhere.

### Results (`#over`, timed path only in S)

- `#over-line` (`game.js:6049`) gains the delta, reusing existing copy
  slot (height unchanged):
  - record, prev > 0: `` `New best (2:00)! +${delta} — was ${prev}` ``
    (bestsplit `:166-168` wording + was-clause; numbers `toLocaleString`)
  - record, prev = 0 (first ever in bucket): `'First best (2:00): 1,500'`
    — no `+N`, no "was 0"
  - tie, score > 0: `'Tied your best (2:00): 1,500.'`
  - otherwise: existing coaching lines unchanged. **No negative delta**
    on results (no "−820" shame line); recent form is visible neutrally
    in Records.
- Best row label/value comes from bestsplit (`Best (2:00)`, `:6145` →
  bucket label); survival relabels (`:6141-6153`) untouched — history
  never renders in survival (trick-log guard `:65` precedent).
- M (later): a 3-row "Recent (2:00)" mini-list as `.stat`-style rows
  *above* the trick log, only when the free-session summary screen
  also lands so free closes have a moment too (results M `:117-120`).

### Title (`#title`, `index.html:149-164`) — the browsable list

- Existing best line becomes bestsplit's two-bucket line
  (`Best (2:00): X · Free best: Y`, `:156-161` of bestsplit) — history
  does not duplicate those numbers as separate controls.
- New full-width `<button id="records-btn">Records</button>` (46 px,
  `.panel button` default `:91-92`) placed after the Photo spots/Credits
  row (`index.html:158-161`), `aria-expanded` toggling
  `<div id="records-panel" hidden>` — never a new overlay (one scroll
  surface, back-button-free, close = tap again).
- Panel content, rebuilt on each open from the in-memory hist object
  (no fetch): per bucket an `<h2>` (`2:00 runs` / `Free skate`) + best
  line, then `<ul>` rows newest-first, **5 shown per bucket in S**
  (M raises to all 10), row height ~28 px, font ≥13 px (do not repeat
  the trick log's 12.5 px floor, `:58`):
  - record: `★ 1,500 · +300 · 14 Dec` (+N vs that run's snapshot;
    ★ + text, never colour-only)
  - tie: `1,500 · tied best · 14 Dec`
  - plain: `820 · 14 Dec`
  - seed: `18,400 · old scoring (carried over)` — no date, italic/
    subdued, with divider above the first `e3` entry:
    `— '26 scoring begins —` (derived from adjacent era change; no
    stored marker entry)
  - empty bucket: `No runs yet`
- Dates: `toLocaleDateString` short (day + month; year only if not the
  current year). Seed (`ts:0`) never renders a date.
- Era-transition notice (clean future break, current bucket 0 while a
  heritage seed/entry exists): one `.small` line above the lists —
  `Scoring changed. Your 18,400 from before is kept below; your first
  run sets the new best.` Self-clearing when the first current-era
  entry lands; no dismiss flag stored. Under bestsplit's seeded e3
  migration this notice does **not** fire (bucket > 0) — the seed row
  carries the explanation instead.
- Pause: **no history list.** Optional S nicety only if free:
  `paintBest()` already owns the title line; a pause one-liner
  (`Best (2:00): X`) is bestsplit/paintBest territory, not this slice.

Accessibility: real `<ul>/<li>`, `aria-expanded`/`aria-controls`,
tabular numerals (`.stat strong` precedent `index.html:100`), touch
targets ≥44 px, no hover-only affordances, works with the existing
global `R`/`Enter` handlers untouched.

## Top risks

1. **Sequencing with bestsplit/downhill S1 — HIGH.** History written
   before the split mixes modes into entries whose bucket can never be
   relabelled; written before S1 lands, `era:'e3'` entries may actually
   be pre-S1 physics (bestsplit Risk 2). Ship in the same build, intra-
   build order: buckets → migration → history init → append hooks →
   delta copy → title panel. If S1 slips, delay history with it.
2. **Double-append on close paths — HIGH.** finish→Quit/again
   double-banks today (`rememberBest` at `:6010`/`:5802` after
   `finishRun`); without the `histAppendedForRun` guard the same run
   appears twice (and `hist` length burns 2 of 10 slots). Proof P2
   below exists for this.
3. **Bucket/snapshot capture ordering — HIGH.** Reading bucket after
   `startRun :5808` banks a free close into timed; reading prev-best
   live loses deltas after pause banking (`:5979`). Both are one-line
   mistakes that pass casual testing (bestsplit Risks 3–4 apply
   verbatim to the history hooks).
4. **Grandfathered seed honesty — MEDIUM.** The `[0,18400,'e2',seed]`
   row may be a free-farmed or pre-batch1 number (bestsplit Risk 1).
   Copy must say "carried over", never "you scored this". If the boss
   later declares a clean E4 break, seed rows become the heritage
   display and this risk inverts into the feature.
5. **Multi-tab lost appends — MEDIUM (accepted).** Two tabs share one
   `localStorage`; concurrent closes can lose one entry (whole-object
   read-modify-write). History is non-authoritative by design, so this
   degrades evidence, never a best — provided no future code derives
   best from history. State that invariant in a code comment at the key.
6. **Private-mode split-brain — MEDIUM.** Buckets may persist while
   hist doesn't (or vice versa) under quota pressure. Loader must
   tolerate bucket > max(hist scores) (downgrade gap, Risk 7) without
   "correcting" either side; disclosure reuses `(not saved this
   session)` (bestsplit `:171-180`).
7. **Downgrade gap — LOW.** An old build ignores `rsw.besthist.e3`,
   banks only `rsw.best`; on re-upgrade bestsplit max-merges legacy
   into buckets (Fixture F) while history shows nothing for those runs.
   Display stays truthful (buckets lead), history silently has a hole —
   document, don't backfill fabricated rows.
8. **Panel crowding/scroll traps — LOW.** Title panel gains a toggle +
   up to ~340 px of list (scrolls, fine); results gains zero height in
   S by design. Any M mini-list must ride the panel's single scroll —
   a nested `overflow-y:auto` list would repeat the trick-log bug
   (`game.js:58`).

## Slices

### S — append + delta + title Records (one build with bestsplit e3)

1. `rsw.besthist.e3` key, loader/sanitizer/quarantine, seed-once
   migration inside bestsplit's boot sequence (§Schema).
2. Append-on-close at the 3 closes with dedupe + run-start snapshot;
   `pauseGame` explicitly excluded. `HIST_MAX=10`, 4096-char guard.
3. Results `#over-line` delta/first/tie copy (bestsplit `:166-168` +
   was-clause); title two-bucket line via `paintBest()` (bestsplit).
4. Title `Records` toggle panel: 5 rows/bucket, ★/+N/tie/plain/seed/
   empty states, era divider, `'26 scoring` labelling.
   *Estimate: small — one key, ~3 hook sites, ~80 lines of panel DOM.*

### M — results recent strip + free-session moment

1. Results-M free summary screen (results `:117-120`) reusing `#over`:
   `Free session` title, `Free best` label (already wired by
   bestsplit's `setOverLabels`), delta line for the free bucket — free
   closes finally announce themselves.
2. "Recent" 3-row strip on results (both modes), single-scroll,
   above the trick log; title panel raises to all 10 rows/bucket.
3. Challenge-session recap line? **No** — challenges mode-split is its
   own product call (bestsplit Risk 6); Records stays score-only.

### L — heritage browser + export

1. Era archive view: archived hist keys (`rsw.besthist.e2` doesn't exist
   pre-e3; future `e4` freezes `e3` read-only) grouped under
   `old scoring` / `'26 scoring` headings on title — the archive-lane
   heritage line (archive `:181-185`) rendered from real entries.
2. Export envelope (with archive S1) carries `rsw.besthist.e3`
   verbatim; import merge = union-by-`ts`+score, cap 10, never shrink
   buckets (archive `:186-190` rules).
3. Optional shareable records card (archive L11 seed: `:5332` PNG) —
   only if the album card programme exists.

## Proof bar

Fixtures via preset-localStorage → reload → dump (no JS harness exists;
reuse bestsplit's probe-page approach, `window.__rsw.state :5353` for
score injection), then live phone repro. Extend bestsplit F1/P1–P6;
none of this ships on code inspection alone.

| # | Case | Assert |
|---|---|---|
| H1 | Fresh / legacy `18400` / garbage `"abc"` / corrupt hist JSON / private-mode stub | Store dumps per §Schema worked cases; `.bad` quarantine write-if-absent; boot 2 byte-identical (idempotent); private boot reaches title, shows `(not saved…)`, buckets still bank |
| H2 | Double-close: timed finish → Quit to title; finish → Skate again | Exactly **one** entry appended per run (dedupe guard); bucket banked once |
| H3 | Pause-bank poison: best 1,200 → pause at 1,500 → resume → finish 1,400 | Entry `record`, delta `+200 — was 1,200` (snapshot, not live best); pause itself appended nothing |
| H4 | Tie & first: score == run-start best (>0); then wipe buckets (fresh profile) first run | `Tied your best…` / `First best…` copy; flags `2` / `1`; no `+0` |
| H5 | Free close ordering: free 900 → pause → Restart (bestsplit P3 analogue) | Entry lands in `free` only, timed untouched; fails iff bucket read after `:5808` |
| H6 | Cap & bound: script 12 closes per bucket | Lists length 10, oldest dropped, serialized hist < 4096 chars (≈<1.5 KB expected), seed row evicted only by real closes |
| H7 | Survival quit/death with score > 0 | No entry in either bucket (guard) |
| H8 | Downgrade round-trip: e3 build → bank via old build (`rsw.best` bump) → e3 boot | Buckets max-merged (bestsplit F); hist unchanged, no fabricated rows, no throw, title renders bucket > hist max gracefully |
| H9 | Phone 390×844 Safari: timed record → delta line legible, buttons ≥44 px; title → Records toggle by thumb, seed row + divider correct, empty-bucket copy on fresh profile; zero console errors (HUD surface `index.html:232-247`) | Screenshots/recorded taps; desktop evidence does not substitute (repo AGENTS phone rule) |

Skipped by construction (cloud/light): no browser/phone run this pass;
multi-tab race asserted by the read-modify-write reasoning (Risk 5),
not exercised; vehicle dimension (archive `:53` notes best has no
vehicle either) deliberately excluded — vehicle is not part of a
record's identity today and adding it would fragment buckets.
