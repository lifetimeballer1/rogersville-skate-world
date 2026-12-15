# SWARM3 2026-12-14 — `chalSyncScore` no-op decision audit (resetrun lane D2)

HEAD verified `33ca7a0` (`git rev-parse --short=7 HEAD`). Game code:
`web/game.js` only. Prior lanes cite `:5820/:5970/:6024` — line drift;
HEAD anchors are given here. Read-only audit, no code changed.

## Verdict

**`chalSyncScore` is not a no-op function — it is a no-op call site.**
The definition (`web/game.js:1393`) is live and does real banking at
`pauseGame`/`finishRun`. Only the `startRun` call (`:5895`) is dead,
because `state.score = 0` (`:5881`) runs 14 lines before it. The
comment at `:5895` ("bank this score … before resetting") is false for
the score (already zeroed) and true only for `resetChallenges()`
(`:5896`, wipes per-run progress).

Recommendation: **revive by moving the one line** (slice R1 below),
decided explicitly before the resetrun S3 helper extraction lands —
not bundled silently into it (resetrun doc's own D2 warning).
Deleting the function is rejected: it would regress banking that
pause/finish currently deliver (sub-500 bests, post-completion peaks,
timer-frame completion). Keeping the pinned no-op is tolerable only
if the boss accepts the narrow record loss in §3 path 3.

## Glossary (6)

| Term | Meaning |
|---|---|
| `chalBest` / `rsw.challenges` | Lifetime best per challenge id, persisted JSON (`:1286-1296`); the store `chalSyncScore` feeds for `firstBlood` |
| `chalRun` / `chalDone` | Per-run progress / completed-this-run set (`:1284-1285`), wiped by `resetChallenges()` (`:1384-1390`) at `startRun` |
| `chalSet(id,v)` | Max-only writer (`:1363-1382`): raises `chalRun`, writes+`saveChalBest()` only if `v` beats best, pays bonus once per run at target |
| `rememberBest()` | Headline best store, **different key**: `rsw.best.{timed,free}` via `bestKey`/`bestBucket` (`:122-160`); survival-guarded (`:154`) |
| Live sample | Per-frame `update` call `chalSet('firstBlood', score)` only when `score >= 500 && !chalDone` (`:6592`) |
| Direct restart | `R` key from `play` mode (`:4060-4063`) → `startRun` with no pause/finish/quit in between |

## 1. Function body today

```js
// :1391-1393
// Best-score snapshot for First Blood: its live value is only sampled on
// completion (per frame in update), so refresh it at pause/finish/start.
function chalSyncScore() { chalSet('firstBlood', state.score); }
```

`CHALLENGES[0]` is `firstBlood` — score 500, bonus 300 (`:1273`).
`chalSet` semantics that make every call site safe/idempotent:
`nv = max(chalRun[id], max(0,v))` (`:1366-1368`); best+save only when
`nv > chalBest[id]` (`:1369`); bonus `award(300,…)` + Victory emote
only on first crossing of 500 per run (`:1370-1379`). `award()` adds
to `state.score` unconditionally (`:5460-5469`; only the trick log is
survival-gated) — so a sync that completes First Blood pays up
wherever it runs and toasts.

Why the live sample alone is insufficient (the comment's point):
`:6592` fires only at `score >= 500` and stops once `chalDone`.
Sub-500 runs are never sampled; post-completion score growth is never
re-sampled; and the timer-end frame returns from `update` at `:6252`
(`finishRun('timer')` `:6251`) *before* reaching `:6592` — on that
frame the `finishRun` sync is the only possible completer/banker.

## 2. Call-site audit (all callers, HEAD grep: exactly 3)

| Site | Line | Score live? | Effect |
|---|---|---|---|
| `startRun(timed, survivalMode)` def `:5869` | call `:5895` | **No** — `state.score = 0` at `:5881`; `rememberBest()` at `:5872` already ran on the live score | Dead: `chalSet('firstBlood', 0)` ⇒ `nv = old chalRun`, no best write, no award. Runs before `resetChallenges()` `:5896`, so it preserves nothing the reset would lose — `chalRun` is re-zeroed regardless |
| `pauseGame()` def `:6048` | call `:6052` | Yes | Live: `rememberBest()` (`:6051`, survival-guarded) then `chalSyncScore()` banks any score (incl. sub-500, post-done peaks). Entry gates: `mode === 'play'` `:6050`; reached via P/Esc `:4057`, pause button `:4131`, `visibilitychange` `:4136` |
| `finishRun(reason)` def `:6100` | call `:6106` | Yes | Live: syncs **before** the survival branch (`:6109-6112`) and before the inline best-bucket write (`:6113-6119`). A completion bonus paid here lands in `state.score` before `const score = Math.round(state.score)` (`:6113`), so it counts toward the over-screen score/best. Reached from timer `:6251`, survival-health death `:6260`, swarm death `:6946` |

Non-callers that matter: `quitToTitle()` (`:6080-6098`) calls
`rememberBest()` (`:6082`) but **not** `chalSyncScore`; `resetChallenges()`
(`:1384`) never banks. `rememberBest` at `startRun:5872` does **not**
cover `chalSyncScore` — separate stores (§Glossary). It also runs
under the *previous* run's `state.survival` (reassigned `:5874`),
whereas `chalSyncScore` has no survival guard at any site — survival
score banks into `firstBlood` at pause/finish (and live, `:6592`)
today. Consistency argument: a revived startRun sync matches existing
survival behaviour; excluding survival would be a stance change
touching all three sites + `:6592`, out of scope here.

## 3. Record-loss analysis per path

What can be lost is only the `rsw.challenges.firstBlood` lifetime
"best" sublabel shown in the pause challenge row (`:1360`). The
300-pt completion bonus is never lost on these paths (paid live at
the crossing frame via `:6592`→`chalSet`), and the headline best
(`rsw.best.*`) is preserved by `rememberBest` on every path below
except survival (by design, `:154`).

| # | Path (HEAD-reachable) | firstBlood best |
|---|---|---|
| 1 | play → pause (P/Esc/button/tab-hide) → any exit | **Safe** — banked at `pauseGame:6052` on live score; frozen while paused |
| 2 | play → timer/death → `finishRun` → again/quit | **Safe** — banked at `:6106`; sole completer on the timer frame (`update` returns `:6252` pre-sample) |
| 3 | **play → `R` direct restart** (`:4060-4063`) → `startRun` | **LOST in two cases**: (a) final score < 500 — never live-sampled, sync dead, `resetChallenges` wipes `chalRun`; (b) score ≥ 500 already completed but grew past the crossing score — `:6592` stops sampling once `chalDone`, sync dead freezes best at crossing score. (`rememberBest:5872` still saves the headline best.) Pre-completion score ≥ 500 is safe (live-banked `:6592`) |
| 4 | paused/over → `R`/`Enter`/restart/again buttons (`:4065-4068`, `:4125-4127`) → `startRun` | Safe — already banked at pause/finish entry (paths 1–2); dead sync harmless |
| 5 | title → Play/Free/Survive/Enter (`:4121-4123`, `:4065`) → `startRun` | Safe — fresh load score is 0; post-quit stale score was banked at the preceding pause/finish (path 6) |
| 6 | paused → quit button `:4128`, over → over-quit `:4129` → `quitToTitle` | Safe **today, by reachability only**: no direct play→quit caller exists at HEAD (grep: only those two buttons + def). `quitToTitle` lacks the sync (`:6082` has only `rememberBest`), so any future play→quit path (e.g. resetrun's quit funnel) silently becomes path 3 |

## 4. Top risks

1. **Two-store divergence mistaken for coverage.** `rememberBest`
   (`rsw.best.timed/free`, `:122-160`) and `chalBest`
   (`rsw.challenges`, `:1289-1294`) are independent. "Score banked
   before `chalSyncScore` in `startRun`" is true only for the
   headline store — that ordering does not save the challenge best.
2. **Silent, invisible loss.** Lost firstBlood bests surface nowhere
   except the pause-row `best` text (`:1360`); no toast/HUD. No test
   coverage exists (grep of `tests/` for `chalSync|firstBlood|
   rsw.challenges`: zero hits), so a "fix" or regression here ships
   unobserved unless probed (§6).
3. **Award side-effect on revive.** A revived sync that completes
   First Blood inside `startRun` pays `award(300)` into the *dying*
   run's score after `rememberBest` already captured it, toasts, and
   attempts the Victory emote (`:1376-1379`) just before respawn;
   `rig.pendingVictory` is then cleared at `:5894`. Rare (needs
   ≥500-but-unsampled, essentially the same-frame window) and
   cosmetic, but the proof bar must look at it. Note pause/finish
   sites already accept this semantics today.
4. **Bundle collision with resetrun S3.** Extracting
   `resetRunFields()` moves the `:5872-5896` block; wherever
   `chalSyncScore()` lands relative to the helper decides revive vs
   pinned no-op. D2 must be decided in this lane, not inherited from
   call placement.
5. **Line drift.** resetrun/modes/archive docs cite `:5820/:5806`
   and `:1377` for this call; HEAD is `:5895/:5881/:6052/:6106`.
   Re-grep at apply time.

## 5. Slices (pick one; none applied)

### R1 — Revive (recommended, ~1–2 lines, `game.js` only)

Move the startRun call above the zeroing, next to its sibling bank:

```js
  if (state.mode === 'play' || state.mode === 'paused' || state.mode === 'over') rememberBest();
+ chalSyncScore(); // bank First Blood best while score is still live (D2 revived)
  const isSurvival = survivalMode === true && !!survival;
…
  state.score = 0;
…
- chalSyncScore(); // bank this score as the First Blood best before resetting
  resetChallenges();
```

Unguarded-by-mode is safe: fresh-title score is 0 (no-op), post-quit
stale score was already banked (max-only, idempotent), and
title→start excludes nothing that paths 1–2 missed. Optional
same-slice hardening, recommended only if resetrun's quit funnel
lands: add `chalSyncScore();` beside `rememberBest()` in
`quitToTitle` (`:6082`) to close path 6 structurally. Do not touch
the definition, `:6592` live sample, or pause/finish sites.

### D1 — Delete (only if boss retires sub-500/post-done bests)

Remove def `:1393` (+ comment `:1391-1392`) and calls
`:5895/:6052/:6106`. Accepted regressions, must be stated to boss:
best becomes "score at first ≥500 frame" only; sub-500 runs show no
best ever; post-completion growth never banks; and a First Blood
crossing on the timer-end frame may never complete or pay its 300
(`update` returns `:6252` before `:6592`, no finish sync left).

### K0 — Keep pinned no-op

Accept path-3 loss; fix the `:5895` comment to say the call is an
intentional no-op placeholder (D2). Cheapest, but leaves a lying
comment's worth of confusion and the resetrun bundle hazard (risk 4).

## 6. Proof bar (for whichever slice is applied)

1. Static: grep `chalSyncScore` in `web/game.js` — R1: definition +
   calls at pause/finish/start-before-`score=0` (+quit if bundled),
   zero calls after `state.score = 0` in `startRun`.
2. Probe (scripted, before `resetChallenges` semantics change):
   set `state.mode='play'`, `state.score=350` → `startRun(...)` →
   assert `rsw.challenges.firstBlood == 350` and new score 0.
   Repeat at 800 with `firstBlood` already done at 500 best →
   assert best becomes 800 (path 3b). Regression: pause at 350 and
   finish at 350 still bank 350.
3. Award-edge look: restart-from-play at unsampled ≥500 must not
   error, double-pay, or leave a Victory emote stuck on the new run.
4. Playable check per repo rules: no console errors, failures to HUD
   only; desktop/headless probe is supporting evidence, not phone
   acceptance.

Skipped: no browser/code edits (audit only) — R1 unimplemented and
unprobed at runtime; survival-stance question (bank or not) left to
boss, current behaviour preserved by R1.
