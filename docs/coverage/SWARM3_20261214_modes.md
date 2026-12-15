# SWARM3 — Mode Matrix Integrity (state flags × modes)

Date: 2026-12-14 · Aspect: whole state-machine matrix in `web/game.js` — dead
branches, flag leaks between modes, transitions that forget to reset state.
Scope: read-only code audit via the rogersville-world junction. No browser, no
code edits. Other lanes found individual leaks (photo trap
`SWARM3_20261214_photomode.md` G1, governor reset `SWARM3_20261214_pause.md`);
this report maps the full matrix and cross-checks the lanes against each other.

Tree audited: junction HEAD `a2ffe75` (docs tip; prompt said `85415a4`, its
parent). Game code at `ee5a3ee` lineage (`git log -- web/game.js`). All line
refs are `web/game.js` unless named otherwise. Runtime claims code-traced,
not device-verified — §5 is the proof bar that closes that gap.

## 0. Verdict: NEEDS REVISION — happy paths pass, ownership does not

There is no single state machine. There is one enum (`state.mode`, :107-113)
plus three overlay flags and a two-flag "flavour" pair, each set/reset by
different transitions with no common owner:

- `startRun` is the one thorough transition (:5795-5861 resets score, combo,
  trick, challenges, grind/manual, screens, survival start/stop) — except it
  never clears photo mode, input, or `camReady`.
- Build mode is the model citizen: every exit transition calls
  `exitBuildMode()` (`startRun:5797`, `pauseGame:5967`, `quitToTitle:5999`,
  `finishRun:6020`), and entry refuses photo/compare conflicts (:5148, :2782).
- Photo mode has **no** transition owner: the only clearers are Esc (:3998)
  and build entry (:5148). Every mode change leaks it (see R1).
- Survival teardown exists twice with different subsets (`stopSurvivalMode`
  :5954 vs the finish branches :6068-6072/:6109-6110, R2), and the timed
  survival finish path is dead code left from the untimed merge (R4).
- `quitToTitle` never resets `timed`, score, or trick/air (R3); compare
  entered from title is aliased as `paused` + `compare.origin`, so pause
  handlers (R key) misfire on it (R5).

## 1. Glossary (6)

| Term | Meaning here |
|---|---|
| Mode | `state.mode` enum only: `loading → title → play ↔ paused → over` (:90, :107, :6982). Anything else is not a mode. |
| Flavour | The (`timed`, `survival`) pair on `state`, set only in `startRun` (:5800-5804). Invariant attempted: survival ⇒ `timed=false`. |
| Overlay flag | `photoMode` (:4182), `buildMode` (:4223), `compare.active` (:2748) — booleans living outside `state.mode`, each with its own body class / camera branch. The leak surface. |
| Flag leak | An overlay/flavour flag surviving a transition that should have cleared or re-decided it (e.g. `body.photo-mode` into `over`). |
| Transition owner | The function that resets a flag on the way out. Build has one everywhere; photo has none. |
| Dead branch | Code unreachable under current invariants (e.g. timed-expiry inside survival, which is forced untimed). |

## 2. Mode × flag matrix

### 2a. Reachable combined states (audited tuples)

