# SWARM3 freeze semantics — unification spec (2026-12-14, HEAD `93fc92e`)

Verified HEAD: `93fc92e5f54d…` (boss batch1). All citations `web/game.js`
unless named. **Spec only — no diffs applied, no code edited.**

## Verdict

Freeze today is **five ad-hoc mechanisms that mostly agree by accident**:
one `mode==='play'` gate in `update()` (6156), one `if (!buildMode)` block
(6430), CSS-only photo mode (4183, 5314), compare's forced `mode='paused'`
(2792–99), and two wall-clock timer families that ignore all of it.
The load-bearing split already exists de facto — a **sim lane** (`dt`,
cap 0.05) and a **clock lane** (`clockDt`, cap 0.5) — but it is implicit,
so every new system re-decides it. Unify behind **one per-frame gate
helper** computed once in `frame()`; migrate in bisectable slices
(S1a pure refactor → S1b dwell flip → S2 routing → M wall-timer conversion;
L `mode='compare'` deferred). No lane caps change.

## Glossary (6)

- **Gate** — the single `freezeGate()` result for one frame; the only
  reader of `mode/buildMode/photoMode/compare.active/survival` for tick
  purposes.
- **SIM lane** — `dt`-driven play simulation (physics, combo, traffic…).
- **CLOCK lane** — `clockDt`-driven run/survival clocks (wall-ish, cap 0.5).
- **AMBIENT lane** — always-ticking visual/meta work (anim mixers, camera,
  minimap, governor) with no gameplay consequence.
- **UI-DWELL lane** — message lifetimes (`#toast`, raid banner, survival
  HUD toasts/intros): how long text stays readable.
- **Crossing** — a level-triggered threshold check (`progress >= 0.5/0.75/
  0.8`, dawn rollover) that must fire exactly once whenever its lane runs.

## Current freeze audit

**Frame loop (6913–35).** Every RAF, unconditionally: `update(dt,
clockDt)`, `tickPlayerAnimations(dt)`, `updateCamera(dt)`,
`base.update(dt)` if buildMode (6925), `updateHud()`, `tickUi(dt)`,
`tickGovernor()`, `tickMinimap(dt)`, render. `last = t` every frame
(6920) — paused time never accumulates, so resume has no catch-up jump
(the pause-clock "stall" is a clean freeze for `dt`/`clockDt` consumers;
wall-clock consumers below are the exception). Caps: `dt ≤ 0.05`,
`clockDt = min(rawDt, 0.5)`.

**The one real gate.** `update()` early-returns unless `mode==='play'`
(6156–59, also zeroes `player.v`). Inside play, everything ticks except
the `!buildMode` block: timed clock (6169, CLOCK lane), combo (6162),
stamina (6183), loot + objectives (6426–28 — **live in buildMode**),
traffic (6486, survival hides it 6483), peds (6488 — live even in
survival and in buildMode), photo-tour stamps (6477, self-gated 1310).

