# SWARM3 — Compare station-advance state-preservation audit

Date: 2026-12-14 · Junction `rogersville-world` only · Game HEAD `726782d`
(verified: `git rev-parse --short HEAD` = `726782d`). **Audit only — no
browser, no code edits.**
Scope: what re-pressing `C` to advance stations must NOT mutate today, and
what the proposed `showStationAt()` extraction / Prev / `Shift+C` parity
(`SWARM3_20261214_cmpchrome.md` §4–5, **not yet in code** — grep
`showStationAt`/`compareStep`/`cmp-mode` at HEAD: zero hits) must preserve
by construction.

## Verdict

**PASS at HEAD for today's advance; CONDITIONAL for the extraction.**
Today every advance is a `compareSpot()` re-entry (`web/game.js:4015`) and
state preservation holds *solely* because the save block is guarded by
`if (!compare.active)` (`:2803-2808`): advancing stations cannot overwrite
`compare.saved` or `compare.origin`, the monotonic `index % len` counter
(`:2822-2823`) wraps correctly, and the stamp suffix (`:2835-2838`) is
read-only display. The cmpchrome extraction is sound **iff** that guard
stays in `compareSpot()` and `showStationAt(pos)` becomes a pure
"display station at pos" helper that mutates only station-display state.
Two hazards the extraction introduces that HEAD does not have:
(1) Prev from station 1 needs true negative modulo — JS `%` alone yields
`PHOTO_SPOTS[-1] === undefined`; (2) `compareStep()` calling the helper
directly bypasses `compareSpot()`'s `loading`/`buildMode` refusals
(`:2799-2800`) unless it replicates them. At HEAD `Shift+C` is **not**
Prev: `e.key === 'C'` (`:4015`) advances identically to `C`.

## Glossary (6)

| Term | Meaning here |
|---|---|
| Advance | Re-entering compare while already active: today `C` again (`:4015` → `compareSpot()` with `compare.active===true`); proposed `compareStep(+1)` / bar Next |
| Saved pose | `compare.saved = {x,y,h}` snapshot taken on **first** entry only (`:2804`); restored by `leaveCompare()` (`:2775-2786`) |
| F3 origin | `compare.origin = state.mode` at first entry (`:2807`); `resumeGame()` captures it **before** `leaveCompare()` clears it and reopens title/over (`:6022-6030`) |
| Station pos | 0-based index into `PHOTO_SPOTS` (n = 1…10 in file order, `web/photo_spots.js:3-114`, len 10); proposed current pos via `PHOTO_SPOTS.indexOf(compare.spot)` |
| Next-index invariant | Outside the helper, `compare.index` = position the *next fresh entry* will show. Today: unbounded post-increment counter read mod len (`:2822-2823`). Proposed: normalised `(pos+1) % len` |
| Sole funnel | `leaveCompare()` (`:2771-2793`): only `compare.active=false` site (`:2773`, grep-verified); resume/restart/quit all pass through it |

## State audit (HEAD `726782d`, file:line)

### State object and its writers (grep-complete for `compare.*`)

Init `const compare = { active:false, index:0, spot:PHOTO_SPOTS[0], saved:null, origin:null }` (`web/game.js:2766`).

| Field | Written at | Cleared at | Read at |
|---|---|---|---|
| `compare.saved` | `:2804` — **only** under `if (!compare.active)` (`:2803`) | `:2781` in `leaveCompare()` | `:2775-2778` (pose restore) |
| `compare.origin` | `:2807` — same guard | `:2774` in `leaveCompare()` | `:6022` in `resumeGame()` (captured **before** `:6023` calls `leaveCompare()`) |
| `compare.index` | `:2823` (`+= 1`, unbounded) | never reset (survives exit) | `:2822` (`index % len`) |
| `compare.active` | `:2824` (`= true`, every entry) | `:2773` (sole funnel) | `:1310` stamp gate, `:2772`, `:2803`, `:5165` build gate, `:6022`, `:6620` camera |
| `compare.spot` | `:2825` (every entry) | never cleared (retained after exit) | `:6621` camera branch |

### Entry / advance / exit paths audited

