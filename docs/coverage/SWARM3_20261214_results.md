# SWARM3 20261214 — Results / trick log / best-score UX

Sources read 2026-12-14 via junction (game HEAD `85415a4` per brief):
`web/game.js` (trick log `:51-87`, best store `:120-144`, photo tour
`:1281-1335`, challenges `:1252-1279,1347-1366`, scoring `:5375-5403,5429-5482`,
run lifecycle `:5795-5861,5998-6050`, timer `:6156-6171`, buttons/keys
`:3976-4015,4059-4080`), `index.html` (title `:149-164`, pause `:166-204`,
results `:206-218`, panel/button CSS `:80-100`),
`docs/coverage/SWARM3_20261214_vehicles.md` (best-store flag, §Map),
`docs/coverage/SWARM_20261214_qa.md` §B (probe-assisted timed path).
Cloud/light only; no code changed, no browser run this pass — phone steps
below are the proof plan, not executed evidence.

## Verdict

**PASS for the timed 2:00 happy path; FAIL for free-skate results and for
best-score integrity.** A timed run ends on a legible panel (score / best /
spots / 2,500 target, `index.html:210-213`) with the trick log above the
buttons (`game.js:6045-6046`), and `Skate again` / `Free skate` /
`Quit to title` all work (`:4069-4072`). But the one prestige number,
`rsw.best`, is shared untimed (vehicles lane, §Map), free skate — the mode
with unbounded score — never gets a results screen at all, and the trick
log's numbers do not reconcile with the Score row (bails are invisible).
Fix order: split the best stores (S), then log readability + a free-session
summary (M).

## Glossary (6)

- **Timed run:** 120 s clock (`RUN_SECONDS`, `game.js:92`); expiry is the only non-survival entry to results (`:6156-6168`).
- **Free skate:** `startRun(false,false)` (`:4066,4070`); no clock, no results entry.
- **Session score:** run-local points; discrete awards via `award` (`:5388`), continuous via `scoreTick` (`:5379`), resets in `startRun` (`:5806`).
- **Best (`rsw.best`):** one persisted max for both modes (`:122,131`); survival excluded (`:138`).
- **Trick log:** per-run JS-built block in the results panel (`:54-63`); aggregates `award` entries + manual/grind buckets (`:64-87`).
- **Photo Tour line:** per-run `n/10` suffix in the log when the 500-pt completion row wasn't earned (`:76-86`); lifetime stamps live in `rsw.photo.v1` (`:1285`).

## Results flow, screen by screen

| Screen | What the player sees / can do | Audit |
|---|---|---|
| **Title** (`index.html:149-164`) | "Best score: N" (`#title-best`, `:153`, updated `game.js:5848,6015,6048`); Survival (big) / 2:00 / Free buttons | Label is unqualified — after any free-skate banking it silently presents an untimed number as the record. Keyboard: `Enter` on title starts **Survival**, not the 2:00 run (`:4008-4011`) — the visible primary action, but a trap for anyone expecting the timed default. |
| **Play HUD** (`index.html:129-143`) | Score + `2:00`/`free` (`game.js:5488-5490`); pause button | No live "best" or target marker in-run; the 2,500 session target only exists in title copy (`index.html:152`) and on the results panel. |
| **Pause** (`index.html:166-204`) | Resume / Restart / Quit to title (`game.js:4067-4072`); vehicle/rider/emote/photo-spots rows | Restart and Quit both **bank the current score silently** before leaving (`startRun :5798` via `rememberBest`; `quitToTitle :6000`) — no summary, no "new best" notice; the log is discarded with the run (`:5811`). |
| **Timer expiry → Results** (`index.html:206-218`; `finishRun game.js:6018-6050`) | Title flips to "Session made!" at ≥2,500 (`:6038`); line = `New best score.` / session / coaching (`:6039-6041`); rows Score / Best / Skate spots hit / Session target 2,500 (static, `:213`) | Record is computed only here (`score > state.best`, `:6032`) — strict `>`, so tying your best shows no acknowledgement. On a record, Score and Best rows show the identical number; the old best and the margin are never shown. Spots row has no denominator (`state.spots.size`, `:6044`; unique grind indices added `:6378`; total `grindSpots` never displayed). |
| **Trick log block** (inserted before Skate again, `game.js:59-63`) | "Tricks" header; rows `label ×count … pts`, sorted by points desc (`:73,81-86`); aggregates discrete awards by exact label (`:71`) + buckets (`:72`) | See Gap 3 — readability and reconciliation. Hidden entirely when empty (`:79`) and in survival (`:65`). |
| **Photo Tour line** (in log) | Completion: `Challenge ✓ Photo Tour — all 10 spots` row via `award` 500×combo (`:1356,1265`). Unfinished: `Photo Tour n/10` with an **empty points cell** (`:77-86`) | `n` is per-run (`photoRunVisited`, `:1371` reset). Lifetime progress (`photoLife.visited`, `rsw.photo.v1`) is never shown on results; `tourRuns` is write-only (`:1285,1325`, never read for display). The ★ (`cosmeticUnlocked`, `:1316`) appears only as a pause challenge-row prefix (`:1342`), not on results. In-run stamp toast says "press C to compare" (`:1332`) — a keyboard instruction on the touch-primary surface. |
| **Results buttons** (`index.html:214-216`, 46 px / 54 px big, `:91-94`) | Skate again (same mode) / Free skate / Quit to title (`game.js:4069-4072`); keys: `R` restart, `Enter` same-mode (`:4003-4011`) | Touch targets pass ≥44 px. No key hints on the panel; focus is never moved into the overlay on open (`:6046`), so keyboard users rely on the global `R`/`Enter` handlers finding them. `Free skate` from a **survival** results panel (same `#over`, relabelled `:6131-6143`) still reads "Free skate" and exits survival silently — labelling only covers `again-btn`. |
| **Quit → Title** (`quitToTitle :5998-6016`) | Score banked (`:6000`), overlays swapped, title best refreshed (`:6015`); trick log/challenges not reset until next `startRun` (`:5811,5821`) | From free skate this is the *only* exit besides pause-Restart, and it produces no results summary — the log the player just generated is never rendered anywhere. |
| **Survival reuse** (context) | Same panel relabelled Haul / Days survived / Stops, target row hidden (`:6076-6084,6131-6142`) | Trick log suppressed (`:65`). In-scope only as a caution: any results redesign must keep the relabel contract or split panels. |