**BuildMode freeze (6430–73).** Surgical: gates survival cycle
(`cycle += clockDt`, 6434), dawn rollover (6436–63), `day01`,
`night.setProgress` (6465), raid telegraphs (6466 → 4917), raid
auto-resolve at `day01 ≥ 0.8` (6467), `night.update` (6471), swarm
(6472). Comment states intent: "Building at the base pauses the sandbox
clock and the swarm" (6429). **Not** frozen: player physics (input only
zeroed once at entry, 5153; key/pad handlers 3993–4025 have no buildMode
guard — you can drive away while building), loot/objectives, peds.
In free skate buildMode gates nothing at all (no survival block; timed
runs can't enter, 5145). Entry refuses when not buildable (5146) — but
**after** `resumeGame()` (5144, the pause-resume order wart, §Risks R3).

**Pause.** `pauseGame()` (5976) exits photo/build + `zeroInput()` via
`clearTransientOverlays()` (5970), sets `mode='paused'`. Clock stalls
cleanly (gate + `last=t`). **Wall-clock systems run through pause:**
raid banner `setTimeout` (4753), survival-HUD `later()` timers
(`survival_hud.js:226`, toast 419, intro 442–47), save-shot label
(5340), hint fades (5860, 7008). `tickPlayerAnimations` also runs in
pause/title/over: emote/bail/ollie timers decrement and mixers advance
(1443–50, 1459–64) with no mode gate — a bail started just before pause
expires behind the pause panel. Governor self-gates (2207). Photo-tour,
`pendingVictory` self-gate (1452).

**tickUi dwell (5564–70).** `messageTimer -= dt` in `tickUi`, called
unconditionally (6927). So `#toast` dwell **drains in every mode**
(pause/build/compare/title/over, and invisibly in photoMode where CSS
hides `#toast`, 4188) at frame-rate-dependent speed (cap 0.05/frame:
a 3 s toast takes 6 s wall at 10 fps). Meanwhile the survival HUD toast
is wall-clock `setTimeout` — **two toast systems, opposite time bases**;
`raidSay()` fires both (4752–54), so banner and `#toast` expire at
different rates in pause. `rollSound` in the same function is the good
citizen: gains self-gate on `mode==='play'` (5674), bike crank phase
only accumulates in play (5684).

**PhotoMode = no freeze (4183, 5314–25, CSS 4185–95).** Toggles a body
class hiding HUD/toast/pad/minimap/overlays; `saveShot` renders on
demand (5329). Mode stays `play`; clock, cycle, swarm, traffic all tick.
Refused in buildMode (5323); entering build exits it (5150); `compareSpot`
refuses in buildMode (2783). The name collides with compare's real
freeze — the core documentation hazard.

**Compare = forced pause (2781–2825).** Saves pose + `origin=mode` on
first entry (2787–90), forces `mode='paused'` from play/title/over
(2792–99), hides all screens, teleports the *player* to the spot
(2809–12), fov 75. Exit is via resume semantics: `resumeGame()` reads
`compare.origin` and returns to title/over instead of play (5993–6002);
`leaveCompare()` (2754) restores pose, v=0. Frame-level lanes keep
ticking in compare: anim mixers, camera (parked branch 6571–82, which
also repositions the sun 6579), minimap, tickUi dwell.

**Survival night is a flag, not a mode** (`state.survival`, 110).
`day01 = cycle/dayLength` drives visuals (`daynight.js` is clock-free:
caller owns progress, 8–11), telegraphs, raid, swarm. Swarm mixes
lanes internally: spawn timer on `realDt=cycleDt` (6793), movement/
hit-cooldowns on `dt` (6817, 6827), bob on `performance.now()` (6824 —
but inside `swarm.update`, so caller-gated).

**Meta lanes.** Governor: wall clock, self-gated to play (2203–07).
Minimap: `dt` throttle, runs in pause (2170). Survival-HUD refresh:
200 ms wall throttle (5545) via unconditional `updateHud()` (6926).
Build-tap window 350 ms wall (4134). FPS meter: wall EMA (6919).

## Tick matrix (current → proposed)

Legend: ● ticks · ○ frozen · ◐ lane noted. Columns: **Play** (timed/free),
**Pause**, **Build** (survival site), **Photo**, **Compare**, **Title/Over**,
**Night** (survival overlay on Play).

| System | Play | Pause | Build | Photo | Compare | Title/Over | Night | Lane (proposed) |
|---|---|---|---|---|---|---|---|---|
| Timed run clock (6169) | ● | ○ | n/a¹ | ● | ○ | ○ | — | CLOCK: `sim` |
| Survival cycle + dawn (6434–63) | ● | ○ | ○ | ● | ○ | ○ | ● | CLOCK: `cycle` |
| Day/night visuals (6465, 6471) | ● | ○ | ○ | ● | ○² | ○ | ● | CLOCK progress; sun-follow AMBIENT |
| Raid telegraph/resolve (6466–70) | ● | ○ | ○ | ● | ○ | ○ | crossings | CLOCK, atomic w/ cycle |
| Swarm spawn (6793) / move (6817) | ● | ○ | ○ | ● | ○ | ○ | ≥0.8 | CLOCK spawn / SIM move (unchanged) |
| Player physics+combo+stamina | ● | ○ | ◐³ | ● | ○ | ○ | ● | SIM; **`&& !buildMode`**³ |
| Loot / objectives (6426–28) | ● | ○ | ● | ● | ○ | ○ | ● | SIM (live in build, documented) |
| Traffic (6486) / peds (6488) | ● | ○ | ● | ● | ○ | ○ | ●⁴ | SIM (live in build, documented) |
| Player anims: mixer+timers | ● | ◐⁵ | ● | ● | ◐⁵ | ●⁵ | ● | AMBIENT mixer gated by `animDt`⁵ |
| Camera (6570) | ● | ● | ● | ● | ● parked | ● | ● | AMBIENT (unchanged) |
| `#toast` dwell (5565) | ● | **●→○** | ● | ● (hidden) | **●→○** | **●→○**⁶ | ● | UI-DWELL: `uiDwell` |
| Raid banner (4753) | ● wall | **●→○** | ● wall | ● wall | **●→○** | ○ | ● | UI-DWELL counter (M1) |
| Survival HUD toast/intro (`survival_hud.js:419,442`) | ● wall | **●→○** | ● wall | ● wall | **●→○** | ○ | ● | UI-DWELL via `hud.tick` (M1) |
| Audio loops (5674) | ● | ○ gains | ◐⁷ | ● | ○ gains | ○ gains | ● | SIM (already self-gated) |
| Minimap / governor / FPS | ● | ◐ meta | ● | ● hidden | ● | ● | ● | AMBIENT/meta (exempt, listed) |

¹ Build entry requires untimed or survival (5145), so timed∧build is
unreachable today; the gate keeps the bits distinct anyway.
² Compare branch repositions sun itself (6579); progress frozen.
³ **Intentional fix, needs boss OK:** physics frozen in buildMode
(entry already zeroes input + v, 5153–54 — stationary is the evident
intent; today keys/pads can drive away mid-build while the night is
frozen). Loot/objectives intentionally stay live (build prompts).
⁴ Peds walk in survival today (6488 unconditional); unchanged.
⁵ Timers+mixer share one gated `animDt`: ticks in play/build/photo/
title/over (backdrop), frozen in pause/compare. Today timers drain in
pause — the one visible change besides dwell.
⁶ `uiDwell = sim || title` so the mute toast (5636) still drains on the
title backdrop; frozen only in paused/compare/over.
⁷ Audio follows `mode==='play'` today, so loops stay audible in build/
photo (correct — build is play). Unchanged.

## The helper (spec diff, NOT applied)

```js
// freezeGate(): the only place mode-ish flags become tick permission.
// Computed once per frame in frame(); event handlers between frames
// flip bits for the NEXT frame only.
function freezeGate() {
  const sim = state.mode === 'play' && !compare.active; // defensive:
  // compare forces 'paused' today; bit stays correct if mode='compare' (L1)
  return {
    sim,                              // SIM lane (dt)
    clockTimed: sim,                  // timed run clock (clockDt)
    cycle: sim && !buildMode,         // survival CLOCK lane (clockDt)
    animDt: (sim || state.mode === 'title' || state.mode === 'over'),
    uiDwell: sim || state.mode === 'title',
    ambient: true,                    // camera/minimap/governor (unchanged)
  };
}
```

Call-site rewiring (each is a mechanical swap, no logic moves):
`update(dt, clockDt, g)`: early-return on `!g.sim` (6156);
`if (!g.cycle)` replaces `if (!buildMode)` (6430) — cycle, dawn,
progress, telegraphs, resolve, night, swarm stay one atomic block;
player-physics sub-block gains `&& !buildMode` only if R8 accepted.
`tickUi(dt, g)`: `if (g.uiDwell) messageTimer -= dt` (5565);
`rollSound` untouched (already SIM-gated, 5674).
`tickPlayerAnimations(animDt)` (6923): mixer + emote/bail/ollie timers
all consume the one gated dt (1447, 1460, 1477) — no new mode checks.
`frame()`: `const g = freezeGate();` once, passed down; `last = t`
retained verbatim (stall semantics are already correct — do not touch).

Explicit non-goals: photoMode sets **no** freeze bit (guarded by P6);
lane caps (0.05 / 0.5) unchanged (R5); `mode='compare'` encoding stays
until L1.

## Top risks

- **R1 Dwell-flip regressions.** Headless probes may rely on toasts
  draining across pause/title. Mitigate: S1a (gate wired, dwell bit
  still drains everywhere) lands and passes suites before S1b flips it.
- **R2 Crossing atomicity.** Telegraph/resolve/dawn checks are
  level-triggered (`>=`, flag-guarded 4919/4927/6444) inside the cycle
  block — delayed-not-lost if frozen, fire-once on exit. The gate must
  keep cycle-increment and its checks in the same block/frame; splitting
  them across lanes would risk double-fire or a skipped dawn. Dawn
  subtracts one `len` per running frame (6437); safe because one frame
  adds ≤0.5 s ≪ len.
- **R3 Resume-order wart (5144).** `enterBuildMode` resumes *before*
  validating (5146–49): a refused build from the pause menu has already
  closed the pause screen and gone live; via compare-origin it can also
  swap title/over screens (5995–6001) before refusing. Once the gate
  reads mode per-frame, mid-flow resumes matter more. S2: validate
  first (buildable, baseReady, photo), then resume, then re-check
  `mode==='play'` before setting `buildMode`.
- **R4 Compare's forced-paused encoding.** `sim` must defensively
  exclude `compare.active` (in helper above) so L1 can't silently unfreeze
  the sim. Exit paths (pauseBtn 4074, input 6191 — unreachable while
  paused, `startRun` pre-`placePlayer` 2752, quit 6013) are enumerated
  before any L1 change.
- **R5 Low-fps lane divergence is intended.** At 10 fps the CLOCK lane
  runs ~2× physics speed (comments 6167, 6431: wall-true days). Unifying
  caps would stretch days at low fps — do not "fix" silently; P8
  characterizes it.
- **R6 Wall-clock bypasses.** Enumerated exempt-or-convert list: raid
  banner + HUD toast/intro (convert M1), save label + hint fades
  (exempt cosmetic), governor (self-gated), survival-HUD throttle,
  build-tap window, swarm bob (caller-gated), FPS meter (meta exempt).
  Any future timer must declare a lane.
- **R7 Title-backdrop anims.** Gating the mixer itself would freeze the
  title rider; gating only timers leaves clip-time advancing behind the
  pause panel. The `animDt` compromise (mixer+timers together, live on
  title/over) is a visible-but-correct change: bail/emote poses hold
  through pause. Boss-visible, call it out in the S1b screenshot pass.
- **R8 BuildMode drive-away.** Keys/pads live during build (above).
  Freezing physics in build is the one behavior fix beyond dwell;
  needs explicit boss OK, else matrix row stays ◐ documented-only.

## Slices (migration order)

- **S1a (S, pure refactor):** add `freezeGate()`, thread `g` through
  `frame → update/tickUi/tickPlayerAnimations`; replace 6156/6430/5565
  checks with bits set to *today's* semantics (`uiDwell` drains always,
  `animDt` = dt always). Zero behavior change; full suites green.