| Path | Evidence (`web/game.js` unless noted) |
|---|---|
| Entry refusals **before any mutation**: `loading` return, `buildMode` toast+return | `:2799-2800` |
| First-entry save (pose snapshot is a fresh object, not a player alias) + origin | `:2803-2808` |
| Force-paused: `play`→`paused`, `title`→`paused`, `over`→`paused` + over-screen closed; already-`paused` entry is a no-op branch (origin recorded as `'paused'`) | `:2809-2816` |
| Screens closed + pause-btn shown on **every** entry (idempotent on advance) | `:2817-2821` |
| Advance arithmetic: `spot = PHOTO_SPOTS[index % len]; index += 1` | `:2822-2823` |
| Intended per-station mutations: `active=true`, `spot`, player teleport `x/y/h`, `v=0`, `camLook.yaw=0`, FOV 75 snap | `:2824-2832` |
| Caption incl. stamp suffix: survival → `inspection only`; else `photoLife.visited.includes(spot.n)` read-only | `:2833-2840`, suffix `:2837-2838` |
| Stamp **write** path (never on advance): own-motion proximity, `mode==='play' && !survival && !compare.active` triple gate, one/frame | `:1309-1314` (`:1310` gate); writes `:1314-1334`, persists `rsw.photo.v1` `:1303-1305` |
| Camera while comparing derives from `compare.spot` only (player/rig ignored) | `:6620-6632` |
| Exit funnel `leaveCompare()`: `!active` early-return; clears `active`/`origin`; restores saved pose + `v=0` + ground `z` + rig root/rotation; FOV→vehicle, `camReady=false`, caption hidden. Does **not** touch `index`/`spot`, nor restore `camLook.yaw/pitch/zoom` | `:2771-2793` |
| `resumeGame()` (the F3 owner): `mode!=='paused'` guard; capture `cmpOrigin` → `leaveCompare()` → title/over re-open + return, else `mode='play'` | `:6017-6035` |
| Other funnel callers: `startRun` restore-then-`placePlayer` (`:5866-5867`), `quitToTitle` (`:6042`) | are the only other callers (grep) |
| Touch advance/entry: `[data-cmp]` buttons (`index.html:159,199`) → `compareSpot()` | `:4064-4066` |
| Keyboard advance today: `c`/`C` (incl. `Shift+C`, CapsLock `C`) → `compareSpot()`; **no `e.repeat` guard anywhere** (grep: zero) — held `C` spins `index` (harmless to saved/origin, skips stations visually) | `:4015` |
| Keyboard exit: `P`/`Esc` while paused → `resumeGame()` (`Esc` exits photo-mode first) | `:4016-4020`; touch II → same (`:4091-4094`) |
| Dead path: `update()` drive-input `leaveCompare()` (`:6220`) sits after the `mode!=='play'` return (`:6185-6188`); compare always forces `paused`, so unreachable — but it becomes live-and-wrong if advance ever sets `mode='play'` | `:6185-6188`, `:6220` |
| Build gate reads `compare.active`: `fromPaused` excludes compare-pause, so build cannot stealth-resume out of compare | `:5165`, validation-before-resume `:5164-5177` |
| External visibility: `compare`/`index` not on `window.__rsw` (only `photoTour()` read view, `:5389`) — normalising `index` is externally invisible | grep `__rsw` |

### Index arithmetic edge cases

| Case | HEAD today | Proposed `showStationAt` (cmpchrome §4) |
|---|---|---|
| Fresh entry, `index=0` | shows pos 0 (n=1), `index→1` | `showStationAt(0)`, `index→1` ✓ same |
| Advance ×9 from n=1 | pos 1…9, `index→10` | pos 1…9, `index→0` (normalised; visible behaviour identical) |
| Last station (n=10, pos 9) → advance | `10 % 10 = 0` → n=1 ✓ wraps | `(9+1) % 10 = 0` ✓ wraps |
| Exit after n=10, fresh re-entry | `index=10`, `10 % 10 = 0` → n=1 | `index=0` → n=1 ✓ same visible result (internal value differs; unexposed) |
| **Prev from n=1 (pos 0)** | impossible (no Prev) | `indexOf(spot)-1 = -1`; needs `((pos%len)+len)%len` → pos 9. Bare `%` gives `PHOTO_SPOTS[-1]=undefined` → crash at caption `:2835` / camera `:6621-6626` |
| Exit mid-advance, re-enter | continues at **next** station after last shown (`index` persists, `:2823`) — never repeats the last-shown station | holds iff helper sets `index=(pos±…+1)%len`, i.e. `pos+1`, **not** `pos`. `index=pos` would repeat the exited station on re-entry |
| `pos` source | counter (above) | `PHOTO_SPOTS.indexOf(compare.spot)` — robust to reordering; `spot.n-1` arithmetic would silently break if `web/photo_spots.js` order/filter ever changes (today n=pos+1, `photo_spots.js:5-113`) |
| Empty list | `index % 0 = NaN` → `PHOTO_SPOTS[NaN]=undefined` (same crash shape) | same; len is 10 at HEAD, noted not guarded in either design |