| Combined state | mode | timed | survival | photo | build | compare | Notes |
|---|---|---|---|---|---|---|---|
| Boot | loading | true (init :108) | false | can flip true — F handler has no mode gate (:3993) | false | false | `togglePhotoMode` guards only build (:5321) |
| Title (initial) | title | true | false | reachable true | false | false | |
| Title (after quit from free) | title | **false, stale** | false | reachable | false | false | `quitToTitle` never resets `timed` (:5998-6016) |
| Title (after quit from survival) | title | **false, stale** | false (cleared :6006) | reachable | false | false | `stopSurvivalMode` runs, flavour half-reset |
| Play — timed | play | true | false | yes | refused (:5143) | via C → paused | |
| Play — free | play | false | false | yes | yes | via C → paused | build-eligible |
| Play — survival | play | false (forced :5804) | true | keyboard-only (button CSS-hidden `index.html:113`) | at site only (:5139-5143) | via C → paused | comment :4220 "never in survival" is stale vs :5143 |
| Paused (normal) | paused | preserved | preserved | **inherited true** | exited by `pauseGame` | false | P in photo pauses invisibly (CSS :4189) |
| Paused (compare-from-play) | paused | preserved | preserved | can be true (hides `#cmp-info` :4188 + pause btn :4190) | false | true, origin=play | |
| Paused (compare-from-title/over) | paused | **stale** last-run flavour | stale (still true after survival finish) | can be true | false | true, origin=title/over | pause-key aliasing, R5 |
| Paused (compare-from-pause) | paused | preserved | preserved | can be true | false | true, origin=paused | exit → play directly (:5993), pause menu skipped — intended |
| Over — timed/free | over | preserved | false | **inherited true** | exited (:6020) | false | results open invisibly in photo |
| Over — survival death | over | false | **still true** (never cleared in finish) | can be true | exited | false | swarm/loot not torn down (R2) |

### 2b. Transition × flag reset audit (✓ reset · – untouched/leak · n/a unreachable)

| Transition (entry) | mode/screens/pauseBtn | timed+survival | photo | build | compare | input | grind/manual/trick | cam (ready/FOV/look) | survival sub | gov/tod |
|---|---|---|---|---|---|---|---|---|---|---|
| `startRun` :5795 | ✓ all screens closed, btn shown | ✓ both set :5800-5804 | **– never cleared** | ✓ exited :5797 | ✓ `leaveCompare` :5834 | **– held keys carry in** | ✓ :5817-5832 | FOV via `setVeh` ✓; `camReady` **–** unless compare was active (:2772) → respawn swoop | ✓ start/stop pair :5846 | gov ✓ via `setVeh:3932`; tod ✓ via stop (Noon :5963) / night-drive in survival |
| `pauseGame` :5966 | ✓ pause open, btn hidden | – (correct, freeze) | **– leak (trap)** | ✓ exited :5967 | n/a (guard :5968) | **–** (`zeroInput` only in build :5134) | – frozen mid-grind/manual/air (by design?) | – | – cycle frozen via update gate :6146 ✓; survival HUD stays shown | gov ✓ timer zeroed off-play :2206 |
| `resumeGame` :5978 | ✓ origin-aware :5985-5995 | – | **– leak** | n/a | ✓ left :5984 | **–** | – stale grind/air resumes (R5) | camReady ✓ via leaveCompare | – | – |
| `quitToTitle` :5998 | ✓ title open | **– `timed` stale**; survival ✓ cleared :6004-6008 | **– leak** | ✓ :5999 | ✓ :6003 | **–** | grind/manual ✓ :6001-6002; `trick.air`/`player.lift` **–** (camera base uses lift :6620) | – | ✓ full `stopSurvivalMode` | gov –; tod – (keeps Golden/Dusk; survival-quit resets Noon :5963 — inconsistent) |
| `finishRun` timed :6018 | ✓ over open, btn hidden | – preserved (again/Enter reuse ✓) | **– leak (trap)** | ✓ :6020 | n/a from play | **–** | grind/manual ✓, lift ✓ :6026; `trick.air` **–** | – | n/a | – |
| `finishRun` survival death :6095 | ✓ over open | survival **stays true** | **– leak** | ✓ | n/a | **–** | ✓ as above | – | **partial**: hud hide + useBtn only :6109-6110; swarm **not cleared**, loot group stays visible, ToD not reset | – |
| `compareSpot` enter :2780 | mode→paused (3 identical branches :2791-2796); all screens closed; btn shown :2801 | – | **–** (hides own banner/exit) | refused ✓ :2782 | ✓ active/origin/saved first-entry only :2785-2789 | **–** | **–** grind/manual/air frozen, player teleported :2808-2811 under them | yaw reset :2812; pitch/zoom **–** mutate-ignored while comparing | – | – |
| `leaveCompare` :2753 | **– caller-owned** (mode/screens/btn) | – | – | – | ✓ active/origin/saved cleared | – | v=0 ✓ :2761 | FOV ✓ :2770, camReady ✓ :2772 | – | – |
| `setPhotoMode` :5312 | – | – | ✓ sole writer | entry refused in build ✓ :5321 | – | – | – | – | – | – |
| `enterBuildMode` :5140 | resume-first if paused ✓ :5142 | gate ✓ :5143 | ✓ cleared :5148 | ✓ set :5149 | refused at compareSpot side | ✓ zeroed :5151 | v=0 ✓ | – | gate by site ✓ | – |
| `exitBuildMode` :5158 | – | – | – | ✓ cleared | – | ✓ zeroed :5162 | – | – | – archives site, rebuilds colliders ✓ | – |
| `setVeh` :3930 | – | survival lock gate ✓ :3931 | – | **– no build guard** (digits :3978-3987 fire in build) | – | – | ✓ partial reset :3939-3953 | FOV ✓, `camDipT` ✓; `camLook` – | sync buttons elsewhere | **gov reset here only** :3932 (pause-menu cycling reallocates — other lane) |