- **S1b (S, the flip):** `uiDwell`/`animDt` become conditional per the
  matrix. Toasts + bail/emote timers freeze in pause/compare. Proof:
  P1, P4, P7 screenshots/probes.
- **S2 (S, routing):** validate-before-resume in `enterBuildMode`
  (R3); defensive `zeroInput()` in `resumeGame()` (compare entry never
  called `pauseGame`, so input state may be stale; `pauseGame` path
  already zeroes via 5973). Proof: P2 entry-refusal cases.
- **M1 (M, wall timers):** raid banner `setTimeout` → `raidBannerT`
  counter drained in `tickUi` under `uiDwell` (4752–58);
  `survival_hud` gains `tick(dt)` accumulating toward toast/intro
  deadlines, called from `tickUi` with gated dt (`later()` retained
  only where still used). Proof: P4 with survival HUD + banner.
- **M2 (M, optional, needs OK R8):** physics sub-block `&& !buildMode`.
  Proof P7.
- **L1 (L, deferred):** real `mode='compare'`; delete forced-paused
  (2792–99) and `resumeGame` cmpOrigin branch (5993–6002); rewire
  P/pauseBtn/Enter. Only after gate has soaked; gate's defensive
  `!compare.active` makes it a routing change, not a semantics change.
- **L2 (explicitly not recommended):** photoMode freeze bit. Default
  stays live (skate-through spots, `saveShot` renders current frame).