### Entry-origin matrix (first entry only; advance must not re-derive)

| From | `origin` stored (`:2807`) | Mode after (`:2809-2816`) | `resumeGame()` exit (`:6022-6034`) |
|---|---|---|---|
| `title` | `'title'` | `paused`, title closed (`:2820`) | reopens title, pause-btn hidden (`:6024-6030`) |
| `over` | `'over'` | `paused`, over closed (`:2813-2815`) | reopens over (`:6024-6030`) |
| `play` (keyboard `C` only; no touch entry in play) | `'play'` | `paused` | `mode='play'` default branch (`:6032`) |
| `paused` (pause panel `[data-cmp]`, `index.html:199`) | `'paused'` | stays `paused`, pause screen closed (`:2821`), pause-btn shown (`:2819`) | default branch → `play` (`:6032`) — by design, F3 special-cases only title/over |

Advance while active re-runs `:2809-2816` today as no-ops (mode already
`paused`); the extraction must instead leave mode/screens entirely alone
in `compareStep()` — the only writer of `mode` on advance must be nobody.

### `Shift+C` parity path (proposed cmpchrome §5 `:277-278`, HEAD contrast)

| Input | HEAD `726782d` | Proposed parity |
|---|---|---|
| `C` (active) | advance (`:4015`) | advance via `compareSpot()`→`showStationAt(index)` |
| `Shift+C` (active) | **advance** (`e.key==='C'`) | Prev via `compareStep(-1)` — branch must precede plain-`C` or it is unreachable |
| `Shift+C` (inactive) | entry (shows next pos) | falls through to entry — same visible result ✓ |
| CapsLock `C` (`e.key='C'`, `shiftKey=false`) | advance | advance ✓ (not Prev — correct per cmpchrome) |
| Held `C` / `Shift+C` (key repeat) | spins advance (no `e.repeat` guard, grep zero) | spins Prev identically; accept-and-document or add a `C`-branch-only repeat guard — a behaviour decision for the patcher, not silently assumed |
| `Shift+C` in `buildMode`/`loading` while active | impossible to be active there via `compareSpot` refusals (`:2799-2800`), but a direct `compareStep→showStationAt` call has **no** such guard in the helper — step must check `buildMode`/`state.mode==='loading'` itself (cmpchrome §4 does) | guarded in step, not helper |
| Non-US layouts / mobile keyboards | `e.key`/`shiftKey` variance (cmpchrome Risk 7) | bar Prev button is the always-works path; keyboard parity is best-effort |

## Invariants table (advance must / must-not)