Keyboard surface note: the global keydown handler (:3976-4011) has almost no
mode gates — F/T/V/B/C/M/digits/rider keys fire in loading/title/over/build/
compare. Guards live inside targets unevenly: emote ✓ (`startEmote` play-only
:1420), build ✓ (:5144), R ✓ play/paused/over (:4004), Enter ✓ title/over
(:4008) but wrong flavour (R3), photo ✗, ToD ✗ beyond `!survival` (:3994),
`setVeh` ✗ beyond survival lock. There is no `blur` handler; only
`visibilitychange → pauseGame` (:4079) — and pause does not zero input.

## 3. Top 5 leak / dead-branch risks

**R1 — Photo mode is ownerless; every transition leaks it (known lane, now
generalized).** Clearers exist only at Esc (:3998) and build entry (:5148).
`startRun` (:5795), `pauseGame` (:5966), `resumeGame` (:5978),
`quitToTitle` (:5998), `finishRun` (:6018) never call `setPhotoMode(false)`,
while the CSS hides `#title/#pause/#over/#pause-btn` under `body.photo-mode`
(:4189-4190) and the run clock keeps draining (`update` is mode-only :6146).
Entry is also ungated: F works in loading/title/over/survival (:3993,
:5320-5322 — build-entry is the sole refusal). Result: invisible results
screen, invisible pause, HUD-less restart, HUD-less title — recoverable on
keyboard only via Esc/F/📷; on phone the 📷 button survives (not in the hide
list :4186-4192) but nothing says so.

**R2 — Survival teardown is split-brain; finish paths leak sub-state.**
`stopSurvivalMode` (:5954-5964) hides HUD, hides loot group, clears swarm,
hides useBtn, syncs vehicle buttons, resets ToD to Noon. The finish branches
duplicate a subset: `finishSurvival` hides HUD/swarm/useBtn (:6068-6072) but
not loot/buttons/ToD; `finishSurvivalDeath` hides only HUD/useBtn
(:6109-6110) — swarm actors stay frozen on screen behind results, loot nodes
stay visible. Both leave `state.survival=true` in `over`, so `updateHud`
keeps feeding the hidden survival HUD every frame (:5536 → :5541) and
`quitToTitle` only cleans up because that stale flag re-triggers
`stopSurvivalMode` (:6004-6008) — correct by accident. Any future "clear
survival in finish" fix silently breaks the quit path.

**R3 — Title Enter forces Survival; quit leaves stale flavour.**
Enter on title calls `startRun(true, true)` (:4009-4010) — survival — while
the title panel's primary buttons are Play/Free/Survive (:4064-4066). When
the survival module failed to load, `startRun` masks it to a timed run
(:5799). Compounding: `quitToTitle` never resets `timed` (:5998-6016), so
after a free run the title sits in `timed=false`; R/again/Enter-on-over all
reuse the invisible flavour (:4004-4010, :4068-4069). The flavour the user
gets is whichever the previous run had, not the one the screen shows.