## Proof bar

Observables: `window.__rsw.state` (messageTimer, time, mode — 5353),
`__rsw.survival.cycle/swarm.enemies` (6909), `__rsw.raidBanner()` (5246),
`__rsw.buildMode()` (5233), `__rsw.startEmote` (1431),
`__rsw.runRaidNow` (5243). Baseline (pre-S1b) recorded for P4/P7 diffs.

- **P1 crossing-under-pause:** set `cycle` just below dusk (0.75·len);
  `pauseGame()`; run 120 frames → `raidDuskWarned` still false, banner
  hidden, dwell frozen (post-S1b). Resume → crossing fires exactly once
  (banner text + objective hold, 4927–42); dawn resets flags (6444–47).
- **P2 crossing-under-build:** at site near 0.79·len, enter build; run
  60 s sim → cycle/progress/swarm positions unchanged, `raidAutoResolved`
  false. Exit → raid resolves once at ≥0.8 (6467). Also: refused entry
  from pause (not at site) leaves mode `paused` + pause screen open (S2).
- **P3 stall:** timed run, pause 5 s wall (and synthetic rawDt=2 s
  frame), resume → `state.time` loss ≤ caps (0.5 first frame, then
  normal); no catch-up burst. Repeat on phone: lock/unlock mid-run
  (visibility 4080) → same.