| # | Invariant | HEAD evidence | If broken, observable | Extraction guard |
|---|---|---|---|---|
| I1 | **Must NOT** overwrite `compare.saved` after first entry | `:2803-2804` (`!active` guard); snapshot is a copy (`:2804`), player mutation `:2826-2828` cannot alias it | Exit restores a *station* pose: player strands at last station in play/title/over | Save block stays in `compareSpot()` under `!active`; helper never touches `saved` |
| I2 | **Must NOT** overwrite `compare.origin` after first entry | `:2807` same guard; cleared only `:2774` | Title/over entries become `'paused'` → `resumeGame` default branch (`:6032`) stealth-starts play instead of reopening the screen (F3 regression) | Origin write stays in the `!active` block; helper/step never write `origin` |
| I3 | Outside helper, `compare.index` = next fresh-entry pos; displayed pos always in `[0,len)` | `:2822-2823` (mod on read, `+=1`) | Re-entry repeats or skips a station; negative pos → `undefined` spot crash (`:2835`, `:6621`) | Helper: normalise pos `((pos%len)+len)%len`, set `index=(pos+1)%len` |
| I4 | Advance **may** mutate only display state: `index`, `active`, `spot`, player `x/y/h/v`, `camLook.yaw`, camera FOV, caption/status text, toast | `:2822-2832`, `:2841` | Mutating beyond this set is the I1/I2/I5/I6 failure family | Helper body = today's `:2822-2841` minus the entry block, nothing added |
| I5 | Advance must NOT change `state.mode`, screens, or pause-btn visibility | Mode force happens once at entry (`:2809-2821`); advance is no-op there | `mode='play'` wakes the dead `update()` exit (`:6220`) + station driving; screen churn flickers overlays | `compareStep()` touches neither mode nor screens; `showStationAt` neither |
| I6 | Advance must NOT write stamp state (`photoLife`, `photoRunVisited`, `rsw.photo.v1`); suffix is read-only | Read `:2838`; writes gated `:1310` (play-only, `!compare.active`) | Teleport-in stamps stations for free (tour exploit); survival stamps | Helper reads `photoLife.visited.includes(spot.n)` only; never calls `photoTourStampCheck()`/`savePhotoTour()` |
| I7 | Exit stays funnelled: `resumeGame` captures origin **before** `leaveCompare` clears it; advance never calls `leaveCompare` | `:6022-6023` order; sole `active=false` `:2773` | Direct `leaveCompare` exit strands title/over origin in play; advance-as-exit loses the session | Bar/II exits call `resumeGame()` only; step/helper contain no `leaveCompare` |
| I8 | Refusals precede mutation: `loading`/`buildMode` advance attempts are no-ops | `:2799-2800` before `:2803` | Station teleport inside build/loading; saved pose = station pose | `compareStep` replicates both checks before calling helper |
| I9 | Advance must NOT clear `saved`/`active`/`spot` or reset `index` to 0 | Clears exist only `:2773-2781`; `index` never reset | Mid-session exit loses pose-restore (I1 shape) or restarts tour at n=1 | Helper writes `active=true`/`spot` only; no resets |

Not invariants (pre-existing, advance does not worsen): `leaveCompare`
does not restore `camLook.yaw/pitch/zoom` (reset to `yaw=0` per station
`:2830`, chase snaps via `camReady=false` `:2790`); entry/advance do not
update the rig root (camera branch `:6620` bypasses it; rig set on exit
`:2782-2786`); `finishRun` (`:6057`) has no `leaveCompare` call but is
unreachable while compare forces `paused` (timer/survival ticks are
play-gated, `:6185-6188`).

## Top 5 risks

1. **Guard migration (I1+I2, highest):** moving the `:2803-2808` block into
   `showStationAt()` "for tidiness" makes every Prev/Next overwrite
   `saved` with the current station pose and `origin` with `'paused'`.
   Exit then restores the wrong place *and* title/over entries stealth-
   resume into play. This is the single load-bearing design constraint;
   cmpchrome §4 already flags it — the patcher must diff-check that the
   helper contains zero writes to `saved`/`origin`.
2. **Negative-modulo Prev crash (I3):** `compareStep(-1)` from pos 0 with
   bare `%` yields `PHOTO_SPOTS[-1] === undefined`; `spot.n` (`:2835`)
   throws, and `updateCamera` (`:6621-6626`) throws per frame if the
   caption write is reached first. Fix is the double-mod normalisation
   in the helper — and the traverse must include the 1→10 wrap explicitly.
3. **Guard bypass via direct helper calls (I8/I5):** `showStationAt` taken
   alone has no `loading`/`buildMode` refusal and no mode handling. Any
   caller other than `compareSpot()` (bar buttons, `compareStep`, future
   entry button) must re-supply the guards, or a station teleport lands
   inside build mode / loading with a corrupted save.
4. **`Shift+C` ordering, repeat, and layout variance:** the Shift branch
   after plain `C` is dead code; held keys repeat-step through stations
   (no `e.repeat` guard at `:3994-4015` today — advancing spam is the
   existing behaviour, Prev inherits it); non-US layouts may never
   produce the expected `e.key`+`shiftKey` pair. Bar Prev is the fallback
   — keyboard parity must be proved, not assumed.
5. **Off-by-one in normalised index (I3):** `index = pos` (instead of
   `pos+1`) or deriving pos from `spot.n` instead of `indexOf(compare.spot)`
   makes fresh re-entry repeat the exited station (or break under a
   future reorder of `web/photo_spots.js`). Invisible in a single
   session — only an exit→re-enter traverse step catches it.

## Slices (S/M/L, for the patcher — spec only here)