**R4 — Dead timed-survival path + double day-advance hazard.**
Survival is forced untimed (:5804), so the timed branch in `update`
(:6156-6170), including its survival raid block (:6164-6167), can never fire
with `state.survival=true`; consequently `finishRun('timer')` never reaches
`finishSurvival()` (:6056, via :6028) — the only other callers pass
`'death'` (:6177, :6823). Day advance now lives at cycle dawn (:6426-6430),
duplicating `finishSurvival`'s dormant increment (:6063-6066). The comment
admits it (:6053-6055) but the callable code remains: re-enabling timed
survival would advance the day twice (timer + dawn) and double-save the
store. Same dead-code family: `update`'s `leaveCompare()` on drive input
(:6181) is unreachable — compare always forces `paused` (:2791-2796) and
returns to `play` only via `resumeGame`, which leaves compare first (:5984);
and the stamp guard's `compare.active` clause (:1309) is redundant under
`state.mode !== 'play'`.

**R5 — Compare aliasing: paused-with-origin leaks pause semantics and
frozen trick state.** Compare-from-title/over is stored as `mode='paused'`
+ `compare.origin` (:2789-2796). `resumeGame` honours origin (:5985-5991)
but other paused handlers do not: R in compare-from-title restarts a run
the user never started, in the stale flavour from R3 (:4003-4005 — no
`compare.active` check). Entry also teleports `player.x/y/h` (:2808-2811)
without clearing `grind`/`manual`/`trick.air`/input, so exit-to-play
restores the pose (`leaveCompare` :2757-2762, v=0) but resumes the stale
grind/air state at the restored spot. And since `zeroInput` is called only
by build enter/exit (:5151, :5162), held gas/brake/touch survives
pause/resume/compare/restart and drives immediately on re-entry.

Minor (not top-5): governor resets only via `setVeh` (:3932) — inherited by
`startRun` (:5843) but kept through quit/finish/pause, so title/results
backdrops render down-stepped until the next vehicle change (other lane);
`camReady` survives `startRun` respawns unless compare was active, causing a
camera swoop from the old position (:6629-6638 snap only when `!camReady`);
`startRun`'s `chalSyncScore()` (:5820) runs after `state.score=0` (:5806) and
before `resetChallenges()` wipes it (:5821) — a no-op wearing a "bank this
score" comment; hint `setTimeout` (:5856) is never cancelled across restarts.

## 4. Slices (proposed, not implemented)

### S — one-file, do first
1. **Single overlay-clear helper, called by every transition.** Add
   `clearTransientOverlays()` next to `zeroInput` (:5134): `if (photoMode)
   setPhotoMode(false); if (buildMode) exitBuildMode(); zeroInput();` — build
   already has per-transition exits; this adds the missing photo/input
   clearances in one owned place. Call at top of `startRun`, `pauseGame`,
   `finishRun`, `quitToTitle` (photo policy: cleared on any mode exit —
   mirrors build precedent :5967; decide vs cart-and-hold, then pin in test).
   ~5 call sites, no new abstraction beyond the helper.
2. **Unify survival teardown.** `finishSurvival`/`finishSurvivalDeath` call
   `stopSurvivalMode()` for HUD/loot/swarm/useBtn/buttons/ToD, keeping their
   label/penalty/store logic; then decide the `over` tuple explicitly
   (recommend: clear `state.survival` + body class in finish, verify quit
   no longer depends on the stale flag — see R2).
3. **Fix the two stale-flavour writes:** Enter-on-title →
   `startRun(true, false)`; `quitToTitle` resets `timed=true` (title's
   declared default, :108). One line each (:4010, :6009 area).
