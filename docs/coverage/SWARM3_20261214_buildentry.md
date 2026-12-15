# SWARM3 2026-12-14 — `enterBuildMode` resume-before-validate fix spec

Scope: junction `rogersville-world` only, HEAD `93fc92e` (verified
`git rev-parse --short HEAD`). Cloud/light: no browser, no code edits —
diff snippets below are **not applied**. Inputs: `nightbuild.md` §2/§4
(order wart at `:5144`, A-strict dusk close p≥0.8), `freeze.md` R3/S2,
`overlays.md` risk 2 (toasts buried under modals).

## Verdict

**SPEC READY — one S slice, must land before/with nightbuild S1.**
The wart is live today, not only after nightbuild: `enterBuildMode()`
(`web/game.js:5142–5159`) calls `resumeGame()` at `:5144` *before* every
validation (`:5146` buildable, `:5149` baseReady), so a refused entry from
pause has already closed the pause screen and gone live — reachable today
via the unguarded **B key** (`:3997`) and the `__rsw.toggleBuild` probe
(`:5234`), even though `refreshBuildBtn()` hides the pause button for most
refusal cases (`:5178`). Nightbuild A-strict adds its p≥0.8 refusal to this
same path; inserted naively it unpauses the player into live night believing
the palette opened. Fix: **validate everything first, resume only on
success, re-assert `mode==='play'` after resume** — and route the refusal
through a channel visible in the *current* mode, because plain `toast()` is
buried under the pause modal (`.overlay` z-8, `index.html:77`; `#toast` has
no z-index, `:35`) and hidden entirely in photo mode (`game.js:4188`).

## Glossary (6)

1. **Validate-then-resume** — all entry preconditions checked as pure reads;
   `resumeGame()` runs only after every check passes.
2. **Refusal** — an `enterBuildMode()` exit that changes no game state
   (mode, screens, photo, buildMode, input) except its feedback text.
3. **Mode-visible channel** — the feedback surface that is actually painted
   and legible in the mode the player is still in after refusal (§3.3). A
   toast fired under a modal or under `body.photo-mode` CSS is not one.