| Slice | Contents | Independently shippable? |
|---|---|---|
| **S** | Extract `showStationAt(pos)` from `:2822-2841` verbatim (normalised pos, `index=(pos+1)%len`); `compareSpot()` keeps the `:2799-2821` entry block untouched and ends with `showStationAt(compare.index)`. No Prev, no bar, no `Shift+C` change. Behaviour-identical at HEAD semantics (prove by mini-traverse) | Yes — pure refactor, revertable |
| **M** | + `compareStep(±1)` with `!active`/`loading`/`buildMode` guards (I8) via `indexOf(compare.spot)`; + `Shift+C` branch **before** plain `C` (`:4015`), repeat behaviour decided explicitly (accept spam or `e.repeat` guard on this branch only) | Yes on S |
| **L** | + cmpchrome chrome: bar DOM/CSS, `body.cmp-mode` add in `compareSpot` entry / remove **only** in `leaveCompare`, `II↔✕` swap in funnel, two-span caption + status line sharing one `stamped` computation, photo-mode hide-list append; bar ✕ and II both → `resumeGame()` | Yes on M; full proof bar below |

Diff hygiene for every slice: only `index.html` + `web/game.js` (+ this
doc); no change to F3 capture order (`:6022-6023`), stamp rule
(`:1309-1314`), spot data, or the `startRun` restore-then-respawn order
(`:5866-5867`).

## Proof bar (traverse matrix; patcher runs, phone 390×844 headless Chromium)

Method: fresh context (`localStorage` cleared incl. `rsw.photo.v1`), zero
console/page errors, HUD error line clean. Pose asserts use dx,dy,dh
< 0.01 against the **pre-compare** pose. Screenshot each station ≥3.5 s
after the last tap (toast faded). Desktop shot is supporting only;
on-device Safari remains acceptance (repo rule).

| # | Entry | Advance sequence | Exit | Must hold |
|---|---|---|---|---|
| T1 | title (`index.html:159`) | Next ×9 → n=2…10; Next → wraps n=1; Prev → wraps n=10; Prev → n=9 | bar ✕ → title reopens, pause-btn hidden | I2/I3: F3 title return after 11 advances; pose = pre-compare title pose |
| T2 | play (`C` key) at known pose | `C` ×3, `Shift+C` ×1 | `P` → play | I1: pose restored exactly; station sequence +1+1+1−1 lands back |
| T3 | paused (pause panel, `index.html:199`) | Next ×2 | II ✕ → play | origin `'paused'` default branch (`:6032`); screens closed, pads back |
| T4 | over (finish a run) | Prev ×1 (wrap if at n=1) | `Esc`/bar ✕ → over reopens | I2 over-origin; no stealth play |
| T5 | play | Next ×3 | `R` restart (`startRun:5866`) → respawn, not station pose | funnel order restore-then-`placePlayer` intact |
| T6 | any | exit after n=10, re-enter | — | I3: fresh entry shows n=1 (not n=10 repeat, not n=2 skip) |
| T7 | any | exit after Prev-to-n=10, re-enter | — | I3: fresh entry shows n=1 (`index` normalised 0) |
| T8 | loading / buildMode | attempt `C`, `Shift+C`, bar Next/Prev if reachable | — | I8: refused, zero state change (pose/origin/index untouched) |
| T9 | fresh profile | traverse all 10 → all `not stamped` in caption **and** status; ride-in stamp at n=1 (own-motion) → re-enter → `✓ stamped` both | — | I6: advance never stamps; suffix tracks `photoLife` read-only |
| T10 | survival | traverse + Prev wrap | exit → play (survival) | suffix `inspection only`/`inspection`; no stamp writes (`rsw.photo.v1` unchanged) |
| T11 | desktop keyboard | `C` advance, `Shift+C` Prev, CapsLock `C` advances, held `C` behaviour as decided in M | `Esc` ×2 (photo-mode first if on) → origin | Parity path per §Shift+C table; F exits photo, bar returns |

Fail any row → slice does not ship; fix only what the row shows.

Skipped this lane (by brief): browser captures, any code edit,
on-device verification. Risk the boss must know: at HEAD the extraction
does not exist — this audit proves today's advance safe and pins the
constraints; the conditional verdict becomes PASS only when the S-slice
diff is checked to contain no `saved`/`origin` writes in the helper and
T1–T11 pass.