Scoring completeness (checked): every `state.score` source is logged —
`award` (`:5390-5392`), `scoreTick` buckets (`:5382-5385`), grind exit lump
(`:6390-6394`) — **except** bail's −25 (`:5409`), which is never logged.
Bucket counts increment at engagement (`trickBucketStart`, `:5399-5403`;
manual `:6260`, grind `:6376`), not at clean completion.

## Top 5 gaps

1. **One best for two clocks (vehicles-lane flag, confirmed).**
   `rememberBest` (`game.js:137-144`) guards only `state.survival` — no
   `state.timed` check — and it is reached from free skate via pause-Restart
   (`:4068` → `:5798`) and Quit (`:6000`). `loadBest`/`saveBest` use the
   single `rsw.best` key (`:122,131`). An untimed free session therefore
   inflates the number shown as "Best score" on title (`index.html:153`)
   and — if a later timed run beats the *timed* record but not the inflated
   store — suppresses the "New best score." line (`:6032-6039`). The timed
   record is farmable forever, and can also be *blocked* forever.
2. **Free skate has no results screen.** `finishRun` is reachable only via
   timer expiry (`state.timed`, `:6156-6168`) or survival death
   (`:6177`). Free players exit via pause Restart/Quit, which bank silently
   and discard the log (Gap 1). The mode most played casually never shows
   its trick log, spots, or photo progress — `renderTrickLog` (`:6045`)
   effectively only runs for timed (and survival-guarded-off) panels.
3. **Trick log readability + reconciliation.** Inline style caps the log at
   `max-height:150px; overflow-y:auto; font-size:12.5px`
   (`game.js:56-58`) *inside* a panel that itself scrolls
   (`index.html:80-85`) — nested scroll on a phone, no scroll affordance,
   ~6 rows visible, text below the comfortable phone floor. Rows sort by
   points, losing chronology (`:73`); exact-label aggregation fragments
   families (`Kickflip! 360 ollie`, `Manual pop! …`, `:5463-5477` each get
   their own `×1` row). Combo multipliers shown in toasts (`:5395`) are
   dropped. Bail −25 (`:5409`) is unlogged, and bucket points accumulate
   unrounded (`:5384`) but display rounded (`:83`), so rows need not sum to
   the Score row — with no footnote. Empty log hides with no coaching
   (`:79`). No list semantics/`aria` on the block.
4. **Record feedback is thin and path-dependent.** Only the timer path can
   announce a record (`:6032-6039`); records banked via Quit/Restart are
   silent. No delta vs previous best, no tie acknowledgement, identical
   Score/Best numbers on a record. Private-mode storage failure resets the
   displayed best to 0 every load with no disclosure (`:124-135` catch,
   comment-only). Title label never qualifies mode or clock.