4. **Delete-or-guard dead code:** remove `finishSurvival` + the
   timed-survival raid block (:6164-6167), or assert `!state.survival` in
   the timer branch with the dawn path (:6426) as sole day-advance owner.
   Remove/replace unreachable `leaveCompare()` in `update` (:6181) — if kept
   as defence, comment why play+compare is currently impossible.
5. **Compare guards:** R handler returns early when `compare.active &&
   origin is title/over` (:4003); `camReady=false` after `placePlayer()` in
   `startRun` (:5835) so respawns snap instead of swooping.

### M — one owner for mode changes
6. **`transitionTo(mode)` helper** owning screens + `pauseBtn.hidden` +
   overlay clearing, so `pauseGame/resumeGame/quitToTitle/finishRun/
   compareSpot` stop hand-rolling the same three classList writes (currently
   copied at :2799-2803, :5836-5839, :5987-5995, :6011-6014). Compare-from-
   title stops aliasing `paused`: keep `origin` but route R/Esc through the
   helper's compare branch. Window `blur` → `zeroInput()` alongside
   `visibilitychange` (:4079).
7. **Dawn/startSurvival dedupe:** cycle-dawn reset block (:6433-6452) and
   `startSurvivalMode` (:5864-5952) reset overlapping subsets inline; extract
   `resetRaidFlags()`/`syncHaulBaseline()` so the two day-boundary paths
   cannot drift (same bug class as R2).

### L — only if S+M land
8. **Explicit overlay state machine:** replace `mode + origin + 3 booleans`
   with one discriminated state (or a `previousMode` stack) and a declared
   transition table in code; `window.__rsw` probes then assert the table
   directly instead of inferring it. Worth it only if a 4th overlay appears.

## 5. Proof bar — transition test matrix (not run in this lane)

`tests/` currently has **zero** transition coverage (grep: no `startRun`/
`photoMode`/`quitToTitle` hits). Acceptance for any S/M landing:

Build a headless probe script driving the existing `window.__rsw` handles
(`state`, `photoMode`, `buildMode()` :5231, `toggleBuild` :5232) plus
synthetic key/click events, asserting the full tuple after **every** cell:
`(mode, timed, survival, photoMode, buildMode, compare.active/origin,
input all-false, grind/manual, #screens.open count, pauseBtn.hidden,
body classes ⇔ flags, survival hud/loot/swarm visibility, todIdx)`.

From-states: loading · title-initial · title-after-free-quit ·
title-after-survival-quit · play-timed · play-free · play-free+build ·
play-survival · play-survival@site+build · play+photo · paused ·
paused+photo · compare(origin play/title/over/paused) · compare+photo ·
over-timed · over-survival-death(+photo).
Actions per from-state: Play/Free/Survive buttons · Enter · R · P · Esc ·
F · B · C · II · Restart · Again · Quit · resume-btn · visibility-hidden ·
timer-expiry (photo on) · death-by-swarm.

Invariants to pin: (I1) `body.photo-mode` ⇔ `photoMode` ⇔ `__rsw.photoMode`,
and photo cleared on every mode exit; (I2) `buildMode ⇒ mode=play ∧
(¬timed ∨ survival@site)`; (I3) `compare.active ⇒ mode=paused ∧ origin ∈
{play,title,over,paused}`; (I4) `survival ⇒ timed=false`, exactly one
day-advance per dawn; (I5) exactly one screen open in title/paused/over,
none in play/loading/compare; (I6) `pauseBtn.hidden ⇔ mode≠play ∧
¬compare.active`; (I7) input zeroed on any mode change.

Phone subset (390×844, touch-only): title→Free→📷→II (pause visible)→resume
(HUD state as pinned)→Quit (title visible); timer expiry while in photo →
results visible; compare-from-title → II → back on title, R does not start
a run. Zero console errors; screenshot per cell.

Skipped: any browser/device run (CLOUD/LIGHT constraint) — all rows above
are code-traced. Risk: line numbers in `web/game.js` drift fast; re-grep
cited symbols (`setPhotoMode`, `stopSurvivalMode`, `zeroInput`) before
implementing.