- **P4 dwell:** `toast('x', 2)` at t≈1 s into play; pause 3 s → opacity
  still 1, `messageTimer` unchanged (post-M1: raid banner + survival HUD
  toast likewise); resume → drains and hides. PhotoMode: toast set
  before F still drains hidden (documented) — no stale resurrection.
- **P5 compare round-trips:** from play/title/over in survival night:
  sim frozen throughout (swarm positions static), pose+mode restored,
  cycle unchanged; `startRun` from compare respawns (2752 path).
- **P6 photo-is-live guardrail:** photoMode on → cycle advances, traffic
  moves, stamps still fire; F/Esc off. Fails loudly if anyone wires
  photoMode into the gate.
- **P7 build-physics (M2 only):** gas/pad held in buildMode → player
  position unchanged; loot prompt still ticks.
- **P8 low-fps characterization:** synthetic `dt=0.05, clockDt=0.5`
  frames → cycle advances 10× physics distance; expected divergence,
  asserted as documentation, not a bug.

*Skipped/not checked: runtime behavior (spec-only pass, no browser run);
`base.update` ghost timing and `idleT` internals beyond their lane;
pedestrian visibility in survival night (noted, not audited). Risk to
know: S1b's frozen bail/emote pose behind the pause panel and frozen
toast dwell are user-visible behavior changes — boss should eyeball
the pause→resume screenshot before M1.*