5. **Photo Tour results line conflates run vs lifetime.** Unfinished line
   shows per-run `n/10` (`:77-78`) where players will read lifetime
   progress; lifetime stamps bank immediately per stamp (`:1308-1320`) and
   survive quit/restart, but results never reports `photoLife.visited`
   count, `tourRuns`, or the ★. The empty `<strong>` cell (`:85-86`) reads
   as a rendering bug. Completion across runs (lifetime ★ toast `:1330`)
   earns no log row, unlike the single-run 500-pt row (`:1356`).

## Recommended slices (owner picks; S first)

- **S — split best stores + honest labels (small).** Keys
  `rsw.best.timed` / `rsw.best.free`; migrate by seeding both from legacy
  `rsw.best` (grandfathered, declared). Gate `rememberBest`/`finishRun`
  on `state.timed` (`:137-144,6032`); title/over rows become
  "Best (2:00)" / "Free best" per active mode (`index.html:153,211`).
  Record line shows delta: `New timed best! +820`. Photo line becomes
  `Photo Tour this run 3/10 · lifetime 6/10`, empty cell removed (`:85-86`).
  No log redesign, no new screens.
- **M — log readability + free-session summary (medium; the real UX fix).**
  (a) One scroll surface: drop the log's inner 150 px scroll (`:58`), let
  the panel scroll; rows ≥14 px. (b) Aggregate by trick *family* (strip
  `Kickflip!`/pop prefixes from `:5463-5477` names for grouping, keep full
  name on the top row), keep points-desc sort but add a `Bail −75 (×3)` row
  so rows reconcile to Score (log the aggregate at `:5409` site). Bucket
  counts increment on clean exit (manual release / grind lump, `:6389`),
  not engagement. (c) Zero-state coaching line instead of hiding (`:79`).
  (d) Pause gains "End session" → shared results panel in free mode
  ("Free session" title, target row hidden, `best.free` recorded there);
  Quit-to-title from free asks nothing new but no longer banks silently —
  owner decision: bank-on-quit stays (documented) or quit = abandon.
  (e) Move focus to Skate again on open (`:6046`) + `role`/label on the log.
- **L — profile + history (large).** `rsw.profile.v1` migrating
  best.timed/best.free/`rsw.challenges`/`rsw.photo.v1` (aligns with the
  vehicles lane's L slice); results shows last-session delta, per-challenge
  bests hit this run, lifetime `tourRuns` + ★ state, and spots as `n/total`.
  Only if a history surface is wanted — S+M close the integrity and
  readability gaps without it.

## Phone proof steps (390×844 Safari, real touches; not yet executed)

1. **Timed golden path.** Title: screenshot "Best score" value. Skate 2:00
   (full real clock; no probe shortcut on phone) landing ≥1 ollie trick, 1
   manual, 1 grind. At expiry: results shows Score/Best/Spots/2,500, trick
   log rows, all three buttons thumb-tappable (≥44 px). Tap inside the log
   and drag — record whether the log scrolls, the panel scrolls, or both
   fight (Gap 3 repro). Tap Skate again → clock back at 2:00.
2. **Best inflation repro (Gap 1).** Free skate; score visibly above the
   title best; pause → Quit to title. Title best now equals the free score.
   Reload page: best persists (or, in private mode, resets to 0 — note which).
3. **Silent banking.** Timed run, score some points, pause → Restart.
   Confirm no summary shown and title best (after a later Quit) includes
   the abandoned attempt.
4. **Photo line (partial).** Free or timed: ride into one PHOTO_SPOTS radius
   under own motion → stamp toast; expire/quit. Timed expiry shows
   `Photo Tour 1/10` with empty right cell; check whether lifetime count is
   shown anywhere (expected: no). Full 10/10 single-run completion is a
   long-haul desktop-probe supplement, not a phone step.
5. **Quit/restart paths.** From results: each of Skate again / Free skate /
   Quit to title lands in the expected mode; from pause: Resume returns to
   the same run/clock. Note `Free skate` button behaviour if reached via a
   survival results panel.
6. **Zero-state.** Timed run with no tricks (ride only) → expiry: log block
   absent, coaching line only. Record exact copy.
7. Zero console errors throughout (HUD error surface, `index.html:232-247`);
   keyboard checks (`R`, `Enter`) are desktop-only supplements — `Enter` on
   title starting Survival should be re-confirmed or fixed under S/M.