4. **Paused-origin entry** — entry attempted while `state.mode==='paused'`
   (pause-menu `Build base` button `:5128–5130`, B key, probe). Success
   resumes first (today's intent, `:5127` comment); refusal must not.
5. **Dusk close** — nightbuild A-strict: survival entry refused at
   `day01 ≥ SWARM_NIGHT_AT` (0.8, `:106`). This spec orders it; nightbuild
   owns the predicate and the crossing auto-exit.
6. **Stealth resume** — today's bug shape: `resumeGame()` side effects
   (pause closes, compare-origin screen swap `5995–6002`, audio init `5990`)
   happen before a refusal, so the player lands somewhere they did not ask
   to be.

## Entry-path audit (HEAD `93fc92e`, verified)

### The function today (`game.js:5142–5159`)

| Line | Step | Side effect before validation? |
|---|---|---|
| `:5143` | `if (buildMode) return;` | No — silent no-op (toggle handles exit, `:5170`) |
| `:5144` | `if (paused) resumeGame()` | **Yes — the wart.** Closes pause (`:6004`), `initAudio()` (`:5990`), `leaveCompare()` (`:5994`) |
| `:5145–5148` | buildable check → toast + return | Refusal *after* resume |
| `:5149` | `!base \|\| !baseReady` → toast + return | Second resume-then-refuse, same wart (loading copy) |
| `:5150` | `if (photoMode) setPhotoMode(false)` | Correctly placed: success-only teardown today |
| `:5151–5158` | `buildMode=true`, body class, `zeroInput()`, `player.v=0`, `base.enter()`, palette | Commit |

Compare-origin makes it worse: `resumeGame()` (`:5988–6006`) with
`compare.origin==='title'|'over'` routes to that screen (`:5995–6001`)
*before* the `:5146` check refuses — a screen swap, then a refusal toast
buried under the title/over overlay.

### Entry affordances (all funnel through `toggleBuildMode()` `:5170`)

| Path | file:line | Guard today |
|---|---|---|
| HUD build button | `:5005–5006, 5171` | `refreshBuildBtn` show = play ∧ ¬timed ∧ ¬photo ∧ atBase (`:5175–5186`) |
| Pause-menu `Build base` | `:5128–5134` | `pbShow` = ¬timed ∧ atBase (`:5178`) — **no mode/night check**; panel only visible when paused |
| B key | `:3997` | **None** — fires in every mode incl. title/over/loading/compare/photo |
| Probe `__rsw.toggleBuild` | `:5234` | **None** (test surface; nightbuild requires it to refuse identically) |

No other callers (grep `enterBuildMode|toggleBuildMode`, `web/game.js`).

### Precondition inventory

| # | Precondition | Source | Refusal copy today | Reachable refusal paths |
|---|---|---|---|---|
| P0 | Not already building | `:5143` silent return | — (keep) | Direct `enterBuildMode` only; toggle exits instead |
| P1 | Mode is `play`, or `paused` (resumable) | `:5144, :5146` | existing ternary `:5147` | Title/over/loading via B/probe |
| P1b | Not in compare | *implicit today* via resume side effects | existing ternary | B/probe during compare (forces `mode='paused'`, `:2792–2799`). Compare-origin `play` even **succeeds** today via stealth resume — new explicit refusal (§3.2) |
| P2 | Base data ready | `:5149`; survival site check also needs it (`playerInActiveSite :5137–5140`) | `Base data still loading…` | Early boot, any mode; in survival currently masked as site copy (`:5147`) because `:5138` returns null site when `!baseReady` |
| P3 | **Night closed (new, nightbuild A-strict)** | `state.survival && day01 ≥ SWARM_NIGHT_AT`; `day01` formula `:6464`, constant `:106` | `Night's here — building's done. Repair at dawn.` (nightbuild §4) | Pause button (unless hidden), B, probe — all at site, p≥0.8 |
| P4 | Buildable: survival ⇒ at active site; else ⇒ ¬timed | `survivalBuildHere :5141`, `playerInActiveSite :5137–5140`, `:5145` | `Build in survival only at your site` / `Building is free-skate only` (`:5147`) | B/probe anywhere; pause button mostly hidden by `:5178` |
| — | Photo mode | **Not a refusal precondition.** Success exits it (`:5150`); button hidden in photo (`:5177`) | — | B/probe in photo: entry succeeds or refuses per P1–P4; refusal toast is CSS-hidden (`:4188`) — see §3.3 |

### current feedback channels per mode (why plain `toast()` is insufficient)

- **Play:** `#toast` visible (`index.html:35`; survival retarget `:114`).
  `toast()` (`:5371–5375`) + `tickUi` drain (`:5564–5570`, unconditional
  today; freeze S1b will gate it — §4 risk 5).
- **Paused:** `#toast` has no z-index under `.overlay` z-8 (`index:77`) —
  dimmed under the pause panel (overlays.md risk 2). Survival HUD toast is
  inside the z-7 root (`survival_hud.js:305–320`) — also under the modal.
  `raidSay` banner is z-30 (`:4741–4754`) and *is* visible over pause, but
  it is raid-semantic, wall-clock timed (`:4753`), and already flagged for
  painting over modals (overlays risk 4) — do not route build refusals
  through it.
- **Photo (`mode==='play'`):** `body.photo-mode #toast{display:none!important}`
  (`:4188`). Only `#save-shot-btn` (z-9, `:4215–4216`), `#raid-banner`,
  survival chrome survive the photo hide list (`:4187–4193`).
- **Compare:** screens closed (`:2803–2804`), `#toast` not hidden — plain
  toast is visible here.
- **Title/over/loading:** toast buried/dimmed under z-8 overlays (pre-existing
  for all toasts). No button affordance exists in these modes; only stray
  B/probe. Proof bar asserts state-unchanged only (§5, R8).

### Interaction with `clearTransientOverlays()` (batch1, `:5970–5974`)

`{ photo off; build off; zeroInput() }`, called from `startRun` (`:5801`),
`pauseGame` (`:5977`), `quitToTitle` (`:6009`), `finishRun` (`:6030`).

- `pauseGame` already exits build/photo before pausing — so at pause-open,
  `buildMode`/`photoMode` are normally false. Photo can be re-entered while
  paused (F → `togglePhotoMode :5322` has no mode guard; CSS then hides the
  pause overlay itself, `:4190`) — the refusal helper must handle it (§3.3).
- `resumeGame()` does **not** call `clearTransientOverlays` — the paused+photo
  *success* path relies on `enterBuildMode`'s own `:5150` teardown. Keep it.
- Do **not** add `clearTransientOverlays()` to the enter/refusal path: on
  refusal it would zero input (state change beyond feedback) and exit photo
  unconditionally — the refusal helper does the photo exit only where needed
  for visibility, after validation.
- §3.3's pause hint line is cleared inside `clearTransientOverlays` itself —
  one chokepoint batch1 already established, so every pause-open starts clean.

## Fix spec (S slice — snippets NOT applied)

### 3.1 Validation order (copy priority is the order)

1. `buildMode` → silent return (unchanged).
2. Mode: not `play`/`paused`, **or `compare.active`** → refuse. (Compare is
   new-explicit; `mode==='paused'` alone no longer implies resumable.)
3. `!base || !baseReady` → refuse (before site/night copy — site check is
   meaningless without base, `:5138`; fixes today's masked loading copy).
4. Night closed (nightbuild predicate) → refuse. Before site: at night the
   temporal copy is the actionable truth even off-site; walking to the site
   does not change the answer until dawn.
5. Buildable (`:5145`) → refuse with existing copy.
6. **Only now:** `if (paused) resumeGame()`; re-assert `mode==='play'`
   (defensive — unreachable while step 2 refuses compare, guards freeze L1's
   future `mode='compare'`); then today's `:5150–5158` commit verbatim.

### 3.2 Snippet — `enterBuildMode` + refusal helper (illustrative, not applied)

```js
// Pause-panel refusal line: #toast is buried under the z-8 modal
// (index.html:77) and frozen-dwell-prone under freeze S1b — the panel the
// player is looking at is the only mode-visible channel while paused.
const pauseBuildHint = document.createElement('p');
pauseBuildHint.id = 'pause-build-hint';
pauseBuildHint.style.display = 'none';
{
  const panel = pauseScreen.querySelector('.panel');
  if (panel) panel.appendChild(pauseBuildHint); // after pauseBuildBtn (:5133)
}
function refuseBuild(msg, secs) {
  sound('build-error'); // guarded (:5794); existing refusals were silent
  if (photoMode) setPhotoMode(false); // reveal play/pause UI; photo is CSS-only (no pose saved)
  if (state.mode === 'paused' && !compare.active) {
    pauseBuildHint.textContent = msg;              // persistent: NO messageTimer
    pauseBuildHint.style.display = '';             // (freeze uiDwell must not drain it)
  } else {
    toast(msg, secs || 1.7);
  }
}
function enterBuildMode() {
  if (buildMode) return;
  const fromPause = state.mode === 'paused';
  if ((!fromPause && state.mode !== 'play') || compare.active) {
    refuseBuild('Leave the photo view to build', 1.7); return; // compare/mode
  }
  if (!base || !baseReady) { refuseBuild('Base data still loading…', 1.7); return; }
  if (buildClosedTonight()) { // nightbuild S1 predicate (:6464 formula, :106 const)
    refuseBuild("Night's here — building's done. Repair at dawn.", 2.5); return;
  }
  const buildable = state.survival ? survivalBuildHere() : !state.timed;
  if (!buildable) {
    refuseBuild(state.survival ? 'Build in survival only at your site'
                               : 'Building is free-skate only', 1.7); return;
  }
  if (fromPause) resumeGame();
  if (state.mode !== 'play') { // defensive; refusal already handled above
    toast('Building is free-skate only', 1.7); return;
  }
  if (photoMode) setPhotoMode(false);
  buildMode = true; /* …unchanged commit :5152–5158… */
}
```

And in `clearTransientOverlays()` (`:5970`), one line:
`pauseBuildHint.style.display = 'none';` — cleared on every pause-open,
run-start, quit and finish (batch1 callers). Successful entry also clears it
(resume removes the panel anyway; next `pauseGame` clears via the chokepoint).

Notes on decisions made above:

- **Compare refusal is a behaviour change, flagged for boss OK:** today
  B-in-compare (origin `play`) stealth-resumes and can open build. QA/probe
  flows doing that must `leaveCompare()` first. Copy mirrors
  `compareSpot`'s inverse refusal (`:2783`).
- **Photo refusal un-photos** (visibility only). Success already exits photo
  (`:5150`), so B-in-photo already signals intent to leave photo; the player
  loses a photo they can re-enter with F (`:3994`). No pose/state is saved by
  photo mode (`:5314–5320` CSS/class only), so nothing is lost.
- **Paused branch fires the in-panel line only** — no `toast()`, so no stale
  `messageTimer` resurfaces after a later resume, and no dependence on
  freeze's uiDwell gating (§4).
- `buildClosedTonight()` is nightbuild's predicate (single source with
  `refreshBuildBtn` hiding both buttons and the crossing auto-exit);
  this slice only guarantees it is consulted *before* resume.
  `refreshBuildBtn` (`:5175–5186`) gains the predicate in nightbuild S1 —
  hiding the button never replaces validation, because B/probe bypass it.

### 3.3 Channel matrix after fix

| Mode at refusal | Channel | Visible? |
|---|---|---|
| play | `toast()` (`:5371`) | Yes |
| play + photo | un-photo, then `toast()` | Yes (photo exited) |
| paused | in-panel `#pause-build-hint` | Yes — inside the open panel |
| paused + photo | un-photo (reveals panel, `:4190`), then in-panel | Yes |
| compare | `toast()` (screens closed `:2803–2804`, toast not hidden) | Yes |
| title / over / loading | `toast()` | Dimmed under overlay — accepted, no affordance exists; state-only proof |

Rejected: `raidSay` banner (raid semantics, wall-clock `:4753`, over-modal
already a risk); CSS `#toast{z-index:9}` (overlays S-tier — still hidden by
photo CSS `:4188` and still subject to freeze uiDwell freeze while paused);
survival HUD toast (z-7 root under z-8 modal).

## Top risks

1. **Stale hint line.** If the clear points (chokepoint + success) are
   missed, yesterday's refusal text greets the next pause. Mitigated by
   putting the clear in `clearTransientOverlays` itself — proof R12 asserts it.
2. **Copy-priority masking.** Night+off-site shows night copy; loading+night
   shows loading copy. Intentional (§3.1) but QA snapshots keyed to `:5147`
   site copy during loading will change — call it out in the slice PR.
3. **Compare behaviour change** (§3.2 note). Any probe routine pressing B
   during compare expecting build (origin-`play` stealth success today)
   breaks loudly — that is the point, but inventory probe scripts first.
4. **Nightbuild frame-order coupling.** `day01` must be computed with the
   `:6464` formula (`survival.cycle / dayLengthFor(raidDayNow())`, clamped)
   outside the `!buildMode` gate (`:6430`) for the crossing auto-exit;
   the entry check must use the identical computation or entry/crossing
   disagree at the boundary frame. Guard `survival` null (entry can be
   attempted before `initSurvival`).
5. **Freeze-lane coupling.** Freeze S1b (uiDwell frozen while paused) must
   not strand a paused refusal — the in-panel line deliberately bypasses
   `messageTimer`/`tickUi` (`:5565`). If freeze lands first, play-mode
   toasts from stale timers can also resurface post-resume; the paused
   branch not calling `toast()` avoids creating one.
6. **Pause+photo trap pre-exists.** F while paused hides the pause panel
   (`:4190`) with no refusal involved. This spec handles it only on the
   build-entry path; the general fix belongs to the overlays/freeze lanes
   (photo guard in `pauseGame` et al.) — do not expand this slice into it.

## Slice order

- **S1 (this spec, hours) — validate-then-resume + refusal channels.**
  `refuseBuild` helper, `#pause-build-hint`, reorder `:5142–5159`, clear
  line in `clearTransientOverlays`. Blocks nothing else; *required before*
  nightbuild S1 and freeze S2 — one implementation serves all three lanes,
  do not implement twice (freeze.md S2 and nightbuild §2 both describe it).
- **S2 (nightbuild S1, hours)** — `buildClosedTonight()` predicate in the
  step-4 slot above + `refreshBuildBtn` hides both buttons at/after close.
  Order-safe by construction once S1 lands.
- **S3 (nightbuild S2)** — crossing auto-exit restructuring `:6430` gate.
  Unaffected by this spec except boundary formula ownership (risk 4).
- **M** — freeze M1 (wall-timer conversion) / overlays token-z tier: only
  then may the in-panel line be reconsidered; until then it stays.
- **Explicitly not in scope:** photo-mode guards generally (risk 6);
  `toggleBuildMode` exit branch (`:5160–5170` unchanged);
  `startEmote`'s resume-first pattern (`:4042–4045` — same wart shape, its
  own lane decision, not build entry).

## Proof bar — refused-entry scenarios (probe + phone)

Observables: `__rsw.state.mode` (`:5353`), `__rsw.buildMode()` (`:5233`),
pause screen `open` class + `#pause-build-hint` text/visibility,
`body.photo-mode` class, `survival.cycle` (frozen while paused), palette
hidden. Every refusal asserts: **mode/screens/photo/buildMode exactly as
before the attempt** (except the two documented photo exits), hint/toast
text exact, `sound('build-error')` fired, wallet/site/layout untouched.

- **R1 paused, survival, off-site** (pauseBtn — race it visible — and B):
  stays paused, panel open, hint = site copy; manual Resume then works.
- **R2 paused, survival, at site, p≥0.8** (nightbuild): stays paused —
  never resume-then-refuse; hint = night copy; `survival.cycle` unchanged
  over 10 s wall (sim still paused). Same via probe `toggleBuild`.
- **R3 paused, timed non-survival** (B; pause button is hidden `:5178`):
  stays paused, hint = `Building is free-skate only`.
- **R4 paused, `baseReady=false`** (before `initBase` completes): stays
  paused, hint = loading copy (not site copy).
- **R5 compare-active, origin `title` and origin `play`** (B): refusal,
  compare pose + screens unchanged, hint channel = toast, **no** screen
  swap to title/over/play (today's `:5995–6001` stealth path gone).
- **R6 play + photo, off-site:** un-photos, toast visible, buildMode false.
  **R6b play + photo, buildable:** builds as today (photo exits, `:5150`).
- **R7 play, off-site / timed:** toast visible in play channel, mode stays
  `play`, held input not zeroed by the refusal (no `zeroInput` on refusal path).
- **R8 title / over / loading, B + probe:** mode/screen unchanged,
  buildMode false (toast dimmed — accepted, state-only assertion).
- **R9 success regression — paused, at site, p<0.8; and paused+photo
  success:** resumes to `play`, builds, palette shown; photo cleared.
  Boundary: p=0.79·len enters, p=0.80·len refuses (exact `SWARM_NIGHT_AT`).
- **R10 already-building direct `enterBuildMode`:** silent no-op, existing
  toast/timer untouched.
- **R11 toggle regression:** HUD/pause B while building still exits via
  `exitBuildMode` (`:5160`) with archive + collider rebuild intact.
- **R12 hint lifecycle:** refusal → Resume → pause again: hint hidden
  (cleared via `clearTransientOverlays` in `pauseGame`); refusal text also
  cleared after `quitToTitle`/`finishRun` round-trips.
- **Phone (390×844 portrait Safari):** pause → tap `Build base` at night:
  player stays in the pause panel, hint legible, no live Hollow moves
  behind the panel, no console errors; buttons ≥44 px (`index.html:91`).

*Skipped/not checked (light pass): no browser/phone run; probe-script
inventory for compare-B flows (risk 3) not grepped beyond `web/`; emote
resume-first (`:4043`) left to its lane. Risk the owner must know: R5/R6
are deliberate behaviour changes (compare-B no longer stealth-builds;
refused B-in-photo now exits photo) — both are the visibility/intent
contract of this fix, but either can be vetoed without weakening the
validate-then-resume core: keep the order, swap only those two branches.*
